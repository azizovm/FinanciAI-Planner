from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.routes.investments import router as investments_router
from src.api.routes.budget import router as budget_router
from src.ui.routes import router as ui_router

app = FastAPI(title="FinAI Planner", version="0.1")

# Static assets for the UI
app.mount("/static", StaticFiles(directory="src/ui/static"), name="static")

# UI and API routes
app.include_router(ui_router)
app.include_router(investments_router, prefix="/api")
app.include_router(budget_router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok"}
