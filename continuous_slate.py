"""Publish the continuous CBB slate from structured data feeds."""
import csv
import io
import json
import math
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pandas as pd

import continuous_model
import espn_injuries
from v16_fallback import SOS
from v16_live_odds import fetch, fetch_play_alternates, match

ET = ZoneInfo("America/New_York")
SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=1000&dates="
ROOT = Path("results")
SCHOOLS = Path("model/schools.csv")
HISTORY_FIELDS = ("game", "start", "issued", "team_a", "team_b", "side", "line",
                  "price", "total", "edge", "win_pct", "tier", "decision", "final_total", "result",
                  "composite_score", "sos_rank", "steam")
POWER_CONFERENCES = {"ACC", "B10", "B12", "SEC", "BE", "P12"}
CONFERENCES = {"atlantic-coast-conference": "ACC", "big-ten-conference": "B10",
               "big-12-conference": "B12", "southeastern-conference": "SEC",
               "big-east-conference": "BE", "pac-12-conference": "P12"}
NAME_ALIASES = {
    "uconn": "connecticut", "unc": "north carolina", "nc": "north carolina",
    "ole miss": "mississippi", "umass": "massachusetts", "pitt": "pittsburgh",
    "miami fl": "miami florida", "miami florida": "miami florida",
    "miami oh": "miami ohio", "miami ohio": "miami ohio", "miami": "miami florida",
    "lsu": "louisiana state", "usc": "southern california", "ucf": "central florida",
    "unlv": "nevada las vegas", "utep": "texas el paso", "ut el paso": "texas el paso",
    "utsa": "texas san antonio", "ut san antonio": "texas san antonio",
    "smu": "southern methodist", "tcu": "texas christian",
    "vcu": "virginia commonwealth", "byu": "brigham young",
}


def team_name(name):
    name = str(name).lower().replace("'", "").replace("’", "")
    name = re.sub(r"\bn\.\s*c\.", "nc", name)
    name = re.sub(r"[^a-z0-9]+", " ", name).strip()
    for alias, canonical in sorted(NAME_ALIASES.items(), key=lambda item: -len(item[0])):
        if name == alias or name.startswith(alias + " "):
            name = canonical + name[len(alias):]
            break
    return " ".join("st" if part in ("saint", "state") else part for part in name.split())


def resolve_team(name, candidates):
    """Resolve only a unique, high-confidence school name, never a conflicting match."""
    target = team_name(name)
    if not target:
        return None
    scores = {}
    for tid, names in candidates.items():
        scores[tid] = max((max(SequenceMatcher(None, target, team_name(n)).ratio(),
                               SequenceMatcher(None, " ".join(sorted(target.split())),
                                               " ".join(sorted(team_name(n).split()))).ratio())
                           for n in names if team_name(n)), default=0)
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    if not ranked or ranked[0][1] < .92:
        return None
    if len(ranked) > 1 and ranked[0][1] - ranked[1][1] < .05:
        return None
    return ranked[0][0]


def index_ratings(frame, candidates):
    """Retain trusted IDs and resolve otherwise unmatched Torvik names."""
    frame = frame.copy()
    def team_id(value):
        if pd.isna(value):
            return None
        text = str(value).strip()
        if not re.fullmatch(r"\d+(?:\.0+)?", text):
            return None
        return str(int(text.split(".")[0]))

    frame["team_id"] = frame["team_id"].map(team_id)
    used = set(frame.loc[frame.team_id.notna(), "team_id"])
    proposals = {}
    for index, row in frame[frame.team_id.isna()].iterrows():
        tid = resolve_team(row["team"], candidates)
        if tid and tid not in used:
            proposals.setdefault(tid, []).append(index)
    for tid, indexes in proposals.items():
        if len(indexes) == 1:
            frame.at[indexes[0], "team_id"] = tid
    frame = frame[frame.team_id.notna()]
    if frame.team_id.astype(str).duplicated().any():
        raise ValueError("Duplicated Torvik team IDs")
    return frame.set_index(frame.team_id.astype(str)).to_dict("index")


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


