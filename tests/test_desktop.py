"""Self-tests of the desktop app's build files (desktop/). The app itself is
built and run by .github/workflows/desktop.yml."""

import importlib.util
import json
import re
from pathlib import Path

import gnclab
from gnclab.paths import repo_root

DESKTOP = repo_root() / "desktop"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, DESKTOP / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_app_version_is_the_course_version():
    assert _module("build_bundle").version() == gnclab.__version__


def test_bundle_pins_zig_from_the_constraints():
    text = (repo_root() / "constraints.txt").read_text(encoding="utf-8")
    pin = re.search(r"^ziglang==(\S+)", text, re.M).group(1)
    assert _module("build_bundle").pinned("ziglang") == pin


def test_drop_tk_removes_tcl_tk_only(tmp_path):
    keep = ["bin/python3", "lib/libpython3.12.so", "lib/python3.12/json/__init__.py",
            "lib/python3.12/lib-dynload/_ssl.cpython-312-x86_64-linux-gnu.so",
            "lib/python3.12/site-packages/matplotlib/__init__.py"]
    drop = ["lib/libtcl9.0.so", "lib/libtcl9tk9.0.so", "lib/tcl9.0/init.tcl", "lib/tk9.0/tk.tcl",
            "lib/itcl4.3.5/libtcl9itcl4.3.5.so", "lib/thread3.0.4/libtcl9thread3.0.4.so",
            "lib/python3.12/lib-dynload/_tkinter.cpython-312-x86_64-linux-gnu.so",
            "lib/python3.12/tkinter/__init__.py", "lib/python3.12/idlelib/idle.py",
            "lib/python3.12/turtle.py"]
    for f in keep + drop:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("x")
    _module("build_bundle").drop_tk(tmp_path)
    assert all((tmp_path / f).exists() for f in keep)
    assert not any((tmp_path / f).exists() for f in drop)


def test_tauri_config():
    conf = json.loads((DESKTOP / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    assert conf["bundle"]["resources"] == {"resources/python/": "python/", "resources/course/": "course/"}
    assert (DESKTOP / "src-tauri" / conf["build"]["frontendDist"] / "index.html").is_file()
    assert conf["app"]["security"]["csp"], "the start page needs a content security policy"
    assert conf["bundle"]["windows"]["nsis"]["installMode"] == "currentUser"  # no admin rights
    for icon in conf["bundle"]["icon"]:
        assert (DESKTOP / "src-tauri" / icon).is_file(), icon


def test_course_pages_get_no_tauri_api():
    """Only the bundled start page may use Tauri, and only its events: the
    pages from the local Python server (remote URLs) get no capability."""
    cap = json.loads((DESKTOP / "src-tauri" / "capabilities" / "default.json").read_text(encoding="utf-8"))
    assert "remote" not in cap
    assert cap["permissions"] == ["core:event:default"]


def test_server_listens_on_localhost_only():
    main = (DESKTOP / "src-tauri" / "src" / "main.rs").read_text(encoding="utf-8")
    assert "\"--token\"" in main and "random_token()" in main
    assert "0.0.0.0" not in main
