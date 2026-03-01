import os
from pathlib import Path


def load_dotenv(path: str, *, override: bool = False) -> set[str]:
    """
    Minimal .env loader (KEY=VALUE, supports quotes). Populates os.environ.
    - Lines starting with # are ignored
    - Does not override existing env vars unless override=True
    """
    p = Path(path)
    if not p.exists():
        return set()
    try:
        contents = p.read_text(encoding="utf-8")
    except OSError:
        return set()

    loaded: set[str] = set()
    for raw_line in contents.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            continue
        if not override and key in os.environ:
            continue
        if len(val) >= 2 and ((val[0] == val[-1]) and val[0] in ("'", '"')):
            val = val[1:-1]
        os.environ[key] = val
        loaded.add(key)

    return loaded

