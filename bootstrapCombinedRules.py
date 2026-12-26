import numpy as np
import pandas as pd

from forecastWeights import forecast_weights
from tradingRules import load_data, rules


# === Robust Sharpe that always returns a dictionary ===
def bootstrap_sharpe_dict(forecast, returns, n_samples=1000):
    forecast = forecast.shift(1).dropna()
    pnl = (forecast * returns).dropna()

    sr_list = []
    for _ in range(n_samples):
        sample = pnl.sample(frac=1, replace=True)
        if sample.std() != 0:
            daily_sr = sample.mean() / sample.std()
            sr_list.append(daily_sr * np.sqrt(252))
    if len(sr_list) == 0:
        return {
            "mean_sharpe": np.nan,
            "std_sharpe": np.nan,
            "5%_quantile": np.nan,
            "95%_quantile": np.nan
        }
    return {
        "mean_sharpe": np.mean(sr_list),
        "std_sharpe": np.std(sr_list),
        "5%_quantile": np.percentile(sr_list, 5),
        "95%_quantile": np.percentile(sr_list, 95)
    }

def combined_forecast(prices, high, low, volume):
    forecasts = {rule.name: rule.forecast(prices, high, low, volume) for rule in rules}
    combined = pd.Series(0.0, index=prices.index)
    for name, weight in forecast_weights.items():
        combined = combined.add(weight * forecasts[name], fill_value=0)
    return combined * 1.73


def main():
    combined_results = []
    for ticker, prices, high, low, volume in load_data():
        returns = prices.pct_change().dropna()
        forecast = combined_forecast(prices, high, low, volume)
        common = forecast.index.intersection(returns.index)
        if common.empty:
            continue
        stats = bootstrap_sharpe_dict(forecast.loc[common], returns.loc[common])
        combined_results.append({"Asset": ticker, **stats})

    if not combined_results:
        raise ValueError("No overlapping forecasts and returns.")
    df_combined = pd.DataFrame(combined_results).sort_values(by="mean_sharpe", ascending=False)
    print("\n=== Combined Forecast Sharpe Ratios ===\n")
    print(df_combined)


if __name__ == "__main__":
    main()
