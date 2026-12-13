"""Smoke test of the Python inside the desktop app (run it WITH that Python).

    desktop/src-tauri/resources/python/bin/python3 desktop/smoke_bundle.py   (macOS, Linux)
    desktop\\src-tauri\\resources\\python\\python.exe desktop\\smoke_bundle.py   (Windows)

It installs the packed course into a temporary folder, as the app does on
the first start, and runs the Module 1 and Module 10 graders on the stubs.
Module 10 is built with the zig compiler inside the app (GNCLAB_CC), so the
test also passes on a computer without gcc or Xcode.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

RESOURCES = Path(sys.executable).absolute().parents[1 if sys.platform == "win32" else 2]


def gnclab(course: Path, *args: str, extra_env: dict | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, GNCLAB_ROOT=str(course), GNCLAB_PROGRESS_DIR=str(course / "progress"),
               PYTHONPATH=str(course), PYTHONIOENCODING="utf-8", MPLBACKEND="Agg", **(extra_env or {}))
    return subprocess.run([sys.executable, "-m", "gnclab.cli", *args], cwd=course, env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)


def expect(cond: bool, what: str, proc: subprocess.CompletedProcess | None = None) -> None:
    if not cond:
        detail = f"\n{proc.stdout}\n{proc.stderr}" if proc else ""
        raise SystemExit(f"SMOKE FAILED: {what}{detail}")
    print(f"ok: {what}", flush=True)


def main() -> int:
    payload = RESOURCES / "course"
    expect((payload / "course.json").is_file(), f"course payload at {payload}")
    with tempfile.TemporaryDirectory() as tmp:
        course = Path(tmp) / "Documents" / "gnclab"
        sync = subprocess.run([sys.executable, "-m", "gnclab.course", "sync", str(payload), str(course)],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        expect(sync.returncode == 0 and "Installed course version" in sync.stdout, "course install", sync)

        p = gnclab(course, "lessons")
        expect(p.returncode == 0 and (course / "notebooks" / "m01").is_dir(), "gnclab lessons", p)

        p = gnclab(course, "check", "m01.L1")
        expect(p.returncode == 1 and "m01.L1: 0/" in p.stdout and "not implemented yet" in p.stdout,
               "gnclab check m01.L1 runs on the stub", p)

        zig = subprocess.list2cmdline([sys.executable, "-m", "ziglang", "cc"]) if sys.platform == "win32" \
            else " ".join(f"'{x}'" for x in (sys.executable, "-m", "ziglang", "cc"))
        p = gnclab(course, "check", "m10.L3", extra_env={"GNCLAB_CC": zig})
        expect(p.returncode == 1 and "gnc_quat_mult() is not implemented yet" in p.stdout,
               "gnclab check m10.L3 builds the C stub with the app's zig", p)
    print("SMOKE OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
