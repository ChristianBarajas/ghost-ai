from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from ghost.memory.database import get_connection


CLOSED_STATUSES = {
    "rejected",
    "withdrawn",
    "offer",
    "accepted",
    "declined",
}


def initialize_job_applications():
    """
    Create persistent storage for job applications.

    Uses the same SQLite database as the rest of GHOST.
    """

    connection = get_connection()

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS job_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            company TEXT NOT NULL,
            role TEXT NOT NULL,

            status TEXT NOT NULL DEFAULT 'applied',

            location TEXT,
            salary TEXT,
            source TEXT,
            job_url TEXT,
            notes TEXT,

            applied_at TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()
    connection.close()


def _normalize_status(
    status: str,
) -> str:
    return (
        status.strip()
        .lower()
        .replace(" ", "_")
    )


def _row_to_application(
    row,
) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "company": row["company"],
        "role": row["role"],
        "status": row["status"],
        "location": row["location"],
        "salary": row["salary"],
        "source": row["source"],
        "job_url": row["job_url"],
        "notes": row["notes"],
        "applied_at": row["applied_at"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _application_date(
    application: Dict[str, Any],
) -> Optional[date]:
    try:
        return date.fromisoformat(
            application["applied_at"]
        )

    except (
        TypeError,
        ValueError,
    ):
        return None


def _application_age_days(
    application: Dict[str, Any],
) -> Optional[int]:
    applied_date = _application_date(
        application
    )

    if applied_date is None:
        return None

    return (
        date.today()
        - applied_date
    ).days


def _activity_date(application: Dict[str, Any]) -> Optional[date]:
    """Latest recorded activity, not necessarily actual recruiter contact."""
    applied = _application_date(application)
    if _normalize_status(application["status"]) == "applied":
        return applied
    try:
        updated = datetime.fromisoformat(application["updated_at"])
        if updated.tzinfo is None:
            updated = updated.replace(tzinfo=timezone.utc)
        updated_date = updated.astimezone().date()
    except (TypeError, ValueError, KeyError):
        return applied
    return max(applied, updated_date) if applied else updated_date


def _review_candidates(applications, days):
    candidates = []
    for application in applications:
        if _normalize_status(application["status"]) in CLOSED_STATUSES:
            continue
        activity = _activity_date(application)
        if activity is None:
            continue
        inactive_days = (date.today() - activity).days
        if inactive_days >= days:
            candidates.append({
                **application,
                "age_days": _application_age_days(application),
                "last_recorded_activity": activity.isoformat(),
                "inactive_days": inactive_days,
            })
    return sorted(candidates, key=lambda item: item["inactive_days"], reverse=True)


def track_application(
    company: str,
    role: str,
    *,
    status: str = "applied",
    applied_at: Optional[str] = None,
    location: Optional[str] = None,
    salary: Optional[str] = None,
    source: Optional[str] = None,
    job_url: Optional[str] = None,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Store a new job application.
    """

    initialize_job_applications()

    company = company.strip()
    role = role.strip()

    if not company:
        raise ValueError(
            "Company is required."
        )

    if not role:
        raise ValueError(
            "Role is required."
        )

    if not applied_at or applied_at.strip().lower() == "today":
        applied_at = date.today().isoformat()
    elif applied_at.strip().lower() == "yesterday":
        applied_at = (date.today() - timedelta(days=1)).isoformat()
    else:
        applied_at = date.fromisoformat(applied_at.strip()).isoformat()

    normalized_status = _normalize_status(
        status
    )

    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO job_applications (
            company,
            role,
            status,
            location,
            salary,
            source,
            job_url,
            notes,
            applied_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            company,
            role,
            normalized_status,
            location,
            salary,
            source,
            job_url,
            notes,
            applied_at,
        ),
    )

    application_id = cursor.lastrowid

    connection.commit()

    row = connection.execute(
        """
        SELECT *
        FROM job_applications
        WHERE id = ?
        """,
        (
            application_id,
        ),
    ).fetchone()

    connection.close()

    return _row_to_application(
        row
    )


def update_application_status(
    company: str,
    role: str,
    status: str,
) -> Dict[str, Any]:
    """
    Update the most recent matching application.
    """

    initialize_job_applications()

    normalized_status = _normalize_status(
        status
    )

    connection = get_connection()

    row = connection.execute(
        """
        SELECT *
        FROM job_applications

        WHERE lower(company) = lower(?)
          AND lower(role) = lower(?)

        ORDER BY id DESC

        LIMIT 1
        """,
        (
            company.strip(),
            role.strip(),
        ),
    ).fetchone()

    if row is None:
        connection.close()

        raise ValueError(
            "No matching job application "
            f"was found for {company} — {role}."
        )

    application_id = row["id"]

    connection.execute(
        """
        UPDATE job_applications

        SET
            status = ?,
            updated_at = CURRENT_TIMESTAMP

        WHERE id = ?
        """,
        (
            normalized_status,
            application_id,
        ),
    )

    connection.commit()

    updated_row = connection.execute(
        """
        SELECT *
        FROM job_applications
        WHERE id = ?
        """,
        (
            application_id,
        ),
    ).fetchone()

    connection.close()

    return _row_to_application(
        updated_row
    )


def list_applications() -> List[
    Dict[str, Any]
]:
    """
    Return all applications newest first.
    """

    initialize_job_applications()

    connection = get_connection()

    rows = connection.execute(
        """
        SELECT *
        FROM job_applications

        ORDER BY
            applied_at DESC,
            id DESC
        """
    ).fetchall()

    connection.close()

    return [
        _row_to_application(
            row
        )
        for row in rows
    ]


def find_stale_applications(
    days: int = 14,
) -> List[Dict[str, Any]]:
    """
    Find open applications without recent recorded activity.
    """

    return _review_candidates(list_applications(), days)


def analyze_applications() -> Dict[
    str,
    Any,
]:
    """
    Analyze the user's job application history.

    Produces deterministic metrics that GHOST can
    use to answer higher-level questions about the
    user's job search.
    """

    applications = list_applications()

    total = len(
        applications
    )

    status_counts: Dict[
        str,
        int,
    ] = {}

    source_stats: Dict[
        str,
        Dict[str, Any],
    ] = {}

    open_count = 0
    closed_count = 0
    response_count = 0
    interview_count = 0
    offer_count = 0

    for application in applications:
        status = _normalize_status(
            application["status"]
        )

        status_counts[
            status
        ] = (
            status_counts.get(
                status,
                0,
            )
            + 1
        )

        if status in CLOSED_STATUSES:
            closed_count += 1
        else:
            open_count += 1

        if status not in {
            "applied",
            "withdrawn",
        }:
            response_count += 1

        if (
            "interview" in status
            or "onsite" in status
        ):
            interview_count += 1

        if status in {
            "offer",
            "accepted",
        }:
            offer_count += 1

        source = application.get(
            "source"
        )

        if source:
            if source not in source_stats:
                source_stats[
                    source
                ] = {
                    "applications": 0,
                    "responses": 0,
                }

            source_stats[
                source
            ][
                "applications"
            ] += 1

            if status not in {
                "applied",
                "withdrawn",
            }:
                source_stats[
                    source
                ][
                    "responses"
                ] += 1

    for source_data in (
        source_stats.values()
    ):
        application_count = (
            source_data[
                "applications"
            ]
        )

        response_total = (
            source_data[
                "responses"
            ]
        )

        source_data[
            "response_rate"
        ] = round(
            (
                response_total
                / application_count
                * 100
            ),
            1,
        )

    response_rate = 0.0
    interview_rate = 0.0
    offer_rate = 0.0

    if total:
        response_rate = round(
            (
                response_count
                / total
                * 100
            ),
            1,
        )

        interview_rate = round(
            (
                interview_count
                / total
                * 100
            ),
            1,
        )

        offer_rate = round(
            (
                offer_count
                / total
                * 100
            ),
            1,
        )

    stale_applications = _review_candidates(applications, 14)
    follow_up_candidates = _review_candidates(applications, 7)

    return {
        "total_applications": total,
        "open_applications": (
            open_count
        ),
        "closed_applications": (
            closed_count
        ),
        "response_count": (
            response_count
        ),
        "response_rate": (
            response_rate
        ),
        "interview_count": (
            interview_count
        ),
        "interview_rate": (
            interview_rate
        ),
        "offer_count": (
            offer_count
        ),
        "offer_rate": (
            offer_rate
        ),
        "status_counts": (
            status_counts
        ),
        "source_stats": (
            source_stats
        ),
        "stale_applications": (
            stale_applications
        ),
        "follow_up_candidates": (
            follow_up_candidates
        ),
    }


def run_job_skill(
    skill_name: str,
    variables: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Execute a job-application-oriented GHOST skill.
    """

    if (
        skill_name
        == "track_job_application"
    ):
        result = track_application(
            company=variables[
                "company"
            ],
            role=variables[
                "role"
            ],
            status=variables.get(
                "status",
                "applied",
            ),
            applied_at=variables.get(
                "applied_at"
            ),
            location=variables.get(
                "location"
            ),
            salary=variables.get(
                "salary"
            ),
            source=variables.get(
                "source"
            ),
            job_url=variables.get(
                "job_url"
            ),
            notes=variables.get(
                "notes"
            ),
        )

    elif (
        skill_name
        == "update_job_application_status"
    ):
        result = update_application_status(
            company=variables[
                "company"
            ],
            role=variables[
                "role"
            ],
            status=variables[
                "status"
            ],
        )

    elif (
        skill_name
        == "list_job_applications"
    ):
        result = {
            "applications":
                list_applications()
        }

    elif (
        skill_name
        == "find_stale_job_applications"
    ):
        result = {
            "days": 14,
            "applications":
                find_stale_applications(
                    days=14
                ),
        }

    elif (
        skill_name
        == "analyze_job_applications"
    ):
        result = (
            analyze_applications()
        )

    else:
        raise ValueError(
            "Unsupported job application "
            f"skill: {skill_name}"
        )

    return {
        "success": True,
        "verified": True,
        "skill": skill_name,
        "provider": None,
        "variables": variables,
        "result": result,
    }