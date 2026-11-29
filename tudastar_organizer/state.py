import json
import os

from .longpath import atomic_replace, extended

STATE_NAME = "_ALLAPOT.json"
DONE_STATES = {"mozgatva", "masolva"}


def row_key(row):
    return row.get("forras_utvonal", "") + "|" + row.get("cel_utvonal", "")


def load_state(path):
    if not os.path.exists(extended(path)):
        return {}
    try:
        with open(extended(path), "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(path, state):
    parent = os.path.dirname(extended(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    temporary = path + ".tmp"
    with open(extended(temporary), "w", encoding="utf-8") as handle:
        json.dump(state, handle, ensure_ascii=False, indent=0)
    atomic_replace(temporary, path)
