"""Transparent ranking helpers; these are research filters, not predictions."""

from dataclasses import dataclass
from .models import PerformanceSummary


@dataclass(frozen=True, slots=True)
class RankedCandidate:
    name: str
    summary: PerformanceSummary
    eligible: bool
    reason: str
    score: float | None


def rank_candidates(
    summaries: dict[str, PerformanceSummary],
    *,
    minimum_periods: int = 100,
) -> list[RankedCandidate]:
    """Rank eligible summaries by Sharpe, with drawdown as a tie-breaker.

    This deliberately simple score is a provisional sorting aid only.
    It must not replace out-of-sample validation, costs, uncertainty checks,
    or asset-class-specific comparisons.
    """
    if minimum_periods < 2:
        raise ValueError("minimum_periods must be at least 2")

    candidates: list[RankedCandidate] = []
    for name, summary in summaries.items():
        if summary.periods < minimum_periods:
            candidates.append(
                RankedCandidate(name, summary, False, "insufficient observations", None)
            )
        elif summary.annualized_volatility == 0:
            candidates.append(
                RankedCandidate(name, summary, False, "zero measured volatility", None)
            )
        else:
            candidates.append(
                RankedCandidate(name, summary, True, "eligible for provisional comparison", summary.sharpe_ratio)
            )

    return sorted(
        candidates,
        key=lambda item: (
            item.eligible,
            item.score if item.score is not None else float("-inf"),
            item.summary.max_drawdown,
        ),
        reverse=True,
    )
