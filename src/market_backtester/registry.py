"""JSON manifest for provenance and licensing metadata of historical datasets.

The registry records claims supplied by the dataset curator; it does not
verify provider statements, file contents, checksum authenticity, or usage
rights. Unknown licensing must remain explicitly unknown.
"""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable


LICENSE_STATUSES = {"unknown", "identified", "permission_confirmed", "restricted"}
ASSET_CLASSES = {"forex", "equity", "metal", "synthetic_index", "other"}


def _validate_aware(value: datetime, field_name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")


@dataclass(frozen=True, slots=True)
class DatasetMetadata:
    dataset_id: str
    provider: str
    asset_class: str
    symbol: str
    timeframe: str
    start_utc: datetime
    end_utc: datetime
    timezone: str
    licence: str
    licence_status: str = "unknown"
    source_file: str | None = None
    sha256: str | None = None
    retrieved_at_utc: datetime | None = None
    row_count: int | None = None
    quality_report_ref: str | None = None

    def __post_init__(self) -> None:
        for field_name in ("dataset_id", "provider", "symbol", "timeframe", "timezone", "licence"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must not be empty")
        if self.asset_class not in ASSET_CLASSES:
            raise ValueError(f"asset_class must be one of: {', '.join(sorted(ASSET_CLASSES))}")
        if self.licence_status not in LICENSE_STATUSES:
            raise ValueError(f"licence_status must be one of: {', '.join(sorted(LICENSE_STATUSES))}")
        _validate_aware(self.start_utc, "start_utc")
        _validate_aware(self.end_utc, "end_utc")
        if self.start_utc.astimezone(timezone.utc) >= self.end_utc.astimezone(timezone.utc):
            raise ValueError("start_utc must be earlier than end_utc")
        if self.retrieved_at_utc is not None:
            _validate_aware(self.retrieved_at_utc, "retrieved_at_utc")
        if self.row_count is not None and (not isinstance(self.row_count, int) or self.row_count < 0):
            raise ValueError("row_count must be a non-negative integer")
        if self.sha256 is not None:
            digest = self.sha256.lower()
            if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
                raise ValueError("sha256 must be a 64-character hexadecimal digest")


def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 digest of a local file without modifying it."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _serialize_dataset(dataset: DatasetMetadata) -> dict[str, Any]:
    record = asdict(dataset)
    for key in ("start_utc", "end_utc", "retrieved_at_utc"):
        value = record[key]
        record[key] = value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z") if value else None
    return record


def write_registry(path: str | Path, datasets: Iterable[DatasetMetadata]) -> None:
    """Write a deterministic, human-readable JSON dataset manifest."""
    records = sorted((_serialize_dataset(item) for item in datasets), key=lambda item: item["dataset_id"])
    ids = [item["dataset_id"] for item in records]
    if len(ids) != len(set(ids)):
        raise ValueError("dataset_id values must be unique")
    payload = {"schema_version": 1, "datasets": records}
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_registry(path: str | Path) -> list[DatasetMetadata]:
    """Load and validate a JSON dataset manifest."""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or not isinstance(payload.get("datasets"), list):
        raise ValueError("unsupported or invalid dataset registry schema")
    datasets: list[DatasetMetadata] = []
    for source_record in payload["datasets"]:
        record = dict(source_record)
        for key in ("start_utc", "end_utc", "retrieved_at_utc"):
            if record.get(key) is not None:
                record[key] = datetime.fromisoformat(record[key].replace("Z", "+00:00"))
        datasets.append(DatasetMetadata(**record))
    ids = [item.dataset_id for item in datasets]
    if len(ids) != len(set(ids)):
        raise ValueError("dataset_id values must be unique")
    return datasets
