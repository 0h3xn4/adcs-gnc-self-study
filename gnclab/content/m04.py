"""Module 4 - Orbital mechanics II: perturbations and propagation.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 4.

Conventions:
* SI units in all code; drills print km, deg and similar where that is the
  natural unit, and say so.
* ECI z axis = Earth's spin axis, fixed in inertial space.
* Disturbing potential of J2 (a = +grad of the potential):
  U_J2 = -(mu/r) J2 (R/r)^2 P2(z/r),  P2(x) = (3x^2 - 1)/2.
* Ballistic coefficient B = m / (C_D A) in kg/m^2.
"""

from __future__ import annotations

import numpy as np

from gnclab.constants import MU_EARTH as MU, R_EARTH as R_E, J2, OMEGA_EARTH as OMEGA_E
from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0
J3 = -2.5327e-6
YEAR_D = 365.2421897
SUN_RATE_DEG_DAY = 360.0 / YEAR_D

ATMO = np.array([
    [100e3, 5.297e-7, 5.877e3], [110e3, 9.661e-8, 7.263e3], [120e3, 2.438e-8, 9.473e3],
    [130e3, 8.484e-9, 12.636e3], [140e3, 3.845e-9, 16.149e3], [150e3, 2.070e-9, 22.523e3],
    [180e3, 5.464e-10, 29.740e3], [200e3, 2.789e-10, 37.105e3], [250e3, 7.248e-11, 45.546e3],
    [300e3, 2.418e-11, 53.628e3], [350e3, 9.518e-12, 53.298e3], [400e3, 3.725e-12, 58.515e3],
    [450e3, 1.585e-12, 60.828e3], [500e3, 6.967e-13, 63.822e3], [600e3, 1.454e-13, 71.835e3],
    [700e3, 3.614e-14, 88.667e3], [800e3, 1.170e-14, 124.64e3], [900e3, 5.245e-15, 181.05e3],
    [1000e3, 3.019e-15, 268.00e3]])


# --------------------------------------------------------------------------
# Answer helpers
# --------------------------------------------------------------------------

def _n(a):
    return np.sqrt(MU / a ** 3)


def _rates(a, e, i):
    """First-order J2 mean rates (rad/s): RAAN, argument of perigee."""
    p = a * (1 - e * e)
    k = J2 * (R_E / p) ** 2 * _n(a)
    return -1.5 * k * np.cos(i), 0.75 * k * (5 * np.cos(i) ** 2 - 1)


def _density(h):
    k = int(np.clip(np.searchsorted(ATMO[:, 0], h, side="right") - 1, 0, len(ATMO) - 1))
    h0, rho0, H = ATMO[k]
    return rho0 * np.exp(-(h - h0) / H)


def _wrap180(x):
    return (x + 180.0) % 360.0 - 180.0


# --------------------------------------------------------------------------
# Drill generators, grouped by concept
# --------------------------------------------------------------------------

def g_j2_equator(rng) -> Problem:
    h = float(rng.integers(200, 2000))
    r = R_E + h * 1e3
    return Problem(
        prompt=(f"A satellite is {h:.0f} km above the equator (r = R_E + h, R_E = 6378.137 km).\n"
                "Give the magnitude of the J2 acceleration in mm/s^2."),
        answer=1.5 * J2 * MU * R_E ** 2 / r ** 4 * 1e3, atol=0.01, unit="mm/s^2",
        why=("Over the equator a_J2 = -(3/2) J2 mu R^2 / r^4 r_hat: about 1.5 J2 (R/r)^2 times "
             "point-mass gravity, pointing inward (the equatorial bulge pulls harder)."),
    )


def g_j2_radial(rng) -> Problem:
    h = float(rng.integers(300, 1500))
    lat = float(rng.integers(-90, 91))
    r = R_E + h * 1e3
    s = np.sin(lat * D2R)
    return Problem(
        prompt=(f"r = R_E + {h:.0f} km, geocentric latitude {lat:.0f} deg.\n"
                "Give the RADIAL component of the J2 acceleration in mm/s^2 "
                "(positive = away from Earth)."),
        answer=3 * J2 * MU * R_E ** 2 / r ** 4 * (1.5 * s * s - 0.5) * 1e3, atol=0.01,
        unit="mm/s^2",
        why=("Radial part = dU_J2/dr = 3 J2 mu R^2 / r^4 * P2(sin(lat)), P2(x) = (3x^2 - 1)/2. "
             "Inward at the equator, outward over the poles."),
    )


