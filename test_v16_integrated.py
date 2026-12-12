import unittest
from datetime import datetime

import pandas as pd

from v16_integrated import evaluate


class MarketAnchorTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "team_ids": ["1", "2"],
            "score_a": 70.0,
            "score_b": 70.0,
            "pace": 70.0,
            "weak_pair": False,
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
