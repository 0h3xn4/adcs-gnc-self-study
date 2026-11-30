"""Shared grader helpers for Module 5: the workspace proxy and small utilities.

SPOILER WARNING - see graders/README.md.
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest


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


ws = _Workspace(os.environ.get("GNCLAB_WS_M05", "workspace.m05_estimation"))


def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != tuple(shape):
        pytest.fail(f"{name} has shape {a.shape}, expected {tuple(shape)}", pytrace=False)
    if not np.all(np.isfinite(a)):
        pytest.fail(f"{name} contains NaN or inf", pytrace=False)
    return a


def pair(result, name):
    """Unpack a function result that must be a 2-tuple."""
    if not isinstance(result, (tuple, list)) or len(result) != 2:
        pytest.fail(f"{name} must return a tuple of 2 items", pytrace=False)
    return result


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)


def rand_spd(n, rng, scale=1.0, cond=50.0):
    """Random symmetric positive definite matrix with a given condition number."""
    Qm, _ = np.linalg.qr(rng.normal(size=(n, n)))
    ev = scale * np.geomspace(1.0, 1.0 / cond, n)
    return (Qm * ev) @ Qm.T


def relerr(a, b):
    return np.abs(np.asarray(a) - np.asarray(b)).max() / max(np.abs(np.asarray(b)).max(), 1e-300)
