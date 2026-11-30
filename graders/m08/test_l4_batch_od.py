"""Grader m08.L4 - Batch least-squares orbit determination.
SPOILER WARNING: see graders/README.md.

The tracking data are simulated: a LEO satellite, five ground stations on a
spherical Earth that rotates (the station states are inertial), a 10 deg
elevation mask, range and range-rate every 20 s for 4 hours. The STM is
checked against finite differences of a numerically integrated trajectory,
and the covariance against an information matrix the grader builds from
finite differences.
"""

import functools

import numpy as np
import pytest

from graders.m08._support import (MU, R_E, arr, circular_state, fmt, fmt_e, propagate, site_state,
                                  ws)

RNG = np.random.default_rng(848)
SIGMA = np.array([10.0, 0.01])          # range (m), range rate (m/s)
_STATIONS = [(40, -100), (-30, 20), (10, 120), (60, 200), (-20, -60)]


def _truth_x0():
    r, v = circular_state(7000e3, np.radians(51.6), 0.0, 0.0)
    return np.concatenate([r, v + np.array([20.0, 0.0, 0.0])])


@functools.lru_cache(maxsize=None)
def _scenario():
    x0 = _truth_x0()
    tg = np.arange(0.0, 4 * 3600.0 + 1, 20.0)
    Y = propagate(x0[:3], x0[3:], tg[-1], t_eval=tg)
    T, SR, SV, Z = [], [], [], []
    for k, t in enumerate(tg):
        for lat, lon in _STATIONS:
            sr, sv = site_state(np.radians(lat), np.radians(lon), t)
            d = Y[k, :3] - sr
            if d @ sr / (np.linalg.norm(d) * R_E) > np.sin(np.radians(10)):
                dv = Y[k, 3:] - sv
                rho = np.linalg.norm(d)
                T.append(t)
                SR.append(sr)
                SV.append(sv)
                Z.append([rho, d @ dv / rho])
    return x0, np.array(T), np.array(SR), np.array(SV), np.array(Z)


def _call_batch(x0_guess, t, sr, sv, z):
    out = ws.batch_ls(x0_guess, t, sr, sv, z, SIGMA, MU)
    if len(out) != 3:
        pytest.fail("batch_ls must return (x0_hat, P0, rms_history)", pytrace=False)
    return (arr(out[0], (6,), "x0_hat"), arr(out[1], (6, 6), "P0"),
            np.atleast_1d(arr(out[2], name="rms_history")))


def test_gravity_gradient():
    """gravity_gradient equals the Jacobian of the two-body acceleration"""
    for _ in range(30):
        r = RNG.normal(size=3)
        r *= RNG.uniform(6600e3, 50000e3) / np.linalg.norm(r)
        G = arr(ws.gravity_gradient(r, MU), (3, 3), "gravity_gradient")
        h = 1e-4 * np.linalg.norm(r)
        J = np.column_stack([(-MU * (r + h * e) / np.linalg.norm(r + h * e) ** 3
                              + MU * (r - h * e) / np.linalg.norm(r - h * e) ** 3) / (2 * h)
                             for e in np.eye(3)])
        if not np.allclose(G, J, rtol=1e-6, atol=1e-7 * np.abs(J).max()):
            hint = "  Sign flipped." if np.allclose(G, -J, rtol=1e-6) else ""
            pytest.fail(f"r = {fmt(r)} m: expected (1/s^2)\n{fmt_e(J)}\ngot\n{fmt_e(G)}{hint}",
                        pytrace=False)


def test_propagate_with_stm_states():
    """propagate_with_stm: states match numerical integration, Phi(t0, t0) = I"""
    x0 = _truth_x0()
    t = np.array([0.0, 300.0, 1700.0, 5000.0])
    out = ws.propagate_with_stm(x0, t, MU)
    X = arr(out[0], (4, 6), "X")
    Phi = arr(out[1], (4, 6, 6), "Phi")
    if not np.allclose(Phi[0], np.eye(6), atol=1e-12):
        pytest.fail("Phi at the first time is not the identity", pytrace=False)
    for k in range(1, 4):
        r, v = propagate(x0[:3], x0[3:], t[k])
        if np.linalg.norm(X[k, :3] - r) > 1e-2 or np.linalg.norm(X[k, 3:] - v) > 1e-5:
            pytest.fail(f"t = {t[k]:.0f} s: state error {np.linalg.norm(X[k, :3] - r):.2e} m",
                        pytrace=False)


