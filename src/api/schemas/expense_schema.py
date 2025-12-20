from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class ExpenseCategory(str, Enum):
    """Categories for expense tracking"""
    HOUSING = "housing"
    UTILITIES = "utilities"
    GROCERIES = "groceries"
    TRANSPORTATION = "transportation"
    HEALTHCARE = "healthcare"
    INSURANCE = "insurance"
    DEBT_PAYMENT = "debt_payment"
    ENTERTAINMENT = "entertainment"
    DINING = "dining"
    SHOPPING = "shopping"
    EDUCATION = "education"
    PERSONAL_CARE = "personal_care"
    TRAVEL = "travel"
    SAVINGS = "savings"
    INVESTMENT = "investment"
    GIFTS = "gifts"
    OTHER = "other"


class ExpenseFrequency(str, Enum):
    """Frequency of expense occurrence"""
    DAILY = "daily"
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"
    ONE_TIME = "one_time"


class PaymentMethod(str, Enum):
    """Payment methods"""
    CASH = "cash"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    BANK_TRANSFER = "bank_transfer"
    DIGITAL_WALLET = "digital_wallet"
    CHECK = "check"
    OTHER = "other"


class Expense(BaseModel):
    """Schema for expense tracking"""
    user_id: int = Field(..., gt=0, description="User identifier")
    amount: float = Field(..., gt=0, description="Expense amount")
    category: ExpenseCategory = Field(..., description="Expense category")
    description: str = Field(..., min_length=1, max_length=500, description="Expense description")
    date: datetime = Field(default_factory=datetime.now, description="Date of expense")
    payment_method: Optional[PaymentMethod] = Field(None, description="How the expense was paid")
    currency: str = Field(default="USD", description="Currency code (ISO 4217)")
    is_recurring: bool = Field(default=False, description="Whether this is a recurring expense")
    frequency: Optional[ExpenseFrequency] = Field(None, description="Frequency if recurring")
    merchant: Optional[str] = Field(None, max_length=200, description="Merchant or vendor name")
    location: Optional[str] = Field(None, max_length=200, description="Location of purchase")
    notes: Optional[str] = Field(None, max_length=500, description="Additional notes")
    tags: Optional[list[str]] = Field(default=None, description="Custom tags for categorization")
    receipt_url: Optional[str] = Field(None, description="URL to receipt image/document")
    is_essential: bool = Field(default=True, description="Whether this is an essential expense")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @field_validator('frequency')
    @classmethod
    def validate_frequency(cls, v, info):
        """Ensure frequency is set for recurring expenses"""
        if info.data.get('is_recurring') and not v:
            raise ValueError('Frequency must be specified for recurring expenses')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "amount": 85.50,
                "category": "groceries",
                "description": "Weekly grocery shopping",
                "payment_method": "credit_card",
                "merchant": "Whole Foods",
                "is_recurring": True,
                "frequency": "weekly",
                "is_essential": True
            }
        }
