"""Tool tests for the grading run (gnclab check): time limit, load errors,
crashes in the grader process, and what is recorded."""

from __future__ import annotations

import sys
import textwrap
import time
from types import SimpleNamespace

import pytest

from gnclab import grading, state

LESSON = "mxx.T1"


@pytest.fixture(autouse=True)
def _tmp_progress(tmp_path, monkeypatch):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path / "progress"))
    monkeypatch.delenv("GNCLAB_CHECK_TIMEOUT", raising=False)


@pytest.fixture
def grader(tmp_path, monkeypatch):
    """Write a fake grader file and point the lesson look-up at it."""
    root = tmp_path / "repo"
    (root / "graders").mkdir(parents=True)

    def make(source: str | None) -> str:
        rel = "graders/test_fake.py"
        if source is not None:
            (root / rel).write_text(textwrap.dedent(source))
        monkeypatch.setattr(grading.content, "lesson",
                            lambda lid: SimpleNamespace(id=lid, grader=rel))
        monkeypatch.setattr(grading, "repo_root", lambda: root)
        return rel

    return make


def _recorded() -> dict | None:
    return state.load()["lessons"].get(LESSON, {}).get("grader")


GOOD = '''
def test_one():
    """First check."""
    assert True

def test_two():
    """Second check."""
    assert 1 == 2, "two is wrong"
'''


def test_normal_run_prints_start_line_and_records(grader, capsys):
    grader(GOOD)
    assert grading.check(LESSON) is False
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith(f"Running the {LESSON} grader")
    assert f"{LESSON}: 1/2 checks passed" in out
    assert "two is wrong" in out
    assert _recorded()["passed"] == 1 and _recorded()["total"] == 2


def test_endless_loop_stops_at_time_limit_and_names_the_check(grader, capsys):
    grader('''
        import time

        def test_fast():
            """Fast check."""
            assert True

        def test_endless():
            """Endless check."""
            while True:
                time.sleep(0.05)
    ''')
    t0 = time.monotonic()
    assert grading.check(LESSON, timeout=8) is False
    assert time.monotonic() - t0 < 30
    out = capsys.readouterr().out
    assert "stopped after 8 s" in out
    assert '"Endless check." did not finish' in out
    assert "Fast check." in out          # results before the stop are shown
    assert _recorded() is None           # a stopped run is not recorded


def test_time_limit_from_environment(grader, capsys, monkeypatch):
    grader('''
        import time

        def test_endless():
            """Endless check."""
            while True:
                time.sleep(0.05)
    ''')
    monkeypatch.setenv("GNCLAB_CHECK_TIMEOUT", "6")
    assert grading.check(LESSON) is False
    assert "stopped after 6 s" in capsys.readouterr().out


def test_bad_time_limit(monkeypatch, capsys):
    monkeypatch.setenv("GNCLAB_CHECK_TIMEOUT", "soon")
    assert grading._time_limit(None) == grading.DEFAULT_TIMEOUT
    assert "not a number" in capsys.readouterr().out
    with pytest.raises(ValueError):
        grading._time_limit(0)


def test_grader_import_error_is_shown_and_not_recorded(grader, capsys):
    grader('''
        import gnclab_no_such_module_for_test

        def test_one():
            """First check."""
    ''')
    assert grading.check(LESSON) is False
    out = capsys.readouterr().out
    assert "0/0" not in out
    assert "could not be loaded" in out
    assert "gnclab_no_such_module_for_test" in out
    assert "not recorded" in out
    assert _recorded() is None


def test_missing_grader_file_is_shown_and_not_recorded(grader, capsys):
    rel = grader(None)
    assert grading.check(LESSON) is False
    out = capsys.readouterr().out
    assert "0/0" not in out
    assert "did not run any checks" in out
    assert "not found" in out            # pytest's own reason is shown
    assert rel in out
    assert _recorded() is None


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals")
def test_crash_in_one_check_keeps_the_other_results(grader, capsys):
    grader('''
        import ctypes
        import pytest

        def test_before():
            """Check before."""
            assert True

        @pytest.mark.parametrize("k", [1, 2])
        def test_c_call(k):
            """C call."""
            if k == 1:
                ctypes.string_at(0)   # segmentation fault

        def test_after():
            """Check after."""
            assert 1 == 2, "after is wrong"
    ''')
    assert grading.check(LESSON) is False
    out = capsys.readouterr().out
    assert f"{LESSON}: 2/4 checks passed" in out
    assert "C call. [1]" in out and "crashed in this check (signal SIGSEGV)" in out
    assert "after is wrong" in out
    assert _recorded()["passed"] == 2 and _recorded()["total"] == 4


def test_run_returns_results(grader):
    grader(GOOD)
    results = grading.run(LESSON)
    assert [r["ok"] for r in results] == [True, False]


