from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from ..schemas.goals_schema import Goal, GoalCategory, GoalPriority
from src.db.models import Goal as dbGoal, User
from src.db.session import get_db

router = APIRouter(prefix="/goals", tags=["goals"])


@router.post("/", response_model=Goal, status_code=status.HTTP_201_CREATED)
async def create_goal(goal: Goal, db: Session = Depends(get_db)):
    """Create a new financial goal"""
    # Verify user exists
    user = db.query(User).filter(User.id == goal.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create new goal
    db_goal = dbGoal(
        user_id=goal.user_id,
        title=goal.title,
        description=goal.description,
        category=goal.category.value,
        target_amount=goal.target_amount,
        current_amount=goal.current_amount,
        target_date=goal.target_date,
        priority=goal.priority.value,
        is_completed=goal.is_completed,
        currency=goal.currency,
        monthly_contribution=goal.monthly_contribution,
        notes=goal.notes
    )
    
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    
    return db_goal


@router.get("/user/{user_id}", response_model=List[Goal])
async def get_user_goals(
    user_id: int,
    category: Optional[GoalCategory] = None,
    is_completed: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get all goals for a user"""
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Build query
    query = db.query(dbGoal).filter(dbGoal.user_id == user_id)
    
    # Apply filters
    if category is not None:
        query = query.filter(dbGoal.category == category.value)
    
    if is_completed is not None:
        query = query.filter(dbGoal.is_completed == is_completed)
    
    # Order by priority (critical -> high -> medium -> low) and target date
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    goals = query.order_by(dbGoal.target_date).all()
    
    # Sort by priority manually (since SQLAlchemy doesn't have easy CASE for ordering)
    goals.sort(key=lambda g: (priority_order.get(g.priority, 4), g.target_date))
    
    return goals


@router.get("/{goal_id}", response_model=Goal)
async def get_goal(goal_id: int, db: Session = Depends(get_db)):
    """Get specific goal"""
    db_goal = db.query(dbGoal).filter(dbGoal.id == goal_id).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return db_goal


@router.put("/{goal_id}", response_model=Goal)
async def update_goal(goal_id: int, goal: Goal, db: Session = Depends(get_db)):
    """Update goal"""
    db_goal = db.query(dbGoal).filter(dbGoal.id == goal_id).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Update fields
    update_data = goal.dict(exclude_unset=True, exclude={'user_id', 'created_at'})
    
    # Convert enums to values
    if 'category' in update_data and isinstance(update_data['category'], GoalCategory):
        update_data['category'] = update_data['category'].value
    if 'priority' in update_data and isinstance(update_data['priority'], GoalPriority):
        update_data['priority'] = update_data['priority'].value
    
    for field, value in update_data.items():
        setattr(db_goal, field, value)
    
    db_goal.updated_at = datetime.now()
    db.commit()
    db.refresh(db_goal)
    
    return db_goal


@router.patch("/{goal_id}/progress")
async def update_goal_progress(goal_id: int, amount: float, db: Session = Depends(get_db)):
    """Update goal progress (current_amount)"""
    db_goal = db.query(dbGoal).filter(dbGoal.id == goal_id).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    if amount < 0:
        raise HTTPException(status_code=400, detail="Amount cannot be negative")
    
    if amount > db_goal.target_amount:
        raise HTTPException(
            status_code=400, 
            detail=f"Amount ({amount}) cannot exceed target amount ({db_goal.target_amount})"
        )
    
    # Update current amount
    db_goal.current_amount = amount
    db_goal.updated_at = datetime.now()
    
    # Auto-complete if target reached
    if amount >= db_goal.target_amount and not db_goal.is_completed:
        db_goal.is_completed = True
        db_goal.completed_at = datetime.now()
    
    db.commit()
    db.refresh(db_goal)
    
    progress_pct = (db_goal.current_amount / db_goal.target_amount) * 100
    
    return {
        "message": "Progress updated",
        "goal_id": goal_id,
        "current_amount": db_goal.current_amount,
        "target_amount": db_goal.target_amount,
        "progress_percentage": round(progress_pct, 2),
        "is_completed": db_goal.is_completed
    }


@router.patch("/{goal_id}/complete")
async def mark_goal_complete(goal_id: int, db: Session = Depends(get_db)):
    """Mark goal as completed"""
    db_goal = db.query(dbGoal).filter(dbGoal.id == goal_id).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    if db_goal.is_completed:
        return {
            "message": "Goal already marked as complete",
            "completed_at": db_goal.completed_at
        }
    
    # Mark as completed
    db_goal.is_completed = True
    db_goal.completed_at = datetime.now()
    db_goal.updated_at = datetime.now()
    
    # Set current amount to target if not already there
    if db_goal.current_amount < db_goal.target_amount:
        db_goal.current_amount = db_goal.target_amount
    
    db.commit()
    db.refresh(db_goal)
    
    return {
        "message": "Goal marked as complete",
        "goal_id": goal_id,
        "completed_at": db_goal.completed_at,
        "final_amount": db_goal.current_amount
    }


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    """Delete goal"""
    db_goal = db.query(dbGoal).filter(dbGoal.id == goal_id).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    db.delete(db_goal)
    db.commit()
