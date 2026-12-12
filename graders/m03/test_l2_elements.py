"""Grader m03.L2 - Classical orbital elements.  SPOILER WARNING: see graders/README.md."""

import numpy as np
import pytest

from graders.m03._support import (MU, TWO_PI, angdiff, arr, fmt, pair, rand_elements,
                                  ref_A_pn, ref_coe2rv, rel, ws)

RNG = np.random.default_rng(3202)
NAMES = ["a", "e", "i", "raan", "argp", "nu"]
X = np.array([1.0, 0.0, 0.0])


def _coe(r, v):
    return arr(ws.rv2coe(r, v, MU), (6,), "rv2coe")


def _angle_in_motion_dir(h, frm, to):
    """Angle from `frm` to `to`, measured positive in the direction of motion (about h)."""
    hh = h / np.linalg.norm(h)
    return np.arctan2(hh @ np.cross(frm, to), frm @ to) % TWO_PI


def _compare(got, expected, label, angle_tol=1e-8):
    if abs(got[0] - expected[0]) > 1e-9 * abs(expected[0]):
        pytest.fail(f"{label}: a = {got[0]:.6e} m, expected {expected[0]:.6e} m", pytrace=False)
    if abs(got[1] - expected[1]) > 1e-9:
        pytest.fail(f"{label}: e = {got[1]:.9f}, expected {expected[1]:.9f}", pytrace=False)
    for k in range(2, 6):
        if not 0.0 <= got[k] < TWO_PI + 1e-12 or (k == 2 and got[k] > np.pi + 1e-12):
            rng_txt = "[0, pi]" if k == 2 else "[0, 2 pi)"
            pytest.fail(f"{label}: {NAMES[k]} = {got[k]:.6f} rad is outside {rng_txt}",
                        pytrace=False)
        if abs(angdiff(got[k], expected[k])) > angle_tol:
            hint = ""
            if abs(angdiff(got[k], TWO_PI - expected[k])) < angle_tol:
                hint = "  The value is mirrored (2 pi - x): a quadrant check is missing or wrong."
            pytest.fail(f"{label}: {NAMES[k]} = {np.degrees(got[k]):.6f} deg, expected "
                        f"{np.degrees(expected[k]):.6f} deg.{hint}", pytrace=False)


def test_dcm_eci_to_pqw():
    """dcm_eci_to_pqw is the passive 3-1-3 rotation (raan, i, argp)"""
    for _ in range(200):
        raan, i, argp = RNG.uniform(0, TWO_PI), RNG.uniform(0, np.pi), RNG.uniform(0, TWO_PI)
        got = arr(ws.dcm_eci_to_pqw(raan, i, argp), (3, 3), "dcm_eci_to_pqw")
        expected = ref_A_pn(raan, i, argp)
        if not np.allclose(got, expected, atol=1e-13):
            hint = ""
            if np.allclose(got, expected.T, atol=1e-13):
                hint = "  It equals the transpose (PQW -> ECI); the passive A_PN is asked for."
            elif np.allclose(got, ref_A_pn(argp, i, raan), atol=1e-13):
                hint = "  raan and argp are in each other's place: check the order of the product."
            pytest.fail(f"raan = {raan:.3f}, i = {i:.3f}, argp = {argp:.3f} rad: wrong matrix."
                        f"{hint}", pytrace=False)


def test_coe2rv():
    """coe2rv matches the perifocal reference for ellipses, circles, hyperbolas"""
    cases = [rand_elements(RNG, (0.0, 0.95)) for _ in range(200)]
    cases += [(7e6, 0.0, 0.9, 1.0, 0.0, 2.0), (4.2164e7, 0.0, 0.0, 0.0, 0.0, 1.0)]
    for _ in range(50):
        e = RNG.uniform(1.05, 3.0)
        nu = RNG.uniform(-0.9, 0.9) * np.arccos(-1 / e)
        cases.append((-RNG.uniform(1e7, 5e7), e, RNG.uniform(0, np.pi), RNG.uniform(0, TWO_PI),
                      RNG.uniform(0, TWO_PI), nu % TWO_PI))
    for el in cases:
        r, v = pair(ws.coe2rv(np.array(el), MU), "coe2rv")
        r_ref, v_ref = ref_coe2rv(*el)
        if rel(r, r_ref) > 1e-12 or rel(v, v_ref) > 1e-12:
            hint = ""
            A = ref_A_pn(el[3], el[2], el[4])
            if rel(r, A @ A @ r_ref) < 1e-9 or rel(r, A.T @ A.T @ r_ref) < 1e-9:
                hint = "  The perifocal vector is rotated with the wrong matrix (transpose?)."
            pytest.fail(f"coe = {fmt(el)}: r = {fmt(r, 1)}, expected {fmt(r_ref, 1)}.{hint}",
                        pytrace=False)


def test_rv2coe_generic():
    """rv2coe recovers random elliptic elements (all quadrants)"""
    for _ in range(400):
        el = rand_elements(RNG, (0.01, 0.95))
        _compare(_coe(*ref_coe2rv(*el)), np.array(el), "ellipse")


