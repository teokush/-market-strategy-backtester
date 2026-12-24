# Historical Data Contract

The first ingestion path accepts normalized CSV files. This keeps the backtester independent of any one data vendor while provider adapters are evaluated.

## Required columns

`timestamp,open,high,low,close`

Optional column: `volume`.

Example:

```csv
timestamp,open,high,low,close,volume
2025-01-01T00:00:00Z,1.0350,1.0360,1.0340,1.0355,120
2025-01-01T01:00:00Z,1.0355,1.0370,1.0350,1.0365,135
```

## Rules

- Timestamps must be ISO-8601 and include a timezone (UTC recommended).
- Rows must be strictly chronological; duplicates are rejected.
- OHLC values must be positive and internally consistent.
- Missing volume is represented as blank. Do not substitute tick count for centralized traded volume without documenting its meaning.
- Keep the original provider file and record its source, retrieval date, symbol, timeframe, timezone, adjustment policy and license.
- Equities require an explicit split/dividend adjustment policy and a survivorship-aware universe for credible historical comparisons.
- FX, metals and synthetic indices require provider-specific session, spread and candle-construction documentation.

No provider has been selected yet. This CSV contract is an ingestion format, not a claim that a data source is available or licensed.
