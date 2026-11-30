"""Grader m09.L3 - Convex powered-descent guidance.  SPOILER WARNING: see graders/README.md."""

import functools

import numpy as np
import pytest
from scipy.linalg import expm

from graders.m09._support import G0, MARS, MARS_GS, arr, fmt, ref_dv, ref_pdg_fuel, ws

N = 40
TF = 45.0
RNG = np.random.default_rng(903)


@functools.lru_cache(maxsize=None)
def _solution(tf=TF):
    sol = ws.solve_pdg(dict(MARS), tf, N)
    if sol is None:
        pytest.fail(f"solve_pdg returned None for a feasible t_f = {tf} s", pytrace=False)
    if not isinstance(sol, dict):
        pytest.fail("solve_pdg must return a dict or None", pytrace=False)
    for key in ("t", "r", "v", "z", "u", "sigma", "fuel"):
        if key not in sol:
            pytest.fail(f"solution dict has no key {key!r}", pytrace=False)
    out = {"t": arr(sol["t"], (N + 1,), "t"), "r": arr(sol["r"], (N + 1, 3), "r"),
           "v": arr(sol["v"], (N + 1, 3), "v"), "z": arr(sol["z"], (N + 1,), "z"),
           "u": arr(sol["u"], (N, 3), "u"), "sigma": arr(sol["sigma"], (N,), "sigma"),
           "fuel": float(sol["fuel"])}
    return out


def test_zoh_discretize():
    """zoh_discretize matches the matrix exponential of the continuous system"""
    for dt in [0.01, 0.7, 1.125, 5.0]:
        out = ws.zoh_discretize(dt)
        if not isinstance(out, (tuple, list)) or len(out) != 2:
            pytest.fail("zoh_discretize must return (A, B)", pytrace=False)
        A, B = arr(out[0], (6, 6), "A"), arr(out[1], (6, 3), "B")
        Ac = np.zeros((9, 9)); Ac[:3, 3:6] = np.eye(3); Ac[3:6, 6:] = np.eye(3)
        E = expm(Ac * dt)
        if not np.allclose(A, E[:6, :6], atol=1e-12):
            pytest.fail(f"dt = {dt}: A is wrong", pytrace=False)
        if not np.allclose(B, E[:6, 6:], atol=1e-12):
            hint = ""
            if np.allclose(B[:3], 0):
                hint = "  The position rows of B are zero (Euler discretisation)."
            pytest.fail(f"dt = {dt}: B is wrong.{hint}", pytrace=False)


def test_terminal_state_and_dynamics():
    """the solution lands at the origin and obeys the discrete dynamics"""
    s = _solution()
    g = np.array(MARS["g"])
    dt = TF / N
    if not np.allclose(s["t"], dt * np.arange(N + 1), atol=1e-9):
        pytest.fail("node times are not 0, dt, ..., t_f", pytrace=False)
    if not (np.allclose(s["r"][0], MARS["r0"], atol=1e-6) and
            np.allclose(s["v"][0], MARS["v0"], atol=1e-6)):
        pytest.fail("the first node is not the initial state", pytrace=False)
    if abs(s["z"][0] - np.log(MARS["m_wet"])) > 1e-6:
        pytest.fail("z[0] is not ln(m_wet)", pytrace=False)
    # grader re-propagation (exact for piecewise-constant acceleration)
    r, v = np.array(MARS["r0"], float), np.array(MARS["v0"], float)
    alpha = 1.0 / (MARS["isp"] * G0)
    z = np.log(MARS["m_wet"])
    for k in range(N):
        w = s["u"][k] + g
        r, v = r + v * dt + 0.5 * w * dt ** 2, v + w * dt
        z = z - alpha * s["sigma"][k] * dt
        if np.linalg.norm(r - s["r"][k + 1]) > 1e-3 or np.linalg.norm(v - s["v"][k + 1]) > 1e-4:
            pytest.fail(f"node {k + 1}: r, v do not follow from u with gravity", pytrace=False)
        if abs(z - s["z"][k + 1]) > 1e-6:
            pytest.fail(f"node {k + 1}: z does not follow dz/dt = -alpha sigma", pytrace=False)
    if np.linalg.norm(r) > 0.05 or np.linalg.norm(v) > 0.01:
        pytest.fail(f"re-propagated final state r = {fmt(r)}, v = {fmt(v)} is not at the "
                    "landing site at rest", pytrace=False)
    if abs(s["fuel"] - (MARS["m_wet"] - np.exp(s["z"][N]))) > 1e-6:
        pytest.fail("'fuel' is not m_wet - exp(z[N])", pytrace=False)


