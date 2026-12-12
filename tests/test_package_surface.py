"""Tests of the package surface: docstrings, version, install checks,
file encoding and dependency floors.

SPOILER WARNING: these tests use the derivation checker, which knows the
derivation targets.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

import gnclab
from gnclab import state
from gnclab.paths import repo_root

ROOT = Path(__file__).resolve().parents[1]

# Folders that may hold answers on purpose (SPOILER WARNING files), or that
# are not course text.
_SKIP_DIRS = {".git", "graders", "tests", "progress", "build", "node_modules",
              "__pycache__", ".ipynb_checkpoints"}
_SKIP_PREFIXES = ("gnclab/content/",)
_DERIVE_LINE = re.compile(r"derive\W+(m\d\d\.D\d+)")
_QUOTED = re.compile(r"\"([^\"\n]+)\"|'([^'\n]+)'")


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path / "progress"))


def _course_text_files():
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if not path.is_file() or path.suffix not in {".py", ".md", ".ipynb", ".txt"}:
            continue
        if set(rel.parts) & _SKIP_DIRS or rel.as_posix().startswith(_SKIP_PREFIXES):
            continue
        yield path, rel


# ---- AUD-06: no derivation answer outside spoiler files -------------------

def _leaked_answers():
    from gnclab.derive import is_correct
    leaks = []
    for path, rel in _course_text_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            for item in set(_DERIVE_LINE.findall(line)):
                for a, b in _QUOTED.findall(line):
                    expr = (a or b).replace("\\n", "").strip()
                    if expr in {"...", item} or not expr:
                        continue
                    try:
                        ok = is_correct(item, expr)
                    except Exception:   # not an expression (prose, unknown symbol)
                        continue
                    if ok:
                        leaks.append(f"{rel}:{lineno} {item}")
    return leaks


def test_package_docstring_holds_no_derivation_answer():
    from gnclab.derive import is_correct
    doc = gnclab.__doc__ or ""
    for item, expr in re.findall(r"derive\(\"(m\d\d\.D\d+)\",\s*\"([^\"]+)\"\)", doc):
        if expr.strip() != "...":
            assert not is_correct(item, expr), f"package docstring shows the answer to {item}"


def test_no_example_outside_spoiler_files_is_a_correct_answer():
    assert _leaked_answers() == []


# ---- AUD-22: the running version is visible and recorded ------------------

def test_cli_version(capsys):
    from gnclab.cli import main
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"gnclab {gnclab.__version__}"


def test_version_files_agree():
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert re.search(r'^version = "([^"]+)"', text, re.M).group(1) == gnclab.__version__


def test_log_events_carry_version_and_time_zone():
    state.record_concept("m01.quat-def", True)
    from gnclab.paths import progress_dir
    line = (progress_dir() / "log.jsonl").read_text(encoding="utf-8").splitlines()[-1]
    event = json.loads(line)
    assert event["version"] == gnclab.__version__
    stamp = dt.datetime.fromisoformat(event["time"])
    assert stamp.tzinfo is not None and stamp.utcoffset() is not None


def test_status_and_progress_md_show_version(tmp_path, monkeypatch, capsys):
    from gnclab.cli import main
    _fake_root(tmp_path)
    monkeypatch.setenv("GNCLAB_ROOT", str(tmp_path))   # keep the real PROGRESS.md
    assert main(["status", "--write"]) == 0
    assert f"gnclab {gnclab.__version__}" in capsys.readouterr().out
    assert f"gnclab {gnclab.__version__}" in (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")


# ---- AUD-18: a non-editable install gives a clear message -----------------

def _fake_root(path: Path) -> Path:
    (path / "graders").mkdir(parents=True, exist_ok=True)
    (path / "lessons").mkdir(parents=True, exist_ok=True)
    return path


def test_repo_root_rejects_folder_without_course_files(tmp_path, monkeypatch):
    from gnclab import paths
    monkeypatch.delenv("GNCLAB_ROOT", raising=False)
    monkeypatch.setattr(paths, "_package_parent", lambda: tmp_path)
    with pytest.raises(paths.CourseFilesNotFound, match=r"pip install -e"):
        paths.repo_root()
    _fake_root(tmp_path)
    assert paths.repo_root() == tmp_path


def test_cli_reports_missing_course_files(tmp_path, monkeypatch, capsys):
    from gnclab import paths
    from gnclab.cli import main
    monkeypatch.delenv("GNCLAB_ROOT", raising=False)
    monkeypatch.setattr(paths, "_package_parent", lambda: tmp_path)
    assert main(["lessons"]) == 2
    err = capsys.readouterr().err
    assert "pip install -e" in err and "Traceback" not in err


def test_real_repo_root_is_the_checkout():
    assert repo_root() == ROOT


# ---- AUD-07: UTF-8 console output and UTF-8 files -------------------------

def _run(code: str, tmp_path: Path, **env_extra) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.update({"GNCLAB_PROGRESS_DIR": str(tmp_path / "progress"), **env_extra})
    return subprocess.run([sys.executable, *code.split("\0")], env=env, cwd=tmp_path,
                          capture_output=True, check=False)


@pytest.mark.parametrize("args", [["status"], ["next"], ["drill", "m01.L1", "--seed", "1"]])
def test_cli_survives_a_non_utf8_console(tmp_path, args):
    """A Windows-style cp1252 console must not crash on ✓, ⬜, █ or —."""
    proc = subprocess.run(
        [sys.executable, "-m", "gnclab.cli", *args],
        env={**os.environ, "PYTHONIOENCODING": "cp1252",
             "GNCLAB_PROGRESS_DIR": str(tmp_path / "progress")},
        input=b"0\n" * 20, capture_output=True, check=False, timeout=120,
    )
    assert b"UnicodeEncodeError" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode in (0, 1), proc.stderr.decode("utf-8", "replace")


def test_progress_files_use_utf8_not_the_locale(tmp_path):
    """Every file the learner-facing code reads or writes names its encoding.

    ``-X warn_default_encoding`` makes Python warn at each open() without
    ``encoding=``; ``-W error`` turns the warning into a failure. On Windows
    the locale encoding is often cp1252, which cannot hold the lesson maths.
    """
    root = _fake_root(tmp_path / "root")
    (root / "lessons" / "m99").mkdir()
    (root / "lessons" / "m99" / "L1_x.md").write_text(
        "# θ ≤ 1 — ω × r\n\n```python\nx = 1  # ✓\n```\n", encoding="utf-8")
    script = textwrap.dedent("""
        import gnclab.state as st, gnclab.progress as pr, gnclab.notebooks as nb
        st.record_concept("m01.quat-def", True)
        st.record_exam("m01", 7.0, "oral", "θ ≤ 1 ✓")
        st.load()
        pr.write_progress_md()
        assert nb.build(True, "m99")
        print("ok")
    """)
    proc = _run("-X\0warn_default_encoding\0-W\0error::EncodingWarning\0-c\0" + script,
                tmp_path, GNCLAB_ROOT=str(root), PYTHONIOENCODING="utf-8")
    assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")
    saved = json.loads((tmp_path / "progress" / "state.json").read_text(encoding="utf-8"))
    assert saved["exams"][-1]["notes"] == "θ ≤ 1 ✓"
    assert "θ ≤ 1" in (root / "notebooks" / "m99" / "L1_x.ipynb").read_text(encoding="utf-8")


# ---- AUD-25: dependency floors exclude versions with known advisories -----

@pytest.mark.parametrize("name,floor", [
    ("jupyterlab", (4, 6, 4)), ("pytest", (9, 0, 3)),
])
def test_dependency_floor_excludes_known_vulnerable_versions(name, floor):
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(rf'"{name}>=([0-9.]+)', text)
    assert m, f"{name} has no lower bound in pyproject.toml"
    got = tuple(int(x) for x in m.group(1).split("."))
    assert got + (0,) * (3 - len(got)) >= floor, f"{name}>={m.group(1)} is below {floor}"


def test_retired_lecture_pipeline_is_gone():
    """AUD-52: the old Markdown + Piper + Playwright pipeline and its extras are removed."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert '"markdown' not in text and '"piper-tts' not in text
    assert not (ROOT / "gnclab" / "lectures.py").exists()
    assert not (ROOT / "lectures" / "build" / "render.mjs").exists()
