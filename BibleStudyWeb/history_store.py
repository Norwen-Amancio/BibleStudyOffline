# =====================================================================
# HISTORY STORE
# Saves searched verses to history.json so they survive restarts.
# Each entry looks like {"ref": "John 3:16", "date": "2026-12-17"}.
# Newest entries come first.
# =====================================================================
import json
import os
import threading
from datetime import date

FOLDER = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(FOLDER, "history.json")
MAX_ENTRIES = 200            # keep the file from growing forever

# Flask can handle two requests at once; the lock prevents them from
# writing the file at the same moment.
_lock = threading.Lock()


def load():
    """Return the saved entries (an empty list if there are none yet)."""
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _save(entries):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)


def add(reference):
    """Record a search. A repeat on the same day moves to the top
    instead of being listed twice."""
    today = date.today().isoformat()
    with _lock:
        entries = [
            e for e in load()
            if not (e.get("ref") == reference and e.get("date") == today)
        ]
        entries.insert(0, {"ref": reference, "date": today})
        _save(entries[:MAX_ENTRIES])


def remove(reference, day):
    """Delete one entry."""
    with _lock:
        entries = [
            e for e in load()
            if not (e.get("ref") == reference and e.get("date") == day)
        ]
        _save(entries)


def clear():
    """Delete everything."""
    with _lock:
        _save([])