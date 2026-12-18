"""Module 7 - Control.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 7.

Conventions (as in workspace/m07_control.py):
* State feedback u = -K x; observer gain L acts on (y - C x_hat).
* Quaternions scalar-last, M&C product A(q ⊗ p) = A(q) A(p);
  error dq = q ⊗ q_ref^-1; PD law tau = -Kp sign(dq4) dq_v - Kd omega.
* Quadrotor X, body FRD, motors 1 FR (CCW), 2 RL (CCW), 3 FL (CW), 4 RR (CW).
"""

from __future__ import annotations

import numpy as np

from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _mat(A, n=3) -> str:
    rows = ["  [" + ", ".join(f"{x:+.{n}f}" for x in row) + "]" for row in np.atleast_2d(A)]
    return "\n".join(rows)


def _vec(v, n=4) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in np.atleast_1d(v)) + "]"


def _qmul(q, p):
    qv, q4, pv, p4 = q[:3], q[3], p[:3], p[3]
    return np.concatenate([q4 * pv + p4 * qv - np.cross(qv, pv), [q4 * p4 - qv @ pv]])


def _qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def _mixer(l, k):
    d = l / np.sqrt(2)
    return np.array([[1, 1, 1, 1], [-d, d, d, -d], [d, -d, d, -d], [k, k, -k, -k]], float)


_GEOM = ("Quadrotor X, body x forward, y right, z down. Motor 1 front-right (CCW seen from above),\n"
         "2 rear-left (CCW), 3 front-left (CW), 4 rear-right (CW); rotors on the diagonals at\n"
         "distance l from the centre. Each rotor: thrust T_i up, reaction yaw torque k T_i\n"
         "opposite to its spin.")


# --------------------------------------------------------------------------
# L1 - Linear systems
# --------------------------------------------------------------------------

def g_pendulum_jacobian(rng) -> Problem:
    g = 9.81
    L = float(rng.choice([0.25, 0.5, 0.8, 1.0, 1.5]))
    c = float(rng.choice([0.1, 0.2, 0.5]))
    up = bool(rng.integers(0, 2))
    th = np.pi if up else 0.0
    where = "theta = pi (upright)" if up else "theta = 0 (hanging down)"
    return Problem(
        prompt=(f"Pendulum: theta_ddot = -(g/L) sin(theta) - c theta_dot + u, g = 9.81, L = {L}, c = {c}.\n"
                f"State x = [theta, theta_dot]. Linearise about {where}, u = 0.\n"
                "Give the element A[2,1] = d(theta_ddot)/d(theta)."),
        answer=-(g / L) * np.cos(th),
        why=("A = df/dx at the equilibrium. d/dtheta of -(g/L) sin(theta) is -(g/L) cos(theta): "
             "negative (restoring) at the bottom, positive (unstable) at the top."),
    )


def g_cartpole_entry(rng) -> Problem:
    M = float(rng.choice([0.5, 1.0, 1.5, 2.0]))
    m = float(rng.choice([0.1, 0.2, 0.3, 0.5]))
    L = float(rng.choice([0.3, 0.5, 0.75, 1.0]))
    g = 9.81
    which = int(rng.integers(0, 3))
    entry, ans = [("A[3,2] = d(p_ddot)/d(theta)", -m * g / M),
                  ("A[4,2] = d(theta_ddot)/d(theta)", (M + m) * g / (M * L)),
                  ("B[4] = d(theta_ddot)/du", -1.0 / (M * L))][which]
    return Problem(
        prompt=(f"Cart-pole (cart M = {M} kg, point mass m = {m} kg on a massless rod L = {L} m, g = 9.81,\n"
                "theta from the UPWARD vertical, mass at p + L sin(theta), force u on the cart).\n"
                f"State [p, theta, p_dot, theta_dot]. Linearise about the upright equilibrium. Give {entry}."),
        answer=ans,
        why=("Linearise the two cart-pole equations of Lesson 1 (from FBS Eq. 3.9): cos = 1, "
             "sin = theta, theta_dot^2 = 0. Solve them for p_ddot and theta_ddot; A[4,2] is your m07.D1 "
             "result."),
    )


def g_eig_max_real(rng) -> Problem:
    while True:
        A = rng.integers(-5, 4, size=(2, 2)).astype(float)
        lam = np.linalg.eigvals(A)
        if abs(lam.real.max()) > 0.05:
            break
    return Problem(
        prompt=f"dx/dt = A x with\n{_mat(A, 0)}\nGive the largest real part of the eigenvalues of A.",
        answer=float(lam.real.max()),
        why=("lambda^2 - trace(A) lambda + det(A) = 0. Asymptotically stable iff every real part < 0 "
             "(for 2x2: trace < 0 and det > 0)."),
    )


def g_spectral_radius(rng) -> Problem:
    A = np.round(rng.uniform(-1.2, 1.2, (2, 2)), 2)
    return Problem(
        prompt=(f"x[k+1] = A x[k] with\n{_mat(A, 2)}\n"
                "Give the spectral radius max |lambda_i| (stable iff it is < 1)."),
        answer=float(np.abs(np.linalg.eigvals(A)).max()),
        why="Discrete time: x[k] = A^k x[0] decays iff every |lambda_i| < 1 (inside the unit circle).",
    )


