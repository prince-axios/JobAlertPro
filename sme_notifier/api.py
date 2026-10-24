import os
import time
from typing import Any

from .constants import COUNTRY_CODE, DEFAULT_HEADERS, MAX_PAGE_SIZE, URL


def fetch_all_jobs(*, delay_seconds: float = 1.0) -> dict[str, Any]:
    """Fetch every open job for COUNTRY_CODE. Returns {"total": int, "data": [...]}."""
    import requests

    jobs: list[dict[str, Any]] = []
    seen: set[str] = set()
    total = None

    with requests.Session() as s:
        s.headers.update(DEFAULT_HEADERS)
        # Optional proxy (http://user:pass@host:port), in case the API blocks datacenter IPs.
        # Never print this value: it contains credentials.
        proxy = (os.environ.get("SME_PROXY_URL", "") or "").strip()
        if proxy:
            s.proxies = {"http": proxy, "https": proxy}

        page = 1
        while True:
            r = s.get(
                URL,
                params={"page": page, "size": MAX_PAGE_SIZE, "countryCode": COUNTRY_CODE},
                timeout=30,
            )
            if not r.ok:
                print(f"sme API error {r.status_code}: {r.text[:500]!r} headers={dict(r.headers)}")
            r.raise_for_status()
            body = r.json()
            batch = body.get("data") or []
            meta = body.get("page") or {}
            total = meta.get("totalElements", total)

            for job in batch:
                job_id = job.get("jobPostingId")
                if job_id and job_id not in seen:
                    seen.add(job_id)
                    jobs.append(job)

            if not batch or page >= (meta.get("totalPages") or 1):
                break
            page += 1
            time.sleep(delay_seconds)

    return {"total": total, "data": jobs}
