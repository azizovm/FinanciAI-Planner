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
    Build a user prompt for the LLM to generate EDUCATIONAL budget guidance.
    
    CRITICAL: This prompt strictly prevents personalized advice.
    All output must be general educational principles, not specific recommendations.
    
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
    
    prompt = f"""TASK: Provide GENERAL EDUCATIONAL budget guidance using ONLY the data below.

DO NOT provide personalized financial advice, specific recommendations, or timelines.

DATA TO REFERENCE (USE ONLY THESE NUMBERS - DO NOT INVENT OR CALCULATE NEW ONES):

INCOME & SPENDING SUMMARY:
  Monthly Income: €{income:.2f}
  Total Expenses: €{total_expenses:.2f}
  Spending Rate: {spending_pct:.1f}% of income
  Available for Savings: €{available:.2f}
  Potential Savings Rate: {savings_rate:.1f}% of income
  Current Savings: €{current_savings:.2f}

EXPENSE BREAKDOWN:
{categories_text}

SAVING GOAL: {saving_goal}
RISK PREFERENCE: {risk_pref}

INSTRUCTIONS:
Provide general educational guidance ONLY (conceptual, not prescriptive):

1. General assessment: Explain what the spending rate means in educational terms
2. General principles: Discuss general budgeting principles (e.g., 50/30/20 rule) conceptually
3. Conceptual optimization: Explain which expense CATEGORIES (in general) people often review (NO specific recommendations)
4. General savings education: Teach general principles about building savings
5. Risk concepts: Explain how risk preferences generally relate to investment types (conceptual only)

TONE REQUIREMENTS (STRICT - ABSOLUTELY CRITICAL):
- Do NOT create specific savings plans or allocations
- Do NOT recommend cutting or increasing any specific expenses
- Do NOT use prescriptive language: "should," "must," "need to," "you should cut"
- Use CONDITIONAL language: "might consider," "could explore," "often effective," "typically"
- Use GENERAL language: "Many people find...", "Research suggests...", "One approach is..."
- Make it CLEARLY EDUCATIONAL: "This concept illustrates...", "In general terms..."
- Do NOT personalize: NEVER say "you should," "your best option," "in your case"
- Do NOT guarantee outcomes: NEVER say "will save," "will have," "will achieve"

CRITICAL - DO NOT:
❌ Create specific savings amounts or timelines for this user
❌ Recommend specific investment products or amounts
❌ Guarantee outcomes or predict results
❌ Use absolute language: "will," "must," "you should," "need to"
❌ Make this personal to the user ("your situation," "you should cut," "you need to save")
❌ Create specific action plans
❌ Calculate projections or timelines
❌ Use numbers not provided above

REQUIRED ENDING:
"Educational purposes only — not financial advice. This is not personalized guidance."""
    
    return prompt


def build_budget_category_guidance_prompt(
    category_name: str,
    current_amount: float,
    income: float,
    percentage: float
) -> str:
    """
    Build prompt for EDUCATIONAL guidance on a specific budget category.
    
    IMPORTANT: This is EDUCATIONAL ONLY - not personalized advice.
    
    Args:
        category_name: Name of the expense category
        current_amount: Current spending in this category
        income: Monthly income
        percentage: Percentage of income this category represents
        
    Returns:
        Educational prompt about the category
    """
    prompt = f"""TASK: Provide GENERAL EDUCATIONAL guidance about budgeting for {category_name}.

DATA (FOR CONTEXT - USE ONLY FOR REFERENCE):
  Category: {category_name}
  Current Spending: €{current_amount:.2f}
  Percentage of Income: {percentage:.1f}%
  Monthly Income: €{income:.2f}

INSTRUCTIONS:
Explain in GENERAL EDUCATIONAL terms (not personalized to this user):

1. Typical ranges: What typical spending ranges are for {category_name} (general info, not specific to user)
2. General principles: General budgeting principles for this category
3. Concepts: General considerations people might explore (use conditional language)

TONE REQUIREMENTS (STRICT):
- Use GENERAL language: "Many people spend...", "Research shows...", "Typically..."
- Do NOT recommend specific amounts for THIS USER
- Do NOT suggest cutting or increasing spending
- Do NOT use prescriptive language: "you should," "you need to," "you must"
- Use conditional language: "might consider," "could explore," "often effective," "typically"
- Make it CLEARLY GENERAL: "In general, for {category_name}..."

CRITICAL - DO NOT:
❌ Recommend specific amounts for this user
❌ Tell them to cut or increase spending
❌ Use "should," "must," "need to" language
❌ Make this personal ("your spending," "you should")
❌ Make predictions or guarantees

REQUIRED ENDING:
"Educational purposes only — not financial advice. This is general educational guidance, not specific recommendations."""
    
    return prompt
