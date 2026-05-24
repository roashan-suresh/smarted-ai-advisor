from fastapi import APIRouter, Depends, HTTPException, Request
from psycopg import Connection

from app.db.session import get_connection
from app.schemas.chat import (
    ChatStartRequest,
    ChatStartResponse,
    ChatMessageRequest,
    ChatMessageResponse,
)
from app.services.chat_service import start_session, handle_message
from app.services.retrieval_service import session_exists
from app.core.rate_limit import is_rate_limited

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/start", response_model=ChatStartResponse)
def chat_start(
    body: ChatStartRequest,
    conn: Connection = Depends(get_connection),
):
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
    if not session_exists(conn, body.session_id):
        raise HTTPException(
            status_code=404,
            detail="Session not found. Please refresh and start a new chat.",
        )
    response, intent = handle_message(conn, body.session_id, body.message)
    return ChatMessageResponse(
        session_id=body.session_id,
        message=response,
        intent=intent,
    )
