import json
import os
from pathlib import Path

import psycopg

DB_PARAMS = {
    "host": "localhost",
    "port": 5432,
    "dbname": "SmartED_AI",
    "user": "postgres",
    "password": "Roashu17$",
}

POLICIES_DIR = Path(r"C:\SmartED\documents\policies")

# ─────────────────────────────────────────────
# FULL POLICY TEXT  (loaded from files)
# ─────────────────────────────────────────────

POLICY_SOURCES = [
    {
        "policy_type": "refund",
        "title": "Refund Policy",
        "source_file": "refund policy.txt",
    },
    {
        "policy_type": "course_change",
        "title": "Course Change Policy",
        "source_file": "refund policy.txt",
    },
    {
        "policy_type": "rescheduling",
        "title": "Rescheduling Policy",
        "source_file": "refund policy.txt",
    },
    {
        "policy_type": "cancellation",
        "title": "Cancellation Policy",
        "source_file": "refund policy.txt",
    },
    {
        "policy_type": "privacy",
        "title": "Privacy Policy",
        "source_file": "privacy policy.txt",
    },
    {
        "policy_type": "intellectual_property",
        "title": "Intellectual Property Policy",
        "source_file": "privacy policy.txt",
    },
    {
        "policy_type": "terms_and_conditions",
        "title": "Terms and Conditions",
        "source_file": "terms & conditions.txt",
    },
]


# ─────────────────────────────────────────────
# ATOMIC SEMANTIC CHUNKS
# Each chunk = one answerable rule/concept
# answers_questions_like = semantic anchors for retrieval
# ─────────────────────────────────────────────

