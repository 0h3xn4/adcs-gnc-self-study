"""Pictures for the Module 8 lesson notebooks ("See it" cells).

They use numpy and scipy as the engine, so they work before you write any
code. They show behaviour, not implementations of the graded functions.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from gnclab.constants import MU_EARTH as MU, R_EARTH as R_E, OMEGA_EARTH as W_E
from gnclab.viz import slider


def _vis_viva(r, a, mu=1.0):
    return np.sqrt(mu * (2 / r - 1 / a))


def transfer_compare():
    """Total delta-v (in units of the initial circular speed) of Hohmann and
    bi-elliptic transfers versus the radius ratio R = r2 / r1, for four fixed
    rb / r1. Where r2 > rb the bi-elliptic curve uses rb = r2 (= Hohmann).
    The rb -> infinity limit (Vallado Eq. 6-7) is not drawn."""
    R = np.linspace(2, 80, 400)
    hoh = []
    for x in R:
        at = (1 + x) / 2
        hoh.append(_vis_viva(1, at) - 1 + _vis_viva(x, x) - _vis_viva(x, at))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(R, hoh, "k", lw=2.5, label="Hohmann")
    for rb_over_r1 in (15, 40, 100, 400):
        tot = []
        for x in R:
            rb = max(rb_over_r1, x)
            a1, a2 = (1 + rb) / 2, (rb + x) / 2
            tot.append(_vis_viva(1, a1) - 1 + _vis_viva(rb, a2) - _vis_viva(rb, a1)
                       + _vis_viva(x, a2) - _vis_viva(x, x))
        ax.plot(R, tot, label=f"bi-elliptic, rb = {rb_over_r1} r1")
    ax.set(xlabel="R = r2 / r1", ylabel="total delta-v / v_c1",
           title="Which transfer is cheaper? (crossings move down as rb grows)")
    ax.legend()
    ax.grid(alpha=0.3)
    plt.show()


def _f2b(_, y):
    return np.concatenate([y[3:], -MU * y[:3] / np.linalg.norm(y[:3]) ** 3])


def pass_geometry(lat_deg=48.0, lon_deg=11.0, alt_km=500.0, inc_deg=97.4):
    """Range, range rate and elevation of the LEO passes over one ground station
    during 12 h. The station rotates with the Earth."""
    a = R_E + alt_km * 1e3
    v = np.sqrt(MU / a)
    i = np.radians(inc_deg)
    y0 = np.array([a, 0, 0, 0, v * np.cos(i), v * np.sin(i)])
    t = np.arange(0, 12 * 3600, 10.0)
    Y = solve_ivp(_f2b, (0, t[-1]), y0, t_eval=t, rtol=1e-10, atol=1e-6).y.T
    lat, lon = np.radians(lat_deg), np.radians(lon_deg)
    th = lon + W_E * t
    S = R_E * np.column_stack([np.cos(lat) * np.cos(th), np.cos(lat) * np.sin(th),
                               np.full_like(t, np.sin(lat))])
    SV = np.cross([0, 0, W_E], S)
    d = Y[:, :3] - S
    rho = np.linalg.norm(d, axis=1)
    rdot = np.sum(d * (Y[:, 3:] - SV), axis=1) / rho
    el = np.degrees(np.arcsin(np.sum(d * S, axis=1) / (rho * R_E)))
    vis = el > 10
    fig, ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    for k, (y, lab) in enumerate([(rho / 1e3, "range (km)"), (rdot / 1e3, "range rate (km/s)"),
                                  (el, "elevation (deg)")]):
        ax[k].plot(t / 3600, np.where(vis, y, np.nan), ".", ms=2)
        ax[k].set_ylabel(lab)
        ax[k].grid(alpha=0.3)
    ax[2].set_xlabel("time (h)")
    ax[0].set_title(f"Passes above 10 deg elevation: {vis.sum()} samples of 10 s")
    plt.show()


def _cw_A(n):
    A = np.zeros((6, 6))
    A[:3, 3:] = np.eye(3)
    A[3, 0], A[3, 4], A[4, 3], A[5, 2] = 3 * n ** 2, 2 * n, -2 * n, -n ** 2
    return A


def cw_explorer():
    """Sliders: initial RIC relative state. Shows the in-plane CW trajectory
    (in-track horizontal, radial vertical) over three orbits."""
    from gnclab.viz import _live as interact

    n = np.sqrt(MU / (R_E + 400e3) ** 3)
    T = 2 * np.pi / n
    A = _cw_A(n)

    ts = np.linspace(0, 3 * T, 600)
    Phi = [expm(A * t) for t in ts]     # the state transition matrices do not depend on the sliders

    def show(x0=100.0, y0=0.0, xdot0=0.0, ydot0=0.0):
        X = np.array([P @ np.array([x0, y0, 0, xdot0, ydot0, 0]) for P in Phi])
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(X[:, 1], X[:, 0])
        ax.plot(X[0, 1], X[0, 0], "go", label="start")
        for k in (1, 2, 3):
            j = int(k * (len(ts) - 1) / 3)
            ax.plot(X[j, 1], X[j, 0], "k+", ms=10)
        ax.plot(0, 0, "r*", ms=12, label="target")
        ax.set(xlabel="in-track y (m)", ylabel="radial x (m)",
               title="CW, 400 km orbit, 3 orbits (+ = each orbit)")
        ax.grid(alpha=0.3)
        ax.legend()
        ax.set_aspect("equal", adjustable="datalim")
        plt.show()

    interact(show,
             # starts 100 m above the target: a drift, so the plot is not empty at first
             x0=slider("x0, radial, + away from Earth (m)", min=-1000, max=1000, step=50, value=100),
             y0=slider("y0, in-track, + along the velocity (m)", min=-2000, max=2000, step=100, value=0),
             xdot0=slider("x-dot0, radial rate (m/s)", min=-1, max=1, step=0.05, value=0),
             ydot0=slider("y-dot0, in-track rate (m/s)", min=-2, max=2, step=0.05, value=0))
