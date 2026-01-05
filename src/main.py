from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import api_router
from src.api.routes import auth_routes

app = FastAPI(
    title = "FinAI planner",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")
app.include_router(auth_routes.router)

@app.get("/")
async def root():
    return {"message": "Welcome to the FinAI planner API"}