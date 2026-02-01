import yfinance as yf
import numpy as np
import math
from typing import List
from src.services.investment_analysis import classify_risk


TRADING_DAYS = 252


class YahooFinanceProvider:
    def fetch(self, tickers, years):
        results = []
        
        for ticker in tickers:
            try:
                # Try to fetch data (will timeout naturally or use fallback)
                data = yf.download(
                    ticker,
                    period=f"{years}y",
                    auto_adjust=True,
                    progress=False
                )

                if data is None or data.empty:
                    # Use fallback data if network fails
                    print(f"Warning: No data for {ticker}, using fallback")
                    results.append(self._get_fallback_investment(ticker, years))
                    continue

                if "Close" not in data.columns:
                    print(f"Warning: No Close column for {ticker}, using fallback")
                    results.append(self._get_fallback_investment(ticker, years))
                    continue

                prices = data["Close"].dropna()

                if prices.empty:
                    print(f"Warning: No valid prices for {ticker}, using fallback")
                    results.append(self._get_fallback_investment(ticker, years))
                    continue

                log_returns = np.log(prices).diff().dropna()

                annual_return = ((prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1).item()
                volatility = (log_returns.std() * np.sqrt(252)).item()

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
            except Exception as e:
                # If any error occurs, use fallback data
                print(f"Warning: Error fetching {ticker}: {e}. Using fallback data.")
                results.append(self._get_fallback_investment(ticker, years))
        
        # If no results at all, provide at least one fallback
        if not results:
            print("Warning: No investment data available, using fallback")
            results.append(self._get_fallback_investment("SPY", years))

        return results
    
    def _get_fallback_investment(self, ticker: str, years: int):
        """Fallback investment data when network/API fails."""
        # Provide reasonable default values based on ticker type
        ticker_lower = ticker.upper()
        
        # Default values for common ETFs
        defaults = {
            "SPY": {"return": 0.10, "volatility": 0.15, "risk": "medium"},
            "QQQ": {"return": 0.12, "volatility": 0.18, "risk": "high"},
            "AAPL": {"return": 0.14, "volatility": 0.22, "risk": "high"},
            "MSFT": {"return": 0.13, "volatility": 0.20, "risk": "high"},
        }
        
        fallback = defaults.get(ticker_lower, {"return": 0.11, "volatility": 0.16, "risk": "medium"})
        
        return {
            "id": f"fallback:{ticker}",
            "type": "ETF",
            "name": f"{ticker} (Estimated)",
            "currency": "USD",
            "expected_return": fallback["return"],
            "volatility": fallback["volatility"],
            "risk_level": fallback["risk"],
            "horizon_years": years,
            "data_source": "Fallback (Network unavailable)"
        }

    def fetch_latest_prices(self, tickers):
        """
        Returns dict: { "AAPL": 187.12, "SPY": 485.33, ... }
        Uses yfinance download for 5d and picks last Close.
        """
        out = {}
        for t in tickers:
            try:
                data = yf.download(t, period="5d", auto_adjust=True, progress=False)
                if data is None or data.empty or "Close" not in data.columns:
                    continue
                close = data["Close"].dropna()
                if close.empty:
                    continue
                out[t.upper().strip()] = close.iloc[-1].item()
            except Exception:
                continue
        return out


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
