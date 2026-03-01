import urllib.parse
import urllib.request


def send_pushover_message(
    token: str,
    user: str,
    *,
    message: str,
    title: str | None = None,
    device: str | None = None,
    html: bool = False,
    url: str | None = None,
    url_title: str | None = None,
) -> None:
    data = urllib.parse.urlencode(
        {
            "token": token,
            "user": user,
            "message": message,
            **({"title": title} if title else {}),
            **({"device": device} if device else {}),
            **({"html": "1"} if html else {}),
            **({"url": url} if url else {}),
            **({"url_title": url_title} if url_title else {}),
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://api.pushover.net/1/messages.json",
        data=data,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        resp.read()

