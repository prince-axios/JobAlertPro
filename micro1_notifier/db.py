import sqlite3
from typing import Any

from turing_notifier.utils import json_dumps, utc_now_iso


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            title TEXT,
            date_posted TEXT,
            apply_url TEXT,
            job_json TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def count_jobs(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]


def upsert_jobs(
    conn: sqlite3.Connection, jobs: list[dict[str, Any]]
) -> tuple[int, int, list[dict[str, Any]]]:
    """Returns (inserted, updated, new_jobs). Only brand new jobs are returned for notification."""
    inserted = 0
    updated = 0
    new_jobs: list[dict[str, Any]] = []

    for job in jobs:
        job_id = job.get("job_id")
        if not job_id:
            continue

        job_json = json_dumps(job)
        existing = conn.execute("SELECT job_json FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
        if existing and existing[0] == job_json:
            continue  # unchanged: skip the write so the DB file only changes when jobs do

        conn.execute(
            """
            INSERT INTO jobs (job_id, title, date_posted, apply_url, job_json, updated_at)
            VALUES (:job_id, :title, :date_posted, :apply_url, :job_json, :updated_at)
            ON CONFLICT(job_id) DO UPDATE SET
                title=excluded.title,
                date_posted=excluded.date_posted,
                apply_url=excluded.apply_url,
                job_json=excluded.job_json,
                updated_at=excluded.updated_at
            """,
            {
                "job_id": job_id,
                "title": job.get("job_name"),
                "date_posted": job.get("date_posted"),
                "apply_url": job.get("apply_url"),
                "job_json": job_json,
                "updated_at": utc_now_iso(),
            },
        )
        if existing:
            updated += 1
        else:
            inserted += 1
            new_jobs.append(job)

    conn.commit()
    return inserted, updated, new_jobs
