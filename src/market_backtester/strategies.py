"""Transparent baseline and candlestick research strategies."""

from typing import Sequence

from .models import Candle


class MovingAverageCross:
    name = "moving_average_crossover"

    def __init__(self, fast: int = 10, slow: int = 30):
        if fast < 1 or slow <= fast:
            raise ValueError("require 1 <= fast < slow")
        self.fast = fast
        self.slow = slow

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        if index + 1 < self.slow:
            return 0
        closes = [c.close for c in candles[: index + 1]]
        fast_avg = sum(closes[-self.fast :]) / self.fast
        slow_avg = sum(closes[-self.slow :]) / self.slow
        if fast_avg > slow_avg:
            return 1
        if fast_avg < slow_avg:
            return -1
        return 0


class HangingManConfirmation:
    """Bearish hanging-man candidate followed by a close below its low.

    Candidate candle rules (all evaluated on the completed prior candle):
    - real body is non-zero;
    - lower shadow is at least 2x the real body;
    - upper shadow is at most 0.3x the real body;
    - the real body's lower edge is in the upper 40% of the full range.

    A short research signal is returned only when the current completed candle
    closes below the candidate candle's low. The engine applies that signal at
    the following candle's open; no future candle is inspected.
    """

    name = "hanging_man_confirmation"

    def __init__(
        self,
        *,
        lower_shadow_body_ratio: float = 2.0,
        upper_shadow_body_ratio: float = 0.3,
        body_top_fraction: float = 0.6,
    ):
        if lower_shadow_body_ratio <= 0:
            raise ValueError("lower_shadow_body_ratio must be positive")
        if upper_shadow_body_ratio < 0:
            raise ValueError("upper_shadow_body_ratio cannot be negative")
        if not 0 < body_top_fraction < 1:
            raise ValueError("body_top_fraction must be between 0 and 1")
        self.lower_shadow_body_ratio = lower_shadow_body_ratio
        self.upper_shadow_body_ratio = upper_shadow_body_ratio
        self.body_top_fraction = body_top_fraction

    def _is_candidate(self, candle: Candle) -> bool:
        body = abs(candle.close - candle.open)
        full_range = candle.high - candle.low
        if body == 0 or full_range <= 0:
            return False

        lower_shadow = min(candle.open, candle.close) - candle.low
        upper_shadow = candle.high - max(candle.open, candle.close)
        body_lower_edge = min(candle.open, candle.close)

        return (
            lower_shadow >= self.lower_shadow_body_ratio * body
            and upper_shadow <= self.upper_shadow_body_ratio * body
            and body_lower_edge >= candle.low + self.body_top_fraction * full_range
        )

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        if index < 1 or index >= len(candles):
            return 0
        candidate = candles[index - 1]
        confirmation = candles[index]
        if self._is_candidate(candidate) and confirmation.close < candidate.low:
            return -1
        return 0
