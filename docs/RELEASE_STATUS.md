# Release Status — Market Strategy Backtester

Updated: 2026-12-24

## Verified repository state

- Default branch: main.
- Latest inspected commit: 20fe40d3d1d74f0594a05c8d0854e5438f4f8eb9.
- GitHub Actions unit-test run #96 completed successfully on this commit.
- The dashboard deployment workflow is present and manually triggerable. First enable **Settings → Pages → Build and deployment → Source: GitHub Actions**, then run **Deploy research dashboard** from Actions. The connected GitHub integration cannot change this repository setting.
- Added a common-window walk-forward strategy suite, provisional OOS ranking, a CSV research CLI, per-fold report details, and an embedded dataset-quality audit.
- Added a static browser report viewer at `site/index.html`; it reads report JSON locally and displays metadata, quality warnings, strategy comparisons and fold Sharpe values.
- Added a GitHub Pages deployment workflow. The repository owner must enable Pages once under Settings → Pages → Build and deployment → Source: GitHub Actions; the connected GitHub integration cannot enable the repository setting itself.
- The repository contains the deterministic OHLC research engine, candle/data models, CSV ingestion and quality checks, dataset registry, Deriv candle request/response normalisation, provisional ranking utilities, chronological walk-forward validation, specialist read-only adapters, strategy inventory, documentation and unit tests.

## What a passing CI run proves

It proves that the automated tests in that workflow passed for the tested code and fixtures. It does not prove that strategies are profitable, that market data are representative, or that any strategy is robust out of sample.

## Remaining blockers to an empirical release

The inspected repository tree does not contain a populated historical market-data collection. The dataset registry is a manifest mechanism, not a data provider. The Deriv module normalises request/response structures but does not fetch network data itself.

The following remain unverified:
- Real, licensed historical datasets for the requested forex, equity, gold, silver and synthetic-index instruments.
- Complete implementation of all 23 catalogue entries; some are research specifications or explicit proxies.
- Actual imported Analyzer and TickLab exports.
- Multi-instrument/timeframe experiments with realistic instrument-specific costs.
- Untouched out-of-sample results, sensitivity tests, regime analysis and uncertainty estimates.
- Evidence-based rankings.

## Release policy

Do not fill these gaps with fabricated candles, synthetic results presented as market evidence, guessed proprietary formulas, or unsupported performance rankings. Keep rankings marked unavailable until the data and validation requirements are met. Synthetic fixtures may be used for software tests only and must be labelled as such.

## Next reproducible work

1. Add each licensed dataset to a documented local data directory and register its provenance.
2. Run the quality audit and retain its report.
3. Run each eligible strategy only on compatible instruments and timeframes.
4. Preserve the exact code commit, strategy parameters, dataset hash, costs and validation split for every experiment.
5. Publish per-market reports before considering any comparative ranking.
