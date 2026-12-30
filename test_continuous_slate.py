import csv
import io
import json
import math
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

import continuous_model as model
import continuous_slate as slate
import espn_injuries
from v16_fallback import SOS
from v16_live_odds import fetch_play_alternates


def fixtures():
    history = dict(adjoff=110., adjdef=105., pace=70., efg=.50, opp_efg=.50,
                   tov=.18, opp_tov=.18, orb_rate=.30, opp_orb_rate=.30,
                   ftr=.30, opp_ftr=.30)
    sos = SOS(pd.DataFrame(columns=["date", "game"]), "2026-12-29")
    sos.hist["1"] = [history.copy() for _ in range(10)]
    sos.hist["2"] = [history.copy() for _ in range(10)]
    ratings = {i: dict(adj_oe=110., adj_de=105., adj_tempo=70.) for i in ("1", "2")}
    factors = {i: dict(efg_pct=.5, opp_efg_pct=.5, tov_pct=.18, opp_tov_pct=.18,
                       oreb_pct=.3, opp_oreb_pct=.3, ft_rate=.3, opp_ft_rate=.3)
               for i in ("1", "2")}
    return sos, ratings, factors, dict(adj_oe=105., adj_de=105.)


def test_blend_horizons_and_tempo_efficiency_interaction():
    assert model.blend(100, [{"x": 100}]*5 + [{"x": 120}]*5, "x") == pytest.approx(106.5)
    sos, teams, factors, league = fixtures()
    def project():
        return model.project(["1", "2"], teams, league, sos, factors)
    baseline = project()
    for tid in teams:
        teams[tid]["adj_tempo"] = 60
        teams[tid]["adj_oe"] = 95
        factors[tid]["efg_pct"] = factors[tid]["opp_efg_pct"] = .43
        for game in sos.hist[tid]:
            game.update(pace=60, adjoff=95, efg=.43, opp_efg=.43)
    slow = project()
    assert slow[2] < 65.5
    assert sum(slow[:2]) < sum(baseline[:2]) - 20
    for tid in teams:
        teams[tid]["adj_tempo"] = 76
        factors[tid]["efg_pct"] = factors[tid]["opp_efg_pct"] = .56
        factors[tid]["ft_rate"] = factors[tid]["opp_ft_rate"] = .42
        for game in sos.hist[tid]:
            game.update(pace=76, efg=.56, opp_efg=.56, ftr=.42, opp_ftr=.42)
    fast = project()
    assert fast[2] >= 69.5
    assert sum(fast[:2]) > sum(slow[:2]) + 25


def test_weak_opponent_history_regresses_inflated_projection():
    sos, teams, factors, league = fixtures()
    for tid in teams:
        teams[tid]["adj_oe"] = 120
        factors[tid]["efg_pct"] = factors[tid]["opp_efg_pct"] = .57
        for game in sos.hist[tid]:
            game.update(adjoff=120, efg=.57, opp_efg=.57, opponent_def=105)
    strong = model.project(["1", "2"], teams, league, sos, factors)
    for tid in teams:
        for game in sos.hist[tid]:
            game["opponent_def"] = 115
    weak = model.project(["1", "2"], teams, league, sos, factors)
    assert sum(weak[:2]) < sum(strong[:2])
    assert weak[2] == strong[2]


def test_probability_and_smooth_spread_no_upper_downgrade():
    row = dict(team_ids=["1", "2"], score_a=90., score_b=90., pace=72.)
    odds = dict(main_total=140., spread=11.5,
                offered_alternate=dict(line=136.5, price=-110, provider="draftkings"))
    high = model.evaluate(row, odds, {})
    assert high["decision"] == "PLAY"
    assert high["tier"] == "TOP PRIORITY"
    assert high["point_edge"] == pytest.approx(11.5)
    assert high["prob_edge"] == pytest.approx(high["edge"])
    assert high["win_pct"] == pytest.approx(100*.5*(1+math.erf(11.5/(11.5*math.sqrt(2)))))
    for spread in (11.5, 12, 12.01, 20, 30):
        result = model.evaluate(row, dict(odds, spread=spread), {})
        assert result["total"] == pytest.approx(148 - .25*max(0, spread-11.5))
        assert result["decision"] == "PLAY"
    unknown = model.evaluate(row, dict(odds, offered_alternate=None), {})
    assert unknown["decision"] == "PASS"
    assert unknown["edge"] is None and unknown["price"] is None
    assert unknown["point_edge"] is None and unknown["line"] is None
    assert unknown["reason"] == "No valid offered alt line"


