import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from market_backtester.ingest_cli import main


class IngestionCliTests(unittest.TestCase):
    def test_cli_registers_dataset_and_emits_machine_readable_summary(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = folder / "candles.csv"
            source.write_text(
                "timestamp,open,high,low,close\n"
                "2025-01-01T00:00:00Z,10,12,9,11\n"
                "2025-01-01T00:01:00Z,11,13,10,12\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([
                    str(source),
                    "--dataset-id", "demo-m1",
                    "--provider", "Fixture",
                    "--asset-class", "forex",
                    "--symbol", "EUR/USD",
                    "--timeframe", "1m",
                    "--source-timezone", "UTC",
                    "--licence", "Synthetic test fixture",
                    "--expected-interval-seconds", "60",
                    "--registry", str(folder / "manifest.json"),
                ])
            payload = json.loads(output.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(payload["dataset_id"], "demo-m1")
            self.assertEqual(payload["row_count"], 2)
            self.assertEqual(len(payload["sha256"]), 64)
            self.assertEqual(payload["quality"]["issues"], [])
            self.assertTrue((folder / "manifest.json").exists())

    def test_cli_rejects_invalid_asset_class(self):
        with self.assertRaises(SystemExit) as raised:
            main(["candles.csv", "--dataset-id", "x", "--provider", "p",
                  "--asset-class", "crypto", "--symbol", "X", "--timeframe", "1m",
                  "--source-timezone", "UTC", "--licence", "unknown"])
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
