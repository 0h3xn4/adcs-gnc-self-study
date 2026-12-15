"""Grader m06.L4 - Multiplicative EKF.  SPOILER WARNING: see graders/README.md.

Truth is simulated with scipy Rotation (active): R_{k+1} = R_k * from_rotvec(omega dt)
is the same motion as A_{k+1} = exp(-[omega dt x]) A_k for the passive A = R^T.
"""

import functools

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.spatial.transform import Rotation as Rot
from scipy.stats import chi2

from graders.m06._support import (arr, body_error, fmt, pair, rand_quats, rand_spd, rand_units,
                                  ref_A_q, ref_compose, ref_dq_rotvec, skew, ws)

RNG = np.random.default_rng(604)


def _same_att(q1, q2, tol):
    return min(np.abs(q1 - q2).max(), np.abs(q1 + q2).max()) < tol


def _prop(q, beta, P, w, dt, sv, su):
    return pair(ws.mekf_propagate(q, beta, P, w, dt, sv, su), [(4,), (3,), (6, 6)],
                "mekf_propagate")


def _upd(q, beta, P, b, r, sig):
    return pair(ws.mekf_update(q, beta, P, b, r, sig), [(4,), (3,), (6, 6)], "mekf_update")


def _van_loan(w_hat, dt, sv, su):
    F = np.zeros((6, 6))
    F[:3, :3] = -skew(w_hat)
    F[:3, 3:] = -np.eye(3)
    G = np.zeros((6, 6))
    G[:3, :3] = -np.eye(3)
    G[3:, 3:] = np.eye(3)
    Qc = np.diag([sv ** 2] * 3 + [su ** 2] * 3)
    E = expm(np.block([[-F, G @ Qc @ G.T], [np.zeros((6, 6)), F.T]]) * dt)
    Phi = E[6:, 6:].T
    return Phi, Phi @ E[:6, 6:]


def test_vector_meas_jacobian_fd():
    """vector_meas_jacobian matches finite differences"""
    h = 1e-6
    for q in rand_quats(200, RNG):
        r = rand_units(1, RNG)[0]
        H = arr(ws.vector_meas_jacobian(q, r), (3, 6), "vector_meas_jacobian")
        J = np.zeros((3, 6))
        for i in range(3):
            e = np.zeros(3)
            e[i] = h
            bp = ref_A_q(ref_compose(ref_dq_rotvec(e), q)) @ r
            bm = ref_A_q(ref_compose(ref_dq_rotvec(-e), q)) @ r
            J[:, i] = (bp - bm) / (2 * h)
        if not np.allclose(H, J, atol=1e-8):
            hint = ""
            if np.allclose(H[:, :3], -J[:, :3], atol=1e-8):
                hint = "  The attitude block has the wrong sign."
            elif np.allclose(H[:, :3], skew(r), atol=1e-8) or np.allclose(H[:, :3], -skew(r)):
                hint = "  It uses the reference-frame vector r, not the predicted body vector."
            elif not np.allclose(H[:, 3:], 0):
                hint = "  The bias does not enter this measurement."
            pytest.fail(f"q = {fmt(q)}, r = {fmt(r)}: wrong H.{hint}\n got {fmt(H)}\n finite "
                        f"differences {fmt(J)}", pytrace=False)


