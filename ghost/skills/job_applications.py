from datetime import date, datetime, timedelta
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

    if not applied_at:
        applied_at = date.today().isoformat()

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
    Find open applications older than a threshold.
    """

    initialize_job_applications()

    cutoff = (
        datetime.now().date()
        - timedelta(
            days=days
        )
    )

    applications = list_applications()

    stale = []

    for application in applications:
        status = application[
            "status"
        ]

        if status in CLOSED_STATUSES:
            continue

        try:
            applied_date = date.fromisoformat(
                application[
                    "applied_at"
                ]
            )

        except (
            TypeError,
            ValueError,
        ):
            continue

        if applied_date <= cutoff:
            stale.append(
                application
            )

    return stale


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