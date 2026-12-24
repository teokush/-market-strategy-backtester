import csv
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from market_backtester.cli import main


class CliTests(unittest.TestCase):
    def test_cli_writes_reproducible_report(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "candles.csv"
            output = Path(directory) / "report.json"
            start = datetime(2025, 1, 1, tzinfo=timezone.utc)
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["timestamp", "open", "high", "low", "close"])
                for i in range(180):
                    price = 100 + i * 0.2
                    writer.writerow([
                        (start + timedelta(hours=i)).isoformat(),
                        price, price + 1, price - 1, price + 0.5,
                    ])
            result = main([
                str(source), "--market", "TEST", "--timeframe", "1H",
                "--strategies", "ma", "--initial-train-bars", "50",
                "--test-bars", "30", "--warmup-bars", "20",
                "--minimum-observations", "20", "--minimum-folds", "2",
                "--output", str(output),
            ])
            self.assertEqual(result, 0)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["dataset"]["rows"], 180)
            self.assertEqual(len(payload["dataset"]["sha256"]), 64)
            self.assertEqual(payload["ranking"][0]["strategy"], "moving_average_crossover")
            self.assertEqual(payload["market"], "TEST")
            self.assertTrue(payload["ranking"][0]["fold_details"])
            self.assertIn("summary", payload["ranking"][0]["fold_details"][0])
            self.assertTrue(payload["data_quality"]["is_clean"])
            self.assertEqual(payload["data_quality"]["candle_count"], 180)


if __name__ == "__main__":
    unittest.main()
