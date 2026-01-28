from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class InvestmentType(str, Enum):
    """Types of investments"""
    STOCKS = "stocks"
    BONDS = "bonds"
    ETF = "etf"
    MUTUAL_FUND = "mutual_fund"
    INDEX_FUND = "index_fund"
    CRYPTOCURRENCY = "cryptocurrency"
    REAL_ESTATE = "real_estate"
    COMMODITIES = "commodities"
    SAVINGS_ACCOUNT = "savings_account"
    CD = "certificate_of_deposit"
    RETIREMENT_401K = "retirement_401k"
    IRA = "ira"
    OTHER = "other"


class RiskLevel(str, Enum):
    """Investment risk levels"""
    VERY_LOW = "very_low"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"


class InvestmentStatus(str, Enum):
    """Investment status"""
    ACTIVE = "active"
    PENDING = "pending"
    SOLD = "sold"
    MATURED = "matured"
    INACTIVE = "inactive"


class Investment(BaseModel):
    """Schema for investment tracking"""
    user_id: int = Field(..., gt=0, description="User identifier")
    name: str = Field(..., min_length=1, max_length=200, description="Investment name or ticker symbol")
    investment_type: InvestmentType = Field(..., description="Type of investment")
    initial_amount: float = Field(..., gt=0, description="Initial investment amount")
    current_value: float = Field(..., ge=0, description="Current market value")
    quantity: Optional[float] = Field(None, gt=0, description="Number of shares/units")
    purchase_price: Optional[float] = Field(None, gt=0, description="Price per share/unit at purchase")
    current_price: Optional[float] = Field(None, ge=0, description="Current price per share/unit")
    purchase_date: datetime = Field(default_factory=datetime.now, description="Date of investment")
    risk_level: RiskLevel = Field(..., description="Risk level of investment")
    expected_return_rate: Optional[float] = Field(None, description="Expected annual return rate (%)")
    actual_return_rate: Optional[float] = Field(None, description="Actual return rate (%) since purchase")
    currency: str = Field(default="USD", description="Currency code (ISO 4217)")
    status: InvestmentStatus = Field(default=InvestmentStatus.ACTIVE)
    platform: Optional[str] = Field(None, max_length=100, description="Investment platform or broker")
    sector: Optional[str] = Field(None, max_length=100, description="Industry sector (for stocks)")
    notes: Optional[str] = Field(None, max_length=500, description="Investment notes")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @property
    def profit_loss(self) -> float:
        """Calculate profit or loss"""
        return self.current_value - self.initial_amount

    @property
    def profit_loss_percentage(self) -> float:
        """Calculate profit/loss percentage"""
        if self.initial_amount == 0:
            return 0.0
        return ((self.current_value - self.initial_amount) / self.initial_amount) * 100

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "name": "AAPL",
                "investment_type": "stocks",
                "initial_amount": 5000.0,
                "current_value": 5750.0,
                "quantity": 30,
                "purchase_price": 166.67,
                "current_price": 191.67,
                "risk_level": "moderate",
                "expected_return_rate": 10.0,
                "platform": "Robinhood",
                "sector": "Technology"
            }
        }


