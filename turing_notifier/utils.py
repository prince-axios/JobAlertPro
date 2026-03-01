import json
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def json_dumps(val: Any) -> str:
    # Compact + stable storage; keep unicode readable.
    return json.dumps(val, ensure_ascii=False, separators=(",", ":"), sort_keys=True)

