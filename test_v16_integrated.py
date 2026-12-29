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
from v16_rules import classify, conference_status, defense_ranks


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
            "defense_ranks": [46, 90],
            "three_point_rates": [39.0, 39.0],
            "def_three_pct": [33.0, 33.0],
            "def_three_ranks": [51, 90],
            "def_to_rates": [18.0, 18.0],
            "def_to_ranks": [51, 90],
            "free_throw_rates": [32.0, 32.0],
            "venues": ["away", "home"],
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
                                     ([35, 46], "ELITE_SINGLE_DEFENSE", False),
                                     ([46, 90], "CLEAR", False),
                                     ([1, None], "UNKNOWN", True)):
            with self.subTest(ranks=ranks):
                self.row["defense_ranks"] = ranks
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                                verified(140.0, spread=1.0))
                self.assertEqual(pick["defense_status"], status)
                self.assertEqual(pick["paper_track_only"], paper)
                self.assertEqual(pick["decision"], "LEAN")
                pick["game"] = "1"
                other = dict(pick, game="2", team_ids=["3", "4"])
                self.assertEqual(bool(tickets([pick, other])), not paper)
        self.row["defense_ranks"] = [1, 35]
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                        verified(144.0, spread=1.0))
        self.assertEqual(pick["decision"], "PASS")

    def test_sample_and_tempo_gates_cap_strong_lean(self):
        self.row["score_a"] = self.row["score_b"] = 75.0
        odds = verified(150, spread=1)
        base = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"]
        self.assertEqual(base, "STRONG LEAN")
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

    def test_promoted_edge_boundaries_and_quality_gates(self):
        for edge, expected in ((4.0, "STRONG LEAN"), (4.009, "STRONG LEAN"),
                               (4.01, "STRONG LEAN"), (5.0, "STRONG LEAN"),
                               (5.001, "STRONG LEAN")):
            with self.subTest(edge=edge):
                self.assertEqual(classify(edge, 0, 0, line=0)[0], expected)
        base = {**self.row, "score_a": 76.0, "score_b": 76.0}
        cases = [
            ({}, verified(150, spread=1), "STRONG LEAN"),
            ({"defense_ranks": [45, 90]}, verified(150, spread=1), "LEAN"),
            ({"di_games": [7, 10]}, verified(150, spread=1), "LEAN"),
            ({"adj_tempos": [66, 70]}, verified(150, spread=1), "LEAN"),
            ({"free_throw_rates": [31, 32]}, verified(150, spread=1), "LEAN"),
            ({"conferences": ["MAC", "MAC"]}, verified(150, spread=1), "LEAN"),
            ({"three_point_rates": []}, verified(150, spread=1), "PASS"),
            ({}, verified(150, spread=12), "STRONG LEAN"),
        ]
        outside = verified(149.5, spread=1)
        outside["alternate_line"] = 146.0
        score = (150.5 - .25 * 149.5) / 1.5
        cases.append(({"score_a": score, "score_b": score}, outside, "LEAN"))
        cases.append(({"score_a": 77.0, "score_b": 77.0}, verified(150, spread=1), "STRONG LEAN"))
        for change, odds, expected in cases:
            with self.subTest(change=change, odds=odds):
                pick = evaluate({**base, **change}, self.train, [], [], {}, self.tipoff, odds)
                self.assertEqual(pick["decision"], expected)
                self.assertEqual(pick["ruleset"], "V16.1 Defensive-Gate Model")

    def test_single_elite_defense_boundary_caps_both_high_tiers(self):
        for ranks in ([45, 90], [90, 45], [46, 90]):
            for edge in (3.0, 3.75):
                with self.subTest(ranks=ranks, edge=edge):
                    scores = (147 + edge - .25 * 150) / 1.5
                    pick = evaluate({**self.row, "score_a": scores, "score_b": scores,
                                     "defense_ranks": ranks}, self.train, [], [], {},
                                    self.tipoff, verified(150, spread=1))
                    capped = min(ranks)<=45
                    self.assertEqual(pick["decision"], "LEAN" if capped else "STRONG LEAN")
                    self.assertEqual(pick["priority_floor_met"], not capped)
                    self.assertFalse(pick["paper_track_only"])

    def test_suppression_penalties_stack_at_exact_boundaries_after_market_blend(self):
        cases = [
            ({}, 0),
            ({"three_point_rates": [41.99, 39]}, 0),
            ({"three_point_rates": [42, 39]}, 3.5),
            ({"three_point_rates": [39, 42]}, 0),
            ({"three_point_rates": [40, 39], "def_three_ranks": [90, 50]}, 3),
            ({"three_point_rates": [39.99, 39], "def_three_ranks": [90, 50]}, 0),
            ({"three_point_rates": [40, 39], "def_three_ranks": [90, 51]}, 0),
            ({"three_point_rates": [39, 40], "def_three_ranks": [50, 90]}, 3),
            ({"def_to_ranks": [90, 50]}, 2.5),
            ({"def_to_ranks": [50, 51]}, 0),
            ({"three_point_rates": [42, 40], "def_three_ranks": [50, 50],
              "def_to_ranks": [90, 50]}, 12),
            ({"three_point_rates": [42, 39], "def_to_ranks": [90, 50],
              "neutral_site": True}, 0),
            ({"three_point_rates": [42, 40], "def_three_ranks": [50, 50],
              "def_to_ranks": [90, 50], "neutral_site": True}, 6),
            ({"venues": ["home", "away"], "three_point_rates": [39, 42],
              "def_to_ranks": [50, 90]}, 6),
        ]
        for change, penalty in cases:
            with self.subTest(change=change):
                pick = evaluate({**self.row, **change}, self.train, [], [], {},
                                self.tipoff, verified(130, spread=1))
                self.assertEqual(pick["defensive_penalty"], penalty)
                self.assertAlmostEqual(pick["total"], 137.5-penalty)
                self.assertAlmostEqual(pick["edge"], 10.5-penalty)
                self.assertAlmostEqual(pick["score_a"]+pick["score_b"], pick["total"])
                self.assertEqual(pick["raw_model_total"], 140)
                if penalty == 12:
                    self.assertEqual(pick["decision"], "PASS")

    def test_ftr_floor_and_missing_suppression_inputs_fail_closed(self):
        base = {**self.row, "score_a": 75.5, "score_b": 75.5}
        for ftr, expected in (([32, 32], "STRONG LEAN"),
                              ([31.99, 32], "LEAN"), ([30, 34], "STRONG LEAN")):
            with self.subTest(ftr=ftr):
                pick = evaluate({**base, "free_throw_rates": ftr}, self.train, [], [], {},
                                self.tipoff, verified(150, spread=1))
                self.assertEqual(pick["decision"], expected)
                self.assertEqual(pick["priority_floor_met"], expected=="STRONG LEAN")
        for key in ("three_point_rates", "def_three_pct", "def_three_ranks",
                    "def_to_rates", "def_to_ranks", "free_throw_rates", "venues"):
            for invalid in ([], [None, None], [float("nan"), 32]):
                with self.subTest(key=key, invalid=invalid):
                    pick = evaluate({**base, key: invalid}, self.train, [], [], {},
                                    self.tipoff, verified(150, spread=1))
                    self.assertEqual(pick["decision"], "PASS")
                    self.assertIn(pick["decision_reason"], ("MISSING_DEFENSIVE_INPUTS", "MISSING_VENUE"))

    def test_factor_units_and_national_rank_directions(self):
        factors = pd.DataFrame([dict(team_id=str(i), fg3a_rate=.42,
                                    opp_fg3_pct=.25+i/10000, opp_tov_pct=.10+i/10000,
                                    ft_rate=.32) for i in range(350)])
        ranked = production_v16.suppression_factors(factors)
        self.assertEqual((ranked.iloc[0].def_three_rank, ranked.iloc[-1].def_three_rank), (1, 350))
        self.assertEqual((ranked.iloc[0].def_to_rank, ranked.iloc[-1].def_to_rank), (350, 1))
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            production_v16.suppression_factors(factors.iloc[:349])
        for column, value in (("fg3a_rate", 42), ("opp_fg3_pct", float("nan")),
                              ("opp_tov_pct", -.1), ("ft_rate", 32)):
            with self.subTest(column=column):
                invalid = factors.copy()
                invalid.loc[0, column] = value
                with self.assertRaisesRegex(ValueError, "Invalid"):
                    production_v16.suppression_factors(invalid)

    def test_priority_floor_requires_both_actual_line_and_main_total(self):
        for main, line, expected in ((149.5, 146.5, True), (149.5, 146.0, False),
                                     (149.0, 146.5, False), (150.0, 146.5, True),
                                     (158.5, 155.5, True), (159.0, 156.0, False)):
            with self.subTest(main=main, line=line):
                self.row["score_a"] = self.row["score_b"] = (line + 3.75 - .25 * main) / 1.5
                odds = verified(main, spread=1.0)
                odds["alternate_line"] = line
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
                self.assertEqual((pick["decision"], pick["priority_floor_met"]),
                                 ("STRONG LEAN" if 146.5<=line<=155.5 else "LEAN", expected))

    def test_parlay_tiers_respect_priority_floor(self):
        self.row["score_a"] = self.row["score_b"] = 75.0
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, verified(150, spread=1))
        self.assertEqual(pick["decision"], "STRONG LEAN")
        low = [dict(pick, game=str(i), team_ids=[str(i*2), str(i*2+1)]) for i in (1, 2)]
        high = [dict(p, game=str(i+3), team_ids=[str(i*2+10), str(i*2+11)],
                     edge=3.75) for i, p in enumerate(low)]
        for p in low:
            p["priority_floor_met"] = False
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
        self.row["score_a"] = self.row["score_b"] = 75.0
        for conf in ("ACC", "B10", "B12", "SEC", "BE", "MWC", "A10", "WCC", "Amer"):
            with self.subTest(conf=conf):
                self.assertEqual(conference_status(["MAC", conf]), "MAJOR")
        for conferences, status in ((["MAC", "BSky"], "MID_MAJOR"),
                                    (["MAC", None], "UNKNOWN"),
                                    ([None, "BE"], "MAJOR")):
            with self.subTest(conferences=conferences):
                self.row["conferences"] = conferences
                pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                                verified(150.0, spread=1.0))
                self.assertEqual(pick["conference_status"], status)
                self.assertEqual(pick["decision"], "STRONG LEAN" if status == "MAJOR" else "LEAN")
                self.assertEqual(pick["paper_track_only"], status != "MAJOR")
                self.assertAlmostEqual(pick["edge"], 3.0)
                pick["game"] = "1"
                other = dict(pick, game="2", team_ids=["3", "4"])
                self.assertEqual(bool(tickets([pick, other])), status == "MAJOR")
        self.row["conferences"] = ["MAC", "BSky"]
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff,
                        verified(154.0, spread=1.0))
        self.assertEqual(pick["decision"], "PASS")

    def test_slow_trap_boundaries_and_missing_ratings_fail_closed(self):
        odds = verified(130.0, spread=1.0)
        self.row.update(adj_offenses=[101.99, 110.0], pace=67.49)
        trapped = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual(trapped["decision"], "LEAN")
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
        wide = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual(wide["decision"], "LEAN")
        self.assertEqual(len(tickets([dict(wide, game="1"), dict(wide, game="2", team_ids=["3", "4"])])), 1)
        self.row["offense_ranks"] = [26, 100]
        odds["spread"] = 12.0
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)["decision"], "LEAN")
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
        factors = pd.DataFrame([dict(team_id=team, as_of_date=str(today),
                                    fg3a_rate=.39, opp_fg3_pct=.33 if team in ids else .30,
                                    opp_tov_pct=.18 if team in ids else .20, ft_rate=.32)
                               for team in population])
        event = {"events": [{"id": "test-game",
                             "date": (datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),
                             "competitions": [{"competitors": [
                                 {"team": {"id": ids[0], "displayName": "Team A"}, "homeAway": "home"},
                                 {"team": {"id": ids[1], "displayName": "Team B"}, "homeAway": "away"},
                             ]}]}]}

        class Query:
            def execute(self, sql, *args):
                self.frame = factors if "torvik_four_factors" in sql else ratings
                return self
            def df(self):
                return self.frame.copy()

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
            self.assertEqual(row.suppression_status, "COMPLETE")
            self.assertEqual(row.defensive_penalty, 0)
            self.assertEqual(row.combined_ftr, 64)
            self.assertEqual(row.form_source, "ESPN_BOX_SCORE")
            self.assertAlmostEqual(row.baseline_model_total + row.form_adjustment, row.raw_model_total)
            ratings.loc[ratings.team_id.isin(ids), "adj_de"] = 80.0
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                production_v16.main()
            row = pd.read_csv(Path(output)/"v16_today.csv").iloc[0]
            self.assertEqual((row.defense_status, row.decision), ("ELITE_DUAL_DEFENSE", "LEAN"))
            self.assertTrue(row.paper_track_only)
            factors.loc[factors.team_id==ids[1], "fg3a_rate"] = .42
            factors.loc[factors.team_id==ids[0], ["opp_fg3_pct", "opp_tov_pct"]] = [.20, .30]
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                production_v16.main()
            suppressed = pd.read_csv(Path(output)/"v16_today.csv").iloc[0]
            self.assertEqual(suppressed.defensive_penalty, 9.0)
            self.assertEqual(suppressed.road_three_penalty, 3.5)
            self.assertEqual(suppressed.perimeter_penalty, 3.0)
            self.assertEqual(suppressed.home_turnover_penalty, 2.5)
            self.assertAlmostEqual(suppressed.total, row.total-9)
            self.assertAlmostEqual(suppressed.edge, row.edge-9)
            for days in (-4, 1):
                factors["as_of_date"] = str(today+timedelta(days=days))
                with self.subTest(factor_age=days), patches[0], patches[1], patches[2], \
                     patches[3], patches[4], patches[5]:
                    with self.assertRaisesRegex(ValueError, "stale or future-dated"):
                        production_v16.main()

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
