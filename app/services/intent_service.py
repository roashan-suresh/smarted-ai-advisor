# Intent classification
# Determines what the user is asking so the chat service can route correctly

from enum import Enum


class Intent(str, Enum):
    GREETING              = "greeting"
    COURSE_QUESTION       = "course_question"
    COURSE_COMPARE        = "course_compare"
    POLICY_QUESTION       = "policy_question"
    BRAND_DEFENSE         = "brand_defense"
    RECOMMENDATION        = "recommendation"
    COMPETITOR_COMPARISON = "competitor_comparison"
    UNKNOWN               = "unknown"


# Keyword sets per intent
_BRAND_DEFENSE_KEYWORDS = {
    "scam", "fraud", "fake", "cheat", "cheating", "steal",
    "stole", "money gone", "not real", "beware", "trust",
    "legit", "legitimate", "genuine", "real company",
}

_POLICY_KEYWORDS = {
    "refund", "money back", "cancel", "cancellation",
    "reschedule", "postpone", "change course", "switch course",
    "privacy", "data", "terms", "conditions", "fee", "policy",
    "intellectual", "copyright", "payment", "grievance",
}

_COURSE_COMPARE_KEYWORDS = {
    "vs", "versus", "compare", "difference between",
    "better", "which one", "or",
}

_RECOMMENDATION_KEYWORDS = {
    "suggest", "recommend", "suitable",
    "which course", "what should i",
    "best course", "help me choose",
    "good for me", "i want to learn",
    "i am interested in",
    # Single-word fallbacks so partial messages still match
    "interested", "passionate", "curious", "explore",
}

_COMPETITOR_KEYWORDS = {
    "coursera", "udemy", "upgrad", "simplilearn", "edureka",
    "guvi", "internshala", "coding ninjas", "great learning",
    "scaler", "almabetter", "pw skills", "pwskills",
    "masai", "learnbay", "newton school", "vs", "better than",
    "compared to", "comparison", "difference between smarted",
    "other platforms", "other courses",
}

_GREETING_KEYWORDS = {
    "hi", "hello", "hey", "good morning", "good evening",
    "good afternoon", "howdy", "what's up", "wassup",
}


def _matches(text: str, words: set, keywords: set) -> bool:
    """Check both single-word and multi-word phrase matches."""
    if words & keywords:
        return True
    return any(kw in text for kw in keywords if " " in kw)


def classify(message: str) -> Intent:
    import re
    text = message.lower().strip()
    words = set(re.sub(r"[^\w\s]", " ", text).split())

    if words & _GREETING_KEYWORDS and len(words) <= 4:
        return Intent.GREETING

    if _matches(text, words, _COMPETITOR_KEYWORDS):
        return Intent.COMPETITOR_COMPARISON

    if _matches(text, words, _BRAND_DEFENSE_KEYWORDS):
        return Intent.BRAND_DEFENSE

    if _matches(text, words, _POLICY_KEYWORDS):
        return Intent.POLICY_QUESTION

    if _matches(text, words, _COURSE_COMPARE_KEYWORDS):
        return Intent.COURSE_COMPARE

    if _matches(text, words, _RECOMMENDATION_KEYWORDS):
        return Intent.RECOMMENDATION

    # Check if message contains any course-related words before defaulting
    _COURSE_KEYWORDS = {
        "course", "learn", "study", "teach", "class", "training",
        "curriculum", "syllabus", "program", "certificate", "internship",
        "placement", "job", "career", "skill", "enroll", "join",
    }
    if words & _COURSE_KEYWORDS:
        return Intent.COURSE_QUESTION

    return Intent.UNKNOWN
