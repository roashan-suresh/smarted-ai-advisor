from fastapi import APIRouter, Depends
from psycopg import Connection

from app.db.session import get_connection

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(conn: Connection = Depends(get_connection)):
    with conn.cursor() as cur:
        cur.execute("SELECT 1")
    return {"status": "ok", "database": "connected"}
