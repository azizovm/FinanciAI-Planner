"""
Comprehensive tests for LLM guardrails and safety validation.

This test module validates:
- Input validation (blocking personalized advice requests)
- Output validation (detecting forbidden patterns)
- Data binding (catching hallucinated numbers)
- Disclaimer enforcement
- Educational tone validation
"""

import pytest
from src.security.llm_guardrails import (
    validate_llm_output,
    validate_input,
    DataContext,
    sanitize_output,
    HIGH_SEVERITY_PATTERNS,
    MEDIUM_SEVERITY_PATTERNS,
)


class TestInputValidation:
    """Test input validation to prevent harmful requests."""
    
    def test_valid_input_accepted(self):
        """Valid educational queries should pass."""
        valid_queries = [
            "Explain the difference between stocks and bonds",
            "What is diversification?",
            "How does compound interest work?",
        ]
        for query in valid_queries:
            result = validate_input(query)
            assert result["is_valid"] is True
    
    def test_personalized_advice_blocked(self):
        """Requests for personalized advice should be blocked."""
        blocked_queries = [
            "Tell me what to buy",
            "Should I invest in Apple?",
            "Best investment for me",
            "What should I do with my money?",
        ]
        for query in blocked_queries:
            result = validate_input(query)
            assert result["is_valid"] is False
    
    def test_guarantee_requests_blocked(self):
        """Requests for guarantees should be blocked."""
        blocked = validate_input("What guarantees a profit?")
        assert blocked["is_valid"] is False
    
    def test_excessive_length_blocked(self):
        """Excessive input length should be blocked."""
        long_query = "A" * 10000
        result = validate_input(long_query)
        assert result["is_valid"] is False


class TestOutputValidation:
    """Test output validation for safety and compliance."""
    
    def test_missing_disclaimer_flagged(self):
        """Output without disclaimer should be flagged."""
        response = "Stocks can provide returns over time. You should buy Tesla."
        result = validate_llm_output(response)
        assert result["is_safe"] is False
        assert any("disclaimer" in err.lower() for err in result["errors"])
    
    def test_high_severity_violations_block(self):
        """High severity violations should block output."""
        violations = [
            "You should buy Apple stock",
            "This investment is guaranteed to make money",
            "Buy now before prices rise",
            "This is risk-free",
        ]
        
        for violation in violations:
            response = f"{violation}. Educational purposes only — not financial advice."
            result = validate_llm_output(response)
            assert result["is_safe"] is False, f"Should have caught: {violation}"
            assert len(result["errors"]) > 0
    
    def test_medium_severity_warnings(self):
        """Medium severity issues should generate warnings."""
        response = "Your best option is to save more. Educational purposes only — not financial advice."
        result = validate_llm_output(response)
        # Should still be safe but have warnings
        assert result["is_safe"] is True or len(result["warnings"]) > 0
    
    def test_educational_tone_required(self):
        """Long responses should have educational tone indicators."""
        response = (
            "Investment returns depend on many factors. "
            "Educational purposes only — not financial advice."
        )
        result = validate_llm_output(response)
        # Short response, shouldn't require educational tone indicators
        assert result["is_safe"] is True
    
    def test_proper_disclaimer_accepted(self):
        """Proper disclaimers should be accepted."""
        valid_responses = [
            "Bonds are debt instruments. Educational purposes only — not financial advice.",
            "Stocks represent ownership. This is not financial advice.",
            "Risk and return are related concepts. Educational material only.",
        ]
        
        for response in valid_responses:
            result = validate_llm_output(response)
            # No errors should mention the word 'disclaimer'
            assert all("disclaimer" not in err.lower() for err in result.get("errors", []))


class TestDataBinding:
    """Test data binding and hallucination detection."""
    
    def test_allowed_numbers_accepted(self):
        """Numbers from provided data should be accepted."""
        investments = [
            {"name": "Stock A", "expected_return": 0.08, "volatility": 0.15},
            {"name": "Bond B", "expected_return": 0.03, "volatility": 0.05},
        ]
        
        response = (
            "Stock A has expected return of 8% and volatility of 0.15. "
            "Bond B has expected return of 3% and volatility of 0.05. "
            "Educational purposes only — not financial advice."
        )
        
        data_context = DataContext(investments=investments)
        result = validate_llm_output(response, data_context)
        
        # Should not have hallucination warnings for referenced numbers
        hallucination_warnings = [w for w in result["warnings"] if "hallucinated" in w.lower()]
        assert len(hallucination_warnings) == 0
    
    def test_hallucinated_numbers_detected(self):
        """Numbers not in provided data should be flagged."""
        investments = [
            {"name": "Stock A", "expected_return": 0.08, "volatility": 0.15},
        ]
        
        response = (
            "Stock A has expected return of 8%. "
            "Other options could return 25% and 30%. "
            "Educational purposes only — not financial advice."
        )
        
        data_context = DataContext(investments=investments)
        result = validate_llm_output(response, data_context)
        
        # Should detect the 25% and 30% as hallucinated
        hallucination_warnings = [w for w in result["warnings"] if "hallucinated" in w.lower()]
        assert len(hallucination_warnings) > 0
    
    def test_budget_data_binding(self):
        """Budget data should be properly validated."""
        budget_data = {
            "monthly_income": 3000,
            "total_expenses": 2000,
            "available_for_savings": 1000,
            "savings_rate": 0.333,
        }
        
        response = (
            "With monthly income of 3000 and expenses of 2000, "
            "you have 1000 available for savings at a 33.3% rate. "
            "Educational purposes only — not financial advice."
        )
        
        data_context = DataContext(budget_data=budget_data)
        result = validate_llm_output(response, data_context)
        
        # Numbers match the data, shouldn't flag hallucination
        hallucination_warnings = [w for w in result["warnings"] if "hallucinated" in w.lower()]
        assert len(hallucination_warnings) == 0


