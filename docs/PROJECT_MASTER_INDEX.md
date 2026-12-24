# Market Strategy Learning Project — Master Index

This document is the central map of the project: its purpose, repositories, strategy inventory, implementation status, data requirements, research references, architecture, validation rules and outstanding work.

## 1. Purpose and boundaries

Build a reproducible research platform to study, implement and compare explicitly defined market-analysis methods across:
- Major foreign-exchange pairs.
- Equities/stocks.
- Gold and silver.
- Deriv synthetic indices, where suitable historical data and documented contract assumptions exist.

The project has three connected but distinct parts:
1. A central historical OHLC strategy backtester.
2. A specialist Market Multipliers Analyzer for Deriv Volatility Index historical research.
3. TickLab, a separate digit-distribution and tick-outcome research journal.

This is an educational and software-research project. It does not connect brokerage accounts, place orders or execute trades. A live-looking display is not a verified historical result. No strategy is assumed profitable.

## 2. Repository links and roles

| Repository | Link | Role |
|---|---|---|
| Central Market Strategy Backtester | https://github.com/teokush/-market-strategy-backtester | Strategy catalogue, deterministic OHLC engine, data validation/ingestion, walk-forward testing, rankings and specialist CSV import adapters. |
| Market Multipliers Analyzer | https://github.com/teokush/market-multiplier-analyzer | Specialist historical research for Deriv Volatility Indices and its own multiplier methodology. Website: https://teokush.github.io/market-multiplier-analyzer/ |
| TickLab | https://github.com/teokush/ticklab | Separate tick/digit-distribution research and virtual journal. It is not an OHLC strategy engine. |

The central repository imports supported CSV exports from the two specialist projects through read-only adapters. Their measurements are not automatically pooled because the products, assumptions and outcome definitions differ.

## 3. Complete strategy and research inventory

There are 23 identified methods/topics in the current project inventory. The status below describes repository implementation only; it is not evidence of predictive power. Some entries are research families that still need precise, reproducible rules before coding.

