# Strategy Catalog

This is the working inventory from the Market Strategy Learning Project. Status means implementation state in this repository, not proven effectiveness.

| # | Method | Initial eligible data | Status |
|---:|---|---|---|
| 1 | Hanging Man / candlestick reversal | OHLC | Implemented: objective candle geometry and next-candle close-below-low confirmation; unvalidated |
| 2 | General candlestick patterns | OHLC | Research specification needed |
| 3 | Fibonacci retracements/extensions | OHLC | Swing-anchor rules needed |
| 4 | Three-point chart patterns / five-wave structures | OHLC | Objective definitions needed |
| 5 | PHI spirals, ellipses and channels | OHLC | Experimental; reproduce source rules |
| 6 | Prior highs/lows and weekday levels | OHLC + calendar | Calendar rules needed |
| 7 | ICT/SMC BOS and CHoCH | OHLC | Simplified rolling-range BOS proxy implemented; full swing/CHoCH rules needed |
| 8 | Order Blocks | OHLC | Objective marking rules needed |
| 9 | Fair Value Gaps | OHLC | Gap/mitigation rules needed |
| 10 | Liquidity sweeps | OHLC | Sweep/reclaim rules needed |
| 11 | ICT Power of Three | OHLC + session calendar | Session/phase rules needed |
| 12 | Multi-timeframe analysis | Multi-timeframe OHLC | Alignment rules needed |
| 13 | Fakeouts / false breakouts | OHLC | Range and expiry rules needed |
| 14 | Volume Price Analysis / Wyckoff | OHLCV | Feed volume semantics must be checked |
| 15 | Trend/range and Dow-style structure | OHLC | Regime rules needed |
| 16 | Bar-chart OHLC combinations | OHLC | Source pattern not yet specified |
| 17 | Options analytics (Greeks, IV, skew) | Option chains + underlying | Separate options dataset required |
| 18 | Ichimoku Kinko Hyo | OHLC | Implemented: 9/26/52 with 26-bar cloud alignment; independent strategy; unvalidated |
| 19 | ADX / Bollinger Bands filters | OHLC | Implemented: Wilder ADX/+DI/-DI, Bollinger bands and Ichimoku+ADX filter; unvalidated |
| 20 | Round-number levels | OHLC + instrument metadata | Instrument-specific scale needed |
| 21 | London-session false-move setup | OHLC + FX session calendar | FX-specific hypothesis |
| 22 | Digit-distribution research | Tick stream | Separate statistical experiment |
| 23 | Deriv Rise/Fall contract mechanics | Tick/price + contract specification | Contract-specific experiment |

## Implemented research components

- **Moving-average crossover:** engine smoke-test baseline, not a performance claim.
- **Hanging Man confirmation:** lower shadow >= 2x body, upper shadow <= 0.3x body, body lower edge in upper 40% of range; next completed candle must close below candidate low.
- **Ichimoku:** Tenkan/Kijun midpoint calculations and Senkou cloud values aligned to the cloud visible at the current candle (calculated 26 bars earlier by default). The independent signal requires a Tenkan/Kijun cross and close beyond the cloud.
- **ADX:** Wilder-smoothed ADX and directional indicators; Ichimoku+ADX filter suppresses signals until ADX warm-up completes and threshold is met.
- **Bollinger Bands:** rolling population-standard-deviation bands; breakout signal requires a completed close outside the band.
- **Structure break proxy:** close beyond the prior N-candle high/low, excluding the current candle. This is only an objective BOS-style proxy, not a full ICT/SMC BOS/CHoCH model.

All are research implementations, not validated predictive methods. No strategy ranking is justified until instrument-specific datasets, realistic cost assumptions, out-of-sample tests and robustness checks are available.
