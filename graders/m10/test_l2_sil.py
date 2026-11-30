"""Grader m10.L2 - Closed-loop SIL.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders.m10._support import (G, GAINS, SENSORS, angle_between, arr, cf_inputs, closed_loop,
                                  fmt, odd_params, params, pid_inputs, rand_pid_gains, rand_quats,
                                  ref_A, ref_cf_step, ref_mixer, ref_pid_step, ref_propagate, tilt,
                                  ws)

RNG = np.random.default_rng(2020)


def _qmul(q, p):
    """A(q (x) p) = A(q) A(p), built from scipy."""
    r = Rot.from_matrix((ref_A(q) @ ref_A(p)).T).as_quat()
    return r


def test_allocate():
    """allocate inverts the mixer when no rotor saturates, and clips to [0, f_max]"""
    _allocate_inverts()
    _allocate_limits()


def _allocate_inverts():
    for _ in range(30):
        p = odd_params(RNG)
        T = RNG.uniform(1.0, 2.0) * p["m"] * p["g"]
        tau = RNG.uniform(-0.02, 0.02, 3) * np.array([1, 1, 0.1])
        f = arr(ws.allocate(T, tau, p), (4,), "allocate")
        got = ref_mixer(p) @ f
        if not np.allclose(got, np.concatenate([[T], tau]), atol=1e-10):
            pytest.fail(f"requested [T, tau] = {fmt(np.concatenate([[T], tau]))}, rotor thrusts "
                        f"{fmt(f)} give {fmt(got)}", pytrace=False)


def _allocate_limits():
    p = params()
    for _ in range(30):
        T = RNG.uniform(0, 40)
        tau = RNG.uniform(-1, 1, 3)
        f = arr(ws.allocate(T, tau, p), (4,), "allocate")
        exact = np.linalg.solve(ref_mixer(p), np.concatenate([[T], tau]))
        if np.any(f < 0) or np.any(f > p["f_max"]):
            pytest.fail(f"T = {T:.2f}, tau = {fmt(tau)}: f = {fmt(f)} is outside [0, f_max]",
                        pytrace=False)
        if not np.allclose(f, np.clip(exact, 0, p["f_max"]), atol=1e-10):
            pytest.fail(f"T = {T:.2f}, tau = {fmt(tau)}: f = {fmt(f)} is not the clipped exact "
                        "solution", pytrace=False)


def _ref_pos(p, v, p_ref, integ, g, dt):
    e = p_ref - p
    integ = np.clip(integ + g["ki"] * e * dt, -g["i_lim"], g["i_lim"])
    a = g["kp"] * e - g["kd"] * v + integ
    n = np.hypot(a[0], a[1])
    if n > g["a_max_xy"]:
        a[:2] *= g["a_max_xy"] / n
    a[2] = np.clip(a[2], -g["a_max_z"], g["a_max_z"])
    return a, integ


def test_position_controller():
    """position_controller follows the contract (PID, integrator clamp, acceleration limits)"""
    g = {"kp": np.array([2.0, 2.5, 4.0]), "kd": np.array([2.2, 3.0, 3.1]),
         "ki": np.array([0.5, 0.3, 2.0]), "i_lim": np.array([0.4, 0.5, 1.0]),
         "a_max_xy": 3.0, "a_max_z": 4.0}
    integ = np.zeros(3)
    integ_ref = np.zeros(3)
    for k in range(300):
        p = RNG.uniform(-1, 1, 3) * (3 if k % 50 < 5 else 0.2)
        v = RNG.uniform(-1, 1, 3)
        p_ref = np.array([0.5, -0.2, -1.0])
        a, integ = ws.position_controller(p, v, p_ref, integ, g, 0.004)
        a = arr(a, (3,), "a_cmd")
        integ = arr(integ, (3,), "integ_new")
        a_ref, integ_ref = _ref_pos(p, v, p_ref, integ_ref, g, 0.004)
        if not (np.allclose(a, a_ref, atol=1e-10) and np.allclose(integ, integ_ref, atol=1e-10)):
            hint = ""
            if np.hypot(a[0], a[1]) > g["a_max_xy"] + 1e-9:
                hint = "  The horizontal limit is not applied."
            elif abs(a[2]) > g["a_max_z"] + 1e-9:
                hint = "  The vertical limit is not applied."
            elif np.any(np.abs(integ) > g["i_lim"] + 1e-12):
                hint = "  The integrator is not clamped."
            pytest.fail(f"step {k}: a_cmd expected {fmt(a_ref)}, got {fmt(a)}; integ expected "
                        f"{fmt(integ_ref)}, got {fmt(integ)}.{hint}", pytrace=False)


def test_thrust_attitude_cmd():
    """thrust_attitude_cmd: thrust plus gravity gives a_cmd, and the heading equals yaw"""
    for _ in range(100):
        m = RNG.uniform(0.3, 2.0)
        a_cmd = np.concatenate([RNG.uniform(-5, 5, 2), [RNG.uniform(-6, 6)]])
        yaw = RNG.uniform(-np.pi, np.pi)
        T, q = ws.thrust_attitude_cmd(a_cmd, yaw, m, G)
        q = arr(q, (4,), "q_cmd")
        T = float(np.squeeze(T))
        if abs(np.linalg.norm(q) - 1) > 1e-9 or q[3] < 0:
            pytest.fail(f"q_cmd = {fmt(q)} is not a unit quaternion with q4 >= 0", pytrace=False)
        A = ref_A(q)
        acc = G * np.array([0, 0, 1.0]) + A.T @ np.array([0, 0, -T]) / m
        if not np.allclose(acc, a_cmd, atol=1e-8):
            hint = ""
            if np.allclose(G * np.array([0, 0, 1.0]) + A @ np.array([0, 0, -T]) / m, a_cmd,
                           atol=1e-8):
                hint = "  q_cmd describes the inverse attitude (A_NB instead of A_BN)."
            pytest.fail(f"a_cmd = {fmt(a_cmd)}, m = {m:.3f}: T and q_cmd give the acceleration "
                        f"{fmt(acc)}.{hint}", pytrace=False)
        xb = A[0]
        head = np.arctan2(xb[1], xb[0])
        if abs(np.angle(np.exp(1j * (head - yaw)))) > 1e-8:
            pytest.fail(f"yaw = {np.degrees(yaw):.1f} deg, but body x points at azimuth "
                        f"{np.degrees(head):.1f} deg", pytrace=False)


def test_attitude_controller():
    """attitude_controller: -k * small error angle, sign-safe for q and -q, zero at zero error"""
    k = np.array([6.0, 7.0, 3.0])
    for q_c in rand_quats(50, RNG):
        dth = RNG.uniform(-1e-4, 1e-4, 3)
        q = _qmul(np.concatenate([dth / 2, [1.0]]) / np.linalg.norm(np.concatenate([dth / 2, [1.0]])), q_c)
        w = arr(ws.attitude_controller(q, q_c, k), (3,), "attitude_controller")
        if not np.allclose(w, -k * dth, atol=1e-10):
            hint = "  Sign flipped." if np.allclose(w, k * dth, atol=1e-10) else ""
            pytest.fail(f"small error dtheta = {fmt(dth)}: expected about {fmt(-k * dth)}, got "
                        f"{fmt(w)}.{hint}", pytrace=False)
        w2 = arr(ws.attitude_controller(-q, q_c, k), (3,), "attitude_controller")
        if not np.allclose(w2, w, atol=1e-10):
            pytest.fail("q and -q (same attitude) give different rate commands: the shortest "
                        "rotation is not used", pytrace=False)
        if not np.allclose(ws.attitude_controller(q_c, q_c, k), 0, atol=1e-12):
            pytest.fail("zero error does not give a zero rate command", pytrace=False)


def test_attitude_loop_converges():
    """attitude_controller drives the attitude to q_cmd from 170 deg away, the short way"""
    k = np.array([5.0, 5.0, 5.0])
    for _ in range(5):
        q_c = rand_quats(1, RNG)[0]
        axis = RNG.normal(size=3)
        axis /= np.linalg.norm(axis)
        q = _qmul(np.concatenate([axis * np.sin(np.radians(85)), [np.cos(np.radians(85))]]), q_c)
        q = -q if RNG.uniform() < 0.5 else q
        path = 0.0
        dt = 0.01
        for _ in range(400):
            w = arr(ws.attitude_controller(q, q_c, k), (3,), "attitude_controller")
            path += np.linalg.norm(w) * dt
            q = Rot.from_matrix((Rot.from_rotvec(w * dt).as_matrix().T @ ref_A(q)).T).as_quat()
        err = angle_between(q, q_c)
        if err > 1e-3:
            pytest.fail(f"error after 4 s is {np.degrees(err):.2f} deg (start 170 deg)", pytrace=False)
        if path > np.radians(200):
            pytest.fail(f"the body turned {np.degrees(path):.0f} deg to correct a 170 deg error "
                        "(unwinding)", pytrace=False)


def test_rate_pid():
    """rate_pid_step matches the gnc.h algorithm over 2000 steps (incl. saturation)"""
    for trial in range(3):
        g = rand_pid_gains(RNG)
        omega, cmd = pid_inputs(RNG, 2000)
        st = ws.rate_pid_reset(omega[0])
        integ, prev = np.zeros(3), omega[0].copy()
        for k in range(2000):
            before = {key: np.array(val, copy=True) for key, val in dict(st).items()}
            tau, st_new = ws.rate_pid_step(st, g, omega[k], cmd[k], 0.004)
            for key in before:
                if not np.array_equal(np.asarray(st[key]), before[key]):
                    pytest.fail("rate_pid_step changed the input state in place", pytrace=False)
            st = st_new
            tau = arr(tau, (3,), "tau")
            tau_ref, integ, prev = ref_pid_step(integ, prev, g, omega[k], cmd[k], 0.004)
            if not np.allclose(tau, tau_ref, atol=1e-12, rtol=0):
                hint = ""
                if np.any(np.abs(tau) > g["u_lim"] + 1e-12):
                    hint = "  The output limit is not applied."
                elif k > 0 and np.allclose(np.asarray(st["integ"]), integ, atol=1e-12) is False:
                    hint = "  The integrator differs (anti-windup or clamp)."
                pytest.fail(f"step {k}: expected tau {fmt(tau_ref)}, got {fmt(tau)}.{hint}",
                            pytrace=False)


def test_complementary_filter():
    """complementary_filter_step matches gnc.h over 2000 steps and pulls a wrong tilt to the truth"""
    _cf_back_to_back()
    _cf_converges()


def _cf_back_to_back():
    q = rand_quats(1, RNG)[0]
    q = q if q[3] > 0 else -q
    q_ref = q.copy()
    gyro, accel = cf_inputs(RNG, 2000)
    for k in range(2000):
        q = arr(ws.complementary_filter_step(q, gyro[k], accel[k], 0.004, 0.05, G, 2.0), (4,),
                "complementary_filter_step")
        q_ref = ref_cf_step(q_ref, gyro[k], accel[k], 0.004, 0.05, G, 2.0)
        if not np.allclose(q, q_ref, atol=1e-9, rtol=0):
            hint = ""
            if np.allclose(q, -q_ref, atol=1e-9):
                hint = "  Sign of q differs: the product order of the spec keeps q4 continuous."
            pytest.fail(f"step {k}: expected {fmt(q_ref)}, got {fmt(q)} (max difference "
                        f"{np.abs(q - q_ref).max():.1e}).{hint}", pytrace=False)


def _cf_converges():
    true_q = np.array([np.sin(np.radians(10)), 0.0, 0.0, np.cos(np.radians(10))])   # 20 deg roll
    f_B = ref_A(true_q) @ np.array([0, 0, -G])
    q = np.array([0, 0, 0, 1.0])
    for _ in range(500):
        q = arr(ws.complementary_filter_step(q, np.zeros(3), f_B, 0.004, 0.02, G, 2.0), (4,))
    err = abs(tilt(q) - tilt(true_q))
    if err > np.radians(0.1) or angle_between(q, true_q) > np.radians(0.1):
        pytest.fail(f"after 500 steps with k = 0.02 the estimate is {np.degrees(angle_between(q, true_q)):.2f} "
                    "deg from the truth", pytrace=False)


def test_closed_loop_hover():
    """REQ hover: grader loop with your GNC holds |p - p_ref| <= 0.1 m per axis under sensor noise"""
    p_ref = np.array([0.0, 0.0, -1.0])
    log = closed_loop(6.0, p_ref, seed=11)
    sel = log["t"] >= 2.0
    err = np.max(np.abs(log["p"][sel] - p_ref), axis=0)
    if np.any(err > 0.1):
        pytest.fail(f"max |p - p_ref| per axis for t >= 2 s = {fmt(err)} m (limit 0.1)", pytrace=False)
    te = max(angle_between(a, b) for a, b in zip(log["q"][::10], log["q_est"][::10]))
    if te > np.radians(2):
        pytest.fail(f"attitude estimate error reached {np.degrees(te):.2f} deg (limit 2)", pytrace=False)


def test_closed_loop_step_and_yaw():
    """REQ step: 1 m north step and 90 deg yaw; within 0.15 m by 3 s, overshoot <= 0.25 m"""
    p_ref = np.array([1.0, 0.0, -1.0])
    x0 = np.concatenate([[0, 0, -1.0], np.zeros(3), [0, 0, 0, 1.0], np.zeros(3)])
    log = closed_loop(5.0, p_ref, seed=12, x0=x0, yaw_ref=np.pi / 2)
    over = log["p"][:, 0].max() - 1.0
    late = np.max(np.abs(log["p"][log["t"] >= 3.0] - p_ref))
    q = log["q"][-1]
    yaw = np.arctan2(ref_A(q)[0, 1], ref_A(q)[0, 0])
    if over > 0.25:
        pytest.fail(f"overshoot {over:.3f} m (limit 0.25)", pytrace=False)
    if late > 0.15:
        pytest.fail(f"max |p - p_ref| for t >= 3 s = {late:.3f} m (limit 0.15)", pytrace=False)
    if abs(yaw - np.pi / 2) > np.radians(5):
        pytest.fail(f"final yaw {np.degrees(yaw):.1f} deg, commanded 90 deg", pytrace=False)


def test_closed_loop_recovery():
    """REQ robustness: 30 deg tilt and 2 rad/s at start, 15% heavier vehicle, uneven motors"""
    p_ref = np.array([0.0, 0.0, -2.0])
    plant = params()
    plant["m"] *= 1.15
    plant["motor_scale"] = np.array([0.97, 1.03, 1.02, 0.96])
    q0 = Rot.from_rotvec([np.radians(30), 0, 0]).inv().as_quat()
    x0 = np.concatenate([p_ref, np.zeros(3), q0, [2.0, -1.0, 1.0]])
    log = closed_loop(6.0, p_ref, seed=13, plant=plant, x0=x0)
    tilts = np.array([tilt(q) for q in log["q"]])
    if tilts.max() > np.radians(60):
        pytest.fail(f"tilt reached {np.degrees(tilts.max()):.0f} deg", pytrace=False)
    if tilts[log["t"] >= 1.5].max() > np.radians(5):
        pytest.fail("tilt still above 5 deg after 1.5 s", pytrace=False)
    late = np.max(np.abs(log["p"][log["t"] >= 5.0] - p_ref))
    if late > 0.1:
        pytest.fail(f"max |p - p_ref| for t >= 5 s = {late:.3f} m (limit 0.1)", pytrace=False)


def test_run_sil_meets_hover_requirement():
    """run_sil: your SIL holds hover within 0.1 m and its log obeys the 6-DOF plant"""
    sc = ws.default_scenario()
    log = ws.run_sil(sc, 5)
    n = int(round(sc["t_end"] / sc["dt"]))
    for key, shape in [("t", (n + 1,)), ("p", (n + 1, 3)), ("v", (n + 1, 3)), ("omega", (n + 1, 3)),
                       ("q", (n + 1, 4)), ("q_est", (n + 1, 4)), ("f", (n, 4))]:
        if key not in log:
            pytest.fail(f"log key {key!r} is missing", pytrace=False)
        arr(log[key], shape, f"log[{key!r}]")
    t, P = np.asarray(log["t"]), np.asarray(log["p"])
    err = np.max(np.abs(P[t >= 3.0] - sc["p_ref"]), axis=0)
    if np.any(err > 0.1):
        pytest.fail(f"hover error per axis for t >= 3 s = {fmt(err)} m (limit 0.1)", pytrace=False)
    pl = sc["plant"]
    for k in RNG.choice(n, 8, replace=False):
        x0 = np.concatenate([log["p"][k], log["v"][k], log["q"][k], log["omega"][k]])
        x1 = ref_propagate(x0, np.asarray(log["f"][k]), sc["dt"], pl)
        got = np.concatenate([log["p"][k + 1], log["v"][k + 1], log["omega"][k + 1]])
        if (not np.allclose(got, np.concatenate([x1[0:6], x1[10:13]]), atol=1e-7)
                or angle_between(log["q"][k + 1], x1[6:10]) > 1e-7):
            pytest.fail(f"step {k}: logged state k+1 does not follow from state k and f[k] "
                        "through the 6-DOF equations", pytrace=False)
    te = max(angle_between(a, b) for a, b in zip(log["q"][::25], log["q_est"][::25]))
    if te > np.radians(2):
        pytest.fail(f"attitude estimate error reached {np.degrees(te):.2f} deg (limit 2)",
                    pytrace=False)


def test_run_sil_deterministic():
    """run_sil: same seed gives an identical log, another seed a different one"""
    sc = ws.default_scenario()
    sc["t_end"] = 1.0
    a, b, c = ws.run_sil(sc, 3), ws.run_sil(sc, 3), ws.run_sil(sc, 4)
    if not all(np.array_equal(np.asarray(a[k]), np.asarray(b[k])) for k in ("p", "q", "q_est", "f")):
        pytest.fail("two runs with the same seed differ", pytrace=False)
    if np.array_equal(np.asarray(a["q_est"]), np.asarray(c["q_est"])):
        pytest.fail("seeds 3 and 4 give the same log: the noise does not use the seed",
                    pytrace=False)
