from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    language: str = "en"
    conversation_id: Optional[str] = None
    context_scheme_id: Optional[int] = None

class ChatResponse(BaseModel):
    reply: str
    language: str
    intent: str
    schemes: Optional[list[int]] = None
    needs_clarification: bool = False
    source_urls: Optional[list[str]] = None
