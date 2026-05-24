from pathlib import Path
from pypdf import PdfReader
import json
import re

BROCHURE_DIR = Path(r"C:\SmartED\documents\brochures")
OUTPUT_FILE = Path("courses_1.json")


GLOBAL_DEFAULTS = {
    "status": "active",
    "difficulty": "From scratch to advanced",
    "prerequisites": [],
    "target_students": "College students from any major",
    "duration_months": 3,
    "training_months": 2,
    "internship_months": 1,
    "language": "English",
    "internship_included": True,
    "certificate_included": True,
    "lor_policy": "LOR is provided based on performance during the 3-month duration.",
    "placement_assistance": True,
    "placement_support_items": [
        "Resume building session",
        "Mock interview sessions"
    ],
    "course_url": None
}


COURSE_MAP = {

    "Full stack Web Development.pdf": {
        "slug": "full-stack-web-development",
        "title": "Full Stack Web Development",
        "category": "Software Development"
    },

    "Game Development. SmartED.pdf": {
        "slug": "game-development",
        "title": "Game Development",
        "category": "Game Development"
    },

    "smarted IOT.pdf": {
        "slug": "iot",
        "title": "Internet of Things",
        "category": "IoT & Embedded"
    },

    "SmartEd_ Digital Marketing.pdf": {
        "slug": "digital-marketing",
        "title": "Digital Marketing",
        "category": "Marketing"
    },

    "SmartEd_AI.pdf": {
        "slug": "artificial-intelligence",
        "title": "Artificial Intelligence",
        "category": "Artificial Intelligence"
    },

    "SmartEd_Autocad.pdf": {
        "slug": "autocad",
        "title": "AutoCAD",
        "category": "Design & CAD"
    },

    "SmartEd_BIO-INFORMATICS.pdf": {
        "slug": "bioinformatics",
        "title": "Bioinformatics",
        "category": "Biotechnology"
    },

    "SmartEd_Cloud Computing.pdf": {
        "slug": "cloud-computing",
        "title": "Cloud Computing",
        "category": "Cloud Computing"
    },

    "SmartEd_Cyber Security.pdf": {
        "slug": "cyber-security",
        "title": "Cyber Security",
        "category": "Cybersecurity"
    },

    "SmartEd_Data Science.pdf": {
        "slug": "data-science",
        "title": "Data Science",
        "category": "Data Science"
    },

    "SmartEd_Embedded systems.pdf": {
        "slug": "embedded-systems",
        "title": "Embedded Systems",
        "category": "IoT & Embedded"
    },

    "SmartEd_Finance.pdf": {
        "slug": "finance",
        "title": "Finance",
        "category": "Finance"
    },

    "SmartED_Genetic Engineering Curriculum.pdf": {
        "slug": "genetics",
        "title": "Genetics",
        "category": "Biotechnology"
    },

    "SmartED_Human_Resources.pdf": {
        "slug": "human-resources",
        "title": "Human Resources",
        "category": "Management"
    },

    "SmartEd_Machine Learning.pdf": {
        "slug": "machine-learning",
        "title": "Machine Learning",
        "category": "Machine Learning"
    },

    "SmartEd_NANOTECHNOLOGY.pdf": {
        "slug": "nano-technology",
        "title": "Nano Technology",
        "category": "Nanotechnology"
    },

    "stock marketing.pdf": {
        "slug": "stock-market-trading",
        "title": "Stock Market Trading",
        "category": "Finance"
    },

    "SmartED_VLSI Curriculum .pdf": {
        "slug": "vlsi-design",
        "title": "VLSI Design",
        "category": "Electronics & Hardware"
    },

    "SmartED_Business_Analytics.pdf": {
        "slug": "business-analytics",
        "title": "Business Analytics",
        "category": "Business & Data"
    }
}

def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_pdf_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages.append(page_text)

    return clean_text("\n".join(pages))


def extract_projects(text: str) -> list[str]:
    # Basic first-pass extraction.
    # You should manually review this later because brochure layouts can be messy.
    project_matches = re.findall(
        r"Project\s+(.*?)(?=Course Curriculum|Project|Our Alumni|$)",
        text,
        flags=re.IGNORECASE
    )

    projects = []
    for match in project_matches:
        cleaned = clean_text(match)
        if 10 <= len(cleaned) <= 250:
            projects.append(cleaned)

    return list(dict.fromkeys(projects))


def build_course_json(pdf_path: Path) -> dict:
    base = COURSE_MAP[pdf_path.name]
    text = extract_pdf_text(pdf_path)

    course = {
        **GLOBAL_DEFAULTS,
        **base,
        "short_description": text[:500],
        "raw_brochure_text": text,
        "projects": extract_projects(text),
        "skills_taught": [],
        "tools_used": [],
        "curriculum": []
    }

    return course


def main():
    courses = []

    for pdf_name in COURSE_MAP:
        pdf_path = BROCHURE_DIR / pdf_name

        if not pdf_path.exists():
            print(f"Missing file: {pdf_path}")
            continue

        courses.append(build_course_json(pdf_path))

    output = {
        "delivery_options": [
            {
                "mode": "recorded",
                "price_amount": 3500,
                "currency": "INR",
                "tax_text": "+ taxes",
                "enrollment_days": [5, 15, 25],
                "includes_recorded_access": True
            },
            {
                "mode": "live",
                "price_amount": 5500,
                "currency": "INR",
                "tax_text": "+ taxes",
                "enrollment_days": [5],
                "includes_recorded_access": True
            }
        ],
        "courses": courses
    }

    OUTPUT_FILE.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"Created {OUTPUT_FILE}")


if __name__ == "__main__":
    main()