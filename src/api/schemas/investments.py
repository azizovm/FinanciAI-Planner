from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class InvestmentCompareRequest(BaseModel):
    tickers: List[str] = Field(default=["SPY", "QQQ"])
    years: int = Field(default=3, ge=1, le=10)
    risk_preference: Optional[Literal["low", "medium", "high"]] = None
    include_savings: bool = True


class InvestmentOption(BaseModel):
    id: str
    type: str
    name: str
    currency: str
    expected_return: float
    volatility: float
    risk_level: str
    horizon_years: int
    data_source: str
