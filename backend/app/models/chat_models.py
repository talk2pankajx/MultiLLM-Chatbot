# backend/app/models/chat_models.py
from typing import List, Optional
from pydantic import BaseModel

class Message(BaseModel):
    role: str  # "system", "user", "assistant"
    content: str

class ChatRequest(BaseModel):
    model_id: str                 # e.g. "openai:gpt-4", "claude:claude-3-opus"
    messages: List[Message]       # conversation history
    stream: Optional[bool] = False

class ChatResponse(BaseModel):
    model_id: str
    reply: str
    usage: Optional[dict] = None  # tokens, latency, etc.
