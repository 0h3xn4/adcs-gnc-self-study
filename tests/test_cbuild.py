"""Self-tests of gnclab.cbuild: the C build of Module 10 on Linux, macOS and Windows.

The C files here are small test programs, not Module 10 solutions: they
check that the build works and that the symbol check sees what it must
see (libc calls, writable global and static data).
"""

import ctypes
import importlib
import shutil
import sys
from pathlib import Path

import pytest

from gnclab import cbuild

STUBS = Path(importlib.import_module("gnclab.stubs").__file__).parent / "m10_c"
FLAGS = ["-std=c99", "-O2", "-Wall", "-Wextra", "-pedantic", "-ffp-contract=off",
         "-fno-stack-protector", "-fPIC"]
DATA_KINDS = "BbDdCGgSs"

CLEAN = """\
#include <math.h>
static const double K[3] = {1.0, 2.0, 3.0};
double f(double x) { return sqrt(x) + K[(int)x % 3]; }
"""

BAD = """\
#include <stdio.h>
int counter;
static double last = 1.0;
int h(int k) {
    static int calls;
    calls += k;
    counter++;
    last *= 2.0;
    printf("%d %f", calls, last);
    return calls;
}
"""

HAS_ZIG = importlib.util.find_spec("ziglang") is not None


def _data(syms):
    return {name for kind, name in syms if kind in DATA_KINDS and not name.startswith(".")}


def _undefined(syms):
    return {name for kind, name in syms if kind == "U"}


def _write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_a_compiler_is_found():
    """Every supported platform has a compiler: gcc/clang, or zig on Windows."""
    cc = cbuild.find_compiler()
    assert cc.cmd


def test_windows_installs_zig():
    if sys.platform != "win32":
        pytest.skip("Windows only")
    assert HAS_ZIG, "ziglang must be installed with gnclab on Windows"


def test_gnclab_cc_overrides(monkeypatch):
    monkeypatch.setenv("GNCLAB_CC", sys.executable)
    assert cbuild.find_compiler().cmd == (sys.executable,)
    monkeypatch.setenv("GNCLAB_CC", "no-such-compiler-xyz")
    with pytest.raises(cbuild.CompilerNotFound, match="GNCLAB_CC"):
        cbuild.find_compiler()


def test_gnclab_cc_with_a_quoted_path(monkeypatch):
    """A quoted interpreter path (spaces, Windows backslashes) plus arguments."""
    monkeypatch.setenv("GNCLAB_CC", f'"{sys.executable}" -m ziglang cc')
    cc = cbuild.find_compiler()
    assert cc.cmd == (sys.executable, "-m", "ziglang", "cc") and cc.is_zig


def test_no_compiler_names_the_fix(monkeypatch):
    monkeypatch.delenv("GNCLAB_CC", raising=False)
    monkeypatch.setattr(cbuild.shutil, "which", lambda exe: None)
    monkeypatch.setattr(cbuild, "_zig", lambda: None)
    with pytest.raises(cbuild.CompilerNotFound, match="ziglang"):
        cbuild.find_compiler()


def test_shared_lib_name():
    name = cbuild.shared_lib_name("gnc")
    assert name == {"win32": "gnc.dll", "darwin": "libgnc.dylib"}.get(sys.platform, "libgnc.so")


def test_stub_builds_and_loads(tmp_path):
    """The pristine Module 10 stub builds without warnings and answers 'not implemented'."""
    shutil.copy(STUBS / "gnc.c", tmp_path / "gnc.c")
    shutil.copy(STUBS / "gnc.h", tmp_path / "gnc.h")
    r = cbuild.build_shared(tmp_path / "gnc.c", tmp_path, FLAGS)
    assert r.ok, r.log
    assert "warning" not in r.log, r.log
    lib = ctypes.CDLL(str(r.path))
    d4 = ctypes.c_double * 4
    lib.gnc_quat_mult.argtypes = [d4, d4, d4]
    assert lib.gnc_quat_mult(d4(0, 0, 0, 1), d4(0, 0, 0, 1), d4()) == -99


