from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class IncomeFrequency(str, Enum):
    """Frequency of income receipt"""
    MONTHLY = "monthly"
    BIWEEKLY = "biweekly"
    WEEKLY = "weekly"
    ANNUAL = "annual"
    ONE_TIME = "one_time"


class IncomeSource(str, Enum):
    """Source of income"""
    SALARY = "salary"
    FREELANCE = "freelance"
    BUSINESS = "business"
    INVESTMENT = "investment"
    RENTAL = "rental"
    PENSION = "pension"
    OTHER = "other"


class Income(BaseModel):
    """Schema for user income information"""
    user_id: int = Field(..., gt=0, description="User identifier")
    amount: float = Field(..., gt=0, description="Gross income amount")
    net_amount: float = Field(..., gt=0, description="Net income after taxes")
    source: IncomeSource = Field(..., description="Source of income")
    frequency: IncomeFrequency = Field(default=IncomeFrequency.MONTHLY, description="Frequency of income")
    currency: str = Field(default="USD", description="Currency code (ISO 4217)")
    start_date: datetime = Field(default_factory=datetime.now, description="When this income started")
    end_date: Optional[datetime] = Field(None, description="When this income ends (if applicable)")
    description: Optional[str] = Field(None, max_length=500, description="Additional details about income")
    is_recurring: bool = Field(default=True, description="Whether this is recurring income")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator('net_amount')
    @classmethod
    def validate_net_amount(cls, v, info):
        """Ensure net amount doesn't exceed gross amount"""
        if 'amount' in info.data and v > info.data['amount']:
            raise ValueError('Net amount cannot exceed gross amount')
        return v

    @field_validator('end_date')
    @classmethod
    def validate_end_date(cls, v, info):
        """Ensure end date is after start date"""
        if v and 'start_date' in info.data and v < info.data['start_date']:
            raise ValueError('End date must be after start date')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "amount": 5000.0,
                "net_amount": 3800.0,
                "source": "salary",
                "frequency": "monthly",
                "currency": "USD",
                "is_recurring": True,
                "description": "Software Engineer salary"
            }
        }