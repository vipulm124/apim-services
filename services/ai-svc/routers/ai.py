import uuid, httpx
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session, selectinload
from schemas import Message, ChatRequest, ChatResponse, UsageLogOut
from sqlalchemy import select, delete, update
from models import UsageLog
from shared.database import get_db
import os

router = APIRouter()

AZURE_ENDPOINT   = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_KEY        = os.getenv("AZURE_OPENAI_KEY", "")
AZURE_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")



@router.post("/v1/chat", response_model=ChatResponse, tags=["AI"])
async def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    # APIM injects the subscription key as a header; we log it for quota tracking
    x_subscription_key: Optional[str] = Header(None, alias="X-Subscription-Key"),
):
    """
    Proxy to Azure OpenAI.
    APIM rate-limits this endpoint heavily (10 req/min free, 100 partner).
    The subscription key is forwarded by APIM for usage logging.
    """
    if not AZURE_ENDPOINT or not AZURE_KEY:
        # Return a mock response when Azure credentials aren't configured (local dev)
        mock_reply = "This is a mock AI response. Configure AZURE_OPENAI_* env vars for real responses."
        await _log_usage(db, x_subscription_key or "local", 10, 20, "mock")
        return ChatResponse(reply=mock_reply, prompt_tokens=10, completion_tokens=20, model="mock")

    url = f"{AZURE_ENDPOINT}openai/deployments/{AZURE_DEPLOYMENT}/chat/completions?api-version=2024-02-01"

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            url,
            headers={"api-key": AZURE_KEY, "Content-Type": "application/json"},
            json={
                "messages": [m.model_dump() for m in payload.messages],
                "max_tokens": payload.max_tokens,
                "temperature": payload.temperature,
            },
        )

    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)

    data = resp.json()
    usage = data.get("usage", {})
    reply = data["choices"][0]["message"]["content"]

    await _log_usage(
        db,
        x_subscription_key or "unknown",
        usage.get("prompt_tokens", 0),
        usage.get("completion_tokens", 0),
        AZURE_DEPLOYMENT,
    )

    return ChatResponse(
        reply=reply,
        prompt_tokens=usage.get("prompt_tokens", 0),
        completion_tokens=usage.get("completion_tokens", 0),
        model=AZURE_DEPLOYMENT,
    )


@router.get("/v1/usage", response_model=list[UsageLogOut], tags=["AI"])
async def get_usage(
    db: Session = Depends(get_db),
    x_subscription_key: Optional[str] = Header(None, alias="X-Subscription-Key"),
):
    """View usage logs for the current subscription key."""
    stmt = select(UsageLog)
    if x_subscription_key:
        stmt = stmt.where(UsageLog.subscription_key == x_subscription_key)
    result = db.execute(stmt.order_by(UsageLog.created_at.desc()).limit(100))
    return result.scalars().all()


async def _log_usage(db: Session, sub_key: str, prompt: int, completion: int, model: str):
    db.add(UsageLog(
        subscription_key=sub_key,
        prompt_tokens=prompt,
        completion_tokens=completion,
        model=model,
    ))
    db.commit()