def g_j2_energy_term(rng) -> Problem:
    h = float(rng.integers(300, 2000))
    lat = float(rng.integers(-90, 91))
    r = R_E + h * 1e3
    z = r * np.sin(lat * D2R)
    return Problem(
        prompt=(f"r = R_E + {h:.0f} km, geocentric latitude {lat:.0f} deg.\n"
                "Total specific energy E = v^2/2 - mu/r + (J2 term). Give the J2 term in kJ/kg."),
        answer=MU * J2 * R_E ** 2 / (2 * r ** 3) * (3 * (z / r) ** 2 - 1) / 1e3, atol=0.01,
        unit="kJ/kg",
        why=("E = v^2/2 - U with U = mu/r + U_J2 and U_J2 = -(mu J2 R^2 / (2 r^3)) (3 z^2/r^2 - 1). "
             "The J2 term is -U_J2."),
    )


def g_conserved(rng) -> Problem:
    items = ["h_x (angular momentum, x component)", "h_y (angular momentum, y component)",
             "h_z (angular momentum, z component)", "v^2/2 - mu/r (two-body energy)",
             "the osculating semi-major axis"]
    order = rng.permutation(len(items))
    lines = "\n".join(f"  {k + 1}: {items[j]}" for k, j in enumerate(order))
    return Problem(
        prompt=("Two-body + J2 in ECI, spin axis fixed along z. Exactly one of these is "
                f"conserved. Give its number.\n{lines}"),
        answer=float(int(np.where(order == 2)[0][0]) + 1), atol=1e-6,
        why=("The J2 field is symmetric about z, so its torque about z is zero and h_z is "
             "constant. The two-body energy and the osculating a oscillate; only the energy "
             "with the J2 potential included is constant."),
    )


def g_raan_rate(rng) -> Problem:
    h = float(rng.integers(300, 1500))
    e = round(float(rng.uniform(0, 0.02)), 3)
    i = round(float(rng.uniform(10, 170)), 1)
    a = R_E + h * 1e3
    rate = _rates(a, e, i * D2R)[0]
    return Problem(
        prompt=(f"Mean elements: a = R_E + {h:.0f} km, e = {e:.3f}, i = {i:.1f} deg.\n"
                "Give the secular J2 node rate dRAAN/dt in deg/day (your result of m04.D3)."),
        answer=rate / D2R * 86400, atol=0.003, unit="deg/day",
        why=("Evaluate your D3 rate with n = sqrt(mu / a^3) and p = a (1 - e^2), then convert "
             "rad/s to deg/day."),
    )


def g_argp_rate(rng) -> Problem:
    h = float(rng.integers(300, 3000))
    e = round(float(rng.uniform(0.001, 0.3)), 3)
    i = round(float(rng.uniform(10, 170)), 1)
    a = R_E + h * 1e3
    if a * (1 - e) < R_E + 200e3:
        e = 0.01
    rate = _rates(a, e, i * D2R)[1]
    return Problem(
        prompt=(f"Mean elements: a = R_E + {h:.0f} km, e = {e:.3f}, i = {i:.1f} deg.\n"
                "Give the secular J2 apsidal rate d(argp)/dt in deg/day."),
        answer=rate / D2R * 86400, atol=0.003, unit="deg/day",
        why=("d(argp)/dt = (3/4) n J2 (R/p)^2 (5 cos^2 i - 1). Zero at the critical "
             "inclinations 63.4 and 116.6 deg."),
    )


def g_ss_incl(rng) -> Problem:
    h = float(rng.integers(300, 1200))
    a = R_E + h * 1e3
    i = np.arccos(-SUN_RATE_DEG_DAY * D2R / 86400 / (1.5 * _n(a) * J2 * (R_E / a) ** 2))
    return Problem(
        prompt=(f"Circular orbit, mean altitude {h:.0f} km. Give the Sun-synchronous "
                "inclination in deg (one turn of the node per tropical year, 365.2422 days; "
                "your result of m04.D4)."),
        answer=i / D2R, atol=0.01, unit="deg",
        why=("Evaluate your D4 cos(i) with Wdot = 360 deg / 365.2422 d = 1.991e-7 rad/s. "
             "It is negative: the orbit is retrograde."),
    )


def g_ltan_drift(rng) -> Problem:
    rate = round(float(rng.uniform(0.95, 1.02)), 4)
    days = float(rng.integers(30, 400))
    return Problem(
        prompt=(f"Your orbit's node moves at {rate:.4f} deg/day (eastward). After {days:.0f} days, "
                "how many minutes has the local time of the ascending node changed? "
                "(positive = later)"),
        answer=(rate - SUN_RATE_DEG_DAY) * days * 4.0, atol=0.05, unit="min",
        why=("The mean Sun moves 360/365.2422 = 0.98565 deg/day (Vallado §11.4.1). The "
             "node-to-Sun angle changes by the difference; 1 deg of hour angle = 4 min of "
             "local time (360 deg in 24 h)."),
    )


