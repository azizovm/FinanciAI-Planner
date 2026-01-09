from src.db.session import get_db
from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from datetime import datetime
from ..schemas.user_schema import (
    User, UserProfile, FinancialSummary,
    UserStatus, EmploymentStatus, MaritalStatus
)
from src.db.models import User as dbUser, UserProfile as dbUserProfile, FinancialSummaryRecord
from src.services.financial_summary_service import financial_summary_service

router = APIRouter(prefix="/users", tags=["users"])

# No longer needed as user creation is handled in auth_routes.py

# @router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
# async def create_user(user: User):
#     """Create a new user account"""
#     # TODO: Add database logic
#     return user


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.put("/{user_id}", response_model=User)
async def update_user(user_id: int, user: User, db: Session = Depends(get_db)):
    """Update user information"""
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update only the fields that are provided
    update_data = user.dict(exclude_unset=True, exclude={'user_id', 'created_at'})
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db_user.updated_at = datetime.now()
    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete user account"""
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Delete associated profile first (if cascade is not set)
    if db_user.profile:
        db.delete(db_user.profile)
    
    # Delete the user
    db.delete(db_user)
    db.commit()


@router.get("/{user_id}/profile", response_model=UserProfile)
async def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    """Get user profile"""
    # First check if user exists
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get the profile
    db_profile = db.query(dbUserProfile).filter(dbUserProfile.user_id == user_id).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return db_profile


@router.put("/{user_id}/profile", response_model=UserProfile)
async def update_user_profile(user_id: int, profile: UserProfile, db: Session = Depends(get_db)):
    """Update user profile"""
    # Check if user exists
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get existing profile
    db_profile = db.query(dbUserProfile).filter(dbUserProfile.user_id == user_id).first()
    
    if not db_profile:
        # Create new profile if doesn't exist
        db_profile = dbUserProfile(user_id=user_id)
        db.add(db_profile)
    
    # Update profile fields
    update_data = profile.dict(exclude_unset=True, exclude={'user_id', 'created_at'})
    for field, value in update_data.items():
        setattr(db_profile, field, value)
    
    db_profile.updated_at = datetime.now()
    db.commit()
    db.refresh(db_profile)
    return db_profile


@router.get("/{user_id}/financial-summary", response_model=FinancialSummary)
async def get_financial_summary(
    user_id: int,
    period: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get financial summary from database (if exists)"""
    # Check if user exists
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    period = period or datetime.now().strftime("%B %Y")
    
    # Query the most recent summary for the period
    summary = db.query(FinancialSummaryRecord).filter(
        FinancialSummaryRecord.user_id == user_id,
        FinancialSummaryRecord.summary_period == period,
        FinancialSummaryRecord.is_current == True
    ).first()
    
    if not summary:
        raise HTTPException(
            status_code=404, 
            detail=f"No financial summary found for {period}. Generate one first using POST endpoint."
        )
    
    return summary


@router.post("/{user_id}/financial-summary", response_model=FinancialSummary)
async def generate_financial_summary(
    user_id: int,
    period: Optional[str] = None,
    force: bool = False,
    db: Session = Depends(get_db)
):
    """Generate new financial summary using AI"""
    # Check if user exists
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate the summary using the financial summary service
    summary_data = await financial_summary_service.generate_summary(
        user_id=user_id,
        db=db,
        period=period,
        force_regenerate=force
    )
    
    return summary_data


@router.get("/{user_id}/financial-summaries", response_model=List[FinancialSummary])
async def get_all_summaries(
    user_id: int,
    limit: int = 12,
    db: Session = Depends(get_db)
):
    """Get historical financial summaries for a user"""
    # Check if user exists
    db_user = db.query(dbUser).filter(dbUser.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all current summaries, ordered by most recent first
    summaries = db.query(FinancialSummaryRecord).filter(
        FinancialSummaryRecord.user_id == user_id,
        FinancialSummaryRecord.is_current == True
    ).order_by(
        FinancialSummaryRecord.period_end.desc()
    ).limit(limit).all()
    
    return summaries
