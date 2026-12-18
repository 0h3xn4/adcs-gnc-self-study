"""Pictures for the Module 9 lesson notebooks ("See it" cells).

SPOILER WARNING (mild): these helpers integrate the equations of motion
with scipy and solve small optimisation problems numerically. They show
behaviour, not your workspace functions. Do not copy from them.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

from gnclab.constants import G0
from gnclab.viz import slider


def _stage(F=15600.0, m0=4900.0, isp=311.0):
    mdot = F / (isp * G0)
    return lambda t: F / (m0 - mdot * t)


def gravity_turn_fan(g=1.62, burn=420.0):
    """Gravity turns from the same start speed with different initial
    flight-path angles. Shows how sensitive the turn is to the pitch kick."""
    a = _stage()

    def f(t, y):   # Cartesian, thrust along the velocity
        V = np.hypot(y[2], y[3])
        return [y[2], y[3], a(t) * y[2] / V, a(t) * y[3] / V - g]

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for gam0 in [84, 86, 88, 89, 89.5]:
        V0 = 30.0
        y0 = [0, 0, V0 * np.cos(np.radians(gam0)), V0 * np.sin(np.radians(gam0))]
        s = solve_ivp(f, (0, burn), y0, max_step=1.0, rtol=1e-8)
        ax[0].plot(s.y[0] / 1e3, s.y[1] / 1e3, label=f"gamma0 = {gam0} deg")
        ax[1].plot(s.t, np.degrees(np.arctan2(s.y[3], s.y[2])))
    ax[0].set(xlabel="downrange (km)", ylabel="altitude (km)", title="gravity turns, flat Moon")
    ax[1].set(xlabel="t (s)", ylabel="flight-path angle (deg)")
    ax[0].legend(fontsize=8)
    plt.tight_layout()
    plt.show()


def _min_energy_numeric(r0, v0, g, tf, n=200):
    """Minimum-energy thrust profile by discretised least squares (no closed form)."""
    dt = tf / n
    # final state is linear in the n piecewise-constant inputs (per axis)
    k = np.arange(n)
    Br = dt ** 2 * (n - k - 0.5)          # effect of input k on final position
    Bv = dt * np.ones(n)                  # effect on final velocity
    M = np.vstack([Br, Bv])
    u = np.zeros((n, 3))
    for i in range(3):
        rf_free = r0[i] + v0[i] * tf + 0.5 * g[i] * tf ** 2
        vf_free = v0[i] + g[i] * tf
        rhs = -np.array([rf_free, vf_free])
        u[:, i] = M.T @ np.linalg.solve(M @ M.T, rhs)
    return (k + 0.5) * dt, u


def descent_tgo_explorer():
    """Slider for the flight time: minimum-energy thrust profile and the
    delta-v it costs. Solved numerically, not with the lesson's formula."""
    from gnclab.viz import _live as interact

    r0, v0, g = np.array([2000.0, -500, 1500]), np.array([-40.0, 10, -30]), np.array([0, 0, -1.62])
    tfs = np.linspace(25, 250, 90)
    dvs = []
    for tf in tfs:
        t, u = _min_energy_numeric(r0, v0, g, tf)
        dvs.append(np.sum(np.linalg.norm(u, axis=1)) * tf / len(t))

    def show(t_f=70.0):
        t, u = _min_energy_numeric(r0, v0, g, t_f)
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
        ax[0].plot(t, np.linalg.norm(u, axis=1), "k", label="|a_cmd|")
        for i, c in enumerate("xyz"):
            ax[0].plot(t, u[:, i], "--", lw=1, label=f"a_{c}")
        ax[0].set(xlabel="t (s)", ylabel="thrust acceleration (m/s^2)",
                  title=f"minimum-energy profile, t_f = {t_f:.0f} s")
        ax[0].legend(fontsize=8)
        ax[1].plot(tfs, dvs)
        ax[1].axvline(t_f, color="r")
        ax[1].set(xlabel="t_f (s)", ylabel="delta-v (m/s)", title="cost of the flight time")
        plt.tight_layout()
        plt.show()

    interact(show, t_f=slider("flight time t_f (s)", min=25, max=250, step=5, value=70))
