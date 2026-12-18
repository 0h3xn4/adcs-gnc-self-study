"""Pictures for the Module 5 "See it" cells.

They use numpy and scipy as the engine, so they work before you write any
code. They show behaviour, not your implementation.
"""

from __future__ import annotations

import functools

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import scipy.linalg as sla
from scipy import stats

from gnclab.viz import slider


def _ellipse(P, k=1.0, n=200):
    t = np.linspace(0, 2 * np.pi, n)
    L = np.linalg.cholesky(P)
    return k * (L @ np.vstack([np.cos(t), np.sin(t)]))


def sampling_explorer():
    """Sliders: two standard deviations and a correlation. Shows samples from
    N(0, P) made with a Cholesky factor, and the 1- and 2-sigma ellipses.

    The count of samples inside the 2-sigma ellipse is the lesson's "See it"
    question. It shows only after the learner ticks the box (predict first).
    """
    from ipywidgets import Checkbox

    from gnclab.viz import _live as interact

    def show(sigma1=2.0, sigma2=1.0, rho=0.6, count=False):
        P = np.array([[sigma1 ** 2, rho * sigma1 * sigma2], [rho * sigma1 * sigma2, sigma2 ** 2]])
        rng = np.random.default_rng(0)
        X = rng.standard_normal((2000, 2)) @ np.linalg.cholesky(P).T
        fig, ax = plt.subplots(figsize=(5.5, 5))
        ax.plot(X[:, 0], X[:, 1], ".", ms=2, alpha=0.4)
        for k, style in [(1, "k-"), (2, "k--")]:
            ax.plot(*_ellipse(P, k), style, lw=1.2, label=f"{k}-sigma ellipse")
        if count:
            inside = np.mean(np.einsum("ij,ij->i", X, np.linalg.solve(P, X.T).T) <= 4)
            title = f"{inside:.1%} of samples inside the 2-sigma ellipse"
        else:
            title = f"{len(X)} samples from N(0, P)"
        ax.set(aspect="equal", xlim=(-7, 7), ylim=(-7, 7), xlabel="x1", ylabel="x2", title=title)
        ax.legend(loc="upper left")
        plt.show()

    interact(show, sigma1=slider("sigma1, standard deviation of x1 (-)",
                                 min=0.2, max=3, step=0.1, value=2.0),
             sigma2=slider("sigma2, standard deviation of x2 (-)", min=0.2, max=3, step=0.1, value=1.0),
             rho=slider("rho, correlation of x1 and x2 (-)", min=-0.99, max=0.99, step=0.01, value=0.6),
             count=Checkbox(value=False, indent=False, style={"description_width": "initial"},
                            description="Count the samples inside the 2-sigma ellipse "
                                        "(predict the fraction first)"))


def conditioning_demo():
    """Polynomial fits of growing degree with exact data: relative error of the
    normal equations versus an orthogonal (QR/SVD) solver."""
    t = np.linspace(0, 1, 40)
    rng = np.random.default_rng(1)
    rows = []
    for deg in range(2, 14):
        H = np.vander(t, deg + 1, increasing=True)
        x = rng.normal(size=deg + 1)
        y = H @ x
        x_ne = np.linalg.solve(H.T @ H, H.T @ y)
        x_qr = sla.lstsq(H, y)[0]
        err = lambda a: np.linalg.norm(a - x) / np.linalg.norm(x)  # noqa: E731
        rows.append((np.linalg.cond(H), err(x_ne), err(x_qr)))
    rows = np.array(rows)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.loglog(rows[:, 0], rows[:, 1], "o-", label="normal equations")
    ax.loglog(rows[:, 0], rows[:, 2], "s-", label="orthogonal (QR / SVD)")
    ax.loglog(rows[:, 0], rows[:, 0] * 1.1e-16, "k:", label="cond(H) * eps")
    ax.loglog(rows[:, 0], rows[:, 0] ** 2 * 1.1e-16, "k--", label="cond(H)^2 * eps")
    ax.set(xlabel="cond(H)", ylabel="relative error of x_hat", ylim=(1e-17, 10),
           title="Exact data, polynomial fit of growing degree")
    ax.legend()
    plt.show()


