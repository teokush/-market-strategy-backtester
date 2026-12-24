import json
import tempfile
import unittest
from pathlib import Path

from market_backtester.pipeline import ingest_and_register_csv
from market_backtester.registry import read_registry


class DatasetPipelineTests(unittest.TestCase):
    def write_csv(self, path, rows=None):
        rows = rows or [
            "2025-01-01T00:00:00Z,10,12,9,11,20",
            "2025-01-01T00:01:00Z,11,13,10,12,21",
            "2025-01-01T00:02:00Z,12,14,11,13,22",
        ]
        path.write_text(
            "timestamp,open,high,low,close,volume\n" + "\n".join(rows) + "\n",
            encoding="utf-8",
        )

    def kwargs(self, folder):
        return {
            "dataset_id": "fx-eurusd-m1-test",
            "provider": "Fixture provider",
            "asset_class": "forex",
            "symbol": "EUR/USD",
            "timeframe": "1m",
            "source_timezone": "UTC",
            "licence": "Synthetic test fixture; no external data rights implied",
            "registry_path": folder / "manifest.json",
            "expected_interval_seconds": 60,
        }

    def test_ingestion_audits_hashes_and_registers(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "eurusd.csv"
            self.write_csv(source)
            result = ingest_and_register_csv(source, **self.kwargs(folder))

            self.assertEqual(len(result.candles), 3)
            self.assertTrue(result.quality_report.is_clean)
            self.assertEqual(result.metadata.row_count, 3)
            self.assertEqual(len(result.metadata.sha256), 64)
            self.assertTrue(Path(result.metadata.quality_report_ref).exists())
            self.assertEqual(read_registry(folder / "manifest.json"), [result.metadata])

            report_payload = json.loads(Path(result.metadata.quality_report_ref).read_text())
            self.assertEqual(report_payload["candle_count"], 3)

    def test_records_quality_issues_without_repairing_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "gapped.csv"
            self.write_csv(source, [
                "2025-01-01T00:00:00Z,10,12,9,11,20",
                "2025-01-01T00:01:00Z,11,13,10,12,21",
                "2025-01-01T00:04:00Z,12,14,11,13,22",
            ])
            result = ingest_and_register_csv(source, **self.kwargs(folder))
            self.assertFalse(result.quality_report.is_clean)
            self.assertEqual(result.quality_report.estimated_missing_intervals, 2)
            self.assertEqual(len(result.candles), 3)
            self.assertEqual(result.metadata.row_count, 3)

    def test_rejects_duplicate_dataset_id(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "data.csv"
            self.write_csv(source)
            kwargs = self.kwargs(folder)
            ingest_and_register_csv(source, **kwargs)
            with self.assertRaisesRegex(ValueError, "already exists"):
                ingest_and_register_csv(source, **kwargs)

    def test_rejects_unsafe_dataset_id(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "data.csv"
            self.write_csv(source)
            kwargs = self.kwargs(folder)
            kwargs["dataset_id"] = "../outside"
            with self.assertRaisesRegex(ValueError, "dataset_id"):
                ingest_and_register_csv(source, **kwargs)

    def test_requires_two_candles_for_coverage_range(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "one.csv"
            self.write_csv(source, ["2025-01-01T00:00:00Z,10,12,9,11,20"])
            with self.assertRaisesRegex(ValueError, "at least two candles"):
                ingest_and_register_csv(source, **self.kwargs(folder))


if __name__ == "__main__":
    unittest.main()
