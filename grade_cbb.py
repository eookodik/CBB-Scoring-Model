#!/usr/bin/env python3
"""Grade archived CBB recommendations against ESPN men's basketball scores."""

import argparse
import ast
import csv
import io
import json
import re
import subprocess
import sys
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
ET = ZoneInfo("America/New_York")
DEPLOYED = datetime.fromisoformat("2026-12-12T20:45:46+00:00")
DEFENSIVE_GATE_START = date(2026, 12, 23)
DEFENSIVE_GATE_RULESET = "V16.1 Defensive-Gate Model"
API = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=1000&dates="
TIERS = ("TOP PRIORITY", "STRONG LEAN", "LEAN")
DATE_PATH = re.compile(r"(?:^|/)(\d{4}-\d{2}-\d{2})/")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)


def timestamp(value):
    value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError(f"Timestamp lacks timezone: {value}")
    return value


def era(when):
    return "V16 live" if when >= DEPLOYED else "Earlier"


def archive_versions():
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise RuntimeError("Full Git history is required; run git fetch --unshallow first.")
    paths = [
        ":(glob)**/????-??-??/**/README.md",
        ":(glob)**/????-??-??/**/v16_today.csv",
        ":(glob)**/????-??-??/**/v16_daily_ledger.csv",
        ":(glob)**/????-??-??/v16_daily_ledger.csv",
    ]
    log = git("log", "--all", "--reverse", "--diff-filter=AM", "--format=COMMIT %H %cI", "--name-only", "--", *paths)
    commit = published = None
    for line in log.splitlines():
        if line.startswith("COMMIT "):
            _, commit, published = line.split()
        elif line and DATE_PATH.search(line):
            content = git("show", f"{commit}:{line}")
            yield line, timestamp(published), content


def matchup(row):
    return f"{row['team_b']} @ {row['team_a']}"


def matchup_key(day, row):
    if row.get("team_ids"):
        teams = [str(team) for team in ast.literal_eval(row["team_ids"])]
    else:
        teams = [row["team_a"].casefold().strip(), row["team_b"].casefold().strip()]
    if len(teams) != 2 or teams[0] == teams[1]:
        raise ValueError(f"Invalid matchup for game {row['game']}")
    return day, tuple(sorted(teams))


def keep_latest(latest, identities, day, issued, path, row):
    identity = matchup_key(day, row)
    key = (day, row["game"])
    previous_key = identities.get(identity, key)
    if previous_key not in latest or issued > latest[previous_key][0]:
        if previous_key != key:
            del latest[previous_key]
        latest[key] = (issued, path, row)
        identities[identity] = key


def read_archives(versions):
    latest = {}
    identities = {}
    readmes = []
    csv_runs = set()
    for path, published, content in versions:
        day = DATE_PATH.search(path).group(1)
        if path.endswith("README.md"):
            readmes.append((day, path, published, content))
            continue
        prefix = path.split(day + "/", 1)[0] + day + "/"
        remainder = path.split(prefix, 1)[1]
        if "/" in remainder:
            csv_runs.add(prefix + remainder.split("/", 1)[0])
        for row in csv.DictReader(io.StringIO(content)):
            if not all(row.get(k) for k in ("game", "team_a", "team_b", "issued", "start", "decision")):
                raise ValueError(f"Incomplete archived row in {path}")
            issued, start = timestamp(row["issued"]), timestamp(row["start"])
            if issued >= start or published >= start:
                continue
            keep_latest(latest, identities, day, issued, path, row)
    return latest, readmes, csv_runs


