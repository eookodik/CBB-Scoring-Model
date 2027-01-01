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
    history = dict(off=110., deff=105., adjoff=110., adjdef=105., opponent_def=105.,
                   pace=70., efg=.50, opp_efg=.50,
                   tov=.18, opp_tov=.18, orb_rate=.30, opp_orb_rate=.30,
                   ftr=.30, opp_ftr=.30)
    sos = SOS(pd.DataFrame(columns=["date", "game"]), "2026-12-29")
    sos.hist["1"] = [history.copy() for _ in range(10)]
    sos.hist["2"] = [history.copy() for _ in range(10)]
    ratings = {i: dict(adj_oe=110., adj_de=105., adj_tempo=70., sos_rank=120., conf="ACC")
               for i in ("1", "2")}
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
    row = dict(team_ids=["1", "2"], score_a=90., score_b=90., pace=72.,
               offense=115., sos_rank=120., power_share=0.)
    odds = dict(main_total=140., spread=11.5,
                offered_alternate=dict(line=136.5, price=-110, provider="draftkings"))
    high = model.evaluate(row, odds, {})
    assert high["total"] == pytest.approx(140.)
    assert high["point_edge"] == pytest.approx(3.5)
    assert high["prob_edge"] == pytest.approx(high["edge"])
    assert high["win_pct"] == pytest.approx(100*.5*(1+math.erf(3.5/(11.5*math.sqrt(2)))))
    scores = []
    for spread in (11.5, 12, 12.01, 20, 30):
        result = model.evaluate(row, dict(odds, spread=spread), {})
        assert result["total"] == pytest.approx(140 - .25*max(0, spread-11.5))
        scores.append(result["composite_score"])
    assert scores == sorted(scores, reverse=True)
    unknown = model.evaluate(row, dict(odds, offered_alternate=None), {})
    assert unknown["decision"] == "PASS"
    assert unknown["edge"] is None and unknown["price"] is None
    assert unknown["point_edge"] is None and unknown["line"] is None
    assert unknown["reason"] == "No valid offered alt line"


@pytest.mark.parametrize(("score", "expected"), [
    (75, "TOP PRIORITY"), (74.999, "STRONG LEAN"), (65, "STRONG LEAN"),
    (64.999, "LEAN"), (58, "LEAN"), (57.999, "PASS"),
])
def test_composite_tier_thresholds(score, expected):
    assert model.grade(score) == expected


def test_composite_weights_and_no_price_cliff():
    args = (5, 65, 72, 115, 100, .5, -165, 12, None)
    score, parts = model.composite(*args)
    assert score == pytest.approx(100 * (.35 * parts["edge"] + .25 * parts["win_probability"]
                                          + .25 * parts["quality"] + .15 * parts["market"]))
    worse, _ = model.composite(*args[:6], -166, *args[7:])
    assert 0 < score - worse < 1
    assert 0 <= worse <= 100


def test_sos_projection_and_composite_are_continuous():
    row = dict(team_ids=["1", "2"], score_a=80., score_b=80., pace=72.,
               offense=115., sos_rank=120., power_share=0.)
    odds = dict(main_total=150, spread=0,
                offered_alternate=dict(line=147, price=-170, provider="fanduel"))
    strong = model.evaluate(dict(row, sos_rank=50, power_share=1.), odds, {})
    middle = model.evaluate(row, odds, {})
    weak = model.evaluate(dict(row, sos_rank=250), odds, {})
    assert strong["total"] > middle["total"] > weak["total"]
    assert strong["composite_score"] > middle["composite_score"] > weak["composite_score"]
    assert weak["price"] == -170
    assert model.sos_adjustment(119.99) > model.sos_adjustment(120) > model.sos_adjustment(120.01)
    neutral = model.evaluate(dict(row, sos_rank=None), odds, {})
    assert neutral["composite_score"] is not None
    assert neutral["total"] == pytest.approx(model.evaluate(dict(row, sos_rank=180), odds, {})["total"])


