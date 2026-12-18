"""Module 2 - Rigid-body dynamics and numerics.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 2.

Conventions (Markley & Crassidis, same as Module 1):
* A_BN passive, r_B = A_BN r_N. Quaternions scalar-last, A(q ⊗ p) = A(q) A(p).
* omega = rate of B relative to N, in B components.
* Inertia I in kg m^2 about the centre of mass, in body components.
* Euler's equations with wheels: I dw/dt = -w x (I w + h) - dh/dt + tau.
* Axisymmetric body: I = diag(It, It, Ia), symmetry axis b3.
  Body nutation rate lambda = (Ia - It)/It * w3: the rate at which the
  transverse part of omega turns about +b3, seen in the body frame.
* Gravity gradient: tau = 3 mu / R^3 * n x (I n), n = unit position vector
  (or nadir; the sign of n cancels) in body components.
"""

from __future__ import annotations

import numpy as np

from gnclab.constants import MU_EARTH, R_EARTH
from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------

def _round(x, n=3):
    return np.round(np.asarray(x, dtype=float), n)


def _vec(v, n=3) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in np.atleast_1d(v)) + "]"


def _mat(A, n=3) -> str:
    return "\n".join("  [" + ", ".join(f"{x:+.{n}f}" for x in row) + "]" for row in A)


def _R3(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


def _distinct_moments(rng, lo=2, hi=30):
    """Three integer moments, distinct by at least 2, in a random order."""
    while True:
        m = np.sort(rng.integers(lo, hi, 3)).astype(float)
        if m[1] - m[0] >= 2 and m[2] - m[1] >= 2 and m[2] < m[0] + m[1]:
            return rng.permutation(m)


# --------------------------------------------------------------------------
# Lesson 1 - Inertia
# --------------------------------------------------------------------------

def g_parallel_axis(rng) -> Problem:
    m = float(rng.integers(2, 40))
    I_cm = np.diag(rng.integers(1, 20, 3).astype(float))
    r = _round(rng.uniform(-2, 2, 3), 1)
    I_O = I_cm + m * ((r @ r) * np.eye(3) - np.outer(r, r))
    i, j = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)][int(rng.integers(0, 6))]
    return Problem(
        prompt=(f"A body of mass {m:.0f} kg has I_cm = diag{_vec(np.diag(I_cm), 0)} kg m^2.\n"
                f"Its centre of mass is at r = {_vec(r, 1)} m from point O (same axes).\n"
                f"Give the element in row {i + 1}, column {j + 1} (counting from one) of the inertia about O (kg m^2)."),
        atol=1e-3,
        answer=I_O[i, j], unit="kg m^2",
        why=("I_O = I_cm + m (|r|^2 I3x3 - r r^T) (M&C Eq. 3.67). Diagonal: + m (sum of the other "
             "two r_k^2). Off-diagonal: - m r_i r_j."),
    )


def g_composite_cm(rng) -> Problem:
    m1, m2 = float(rng.integers(1, 20)), float(rng.integers(1, 20))
    d = float(rng.integers(1, 6))
    I1, I2 = float(rng.integers(1, 10)), float(rng.integers(1, 10))
    # Two parts on axis 1, distance d apart. Moment about axis 2 through the composite CM.
    mu = m1 * m2 / (m1 + m2)
    return Problem(
        prompt=(f"Part 1: {m1:.0f} kg, I22 about its own CM = {I1:.0f} kg m^2.\n"
                f"Part 2: {m2:.0f} kg, I22 about its own CM = {I2:.0f} kg m^2.\n"
                f"The two CMs lie on axis 1, {d:.0f} m apart. Give I22 of the composite body "
                "about the composite CM (kg m^2)."),
        answer=I1 + I2 + mu * d * d, unit="kg m^2",
        why=("Find the composite CM first (m1 x1 + m2 x2 = 0), then shift each part with the "
             "parallel-axis theorem (M&C Eq. 3.68). The two shift terms add up to "
             "m1 m2 / (m1 + m2) d^2."),
    )


def g_rotate_inertia(rng) -> Problem:
    Id = rng.integers(2, 30, 3).astype(float)
    ang = float(rng.integers(10, 80)) * float(rng.choice([-1, 1]))
    A = _R3(ang * D2R)
    I_B = A @ np.diag(Id) @ A.T
    i, j = [(0, 0), (0, 1), (1, 1)][int(rng.integers(0, 3))]
    return Problem(
        prompt=(f"I_N = diag{_vec(Id, 0)} kg m^2. Frame B is N rotated by {ang:.0f} deg "
                f"about axis 3 (A_BN = R3({ang:.0f} deg)).\nGive the element in row {i + 1}, column {j + 1} (counting from one) of I_B."),
        atol=1e-3,
        answer=I_B[i, j], unit="kg m^2",
        why=("I_B = A_BN I_N A_BN^T. The inertia is a tensor: it transforms with A on both sides "
             "(M&C Eq. 3.66 and p. 80, footnote 5)."),
    )


