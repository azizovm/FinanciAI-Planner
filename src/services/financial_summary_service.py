"""
Financial Summary Service

Generates AI-powered financial summaries for users based on their
financial data, profile, and transaction history.
"""

from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from dateutil.relativedelta import relativedelta
import json
import calendar


class FinancialSummaryService:
    """Service for generating AI-powered financial summaries"""
    
    def __init__(self):
        self.prompts_dir = Path(__file__).parent.parent / "prompts"
    
    def _load_prompt_template(self) -> str:
        """Load the financial summary prompt template"""
        prompt_file = self.prompts_dir / "financial_summary.txt"
        
        if not prompt_file.exists():
            raise FileNotFoundError(f"Prompt template not found at {prompt_file}")
        
        with open(prompt_file, 'r', encoding='utf-8') as f:
            return f.read()
    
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
        # TODO: Import models when needed
        # from src.db.models import User, UserProfile, Income, Expense, Budget, Goal, Investment
        
        # For now, return mock data structure
        # In production, query actual database
        
        return {
            # User info
            "user_name": "John Doe",  # db.query(User).filter...
            "user_age": 30,
            "employment_status": "employed",
            "household_size": 2,
            "risk_tolerance": "moderate",
            "financial_literacy_level": "intermediate",
            
            # Period
            "summary_period": period or datetime.now().strftime("%B %Y"),
            
            # Financial metrics
            "total_income": 5000.0,  # Sum of Income records
            "total_expenses": 3200.0,  # Sum of Expense records
            "total_savings": 1800.0,  # Income - Expenses
            "savings_rate": 36.0,  # (Savings / Income) * 100
            "total_investments": 25000.0,  # Sum of Investment values
            "investment_returns": 1250.0,  # Investment gains/losses
            "net_worth": 45000.0,  # Assets - Liabilities
            
            # Detailed breakdowns
            "expense_breakdown": self._format_expense_breakdown({}),
            "income_sources": self._format_income_sources({}),
            "budget_performance": self._format_budget_performance({}),
            "goals_progress": self._format_goals_progress({})
        }
    
    def _format_expense_breakdown(self, expenses: Dict) -> str:
        """Format expense data for prompt"""
        # TODO: Query actual expenses by category
        return """
- Groceries: $600 (18.8%)
- Rent: $1500 (46.9%)
- Transportation: $300 (9.4%)
- Utilities: $200 (6.3%)
- Entertainment: $400 (12.5%)
- Other: $200 (6.3%)
"""
    
    def _format_income_sources(self, incomes: Dict) -> str:
        """Format income data for prompt"""
        # TODO: Query actual income sources
        return """
- Salary: $4500 (90%)
- Freelance: $300 (6%)
- Investments: $200 (4%)
"""
    
    def _format_budget_performance(self, budgets: Dict) -> str:
        """Format budget performance data"""
        # TODO: Query actual budgets and compare to spending
        return """
- Groceries: $600/$600 (100% - On track)
- Transportation: $300/$350 (86% - Under budget)
- Entertainment: $400/$300 (133% - Over budget)
"""
    
    def _format_goals_progress(self, goals: Dict) -> str:
        """Format financial goals progress"""
        # TODO: Query actual goals
        return """
- Emergency Fund: $8,000/$10,000 (80% complete)
- Home Down Payment: $15,000/$50,000 (30% complete)
- Retirement: $25,000 (on track for age)
"""
    
    def _build_prompt(self, financial_data: Dict[str, Any]) -> str:
        """
        Build the complete prompt with user data
        
        Args:
            financial_data: Dictionary with all financial metrics
        
        Returns:
            Complete prompt ready for LLM
        """
        template = self._load_prompt_template()
        
        # Format the template with actual data
        prompt = template.format(
            user_name=financial_data["user_name"],
            user_age=financial_data.get("user_age", "N/A"),
            employment_status=financial_data["employment_status"],
            household_size=financial_data["household_size"],
            risk_tolerance=financial_data["risk_tolerance"],
            financial_literacy_level=financial_data["financial_literacy_level"],
            summary_period=financial_data["summary_period"],
            total_income=financial_data["total_income"],
            total_expenses=financial_data["total_expenses"],
            total_savings=financial_data["total_savings"],
            savings_rate=financial_data["savings_rate"],
            total_investments=financial_data["total_investments"],
            investment_returns=financial_data["investment_returns"],
            net_worth=financial_data["net_worth"],
            expense_breakdown=financial_data["expense_breakdown"],
            income_sources=financial_data["income_sources"],
            budget_performance=financial_data["budget_performance"],
            goals_progress=financial_data["goals_progress"]
        )
        
        return prompt
    
    async def _call_llm(self, prompt: str) -> Dict[str, Any]:
        """
        Call the LLM with the prepared prompt
        
        Args:
            prompt: Complete prompt for the LLM
        
        Returns:
            Parsed JSON response from LLM
        """
        # TODO: Replace with actual LLM call (OpenAI, Anthropic, etc.)
        # Example:
        # from openai import AsyncOpenAI
        # client = AsyncOpenAI()
        # response = await client.chat.completions.create(
        #     model="gpt-4",
        #     messages=[{"role": "user", "content": prompt}],
        #     response_format={"type": "json_object"}
        # )
        # return json.loads(response.choices[0].message.content)
        
        # Mock response for now
        import asyncio
        await asyncio.sleep(0.1)  # Simulate API call
        
        return {
            "key_insights": [
                "Your savings rate of 36% exceeds the recommended 20%, showing strong financial discipline",
                "Investment returns of $1,250 (5% return) indicate healthy portfolio performance",
                "Transportation costs are 14% below budget, contributing to overall savings"
            ],
            "improvements": [
                "Entertainment spending is 33% over budget - consider setting spending alerts",
                "Emergency fund is at 80% - focus on reaching the full $10,000 goal within 2 months",
                "Diversify income streams to reduce reliance on single salary source"
            ],
            "achievements": [
                "Successfully saved $1,800 this month, exceeding your savings goal",
                "Maintained grocery spending within budget despite inflation pressures",
                "Investment portfolio grew by 5%, outperforming market average"
            ],
            "recommendations": [
                "Redirect entertainment overspend ($100) to emergency fund to reach goal faster",
                "Consider increasing retirement contributions by 2% to maximize employer match",
                "Review and cancel unused subscriptions in entertainment category",
                "Maintain current savings rate while focusing on debt reduction",
                "Explore high-yield savings accounts for emergency fund (current rates: 4-5%)"
            ],
            "income_trend": "stable",
            "income_trend_explanation": "Monthly salary remains consistent at $4,500 with minor fluctuations in side income",
            "expense_trend": "decreasing",
            "expense_trend_explanation": "Overall expenses down 8% from previous month due to reduced transportation and utility costs",
            "savings_trend": "increasing",
            "savings_trend_explanation": "Savings improved from 28% to 36% rate, driven by expense reduction and consistent income"
        }
    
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
        
        # Build the prompt
        prompt = self._build_prompt(financial_data)
        
        print(f"📊 Generating financial summary for user {user_id}...")
        print(f"📅 Period: {financial_data['summary_period']}")
        
        # Call LLM
        llm_response = await self._call_llm(prompt)
        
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


# Singleton instance
financial_summary_service = FinancialSummaryService()
