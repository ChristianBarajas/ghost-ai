from datetime import date

from ghost.memory.database import get_connection
from ghost.skills.job_applications import (
    initialize_job_applications,
    _row_to_application,
)


def identity(value):
    return " ".join(value.split()).casefold()


def import_application(company, role, applied_at):
    company = " ".join(company.split())
    role = " ".join(role.split())

    if not company or not role:
        raise ValueError("Company and role are required.")

    if len(company) > 200 or len(role) > 250:
        raise ValueError("Company or role is too long.")

    try:
        applied = date.fromisoformat(applied_at)
    except (TypeError, ValueError):
        raise ValueError("Enter a valid application date.") from None

    if applied > date.today():
        raise ValueError("Application date cannot be in the future.")

    initialize_job_applications()
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        rows = connection.execute(
            "SELECT * FROM job_applications ORDER BY id DESC"
        ).fetchall()

        for row in rows:
            if (
                identity(row["company"]) == identity(company)
                and identity(row["role"]) == identity(role)
            ):
                connection.commit()
                return {
                    "created": False,
                    "application": _row_to_application(row),
                }

        cursor = connection.execute(
            """
            INSERT INTO job_applications
              (company, role, status, applied_at, notes)
            VALUES (?, ?, 'applied', ?, ?)
            """,
            (
                company, role, applied.isoformat(),
                "User-approved import from Gmail discovery.",
            ),
        )

        row = connection.execute(
            "SELECT * FROM job_applications WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        connection.commit()

        return {
            "created": True,
            "application": _row_to_application(row),
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
