"""
Spending Analysis Service
Squad 2: Budgeting & Expense Analysis

This service provides comprehensive spending analysis including:
- Spending pattern analysis
- Anomaly detection
- Budget vs actual comparisons
- AI-powered insights
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
import json
from src.db.models import Expense, Budget, User, Goal
import os
from openai import OpenAI
from src.services.llm_interface import LLMInterface

class MockMessage:
    def __init__(self, content): self.content = content
class MockChoice:
    def __init__(self, message): self.message = message
class MockResponse:
    def __init__(self, content): self.choices = [MockChoice(MockMessage(content))]

class MockOpenAIClient:
    def __init__(self, api_key=None): pass
    def create(self, messages, response_format=None, **kwargs):
        print("[MOCK LLM] Generating Spending Insights...")
        fake_json = json.dumps({
            "title": "Spending Analysis",
            "analysis": "You are spending 30% more on dining out than last month.",
            "tips": ["Cook at home on weekdays", "Set a weekly dining limit"],
            "contributing_factors": ["Weekend trips", "Holiday season"],
            "advice_notes": "Consider tracking daily expenses to identify small leaks."
        })
        return MockResponse(fake_json)

def get_llm_service():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or "dummy" in api_key:
        client = MockOpenAIClient()
    else:
        client = OpenAI(api_key=api_key)
    return LLMInterface(client)

class SpendingAnalyzer:
    """Service for analyzing user spending patterns and generating insights"""
    
    def __init__(self):
        self.ai_service = get_llm_service()
    
    async def analyze_spending_habits(
        self,
        db: Session,
        user_id: int,
        period: Optional[str] = "month",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive analysis of user's spending habits for a given period
        
        Args:
            db: Database session
            user_id: User identifier
            period: Time period (month, week, year)
            start_date: Optional start date
            end_date: Optional end date
            
        Returns:
            Dict containing spending analysis and AI insights
        """
        # Set date range based on period if not provided
        if not end_date:
            end_date = datetime.utcnow()
        
        if not start_date:
            if period == "month":
                start_date = end_date - timedelta(days=30)
            elif period == "week":
                start_date = end_date - timedelta(days=7)
            elif period == "year":
                start_date = end_date - timedelta(days=365)
            else:
                start_date = end_date - timedelta(days=30)
        
        # Get expenses for the period
        expenses = db.query(Expense).filter(
            and_(
                Expense.user_id == user_id,
                Expense.date >= start_date,
                Expense.date <= end_date
            )
        ).all()
        
        # Calculate totals by category
        spending_by_category = self._calculate_category_totals(expenses)
        total_spent = sum(spending_by_category.values())
        
        # Get budget information
        budgets = db.query(Budget).filter(
            and_(
                Budget.user_id == user_id,
                Budget.start_date <= end_date,
                Budget.end_date >= start_date
            )
        ).all()
        
        budget_status = self._compare_to_budget(spending_by_category, budgets)
        
        # Get user info for context
        user = db.query(User).filter(User.id == user_id).first()
        
        # Compare to previous period
        previous_start = start_date - (end_date - start_date)
        previous_spending = self._get_spending_by_category(
            db, user_id, previous_start, start_date
        )
        vs_previous = {
            cat: spending_by_category.get(cat, 0) - previous_spending.get(cat, 0)
            for cat in set(list(spending_by_category.keys()) + list(previous_spending.keys()))
        }
        
        # Essential vs non-essential breakdown
        essential_total = sum(e.amount for e in expenses if e.is_essential)
        non_essential_total = total_spent - essential_total
        
        return {
            "period": f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
            "total_spent": round(total_spent, 2),
            "essential_spending": round(essential_total, 2),
            "non_essential_spending": round(non_essential_total, 2),
            "spending_by_category": {k: round(v, 2) for k, v in spending_by_category.items()},
            "budget_status": budget_status,
            "vs_previous_period": {k: round(v, 2) for k, v in vs_previous.items()},
            "transaction_count": len(expenses),
            "average_transaction": round(total_spent / len(expenses), 2) if expenses else 0,
            "largest_expense": self._get_largest_expense(expenses),
            "most_frequent_category": self._get_most_frequent_category(expenses),
            "recurring_expenses_total": sum(e.amount for e in expenses if e.is_recurring)
        }
    
    async def detect_overspending(
        self,
        db: Session,
        user_id: int,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Detect categories where user is overspending relative to budget
        
        Args:
            db: Database session
            user_id: User identifier
            category: Optional specific category to check
            
        Returns:
            List of overspending alerts
        """
        alerts = []
        
        # Get active budgets
        current_date = datetime.utcnow()
        query = db.query(Budget).filter(
            and_(
                Budget.user_id == user_id,
                Budget.status == "active",
                Budget.start_date <= current_date,
                Budget.end_date >= current_date
            )
        )
        
        if category:
            query = query.filter(Budget.category == category)
        
        budgets = query.all()
        
        for budget in budgets:
            # Calculate actual spending
            actual_spent = db.query(func.sum(Expense.amount)).filter(
                and_(
                    Expense.user_id == user_id,
                    Expense.category == budget.category,
                    Expense.date >= budget.start_date,
                    Expense.date <= budget.end_date
                )
            ).scalar() or 0.0
            
            # Update budget's spent_amount
            budget.spent_amount = actual_spent
            
            utilization = (actual_spent / budget.allocated_amount * 100) if budget.allocated_amount > 0 else 0
            
            # Check if overspending
            if utilization >= budget.alert_threshold:
                days_remaining = (budget.end_date - current_date).days
                
                alert_level = "warning" if utilization < 100 else "critical"
                
                alerts.append({
                    "budget_id": budget.id,
                    "category": budget.category,
                    "allocated": round(budget.allocated_amount, 2),
                    "spent": round(actual_spent, 2),
                    "remaining": round(budget.allocated_amount - actual_spent, 2),
                    "utilization_percentage": round(utilization, 1),
                    "alert_level": alert_level,
                    "days_remaining": days_remaining,
                    "threshold": budget.alert_threshold
                })
        
        db.commit()
        return alerts
    
    async def identify_unusual_spending(
        self,
        db: Session,
        user_id: int,
        lookback_months: int = 3,
        threshold_stddev: float = 2.0
    ) -> List[Dict[str, Any]]:
        """
        Identify unusual spending patterns using statistical analysis
        
        Args:
            db: Database session
            user_id: User identifier
            lookback_months: Number of months to analyze
            threshold_stddev: Number of standard deviations for anomaly
            
        Returns:
            List of unusual spending patterns
        """
        anomalies = []
        
        # Get historical spending data
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=lookback_months * 30)
        
        expenses = db.query(Expense).filter(
            and_(
                Expense.user_id == user_id,
                Expense.date >= start_date,
                Expense.date <= end_date
            )
        ).all()
        
        # Group by category and month
        monthly_spending = {}
        for expense in expenses:
            month_key = expense.date.strftime("%Y-%m")
            category = expense.category
            
            if category not in monthly_spending:
                monthly_spending[category] = {}
            
            if month_key not in monthly_spending[category]:
                monthly_spending[category][month_key] = 0
            
            monthly_spending[category][month_key] += expense.amount
        
        # Analyze each category for anomalies
        current_month = end_date.strftime("%Y-%m")
        
        for category, months in monthly_spending.items():
            if current_month not in months:
                continue
            
            # Get historical values (excluding current month)
            historical = [v for k, v in months.items() if k != current_month]
            
            if len(historical) < 2:
                continue
            
            # Calculate mean and standard deviation
            mean = sum(historical) / len(historical)
            variance = sum((x - mean) ** 2 for x in historical) / len(historical)
            stddev = variance ** 0.5
            
            current_amount = months[current_month]
            
            # Check if current spending is anomalous
            if stddev > 0:
                z_score = (current_amount - mean) / stddev
                
                if abs(z_score) >= threshold_stddev:
                    # Get recent transactions for this category
                    recent_txns = [
                        {
                            "amount": e.amount,
                            "merchant": e.merchant,
                            "description": e.description,
                            "date": e.date.strftime("%Y-%m-%d")
                        }
                        for e in expenses
                        if e.category == category and e.date.month == end_date.month
                    ]
                    
                    anomalies.append({
                        "category": category,
                        "average_spending": round(mean, 2),
                        "current_spending": round(current_amount, 2),
                        "difference": round(current_amount - mean, 2),
                        "percentage_change": round((current_amount - mean) / mean * 100, 1) if mean > 0 else 0,
                        "z_score": round(z_score, 2),
                        "severity": "high" if abs(z_score) >= 3 else "moderate",
                        "recent_transactions": recent_txns[:5]
                    })
        
        return sorted(anomalies, key=lambda x: abs(x["z_score"]), reverse=True)
    
    async def generate_spending_insights_with_ai(
        self,
        db: Session,
        user_id: int,
        overspent_category: str,
        period: str = "month"
    ) -> Dict[str, Any]:
        """
        Use AI to generate personalized insights about why user overspent
        
        Args:
            db: Database session
            user_id: User identifier
            overspent_category: Category where overspending occurred
            period: Time period
            
        Returns:
            AI-generated insights and recommendations
        """
        # Gather context
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.profile:
            return {"error": "User profile not found"}
        
        # Get spending data
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30 if period == "month" else 7)
        
        spending_by_category = self._get_spending_by_category(db, user_id, start_date, end_date)
        
        # Get goals
        goals = db.query(Goal).filter(Goal.user_id == user_id).limit(3).all()
        goals_data = [
            {
                "title": g.title,
                "target_amount": g.target_amount,
                "target_date": g.target_date.strftime("%Y-%m-%d") if g.target_date else None
            }
            for g in goals
        ]
        
        # Get income (from user profile or estimate)
        # TODO: This should come from Income model once Squad 1 completes it
        user_input = f"Analyze my spending habits. I overspent on {overspent_category} this {period}."
        # Create prompt
        context_data = {
            "period": period,
            "overspent_category": overspent_category,
            "spending_breakdown": spending_by_category,
            "goals": goals_data,
            "income_estimate": 5000.0  # Default fallback
        }

        insights = self.ai_service.get_structured_response(user_input, context_data)
        
        # Parse response
        if "error" in insights:
            # Fallback if AI fails (Safety Net)
            return {
                "analysis": "Unable to generate insights at this time.",
                "tips": ["Check your budget settings", "Review recent transactions"],
                "contributing_factors": []
            }
        
        return insights
    
    def _calculate_category_totals(self, expenses: List[Expense]) -> Dict[str, float]:
        """Calculate total spending by category"""
        totals = {}
        for expense in expenses:
            category = expense.category
            if category not in totals:
                totals[category] = 0
            totals[category] += expense.amount
        return totals
    
    def _get_spending_by_category(
        self,
        db: Session,
        user_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, float]:
        """Get spending totals by category for date range"""
        expenses = db.query(Expense).filter(
            and_(
                Expense.user_id == user_id,
                Expense.date >= start_date,
                Expense.date <= end_date
            )
        ).all()
        
        return self._calculate_category_totals(expenses)
    
    def _compare_to_budget(
        self,
        spending: Dict[str, float],
        budgets: List[Budget]
    ) -> Dict[str, str]:
        """Compare actual spending to budgets"""
        status = {}
        
        for budget in budgets:
            actual = spending.get(budget.category, 0)
            allocated = budget.allocated_amount
            
            if allocated == 0:
                status[budget.category] = "no_budget"
            elif actual < allocated * 0.8:
                status[budget.category] = "on_track"
            elif actual < allocated:
                status[budget.category] = "warning"
            else:
                status[budget.category] = "exceeded"
        
        # Categories with spending but no budget
        for category in spending:
            if category not in status:
                status[category] = "no_budget"
        
        return status
    
    def _get_largest_expense(self, expenses: List[Expense]) -> Optional[Dict[str, Any]]:
        """Find the largest single expense"""
        if not expenses:
            return None
        
        largest = max(expenses, key=lambda e: e.amount)
        return {
            "amount": round(largest.amount, 2),
            "category": largest.category,
            "description": largest.description,
            "date": largest.date.strftime("%Y-%m-%d"),
            "merchant": largest.merchant
        }
    
    def _get_most_frequent_category(self, expenses: List[Expense]) -> Optional[Dict[str, Any]]:
        """Find the most frequent spending category"""
        if not expenses:
            return None
        
        category_counts = {}
        for expense in expenses:
            category = expense.category
            if category not in category_counts:
                category_counts[category] = 0
            category_counts[category] += 1
        
        if not category_counts:
            return None
        
        most_frequent = max(category_counts.items(), key=lambda x: x[1])
        return {
            "category": most_frequent[0],
            "count": most_frequent[1]
        }


# Singleton instance
spending_analyzer = SpendingAnalyzer()
