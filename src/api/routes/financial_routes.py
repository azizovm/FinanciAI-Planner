from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from src.db.session import get_db
from src.middleware.auth_middleware import get_current_user
from src.services.llm_client import call_llm
from src.security.anonymizer import AnonymizerService

router = APIRouter()
anonymizer = AnonymizerService()

@router.post("/generate-plan")
def generate_financial_plan(
        user_input: str = Body(..., embed=True),
        current_user: dict = Depends(get_current_user)
):
    try:
        user_profile = {
            "user_id": current_user.get("sub"),
            "name": current_user.get("full_name", "User"),
            "financial_goals": user_input
        }

        # Use the llm_client to generate a plan
        response = call_llm(
            system="You are a financial planning assistant. Generate a personalized financial plan.",
            user=f"User profile: {user_profile}\nInput: {user_input}",
            temperature=0.7
        )
        return {"plan": response}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))