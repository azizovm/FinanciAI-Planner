from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class AlertType(str, Enum):
    """Types of financial alerts"""
    BUDGET_EXCEEDED = "budget_exceeded"
    BUDGET_WARNING = "budget_warning"
    BILL_DUE = "bill_due"
    GOAL_MILESTONE = "goal_milestone"
    GOAL_ACHIEVED = "goal_achieved"
    UNUSUAL_SPENDING = "unusual_spending"
    INVESTMENT_CHANGE = "investment_change"
    SAVINGS_MILESTONE = "savings_milestone"
    LOW_BALANCE = "low_balance"
    MARKET_OPPORTUNITY = "market_opportunity"
    FINANCIAL_TIP = "financial_tip"
    OTHER = "other"


class AlertPriority(str, Enum):
    """Alert priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class AlertStatus(str, Enum):
    """Alert status"""
    ACTIVE = "active"
    READ = "read"
    DISMISSED = "dismissed"
    ARCHIVED = "archived"


class Alert(BaseModel):
    """Schema for smart alerts and notifications"""
    user_id: int = Field(..., gt=0, description="User identifier")
    alert_type: AlertType = Field(..., description="Type of alert")
    title: str = Field(..., min_length=1, max_length=200, description="Alert title")
    message: str = Field(..., min_length=1, max_length=1000, description="Detailed alert message")
    priority: AlertPriority = Field(default=AlertPriority.MEDIUM, description="Alert priority")
    status: AlertStatus = Field(default=AlertStatus.ACTIVE, description="Alert status")
    
    # Context
    related_entity_type: Optional[str] = Field(None, description="Type of related entity (e.g., 'budget', 'goal', 'expense')")
    related_entity_id: Optional[int] = Field(None, description="ID of related entity")
    action_url: Optional[str] = Field(None, description="Deep link to take action")
    action_text: Optional[str] = Field(None, description="Text for action button (e.g., 'Review Budget')")
    
    # Data
    amount: Optional[float] = Field(None, description="Relevant amount (if applicable)")
    currency: Optional[str] = Field(None, description="Currency code")
    threshold_value: Optional[float] = Field(None, description="Threshold that triggered alert")
    
    # Timing
    triggered_at: datetime = Field(default_factory=datetime.now, description="When alert was created")
    expires_at: Optional[datetime] = Field(None, description="When alert expires")
    read_at: Optional[datetime] = Field(None, description="When alert was read")
    dismissed_at: Optional[datetime] = Field(None, description="When alert was dismissed")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "alert_type": "budget_warning",
                "title": "Grocery Budget Alert",
                "message": "You've used 85% of your monthly grocery budget with 10 days remaining",
                "priority": "medium",
                "related_entity_type": "budget",
                "related_entity_id": 5,
                "action_text": "Review Grocery Budget",
                "amount": 510.0,
                "currency": "USD",
                "threshold_value": 80.0
            }
        }


class Notification(BaseModel):
    """Schema for user notifications"""
    user_id: int = Field(..., gt=0, description="User identifier")
    title: str = Field(..., min_length=1, max_length=200, description="Notification title")
    body: str = Field(..., min_length=1, max_length=500, description="Notification body")
    notification_type: str = Field(..., description="Type of notification")
    is_read: bool = Field(default=False, description="Read status")
    sent_via: Optional[list[str]] = Field(None, description="Channels used (e.g., ['email', 'push', 'in_app'])")
    data: Optional[dict] = Field(None, description="Additional data payload")
    created_at: datetime = Field(default_factory=datetime.now)
    read_at: Optional[datetime] = Field(None, description="When notification was read")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "title": "Monthly Financial Summary Ready",
                "body": "Your December financial summary is now available",
                "notification_type": "summary",
                "sent_via": ["email", "push"],
                "is_read": False
            }
        }


class FinancialTip(BaseModel):
    """AI-generated financial education tips"""
    tip_id: Optional[int] = Field(None, description="Tip identifier")
    title: str = Field(..., min_length=1, max_length=200, description="Tip title")
    content: str = Field(..., min_length=10, max_length=2000, description="Detailed tip content")
    category: str = Field(..., description="Category (e.g., 'budgeting', 'investing', 'saving')")
    difficulty_level: str = Field(default="beginner", description="Difficulty level (beginner/intermediate/advanced)")
    estimated_reading_time_minutes: Optional[int] = Field(None, ge=1, description="Reading time in minutes")
    tags: Optional[list[str]] = Field(None, description="Tags for categorization")
    is_personalized: bool = Field(default=False, description="Whether tip is personalized to user")
    user_id: Optional[int] = Field(None, description="User ID if personalized")
    source: Optional[str] = Field(None, description="Source of tip (if not AI-generated)")
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "The 50/30/20 Budget Rule",
                "content": "A simple budgeting method: allocate 50% of income to needs, 30% to wants, and 20% to savings and debt repayment...",
                "category": "budgeting",
                "difficulty_level": "beginner",
                "estimated_reading_time_minutes": 3,
                "tags": ["budgeting", "savings", "basics"],
                "is_personalized": False
            }
        }


class BillReminder(BaseModel):
    """Schema for bill payment reminders"""
    user_id: int = Field(..., gt=0, description="User identifier")
    bill_name: str = Field(..., min_length=1, max_length=200, description="Bill name (e.g., 'Electricity', 'Rent')")
    amount: float = Field(..., gt=0, description="Bill amount")
    currency: str = Field(default="USD", description="Currency code")
    due_date: datetime = Field(..., description="Bill due date")
    category: Optional[str] = Field(None, description="Bill category")
    is_recurring: bool = Field(default=True, description="Whether bill is recurring")
    frequency: Optional[str] = Field(None, description="Frequency if recurring (e.g., 'monthly', 'quarterly')")
    is_paid: bool = Field(default=False, description="Payment status")
    paid_date: Optional[datetime] = Field(None, description="When bill was paid")
    reminder_days_before: int = Field(default=3, ge=0, description="Days before due date to send reminder")
    auto_pay_enabled: bool = Field(default=False, description="Whether auto-pay is set up")
    notes: Optional[str] = Field(None, max_length=500, description="Additional notes")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "bill_name": "Electricity Bill",
                "amount": 120.50,
                "due_date": "2026-01-15T00:00:00",
                "category": "utilities",
                "is_recurring": True,
                "frequency": "monthly",
                "reminder_days_before": 3,
                "auto_pay_enabled": False
            }
        }
