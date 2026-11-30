"""Grader m04.L2 - Secular J2 effects.  SPOILER WARNING: see graders/README.md.

The reference rates come from long numerical two-body + J2 propagations: the
slope of the osculating angles, with the mean a, e, i taken as the averages
of the osculating values over the arc (first-order mean elements).
"""

import functools

import numpy as np
import pytest

from graders.m04._support import (MU, R_E, SUN_RATE, arr, coe2rv, num, ref_propagate,
                                  ref_rhs_fast, rv2coe, ws)

RNG = np.random.default_rng(4402)
DEG = np.pi / 180

# (a, e, i) for the numerical fits; e is large enough to tell p from a
CASES = [(7000e3, 0.2, 50 * DEG), (8000e3, 0.3, 30 * DEG), (7200e3, 0.2, 110 * DEG)]


@functools.lru_cache(maxsize=None)
def _fit(case):
    a, e, i = CASES[case]
    T = 2 * np.pi * np.sqrt(a ** 3 / MU)
    t = np.linspace(0, 5 * 86400.0, int(5 * 86400 / T * 40))
    Y = ref_propagate(ref_rhs_fast, coe2rv(a, e, i, 0.3, 0.5, 0.1), t, rtol=1e-11, atol=1e-6)
    A, E, I, O, W, M = rv2coe(Y)
    rates = [np.polyfit(t, np.unwrap(x), 1)[0] for x in (O, W, M)]
    return A.mean(), E.mean(), I.mean(), np.array(rates)


def _rates(a, e, i):
    return arr(ws.j2_secular_rates(a, e, i), (3,), "j2_secular_rates")


def test_raan_rate_matches_propagation():
    """dRAAN/dt matches 5-day numerical propagations (three orbits)"""
    for case in range(3):
        a, e, i, fit = _fit(case)
        got = _rates(a, e, i)[0]
        if not np.isclose(got, fit[0], rtol=0.015):
            pytest.fail(f"a = {a / 1e3:.1f} km, e = {e:.3f}, i = {i / DEG:.2f} deg: propagation gives "
                        f"{fit[0] / DEG * 86400:.4f} deg/day, you give {got / DEG * 86400:.4f} deg/day",
                        pytrace=False)


def test_argp_rate_matches_propagation():
    """dargp/dt matches 5-day numerical propagations (three orbits)"""
    for case in range(3):
        a, e, i, fit = _fit(case)
        got = _rates(a, e, i)[1]
        if not np.isclose(got, fit[1], rtol=0.015):
            pytest.fail(f"a = {a / 1e3:.1f} km, e = {e:.3f}, i = {i / DEG:.2f} deg: propagation gives "
                        f"{fit[1] / DEG * 86400:.4f} deg/day, you give {got / DEG * 86400:.4f} deg/day",
                        pytrace=False)


def test_mean_anomaly_rate_matches_propagation():
    """dM/dt (mean motion plus its J2 correction) matches a numerical propagation"""
    a, e, i, fit = _fit(1)
    n = np.sqrt(MU / a ** 3)
    got = _rates(a, e, i)[2]
    if not np.isclose(got, fit[2], rtol=1e-3):
        pytest.fail(f"dM/dt = {got:.6e} rad/s, propagation gives {fit[2]:.6e} rad/s "
                    f"(mean motion alone: {n:.6e})", pytrace=False)
    if not np.isclose(got - n, fit[2] - n, rtol=0.02):
        pytest.fail(f"the J2 part of dM/dt is {(got - n):.4e} rad/s, propagation gives "
                    f"{(fit[2] - n):.4e} rad/s", pytrace=False)


def test_rate_identities():
    """the rates vanish where they must and have the right symmetry in inclination"""
    a, e = 7100e3, 0.05
    if abs(_rates(a, e, 90 * DEG)[0]) > 1e-15:
        pytest.fail("dRAAN/dt is not zero for a polar orbit", pytrace=False)
    if _rates(a, e, 45 * DEG)[0] >= 0:
        pytest.fail("dRAAN/dt for a prograde orbit (i = 45 deg) is not negative", pytrace=False)
    ic = np.arccos(np.sqrt(0.2))
    if abs(_rates(a, e, ic)[1]) > 1e-15:
        pytest.fail("dargp/dt is not zero at the critical inclination", pytrace=False)
    for i in RNG.uniform(1, 89, 10) * DEG:
        r1, r2 = _rates(a, e, i), _rates(a, e, np.pi - i)
        if not np.isclose(r1[0], -r2[0], rtol=1e-10):
            pytest.fail("dRAAN/dt(i) is not -dRAAN/dt(180 deg - i)", pytrace=False)
        if not np.isclose(r1[1], r2[1], rtol=1e-10):
            pytest.fail("dargp/dt(i) is not equal to dargp/dt(180 deg - i)", pytrace=False)


