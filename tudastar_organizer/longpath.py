import os
import time

_EXTENDED = "\\\\?\\"
_EXTENDED_UNC = "\\\\?\\UNC\\"


def extended(path):
    text = str(path)
    if text.startswith(_EXTENDED):
        return text
    absolute = os.path.abspath(text)
    if absolute.startswith("\\\\"):
        return _EXTENDED_UNC + absolute[2:]
    return _EXTENDED + absolute


def atomic_replace(source, target, attempts=20, delay=0.5):
    for attempt in range(1, attempts + 1):
        try:
            os.replace(extended(source), extended(target))
            return
        except PermissionError:
            if attempt >= attempts:
                raise
            time.sleep(delay)


def native(path):
    text = str(path)
    if text.startswith(_EXTENDED_UNC):
        return "\\\\" + text[len(_EXTENDED_UNC):]
    if text.startswith(_EXTENDED):
        return text[len(_EXTENDED):]
    return text
