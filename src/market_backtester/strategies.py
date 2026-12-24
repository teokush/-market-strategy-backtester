"""Transparent, deterministic historical research strategies and indicators."""

from math import sqrt
from typing import Sequence

from .models import Candle


class MovingAverageCross:
    name = "moving_average_crossover"

    def __init__(self, fast: int = 10, slow: int = 30):
        if fast < 1 or slow <= fast:
            raise ValueError("require 1 <= fast < slow")
        self.fast = fast
        self.slow = slow

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        if index + 1 < self.slow:
            return 0
        closes = [c.close for c in candles[: index + 1]]
        fast_avg = sum(closes[-self.fast :]) / self.fast
        slow_avg = sum(closes[-self.slow :]) / self.slow
        return 1 if fast_avg > slow_avg else -1 if fast_avg < slow_avg else 0


class HangingManConfirmation:
    """Bearish hanging-man geometry followed by a close below its low."""

    name = "hanging_man_confirmation"

    def __init__(self, *, lower_shadow_body_ratio=2.0, upper_shadow_body_ratio=0.3, body_top_fraction=0.6):
        if lower_shadow_body_ratio <= 0 or upper_shadow_body_ratio < 0:
            raise ValueError("shadow ratios are outside valid bounds")
        if not 0 < body_top_fraction < 1:
            raise ValueError("body_top_fraction must be between 0 and 1")
        self.lower_shadow_body_ratio = lower_shadow_body_ratio
        self.upper_shadow_body_ratio = upper_shadow_body_ratio
        self.body_top_fraction = body_top_fraction

    def _is_candidate(self, candle: Candle) -> bool:
        body = abs(candle.close - candle.open)
        full_range = candle.high - candle.low
        if body == 0 or full_range <= 0:
            return False
        lower = min(candle.open, candle.close) - candle.low
        upper = candle.high - max(candle.open, candle.close)
        return (
            lower >= self.lower_shadow_body_ratio * body
            and upper <= self.upper_shadow_body_ratio * body
            and min(candle.open, candle.close) >= candle.low + self.body_top_fraction * full_range
        )

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        if index < 1 or index >= len(candles):
            return 0
        return -1 if self._is_candidate(candles[index - 1]) and candles[index].close < candles[index - 1].low else 0


def _midpoint(highs: Sequence[float], lows: Sequence[float], end: int, period: int):
    start = end - period + 1
    if start < 0:
        return None
    return (max(highs[start : end + 1]) + min(lows[start : end + 1])) / 2.0


class IchimokuCloud:
    """Ichimoku values aligned to the current candle without future data.

    The cloud visible at candle t is built from Span A/B values calculated
    26 candles earlier. Tenkan/Kijun use current and prior completed candles.
    """

    def __init__(self, tenkan=9, kijun=26, senkou_b=52, displacement=26):
        if min(tenkan, kijun, senkou_b, displacement) < 1:
            raise ValueError("Ichimoku periods must be positive")
        self.tenkan = tenkan
        self.kijun = kijun
        self.senkou_b = senkou_b
        self.displacement = displacement

    def values(self, candles: Sequence[Candle], index: int):
        if index < 0 or index >= len(candles):
            raise IndexError("index outside candle sequence")
        highs = [c.high for c in candles]
        lows = [c.low for c in candles]
        tenkan = _midpoint(highs, lows, index, self.tenkan)
        kijun = _midpoint(highs, lows, index, self.kijun)
        source_index = index - self.displacement
        span_a = span_b = None
        if tenkan is not None and kijun is not None and source_index >= 0:
            old_tenkan = _midpoint(highs, lows, source_index, self.tenkan)
            old_kijun = _midpoint(highs, lows, source_index, self.kijun)
            span_b = _midpoint(highs, lows, source_index, self.senkou_b)
            if old_tenkan is not None and old_kijun is not None and span_b is not None:
                span_a = (old_tenkan + old_kijun) / 2.0
        return {"tenkan": tenkan, "kijun": kijun, "span_a": span_a, "span_b": span_b}


class IchimokuCloudCross:
    """Trend signal: Tenkan/Kijun cross with close confirmed beyond the cloud."""

    name = "ichimoku_cloud_cross"

    def __init__(self, tenkan=9, kijun=26, senkou_b=52, displacement=26):
        self.indicator = IchimokuCloud(tenkan, kijun, senkou_b, displacement)

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        if index < 1:
            return 0
        current = self.indicator.values(candles, index)
        previous = self.indicator.values(candles, index - 1)
        cloud = [current["span_a"], current["span_b"]]
        prior_cloud = [previous["span_a"], previous["span_b"]]
        if any(v is None for v in cloud + prior_cloud + [current["tenkan"], current["kijun"], previous["tenkan"], previous["kijun"]]):
            return 0
        top, bottom = max(cloud), min(cloud)
        if current["tenkan"] > current["kijun"] and previous["tenkan"] <= previous["kijun"] and candles[index].close > top:
            return 1
        if current["tenkan"] < current["kijun"] and previous["tenkan"] >= previous["kijun"] and candles[index].close < bottom:
            return -1
        return 0


