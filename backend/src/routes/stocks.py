"""
Stock API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from src.config.database import get_db
from src.models.stock import Stock, StockPrice
from src.schemas.stock import (
    StockCreate,
    StockResponse,
    StockUpdate,
    StockPriceCreate,
    StockPriceResponse,
    StockWithLatestPrice,
    StockListResponse,
)

router = APIRouter(prefix="/api/stocks", tags=["stocks"])


@router.get("/", response_model=StockListResponse)
async def get_stocks(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    search: Optional[str] = Query(None, description="Search by symbol or name"),
    db: Session = Depends(get_db),
):
    """Get list of stocks with pagination and search"""
    query = db.query(Stock)

    # Apply search filter
    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(
            (Stock.symbol.ilike(search_term)) | (Stock.name.ilike(search_term))
        )

    # Get total count
    total = query.count()

    # Apply pagination
    stocks = query.offset(skip).limit(limit).all()

    # Get latest prices for each stock
    stocks_with_prices = []
    for stock in stocks:
        latest_price = (
            db.query(StockPrice)
            .filter(StockPrice.symbol == stock.symbol)
            .order_by(StockPrice.timestamp.desc())
            .first()
        )

        stock_data = StockWithLatestPrice.from_orm(stock)
        if latest_price:
            stock_data.latest_price = StockPriceResponse.from_orm(latest_price)
        stocks_with_prices.append(stock_data)

    return StockListResponse(
        stocks=stocks_with_prices,
        total=total,
        page=skip // limit + 1,
        size=limit,
    )


@router.get("/{symbol}", response_model=StockWithLatestPrice)
async def get_stock(symbol: str, db: Session = Depends(get_db)):
    """Get a specific stock by symbol"""
    stock = db.query(Stock).filter(Stock.symbol == symbol.upper()).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    # Get latest price
    latest_price = (
        db.query(StockPrice)
        .filter(StockPrice.symbol == symbol.upper())
        .order_by(StockPrice.timestamp.desc())
        .first()
    )

    stock_data = StockWithLatestPrice.from_orm(stock)
    if latest_price:
        stock_data.latest_price = StockPriceResponse.from_orm(latest_price)

    return stock_data


@router.post("/", response_model=StockResponse)
async def create_stock(stock: StockCreate, db: Session = Depends(get_db)):
    """Create a new stock"""
    # Check if stock already exists
    existing_stock = (
        db.query(Stock).filter(Stock.symbol == stock.symbol.upper()).first()
    )
    if existing_stock:
        raise HTTPException(status_code=400, detail="Stock already exists")

    # Create new stock
    db_stock = Stock(
        symbol=stock.symbol.upper(),
        name=stock.name,
        sector=stock.sector,
        industry=stock.industry,
        exchange=stock.exchange,
        currency=stock.currency,
    )

    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)

    return StockResponse.from_orm(db_stock)


@router.put("/{symbol}", response_model=StockResponse)
async def update_stock(
    symbol: str, stock_update: StockUpdate, db: Session = Depends(get_db)
):
    """Update stock information"""
    stock = db.query(Stock).filter(Stock.symbol == symbol.upper()).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    # Update fields
    update_data = stock_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(stock, field, value)

    db.commit()
    db.refresh(stock)

    return StockResponse.from_orm(stock)


@router.delete("/{symbol}")
async def delete_stock(symbol: str, db: Session = Depends(get_db)):
    """Delete a stock"""
    stock = db.query(Stock).filter(Stock.symbol == symbol.upper()).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    db.delete(stock)
    db.commit()

    return {"message": f"Stock {symbol} deleted successfully"}


@router.get("/{symbol}/prices", response_model=List[StockPriceResponse])
async def get_stock_prices(
    symbol: str,
    limit: int = Query(
        100, ge=1, le=1000, description="Number of price records to return"
    ),
    db: Session = Depends(get_db),
):
    """Get historical prices for a stock"""
    # Check if stock exists
    stock = db.query(Stock).filter(Stock.symbol == symbol.upper()).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    # Get prices
    prices = (
        db.query(StockPrice)
        .filter(StockPrice.symbol == symbol.upper())
        .order_by(StockPrice.timestamp.desc())
        .limit(limit)
        .all()
    )

    return [StockPriceResponse.from_orm(price) for price in prices]


@router.post("/{symbol}/prices", response_model=StockPriceResponse)
async def create_stock_price(
    symbol: str,
    price_data: StockPriceCreate,
    db: Session = Depends(get_db),
):
    """Add a new price record for a stock"""
    # Check if stock exists
    stock = db.query(Stock).filter(Stock.symbol == symbol.upper()).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    # Create price record
    db_price = StockPrice(
        symbol=symbol.upper(),
        price=price_data.price,
        volume=price_data.volume,
        high=price_data.high,
        low=price_data.low,
        open_price=price_data.open_price,
        close_price=price_data.close_price,
        change=price_data.change,
        change_percent=price_data.change_percent,
    )

    db.add(db_price)
    db.commit()
    db.refresh(db_price)

    return StockPriceResponse.from_orm(db_price)
