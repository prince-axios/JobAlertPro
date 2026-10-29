import os
import re
from html.parser import HTMLParser
from typing import Any

from .constants import BASE_URL, DEFAULT_HEADERS, URL


class _CardParser(HTMLParser):
    """Collects <a class="... jb-item ..." href="/job-board/<slug>"> role cards."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.jobs: list[dict[str, Any]] = []
        self._card: dict[str, Any] | None = None
        self._field: str | None = None
        self._depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if self._card is None:
            if tag == "a" and "jb-item" in classes:
                href = a.get("href") or ""
                self._card = {
                    "slug": href.rstrip("/").rsplit("/", 1)[-1],
                    "url": BASE_URL + href if href.startswith("/") else href,
                    "domain": a.get("data-domain") or "",
                    "title": "",
                    "rate": "",
                    "hired": "",
                }
                self._depth = 1
            return
        self._depth += 1
        if tag == "h2":
            self._field = "title"
        elif tag == "span" and "rate" in classes:
            self._field = "rate"
        elif tag == "span" and "hired" in classes:
            self._field = "hired"

    def handle_endtag(self, tag: str) -> None:
        if self._card is None:
            return
        if tag == "h2":
            self._field = None  # stops the pill text ("Coding") leaking into the title
        self._depth -= 1
        if self._depth == 0:
            self.jobs.append(self._card)
            self._card = None
            self._field = None

    def handle_data(self, data: str) -> None:
        if self._card is not None and self._field:
            self._card[self._field] += data


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def parse_jobs(page_html: str) -> list[dict[str, Any]]:
    p = _CardParser()
    p.feed(page_html)
    jobs = []
    for c in p.jobs:
        hired = re.search(r"\d+", c["hired"])
        jobs.append(
            {
                "slug": c["slug"],
                "title": _clean(c["title"]),
                "domain": _clean(c["domain"]),
                "rate": _clean(c["rate"]).replace(" / hr", "/hr"),
                "url": c["url"],
                # Changes constantly: used in the notification but never stored (see db.py).
                "hired_recently": int(hired.group()) if hired else None,
            }
        )
    return jobs


def fetch_all_jobs() -> dict[str, Any]:
    """Fetch the home page and parse every role card. Returns {"total": int, "data": [...]}."""
    import requests

    with requests.Session() as s:
        s.headers.update(DEFAULT_HEADERS)
        # Optional proxy (http://user:pass@host:port), in case the site blocks datacenter IPs.
        # Never print this value: it contains credentials.
        proxy = (os.environ.get("DATAANNOTATION_PROXY_URL", "") or "").strip()
        if proxy:
            s.proxies = {"http": proxy, "https": proxy}

        r = s.get(URL, timeout=30)
        if not r.ok:
            print(f"dataannotation error {r.status_code}: {r.text[:500]!r} headers={dict(r.headers)}")
        r.raise_for_status()

    jobs = [j for j in parse_jobs(r.text) if j["slug"] and j["title"]]
    if not jobs:
        # Fail loudly rather than reporting "0 jobs": the page markup has probably changed.
        raise RuntimeError("dataannotation: no role cards found on the home page (markup changed?)")

    seen: set[str] = set()
    unique = []
    for j in jobs:
        if j["slug"] not in seen:
            seen.add(j["slug"])
            unique.append(j)
    return {"total": len(unique), "data": unique}
