"""Writes one JSON line per event. Splunk reads this file."""
import json
from datetime import datetime, timezone

from config import LOG_FILE


def log(event, ctx, **fields):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "event": event,
        "session_id": ctx["session_id"],
        "test_id": ctx["test_id"],
        "user": ctx["user"],
        "version": ctx["version"],
        "batch": ctx["batch"],
        **fields,
    }
    LOG_FILE.parent.mkdir(exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