def test_stm_finite_difference():
    """the STM matches central finite differences of the nonlinear trajectory"""
    x0 = _truth_x0()
    x0[3:] *= 1.05
    t = np.array([0.0, 2500.0, 6000.0])
    Phi = arr(ws.propagate_with_stm(x0, t, MU)[1], (3, 6, 6), "Phi")
    steps = np.array([10.0, 10.0, 10.0, 0.01, 0.01, 0.01])
    for k in (1, 2):
        cols = []
        for j in range(6):
            dx = np.zeros(6)
            dx[j] = steps[j]
            p = np.concatenate(propagate((x0 + dx)[:3], (x0 + dx)[3:], t[k]))
            m = np.concatenate(propagate((x0 - dx)[:3], (x0 - dx)[3:], t[k]))
            cols.append((p - m) / (2 * steps[j]))
        F = np.column_stack(cols)
        err = np.abs(Phi[k] - F) / (np.abs(F) + np.abs(F).max(axis=0) * 1e-6)
        if err.max() > 1e-4:
            i, j = np.unravel_index(err.argmax(), err.shape)
            pytest.fail(f"t = {t[k]:.0f} s: Phi[{i},{j}] = {Phi[k][i, j]:.6e}, finite difference "
                        f"{F[i, j]:.6e}", pytrace=False)


def test_stm_symplectic():
    """the STM of the two-body problem is symplectic (Phi^T J Phi = J)"""
    x0 = _truth_x0()
    Phi = arr(ws.propagate_with_stm(x0, np.array([0.0, 4000.0]), MU)[1], (2, 6, 6), "Phi")[1]
    J = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])
    S = Phi.T @ J @ Phi
    if np.abs(S - J).max() > 1e-6 * np.abs(Phi).max() ** 2 * 1e-3:
        pytest.fail(f"max |Phi^T J Phi - J| = {np.abs(S - J).max():.2e}", pytrace=False)


def test_range_rangerate():
    """range_rangerate matches the geometry and the time derivative of the range"""
    x0 = _truth_x0()
    for t in (100.0, 2000.0, 9000.0):
        r, v = propagate(x0[:3], x0[3:], t)
        sr, sv = site_state(0.5, 1.0, t)
        z = arr(ws.range_rangerate(np.concatenate([r, v]), sr, sv), (2,), "range_rangerate")
        h = 0.05
        rp, _ = propagate(x0[:3], x0[3:], t + h)
        rm, _ = propagate(x0[:3], x0[3:], t - h)
        rng_p = np.linalg.norm(rp - site_state(0.5, 1.0, t + h)[0])
        rng_m = np.linalg.norm(rm - site_state(0.5, 1.0, t - h)[0])
        rdot = (rng_p - rng_m) / (2 * h)
        if abs(z[0] - np.linalg.norm(r - sr)) > 1e-6:
            pytest.fail(f"range {z[0]:.3f} m, expected {np.linalg.norm(r - sr):.3f} m",
                        pytrace=False)
        if abs(z[1] - rdot) > 1e-4:
            hint = ("  The station velocity is not used."
                    if abs(z[1] - (r - sr) @ v / np.linalg.norm(r - sr)) < 1e-6 else "")
            pytest.fail(f"range rate {z[1]:.5f} m/s, expected {rdot:.5f} m/s.{hint}",
                        pytrace=False)


def test_range_rangerate_partials():
    """range_rangerate_partials matches finite differences (2 x 6)"""
    for _ in range(20):
        x, v = circular_state(RNG.uniform(6800e3, 9000e3), RNG.uniform(0, 3), RNG.uniform(0, 6),
                              RNG.uniform(0, 6))
        x = np.concatenate([x, v])
        sr, sv = site_state(RNG.uniform(-1, 1), RNG.uniform(0, 6), RNG.uniform(0, 1e4))
        H = arr(ws.range_rangerate_partials(x, sr, sv), (2, 6), "range_rangerate_partials")

        def h_fn(y):
            d, dv = y[:3] - sr, y[3:] - sv
            return np.array([np.linalg.norm(d), d @ dv / np.linalg.norm(d)])

        F = np.column_stack([(h_fn(x + s * e) - h_fn(x - s * e)) / (2 * s)
                             for s, e in zip([1.0] * 3 + [1e-3] * 3, np.eye(6))])
        if not np.allclose(H, F, rtol=1e-5, atol=1e-9):
            pytest.fail(f"expected\n{fmt(F)}\ngot\n{fmt(H)}", pytrace=False)


