import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import v16_sos_market_backtest


class HistoricalMarketBacktestTests(unittest.TestCase):
    def test_draftkings_name_variants_produce_backtest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            games = ["1", "2", "3"]
            pd.DataFrame([
                {"game": game, "date": "2026-12-10", "actual": 150, "torvik": 145}
                for game in games
            ]).to_csv(root / "torvik_validation.csv", index=False)
            pd.DataFrame(columns=["game", "team", "date"]).to_csv(
                root / "team_box.csv", index=False
            )
            ratings = {
                "adj_oe": 105, "adj_de": 105, "adj_tempo": 70,
                "sos": 1, "wins": 3, "losses": 0,
            }
            pd.DataFrame([
                {"game": game, "team": team, "date": "2026-12-10",
                 "rating_date": "2026-12-09", "conference": "test", **ratings}
                for game in games for team in ("10", "20")
            ]).to_csv(root / "external_rating_matches.csv", index=False)
            pd.DataFrame([
                {"date": "2026-12-09", **ratings}
            ]).to_csv(root / "external_daily_ratings.csv", index=False)
            pd.DataFrame([
                {"game": "1", "provider": "Draft Kings", "opening_total": None},
                {"game": "1", "provider": "Draft Kings", "opening_total": 140},
                {"game": "2", "provider": "DraftKings", "opening_total": 142},
                {"game": "3", "provider": "Other Sportsbook", "opening_total": 144},
            ]).to_csv(root / "espn_market_archive.csv", index=False)

            with patch.object(v16_sos_market_backtest, "MODEL_DIR", root):
                with contextlib.redirect_stdout(io.StringIO()):
                    v16_sos_market_backtest.main()

            result = json.loads((root / "v16_sos_market_backtest.json").read_text())
            self.assertEqual(result["games"], 2)
            self.assertEqual(result["coverage"]["main_total_range"], [140, 142])
            self.assertAlmostEqual(result["market_join_coverage"], 2 / 3)


if __name__ == "__main__":
    unittest.main()
