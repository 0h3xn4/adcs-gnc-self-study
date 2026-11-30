"""Grader m04.L4 - TLE and SGP4.  SPOILER WARNING: see graders/README.md.

Independent references: the `sgp4` library (TLE reader, propagator, gstime),
random TLEs written by sgp4.exporter, and closed-form WGS-84 geometry.
"""

import numpy as np
import pytest
from sgp4 import exporter
from sgp4.api import WGS72, Satrec
from sgp4.propagation import gstime

from graders.m04._support import (R_E, TLE_ISS, TLE_VANGUARD, WGS84_F, arr, fmt, num,
                                  ref_propagate, ref_rhs_fast, ws)

RNG = np.random.default_rng(4404)
E2 = WGS84_F * (2 - WGS84_F)


def _random_tles(n):
    out = []
    for k in range(n):
        s = Satrec()
        epoch = RNG.uniform(3653, 38000)   # days since 1949-12-31 0h: years 1960..2053
        bstar = RNG.choice([-1, 1]) * 10 ** RNG.uniform(-7, -2)
        s.sgp4init(WGS72, "i", int(RNG.integers(1, 99999)), epoch, bstar, 0.0, 0.0,
                   RNG.uniform(0.0001, 0.7), RNG.uniform(0, 2 * np.pi), RNG.uniform(0, np.pi),
                   RNG.uniform(0, 2 * np.pi), RNG.uniform(0.03, 0.07), RNG.uniform(0, 2 * np.pi))
        s.classification, s.intldesg = "U", "20001A"
        s.elnum, s.revnum = int(RNG.integers(1, 999)), int(RNG.integers(1, 99999))
        out.append(exporter.export_tle(s))
    return out


ALL_TLES = [TLE_ISS, TLE_VANGUARD] + _random_tles(60)


def _ref_checksum(line):
    return sum(int(c) if c.isdigit() else (1 if c == "-" else 0) for c in line[:68]) % 10


def test_checksum():
    """tle_checksum reproduces the last digit of every valid line"""
    for l1, l2 in ALL_TLES:
        for ln in (l1, l2):
            got = int(num(ws.tle_checksum(ln), "tle_checksum"))
            if got != int(ln[68]):
                hint = ""
                if got == sum(int(c) for c in ln[:68] if c.isdigit()) % 10:
                    hint = "  Minus signs count too."
                pytest.fail(f"line {ln!r}: checksum {ln[68]}, you give {got}.{hint}",
                            pytrace=False)


def _parse(l1, l2):
    try:
        d = ws.parse_tle(l1, l2)
    except ValueError as exc:
        pytest.fail(f"parse_tle raised ValueError ({exc}) for a valid TLE:\n{l1}\n{l2}",
                    pytrace=False)
    if not isinstance(d, dict):
        pytest.fail("parse_tle must return a dict", pytrace=False)
    keys = {"satnum", "epoch_year", "epoch_day", "epoch_jd", "bstar", "inc", "raan", "argp",
            "M", "ecc", "n"}
    missing = keys - set(d)
    if missing:
        pytest.fail(f"parse_tle: missing keys {sorted(missing)}", pytrace=False)
    return d


def test_parse_elements():
    """parse_tle reads the orbital elements in SI units (rad, rad/s)"""
    for l1, l2 in ALL_TLES:
        s = Satrec.twoline2rv(l1, l2)
        d = _parse(l1, l2)
        ref = {"inc": s.inclo, "raan": s.nodeo, "argp": s.argpo, "M": s.mo, "ecc": s.ecco,
               "n": s.no_kozai / 60.0}
        for k, v in ref.items():
            got = num(d[k], f"parse_tle()[{k!r}]")
            if not np.isclose(got, v, rtol=1e-10, atol=1e-13):
                hint = ""
                if k == "n" and np.isclose(got, v * 86400 / (2 * np.pi), rtol=1e-9):
                    hint = "  That is rev/day."
                elif k != "ecc" and k != "n" and np.isclose(got, np.degrees(v), rtol=1e-9):
                    hint = "  That is degrees."
                elif k == "ecc" and np.isclose(got, v * 1e7, rtol=1e-9):
                    hint = "  The decimal point is implied."
                pytest.fail(f"{k}: expected {v!r}, got {got!r} (line 2: {l2!r}).{hint}",
                            pytrace=False)
        if int(d["satnum"]) != s.satnum:
            pytest.fail(f"satnum: expected {s.satnum}, got {d['satnum']}", pytrace=False)


