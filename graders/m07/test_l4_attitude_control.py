"""Grader m07.L4 - Attitude control.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot

from graders.m07._support import arr, fail, fmt, rand_quats, ref_A_q, ref_dq, ws, reseed  # noqa: F401 (autouse fixture)

RNG = np.random.default_rng(704)
J_SC = np.diag([10.0, 12.0, 8.0])


def _angle(q, q_ref):
    return Rot.from_matrix((ref_A_q(q) @ ref_A_q(q_ref).T).T).magnitude()


def _ref_rhs(J, torque_fn):
    """Rigid body + M&C quaternion kinematics, written on the DCM-free form
    dq/dt = 1/2 Omega(omega) q, with scipy as the integrator."""
    Ji = np.linalg.inv(J)

    def f(t, x):
        q, w = x[:4], x[4:]
        wx = np.array([[0, w[2], -w[1]], [-w[2], 0, w[0]], [w[1], -w[0], 0]])  # -[w x]
        Om = np.zeros((4, 4))
        Om[:3, :3] = wx
        Om[:3, 3] = w
        Om[3, :3] = -w
        tau = torque_fn(t, q, w)
        return np.r_[0.5 * Om @ q, Ji @ (tau - np.cross(w, J @ w))]
    return f


# ---- the control law ----------------------------------------------------------------

def test_pd_torque_law():
    """quat_pd_torque = -Kp sign(dq4) dq_v - Kd omega with dq = q ⊗ q_ref^-1"""
    for _ in range(200):
        q, q_ref = rand_quats(2, RNG)
        w = RNG.uniform(-0.5, 0.5, 3)
        if RNG.random() < 0.5:
            Kp, Kd = RNG.uniform(0.5, 5), RNG.uniform(0.5, 5)
            KpM, KdM = Kp * np.eye(3), Kd * np.eye(3)
        else:
            Kp, Kd = np.diag(RNG.uniform(0.5, 5, 3)), np.diag(RNG.uniform(0.5, 5, 3))
            KpM, KdM = Kp, Kd
        dq = ref_dq(q, q_ref)
        expected = -KpM @ (np.sign(dq[3]) * dq[:3]) - KdM @ w
        got = arr(ws.quat_pd_torque(q, q_ref, w, Kp, Kd), (3,), "tau")
        if not np.allclose(got, expected, atol=1e-10):
            hint = ""
            dq_b = Rot.from_matrix((ref_A_q(q_ref).T @ ref_A_q(q)).T).as_quat()  # q_ref^-1 ⊗ q
            dq_b = dq_b * np.sign(dq_b[3])
            if dq[3] < 0 and np.allclose(got, -KpM @ dq[:3] - KdM @ w, atol=1e-8):
                hint = "  dq4 < 0 here: the sign(dq4) factor is missing."
            elif np.allclose(got, -KpM @ dq_b[:3] - KdM @ w, atol=1e-8):
                hint = "  The error quaternion uses the wrong product order."
            elif np.allclose(got, KpM @ (np.sign(dq[3]) * dq[:3]) - KdM @ w, atol=1e-8):
                hint = "  The proportional term has the wrong sign."
            fail(f"q = {fmt(q)}, q_ref = {fmt(q_ref)}: tau = {fmt(got)}, expected {fmt(expected)}.{hint}")


def test_pd_torque_double_cover():
    """quat_pd_torque gives the same torque for q and -q"""
    for q, q_ref in zip(rand_quats(100, RNG), rand_quats(100, RNG)):
        w = RNG.uniform(-0.5, 0.5, 3)
        a = arr(ws.quat_pd_torque(q, q_ref, w, 2.0, 3.0), (3,))
        b = arr(ws.quat_pd_torque(-q, q_ref, w, 2.0, 3.0), (3,))
        c = arr(ws.quat_pd_torque(q, -q_ref, w, 2.0, 3.0), (3,))
        if not (np.allclose(a, b, atol=1e-12) and np.allclose(a, c, atol=1e-12)):
            fail("q and -q (or q_ref and -q_ref) give different torques: the sign of dq4 is not handled")


def test_pd_torque_h_and_zero():
    """quat_pd_torque: h overrides sign(dq4), and sign(0) = +1"""
    q_ref = np.array([0.0, 0.0, 0.0, 1.0])
    q = np.array([1.0, 0.0, 0.0, 0.0])          # 180 deg about x: dq4 = 0
    got = arr(ws.quat_pd_torque(q, q_ref, np.zeros(3), 2.0, 1.0), (3,))
    if not np.allclose(got, [-2.0, 0.0, 0.0], atol=1e-12):
        fail(f"at dq4 = 0 expected tau = [-2, 0, 0] (sign(0) = +1), got {fmt(got)}")
    for qq, qr in zip(rand_quats(50, RNG), rand_quats(50, RNG)):
        dq = ref_dq(qq, qr)
        for h in (1, -1):
            got = arr(ws.quat_pd_torque(qq, qr, np.zeros(3), 1.5, 1.0, h=h), (3,))
            if not np.allclose(got, -1.5 * h * dq[:3], atol=1e-10):
                fail(f"with h = {h} the torque must be -Kp h dq_v, whatever the sign of dq4")


def test_pd_torque_gyro_compensation():
    """quat_pd_torque with J adds the gyroscopic term omega x (J omega)"""
    for _ in range(50):
        q, q_ref = rand_quats(2, RNG)
        w = RNG.uniform(-1, 1, 3)
        G = RNG.normal(size=(3, 3))
        J = G @ G.T + np.eye(3)
        a = arr(ws.quat_pd_torque(q, q_ref, w, 2.0, 3.0), (3,))
        b = arr(ws.quat_pd_torque(q, q_ref, w, 2.0, 3.0, J=J), (3,))
        if not np.allclose(b - a, np.cross(w, J @ w), atol=1e-10):
            hint = "  The sign is flipped." if np.allclose(b - a, -np.cross(w, J @ w), atol=1e-10) else ""
            fail(f"tau(J) - tau(no J) = {fmt(b - a)}, expected omega x (J omega) = "
                 f"{fmt(np.cross(w, J @ w))}.{hint}")


def test_hysteresis_sign():
    """hysteresis_sign keeps h inside the band and switches outside it"""
    cases = [  # (dq4, h_prev, delta, expected)
        (0.5, 1, 0.2, 1), (-0.1, 1, 0.2, 1), (-0.2, 1, 0.2, 1), (-0.25, 1, 0.2, -1),
        (0.1, -1, 0.2, -1), (0.25, -1, 0.2, 1), (-0.9, -1, 0.2, -1), (0.0, -1, 0.0, -1),
        (-1e-9, 1, 0.0, -1), (0.3, 1, 0.0, 1),
    ]
    for dq4, h, d, exp in cases:
        got = ws.hysteresis_sign(dq4, h, d)
        if int(np.sign(got)) != exp or abs(abs(float(got)) - 1) > 0:
            fail(f"hysteresis_sign(dq4={dq4}, h_prev={h}, delta={d}) = {got}, expected {exp}")


def test_saturate_torque():
    """saturate_torque limits the norm and keeps the direction"""
    for _ in range(200):
        tau = RNG.normal(size=3) * RNG.uniform(0.01, 5)
        tmax = RNG.uniform(0.1, 2)
        got = arr(ws.saturate_torque(tau, tmax), (3,), "saturated torque")
        n = np.linalg.norm(tau)
        expected = tau if n <= tmax else tau * tmax / n
        if not np.allclose(got, expected, atol=1e-12):
            hint = ""
            if np.allclose(got, np.clip(tau, -tmax, tmax), atol=1e-12):
                hint = "  Per-axis clipping changes the direction."
            fail(f"saturate_torque({fmt(tau)}, {tmax:.3f}) = {fmt(got)}, expected {fmt(expected)}.{hint}")
    if not np.allclose(arr(ws.saturate_torque(np.zeros(3), 1.0)), 0.0):
        fail("saturate_torque(0) must be 0")


# ---- the simulator ---------------------------------------------------------------------

def test_simulate_attitude_vs_reference():
    """simulate_attitude matches scipy's solve_ivp with the same zero-order-hold torque"""
    J = np.array([[0.03, 0.002, 0.0], [0.002, 0.04, 0.001], [0.0, 0.001, 0.05]])
    q0 = rand_quats(1, RNG)[0]
    w0 = np.array([0.4, -0.3, 0.6])
    dt, T = 0.01, 3.0
    calls = []

    def ctrl(t, q, w):
        calls.append(t)
        return np.array([0.002 * np.sin(2 * t), -0.001 * np.cos(3 * t), 0.0015]) - 0.01 * w

    t, q, w, tau = ws.simulate_attitude(J, q0, w0, ctrl, T, dt)
    N = int(round(T / dt))
    t, q, w, tau = arr(t, (N + 1,), "t"), arr(q, (N + 1, 4), "q"), arr(w, (N + 1, 3), "omega"), arr(tau, (N, 3), "tau")
    if len(calls) != N or not np.allclose(calls, np.arange(N) * dt, atol=1e-12):
        fail(f"the controller must be called once per step at t_k = k dt ({N} calls); got {len(calls)} calls")
    for k in range(N):
        tk = ctrl(k * dt, q[k], w[k])
        calls.pop()
        if not np.allclose(tau[k], tk, atol=1e-12):
            fail(f"tau[{k}] = {fmt(tau[k])}, but the controller returns {fmt(tk)} at (t[{k}], q[{k}], omega[{k}])")
    x = np.r_[q0, w0]
    for k in range(N):                     # reference: same torque sequence, scipy integrator
        x = solve_ivp(_ref_rhs(J, lambda *_, tk=tau[k]: tk), (0, dt), x, rtol=1e-12, atol=1e-13).y[:, -1]
        x[:4] /= np.linalg.norm(x[:4])
    qe = min(np.abs(q[-1] - x[:4]).max(), np.abs(q[-1] + x[:4]).max())
    we = np.abs(w[-1] - x[4:]).max()
    if qe > 1e-7 or we > 1e-7:
        hint = ""
        if we > 1e-3:
            hint = "  Check Euler's equation (gyroscopic term) and the integrator."
        fail(f"after {T} s: max |q error| = {qe:.1e}, max |omega error| = {we:.1e} (limit 1e-7).{hint}")


