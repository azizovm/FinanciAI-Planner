import json

from src.services.investment_providers import YahooFinanceProvider, SavingsProvider
from src.services.llm_interface import LLMInterface


class InvestmentService:
    def __init__(self):
        self.market = YahooFinanceProvider()
        self.savings = SavingsProvider()
        self.llm = LLMInterface()

    async def explain_comparison(self, comparison_data: dict, user_preferences: dict):
        """
        Sends the math results to the LLM and asks for an explanation.
        """
        # Prepare the prompt
        risk = user_preferences.get("risk_preference", "General")

        prompt = f"""
        You are a financial analyst. I have just run a mathematical comparison of these assets: {user_preferences.get('tickers')}.

        The Math Results are:
        {json.dumps(comparison_data, indent=2)}

        Please write a short, 2-paragraph explanation for a user with '{risk}' risk tolerance. 
        Focus on which option has the best risk-to-reward ratio based on the 'sharpe_ratio' or 'volatility'.

        Important: Do not format as JSON. Just write plain text.
        """

        # ✅ FIX 2: Use get_response (Text) not get_structured_response (JSON)
        # We want a paragraph explanation, not a database object.
        ai_response = self.llm.get_response(prompt)

        return {
            "explanation": ai_response,
            "disclaimer": "AI-generated explanation. Not financial advice."
        }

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
