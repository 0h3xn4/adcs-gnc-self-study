"""Grader m10.L1 - 6-DOF model.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders.m10._support import (E3, angle_between, arr, fmt, odd_params, params, rand_quats,
                                  ref_A, ref_mixer, ref_propagate, ref_wrench, ws)

RNG = np.random.default_rng(1010)


def _rand_state(rng, w_scale=2.0):
    return np.concatenate([rng.uniform(-5, 5, 3), rng.uniform(-3, 3, 3),
                           rand_quats(1, rng)[0], rng.uniform(-w_scale, w_scale, 3)])


def test_mixer_matrix():
    """mixer_matrix maps rotor thrusts to thrust and body torques (quad X, FRD)"""
    for p in [params()] + [odd_params(RNG) for _ in range(5)]:
        B = arr(ws.mixer_matrix(p), (4, 4), "mixer_matrix")
        R = ref_mixer(p)
        if np.allclose(B, R, atol=1e-12):
            continue
        hint = ""
        if np.allclose(B[0], R[0]) and np.allclose(B[1], -R[1]) and np.allclose(B[2], -R[2]):
            hint = "  Roll and pitch rows have the wrong sign: thrust acts along -z_B in FRD."
        elif np.allclose(B[1], -R[1]):
            hint = "  Roll row has the wrong sign (FRD: y points right)."
        elif np.allclose(B[2], -R[2]):
            hint = "  Pitch row has the wrong sign."
        elif np.allclose(B[3], -R[3]):
            hint = "  Yaw row has the wrong sign: check s_i in the rotor table."
        elif np.allclose(B[1:3], R[1:3] * np.sqrt(2)):
            hint = "  Torque rows are sqrt(2) too large: 'arm' is centre to rotor, not the x/y offset."
        pytest.fail(f"for arm = {p['arm']:.3f}, c_tau = {p['c_tau']:.4f}:\nexpected\n{fmt(R)}\n"
                    f"got\n{fmt(B)}{hint}", pytrace=False)


def test_hover_equilibrium():
    """hover_thrusts gives zero acceleration and zero angular acceleration when level"""
    for p in [params()] + [odd_params(RNG) for _ in range(5)]:
        f = arr(ws.hover_thrusts(p), (4,), "hover_thrusts")
        if not np.allclose(f, p["m"] * p["g"] / 4, rtol=1e-12):
            pytest.fail(f"m = {p['m']:.3f} kg: expected four times {p['m'] * p['g'] / 4:.4f} N, "
                        f"got {fmt(f)}", pytrace=False)
        yaw = RNG.uniform(-np.pi, np.pi)
        q = np.array([0, 0, np.sin(yaw / 2), np.cos(yaw / 2)])
        x = np.concatenate([RNG.uniform(-3, 3, 3), np.zeros(3), q, np.zeros(3)])
        xd = arr(ws.derivatives(x, f, p), (13,), "derivatives")
        if not np.allclose(xd, 0, atol=1e-12):
            pytest.fail(f"level hover at yaw {np.degrees(yaw):.0f} deg: dx/dt = {fmt(xd)}, "
                        "expected all zeros", pytrace=False)


def test_free_fall():
    """derivatives: with rotors off the body falls with g along +z (NED), at any attitude"""
    p = params()
    for _ in range(20):
        x = _rand_state(RNG)
        xd = arr(ws.derivatives(x, np.zeros(4), p), (13,), "derivatives")
        if not np.allclose(xd[3:6], [0, 0, p["g"]], atol=1e-12):
            hint = ""
            if np.allclose(xd[3:6], [0, 0, -p["g"]], atol=1e-9):
                hint = "  Gravity points up: the world frame is NED (z down)."
            pytest.fail(f"dv/dt = {fmt(xd[3:6])}, expected [0, 0, {p['g']}].{hint}", pytrace=False)
        if not np.allclose(xd[0:3], x[3:6], atol=1e-14):
            pytest.fail("dp/dt is not v", pytrace=False)


def test_translational_dynamics():
    """derivatives: dv/dt agrees with an independent model at random states and thrusts"""
    for _ in range(50):
        p = odd_params(RNG)
        x = _rand_state(RNG)
        f = RNG.uniform(0, p["f_max"], 4)
        xd = arr(ws.derivatives(x, f, p), (13,), "derivatives")
        T, _ = ref_wrench(f, p)
        A = ref_A(x[6:10])
        expected = p["g"] * E3 + A.T @ np.array([0, 0, -T]) / p["m"]
        if not np.allclose(xd[3:6], expected, atol=1e-10):
            hint = ""
            wrong = p["g"] * E3 + A @ np.array([0, 0, -T]) / p["m"]
            if np.allclose(xd[3:6], wrong, atol=1e-9):
                hint = "  Thrust is rotated with A instead of A^T: A maps N to B."
            pytest.fail(f"q = {fmt(x[6:10])}, f = {fmt(f)}: dv/dt expected {fmt(expected)}, "
                        f"got {fmt(xd[3:6])}.{hint}", pytrace=False)


def test_rotational_dynamics():
    """derivatives: d(omega)/dt agrees with Euler's equation (with the gyroscopic term)"""
    for _ in range(50):
        p = odd_params(RNG)
        x = _rand_state(RNG, 20.0)
        f = RNG.uniform(0, p["f_max"], 4)
        xd = arr(ws.derivatives(x, f, p), (13,), "derivatives")
        _, tau = ref_wrench(f, p)
        w, J = x[10:13], p["J"]
        expected = np.linalg.solve(J, tau - np.cross(w, J @ w))
        if not np.allclose(xd[10:13], expected, rtol=1e-9, atol=1e-9):
            hint = ""
            if np.allclose(xd[10:13], np.linalg.solve(J, tau), rtol=1e-9, atol=1e-9):
                hint = "  The gyroscopic term omega x J omega is missing."
            elif np.allclose(xd[10:13], np.linalg.solve(J, tau + np.cross(w, J @ w)), rtol=1e-9,
                             atol=1e-9):
                hint = "  The gyroscopic term has the wrong sign."
            pytest.fail(f"omega = {fmt(w)}: expected {fmt(expected)}, got {fmt(xd[10:13])}.{hint}",
                        pytrace=False)


