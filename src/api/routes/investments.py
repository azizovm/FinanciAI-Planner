from fastapi import APIRouter, HTTPException, Depends
from src.api.schemas.investments import InvestmentCompareRequest
from src.services.investment_service import InvestmentService
from src.services.investment_analysis import InvestmentAnalyzer
from src.middleware.auth_middleware import get_current_user
from src.db.models import User

# ✅ Clean Imports: No OpenAI, no Mock classes needed here!

router = APIRouter(tags=["Investments"])

# Initialize services
service = InvestmentService()
analyzer = InvestmentAnalyzer()


@router.post("/investments/compare")
def compare_investments(
        req: InvestmentCompareRequest,
        current_user: User = Depends(get_current_user)
):
    """Compare investment options - returns structured math data."""
    try:
        options = service.get_investments(
            req.tickers, req.years, req.include_savings
        )
        if not options:
            raise HTTPException(status_code=400, detail="Unable to fetch investment data.")

        return analyzer.compare(options, req.risk_preference)

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/investments/explain")
async def explain_investments(
        req: InvestmentCompareRequest,
        current_user: User = Depends(get_current_user)
):
    """
    Explain investment comparison using LLM.
    Now much cleaner because the logic is in the Service!
    """
    try:
        # 1. Fetch Data
        options = service.get_investments(req.tickers, req.years, req.include_savings)
        if not options:
            raise HTTPException(status_code=400, detail="Unable to fetch data.")

        # 2. Run Math
        comparison = analyzer.compare(options, req.risk_preference)

        # 3. Ask AI to Explain (Calls your new function in Service)
        # We convert Pydantic models to dicts for the prompt
        comparison_data = comparison.dict() if hasattr(comparison, 'dict') else comparison
        req_data = req.dict() if hasattr(req, 'dict') else req

        ai_result = await service.explain_comparison(comparison_data, req_data)

        return ai_result

    except Exception as e:
        print(f"Error in explain_investments: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate explanation.")