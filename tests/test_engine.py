from datetime import datetime, timedelta, timezone
import unittest

from market_backtester.engine import BacktestEngine
from market_backtester.models import Candle


class AlwaysLong:
    name = "always_long"

    def signal(self, candles, index):
        return 1


def candles():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    bars = []
    for i, op in enumerate([100, 102, 105, 108]):
        bars.append(Candle(start + timedelta(days=i), op, op + 2, op - 1, op + 1))
    return bars


class BacktestEngineTests(unittest.TestCase):
    def test_next_open_to_next_open_return_and_cost(self):
        engine = BacktestEngine(transaction_cost_bps=10, periods_per_year=252)
        result = engine.run(candles(), AlwaysLong(), market="TEST", timeframe="1D")
        self.assertEqual(len(result.period_returns), 2)
        # First position enters at 102 and exits at 105; this includes the
        # gap from the prior close through the next open.
        self.assertAlmostEqual(result.period_returns[0], 105 / 102 - 1 - 0.001, places=9)
        self.assertAlmostEqual(result.period_returns[1], 108 / 105 - 1, places=9)

    def test_gap_is_included(self):
        result = BacktestEngine().run(candles(), AlwaysLong(), market="TEST", timeframe="1D")
        self.assertAlmostEqual(result.period_returns[0], 105 / 102 - 1, places=9)

    def test_summary_has_drawdown(self):
        engine = BacktestEngine()
        result = engine.run(candles(), AlwaysLong(), market="TEST", timeframe="1D")
        summary = engine.summarize(result)
        self.assertEqual(summary.periods, 2)
        self.assertLessEqual(summary.max_drawdown, 0)

    def test_rejects_unsorted_data(self):
        engine = BacktestEngine()
        with self.assertRaises(ValueError):
            engine.run(list(reversed(candles())), AlwaysLong(), market="TEST", timeframe="1D")


if __name__ == "__main__":
    unittest.main()
