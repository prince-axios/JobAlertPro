import os
import time
from typing import Any

from .constants import DEFAULT_HEADERS, DEFAULT_PAYLOAD, MAX_PAGE_LIMIT, URL


def fetch_all_jobs(*, delay_seconds: float = 1.0) -> dict[str, Any]:
    """Fetch every job by paging through the API. Returns {"total": int, "data": [...]}."""
    import requests

    jobs: list[dict[str, Any]] = []
    seen: set[str] = set()
    total = None

    with requests.Session() as s:
        s.headers.update(DEFAULT_HEADERS)
        # micro1's load balancer 403s GitHub's datacenter IPs, so optionally go through a proxy
        # (e.g. http://user:pass@host:port). Never print this value: it contains credentials.
        proxy = (os.environ.get("MICRO1_PROXY_URL", "") or "").strip()
        if proxy:
            s.proxies = {"http": proxy, "https": proxy}
        page = 1
        while True:
            r = s.post(
                URL,
                params={"page": page, "limit": MAX_PAGE_LIMIT, "keyword": ""},
                json=DEFAULT_PAYLOAD,
                timeout=30,
            )
            if not r.ok:
                # Surface why we were rejected (rate limit vs. WAF/bot block) in the Actions log.
                print(f"micro1 API error {r.status_code}: {r.text[:500]!r} headers={dict(r.headers)}")
            r.raise_for_status()
            body = r.json()
            batch = body.get("data") or []
            total = body.get("total", total)

            for job in batch:
                job_id = job.get("job_id")
                if job_id and job_id not in seen:
                    seen.add(job_id)
                    jobs.append(job)

            if len(batch) < MAX_PAGE_LIMIT or (total is not None and len(jobs) >= total):
                break
            page += 1
            time.sleep(delay_seconds)  # the API is rate limited (~15 req window)

    return {"total": total, "data": jobs}
