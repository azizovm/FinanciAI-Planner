"""
Budget Recommendation Service
Squad 2: Budgeting & Expense Analysis

This service provides:
- AI-powered budget recommendations
- Location-based budget adjustments
- Budget performance tracking
- Dynamic budget updates
"""

from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from src.db.models import Budget, Expense, User, UserProfile, LocationData, CostOfLivingIndex, Goal
# from src.prompts.budget_prompts import BudgetPrompts  # Circular import - removed
from src.security.anonymizer import anonymizer_service
import json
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
        print("[MOCK LLM] Generating Budget Recommendations...")
        # Return a list of recommendations matching the frontend format
        fake_json = json.dumps({
            "recommendations": [
                {
                    "category": "dining",
                    "recommended_amount": 200.0,
                    "current_amount": 450.0,
                    "confidence_score": 0.9,
                    "reasoning": "You are spending 2x the recommended amount on dining given your location.",
                    "period": "monthly"
                },
                {
                    "category": "savings",
                    "recommended_amount": 500.0,
                    "current_amount": 100.0,
                    "confidence_score": 0.85,
                    "reasoning": "Increasing savings to 20% will help reach your Goal #1 faster.",
                    "period": "monthly"
                }
            ]
        })
        return MockResponse(fake_json)

def get_llm_service():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or "dummy" in api_key:
        client = MockOpenAIClient()
    else:
        client = OpenAI(api_key=api_key)
    return LLMInterface(client)

@dataclass
class ExpenseCategory:
    name: str
    amount: float
    percentage: Optional[float] = None


@dataclass
class BudgetData:
    monthly_income: float
    expenses: List[ExpenseCategory]
    saving_goal: Optional[Union[str, float]] = None
    current_savings: float = 0
    risk_preference: Optional[str] = None


