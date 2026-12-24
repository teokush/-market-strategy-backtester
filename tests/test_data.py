import unittest

from market_backtester.data import candles_from_rows


class CandleImportTests(unittest.TestCase):
    def test_loads_timezone_aware_rows(self):
        rows = [
            {"timestamp": "2025-01-01T00:00:00Z", "open": "10", "high": "12", "low": "9", "close": "11", "volume": "50"},
            {"timestamp": "2025-01-01T01:00:00Z", "open": "11", "high": "13", "low": "10", "close": "12", "volume": ""},
        ]
        result = candles_from_rows(rows)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].volume, 50)
        self.assertIsNone(result[1].volume)

    def test_rejects_timezone_naive_timestamp(self):
        rows = [
            {"timestamp": "2025-01-01T00:00:00", "open": "10", "high": "12", "low": "9", "close": "11"}
        ]
        with self.assertRaisesRegex(ValueError, "timezone"):
            candles_from_rows(rows)

    def test_rejects_duplicate_or_unsorted_timestamps(self):
        rows = [
            {"timestamp": "2025-01-01T00:00:00Z", "open": "10", "high": "12", "low": "9", "close": "11"},
            {"timestamp": "2025-01-01T00:00:00Z", "open": "11", "high": "13", "low": "10", "close": "12"},
        ]
        with self.assertRaisesRegex(ValueError, "strictly chronological"):
            candles_from_rows(rows)


if __name__ == "__main__":
    unittest.main()
