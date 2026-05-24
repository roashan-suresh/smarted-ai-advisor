from pydantic import BaseModel


class CourseBase(BaseModel):
    slug: str
    title: str
    category: str | None
    difficulty: str | None
    duration_months: int
    language: str


class CourseListItem(CourseBase):
    id: int
    status: str


class CourseDetail(CourseBase):
    id: int
    short_description: str | None
    target_students: str | None
    training_months: int
    internship_months: int
    internship_included: bool
    certificate_included: bool
    placement_assistance: bool
    lor_policy: str | None
    course_url: str | None
    skills: list[str] = []
    tools: list[str] = []
    projects: list[str] = []
    curriculum: list[dict] = []
