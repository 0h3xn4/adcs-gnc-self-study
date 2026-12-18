"""Pictures for the Module 6 lesson notebooks ("See it" cells).

They use numpy and scipy as the engine, so they work before you write any
code. They show behaviour, not implementations. The plot helpers at the end
take YOUR filter output and draw it.
"""

from __future__ import annotations

import functools

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.stats import chi2

from gnclab.viz import slider


def _ellipse(ax, mean, cov, nsig=2.0, **kw):
    val, vec = np.linalg.eigh(cov)
    t = np.linspace(0, 2 * np.pi, 200)
    pts = vec @ (nsig * np.sqrt(np.clip(val, 0, None))[:, None] * np.vstack([np.cos(t), np.sin(t)]))
    ax.plot(mean[0] + pts[0], mean[1] + pts[1], **kw)


def _polar(rb):
    return np.array([rb[0] * np.cos(rb[1]), rb[0] * np.sin(rb[1])])


def linearization_banana():
    """Sliders: range, range noise, bearing noise. Shows the true distribution of a
    range/bearing fix in x-y (Monte Carlo) against its linearised Gaussian."""
    from gnclab.viz import _live as interact

    def show(range_m=100.0, sigma_range_m=2.0, sigma_bearing_deg=15.0):
        rng = np.random.default_rng(0)
        s = np.radians(sigma_bearing_deg)
        rb = np.c_[range_m + sigma_range_m * rng.normal(size=4000), s * rng.normal(size=4000)]
        xy = np.array([_polar(v) for v in rb])
        m0 = np.array([range_m, 0.0])
        Pp = np.diag([sigma_range_m ** 2, s ** 2])
        h = 1e-6
        J = np.column_stack([(_polar(m0 + h * e) - _polar(m0 - h * e)) / (2 * h) for e in np.eye(2)])
        fig, ax = plt.subplots(figsize=(6.5, 5))
        ax.plot(xy[:, 0], xy[:, 1], ".", ms=2, color="0.6", label="Monte Carlo samples")
        _ellipse(ax, xy.mean(axis=0), np.cov(xy.T), color="tab:green", lw=2, label="sample mean / 2-sigma")
        ax.plot(*xy.mean(axis=0), "o", color="tab:green")
        _ellipse(ax, _polar(m0), J @ Pp @ J.T, color="tab:red", lw=2, ls="--",
                 label="linearised mean / 2-sigma")
        ax.plot(*_polar(m0), "x", color="tab:red", ms=10)
        ax.plot(0, 0, "k^", label="sensor")
        ax.set(xlabel="x (m)", ylabel="y (m)", title="Polar to Cartesian: truth vs linearisation")
        ax.axis("equal")
        ax.legend(loc="upper left", fontsize=8)
        plt.show()
        print(f"mean x: samples {xy[:, 0].mean():.2f} m, linearised {range_m:.2f} m")

    interact(show,
             range_m=slider("range (m)", min=10, max=1000, step=10, value=100),
             sigma_range_m=slider("range noise, 1 sigma (m)", min=0.1, max=20, step=0.1, value=2.0),
             sigma_bearing_deg=slider("bearing noise, 1 sigma (deg)",
                                      min=0.5, max=45, step=0.5, value=15.0))


def _wahba_spread(angle_deg, noise_deg):
    """1-sigma attitude error (deg) about each body axis, 1500 noisy pairs (scipy solver).
    Cached, so a slider that comes back to a value redraws at once."""
    return _wahba_spread_cached(round(float(angle_deg), 9), round(float(noise_deg), 9))


@functools.lru_cache(maxsize=256)
def _wahba_spread_cached(angle_deg, noise_deg):
    rng = np.random.default_rng(1)
    a = np.radians(angle_deg)
    r = np.array([[1.0, 0.0, 0.0], [np.cos(a), np.sin(a), 0.0]])
    s = np.radians(noise_deg)
    noise = rng.normal(size=(1500, *r.shape))     # the same numbers as 1500 draws of r.shape
    err = []
    for n in noise:
        b = r + s * n
        b /= np.linalg.norm(b, axis=1, keepdims=True)
        R, _ = Rot.align_vectors(b, r)          # identity attitude, so R is the error
        err.append(R.inv().as_rotvec())
    std = np.degrees(np.std(err, axis=0))
    std.setflags(write=False)
    return std


def wahba_geometry():
    """Sliders: angle between two measured directions and their noise. Shows the
    scatter of the optimal attitude error about each body axis (scipy solver)."""
    from gnclab.viz import _live as interact

    def show(angle_deg=90.0, noise_deg=0.5):
        std = _wahba_spread(angle_deg, noise_deg)
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.bar(["about b1 (x)", "in-plane normal (y)", "plane normal (z)"], std,
               color=["tab:red", "tab:green", "tab:blue"])
        ax.set(ylabel="1-sigma error (deg)",
               title=f"Two vectors {angle_deg:.0f} deg apart, noise {noise_deg:.2f} deg")
        plt.show()

    interact(show, angle_deg=slider("angle between the two directions (deg)",
                                    min=2, max=90, step=1, value=90),
             noise_deg=slider("noise per vector axis, 1 sigma (deg)",
                              min=0.05, max=2, step=0.05, value=0.5))


# ---- helpers that plot YOUR results --------------------------------------------

def plot_errors_with_bounds(t, err, sigma, labels=None, title="", scale=1.0, unit=""):
    """Plot estimation errors err (N, k) with +/-3 sigma bounds sigma (N, k)."""
    err, sigma = np.atleast_2d(err), np.atleast_2d(sigma)
    k = err.shape[1]
    labels = labels or [f"x{i + 1}" for i in range(k)]
    fig, axes = plt.subplots(k, 1, figsize=(8, 1.7 * k), sharex=True)
    for i, ax in enumerate(np.atleast_1d(axes)):
        ax.plot(t, scale * err[:, i], lw=0.8)
        ax.plot(t, 3 * scale * sigma[:, i], "r--", lw=0.8)
        ax.plot(t, -3 * scale * sigma[:, i], "r--", lw=0.8)
        ax.set_ylabel(f"{labels[i]} {unit}".strip())
    np.atleast_1d(axes)[0].set_title(title or "error and +/-3 sigma")
    np.atleast_1d(axes)[-1].set_xlabel("t (s)")
    plt.tight_layout()
    plt.show()


def plot_nees(t, nees, n, prob=0.99, title="Average NEES"):
    """nees: (M, N) NEES of M Monte Carlo runs. Draws the run average and the chi-square band."""
    nees = np.atleast_2d(nees)
    M = nees.shape[0]
    lo, hi = chi2.ppf([(1 - prob) / 2, (1 + prob) / 2], n * M) / M
    avg = nees.mean(axis=0)
    inside = np.mean((avg > lo) & (avg < hi))
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.plot(t, avg, lw=1)
    ax.axhline(n, color="k", lw=0.8)
    ax.axhspan(lo, hi, color="tab:green", alpha=0.15)
    ax.set(xlabel="t (s)", ylabel="NEES", yscale="log",
           title=f"{title}: {100 * inside:.0f}% inside the {100 * prob:.0f}% band ({M} runs)")
    plt.show()