def g_principal_moment(rng) -> Problem:
    a, b = float(rng.integers(5, 40)), float(rng.integers(5, 40))
    c = float(rng.integers(1, 8)) * float(rng.choice([-1, 1]))
    d = float(rng.integers(5, 40))
    big = rng.random() < 0.5
    w = np.linalg.eigvalsh(np.array([[a, c], [c, b]]))
    return Problem(
        prompt=(f"I = [[{a:.0f}, {c:.0f}, 0], [{c:.0f}, {b:.0f}, 0], [0, 0, {d:.0f}]] kg m^2.\n"
                f"Give the {'larger' if big else 'smaller'} principal moment of the 1-2 block (kg m^2)."),
        answer=w[1] if big else w[0], unit="kg m^2",
        why="Eigenvalues of [[a, c], [c, b]]: (a + b)/2 ± sqrt(((a - b)/2)^2 + c^2).",
    )


def g_triangle(rng) -> Problem:
    a, b = float(rng.integers(2, 40)), float(rng.integers(2, 40))
    return Problem(
        prompt=(f"Two principal moments of a rigid body are {a:.0f} and {b:.0f} kg m^2.\n"
                "Give the LARGEST value the third principal moment can have (kg m^2)."),
        answer=a + b, unit="kg m^2",
        why=("Triangle inequality: each principal moment is at most the sum of the other two "
             "(I1 + I2 - I3 = 2 * sum m z^2 >= 0; M&C Eqs. 3.72-3.73). Equality: all mass in one "
             "plane (a flat plate)."),
    )


# --------------------------------------------------------------------------
# Lesson 2 - Euler's equations
# --------------------------------------------------------------------------

def g_omega_dot(rng) -> Problem:
    Id = rng.integers(2, 30, 3).astype(float)
    w = _round(rng.uniform(-0.5, 0.5, 3), 2)
    h = _round(rng.uniform(-3, 3, 3), 1) if rng.random() < 0.6 else np.zeros(3)
    tau = _round(rng.uniform(-0.05, 0.05, 3), 3)
    wd = (-np.cross(w, Id * w + h) + tau) / Id
    k = int(rng.integers(0, 3))
    wheel = (f"Wheel momentum h = {_vec(h, 1)} N m s (constant).\n" if h.any()
             else "No wheels.\n")
    return Problem(
        prompt=(f"I = diag{_vec(Id, 0)} kg m^2, omega = {_vec(w, 2)} rad/s.\n{wheel}"
                f"External torque {_vec(tau, 3)} N m. Give d(omega_{k + 1})/dt (rad/s^2)."),
        answer=wd[k], atol=1e-5, rtol=2e-3, unit="rad/s^2",
        why=("I dw/dt = -w x (I w + h) - dh/dt + tau, all in body components (M&C Problem 3.8, "
             "p. 120)."),
    )


def g_energy(rng) -> Problem:
    Id = rng.integers(2, 30, 3).astype(float)
    w = _round(rng.uniform(-0.5, 0.5, 3), 2)
    ask_T = rng.random() < 0.5
    return Problem(
        prompt=(f"I = diag{_vec(Id, 0)} kg m^2, omega = {_vec(w, 2)} rad/s.\n"
                + ("Give the rotational kinetic energy T (J)." if ask_T
                   else "Give the magnitude of the angular momentum |H| (N m s).")),
        answer=0.5 * w @ (Id * w) if ask_T else float(np.linalg.norm(Id * w)),
        atol=1e-5, unit="J" if ask_T else "N m s",
        why=("T = 1/2 w^T I w and H = I w (M&C Eqs. 3.66, 3.76). Torque-free, both |H| and T are "
             "constant."),
    )


