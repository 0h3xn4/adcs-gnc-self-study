"""Grader m06.L2 - Sensor models and Allan variance.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest
from scipy.spatial.transform import Rotation as Rot

from graders.m06._support import arr, body_error, fmt, pair, rand_quats, ref_A_q, ws

RNG = np.random.default_rng(602)


def _gyro(n, dt, sv, su, b0=None, w=None, seed=0):
    w = np.zeros((n, 3)) if w is None else w
    b0 = np.zeros(3) if b0 is None else b0
    return pair(ws.simulate_gyro(w, dt, sv, su, b0, np.random.default_rng(seed)),
                [(n, 3), (n, 3)], "simulate_gyro")


def _ratio_hint(r, dt):
    if np.isclose(r, dt, rtol=0.05):
        return "  The noise scales the wrong way with dt."
    if np.isclose(r, np.sqrt(dt), rtol=0.05) or np.isclose(r, 1 / np.sqrt(dt), rtol=0.05):
        return "  The noise does not depend on dt correctly."
    return ""


def test_gyro_white_noise():
    """simulate_gyro: white noise has the right standard deviation for each dt"""
    sv = 2e-3
    for dt in [0.005, 0.1, 2.0]:
        meas, bias = _gyro(20000, dt, sv, 0.0, seed=1)
        std = (meas - bias).std(axis=0)
        exp = sv / np.sqrt(dt)
        if not np.allclose(std, exp, rtol=0.04):
            r = std.mean() / exp
            pytest.fail(f"dt = {dt}: white noise std {fmt(std)} rad/s, expected {exp:.4g} "
                        f"for sigma_v = {sv} rad/s^0.5.{_ratio_hint(r, dt)}", pytrace=False)


def test_gyro_bias_walk():
    """simulate_gyro: bias starts at b0 and random-walks with the right step size"""
    su = 1e-4
    b0 = np.array([0.01, -0.02, 0.005])
    for dt in [0.01, 0.5]:
        _, bias = _gyro(20000, dt, 0.0, su, b0=b0, seed=2)
        if not np.allclose(bias[0], b0, atol=1e-15):
            pytest.fail(f"bias[0] = {fmt(bias[0])}, expected b0 = {fmt(b0)}", pytrace=False)
        std = np.diff(bias, axis=0).std(axis=0)
        exp = su * np.sqrt(dt)
        if not np.allclose(std, exp, rtol=0.04):
            r = std.mean() / exp
            pytest.fail(f"dt = {dt}: bias step std {fmt(std)}, expected {exp:.4g} for "
                        f"sigma_u = {su} rad/s^1.5.{_ratio_hint(r, dt)}", pytrace=False)


def test_gyro_structure():
    """simulate_gyro: truth is added, noise is white, axes are independent"""
    n, dt = 20000, 0.01
    t = np.arange(n) * dt
    w = np.c_[np.sin(t), 0.5 * np.cos(2 * t), 0.1 * t]
    meas, bias = _gyro(n, dt, 1e-3, 1e-4, b0=np.array([0.1, 0.2, 0.3]), w=w, seed=3)
    v = meas - bias - w
    if np.abs(v.mean(axis=0)).max() > 5 * 1e-2 / np.sqrt(n):
        pytest.fail(f"meas - bias - omega_true has mean {fmt(v.mean(axis=0))}: the true rate "
                    "or the bias is not added as specified", pytrace=False)
    lag1 = [np.corrcoef(v[:-1, i], v[1:, i])[0, 1] for i in range(3)]
    if max(np.abs(lag1)) > 0.05:
        pytest.fail(f"white noise is correlated in time (lag-1 correlation {fmt(lag1)})",
                    pytrace=False)
    c = np.corrcoef(np.diff(bias, axis=0).T)
    if np.abs(c - np.eye(3)).max() > 0.05:
        pytest.fail("bias steps of different axes are correlated", pytrace=False)
    if np.abs(np.corrcoef(v.T) - np.eye(3)).max() > 0.05:
        pytest.fail("white noise of different axes is correlated", pytrace=False)


# ---- Allan variance ---------------------------------------------------------

def _ref_adev(y, dt, m):
    c = np.r_[0.0, np.cumsum(y)]
    out = []
    for mm in m:
        avg = (c[mm:] - c[:-mm]) / mm                   # all overlapping cluster means
        d = avg[mm:] - avg[:-mm]
        out.append(np.sqrt(0.5 * np.mean(d ** 2)))
    return np.array(out)


def _adev(y, dt, m):
    taus, adev = pair(ws.allan_deviation(y, dt, m), [(len(m),), (len(m),)], "allan_deviation")
    if not np.allclose(taus, m * dt):
        pytest.fail(f"taus = {fmt(taus)}, expected m * dt = {fmt(m * dt)}", pytrace=False)
    return adev


def test_allan_matches_reference():
    """allan_deviation equals the overlapping estimator"""
    for n, dt in [(1000, 0.01), (5001, 0.2)]:
        y = RNG.normal(size=n) + np.cumsum(RNG.normal(size=n)) * 0.01
        m = np.array([1, 2, 3, 7, 50, 100, (n - 1) // 2])
        got = _adev(y, dt, m)
        exp = _ref_adev(y, dt, m)
        if not np.allclose(got, exp, rtol=1e-9):
            hint = ""
            k = np.argmax(np.abs(got / exp - 1))
            if np.isclose(got[k], exp[k] ** 2, rtol=1e-6):
                hint = "  It looks like the Allan VARIANCE, not the deviation."
            elif np.allclose(got[0], exp[0], rtol=1e-9):
                hint = ("  m = 1 is right, larger m are not: use all overlapping clusters, "
                        "and divide by the right number of terms.")
            pytest.fail(f"N = {n}, dt = {dt}: wrong Allan deviation.{hint}\n m = {fmt(m)}\n "
                        f"got {fmt(got)}\n expected {fmt(exp)}", pytrace=False)


def _slope(taus, adev):
    return np.polyfit(np.log(taus), np.log(adev), 1)[0]


def test_allan_white_noise():
    """Allan deviation of white rate noise: slope -1/2, value N at tau = 1 s"""
    dt, N = 0.01, 3e-3
    y = N / np.sqrt(dt) * np.random.default_rng(21).normal(size=200000)
    m = np.unique(np.logspace(0, 3, 25).astype(int))
    adev = _adev(y, dt, m)
    s = _slope(m * dt, adev)
    at1 = adev[np.argmin(np.abs(m * dt - 1.0))]
    if abs(s + 0.5) > 0.05 or abs(at1 / N - 1) > 0.08:
        pytest.fail(f"white noise with N = {N}: slope {s:.3f} (expected -0.5), sigma(1 s) "
                    f"= {at1:.3e} (expected {N:.1e})", pytrace=False)


def test_allan_random_walk():
    """Allan deviation of rate random walk: slope +1/2 and the right level"""
    dt, K = 0.01, 2e-4
    y = np.cumsum(K * np.sqrt(dt) * np.random.default_rng(22).normal(size=200000))
    m = np.unique(np.logspace(1.5, 2.7, 12).astype(int))
    adev = _adev(y, dt, m)
    s = _slope(m * dt, adev)
    at3 = adev[np.argmin(np.abs(m * dt - 3.0))]
    if abs(s - 0.5) > 0.08 or abs(at3 / K - 1) > 0.12:
        pytest.fail(f"rate random walk with K = {K}: slope {s:.3f} (expected +0.5), level "
                    f"{at3 / K:.3g} times the expected level", pytrace=False)


# ---- vector sensors ---------------------------------------------------------

def test_accel_specific_force():
    """accel_specific_force: at rest and when accelerating"""
    g = np.array([0.0, 0.0, 9.81])
    f = arr(ws.accel_specific_force(np.eye(3), np.zeros(3), g), (3,), "accel_specific_force")
    if not np.allclose(f, [0, 0, -9.81]):
        hint = "  The sign of the gravity term is flipped." if np.allclose(f, [0, 0, 9.81]) else ""
        pytest.fail(f"level and at rest (NED): got {fmt(f)}, expected [0, 0, -9.81].{hint}",
                    pytrace=False)
    for q in rand_quats(100, RNG):
        a = RNG.normal(0, 3, 3)
        A = ref_A_q(q)
        f = arr(ws.accel_specific_force(A, a, g), (3,), "accel_specific_force")
        if not np.allclose(f, A @ (a - g), atol=1e-12):
            hint = "  It is in N components, not B." if np.allclose(f, a - g) else ""
            pytest.fail(f"accelerating case wrong: got {fmt(f)}.{hint}", pytrace=False)


def test_gravity_direction():
    """gravity_direction: unit 'down' vector in B from an accelerometer at rest"""
    for q in rand_quats(100, RNG):
        A = ref_A_q(q)
        scale = RNG.uniform(9.7, 9.9)
        f = -scale * A[:, 2]
        d = arr(ws.gravity_direction(f), (3,), "gravity_direction")
        if not np.allclose(d, A[:, 2], atol=1e-12):
            hint = "  It points up." if np.allclose(d, -A[:, 2]) else \
                "  It is not a unit vector." if not np.isclose(np.linalg.norm(d), 1) else ""
            pytest.fail(f"f_B = {fmt(f)}: got {fmt(d)}, expected {fmt(A[:, 2])}.{hint}",
                        pytrace=False)


def test_mag_model():
    """mag_model: Earth field in B plus hard-iron offset"""
    m_N = np.array([20.0, 1.5, 44.0])
    for q in rand_quats(100, RNG):
        A, hi = ref_A_q(q), RNG.normal(0, 5, 3)
        got = arr(ws.mag_model(A, m_N, hi), (3,), "mag_model")
        if not np.allclose(got, A @ m_N + hi, atol=1e-12):
            hint = "  The attitude is applied as A^T." if np.allclose(got, A.T @ m_N + hi) else ""
            pytest.fail(f"wrong m_B for q = {fmt(q)}.{hint}", pytrace=False)


def test_star_tracker_unit_and_unbiased():
    """star_tracker returns unit quaternions with zero-mean error"""
    q = rand_quats(1, RNG)[0]
    sig = np.radians([5, 5, 40]) / 3600
    e = []
    for k in range(2000):
        qm = arr(ws.star_tracker(q, sig, np.random.default_rng(k)), (4,), "star_tracker")
        if abs(np.linalg.norm(qm) - 1) > 1e-12:
            pytest.fail("q_meas is not a unit quaternion", pytrace=False)
        e.append(body_error(qm, q))
    e = np.array(e)
    if np.any(np.abs(e.mean(axis=0)) > 5 * sig / np.sqrt(len(e))):
        pytest.fail(f"mean error {fmt(np.degrees(e.mean(axis=0)) * 3600)} arcsec is not zero",
                    pytrace=False)


def test_star_tracker_body_frame():
    """star_tracker: error covariance is diag(sigma^2) in BODY axes"""
    q = Rot.from_rotvec([1.2, -0.4, 0.9]).as_quat()
    sig = np.radians([5, 5, 40]) / 3600
    rng = np.random.default_rng(7)
    e = np.array([body_error(arr(ws.star_tracker(q, sig, rng), (4,), "star_tracker"), q)
                  for _ in range(4000)])
    C = np.cov(e.T)
    ok = np.allclose(np.sqrt(np.diag(C)), sig, rtol=0.08) and \
        np.abs(C - np.diag(np.diag(C))).max() < 0.1 * sig.max() ** 2
    if not ok:
        A = ref_A_q(q)
        Cn = A @ np.diag(sig ** 2) @ A.T
        hint = ""
        if np.allclose(C, Cn, rtol=0.2, atol=0.05 * sig.max() ** 2):
            hint = "  The covariance is diag(sigma^2) in the REFERENCE frame, not in body axes."
        elif np.allclose(np.sqrt(np.diag(C)), 2 * sig, rtol=0.08) or \
                np.allclose(np.sqrt(np.diag(C)), sig / 2, rtol=0.08):
            hint = "  Off by a factor 2: check the half angle."
        pytest.fail(f"body-frame error std {fmt(np.sqrt(np.diag(C)) * 206265)} arcsec, "
                    f"expected {fmt(sig * 206265)} arcsec.{hint}", pytrace=False)