@pytest.mark.parametrize(("point_edge", "win_pct", "price", "expected"), [
    (7, 63, -165, "TOP PRIORITY"),
    (6.999, 80, -165, "STRONG LEAN"),
    (5.5, 60, -165, "STRONG LEAN"),
    (5.499, 80, -165, "LEAN"),
    (5, 58, -165, "LEAN"),
    (5, 57.99, -165, "PASS"),
    (5, 62, -165.01, "PASS"),
    (3.499, 80, -110, "PASS"),
    (3.5, 57.99, -110, "PASS"),
    (3.5, 58, -166, "PASS"),
    (8, 80, 110, "TOP PRIORITY"),
])
def test_point_edge_tier_thresholds(point_edge, win_pct, price, expected):
    assert model.grade(point_edge, win_pct, price) == expected


def test_high_probability_edge_does_not_replace_point_edge():
    row = dict(team_ids=["1", "2"], score_a=69., score_b=69., pace=70.)
    odds = dict(main_total=140, spread=0,
                offered_alternate=dict(line=137, price=1000, provider="fanduel"))
    result = model.evaluate(row, odds, {})
    assert result["point_edge"] == pytest.approx(2.6)
    assert result["prob_edge"] > 40
    assert result["tier"] == result["decision"] == "PASS"


def test_injury_parser_roles_and_adjustments():
    payload = {"injuries": [None, [], {"id": "1", "injuries": [
        {"status": "Out", "athlete": {"id": "p", "displayName": "Guard", "position": {"abbreviation": "G"}}},
        {"status": "Doubtful", "athlete": {"id": "q", "displayName": "Center"}},
        {"status": "Questionable", "athlete": {"id": "r"}}, [], None,
    ]}, {"id": "2", "injuries": {}}, "bad"]}
    records = espn_injuries.parse(payload)
    assert [r["player_id"] for r in records] == ["p", "q"]
    roles = {("1", "p"): [dict(starter=True, points=18, assists=5, blocks=.1, steals=.3)],
             ("1", "q"): [dict(starter=True, points=2, assists=1, blocks=2, steals=.2)]}
    impacts = espn_injuries.adjustments(records, roles)
    assert impacts["1"]["own"] == pytest.approx(-4.41)
    assert impacts["1"]["opponent"] == pytest.approx(2.6)
    row = dict(team_ids=["1", "2"], score_a=70., score_b=70., pace=70.)
    result = model.evaluate(row, None, impacts)
    assert result["score_a"] == pytest.approx(65.59)
    assert result["score_b"] == pytest.approx(72.6)
    assert espn_injuries.adjustments(records, {})["1"]["unknown"] == ["Guard", "Center"]
    with pytest.raises(ValueError):
        espn_injuries.parse({"injuries": {}})


def test_starter_roles_use_pre_slate_games_only():
    box = pd.DataFrame([dict(date="2026-12-28", team="1", game="g1"),
                        dict(date="2026-12-29", team="1", game="g2")])
    records = [dict(team_id="1", player_id="p", name="Guard", position="G")]
    game = {"boxscore": {"players": [{"team": {"id": "1"}, "statistics": [{
        "labels": ["PTS", "AST", "BLK", "STL"],
        "athletes": [{"athlete": {"id": "p"}, "starter": True, "stats": ["18", "5", "0", "1"]}]}]}]}}
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "game-g1.json").write_text(json.dumps(game))
        (root / "game-g2.json").write_text(json.dumps(game))
        roles = espn_injuries.player_roles(records, box, "2026-12-29", root)
    assert len(roles[("1", "p")]) == 1
    assert espn_injuries.adjustments(records, roles)["1"]["own"] == pytest.approx(-4.41)