def add_markdown_only(latest, readmes, csv_runs, events):
    """Recover published selection tables from runs without a machine-readable ledger."""
    identities = {matchup_key(day, row): (day, game) for (day, game), (_, _, row) in latest.items()}
    for day, path, published, content in readmes:
        if str(Path(path).parent) in csv_runs:
            continue
        in_parlays = False
        headers = None
        for line in content.splitlines():
            if line.startswith("## "):
                in_parlays = "parlay" in line.lower()
                headers = None
            if in_parlays or not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            lower = [cell.lower() for cell in cells]
            if "matchup" in lower and ("decision" in lower or "rating" in lower):
                headers = lower
                continue
            if not headers or len(cells) != len(headers):
                continue
            fields = dict(zip(headers, cells))
            name = fields.get("matchup", "")
            decision = fields.get("decision", fields.get("rating", "")).upper()
            if " @ " not in name or decision not in TIERS:
                continue
            candidates = []
            for event in events.values():
                competitors = event["competitions"][0]["competitors"]
                names = {c["team"]["displayName"] for c in competitors}
                if names == set(name.split(" @ ")) and timestamp(event["date"]).astimezone(ET).date().isoformat() == day:
                    candidates.append(event)
            if len(candidates) != 1:
                raise ValueError(f"Cannot uniquely match markdown selection {name!r} in {path} to ESPN")
            event = candidates[0]
            start = timestamp(event["date"])
            if published >= start:
                continue
            away, home = name.split(" @ ", 1)
            edge = fields["edge"]
            line_total = fields.get("buy-down over", fields.get("over -3", ""))
            row = dict(game=str(event["id"]), team_a=home, team_b=away, issued=published.isoformat(),
                       start=start.isoformat(), decision=decision, edge=edge, side="OVER",
                       buydown_total=line_total, display_tier=decision,
                       team_ids=repr([str(c["team"]["id"]) for c in event["competitions"][0]["competitors"]]))
            keep_latest(latest, identities, day, published, path, row)


def tier(row):
    if row.get("display_tier"):
        return row["display_tier"]
    decision = row["decision"].upper()
    floor = row.get("priority_floor_met")
    if (decision == "STRONG LEAN" and (floor in (None, "") or str(floor).lower() == "true")
            and Decimal("3.5") <= Decimal(row["edge"]) <= Decimal("4")):
        return "TOP PRIORITY"
    return decision


def load_scoreboards(days, offline):
    events = {}
    for day in sorted(days):
        cache = ROOT / "data" / f"schedule-{day:%Y%m%d}.json"
        if offline:
            if not cache.exists():
                print(f"WARNING: no archived ESPN scoreboard for {day}", file=sys.stderr)
                continue
            payload = json.loads(cache.read_text())
        else:
            request = urllib.request.Request(API + day.strftime("%Y%m%d"), headers={"User-Agent": "CBB-grader/1.0"})
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = json.load(response)
        if not isinstance(payload.get("events"), list):
            raise ValueError(f"Invalid ESPN scoreboard for {day}")
        for event in payload["events"]:
            previous = events.get(str(event["id"]))
            if not previous or event.get("status", {}).get("type", {}).get("completed"):
                events[str(event["id"])] = event
    return events


def final_score(event):
    if not event or not event.get("status", {}).get("type", {}).get("completed"):
        return None
    competitors = event["competitions"][0]["competitors"]
    if len(competitors) != 2:
        raise ValueError(f"Expected two competitors in event {event['id']}")
    scores = {str(c["team"]["id"]): int(c["score"]) for c in competitors}
    if len(scores) != 2:
        raise ValueError(f"Duplicate team IDs in event {event['id']}")
    return scores


def result(total, line):
    if total is None:
        return "PENDING"
    return "WIN" if total > line else "LOSS" if total < line else "PUSH"


def make_picks(latest, events):
    picks = []
    for (day, game), (issued, path, row) in sorted(latest.items()):
        decision = tier(row)
        if decision not in TIERS:
            continue
        if row.get("side") != "OVER" or not row.get("buydown_total") or not row.get("edge"):
            raise ValueError(f"Missing over line or edge for {game} in {path}")
        scores = final_score(events.get(game))
        if scores and row.get("team_ids"):
            expected = {str(team) for team in ast.literal_eval(row["team_ids"])}
            if expected != set(scores):
                raise ValueError(f"ESPN teams do not match archived game {game} in {path}")
        total = sum(scores.values()) if scores else None
        picks.append(dict(date=day, game_id=game, matchup=matchup(row), tier=decision,
                          edge=row["edge"], buydown_total=row["buydown_total"], issued=issued.isoformat(),
                          start=row["start"], era=era(issued), source=path,
                          ruleset=row.get("ruleset", ""),
                          paper_track_only=str(row.get("paper_track_only", "")).lower()=="true",
                          final_total="" if total is None else str(total),
                          result=result(total, Decimal(row["buydown_total"]))))
    return picks


