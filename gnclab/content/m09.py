"""Module 9 - Guidance: ascent and powered descent.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 9.

Conventions:
* SI units. g0 = 9.80665 m/s^2 (only in Isp conversions).
* Lesson 1 (ascent): flat planet, uniform gravity g > 0, point mass, no drag.
  Pitch theta and flight-path angle gamma are measured from the horizontal.
* Lessons 2-3 (descent): landing-site frame, axis 3 up, gravity vector g
  (e.g. [0, 0, -1.62]). Commands are thrust accelerations: r_ddot = a + g.
* ZEM = r_f - (r + v t_go + g t_go^2 / 2), ZEV = v_f - (v + g t_go).
"""

from __future__ import annotations

import numpy as np

from gnclab.constants import G0
from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0


def _r(x, n=2):
    return float(np.round(float(x), n))


# --------------------------------------------------------------------------
# Lesson 1 - ascent
# --------------------------------------------------------------------------

def g_gt_rates(rng) -> Problem:
    V, gam = _r(rng.uniform(100, 1500), 0), _r(rng.uniform(5, 85), 0)
    a, g = _r(rng.uniform(2, 20), 2), float(rng.choice([1.62, 3.71, 9.81]))
    Vdot = a - g * np.sin(gam * D2R)
    gdot = -g * np.cos(gam * D2R) / V / D2R
    return Problem(
        prompt=(f"Gravity turn, flat planet, no drag. V = {V:.0f} m/s, gamma = {gam:.0f} deg, "
                f"thrust acceleration {a:.2f} m/s^2, g = {g:.2f} m/s^2.\n"
                "Give [dV/dt (m/s^2), d(gamma)/dt (deg/s)]."),
        answer=np.array([Vdot, gdot]), atol=1e-4, rtol=2e-3,
        why=("Thrust along the velocity: dV/dt = a - g sin(gamma), "
             "d(gamma)/dt = -g cos(gamma) / V. Gravity turns the velocity down "
             "(Han et al. 2024, arXiv:2409.01465, Eqs. 1a-1b, with +a for ascent)."),
    )


def g_gt_round(rng) -> Problem:
    body = rng.choice(["Earth", "Moon"])
    R, g = (6378137.0, 9.81) if body == "Earth" else (1738000.0, 1.62)
    V = _r(rng.uniform(0.3, 0.95) * np.sqrt(g * R), -1)
    h = _r(rng.uniform(20, 150), 0)
    gam = _r(rng.uniform(0, 30), 0)
    gdot = -(g / V - V / (R + h * 1e3)) * np.cos(gam * D2R) / D2R
    return Problem(
        prompt=(f"Gravity turn over a ROUND {body} (R = {R:.0f} m, g = {g} m/s^2 at that "
                f"altitude). V = {V:.0f} m/s, h = {h:.0f} km, gamma = {gam:.0f} deg.\n"
                "Use your result of m09.D1. Give d(gamma)/dt in deg/s."),
        answer=gdot, atol=1e-5, rtol=2e-3, unit="deg/s",
        why=("Your D1 result adds to the flat-planet turn rate a term for the turn of the "
             "local horizontal (Ridderhof et al., arXiv:2103.05168, §II, with no lift and no "
             "rotation). Check: at circular speed V^2 = g (R + h) and gamma = 0 the rate is "
             "zero. R: Vallado, inside back cover (Earth) and Table D-3, p. 1041 (Moon)."),
    )


def g_lts_angle(rng) -> Problem:
    th0 = _r(rng.uniform(30, 75), 0)
    c = _r(rng.uniform(0.001, 0.006), 4)
    t = _r(rng.uniform(50, 400), 0)
    ans = np.degrees(np.arctan(np.tan(th0 * D2R) - c * t))
    return Problem(
        prompt=(f"Linear tangent steering: tan(theta) = tan(theta0) - c t, theta0 = {th0:.0f} deg, "
                f"c = {c:.4f} 1/s.\nGive theta (deg) at t = {t:.0f} s."),
        answer=ans, atol=0.02, unit="deg",
        why=("tan(theta) is linear in time (Mahajan & Condon, AAS 25-844, PEG derivation section); "
             "theta = atan(tan(theta0) - c t), in (-90, 90) deg."),
    )


