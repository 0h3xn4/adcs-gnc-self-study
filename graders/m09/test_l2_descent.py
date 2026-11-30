"""Grader m09.L2 - Polynomial powered descent.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

from graders.m09._support import (arr, fmt, fast_dv, ref_cubic_accel, ref_dv, ref_peak, ws)

RNG = np.random.default_rng(902)
G = np.array([0.0, 0.0, -1.62])
R0 = np.array([2000.0, -500.0, 1500.0])
V0 = np.array([-40.0, 10.0, -30.0])
RF = np.zeros(3)
VF = np.array([0.0, 0.0, -0.5])


def _rand_case():
    r = RNG.uniform(-3000, 3000, 3); r[2] = RNG.uniform(100, 3000)
    v = RNG.uniform(-80, 80, 3)
    rf = RNG.uniform(-50, 50, 3); rf[2] = RNG.uniform(0, 30)
    vf = RNG.uniform(-2, 2, 3)
    g = np.array([0.0, 0.0, -RNG.uniform(1, 10)])
    return r, v, rf, vf, g, RNG.uniform(10, 200)


def test_zem_zev():
    """zem_zev matches a ballistic propagation to t_go"""
    for _ in range(100):
        r, v, rf, vf, g, tgo = _rand_case()
        out = ws.zem_zev(r, v, rf, vf, g, tgo)
        if not isinstance(out, (tuple, list)) or len(out) != 2:
            pytest.fail("zem_zev must return (ZEM, ZEV)", pytrace=False)
        zem, zev = arr(out[0], (3,), "ZEM"), arr(out[1], (3,), "ZEV")
        y = solve_ivp(lambda t, s: np.r_[s[3:], g], (0, tgo), np.r_[r, v],
                      rtol=1e-12, atol=1e-9).y[:, -1]
        if not np.allclose(zem, rf - y[:3], atol=1e-5, rtol=1e-9):
            hint = ""
            if np.allclose(zem, y[:3] - rf, atol=1e-5, rtol=1e-9):
                hint = "  The sign is reversed: ZEM is target minus predicted."
            elif np.allclose(zem, rf - (r + v * tgo), atol=1e-5):
                hint = "  Gravity is missing from the prediction."
            pytest.fail(f"ZEM: expected {fmt(rf - y[:3])}, got {fmt(zem)}.{hint}",
                        pytrace=False)
        if not np.allclose(zev, vf - y[3:], atol=1e-7, rtol=1e-9):
            pytest.fail(f"ZEV: expected {fmt(vf - y[3:])}, got {fmt(zev)}", pytrace=False)


def test_e_guidance_accel():
    """e_guidance_accel matches the minimum-energy reference command"""
    for _ in range(200):
        r, v, rf, vf, g, tgo = _rand_case()
        got = arr(ws.e_guidance_accel(r, v, rf, vf, g, tgo), (3,), "e_guidance_accel")
        exp = ref_cubic_accel(r, v, rf, vf, g, tgo, [0.0])[0]
        if not np.allclose(got, exp, rtol=1e-9, atol=1e-9):
            hint = ""
            if np.allclose(got, exp + g, rtol=1e-9, atol=1e-9):
                hint = "  The command contains gravity; it must be the thrust acceleration only."
            elif np.allclose(got, exp - 2 * g, rtol=1e-9, atol=1e-9):
                hint = "  The gravity sign is reversed."
            pytest.fail(f"t_go = {tgo:.1f} s: expected {fmt(exp)}, got {fmt(got)}.{hint}",
                        pytrace=False)


def _closed_loop(tf, dt):
    """Grader simulation: zero-order hold on the command, exact kinematics."""
    r, v = R0.copy(), V0.copy()
    n = int(round(tf / dt))
    for k in range(n):
        u = arr(ws.e_guidance_accel(r, v, RF, VF, G, tf - k * dt), (3,), "e_guidance_accel")
        w = u + G
        r, v = r + v * dt + 0.5 * w * dt ** 2, v + w * dt
    return r, v


def test_closed_loop_landing():
    """closed-loop descent with your law lands on target (lunar case, 10 Hz)"""
    r, v = _closed_loop(75.0, 0.1)
    dr, dv = np.linalg.norm(r - RF), np.linalg.norm(v - VF)
    if dr > 0.1 or dv > 0.05:
        pytest.fail(f"terminal errors: |dr| = {dr:.3f} m, |dv| = {dv:.3f} m/s", pytrace=False)


def test_feedback_consistency():
    """your law, evaluated along the optimal path, reproduces the open-loop profile"""
    tf = 75.0
    r0, v0, g = R0, V0, G
    M = np.array([[tf ** 2, tf ** 3], [2 * tf, 3 * tf ** 2]])
    c = np.linalg.solve(M, np.vstack([RF - r0 - v0 * tf, VF - v0]))
    for t in np.linspace(0, tf - 1.0, 40):
        r = r0 + v0 * t + c[0] * t ** 2 + c[1] * t ** 3
        v = v0 + 2 * c[0] * t + 3 * c[1] * t ** 2
        got = arr(ws.e_guidance_accel(r, v, RF, VF, g, tf - t), (3,), "e_guidance_accel")
        exp = ref_cubic_accel(R0, V0, RF, VF, G, tf, [t])[0]
        if not np.allclose(got, exp, rtol=1e-8, atol=1e-8):
            pytest.fail(f"at t = {t:.1f} s on the optimal path the command is {fmt(got)}, "
                        f"the open-loop profile is {fmt(exp)}", pytrace=False)


def test_descent_profile():
    """descent_profile matches the reference (thrust acceleration over time)"""
    for _ in range(50):
        r, v, rf, vf, g, tf = _rand_case()
        t = np.linspace(0, tf, 17)
        got = arr(ws.descent_profile(r, v, rf, vf, g, tf, t), (17, 3), "descent_profile")
        exp = ref_cubic_accel(r, v, rf, vf, g, tf, t)
        if not np.allclose(got, exp, rtol=1e-9, atol=1e-9):
            k = int(np.argmax(np.abs(got - exp).max(axis=1)))
            pytest.fail(f"t_f = {tf:.1f} s: at t = {t[k]:.2f} s expected {fmt(exp[k])}, "
                        f"got {fmt(got[k])}", pytrace=False)


def test_descent_dv():
    """descent_dv matches the integral of |a_cmd| (rel. 1e-6)"""
    cases = [_rand_case() for _ in range(15)]
    # a 1-D case whose command changes sign (integrand with a kink)
    cases.append((np.array([0, 0, 1000.0]), np.array([0, 0, -10.0]), np.zeros(3),
                  np.zeros(3), np.array([0, 0, -1.62]), 60.0))
    for r, v, rf, vf, g, tf in cases:
        got = float(ws.descent_dv(r, v, rf, vf, g, tf))
        exp = ref_dv(r, v, rf, vf, g, tf)
        if abs(got - exp) > 1e-6 * exp:
            pytest.fail(f"t_f = {tf:.1f} s: expected {exp:.6f} m/s, got {got:.6f} m/s",
                        pytrace=False)


@pytest.mark.parametrize("a_max", [4.0, 100.0])
def test_select_tgo(a_max):
    """select_tgo finds the minimum delta-v flight time within the accel limit"""
    lo, hi = 20.0, 300.0
    t = float(ws.select_tgo(R0, V0, RF, VF, G, a_max, lo, hi))
    if not np.isfinite(t) or not lo <= t <= hi:
        pytest.fail(f"t_f = {t} is not a number inside [{lo}, {hi}]", pytrace=False)
    if ref_peak(R0, V0, RF, VF, G, t) > a_max * (1 + 1e-6):
        pytest.fail(f"t_f = {t:.2f} s violates the acceleration limit "
                    f"({ref_peak(R0, V0, RF, VF, G, t):.3f} > {a_max} m/s^2)", pytrace=False)
    grid = np.linspace(lo, hi, 561)
    ok = [s for s in grid if ref_peak(R0, V0, RF, VF, G, s) <= a_max]
    best = ok[int(np.argmin([fast_dv(R0, V0, RF, VF, G, s) for s in ok]))]
    cost = lambda s: ref_dv(R0, V0, RF, VF, G, s) if ref_peak(R0, V0, RF, VF, G, s) <= a_max \
        else 1e9
    res = minimize_scalar(cost, bounds=(max(lo, best - 1), min(hi, best + 1)),
                          method="bounded", options={"xatol": 1e-6})
    dv_best = min(cost(best), res.fun)
    dv = ref_dv(R0, V0, RF, VF, G, t)
    if dv > dv_best * 1.001:
        pytest.fail(f"t_f = {t:.2f} s gives {dv:.3f} m/s; a better flight time gives "
                    f"{dv_best:.3f} m/s", pytrace=False)


def test_select_tgo_infeasible():
    """select_tgo returns nan when no flight time meets the limit"""
    t = ws.select_tgo(R0, V0, RF, VF, G, 1.0, 20.0, 300.0)
    if t is None or not np.isnan(float(t)):
        pytest.fail(f"a_max = 1.0 m/s^2 is below lunar gravity; expected nan, got {t}",
                    pytrace=False)