def g_char_poly(rng) -> Problem:
    A = rng.integers(-6, 6, size=(2, 2)).astype(float)
    return Problem(
        prompt=(f"A =\n{_mat(A, 0)}\nThe characteristic polynomial is s^2 + a1 s + a0. Give [a1, a0]."),
        atol=1e-3,
        answer=np.array([-np.trace(A), np.linalg.det(A)]),
        why="det(sI - A) = s^2 - trace(A) s + det(A) for a 2x2 matrix.",
    )


def g_dc_gain(rng) -> Problem:
    while True:
        A = rng.integers(-5, 3, size=(2, 2)).astype(float)
        if np.all(np.linalg.eigvals(A).real < -0.2):
            break
    B = rng.integers(-2, 3, size=(2, 1)).astype(float)
    C = rng.integers(-2, 3, size=(1, 2)).astype(float)
    D = float(rng.integers(-1, 2))
    if not B.any() or not C.any():
        B[0, 0], C[0, 1] = 1.0, 1.0
    return Problem(
        prompt=(f"Stable SISO system: A =\n{_mat(A, 0)}\nB = {B.ravel().tolist()}^T, "
                f"C = {C.ravel().tolist()}, D = {D:.0f}.\nGive the DC gain G(0)."),
        atol=1e-3,
        answer=float(-(C @ np.linalg.solve(A, B))[0, 0] + D),
        why="G(s) = C (sI - A)^-1 B + D, so G(0) = -C A^-1 B + D (final value of the unit step response).",
    )


def g_overshoot(rng) -> Problem:
    zeta = float(np.round(rng.uniform(0.1, 0.85), 2))
    return Problem(
        prompt=(f"Standard 2nd-order system wn^2 / (s^2 + 2 zeta wn s + wn^2), zeta = {zeta}.\n"
                "Give the step-response overshoot in percent."),
        answer=100 * np.exp(-zeta * np.pi / np.sqrt(1 - zeta ** 2)), atol=0.05, unit="%",
        why="Evaluate your m07.D2 result (FBS §7.3) and multiply by 100. The overshoot depends only on zeta.",
    )


def g_peak_time(rng) -> Problem:
    zeta = float(np.round(rng.uniform(0.1, 0.85), 2))
    wn = float(np.round(rng.uniform(1, 20), 1))
    return Problem(
        prompt=(f"2nd-order system, zeta = {zeta}, wn = {wn} rad/s. Give the time of the first "
                "step-response peak (s)."),
        answer=np.pi / (wn * np.sqrt(1 - zeta ** 2)), unit="s",
        why="t_p = pi / w_d with the damped frequency w_d = wn sqrt(1 - zeta^2).",
    )


def g_zeta_from_overshoot(rng) -> Problem:
    os = float(rng.choice([2, 5, 10, 15, 20, 25, 30, 40]))
    lnm = np.log(os / 100)
    return Problem(
        prompt=f"A 2nd-order step response overshoots by {os:.0f} %. Give zeta.",
        answer=-lnm / np.sqrt(np.pi ** 2 + lnm ** 2),
        why="Solve your m07.D2 result (FBS §7.3) for zeta, with Mp as a fraction (not in percent).",
    )


# --------------------------------------------------------------------------
# L2 - PID and loop shaping
# --------------------------------------------------------------------------

def g_pi_zero(rng) -> Problem:
    kp = float(np.round(rng.uniform(0.5, 5), 2))
    ki = float(np.round(rng.uniform(0.1, 10), 2))
    return Problem(
        prompt=f"PI controller C(s) = kp + ki/s with kp = {kp}, ki = {ki}. Give the zero of C(s) (a real number).",
        answer=-ki / kp,
        why="C(s) = (kp s + ki)/s: zero at s = -ki/kp, pole at s = 0. Below |ki/kp| the integral term dominates.",
    )


def g_dfilter(rng) -> Problem:
    kd = float(np.round(rng.uniform(0.05, 2), 2))
    tau = float(rng.choice([0.005, 0.01, 0.02, 0.05]))
    dt = float(rng.choice([0.001, 0.002, 0.005]))
    if rng.random() < 0.5:
        return Problem(
            prompt=(f"Filtered derivative kd s/(tau s + 1), kd = {kd}, tau = {tau} s. "
                    "Give its gain magnitude at very high frequency."),
            answer=kd / tau,
            why="For s -> infinity, kd s/(tau s + 1) -> kd/tau: the filter caps the noise gain.",
        )
    return Problem(
        prompt=(f"Discretise D(s) = kd s/(tau s + 1) with backward Euler, tau = {tau} s, dt = {dt} s:\n"
                "D_k = a D_{k-1} + b (y_k - y_{k-1}) (sign aside). Give a."),
        answer=tau / (tau + dt),
        why="s -> (1 - z^-1)/dt gives (tau + dt) D_k - tau D_{k-1} = kd (y_k - y_{k-1}), so a = tau/(tau + dt).",
    )


