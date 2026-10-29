from typing import Any

from turing_notifier.constants import PUSHOVER_MESSAGE_MAX_CHARS, PUSHOVER_TITLE_MAX_CHARS


def build_message(job: dict[str, Any]) -> tuple[str, str]:
    """Returns (title, message) for a Pushover notification."""
    title = (job.get("title") or "New role").strip()[:PUSHOVER_TITLE_MAX_CHARS]

    lines = []
    if job.get("rate"):
        lines.append(f"💰 {job['rate']}")
    if job.get("domain"):
        lines.append(f"Domain: {job['domain']}")
    if job.get("hired_recently"):
        lines.append(f"👥 {job['hired_recently']} hired recently")

    message = "\n".join(lines) or title
    return title, message[:PUSHOVER_MESSAGE_MAX_CHARS]