def test_rate_scaling():
    """dRAAN/dt and dargp/dt scale with a^(-7/2) and (1 - e^2)^(-2)"""
    i = 40 * DEG
    r0 = _rates(7000e3, 0.0, i)
    r1 = _rates(14000e3, 0.0, i)
    if not np.allclose(r1[:2] / r0[:2], 2 ** -3.5, rtol=1e-9):
        pytest.fail(f"doubling a changes dRAAN/dt by {r1[0] / r0[0]:.5f}", pytrace=False)
    r2 = _rates(7000e3, 0.5, i)
    if not np.allclose(r2[:2] / r0[:2], 0.75 ** -2, rtol=1e-9):
        pytest.fail(f"e = 0.5 changes dRAAN/dt by a factor {r2[0] / r0[0]:.5f} relative to e = 0",
                    pytrace=False)


def test_sun_sync_consistent():
    """sun_sync_inclination is retrograde and gives dRAAN/dt = SUN_RATE"""
    for h in (400e3, 550e3, 800e3, 1200e3):
        i = num(ws.sun_sync_inclination(h), "sun_sync_inclination")
        if not 90 * DEG < i < 110 * DEG:
            pytest.fail(f"h = {h / 1e3:.0f} km: inclination {i / DEG:.3f} deg is outside "
                        "90..110 deg (radians expected)", pytrace=False)
        a = R_E + h
        n = np.sqrt(MU / a ** 3)
        # independent closed-form check on the node rate of a circular orbit
        ref_i = np.arccos(-SUN_RATE / (1.5 * n * 1.08262668e-3 * (R_E / a) ** 2))
        if abs(i - ref_i) > 1e-6:
            pytest.fail(f"h = {h / 1e3:.0f} km: {i / DEG:.4f} deg gives the wrong node rate",
                        pytrace=False)


def test_sun_sync_by_propagation():
    """a circular orbit at sun_sync_inclination(550 km) precesses at 360 deg per year"""
    h = 550e3
    i = num(ws.sun_sync_inclination(h), "sun_sync_inclination")
    a = R_E + h
    T = 2 * np.pi * np.sqrt(a ** 3 / MU)
    # start at u = 45 deg: there the short-period term of a vanishes, so the
    # osculating a equals the mean a to first order in J2
    t = np.linspace(0, 3 * 86400.0, int(3 * 86400 / T * 30))
    Y = ref_propagate(ref_rhs_fast, coe2rv(a, 0.0, i, 0.0, 0.0, np.pi / 4), t, rtol=1e-11, atol=1e-6)
    rate = np.polyfit(t, np.unwrap(rv2coe(Y)[3]), 1)[0]
    if not np.isclose(rate, SUN_RATE, rtol=0.006):
        pytest.fail(f"i = {i / DEG:.3f} deg: the node moves {rate / DEG * 86400:.4f} deg/day, "
                    f"expected {SUN_RATE / DEG * 86400:.4f}", pytrace=False)


def test_secular_rate_fit_wrapped():
    """secular_rate_fit recovers the slope of a wrapped angle with ripple"""
    for _ in range(10):
        t = np.linspace(0, RNG.uniform(1e5, 1e6), 3000)
        rate = RNG.choice([-1, 1]) * RNG.uniform(1e-7, 2e-5)
        ang = 2.0 + rate * t + 1e-3 * np.sin(2 * np.pi * t / 5800)
        wrapped = np.mod(ang, 2 * np.pi) if RNG.uniform() < 0.5 else np.angle(np.exp(1j * ang))
        exp = np.polyfit(t, ang, 1)[0]
        got = num(ws.secular_rate_fit(t, wrapped), "secular_rate_fit")
        if not np.isclose(got, exp, rtol=1e-6, atol=1e-14):
            hint = ""
            if abs(rate * t[-1]) > 2 * np.pi:
                hint = "  The angle wraps several times in this data set."
            pytest.fail(f"true slope {exp:.6e} rad/s, got {got:.6e}.{hint}", pytrace=False)


def test_secular_rate_fit_mean_anomaly():
    """secular_rate_fit handles a fast angle (mean anomaly, many turns)"""
    n = np.sqrt(MU / 7000e3 ** 3)
    t = np.linspace(0, 86400.0, 3000)
    M = np.mod(0.5 + n * t, 2 * np.pi)
    got = num(ws.secular_rate_fit(t, M), "secular_rate_fit")
    if not np.isclose(got, n, rtol=1e-9):
        pytest.fail(f"expected {n:.8e} rad/s, got {got:.8e}", pytrace=False)
