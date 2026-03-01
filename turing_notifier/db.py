import json
import sqlite3
from typing import Any

from .utils import json_dumps, utc_now_iso


def ensure_schema(conn: sqlite3.Connection) -> None:
    # Keep the table minimal: everything else can be retrieved from job_json.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY,
            job_code TEXT,
            title TEXT,
            status TEXT,
            description_html TEXT,
            skills_json TEXT,
            job_json TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_title ON jobs(title)")
    conn.commit()


def _job_notify_dict(job: dict[str, Any], row: dict[str, Any]) -> dict[str, Any]:
    """Build the dict passed to the notification layer."""
    return {
        "id": row["id"],
        "title": row["title"],
        "description_html": row["description_html"],
        "featuredJob": job.get("featuredJob"),
        "referralReward": job.get("referralReward"),
        "skills": job.get("skills"),
    }


def upsert_jobs(
    conn: sqlite3.Connection, jobs: list[dict[str, Any]]
) -> tuple[int, int, list[dict[str, Any]]]:
    inserted = 0
    updated = 0
    notify_jobs: list[dict[str, Any]] = []

    for job in jobs:
        job_id = job.get("id")
        if job_id is None:
            continue

        row = {
            "id": int(job_id),
            "job_code": job.get("jobCode"),
            "title": job.get("title"),
            "status": job.get("status"),
            "description_html": job.get("description"),
            "skills_json": json_dumps(job.get("skills")) if job.get("skills") is not None else None,
            "job_json": json_dumps(job),
            "updated_at": utc_now_iso(),
        }

        cur = conn.execute("SELECT job_json FROM jobs WHERE id = ?", (row["id"],))
        existing = cur.fetchone()

        conn.execute(
            """
            INSERT INTO jobs (
                id, job_code, title, status, description_html, skills_json, job_json, updated_at
            ) VALUES (
                :id, :job_code, :title, :status, :description_html, :skills_json, :job_json, :updated_at
            )
            ON CONFLICT(id) DO UPDATE SET
                job_code=excluded.job_code,
                title=excluded.title,
                status=excluded.status,
                description_html=excluded.description_html,
                skills_json=excluded.skills_json,
                job_json=excluded.job_json,
                updated_at=excluded.updated_at
            """,
            row,
        )

        if existing:
            updated += 1
            # Re-notify if featuredJob changed (e.g. became Actively Hiring).
            old_featured = False
            try:
                old_job = json.loads(existing[0])
                old_featured = bool(old_job.get("featuredJob"))
            except (json.JSONDecodeError, TypeError):
                pass
            new_featured = bool(job.get("featuredJob"))
            if old_featured != new_featured:
                d = _job_notify_dict(job, row)
                d["_featuredChanged"] = True
                notify_jobs.append(d)
        else:
            inserted += 1
            notify_jobs.append(_job_notify_dict(job, row))

    conn.commit()
    return inserted, updated, notify_jobs


def fetch_jobs_for_alerts(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """
    Returns minimal fields needed to (re)build alert pages for all jobs in the DB.
    """
    cur = conn.execute("SELECT id, title, description_html FROM jobs ORDER BY id DESC")
    return [
        {"id": row[0], "title": row[1], "description_html": row[2]}
        for row in cur.fetchall()
    ]

