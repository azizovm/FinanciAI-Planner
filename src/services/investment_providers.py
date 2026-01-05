import yfinance as yf
import numpy as np
import math
from src.services.investment_analysis import classify_risk


TRADING_DAYS = 252


class YahooFinanceProvider:
    def fetch(self, tickers, years):
        results = []

        for ticker in tickers:
            data = yf.download(
                ticker,
                period=f"{years}y",
                auto_adjust=True,
                progress=False
            )

            if data is None or data.empty:
                raise ValueError(f"No data returned for ticker {ticker}")

            if "Close" not in data.columns:
                raise ValueError(f"No Close column for ticker {ticker}")

            prices = data["Close"].dropna()

            if prices.empty:
                raise ValueError(f"No valid closing prices for {ticker}")

            log_returns = np.log(prices).diff().dropna()

            annual_return = float((prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1)
            volatility = float(log_returns.std() * np.sqrt(252))

            results.append({
                "id": f"yahoo:{ticker}",
                "type": "ETF",
                "name": ticker,
                "currency": "USD",
                "expected_return": float(annual_return),
                "volatility": float(volatility),
                "risk_level": classify_risk(volatility),
                "horizon_years": years,
                "data_source": "Yahoo Finance"
            })

        return results


class SavingsProvider:
    def fetch(self):
        return [
            {
                "id": "savings:usd",
                "type": "Savings",
                "name": "High Yield Savings (Illustrative)",
                "currency": "USD",
                "expected_return": 0.03,
                "volatility": 0.001,
                "risk_level": "low",
                "horizon_years": 1,
                "data_source": "Mock Bank API"
            }
        ]
