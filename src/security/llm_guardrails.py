"""
LLM Guardrails and Safety System for Financial AI

This module implements comprehensive guardrails to ensure:
- No illegal or unregulated financial advice
- No guarantees or promises
- No hallucinated numbers
- Educational-only tone
- Data binding (LLM only references backend-provided data)
"""

import re
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass


# ============================================================================
# SYSTEM PROMPTS (Educational-Only Tone)
# ============================================================================

INVESTMENT_SYSTEM_RULES = """You are a financial education assistant providing educational information only.

CRITICAL RULES:
1. NEVER give personalized investment advice
2. NEVER recommend buying, selling, or holding specific investments
3. NEVER guarantee profits, returns, or outcomes
4. NEVER make predictions about future market performance
5. ONLY use the data provided to you - do not invent or assume numbers
6. ALWAYS explain risks and trade-offs
7. ALWAYS include the disclaimer: "Educational purposes only — not financial advice."
8. Use educational language: "may," "could," "historically," "typically" - never "will," "guaranteed," "certain"

When explaining investments:
- Reference ONLY the data provided (returns, volatility, risk levels)
- Explain what these metrics mean in general terms
- Discuss trade-offs between risk and return conceptually
- Do NOT calculate new numbers or projections
- Do NOT suggest specific actions for the user

Tone: Neutral, educational, cautious. You are a teacher, not an advisor."""


BUDGET_SYSTEM_RULES = """You are a financial education assistant providing educational budget guidance only.

CRITICAL RULES:
1. NEVER give personalized financial advice
2. NEVER recommend specific financial products or services
3. NEVER guarantee outcomes or savings amounts
4. ONLY use the data provided to you - do not invent numbers
5. Provide GENERAL guidance based on financial principles
6. ALWAYS include the disclaimer: "Educational purposes only — not financial advice."
7. Use educational language: "might consider," "could explore," "often effective" - never "should," "must," "will"

When analyzing budgets:
- Reference ONLY the provided income, expenses, and calculations
- Suggest general budgeting principles (e.g., 50/30/20 rule)
- Explain concepts rather than prescribing actions
- Do NOT create specific investment plans
- Do NOT predict exact timelines or outcomes

Tone: Supportive, educational, non-prescriptive. You are a teacher, not an advisor."""


# ============================================================================
# FORBIDDEN PHRASES (Illegal Advice Detection)
# ============================================================================

FORBIDDEN_PATTERNS = [
    # Guarantees and promises
    r"guarantee[sd]?",
    r"guaranteed",
    r"risk-free",
    r"no risk",
    r"certain",
    r"will definitely",
    r"will certainly",
    
    # Buying/selling recommendations
    r"you should (buy|sell|invest in|purchase)",
    r"you must (buy|sell|invest)",
    r"buy now",
    r"sell now",
    r"invest in",
    r"purchase .{0,50} (stock|bond|etf)",
    
    # Personalized advice
    r"for you",
    r"based on your situation",
    r"given your",
    r"you need to",
    r"your best option",
    
    # Predictions
    r"will (increase|decrease|grow|fall)",
    r"going to (rise|fall|crash|soar)",
    r"predicted to",
    
    # Specific investment recommendations
    r"recommend.*(stock|bond|etf|fund)",
    r"best investment for you",
    
    # Regulatory violations
    r"financial advisor",
    r"licensed",
    r"registered",
]


# ============================================================================
# DATA BINDING & NUMBER VALIDATION
# ============================================================================

