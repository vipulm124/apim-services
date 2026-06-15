

from pydantic import BaseModel, ConfigDict
from typing import Optional
import uuid
from datetime import datetime


class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: datetime
    model_config = {"from_attributes": True}

class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    category_id: uuid.UUID
    is_active: bool = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[uuid.UUID] = None
    is_active: Optional[bool] = None
    model_config = {"from_attributes": True}

class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryOut] = None
    model_config = {"from_attributes": True}

# Auth token schemas (this service issues demo JWTs)
class TokenRequest(BaseModel):
    email: str
    tier: str = "free"   # free | partner | enterprise

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"