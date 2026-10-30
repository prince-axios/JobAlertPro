import argparse
import os
import sqlite3
from pathlib import Path

from dataannotation_notifier.api import fetch_all_jobs
from dataannotation_notifier.db import count_jobs, ensure_schema, upsert_jobs
from dataannotation_notifier.notify import build_message
from turing_notifier.dotenv_loader import load_dotenv
from turing_notifier.pushover import send_pushover_message


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch DataAnnotation roles and store them into SQLite.")
    parser.add_argument(
        "--db",
        default=os.environ.get("DATAANNOTATION_DB_PATH", "./dataannotation_jobs.sqlite3"),
        help="SQLite DB path (default: DATAANNOTATION_DB_PATH env var or ./dataannotation_jobs.sqlite3).",
    )
    parser.add_argument(
        "--notify",
        action="store_true",
        help="Send a Pushover notification for each new job inserted into the DB.",
    )
    parser.add_argument(
        "--notify-on-seed",
        action="store_true",
        help="Also notify when the DB was empty (first run). Off by default so the initial "
        "import of every existing job doesn't spam the device.",
    )
    parser.add_argument(
        "--env-file",
        default=str(Path(__file__).resolve().parent / ".env"),
        help="Path to .env file to load (default: .env next to dataannotation_main.py).",
    )
    args = parser.parse_args()

    dotenv_keys = load_dotenv(args.env_file, override=True) if args.env_file else set()

    data = fetch_all_jobs()
    jobs = data["data"]

    conn = sqlite3.connect(args.db)
    try:
        ensure_schema(conn)
        is_seed = count_jobs(conn) == 0
        inserted, updated, new_jobs = upsert_jobs(conn, jobs)
    finally:
        conn.close()

    print(f"jobs_in_payload={len(jobs)} total={data['total']} inserted={inserted} updated={updated} db={args.db}")

    if not (args.notify and new_jobs):
        return 0
    if is_seed and not args.notify_on_seed:
        print(f"first run: seeded {inserted} jobs without notifying (use --notify-on-seed to override).")
        return 0

    token = (os.environ.get("PUSHOVER_TOKEN_DATAANNOTATION", "") or "").strip()
    user = (os.environ.get("PUSHOVER_USER", "") or "").strip()
    if not (token and user):
        print(
            "notify_enabled=true but missing PUSHOVER_TOKEN_DATAANNOTATION/PUSHOVER_USER in .env; skipping notification. "
            f"env_file={args.env_file} keys_loaded={sorted(dotenv_keys)}"
        )
        return 0

    # Unset = all active devices. Set PUSHOVER_DEVICE (comma-separated names) to target specific ones.
    device = (os.environ.get("PUSHOVER_DEVICE", "") or "").strip() or None
    for job in new_jobs:
        title, message = build_message(job)
        send_pushover_message(
            token=token,
            user=user,
            title=title,
            device=device,
            message=message,
            url=job["url"],
            url_title="Open on DataAnnotation",
        )
    print(f"notified={len(new_jobs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