def g_lts_linear(rng) -> Problem:
    t1, t2 = 0.0, _r(rng.uniform(100, 200), 0)
    t3 = _r(t2 + rng.uniform(50, 250), 0)
    th1, th2 = _r(rng.uniform(45, 70), 1), _r(rng.uniform(15, 40), 1)
    k1, k2 = np.tan(th1 * D2R), np.tan(th2 * D2R)
    k3 = k1 + (k2 - k1) * (t3 - t1) / (t2 - t1)
    return Problem(
        prompt=(f"An optimal flat-planet ascent with free downrange has pitch {th1:.1f} deg "
                f"at t = 0 s and {th2:.1f} deg at t = {t2:.0f} s.\n"
                f"Give the pitch (deg) at t = {t3:.0f} s."),
        answer=np.degrees(np.arctan(k3)), atol=0.02, unit="deg",
        why="Linear tangent law: tan(theta), not theta, is linear in time. Extrapolate tan.",
    )


def g_rocket_eq(rng) -> Problem:
    isp = _r(rng.uniform(280, 460), 0)
    m0 = _r(rng.uniform(2000, 20000), -1)
    mf = _r(m0 * rng.uniform(0.3, 0.8), -1)
    return Problem(
        prompt=(f"Isp = {isp:.0f} s, initial mass {m0:.0f} kg, final mass {mf:.0f} kg.\n"
                "Give the ideal delta-v (m/s). g0 = 9.80665 m/s^2."),
        answer=isp * G0 * np.log(m0 / mf), atol=1.0, rtol=1e-3, unit="m/s",
        why="Ideal rocket equation: dv = Isp g0 ln(m0 / mf) (Vallado §6.7, p. 373).",
    )


def g_gravity_loss(rng) -> Problem:
    # SRC-M09-01: with vh = 0 at start and end, the thrust must give vx and also
    # cancel g t_f, so dv_ideal >= sqrt(vx^2 + (g t_f)^2). Draw the final speed and an
    # excess over this bound, then find the burn time that gives it (dv_ideal grows
    # faster in t_f than the bound, because F/m > g).
    g = 1.62
    isp = _r(rng.uniform(300, 320), 0)
    F = _r(rng.uniform(14, 18), 1) * 1e3
    m0 = _r(rng.uniform(4500, 5200), -1)
    vx = _r(rng.uniform(1600, 1750), 0)
    excess = rng.uniform(30, 120)
    mdot = F / (isp * G0)

    def dv_ideal(t):
        return isp * G0 * np.log(m0 / (m0 - mdot * t))

    lo, hi = 0.0, 0.75 * m0 / mdot
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if dv_ideal(mid) - np.hypot(vx, g * mid) > excess:
            hi = mid
        else:
            lo = mid
    tf = float(np.ceil(hi))
    dv = dv_ideal(tf)
    return Problem(
        prompt=(f"Flat-Moon ascent, g = {g} m/s^2: thrust {F:.0f} N, Isp = {isp:.0f} s, "
                f"m0 = {m0:.0f} kg, burn {tf:.0f} s. The vertical speed is 0 at the start and "
                f"at the end; the final horizontal speed is vx = {vx:.0f} m/s.\n"
                "Give the loss (m/s): ideal delta-v minus the final speed."),
        answer=dv - vx, atol=1.0, rtol=2e-3, unit="m/s",
        why=("mdot = F / (Isp g0); ideal dv = Isp g0 ln(m0 / (m0 - mdot t_f)) (Vallado §6.7, "
             "p. 373). The ideal dv is the velocity change with no gravity losses (LANDER "
             "manual, NASA-CR-172088); the difference to the final speed is the loss. It is "
             "positive: the thrust must also cancel the vertical speed g t_f that gravity adds."),
    )


# --------------------------------------------------------------------------
# Lesson 2 - polynomial descent (1-D vertical channel, axis up)
# --------------------------------------------------------------------------

def _vert_case(rng):
    h = _r(rng.uniform(200, 2500), 0)
    vh = _r(rng.uniform(-60, -5), 1)
    hf = _r(rng.uniform(0, 30), 0)
    vf = _r(rng.uniform(-2, 0), 1)
    g = -float(rng.choice([1.62, 3.71]))
    T = _r(rng.uniform(30, 90), 0)
    return h, vh, hf, vf, g, T


def _vert_text(h, vh, hf, vf, g, T):
    return (f"Vertical channel (axis up): h = {h:.0f} m, vh = {vh:.1f} m/s, target h_f = {hf:.0f} m, "
            f"vh_f = {vf:.1f} m/s, gravity acceleration {g:.2f} m/s^2, t_go = {T:.0f} s.")


