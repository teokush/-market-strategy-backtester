import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from market_backtester.models import Candle
from market_backtester.research import evaluate_strategy_suite, rank_walk_forward_reports
from market_backtester.strategies import MovingAverageCross, BollingerBandBreakout


def candles(count=180):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return [
        Candle(start + timedelta(hours=i), 100+i*0.2, 102+i*0.2, 99+i*0.2, 101+i*0.2)
        for i in range(count)
    ]


class ResearchSuiteTests(unittest.TestCase):
    def test_suite_uses_common_market_and_timeframe(self):
        suite = evaluate_strategy_suite(
            candles(), [MovingAverageCross(3, 8), BollingerBandBreakout(10, 2.0)],
            market="TEST", timeframe="1H",
            initial_train_bars=50, test_bars=30, warmup_bars=20,
        )
        self.assertEqual(len(suite.reports), 2)
        self.assertTrue(all(report.market == "TEST" and report.timeframe == "1H" for report in suite.reports))
        self.assertEqual(
            [fold.test_start for fold in suite.reports[0].folds],
            [fold.test_start for fold in suite.reports[1].folds],
        )

    def test_ranker_excludes_insufficient_evidence(self):
        suite = evaluate_strategy_suite(
            candles(), [MovingAverageCross(3, 8)],
            market="TEST", timeframe="1H",
            initial_train_bars=50, test_bars=30, warmup_bars=20,
        )
        report = suite.reports[0]
        ranked = rank_walk_forward_reports([report], minimum_observations=1000)
        self.assertFalse(ranked[0].eligible)
        self.assertIsNone(ranked[0].score)

    def test_ranker_rejects_mixed_market_or_timeframe(self):
        suite = evaluate_strategy_suite(
            candles(), [MovingAverageCross(3, 8)],
            market="TEST", timeframe="1H",
            initial_train_bars=50, test_bars=30, warmup_bars=20,
        )
        with self.assertRaises(ValueError):
            rank_walk_forward_reports([suite.reports[0], replace(suite.reports[0], market="OTHER")])

    def test_duplicate_strategy_names_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_strategy_suite(
                candles(), [MovingAverageCross(3, 8), MovingAverageCross(4, 9)],
                market="TEST", timeframe="1H",
                initial_train_bars=50, test_bars=30,
            )


if __name__ == "__main__":
    unittest.main()
