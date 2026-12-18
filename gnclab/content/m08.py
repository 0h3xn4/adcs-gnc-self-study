"""Module 8 - Flight dynamics: manoeuvres, Lambert, orbit determination.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 8.

Conventions:
* SI units (m, m/s, s, kg, rad) unless a prompt says km or deg.
* mu = 3.986004418e14 m^3/s^2, R_E = 6378137.0 m, g0 = 9.80665 m/s^2.
* Prograde: (r x v)_z > 0.
* RIC frame (Hill, Vallado RSW): x radial out, z along the chief's angular
  momentum, y = z x x (in-track). Not the course LVLH of M03 L4 (M&C Eq. 2.78).
  CW equations:
      xdd - 3 n^2 x - 2 n yd = 0,  ydd + 2 n xd = 0,  zdd + n^2 z = 0.
"""

from __future__ import annotations

import numpy as np

from gnclab.constants import MU_EARTH as MU, MU_EARTH_KM as MU_KM, R_EARTH as R_E, G0
from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0


def _vec(v, n=3) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in v) + "]"


def _r(x, n):
    return float(np.round(float(x), n))


# --------------------------------------------------------------------------
# Drill generators, grouped by concept
# --------------------------------------------------------------------------

# ---- L1: rocket equation ----

def g_rocket_dv(rng) -> Problem:
    isp = float(rng.integers(220, 460))
    m0 = float(rng.integers(500, 5000))
    mf = _r(m0 * rng.uniform(0.3, 0.9), 0)
    return Problem(
        prompt=(f"A stage has Isp = {isp:.0f} s. It burns from {m0:.0f} kg down to {mf:.0f} kg.\n"
                "Give the ideal delta-v (m/s). Use g0 = 9.80665 m/s^2."),
        answer=isp * G0 * np.log(m0 / mf), unit="m/s",
        why="Ideal rocket equation: dv = Isp g0 ln(m0 / mf) (Vallado §6.7.1).",
    )


def g_prop_mass(rng) -> Problem:
    isp = float(rng.integers(220, 330))
    m0 = float(rng.integers(100, 2000))
    dv = float(rng.integers(5, 400))
    return Problem(
        prompt=(f"A satellite of {m0:.0f} kg (wet) with Isp = {isp:.0f} s needs a "
                f"{dv:.0f} m/s budget.\nGive the propellant mass (kg)."),
        answer=m0 * (1 - np.exp(-dv / (isp * G0))), unit="kg",
        why=("Invert the ideal rocket equation (Vallado §6.7.1): m_p = m0 (1 - exp(-dv / (Isp g0))). "
             "For small dv: m_p ≈ m0 dv / (Isp g0)."),
    )


# ---- L1: Hohmann ----

def g_hohmann_total(rng) -> Problem:
    h1 = float(rng.integers(200, 800))
    h2 = float(rng.choice([1000, 2000, 5000, 10000, 20200, 35786]))
    r1, r2 = (R_E + h1 * 1e3), (R_E + h2 * 1e3)
    at = (r1 + r2) / 2
    dv = (np.sqrt(MU * (2 / r1 - 1 / at)) - np.sqrt(MU / r1)
          + np.sqrt(MU / r2) - np.sqrt(MU * (2 / r2 - 1 / at)))
    return Problem(
        prompt=(f"Hohmann transfer between circular coplanar orbits at {h1:.0f} km and "
                f"{h2:.0f} km altitude\n(R_E = 6378.137 km). Give the total delta-v (m/s)."),
        answer=dv, unit="m/s",
        why=("Vis-viva (your m03.D1 result) with a_t = (r1 + r2)/2. "
             "dv1 = v_p - v_c1, dv2 = v_c2 - v_a (Vallado §6.3.1)."),
    )


def g_hohmann_tof(rng) -> Problem:
    h1 = float(rng.integers(200, 800))
    h2 = float(rng.integers(1000, 40000))
    at = R_E + (h1 + h2) * 1e3 / 2
    return Problem(
        prompt=(f"Hohmann transfer from {h1:.0f} km to {h2:.0f} km altitude "
                "(R_E = 6378.137 km).\nGive the transfer time (minutes)."),
        answer=np.pi * np.sqrt(at ** 3 / MU) / 60, unit="min",
        why="Half the period of the transfer ellipse: tof = pi sqrt(a_t^3 / mu) (Vallado §6.3.1).",
    )


