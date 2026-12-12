"""Build C code into a shared library on Linux, macOS and Windows.

Module 10 compiles the learner's ``gnc.c`` and loads it with ``ctypes``.
This module finds a C compiler, builds the object file and the shared
library with the right file name for the platform, and lists the symbols
of the object file (with ``nm`` where it exists, else with a small COFF
reader).

Compiler search order:

1. ``GNCLAB_CC`` (for example ``GNCLAB_CC=clang`` or ``GNCLAB_CC="zig cc"``);
2. ``gcc``, ``clang``, ``cc`` on ``PATH`` (on Windows only ``gcc``, that
   is MinGW: clang there usually targets MSVC);
3. ``zig cc`` from the ``ziglang`` Python package (installed with gnclab on
   Windows, and inside the desktop app), so no separate compiler install is
   needed there.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

WINDOWS = sys.platform == "win32"

# Windows (COFF) objects use these helpers for large stack frames. They are
# not libc calls.
WINDOWS_RUNTIME_SYMBOLS = frozenset({"__chkstk_ms", "___chkstk_ms", "__chkstk", "_fltused"})


class CompilerNotFound(RuntimeError):
    """No C compiler was found."""


@dataclass(frozen=True)
class Compiler:
    """A C compiler command, for example ``["gcc"]`` or ``[python, "-m", "ziglang", "cc"]``."""

    cmd: tuple[str, ...]
    name: str

    @property
    def is_zig(self) -> bool:
        return self.name == "zig cc"


def _zig() -> Compiler | None:
    if importlib.util.find_spec("ziglang") is None:
        return None
    return Compiler((sys.executable, "-m", "ziglang", "cc"), "zig cc")


def find_compiler() -> Compiler:
    """Return the C compiler to use (see the module docstring for the order)."""
    env = os.environ.get("GNCLAB_CC", "").strip()
    if env:
        # Windows paths keep their backslashes (posix=False), but then shlex
        # also keeps the quotes around a path with spaces: remove them.
        cmd = tuple(t[1:-1] if len(t) > 1 and t[0] == t[-1] == '"' else t
                    for t in shlex.split(env, posix=not WINDOWS))
        if shutil.which(cmd[0]) is None and not Path(cmd[0]).is_file():
            raise CompilerNotFound(f"GNCLAB_CC is set to {env!r}, but {cmd[0]!r} was not found")
        is_zig = (Path(cmd[0]).stem == "zig" and cmd[1:2] == ("cc",)) or cmd[1:3] == ("-m", "ziglang")
        name = "zig cc" if is_zig else Path(cmd[0]).stem
        return Compiler(cmd, name)
    # On Windows, clang and cc usually target MSVC, whose DLLs export no
    # function without __declspec(dllexport): use MinGW gcc or zig there.
    for exe in (("gcc",) if WINDOWS else ("gcc", "clang", "cc")):
        if shutil.which(exe):
            return Compiler((exe,), exe)
    zig = _zig()
    if zig:
        return zig
    hint = ("pip install ziglang" if WINDOWS else
            "install gcc (Linux: build-essential; macOS: xcode-select --install), "
            "or pip install ziglang")
    raise CompilerNotFound(f"no C compiler found (gcc, clang, cc or zig). Fix: {hint}")


def shared_lib_name(stem: str) -> str:
    """``gnc`` -> ``gnc.dll`` (Windows), ``libgnc.dylib`` (macOS), ``libgnc.so``."""
    if WINDOWS:
        return f"{stem}.dll"
    if sys.platform == "darwin":
        return f"lib{stem}.dylib"
    return f"lib{stem}.so"


def _platform_flags(flags: list[str]) -> list[str]:
    # Windows code is position independent anyway; clang rejects -fPIC there.
    return [f for f in flags if not (WINDOWS and f == "-fPIC")]


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


@dataclass
class Result:
    ok: bool
    log: str
    path: Path | None = None


def compile_object(src: Path, out: Path, flags: list[str], include: Path | None = None,
                   compiler: Compiler | None = None) -> Result:
    """Compile ``src`` into the object file ``out``."""
    cc = compiler or find_compiler()
    inc = [f"-I{include}"] if include else []
    r = _run([*cc.cmd, *_platform_flags(flags), *inc, "-c", str(src), "-o", str(out)])
    return Result(r.returncode == 0, r.stderr.strip(), out if r.returncode == 0 else None)


def link_shared(objs: list[Path], out: Path, compiler: Compiler | None = None) -> Result:
    """Link object files into the shared library ``out`` (with libm where it is separate)."""
    cc = compiler or find_compiler()
    libm = [] if WINDOWS else ["-lm"]
    r = _run([*cc.cmd, "-shared", *map(str, objs), "-o", str(out), *libm])
    return Result(r.returncode == 0, r.stderr.strip(), out if r.returncode == 0 else None)


def build_shared(src: Path, out_dir: Path, flags: list[str] | None = None,
                 include: Path | None = None, compiler: Compiler | None = None) -> Result:
    """Compile and link ``src`` into a shared library in ``out_dir``.

    ``log`` holds the compiler messages (warnings included) of both steps.
    """
    cc = compiler or find_compiler()
    flags = flags if flags is not None else ["-std=c99", "-O2", "-Wall", "-Wextra", "-pedantic",
                                             "-fPIC"]
    src, out_dir = Path(src), Path(out_dir)
    obj = out_dir / (src.stem + ".o")
    r1 = compile_object(src, obj, flags, include or src.parent, cc)
    if not r1.ok:
        return r1
    r2 = link_shared([obj], out_dir / shared_lib_name(src.stem), cc)
    return Result(r2.ok, "\n".join(s for s in (r1.log, r2.log) if s), r2.path)


# ---- symbols of an object file -------------------------------------------

def symbols(obj: Path, src: Path | None = None, flags: list[str] | None = None,
            include: Path | None = None) -> list[tuple[str, str]]:
    """List ``(kind, name)`` of an object file, with the letters of ``nm``.

    ``U`` undefined, ``T``/``t`` code, ``D``/``d`` data, ``B``/``b`` bss,
    ``C`` common, ``R``/``r`` read-only data. Uses ``nm`` where it is on
    ``PATH``. Else it reads COFF objects itself; for other formats it
    compiles ``src`` again with ``zig cc`` as a Windows COFF object.
    """
    obj = Path(obj)
    if shutil.which("nm"):
        if sys.platform == "darwin":
            return macho_nm_symbols(_run(["nm", "-m", str(obj)]).stdout)
        out = _run(["nm", str(obj)]).stdout
        return [(p[-2], p[-1]) for p in (line.split() for line in out.splitlines()) if len(p) >= 2]
    data = obj.read_bytes()
    if is_coff(data):
        return coff_symbols(data)
    zig = _zig()
    if src is None or zig is None:
        raise CompilerNotFound("cannot list the symbols of the object file: 'nm' is not on "
                               "PATH and zig (pip install ziglang) is not installed")
    coff = obj.with_suffix(".coff.o")
    cmd = [*zig.cmd, "-target", "x86_64-windows-gnu",
           *[f for f in (flags or []) if f != "-fPIC"],
           *([f"-I{include}"] if include else []), "-c", str(src), "-o", str(coff)]
    r = _run(cmd)
    if r.returncode != 0:
        raise RuntimeError(f"zig cc could not build the COFF object: {r.stderr.strip()}")
    return coff_symbols(coff.read_bytes())


def macho_nm_symbols(text: str) -> list[tuple[str, str]]:
    """Parse ``nm -m`` output of a Mach-O object (macOS) into ``nm`` letters.

    Mach-O names carry a leading underscore (``_sqrt``); it is removed, so
    names match the C source as on Linux. Plain ``nm`` on macOS prints
    ``s`` for read-only constant sections too, so the section names are
    used instead.
    """
    out: list[tuple[str, str]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("(") and ") " in line:
            line = line.split(" ", 1)[1].strip()  # drop the address column
        if not line.startswith("("):
            continue
        where, _, rest = line[1:].partition(")")
        words = re.sub(r"\([^)]*\)", " ", rest).split()  # drop "(alignment 2^3)" and the like
        if not words:
            continue
        external = "external" in words and "non-external" not in words
        name = next((w for w in words if w not in ("external", "non-external", "[no", "dead",
                                                   "strip]", "weak", "private")), words[-1])
        if name.startswith("_"):
            name = name[1:]
        if where == "undefined":
            kind = "U"
        elif where == "common":
            kind = "C"
        else:
            seg, _, sect = where.partition(",")
            if sect == "__text":
                kind = "t"
            elif sect in ("__bss", "__common"):
                kind = "b"
            elif seg.startswith("__DATA") and sect != "__const" and seg != "__DATA_CONST":
                kind = "d"
            else:
                kind = "r"
            kind = kind.upper() if external else kind
        out.append((kind, name))
    return out


_COFF_MACHINES = {0x14C, 0x8664, 0xAA64, 0x1C4}
_SCN_CNT_CODE = 0x00000020
_SCN_CNT_UNINITIALIZED = 0x00000080
_SCN_MEM_WRITE = 0x80000000
_SYM_EXTERNAL, _SYM_STATIC, _SYM_LABEL = 2, 3, 6


def is_coff(data: bytes) -> bool:
    """True for a COFF object file (what Windows compilers write)."""
    return len(data) >= 20 and struct.unpack_from("<H", data, 0)[0] in _COFF_MACHINES


def coff_symbols(data: bytes) -> list[tuple[str, str]]:
    """Symbols of a COFF object file as ``(kind, name)``, like ``nm`` prints them."""
    _, nsec, _, symptr, nsym, optsize, _ = struct.unpack_from("<HHIIIHH", data, 0)
    sec_flags = []
    for i in range(nsec):
        off = 20 + optsize + 40 * i
        sec_flags.append(struct.unpack_from("<I", data, off + 36)[0])
    strtab = symptr + 18 * nsym

    def name_of(raw: bytes) -> str:
        if raw[:4] == b"\0\0\0\0":
            start = strtab + struct.unpack_from("<I", raw, 4)[0]
            end = data.index(b"\0", start)
            return data[start:end].decode("utf-8", "replace")
        return raw.rstrip(b"\0").decode("utf-8", "replace")

    out: list[tuple[str, str]] = []
    i = 0
    while i < nsym:
        off = symptr + 18 * i
        raw = data[off:off + 8]
        value, secnum, _typ, sclass, naux = struct.unpack_from("<IhHBB", data, off + 8)
        i += 1 + naux
        if sclass not in (_SYM_EXTERNAL, _SYM_STATIC, _SYM_LABEL) or secnum < 0:
            continue
        name = name_of(raw)
        if sclass == _SYM_STATIC and naux > 0 and value == 0:
            continue  # section definition symbol (".text", ".data", ...)
        if secnum == 0:
            if sclass == _SYM_EXTERNAL:
                out.append(("C" if value else "U", name))
            continue
        flags = sec_flags[secnum - 1]
        if flags & _SCN_CNT_CODE:
            kind = "t"
        elif flags & _SCN_CNT_UNINITIALIZED:
            kind = "b"
        elif flags & _SCN_MEM_WRITE:
            kind = "d"
        else:
            kind = "r"
        out.append((kind.upper() if sclass == _SYM_EXTERNAL else kind, name))
    return out
