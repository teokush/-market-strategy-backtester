"""Read-only import adapters for the two specialist research repositories.

MarketLab CSV trade records and TickLab virtual journal records are kept as
separate evidence types. TickLab digit outcomes are not OHLC candles and must
never be mixed into price-strategy performance rankings.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, TextIO


@dataclass(frozen=True, slots=True)
class ExternalTradeRecord:
    source: str
    market: str
    strategy: str
    timestamp_utc: datetime
    direction: str | None = None
    entry: float | None = None
    net_pnl: float | None = None
    outcome: str | None = None
    stake: float | None = None
    balance: float | None = None
    settle_digit: int | None = None


def _rows(source: str | Path | TextIO) -> list[dict[str, str]]:
    if hasattr(source, "read"):
        return list(csv.DictReader(source))  # type: ignore[arg-type]
    with Path(source).open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _timestamp(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid timestamp: {value!r}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def _number(row: dict[str, str], key: str, *, required: bool = False) -> float | None:
    value = row.get(key, "").strip()
    if not value:
        if required:
            raise ValueError(f"missing required numeric field: {key}")
        return None
    try:
        result = float(value)
    except ValueError as exc:
        raise ValueError(f"invalid numeric field {key}: {value!r}") from exc
    if result != result or result in (float("inf"), float("-inf")):
        raise ValueError(f"non-finite numeric field: {key}")
    return result


def import_marketlab_csv(source: str | Path | TextIO) -> list[ExternalTradeRecord]:
    """Import Market Multipliers Analyzer's marketlab-backtest.csv export."""
    records = []
    for row in _rows(source):
        required = {"market", "strategy", "time_utc", "direction", "entry", "net_usd"}
        if not required.issubset(row):
            raise ValueError("MarketLab CSV is missing required columns")
        direction = row["direction"].strip().lower()
        if direction not in {"rise", "fall"}:
            raise ValueError(f"invalid MarketLab direction: {direction!r}")
        market, strategy = row["market"].strip(), row["strategy"].strip()
        if not market or not strategy:
            raise ValueError("market and strategy must not be empty")
        records.append(ExternalTradeRecord(
            source="market_multiplier_analyzer",
            market=market,
            strategy=strategy,
            timestamp_utc=_timestamp(row["time_utc"]),
            direction=direction,
            entry=_number(row, "entry", required=True),
            net_pnl=_number(row, "net_usd", required=True),
        ))
    return records


def import_ticklab_csv(source: str | Path | TextIO) -> list[ExternalTradeRecord]:
    """Import TickLab's virtual journal without treating it as price trading."""
    records = []
    for row in _rows(source):
        required = {"time", "market", "prediction", "side", "barrier", "stake",
                    "settle_digit", "result", "balance"}
        if not required.issubset(row):
            raise ValueError("TickLab CSV is missing required columns")
        market, outcome = row["market"].strip(), row["result"].strip().lower()
        if not market or not outcome:
            raise ValueError("market and result must not be empty")
        digit_value = _number(row, "settle_digit", required=True)
        if digit_value is None or not digit_value.is_integer() or not 0 <= digit_value <= 9:
            raise ValueError("settle_digit must be an integer from 0 to 9")
        stake = _number(row, "stake", required=True)
        balance = _number(row, "balance", required=True)
        if stake is None or stake <= 0 or balance is None:
            raise ValueError("stake must be positive and balance must be present")
        records.append(ExternalTradeRecord(
            source="ticklab",
            market=market,
            strategy=f"digit_{row['side'].strip().lower()}_prediction_{row['prediction'].strip()}",
            timestamp_utc=_timestamp(row["time"]),
            outcome=outcome,
            stake=stake,
            balance=balance,
            settle_digit=int(digit_value),
        ))
    return records


def external_record_counts(records: Iterable[ExternalTradeRecord]) -> dict[str, int]:
    """Count imported observations by source; no cross-source scoring is implied."""
    counts: dict[str, int] = {}
    for record in records:
        counts[record.source] = counts.get(record.source, 0) + 1
    return dict(sorted(counts.items()))
