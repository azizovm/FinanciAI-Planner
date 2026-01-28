from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from src.db.session import Base

def get_utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    date_of_birth = Column(DateTime, nullable=True)
    phone_number = Column(String, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    last_login = Column(DateTime, nullable=True)
    hashed_password = Column(String, nullable=False)
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    goals = relationship("Goal", back_populates="user")
    financial_summaries = relationship("FinancialSummaryRecord", back_populates="user")

class UserProfile(Base):
    __tablename__ = "user_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    employment_status = Column(String, nullable=True)
    occupation = Column(String, nullable=True)
    marital_status = Column(String, nullable=True)
    dependents = Column(Integer, default=0)
    household_size = Column(Integer, default=1)
    education_level = Column(String, nullable=True)
    primary_currency = Column(String, default="USD")
    risk_tolerance = Column(String, default="moderate")
    financial_literacy_level = Column(String, nullable=True)
    preferred_language = Column(String, default="en")
    timezone = Column(String, nullable=True)
    notification_preferences = Column(JSON, nullable=True)
    onboarding_completed = Column(Boolean, default=False)
    profile_completion_percentage = Column(Float, default=0.0)
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    user = relationship("User", back_populates="profile")

class Goal(Base):
    __tablename__ = "goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    category = Column(String, nullable=False)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0)
    target_date = Column(DateTime, nullable=False)
    priority = Column(String, default="medium")
    is_completed = Column(Boolean, default=False)
    currency = Column(String, default="USD")
    monthly_contribution = Column(Float, nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    completed_at = Column(DateTime, nullable=True)
    user = relationship("User", back_populates="goals")

class FinancialSummaryRecord(Base):
    __tablename__ = "financial_summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Period info
    summary_period = Column(String, nullable=False, index=True)  # "December 2025"
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    
    # Financial metrics (snapshot at time of generation)
    total_income = Column(Float, default=0.0)
    total_expenses = Column(Float, default=0.0)
    total_savings = Column(Float, default=0.0)
    savings_rate_percentage = Column(Float, default=0.0)
    total_investments = Column(Float, default=0.0)
    investment_returns = Column(Float, default=0.0)
    net_worth = Column(Float, default=0.0)
    currency = Column(String, default="USD")
    
    # AI-generated insights (stored as JSON)
    key_insights = Column(JSON, nullable=False)
    improvements = Column(JSON, nullable=False)
    achievements = Column(JSON, nullable=False)
    recommendations = Column(JSON, nullable=False)
    
    # Trends
    income_trend = Column(String, nullable=True)
    expense_trend = Column(String, nullable=True)
    savings_trend = Column(String, nullable=True)
    
    # Metadata
    generated_at = Column(DateTime, default=get_utc_now())
    is_current = Column(Boolean, default=True, index=True)  # Mark latest for each period
    
    # Relationship
    user = relationship("User", back_populates="financial_summaries")


# Squad 2: Budgeting & Expense Analysis Models
class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    description = Column(String, nullable=False)
    date = Column(DateTime, default=get_utc_now())
    payment_method = Column(String, nullable=True)
    currency = Column(String, default="USD")
    is_recurring = Column(Boolean, default=False)
    frequency = Column(String, nullable=True)
    merchant = Column(String, nullable=True)
    location = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    tags = Column(JSON, nullable=True)
    receipt_url = Column(String, nullable=True)
    is_essential = Column(Boolean, default=True)
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    user = relationship("User")


class Budget(Base):
    __tablename__ = "budgets"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category = Column(String, nullable=False)
    allocated_amount = Column(Float, nullable=False)
    spent_amount = Column(Float, default=0.0)
    period = Column(String, nullable=False)
    start_date = Column(DateTime, default=get_utc_now())
    end_date = Column(DateTime, nullable=False)
    currency = Column(String, default="USD")
    status = Column(String, default="active")
    is_flexible = Column(Boolean, default=False)
    rollover_unused = Column(Boolean, default=False)
    alert_threshold = Column(Float, default=80.0)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    user = relationship("User")


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    alert_type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    priority = Column(String, default="medium")
    status = Column(String, default="active")
    related_entity_type = Column(String, nullable=True)
    related_entity_id = Column(Integer, nullable=True)
    action_url = Column(String, nullable=True)
    action_text = Column(String, nullable=True)
    amount = Column(Float, nullable=True)
    currency = Column(String, nullable=True)
    threshold_value = Column(Float, nullable=True)
    triggered_at = Column(DateTime, default=get_utc_now())
    expires_at = Column(DateTime, nullable=True)
    read_at = Column(DateTime, nullable=True)
    dismissed_at = Column(DateTime, nullable=True)
    user = relationship("User")


class BillReminder(Base):
    __tablename__ = "bill_reminders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    bill_name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    due_date = Column(DateTime, nullable=False)
    category = Column(String, nullable=True)
    is_recurring = Column(Boolean, default=True)
    frequency = Column(String, nullable=True)
    is_paid = Column(Boolean, default=False)
    paid_date = Column(DateTime, nullable=True)
    reminder_days_before = Column(Integer, default=3)
    auto_pay_enabled = Column(Boolean, default=False)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    user = relationship("User")


class LocationData(Base):
    __tablename__ = "location_data"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    country = Column(String, nullable=False)
    country_code = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state_province = Column(String, nullable=True)
    postal_code = Column(String, nullable=True)
    currency = Column(String, default="USD")
    timezone = Column(String, nullable=True)
    is_current = Column(Boolean, default=True)
    created_at = Column(DateTime, default=get_utc_now())
    updated_at = Column(DateTime, default=get_utc_now())
    user = relationship("User")


class CostOfLivingIndex(Base):
    __tablename__ = "cost_of_living_indices"
    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("location_data.id"), nullable=True)
    country = Column(String, nullable=False)
    city = Column(String, nullable=False)
    category = Column(String, nullable=False)
    index_value = Column(Float, nullable=False)
    average_cost = Column(Float, nullable=True)
    currency = Column(String, default="USD")
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=True)
    source = Column(String, nullable=True)
    last_updated = Column(DateTime, default=get_utc_now())


class LocationPriceData(Base):
    __tablename__ = "location_price_data"
    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, nullable=False)
    city = Column(String, nullable=False)
    item_name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    unit = Column(String, nullable=True)
    min_price = Column(Float, nullable=True)
    max_price = Column(Float, nullable=True)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=True)
    source = Column(String, nullable=True)
    last_updated = Column(DateTime, default=get_utc_now())


class FinancialTip(Base):
    __tablename__ = "financial_tips"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    category = Column(String, nullable=False)
    difficulty_level = Column(String, default="beginner")
    estimated_reading_time_minutes = Column(Integer, nullable=True)
    tags = Column(JSON, nullable=True)
    is_personalized = Column(Boolean, default=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    source = Column(String, nullable=True)
    created_at = Column(DateTime, default=get_utc_now())
    user = relationship("User", foreign_keys=[user_id])

#TODO: Add other models (investments... etc) after merge
class PortfolioHolding(Base):
    __tablename__ = "portfolio_holdings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    symbol = Column(String, nullable=False, index=True)   # e.g. AAPL, SPY, SAP.DE
    name = Column(String, nullable=True)                  # optional label shown in UI
    asset_type = Column(String, nullable=False, default="stock")  # stock/etf/crypto

    quantity = Column(Float, nullable=False, default=0.0)
    avg_cost = Column(Float, nullable=True)               # optional
    currency = Column(String, nullable=False, default="EUR")

    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", foreign_keys=[user_id])