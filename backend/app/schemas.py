from pydantic import BaseModel
from typing import List

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model_id: str
    messages: List[Message]
    stream: bool = False

class ChatResponse(BaseModel):
    provider: str
    model: str
    output: str
