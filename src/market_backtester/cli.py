"""Command-line historical strategy suite runner; no live connections."""
import argparse
from dataclasses import asdict
from datetime import timezone
import json
from pathlib import Path

from .engine import BacktestEngine
from .data import load_candles_csv
from .registry import sha256_file
from .quality import audit_candles
from .research import evaluate_strategy_suite, rank_walk_forward_reports
from .strategies import (
    MovingAverageCross, HangingManConfirmation, IchimokuCloudCross,
    BollingerBandBreakout, IchimokuADXFilter, ConfirmedStructureBreak,
)

FACTORIES = {
    "ma": MovingAverageCross,
    "hanging-man": HangingManConfirmation,
    "ichimoku": IchimokuCloudCross,
    "bollinger": BollingerBandBreakout,
    "ichimoku-adx": IchimokuADXFilter,
    "structure-break": ConfirmedStructureBreak,
}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run an educational historical walk-forward strategy comparison.")
    parser.add_argument("csv", help="Normalized CSV: timestamp,open,high,low,close[,volume]")
    parser.add_argument("--market", required=True)
    parser.add_argument("--timeframe", required=True)
    parser.add_argument("--strategies", nargs="+", choices=sorted(FACTORIES), default=["ma", "ichimoku", "bollinger"])
    parser.add_argument("--initial-train-bars", type=int, required=True)
    parser.add_argument("--test-bars", type=int, required=True)
    parser.add_argument("--warmup-bars", type=int, default=100)
    parser.add_argument("--cost-bps", type=float, default=0.0)
    parser.add_argument("--periods-per-year", type=int, default=252)
    parser.add_argument("--minimum-observations", type=int, default=100)
    parser.add_argument("--minimum-folds", type=int, default=3)
    parser.add_argument("--expected-interval-seconds", type=int, default=None, help="Optional expected candle cadence for gap auditing")
    parser.add_argument("--output", default="research-report.json")
    args = parser.parse_args(argv)

    path = Path(args.csv)
    candles = load_candles_csv(path)
    if len(set(args.strategies)) != len(args.strategies):
        parser.error("--strategies must not contain duplicate entries")
    quality = audit_candles(candles, args.expected_interval_seconds)
    strategies = [FACTORIES[name]() for name in args.strategies]
    engine = BacktestEngine(transaction_cost_bps=args.cost_bps, periods_per_year=args.periods_per_year)
    suite = evaluate_strategy_suite(
        candles, strategies, market=args.market, timeframe=args.timeframe,
        initial_train_bars=args.initial_train_bars, test_bars=args.test_bars,
        warmup_bars=args.warmup_bars, engine=engine,
    )
    ranking = rank_walk_forward_reports(
        suite.reports, minimum_observations=args.minimum_observations,
        minimum_folds=args.minimum_folds,
    )
    payload = {
        "report_type": "educational_historical_research",
        "market": args.market,
        "timeframe": args.timeframe,
        "dataset": {
            "file_name": path.name,
            "sha256": sha256_file(path),
            "rows": len(candles),
            "start_utc": candles[0].timestamp.astimezone(timezone.utc).isoformat(),
            "end_utc": candles[-1].timestamp.astimezone(timezone.utc).isoformat(),
        },
        "data_quality": {
            "is_clean": quality.is_clean,
            "candle_count": quality.candle_count,
            "duplicate_timestamps": quality.duplicate_timestamps,
            "non_increasing_timestamps": quality.non_increasing_timestamps,
            "timezone_naive_timestamps": quality.timezone_naive_timestamps,
            "non_finite_price_rows": quality.non_finite_price_rows,
            "invalid_volume_rows": quality.invalid_volume_rows,
            "irregular_intervals": quality.irregular_intervals,
            "estimated_missing_intervals": quality.estimated_missing_intervals,
            "issues": list(quality.issues),
            "gaps": [
                {
                    "previous_timestamp": gap.previous_timestamp.astimezone(timezone.utc).isoformat(),
                    "next_timestamp": gap.next_timestamp.astimezone(timezone.utc).isoformat(),
                    "elapsed_seconds": gap.elapsed_seconds,
                    "estimated_missing_intervals": gap.estimated_missing_intervals,
                }
                for gap in quality.gaps
            ],
        },
        "assumptions": {
            "transaction_cost_bps": args.cost_bps,
            "periods_per_year": args.periods_per_year,
            "initial_train_bars": args.initial_train_bars,
            "test_bars": args.test_bars,
            "warmup_bars": args.warmup_bars,
        },
        "ranking": [
            {
                "strategy": item.strategy, "eligible": item.eligible,
                "reason": item.reason, "score": item.score,
                "folds": item.folds, "summary": asdict(item.summary),
                "fold_details": [
                    {
                        "fold": fold.fold,
                        "warmup_start_index": fold.warmup_start,
                        "test_start_index": fold.test_start,
                        "test_end_index": fold.test_end,
                        "observations": fold.observations,
                        "summary": asdict(fold.summary),
                    }
                    for fold in next(report for report in suite.reports if report.strategy == item.strategy).folds
                ],
            }
            for item in ranking
        ],
        "disclaimer": "Historical educational research only; not a prediction or recommendation. Rankings are comparable only within this market and timeframe.",
    }
    output = Path(args.output)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Saved {len(ranking)} strategy results to {output}")
    for item in ranking:
        label = "ELIGIBLE" if item.eligible else "NOT RANKED"
        print(f"{label}: {item.strategy} | score={item.score} | {item.reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
