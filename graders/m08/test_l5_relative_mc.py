"""Grader m08.L5 - Relative motion and Monte Carlo.
SPOILER WARNING: see graders/README.md.

Frame: RIC (= Hill frame = Vallado RSW; not the course LVLH). x radial
(outward), y in-track (completes the triad, along the velocity for a
circular chief), z cross-track
(along the chief's angular momentum). The CW model is checked against the
matrix exponential of its own linear system and against two numerically
integrated spacecraft.
"""

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.stats import kstest, rayleigh

from graders.m08._support import MU, arr, circular_state, fmt, propagate, ws

RNG = np.random.default_rng(858)


def _A(n):
    A = np.zeros((6, 6))
    A[:3, 3:] = np.eye(3)
    A[3, 0], A[3, 4] = 3 * n ** 2, 2 * n
    A[4, 3] = -2 * n
    A[5, 2] = -n ** 2
    return A


def _ric_matrix(r, v):
    x = r / np.linalg.norm(r)
    z = np.cross(r, v)
    z /= np.linalg.norm(z)
    return np.vstack([x, np.cross(z, x), z])


def test_eci_to_ric_position():
    """eci_to_ric: position components on the radial, in-track and cross-track axes"""
    for _ in range(20):
        rc, vc = circular_state(RNG.uniform(6800e3, 42000e3), RNG.uniform(0, 3),
                                RNG.uniform(0, 6), RNG.uniform(0, 6))
        vc = vc * RNG.uniform(0.95, 1.1)
        rel = RNG.normal(size=3) * 1000
        x = arr(ws.eci_to_ric(rc, vc, rc + rel, vc), (6,), "eci_to_ric")
        exp = _ric_matrix(rc, vc) @ rel
        if not np.allclose(x[:3], exp, atol=1e-6):
            pytest.fail(f"relative position expected {fmt(exp)} m, got {fmt(x[:3])}",
                        pytrace=False)


def test_eci_to_ric_velocity():
    """eci_to_ric: relative velocity is the time derivative of the RIC position"""
    for _ in range(10):
        rc, vc = circular_state(RNG.uniform(6800e3, 20000e3), RNG.uniform(0, 3),
                                RNG.uniform(0, 6), RNG.uniform(0, 6))
        vc = vc * RNG.uniform(0.97, 1.08)
        rd, vd = rc + RNG.normal(size=3) * 2000, vc + RNG.normal(size=3) * 2
        h = 0.5
        pos = []
        for s in (-h, h):
            a, b = propagate(rc, vc, s)
            c, _ = propagate(rd, vd, s)
            pos.append(_ric_matrix(a, b) @ (c - a))
        exp = (pos[1] - pos[0]) / (2 * h)
        x = arr(ws.eci_to_ric(rc, vc, rd, vd), (6,), "eci_to_ric")
        if not np.allclose(x[3:], exp, atol=1e-5):
            hint = ""
            if np.allclose(x[3:], _ric_matrix(rc, vc) @ (vd - vc), atol=1e-5):
                hint = "  The rotation of the RIC frame is missing."
            pytest.fail(f"relative velocity expected {fmt(exp)} m/s, got {fmt(x[3:])}.{hint}",
                        pytrace=False)


def test_cw_stm_linear_system():
    """cw_stm equals expm(A t) for the CW equations"""
    for _ in range(30):
        n = np.sqrt(MU / RNG.uniform(6700e3, 42164e3) ** 3)
        t = RNG.uniform(1, 3) * 2 * np.pi / n * RNG.uniform(0.01, 1)
        Phi = arr(ws.cw_stm(n, t), (6, 6), "cw_stm")
        ref = expm(_A(n) * t)
        if not np.allclose(Phi, ref, rtol=1e-8, atol=1e-8 * np.abs(ref).max()):
            i, j = np.unravel_index(np.abs(Phi - ref).argmax(), ref.shape)
            pytest.fail(f"n = {n:.3e} rad/s, t = {t:.0f} s: element [{i},{j}] is "
                        f"{Phi[i, j]:.6g}, expected {ref[i, j]:.6g}", pytrace=False)