# ---- L1: plane change ----

def g_pure_plane_change(rng) -> Problem:
    h = float(rng.integers(300, 1500))
    di = float(rng.integers(1, 30))
    v = np.sqrt(MU / (R_E + h * 1e3))
    return Problem(
        prompt=(f"Circular orbit at {h:.0f} km altitude. Give the delta-v (m/s) of a pure "
                f"inclination change of {di:.0f} deg."),
        answer=2 * v * np.sin(di * D2R / 2), unit="m/s",
        why=("Same speed before and after: dv = 2 v sin(di / 2) for a circular orbit "
             "(Vallado §6.4.2). Expensive at high speed."),
    )


def g_combined_burn(rng) -> Problem:
    v1 = _r(rng.uniform(1.5, 1.7), 3)
    v2 = _r(rng.uniform(3.0, 3.1), 3)
    di = float(rng.choice([7, 10, 18, 28.5, 51.6]))
    return Problem(
        prompt=(f"GTO apogee speed {v1:.3f} km/s, GEO speed {v2:.3f} km/s, inclination to "
                f"remove {di} deg.\nOne combined burn at apogee. Give |dv| (km/s)."),
        answer=np.sqrt(v1 ** 2 + v2 ** 2 - 2 * v1 * v2 * np.cos(di * D2R)), unit="km/s",
        why=("Law of cosines on the velocity triangle: dv^2 = v1^2 + v2^2 - 2 v1 v2 cos(di). "
             "Combining is cheaper than circularising and then turning the plane (Vallado §6.5)."),
    )


# ---- L2: Lambert geometry ----

def g_transfer_angle(rng) -> Problem:
    a1, a2 = rng.uniform(0, 360, 2)
    r1 = _r(rng.uniform(7, 9), 2) * np.array([np.cos(a1 * D2R), np.sin(a1 * D2R), 0])
    r2 = _r(rng.uniform(7, 12), 2) * np.array([np.cos(a2 * D2R), np.sin(a2 * D2R), 0])
    r1, r2 = np.round(r1, 3), np.round(r2, 3)
    prograde = bool(rng.integers(0, 2))
    th = np.arccos(np.clip(r1 @ r2 / np.linalg.norm(r1) / np.linalg.norm(r2), -1, 1))
    cz = np.cross(r1, r2)[2]
    if (prograde and cz < 0) or (not prograde and cz >= 0):
        th = 2 * np.pi - th
    return Problem(
        prompt=(f"r1 = {_vec(r1)} (1000 km), r2 = {_vec(r2)} (1000 km), both in the "
                f"equatorial plane.\nTransfer is {'PROGRADE' if prograde else 'RETROGRADE'}. "
                "Give the transfer angle (deg, 0..360)."),
        answer=th / D2R, atol=0.05, unit="deg", period=360,
        why=("cos(dth) = r1.r2 / (|r1||r2|) gives dth in [0, 180]. If the sign of (r1 x r2)_z "
             "disagrees with the direction of motion, use 360 deg - dth (short/long way, Vallado §7.6)."),
    )


def g_amin(rng) -> Problem:
    r1 = _r(rng.uniform(6.8, 10), 3)
    r2 = _r(rng.uniform(10, 45), 3)
    dth = float(rng.integers(30, 330))
    c = np.sqrt(r1 ** 2 + r2 ** 2 - 2 * r1 * r2 * np.cos(dth * D2R))
    return Problem(
        prompt=(f"|r1| = {r1:.3f}, |r2| = {r2:.3f} (1000 km), transfer angle {dth:.0f} deg.\n"
                "Give the semi-major axis of the minimum-energy transfer (1000 km)."),
        answer=(r1 + r2 + c) / 4, unit="1000 km",
        why="Chord c from the law of cosines, semi-perimeter s = (r1 + r2 + c)/2, a_min = s/2 (Vallado §7.6).",
    )


