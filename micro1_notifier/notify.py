from typing import Any

from turing_notifier.constants import PUSHOVER_MESSAGE_MAX_CHARS, PUSHOVER_TITLE_MAX_CHARS


def _format_rate(job: dict[str, Any]) -> str:
    rate = job.get("ideal_hourly_rate") or {}
    lo, hi = rate.get("min"), rate.get("max")
    if lo and hi and lo != hi:
        return f"${lo}-${hi}/hr"
    if lo or hi:
        return f"${lo or hi}/hr"
    return ""


def build_message(job: dict[str, Any]) -> tuple[str, str]:
    """Returns (title, message) for a Pushover notification."""
    title = (job.get("job_name") or "New job").strip()[:PUSHOVER_TITLE_MAX_CHARS]

    lines = []
    rate = _format_rate(job)
    if rate:
        lines.append(f"💰 {rate}")
    if job.get("role_type"):
        lines.append(f"Role: {job['role_type'].title()}")
    skills = ", ".join(s for s in (job.get("skills") or []) if s)
    if skills:
        lines.append(f"Skills: {skills}")

    message = "\n".join(lines) or title
    return title, message[:PUSHOVER_MESSAGE_MAX_CHARS]