def test_result_is_recorded_before_a_console_error(grader, monkeypatch):
    """A console that cannot show the check marks must not lose the result."""
    import io
    grader(GOOD)
    console = io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict")
    monkeypatch.setattr(sys, "stdout", console)
    with pytest.raises(UnicodeEncodeError):
        grading.check(LESSON)
    assert _recorded()["passed"] == 1 and _recorded()["total"] == 2


def test_grading_io_does_not_depend_on_the_locale(tmp_path):
    """No file or pipe in grading.py or the plugin uses the locale encoding."""
    import os
    import subprocess
    graders = tmp_path / "graders"
    graders.mkdir()
    (graders / "test_e.py").write_text(
        'def test_a():\n    """Check a."""\n    assert 0, "\\u03c9 is wrong"\n',
        encoding="utf-8")
    env = dict(os.environ, PYTHONWARNDEFAULTENCODING="1", PYTHONIOENCODING="utf-8",
               PYTHONWARNINGS="error::EncodingWarning:gnclab.pytest_plugin,"
                              "error::EncodingWarning:gnclab.grading")
    code = ("import sys; from pathlib import Path; from gnclab.grading import run_grader; "
            "r = run_grader(Path(sys.argv[1]), Path(sys.argv[2]), 60); "
            "print(r.status, [x['message'] for x in r.results])")
    proc = subprocess.run([sys.executable, "-c", code, str(graders / "test_e.py"),
                           str(tmp_path)], env=env, capture_output=True,
                          encoding="utf-8", errors="replace", check=False)
    assert proc.returncode == 0, proc.stderr[-2000:]
    assert proc.stdout.strip() == "done ['\u03c9 is wrong']"


# ---- AUD-40: skipped checks; AUD-41: a workspace that cannot be imported ----

def test_skipped_check_shows_its_reason_not_a_tuple(grader, capsys):
    grader('''
        import pytest

        def test_one():
            """First check."""
            assert True

        def test_two():
            """Second check."""
            pytest.skip("reference solution did not converge")
    ''')
    assert grading.check(LESSON) is True
    out = capsys.readouterr().out
    assert f"{LESSON}: 1/1 checks passed (1 skipped, not counted)" in out
    assert "– Second check.  (skipped: reference solution did not converge)" in out
    assert "('/" not in out and "✗ Second" not in out
    assert "not counted" in out
    assert _recorded()["passed"] == 1 and _recorded()["total"] == 1
    assert "grader_done" in state.load()["lessons"][LESSON]


def test_only_skipped_checks_do_not_mark_the_lesson_done(grader, capsys):
    grader('''
        import pytest

        def test_one():
            """Only check."""
            pytest.skip("reference solution did not converge")
    ''')
    assert grading.check(LESSON) is False
    assert "0/0 checks passed (1 skipped, not counted)" in capsys.readouterr().out
    assert "grader_done" not in state.load()["lessons"].get(LESSON, {})


@pytest.fixture
def broken_workspace(tmp_path, monkeypatch):
    def make(source: str) -> str:
        pkg = tmp_path / "repo" / "wsfake"
        pkg.mkdir(parents=True, exist_ok=True)
        (pkg / "__init__.py").write_text("")
        (pkg / "mxx_mod.py").write_text(textwrap.dedent(source))
        monkeypatch.setattr(grading, "workspace_module", lambda mid: "wsfake.mxx_mod")
        return "wsfake.mxx_mod"
    return make


MANY = "".join(f'''
def test_{k}():
    """Check {k}."""
    import wsfake.mxx_mod
''' for k in range(5))


@pytest.mark.parametrize("source,expect", [
    ("x = 1\ndef f(:\n    pass\n", "SyntaxError"),
    ("import sys\nsys.exit(3)\n", "SystemExit: 3 (mxx_mod.py, line 2)"),
    ("a = 1\nb = undefined_name\n", "NameError"),
])
def test_workspace_that_cannot_load_gives_one_message_and_no_record(
        grader, broken_workspace, capsys, source, expect):
    grader(MANY)
    broken_workspace(source)
    assert grading.check(LESSON) is False
    out = capsys.readouterr().out
    assert "could not be loaded, so no check ran" in out
    assert out.count(expect) == 1
    assert "line 2" in out
    assert "not recorded" in out
    assert _recorded() is None


def test_workspace_that_loads_runs_the_checks(grader, broken_workspace, capsys):
    grader(MANY)
    broken_workspace("x = 1\n")
    assert grading.check(LESSON) is True
    assert _recorded()["passed"] == 5


def test_workspace_module_names():
    assert grading.workspace_module("m01") == "workspace.m01_attitude"
    assert grading.workspace_module("mxx") is None
