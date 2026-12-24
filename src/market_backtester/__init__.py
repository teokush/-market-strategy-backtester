"""Research-only historical strategy testing toolkit."""

from .engine import BacktestEngine
from .models import Candle, BacktestResult, PerformanceSummary
from .strategies import MovingAverageCross

__all__ = [
    "BacktestEngine",
    "Candle",
    "BacktestResult",
    "PerformanceSummary",
    "MovingAverageCross",
]
