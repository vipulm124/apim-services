import os
import sys
import logging
from contextlib import asynccontextmanager
from pathlib import Path
import uvicorn

SERVICE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SERVICE_DIR.parent))

from alembic import command
from alembic.config import Config
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from shared.migrator import run_migrations
from shared.database import get_db


from routers.orders import router as order_router

logger = logging.getLogger("order-svc")
logging.basicConfig(level=logging.INFO)




@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Running Migrations")
    run_migrations(SERVICE_DIR)
    print("Migrations complete.")
    yield


app = FastAPI(
    title="SmartMarket — Orders Service",
    description="Product catalogue API. APIM caches GET /orders for 60s.",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/orders",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(order_router,
                   prefix="/v1/orders")

@app.get("/")
async def home():
    print("Welcome home!")
    return{"msg":"Bitch ORders"}



@app.get("/health", tags=["Ops"])
async def health():
    return {"status": "ok", "service": "orders-svc"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8003)