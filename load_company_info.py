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

COMPANY_POLICY_CONTENT = """
SmartED is a brand operated by USNG LEARNSPACE EDTECH PVT LTD,
a company registered under the Companies Act 2013.
CIN: U85307AP2023PTC111629
Corporate Office: No.3-7-240, Besta Veedi, Revenue Ward-3,
Tirupati, Chittoor, Andhra Pradesh, India - 517501.
Contact: operations@smarted.pro
Phone: 7892227891 (Tue–Sun, 11:30 AM – 8:30 PM)
Website: www.smarted.in and www.smarted.pro

SmartED provides skill-based training courses with internship,
certificate, and placement assistance for college students.
All courses are 3 months (2 months training + 1 month internship).
Certificates are issued upon successful completion.
Payments are processed securely via Razorpay, a regulated payment gateway.
The non-refundable payment policy is clearly stated before enrollment.
"""

COMPANY_INFO_CHUNKS = [
    {
        "policy_type": "company_info",
        "rule": "company_registration",
        "chunk_text": (
            "SmartED is a legitimate registered company. "
            "It is operated by USNG LEARNSPACE EDTECH PVT LTD, "
            "registered under the Companies Act 2013 with "
            "CIN: U85307AP2023PTC111629. "
            "Corporate office: No.3-7-240, Besta Veedi, Revenue Ward-3, "
            "Tirupati, Chittoor, Andhra Pradesh, India - 517501."
        ),
        "answers_questions_like": [
            "is SmartED a real company",
            "SmartED is fake",
            "SmartED fraud",
            "SmartED scam",
            "is SmartED registered",
            "SmartED legit or not",
            "SmartED cheating",
        ],
    },
    {
        "policy_type": "company_info",
        "rule": "certificate_legitimacy",
        "chunk_text": (
            "SmartED issues real certificates upon successful completion of courses. "
            "Certificates validate the skills learned during the program and can be "
            "used to enhance your resume and career opportunities. "
            "A Letter of Recommendation (LOR) is also provided based on performance."
        ),
        "answers_questions_like": [
            "is SmartED certificate real",
            "SmartED certificate fake",
            "does SmartED actually give certificate",
            "certificate value",
            "LOR from SmartED real",
            "they don't give certificates",
        ],
    },
    {
        "policy_type": "company_info",
        "rule": "placement_assistance_real",
        "chunk_text": (
            "SmartED's placement assistance is real and includes resume building sessions "
            "and mock interview preparation to help students get job-ready. "
            "It is designed to support students in their career journey after completing the course."
        ),
        "answers_questions_like": [
            "is placement assistance real",
            "SmartED placement fake",
            "do they actually help with jobs",
            "placement support genuine",
            "SmartED job placement scam",
            "mock interview real",
        ],
    },
    {
        "policy_type": "company_info",
        "rule": "payment_security",
        "chunk_text": (
            "All payments on SmartED are processed securely through Razorpay, "
            "a regulated and trusted payment gateway in India. "
            "SmartED does not handle raw payment credentials directly. "
            "Payment receipts and confirmations are issued for every transaction."
        ),
        "answers_questions_like": [
            "is payment safe on SmartED",
            "they took my money",
            "payment fraud",
            "SmartED stole money",
            "razorpay payment safe",
            "money gone no response",
        ],
    },
    {
        "policy_type": "company_info",
        "rule": "non_refundable_transparency",
        "chunk_text": (
            "SmartED's non-refundable payment policy is clearly stated before enrollment. "
            "Students are informed of this policy during registration and must acknowledge "
            "it before proceeding with payment. This is not a hidden clause — "
            "it is visible on the website and in all course materials."
        ),
        "answers_questions_like": [
            "hidden charges",
            "they didn't tell me no refund",
            "refund policy not disclosed",
            "SmartED tricked me",
            "they hide the no refund policy",
            "unfair payment policy",
        ],
    },
    {
        "policy_type": "company_info",
        "rule": "contact_verification",
        "chunk_text": (
            "You can verify and contact SmartED directly at any time. "
            "Email: operations@smarted.pro. "
            "Phone: 7892227891 (Tuesday to Sunday, 11:30 AM to 8:30 PM). "
            "Website: www.smarted.in and www.smarted.pro. "
            "All grievances are handled by a dedicated Grievance Officer available 11 AM to 9 PM."
        ),
        "answers_questions_like": [
            "how to contact SmartED",
            "SmartED not responding",
            "no one picking up",
            "SmartED support",
            "how to verify SmartED",
            "SmartED phone number",
            "SmartED email",
        ],
    },
    {
        "policy_type": "company_info",
        "rule": "general_fraud_defense",
        "chunk_text": (
            "SmartED is a legitimate edtech company that has trained students across India. "
            "It is a registered business with a transparent fee structure, "
            "real certifications, and dedicated support. "
            "If you have faced any issue, please contact operations@smarted.pro "
            "and a representative will personally reach out to resolve it."
        ),
        "answers_questions_like": [
            "SmartED is a scam",
            "SmartED fraud company",
            "don't trust SmartED",
            "SmartED is cheating students",
            "I was scammed by SmartED",
            "SmartED took money and disappeared",
            "beware of SmartED",
        ],
    },
]


def main():
    with psycopg.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:

            # Insert into policies table
            cur.execute(
                """
                INSERT INTO policies (policy_type, title, content, source_file, is_active)
                VALUES (%s, %s, %s, %s, TRUE)
                ON CONFLICT (policy_type) DO UPDATE SET
                    title      = EXCLUDED.title,
                    content    = EXCLUDED.content,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    "company_info",
                    "Company Information & Brand Defense",
                    COMPANY_POLICY_CONTENT.strip(),
                    "internal",
                ),
            )
            print("  Policy loaded: company_info")

            # Clear existing company_info chunks
            cur.execute(
                "DELETE FROM document_chunks WHERE metadata->>'policy_type' = 'company_info'"
            )

            # Insert chunks
            for chunk in COMPANY_INFO_CHUNKS:
                metadata = {
                    "source_type": "policy",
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

            print(f"  {len(COMPANY_INFO_CHUNKS)} company info chunks loaded.")

        conn.commit()

    print("\nDone.")


if __name__ == "__main__":
    main()