def test_offered_alternates_use_both_books_and_window():
    class Response(io.BytesIO):
        headers = {}
    event = {"id": "evt", "bookmakers": [
        {"key": "fanduel", "markets": [{"key": "alternate_totals", "outcomes": [
            {"name": "Over", "point": 137.5, "price": -165},
            {"name": "Over", "point": 136.49, "price": 100}]}]},
        {"key": "draftkings", "markets": [{"key": "alternate_totals", "outcomes": [
            {"name": "Over", "point": 137, "price": -150}]}]}]}
    matched = {"g": {"event_id": "evt", "main_total": 140}}
    with patch.dict("os.environ", {"ODDS_API_KEY": "test"}), \
         patch("v16_live_odds.urllib.request.urlopen", return_value=Response(json.dumps(event).encode())) as req:
        assert fetch_play_alternates(matched)[0]["status"] == "OFFERED"
    assert "bookmakers=fanduel%2Cdraftkings" in req.call_args.args[0]
    assert matched["g"]["offered_alternate"]["provider"] == "draftkings"
    assert matched["g"]["offered_alternate"]["line"] == 137


def test_alt_boundaries_price_and_fail_closed():
    class Response(io.BytesIO):
        headers = {}
    def run(outcomes, event_id="evt"):
        event = {"id": event_id, "bookmakers": [{"key": "draftkings", "markets": [
            {"key": "alternate_totals", "outcomes": outcomes}]}]}
        matched = {"g": dict(event_id="evt", main_total=140,
                             offered_alternate=dict(line=137, price=-110, provider="fanduel"))}
        with patch.dict("os.environ", {"ODDS_API_KEY": "test"}), \
             patch("v16_live_odds.urllib.request.urlopen", return_value=Response(json.dumps(event).encode())):
            audit = fetch_play_alternates(matched)
        return matched["g"], audit[0]
    for line in (136.5, 137.5):
        odds, audit = run([dict(name="Over", point=line, price=-165)])
        assert audit["status"] == "OFFERED"
        assert odds["offered_alternate"]["line"] == line
    for outcome in (dict(name="Over", point=136.49, price=-110),
                    dict(name="Over", point=137.51, price=-110),
                    dict(name="Over", point=137, price=-170),
                    dict(name="Under", point=137, price=-110)):
        odds, audit = run([outcome])
        assert audit["status"] == "NO_ALT_LINE" and "offered_alternate" not in odds
    odds, audit = run([dict(name="Over", point=137, price=-110)], "wrong")
    assert audit["status"] == "FETCH_ERROR" and "offered_alternate" not in odds


def event(game, start, status="STATUS_SCHEDULED", completed=False):
    return {"id": game, "date": start.isoformat(), "status": {"type": {"name": status, "completed": completed}},
            "competitions": [{"competitors": [
                {"homeAway": "home", "team": {"id": "2", "displayName": "Home"}, "score": "70"},
                {"homeAway": "away", "team": {"id": "1", "displayName": "Away"}, "score": "80"}]}]}


def test_started_final_upcoming_reporting_and_history():
    now = datetime(2026, 12, 29, 20, tzinfo=timezone.utc)
    sos, teams, factors, league = fixtures()
    today = event("started", now-timedelta(hours=1))
    final = event("final", now-timedelta(hours=3), "STATUS_FINAL", True)
    future = event("upcoming", now+timedelta(days=1))
    far = event("far", now+timedelta(hours=73))
    prior = dict(slate.game_row(today, now-timedelta(hours=2)), score_a=70, score_b=72,
                 total=142, decision="PLAY", tier="TOP PRIORITY", reason="preserved", line=137)
    rows = slate.build_slate([today, final, future, far], [prior], now, teams, league, sos,
                             factors, {}, {}, "OK")
    assert [r["game"] for r in rows] == ["started", "upcoming"]
    assert rows[0]["reason"] == "preserved"
    assert rows[1]["decision"] == "PASS"
    text = slate.render(rows, [], now.astimezone(slate.ET).date(), Path("/nonexistent"), now=now)
    assert text.index("PLAY vs. PASS") < text.index("Today's Over") < text.index("Upcoming CBB")
    assert "Away @ Home" not in text
    assert "| started |" in slate.render_audit(rows)
    assert "No qualifying upcoming CBB Over plays." in text
    assert all(len(line.split("|")) == 7 for line in text.splitlines() if "Away @ Home" in line)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "history.csv"
        history = []
        slate.write_history(path, history, rows)
        slate.write_history(path, history, rows)
        with path.open() as f:
            assert len(list(csv.DictReader(f))) == 2
        slate.settle(history, {"started": event("started", now-timedelta(hours=1), "STATUS_FINAL", True)})
        assert history[0]["result"] == "WIN"
        assert slate.scorecard(history, Path("/nonexistent"))["PLAY"]["WIN"] == 1


