"""Self-tests of gnclab.course: the course folder of the desktop app (no git)."""

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from gnclab import course
from gnclab.paths import repo_root

ROOT = repo_root()
NOW = dt.datetime(2026, 12, 13, 10, 0, 0)


def _payload(tmp_path: Path, version: str, files: dict[str, str]) -> Path:
    p = tmp_path / f"payload-{version}"
    for rel, text in files.items():
        (p / rel).parent.mkdir(parents=True, exist_ok=True)
        (p / rel).write_text(text, encoding="utf-8")
    (p / course.PAYLOAD_INFO).write_text(json.dumps({"version": version}), encoding="utf-8")
    return p


V1 = {
    "lessons/m01/L1.md": "lesson one\n",
    "graders/m01/test_l1.py": "def test_x():\n    pass\n",
    "docs/old.md": "old page\n",
    "projects/m01_brief.md": "brief\n",
    "CLAUDE.md": "rules\n",
}


@pytest.fixture
def installed(tmp_path):
    dest = tmp_path / "course"
    report = course.sync(_payload(tmp_path, "1.0.0", V1), dest, NOW)
    return dest, report


def test_pack_takes_the_course_files_only(tmp_path):
    payload = tmp_path / "payload"
    files = set(course.pack(ROOT, payload))
    assert "graders/m01/test_l1_frames.py" in files
    assert "lessons/m01/L1_frames_and_dcms.md" in files
    assert "projects/m01_attitude_toolkit.md" in files
    assert "CLAUDE.md" in files and ".claude/skills/examine/SKILL.md" in files
    assert ".gnclab/content/m01.py" in files  # the examiner reads it
    for f in files:
        top = f.split("/")[0]
        assert top not in {"workspace", "notebooks", "progress", "tests", "archive",
                           "lectures", ".github", ".git"}, f
        assert top != ".gnclab" or f.startswith(".gnclab/content/m"), f
        assert top != "gnclab", f  # would shadow the installed package
        assert not f.endswith((".ipynb", ".pyc")) and "__pycache__" not in f, f
        assert not (top == "projects" and f.count("/") > 1), f  # projects/mXX/ is the learner's
    info = json.loads((payload / course.PAYLOAD_INFO).read_text(encoding="utf-8"))
    from gnclab import __version__
    assert info["version"] == __version__
    with pytest.raises(FileExistsError):
        course.pack(ROOT, payload)


def test_install(installed):
    dest, report = installed
    assert report.previous is None and report.version == "1.0.0"
    assert sorted(report.added) == sorted(V1)
    assert (dest / "lessons/m01/L1.md").read_text(encoding="utf-8") == "lesson one\n"
    assert (dest / "workspace/m01_attitude.py").is_file()
    assert (dest / "workspace/m10_c/gnc.c").is_file()
    assert (dest / "workspace/__init__.py").is_file()
    for d in ("notebooks", "progress", "projects"):
        assert (dest / d).is_dir()
    assert "Installed course version 1.0.0" in report.lines()[0]


def test_second_sync_changes_nothing(tmp_path, installed):
    dest, _ = installed
    report = course.sync(tmp_path / "payload-1.0.0", dest, NOW)
    assert not report.changed and not report.backed_up
    assert "up to date" in report.lines()[0]


def test_update_keeps_the_learners_files(tmp_path, installed):
    dest, _ = installed
    mine = {
        "workspace/m01_attitude.py": "def skew(v):\n    return 'mine'\n",
        "progress/state.json": '{"mine": true}',
        "notebooks/m01/L1.ipynb": "{}",
        "projects/m01/report.md": "my report\n",
        "notes.txt": "my notes\n",
    }
    for rel, text in mine.items():
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / rel).write_text(text, encoding="utf-8")
    v2 = dict(V1)
    v2["lessons/m01/L1.md"] = "lesson one, fixed\n"
    v2["lessons/m02/L1.md"] = "new lesson\n"
    del v2["docs/old.md"]
    report = course.sync(_payload(tmp_path, "1.1.0", v2), dest, NOW)
    assert report.previous == "1.0.0" and report.version == "1.1.0"
    assert report.updated == ["lessons/m01/L1.md"]
    assert report.added == ["lessons/m02/L1.md"]
    assert report.removed == ["docs/old.md"] and not (dest / "docs/old.md").exists()
    assert not report.backed_up
    for rel, text in mine.items():
        assert (dest / rel).read_text(encoding="utf-8") == text, rel
    assert (dest / "lessons/m01/L1.md").read_text(encoding="utf-8") == "lesson one, fixed\n"


