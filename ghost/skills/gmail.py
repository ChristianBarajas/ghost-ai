from pathlib import Path

import httplib2
from google.oauth2.credentials import Credentials
from google.auth.exceptions import RefreshError
from google_auth_httplib2 import AuthorizedHttp
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


SCOPES = {
    "https://www.googleapis.com/auth/gmail.readonly"
}

GMAIL_SKILLS = {
    "search_emails",
    "discover_job_applications",
}

MAX_RESULTS = 20

JOB_QUERY = (
    'newer_than:90d '
    '{subject:application subject:interview '
    'subject:recruiter subject:"next steps" '
    'subject:"thank you for applying" '
    'subject:"not moving forward"}'
)


class GmailConnectionError(RuntimeError):
    pass


def get_gmail_service():
    token = Path.home() / ".config" / "ghost" / "gmail_token.json"

    if not token.exists():
        raise GmailConnectionError(
            "Gmail is not connected. Authenticate GHOST first."
        )

    if token.stat().st_mode & 0o077:
        raise GmailConnectionError(
            "Gmail token permissions are too broad."
        )

    credentials = Credentials.from_authorized_user_file(str(token))

    if set(credentials.scopes or []) != SCOPES:
        raise GmailConnectionError(
            "Gmail token does not have the expected read-only scope."
        )

    http = AuthorizedHttp(
        credentials,
        http=httplib2.Http(timeout=15),
    )

    return build(
        "gmail",
        "v1",
        http=http,
        cache_discovery=False,
    )


def search_emails(query):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("A Gmail search query is required.")

    if len(query) > 1000:
        raise ValueError("Gmail search query is too long.")

    try:
        service = get_gmail_service()
        messages_api = service.users().messages()

        response = messages_api.list(
            userId="me",
            q=query.strip(),
            maxResults=MAX_RESULTS,
            includeSpamTrash=False,
            fields="messages(id),nextPageToken",
        ).execute()

        messages = []

        for item in response.get("messages", []):
            message = messages_api.get(
                userId="me",
                id=item["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"],
                fields="id,payload(headers(name,value))",
            ).execute()

            headers = {
                header["name"].lower(): header["value"]
                for header in message.get("payload", {}).get("headers", [])
            }

            messages.append({
                "id": message["id"],
                "subject": headers.get("subject", "(No subject)"),
                "sender": headers.get("from", "Unknown sender"),
                "date": headers.get("date", ""),
            })

        return {
            "emails": messages,
            "count": len(messages),
            "limit": MAX_RESULTS,
            "has_more": bool(response.get("nextPageToken")),
        }

    except GmailConnectionError:
        raise

    except RefreshError:
        raise RuntimeError(
            "Gmail authorization expired. Reconnect your Google account."
        ) from None

    except HttpError as error:
        raise RuntimeError(
            f"Gmail API request failed (HTTP {error.resp.status})."
        ) from None

    except Exception:
        raise RuntimeError(
            "GHOST could not complete the Gmail request."
        ) from None


def run_gmail_skill(skill_name, variables):
    if skill_name == "search_emails":
        result = search_emails(variables.get("gmail_query"))

    elif skill_name == "discover_job_applications":
        from ghost.skills.email_intelligence import classify_job_emails

        result = search_emails(JOB_QUERY)
        result["emails"] = classify_job_emails(
            result["emails"]
        )

        from ghost.skills.job_applications import list_applications

        result["existing_applications"] = [
            {"company": item["company"], "role": item["role"]}
            for item in list_applications()
        ]

    else:
        raise ValueError("Unsupported Gmail skill.")

    return {
        "success": True,
        "verified": True,
        "skill": skill_name,
        "provider": "gmail",
        "result": result,
    }