@pytest.mark.skipif(not HAS_ZIG, reason="needs zig (pip install ziglang)")
def test_stub_builds_and_loads_with_zig(tmp_path):
    """zig cc (the compiler of the Windows install and the desktop app) builds a loadable library."""
    shutil.copy(STUBS / "gnc.c", tmp_path / "gnc.c")
    shutil.copy(STUBS / "gnc.h", tmp_path / "gnc.h")
    r = cbuild.build_shared(tmp_path / "gnc.c", tmp_path, FLAGS, compiler=cbuild._zig())
    assert r.ok, r.log
    assert "warning" not in r.log, r.log
    lib = ctypes.CDLL(str(r.path))
    d4 = ctypes.c_double * 4
    lib.gnc_quat_mult.argtypes = [d4, d4, d4]
    assert lib.gnc_quat_mult(d4(0, 0, 0, 1), d4(0, 0, 0, 1), d4()) == -99


def test_compile_error_is_reported(tmp_path):
    src = _write(tmp_path, "broken.c", "int f(void) { return }\n")
    r = cbuild.build_shared(src, tmp_path, FLAGS)
    assert not r.ok and r.path is None
    assert "error" in r.log.lower()


def _objects(tmp_path):
    out = {}
    for name, text in (("clean", CLEAN), ("bad", BAD)):
        src = _write(tmp_path, f"{name}.c", text)
        r = cbuild.compile_object(src, tmp_path / f"{name}.o", FLAGS, tmp_path)
        assert r.ok, r.log
        out[name] = (src, r.path)
    return out


def _check_rules(clean, bad):
    assert not _data(clean), clean
    assert _undefined(clean) <= {"sqrt"} | cbuild.WINDOWS_RUNTIME_SYMBOLS, clean
    assert {"counter", "last"} <= _data(bad), bad
    assert any("calls" in name for name in _data(bad)), bad
    assert _undefined(bad) - {"sqrt"}, "the printf call must show as an undefined symbol"
    assert "h" in {name for kind, name in bad if kind == "T"}, bad


def test_symbols_with_this_platforms_tools(tmp_path):
    """nm (Linux, macOS) or the COFF reader (Windows with zig) sees the rule breaks."""
    objs = _objects(tmp_path)
    syms = {k: cbuild.symbols(obj, src=src, flags=FLAGS, include=tmp_path)
            for k, (src, obj) in objs.items()}
    _check_rules(syms["clean"], syms["bad"])


@pytest.mark.skipif(not HAS_ZIG, reason="needs zig (pip install ziglang)")
def test_symbols_without_nm(tmp_path, monkeypatch):
    """Without nm (macOS without Xcode tools), zig builds a COFF object for the check."""
    objs = _objects(tmp_path)
    real_which = shutil.which
    monkeypatch.setattr(cbuild.shutil, "which", lambda exe: None if exe == "nm" else real_which(exe))
    syms = {k: cbuild.symbols(obj, src=src, flags=FLAGS, include=tmp_path)
            for k, (src, obj) in objs.items()}
    _check_rules(syms["clean"], syms["bad"])


@pytest.mark.skipif(not HAS_ZIG, reason="needs zig (pip install ziglang)")
def test_coff_reader_matches_the_rules(tmp_path):
    zig = cbuild._zig()
    syms = {}
    for name, text in (("clean", CLEAN), ("bad", BAD)):
        src = _write(tmp_path, f"{name}.c", text)
        obj = tmp_path / f"{name}.obj"
        r = cbuild.compile_object(src, obj, ["-target", "x86_64-windows-gnu", *FLAGS[:-1]],
                                  tmp_path, zig)
        assert r.ok, r.log
        data = obj.read_bytes()
        assert cbuild.is_coff(data)
        syms[name] = cbuild.coff_symbols(data)
    _check_rules(syms["clean"], syms["bad"])


def test_macho_nm_output_is_parsed():
    text = """\
                 (undefined) external _sqrt
0000000000000000 (__TEXT,__text) external _gnc_quat_mult
0000000000000040 (__TEXT,__text) non-external _helper
0000000000000080 (__TEXT,__const) non-external _K
0000000000000100 (__TEXT,__literal8) non-external ltmp1
0000000000000108 (__DATA,__data) external _counter
0000000000000110 (__DATA,__bss) non-external _h.calls
0000000000000118 (__DATA,__const) non-external _table
                 (common) external _shared
0000000000000004 (common) (alignment 2^2) external _counter2
"""
    syms = cbuild.macho_nm_symbols(text)
    assert ("U", "sqrt") in syms and ("T", "gnc_quat_mult") in syms and ("t", "helper") in syms
    assert _data(syms) == {"counter", "h.calls", "shared", "counter2"}


def test_is_coff_rejects_other_formats():
    assert not cbuild.is_coff(b"\x7fELF" + b"\0" * 60)
    assert not cbuild.is_coff(b"\xcf\xfa\xed\xfe" + b"\0" * 60)
