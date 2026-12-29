"""ESPN injury adapter and starter impact estimates from archived box scores."""
import json
import urllib.request
from collections import defaultdict
from pathlib import Path

URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/injuries"


def parse(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("injuries"), list):
        raise ValueError("Invalid ESPN injuries payload")
    result = []
    for team in payload["injuries"]:
        if not isinstance(team, dict) or team.get("id") is None:
            continue
        entries = team.get("injuries")
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            athlete = entry.get("athlete")
            status = entry.get("status")
            if not isinstance(athlete, dict) or athlete.get("id") is None or not isinstance(status, str):
                continue
            if status.strip().lower() not in ("out", "doubtful"):
                continue
            position = athlete.get("position")
            result.append(dict(team_id=str(team["id"]), player_id=str(athlete["id"]),
                               name=str(athlete.get("displayName", athlete["id"])),
                               status=status, position=position.get("abbreviation", "") if isinstance(position, dict) else ""))
    return list({(r["team_id"], r["player_id"]): r for r in result}.values())


def fetch():
    with urllib.request.urlopen(URL, timeout=60) as response:
        return parse(json.load(response))


def player_roles(records, box, cutoff, data_dir=Path("data")):
    """Estimate starter roles using only archived games before the ET slate date."""
    ids = {r["player_id"] for r in records}
    teams = {r["team_id"] for r in records}
    stats = defaultdict(list)
    games = box[(box["date"] < str(cutoff)) & box["team"].astype(str).isin(teams)]
    games = games.sort_values("date").groupby("team").tail(10)
    for game in games["game"].astype(str).unique():
        path = data_dir / f"game-{game}.json"
        if not path.exists():
            continue
        with path.open() as f:
            payload = json.load(f)
        for group in payload.get("boxscore", {}).get("players", []):
            team_id = str(group.get("team", {}).get("id", ""))
            if team_id not in teams:
                continue
            for category in group.get("statistics", []):
                labels = category.get("labels", [])
                for player in category.get("athletes", []):
                    athlete = player.get("athlete", {})
                    pid = str(athlete.get("id", ""))
                    if pid not in ids or player.get("didNotPlay"):
                        continue
                    values = dict(zip(labels, player.get("stats", [])))
                    try:
                        stats[(team_id, pid)].append(dict(
                            starter=bool(player.get("starter")),
                            points=float(values.get("PTS", 0)), assists=float(values.get("AST", 0)),
                            blocks=float(values.get("BLK", 0)), steals=float(values.get("STL", 0))))
                    except (TypeError, ValueError):
                        continue
    return stats


def adjustments(records, roles):
    result = defaultdict(lambda: {"own": 0.0, "opponent": 0.0, "players": [], "out_players": [],
                                  "doubtful_players": [], "unknown": []})
    for player in records:
        team, pid = player["team_id"], player["player_id"]
        history = roles.get((team, pid), [])
        if not history:
            result[team]["unknown"].append(player["name"])
            continue
        if sum(x["starter"] for x in history) / len(history) < .5:
            continue
        avg = lambda key: sum(x[key] for x in history) / len(history)
        points, assists = avg("points"), avg("assists")
        blocks, steals = avg("blocks"), avg("steals")
        own = -min(4.5, max(1.5, 1.5 + .12*points + .15*assists)) if points >= 8 or assists >= 3 else 0
        opponent = min(3.0, 1.5 + .5*(blocks + steals)) if blocks >= .8 or steals >= 1 else 0
        result[team]["own"] += own
        result[team]["opponent"] += opponent
        result[team]["players"].append(player["name"])
        if player.get("status", "").strip().lower() == "out":
            result[team]["out_players"].append(player["name"])
        else:
            result[team]["doubtful_players"].append(player["name"])
    return dict(result)
