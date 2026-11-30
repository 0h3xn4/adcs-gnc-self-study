"""Grader m08.L3 - Initial orbit determination.  SPOILER WARNING: see graders/README.md.

Observations are synthetic and noiseless. The grader makes them by
integrating a known orbit numerically and by rotating the ground site with
the Earth. Your answer is compared with the known orbit.
"""

import numpy as np
import pytest

from graders.m08._support import (MU, W_E, arr, circular_state, fmt, propagate, site_state,
                                  ws)

RNG = np.random.default_rng(838)


def _rz(x):
    return np.array([[np.cos(x), -np.sin(x), 0], [np.sin(x), np.cos(x), 0], [0, 0, 1]])


def _rx(x):
    return np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])


def _state_from_elements(a, e, inc, raan, argp, nu):
    p = a * (1 - e * e)
    Q = _rz(raan) @ _rx(inc) @ _rz(argp)
    r = Q @ (p / (1 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0.0]))
    v = Q @ (np.sqrt(MU / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0]))
    return r, v


def test_radec_to_los():
    """radec_to_los gives the unit vector for right ascension and declination"""
    for _ in range(50):
        ra, dec = RNG.uniform(-np.pi, 2 * np.pi), RNG.uniform(-np.pi / 2, np.pi / 2)
        u = arr(ws.radec_to_los(ra, dec), (3,), "radec_to_los")
        if abs(np.linalg.norm(u) - 1) > 1e-12:
            pytest.fail("result is not a unit vector", pytrace=False)
        if not (np.isclose(np.arcsin(u[2]), dec, atol=1e-12)
                and np.isclose(np.cos(np.arctan2(u[1], u[0]) - ra), 1.0, atol=1e-12)):
            pytest.fail(f"ra = {ra:.4f}, dec = {dec:.4f} rad: got {fmt(u)}; declination is "
                        "measured from the equator, right ascension from +x towards +y",
                        pytrace=False)


def test_gibbs():
    """gibbs recovers v2 from three widely spaced positions (elliptic orbits)"""
    for _ in range(20):
        r0, v0 = circular_state(RNG.uniform(6800e3, 40000e3), RNG.uniform(0, 3),
                                RNG.uniform(0, 6), RNG.uniform(0, 6))
        v0 = v0 * RNG.uniform(0.85, 1.2) + RNG.normal(size=3) * 100
        a = -MU / (2 * (v0 @ v0 / 2 - MU / np.linalg.norm(r0)))
        period = 2 * np.pi * np.sqrt(a ** 3 / MU)
        t = np.sort(RNG.uniform(0.05, 0.6, 3)) * period
        if min(np.diff(t)) < 0.05 * period:
            continue
        r1, _ = propagate(r0, v0, t[0])
        r2, v2 = propagate(r0, v0, t[1])
        r3, _ = propagate(r0, v0, t[2])
        got = arr(ws.gibbs(r1, r2, r3, MU), (3,), "gibbs")
        if np.linalg.norm(got - v2) > 1e-7 * np.linalg.norm(v2):
            pytest.fail(f"v2 expected {fmt(v2)}, got {fmt(got)} m/s", pytrace=False)


def test_gibbs_hyperbolic():
    """gibbs also works on a hyperbolic trajectory"""
    r0, v0 = circular_state(7000e3, 0.3, 1.0, 0.0)
    v0 = v0 * 1.5
    r1, _ = propagate(r0, v0, -600.0)
    r3, _ = propagate(r0, v0, 900.0)
    got = arr(ws.gibbs(r1, r0, r3, MU), (3,), "gibbs")
    if np.linalg.norm(got - v0) > 1e-7 * np.linalg.norm(v0):
        pytest.fail(f"v2 expected {fmt(v0)}, got {fmt(got)} m/s", pytrace=False)


def test_gibbs_rejects_noncoplanar():
    """gibbs raises ValueError when the three vectors are clearly not coplanar"""
    r0, v0 = circular_state(8000e3, 0.7, 0.4, 0.2)
    r1, _ = propagate(r0, v0, 900.0)
    r3, _ = propagate(r0, v0, 1800.0)
    h = np.cross(r0, v0)
    r3_bad = r3 + 0.05 * np.linalg.norm(r3) * h / np.linalg.norm(h)
    try:
        ws.gibbs(r0, r1, r3_bad, MU)
    except ValueError:
        return
    pytest.fail("no ValueError for vectors about 3 deg out of plane", pytrace=False)


def test_herrick_gibbs():
    """herrick_gibbs is accurate for closely spaced, unequally spaced positions"""
    for _ in range(10):
        r0, v0 = circular_state(RNG.uniform(6700e3, 8000e3), RNG.uniform(0, 2),
                                RNG.uniform(0, 6), RNG.uniform(0, 6))
        v0 = v0 * RNG.uniform(0.98, 1.05)
        t1, t2, t3 = 0.0, RNG.uniform(40, 60), 0.0
        t3 = t2 + RNG.uniform(40, 60)
        r1, _ = propagate(r0, v0, t1)
        r2, v2 = propagate(r0, v0, t2)
        r3, _ = propagate(r0, v0, t3)
        got = arr(ws.herrick_gibbs(r1, r2, r3, t1, t2, t3, MU), (3,), "herrick_gibbs")
        err = np.linalg.norm(got - v2)
        if err > 0.02:
            hint = ""
            naive = (r3 - r1) / (t3 - t1)
            if np.linalg.norm(got - naive) < 1e-6:
                hint = "  This is a plain central difference; it ignores gravity."
            pytest.fail(f"spacing {t2 - t1:.0f} s / {t3 - t2:.0f} s: velocity error {err:.3f} m/s "
                        f"(limit 0.02 m/s).{hint}", pytrace=False)


