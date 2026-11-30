"""Shared grader helpers for Module 6: the workspace proxy and references.

SPOILER WARNING - see graders/README.md.

The references here use scipy (Rotation is ACTIVE: the passive M&C matrix is
the transpose of Rotation.as_matrix()), finite differences and closed-form
Gaussian moments. They never call learner code.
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


ws = _Workspace(os.environ.get("GNCLAB_WS_M06", "workspace.m06_nav"))


# ---- attitude references (scipy, converted to passive M&C) ----------------

def ref_A_q(q):
    """Passive attitude matrix of a scalar-last M&C quaternion."""
    return Rot.from_quat(q).as_matrix().T


def ref_q_A(A):
    return Rot.from_matrix(np.asarray(A).T).as_quat()


def ref_dq_rotvec(v):
    """Quaternion of the small body-frame rotation v: A(dq) = exp(-[v x])."""
    return Rot.from_rotvec(np.asarray(v, float)).as_quat()


def ref_compose(q, p):
    """Quaternion of A(q) A(p) (M&C order), built from DCMs."""
    return ref_q_A(ref_A_q(q) @ ref_A_q(p))


def body_error(q_true, q_est):
    """Rotation vector dtheta (body) with A(q_true) = exp(-[dtheta x]) A(q_est)."""
    C = ref_A_q(q_true) @ ref_A_q(q_est).T          # passive A(dq)
    return Rot.from_matrix(C.T).as_rotvec()          # active form -> rotation vector


def skew(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def rand_quats(n, rng):
    q = rng.normal(size=(n, 4))
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def rand_units(n, rng):
    e = rng.normal(size=(n, 3))
    return e / np.linalg.norm(e, axis=1, keepdims=True)


def rand_spd(n, rng, scale=1.0):
    M = rng.normal(size=(n, n))
    return scale * (M @ M.T + n * np.eye(n))


# ---- small helpers ----------------------------------------------------------

def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    if not np.all(np.isfinite(a)):
        pytest.fail(f"{name} contains NaN or inf", pytrace=False)
    return a


def pair(x, shapes, name):
    """Unpack a returned tuple of arrays and check every shape."""
    if not isinstance(x, (tuple, list)) or len(x) != len(shapes):
        pytest.fail(f"{name} must return a tuple of {len(shapes)} items", pytrace=False)
    return [arr(v, s, f"{name}[{i}]") for i, (v, s) in enumerate(zip(x, shapes))]


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)


def wrap(a):
    return (np.asarray(a) + np.pi) % (2 * np.pi) - np.pi
