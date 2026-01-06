"""
LLM Client for calling OpenAI API (or fallback to mock for testing).

This module handles:
- API key management
- Error handling
- Rate limiting considerations
- Fallback behavior when API unavailable
"""

import os
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI client (will be None if API key not set)
_api_key = os.getenv("OPENAI_API_KEY")
_client = None

if _api_key:
    try:
        _client = OpenAI(api_key=_api_key)
    except Exception as e:
        print(f"Warning: Could not initialize OpenAI client: {e}")


def call_llm(
    system: str, 
    user: str, 
    model: str = "gpt-4o-mini",
    temperature: float = 0.3,
    max_tokens: int = 500
) -> str:
    """
    Call the LLM API with system and user prompts.
    
    Args:
        system: System prompt with instructions and guardrails
        user: User prompt with specific query/data
        model: Model to use (default: gpt-4o-mini for cost efficiency)
        temperature: Lower = more deterministic, higher = more creative (default: 0.3 for factual)
        max_tokens: Maximum tokens in response
        
    Returns:
        LLM response text
        
    Raises:
        ValueError: If API call fails and no fallback available
    """
    # If no API key, use fallback mock response (for development/testing)
    if not _client:
        return _get_fallback_response(system, user)
    
    try:
        response = _client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception as e:
        # Fallback to mock response if API fails
        print(f"Warning: LLM API call failed: {e}. Using fallback response.")
        return _get_fallback_response(system, user)


def _get_fallback_response(system: str, user: str) -> str:
    """
    Fallback response when LLM API is unavailable.
    Provides educational, safe default response.
    """
    # Detect if this is investment or budget related
    if "investment" in system.lower() or "investment" in user.lower():
        return (
            "Educational purposes only — not financial advice.\n\n"
            "Investments with higher historical returns often show greater volatility, "
            "meaning their value can fluctuate more. Lower-risk options tend to be more stable "
            "but grow slower. Diversification and time horizon are key factors. "
            "Past performance does not guarantee future results."
        )
    else:
        return (
            "Educational purposes only — not financial advice.\n\n"
            "Budget planning involves balancing income, expenses, and savings goals. "
            "A general guideline is the 50/30/20 rule: 50% for needs, 30% for wants, "
            "and 20% for savings. However, individual circumstances vary. "
            "Consider consulting with a licensed financial advisor for personalized guidance."
        )


def is_api_available() -> bool:
    """Check if LLM API is configured and available."""
    return _client is not None