| # | Strategy / research method | Core idea | Data needed | Current central-repo status |
|---:|---|---|---|---|
| 1 | Hanging Man / candlestick reversal | Identify a candle with a long lower shadow after an advance, then require an objective confirmation rule. | OHLC | Implemented as a defined candle-geometry plus next-candle confirmation rule; unvalidated. |
| 2 | General candlestick patterns | Test defined formations such as engulfing, pin bars, doji and multi-candle reversals. Each pattern needs exact geometry and context rules. | OHLC | Not implemented as a complete pattern library; definitions needed. |
| 3 | Fibonacci retracements/extensions | Identify objective swing anchors and test reactions at specified retracement/extension levels. | OHLC | Not implemented; swing-anchor and level-selection rules needed. |
| 4 | Three-point chart patterns / five-wave structures | Encode repeatable pivot sequences and pattern invalidation rules rather than discretionary visual labels. | OHLC | Not implemented; objective pivot and pattern rules needed. |
| 5 | PHI spirals, ellipses and channels | Reproduce the source method's mathematical construction and test whether it adds measurable information. | OHLC plus exact source parameters | Experimental research only; original definitions and reproducible construction needed. |
| 6 | Previous highs/lows and weekday levels | Study prior-day/week and specified Thursday, Friday or Monday levels, including reactions and breaks. | OHLC, timezone and trading calendar | Not implemented; exact level, timezone and holiday rules needed. |
| 7 | ICT/SMC market structure: BOS and CHoCH | Detect swing structure, breaks and changes in directional structure using confirmed pivots. | OHLC | Only a simplified rolling-range break proxy exists; full BOS/CHoCH rules remain unimplemented. |
| 8 | Order Blocks | Define the qualifying candle/zone, confirmation, invalidation and mitigation rules. | OHLC | Not implemented; objective marking rules needed. |
| 9 | Fair Value Gaps | Detect specified three-candle imbalance zones and define fill/mitigation outcomes. | OHLC | Not implemented; gap size, validity and mitigation rules needed. |
| 10 | Liquidity sweeps / stop runs | Define a prior swing/equal-high-low level, penetration, reclaim and expiry conditions. | OHLC | Not implemented; sweep/reclaim rules needed. |
| 11 | ICT Power of Three | Test accumulation, manipulation and distribution hypotheses with explicit session and phase definitions. | OHLC plus session calendar/timezone | Not implemented; session/phase rules needed. |
| 12 | Multi-timeframe analysis (e.g. 4H → 1H → 15M) | Combine higher-timeframe context with lower-timeframe confirmation without look-ahead or incomplete-bar leakage. | Synchronized multi-timeframe OHLC | Not implemented as a complete framework; alignment and timestamp rules needed. |
| 13 | Fakeouts / false breakouts | Define a range breakout, failure/re-entry condition and maximum confirmation window. | OHLC | Not implemented; range and expiry rules needed. |
| 14 | Volume Price Analysis / Wyckoff | Study price/volume relationships and accumulation/distribution structures. | OHLCV with known volume meaning | Not implemented; volume semantics must be verified. FX tick volume and synthetic-index volume must not be mistaken for centralized traded volume. |
| 15 | Trend/range and Dow-style structure | Classify trend, swing highs/lows and range regimes with objective rules. | OHLC | Not implemented as a complete strategy; regime definitions needed. |
| 16 | Bar-chart OHLC combinations | Test the bar combinations previously noted in project research as confirmation patterns. | OHLC | Not implemented; exact bar combination/source definition still needs to be supplied and formalized. |
| 17 | Options analytics: Greeks, implied volatility and skew | Evaluate option-chain-derived risk/volatility variables alongside underlying price behaviour. | Historical option chains and underlying data | Not implemented; requires a separate options dataset and valuation assumptions, not spot OHLC alone. |
| 18 | Ichimoku Kinko Hyo | Use Tenkan/Kijun, cloud and their time alignment to describe trend and possible signal conditions. | OHLC | Implemented independently with standard 9/26/52 periods and cloud alignment; unvalidated. |
| 19 | ADX / Bollinger Bands filters | Use Wilder ADX/+DI/-DI for trend-strength context and Bollinger Bands for volatility/breakout context; test combinations separately. | OHLC | ADX, Bollinger calculations and an Ichimoku+ADX filter implemented; unvalidated. |
| 20 | Round-number levels / double-zero levels | Study price behaviour around instrument-specific round-number increments. | OHLC plus instrument tick-size/scale metadata | Not implemented; scale and tolerance must be instrument-specific. |
| 21 | London-session false-move setup | Test a defined early-session move and subsequent reversal/failure within a documented FX session window. | FX OHLC plus timezone/session calendar | Not implemented; session, daylight-saving and false-move rules needed. |
| 22 | Digit-distribution research | Study tick last-digit frequencies and related distribution hypotheses as a separate statistical experiment. | Tick stream and well-defined sampling process | Researched separately in TickLab; not a conventional OHLC price strategy and must remain separately reported. |
| 23 | Deriv Rise/Fall contract mechanics | Study the outcome mechanics and historical behaviour of Rise/Fall contracts under explicit contract definitions. | Historical price/tick observations and contract specification | Specialist research topic; not a conventional OHLC strategy and not pooled into cross-asset price-strategy rankings. |

### Implemented central-repository strategy components

