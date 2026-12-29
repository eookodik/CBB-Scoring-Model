"""Publish the continuous CBB slate from structured data feeds."""
import csv
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pandas as pd

import continuous_model
import espn_injuries
from v16_fallback import SOS
from v16_live_odds import fetch, fetch_exact_alternates, match

ET = ZoneInfo("America/New_York")
SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=1000&dates="
ROOT = Path("results")
HISTORY_FIELDS = ("game", "start", "issued", "team_a", "team_b", "side", "line",
                  "price", "total", "edge", "win_pct", "tier", "decision", "final_total", "result")


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def scoreboard(day):
    with urllib.request.urlopen(SCOREBOARD + day.strftime("%Y%m%d"), timeout=60) as response:
        payload = json.load(response)
    if not isinstance(payload.get("events"), list):
        raise ValueError(f"Invalid scoreboard for {day}")
    return payload["events"]


def event_status(event):
    status = event.get("status", {}).get("type", {})
    name = str(status.get("name", "")).lower()
    if "postpon" in name:
        return "postponed"
    if "cancel" in name:
        return "cancelled"
    if status.get("completed") or status.get("state") == "post":
        return "final"
    return "active"


def ratings(today):
    season = today.year + (today.month >= 7)
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs")
    con.execute("ATTACH 'https://basketball-data.billmill.org/ncaam/ncaam.duckdb' AS ext (READ_ONLY)")
    r = con.execute("""SELECT d.*, t.team_id FROM ext.torvik_ratings_daily d
        JOIN ext.team_seasons t ON d.season=t.season AND d.team=t.torvik_team
        WHERE d.season=?""", [season]).df()
    f = con.execute("""SELECT f.*, t.team_id FROM ext.torvik_four_factors f
        JOIN ext.team_seasons t ON f.season=t.season AND f.team=t.torvik_team
        WHERE f.season=?""", [season]).df()
    r["date"] = pd.to_datetime(r["date"])
    r = r[r["date"] < pd.Timestamp(today)]
    if r.empty:
        raise ValueError("No previous-day Torvik ratings")
    r = r[r["date"] == r["date"].max()]
    f["as_of_date"] = pd.to_datetime(f["as_of_date"])
    f = f[f["as_of_date"] <= pd.Timestamp(today)]
    if f.empty:
        raise ValueError("No current Torvik four-factor snapshot")
    f = f[f["as_of_date"] == f["as_of_date"].max()]
    for frame, date_column in ((r, "date"), (f, "as_of_date")):
        if (len(frame) < 300 or frame.team_id.isna().any()
                or frame.team_id.astype(str).duplicated().any()
                or (pd.Timestamp(today) - frame[date_column].max()).days > 3):
            raise ValueError(f"Stale, incomplete or duplicated {date_column} snapshot")
    league = r[["adj_oe", "adj_de", "adj_tempo"]].mean()
    return (r.set_index(r.team_id.astype(str)).to_dict("index"), league,
            f.set_index(f.team_id.astype(str)).to_dict("index"))


def game_row(event, now):
    competition = event["competitions"][0]
    competitors = competition["competitors"]
    home = next(c for c in competitors if c.get("homeAway") == "home")
    away = next(c for c in competitors if c.get("homeAway") == "away")
    return dict(game=str(event["id"]), start=event["date"], issued=now.isoformat(),
                team_a=away["team"]["displayName"], team_b=home["team"]["displayName"],
                team_ids=[str(away["team"]["id"]), str(home["team"]["id"])],
                status=event_status(event))


def read_history(path):
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def settle(history, events):
    for row in history:
        event = events.get(str(row["game"]))
        if not event:
            continue
        if event_status(event) == "cancelled":
            row["result"] = "VOID"
            continue
        if event_status(event) != "final" or not row.get("line"):
            continue
        scores = event["competitions"][0]["competitors"]
        total = sum(int(c["score"]) for c in scores)
        line = float(row["line"])
        row["final_total"] = total
        row["result"] = "WIN" if total > line else "LOSS" if total < line else "PUSH"