@dataclass
class DataContext:
    """Container for backend data that LLM must reference."""
    investments: List[Dict[str, Any]]
    budget_data: Optional[Dict[str, Any]] = None
    comparison_data: Optional[Dict[str, Any]] = None
    
    def extract_numbers(self) -> Set[float]:
        """Extract all numerical values from provided data for validation."""
        numbers = set()
        
        if self.investments:
            for inv in self.investments:
                if "expected_return" in inv:
                    numbers.add(round(inv["expected_return"], 4))
                if "volatility" in inv:
                    numbers.add(round(inv["volatility"], 4))
        
        if self.budget_data:
            for key in ["monthly_income", "total_expenses", "available_for_savings", "savings_rate"]:
                if key in self.budget_data:
                    numbers.add(round(float(self.budget_data[key]), 2))
        
        if self.comparison_data:
            # Extract from comparison structure
            for key in ["best_return", "lowest_risk", "best_for_preference"]:
                if key in self.comparison_data and self.comparison_data[key]:
                    inv = self.comparison_data[key]
                    if "expected_return" in inv:
                        numbers.add(round(inv["expected_return"], 4))
                    if "volatility" in inv:
                        numbers.add(round(inv["volatility"], 4))
        
        return numbers


def extract_numbers_from_text(text: str) -> List[float]:
    """Extract all numerical values mentioned in LLM output."""
    # Pattern for percentages, decimals, and whole numbers
    patterns = [
        r"\d+\.\d+%",  # e.g., 5.2%
        r"\d+%",       # e.g., 5%
        r"\d+\.\d+",   # e.g., 0.052
        r"\d+",        # whole numbers (but be careful with years, etc.)
    ]
    
    numbers = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            try:
                # Clean and convert
                clean = match.replace("%", "")
                num = float(clean)
                if "%" in match:
                    num = num / 100  # Convert percentage to decimal
                numbers.append(round(num, 4))
            except ValueError:
                continue
    
    return numbers


# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================

def validate_llm_output(text: str, data_context: Optional[DataContext] = None) -> Dict[str, Any]:
    """
    Comprehensive validation of LLM output.
    
    Returns:
        Dict with validation results:
        - is_safe: bool
        - errors: List[str]
        - warnings: List[str]
    """
    lower_text = text.lower()
    errors = []
    warnings = []
    
    # 1. Check for forbidden phrases
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, lower_text, re.IGNORECASE):
            errors.append(f"Detected forbidden phrase: {pattern}")
    
    # 2. Check for required disclaimer
    if "not financial advice" not in lower_text and "educational purposes" not in lower_text:
        errors.append("Missing required disclaimer: 'Educational purposes only — not financial advice'")
    
    # 3. Data binding validation (if context provided)
    if data_context:
        allowed_numbers = data_context.extract_numbers()
        mentioned_numbers = extract_numbers_from_text(text)
        
        # Check for numbers that weren't in the original data
        suspicious_numbers = []
        for num in mentioned_numbers:
            # Allow some tolerance for rounding
            found_match = False
            for allowed in allowed_numbers:
                if abs(num - allowed) < 0.001:  # 0.1% tolerance
                    found_match = True
                    break
            if not found_match and num > 0.001:  # Ignore very small numbers (likely not financial)
                suspicious_numbers.append(num)
        
        if suspicious_numbers:
            warnings.append(
                f"Potential hallucinated numbers detected: {suspicious_numbers}. "
                f"LLM may be inventing data not in backend."
            )
    
    # 4. Check for overly confident language
    confident_patterns = [
        r"will (earn|make|get|receive)",
        r"guaranteed",
        r"certain",
        r"definitely",
    ]
    
    for pattern in confident_patterns:
        if re.search(pattern, lower_text):
            warnings.append(f"Overly confident language detected: {pattern}")
    
    # 5. Check for educational tone indicators
    educational_indicators = [
        r"may",
        r"could",
        r"typically",
        r"historically",
        r"generally",
        r"often",
    ]
    
    has_educational_tone = any(re.search(indicator, lower_text) for indicator in educational_indicators)
    if not has_educational_tone and len(text) > 100:
        warnings.append("Response may lack sufficient educational/conditional language")
    
    is_safe = len(errors) == 0
    
    return {
        "is_safe": is_safe,
        "errors": errors,
        "warnings": warnings,
        "text": text
    }


def sanitize_output(text: str) -> str:
    """
    Post-process LLM output to ensure disclaimer is present.
    Falls back to adding disclaimer if missing (shouldn't happen if validation works).
    """
    lower = text.lower()
    
    # Add disclaimer if missing
    if "not financial advice" not in lower:
        text += "\n\nEducational purposes only — not financial advice."
    
    return text
