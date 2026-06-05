# Retrieval service
# Fetches relevant context from PostgreSQL based on intent and query
# Supports: course SQL retrieval, policy chunk retrieval

from psycopg import Connection

from app.core.logging import logger


def get_all_courses(conn: Connection) -> list[dict]:
    """Return brief info for all active courses."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, slug, title, category, difficulty,
                   duration_months, target_students
            FROM courses
            WHERE status = 'active'
            ORDER BY title
            """
        )
        return cur.fetchall()


def get_course_detail(conn: Connection, slug: str) -> dict | None:
    """Return full course detail including skills, tools, curriculum."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT * FROM courses WHERE slug = %s", (slug,)
        )
        course = cur.fetchone()
        if not course:
            return None

        course_id = course["id"]

        cur.execute(
            "SELECT skill_name FROM course_skills WHERE course_id = %s",
            (course_id,),
        )
        course["skills"] = [r["skill_name"] for r in cur.fetchall()]

        cur.execute(
            "SELECT tool_name FROM course_tools WHERE course_id = %s",
            (course_id,),
        )
        course["tools"] = [r["tool_name"] for r in cur.fetchall()]

        cur.execute(
            "SELECT project_description FROM course_projects WHERE course_id = %s",
            (course_id,),
        )
        course["projects"] = [r["project_description"] for r in cur.fetchall()]

        cur.execute(
            """
            SELECT cc.module_order, cc.module_title,
                   array_agg(ct.topic_name ORDER BY ct.id) AS topics
            FROM course_curriculum cc
            LEFT JOIN curriculum_topics ct ON ct.curriculum_id = cc.id
            WHERE cc.course_id = %s
            GROUP BY cc.id, cc.module_order, cc.module_title
            ORDER BY cc.module_order
            """,
            (course_id,),
        )
        course["curriculum"] = cur.fetchall()

        return course


def get_policy_chunks(
    conn: Connection,
    policy_type: str | None = None,
    limit: int = 5,
) -> list[dict]:
    """Return semantic policy chunks, optionally filtered by policy type."""
    with conn.cursor() as cur:
        if policy_type:
            cur.execute(
                """
                SELECT chunk_text, metadata
                FROM document_chunks
                WHERE metadata->>'source_type' = 'policy'
                  AND metadata->>'policy_type' = %s
                LIMIT %s
                """,
                (policy_type, limit),
            )
        else:
            cur.execute(
                """
                SELECT chunk_text, metadata
                FROM document_chunks
                WHERE metadata->>'source_type' = 'policy'
                LIMIT %s
                """,
                (limit,),
            )
        return cur.fetchall()


def search_policy_chunks(
    conn: Connection,
    query: str,
    limit: int = 4,
) -> list[dict]:
    """
    Keyword-based policy chunk search.
    Searches chunk_text and answers_questions_like for relevant matches.
    Will be replaced by pgvector semantic search in a future step.
    """
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT chunk_text, metadata,
                   ts_rank(
                       to_tsvector('english', chunk_text),
                       plainto_tsquery('english', %s)
                   ) AS rank
            FROM document_chunks
            WHERE metadata->>'source_type' IN ('policy', 'smarted_facts')
              AND to_tsvector('english', chunk_text)
                  @@ plainto_tsquery('english', %s)
            ORDER BY rank DESC
            LIMIT %s
            """,
            (query, query, limit),
        )
        results = cur.fetchall()

        if not results:
            logger.debug(f"No FTS match for '{query}', falling back to all policy chunks")
            return get_policy_chunks(conn, limit=limit)

        return results


def resolve_session(conn: Connection, public_id: str) -> int | None:
    """Resolve a public UUID to the internal integer session ID. Returns None if not found."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id FROM chat_sessions WHERE public_id = %s",
            (public_id,),
        )
        row = cur.fetchone()
        return row["id"] if row else None


def session_exists(conn: Connection, session_id: int) -> bool:
    """Return True if the internal session ID exists in the database."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM chat_sessions WHERE id = %s",
            (session_id,),
        )
        return cur.fetchone() is not None


def get_chat_history(
    conn: Connection,
    session_id: int,
    limit: int = 8,
) -> list[dict]:
    """Return the last N messages for a session (for LLM context)."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT role, message
            FROM chat_messages
            WHERE session_id = %s
            ORDER BY created_at DESC
            LIMIT %s
            """,
            (session_id, limit),
        )
        rows = cur.fetchall()
        return list(reversed(rows))
