"""
Stock-related Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class StockBase(BaseModel):
    """Base stock schema"""

    symbol: str = Field(..., min_length=1, max_length=10, description="Stock symbol")
    name: str = Field(..., min_length=1, max_length=255, description="Company name")
    sector: Optional[str] = Field(None, max_length=100, description="Business sector")
    industry: Optional[str] = Field(None, max_length=100, description="Industry")
    exchange: Optional[str] = Field(None, max_length=50, description="Stock exchange")
    currency: str = Field("USD", max_length=10, description="Currency")


class StockCreate(StockBase):
    """Schema for creating a new stock"""

    pass


class StockUpdate(BaseModel):
    """Schema for updating stock information"""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    sector: Optional[str] = Field(None, max_length=100)
    industry: Optional[str] = Field(None, max_length=100)
    exchange: Optional[str] = Field(None, max_length=50)
    currency: Optional[str] = Field(None, max_length=10)


class StockResponse(StockBase):
    """Schema for stock response"""

    created_at: datetime

    class Config:
        from_attributes = True


class StockPriceBase(BaseModel):
    """Base stock price schema"""

    symbol: str = Field(..., min_length=1, max_length=10)
    price: Decimal = Field(..., gt=0, description="Current price")
    volume: Optional[int] = Field(None, ge=0, description="Trading volume")
    high: Optional[Decimal] = Field(None, gt=0, description="Day's high")
    low: Optional[Decimal] = Field(None, gt=0, description="Day's low")
    open_price: Optional[Decimal] = Field(None, gt=0, description="Opening price")
    close_price: Optional[Decimal] = Field(None, gt=0, description="Closing price")
    change: Optional[Decimal] = Field(0, description="Price change")
    change_percent: Optional[Decimal] = Field(0, description="Percentage change")


class StockPriceCreate(StockPriceBase):
    """Schema for creating stock price data"""

    pass


class StockPriceResponse(StockPriceBase):
    """Schema for stock price response"""

    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class StockWithLatestPrice(StockResponse):
    """Stock with latest price information"""

    latest_price: Optional[StockPriceResponse] = None


class StockListResponse(BaseModel):
    """Response schema for stock list"""

    stocks: List[StockWithLatestPrice]
    total: int
    page: int
    size: int
