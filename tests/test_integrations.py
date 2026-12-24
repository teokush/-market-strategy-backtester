import io
import unittest
from datetime import timezone

from market_backtester.integrations import (
    import_marketlab_csv, import_ticklab_csv, external_record_counts,
)


class ExternalRepositoryImportTests(unittest.TestCase):
    def test_marketlab_export_import(self):
        csv = io.StringIO(
            "market,strategy,time_utc,direction,entry,net_usd\n"
            "Volatility 100,Trend pullback,2026-01-01T10:00:00Z,Rise,123.4,0.18\n"
        )
        records = import_marketlab_csv(csv)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].source, "market_multiplier_analyzer")
        self.assertEqual(records[0].direction, "rise")
        self.assertEqual(records[0].net_pnl, 0.18)
        self.assertEqual(records[0].timestamp_utc.tzinfo, timezone.utc)

    def test_ticklab_virtual_journal_import(self):
        csv = io.StringIO(
            "time,market,prediction,side,barrier,stake,settle_digit,result,balance\n"
            "2026-01-01T10:00:00Z,R_100,2,over,2,1,8,win,1000.9\n"
        )
        records = import_ticklab_csv(csv)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].source, "ticklab")
        self.assertEqual(records[0].settle_digit, 8)
        self.assertEqual(records[0].outcome, "win")
        self.assertIsNone(records[0].net_pnl)

    def test_ticklab_rejects_out_of_range_digit(self):
        csv = io.StringIO(
            "time,market,prediction,side,barrier,stake,settle_digit,result,balance\n"
            "2026-01-01T10:00:00Z,R_100,2,over,2,1,10,win,1000.9\n"
        )
        with self.assertRaises(ValueError):
            import_ticklab_csv(csv)

    def test_naive_timestamps_are_rejected(self):
        csv = io.StringIO(
            "market,strategy,time_utc,direction,entry,net_usd\n"
            "Volatility 100,Trend pullback,2026-01-01T10:00:00,Rise,123.4,0.18\n"
        )
        with self.assertRaises(ValueError):
            import_marketlab_csv(csv)

    def test_non_finite_marketlab_pnl_is_rejected(self):
        csv = io.StringIO(
            "market,strategy,time_utc,direction,entry,net_usd\n"
            "Volatility 100,Trend pullback,2026-01-01T10:00:00Z,Rise,123.4,nan\n"
        )
        with self.assertRaises(ValueError):
            import_marketlab_csv(csv)

    def test_counts_keep_sources_separate(self):
        marketlab = io.StringIO(
            "market,strategy,time_utc,direction,entry,net_usd\n"
            "Volatility 100,Trend pullback,2026-01-01T10:00:00Z,Rise,123.4,0.18\n"
        )
        ticklab = io.StringIO(
            "time,market,prediction,side,barrier,stake,settle_digit,result,balance\n"
            "2026-01-01T10:00:00Z,R_100,2,over,2,1,8,win,1000.9\n"
        )
        records = import_marketlab_csv(marketlab) + import_ticklab_csv(ticklab)
        self.assertEqual(external_record_counts(records), {
            "market_multiplier_analyzer": 1, "ticklab": 1,
        })


if __name__ == "__main__":
    unittest.main()