def test_mekf_propagate_attitude():
    """mekf_propagate: q moves with the bias-corrected rate, beta is kept"""
    for q in rand_quats(200, RNG):
        beta, w = RNG.normal(0, 0.01, 3), RNG.uniform(-1, 1, 3)
        dt = RNG.uniform(0.005, 0.5)
        qn, bn, _ = _prop(q, beta, np.eye(6) * 1e-4, w + beta, dt, 1e-3, 1e-5)
        q_exp = ref_compose(ref_dq_rotvec(w * dt), q)
        if not _same_att(qn, q_exp, 1e-9):
            hint = ""
            if _same_att(qn, ref_compose(ref_dq_rotvec((w + beta) * dt), q), 1e-9):
                hint = "  The bias is not removed from the gyro rate."
            elif _same_att(qn, ref_compose(ref_dq_rotvec((w + 2 * beta) * dt), q), 1e-9):
                hint = "  The bias is added, not subtracted."
            elif _same_att(qn, ref_compose(q, ref_dq_rotvec(w * dt)), 1e-9):
                hint = "  The rotation is composed on the wrong side."
            pytest.fail(f"dt = {dt:.3f}: wrong propagated attitude.{hint}", pytrace=False)
        if abs(np.linalg.norm(qn) - 1) > 1e-12:
            pytest.fail("propagated q is not a unit quaternion", pytrace=False)
        if not np.allclose(bn, beta, atol=0):
            pytest.fail("beta changed during propagation", pytrace=False)


def test_mekf_propagate_covariance_no_rotation():
    """mekf_propagate: covariance and process noise exact for zero rate (Van Loan)"""
    for _ in range(50):
        dt = RNG.uniform(0.1, 2.0)
        sv, su = RNG.uniform(1e-4, 1e-2), RNG.uniform(1e-4, 1e-2)
        P0 = rand_spd(6, RNG, 1e-5)
        beta = RNG.normal(0, 0.01, 3)
        _, _, P = _prop(rand_quats(1, RNG)[0], beta, P0, beta.copy(), dt, sv, su)
        Phi, Qd = _van_loan(np.zeros(3), dt, sv, su)
        exp = Phi @ P0 @ Phi.T + Qd
        if not np.allclose(P, exp, rtol=1e-8, atol=1e-14):
            hint = ""
            Phi_w = Phi.copy()
            Phi_w[:3, 3:] *= -1
            if np.allclose(P, Phi_w @ P0 @ Phi_w.T + Qd, rtol=1e-8):
                hint = "  The bias enters the attitude error with the wrong sign."
            elif np.allclose(P, Phi @ P0 @ Phi.T, rtol=1e-8):
                hint = "  The process noise is missing."
            elif np.allclose(P[3:, 3:], exp[3:, 3:], rtol=1e-8) and \
                    np.allclose(P[:3, :3], exp[:3, :3], rtol=1e-3):
                hint = "  Small terms of the attitude process noise are missing."
            elif not np.allclose(P - Phi @ P0 @ Phi.T, Qd, rtol=1e-3):
                hint = "  The discrete process noise is wrong."
            pytest.fail(f"dt = {dt:.2f}, sigma_v = {sv:.1e}, sigma_u = {su:.1e}: wrong P."
                        f"{hint}", pytrace=False)
        if not np.array_equal(P, P.T):
            pytest.fail("P is not exactly symmetric", pytrace=False)


def test_mekf_propagate_covariance_rotation():
    """mekf_propagate: the attitude covariance turns with the body rate"""
    for _ in range(50):
        dt = 0.02
        w = rand_units(1, RNG)[0] * 0.5          # |omega| dt = 0.01 rad
        P0 = np.zeros((6, 6))
        P0[:3, :3] = np.diag([1e-2, 1e-4, 1e-6])
        P0[:3, :3] = (lambda U: U @ P0[:3, :3] @ U.T)(Rot.random(random_state=RNG).as_matrix())
        beta = RNG.normal(0, 0.01, 3)
        _, _, P = _prop(rand_quats(1, RNG)[0], beta, P0, w + beta, dt, 0.0, 0.0)
        Phi, _ = _van_loan(w, dt, 0, 0)
        exp = Phi @ P0 @ Phi.T
        if np.abs(P - exp).max() > 1e-3 * np.abs(exp).max():
            hint = ""
            if np.abs(P - P0).max() < 1e-3 * np.abs(exp).max():
                hint = "  The covariance does not change at all: the rate term is missing."
            else:
                Phi_m = Phi.copy()
                Phi_m[:3, :3] = Phi[:3, :3].T
                if np.abs(P - Phi_m @ P0 @ Phi_m.T).max() < 1e-3 * np.abs(exp).max():
                    hint = "  It turns the wrong way."
            pytest.fail(f"omega = {fmt(w)}, dt = {dt}: attitude covariance is wrong.{hint}",
                        pytrace=False)


