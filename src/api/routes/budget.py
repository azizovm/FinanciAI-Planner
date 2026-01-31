from fastapi import APIRouter, HTTPException, Depends
from src.api.schemas.budget import BudgetAnalysisRequest
from src.services.budget_service import BudgetAnalyzer, BudgetData, ExpenseCategory
from src.services.llm_interface import LLMInterface
from openai import OpenAI
import os
import json
from src.middleware.auth_middleware import get_current_user

router = APIRouter(tags=["Budget"])

analyzer = BudgetAnalyzer()


class MockMessage:
    def __init__(self, content):
        self.content = content


class MockChoice:
    def __init__(self, message):
        self.message = message


class MockResponse:
    def __init__(self, content):
        self.choices = [MockChoice(MockMessage(content))]


class MockOpenAIClient:
    def __init__(self, api_key=None):
        self.chat = self
        self.completions = self

    def create(self, messages, response_format=None, **kwargs):
        # 1. Fake the processing time
        print("[MOCK LLM] Generating response...")

        # 2. Return the structure YOUR interface expects
        fake_json = json.dumps({
            "title": "Financial Plan (Mock)",
            "description": "This is a simulated response because no API Key was found.",
            "category": "educational_demo",
            "target_amount": 1000.0,
            "current_amount": 100.0,
            "target_date": "2026-01-01T00:00:00",
            "priority": "high",
            "monthly_contribution": 50.0,
            "advice_notes": "Great start! Since this is a test mode, try cutting down on 'testing expenses' to save more. (Educational purposes only — not financial advice.)"
        })
        return MockResponse(fake_json)


def get_llm_service():
    api_key = os.getenv("OPENAI_API_KEY")

    # LOGIC: If we don't have a real key, use the MOCK client
    if not api_key or "dummy" in api_key:
        print("⚠️ WARNING: Using Mock LLM (No valid API Key found)")
        client = MockOpenAIClient()
    else:
        print("✅ CONNECTED: Using Real OpenAI API")
        client = OpenAI(api_key=api_key)

    return LLMInterface(client)

@router.post("/budget/analyze")
def analyze_budget(req: BudgetAnalysisRequest, current_user = Depends(get_current_user)):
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
def recommend_budget(req: BudgetAnalysisRequest, service: LLMInterface = Depends(get_llm_service), current_user = Depends(get_current_user)):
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

        # --- NEW CODE STARTS HERE ---

        # 1. Prepare data for your Interface
        # We combine the User's specific goal with the Math results we just calculated
        user_input_text = (
            f"Please analyze my budget. My goal is to save {req.saving_goal}. "
            f"Current Analysis says: {analysis.get('recommendations', 'No recommendations available')}"
        )

        user_profile_context = {
            "income": req.monthly_income,
            "goal": req.saving_goal,
            "current_savings": req.current_savings,
            "risk_tolerance": req.risk_preference,
            "math_analysis": analysis  # Pass the backend math to the AI
        }

        # 2. Call your Secure Interface (Replaces call_llm, validate, sanitize)
        # This one line does the work of the 30 lines you deleted.
        result = service.get_structured_response(user_input_text, user_profile_context)

        # 3. Handle Safety Errors
        if "error" in result:
            raise HTTPException(status_code=400, detail=result)

        # --- NEW CODE ENDS HERE ---

        return {
            "analysis": analysis,
            # We now get the advice from your structured JSON result
            "recommendation": result.get("advice_notes", "No advice generated."),
            "disclaimer": "Educational purposes only — not financial advice.",
            "validation": {"safe": True}  # It wouldn't be here if it wasn't safe
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")