POLICY_CHUNKS = [

    # ── REFUND ──────────────────────────────────────────────────────────────
    {
        "policy_type": "refund",
        "rule": "all_payments_final",
        "chunk_text": (
            "All payments made to SmartED are final and non-refundable. "
            "Once a transaction is processed, refunds will not be issued under any circumstances."
        ),
        "answers_questions_like": [
            "can I get a refund",
            "I want my money back",
            "cancel my payment",
            "is payment refundable",
            "payment reversal",
        ],
    },
    {
        "policy_type": "refund",
        "rule": "registration_fee_non_refundable",
        "chunk_text": (
            "The registration fee (pre-registration fee) is strictly non-refundable under any circumstances. "
            "It covers administrative, processing, and resource allocation costs committed on your behalf once paid."
        ),
        "answers_questions_like": [
            "is registration fee refundable",
            "get back registration money",
            "registration fee cancel",
            "pre registration refund",
        ],
    },
    {
        "policy_type": "refund",
        "rule": "refund_eligibility",
        "chunk_text": (
            "The only scenario where SmartED processes a refund is if the company fails to deliver "
            "the course within 30 days of the course start date. In no other circumstance will a refund be processed."
        ),
        "answers_questions_like": [
            "when can I get a refund",
            "refund conditions",
            "am I eligible for refund",
            "course not started refund",
            "when is refund possible",
        ],
    },
    {
        "policy_type": "refund",
        "rule": "refund_process",
        "chunk_text": (
            "To request a refund, email operations@smarted.pro. "
            "A SmartED representative will contact you at your registered phone number. "
            "All refunds are subject to statutory deductions."
        ),
        "answers_questions_like": [
            "how to request a refund",
            "refund process",
            "where to apply for refund",
            "contact for refund",
            "how to get refund",
        ],
    },
    {
        "policy_type": "refund",
        "rule": "refund_method",
        "chunk_text": (
            "Refunds are returned to the original payment source. "
            "Card payments are refunded to the same card and may take up to 30 days. "
            "Bank payments go back to the bank account. "
            "UPI, Razorpay, PhonePe, and Google Pay payments go back to the same source. "
            "No cash refunds are made under any circumstances."
        ),
        "answers_questions_like": [
            "how will I receive my refund",
            "refund to card",
            "UPI refund",
            "how long does refund take",
            "cash refund",
            "refund timeline",
        ],
    },

    # ── COURSE CHANGE ────────────────────────────────────────────────────────
    {
        "policy_type": "course_change",
        "rule": "course_change_allowed",
        "chunk_text": (
            "SmartED allows a one-time course change to an alternative program. "
            "This option is available once during the entire enrollment period."
        ),
        "answers_questions_like": [
            "can I change my course",
            "switch to another course",
            "move to different program",
            "change enrolled course",
        ],
    },
    {
        "policy_type": "course_change",
        "rule": "course_change_conditions",
        "chunk_text": (
            "To be eligible for a course change, SmartED must be notified in writing "
            "at least 1 week before the original course starts. "
            "The new course must have seats available and finish within 1 month of the original course end date."
        ),
        "answers_questions_like": [
            "course change requirements",
            "deadline to change course",
            "conditions for course change",
            "how early to request course change",
        ],
    },
    {
        "policy_type": "course_change",
        "rule": "course_change_fee",
        "chunk_text": (
            "A non-refundable processing fee of ₹800 must be paid within 3 days of course change approval. "
            "If switching to a higher-value course, you pay the price difference. "
            "Switching to a lower-value course gives no refund on the price difference."
        ),
        "answers_questions_like": [
            "course change fee",
            "cost to change course",
            "800 rupees course change",
            "price difference when changing course",
            "how much to change course",
        ],
    },
    {
        "policy_type": "course_change",
        "rule": "course_change_process",
        "chunk_text": (
            "Process to change your course: "
            "1. Email operations@smarted.pro with your course change request. "
            "2. Fill the Course Change Form within 3 business days of approval. "
            "3. Pay the ₹800 processing fee and any price difference. "
            "4. Receive confirmation within 5–7 business days."
        ),
        "answers_questions_like": [
            "how to change my course",
            "steps to switch course",
            "course change procedure",
            "course change form",
        ],
    },

    # ── RESCHEDULING ────────────────────────────────────────────────────────
    {
        "policy_type": "rescheduling",
        "rule": "rescheduling_by_smarted",
        "chunk_text": (
            "If SmartED fails to start a course within 30 business days of the published start date, "
            "students are entitled to either a full refund or the option to join a different batch or course. "
            "SmartED is not responsible for any travel, logistics, or personal expenses due to rescheduling."
        ),
        "answers_questions_like": [
            "course delayed by SmartED",
            "course not starting on time",
            "what if SmartED postpones",
            "delayed course refund",
            "SmartED reschedule policy",
        ],
    },
    {
        "policy_type": "rescheduling",
        "rule": "student_reschedule_conditions",
        "chunk_text": (
            "Students can request rescheduling at least 10 business days before the course starts. "
            "The rescheduled date must be within 90 days of the original start date. "
            "Rescheduling is subject to seat availability and does not allow a course change."
        ),
        "answers_questions_like": [
            "can I reschedule my course",
            "postpone my course",
            "change my course start date",
            "reschedule conditions",
            "move my batch date",
        ],
    },
    {
        "policy_type": "rescheduling",
        "rule": "reschedule_fee",
        "chunk_text": (
            "A rescheduling fee of ₹800 must be paid within 5 business days of approval. "
            "If the rescheduled course is of higher value, you pay the price difference. "
            "No refund is given if switching to a lower-value course."
        ),
        "answers_questions_like": [
            "how much to reschedule",
            "rescheduling fee",
            "800 reschedule charge",
            "cost of rescheduling",
        ],
    },
    {
        "policy_type": "rescheduling",
        "rule": "reschedule_process",
        "chunk_text": (
            "Process to reschedule your course: "
            "1. Email operations@smarted.pro with your reschedule request. "
            "2. Fill the Reschedule Course Form within 3 business days. "
            "3. Pay the ₹800 fee and any price difference. "
            "4. Receive confirmation within 5–7 business days."
        ),
        "answers_questions_like": [
            "how to reschedule my course",
            "rescheduling process",
            "steps to postpone course",
            "reschedule form",
        ],
    },

    # ── CANCELLATION ────────────────────────────────────────────────────────
    {
        "policy_type": "cancellation",
        "rule": "smarted_cancellation_rights",
        "chunk_text": (
            "SmartED reserves the right to cancel any session due to instructor unavailability, "
            "insufficient participants, or force majeure events such as earthquakes, floods, riots, "
            "curfew, bandh, protests, strikes, or civil unrest."
        ),
        "answers_questions_like": [
            "can SmartED cancel my class",
            "class cancelled",
            "session cancelled by SmartED",
            "force majeure cancellation",
            "what if course is cancelled",
        ],
    },

    # ── PRIVACY ─────────────────────────────────────────────────────────────
    {
        "policy_type": "privacy",
        "rule": "data_collected",
        "chunk_text": (
            "SmartED collects personal details such as name, email address, and phone number. "
            "It also collects account data, device and browser information, log data, "
            "and financial information for payment processing."
        ),
        "answers_questions_like": [
            "what data does SmartED collect",
            "what personal information is stored",
            "what do you know about me",
            "data collection policy",
        ],
    },
    {
        "policy_type": "privacy",
        "rule": "data_usage",
        "chunk_text": (
            "SmartED uses your data to deliver and improve services, communicate with you, "
            "analyze usage trends, respond to support requests, protect against fraud, "
            "and conduct research and promotions."
        ),
        "answers_questions_like": [
            "how is my data used",
            "why do you collect my information",
            "what does SmartED do with my data",
            "purpose of data collection",
        ],
    },
    {
        "policy_type": "privacy",
        "rule": "data_sharing",
        "chunk_text": (
            "SmartED may share your data with instructors, service providers, legal and regulatory bodies, "
            "in corporate transactions such as mergers, and with third-party advertisers "
            "on an aggregated or anonymized basis only."
        ),
        "answers_questions_like": [
            "do you sell my data",
            "who can see my information",
            "data sharing policy",
            "third party data access",
            "is my data shared",
        ],
    },
    {
        "policy_type": "privacy",
        "rule": "data_rights",
        "chunk_text": (
            "You can request to update, review, or delete your personal data by contacting "
            "operations@smarted.pro. You may also opt out of certain communications or data uses."
        ),
        "answers_questions_like": [
            "how to delete my data",
            "remove my personal information",
            "data deletion request",
            "opt out of communications",
            "right to be forgotten",
        ],
    },
    {
        "policy_type": "privacy",
        "rule": "data_security",
        "chunk_text": (
            "SmartED implements security measures to protect your personal data. "
            "However, no method is 100% secure. You are encouraged to safeguard your account credentials."
        ),
        "answers_questions_like": [
            "is my data safe",
            "how secure is SmartED",
            "data protection measures",
            "account security",
        ],
    },

    # ── INTELLECTUAL PROPERTY ───────────────────────────────────────────────
    {
        "policy_type": "intellectual_property",
        "rule": "content_ownership",
        "chunk_text": (
            "All content on SmartED's platform including videos, texts, images, and software "
            "is owned by SmartED or used under license. "
            "Users receive a limited, non-transferable license for personal educational use only. "
            "Unauthorized reproduction or distribution is prohibited."
        ),
        "answers_questions_like": [
            "can I download course videos",
            "can I share course content",
            "who owns SmartED content",
            "course material copyright",
            "can I use SmartED material",
        ],
    },
    {
        "policy_type": "intellectual_property",
        "rule": "infringement_reporting",
        "chunk_text": (
            "To report a copyright or trademark violation on SmartED's platform, "
            "email operations@smarted.pro with your contact details, "
            "a description of the infringing material, and a statement of ownership."
        ),
        "answers_questions_like": [
            "report copyright violation",
            "my content was stolen",
            "IP infringement report",
            "copyright claim SmartED",
        ],
    },

    # ── TERMS AND CONDITIONS ────────────────────────────────────────────────
    {
        "policy_type": "terms_and_conditions",
        "rule": "eligibility",
        "chunk_text": (
            "Users under 18 years of age must use the SmartED platform under parental "
            "or guardian supervision."
        ),
        "answers_questions_like": [
            "minimum age for SmartED",
            "can I join if I am under 18",
            "age requirement",
            "student age limit",
        ],
    },
    {
        "policy_type": "terms_and_conditions",
        "rule": "payment_processing",
        "chunk_text": (
            "Payments on SmartED are handled by third-party electronic payment processors such as Razorpay. "
            "SmartED is not liable for failed transactions, unauthorized charges, "
            "or technical issues with these payment processors."
        ),
        "answers_questions_like": [
            "payment failed",
            "transaction not processed",
            "payment gateway issue",
            "Razorpay problem",
            "money deducted but not enrolled",
        ],
    },
    {
        "policy_type": "terms_and_conditions",
        "rule": "pricing_changes",
        "chunk_text": (
            "SmartED reserves the right to change course pricing and billing terms at any time "
            "without prior notice. All applicable charges and taxes are payable upon notification."
        ),
        "answers_questions_like": [
            "course price increased",
            "fee changed without notice",
            "pricing update policy",
            "can SmartED change the price",
        ],
    },
    {
        "policy_type": "terms_and_conditions",
        "rule": "grievance_redressal",
        "chunk_text": (
            "For complaints or grievances, contact SmartED's Grievance Officer "
            "at operations@smarted.pro. The officer is available from 11:00 AM to 9:00 PM."
        ),
        "answers_questions_like": [
            "how to raise a complaint",
            "customer support contact",
            "grievance officer",
            "I have a complaint",
            "escalate issue to SmartED",
        ],
    },
    {
        "policy_type": "terms_and_conditions",
        "rule": "jurisdiction",
        "chunk_text": (
            "SmartED's Terms and Conditions are governed by the laws of India. "
            "Courts in Andhra Pradesh have exclusive jurisdiction over any disputes "
            "arising from these Terms."
        ),
        "answers_questions_like": [
            "legal jurisdiction SmartED",
            "which court handles SmartED disputes",
            "governing law",
            "where to sue SmartED",
        ],
    },
    {
        "policy_type": "terms_and_conditions",
        "rule": "no_warranty",
        "chunk_text": (
            "SmartED services are provided on an AS IS and AS AVAILABLE basis. "
            "SmartED makes no guarantees regarding the completeness or accuracy of any content on the platform."
        ),
        "answers_questions_like": [
            "does SmartED guarantee results",
            "accuracy of course content",
            "SmartED warranty",
            "is content guaranteed",
        ],
    },
    {
        "policy_type": "terms_and_conditions",
        "rule": "prohibited_conduct",
        "chunk_text": (
            "Users must not reverse engineer any part of the SmartED platform, "
            "use it for spam or unauthorized advertising, or engage in any activity "
            "that damages or interferes with SmartED's systems."
        ),
        "answers_questions_like": [
            "what is not allowed on SmartED",
            "prohibited activities",
            "banned actions on platform",
            "can I scrape SmartED",
        ],
    },
]


