# Walk-forward evaluation

The package includes a chronological fixed-rule walk-forward evaluator.

`walk_forward_evaluate` accepts a candle sequence, a strategy, an initial prefix
length, test-window length, optional step and optional warm-up prefix. It emits
per-fold summaries and a combined out-of-sample summary. Only return periods
whose signal candle belongs to the test window are counted. The warm-up prefix
is available to indicator calculations but its returns are excluded.

## Important limits

- This is fixed-parameter evaluation, not parameter optimization.
- A strategy must obey the contract: a signal at index i may use only candles
  through i. The evaluator cannot automatically prove arbitrary third-party
  strategy code has no look-ahead; dedicated future-perturbation tests should
  be added for each implementation.
- Folds are chronological. Use non-overlapping test windows for the primary
  report; overlapping steps create dependent observations.
- Period annualization must match the dataset timeframe and calendar.
- Use provider-licensed historical data, audit quality, record provenance and
  document costs before interpreting any results.
- A synthetic fixture validates software behaviour only. It is not a market
  dataset and must never be presented as evidence of strategy performance.