def g_gain_margin(rng) -> Problem:
    a, b = float(rng.integers(1, 6)), float(rng.integers(1, 11))
    K = float(rng.integers(1, 40))
    if rng.random() < 0.5:
        return Problem(
            prompt=f"L(s) = {K:.0f} / (s (s + {a:.0f}) (s + {b:.0f})). Give the gain margin as a factor (not dB).",
            answer=a * b * (a + b) / K,
            why=("Phase = -90 - atan(w/a) - atan(w/b) = -180 at w^2 = ab. There |L| = K/(ab(a + b)), "
                 "so GM = ab(a + b)/K."),
        )
    return Problem(
        prompt=f"L(s) = {K:.0f} / (s (s + {a:.0f}) (s + {b:.0f})). Give the phase crossover frequency (rad/s).",
        answer=np.sqrt(a * b), unit="rad/s",
        why="atan(w/a) + atan(w/b) = 90 deg means (w/a)(w/b) = 1, so w = sqrt(ab).",
    )


def g_delay_margin(rng) -> Problem:
    pm = float(rng.integers(25, 70))
    wgc = float(np.round(rng.uniform(1, 60), 1))
    return Problem(
        prompt=(f"A loop has phase margin {pm:.0f} deg at gain crossover {wgc} rad/s. "
                "Give the largest extra pure time delay it tolerates (s)."),
        answer=np.radians(pm) / wgc, unit="s",
        why="A delay T adds phase -w T without changing |L|. Instability when w_gc T = PM (in rad).",
    )


def g_tustin_pole(rng) -> Problem:
    a = float(np.round(rng.uniform(0.5, 50), 1))
    T = float(rng.choice([0.001, 0.005, 0.01, 0.02, 0.05]))
    if rng.random() < 0.5:
        return Problem(
            prompt=f"Continuous pole s = -{a}. Map it with Tustin, T = {T} s. Give z.",
            answer=(1 - a * T / 2) / (1 + a * T / 2),
            why="Tustin replaces s by (2/T)(z - 1)/(z + 1). Solve for z (your m07.D4 result).",
        )
    return Problem(
        prompt=f"Continuous pole s = -{a}. Map it with zero-order hold, T = {T} s. Give z.",
        answer=np.exp(-a * T),
        why="ZOH discretisation maps every pole exactly: z = exp(s T).",
    )


def g_prewarp(rng) -> Problem:
    T = float(rng.choice([0.002, 0.005, 0.01, 0.02]))
    f_nyq = 1 / (2 * T)
    frac = float(rng.choice([0.2, 0.4, 0.6, 0.8]))
    wd = float(np.round(frac * np.pi / T, 1))
    return Problem(
        prompt=(f"Tustin with T = {T} s (Nyquist {f_nyq:.0f} Hz). The discrete filter has a feature at "
                f"w_d = {wd} rad/s.\nAt which continuous frequency w_c (rad/s) does the analogue prototype "
                "have that feature?"),
        answer=2 / T * np.tan(wd * T / 2), unit="rad/s",
        why="Tustin warps frequency: z = e^(j w_d T) maps to s = j (2/T) tan(w_d T / 2).",
    )


# --------------------------------------------------------------------------
# L3 - State feedback
# --------------------------------------------------------------------------

def g_ctrb_det(rng) -> Problem:
    A = rng.integers(-3, 4, size=(2, 2)).astype(float)
    B = rng.integers(-2, 3, size=(2, 1)).astype(float)
    if not B.any():
        B[1, 0] = 1.0
    W = np.hstack([B, A @ B])
    return Problem(
        prompt=(f"A =\n{_mat(A, 0)}\nB = {B.ravel().tolist()}^T. Give det of the controllability "
                "matrix [B, AB] (zero means uncontrollable)."),
        atol=1e-3,
        answer=float(np.linalg.det(W)),
        why="W_c = [B, AB, ..., A^(n-1) B]; (A, B) is controllable iff W_c has full rank.",
    )


def g_companion_K(rng) -> Problem:
    a0, a1 = float(rng.integers(-4, 5)), float(rng.integers(-3, 4))
    wn = float(rng.integers(1, 8))
    zeta = float(rng.choice([0.5, 0.6, 0.7, 0.8, 1.0]))
    return Problem(
        prompt=(f"Companion form: A =\n{_mat(np.array([[0.0, 1.0], [-a0, -a1]]), 0)}\nB = [0, 1]^T, "
                f"u = -K x. Place the poles at wn = {wn:.0f} rad/s, zeta = {zeta}.\nGive K = [k1, k2]."),
        atol=1e-3,
        answer=np.array([wn ** 2 - a0, 2 * zeta * wn - a1]),
        why=("Closed loop: s^2 + (a1 + k2) s + (a0 + k1). Match s^2 + 2 zeta wn s + wn^2."),
    )


def g_scalar_lqr(rng) -> Problem:
    a = float(rng.integers(-3, 4))
    b = float(rng.choice([0.5, 1, 2]))
    q = float(rng.choice([1, 4, 10, 100]))
    r = float(rng.choice([0.1, 1, 10]))
    K = (a + np.sqrt(a ** 2 + b ** 2 * q / r)) / b
    if rng.random() < 0.5:
        return Problem(
            prompt=(f"Scalar LQR: x' = {a:.0f} x + {b} u, cost ∫ ({q:.0f} x^2 + {r} u^2) dt. Give K (u = -K x).\n"
                    "Use your m07.D5 result."),
            answer=K,
            why=("Evaluate your m07.D5 result. It comes from the CARE (FBS §7.5, Eq. 7.33) with scalars: "
                 "take its stabilising root, then K = b P / r."),
        )
    return Problem(
        prompt=(f"Scalar LQR: x' = {a:.0f} x + {b} u, cost ∫ ({q:.0f} x^2 + {r} u^2) dt. Give the closed-loop "
                "pole.\nUse your m07.D5 result."),
        answer=-np.sqrt(a ** 2 + b ** 2 * q / r),
        why=("The pole is a - b K with K from your m07.D5 result (FBS §7.5). It is negative also for an "
             "unstable plant (a > 0)."),
    )