def test_batch_ls_converges_noiseless():
    """batch_ls converges from a 2 km / 2 m/s error to the true state (noiseless data)"""
    x0, t, sr, sv, z = _scenario()
    guess = x0 + np.array([1500.0, -1000.0, 800.0, 1.5, -1.0, 1.0])
    xh, _, rms = _call_batch(guess, t, sr, sv, z)
    if np.linalg.norm(xh[:3] - x0[:3]) > 0.1 or np.linalg.norm(xh[3:] - x0[3:]) > 1e-4:
        pytest.fail(f"final error {np.linalg.norm(xh[:3] - x0[:3]):.3f} m, "
                    f"{np.linalg.norm(xh[3:] - x0[3:]):.2e} m/s (limits 0.1 m, 1e-4 m/s)",
                    pytrace=False)
    if not (rms[0] > 10 and rms[-1] < 0.01):
        pytest.fail(f"rms history {fmt(rms)}: the first value must show the initial error, "
                    "the last must be near zero for noiseless data", pytrace=False)


def _info_matrix(x):
    """Information matrix from finite-difference sensitivities of the full pipeline."""
    _, t, sr, sv, _ = _scenario()

    def hz(y):
        Y = propagate(y[:3], y[3:], t[-1], t_eval=np.concatenate([[0.0], t]))[1:]
        d = Y[:, :3] - sr
        dv = Y[:, 3:] - sv
        rho = np.linalg.norm(d, axis=1)
        return np.column_stack([rho, np.sum(d * dv, axis=1) / rho])

    cols = []
    for j, s in enumerate([1.0] * 3 + [1e-3] * 3):
        e = np.eye(6)[j] * s
        cols.append(((hz(x + e) - hz(x - e)) / (2 * s) / SIGMA).ravel())
    Hn = np.column_stack(cols)
    return Hn.T @ Hn


def test_batch_ls_covariance():
    """P0 equals the inverse of the information matrix (weights 1/sigma^2)"""
    x0, t, sr, sv, z = _scenario()
    rng = np.random.default_rng(1)
    zn = z + rng.normal(size=z.shape) * SIGMA
    xh, P, rms = _call_batch(x0 + np.array([500.0, 300, -200, 0.3, -0.2, 0.1]), t, sr, sv, zn)
    P_ref = np.linalg.inv(_info_matrix(xh))
    s_got, s_ref = np.sqrt(np.abs(np.diag(P))), np.sqrt(np.diag(P_ref))
    if not np.allclose(s_got, s_ref, rtol=2e-3):
        ratio = s_got / s_ref
        hint = ""
        if np.allclose(ratio, ratio.mean(), rtol=0.05):
            hint = f"  All sigmas are off by about x{ratio.mean():.3g}: check the weights."
        pytest.fail(f"1-sigma of P0: {fmt(s_got)}\nexpected:        {fmt(s_ref)}{hint}",
                    pytrace=False)
    if not np.allclose(P, P.T, atol=1e-9 * np.abs(P).max()):
        pytest.fail("P0 is not symmetric", pytrace=False)
    if not 0.7 < rms[-1] < 1.3:
        pytest.fail(f"final normalised rms = {rms[-1]:.3f}; with sigma-weighted residuals it "
                    "must be near 1 for correct noise", pytrace=False)


def test_batch_ls_consistency():
    """estimation errors are consistent with P0 over several noise draws"""
    x0, t, sr, sv, z = _scenario()
    nees = []
    for seed in range(2, 6):
        rng = np.random.default_rng(seed)
        zn = z + rng.normal(size=z.shape) * SIGMA
        guess = x0 + np.concatenate([rng.normal(size=3) * 1000, rng.normal(size=3)])
        xh, P, _ = _call_batch(guess, t, sr, sv, zn)
        e = xh - x0
        nees.append(float(e @ np.linalg.solve(P, e)))
    # chi-square with 6 dof: 99.9 % point is 22.46
    if max(nees) > 22.46 or np.mean(nees) > 15:
        pytest.fail(f"NEES values {fmt(nees)}: errors are too large for the covariance P0",
                    pytrace=False)