def test_four_point_calibration_and_score_sensitivity():
    row = dict(team_ids=["1", "2"], score_a=75., score_b=75., pace=70.,
               offense=110., sos_rank=120., power_share=0.)
    odds = dict(main_total=150, spread=0,
                offered_alternate=dict(line=147, price=-110, provider="fanduel"))
    baseline = model.evaluate(row, odds, {})
    assert baseline["total"] == pytest.approx(146.)
    assert baseline["point_edge"] == pytest.approx(-1.)
    assert baseline["score_a"] + baseline["score_b"] == pytest.approx(146.)
    better = model.evaluate(dict(row, score_a=90, pace=75, offense=120, steam=2), odds, {})
    assert better["composite_score"] > baseline["composite_score"]
    assert 0 <= baseline["composite_score"] <= 100
    assert model.evaluate(dict(row, power_share=None), odds, {})["composite_score"] is not None


def test_no_daily_priority_cap():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    sos, teams, factors, league = fixtures()
    games = [event(str(i), now + timedelta(hours=1)) for i in range(5)]
    quote = dict(main_total=100, spread=0,
                 offered_alternate=dict(line=97, price=500, provider="fanduel"))
    with patch.object(model, "composite", return_value=(75., {})):
        rows = slate.build_slate(games, [], now, teams, league, sos, factors,
                                 {str(i): quote for i in range(5)}, {}, "OK")
    assert all(row["tier"] == "TOP PRIORITY" and row["decision"] == "PLAY" for row in rows)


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
                    dict(name="Under", point=137, price=-110)):
        odds, audit = run([outcome])
        assert audit["status"] == "NO_ALT_LINE" and "offered_alternate" not in odds
    odds, audit = run([dict(name="Over", point=137, price=-110)], "wrong")
    assert audit["status"] == "FETCH_ERROR" and "offered_alternate" not in odds
    odds, audit = run([dict(name="Over", point=137, price=-170)])
    assert audit["status"] == "OFFERED" and odds["offered_alternate"]["price"] == -170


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
    assert "could not be scored" not in text
    assert "1 upcoming games have no sportsbook total yet" in text
    priced = slate.render([dict(rows[1], main_total=140)], [], now.astimezone(slate.ET).date(),
                          Path("/nonexistent"), now=now)
    assert "no sportsbook total" not in priced
    assert "| Away @ Home | 140.0 |" in priced and "| PASS | no qualifying buy-down line |" in priced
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
    odds = {"a": dict(main_total=100, spread=0,
                      offered_alternate=dict(line=97, price=500, provider="fanduel"))}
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
    text, pass_text = text.split("## PASS Games With a Market Total")
    assert text.count("Maine @ Brown") == 3
    assert pass_text.count("Maine @ Brown") == 1
    assert "Black Bears" not in text and "verbose projection" not in text
    assert "Full rosters" not in text
    assert "| Main | Buy-Down / Odds | Proj | Eff/Pace | Win % | Edge | Score | Decision | Reason |" in text
    assert "5.4 pts / +11.2%" in text
    assert "SOS —; steam n/a; no starter impacts" in text
    assert all("<br" not in line.lower() and len(line.split("|")) == 14
               for line in text.splitlines() if "Maine @ Brown" in line)
    audit = slate.render_audit([late, passed, upcoming, early, started, at_tip])
    assert all(f"| {game} |" in audit for game in ("early", "late", "passed", "upcoming", "started", "at_tip"))
    assert "verbose projection" in audit and "| PASS |" in audit
    empty = slate.render([passed, upcoming], [], today, Path("/nonexistent"), now=now)
    assert "No qualifying CBB Over plays on today's slate." in empty
    assert empty.count("Maine @ Brown") == 2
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
    assert slate.compact_reason(row) == "SOS —; steam n/a; OUT J.Smith; unknown"
    assert "Brown" not in slate.compact_reason(row)
    row["injury_impacts"] = {}
    row["injury_status"] = "UNAVAILABLE"
    assert "injuries unknown" in slate.compact_reason(row)


def test_sos_ranking_uses_current_torvik_values():
    ranked = slate.rank_schedules(pd.DataFrame({"sos": [.8, .6, .8, None, 0]}))
    assert ranked["sos_rank"][:3].tolist() == [1.5, 3., 1.5]
    assert ranked["sos_rank"].isna().tolist() == [False, False, False, True, True]