def test_changed_course_files_are_backed_up(tmp_path, installed):
    dest, _ = installed
    (dest / "graders/m01/test_l1.py").write_text("edited by the learner\n", encoding="utf-8")
    (dest / "docs/old.md").write_text("my edits\n", encoding="utf-8")
    v2 = dict(V1)
    v2["graders/m01/test_l1.py"] = "def test_x():\n    assert True\n"
    del v2["docs/old.md"]
    report = course.sync(_payload(tmp_path, "1.0.1", v2), dest, NOW)
    backup = dest / "backup" / "2026-12-13_100000"
    assert sorted(report.backed_up) == ["docs/old.md", "graders/m01/test_l1.py"]
    assert (backup / "graders/m01/test_l1.py").read_text(encoding="utf-8") == "edited by the learner\n"
    assert (backup / "docs/old.md").read_text(encoding="utf-8") == "my edits\n"
    assert (dest / "graders/m01/test_l1.py").read_text(encoding="utf-8") == v2["graders/m01/test_l1.py"]
    assert any("backup" in line for line in report.lines())


def test_a_new_module_gets_its_workspace_stub(installed):
    dest, _ = installed
    (dest / "workspace/m10_sixdof.py").unlink()
    (dest / "workspace/m01_attitude.py").write_text("mine\n", encoding="utf-8")
    report = course.sync(dest.parent / "payload-1.0.0", dest, NOW)
    assert report.stubs_added == ["m10_sixdof.py"]
    assert (dest / "workspace/m01_attitude.py").read_text(encoding="utf-8") == "mine\n"


def test_a_broken_manifest_counts_as_a_new_install(installed):
    dest, _ = installed
    (dest / course.MANIFEST).write_text("not json", encoding="utf-8")
    report = course.sync(dest.parent / "payload-1.0.0", dest, NOW)
    assert report.previous is None and not report.updated


def test_graders_run_in_a_synced_folder(tmp_path):
    """The real course, packed and synced, works without git: `gnclab check` runs."""
    payload = tmp_path / "payload"
    course.pack(ROOT, payload)
    dest = tmp_path / "Documents" / "gnclab"
    course.sync(payload, dest)
    env = dict(os.environ, GNCLAB_ROOT=str(dest), GNCLAB_PROGRESS_DIR=str(dest / "progress"),
               PYTHONPATH=os.pathsep.join(filter(None, [str(dest), os.environ.get("PYTHONPATH")])),
               PYTHONIOENCODING="utf-8")
    proc = subprocess.run([sys.executable, "-m", "gnclab.cli", "check", "m01.L1"], cwd=dest, env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    assert proc.returncode == 1, proc.stdout + proc.stderr
    assert "m01.L1: 0/" in proc.stdout and "not implemented yet" in proc.stdout
    # The examiner's copy of gnclab/content/ does not shadow the installed package.
    assert (dest / ".gnclab" / "content" / "m01.py").is_file()
    where = subprocess.run([sys.executable, "-c", "import gnclab; print(gnclab.__file__)"], cwd=dest,
                           env=env, capture_output=True, text=True, check=True).stdout.strip()
    assert where and not Path(where).is_relative_to(dest), where


def test_command_line(tmp_path):
    payload = tmp_path / "payload"
    assert course.main(["pack", str(ROOT), str(payload)]) == 0
    assert course.main(["sync", str(payload), str(tmp_path / "dest")]) == 0
    assert (tmp_path / "dest" / course.MANIFEST).is_file()
