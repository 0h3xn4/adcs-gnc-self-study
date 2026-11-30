"""Shared grader helpers: the workspace proxy and the scipy reference.

SPOILER WARNING - see graders/README.md.
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot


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

        @functools.wraps(fn)
        def call(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except NotImplementedError:
                pytest.fail(f"{attr}() is not implemented yet", pytrace=False)

        return call


ws = _Workspace(os.environ.get("GNCLAB_WS_M01", "workspace.m01_attitude"))

# ---- independent reference (scipy uses ACTIVE matrices, scalar-last q) ----


def ref_A_q(q):
    return Rot.from_quat(q).as_matrix().T


def ref_A_rotvec(v):
    return Rot.from_rotvec(v).as_matrix().T


def ref_A_321(psi, theta, phi):
    return Rot.from_euler("ZYX", [psi, theta, phi]).as_matrix().T


def ref_q_A(A):
    return Rot.from_matrix(np.asarray(A).T).as_quat()


def rand_quats(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def rand_axes(n, rng):
    e = rng.normal(size=(n, 3))
    return e / np.linalg.norm(e, axis=1, keepdims=True)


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
