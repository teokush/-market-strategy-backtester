import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from market_backtester.registry import DatasetMetadata, read_registry, sha256_file, write_registry


class DatasetRegistryTests(unittest.TestCase):
    def sample(self, **overrides):
        values = {
            "dataset_id": "fx-eurusd-m1-2025",
            "provider": "Example provider",
            "asset_class": "forex",
            "symbol": "EUR/USD",
            "timeframe": "1m",
            "start_utc": datetime(2025, 1, 1, tzinfo=timezone.utc),
            "end_utc": datetime(2025, 2, 1, tzinfo=timezone.utc),
            "timezone": "UTC",
            "licence": "Not yet verified",
            "licence_status": "unknown",
            "row_count": 100,
        }
        values.update(overrides)
        return DatasetMetadata(**values)

    def test_registry_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            original = self.sample()
            write_registry(path, [original])
            self.assertEqual(read_registry(path), [original])

    def test_registry_sorts_and_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            first = self.sample(dataset_id="b")
            second = self.sample(dataset_id="a")
            write_registry(path, [first, second])
            payload = json.loads(path.read_text())
            self.assertEqual([item["dataset_id"] for item in payload["datasets"]], ["a", "b"])
            with self.assertRaisesRegex(ValueError, "unique"):
                write_registry(path, [first, first])

    def test_rejects_naive_timestamps(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.sample(start_utc=datetime(2025, 1, 1))

    def test_rejects_reversed_date_range(self):
        with self.assertRaisesRegex(ValueError, "earlier"):
            self.sample(end_utc=datetime(2024, 12, 1, tzinfo=timezone.utc))

    def test_rejects_unknown_asset_class_and_bad_license_status(self):
        with self.assertRaisesRegex(ValueError, "asset_class"):
            self.sample(asset_class="crypto-ish")
        with self.assertRaisesRegex(ValueError, "licence_status"):
            self.sample(licence_status="approved")

    def test_rejects_bad_checksum_and_negative_row_count(self):
        with self.assertRaisesRegex(ValueError, "sha256"):
            self.sample(sha256="not-a-checksum")
        with self.assertRaisesRegex(ValueError, "row_count"):
            self.sample(row_count=-1)

    def test_sha256_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            path.write_text("timestamp,open\n")
            self.assertEqual(len(sha256_file(path)), 64)


if __name__ == "__main__":
    unittest.main()
