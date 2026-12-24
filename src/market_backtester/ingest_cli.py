"""Command-line local dataset ingestion and provenance registration."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .pipeline import ingest_and_register_csv
from .registry import ASSET_CLASSES, LICENSE_STATUSES


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit and register a normalized historical OHLCV CSV."
    )
    parser.add_argument("csv", help="Normalized CSV with timestamp,open,high,low,close[,volume]")
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--provider", required=True)
    parser.add_argument("--asset-class", required=True, choices=sorted(ASSET_CLASSES))
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--timeframe", required=True)
    parser.add_argument("--source-timezone", required=True)
    parser.add_argument("--licence", required=True, help="Exact terms or a stable source reference")
    parser.add_argument(
        "--licence-status", choices=sorted(LICENSE_STATUSES), default="unknown"
    )
    parser.add_argument("--registry", default="datasets/manifest.json")
    parser.add_argument("--quality-report", default=None)
    parser.add_argument("--expected-interval-seconds", type=int, default=None)
    args = parser.parse_args(argv)

    try:
        result = ingest_and_register_csv(
            args.csv,
            dataset_id=args.dataset_id,
            provider=args.provider,
            asset_class=args.asset_class,
            symbol=args.symbol,
            timeframe=args.timeframe,
            source_timezone=args.source_timezone,
            licence=args.licence,
            licence_status=args.licence_status,
            registry_path=args.registry,
            quality_report_path=args.quality_report,
            expected_interval_seconds=args.expected_interval_seconds,
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    payload = {
        "dataset_id": result.metadata.dataset_id,
        "provider": result.metadata.provider,
        "symbol": result.metadata.symbol,
        "timeframe": result.metadata.timeframe,
        "row_count": result.metadata.row_count,
        "start_utc": result.metadata.start_utc.isoformat(),
        "end_utc": result.metadata.end_utc.isoformat(),
        "sha256": result.metadata.sha256,
        "registry": str(Path(args.registry)),
        "quality_report": result.metadata.quality_report_ref,
        "quality": asdict(result.quality_report),
        "licence_status": result.metadata.licence_status,
    }
    print(json.dumps(payload, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