def g_polhode(rng) -> Problem:
    while True:
        Id = _distinct_moments(rng)
        w = _round(rng.uniform(-1, 1, 3), 2)
        H2, T2 = np.sum((Id * w) ** 2), np.sum(Id * w * w)
        mid = np.sort(Id)[1]
        if T2 > 0 and abs(H2 / T2 - mid) > 0.1 * mid:
            break
    axis = int(np.argmax(Id)) if H2 / T2 > mid else int(np.argmin(Id))
    return Problem(
        prompt=(f"Torque-free body, principal moments I = diag{_vec(Id, 0)} kg m^2,\n"
                f"omega = {_vec(w, 2)} rad/s. Which body axis (1, 2 or 3) does the polhode "
                "encircle?"),
        answer=float(axis + 1), atol=1e-6,
        why=("Compare H^2 / (2T) with the intermediate moment. Larger: the motion circles the "
             "major axis. Smaller: the minor axis (M&C p. 94)."),
    )


def g_unstable_axis(rng) -> Problem:
    Id = _distinct_moments(rng)
    return Problem(
        prompt=(f"Rigid body, principal moments diag{_vec(Id, 0)} kg m^2, no energy loss.\n"
                "Spin about which body axis (1, 2 or 3) is unstable?"),
        answer=float(int(np.argsort(Id)[1]) + 1), atol=1e-6,
        why=("Rigid body: major and minor axis spins are stable, the intermediate axis is unstable "
             "(M&C pp. 85-86)."),
    )


def g_dissipation_axis(rng) -> Problem:
    Id = _distinct_moments(rng)
    return Problem(
        prompt=(f"Spacecraft with fuel slosh (energy loss), principal moments "
                f"diag{_vec(Id, 0)} kg m^2.\nSpin about which body axis (1, 2 or 3) is stable "
                "in the long run?"),
        answer=float(int(np.argmax(Id)) + 1), atol=1e-6,
        why=("Energy sink, constant |H|: T = H^2/(2 I) is lowest about the major axis. "
             "Only the major-axis spin is stable (major-axis rule; M&C §3.3.3.2)."),
    )


def g_spin_frequency(rng) -> Problem:
    Id = _distinct_moments(rng)
    axis = int(rng.choice([np.argmax(Id), np.argmin(Id)]))
    Om = _round(rng.uniform(0.2, 2.0), 2)
    j, k = [i for i in range(3) if i != axis]
    kk = Om ** 2 * (Id[axis] - Id[j]) * (Id[axis] - Id[k]) / (Id[j] * Id[k])
    return Problem(
        prompt=(f"Principal moments diag{_vec(Id, 0)} kg m^2. Steady spin {Om:.2f} rad/s "
                f"about axis {axis + 1}.\nGive the angular frequency (rad/s) of small "
                "transverse rate oscillations (seen in the body)."),
        answer=float(np.sqrt(kk)), unit="rad/s",
        why=("Linearise Euler's equations: d^2 w_j/dt^2 = -k w_j with "
             "k = Omega^2 (Is - Ij)(Is - Ik) / (Ij Ik) (M&C §3.3.3.1). Frequency sqrt(k)."),
    )


# --------------------------------------------------------------------------
# Lesson 3 - Axisymmetric torque-free motion
# --------------------------------------------------------------------------

def _axisym(rng):
    It = float(rng.integers(5, 40))
    Ia = float(rng.integers(2, 60))
    while Ia == It or Ia > 2 * It:
        Ia = float(rng.integers(2, 60))
    return It, Ia


def g_nutation_rate(rng) -> Problem:
    It, Ia = _axisym(rng)
    w3 = _round(rng.uniform(0.2, 3.0) * rng.choice([-1, 1]), 2)
    return Problem(
        prompt=(f"Axisymmetric body, It = {It:.0f}, Ia = {Ia:.0f} kg m^2 (b3 is the symmetry "
                f"axis),\nomega3 = {w3:.2f} rad/s. Give the body nutation rate lambda (rad/s, "
                "signed: positive = omega_perp turns right-handed about +b3)."),
        answer=(Ia - It) / It * w3, unit="rad/s",
        why=("Euler: dw1/dt = -lambda w2, dw2/dt = lambda w1 with lambda = (Ia - It)/It * w3. "
             "Oblate (Ia > It): same sense as the spin. Prolate: opposite. M&C §3.3.4.1 uses "
             "omega_p = -lambda."),
    )


def g_nutation_period(rng) -> Problem:
    It, Ia = _axisym(rng)
    w3 = _round(rng.uniform(0.2, 3.0), 2)
    return Problem(
        prompt=(f"Axisymmetric body, It = {It:.0f}, Ia = {Ia:.0f} kg m^2, spin "
                f"omega3 = {w3:.2f} rad/s.\nGive the period (s) of one turn of omega_perp "
                "around b3, seen in the body frame."),
        answer=2 * np.pi / abs((Ia - It) / It * w3), unit="s",
        why="Period = 2 pi / |lambda|, lambda = (Ia - It)/It * w3.",
    )


