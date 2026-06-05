from pydantic import BaseModel
from uuid import UUID


class ChatStartRequest(BaseModel):
    user_id: int | None = None


class ChatStartResponse(BaseModel):
    session_id: str  # UUID public_id — never exposes the integer PK
    message: str


class ChatMessageRequest(BaseModel):
    session_id: str  # UUID public_id
    message: str


class ChatMessageResponse(BaseModel):
    session_id: str  # UUID public_id
    message: str
    intent: str | None = None
