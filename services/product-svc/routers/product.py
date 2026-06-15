import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import CategoryCreate, ProductOut, ProductBase, ProductCreate, ProductUpdate, CategoryOut, TokenRequest, TokenResponse
from sqlalchemy import select, delete, update
from models import Category, Product
from shared.database import get_db
from shared.auth import create_access_token

router = APIRouter()


# ----------Categories Endpoints----------
@router.post("/categories", tags=["Categories"])
async def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
        category = Category(name=payload.name)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    
@router.get("/categories", response_model=List[CategoryOut], tags=["Categories"])
async def list_categories(db: Session = Depends(get_db)):
    result = db.execute(select(Category))
    categories = result.scalars().all()
    return categories

# ----------Products Endpoints----------

@router.get("/products", response_model=List[ProductOut], tags=["Products"])
async def list_products(db: Session = Depends(get_db)):
    stmt = select(Product).options(selectinload(Product.category))
    result = db.execute(stmt)
    products = result.scalars().all()
    return products

@router.get("/{product_id}", response_model=ProductOut, tags=["Products"])
async def get_product(product_id: uuid.UUID, db: Session = Depends(get_db)):
    result = db.execute(
         select(Product).options(selectinload(Product.category)).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    if not product:
         raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=ProductOut, status_code=201, tags=["Products"])
async def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.patch("/{product_id}", response_model=ProductOut, tags=["Products"])
async def update_product(product_id: uuid.UUID, payload: ProductUpdate, db: Session = Depends(get_db)):
    result = db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    return product


@router.delete("/{product_id}", status_code=204, tags=["Products"])
async def delete_product(product_id: uuid.UUID, db: Session = Depends(get_db)):
    db.execute(delete(Product).where(Product.id == product_id))



# ── Auth endpoint (issues JWTs for other services) ────────────────────────────
@router.post("/v1/token", response_model=TokenResponse, tags=["Auth"])
async def issue_token(payload: TokenRequest):
    """
    Demo-only: issue a JWT for testing orders-svc auth.
    In production this would be handled by Entra ID / AAD.
    Pass tier='free' | 'partner' | 'enterprise' to test APIM product tiers.
    """
    token = create_access_token({
        "sub": str(uuid.uuid4()),
        "email": payload.email,
        "tier": payload.tier,
    })
    return TokenResponse(access_token=token)
