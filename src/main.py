from fastapi import FastAPI
from src.api.routes.investments import router as investments_router

app = FastAPI(title="FinAI Planner", version="0.1")

app.include_router(investments_router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok"}
