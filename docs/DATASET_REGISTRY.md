# Dataset registry

The registry is a local JSON manifest that records a historical dataset's provider, asset class, symbol, timeframe, date coverage, timezone, retrieval time, source-file location, optional SHA-256 checksum, row count, and quality-report reference.

## Example

```python
from datetime import datetime, timezone
from market_backtester.registry import DatasetMetadata, write_registry, read_registry

dataset = DatasetMetadata(
    dataset_id="fx-eurusd-m1-2025",
    provider="Provider name",
    asset_class="forex",
    symbol="EUR/USD",
    timeframe="1m",
    start_utc=datetime(2025, 1, 1, tzinfo=timezone.utc),
    end_utc=datetime(2025, 2, 1, tzinfo=timezone.utc),
    timezone="UTC",
    licence="Exact provider licence wording or source reference",
    licence_status="unknown",
    source_file="datasets/fx/eurusd_m1.csv",
    row_count=1000,
)
write_registry("datasets/manifest.json", [dataset])
datasets = read_registry("datasets/manifest.json")
```

Use `sha256_file(path)` to calculate a checksum. It helps identify file changes; it does not prove authenticity or completeness.

## Licence status values

- `unknown`: terms have not been checked.
- `identified`: a licence or provider terms have been located, but permission for the intended use has not been confirmed.
- `permission_confirmed`: the maintainer has separately verified that the intended use is permitted.
- `restricted`: the terms prohibit or restrict the intended use.

These labels are record-keeping only, not legal determinations. A dataset is not cleared for use merely because it is registered. Preserve exact licence wording or a stable source reference in `licence`.

## Validation and limitations

- Dataset IDs must be unique within a manifest.
- Date boundaries and optional retrieval time must be timezone-aware; boundaries must be ordered.
- Date values are serialized in UTC.
- Asset class and licence status use controlled values.
- Optional row count must be a non-negative integer; optional SHA-256 must be a 64-digit hexadecimal digest.
- The registry does not fetch data, inspect the source file, verify row counts, or run the quality auditor automatically.
- Keep raw data immutable and store audit reports separately. Update the manifest when a dataset is corrected or replaced, and calculate a new hash.