def rank_schedules(frame):
    frame = frame.copy()
    frame["sos"] = pd.to_numeric(frame["sos"], errors="coerce")
    frame.loc[~frame["sos"].between(0, 1, inclusive="right"), "sos"] = float("nan")
    frame["sos_rank"] = frame["sos"].rank(ascending=False, method="average")
    return frame


def live_ratings(today, candidates):
    """Load Torvik's season-ending-year CSV, not a potentially lagging mirror."""
    season = today.year + (today.month >= 7)
    request = urllib.request.Request(
        f"https://barttorvik.com/{season}_team_results.csv",
        headers={"User-Agent": "CBB-Scoring-Model"})
    with urllib.request.urlopen(request, timeout=40) as response:
        frame = pd.read_csv(io.StringIO(response.read().decode("utf-8-sig")))
    frame = frame.rename(columns={"adjoe": "adj_oe", "adjde": "adj_de", "adjt": "adj_tempo"})
    required = ["team", "adj_oe", "adj_de", "adj_tempo", "sos"]
    if not set(required).issubset(frame.columns) or len(frame) < 300:
        raise ValueError("Incomplete live Torvik season CSV")
    for key in required[1:]:
        frame[key] = pd.to_numeric(frame[key], errors="raise")
    for key in ("adj_oe", "adj_de", "adj_tempo"):
        if not frame[key].map(lambda v: math.isfinite(v) and v > 0).all():
            raise ValueError(f"Invalid live Torvik {key}")
    frame["team_id"] = None
    frame["ratings_source"] = f"barttorvik.com/{season}_team_results.csv"
    frame = rank_schedules(frame)
    teams = index_ratings(frame, candidates)
    if len(teams) < 300:
        raise ValueError("Incomplete live Torvik team-name mapping")
    return teams, frame[["adj_oe", "adj_de", "adj_tempo"]].mean(), {}


def ratings(today, candidates=None):
    try:
        return live_ratings(today, candidates or {})
    except (OSError, ValueError, KeyError) as error:
        print(f"WARNING: live Torvik unavailable; checking dated mirror: {error}", file=sys.stderr)
    return archived_ratings(today, candidates)


