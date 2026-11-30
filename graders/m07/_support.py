"""Shared grader helpers for Module 7: the workspace proxy and references.

SPOILER WARNING - see graders/README.md.

Independent references: python-control (`control`), scipy (linalg,
integrate, optimize, spatial.transform).
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot


def _guard(name, fn):
    @functools.wraps(fn)
    def call(*args, **kwargs):
        try:
            out = fn(*args, **kwargs)
        except NotImplementedError:
            pytest.fail(f"{name}() is not implemented yet", pytrace=False)
        if type(out).__module__ == _MODNAME[0]:
            return _Guarded(out, name)
        return out
    return call


class _Guarded:
    """Wraps an object returned by the learner (e.g. a PID instance) so that a
    method that still raises NotImplementedError fails cleanly."""

    def __init__(self, obj, name):
        self._obj = obj
        self._name = name

    def __getattr__(self, attr):
        val = getattr(self._obj, attr)
        if callable(val):
            return _guard(f"{self._name}.{attr}", val)
        return val


class _Workspace:
    """Attribute access returns the learner's function, wrapped so that a
    missing implementation fails with a clear message."""

    def __init__(self, module_name: str):
        self._name = module_name
        self._mod = None

    def _module(self):
        if self._mod is None:
            self._mod = importlib.import_module(self._name)
        return self._mod

    def __getattr__(self, attr):
        if attr.startswith("_"):
            raise AttributeError(attr)
        fn = getattr(self._module(), attr, None)
        if fn is None:
            pytest.fail(f"{attr}() is missing in {self._name}", pytrace=False)
        return _guard(attr, fn)


_MODNAME = [os.environ.get("GNCLAB_WS_M07", "workspace.m07_control")]
ws = _Workspace(_MODNAME[0])


# ---- helpers ----------------------------------------------------------------

def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    return a


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)


def fail(msg):
    pytest.fail(msg, pytrace=False)


def rand_quats(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def ref_A_q(q):
    """Passive DCM A(q), scalar-last q (scipy is active, so transpose)."""
    return Rot.from_quat(q).as_matrix().T


def ref_dq(q, q_ref):
    """Error quaternion dq with A(dq) = A(q) A(q_ref)^T, sign continuous with
    q ⊗ q_ref^-1 (computed with scipy)."""
    dq = Rot.from_matrix((ref_A_q(q) @ ref_A_q(q_ref).T).T).as_quat()
    # fix the sign: q ⊗ q_ref^-1 has scalar part q . q_ref
    s4 = float(np.dot(q, q_ref))
    if abs(s4) > 1e-12 and np.sign(dq[3]) != np.sign(s4):
        dq = -dq
    return dq


def tf_eval(numden, s):
    """Evaluate a (num, den) pair at complex points s."""
    num, den = numden
    num = arr(num, name="num").ravel()
    den = arr(den, name="den").ravel()
    return np.polyval(num, s) / np.polyval(den, s)


@pytest.fixture(autouse=True)
def reseed(request):
    """Give every check its own reproducible random numbers, so that one
    check's result never depends on which checks ran before it."""
    import zlib
    if hasattr(request.module, "RNG"):
        request.module.RNG = np.random.default_rng(zlib.crc32(request.node.name.encode()))
