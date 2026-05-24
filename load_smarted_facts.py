import json
import os

import psycopg

DB_PARAMS = {
    "host": "localhost",
    "port": 5432,
    "dbname": "SmartED_AI",
    "user": "postgres",
    "password": "Roashu17$",
}

SMARTED_FACTS_CHUNKS = [
    {
        "policy_type": "smarted_facts",
        "rule": "course_duration",
        "chunk_text": (
            "All SmartED courses are exactly 3 months long. "
            "This includes 2 months of training followed by 1 month of internship. "
            "This applies to every course — Full Stack Web Development, AI, Data Science, "
            "Machine Learning, Cyber Security, Cloud Computing, and Game Development. "
            "There are no 6-month or 12-month courses at SmartED."
        ),
        "answers_questions_like": [
            "how long is the course",
            "course duration",
            "how many months",
            "when will the course end",
            "how long does it take",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "certificates_provided",
        "chunk_text": (
            "Upon completing a SmartED course, students receive the following: "
            "1. SmartED Course Completion Certificate — awarded after completing the training period. "
            "2. Internship Completion Certificate — affiliated with Smart India and Startup India, "
            "awarded after completing the 1-month internship. "
            "3. Letter of Recommendation (LOR) — provided based on the student's performance "
            "during the full 3-month duration of the course. "
            "SmartED does NOT provide third-party certifications like CompTIA, CISSP, AWS, or any other external certification."
        ),
        "answers_questions_like": [
            "what certificate will I get",
            "is the certificate valid",
            "do you give a certificate",
            "what certification after course",
            "LOR from SmartED",
            "internship certificate",
            "Smart India certificate",
            "Startup India certificate",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "placement_assistance",
        "chunk_text": (
            "SmartED's placement assistance currently includes: "
            "1. Resume building sessions — to help students create a professional resume. "
            "2. Mock interview sessions — to prepare students for real job interviews. "
            "SmartED does not guarantee job placement but provides these sessions to help "
            "students become job-ready after completing the course."
        ),
        "answers_questions_like": [
            "will I get a job",
            "placement assistance",
            "job support",
            "help with placement",
            "mock interview",
            "resume help",
            "career support after course",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "course_pricing",
        "chunk_text": (
            "SmartED offers two modes of delivery with the following pricing: "
            "1. Recorded mode — ₹3,500 + taxes. Enrollment available on the 5th, 15th, and 25th of each month. "
            "Includes access to recorded sessions. "
            "2. Live mode — ₹5,500 + taxes. Enrollment available on the 5th of each month only. "
            "Includes live sessions and access to recorded sessions. "
            "Both modes are for the same 3-month course (2 months training + 1 month internship)."
        ),
        "answers_questions_like": [
            "how much does the course cost",
            "course fee",
            "course price",
            "pricing",
            "how much to enroll",
            "live vs recorded price",
            "enrollment fee",
            "course charges",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "internship_details",
        "chunk_text": (
            "Every SmartED course includes a 1-month internship in the final month. "
            "The internship is part of the 3-month program and is not separate. "
            "Upon completing the internship, students receive an Internship Completion Certificate "
            "affiliated with Smart India and Startup India."
        ),
        "answers_questions_like": [
            "is there an internship",
            "internship details",
            "internship included",
            "internship certificate",
            "will I get internship experience",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "delivery_modes_same_curriculum",
        "chunk_text": (
            "SmartED offers two delivery modes — Recorded and Live. "
            "IMPORTANT: Both modes cover the EXACT SAME curriculum, content, modules, and topics. "
            "The difference is only in how the content is delivered: "
            "Recorded mode (₹3,500 + taxes): Self-paced, flexible schedule. "
            "Students study at their own time using pre-recorded sessions. "
            "Enrollment on 5th, 15th, or 25th of each month. "
            "Live mode (₹5,500 + taxes): Mentor-guided, interactive live sessions. "
            "Fixed schedule with a live instructor. "
            "Enrollment on 5th of each month only. "
            "Both modes include the internship, certificate, LOR, and placement assistance."
        ),
        "answers_questions_like": [
            "difference between recorded and live",
            "which mode is better",
            "live vs recorded",
            "is recorded and live same content",
            "do both modes have same curriculum",
            "recorded mode details",
            "live mode details",
            "self paced or live",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "available_courses",
        "chunk_text": (
            "SmartED offers EXACTLY these 19 courses and no others: "
            "1. Full Stack Web Development — HTML, CSS, JavaScript, React, Node.js, MongoDB. "
            "2. Game Development — Unity, C#, 2D/3D game design, game mechanics. "
            "3. Internet of Things (IoT) — sensors, microcontrollers, connectivity, embedded systems. "
            "4. Digital Marketing — SEO, social media, content marketing, analytics. "
            "5. Artificial Intelligence — Python, ML algorithms, neural networks, computer vision, NLP basics. "
            "6. AutoCAD — 2D/3D drafting, mechanical drawing, design tools, engineering blueprints. "
            "7. Bioinformatics — biological data analysis, genomics, Python for biology. "
            "8. Cloud Computing — AWS/Azure/GCP, cloud architecture, deployment, DevOps basics. "
            "9. Cyber Security — network security, ethical hacking, cryptography, penetration testing. "
            "10. Data Science — Python, statistics, data analysis, pandas, visualization, machine learning. "
            "11. Embedded Systems — microcontrollers, firmware, real-time systems, hardware programming. "
            "12. Finance — financial analysis, accounting fundamentals, investment basics. "
            "13. Genetics — molecular biology, gene expression, genetic data analysis. "
            "14. Human Resources — HR management, recruitment, payroll, labor laws. "
            "15. Machine Learning — supervised/unsupervised learning, regression, classification, deployment. "
            "16. Nano Technology — nanomaterials, nanotechnology applications, research methods. "
            "17. Stock Market Trading — technical analysis, candlestick patterns, derivatives, risk management, TradingView, Zerodha, Upstox, Fyers. "
            "18. VLSI Design — semiconductor devices, CMOS design, FPGA, ASIC design flow, physical design, Verilog/VHDL. "
            "19. Business Analytics — data analysis, predictive modeling, Tableau, Power BI, Hadoop, Spark, machine learning for business. "
            "There are NO other courses outside this list of 19."
        ),
        "answers_questions_like": [
            "what courses do you offer",
            "list of courses",
            "available courses",
            "which courses are there",
            "do you have NLP course",
            "do you have deep learning course",
            "what can I study at SmartED",
            "all courses",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "free_demo_session",
        "chunk_text": (
            "SmartED provides free demo sessions at no cost. "
            "The purpose of the demo session is to give students a preview of the course content quality "
            "so they can make an informed decision before enrolling. "
            "Demo sessions do NOT lead to any certificate, LOR, internship, or placement assistance — "
            "those are only provided upon completing a paid course. "
            "Students can attend a free demo to experience the teaching style and content before committing."
        ),
        "answers_questions_like": [
            "is there a free trial",
            "free demo session",
            "can I try before paying",
            "free class",
            "demo class",
            "sample class",
            "free session",
            "try the course for free",
            "can I attend one class for free",
        ],
    },
    {
        "policy_type": "smarted_facts",
        "rule": "enrollment_dates",
        "chunk_text": (
            "SmartED enrollment dates each month: "
            "Recorded mode: 5th, 15th, and 25th of every month. "
            "Live mode: 5th of every month only. "
            "Students must enroll on one of these dates to start the course."
        ),
        "answers_questions_like": [
            "when can I join",
            "enrollment date",
            "when does the course start",
            "batch start date",
            "next batch",
            "when to enroll",
        ],
    },
]


def main():
    with psycopg.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM document_chunks WHERE metadata->>'policy_type' = 'smarted_facts'"
            )

            for chunk in SMARTED_FACTS_CHUNKS:
                metadata = {
                    "source_type": "smarted_facts",
                    "policy_type": chunk["policy_type"],
                    "rule": chunk["rule"],
                    "answers_questions_like": chunk["answers_questions_like"],
                }
                cur.execute(
                    """
                    INSERT INTO document_chunks (course_id, chunk_text, metadata)
                    VALUES (NULL, %s, %s)
                    """,
                    (chunk["chunk_text"], json.dumps(metadata)),
                )
                print(f"  Loaded: {chunk['rule']}")

        conn.commit()

    print(f"\nDone. {len(SMARTED_FACTS_CHUNKS)} SmartED fact chunks loaded.")


if __name__ == "__main__":
    main()
