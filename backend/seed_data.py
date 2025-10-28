"""
Seed initial stock data into the database
This script populates the database with sample stock information
"""

import asyncio
from sqlalchemy.orm import Session
from src.config.database import SessionLocal, engine
from src.models import Stock, User
from src.config.database import Base

# Sample stock data
SAMPLE_STOCKS = [
    {
        "symbol": "AAPL",
        "name": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "MSFT",
        "name": "Microsoft Corporation",
        "sector": "Technology",
        "industry": "Software",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "GOOGL",
        "name": "Alphabet Inc.",
        "sector": "Technology",
        "industry": "Internet Content & Information",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "AMZN",
        "name": "Amazon.com Inc.",
        "sector": "Consumer Cyclical",
        "industry": "Internet Retail",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "META",
        "name": "Meta Platforms Inc.",
        "sector": "Technology",
        "industry": "Internet Content & Information",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "TSLA",
        "name": "Tesla Inc.",
        "sector": "Consumer Cyclical",
        "industry": "Auto Manufacturers",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "NVDA",
        "name": "NVIDIA Corporation",
        "sector": "Technology",
        "industry": "Semiconductors",
        "exchange": "NASDAQ",
    },
    {
        "symbol": "JPM",
        "name": "JPMorgan Chase & Co.",
        "sector": "Financial Services",
        "industry": "Banks",
        "exchange": "NYSE",
    },
    {
        "symbol": "V",
        "name": "Visa Inc.",
        "sector": "Financial Services",
        "industry": "Credit Services",
        "exchange": "NYSE",
    },
    {
        "symbol": "UNH",
        "name": "UnitedHealth Group Inc.",
        "sector": "Healthcare",
        "industry": "Healthcare Plans",
        "exchange": "NYSE",
    },
]


def create_tables():
    """Create all database tables"""
    print("📊 Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully")


def seed_stocks(db: Session):
    """Add sample stocks to the database"""
    print("🌱 Seeding stock data...")

    stocks_added = 0

    for stock_data in SAMPLE_STOCKS:
        # Check if stock already exists
        existing_stock = (
            db.query(Stock).filter(Stock.symbol == stock_data["symbol"]).first()
        )

        if existing_stock:
            print(f"   ⏭️  Stock {stock_data['symbol']} already exists")
            continue

        stock = Stock(**stock_data)
        db.add(stock)
        stocks_added += 1
        print(f"   ✅ Added {stock_data['symbol']}: {stock_data['name']}")

    db.commit()
    print(f"\n✅ Seeded {stocks_added} stocks successfully")
    return stocks_added


def main():
    """Main function to set up database and seed data"""
    print("=" * 50)
    print("Database Seeding Script")
    print("=" * 50)
    print()

    # Create tables
    create_tables()
    print()

    # Create database session
    db = SessionLocal()

    try:
        # Seed stocks
        stocks_added = seed_stocks(db)
        print()

        # Summary
        total_stocks = db.query(Stock).count()
        print("=" * 50)
        print("✅ Seeding complete!")
        print(f"   Total stocks in database: {total_stocks}")
        print("=" * 50)

    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
