import re
from email.utils import parsedate_to_datetime


CONFIRMATION_PATTERNS = (
    r"^your application to (?P<role>.+?) at (?P<company>.+)$",
    r"^thank you for applying to (?P<role>.+?) at (?P<company>.+)$",
    r"^thank you for applying to (?P<company>.+?) for (?P<role>.+)$",
    r"^(?:.+?, )?your application was sent to (?P<company>.+)$",
)


def clean_value(value):
    if not value:
        return None
    return value.strip().rstrip("!.")


def email_date(value):
    try:
        return parsedate_to_datetime(value).date().isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def classify_email(email):
    subject = str(email.get("subject") or "").strip()
    sender = str(email.get("sender") or "").lower()

    normalized = re.sub(r"\\s+", " ", subject).strip()
    lower = normalized.lower()

    result = {
        **email,
        "category": "needs_review",
        "company": None,
        "role": None,
        "suggested_status": None,
        "email_date": email_date(email.get("date")),
        "classification_reason": (
            "The email subject does not establish an application outcome."
        ),
    }

    if re.match(
        r"^(?:re|fw|fwd|automatic reply|out of office)\\s*:",
        lower,
    ):
        result["classification_reason"] = (
            "A reply or forwarded message requires manual review."
        )
        return result

    if (
        "application is incomplete" in lower
        or "complete your application" in lower
        or "finish your application" in lower
    ):
        result["category"] = "incomplete_application"
        result["classification_reason"] = (
            "This message may concern an unfinished application."
        )
        return result

    if (
        "jobalerts-noreply@linkedin.com" in sender
        or re.search(
            r"apply now|job alert|jobs similar to|is hiring|jobs for you",
            lower,
        )
    ):
        result["category"] = "job_recommendation"
        result["classification_reason"] = (
            "A job recommendation is not an application confirmation."
        )
        return result

    if re.search(
        r"not moving forward|not selected|unable to offer|"
        r"application unsuccessful",
        lower,
    ):
        result["category"] = "possible_rejection"
        result["suggested_status"] = "rejected"
        result["classification_reason"] = (
            "The subject suggests a rejection. Confirm before updating."
        )
        return result

    if re.search(
        r"interview invitation|invite you to interview|"
        r"schedule your interview|interview request",
        lower,
    ):
        result["category"] = "possible_interview"
        result["suggested_status"] = "interview"
        result["classification_reason"] = (
            "The subject suggests an interview-related message."
        )
        return result

    for pattern in CONFIRMATION_PATTERNS:
        match = re.match(pattern, normalized, re.IGNORECASE)

        if match:
            fields = match.groupdict()

            result.update({
                "category": "application_confirmation",
                "company": clean_value(fields.get("company")),
                "role": clean_value(fields.get("role")),
                "suggested_status": "applied",
                "classification_reason": (
                    "Application confirmation pattern found. "
                    "Verify the extracted details before importing."
                ),
            })

            return result

    if re.search(
        r"thank(?:s| you) for applying|"
        r"(?:we )?received your application|"
        r"application confirmation|"
        r"application (?:received|submitted)",
        lower,
    ):
        result["category"] = "application_confirmation"
        result["suggested_status"] = "applied"
        result["classification_reason"] = (
            "Likely application confirmation. "
            "Company or role may need manual identification."
        )

        return result

    return result


def classify_job_emails(emails):
    return [classify_email(email) for email in emails]
