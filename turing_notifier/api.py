from typing import Any

from .constants import DEFAULT_HEADERS, URL


def fetch_jobs_from_api(cookie: str, payload: dict[str, Any]) -> dict[str, Any]:
    import requests

    with requests.Session() as s:
        s.headers.update(DEFAULT_HEADERS)
        s.headers["Cookie"] = cookie
        r = s.post(URL, json=payload, timeout=30)
        r.raise_for_status()
        return r.json()

