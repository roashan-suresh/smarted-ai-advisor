import json
import os
from pathlib import Path

import psycopg

CATALOG_PATH = Path(r"C:\SmartED\courses.json")

DB_PARAMS = {
    "host": "localhost",
    "port": 5432,
    "dbname": "SmartED_AI",
    "user": "postgres",
    "password": "Roashu17$",
}


def load_delivery_options(cur, options):
    for opt in options:
        cur.execute(
            """
            INSERT INTO delivery_options (mode, price_amount, currency, tax_text, includes_recorded_access)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (mode) DO UPDATE SET
                price_amount = EXCLUDED.price_amount,
                currency = EXCLUDED.currency,
                tax_text = EXCLUDED.tax_text,
                includes_recorded_access = EXCLUDED.includes_recorded_access
            RETURNING id
            """,
            (
                opt["mode"],
                opt["price_amount"],
                opt.get("currency", "INR"),
                opt.get("tax_text", "+ taxes"),
                opt.get("includes_recorded_access", True),
            ),
        )
        delivery_id = cur.fetchone()[0]

        cur.execute(
            "DELETE FROM delivery_enrollment_days WHERE delivery_option_id = %s",
            (delivery_id,),
        )
        for day in opt.get("enrollment_days", []):
            cur.execute(
                "INSERT INTO delivery_enrollment_days (delivery_option_id, enrollment_day) VALUES (%s, %s)",
                (delivery_id, day),
            )


def load_course(cur, course):
    cur.execute(
        """
        INSERT INTO courses (
            slug, title, category, status, difficulty, short_description,
            raw_brochure_text, language, target_students, duration_months,
            training_months, internship_months, internship_included,
            certificate_included, placement_assistance, lor_policy, course_url
        )
        VALUES (
            %(slug)s, %(title)s, %(category)s, %(status)s, %(difficulty)s,
            %(short_description)s, %(raw_brochure_text)s, %(language)s,
            %(target_students)s, %(duration_months)s, %(training_months)s,
            %(internship_months)s, %(internship_included)s,
            %(certificate_included)s, %(placement_assistance)s,
            %(lor_policy)s, %(course_url)s
        )
        ON CONFLICT (slug) DO UPDATE SET
            title = EXCLUDED.title,
            category = EXCLUDED.category,
            status = EXCLUDED.status,
            difficulty = EXCLUDED.difficulty,
            short_description = EXCLUDED.short_description,
            raw_brochure_text = EXCLUDED.raw_brochure_text,
            language = EXCLUDED.language,
            target_students = EXCLUDED.target_students,
            duration_months = EXCLUDED.duration_months,
            training_months = EXCLUDED.training_months,
            internship_months = EXCLUDED.internship_months,
            internship_included = EXCLUDED.internship_included,
            certificate_included = EXCLUDED.certificate_included,
            placement_assistance = EXCLUDED.placement_assistance,
            lor_policy = EXCLUDED.lor_policy,
            course_url = EXCLUDED.course_url
        RETURNING id
        """,
        {
            "slug": course["slug"],
            "title": course["title"],
            "category": course.get("category"),
            "status": course.get("status", "active"),
            "difficulty": course.get("difficulty"),
            "short_description": course.get("short_description"),
            "raw_brochure_text": course.get("raw_brochure_text"),
            "language": course.get("language", "English"),
            "target_students": course.get("target_students"),
            "duration_months": course.get("duration_months", 3),
            "training_months": course.get("training_months", 2),
            "internship_months": course.get("internship_months", 1),
            "internship_included": course.get("internship_included", True),
            "certificate_included": course.get("certificate_included", True),
            "placement_assistance": course.get("placement_assistance", True),
            "lor_policy": course.get("lor_policy"),
            "course_url": course.get("course_url"),
        },
    )
    course_id = cur.fetchone()[0]

    cur.execute("DELETE FROM course_skills WHERE course_id = %s", (course_id,))
    for skill in course.get("skills_taught", []):
        cur.execute(
            "INSERT INTO course_skills (course_id, skill_name) VALUES (%s, %s)",
            (course_id, skill),
        )

    cur.execute("DELETE FROM course_tools WHERE course_id = %s", (course_id,))
    for tool in course.get("tools_used", []):
        cur.execute(
            "INSERT INTO course_tools (course_id, tool_name) VALUES (%s, %s)",
            (course_id, tool),
        )

    cur.execute("DELETE FROM course_projects WHERE course_id = %s", (course_id,))
    for project in course.get("projects", []):
        cur.execute(
            "INSERT INTO course_projects (course_id, project_description) VALUES (%s, %s)",
            (course_id, project),
        )

    cur.execute(
        "DELETE FROM placement_support_items WHERE course_id = %s", (course_id,)
    )
    for item in course.get("placement_support_items", []):
        cur.execute(
            "INSERT INTO placement_support_items (course_id, support_item) VALUES (%s, %s)",
            (course_id, item),
        )

    cur.execute(
        """
        DELETE FROM curriculum_topics
        WHERE curriculum_id IN (
            SELECT id FROM course_curriculum WHERE course_id = %s
        )
        """,
        (course_id,),
    )
    cur.execute(
        "DELETE FROM course_curriculum WHERE course_id = %s", (course_id,)
    )
    for order, module in enumerate(course.get("curriculum", []), start=1):
        cur.execute(
            """
            INSERT INTO course_curriculum (course_id, module_order, module_title)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (course_id, order, module["module"]),
        )
        curriculum_id = cur.fetchone()[0]

        for topic in module.get("topics", []):
            cur.execute(
                "INSERT INTO curriculum_topics (curriculum_id, topic_name) VALUES (%s, %s)",
                (curriculum_id, topic),
            )

    return course_id


def main():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8-sig"))

    with psycopg.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:
            load_delivery_options(cur, catalog.get("delivery_options", []))

            for course in catalog.get("courses", []):
                course_id = load_course(cur, course)
                print(f"  Loaded: {course['slug']} (id={course_id})")

        conn.commit()

    print("\nDone. SmartED catalog loaded into PostgreSQL.")


if __name__ == "__main__":
    main()