def _ref_update(q, beta, P, b, r, sig):
    """Reference update, written independently (Joseph form, exact reset)."""
    A = ref_A_q(q)
    bh = A @ r
    H = np.hstack([skew(bh), np.zeros((3, 3))])
    R = sig ** 2 * np.eye(3)
    S = H @ P @ H.T + R
    K = P @ H.T @ np.linalg.inv(S)
    dx = K @ (b - bh)
    Pn = (np.eye(6) - K @ H) @ P @ (np.eye(6) - K @ H).T + K @ R @ K.T
    return ref_compose(ref_dq_rotvec(dx[:3]), q), beta + dx[3:], Pn, dx


def test_mekf_update_reference():
    """mekf_update: correction, reset and covariance match the reference"""
    for q in rand_quats(200, RNG):
        beta = RNG.normal(0, 0.01, 3)
        P = rand_spd(6, RNG, 1e-6)
        r = rand_units(1, RNG)[0]
        sig = RNG.uniform(1e-3, 1e-2)
        b_true = ref_A_q(ref_compose(ref_dq_rotvec(RNG.normal(0, 3e-3, 3)), q)) @ r
        b = b_true + sig * RNG.normal(size=3)
        b /= np.linalg.norm(b)
        qn, bn, Pn = _upd(q, beta, P, b, r, sig)
        qe, be, Pe, dx = _ref_update(q, beta, P, b, r, sig)
        if not _same_att(qn, qe, 1e-6):
            hint = ""
            if _same_att(qn, ref_compose(q, ref_dq_rotvec(dx[:3])), 1e-6):
                hint = "  The correction is composed on the wrong side."
            elif _same_att(qn, ref_compose(ref_dq_rotvec(-dx[:3]), q), 1e-6):
                hint = "  The correction has the wrong sign."
            elif _same_att(qn, q, 1e-9):
                hint = "  q is not reset with the correction."
            pytest.fail(f"wrong updated attitude.{hint}", pytrace=False)
        if abs(np.linalg.norm(qn) - 1) > 1e-12:
            pytest.fail("updated q is not a unit quaternion", pytrace=False)
        if not np.allclose(bn, be, atol=1e-10, rtol=1e-6):
            hint = "  beta is not corrected." if np.allclose(bn, beta) else ""
            pytest.fail(f"wrong updated bias.{hint}", pytrace=False)
        if not np.allclose(Pn, Pe, rtol=1e-6, atol=1e-14):
            pytest.fail("wrong updated covariance", pytrace=False)
        if not np.allclose(Pn, Pn.T, rtol=0, atol=1e-15 * np.abs(Pn).max()):
            pytest.fail("updated P is not symmetric", pytrace=False)


# ---- closed-loop Monte Carlo ---------------------------------------------------

DT, SV, SU, SIG, T_END, UPD = 0.2, 1e-3, 3e-5, 0.01, 200.0, 5
R_REF = np.array([[1.0, 0.0, 0.0], [0.0, 0.6, 0.8]])


