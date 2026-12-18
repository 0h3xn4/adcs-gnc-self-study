"""Module 5 - Estimation I: least squares and the Kalman filter.

SPOILER WARNING: this file computes drill answers and holds derivation
targets. Do not read it while you study Module 5.

Conventions:
* Estimation error e = x_true - x_hat, covariance P = E[e e^T].
* Discrete model: x_{k+1} = F x_k + w_k (cov Q), z_k = H x_k + v_k (cov R).
* Continuous model: dx/dt = A x + G w, w white with spectral density Qc.
* WLS weight W = R^-1; estimate covariance (H^T W H)^-1.
"""

from __future__ import annotations

import numpy as np
import scipy.linalg as sla

from gnclab.model import (Concept, Derivation, InterviewQuestion, Lesson,
                          Module, Problem)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _r(x, n=2):
    return float(np.round(float(x), n))


def _vec(v, n=2) -> str:
    return "[" + ", ".join(f"{x:.{n}f}" for x in np.atleast_1d(v)) + "]"


def _mat(A, n=2) -> str:
    return "\n".join("  [" + ", ".join(f"{x:+.{n}f}" for x in row) + "]" for row in np.atleast_2d(A))


def _rand_cov2(rng, lo=1.0, hi=4.0, rmax=0.8):
    p11, p22 = _r(rng.uniform(lo, hi), 1), _r(rng.uniform(lo, hi), 1)
    p12 = _r(rng.uniform(-rmax, rmax) * np.sqrt(p11 * p22), 1)
    return np.array([[p11, p12], [p12, p22]])


# --------------------------------------------------------------------------
# Lesson 1 - random vectors and least squares
# --------------------------------------------------------------------------

