
import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from models import OrderStatus


class OrderItemIn(BaseModel):
    product_id: uuid.UUID
    product_name: str
    qty: int
    unit_price: float

class OrderItemOut(OrderItemIn):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID


class OrderCreate(BaseModel):
    items: List[OrderItemIn]
    

class OrderStatusUpdate(BaseModel):
    status: OrderStatus

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    customer_id: uuid.UUID
    customer_email: str
    status: OrderStatus
    total: float
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemOut] = []
