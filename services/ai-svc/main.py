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


from routers.ai import router as ai_router

logger = logging.getLogger("ai-svc")
logging.basicConfig(level=logging.INFO)




@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Running Migrations")
    run_migrations(SERVICE_DIR)
    print("Migrations complete.")
    yield


app = FastAPI(
    title="SmartMarket — AI Service",
    description="AI usage API. APIM caches GET /inventory for 60s.",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/ai",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai_router, prefix="/v1/ai")

@app.get("/")
async def home():
    print("Welcome home!")
    return{"msg":"AI Service"}




@app.get("/health", tags=["Ops"])
async def health():
    return {"status": "ok", "service": "ai-svc"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8002)