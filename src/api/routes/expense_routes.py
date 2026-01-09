from fastapi import APIRouter, HTTPException, status, Query, Depends
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from ..schemas.expense_schema import Expense as ExpenseSchema, ExpenseCategory
from src.db.models import Expense as ExpenseModel
from src.db.session import get_db
from src.services.spending_analyzer import spending_analyzer

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_expense(expense: ExpenseSchema, db: Session = Depends(get_db)):
    """Record a new expense"""
    expense_data = expense.model_dump(exclude={"created_at", "updated_at"})
    db_expense = ExpenseModel(**expense_data)
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


@router.get("/user/{user_id}")
async def get_user_expenses(
    user_id: int,
    category: Optional[ExpenseCategory] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get expenses for a user with optional filters"""
    query = db.query(ExpenseModel).filter(ExpenseModel.user_id == user_id)
    
    if category:
        query = query.filter(ExpenseModel.category == category.value)
    if start_date:
        query = query.filter(ExpenseModel.date >= start_date)
    if end_date:
        query = query.filter(ExpenseModel.date <= end_date)
    
    expenses = query.order_by(ExpenseModel.date.desc()).all()
    return expenses


@router.get("/{expense_id}")
async def get_expense(expense_id: int, db: Session = Depends(get_db)):
    """Get specific expense"""
    expense = db.query(ExpenseModel).filter(ExpenseModel.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.put("/{expense_id}")
async def update_expense(expense_id: int, expense: ExpenseSchema, db: Session = Depends(get_db)):
    """Update expense"""
    db_expense = db.query(ExpenseModel).filter(ExpenseModel.id == expense_id).first()
    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    expense_data = expense.model_dump(exclude={"created_at"})
    expense_data["updated_at"] = datetime.utcnow()
    
    for key, value in expense_data.items():
        setattr(db_expense, key, value)
    
    db.commit()
    db.refresh(db_expense)
    return db_expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    """Delete expense"""
    db_expense = db.query(ExpenseModel).filter(ExpenseModel.id == expense_id).first()
    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    db.delete(db_expense)
    db.commit()
    return None


@router.get("/user/{user_id}/by-category")
async def get_expenses_by_category(user_id: int, db: Session = Depends(get_db)):
    """Get expense breakdown by category"""
    results = db.query(
        ExpenseModel.category,
        func.sum(ExpenseModel.amount).label("total"),
        func.count(ExpenseModel.id).label("count")
    ).filter(
        ExpenseModel.user_id == user_id
    ).group_by(
        ExpenseModel.category
    ).all()
    
    return {
        result.category: {
            "total": float(result.total),
            "count": result.count
        }
        for result in results
    }


@router.get("/user/{user_id}/recurring")
async def get_recurring_expenses(user_id: int, db: Session = Depends(get_db)):
    """Get all recurring expenses"""
    expenses = db.query(ExpenseModel).filter(
        and_(
            ExpenseModel.user_id == user_id,
            ExpenseModel.is_recurring == True
        )
    ).order_by(ExpenseModel.date.desc()).all()
    
    return expenses


@router.get("/user/{user_id}/analysis")
async def get_spending_analysis(
    user_id: int,
    period: str = "month",
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get AI-powered spending analysis for user"""
    analysis = await spending_analyzer.analyze_spending_habits(
        db, user_id, period, start_date, end_date
    )
    return analysis


@router.post("/user/{user_id}/analyze-period")
async def analyze_spending_period(
    user_id: int,
    overspent_category: str,
    period: str = "month",
    db: Session = Depends(get_db)
):
    """Get AI insights for a specific spending category"""
    insights = await spending_analyzer.generate_spending_insights_with_ai(
        db, user_id, overspent_category, period
    )
    return insights