def g_observer_double_int(rng) -> Problem:
    p = float(rng.integers(1, 15))
    return Problem(
        prompt=(f"Double integrator x1' = x2, x2' = u, y = x1. Observer gain L = [l1, l2]^T with both "
                f"observer poles at s = -{p:.0f}.\nGive [l1, l2]."),
        answer=np.array([2 * p, p ** 2]),
        why="det(sI - A + LC) = s^2 + l1 s + l2. Match (s + p)^2 = s^2 + 2p s + p^2.",
    )


def g_separation(rng) -> Problem:
    n = int(rng.integers(2, 5))
    pc = -np.sort(rng.integers(1, 6, n).astype(float))
    po = -np.sort(rng.integers(4, 15, n).astype(float))
    return Problem(
        prompt=(f"Observer-based output feedback, n = {n} states. eig(A - BK) = {pc.tolist()}, "
                f"eig(A - LC) = {po.tolist()}.\nGive the real part of the slowest closed-loop eigenvalue."),
        answer=float(max(pc.max(), po.max())),
        why=("Separation principle: in coordinates [x; e] the loop is block-triangular, so its 2n "
             "eigenvalues are eig(A - BK) together with eig(A - LC)."),
    )


# --------------------------------------------------------------------------
# L4 - Attitude control
# --------------------------------------------------------------------------

def g_pd_zeta(rng) -> Problem:
    J = float(rng.choice([0.02, 0.05, 2.0, 10.0, 50.0]))
    Kp = float(np.round(J * rng.uniform(0.5, 20), 3))
    Kd = float(np.round(J * rng.uniform(0.5, 6), 3))
    if rng.random() < 0.5:
        return Problem(
            prompt=(f"Single axis, small errors: J = {J} kg m^2, tau = -Kp dq_v - Kd omega, Kp = {Kp}, "
                    f"Kd = {Kd}.\nGive the damping ratio zeta (your m07.D6 result)."),
            answer=Kd / np.sqrt(2 * J * Kp),
            why=("Evaluate your m07.D6 result. Remember that dq_v ≈ dtheta/2 for small errors "
                 "(M&C Eq. 6.16)."),
        )
    return Problem(
        prompt=(f"Single axis, small errors: J = {J} kg m^2, tau = -Kp dq_v - Kd omega, Kp = {Kp}, "
                f"Kd = {Kd}.\nGive the natural frequency wn (rad/s). Use the closed loop of your m07.D6 work."),
        answer=np.sqrt(Kp / (2 * J)), unit="rad/s",
        why=("Take wn from the closed-loop polynomial of your m07.D6 work. dq_v ≈ dtheta/2 for small "
             "errors (M&C Eq. 6.16)."),
    )


def g_pd_gains(rng) -> Problem:
    J = float(rng.choice([0.02, 0.05, 2.0, 10.0]))
    wn = float(np.round(rng.uniform(0.1, 10), 1))
    zeta = float(rng.choice([0.6, 0.7, 0.8, 1.0]))
    return Problem(
        prompt=(f"Single axis, small errors, tau = -Kp dq_v - Kd omega, J = {J} kg m^2.\n"
                f"Choose wn = {wn} rad/s, zeta = {zeta}. Give [Kp, Kd]."),
        answer=np.array([2 * J * wn ** 2, 2 * zeta * wn * J]),
        why=("Match the closed-loop polynomial of your m07.D6 work with J (s^2 + 2 zeta wn s + wn^2) "
             "and solve for Kp and Kd. dq_v ≈ dtheta/2 (M&C Eq. 6.16)."),
    )


def g_pd_torque_sign(rng) -> Problem:
    q_ref = np.array([0.0, 0.0, 0.0, 1.0])
    e = rng.normal(size=3)
    e /= np.linalg.norm(e)
    ang = np.radians(float(rng.integers(10, 60)))
    q = -np.r_[e * np.sin(ang / 2), np.cos(ang / 2)]
    q = np.round(q, 4)
    Kp = float(rng.choice([1.0, 2.0, 5.0]))
    dq = _qmul(q, _qinv(q_ref))
    return Problem(
        prompt=(f"q = {_vec(q)}, q_ref = [0, 0, 0, 1], omega = 0, Kp = {Kp}.\n"
                "Give tau = -Kp sign(dq4) dq_v - Kd omega (3 numbers, N m)."),
        atol=1e-3,
        answer=-Kp * np.sign(dq[3]) * dq[:3],
        why=("dq = q ⊗ q_ref^-1 = q here, with dq4 < 0: the same attitude as -q. sign(dq4) makes the torque "
             "point the short way round."),
    )


