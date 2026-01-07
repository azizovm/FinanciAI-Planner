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
        insights = []

        # Spending percentage insight
        if spending_percentage <= 50:
            insights.append("✓ Excellent spending discipline—well below 50% of income")
        elif spending_percentage <= 70:
            insights.append("→ Moderate spending—about right for a balanced budget")
        else:
            insights.append("⚠ High spending—over 70% of income, consider optimizing")

        # Savings rate insight
        if available_for_savings > 0:
            insights.append(f"✓ Can save €{available_for_savings:.0f}/month ({(available_for_savings/budget.monthly_income)*100:.0f}% savings rate)")
        else:
            insights.append("⚠ Expenses exceed income—budget needs adjustment")

        # Identify largest expense
        if categories:
            largest = max(categories, key=lambda x: x['amount'])
            if largest['percentage'] > 25:
                insights.append(f"📌 Largest expense: {largest['name']} (€{largest['amount']:.0f}, {largest['percentage']:.0f}%)")

        # Goal-based insight
        if budget.saving_goal:
            insights.append(f"🎯 Goal: {budget.saving_goal}")
            if available_for_savings > 0:
                insights.append(f"   With €{available_for_savings:.0f}/month savings, you're on track")

        return insights
