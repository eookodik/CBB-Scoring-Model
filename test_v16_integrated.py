import unittest
import io
import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pandas as pd

import production_v16
from v16_integrated import evaluate, tickets
from v16_live_odds import fetch_alternates
from v16_rules import conference_status, defense_ranks


def verified(main, **kwargs):
    return dict(main_total=main, alternate_verified=True, alternate_line=main-3,
                alternate_price=-150, alternate_provider="fanduel", **kwargs)


class MarketAnchorTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "team_ids": ["1", "2"],
            "score_a": 70.0,
            "score_b": 70.0,
            "pace": 70.0,
            "weak_pair": False,
            "adj_offenses": [110.0, 110.0],
            "offense_ranks": [80, 90],
            "defense_ranks": [36, 90],
            "adj_tempos": [70.0, 70.0],
            "di_games": [10, 10],
            "conferences": ["ACC", "MAC"],
        }
        self.train = pd.DataFrame(columns=["edge", "win", "side"])
        self.tipoff = datetime(2026, 12, 12)

    def test_defense_ranks_use_lowest_efficiency_and_require_complete_population(self):
        ratings = pd.DataFrame({"team_id": [str(i) for i in range(350)],
                                "adj_de": [80 + i for i in range(350)]})
        ratings.loc[35, "adj_de"] = ratings.loc[34, "adj_de"]
        ranks = defense_ranks(ratings)
        self.assertEqual((ranks["0"], ranks["34"], ranks["35"], ranks["36"]), (1, 35, 35, 37))
        ratings.loc[349, "adj_de"] = float("nan")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            defense_ranks(ratings)

    def test_elite_or_unknown_defenses_are_paper_only(self):
        for ranks, status, paper in (([1, 35], "ELITE_DUAL_DEFENSE", True),
                                     ([35, 36], "CLEAR", False),
                                     ([1, None], "UNKNOWN", True)):
            with self.subTest(ranks=ranks):
                self.row["defense_ranks"] = ranks
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                                verified(140.0, spread=1.0))
                self.assertEqual(pick["defense_status"], status)
                self.assertEqual(pick["paper_track_only"], paper)
                self.assertEqual(pick["decision"], "LEAN" if paper else "STRONG LEAN")
                pick["game"] = "1"
                other = dict(pick, game="2", team_ids=["3", "4"])
                self.assertEqual(bool(tickets([pick, other])), not paper)
        self.row["defense_ranks"] = [1, 35]
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                        verified(144.0, spread=1.0))
        self.assertEqual(pick["decision"], "PASS")

    def test_sample_and_tempo_gates_cap_strong_lean(self):
        odds = verified(140, spread=1)
        base = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"]
        for name, change, expected in [
                ("few games", {"di_games": [10, 7]}, "LEAN"),
                ("slow team", {"adj_tempos": [68.0, 69.0]}, "LEAN"),
                ("combined ok", {"adj_tempos": [67.0, 71.0]}, base),
                ("combined low", {"adj_tempos": [67.0, 70.9]}, "LEAN"),
                ("below 67", {"adj_tempos": [66.9, 75.0]}, "LEAN"),
                ("missing data", {"di_games": [None, 10]}, "LEAN")]:
            with self.subTest(name):
                pick = evaluate({**self.row, "team_ids": ["1", "2"], **change}, self.train, [], [], {}, self.tipoff, odds)
                self.assertEqual(pick["decision"], expected)
                if expected == "LEAN":
                    self.assertFalse(pick["priority_floor_met"])

    def test_priority_floor_requires_both_actual_line_and_main_total(self):
        for main, line, expected in ((149.5, 146.5, True), (149.5, 146.0, False),
                                     (149.0, 146.5, False), (150.0, 146.5, True)):
            with self.subTest(main=main, line=line):
                self.row["score_a"] = self.row["score_b"] = (line + 3.75 - .25 * main) / 1.5
                odds = verified(main, spread=1.0)
                odds["alternate_line"] = line
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
                self.assertEqual((pick["decision"], pick["priority_floor_met"]),
                                 ("STRONG LEAN", expected))

    def test_parlay_tiers_respect_priority_floor(self):
        self.row["score_a"] = self.row["score_b"] = 70.5
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, verified(140, spread=1))
        self.assertEqual(pick["decision"], "STRONG LEAN")
        low = [dict(pick, game=str(i), team_ids=[str(i*2), str(i*2+1)]) for i in (1, 2)]
        high = [dict(p, game=str(i+3), team_ids=[str(i*2+10), str(i*2+11)],
                     priority_floor_met=True) for i, p in enumerate(low)]
        result = tickets(low + high)
        self.assertEqual([{leg["priority_floor_met"] for leg in ticket["legs"]} for ticket in result],
                         [{True}, {False}])

    def test_matched_market_anchors_projection_and_preserves_raw_total(self):
        result = evaluate(
            self.row,
            self.train,
            [],
            [],
            {},
            self.tipoff,
            verified(130.0, spread=0.0, provider="fanduel"),
        )
        self.assertAlmostEqual(result["raw_model_total"], 140.0)
        self.assertAlmostEqual(result["total"], 137.5)
        self.assertAlmostEqual(result["score_a"] + result["score_b"], 137.5)
        self.assertAlmostEqual(result["total"], .75 * 140.0 + .25 * 130.0)

    def test_unmatched_game_is_not_market_anchored(self):
        result = evaluate(self.row, self.train, [], [], {}, self.tipoff, None)
        self.assertEqual((result["decision"], result["decision_reason"]), ("PASS", "NO_ALT_LINE"))
        self.assertAlmostEqual(result["raw_model_total"], 140.0)
        self.assertAlmostEqual(result["total"], 140.0)

    def test_conference_filter_and_paper_tracking(self):
        for conf in ("ACC", "B10", "B12", "SEC", "BE", "MWC", "A10", "WCC", "Amer"):
            with self.subTest(conf=conf):
                self.assertEqual(conference_status(["MAC", conf]), "MAJOR")
        for conferences, status in ((["MAC", "BSky"], "MID_MAJOR"),
                                    (["MAC", None], "UNKNOWN"),
                                    ([None, "BE"], "MAJOR")):
            with self.subTest(conferences=conferences):
                self.row["conferences"] = conferences
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                                verified(140.0, spread=1.0))
                self.assertEqual(pick["conference_status"], status)
                self.assertEqual(pick["decision"], "STRONG LEAN" if status == "MAJOR" else "LEAN")
                self.assertEqual(pick["paper_track_only"], status != "MAJOR")
                self.assertAlmostEqual(pick["edge"], 3.0)
                pick["game"] = "1"
                other = dict(pick, game="2", team_ids=["3", "4"])
                self.assertEqual(bool(tickets([pick, other])), status == "MAJOR")
        self.row["conferences"] = ["MAC", "BSky"]
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                        verified(144.0, spread=1.0))
        self.assertEqual(pick["decision"], "PASS")

    def test_slow_trap_boundaries_and_missing_ratings_fail_closed(self):
        odds = verified(130.0, spread=1.0)
        self.row.update(adj_offenses=[101.99, 110.0], pace=67.49)
        trapped = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual(trapped["decision"], "PASS_SLOW_LOW_EFFICIENCY")
        self.assertAlmostEqual(trapped["raw_model_total"], 140.0)
        self.assertAlmostEqual(trapped["total"], 137.5)
        self.row["pace"] = 67.5
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "LEAN")
        self.row.update(adj_offenses=[102.0, 110.0], pace=67.49)
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "LEAN")
        self.row["offense_ranks"] = [None, 1]
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "PASS_MISSING_RATINGS")
        self.row["adj_offenses"] = [None, 110.0]
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, None)["guardrail_reason"], "PASS_MISSING_RATINGS")

    def test_elite_spread_override_and_parlays(self):
        self.row["offense_ranks"] = [25, 100]
        odds = verified(130.0, spread=-25.5)
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual((pick["decision"], pick["spread_cutoff"]), ("LEAN", 26.0))
        pick["game"] = "1"
        other = dict(pick, game="2", team_ids=["3", "4"])
        self.assertEqual(len(tickets([pick, other])), 1)
        self.assertEqual(tickets([pick, dict(other, alternate_verified=False)]), [])
        odds["spread"] = 26.0
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "PASS_SPREAD")
        self.row["offense_ranks"] = [26, 100]
        odds["spread"] = 12.0
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "PASS_SPREAD")
        odds["spread"] = 11.5
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "LEAN")
        odds["spread"] = None
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "PASS_PENDING_MARKET")

    def test_production_uses_ratings_and_emits_guarded_elite_selection(self):
        today = datetime.now(ZoneInfo("America/New_York")).date()
        box = pd.read_csv("model/team_box.csv", dtype={"team": str})
        ids = box.team.value_counts().index[:2].tolist()
        population = ids + [f"test{i}" for i in range(350)]
        ratings = pd.DataFrame([
            dict(team_id=team, date=str(today-timedelta(days=1)),
                 adj_oe=140.0 if team == ids[0] else 110.0,
                 adj_de=105.0 if team in ids else 90.0,
                 adj_tempo=70.0, sos=1.0, wins=8, losses=2, team=f"team-{team}",
                 conf="ACC" if team == ids[0] else "MAC")
            for team in population
        ])
        event = {"events": [{"id": "test-game",
                             "date": (datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),
                             "competitions": [{"competitors": [
                                 {"team": {"id": ids[0], "displayName": "Team A"}},
                                 {"team": {"id": ids[1], "displayName": "Team B"}},
                             ]}]}]}

        class Query:
            def execute(self, sql, *args):
                return self
            def df(self):
                return ratings.copy()

        with tempfile.TemporaryDirectory() as output:
            odds = {"test-game": verified(80.0, spread=15.0, provider="fanduel")}
            patches = [patch("production_v16.duckdb.connect", return_value=Query()),
                       patch("production_v16.urllib.request.urlopen",
                             side_effect=lambda *args, **kwargs: io.BytesIO(json.dumps(event).encode())),
                       patch("production_v16.fetch", return_value=([], {})),
                       patch("production_v16.match", return_value=(odds, [])),
                       patch("production_v16.fetch_alternates", return_value=[]),
                       patch.dict(os.environ, {"V16_OUTPUT_DIR": output})]
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                production_v16.main()
            row = pd.read_csv(Path(output)/"v16_today.csv").iloc[0]
            self.assertEqual(row.model_version, "V16-Torvik")
            self.assertEqual(row.decision, "LEAN")
            self.assertEqual(row.spread_cutoff, 26.0)
            self.assertTrue(row.guardrails_applied)
            self.assertEqual(row.conference_status, "MAJOR")
            self.assertEqual(row.defense_status, "CLEAR")
            self.assertEqual(row.form_source, "ESPN_BOX_SCORE")
            self.assertAlmostEqual(row.baseline_model_total + row.form_adjustment, row.raw_model_total)
            ratings.loc[ratings.team_id.isin(ids), "adj_de"] = 80.0
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                production_v16.main()
            row = pd.read_csv(Path(output)/"v16_today.csv").iloc[0]
            self.assertEqual((row.defense_status, row.decision), ("ELITE_DUAL_DEFENSE", "LEAN"))
            self.assertTrue(row.paper_track_only)

    def test_unavailable_alt_fails_closed_and_verified_line_changes_edge(self):
        odds = {"main_total": 130, "spread": 1}
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual((pick["decision"], pick["decision_reason"], pick["alt_offered"]),
                         ("PASS", "NO_ALT_LINE", "no"))
        odds.update(alternate_verified=True, alternate_line=127.5, alternate_price=-160,
                    alternate_provider="betrivers")
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual((pick["decision"], pick["decision_reason"], pick["alt_offered"]),
                         ("PASS", "NO_ALT_LINE", "no"))
        odds["alternate_provider"] = "fanduel"
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual((pick["line"], pick["price"], pick["alt_offered"]), (127.5, -160, "yes"))
        self.assertAlmostEqual(pick["edge"], 10)
        odds["alternate_price"] = -166
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "PASS")

    def test_empty_or_missing_event_alternate_market_is_pass(self):
        class Response(io.BytesIO):
            headers = {}

        bookmakers = (
            [{"key": "fanduel", "markets": [{"key": "alternate_totals", "outcomes": []}]}],
            [],
            [{"key": "betrivers", "markets": [{"key": "alternate_totals",
                                                "outcomes": [{"name": "Over", "point": 127,
                                                              "price": -150}]}]}],
        )
        for books in bookmakers:
            with self.subTest(bookmakers=books):
                matched = {"1": {"event_id": "event1", "main_total": 130, "spread": 1}}
                payload = {"id": "event1", "bookmakers": books}
                with patch.dict(os.environ, {"ODDS_API_KEY": "test-key"}), \
                     patch("v16_live_odds.urllib.request.urlopen",
                           return_value=Response(json.dumps(payload).encode())):
                    audit = fetch_alternates(matched)
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, matched["1"])
                self.assertEqual(audit[0]["status"], "NO_ALT_LINE")
                self.assertEqual((pick["decision"], pick["decision_reason"], pick["alt_offered"]),
                                 ("PASS", "NO_ALT_LINE", "no"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