def test_parse_epoch():
    """parse_tle gets the epoch year (two-digit rule), day and Julian date"""
    for l1, l2 in ALL_TLES:
        s = Satrec.twoline2rv(l1, l2)
        d = _parse(l1, l2)
        year = s.epochyr + (1900 if s.epochyr >= 57 else 2000)
        if int(d["epoch_year"]) != year:
            pytest.fail(f"{l1[18:20]!r}: expected year {year}, got {d['epoch_year']}", pytrace=False)
        if not np.isclose(num(d["epoch_day"]), s.epochdays, rtol=0, atol=1e-9):
            pytest.fail(f"epoch day: expected {s.epochdays}, got {d['epoch_day']}", pytrace=False)
        jd = s.jdsatepoch + s.jdsatepochF
        got = num(d["epoch_jd"], "epoch_jd")
        if abs(got - jd) > 1e-6:
            hint = ""
            if abs(abs(got - jd) - 1.0) < 1e-6:
                hint = "  Off by exactly one day."
            elif abs(abs(got - jd) - 0.5) < 1e-6:
                hint = "  Off by half a day."
            pytest.fail(f"epoch {l1[18:32]}: expected JD {jd:.8f}, got {got:.8f}.{hint}",
                        pytrace=False)


def test_parse_bstar():
    """parse_tle reads B* with its implied decimal point, sign and exponent"""
    for l1, l2 in ALL_TLES:
        s = Satrec.twoline2rv(l1, l2)
        got = num(_parse(l1, l2)["bstar"], "bstar")
        if not np.isclose(got, s.bstar, rtol=1e-9, atol=1e-15):
            pytest.fail(f"field {l1[53:61]!r}: expected {s.bstar:.5e}, got {got:.5e}", pytrace=False)


def test_parse_rejects_corrupt_lines():
    """parse_tle raises ValueError for a wrong checksum or a wrong line number"""
    l1, l2 = TLE_ISS
    bad = [(l1[:30] + ("9" if l1[30] != "9" else "8") + l1[31:], l2),
           (l1, l2[:10] + ("1" if l2[10] != "1" else "2") + l2[11:]),
           (l2, l1)]
    for b1, b2 in bad:
        try:
            ws.parse_tle(b1, b2)
        except ValueError:
            continue
        pytest.fail(f"no ValueError for:\n{b1}\n{b2}", pytrace=False)


def test_sgp4_rv_units():
    """sgp4_rv returns TEME position and velocity in m and m/s at t seconds after epoch"""
    for l1, l2 in (TLE_ISS, TLE_VANGUARD):
        s = Satrec.twoline2rv(l1, l2)
        t = np.array([0.0, 600.0, 5400.0, 86400.0])
        r, v = ws.sgp4_rv(l1, l2, t)
        r, v = arr(r, (4, 3), "r"), arr(v, (4, 3), "v")
        e, rr, vv = s.sgp4_array(s.jdsatepoch + 0 * t, s.jdsatepochF + t / 86400.0)
        if not np.allclose(r, rr * 1e3, rtol=1e-9, atol=1e-6):
            hint = ""
            e2_, rm, _ = s.sgp4_array(s.jdsatepoch + 0 * t, s.jdsatepochF + t / 1440.0)
            if np.allclose(r, rr, rtol=1e-9):
                hint = "  Those are km."
            elif np.allclose(r, rm * 1e3, rtol=1e-9):
                hint = "  Time is treated as minutes."
            pytest.fail(f"position mismatch for {l1[2:7]}.{hint}", pytrace=False)
        if not np.allclose(v, vv * 1e3, rtol=1e-9, atol=1e-9):
            pytest.fail(f"velocity mismatch for {l1[2:7]}", pytrace=False)


