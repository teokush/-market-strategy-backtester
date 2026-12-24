import unittest

from market_backtester.models import PerformanceSummary
from market_backtester.ranking import rank_candidates


def summary(*, periods=150, sharpe=1.0, volatility=0.2, drawdown=-0.1):
    return PerformanceSummary(
        total_return=0.1,
        annualized_return=0.05,
        annualized_volatility=volatility,
        sharpe_ratio=sharpe,
        max_drawdown=drawdown,
        win_period_rate=0.52,
        periods=periods,
    )


class RankingTests(unittest.TestCase):
    def test_short_history_is_not_ranked_as_eligible(self):
        results = rank_candidates(
            {"short_sample": summary(periods=20), "long_sample": summary()},
            minimum_periods=100,
        )
        self.assertEqual(results[0].name, "long_sample")
        self.assertFalse(results[1].eligible)

    def test_zero_volatility_is_excluded(self):
        results = rank_candidates(
            {"flat": summary(volatility=0.0)},
            minimum_periods=100,
        )
        self.assertFalse(results[0].eligible)
        self.assertIsNone(results[0].score)


if __name__ == "__main__":
    unittest.main()
