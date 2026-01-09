import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

# Add project root to path if running as script
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.api.routes.investments import router as investments_router
from src.api.routes.budget import router as budget_router
from src.ui.routes import router as ui_router

app = FastAPI(title="FinAI Planner", version="0.1")

# Static assets for the UI
# Resolve path relative to this file's location
BASE_DIR = Path(__file__).parent.parent
STATIC_DIR = BASE_DIR / "src" / "ui" / "static"

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
else:
    print(f"Warning: Static directory not found at {STATIC_DIR}")

# UI and API routes
app.include_router(ui_router)
app.include_router(investments_router, prefix="/api")
app.include_router(budget_router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok"}