def test_missing_sos_uses_neutral_rank_and_is_scored():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    sos, teams, factors, league = fixtures()
    teams["1"]["sos_rank"] = float("nan")
    quote = dict(main_total=140, spread=0,
                 offered_alternate=dict(line=137, price=-110, provider="fanduel"))
    rows = slate.build_slate([event("g", now + timedelta(hours=1))], [], now,
                             teams, league, sos, factors, {"g": quote}, {}, "OK")
    assert rows[0]["sos_rank"] == 150
    assert rows[0]["composite_score"] is not None
    assert "1: neutral Torvik SOS rank 180" in rows[0]["fallbacks"]
    assert not any("ESPN box-score" in entry for entry in rows[0]["fallbacks"])
    assert rows[0]["offense"] == 110
    json.dumps(rows, allow_nan=False)


@pytest.mark.parametrize(("name", "candidate"), [
    ("North Carolina St.", "NC State"), ("N.C. State", "North Carolina State"),
    ("UNC Greensboro", "North Carolina Greensboro"),
    ("UConn", "Connecticut"), ("Ole Miss", "Mississippi"),
    ("UMass", "Massachusetts"), ("Pitt", "Pittsburgh"),
    ("Miami FL", "Miami"), ("Saint Mary's", "St. Marys"),
    ("Pittsburg", "Pittsburgh"),
    ("USC", "Southern California"), ("UCF", "Central Florida"),
    ("UNLV", "Nevada Las Vegas"), ("UTEP", "Texas El Paso"),
    ("UTEP", "UT El Paso"), ("UTSA", "UT San Antonio"), ("SMU", "Southern Methodist"),
    ("TCU", "Texas Christian"), ("LSU", "Louisiana State"),
    ("VCU", "Virginia Commonwealth"), ("BYU", "Brigham Young"),
    ("Florida Atlantic", "Atlantic Florida"),
])
def test_torvik_name_resolution(name, candidate):
    assert slate.resolve_team(name, {"1": [candidate], "2": ["Unrelated"]}) == "1"


def test_torvik_resolution_rejects_ambiguous_names_and_preserves_ids():
    assert slate.resolve_team("Miami", {"1": ["Miami"], "2": ["Miami"]}) is None
    assert slate.resolve_team("Miami FL", {"1": ["Miami"], "2": ["Miami (OH)"]}) == "1"
    assert slate.resolve_team("Miami OH", {"1": ["Miami"], "2": ["Miami (OH)"]}) == "2"
    assert slate.resolve_team("Central Florida", {"1": ["UCF"], "2": ["Florida"]}) == "1"
    assert slate.resolve_team("Atlantic Florida", {"1": ["Florida Atlantic"], "2": ["Atlantic Florida"]}) is None
    frame = pd.DataFrame([dict(team="Pitt", team_id=None),
                          dict(team="UConn", team_id="2"),
                          dict(team="Connecticut", team_id=None)])
    result = slate.index_ratings(frame, {"1": ["Pittsburgh"], "2": ["Connecticut"]})
    assert set(result) == {"1", "2"}
    assert result["2"]["team"] == "UConn"
    duplicates = pd.DataFrame([dict(team="Pitt", team_id=None),
                               dict(team="Pittsburgh", team_id=None)])
    assert slate.index_ratings(duplicates, {"1": ["Pittsburgh"]}) == {}


def test_torvik_numeric_ids_with_nulls_remain_espn_ids():
    frame = pd.DataFrame([dict(team="Pitt", team_id=None),
                          dict(team="Connecticut", team_id=2.0)])
    result = slate.index_ratings(frame, {"1": ["Pittsburgh"], "2": ["Connecticut"]})
    assert set(result) == {"1", "2"}
    assert result["2"]["team"] == "Connecticut"


def test_aliases_resolve_against_archived_schools():
    with slate.SCHOOLS.open(newline="") as stream:
        candidates = {row["id"]: [row["name"]] for row in csv.DictReader(stream)}
    for name, tid in (("Central Florida", "2116"), ("Southern Methodist", "2567"),
                      ("Virginia Commonwealth", "2670"), ("Texas El Paso", "2638"),
                      ("Miami FL", "2390"), ("Miami OH", "193")):
        assert slate.resolve_team(name, candidates) == tid