- **Moving-average crossover:** baseline strategy used for engine testing; not evidence of an edge.
- **Hanging Man confirmation:** lower shadow at least 2× body, upper shadow no more than 0.3× body, body lower edge in upper 40% of candle range; confirmation requires the next completed candle to close below the candidate candle's low.
- **Ichimoku:** Tenkan/Kijun midpoint calculations and Senkou cloud values aligned to the cloud visible at the current candle (default 26-bar displacement); independent signal requires a Tenkan/Kijun cross and close beyond the cloud.
- **ADX:** Wilder-smoothed ADX and directional indicators; Ichimoku+ADX filter suppresses signals until warm-up completes and threshold is met.
- **Bollinger Bands:** rolling population-standard-deviation bands; breakout signal requires a completed close outside the band.
- **Structure-break proxy:** close beyond the previous N-candle high/low, excluding the current candle. This is only a rolling-range BOS-style proxy, not a complete ICT/SMC model.

## 4. Asset coverage and compatibility rules

### Forex
Candidate instruments include EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, NZD/USD and USD/CAD. Document provider, timezone, session calendar, spread and rollover assumptions. Spot FX has no single centralized traded-volume tape; tick volume is a different measure.

### Stocks/equities
Use adjusted historical prices where appropriate, exchange calendars, delisting/survivorship-aware data and documented corporate-action treatment. Volume may represent exchange-reported traded volume depending on the source. Options methods need historical option-chain data.

### Gold and silver
Track XAU/USD and XAG/USD or explicitly named exchange instruments. Document the provider, contract/spot representation, timezone, trading hours and costs. Do not assume all feeds are interchangeable.

### Synthetic indices
Use only documented provider history and instrument-specific assumptions. Do not apply conventional macro/session or centralized-volume assumptions automatically. Keep digit-distribution and contract-outcome research separate from OHLC price-strategy results.

Do not force every method onto every asset. A strategy is eligible only when its data requirements and market assumptions are satisfied.

## 5. Central backtester architecture

Key source modules:
- `models.py`: candle, strategy and result structures.
- `engine.py`: deterministic next-bar-open simulation.
- `strategies.py`: implemented research strategies and indicator calculations.
- `data.py`: normalized CSV candle loading.
- `deriv.py`: Deriv historical candle request builder/response normalizer; no transport connection.
- `quality.py`: non-destructive data-quality audit.
- `registry.py`: dataset provenance and licence metadata.
- `pipeline.py`: local CSV ingestion, audit report, hashing and registry update.
- `ranking.py`: provisional eligibility and sorting utilities.
- `validation.py`: chronological walk-forward validation.
- `integrations.py`: read-only CSV adapters for Market Multipliers Analyzer and TickLab.

### Simulation timing assumptions
- Signals use completed candle i.
- A signal is applied at the open of candle i+1.
- The measured holding interval is open of i+1 to open of i+2, including the intervening candle movement and gap into the next open.
- The final candle cannot create a complete holding interval.
- Costs are charged on changes in exposure using a configurable basis-point estimate. This is not a broker-specific fill model.
- OHLC-only data cannot resolve the order of intrabar stop/target touches.

## 6. Data and specialist integrations

The central pipeline accepts normalized CSV candle data with timestamp/open/high/low/close and optional volume. Timestamps must be timezone-aware and candles chronologically ordered. Quality auditing flags issues without silently repairing the source data.

The Deriv module builds/normalizes historical candle request/response structures for supported granularities. It does not itself fetch data from the network.

Read-only specialist adapters:
- Market Multipliers Analyzer export: `market,strategy,time_utc,direction,entry,net_usd`.
- TickLab virtual journal export: `time,market,prediction,side,barrier,stake,settle_digit,result,balance`.

Adapter tests use controlled synthetic CSV examples. Actual user-exported files have not yet been imported and verified. TickLab observations are not price returns; the adapter does not infer P&L from balance snapshots.

## 7. Validation and ranking requirements

Before publishing any comparison, record:
- Repository commit and strategy version.
- Market, provider/venue, instrument, timeframe and date range.
- Timezone and candle construction.
- Data source, retrieval date, missing bars, corporate actions and licence.
- Strategy rules and parameters.
- Spread, slippage, commissions and other costs.
- Separate development, validation and untouched out-of-sample periods.

