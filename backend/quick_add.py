import re


PRIORITY_KEYWORDS = [
    "urgent",
    "asap",
    "whenever",
    "low priority"
]

DATE_PHRASES = [
    "today",
    "tomorrow",
    "next week",
    "next monday",
    "next tuesday",
    "next wednesday",
    "next thursday",
    "next friday",
    "next saturday",
    "next sunday",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday"
]


def parse_task(description):

    working = description.lower()

    # -------------------------
    # Priority
    # -------------------------

    if "urgent" in working or "asap" in working:
        priority = "high"

    elif "whenever" in working or "low priority" in working:
        priority = "low"

    else:
        priority = "medium"

    # -------------------------
    # Due date
    # -------------------------

    due_date_hint = None

    date_candidates = [
        "today",
        "tomorrow",
        "next week",
        "next monday",
        "next tuesday",
        "next wednesday",
        "next thursday",
        "next friday",
        "next saturday",
        "next sunday",
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday"
    ]

    for phrase in date_candidates:

        if phrase in working:
            due_date_hint = phrase
            break

    # -------------------------
    # Remove priority words
    # -------------------------

    title = description

    for word in PRIORITY_KEYWORDS:
        title = re.sub(
            re.escape(word),
            "",
            title,
            flags=re.IGNORECASE
        )

    # -------------------------
    # Remove date phrase
    # -------------------------

    if due_date_hint:
        title = re.sub(
            re.escape(due_date_hint),
            "",
            title,
            flags=re.IGNORECASE
        )

    title = title.strip()

    if not title:
        title = "Untitled task"

    return {
        "title": title,
        "priority": priority,
        "due_date_hint": due_date_hint
    }