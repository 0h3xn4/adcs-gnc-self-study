"""Shared grader helpers for M08: the workspace proxy and independent references.

SPOILER WARNING - see graders/README.md.

The references here are numerical integration of the two-body equations
(scipy.integrate.solve_ivp), finite differences and matrix exponentials.
None of them uses the learner's method.
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest
from scipy.integrate import solve_ivp

MU = 3.986004418e14          # m^3/s^2
R_E = 6378137.0              # m
W_E = 7.292115e-5            # rad/s, Earth rotation rate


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


ws = _Workspace(os.environ.get("GNCLAB_WS_M08", "workspace.m08_flightdyn"))


# ---- independent references ----------------------------------------------

def _f2b(_, y, mu=MU):
    r = y[:3]
    return np.concatenate([y[3:6], -mu * r / np.linalg.norm(r) ** 3])


def propagate(r, v, dt, mu=MU, t_eval=None):
    """Two-body propagation by numerical integration (DOP853, tight tolerances)."""
    y0 = np.concatenate([np.asarray(r, float), np.asarray(v, float)])
    if dt == 0 and t_eval is None:
        return y0[:3].copy(), y0[3:].copy()
    sol = solve_ivp(_f2b, (0.0, dt), y0, args=(mu,), rtol=1e-12, atol=1e-9,
                    method="DOP853", t_eval=t_eval)
    if t_eval is not None:
        return sol.y.T
    return sol.y[:3, -1], sol.y[3:, -1]


def elements(r, v, mu=MU):
    """(a, e, i, h_vec) from a state; plain vector algebra."""
    r = np.asarray(r, float)
    v = np.asarray(v, float)
    h = np.cross(r, v)
    e_vec = np.cross(v, h) / mu - r / np.linalg.norm(r)
    energy = v @ v / 2 - mu / np.linalg.norm(r)
    a = -mu / (2 * energy)
    inc = np.arccos(np.clip(h[2] / np.linalg.norm(h), -1, 1))
    return a, np.linalg.norm(e_vec), inc, h


def circular_state(radius, inc, raan, arg, mu=MU):
    """State on a circular orbit: radius (m), inclination, RAAN, argument of latitude (rad)."""
    c, s = np.cos(arg), np.sin(arg)
    p_hat = np.array([c, s, 0.0])
    q_hat = np.array([-s, c, 0.0])

    def rx(a):
        return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])

    def rz(a):
        return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])

    M = rz(raan) @ rx(inc)
    return M @ p_hat * radius, M @ q_hat * np.sqrt(mu / radius)


def site_state(lat, lon, t):
    """Inertial position and velocity of a site on a spherical rotating Earth."""
    th = lon + W_E * t
    r = R_E * np.array([np.cos(lat) * np.cos(th), np.cos(lat) * np.sin(th), np.sin(lat)])
    return r, np.cross([0.0, 0.0, W_E], r)


def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    return a


def num(x, name="result"):
    a = np.asarray(x, dtype=float)
    if a.size != 1:
        pytest.fail(f"{name} must be a scalar, got shape {a.shape}", pytrace=False)
    return float(a.reshape(()))


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)


def fmt_e(x):
    return np.array2string(np.asarray(x, dtype=float), formatter={"float_kind": lambda v: f"{v:.4e}"})
