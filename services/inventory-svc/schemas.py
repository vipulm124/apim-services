
from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime


class StockOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    warehouse: str
    updated_at: datetime

class StockUpsert(BaseModel):
    product_id: uuid.UUID
    quantity: int
    warehouse: str = "main"

class StockAdjust(BaseModel):
    delta: int   # positive = restock, negative = deduct