def g_c3(rng) -> Problem:
    h = float(rng.integers(185, 600))
    c3 = _r(rng.uniform(5, 40), 1)
    r = (R_E / 1e3 + h)
    return Problem(
        prompt=(f"Departure from a circular parking orbit at {h:.0f} km altitude "
                f"(R_E = 6378.137 km, mu = 398600.4418 km^3/s^2).\nRequired C3 = {c3} km^2/s^2. "
                "Give the injection delta-v (km/s), tangential burn."),
        answer=np.sqrt(c3 + 2 * MU_KM / r) - np.sqrt(MU_KM / r), unit="km/s",
        why=("C3 = v_inf^2 = 2 x specific energy. At periapsis v_p^2 = C3 + 2 mu / r "
             "(vis-viva). dv = v_p - v_circ (Vallado §12.2, Algorithm 77). The v_inf comes "
             "from the Lambert solution."),
    )


# ---- L3: IOD ----

def g_radec(rng) -> Problem:
    ra = float(rng.integers(0, 360))
    dec = float(rng.integers(-80, 80))
    u = np.array([np.cos(dec * D2R) * np.cos(ra * D2R), np.cos(dec * D2R) * np.sin(ra * D2R),
                  np.sin(dec * D2R)])
    return Problem(
        prompt=(f"Topocentric right ascension {ra:.0f} deg, declination {dec:.0f} deg.\n"
                "Give the unit line-of-sight vector (3 numbers, inertial axes)."),
        atol=1e-3,
        answer=u,
        why="L = [cos(dec) cos(ra), cos(dec) sin(ra), sin(dec)] (Vallado §7.3, Eq. 7-4).",
    )


def g_lagrange_g(rng) -> Problem:
    r = _r(rng.uniform(6.8, 12), 3) * 1e3            # km
    tau = float(rng.integers(300, 1200))
    return Problem(
        prompt=(f"|r2| = {r:.0f} km, tau = {tau:.0f} s, mu = 398600.4418 km^3/s^2.\n"
                "Give the Lagrange coefficient g to third order in tau (s)."),
        answer=tau - MU_KM * tau ** 3 / (6 * r ** 3), unit="s", rtol=2e-5, atol=0.01,
        why=("From the Taylor series of r(tau) with r'' = -mu r / r^3: g ≈ tau - mu tau^3 / (6 r^3) "
             "(Vallado §2.3.1). Gauss uses this series for its first estimate (Vallado §7.3.2)."),
    )


def g_coplanar(rng) -> Problem:
    vs = np.round(rng.normal(size=(3, 3)), 2)
    u = vs / np.linalg.norm(vs, axis=1, keepdims=True)
    c = np.cross(u[1], u[2])
    val = u[0] @ c / np.linalg.norm(c)
    return Problem(
        prompt=(f"r1 = {_vec(vs[0], 2)}, r2 = {_vec(vs[1], 2)}, r3 = {_vec(vs[2], 2)}.\n"
                "Give the angle (deg) between r1 and the plane of r2 and r3 (signed, + on the "
                "side of r2 x r3)."),
        answer=np.arcsin(val) / D2R, atol=0.05, unit="deg",
        why=("sin(angle) = u1 . (r2 x r3) / |r2 x r3| with u1 = r1/|r1| (Vallado §7.5.1). Gibbs "
             "needs this near 0; measurement noise makes it non-zero."),
    )


# ---- L4: batch least squares ----

def g_weighted_mean(rng) -> Problem:
    s1 = float(rng.integers(2, 20))
    s2 = float(rng.integers(2, 20))
    n = int(rng.integers(4, 50))
    return Problem(
        prompt=(f"Sensor A gives {n} independent range measurements of a constant, sigma = "
                f"{s1:.0f} m each.\nSensor B gives one measurement, sigma = {s2:.0f} m. Give the "
                "1-sigma (m) of the weighted least-squares estimate."),
        answer=1 / np.sqrt(n / s1 ** 2 + 1 / s2 ** 2), unit="m",
        why=("Information adds: P^-1 = sum H^T R^-1 H = n/s1^2 + 1/s2^2. sigma = sqrt(P) "
             "(P = (A^T W A)^-1, Vallado §10.2–10.3)."),
    )


def g_range_rate(rng) -> Problem:
    d = np.round(rng.uniform(-2000, 2000, 3), 0)
    dv = np.round(rng.uniform(-7, 7, 3), 2)
    return Problem(
        prompt=(f"Satellite minus station: position {_vec(d, 0)} km, velocity {_vec(dv, 2)} km/s "
                "(inertial).\nGive the range rate (km/s)."),
        answer=d @ dv / np.linalg.norm(d), unit="km/s",
        why=("rho_dot = (rho_vec . rho_vec_dot) / rho: the projection of the relative velocity on "
             "the line of sight (Vallado §4.4, Algorithm 26)."),
    )


