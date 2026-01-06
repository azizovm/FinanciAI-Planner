from fastapi import APIRouter, HTTPException
from src.api.schemas.investments import InvestmentCompareRequest
from src.services.investment_service import InvestmentService
from src.services.investment_analysis import InvestmentAnalyzer
from src.prompts.investment_prompts import build_explain_prompt, build_risk_return_explanation_prompt
from src.security.llm_guardrails import (
    validate_llm_output, 
    INVESTMENT_SYSTEM_RULES,
    DataContext,
    sanitize_output
)
from src.services.llm_client import call_llm

router = APIRouter(tags=["Investments"])

service = InvestmentService()
analyzer = InvestmentAnalyzer()


@router.post("/investments/compare")
def compare_investments(req: InvestmentCompareRequest):
    """Compare investment options - returns structured data only (no LLM)."""
    try:
        options = service.get_investments(
            req.tickers, req.years, req.include_savings
        )
        if not options:
            raise HTTPException(
                status_code=400,
                detail="Unable to fetch investment data. Please try again later."
            )
        return analyzer.compare(options, req.risk_preference)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/investments/explain")
def explain_investments(req: InvestmentCompareRequest):
    """
    Explain investment comparison using LLM with guardrails.
    
    This endpoint:
    - Fetches investment data from backend
    - Creates comparison
    - Calls LLM with data-bound prompt
    - Validates output for safety
    - Returns educational explanation only
    """
    try:
        # Get backend data (with fallback handling)
        try:
            options = service.get_investments(
                req.tickers, req.years, req.include_savings
            )
        except Exception as e:
            # If fetching fails, use fallback data
            print(f"Warning: Investment fetch failed: {e}")
            options = service.get_investments(
                ["SPY"], req.years, True  # Use safe defaults
            )
        
        if not options:
            raise HTTPException(
                status_code=400,
                detail="Unable to fetch investment data. Please try again later."
            )
        
        comparison = analyzer.compare(options, req.risk_preference)

        # Build prompt with explicit data binding
        prompt = build_explain_prompt(comparison)
        
        # Create data context for validation
        data_context = DataContext(
            investments=options,
            comparison_data=comparison
        )
        
        # Call LLM with guardrails
        response = call_llm(
            system=INVESTMENT_SYSTEM_RULES, 
            user=prompt,
            temperature=0.3,  # Lower temperature for more factual responses
            max_tokens=600
        )
        
        # Validate output comprehensively
        validation_result = validate_llm_output(response, data_context)
        
        if not validation_result["is_safe"]:
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "LLM output failed safety validation",
                    "errors": validation_result["errors"],
                    "warnings": validation_result.get("warnings", [])
                }
            )
        
        # Sanitize and ensure disclaimer
        sanitized_response = sanitize_output(response)
        
        return {
            "explanation": sanitized_response,
            "disclaimer": "Educational purposes only — not financial advice.",
            "validation": {
                "safe": True,
                "warnings": validation_result.get("warnings", [])
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Error generating explanation: {str(e)}"
        print(f"Error in explain_investments: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=error_detail)


@router.post("/investments/explain-risk-return")
def explain_risk_return(req: InvestmentCompareRequest):
    """
    Explain risk vs return trade-offs for investment options.
    
    This endpoint provides educational explanations about risk and return concepts
    using only the backend-provided investment data.
    """
    try:
        # Get backend data (with fallback handling)
        try:
            options = service.get_investments(
                req.tickers, req.years, req.include_savings
            )
        except Exception as e:
            print(f"Warning: Investment fetch failed: {e}")
            options = service.get_investments(["SPY"], req.years, True)
        
        if not options:
            raise HTTPException(
                status_code=400,
                detail="Unable to fetch investment data. Please try again later."
            )
        
        # Build educational prompt
        prompt = build_risk_return_explanation_prompt(options, req.risk_preference)
        
        # Create data context for validation
        data_context = DataContext(investments=options)
        
        # Call LLM
        response = call_llm(
            system=INVESTMENT_SYSTEM_RULES,
            user=prompt,
            temperature=0.3,
            max_tokens=500
        )
        
        # Validate
        validation_result = validate_llm_output(response, data_context)
        
        if not validation_result["is_safe"]:
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "LLM output failed safety validation",
                    "errors": validation_result["errors"]
                }
            )
        
        sanitized_response = sanitize_output(response)
        
        return {
            "explanation": sanitized_response,
            "disclaimer": "Educational purposes only — not financial advice.",
            "validation": {
                "safe": True,
                "warnings": validation_result.get("warnings", [])
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error in explain_risk_return: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error generating explanation: {str(e)}")
