"""Shared grader helpers for Module 3: the workspace proxy and independent references.

SPOILER WARNING - see graders/README.md.

The references here are built from scipy (solve_ivp, brentq, Rotation),
Python's datetime calendar and the published IAU-82 GMST polynomial. They
do not use the learner's code.
"""

from __future__ import annotations

import contextlib
import functools
import importlib
import os
import signal
import threading

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot

MU = 3.986004418e14
RE = 6378137.0
TWO_PI = 2.0 * np.pi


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


ws = _Workspace(os.environ.get("GNCLAB_WS_M03", "workspace.m03_orbits"))


@contextlib.contextmanager
def time_limit(seconds: float, what: str):
    """Fail (instead of hanging) if the block runs longer than `seconds`.

    Uses SIGALRM where available (Linux, macOS, main thread); elsewhere it
    is a no-op.
    """
    usable = hasattr(signal, "SIGALRM") and threading.current_thread() is threading.main_thread()
    if not usable:
        yield
        return

    def _handler(signum, frame):  # noqa: ARG001
        raise TimeoutError

    old = signal.signal(signal.SIGALRM, _handler)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    except TimeoutError:
        pytest.fail(f"{what} did not finish within {seconds:.0f} s (endless loop?)", pytrace=False)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


# ---- small helpers ---------------------------------------------------------


def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    return a


def scalar(x, name="result"):
    a = arr(x, name=name)
    if a.size != 1:
        pytest.fail(f"{name} should be a single number, got shape {a.shape}", pytrace=False)
    return float(a.reshape(()))


def pair(x, name="result"):
    """A function that returns (r, v)."""
    try:
        r, v = x
    except (TypeError, ValueError):
        pytest.fail(f"{name} must return a pair (r, v)", pytrace=False)
    return arr(r, (3,), f"{name} r"), arr(v, (3,), f"{name} v")


def fmt(x, precision=4):
    return np.array2string(np.asarray(x, dtype=float), precision=precision)


def angdiff(a, b):
    """Smallest signed difference a - b, wrapped to (-pi, pi]."""
    return (a - b + np.pi) % TWO_PI - np.pi


def rel(a, b):
    return np.linalg.norm(np.asarray(a) - np.asarray(b)) / np.linalg.norm(b)


# ---- independent references ------------------------------------------------


def ref_A_elem(axis: int, angle: float) -> np.ndarray:
    """Passive elementary rotation (scipy is active, hence the transpose)."""
    return Rot.from_rotvec(angle * np.eye(3)[axis]).as_matrix().T


def ref_A_pn(raan, i, argp):
    return ref_A_elem(2, argp) @ ref_A_elem(0, i) @ ref_A_elem(2, raan)


def ref_coe2rv(a, e, i, raan, argp, nu, mu=MU):
    """Perifocal conic formulas, rotated with scipy."""
    p = a * (1.0 - e * e)
    r_p = p / (1.0 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0.0])
    v_p = np.sqrt(mu / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    A = ref_A_pn(raan, i, argp)
    return A.T @ r_p, A.T @ v_p


def _rhs(t, y):
    r = y[:3]
    return np.concatenate([y[3:], -r / np.linalg.norm(r) ** 3])


def ref_propagate(r0, v0, dt, mu=MU, rtol=1e-13):
    """High-accuracy solve_ivp (DOP853) in canonical units."""
    du = np.linalg.norm(r0)
    tu = np.sqrt(du ** 3 / mu)
    y0 = np.concatenate([np.asarray(r0) / du, np.asarray(v0) / (du / tu)])
    if dt == 0:
        return np.array(r0, float), np.array(v0, float)
    sol = solve_ivp(_rhs, (0.0, dt / tu), y0, method="DOP853", rtol=rtol, atol=rtol)
    y = sol.y[:, -1]
    return y[:3] * du, y[3:] * du / tu


def rand_elements(rng, e_range=(0.0, 0.9), rp_min=6.6e6, rp_max=2.5e7):
    """Random elliptic elements [a, e, i, raan, argp, nu] with periapsis in [rp_min, rp_max]."""
    e = rng.uniform(*e_range)
    a = rng.uniform(rp_min, rp_max) / (1.0 - e)
    return (a, e, rng.uniform(0.05, np.pi - 0.05), rng.uniform(0, TWO_PI),
            rng.uniform(0, TWO_PI), rng.uniform(0, TWO_PI))
