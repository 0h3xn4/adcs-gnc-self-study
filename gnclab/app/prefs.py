"""Display preferences of the home screen, kept in ``<course folder>/.gnclab/ui.json``.

The desktop app starts its server on a new port each time, so the page's
origin changes and the browser's ``localStorage`` is empty at each start.
Preferences that must last (the zoom level, ...) live in the course folder.

Only known keys with valid values are stored: the file never holds text
from a request. These are display settings only, not progress
(``progress/`` is ``gnclab.state``'s).
"""

from __future__ import annotations

import json
import os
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


# key -> (validator, default)
KEYS: dict[str, tuple[Callable[[Any], Any], Any]] = {
    "zoom": (_zoom, 1.0),
}


class BadPref(ValueError):
    """The page sent an unknown key or a bad value."""


def path() -> Path:
    return repo_root() / ".gnclab" / "ui.json"


def load() -> dict[str, Any]:
    """Every known key, with the stored value or the default. A damaged file gives the defaults."""
    out = {k: default for k, (_, default) in KEYS.items()}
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