def test_cw_vs_two_spacecraft():
    """CW prediction agrees with two numerically integrated spacecraft (small separation)"""
    a = 6878e3
    n = np.sqrt(MU / a ** 3)
    rc, vc = circular_state(a, 0.9, 0.3, 0.7)
    C = _ric_matrix(rc, vc)
    w = np.cross(rc, vc) / (rc @ rc)
    for x0 in ([200.0, -500.0, 100.0, 0.1, -0.3, 0.05], [0.0, 1000.0, 0.0, 0.0, 0.0, 0.2]):
        x0 = np.array(x0)
        rd = rc + C.T @ x0[:3]
        vd = vc + C.T @ x0[3:] + np.cross(w, rd - rc)
        T = 0.6 * 2 * np.pi / n
        a1, b1 = propagate(rc, vc, T)
        c1, _ = propagate(rd, vd, T)
        true = _ric_matrix(a1, b1) @ (c1 - a1)
        pred = arr(ws.cw_stm(n, T), (6, 6)) @ x0
        if np.linalg.norm(pred[:3] - true) > 5.0:
            pytest.fail(f"start {fmt(x0)}: CW position {fmt(pred[:3])} m, two-body truth "
                        f"{fmt(true)} m (check the axis convention)", pytrace=False)


def test_cw_two_impulse():
    """cw_two_impulse reaches the target point and stops there (CW dynamics)"""
    for _ in range(20):
        n = np.sqrt(MU / RNG.uniform(6700e3, 8000e3) ** 3)
        x0 = np.concatenate([RNG.normal(size=3) * 1000, RNG.normal(size=3)])
        rf = RNG.normal(size=3) * 100
        tof = RNG.uniform(0.1, 0.9) * 2 * np.pi / n
        out = ws.cw_two_impulse(x0, rf, n, tof)
        dv1 = arr(out[0], (3,), "dv1")
        dv2 = arr(out[1], (3,), "dv2")
        xf = expm(_A(n) * tof) @ (x0 + np.concatenate([np.zeros(3), dv1]))
        if np.linalg.norm(xf[:3] - rf) > 1e-6:
            pytest.fail(f"after dv1 = {fmt(dv1)} the chaser ends at {fmt(xf[:3])}, target "
                        f"{fmt(rf)}", pytrace=False)
        if np.linalg.norm(xf[3:] + dv2) > 1e-9:
            pytest.fail(f"after dv2 the relative velocity is {fmt(xf[3:] + dv2)} m/s, not zero",
                        pytrace=False)


def test_execution_error_samples():
    """execution_error_samples: magnitude and pointing statistics are as specified"""
    dv = np.array([0.3, -1.2, 0.5])
    m = np.linalg.norm(dv)
    s_mag, s_ang = 0.02, np.radians(1.0)
    S = arr(ws.execution_error_samples(dv, s_mag, s_ang, 20000, np.random.default_rng(5)),
            (20000, 3), "samples")
    mags = np.linalg.norm(S, axis=1)
    if abs(mags.mean() / m - 1) > 4 * s_mag / np.sqrt(20000):
        pytest.fail(f"mean magnitude {mags.mean():.5f}, nominal {m:.5f}", pytrace=False)
    if abs(mags.std() / m / s_mag - 1) > 0.03:
        pytest.fail(f"magnitude 1-sigma is {mags.std() / m:.4f} of |dv|, expected {s_mag}",
                    pytrace=False)
    ang = np.arccos(np.clip(S @ dv / (mags * m), -1, 1))
    p = kstest(ang, rayleigh(scale=s_ang).cdf).pvalue
    if p < 1e-3:
        pytest.fail(f"pointing angles do not follow two independent N(0, sigma) tilts: mean "
                    f"angle {np.degrees(ang.mean()):.3f} deg, expected "
                    f"{np.degrees(s_ang * np.sqrt(np.pi / 2)):.3f} deg", pytrace=False)
    perp = S - np.outer(S @ dv / m, dv / m)
    c = np.cov(perp.T)
    ev = np.sort(np.linalg.eigvalsh(c))[1:]
    if ev[1] / ev[0] > 1.1:
        pytest.fail("pointing error is not the same in all directions around dv", pytrace=False)


