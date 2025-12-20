from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
from ..schemas.expense_schema import Expense, ExpenseCategory

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("/", response_model=Expense, status_code=status.HTTP_201_CREATED)
async def create_expense(expense: Expense):
    """Record a new expense"""
    # TODO: Add database logic
    return expense


@router.get("/user/{user_id}", response_model=List[Expense])
async def get_user_expenses(
    user_id: int,
    category: Optional[ExpenseCategory] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    """Get expenses for a user with optional filters"""
    # TODO: Add database logic with filters
    return []


@router.get("/{expense_id}", response_model=Expense)
async def get_expense(expense_id: int):
    """Get specific expense"""
    # TODO: Add database logic
    raise HTTPException(status_code=404, detail="Expense not found")


@router.put("/{expense_id}", response_model=Expense)
async def update_expense(expense_id: int, expense: Expense):
    """Update expense"""
    # TODO: Add database logic
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: int):
    """Delete expense"""
    # TODO: Add database logic
    pass


@router.get("/user/{user_id}/by-category")
async def get_expenses_by_category(user_id: int):
    """Get expense breakdown by category"""
    # TODO: Add aggregation logic
    return {}


@router.get("/user/{user_id}/recurring", response_model=List[Expense])
async def get_recurring_expenses(user_id: int):
    """Get all recurring expenses"""
    # TODO: Add database logic
    return []
