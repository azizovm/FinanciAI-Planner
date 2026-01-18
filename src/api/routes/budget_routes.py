from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ..schemas.budget_schema import Budget as BudgetSchema, BudgetRecommendation, BudgetPeriod, BudgetStatus
from src.db.models import Budget as BudgetModel
from src.db.session import get_db
from src.services.budget_service import budget_service

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_budget(budget: BudgetSchema, db: Session = Depends(get_db)):
    """Create a new budget"""
    budget_data = budget.model_dump(exclude={"created_at", "updated_at"})
    db_budget = BudgetModel(**budget_data)
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget


@router.get("/user/{user_id}")
async def get_user_budgets(
    user_id: int,
    status_filter: Optional[BudgetStatus] = None,
    db: Session = Depends(get_db)
):
    """Get all budgets for a user"""
    query = db.query(BudgetModel).filter(BudgetModel.user_id == user_id)
    
    if status_filter:
        query = query.filter(BudgetModel.status == status_filter.value)
    
    budgets = query.order_by(BudgetModel.start_date.desc()).all()
    return budgets


@router.get("/{budget_id}")
async def get_budget(budget_id: int, db: Session = Depends(get_db)):
    """Get specific budget"""
    budget = db.query(BudgetModel).filter(BudgetModel.id == budget_id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget


@router.put("/{budget_id}")
async def update_budget(budget_id: int, budget: BudgetSchema, db: Session = Depends(get_db)):
    """Update budget"""
    db_budget = db.query(BudgetModel).filter(BudgetModel.id == budget_id).first()
    if not db_budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    budget_data = budget.model_dump(exclude={"created_at"})
    budget_data["updated_at"] = datetime.utcnow()
    
    for key, value in budget_data.items():
        setattr(db_budget, key, value)
    
    db.commit()
    db.refresh(db_budget)
    return db_budget


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(budget_id: int, db: Session = Depends(get_db)):
    """Delete budget"""
    db_budget = db.query(BudgetModel).filter(BudgetModel.id == budget_id).first()
    if not db_budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    db.delete(db_budget)
    db.commit()
    return None


@router.get("/user/{user_id}/recommendations")
async def get_budget_recommendations(user_id: int, db: Session = Depends(get_db)):
    """Get AI-generated budget recommendations"""
    recommendations = await budget_service.generate_budget_recommendations(
        db, user_id, period="monthly", use_ai=True
    )
    return recommendations


@router.post("/user/{user_id}/recommendations")
async def generate_budget_recommendations(
    user_id: int,
    period: str = "monthly",
    use_ai: bool = True,
    db: Session = Depends(get_db)
):
    """Generate new budget recommendations using AI"""
    recommendations = await budget_service.generate_budget_recommendations(
        db, user_id, period, use_ai
    )
    return recommendations


@router.get("/user/{user_id}/performance")
async def get_budget_performance(user_id: int, db: Session = Depends(get_db)):
    """Get budget performance analytics"""
    performance = budget_service.get_budget_performance(db, user_id, period_months=3)
    return performance


@router.post("/user/{user_id}/optimize")
async def optimize_budget(
    user_id: int,
    target_savings_rate: float = 20.0,
    db: Session = Depends(get_db)
):
    """AI-powered budget optimization"""
    # TODO: Implement optimization logic
    return {"message": "Budget optimization coming soon"}


@router.get("/user/{user_id}/location-adjusted")
async def get_location_adjusted_budgets(
    user_id: int,
    from_city: str,
    from_country: str,
    to_city: str,
    to_country: str,
    db: Session = Depends(get_db)
):
    """Get location-adjusted budget recommendations"""
    # Get current budgets
    budgets = db.query(BudgetModel).filter(
        BudgetModel.user_id == user_id,
        BudgetModel.status == "active"
    ).all()
    
    if not budgets:
        return {"message": "No active budgets found"}
    
    # Convert to dict
    base_budget = {b.category: b.allocated_amount for b in budgets}
    
    # Adjust for location
    adjusted = budget_service.adjust_for_location(
        db, base_budget, from_city, from_country, to_city, to_country
    )
    
    return adjusted


@router.put("/{budget_id}/update-actuals")
async def update_budget_actuals(budget_id: int, db: Session = Depends(get_db)):
    """Update budget with actual spending data"""
    result = budget_service.update_budget_with_actual(db, budget_id)
    return result
