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
    for i, (op, cl) in enumerate([(100, 101), (102, 103), (103, 102), (102, 104)]):
        bars.append(Candle(start + timedelta(days=i), op, max(op, cl) + 1, min(op, cl) - 1, cl))
    return bars


class BacktestEngineTests(unittest.TestCase):
    def test_next_bar_return_and_cost(self):
        engine = BacktestEngine(transaction_cost_bps=10, periods_per_year=252)
        result = engine.run(candles(), AlwaysLong(), market="TEST", timeframe="1D")
        self.assertEqual(result.periods if hasattr(result, "periods") else len(result.period_returns), 3)
        self.assertAlmostEqual(result.period_returns[0], 103 / 102 - 1 - 0.001, places=9)

    def test_summary_has_drawdown(self):
        engine = BacktestEngine()
        result = engine.run(candles(), AlwaysLong(), market="TEST", timeframe="1D")
        summary = engine.summarize(result)
        self.assertEqual(summary.periods, 3)
        self.assertLessEqual(summary.max_drawdown, 0)

    def test_rejects_unsorted_data(self):
        engine = BacktestEngine()
        bars = candles()
        with self.assertRaises(ValueError):
            engine.run(list(reversed(bars)), AlwaysLong(), market="TEST", timeframe="1D")


if __name__ == "__main__":
    unittest.main()
