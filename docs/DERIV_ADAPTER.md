# Deriv Historical Candle Adapter

This adapter normalizes public Deriv historical candle responses into the
project's provider-neutral `Candle` model.

## Scope

- Builds a `ticks_history` request using `style="candles"`.
- Supports the candle granularities documented by Deriv: 60, 120, 180,
  300, 600, 900, 1800, 3600, 7200, 14400, 28800 and 86400 seconds.
- Converts candle epoch values to timezone-aware UTC timestamps.
- Validates OHLC values through the shared `Candle` model.
- Rejects empty, malformed, duplicate or out-of-order responses.

## Example

```python
from market_backtester.deriv import (
    build_candles_request,
    candles_from_deriv_response,
)

request = build_candles_request("R_100", 300, count=500)
# Send request through an explicitly managed public Deriv WebSocket transport.
# Pass the matching response to candles_from_deriv_response(response).
```

## Important limitations

This module does not open network connections, subscribe to live ticks, access
accounts, or execute trades. A separate transport layer must send the request
and handle the response. Deriv may return fewer candles than requested; callers
must inspect returned timestamps and request additional historical ranges when
needed. Do not silently fill missing candles.

Deriv's candle response does not provide centralized traded volume, so volume
is left as `None`. Preserve the raw response and record symbol, granularity,
retrieval time and requested range alongside imported datasets.

## Official documentation

- [Deriv Ticks History](https://developers.deriv.com/docs/data/ticks-history/)
- [Deriv Ticks History response schema](https://github.com/deriv-com/deriv-api-schemas/blob/master/schemas/ticks_history_response.schema.json)
