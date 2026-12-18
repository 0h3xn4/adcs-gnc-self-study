"""Pictures for the Module 4 lesson notebooks ("See it" cells).

These use numpy, scipy and the `sgp4` library as the engine, so they work
before you write any code. They show behaviour, not implementations.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

from gnclab.constants import MU_EARTH as MU, R_EARTH as R_E, J2, OMEGA_EARTH as OMEGA_E
from gnclab.viz import slider

D2R = np.pi / 180

ISS_TLE = ("1 25544U 98067A   08264.51782528 -.00002182  00000-0 -11606-4 0  2927",
           "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391563537")


def _coe2rv(a, e, i, raan, argp, M):
    E = M
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    p = a * (1 - e * e)
    r = p / (1 + e * np.cos(nu))
    rp = r * np.array([np.cos(nu), np.sin(nu), 0.0])
    vp = np.sqrt(MU / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    cO, sO, ci, si, cw, sw = np.cos(raan), np.sin(raan), np.cos(i), np.sin(i), np.cos(argp), np.sin(argp)
    Q = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci, sO * si],
                  [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci, -cO * si],
                  [sw * si, cw * si, ci]])
    return np.concatenate([Q @ rp, Q @ vp])


def osculating_elements(Y):
    """Osculating (a, e, i, raan, argp) for an (N, 6) array of ECI states (SI units)."""
    r, v = Y[:, :3], Y[:, 3:]
    rn = np.linalg.norm(r, axis=1)
    h = np.cross(r, v)
    hn = np.linalg.norm(h, axis=1)
    a = -MU / (2 * ((v ** 2).sum(1) / 2 - MU / rn))
    ev = np.cross(v, h) / MU - r / rn[:, None]
    nvec = np.stack([-h[:, 1], h[:, 0], np.zeros(len(h))], 1)
    raan = np.arctan2(nvec[:, 1], nvec[:, 0])
    argp = np.arctan2((np.cross(nvec, ev) * h).sum(1) / hn, (nvec * ev).sum(1))
    return a, np.linalg.norm(ev, axis=1), np.arccos(h[:, 2] / hn), raan, argp


def _rhs(t, y, j2=True):
    r = y[:3]
    rn = np.linalg.norm(r)
    a = -MU * r / rn ** 3
    if j2:
        k = 1.5 * J2 * MU * R_E ** 2 / rn ** 5
        s = 5 * r[2] ** 2 / rn ** 2
        a = a - k * np.array([r[0] * (1 - s), r[1] * (1 - s), r[2] * (3 - s)])
    return np.concatenate([y[3:], a])


def j2_osculating_elements(h_km=700.0, e=0.01, i_deg=50.0, days=2.0):
    """Osculating a, RAAN and argp under J2: short-period wiggles on top of secular drift."""
    a0 = R_E + h_km * 1e3
    T = 2 * np.pi * np.sqrt(a0 ** 3 / MU)
    t = np.linspace(0, days * 86400, int(days * 86400 / T * 60))
    sol = solve_ivp(_rhs, (0, t[-1]), _coe2rv(a0, e, i_deg * D2R, 0, 0, 0), method="DOP853",
                    t_eval=t, rtol=1e-11, atol=1e-6)
    a, _, _, raan, argp = osculating_elements(sol.y.T)
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.3))
    ax[0].plot(t / 3600, (a - a0) / 1e3)
    ax[0].set(title="osculating a - a0 (km)", xlabel="t (h)")
    ax[1].plot(t / 3600, np.degrees(np.unwrap(raan)))
    ax[1].set(title="RAAN (deg)", xlabel="t (h)")
    ax[2].plot(t / 3600, np.degrees(np.unwrap(argp)))
    ax[2].set(title="argument of perigee (deg)", xlabel="t (h)")
    fig.tight_layout()
    plt.show()


def energy_two_ways(h_km=500.0, e=0.05, i_deg=60.0, hours=6.0):
    """Two-body energy oscillates under J2; the energy with the J2 potential does not."""
    a0 = R_E + h_km * 1e3
    t = np.linspace(0, hours * 3600, 2000)
    sol = solve_ivp(_rhs, (0, t[-1]), _coe2rv(a0, e, i_deg * D2R, 0, 1, 0), method="DOP853",
                    t_eval=t, rtol=1e-12, atol=1e-6)
    r, v = sol.y[:3].T, sol.y[3:].T
    rn = np.linalg.norm(r, axis=1)
    E2 = (v ** 2).sum(1) / 2 - MU / rn
    EJ = E2 + MU * J2 * R_E ** 2 / (2 * rn ** 3) * (3 * r[:, 2] ** 2 / rn ** 2 - 1)
    fig, ax = plt.subplots(figsize=(8, 3.3))
    ax.plot(t / 3600, E2 / abs(E2[0]) - E2[0] / abs(E2[0]), label="v^2/2 - mu/r")
    ax.plot(t / 3600, EJ / abs(EJ[0]) - EJ[0] / abs(EJ[0]), label="with the J2 term")
    ax.set(title="relative change of specific energy", xlabel="t (h)")
    ax.legend()
    plt.show()


def sun_sync_curve():
    """Sun-synchronous inclination versus altitude (circular orbits)."""
    from gnclab.viz import _live as interact

    hs = np.linspace(200e3, 1500e3, 200)

    def inc(h):
        a = R_E + h
        n = np.sqrt(MU / a ** 3)
        return np.degrees(np.arccos(-2 * np.pi / (365.2421897 * 86400) / (1.5 * n * J2 * (R_E / a) ** 2)))

    def show(altitude_km=550.0):
        fig, ax = plt.subplots(figsize=(7, 3.3))
        ax.plot(hs / 1e3, inc(hs))
        ax.plot(altitude_km, inc(altitude_km * 1e3), "o")
        ax.set(xlabel="altitude (km)", ylabel="inclination (deg)",
               title=f"Sun-synchronous: {altitude_km:.0f} km -> {inc(altitude_km * 1e3):.3f} deg")
        ax.grid(alpha=0.3)
        plt.show()

    interact(show, altitude_km=slider("altitude of the circular orbit (km)",
                                      min=200, max=1500, step=10, value=550))


def atmosphere_plot(table):
    """The course exponential atmosphere on a log scale, band by band."""
    fig, ax = plt.subplots(figsize=(6, 4))
    for k in range(len(table)):
        h0, rho0, H = table[k]
        h1 = table[k + 1, 0] if k + 1 < len(table) else h0 + 200e3
        h = np.linspace(h0, h1, 30)
        ax.semilogx(rho0 * np.exp(-(h - h0) / H), h / 1e3, "C0")
    ax.set(xlabel="density (kg/m^3)", ylabel="altitude (km)", title="course atmosphere")
    ax.grid(alpha=0.3, which="both")
    plt.show()


def ground_track_iss(hours=3.0):
    """ISS ground track from SGP4 (sgp4 library, IAU-82 GMST, spherical latitude)."""
    from sgp4.api import Satrec
    from sgp4.propagation import gstime

    s = Satrec.twoline2rv(*ISS_TLE)
    t = np.linspace(0, hours * 3600, 600)
    _, r, _ = s.sgp4_array(s.jdsatepoch + 0 * t, s.jdsatepochF + t / 86400)
    g = np.array([gstime(s.jdsatepoch + s.jdsatepochF + x / 86400) for x in t])
    lon = np.angle(np.exp(1j * (np.arctan2(r[:, 1], r[:, 0]) - g)))
    lat = np.arctan2(r[:, 2], np.hypot(r[:, 0], r[:, 1]))
    lon_d = np.degrees(lon)
    lon_d[np.r_[False, np.abs(np.diff(lon_d)) > 180]] = np.nan
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(lon_d, np.degrees(lat))
    ax.set(xlim=(-180, 180), ylim=(-90, 90), xlabel="longitude (deg)", ylabel="latitude (deg)",
           title=f"ISS, {hours:.0f} h after the TLE epoch (SGP4)")
    ax.grid(alpha=0.3)
    plt.show()
