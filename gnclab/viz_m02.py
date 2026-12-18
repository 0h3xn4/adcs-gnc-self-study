"""Interactive pictures for the Module 2 lesson notebooks ("See it" cells).

These use numpy/scipy as the engine, never your workspace code, so they work
before you write any code. They show behaviour, not implementations.
SPOILER WARNING: reading this file shows formulas the lessons ask you to derive.
"""

from __future__ import annotations

import functools

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation as Rot

from gnclab.viz import slider, tidy_3d

_COLORS = ["tab:red", "tab:green", "tab:blue"]


def _box(m, a, b, c):
    return m / 12 * np.diag([b * b + c * c, a * a + c * c, a * a + b * b])


def _shift(I, m, r):
    r = np.asarray(r, float)
    return I + m * ((r @ r) * np.eye(3) - np.outer(r, r))


def _sat_inertia(panel_deg, boom):
    """Bus 1.2 x 1.0 x 0.8 m (300 kg) plus a 2 x 1 m panel (25 kg) on a boom along b2."""
    A = Rot.from_euler("y", panel_deg, degrees=True).as_matrix()   # panel turned about the boom
    parts = [(300.0, _box(300.0, 1.2, 1.0, 0.8), np.zeros(3)),
             (25.0, A @ _box(25.0, 2.0, 1.0, 0.03) @ A.T, np.array([0.0, 0.5 + boom, 0.0])),
             (5.0, _box(5.0, 0.05, boom, 0.05), np.array([0.0, 0.5 + boom / 2, 0.0]))]
    m = sum(p[0] for p in parts)
    rc = sum(p[0] * p[2] for p in parts) / m
    I = sum(_shift(p[1], p[0], p[2] - rc) for p in parts)
    return m, rc, I


def inertia_explorer():
    """Sliders: panel angle and boom length. Shows CM, principal moments and axes."""
    from gnclab.viz import _live as interact

    def show(panel_deg=0.0, boom=1.0):
        m, rc, I = _sat_inertia(panel_deg, boom)
        w, V = np.linalg.eigh(I)
        angles = np.linspace(0, 180, 91)
        curves = np.array([np.linalg.eigvalsh(_sat_inertia(a, boom)[2]) for a in angles])
        fig, ax = plt.subplots(figsize=(6, 4))
        for i in range(3):
            ax.plot(angles, curves[:, i], color=_COLORS[i], label=f"I{i + 1}")
            ax.plot(panel_deg, w[i], "o", color=_COLORS[i])
        ax.set(xlabel="panel angle about the boom (deg)", ylabel="principal moment (kg m^2)",
               title="principal moments, ascending")
        ax.legend()
        plt.show()
        print(f"mass {m:.0f} kg\nCM (in B) = {np.round(rc, 3)} m\n\nI_B (about CM, kg m^2) =\n"
              + "\n".join("[" + "  ".join(f"{x:+8.2f}" for x in row) + "]" for row in I)
              + f"\n\ntrace = {np.trace(I):.2f} kg m^2\nprincipal axes (columns of eigh):\n"
              + "\n".join("[" + "  ".join(f"{x:+.3f}" for x in row) + "]" for row in V))

    interact(show, panel_deg=slider("panel angle about the boom (deg)", min=0, max=180, step=5, value=0),
             boom=slider("boom length along b2 (m)", min=0.2, max=3.0, step=0.1, value=1.0))


def _euler_free(I):
    a = (I[[1, 2, 0]] - I[[2, 0, 1]]) / I
    return lambda t, w: a * w[[1, 2, 0]] * w[[2, 0, 1]]


def _polhode_paths(I2):
    """Body-frame H paths of the polhode explorer, one per start direction, for one I2.

    All 14 paths are solved in one call (one 42-state system): 8 times faster than one call
    per path, so the I2 slider redraws while it moves. Each path stays on the momentum
    sphere and on its energy ellipsoid to the solver tolerance (tests/test_viz_live.py).
    """
    return _polhode_paths_cached(round(float(I2), 9))


@functools.lru_cache(maxsize=64)
def _polhode_paths_cached(I2):
    I = np.array([4.0, I2, 8.0])
    H = 1.0
    rng = np.random.default_rng(0)
    w0 = []
    for _ in range(14):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        w0.append(H * d / I)                    # H_B = H d on the sphere
    w0 = np.array(w0)
    a = (I[[1, 2, 0]] - I[[2, 0, 1]]) / I

    def f(t, y):
        w = y.reshape(-1, 3)
        return (a * w[:, [1, 2, 0]] * w[:, [2, 0, 1]]).ravel()

    sol = solve_ivp(f, (0, 60), w0.ravel(), rtol=1e-9, atol=1e-12, max_step=0.05)
    Hb = I[None, :, None] * sol.y.reshape(len(w0), 3, -1)
    major = H ** 2 / np.sum(I * w0 * w0, axis=1) > I[1]
    Hb.setflags(write=False)
    major.setflags(write=False)
    return Hb, major