class BudgetAnalyzer:
    """Analyzes budget data and provides educational insights."""

    def analyze(self, budget: BudgetData) -> Dict[str, Any]:
        total_expenses = sum(exp.amount for exp in budget.expenses)
        spending_percentage = (total_expenses / budget.monthly_income) * 100
        available_for_savings = budget.monthly_income - total_expenses
        savings_rate = (available_for_savings / budget.monthly_income) * 100

        categories_with_pct = []
        for exp in budget.expenses:
            pct = (exp.amount / budget.monthly_income) * 100
            categories_with_pct.append({
                "name": exp.name,
                "amount": exp.amount,
                "percentage": pct
            })

        insights = self._generate_insights(
            budget,
            total_expenses,
            spending_percentage,
            available_for_savings,
            categories_with_pct,
        )

        return {
            "monthly_income": budget.monthly_income,
            "total_expenses": total_expenses,
            "spending_percentage": spending_percentage,
            "available_for_savings": available_for_savings,
            "savings_rate": savings_rate,
            "categories": categories_with_pct,
            "saving_goal": budget.saving_goal,
            "current_savings": budget.current_savings,
            "insights": insights,
            "risk_preference": budget.risk_preference,
        }

    def _generate_insights(
        self,
        budget: BudgetData,
        total_expenses: float,
        spending_percentage: float,
        available_for_savings: float,
        categories: List[Dict[str, Any]],
    ) -> List[str]:
        insights: List[str] = []

        pct = spending_percentage
        insights.append(
            f"Observation: total expenses are {total_expenses:.2f}, which is {pct:.1f}% of monthly income."
        )
        if pct <= 50:
            insights.append(
                "Context: This level of expenses is generally considered low relative to income and typically allows greater capacity to accumulate reserves."
            )
        elif pct <= 70:
            insights.append(
                "Context: This level of expenses is generally considered moderate relative to income and is common for balanced budgets."
            )
        else:
            insights.append(
                "Context: This level of expenses is generally considered high relative to income and may limit the ability to build reserves."
            )

        savings_rate = (available_for_savings / budget.monthly_income) * 100 if budget.monthly_income else 0.0
        insights.append(
            f"Observation: available for saving or discretionary use is {available_for_savings:.2f} ({savings_rate:.1f}% of income)."
        )
        insights.append(
            "Explanation: The savings rate is the portion of income that remains after expenses; it reflects how much can be set aside for reserves or future goals."
        )

        if savings_rate < 5:
            insights.append(
                "Observation: The savings rate is low compared with typical benchmarks; this often indicates limited spare cashflow."
            )
        if savings_rate > 50:
            insights.append(
                "Observation: The savings rate is high compared with typical budgets; this can indicate strong prioritization of saving or unusually low spending."
            )

        insights.append(
            "Savings interpretation: High savings rates typically indicate greater capacity to build financial buffers or fund future goals, while low savings rates typically indicate tighter cashflow and less buffer for unexpected expenses."
        )
        insights.append(
            "Trade-offs: Higher savings rates can improve long-term sustainability but may reduce short-term flexibility; lower savings rates can allow more short-term flexibility but may reduce resilience to shocks."
        )

        if categories:
            largest = max(categories, key=lambda x: x["amount"])
            insights.append(
                f"Observation: largest expense category is {largest['name']} ({largest['percentage']:.1f}% of income)."
            )

        insights.append("Investment overview (educational):")
        insights.append(
            "- Savings accounts — Risk level: Low. Typical return: Low and relatively stable (qualitative). Liquidity: High; funds are generally readily accessible. Risk-preference context: Often aligns with low risk preferences focused on capital preservation."
        )
        insights.append(
            "- Bonds — Risk level: Low to Medium depending on issuer and duration. Typical return: Generally moderate and more stable than equities (qualitative). Liquidity: Varies; government bonds are often liquid, some corporate bonds less so. Risk-preference context: May suit conservative to moderate risk preferences."
        )
        insights.append(
            "- ETFs — Risk level: Varies (low to high depending on underlying assets). Typical return: Varies with market exposure; can track broad indices for diversified exposure (qualitative). Liquidity: Generally high for widely traded ETFs. Risk-preference context: Used across a range of risk preferences for diversified market exposure."
        )
        insights.append(
            "- Stocks — Risk level: Medium to High. Typical return: Potentially higher over long horizons but more variable (qualitative). Liquidity: Often high for publicly traded stocks, though individual liquidity can vary. Risk-preference context: More aligned with medium to high risk preferences that accept volatility for potential growth."
        )

        rp = (budget.risk_preference or "").lower() if budget.risk_preference else None
        if rp in ("low", "medium", "high"):
            tone_map = {
                "low": "Tone: conservative — descriptions emphasize capital preservation and lower volatility.",
                "medium": "Tone: balanced — descriptions emphasize trade-offs between growth and stability.",
                "high": "Tone: growth-oriented — descriptions acknowledge higher volatility and potential for larger swings.",
            }
            insights.append(tone_map.get(rp, "Tone: neutral."))

        insights.append(
            "Context: Risk tolerance generally influences the trade-off between potential return and volatility; higher tolerance typically accepts more variability for higher long-term growth potential, while lower tolerance typically prioritizes stability and capital preservation."
        )

        problems: List[str] = []
        if budget.monthly_income <= 0:
            problems.append("monthly income is non-positive")
        if any(exp["amount"] < 0 for exp in categories):
            problems.append("one or more expense amounts are negative")
        if total_expenses < 0:
            problems.append("total expenses are negative")
        if problems:
            insights.append(
                f"Input observation: The provided data contains unusual values ({'; '.join(problems)}). Consider reviewing the inputs for completeness and accuracy."
            )

        insights.append("This information is for educational purposes only and does not constitute financial advice.")

        return insights


