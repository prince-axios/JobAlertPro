from typing import Any

from turing_notifier.constants import PUSHOVER_MESSAGE_MAX_CHARS, PUSHOVER_TITLE_MAX_CHARS

from .constants import APPLY_URL


def apply_url(job: dict[str, Any]) -> str:
    return APPLY_URL.format(job_id=job["jobPostingId"])


def _format_rate(job: dict[str, Any]) -> str:
    lo, hi = job.get("hourlyRateMin"), job.get("hourlyRateMax")
    cur = job.get("currencyCode") or "USD"
    sym = "$" if cur == "USD" else f"{cur} "
    if lo and hi and lo != hi:
        return f"{sym}{lo}-{sym}{hi}/hr"
    if hi and not lo:
        return f"up to {sym}{hi}/hr"
    if lo and not hi:
        return f"from {sym}{lo}/hr"
    if lo or hi:
        return f"{sym}{lo or hi}/hr"
    return ""


def build_message(job: dict[str, Any]) -> tuple[str, str]:
    """Returns (title, message) for a Pushover notification."""
    title = (job.get("title") or "New job").strip()[:PUSHOVER_TITLE_MAX_CHARS]

    lines = []
    rate = _format_rate(job)
    if rate:
        lines.append(f"💰 {rate}")
    details = [
        (job.get("workLocation") or "").replace("_", " ").title(),
        (job.get("employmentType") or "").replace("_", " ").title(),
    ]
    details = [d for d in details if d]
    if details:
        lines.append(" · ".join(details))
    skills = ", ".join(s.get("name", "") for s in (job.get("skills") or []) if s.get("name"))
    if skills:
        lines.append(f"Skills: {skills}")

    message = "\n".join(lines) or title
    return title, message[:PUSHOVER_MESSAGE_MAX_CHARS]