# ─────────────────────────────────────────────
# LOADERS
# ─────────────────────────────────────────────

def load_policies(cur):
    file_cache = {}

    for p in POLICY_SOURCES:
        filename = p["source_file"]
        if filename not in file_cache:
            file_cache[filename] = (POLICIES_DIR / filename).read_text(encoding="utf-8")

        cur.execute(
            """
            INSERT INTO policies (policy_type, title, content, source_file, is_active)
            VALUES (%s, %s, %s, %s, TRUE)
            ON CONFLICT (policy_type) DO UPDATE SET
                title      = EXCLUDED.title,
                content    = EXCLUDED.content,
                source_file = EXCLUDED.source_file,
                updated_at = CURRENT_TIMESTAMP
            """,
            (p["policy_type"], p["title"], file_cache[filename], p["source_file"]),
        )
        print(f"  Policy loaded: {p['policy_type']}")


def load_policy_chunks(cur):
    # Clear existing policy chunks to avoid duplicates on re-run
    cur.execute(
        "DELETE FROM document_chunks WHERE metadata->>'source_type' = 'policy'"
    )

    for chunk in POLICY_CHUNKS:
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

    print(f"  {len(POLICY_CHUNKS)} policy chunks loaded into document_chunks.")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    with psycopg.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:
            print("Loading policy full text...")
            load_policies(cur)

            print("\nLoading semantic policy chunks...")
            load_policy_chunks(cur)

        conn.commit()

    print("\nDone. All policies and chunks loaded into PostgreSQL.")


if __name__ == "__main__":
    main()
