"""Offline checks for look-ahead bias and standalone backtests."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import numpy as np
import pandas as pd

import bootstrapCombinedRules as combined
import boostrappingSeperateRules as separate
from forecastWeights import forecast_weights
from tradingRules import rules, tickers


def sample_bars():
    rng = np.random.default_rng(7)
    close = pd.Series(100 + rng.normal(size=300).cumsum())
    volume = pd.Series(rng.integers(100, 500, size=300), dtype=float)
    return pd.DataFrame({"Close": close, "High": close + 1,
                         "Low": close - 1, "Volume": volume})


class ForecastTests(unittest.TestCase):
    def test_appending_data_does_not_rewrite_history(self):
        bars = sample_bars()
        bars.loc[0, "Volume"] = np.nan
        bars.loc[12, "High"] = np.nan
        for forecast in [r.forecast for r in rules] + [combined.combined_forecast]:
            full = forecast(*[bars[c] for c in bars])
            for n in (12, 150):
                with self.subTest(rule=forecast, rows=n):
                    earlier = forecast(*[bars[c].iloc[:n] for c in bars])
                    pd.testing.assert_series_equal(earlier, full.iloc[:n])

    def test_unique_rule_names_and_weights(self):
        names = [r.name for r in rules]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(set(forecast_weights).issubset(names))

    def test_both_scripts_run_independently(self):
        data = pd.concat({ticker: sample_bars() for ticker in tickers}, axis=1).swaplevel(axis=1)
        for module, title in [(separate, "Full Sharpe Ratio Table"),
                              (combined, "Combined Forecast Sharpe Ratios")]:
            output = io.StringIO()
            with patch("tradingRules.yf.download", return_value=data) as download:
                with redirect_stdout(output):
                    module.main()
            download.assert_called_once()
            self.assertIn(title, output.getvalue())
            for ticker in tickers:
                self.assertIn(ticker, output.getvalue())


if __name__ == "__main__":
    unittest.main()