def g_critical(rng) -> Problem:
    retro = bool(rng.integers(0, 2))
    return Problem(
        prompt=(f"Give the critical inclination in the {'retrograde' if retro else 'prograde'} "
                "range (deg)."),
        answer=180 - np.arccos(np.sqrt(0.2)) / D2R if retro else np.arccos(np.sqrt(0.2)) / D2R,
        atol=0.01, unit="deg",
        why="d(argp)/dt = 0 where 5 cos^2(i) = 1: i = 63.435 deg or 116.565 deg.",
    )


def g_frozen_e(rng) -> Problem:
    h = float(rng.integers(400, 1200))
    i = round(float(rng.uniform(70, 110)), 1)   # away from the critical inclination
    a = R_E + h * 1e3
    return Problem(
        prompt=(f"Frozen orbit, J2 + J3 (J3 = {J3:.4e}). a = R_E + {h:.0f} km, i = {i:.1f} deg, "
                "argp = 90 deg.\nGive the frozen mean eccentricity times 1000."),
        answer=-J3 / (2 * J2) * (R_E / a) * np.sin(i * D2R) * 1e3, atol=0.002,
        why=("First order in e: e_f = -(J3 / (2 J2)) (R/a) sin(i), with argp = 90 deg "
             "(Vallado §11.4.4). J3 < 0 for Earth, so e_f > 0."),
    )


def g_density(rng) -> Problem:
    k = int(rng.integers(5, len(ATMO) - 1))
    h0, rho0, H = ATMO[k]
    dh = float(rng.integers(1, int((ATMO[k + 1, 0] - h0) / 1e3)))
    h = h0 / 1e3 + dh
    scale = 10.0 ** np.floor(np.log10(rho0 * np.exp(-dh * 1e3 / H)))
    return Problem(
        prompt=(f"Band: h0 = {h0 / 1e3:.0f} km, rho0 = {rho0:.4g} kg/m^3, H = {H / 1e3:.3f} km.\n"
                f"Give rho at h = {h:.0f} km in units of {scale:.0e} kg/m^3."),
        answer=rho0 * np.exp(-dh * 1e3 / H) / scale, atol=0.005,
        why="rho = rho0 exp(-(h - h0) / H) inside the band.",
    )


def g_scale_height(rng) -> Problem:
    dh = float(rng.integers(20, 120))
    fac = round(float(rng.uniform(2, 9)), 2)
    return Problem(
        prompt=(f"The density falls by a factor {fac:.2f} over {dh:.0f} km of altitude. "
                "Give the scale height in km (exponential model)."),
        answer=dh / np.log(fac), atol=0.05, unit="km",
        why="rho2 / rho1 = exp(-dh / H), so H = dh / ln(rho1 / rho2).",
    )


def g_drag_mag(rng) -> Problem:
    h = float(rng.integers(250, 600))
    rho = float(f"{_density(h * 1e3):.3g}")
    B = float(rng.integers(10, 200))
    v = round(float(np.sqrt(MU / (R_E + h * 1e3))) / 1e3, 3)
    return Problem(
        prompt=(f"rho = {rho:.3g} kg/m^3, speed relative to the air {v:.3f} km/s, "
                f"B = m/(C_D A) = {B:.0f} kg/m^2.\nGive the drag acceleration in micro-m/s^2."),
        answer=0.5 * rho * (v * 1e3) ** 2 / B * 1e6, atol=1e-4, rtol=5e-3,
        why="|a_D| = (1/2) rho v_rel^2 / B with B = m / (C_D A).",
    )


def g_vrel(rng) -> Problem:
    h = float(rng.integers(200, 800))
    prograde = bool(rng.integers(0, 2))
    r = R_E + h * 1e3
    v = np.sqrt(MU / r)
    return Problem(
        prompt=(f"Circular EQUATORIAL {'prograde' if prograde else 'retrograde'} orbit at "
                f"{h:.0f} km. The atmosphere co-rotates with Earth (omega_E = 7.292115e-5 rad/s).\n"
                "Give the speed relative to the air in m/s."),
        answer=v - OMEGA_E * r if prograde else v + OMEGA_E * r, atol=0.5, unit="m/s",
        why=("v_rel = v - omega_E x r. In the equatorial plane the air moves at omega_E r "
             "(about 0.5 km/s) in the prograde direction."),
    )


