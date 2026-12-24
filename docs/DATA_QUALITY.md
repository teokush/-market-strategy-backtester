# Dataset Quality Auditing

`market_backtester.quality.audit_candles` provides non-destructive checks on
normalized candle sequences.

## Checks

- Duplicate and out-of-order timestamps.
- Timezone-naive timestamps.
- Non-finite OHLC values.
- Negative or non-finite volume values.
- Irregular timestamp cadence when an expected interval is supplied.
- Possible missing intervals between observations.

## Example

```python
from market_backtester.data import load_candles_csv
from market_backtester.quality import audit_candles

candles = load_candles_csv("sample.csv")
report = audit_candles(candles, expected_interval_seconds=300)

print(report.is_clean)
print(report.issues)
print(report.estimated_missing_intervals)
```

## Interpretation cautions

A reported gap is an observation, not proof of missing data. Weekends, exchange
holidays, session breaks, market halts and provider-specific candle rules can
produce legitimate gaps. Configure cadence checks with the relevant instrument
calendar before treating them as data defects.

The audit never inserts, interpolates, reorders or deletes observations.
Keep original provider files and audit reports so that later research can be
reproduced. A clean report means only that these checks passed; it does not
certify the provider's accuracy or licensing.
