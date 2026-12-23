import csv
import io
import json
import unittest
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

import grade_cbb as grade


def event(game, a="10", b="20", score_a="70", score_b="65", completed=True):
    return {
        "id": game, "date": "2026-12-16T23:00:00Z",
        "status": {"type": {"completed": completed}},
        "competitions": [{"competitors": [
            {"team": {"id": a, "displayName": "Home"}, "score": score_a},
            {"team": {"id": b, "displayName": "Away"}, "score": score_b},
        ]}],
    }


def row(issued, decision="LEAN", edge="2.5", line="134.5"):
    return {"game": "1", "team_a": "Home", "team_b": "Away", "team_ids": "['10', '20']",
            "issued": issued, "start": "2026-12-16T23:00:00Z", "decision": decision,
            "side": "OVER", "edge": edge, "buydown_total": line}


def csv_text(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


class GraderTests(unittest.TestCase):
    def test_priority_floor_is_respected_without_rewriting_old_tiers(self):
        strong = row("2026-12-16T15:00:00Z", "STRONG LEAN", "3.7")
        self.assertEqual(grade.tier(strong), "TOP PRIORITY")
        self.assertEqual(grade.tier(dict(strong, priority_floor_met="False")), "STRONG LEAN")
        self.assertEqual(grade.tier(dict(strong, priority_floor_met="True")), "TOP PRIORITY")

    def test_latest_pre_tip_decision_and_later_pass(self):
        first = row("2026-12-16T15:00:00Z")
        refresh = row("2026-12-16T21:00:00Z", "STRONG LEAN", "3.7")
        late = row("2026-12-16T23:01:00Z", "PASS")
        versions = [("results/2026-12-16/1/v16_today.csv", grade.timestamp(first["issued"]), csv_text([first])),
                    ("results/2026-12-16/2/v16_today.csv", grade.timestamp(refresh["issued"]), csv_text([refresh, late]))]
        latest, _, _ = grade.read_archives(versions)
        picks = grade.make_picks(latest, {"1": event("1")})
        self.assertEqual((picks[0]["tier"], picks[0]["result"]), ("TOP PRIORITY", "WIN"))
        passed = row("2026-12-16T22:00:00Z", "PASS")
        versions.append(("results/2026-12-16/3/v16_today.csv", grade.timestamp(passed["issued"]), csv_text([passed])))
        latest, _, _ = grade.read_archives(versions)
        self.assertEqual(grade.make_picks(latest, {"1": event("1")}), [])

    def test_score_validation_and_push(self):
        latest, _, _ = grade.read_archives([("results/2026-12-16/1/v16_today.csv", grade.timestamp("2026-12-16T16:00:00Z"),
                                             csv_text([row("2026-12-16T15:00:00Z", line="135")]))])
        self.assertEqual(grade.make_picks(latest, {"1": event("1")})[0]["result"], "PUSH")
        self.assertEqual(grade.make_picks(latest, {"1": event("1", completed=False)})[0]["result"], "PENDING")
        with self.assertRaisesRegex(ValueError, "teams do not match"):
            grade.make_picks(latest, {"1": event("1", a="30")})

    def test_matchup_dedup_and_post_tip_publication(self):
        first = row("2026-12-16T15:00:00Z")
        refreshed = dict(first, game="2", issued="2026-12-16T21:00:00Z", decision="STRONG LEAN", edge="3.1")
        late = dict(first, game="3", issued="2026-12-16T22:00:00Z", decision="PASS")
        versions = [("results/2026-12-16/1/v16_today.csv", grade.timestamp("2026-12-16T15:01:00Z"), csv_text([first])),
                    ("results/2026-12-16/2/v16_today.csv", grade.timestamp("2026-12-16T21:01:00Z"), csv_text([refreshed])),
                    ("results/2026-12-16/3/v16_today.csv",
                     grade.timestamp("2026-12-16T23:01:00Z"), csv_text([late]))]
        latest, _, _ = grade.read_archives(versions)
        self.assertEqual(list(latest), [("2026-12-16", "2")])

    def test_parlay_dedup_lines_and_pushes(self):
        published = grade.timestamp("2026-12-16T15:00:00Z")
        first = row("2026-12-16T14:00:00Z")
        second = dict(first, game="2", team_a="Other", team_b="Visitor", team_ids="['30', '40']")
        latest, _, _ = grade.read_archives([("results/2026-12-16/1/v16_today.csv", published, csv_text([first, second]))])
        text = ("## Parlays\n### Parlay #1\n"
                "| Time | Matchup | Main | Buy-Down Over | Projection | Edge | Decision |\n"
                "| 6 PM | Away @ Home | 138 | 135 | 140 | 5 | LEAN |\n"
                "| 6 PM | Visitor @ Other | 138 | 134 | 140 | 5 | LEAN |\n")
        tickets = grade.parse_tickets([("2026-12-16", "one", published, text),
                                      ("2026-12-16", "two", published, text)], latest)
        self.assertEqual(len(tickets), 1)
        self.assertEqual(grade.grade_ticket(tickets[0], {"1": event("1"), "2": event("2")}), "WIN")
        self.assertEqual(grade.grade_ticket(tickets[0], {"1": event("1"), "2": event("2", completed=False)}), "PENDING")
        self.assertEqual(grade.grade_ticket(tickets[0], {"1": event("1", score_a="60"), "2": event("2", completed=False)}), "LOSS")
        tickets[0]["legs"] = [("1", Decimal("135")), ("2", Decimal("135"))]
        self.assertEqual(grade.grade_ticket(tickets[0], {"1": event("1"), "2": event("2")}), "PUSH")

    def test_parlay_matching_survives_competitor_order_reversal(self):
        published = grade.timestamp("2026-12-16T15:00:00Z")
        first = dict(row("2026-12-16T14:00:00Z"), team_a="Away", team_b="Home")
        second = dict(first, game="2", team_a="Other", team_b="Visitor", team_ids="['30', '40']")
        latest, _, _ = grade.read_archives([("results/2026-12-16/1/v16_today.csv",
                                             published, csv_text([first, second]))])
        text = ("## Parlays\n### Parlay #1\n"
                "| 6 PM | Away @ Home | 138 | 135 | 140 | 5 | LEAN |\n"
                "| 6 PM | Visitor @ Other | 138 | 134 | 140 | 5 | LEAN |\n")
        tickets = grade.parse_tickets([("2026-12-16", "one", published, text)], latest)
        self.assertEqual({game for game, _ in tickets[0]["legs"]}, {"1", "2"})

    def test_new_ruleset_ledger_does_not_reclassify_historical_picks(self):
        base = dict(game_id="1", matchup="Away @ Home", tier="LEAN", edge="4.5",
                    era="V16 live", result="WIN")
        picks = [dict(base, date="2026-12-23"),
                 dict(base, date="2026-12-22", ruleset=grade.DEFENSIVE_GATE_RULESET),
                 dict(base, date="2026-12-23", ruleset=grade.DEFENSIVE_GATE_RULESET, result="LOSS")]
        summary = grade.report(picks, [], {}, date(2026, 12, 24), True)
        section = summary.split("### V16.1 Defensive-Gate Model")[1].split("###")[0]
        self.assertIn("| All picks | 0-1-0 | 0.0% | 0 |", section)
        self.assertNotIn("Published parlays", section)

    def test_markdown_only_and_exact_watchlist_bounds(self):
        published = grade.timestamp("2026-12-16T15:00:00Z")
        text = ("## Selections\n| Matchup | Provider | Main total | Over -3 | Spread | Edge | Rating |\n"
                "| Away @ Home | fanduel | 138 | 135 | 1 | 3.50 | STRONG LEAN |\n")
        latest = {}
        grade.add_markdown_only(latest, [("2026-12-16", "results/2026-12-16/1/README.md", published, text)],
                                set(), {"1": event("1")})
        picks = grade.make_picks(latest, {"1": event("1")})
        self.assertEqual(picks[0]["tier"], "STRONG LEAN")
        picks[0]["edge"] = "4.009"
        section = "\n".join(grade.render_section("test", picks, [], {}))
        self.assertIn("| 4.01–5.00 Watchlist* | 0-0-0 | N/A | 0 |", section)
        picks[0]["edge"] = "4.01"
        section = "\n".join(grade.render_section("test", picks, [], {}))
        self.assertIn("| 4.01–5.00 Watchlist* | 0-0-1 | N/A | 0 |", section)

    def test_metrics_and_season_window(self):
        self.assertEqual(grade.metrics(["WIN", "LOSS", "PUSH", "PENDING"]), ("1-1-1", "50.0%", 1))
        summary = grade.report([], [], {}, date(2026, 12, 17), True)
        self.assertIn("Last 7 Days — 2026-12-10 through 2026-12-16", summary)

    def test_paper_picks_are_graded_separately(self):
        paper = dict(row("2026-12-16T15:00:00Z"), paper_track_only="True")
        versions = [("results/2026-12-16/1/v16_today.csv",
                     grade.timestamp("2026-12-16T16:00:00Z"), csv_text([paper]))]
        latest, _, _ = grade.read_archives(versions)
        picks = grade.make_picks(latest, {"1": event("1")})
        self.assertTrue(picks[0]["paper_track_only"])
        summary = "\n".join(grade.render_section("test", picks, [], {}))
        self.assertIn("| All picks | 0-0-0 | N/A | 0 |", summary)
        self.assertIn("| Paper-track only | 1-0-0 | 100.0% | 0 |", summary)

    def test_api_scores_and_network_errors(self):
        response = json.dumps({"events": [event("1")]}).encode()
        with patch("grade_cbb.urllib.request.urlopen", return_value=io.BytesIO(response)) as fetch:
            scores = grade.load_scoreboards({date(2026, 12, 16)}, False)
        self.assertEqual(sum(grade.final_score(scores["1"]).values()), 135)
        self.assertIn("dates=20261216", fetch.call_args.args[0].full_url)
        with patch("grade_cbb.urllib.request.urlopen", side_effect=OSError("ESPN unavailable")):
            with self.assertRaisesRegex(OSError, "ESPN unavailable"):
                grade.load_scoreboards({date(2026, 12, 16)}, False)

    def test_last_night_excludes_incomplete_slate(self):
        base = dict(game_id="1", matchup="Away @ Home", tier="LEAN", edge="2.5",
                    era="V16 live", result="WIN")
        picks = [dict(base, date="2026-12-15"), dict(base, date="2026-12-16", result="PENDING")]
        summary = grade.report(picks, [], {}, date(2026, 12, 17), True)
        self.assertIn("Last Night — 2026-12-15", summary)
        self.assertIn("Earlier games awaiting an ESPN final", summary)


if __name__ == "__main__":
    unittest.main()
