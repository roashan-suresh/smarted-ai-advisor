from fastapi import HTTPException, status


class CourseNotFound(HTTPException):
    def __init__(self, slug: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Course '{slug}' not found.",
        )


class SessionNotFound(HTTPException):
    def __init__(self, session_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session '{session_id}' not found.",
        )


class LLMError(HTTPException):
    def __init__(self, detail: str = "LLM service error."):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        )
