import argparse
import json
import os
import sqlite3
from pathlib import Path

from turing_notifier.alerts import render_alert_html, write_alert_file
from turing_notifier.api import fetch_jobs_from_api
from turing_notifier.constants import DEFAULT_PAYLOAD, PUSHOVER_TITLE_MAX_CHARS
from turing_notifier.db import ensure_schema, fetch_jobs_for_alerts, upsert_jobs
from turing_notifier.dotenv_loader import load_dotenv
from turing_notifier.pushover import send_pushover_message


def load_json_file(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch Turing jobs and store them into SQLite.")
    parser.add_argument(
        "--db",
        default=os.environ.get("TURING_DB_PATH", "./jobs.sqlite3"),
        help="SQLite DB path (default: TURING_DB_PATH env var or ./jobs.sqlite3).",
    )
    parser.add_argument(
        "--input",
        default="",
        help="Read response JSON from a file instead of calling the API (e.g. response.json).",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=1000,
        help="API pageSize when fetching from the API (default: 1000).",
    )
    parser.add_argument(
        "--notify",
        action="store_true",
        help="Send a Pushover notification when new jobs are inserted into the DB.",
    )
    parser.add_argument(
        "--alerts-dir",
        default="",
        help="If set, write one HTML file per new job to this directory (e.g. site/alerts).",
    )
    parser.add_argument(
        "--alerts-base-url",
        default="",
        help="If set, Pushover notifications will include a link to {alerts_base_url}/{job_id}.html.",
    )
    # Note: Pushover credentials are loaded from .env only (see below).
    parser.add_argument(
        "--env-file",
        default=str(Path(__file__).resolve().parent / ".env"),
        help="Path to .env file to load (default: .env next to main.py).",
    )
    args = parser.parse_args()

    # Load .env early so PUSHOVER_* / TURING_COOKIE can be read from it.
    dotenv_keys = load_dotenv(args.env_file, override=True) if args.env_file else set()

    if args.input:
        data = load_json_file(args.input)
    else:
        cookie = os.environ.get("TURING_COOKIE", "").strip()
        payload = dict(DEFAULT_PAYLOAD)
        payload["pageSize"] = args.page_size
        data = fetch_jobs_from_api(cookie=cookie, payload=payload)

    jobs = data.get("jobs") or []
    total = data.get("totalCount")

    conn = sqlite3.connect(args.db)
    try:
        ensure_schema(conn)
        inserted, updated, notify_jobs = upsert_jobs(conn, jobs)
        jobs_for_alerts = fetch_jobs_for_alerts(conn) if args.alerts_dir else []
    finally:
        conn.close()

    print(f"jobs_in_payload={len(jobs)} totalCount={total} inserted={inserted} updated={updated} notify={len(notify_jobs)} db={args.db}")

    # Rebuild alert pages for ALL jobs in DB each run so old links never disappear from Pages.
    if args.alerts_dir:
        for j in jobs_for_alerts:
            job_id = int(j.get("id"))
            job_title = (j.get("title") or "New job").strip()[:PUSHOVER_TITLE_MAX_CHARS]
            desc_html = j.get("description_html") or ""
            alert_html = render_alert_html(job_title=job_title, description_html=desc_html)
            write_alert_file(args.alerts_dir, job_id, alert_html)

    if args.notify and notify_jobs:
        # Only source-of-truth is .env (loaded into os.environ above).
        token = (os.environ.get("PUSHOVER_TOKEN", "") or "").strip()
        user = (os.environ.get("PUSHOVER_USER", "") or "").strip()
        if token and user:
            # Send one notification per new job or featuredJob change.
            for j in notify_jobs:
                job_title = (j.get("title") or "New job").strip()
                job_title = job_title[:PUSHOVER_TITLE_MAX_CHARS]
                job_id = int(j.get("id"))

                # Build enriched message body.
                lines = []
                if j.get("_featuredChanged"):
                    lines.append("👀 Hiring Status Changed")
                lines.append(job_title)
                if j.get("featuredJob"):
                    lines.append("🔥 Actively Hiring")
                referral = j.get("referralReward")
                if referral:
                    lines.append(f"💰 Referral: ${referral}")
                skills = j.get("skills")
                if skills:
                    names = ", ".join(s.get("skillName", "") for s in skills if s.get("skillName"))
                    if names:
                        lines.append(f"Skills: {names}")
                message = "\n".join(lines)

                # Include a predictable Pages URL (if configured).
                alert_url = ""
                if args.alerts_base_url:
                    alert_url = args.alerts_base_url.rstrip("/") + f"/{job_id}.html"

                send_pushover_message(
                    token=token,
                    user=user,
                    title="",
                    device="Galaxy_S25_Ultra",
                    message=message,
                    html=False,
                    url=alert_url or None,
                    url_title="Open Job description" if alert_url else None,
                )
        else:
            print(
                "notify_enabled=true but missing PUSHOVER_TOKEN/PUSHOVER_USER in .env; skipping notification. "
                f"env_file={args.env_file} keys_loaded={sorted(dotenv_keys)}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
