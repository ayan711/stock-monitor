"""
Database configuration and connection setup
"""

from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import os

# Database URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg://admin:password@localhost:5432/stockmarket"
)

# Create engine
# poolclass=NullPool disables connection pooling for now (we'll add it later)
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Log all SQL queries (disable in production)
    poolclass=NullPool,
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

# Metadata for database operations
metadata = MetaData()


def get_db():
    """
    Dependency for getting database session
    Usage in FastAPI routes:

    @app.get("/items")
    async def get_items(db: Session = Depends(get_db)):
        return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
