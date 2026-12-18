"""Module 6 - Estimation II: EKF, MEKF and UKF for navigation.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 6.

Conventions (Markley & Crassidis, as in Module 1):
* A = A_BN passive, r_B = A r_N. Quaternions scalar-last, A(q ⊗ p) = A(q) A(p).
* Attitude error dq = q_true ⊗ q_est^-1 ≈ [dtheta/2; 1], dtheta in body axes.
* Gyro (Farrenkopf): omega_meas = omega + beta + eta_v, d(beta)/dt = eta_u;
  sigma_v (ARW) in rad/s^(1/2), sigma_u (RRW) in rad/s^(3/2).
* Range/bearing example: bearing = atan2(dy, dx) from the +x axis.
* Drone frames: N = NED, B = FRD. g_N = [0, 0, +g].
"""

from __future__ import annotations

import numpy as np

from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)

D2R = np.pi / 180.0
G0 = 9.81


def _r(x, n=3):
    return np.round(np.asarray(x, dtype=float), n)


def _vec(v, n=3) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in np.atleast_1d(v)) + "]"


def _mat(A, n=3) -> str:
    return "\n".join("  [" + ", ".join(f"{x:+.{n}f}" for x in row) + "]" for row in A)


def _skew(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


# --------------------------------------------------------------------------
# L1 - EKF
# --------------------------------------------------------------------------

def _rb_geometry(rng):
    s = rng.integers(-50, 51, 2).astype(float)
    while True:
        p = rng.integers(-150, 151, 2).astype(float)
        d = p - s
        if 20 <= np.hypot(*d) <= 200 and min(abs(d)) >= 5:
            return s, p, d


def g_range_row(rng) -> Problem:
    s, p, d = _rb_geometry(rng)
    r = np.hypot(*d)
    return Problem(
        prompt=(f"Sensor at s = {_vec(s, 0)} m, target at p = {_vec(p, 0)} m.\n"
                "Give [d(range)/d(px), d(range)/d(py)] (2 numbers, m/m)."),
        atol=1e-3,
        answer=d / r,
        why="range = |p - s|, so its gradient is the unit line-of-sight vector (p - s) / range.",
    )


def g_bearing_row(rng) -> Problem:
    s, p, d = _rb_geometry(rng)
    r2 = d @ d
    return Problem(
        prompt=(f"Sensor at s = {_vec(s, 0)} m, target at p = {_vec(p, 0)} m. "
                "Bearing = atan2(dy, dx).\n"
                "Give [d(bearing)/d(px), d(bearing)/d(py)] in mrad per m (2 numbers)."),
        atol=1e-3,
        answer=1000 * np.array([-d[1], d[0]]) / r2,
        why=("d(atan2(dy, dx)) = (dx d(dy) - dy d(dx)) / (dx^2 + dy^2): the gradient is "
             "perpendicular to the line of sight with magnitude 1 / range."),
    )


def g_scalar_update(rng) -> Problem:
    sp_, sm = float(rng.integers(2, 30)), float(rng.integers(1, 30))
    xp, z = float(rng.integers(-50, 50)), float(rng.integers(-50, 50))
    k = sp_ ** 2 / (sp_ ** 2 + sm ** 2)
    ask = int(rng.integers(0, 2))
    ans = [xp + k * (z - xp), np.sqrt((1 - k) * sp_ ** 2)][ask]
    what = ["the updated estimate", "the updated standard deviation"][ask]
    return Problem(
        prompt=(f"Scalar state, prior x = {xp:.0f}, prior std {sp_:.0f}. Direct measurement "
                f"(H = 1) z = {z:.0f} with noise std {sm:.0f}.\nGive {what}."),
        answer=ans, atol=5e-3,
        why=("K = P H / (H P H + R); x+ = x + K (z - H x); P+ = (1 - K H) P. "
             "The posterior variance is smaller than both prior and measurement variance."),
    )


def g_bearing_innovation(rng) -> Problem:
    zb = float(rng.integers(170, 180)) * float(rng.choice([-1, 1]))
    pb = -float(rng.integers(170, 180)) * np.sign(zb)
    nu = (zb - pb + 180.0) % 360.0 - 180.0
    return Problem(
        prompt=(f"Measured bearing {zb:.0f} deg, predicted bearing {pb:.0f} deg.\n"
                "Give the bearing innovation in deg, wrapped to [-180, 180)."),
        answer=nu, atol=1e-6, unit="deg",
        why=("Angle innovations must be wrapped: nu = wrap(z - h(x)). Without wrapping the "
             "filter sees an error of almost 360 deg and diverges."),
    )


def g_polar_mean_bias(rng) -> Problem:
    r = float(rng.integers(1, 11)) * 100.0
    sd = float(rng.integers(5, 31))
    s = sd * D2R
    return Problem(
        prompt=(f"A target is at exact range r = {r:.0f} m. Its bearing theta ~ N(0, ({sd:.0f} "
                "deg)^2).\nx = r cos(theta). Give the TRUE mean of x minus the linearised mean "
                "(m)."),
        answer=r * (np.exp(-s ** 2 / 2) - 1), atol=0.05, rtol=2e-3, unit="m",
        why=("For theta ~ N(0, s^2): E[cos theta] = exp(-s^2/2). Linearisation at the mean "
             "gives x = r. The true mean lies closer to the sensor: a bias that a first-order "
             "EKF cannot see."),
    )


def g_polar_y_std(rng) -> Problem:
    r = float(rng.integers(1, 11)) * 100.0
    sd = float(rng.integers(10, 61))
    s = sd * D2R
    ask = int(rng.integers(0, 2))
    ans = [r * np.sqrt((1 - np.exp(-2 * s ** 2)) / 2), r * s][ask]
    what = ["TRUE standard deviation", "LINEARISED standard deviation"][ask]
    return Problem(
        prompt=(f"Exact range r = {r:.0f} m, bearing theta ~ N(0, ({sd:.0f} deg)^2), "
                f"y = r sin(theta).\nGive the {what} of y (m)."),
        answer=ans, atol=0.05, rtol=2e-3, unit="m",
        why=("Linearised: std(y) = r s. True: E[sin^2] = (1 - exp(-2 s^2)) / 2 and E[sin] = 0, "
             "so std(y) = r sqrt((1 - exp(-2 s^2)) / 2). The linearised value is too large "
             "for large s."),
    )


def g_cv_q(rng) -> Problem:
    q = float(rng.choice([0.01, 0.05, 0.1, 0.5, 1.0, 2.0]))
    dt = float(rng.choice([0.1, 0.2, 0.5, 1.0, 2.0]))
    i, name, val = [(0, "Q[px, px]", q * dt ** 3 / 3), (1, "Q[px, vx]", q * dt ** 2 / 2),
                    (2, "Q[vx, vx]", q * dt)][int(rng.integers(0, 3))]
    return Problem(
        prompt=(f"Nearly-constant-velocity model, white acceleration with PSD q = {q} m^2/s^3, "
                f"dt = {dt} s.\nGive the exact discrete process noise element {name}."),
        answer=val, atol=1e-6, rtol=2e-3,
        why=("Q = integral_0^dt Phi(s) G q G^T Phi(s)^T ds per axis (M&C Eq. 6.84), with "
             "Phi(s) = [[1, s], [0, 1]] and G = [0, 1]^T. Q[px, px] is your D2 result; the "
             "other elements come from the same integral."),
    )


# --------------------------------------------------------------------------
# L2 - sensors
# --------------------------------------------------------------------------

def g_arw_convert(rng) -> Problem:
    arw = float(rng.choice([0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0, 3.0]))
    return Problem(
        prompt=(f"Datasheet: angle random walk {arw} deg/sqrt(h).\n"
                "Give sigma_v in micro-rad/sqrt(s)."),
        answer=arw * D2R / 60 * 1e6, unit="urad/sqrt(s)",
        why="1 deg/sqrt(h) = (pi/180) rad / sqrt(3600 s) = (pi/180)/60 rad/sqrt(s).",
    )


def g_sample_std(rng) -> Problem:
    sv = float(rng.integers(20, 300))
    f = float(rng.choice([100, 200, 500, 1000, 2000, 8000]))
    return Problem(
        prompt=(f"Gyro ARW sigma_v = {sv:.0f} urad/sqrt(s), sampled at {f:.0f} Hz.\n"
                "Give the standard deviation of the white noise in one sample (urad/s)."),
        answer=sv * np.sqrt(f), unit="urad/s",
        why=("A sample averages white noise over dt: variance sigma_v^2 / dt, so the std "
             "is sigma_v / sqrt(dt) = sigma_v sqrt(f). Faster sampling = noisier samples."),
    )


def g_angle_rw(rng) -> Problem:
    arw = float(rng.choice([0.1, 0.2, 0.3, 0.5, 1.0]))
    t = float(rng.choice([0.25, 1.0, 4.0, 9.0]))
    return Problem(
        prompt=(f"ARW {arw} deg/sqrt(h). You integrate the (bias-free) gyro for {t:g} h.\n"
                "Give the 1-sigma angle error (deg)."),
        answer=arw * np.sqrt(t), unit="deg",
        why="Integrated white rate noise is a random walk in angle: std = ARW sqrt(t).",
    )


def g_allan_white_read(rng) -> Problem:
    tau = float(rng.choice([0.1, 0.5, 2.0, 4.0, 10.0]))
    s = float(rng.integers(10, 500))
    return Problem(
        prompt=(f"On the -1/2 slope of an Allan deviation plot you read sigma({tau:g} s) = "
                f"{s:.0f} urad/s.\nGive the ARW coefficient N in urad/sqrt(s)."),
        answer=s * np.sqrt(tau), unit="urad/sqrt(s)",
        why=("On the -1/2 slope, sigma^2(tau) follows your D3 result: solve it for N. "
             "N is the value of sigma at tau = 1 s (Wheeler et al. 2022, §II)."),
    )


def g_allan_rrw_read(rng) -> Problem:
    tau = float(rng.choice([30.0, 100.0, 300.0, 1000.0]))
    s = float(rng.integers(5, 200))
    return Problem(
        prompt=(f"On the +1/2 slope of an Allan deviation plot you read sigma({tau:g} s) = "
                f"{s:.0f} urad/s.\nGive the RRW coefficient K in urad/s^(3/2)."),
        answer=s * np.sqrt(3 / tau), unit="urad/s^1.5",
        why=("On the +1/2 slope, sigma^2(tau) follows your D4 result: solve it for K "
             "(Wheeler et al. 2022, §II)."),
    )


def g_accel_reading(rng) -> Problem:
    roll, pitch = float(rng.integers(-60, 61)), float(rng.integers(-60, 61))
    ph, th = roll * D2R, pitch * D2R
    f = G0 * np.array([np.sin(th), -np.sin(ph) * np.cos(th), -np.cos(ph) * np.cos(th)])
    return Problem(
        prompt=(f"Drone at rest, NED / FRD frames, g = {G0} m/s^2. 3-2-1 Euler angles: yaw any, "
                f"pitch {pitch:.0f} deg, roll {roll:.0f} deg.\n"
                "Give the accelerometer reading f_B (3 numbers, m/s^2)."),
        answer=f, atol=5e-3,
        why=("f_B = A_BN (a_N - g_N) with a_N = 0 and g_N = [0, 0, g]: f_B = -g times the third "
             "column of A, = g [sin(theta), -sin(phi) cos(theta), -cos(phi) cos(theta)]. "
             "Yaw does not appear: gravity says nothing about heading."),
    )


def g_accel_tilt(rng) -> Problem:
    roll, pitch = rng.uniform(-70, 70), rng.uniform(-70, 70)
    ph, th = roll * D2R, pitch * D2R
    f = _r(G0 * np.array([np.sin(th), -np.sin(ph) * np.cos(th), -np.cos(ph) * np.cos(th)]), 3)
    ask = int(rng.integers(0, 2))
    ans = [np.degrees(np.arctan2(-f[1], -f[2])),
           np.degrees(np.arctan2(f[0], np.hypot(f[1], f[2])))][ask]
    return Problem(
        prompt=(f"Accelerometer at rest (FRD body, NED reference): f_B = {_vec(f)} m/s^2.\n"
                f"Give the {['roll', 'pitch'][ask]} angle (3-2-1 Euler, deg)."),
        answer=ans, atol=0.02, unit="deg",
        why=("At rest f_B = g [sin(theta), -sin(phi) cos(theta), -cos(phi) cos(theta)]: "
             "roll = atan2(-f2, -f3), pitch = atan2(f1, sqrt(f2^2 + f3^2))."),
    )


# --------------------------------------------------------------------------
# L3 - Wahba
# --------------------------------------------------------------------------

def g_K_parts(rng) -> Problem:
    B = _r(rng.uniform(-1, 1, (3, 3)), 2)
    ask = int(rng.integers(0, 2))
    z = np.array([B[1, 2] - B[2, 1], B[2, 0] - B[0, 2], B[0, 1] - B[1, 0]])
    return Problem(
        prompt=(f"Attitude profile matrix B = sum w_i b_i r_i^T:\n{_mat(B, 2)}\n"
                + ["Give the vector z of Davenport's K (3 numbers; scalar-last, M&C).",
                   "Give K44, the bottom-right element of K (scalar-last)."][ask]),
        atol=1e-3,
        answer=[z, np.trace(B)][ask],
        why=("K = [[B + B^T - tr(B) I, z], [z^T, tr(B)]], z = [B23 - B32, B31 - B13, B12 - B21] "
             "(scalar-last, M&C convention). Then q^T K q = tr(A(q) B^T)."),
    )


def g_wahba_loss(rng) -> Problem:
    w = _r(rng.uniform(0.1, 1.0, int(rng.integers(2, 5))), 2)
    lam = float(np.round(w.sum() - rng.uniform(1e-4, 5e-3), 5))
    return Problem(
        prompt=(f"Unit-vector measurements with weights w = {_vec(w, 2)}.\n"
                f"The largest eigenvalue of K is {lam:.5f}. Give the minimum Wahba loss "
                "L = 1/2 sum w_i |b_i - A r_i|^2."),
        answer=w.sum() - lam, atol=1e-6, rtol=2e-3,
        why=("For unit vectors L(A) = sum w_i - tr(A B^T) = sum w_i - q^T K q, and the "
             "optimum makes q^T K q = lambda_max. No noise: lambda_max = sum w_i."),
    )


def g_two_vectors(rng) -> Problem:
    s1, s2 = float(rng.integers(2, 60)), float(rng.integers(2, 60))
    i, j = rng.choice(3, 2, replace=False)
    k = 3 - i - j
    about = int(rng.integers(0, 3))
    axis = [i, j, k][about]
    ans = [s2, s1, s1 * s2 / np.hypot(s1, s2)][about]
    names = ["b1", "b2", "the axis perpendicular to both"]
    return Problem(
        prompt=(f"Two unit-vector measurements in body axes: b1 = body axis {i + 1} "
                f"(noise {s1:.0f} arcsec), b2 = body axis {j + 1} (noise {s2:.0f} arcsec).\n"
                f"Give the 1-sigma attitude error about {names[about]} "
                f"(body axis {axis + 1}), in arcsec."),
        answer=ans, unit="arcsec",
        why=("P = [sum sigma_i^-2 (I - b_i b_i^T)]^-1. A vector says nothing about rotation "
             "about itself: the error about b1 is set by b2 alone, and vice versa. About the "
             "third axis both help: use your m06.D5 result."),
    )


# --------------------------------------------------------------------------
# L4 - MEKF
# --------------------------------------------------------------------------

def g_1axis_prop(rng) -> Problem:
    pt, pb = float(rng.integers(1, 20)), float(rng.integers(1, 10)) / 10
    ptb = float(rng.integers(-5, 6)) / 10
    dt = float(rng.choice([0.1, 0.5, 1.0, 2.0]))
    sv, su = float(rng.integers(1, 10)) / 10, float(rng.integers(1, 10)) / 100
    ans = pt - 2 * dt * ptb + dt ** 2 * pb + sv ** 2 * dt + su ** 2 * dt ** 3 / 3
    return Problem(
        prompt=(f"One-axis MEKF, error state [dtheta, dbeta], units mrad and mrad/s.\n"
                f"P_theta = {pt:g}, P_beta = {pb:g}, P_theta_beta = {ptb:g}; dt = {dt:g} s; "
                f"sigma_v = {sv:g} mrad/s^0.5, sigma_u = {su:g} mrad/s^1.5.\n"
                "Give P_theta after propagation (mrad^2), exact discretisation."),
        answer=ans, atol=1e-4,
        why=("d(dtheta)/dt = -dbeta - eta_v, so Phi = [[1, -dt], [0, 1]] and "
             "P_theta+ = P_theta - 2 dt P_theta_beta + dt^2 P_beta + Q_theta, where Q_theta "
             "is your D6 result."),
    )


def g_bias_cross(rng) -> Problem:
    pb = float(rng.integers(1, 50))
    dt = float(rng.choice([0.1, 0.5, 1.0, 2.0, 5.0]))
    return Problem(
        prompt=(f"One-axis MEKF. Before propagation P_theta_beta = 0 and P_beta = {pb:g} "
                f"(mrad/s)^2. Ignore process noise and rate.\nGive P_theta_beta after "
                f"dt = {dt:g} s (mrad^2/s)."),
        answer=-dt * pb, atol=1e-6,
        why=("d(dtheta)/dt = -dbeta: a positive bias error drives the attitude error "
             "negative, so the correlation is P_theta_beta = -dt P_beta."),
    )


def g_reset_dq(rng) -> Problem:
    dth = _r(rng.uniform(-0.2, 0.2, 3), 3)
    v = np.r_[dth / 2, 1.0]
    return Problem(
        prompt=(f"MEKF correction dtheta = {_vec(dth)} rad.\n"
                "Give the reset quaternion dq = [dtheta/2; 1], normalised (4 numbers)."),
        answer=v / np.linalg.norm(v), atol=1e-4,
        why=("q+ = dq(dtheta) ⊗ q-; then the attitude part of the error state is set back "
             "to zero. Normalising keeps |q| = 1."),
    )


def g_meas_jacobian(rng) -> Problem:
    b = rng.normal(size=3)
    b = _r(b / np.linalg.norm(b), 3)
    row = int(rng.integers(0, 3))
    return Problem(
        prompt=(f"Predicted body vector A(q_est) r = {_vec(b)}.\n"
                f"Give row {row + 1} of the attitude block of the measurement Jacobian H "
                "(3 numbers)."),
        atol=1e-3,
        answer=_skew(b)[row],
        why=("Linearise b = A(dq) A(q_est) r about dtheta = 0: the attitude block H_theta "
             "is the matrix of your m06.D7 result (b_hat = A(q_est) r); the bias block "
             "H_beta = 0."),
    )


def g_nees_value(rng) -> Problem:
    e = _r(rng.normal(0, 1, 3) * [0.2, 0.3, 0.5], 2)
    s = _r(rng.uniform(0.1, 0.6, 3), 2)
    return Problem(
        prompt=(f"Estimation error e = {_vec(e, 2)}, diagonal P with standard deviations "
                f"{_vec(s, 2)}.\nGive the NEES."),
        answer=float(np.sum(e ** 2 / s ** 2)), atol=1e-3,
        why="NEES = e^T P^-1 e. For a consistent filter it follows chi-square with n DOF, mean n.",
    )


def g_nees_bounds(rng) -> Problem:
    from scipy.stats import chi2
    n = int(rng.choice([2, 3, 4, 6, 9]))
    M = int(rng.choice([10, 20, 25, 50, 100]))
    return Problem(
        prompt=(f"{M} Monte Carlo runs of a {n}-state filter. Give the two-sided 95% bounds "
                "on the run-averaged NEES at one time (2 numbers, low then high). "
                "Use scipy.stats.chi2 or a table."),
        answer=chi2.ppf([0.025, 0.975], n * M) / M,
        why=("M times the averaged NEES is chi-square with n M DOF: bounds = "
             "chi2.ppf([0.025, 0.975], n M) / M. More runs give a tighter band around n."),
    )


# --------------------------------------------------------------------------
# L5 - UKF
# --------------------------------------------------------------------------

def _ut_params(rng, n):
    while True:
        a = float(rng.choice([1.0, 0.5, 0.8]))
        k = float(rng.choice([0.0, 1.0, 2.0, 3.0 - n]))
        b = float(rng.choice([0.0, 2.0]))
        if a ** 2 * (n + k) > 0.2:
            return a, b, k


def g_ut_weights(rng) -> Problem:
    n = int(rng.integers(1, 7))
    a, b, k = _ut_params(rng, n)
    lam = a ** 2 * (n + k) - n
    return Problem(
        prompt=(f"n = {n}, alpha = {a:g}, beta = {b:g}, kappa = {k:g}.\n"
                "Give [lambda, Wm0, Wc0, Wi] (4 numbers; Wi = weight of every other point)."),
        atol=1e-3,
        answer=np.array([lam, lam / (n + lam), lam / (n + lam) + 1 - a ** 2 + b,
                         1 / (2 * (n + lam))]),
        why=("lambda = alpha^2 (n + kappa) - n; Wm0 = lambda / (n + lambda); "
             "Wc0 = Wm0 + 1 - alpha^2 + beta; Wi = 1 / (2 (n + lambda))."),
    )


def g_ut_scalar_var(rng) -> Problem:
    mu, s = float(rng.integers(-3, 4)), float(rng.choice([0.5, 1.0, 1.5, 2.0]))
    a, b, k = _ut_params(rng, 1)
    ask = int(rng.integers(0, 2))
    ans = [mu ** 2 + s ** 2, 4 * mu ** 2 * s ** 2 + s ** 4 * (a ** 2 * k + b)][ask]
    return Problem(
        prompt=(f"x ~ N({mu:g}, {s:g}^2), y = x^2. Unscented transform with alpha = {a:g}, "
                f"beta = {b:g}, kappa = {k:g}.\nGive the UT {['mean', 'variance'][ask]} of y."),
        answer=ans, atol=1e-4,
        why=("Points mu and mu +/- sqrt(n + lambda) s, weights of Vedvik & Karlgaard Eq. 7. "
             "UT mean = mu^2 + s^2 (exact). Write x = mu + e: the UT variance is 4 mu^2 s^2 "
             "(the linear part, exact) plus your D8 result for e ~ N(0, s^2). The exact "
             "variance has 2 s^4 in place of that D8 term."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m06.rb-jacobian", "Range/bearing measurement Jacobian", [g_range_row, g_bearing_row]),
    Concept("m06.kf-update", "Kalman update arithmetic and angle innovations",
            [g_scalar_update, g_bearing_innovation]),
    Concept("m06.linearization", "Linearisation error (polar to Cartesian)",
            [g_polar_mean_bias, g_polar_y_std]),
    Concept("m06.cv-noise", "Discrete process noise of the CV model", [g_cv_q]),
    Concept("m06.gyro-noise", "Gyro noise units and sqrt(dt) scaling",
            [g_arw_convert, g_sample_std, g_angle_rw]),
    Concept("m06.allan", "Reading an Allan deviation plot", [g_allan_white_read, g_allan_rrw_read]),
    Concept("m06.gravity-ref", "Accelerometer as gravity reference", [g_accel_reading, g_accel_tilt]),
    Concept("m06.wahba", "Wahba's problem and Davenport's K", [g_K_parts, g_wahba_loss]),
    Concept("m06.att-accuracy", "Attitude accuracy from vector pairs", [g_two_vectors]),
    Concept("m06.mekf-prop", "MEKF covariance propagation", [g_1axis_prop, g_bias_cross]),
    Concept("m06.mekf-update", "MEKF measurement Jacobian and reset", [g_meas_jacobian, g_reset_dq]),
    Concept("m06.consistency", "Filter consistency: NEES and chi-square bounds",
            [g_nees_value, g_nees_bounds]),
    Concept("m06.ut-weights", "Sigma points and weights", [g_ut_weights]),
    Concept("m06.ut-moments", "Unscented transform of a quadratic", [g_ut_scalar_var]),
]}


# --------------------------------------------------------------------------
# Derivations
# --------------------------------------------------------------------------

def _s_dxdy(rng):
    return {"dx": rng.choice([-1, 1]) * rng.uniform(1, 100), "dy": rng.choice([-1, 1]) * rng.uniform(1, 100)}


def _s_qdt(rng):
    return {"q": rng.uniform(0.01, 5), "dt": rng.uniform(0.01, 5)}


def _s_ntau(rng):
    return {"N": rng.uniform(1e-4, 1e-1), "tau": rng.uniform(0.01, 1000)}


def _s_ktau(rng):
    return {"K": rng.uniform(1e-6, 1e-2), "tau": rng.uniform(0.01, 1000)}


def _s_s1s2(rng):
    return {"s1": rng.uniform(1e-4, 1e-1), "s2": rng.uniform(1e-4, 1e-1)}


def _s_svsu(rng):
    return {"sv": rng.uniform(1e-5, 1e-2), "su": rng.uniform(1e-7, 1e-3), "dt": rng.uniform(0.001, 10)}


def _s_b(rng):
    b = rng.normal(size=3)
    b /= np.linalg.norm(b)
    return {"b1": b[0], "b2": b[1], "b3": b[2]}


def _s_ut(rng):
    return {"s": rng.uniform(0.1, 3), "alpha": rng.uniform(0.1, 1), "beta": rng.uniform(0, 3),
            "kappa": rng.uniform(0, 3)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m06.D1", "m06.L1",
        "Bearing = atan2(dy, dx) with dx = px - sx, dy = py - sy. Give d(bearing)/d(px) in "
        "terms of dx and dy.",
        ["dx", "dy"], "-dy/(dx**2 + dy**2)", _s_dxdy),
    Derivation(
        "m06.D2", "m06.L1",
        "Nearly-constant-velocity model, one axis, white acceleration with PSD q. Give the exact "
        "discrete process noise variance of the POSITION over a step dt.",
        ["q", "dt"], "q*dt**3/3", _s_qdt),
    Derivation(
        "m06.D3", "m06.L2",
        "Rate signal = continuous white noise with E[w(t) w(s)] = N^2 delta(t - s). Give the "
        "Allan variance sigma^2(tau).",
        ["N", "tau"], "N**2/tau", _s_ntau),
    Derivation(
        "m06.D4", "m06.L2",
        "Rate signal = random walk, d(beta)/dt = w with E[w(t) w(s)] = K^2 delta(t - s). Give the "
        "Allan variance sigma^2(tau).",
        ["K", "tau"], "K**2*tau/3", _s_ktau),
    Derivation(
        "m06.D5", "m06.L3",
        "Two perpendicular unit-vector measurements with noise s1 and s2 (QUEST model). Give the "
        "variance of the attitude error about the axis perpendicular to both.",
        ["s1", "s2"], "s1**2*s2**2/(s1**2 + s2**2)", _s_s1s2),
    Derivation(
        "m06.D6", "m06.L4",
        "One axis: d(dtheta)/dt = -dbeta - eta_v, d(dbeta)/dt = eta_u, PSDs sv^2 and su^2. Give "
        "the exact discrete process noise variance of dtheta over dt.",
        ["sv", "su", "dt"], "sv**2*dt + su**2*dt**3/3", _s_svsu),
    Derivation(
        "m06.D7", "m06.L4",
        "MEKF vector measurement b = A(q_true) r with q_true = dq(dtheta) ⊗ q_est. Let "
        "[b1, b2, b3] = A(q_est) r. Give the element in row 1, column 2 of db/d(dtheta) at "
        "dtheta = 0.",
        ["b1", "b2", "b3"], "-b3", _s_b),
    Derivation(
        "m06.D8", "m06.L5",
        "x ~ N(0, s^2), y = x^2, scaled unscented transform with alpha, beta, kappa (n = 1). "
        "Give the UT variance of y.",
        ["s", "alpha", "beta", "kappa"], "s**4*(alpha**2*kappa + beta)", _s_ut),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m06.L1", "Extended Kalman filter",
        "notebooks/m06/L1_ekf.ipynb", "graders/m06/test_l1_ekf.py",
        ["m06.rb-jacobian", "m06.kf-update", "m06.linearization", "m06.cv-noise"],
        ["Derive measurement Jacobians and check them against finite differences.",
         "Build an EKF for range/bearing tracking, with correct angle innovations.",
         "Explain linearisation error and test consistency with NEES."]),
    Lesson(
        "m06.L2", "Sensor models and Allan variance",
        "notebooks/m06/L2_sensor_models.ipynb", "graders/m06/test_l2_sensors.py",
        ["m06.gyro-noise", "m06.allan", "m06.gravity-ref"],
        ["Simulate a gyro with bias, ARW and RRW, with the right sqrt(dt) scaling.",
         "Compute an overlapping Allan deviation and read N and K from it.",
         "Model accelerometer, magnetometer and star tracker as attitude sensors."]),
    Lesson(
        "m06.L3", "Static attitude determination",
        "notebooks/m06/L3_wahba.ipynb", "graders/m06/test_l3_wahba.py",
        ["m06.wahba", "m06.att-accuracy"],
        ["Implement TRIAD and say when it is good enough.",
         "Solve Wahba's problem with Davenport's q-method.",
         "Predict attitude accuracy from the measurement geometry."]),
    Lesson(
        "m06.L4", "Multiplicative EKF for attitude",
        "notebooks/m06/L4_mekf.ipynb", "graders/m06/test_l4_mekf.py",
        ["m06.mekf-prop", "m06.mekf-update", "m06.consistency"],
        ["Explain why attitude needs a multiplicative error and a reset.",
         "Propagate the 6-state MEKF with gyro data and update it with vector measurements.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Verify that the filter is consistent and estimates the gyro bias."]),
    Lesson(
        "m06.L5", "Unscented Kalman filter",
        "notebooks/m06/L5_ukf.ipynb", "graders/m06/test_l5_ukf.py",
        ["m06.ut-weights", "m06.ut-moments"],
        ["Build scaled sigma points and their weights.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "State when the unscented transform is exact.",
         "Run a UKF on the L1 example and compare it with the EKF."]),
]


