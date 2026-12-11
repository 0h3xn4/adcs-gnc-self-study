"""The pristine stubs in gnclab/stubs/ (AUD-27).

The tool tests and the e2e run use these copies, not workspace/, so CI stays
green when the learner solves lessons in workspace/. These tests keep the two
copies in step without reading the learner's function bodies.
"""

from __future__ import annotations

import ast
import importlib
import inspect
import re
from pathlib import Path

import pytest

from gnclab.paths import repo_root

STUBS = Path(importlib.import_module("gnclab.stubs").__file__).parent
WORKSPACE = repo_root() / "workspace"
MODULES = sorted(p.stem for p in STUBS.glob("m*.py"))
# Functions the course gives to the learner, implemented in the stub.
GIVEN = {"m10_sixdof": {"default_params", "default_scenario"}}


def _graded_names(module: str) -> set[str]:
    """Every ws.<name>( that the graders of this module call."""
    folder = repo_root() / "graders" / module[:3]
    names: set[str] = set()
    for path in folder.glob("*.py"):
        names |= set(re.findall(r"\bws\.(\w+)\(", path.read_text(encoding="utf-8")))
    return names


def _signatures(path: Path) -> dict[str, str]:
    """Top-level functions and classes with their argument lists, from the source."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[node.name] = ast.dump(node.args)
        elif isinstance(node, ast.ClassDef):
            out[node.name] = "class"
    return out


def test_stub_set_matches_workspace():
    assert len(MODULES) == 10
    assert MODULES == sorted(p.stem for p in WORKSPACE.glob("m*.py"))
    assert sorted(p.name for p in (STUBS / "m10_c").iterdir() if p.suffix in (".c", ".h")) == [
        "gnc.c", "gnc.h"]


@pytest.mark.parametrize("module", MODULES)
def test_workspace_keeps_the_stub_signatures(module):
    """Every function of the pristine stub exists in workspace/ with the same
    arguments. (The learner may add helpers; the graders call these.)"""
    stub = _signatures(STUBS / f"{module}.py")
    ws = _signatures(WORKSPACE / f"{module}.py")
    missing = sorted(set(stub) - set(ws))
    assert not missing, f"workspace/{module}.py lacks {missing}: update gnclab/stubs or workspace"
    changed = sorted(n for n in stub if stub[n] != ws[n])
    assert not changed, f"arguments differ between gnclab/stubs and workspace/{module}.py: {changed}"


@pytest.mark.parametrize("module", MODULES)
def test_every_graded_function_is_a_stub(module):
    """Every function that a grader calls exists in the pristine stub and is
    not implemented there (raise NotImplementedError)."""
    mod = importlib.import_module(f"gnclab.stubs.{module}")
    names = _graded_names(module)
    assert names, f"no grader calls found for {module}"
    for name in sorted(names - GIVEN.get(module, set())):
        fn = getattr(mod, name, None)
        assert callable(fn), f"{module}.{name} missing from the stub"
        if inspect.isfunction(fn) and fn.__module__ == mod.__name__:
            assert "raise NotImplementedError" in inspect.getsource(fn), f"{module}.{name} is implemented"


def test_contract_header_is_the_same_everywhere():
    """The C contract header is fixed: stub, workspace and grader copies agree."""
    stub = (STUBS / "m10_c" / "gnc.h").read_text(encoding="utf-8")
    assert stub == (WORKSPACE / "m10_c" / "gnc.h").read_text(encoding="utf-8")
    assert stub == (repo_root() / "graders" / "m10" / "gnc.h").read_text(encoding="utf-8")
