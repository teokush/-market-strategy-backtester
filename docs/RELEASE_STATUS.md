# Release Status — Market Strategy Backtester

Updated: 2026-12-24

## Verified repository state

- Default branch: main.
- Latest inspected commit: 7b05dbd57ae29f05e43deef5da8e846d8dd52b60.
- GitHub Actions Tests run #103 completed successfully on that exact commit.
- CI installed the package and ran **70 unit tests; all 70 passed**.
- The passing suite covers candle loading, Deriv request/response normalization, backtest engine timing/costs, ingestion and provenance, data-quality audits, specialist CSV adapters, ranking eligibility, all currently implemented strategy components, and walk-forward validation.
- The static dashboard is deployed through GitHub Pages. It imports a generated research JSON report locally in the browser; it does not run the Python engine itself. The built-in sample view now displays a persistent demonstration-only warning, labels the eligibility metric as sample-only, and prevents sample rows from appearing as eligible research results. The Pages workflow now deploys automatically on pushes to `main` and still supports manual dispatch.
- A post-ranking live market-observation dashboard has been recorded as [Issue #1](https://github.com/teokush/-market-strategy-backtester/issues/1). It is sequenced after historical validation and ranking.

## What the passing CI run proves

It proves the tested software paths behave as expected on deterministic test fixtures. In particular, every currently implemented strategy passes the engine integration test. It does **not** establish predictive value, profitability, robustness, or empirical ranking on real markets. The sample ranking printed during CI is based on generated test candles and must not be treated as market evidence.

## Current strategy implementation coverage

The catalogue contains 23 research methods/topics. The currently implemented OHLC components are:
- Moving-average crossover.
- Hanging Man with an explicit next-candle confirmation rule.
- Ichimoku cloud cross.
- Wilder ADX calculation and Ichimoku+ADX filter.
- Bollinger Bands breakout.
- Simplified rolling-range structure-break proxy.

The remaining catalogue entries are not complete strategy implementations. Some require objective rules, market-specific metadata, separate tick/option data, or source material before they can be coded reproducibly. The structure-break component is not a full ICT/SMC BOS/CHoCH implementation.

## Empirical-data blockers

The repository does not contain a populated, verified historical market-data collection. The dataset registry and `market-ingest` command record metadata and audit local CSVs; they do not supply market history or independently verify provider claims and licences. The Deriv module normalizes historical candle request/response structures but does not fetch data over a network.

Therefore:
- No real-market backtests have yet been established by this repository state.
- No evidence-based strategy ranking can honestly be published yet.
- No working live market feed has been connected or verified.
- The browser dashboard currently displays imported historical report JSON; it is not a live feed terminal.

## Release policy

Do not fill these gaps with fabricated candles, synthetic results presented as market evidence, guessed proprietary formulas, or unsupported performance rankings. Synthetic fixtures are for software tests only and must be labelled as such. Any future live observation layer must show feed timestamps, stale/missing data and source identity, and must remain separate from historical reports.

## Next reproducible work

1. Obtain historical datasets with documented provider, instrument, timeframe, date coverage and licence/permission.
2. Store each source unchanged and register its provenance and SHA-256 fingerprint.
3. Run the quality audit and review gaps against the instrument's actual calendar.
4. Run only data-compatible implemented strategies on common chronological out-of-sample folds.
5. Record exact code commit, strategy parameters, dataset hash, costs and validation split for every experiment.
6. Publish per-market reports only after the evidence thresholds and robustness checks pass.
7. Then implement and verify the separate live market-observation dashboard described in Issue #1.
