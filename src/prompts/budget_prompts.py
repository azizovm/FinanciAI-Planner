"""
Prompts for budget analysis and recommendations.
"""

from src.services.budget_service import BudgetData


def build_budget_analysis_prompt(analysis: dict, goal: str = None) -> str:
    """
    Build a user prompt for the LLM to generate budget recommendations.
    
    Args:
        analysis: Output from BudgetAnalyzer.analyze()
        goal: Optional saving goal
    
    Returns:
        Formatted prompt for the LLM
    """
    income = analysis['monthly_income']
    total_expenses = analysis['total_expenses']
    spending_pct = analysis['spending_percentage']
    available = analysis['available_for_savings']
    savings_rate = analysis['savings_rate']
    
    categories_text = "\n".join([
        f"  - {cat['name']}: €{cat['amount']:.2f} ({cat['percentage']:.1f}%)"
        for cat in analysis['categories']
    ])
    
    prompt = f"""
Analyze this budget and provide personalized recommendations:

INCOME & SPENDING:
  Monthly Income: €{income:.2f}
  Total Expenses: €{total_expenses:.2f}
  Spending Rate: {spending_pct:.1f}%
  Available for Savings: €{available:.2f}
  Potential Savings Rate: {savings_rate:.1f}%

EXPENSE BREAKDOWN:
{categories_text}

GOAL:
  {analysis.get('saving_goal', 'Not specified')}

Please provide:
1. A brief assessment of their financial health
2. Key optimization opportunities (which categories could be reduced)
3. A specific savings plan to reach their goal
4. Investment recommendations based on their savings rate and risk preference ({analysis.get('risk_preference', 'not specified')})
5. Timeline estimate to achieve their goal

Keep the tone encouraging and practical. Focus on achievable changes.
"""
    return prompt
