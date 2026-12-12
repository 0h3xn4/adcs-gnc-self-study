"""Helpers that every module's grader uses: the workspace proxy, arr, fmt.

SPOILER WARNING - see graders/README.md.
"""

from __future__ import annotations

import functools
import importlib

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
