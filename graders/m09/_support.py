"""Shared grader helpers for Module 9: the workspace proxy and references.

SPOILER WARNING - see graders/README.md.
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp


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


ws = _Workspace(os.environ.get("GNCLAB_WS_M09", "workspace.m09_guidance"))
G0 = 9.80665


def arr(x, shape=None, name="result"):
    """Convert a return value to a float array and check its shape."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        pytest.fail(f"{name} is not numeric: {x!r}", pytrace=False)
    if shape is not None and a.shape != shape:
        pytest.fail(f"{name} has shape {a.shape}, expected {shape}", pytrace=False)
    if not np.all(np.isfinite(a)):
        pytest.fail(f"{name} contains nan or inf", pytrace=False)
    return a


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=True)


# ---- Lesson 1: ascent ----------------------------------------------------

def thrust_acc(F, m0, isp):
    """Constant thrust F, mass flow F / (isp g0): a(t) = F / m(t)."""
    mdot = F / (isp * G0)
    return lambda t: F / (m0 - mdot * t)


def ref_cartesian_fly(theta_fn, t_f, a_thrust, g, x0):
    """Integrate [x, h, vx, vh] with thrust at pitch theta_fn(t) (scipy)."""
    def f(t, y):
        th = theta_fn(t)
        a = a_thrust(t)
        return [y[2], y[3], a * np.cos(th), a * np.sin(th) - g]
    sol = solve_ivp(f, (0.0, t_f), np.asarray(x0, float), method="DOP853",
                    rtol=1e-11, atol=1e-9)
    return sol.y[:, -1]


# ---- Lesson 2: polynomial descent ----------------------------------------

def ref_cubic_accel(r0, v0, r_f, v_f, g, t_f, t):
    """Thrust acceleration of the cubic position polynomial that meets the
    four boundary conditions (Hermite interpolation), minus gravity."""
    r0, v0, r_f, v_f, g = (np.asarray(a, float) for a in (r0, v0, r_f, v_f, g))
    M = np.array([[t_f ** 2, t_f ** 3], [2 * t_f, 3 * t_f ** 2]])
    rhs = np.vstack([r_f - r0 - v0 * t_f, v_f - v0])
    c = np.linalg.solve(M, rhs)                 # rows: c2, c3
    t = np.atleast_1d(np.asarray(t, float))[:, None]
    return 2 * c[0] + 6 * c[1] * t - g


def ref_dv(r0, v0, r_f, v_f, g, t_f):
    f = lambda s: np.linalg.norm(ref_cubic_accel(r0, v0, r_f, v_f, g, t_f, [s])[0])
    return quad(f, 0.0, t_f, epsabs=1e-12, epsrel=1e-11, limit=200)[0]


def fast_dv(r0, v0, r_f, v_f, g, t_f, n=2001):
    """Composite Simpson estimate of the delta-v (for grid searches only)."""
    t = np.linspace(0.0, t_f, n)
    y = np.linalg.norm(ref_cubic_accel(r0, v0, r_f, v_f, g, t_f, t), axis=1)
    h = t_f / (n - 1)
    return float(h / 3 * (y[0] + y[-1] + 4 * y[1:-1:2].sum() + 2 * y[2:-1:2].sum()))


def ref_peak(r0, v0, r_f, v_f, g, t_f):
    u = ref_cubic_accel(r0, v0, r_f, v_f, g, t_f, [0.0, t_f])
    return float(np.linalg.norm(u, axis=1).max())


# ---- Lesson 3: convex descent --------------------------------------------

MARS = dict(g=[0.0, 0.0, -3.7114], m_wet=1905.0, m_dry=1505.0, isp=225.0, g0=G0,
            T_min=4972.0, T_max=13258.0, r0=[2000.0, 500.0, 1500.0],
            v0=[-75.0, 40.0, -10.0], glide_slope_deg=30.0)
# a steeper approach where the glide slope is active at interior nodes
MARS_GS = dict(MARS, v0=[-60.0, 20.0, -60.0], glide_slope_deg=33.0)


def ref_pdg_fuel(P, t_f, N):
    """Independent cvxpy formulation (vectorised), returns fuel or None."""
    import cvxpy as cp
    g = np.asarray(P["g"], float)
    alpha = 1.0 / (P["isp"] * P.get("g0", G0))
    dt = t_f / N
    tk = dt * np.arange(N)
    if P["m_wet"] - alpha * P["T_max"] * t_f <= 0:
        return None
    z0 = np.log(P["m_wet"] - alpha * P["T_max"] * tk)
    r = cp.Variable((N + 1, 3)); v = cp.Variable((N + 1, 3))
    z = cp.Variable(N + 1); u = cp.Variable((N, 3)); s = cp.Variable(N)
    dz = z[:N] - z0
    mu1 = P["T_min"] * np.exp(-z0); mu2 = P["T_max"] * np.exp(-z0)
    w = u + np.tile(g, (N, 1))
    cons = [r[0] == P["r0"], v[0] == P["v0"], z[0] == np.log(P["m_wet"]),
            r[N] == 0, v[N] == 0, z[N] >= np.log(P["m_dry"]),
            v[1:] == v[:N] + dt * w,
            r[1:] == r[:N] + dt * v[:N] + 0.5 * dt ** 2 * w,
            z[1:] == z[:N] - alpha * dt * s,
            cp.norm(u, axis=1) <= s,
            s >= cp.multiply(mu1, 1 - dz + cp.square(dz) / 2),
            s <= cp.multiply(mu2, 1 - dz), dz >= 0,
            np.tan(np.radians(P["glide_slope_deg"])) * cp.norm(r[:, :2], axis=1) <= r[:, 2]]
    prob = cp.Problem(cp.Minimize(cp.sum(s)), cons)
    try:
        prob.solve(solver=cp.CLARABEL)
    except cp.SolverError:
        return None
    if prob.status not in ("optimal", "optimal_inaccurate") or z.value is None:
        return None
    return float(P["m_wet"] - np.exp(z.value[N]))
