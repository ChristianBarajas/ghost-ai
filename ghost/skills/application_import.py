from datetime import date

from ghost.memory.database import get_connection
from ghost.skills.job_applications import (
    initialize_job_applications,
    _row_to_application,
)


def identity(value):
    return " ".join(value.split()).casefold()


def validate_application(item):
    company = " ".join(item["company"].split())
    role = " ".join(item["role"].split())

    if not company or not role:
        raise ValueError("Company and role are required.")

    if len(company) > 200 or len(role) > 250:
        raise ValueError("Company or role is too long.")

    try:
        applied = date.fromisoformat(item["applied_at"])
    except (TypeError, ValueError):
        raise ValueError("Enter a valid application date.") from None

    if applied > date.today():
        raise ValueError("Application date cannot be in the future.")

    return company, role, applied.isoformat()


def import_applications(applications):
    if not 1 <= len(applications) <= 100:
        raise ValueError("Select between 1 and 100 applications.")

    prepared = [validate_application(item) for item in applications]

    initialize_job_applications()
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")
        existing = {}

        for row in connection.execute(
            "SELECT * FROM job_applications ORDER BY id DESC"
        ):
            key = (identity(row["company"]), identity(row["role"]))
            existing.setdefault(key, row)

        results = []

        for company, role, applied_at in prepared:
            key = (identity(company), identity(role))
            created = key not in existing

            if created:
                cursor = connection.execute(
                    """
                    INSERT INTO job_applications
                      (company, role, status, applied_at, notes)
                    VALUES (?, ?, 'applied', ?, ?)
                    """,
                    (company, role, applied_at,
                     "User-approved import from Gmail discovery."),
                )

                existing[key] = connection.execute(
                    "SELECT * FROM job_applications WHERE id = ?",
                    (cursor.lastrowid,),
                ).fetchone()

            results.append({
                "created": created,
                "application": _row_to_application(existing[key]),
            })

        connection.commit()
        return results

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def import_application(company, role, applied_at):
    return import_applications([{
        "company": company,
        "role": role,
        "applied_at": applied_at,
    }])[0]
