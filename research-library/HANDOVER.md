# Market Strategy Learning Project — Full Handover

## Purpose and safety boundary
Educational software research only. The central engine performs historical backtesting and virtual analysis. MarketLab may display live public-market observations and analysis signals but must not place orders. TickLab is a separate tick/digit-distribution research journal. Do not connect brokerage credentials, funded accounts or execution APIs.

## Repositories
1. Central Market Strategy Backtester: https://github.com/teokush/-market-strategy-backtester
2. Specialist product-specific prototypes are intentionally not linked from this teen-safe public handover.

## Asset scope
Major FX: EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, NZD/USD, USD/CAD. Equities: liquid US-listed shares with adjusted prices, correct calendars and survivorship-aware data where possible. Metals: XAU/USD and XAG/USD. Synthetic indices: only when genuine historical OHLC/tick data exists and assumptions are documented. Do not pool incompatible products or metrics.

## Canonical 23-method inventory
1. Hanging Man / candlestick reversal — implemented objective geometry + next-candle close-below-low confirmation; unvalidated.
2. General candlestick patterns — research specification needed.
3. Fibonacci retracements/extensions — causal swing-anchor rules needed.
4. Three-point chart patterns / five-wave structures — objective definitions needed.
5. PHI spirals, ellipses and channels — experimental; reproduce source rules.
6. Prior highs/lows and weekday levels — calendar rules needed.
7. ICT/SMC BOS and CHoCH — simplified rolling-range BOS proxy implemented; full swing/CHoCH rules needed.
8. Order Blocks — objective marking rules needed.
9. Fair Value Gaps — gap/mitigation rules needed.
10. Liquidity sweeps — sweep/reclaim rules needed.
11. ICT Power of Three — session/phase rules needed.
12. Multi-timeframe analysis — alignment rules needed.
13. Fakeouts / false breakouts — range and expiry rules needed.
14. Volume Price Analysis / Wyckoff — volume semantics checked per feed.
15. Trend/range and Dow-style structure — regime rules needed.
16. Bar-chart OHLC combinations — source pattern not yet specified.
17. Options analytics (Greeks, IV, skew) — separate option-chain dataset required.
18. Ichimoku Kinko Hyo — implemented 9/26/52 with 26-bar cloud alignment; unvalidated.
19. ADX / Bollinger Bands filters — Wilder ADX/+DI/-DI, Bollinger Bands and Ichimoku+ADX filter implemented; unvalidated.
20. Round-number levels — instrument-specific scale needed.
21. London-session false-move setup — FX session calendar and rules needed.


Moving-average crossover is a baseline smoke-test component, not counted among the 23.

## Preserved source references
- Robert Fischer & Jens Fischer, Candlesticks, Fibonacci, and Chart Pattern Trading Tools: candlesticks, 3-point chart patterns, Fibonacci corrections/extensions, PHI channels/ellipses and combined methods. Original PDF identified in private Library; this public archive contains summaries, not the full book.
- Abe Cofnas, The Forex Trading Course, 2nd ed. (Wiley, 2015): FX drivers, market context, technical analysis, timing and psychology.
- Kathy Lien, Day Trading and Swing Trading the Currency Market, 3rd ed.: FX correlations, session behaviour, technical/fundamental examples.
- Forex Trading Tutorial: uploaded introductory PDF.
- free-for.dev: developer-resource directory; verify current terms.
- “Bar chart combination to confirm market movements” is a research lead; exact source rules still need recovery.
- Ichimoku must be tested independently and/or with ADX, Bollinger Bands or objectively specified SMC modules.

## Media provenance
Original video and screenshot binaries were not all verified in the current resource scan. The library therefore includes original SVG teaching diagrams, concise strategy explanations and a transcript-style summary reconstructed from preserved notes. Never present these as original media or verbatim transcripts. Original PDFs are referenced but not republished. Add originals only after confirming exact files and rights to host them.

## Research and validation principles
- Use completed bars only; apply signals no earlier than next bar open.
- Keep development, validation and out-of-sample periods separate.
- Document spread, slippage, commissions, timezone, market hours, corporate actions and instrument assumptions.
- Record dataset/source, timeframe, sample count, parameters, code version and run date.
- Report sample size, losses, drawdown and uncertainty—not only win rate.
- Rankings are historical descriptions, not predictions.
- Code existing or tests passing does not prove predictive value or profitability.

## Central repository documented components
Documentation describes normalized OHLCV candles, deterministic next-bar-open engine, timezone-aware CSV loader, Deriv candle normalizer, data-quality auditor, dataset registry, ingestion pipeline, basic statistics/ranking utilities and deterministic tests. Research components documented as implemented: moving-average crossover baseline, Hanging Man confirmation, Ichimoku, Wilder ADX, Bollinger Bands, Ichimoku+ADX filter and simplified rolling-range structure-break proxy. Recheck current source and CI before asserting current test status.

## Follow-up list
- Complete objective rules for methods still at specification stage.
- Acquire and validate datasets separately for each asset class/product.
- Run walk-forward and out-of-sample comparisons; rank only like-for-like tests.
- Recover original educational video/image binaries if available and add with clear provenance.
- Check latest GitHub Actions and test suite before reporting completion.