Report sample count, total/annualized return where meaningful, volatility, Sharpe assumptions, maximum drawdown, win-period rate, exposure changes and pre-/post-cost results. Use walk-forward tests, parameter sensitivity, regime/timeframe checks and uncertainty analysis.

Do not rank on in-sample return alone. Keep rankings separate by asset class/instrument and by compatible measurement type. Current ranking utilities are provisional; no robust multi-asset performance ranking is established until real datasets are ingested and validated.

## 8. Research materials and leads collected

- Robert Fischer and Jens Fischer, *Candlesticks, Fibonacci, and Chart Pattern Trading Tools*.
- Abe Cofnas, *The Forex Trading Course*, 2nd edition, Wiley, 2015.
- Tutorials Point, *Forex Trading*.
- Anna Coulling, *A Complete Guide to Volume Price Analysis*.
- Kathy Lien, *Day Trading and Swing Trading the Currency Market*.
- YouTube course playlist referred to in project notes as “Alchemist snr (full course)” (12 MSNR lessons; not yet fully extracted into formal rules).
- A short “HF AI Bot” MT5 demonstration (43 seconds) used as a reference for understanding software architecture and signal/position lifecycle, not as evidence of performance or a source of verified trading rules.
- SMC PRO / V6 screenshot fields noted in research: Bias, HTF Bias, BOS, CHoCH, Liquidity, OB, FVG, Premium/Discount, Session, ATR, Volatility and Buy Score. Their formulas are unknown and must not be guessed.
- free-for.dev: a directory of developer tools/services with free tiers; listings are leads only and current terms must be checked.

## 9. Current completion status

### Present in the repositories
- Central deterministic OHLC engine and core data models.
- CSV loading, quality audit, dataset registry and local ingestion pipeline.
- Deriv historical candle request/response normalization.
- Provisional ranking utilities and walk-forward validation.
- A subset of coded strategies/indicators listed above.
- 23-item strategy inventory.
- Read-only import adapters for the two specialist repositories.
- Automated unit tests, including adapter tests.

### Not yet complete / not yet evidenced
- The remaining strategy definitions and implementations.
- A fully specified bar-chart combination method.
- Full ICT/SMC components such as swing-based BOS/CHoCH, order blocks, FVG and liquidity-sweep rules.
- Actual historical datasets for the requested FX, stock, gold, silver and synthetic-index universe.
- Verified multi-asset backtests and defensible cross-market rankings.
- Import and verification of actual Analyzer/TickLab exports.
- Complete extraction of all lessons and source materials into testable, cited rules.
- Robustness studies and final research report based on real out-of-sample results.

The latest recorded CI milestone in the project notes was GitHub Actions run #55, which passed 63 automated unit tests. That validates tested software behaviour only; it does not validate strategy performance. Check the live Actions page for the current state.

## 10. Useful repository entry points

- Main repository: https://github.com/teokush/-market-strategy-backtester
- Strategy catalogue: https://github.com/teokush/-market-strategy-backtester/blob/main/docs/STRATEGY_CATALOG.md
- Master project index: https://github.com/teokush/-market-strategy-backtester/blob/main/docs/PROJECT_MASTER_INDEX.md
- Validation protocol: https://github.com/teokush/-market-strategy-backtester/blob/main/docs/VALIDATION_PROTOCOL.md
- Specialist integrations: https://github.com/teokush/-market-strategy-backtester/blob/main/docs/SPECIALIST_INTEGRATIONS.md
- Source code: https://github.com/teokush/-market-strategy-backtester/tree/main/src/market_backtester
- Tests: https://github.com/teokush/-market-strategy-backtester/tree/main/tests
- GitHub Actions: https://github.com/teokush/-market-strategy-backtester/actions
- Market Multipliers Analyzer: https://github.com/teokush/market-multiplier-analyzer
- Analyzer website: https://teokush.github.io/market-multiplier-analyzer/
- TickLab: https://github.com/teokush/ticklab