def test_gmst():
    """gmst agrees with the IAU-82 GMST used by SGP4 (sgp4.propagation.gstime)"""
    for jd in list(RNG.uniform(2433282.5, 2469807.5, 100)) + [2451545.0]:
        got = num(ws.gmst(jd), "gmst")
        exp = gstime(jd)
        d = np.angle(np.exp(1j * (got - exp)))
        if abs(d) > 1e-9 or not 0 <= got < 2 * np.pi:
            hint = ""
            if np.isclose(got, np.degrees(exp), rtol=1e-9):
                hint = "  That is degrees."
            elif not 0 <= got < 2 * np.pi and abs(d) < 1e-9:
                hint = "  Value outside [0, 2 pi)."
            pytest.fail(f"JD {jd:.5f}: expected {exp:.10f} rad, got {got:.10f}.{hint}",
                        pytrace=False)


def test_teme_to_ecef():
    """teme_to_ecef rotates by GMST about z in the right sense"""
    for _ in range(20):
        jd = RNG.uniform(2451545.0, 2462000.0)
        r = RNG.normal(size=3) * 7e6
        g = gstime(jd)
        exp = np.array([[np.cos(g), np.sin(g), 0], [-np.sin(g), np.cos(g), 0], [0, 0, 1]]) @ r
        got = arr(ws.teme_to_ecef(r, jd), (3,), "teme_to_ecef")
        if not np.allclose(got, exp, rtol=0, atol=1e-9 * np.linalg.norm(r)):
            hint = ""
            if np.allclose(got, np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0],
                                          [0, 0, 1]]) @ r, atol=1e-6):
                hint = "  Rotation in the wrong sense."
            pytest.fail(f"expected {fmt(exp)}, got {fmt(got)}.{hint}", pytrace=False)


def _ref_geo2ecef(lat, lon, h):
    N = R_E / np.sqrt(1 - E2 * np.sin(lat) ** 2)
    return np.array([(N + h) * np.cos(lat) * np.cos(lon), (N + h) * np.cos(lat) * np.sin(lon),
                     (N * (1 - E2) + h) * np.sin(lat)])


def test_geodetic_to_ecef():
    """geodetic_to_ecef places points on the WGS-84 ellipsoid"""
    b = R_E * (1 - WGS84_F)
    for (lat, lon, h), exp in [((0.0, 0.0, 0.0), [R_E, 0, 0]),
                               ((np.pi / 2, 0.3, 0.0), [0, 0, b]),
                               ((0.0, np.pi / 2, 1000.0), [0, R_E + 1000, 0])]:
        got = arr(ws.geodetic_to_ecef(lat, lon, h), (3,), "geodetic_to_ecef")
        if not np.allclose(got, exp, atol=1e-6):
            pytest.fail(f"lat {np.degrees(lat):.0f} deg, lon {np.degrees(lon):.0f} deg, h {h:.0f} m: "
                        f"expected {fmt(exp)}, got {fmt(got)}", pytrace=False)
    for _ in range(50):
        lat, lon, h = RNG.uniform(-1.5, 1.5), RNG.uniform(-3, 3), RNG.uniform(-100, 5000)
        exp = _ref_geo2ecef(lat, lon, h)
        got = arr(ws.geodetic_to_ecef(lat, lon, h), (3,), "geodetic_to_ecef")
        if not np.allclose(got, exp, atol=1e-6):
            hint = ""
            sph = (R_E + h) * np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon),
                                        np.sin(lat)])
            if np.allclose(got, sph, atol=1e-3):
                hint = "  That is a sphere, not the ellipsoid."
            pytest.fail(f"lat {lat:.4f} rad, h {h:.0f} m: expected {fmt(exp)}, got {fmt(got)}.{hint}",
                        pytrace=False)


