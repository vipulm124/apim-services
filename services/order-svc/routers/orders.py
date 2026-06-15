"""orders-svc/routers/orders.py"""

import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload, Session

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from models import Order, OrderItem
from schemas import OrderCreate, OrderOut, OrderStatusUpdate
from shared.auth import TokenData, require_auth
from shared.database import get_db

router = APIRouter()


@router.post("/", response_model=OrderOut, status_code=201, tags=["Orders"])
async def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    token: TokenData = Depends(require_auth),   # ← APIM JWT policy validates this
):
    """
    Create an order. Requires a valid JWT (issued by products-svc /token).
    APIM inbound policy validates the JWT before this service is even reached.
    """
    total = sum(i.qty * i.unit_price for i in payload.items)
    order = Order(
        customer_id=uuid.UUID(token.sub),
        customer_email=token.email or "unknown@example.com",
        total=total,
    )
    db.add(order)
    db.commit()

    for item in payload.items:
        db.add(OrderItem(order_id=order.id, **item.model_dump()))

    db.commit()
    db.refresh(order)
    return order


@router.get("/", response_model=List[OrderOut], tags=["Orders"])
async def list_my_orders(
    db: Session = Depends(get_db),
    token: TokenData = Depends(require_auth),
):
    """Returns only orders belonging to the authenticated customer."""
    result = db.execute(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.customer_id == uuid.UUID(token.sub))
        .order_by(Order.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{order_id}", response_model=OrderOut, tags=["Orders"])
async def get_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    token: TokenData = Depends(require_auth),
):
    result = db.execute(
        select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(404, "Order not found")
    if order.customer_id != uuid.UUID(token.sub):
        raise HTTPException(403, "Not your order")
    return order


@router.patch("/{order_id}/status", response_model=OrderOut, tags=["Orders"])
async def update_status(
    order_id: uuid.UUID,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
    token: TokenData = Depends(require_auth),
):
    """Partner/Enterprise only endpoint — test APIM product-tier policy here."""
    result = db.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(404, "Order not found")
    order.status = payload.status
    db.commit()
    return order