def test_simulate_attitude_conservation():
    """simulate_attitude conserves energy and inertial angular momentum when torque-free"""
    J = np.diag([0.02, 0.03, 0.045])
    q0 = rand_quats(1, RNG)[0]
    w0 = np.array([0.1, 0.9, 0.2])       # near the unstable intermediate axis
    t, q, w, _ = ws.simulate_attitude(J, q0, w0, lambda t, q, w: np.zeros(3), 20.0, 0.01)
    q, w = arr(q), arr(w)
    E = 0.5 * np.einsum("ij,jk,ik->i", w, J, w)
    H_N = np.array([ref_A_q(qk).T @ (J @ wk) for qk, wk in zip(q, w)])
    if np.abs(E - E[0]).max() > 1e-8 * E[0]:
        fail(f"kinetic energy drifts by {np.abs(E - E[0]).max() / E[0]:.1e} (relative)")
    dH = np.abs(H_N - H_N[0]).max() / np.linalg.norm(H_N[0])
    if dH > 1e-7:
        fail(f"inertial angular momentum drifts by {dH:.1e} (relative). Check Euler's equation and the frame of omega in the kinematics.")
    if np.abs(np.linalg.norm(q, axis=1) - 1).max() > 1e-12:
        fail("q is not normalised after each step")


