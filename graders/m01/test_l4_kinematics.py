"""Grader m01.L4 - Kinematics and integration.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.spatial.transform import Rotation as Rot

from graders.m01._support import arr, fmt, rand_quats, ref_A_q, ref_q_A, ws

RNG = np.random.default_rng(404)


def _wx(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])


def _ref_step(q, w, dt):
    """Exact constant-rate step, done on the DCM: dA/dt = -[w x] A."""
    q_new = ref_q_A(expm(-_wx(w) * dt) @ ref_A_q(q))
    return q_new if q_new @ q >= 0 else -q_new


def test_quat_dot():
    """quat_dot agrees with a numerical derivative of the exact motion"""
    h = 1e-6
    for q in rand_quats(200, RNG):
        w = RNG.uniform(-1, 1, 3)
        got = arr(ws.quat_dot(q, w), (4,), "quat_dot")
        expected = (_ref_step(q, w, h) - _ref_step(q, w, -h)) / (2 * h)
        if not np.allclose(got, expected, atol=1e-7):
            hint = ""
            if np.allclose(got, -expected, atol=1e-7):
                hint = ("  Sign flipped: check the direction of omega "
                        "(B relative to N, not N relative to B).")
            elif np.allclose(got, 2 * expected, atol=1e-7):
                hint = "  Factor 2 too large."
            pytest.fail(f"q = {fmt(q)}, omega = {fmt(w)}: expected {fmt(expected)}, "
                        f"got {fmt(got)}.{hint}", pytrace=False)


def test_quat_dot_keeps_norm():
    """quat_dot is orthogonal to q (the norm does not change)"""
    for q in rand_quats(100, RNG):
        if abs(np.dot(q, ws.quat_dot(q, RNG.uniform(-1, 1, 3)))) > 1e-12:
            pytest.fail("q . dq/dt != 0", pytrace=False)


def test_quat_step_exact():
    """quat_step_exact matches the exact solution, even for large angles"""
    for q in rand_quats(200, RNG):
        w = RNG.uniform(-3, 3, 3)
        dt = RNG.uniform(0.01, 2.0)
        got = arr(ws.quat_step_exact(q, w, dt), (4,), "quat_step_exact")
        expected = _ref_step(q, w, dt)
        if not (np.allclose(got, expected, atol=1e-10) or np.allclose(got, -expected, atol=1e-10)):
            pytest.fail(f"q = {fmt(q)}, omega = {fmt(w)}, dt = {dt:.3f}: wrong result",
                        pytrace=False)


def test_quat_step_exact_zero_rate():
    """quat_step_exact handles omega = 0 (no division by zero)"""
    q = rand_quats(1, RNG)[0]
    got = arr(ws.quat_step_exact(q, np.zeros(3), 0.1), (4,))
    if not np.allclose(got, q, atol=1e-14):
        pytest.fail("omega = 0 must return q unchanged", pytrace=False)


def test_rk4_step_accuracy():
    """rk4_step solves dx/dt = -x and dx/dt = cos(t) accurately"""
    x = np.array([1.0, 2.0])
    out = arr(ws.rk4_step(lambda t, x: -x, 0.0, x, 0.1), (2,), "rk4_step")
    if not np.allclose(out, x * np.exp(-0.1), rtol=1e-6):
        pytest.fail("one step of dx/dt = -x is not accurate to 1e-6", pytrace=False)
    out = float(np.squeeze(ws.rk4_step(lambda t, x: np.cos(t), 1.0, np.array([0.0]), 0.2)))
    if abs(out - (np.sin(1.2) - np.sin(1.0))) > 1e-7:
        pytest.fail("time argument t is not used correctly in the stages", pytrace=False)


def test_rk4_order():
    """rk4_step has global order 4"""
    def f(t, x):
        return np.array([x[1], -x[0] + 0.3 * np.sin(2 * t)])

    def solve(n):
        x, t, h = np.array([1.0, 0.0]), 0.0, 4.0 / n
        for _ in range(n):
            x = arr(ws.rk4_step(f, t, x, h), (2,))
            t += h
        return x

    exact = solve_ivp(f, (0, 4), [1.0, 0.0], rtol=1e-13, atol=1e-13).y[:, -1]
    e1 = np.linalg.norm(solve(20) - exact)
    e2 = np.linalg.norm(solve(40) - exact)
    ratio = e1 / e2
    if not 12 < ratio < 20:
        pytest.fail(f"halving the step reduced the error by {ratio:.1f}x; order 4 gives about 16x",
                    pytrace=False)


def test_propagate_attitude_coning():
    """propagate_attitude follows a coning motion (time-varying omega)"""
    def omega_fn(t):
        return np.array([0.2 * np.cos(1.5 * t), 0.2 * np.sin(1.5 * t), 0.05])

    def dA(t, y):
        return (-_wx(omega_fn(t)) @ y.reshape(3, 3)).ravel()

    q0 = rand_quats(1, RNG)[0]
    sol = solve_ivp(dA, (0, 20), ref_A_q(q0).ravel(), rtol=1e-12, atol=1e-12)
    A_true = sol.y[:, -1].reshape(3, 3)
    q = arr(ws.propagate_attitude(q0, omega_fn, 20.0, 0.05), (4,), "propagate_attitude")
    if abs(np.linalg.norm(q) - 1) > 1e-12:
        pytest.fail("result is not normalised", pytrace=False)
    err = Rot.from_matrix((ref_A_q(q) @ A_true.T).T).magnitude()
    if err > 1e-7:
        pytest.fail(f"attitude error after 20 s is {err:.1e} rad (limit 1e-7)", pytrace=False)
