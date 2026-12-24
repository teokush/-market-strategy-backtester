"""Chronological walk-forward evaluation for historical research datasets.

This module evaluates strategy rules on historical candle data only. It does
not connect to live feeds, accounts, brokers, or execution systems.
"""

from dataclasses import dataclass
from typing import Sequence

from .engine import BacktestEngine
from .models import Candle, PerformanceSummary, Strategy


@dataclass(frozen=True, slots=True)
class WalkForwardFold:
    fold: int
    warmup_start: int
    test_start: int
    test_end: int
    summary: PerformanceSummary
    observations: int


@dataclass(frozen=True, slots=True)
class WalkForwardReport:
    strategy: str
    market: str
    timeframe: str
    folds: tuple[WalkForwardFold, ...]
    total_test_observations: int
    combined_summary: PerformanceSummary


def _slice_result(result, start: int, end: int):
    """Return a result-like object restricted to signal indices [start, end)."""
    from .models import BacktestResult

    returns = result.period_returns[start:end]
    equity = [1.0]
    for value in returns:
        equity.append(equity[-1] * (1.0 + value))
    return BacktestResult(
        strategy=result.strategy,
        market=result.market,
        timeframe=result.timeframe,
        timestamps=result.timestamps[start:end],
        equity_curve=tuple(equity),
        period_returns=tuple(returns),
        exposures=result.exposures[start:end],
        transaction_cost_bps=result.transaction_cost_bps,
    )


def walk_forward_evaluate(
    candles: Sequence[Candle],
    strategy: Strategy,
    *,
    market: str,
    timeframe: str,
    initial_train_bars: int,
    test_bars: int,
    step_bars: int | None = None,
    warmup_bars: int = 0,
    engine: BacktestEngine | None = None,
) -> WalkForwardReport:
    """Evaluate successive, non-overlapping chronological test windows.

    Strategy signals in each test window can inspect candles from the start of
    its warmup prefix through the current completed candle. Metrics include
    only returns whose signal candles belong to that fold. No future candles
    are supplied to a signal at its decision index by the strategy contract.

    This is a fixed-rule walk-forward evaluation; it does not optimize
    parameters on the test window.
    """
    if initial_train_bars < 3 or test_bars < 2 or warmup_bars < 0:
        raise ValueError("initial_train_bars >= 3, test_bars >= 2 and warmup_bars >= 0 required")
    step = test_bars if step_bars is None else step_bars
    if step < 1:
        raise ValueError("step_bars must be positive")
    if len(candles) < initial_train_bars + 2:
        raise ValueError("not enough candles for initial training prefix and test returns")
    if any(candles[i].timestamp >= candles[i + 1].timestamp for i in range(len(candles) - 1)):
        raise ValueError("candles must be strictly chronological")

    backtester = engine or BacktestEngine()
    folds = []
    all_returns = []
    all_timestamps = []
    all_exposures = []
    fold_number = 0
    test_start = initial_train_bars

    while test_start + 2 <= len(candles):
        test_end = min(test_start + test_bars, len(candles))
        # Need at least two bars from the test window to create one complete
        # next-open-to-next-open return interval.
        if test_end - test_start < 2:
            break
        prefix_start = max(0, test_start - warmup_bars)
        prefix = candles[prefix_start:test_end]
        result = backtester.run(
            prefix,
            strategy,
            market=market,
            timeframe=timeframe,
        )
        local_start = test_start - prefix_start
        # A return at local signal index i requires i+2 to exist.
        local_end = min(test_end - prefix_start - 2, len(result.period_returns))
        fold_result = _slice_result(result, local_start, local_end)
        if not fold_result.period_returns:
            break
        summary = backtester.summarize(fold_result)
        fold_number += 1
        folds.append(
            WalkForwardFold(
                fold=fold_number,
                warmup_start=prefix_start,
                test_start=test_start,
                test_end=test_start + len(fold_result.period_returns),
                summary=summary,
                observations=len(fold_result.period_returns),
            )
        )
        all_returns.extend(fold_result.period_returns)
        all_timestamps.extend(fold_result.timestamps)
        all_exposures.extend(fold_result.exposures)
        test_start += step

    if not all_returns:
        raise ValueError("walk-forward configuration produced no complete test observations")

    # Summarize concatenated out-of-sample returns with a compounded equity
    # curve. Fold boundaries are chronological; no training observations are
    # included in the combined result.
    from .models import BacktestResult

    equity = [1.0]
    for value in all_returns:
        equity.append(equity[-1] * (1.0 + value))
    combined = BacktestResult(
        strategy=strategy.name,
        market=market,
        timeframe=timeframe,
        timestamps=tuple(all_timestamps),
        equity_curve=tuple(equity),
        period_returns=tuple(all_returns),
        exposures=tuple(all_exposures),
        transaction_cost_bps=backtester.transaction_cost_bps,
    )
    combined_summary = backtester.summarize(combined)
    return WalkForwardReport(
        strategy=strategy.name,
        market=market,
        timeframe=timeframe,
        folds=tuple(folds),
        total_test_observations=len(all_returns),
        combined_summary=combined_summary,
    )