def test_execution_error_samples_rng():
    """execution_error_samples draws only from the rng it is given"""
    dv = np.array([0.0, 0.5, 0.0])
    a = arr(ws.execution_error_samples(dv, 0.01, 0.01, 50, np.random.default_rng(3)), (50, 3))
    b = arr(ws.execution_error_samples(dv, 0.01, 0.01, 50, np.random.default_rng(3)), (50, 3))
    c = arr(ws.execution_error_samples(dv, 0.01, 0.01, 50, np.random.default_rng(4)), (50, 3))
    if not np.array_equal(a, b) or np.array_equal(a, c):
        pytest.fail("same seed must give the same samples, another seed other samples",
                    pytrace=False)


def test_execution_error_cov():
    """execution_error_cov is the linearised covariance of the execution errors"""
    dv = np.array([-0.8, 0.2, 0.4])
    s_mag, s_ang = 0.05, np.radians(2.0)
    P = arr(ws.execution_error_cov(dv, s_mag, s_ang), (3, 3), "execution_error_cov")
    # independent: Monte Carlo of the error model itself
    rng = np.random.default_rng(9)
    N = 200000
    d = dv / np.linalg.norm(dv)
    e1 = np.cross(d, [0, 0, 1.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    tilt = rng.normal(0, s_ang, (N, 1)) * e1 + rng.normal(0, s_ang, (N, 1)) * e2
    S = (1 + rng.normal(0, s_mag, (N, 1))) * np.linalg.norm(dv) * (d + tilt)
    P_mc = np.cov(S.T)
    if not np.allclose(P, P_mc, atol=0.02 * np.abs(P_mc).max()):
        pytest.fail(f"expected about\n{fmt(P_mc)}\ngot\n{fmt(P)}", pytrace=False)


def test_miss_covariance():
    """miss_covariance maps a delta-v covariance to the position covariance at tof"""
    n = np.sqrt(MU / 6878e3 ** 3)
    L = RNG.normal(size=(3, 3)) * 0.01
    P_dv = L @ L.T
    for tof in (600.0, 1800.0, 2700.0):
        P = arr(ws.miss_covariance(n, tof, P_dv), (3, 3), "miss_covariance")
        G = expm(_A(n) * tof)[:3, 3:]
        ref = G @ P_dv @ G.T
        if not np.allclose(P, ref, rtol=1e-8, atol=1e-10 * np.abs(ref).max()):
            pytest.fail(f"tof = {tof:.0f} s: expected\n{fmt(ref)}\ngot\n{fmt(P)}", pytrace=False)


def test_samples_for_zero_failures():
    """samples_for_zero_failures gives the smallest sample size for the claim"""
    for p, c in [(0.01, 0.95), (0.001, 0.99), (0.05, 0.9), (0.0027, 0.95)]:
        n = ws.samples_for_zero_failures(p, c)
        if not float(n).is_integer():
            pytest.fail(f"p = {p}, confidence = {c}: result {n!r} is not a whole number",
                        pytrace=False)
        n = int(n)
        # with zero failures in n runs, a failure probability p is rejected at level c
        if not ((1 - p) ** n <= 1 - c < (1 - p) ** (n - 1)):
            pytest.fail(f"p = {p}, confidence = {c}: n = {n} is not the smallest sample size "
                        "that works", pytrace=False)
