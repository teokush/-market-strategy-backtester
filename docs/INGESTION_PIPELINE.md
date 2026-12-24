# Ingestion and registration pipeline

`market_backtester.pipeline.ingest_and_register_csv` joins the local CSV
loader, non-destructive quality audit, SHA-256 fingerprint and JSON registry.

## Example

```python
from market_backtester.pipeline import ingest_and_register_csv

result = ingest_and_register_csv(
    "datasets/fx/eurusd_m1.csv",
    dataset_id="fx-eurusd-m1-sample",
    provider="Provider name",
    asset_class="forex",
    symbol="EUR/USD",
    timeframe="1m",
    source_timezone="UTC",
    licence="Exact provider terms or source reference",
    licence_status="unknown",
    registry_path="datasets/manifest.json",
    expected_interval_seconds=60,
)

print(result.metadata.sha256)
print(result.quality_report.issues)
```

The function creates or updates two project artefacts: the registry manifest
and a JSON quality report (by default under `datasets/quality_reports/`).
The original CSV is read only. It is never reordered, filled, interpolated or
rewritten.

## Important behaviour

- Requires at least two rows so that date coverage has a non-empty range.
- Uses the first and last candle timestamps as inclusive observed coverage
  endpoints, normalized to UTC.
- Calculates a SHA-256 digest of the source file.
- Rejects a dataset ID already present in the manifest; it never silently
  replaces an existing record.
- Preserves quality warnings in the report and still registers the dataset.
  Registration is not a declaration that the dataset is suitable for analysis.
- Licence status defaults to `unknown`; metadata does not grant usage rights.
- Reads only a local CSV. It does not download data, call a market-data API,
  connect to an account, stream live prices or execute orders.

If a dataset needs correction, preserve the original file, create a separately
identified corrected file, and register it under a new dataset ID. This keeps
the research trail reproducible.
