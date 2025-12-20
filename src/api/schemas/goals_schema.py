from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class GoalCategory(str, Enum):
    """Category of financial goal"""
    EMERGENCY_FUND = "emergency_fund"
    RETIREMENT = "retirement"
    HOME_PURCHASE = "home_purchase"
    EDUCATION = "education"
    VACATION = "vacation"
    DEBT_PAYOFF = "debt_payoff"
    INVESTMENT = "investment"
    VEHICLE = "vehicle"
    OTHER = "other"


class GoalPriority(str, Enum):
    """Priority level of goal"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Goal(BaseModel):
    """Schema for user financial goals"""
    user_id: int = Field(..., gt=0, description="User identifier")
    title: str = Field(..., min_length=1, max_length=200, description="Goal title")
    description: str = Field(..., min_length=1, max_length=1000, description="Detailed goal description")
    category: GoalCategory = Field(..., description="Category of the goal")
    target_amount: float = Field(..., gt=0, description="Target amount to save/achieve")
    current_amount: float = Field(default=0.0, ge=0, description="Current progress amount")
    target_date: datetime = Field(..., description="Target completion date")
    priority: GoalPriority = Field(default=GoalPriority.MEDIUM, description="Goal priority")
    is_completed: bool = Field(default=False, description="Completion status")
    currency: str = Field(default="USD", description="Currency code (ISO 4217)")
    monthly_contribution: Optional[float] = Field(None, ge=0, description="Planned monthly contribution")
    notes: Optional[str] = Field(None, max_length=500, description="Additional notes")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = Field(None, description="When the goal was completed")

    @field_validator('target_date')
    @classmethod
    def validate_target_date(cls, v):
        """Ensure target date is in the future"""
        if v < datetime.now():
            raise ValueError('Target date must be in the future')
        return v

    @field_validator('current_amount')
    @classmethod
    def validate_current_amount(cls, v, info):
        """Ensure current amount doesn't exceed target"""
        if 'target_amount' in info.data and v > info.data['target_amount']:
            raise ValueError('Current amount cannot exceed target amount')
        return v

    @property
    def progress_percentage(self) -> float:
        """Calculate goal completion percentage"""
        if self.target_amount == 0:
            return 0.0
        return min((self.current_amount / self.target_amount) * 100, 100.0)

    @property
    def remaining_amount(self) -> float:
        """Calculate remaining amount to reach goal"""
        return max(self.target_amount - self.current_amount, 0.0)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "title": "Emergency Fund",
                "description": "Build 6 months emergency fund",
                "category": "emergency_fund",
                "target_amount": 20000.0,
                "current_amount": 5000.0,
                "target_date": "2026-12-31T00:00:00",
                "priority": "high",
                "monthly_contribution": 500.0
            }
        }