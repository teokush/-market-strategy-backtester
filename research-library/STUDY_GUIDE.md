# Market Strategy Learning Project — Study Guide

This guide consolidates the material identified in the private project Library and the canonical project catalogue. It is a study map, not a trading instruction manual. It is designed to help convert ideas into testable, historical research specifications.

## 1. How to use the source collection

### Robert Fischer & Jens Fischer — Candlesticks, Fibonacci, and Chart Pattern Trading Tools
Use this source for:
- Market psychology and investor behaviour.
- Bar-chart versus candlestick representation of the same OHLC observations.
- Trend lines, trend channels, peaks and valleys.
- Candlestick formations and their follow-through.
- Double tops and double bottoms.
- Fibonacci price corrections and extensions.
- Three-point chart patterns and PHI-based geometric tools.
- Combining price patterns with Fibonacci levels.

Research cautions:
- A pattern name is not an objective algorithm. Define every anchor, threshold, confirmation and expiry.
- Swing points must be identified without looking into future bars.
- The source discusses several proprietary PHI concepts. Keep those experimental until the geometry is fully specified and reproducible.
- The source itself discusses the limits of Elliott-wave counting; do not assume wave labels are stable.

### Abe Cofnas — The Forex Trading Course, 2nd edition (Wiley, 2015)
Use this source for:
- How macroeconomic releases, central-bank policy and economic expectations influence currencies.
- Currency-specific fundamentals and the US Dollar Index.
- Technical analysis and timing, including support/resistance, trend lines, volatility and indicator combinations.
- Different research horizons and styles.
- Trading psychology and disciplined evaluation.

Research cautions:
- The book is a 2015 edition. Economic examples, currency weights and historical events are not current market data.
- Treat the source as conceptual background. Any empirical hypothesis must be retested on current, correctly timestamped data.

### Kathy Lien — Day Trading and Swing Trading the Currency Market, 3rd edition (Wiley, 2015)
The identified contents include:
- Currency correlations and how to interpret them.
- Trade parameters for different market conditions.
- Multiple-timeframe analysis.
- Double Bollinger Bands.
- Fading double-zero price levels.
- Waiting-for-the-deal concepts.
- Inside-day breakout play.
- Fader and other technical/fundamental strategy chapters.

Research cautions:
- Currency correlations change over time; estimate them on rolling samples and report instability.
- Multiple-timeframe rules need exact bar-close synchronisation.
- Session, spread and liquidity assumptions matter for intraday studies.
- Historical examples in the book are not current signals.

### Forex Trading Tutorial (uploaded PDF)
Use as an introductory glossary and orientation reference. Verify the source edition and definitions before relying on it for detailed research.

## 2. Project strategy inventory: what must be specified

The canonical list is maintained in STRATEGY_CATALOG.md. The following checklist applies to every candidate method:
1. Define inputs and required data fields.
2. Define the signal using only information available at the time.
3. Define the exact signal timestamp and earliest permissible evaluation point.
4. Define exits, invalidation, timeouts and overlapping-signal handling.
5. Specify applicable instruments, timeframe and session calendar.
6. Include realistic data-quality checks and cost assumptions.
7. Separate development, validation and out-of-sample periods.
8. Record sample size, failed cases and sensitivity—not only headline returns.
9. Preserve strategy version, parameters, dataset identifier and code commit.
10. Compare only like-for-like experiments.

## 3. Strategy family notes

### Candlestick and price-structure methods
Hanging Man, general candlestick patterns, three-point patterns, trend/range structure and Dow-style structure all need causal swing and confirmation rules. A visually persuasive chart example is not evidence of a repeatable effect.

### Fibonacci and geometric methods
Retracements/extensions require objective swing anchors and rules for overlapping levels. PHI spirals, ellipses and channels remain experimental until their construction is precise enough for two independent implementations to agree.

### ICT / SMC family
BOS, CHoCH, Order Blocks, Fair Value Gaps, liquidity sweeps and Power of Three require separate formal definitions. A rolling-range breakout is only a simplified structure-break proxy. Dashboard labels such as Bias, HTF Bias, BOS, CHoCH, Liquidity, OB, FVG, Premium/Discount, Session, ATR, Volatility and Buy Score are feature names, not proof of a validated model.

### Indicator methods
Ichimoku, ADX and Bollinger Bands are documented as implemented components in the central repository. Test them individually before testing combinations. Combination studies need ablation tests so that the contribution of each filter is measurable.

### Session and calendar methods
Prior highs/lows, weekday levels and London-session false-move hypotheses depend on timezone, daylight-saving changes, holidays, session definitions and instrument trading hours.

### Volume and options methods
VPA/Wyckoff depends on the meaning of volume in each feed. Options analytics requires actual option-chain observations and instrument-specific contract metadata; OHLC alone is insufficient for Greeks, implied volatility and skew.

## 4. Market coverage plan

- FX: EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, NZD/USD and USD/CAD.
- Equities: liquid listed shares with corporate-action-adjusted data, exchange calendars and survivorship-aware universe construction.
- Metals: XAU/USD and XAG/USD.
- Synthetic and contract-based products are outside this public educational archive.

A method is not automatically compatible with every asset class. For example, FX-session hypotheses do not transfer unchanged to equities or synthetic indices.

## 5. Backtest integrity checklist

- No look-ahead: use completed bars; apply decisions no earlier than the next available bar.
- No survivorship leakage in equity universes.
- No unadjusted split/dividend contamination in share-price series.
- Correct timezone, daylight-saving and exchange-session handling.
- Explicit spread, slippage, fees and missing-data treatment.
- No tuning on the final test period.
- Walk-forward validation and a genuinely untouched holdout.
- Report drawdown, sample count, dispersion and failure modes.
- Use uncertainty intervals and avoid ranking tiny samples.
- Record reproducible run metadata.

## 6. Existing software roles

- Central Backtester: normalized OHLCV model, deterministic historical engine, data loaders, quality checks, registry, statistics and ranking.
- Specialist live-contract and digit-prediction prototypes are intentionally omitted from this public learning guide.

See HANDOVER.md for the repository map, implementation overview and open follow-ups.
