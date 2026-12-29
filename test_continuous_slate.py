import csv
import io
import json
import math
from statistics import NormalDist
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
from v16_live_odds import fetch_exact_alternates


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


def test_probability_and_smooth_spread_no_upper_downgrade():
    row = dict(team_ids=["1", "2"], score_a=80., score_b=80., pace=72.)
    odds = dict(main_total=140., spread=11.5,
                exact_alternate=dict(line=137., price=-110, provider="draftkings"))
    high = model.evaluate(row, odds, {})
    assert high["decision"] == "PLAY"
    assert high["tier"] == "TOP PRIORITY"
    assert high["edge"] > 4.5
    assert high["win_pct"] == pytest.approx(100*.5*(1+math.erf((155-137)/(11.5*math.sqrt(2)))))
    for spread in (11.5, 12, 12.01, 20, 30):
        result = model.evaluate(row, dict(odds, spread=spread), {})
        assert result["total"] == pytest.approx(155 - .25*max(0, spread-11.5))
        assert result["decision"] == "PLAY"
    unknown = model.evaluate(row, dict(odds, exact_alternate=None), {})
    assert unknown["decision"] == "PASS"
    assert unknown["edge"] is None and unknown["price"] is None


@pytest.mark.parametrize(("win", "edge", "expected"), [
    (.581, 4.6, "TOP PRIORITY"), (.579, 4.6, "PASS"),
    (.56, 4.4, "STRONG LEAN"), (.551, 3.1, "STRONG LEAN"),
    (.549, 3.1, "PASS"), (.56, 2.9, "PASS"),
])
def test_probability_tier_thresholds(win, edge, expected):
    line = 137
    anchored = line + 11.5 * NormalDist().inv_cdf(win)
    score = (anchored - .25 * 140) / 1.5
    implied = win - edge / 100
    price = -100 * implied / (1 - implied) if implied >= .5 else 100 * (1-implied) / implied
    odds = dict(main_total=140, spread=0,
                exact_alternate=dict(line=line, price=price, provider="fanduel"))
    result = model.evaluate(dict(team_ids=["1", "2"], score_a=score, score_b=score, pace=70), odds, {})
    assert result["tier"] == expected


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


def test_exact_alternates_use_both_books_and_exact_line():
    class Response(io.BytesIO):
        pass
    event = {"id": "evt", "bookmakers": [
        {"key": "fanduel", "markets": [{"key": "alternate_totals", "outcomes": [
            {"name": "Over", "point": 137.5, "price": -110}]}]},
        {"key": "draftkings", "markets": [{"key": "alternate_totals", "outcomes": [
            {"name": "Over", "point": 137, "price": -150}]}]}]}
    matched = {"g": {"event_id": "evt", "main_total": 140}}
    with patch.dict("os.environ", {"ODDS_API_KEY": "test"}), \
         patch("v16_live_odds.urllib.request.urlopen", return_value=Response(json.dumps(event).encode())) as req:
        assert fetch_exact_alternates(matched)[0]["status"] == "OFFERED"
    assert "bookmakers=fanduel%2Cdraftkings" in req.call_args.args[0]
    assert matched["g"]["exact_alternate"]["provider"] == "draftkings"
    assert matched["g"]["exact_alternate"]["line"] == 137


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
    text = slate.render(rows, [], now.astimezone(slate.ET).date(), Path("/nonexistent"))
    assert text.index("PLAY vs. PASS") < text.index("Today's Over") < text.index("Upcoming CBB")
    assert text.count("Away @ Home") == 2
    assert all(len(line.split("|")) == 13 for line in text.splitlines() if "Away @ Home" in line)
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
    box = pd.DataFrame(columns=["date", "team", "game", "opponent"])
    odds = {"a": dict(main_total=130, spread=15,
                      exact_alternate=dict(line=127, price=-110, provider="fanduel"))}
    with tempfile.TemporaryDirectory() as directory, \
         patch.object(slate, "ROOT", Path(directory)), \
         patch.object(slate, "scoreboard", side_effect=lambda day: games if day == now.astimezone(slate.ET).date() else []), \
         patch.object(slate, "ratings", return_value=(teams, league, factors)), \
         patch.object(slate.pd, "read_csv", return_value=box), \
         patch.object(slate, "SOS", return_value=sos), \
         patch.object(slate.espn_injuries, "fetch", return_value=[]), \
         patch.object(slate, "fetch", return_value=([], {"status": "OK"})), \
         patch.object(slate, "match", return_value=(odds, [])), \
         patch.object(slate, "fetch_exact_alternates", return_value=[]):
        slate.main()
        rows = json.loads((Path(directory) / "daily_slate.json").read_text())
        history = slate.read_history(Path(directory) / "history_log.csv")
        report = (Path(directory) / "README.md").read_text()
    assert {row["game"] for row in rows} == {"a", "b"}
    assert {row["decision"] for row in rows} == {"PLAY", "PASS"}
    assert len(history) == len(rows)
    assert report.count("Away @ Home") == 2
