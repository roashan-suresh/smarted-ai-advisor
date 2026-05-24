from pydantic import BaseModel


class ChatStartRequest(BaseModel):
    user_id: int | None = None


class ChatStartResponse(BaseModel):
    session_id: int
    message: str


class ChatMessageRequest(BaseModel):
    session_id: int
    message: str


class ChatMessageResponse(BaseModel):
    session_id: int
    message: str
    intent: str | None = None