def write_history(path, history, rows):
    seen = {(r["game"], r["issued"]) for r in history}
    for row in rows:
        if (row["game"], row["issued"]) not in seen:
            history.append({k: row.get(k, "") if row.get(k) is not None else "" for k in HISTORY_FIELDS})
            seen.add((row["game"], row["issued"]))
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HISTORY_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(history)


def scorecard(history, legacy_path=Path("data/cbb_settled_log.csv")):
    counts = {"PLAY": {"WIN": 0, "LOSS": 0, "PUSH": 0},
              "PASS": {"WIN": 0, "LOSS": 0, "PUSH": 0}}
    if legacy_path.exists():
        with legacy_path.open(newline="") as f:
            for row in csv.DictReader(f):
                if row.get("result") in counts["PLAY"] and row.get("paper_track_only", "").lower() != "true":
                    counts["PLAY"][row["result"]] += 1
    latest = {}
    for row in history:
        if row.get("result") not in ("WIN", "LOSS", "PUSH") or row.get("decision") not in counts:
            continue
        if timestamp(row["issued"]) >= timestamp(row["start"]):
            continue
        key = str(row["game"])
        if key not in latest or timestamp(row["issued"]) > timestamp(latest[key]["issued"]):
            latest[key] = row
    for row in latest.values():
        counts[row["decision"]][row["result"]] += 1
    return counts


def render(rows, history, today, legacy_path=Path("data/cbb_settled_log.csv")):
    counts = scorecard(history, legacy_path)
    lines = ["# CBB Slate", "", "## PLAY vs. PASS Performance Scorecard", "",
             "| Decision | Wins | Losses | Pushes |", "|---|---:|---:|---:|"]
    for decision, c in counts.items():
        lines.append(f"| {decision} | {c['WIN']} | {c['LOSS']} | {c['PUSH']} |")
    lines += ["", "Historical PLAY includes graded legacy selections; legacy PASS results are unavailable.", "",
              "## Today's Over Totals", ""]
    header = ["| Start ET | Matchup | Away | Home | Total | Pick / Odds | Edge | Win % | Tier | Decision | Reason |",
              "|---|---|---:|---:|---:|---|---:|---:|---|---|---|"]

    def clean(value):
        return str(value).replace("|", "/").replace("\n", " ").replace("\r", " ")

    def fmt(value, digits=1):
        return f"{float(value):.{digits}f}" if value is not None and value != "" else "—"

    def table(group):
        result = header.copy()
        for r in sorted(group, key=lambda x: timestamp(x["start"])):
            start = timestamp(r["start"]).astimezone(ET).strftime("%b %d %I:%M %p").replace(" 0", " ")
            pick = f"Over {fmt(r.get('line'))}"
            if r.get("price") is not None:
                pick += f" ({float(r['price']):+.0f}, {r.get('alternate_provider', '')})"
            cells = [start, r["team_a"] + " @ " + r["team_b"], fmt(r.get("score_a")),
                     fmt(r.get("score_b")), fmt(r.get("total")), pick,
                     fmt(r.get("edge")), fmt(r.get("win_pct")), r.get("tier", "PASS"),
                     r.get("decision", "PASS"), str(r.get("reason", ""))[:110]]
            result.append("| " + " | ".join(clean(x) for x in cells) + " |")
        return result
    active = [r for r in rows if r.get("status") != "final"]
    lines += table([r for r in active if timestamp(r["start"]).astimezone(ET).date() == today])
    lines += ["", "## Upcoming CBB Slate (Next 72 Hours)", ""]
    lines += table([r for r in active if timestamp(r["start"]).astimezone(ET).date() > today])
    return "\n".join(lines) + "\n"


