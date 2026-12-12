"""pytest plugin: write one compact result per test to $GNCLAB_RESULTS.

The plugin rewrites the results file after each test. It also keeps a small
state file next to it (``<results>.state``) that names the test that is
running and says whether the session finished. If the grader process is
killed (timeout) or crashes (for example a segfault in C code loaded with
``ctypes``), ``gnclab.grading`` can still read the results so far and name
the test that did not finish.
"""

from __future__ import annotations

import importlib
import json
import os
import traceback

import pytest

_results: list[dict] = []
_collected: list[str] = []
_titles: dict[str, str] = {}


def _write(path: str, data) -> None:
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, path)


def _save_results() -> None:
    path = os.environ.get("GNCLAB_RESULTS")
    if path:
        _write(path, _results)


def _save_state(running: dict | None, finished: bool) -> None:
    path = os.environ.get("GNCLAB_RESULTS")
    if path:
        _write(f"{path}.state", {"running": running, "finished": finished,
                                 "collected": _collected})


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


def _skip_reason(report) -> str:
    """The reason text of a skip, without pytest's (path, line, ...) tuple."""
    longrepr = report.longrepr
    text = longrepr[2] if isinstance(longrepr, tuple) and len(longrepr) == 3 else str(longrepr)
    return text.removeprefix("Skipped: ").strip()


def _collect_message(report) -> str:
    """The error lines of a collection failure ("E   ImportError: ...")."""
    text = str(report.longrepr or "")
    errors = [line[1:].strip() for line in text.splitlines() if line.startswith("E ")]
    lines = errors or [line for line in text.splitlines() if line.strip()][-6:]
    return "\n".join(lines).strip()


def pytest_collectreport(report):
    if report.failed:
        name = os.path.basename(report.nodeid.split("::")[0]) or report.nodeid
        _results.append({"id": report.nodeid,
                         "title": f"Grader file {name} could not be loaded",
                         "ok": False, "collect_error": True,
                         "message": _collect_message(report)})
        _save_results()


def _workspace_error(name: str, exc: BaseException) -> str:
    """One line that names the error and the line in the learner's file."""
    if isinstance(exc, SyntaxError):
        where = os.path.basename(exc.filename or name)
        return f"{type(exc).__name__}: {exc.msg} ({where}, line {exc.lineno})"
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if os.path.basename(f.filename) == name.rsplit(".", 1)[-1] + ".py"]
    where = (f" ({os.path.basename(frames[-1].filename)}, line {frames[-1].lineno})"
             if frames else "")
    text = str(exc).strip().splitlines()
    return f"{type(exc).__name__}{': ' + text[0] if text else ''}{where}"


def _import_workspace(items) -> bool:
    """Import the learner's module once, before any check (``$GNCLAB_WORKSPACE``).

    If it cannot be imported (syntax error, an exception or ``sys.exit`` at
    module level), record one result that says so and run no checks, instead
    of the same error once per check.
    """
    name = os.environ.get("GNCLAB_WORKSPACE")
    if not name:
        return True
    try:
        importlib.import_module(name)
    except (Exception, SystemExit) as exc:  # noqa: BLE001 - any failure of learner code
        _results.append({"id": name, "title": f"Your module {name} could not be loaded",
                         "ok": False, "collect_error": True, "workspace_error": True,
                         "message": _workspace_error(name, exc)})
        _save_results()
        items[:] = []
        return False
    return True


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(session, config, items):  # noqa: ARG001
    _import_workspace(items)
    for item in items:
        _titles[item.nodeid] = _title(item)
        _collected.append(item.nodeid)
    _save_state(None, False)


def pytest_runtest_logstart(nodeid, location):  # noqa: ARG001
    _save_state({"id": nodeid, "title": _titles.get(nodeid, nodeid)}, False)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.skipped and report.when in ("setup", "call"):
        _results.append({"id": report.nodeid, "title": _title(item), "ok": False,
                         "skipped": True, "message": _skip_reason(report)})
        _save_results()
    elif report.when == "call" or (report.when == "setup" and report.failed):
        _results.append({"id": report.nodeid, "title": _title(item),
                         "ok": report.passed,
                         "message": "" if report.passed else _message(report)})
        _save_results()


def pytest_sessionfinish(session, exitstatus):  # noqa: ARG001
    _save_results()
    _save_state(None, True)
