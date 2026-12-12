"""Run the auto-grader of a lesson and show a short pass/fail report.

The grader is a pytest file in ``graders/``. It tests your code in
``workspace/`` against properties and an independent reference
(``scipy.spatial.transform``). Messages say *what* is wrong, never *how* to
fix it.

The grader runs in a separate Python process with a time limit
(``GNCLAB_CHECK_TIMEOUT`` seconds, default 300, or ``check(..., timeout=)``).
A run that stops on the time limit, or a grader that cannot load, is not
recorded. If your code crashes the grader process (for example a bad pointer
in C), that check fails and the other checks run again in a new process.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from gnclab import content, state
from gnclab.paths import repo_root

DEFAULT_TIMEOUT = 300.0
TIMEOUT_ENV = "GNCLAB_CHECK_TIMEOUT"


@dataclass
class GraderRun:
    """What happened when a grader ran.

    ``status`` is one of:

    - ``"done"``: every collected check has a result;
    - ``"timeout"``: the time limit stopped the run; ``running`` names the
      check that did not finish;
    - ``"error"``: the grader did not run (or crashed outside a check).
    """

    status: str
    results: list[dict]
    timeout: float
    running: dict | None = None
    crashes: list[str] = field(default_factory=list)
    output: str = ""

    @property
    def load_error(self) -> bool:
        return any(r.get("collect_error") for r in self.results)


def _time_limit(timeout: float | None) -> float:
    if timeout is None:
        raw = os.environ.get(TIMEOUT_ENV, "").strip()
        try:
            timeout = float(raw) if raw else DEFAULT_TIMEOUT
        except ValueError:
            print(f"{TIMEOUT_ENV}={raw!r} is not a number; using {DEFAULT_TIMEOUT:g} s.")
            timeout = DEFAULT_TIMEOUT
    if not timeout > 0:
        raise ValueError(f"timeout must be a positive number of seconds, not {timeout!r}")
    return float(timeout)


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _text(data) -> str:
    if data is None:
        return ""
    if isinstance(data, bytes):
        return data.decode(errors="replace")
    return data


def _stop_reason(returncode: int) -> str:
    if returncode < 0:
        try:
            return f"signal {signal.Signals(-returncode).name}"
        except ValueError:
            return f"signal {-returncode}"
    return f"exit code {returncode}"


def _tail(text: str, n: int = 15) -> str:
    lines = [line for line in text.splitlines() if line.strip()]
    return "\n".join(lines[-n:])


def workspace_module(module_id: str) -> str | None:
    """The learner's Python module that a module's graders test.

    ``GNCLAB_WS_MXX`` points the graders at another module (see
    graders/README.md); else ``workspace/mXX_<name>.py``.
    """
    override = os.environ.get(f"GNCLAB_WS_{module_id.upper()}")
    if override:
        return override
    mod = content.MODULES.get(module_id)
    path = mod.extra.get("workspace", "") if mod else ""
    if not path.endswith(".py"):
        return None
    return path.removesuffix(".py").replace("/", ".")


def run_grader(grader: Path, root: Path, timeout: float,
               workspace: str | None = None) -> GraderRun:
    """Run one grader file with pytest in a child process.

    If the child process dies inside a check, that check is recorded as
    failed and the checks that have no result yet run again in a new
    process. The time limit counts for all processes together.
    """
    deadline = time.monotonic() + timeout
    results: list[dict] = []
    crashes: list[str] = []
    selection: list[str] = [str(grader)]
    output = ""
    with tempfile.TemporaryDirectory() as tmp:
        for attempt in range(1000):
            out = Path(tmp) / f"results{attempt}.json"
            state_file = Path(f"{out}.state")
            env = dict(os.environ)
            env["GNCLAB_RESULTS"] = str(out)
            env["PYTHONIOENCODING"] = "utf-8"
            if workspace:
                env["GNCLAB_WORKSPACE"] = workspace
            env["PYTHONPATH"] = os.pathsep.join(
                filter(None, [str(root), env.get("PYTHONPATH")]))
            cmd = [sys.executable, "-m", "pytest", *selection,
                   "-q", "-p", "gnclab.pytest_plugin", "-p", "no:cacheprovider",
                   "--rootdir", str(root), "-c", os.devnull, "--tb=no",
                   "--no-header"]
            remaining = max(deadline - time.monotonic(), 0.01)
            try:
                proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True,
                                      encoding="utf-8", errors="replace",
                                      check=False, timeout=remaining)
            except subprocess.TimeoutExpired as exc:
                proc = None
                output = _text(exc.stdout) + _text(exc.stderr)
            else:
                output = proc.stdout + proc.stderr

            seen = {r["id"] for r in results}
            results += [r for r in (_read_json(out) or []) if r["id"] not in seen]
            info = _read_json(state_file) or {}
            running = info.get("running")
            if proc is None:
                return GraderRun("timeout", results, timeout, running=running,
                                 crashes=crashes, output=output)
            if info.get("finished"):
                return GraderRun("done", results, timeout, crashes=crashes, output=output)

            # The process died before pytest finished.
            reason = _stop_reason(proc.returncode)
            if running is None:
                return GraderRun("error", results, timeout, crashes=crashes,
                                 output=output + f"\n(grader process ended: {reason})")
            crashes.append(reason)
            if running["id"] not in {r["id"] for r in results}:
                results.append({
                    "id": running["id"], "title": running["title"], "ok": False,
                    "message": (f"The grader process crashed in this check ({reason}). "
                                "Your code stopped Python itself, for example "
                                "with a bad pointer or array index in C."),
                })
            done = {r["id"] for r in results}
            selection = [i for i in info.get("collected", []) if i not in done]
            if not selection:
                return GraderRun("done", results, timeout, crashes=crashes, output=output)
    return GraderRun("error", results, timeout, crashes=crashes,
                     output=output + "\n(too many grader crashes)")


def run(lesson_id: str, timeout: float | None = None) -> list[dict]:
    """Run the grader of a lesson and return one result dict per check."""
    lesson = content.lesson(lesson_id)
    root = repo_root()
    result = run_grader(root / lesson.grader, root, _time_limit(timeout),
                        workspace_module(lesson.id.split(".")[0]))
    if result.status == "timeout":
        raise TimeoutError(f"grader for {lesson_id} stopped after {result.timeout:g} s")
    if result.status == "error":
        raise RuntimeError(f"grader for {lesson_id} did not run:\n{_tail(result.output)}")
    return result.results


def _print_results(results: list[dict]) -> None:
    for r in results:
        if r.get("skipped"):
            print(f" – {r['title']}  (skipped: {r['message'] or 'no reason given'})")
            continue
        mark = "✓" if r["ok"] else "✗"
        print(f" {mark} {r['title']}")
        if not r["ok"] and r["message"]:
            for line in r["message"].splitlines()[:6]:
                print(f"     {line}")


def check(lesson_id: str, record: bool = True, timeout: float | None = None) -> bool:
    """Grade a lesson. Prints one line per test. Returns True if all pass.

    ``timeout`` is the time limit in seconds (default: the environment
    variable ``GNCLAB_CHECK_TIMEOUT``, else 300 s).
    """
    lesson = content.lesson(lesson_id)
    lesson_id = lesson.id
    limit = _time_limit(timeout)
    root = repo_root()
    print(f"Running the {lesson_id} grader (time limit {limit:g} s)...", flush=True)
    workspace = workspace_module(lesson.id.split(".")[0])
    result = run_grader(root / lesson.grader, root, limit, workspace)
    results = result.results
    passed = sum(r["ok"] for r in results)
    skipped = sum(bool(r.get("skipped")) for r in results)

    broken = [r for r in results if r.get("workspace_error")]
    if broken:
        mod = content.MODULES.get(lesson.id.split(".")[0])
        where = workspace
        if mod and workspace_module(mod.id) == mod.extra.get("workspace", "").removesuffix(
                ".py").replace("/", "."):
            where = mod.extra["workspace"]
        print(f"\n{lesson_id}: {where} could not be loaded, so no check ran.\n"
              f"  {broken[0]['message']}\n"
              "Fix that line, then run the check again. This run is not recorded.")
        return False

    if result.status == "timeout":
        what = (f'The check "{result.running["title"]}" did not finish.'
                if result.running else "The grader did not finish.")
        print(f"\n{lesson_id}: stopped after {limit:g} s. {what}\n"
              "A function may loop forever, for example a solver that does "
              "not converge.\nThis run is not recorded.")
        if results:
            print(f"\nChecks that finished before the stop ({passed}/{len(results)} passed):")
            _print_results(results)
        print(f"\nIf your code is only slow, allow more time: "
              f"{TIMEOUT_ENV}={limit * 2:g} gnclab check {lesson_id}\n"
              f"(in a notebook: check(\"{lesson_id}\", timeout={limit * 2:g})).")
        return False

    if result.status == "error" or not results:
        print(f"\n{lesson_id}: the grader did not run any checks. "
              "This run is not recorded.")
        if result.output.strip():
            print("\nLast lines of the grader output:\n")
            print(_tail(result.output))
        print(f"\nTo see the full output, run: python -m pytest {lesson.grader}")
        return False

    # A skipped check (the grader could not run it, e.g. its own reference
    # did not converge) is left out of the total (Burki's decision, AUD-40).
    total = len(results) - skipped
    # Record before printing: a console that cannot show a symbol must not
    # lose the result.
    if record and not result.load_error:
        state.record_grader(lesson_id, passed, total)
    extra = f" ({skipped} skipped, not counted)" if skipped else ""
    print(f"\n{lesson_id}: {passed}/{total} checks passed{extra}\n")
    _print_results(results)
    if skipped:
        print(f"\n{skipped} check(s) could not run (reason after 'skipped'). The grader "
              "could not check them, so they are not counted.")
    if result.crashes:
        print(f"\nThe grader process crashed {len(result.crashes)} time(s) "
              f"({', '.join(sorted(set(result.crashes)))}). Each crash is one "
              "failed check above.\nThe other checks ran again in a new process.")
    if result.load_error:
        print("\nPart of the grader could not be loaded, so the check count is "
              "not complete. This run is not recorded.")
        return False
    done = total > 0 and passed == total
    if done:
        print("\nAll checks pass. Next: the derivations and `gnclab drill "
              f"{lesson_id}`.")
    return done
