
from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime
from typing import List

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    max_tokens: int = 500
    temperature: float = 0.7

class ChatResponse(BaseModel):
    reply: str
    prompt_tokens: int
    completion_tokens: int
    model: str

class UsageLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    subscription_key: str
    prompt_tokens: int
    completion_tokens: int
    model: str
    created_at: datetime