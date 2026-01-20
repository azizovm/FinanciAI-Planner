import sys
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.api.routes import api_router
from src.api.routes import auth_routes, financial_routes
from src.api.routes.budget import router as budget_ai_router
from src.api.routes.investments import router as investments_router
from src.ui.routes import router as ui_router
from src.services.llm_interface import LLMInterface
from openai import OpenAI

api_key = os.getenv("OPENAI_API_KEY") or "sk-dummy-key-for-testing"
client = OpenAI(api_key=api_key)
llm_service = LLMInterface(client)

# Add project root to path if running as script
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

app = FastAPI(title="FinAI planner", version="0.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static assets for the UI
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "ui" / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
else:
    print(f"Warning: Static directory not found at {STATIC_DIR}")

# UI routes (serves index.html at "/")
app.include_router(ui_router)

# Public health check for monitors and tests
@app.get("/health")
def health():
    return {"status": "ok"}


class ChatRequest(BaseModel):
    message: str
    user_id: int = 1


@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Direct endpoint for the Chatbot.
    It passes the user message to Gemini and returns the response.
    """
    try:
        # Pass the text to your LLM Interface
        # We wrap the user context in a simple dict
        user_context = {"user_id": request.user_id}

        # Get the smart answer (or Pirate story!)
        ai_response = llm_service.get_response(request.message, user_context)

        # Determine the text to return (handle different JSON structures)
        # If ai_response is a string, use it. If dict, look for keys.
        if isinstance(ai_response, dict):
            final_text = ai_response.get("advice_notes") or ai_response.get("response") or ai_response.get(
                "advice") or str(ai_response)
        else:
            final_text = str(ai_response)

        return {"response": final_text}

    except Exception as e:
        print(f"Chat Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Auth and finance endpoints
app.include_router(auth_routes.router, prefix="/auth", tags=["Authentication"])
app.include_router(financial_routes.router, prefix="/finance", tags=["Finance"])

# Core API (CRUD) exposed under /api
app.include_router(api_router, prefix="/api")

# AI/analysis endpoints aligned with the UI
app.include_router(investments_router, prefix="/api")
app.include_router(budget_ai_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    # This keeps the server running!
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)
