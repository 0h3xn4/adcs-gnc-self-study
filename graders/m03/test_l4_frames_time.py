"""Grader m03.L4 - Frames and time.  SPOILER WARNING: see graders/README.md.

References: Python's datetime (proleptic Gregorian calendar) for Julian
dates, the IAU-82 GMST polynomial and a published example value (Vallado,
"Fundamentals of Astrodynamics and Applications", GMST example for
1992-08-20 12:14 UT1), scipy rotations, and the reduced-latitude
parametrisation of the WGS-84 ellipsoid.
"""

import datetime as dt

import numpy as np
import pytest

from graders.m03._support import (TWO_PI, angdiff, arr, fmt, rand_elements, ref_A_elem,
                                  ref_coe2rv, scalar, time_limit, ws)

RNG = np.random.default_rng(3404)
A_WGS = 6378137.0
F_WGS = 1.0 / 298.257223563
B_WGS = A_WGS * (1.0 - F_WGS)
W_SIDEREAL = 7.2921158553e-5   # rad/s, rate of GMST (mean sidereal rate)


def _ref_jd(d: dt.datetime) -> float:
    return 2451545.0 + (d - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400.0


def _ref_gmst(jd):
    T = (jd - 2451545.0) / 36525.0
    s = 67310.54841 + (876600 * 3600 + 8640184.812866) * T + 0.093104 * T ** 2 - 6.2e-6 * T ** 3
    return (s % 86400.0) / 86400.0 * TWO_PI


def _ref_geodetic_to_ecef(lat, lon, h):
    beta = np.arctan2((1 - F_WGS) * np.sin(lat), np.cos(lat))    # reduced latitude
    surf = np.array([A_WGS * np.cos(beta) * np.cos(lon), A_WGS * np.cos(beta) * np.sin(lon),
                     B_WGS * np.sin(beta)])
    normal = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    return surf + h * normal


def _rand_datetime(y0=1901, y1=2099):
    start = dt.datetime(y0, 1, 1)
    span = (dt.datetime(y1, 12, 31) - start).total_seconds()
    return start + dt.timedelta(seconds=float(RNG.uniform(0, span)))


def test_julian_date_reference_epochs():
    """julian_date gives J2000.0 = 2451545.0 and the textbook example 1996-10-26 14:20"""
    got = scalar(ws.julian_date(2000, 1, 1, 12, 0, 0.0), "julian_date")
    if abs(got - 2451545.0) > 1e-9:
        hint = ""
        if abs(abs(got - 2451545.0) - 0.5) < 1e-6:
            hint = "  Off by half a day: a Julian day starts at noon."
        pytest.fail(f"2000-01-01 12:00 gives {got:.6f}, expected 2451545.0.{hint}", pytrace=False)
    got = scalar(ws.julian_date(1996, 10, 26, 14, 20, 0.0), "julian_date")
    if abs(got - 2450383.0972222222) > 1e-8:
        pytest.fail(f"1996-10-26 14:20:00 gives {got:.8f}, expected 2450383.09722222",
                    pytrace=False)


def test_julian_date_random():
    """julian_date agrees with the Gregorian calendar for 1901-2099, incl. fractional seconds"""
    for _ in range(2000):
        d = _rand_datetime()
        sec = d.second + d.microsecond * 1e-6
        got = scalar(ws.julian_date(d.year, d.month, d.day, d.hour, d.minute, sec), "julian_date")
        ref = _ref_jd(d)
        if abs(got - ref) > 1e-8:
            pytest.fail(f"{d.isoformat()}: got {got:.8f}, expected {ref:.8f} "
                        f"(difference {got - ref:+.6f} days)", pytrace=False)


def test_gmst_textbook_example():
    """gmst reproduces the textbook example (1992-08-20 12:14 UT1 -> 152.578787810 deg)"""
    jd = 2448855.009722222
    got = scalar(ws.gmst(jd), "gmst")
    if abs(np.degrees(got) - 152.578787810) > 1e-6:
        hint = ""
        if abs(got - 152.578787810) < 1e-3:
            hint = "  The result is in degrees; radians are asked for."
        pytest.fail(f"got {got:.9f} rad = {np.degrees(got):.9f} deg, expected 152.578787810 deg."
                    f"{hint}", pytrace=False)


def test_gmst_iau82():
    """gmst follows the IAU-82 model for 1950-2050 and lies in [0, 2 pi)"""
    for _ in range(500):
        jd = _ref_jd(_rand_datetime(1950, 2050))
        got = scalar(ws.gmst(jd), "gmst")
        if not 0.0 <= got < TWO_PI:
            pytest.fail(f"gmst = {got:.6f} rad is outside [0, 2 pi)", pytrace=False)
        if abs(angdiff(got, _ref_gmst(jd))) > 1e-9:
            pytest.fail(f"JD {jd:.6f}: got {np.degrees(got):.8f} deg, expected "
                        f"{np.degrees(_ref_gmst(jd)):.8f} deg", pytrace=False)


def test_gmst_rate():
    """gmst advances at the sidereal rate (one turn in about 23 h 56 min 4 s)"""
    jd = 2460000.25
    one_hour = 1.0 / 24.0
    rate = angdiff(scalar(ws.gmst(jd + one_hour)), scalar(ws.gmst(jd))) % TWO_PI / 3600.0
    if abs(rate / W_SIDEREAL - 1) > 1e-6:
        pytest.fail(f"GMST rate {rate:.10e} rad/s, expected {W_SIDEREAL:.10e} rad/s "
                    f"(ratio {rate / W_SIDEREAL:.6f})", pytrace=False)


def test_eci_ecef_rotation():
    """eci_to_ecef is the passive rotation R3(theta); ecef_to_eci is its inverse"""
    for _ in range(200):
        r = RNG.normal(size=3) * 7e6
        th = RNG.uniform(0, TWO_PI)
        got = arr(ws.eci_to_ecef(r, th), (3,), "eci_to_ecef")
        ref = ref_A_elem(2, th) @ r
        if not np.allclose(got, ref, rtol=0, atol=1e-6):
            hint = ""
            if np.allclose(got, ref_A_elem(2, th).T @ r, atol=1e-6):
                hint = "  The rotation goes the wrong way (active instead of passive)."
            pytest.fail(f"theta = {th:.3f} rad, r = {fmt(r, 1)}: got {fmt(got, 1)}, "
                        f"expected {fmt(ref, 1)}.{hint}", pytrace=False)
        back = arr(ws.ecef_to_eci(ref, th), (3,), "ecef_to_eci")
        if not np.allclose(back, r, rtol=0, atol=1e-6):
            pytest.fail("ecef_to_eci(eci_to_ecef(r)) != r", pytrace=False)


def test_ecef_velocity():
    """eci_to_ecef_velocity is the time derivative of the ECEF position"""
    w = 7.292115e-5
    for _ in range(100):
        el = rand_elements(RNG)
        r, v = ref_coe2rv(*el)
        th0 = RNG.uniform(0, TWO_PI)
        h = 1e-2
        pos = [ref_A_elem(2, th0 + w * s) @ (r + v * s) for s in (h, -h)]
        ref = (pos[0] - pos[1]) / (2 * h)
        got = arr(ws.eci_to_ecef_velocity(r, v, th0, w), (3,), "eci_to_ecef_velocity")
        if np.linalg.norm(got - ref) > 1e-5:
            hint = ""
            if np.linalg.norm(got - ref_A_elem(2, th0) @ v) < 1e-5:
                hint = "  The Earth's rotation (omega x r) is not taken into account."
            elif np.linalg.norm(got - ref_A_elem(2, th0) @ (v + np.cross([0, 0, w], r))) < 1e-5:
                hint = "  The rotation term has the wrong sign."
            pytest.fail(f"got {fmt(got, 3)} m/s, expected {fmt(ref, 3)} m/s.{hint}",
                        pytrace=False)


def test_geodetic_to_ecef():
    """geodetic_to_ecef matches WGS-84 (equator, poles, random points)"""
    fixed = [((0.0, 0.0, 0.0), [A_WGS, 0, 0]), ((np.pi / 2, 0.3, 0.0), [0, 0, B_WGS]),
             ((-np.pi / 2, 0.0, 1000.0), [0, 0, -B_WGS - 1000.0]),
             ((0.0, np.pi / 2, 500.0), [0, A_WGS + 500.0, 0])]
    for (lat, lon, h), ref in fixed:
        got = arr(ws.geodetic_to_ecef(lat, lon, h), (3,), "geodetic_to_ecef")
        if np.linalg.norm(got - ref) > 1e-6:
            pytest.fail(f"lat = {np.degrees(lat):.1f} deg, lon = {np.degrees(lon):.1f} deg, "
                        f"h = {h} m: got {fmt(got, 3)}, expected {fmt(np.array(ref, float), 3)}",
                        pytrace=False)
    for _ in range(500):
        lat, lon, h = RNG.uniform(-np.pi / 2, np.pi / 2), RNG.uniform(-np.pi, np.pi), RNG.uniform(-5e3, 4e7)
        got = arr(ws.geodetic_to_ecef(lat, lon, h), (3,), "geodetic_to_ecef")
        ref = _ref_geodetic_to_ecef(lat, lon, h)
        if np.linalg.norm(got - ref) > 1e-6:
            hint = ""
            if abs(np.linalg.norm(got - ref) - abs(ref[2] - got[2])) < 1e-6:
                hint = "  Only z is wrong: check the (1 - e^2) factor."
            pytest.fail(f"lat = {np.degrees(lat):.4f} deg, h = {h:.0f} m: error "
                        f"{np.linalg.norm(got - ref):.3e} m.{hint}", pytrace=False)


def _check_inverse(r, lat, lon, h, check_lon=True):
    with time_limit(5, "ecef_to_geodetic"):
        out = ws.ecef_to_geodetic(r)
    try:
        glat, glon, gh = (float(np.squeeze(x)) for x in out)
    except (TypeError, ValueError):
        pytest.fail("ecef_to_geodetic must return (lat, lon, h)", pytrace=False)
    if not (np.isfinite(glat) and np.isfinite(glon) and np.isfinite(gh)):
        pytest.fail(f"non-finite result at lat = {np.degrees(lat):.7f} deg, h = {h:.0f} m",
                    pytrace=False)
    if abs(glat - lat) > 1e-9 or abs(gh - h) > 1e-3 or (check_lon and abs(angdiff(glon, lon)) > 1e-9):
        hint = ""
        if abs(glat - lat) > 1e-9 and abs(glat - np.arctan2(r[2], np.hypot(r[0], r[1]))) < 1e-9:
            hint = "  That is the geocentric latitude, not the geodetic one."
        pytest.fail(f"point lat = {np.degrees(lat):.7f} deg, lon = {np.degrees(lon):.4f} deg, "
                    f"h = {h:.1f} m: got lat = {np.degrees(glat):.7f} deg, lon = "
                    f"{np.degrees(glon):.4f} deg, h = {gh:.4f} m.{hint}", pytrace=False)
    if not (-np.pi < glon <= np.pi):
        pytest.fail(f"lon = {glon:.4f} rad is outside (-pi, pi]", pytrace=False)


def test_ecef_to_geodetic():
    """ecef_to_geodetic inverts WGS-84 to 1e-9 rad and 1 mm, from -5 km to 400 000 km height"""
    for _ in range(1000):
        lat, lon = RNG.uniform(-np.pi / 2, np.pi / 2), RNG.uniform(-np.pi, np.pi)
        h = RNG.choice([RNG.uniform(-5e3, 1e5), RNG.uniform(1e5, 4e7), RNG.uniform(4e7, 4e8)])
        _check_inverse(_ref_geodetic_to_ecef(lat, lon, h), lat, lon, h)


def test_ecef_to_geodetic_poles():
    """ecef_to_geodetic works at and near the poles"""
    for lat in [np.pi / 2, -np.pi / 2, np.pi / 2 - 1e-7, -np.pi / 2 + 1e-9, np.radians(89.99)]:
        for h in [-1000.0, 0.0, 420e3, 3.6e7]:
            lon = 0.7
            r = _ref_geodetic_to_ecef(lat, lon, h)
            if abs(lat) == np.pi / 2:
                r[:2] = 0.0
            _check_inverse(r, lat, lon, h, check_lon=abs(lat) < np.pi / 2 - 1e-8)


def test_ric_frame():
    """dcm_eci_to_ric: rows R, I, C, orthonormal and right-handed, also on eccentric orbits"""
    for _ in range(200):
        el = rand_elements(RNG, (0.0, 0.8))
        r, v = ref_coe2rv(*el)
        A = arr(ws.dcm_eci_to_ric(r, v), (3, 3), "dcm_eci_to_ric")
        if not np.allclose(A @ A.T, np.eye(3), atol=1e-12) or np.linalg.det(A) < 0:
            hint = ""
            if np.allclose(A[1], v / np.linalg.norm(v), atol=1e-12):
                hint = "  I is not the velocity direction when r . v != 0."
            pytest.fail(f"not a rotation matrix (e = {el[1]:.2f}).{hint}", pytrace=False)
        h = np.cross(r, v)
        R, C = r / np.linalg.norm(r), h / np.linalg.norm(h)
        if not np.allclose(A[0], R, atol=1e-12):
            pytest.fail("row 0 is not the radial unit vector", pytrace=False)
        if not np.allclose(A[2], C, atol=1e-12):
            pytest.fail("row 2 is not the orbit normal h/|h|", pytrace=False)
        if not np.allclose(A[1], np.cross(C, R), atol=1e-12):
            pytest.fail("row 1 is not C x R", pytrace=False)
        dr = RNG.normal(size=3)
        if not np.allclose(A @ dr, [dr @ R, dr @ np.cross(C, R), dr @ C], atol=1e-9):
            pytest.fail("A @ dr does not give RIC components", pytrace=False)


def test_lvlh_frame():
    """dcm_eci_to_lvlh: z to the Earth centre, y = -orbit normal, x = y x z"""
    for _ in range(200):
        el = rand_elements(RNG, (0.0, 0.8))
        r, v = ref_coe2rv(*el)
        A = arr(ws.dcm_eci_to_lvlh(r, v), (3, 3), "dcm_eci_to_lvlh")
        h = np.cross(r, v)
        z, y = -r / np.linalg.norm(r), -h / np.linalg.norm(h)
        ref = np.vstack([np.cross(y, z), y, z])
        if not np.allclose(A, ref, atol=1e-12):
            hint = ""
            if np.allclose(A[2], -z, atol=1e-12):
                hint = "  z points away from the Earth."
            elif np.allclose(A, ref.T, atol=1e-12):
                hint = "  The axes are the columns; they must be the rows (passive DCM)."
            pytest.fail(f"wrong LVLH matrix (e = {el[1]:.2f}).{hint}", pytrace=False)