def test_rv2coe_quadrants():
    """rv2coe gets the quadrant right for raan, argp and nu beyond 180 deg, and for retrograde orbits"""
    base = np.array([2.0e7, 0.3, 1.0, 1.0, 1.0, 1.0])
    for k in (3, 4, 5):
        for ang in np.radians([10, 100, 190, 280, 350]):
            el = base.copy()
            el[k] = ang
            _compare(_coe(*ref_coe2rv(*el)), el, f"{NAMES[k]} = {np.degrees(ang):.0f} deg")
    for inc in np.radians([95.0, 135.0, 179.0]):
        el = base.copy()
        el[2] = inc
        _compare(_coe(*ref_coe2rv(*el)), el, f"retrograde i = {np.degrees(inc):.0f} deg")


def test_rv2coe_hyperbolic():
    """rv2coe handles hyperbolas (a < 0, e > 1), incoming and outgoing"""
    for _ in range(100):
        e = RNG.uniform(1.05, 4.0)
        nu = RNG.uniform(-0.95, 0.95) * np.arccos(-1 / e)
        el = np.array([-RNG.uniform(1e7, 1e8), e, RNG.uniform(0.05, 3.0), RNG.uniform(0, TWO_PI),
                       RNG.uniform(0, TWO_PI), nu % TWO_PI])
        _compare(_coe(*ref_coe2rv(*el)), el, "hyperbola")


def test_rv2coe_circular_inclined():
    """Circular inclined orbit: argp = 0, nu = argument of latitude"""
    for _ in range(100):
        a, i, raan = RNG.uniform(6.7e6, 4.3e7), RNG.uniform(0.1, 3.0), RNG.uniform(0, TWO_PI)
        u = RNG.uniform(0, TWO_PI)
        split = RNG.uniform(0, TWO_PI)          # how the reference splits u into argp + nu
        r, v = ref_coe2rv(a, 0.0, i, raan, split, (u - split) % TWO_PI)
        got = _coe(r, v)
        if got[1] > 1e-10:
            pytest.fail(f"circular orbit: e = {got[1]:.2e}", pytrace=False)
        if not np.all(np.isfinite(got)):
            pytest.fail(f"circular orbit: non-finite elements {fmt(got)}", pytrace=False)
        _compare(got, np.array([a, got[1], i, raan, 0.0, u]), "circular inclined")


def test_rv2coe_equatorial():
    """Equatorial ellipse (i = 0 and i = 180 deg): raan = 0, argp = true longitude of periapsis"""
    for _ in range(100):
        a, e = RNG.uniform(8e6, 4e7), RNG.uniform(0.01, 0.8)
        i = 0.0 if RNG.random() < 0.5 else np.pi
        el = (a, e, i, RNG.uniform(0, TWO_PI), RNG.uniform(0, TWO_PI), RNG.uniform(0, TWO_PI))
        r, v = ref_coe2rv(*el)
        r_peri, _ = ref_coe2rv(*el[:5], 0.0)
        lonper = _angle_in_motion_dir(np.cross(r, v), X, r_peri)
        got = _coe(r, v)
        if not np.all(np.isfinite(got)):
            pytest.fail(f"equatorial orbit: non-finite elements {fmt(got)}", pytrace=False)
        _compare(got, np.array([a, e, i, 0.0, lonper, el[5]]),
                 f"equatorial {'prograde' if i == 0 else 'retrograde'}")


def test_rv2coe_circular_equatorial():
    """Circular equatorial orbit: raan = argp = 0, nu = true longitude"""
    for _ in range(100):
        a = RNG.uniform(6.7e6, 4.3e7)
        i = 0.0 if RNG.random() < 0.5 else np.pi
        el = (a, 0.0, i, RNG.uniform(0, TWO_PI), RNG.uniform(0, TWO_PI), RNG.uniform(0, TWO_PI))
        r, v = ref_coe2rv(*el)
        truelon = _angle_in_motion_dir(np.cross(r, v), X, r)
        got = _coe(r, v)
        if not np.all(np.isfinite(got)):
            pytest.fail(f"circular equatorial orbit: non-finite elements {fmt(got)}", pytrace=False)
        _compare(got, np.array([a, got[1], i, 0.0, 0.0, truelon]),
                 f"circular equatorial {'prograde' if i == 0 else 'retrograde'}")


def test_round_trip_near_singular():
    """coe2rv(rv2coe(r, v)) returns (r, v), also for near-circular and near-equatorial orbits"""
    cases = []
    for _ in range(300):
        el = list(rand_elements(RNG, (0.0, 0.9)))
        kind = RNG.integers(0, 4)
        if kind == 1:
            el[1] = 10 ** RNG.uniform(-9, -4)
        elif kind == 2:
            el[2] = 10 ** RNG.uniform(-9, -4) * RNG.choice([1, -1]) % np.pi
        elif kind == 3:
            el[1] = 10 ** RNG.uniform(-9, -4)
            el[2] = np.pi - 10 ** RNG.uniform(-9, -4)
        cases.append(el)
    for el in cases:
        r, v = ref_coe2rv(*el)
        coe = _coe(r, v)
        if not np.all(np.isfinite(coe)):
            pytest.fail(f"non-finite elements for state from {fmt(el)}", pytrace=False)
        r2, v2 = pair(ws.coe2rv(coe, MU), "coe2rv")
        er, ev = rel(r2, r), rel(v2, v)
        if er > 1e-9 or ev > 1e-9:
            over = " and ".join(n for n, x in (("position", er), ("velocity", ev)) if x > 1e-9)
            pytest.fail(f"round trip off by {er:.1e} (position) and {ev:.1e} (velocity), "
                        f"relative; limit 1e-9, {over} over it, for elements "
                        f"e = {el[1]:.1e}, i = {el[2]:.1e} rad", pytrace=False)
