from fastapi import APIRouter, HTTPException
from src.api.schemas.budget import BudgetAnalysisRequest
from src.services.budget_service import BudgetAnalyzer, BudgetData, ExpenseCategory
from src.prompts.budget_prompts import build_budget_analysis_prompt
from src.security.llm_guardrails import (
    validate_llm_output, 
    BUDGET_SYSTEM_RULES,
    DataContext,
    sanitize_output
)
from src.services.llm_client import call_llm

router = APIRouter(tags=["Budget"])

analyzer = BudgetAnalyzer()


@router.post("/budget/analyze")
def analyze_budget(req: BudgetAnalysisRequest):
    """Analyze user's budget and return key metrics (no LLM - pure calculation)."""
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
    """
    Get AI-powered educational budget guidance with guardrails.
    
    This endpoint:
    - Analyzes budget using backend calculations
    - Calls LLM with data-bound prompt
    - Validates output for safety (no personalized advice)
    - Returns educational guidance only
    """
    try:
        # First analyze the budget (backend calculation only)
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
        
        # Build prompt with explicit data binding
        prompt = build_budget_analysis_prompt(analysis, req.saving_goal)
        
        # Create data context for validation
        data_context = DataContext(
            investments=[],  # No investments in budget analysis
            budget_data=analysis
        )
        
        # Call LLM with budget-specific system rules
        response = call_llm(
            system=BUDGET_SYSTEM_RULES,
            user=prompt,
            temperature=0.3,  # Lower temperature for more factual responses
            max_tokens=700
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
            "analysis": analysis,
            "recommendation": sanitized_response,
            "disclaimer": "Educational purposes only — not financial advice.",
            "validation": {
                "safe": True,
                "warnings": validation_result.get("warnings", [])
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")
