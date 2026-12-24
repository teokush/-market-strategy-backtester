"""One-step historical CSV ingestion, auditing and registry recording.

This module reads local files only. It does not download market data or connect
to brokers, accounts, streaming feeds, or order-routing systems.
"""

from dataclasses import asdict, dataclass
from datetime import timezone
import json
from pathlib import Path
import re

from .data import load_candles_csv
from .models import Candle
from .quality import DataQualityReport, audit_candles
from .registry import DatasetMetadata, read_registry, sha256_file, write_registry


@dataclass(frozen=True, slots=True)
class IngestedDataset:
    candles: tuple[Candle, ...]
    metadata: DatasetMetadata
    quality_report: DataQualityReport


def _write_quality_report(path: Path, report: DataQualityReport) -> None:
    payload = asdict(report)
    for gap in payload["gaps"]:
        for key in ("previous_timestamp", "next_timestamp"):
            gap[key] = gap[key].astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def ingest_and_register_csv(
    csv_path: str | Path,
    *,
    dataset_id: str,
    provider: str,
    asset_class: str,
    symbol: str,
    timeframe: str,
    source_timezone: str,
    licence: str,
    licence_status: str = "unknown",
    registry_path: str | Path = "datasets/manifest.json",
    quality_report_path: str | Path | None = None,
    expected_interval_seconds: int | None = None,
) -> IngestedDataset:
    """Load, audit, fingerprint and register a local normalized CSV dataset.

    The source CSV is never modified. Datasets with fewer than two candles are
    rejected because a non-empty, ordered coverage interval cannot be recorded.
    Quality issues are recorded rather than silently repaired or discarded.
    """
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", dataset_id):
        raise ValueError("dataset_id must contain only letters, numbers, dots, underscores or hyphens")

    source = Path(csv_path)
    candles = load_candles_csv(source)
    if len(candles) < 2:
        raise ValueError("at least two candles are required to register date coverage")

    report = audit_candles(candles, expected_interval_seconds)
    manifest = Path(registry_path)
    report_path = Path(quality_report_path) if quality_report_path else (
        manifest.parent / "quality_reports" / f"{dataset_id}.json"
    )

    existing = read_registry(manifest) if manifest.exists() else []
    if any(item.dataset_id == dataset_id for item in existing):
        raise ValueError(f"dataset_id already exists in registry: {dataset_id}")

    metadata = DatasetMetadata(
        dataset_id=dataset_id,
        provider=provider,
        asset_class=asset_class,
        symbol=symbol,
        timeframe=timeframe,
        start_utc=candles[0].timestamp.astimezone(timezone.utc),
        end_utc=candles[-1].timestamp.astimezone(timezone.utc),
        timezone=source_timezone,
        licence=licence,
        licence_status=licence_status,
        source_file=str(source),
        sha256=sha256_file(source),
        retrieved_at_utc=__import__("datetime").datetime.now(timezone.utc),
        row_count=len(candles),
        quality_report_ref=str(report_path),
    )

    _write_quality_report(report_path, report)
    write_registry(manifest, [*existing, metadata])
    return IngestedDataset(tuple(candles), metadata, report)
