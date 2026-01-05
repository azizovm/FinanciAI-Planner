from fastapi import APIRouter, HTTPException
from src.api.schemas.investments import InvestmentCompareRequest
from src.services.investment_service import InvestmentService
from src.services.investment_analysis import InvestmentAnalyzer
from src.prompts.investment_prompts import build_explain_prompt
from src.security.llm_guardrails import validate_llm_output, INVESTMENT_SYSTEM_RULES
from src.services.llm_client import call_llm

router = APIRouter(tags=["Investments"])

service = InvestmentService()
analyzer = InvestmentAnalyzer()


@router.post("/investments/compare")
def compare_investments(req: InvestmentCompareRequest):
    try:
        options = service.get_investments(
            req.tickers, req.years, req.include_savings
        )
        return analyzer.compare(options, req.risk_preference)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/investments/explain")
def explain_investments(req: InvestmentCompareRequest):
    options = service.get_investments(
        req.tickers, req.years, req.include_savings
    )
    comparison = analyzer.compare(options, req.risk_preference)

    prompt = build_explain_prompt(comparison)
    response = call_llm(system=INVESTMENT_SYSTEM_RULES, user=prompt)

    validate_llm_output(response)

    return {
        "explanation": response,
        "disclaimer": "Educational purposes only — not financial advice."
    }
