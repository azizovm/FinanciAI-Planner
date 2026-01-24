"""
Financial Summary Service

Generates AI-powered financial summaries for users based on their
financial data, profile, and transaction history.
"""

from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from dateutil.relativedelta import relativedelta
import json
import calendar
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def get_llm_service():
    """Initialize Gemini AI service"""
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            genai.configure(api_key=api_key)
            # Use gemini-flash-latest
            model = genai.GenerativeModel('gemini-flash-latest')
            print("🟢 Financial Summary: Connected to Google Gemini")
            return model
        except Exception as e:
            print(f"❌ Gemini Error: {e}")
            return None
    else:
        print("⚠️ GEMINI_API_KEY not found in .env")
        return None

class FinancialSummaryService:
    """Service for generating AI-powered financial summaries"""
    
    def __init__(self):
        self.llm_model = get_llm_service()
        self.prompt_template = self._load_prompt_template()
    
    def _load_prompt_template(self) -> str:
        """Load the financial summary prompt template"""
        prompt_path = Path(__file__).parent.parent / "prompts" / "financial_summary.txt"
        try:
            with open(prompt_path, 'r') as f:
                return f.read()
        except FileNotFoundError:
            print(f"⚠️ Prompt template not found at {prompt_path}")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Fallback prompt if file not found"""
        return """You are a professional financial advisor. Generate a financial summary with:
        1. key_insights (3-5 points)
        2. improvements (2-4 points)
        3. achievements (2-4 points)
        4. recommendations (3-5 points)
        5. income_trend, expense_trend, savings_trend with explanations
        
        Return JSON format only."""

    
    def _gather_financial_data(
        self, 
        user_id: int, 
        db: Session,
        period: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Gather all necessary financial data for the summary
        
        Args:
            user_id: User identifier
            db: Database session
            period: Time period for summary (e.g., "December 2025")
        
        Returns:
            Dictionary with all financial metrics
        """
        from src.db.models import User, UserProfile, Expense, Budget, Goal
        
        # Parse period to get date range
        period_str = period or datetime.now().strftime("%B %Y")
        period_start, period_end = self._parse_period(period_str)
        
        # Get user and profile
        user = db.query(User).filter(User.id == user_id).first()
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        # Calculate age from date_of_birth if available
        user_age = None
        if user.date_of_birth:
            today = datetime.now()
            user_age = today.year - user.date_of_birth.year - (
                (today.month, today.day) < (user.date_of_birth.month, user.date_of_birth.day)
            )
        
        # Get expenses for the period
        expenses = db.query(Expense).filter(
            Expense.user_id == user_id,
            Expense.date >= period_start,
            Expense.date <= period_end
        ).all()
        
        # Calculate total expenses
        total_expenses = sum(e.amount for e in expenses)
        
        # Get expense breakdown by category
        expense_by_category = {}
        for expense in expenses:
            category = expense.category
            expense_by_category[category] = expense_by_category.get(category, 0) + expense.amount
        
        # Get budgets for the period
        budgets = db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.start_date <= period_end,
            Budget.end_date >= period_start
        ).all()
        
        # Get goals
        goals = db.query(Goal).filter(Goal.user_id == user_id).all()
        
        # For now, income and investments are estimated (can be added when models exist)
        # You can add Income and Investment models later
        total_income = total_expenses * 1.5  # Placeholder estimate
        total_savings = total_income - total_expenses
        savings_rate = (total_savings / total_income * 100) if total_income > 0 else 0
        
        # Calculate investment totals from goals (simplified)
        total_investments = sum(g.current_amount for g in goals if g.category in ['investment', 'retirement'])
        
        return {
            # User info
            "user_name": user.full_name,
            "user_age": user_age or 30,
            "employment_status": profile.employment_status if profile else "unknown",
            "household_size": profile.household_size if profile else 1,
            "risk_tolerance": profile.risk_tolerance if profile else "moderate",
            "financial_literacy_level": profile.financial_literacy_level if profile else "intermediate",
            
            # Period
            "summary_period": period_str,
            
            # Financial metrics
            "total_income": round(total_income, 2),
            "total_expenses": round(total_expenses, 2),
            "total_savings": round(total_savings, 2),
            "savings_rate": round(savings_rate, 2),
            "total_investments": round(total_investments, 2),
            "investment_returns": 0.0,  # Can be calculated when Investment model exists
            "net_worth": round(total_investments + total_savings, 2),
            
            # Detailed breakdowns
            "expense_breakdown": self._format_expense_breakdown(expense_by_category, total_expenses),
            "income_sources": self._format_income_sources({}),
            "budget_performance": self._format_budget_performance(budgets, expense_by_category),
            "goals_progress": self._format_goals_progress(goals)
        }
    
    def _format_expense_breakdown(self, expense_by_category: Dict, total_expenses: float) -> str:
        """Format expense data for prompt"""
        if not expense_by_category or total_expenses == 0:
            return "No expenses recorded for this period."
        
        lines = []
        for category, amount in sorted(expense_by_category.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total_expenses * 100) if total_expenses > 0 else 0
            lines.append(f"- {category.title()}: ${amount:.2f} ({percentage:.1f}%)")
        
        return "\n".join(lines)
    
    def _format_income_sources(self, incomes: Dict) -> str:
        """Format income data for prompt"""
        # Placeholder until Income model is created
        return "Income data not yet tracked in system."
    
    def _format_budget_performance(self, budgets: list, expense_by_category: Dict) -> str:
        """Format budget performance data"""
        if not budgets:
            return "No budgets set for this period."
        
        lines = []
        for budget in budgets:
            spent = expense_by_category.get(budget.category, 0)
            allocated = budget.allocated_amount
            percentage = (spent / allocated * 100) if allocated > 0 else 0
            
            if percentage <= 80:
                status = "Under budget"
            elif percentage <= 100:
                status = "On track"
            else:
                status = "Over budget"
            
            lines.append(
                f"- {budget.category.title()}: ${spent:.2f}/${allocated:.2f} "
                f"({percentage:.0f}% - {status})"
            )
        
        return "\n".join(lines)
    
    def _format_goals_progress(self, goals: list) -> str:
        """Format financial goals progress"""
        if not goals:
            return "No financial goals set."
        
        lines = []
        for goal in goals:
            percentage = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
            status = "Completed" if goal.is_completed else f"{percentage:.0f}% complete"
            lines.append(
                f"- {goal.title}: ${goal.current_amount:.2f}/${goal.target_amount:.2f} ({status})"
            )
        
        return "\n".join(lines)

    
    def _parse_period(self, period_str: str) -> tuple[datetime, datetime]:
        """
        Parse period string to start and end dates
        
        Args:
            period_str: Period string like "December 2025" or "2025-12"
        
        Returns:
            Tuple of (period_start, period_end)
        """
        try:
            # Try parsing "December 2025" format
            period_date = datetime.strptime(period_str, "%B %Y")
        except ValueError:
            try:
                # Try parsing "2025-12" format
                period_date = datetime.strptime(period_str, "%Y-%m")
            except ValueError:
                # Default to current month
                period_date = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Get first day of month
        period_start = period_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Get last day of month
        last_day = calendar.monthrange(period_start.year, period_start.month)[1]
        period_end = period_start.replace(day=last_day, hour=23, minute=59, second=59)
        
        return period_start, period_end
    
    def _summary_to_dict(self, summary_record) -> Dict[str, Any]:
        """Convert database record to dictionary"""
        return {
            "user_id": summary_record.user_id,
            "summary_period": summary_record.summary_period,
            "total_income": summary_record.total_income,
            "total_expenses": summary_record.total_expenses,
            "total_savings": summary_record.total_savings,
            "savings_rate_percentage": summary_record.savings_rate_percentage,
            "total_investments": summary_record.total_investments,
            "investment_returns": summary_record.investment_returns,
            "net_worth": summary_record.net_worth,
            "currency": summary_record.currency,
            "key_insights": summary_record.key_insights,
            "improvements": summary_record.improvements,
            "achievements": summary_record.achievements,
            "recommendations": summary_record.recommendations,
            "income_trend": summary_record.income_trend,
            "expense_trend": summary_record.expense_trend,
            "savings_trend": summary_record.savings_trend,
            "generated_at": summary_record.generated_at
        }
    
    async def generate_summary(
        self, 
        user_id: int, 
        db: Session,
        period: Optional[str] = None,
        force_regenerate: bool = False
    ) -> Dict[str, Any]:
        """
        Generate complete financial summary for a user
        
        Args:
            user_id: User identifier
            db: Database session
            period: Time period (e.g., "December 2025"), defaults to current month
            force_regenerate: Force regeneration even if summary exists
        
        Returns:
            Complete financial summary matching FinancialSummary schema
        """
        from src.db.models import FinancialSummaryRecord
        
        period = period or datetime.now().strftime("%B %Y")
        
        # Check if summary already exists
        if not force_regenerate:
            existing = db.query(FinancialSummaryRecord).filter(
                FinancialSummaryRecord.user_id == user_id,
                FinancialSummaryRecord.summary_period == period,
                FinancialSummaryRecord.is_current == True
            ).first()
            
            if existing:
                print(f"📋 Using cached summary from {existing.generated_at}")
                return self._summary_to_dict(existing)
        
        # Gather all financial data
        financial_data = self._gather_financial_data(user_id, db, period)
        
        print(f"📊 Generating financial summary for user {user_id}...")
        print(f"📅 Period: {financial_data['summary_period']}")

        # Generate AI insights
        llm_response = self._generate_ai_insights(financial_data)
        
        if "error" in llm_response or not llm_response:
            print("⚠️ Using fallback insights.")
            llm_response = self._get_fallback_insights(financial_data)
        
        # Parse period to get start and end dates
        period_start, period_end = self._parse_period(period)
        
        # Mark previous summaries for this period as not current
        db.query(FinancialSummaryRecord).filter(
            FinancialSummaryRecord.user_id == user_id,
            FinancialSummaryRecord.summary_period == period
        ).update({"is_current": False})
        
        # Create database record
        summary_record = FinancialSummaryRecord(
            user_id=user_id,
            summary_period=period,
            period_start=period_start,
            period_end=period_end,
            total_income=financial_data["total_income"],
            total_expenses=financial_data["total_expenses"],
            total_savings=financial_data["total_savings"],
            savings_rate_percentage=financial_data["savings_rate"],
            total_investments=financial_data["total_investments"],
            investment_returns=financial_data["investment_returns"],
            net_worth=financial_data["net_worth"],
            currency="USD",
            key_insights=llm_response["key_insights"],
            improvements=llm_response["improvements"],
            achievements=llm_response["achievements"],
            recommendations=llm_response["recommendations"],
            income_trend=llm_response["income_trend"],
            expense_trend=llm_response["expense_trend"],
            savings_trend=llm_response["savings_trend"],
            is_current=True
        )
        
        db.add(summary_record)
        db.commit()
        db.refresh(summary_record)
        
        print(f"✅ Summary generated and saved with {len(summary_record.key_insights)} insights")
        
        return self._summary_to_dict(summary_record)
    
    def _generate_ai_insights(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI insights using Gemini"""
        if not self.llm_model:
            return {"error": "LLM not available"}
        
        try:
            # Format the prompt with financial data
            prompt = self.prompt_template.format(**financial_data)
            
            # Call Gemini
            response = self.llm_model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            
            # Debug: Print the raw response
            print(f"🔍 Raw LLM response type: {type(response)}")
            print(f"🔍 Raw LLM response text (first 300 chars): {response.text[:300]}")
            
            # Get response text and clean it
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```json"):
                response_text = response_text[7:]  # Remove ```json
            if response_text.startswith("```"):
                response_text = response_text[3:]  # Remove ```
            if response_text.endswith("```"):
                response_text = response_text[:-3]  # Remove trailing ```
            
            response_text = response_text.strip()
            
            # Parse JSON response
            insights = json.loads(response_text)
            print(f"✅ Successfully parsed AI insights with {len(insights.get('key_insights', []))} key insights")
            return insights
            
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse LLM response as JSON: {e}")
            print(f"📄 Cleaned response text: {response_text[:500]}")
            return {"error": "Invalid JSON response"}
        except Exception as e:
            print(f"❌ Error generating AI insights: {e}")
            print(f"❌ Error type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            return {"error": str(e)}
    
    def _get_fallback_insights(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate basic insights without AI"""
        savings_rate = financial_data['savings_rate']
        
        insights = {
            "key_insights": [
                f"Your savings rate is {savings_rate:.1f}% for {financial_data['summary_period']}.",
                f"Total expenses: ${financial_data['total_expenses']:.2f}",
                f"Net worth: ${financial_data['net_worth']:.2f}"
            ],
            "improvements": [
                "Track more detailed expense categories",
                "Set up budget goals for better planning"
            ],
            "achievements": [
                f"Recorded ${financial_data['total_expenses']:.2f} in expenses this period"
            ],
            "recommendations": [
                "Review your spending patterns monthly",
                "Consider setting up automated savings",
                "Track income sources for better planning"
            ],
            "income_trend": "stable",
            "income_trend_explanation": "Insufficient data for trend analysis",
            "expense_trend": "stable",
            "expense_trend_explanation": "Based on current period data only",
            "savings_trend": "stable" if savings_rate > 0 else "decreasing",
            "savings_trend_explanation": f"Savings rate: {savings_rate:.1f}%"
        }
        
        return insights


# Singleton instance
financial_summary_service = FinancialSummaryService()