def parse_tickets(readmes, latest):
    # Competitor order can change between refreshes; match exact names unordered.
    by_name = {}
    for (day, game), (_, _, row) in latest.items():
        key = (day, frozenset((row["team_a"], row["team_b"])))
        if key in by_name and by_name[key] != game:
            raise ValueError(f"Ambiguous archived matchup: {key}")
        by_name[key] = game
    tickets = {}
    for day, path, published, content in readmes:
        in_parlays = False
        legs = None

        def finish():
            if legs is None:
                return
            if len(legs) < 2:
                raise ValueError(f"Invalid published parlay in {path}: {legs}")
            key = (day, tuple(sorted((game, str(line)) for game, line in legs)))
            if key in tickets:
                return
            if any(published >= timestamp(latest[(day, game)][2]["start"]) for game, _ in legs):
                print(f"WARNING: excluding post-tip parlay in {path}", file=sys.stderr)
                return
            tickets.setdefault(key, dict(date=day, era=era(published), legs=list(legs), source=path))

        for line in content.splitlines():
            if line.startswith("## "):
                if in_parlays:
                    finish()
                in_parlays = "parlay" in line.lower()
                legs = None
            elif in_parlays and line.startswith("### "):
                finish()
                legs = []
            elif in_parlays and legs is not None:
                name = line_total = None
                if line.startswith("|"):
                    cells = [x.strip() for x in line.strip("|").split("|")]
                    if len(cells) >= 7 and " @ " in cells[1]:
                        name, line_total = cells[1], cells[3]
                elif line.startswith("- ") and ": Over " in line:
                    item = line[2:].split(" — ")[-1]
                    name, line_total = item.split(": Over ", 1)
                    line_total = line_total.split()[0]
                if name is not None:
                    game = by_name.get((day, frozenset(name.split(" @ "))))
                    if game is None:
                        raise ValueError(f"Unmatched parlay leg {name!r} in {path}")
                    legs.append((game, Decimal(line_total)))
        if in_parlays:
            finish()
    return list(tickets.values())


def grade_ticket(ticket, events):
    results = []
    for game, line in ticket["legs"]:
        scores = final_score(events.get(game))
        results.append(result(sum(scores.values()) if scores else None, line))
    if "LOSS" in results:
        return "LOSS"
    if "PENDING" in results:
        return "PENDING"
    return "WIN" if "WIN" in results else "PUSH"


def metrics(results):
    counts = Counter(results)
    wins, losses = counts["WIN"], counts["LOSS"]
    rate = f"{100 * wins / (wins + losses):.1f}%" if wins + losses else "N/A"
    return f"{wins}-{losses}-{counts['PUSH']}", rate, counts["PENDING"]


def render_section(title, picks, tickets, events, include_parlays=True):
    out = [f"### {title}", "", "| Selection | W-L-P | Win / hit rate | Pending |",
           "|---|---:|---:|---:|"]
    actionable = [p for p in picks if not p.get("paper_track_only", False)]
    groups = [("All picks", actionable)]
    groups += [(t, [p for p in actionable if p["tier"] == t]) for t in TIERS]
    groups += [("4.01–5.00 Watchlist*", [p for p in actionable if Decimal("4.01") <= Decimal(p["edge"]) <= Decimal("5")])]
    groups += [("Paper-track only", [p for p in picks if p.get("paper_track_only", False)])]
    for name, group in groups:
        record, rate, pending = metrics(p["result"] for p in group)
        out.append(f"| {name} | {record} | {rate} | {pending} |")
    if include_parlays:
        record, rate, pending = metrics(grade_ticket(t, events) for t in tickets)
        out.append(f"| Published parlays | {record} | {rate} | {pending} |")
    out.append("")
    return out


