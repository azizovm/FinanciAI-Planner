import os
import sys
import traceback
from pathlib import Path

# Ensure the project root is importable when running this file directly
# (e.g., `python src/main.py`). For `uvicorn src.main:app`, prefer running
# from the project root or pass `--app-dir .`.
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fastapi import FastAPI, Request
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.responses import JSONResponse

from openai import OpenAI
from pydantic import BaseModel

from src.api.routes import api_router
from src.api.routes import auth_routes, financial_routes
from src.api.routes.budget import router as budget_ai_router
from src.api.routes.investments import router as investments_router
from src.api.routes.portfolio import router as portfolio_router
from src.services.llm_interface import LLMInterface
from src.api.routes import chat


from src.db.session import engine, Base

# 2. Import the models so Python finds the table definitions
from src.db import models

# 3. Create the tables
Base.metadata.create_all(bind=engine)
print("✅ Database tables checked/created.")

api_key = os.getenv("OPENAI_API_KEY") or "sk-dummy-key-for-testing"
client = OpenAI(api_key=api_key)
llm_service = LLMInterface(client)

app = FastAPI(title="FinAI planner", version="0.1")

app.include_router(chat.router, prefix="/api")

if os.getenv("DEBUG_ERRORS", "0") == "1":
    @app.exception_handler(Exception)
    async def _unhandled_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "detail": str(exc),
                "type": exc.__class__.__name__,
                "traceback": "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
            },
        )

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

# UI pages
TEMPLATES_DIR = BASE_DIR / "ui" / "templates"

def _read_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")

@app.get("/", response_class=HTMLResponse)
def welcome_page():
    return _read_template("welcome.html")

@app.get("/login", response_class=HTMLResponse)
def login_page():
    return _read_template("login.html")

@app.get("/signup", response_class=HTMLResponse)
def signup_page():
    return _read_template("signup.html")

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page():
    return _read_template("index.html")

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

app.include_router(portfolio_router, prefix="/portfolio", tags=["Portfolio"])


if __name__ == "__main__":
    import uvicorn
    # This keeps the server running!
    port = int(os.getenv("PORT", "8001"))
    uvicorn.run("src.main:app", host="127.0.0.1", port=port, reload=True)