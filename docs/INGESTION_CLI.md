# Dataset ingestion command

Install the project in editable mode, then register a normalized historical CSV:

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
  --expected-interval-seconds 60 \
  --registry datasets/manifest.json
```

The command prints a JSON summary containing the dataset identity, observed
coverage, row count, SHA-256, licence status, registry location and quality
report. The registry and quality report are written locally. The original CSV
is not modified, sorted, gap-filled or interpolated.

## Licence and evidence discipline

- Leave `--licence-status unknown` until the provider terms have been checked.
- `identified` means terms were located, not that reuse is permitted.
- Use `permission_confirmed` only after separately verifying the intended use.
- A successful import means the file passed parsing and was registered; it does
  not certify completeness, source authenticity, suitability or usage rights.
- Keep the original provider file and record the exact provider and retrieval
  context. Never label synthetic fixtures as observed market data.

Use `market-research` only after reviewing the quality report and confirming
that the selected dataset is appropriate for the intended historical study.
