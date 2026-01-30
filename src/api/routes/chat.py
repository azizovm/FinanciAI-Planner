from fastapi import APIRouter, Depends
from pydantic import BaseModel
from src.services.llm_interface import LLMInterface
from src.middleware.auth_middleware import get_current_user
from src.db.models import User
import os
from openai import OpenAI

router = APIRouter(tags=["Chat"])

class ChatRequest(BaseModel):
    message: str

# Use the class you already wrote in llm_interface.py
def get_llm_service():
    # If you use Gemini, it might look like this:
    return LLMInterface()
    # Or if you use the Mock/OpenAI setup you showed earlier:
    # return LLMInterface(OpenAI(api_key=os.getenv("OPENAI_API_KEY")))

@router.post("/chat")
async def chat_endpoint(
    req: ChatRequest,
    ai_service: LLMInterface = Depends(get_llm_service),
    current_user: User = Depends(get_current_user) # <--- Auth Check
):
    # This connects the Router (Door) to the Service (Brain)
    return {"response": ai_service.get_response(req.message)}