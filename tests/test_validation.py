import unittest
from datetime import datetime, timedelta, timezone

from market_backtester.engine import BacktestEngine
from market_backtester.models import Candle
from market_backtester.strategies import MovingAverageCross
from market_backtester.validation import walk_forward_evaluate


def sample_candles(count=100):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return [
        Candle(start + timedelta(hours=i), 100+i, 102+i, 99+i, 101+i)
        for i in range(count)
    ]


class WalkForwardTests(unittest.TestCase):
    def test_creates_chronological_non_overlapping_folds(self):
        report = walk_forward_evaluate(
            sample_candles(), MovingAverageCross(fast=3, slow=5),
            market="SYNTHETIC_FIXTURE", timeframe="1H",
            initial_train_bars=40, test_bars=20, warmup_bars=10,
        )
        self.assertGreaterEqual(len(report.folds), 2)
        self.assertEqual(report.total_test_observations, sum(f.observations for f in report.folds))
        for left, right in zip(report.folds, report.folds[1:]):
            self.assertLessEqual(left.test_end, right.test_start)
        self.assertEqual(report.combined_summary.periods, report.total_test_observations)

    def test_rejects_invalid_configuration(self):
        with self.assertRaises(ValueError):
            walk_forward_evaluate(
                sample_candles(), MovingAverageCross(),
                market="TEST", timeframe="1H",
                initial_train_bars=2, test_bars=20,
            )

    def test_requires_enough_data_for_complete_test_interval(self):
        with self.assertRaises(ValueError):
            walk_forward_evaluate(
                sample_candles(10), MovingAverageCross(),
                market="TEST", timeframe="1H",
                initial_train_bars=9, test_bars=20,
            )

    def test_costs_are_applied_in_test_folds(self):
        report = walk_forward_evaluate(
            sample_candles(), MovingAverageCross(fast=3, slow=5),
            market="TEST", timeframe="1H",
            initial_train_bars=40, test_bars=20, warmup_bars=10,
            engine=BacktestEngine(transaction_cost_bps=5, periods_per_year=8760),
        )
        self.assertEqual(report.combined_summary.periods, report.total_test_observations)


if __name__ == "__main__":
    unittest.main()
