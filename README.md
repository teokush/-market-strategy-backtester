# Market Strategy Backtester

A research-only, historical testing platform for comparing deterministic strategy rules across forex, equities, precious metals and supported synthetic-index datasets.

**No brokerage connection, live orders, account credentials or trade execution.** Results are historical simulations and are not predictions or recommendations.

## Current status

- Normalized OHLCV candle model and deterministic next-bar-open simulation engine.
- Timezone-aware CSV loader, Deriv historical candle request/response normalizer, non-destructive data-quality auditor, dataset registry and local ingestion pipeline.
- `market-ingest` CLI for auditing, fingerprinting and registering normalized CSV datasets with provenance metadata.
- Basic performance statistics and provisional ranking utilities.
- Research strategies/indicators: moving-average crossover, Hanging Man confirmation, Ichimoku cloud cross, Wilder ADX, Bollinger Bands, Ichimoku+ADX filter, and a simplified rolling-range structure-break proxy.
- Deterministic unit tests with synthetic fixtures.

The full 23-item strategy inventory, project map, research references, asset compatibility, implementation status and remaining work are documented in [PROJECT_MASTER_INDEX.md](docs/PROJECT_MASTER_INDEX.md) and [STRATEGY_CATALOG.md](docs/STRATEGY_CATALOG.md). The inventory is not a claim that every method has been coded or validated. Implemented rules are not evidence of predictive value or profitability.

## Quick start

Requires Python 3.11+.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Register a local normalized dataset:

```bash
market-ingest datasets/fx/eurusd_m1.csv \
  --dataset-id fx-eurusd-m1-2025 \
  --provider "Provider name" \
  --asset-class forex \
  --symbol EUR/USD \
  --timeframe 1m \
  --source-timezone UTC \
  --licence "Exact provider terms or stable source URL" \
  --licence-status unknown \
  --expected-interval-seconds 60
```

See [the ingestion CLI guide](docs/INGESTION_CLI.md). The command preserves the source CSV, writes a local registry manifest and quality report, and prints a JSON summary including the SHA-256 fingerprint. Registration does not verify data authenticity or grant usage rights.

The `market-research` command runs a common-window strategy suite on a normalized historical CSV and exports a provenance-tagged JSON report. See [the research CLI guide](docs/RESEARCH_CLI.md). The static [Market Research Desk](site/index.html) imports these JSON reports locally in the browser and displays the ranking, fold-level evidence and data-quality audit. To publish it, set **Settings → Pages → Build and deployment → Source: GitHub Actions** once, then run **Deploy research dashboard** from the Actions tab. The deployment workflow is manually triggered.

## Design principles

1. Signals use completed bars and are applied no earlier than the next candle open.
2. Rankings require reproducible runs and recorded datasets/settings.
3. Keep development, validation and untouched out-of-sample periods separate.
4. Document spread, slippage, commissions and market-specific assumptions.
5. Enforce market-specific data eligibility.
6. Preserve source, timestamps, timezone, adjustments, parameters and code version.

## Planned asset coverage

- Major FX pairs: EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, NZD/USD, USD/CAD.
- Equities: liquid US-listed examples, with adjusted prices, exchange calendars and survivorship-aware history.
- Precious metals: XAU/USD and XAG/USD.
- Deriv synthetic indices: only where historical OHLC/tick data can be acquired and documented.

## Repository map

- `src/market_backtester/models.py`: candle and result data structures.
- `src/market_backtester/engine.py`: event-driven historical simulation.
- `src/market_backtester/strategies.py`: research strategies and indicator calculations.
- `src/market_backtester/data.py`: normalized CSV ingestion.
- `src/market_backtester/deriv.py`: Deriv historical candle normalization.
- `src/market_backtester/quality.py`: non-destructive data-quality auditing.
- `src/market_backtester/registry.py`: dataset provenance and licence metadata.
- `src/market_backtester/pipeline.py`: local CSV ingestion and registration.
- `src/market_backtester/ingest_cli.py`: command-line dataset registration.
- `src/market_backtester/integrations.py`: read-only imports of MarketLab and TickLab exports, kept as separate evidence types.
- `src/market_backtester/ranking.py`: provisional eligibility and sorting.
- `tests/`: deterministic unit tests.
- `docs/STRATEGY_CATALOG.md`: strategy inventory and implementation status.
- `docs/VALIDATION_PROTOCOL.md`: testing and ranking rules.

The [Market Multipliers Analyzer](https://github.com/teokush/market-multiplier-analyzer) and [TickLab](https://github.com/teokush/ticklab) remain separate specialist projects. Their CSV exports can be imported using the adapters documented in [SPECIALIST_INTEGRATIONS.md](docs/SPECIALIST_INTEGRATIONS.md); their metrics are not pooled into the central OHLC rankings.

## Release status

See [the release status register](docs/RELEASE_STATUS.md) for verified software state, empirical-data blockers and the evidence required before publishing strategy comparisons.
