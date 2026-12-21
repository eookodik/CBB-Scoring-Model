import csv
import io
import json
import os
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

from v16_live_odds import alternate_offer, fetch_alternates


def book(name, outcomes):
    return {"key": name, "markets": [{"key": "alternate_totals", "outcomes": outcomes}]}


def over(line, price):
    return {"name": "Over", "point": line, "price": price}


class AlternateOddsTests(unittest.TestCase):
    def test_fanduel_only_price_and_half_point_boundaries(self):
        event = {"bookmakers": [book("draftkings", [over(137, -110)]),
                               book("fanduel", [over(136.5, -185), over(137.5, -110),
                                                over(137, -186), over(136.49, -100),
                                                {"name": "Under", "point": 137, "price": -110}])]}
        offer = alternate_offer(event, 140)
        self.assertEqual((offer["provider"], offer["line"], offer["price"]), ("fanduel", 137.5, -110))
        event["bookmakers"][1] = book("fanduel", [over(137, -186)])
        self.assertIsNone(alternate_offer(event, 140))
        self.assertIsNone(alternate_offer({"bookmakers": [book("betrivers", [over(137, -110)])]}, 140))
        self.assertIsNone(alternate_offer({"bookmakers": [book("fanduel", [over(137.51, -110)])]}, 140))
        self.assertEqual(alternate_offer({"bookmakers": [book("fanduel", [over(136.5, -185)])]}, 140)["price"], -185)

    def test_fetch_event_odds_and_fail_closed_on_error(self):
        class Response(io.BytesIO):
            headers = {"x-requests-remaining": "42"}
        matched = {"1": {"event_id": "event1", "main_total": 140},
                   "2": {"event_id": "event2", "main_total": 150}}
        data = {"id": "event1", "bookmakers": [book("fanduel", [over(137, -170)])]}
        response = Response(json.dumps(data).encode())
        error = urllib.error.HTTPError("https://example.invalid", 429, "rate limit", {}, None)
        with patch.dict(os.environ, {"ODDS_API_KEY": "test-key"}), \
             patch("v16_live_odds.urllib.request.urlopen", side_effect=[response, error]) as request:
            audit = fetch_alternates(matched)
        url = request.call_args_list[0].args[0]
        self.assertIn("/events/event1/odds?", url)
        self.assertIn("markets=alternate_totals", url)
        self.assertEqual([x["status"] for x in audit], ["OFFERED", "HTTP_ERROR"])
        self.assertTrue(matched["1"]["alternate_verified"])
        self.assertFalse(matched["2"]["alternate_verified"])
        self.assertNotIn("test-key", repr(audit))

    def test_empty_missing_or_wrong_event_never_verifies_stale_offer(self):
        class Response(io.BytesIO):
            headers = {}
        payloads = [
            {"id": "event1", "bookmakers": [book("fanduel", [])]},
            {"id": "event2", "bookmakers": [{"key": "fanduel", "markets": []}]},
            {"id": "other", "bookmakers": [book("fanduel", [over(137, -150)])]},
        ]
        matched = {
            str(i): dict(event_id=f"event{i}", main_total=140, alternate_verified=True,
                         alternate_line=137, alternate_price=-150, alternate_provider="fanduel")
            for i in range(1, 4)
        }
        with patch.dict(os.environ, {"ODDS_API_KEY": "test-key"}), \
             patch("v16_live_odds.urllib.request.urlopen",
                   side_effect=[Response(json.dumps(p).encode()) for p in payloads]):
            audit = fetch_alternates(matched)
        self.assertEqual([x["status"] for x in audit], ["NO_ALT_LINE", "NO_ALT_LINE", "FETCH_ERROR"])
        for odds in matched.values():
            self.assertFalse(odds["alternate_verified"])
            self.assertNotIn("alternate_line", odds)

    def test_betrivers_only_alternate_is_reported_unavailable(self):
        class Response(io.BytesIO):
            headers = {}

        matched = {"1": {"event_id": "event1", "main_total": 140}}
        payload = {"id": "event1", "bookmakers": [book("betrivers", [over(137, -150)])]}
        with patch.dict(os.environ, {"ODDS_API_KEY": "test-key"}), \
             patch("v16_live_odds.urllib.request.urlopen",
                   return_value=Response(json.dumps(payload).encode())):
            audit = fetch_alternates(matched)
        self.assertEqual(audit[0]["status"], "NO_ALT_LINE")
        self.assertFalse(matched["1"]["alternate_verified"])
        self.assertNotIn("alternate_provider", matched["1"])

    def test_publisher_withholds_unverified_rows(self):
        workflow = (Path(__file__).parent / ".github/workflows/parallel-slate.yml").read_text()
        script = workflow.split("          python - <<'PY'\n", 1)[1].split("          PY\n", 1)[0]
        script = "\n".join(line[10:] for line in script.splitlines())
        now = datetime.now(ZoneInfo("America/New_York"))
        start = (now + timedelta(hours=2)).isoformat()
        def row(game, decision, alt, verified):
            return dict(game=game, start=start, team_a="Home"+game, team_b="Away"+game,
                        team_ids="['1', '2']", main_total="140", buydown_total="137", line="137",
                        edge="3.5", spread="4", historical_band_rate=".6", spread_cutoff="12",
                        decision=decision, guardrails_applied="True", alt_offered=alt,
                        paper_track_only="False", priority_floor_met="False",
                        alternate_verified=verified, alternate_provider="fanduel", price="-150",
                        alternate_line="137", alternate_price="-150",
                        decision_reason="NO_ALT_LINE" if alt=="no" else "")
        rows = [row("yes", "STRONG LEAN", "yes", "True"),
                dict(row("high", "STRONG LEAN", "yes", "True"),
                     main_total="149.5", buydown_total="146.5", line="146.5",
                     alternate_line="146.5", priority_floor_met="True"),
                row("no", "PASS", "no", "False"),
                row("old", "LEAN", "", ""),
                dict(row("paper", "LEAN", "yes", "True"), paper_track_only="True"),
                dict(row("bad", "STRONG LEAN", "yes", "True"), alternate_price="-200")]
        stale = row("stale", "STRONG LEAN", "yes", "True")
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                path = Path("collected/v16-shadow-predictions/v16_today.csv")
                path.parent.mkdir(parents=True)
                with path.open("w", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
                    writer.writeheader()
                    writer.writerows(rows)
                ledger = Path("results") / now.date().isoformat() / "v16_daily_ledger.csv"
                ledger.parent.mkdir(parents=True)
                with ledger.open("w", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=stale.keys())
                    writer.writeheader()
                    writer.writerow(stale)
                with patch.dict(os.environ, {"GITHUB_RUN_ID": "123", "V15_STATUS": "success",
                                            "V16_STATUS": "success"}):
                    exec(compile(script, "parallel-slate.yml", "exec"), {})
                text = Path("results/README.md").read_text()
                copied = Path("results") / now.date().isoformat() / "123/v16-shadow-predictions/v16_today.csv"
                with copied.open() as f:
                    saved = {r["game"]: r for r in csv.DictReader(f)}
                with patch.dict(os.environ, {"GITHUB_RUN_ID": "124", "V15_STATUS": "success",
                                            "V16_STATUS": "failure"}):
                    exec(compile(script, "parallel-slate.yml", "exec"), {})
                failed_report = Path("results/README.md").read_text()
            finally:
                os.chdir(cwd)
        active = text.split("## Alternate line availability", 1)[0]
        self.assertIn("Awayyes @ Homeyes", active)
        self.assertIn("Awayyes @ Homeyes | 140 | 137 | 140.50 | 3.50 | yes | fanduel | -150 | STRONG LEAN |", active)
        self.assertIn("Awayhigh @ Homehigh | 149.5 | 146.5 | 150.00 | 3.50 | yes | fanduel | -150 | TOP PRIORITY |", active)
        self.assertNotIn("Awayno @ Homeno", active)
        self.assertNotIn("Awayold @ Homeold", active)
        self.assertNotIn("Awaybad @ Homebad", active)
        self.assertNotIn("Awaystale @ Homestale", active)
        self.assertNotIn("Awaypaper @ Homepaper", active)
        self.assertIn("Awaypaper @ Homepaper", text.split("## Paper-track only", 1)[1])
        self.assertIn("| Awayno @ Homeno | no | PASS | NO_ALT_LINE |", text)
        self.assertIn("| Awayold @ Homeold | no | PASS | NO_ALT_LINE |", text)
        self.assertIn("| Awaystale @ Homestale | no | PASS | NO_ALT_LINE |", text)
        self.assertEqual((saved["bad"]["decision"], saved["bad"]["decision_reason"],
                          saved["bad"]["alt_offered"]), ("PASS", "NO_ALT_LINE", "no"))
        self.assertIn("| Awayyes @ Homeyes | no | PASS | NO_ALT_LINE |", failed_report)


if __name__ == "__main__":
    unittest.main()
