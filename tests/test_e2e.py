"""End-to-end tests: the CLI as a learner uses it, and every lesson notebook.

Slow. Run with:  GNCLAB_E2E=1 python -m pytest tests/test_e2e.py
CI runs them in a separate step.

The tests run on a temporary copy of the course whose workspace/ holds the
pristine stubs from gnclab/stubs/ (AUD-27). So they pass the same way when
the learner has solved lessons in the real workspace/, and they never write
into the repository.
"""

from __future__ import annotations

import importlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from gnclab import content
from gnclab.paths import repo_root

pytestmark = pytest.mark.skipif(os.environ.get("GNCLAB_E2E") != "1",
                                reason="set GNCLAB_E2E=1 to run end-to-end tests")

ROOT = repo_root()
STUBS = Path(importlib.import_module("gnclab.stubs").__file__).parent

# Per-cell limit for the notebook run. A lesson cell takes seconds; a cell
# that gets no reply must fail the test fast, not hold CI (AUD-28).
CELL_TIMEOUT = 120


def _course_copy(dest: Path) -> Path:
    """graders/ and lessons/ from the repository, workspace/ from the pristine stubs."""
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", ".ipynb_checkpoints", "*.ipynb")
    for name in ("graders", "lessons"):
        shutil.copytree(ROOT / name, dest / name, ignore=skip)
    shutil.copytree(STUBS, dest / "workspace", ignore=skip)
    (dest / "workspace" / "__init__.py").write_text("", encoding="utf-8")
    return dest


@pytest.fixture(scope="session")
def course(tmp_path_factory):
    return _course_copy(tmp_path_factory.mktemp("course"))


def _course_env(course: Path) -> dict:
    """gnclab and the graders use the copy; `import workspace` finds its stubs."""
    return {"GNCLAB_ROOT": str(course),
            "PYTHONPATH": os.pathsep.join(filter(None, [str(course), os.environ.get("PYTHONPATH")]))}


@pytest.fixture
def progress(tmp_path, course):
    return {"GNCLAB_PROGRESS_DIR": str(tmp_path), **_course_env(course)}


def run(*args: str, stdin: str = "", env_extra: dict | None = None, ok=(0,)):
    env = dict(os.environ)
    env.update(env_extra or {})
    cwd = env.get("GNCLAB_ROOT", str(ROOT))
    proc = subprocess.run([sys.executable, "-m", "gnclab.cli", *args], input=stdin,
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          cwd=cwd, env=env, timeout=600)
    assert proc.returncode in ok, f"gnclab {' '.join(args)} -> {proc.returncode}\n{proc.stdout}\n{proc.stderr}"
    return proc.stdout


def test_course_copy_uses_the_pristine_stubs(course):
    """The child processes import the copy's workspace, not the learner's."""
    out = subprocess.run([sys.executable, "-c", "import workspace.m01_attitude as m; print(m.__file__)"],
                         capture_output=True, text=True, cwd=course, env={**os.environ, **_course_env(course)},
                         check=True).stdout
    assert Path(out.strip()).resolve().is_relative_to(course.resolve()), out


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


# Explorer sliders (ipywidgets.interact) need a front end to answer the
# widget messages. Without one, nbclient can wait for a reply that never
# comes (AUD-28). In the test, interact calls the panel once with the
# slider defaults instead: the panel code still runs and draws.
WIDGET_STUB = """\
import ipywidgets as _gnclab_e2e_w
def _gnclab_e2e_interact(fn, **widgets):
    return fn(**{k: getattr(w, "value", w) for k, w in widgets.items()})
_gnclab_e2e_w.interact = _gnclab_e2e_interact
"""


@pytest.mark.parametrize("src", _sources(), ids=lambda p: p.stem)
def test_notebook_executes(src, progress, monkeypatch, tmp_path):
    """Build each lesson notebook exactly as `gnclab lessons` does, then run it
    on the pristine stubs.

    Cells may raise NotImplementedError (the learner has not written the
    code yet). Any other error is a bug in the lesson. Every code cell must
    get a reply, and every cell that shows an explorer must show something."""
    import nbformat
    from nbclient import NotebookClient
    from gnclab.notebooks import md_to_notebook

    for key, value in progress.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("MPLBACKEND", "Agg")
    nb = md_to_notebook(src.read_text(encoding="utf-8"))
    nb.cells.insert(0, nbformat.v4.new_code_cell(WIDGET_STUB))
    NotebookClient(nb, timeout=CELL_TIMEOUT, kernel_name="python3", allow_errors=True,
                   raise_on_iopub_timeout=True,
                   resources={"metadata": {"path": str(tmp_path)}}).execute()
    code = [c for c in nb.cells if c.cell_type == "code"]
    no_reply = [i for i, c in enumerate(code) if c.get("execution_count") is None]
    assert not no_reply, f"code cells {no_reply} got no reply from the kernel"
    errors = [o for c in code for o in c.get("outputs", []) if o.output_type == "error"]
    bad = [f"{e.ename}: {e.evalue[:200]}" for e in errors if e.ename != "NotImplementedError"]
    assert not bad, bad
    silent = [c.source.splitlines()[-1] for c in code
              if "from gnclab.viz" in c.source and not c.get("outputs")]
    assert not silent, f"explorer cells showed nothing: {silent}"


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
