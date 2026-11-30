"""Grader m09.L1 - Ascent guidance.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from graders.m09._support import arr, fmt, ref_cartesian_fly, thrust_acc, ws

RNG = np.random.default_rng(901)
G_MOON = 1.62
A_LUNAR = thrust_acc(15600.0, 4900.0, 311.0)      # lunar-ascent-like stage
A_UPPER = thrust_acc(30000.0, 6000.0, 320.0)      # a second, stronger stage


def _cart_to_turn(y):
    x, h, vx, vh = y
    return np.array([np.hypot(vx, vh), np.arctan2(vh, vx), x, h])


def test_gravity_turn_rhs():
    """gravity_turn_rhs matches the Cartesian equations of motion"""
    for _ in range(200):
        V, gam = RNG.uniform(20, 2000), RNG.uniform(-1.2, 1.5)
        s, h, t = RNG.uniform(0, 1e5), RNG.uniform(0, 5e4), RNG.uniform(0, 300)
        g, a = RNG.uniform(1, 10), A_LUNAR(t)
        got = arr(ws.gravity_turn_rhs(t, np.array([V, gam, s, h]), A_LUNAR, g), (4,),
                  "gravity_turn_rhs")
        # Cartesian derivative of (V, gamma) with thrust along the velocity
        vx, vh = V * np.cos(gam), V * np.sin(gam)
        ax, ah = a * np.cos(gam), a * np.sin(gam) - g
        exp = np.array([(vx * ax + vh * ah) / V, (vx * ah - vh * ax) / V ** 2, vx, vh])
        if not np.allclose(got, exp, rtol=1e-10, atol=1e-10):
            hint = ""
            if np.isclose(got[1], -exp[1], rtol=1e-8):
                hint = "  The sign of d(gamma)/dt is reversed."
            elif np.isclose(got[0], a + g * np.sin(gam), rtol=1e-8):
                hint = "  The sign of the gravity term in dV/dt is reversed."
            pytest.fail(f"state {fmt([V, gam, s, h])}, g = {g:.3f}: expected {fmt(exp)}, "
                        f"got {fmt(got)}.{hint}", pytrace=False)


def test_gravity_turn_trajectory():
    """a gravity turn flown with gravity_turn_rhs matches a Cartesian simulation"""
    x0 = np.array([60.0, np.radians(80.0), 0.0, 500.0])
    T = 300.0
    sol = solve_ivp(lambda t, x: ws.gravity_turn_rhs(t, x, A_LUNAR, G_MOON), (0, T), x0,
                    method="DOP853", rtol=1e-10, atol=1e-8)
    got = sol.y[:, -1]
    y0 = [0.0, x0[3], x0[0] * np.cos(x0[1]), x0[0] * np.sin(x0[1])]

    def f(t, y):
        V = np.hypot(y[2], y[3])
        a = A_LUNAR(t)
        return [y[2], y[3], a * y[2] / V, a * y[3] / V - G_MOON]
    ref = solve_ivp(f, (0, T), y0, method="DOP853", rtol=1e-11, atol=1e-9).y[:, -1]
    exp = _cart_to_turn(ref)
    err = np.abs(got - exp) / np.array([1.0, 1e-3, 10.0, 10.0])
    if err.max() > 1e-2:
        pytest.fail(f"after {T:.0f} s: expected [V, gamma, s, h] = {fmt(exp)}, got {fmt(got)}",
                    pytrace=False)


def test_lts_pitch():
    """lts_pitch gives tan(theta) linear in time, theta in (-pi/2, pi/2)"""
    t = np.linspace(0.0, 500.0, 51)
    for _ in range(20):
        k0, c = RNG.uniform(-2, 3), RNG.uniform(0, 0.02)
        got = arr(ws.lts_pitch(t, k0, c), t.shape, "lts_pitch(array)")
        exp = np.arctan(k0 - c * t)
        if not np.allclose(got, exp, atol=1e-12):
            hint = ""
            if np.allclose(got, np.degrees(exp), atol=1e-8):
                hint = "  The result is in degrees."
            pytest.fail(f"tan_theta0 = {k0:.3f}, c = {c:.4f}: wrong pitch angles.{hint}",
                        pytrace=False)
        one = float(ws.lts_pitch(100.0, k0, c))
        if abs(one - np.arctan(k0 - 100 * c)) > 1e-12:
            pytest.fail("lts_pitch(float) is wrong", pytrace=False)


@pytest.mark.parametrize("case", ["lunar", "upper"])
def test_lts_fly(case):
    """lts_fly matches an exact integration of the steering law"""
    if case == "lunar":
        k0, c, tf, a, g, x0 = 0.8, 0.0015, 430.0, A_LUNAR, G_MOON, [0, 0, 0, 0]
    else:
        k0, c, tf, a, g, x0 = 0.3, 0.004, 250.0, A_UPPER, 3.0, [1e3, 3e4, 1500.0, 200.0]
    got = arr(ws.lts_fly(k0, c, tf, a, g, np.array(x0, float)), (4,), "lts_fly")
    exp = ref_cartesian_fly(lambda t: np.arctan(k0 - c * t), tf, a, g, x0)
    if np.any(np.abs(got[:2] - exp[:2]) > 1e-3 + 1e-8 * np.abs(exp[:2])) or \
            np.any(np.abs(got[2:] - exp[2:]) > 1e-5 + 1e-9 * np.abs(exp[2:])):
        pytest.fail(f"expected final [x, h, vx, vh] = {fmt(exp)}, got {fmt(got)}",
                    pytrace=False)


def _check_target(h_f, vx_f, a, g, x0, guess):
    out = ws.lts_target(h_f, vx_f, a, g, np.array(x0, float), guess)
    p = arr(out, (3,), "lts_target")
    if p[2] <= 0:
        pytest.fail(f"t_f = {p[2]:.2f} s is not positive", pytrace=False)
    y = ref_cartesian_fly(lambda t: np.arctan(p[0] - p[1] * t), p[2], a, g, x0)
    err = np.array([y[1] - h_f, y[2] - vx_f, y[3]])
    if abs(err[0]) > 1.0 or np.any(np.abs(err[1:]) > 0.05):
        pytest.fail(f"terminal errors [dh, dvx, dvh] = {fmt(err)} with (tan_theta0, c, t_f) "
                    f"= {fmt(p)}", pytrace=False)


def test_lts_target_lunar():
    """lts_target reaches 18 km and 1680 m/s horizontal from rest (lunar case)"""
    _check_target(18000.0, 1680.0, A_LUNAR, G_MOON, [0, 0, 0, 0], (1.0, 0.002, 400.0))


def test_lts_target_moving_start():
    """lts_target works from a moving, elevated initial state"""
    _check_target(20000.0, 1700.0, A_LUNAR, G_MOON, [0, 4000, 150, 60], (0.6, 0.001, 380.0))


def test_lts_target_default_guess():
    """lts_target converges with guess=None"""
    _check_target(60000.0, 2600.0, A_UPPER, 3.0, [0, 30000, 1500, 200], None)


def test_lts_target_matches_independent_solution():
    """lts_target parameters match an independent solution of the boundary-value problem"""
    from scipy.optimize import fsolve
    x0, hf, vxf = [0, 0, 0, 0], 18000.0, 1680.0
    p = arr(ws.lts_target(hf, vxf, A_LUNAR, G_MOON, np.array(x0, float), None), (3,),
            "lts_target")

    def F(q):
        y = ref_cartesian_fly(lambda t: np.arctan(q[0] - q[1] * t), q[2], A_LUNAR, G_MOON, x0)
        return [(y[1] - hf) / 1e4, (y[2] - vxf) / 1e3, y[3] / 1e3]
    q = fsolve(F, [0.9, 0.002, 420.0], xtol=1e-12)
    if np.max(np.abs(F(q))) > 1e-7:
        pytest.skip("reference solution did not converge")
    if not np.allclose(p, q, rtol=1e-4, atol=1e-7):
        pytest.fail(f"(tan_theta0, c, t_f) = {fmt(p)}, independent solution {fmt(q)}",
                    pytrace=False)