def g_da_per_rev(rng) -> Problem:
    h = float(rng.integers(250, 600))
    rho = float(f"{_density(h * 1e3):.3g}")
    B = float(rng.integers(10, 200))
    a = R_E + h * 1e3
    return Problem(
        prompt=(f"Circular orbit, h = {h:.0f} km (R_E = 6378.137 km), rho = {rho:.3g} kg/m^3, "
                f"B = {B:.0f} kg/m^2.\nNon-rotating air. Use your da/dt of m04.D6. Give the loss "
                "of semi-major axis per revolution in m."),
        answer=2 * np.pi * rho * a ** 2 / B, atol=1e-3, rtol=5e-3, unit="m",
        why=("Multiply your D6 rate by the period 2 pi sqrt(a^3 / mu) and give the size of the "
             "loss (Vallado §9.6.2)."),
    )


def g_lifetime_H(rng) -> Problem:
    h = float(rng.integers(300, 500))
    rho = float(f"{_density(h * 1e3):.3g}")
    H = float(rng.integers(40, 65))
    B = float(rng.integers(20, 150))
    a = R_E + h * 1e3
    return Problem(
        prompt=(f"Single scale height model: rho0 = {rho:.3g} kg/m^3 at h0 = {h:.0f} km, "
                f"H = {H:.0f} km, B = {B:.0f} kg/m^2.\nFreeze sqrt(mu a) at its start value and "
                "decay through many scale heights (your result of m04.D7). Give the lifetime in "
                "days."),
        answer=B * H * 1e3 / (rho * np.sqrt(MU * a)) / 86400, atol=0.05, rtol=3e-3, unit="days",
        why=("Evaluate your D7 lifetime with a0 = R_E + h0 and convert s to days. Check: it is "
             "about H divided by |da/dt| at the start (Lesson 3)."),
    )


def _random_tle(rng):
    from sgp4 import exporter
    from sgp4.api import WGS72, Satrec
    s = Satrec()
    s.sgp4init(WGS72, "i", int(rng.integers(1, 99999)), float(rng.uniform(18000, 28000)),
               float(rng.choice([-1, 1]) * 10 ** rng.uniform(-6, -3)), 0.0, 0.0,
               float(rng.uniform(0.0001, 0.05)), float(rng.uniform(0, 6.28)),
               float(rng.uniform(0.3, 1.9)), float(rng.uniform(0, 6.28)),
               float(rng.uniform(0.045, 0.068)), float(rng.uniform(0, 6.28)))
    s.classification, s.intldesg = "U", "20001A"
    s.elnum, s.revnum = int(rng.integers(1, 999)), int(rng.integers(1, 99999))
    return exporter.export_tle(s)


def g_checksum(rng) -> Problem:
    line = _random_tle(rng)[int(rng.integers(0, 2))]
    return Problem(
        prompt=f"Give the checksum digit (the '?') of this TLE line:\n{line[:68]}?",
        answer=float(line[68]), atol=1e-6,
        why=("Sum of all digits in columns 1-68, plus 1 for each minus sign, modulo 10 "
             "(reference SGP4 code, sgp4/io.py)."),
    )


def g_tle_sma(rng) -> Problem:
    n = round(float(rng.uniform(11.0, 16.4)), 8)
    nr = n * 2 * np.pi / 86400
    return Problem(
        prompt=(f"A TLE gives a mean motion of {n:.8f} rev/day. Use Kepler's third law only "
                "(ignore the Kozai/Brouwer distinction). Give a in km."),
        answer=(MU / nr ** 2) ** (1 / 3) / 1e3, atol=0.05, unit="km",
        why="n [rad/s] = rev/day * 2 pi / 86400; a = (mu / n^2)^(1/3).",
    )


def g_bstar(rng) -> Problem:
    mant = int(rng.integers(10000, 99999))
    ex = int(rng.integers(-6, -2))
    sign = "-" if rng.integers(0, 2) else " "
    field = f"{sign}{mant:05d}{ex:+d}"
    value = (-1 if sign == "-" else 1) * mant * 1e-5 * 10.0 ** ex
    return Problem(
        prompt=(f"The B* field of a TLE reads '{field}'. Give B* in units of 1e-6 "
                "(1/earth radii)."),
        answer=value / 1e-6, atol=1e-4,
        why=("Implied leading decimal point and a signed power of ten: 'snnnnn-e' means "
             "s 0.nnnnn x 10^-e."),
    )


