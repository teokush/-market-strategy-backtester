import unittest
from datetime import datetime, timedelta, timezone

from market_backtester.models import Candle
from market_backtester.strategies import (
    HangingManConfirmation, IchimokuCloud, IchimokuCloudCross,
    BollingerBandBreakout, bollinger_bands, adx_values,
    IchimokuADXFilter, ConfirmedStructureBreak,
)


def make_candle(i, open_, high, low, close):
    return Candle(datetime(2025, 1, 1, tzinfo=timezone.utc) + timedelta(hours=i), open_, high, low, close)


class StrategyResearchTests(unittest.TestCase):
    def test_hanging_man_confirmation(self):
        # Upper shadow is 0.05, within the configured 0.3 x 0.2 body limit.
        pattern = make_candle(0, 10.8, 11.05, 8.8, 11.0)
        confirm = make_candle(1, 9.0, 9.2, 8.5, 8.7)
        self.assertEqual(HangingManConfirmation().signal([pattern, confirm], 1), -1)

    def test_ichimoku_warmup_and_cloud_alignment(self):
        candles = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(80)]
        indicator = IchimokuCloud()
        self.assertIsNone(indicator.values(candles, 50)["span_b"])
        values = indicator.values(candles, 79)
        self.assertIsNotNone(values["span_a"])
        self.assertIsNotNone(values["span_b"])
        self.assertAlmostEqual(values["tenkan"], 175.5)

    def test_ichimoku_does_not_use_future_candles(self):
        base = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(80)]
        altered = base + [make_candle(80, 10000, 11000, 9000, 10500)]
        self.assertEqual(IchimokuCloud().values(base, 79), IchimokuCloud().values(altered, 79))

    def test_ichimoku_strategy_neutral_during_warmup(self):
        candles = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(80)]
        self.assertEqual(IchimokuCloudCross().signal(candles, 20), 0)

    def test_bollinger_bands_warmup_and_values(self):
        candles = [make_candle(i, 10+i, 11+i, 9+i, 10+i) for i in range(20)]
        self.assertIsNone(bollinger_bands(candles, 18, period=20))
        middle, upper, lower = bollinger_bands(candles, 19, period=20)
        self.assertAlmostEqual(middle, 19.5)
        self.assertGreater(upper, middle)
        self.assertLess(lower, middle)

    def test_bollinger_breakout_neutral_inside_bands(self):
        candles = [make_candle(i, 100, 101, 99, 100) for i in range(20)]
        self.assertEqual(BollingerBandBreakout(period=20).signal(candles, 19), 0)

    def test_adx_warmup_and_output_bounds(self):
        candles = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(40)]
        self.assertIsNone(adx_values(candles, 20, period=14))
        values = adx_values(candles, 39, period=14)
        self.assertIsNotNone(values)
        for value in values:
            self.assertTrue(0 <= value <= 100)

    def test_adx_filter_is_neutral_during_warmup(self):
        candles = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(60)]
        self.assertEqual(IchimokuADXFilter().signal(candles, 30), 0)

    def test_structure_break_uses_prior_candles_only(self):
        candles = [make_candle(i, 100, 101, 99, 100) for i in range(20)]
        candles.append(make_candle(20, 100, 103, 100, 102))
        self.assertEqual(ConfirmedStructureBreak(lookback=20).signal(candles, 20), 1)

    def test_structure_break_not_triggered_by_equal_close(self):
        candles = [make_candle(i, 100, 101, 99, 100) for i in range(20)]
        candles.append(make_candle(20, 100, 101, 99, 101))
        self.assertEqual(ConfirmedStructureBreak(lookback=20).signal(candles, 20), 0)

    def test_invalid_indicator_parameters(self):
        with self.assertRaises(ValueError):
            BollingerBandBreakout(period=1)
        with self.assertRaises(ValueError):
            adx_values([], 0, period=1)
        with self.assertRaises(ValueError):
            ConfirmedStructureBreak(lookback=1)


    def test_moving_average_cross_directions_and_warmup(self):
        rising = [make_candle(i, 10+i, 11+i, 9+i, 10+i) for i in range(35)]
        falling = [make_candle(i, 50-i, 51-i, 49-i, 50-i) for i in range(35)]
        from market_backtester.strategies import MovingAverageCross
        strategy = MovingAverageCross(fast=3, slow=5)
        self.assertEqual(strategy.signal(rising, 3), 0)
        self.assertEqual(strategy.signal(rising, 10), 1)
        self.assertEqual(strategy.signal(falling, 10), -1)

    def test_adx_flat_market_returns_zero_tuple(self):
        flat = [make_candle(i, 100, 100, 100, 100) for i in range(35)]
        values = adx_values(flat, 34, period=14)
        self.assertEqual(values, (0.0, 0.0, 0.0))

    def test_adx_rejects_index_outside_history(self):
        candles = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(35)]
        with self.assertRaises(IndexError):
            adx_values(candles, len(candles), period=14)

    def test_bollinger_flat_series_has_zero_width(self):
        flat = [make_candle(i, 100, 101, 99, 100) for i in range(20)]
        middle, upper, lower = bollinger_bands(flat, 19, period=20)
        self.assertEqual((middle, upper, lower), (100.0, 100.0, 100.0))

    def test_hanging_man_rejects_doji_candidate(self):
        doji = make_candle(0, 10, 11, 8, 10)
        confirm = make_candle(1, 8, 8.5, 7.5, 7.8)
        self.assertEqual(HangingManConfirmation().signal([doji, confirm], 1), 0)

    def test_strategy_signals_are_bounded(self):
        from market_backtester.strategies import MovingAverageCross
        candles = [make_candle(i, 100+i, 102+i, 99+i, 101+i) for i in range(90)]
        strategies = [
            MovingAverageCross(),
            HangingManConfirmation(),
            IchimokuCloudCross(),
            BollingerBandBreakout(),
            IchimokuADXFilter(),
            ConfirmedStructureBreak(),
        ]
        for strategy in strategies:
            for index in range(len(candles)):
                self.assertIn(strategy.signal(candles, index), (-1, 0, 1), strategy.name)


    def test_every_implemented_strategy_runs_through_engine(self):
        from market_backtester.engine import BacktestEngine
        from market_backtester.strategies import MovingAverageCross
        candles = [make_candle(i, 100+i*0.2, 102+i*0.2, 99+i*0.2, 101+i*0.2) for i in range(100)]
        strategies = [
            MovingAverageCross(),
            HangingManConfirmation(),
            IchimokuCloudCross(),
            BollingerBandBreakout(),
            IchimokuADXFilter(),
            ConfirmedStructureBreak(),
        ]
        engine = BacktestEngine(transaction_cost_bps=2, periods_per_year=252)
        for strategy in strategies:
            result = engine.run(candles, strategy, market="SYNTHETIC_TEST", timeframe="1H")
            self.assertEqual(len(result.period_returns), len(candles) - 2, strategy.name)
            self.assertTrue(all(value in (-1, 0, 1) for value in result.exposures), strategy.name)

    def test_bollinger_breakout_detects_extreme_close(self):
        base = [make_candle(i, 100, 101, 99, 100) for i in range(19)]
        high = base + [make_candle(19, 100, 201, 99, 200)]
        low = base + [make_candle(19, 100, 101, -1, 0)]
        strategy = BollingerBandBreakout(period=20, deviations=2)
        self.assertEqual(strategy.signal(high, 19), 1)
        self.assertEqual(strategy.signal(low, 19), -1)


if __name__ == "__main__":
    unittest.main()
