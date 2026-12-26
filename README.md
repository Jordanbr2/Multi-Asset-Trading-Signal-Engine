# Multi-Asset Trading Signal Engine

Inspired by Robert Carver’s book *Systematic Trading*, this Python engine generates and combines trading signals across three ETFs.

**50 rule configurations · 3 ETFs · 1,000 bootstrap resamples per evaluation**

For each ETF (SPY, GDX and TLT), the engine uses **bootstrapping** to estimate how annualized Sharpe ratios vary across resamples for both individual rules and a weighted combination of signals.

[Forecast engine](tradingRules.py) · [Bootstrap implementation](bootstrapCombinedRules.py#L9-L31) · [Time-series tests](test_forecasts.py#L25-L34) · [Run locally](#run-locally)

## Engineering highlights

- **Reusable forecasting interface.** A shared [`ForecastRule` base class](tradingRules.py#L23-L36) gives 13 rule families a common `forecast()` method. Trend, mean reversion, breakout and volume rules share the same scaling logic: divide by the expanding mean of absolute signal values, multiply by 10 and clip to ±20.
- **150 rule–asset comparisons.** The [individual backtest](boostrappingSeperateRules.py) evaluates all 50 configurations on each ETF, then ranks them by average bootstrapped Sharpe ratio across the three assets.
- **Weighted forecasts.** The [combined backtest](bootstrapCombinedRules.py#L33-L38) aligns signals by date and blends 46 configurations using [fixed weights](forecastWeights.py). It summarizes the distribution of Sharpe estimates for each ETF.
- **Look-ahead bias checks.** An [offline regression test](test_forecasts.py#L25-L34) runs every rule and the combined forecast on 12, 150 and 300 synthetic observations. It checks that appending future rows leaves the earlier forecasts unchanged, including when the input has missing values.

## How the bootstrap works

Both backtests [shift the forecast by one trading day](tradingRules.py#L320-L330) so that today’s signal is evaluated against tomorrow’s return. The combined backtest then:

1. Samples the resulting daily outcomes **with replacement**, keeping the original sample size.
2. Calculates the annualized Sharpe ratio for each sample: `mean / standard deviation × √252`.
3. Summarizes the estimates with their mean, standard deviation and 5th and 95th percentiles.

**Example output:** In one historical run on SPY, the combined forecast had a mean Sharpe estimate of **0.50**. The middle 90% of bootstrap estimates ranged from **0.09 to 0.89**.

## Run locally

Use Python 3.12. The three tests run offline with synthetic data. Each backtest fetches daily prices starting in 2010.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install yfinance==1.9.0 pandas==2.3.3 numpy==2.2.6 scikit-learn==1.10.0
python -m unittest -v
python bootstrapCombinedRules.py
python boostrappingSeperateRules.py
```

On Windows PowerShell, replace the `source` line with `.venv\Scripts\Activate.ps1`.

*Developed with AI assistance.*
