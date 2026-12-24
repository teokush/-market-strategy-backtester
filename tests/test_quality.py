import unittest
from datetime import datetime, timedelta, timezone

from market_backtester.models import Candle
from market_backtester.quality import audit_candles


def candle(minute, *, volume=None, tz=timezone.utc):
    return Candle(
        timestamp=datetime(2025, 1, 1, tzinfo=tz) + timedelta(minutes=minute),
        open=10, high=12, low=9, close=11, volume=volume,
    )


class DataQualityTests(unittest.TestCase):
    def test_clean_regular_series(self):
        report = audit_candles([candle(0), candle(1), candle(2)], 60)
        self.assertTrue(report.is_clean)
        self.assertEqual(report.candle_count, 3)
        self.assertEqual(report.estimated_missing_intervals, 0)

    def test_reports_gap_without_filling_data(self):
        original = [candle(0), candle(1), candle(4)]
        report = audit_candles(original, 60)
        self.assertEqual(report.estimated_missing_intervals, 2)
        self.assertEqual(len(report.gaps), 1)
        self.assertEqual(len(original), 3)

    def test_reports_duplicate_timestamps(self):
        report = audit_candles([candle(0), candle(0)], 60)
        self.assertEqual(report.duplicate_timestamps, 1)
        self.assertFalse(report.is_clean)

    def test_reports_naive_timestamps(self):
        naive = candle(0, tz=None)
        report = audit_candles([naive])
        self.assertEqual(report.timezone_naive_timestamps, 1)

    def test_reports_invalid_volume(self):
        report = audit_candles([candle(0, volume=-2)])
        self.assertEqual(report.invalid_volume_rows, 1)

    def test_rejects_nonpositive_expected_interval(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            audit_candles([candle(0)], 0)


if __name__ == "__main__":
    unittest.main()
