"""
Prompts for budget analysis and recommendations.

These prompts are designed to:
1. Bind LLM to only use provided backend data
2. Prevent personalized financial advice
3. Ensure educational-only tone
4. Provide general budgeting guidance, not prescriptions
"""

from typing import Dict, Any, Optional
from src.services.budget_service import BudgetData


def build_budget_analysis_prompt(analysis: Dict[str, Any], goal: Optional[str] = None) -> str:
    """
    Build a user prompt for the LLM to generate educational budget guidance.
    
    Args:
        analysis: Output from BudgetAnalyzer.analyze() (contains all calculated metrics)
        goal: Optional saving goal (also in analysis, but kept for backward compatibility)
    
    Returns:
        Formatted prompt for the LLM with explicit data binding
    """
    # Extract data explicitly (data binding)
    income = analysis['monthly_income']
    total_expenses = analysis['total_expenses']
    spending_pct = analysis['spending_percentage']
    available = analysis['available_for_savings']
    savings_rate = analysis['savings_rate']
    
    categories_text = "\n".join([
        f"  - {cat['name']}: €{cat['amount']:.2f} ({cat['percentage']:.1f}% of income)"
        for cat in analysis['categories']
    ])
    
    saving_goal = analysis.get('saving_goal', goal or 'Not specified')
    risk_pref = analysis.get('risk_preference', 'Not specified')
    current_savings = analysis.get('current_savings', 0)
    
    prompt = f"""Provide educational guidance on this budget scenario using ONLY the data below.

BUDGET DATA (USE ONLY THESE NUMBERS - DO NOT INVENT OR CALCULATE NEW ONES):

INCOME & SPENDING:
  Monthly Income: €{income:.2f}
  Total Expenses: €{total_expenses:.2f}
  Spending Rate: {spending_pct:.1f}% of income
  Available for Savings: €{available:.2f}
  Potential Savings Rate: {savings_rate:.1f}% of income
  Current Savings: €{current_savings:.2f}

EXPENSE BREAKDOWN:
{categories_text}

SAVING GOAL:
  {saving_goal}

RISK PREFERENCE:
  {risk_pref}

TASK:
Provide general educational guidance (not personalized advice):

1. General assessment: Explain what the spending rate and savings rate mean in general terms
2. Educational principles: Discuss general budgeting principles (e.g., 50/30/20 rule) that might apply
3. Conceptual optimization: Explain general categories that are often areas people review (not specific recommendations)
4. General savings concepts: Explain general principles about building savings (no specific amounts or timelines)
5. Investment education: Provide general education about how risk preferences relate to investment types conceptually

CRITICAL CONSTRAINTS:
- Use ONLY the numbers provided above - do not calculate new savings amounts, timelines, or projections
- Do NOT create specific savings plans or timelines
- Do NOT recommend specific investment products or amounts
- Do NOT guarantee outcomes or predict results
- Provide GENERAL guidance and principles, not personalized recommendations
- Use conditional language: "may consider," "could explore," "often effective," "typically"
- Do NOT use prescriptive language: "should," "must," "will," "need to"
- End with: "Educational purposes only — not financial advice."

Tone: Supportive, educational, non-prescriptive. You are a teacher explaining concepts, not an advisor giving advice."""
    
    return prompt


def build_budget_category_guidance_prompt(
    category_name: str,
    current_amount: float,
    income: float,
    percentage: float
) -> str:
    """
    Build prompt for educational guidance on a specific budget category.
    
    Args:
        category_name: Name of the expense category
        current_amount: Current spending in this category
        income: Monthly income
        percentage: Percentage of income this category represents
        
    Returns:
        Educational prompt about the category
    """
    prompt = f"""Provide general educational guidance about budgeting for {category_name}.

CURRENT DATA (FOR CONTEXT ONLY - DO NOT CALCULATE NEW NUMBERS):
  Category: {category_name}
  Current Spending: €{current_amount:.2f}
  Percentage of Income: {percentage:.1f}%
  Monthly Income: €{income:.2f}

TASK:
Explain in general educational terms:
- What typical spending ranges are for {category_name} (general benchmarks, not specific to this user)
- General principles for budgeting this category
- Potential considerations people might review (general concepts, not recommendations)

CRITICAL CONSTRAINTS:
- Do NOT recommend specific amounts for this user
- Do NOT suggest cutting or increasing spending
- Provide GENERAL information and principles only
- Use conditional language ("may," "could," "often," "typically")
- End with: "Educational purposes only — not financial advice."

Tone: Educational, neutral, informative."""
    
    return prompt
