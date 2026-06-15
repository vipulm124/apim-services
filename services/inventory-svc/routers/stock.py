import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, selectinload
from schemas import StockOut, StockAdjust, StockUpsert
from sqlalchemy import select, delete, update
from models import Stock
from shared.database import get_db


router = APIRouter()



@router.get("/", response_model=List[StockOut], tags=["Inventory"])
async def list_stock(
    warehouse: Optional[str] = Query(None),
    low_stock_threshold: Optional[int] = Query(None, description="Filter items below this qty"),
    db: Session = Depends(get_db),
):
    print("Received request to list stock")
    try:
        stmt = select(Stock)
        if warehouse:
            stmt = stmt.where(Stock.warehouse == warehouse)
        if low_stock_threshold is not None:
            stmt = stmt.where(Stock.quantity <= low_stock_threshold)
        result = db.execute(stmt)
        return result.scalars().all()
    except Exception as ex:
        print(f"Exception fetching stock list: {str(ex)}")
        raise HTTPException(status_code=500, detail="Unable to fetch stock list")



@router.get("/{product_id}", response_model=StockOut, tags=["Inventory"])
async def get_stock(product_id: uuid.UUID, db: Session = Depends(get_db)):
    result = db.execute(select(Stock).where(Stock.product_id == product_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(404, "Stock record not found for this product")
    return stock


@router.put("/", response_model=StockOut, status_code=201, tags=["Inventory"])
async def upsert_stock(payload: StockUpsert, db: Session = Depends(get_db)):
    """Create or replace stock record for a product."""
    result = db.execute(select(Stock).where(Stock.product_id == payload.product_id))
    stock = result.scalar_one_or_none()
    if stock:
        stock.quantity = payload.quantity
        stock.warehouse = payload.warehouse
    else:
        stock = Stock(**payload.model_dump())
        db.add(stock)
    db.commit()
    db.refresh(stock)
    return stock


@router.patch("/{product_id}/adjust", response_model=StockOut, tags=["Inventory"])
async def adjust_stock(product_id: uuid.UUID, payload: StockAdjust, db: Session = Depends(get_db)):
    """Adjust stock by delta (e.g. -1 on order, +50 on restock)."""
    result = db.execute(select(Stock).where(Stock.product_id == product_id))
    stock = result.scalar_one_or_none()
    if not stock:
        raise HTTPException(404, "Stock record not found")
    stock.quantity = max(0, stock.quantity + payload.delta)
    db.commit()
    return stock

