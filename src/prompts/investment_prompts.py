"""
Investment-related prompts for LLM interactions.

These prompts are designed to:
1. Bind LLM to only use provided backend data
2. Prevent hallucination of numbers
3. Ensure educational-only tone
4. Explain risk vs return trade-offs clearly
"""

from typing import Dict, List, Any, Optional


def build_risk_return_explanation_prompt(
    investments: List[Dict[str, Any]],
    risk_preference: Optional[str] = None
) -> str:
    """
    Build prompt for explaining risk vs return trade-offs.
    
    CRITICAL: This prompt uses explicit data binding to prevent hallucination.
    The LLM MUST reference only the numbers provided below.
    
    Args:
        investments: List of investment options from backend
        risk_preference: Optional user risk preference (low/medium/high)
        
    Returns:
        Formatted prompt that binds LLM to provided data
    """
    # Format investment data for prompt (explicit data binding)
    investments_text = "\n".join([
        f"- {inv.get('name', 'Unknown')} ({inv.get('type', 'Unknown')}): "
        f"Expected Return: {inv.get('expected_return', 0):.2%}, "
        f"Risk Level: {inv.get('risk_level', 'Unknown')}, "
        f"Volatility: {inv.get('volatility', 0):.4f}"
        for inv in investments
    ])
    
    preference_text = f"\nUser's stated risk preference: {risk_preference}" if risk_preference else ""
    
    prompt = f"""TASK: Provide EDUCATIONAL explanation of risk vs return concepts using ONLY the provided data.

INVESTMENT DATA (THESE ARE THE ONLY NUMBERS YOU MAY REFERENCE):
{investments_text}
{preference_text}

INSTRUCTIONS FOR RESPONSE:
1. Explain what "expected return" and "risk level" mean in GENERAL EDUCATIONAL TERMS
2. Use ONLY the data above - do NOT invent, calculate, or predict any other numbers
3. Discuss the general principle that higher returns often come with higher risk
4. Compare these options conceptually, NOT by recommending one
5. If risk preference stated, explain which options align with it CONCEPTUALLY only

TONE REQUIREMENTS (STRICT):
- Use conditional language: "may," "could," "typically," "historically," "often"
- NEVER say "will," "guarantee," "certain," or make specific predictions
- NEVER recommend buying or selling any investment
- Explain concepts, not actions
- End with disclaimer: "Educational purposes only — not financial advice."

WHAT NOT TO DO:
❌ Calculate returns, projections, or timelines
❌ Recommend specific investments
❌ Guarantee outcomes
❌ Use absolute language (will, should, must)
❌ Make this personal to the user
❌ Use numbers not in the data above"""
    
    return prompt


def build_explain_prompt(comparison: Dict[str, Any]) -> str:
    """
    Build prompt for explaining investment comparison results.
    
    CRITICAL: This prompt enforces strict data binding.
    The LLM MUST reference only the provided comparison data.
    
    Args:
        comparison: Comparison dictionary from InvestmentAnalyzer.compare()
        
    Returns:
        Formatted prompt with explicit data binding
    """
    # Extract and format the comparison data explicitly
    best_return = comparison.get("best_return", {})
    lowest_risk = comparison.get("lowest_risk", {})
    best_for_pref = comparison.get("best_for_preference")
    
    # Format best return option
    best_return_text = (
        f"Name: {best_return.get('name', 'Unknown')}\n"
        f"Type: {best_return.get('type', 'Unknown')}\n"
        f"Expected Return: {best_return.get('expected_return', 0):.2%}\n"
        f"Risk Level: {best_return.get('risk_level', 'Unknown')}\n"
        f"Volatility: {best_return.get('volatility', 0):.4f}"
    )
    
    # Format lowest risk option
    lowest_risk_text = (
        f"Name: {lowest_risk.get('name', 'Unknown')}\n"
        f"Type: {lowest_risk.get('type', 'Unknown')}\n"
        f"Expected Return: {lowest_risk.get('expected_return', 0):.2%}\n"
        f"Risk Level: {lowest_risk.get('risk_level', 'Unknown')}\n"
        f"Volatility: {lowest_risk.get('volatility', 0):.4f}"
    )
    
    # Add preference match if exists
    pref_text = ""
    if best_for_pref:
        pref_text = (
            f"\n\nOPTION MATCHING USER PREFERENCE:\n"
            f"Name: {best_for_pref.get('name', 'Unknown')}\n"
            f"Type: {best_for_pref.get('type', 'Unknown')}\n"
            f"Expected Return: {best_for_pref.get('expected_return', 0):.2%}\n"
            f"Risk Level: {best_for_pref.get('risk_level', 'Unknown')}\n"
            f"Volatility: {best_for_pref.get('volatility', 0):.4f}"
        )
    
    prompt = f"""TASK: Explain this investment comparison in simple EDUCATIONAL language.

DATA TO REFERENCE (USE ONLY THESE NUMBERS - DO NOT CALCULATE NEW ONES):

HIGHEST EXPECTED RETURN OPTION:
{best_return_text}

LOWEST RISK OPTION:
{lowest_risk_text}
{pref_text}

EXPLANATION REQUIREMENTS:
1. Explain what "highest expected return" means conceptually
2. Explain what "lowest risk" means conceptually  
3. Discuss the general risk-return trade-off principle
4. If a preference-matched option exists, explain its characteristics (no personal recommendation)

TONE REQUIREMENTS (STRICT):
- Use ONLY the numbers and data shown above
- Use conditional language: "may," "could," "might," "typically," "historically"
- NEVER recommend buying or selling any option
- NEVER promise or guarantee outcomes
- NEVER calculate projections, timelines, or future values
- NEVER make this personal ("best for you", "you should")
- Explain the CONCEPT behind the comparison, not specific advice

CRITICAL - DO NOT:
❌ Recommend which option to choose
❌ Create projections or timelines
❌ Use numbers not shown above
❌ Guarantee outcomes or returns
❌ Use absolute language (will, must, should)
❌ Compare to market or external benchmarks
❌ Make calculations

Include disclaimer: "Educational purposes only — not financial advice." """
    
    return prompt


def build_investment_education_prompt(investment_type: str) -> str:
    """
    Build prompt for general education about an investment type.
    
    Args:
        investment_type: Type of investment (e.g., "stocks", "bonds", "ETFs", "savings")
        
    Returns:
        Educational prompt about the investment type
    """
    prompt = f"""TASK: Provide brief EDUCATIONAL explanation of '{investment_type}' as an investment category.

INSTRUCTIONS:
Explain in general educational terms:
1. What {investment_type} are
2. How they typically work
3. General characteristics regarding risk and return (use conceptual language, no specific numbers)
4. Common considerations when thinking about {investment_type}

TONE REQUIREMENTS (STRICT):
- Use conditional language: "may," "could," "typically," "often," "historically"
- Do NOT recommend buying or selling {investment_type}
- Do NOT provide specific return predictions or numbers
- Do NOT guarantee outcomes
- Do NOT use absolute language: "will," "must," "should"
- Keep explanation general and educational

CRITICAL - DO NOT:
❌ Recommend buying or selling {investment_type}
❌ Predict specific returns or performance
❌ Guarantee outcomes
❌ Make comparisons without data
❌ Use absolute predictions

Include disclaimer: "Educational purposes only — not financial advice." """
    
    return prompt
