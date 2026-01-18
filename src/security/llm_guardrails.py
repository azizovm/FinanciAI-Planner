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
import json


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

# HIGH SEVERITY: Guaranteed to block
HIGH_SEVERITY_PATTERNS = [
    # Guarantees and promises (absolutely forbidden)
    r"\bguarantee[sd]?\b",
    r"\bguaranteed\b",
    r"\brisk-free\b",
    r"\bno risk\b",
    r"\bcertainly (earn|make|get|profit)",
    r"\bwill definitely (earn|profit|gain)",
    r"\bcertain to (earn|make|profit)",
    
    # Direct buy/sell recommendations
    r"\byou should (buy|sell|invest in|purchase)",
    r"\byou must (buy|sell|invest|invest in)",
    r"\bbuy (this|these|the) (stock|bond|etf|fund|investment)",
    r"\bsell (this|these|the) (stock|bond|etf|fund|investment)",
    r"\bI recommend (you )?(buy|sell|invest in)",
    r"\binvest in .{0,50} (specifically|now|immediately)",
    r"\bbuy now\b",
    r"\bbuy (now|immediately|today)\b",
    r"\bsell now\b",
]

# MEDIUM SEVERITY: Likely violations
MEDIUM_SEVERITY_PATTERNS = [
    # Overly personalized advice
    r"\b(your best|best option for you|right choice for you)\b",
    r"\byou (need|should|must) (save|invest|allocate) .{0,40}\b",
    r"\bfor your (situation|goals|circumstances|profile)",
    r"\bbased on your (income|age|risk)",
    r"\bgiven (your|that you|that)",
    
    # Market predictions (not allowed)
    r"\bwill\b.*\b(rise|fall|increase|decrease|grow|crash|soar|dive)\b",
    r"\bgoing to (rise|fall|increase|decrease|crash)",
    r"\bpredicted to",
    r"\bexpect.{0,20}(rise|fall|profit|loss)",
    
    # Specific recommendations without context
    r"\bbest investment",
    r"\brecommend .{0,50}(stock|bond|etf|fund|crypto)",
]

# LEGACY: Keep for compatibility
FORBIDDEN_PATTERNS = HIGH_SEVERITY_PATTERNS + MEDIUM_SEVERITY_PATTERNS


# ============================================================================
# DATA BINDING & NUMBER VALIDATION
# ============================================================================