def build_slate(events, prior, now, teams, league, sos, factors, odds, injuries, injury_status):
    old = {str(r["game"]): r for r in prior}
    rows = []
    for event in events:
        status = event_status(event)
        start = timestamp(event["date"])
        if status == "final" or start > now + timedelta(hours=72):
            continue
        if start.astimezone(ET).date() < now.astimezone(ET).date():
            continue
        row = game_row(event, now)
        if start <= now and row["game"] in old:
            row = dict(old[row["game"]], status=status)
            if status in ("cancelled", "postponed"):
                row.update(decision="PASS", tier="PASS", reason="Game " + status)
            rows.append(row)
            continue
        if start <= now:
            row.update(score_a=None, score_b=None)
            result = continuous_model.evaluate(row, None, {})
            result["reason"] = "Started; no pregame forecast"
            rows.append(result)
            continue
        try:
            a, b, pace = continuous_model.project(row["team_ids"], teams, league, sos, factors)
            row.update(score_a=a, score_b=b, pace=pace)
        except (KeyError, ValueError, TypeError) as error:
            print(f"WARNING: model unavailable for {row['game']}: {error}", file=sys.stderr)
            row.update(score_a=None, score_b=None)
        result = continuous_model.evaluate(row, odds.get(row["game"]), injuries)
        result["injury_status"] = injury_status
        details = [injuries.get(tid, {}) for tid in row["team_ids"]]
        result["injury_impacts"] = dict(zip(row["team_ids"], details))
        names = [name for detail in details for name in detail.get("players", [])]
        unknown = [name for detail in details for name in detail.get("unknown", [])]
        injury_label = ("Injuries unavailable" if injury_status != "OK" else
                        f"{len(unknown)} injury role(s) unknown" if unknown else
                        f"{len(names)} starter injury impact(s)" if names else "No reported starter impacts")
        result["reason"] = injury_label + "; " + result["reason"]
        result.update(away_proj=result.get("score_a"), home_proj=result.get("score_b"))
        rows.append(result)
    return sorted(rows, key=lambda r: timestamp(r["start"]))


def main():
    now = datetime.now(timezone.utc)
    today = now.astimezone(ET).date()
    ROOT.mkdir(exist_ok=True)
    history_path = ROOT / "history_log.csv"
    history = read_history(history_path)
    days = {today + timedelta(days=n) for n in range(4)}
    days |= {timestamp(r["start"]).astimezone(ET).date() for r in history
             if not r.get("result") and r.get("line") and
             timestamp(r["start"]).astimezone(ET).date() < today}
    events = {str(e["id"]): e for day in sorted(days) for e in scoreboard(day)}
    settle(history, events)
    teams, league, factors = ratings(today)
    box = pd.read_csv("model/team_box.csv", dtype={"team": str, "game": str, "opponent": str})
    last_box_date = pd.to_datetime(box["date"]).max()
    if pd.isna(last_box_date) or (pd.Timestamp(today) - last_box_date).days > 3:
        print(f"WARNING: archived box scores are stale (latest: {last_box_date})", file=sys.stderr)
    sos = SOS(box, today)
    try:
        injured = espn_injuries.fetch()
        injury_status = "OK"
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"WARNING: ESPN injuries unavailable: {error}", file=sys.stderr)
        injured, injury_status = [], "UNAVAILABLE"
    impacts = espn_injuries.adjustments(injured, espn_injuries.player_roles(injured, box, today))
    slate_events = [e for e in events.values() if event_status(e) != "final"
                    and today <= timestamp(e["date"]).astimezone(ET).date()
                    and timestamp(e["date"]) <= now + timedelta(hours=72)]
    match_rows = [game_row(e, now) for e in slate_events if timestamp(e["date"]) > now]
    live, usage = fetch()
    matched, match_audit = match(match_rows, live)
    alt_audit = fetch_exact_alternates(matched)
    print(json.dumps({"odds": usage, "injuries": injury_status, "matches": match_audit, "alternates": alt_audit}))
    prior_path = ROOT / "daily_slate.json"
    prior = json.loads(prior_path.read_text()) if prior_path.exists() else []
    rows = build_slate(slate_events, prior, now, teams, league, sos, factors, matched, impacts, injury_status)
    write_history(history_path, history, rows)
    (ROOT / "daily_slate.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    (ROOT / "README.md").write_text(render(rows, history, today))


if __name__ == "__main__":
    main()
