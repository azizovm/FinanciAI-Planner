from fastapi import APIRouter, HTTPException, status
from typing import List
from ..schemas.income_schema import Income, IncomeFrequency, IncomeSource

router = APIRouter(prefix="/income", tags=["income"])


@router.post("/", response_model=Income, status_code=status.HTTP_201_CREATED)
async def create_income(income: Income):
    """Add new income source"""
    # TODO: Add database logic
    return income


@router.get("/user/{user_id}", response_model=List[Income])
async def get_user_incomes(user_id: int):
    """Get all income sources for a user"""
    # TODO: Add database logic
    return []


@router.get("/{income_id}", response_model=Income)
async def get_income(income_id: int):
    """Get specific income record"""
    # TODO: Add database logic
    raise HTTPException(status_code=404, detail="Income not found")


@router.put("/{income_id}", response_model=Income)
async def update_income(income_id: int, income: Income):
    """Update income information"""
    # TODO: Add database logic
    return income


@router.delete("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_income(income_id: int):
    """Delete income record"""
    # TODO: Add database logic
    pass


@router.get("/user/{user_id}/total")
async def get_total_income(user_id: int, period: str = "monthly"):
    """Calculate total income for user by period"""
    # TODO: Add calculation logic
    return {"total_income": 0.0, "period": period, "currency": "USD"}
