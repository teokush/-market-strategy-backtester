"""Core data structures. Prices and returns are kept provider-neutral."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Sequence


@dataclass(frozen=True, slots=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float | None = None

    def __post_init__(self) -> None:
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("high must be at least open, close and low")
        if self.low > min(self.open, self.close, self.high):
            raise ValueError("low must be at most open, close and high")
        if self.open <= 0 or self.high <= 0 or self.low <= 0 or self.close <= 0:
            raise ValueError("OHLC prices must be positive")


class Strategy(Protocol):
    name: str

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        """Return target exposure: -1 short, 0 flat, +1 long."""


@dataclass(frozen=True, slots=True)
class BacktestResult:
    strategy: str
    market: str
    timeframe: str
    timestamps: tuple[datetime, ...]
    equity_curve: tuple[float, ...]
    period_returns: tuple[float, ...]
    exposures: tuple[int, ...]
    transaction_cost_bps: float


@dataclass(frozen=True, slots=True)
class PerformanceSummary:
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    max_drawdown: float
    win_period_rate: float
    periods: int
