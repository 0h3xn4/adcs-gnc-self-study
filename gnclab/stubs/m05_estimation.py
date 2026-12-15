"""Module 5 workspace: YOUR estimation library (least squares and Kalman filter).

Rules
-----
* You write every function body here yourself. No AI, no copying.
* Allowed: numpy, and from scipy only `scipy.linalg` (expm, cholesky, qr,
  solve_triangular, cho_solve) and `scipy.stats.chi2` (Lesson 4 only).
  Do NOT use np.linalg.lstsq, scipy.linalg.lstsq, scipy.signal, filterpy or
  any other ready-made estimator: the graders use those as references.
* Run `gnclab check m05.L1` (… L4) to grade. Each lesson grades only its
  own functions, so you can work lesson by lesson.

Conventions (the graders enforce them)
--------------------------------------
* All conventions, with the lesson that teaches each: docs/conventions.md
* Vectors are 1-D numpy arrays of shape (n,). Matrices are 2-D, also for
  one state or one measurement: H has shape (m, n), R has shape (m, m),
  a scalar measurement z has shape (1,).
* A covariance is symmetric positive (semi-)definite. P = E[e e^T] with
  e = x_true - x_hat (estimation error = truth minus estimate).
* Discrete time: x_{k+1} = F x_k + w_k, w_k ~ N(0, Q);  z_k = H x_k + v_k,
  v_k ~ N(0, R).
* Continuous time: dx/dt = A x + G w(t), with w white noise of power
  spectral density Qc:  E[w(t) w(s)^T] = Qc delta(t - s).
* Units: SI. A spectral density of acceleration noise has units m^2/s^3.
* You may reuse your own functions across lessons, e.g. call
  joseph_covariance inside kf_update.
"""

from __future__ import annotations

import numpy as np

# ==========================================================================
# Lesson 1 - Random vectors and least squares     grader: gnclab check m05.L1
# ==========================================================================


def sample_mean_cov(X):
    """Sample mean and UNBIASED sample covariance of the rows of X.

    X has shape (N, n): N samples of an n-vector. Return (m, P) with m of
    shape (n,) and P of shape (n, n). Do not call np.cov.
    """
    raise NotImplementedError


def transform_gaussian(m, P, A, b=None):
    """Mean and covariance of y = A x + b when x has mean m and covariance P.

    A has shape (p, n), so y has p components (p may differ from n).
    b is a p-vector or None (no offset). Return (m_y, P_y).
    """
    raise NotImplementedError


def gaussian_samples(m, P, n, rng):
    """Draw n samples of N(m, P). Return an array of shape (n, len(m)).

    Use the Cholesky factor of P (P symmetric positive definite) and take
    all random numbers from `rng` (a numpy Generator), e.g.
    rng.standard_normal(...). The same seed must give the same samples.
    """
    raise NotImplementedError


def wls(H, y, W):
    """Weighted least squares: minimise (y - H x)^T W (y - H x).

    H has shape (m, n) with m >= n and full column rank; y has shape (m,);
    W (m, m) is symmetric positive definite (usually W = R^-1).
    Return (x_hat, P) with P = (H^T W H)^-1, the estimate covariance when
    W = R^-1.

    Accuracy: relative error <= 1e-7 in x_hat for cond(H) up to about 2e7
    when the data fit exactly.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 2 - Linear Kalman filter                  grader: gnclab check m05.L2
# ==========================================================================


def kf_predict(x, P, F, Q):
    """Time update. Return (x_minus, P_minus) for the next step."""
    raise NotImplementedError


def joseph_covariance(P, K, H, R):
    """Posterior covariance after an update with an ARBITRARY gain K (n, m).

    P is the prior covariance. The result must be correct for any K, not
    only for the optimal Kalman gain, and symmetric.
    """
    raise NotImplementedError


def kf_update(x, P, z, H, R):
    """Measurement update with the optimal gain.

    Return (x_plus, P_plus, nu, S): nu = innovation (m,), S = innovation
    covariance (m, m). P_plus must be symmetric, positive definite and
    accurate, also when P is large and R is small (e.g. P ~ 1e8, R ~ 1e-4).
    Round-off sets a limit: no double-precision update can promise the sign
    of an eigenvalue of P_plus near eps * max|P| (about 2e-8 for P ~ 1e8).
    """
    raise NotImplementedError


def kalman_filter(x0, P0, F, Q, H, R, zs):
    """Run the filter over the measurements zs (shape (N, m)).

    x0, P0 describe the state at k = 0, where there is no measurement.
    zs[k-1] is the measurement at step k = 1..N: for each one, predict
    first, then update.
    Return (xs, Ps, nus, Ss) with shapes (N+1, n), (N+1, n, n), (N, m),
    (N, m, m). xs[0], Ps[0] are x0, P0; xs[k], Ps[k] are the posterior
    after the measurement at step k.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 3 - Continuous to discrete                grader: gnclab check m05.L3
