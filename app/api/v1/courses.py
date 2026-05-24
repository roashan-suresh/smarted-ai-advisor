from fastapi import APIRouter, Depends
from psycopg import Connection

from app.db.session import get_connection
from app.core.exceptions import CourseNotFound
from app.services.retrieval_service import get_all_courses, get_course_detail

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("/")
def list_courses(conn: Connection = Depends(get_connection)):
    return get_all_courses(conn)


@router.get("/{slug}")
def course_detail(slug: str, conn: Connection = Depends(get_connection)):
    course = get_course_detail(conn, slug)
    if not course:
        raise CourseNotFound(slug)
    return course
