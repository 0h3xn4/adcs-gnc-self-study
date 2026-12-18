"""Module 3 - Orbital mechanics I: the two-body problem.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 3.

Conventions:
* Drills use km, km/s and degrees (each prompt says so). The workspace and
  the graders use SI units (m, m/s, rad).
* mu_Earth = 398600.4418 km^3/s^2, R_E = 6378.137 km (WGS-84 a),
  WGS-84 e^2 = 6.69437999014e-3. Sources: Vallado 4th ed., constants
  table inside the back cover (mu, R_E); WGS-84 a also M&C 2.6.3 p. 34;
  exact f and e^2: Karney, arXiv:1109.4448, Table 1 (M&C p. 34 gives only
  f ~ 1/298.257 and e = 0.0818). Claims table: sources/m03.md.
* Classical elements [a, e, i, raan, argp, nu]; a < 0 for a hyperbola.
* DCMs are passive (Module 1): A_PN = R3(argp) R1(i) R3(raan) maps ECI
  components to perifocal components; ECEF = R3(GMST) ECI.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from gnclab.constants import MU_EARTH_KM as MU, R_EARTH_KM as RE
from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0
E2_WGS = 6.69437999014e-3  # WGS-84 first eccentricity squared
SIDEREAL_DEG_PER_DAY = 360.98564736629


# --------------------------------------------------------------------------
# Answer helpers
# --------------------------------------------------------------------------

def _A_elem(axis: int, angle: float) -> np.ndarray:
    """Passive elementary rotation (scipy is active)."""
    return Rot.from_rotvec(angle * np.eye(3)[axis]).as_matrix().T


def _A_pn(raan, i, argp):
    return _A_elem(2, argp) @ _A_elem(0, i) @ _A_elem(2, raan)


def _vec(v, n=4) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in v) + "]"


def _r(x, n):
    return float(np.round(float(x), n))


def _away_from(rng, lo, hi, bad, margin):
    """Uniform angle in [lo, hi] (deg) at least `margin` away from each value in `bad`."""
    while True:
        x = rng.uniform(lo, hi)
        if all(abs((x - b + 180) % 360 - 180) > margin for b in bad):
            return x


# --------------------------------------------------------------------------
# Lesson 1 drills - two-body problem
# --------------------------------------------------------------------------

def g_sma_from_rv(rng) -> Problem:
    r = _r(rng.uniform(6700, 30000), 1)
    v = _r(rng.uniform(0.8, 1.3) * np.sqrt(MU / r), 3)
    a = 1.0 / (2.0 / r - v * v / MU)
    return Problem(
        prompt=(f"A satellite is at r = {r:.1f} km with speed v = {v:.3f} km/s.\n"
                f"mu = {MU} km^3/s^2. Give the semi-major axis a (km). Use your m03.D1 result."),
        answer=a, atol=0.5, rtol=1e-4, unit="km",
        why=("Solve your m03.D1 result (vis-viva) for a. Or in two steps: eps = v^2/2 - mu/r, "
             "then a = -mu/(2 eps) (Vallado 1.3.3)."),
    )


def g_visviva_speed(rng) -> Problem:
    a = _r(rng.uniform(7000, 40000), 0)
    e = rng.uniform(0.0, 0.7)
    r = _r(a * (1 + e * np.cos(rng.uniform(0, 2 * np.pi))), 0)
    r = max(r, 6600.0)
    v = np.sqrt(MU * (2.0 / r - 1.0 / a))
    return Problem(
        prompt=(f"Orbit with a = {a:.0f} km. The satellite is at r = {r:.0f} km.\n"
                f"mu = {MU} km^3/s^2. Give its speed (km/s). Use your m03.D1 result."),
        answer=v, atol=1e-3, rtol=1e-4, unit="km/s",
        why=("Your m03.D1 result (vis-viva, Vallado 1.3.3) gives the speed from r and a only. "
             "You do not need e."),
    )


def g_vinf(rng) -> Problem:
    r = _r(rng.uniform(6600, 50000), 0)
    v = _r(rng.uniform(1.05, 1.6) * np.sqrt(2 * MU / r), 3)
    return Problem(
        prompt=(f"At r = {r:.0f} km a probe moves at v = {v:.3f} km/s. mu = {MU} km^3/s^2.\n"
                "Give the hyperbolic excess speed v_inf (km/s)."),
        answer=np.sqrt(v * v - 2 * MU / r), atol=2e-3, rtol=1e-4, unit="km/s",
        why="Energy is conserved: v^2/2 - mu/r = v_inf^2/2, so v_inf^2 = v^2 - 2 mu/r.",
    )


def g_period_circular(rng) -> Problem:
    z = float(rng.integers(200, 36000))
    a = RE + z
    return Problem(
        prompt=(f"Circular orbit at altitude {z:.0f} km. R_E = {RE} km, mu = {MU} km^3/s^2.\n"
                "Give the period in minutes."),
        answer=2 * np.pi * np.sqrt(a ** 3 / MU) / 60.0, atol=0.01, rtol=1e-4, unit="min",
        why="T = 2 pi sqrt(a^3/mu), with a = R_E + altitude for a circle.",
    )


def g_sma_from_period(rng) -> Problem:
    T = _r(rng.uniform(1.5, 30.0), 2)
    return Problem(
        prompt=(f"An orbit has period T = {T:.2f} h. mu = {MU} km^3/s^2.\n"
                "Give the semi-major axis a (km)."),
        answer=(MU * (T * 3600 / (2 * np.pi)) ** 2) ** (1 / 3), atol=0.5, rtol=1e-4, unit="km",
        why="Kepler's third law: a^3 = mu (T / 2 pi)^2. The period depends on a only.",
    )


def g_ecc_from_radii(rng) -> Problem:
    zp = float(rng.integers(200, 2000))
    za = float(rng.integers(int(zp) + 100, 40000))
    rp, ra = RE + zp, RE + za
    return Problem(
        prompt=(f"Perigee altitude {zp:.0f} km, apogee altitude {za:.0f} km, "
                f"R_E = {RE} km.\nGive the eccentricity e."),
        answer=(ra - rp) / (ra + rp), atol=1e-4, rtol=0.0,
        why="r_p = a(1 - e), r_a = a(1 + e), so e = (r_a - r_p)/(r_a + r_p). Use radii, not altitudes.",
    )


def g_conic_radius(rng) -> Problem:
    p = _r(rng.uniform(7000, 20000), 0)
    e = _r(rng.uniform(0.05, 0.8), 3)
    nu = float(rng.integers(0, 360))
    return Problem(
        prompt=(f"Conic with p = {p:.0f} km and e = {e:.3f}.\n"
                f"Give the radius r (km) at true anomaly nu = {nu:.0f} deg."),
        answer=p / (1 + e * np.cos(nu * D2R)), atol=0.5, rtol=1e-4, unit="km",
        why="Conic equation: r = p / (1 + e cos nu), with p = h^2/mu = a(1 - e^2).",
    )


# --------------------------------------------------------------------------
# Lesson 2 drills - orbital elements
# --------------------------------------------------------------------------

def _h_vector(rng):
    i = _away_from(rng, 10, 170, [90], 2)
    raan = _away_from(rng, 0, 360, [0], 1)
    hmag = rng.uniform(5e4, 1.2e5)
    w = np.array([np.sin(raan * D2R) * np.sin(i * D2R), -np.cos(raan * D2R) * np.sin(i * D2R),
                  np.cos(i * D2R)])
    return np.round(hmag * w, 0)


def g_inclination(rng) -> Problem:
    h = _h_vector(rng)
    return Problem(
        prompt=f"h = {_vec(h, 0)} km^2/s (ECI). Give the inclination i (deg).",
        answer=np.degrees(np.arccos(h[2] / np.linalg.norm(h))), atol=0.01, rtol=0.0, unit="deg",
        why="cos i = h_z / |h|. i is in [0, 180] deg, so acos needs no quadrant check.",
    )


def g_raan(rng) -> Problem:
    h = _h_vector(rng)
    return Problem(
        prompt=f"h = {_vec(h, 0)} km^2/s (ECI). Give the RAAN (deg, 0..360).",
        answer=np.degrees(np.arctan2(h[0], -h[1])) % 360, atol=0.01, rtol=0.0, unit="deg", period=360,
        why=("Node vector n = k x h = [-h_y, h_x, 0]. cos(RAAN) = n_x/|n|; "
             "if n_y < 0 then RAAN = 360 deg - acos(...)."),
    )


def g_true_anomaly(rng) -> Problem:
    p = _r(rng.uniform(8000, 20000), 0)
    e = _r(rng.uniform(0.1, 0.7), 3)
    nu_true = _away_from(rng, 0, 360, [0, 180], 20)
    r = _r(p / (1 + e * np.cos(nu_true * D2R)), 1)
    sign = "positive" if nu_true < 180 else "negative"
    c = np.clip((p / r - 1) / e, -1, 1)
    nu = np.degrees(np.arccos(c))
    if sign == "negative":
        nu = 360 - nu
    return Problem(
        prompt=(f"p = {p:.0f} km, e = {e:.3f}, r = {r:.1f} km, and r . v is {sign}.\n"
                "Give the true anomaly nu (deg, 0..360)."),
        answer=nu, atol=0.05, rtol=0.0, unit="deg", period=360,
        why=("cos nu = (p/r - 1)/e. r . v > 0 means moving away from periapsis: nu in (0, 180). "
             "r . v < 0: nu = 360 deg - acos(...)."),
    )


def g_argp(rng) -> Problem:
    raan, inc = float(rng.integers(0, 360)), float(rng.integers(10, 170))
    w = _away_from(rng, 0, 360, [0, 180], 15)
    e = rng.uniform(0.05, 0.6)
    ev = np.round(e * _A_pn(raan * D2R, inc * D2R, w * D2R).T @ np.array([1.0, 0, 0]), 4)
    n = np.array([np.cos(raan * D2R), np.sin(raan * D2R), 0.0])
    ans = np.degrees(np.arccos(n @ ev / np.linalg.norm(ev)))
    if ev[2] < 0:
        ans = 360 - ans
    return Problem(
        prompt=(f"RAAN = {raan:.0f} deg, i = {inc:.0f} deg, eccentricity vector "
                f"e = {_vec(ev)} (ECI).\nGive the argument of periapsis (deg, 0..360)."),
        answer=ans, atol=0.05, rtol=0.0, unit="deg", period=360,
        why=("cos(argp) = n . e / (|n| |e|) with n the node vector. If e_z < 0, periapsis is "
             "south of the equator: argp = 360 deg - acos(...)."),
    )


def g_arg_latitude(rng) -> Problem:
    raan, inc = float(rng.integers(0, 360)), float(rng.integers(10, 170))
    u = _away_from(rng, 0, 360, [0, 180], 15)
    a = _r(rng.uniform(6800, 42164), 0)
    r = np.round(_A_pn(raan * D2R, inc * D2R, u * D2R).T @ np.array([a, 0, 0]), 1)
    n = np.array([np.cos(raan * D2R), np.sin(raan * D2R), 0.0])
    ans = np.degrees(np.arccos(n @ r / np.linalg.norm(r)))
    if r[2] < 0:
        ans = 360 - ans
    return Problem(
        prompt=(f"Circular orbit, RAAN = {raan:.0f} deg, i = {inc:.0f} deg.\n"
                f"r = {_vec(r, 1)} km (ECI). Give the argument of latitude u (deg, 0..360)."),
        answer=ans, atol=0.05, rtol=0.0, unit="deg", period=360,
        why=("u is the angle from the ascending node to r: cos u = n . r / (|n| |r|). "
             "If r_z < 0 the satellite is south of the equator: u = 360 deg - acos(...)."),
    )


def g_true_longitude(rng) -> Problem:
    lam = _away_from(rng, 0, 360, [0], 3)
    a = _r(rng.uniform(6800, 42164), 0)
    retro = bool(rng.random() < 0.4)
    ang = -lam if retro else lam
    r = np.round(a * np.array([np.cos(ang * D2R), np.sin(ang * D2R), 0.0]), 1)
    ans = np.degrees(np.arctan2(r[1], r[0]))
    ans = (-ans if retro else ans) % 360
    kind = "retrograde (h along -z)" if retro else "prograde (h along +z)"
    return Problem(
        prompt=(f"Circular equatorial orbit, {kind}.\nr = {_vec(r, 1)} km (ECI). "
                "Give the true longitude (deg, 0..360), measured from the x axis in the "
                "direction of motion."),
        answer=ans, atol=0.05, rtol=0.0, unit="deg", period=360,
        why=("Course convention: true longitude = angle from the x axis to r in the direction "
             "of motion. Prograde: atan2(y, x). Retrograde: the motion is clockwise seen from +z, "
             "so the angle is -atan2(y, x), wrapped to 0..360. (Vallado Eq. 2-92 measures it "
             "eastward instead and mentions this alternative in a footnote on p. 101.)"),
    )


# --------------------------------------------------------------------------
# Lesson 3 drills - Kepler's equation and propagation
# --------------------------------------------------------------------------

def g_mean_from_E(rng) -> Problem:
    E = float(rng.integers(10, 350))
    e = _r(rng.uniform(0.05, 0.9), 3)
    return Problem(
        prompt=f"e = {e:.3f}, eccentric anomaly E = {E:.0f} deg. Give the mean anomaly M (deg).",
        answer=E - np.degrees(e * np.sin(E * D2R)), atol=0.01, rtol=0.0, unit="deg",
        why="Kepler's equation M = E - e sin E, with E in RADIANS inside the formula.",
    )


def g_newton_step(rng) -> Problem:
    M = _r(rng.uniform(0.2, 3.0), 3)
    e = _r(rng.uniform(0.1, 0.8), 2)
    E1 = M - (M - e * np.sin(M) - M) / (1 - e * np.cos(M))
    return Problem(
        prompt=(f"Solve M = E - e sin E with Newton's method. M = {M:.3f} rad, e = {e:.2f}.\n"
                "Start at E0 = M. Give E1 after one Newton step (rad). Use your m03.D6 result."),
        answer=E1, atol=1e-4, rtol=0.0, unit="rad",
        why=("Evaluate your m03.D6 iterate once with Ek = E0 = M (Newton-Raphson, Vallado "
             "2.2.5). Work in radians."),
    )


def g_mean_hyp(rng) -> Problem:
    H = _r(rng.uniform(0.2, 3.0), 2)
    e = _r(rng.uniform(1.1, 3.0), 2)
    return Problem(
        prompt=f"Hyperbola, e = {e:.2f}, hyperbolic anomaly H = {H:.2f}. Give the mean anomaly M.",
        answer=e * np.sinh(H) - H, atol=1e-3, rtol=1e-4,
        why="Hyperbolic Kepler equation: M = e sinh H - H.",
    )


def g_E_from_nu(rng) -> Problem:
    nu = float(rng.integers(5, 355))
    e = _r(rng.uniform(0.05, 0.9), 2)
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu * D2R / 2), np.sqrt(1 + e) * np.cos(nu * D2R / 2))
    return Problem(
        prompt=(f"e = {e:.2f}, true anomaly nu = {nu:.0f} deg. Give the eccentric anomaly E "
                "(deg, 0..360). Use your m03.D5 result."),
        answer=np.degrees(E) % 360, atol=0.01, rtol=0.0, unit="deg", period=360,
        why=("Use your m03.D5 half-angle relation (Vallado 2.2). E and nu are always in the same "
             "half-revolution (both below or both above 180 deg)."),
    )


def g_nu_from_E(rng) -> Problem:
    E = float(rng.integers(5, 355))
    e = _r(rng.uniform(0.05, 0.9), 2)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E * D2R / 2), np.sqrt(1 - e) * np.cos(E * D2R / 2))
    return Problem(
        prompt=(f"e = {e:.2f}, eccentric anomaly E = {E:.0f} deg. Give the true anomaly nu "
                "(deg, 0..360). Invert your m03.D5 result."),
        answer=np.degrees(nu) % 360, atol=0.01, rtol=0.0, unit="deg", period=360,
        why=("Solve your m03.D5 half-angle relation for nu (Vallado 2.2). Keep nu in the same "
             "half-revolution as E."),
    )


def g_tof(rng) -> Problem:
    a = _r(rng.uniform(7000, 30000), 0)
    e = _r(rng.uniform(0.05, 0.7), 3)
    nu = float(rng.integers(10, 350))
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu * D2R / 2), np.sqrt(1 + e) * np.cos(nu * D2R / 2))
    E %= 2 * np.pi
    t = (E - e * np.sin(E)) / np.sqrt(MU / a ** 3) / 60.0
    return Problem(
        prompt=(f"a = {a:.0f} km, e = {e:.3f}, mu = {MU} km^3/s^2.\n"
                f"Give the time (min) from periapsis to nu = {nu:.0f} deg (0 <= t < T)."),
        answer=t, atol=0.02, rtol=1e-4, unit="min",
        why="nu -> E (half-angle formula), then M = E - e sin E, t = M / n with n = sqrt(mu/a^3).",
    )


def _fg_orbit(rng):
    p = _r(rng.uniform(8000, 20000), 0)
    e = rng.uniform(0.05, 0.6)
    nu0 = rng.uniform(0, 360)
    dnu = float(rng.integers(10, 170))
    r0 = _r(p / (1 + e * np.cos(nu0 * D2R)), 1)
    r = _r(p / (1 + e * np.cos((nu0 + dnu) * D2R)), 1)
    return p, r0, r, dnu


def g_f_coefficient(rng) -> Problem:
    p, r0, r, dnu = _fg_orbit(rng)
    return Problem(
        prompt=(f"p = {p:.0f} km, r0 = {r0:.1f} km, r = {r:.1f} km, the true anomaly grows by "
                f"{dnu:.0f} deg.\nGive the Lagrange coefficient f (r = f r0_vec + g v0_vec)."),
        answer=1 - r / p * (1 - np.cos(dnu * D2R)), atol=1e-4, rtol=0.0,
        why="f = 1 - (r/p)(1 - cos(dnu)).",
    )


def g_g_coefficient(rng) -> Problem:
    p, r0, r, dnu = _fg_orbit(rng)
    return Problem(
        prompt=(f"p = {p:.0f} km, r0 = {r0:.1f} km, r = {r:.1f} km, the true anomaly grows by "
                f"{dnu:.0f} deg, mu = {MU} km^3/s^2.\nGive the Lagrange coefficient g (s)."),
        answer=r * r0 * np.sin(dnu * D2R) / np.sqrt(MU * p), atol=0.05, rtol=1e-4, unit="s",
        why="g = r r0 sin(dnu) / sqrt(mu p) = r r0 sin(dnu) / h.",
    )


# --------------------------------------------------------------------------
# Lesson 4 drills - frames and time
# --------------------------------------------------------------------------

def _jd(d: dt.datetime) -> float:
    return 2451545.0 + (d - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400.0


def g_julian_date(rng) -> Problem:
    d = dt.datetime(int(rng.integers(2000, 2050)), int(rng.integers(1, 13)),
                    int(rng.integers(1, 29)), int(rng.integers(0, 24)), int(rng.integers(0, 60)))
    return Problem(
        prompt=f"Give the Julian date of {d:%Y-%m-%d %H:%M}:00 UT1.",
        answer=_jd(d), atol=2e-5, rtol=0.0, unit="days",
        why=("JD = 367 Y - INT(7 (Y + INT((M + 9)/12)) / 4) + INT(275 M / 9) + D + 1721013.5 "
             "+ hours/24 (valid 1 Mar 1900 - 28 Feb 2100). A Julian day starts at noon; J2000.0 = 2451545.0."),
    )


def g_centuries(rng) -> Problem:
    jd = _r(rng.uniform(2440000, 2470000), 4)
    return Problem(
        prompt=f"JD_UT1 = {jd:.4f}. Give T_UT1, Julian centuries since J2000.0.",
        answer=(jd - 2451545.0) / 36525.0, atol=2e-8, rtol=0.0,
        why="T = (JD - 2451545.0) / 36525. A Julian century has exactly 36525 days.",
    )


def g_gmst_advance(rng) -> Problem:
    while True:
        th0 = _r(rng.uniform(0, 360), 4)
        hh, mm = int(rng.integers(0, 24)), int(rng.integers(0, 60))
        ans = (th0 + SIDEREAL_DEG_PER_DAY * (hh + mm / 60) / 24) % 360
        if 0.1 < ans < 359.9:
            break
    return Problem(
        prompt=(f"GMST at 0h UT1 today is {th0:.4f} deg. Give GMST (deg, 0..360) at "
                f"{hh:02d}:{mm:02d} UT1 the same day.\nUse the rate 360.98564736629 deg per "
                "solar day."),
        answer=ans, atol=5e-3, rtol=0.0, unit="deg", period=360,
        why=("Earth turns 360.9856 deg per solar day relative to the stars (one extra turn per "
             "year), so GMST = GMST_0h + 360.98564736629 * (UT1 hours / 24), modulo 360."),
    )


def g_eci_to_ecef(rng) -> Problem:
    th = float(rng.integers(0, 360))
    r = np.round(rng.normal(size=3) * 5000, 1)
    return Problem(
        prompt=(f"GMST = {th:.0f} deg. r_ECI = {_vec(r, 1)} km.\n"
                "Give r_ECEF (km, 3 numbers). Ignore precession, nutation, polar motion."),
        answer=_A_elem(2, th * D2R) @ r, atol=0.05, rtol=0.0, unit="km",
        why=("r_ECEF = R3(GMST) r_ECI, with the passive R3: x' = cos(th) x + sin(th) y, "
             "y' = -sin(th) x + cos(th) y, z' = z."),
    )


def g_geodetic(rng) -> Problem:
    lat = _r(rng.uniform(-89, 89), 2)
    lon = _r(rng.uniform(-180, 180), 2)
    h = _r(rng.uniform(0, 1000), 1)
    phi, lam = lat * D2R, lon * D2R
    N = RE / np.sqrt(1 - E2_WGS * np.sin(phi) ** 2)
    r = np.array([(N + h) * np.cos(phi) * np.cos(lam), (N + h) * np.cos(phi) * np.sin(lam),
                  (N * (1 - E2_WGS) + h) * np.sin(phi)])
    return Problem(
        prompt=(f"Geodetic lat = {lat:.2f} deg, lon = {lon:.2f} deg, h = {h:.1f} km on WGS-84\n"
                f"(a = {RE} km, e^2 = {E2_WGS}). Give r_ECEF (km, 3 numbers).\n"
                "For z, use your m03.D8 result."),
        answer=r, atol=0.01, rtol=0.0, unit="km",
        why=("N = a / sqrt(1 - e^2 sin^2(lat)); x = (N + h) cos(lat) cos(lon), "
             "y = (N + h) cos(lat) sin(lon) (M&C 2.6.3, which writes lat as lambda and lon "
             "as phi). z is your m03.D8 result."),
    )


def g_ric_velocity(rng) -> Problem:
    el = (rng.uniform(7000, 20000), rng.uniform(0.05, 0.5), rng.uniform(0.2, 2.9),
          rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))
    a, e, i, raan, argp, nu = el
    p = a * (1 - e * e)
    rp = p / (1 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0])
    vp = np.sqrt(MU / p) * np.array([-np.sin(nu), e + np.cos(nu), 0])
    A = _A_pn(raan, i, argp)
    r, v = np.round(A.T @ rp, 1), np.round(A.T @ vp, 4)
    R = r / np.linalg.norm(r)
    h = np.cross(r, v)
    C = h / np.linalg.norm(h)
    In = np.cross(C, R)
    return Problem(
        prompt=(f"r = {_vec(r, 1)} km, v = {_vec(v, 4)} km/s (ECI).\n"
                "Give v in RIC components [v_R, v_I, v_C] (km/s)."),
        answer=np.array([v @ R, v @ In, v @ C]), atol=2e-3, rtol=0.0, unit="km/s",
        why=("R = r/|r|, C = h/|h|, I = C x R. v_R = v . R (radial rate), v_I = |h|/|r|, "
             "and v_C = 0 because v lies in the orbit plane."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m03.energy", "Energy, vis-viva and escape", [g_sma_from_rv, g_visviva_speed, g_vinf]),
    Concept("m03.period", "Kepler's third law", [g_period_circular, g_sma_from_period]),
    Concept("m03.conics", "Conic geometry", [g_ecc_from_radii, g_conic_radius]),
    Concept("m03.coe-h", "Inclination and node from h", [g_inclination, g_raan]),
    Concept("m03.coe-quadrants", "Element quadrant checks", [g_true_anomaly, g_argp]),
    Concept("m03.special-angles", "Circular and equatorial orbits", [g_arg_latitude, g_true_longitude]),
    Concept("m03.kepler-eq", "Kepler's equation", [g_mean_from_E, g_newton_step, g_mean_hyp]),
    Concept("m03.anomalies", "True and eccentric anomaly", [g_E_from_nu, g_nu_from_E]),
    Concept("m03.time-of-flight", "Time of flight on an ellipse", [g_tof]),
    Concept("m03.lagrange-fg", "Lagrange f and g coefficients", [g_f_coefficient, g_g_coefficient]),
    Concept("m03.julian-date", "Julian date and J2000", [g_julian_date, g_centuries]),
    Concept("m03.sidereal", "Sidereal time and ECI to ECEF", [g_gmst_advance, g_eci_to_ecef]),
    Concept("m03.geodetic", "Geodetic coordinates on WGS-84", [g_geodetic]),
    Concept("m03.local-frames", "RIC and LVLH frames", [g_ric_velocity]),
]}


# --------------------------------------------------------------------------
# Derivations (checked with sympy, see gnclab.derive)
# --------------------------------------------------------------------------

def _s_visviva(rng):
    a = rng.uniform(1, 5)
    return {"mu": rng.uniform(1, 10), "a": a, "r": rng.uniform(0.2 * a, 1.8 * a)}


def _s_ecc(rng):
    mu, a, e = rng.uniform(1, 5), rng.uniform(1, 4), rng.uniform(0, 0.95)
    return {"mu": mu, "eps": -mu / (2 * a), "h": np.sqrt(mu * a * (1 - e * e))}


def _s_vr(rng):
    return {"mu": rng.uniform(1, 5), "h": rng.uniform(0.5, 3), "e": rng.uniform(0, 2),
            "nu": rng.uniform(-3, 3)}


def _s_fpa(rng):
    return {"e": rng.uniform(0, 0.95), "nu": rng.uniform(-3.1, 3.1)}


def _s_half(rng):
    return {"e": rng.uniform(0, 0.95), "nu": rng.uniform(-3.0, 3.0)}


def _s_newton(rng):
    return {"Ek": rng.uniform(0, 6), "M": rng.uniform(0, 6), "e": rng.uniform(0, 0.95)}


def _s_f(rng):
    a = rng.uniform(1, 3)
    return {"a": a, "r0": rng.uniform(0.3 * a, 1.7 * a), "dE": rng.uniform(-3, 3)}


def _s_geo(rng):
    return {"a": rng.uniform(1, 2), "e": rng.uniform(0, 0.5), "lat": rng.uniform(-1.5, 1.5),
            "h": rng.uniform(-0.1, 1.0)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m03.D1", "m03.L1",
        "Start from the energy integral and eps = -mu/(2a). Give the speed squared v^2 on a "
        "conic as a function of mu, r and a (vis-viva).",
        ["mu", "r", "a"], "mu*(2/r - 1/a)", _s_visviva),
    Derivation(
        "m03.D2", "m03.L1",
        "Take the dot product of the eccentricity vector e = (v x h)/mu - r/|r| with itself and "
        "use the energy. Give |e| in terms of mu, the specific energy eps and h = |h|.",
        ["mu", "eps", "h"], "sqrt(1 + 2*eps*h**2/mu**2)", _s_ecc),
    Derivation(
        "m03.D3", "m03.L2",
        "Differentiate the conic equation r = p/(1 + e cos(nu)) in time. Use h = r^2 dnu/dt and "
        "p = h^2/mu. Give the radial velocity dr/dt in terms of mu, h, e and nu.",
        ["mu", "h", "e", "nu"], "mu/h*e*sin(nu)", _s_vr),
    Derivation(
        "m03.D4", "m03.L2",
        "The flight-path angle gamma is the angle of v above the local horizontal "
        "(tan(gamma) = v_r / v_t). Give gamma in terms of e and nu for an ellipse.",
        ["e", "nu"], "atan(e*sin(nu)/(1 + e*cos(nu)))", _s_fpa),
    Derivation(
        "m03.D5", "m03.L3",
        "Use r = a(1 - e cos E) and the perifocal coordinates x = a(cos E - e) = r cos(nu). "
        "Give tan(E/2) in terms of e and nu.",
        ["e", "nu"], "sqrt((1 - e)/(1 + e))*tan(nu/2)", _s_half),
    Derivation(
        "m03.D6", "m03.L3",
        "Apply Newton's method to F(E) = E - e sin(E) - M. Give the next iterate in terms of "
        "the current iterate Ek, M and e.",
        ["Ek", "M", "e"], "Ek - (Ek - e*sin(Ek) - M)/(1 - e*cos(Ek))", _s_newton),
    Derivation(
        "m03.D7", "m03.L3",
        "On an ellipse write r = f r0_vec + g v0_vec. Work in the perifocal frame with "
        "x = a(cos E - e), y = a sqrt(1 - e^2) sin E. Give f in terms of a, r0 = |r0_vec| and "
        "dE = E - E0.",
        ["a", "r0", "dE"], "1 - a/r0*(1 - cos(dE))", _s_f),
    Derivation(
        "m03.D8", "m03.L4",
        "A point at geodetic latitude lat and height h above an ellipsoid with semi-major axis a "
        "and first eccentricity e (e^2 = f(2 - f)). Give its ECEF z coordinate.",
        ["a", "e", "lat", "h"], "(a*(1 - e**2)/sqrt(1 - e**2*sin(lat)**2) + h)*sin(lat)", _s_geo),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m03.L1", "The two-body problem",
        "notebooks/m03/L1_two_body.ipynb", "graders/m03/test_l1_two_body.py",
        ["m03.energy", "m03.period", "m03.conics"],
        ["Write the two-body equation of motion and integrate it.",
         "Compute and use the integrals: angular momentum, energy, eccentricity vector.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Calculate radius, speed and period with the conic equation, vis-viva and Kepler's third law."]),
    Lesson(
        "m03.L2", "Classical orbital elements",
        "notebooks/m03/L2_orbital_elements.ipynb", "graders/m03/test_l2_elements.py",
        ["m03.coe-h", "m03.coe-quadrants", "m03.special-angles"],
        ["Convert a state vector to classical elements and back.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Determine the correct quadrant of every angle element.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Compute the special angles for circular and equatorial orbits."]),
    Lesson(
        "m03.L3", "Kepler's equation and propagation",
        "notebooks/m03/L3_kepler_propagation.ipynb", "graders/m03/test_l3_kepler.py",
        ["m03.kepler-eq", "m03.anomalies", "m03.time-of-flight", "m03.lagrange-fg"],
        ["Solve Kepler's equation robustly for e up to 0.99 and for hyperbolas.",
         "Convert between true, eccentric, hyperbolic and mean anomaly.",
         "Propagate a state with f and g functions and verify it numerically."]),
    Lesson(
        "m03.L4", "Frames and time",
        "notebooks/m03/L4_frames_and_time.ipynb", "graders/m03/test_l4_frames_time.py",
        ["m03.julian-date", "m03.sidereal", "m03.geodetic", "m03.local-frames"],
        ["Compute Julian dates and GMST (IAU-82).",
         "Rotate ECI to ECEF and state what that simple rotation ignores.",
         "Convert between geodetic coordinates and ECEF; build RIC and LVLH frames."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m03.i01", "Which quantities are conserved in the two-body problem, and why?", [
        "Specific energy eps = v^2/2 - mu/r: the force is conservative (potential -mu/r).",
        "Angular momentum h = r x v: the force is central, so the torque about the centre is zero; motion stays in a plane.",
        "Eccentricity vector (Vallado Eq. 1-23, 2-78): constant, points to periapsis; the orbit does not turn in its plane.",
        "Use them as checks: drift in a numerical propagation shows integrator error (or a perturbation).",
    ]),
    InterviewQuestion("m03.i02", "Derive or state vis-viva and use it to compare circular and escape speed.", [
        "v^2 = mu (2/r - 1/a), from the energy integral with eps = -mu/(2a).",
        "Circular: a = r, v_c = sqrt(mu/r). Escape: a -> infinity, v_esc = sqrt(2 mu/r) = sqrt(2) v_c.",
        "LEO numbers (r = 6778 km): about 7.7 km/s circular, about 10.8 km/s escape.",
        "Hyperbola: v_inf^2 = -mu/a (Vallado 1.3.3), so v^2 = v_esc^2 + v_inf^2.",
    ]),
    InterviewQuestion("m03.i03", "Which orbital elements become undefined, and how do you handle that in software?", [
        "Circular (e = 0): argument of periapsis and true anomaly are undefined; use the argument of latitude u.",
        "Equatorial (i = 0 or 180 deg): the node is undefined; use the true longitude of periapsis (Vallado Eq. 2-87).",
        "Circular equatorial: use the true longitude.",
        "Near these cases angles change rapidly; Vallado recommends an alternate set such as equinoctial elements (2.4.1), or keep the Cartesian state.",
    ]),
    InterviewQuestion("m03.i04", "How do you solve Kepler's equation robustly?", [
        "Newton on F(E) = E - e sin E - M; F' = 1 - e cos E is small near E = 0 when e -> 1.",
        "A good start value matters: the start must be close enough for the linear step (Vallado 2.2.5); E0 = M struggles at small M and e near 1 (Fig. 2-10); Vallado's algorithm in 2.2.5 starts at M +/- e, and he compares other starts, e.g. series starts, under 'Hybrid Solutions' (pp. 74-77).",
        "Reduce M to [-pi, pi] or [0, 2 pi) first, add the revolutions back afterwards.",
        "Limit the iterations, test convergence on the step size, and know that the hyperbolic case uses e sinh H - H.",
    ]),
    InterviewQuestion("m03.i05", "What are f and g functions and what properties do they have?", [
        "r(t) = f r0 + g v0, v(t) = fdot r0 + gdot v0: the motion stays in the plane of r0 and v0.",
        "Closed forms in Delta nu, Delta E or a universal variable.",
        "f gdot - fdot g = 1 (conservation of angular momentum), a good numerical check.",
        "Universal variables handle ellipse, parabola and hyperbola with one formulation.",
    ], level="deep"),
    InterviewQuestion("m03.i06", "Explain mean, eccentric and true anomaly.", [
        "True anomaly: the actual angle from periapsis to the satellite, seen from the focus.",
        "Eccentric anomaly: the angle on the auxiliary circle, seen from the centre of the ellipse.",
        "Mean anomaly: grows linearly in time, M = n (t - t_p), n = sqrt(mu/a^3).",
        "Links: M = E - e sin E (Kepler) and tan(E/2) = sqrt((1-e)/(1+e)) tan(nu/2) (same half-plane).",
    ]),
    InterviewQuestion("m03.i07", "What is the difference between ECI and ECEF, and what does a simple GMST rotation ignore?", [
        "ECI is (quasi-)inertial: Newton's laws hold there; ECEF rotates with the Earth.",
        "The simple model: r_ECEF = R3(GMST) r_ECI.",
        "It ignores precession and nutation of the Earth's axis and polar motion; the IAU-76/FK5 or IAU-2006/2000 chain includes them.",
        "Error scale: general precession is about 50 arcsec per year (Vallado p. 206), so after 25 years about 0.35 deg, some 250 km at GEO radius; use the full model for real operations.",
    ]),
    InterviewQuestion("m03.i08", "Sidereal versus solar day: what is the difference and why?", [
        "Sidereal day (rotation relative to the stars) is about 23 h 56 min 4 s.",
        "Solar day (relative to the Sun) is 24 h, because the Earth also moves about 1 deg per day on its orbit.",
        "So GMST advances about 360.9856 deg per solar day.",
        "A geosynchronous orbit has a period of one sidereal day, not one solar day (Vallado p. 30, Example 1-1).",
    ]),
    InterviewQuestion("m03.i09", "Geodetic versus geocentric latitude: what is the difference?", [
        "Geocentric latitude: angle of the position vector above the equator.",
        "Geodetic latitude: angle of the ellipsoid normal (local vertical) above the equator.",
        "The difference reaches about 0.19 deg (about 11.5 arcmin) near 45 deg latitude on WGS-84 (M&C p. 35: 12 arcmin at most).",
        "Geodetic from ECEF needs iteration or a closed-form method; watch the poles (x = y = 0).",
    ]),
    InterviewQuestion("m03.i10", "Define the RIC frame, say how it differs from the course LVLH, and give a use.", [
        "R along r, C along h = r x v, I = C x R completes the right-handed frame.",
        "I equals the velocity direction only where the flight-path angle is zero: circular orbits, periapsis, apoapsis (Vallado p. 156).",
        "Uses: relative motion (Clohessy-Wiltshire, a rotated RSW, Vallado p. 389), rendezvous, describing orbital errors (radial/along/cross-track).",
        "Several LVLH conventions exist (e.g. M&C Eq. 2.78: z to nadir, y = -h); always state the axes.",
    ]),
    InterviewQuestion("m03.i11", "How do you verify an orbit propagator?", [
        "Conserved quantities: energy, h, eccentricity vector (two-body).",
        "Compare with an independent tool or a high-accuracy numerical integration; check relative errors.",
        "Textbook test cases with published numbers; forward-then-backward propagation returns the start state.",
        "Edge cases: e near 0 and near 1, hyperbolas, equatorial orbits, dt negative, many revolutions.",
    ], level="deep"),
    InterviewQuestion("m03.i12", "What is a Julian date and why do we use J2000 and time scales?", [
        "A continuous day count from noon, 1 Jan 4713 BC (Julian calendar); no months or leap-year logic.",
        "J2000.0 = JD 2451545.0 (2000-01-01 12:00 TT) is the epoch from which Julian centuries are counted in the GMST and precession-nutation formulas (Vallado pp. 183-184).",
        "Time scales differ: UTC (with leap seconds), UT1 (Earth rotation, |UT1 - UTC| < 0.9 s), TAI, TT = TAI + 32.184 s.",
        "Earth rotation (GMST) uses UT1; ephemerides and dynamics use TT/TDB.",
    ]),
]


MODULE = Module(
    id="m03",
    title="Orbital mechanics I: the two-body problem",
    summary=("Two-body motion, classical orbital elements, Kepler's equation, propagation "
             "with f and g functions, time scales and Earth frames. The basis of orbit "
             "determination (Module 8)."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m03_two_body_propagator.md",
    weeks=3,
    hardware="labs/m03_imu_bringup.md",
    extra={"workspace": "workspace/m03_orbits.py"},
)