def archived_ratings(today, candidates=None):
    season = today.year + (today.month >= 7)
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs")
    con.execute("ATTACH 'https://basketball-data.billmill.org/ncaam/ncaam.duckdb' AS ext (READ_ONLY)")
    r = con.execute("""SELECT d.*, t.team_id FROM ext.torvik_ratings_daily d
        LEFT JOIN ext.team_seasons t ON d.season=t.season AND d.team=t.torvik_team
        WHERE d.season=?""", [season]).df()
    f = con.execute("""SELECT f.*, t.team_id FROM ext.torvik_four_factors f
        LEFT JOIN ext.team_seasons t ON f.season=t.season AND f.team=t.torvik_team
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
        if (len(frame) < 300
                or (pd.Timestamp(today) - frame[date_column].max()).days > 3):
            raise ValueError(f"Stale, incomplete or duplicated {date_column} snapshot")
    r = rank_schedules(r)
    league = r[["adj_oe", "adj_de", "adj_tempo"]].mean()
    return index_ratings(r, candidates or {}), league, index_ratings(f, candidates or {})


def game_row(event, now):
    competition = event["competitions"][0]
    competitors = competition["competitors"]
    home = next(c for c in competitors if c.get("homeAway") == "home")
    away = next(c for c in competitors if c.get("homeAway") == "away")
    return dict(game=str(event["id"]), start=event["date"], issued=now.isoformat(),
                team_a=away["team"]["displayName"], team_b=home["team"]["displayName"],
                team_a_short=away["team"].get("location") or away["team"].get("shortDisplayName") or away["team"]["displayName"],
                team_b_short=home["team"].get("location") or home["team"].get("shortDisplayName") or home["team"]["displayName"],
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


def clean(value):
    return re.sub(r"<br\s*/?>|[\r\n]+", " ", str(value), flags=re.IGNORECASE).replace("|", "&#124;")


def fmt(value, digits=1):
    return f"{float(value):.{digits}f}" if value is not None and value != "" else "—"


def compact_reason(row):
    impacts = list(row.get("injury_impacts", {}).values())
    names = [name for impact in impacts for name in impact.get("out_players", [])]
    unknown = (row.get("injury_status") != "OK" or
               any(impact.get("unknown") or impact.get("doubtful_players") or
                   (impact.get("players") and "out_players" not in impact)
                   for impact in impacts))
    def short_name(name):
        parts = str(name).split()
        return "".join(part[0] + "." for part in parts[:-1]) + parts[-1] if parts else ""

    if row.get("injury_status") != "OK":
        injury = "injuries unknown"
    elif names:
        injury = "OUT " + ", ".join(short_name(name) for name in names[:2])
        if len(names) > 2:
            injury += " +"
        if unknown:
            injury += "; unknown"
    elif unknown:
        injury = "injuries unknown"
    else:
        injury = "no starter impacts"
    steam = row.get("steam")
    movement = "steam n/a" if steam is None else f"steam {float(steam):+.1f}"
    fallback = "; fallback" if row.get("fallbacks") else ""
    return f"SOS {fmt(row.get('sos_rank'), 0)}; {movement}; {injury}{fallback}"


def confidence_key(row):
    return (-float(row.get("composite_score") or 0),
            -float(row.get("win_pct") or 0), -float(row.get("point_edge") or 0),
            timestamp(row["start"]), str(row["game"]))


def parlays(rows):
    """Build ranked, globally non-overlapping tickets from actionable plays."""
    selected, games, teams = [], set(), set()
    for row in sorted(rows, key=confidence_key):
        ids = set(map(str, row.get("team_ids", [])))
        if len(ids) != 2 or row["game"] in games or ids & teams:
            continue
        selected.append(row)
        games.add(row["game"])
        teams.update(ids)
    tickets = []
    while len(selected) >= 2:
        size = min(4, len(selected))
        if len(selected) - size == 1:
            size -= 1
        tickets.append(selected[:size])
        selected = selected[size:]
    return tickets


def render(rows, history, today, legacy_path=Path("data/cbb_settled_log.csv"), school_names=None, *, now=None):
    now = now if now is not None else datetime.now(timezone.utc)
    counts = scorecard(history, legacy_path)
    lines = ["# CBB Slate", "", f"Report date: {today.isoformat()} (America/New_York).", "",
             "## PLAY vs. PASS Performance Scorecard", "",
             "| Decision | Wins | Losses | Pushes |", "|---|---:|---:|---:|"]
    for decision, c in counts.items():
        lines.append(f"| {decision} | {c['WIN']} | {c['LOSS']} | {c['PUSH']} |")
    lines += ["", "Historical PLAY includes graded legacy selections; legacy PASS results are unavailable.",
              "[Full audit](full_audit.md)", "",
              "## Today's Over Totals", ""]
    upcoming_rows = [r for r in rows if r.get("status") not in ("final", "cancelled", "postponed")
                     and timestamp(r["start"]) > now
                     and timestamp(r["start"]).astimezone(ET).date() == today]
    unscored = sum(1 for r in upcoming_rows if r.get("total") is None)
    if unscored:
        lines += [f"{unscored} upcoming games could not be scored; see the full audit for missing inputs.", ""]
    no_market = sum(1 for r in upcoming_rows
                    if r.get("total") is not None and r.get("main_total") is None)
    if no_market:
        lines += [f"{no_market} upcoming games have no sportsbook total yet; "
                  "see the full audit for projections.", ""]
    header = ["| Rank | Start ET | Matchup | Main | Buy-Down / Odds | Proj | Eff/Pace | Win % | Edge | Score | Decision | Reason |",
              "|---:|---|---|---:|---|---:|---|---:|---|---:|---|---|"]
    school_names = school_names or {}

    def matchup(r):
        ids = r.get("team_ids", ["", ""])
        away = school_names.get(str(ids[0])) or r.get("team_a_short") or r["team_a"]
        home = school_names.get(str(ids[1])) or r.get("team_b_short") or r["team_b"]
        return away + " @ " + home

    def table(group):
        if not group:
            return ["No qualifying CBB Over plays on today's slate."]
        result = header.copy()
        for r in sorted(group, key=lambda x: timestamp(x["start"])):
            local = timestamp(r["start"]).astimezone(ET)
            start = local.strftime("%I:%M %p").lstrip("0")
            start = start.replace(" 0", " ")
            pick = f"Over {fmt(r.get('line'))}"
            if r.get("price") is not None:
                book = {"fanduel": "FD", "draftkings": "DK"}.get(
                    r.get("alternate_provider"), r.get("alternate_provider", ""))
                pick += f" ({float(r['price']):+.0f} {book})"
                if r.get("alternate_price_assumed"):
                    pick += " [assumed price]"
            edge = "—"
            if r.get("point_edge") is not None and r.get("prob_edge", r.get("edge")) is not None:
                edge = f"{float(r['point_edge']):+.1f} pts / {float(r.get('prob_edge', r.get('edge'))):+.1f}%"
            win = "—" if r.get("win_pct") is None else f"{float(r['win_pct']):.1f}%"
            efficiency = f"{fmt(r.get('offense'))}/{fmt(r.get('pace'))}"
            cells = [ranks[r["game"]], start, matchup(r), fmt(r.get("main_total")), pick,
                     fmt(r.get("total")), efficiency, win, edge, fmt(r.get("composite_score"), 1),
                     f"PLAY ({r['tier']})", compact_reason(r)]
            result.append("| " + " | ".join(clean(x) for x in cells) + " |")
        return result
    active = [r for r in upcoming_rows if r.get("status") not in ("final", "cancelled", "postponed")
              and r.get("decision") == "PLAY"
              and r.get("tier") in ("TOP PRIORITY", "STRONG LEAN", "LEAN")
              and timestamp(r["start"]) > now]
    ranks = {r["game"]: i for i, r in enumerate(sorted(active, key=confidence_key), 1)}
    lines += table([r for r in active if timestamp(r["start"]).astimezone(ET).date() == today])
    lines += ["", "## Ranked zero-overlap parlays", ""]
    tickets = parlays(active)
    if not tickets:
        lines.append("No qualifying zero-overlap parlays.")
    for index, ticket in enumerate(tickets, 1):
        lines += [f"### Parlay {index}", "", "| Start ET | Matchup | Pick / Odds |",
                  "|---|---|---|"]
        for r in sorted(ticket, key=lambda x: timestamp(x["start"])):
            start = timestamp(r["start"]).astimezone(ET).strftime("%b %d %I:%M %p").replace(" 0", " ")
            pick = f"Over {fmt(r['line'])} ({float(r['price']):+.0f}, {r['alternate_provider']})"
            if r.get("alternate_price_assumed"):
                pick += " [assumed price]"
            lines.append("| " + " | ".join(clean(x) for x in (start, matchup(r), pick)) + " |")
        lines.append("")
    passes = [r for r in upcoming_rows
              if r.get("main_total") is not None and r.get("decision") != "PLAY"]
    if passes:
        lines += ["", "## PASS Games With a Market Total", "",
                  "| Start ET | Matchup | Main | Proj | Proj − Main | Score | Decision | Reason |",
                  "|---|---|---:|---:|---:|---:|---|---|"]
        for r in sorted(passes, key=lambda x: timestamp(x["start"])):
            start = timestamp(r["start"]).astimezone(ET).strftime("%b %d %I:%M %p").replace(" 0", " ")
            gap = f"{float(r['total']) - float(r['main_total']):+.1f}" if r.get("total") is not None else "—"
            reason = (r.get("reason", "no qualifying buy-down line") if r.get("line") is None
                      else "score below play threshold")
            if r.get("alternate_price_assumed"):
                reason += "; DK -165 price assumed"
            cells = (start, matchup(r), fmt(r["main_total"]), fmt(r.get("total")), gap,
                     fmt(r.get("composite_score")), "PASS", reason)
            lines.append("| " + " | ".join(clean(x) for x in cells) + " |")
    return "\n".join(lines) + "\n"


def render_audit(rows):
    fields = ("game", "start", "issued", "team_a", "team_b", "status", "score_a", "score_b",
              "pace", "offense", "sos_rank", "steam", "total", "line", "price", "alternate_provider", "point_edge", "prob_edge", "edge", "win_pct",
              "composite_score", "score_components", "projection_source", "alternate_price_assumed",
              "tier", "decision", "reason", "fallbacks", "injury_status", "injury_impacts")
    lines = ["# Full CBB Slate Audit", "", "Every evaluated game; detailed records are in [daily_slate.json](daily_slate.json).", "",
             "| " + " | ".join(fields) + " |", "| " + " | ".join("---" for _ in fields) + " |"]
    for row in sorted(rows, key=lambda r: timestamp(r["start"])):
        values = [json.dumps(row[field], ensure_ascii=False) if isinstance(row.get(field), (dict, list))
                  else row.get(field, "") for field in fields]
        lines.append("| " + " | ".join(clean(value if value is not None else "") for value in values) + " |")
    return "\n".join(lines) + "\n"


def build_slate(events, prior, now, teams, league, sos, factors, odds, injuries, injury_status,
                school_conferences=None, ratings_error=None):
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
            row = dict(old[row["game"]], status=status,
                       team_a_short=row["team_a_short"], team_b_short=row["team_b_short"])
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
        fallbacks = []
        current = odds.get(row["game"])
        projection_source = "Torvik"
        if ratings_error:
            fallbacks.append("Torvik feed unavailable: " + ratings_error)
        try:
            a, b, pace = continuous_model.project(row["team_ids"], teams, league, sos, factors)
            offense = sum(float(teams[tid]["adj_oe"]) for tid in row["team_ids"]) / 2
        except (KeyError, ValueError, TypeError, OverflowError, ZeroDivisionError, AttributeError) as error:
            projection_source = "ESPN"
            fallbacks.append(f"ESPN box-score efficiency/pace projection: {error}")
            projections = []
            valid_ratings = []
            for tid in row["team_ids"]:
                team = teams.get(tid, {})
                season = [team.get(k) for k in ("adj_oe", "adj_de", "adj_tempo")]
                valid = all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0
                            for v in season)
                valid_ratings.append(valid)
                projections.append(sos.project_team(tid, season if valid else None))
                if not sos.hist.get(tid) and not valid:
                    fallbacks.append(f"{tid}: no ESPN box-score history")
            u, v = projections
            pace = 2 * u[2] * v[2] / (u[2] + v[2])
            has_ratings = all(valid_ratings)
            efficiency = ((float(league["adj_oe"]) + float(league["adj_de"])) / 2
                          if has_ratings else sos.league)
            a = pace * u[0] * v[1] / (100 * efficiency)
            b = pace * v[0] * u[1] / (100 * efficiency)
            offense = (u[0] + v[0]) / 2
            if has_ratings:
                projection_source = "Torvik+ESPN"
                row["ratings_sources"] = [teams[tid].get("ratings_source", "dated Torvik mirror")
                                          for tid in row["team_ids"]]
            if not has_ratings and any(not sos.hist.get(tid) for tid in row["team_ids"]):
                projection_source = "market"
                if current:
                    a = b = float(current["main_total"]) / 2
                    pace = sos.tempo if sos.prior else None
                    offense = 100 * (a + b) / (2 * pace) if pace else None
                    fallbacks.append("Missing team history: live market total anchor")
                else:
                    a = b = pace = offense = None
        ranks, power = [], []
        for tid in row["team_ids"]:
            team = teams.get(tid, {})
            try:
                rank = float(team.get("sos_rank"))
                if not math.isfinite(rank) or rank < 1:
                    raise ValueError("invalid rank")
            except (TypeError, ValueError):
                rank = 180.0
                fallbacks.append(f"{tid}: neutral Torvik SOS rank 180")
            ranks.append(rank)
            conf = team.get("conf")
            if not isinstance(conf, str) or not conf.strip():
                school_conf = (school_conferences or {}).get(tid)
                if school_conf:
                    conf = CONFERENCES.get(school_conf, school_conf)
                    fallbacks.append(f"{tid}: ESPN conference")
                else:
                    power.append(.5)
                    fallbacks.append(f"{tid}: neutral conference share")
                    continue
            power.append(float(conf in POWER_CONFERENCES))
        row.update(score_a=a, score_b=b, pace=pace, sos_rank=sum(ranks) / 2,
                   offense=offense, power_share=sum(power) / 2, fallbacks=fallbacks,
                   projection_source=projection_source)
        if fallbacks:
            print(f"WARNING: game {row['game']} fallback: {'; '.join(fallbacks)}", file=sys.stderr)
        previous = old.get(row["game"], {})
        row["steam"] = None
        if (current and current.get("market_updated") and previous.get("market_updated")
                and previous.get("market_provider") == current.get("provider")
                and previous.get("main_total") is not None
                and timestamp(previous["issued"]) < now
                and timestamp(previous["market_updated"]) < timestamp(current["market_updated"])):
            row["steam"] = float(current["main_total"]) - float(previous["main_total"])
        result = continuous_model.evaluate(row, current, injuries)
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
    with SCHOOLS.open(newline="") as f:
        schools = {row["id"]: row for row in csv.DictReader(f)}
    candidates = {tid: [school["name"]] for tid, school in schools.items()}
    for event in events.values():
        for competitor in event["competitions"][0]["competitors"]:
            team = competitor["team"]
            names = candidates.setdefault(str(team["id"]), [])
            names.extend(team[key] for key in ("location", "shortDisplayName", "displayName")
                         if team.get(key))
    ratings_error = None
    try:
        teams, league, factors = ratings(today, candidates)
    except (duckdb.Error, OSError, ValueError, KeyError) as error:
        ratings_error = f"{type(error).__name__}: {error}"
        print(f"WARNING: Torvik ratings unavailable: {ratings_error}", file=sys.stderr)
        teams, league, factors = {}, {}, {}
    box = pd.read_csv("model/team_box.csv", dtype={"team": str, "game": str, "opponent": str})
    season_start = f"{today.year if today.month >= 7 else today.year - 1}-07-01"
    box = box[(box["date"] >= season_start) & (box["date"] < today.isoformat())]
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
    alt_audit = fetch_play_alternates(matched)
    print(json.dumps({"odds": usage, "injuries": injury_status, "matches": match_audit, "alternates": alt_audit}))
    prior_path = ROOT / "daily_slate.json"
    prior = json.loads(prior_path.read_text()) if prior_path.exists() else []
    rows = build_slate(slate_events, prior, now, teams, league, sos, factors, matched, impacts,
                       injury_status, {tid: school.get("conference") for tid, school in schools.items()},
                       ratings_error)
    school_names = {tid: school["name"] for tid, school in schools.items()}
    write_history(history_path, history, rows)
    (ROOT / "daily_slate.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    (ROOT / "README.md").write_text(render(rows, history, today, school_names=school_names, now=now))
    (ROOT / "full_audit.md").write_text(render_audit(rows))


if __name__ == "__main__":
    main()
