"""
Stock model for storing stock information and prices
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    BigInteger,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.config.database import Base


class Stock(Base):
    """Stock model for storing stock symbols and basic information"""

    __tablename__ = "stocks"

    symbol = Column(String(10), primary_key=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    sector = Column(String(100))
    industry = Column(String(100))
    exchange = Column(String(50))
    currency = Column(String(10), default="USD")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    prices = relationship(
        "StockPrice", back_populates="stock", cascade="all, delete-orphan"
    )
    watchlist_items = relationship(
        "WatchlistItem", back_populates="stock", cascade="all, delete-orphan"
    )
    portfolio_positions = relationship(
        "PortfolioPosition", back_populates="stock", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Stock {self.symbol}: {self.name}>"


class StockPrice(Base):
    """Historical stock price data"""

    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), ForeignKey("stocks.symbol"), nullable=False, index=True)
    price = Column(Numeric(10, 2), nullable=False)
    volume = Column(BigInteger)
    high = Column(Numeric(10, 2))
    low = Column(Numeric(10, 2))
    open_price = Column(Numeric(10, 2), name="open")
    close_price = Column(Numeric(10, 2), name="close")
    change = Column(Numeric(10, 2), default=0)
    change_percent = Column(Numeric(5, 2), default=0)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    # Relationships
    stock = relationship("Stock", back_populates="prices")

    def __repr__(self):
        return f"<StockPrice {self.symbol}: ${self.price} @ {self.timestamp}>"