def kf_batch_demo(n=40, p0=4.0, r=1.0, seed=2):
    """A random constant: the Kalman filter estimate after k measurements, and
    the batch weighted least-squares estimate from the same k measurements."""
    rng = np.random.default_rng(seed)
    x_true = rng.normal() * np.sqrt(p0)
    z = x_true + np.sqrt(r) * rng.standard_normal(n)
    x, p = 0.0, p0
    xs, ps, xb = [], [], []
    for k in range(n):
        K = p / (p + r)
        x, p = x + K * (z[k] - x), (1 - K) * p
        xs.append(x)
        ps.append(p)
        info = 1 / p0 + (k + 1) / r
        xb.append((0.0 / p0 + z[:k + 1].sum() / r) / info)
    k = np.arange(1, n + 1)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(k, z, ".", color="0.6", label="measurements")
    ax.plot(k, xs, "-", lw=2, label="Kalman filter")
    ax.plot(k, xb, "k--", lw=1, label="batch WLS (prior + first k)")
    ax.fill_between(k, np.array(xs) - 2 * np.sqrt(ps), np.array(xs) + 2 * np.sqrt(ps),
                    alpha=0.2, label="filter ±2 sigma")
    ax.axhline(x_true, color="tab:red", lw=1, label="truth")
    ax.set(xlabel="k", ylabel="x", title="Q = 0: the two curves lie on top of each other")
    ax.legend(fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.2))  # under the plot
    plt.show()


def discretization_demo(q=1.0):
    """Elements of Q_d for the constant-velocity model versus dt: exact (Van Loan),
    the first-order approximation G Qc G^T dt, and the piecewise-constant model."""
    dts = np.logspace(-3, 1, 60)
    A = np.array([[0.0, 1.0], [0.0, 0.0]])
    GQG = np.array([[0.0, 0.0], [0.0, q]])
    exact = []
    for dt in dts:
        M = np.block([[-A, GQG], [np.zeros((2, 2)), A.T]]) * dt
        E = sla.expm(M)
        exact.append(E[2:, 2:].T @ E[:2, 2:])
    exact = np.array(exact)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    ax[0].loglog(dts, exact[:, 0, 0], lw=2,
                 label=f"exact: position variance (q = {q:g} m^2/s^3, spectral density)")
    ax[0].loglog(dts, q * dts ** 4 / 4, "--",
                 label=f"piecewise-constant accel: dt^4/4 (q = {q:g} m^2/s^4, accel variance)")
    ax[0].loglog(dts, exact[:, 1, 1], lw=2, label="exact: velocity variance")
    ax[0].set(xlabel="dt (s)", ylabel="variance (m^2, m^2/s^2)",
              title="Q_d elements: the two models\nread q in different units")
    ax[0].legend(fontsize=8, loc="upper left", bbox_to_anchor=(0, -0.2))  # under the plot
    corr = exact[:, 0, 1] / np.sqrt(exact[:, 0, 0] * exact[:, 1, 1])
    ax[1].semilogx(dts, corr, lw=2)
    ax[1].set(xlabel="dt (s)", ylim=(0, 1.05),
              title="correlation of position and\nvelocity noise in Q_d")
    ax[1].text(1.5e-3, 0.3, "G Qc G^T dt has zero correlation\nand zero position variance")
    plt.show()


def _cv(dt, q):
    F = np.array([[1.0, dt], [0.0, 1.0]])
    Q = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
    return F, Q


def _mc_nees(q_true, q_filter, r=1.0, dt=1.0, steps=60, runs=100, seed=3):
    """NEES and NIS of a constant-velocity Kalman filter, Monte Carlo over `runs` runs.

    The covariance P and the gain K do not depend on the data, so they are computed once
    per step and the runs go through the filter together, as columns of one array. The
    random numbers are drawn in the same order as one run after the other would draw them.
    """
    return _mc_nees_cached(float(q_true), float(q_filter), float(r), float(dt), int(steps),
                           int(runs), int(seed))


@functools.lru_cache(maxsize=32)
def _mc_nees_cached(q_true, q_filter, r, dt, steps, runs, seed):
    rng = np.random.default_rng(seed)
    F, Qt = _cv(dt, q_true)
    _, Qf = _cv(dt, q_filter)
    H = np.array([[1.0, 0.0]])
    P0 = np.diag([10.0, 1.0])
    Lt = np.linalg.cholesky(Qt)
    # per run: 2 numbers for x0, then per step 2 for the process noise and 1 for the measurement
    draws = rng.standard_normal((runs, 2 + 3 * steps))
    x = draws[:, :2] @ np.linalg.cholesky(P0).T
    noise = draws[:, 2:].reshape(runs, steps, 3)
    xh, P = np.zeros((runs, 2)), P0.copy()
    nees = np.zeros((runs, steps))
    nis = np.zeros((runs, steps))
    for k in range(steps):
        x = x @ F.T + noise[:, k, :2] @ Lt.T
        z = x @ H.T + np.sqrt(r) * noise[:, k, 2:]
        xh, P = xh @ F.T, F @ P @ F.T + Qf
        S = H @ P @ H.T + r
        K = P @ H.T / S
        nu = z - xh @ H.T
        nis[:, k] = nu[:, 0] ** 2 / S[0, 0]
        xh = xh + nu @ K.T
        IKH = np.eye(2) - K @ H
        P = IKH @ P @ IKH.T + r * K @ K.T
        e = x - xh
        nees[:, k] = np.einsum("ij,ji->i", e, np.linalg.solve(P, e.T))
    nees.setflags(write=False)
    nis.setflags(write=False)
    return nees, nis


