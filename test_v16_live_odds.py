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
from urllib.parse import parse_qs, urlparse

from v16_live_odds import alternate_offer, fetch_alternates


def book(name, outcomes):
    return {"key": name, "markets": [{"key": "alternate_totals", "outcomes": outcomes}]}


def over(line, price):
    return {"name": "Over", "point": line, "price": price}


class AlternateOddsTests(unittest.TestCase):
    def test_fanduel_only_price_and_half_point_boundaries(self):
        event = {"bookmakers": [book("draftkings", [over(137, -110)]),
                               book("fanduel", [over(136.5, -165), over(137.5, -110),
                                                over(137, -166), over(136.49, -100),
                                                {"name": "Under", "point": 137, "price": -110}])]}
        offer = alternate_offer(event, 140)
        self.assertEqual((offer["provider"], offer["line"], offer["price"]), ("fanduel", 137.5, -110))
        event["bookmakers"][1] = book("fanduel", [over(137, -166)])
        self.assertIsNone(alternate_offer(event, 140))
        self.assertIsNone(alternate_offer({"bookmakers": [book("betrivers", [over(137, -110)])]}, 140))
        self.assertIsNone(alternate_offer({"bookmakers": [book("fanduel", [over(137.51, -110)])]}, 140))
        self.assertEqual(alternate_offer({"bookmakers": [book("fanduel", [over(136.5, -165)])]}, 140)["price"], -165)

    def test_fetch_event_odds_and_fail_closed_on_error(self):
        class Response(io.BytesIO):
            headers = {"x-requests-remaining": "42"}
        matched = {"1": {"event_id": "event1", "main_total": 140},
                   "2": {"event_id": "event2", "main_total": 150}}
        data = {"id": "event1", "bookmakers": [book("fanduel", [over(137, -160)])]}
        response = Response(json.dumps(data).encode())
        error = urllib.error.HTTPError("https://example.invalid", 429, "rate limit", {}, None)
        with patch.dict(os.environ, {"ODDS_API_KEY": "test-key"}), \
             patch("v16_live_odds.urllib.request.urlopen", side_effect=[response, error]) as request:
            audit = fetch_alternates(matched)
        url = request.call_args_list[0].args[0]
        self.assertIn("/events/event1/odds?", url)
        self.assertIn("markets=alternate_totals", url)
        self.assertEqual(parse_qs(urlparse(url).query)["bookmakers"], ["fanduel,draftkings"])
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

if __name__ == "__main__":
    unittest.main()