def g_precession_rate(rng) -> Problem:
    It, Ia = _axisym(rng)
    w = np.r_[_round(rng.uniform(-0.3, 0.3, 2), 2), _round(rng.uniform(0.3, 2.0), 2)]
    H = np.linalg.norm([It * w[0], It * w[1], Ia * w[2]])
    return Problem(
        prompt=(f"Axisymmetric body, It = {It:.0f}, Ia = {Ia:.0f} kg m^2, "
                f"omega = {_vec(w, 2)} rad/s.\nGive the inertial precession rate of b3 "
                "about H (rad/s)."),
        answer=H / It, unit="rad/s",
        why=("omega = (H/It) h_hat + psi_dot b3, so b3 cones about H at |H| / It (M&C §3.3.4.1; "
             "M&C call this rate the inertial nutation rate)."),
    )


def g_nutation_angle(rng) -> Problem:
    It, Ia = _axisym(rng)
    w = np.r_[_round(rng.uniform(-0.3, 0.3, 2), 2), _round(rng.uniform(0.3, 2.0), 2)]
    wt = np.hypot(w[0], w[1])
    return Problem(
        prompt=(f"Axisymmetric body, It = {It:.0f}, Ia = {Ia:.0f} kg m^2, "
                f"omega = {_vec(w, 2)} rad/s.\nGive the nutation angle between b3 and H (deg)."),
        answer=np.degrees(np.arctan2(It * wt, Ia * w[2])), atol=0.02, unit="deg",
        why=("tan(theta) = It |w_perp| / (Ia w3) (M&C Eqs. 3.106-3.107). Do not confuse it with the "
             "angle between omega and b3."),
    )


def g_gyro_stiffness(rng) -> Problem:
    Ia = float(rng.integers(1, 20)) / 100.0   # kg m^2, a wheel
    rpm = float(rng.integers(10, 60)) * 100.0
    tau = float(rng.integers(1, 50)) / 1000.0
    H = Ia * rpm * 2 * np.pi / 60
    return Problem(
        prompt=(f"A wheel (Ia = {Ia:.2f} kg m^2) spins at {rpm:.0f} rpm. A constant torque of "
                f"{tau:.3f} N m acts\nperpendicular to the spin axis. Give the precession "
                "rate of the spin axis (deg/s)."),
        answer=np.degrees(tau / H), unit="deg/s",
        why=("dH/dt = tau. With tau perpendicular to H, |H| stays constant and H turns at "
             "tau / |H| (M&C Eq. 3.82): large H means a stiff axis."),
    )


# --------------------------------------------------------------------------
# Lesson 4 - Numerics and disturbances
# --------------------------------------------------------------------------

def g_step_tol(rng) -> Problem:
    p, name = [(4, "RK4"), (1, "forward Euler")][int(rng.integers(0, 2))]
    dt = float(rng.choice([0.1, 0.2, 0.5, 1.0]))
    err = float(rng.integers(1, 9)) * 10.0 ** -int(rng.integers(3, 6))
    tol = err * 10.0 ** -int(rng.integers(1, 5))
    return Problem(
        prompt=(f"{name} with dt = {dt} s gives a final error of {err:.0e}.\n"
                f"Which dt (s) gives an error of {tol:.0e}? (asymptotic error model, no safety factor)"),
        answer=dt * (tol / err) ** (1 / p), rtol=5e-3, atol=1e-9, unit="s",
        why=("Global error ~ C dt^p, p the global order: 4 for RK4 (Vallado p. 529), 1 for "
             "forward Euler (a first-order Taylor series, Vallado Eq. 8-5, p. 528). So "
             "dt_new = dt (tol / err)^(1/p)."),
    )


def g_richardson(rng) -> Problem:
    p = int(rng.choice([2, 4]))
    xc = _round(rng.uniform(-2, 2), 6)
    xf = _round(xc + rng.uniform(-1e-3, 1e-3), 6)
    return Problem(
        prompt=(f"A method of order {p} gives x = {xc:.6f} with step dt and x = {xf:.6f} with "
                "dt/2.\nEstimate the error of the dt/2 result (absolute value)."),
        answer=abs(xf - xc) / (2 ** p - 1), atol=2e-7, rtol=1e-2,
        why=("Step doubling: x_h - x = C h^p, x_h/2 - x = C h^p / 2^p, so the error of the fine "
             "result is |x_h/2 - x_h| / (2^p - 1)."),
    )


