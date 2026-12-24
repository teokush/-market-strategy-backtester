"""Non-destructive integrity checks for timestamped candle datasets."""

from dataclasses import dataclass
from datetime import datetime, timezone
import math
from typing import Sequence

from .models import Candle


@dataclass(frozen=True, slots=True)
class DataGap:
    previous_timestamp: datetime
    next_timestamp: datetime
    elapsed_seconds: float
    estimated_missing_intervals: int


@dataclass(frozen=True, slots=True)
class DataQualityReport:
    candle_count: int
    duplicate_timestamps: int
    non_increasing_timestamps: int
    timezone_naive_timestamps: int
    non_finite_price_rows: int
    invalid_volume_rows: int
    irregular_intervals: int
    estimated_missing_intervals: int
    gaps: tuple[DataGap, ...]
    issues: tuple[str, ...]

    @property
    def is_clean(self) -> bool:
        return not self.issues


def audit_candles(
    candles: Sequence[Candle],
    expected_interval_seconds: int | None = None,
) -> DataQualityReport:
    """Report common dataset issues without changing or filling the data.

    If an expected interval is supplied, elapsed time between adjacent
    timestamps is checked against it. Session closures and provider-specific
    calendars can create legitimate gaps; callers must interpret those
    against the instrument's calendar.
    """
    if expected_interval_seconds is not None and expected_interval_seconds <= 0:
        raise ValueError("expected_interval_seconds must be positive")

    issues: list[str] = []
    duplicate_count = 0
    non_increasing_count = 0
    naive_count = 0
    non_finite_rows = 0
    invalid_volume_rows = 0
    irregular_count = 0
    missing_estimate = 0
    gaps: list[DataGap] = []

    normalized_times: list[datetime | None] = []
    for candle in candles:
        timestamp = candle.timestamp
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            naive_count += 1
            normalized_times.append(None)
        else:
            normalized_times.append(timestamp.astimezone(timezone.utc))

        prices = (candle.open, candle.high, candle.low, candle.close)
        if not all(math.isfinite(value) for value in prices):
            non_finite_rows += 1
        if candle.volume is not None and (
            not math.isfinite(candle.volume) or candle.volume < 0
        ):
            invalid_volume_rows += 1

    for index in range(1, len(candles)):
        previous = normalized_times[index - 1]
        current = normalized_times[index]
        if previous is None or current is None:
            continue
        elapsed = (current - previous).total_seconds()
        if elapsed == 0:
            duplicate_count += 1
            non_increasing_count += 1
            continue
        if elapsed < 0:
            non_increasing_count += 1
            continue
        if expected_interval_seconds is not None:
            ratio = elapsed / expected_interval_seconds
            nearest = round(ratio)
            tolerance = max(1.0, expected_interval_seconds * 0.01)
            if abs(elapsed - nearest * expected_interval_seconds) > tolerance:
                irregular_count += 1
            if elapsed > expected_interval_seconds + tolerance:
                estimated = max(0, nearest - 1)
                missing_estimate += estimated
                gaps.append(
                    DataGap(
                        previous_timestamp=previous,
                        next_timestamp=current,
                        elapsed_seconds=elapsed,
                        estimated_missing_intervals=estimated,
                    )
                )

    if duplicate_count:
        issues.append(f"{duplicate_count} duplicate timestamp interval(s)")
    if non_increasing_count > duplicate_count:
        issues.append(f"{non_increasing_count - duplicate_count} out-of-order interval(s)")
    if naive_count:
        issues.append(f"{naive_count} timezone-naive timestamp(s)")
    if non_finite_rows:
        issues.append(f"{non_finite_rows} row(s) with non-finite OHLC values")
    if invalid_volume_rows:
        issues.append(f"{invalid_volume_rows} row(s) with invalid volume")
    if irregular_count:
        issues.append(f"{irregular_count} interval(s) differ from expected cadence")
    if gaps:
        issues.append(f"{len(gaps)} possible data gap(s); inspect the instrument calendar")

    return DataQualityReport(
        candle_count=len(candles),
        duplicate_timestamps=duplicate_count,
        non_increasing_timestamps=non_increasing_count,
        timezone_naive_timestamps=naive_count,
        non_finite_price_rows=non_finite_rows,
        invalid_volume_rows=invalid_volume_rows,
        irregular_intervals=irregular_count,
        estimated_missing_intervals=missing_estimate,
        gaps=tuple(gaps),
        issues=tuple(issues),
    )