# ---- closed-loop properties (scipy integrator, your control law) -------------------------

class _TooLong(Exception):
    pass


def _closed_loop(q0, w0, q_ref, ctrl, T):
    f = _ref_rhs(J_SC, ctrl)
    calls = [0]

    def g(t, x):
        calls[0] += 1
        if calls[0] > 60000:
            raise _TooLong
        return f(t, x)

    try:
        return solve_ivp(g, (0, T), np.r_[q0, w0], rtol=1e-8, atol=1e-10, max_step=0.5)
    except _TooLong:
        fail("the closed loop does not settle: the motion stays fast and irregular "
             "(the reference integrator needed too many steps)")


def test_closed_loop_converges():
    """PD control drives random attitude errors to zero"""
    for _ in range(4):
        q0, q_ref = rand_quats(2, RNG)
        w0 = RNG.uniform(-0.05, 0.05, 3)

        def ctrl(t, q, w):
            return arr(ws.quat_pd_torque(q / np.linalg.norm(q), q_ref, w, 2.0, 6.0), (3,))

        sol = _closed_loop(q0, w0, q_ref, ctrl, 150.0)
        qf = sol.y[:4, -1] / np.linalg.norm(sol.y[:4, -1])
        err = _angle(qf, q_ref)
        if err > 1e-3 or np.linalg.norm(sol.y[4:, -1]) > 1e-3:
            fail(f"after 150 s the error is {np.degrees(err):.3f} deg, |omega| = "
                 f"{np.linalg.norm(sol.y[4:, -1]):.1e} rad/s (start {np.degrees(_angle(q0, q_ref)):.1f} deg)")


