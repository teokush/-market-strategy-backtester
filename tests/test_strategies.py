import unittest
from datetime import datetime, timedelta, timezone

from market_backtester.models import Candle
from market_backtester.strategies import HangingManConfirmation


def make_candle(day, open_, high, low, close):
    return Candle(
        datetime(2025, 1, 1, tzinfo=timezone.utc) + timedelta(days=day),
        open_, high, low, close,
    )


class HangingManConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.strategy = HangingManConfirmation()
        self.pattern = make_candle(0, 10.8, 11.1, 8.8, 11.0)

    def test_confirms_only_after_close_below_candidate_low(self):
        confirmation = make_candle(1, 9.0, 9.2, 8.5, 8.7)
        self.assertEqual(self.strategy.signal([self.pattern, confirmation], 1), -1)

    def test_no_signal_without_confirmation(self):
        confirmation = make_candle(1, 9.0, 9.5, 8.9, 9.1)
        self.assertEqual(self.strategy.signal([self.pattern, confirmation], 1), 0)

    def test_no_signal_at_candidate_bar(self):
        self.assertEqual(self.strategy.signal([self.pattern], 0), 0)

    def test_rejects_candle_without_long_lower_shadow(self):
        ordinary = make_candle(0, 10.0, 10.8, 9.8, 10.2)
        confirmation = make_candle(1, 9.7, 9.9, 9.0, 9.1)
        self.assertEqual(self.strategy.signal([ordinary, confirmation], 1), 0)

    def test_validates_parameters(self):
        with self.assertRaises(ValueError):
            HangingManConfirmation(lower_shadow_body_ratio=0)


if __name__ == "__main__":
    unittest.main()
