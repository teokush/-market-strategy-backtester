# Running a Historical Strategy Comparison

Install the package and run the test suite:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Prepare a timezone-aware CSV with columns `timestamp,open,high,low,close` and optional `volume`. Then run:

```bash
market-research candles.csv --market EURUSD --timeframe 1H \
  --strategies ma ichimoku bollinger --initial-train-bars 500 \
  --test-bars 100 --warmup-bars 100 --cost-bps 2 \
  --minimum-observations 300 --minimum-folds 3 \
  --output eurusd-research.json
```

The JSON report records the source filename, SHA-256, row count, date coverage, candle-quality audit, assumptions, fold-level and combined out-of-sample summaries, ranking eligibility and reasons. The optional expected-interval setting flags cadence gaps for review; it does not fill or repair bars. Run each instrument/timeframe separately. Never compare scores across unlike markets or timeframes.

This is an educational historical research utility. It has no broker connection, live signals or order execution.
