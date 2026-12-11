"""End-to-end tests: the CLI as a learner uses it, and every lesson notebook.

Slow. Run with:  GNCLAB_E2E=1 python -m pytest tests/test_e2e.py
CI runs them in a separate step.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from gnclab import content
from gnclab.paths import repo_root

pytestmark = pytest.mark.skipif(os.environ.get("GNCLAB_E2E") != "1",
                                reason="set GNCLAB_E2E=1 to run end-to-end tests")

ROOT = repo_root()


def run(*args: str, stdin: str = "", env_extra: dict | None = None, ok=(0,)):
    env = dict(os.environ)
    env.update(env_extra or {})
    proc = subprocess.run([sys.executable, "-m", "gnclab.cli", *args], input=stdin,
                          capture_output=True, text=True, cwd=ROOT, env=env, timeout=600)
    assert proc.returncode in ok, f"gnclab {' '.join(args)} -> {proc.returncode}\n{proc.stdout}\n{proc.stderr}"
    return proc.stdout


@pytest.fixture
def progress(tmp_path):
    return {"GNCLAB_PROGRESS_DIR": str(tmp_path)}


def test_cli_learner_journey(progress):
    out = run("next", env_extra=progress)
    assert "m01.L1" in out
    out = run("check", "m01.L1", env_extra=progress, ok=(1,))
    assert "not implemented yet" in out
    out = run("derive", env_extra=progress)
    assert "m01.D1" in out
    run("derive", "m01.D1", "theta", env_extra=progress, ok=(1,))      # unknown symbol
    run("drill", "m01.L1", "--seed", "1", stdin="skip\n" * 10, env_extra=progress)
    out = run("status", env_extra=progress)
    assert "m01.L1" in out and "drilled" in out
    run("review", stdin="skip\n" * 10, env_extra=progress)
    run("interview", "m01", "-n", "1", stdin="\n2\n", env_extra=progress)
    run("exam-log", "m01", "6.5", "--notes", "e2e", env_extra=progress)
    assert "6.5/10" in run("status", env_extra=progress)
    assert (Path(progress["GNCLAB_PROGRESS_DIR"]) / "log.jsonl").exists()


@pytest.mark.parametrize("mod", list(content.MODULES))
def test_every_lesson_grader_runs_on_stub(mod, progress):
    """Every grader must run and fail cleanly on the unsolved workspace."""
    for lesson in content.module(mod).lessons:
        out = run("check", lesson.id, env_extra=progress, ok=(1,))
        assert "checks passed" in out, out
        assert "Traceback" not in out, out


@pytest.mark.parametrize("mod", list(content.MODULES))
def test_drills_accept_skips(mod, progress):
    run("drill", mod, "--seed", "7", stdin="skip\n" * 200, env_extra=progress)


def _sources():
    return [p for p in sorted((ROOT / "lessons").rglob("*.md")) if p.name.lower() != "readme.md"]


@pytest.mark.parametrize("src", _sources(), ids=lambda p: p.stem)
def test_notebook_executes(src, progress, monkeypatch, tmp_path):
    """Build each lesson notebook exactly as `gnclab lessons` does, then run it.

    Cells may raise NotImplementedError (the learner has not written the
    code yet). Any other error is a bug in the lesson."""
    from nbclient import NotebookClient
    from gnclab.notebooks import md_to_notebook

    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", progress["GNCLAB_PROGRESS_DIR"])
    monkeypatch.setenv("MPLBACKEND", "Agg")
    nb = md_to_notebook(src.read_text(encoding="utf-8"))
    NotebookClient(nb, timeout=600, kernel_name="python3", allow_errors=True,
                   resources={"metadata": {"path": str(tmp_path)}}).execute()
    errors = [o for c in nb.cells if c.cell_type == "code"
              for o in c.get("outputs", []) if o.output_type == "error"]
    bad = [f"{e.ename}: {e.evalue[:200]}" for e in errors if e.ename != "NotImplementedError"]
    assert not bad, bad


def test_notebook_sees_edited_workspace_code(tmp_path, monkeypatch):
    """AUD-12: after the learner edits and saves a module, the next cell
    that calls it runs the new code, without a kernel restart."""
    import nbformat
    from nbclient import NotebookClient
    from gnclab.notebooks import md_to_notebook

    mod = tmp_path / "learner_mod.py"
    mod.write_text("def f():\n    return 1\n", encoding="utf-8")
    nb = md_to_notebook("# T\n\n```python\nimport learner_mod\nprint(learner_mod.f())\n```\n")
    nb.cells.append(nbformat.v4.new_code_cell(
        "import pathlib, time\ntime.sleep(1.1)\n"
        "pathlib.Path('learner_mod.py').write_text('def f():\\n    return 2\\n')"))
    nb.cells.append(nbformat.v4.new_code_cell("print(learner_mod.f())"))
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    NotebookClient(nb, timeout=120, kernel_name="python3",
                   resources={"metadata": {"path": str(tmp_path)}}).execute()
    outs = ["".join(o.get("text", "") for o in c.outputs) for c in nb.cells if c.cell_type == "code"]
    assert outs[1].strip() == "1" and outs[-1].strip() == "2", outs
