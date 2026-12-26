# Systematic Trading Research in Python

This Python backtester compares **50 rule configurations** across three ETFs (SPY, GDX and TLT) and evaluates a weighted forecast for each ETF. The individual backtest produces 150 rule–asset comparisons. The design draws on Robert Carver’s *Systematic Trading*.

[Forecast rules](tradingRules.py) · [Individual backtest](boostrappingSeperateRules.py) · [Combined backtest](bootstrapCombinedRules.py) · [Tests](test_forecasts.py)

## How do you know a forecast hasn’t seen the future?

A forecast for day 150 should be identical whether the dataset ends on day 150 or day 300. An earlier version scaled each signal using the average magnitude over the entire dataset. Adding later prices could therefore change earlier forecasts.

The [normalization code](tradingRules.py#L28-L32) now uses an expanding mean, and missing observations are never filled from future dates. The [regression test](test_forecasts.py#L25-L34) compares the first 12 and 150 rows of a synthetic dataset against a full 300-row run for every rule and the combined forecast.

## Run locally

From the repository root, use Python 3.12. The tests run offline after installation. Each backtest independently downloads daily data from Yahoo Finance starting in 2010.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install yfinance==1.9.0 pandas==2.3.3 numpy==2.2.6 scikit-learn==1.10.0
python -m unittest -v
python bootstrapCombinedRules.py
python boostrappingSeperateRules.py
```

On Windows PowerShell, use `.venv\Scripts\Activate.ps1` instead of the `source` command. The individual backtest takes longer because it resamples each rule–asset pair separately.

## From prices to results

| Stage | Implementation |
| --- | --- |
| Generate signals | [Rule classes](tradingRules.py#L23-L38) share a `forecast()` interface. The [rule list](tradingRules.py#L333-L374) includes trend, mean reversion, breakout and volume signals. |
| Combine forecasts | The [weighted forecast](bootstrapCombinedRules.py#L33-L38) uses 46 of the 50 configurations. Only the 30-day Bollinger reentry variant has a [weight](forecastWeights.py); the other four are evaluated individually. |
| Align dates | Both backtests shift forecasts by one trading day before multiplying them by daily returns. A forecast from today is evaluated on tomorrow’s return. |
| Estimate uncertainty | The [combined backtest](bootstrapCombinedRules.py#L9-L31) resamples daily outcomes 1,000 times and reports the mean, standard deviation and 5th and 95th percentiles of annualized Sharpe estimates. |

## What the outputs mean

The combined script reports each ETF separately, not a three-asset portfolio. It uses fixed weights and a 1.73 multiplier. The [correlation example](averageCorrelation.py) and [diversification helper](diversificationMultiplier.py) are separate experiments, not inputs to the backtest.

The simulation omits transaction costs and does not establish out-of-sample performance. Bootstrap samples are random, so estimates vary between runs. The [individual](Rules%20SR.jpg) and [combined](Combined%20Forecast.jpg) screenshots predate the look-ahead fix.

Developed with AI assistance.
