from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from src.db.session import get_db
from src.middleware.auth_middleware import get_current_user
from src.services.llm_interface import LLMInterface
from src.security.anonymizer import AnonymizerService

router = APIRouter()
anonymizer = AnonymizerService()

class PlaceholderAI:
    def create(self, messages, **kwargs):
        return type('MockResponse', (), {
            'choices': [type('MockChoice', (), {
                'message': type('MockMessage', (), {'content': '{"title": "Placeholder Plan"}'})
            })()]
        })()

llm_client = PlaceholderAI()
llm_service = LLMInterface(llm_client)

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

        plan = llm_service.get_structured_response(user_input, user_profile)
        return plan

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))