def test_attitude_kinematics():
    """derivatives: dq/dt matches a numerical derivative of the exact rotation"""
    p = params()
    h = 1e-6
    for _ in range(50):
        x = _rand_state(RNG)
        q, w = x[6:10], x[10:13]
        qd = arr(ws.derivatives(x, np.zeros(4), p), (13,), "derivatives")[6:10]

        def at(s):
            A = Rot.from_rotvec(w * s).as_matrix().T @ ref_A(q)
            r = Rot.from_matrix(A.T).as_quat()
            return r if r @ q > 0 else -r
        expected = (at(h) - at(-h)) / (2 * h)
        if not np.allclose(qd, expected, atol=1e-7):
            hint = ""
            if np.allclose(qd, -expected, atol=1e-7):
                hint = "  Sign flipped."
            pytest.fail(f"q = {fmt(q)}, omega = {fmt(w)}: dq/dt expected {fmt(expected)}, got "
                        f"{fmt(qd)}.{hint}", pytrace=False)


def test_step_accuracy():
    """step (RK4) follows an independent high-accuracy integration for 3 s"""
    p = params()
    p["J"] = np.diag([2.2e-3, 2.9e-3, 4.1e-3])
    f = p["m"] * p["g"] / 4 * np.array([1.02, 0.99, 1.01, 0.98])
    x0 = np.concatenate([[0, 0, -2.0], [1.0, -0.5, 0.2], rand_quats(1, RNG)[0], [0.5, -1.0, 2.0]])
    dt, n = 0.004, 750
    x = x0.copy()
    for _ in range(n):
        x = arr(ws.step(x, f, dt, p), (13,), "step")
    ref = ref_propagate(x0, f, n * dt, p)
    dp = np.linalg.norm(x[0:3] - ref[0:3])
    da = angle_between(x[6:10], ref[6:10])
    dw = np.linalg.norm(x[10:13] - ref[10:13])
    if dp > 1e-6 or da > 1e-6 or dw > 1e-6:
        pytest.fail(f"after 3 s: position error {dp:.1e} m, attitude error {da:.1e} rad, rate "
                    f"error {dw:.1e} rad/s (limit 1e-6 each)", pytrace=False)


