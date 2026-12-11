"""Locations inside the repository."""

from __future__ import annotations

import os
from pathlib import Path

# Folders that only a full course checkout has. A wheel install
# (``pip install .``) copies the package into site-packages without them.
_COURSE_DIRS = ("graders", "lessons")


class CourseFilesNotFound(RuntimeError):
    """The course folders (graders/, lessons/) are not where gnclab looks."""


def _package_parent() -> Path:
    return Path(__file__).resolve().parents[1]


def _missing(root: Path) -> list[str]:
    return [d for d in _COURSE_DIRS if not (root / d).is_dir()]


def repo_root() -> Path:
    """Return the repository root.

    ``GNCLAB_ROOT`` overrides the default. The default is the folder that
    contains the ``gnclab`` package (the package is installed editable).
    Without ``GNCLAB_ROOT``, raises :class:`CourseFilesNotFound` if that
    folder has no ``graders/`` and ``lessons/``.
    """
    env = os.environ.get("GNCLAB_ROOT")
    if env:
        return Path(env).resolve()
    root = _package_parent()
    if _missing(root):
        raise CourseFilesNotFound(
            f"cannot find the course files (graders/, lessons/) next to "
            f"the package in {root}. This happens after `pip install .`, which "
            "copies only the package. Install the course in editable mode: in "
            "the repository folder, run `pip uninstall gnclab` and then "
            "`pip install -e .`.")
    return root


def progress_dir() -> Path:
    """Folder for the learner's progress files (committed to git)."""
    env = os.environ.get("GNCLAB_PROGRESS_DIR")
    path = Path(env) if env else repo_root() / "progress"
    path.mkdir(parents=True, exist_ok=True)
    return path
