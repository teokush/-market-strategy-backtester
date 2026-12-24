# Market Strategy Backtester

A research-only, historical testing platform for comparing deterministic strategy rules across forex, equities, precious metals and supported synthetic-index datasets.

**No brokerage connection, live orders, account credentials or trade execution.** Results are historical simulations and are not predictions or recommendations.

## Current status

This repository starts with a small, auditable foundation:
- A normalized OHLCV candle model.
- A deterministic signal/backtest engine with explicit next-bar-open application.
- A normalized, timezone-aware CSV candle loader.
- A Deriv historical candle request builder and response normalizer (transport remains separate).
- A non-destructive dataset quality auditor for timestamp order, timezone, numeric validity and possible gaps.
- A JSON dataset registry for provenance, date coverage, checksums and explicit licence-status tracking.
- A local ingestion pipeline that loads CSVs, audits them, fingerprints source files and registers metadata without modifying source data.
- Basic performance statistics and provisional ranking utilities.
- A moving-average crossover smoke-test baseline.
- An explicitly defined Hanging Man candidate + bearish confirmation research implementation.
- Unit tests using synthetic fixtures.

The wider strategy inventory is a research backlog, not a claim that all methods are coded or validated.

## Quick start

Requires Python 3.11+.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Design principles

1. **No look-ahead:** a signal calculated from a completed candle is applied no earlier than the next candle's open.
2. **No invented results:** rankings are generated only from reproducible runs with recorded data and settings.
3. **Out-of-sample validation:** separate development and untouched evaluation periods.
4. **Comparable costs:** document spread, slippage, commissions and market-specific assumptions.
5. **Market-specific eligibility:** do not force every strategy onto every asset class.
6. **Reproducibility:** preserve data source, timestamps, timezone, adjustments, parameters and code version.

## Planned asset coverage

- Major FX pairs: EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, NZD/USD, USD/CAD.
- Equities: initially liquid US-listed examples such as AAPL, MSFT, NVDA, AMZN, GOOGL and TSLA; historical universe and delisted names must be handled to limit survivorship bias.
- Precious metals: XAU/USD and XAG/USD.
- Deriv synthetic indices: only where historical OHLC/tick data can be acquired and documented.

## Repository map

- `src/market_backtester/models.py`: candle and result data structures.
- `src/market_backtester/engine.py`: event-driven historical simulation.
- `src/market_backtester/strategies.py`: baseline and candlestick research strategies.
- `src/market_backtester/data.py`: normalized CSV ingestion.
- `src/market_backtester/deriv.py`: Deriv historical candle request/response normalization.
- `src/market_backtester/quality.py`: non-destructive dataset quality auditing.
- `src/market_backtester/registry.py`: dataset provenance and licence metadata registry.
- `src/market_backtester/pipeline.py`: local CSV ingestion, audit, fingerprint and registry workflow.
- `src/market_backtester/ranking.py`: provisional eligibility and sorting.
- `tests/`: deterministic unit tests.
- `docs/STRATEGY_CATALOG.md`: strategy inventory and implementation status.
- `docs/VALIDATION_PROTOCOL.md`: testing and ranking rules.
- `docs/DERIV_ADAPTER.md`: Deriv adapter contract and limitations.
- `docs/DATA_QUALITY.md`: dataset integrity checks and interpretation cautions.
- `docs/DATASET_REGISTRY.md`: manifest format, metadata validation and licence-status meanings.
- `docs/INGESTION_PIPELINE.md`: end-to-end local dataset ingestion workflow.

## Roadmap

1. Validate the engine and baseline strategies.
2. Add and validate provider-neutral historical-data adapters.
3. Formalize remaining strategies as deterministic entry/exit rules.
4. Add asset/timeframe eligibility and data-quality checks.
5. Run walk-forward and out-of-sample experiments.
6. Rank only strategies with adequate sample size and robust validation.

The existing [Market Multipliers Analyzer](https://github.com/teokush/market-multiplier-analyzer) and [TickLab](https://github.com/teokush/ticklab) remain separate specialist projects.
