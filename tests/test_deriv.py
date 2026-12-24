import unittest
from datetime import datetime, timezone

from market_backtester.deriv import (
    build_candles_request,
    candles_from_deriv_response,
)


class DerivAdapterTests(unittest.TestCase):
    def test_builds_count_request(self):
        request = build_candles_request("R_100", 300, count=500)
        self.assertEqual(request, {
            "ticks_history": "R_100",
            "style": "candles",
            "granularity": 300,
            "end": "latest",
            "count": 500,
        })

    def test_builds_bounded_request(self):
        request = build_candles_request("1HZ100V", 60, start=100, end=200)
        self.assertEqual(request["start"], 100)
        self.assertEqual(request["end"], 200)
        self.assertNotIn("count", request)

    def test_rejects_invalid_request_parameters(self):
        with self.assertRaisesRegex(ValueError, "granularity"):
            build_candles_request("R_100", 45, count=10)
        with self.assertRaisesRegex(ValueError, "both"):
            build_candles_request("R_100", 60, start=100, count=10)
        with self.assertRaises(ValueError):
            build_candles_request("R_100", 60, count=0)

    def test_normalizes_response_to_utc_candles(self):
        response = {
            "msg_type": "candles",
            "candles": [
                {"epoch": 1735689600, "open": 10, "high": 12, "low": 9, "close": 11},
                {"epoch": 1735689660, "open": 11, "high": 13, "low": 10, "close": 12},
            ],
        }
        candles = candles_from_deriv_response(response)
        self.assertEqual(len(candles), 2)
        self.assertEqual(candles[0].timestamp.tzinfo, timezone.utc)
        self.assertEqual(candles[0].timestamp, datetime(2025, 1, 1, tzinfo=timezone.utc))
        self.assertIsNone(candles[0].volume)

    def test_rejects_empty_or_wrong_response(self):
        with self.assertRaisesRegex(ValueError, "msg_type"):
            candles_from_deriv_response({"msg_type": "history"})
        with self.assertRaisesRegex(ValueError, "no candles"):
            candles_from_deriv_response({"msg_type": "candles", "candles": []})

    def test_rejects_out_of_order_candles(self):
        response = {
            "msg_type": "candles",
            "candles": [
                {"epoch": 200, "open": 10, "high": 12, "low": 9, "close": 11},
                {"epoch": 100, "open": 11, "high": 13, "low": 10, "close": 12},
            ],
        }
        with self.assertRaisesRegex(ValueError, "strictly chronological"):
            candles_from_deriv_response(response)

    def test_surfaces_api_errors(self):
        with self.assertRaisesRegex(ValueError, "Deriv API error"):
            candles_from_deriv_response({"error": {"message": "Invalid symbol"}})


if __name__ == "__main__":
    unittest.main()