def test_thrust_bounds_and_mass():
    """thrust stays within [T_min, T_max] at every node; mass stays above dry mass"""
    s = _solution()
    T = np.linalg.norm(s["u"], axis=1) * np.exp(s["z"][:N])
    lo, hi = MARS["T_min"] * (1 - 1e-3), MARS["T_max"] * (1 + 1e-3)
    if T.min() < lo:
        k = int(np.argmin(T))
        pytest.fail(f"node {k}: thrust {T[k]:.1f} N is below T_min = {MARS['T_min']} N",
                    pytrace=False)
    if T.max() > hi:
        k = int(np.argmax(T))
        pytest.fail(f"node {k}: thrust {T[k]:.1f} N is above T_max = {MARS['T_max']} N",
                    pytrace=False)
    if np.exp(s["z"][N]) < MARS["m_dry"] - 1e-3:
        pytest.fail("final mass is below the dry mass", pytrace=False)


def test_glide_slope():
    """every node satisfies the glide-slope constraint (steep approach, t_f = 40 s)"""
    sol = ws.solve_pdg(dict(MARS_GS), 40.0, N)
    if sol is None:
        pytest.fail("solve_pdg returned None for a feasible problem", pytrace=False)
    r = arr(sol["r"], (N + 1, 3), "r")
    if np.linalg.norm(r[-1]) > 0.05:
        pytest.fail("the trajectory does not end at the landing site", pytrace=False)
    margin = r[:, 2] - np.tan(np.radians(MARS_GS["glide_slope_deg"])) * np.linalg.norm(r[:, :2], axis=1)
    if margin.min() < -1e-3:
        k = int(np.argmin(margin))
        pytest.fail(f"node {k}: position {fmt(r[k])} is below the glide slope", pytrace=False)


def test_lossless():
    """the relaxation is lossless: |u_k| = sigma_k at every node"""
    s = _solution()
    nu = np.linalg.norm(s["u"], axis=1)
    rel = np.abs(nu - s["sigma"]) / s["sigma"]
    if rel.max() > 1e-3:
        k = int(np.argmax(rel))
        pytest.fail(f"interval {k}: |u| = {nu[k]:.4f}, sigma = {s['sigma'][k]:.4f}",
                    pytrace=False)


def test_fuel_optimal():
    """fuel matches an independent cvxpy solution and beats polynomial guidance"""
    s = _solution()
    ref = ref_pdg_fuel(dict(MARS), TF, N)
    if abs(s["fuel"] - ref) > 2e-3 * ref:
        pytest.fail(f"fuel {s['fuel']:.2f} kg, independent solution {ref:.2f} kg",
                    pytrace=False)
    alpha = 1.0 / (MARS["isp"] * G0)
    dv = ref_dv(MARS["r0"], MARS["v0"], np.zeros(3), np.zeros(3), MARS["g"], TF)
    poly = MARS["m_wet"] * (1 - np.exp(-alpha * dv))
    if s["fuel"] > poly:
        pytest.fail(f"fuel {s['fuel']:.2f} kg is above the polynomial-guidance fuel "
                    f"{poly:.2f} kg for the same t_f", pytrace=False)


def test_infeasible_returns_none():
    """solve_pdg returns None when t_f is too short"""
    out = ws.solve_pdg(dict(MARS), 20.0, N)
    if out is not None:
        pytest.fail("t_f = 20 s cannot meet the thrust bound, but a solution came back",
                    pytrace=False)


def test_tof_search():
    """tof_search returns a fuel-optimal time of flight"""
    lo, hi = 30.0, 90.0
    out = ws.tof_search(dict(MARS), N, lo, hi)
    if not isinstance(out, (tuple, list)) or len(out) != 2:
        pytest.fail("tof_search must return (t_f, solution)", pytrace=False)
    tf = float(out[0])
    if not lo <= tf <= hi or out[1] is None:
        pytest.fail(f"t_f = {tf} is outside [{lo}, {hi}] or has no solution", pytrace=False)
    fuel = ref_pdg_fuel(dict(MARS), tf, N)
    if fuel is None:
        pytest.fail(f"t_f = {tf:.2f} s is infeasible", pytrace=False)
    for t in (tf - 1.5, tf + 1.5):
        f2 = ref_pdg_fuel(dict(MARS), t, N) if lo <= t <= hi else None
        if f2 is not None and f2 < fuel * (1 - 2e-3):
            pytest.fail(f"t_f = {tf:.2f} s gives {fuel:.2f} kg, but t_f = {t:.2f} s gives "
                        f"{f2:.2f} kg", pytrace=False)