def g_elevation(rng) -> Problem:
    h = float(rng.integers(400, 1500))
    g = round(float(rng.uniform(1, 20)), 1)
    r = R_E + h * 1e3
    gr = g * D2R
    return Problem(
        prompt=(f"Spherical Earth, R = 6378.137 km. Satellite at altitude {h:.0f} km, "
                f"{g:.1f} deg of central angle away from the station.\nGive the elevation in deg "
                "(your result of m04.D8)."),
        answer=np.arctan2(r * np.cos(gr) - R_E, r * np.sin(gr)) / D2R, atol=0.01, unit="deg",
        why=("Evaluate your D8 result: plane geometry in the plane of station, satellite and "
             "Earth centre."),
    )


def g_coverage(rng) -> Problem:
    h = float(rng.integers(400, 1500))
    eps = float(rng.integers(0, 30))
    r = R_E + h * 1e3
    lam = 90 - eps - np.arcsin(R_E * np.cos(eps * D2R) / r) / D2R
    return Problem(
        prompt=(f"Spherical Earth. Satellite altitude {h:.0f} km, minimum elevation {eps:.0f} deg.\n"
                "Give the largest central angle (deg) between station and sub-satellite point "
                "at which the station still sees the satellite."),
        answer=lam, atol=0.01, unit="deg",
        why=("Sine rule in the triangle centre-station-satellite: the nadir angle eta has "
             "sin(eta) = R cos(eps) / r, and central angle = 90 deg - eps - eta."),
    )


def g_longitude(rng) -> Problem:
    ra = round(float(rng.uniform(0, 360)), 2)
    gm = round(float(rng.uniform(0, 360)), 2)
    return Problem(
        prompt=(f"GMST = {gm:.2f} deg. The satellite's right ascension in TEME is {ra:.2f} deg.\n"
                "Give its longitude in deg (-180..180)."),
        answer=_wrap180(ra - gm), atol=0.01, unit="deg", period=360,
        why="Earth-fixed = R3(GMST) TEME, so longitude = right ascension - GMST (wrapped).",
    )


CONCEPTS = {c.id: c for c in [
    Concept("m04.j2-accel", "Size and direction of the J2 acceleration", [g_j2_equator, g_j2_radial]),
    Concept("m04.j2-energy", "J2 potential and conserved quantities", [g_j2_energy_term, g_conserved]),
    Concept("m04.nodal-rates", "Secular J2 rates of node and perigee", [g_raan_rate, g_argp_rate]),
    Concept("m04.sun-sync", "Sun-synchronous orbits", [g_ss_incl, g_ltan_drift]),
    Concept("m04.critical-frozen", "Critical inclination and frozen orbits", [g_critical, g_frozen_e]),
    Concept("m04.atmosphere", "Exponential atmosphere", [g_density, g_scale_height]),
    Concept("m04.drag", "Drag acceleration and ballistic coefficient", [g_drag_mag, g_vrel]),
    Concept("m04.decay", "Orbit decay and lifetime", [g_da_per_rev, g_lifetime_H]),
    Concept("m04.tle", "TLE format", [g_checksum, g_tle_sma, g_bstar]),
    Concept("m04.ground", "Ground track and visibility geometry", [g_elevation, g_coverage, g_longitude]),
]}


# --------------------------------------------------------------------------
# Derivations (checked with sympy, see gnclab.derive)
# --------------------------------------------------------------------------

def _s_pos(rng):
    d = rng.normal(size=3)
    d = d / np.linalg.norm(d) * rng.uniform(1.03, 4.0)
    return {"x": d[0], "y": d[1], "z": d[2], "mu": rng.uniform(0.5, 2), "J2": rng.uniform(1e-3, 0.1),
            "R": rng.uniform(0.8, 1.0)}


def _s_rz(rng):
    r = rng.uniform(1.03, 4.0)
    return {"r": r, "z": r * rng.uniform(-1, 1), "mu": rng.uniform(0.5, 2),
            "J2": rng.uniform(1e-3, 0.1), "R": rng.uniform(0.8, 1.0)}


def _s_rate(rng):
    return {"n": rng.uniform(0.5, 2), "J2": rng.uniform(1e-3, 0.1), "R": rng.uniform(0.5, 1.0),
            "a": rng.uniform(1.05, 3), "e": rng.uniform(0, 0.8), "i": rng.uniform(0.05, 3.1)}


def _s_ss(rng):
    return {"Wdot": rng.uniform(1e-3, 0.05), "a": rng.uniform(1.05, 1.3), "mu": rng.uniform(0.5, 2),
            "J2": rng.uniform(0.05, 0.2), "R": rng.uniform(0.9, 1.0)}


def _s_i(rng):
    return {"i": rng.uniform(0.05, 1.5) if rng.uniform() < 0.5 else rng.uniform(1.65, 3.1)}


