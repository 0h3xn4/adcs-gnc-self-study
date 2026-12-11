"""Lesson notebooks: built, never tracked, never silently overwritten (AUD-02, AUD-12)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from gnclab import content, notebooks
from gnclab.paths import repo_root

ROOT = repo_root()
SRC = "# Lesson\n\ntext\n\n```python\nx = 1\n```\n\nmore\n"


@pytest.fixture
def root(tmp_path, monkeypatch):
    (tmp_path / "graders").mkdir()
    (tmp_path / "lessons" / "m99").mkdir(parents=True)
    (tmp_path / "lessons" / "m99" / "L1_x.md").write_text(SRC, encoding="utf-8")
    monkeypatch.setenv("GNCLAB_ROOT", str(tmp_path))
    return tmp_path


def _nb(root: Path) -> Path:
    return root / "notebooks" / "m99" / "L1_x.ipynb"


def _add_learner_cell(path: Path, text: str) -> None:
    nb = json.loads(path.read_text(encoding="utf-8"))
    nb["cells"].append({"cell_type": "markdown", "id": "mine", "metadata": {}, "source": text})
    path.write_text(json.dumps(nb), encoding="utf-8")


def _git(*args: str) -> subprocess.CompletedProcess:
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("needs a git checkout")
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


# ---- AUD-02: notebooks are build output, not tracked files ------------------

def test_no_notebook_is_tracked_in_git():
    tracked = _git("ls-files", "*.ipynb").stdout.split()
    assert tracked == [], f"built notebooks must not be tracked: {tracked[:5]}"


def test_git_ignores_built_and_old_notebooks():
    for path in ("notebooks/m01/L1_frames_and_dcms.ipynb",
                 "notebooks/backup/2026-01-01_00-00-00/m01/L1_frames_and_dcms.ipynb",
                 "lessons/m01/L1_frames_and_dcms.ipynb"):
        assert _git("check-ignore", "-q", path).returncode == 0, path


def test_every_lesson_points_to_a_built_notebook_and_a_source():
    for mod in content.MODULES.values():
        for lesson in mod.lessons:
            assert lesson.notebook.startswith("notebooks/"), lesson.notebook
            assert (ROOT / lesson.source).is_file(), lesson.source


def test_build_writes_notebooks_dir_with_source_hash(root):
    report = notebooks.build()
    assert report.written == ["notebooks/m99/L1_x.ipynb"]
    meta = json.loads(_nb(root).read_text(encoding="utf-8"))["metadata"]["gnclab"]
    assert meta == {"source": "lessons/m99/L1_x.md",
                    "source_sha256": notebooks.source_hash(SRC)}
    assert not (root / "lessons" / "m99" / "L1_x.ipynb").exists()
    assert notebooks.notebook_state(root / "lessons" / "m99" / "L1_x.md") == "current"


def test_hash_ignores_line_endings():
    assert notebooks.source_hash(SRC) == notebooks.source_hash(SRC.replace("\n", "\r\n"))


def test_changed_source_is_reported_and_notebook_kept(root):
    notebooks.build()
    _add_learner_cell(_nb(root), "my notes")
    (root / "lessons" / "m99" / "L1_x.md").write_text(SRC + "\nA corrected line.\n",
                                                      encoding="utf-8")
    report = notebooks.build()
    assert not report and report.stale == ["notebooks/m99/L1_x.ipynb"]
    assert "my notes" in _nb(root).read_text(encoding="utf-8")
    text = "\n".join(report.lines("m99"))
    assert "lesson text changed" in text and "gnclab lessons --force --module m99" in text


def test_force_backs_up_before_rebuilding(root):
    notebooks.build()
    _add_learner_cell(_nb(root), "my notes")
    report = notebooks.build(force=True)
    assert report.rebuilt == ["notebooks/m99/L1_x.ipynb"]
    assert "my notes" not in _nb(root).read_text(encoding="utf-8")
    saved = root / report.backup / "m99" / "L1_x.ipynb"
    assert "my notes" in saved.read_text(encoding="utf-8")
    assert report.backup in "\n".join(report.lines())
    # A second forced build never overwrites the first backup.
    again = notebooks.build(force=True)
    assert again.backup != report.backup
    assert "my notes" in saved.read_text(encoding="utf-8")


def test_old_notebook_in_lessons_is_moved_not_lost(root):
    old = root / "lessons" / "m99" / "L1_x.ipynb"
    nb = notebooks.md_to_notebook(SRC)
    del nb.metadata["gnclab"]                     # as gnclab 0.10 wrote it
    import nbformat
    nbformat.write(nb, old)
    _add_learner_cell(old, "my notes")
    report = notebooks.build()
    assert not old.exists()
    assert "my notes" in _nb(root).read_text(encoding="utf-8")
    assert report.moved and report.unknown == ["notebooks/m99/L1_x.ipynb"]
    assert "--force" in "\n".join(report.lines())


def test_cli_lessons_prints_report(root, capsys):
    from gnclab.cli import main
    assert main(["lessons"]) == 0
    assert "built   notebooks/m99/L1_x.ipynb" in capsys.readouterr().out
    assert main(["lessons"]) == 0
    assert "up to date" in capsys.readouterr().out


def test_next_says_when_notebook_is_missing_or_stale(root, monkeypatch):
    src = root / "lessons" / "m99" / "L1_x.md"
    assert "gnclab lessons`" in notebooks.lesson_note("notebooks/m99/L1_x.ipynb")
    notebooks.build()
    assert notebooks.lesson_note("notebooks/m99/L1_x.ipynb") == ""
    src.write_text(SRC + "\nfix\n", encoding="utf-8")
    assert "--force --module m99" in notebooks.lesson_note("notebooks/m99/L1_x.ipynb")


# ---- AUD-12: edited workspace code is reloaded --------------------------------

def test_first_cell_turns_on_autoreload():
    nb = notebooks.md_to_notebook(SRC)
    first = nb.cells[0]
    assert first.cell_type == "code"
    assert "%load_ext autoreload" in first.source and "%autoreload 2" in first.source
    assert [c.cell_type for c in nb.cells[1:]] == ["markdown", "code", "markdown"]
