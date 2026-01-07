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

#TODO: Add other models (Budgets, investments... etc) after merge