def test_step_keeps_unit_quaternion():
    """step returns a unit quaternion"""
    p = params()
    x = np.concatenate([np.zeros(6), rand_quats(1, RNG)[0], [3.0, -4.0, 5.0]])
    for _ in range(200):
        x = arr(ws.step(x, np.zeros(4), 0.01, p), (13,), "step")
    if abs(np.linalg.norm(x[6:10]) - 1) > 1e-12:
        pytest.fail(f"| |q| - 1 | = {abs(np.linalg.norm(x[6:10]) - 1):.1e} after 200 steps",
                    pytrace=False)


def test_step_order():
    """step has global order 4 (halving dt cuts the error about 16x)"""
    p = params()
    f = np.array([2.0, 1.0, 1.8, 1.2])
    x0 = np.concatenate([np.zeros(6), [0, 0, 0, 1.0], [4.0, -3.0, 6.0]])
    ref = ref_propagate(x0, f, 1.0, p)

    def err(n):
        x = x0.copy()
        for _ in range(n):
            x = arr(ws.step(x, f, 1.0 / n, p), (13,), "step")
        return np.linalg.norm(x[[0, 1, 2, 3, 4, 5, 10, 11, 12]] - ref[[0, 1, 2, 3, 4, 5, 10, 11, 12]])
    ratio = err(20) / err(40)
    if not 11 < ratio < 22:
        pytest.fail(f"halving dt reduced the error by {ratio:.1f}x; order 4 gives about 16x",
                    pytrace=False)


def test_torque_free_invariants():
    """With equal rotor thrusts, angular momentum (in N) and rotational energy are conserved"""
    p = params()
    p["J"] = np.diag([2.0e-3, 3.1e-3, 4.6e-3])
    f = np.full(4, 0.5)
    x = np.concatenate([np.zeros(6), rand_quats(1, RNG)[0], [0.4, 5.0, 0.3]])  # near the unstable axis

    def invariants(x):
        A, w = ref_A(x[6:10] / np.linalg.norm(x[6:10])), x[10:13]
        return A.T @ p["J"] @ w, 0.5 * w @ p["J"] @ w
    H0, E0 = invariants(x)
    for _ in range(1250):
        x = arr(ws.step(x, f, 0.004, p), (13,), "step")
    H1, E1 = invariants(x)
    dH = np.linalg.norm(H1 - H0) / np.linalg.norm(H0)
    dE = abs(E1 - E0) / E0
    if dH > 1e-7 or dE > 1e-7:
        pytest.fail(f"after 5 s of tumbling: relative change of H_N {dH:.1e}, of rotational "
                    f"energy {dE:.1e} (limit 1e-7)", pytrace=False)


def test_energy():
    """energy is correct and conserved in free fall with spin"""
    p = odd_params(RNG)
    x = _rand_state(RNG)
    e = float(np.squeeze(ws.energy(x, p)))
    v, w = x[3:6], x[10:13]
    expected = 0.5 * p["m"] * v @ v + 0.5 * w @ p["J"] @ w - p["m"] * p["g"] * x[2]
    if not np.isclose(e, expected, rtol=1e-12, atol=1e-12):
        hint = ""
        if np.isclose(e, expected + 2 * p["m"] * p["g"] * x[2], rtol=1e-12):
            hint = "  Potential energy has the wrong sign: z points down in NED."
        pytest.fail(f"expected {expected:.6f} J, got {e:.6f} J.{hint}", pytrace=False)
    e0 = e
    for _ in range(500):
        x = arr(ws.step(x, np.zeros(4), 0.004, p), (13,), "step")
    e1 = float(np.squeeze(ws.energy(x, p)))
    if abs(e1 - e0) > 1e-8 * max(1.0, abs(e0)):
        pytest.fail(f"energy changed by {e1 - e0:.2e} J in 2 s of free fall (rotors off)",
                    pytrace=False)
