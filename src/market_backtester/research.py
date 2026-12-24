"""Strategy-suite evaluation and comparable out-of-sample rankings."""

from dataclasses import dataclass
from typing import Sequence

from .engine import BacktestEngine
from .models import Candle, PerformanceSummary, Strategy
from .validation import WalkForwardReport, walk_forward_evaluate


@dataclass(frozen=True, slots=True)
class StrategySuiteResult:
    market: str
    timeframe: str
    reports: tuple[WalkForwardReport, ...]


@dataclass(frozen=True, slots=True)
class RankedResearchResult:
    strategy: str
    market: str
    timeframe: str
    summary: PerformanceSummary
    folds: int
    eligible: bool
    reason: str
    score: float | None


def evaluate_strategy_suite(
    candles: Sequence[Candle],
    strategies: Sequence[Strategy],
    *,
    market: str,
    timeframe: str,
    initial_train_bars: int,
    test_bars: int,
    step_bars: int | None = None,
    warmup_bars: int = 0,
    engine: BacktestEngine | None = None,
) -> StrategySuiteResult:
    """Run identical chronological walk-forward windows for each strategy.

    All candidates receive the same candles, test windows and engine cost
    assumptions. Strategy parameters are fixed before the test windows; this
    function does not optimise parameters or select winners in-sample.
    """
    if not strategies:
        raise ValueError("at least one strategy is required")
    names = [strategy.name for strategy in strategies]
    if len(set(names)) != len(names):
        raise ValueError("strategy names must be unique within a suite")

    reports = tuple(
        walk_forward_evaluate(
            candles,
            strategy,
            market=market,
            timeframe=timeframe,
            initial_train_bars=initial_train_bars,
            test_bars=test_bars,
            step_bars=step_bars,
            warmup_bars=warmup_bars,
            engine=engine,
        )
        for strategy in strategies
    )
    return StrategySuiteResult(market, timeframe, reports)


def rank_walk_forward_reports(
    reports: Sequence[WalkForwardReport],
    *,
    minimum_observations: int = 100,
    minimum_folds: int = 3,
) -> list[RankedResearchResult]:
    """Rank comparable OOS reports by Sharpe, then shallower drawdown.

    Reports from different markets or timeframes are rejected rather than
    mixed. Eligibility means enough OOS evidence for a provisional comparison;
    it does not mean profitable, robust, or suitable for real-world use.
    """
    if minimum_observations < 2 or minimum_folds < 1:
        raise ValueError("minimum_observations >= 2 and minimum_folds >= 1 required")
    if not reports:
        return []
    contexts = {(item.market, item.timeframe) for item in reports}
    if len(contexts) != 1:
        raise ValueError("reports must share the same market and timeframe")
    names = [item.strategy for item in reports]
    if len(set(names)) != len(names):
        raise ValueError("strategy names must be unique")

    ranked = []
    for report in reports:
        summary = report.combined_summary
        if report.total_test_observations < minimum_observations:
            eligible, reason, score = False, "insufficient out-of-sample observations", None
        elif len(report.folds) < minimum_folds:
            eligible, reason, score = False, "insufficient out-of-sample folds", None
        elif summary.annualized_volatility == 0:
            eligible, reason, score = False, "zero measured out-of-sample volatility", None
        else:
            eligible, reason, score = True, "eligible for provisional out-of-sample comparison", summary.sharpe_ratio
        ranked.append(RankedResearchResult(
            strategy=report.strategy,
            market=report.market,
            timeframe=report.timeframe,
            summary=summary,
            folds=len(report.folds),
            eligible=eligible,
            reason=reason,
            score=score,
        ))

    return sorted(
        ranked,
        key=lambda item: (
            item.eligible,
            item.score if item.score is not None else float("-inf"),
            item.summary.max_drawdown,
        ),
        reverse=True,
    )