class InvestmentRecommendation(BaseModel):
    """AI-generated investment recommendations"""
    user_id: int = Field(..., gt=0, description="User identifier")
    investment_name: str = Field(..., description="Recommended investment name")
    investment_type: InvestmentType = Field(..., description="Type of investment")
    recommended_amount: float = Field(..., gt=0, description="Suggested investment amount")
    risk_level: RiskLevel = Field(..., description="Risk level")
    expected_return_min: float = Field(..., description="Minimum expected annual return (%)")
    expected_return_max: float = Field(..., description="Maximum expected annual return (%)")
    expected_return_avg: float = Field(..., description="Average expected annual return (%)")
    time_horizon_years: int = Field(..., gt=0, description="Recommended investment duration in years")
    confidence_score: float = Field(..., ge=0, le=1, description="AI confidence in recommendation")
    reasoning: str = Field(..., min_length=10, description="Detailed explanation of recommendation")
    pros: list[str] = Field(..., description="Advantages of this investment")
    cons: list[str] = Field(..., description="Risks and disadvantages")
    risk_factors: list[str] = Field(..., description="Specific risk factors to consider")
    suitability_factors: list[str] = Field(..., description="Why this suits the user's profile")
    alternative_options: Optional[list[str]] = Field(None, description="Alternative investment options")
    currency: str = Field(default="USD")
    created_at: datetime = Field(default_factory=datetime.now)

    @field_validator('expected_return_max')
    @classmethod
    def validate_return_max(cls, v, info):
        """Ensure max return is greater than or equal to min"""
        if 'expected_return_min' in info.data and v < info.data['expected_return_min']:
            raise ValueError('Maximum return must be >= minimum return')
        return v

    @field_validator('expected_return_avg')
    @classmethod
    def validate_return_avg(cls, v, info):
        """Ensure average return is between min and max"""
        if 'expected_return_min' in info.data and 'expected_return_max' in info.data:
            if not (info.data['expected_return_min'] <= v <= info.data['expected_return_max']):
                raise ValueError('Average return must be between min and max returns')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "investment_name": "Vanguard S&P 500 ETF (VOO)",
                "investment_type": "etf",
                "recommended_amount": 10000.0,
                "risk_level": "moderate",
                "expected_return_min": 7.0,
                "expected_return_max": 12.0,
                "expected_return_avg": 9.5,
                "time_horizon_years": 10,
                "confidence_score": 0.88,
                "reasoning": "Based on your moderate risk tolerance and long-term goals, this diversified ETF provides excellent market exposure",
                "pros": ["Low fees", "Diversified", "Historical strong performance", "Liquid"],
                "cons": ["Market volatility", "No guaranteed returns"],
                "risk_factors": ["Market downturn risk", "Inflation risk"],
                "suitability_factors": ["Matches risk tolerance", "Aligns with 10-year goals", "Affordable entry point"]
            }
        }


class Portfolio(BaseModel):
    """User's investment portfolio summary"""
    user_id: int = Field(..., gt=0, description="User identifier")
    total_invested: float = Field(default=0.0, ge=0, description="Total amount invested")
    current_value: float = Field(default=0.0, ge=0, description="Current portfolio value")
    cash_balance: float = Field(default=0.0, ge=0, description="Available cash for investing")
    currency: str = Field(default="USD")
    risk_tolerance: RiskLevel = Field(default=RiskLevel.MODERATE, description="User's risk tolerance")
    investment_goals: Optional[list[str]] = Field(None, description="Investment objectives")
    rebalance_frequency: Optional[str] = Field(None, description="How often to rebalance (e.g., 'quarterly')")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @property
    def total_profit_loss(self) -> float:
        """Calculate total profit/loss"""
        return self.current_value - self.total_invested

    @property
    def total_return_percentage(self) -> float:
        """Calculate total return percentage"""
        if self.total_invested == 0:
            return 0.0
        return ((self.current_value - self.total_invested) / self.total_invested) * 100

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "total_invested": 25000.0,
                "current_value": 28500.0,
                "cash_balance": 5000.0,
                "risk_tolerance": "moderate",
                "investment_goals": ["retirement", "wealth_growth"],
                "rebalance_frequency": "quarterly"
            }
        }

class PortfolioHoldingCreate(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=20)
    quantity: float = Field(..., ge=0)
    avg_cost: float = Field(..., ge=0)
    currency: str = Field(default="EUR", min_length=3, max_length=3)

class PortfolioHoldingOut(BaseModel):
    """Return a single holding row from DB."""
    id: int
    user_id: int
    symbol: str
    quantity: float
    avg_cost: float
    currency: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # pydantic v2 (replaces orm_mode)

class PortfolioSummaryItem(BaseModel):
    id: int
    symbol: str
    quantity: float
    avg_cost: float
    currency: str

    cost_basis: float
    last_price: float
    market_value: float
    profit_loss: float
    profit_loss_pct: float


class PortfolioTotals(BaseModel):
    cost_basis: float
    market_value: float
    profit_loss: float
    profit_loss_pct: float
    currency: str


class PortfolioSummaryOut(BaseModel):
    items: List[PortfolioSummaryItem]
    totals: PortfolioTotals