def test_main_exports_every_evaluated_game_and_settles_history():
    now = datetime.now(timezone.utc)
    sos, teams, factors, league = fixtures()
    games = [event("a", now+timedelta(hours=1)), event("b", now+timedelta(hours=2))]
    for game in games:
        for competitor in game["competitions"][0]["competitors"]:
            competitor["team"]["displayName"] += " Tigers"
    box = pd.DataFrame(columns=["date", "team", "game", "opponent"])
    odds = {"a": dict(main_total=130, spread=15,
                      offered_alternate=dict(line=127, price=-110, provider="fanduel"))}
    with tempfile.TemporaryDirectory() as directory, \
         patch.object(slate, "ROOT", Path(directory)), \
         patch.object(slate, "scoreboard", side_effect=lambda day: games if day == now.astimezone(slate.ET).date() else []), \
         patch.object(slate, "ratings", return_value=(teams, league, factors)), \
         patch.object(slate.pd, "read_csv", return_value=box), \
         patch.object(slate, "SOS", return_value=sos), \
         patch.object(slate.espn_injuries, "fetch", return_value=[]), \
         patch.object(slate, "fetch", return_value=([], {"status": "OK"})), \
         patch.object(slate, "match", return_value=(odds, [])), \
         patch.object(slate, "fetch_play_alternates", return_value=[]), \
         patch.object(slate, "SCHOOLS", Path(directory) / "schools.csv"):
        slate.SCHOOLS.write_text("id,name\n1,Away\n2,Home\n")
        slate.main()
        rows = json.loads((Path(directory) / "daily_slate.json").read_text())
        history = slate.read_history(Path(directory) / "history_log.csv")
        report = (Path(directory) / "README.md").read_text()
        audit = (Path(directory) / "full_audit.md").read_text()
    assert {row["game"] for row in rows} == {"a", "b"}
    assert {row["decision"] for row in rows} == {"PLAY", "PASS"}
    assert len(history) == len(rows)
    assert report.count("Away @ Home") == 1
    assert audit.count("Away Tigers | Home Tigers") == 2
    assert "| PLAY |" in audit and "| PASS |" in audit


def test_compact_play_rows_are_sorted_and_audit_includes_every_game():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    today = now.astimezone(slate.ET).date()
    def row(game, start, decision="PLAY", **kwargs):
        return dict(game=game, start=start, team_a="Maine Black Bears",
                    team_b="Brown Bears", team_a_short="Maine", team_b_short="Brown",
                    team_ids=["1", "2"], status="active", decision=decision,
                    tier="TOP PRIORITY" if decision == "PLAY" else "PASS",
                    reason="No reported starter impacts; verbose projection",
                    pace=71.4, point_edge=5.4, prob_edge=11.2, edge=11.2,
                    score_a=73, score_b=69, total=142, main_total=140,
                    win_pct=64.1,
                    injury_status="OK", injury_impacts={},
                    line=140, price=-110, alternate_provider="book", **kwargs)
    early = row("early", "2026-12-29T22:00:00Z")
    late = row("late", "2026-12-30T00:00:00Z")
    upcoming = row("upcoming", "2026-12-31T00:00:00Z")
    passed = row("passed", "2026-12-29T23:00:00Z", "PASS")
    started = row("started", "2026-12-29T20:59:00Z")
    at_tip = row("at_tip", now.isoformat())
    text = slate.render([late, passed, upcoming, early, started, at_tip], [], today, Path("/nonexistent"), now=now)
    today_text, future_text = text.split("## Upcoming CBB Slate (Next 72 Hours)")
    assert today_text.index("5:00 PM") < today_text.index("7:00 PM")
    assert "Dec 30 7:00 PM" in future_text
    assert text.count("Maine @ Brown") == 3
    assert "Black Bears" not in text and "verbose projection" not in text
    assert "Full rosters" not in text
    assert "| Proj | Pick / Odds | Win % | Edge | Decision | Reason |" in text
    assert "5.4 pts / +11.2%" in text
    assert "tempo 71.4 poss; off 102.2/96.6 pts/100; model +2.0 vs market" in text
    assert all("<br" not in line.lower() and len(line.split("|")) == 11
               for line in text.splitlines() if "Maine @ Brown" in line)
    audit = slate.render_audit([late, passed, upcoming, early, started, at_tip])
    assert all(f"| {game} |" in audit for game in ("early", "late", "passed", "upcoming", "started", "at_tip"))
    assert "verbose projection" in audit and "| PASS |" in audit
    empty = slate.render([passed, upcoming], [], today, Path("/nonexistent"), now=now)
    assert "No qualifying CBB Over plays on today's slate." in empty
    assert empty.count("Maine @ Brown") == 1
    early["team_a_short"] = "Maine<br>Black\nBears"
    sanitized = slate.render([early], [], today, Path("/nonexistent"), now=now)
    assert "Maine Black Bears @ Brown" in sanitized
    assert "<br>" not in sanitized


