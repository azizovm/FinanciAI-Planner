from fastapi import APIRouter
from .user_routes import router as user_router
from .income_routes import router as income_router
from .expense_routes import router as expense_router
from .budget_routes import router as budget_router
from .goals_routes import router as goals_router
from .location_routes import router as location_router
from .alert_routes import router as alert_router
from .portfolio import router as portfolio_router


# Create main API router
api_router = APIRouter()

# Include all routers
api_router.include_router(user_router)
api_router.include_router(income_router)
api_router.include_router(expense_router)
api_router.include_router(budget_router)
api_router.include_router(goals_router)
api_router.include_router(location_router)
api_router.include_router(alert_router)
api_router.include_router(portfolio_router)

