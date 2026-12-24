"""Deriv historical candle request and response normalization.

This module deliberately does not open a WebSocket or access an account.
It builds public market-data requests and converts returned candle payloads
into the provider-neutral Candle model.
"""

from datetime import datetime, timezone
from typing import Any, Mapping

from .models import Candle


SUPPORTED_GRANULARITIES = {
    60, 120, 180, 300, 600, 900, 1800, 3600,
    7200, 14400, 28800, 86400,
}


def build_candles_request(
    symbol: str,
    granularity: int = 60,
    *,
    start: int | None = None,
    end: int | str = "latest",
    count: int | None = None,
) -> dict[str, Any]:
    """Build a validated Deriv ticks_history candle request.

    Supply either a count-based request or a bounded start/end request.
    The caller is responsible for WebSocket transport and pagination.
    """
    if not symbol or not symbol.replace("_", "").isalnum():
        raise ValueError("symbol must be a valid Deriv short symbol")
    if granularity not in SUPPORTED_GRANULARITIES:
        raise ValueError("unsupported candle granularity")
    if start is not None and (not isinstance(start, int) or start < 0):
        raise ValueError("start must be a non-negative epoch integer")
    if isinstance(end, int) and end < 0:
        raise ValueError("end must be 'latest' or a non-negative epoch")
    if not (end == "latest" or isinstance(end, int)):
        raise ValueError("end must be 'latest' or a non-negative epoch")
    if count is not None and (not isinstance(count, int) or count <= 0):
        raise ValueError("count must be a positive integer")
    if start is not None and count is not None:
        raise ValueError("use either start/end range or count, not both")
    if start is not None and isinstance(end, int) and end <= start:
        raise ValueError("end must be later than start")

    request: dict[str, Any] = {
        "ticks_history": symbol,
        "style": "candles",
        "granularity": granularity,
        "end": end,
    }
    if start is not None:
        request["start"] = start
    if count is not None:
        request["count"] = count
    return request


def candles_from_deriv_response(response: Mapping[str, Any]) -> list[Candle]:
    """Normalize a Deriv style='candles' response into chronological candles."""
    if "error" in response:
        error = response["error"]
        message = error.get("message", "unknown API error") if isinstance(error, Mapping) else str(error)
        raise ValueError(f"Deriv API error: {message}")
    if response.get("msg_type") != "candles":
        raise ValueError("Deriv response msg_type must be 'candles'")

    raw_candles = response.get("candles")
    if not isinstance(raw_candles, list) or not raw_candles:
        raise ValueError("Deriv response contains no candles")

    candles: list[Candle] = []
    for index, item in enumerate(raw_candles):
        if not isinstance(item, Mapping):
            raise ValueError(f"invalid Deriv candle at index {index}: expected object")
        try:
            epoch = item["epoch"]
            if isinstance(epoch, bool) or not isinstance(epoch, (int, float)):
                raise ValueError("epoch must be numeric")
            timestamp = datetime.fromtimestamp(epoch, tz=timezone.utc)
            candles.append(
                Candle(
                    timestamp=timestamp,
                    open=float(item["open"]),
                    high=float(item["high"]),
                    low=float(item["low"]),
                    close=float(item["close"]),
                    volume=None,
                )
            )
        except (KeyError, TypeError, ValueError, OverflowError, OSError) as exc:
            raise ValueError(f"invalid Deriv candle at index {index}: {exc}") from exc

    if any(candles[i].timestamp >= candles[i + 1].timestamp for i in range(len(candles) - 1)):
        raise ValueError("Deriv candles must be strictly chronological")
    return candles
