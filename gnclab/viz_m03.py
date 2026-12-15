"""Interactive pictures for the Module 3 lesson notebooks ("See it" cells).

These use numpy and scipy as the engine, so they work before you write any
code. They show behaviour, not implementations.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot

from gnclab.constants import MU_EARTH as MU, R_EARTH as RE
from gnclab.viz import slider, tidy_3d


def _rhs(t, y):
    r = y[:3]
    return np.concatenate([y[3:], -MU * r / np.linalg.norm(r) ** 3])


def _orbit(r0, v0, t_end, n=800):
    sol = solve_ivp(_rhs, (0, t_end), np.concatenate([r0, v0]), method="DOP853",
                    rtol=1e-10, atol=1e-3, t_eval=np.linspace(0, t_end, n))
    return sol.y


def _earth(ax):
    th = np.linspace(0, 2 * np.pi, 200)
    ax.fill(RE / 1e3 * np.cos(th), RE / 1e3 * np.sin(th), color="tab:blue", alpha=0.25)


def conic_explorer():
    """Sliders: speed (in units of circular speed) and flight-path angle at r0 = 7000 km.

    Shows the resulting conic, its energy, a and e.
    """
    from ipywidgets import interact

    r0 = 7.0e6
    vc = np.sqrt(MU / r0)

    def show(speed_ratio=1.0, fpa_deg=0.0):
        g = np.radians(fpa_deg)
        r = np.array([r0, 0.0, 0.0])
        v = speed_ratio * vc * np.array([np.sin(g), np.cos(g), 0.0])
        eps = v @ v / 2 - MU / r0
        h = np.cross(r, v)
        ev = np.cross(v, h) / MU - r / r0
        e = np.linalg.norm(ev)
        if eps < 0:
            a = -MU / (2 * eps)
            t_end = 2 * np.pi * np.sqrt(a ** 3 / MU)
            kind = "circle" if e < 1e-3 else "ellipse"
        else:
            a = np.inf if eps == 0 else -MU / (2 * eps)
            t_end = 6 * 3600.0
            kind = "parabola" if abs(e - 1) < 1e-3 else "hyperbola"
        y = _orbit(r, v, t_end) / 1e3
        r_p = np.linalg.norm(h) ** 2 / MU / (1 + e)
        impact = r_p < RE
        if impact:   # stop the trace where it reaches the surface
            below = np.flatnonzero(np.linalg.norm(y[:3], axis=0) < RE / 1e3)
            if below.size:
                y = y[:, :below[0] + 1]
            kind += ": impacts Earth (periapsis below the surface)"
        fig, ax = plt.subplots(1, 2, figsize=(10, 4.5), gridspec_kw={"width_ratios": [1.3, 1]})
        _earth(ax[0])
        ax[0].plot(y[0], y[1], "k-")
        ax[0].plot(r0 / 1e3, 0, "ro")
        ax[0].quiver(r0 / 1e3, 0, v[0], v[1], color="r", scale=5e4)
        if e > 1e-3:
            rp = ev / e * (np.linalg.norm(h) ** 2 / MU / (1 + e)) / 1e3
            ax[0].plot(*rp[:2], "g^", label="periapsis")
            ax[0].legend(loc="upper left")
        lim = min(1.1 * np.abs(y[:2]).max(), 1.2e5)
        ax[0].set(xlim=(-lim, lim), ylim=(-lim, lim), xlabel="x (km)", ylabel="y (km)",
                  aspect="equal")
        ax[0].xaxis.set_major_locator(plt.MaxNLocator(5))
        ax[0].yaxis.set_major_locator(plt.MaxNLocator(5))
        ax[0].set_title(kind, color="tab:red" if impact else "black")
        ax[1].axis("off")
        ax[1].text(0, 0.95, f"v / v_circ   = {speed_ratio:.3f}\n"
                   f"flight path  = {fpa_deg:+.1f} deg\n\n"
                   f"energy eps   = {eps / 1e6:+.4f} km^2/s^2\n"
                   f"a            = {a / 1e3:,.1f} km\n"
                   f"e            = {e:.4f}\n"
                   f"|h|          = {np.linalg.norm(h) / 1e6:,.1f} km^2/s",
                   va="top", family="monospace")
        plt.show()

    interact(show, speed_ratio=slider("speed at r0 = 7000 km, v / v_circ (-)",
                                      min=0.75, max=1.6, step=0.01, value=1.0),
             fpa_deg=slider("flight-path angle above the local horizontal (deg)",
                            min=-40, max=40, step=1, value=0))


def elements_explorer():
    """Sliders for the classical elements. Shows the orbit in 3-D with the node line."""
    from ipywidgets import interact

    def show(e=0.3, i_deg=50.0, raan_deg=40.0, argp_deg=60.0, nu_deg=30.0):
        a = 2.0e7
        p = a * (1 - e * e)
        A = (Rot.from_euler("ZXZ", [raan_deg, i_deg, argp_deg], degrees=True)).as_matrix()
        nus = np.linspace(0, 2 * np.pi, 300)
        pts = np.array([p / (1 + e * np.cos(t)) * np.array([np.cos(t), np.sin(t), 0]) for t in nus])
        orbit = (A @ pts.T) / 1e6                       # in 1000 km: short tick labels
        nu = np.radians(nu_deg)
        sat = A @ (p / (1 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0])) / 1e6
        peri = A @ np.array([a * (1 - e), 0, 0]) / 1e6
        node = np.array([np.cos(np.radians(raan_deg)), np.sin(np.radians(raan_deg)), 0])
        fig = plt.figure(figsize=(7, 6))
        ax = fig.add_subplot(projection="3d")
        ax.plot(*orbit, "k-")
        th = np.linspace(0, 2 * np.pi, 100)
        ax.plot(26 * np.cos(th), 26 * np.sin(th), 0 * th, color="0.7", lw=0.8)
        ax.plot(*np.outer([-26, 26], node).T, "b--", lw=1, label="line of nodes")
        ax.plot([0, peri[0]], [0, peri[1]], [0, peri[2]], "g-", label="to periapsis")
        ax.plot([0, sat[0]], [0, sat[1]], [0, sat[2]], "r-", label="to satellite")
        ax.scatter(*sat, color="r")
        ax.quiver(0, 0, 0, 26, 0, 0, color="0.4", arrow_length_ratio=0.05)
        # under the arrow tip: further out the label runs into the tick labels
        ax.text(26, 0, -3, "x (vernal equinox)", color="0.4", ha="center", va="top", fontsize=9,
                bbox={"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1})
        ax.set(xlim=(-26, 26), ylim=(-26, 26), zlim=(-26, 26),
               xlabel="x (1000 km)", ylabel="y (1000 km)", zlabel="z (1000 km)")
        ax.set_box_aspect((1, 1, 1))
        tidy_3d(ax, nbins=4, labelpad=14)
        ax.legend(loc="upper left", fontsize=8)
        plt.show()

    interact(show, e=slider("eccentricity e (-)", min=0, max=0.9, step=0.01, value=0.3, continuous_update=False),
             i_deg=slider("inclination i to the ECI equator (deg)", min=0, max=180, step=1, value=50, continuous_update=False),
             raan_deg=slider("RAAN, from the vernal equinox x (deg)", min=0, max=360, step=5, value=40, continuous_update=False),
             argp_deg=slider("argument of perigee, from the node (deg)",
                             min=0, max=360, step=5, value=60, continuous_update=False),
             nu_deg=slider("true anomaly, from perigee (deg)", min=0, max=360, step=5, value=30, continuous_update=False))


def kepler_equation_plot():
    """M = E - e sin E for several e. Near E = 0 the curve flattens as e -> 1."""
    E = np.linspace(0, 2 * np.pi, 400)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for e in [0.0, 0.5, 0.9, 0.99]:
        ax[0].plot(E, E - e * np.sin(E), label=f"e = {e}")
        ax[1].semilogy(E, 1 - e * np.cos(E), label=f"e = {e}")
    ax[0].set(xlabel="E (rad)", ylabel="M (rad)", title="Kepler's equation M(E)")
    ax[1].set(xlabel="E (rad)", ylabel="dM/dE = 1 - e cos E",
              title="Slope: what Newton divides by")
    ax[0].legend()
    plt.tight_layout()
    plt.show()


def eci_vs_ecef(hours=6.0):
    """A low Earth orbit (420 km altitude) seen in ECI (closed) and in ECEF (it drifts west)."""
    a, i = RE + 420e3, np.radians(51.6)
    v = np.sqrt(MU / a)
    r0 = np.array([a, 0, 0])
    v0 = v * np.array([0, np.cos(i), np.sin(i)])
    t = np.linspace(0, hours * 3600, 1500)
    sol = solve_ivp(_rhs, (0, t[-1]), np.concatenate([r0, v0]), t_eval=t, rtol=1e-10, atol=1e-3)
    r = sol.y[:3]
    w = 7.292115e-5
    th = w * t
    x = np.cos(th) * r[0] + np.sin(th) * r[1]
    y = -np.sin(th) * r[0] + np.cos(th) * r[1]
    lat = np.degrees(np.arcsin(r[2] / np.linalg.norm(r, axis=0)))
    lon = np.degrees(np.arctan2(y, x))
    lon_plot = lon.copy()
    lon_plot[1:][np.abs(np.diff(lon)) > 180] = np.nan
    fig, ax = plt.subplots(1, 3, figsize=(13, 4))
    for k, (xx, yy, name) in enumerate([(r[0], r[1], "ECI (x-y)"), (x, y, "ECEF (x-y)")]):
        _earth(ax[k])
        ax[k].plot(xx / 1e3, yy / 1e3, lw=0.8)
        ax[k].set(aspect="equal", title=name, xlabel="km", ylabel="km")
        ax[k].xaxis.set_major_locator(plt.MaxNLocator(4))
        ax[k].yaxis.set_major_locator(plt.MaxNLocator(4))
    ax[2].plot(lon_plot, lat, lw=0.8)
    ax[2].set(xlim=(-180, 180), ylim=(-90, 90), xlabel="longitude (deg)",
              ylabel="geocentric latitude (deg)", title=f"{hours:.0f} h, GMST(0) = 0")
    plt.tight_layout()
    plt.show()
