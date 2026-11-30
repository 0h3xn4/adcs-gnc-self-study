"""Run the auto-grader of a lesson and show a short pass/fail report.

The grader is a pytest file in ``graders/``. It tests your code in
``workspace/`` against properties and an independent reference
(``scipy.spatial.transform``). Messages say *what* is wrong, never *how* to
fix it.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from gnclab import content, state
from gnclab.paths import repo_root


def run(lesson_id: str) -> list[dict]:
    lesson = content.lesson(lesson_id)
    root = repo_root()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "results.json"
        env = dict(os.environ)
        env["GNCLAB_RESULTS"] = str(out)
        env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(root), env.get("PYTHONPATH")]))
        subprocess.run(
            [sys.executable, "-m", "pytest", str(root / lesson.grader),
             "-q", "-p", "gnclab.pytest_plugin", "-p", "no:cacheprovider",
             "--rootdir", str(root), "-c", os.devnull, "--tb=no", "--no-header"],
            cwd=root, env=env, capture_output=True, text=True, check=False,
        )
        if not out.exists():
            raise RuntimeError(f"grader for {lesson_id} did not run; try: "
                               f"python -m pytest {lesson.grader}")
        return json.loads(out.read_text())


def check(lesson_id: str, record: bool = True) -> bool:
    """Grade a lesson. Prints one line per test. Returns True if all pass."""
    results = run(lesson_id)
    passed = sum(r["ok"] for r in results)
    print(f"{lesson_id}: {passed}/{len(results)} checks passed\n")
    for r in results:
        mark = "✓" if r["ok"] else "✗"
        print(f" {mark} {r['title']}")
        if not r["ok"] and r["message"]:
            for line in r["message"].splitlines()[:6]:
                print(f"     {line}")
    if record:
        state.record_grader(lesson_id, passed, len(results))
    if results and passed == len(results):
        print("\nAll checks pass. Next: the derivations and `gnclab drill "
              f"{lesson_id}`.")
    return bool(results) and passed == len(results)
