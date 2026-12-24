# Out-of-Sample Strategy Suite

The research module runs a fixed set of strategies across identical chronological walk-forward windows and ranks only reports from one market and timeframe.

## Example

```python
from market_backtester.research import evaluate_strategy_suite, rank_walk_forward_reports
from market_backtester.strategies import MovingAverageCross, BollingerBandBreakout

suite = evaluate_strategy_suite(
    candles,
    [MovingAverageCross(10, 30), BollingerBandBreakout(20, 2.0)],
    market="EURUSD",
    timeframe="1H",
    initial_train_bars=500,
    test_bars=100,
    warmup_bars=100,
)
ranking = rank_walk_forward_reports(
    suite.reports,
    minimum_observations=300,
    minimum_folds=3,
)
for row in ranking:
    print(row.strategy, row.eligible, row.reason, row.score)
```

## Interpretation

- Each candidate receives the same market data, chronological test windows and transaction-cost settings.
- The strategy rules and parameters are fixed; this routine does not tune them on test data.
- Scores use combined out-of-sample Sharpe ratio, with maximum drawdown as a tie-breaker.
- A candidate can be eligible even when its return is negative. Eligibility means enough observations and folds for comparison, not a positive result.
- Mixed markets and timeframes are rejected. Run separate suites for each instrument/timeframe.
- This is a provisional comparison, not proof of future performance. Publish dataset hashes, costs, sample sizes and validation splits with any result.
