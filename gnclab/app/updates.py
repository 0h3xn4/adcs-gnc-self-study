"""Does a newer gnclab desktop app exist? (Only in the desktop app.)

The desktop app sets ``GNCLAB_DESKTOP=1``. Then the home screen asks GitHub
once a day for the latest release of the course repository and shows a
download link if it is newer. The request sends no personal data (GitHub
sees the computer's IP address, as for any web page). Set
``GNCLAB_NO_UPDATE_CHECK=1`` to turn it off. A pip/git install never checks:
it updates with ``git pull``.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from pathlib import Path

from gnclab import __version__

REPO = "0h3xn4/adcs-gnc-self-study"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
CACHE_SECONDS = 24 * 3600
TIMEOUT = 5.0


def _version(text: str) -> tuple[int, ...] | None:
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (text or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def is_newer(latest: str, current: str = __version__) -> bool:
    a, b = _version(latest), _version(current)
    return a is not None and b is not None and a > b


def enabled() -> bool:
    return os.environ.get("GNCLAB_DESKTOP") == "1" and os.environ.get("GNCLAB_NO_UPDATE_CHECK") != "1"


def _fetch() -> dict:
    req = urllib.request.Request(LATEST_URL, headers={
        "Accept": "application/vnd.github+json", "User-Agent": f"gnclab-desktop/{__version__}"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        data = json.load(r)
    return {"tag": data.get("tag_name", ""), "url": data.get("html_url") or RELEASES_PAGE}


def check(cache: Path, now: float | None = None, fetch=_fetch) -> dict:
    """``{"enabled", "current", "latest", "newer", "url"}``; never raises."""
    out = {"enabled": enabled(), "current": __version__, "latest": None, "newer": False,
           "url": RELEASES_PAGE}
    if not out["enabled"]:
        return out
    now = time.time() if now is None else now
    info = None
    try:
        cached = json.loads(cache.read_text(encoding="utf-8"))
        if now - float(cached["time"]) < CACHE_SECONDS:
            info = cached
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if info is None:
        try:
            info = {**fetch(), "time": now}
        except Exception:  # offline, rate limit, GitHub down: no banner, try again later
            return out
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(info), encoding="utf-8")
        except OSError:
            pass
    url = str(info.get("url", ""))
    out["latest"] = str(info.get("tag", "")).lstrip("v") or None
    out["newer"] = bool(out["latest"]) and is_newer(out["latest"])
    out["url"] = url if url.startswith(f"https://github.com/{REPO}/") else RELEASES_PAGE
    return out