def g_hysteresis(rng) -> Problem:
    h = int(rng.choice([-1, 1]))
    delta = float(rng.choice([0.1, 0.2, 0.3]))
    dq4 = float(np.round(rng.uniform(-0.6, 0.6), 2))
    new = h if h * dq4 >= -delta else (1 if dq4 >= 0 else -1)
    return Problem(
        prompt=(f"Hysteretic sign with delta = {delta}: h_prev = {h:+d}, dq4 = {dq4}.\n"
                "Give the new h (+1 or -1)."),
        answer=float(new), atol=1e-9,
        why="Keep h while h dq4 >= -delta; switch to sign(dq4) only when h dq4 < -delta.",
    )


def g_gyro_term(rng) -> Problem:
    J = np.round(rng.uniform(0.01, 0.06, 3), 3)
    w = np.round(rng.uniform(-3, 3, 3), 1)
    return Problem(
        prompt=(f"J = diag({_vec(J, 3)}) kg m^2, omega = {_vec(w, 1)} rad/s.\n"
                "Give the gyroscopic term omega x (J omega) (N m)."),
        answer=np.cross(w, J * w), atol=1e-4,
        why=("Euler: J omega' = -omega x (J omega) + tau. Adding omega x (J omega) to tau cancels it; "
             "it vanishes for rotation about one principal axis."),
    )


def g_torque_saturation(rng) -> Problem:
    tau = np.round(rng.uniform(-1, 1, 3), 2)
    tmax = float(np.round(np.linalg.norm(tau) * rng.uniform(0.3, 0.8), 2))
    return Problem(
        prompt=(f"Commanded tau = {_vec(tau, 2)} N m, limit |tau| <= {tmax} N m (2-norm).\n"
                "Give the torque after direction-preserving saturation."),
        atol=1e-3,
        answer=tau * tmax / np.linalg.norm(tau),
        why="Scale the whole vector by tau_max/|tau|; per-axis clipping can turn the torque direction.",
    )


# --------------------------------------------------------------------------
# L5 - Cascaded loops and allocation
# --------------------------------------------------------------------------

def g_cascade_zeta(rng) -> Problem:
    wi = float(rng.integers(10, 80))
    if rng.random() < 0.5:
        k = float(np.round(wi * rng.uniform(0.1, 0.5), 1))
        return Problem(
            prompt=(f"Inner rate loop modelled as T_in = wi/(s + wi), wi = {wi:.0f} rad/s; outer loop "
                    f"omega_cmd = k (theta_ref - theta), k = {k}.\nGive the damping ratio of the attitude loop "
                    "(your m07.D8 result)."),
            answer=np.sqrt(wi / (4 * k)),
            why=("Evaluate your m07.D8 result. The outer loop sees T_in followed by an integrator "
                 "(FBS §1.5), so the attitude loop is second order."),
        )
    zeta = float(rng.choice([0.6, 0.7, 0.8, 1.0]))
    return Problem(
        prompt=(f"Inner rate loop modelled as T_in = wi/(s + wi), wi = {wi:.0f} rad/s. Choose the outer gain "
                f"k (omega_cmd = k theta_err) for zeta = {zeta}. Give k (1/s). Use your m07.D8 result."),
        answer=wi / (4 * zeta ** 2), unit="1/s",
        why=("Solve your m07.D8 result for k. The more damping you want, the smaller k must be "
             "compared with wi."),
    )


def g_hover(rng) -> Problem:
    m = float(np.round(rng.uniform(0.3, 1.5), 2))
    return Problem(
        prompt=f"A quadrotor of mass {m} kg hovers level (g = 9.81). Give the thrust of each motor (N).",
        answer=m * 9.81 / 4, unit="N",
        why="Hover: total thrust = m g, zero torque, so all four motors carry m g / 4.",
    )


def g_mixer_motor(rng) -> Problem:
    l = float(rng.choice([0.1, 0.125, 0.15, 0.2]))
    k = float(rng.choice([0.01, 0.015, 0.02]))
    T = float(np.round(rng.uniform(6, 14), 1))
    tau = np.round(rng.normal(size=3) * [0.15, 0.15, 0.03], 3)
    i = int(rng.integers(0, 4))
    th = np.linalg.solve(_mixer(l, k), np.r_[T, tau])
    return Problem(
        prompt=(f"{_GEOM}\nl = {l} m, k = {k} m. Command T = {T} N, tau = {_vec(tau, 3)} N m.\n"
                f"Give the thrust of motor {i + 1} (N)."),
        answer=th[i], unit="N",
        why=("tau_x = sum(-y_i T_i), tau_y = sum(x_i T_i) with |x_i| = |y_i| = l/sqrt(2); tau_z = k (T1 + T2 - T3 - T4). "
             "Invert the 4x4 mixer."),
    )


