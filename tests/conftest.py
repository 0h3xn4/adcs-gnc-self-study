"""Shared test setup: tests never read or write the learner's progress/ (AUD-56).

Every test gets its own empty progress folder through GNCLAB_PROGRESS_DIR.
A test file may still set its own (the last setenv wins). At the end of the
session, a check fails if the real progress/ folder changed.
"""

from __future__ import annotations

from pathlib import Path

import pytest

pytest_plugins = ["pytester"]

_PROGRESS = Path(__file__).resolve().parents[1] / "progress"


def _snapshot() -> dict[str, tuple[int, int]]:
    if not _PROGRESS.is_dir():
        return {}
    return {str(p.relative_to(_PROGRESS)): (p.stat().st_size, p.stat().st_mtime_ns)
            for p in sorted(_PROGRESS.rglob("*")) if p.is_file()}


@pytest.fixture(autouse=True)
def _isolated_progress(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path_factory.mktemp("progress")))


@pytest.fixture(autouse=True, scope="session")
def _real_progress_unchanged():
    before = _snapshot()
    yield
    after = _snapshot()
    assert after == before, (
        f"the tests changed the real progress folder {_PROGRESS}: "
        f"before {sorted(before)}, after {sorted(after)}")