def report(picks, tickets, events, today, offline):
    past_days = {p["date"] for p in picks if p["date"] < today.isoformat()}
    completed_days = sorted(day for day in past_days
                            if all(p["result"] != "PENDING" for p in picks if p["date"] == day))
    last = completed_days[-1] if completed_days else None
    end = date.fromisoformat(last) if last else today - timedelta(days=1)
    start = end - timedelta(days=6)
    def window(items, low, high):
        return [item for item in items if low <= item["date"] <= high]
    season_start = date(today.year if today.month >= 7 else today.year - 1, 7, 1).isoformat()
    season_picks = [p for p in picks if p["date"] >= season_start]
    season_tickets = [t for t in tickets if t["date"] >= season_start]
    live_picks = [p for p in season_picks if p["era"] == "V16 live"]
    live_tickets = [t for t in season_tickets if t["era"] == "V16 live"]
    lines = ["# CBB Performance", "",
             f"Score source: ESPN men's college basketball {'archived scoreboard snapshots (offline)' if offline else 'scoreboard API'}.",
             f"As of {today.isoformat()} ET. Last completed slate: {last or 'none'}.", ""]
    lines += render_section(f"Last Night — {last or 'no completed slate'}",
                            window(picks, last, last) if last else [], window(tickets, last, last) if last else [], events)
    lines += render_section(f"Last 7 Days — {start} through {end}",
                            window(picks, start.isoformat(), end.isoformat()), window(tickets, start.isoformat(), end.isoformat()), events)
    lines += render_section("Season-to-Date — V16 Live Era", live_picks, live_tickets, events)
    defensive_picks = [p for p in picks if p.get("ruleset") == DEFENSIVE_GATE_RULESET
                       and p["date"] >= DEFENSIVE_GATE_START.isoformat()]
    lines += render_section("V16.1 Defensive-Gate Model (Dec 23+) — Straight Picks",
                            defensive_picks, [], events, include_parlays=False)
    lines += render_section("Season-to-Date — All-Time Total", season_picks, season_tickets, events)
    if len(season_picks) != len(picks) or len(season_tickets) != len(tickets):
        lines += render_section("All-Time — All Seasons", picks, tickets, events)
    unresolved = [p for p in picks if p["date"] < today.isoformat() and p["result"] == "PENDING"]
    if unresolved:
        lines += ["### Earlier games awaiting an ESPN final", ""]
        lines += [f"- {p['date']}: {p['matchup']} (ESPN {p['game_id']})" for p in unresolved]
        lines.append("")
    lines += ["*The 4.01–5.00 edge bucket overlaps the tier rows; it is not an additional pick.",
              "",
              "Win rate excludes pushes and pending games. Parlays are unique published tickets (same date, legs and buy-down lines deduplicated across refreshes); different ticket combinations remain separate. A losing leg loses the ticket, pushes reduce it, and all-push tickets are void. Unresolved tickets without a loss are pending.",
              "",
              "Straight picks use the latest model issue published before tip per date and matchup, including later PASS decisions. Paper-track Overs are graded separately from actionable picks. Markdown-only runs use publication time and displayed edges, and cannot reveal omitted PASS decisions. Published tickets retain their own lines and publication-time era, not the final straight-pick lines.",
              "The V16.1 section includes only explicitly tagged new-rule issues from December 23 onward; earlier issues are not retrospectively reclassified. Parlays are not tracked separately for V16.1.",
              "",
              "V16 Live Era begins with the SOS/recent-form and market-anchored deployment at 2026-12-12 20:45:46 UTC (commit `1407b39`); earlier archived runs remain in All-Time. Results are model recommendations, not verified wagers; alternate lines were not verified.",
              ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="use archived data/schedule-YYYYMMDD.json instead of fetching ESPN")
    args = parser.parse_args()
    today = datetime.now(ET).date()
    latest, readmes, csv_runs = read_archives(archive_versions())
    # ESPN's date query can place late ET games on the next UTC date.
    days = {date.fromisoformat(day) + timedelta(days=offset)
            for day in {key[0] for key in latest} | {r[0] for r in readmes} for offset in (0, 1)
            if date.fromisoformat(day) + timedelta(days=offset) <= today}
    events = load_scoreboards(days, args.offline)
    add_markdown_only(latest, readmes, csv_runs, events)
    if not latest:
        raise RuntimeError("No archived V16 rows found")
    picks = make_picks(latest, events)
    tickets = parse_tickets(readmes, latest)
    summary = report(picks, tickets, events, today, args.offline)
    fields = ["date", "game_id", "matchup", "tier", "edge", "buydown_total", "issued", "start",
              "era", "source", "ruleset", "paper_track_only", "final_total", "result"]
    with (ROOT / "data/cbb_settled_log.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(picks)
    with (ROOT / "data/v16_1_defensive_gate_log.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(p for p in picks if p["ruleset"] == DEFENSIVE_GATE_RULESET
                         and p["date"] >= DEFENSIVE_GATE_START.isoformat())
    (ROOT / "results/CBB_PERFORMANCE.md").write_text(summary)
    print(f"Graded {len(picks)} picks and {len(tickets)} unique published parlays.")


if __name__ == "__main__":
    main()
