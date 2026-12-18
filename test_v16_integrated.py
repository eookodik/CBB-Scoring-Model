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
        }
        self.train = pd.DataFrame(columns=["edge", "win", "side"])
        self.tipoff = datetime(2026, 12, 12)

    def test_matched_market_anchors_projection_and_preserves_raw_total(self):
        result = evaluate(
            self.row,
            self.train,
            [],
            [],
            {},
            self.tipoff,
            {"main_total": 130.0, "spread": 0.0, "provider": "fanduel"},
        )
        self.assertAlmostEqual(result["raw_model_total"], 140.0)
        self.assertAlmostEqual(result["total"], 137.5)
        self.assertAlmostEqual(result["score_a"] + result["score_b"], 137.5)
        self.assertAlmostEqual(result["total"], .75 * 140.0 + .25 * 130.0)

    def test_unmatched_game_is_not_market_anchored(self):
        result = evaluate(self.row, self.train, [], [], {}, self.tipoff, None)
        self.assertEqual(result["decision"], "PASS_PENDING_MARKET")
        self.assertAlmostEqual(result["raw_model_total"], 140.0)
        self.assertAlmostEqual(result["total"], 140.0)

    def test_slow_trap_boundaries_and_missing_ratings_fail_closed(self):
        odds = {"main_total": 130.0, "spread": 1.0}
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
        self.assertEqual(evaluate(self.row, self.train, [], [], {}, self.tipoff, None)["decision"], "PASS_MISSING_RATINGS")

    def test_elite_spread_override_and_parlays(self):
        self.row["offense_ranks"] = [25, 100]
        odds = {"main_total": 130.0, "spread": -25.5}
        pick = evaluate(self.row, self.train, [], [], {}, self.tipoff, odds)
        self.assertEqual((pick["decision"], pick["spread_cutoff"]), ("LEAN", 26.0))
        pick["game"] = "1"
        other = dict(pick, game="2", team_ids=["3", "4"])
        self.assertEqual(len(tickets([pick, other])), 1)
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
                 adj_oe=140.0 if team == ids[0] else 110.0, adj_de=105.0,
                 adj_tempo=70.0, sos=1.0, wins=8, losses=2, team=f"team-{team}")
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
            odds = {"test-game": {"main_total": 80.0, "spread": 15.0, "provider": "fanduel"}}
            patches = [patch("production_v16.duckdb.connect", return_value=Query()),
                       patch("production_v16.urllib.request.urlopen", return_value=io.BytesIO(json.dumps(event).encode())),
                       patch("production_v16.fetch", return_value=([], {})),
                       patch("production_v16.match", return_value=(odds, [])),
                       patch.dict(os.environ, {"V16_OUTPUT_DIR": output})]
            with patches[0], patches[1], patches[2], patches[3], patches[4]:
                production_v16.main()
            row = pd.read_csv(Path(output)/"v16_today.csv").iloc[0]
            self.assertEqual(row.model_version, "V16-Torvik")
            self.assertEqual(row.decision, "LEAN")
            self.assertEqual(row.spread_cutoff, 26.0)
            self.assertTrue(row.guardrails_applied)


if __name__ == "__main__":
    unittest.main(verbosity=2)
