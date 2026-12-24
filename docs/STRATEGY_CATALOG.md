# Strategy Catalog

This is the working inventory from the Market Strategy Learning Project. Status means implementation state in this repository, not proven effectiveness.

| # | Method | Initial eligible data | Status |
|---:|---|---|---|
| 1 | Hanging Man / candlestick reversal | OHLC | **Implemented:** objective candidate geometry plus next-candle close-below-low confirmation; unvalidated research hypothesis |
| 2 | General candlestick patterns | OHLC | Research specification needed |
| 3 | Fibonacci retracements/extensions | OHLC | Swing-anchor rules needed |
| 4 | Three-point chart patterns / five-wave structures | OHLC | Objective definitions needed |
| 5 | PHI spirals, ellipses and channels | OHLC | Experimental; reproduce source rules |
| 6 | Prior highs/lows and weekday levels | OHLC + calendar | Calendar rules needed |
| 7 | ICT/SMC BOS and CHoCH | OHLC | Swing definitions needed |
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
| 18 | Ichimoku Kinko Hyo | OHLC | Implement and test independently |
| 19 | ADX / Bollinger Bands filters | OHLC | Candidate filters; no fixed settings |
| 20 | Round-number levels | OHLC + instrument metadata | Instrument-specific scale needed |
| 21 | London-session false-move setup | OHLC + FX session calendar | FX-specific hypothesis |
| 22 | Digit-distribution research | Tick stream | Separate statistical experiment |
| 23 | Deriv Rise/Fall contract mechanics | Tick/price + contract specification | Contract-specific experiment |

## Asset compatibility notes

- **FX:** price-action and technical methods can be tested with OHLC; session strategies require explicit timezone/calendar rules. Tick volume is not centralized traded volume.
- **Equities:** use adjusted prices where appropriate, real volume, exchange calendars, and survivorship-aware universes. Options analytics requires option-chain history.
- **Gold and silver:** test price-based methods with a documented feed; session assumptions must match the selected market.
- **Synthetic indices:** use the correct Deriv historical feed. Do not assume centralized traded volume, macroeconomic drivers or conventional exchange sessions. Digit-distribution remains a separate statistical study.

## Implemented research baselines

- **Moving-average crossover:** engine smoke-test baseline; not a selected strategy or performance claim.
- **Hanging Man confirmation:** a candidate candle must have a non-zero body, lower shadow at least 2x body, upper shadow no more than 0.3x body, and body lower edge in the upper 40% of its range. A bearish signal requires the next completed candle to close below the candidate low. This is an explicit operational definition for reproducibility, not a claim that it is the only accepted definition or that it has predictive value.

Both implementations remain unvalidated. No strategy ranking is justified until instrument-specific datasets, costs, out-of-sample tests and robustness checks are available.
