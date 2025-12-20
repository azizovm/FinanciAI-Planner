from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from ..schemas.goals_schema import Goal, GoalCategory, GoalPriority

router = APIRouter(prefix="/goals", tags=["goals"])


@router.post("/", response_model=Goal, status_code=status.HTTP_201_CREATED)
async def create_goal(goal: Goal):
    """Create a new financial goal"""
    # TODO: Add database logic
    return goal


@router.get("/user/{user_id}", response_model=List[Goal])
async def get_user_goals(
    user_id: int,
    category: Optional[GoalCategory] = None,
    is_completed: Optional[bool] = None
):
    """Get all goals for a user"""
    # TODO: Add database logic
    return []


@router.get("/{goal_id}", response_model=Goal)
async def get_goal(goal_id: int):
    """Get specific goal"""
    # TODO: Add database logic
    raise HTTPException(status_code=404, detail="Goal not found")


@router.put("/{goal_id}", response_model=Goal)
async def update_goal(goal_id: int, goal: Goal):
    """Update goal"""
    # TODO: Add database logic
    return goal


@router.patch("/{goal_id}/progress")
async def update_goal_progress(goal_id: int, amount: float):
    """Update goal progress (current_amount)"""
    # TODO: Add database logic
    return {"message": "Progress updated", "amount": amount}


@router.patch("/{goal_id}/complete")
async def mark_goal_complete(goal_id: int):
    """Mark goal as completed"""
    # TODO: Add database logic
    return {"message": "Goal marked as complete"}


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(goal_id: int):
    """Delete goal"""
    # TODO: Add database logic
    pass