def g_gg_vector(rng) -> Problem:
    Id = rng.integers(10, 400, 3).astype(float)
    alt_km = float(rng.integers(300, 1500))
    R = R_EARTH + alt_km * 1e3
    n = rng.normal(size=3)
    n = _round(n / np.linalg.norm(n), 3)        # the answer uses the printed (rounded) n
    k = int(rng.integers(0, 3))
    tau = 3 * MU_EARTH / R ** 3 * np.cross(n, Id * n)
    return Problem(
        prompt=(f"Circular orbit, altitude {alt_km:.0f} km (R_E = 6378.137 km, "
                f"mu = 3.986004418e14 m^3/s^2).\nI = diag{_vec(Id, 0)} kg m^2. Unit nadir "
                f"vector in body axes n = {_vec(n, 3)}.\nGive component {k + 1} of the "
                "gravity-gradient torque in micro-N m."),
        answer=tau[k] * 1e6, atol=2e-3, rtol=5e-3, unit="uN m",
        why=("tau = 3 mu / R^3 * n x (I n) (M&C §3.3.6.1). For diagonal I, use your m02.D7 "
             "result for component 1 and its cyclic permutation for the others. "
             "3 mu / R^3 = 3 n_orbit^2 for a circular orbit (M&C Eqs. 3.180-3.181)."),
    )


def g_gg_pitch(rng) -> Problem:
    I1, I3 = float(rng.integers(50, 500)), float(rng.integers(50, 500))
    alt_km = float(rng.integers(300, 1500))
    th = float(rng.integers(2, 40))
    R = R_EARTH + alt_km * 1e3
    tau = 3 * MU_EARTH / R ** 3 * abs(I3 - I1) * np.sin(th * D2R) * np.cos(th * D2R)
    return Problem(
        prompt=(f"Nadir-pointing spacecraft at {alt_km:.0f} km altitude (R_E = 6378.137 km). "
                f"I1 = {I1:.0f}, I3 = {I3:.0f} kg m^2.\nIt is tilted by {th:.0f} deg about "
                "axis 2, so the nadir vector lies in the 1-3 plane.\nGive the magnitude of the "
                "gravity-gradient torque (micro-N m)."),
        answer=tau * 1e6, atol=2e-3, rtol=5e-3, unit="uN m",
        why=("|tau| = 3 mu / R^3 |I3 - I1| sin(theta) cos(theta) for a tilt theta in the 1-3 plane "
             "(M&C §3.3.6.1)."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m02.parallel-axis", "Parallel-axis theorem and composite bodies",
            [g_parallel_axis, g_composite_cm]),
    Concept("m02.inertia-rotation", "Inertia in a rotated frame", [g_rotate_inertia]),
    Concept("m02.principal-axes", "Principal moments and valid inertias",
            [g_principal_moment, g_triangle]),
    Concept("m02.euler-equations", "Euler's equations with wheels", [g_omega_dot]),
    Concept("m02.energy-momentum", "Energy, momentum and the polhode", [g_energy, g_polhode]),
    Concept("m02.spin-stability", "Spin stability and the major-axis rule",
            [g_unstable_axis, g_dissipation_axis, g_spin_frequency]),
    Concept("m02.nutation", "Body nutation rate (axisymmetric)", [g_nutation_rate, g_nutation_period]),
    Concept("m02.precession", "Inertial precession and nutation angle",
            [g_precession_rate, g_nutation_angle]),
    Concept("m02.gyro-stiffness", "Gyroscopic stiffness", [g_gyro_stiffness]),
    Concept("m02.step-size", "Step-size selection and error estimates", [g_step_tol, g_richardson]),
    Concept("m02.gravity-gradient", "Gravity-gradient torque", [g_gg_vector, g_gg_pitch]),
]}


# --------------------------------------------------------------------------
# Derivations (checked with sympy, see gnclab.derive)
# --------------------------------------------------------------------------

def _s_cyl(rng):
    return {"m": rng.uniform(0.5, 50), "r": rng.uniform(0.05, 2), "L": rng.uniform(0.1, 5)}


def _s_block(rng):
    return {"a": rng.uniform(1, 50), "b": rng.uniform(1, 50), "c": rng.uniform(-10, 10)}


def _s_spin(rng):
    return {"I1": rng.uniform(1, 30), "I2": rng.uniform(1, 30), "I3": rng.uniform(1, 30),
            "W": rng.uniform(-3, 3)}