def g_yaw_scale(rng) -> Problem:
    l, k, tmin, tmax = 0.125, 0.016, 0.5, 5.0
    M = _mixer(l, k)
    while True:
        T = float(np.round(rng.uniform(8, 16), 1))
        tau = np.round(np.r_[rng.normal(size=2) * 0.12, rng.choice([-1, 1]) * rng.uniform(0.05, 0.2)], 3)
        base = np.linalg.solve(M, np.r_[T, tau[0], tau[1], 0.0])
        full = np.linalg.solve(M, np.r_[T, tau])
        if base.min() >= tmin and base.max() <= tmax and (full.min() < tmin or full.max() > tmax):
            break
    dirn = np.linalg.solve(M, np.r_[0, 0, 0, tau[2]])
    a = 1.0
    for b, dv in zip(base, dirn):
        if dv > 0:
            a = min(a, (tmax - b) / dv)
        elif dv < 0:
            a = min(a, (tmin - b) / dv)
    return Problem(
        prompt=(f"{_GEOM}\nl = {l} m, k = {k} m, motor limits [{tmin}, {tmax}] N.\n"
                f"Command T = {T} N, tau = {_vec(tau, 3)} N m. Yaw does not fit; T, tau_x, tau_y do.\n"
                "Give the largest factor alpha in [0, 1] for tau_z."),
        answer=a, atol=2e-3,
        why=("Each motor is linear in alpha: T_i = base_i + alpha d_i with d_i = ±tau_z/(4k). "
             "alpha = min over motors of the distance to the limit divided by |d_i|."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m07.linearization", "Linearisation about an equilibrium", [g_pendulum_jacobian, g_cartpole_entry]),
    Concept("m07.stability", "Eigenvalues and stability", [g_eig_max_real, g_spectral_radius]),
    Concept("m07.transfer-function", "Transfer function from state space", [g_char_poly, g_dc_gain]),
    Concept("m07.step-response", "Second-order step response", [g_overshoot, g_peak_time, g_zeta_from_overshoot]),
    Concept("m07.pid", "PID structure and derivative filter", [g_pi_zero, g_dfilter]),
    Concept("m07.margins", "Gain, phase and delay margins", [g_gain_margin, g_delay_margin]),
    Concept("m07.discretization", "Discretisation (ZOH, Tustin)", [g_tustin_pole, g_prewarp]),
    Concept("m07.controllability", "Controllability", [g_ctrb_det]),
    Concept("m07.pole-placement", "Pole placement and observers", [g_companion_K, g_observer_double_int]),
    Concept("m07.lqr", "LQR", [g_scalar_lqr]),
    Concept("m07.separation", "Separation principle", [g_separation]),
    Concept("m07.attitude-pd", "Quaternion PD gains", [g_pd_zeta, g_pd_gains]),
    Concept("m07.unwinding", "Unwinding and hysteresis", [g_pd_torque_sign, g_hysteresis]),
    Concept("m07.torque-terms", "Gyroscopic term and torque saturation", [g_gyro_term, g_torque_saturation]),
    Concept("m07.cascade", "Cascaded rate/attitude loops", [g_cascade_zeta]),
    Concept("m07.mixer", "Quadrotor mixer", [g_hover, g_mixer_motor]),
    Concept("m07.allocation", "Saturation-aware allocation", [g_yaw_scale]),
]}


# --------------------------------------------------------------------------
# Derivations
# --------------------------------------------------------------------------

def _s_cartpole(rng):
    return {"M": rng.uniform(0.3, 3), "m": rng.uniform(0.05, 1), "L": rng.uniform(0.2, 2), "g": rng.uniform(1, 10)}


def _s_zeta(rng):
    return {"zeta": rng.uniform(0.05, 0.95)}


def _s_wn_zeta(rng):
    return {"wn": rng.uniform(0.1, 20), "zeta": rng.uniform(0.05, 1.5)}


def _s_tustin(rng):
    return {"a": rng.uniform(-10, 50), "T": rng.uniform(0.001, 0.1)}


def _s_lqr(rng):
    return {"a": rng.uniform(-3, 3), "b": rng.uniform(0.2, 3), "q": rng.uniform(0.1, 10), "r": rng.uniform(0.1, 10)}


def _s_pd(rng):
    return {"J": rng.uniform(0.01, 50), "Kp": rng.uniform(0.01, 50), "Kd": rng.uniform(0.01, 50)}


def _s_mixer(rng):
    return {"T": rng.uniform(2, 20), "tx": rng.uniform(-0.5, 0.5), "ty": rng.uniform(-0.5, 0.5),
            "tz": rng.uniform(-0.1, 0.1), "l": rng.uniform(0.05, 0.3), "k": rng.uniform(0.005, 0.03)}


