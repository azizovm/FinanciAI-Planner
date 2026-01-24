import re
from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum
from zxcvbn import zxcvbn


class UserStatus(str, Enum):
    """User account status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"


class EmploymentStatus(str, Enum):
    """Employment status"""
    EMPLOYED = "employed"
    SELF_EMPLOYED = "self_employed"
    UNEMPLOYED = "unemployed"
    STUDENT = "student"
    RETIRED = "retired"
    OTHER = "other"


class MaritalStatus(str, Enum):
    """Marital status"""
    SINGLE = "single"
    MARRIED = "married"
    DIVORCED = "divorced"
    WIDOWED = "widowed"
    PARTNERED = "partnered"


class User(BaseModel):
    """Schema for user profile"""
    user_id: Optional[int] = Field(None, gt=0, description="User identifier (auto-generated)")
    email: EmailStr = Field(..., description="User email address")
    full_name: str = Field(..., min_length=1, max_length=200, description="Full name")
    date_of_birth: Optional[datetime] = Field(None, description="Date of birth")
    phone_number: Optional[str] = Field(None, max_length=20, description="Phone number")
    status: UserStatus = Field(default=UserStatus.ACTIVE, description="Account status")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")

    @property
    def age(self) -> Optional[int]:
        """Calculate age from date of birth"""
        if not self.date_of_birth:
            return None
        today = datetime.now()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "full_name": "John Doe",
                "date_of_birth": "1990-05-15T00:00:00",
                "phone_number": "+1-555-0123"
            }
        }


class UserProfile(BaseModel):
    """Extended user profile with financial preferences"""
    user_id: int = Field(..., gt=0, description="User identifier")
    employment_status: Optional[EmploymentStatus] = Field(None, description="Current employment status")
    occupation: Optional[str] = Field(None, max_length=200, description="Job title or occupation")
    marital_status: Optional[MaritalStatus] = Field(None, description="Marital status")
    dependents: int = Field(default=0, ge=0, description="Number of dependents")
    household_size: int = Field(default=1, ge=1, description="Total household size")
    education_level: Optional[str] = Field(None, max_length=100, description="Highest education level")
    
    # Financial preferences
    primary_currency: str = Field(default="USD", description="Preferred currency")
    risk_tolerance: str = Field(default="moderate", description="Investment risk tolerance")
    financial_literacy_level: Optional[str] = Field(None, description="Self-assessed financial knowledge (beginner/intermediate/advanced)")
    
    # Preferences
    preferred_language: str = Field(default="en", description="Language preference (ISO code)")
    timezone: Optional[str] = Field(None, description="User timezone")
    notification_preferences: Optional[dict] = Field(None, description="Notification settings")
    
    # Metadata
    onboarding_completed: bool = Field(default=False, description="Whether user completed onboarding")
    profile_completion_percentage: Optional[float] = Field(None, ge=0, le=100, description="Profile completeness")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "employment_status": "employed",
                "occupation": "Software Engineer",
                "marital_status": "single",
                "dependents": 0,
                "household_size": 1,
                "education_level": "Bachelor's Degree",
                "risk_tolerance": "moderate",
                "financial_literacy_level": "intermediate",
                "onboarding_completed": True
            }
        }


class FinancialSummary(BaseModel):
    """AI-generated financial summary for user"""
    user_id: int = Field(..., gt=0, description="User identifier")
    summary_period: str = Field(..., description="Period of summary (e.g., 'December 2025', 'Q4 2025')")
    total_income: float = Field(default=0.0, ge=0, description="Total income for period")
    total_expenses: float = Field(default=0.0, ge=0, description="Total expenses for period")
    total_savings: float = Field(default=0.0, description="Net savings (income - expenses)")
    savings_rate_percentage: float = Field(default=0.0, ge=0, le=100, description="Savings rate (%)")
    total_investments: float = Field(default=0.0, ge=0, description="Total investment value")
    investment_returns: float = Field(default=0.0, description="Investment gains/losses")
    net_worth: float = Field(default=0.0, description="Estimated net worth")
    currency: str = Field(default="USD")
    
    # AI-generated insights
    key_insights: list[str] = Field(default=[], description="Key financial insights")
    improvements: list[str] = Field(default=[], description="Areas of improvement")
    achievements: list[str] = Field(default=[], description="Financial achievements")
    recommendations: list[str] = Field(default=[], description="Personalized recommendations")
    
    # Trends
    income_trend: Optional[str] = Field(None, description="Income trend (increasing/decreasing/stable)")
    expense_trend: Optional[str] = Field(None, description="Expense trend")
    savings_trend: Optional[str] = Field(None, description="Savings trend")
    
    generated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "summary_period": "December 2025",
                "total_income": 5000.0,
                "total_expenses": 3200.0,
                "total_savings": 1800.0,
                "savings_rate_percentage": 36.0,
                "total_investments": 25000.0,
                "investment_returns": 1250.0,
                "net_worth": 45000.0,
                "key_insights": [
                    "Your savings rate improved by 10% this month",
                    "Transportation costs decreased by 15%"
                ],
                "improvements": ["Consider increasing emergency fund", "Reduce dining expenses"],
                "achievements": ["Met your monthly savings goal", "Paid off credit card debt"],
                "recommendations": ["Invest additional savings in ETFs", "Review subscription services"],
                "income_trend": "stable",
                "expense_trend": "decreasing",
                "savings_trend": "increasing"
            }
        }

class CreateUser(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    full_name: str = Field(..., min_length=1, max_length=200, description="Full name")

    @field_validator("password")
    @classmethod
    def validate_pwd_strength(cls, pwd: str):
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", pwd):
            raise ValueError("Password must contain at least one special character like !@#$,.")

        strength = zxcvbn(pwd)
        pwd_score = strength["score"]

        if pwd_score < 3:
            warning = strength["feedback"]["warning"]
            if not warning:
                warning = "Password is common or weak"
            raise ValueError(f"Invalid Password: {warning}")

        return pwd

    class Config:
        json_schema_extra = {
            "example": {
                "email": "newuser@example.com",
                "password": "securePassword123.",
                "full_name": "Alice Smith"
            }
        }
class LoginUser(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securePassword123."
            }
        }