def _run(seed, att0_deg=5.0, bias0_deg=0.3):
    """Closed loop with the learner's filter. Returns [(err, P)] every 5 s and at the end."""
    rng = np.random.default_rng(seed)
    n = int(T_END / DT)
    t = np.arange(n) * DT
    w_true = np.c_[0.05 * np.sin(0.05 * t + 1), 0.04 * np.cos(0.03 * t),
                   0.03 * np.sin(0.02 * t + 2)]
    R_true = Rot.random(random_state=rng)
    beta = rng.normal(0, np.radians(bias0_deg), 3)
    s0 = np.radians(att0_deg)
    q_est = (R_true * Rot.from_rotvec(-rng.normal(0, s0, 3))).as_quat()
    b_est = np.zeros(3)
    P = np.diag([s0 ** 2] * 3 + [np.radians(bias0_deg) ** 2] * 3)
    out = []
    for k in range(n):
        if k % UPD == 0:
            for r in R_REF:
                b = R_true.inv().apply(r) + SIG * rng.normal(size=3)
                q_est, b_est, P = _upd(q_est, b_est, P, b / np.linalg.norm(b), r, SIG)
        if k % 25 == 0 or k == n - 1:
            out.append((np.r_[body_error(R_true.as_quat(), q_est), beta - b_est], P.copy()))
        if k == n - 1:
            break
        w_meas = w_true[k] + beta + SV / np.sqrt(DT) * rng.normal(size=3)
        R_true = R_true * Rot.from_rotvec(w_true[k] * DT)
        beta = beta + SU * np.sqrt(DT) * rng.normal(size=3)
        q_est, b_est, P = _prop(q_est, b_est, P, w_meas, DT, SV, SU)
    return out


@functools.lru_cache(maxsize=1)
def _monte_carlo(M=15):
    out = []
    for i in range(M):
        out.append(_run(6040 + i))
    return out


def test_mekf_consistency():
    """MEKF is consistent: average NEES inside chi-square bounds (15-run Monte Carlo)"""
    runs = _monte_carlo()
    M = len(runs)
    nees = np.array([[e @ np.linalg.solve(P, e) for e, P in run] for run in runs])
    avg = nees.mean(axis=0)[2:]                  # skip the first 10 s
    lo, hi = chi2.ppf([0.005, 0.995], 6 * M) / M
    inside = np.mean((avg > lo) & (avg < hi))
    if inside < 0.8:
        med = np.median(avg)
        side = "the filter is overconfident" if med > hi else \
            "the filter is too pessimistic" if med < lo else "erratic"
        pytest.fail(f"average NEES inside the 99% band at {100 * inside:.0f}% of the check times "
                    f"(median {med:.2f}, band {lo:.2f}..{hi:.2f}, expected value 6): {side}.",
                    pytrace=False)


def test_mekf_bias_estimate():
    """MEKF estimates the gyro bias within its 3-sigma bounds"""
    runs = _monte_carlo()
    final = np.array([run[-1][0] for run in runs])
    Ps = np.array([run[-1][1] for run in runs])
    db = final[:, 3:]
    s = np.sqrt(np.diagonal(Ps, axis1=1, axis2=2)[:, 3:])
    frac = np.mean(np.abs(db) < 3 * s)
    rms = np.sqrt(np.mean(db ** 2))
    if frac < 0.9 or rms > 2 * np.sqrt(np.mean(s ** 2)):
        pytest.fail(f"after {T_END:.0f} s: bias error RMS {np.degrees(rms) * 3600:.2f} deg/h, "
                    f"predicted 1-sigma {np.degrees(np.sqrt(np.mean(s ** 2))) * 3600:.2f} deg/h; "
                    f"{100 * frac:.0f}% of the components inside 3 sigma.", pytrace=False)


def test_mekf_converges_from_large_error():
    """MEKF converges from large initial errors (1 sigma per axis: 30 deg attitude, 1 deg/s bias)"""
    for seed in (91, 92, 93):
        e, P = _run(seed, att0_deg=30.0, bias0_deg=1.0)[-1]
        att = np.degrees(np.linalg.norm(e[:3]))
        if not np.isfinite(att) or att > 1.0:
            pytest.fail(f"attitude error {att:.2f} deg after {T_END:.0f} s (seed {seed})",
                        pytrace=False)
        if e[:3] @ np.linalg.solve(P[:3, :3], e[:3]) > chi2.ppf(0.9999, 3):
            pytest.fail(f"final attitude error {att:.3f} deg is far outside the filter's "
                        "own covariance", pytrace=False)