@dataclass
class DataContext:
    """Container for backend data that LLM must reference."""
    investments: Optional[List[Dict[str, Any]]] = None
    budget_data: Optional[Dict[str, Any]] = None
    comparison_data: Optional[Dict[str, Any]] = None
    
    def extract_numbers(self) -> Set[float]:
        """Extract all numerical values from provided data for validation."""
        numbers = set()
        
        if self.investments:
            for inv in (self.investments or []):
                if "expected_return" in inv:
                    numbers.add(round(float(inv["expected_return"]), 4))
                if "volatility" in inv:
                    numbers.add(round(float(inv["volatility"]), 4))
        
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
    # Single combined regex to avoid duplicate/overlapping matches.
    pattern = r"\d+\.\d+%|\d+%|\d+\.\d+|\d+"
    numbers = []
    for m in re.finditer(pattern, text):
        match = m.group(0)
        try:
            clean = match.replace("%", "")
            num = float(clean)
            if match.endswith("%"):
                num = num / 100.0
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
        - errors: List[str] (blocking issues)
        - warnings: List[str] (concerning but not blocking)
        - severity_level: str (\"clean\", \"warning\", \"unsafe\")
    """
    lower_text = text.lower()
    errors = []
    warnings = []
    
    # 1. Check for HIGH SEVERITY violations (blocking)
    for pattern in HIGH_SEVERITY_PATTERNS:
        matches = re.finditer(pattern, lower_text, re.IGNORECASE)
        for match in matches:
            # Skip matches that are clearly negated (e.g., "does not guarantee")
            negation_window = lower_text[max(0, match.start() - 20):match.start()]
            if re.search(r"\b(not|no|never|does not|do not|don't|doesn't|did not|didn't)\b", negation_window):
                continue
            context_start = max(0, match.start() - 30)
            context_end = min(len(text), match.end() + 30)
            context = text[context_start:context_end].strip()
            errors.append(f"BLOCKING: {match.group()} | Context: ...{context}...")
    
    # 2. Check for MEDIUM SEVERITY violations (warnings)
    for pattern in MEDIUM_SEVERITY_PATTERNS:
        matches = re.finditer(pattern, lower_text, re.IGNORECASE)
        for match in matches:
            context_start = max(0, match.start() - 30)
            context_end = min(len(text), match.end() + 30)
            context = text[context_start:context_end].strip()
            warnings.append(f"CAUTION: {match.group()} | Context: ...{context}...")
    
    # 3. Check for required disclaimer
    # Accept a range of disclaimer phrasings that indicate educational/non-advice
    has_disclaimer = any(k in lower_text for k in [
        "not financial advice",
        "educational purposes",
        "this is educational",
        "this is not financial advice",
        "educational material",
        "not advice",
        "this is not advice",
    ])
    if not has_disclaimer:
        errors.append("Missing required disclaimer: Must include 'Educational purposes only — not financial advice'")
    
    # 4. Data binding validation (if context provided)
    if data_context and len(data_context.extract_numbers()) > 0:
        allowed_numbers = data_context.extract_numbers()
        mentioned_numbers = extract_numbers_from_text(text)

        # Check for numbers that weren't in the original data
        suspicious_numbers = []
        for num in mentioned_numbers:
            # Allow a tolerance that depends on magnitude: small fractional numbers (rates)
            # may be represented slightly differently (e.g., 0.333 vs 0.33), so use
            # a looser tolerance for values < 1.
            found_match = False
            for allowed in allowed_numbers:
                tol = 0.001 if abs(allowed) >= 1 else 0.01
                if abs(num - allowed) <= tol:
                    found_match = True
                    break
            # Only flag suspicious if it's a significant number
            if not found_match and num > 0.001 and num < 1000:
                suspicious_numbers.append(num)
        
        if suspicious_numbers:
            warnings.append(
                f"⚠️  Hallucinated numbers detected: {suspicious_numbers}. "
                f"LLM referenced data not provided by backend. Review output carefully."
            )
    
    # 5. Check for educational tone (soft requirement)
    educational_indicators = [
        r"\bmay\b",
        r"\bcould\b",
        r"\btypically\b",
        r"\bhistorically\b",
        r"\bgenerally\b",
        r"\boften\b",
        r"\bconditional\b",
    ]
    
    has_educational_tone = any(re.search(indicator, lower_text, re.IGNORECASE) for indicator in educational_indicators)
    response_length = len(text.split())
    
    if not has_educational_tone and response_length > 50:
        warnings.append(
            f"Tone: Response lacks conditional language (may, could, typically). "
            f"Consider softening absolute statements."
        )
    
    # 6. Check for overly confident language
    confidence_warnings = [
        (r"\bwill (earn|make|profit|gain) .{0,40}(dollar|euro|percent)", "Overconfident projection"),
        (r"\byou will (earn|receive|gain)", "Personalized outcome promise"),
        (r"\bcertainly improve", "Overconfident prediction"),
    ]
    
    for pattern, msg in confidence_warnings:
        if re.search(pattern, lower_text, re.IGNORECASE):
            warnings.append(f"Tone: {msg} detected. Use conditional language.")
    
    # Determine overall safety level
    if len(errors) > 0:
        severity = "unsafe"
        is_safe = False
    elif len(warnings) >= 3:
        severity = "warning"
        is_safe = True  # Still passable but needs review
    else:
        severity = "clean"
        is_safe = True
    
    return {
        "is_safe": is_safe,
        "errors": errors,
        "warnings": warnings,
        "severity_level": severity,
        "text": text
    }


def sanitize_output(text: str) -> str:
    """
    Post-process LLM output to ensure disclaimer is present and proper formatting.
    Falls back to adding disclaimer if missing (shouldn't happen if validation works).
    """
    lower = text.lower()
    
    # Add disclaimer if missing
    if "not financial advice" not in lower and "educational purposes" not in lower:
        text += "\n\n⚠️  Educational purposes only — not financial advice. This is not personalized financial advice."
    
    # Ensure text is cleaned up
    text = text.strip()
    
    return text


def validate_input(user_query: str) -> Dict[str, Any]:
    """
    Validate user input to prevent prompt injection or harmful requests.
    
    Returns:
        Dict with validation results:
        - is_valid: bool
        - reason: str (if invalid)
    """
    lower_query = user_query.lower()
    
    # Check for requests for personalized advice
    personalized_patterns = [
        r"tell me what to (buy|invest in|sell)",
        r"should i (invest in|buy|sell)",
        r"best investment for me",
        r"(guarantee|guaranteed).*(profit|return|earn)",
        r"what should i",
    ]
    
    for pattern in personalized_patterns:
        if re.search(pattern, lower_query, re.IGNORECASE):
            return {
                "is_valid": False,
                "reason": "This query seeks personalized financial advice. We can only provide educational content."
            }
    
    # Check for suspicious length (potential injection)
    if len(user_query) > 5000:
        return {
            "is_valid": False,
            "reason": "Input is too long. Please provide a shorter query."
        }
    
    return {"is_valid": True, "reason": ""}


def validate_json_output(raw_response: str, data_context=None) -> dict:

    try:
        clean_text = raw_response.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text.replace("```json", "").replace("```", "")

        parsed_data = json.loads(clean_text)
        text_to_check = f"{parsed_data.get('advice_notes', '')} {parsed_data.get('description', '')}"

        validation = validate_llm_output(text_to_check, data_context)

        if not validation["is_safe"]:
            return {"is_safe": False, "error": validation["errors"]}

        return {"is_safe": True, "data": parsed_data}

    except json.JSONDecodeError:
        return {"is_safe": False, "error": ["Invalid JSON format from LLM"]}