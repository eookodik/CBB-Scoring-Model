import unittest
import io
import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

import production_v16
import v17_model
from v16_fallback import SOS
from v17_model import eligible, evaluate, matchup_projection, offense_ranks, tickets


class V17Tests(unittest.TestCase):
    def setUp(self):
        self.empty_box = pd.DataFrame(columns=["date", "game"])
        self.sos = SOS(self.empty_box, "2026-12-17")
        self.history = dict(off=110., deff=105., pace=70., opponent_def=105.,
                            efg=.50, opp_efg=.50, tov=.18, opp_tov=.18,
                            orb_rate=.30, opp_orb_rate=.30, ftr=.30, opp_ftr=.30)
        for team in ("1", "2"):
            self.sos.hist[team] = [self.history.copy() for _ in range(10)]
        rating = dict(adj_oe=110., adj_de=105., adj_tempo=70., sos=1., wins=8, losses=2)
        self.teams = {"1": rating.copy(), "2": rating.copy()}
        self.league = dict(adj_oe=105., adj_de=105., adj_tempo=69.)
        factors = dict(efg_pct=.5, opp_efg_pct=.5, tov_pct=.18, opp_tov_pct=.18,
                       oreb_pct=.3, opp_oreb_pct=.3, ft_rate=.3, opp_ft_rate=.3)
        self.factors = {"1": factors.copy(), "2": factors.copy()}

    def project(self):
        return matchup_projection(["1", "2"], self.teams, self.league, self.sos, self.factors)

    def test_factor_directions_and_defensive_matchups(self):
        base = self.project()[0]
        for key in ("efg_pct", "oreb_pct", "ft_rate"):
            self.factors["1"][key] += .05
            self.assertGreater(self.project()[0], base, key)
            self.factors["1"][key] -= .05
        self.factors["1"]["tov_pct"] -= .05
        self.assertGreater(self.project()[0], base)
        self.factors["1"]["tov_pct"] += .05
        self.factors["2"]["opp_ft_rate"] += .1
        self.assertGreater(self.project()[0], base)

    def test_recent_form_and_tempo_move_projection(self):
        base = self.project()
        self.sos.hist["1"][-1]["ftr"] = .9
        self.assertGreater(self.project()[0], base[0])
        self.teams["1"]["adj_tempo"] = 80
        fast = self.project()
        self.assertGreater(fast[2], base[2])
        self.assertGreater(fast[0] + fast[1], base[0] + base[1])

    def test_missing_invalid_and_same_day_data(self):
        self.factors["1"]["efg_pct"] = np.nan
        with self.assertRaisesRegex(ValueError, "invalid"):
            self.project()
        self.factors["1"]["efg_pct"] = .5
        del self.factors["2"]
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.project()
        box = pd.DataFrame([dict(self.history, team="1", game="x", date="2026-12-17"),
                            dict(self.history, team="2", game="x", date="2026-12-17")])
        self.assertFalse(SOS(box, "2026-12-17").hist)

    def test_guardrails_boundaries_and_precedence(self):
        self.assertEqual(eligible([101.99, 120], [100, 1], 67.49, 1), "PASS_SLOW_LOW_EFFICIENCY")
        self.assertIsNone(eligible([102, 120], [100, 1], 67.49, 25.99))
        self.assertIsNone(eligible([101, 120], [100, 1], 67.5, 25.99))
        self.assertEqual(eligible([110, 120], [100, 25], 70, 26), "PASS_SPREAD")
        self.assertIsNone(eligible([110, 120], [100, 25], 70, -12))
        self.assertEqual(eligible([110, 120], [100, 26], 70, -12), "PASS_SPREAD")
        self.assertEqual(eligible([110, np.nan], [100, 1], 70, 1), "PASS_MISSING_RATINGS")
        self.assertEqual(eligible([110, 120], [100, 1], 70, None), "PASS_PENDING_MARKET")

    def test_rank_population_and_ties(self):
        data = pd.DataFrame({"team_id": [str(i) for i in range(350)],
                             "adj_oe": [500 - i for i in range(350)]})
        data.loc[25, "adj_oe"] = data.loc[24, "adj_oe"]
        ranks = offense_ranks(data)
        self.assertEqual(ranks["24"], 25)
        self.assertEqual(ranks["25"], 25)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            offense_ranks(data.iloc[:349])
        data.loc[349, "adj_oe"] = np.nan
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            offense_ranks(data)

    def test_market_and_parlays_respect_override(self):
        train = pd.DataFrame(columns=["side", "edge", "win"])
        odds = {"main_total": 130, "spread": 15, "provider": "fanduel",
                "alternate_verified": True, "alternate_line": 127,
                "alternate_price": -150, "alternate_provider": "fanduel"}
        base = dict(team_ids=["1", "2"], score_a=70., score_b=70., pace=70.,
                    adj_offenses=[120., 110.], offense_ranks=[1, 150], weak_pair=False)
        result = evaluate(base, train, [], {}, datetime(2026, 12, 17), odds)
        self.assertEqual(result["decision"], "LEAN")
        self.assertEqual(result["spread_cutoff"], 26)
        self.assertAlmostEqual(result["total"], 137.5)
        result.update(game="1")
        second = dict(result, game="2", team_ids=["3", "4"])
        selected = tickets([result, second])
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0]["legs"][0]["spread"], 15)
        base["offense_ranks"] = [26, 150]
        self.assertEqual(evaluate(base, train, [], {}, datetime(2026, 12, 17), odds)["decision"], "PASS_SPREAD")

    def test_shadow_production_end_to_end(self):
        today = datetime.now(ZoneInfo("America/New_York")).date()
        box = pd.read_csv("model/team_box.csv", dtype={"team": str})
        ids = box.team.value_counts().index[:2].tolist()
        population = ids + [f"test{i}" for i in range(350)]
        ratings = pd.DataFrame([dict(team_id=team, date=str(today-timedelta(days=1)),
                                     adj_oe=110., adj_de=105., adj_tempo=70., sos=1., wins=8, losses=2,
                                     team=f"team-{team}") for team in population])
        factors = pd.DataFrame([dict(team_id=team, as_of_date=str(today),
                                     efg_pct=.5, opp_efg_pct=.5, tov_pct=.18, opp_tov_pct=.18,
                                     oreb_pct=.3, opp_oreb_pct=.3, ft_rate=.3, opp_ft_rate=.3)
                                for team in population])
        event = {"events": [{"id": "test-game", "date": (datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),
                              "competitions": [{"competitors": [
                                  {"team": {"id": ids[0], "displayName": "Team A"}},
                                  {"team": {"id": ids[1], "displayName": "Team B"}},
                              ]}]}]}

        class Query:
            def __init__(self):
                self.frames = iter([ratings, factors])
            def execute(self, sql, *args):
                if sql.startswith("SELECT"):
                    self.frame = next(self.frames)
                return self
            def df(self):
                return self.frame.copy()

        with tempfile.TemporaryDirectory() as output:
            patches = [patch("production_v16.duckdb.connect", return_value=Query()),
                       patch("production_v16.urllib.request.urlopen", return_value=io.BytesIO(json.dumps(event).encode())),
                       patch("production_v16.fetch", return_value=([], {})),
                       patch("production_v16.match", return_value=({}, [])),
                       patch.dict(os.environ, {"V17_OUTPUT_DIR": output})]
            with patches[0], patches[1], patches[2], patches[3], patches[4]:
                production_v16.main(engine=v17_model)
            rows = pd.read_csv(Path(output)/"v17_today.csv")
            self.assertEqual(rows.iloc[0].model_version, "V17-Torvik")
            self.assertEqual((rows.iloc[0].decision, rows.iloc[0].decision_reason), ("PASS", "NO_ALT_LINE"))
            self.assertTrue((Path(output)/"v17_parlays.json").exists())


if __name__ == "__main__":
    unittest.main()