def _s_decay(rng):
    return {"rho": rng.uniform(0.1, 2), "mu": rng.uniform(0.5, 2), "a": rng.uniform(1, 3),
            "B": rng.uniform(0.5, 5)}


def _s_life(rng):
    return {"rho0": rng.uniform(0.1, 2), "mu": rng.uniform(0.5, 2), "a0": rng.uniform(1, 3),
            "B": rng.uniform(0.5, 5), "H": rng.uniform(0.01, 0.1)}


def _s_elev(rng):
    return {"r": rng.uniform(1.05, 2.0), "R": rng.uniform(0.9, 1.0), "g": rng.uniform(0.01, 0.4)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m04.D1", "m04.L1",
        "Take the gradient of U_J2 = -(mu/r) J2 (R/r)^2 (3 z^2/r^2 - 1)/2 with "
        "r = sqrt(x^2 + y^2 + z^2). Give the z component of the J2 acceleration.",
        ["x", "y", "z", "mu", "J2", "R"],
        "-3*J2*mu*R**2*z*(3 - 5*z**2/(x**2 + y**2 + z**2))/(2*(x**2 + y**2 + z**2)**(5/2))",
        _s_pos),
    Derivation(
        "m04.D2", "m04.L1",
        "Show that E = v^2/2 - mu/r + (J2 term) is constant along two-body + J2 motion. "
        "Give the J2 term as a function of r = |r| and z.",
        ["r", "z", "mu", "J2", "R"],
        "mu*J2*R**2*(3*z**2/r**2 - 1)/(2*r**3)", _s_rz),
    Derivation(
        "m04.D3", "m04.L2",
        "Use the averaged J2 disturbing function R_bar = mu J2 R^2 (2 - 3 sin^2 i) / "
        "(4 a^3 (1 - e^2)^(3/2)) and the Lagrange equation dRAAN/dt = "
        "(1 / (n a^2 sqrt(1 - e^2) sin i)) dR_bar/di, with mu = n^2 a^3. Give dRAAN/dt.",
        ["n", "J2", "R", "a", "e", "i"],
        "-3*n*J2*R**2*cos(i)/(2*a**2*(1 - e**2)**2)", _s_rate),
    Derivation(
        "m04.D4", "m04.L2",
        "Circular orbit of radius a. Give cos(i) such that the J2 node rate equals Wdot "
        "(the Sun-synchronous condition), in terms of Wdot, a, mu, J2, R.",
        ["Wdot", "a", "mu", "J2", "R"],
        "-2*Wdot*a**(7/2)/(3*J2*R**2*sqrt(mu))", _s_ss),
    Derivation(
        "m04.D5", "m04.L2",
        "Give the ratio (d argp/dt) / (d RAAN/dt) of the secular J2 rates as a function of i.",
        ["i"], "(1 - 5*cos(i)**2)/(2*cos(i))", _s_i),
    Derivation(
        "m04.D6", "m04.L3",
        "Near-circular orbit, non-rotating air. From E = -mu/(2a) and dE/dt = v . a_drag "
        "with |a_drag| = rho v^2 / (2 B), give da/dt.",
        ["rho", "mu", "a", "B"], "-rho*sqrt(mu*a)/B", _s_decay),
    Derivation(
        "m04.D7", "m04.L3",
        "rho = rho0 exp(-(a - a0)/H). Freeze sqrt(mu a) at sqrt(mu a0). The orbit decays "
        "through many scale heights (drop the exponentially small term). Give the lifetime.",
        ["rho0", "mu", "a0", "B", "H"], "B*H/(rho0*sqrt(mu*a0))", _s_life),
    Derivation(
        "m04.D8", "m04.L4",
        "Spherical Earth of radius R, satellite at radius r, central angle g between "
        "station and sub-satellite point. Give the elevation angle.",
        ["r", "R", "g"], "atan((r*cos(g) - R)/(r*sin(g)))", _s_elev),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m04.L1", "Cowell's method and the J2 acceleration",
        "notebooks/m04/L1_cowell_and_j2.ipynb", "graders/m04/test_l1_cowell_j2.py",
        ["m04.j2-accel", "m04.j2-energy"],
        ["Write the J2 acceleration in ECI as the gradient of a potential.",
         "Propagate two-body + J2 with solve_ivp and justify rtol and atol.",
         "State which quantities J2 conserves, and under which assumptions."]),
    Lesson(
        "m04.L2", "Secular J2 effects and Sun-synchronous orbits",
        "notebooks/m04/L2_secular_j2.ipynb", "graders/m04/test_l2_secular_j2.py",
        ["m04.nodal-rates", "m04.sun-sync", "m04.critical-frozen"],
        # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
        ["Compute the mean-element rates of RAAN, argument of perigee and mean anomaly.",
         "Design a Sun-synchronous orbit and explain the critical inclination.",
         "Measure secular rates from a numerical propagation and compare."]),
    Lesson(
        "m04.L3", "Atmospheric drag and orbit lifetime",
        "notebooks/m04/L3_drag.ipynb", "graders/m04/test_l3_drag.py",
        ["m04.atmosphere", "m04.drag", "m04.decay"],
        ["Compute drag with an exponential atmosphere and a co-rotating air mass.",
         "Derive the decay rate of a circular orbit and check it numerically.",
         "Estimate an orbit lifetime and name its main uncertainties."]),
    Lesson(
        "m04.L4", "TLEs, SGP4 and ground tracks",
        "notebooks/m04/L4_tle_sgp4.ipynb", "graders/m04/test_l4_tle_sgp4.py",
        ["m04.tle", "m04.ground"],
        ["Parse and validate a TLE.",
         "Run SGP4 and compare it with your own J2 propagator, frames included.",
         "Compute a ground track and the elevation seen from a ground station."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m04.i01", "What is J2 and what does it do to a LEO orbit?", [
        "Second zonal harmonic: Earth's oblateness, about 1.08e-3; about 400 times J3, the next zonal term (Vallado constants table).",
        "Secular motion of the node and of the line of apsides; a, e, i have no secular change at first order (Vallado §9.6.1).",
        "Periodic variations in all elements (Vallado §9.6.1); in an inclined LEO orbit (e.g. the ISS) the osculating a swings by kilometres.",
        "Node rate about -5.5 to -8.5 deg/day x cos(i) between 1200 and 300 km (Vallado Fig. 9-4); used on purpose for Sun-synchronous orbits.",
    ]),
    InterviewQuestion("m04.i02", "Explain Cowell's method. How do you choose the integrator and its tolerances?", [
        "Integrate the full Cartesian equations of motion: r'' = -mu r / r^3 + sum of perturbations.",
        "Simple and general; any perturbation is one more term (Vallado §8.4). The cost: many small steps, largest error usually along track.",
        "Use a variable-step method for eccentric orbits (Vallado §8.5), e.g. DOP853 (order 8 in scipy); choose rtol/atol by a sweep against the accuracy requirement.",
        "Verify: tolerance sweep, conserved quantities (J2 energy, h_z), comparison with an independent program (Vallado §8.8.1).",
    ]),
    InterviewQuestion("m04.i03", "Is energy conserved under J2? Under drag? What do you monitor in a propagator?", [
        "Two-body energy is not conserved under J2; the energy including the J2 potential is.",
        "This holds because J2 is axisymmetric about a spin axis fixed in inertial space; sectoral and tesseral terms are fixed to the rotating Earth, so the potential becomes time-dependent in ECI.",
        "h_z is also conserved (no torque about the symmetry axis).",
        "Drag is non-conservative (Vallado §8.6.2); energy changes at the rate v . a_drag; use that as a check instead.",
    ]),
    InterviewQuestion("m04.i04", "What is a Sun-synchronous orbit and how do you design one?", [
        "Node rate equals the mean motion of the Sun, 360 deg per tropical year (about 0.9856 deg/day, Vallado §11.4.1).",
        "J2 node rate -(3/2) n J2 (R/p)^2 cos i: needs cos i < 0, i.e. retrograde, about 97-100 deg between 300 and 1200 km.",
        "Keeps the node-Sun angle and the local time of the node fixed: constant solar power and viewing conditions (Vallado §11.4.1).",
        "The node rate drifts (most sensitive to i; the Sun perturbs i, drag lowers a); out-of-plane burns that overshoot i keep the node in its window (Vallado §11.4.1).",
    ]),
    InterviewQuestion("m04.i05", "What are osculating and mean elements? Why does it matter?", [
        "Osculating: the two-body elements of the instantaneous state; they oscillate under perturbations.",
        "Mean: averaged elements of an analytic theory (e.g. Brouwer, Kozai), without short-period terms; each theory defines them differently (Vallado §9.7.3).",
        "Secular-rate formulas, TLE elements and frozen-orbit conditions use MEAN elements (Vallado §9.6.1, §2.4.2, §11.4.4).",
        "Mixing them gives km-level errors in a, and small errors (order J2^2) in first-order drift rates.",
    ]),
    InterviewQuestion("m04.i06", "What is the critical inclination? What is a frozen orbit?", [
        "Critical inclination 63.43 / 116.57 deg: secular d(argp)/dt from J2 vanishes (Vallado §9.6.1).",
        "Molniya communication orbits fly near it, with apogee over northern latitudes (Vallado §9.9.2).",
        "Frozen orbit: J3 (odd zonal) and J2 balance so mean e and argp stay constant; e about 1e-3, argp = 90 deg in LEO (Vallado §11.4.4).",
        "Minimises the variation of altitude; Earth-observation missions use it (Vallado §11.4.4).",
    ], level="deep"),
    InterviewQuestion("m04.i07", "How do you model drag, and what dominates the uncertainty?", [
        "a = -1/2 rho |v_rel| v_rel / B, B = m / (C_D A); v_rel relative to the co-rotating atmosphere (Vallado §8.6.2).",
        "Density: exponential tables, Jacchia, NRLMSIS-00, DTM, JB-08; driven by solar flux (F10.7) and geomagnetic activity (Ap) (Vallado §8.6.2).",
        "Density is the most difficult parameter; the area normal to the velocity (attitude) is also uncertain (Vallado p. 552).",
        "A drag parameter (e.g. B*) is estimated as a free parameter in orbit determination (Vallado §2.4.2).",
    ]),
    InterviewQuestion("m04.i08", "How fast does a circular orbit decay? How do you estimate the lifetime?", [
        "da/dt = -rho sqrt(mu a) / B; per revolution Delta a = -2 pi rho a^2 / B (Vallado §9.6.2).",
        "Lifetime is roughly H / |da/dt| at the start when the orbit spans several scale heights.",
        "Integrate quasi-circular decay through the density bands; density rises steeply as the orbit sinks, so the end goes fast.",
        "Lifetime depends heavily on the density model and the solar flux prediction (Vallado §10.10.2); give a range, not one number.",
    ]),
    InterviewQuestion("m04.i09", "What is a TLE and what is it good for? What are its limits?", [
        "Two-line element set: mean elements, plus B* and an epoch in UTC (Vallado §2.4.2).",
        "Use only with SGP4/SDP4: the elements are not osculating, so do not feed them to another propagator (Acciarini et al. 2024).",
        "Accuracy about 1 km at epoch, errors growing by about 1-3 km per day; no accuracy information in the TLE.",
        "Output frame is TEME; checksum and the two-digit year rule (57-99 -> 19xx) are classic traps (sgp4 package).",
    ]),
    InterviewQuestion("m04.i10", "SGP4 gives TEME. How do you get to an Earth-fixed frame, and what can go wrong?", [
        "TEME: true equator, mean equinox; rotate by GMST (1982 formula, with UT1) about z to pseudo-Earth-fixed (Vallado §3.7.4).",
        "Then polar motion to ITRF if needed (about 16 m in Vallado's Table 3-6 example).",
        "Treating TEME as J2000/GCRF ignores precession since 2000 (about 50 arcsec per year): about 10 km in Vallado's 2004 example, growing with time.",
        "UT1 versus UTC (kept within 0.9 s): 1 s of time error is about 465 m along the equator on the ground (omega_E R).",
    ], level="deep"),
    InterviewQuestion("m04.i11", "How do you check if a ground station can see a satellite?", [
        "Satellite and station in the same Earth-fixed frame; station from geodetic lat, lon, h on WGS-84.",
        "Line of sight to local ENU (or SEZ); elevation = asin(up . d / |d|) with the ellipsoid normal as up (Vallado §4.4.3).",
        "Visible when elevation exceeds the station's elevation mask.",
        "Pass prediction (a method): sample the elevation, then refine rise and set times with a root finder.",
    ]),
    InterviewQuestion("m04.i12", "Your J2 propagator and SGP4 disagree by 5 km after one day. Is that a bug?", [
        "Not necessarily: SGP4 includes drag (B*), more zonal terms and its own mean-element theory (Vallado §9.7.4).",
        "Initialising from the SGP4 osculating state is fine; using TLE mean elements as osculating is a bug (km errors at once).",
        "Check frame (TEME treated as inertial), units, constants (SGP4 uses WGS-72 by default).",
        "Separate effects: add perturbations one by one and watch along-track error growth.",
    ], level="deep"),
]


MODULE = Module(
    id="m04",
    title="Orbital mechanics II: perturbations and propagation",
    summary=("J2 and drag in a Cowell propagator, secular J2 effects and Sun-synchronous "
             "design, orbit decay, and TLE/SGP4 with ground tracks and visibility."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m04_perturbed_propagator.md",
    weeks=3,
    hardware="labs/m04_imu_logging_allan.md",
    extra={"workspace": "workspace/m04_perturbations.py"},
)
