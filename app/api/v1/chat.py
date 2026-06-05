from fastapi import APIRouter, Depends, HTTPException, Request
from psycopg import Connection

from app.db.session import get_connection
from app.config import settings
from app.schemas.chat import (
    ChatStartRequest,
    ChatStartResponse,
    ChatMessageRequest,
    ChatMessageResponse,
)
from app.services.chat_service import start_session, handle_message
from app.services.retrieval_service import session_exists, resolve_session
from app.core.rate_limit import is_rate_limited

router = APIRouter(prefix="/chat", tags=["chat"])

_MAYA_DISABLED_RESPONSE = (
    "Maya is temporarily unavailable. Please contact us at "
    "operations@smarted.pro or call +91 7892227891 (Tue–Sun, 11:30 AM – 8:30 PM)."
)


@router.post("/start", response_model=ChatStartResponse)
def chat_start(
    body: ChatStartRequest,
    conn: Connection = Depends(get_connection),
):
    if not settings.maya_enabled:
        return ChatStartResponse(session_id="disabled", message=_MAYA_DISABLED_RESPONSE)
    session_id, message = start_session(conn, user_id=body.user_id)
    return ChatStartResponse(session_id=session_id, message=message)


@router.post("/message", response_model=ChatMessageResponse)
def chat_message(
    request: Request,
    body: ChatMessageRequest,
    conn: Connection = Depends(get_connection),
):
    if len(body.message) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Message too long. Please keep your message under 1000 characters.",
        )
    client_ip = request.client.host
    if is_rate_limited(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Too many messages. Please slow down and try again in a minute.",
        )
    internal_id = resolve_session(conn, body.session_id)
    if internal_id is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found. Please refresh and start a new chat.",
        )
    response, intent = handle_message(conn, internal_id, body.message)
    return ChatMessageResponse(
        session_id=body.session_id,
        message=response,
        intent=intent,
    )
