"""Shared grader helpers for Module 4: the workspace proxy and independent references.

SPOILER WARNING - see graders/README.md.

The references here do not use the learner's code:
* gravity: the gradient of the two-body + J2 potential, differentiated by sympy;
* propagation: scipy DOP853 at very tight tolerances;
* elements: a plain rv -> classical-elements conversion written here.
"""

from __future__ import annotations

import functools
import importlib
import os

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import solve_ivp

MU = 3.986004418e14
R_E = 6378137.0
J2 = 1.08262668e-3
OMEGA_E = 7.292115e-5
SUN_RATE = 2 * np.pi / (365.2421897 * 86400.0)
WGS84_F = 1 / 298.257223563

ATMO = np.array([
    [100e3, 5.297e-7, 5.877e3], [110e3, 9.661e-8, 7.263e3], [120e3, 2.438e-8, 9.473e3],
    [130e3, 8.484e-9, 12.636e3], [140e3, 3.845e-9, 16.149e3], [150e3, 2.070e-9, 22.523e3],
    [180e3, 5.464e-10, 29.740e3], [200e3, 2.789e-10, 37.105e3], [250e3, 7.248e-11, 45.546e3],
    [300e3, 2.418e-11, 53.628e3], [350e3, 9.518e-12, 53.298e3], [400e3, 3.725e-12, 58.515e3],
    [450e3, 1.585e-12, 60.828e3], [500e3, 6.967e-13, 63.822e3], [600e3, 1.454e-13, 71.835e3],
    [700e3, 3.614e-14, 88.667e3], [800e3, 1.170e-14, 124.64e3], [900e3, 5.245e-15, 181.05e3],
    [1000e3, 3.019e-15, 268.00e3]])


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


ws = _Workspace(os.environ.get("GNCLAB_WS_M04", "workspace.m04_perturbations"))


# ---- gravity reference: sympy gradient of the potential --------------------

def _build_gravity():
    x, y, z = sp.symbols("x y z", real=True)
    r = sp.sqrt(x ** 2 + y ** 2 + z ** 2)
    U0 = MU / r
    UJ2 = -(MU / r) * J2 * (R_E / r) ** 2 * (3 * (z / r) ** 2 - 1) / 2
    grad0 = [sp.diff(U0, q) for q in (x, y, z)]
    gradJ2 = [sp.diff(UJ2, q) for q in (x, y, z)]
    return (sp.lambdify((x, y, z), grad0, "numpy"), sp.lambdify((x, y, z), gradJ2, "numpy"),
            sp.lambdify((x, y, z), U0 + UJ2, "numpy"), sp.lambdify((x, y, z), UJ2, "numpy"))


_G0, _GJ2, _U, _UJ2 = _build_gravity()


def ref_a0(r):
    return np.array(_G0(*r), dtype=float)


def ref_aJ2(r):
    return np.array(_GJ2(*r), dtype=float)


def ref_UJ2(r):
    return float(_UJ2(*r))


def ref_energy(y):
    y = np.asarray(y, float)
    return 0.5 * y[3:] @ y[3:] - float(_U(*y[:3]))


def ref_rhs(t, y):
    return np.concatenate([y[3:], ref_a0(y[:3]) + ref_aJ2(y[:3])])


def ref_rhs_fast(t, y):
    """Closed form of the same field (checked against ref_rhs in tests/test_m04.py)."""
    x, yy, z = y[:3]
    r2 = x * x + yy * yy + z * z
    r = np.sqrt(r2)
    k = 1.5 * J2 * MU * R_E ** 2 / r ** 5
    s = 5 * z * z / r2
    a = -MU * y[:3] / r ** 3 - k * np.array([x * (1 - s), yy * (1 - s), z * (3 - s)])
    return np.concatenate([y[3:], a])


def ref_propagate(f, y0, t, rtol=1e-13, atol=1e-9):
    sol = solve_ivp(f, (t[0], t[-1]), np.asarray(y0, float), method="DOP853", t_eval=t,
                    rtol=rtol, atol=atol)
    assert sol.success, sol.message
    return sol.y.T


# ---- density and drag reference ---------------------------------------------

def ref_density(h):
    k = 0
    for j in range(len(ATMO)):
        if h >= ATMO[j, 0]:
            k = j
    h0, rho0, H = ATMO[k]
    return rho0 * np.exp(-(h - h0) / H)


def ref_drag(r, v, B, rotating=True):
    r, v = np.asarray(r, float), np.asarray(v, float)
    w = np.array([0.0, 0.0, OMEGA_E if rotating else 0.0])
    vrel = v - np.cross(w, r)
    return -0.5 * ref_density(np.linalg.norm(r) - R_E) / B * np.linalg.norm(vrel) * vrel


# ---- orbital elements (plain numpy) -------------------------------------------

def coe2rv(a, e, i, raan, argp, M):
    E = M
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    p = a * (1 - e * e)
    r = p / (1 + e * np.cos(nu))
    rp = r * np.array([np.cos(nu), np.sin(nu), 0.0])
    vp = np.sqrt(MU / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    cO, sO, ci, si, cw, sw = np.cos(raan), np.sin(raan), np.cos(i), np.sin(i), np.cos(argp), np.sin(argp)
    Q = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci, sO * si],
                  [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci, -cO * si],
                  [sw * si, cw * si, ci]])
    return np.concatenate([Q @ rp, Q @ vp])


def rv2coe(Y):
    """Osculating (a, e, i, raan, argp, M) for an (N, 6) array of states."""
    r, v = Y[:, :3], Y[:, 3:]
    rn = np.linalg.norm(r, axis=1)
    h = np.cross(r, v)
    hn = np.linalg.norm(h, axis=1)
    a = -MU / (2 * ((v ** 2).sum(1) / 2 - MU / rn))
    ev = np.cross(v, h) / MU - r / rn[:, None]
    e = np.linalg.norm(ev, axis=1)
    i = np.arccos(h[:, 2] / hn)
    nvec = np.stack([-h[:, 1], h[:, 0], np.zeros(len(h))], 1)
    raan = np.arctan2(nvec[:, 1], nvec[:, 0])
    argp = np.arctan2((np.cross(nvec, ev) * h).sum(1) / hn, (nvec * ev).sum(1))
    nu = np.arctan2((np.cross(ev, r) * h).sum(1) / hn, (ev * r).sum(1))
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return a, e, i, raan, argp, E - e * np.sin(E)


# ---- helpers ------------------------------------------------------------------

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
        pytest.fail(f"{name} must be a single number, got shape {a.shape}", pytrace=False)
    return float(a.reshape(()))


def fmt(x):
    return np.array2string(np.asarray(x, dtype=float), precision=4, suppress_small=False)


def rand_leo_states(n, rng, hmin=300e3, hmax=2000e3, tail=3000e3):
    out = []
    for _ in range(n):
        a = R_E + rng.uniform(hmin, hmax) + tail * rng.uniform(0, 1) ** 3
        e = rng.uniform(0, 0.2)
        if a * (1 - e) < R_E + hmin:
            e = 0.01
        out.append(coe2rv(a, e, rng.uniform(0, np.pi), rng.uniform(0, 2 * np.pi),
                          rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi)))
    return out


# Real-format TLEs used as test data (checksums valid).
TLE_ISS = ("1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927",
           "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537")
TLE_VANGUARD = ("1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753",
                "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667")
