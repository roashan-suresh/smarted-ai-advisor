# Feedback endpoints
# POST /feedback     — submit a rating after a chat session (called by frontend)
# GET  /admin/feedback — view low ratings (called by operations team)

from fastapi import APIRouter, Depends, HTTPException, Header, Query
from psycopg import Connection

from app.db.session import get_connection
from app.config import settings
from app.schemas.feedback import FeedbackRequest, FeedbackResponse
from app.services.retrieval_service import resolve_session
from app.core.logging import logger

router = APIRouter(tags=["feedback"])


@router.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(
    body: FeedbackRequest,
    conn: Connection = Depends(get_connection),
):
    """
    Submit a rating for a completed chat session.
    Called by the frontend after the user closes the chat.
    """
    # Resolve UUID public_id to internal session ID
    internal_id = resolve_session(conn, body.session_id)
    if internal_id is None:
        raise HTTPException(status_code=404, detail="Session not found.")

    # Verify no feedback submitted yet
    with conn.cursor() as cur:
        cur.execute("SELECT 1 FROM feedback WHERE session_id = %s", (internal_id,))
        if cur.fetchone():
            raise HTTPException(status_code=409, detail="Feedback already submitted for this session.")

        cur.execute(
            """
            INSERT INTO feedback (session_id, rating, comment)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (internal_id, body.rating, body.comment),
        )
        feedback_id = cur.fetchone()["id"]
    conn.commit()

    logger.info(f"Feedback received: session={body.session_id} rating={body.rating}/5")

    return FeedbackResponse(
        id=feedback_id,
        message="Thank you for your feedback!",
    )


@router.get("/admin/feedback")
def get_feedback(
    x_admin_key: str = Header(...),
    max_rating: int = Query(default=3, ge=1, le=5, description="Return feedback at or below this rating"),
    limit: int = Query(default=50, ge=1, le=200),
    conn: Connection = Depends(get_connection),
):
    """
    Fetch low-rated feedback for the operations team.
    Protected by X-Admin-Key header.
    Default: returns all sessions rated 3 or below.
    """
    if x_admin_key != settings.admin_secret_key:
        raise HTTPException(status_code=403, detail="Forbidden.")

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                f.id,
                f.session_id,
                f.rating,
                f.comment,
                f.created_at
            FROM feedback f
            WHERE f.rating <= %s
            ORDER BY f.created_at DESC
            LIMIT %s
            """,
            (max_rating, limit),
        )
        rows = cur.fetchall()

    return {
        "count": len(rows),
        "max_rating_filter": max_rating,
        "results": [dict(r) for r in rows],
    }