def polhode_explorer():
    """Polhodes on the momentum sphere for one |H| and several energies."""
    from gnclab.viz import _live as interact

    def show(I2=6.0, elev=20.0, azim=40.0):
        I = np.array([4.0, I2, 8.0])
        fig = plt.figure(figsize=(6, 6))
        ax = fig.add_subplot(projection="3d")
        u, v = np.mgrid[0:2 * np.pi:40j, 0:np.pi:20j]
        ax.plot_wireframe(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v), color="0.85", lw=0.5)
        Hb, major = _polhode_paths(I2)
        for path, maj in zip(Hb, major):
            ax.plot(*path, color="tab:blue" if maj else "tab:red", ls="-" if maj else "--", lw=1)
        for i in range(3):
            ax.quiver(0, 0, 0, *(1.3 * np.eye(3)[i]), color="k", arrow_length_ratio=0.05)
            ax.text(*(1.4 * np.eye(3)[i]), f"H{i + 1} (I={I[i]:.1f})")
        ax.view_init(elev, azim)
        ax.set_box_aspect((1, 1, 1))
        tidy_3d(ax)
        ax.set_title("H seen in the body: blue solid circles the major axis, red dashed the minor")
        plt.show()

    interact(show, I2=slider("I2, the middle moment; I1 = 4, I3 = 8 (kg m^2)",
                             min=4.2, max=7.8, step=0.2, value=6.0),
             elev=slider("view elevation (deg)", min=-90, max=90, step=5, value=20),
             azim=slider("view azimuth (deg)", min=-180, max=180, step=5, value=40))


def intermediate_axis_demo(axis=1, perturbation=1e-3, t_final=120.0):
    """Body rates for a spin about principal axis `axis` (0, 1, 2) with a tiny perturbation."""
    I = np.array([4.0, 6.0, 8.0])
    w0 = np.full(3, perturbation)
    w0[axis] = 1.0
    sol = solve_ivp(_euler_free(I), (0, t_final), w0, rtol=1e-10, atol=1e-12, max_step=0.05)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    for i in range(3):
        ax.plot(sol.t, sol.y[i], color=_COLORS[i], label=f"w{i + 1}")
    name = ["minor", "intermediate", "major"][axis]
    ax.set(xlabel="t (s)", ylabel="rad/s", title=f"Spin about the {name} axis, I = {I}")
    ax.legend()
    plt.show()


def nutation_cones(It=10.0, Ia=14.0, w_perp=0.15, w3=0.5, t_final=40.0):
    """b3 and omega in inertial space for an axisymmetric body (body and space cones)."""
    I = np.array([It, It, Ia])
    w0 = np.array([w_perp, 0.0, w3])

    def f(t, x):
        q, w = x[:4], x[4:]
        qd = 0.5 * np.r_[q[3] * w - np.cross(w, q[:3]), -w @ q[:3]]
        return np.r_[qd, -np.cross(w, I * w) / I]

    sol = solve_ivp(f, (0, t_final), np.r_[0, 0, 0, 1.0, w0], rtol=1e-10, atol=1e-12, max_step=0.05)
    A = [Rot.from_quat(q).as_matrix().T for q in sol.y[:4].T]      # passive A_BN
    b3 = np.array([a[2] for a in A])
    wN = np.array([a.T @ w for a, w in zip(A, sol.y[4:].T)])
    h = I * w0 / np.linalg.norm(I * w0)
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(projection="3d")
    ax.plot(*b3.T, color="tab:blue", label="tip of b3")
    ax.plot(*(wN / np.linalg.norm(wN, axis=1)[:, None]).T, color="tab:orange",
            label="tip of omega/|omega|")
    ax.quiver(0, 0, 0, *h, color="k", label="H (fixed)")
    ax.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-1, 1))
    ax.set_box_aspect((1, 1, 1))
    tidy_3d(ax)
    ax.set_title(f"{'oblate' if Ia > It else 'prolate'}: It = {It}, Ia = {Ia}")
    # top left, small: at the default place it covers the z tick labels
    ax.legend(loc="upper left", fontsize=8)
    plt.show()