def g_zem(rng) -> Problem:
    h, vh, hf, vf, g, T = _vert_case(rng)
    zem = hf - (h + vh * T + 0.5 * g * T ** 2)
    zev = vf - (vh + g * T)
    return Problem(
        prompt=_vert_text(h, vh, hf, vf, g, T) + "\nGive [ZEM (m), ZEV (m/s)].",
        answer=np.array([zem, zev]), atol=0.05, rtol=1e-4,
        why=("ZEM = r_f - (r + v t_go + g t_go^2/2), ZEV = v_f - (v + g t_go): errors with no "
             "thrust (Malyuta et al., arXiv:2108.02335, Eqs. 61a-61b)."),
    )


def g_eguid_cmd(rng) -> Problem:
    h, vh, hf, vf, g, T = _vert_case(rng)
    zem = hf - (h + vh * T + 0.5 * g * T ** 2)
    zev = vf - (vh + g * T)
    return Problem(
        prompt=(_vert_text(h, vh, hf, vf, g, T) +
                "\nGive the minimum-energy THRUST acceleration command now (m/s^2, up positive)."),
        answer=6 * zem / T ** 2 - 2 * zev / T, atol=2e-3, rtol=1e-3, unit="m/s^2",
        why=("a = 6 ZEM / t_go^2 - 2 ZEV / t_go (Malyuta et al., arXiv:2108.02335, §3.1; "
             "thrust only, gravity is inside ZEM and ZEV)."),
    )


def g_eguid_end(rng) -> Problem:
    zem, zev = _r(rng.uniform(1000, 4000), 0), _r(rng.uniform(40, 150), 0)
    T = _r(rng.uniform(40, 90), 0)
    return Problem(
        prompt=(f"Open-loop minimum-energy descent from now: ZEM = {zem:.0f} m, ZEV = {zev:.0f} m/s "
                f"(vertical), t_f = {T:.0f} s.\nGive the thrust acceleration at touchdown, t = t_f "
                "(m/s^2)."),
        answer=-6 * zem / T ** 2 + 4 * zev / T, atol=2e-3, rtol=1e-3, unit="m/s^2",
        why=("The optimal command is affine in time (Malyuta et al., arXiv:2108.02335, p. 32), "
             "a(t) = a0 + (a1 - a0) t / t_f with a0 = 6 ZEM/T^2 - 2 ZEV/T and "
             "a1 = -6 ZEM/T^2 + 4 ZEV/T (from the integrals of a(t) over [0, T])."),
    )


def g_dv_affine(rng) -> Problem:
    a0 = _r(rng.uniform(-2, 6), 2)
    a1 = _r(rng.uniform(-2, 6), 2)
    T = _r(rng.uniform(30, 90), 0)
    if a0 * a1 >= 0:
        dv = 0.5 * (abs(a0) + abs(a1)) * T
    else:
        dv = 0.5 * (a0 ** 2 + a1 ** 2) / abs(a1 - a0) * T
    return Problem(
        prompt=(f"1-D thrust acceleration changes linearly from {a0:.2f} m/s^2 at t = 0 to "
                f"{a1:.2f} m/s^2 at t = {T:.0f} s.\nGive the delta-v = integral of |a| dt (m/s)."),
        answer=dv, atol=0.02, rtol=1e-3, unit="m/s",
        why=("Integrate |a|, not a. If the sign changes, split at the zero crossing: two "
             "triangles with areas a0^2 T / (2|a1 - a0|) and a1^2 T / (2|a1 - a0|)."),
    )


def g_hover_dv(rng) -> Problem:
    g = float(rng.choice([1.62, 3.71, 9.81]))
    T = _r(rng.uniform(10, 120), 0)
    return Problem(
        prompt=(f"A lander hovers (no motion) for {T:.0f} s in gravity {g:.2f} m/s^2.\n"
                "Give the delta-v spent (m/s)."),
        answer=g * T, atol=0.05, rtol=1e-4, unit="m/s",
        why=("Hover needs thrust acceleration g; with dv = integral of the thrust acceleration "
             "(Vallado §6.7, Eq. 6-42) this gives dv = g t. Long flight times cost delta-v."),
    )


# --------------------------------------------------------------------------
# Lesson 3 - convex descent
# --------------------------------------------------------------------------

