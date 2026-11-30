"""Locations inside the repository."""

from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    """Return the repository root.

    ``GNCLAB_ROOT`` overrides the default. The default is the folder that
    contains the ``gnclab`` package (the package is installed editable).
    """
    env = os.environ.get("GNCLAB_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parents[1]


def progress_dir() -> Path:
    """Folder for the learner's progress files (committed to git)."""
    env = os.environ.get("GNCLAB_PROGRESS_DIR")
    path = Path(env) if env else repo_root() / "progress"
    path.mkdir(parents=True, exist_ok=True)
    return path
