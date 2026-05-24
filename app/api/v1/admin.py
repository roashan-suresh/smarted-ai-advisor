# Admin endpoints — protected by secret key header
# Not exposed to users. Used for maintenance tasks like DB cleanup.

from fastapi import APIRouter, Depends, HTTPException, Header
from psycopg import Connection

from app.config import settings
from app.db.session import get_connection
from app.core.logging import logger

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/cleanup")
def cleanup_old_sessions(
    x_admin_key: str = Header(...),
    conn: Connection = Depends(get_connection),
):
    """
    Delete chat sessions and messages older than 7 days.
    Requires X-Admin-Key header matching ADMIN_SECRET_KEY in .env
    """
    if x_admin_key != settings.admin_secret_key:
        raise HTTPException(status_code=403, detail="Forbidden.")

    with conn.cursor() as cur:
        cur.execute(
            """
            DELETE FROM chat_sessions
            WHERE created_at < NOW() - INTERVAL '7 days'
            """
        )
        deleted = cur.rowcount
    conn.commit()

    logger.info(f"DB cleanup: deleted {deleted} sessions older than 7 days.")
    return {"deleted_sessions": deleted, "message": f"Cleaned up {deleted} old sessions."}
