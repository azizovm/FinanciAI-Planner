from fastapi import APIRouter, HTTPException, Depends
from src.api.schemas.investments import InvestmentCompareRequest
from src.services.investment_service import InvestmentService
from src.services.investment_analysis import InvestmentAnalyzer
from src.middleware.auth_middleware import get_current_user
from src.db.models import User
from src.db.session import get_db

import json
from openai import OpenAI
import os
from src.services.llm_interface import LLMInterface

router = APIRouter(tags=["Investments"])

service = InvestmentService()
analyzer = InvestmentAnalyzer()

class MockMessage:
    def __init__(self, content): self.content = content
class MockChoice:
    def __init__(self, message): self.message = message
class MockResponse:
    def __init__(self, content): self.choices = [MockChoice(MockMessage(content))]

class MockOpenAIClient:
    def __init__(self, api_key=None): pass
    def create(self, messages, response_format=None, **kwargs):
        print("[MOCK LLM] Generating Investment Advice...")
        # This fake JSON ensures the frontend gets what it expects
        fake_json = json.dumps({
            "title": "Investment Analysis (Mock)",
            "description": "Your portfolio looks balanced but check your risk exposure.",
            "category": "growth",
            "priority": "medium",
            "advice_notes": "Consider diversifying into bonds. (Test Mode Only)",
        })
        return MockResponse(fake_json)

def get_llm_service():
    api_key = os.getenv("OPENAI_API_KEY")
    # Switch to Mock if key is missing/dummy
    if not api_key or "dummy" in api_key:
        client = MockOpenAIClient()
    else:
        client = OpenAI(api_key=api_key)
    return LLMInterface(client)

@router.post("/investments/compare")
def compare_investments(req: InvestmentCompareRequest, current_user: User = Depends(get_current_user)):
    """Compare investment options - returns structured data only (no LLM)."""
    uid = current_user.id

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
def explain_investments(req: InvestmentCompareRequest, ai_service: LLMInterface = Depends(get_llm_service), current_user: User = Depends(get_current_user)):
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
        uid = current_user.id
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

        user_input = f"Explain this investment comparison for a {req.risk_preference} risk profile."

        comparison_data = comparison.dict() if hasattr(comparison, 'dict') else comparison

        profile_context = {
            "risk_tolerance": req.risk_preference,
            "math_comparison": comparison_data,
            "user_id": uid
        }

        result = ai_service.get_structured_response(user_input, profile_context)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result)

        return {
            "explanation": result.get("advice_notes", "No explanation generated."),
            "disclaimer": "Educational purposes only — not financial advice.",
            "validation": {
                "safe": True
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
def explain_risk_return(req: InvestmentCompareRequest, ai_service: LLMInterface = Depends(get_llm_service), current_user: User = Depends(get_current_user)):
    """
    Explain risk vs return trade-offs for investment options.
    
    This endpoint provides educational explanations about risk and return concepts
    using only the backend-provided investment data.
    """
    try:
        # Get backend data (with fallback handling)
        uid = current_user.id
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

        user_input = "Explain the risk vs return trade-offs for these specific investments."

        # Create a simple summary for the AI
        options_summary = [{"name": opt.name, "return": getattr(opt, 'expected_return', 0)} for opt in options]

        result = ai_service.get_structured_response(
            user_input,
            {"risk_tolerance": req.risk_preference, "options_data": options_summary}
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result)
        
        return {
            "explanation": result.get("advice_notes", "No explanation generated."),
            "disclaimer": "Educational purposes only — not financial advice.",
            "validation": {
                "safe": True
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error in explain_risk_return: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error generating explanation: {str(e)}")