def g_stm_compose(rng) -> Problem:
    A = np.round(rng.uniform(-2, 2, (2, 2)), 1)
    B = np.round(rng.uniform(-2, 2, (2, 2)), 1)
    i, j = int(rng.integers(0, 2)), int(rng.integers(0, 2))
    return Problem(
        prompt=(f"Phi(t1, t0) = {A.tolist()}, Phi(t2, t1) = {B.tolist()}.\n"
                f"Give the element in row {i + 1}, column {j + 1} (counting from one) of Phi(t2, t0)."),
        atol=1e-3,
        answer=(B @ A)[i, j],
        why="Phi(t2, t0) = Phi(t2, t1) Phi(t1, t0): the later interval stands on the left (Vallado §10.6).",
    )


# ---- L5: relative motion ----

def g_phasing_drift(rng) -> Problem:
    dh = float(rng.integers(1, 30))
    below = bool(rng.integers(0, 2))
    x0 = -dh if below else dh
    return Problem(
        prompt=(f"Chaser on a circular orbit {dh:.0f} km {'BELOW' if below else 'ABOVE'} the "
                "circular target orbit.\nGive the in-track drift per target orbit (km, + ahead "
                "of the target, CW model)."),
        answer=-3 * np.pi * x0, unit="km",
        why=("Circular relative orbit: ydot = -3/2 n x. Over one period 2 pi / n the in-track "
             "drift is -3 pi x. Lower orbits are faster and move ahead (Vallado §6.8.2)."),
    )


def g_cross_track(rng) -> Problem:
    z0 = float(rng.integers(-500, 500))
    zd = _r(rng.uniform(-0.5, 0.5), 2)
    frac = float(rng.choice([0.125, 0.25, 0.5, 0.75]))
    n = 0.0011
    t = frac * 2 * np.pi / n
    return Problem(
        prompt=(f"n = 0.0011 rad/s. Cross-track z0 = {z0:.0f} m, zdot0 = {zd} m/s.\n"
                f"Give z (m) after {frac} of an orbit."),
        atol=0.01,
        answer=z0 * np.cos(n * t) + zd / n * np.sin(n * t), unit="m",
        why="Cross-track is a harmonic oscillator: z = z0 cos(nt) + (zdot0 / n) sin(nt) (Vallado §6.8.1).",
    )


# ---- L5: Monte Carlo ----

def g_zero_fail(rng) -> Problem:
    p = float(rng.choice([0.1, 0.05, 0.01, 0.005, 0.001, 0.0027]))
    c = float(rng.choice([0.9, 0.95, 0.99]))
    return Problem(
        prompt=(f"You want to claim P(failure) < {p} with {c * 100:.0f} % confidence.\n"
                "All runs succeed. Give the smallest number of Monte Carlo runs."),
        answer=float(np.ceil(np.log(1 - c) / np.log(1 - p))), atol=0.5,
        why=("(1 - p)^N <= 1 - confidence, so N = ceil(ln(1 - c) / ln(1 - p)) (Hanson & Beard, "
             "NASA/TP-2010-216447, App. A.4.1). For 95 %: N ≈ 3 / p (rule of three, ln 20 ≈ 3)."),
    )


def g_mc_std_err(rng) -> Problem:
    N = int(rng.choice([200, 500, 1000, 2000, 5000]))
    k = int(rng.integers(1, 40))
    p = k / N
    return Problem(
        prompt=(f"{k} of {N} Monte Carlo runs fail. Give the standard error of the estimated "
                "failure probability (normal approximation)."),
        answer=np.sqrt(p * (1 - p) / N), rtol=5e-3,
        why=("Binomial: p_hat = k/N, standard error sqrt(p_hat (1 - p_hat) / N) (binomial variance "
             "N p (1 - p); Hanson & Beard, NASA/TP-2010-216447, App. A.4.1)."),
    )


