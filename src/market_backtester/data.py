"""Provider-neutral historical candle ingestion from normalized CSV files.

Expected columns: timestamp, open, high, low, close; optional volume.
Timestamps must be ISO-8601 and timezone-aware. Provider-specific adapters
should normalize their output to this schema before backtesting.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable

from .models import Candle


REQUIRED_COLUMNS = {"timestamp", "open", "high", "low", "close"}


def candles_from_rows(rows: Iterable[dict[str, str]]) -> list[Candle]:
    candles: list[Candle] = []
    for line_number, row in enumerate(rows, start=2):
        try:
            timestamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                raise ValueError("timestamp must include a timezone")
            volume_text = row.get("volume", "")
            volume = float(volume_text) if volume_text not in ("", None) else None
            candles.append(
                Candle(
                    timestamp=timestamp,
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=volume,
                )
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"invalid candle data at CSV row {line_number}: {exc}") from exc

    if not candles:
        raise ValueError("CSV contains no candle rows")
    if any(candles[i].timestamp >= candles[i + 1].timestamp for i in range(len(candles) - 1)):
        raise ValueError("candle timestamps must be strictly chronological")
    return candles


def load_candles_csv(path: str | Path) -> list[Candle]:
    """Load normalized candles from a CSV file."""
    with Path(path).open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        columns = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - columns
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
        return candles_from_rows(reader)