def test_herrick_gibbs_time_offset():
    """herrick_gibbs depends only on time differences (any epoch)"""
    r0, v0 = circular_state(7000e3, 0.9, 1.0, 2.0)
    r1, _ = propagate(r0, v0, 0.0)
    r2, v2 = propagate(r0, v0, 45.0)
    r3, _ = propagate(r0, v0, 95.0)
    base = arr(ws.herrick_gibbs(r1, r2, r3, 0.0, 45.0, 95.0, MU), (3,))
    shifted = arr(ws.herrick_gibbs(r1, r2, r3, 1e5, 1e5 + 45.0, 1e5 + 95.0, MU), (3,))
    if np.linalg.norm(base - shifted) > 1e-6:
        pytest.fail("the result changes when all times are shifted by the same amount",
                    pytrace=False)


# Gauss cases: (a, e, i, RAAN, argp, nu2, t2, dlat, dlon, dt1, dt3). Each has one
# positive real root of the eighth-degree polynomial.
_GAUSS = [
    (26560e3, 0.01, 0.96, 1.0, 0.5, 0.3, 5000.0, 0.05, -0.1, 600.0, 700.0),
    (42164e3, 0.001, 0.1, 2.0, 0.0, 1.0, 8000.0, 0.1, 0.1, 1800.0, 1800.0),
    (7200e3, 0.02, 0.9, 0.5, 1.0, 2.0, 3000.0, 0.05, 0.05, 60.0, 90.0),
    (12000e3, 0.15, 0.5, 4.0, 2.0, 0.5, 1000.0, -0.1, 0.05, 300.0, 240.0),
    (8000e3, 0.05, 1.7, 1.0, 0.3, 3.0, 2000.0, 0.0, 0.1, 120.0, 120.0),
]


def _gauss_obs(a, e, inc, raan, argp, nu2, t2, dlat, dlon, dt1, dt3):
    r2, v2 = _state_from_elements(a, e, inc, raan, argp, nu2)
    lat = np.arcsin(r2[2] / np.linalg.norm(r2)) + dlat
    lon = np.arctan2(r2[1], r2[0]) - W_E * t2 + dlon
    ts = np.array([t2 - dt1, t2, t2 + dt3])
    L, S = [], []
    for t in ts:
        r, _ = propagate(r2, v2, t - t2)
        s, _ = site_state(lat, lon, t)
        L.append((r - s) / np.linalg.norm(r - s))
        S.append(s)
    return np.array(L), np.array(S), ts, r2, v2


def _run_gauss(case):
    L, S, ts, r2, v2 = _gauss_obs(*case)
    out = ws.gauss_angles(L, S, ts, MU)
    return (arr(out[0], (3,), "gauss_angles r2"), arr(out[1], (3,), "gauss_angles v2"),
            L, S, ts, r2, v2)


@pytest.mark.parametrize("k,label", [(0, "MEO"), (1, "GEO"), (3, "eccentric")])
def test_gauss_angles(k, label):
    """gauss_angles recovers the orbit from three noiseless angle observations"""
    r, v, _, _, _, r2, v2 = _run_gauss(_GAUSS[k])
    if np.linalg.norm(r - r2) > 10.0 or np.linalg.norm(v - v2) > 0.01:
        pytest.fail(f"position error {np.linalg.norm(r - r2):.1f} m (limit 10 m), velocity error "
                    f"{np.linalg.norm(v - v2):.4f} m/s (limit 0.01 m/s)", pytrace=False)


def test_gauss_angles_leo_short_arc():
    """gauss_angles on short LEO arcs (60 s to 120 s between observations)"""
    for k in (2, 4):
        r, v, _, _, _, r2, v2 = _run_gauss(_GAUSS[k])
        if np.linalg.norm(r - r2) > 10.0 or np.linalg.norm(v - v2) > 0.01:
            pytest.fail(f"case {k}: position error {np.linalg.norm(r - r2):.1f} m, velocity "
                        f"error {np.linalg.norm(v - v2):.4f} m/s", pytrace=False)


def test_gauss_reproduces_observations():
    """the gauss_angles orbit reproduces the observed lines of sight at t1 and t3"""
    r, v, L, S, ts, _, _ = _run_gauss(_GAUSS[3])
    for j in (0, 2):
        rj, _ = propagate(r, v, ts[j] - ts[1])
        u = (rj - S[j]) / np.linalg.norm(rj - S[j])
        ang = np.arccos(np.clip(u @ L[j], -1, 1))
        if ang > 1e-6:
            pytest.fail(f"observation {j + 1}: line of sight off by {np.degrees(ang) * 3600:.2f} "
                        "arcsec", pytrace=False)