def test_ratings_resolves_unmatched_sos_and_factor_rows():
    today = datetime(2026, 12, 29).date()
    ratings = pd.DataFrame([dict(team="Pitt" if i == 0 else f"Team {i}",
                                 team_id=None if i == 0 else str(i),
                                 date="2026-12-28", sos=.8 if i == 0 else .5,
                                 adj_oe=110., adj_de=105., adj_tempo=70.)
                            for i in range(300)])
    factors = pd.DataFrame([dict(team="Pittsburgh" if i == 0 else f"Team {i}",
                                 team_id=None if i == 0 else str(i),
                                 as_of_date="2026-12-28", efg_pct=.5)
                            for i in range(300)])

    class Connection:
        def execute(self, query, *args):
            self.query = query
            return self

        def df(self):
            return ratings.copy() if "torvik_ratings_daily" in self.query else factors.copy()

    with patch.object(slate.duckdb, "connect", return_value=Connection()):
        teams, league, four_factors = slate.ratings(today, {"999": ["Pittsburgh"]})
    assert teams["999"]["sos_rank"] == 1
    assert teams["999"]["adj_oe"] == 110
    assert four_factors["999"]["efg_pct"] == .5
    assert league["adj_oe"] == 110


def test_feed_fallback_without_box_history_uses_league_averages():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    sos = SOS(pd.DataFrame(columns=["date", "game"]), now.date())
    row = slate.build_slate([event("g", now + timedelta(hours=1))], [], now,
                            {}, {}, sos, {}, {}, {}, "OK")[0]
    assert row["score_a"] == pytest.approx(69 * 105 / 100)
    assert row["score_b"] == pytest.approx(69 * 105 / 100)
    assert row["sos_rank"] == 180
    assert row["power_share"] == .5
    assert len([item for item in row["fallbacks"] if "no ESPN box-score history" in item]) == 2
    assert row["reason"].endswith("Market unavailable")


@pytest.mark.parametrize("missing", ["team", "factor", "invalid_factor", "feed"])
def test_missing_torvik_projection_uses_espn_and_market(missing):
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    sos, teams, factors, league = fixtures()
    for history in sos.hist.values():
        for game in history:
            game.update(off=130., adjoff=130., pace=80.)
    if missing == "team":
        del teams["1"]
    elif missing == "factor":
        del factors["1"]
    elif missing == "invalid_factor":
        factors["1"]["efg_pct"] = None
    else:
        teams, factors, league = {}, {}, {}
    quote = dict(main_total=140, spread=0,
                 offered_alternate=dict(line=136.5, price=500, provider="fanduel"))
    rows = slate.build_slate([event("g", now + timedelta(hours=1))], [], now,
                             teams, league, sos, factors, {"g": quote}, {}, "OK",
                             {"1": "atlantic-coast-conference", "2": "big-ten-conference"},
                             "TimeoutError: timed out" if missing == "feed" else None)
    row = rows[0]
    assert row["composite_score"] is not None
    u, v = (sos.project_team(tid) for tid in ("1", "2"))
    pace = 2 * u[2] * v[2] / (u[2] + v[2])
    raw = pace * (u[0] * v[1] + v[0] * u[1]) / (100 * sos.league)
    assert row["total"] == pytest.approx(.1 * raw + .9 * 140 - 4
                                          + .4 * row["power_share"]
                                          + model.sos_adjustment(row["sos_rank"]))
    assert any("ESPN box-score" in entry for entry in row["fallbacks"])
    assert "ESPN box-score" in slate.render_audit(rows)
    assert "fallback" in slate.compact_reason(row)
    assert row["decision"] == "PLAY"
    assert "Away @ Home" in slate.render(rows, [], now.astimezone(slate.ET).date(),
                                        Path("/nonexistent"), now=now)
    json.dumps(rows, allow_nan=False)


