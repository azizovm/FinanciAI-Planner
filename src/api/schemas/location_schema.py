from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class CostOfLivingCategory(str, Enum):
    """Cost categories for different expense types"""
    OVERALL = "overall"
    HOUSING = "housing"
    GROCERIES = "groceries"
    TRANSPORTATION = "transportation"
    UTILITIES = "utilities"
    HEALTHCARE = "healthcare"
    ENTERTAINMENT = "entertainment"
    DINING = "dining"
    EDUCATION = "education"


class Location(BaseModel):
    """Schema for user location and cost-of-living data"""
    user_id: int = Field(..., gt=0, description="User identifier")
    country: str = Field(..., min_length=2, max_length=100, description="Country name")
    country_code: str = Field(..., min_length=2, max_length=3, description="ISO country code (e.g., US, UK)")
    city: str = Field(..., min_length=1, max_length=100, description="City name")
    state_province: Optional[str] = Field(None, max_length=100, description="State or province")
    postal_code: Optional[str] = Field(None, max_length=20, description="Postal/ZIP code")
    currency: str = Field(default="USD", description="Local currency code (ISO 4217)")
    timezone: Optional[str] = Field(None, description="Timezone (e.g., America/New_York)")
    is_current: bool = Field(default=True, description="Whether this is the current location")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "country": "United States",
                "country_code": "US",
                "city": "San Francisco",
                "state_province": "California",
                "postal_code": "94102",
                "currency": "USD",
                "timezone": "America/Los_Angeles"
            }
        }


class CostOfLivingIndex(BaseModel):
    """Schema for cost-of-living indices by location"""
    location_id: Optional[int] = Field(None, description="Reference to Location if stored")
    country: str = Field(..., description="Country name")
    city: str = Field(..., description="City name")
    category: CostOfLivingCategory = Field(..., description="Cost category")
    index_value: float = Field(..., ge=0, description="Cost index (100 = baseline, e.g., NYC)")
    average_cost: Optional[float] = Field(None, ge=0, description="Average cost in local currency")
    currency: str = Field(default="USD", description="Currency for average_cost")
    year: int = Field(..., ge=2020, le=2030, description="Year of the data")
    month: Optional[int] = Field(None, ge=1, le=12, description="Month of the data (if applicable)")
    source: Optional[str] = Field(None, description="Data source (e.g., Numbeo, government data)")
    last_updated: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "country": "United States",
                "city": "San Francisco",
                "category": "groceries",
                "index_value": 112.5,
                "average_cost": 450.0,
                "currency": "USD",
                "year": 2025,
                "month": 12,
                "source": "Numbeo"
            }
        }


class LocationPriceData(BaseModel):
    """Detailed price data for specific items/services by location"""
    country: str = Field(..., description="Country name")
    city: str = Field(..., description="City name")
    item_name: str = Field(..., description="Name of item/service (e.g., 'Meal at Restaurant', 'Gasoline per liter')")
    category: CostOfLivingCategory = Field(..., description="Category of the item")
    price: float = Field(..., gt=0, description="Price in local currency")
    currency: str = Field(default="USD", description="Currency code")
    unit: Optional[str] = Field(None, description="Unit of measurement (e.g., 'per month', 'per liter')")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price range")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price range")
    year: int = Field(..., ge=2020, le=2030)
    month: Optional[int] = Field(None, ge=1, le=12)
    source: Optional[str] = Field(None, description="Data source")
    last_updated: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "country": "United States",
                "city": "San Francisco",
                "item_name": "1 bedroom apartment (City Center)",
                "category": "housing",
                "price": 3500.0,
                "currency": "USD",
                "unit": "per month",
                "min_price": 2800.0,
                "max_price": 4500.0,
                "year": 2025,
                "month": 12
            }
        }
