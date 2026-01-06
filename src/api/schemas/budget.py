from pydantic import BaseModel, Field
from typing import Optional, List


class ExpenseCategoryInput(BaseModel):
    name: str = Field(..., description="Category name (e.g., 'Rent', 'Food')")
    amount: float = Field(..., gt=0, description="Monthly expense amount")


class BudgetAnalysisRequest(BaseModel):
    monthly_income: float = Field(..., gt=0, description="Monthly income in EUR")
    expenses: List[ExpenseCategoryInput] = Field(..., min_items=1, description="List of expense categories")
    saving_goal: Optional[str] = Field(None, description="User's saving goal (e.g., 'Save for a laptop')")
    current_savings: float = Field(default=0, ge=0, description="Current total savings")
    risk_preference: Optional[str] = Field(None, description="Risk preference for recommendations: low, medium, high")