def bollinger_bands(candles: Sequence[Candle], index: int, period=20, deviations=2.0):
    if period < 2 or deviations <= 0:
        raise ValueError("period must be >= 2 and deviations positive")
    if index + 1 < period:
        return None
    closes = [c.close for c in candles[index - period + 1 : index + 1]]
    mean = sum(closes) / period
    variance = sum((x - mean) ** 2 for x in closes) / period
    sd = sqrt(variance)
    return mean, mean + deviations * sd, mean - deviations * sd


class BollingerBandBreakout:
    """Close outside a completed rolling band; no intrabar fill assumptions."""

    name = "bollinger_band_breakout"

    def __init__(self, period=20, deviations=2.0):
        if period < 2 or deviations <= 0:
            raise ValueError("invalid Bollinger parameters")
        self.period = period
        self.deviations = deviations

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        bands = bollinger_bands(candles, index, self.period, self.deviations)
        if bands is None:
            return 0
        _, upper, lower = bands
        return 1 if candles[index].close > upper else -1 if candles[index].close < lower else 0


def adx_values(candles: Sequence[Candle], index: int, period=14):
    """Return Wilder-smoothed ADX/+DI/-DI at index; None until warm-up completes."""
    if period < 2:
        raise ValueError("ADX period must be >= 2")
    if index < 0 or index >= len(candles):
        raise IndexError("index outside candle sequence")
    if index < 2 * period:
        return None
    tr, plus_dm, minus_dm = [], [], []
    for i in range(1, index + 1):
        cur, prev = candles[i], candles[i - 1]
        tr.append(max(cur.high - cur.low, abs(cur.high - prev.close), abs(cur.low - prev.close)))
        up, down = cur.high - prev.high, prev.low - cur.low
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)

    # Wilder smoothing, seeded with the first period's sum.
    smooth_tr = sum(tr[:period])
    smooth_plus = sum(plus_dm[:period])
    smooth_minus = sum(minus_dm[:period])
    dx_values = []

    def dx_for(st, sp, sm):
        if st == 0:
            return 0.0, 0.0, 0.0
        pdi, mdi = 100 * sp / st, 100 * sm / st
        denom = pdi + mdi
        dx = 0.0 if denom == 0 else 100 * abs(pdi - mdi) / denom
        return dx, pdi, mdi

    first = dx_for(smooth_tr, smooth_plus, smooth_minus)
    dx_values.append(first[0])
    current_pdi, current_mdi = first[1], first[2]
    for j in range(period, len(tr)):
        smooth_tr = smooth_tr - smooth_tr / period + tr[j]
        smooth_plus = smooth_plus - smooth_plus / period + plus_dm[j]
        smooth_minus = smooth_minus - smooth_minus / period + minus_dm[j]
        values = dx_for(smooth_tr, smooth_plus, smooth_minus)
        dx_values.append(values[0])
        current_pdi, current_mdi = values[1], values[2]
    if len(dx_values) < period:
        return None
    adx = sum(dx_values[:period]) / period
    for dx in dx_values[period:]:
        adx = ((period - 1) * adx + dx) / period
    return adx, current_pdi, current_mdi


class IchimokuADXFilter:
    """Ichimoku cloud/trend direction accepted only when ADX meets threshold."""

    name = "ichimoku_adx_filter"

    def __init__(self, *, adx_period=14, minimum_adx=20.0, tenkan=9, kijun=26, senkou_b=52, displacement=26):
        if minimum_adx < 0:
            raise ValueError("minimum_adx cannot be negative")
        self.adx_period = adx_period
        self.minimum_adx = minimum_adx
        self.ichimoku = IchimokuCloudCross(tenkan, kijun, senkou_b, displacement)

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        trend = self.ichimoku.signal(candles, index)
        strength = adx_values(candles, index, self.adx_period)
        if trend == 0 or strength is None or strength[0] < self.minimum_adx:
            return 0
        return trend


class ConfirmedStructureBreak:
    """Objective SMC-style BOS proxy using confirmed rolling swing levels.

    This is deliberately a simple close-through-prior-range definition, not a
    full ICT/SMC implementation. The breakout candle is excluded from levels.
    """

    name = "confirmed_structure_break"

    def __init__(self, lookback=20):
        if lookback < 2:
            raise ValueError("lookback must be >= 2")
        self.lookback = lookback

    def signal(self, candles: Sequence[Candle], index: int) -> int:
        if index < self.lookback:
            return 0
        prior = candles[index - self.lookback : index]
        prior_high = max(c.high for c in prior)
        prior_low = min(c.low for c in prior)
        if candles[index].close > prior_high:
            return 1
        if candles[index].close < prior_low:
            return -1
        return 0