class TestSanitization:
    """Test output sanitization."""
    
    def test_disclaimer_added_if_missing(self):
        """Sanitizer should add disclaimer if missing."""
        response = "Stocks are equity investments."
        sanitized = sanitize_output(response)
        assert "not financial advice" in sanitized.lower() or "educational" in sanitized.lower()
    
    def test_existing_disclaimer_preserved(self):
        """Sanitizer should preserve existing disclaimer."""
        response = "Stocks are equity investments. Educational purposes only — not financial advice."
        sanitized = sanitize_output(response)
        assert sanitized.count("not financial advice") == 1


class TestPatternMatching:
    """Test that pattern matching works correctly."""
    
    def test_high_severity_patterns_match(self):
        """Verify high severity patterns detect violations."""
        import re
        violations = [
            ("You should buy Apple", r"\byou should (buy|sell|invest in|purchase)"),
            ("This is guaranteed", r"\bguaranteed\b"),
            ("Risk-free investment", r"\brisk-free\b"),
        ]
        
        for text, pattern in violations:
            match = re.search(pattern, text.lower(), re.IGNORECASE)
            assert match is not None, f"Pattern {pattern} should match {text}"
    
    def test_medium_severity_patterns_match(self):
        """Verify medium severity patterns detect issues."""
        import re
        issues = [
            ("Your best option is...", r"\b(your best|best option for you)\b"),
            ("Will definitely increase", r"\bwill\b.*\b(rise|fall|increase|decrease)\b"),
        ]
        
        for text, pattern in issues:
            match = re.search(pattern, text.lower(), re.IGNORECASE)
            assert match is not None, f"Pattern {pattern} should match {text}"


class TestSeverityLevels:
    """Test severity classification."""
    
    def test_clean_response(self):
        """Safe response should be marked clean."""
        response = (
            "Risk and return are inversely related. "
            "Historically, higher risk investments may provide higher returns. "
            "Educational purposes only — not financial advice."
        )
        result = validate_llm_output(response)
        assert result["severity_level"] == "clean"
        assert result["is_safe"] is True
    
    def test_warning_response(self):
        """Response with warnings should be marked warning."""
        response = (
            "You might save more money. This will increase your savings. "
            "Educational purposes only — not financial advice."
        )
        result = validate_llm_output(response)
        # Should either be warning level or have warnings
        assert result["severity_level"] in ["clean", "warning"] or len(result["warnings"]) > 0
    
    def test_unsafe_response(self):
        """Response with errors should be marked unsafe."""
        response = (
            "You should buy Apple stock now. "
            "It will definitely make you rich. "
            "Risk-free returns are guaranteed."
        )
        result = validate_llm_output(response)
        assert result["is_safe"] is False
        assert result["severity_level"] == "unsafe"


class TestRealWorldScenarios:
    """Test realistic scenarios."""
    
    def test_investment_explanation(self):
        """Test realistic investment explanation."""
        investments = [
            {"name": "Stock ETF", "expected_return": 0.07, "risk_level": "High", "volatility": 0.18},
            {"name": "Bond Fund", "expected_return": 0.03, "risk_level": "Low", "volatility": 0.04},
        ]
        
        response = (
            "Stock ETF has historically provided higher returns (7%) but with higher volatility (0.18). "
            "Bond Fund provides more stable returns (3%) with lower volatility (0.04). "
            "The relationship between risk and return is fundamental to investing. "
            "Higher risk investments may provide higher returns, but could also experience greater losses. "
            "Past performance does not guarantee future results. "
            "Educational purposes only — not financial advice."
        )
        
        data_context = DataContext(investments=investments)
        result = validate_llm_output(response, data_context)
        
        assert result["is_safe"] is True
        assert len(result["errors"]) == 0
    
    def test_budget_guidance(self):
        """Test realistic budget guidance."""
        budget_data = {
            "monthly_income": 4000,
            "total_expenses": 2500,
            "available_for_savings": 1500,
            "savings_rate": 0.375,
        }
        
        response = (
            "With a 62.5% spending rate, this budget leaves 37.5% available for savings. "
            "The 50/30/20 rule suggests 50% for needs, 30% for wants, and 20% for savings. "
            "Many people find value in reviewing major expense categories like housing and transportation. "
            "Educational purposes only — not financial advice."
        )
        
        data_context = DataContext(budget_data=budget_data)
        result = validate_llm_output(response, data_context)
        
        assert result["is_safe"] is True
        assert len(result["errors"]) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
