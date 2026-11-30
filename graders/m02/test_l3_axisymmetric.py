"""Grader m02.L3 - Axisymmetric torque-free motion.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest

from graders.m02._support import arr, fmt, num, q_angle, rand_quats, ref_A_q, ref_solve, ws

RNG = np.random.default_rng(203)


def _case(kind):
    """Random axisymmetric body: oblate (Ia > It) or prolate (Ia < It), and a rate."""
    It = RNG.uniform(5, 20)
    Ia = It * (RNG.uniform(1.2, 1.9) if kind == "oblate" else RNG.uniform(0.2, 0.8))
    w3 = RNG.uniform(0.2, 1.0) * RNG.choice([-1, 1])
    wt = RNG.uniform(0.05, 0.4)
    a = RNG.uniform(0, 2 * np.pi)
    return It, Ia, np.array([wt * np.cos(a), wt * np.sin(a), w3])


def _sim(It, Ia, w0, T, n=400, q0=None):
    q0 = rand_quats(1, RNG)[0] if q0 is None else q0
    t = np.linspace(0, T, n)
    sol = ref_solve(np.diag([It, It, Ia]), q0, w0, T, t_eval=t)
    return t, sol.y[:4].T, sol.y[4:].T, q0


KINDS = ["oblate", "prolate"]


@pytest.mark.parametrize("kind", KINDS)
def test_nutation_rate(kind):
    """nutation_rate has the right size and sign (rate of omega_perp about +b3, from simulation)"""
    for _ in range(8):
        It, Ia, w0 = _case(kind)
        t, _, w, _ = _sim(It, Ia, w0, 20.0)
        expected = np.polyfit(t, np.unwrap(np.arctan2(w[:, 1], w[:, 0])), 1)[0]
        got = num(ws.nutation_rate(It, Ia, w0[2]), "nutation_rate")
        if not np.isclose(got, expected, rtol=1e-6, atol=1e-9):
            hint = "  Sign flipped." if np.isclose(got, -expected, rtol=1e-6) else ""
            pytest.fail(f"It = {It:.3f}, Ia = {Ia:.3f}, omega3 = {w0[2]:.3f}: simulated rate "
                        f"{expected:.6f} rad/s, got {got:.6f}.{hint}", pytrace=False)


def _azimuth_rate(t, q, hN):
    e1 = np.cross(hN, [1.0, 0, 0] if abs(hN[0]) < 0.9 else [0, 1.0, 0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(hN, e1)
    b3 = np.array([ref_A_q(qk)[2] for qk in q])
    return np.polyfit(t, np.unwrap(np.arctan2(b3 @ e2, b3 @ e1)), 1)[0], b3


@pytest.mark.parametrize("kind", KINDS)
def test_precession_rate(kind):
    """precession_rate equals the simulated turning rate of b3 about H"""
    for _ in range(6):
        It, Ia, w0 = _case(kind)
        t, q, w, q0 = _sim(It, Ia, w0, 30.0)
        hN = ref_A_q(q0).T @ (np.array([It, It, Ia]) * w0)
        hN /= np.linalg.norm(hN)
        expected, _ = _azimuth_rate(t, q, hN)
        got = num(ws.precession_rate(It, Ia, w0), "precession_rate")
        if not np.isclose(got, expected, rtol=1e-6):
            Hm = np.linalg.norm(np.array([It, It, Ia]) * w0)
            hint = ("  You divided by the axial moment." if np.isclose(got, Hm / Ia, rtol=1e-6)
                    else "")
            pytest.fail(f"It = {It:.3f}, Ia = {Ia:.3f}, omega = {fmt(w0)}: simulated "
                        f"{expected:.6f} rad/s, got {got:.6f}.{hint}", pytrace=False)


@pytest.mark.parametrize("kind", KINDS)
def test_nutation_angle(kind):
    """nutation_angle equals the simulated angle between b3 and H (also above 90 deg)"""
    for _ in range(6):
        It, Ia, w0 = _case(kind)
        t, q, w, q0 = _sim(It, Ia, w0, 10.0, n=50)
        hN = ref_A_q(q0).T @ (np.array([It, It, Ia]) * w0)
        hN /= np.linalg.norm(hN)
        expected = np.mean([np.arccos(np.clip(ref_A_q(qk)[2] @ hN, -1, 1)) for qk in q])
        got = num(ws.nutation_angle(It, Ia, w0), "nutation_angle")
        if not np.isclose(got, expected, atol=1e-7):
            hint = ""
            if np.isclose(got, np.arctan2(np.hypot(*w0[:2]), w0[2]), atol=1e-7):
                hint = "  This is the angle between omega and b3, not between H and b3."
            elif np.isclose(got, np.pi - expected, atol=1e-7):
                hint = "  Check the case omega3 < 0."
            pytest.fail(f"It = {It:.3f}, Ia = {Ia:.3f}, omega = {fmt(w0)}: simulated "
                        f"{np.degrees(expected):.4f} deg, got {np.degrees(got):.4f} deg.{hint}",
                        pytrace=False)


@pytest.mark.parametrize("kind", KINDS)
def test_axisym_omega(kind):
    """axisym_omega matches numerical integration (scalar t and array t)"""
    for _ in range(6):
        It, Ia, w0 = _case(kind)
        t, _, w, _ = _sim(It, Ia, w0, 50.0, n=60)
        got = arr(ws.axisym_omega(It, Ia, w0, t), (len(t), 3), "axisym_omega(array t)")
        err = np.abs(got - w).max() / np.linalg.norm(w0)
        if err > 1e-9:
            pytest.fail(f"It = {It:.3f}, Ia = {Ia:.3f}, omega0 = {fmt(w0)}: max relative error "
                        f"{err:.1e} over 50 s", pytrace=False)
        one = arr(ws.axisym_omega(It, Ia, w0, float(t[-1])), (3,), "axisym_omega(scalar t)")
        if not np.allclose(one, w[-1], atol=1e-9 * np.linalg.norm(w0)):
            pytest.fail("scalar t gives a different result from array t", pytrace=False)


@pytest.mark.parametrize("kind", KINDS)
def test_axisym_attitude(kind):
    """axisym_attitude matches numerical integration of the full equations"""
    for _ in range(5):
        It, Ia, w0 = _case(kind)
        T = RNG.uniform(5, 60)
        t, q, _, q0 = _sim(It, Ia, w0, T, n=2)
        got = arr(ws.axisym_attitude(It, Ia, q0, w0, T), (4,), "axisym_attitude")
        if abs(np.linalg.norm(got) - 1) > 1e-9:
            pytest.fail("the result is not a unit quaternion", pytrace=False)
        err = q_angle(got, q[-1])
        if err > 1e-8:
            pytest.fail(f"It = {It:.3f}, Ia = {Ia:.3f}, omega0 = {fmt(w0)}, t = {T:.1f} s: "
                        f"attitude error {err:.1e} rad", pytrace=False)


def test_axisym_attitude_long():
    """axisym_attitude stays exact for long times (t = 1000 s)"""
    It, Ia, w0 = 12.0, 17.0, np.array([0.03, -0.02, 0.15])
    t, q, _, q0 = _sim(It, Ia, w0, 1000.0, n=2)
    got = arr(ws.axisym_attitude(It, Ia, q0, w0, 1000.0), (4,), "axisym_attitude")
    err = q_angle(got, q[-1])
    if err > 1e-8:
        pytest.fail(f"attitude error after 1000 s is {err:.1e} rad", pytrace=False)


def test_axisym_special_cases():
    """axisym_attitude handles a pure spin, t = 0 and a body at rest"""
    It, Ia = 10.0, 6.0
    q0 = rand_quats(1, RNG)[0]
    w0 = np.array([0.0, 0.0, 0.7])
    got = arr(ws.axisym_attitude(It, Ia, q0, w0, 3.0), (4,), "axisym_attitude")
    _, q, _, _ = _sim(It, Ia, w0, 3.0, n=2, q0=q0)
    if not np.all(np.isfinite(got)) or q_angle(got, q[-1]) > 1e-9:
        pytest.fail("pure spin about b3 (omega_perp = 0) is wrong", pytrace=False)
    w1 = np.array([0.2, -0.1, 0.5])
    got = arr(ws.axisym_attitude(It, Ia, q0, w1, 0.0), (4,), "axisym_attitude")
    if q_angle(got, q0) > 1e-12:
        pytest.fail("t = 0 must return q0", pytrace=False)
    got = arr(ws.axisym_attitude(It, Ia, q0, np.zeros(3), 5.0), (4,), "axisym_attitude")
    if not np.all(np.isfinite(got)) or q_angle(got, q0) > 1e-12:
        pytest.fail("omega0 = 0 must return q0 (no division by zero)", pytrace=False)