def test_ecef_to_geodetic():
    """ecef_to_geodetic inverts the WGS-84 mapping, also near the poles and in orbit"""
    lats = list(RNG.uniform(-1.57, 1.57, 80)) + [np.pi / 2 - 1e-7, -np.pi / 2 + 1e-9, 0.0]
    for lat in lats:
        lon, h = RNG.uniform(-np.pi, np.pi), RNG.choice([RNG.uniform(-200, 9000),
                                                          RNG.uniform(2e5, 4e7)])
        r = _ref_geo2ecef(lat, lon, h)
        out = ws.ecef_to_geodetic(r)
        try:
            glat, glon, gh = (num(x) for x in out)
        except (TypeError, ValueError):
            pytest.fail("ecef_to_geodetic must return (lat, lon, h)", pytrace=False)
        dlon = np.angle(np.exp(1j * (glon - lon)))
        if abs(glat - lat) > 1e-9 or (abs(np.cos(lat)) > 1e-6 and abs(dlon) > 1e-9) \
                or abs(gh - h) > 1e-3:
            hint = ""
            if abs(glat - np.arctan2(r[2], np.hypot(r[0], r[1]))) < 1e-9:
                hint = "  That is the geocentric latitude."
            pytest.fail(f"lat {lat:.9f}, lon {lon:.6f}, h {h:.1f} m: got lat {glat:.9f}, "
                        f"lon {glon:.6f}, h {gh:.4f} m.{hint}", pytrace=False)


def test_elevation_angle():
    """elevation_angle is measured from the geodetic horizon"""
    for _ in range(50):
        lat, lon, h = RNG.uniform(-1.4, 1.4), RNG.uniform(-3, 3), RNG.uniform(0, 3000)
        st = _ref_geo2ecef(lat, lon, h)
        up = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
        east = np.array([-np.sin(lon), np.cos(lon), 0.0])
        north = np.cross(up, east)
        el, az, rng_ = RNG.uniform(-0.3, 1.5), RNG.uniform(0, 2 * np.pi), RNG.uniform(5e5, 3e6)
        sat = st + rng_ * (np.cos(el) * (np.sin(az) * east + np.cos(az) * north) + np.sin(el) * up)
        got = num(ws.elevation_angle(sat, lat, lon, h), "elevation_angle")
        if abs(got - el) > 1e-9:
            hint = ""
            upc = st / np.linalg.norm(st)
            d = sat - st
            if abs(got - np.arcsin(d @ upc / np.linalg.norm(d))) < 1e-9:
                hint = "  Up is the geocentric direction, not the ellipsoid normal."
            elif abs(got - (np.pi / 2 - el)) < 1e-9:
                hint = "  That is the zenith angle."
            pytest.fail(f"expected {np.degrees(el):.5f} deg, got {np.degrees(got):.5f} deg.{hint}",
                        pytrace=False)


def test_j2_vs_sgp4():
    """j2_vs_sgp4 reproduces the J2-versus-SGP4 difference over 12 hours"""
    l1, l2 = TLE_ISS
    t = np.linspace(0.0, 12 * 3600.0, 73)
    got = arr(ws.j2_vs_sgp4(l1, l2, t), (73,), "j2_vs_sgp4")
    s = Satrec.twoline2rv(l1, l2)
    _, rr, vv = s.sgp4_array(s.jdsatepoch + 0 * t, s.jdsatepochF + t / 86400.0)
    Y = ref_propagate(ref_rhs_fast, np.concatenate([rr[0], vv[0]]) * 1e3, t)
    exp = np.linalg.norm(Y[:, :3] - rr * 1e3, axis=1)
    if got[0] > 1e-3:
        pytest.fail(f"the difference at t = 0 is {got[0]:.3g} m, not zero", pytrace=False)
    bad = np.abs(got - exp) > 5.0 + 1e-3 * exp
    if np.any(bad):
        k = int(np.argmax(bad))
        pytest.fail(f"t = {t[k] / 3600:.1f} h: reference difference {exp[k]:.1f} m, you give "
                    f"{got[k]:.1f} m", pytrace=False)
