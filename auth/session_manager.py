"""Remembers the signed-in user between app launches (~/.findit/session.json)."""
import json

from config.settings import APP_DATA_DIR

SESSION_FILE = APP_DATA_DIR / "session.json"


def save(uid, refresh_token="", dev=False):
    SESSION_FILE.write_text(
        json.dumps({"uid": uid, "refresh_token": refresh_token, "dev": dev}), encoding="utf-8"
    )


def load():
    if not SESSION_FILE.exists():
        return None
    try:
        return json.loads(SESSION_FILE.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None


def clear():
    SESSION_FILE.unlink(missing_ok=True)