def g_exec_sigma(rng) -> Problem:
    dv = _r(rng.uniform(0.1, 5), 2)
    sm = float(rng.choice([0.5, 1, 2, 3, 5]))
    sa = float(rng.choice([0.5, 1, 2, 3]))
    return Problem(
        prompt=(f"Burn |dv| = {dv} m/s. Magnitude error 1-sigma {sm} %, pointing error 1-sigma "
                f"{sa} deg per axis\n(two perpendicular axes). Give the RMS size of the delta-v "
                "error vector (m/s), first order."),
        answer=dv * np.sqrt((sm / 100) ** 2 + 2 * (sa * D2R) ** 2), unit="m/s",
        why=("Course error model (Lesson 5), first order: covariance "
             "|dv|^2 (s_mag^2 d d^T + s_ang^2 (I - d d^T)); "
             "RMS = sqrt(trace) = |dv| sqrt(s_mag^2 + 2 s_ang^2)."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m08.rocket", "Rocket equation and propellant mass", [g_rocket_dv, g_prop_mass]),
    Concept("m08.hohmann", "Hohmann transfer delta-v and time", [g_hohmann_total, g_hohmann_tof]),
    Concept("m08.plane-change", "Plane changes and combined burns",
            [g_pure_plane_change, g_combined_burn]),
    Concept("m08.lambert-geometry", "Lambert geometry: transfer angle and minimum energy",
            [g_transfer_angle, g_amin]),
    Concept("m08.departure", "Departure delta-v from C3", [g_c3]),
    Concept("m08.iod-angles", "Angles-only measurements and Lagrange coefficients",
            [g_radec, g_lagrange_g]),
    Concept("m08.gibbs", "Gibbs coplanarity", [g_coplanar]),
    Concept("m08.lsq", "Weighted least squares and information", [g_weighted_mean]),
    Concept("m08.od-models", "Measurement models and the STM", [g_range_rate, g_stm_compose]),
    Concept("m08.cw", "Clohessy-Wiltshire relative motion", [g_phasing_drift, g_cross_track]),
    Concept("m08.monte-carlo", "Monte Carlo statistics and execution errors",
            [g_zero_fail, g_mc_std_err, g_exec_sigma]),
]}


# --------------------------------------------------------------------------
# Derivations (checked with sympy, see gnclab.derive)
# --------------------------------------------------------------------------

def _s_hohmann(rng):
    r1 = rng.uniform(6.6e6, 2e7)
    return {"mu": MU, "r1": r1, "r2": r1 * rng.uniform(1.05, 8)}


def _s_amin(rng):
    return {"r1": rng.uniform(1, 3), "r2": rng.uniform(1, 5), "dth": rng.uniform(0.1, 6.2)}


def _s_z(rng):
    return {"z": rng.uniform(-2, 2)}


def _s_f(rng):
    return {"mu": rng.uniform(0.5, 2), "r": rng.uniform(0.8, 3), "tau": rng.uniform(-1, 1)}


def _s_grad(rng):
    return {"mu": rng.uniform(0.5, 2), "x": rng.uniform(-2, 2), "y": rng.uniform(-2, 2),
            "z": rng.uniform(0.3, 2)}


def _s_rr(rng):
    d = {k: rng.uniform(-2, 2) for k in ("dx", "dy", "dvx", "dvy", "dvz")}
    d["dz"] = rng.uniform(0.3, 2)
    return d


def _s_cw(rng):
    return {"n": rng.uniform(0.5, 2), "t": rng.uniform(0, 7), "x0": rng.uniform(-1, 1),
            "vx0": rng.uniform(-1, 1), "vy0": rng.uniform(-1, 1)}


