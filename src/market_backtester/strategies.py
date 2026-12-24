"""Transparent baseline strategies; parameters are research defaults only."""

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
