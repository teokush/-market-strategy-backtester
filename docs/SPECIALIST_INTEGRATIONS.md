# Specialist repository integrations

The central backtester can read exports from the two existing specialist
repositories without merging their research models.

## Market Multipliers Analyzer

The Analyzer's `marketlab-backtest.csv` export has columns:
`market,strategy,time_utc,direction,entry,net_usd`.

Use `import_marketlab_csv(path)` to load those records as external historical
trade observations. The adapter validates timestamps, directions and finite
numeric values. These records are not converted into candles and are not
automatically pooled with central-engine backtests: the Analyzer uses its own
contract assumptions, commission handling and stop/target model.

## TickLab

TickLab's virtual journal export has columns:
`time,market,prediction,side,barrier,stake,settle_digit,result,balance`.

Use `import_ticklab_csv(path)` to load these as digit-contract research
observations. They are deliberately kept separate from OHLC price strategies.
The adapter does not infer net P&L from balance snapshots and does not treat
digit outcomes as price returns.

## Reproducibility and boundaries

- Preserve original CSV exports; import is read-only.
- Normalize timezone-aware timestamps to UTC.
- Reject malformed, non-finite and out-of-range fields.
- Keep source labels so provenance is retained.
- Do not combine Analyzer and TickLab records into one performance ranking.
- Do not interpret either project's live display as a historical dataset.
- No account connection, live stream, order placement or execution is added.

## Recommended research workflow

1. Export historical backtest records from Market Multipliers Analyzer.
2. Export the virtual journal from TickLab only when it contains observations
   collected for an explicitly documented simulation study.
3. Import each export separately and record its source, export date, code
   version, market, settings and sample count in the study notes.
4. Compare only within compatible measurement definitions. Use the central
   OHLC engine for cross-asset price-strategy evaluation.