def _s_wheels(rng):
    d = {f"I{i}": rng.uniform(1, 30) for i in (1, 2, 3)}
    d.update({f"w{i}": rng.uniform(-1, 1) for i in (1, 2, 3)})
    d.update({f"h{i}": rng.uniform(-5, 5) for i in (1, 2, 3)})
    return d


def _s_axisym(rng):
    return {"It": rng.uniform(1, 30), "Ia": rng.uniform(1, 30), "w3": rng.uniform(-3, 3)}


def _s_prec(rng):
    return {"It": rng.uniform(1, 30), "Ia": rng.uniform(1, 30), "wt": rng.uniform(0, 1),
            "w3": rng.uniform(-3, 3)}


def _s_gg(rng):
    n = rng.normal(size=3)
    n /= np.linalg.norm(n)
    return {"mu": rng.uniform(1e13, 5e14), "R": rng.uniform(6.5e6, 5e7),
            "I1": rng.uniform(1, 500), "I2": rng.uniform(1, 500), "I3": rng.uniform(1, 500),
            "n1": n[0], "n2": n[1], "n3": n[2]}


def _s_z(rng):
    return {"z": rng.uniform(-2, 0.5)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m02.D1", "m02.L1",
        "A homogeneous solid cylinder: mass m, radius r, length L. Give its moment of inertia "
        "about a transverse axis through one END face centre.",
        ["m", "r", "L"], "m*r**2/4 + m*L**2/3", _s_cyl),
    Derivation(
        "m02.D2", "m02.L1",
        "I has the 1-2 block [[a, c], [c, b]] and I13 = I23 = 0. Give the LARGER principal "
        "moment of the 1-2 block.",
        ["a", "b", "c"], "(a + b)/2 + sqrt((a - b)**2/4 + c**2)", _s_block),
    Derivation(
        "m02.D3", "m02.L2",
        "Torque-free body, principal moments I1, I2, I3, steady spin W about axis 1. Linearise "
        "Euler's equations for small w2, w3. Give k in d^2 w2/dt^2 = -k w2.",
        ["I1", "I2", "I3", "W"], "W**2*(I1 - I2)*(I1 - I3)/(I2*I3)", _s_spin),
    Derivation(
        "m02.D4", "m02.L2",
        "Principal-axis body I = diag(I1, I2, I3) with constant wheel momentum h = [h1, h2, h3] "
        "and no external torque. Give d(w1)/dt.",
        ["I1", "I2", "I3", "w1", "w2", "w3", "h1", "h2", "h3"],
        "((I2 - I3)*w2*w3 - w2*h3 + w3*h2)/I1", _s_wheels),
    Derivation(
        "m02.D5", "m02.L3",
        "Axisymmetric body I = diag(It, It, Ia), torque-free. Show that w3 is constant and that "
        "w1 + i w2 turns at a constant rate. Give the signed body nutation rate lambda "
        "(dw1/dt = -lambda w2, dw2/dt = lambda w1).",
        ["It", "Ia", "w3"], "(Ia - It)*w3/It", _s_axisym),
    Derivation(
        "m02.D6", "m02.L3",
        "Same body, transverse rate magnitude wt and axial rate w3. Write omega as a sum of a "
        "part along H and a part along b3. Give the inertial precession rate (the coefficient "
        "of the unit vector along H).",
        ["It", "Ia", "wt", "w3"], "sqrt(It**2*wt**2 + Ia**2*w3**2)/It", _s_prec),
    Derivation(
        "m02.D7", "m02.L4",
        "Expand the gravity force on each mass element to first order in its offset from the CM "
        "(R much larger than the body). For I = diag(I1, I2, I3) and unit vector "
        "n = [n1, n2, n3], give the first component of the gravity-gradient torque.",
        ["mu", "R", "I1", "I2", "I3", "n1", "n2", "n3"], "3*mu/R**3*(I3 - I2)*n2*n3", _s_gg),
    Derivation(
        "m02.D8", "m02.L4",
        "Apply one classic RK4 step of size h to dx/dt = a x. Give the amplification factor "
        "x(h)/x(0) as a polynomial in z = a h.",
        ["z"], "1 + z + z**2/2 + z**3/6 + z**4/24", _s_z, mode="exact"),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m02.L1", "Inertia: composite bodies and principal axes",
        "notebooks/m02/L1_inertia.ipynb", "graders/m02/test_l1_inertia.py",
        ["m02.parallel-axis", "m02.inertia-rotation", "m02.principal-axes"],
        ["Build the inertia of a spacecraft from parts with the parallel-axis theorem.",
         "Transform an inertia matrix between frames: I_B = A_BN I_N A_BN^T.",
         "Find principal moments and a right-handed principal frame, and test validity."]),
    Lesson(
        "m02.L2", "Euler's equations and spin stability",
        "notebooks/m02/L2_euler_equations.ipynb", "graders/m02/test_l2_euler.py",
        ["m02.euler-equations", "m02.energy-momentum", "m02.spin-stability"],
        ["Derive Euler's equations from dH/dt in a rotating frame, with wheels.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Predict the polhode from |H| and T.",
         "Predict spin stability for a rigid body and for a body with energy loss."]),
    Lesson(
        "m02.L3", "Axisymmetric torque-free motion",
        "notebooks/m02/L3_axisymmetric.ipynb", "graders/m02/test_l3_axisymmetric.py",
        ["m02.nutation", "m02.precession", "m02.gyro-stiffness"],
        ["Solve the axisymmetric torque-free problem in closed form.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Compute the nutation rate (with sign), the precession rate and the nutation angle.",
         "Explain gyroscopic stiffness with dH/dt = tau."]),
    Lesson(
        "m02.L4", "Numerics and the gravity-gradient torque",
        "notebooks/m02/L4_numerics.ipynb", "graders/m02/test_l4_numerics.py",
        ["m02.step-size", "m02.gravity-gradient"],
        ["Propagate (q, omega) together with RK4 and pick the step size from an error estimate.",
         "Measure conservation drift as a numerical health check.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Compute the gravity-gradient torque and decide when it matters."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m02.i01", "Write Euler's equations for a spacecraft with reaction wheels. Where does each term come from?", [
        "Start from dH/dt = tau in an inertial frame; H = I omega + h about the CM.",
        "Transport theorem: inertial derivative = body derivative + omega x H.",
        "I dw/dt = -omega x (I omega + h) - dh/dt + tau, I with the wheels not spinning, h relative to the body (M&C Problem 3.8, p. 120); the wheels act on the body through -dh/dt. In M&C's Eq. 3.147 split (absolute wheel momentum) the wheel momentum rate is exactly the motor torque, and the body feels its negative (Newton's third law, M&C p. 102).",
        "The omega x h term couples the stored wheel momentum to the body rate (a gyroscopic term).",
    ]),
    InterviewQuestion("m02.i02", "Which spin axes are stable for a rigid body, and what changes with energy dissipation?", [
        "Rigid: spin about the major and the minor axis is stable; the intermediate axis is unstable.",
        "Linearisation: k = Omega^2 (Is - Ij)(Is - Ik)/(Ij Ik) is negative only for the intermediate axis.",
        "With dissipation |H| is constant and T decreases; T = H^2/(2I) is minimal about the major axis.",
        "So only the major-axis spin survives (Explorer 1 was a minor-axis spinner with flexible antennas).",
    ]),
    InterviewQuestion("m02.i03", "Explain the tennis-racket (Dzhanibekov) effect.", [
        "Spin near the intermediate axis is unstable: small errors grow exponentially (M&C §3.3.3.1).",
        "The motion follows a path near the separatrix: the body makes a half-turn flip (Mardesic et al. 2020); off the separatrix the motion is periodic, so the flips repeat.",
        "Geometrically: the separatrices on the momentum sphere are two great circles through the intermediate axis (M&C p. 87).",
        "H stays constant in inertial space throughout; only the body moves.",
    ]),
    InterviewQuestion("m02.i04", "What is a polhode? How do you know which axis it circles?", [
        "The path of omega on the inertia ellipsoid, seen in the body frame (M&C p. 89).",
        "It corresponds to a path of H_B on the momentum sphere |H_B| = H, cut by the energy ellipsoid 2T = sum H_i^2/I_i (M&C Eq. 3.85).",
        "Compare H^2/(2T) with the intermediate moment: larger means it circles the major axis, smaller the minor.",
        "Equality is the separatrix.",
    ]),
    InterviewQuestion("m02.i05", "Describe torque-free motion of an axisymmetric spacecraft.", [
        "omega3 is constant; omega_perp turns about b3 at lambda = (Ia - It)/It omega3 in the body.",
        "In inertial space b3 cones about the fixed H at |H|/It (M&C: inertial nutation rate); the nutation angle is constant.",
        "tan(theta) = It omega_perp / (Ia omega3).",
        "Oblate: lambda has the sign of the spin; prolate: the opposite sign.",
    ]),
    InterviewQuestion("m02.i06", "How do you verify a rigid-body attitude simulator without flight data?", [
        "Analytic cases: axisymmetric torque-free solution, pure spin, constant torque on a sphere.",
        "Invariants: inertial H vector and T conserved torque-free; drift as a health metric.",
        "Convergence: halving dt reduces the error by 2^p (16 for RK4).",
        "Cross-check with an independent tool (e.g. the open-source Basilisk framework), and test conventions with a hand-made case.",
    ]),
    InterviewQuestion("m02.i07", "How do you choose the integration step for attitude dynamics?", [
        "Resolve the most rapidly varying part of the dynamics: tumble, nutation, controller (Vallado §8.5.1).",
        "Estimate the error: step doubling / Richardson (Fehlberg 1968), or an embedded pair such as Runge-Kutta-Fehlberg (Vallado §8.5).",
        "Global error of order p scales with dt^p: dt_new = dt (tol/err)^(1/p).",
        "With a fixed step, choose it from such a study; renormalise q after each step.",
    ]),
    InterviewQuestion("m02.i08", "Derive or state the gravity-gradient torque. When does it matter?", [
        "tau = 3 mu/R^3 n x (I n), n the unit nadir vector in body axes (M&C §3.3.6.1).",
        "Zero when n is along a principal axis; perpendicular to n; scales with inertia differences and 1/R^3.",
        "3 mu/R^3 = 3 n^2 for a circular orbit (M&C Eqs. 3.180-3.181).",
        "It gives a stable equilibrium (minor axis along nadir, major normal to the orbit; M&C Eq. 3.198) used for passive stabilisation with gravity-gradient booms.",
    ], level="deep"),
    InterviewQuestion("m02.i09", "Why is gyroscopic stiffness useful, and what does it cost?", [
        "dH/dt = tau: a disturbance torque turns a large H only slowly (rate tau/|H|, M&C Eq. 3.82).",
        "Spin stabilisation uses it to stabilise one axis; a momentum-bias wheel helps roll/yaw stability (M&C §3.3.3.1, §3.3.8).",
        "Cost: reorienting needs large torque or time; nutation dampers are often added (M&C p. 88).",
        "H moves in the direction of the torque vector, not of the force that makes it.",
    ]),
    InterviewQuestion("m02.i10", "How do you get principal axes from a CAD inertia matrix, and what can go wrong?", [
        "Eigen-decomposition of the symmetric I; moments are the eigenvalues.",
        "Rows of A_PB are the eigenvectors; fix the sign so det = +1 (right-handed).",
        "Near-equal moments: the axes are sensitive to small changes of I (eigenvector bound ~ 1/eigengap, Davis-Kahan).",
        "Check the reference point (CM versus origin) and the sign convention of the products of inertia (authors differ, M&C p. 82).",
    ]),
    InterviewQuestion("m02.i11", "Your simulator's kinetic energy grows slowly in a torque-free run. Diagnose.", [
        "Integrator error: forward Euler amplifies an oscillation (|1 + i nu dt| > 1) and adds energy; RK4 slowly loses it, and beyond its stability limit it grows.",
        "Check convergence with smaller dt: for RK4 the drift should drop at least about 16 per halving (the energy drift often faster, up to about 32); a drift that does not shrink points to a model error.",
        "Check the equations: wrong inertia frame, missing I^-1 coupling for non-diagonal I, wrong sign of omega x H.",
        "Inertial H drift (not |H|) also tests the attitude kinematics coupling.",
    ], level="deep"),
    InterviewQuestion("m02.i12", "Which conditions must a matrix satisfy to be a physical inertia matrix?", [
        "Symmetric and positive semi-definite (M&C Eq. 3.64; principal moments >= 0, p. 82).",
        "Triangle inequality on the principal moments: each is at most the sum of the other two (M&C Eq. 3.73).",
        "Equality is a flat body (plate); a zero moment is an ideal thin rod (all mass on a line).",
        "Check it on principal moments, not only on the diagonal of an arbitrary frame.",
    ]),
]


MODULE = Module(
    id="m02",
    title="Rigid-body dynamics and numerics",
    summary=("Inertia, Euler's equations, spin stability, the axisymmetric analytic solution, "
             "and how to propagate attitude dynamics numerically and check the result."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m02_tumbling_simulator.md",
    weeks=3,
    hardware="Order the drone parts (hardware/drone.md) and assemble the frame. No flying.",
    extra={"workspace": "workspace/m02_dynamics.py"},
)
