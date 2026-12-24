"""Research-only historical strategy testing toolkit."""

from .engine import BacktestEngine
from .models import Candle, BacktestResult, PerformanceSummary
from .strategies import (
    MovingAverageCross,
    HangingManConfirmation,
    IchimokuCloud,
    IchimokuCloudCross,
    BollingerBandBreakout,
    bollinger_bands,
    adx_values,
    IchimokuADXFilter,
    ConfirmedStructureBreak,
)
from .registry import DatasetMetadata, read_registry, write_registry, sha256_file
from .pipeline import IngestedDataset, ingest_and_register_csv
from .validation import WalkForwardFold, WalkForwardReport, walk_forward_evaluate\nfrom .integrations import ExternalTradeRecord, import_marketlab_csv, import_ticklab_csv, external_record_counts

__all__ = [
    "BacktestEngine",
    "Candle",
    "BacktestResult",
    "PerformanceSummary",
    "MovingAverageCross",
    "HangingManConfirmation",
    "IchimokuCloud",
    "IchimokuCloudCross",
    "BollingerBandBreakout",
    "bollinger_bands",
    "adx_values",
    "IchimokuADXFilter",
    "ConfirmedStructureBreak",
    "DatasetMetadata",
    "read_registry",
    "write_registry",
    "sha256_file",
    "IngestedDataset",
    "ingest_and_register_csv",
    "WalkForwardFold",
    "WalkForwardReport",
    "walk_forward_evaluate",\n    "ExternalTradeRecord",\n    "import_marketlab_csv",\n    "import_ticklab_csv",\n    "external_record_counts",
]
