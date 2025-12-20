from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class BudgetPeriod(str, Enum):
    """Budget time period"""
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"


class BudgetStatus(str, Enum):
    """Budget status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXCEEDED = "exceeded"
    COMPLETED = "completed"


class Budget(BaseModel):
    """Schema for budget planning and tracking"""
    user_id: int = Field(..., gt=0, description="User identifier")
    category: str = Field(..., min_length=1, max_length=100, description="Budget category (can match ExpenseCategory)")
    allocated_amount: float = Field(..., gt=0, description="Budgeted/allocated amount")
    spent_amount: float = Field(default=0.0, ge=0, description="Amount spent so far")
    period: BudgetPeriod = Field(..., description="Budget period")
    start_date: datetime = Field(default_factory=datetime.now, description="Budget period start date")
    end_date: datetime = Field(..., description="Budget period end date")
    currency: str = Field(default="USD", description="Currency code (ISO 4217)")
    status: BudgetStatus = Field(default=BudgetStatus.ACTIVE, description="Budget status")
    is_flexible: bool = Field(default=False, description="Whether budget can be adjusted automatically")
    rollover_unused: bool = Field(default=False, description="Rollover unused budget to next period")
    alert_threshold: Optional[float] = Field(default=80.0, ge=0, le=100, description="Alert when % of budget is reached")
    notes: Optional[str] = Field(None, max_length=500, description="Budget notes or strategy")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator('end_date')
    @classmethod
    def validate_end_date(cls, v, info):
        """Ensure end date is after start date"""
        if 'start_date' in info.data and v <= info.data['start_date']:
            raise ValueError('End date must be after start date')
        return v

    @field_validator('spent_amount')
    @classmethod
    def validate_spent_amount(cls, v):
        """Ensure spent amount is non-negative"""
        if v < 0:
            raise ValueError('Spent amount cannot be negative')
        return v

    @property
    def remaining_amount(self) -> float:
        """Calculate remaining budget"""
        return max(self.allocated_amount - self.spent_amount, 0.0)

    @property
    def utilization_percentage(self) -> float:
        """Calculate budget utilization percentage"""
        if self.allocated_amount == 0:
            return 0.0
        return min((self.spent_amount / self.allocated_amount) * 100, 100.0)

    @property
    def is_over_budget(self) -> bool:
        """Check if budget is exceeded"""
        return self.spent_amount > self.allocated_amount

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "category": "groceries",
                "allocated_amount": 600.0,
                "spent_amount": 450.0,
                "period": "monthly",
                "start_date": "2025-12-01T00:00:00",
                "end_date": "2025-12-31T23:59:59",
                "alert_threshold": 80.0,
                "rollover_unused": True
            }
        }


class BudgetRecommendation(BaseModel):
    """AI-generated budget recommendations"""
    user_id: int = Field(..., gt=0, description="User identifier")
    category: str = Field(..., description="Budget category")
    recommended_amount: float = Field(..., gt=0, description="AI-recommended budget amount")
    current_amount: Optional[float] = Field(None, ge=0, description="Current budget if exists")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence in recommendation (0-1)")
    reasoning: str = Field(..., description="AI explanation for this recommendation")
    based_on_factors: list[str] = Field(..., description="Factors considered (e.g., 'location', 'income', 'goals')")
    period: BudgetPeriod = Field(default=BudgetPeriod.MONTHLY)
    currency: str = Field(default="USD")
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "category": "groceries",
                "recommended_amount": 550.0,
                "current_amount": 600.0,
                "confidence_score": 0.85,
                "reasoning": "Based on San Francisco prices and your household size, $550/month is optimal",
                "based_on_factors": ["location", "household_size", "dietary_preferences", "local_prices"],
                "period": "monthly"
            }
        }
