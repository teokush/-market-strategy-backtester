# Validation and Ranking Protocol

## Required before any ranking

Every run must record:
- Repository commit and strategy version.
- Market, venue/provider, symbol, timeframe and date range.
- Timestamp timezone and candle construction rules.
- Data source, retrieval date, missing-bar handling and corporate-action policy.
- Strategy parameters and deterministic entry/exit definitions.
- Spread, slippage, commissions and other cost assumptions.
- Development, validation and untouched out-of-sample date ranges.

## Execution assumptions

- Signals use completed bars only.
- A signal formed at bar close is applied no earlier than the next bar open.
- Costs are charged when exposure changes.
- No future data, revised labels or repainting indicators may influence earlier decisions.
- OHLC bars cannot reveal intrabar ordering. Stop/target studies need lower-resolution data or conservative ambiguity handling.

## Metrics

Report at minimum:
- Total and annualized return.
- Annualized volatility and Sharpe ratio (with the risk-free-rate assumption documented).
- Maximum drawdown.
- Win-period rate.
- Number of observations and exposure changes.
- Results before and after estimated costs.

Additional robustness checks:
- Walk-forward evaluation.
- Parameter sensitivity and nearby-parameter stability.
- Different market regimes and timeframes.
- Bootstrap or other uncertainty analysis where appropriate.
- Comparison against buy-and-hold or simple market baselines where meaningful.

## Ranking policy

Do not rank strategies on in-sample return alone. A candidate must pass data-quality checks, have adequate sample size, and show acceptable out-of-sample stability. Publish separate rankings by asset class and instrument. Keep strategies with incompatible data requirements in separate groups.

A high historical score is not proof of future performance and is not a recommendation to trade.
