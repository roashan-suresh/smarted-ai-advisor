from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FeedbackRequest(BaseModel):
    session_id: str  # UUID public_id
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 (very unhappy) to 5 (very happy)")
    comment: Optional[str] = Field(None, max_length=1000)


class FeedbackResponse(BaseModel):
    id: int
    message: str
