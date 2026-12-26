# Robert Carver–Inspired Algo Trading System | Python
## Brief Description / Motivation
This project uses AI-assisted Python code to explore rule-based forecasts inspired by Robert Carver's *Systematic Trading*. It evaluates individual rules and a weighted combination on daily SPY, GDX and TLT data. The combined script uses fixed weights from `forecastWeights.py` and a multiplier of 1.73.

Each forecast is scaled using only observations through that date. The backtests apply it to the next day's return, then use bootstrap resampling to estimate Sharpe ratios. These are historical estimates, not live trading results.

---

## Technologies / Tools Used
- **Python**  
- **Python Libraries:**  
  - `yfinance` → Market data  
  - `pandas` → Data manipulation  
  - `numpy` → Numerical calculations  
  - `resample` (`sklearn.utils`) → Bootstrapping

---

## Getting Started / Usage
Run either backtest from the repository root. Each downloads its own data from Yahoo Finance.

```bash
python -m pip install yfinance pandas numpy scikit-learn
python boostrappingSeperateRules.py  # Individual rules
python bootstrapCombinedRules.py    # Weighted forecasts
python -m unittest -v               # Offline regression tests
```

## Results / Performance
These screenshots predate the look-ahead fix. Run the scripts for updated estimates. Bootstrap results vary between runs.

![Historical combined forecast](Combined%20Forecast.jpg)

![Historical individual rule results](Rules%20SR.jpg)

## References/Links
[Systematic Trading by Robert Carver](https://www.amazon.ca/Systematic-Trading-designing-trading-investing/dp/0857194453)
