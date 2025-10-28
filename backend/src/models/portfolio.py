"""
Portfolio models for user investments and watchlists
"""

from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.config.database import Base


class Watchlist(Base):
    """User's stock watchlists"""

    __tablename__ = "watchlists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False, default="My Watchlist")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    items = relationship(
        "WatchlistItem", back_populates="watchlist", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Watchlist {self.name} (User: {self.user_id})>"


class WatchlistItem(Base):
    """Items in a watchlist"""

    __tablename__ = "watchlist_items"

    id = Column(Integer, primary_key=True, index=True)
    watchlist_id = Column(
        Integer, ForeignKey("watchlists.id"), nullable=False, index=True
    )
    symbol = Column(String(10), ForeignKey("stocks.symbol"), nullable=False, index=True)
    added_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    watchlist = relationship("Watchlist", back_populates="items")
    stock = relationship("Stock", back_populates="watchlist_items")

    def __repr__(self):
        return f"<WatchlistItem {self.symbol} in watchlist {self.watchlist_id}>"


class Portfolio(Base):
    """User's stock portfolio with positions"""

    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False, default="My Portfolio")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    positions = relationship(
        "PortfolioPosition", back_populates="portfolio", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Portfolio {self.name} (User: {self.user_id})>"


class PortfolioPosition(Base):
    """Individual stock positions in a portfolio"""

    __tablename__ = "portfolio_positions"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(
        Integer, ForeignKey("portfolios.id"), nullable=False, index=True
    )
    symbol = Column(String(10), ForeignKey("stocks.symbol"), nullable=False, index=True)
    quantity = Column(Numeric(10, 2), nullable=False, default=0)
    average_cost = Column(Numeric(10, 2), nullable=False)
    purchase_date = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(String(500))

    # Relationships
    portfolio = relationship("Portfolio", back_populates="positions")
    stock = relationship("Stock", back_populates="portfolio_positions")

    def __repr__(self):
        return f"<PortfolioPosition {self.symbol}: {self.quantity} shares>"
