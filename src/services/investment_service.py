from src.services.investment_providers import YahooFinanceProvider, SavingsProvider


class InvestmentService:
    def __init__(self):
        self.market = YahooFinanceProvider()
        self.savings = SavingsProvider()

    def get_investments(self, tickers, years, include_savings):
        investments = self.market.fetch(tickers, years)
        if include_savings:
            investments += self.savings.fetch()
        return investments
