import sys
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.api.routes import api_router
from src.api.routes import auth_routes, financial_routes
from src.api.routes.budget import router as budget_ai_router
from src.api.routes.investments import router as investments_router
from src.ui.routes import router as ui_router
from services.llm_interface import LLMInterface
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
