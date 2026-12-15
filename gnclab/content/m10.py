"""Module 10 - 6-DOF integration, flight code in C, and V&V.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 10.

Conventions (same as workspace/m10_sixdof.py):
* World frame N = NED (z down), body frame B = FRD. Gravity [0, 0, +g].
* q = q_BN scalar last, A(q) = A_BN passive, M&C product (Module 1).
* Quad X, numbering as PX4 "Quadrotor x": rotor 1 front right, 2 rear left, 3 front left,
  4 rear right; a = arm / sqrt(2); yaw-torque signs s = [+1, +1, -1, -1].
  [T, L, M, N] = B f with rows
  T: [1, 1, 1, 1]; L: a[-1, 1, 1, -1]; M: a[1, -1, 1, -1]; N: c_tau[1, 1, -1, -1].
* Rate PID and complementary filter: exactly as in workspace/m10_c/gnc.h.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

G = 9.81
D2R = np.pi / 180.0


def _r(x, n=3):
    return np.round(np.asarray(x, dtype=float), n)


def _vec(v, n=3):
    return "[" + ", ".join(f"{x:.{n}f}" for x in np.atleast_1d(v)) + "]"


def _mixer(arm, c_tau):
    a = arm / np.sqrt(2)
    return np.array([[1.0, 1, 1, 1], [-a, a, a, -a], [a, -a, a, -a],
                     [c_tau, c_tau, -c_tau, -c_tau]])


_LAYOUT = ("Quad X, FRD body, course rotor numbering: rotor 1 front right, 2 rear left, "
           "3 front left, 4 rear right. Yaw-torque signs s = [+1, +1, -1, -1].")


# --------------------------------------------------------------------------
# L1 drills
# --------------------------------------------------------------------------

def g_rotor_torque(rng) -> Problem:
    arm = float(_r(rng.uniform(0.08, 0.25), 3))
    c = float(_r(rng.uniform(0.008, 0.02), 4))
    f = _r(rng.uniform(1.0, 4.0, 4), 2)
    k = int(rng.integers(1, 4))
    name = ["roll torque L", "pitch torque M", "yaw torque N"][k - 1]
    return Problem(
        prompt=(f"{_LAYOUT}\narm = {arm:.3f} m (centre to rotor), c_tau = {c:.4f} m.\n"
                f"Rotor thrusts f = {_vec(f, 2)} N. Give the {name} (N m)."),
        answer=float((_mixer(arm, c) @ f)[k]), atol=1e-5, unit="N m",
        why=("tau = sum r_i x [0, 0, -f_i] + c_tau s_i f_i e3. With a = arm/sqrt(2): "
             "L = a(-f1 + f2 + f3 - f4), M = a(f1 - f2 + f3 - f4), N = c_tau(f1 + f2 - f3 - f4)."),
    )


def g_allocation(rng) -> Problem:
    arm = float(_r(rng.uniform(0.08, 0.25), 3))
    c = float(_r(rng.uniform(0.008, 0.02), 4))
    T = float(_r(rng.uniform(5, 20), 2))
    tau = np.zeros(3)
    k = int(rng.integers(0, 3))
    tau[k] = float(_r(rng.uniform(-0.2, 0.2) * (0.1 if k == 2 else 1), 4))
    i = int(rng.integers(0, 4))
    f = np.linalg.solve(_mixer(arm, c), np.concatenate([[T], tau]))
    return Problem(
        prompt=(f"{_LAYOUT}\narm = {arm:.3f} m, c_tau = {c:.4f} m.\n"
                f"Wanted: T = {T:.2f} N, [L, M, N] = {_vec(tau, 4)} N m.\n"
                f"Give the thrust of rotor {i + 1} (N)."),
        answer=float(f[i]), atol=1e-4, unit="N",
        why=("Invert the mixer. For a pure torque about one axis, each rotor gets T/4 plus or "
             "minus tau/(4a) (roll, pitch) or tau/(4 c_tau) (yaw), with the sign of its column."),
    )


def g_hover_thrust(rng) -> Problem:
    m = float(_r(rng.uniform(0.3, 2.5), 3))
    fmax = float(_r(rng.uniform(5, 15), 1))
    if rng.uniform() < 0.5:
        return Problem(
            prompt=f"Quadrotor mass {m:.3f} kg, g = 9.81 m/s^2. Give the hover thrust per rotor (N).",
            answer=m * G / 4, unit="N",
            why="Level hover: total thrust balances weight, T = m g, shared equally: f_i = m g / 4.")
    return Problem(
        prompt=(f"Quadrotor mass {m:.3f} kg, g = 9.81 m/s^2, maximum thrust {fmax:.1f} N per rotor.\n"
                "Give the thrust-to-weight ratio."),
        answer=4 * fmax / (m * G),
        why="Thrust-to-weight = 4 f_max / (m g): the maximum total thrust over the weight.")


def g_tilt_for_accel(rng) -> Problem:
    a = float(_r(rng.uniform(0.5, 8.0), 2))
    m = float(_r(rng.uniform(0.3, 2.0), 2))
    if rng.uniform() < 0.5:
        return Problem(
            prompt=(f"A quadrotor accelerates horizontally at {a:.2f} m/s^2 and holds altitude "
                    "(g = 9.81). Give the tilt angle from vertical (deg)."),
            answer=np.degrees(np.arctan2(a, G)), atol=0.02, unit="deg",
            why="Thrust components: T sin(theta) = m a, T cos(theta) = m g, so tan(theta) = a/g.")
    return Problem(
        prompt=(f"A {m:.2f} kg quadrotor accelerates horizontally at {a:.2f} m/s^2 and holds "
                "altitude (g = 9.81). Give the total thrust (N)."),
        answer=m * np.hypot(a, G), atol=1e-3, unit="N",
        why="T = m sqrt(a^2 + g^2): the thrust vector must supply both components.")


def g_euler_equation(rng) -> Problem:
    J = _r(rng.uniform(1.5, 6.0, 3), 1)
    w = _r(rng.uniform(-8, 8, 3), 1)
    tau = _r(rng.uniform(-0.02, 0.02, 3), 4)
    Jm = np.diag(J * 1e-3)
    wd = np.linalg.solve(Jm, tau - np.cross(w, Jm @ w))
    return Problem(
        prompt=(f"J = diag({_vec(J, 1)}) x 1e-3 kg m^2, omega = {_vec(w, 1)} rad/s,\n"
                f"tau = {_vec(tau, 4)} N m. Give d(omega)/dt (rad/s^2, 3 numbers)."),
        answer=wd, atol=1e-2, rtol=1e-3,
        why="Euler: J d(omega)/dt = tau - omega x (J omega). The gyroscopic term matters at high rates.")


# --------------------------------------------------------------------------
# L2 drills
# --------------------------------------------------------------------------

def g_pd_gains(rng) -> Problem:
    wn = float(_r(rng.uniform(1.0, 6.0), 2))
    z = float(_r(rng.uniform(0.5, 1.0), 2))
    if rng.uniform() < 0.5:
        return Problem(
            prompt=(f"Double integrator x'' = u with u = -kp x - kd x'. You want omega_n = {wn:.2f} "
                    f"rad/s and zeta = {z:.2f}. Give kp (1/s^2)."),
            answer=wn ** 2,
            why="Closed loop s^2 + kd s + kp: compare with s^2 + 2 zeta omega_n s + omega_n^2.")
    return Problem(
        prompt=(f"Double integrator x'' = u with u = -kp x - kd x'. You want omega_n = {wn:.2f} "
                f"rad/s and zeta = {z:.2f}. Give kd (1/s)."),
        answer=2 * z * wn,
        why="Closed loop s^2 + kd s + kp: compare with s^2 + 2 zeta omega_n s + omega_n^2.")


def g_cf_time_constant(rng) -> Problem:
    k = float(_r(rng.uniform(0.002, 0.05), 3))
    rate = float(rng.choice([100, 200, 250, 500, 1000]))
    return Problem(
        prompt=(f"Complementary filter (gnc.h) at {rate:.0f} Hz with correction gain k = {k:.3f} "
                "per step.\nA tilt error decays as (1 - k)^n. Give the time constant (s)."),
        answer=-(1 / rate) / np.log(1 - k), rtol=2e-3, unit="s",
        why="(1 - k)^n = exp(-n dt / tau), so tau = -dt / ln(1 - k), about dt / k for small k.")


def g_cf_bias(rng) -> Problem:
    k = float(_r(rng.uniform(0.002, 0.05), 3))
    rate = float(rng.choice([100, 200, 250, 500]))
    b = float(_r(rng.uniform(0.1, 2.0), 2))
    dt = 1 / rate
    return Problem(
        prompt=(f"Complementary filter (gnc.h) at {rate:.0f} Hz, k = {k:.3f}. The vehicle is level "
                f"and still.\nThe roll gyro has a constant bias of {b:.2f} deg/s. Give the "
                "steady-state roll estimate error right after the correction step (deg, "
                "magnitude). Use your result of m10.D4."),
        answer=(1 - k) * b * dt / k, rtol=2e-3, unit="deg",
        why=("Evaluate your D4 result with dt = 1/rate and b in deg/s. A slower filter (smaller k) "
             "rejects more accelerometer noise but lets more gyro bias through (Lesson 2, "
             "\"The complementary filter\")."),
    )


def g_specific_force(rng) -> Problem:
    m = float(_r(rng.uniform(0.4, 2.0), 2))
    T = float(_r(rng.uniform(0.0, 3.0) * m * G, 2))
    tilt = float(rng.integers(0, 40))
    return Problem(
        prompt=(f"Ideal quadrotor (no drag), mass {m:.2f} kg, total thrust {T:.2f} N, tilted "
                f"{tilt:.0f} deg, accelerating freely.\nGive the body-z reading of a perfect "
                "accelerometer at the CoM (m/s^2, FRD)."),
        answer=-T / m, atol=1e-3, unit="m/s^2",
        why=("An accelerometer measures specific force a - g = (non-gravity force)/m. With thrust "
             "only, that is -T/m along z_B at ANY tilt: it does not see the tilt."),
    )


def g_mass_error(rng) -> Problem:
    d = float(_r(rng.uniform(-0.2, 0.2), 3))
    kp = float(_r(rng.uniform(1.0, 9.0), 2))
    return Problem(
        prompt=(f"Altitude loop with PD only (no integrator): a_z = kp (z_ref - z) - kd z', thrust "
                f"T = m (g - a_z) with the nominal mass m. The true mass is "
                f"m (1 {'+' if d >= 0 else '-'} {abs(d):.3f}).\nkp = {kp:.2f} 1/s^2, g = 9.81. Give the "
                "steady-state error z - z_ref (m, NED, z down). Use your result of m10.D3."),
        answer=G * d / kp, atol=1e-4, unit="m",
        why=("Evaluate your D3 result with the prompt's kp and delta (true mass m (1 + delta)). "
             "Mind the sign: in NED, positive z is down. An integrator removes this error "
             "(Feedback Systems §11.1, p. 11-4)."),
    )


# --------------------------------------------------------------------------
# L3 drills
# --------------------------------------------------------------------------

def _pid_numbers(rng):
    kp = float(_r(rng.uniform(0.02, 0.2), 3))
    ki = float(_r(rng.uniform(0.1, 2.0), 2))
    kd = float(_r(rng.uniform(0.0, 0.005), 4))
    il = float(_r(rng.uniform(0.02, 0.1), 3))
    ul = float(_r(rng.uniform(0.05, 0.3), 3))
    integ = float(_r(rng.uniform(-il, il), 3))
    prev = float(_r(rng.uniform(-2, 2), 2))
    w = float(_r(prev + rng.uniform(-0.3, 0.3), 2))
    cmd = float(_r(rng.uniform(-3, 3), 2))
    dt = float(rng.choice([0.002, 0.004, 0.01]))
    return kp, ki, kd, il, ul, integ, prev, w, cmd, dt


def _pid(kp, ki, kd, il, ul, integ, prev, w, cmd, dt):
    e = cmd - w
    d = -kd * (w - prev) / dt
    i_try = min(max(integ + ki * e * dt, -il), il)
    u_try = kp * e + i_try + d
    if not ((u_try > ul and e > 0) or (u_try < -ul and e < 0)):
        integ = i_try
    return min(max(kp * e + integ + d, -ul), ul), integ


def _pid_prompt(n):
    kp, ki, kd, il, ul, integ, prev, w, cmd, dt = n
    return (f"Rate PID exactly as in gnc.h, one axis.\nkp = {kp:.3f}, ki = {ki:.2f}, kd = {kd:.4f}, "
            f"i_lim = {il:.3f}, u_lim = {ul:.3f}, dt = {dt:.3f} s.\nState: integ = {integ:.3f}, "
            f"prev_meas = {prev:.2f} rad/s. Input: omega = {w:.2f}, omega_cmd = {cmd:.2f} rad/s.\n")


def g_pid_output(rng) -> Problem:
    n = _pid_numbers(rng)
    return Problem(prompt=_pid_prompt(n) + "Give tau_out (N m).", answer=_pid(*n)[0],
                   atol=1e-5, unit="N m",
                   why=("e, d = -kd (omega - prev)/dt, i_try clamped, u_try; skip the integrator "
                        "update only if u_try saturates in the direction of e; then clamp the output."))


def g_pid_integrator(rng) -> Problem:
    n = _pid_numbers(rng)
    return Problem(prompt=_pid_prompt(n) + "Give the new integ value (N m).", answer=_pid(*n)[1],
                   atol=1e-6, unit="N m",
                   why=("i_try = clamp(integ + ki e dt). It is kept only if the output would not "
                        "saturate further in the direction of e (conditional integration)."))


def g_float_spacing(rng) -> Problem:
    hours = float(rng.choice([0.5, 1, 2, 5, 10, 24, 48, 100]))
    t = hours * 3600
    return Problem(
        prompt=(f"Flight time is kept in a float32 counter of seconds. After {hours:g} h, give the "
                "spacing between neighbouring float32 values (s)."),
        answer=float(np.spacing(np.float32(t))), unit="s",
        why=("float32 has a 24-bit significand: spacing = 2^(floor(log2 t) - 23). Adding dt = 1 ms "
             "to a counter whose spacing is near 1 ms loses time. Use an integer tick counter."),
    )


def g_norm_newton(rng) -> Problem:
    s = float(_r(rng.uniform(0.95, 1.05), 4))
    return Problem(
        prompt=(f"A quaternion has |q|^2 = s = {s:.4f}. Flight code renormalises it without a "
                "square root: it multiplies q by the first-order Taylor polynomial of 1/sqrt(s) "
                "about s = 1 (your result of m10.D5).\nGive the norm after this one correction."),
        answer=np.sqrt(s) * (3 - s) / 2, atol=1e-6,
        why=("The new norm is |q| times your D5 polynomial evaluated at s = |q|^2. One correction "
             "turns a norm error eps into an error of second order in eps, without a sqrt."),
    )


# --------------------------------------------------------------------------
# L4 drills
# --------------------------------------------------------------------------

def g_success_run(rng) -> Problem:
    p = float(rng.choice([0.9, 0.95, 0.97, 0.99, 0.995, 0.999]))
    c = float(rng.choice([0.8, 0.9, 0.95, 0.99]))
    m = np.arange(1, 100000)
    n = int(m[p ** m <= 1 - c][0])
    return Problem(
        prompt=(f"How many Monte Carlo runs, all passing (zero failures), show a pass probability "
                f"of at least {p} with {c:.0%} confidence?"),
        answer=float(n), atol=0.5,
        why="Success-run: need p^n <= 1 - C, so n = ceil(ln(1 - C) / ln(p)).")


def g_zero_fail_bound(rng) -> Problem:
    n = int(rng.choice([10, 20, 50, 59, 100, 200, 300, 500]))
    c = float(rng.choice([0.9, 0.95, 0.99]))
    return Problem(
        prompt=(f"{n} runs, zero failures. Give the one-sided lower {c:.0%} confidence bound on "
                "the pass probability."),
        answer=(1 - c) ** (1 / n), atol=1e-4,
        why="With k = n, the lower bound p_lo solves p_lo^n = 1 - C (Clopper-Pearson, one-sided).")


def g_wilson(rng) -> Problem:
    n = int(rng.choice([20, 50, 100, 200, 500]))
    k = int(rng.integers(int(0.8 * n), n + 1))
    z = 1.959964
    side = "lower" if rng.uniform() < 0.6 else "upper"
    p = k / n
    cen = (k + z * z / 2) / (n + z * z)
    h = z / (n + z * z) * np.sqrt(n * p * (1 - p) + z * z / 4)
    return Problem(
        prompt=(f"{k} passes in {n} runs. Give the {side} bound of the 95% Wilson interval "
                "(z = 1.96). Use your centre from m10.D8."),
        answer=cen - h if side == "lower" else cen + h, atol=1e-3,
        why=("The bounds are the two roots of (p_hat - p)^2 = z^2 p (1 - p)/n (Thulin 2013, "
             "§2.3): your D8 centre -/+ the half-width z/(n + z^2) sqrt(n p_hat (1 - p_hat) + "
             "z^2/4). Unlike the Wald interval it stays inside [0, 1] and works at p_hat = 1."),
    )


def g_uniform_std(rng) -> Problem:
    pct = float(rng.choice([2, 3, 5, 10, 15, 20, 25]))
    return Problem(
        prompt=(f"A parameter is dispersed uniformly within +/- {pct:g} % of nominal. Give its "
                "standard deviation (% of nominal)."),
        answer=pct / np.sqrt(3), atol=1e-3, unit="%",
        why="Uniform on [-b, b]: variance b^2/3, so sigma = b/sqrt(3).")


def g_three_sigma(rng) -> Problem:
    k = float(rng.choice([1.0, 2.0, 3.0]))
    n = int(rng.choice([100, 500, 1000, 2000]))
    return Problem(
        prompt=(f"A scalar dispersion is normal. In a {n}-run Monte Carlo, how many samples do "
                f"you expect outside +/- {k:g} sigma?"),
        answer=n * 2 * stats.norm.sf(k), atol=0.05, rtol=1e-3,
        why="P(|x| > k sigma) = 2 (1 - Phi(k)): 31.7 % (1 sigma), 4.55 % (2), 0.27 % (3).")


CONCEPTS = {c.id: c for c in [
    Concept("m10.mixer", "Quad-X mixer and rotor torques", [g_rotor_torque, g_allocation]),
    Concept("m10.hover", "Hover thrust and tilt for acceleration", [g_hover_thrust, g_tilt_for_accel]),
    Concept("m10.euler-eq", "Rigid-body rotational dynamics", [g_euler_equation]),
    Concept("m10.cascade", "Cascaded loops and PD gain design", [g_pd_gains, g_mass_error]),
    Concept("m10.cf", "Complementary attitude filter", [g_cf_time_constant, g_cf_bias]),
    Concept("m10.specific-force", "What an accelerometer measures", [g_specific_force]),
    Concept("m10.pid-discrete", "Discrete rate PID with anti-windup", [g_pid_output, g_pid_integrator]),
    Concept("m10.numerics", "Flight-code numerics", [g_float_spacing, g_norm_newton]),
    Concept("m10.success-run", "Zero-failure test counts", [g_success_run, g_zero_fail_bound]),
    Concept("m10.intervals", "Confidence intervals for pass rates", [g_wilson]),
    Concept("m10.dispersion", "Dispersion statistics", [g_uniform_std, g_three_sigma]),
]}


# --------------------------------------------------------------------------
# Derivations
# --------------------------------------------------------------------------

def _s_rotors(rng):
    d = {f"f{i}": rng.uniform(0.5, 5) for i in (1, 2, 3, 4)}
    d["l"] = rng.uniform(0.05, 0.3)
    return d


def _s_tilt(rng):
    return {"g": rng.uniform(1, 25), "theta": rng.uniform(-1.2, 1.2)}


def _s_mass(rng):
    return {"g": rng.uniform(1, 25), "delta": rng.uniform(-0.5, 0.5), "kp": rng.uniform(0.5, 20)}


def _s_cf(rng):
    return {"k": rng.uniform(0.001, 0.5), "b": rng.uniform(-0.1, 0.1), "dt": rng.uniform(1e-4, 0.05)}


def _s_s(rng):
    return {"s": rng.uniform(0.5, 1.5)}


def _s_z(rng):
    z = rng.uniform(1.2, 4.0) * rng.choice([-1, 1])
    return {"ki": rng.uniform(0.01, 5), "dt": rng.uniform(1e-4, 0.05), "z": z}


def _s_run(rng):
    return {"C": rng.uniform(0.5, 0.999), "R": rng.uniform(0.5, 0.9999)}


def _s_wilson(rng):
    n = rng.uniform(5, 2000)
    return {"k": rng.uniform(0, n), "n": n, "z": rng.uniform(0.5, 3.5)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m10.D1", "m10.L1",
        "Quad X, FRD, course rotor numbering (1 front right, 2 rear left, 3 front left, 4 rear right), "
        "arm length l from the centre to each rotor. Each rotor pushes with f_i along -z_B. Give "
        "the roll torque L (about x_B) from r_i x F_i.",
        ["f1", "f2", "f3", "f4", "l"], "l*(-f1 + f2 + f3 - f4)/sqrt(2)", _s_rotors),
    Derivation(
        "m10.D2", "m10.L1",
        "Level yaw, roll zero, pitch theta (3-2-1, nose up positive), NED. The thrust is set to "
        "T = m g / cos(theta) so the altitude stays constant. Give the north acceleration x''.",
        ["g", "theta"], "-g*tan(theta)", _s_tilt),
    Derivation(
        "m10.D3", "m10.L2",
        "Vertical loop: a_z = kp (z_ref - z) - kd z' (NED), thrust T = m (g - a_z) with the "
        "nominal mass m. The true mass is m (1 + delta). Give the steady-state error z - z_ref.",
        ["g", "delta", "kp"], "g*delta/kp", _s_mass),
    Derivation(
        "m10.D4", "m10.L2",
        "Complementary filter of gnc.h, small angles, vehicle level and still, constant gyro bias b "
        "(rad/s) about x_B, gain k per step, step dt. Give the steady-state roll estimate error "
        "(magnitude) right after the correction step.",
        ["k", "b", "dt"], "(1 - k)*b*dt/k", _s_cf),
    Derivation(
        "m10.D5", "m10.L3",
        "Cheap normalisation without sqrt: give the first-order Taylor polynomial of 1/sqrt(s) "
        "about s = 1 (s = |q|^2).",
        ["s"], "(3 - s)/2", _s_s, mode="exact"),
    Derivation(
        "m10.D6", "m10.L3",
        "In gnc_rate_pid_step the integrator is updated (integ += ki e dt) BEFORE it is used in the "
        "same step. Ignore the clamps. Give the transfer function I(z)/E(z) of the integral path.",
        ["ki", "dt", "z"], "ki*dt*z/(z - 1)", _s_z),
    Derivation(
        "m10.D7", "m10.L4",
        "n independent runs, all pass. Give the (real-valued) n at which the claim 'pass "
        "probability >= R' reaches confidence C exactly.",
        ["C", "R"], "log(1 - C)/log(R)", _s_run),
    Derivation(
        "m10.D8", "m10.L4",
        "Wilson score interval: solve (k/n - p)^2 = z^2 p (1 - p) / n for p. Give the centre of the "
        "interval (the mean of the two roots).",
        ["k", "n", "z"], "(k + z**2/2)/(n + z**2)", _s_wilson),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m10.L1", "The 6-DOF quadrotor model",
        "notebooks/m10/L1_sixdof_model.ipynb", "graders/m10/test_l1_model.py",
        ["m10.mixer", "m10.hover", "m10.euler-eq"],
        ["Write the 13-state rigid-body model of a quadrotor in NED/FRD with a quaternion.",
         "Build the quad-X mixer from rotor positions and spin directions.",
         "Verify a simulator with equilibria, free fall, conservation laws and convergence order."]),
    Lesson(
        "m10.L2", "Closed-loop software-in-the-loop",
        "notebooks/m10/L2_closed_loop_sil.ipynb", "graders/m10/test_l2_sil.py",
        ["m10.cascade", "m10.cf", "m10.specific-force"],
        ["Build the position, attitude and rate cascade with a mixer and an attitude filter.",
         "Explain what an accelerometer on a quadrotor measures and what that means for the filter.",
         "Run a noisy SIL and check it against requirements."]),
    Lesson(
        "m10.L3", "Flight code in C",
        "notebooks/m10/L3_flight_code_c.ipynb", "graders/m10/test_l3_flight_code.py",
        ["m10.pid-discrete", "m10.numerics"],
        ["Write C99 flight functions with fixed-size data, status codes and no allocation.",
         "Implement a rate PID with conditional-integration anti-windup and output limits.",
         "Test C code back-to-back against a Python model, including edge inputs."]),
    Lesson(
        "m10.L4", "Verification and validation",
        "notebooks/m10/L4_verification_validation.ipynb", "graders/m10/test_l4_vv.py",
        ["m10.success-run", "m10.intervals", "m10.dispersion"],
        ["Write verifiable requirements and trace them to tests.",
         "Run a Monte Carlo dispersion campaign and state pass rates with confidence bounds.",
         "Explain what changes from SIL to HIL to flight test."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m10.i01", "Write down the 6-DOF equations of a quadrotor. Which frames and states?", [
        "State: position and velocity in the world frame, attitude quaternion, body rates (13 states).",
        "Translation: m v' = m g + A^T [0, 0, -T] (NED/FRD); thrust is along the body z axis.",
        "Rotation: J omega' = tau - omega x J omega; quaternion kinematics q' = 1/2 [omega; 0] (x) q.",
        "State the conventions (NED vs ENU, FRD vs FLU, quaternion order and product) before writing anything.",
    ]),
    InterviewQuestion("m10.i02", "SIL, PIL, HIL: what is the difference and what does each catch?", [
        "SIL: flight software runs on a workstation in a closed loop with the simulated plant; workstation timing differs from the target CPU (JPL, NASA Tech Briefs NPO-30689).",
        "PIL: the code runs on a flight-like processor; LADEE used it for software integration, timing, communications and the effect of delay on control (Gundy-Burlet 2013, sec. V).",
        "HIL: real flight avionics against the simulator; LADEE's highest-fidelity tests (integrated performance, resource use). PIL/HIL are where WCET and memory are profiled (NASA TM-20200012040, 3.2.4).",
        "Run the same scenarios and pass criteria at each level, so that a difference between levels points to its cause (this course's practice).",
    ]),
    InterviewQuestion("m10.i03", "Why do flight-software standards forbid dynamic memory allocation and recursion?", [
        "MISRA C:2012 forbids dynamic allocation (Dir 4.12, Rule 21.3) and recursion (Rule 17.2) (Bagnara et al. 2021).",
        "Allocation: out-of-memory failures, fragmentation and variable allocation time are hard to rule out.",
        "Recursion: the maximum stack size becomes hard to bound.",
        "If allocation is needed, do it at start-up only (as the JSF C++ standard recommends, per Bagnara et al. 2021); use fixed-size arrays.",
    ]),
    InterviewQuestion("m10.i04", "How do you show that your C flight code matches the design model?", [
        "Back-to-back tests: the same input vectors into the model and the code, compare outputs with a stated tolerance.",
        "Cover nominal, saturation, edge and invalid inputs (NaN, zero norm, dt <= 0).",
        "Check determinism and absence of hidden state; run on the target (PIL) as well as the host (as LADEE did with its auto-generated code).",
        "Keep the tolerance justified (float64 vs float32, operation order, compiler and math library) and keep the test vectors as a regression suite.",
    ]),
    InterviewQuestion("m10.i05", "What does an accelerometer on a flying quadrotor measure? Can it give tilt?", [
        "It measures specific force: non-gravitational force per mass, f = a - g.",
        "With rotor thrust only, f = -T/m along body z at any tilt, also while the vehicle accelerates sideways: the reading itself holds no tilt information.",
        "It points 'up' only on average, because a vehicle that holds its position has zero mean acceleration: a weak 'probably level' hint. A model of rotor drag gives more (Martin & Sarras 2016).",
        "So this course's filter uses it with a small gain and a gate; a drag-model observer or a Kalman filter are the alternatives.",
    ], level="deep"),
    InterviewQuestion("m10.i06", "What is integrator windup and how do you prevent it?", [
        "When the actuator saturates, the integral keeps growing; after the error changes sign the output stays saturated: overshoot.",
        "Conditional integration (clamping): switch the integration off under a condition, e.g. when saturated and the error pushes further into saturation.",
        "Back-calculation (tracking): feed the difference between saturated and unsaturated output back into the integrator.",
        "Also limit the integrator itself, and avoid transients when switching modes (tracking, Feedback Systems 11.4).",
    ]),
    InterviewQuestion("m10.i07", "How many Monte Carlo runs do you need to claim 99 % success with 90 % confidence?", [
        "With zero failures: 0.99^n <= 0.10, so n = 230 runs.",
        "With failures, use an exact binomial (Clopper-Pearson) bound; more runs are needed (one failure: 388).",
        "The claim is about the dispersed model, not reality: it is only as good as the dispersions.",
        "Report the confidence interval, not only the pass fraction.",
    ]),
    InterviewQuestion("m10.i08", "How do you make a requirement verifiable and keep track of verification?", [
        "Quantitative, with conditions: '... within 0.1 m for t >= 3 s under the noise of table X'.",
        "A verification method per requirement: test, analysis, review of design, inspection (ECSS-E-ST-10-02); NASA: test, analysis, inspection, demonstration.",
        "A traceability matrix links every requirement to tests and every test back to requirements (no orphans).",
        "Failed tests are reported as non-conformances in the test report (ECSS-E-ST-10-02 Annex C), not hidden.",
    ]),
    InterviewQuestion("m10.i09", "Why use cascaded loops on a multirotor, and how do you tune them?", [
        "Several sensors, one actuator: each inner loop controls a faster variable (rate inside attitude inside position), like current/velocity/position in a motor drive.",
        "Inner loops are much faster; Feedback Systems Example 12.9 uses a factor of 10 in bandwidth.",
        "Tune from the inside out; the outer loop then sees the inner one as nearly ideal.",
        "With integrators, the outer loop must know when the inner loop saturates (anti-windup, Feedback Systems 15.4).",
    ]),
    InterviewQuestion("m10.i10", "Your flight logs show 10 % more hover throttle than your SIL. What do you check?", [
        "Measure the inputs of the model again: mass, centre of mass, the motor/propeller thrust curve on the bench.",
        "Check the effects the model leaves out (e.g. aerodynamic drag: Faessler et al. 2018) with a measurement each.",
        "Sensor and actuator scaling (units, throttle mapping).",
        "Update the model with measured values and re-run the campaign; record the discrepancy as a model-validation finding.",
    ]),
    InterviewQuestion("m10.i11", "float or double in flight code? Name a classic float32 trap.", [
        "float32 has a 24-bit significand (about 7 digits); double 53 bits (about 16) (Benner & Liu 2026, Table 1.1).",
        "Accumulating time in float32: at t = 1e5 s the spacing is about 8 ms, so 1 ms steps are lost.",
        "Use integer tick counters for time, double or careful scaling for long integrations.",
        "Test the actual precision (PIL) against the design model with a justified tolerance.",
    ], level="deep"),
    InterviewQuestion("m10.i12", "How do you choose dispersions for a Monte Carlo campaign?", [
        "From the subsystem experts and data; if the distribution is not known, uniform is conservative (Hanson & Beard 2010, 2.4).",
        "Include correlations between parameters; keep the seed and samples for reproducibility (Hanson & Beard 4.5).",
        "Investigate every failed run or outlier; never just rerun with a new seed (Hanson & Beard 3).",
        "Add challenging vehicle models and find where the design breaks (sensitivity) (Hanson & Beard 2.1).",
    ]),
]


MODULE = Module(
    id="m10",
    title="6-DOF integration, flight code in C, and V&V",
    summary=("A full quadrotor 6-DOF simulator, a closed-loop SIL with an estimator in the loop, "
             "flight functions in C tested back-to-back, and a Monte Carlo verification campaign "
             "with confidence bounds."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m10_sil_verification_campaign.md",
    weeks=4,
    hardware="labs/m10_autonomous_hover.md",
    extra={"workspace": "workspace/m10_sixdof.py"},
)