def g_sigma_bounds(rng) -> Problem:
    m = _r(rng.uniform(1500, 1900), 0)
    r1 = _r(rng.uniform(3000, 6000), -1)
    r2 = _r(r1 * rng.uniform(2, 3.5), -1)
    return Problem(
        prompt=(f"Thrust bounds {r1:.0f} N <= Gamma <= {r2:.0f} N, current mass {m:.0f} kg.\n"
                "Give the exact bounds [lower, upper] on sigma = Gamma / m (m/s^2)."),
        answer=np.array([r1 / m, r2 / m]), atol=1e-3, rtol=1e-3,
        why=("sigma = Gamma / m, so rho1 / m <= sigma <= rho2 / m, i.e. rho e^(-z) with z = ln m "
             "(Malyuta et al., arXiv:2106.09125, Eq. 100)."),
    )


def g_taylor_lower(rng) -> Problem:
    r1 = _r(rng.uniform(3000, 6000), -1)
    m_ref = _r(rng.uniform(1600, 1900), 0)
    m = _r(m_ref * rng.uniform(1.0, 1.08), 0)
    z0, z = np.log(m_ref), np.log(m)
    d = z - z0
    return Problem(
        prompt=(f"rho1 = {r1:.0f} N. Reference mass exp(z0) = {m_ref:.0f} kg, actual mass "
                f"exp(z) = {m:.0f} kg.\nGive the second-order Taylor lower bound on sigma "
                "used in the convex problem (m/s^2)."),
        answer=r1 * np.exp(-z0) * (1 - d + d ** 2 / 2), atol=1e-4, rtol=1e-5, unit="m/s^2",
        why=("rho1 e^(-z) ~ rho1 e^(-z0) [1 - (z - z0) + (z - z0)^2 / 2] (Malyuta et al., "
             "arXiv:2106.09125, rocket-landing example): convex in z, so sigma >= ... is a "
             "second-order cone constraint."),
    )


def g_zoh_pos(rng) -> Problem:
    r = _r(rng.uniform(500, 2000), 1)
    v = _r(rng.uniform(-60, 0), 2)
    u = _r(rng.uniform(2, 7), 3)
    g = -3.71
    dt = _r(rng.uniform(0.5, 2.0), 2)
    return Problem(
        prompt=(f"Vertical channel, axis up. r_k = {r:.1f} m, v_k = {v:.2f} m/s, thrust acceleration "
                f"u_k = {u:.3f} m/s^2 held for dt = {dt:.2f} s, gravity {g} m/s^2.\n"
                "Give [r_k+1 (m), v_k+1 (m/s)] (exact zero-order hold)."),
        answer=np.array([r + v * dt + 0.5 * (u + g) * dt ** 2, v + (u + g) * dt]), atol=1e-3,
        why=("Constant acceleration w = u + g over dt: r+ = r + v dt + w dt^2 / 2, v+ = v + w dt. "
             "With a zero-order hold this discrete step is exact at the nodes."),
    )


def g_mass_final(rng) -> Problem:
    isp = _r(rng.uniform(200, 320), 0)
    m0 = _r(rng.uniform(1500, 2000), 0)
    s = _r(rng.uniform(3, 7), 2)
    t = _r(rng.uniform(20, 60), 0)
    alpha = 1 / (isp * G0)
    return Problem(
        prompt=(f"Isp = {isp:.0f} s, m0 = {m0:.0f} kg. sigma = |T| / m is held at {s:.2f} m/s^2 "
                f"for {t:.0f} s.\nGive the propellant used (kg)."),
        answer=m0 * (1 - np.exp(-alpha * s * t)), atol=0.05, rtol=1e-4, unit="kg",
        why=("dz/dt = -alpha sigma with z = ln m, alpha = 1 / (Isp g0) (Malyuta et al., "
             "arXiv:2106.09125, Eqs. 96, 99): m = m0 exp(-alpha sigma t)."),
    )