def g_lin_var(rng) -> Problem:
    s1, s2 = _r(rng.uniform(0.5, 3.0), 1), _r(rng.uniform(0.5, 3.0), 1)
    rho = _r(rng.uniform(-0.9, 0.9), 2)
    a, b = [int(rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(2)]
    P = np.array([[s1 ** 2, rho * s1 * s2], [rho * s1 * s2, s2 ** 2]])
    c = np.array([a, b], dtype=float)
    return Problem(
        prompt=(f"x1 and x2 have standard deviations s1 = {s1}, s2 = {s2} and correlation "
                f"coefficient rho = {rho}.\ny = {a}*x1 + {b}*x2. Give var(y)."),
        answer=float(c @ P @ c),
        why=(f"Use your m05.D1 result with a = {a}, b = {b}. It is the linear-map rule "
             "var(y) = c P c^T with c = [a, b] and P12 = rho s1 s2 (NFBP sec. 2.1.1, Eq. 2.5)."),
    )


def g_transform_elem(rng) -> Problem:
    P = _rand_cov2(rng)
    A = rng.integers(-2, 3, size=(2, 2)).astype(float)
    while abs(np.linalg.det(A)) < 0.5:
        A = rng.integers(-2, 3, size=(2, 2)).astype(float)
    i, j = int(rng.integers(0, 2)), int(rng.integers(0, 2))
    Py = A @ P @ A.T
    return Problem(
        prompt=(f"x has covariance\n{_mat(P, 1)}\ny = A x + b with A =\n{_mat(A, 0)}\n"
                f"Give the element in row {i + 1}, column {j + 1} (counting from one) of cov(y)."),
        atol=1e-3,
        answer=float(Py[i, j]),
        why="cov(A x + b) = A P A^T. The constant b changes the mean only.",
    )


def g_chol_entry(rng) -> Problem:
    P = _rand_cov2(rng)
    L = np.linalg.cholesky(P)
    which = int(rng.integers(0, 2))
    name, val = [("L21", L[1, 0]), ("L22", L[1, 1])][which]
    return Problem(
        prompt=(f"P =\n{_mat(P, 1)}\nP = L L^T with L lower triangular and a positive "
                f"diagonal. Give {name}."),
        atol=1e-3,
        answer=float(val),
        why="L11 = sqrt(P11), L21 = P21 / L11, L22 = sqrt(P22 - L21^2).",
    )


def g_sample(rng) -> Problem:
    m = np.round(rng.uniform(-3, 3, 2), 1)
    L = np.array([[_r(rng.uniform(0.5, 2), 1), 0.0],
                  [_r(rng.uniform(-1.5, 1.5), 1), _r(rng.uniform(0.3, 1.5), 1)]])
    z = np.round(rng.normal(size=2), 2)
    return Problem(
        prompt=(f"m = {_vec(m, 1)}, Cholesky factor L =\n{_mat(L, 1)}\n"
                f"Standard normal draw z = {_vec(z)}. Give the sample x of N(m, L L^T)."),
        atol=1e-3,
        answer=m + L @ z,
        why="x = m + L z has mean m and covariance L E[z z^T] L^T = L L^T = P.",
    )


def g_fuse_two(rng) -> Problem:
    x = rng.uniform(-10, 10)
    s1, s2 = _r(rng.uniform(0.2, 2.0), 1), _r(rng.uniform(0.2, 2.0), 1)
    y1, y2 = _r(x + s1 * rng.normal()), _r(x + s2 * rng.normal())
    w1, w2 = 1 / s1 ** 2, 1 / s2 ** 2
    return Problem(
        prompt=(f"Two independent measurements of the same scalar: y1 = {y1} (sigma {s1}), "
                f"y2 = {y2} (sigma {s2}).\nGive the weighted least-squares estimate."),
        answer=(w1 * y1 + w2 * y2) / (w1 + w2),
        why="x_hat = (y1/s1^2 + y2/s2^2) / (1/s1^2 + 1/s2^2): weights are inverse variances.",
    )


def g_mean_std(rng) -> Problem:
    n = int(rng.choice([4, 9, 16, 25, 50, 100, 400]))
    s = _r(rng.uniform(0.1, 5.0), 1)
    return Problem(
        prompt=(f"You average {n} independent measurements of a constant. Each has standard "
                f"deviation {s}.\nGive the standard deviation of the average."),
        answer=s / np.sqrt(n),
        why="P = (H^T R^-1 H)^-1 with H = ones: s^2 / N. The standard deviation falls with sqrt(N).",
    )


def g_line_slope_var(rng) -> Problem:
    t = np.sort(rng.choice(np.arange(0, 11), size=int(rng.integers(3, 6)), replace=False)).astype(float)
    s = _r(rng.uniform(0.1, 2.0), 1)
    H = np.column_stack([np.ones_like(t), t])
    P = s ** 2 * np.linalg.inv(H.T @ H)
    return Problem(
        prompt=(f"Fit y = c0 + c1 t by least squares. Measurements at t = {_vec(t, 0)}, each "
                f"with independent noise of standard deviation {s}.\nGive var(c1_hat)."),
        answer=float(P[1, 1]),
        why="P = s^2 (H^T H)^-1 with rows [1, t_i]; var(c1) = s^2 / sum (t_i - t_mean)^2.",
    )


def g_cond_square(rng) -> Problem:
    k = int(rng.integers(3, 9))
    return Problem(
        prompt=(f"cond(H) = 1e{k} (2-norm). Give log10 of cond(H^T H)."),
        answer=float(2 * k), atol=1e-6,
        why=("The singular values of H^T H are the squares of those of H, so "
             "cond(H^T H) = cond(H)^2. In double precision the normal equations are "
             "numerically singular once cond(H) >= 1e7 (Ipsen 2025, arXiv:2507.18466, sec. 1)."),
    )


# --------------------------------------------------------------------------
# Lesson 2 - Kalman filter
# --------------------------------------------------------------------------

def g_scalar_gain(rng) -> Problem:
    p, r = _r(rng.uniform(0.1, 5.0)), _r(rng.uniform(0.1, 5.0))
    h = _r(rng.choice([-1, 1]) * rng.uniform(0.5, 3.0), 1)
    return Problem(
        prompt=(f"Scalar state, prior variance p = {p}. Measurement z = h x + v with h = {h}, "
                f"var(v) = r = {r}.\nGive the Kalman gain K."),
        answer=p * h / (h * h * p + r),
        why=("Use your m05.D3 result: the gain that minimises the posterior variance "
             "(M&C sec. 12.3.7.1). A larger r gives a gain of smaller magnitude."),
    )


def g_scalar_update(rng) -> Problem:
    x, p = _r(rng.uniform(-5, 5)), _r(rng.uniform(0.2, 4.0))
    z, r = _r(x + rng.normal() * 2), _r(rng.uniform(0.2, 4.0))
    K = p / (p + r)
    return Problem(
        prompt=(f"Prior x_hat = {x}, variance p = {p}. Measurement of x: z = {z}, variance r = {r}.\n"
                "Give the posterior [x_hat, variance]."),
        atol=1e-3,
        answer=np.array([x + K * (z - x), (1 - K) * p]),
        why="K = your m05.D3 gain with h = 1; x+ = x + K (z - x); p+ = (1 - K) p.",
    )


def g_cv_predict(rng) -> Problem:
    P = _rand_cov2(rng, 0.5, 3.0)
    dt = _r(rng.choice([0.1, 0.2, 0.5, 1.0, 2.0]), 1)
    F = np.array([[1.0, dt], [0.0, 1.0]])
    i, j = [(0, 0), (0, 1)][int(rng.integers(0, 2))]
    return Problem(
        prompt=(f"State [position, velocity], F = [[1, dt], [0, 1]] with dt = {dt}, Q = 0.\n"
                f"P =\n{_mat(P, 1)}\nGive the element in row {i + 1}, column {j + 1} (counting from one) of the predicted covariance."),
        atol=1e-3,
        answer=float((F @ P @ F.T)[i, j]),
        why="P- = F P F^T + Q. Element (1,1) = P11 + 2 dt P12 + dt^2 P22.",
    )


def g_joseph_scalar(rng) -> Problem:
    p, r = _r(rng.uniform(0.2, 4.0)), _r(rng.uniform(0.2, 4.0))
    k = _r(rng.uniform(0.05, 0.95))
    return Problem(
        prompt=(f"Scalar update with H = 1, prior variance p = {p}, r = {r}, but a FIXED gain "
                f"k = {k} (not the optimal one).\nGive the true posterior error variance."),
        answer=(1 - k) ** 2 * p + k ** 2 * r,
        why=("Use your m05.D4 result with h = 1 (the Joseph form): it holds for any gain. "
             "The short form (1 - k) p holds only for the optimal gain (M&C sec. 12.3.7.1)."),
    )


def g_random_constant(rng) -> Problem:
    p0, r = _r(rng.uniform(0.5, 10.0), 1), _r(rng.uniform(0.1, 4.0), 1)
    n = int(rng.integers(2, 30))
    return Problem(
        prompt=(f"Kalman filter for a constant (F = 1, Q = 0, H = 1). P0 = {p0}, R = {r}.\n"
                f"Give the posterior variance after {n} measurements."),
        answer=1.0 / (1.0 / p0 + n / r),
        why=("With Q = 0 the filter equals batch WLS with the prior as one more measurement: "
             "information adds, 1/P_N = 1/P0 + N/R."),
    )


# --------------------------------------------------------------------------
# Lesson 3 - continuous to discrete
# --------------------------------------------------------------------------

def g_zoh_scalar(rng) -> Problem:
    a = _r(rng.choice([-1, 1]) * rng.uniform(0.2, 2.0), 1)
    b = _r(rng.uniform(0.5, 3.0), 1)
    dt = _r(rng.choice([0.1, 0.5, 1.0, 2.0]), 1)
    phi = np.exp(a * dt)
    return Problem(
        prompt=(f"dx/dt = a x + b u with a = {a}, b = {b}. u is held constant over dt = {dt}.\n"
                "Give [phi, gamma] with x_(k+1) = phi x_k + gamma u_k."),
        atol=1e-3,
        answer=np.array([phi, (phi - 1) / a * b]),
        why="phi = exp(a dt); gamma = integral_0^dt exp(a s) ds b = (exp(a dt) - 1) b / a.",
    )


def g_cv_qd(rng) -> Problem:
    q = _r(rng.uniform(0.1, 5.0), 1)
    dt = _r(rng.choice([0.1, 0.2, 0.5, 1.0, 2.0]), 1)
    Q = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
    i, j = [(0, 0), (0, 1), (1, 1)][int(rng.integers(0, 3))]
    return Problem(
        prompt=(f"Constant-velocity model, state [p, v]. Acceleration is continuous white noise "
                f"with spectral density q = {q} m^2/s^3.\nGive the element in row {i + 1}, column {j + 1} (counting from one) of Q_d "
                f"for dt = {dt} s."),
        answer=float(Q[i, j]),
        why=("Q_d = integral_0^dt Phi(s) G q G^T Phi(s)^T ds with Phi(s) = [[1, s], [0, 1]] and "
             "G = [0, 1]^T (NFBP Eq. 2.44). Element (1, 1) is your m05.D5 result; do the other "
             "two elements of the same integral the same way."),
    )


def g_gm(rng) -> Problem:
    tau = _r(rng.choice([0.5, 1, 2, 5, 10, 100]), 1)
    sigma = _r(rng.uniform(0.1, 3.0), 1)
    dt = _r(rng.choice([0.1, 0.5, 1.0, 2.0, 5.0]), 1)
    phi = np.exp(-dt / tau)
    return Problem(
        prompt=(f"First-order Gauss-Markov process, time constant tau = {tau} s, stationary "
                f"standard deviation sigma = {sigma}.\nGive [phi, q_d] for dt = {dt} s."),
        answer=np.array([phi, sigma ** 2 * (1 - phi ** 2)]),
        why="phi = exp(-dt/tau); q_d = sigma^2 (1 - phi^2), so phi^2 sigma^2 + q_d = sigma^2.",
    )


def g_gm_qc(rng) -> Problem:
    tau = _r(rng.choice([0.5, 1, 2, 5, 10, 100, 300]), 1)
    sigma = _r(rng.uniform(0.1, 3.0), 1)
    return Problem(
        prompt=(f"dx/dt = -x/tau + w, tau = {tau} s. The stationary standard deviation of x "
                f"is {sigma}.\nGive the spectral density q_c of w."),
        answer=2 * sigma ** 2 / tau,
        why="Stationary Lyapunov equation: 0 = -2 P / tau + q_c, so q_c = 2 sigma^2 / tau.",
    )


def g_arw(rng) -> Problem:
    n_arw = _r(rng.uniform(0.1, 1.0), 2)
    f = float(rng.choice([100, 200, 500, 1000, 2000]))
    return Problem(
        prompt=(f"A gyro has angle random walk N = {n_arw} deg/sqrt(h). You sample it at {f:.0f} Hz.\n"
                "Give the standard deviation of the white rate noise per sample (deg/s)."),
        answer=n_arw / 60.0 * np.sqrt(f), rtol=3e-3, unit="deg/s",
        why=("N in deg/sqrt(s) is N/60. Rate noise averaged over dt has std N / sqrt(dt) "
             "= N sqrt(f)."),
    )


def g_rrw(rng) -> Problem:
    k = _r(rng.uniform(0.5, 20.0), 1)
    T = float(rng.choice([1, 4, 9, 16, 25, 100]))
    return Problem(
        prompt=(f"A gyro bias follows a random walk with K = {k} (deg/h)/sqrt(h).\n"
                f"Give the standard deviation of the bias change after {T:.0f} h (deg/h)."),
        answer=k * np.sqrt(T), unit="deg/h",
        why="Bias random walk: var(b(T) - b(0)) = K^2 T, so std = K sqrt(T).",
    )


# --------------------------------------------------------------------------
# Lesson 4 - consistency, observability, smoothing
# --------------------------------------------------------------------------

def g_nees_2d(rng) -> Problem:
    P = _rand_cov2(rng, 0.5, 3.0, 0.7)
    e = np.round(rng.normal(size=2) * 1.5, 1)
    return Problem(
        prompt=f"Estimation error e = {_vec(e, 1)}, covariance P =\n{_mat(P, 1)}\nGive the NEES.",
        answer=float(e @ np.linalg.solve(P, e)),
        why="NEES = e^T P^-1 e. For a consistent filter it is chi-square with n = dim(e) dof.",
    )


def g_nees_dof(rng) -> Problem:
    n = int(rng.integers(2, 10))
    runs = int(rng.choice([20, 50, 100]))
    if rng.random() < 0.5:
        return Problem(
            prompt=(f"A consistent filter with {n} states, {runs} Monte Carlo runs. You SUM the "
                    "NEES of all runs at one time step.\nHow many degrees of freedom has the sum?"),
            answer=float(n * runs), atol=1e-6,
            why="Independent chi-square variables add their degrees of freedom: n times runs.",
        )
    return Problem(
        prompt=(f"A consistent filter with {n} states, {runs} Monte Carlo runs.\n"
                "What is the expected value of the AVERAGE NEES at one time step?"),
        answer=float(n), atol=1e-6,
        why="E[e^T P^-1 e] = trace(P^-1 E[e e^T]) = trace(I) = n.",
    )


_OBS_CASES = [
    ("1-D constant velocity [p, v]; you measure p.", 2),
    ("1-D constant velocity [p, v]; you measure v only.", 1),
    ("2-D constant velocity [x, y, vx, vy]; you measure x only.", 2),
    ("2-D constant velocity [x, y, vx, vy]; you measure x and y.", 4),
    ("Angle and gyro bias [theta, b], dtheta/dt = w_meas - b; you measure theta.", 2),
    ("Two constants [a, b]; you measure only their sum a + b.", 1),
    ("1-D constant acceleration [p, v, a]; you measure p.", 3),
    ("1-D constant acceleration [p, v, a]; you measure a only.", 1),
]


def g_obs_rank(rng) -> Problem:
    text, rank = _OBS_CASES[int(rng.integers(0, len(_OBS_CASES)))]
    return Problem(
        prompt=f"{text}\nGive the rank of the observability matrix.",
        answer=float(rank), atol=1e-6,
        why=("O = [H; H F; ...; H F^(n-1)]. Rank n means every state is observable. "
             "A state that never enters the measurements, directly or through F, is not."),
    )


def g_riccati(rng) -> Problem:
    q, r = _r(rng.uniform(0.01, 2.0)), _r(rng.uniform(0.05, 4.0))
    p = (q + np.sqrt(q * q + 4 * q * r)) / 2
    if rng.random() < 0.5:
        return Problem(
            prompt=(f"Random walk x_(k+1) = x_k + w_k, var(w) = q = {q}; z_k = x_k + v_k, "
                    f"var(v) = r = {r}.\nGive the steady-state PRIOR variance (before the update)."),
            answer=float(p),
            why="Steady state: p = p - p^2/(p + r) + q, so p^2 - q p - q r = 0, positive root.",
        )
    return Problem(
        prompt=(f"Random walk x_(k+1) = x_k + w_k, var(w) = q = {q}; z_k = x_k + v_k, "
                f"var(v) = r = {r}.\nGive the steady-state Kalman gain."),
        answer=float(p / (p + r)),
        why="Solve p^2 - q p - q r = 0 for the prior p (positive root), then K = p / (p + r).",
    )


def g_rts_scalar(rng) -> Problem:
    f = _r(rng.uniform(0.8, 1.0), 2)
    pk = _r(rng.uniform(0.5, 3.0))
    q = _r(rng.uniform(0.05, 1.0))
    pp = f * f * pk + q
    psn = _r(rng.uniform(0.3, 0.9) * min(pp, pk * f * f + q))
    C = pk * f / pp
    return Problem(
        prompt=(f"Scalar RTS step: F = {f}, Q = {q}. Filtered variance at k: {pk}. "
                f"Smoothed variance at k+1: {psn}.\nGive the smoothed variance at k."),
        answer=pk + C * C * (psn - pp),
        why=("P-_(k+1) = F P_k F + Q; C = P_k F / P-_(k+1); "
             "P^s_k = P_k + C^2 (P^s_(k+1) - P-_(k+1))."),
    )


CONCEPTS = {c.id: c for c in [
    Concept("m05.covariance", "Covariance of linear maps", [g_lin_var, g_transform_elem]),
    Concept("m05.cholesky", "Cholesky factor and Gaussian sampling", [g_chol_entry, g_sample]),
    Concept("m05.wls", "Weighted least squares", [g_fuse_two, g_mean_std, g_line_slope_var]),
    Concept("m05.conditioning", "Normal equations versus QR", [g_cond_square]),
    Concept("m05.kf-update", "Kalman measurement update", [g_scalar_gain, g_scalar_update]),
    Concept("m05.kf-predict", "Covariance prediction", [g_cv_predict]),
    Concept("m05.joseph", "Joseph form and sub-optimal gains", [g_joseph_scalar]),
    Concept("m05.kf-batch", "Kalman filter as recursive least squares", [g_random_constant]),
    Concept("m05.zoh", "Zero-order-hold discretisation", [g_zoh_scalar]),
    Concept("m05.process-noise", "Discrete process noise (Van Loan)", [g_cv_qd]),
    Concept("m05.gauss-markov", "Gauss-Markov processes", [g_gm, g_gm_qc]),
    Concept("m05.sensor-noise", "Gyro noise parameters", [g_arw, g_rrw]),
    Concept("m05.nees", "NEES, NIS and chi-square tests", [g_nees_2d, g_nees_dof]),
    Concept("m05.observability", "Observability rank", [g_obs_rank]),
    Concept("m05.steady-state", "Steady-state Kalman filter", [g_riccati]),
    Concept("m05.smoother", "RTS smoother", [g_rts_scalar]),
]}


# --------------------------------------------------------------------------
# Derivations
# --------------------------------------------------------------------------

def _s_linvar(rng):
    return {"a": rng.uniform(-3, 3), "b": rng.uniform(-3, 3), "s1": rng.uniform(0.1, 3),
            "s2": rng.uniform(0.1, 3), "rho": rng.uniform(-0.95, 0.95)}


def _s_fuse(rng):
    return {"y1": rng.uniform(-5, 5), "y2": rng.uniform(-5, 5),
            "r1": rng.uniform(0.05, 5), "r2": rng.uniform(0.05, 5)}


def _s_scalar_kf(rng):
    return {"p": rng.uniform(0.05, 5), "r": rng.uniform(0.05, 5),
            "h": rng.uniform(-3, 3), "k": rng.uniform(-1, 2)}


def _s_qd(rng):
    return {"q": rng.uniform(0.01, 5), "dt": rng.uniform(0.01, 3), "tau": rng.uniform(0.1, 10),
            "qc": rng.uniform(0.01, 5)}


def _s_qr(rng):
    return {"q": rng.uniform(0.001, 5), "r": rng.uniform(0.001, 5)}


DERIVATIONS = {d.id: d for d in [
    Derivation(
        "m05.D1", "m05.L1",
        "x1, x2 have standard deviations s1, s2 and correlation coefficient rho. "
        "Give var(a*x1 + b*x2).",
        ["a", "b", "s1", "s2", "rho"], "a**2*s1**2 + 2*a*b*rho*s1*s2 + b**2*s2**2", _s_linvar),
    Derivation(
        "m05.D2", "m05.L1",
        "Two independent measurements y1, y2 of the same scalar x, with variances r1, r2. "
        "Minimise the weighted squared residuals. Give the estimate x_hat.",
        ["y1", "y2", "r1", "r2"], "(r2*y1 + r1*y2)/(r1 + r2)", _s_fuse),
    Derivation(
        "m05.D3", "m05.L2",
        "Scalar state, prior variance p, measurement z = h*x + v with var(v) = r. "
        "Minimise the posterior variance over the gain. Give the optimal gain K.",
        ["p", "r", "h"], "p*h/(h**2*p + r)", _s_scalar_kf),
    Derivation(
        "m05.D4", "m05.L2",
        "Same scalar problem, but with an arbitrary gain k: x+ = x- + k (z - h x-). "
        "Give the true posterior error variance as a function of p, r, h, k.",
        ["p", "r", "h", "k"], "(1 - k*h)**2*p + k**2*r", _s_scalar_kf),
    Derivation(
        "m05.D5", "m05.L3",
        "Double integrator dp/dt = v, dv/dt = w with w white, spectral density q. "
        "Give the element in row 1, column 1 of Q_d (the position variance) for step dt.",
        ["q", "dt"], "q*dt**3/3", _s_qd),
    Derivation(
        "m05.D6", "m05.L3",
        "dx/dt = -x/tau + w, w white with spectral density qc. Give the exact discrete "
        "process-noise variance q_d for step dt.",
        ["qc", "tau", "dt"], "qc*tau/2*(1 - exp(-2*dt/tau))", _s_qd),
    Derivation(
        "m05.D7", "m05.L4",
        "Random walk x_(k+1) = x_k + w_k (var q), z_k = x_k + v_k (var r). Give the "
        "steady-state prior variance p (before the update).",
        ["q", "r"], "(q + sqrt(q**2 + 4*q*r))/2", _s_qr),
]}


# --------------------------------------------------------------------------
# Lessons
# --------------------------------------------------------------------------

LESSONS = [
    Lesson(
        "m05.L1", "Random vectors and least squares",
        "notebooks/m05/L1_least_squares.ipynb", "graders/m05/test_l1_least_squares.py",
        ["m05.covariance", "m05.cholesky", "m05.wls", "m05.conditioning"],
        # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
        ["Propagate a mean and a covariance through a linear map and draw correlated "
         "Gaussian samples with a Cholesky factor.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Solve weighted least squares with QR and compute its covariance (H^T W H)^-1.",
         "Explain why the normal equations lose accuracy."]),
    Lesson(
        "m05.L2", "Recursive least squares and the Kalman filter",
        "notebooks/m05/L2_kalman_filter.ipynb", "graders/m05/test_l2_kalman.py",
        ["m05.kf-update", "m05.kf-predict", "m05.joseph", "m05.kf-batch"],
        ["Write the predict and update equations from memory.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Update the covariance with the Joseph form and explain when the short form is wrong.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Verify that a filter without process noise equals batch least squares."]),
    Lesson(
        "m05.L3", "From continuous to discrete models",
        "notebooks/m05/L3_discretization.ipynb", "graders/m05/test_l3_discretization.py",
        ["m05.zoh", "m05.process-noise", "m05.gauss-markov", "m05.sensor-noise"],
        ["Discretise F and B with the matrix exponential (zero-order hold).",
         "Compute Q_d from continuous white noise with Van Loan's method.",
         "Model sensor errors as white noise, random walk and Gauss-Markov processes."]),
    Lesson(
        "m05.L4", "Tuning, consistency and smoothing",
        "notebooks/m05/L4_consistency.ipynb", "graders/m05/test_l4_consistency.py",
        ["m05.nees", "m05.observability", "m05.steady-state", "m05.smoother"],
        ["Test filter consistency with NEES and NIS and chi-square bounds.",
         # REVIEW (DID-01): goal wording draft of 2026-12-18; check it against the lesson.
         "Identify divergence from a wrong Q and from unobservable states.",
         "Smooth a trajectory with the RTS smoother."]),
]


# --------------------------------------------------------------------------
# Interview bank
# --------------------------------------------------------------------------

INTERVIEW = [
    InterviewQuestion("m05.i01", "In what sense is the Kalman filter optimal? Under which assumptions?", [
        "Linear model, known F, H, Q, R, white noises uncorrelated with each other and with x0.",
        "With Gaussian noise: minimum variance and maximum likelihood (NFBP sec. 1.1.3).",
        "The gain minimises trace(P+); Joseph's P+ holds for any gain (M&C sec. 12.3.7.1).",
        "Optimal only if the model and the noise statistics are right; mis-modelling breaks it.",
    ]),
    InterviewQuestion("m05.i02", "Why use the Joseph form of the covariance update?", [
        "(I - KH) P (I - KH)^T + K R K^T is valid for ANY gain; (I - KH) P only for the optimal gain.",
        "Symmetric sum of PSD terms: M&C says it keeps P positive definite; NFBP: far less likely to fail.",
        "A gain error enters only at second order (completed square, Astrom & Murray Thm 8.4).",
        "Cost: more multiplications. Alternatives: square-root or UD filters.",
    ]),
    InterviewQuestion("m05.i03", "How do you choose Q and R for a new filter?", [
        "One simple approach: R from lab tests of the sensor, then tune Q; lab tests can miss "
        "operational effects (Chen 2023 sec. IV.A). M&C p. 469: small R first, then adjust Q and P0.",
        "Q from the physics: spectral density of unmodelled accelerations or bias drift, discretised (Van Loan).",
        "Check with NEES in simulation and NIS on real data against chi-square bounds.",
        "Q also covers model errors (M&C p. 463); too small makes P overly optimistic (NFBP 2.3.2).",
    ]),
    InterviewQuestion("m05.i04", "What are NEES and NIS? How do you use them?", [
        "NEES = e^T P^-1 e needs the truth: only in simulation (Monte Carlo).",
        "NIS = nu^T S^-1 nu needs only the innovations: also works on real data.",
        "Consistent filter: chi-square with n (or m) dof; average over runs, compare with bounds.",
        "Above the bound: overconfident (Q or R too small). Below: too pessimistic.",
    ]),
    InterviewQuestion("m05.i05", "Your Kalman filter diverges. What can cause it, and what do you check?", [
        "Q too small: P and the gain shrink, the filter ignores data; a model error then goes "
        "uncorrected (M&C pp. 454, 463; Vallado pp. 799-800, filter smugness).",
        "Loss of symmetry or positive definiteness (numerics): Joseph form, symmetrise, square-root forms.",
        "Unobservable states, bad initial covariance, outliers or wrong time tags.",
        "Diagnose with innovations: NIS, whiteness (autocorrelation), and residual plots.",
    ]),
    InterviewQuestion("m05.i06", "Normal equations or QR for least squares? Why?", [
        "cond(H^T H) = cond(H)^2: the normal equations become numerically singular in double "
        "precision once cond(H) >= 1e7 (Ipsen 2025, sec. 1).",
        "QR or SVD is the preferred direct method; it works on H and never forms H^T H.",
        "The information form (information adds, M&C Eq. 12.86) is useful for fusing data.",
        "Scale the states (units) first; poor scaling causes bad conditioning.",
    ]),
    InterviewQuestion("m05.i07", "How do you get the discrete process noise from a continuous model?", [
        "Q_d = integral of Phi(s) G Qc G^T Phi(s)^T over the step.",
        "Van Loan: one matrix exponential of a 2n x 2n block matrix gives Phi and Q_d.",
        "First-order approximation G Qc G^T dt: for the double integrator it has only the velocity "
        "term and misses the position variance and the position-velocity covariance.",
        "Mind the units: Qc is a spectral density (e.g. m^2/s^3), Q_d a covariance.",
    ]),
    InterviewQuestion("m05.i08", "How are batch least squares, recursive least squares and the Kalman filter related?", [
        "Recursive LS is batch LS processed one measurement at a time; same result.",
        "The Kalman filter with Q = 0 is recursive LS with the prior as a pseudo-measurement.",
        "With Q > 0 it gives the estimate at the current time; a smoother gives all past states.",
        "A filter suits real-time use: it is recursive and needs no iteration (Vallado p. 799). "
        "For orbit determination both are used; choose from the mission needs (Vallado p. 800).",
    ]),
    InterviewQuestion("m05.i09", "What is observability? Give an unobservable example from GNC.", [
        "The state can be found from the outputs; linear test: rank of [H; HF; ...] = n.",
        "Example: absolute position with only velocity measurements.",
        "Example: attitude from one vector measurement: rotation about that vector (M&C 5.6.1).",
        "Measurements add no information in an unobservable direction, so they cannot drive "
        "its variance to zero. An unobservable random constant, uncorrelated with the other states, keeps "
        "its initial variance (NFBP sec. 5.1.1).",
    ]),
    InterviewQuestion("m05.i10", "Filter or smoother: when do you use which?", [
        "Filter: causal, real time, uses past data only.",
        "Smoother: uses all data, lower covariance; post-flight reconstruction, orbit determination, sensor calibration.",
        "RTS: forward filter, then a backward pass with gain C = P_k F^T (P-_{k+1})^-1.",
        "The last smoothed point equals the filter (M&C Eq. 12.138); RTS needs the stored filter output.",
    ], level="deep"),
    InterviewQuestion("m05.i11", "How do you build a gyro error model for a navigation filter?", [
        "Allan deviation of a static log: ARW slope -1/2 (N at tau = 1 s), RRW slope +1/2 (K at tau = 3 s).",
        "Bias instability: the flat part, value about 0.664 B; often a Gauss-Markov state.",
        "Filter: white rate noise (var N^2/dt per sample) plus a bias random-walk state (Q = K^2 dt).",
    ], level="deep"),
    InterviewQuestion("m05.i12", "The filter's covariance looks fine but the estimates are wrong. How can that be?", [
        "P is computed from the model only; it does not see the data. A wrong model gives a confident but wrong P.",
        "Causes: wrong Q or R, unmodelled biases or parameters, wrong time alignment.",
        "Check consistency: NEES in Monte Carlo with the TRUE model differing from the filter model.",
        "Fixes: model the bias as a state, inflate Q, consider states (Schmidt-Kalman).",
    ], level="deep"),
]


MODULE = Module(
    id="m05",
    title="Estimation I: least squares and the Kalman filter",
    summary=("Random vectors, weighted least squares, the linear Kalman filter, "
             "discrete noise models, consistency tests and smoothing. The base for the "
             "EKF and MEKF in Module 6 and for orbit determination in Module 8."),
    lessons=LESSONS,
    concepts=CONCEPTS,
    derivations=DERIVATIONS,
    interview=INTERVIEW,
    project="projects/m05_tracking_filter.md",
    weeks=3,
    hardware="labs/m05_gyro_noise_model.md",
    extra={"workspace": "workspace/m05_estimation.py"},
)
