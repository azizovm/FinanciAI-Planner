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
    
    prompt = f"""Explain the risk vs return trade-offs for these investment options.

INVESTMENT DATA (USE ONLY THESE NUMBERS - DO NOT INVENT ANY):
{investments_text}
{preference_text}

TASK:
1. Explain what "expected return" and "volatility" mean in general educational terms
2. Compare the risk levels (low/medium/high) and what they typically mean
3. Discuss the general principle that higher returns often come with higher risk
4. If a risk preference is stated, explain which options might align with it conceptually

CRITICAL CONSTRAINTS:
- Use ONLY the numbers provided above - do not invent or calculate new numbers
- Do NOT recommend buying or selling any specific investment
- Do NOT guarantee any outcomes
- Explain concepts, not actions
- Use conditional language: "may," "could," "typically," "historically"
- End with: "Educational purposes only — not financial advice."

Remember: You are providing education about financial concepts, not personalized advice."""
    
    return prompt


def build_explain_prompt(comparison: Dict[str, Any]) -> str:
    """
    Build prompt for explaining investment comparison results.
    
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
    
    prompt = f"""Explain this investment comparison in simple, educational language.

COMPARISON RESULTS (USE ONLY THESE NUMBERS - DO NOT CALCULATE NEW ONES):

Highest Expected Return:
{best_return_text}

Lowest Risk:
{lowest_risk_text}
{pref_text}

TASK:
Explain what these comparisons mean in general educational terms:
1. What does "highest expected return" mean, and why might it have higher risk?
2. What does "lowest risk" mean, and why might returns be lower?
3. Discuss the general trade-off between risk and return
4. If a preference match exists, explain what that means conceptually

CRITICAL CONSTRAINTS:
- Reference ONLY the numbers shown above - do not invent new numbers
- Do NOT recommend buying or selling any specific investment
- Do NOT calculate projections, future values, or timelines
- Do NOT guarantee outcomes
- Explain concepts using conditional language ("may," "could," "typically")
- End with: "Educational purposes only — not financial advice."

Tone: Educational, neutral, cautious. You are explaining concepts, not giving advice."""
    
    return prompt


def build_investment_education_prompt(investment_type: str) -> str:
    """
    Build prompt for general education about an investment type.
    
    Args:
        investment_type: Type of investment (e.g., "stocks", "bonds", "ETFs", "savings")
        
    Returns:
        Educational prompt about the investment type
    """
    prompt = f"""Provide a brief, educational explanation of {investment_type} as an investment category.

TASK:
Explain in general terms:
- What {investment_type} are
- How they typically work
- General characteristics regarding risk and return (no specific numbers)
- Common considerations when thinking about {investment_type}

CRITICAL CONSTRAINTS:
- Do NOT recommend buying or selling {investment_type}
- Do NOT provide specific return predictions
- Do NOT guarantee outcomes
- Keep explanation general and educational
- Use conditional language ("may," "could," "typically," "often")
- End with: "Educational purposes only — not financial advice."

Tone: Educational, neutral, informative. You are a teacher, not an advisor."""
    
    return prompt