def g_glide_slope(rng) -> Problem:
    d = _r(rng.uniform(200, 3000), 0)
    gs = _r(rng.uniform(5, 45), 0)
    return Problem(
        prompt=(f"Glide-slope constraint with angle {gs:.0f} deg above the horizontal, seen from "
                f"the landing site. Horizontal distance to the site {d:.0f} m.\n"
                "Give the minimum allowed altitude (m)."),
        answer=d * np.tan(gs * D2R), atol=0.1, rtol=1e-4, unit="m",
        why=("r3 >= tan(gs) |(r1, r2)|: a cone with its apex at the landing site, a "
             "second-order cone constraint (Malyuta et al., arXiv:2106.09125, Eq. S9, angle "
             "from the vertical = 90 deg - gs)."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m09.gravity-turn", "Gravity-turn equations", [g_gt_rates, g_gt_round]),
    Concept("m09.lts", "Linear tangent steering", [g_lts_angle, g_lts_linear]),
    Concept("m09.ascent-budget", "Ascent delta-v and losses", [g_rocket_eq, g_gravity_loss]),
    Concept("m09.zem-zev", "Zero-effort miss and velocity", [g_zem]),
    Concept("m09.e-guidance", "Minimum-energy (E-guidance) command", [g_eguid_cmd, g_eguid_end]),
    Concept("m09.descent-dv", "Delta-v and time-to-go", [g_dv_affine, g_hover_dv]),
    Concept("m09.convexification", "Lossless convexification", [g_sigma_bounds, g_taylor_lower]),
    Concept("m09.zoh-mass", "ZOH discretisation and mass", [g_zoh_pos, g_mass_final]),
    Concept("m09.glide-slope", "Glide-slope constraint", [g_glide_slope]),
]}


# --------------------------------------------------------------------------
# Derivations
# --------------------------------------------------------------------------

def _s_round(rng):
    return {"g": rng.uniform(1, 10), "V": rng.uniform(100, 8000), "R": rng.uniform(1e6, 7e6),
            "h": rng.uniform(0, 2e5), "gamma": rng.uniform(-1.5, 1.5)}


def _s_lts(rng):
    return {"p": rng.uniform(-1, 1), "q": rng.choice([-1, 1]) * rng.uniform(0.2, 2),
            "r": rng.uniform(-2, 2), "t": rng.uniform(0, 10)}


def _s_eg(rng):
    return {"r": rng.uniform(100, 3000), "v": rng.uniform(-80, 20), "rf": rng.uniform(-10, 10),
            "vf": rng.uniform(-3, 3), "g": -rng.uniform(1, 10), "T": rng.uniform(5, 150)}


def _s_apollo(rng):
    d = _s_eg(rng)
    d.pop("g")
    d["af"] = rng.uniform(-1, 1)
    return d


def _s_taylor(rng):
    z0 = rng.uniform(7, 8)
    return {"rho1": rng.uniform(1e3, 1e4), "z0": z0, "z": z0 + rng.uniform(0, 0.2)}


