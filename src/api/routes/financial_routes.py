from fastapi import APIRouter, Depends, HTTPException, Body
from src.middleware.auth_middleware import get_current_user
import os
import json
from openai import OpenAI
from src.services.llm_interface import LLMInterface

router = APIRouter()

class MockMessage:
    def __init__(self, content): self.content = content
class MockChoice:
    def __init__(self, message): self.message = message
class MockResponse:
    def __init__(self, content): self.choices = [MockChoice(MockMessage(content))]

class MockOpenAIClient:
    def __init__(self, api_key=None): pass
    def create(self, messages, response_format=None, **kwargs):
        print("[MOCK LLM] Generating Financial Plan...")
        # Return a structured mock plan
        fake_json = json.dumps({
            "title": "Personalized Financial Plan (Mock)",
            "summary": "Based on your goals, we recommend a balanced approach.",
            "steps": [
                {"step": 1, "action": "Build emergency fund", "status": "pending"},
                {"step": 2, "action": "Maximize employer match", "status": "pending"}
            ],
            "advice_notes": "This is a simulated plan for testing purposes. No real financial data was processed."
        })
        return MockResponse(fake_json)

def get_llm_service():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or "dummy" in api_key:
        client = MockOpenAIClient()
    else:
        client = OpenAI(api_key=api_key)
    return LLMInterface(client)

@router.post("/generate-plan")
def generate_financial_plan(
        user_input: str = Body(..., embed=True),
        current_user: dict = Depends(get_current_user),
        ai_service: LLMInterface = Depends(get_llm_service)
):
    try:
        user_profile = {
            "user_id_hash": str(hash(current_user.get("sub", "unknown"))),
            "name": current_user.get("full_name", "User"),
            "financial_goals": user_input
        }

        # Use the llm_client to generate a plan
        result = ai_service.get_structured_response(
            user_input_text=f"Create a financial plan for: {user_input}",
            user_context=user_profile
        )

        # Check for errors/refusals
        if "error" in result:
            raise HTTPException(status_code=400, detail=result)

        return {"plan": result}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))