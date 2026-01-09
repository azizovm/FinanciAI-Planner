"""
Budget analysis service for personal finance planning.
Analyzes income, expenses, and savings goals.
"""

from typing import Optional, List, Dict, Any, Union
from dataclasses import dataclass


@dataclass
class ExpenseCategory:
    name: str
    amount: float
    percentage: Optional[float] = None


@dataclass
class BudgetData:
    monthly_income: float
    expenses: List[ExpenseCategory]
    # Allow saving_goal to be either a descriptive string or a numeric monthly goal
    saving_goal: Optional[Union[str, float]] = None
    current_savings: float = 0
    risk_preference: Optional[str] = None


class BudgetAnalyzer:
    """Analyzes budget data and provides recommendations."""

    def analyze(self, budget: BudgetData) -> Dict[str, Any]:
        """
        Analyze budget and return key metrics.
        
        Returns:
            Dictionary with:
            - total_expenses: sum of all expenses
            - spending_percentage: % of income spent
            - available_for_savings: income - expenses
            - savings_rate: % of income that could be saved
            - categories: list of expense categories with percentages
            - insights: key findings
        """
        total_expenses = sum(exp.amount for exp in budget.expenses)
        spending_percentage = (total_expenses / budget.monthly_income) * 100
        available_for_savings = budget.monthly_income - total_expenses
        savings_rate = (available_for_savings / budget.monthly_income) * 100

        # Calculate percentages for each category
        categories_with_pct = []
        for exp in budget.expenses:
            pct = (exp.amount / budget.monthly_income) * 100
            categories_with_pct.append({
                "name": exp.name,
                "amount": exp.amount,
                "percentage": pct
            })

        # Generate insights
        insights = self._generate_insights(
            budget, total_expenses, spending_percentage, available_for_savings, categories_with_pct
        )

        return {
            "monthly_income": budget.monthly_income,
            "total_expenses": total_expenses,
            "spending_percentage": spending_percentage,
            "available_for_savings": available_for_savings,
            "savings_rate": savings_rate,
            "categories": categories_with_pct,
            "saving_goal": budget.saving_goal,
            "current_savings": budget.current_savings,
            "insights": insights,
            "risk_preference": budget.risk_preference
        }

    def _generate_insights(self, budget: BudgetData, total_expenses: float, 
                          spending_percentage: float, available_for_savings: float,
                          categories: List[Dict[str, Any]]) -> List[str]:
        """Generate key insights about the budget."""
        insights: List[str] = []

        # Basic budget insights (observational, educational)
        pct = spending_percentage
        insights.append(f"Observation: total expenses are {total_expenses:.2f}, which is {pct:.1f}% of monthly income.")
        if pct <= 50:
            insights.append("Context: This level of expenses is generally considered low relative to income and typically allows greater capacity to accumulate reserves.")
        elif pct <= 70:
            insights.append("Context: This level of expenses is generally considered moderate relative to income and is common for balanced budgets.")
        else:
            insights.append("Context: This level of expenses is generally considered high relative to income and may limit the ability to build reserves.")

        # Savings rate explanation (general financial-literacy terms)
        if budget.monthly_income and budget.monthly_income > 0:
            savings_rate = (available_for_savings / budget.monthly_income) * 100
        else:
            savings_rate = 0.0

        insights.append(f"Observation: available for saving or discretionary use is {available_for_savings:.2f} ({savings_rate:.1f}% of income).")
        insights.append("Explanation: The savings rate is the portion of income that remains after expenses; it reflects how much can be set aside for reserves or future goals.")

        # Flag unusually high or low values as observations
        if savings_rate < 5:
            insights.append("Observation: The savings rate is low compared with typical benchmarks; this often indicates limited spare cashflow.")
        if savings_rate > 50:
            insights.append("Observation: The savings rate is high compared with typical budgets; this can indicate strong prioritization of saving or unusually low spending.")

        # Savings interpretation: typical indications and trade-offs
        insights.append("Savings interpretation: High savings rates typically indicate greater capacity to build financial buffers or fund future goals, while low savings rates typically indicate tighter cashflow and less buffer for unexpected expenses.")
        insights.append("Trade-offs: Higher savings rates can improve long-term sustainability but may reduce short-term flexibility; lower savings rates can allow more short-term flexibility but may reduce resilience to shocks.")

        # Largest expense observation
        if categories:
            largest = max(categories, key=lambda x: x['amount'])
            insights.append(f"Observation: largest expense category is {largest['name']} ({largest['percentage']:.1f}% of income).")

        # Investment overview (educational, non-prescriptive)
        insights.append("Investment overview (educational):")
        # Savings accounts
        insights.append("- Savings accounts — Risk level: Low. Typical return: Low and relatively stable (qualitative). Liquidity: High; funds are generally readily accessible. Risk-preference context: Often aligns with low risk preferences focused on capital preservation.")
        # Bonds
        insights.append("- Bonds — Risk level: Low to Medium depending on issuer and duration. Typical return: Generally moderate and more stable than equities (qualitative). Liquidity: Varies; government bonds are often liquid, some corporate bonds less so. Risk-preference context: May suit conservative to moderate risk preferences.")
        # ETFs
        insights.append("- ETFs — Risk level: Varies (low to high depending on underlying assets). Typical return: Varies with market exposure; can track broad indices for diversified exposure (qualitative). Liquidity: Generally high for widely traded ETFs. Risk-preference context: Used across a range of risk preferences for diversified market exposure.")
        # Stocks
        insights.append("- Stocks — Risk level: Medium to High. Typical return: Potentially higher over long horizons but more variable (qualitative). Liquidity: Often high for publicly traded stocks, though individual liquidity can vary. Risk-preference context: More aligned with medium to high risk preferences that accept volatility for potential growth.")

        # If user provided a risk preference, adjust explanation tone only
        rp = (budget.risk_preference or "").lower() if budget.risk_preference else None
        if rp in ("low", "medium", "high"):
            tone_map = {
                "low": "Tone: conservative — descriptions emphasize capital preservation and lower volatility.",
                "medium": "Tone: balanced — descriptions emphasize trade-offs between growth and stability.",
                "high": "Tone: growth-oriented — descriptions acknowledge higher volatility and potential for larger swings."
            }
            insights.append(tone_map.get(rp, "Tone: neutral."))

        # General note on how risk tolerance affects trade-offs (educational)
        insights.append("Context: Risk tolerance generally influences the trade-off between potential return and volatility; higher tolerance typically accepts more variability for higher long-term growth potential, while lower tolerance typically prioritizes stability and capital preservation.")

        # Reliability / input checks (observational)
        problems: List[str] = []
        if budget.monthly_income <= 0:
            problems.append("monthly income is non-positive")
        if any(exp['amount'] < 0 for exp in categories):
            problems.append("one or more expense amounts are negative")
        if total_expenses < 0:
            problems.append("total expenses are negative")
        if problems:
            insights.append(f"Input observation: The provided data contains unusual values ({'; '.join(problems)}). Consider reviewing the inputs for completeness and accuracy.")

        # Educational disclaimer (required)
        insights.append("This information is for educational purposes only and does not constitute financial advice.")

        return insights