def _s_z0(rng):
    return {"m_wet": rng.uniform(1000, 3000), "alpha": rng.uniform(3e-4, 6e-4),
            "rho2": rng.uniform(5e3, 2e4), "t": rng.uniform(0, 60)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m09.D1", "m09.L1",
        "Gravity turn over a ROUND, non-rotating planet (radius R, local gravity g, altitude h). "
        "Thrust along the velocity, no drag. Give d(gamma)/dt in terms of g, V, R, h, gamma.",
        ["g", "V", "R", "h", "gamma"], "-(g/V - V/(R + h))*cos(gamma)", _s_round),
    Derivation(
        "m09.D2", "m09.L1",
        "Minimum-time flat-planet ascent, x_f free. Use H = lx*vx + lh*vh + lvx*a*cos(theta) "
        "+ lvh*(a*sin(theta) - g) and the costate equations. With lh = p, lvx = q "
        "(both constant) and lvh(0) = r, give tan(theta(t)).",
        ["p", "q", "r", "t"], "(r - p*t)/q", _s_lts),
    Derivation(
        "m09.D3", "m09.L2",
        "1-D channel: r_ddot = a + g (g signed). Minimise the integral of a^2 from now to T with "
        "r(T) = rf and v(T) = vf. Give the optimal a at the current time in terms of "
        "r, v, rf, vf, g, T.",
        ["r", "v", "rf", "vf", "g", "T"],
        "6*(rf - r - v*T - g*T**2/2)/T**2 - 2*(vf - v - g*T)/T", _s_eg),
    Derivation(
        "m09.D4", "m09.L2",
        "Apollo-style quadratic acceleration: r(t) is a quartic polynomial that starts at (r, v) "
        "and meets r(T) = rf, v(T) = vf, and total acceleration af at T. Give the TOTAL "
        "acceleration (thrust plus gravity) at t = 0 in terms of r, v, rf, vf, af, T.",
        ["r", "v", "rf", "vf", "af", "T"], "af - 6*(v + vf)/T + 12*(rf - r)/T**2", _s_apollo),
    Derivation(
        "m09.D5", "m09.L3",
        "The lower thrust bound in log-mass variables is sigma >= rho1*exp(-z). Give the "
        "second-order Taylor polynomial of rho1*exp(-z) about z = z0 (a polynomial in z - z0).",
        ["rho1", "z", "z0"], "rho1*exp(-z0)*(1 - (z - z0) + (z - z0)**2/2)", _s_taylor,
        mode="exact"),
    Derivation(
        "m09.D6", "m09.L3",
        "The reference log-mass z0(t) is the mass history at full thrust rho2 from m_wet, with "
        "mass flow alpha*|T|. Give z0(t).",
        ["m_wet", "alpha", "rho2", "t"], "log(m_wet - alpha*rho2*t)", _s_z0),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m09.L1", "Ascent guidance: gravity turn and linear tangent steering",
        "notebooks/m09/L1_ascent_guidance.ipynb", "graders/m09/test_l1_ascent.py",
        ["m09.gravity-turn", "m09.lts", "m09.ascent-budget"],
        ["Write the gravity-turn equations (flat and round planet) and state their assumptions.",
         "Explain why linear tangent steering is optimal for the flat-planet problem.",
         "Target an ascent to altitude and horizontal speed with an iterative (Newton) solver."]),
    Lesson(
        "m09.L2", "Powered descent: polynomial (E-guidance) laws",
        "notebooks/m09/L2_polynomial_descent.ipynb", "graders/m09/test_l2_descent.py",
        ["m09.zem-zev", "m09.e-guidance", "m09.descent-dv"],
        ["Compute ZEM and ZEV and the minimum-energy command for fixed final time.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Verify that the feedback law reproduces the open-loop optimal profile.",
         "Choose the time-to-go by a delta-v search under an acceleration limit."]),
    Lesson(
        "m09.L3", "Convex powered-descent guidance",
        "notebooks/m09/L3_convex_descent.ipynb", "graders/m09/test_l3_convex.py",
        ["m09.convexification", "m09.zoh-mass", "m09.glide-slope"],
        ["Convexify the non-convex thrust bound without loss (Açıkmeşe & Ploen 2007).",
         "Discretise exactly with a zero-order hold and solve a minimum-fuel SOCP with cvxpy.",
         "Search the time of flight and compare the fuel with polynomial guidance."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m09.i01", "What is a gravity turn, and why do launchers fly one?", [
        "Thrust is kept along the velocity (zero angle of attack): gravity alone turns the path.",
        "Zero angle of attack in the high-dynamic-pressure region keeps the load indicator Q*alpha small.",
        "d(gamma)/dt = -g cos(gamma) / V: the turn rate is large at low speed, so the initial pitch-over sets the turn.",
        "After the bulk of the atmosphere, closed-loop vacuum guidance (IGM on Saturn, PEG on the Shuttle) takes over.",
    ]),
    InterviewQuestion("m09.i02", "Derive or justify the linear tangent steering law. What are its assumptions?", [
        "Flat planet, uniform gravity, no drag; thrust magnitude a known function of time (full thrust).",
        "Position costates are constant, so velocity costates are linear in time.",
        "Thrust direction is along minus the velocity costate: tan(theta) linear in t.",
        "With free downrange the horizontal position costate is zero: linear tangent; with fixed downrange: bilinear tangent.",
    ]),
    InterviewQuestion("m09.i03", "Your flat-planet ascent targets orbital speed on the Moon. What goes wrong?", [
        "It ignores the centrifugal term V^2 / r: near orbital speed it cancels gravity.",
        "The flat model overstates the net downward acceleration near burnout, so its open-loop answer is not optimal.",
        "Flight guidance (PEG) keeps the linear-tangent form, predicts burnout with a better model and re-runs every cycle.",
    ], level="deep"),
    InterviewQuestion("m09.i04", "Explain ZEM/ZEV guidance for powered descent.", [
        "ZEM, ZEV: terminal position and velocity errors if the thrust were zero from now on (gravity included).",
        "Minimum-energy command a = 6 ZEM / t_go^2 - 2 ZEV / t_go, fixed final time.",
        "It is a feedback law: re-evaluated every cycle it reproduces the open-loop optimum and rejects disturbances.",
        "Gains grow like 1/t_go^2 near the end; Apollo switched to a vertical descent at t_go = 10 s and a rate-of-descent mode.",
    ]),
    InterviewQuestion("m09.i05", "How do you choose the time-to-go for polynomial guidance?", [
        "Too short: the command grows like 1/t_go^2 and may exceed the thrust limit. Too long: a hover alone costs g t.",
        "Search t_go for the minimum delta-v (integral of |a|) subject to the acceleration limit.",
        "Other choices: solve a quartic free-final-time condition once and count it down, or load a value found in pre-flight simulations.",
        "The acceleration limit must hold along the whole profile, not only at the start.",
    ]),
    InterviewQuestion("m09.i06", "What did Apollo lunar descent guidance do, at the level of the law?", [
        "Braking and approach phases use the same law with their own targets, including the final acceleration.",
        "The commanded acceleration is quadratic in time, so the position is quartic; the final acceleration is a target.",
        "It is explicit guidance: the command is re-computed from the current state and the targets.",
        "The crew could re-designate the landing site during the approach phase; a rate-of-descent mode followed.",
    ], level="deep"),
    InterviewQuestion("m09.i07", "Why is the powered-descent problem non-convex, and how does lossless convexification fix it?", [
        "The lower thrust bound 0 < rho1 <= |T| is a non-convex set (an annulus / shell).",
        "Relax with a slack Gamma: |T| <= Gamma, rho1 <= Gamma <= rho2, mass flow on Gamma.",
        "Açıkmeşe & Ploen 2007 prove (maximum principle, under stated conditions) the relaxed optimum has |T| = Gamma.",
        "Change of variables u = T/m, sigma = Gamma/m, z = ln m, plus conservative Taylor bounds, gives an SOCP.",
    ]),
    InterviewQuestion("m09.i08", "What does the minimum-fuel thrust profile look like, and why?", [
        "Max-min-max in thrust magnitude: the thrust is bang-bang, on its bounds.",
        "The Hamiltonian is linear in the thrust magnitude, so a switching function puts it on a bound.",
        "Minimum-energy (polynomial) guidance gives an affine acceleration and is not fuel-optimal.",
        "Lawden (1963) and Topcu et al. (2007) showed this profile is optimal for 3-DoF powered descent.",
    ]),
    InterviewQuestion("m09.i09", "How would you make convex guidance run on board?", [
        "Interior-point solvers solve an SOCP in a few tens of iterations, with a polynomial bound on the work.",
        "G-FOLD used a custom C SOCP solver (Bsocp): about 100 ms on a 1.4 GHz Pentium M; flown on Masten Xombie.",
        "Time-of-flight search: a 1-D line search outside the solver; time-of-flight interpolation reduces the cost.",
        "The trajectory is usually tracked by a feedback controller; re-solving from the current state adds robustness.",
    ], level="deep"),
    InterviewQuestion("m09.i10", "Compare polynomial and convex powered-descent guidance for a flight project.", [
        "Polynomial: closed form, not fuel-optimal, cannot handle many operational constraints.",
        "Convex: explicit thrust bounds, glide slope, pointing; minimum fuel; needs an onboard solver.",
        "Validation: an extensive simulation campaign is needed to show a 3-DoF trajectory is flyable by the 6-DoF lander.",
        "Your project numbers (fuel, margins, Monte Carlo spread) decide the trade.",
    ]),
    InterviewQuestion("m09.i11", "What is a glide-slope constraint and why is it convex?", [
        "Keeps the lander inside a cone above the landing site: enough elevation, no collision with nearby terrain.",
        "r3 >= tan(gs) |(r1, r2)| is a second-order cone in position.",
        "In discrete time it is imposed at the nodes; between nodes the path can clip it slightly.",
    ]),
]


MODULE = Module(
    id="m09",
    title="Guidance: ascent and powered descent",
    summary=("Ascent guidance (gravity turn, linear tangent steering, targeting), polynomial "
             "powered-descent guidance (ZEM/ZEV, E-guidance) and convex minimum-fuel landing "
             "guidance with cvxpy."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m09_lander_trade_study.md",
    weeks=3,
    hardware="labs/m09_guided_landing.md",
    extra={"workspace": "workspace/m09_guidance.py"},
)
