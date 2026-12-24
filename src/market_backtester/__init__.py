"""Research-only historical strategy testing toolkit."""

from .engine import BacktestEngine
from .models import Candle, BacktestResult, PerformanceSummary
from .strategies import MovingAverageCross
from .registry import DatasetMetadata, read_registry, write_registry, sha256_file

__all__ = [
    "BacktestEngine",
    "Candle",
    "BacktestResult",
    "PerformanceSummary",
    "MovingAverageCross",
    "DatasetMetadata",
    "read_registry",
    "write_registry",
    "sha256_file",
]
