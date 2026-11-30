"""pytest plugin: write one compact result per test to $GNCLAB_RESULTS."""

from __future__ import annotations

import json
import os

import pytest

_results: list[dict] = []


def _title(item) -> str:
    doc = getattr(getattr(item, "function", None), "__doc__", None) or item.name
    title = doc.strip().splitlines()[0]
    callspec = getattr(item, "callspec", None)
    return f"{title} [{callspec.id}]" if callspec else title


def _message(report) -> str:
    longrepr = report.longrepr
    if longrepr is None:
        return ""
    crash = getattr(getattr(longrepr, "reprcrash", None), "message", None)
    text = crash if crash else str(longrepr)
    for prefix in ("AssertionError: ", "Failed: "):
        if text.startswith(prefix):
            text = text[len(prefix):]
    # Drop pytest's echo of the failing expression; keep our own message.
    keep = []
    for line in text.splitlines():
        if line.lstrip().startswith(("assert ", "+  where", "where ")):
            break
        keep.append(line)
    return "\n".join(keep).strip()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" or (report.when == "setup" and report.failed):
        _results.append({"id": report.nodeid, "title": _title(item),
                         "ok": report.passed,
                         "message": "" if report.passed else _message(report)})


def pytest_sessionfinish(session, exitstatus):  # noqa: ARG001
    path = os.environ.get("GNCLAB_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(_results, fh, indent=1)