# ==========================================================================


def discretize_zoh(A, B, dt):
    """Zero-order-hold discretisation of dx/dt = A x + B u.

    Return (Phi, Gamma) with x_{k+1} = Phi x_k + Gamma u_k, u constant over
    the step. Must work for a singular A (for example a double integrator).
    """
    raise NotImplementedError


def van_loan(A, G, Qc, dt):
    """Van Loan's method. Return (Phi, Qd) for dx/dt = A x + G w.

    Phi = expm(A dt), Qd = integral_0^dt Phi(s) G Qc G^T Phi(s)^T ds.
    G has shape (n, p), Qc (p, p). Qd must be symmetric.
    """
    raise NotImplementedError


def cv_model(dt, q, dim=1):
    """Constant-velocity model with continuous white-noise acceleration.

    The acceleration in each axis is white noise with spectral density q
    (m^2/s^3), axes independent. State order:
    [p_1, ..., p_dim, v_1, ..., v_dim]. Return (F, Q), each (2 dim, 2 dim),
    exact for any dt.
    """
    raise NotImplementedError


def gauss_markov(tau, sigma, dt):
    """Exact discretisation of a first-order Gauss-Markov process.

    dx/dt = -x / tau + w, scaled so that the stationary standard deviation
    is sigma. Return (phi, q_d), floats, with x_{k+1} = phi x_k + w_k and
    var(w_k) = q_d. Must be exact for any dt, also dt > tau.
    """
    raise NotImplementedError


# ==========================================================================
# Lesson 4 - Consistency, observability, smoothing grader: gnclab check m05.L4
# ==========================================================================


def nees(err, P):
    """Normalised (estimation or innovation) error squared: err^T P^-1 err.

    err has shape (n,) and P (n, n): return a float. Also accept stacks:
    err (N, n) and P (N, n, n): return shape (N,). Use the same function
    for NIS (err = innovation, P = S).
    """
    raise NotImplementedError


def chi2_bounds(dof, n_runs, alpha=0.05):
    """Two-sided (1 - alpha) acceptance interval (lo, hi) for the AVERAGE of
    n_runs independent NEES (or NIS) values that each have `dof` degrees of
    freedom, for a consistent filter. You may use scipy.stats.chi2 here.
    """
    raise NotImplementedError


def observability_matrix(F, H):
    """Observability matrix [H; H F; H F^2; ...; H F^(n-1)], shape (n m, n)."""
    raise NotImplementedError


def rts_smoother(xf, Pf, F, Q):
    """Rauch-Tung-Striebel smoother for a time-invariant model.

    xf (N+1, n) and Pf (N+1, n, n) are the filter's posterior estimates,
    exactly as returned by kalman_filter (index 0 = initial estimate).
    Recompute the predictions from F and Q. Return (xs, Ps) with the same
    shapes: the smoothed estimates given ALL measurements.
    """
    raise NotImplementedError
