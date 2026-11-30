"""Grader m02.L4 - Numerics and disturbances.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest

from graders.m02._support import (MU, arr, cloud_inertia, fmt, num, q_angle, rand_body,
                                  rand_inertia, rand_quats, ref_A_q, ref_omega_dot, ref_qdot,
                                  ref_solve, ws)

RNG = np.random.default_rng(204)
R_ORBIT = 7.0e6                                    # m
N_ORBIT = np.sqrt(MU / R_ORBIT ** 3)               # rad/s


def _ref_gg(r_B, I):
    """Closed-form torque for the propagation test. The point-mass test below
    checks the same physics independently."""
    R = np.linalg.norm(r_B)
    n = r_B / R
    return 3 * MU / R ** 3 * np.cross(n, I @ n)


def _gg_fn(I):
    def torque(t, q, w):
        r_N = R_ORBIT * np.array([np.cos(N_ORBIT * t), np.sin(N_ORBIT * t), 0.0])
        return _ref_gg(ref_A_q(q) @ r_N, I)
    return torque


def test_attitude_rhs():
    """attitude_rhs stacks dq/dt and d(omega)/dt, and passes (t, q, omega) to torque_fn"""
    for _ in range(100):
        I = rand_inertia(RNG)
        q, w = rand_quats(1, RNG)[0], RNG.uniform(-1, 1, 3)
        t = RNG.uniform(0, 100)
        c = RNG.uniform(-0.1, 0.1, 3)
        def torque_fn(tt, qq, ww):
            return c * np.cos(0.1 * tt) + 0.01 * qq[:3] - 0.02 * ww
        tau = torque_fn(t, q, w)
        expected = np.r_[ref_qdot(q, w), ref_omega_dot(I, w, tau)]
        got = arr(ws.attitude_rhs(t, np.r_[q, w], I, torque_fn), (7,), "attitude_rhs")
        if not np.allclose(got[:4], expected[:4], atol=1e-12):
            pytest.fail(f"dq/dt part is wrong: expected {fmt(expected[:4])}, got {fmt(got[:4])}",
                        pytrace=False)
        if not np.allclose(got[4:], expected[4:], rtol=1e-9, atol=1e-12):
            hint = ("  The torque is missing." if np.allclose(got[4:], ref_omega_dot(I, w), rtol=1e-9)
                    else "")
            pytest.fail(f"d(omega)/dt part is wrong: expected {fmt(expected[4:])}, got "
                        f"{fmt(got[4:])}.{hint}", pytrace=False)
        free = arr(ws.attitude_rhs(t, np.r_[q, w], I), (7,), "attitude_rhs")
        if not np.allclose(free[4:], ref_omega_dot(I, w), rtol=1e-9, atol=1e-12):
            pytest.fail("torque_fn = None must mean torque-free", pytrace=False)


def _states(x0, I, T, dt, torque_fn=None):
    n = int(round(T / dt))
    S = arr(ws.propagate(x0, I, T, dt, torque_fn), (n + 1, 7), "propagate")
    return S


def test_propagate_format():
    """propagate returns all states from t = 0 to t_final, with unit quaternions"""
    I = rand_inertia(RNG)
    x0 = np.r_[rand_quats(1, RNG)[0], RNG.uniform(-0.5, 0.5, 3)]
    S = _states(x0, I, 2.0, 0.1)
    if not np.allclose(S[0], x0, atol=1e-15):
        pytest.fail("the first row must be x0", pytrace=False)
    norms = np.linalg.norm(S[:, :4], axis=1)
    if np.abs(norms - 1).max() > 1e-12:
        pytest.fail(f"q is not normalised after each step (max | |q| - 1 | = "
                    f"{np.abs(norms - 1).max():.1e})", pytrace=False)


def _errors(S, I, x0, T):
    sol = ref_solve(I, x0[:4], x0[4:], T, t_eval=[T])
    return q_angle(S[-1, :4], sol.y[:4, -1]), np.linalg.norm(S[-1, 4:] - sol.y[4:, -1])


def test_propagate_accuracy():
    """propagate matches a high-accuracy reference for a tumbling asymmetric body"""
    I = np.diag([4.0, 7.0, 9.0])
    x0 = np.r_[rand_quats(1, RNG)[0], 0.4, 0.05, -0.3]
    S = _states(x0, I, 30.0, 0.02)
    e_q, e_w = _errors(S, I, x0, 30.0)
    if e_q > 1e-8 or e_w > 1e-9:
        pytest.fail(f"after 30 s with dt = 0.02 s: attitude error {e_q:.1e} rad (limit 1e-8), "
                    f"rate error {e_w:.1e} rad/s (limit 1e-9)", pytrace=False)


def test_propagate_order():
    """propagate converges with order 4 (halving dt cuts the error by about 16)"""
    I = np.diag([4.0, 7.0, 9.0])
    x0 = np.r_[rand_quats(1, RNG)[0], 0.6, 0.1, -0.5]
    errs = []
    for dt in (0.2, 0.1):
        e_q, e_w = _errors(_states(x0, I, 20.0, dt), I, x0, 20.0)
        errs.append(e_w)
    ratio = errs[0] / errs[1]
    if not 12 < ratio < 20:
        pytest.fail(f"halving dt reduced the rate error by {ratio:.1f}x; order 4 gives about 16x",
                    pytrace=False)


def test_propagate_gravity_gradient():
    """propagate with a gravity-gradient torque_fn matches the reference over 2000 s"""
    I = np.diag([30.0, 45.0, 20.0])
    q0 = rand_quats(1, RNG)[0]
    w0 = np.array([0.0, 0.0, 2 * N_ORBIT]) + RNG.uniform(-5e-4, 5e-4, 3)
    x0 = np.r_[q0, w0]
    T, dt = 2000.0, 5.0
    S = _states(x0, I, T, dt, _gg_fn(I))
    sol = ref_solve(I, q0, w0, T, torque_fn=_gg_fn(I), t_eval=[T])
    free = ref_solve(I, q0, w0, T, t_eval=[T])
    e_q = q_angle(S[-1, :4], sol.y[:4, -1])
    effect = q_angle(free.y[:4, -1], sol.y[:4, -1])
    if e_q > 1e-6 * max(1.0, effect):
        hint = ("  The result is close to the torque-free motion: the torque is not used."
                if q_angle(S[-1, :4], free.y[:4, -1]) < 1e-3 * effect else "")
        pytest.fail(f"attitude error after {T:.0f} s is {e_q:.1e} rad (the torque changes the "
                    f"attitude by {effect:.2f} rad).{hint}", pytrace=False)


def _ref_drift(S, I):
    HN = np.array([ref_A_q(s[:4]).T @ I @ s[4:] for s in S])
    T = np.array([0.5 * s[4:] @ I @ s[4:] for s in S])
    return (np.linalg.norm(HN - HN[0], axis=1).max() / np.linalg.norm(HN[0]),
            np.abs(T - T[0]).max() / T[0])


def test_conservation_drift():
    """conservation_drift measures the drift of the inertial H vector and of T"""
    I = rand_inertia(RNG, 5, 20)
    q0, w0 = rand_quats(1, RNG)[0], RNG.uniform(-0.5, 0.5, 3)
    t = np.linspace(0, 20, 41)
    sol = ref_solve(I, q0, w0, 20.0, t_eval=t)
    S = np.column_stack([sol.y[:4].T, sol.y[4:].T])
    cases = {"an exact trajectory": S.copy()}
    bad_att = S.copy()                       # attitude error only: |H| and T are unchanged
    bad_att[25:, :4] = _rotate_q(S[25:, :4], 0.04)
    cases["a trajectory with an attitude jump"] = bad_att
    bad_w = S.copy()
    bad_w[10:, 4:] *= 1.001
    cases["a trajectory with a rate jump"] = bad_w
    for name, states in cases.items():
        out = ws.conservation_drift(states, I)
        if not isinstance(out, (tuple, list)) or len(out) != 2:
            pytest.fail("conservation_drift must return (dH, dT)", pytrace=False)
        dH, dT = float(out[0]), float(out[1])
        eH, eT = _ref_drift(states, I)
        if not np.isclose(dH, eH, rtol=1e-6, atol=1e-9):
            hint = ""
            if name.endswith("attitude jump") and dH < 1e-9:
                hint = "  The attitude error is invisible: you compare |H|, not the vector H_N."
            pytest.fail(f"{name}: dH expected {eH:.3e}, got {dH:.3e}.{hint}", pytrace=False)
        if not np.isclose(dT, eT, rtol=1e-6, atol=1e-9):
            pytest.fail(f"{name}: dT expected {eT:.3e}, got {dT:.3e}", pytrace=False)


def _rotate_q(Q, angle):
    """Rotate each attitude by a fixed small extra rotation about b1 (M&C product)."""
    d = np.array([np.sin(angle / 2), 0, 0, np.cos(angle / 2)])
    out = []
    for q in Q:
        qv, q4 = q[:3], q[3]
        dv, d4 = d[:3], d[3]
        out.append(np.r_[d4 * qv + q4 * dv - np.cross(dv, qv), d4 * q4 - dv @ qv])
    return np.array(out)


def test_propagate_conserves():
    """propagate keeps H_N and T to 1e-9 over 100 s with dt = 0.05 s (torque-free)"""
    I = np.diag([4.0, 7.0, 9.0])
    x0 = np.r_[rand_quats(1, RNG)[0], 0.3, -0.2, 0.25]
    dH, dT = _ref_drift(_states(x0, I, 100.0, 0.05), I)
    if dH > 1e-9 or dT > 1e-9:
        pytest.fail(f"drift after 100 s: dH = {dH:.1e}, dT = {dT:.1e} (limit 1e-9)", pytrace=False)


def _rk4_ref(T, dt):
    """Grader's own RK4 on a forced oscillator; returns x(T)."""
    def f(t, x):
        return np.array([x[1], -4.0 * x[0] + np.sin(t)])
    x, n = np.array([1.0, 0.0]), int(round(T / dt))
    for k in range(n):
        t = k * dt
        k1 = f(t, x)
        k2 = f(t + dt / 2, x + dt / 2 * k1)
        k3 = f(t + dt / 2, x + dt / 2 * k2)
        k4 = f(t + dt, x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return x


def _exact_osc(T):
    # x'' + 4x = sin t, x(0) = 1, x'(0) = 0
    x = np.cos(2 * T) + np.sin(T) / 3 - np.sin(2 * T) / 6
    v = -2 * np.sin(2 * T) + np.cos(T) / 3 - np.cos(2 * T) / 3
    return np.array([x, v])


def test_richardson_error():
    """richardson_error predicts the true error of the finer solution"""
    for dt in (0.2, 0.1, 0.05):
        xc, xf = _rk4_ref(10.0, dt), _rk4_ref(10.0, dt / 2)
        true = np.linalg.norm(xf - _exact_osc(10.0))
        got = num(ws.richardson_error(xc, xf, 4), "richardson_error")
        expected = np.linalg.norm(xf - xc) / 15
        if not np.isclose(got, expected, rtol=1e-9):
            hint = ""
            if np.isclose(got, 15 * expected, rtol=1e-9):
                hint = "  This is the difference itself, not the error of x_fine."
            elif np.isclose(got, 16 * expected, rtol=1e-9) or np.isclose(got, 15 / 16 * expected,
                                                                         rtol=1e-9):
                hint = "  Off by a factor close to 1: check the denominator."
            pytest.fail(f"dt = {dt}: estimate {got:.3e}, true error {true:.3e}.{hint}",
                        pytrace=False)
    got2 = num(ws.richardson_error(np.array([1.0, 2.0]), np.array([1.3, 2.4]), 2), "richardson_error")
    if not np.isclose(got2, 0.5 / 3, rtol=1e-9):
        pytest.fail("the `order` argument is not used correctly", pytrace=False)


def test_step_for_tolerance():
    """step_for_tolerance gives a step that meets the tolerance (and not much more)"""
    for p, dt, err, tol in [(4, 0.1, 1e-6, 1e-10), (2, 0.5, 3e-3, 1e-5), (1, 1.0, 0.2, 0.01)]:
        got = num(ws.step_for_tolerance(err, dt, tol, p), "step_for_tolerance")
        expected = dt * (tol / err) ** (1 / p)
        if not np.isclose(got, expected, rtol=1e-9):
            pytest.fail(f"order {p}, error {err:.0e} at dt = {dt}, tol {tol:.0e}: expected "
                        f"dt = {expected:.4g}, got {got:.4g}", pytrace=False)
    # practical use on RK4
    dt0, T, tol = 0.25, 10.0, 1e-9
    err0 = np.linalg.norm(_rk4_ref(T, dt0) - _exact_osc(T))
    dt = num(ws.step_for_tolerance(err0, dt0, tol, 4), "step_for_tolerance")
    n = int(np.ceil(T / dt))
    err = np.linalg.norm(_rk4_ref(T, T / n) - _exact_osc(T))
    if not 0.2 * tol < err < 1.5 * tol:
        pytest.fail(f"with the new step the RK4 error is {err:.1e} for tol {tol:.0e}",
                    pytrace=False)


def _sci(v):
    return "[" + ", ".join(f"{x:.3e}" for x in v) + "]"


def _cloud_torque(m, p, r):
    """Sum of point-mass gravity torques about the centre of mass (no approximation)."""
    rp = r + p
    F = -MU * m[:, None] * rp / np.linalg.norm(rp, axis=1)[:, None] ** 3
    return np.cross(p, F).sum(axis=0)


def test_gravity_gradient_vs_point_masses():
    """gravity_gradient_torque matches the summed gravity torque on a mass cloud"""
    for _ in range(30):
        m, p = rand_body(RNG)
        p = p - m @ p / m.sum()
        I = cloud_inertia(m, p)
        R = RNG.uniform(6.6e6, 4.2e7)
        r_B = R * (lambda v: v / np.linalg.norm(v))(RNG.normal(size=3))
        expected = _cloud_torque(m, p, r_B)
        got = arr(ws.gravity_gradient_torque(r_B, I), (3,), "gravity_gradient_torque")
        if not np.allclose(got, expected, rtol=1e-4, atol=1e-5 * np.linalg.norm(expected)):
            hint = ""
            if np.allclose(got, -expected, rtol=1e-4):
                hint = "  Sign flipped."
            elif np.allclose(got, expected / 3, rtol=1e-4):
                hint = "  Factor 3 missing."
            elif np.allclose(got, expected * R ** 2, rtol=1e-4) or np.allclose(got, expected * R, rtol=1e-4):
                hint = "  Check the units of the direction vector."
            pytest.fail(f"|r| = {R / 1e3:.0f} km: expected {_sci(expected)}, got {_sci(got)} N m.{hint}",
                        pytrace=False)


def test_gravity_gradient_properties():
    """gravity_gradient_torque is zero along principal axes and perpendicular to r"""
    I = np.diag([10.0, 20.0, 30.0])
    for k in range(3):
        r = np.zeros(3)
        r[k] = -7.0e6
        got = arr(ws.gravity_gradient_torque(r, I), (3,), "gravity_gradient_torque")
        if np.abs(got).max() > 1e-18:
            pytest.fail(f"r along principal axis {k + 1}: the torque must be zero, got {_sci(got)}",
                        pytrace=False)
    for _ in range(20):
        I = rand_inertia(RNG)
        r = RNG.normal(size=3) * 7e6
        got = arr(ws.gravity_gradient_torque(r, I, mu=MU), (3,), "gravity_gradient_torque")
        if abs(got @ r) > 1e-9 * np.linalg.norm(got) * np.linalg.norm(r):
            pytest.fail("the torque has a component along r", pytrace=False)
