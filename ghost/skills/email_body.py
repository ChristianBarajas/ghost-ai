import base64
import re
from html.parser import HTMLParser

from ghost.skills.email_intelligence import classify_email


MAX_TEXT = 12000


class VisibleHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "blockquote", "head"}:
            self.hidden += 1
        elif not self.hidden and tag in {"p", "div", "br", "li", "tr", "td"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "blockquote", "head"}:
            self.hidden = max(0, self.hidden - 1)
        elif not self.hidden and tag in {"p", "div", "li", "tr"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def message_text(payload):
    plain, html = [], []

    def visit(part, depth=0):
        headers = {
            h["name"].lower(): h["value"]
            for h in part.get("headers", [])
        }

        kind = part.get("mimeType", "").lower()

        if (
            depth > 10
            or part.get("filename")
            or "attachment" in headers.get(
                "content-disposition", ""
            ).lower()
            or kind == "message/rfc822"
        ):
            return

        data = part.get("body", {}).get("data")

        if kind in {"text/plain", "text/html"} and data:
            try:
                data = data[:64000]

                value = base64.urlsafe_b64decode(
                    data + "=" * (-len(data) % 4)
                ).decode("utf-8", errors="replace")

            except (ValueError, TypeError):
                return

            (plain if kind == "text/plain" else html).append(value)

        for child in part.get("parts", []):
            visit(child, depth + 1)

    visit(payload)

    if plain:
        text = "\n".join(plain)
    else:
        parser = VisibleHTML()
        parser.feed("\n".join(html))
        text = "".join(parser.parts)

    text = re.split(
        r"(?im)^On .+ wrote:\s*$|^-+\s*Original Message\s*-+",
        text,
        maxsplit=1,
    )[0]

    return "\n".join(
        line for line in text.splitlines()
        if not line.lstrip().startswith(">")
    )[:MAX_TEXT]


def field(text, labels):
    match = re.search(
        r"(?im)^\s*(?:" + labels + r")\s*:\s*([^\r\n]{1,180})",
        text,
    )

    return (
        match.group(1).strip().rstrip("!.")
        if match else None
    )


def enrich_email(email, text):
    result = classify_email(email)
    subject = email.get("subject", "")

    if (
        re.match(
            r"(?i)^(re|fw|fwd|automatic reply|out of office)\s*:",
            subject,
        )
        or result["category"] in {
            "incomplete_application",
            "job_recommendation",
        }
    ):
        return result

    if not re.search(
        r"(?i)appl(?:ication|ying|ied)|interview|recruiter",
        subject,
    ):
        return result

    text = text[:MAX_TEXT]
    flat = " ".join(text.split())

    rejection = re.search(
        r"(?i)we (?:have )?(?:decided|chosen) not to (?:move|proceed)|"
        r"we (?:will not|won't|are unable to) (?:be moving|move|proceed)|"
        r"we (?:have )?(?:decided|chosen) to (?:pursue|move forward with) other candidates|"
        r"your application (?:was|has been) (?:unsuccessful|rejected)|"
        r"we regret to inform you that (?:you|your application)",
        flat,
    )

    interview = re.search(
        r"(?i)we (?:would like to|are pleased to) invite you to (?:an? )?interview|"
        r"we (?:would like to|want to) schedule (?:an? |your )?interview",
        flat,
    )

    incomplete = re.search(
        r"(?i)your application (?:is incomplete|has not been submitted)|"
        r"please complete your application",
        flat,
    )

    if incomplete:
        result.update(
            category="incomplete_application",
            suggested_status=None,
            classification_reason=(
                "Message text suggests an unfinished application."
            ),
        )

    elif rejection and interview:
        result.update(
            category="needs_review",
            suggested_status=None,
            classification_reason=(
                "Message text contains conflicting signals."
            ),
        )

    elif rejection:
        result.update(
            category="possible_rejection",
            suggested_status="rejected",
            classification_reason=(
                "Rejection language found in message text. "
                "Review before updating."
            ),
        )

    elif interview:
        result.update(
            category="possible_interview",
            suggested_status="interview",
            classification_reason=(
                "Interview invitation language found in message text. "
                "Review before updating."
            ),
        )

    elif result["category"] == "needs_review" and re.search(
        r"(?i)we (?:have )?received your application|"
        r"your application has been (?:received|successfully submitted)",
        flat,
    ):
        result.update(
            category="application_confirmation",
            suggested_status="applied",
            classification_reason=(
                "Application receipt language found in message text."
            ),
        )

    company = field(text, r"company|employer|organization")
    role = field(text, r"job title|position|role|job name")

    pair = re.search(
        r"(?i)(?:thank you for (?:applying for|your interest in)|"
        r"received your application for)\s+(?:the\s+)?"
        r"([^.!\n]{2,140}?)\s+(?:position|role)\s+at\s+([^.!\n]{2,100})",
        text,
    )

    if pair:
        role = role or pair.group(1).strip()
        company = company or pair.group(2).strip()

    update = re.match(
        r"(?i)^(.+?)\s+-\s+in response to your application for (.+)$",
        subject,
    )

    if update:
        company = company or update.group(1).strip()
        role = role or update.group(2).strip()

    if result["category"] == "application_confirmation" and role:
        simple = re.match(
            r"(?i)^thank you for applying to (.{1,120})$",
            subject,
        )

        if simple:
            candidate = simple.group(1).strip().rstrip("!.")

            if candidate.casefold() != role.casefold():
                company = company or candidate

    result["company"] = result["company"] or company
    result["role"] = result["role"] or role

    result["requisition"] = field(
        text, r"requisition(?: id| number)?|job id|req id"
    )

    if result["category"] == "application_confirmation" and (company or role):
        result["classification_reason"] = (
            "Application confirmation with extracted details. "
            "Verify before importing."
        )

    return result
