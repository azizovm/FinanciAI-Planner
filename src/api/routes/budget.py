from fastapi import APIRouter, HTTPException
from src.api.schemas.budget import BudgetAnalysisRequest
from src.services.budget_service import BudgetAnalyzer, BudgetData, ExpenseCategory
from src.prompts.budget_prompts import build_budget_analysis_prompt
from src.security.llm_guardrails import validate_llm_output, INVESTMENT_SYSTEM_RULES
from src.services.llm_client import call_llm

router = APIRouter(tags=["Budget"])

analyzer = BudgetAnalyzer()


@router.post("/budget/analyze")
def analyze_budget(req: BudgetAnalysisRequest):
    """Analyze user's budget and return key metrics."""
    try:
        # Convert request to BudgetData
        expenses = [
            ExpenseCategory(name=exp.name, amount=exp.amount)
            for exp in req.expenses
        ]
        
        budget = BudgetData(
            monthly_income=req.monthly_income,
            expenses=expenses,
            saving_goal=req.saving_goal,
            current_savings=req.current_savings,
            risk_preference=req.risk_preference
        )
        
        analysis = analyzer.analyze(budget)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/budget/recommend")
def recommend_budget(req: BudgetAnalysisRequest):
    """Get AI-powered budget recommendations and savings plan."""
    try:
        # First analyze the budget
        expenses = [
            ExpenseCategory(name=exp.name, amount=exp.amount)
            for exp in req.expenses
        ]
        
        budget = BudgetData(
            monthly_income=req.monthly_income,
            expenses=expenses,
            saving_goal=req.saving_goal,
            current_savings=req.current_savings,
            risk_preference=req.risk_preference
        )
        
        analysis = analyzer.analyze(budget)
        
        # Build prompt and call LLM
        prompt = build_budget_analysis_prompt(analysis, req.saving_goal)
        response = call_llm(system=INVESTMENT_SYSTEM_RULES, user=prompt)
        
        validate_llm_output(response)
        
        return {
            "analysis": analysis,
            "recommendation": response,
            "disclaimer": "Educational purposes only — not financial advice."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