def consistency_demo():
    """Slider: ratio of the filter's q to the true q. 100 Monte Carlo runs of a
    constant-velocity tracker; average NEES and NIS with 95 % chi-square bounds."""
    from gnclab.viz import _live as interact

    def show(q_ratio=1.0):
        runs = 100
        nees, nis = _mc_nees(1.0, q_ratio, runs=runs)
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
        for a, data, dof, name in [(ax[0], nees, 2, "NEES"), (ax[1], nis, 1, "NIS")]:
            lo = stats.chi2.ppf(0.025, dof * runs) / runs
            hi = stats.chi2.ppf(0.975, dof * runs) / runs
            a.plot(data.mean(axis=0), lw=1.5, label=f"average {name}")
            a.axhspan(lo, hi, color="tab:green", alpha=0.2, label="95 % bounds")
            a.set(xlabel="step", yscale="log", title=f"{name}, q_filter / q_true = {q_ratio:.3g}")
            # plain numbers at 1, 2, 5 x 10^k; the default prints crowded "2.4x10^0" labels
            a.yaxis.set_major_locator(mticker.LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
            a.yaxis.set_major_formatter(mticker.FormatStrFormatter("%g"))
            a.yaxis.set_minor_formatter(mticker.NullFormatter())
            a.legend(fontsize=8)
        plt.show()

    interact(show, q_ratio=slider("q_filter / q_true (-)",
                                  log=True, base=10, min=-3, max=2, step=0.25, value=1.0))


def smoother_demo(seed=4):
    """Truth, filter and RTS smoother for a constant-velocity target, with
    ±2-sigma bands of the position error."""
    rng = np.random.default_rng(seed)
    F, Q = _cv(1.0, 0.05)
    H = np.array([[1.0, 0.0]])
    R = 4.0
    N = 60
    x = np.array([0.0, 1.0])
    X, Z = [], []
    for _ in range(N):
        x = F @ x + np.linalg.cholesky(Q) @ rng.standard_normal(2)
        X.append(x)
        Z.append(x[0] + 2.0 * rng.standard_normal())
    X = np.array(X)
    xh, P = np.array([0.0, 0.0]), np.diag([100.0, 10.0])
    xf, Pf, xp, Pp = [], [], [], []
    for z in Z:
        xh, P = F @ xh, F @ P @ F.T + Q
        xp.append(xh)
        Pp.append(P)
        S = P[0, 0] + R
        K = P[:, 0] / S
        xh = xh + K * (z - xh[0])
        P = P - np.outer(K, K) * S
        xf.append(xh)
        Pf.append(P)
    xs, Ps = list(xf), list(Pf)
    for k in range(N - 2, -1, -1):
        C = Pf[k] @ F.T @ np.linalg.inv(Pp[k + 1])
        xs[k] = xf[k] + C @ (xs[k + 1] - xp[k + 1])
        Ps[k] = Pf[k] + C @ (Ps[k + 1] - Pp[k + 1]) @ C.T
    xf, xs = np.array(xf), np.array(xs)
    sf = 2 * np.sqrt([p[0, 0] for p in Pf])
    ss = 2 * np.sqrt([p[0, 0] for p in Ps])
    k = np.arange(1, N + 1)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(k, xf[:, 0] - X[:, 0], label="filter error")
    ax.plot(k, xs[:, 0] - X[:, 0], label="smoother error")
    ax.fill_between(k, -sf, sf, alpha=0.15, label="filter ±2 sigma")
    ax.fill_between(k, -ss, ss, alpha=0.3, label="smoother ±2 sigma")
    ax.set(xlabel="k", ylabel="position error (m)", ylim=(-6, 6),
           title="The smoother uses future data too: smaller errors, except at the end")
    ax.legend(fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.2))  # under the plot
    plt.show()