def test_main_publishes_when_torvik_times_out():
    now = datetime.now(timezone.utc)
    sos, _, _, _ = fixtures()
    for history in sos.hist.values():
        for entry in history:
            entry.update(off=130., adjoff=130., pace=80.)
    game = event("g", now + timedelta(hours=1))
    quote = dict(main_total=140, spread=0,
                 offered_alternate=dict(line=136.5, price=500, provider="fanduel"))
    box = pd.DataFrame(columns=["date", "team", "game", "opponent"])
    with tempfile.TemporaryDirectory() as directory, \
         patch.object(slate, "ROOT", Path(directory)), \
         patch.object(slate, "SCHOOLS", Path(directory) / "schools.csv"), \
         patch.object(slate, "scoreboard", side_effect=lambda day: [game] if day == now.astimezone(slate.ET).date() else []), \
         patch.object(slate, "ratings", side_effect=TimeoutError("timed out")), \
         patch.object(slate.pd, "read_csv", return_value=box), \
         patch.object(slate, "SOS", return_value=sos), \
         patch.object(slate.espn_injuries, "fetch", return_value=[]), \
         patch.object(slate, "fetch", return_value=([], {})), \
         patch.object(slate, "match", return_value=({"g": quote}, [])), \
         patch.object(slate, "fetch_play_alternates", return_value=[]):
        slate.SCHOOLS.write_text("id,name,conference\n1,Away,atlantic-coast-conference\n2,Home,big-ten-conference\n")
        slate.main()
        rows = json.loads((Path(directory) / "daily_slate.json").read_text())
        assert rows[0]["composite_score"] is not None
        assert "TimeoutError: timed out" in (Path(directory) / "full_audit.md").read_text()
        assert "Away @ Home" in (Path(directory) / "README.md").read_text()


def test_market_steam_requires_earlier_same_book_snapshot():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    sos, teams, factors, league = fixtures()
    game = event("g", now + timedelta(hours=2))
    quote = dict(main_total=140, spread=5, provider="fanduel",
                 market_updated=(now - timedelta(minutes=1)).isoformat(),
                 offered_alternate=dict(line=137, price=-110, provider="fanduel"))
    prior = dict(game="g", issued=(now - timedelta(hours=1)).isoformat(), main_total=138,
                 market_provider="fanduel", market_updated=(now - timedelta(hours=1)).isoformat())
    def run(previous):
        return slate.build_slate([game], [previous], now, teams, league, sos, factors,
                                 {"g": quote}, {}, "OK")[0]
    assert run(prior)["steam"] == 2
    assert run(dict(prior, market_provider="draftkings"))["steam"] is None
    assert run(dict(prior, market_updated=quote["market_updated"]))["steam"] is None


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


def test_unavailable_torvik_feed_still_scores_games():
    now = datetime(2026, 12, 29, 21, tzinfo=timezone.utc)
    sos, _, _, _ = fixtures()
    quote = dict(main_total=140, spread=0,
                 offered_alternate=dict(line=137, price=-110, provider="fanduel"))
    rows = slate.build_slate([event("g", now + timedelta(hours=1))], [], now,
                             {}, {}, sos, {}, {"g": quote}, {}, "OK", None, "OSError: blocked")
    assert rows[0]["composite_score"] is not None
    assert rows[0]["sos_rank"] == 180
    assert any("Torvik feed unavailable" in f for f in rows[0]["fallbacks"])


@pytest.mark.parametrize("left,right", [
    ("Mississippi State", "Mississippi St."), ("Saint Mary's", "St. Mary's"),
    ("UConn", "Connecticut"), ("Ole Miss", "Mississippi"), ("UNC", "North Carolina"),
    ("UMass", "Massachusetts"), ("Pitt", "Pittsburgh"), ("Miami FL", "Miami (FL)"),
    ("USC", "Southern California"), ("UCF", "Central Florida"), ("UNLV", "Nevada Las Vegas"),
    ("SMU", "Southern Methodist"), ("TCU", "Texas Christian"), ("LSU", "Louisiana State"),
    ("VCU", "Virginia Commonwealth"), ("BYU", "Brigham Young")])
def test_team_name_normalization(left, right):
    assert slate.team_name(left) == slate.team_name(right)