def test_no_unwinding():
    """PD control takes the short way when the initial q has dq4 < 0"""
    q_ref = np.array([0.0, 0.0, 0.0, 1.0])
    e = np.array([1.0, 2.0, -1.0]) / np.sqrt(6)
    ang = np.radians(40)
    q0 = -np.r_[e * np.sin(ang / 2), np.cos(ang / 2)]       # same attitude, dq4 < 0

    def ctrl(t, q, w):
        return arr(ws.quat_pd_torque(q / np.linalg.norm(q), q_ref, w, 2.0, 6.0), (3,))

    sol = _closed_loop(q0, np.zeros(3), q_ref, ctrl, 100.0)
    angles = [_angle(sol.y[:4, k] / np.linalg.norm(sol.y[:4, k]), q_ref) for k in range(sol.y.shape[1])]
    worst = np.degrees(max(angles))
    if worst > 41.0:
        fail(f"start error 40 deg, but the error grows to {worst:.1f} deg: the body unwinds (long way round)")


def test_saturated_slew():
    """a large slew with saturate_torque stays inside the limit and converges"""
    q_ref = np.array([0.0, 0.0, 0.0, 1.0])
    e = np.array([0.3, -0.8, 0.5]) / np.linalg.norm([0.3, -0.8, 0.5])
    q0 = np.r_[e * np.sin(np.radians(150) / 2), np.cos(np.radians(150) / 2)]
    tmax = 0.1
    peak = [0.0]

    def ctrl(t, q, w):
        tau = arr(ws.saturate_torque(ws.quat_pd_torque(q / np.linalg.norm(q), q_ref, w, 2.0, 6.0), tmax), (3,))
        peak[0] = max(peak[0], np.linalg.norm(tau))
        return tau

    sol = _closed_loop(q0, np.zeros(3), q_ref, ctrl, 400.0)
    if peak[0] > tmax * (1 + 1e-9):
        fail(f"|tau| reached {peak[0]:.4f} N m, limit {tmax} N m")
    qf = sol.y[:4, -1] / np.linalg.norm(sol.y[:4, -1])
    if _angle(qf, q_ref) > 1e-3:
        fail(f"150 deg slew with |tau| <= {tmax} N m: error after 400 s is {np.degrees(_angle(qf, q_ref)):.2f} deg")
