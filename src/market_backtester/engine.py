"""Event-driven engine: close signal, next-open entry, next-open mark-to-market."""

from math import sqrt
from statistics import mean, pstdev
from typing import Sequence

from .models import BacktestResult, Candle, PerformanceSummary, Strategy


class BacktestEngine:
    def __init__(self, *, transaction_cost_bps: float = 0.0, periods_per_year: int = 252):
        if transaction_cost_bps < 0:
            raise ValueError("transaction_cost_bps cannot be negative")
        if periods_per_year <= 0:
            raise ValueError("periods_per_year must be positive")
        self.transaction_cost_bps = transaction_cost_bps
        self.periods_per_year = periods_per_year

    def run(
        self,
        candles: Sequence[Candle],
        strategy: Strategy,
        *,
        market: str,
        timeframe: str,
        initial_equity: float = 1.0,
    ) -> BacktestResult:
        if initial_equity <= 0:
            raise ValueError("initial_equity must be positive")
        if len(candles) < 3:
            raise ValueError("at least three candles are required")
        if any(candles[i].timestamp >= candles[i + 1].timestamp for i in range(len(candles) - 1)):
            raise ValueError("candles must be strictly chronological")

        equity = initial_equity
        curve = [equity]
        returns: list[float] = []
        exposures: list[int] = []
        timestamps = []
        current_exposure = 0

        # Signal uses completed candle i. Enter at open(i+1), then mark the
        # holding-period return at open(i+2), including the intervening gap.
        # The final candle cannot complete another open-to-open interval.
        for i in range(len(candles) - 2):
            desired = int(strategy.signal(candles, i))
            if desired not in (-1, 0, 1):
                raise ValueError("strategy signal must be -1, 0 or 1")

            entry_bar = candles[i + 1]
            exit_bar = candles[i + 2]
            turnover = abs(desired - current_exposure)
            cost = turnover * self.transaction_cost_bps / 10_000
            gross_return = desired * (exit_bar.open / entry_bar.open - 1.0)
            net_return = gross_return - cost

            equity *= 1.0 + net_return
            returns.append(net_return)
            curve.append(equity)
            exposures.append(desired)
            timestamps.append(exit_bar.timestamp)
            current_exposure = desired

        return BacktestResult(
            strategy=strategy.name,
            market=market,
            timeframe=timeframe,
            timestamps=tuple(timestamps),
            equity_curve=tuple(curve),
            period_returns=tuple(returns),
            exposures=tuple(exposures),
            transaction_cost_bps=self.transaction_cost_bps,
        )

    def summarize(self, result: BacktestResult) -> PerformanceSummary:
        values = result.period_returns
        if not values:
            raise ValueError("result contains no returns")

        total_return = result.equity_curve[-1] / result.equity_curve[0] - 1.0
        years = len(values) / self.periods_per_year
        annualized_return = (
            (1.0 + total_return) ** (1.0 / years) - 1.0
            if years > 0 and result.equity_curve[-1] > 0
            else -1.0
        )
        volatility = pstdev(values) * sqrt(self.periods_per_year) if len(values) > 1 else 0.0
        deviation = pstdev(values)
        sharpe = (mean(values) / deviation * sqrt(self.periods_per_year)) if len(values) > 1 and deviation else 0.0

        peak = result.equity_curve[0]
        max_drawdown = 0.0
        for value in result.equity_curve[1:]:
            peak = max(peak, value)
            max_drawdown = min(max_drawdown, value / peak - 1.0)

        return PerformanceSummary(
            total_return=total_return,
            annualized_return=annualized_return,
            annualized_volatility=volatility,
            sharpe_ratio=sharpe,
            max_drawdown=max_drawdown,
            win_period_rate=sum(v > 0 for v in values) / len(values),
            periods=len(values),
        )