def _s_nx(rng):
    return {"n": rng.uniform(1e-4, 2e-3), "x0": rng.uniform(-1000, 1000)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m08.D1", "m08.L1",
        "Hohmann transfer from circular radius r1 to r2 > r1. Give the first burn dv1 in "
        "terms of mu, r1, r2.",
        ["mu", "r1", "r2"], "sqrt(mu/r1)*(sqrt(2*r2/(r1 + r2)) - 1)", _s_hohmann),
    Derivation(
        "m08.D2", "m08.L2",
        "Lambert geometry: give the semi-major axis of the minimum-energy transfer in terms "
        "of |r1| = r1, |r2| = r2 and the transfer angle dth.",
        ["r1", "r2", "dth"], "(r1 + r2 + sqrt(r1**2 + r2**2 - 2*r1*r2*cos(dth)))/4", _s_amin),
    Derivation(
        "m08.D3", "m08.L2",
        "Give the Taylor polynomial of the Stumpff function C(z) about z = 0, up to and "
        "including the z^2 term.",
        ["z"], "1/2 - z/24 + z**2/720", _s_z, mode="exact"),
    Derivation(
        "m08.D4", "m08.L3",
        "Expand r(t2 + tau) in a Taylor series about t2 with r'' = -mu r / r^3. Give the "
        "Lagrange coefficient f up to and including the tau^2 term (r = |r2|).",
        ["mu", "r", "tau"], "1 - mu*tau**2/(2*r**3)", _s_f, mode="exact"),
    Derivation(
        "m08.D5", "m08.L4",
        "For a = -mu r / |r|^3 with r = [x, y, z], give the gravity-gradient element "
        "d(a_x)/d(x).",
        ["mu", "x", "y", "z"], "mu*(2*x**2 - y**2 - z**2)/(x**2 + y**2 + z**2)**(5/2)", _s_grad),
    Derivation(
        "m08.D6", "m08.L4",
        "Relative position rho_vec = [dx, dy, dz] and velocity [dvx, dvy, dvz] (satellite "
        "minus station, station fixed). Give d(rho_dot)/d(dx).",
        ["dx", "dy", "dz", "dvx", "dvy", "dvz"],
        "dvx/sqrt(dx**2 + dy**2 + dz**2) - (dx*dvx + dy*dvy + dz*dvz)*dx/(dx**2 + dy**2 + dz**2)**(3/2)",
        _s_rr),
    Derivation(
        "m08.D7", "m08.L5",
        "Solve the CW equations. Give the radial position x(t) in terms of n, t and the "
        "initial values x0, vx0 (= xdot0), vy0 (= ydot0).",
        ["n", "t", "x0", "vx0", "vy0"],
        "(4 - 3*cos(n*t))*x0 + sin(n*t)/n*vx0 + 2*(1 - cos(n*t))/n*vy0", _s_cw),
    Derivation(
        "m08.D8", "m08.L5",
        "In the CW solution, give the initial in-track rate ydot0 (in terms of n and x0) "
        "that removes the secular in-track drift (bounded relative motion).",
        ["n", "x0"], "-2*n*x0", _s_nx),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m08.L1", "Impulsive manoeuvres and delta-v budgets",
        "notebooks/m08/L1_impulsive_manoeuvres.ipynb", "graders/m08/test_l1_manoeuvres.py",
        ["m08.rocket", "m08.hohmann", "m08.plane-change"],
        # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
        ["Convert between delta-v and propellant mass with the rocket equation.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Compute Hohmann and bi-elliptic transfers and decide when each needs less delta-v.",
         "Combine a plane change with a speed change and apply burns as vectors."]),
    Lesson(
        "m08.L2", "Universal variables and Lambert's problem",
        "notebooks/m08/L2_lambert.ipynb", "graders/m08/test_l2_lambert.py",
        ["m08.lambert-geometry", "m08.departure"],
        ["Propagate any conic with the universal variable and Stumpff functions.",
         "Solve Lambert's problem for the short and long way, prograde and retrograde.",
         "Build a porkchop-style delta-v grid and read it."]),
    Lesson(
        "m08.L3", "Initial orbit determination",
        "notebooks/m08/L3_initial_od.ipynb", "graders/m08/test_l3_iod.py",
        ["m08.iod-angles", "m08.gibbs"],
        # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
        ["Compute a velocity from three positions with Gibbs and with Herrick-Gibbs.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Explain when each method is accurate.",
         "Determine an orbit from three angle observations with Gauss's method."]),
    Lesson(
        "m08.L4", "Batch least-squares orbit determination",
        "notebooks/m08/L4_batch_od.ipynb", "graders/m08/test_l4_batch_od.py",
        ["m08.lsq", "m08.od-models"],
        ["Integrate the state transition matrix with the variational equations.",
         "Linearise range and range-rate measurements.",
         "Run differential correction and interpret the covariance."]),
    Lesson(
        "m08.L5", "Relative motion and Monte Carlo",
        "notebooks/m08/L5_relative_motion_mc.ipynb", "graders/m08/test_l5_relative_mc.py",
        ["m08.cw", "m08.monte-carlo"],
        # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
        ["Propagate relative motion with the CW equations in the RIC frame and convert ECI states to RIC.",
         "Target a two-impulse rendezvous.",
         "Run a Monte Carlo of execution errors and size it with statistics."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m08.i01", "Hohmann or bi-elliptic: when is each one better?", [
        "Hohmann is the minimum-dv two-impulse transfer between coplanar circular orbits (Vallado §6.3).",
        "Bi-elliptic needs three burns. Hohmann is better for r2/r1 < 11.94; between 11.94 and 15.58 a "
        "further test decides; above 15.58 bi-elliptic can be better, possibly with a very large rb "
        "(Vallado §6.3.2).",
        "The price is a much longer transfer time: from 1.03 to 60 Earth radii, Hohmann takes "
        "about 119 h (Vallado Eq. 6-3), the bi-elliptic transfer of Vallado Example 6-2 "
        "(rb = 80 Earth radii) about 594 h.",
        "Practical: the gain can be small (about 3.97 against 3.90 km/s for that case; Hohmann "
        "value computed with Vallado Eq. 6-5), so transfer time and mission constraints usually decide.",
    ]),
    InterviewQuestion("m08.i02", "Why do you do the GTO-to-GEO plane change at apogee?", [
        "The plane-change cost scales with speed: 2 v sin(di/2) for a pure turn (Vallado §6.4.2).",
        "Apogee is the slowest point of the orbit.",
        "Combine it with the circularisation: one burn, law of cosines, cheaper than separate burns "
        "(Vallado §6.5); the optimum puts only a few percent of di into the first burn (Table 6-3).",
        "Launch sites near the equator need less plane change (e.g. Kourou 5.2 deg vs Cape Canaveral "
        "28.5 deg minimum inclination, Vallado Table 6-2).",
    ]),
    InterviewQuestion("m08.i03", "What is Lambert's problem and how do you solve it?", [
        "Given r1, r2 and time of flight, find the conic (v1, v2) that connects them (Vallado §7.6).",
        "Short way and long way (t_m = +/-1, direction of motion); more solutions with multiple "
        "revolutions (Vallado Figs. 7-8, 7-9).",
        "Universal variable: iterate on z until the time-of-flight equation matches (Vallado uses "
        "bisection; Newton can fail on hyperbolic cases). Gooding's and Izzo's methods also handle "
        "multiple revolutions (Izzo 2015, arXiv:1403.2705).",
        "Singular at a transfer angle of 180 deg: the plane is undefined (Vallado p. 468).",
    ]),
    InterviewQuestion("m08.i04", "What is a porkchop plot and how do you read it?", [
        "Grid of departure date x arrival date (or tof); each cell is one Lambert solution (Vallado §12.3).",
        "Contours of departure C3 and arrival v_inf; other quantities can be added.",
        "It shows the favourable transfers quickly; the two families of minima are type I (short "
        "way) and type II (long way) transfers.",
        "The minimum-C3 and minimum-v_inf points need not coincide, which complicates planning "
        "(Vallado p. 956).",
    ]),
    InterviewQuestion("m08.i05", "Gibbs versus Herrick-Gibbs: when do you use which?", [
        "Both give v2 from three positions on one orbit (Vallado §7.5).",
        "Gibbs is geometric; it works tolerably down to about 1 deg and degrades quickly below.",
        "Herrick-Gibbs is a Taylor-series method: good for close spacing (3 deg acceptable), "
        "wrong for wide spacing (70 deg).",
        "Vallado puts the crossover between 1 and 5 deg; check coplanarity first (Vallado pp. 459-467).",
    ]),
    InterviewQuestion("m08.i06", "Walk me through Gauss's angles-only method.", [
        "Three lines of sight plus the observer positions; unknown slant ranges (Vallado §7.3.2).",
        "Series f and g give a first estimate; an eighth-degree polynomial in r2.",
        "Pick the physical root; compute slant ranges, r1, r2, r3, then v2.",
        "Refine with exact f and g until the ranges converge; wide spacing (above about 60 deg) "
        "and multiple positive roots are the weak points.",
    ]),
    InterviewQuestion("m08.i07", "How does batch least-squares orbit determination work?", [
        "Linearise about a reference trajectory: residual = H dx0 + noise, H = H_tilde Phi(t, t0) "
        "(Vallado §10.4).",
        "Normal equations: (sum H^T W H) dx0 = sum H^T W residual; W = R^-1.",
        "Iterate (differential correction) because the problem is nonlinear; stop when the weighted "
        "rms stops changing (Vallado §10.3).",
        "Covariance P0 = (H^T W H)^-1; it is only realistic if the noise model and the dynamics are "
        "right (Vallado p. 757).",
    ]),
    InterviewQuestion("m08.i08", "How do you get the state transition matrix, and how do you test it?", [
        "Integrate Phi_dot = A(t) Phi with Phi(t0) = I, A = df/dx along the trajectory (Vallado §10.6).",
        "For two-body, A = [[0, I], [G, 0]] with the gravity gradient G = mu/r^5 (3 r r^T - r^2 I) "
        "(Vallado §10.7).",
        "Test against finite differences of the nonlinear propagation (choose the step size with care).",
        "Properties: Phi(t2,t0) = Phi(t2,t1) Phi(t1,t0); symplectic for Hamiltonian dynamics, so "
        "det Phi = 1 (NTRS 20260005716, Eqs. 9-11).",
    ], level="deep"),
    InterviewQuestion("m08.i09", "Your OD covariance says 5 m but the next pass is off by 500 m. Why?", [
        "Covariance realism: P is only right if the models match reality (Vallado p. 757).",
        "Force-model errors (drag, SRP, gravity; Vallado §10.8.4, p. 825), station position errors "
        "and unmodelled sensor biases (Vallado pp. 827-828, §10.8.5 'Sensor Modeling', §10.8.6).",
        "Check normalised residuals (rms near 1?), and consistency tests (NEES) in simulation "
        "(arXiv:1807.08855).",
        "Fixes: consider parameters, process noise, sensor calibration / bias estimation "
        "(Vallado §10.6, §10.8.1, §10.8.6).",
    ], level="deep"),
    InterviewQuestion("m08.i10", "Explain the Clohessy-Wiltshire equations and their limits.", [
        "Linearised relative motion about a circular chief orbit, in the rotating RIC (RSW) frame "
        "(Vallado §6.8).",
        "In-plane x-y coupled (Coriolis terms), cross-track z is a harmonic oscillator at n.",
        "Secular drift unless ydot0 = -2 n x0; a radial offset on a circular orbit drifts -3 pi x per orbit.",
        "Limits: separation of a few km, circular chief, no forces (Vallado p. 411); Tschauner-Hempel / "
        "Yamanaka-Ankersen for eccentric chiefs (arXiv:1511.00869), nonlinear propagation otherwise.",
    ]),
    InterviewQuestion("m08.i11", "How do you size a Monte Carlo campaign for a rendezvous delta-v budget?", [
        "Define the statistic: e.g. 99th percentile of total delta-v, or probability of a requirement failure.",
        "Zero failures in N runs supports p < -ln(1 - c)/N: about 3/N at 95 % confidence "
        "(Hanson & Beard, NASA/TP-2010-216447, App. A.4.1).",
        "Percentiles from samples have their own uncertainty: order statistics give N for a stated "
        "confidence (Hanson & Beard, §1.3).",
        "Include every effect important to the outcome (Hanson & Beard, §2, p. 9): execution errors "
        "(magnitude, pointing) and navigation errors, because burns are computed from the navigated "
        "state (NASA TM-78668, p. 9). Fix the seed for reproducibility (Hanson & Beard, p. 29).",
    ]),
    InterviewQuestion("m08.i12", "Why do rendezvous approaches often use a V-bar or R-bar approach?", [
        "V-bar: approach along the in-track axis; a point on V-bar at rest is an equilibrium of the CW "
        "equations, and moving along V-bar is cheap (NASA TM-78668, p. 39).",
        "R-bar: approach along the radial axis; orbital mechanics brakes the closing velocity, so "
        "braking plume impingement on the target can be avoided (NASA TM-78668, p. 4); station "
        "keeping on R-bar is not natural and needs thrust (p. 41).",
        "Lighting (sunrise timing) also constrains the final approach (NASA TM-78668, p. 9).",
    ], level="deep"),
]


MODULE = Module(
    id="m08",
    title="Flight dynamics: manoeuvres, Lambert, orbit determination",
    summary=("Impulsive manoeuvres and delta-v budgets, Lambert targeting, initial and batch "
             "orbit determination, relative motion and Monte Carlo analysis."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m08_rendezvous_and_od.md",
    weeks=4,
    extra={"workspace": "workspace/m08_flightdyn.py"},
)