class BudgetService:
    """Service for generating and managing budget recommendations"""
    
    def __init__(self):
        self.ai_service = get_llm_service()
        
        # Default budget categories
        self.default_categories = [
            "housing", "groceries", "transportation", "utilities",
            "healthcare", "entertainment", "dining", "savings",
            "debt_payment", "other"
        ]
    
    async def generate_budget_recommendations(
        self,
        db: Session,
        user_id: int,
        period: str = "monthly",
        use_ai: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Generate personalized budget recommendations using AI and location data
        
        Args:
            db: Database session
            user_id: User identifier
            period: Budget period (monthly, weekly, etc.)
            use_ai: Whether to use AI for recommendations
            
        Returns:
            List of budget recommendations
        """
        # Get user data
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.profile:
            return []
        
        profile = user.profile
        
        # Get user's location
        location = db.query(LocationData).filter(
            and_(
                LocationData.user_id == user_id,
                LocationData.is_current == True
            )
        ).first()
        
        # Get cost of living data
        col_indices = {}
        if location:
            col_data = db.query(CostOfLivingIndex).filter(
                and_(
                    CostOfLivingIndex.city == location.city,
                    CostOfLivingIndex.country == location.country
                )
            ).all()
            
            for col in col_data:
                col_indices[col.category] = col.index_value
        
        # Get historical spending
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=90)  # Last 3 months
        
        current_spending = self._get_average_spending_by_category(
            db, user_id, start_date, end_date
        )
        
        # Get income (TODO: fetch from Income model)
        monthly_income = 5000.0  # Default
        
        # Get goals
        goals = db.query(Goal).filter(Goal.user_id == user_id).all()
        goals_data = [
            {
                "title": g.title,
                "target_amount": g.target_amount,
                "target_date": g.target_date.strftime("%Y-%m-%d") if g.target_date else None
            }
            for g in goals
        ]

        if use_ai:
            try:
                user_input = "Generate personalized budget recommendations based on my spending and location."

                context_data = {
                    "income": monthly_income,
                    "spending": current_spending,
                    "location": f"{location.city}, {location.country}" if location else "Unknown",
                    "household_size": profile.household_size,
                    "goals": goals_data,
                    "col_data": col_indices
                }

                # Call Secure Engine
                result = self.ai_service.get_structured_response(user_input, context_data)

                # Check if we got a valid list of recommendations
                if "recommendations" in result and isinstance(result["recommendations"], list):
                    return result["recommendations"]

                # If result is just advice notes, wrap it (Fallback)
                if "advice_notes" in result:
                    return [{
                        "category": "general",
                        "reasoning": result["advice_notes"],
                        "recommended_amount": 0,
                        "current_amount": 0
                    }]

            except Exception as e:
                print(f"⚠️ AI Generation failed, falling back to rules: {e}")
                # Fall through to rule-based if AI fails

        # Use rule-based recommendations; AI prompt generation is not wired yet
        return self._generate_rule_based_recommendations(
            monthly_income,
            current_spending,
            col_indices,
            profile.household_size,
        )
    
    def _generate_rule_based_recommendations(
        self,
        income: float,
        current_spending: Dict[str, float],
        col_indices: Dict[str, float],
        household_size: int
    ) -> List[Dict[str, Any]]:
        """
        Generate budget recommendations using the 50/30/20 rule and adjustments
        
        50% - Needs (housing, utilities, groceries, transportation, healthcare)
        30% - Wants (entertainment, dining, shopping)
        20% - Savings and debt
        """
        recommendations = []
        
        # Base allocations (as percentages of income)
        base_allocations = {
            "housing": 0.30,  # 30% for housing
            "groceries": 0.10,  # 10% for groceries
            "transportation": 0.10,  # 10% for transport
            "utilities": 0.05,  # 5% for utilities
            "healthcare": 0.05,  # 5% for healthcare
            "entertainment": 0.08,  # 8% for entertainment
            "dining": 0.07,  # 7% for dining out
            "savings": 0.20,  # 20% for savings
            "debt_payment": 0.05,  # 5% for debt
            "other": 0.00  # Flexible
        }
        
        for category, percentage in base_allocations.items():
            base_amount = income * percentage
            
            # Adjust for cost of living
            col_factor = col_indices.get(category, 100.0) / 100.0
            adjusted_amount = base_amount * col_factor
            
            # Adjust for household size (mainly affects groceries, utilities)
            if category in ["groceries", "utilities"]:
                household_factor = 1.0 + (household_size - 1) * 0.2
                adjusted_amount *= household_factor
            
            current = current_spending.get(category, 0)
            
            recommendations.append({
                "category": category,
                "recommended_amount": round(adjusted_amount, 2),
                "current_amount": round(current, 2),
                "confidence_score": 0.75,
                "reasoning": f"Based on {int(percentage * 100)}% allocation rule, adjusted for location and household size",
                "based_on_factors": ["income", "50/30/20_rule", "location", "household_size"],
                "period": "monthly"
            })
        
        return recommendations
    
    def adjust_for_location(
        self,
        db: Session,
        base_budget: Dict[str, float],
        from_city: str,
        from_country: str,
        to_city: str,
        to_country: str
    ) -> Dict[str, Any]:
        """
        Adjust budget when user relocates to a new city
        
        Args:
            db: Database session
            base_budget: Current budget by category
            from_city: Previous city
            from_country: Previous country
            to_city: New city
            to_country: New country
            
        Returns:
            Adjusted budget and explanation
        """
        # Get cost of living indices for both cities
        from_col = self._get_col_indices(db, from_city, from_country)
        to_col = self._get_col_indices(db, to_city, to_country)
        
        adjusted_budget = {}
        adjustments = {}
        
        for category, amount in base_budget.items():
            from_index = from_col.get(category, 100.0)
            to_index = to_col.get(category, 100.0)
            
            # Calculate adjustment ratio
            ratio = to_index / from_index if from_index > 0 else 1.0
            
            adjusted_amount = amount * ratio
            adjusted_budget[category] = round(adjusted_amount, 2)
            
            adjustments[category] = {
                "old_amount": round(amount, 2),
                "new_amount": round(adjusted_amount, 2),
                "change_percentage": round((ratio - 1) * 100, 1),
                "reasoning": f"{category.capitalize()} costs are {ratio:.1%} in {to_city} compared to {from_city}"
            }
        
        total_change = sum(adjusted_budget.values()) - sum(base_budget.values())
        
        return {
            "adjusted_budget": adjusted_budget,
            "adjustments": adjustments,
            "total_change": {
                "amount": round(total_change, 2),
                "percentage": round(total_change / sum(base_budget.values()) * 100, 1) if sum(base_budget.values()) > 0 else 0
            },
            "summary": f"Budget adjusted for relocation from {from_city} to {to_city}"
        }
    
    def calculate_optimal_allocation(
        self,
        income: float,
        fixed_expenses: float,
        goals: List[Dict[str, Any]],
        risk_tolerance: str = "moderate"
    ) -> Dict[str, Any]:
        """
        Calculate optimal budget allocation considering goals and fixed expenses
        
        Args:
            income: Monthly income
            fixed_expenses: Fixed monthly expenses (rent, utilities, etc.)
            goals: Financial goals with target amounts and dates
            risk_tolerance: User's risk tolerance
            
        Returns:
            Optimal allocation strategy
        """
        discretionary_income = income - fixed_expenses
        
        # Calculate required monthly savings for goals
        total_goal_savings = 0
        for goal in goals:
            target = goal.get("target_amount", 0)
            target_date = goal.get("target_date")
            
            if target_date:
                try:
                    target_dt = datetime.fromisoformat(target_date.replace("Z", "+00:00"))
                    months_remaining = max(1, (target_dt - datetime.utcnow()).days / 30)
                    monthly_needed = target / months_remaining
                    total_goal_savings += monthly_needed
                except:
                    pass
        
        # Allocate discretionary income
        if discretionary_income <= 0:
            return {
                "error": "Income is insufficient to cover fixed expenses",
                "recommendation": "Consider reducing fixed expenses or increasing income"
            }
        
        # Allocations based on risk tolerance
        allocation_strategies = {
            "conservative": {"savings": 0.40, "needs": 0.35, "wants": 0.25},
            "moderate": {"savings": 0.30, "needs": 0.40, "wants": 0.30},
            "aggressive": {"savings": 0.50, "needs": 0.30, "wants": 0.20}
        }
        
        strategy = allocation_strategies.get(risk_tolerance, allocation_strategies["moderate"])
        
        return {
            "monthly_income": round(income, 2),
            "fixed_expenses": round(fixed_expenses, 2),
            "discretionary_income": round(discretionary_income, 2),
            "recommended_savings": round(discretionary_income * strategy["savings"], 2),
            "goal_savings_needed": round(total_goal_savings, 2),
            "available_for_wants": round(discretionary_income * strategy["wants"], 2),
            "strategy": risk_tolerance,
            "meets_goals": discretionary_income * strategy["savings"] >= total_goal_savings,
            "shortfall": round(max(0, total_goal_savings - discretionary_income * strategy["savings"]), 2)
        }
    
    def update_budget_with_actual(
        self,
        db: Session,
        budget_id: int
    ) -> Dict[str, Any]:
        """
        Update budget's spent amount based on actual expenses
        
        Args:
            db: Database session
            budget_id: Budget identifier
            
        Returns:
            Updated budget status
        """
        budget = db.query(Budget).filter(Budget.id == budget_id).first()
        if not budget:
            return {"error": "Budget not found"}
        
        # Calculate actual spending
        actual_spent = db.query(func.sum(Expense.amount)).filter(
            and_(
                Expense.user_id == budget.user_id,
                Expense.category == budget.category,
                Expense.date >= budget.start_date,
                Expense.date <= budget.end_date
            )
        ).scalar() or 0.0
        
        # Update budget
        budget.spent_amount = actual_spent
        
        # Update status
        if actual_spent > budget.allocated_amount:
            budget.status = "exceeded"
        elif actual_spent >= budget.allocated_amount * (budget.alert_threshold / 100):
            budget.status = "warning"
        else:
            budget.status = "active"
        
        db.commit()
        
        return {
            "budget_id": budget.id,
            "category": budget.category,
            "allocated": round(budget.allocated_amount, 2),
            "spent": round(actual_spent, 2),
            "remaining": round(budget.allocated_amount - actual_spent, 2),
            "utilization": round(actual_spent / budget.allocated_amount * 100, 1) if budget.allocated_amount > 0 else 0,
            "status": budget.status
        }
    
    def get_budget_performance(
        self,
        db: Session,
        user_id: int,
        period_months: int = 3
    ) -> Dict[str, Any]:
        """
        Get comprehensive budget performance analytics
        
        Args:
            db: Database session
            user_id: User identifier
            period_months: Number of months to analyze
            
        Returns:
            Budget performance metrics
        """
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=period_months * 30)
        
        # Get budgets in period
        budgets = db.query(Budget).filter(
            and_(
                Budget.user_id == user_id,
                Budget.start_date >= start_date
            )
        ).all()
        
        if not budgets:
            return {"message": "No budgets found for this period"}
        
        total_budgets = len(budgets)
        on_track = sum(1 for b in budgets if b.status == "active")
        exceeded = sum(1 for b in budgets if b.status == "exceeded")
        warning = sum(1 for b in budgets if b.status in ["warning", "exceeded"])
        
        # Calculate average utilization
        utilizations = []
        for budget in budgets:
            if budget.allocated_amount > 0:
                util = (budget.spent_amount / budget.allocated_amount) * 100
                utilizations.append(util)
        
        avg_utilization = sum(utilizations) / len(utilizations) if utilizations else 0
        
        # Best and worst performing categories
        category_performance = {}
        for budget in budgets:
            cat = budget.category
            util = (budget.spent_amount / budget.allocated_amount * 100) if budget.allocated_amount > 0 else 0
            
            if cat not in category_performance or util < category_performance[cat]:
                category_performance[cat] = util
        
        best_categories = sorted(category_performance.items(), key=lambda x: x[1])[:3]
        worst_categories = sorted(category_performance.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "period": f"Last {period_months} months",
            "total_budgets": total_budgets,
            "on_track": on_track,
            "warning": warning,
            "exceeded": exceeded,
            "average_utilization": round(avg_utilization, 1),
            "best_performing_categories": [
                {"category": cat, "utilization": round(util, 1)}
                for cat, util in best_categories
            ],
            "worst_performing_categories": [
                {"category": cat, "utilization": round(util, 1)}
                for cat, util in worst_categories
            ],
            "overall_grade": self._calculate_grade(avg_utilization, exceeded, total_budgets)
        }
    
    def _get_average_spending_by_category(
        self,
        db: Session,
        user_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, float]:
        """Calculate average monthly spending by category"""
        expenses = db.query(Expense).filter(
            and_(
                Expense.user_id == user_id,
                Expense.date >= start_date,
                Expense.date <= end_date
            )
        ).all()
        
        category_totals = {}
        for expense in expenses:
            cat = expense.category
            if cat not in category_totals:
                category_totals[cat] = 0
            category_totals[cat] += expense.amount
        
        # Average over the number of months
        months = max(1, (end_date - start_date).days / 30)
        
        return {
            cat: round(total / months, 2)
            for cat, total in category_totals.items()
        }
    
    def _get_col_indices(
        self,
        db: Session,
        city: str,
        country: str
    ) -> Dict[str, float]:
        """Get cost of living indices for a city"""
        col_data = db.query(CostOfLivingIndex).filter(
            and_(
                CostOfLivingIndex.city == city,
                CostOfLivingIndex.country == country
            )
        ).all()
        
        return {col.category: col.index_value for col in col_data}
    
    def _calculate_grade(self, avg_utilization: float, exceeded: int, total: int) -> str:
        """Calculate overall budget performance grade"""
        exceeded_rate = (exceeded / total * 100) if total > 0 else 0
        
        if avg_utilization <= 80 and exceeded_rate == 0:
            return "A"
        elif avg_utilization <= 90 and exceeded_rate <= 10:
            return "B"
        elif avg_utilization <= 100 and exceeded_rate <= 25:
            return "C"
        elif exceeded_rate <= 50:
            return "D"
        else:
            return "F"


# Singleton instance
budget_service = BudgetService()