def test_compact_reason_only_labels_confirmed_out_starters():
    records = [
        dict(team_id="1", player_id="a", name="Jane Smith", status="Out"),
        dict(team_id="1", player_id="b", name="Jo Brown", status="Doubtful"),
    ]
    roles = {("1", p): [dict(starter=True, points=10, assists=0, blocks=0, steals=0)]
             for p in ("a", "b")}
    impacts = espn_injuries.adjustments(records, roles)
    row = dict(injury_status="OK", injury_impacts=impacts, pace=72.1, point_edge=5.3, prob_edge=7.1)
    assert slate.compact_reason(row) == "tempo 72.1 poss; ESPN OUT: J.Smith; status unknown"
    assert "Brown" not in slate.compact_reason(row)
    row["injury_impacts"] = {}
    row["injury_status"] = "UNAVAILABLE"
    assert "ESPN report unavailable" in slate.compact_reason(row)


def test_top_priority_cap_demotes_excess_plays():
    rows = [dict(game=str(i), decision="PLAY", tier="TOP PRIORITY",
                 win_pct=80-i, point_edge=8-i, start=f"2026-12-30T{i:02}:00:00Z")
            for i in range(5)]
    rows.append(dict(game="next-day", decision="PLAY", tier="TOP PRIORITY",
                     win_pct=70, point_edge=7, start="2026-12-31T12:00:00Z"))
    slate.cap_top_priority(rows)
    assert [row["tier"] for row in rows[:5]].count("TOP PRIORITY") == 4
    assert [row["tier"] for row in rows].count("STRONG LEAN") == 1
    assert rows[-1]["tier"] == "TOP PRIORITY"


def test_parlays_do_not_reuse_teams_or_games_and_ranks_remain_chronological():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    def row(game, ids, hour, win):
        return dict(game=game, team_ids=ids, team_a="Away " + game, team_b="Home " + game,
                    start=(now + timedelta(hours=hour)).isoformat(), status="active",
                    decision="PLAY", tier="TOP PRIORITY", win_pct=win, point_edge=6,
                    total=150, line=144, price=-150, alternate_provider="draftkings",
                    injury_status="OK", injury_impacts={})
    rows = [row("a", ["1", "2"], 3, 80), row("b", ["3", "4"], 1, 70),
            row("c", ["5", "6"], 2, 75), row("d", ["1", "7"], 4, 65),
            row("e", ["8", "9"], 5, 64), row("f", ["10", "11"], 6, 63)]
    tickets = slate.parlays(rows)
    legs = [leg for ticket in tickets for leg in ticket]
    assert len(tickets) == 2 and len(legs) == 5
    assert len({team for leg in legs for team in leg["team_ids"]}) == 2 * len(legs)
    text = slate.render(rows, [], now.astimezone(slate.ET).date(), Path("/nonexistent"), now=now)
    straight = text.split("## Upcoming")[0]
    assert straight.index("| 3 | 5:00 PM | Away b") < straight.index("| 2 | 6:00 PM | Away c")
    assert straight.index("| 2 | 6:00 PM | Away c") < straight.index("| 1 | 7:00 PM | Away a")
