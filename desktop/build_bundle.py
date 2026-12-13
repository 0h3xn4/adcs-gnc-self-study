"""Build the files that go inside the desktop app (desktop/src-tauri/resources/).

- ``python/``: a standalone, relocatable CPython (python-build-standalone,
  installed with ``uv python install``) with gnclab, every dependency in the
  tested versions of ``constraints.txt``, and ``ziglang`` (the C compiler of
  Module 10, so no separate compiler install is needed on any system);
- ``course/``: the course files of this version (``python -m gnclab.course pack``).

Run it from the repository root, on the system that you build the app for
(the Python inside is for this system only)::

    pip install uv
    python desktop/build_bundle.py
    cd desktop && npx @tauri-apps/cli@2.13.1 build --config "{\\"version\\": \\"$(python desktop/build_bundle.py --version)\\"}"

The script needs network access (Python download, PyPI).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "desktop" / "src-tauri" / "resources"
PYTHON = "3.12"
WINDOWS = sys.platform == "win32"


def version() -> str:
    text = (REPO / "pyproject.toml").read_text(encoding="utf-8")
    return re.search(r'^version = "([^"]+)"', text, re.M).group(1)


def pinned(name: str) -> str:
    """The version of ``name`` in constraints.txt (any platform marker)."""
    text = (REPO / "constraints.txt").read_text(encoding="utf-8")
    m = re.search(rf"^{re.escape(name)}==([^\s;]+)", text, re.M)
    if not m:
        raise SystemExit(f"{name} is not pinned in constraints.txt")
    return m.group(1)


def run(*cmd, **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(map(str, cmd)), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def python_exe(root: Path) -> Path:
    return root / "python.exe" if WINDOWS else root / "bin" / "python3"


def install_python(dest: Path, ver: str) -> Path:
    """uv python install into a temporary folder, then move the install to ``dest``."""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, UV_PYTHON_INSTALL_DIR=tmp)
        run("uv", "python", "install", ver, env=env)
        found = [p for p in Path(tmp).iterdir()
                 if p.is_dir() and not p.is_symlink() and p.name.startswith("cpython-")]
        if len(found) != 1:
            raise SystemExit(f"expected one Python install in {tmp}, found {found}")
        shutil.move(str(found[0]), dest)
    # uv marks its Pythons "externally managed"; this one is the app's own.
    for marker in dest.rglob("EXTERNALLY-MANAGED"):
        marker.unlink()
    return python_exe(dest)


# Tcl/Tk and tkinter: the course plots inside Jupyter and never opens a Tk
# window. On Linux, linuxdeploy (AppImage) also cannot resolve the
# $ORIGIN-relative libtcl9.0.so of _tkinter and stops.
TK_GLOBS = ("lib/libtcl*", "lib/libtk*", "lib/tcl*", "lib/tk*", "lib/itcl*", "lib/thread*",
            "lib/python3.*/lib-dynload/_tkinter*", "lib/python3.*/tkinter",
            "lib/python3.*/idlelib", "lib/python3.*/turtledemo", "lib/python3.*/turtle.py")


def drop_tk(root: Path) -> list[Path]:
    """Remove Tcl/Tk and tkinter from the Unix Python at ``root``."""
    gone = sorted({p for g in TK_GLOBS for p in root.glob(g)})
    for p in gone:
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p)
        else:
            p.unlink()
    return gone


def size_mb(path: Path) -> float:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 1e6


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--version", action="store_true", help="print the app version and stop")
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--python", default=PYTHON, help=f"Python version (default {PYTHON})")
    a = p.parse_args(argv)
    if a.version:
        print(version())
        return 0
    if shutil.which("uv") is None:
        raise SystemExit("uv is missing: pip install uv")

    out: Path = a.out
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    py = install_python(out / "python", a.python)
    if sys.platform.startswith("linux"):
        print("removed:", *(p.name for p in drop_tk(out / "python")))
    run("uv", "pip", "install", "--python", py, "--no-cache", "--compile-bytecode",
        "-c", REPO / "constraints.txt", REPO, f"ziglang=={pinned('ziglang')}")
    run(py, "-m", "gnclab.course", "pack", REPO, out / "course")
    run(py, "-c", "import gnclab, gnclab.app, ziglang, jupyterlab, numpy, scipy; "
                  "print('gnclab', gnclab.__version__)")
    print(f"python/: {size_mb(out / 'python'):.0f} MB, course/: {size_mb(out / 'course'):.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
