"""Display preferences of the home screen, kept in ``<course folder>/.gnclab/ui.json``.

The desktop app starts its server on a new port each time, so the page's
origin changes and the browser's ``localStorage`` is empty at each start.
Preferences that must last (the zoom level, the last place for "Continue",
the lecture positions, the panel sizes) live in the course folder.

Only known keys with valid values are stored: the file never holds text
from a request. These are display settings only, not progress
(``progress/`` is ``gnclab.state``'s).
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from gnclab.paths import repo_root

ZOOM_MIN, ZOOM_MAX = 0.5, 3.0


def _zoom(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("zoom must be a number")
    if not ZOOM_MIN <= value <= ZOOM_MAX:
        raise ValueError(f"zoom must be between {ZOOM_MIN} and {ZOOM_MAX}")
    return round(float(value), 2)


_LESSON_ID = re.compile(r"^m\d\d\.L\d{1,2}$")
MAX_ITEMS = 100            # lectures and lessons: 42 now
MAX_POSITION = 24 * 3600   # s


def _lesson_id(value: Any) -> str:
    if not isinstance(value, str) or not _LESSON_ID.match(value):
        raise ValueError("not a lesson id")
    return value


def _last(value: Any) -> dict | None:
    """The last place for "Continue": a lesson (its notebook or its code) or a lecture."""
    if value is None:
        return None
    if not isinstance(value, dict) or value.get("kind") not in ("lesson", "lecture"):
        raise ValueError("kind must be lesson or lecture")
    out = {"kind": value["kind"], "id": _lesson_id(value.get("id"))}
    if out["kind"] == "lesson":
        if value.get("file", "notebook") not in ("notebook", "code"):
            raise ValueError("file must be notebook or code")
        out["file"] = value.get("file", "notebook")
    return out


def _positions(value: Any) -> dict[str, int]:
    """Where each lecture video was left, in whole seconds."""
    if not isinstance(value, dict) or len(value) > MAX_ITEMS:
        raise ValueError(f"an object with at most {MAX_ITEMS} lectures")
    out = {}
    for key, sec in value.items():
        if isinstance(sec, bool) or not isinstance(sec, (int, float)) or not 0 <= sec <= MAX_POSITION:
            raise ValueError("a position is a number of seconds")
        out[_lesson_id(key)] = int(sec)
    return out


def _watched(value: Any) -> list[str]:
    if not isinstance(value, list) or len(value) > MAX_ITEMS:
        raise ValueError(f"a list of at most {MAX_ITEMS} lecture ids")
    return sorted({_lesson_id(v) for v in value})


def _flag(value: Any) -> bool:
    if not isinstance(value, bool):
        raise ValueError("must be true or false")
    return value


# Panel sizes (UX-13): the output panel as a part of the window height, the course tree and
# the help panel in CSS pixels. None: the size of the style sheet.
PANEL_MIN, PANEL_MAX = 0.15, 0.85
WIDTH_MIN, WIDTH_MAX = 160, 800


def _size(lo: float, hi: float, digits: int) -> Callable[[Any], Any]:
    def check(value: Any) -> float | None:
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not lo <= value <= hi:
            raise ValueError(f"a number between {lo} and {hi}")
        return round(float(value), digits)
    return check


# key -> (validator, default)
KEYS: dict[str, tuple[Callable[[Any], Any], Any]] = {
    "zoom": (_zoom, 1.0),
    "last": (_last, None),
    "lecture_positions": (_positions, {}),
    "lectures_watched": (_watched, []),
    "help_open": (_flag, False),
    "panel_h": (_size(PANEL_MIN, PANEL_MAX, 3), None),
    "tree_w": (_size(WIDTH_MIN, WIDTH_MAX, 0), None),
    "help_w": (_size(WIDTH_MIN, WIDTH_MAX, 0), None),
    "subtitles": (_flag, False),   # lecture subtitles: off at first (UX-17)
}


class BadPref(ValueError):
    """The page sent an unknown key or a bad value."""


def path() -> Path:
    return repo_root() / ".gnclab" / "ui.json"


def load() -> dict[str, Any]:
    """Every known key, with the stored value or the default. A damaged file gives the defaults."""
    out = {k: json.loads(json.dumps(default)) for k, (_, default) in KEYS.items()}  # fresh copies
    try:
        stored = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out
    if isinstance(stored, dict):
        for key, (check, _) in KEYS.items():
            if key in stored:
                try:
                    out[key] = check(stored[key])
                except ValueError:
                    pass
    return out


def save(changes: Any) -> dict[str, Any]:
    """Check and store ``changes`` (a dict of known keys); return all preferences."""
    if not isinstance(changes, dict) or not changes:
        raise BadPref("send an object with at least one preference")
    prefs = load()
    for key, value in changes.items():
        if key not in KEYS:
            raise BadPref(f"unknown preference: {str(key)[:40]!r}")
        try:
            prefs[key] = KEYS[key][0](value)
        except ValueError as exc:
            raise BadPref(f"{key}: {exc}") from None
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(prefs, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, p)
    return prefs
