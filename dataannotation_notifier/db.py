import sqlite3
from typing import Any

from turing_notifier.utils import json_dumps, utc_now_iso

# Volatile fields: kept in the notification but not stored, or the DB would change every run.
_VOLATILE_KEYS = ("hired_recently",)


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            slug TEXT PRIMARY KEY,
            title TEXT,
            url TEXT,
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
        slug = job.get("slug")
        if not slug:
            continue

        job_json = json_dumps({k: v for k, v in job.items() if k not in _VOLATILE_KEYS})
        existing = conn.execute("SELECT job_json FROM jobs WHERE slug = ?", (slug,)).fetchone()
        if existing and existing[0] == job_json:
            continue  # unchanged: skip the write so the DB file only changes when jobs do

        conn.execute(
            """
            INSERT INTO jobs (slug, title, url, job_json, updated_at)
            VALUES (:slug, :title, :url, :job_json, :updated_at)
            ON CONFLICT(slug) DO UPDATE SET
                title=excluded.title,
                url=excluded.url,
                job_json=excluded.job_json,
                updated_at=excluded.updated_at
            """,
            {
                "slug": slug,
                "title": job.get("title"),
                "url": job.get("url"),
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