# --------------------------------------------------------------------------
# Interview question bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m06.i01", "Why does an attitude filter use a multiplicative error instead of "
                      "estimating the four quaternion components directly?", [
        "The quaternion has a unit-norm constraint: an additive update breaks the norm, and a "
        "norm-keeping estimate has an ill-conditioned 4x4 covariance (M&C 6.1.2).",
        "The error is a small rotation dq = q_true ⊗ q_est^-1 ≈ [dtheta/2; 1]: three parameters, "
        "no constraint, no singularity for small errors.",
        "The full attitude stays a quaternion (global, non-singular); only the small error is 3D.",
        "After each update the correction goes into q (reset) and dtheta is set back to zero.",
    ]),
    InterviewQuestion("m06.i02", "Walk me through one MEKF cycle with a gyro and a vector sensor.", [
        "Propagate q with the bias-corrected rate omega_meas - beta (exact step), beta constant.",
        "Propagate P with Phi of F = [[-[omega x], -I], [0, 0]] and the gyro process noise Q.",
        "Update: H = [[A(q) r x], 0], K = P H^T (H P H^T + R)^-1, dx = K (b - A(q) r).",
        "Reset: q = dq(dtheta) ⊗ q, beta += dbeta; the Joseph form guards P against round-off "
        "(M&C 12.3.7.4).",
    ]),
    InterviewQuestion("m06.i03", "How do you know your Kalman filter is working on real data, where "
                      "you have no truth?", [
        "Innovations (residuals) must be zero mean and white.",
        "NIS = nu^T S^-1 nu must follow chi-square with m DOF (check the average and the "
        "fraction outside bounds).",
        "In simulation with truth: NEES over Monte Carlo runs inside chi-square bounds.",
        "Too-small NIS: filter too pessimistic (covariances too large, e.g. Q or R too big); "
        "too-large: overconfident or a model error.",
    ]),
    InterviewQuestion("m06.i04", "What is an Allan variance plot and what do you read from it?", [
        "Half the mean-square difference of successive cluster averages, as a function of "
        "cluster time tau.",
        "Log-log slopes identify noise types: -1/2 white rate noise (ARW), 0 flicker noise "
        "(flat part), +1/2 rate random walk (Wheeler et al. 2022; Malkin 2016).",
        "ARW N is read at tau = 1 s on the -1/2 line; RRW K on the +1/2 line, at the tau that "
        "your D4 result gives.",
        "Needs a long static record (hours, Wheeler et al. 2022); the overlapping estimator "
        "uses every start index.",
    ]),
    InterviewQuestion("m06.i05", "EKF versus UKF: when would you choose which?", [
        "EKF: linearises at the estimate, needs Jacobians, cheap; fine when nonlinearity is mild "
        "over the uncertainty.",
        "UKF: propagates 2n+1 sigma points, no Jacobians, mean correct to second order.",
        "UKF helps with large initial errors: the USQUE attitude filter converged where an EKF "
        "did not (Markley, Crassidis & Cheng 2005).",
        "Both rest on the Gaussian assumption; for multi-peaked posteriors use particle filters "
        "or Gaussian sum filters.",
    ]),
    InterviewQuestion("m06.i06", "TRIAD versus q-method / QUEST: what are the differences?", [
        "TRIAD uses exactly two vectors and trusts the first one completely: not optimal.",
        "Wahba's problem: minimise the weighted sum of squared vector errors over all rotations.",
        "q-method: eigenvector of Davenport's K with the largest eigenvalue; optimal, any number "
        "of vectors.",
        "QUEST solves the same problem faster (characteristic equation, Newton); ESOQ and SVD "
        "methods are alternatives.",
    ]),
    InterviewQuestion("m06.i07", "How do you discretise process noise for a filter running at a "
                      "fixed rate?", [
        "Continuous model dx/dt = F x + G w with E[w w^T] = Qc delta.",
        "Exact: Phi = expm(F dt), Qd = integral_0^dt Phi(s) G Qc G^T Phi(s)^T ds (Van Loan's "
        "method computes both).",
        "Example: white acceleration noise also gives position terms in Qd (your D2 result).",
        "First-order Qd ≈ G Qc G^T dt is only good when dt is small compared with the dynamics.",
    ]),
    InterviewQuestion("m06.i08", "Can a drone attitude filter with gyro and accelerometer only "
                      "estimate yaw?", [
        "Gravity gives roll and pitch only; one vector leaves the rotation about itself free.",
        "So yaw is unobservable from gravity alone (M&C 5.1).",
        "Add a magnetometer (or GNSS heading, vision) to observe yaw.",
        "The accelerometer measures specific force: during manoeuvres it is not a gravity "
        "reference; gate or de-weight it when |f| differs from g.",
    ]),
    InterviewQuestion("m06.i09", "Your filter diverges after a few minutes. How do you debug it?", [
        "Check the conventions: quaternion product, frame of omega, sign of the error and of H.",
        "Compare the analytic Jacobians with central finite differences.",
        "Look at innovations and NIS; check that P stays symmetric positive definite (Joseph form).",
        "Run in simulation with truth and NEES; take starting values of Q/R from sensor data "
        "(Allan variance), then tune with NIS on real data.",
    ], level="deep"),
    InterviewQuestion("m06.i10", "Why do you scale gyro noise by sqrt(dt) in a discrete simulation?", [
        "ARW sigma_v is a density (rad/s per sqrt(Hz)); a sample averages white noise over dt.",
        "Per-sample rate noise std = sigma_v / sqrt(dt); bias random-walk step std = sigma_u sqrt(dt).",
        "With this scaling the statistics (angle random walk, Allan plot) do not depend on the "
        "sample rate.",
        "Getting it wrong makes the simulated sensor too good or too bad by a factor that "
        "changes with the sample rate.",
    ]),
    InterviewQuestion("m06.i11", "How do you choose alpha, beta and kappa in a UKF?", [
        "alpha sets the spread of the points (small alpha: points close to the mean).",
        "beta = 2 is the suggested value for a Gaussian prior (it enters only the centre "
        "covariance weight).",
        "kappa = 0 is common; a negative lambda can make P non-positive-definite.",
        "Check with the unscented transform of known functions: linear exact, quadratic mean exact.",
    ], level="deep"),
    InterviewQuestion("m06.i12", "What does the attitude covariance from a star tracker or from two "
                      "vectors look like?", [
        "QUEST model: P = [sum sigma_i^-2 (I - b_i b_i^T)]^-1 in body axes.",
        "A single vector gives no information about rotation about itself.",
        "A star tracker is much less accurate about its boresight than across it.",
        "Two near-parallel vectors give a large error about their common direction: "
        "geometry matters as much as sensor noise.",
    ], level="deep"),
]


MODULE = Module(
    id="m06",
    title="Estimation II: EKF, MEKF and UKF for navigation",
    summary=("Nonlinear Kalman filtering for navigation: EKF with Jacobians, sensor models and "
             "Allan variance, Wahba's problem, the multiplicative EKF for attitude, and the "
             "unscented Kalman filter. Your MEKF then runs on the drone."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m06_attitude_estimator.md",
    weeks=4,
    hardware="labs/m06_mekf_on_drone.md",
    extra={"workspace": "workspace/m06_nav.py"},
)