def _s_cascade(rng):
    return {"wi": rng.uniform(5, 100), "k": rng.uniform(0.5, 50)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m07.D1", "m07.L1",
        "Linearise the cart-pole (point mass m on a massless rod L, cart mass M, theta from upright) about "
        "the upright equilibrium. Give A[4,2] = d(theta_ddot)/d(theta).",
        ["M", "m", "L", "g"], "(M + m)*g/(M*L)", _s_cartpole),
    Derivation(
        "m07.D2", "m07.L1",
        "Step response of wn^2/(s^2 + 2 zeta wn s + wn^2), 0 < zeta < 1. Give the overshoot as a fraction "
        "(peak/final - 1) as a function of zeta.",
        ["zeta"], "exp(-pi*zeta/sqrt(1 - zeta**2))", _s_zeta),
    Derivation(
        "m07.D3", "m07.L2",
        "L(s) = wn^2 / (s (s + 2 zeta wn)). Give the gain crossover frequency w_gc (|L(j w_gc)| = 1).",
        ["wn", "zeta"], "wn*sqrt(sqrt(1 + 4*zeta**4) - 2*zeta**2)", _s_wn_zeta),
    Derivation(
        "m07.D4", "m07.L2",
        "Discretise the pole s = -a with Tustin (sample time T). Give the discrete pole z.",
        ["a", "T"], "(2 - a*T)/(2 + a*T)", _s_tustin),
    Derivation(
        "m07.D5", "m07.L3",
        "Scalar LQR: dx/dt = a x + b u (b > 0), cost ∫ (q x^2 + r u^2) dt, u = -K x. Give K.",
        ["a", "b", "q", "r"], "(a + sqrt(a**2 + b**2*q/r))/b", _s_lqr),
    Derivation(
        "m07.D6", "m07.L4",
        "One axis, inertia J, small errors, tau = -Kp dq_v - Kd omega with dq the error quaternion. "
        "Give the closed-loop damping ratio zeta.",
        ["J", "Kp", "Kd"], "Kd/sqrt(2*J*Kp)", _s_pd),
    Derivation(
        "m07.D7", "m07.L5",
        "Invert the quadrotor X mixer of the workspace (motor 1 front-right, CCW). Give the thrust T1 of motor "
        "1 in terms of T, tx, ty, tz, arm length l and yaw coefficient k.",
        ["T", "tx", "ty", "tz", "l", "k"], "T/4 + sqrt(2)*(ty - tx)/(4*l) + tz/(4*k)", _s_mixer),
    Derivation(
        "m07.D8", "m07.L5",
        "Model the closed inner rate loop as wi/(s + wi) and close the outer loop with omega_cmd = k theta_err. "
        "Give the damping ratio of the attitude loop.",
        ["wi", "k"], "sqrt(wi/(4*k))", _s_cascade),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m07.L1", "Linear systems",
        "notebooks/m07/L1_linear_systems.ipynb", "graders/m07/test_l1_linear.py",
        ["m07.linearization", "m07.stability", "m07.transfer-function", "m07.step-response"],
        ["Linearise a nonlinear model about an equilibrium, analytically and by finite differences.",
         "Decide stability from eigenvalues, in continuous and discrete time.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Compute a transfer function from state space and read step-response metrics."]),
    Lesson(
        "m07.L2", "PID and loop shaping",
        "notebooks/m07/L2_pid_loop_shaping.ipynb", "graders/m07/test_l2_pid_loops.py",
        ["m07.pid", "m07.margins", "m07.discretization"],
        ["Implement a discrete PID with derivative filter and anti-windup.",
         "Compute gain margin, phase margin, crossover frequencies and the sensitivity peak.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Discretise a controller with ZOH and Tustin and state what each preserves."]),
    Lesson(
        "m07.L3", "State feedback",
        "notebooks/m07/L3_state_feedback.ipynb", "graders/m07/test_l3_state_feedback.py",
        ["m07.controllability", "m07.pole-placement", "m07.lqr", "m07.separation"],
        ["Test controllability and place poles with Ackermann's formula.",
         "Design an LQR from the Riccati equation and add integral action.",
         "Build an observer-based output feedback and use the separation principle."]),
    Lesson(
        "m07.L4", "Attitude control",
        "notebooks/m07/L4_attitude_control.ipynb", "graders/m07/test_l4_attitude_control.py",
        ["m07.attitude-pd", "m07.unwinding", "m07.torque-terms"],
        ["Write the quaternion PD law with the M&C convention and choose its gains.",
         "Explain unwinding and prevent it with sign(dq4) and hysteresis.",
         "Simulate the closed loop with a rigid body, gyroscopic compensation and torque limits."]),
    Lesson(
        "m07.L5", "Cascaded loops and allocation",
        "notebooks/m07/L5_cascade_allocation.ipynb", "graders/m07/test_l5_cascade_allocation.py",
        ["m07.cascade", "m07.mixer", "m07.allocation"],
        ["Design an inner rate loop and an outer attitude loop with bandwidth separation.",
         "Derive the quadrotor X mixer from the geometry.",
         "Allocate thrust and torque under motor limits with roll/pitch before yaw."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m07.i01", "Why do attitude controllers use an inner rate loop and an outer attitude loop?", [
        "The rate loop sees the fast dynamics (inertia, actuator lag) and rejects torque disturbances early.",
        "The outer loop then sees an almost ideal rate actuator: simple design, about first-order behaviour.",
        "Bandwidth separation: the inner loop must be fast relative to the outer one (FBS 12.6 uses a factor 10), else they interact.",
        "Each loop can be tuned and tested on its own (rate mode first on a test stand); rate limits are easy to add.",
    ]),
    InterviewQuestion("m07.i02", "Define gain margin and phase margin. Why is one of them not enough?", [
        "GM: factor by which the loop gain can grow at the phase crossover (phase -180 deg) before instability.",
        "PM: extra phase lag tolerated at the gain crossover (|L| = 1); with one gain crossover, PM (in rad)/w_gc is the delay margin (FBS p. 10-17).",
        "Both can be good while the Nyquist curve still passes close to -1: check the sensitivity peak Ms.",
        "1/Ms is the shortest distance from L(jw) to -1; FBS calls s_m = 0.5-0.8 (Ms about 1.25-2) reasonable.",
    ]),
    InterviewQuestion("m07.i03", "What is integrator windup and how do you prevent it?", [
        "During actuator saturation the integrator keeps integrating an error the actuator cannot remove.",
        "Result: large overshoot and slow recovery after the saturation ends.",
        "Fixes: back-calculation (feed u_sat - u into the integrator with gain k_aw), clamping / conditional integration.",
        "Also: limit the integrator state, and keep the controller aware of the actual actuator output (actuator model).",
    ]),
    InterviewQuestion("m07.i04", "How do you implement the derivative term of a PID in flight software?", [
        "Pure derivative amplifies noise without limit: add a low-pass, kd s/(tau s + 1), high-frequency gain kd/tau.",
        "Act on the measurement (-y), not on the error, to avoid the derivative kick at setpoint steps.",
        "On a vehicle, use the gyro rate directly as the derivative of attitude when available.",
        "Discretise consistently (e.g. backward Euler or Tustin) and check the phase loss at crossover.",
    ]),
    InterviewQuestion("m07.i05", "LQR versus pole placement: when do you use which, and how do you pick Q and R?", [
        "Pole placement fixes the eigenvalues but not the size of the inputs or the robustness; K is unique for one input.",
        "LQR trades state error against control effort; result always stabilising if (A,B) stabilisable, (Q,A) detectable.",
        "Start with Bryson's rule: Q_ii = 1/x_i,max^2, R_jj = 1/u_j,max^2, then adjust the weights.",
        "SISO LQR with full state feedback: gain margin from 1/2 to inf, phase margin >= 60 deg (per channel needs diagonal R).",
    ]),
    InterviewQuestion("m07.i06", "What is the separation principle, and what does it NOT guarantee?", [
        "For a linear plant, controller (A - BK) and observer (A - LC) eigenvalues are designed independently.",
        "The closed loop of order 2n has exactly the union of both sets.",
        "It does not guarantee robustness: LQG has no guaranteed margins (Doyle 1978).",
        "So check the margins of the combined loop at the plant input.",
    ], level="deep"),
    InterviewQuestion("m07.i07", "Explain unwinding in quaternion attitude control and how to avoid it.", [
        "q and -q are the same attitude; a law -Kp dq_v without the sign treats them as different equilibria.",
        "With dq4 < 0 the body rotates the long way (up to 360 deg) before it stops.",
        "Fix: tau = -Kp sign(dq4) dq_v - Kd omega, i.e. always take the short rotation.",
        "Near 180 deg sign(dq4) chatters under noise; hysteresis (switch only when h dq4 < -delta) makes it robust.",
    ]),
    InterviewQuestion("m07.i08", "When should a spacecraft or drone attitude controller compensate the gyroscopic term?", [
        "Euler: J omega' = -omega x (J omega) + tau; the term is quadratic in the rate.",
        "It does no work, so the regulation PD law converges without it; it is zero for rotation about one principal axis.",
        "It grows with the square of the rate: for fast motion or tracking, add omega x (J omega) (+ wheel terms) as feedforward.",
        "Needs a good inertia estimate; a wrong J turns the cancellation into a disturbance.",
    ]),
    InterviewQuestion("m07.i09", "How do you handle actuator saturation in a 3-axis attitude controller?", [
        "Per-axis clipping can change the torque direction.",
        "Scale the whole torque vector (direction preserving) or limit the commanded rate in a cascade.",
        "Anti-windup for any integrators; verify large-angle slews in nonlinear simulation, not only linear margins.",
        "Or plan the slew so that the feedback does not saturate.",
    ]),
    InterviewQuestion("m07.i10", "Describe the quadrotor mixer and what happens when a motor saturates.", [
        "Linear map from motor thrusts to [T, tau_x, tau_y, tau_z]; roll/pitch from moment arms, yaw from rotor drag torque.",
        "Yaw authority is small (k_yaw << arm length); PX4 gives yaw a lower priority for this reason (MC_YAW_WEIGHT).",
        "Priority: keep roll/pitch (they set the thrust direction), give up yaw, then scale roll/pitch or shift thrust.",
        "Shifting the collective thrust makes room for roll/pitch at the cost of the commanded thrust (PX4 'Airmode').",
    ]),
    InterviewQuestion("m07.i11", "You must implement a continuous controller at a fixed sample rate. What do you watch?", [
        "The zero-order hold adds phase lag that falls as the sample rate rises; add computation and sensor delays too.",
        "ZOH maps poles exactly (z = e^(sT)) for the plant; Tustin preserves stability and warps frequency (pre-warp if needed).",
        "Check the margins of the discrete loop, and use anti-aliasing filters on measurements.",
    ]),
    InterviewQuestion("m07.i12", "Your linear design looks good. How do you convince yourself it works on the real nonlinear vehicle?", [
        "Linearisation holds near the equilibrium only: check the operating envelope (angles, rates, saturation).",
        "Nonlinear simulation with actuator limits, delays, sensor noise and parameter errors.",
        "Vary the uncertain parameters (inertia, motor constants, delays) and recheck the margins.",
        "Then test on hardware (e.g. this module's test stand) and compare logged step responses with the model.",
    ]),
]


MODULE = Module(
    id="m07",
    title="Control",
    summary=("Linear systems, PID and loop shaping, state feedback (LQR, observers), quaternion attitude "
             "control and cascaded loops with thrust allocation for a quadrotor."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m07_cascaded_attitude_controller.md",
    weeks=4,
    hardware="labs/m07_attitude_test_stand.md",
    extra={"workspace": "workspace/m07_control.py"},
)
