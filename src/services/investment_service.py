from src.services.investment_providers import YahooFinanceProvider, SavingsProvider


class InvestmentService:
    def __init__(self):
        self.market = YahooFinanceProvider()
        self.savings = SavingsProvider()

    def get_investments(self, tickers, years, include_savings):
        try:
            investments = self.market.fetch(tickers, years)
            if include_savings:
                investments += self.savings.fetch()
            return investments
        except Exception as e:
            # If everything fails, return at least savings account option
            print(f"Warning: Investment service error: {e}")
            if include_savings:
                return self.savings.fetch()
            # Return minimal fallback
            return [{
                "id": "fallback:default",
                "type": "ETF",
                "name": "Market Index (Estimated)",
                "currency": "USD",
                "expected_return": 0.10,
                "volatility": 0.15,
                "risk_level": "medium",
                "horizon_years": years,
                "data_source": "Fallback"
            }]
