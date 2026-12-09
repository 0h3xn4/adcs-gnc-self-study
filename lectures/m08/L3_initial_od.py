"""m08.L3 - Initial orbit determination (animated lecture).

Built on the approved M01 lectures and M04/M05/M08 L1-L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M08 L2):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the Gibbs example (and its reversed order), the Herrick-Gibbs example with
  and without the mu terms, the Gauss example (sightings from a turning site, the roots of the
  degree-eight polynomial, the first estimate and the refinement loop with exact f and g from
  the universal-variable propagator of lesson 2) are real computations;
- sketches (the cost valleys, the Ceres picture, the angle and line-of-sight pictures) say
  "sketch" on screen;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m08.py, lesson m08 L3): the lecture does not show or say the
series for f or g (derivation D4 and drill m08.iod-angles "g to third order"; it says "the
series for f is your derivation, D four"), it does not show the c1, c3 series, A, B or the
coefficients of the polynomial, nor the elimination algebra (the lesson: "work this out on
paper"). It shows the line-of-sight formula (lesson, Eq. 7-4) but converts no given angles to
a vector (drill m08.iod-angles), and it shows no coplanarity formula and computes no
coplanarity angle (drill m08.gibbs). It does not show the Gibbs / Herrick-Gibbs crossover
experiment of the notebook (a prediction exercise: one noise-free Herrick-Gibbs number at 3 deg
only, no error curve, no slope) and it does not answer the three check-yourself questions
(why Gibbs fails for close vectors: only the book's statement "geometric, small angles are
numerically unstable"; two positive roots: only "a known difficulty, the grader avoids it").

Course conventions (lesson m08 L3): SI units, mu = 3.986004418e14 m^3/s^2, R_E = 6378.137 km,
r_i = R_i + rho_i L_i (Vallado writes rho L + r_site), tau_i = t_i - t2, dt_ij = t_i - t_j.
Every cited narration block is listed in L3_initial_od.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map)

# ----------------------------------------------------------------------------
# layout grid (scene units; frame 14.22 x 8)
# ----------------------------------------------------------------------------
HEAD_Y0, HEAD_Y1 = 3.0, 3.75
CX0, CX1, CY0, CY1 = -6.6, 6.6, -3.1, 2.8
SPLIT = 0.0
GUTTER = 0.3
LBOX = (CX0, SPLIT - GUTTER, CY0, CY1)
RBOX = (SPLIT + GUTTER, CX1, CY0, CY1)
RX = (RBOX[0] + RBOX[1]) / 2
LX = (LBOX[0] + LBOX[1]) / 2
CBOX = (CX0, CX1, CY0, CY1)
RW = RBOX[1] - RBOX[0]


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
RC = WHITE                        # positions r1, r2, r3
VC = "#58c4dd"                    # velocities (the course's BLUE accent)
GC = GREEN                        # Gibbs, right answers, truth
HC = "#58c4dd"                    # Herrick-Gibbs
MC = YELLOW                       # mu terms, highlights, the question
BAD = RED                         # wrong answers, errors
LC = ORANGE                       # lines of sight
EARTH = "#1f4e79"
EDGE = "#58c4dd"

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3
D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (lesson, Module 8 constants)
R_E = 6378137.0                   # m (lesson)
W_E = 7.292115e-5                 # rad/s, Earth rotation (only to move the site in the Gauss example)
SMU = np.sqrt(MU)


def stC(z):
    """Stumpff C (lesson m08 L2; Vallado Eq. 2-49 c2). Series only for |z| < 1e-6 (never on screen)."""
    if z > 1e-6:
        s = np.sqrt(z)
        return (1 - np.cos(s)) / z
    if z < -1e-6:
        s = np.sqrt(-z)
        return (np.cosh(s) - 1) / (-z)
    return 0.5 - z / 24


def stS(z):
    """Stumpff S (lesson m08 L2; Vallado Eq. 2-49 c3)."""
    if z > 1e-6:
        s = np.sqrt(z)
        return (s - np.sin(s)) / s ** 3
    if z < -1e-6:
        s = np.sqrt(-z)
        return (np.sinh(s) - s) / s ** 3
    return 1 / 6 - z / 120


def kepler(r0, v0, dt, tol=1e-10, nmax=100):
    """Universal-variable propagation (lesson m08 L2; Vallado Algorithm 8): returns r, v, f, g."""
    r0n = np.linalg.norm(r0)
    vr0 = r0 @ v0 / r0n
    al = 2 / r0n - v0 @ v0 / MU
    chi = SMU * al * dt if al > 1e-12 else SMU * dt / r0n
    for _ in range(nmax):
        z = al * chi * chi
        F = r0n * vr0 / SMU * chi ** 2 * stC(z) + (1 - al * r0n) * chi ** 3 * stS(z) + r0n * chi - SMU * dt
        rr = chi ** 2 * stC(z) + r0n * vr0 / SMU * chi * (1 - z * stS(z)) + r0n * (1 - z * stC(z))
        d = F / rr
        chi -= d
        if abs(d) < tol:
            break
    else:
        raise RuntimeError("Newton did not converge")
    z = al * chi * chi
    f = 1 - chi ** 2 / r0n * stC(z)
    g = dt - chi ** 3 / SMU * stS(z)
    r = f * r0 + g * v0
    rn = np.linalg.norm(r)
    fd = SMU / (rn * r0n) * (al * chi ** 3 * stS(z) - chi)
    gd = 1 - chi ** 2 / rn * stC(z)
    return r, fd * r0 + gd * v0, f, g


def coe2rv(a, e, inc, raan, w, nu):
    p = a * (1 - e * e)
    rp = p / (1 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0.0])
    vp = np.sqrt(MU / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    Q = rot3(raan) @ rot1(inc) @ rot3(w)
    return Q @ rp, Q @ vp


def rot3(x):
    return np.array([[np.cos(x), -np.sin(x), 0], [np.sin(x), np.cos(x), 0], [0, 0, 1.0]])


def rot1(x):
    return np.array([[1.0, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])


def angle_deg(a, b):
    return np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1)))


def gibbs(r1, r2, r3):
    """Gibbs (lesson; Vallado Algorithm 54, p. 460): v2 = sqrt(mu/(N D)) (D x r2 / r2 + S)."""
    n1, n2, n3 = (np.linalg.norm(x) for x in (r1, r2, r3))
    N = n1 * np.cross(r2, r3) + n2 * np.cross(r3, r1) + n3 * np.cross(r1, r2)
    D = np.cross(r1, r2) + np.cross(r2, r3) + np.cross(r3, r1)
    S = r1 * (n2 - n3) + r2 * (n3 - n1) + r3 * (n1 - n2)
    return np.sqrt(MU / (np.linalg.norm(N) * np.linalg.norm(D))) * (np.cross(D, r2) / n2 + S)


def herrick_gibbs(r1, r2, r3, t1, t2, t3, mu=MU):
    """Herrick-Gibbs (lesson; Vallado Algorithm 55, p. 466). mu = 0 leaves the plain finite difference."""
    d21, d31, d32 = t2 - t1, t3 - t1, t3 - t2
    n1, n2, n3 = (np.linalg.norm(x) for x in (r1, r2, r3))
    return (-d32 * (1 / (d21 * d31) + mu / (12 * n1 ** 3)) * r1
            + (d32 - d21) * (1 / (d21 * d32) + mu / (12 * n2 ** 3)) * r2
            + d21 * (1 / (d32 * d31) + mu / (12 * n3 ** 3)) * r3)


def path(r0, v0, t_end, n=240):
    return np.array([r0] + [kepler(r0, v0, t)[0] for t in np.linspace(0, t_end, n + 1)[1:]])


# ---- chapter 2: the Gibbs example (planar ellipse a = 9000 km, e = 0.1; three positions 15 min apart)
G_R0, G_V0 = coe2rv(9000e3, 0.1, 0.0, 0.0, 0.0, -40 * D2R)
G_DT = 15 * 60.0
G_R = [kepler(G_R0, G_V0, k * G_DT)[0] for k in range(3)]
G_VT = kepler(G_R0, G_V0, G_DT)[1]                                # the true middle velocity
G_V2 = gibbs(*G_R)
G_ERR = np.linalg.norm(G_V2 - G_VT)
assert G_ERR < 1e-9                                               # rounding error only
G_SEP = (angle_deg(G_R[0], G_R[1]), angle_deg(G_R[1], G_R[2]))
assert all(45.5 < s < 46.5 for s in G_SEP)                       # "about forty six degrees"
assert f"{np.linalg.norm(G_V2) / 1e3:.3f}" == "7.354"
G_VREV = gibbs(G_R[2], G_R[1], G_R[0])                           # quick check: reversed order
assert np.linalg.norm(G_VREV + G_VT) < 1e-9                       # same speed, backward
G_ELL = path(G_R0, G_V0, 2 * np.pi * np.sqrt(9000e3 ** 3 / MU), 240)
# Gauss chapter, coplanar picture: r2 = c1 r1 + c3 r3 (solved exactly in the plane of the Gibbs orbit)
_M = np.array([[G_R[0][0], G_R[2][0]], [G_R[0][1], G_R[2][1]]])
C13 = np.linalg.solve(_M, G_R[1][:2])
assert np.linalg.norm(C13[0] * G_R[0] + C13[1] * G_R[2] - G_R[1]) < 1e-3 and C13.min() > 0

# ---- chapter 3: Herrick-Gibbs, one minute apart (three degrees) on the same orbit, no noise
H_DT = 60.0
H_R = [kepler(G_R0, G_V0, k * H_DT)[0] for k in range(3)]
H_VT = kepler(G_R0, G_V0, H_DT)[1]
H_SEP = angle_deg(H_R[0], H_R[1])
assert f"{H_SEP:.1f}" == "3.0"
H_ERR = np.linalg.norm(herrick_gibbs(*H_R, 0, H_DT, 2 * H_DT) - H_VT)
H_ERR0 = np.linalg.norm(herrick_gibbs(*H_R, 0, H_DT, 2 * H_DT, mu=0.0) - H_VT)
assert f"{H_ERR0:.1f}" == "3.1" and 1e-3 < H_ERR < 2e-3          # "about three m/s", "under two mm/s"

# ---- chapters 4-5: the Gauss example (a site sees a satellite three times, two minutes apart)
GA_TAU = 120.0
GA_R2, GA_V2 = coe2rv(7200e3, 0.01, 40 * D2R, 20 * D2R, 0.0, 70 * D2R)


def _site():
    u = GA_R2 / np.linalg.norm(GA_R2)
    lat = np.arcsin(u[2]) - 2 * D2R
    lon = np.arctan2(u[1], u[0]) + 3 * D2R
    return R_E * np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


GA_T = np.array([-GA_TAU, 0.0, GA_TAU])
GA_RS = [GA_R2 if t == 0 else kepler(GA_R2, GA_V2, t)[0] for t in GA_T]          # true positions
GA_SITE = [rot3(W_E * t) @ _site() for t in GA_T]                               # the site turns with the Earth
GA_L = [(r - s) / np.linalg.norm(r - s) for r, s in zip(GA_RS, GA_SITE)]
GA_RHO = np.array([np.linalg.norm(r - s) for r, s in zip(GA_RS, GA_SITE)])
GA_EL = [90 - angle_deg(L, s) for L, s in zip(GA_L, GA_SITE)]
assert min(GA_EL) > 30                                            # well above the horizon
GA_SEP = (angle_deg(GA_RS[0], GA_RS[1]), angle_deg(GA_RS[1], GA_RS[2]))
assert all(6.5 < s < 7.5 for s in GA_SEP)                         # about 7 deg: below Gauss's 10 deg


def gauss(T, L, R, niter=40, tol=1e-4):
    """Gauss's method as in the lesson (Vallado Algorithm 52 with the dot products of the lesson):
    series first estimate, degree-eight polynomial, then exact f, g from the universal variable."""
    t1, t3 = T[0] - T[1], T[2] - T[1]
    tau = t3 - t1
    p1, p2, p3 = np.cross(L[1], L[2]), np.cross(L[0], L[2]), np.cross(L[0], L[1])
    D0 = L[0] @ p1
    D = np.array([[Ri @ p1, Ri @ p2, Ri @ p3] for Ri in R])

    def ranges(c1, c3):
        return np.array([(-c1 * D[0, 0] + D[1, 0] - c3 * D[2, 0]) / (c1 * D0),
                         (-c1 * D[0, 1] + D[1, 1] - c3 * D[2, 1]) / D0,
                         (-c1 * D[0, 2] + D[1, 2] - c3 * D[2, 2]) / (c3 * D0)])
    a1, a3 = t3 / tau, -t1 / tau
    a1u, a3u = t3 * (tau ** 2 - t3 ** 2) / (6 * tau), -t1 * (tau ** 2 - t1 ** 2) / (6 * tau)
    A = (-a1 * D[0, 1] + D[1, 1] - a3 * D[2, 1]) / D0
    B = -(a1u * D[0, 1] + a3u * D[2, 1]) / D0
    E = L[1] @ R[1]
    co = np.zeros(9)
    co[0], co[2], co[5], co[8] = 1.0, -(A * A + 2 * A * E + R[1] @ R[1]), -2 * MU * B * (A + E), -(MU * B) ** 2
    roots = np.roots(co)
    pos = sorted(x.real for x in roots if abs(x.imag) < 1e-6 * abs(x) and x.real > 0)
    r2 = pos[-1]
    u = MU / r2 ** 3
    rho = ranges(a1 + a1u * u, a3 + a3u * u)
    f1, f3 = 1 - u * t1 ** 2 / 2, 1 - u * t3 ** 2 / 2              # series (never shown: D4)
    g1, g3 = t1 - u * t1 ** 3 / 6, t3 - u * t3 ** 3 / 6
    rv = [Ri + x * Li for Ri, x, Li in zip(R, rho, L)]
    v2 = (-f3 * rv[0] + f1 * rv[2]) / (f1 * g3 - f3 * g1)
    first = rv[1].copy()
    hist = [rho.copy()]
    for _ in range(niter):
        _, _, f1, g1 = kepler(rv[1], v2, t1)
        _, _, f3, g3 = kepler(rv[1], v2, t3)
        rho_n = ranges(g3 / (f1 * g3 - f3 * g1), -g1 / (f1 * g3 - f3 * g1))
        rv = [Ri + x * Li for Ri, x, Li in zip(R, rho_n, L)]
        v2 = (-f3 * rv[0] + f1 * rv[2]) / (f1 * g3 - f3 * g1)
        hist.append(rho_n.copy())
        done = np.max(np.abs(rho_n - rho)) < tol
        rho = rho_n
        if done:
            break
    return dict(A=A, B=B, E=E, co=co, roots=roots, pos=pos, r2=r2, first=first, hist=np.array(hist),
                r=rv, v2=v2)


GA = gauss(GA_T, GA_L, GA_SITE)
assert len(GA["pos"]) == 1                                        # one positive real root (no choice needed)
assert np.count_nonzero(GA["co"]) == 4 and all(GA["co"][k] != 0 for k in (0, 2, 5, 8))   # powers 8, 6, 3, 0
GA_R2N = np.linalg.norm(GA_R2)
assert f"{GA['r2'] / 1e3:.0f}" == "7171" and f"{GA_R2N / 1e3:.0f}" == "7175"
GA_FIRST_ERR = np.linalg.norm(GA["first"] - GA_R2)
assert f"{GA_FIRST_ERR / 1e3:.1f}" == "4.3"                       # first estimate: about four kilometres off
GA_FINAL_ERR = np.linalg.norm(GA["r"][1] - GA_R2)
assert GA_FINAL_ERR < 1e-3                                         # below a millimetre
assert np.linalg.norm(GA["v2"] - GA_V2) < 1e-3
GA_NPASS = len(GA["hist"]) - 1
assert 17 <= GA_NPASS <= 23                                        # "about twenty passes"
GA_RHO2 = GA["hist"][:, 1] / 1e3                                   # km, first estimate then each pass
assert abs(GA_RHO2[-1] - GA_RHO[1] / 1e3) < 1e-6


def rho_series(r):
    return GA["A"] + MU * GA["B"] / r ** 3


def rho_geom(r):
    """Range from the closing equation r^2 = rho^2 + 2 rho (L2 . R2) + R2^2 (lesson; Vallado Eq. 7-6)."""
    E, R2 = GA["E"], np.linalg.norm(GA_SITE[1])
    return -E + np.sqrt(E * E - R2 * R2 + r * r)


assert abs(rho_series(GA["r2"]) - rho_geom(GA["r2"])) < 1e-3       # the crossing is the root


# ---- recap of L2 (thumbnails): Lambert arcs for three flight times (lesson m08 L2 solver)
def _lambert_v1(R1, R2, dt):
    r1, r2 = np.linalg.norm(R1), np.linalg.norm(R2)
    th = np.arccos(R1 @ R2 / (r1 * r2))
    A = np.sin(th) * np.sqrt(r1 * r2 / (1 - np.cos(th)))
    lo, up = -4 * np.pi, 4 * np.pi ** 2
    for _ in range(200):
        z = (lo + up) / 2
        y = r1 + r2 + A * (z * stS(z) - 1) / np.sqrt(stC(z))
        t = np.nan if y <= 0 else ((y / stC(z)) ** 1.5 * stS(z) + A * np.sqrt(y)) / SMU
        if np.isnan(t) or t <= dt:
            lo = z
        else:
            up = z
    return (R2 - (1 - y / r1) * R1) / (A * np.sqrt(y / MU))


L2_R1 = np.array([7000e3, 0, 0.0])
L2_R2 = 12000e3 * np.array([np.cos(110 * D2R), np.sin(110 * D2R), 0.0])
L2_ARCS = []
for _T in (30, 45, 70):
    _v1 = _lambert_v1(L2_R1, L2_R2, _T * 60.0)
    assert np.linalg.norm(kepler(L2_R1, _v1, _T * 60.0)[0] - L2_R2) < 1.0
    L2_ARCS.append(path(L2_R1, _v1, _T * 60.0, 80))


# ----------------------------------------------------------------------------
# drawing helpers (as in M04/M05/M08)
# ----------------------------------------------------------------------------
def dirv(deg):
    return np.array([np.cos(deg * D2R), np.sin(deg * D2R), 0.0])


def arrow2(a, b, color, sw=SW, tip=0.24, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.linalg.norm(b - a) < 0.05:
        b = a + 0.05 * RIGHT
    ar = Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
               max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40)
    if opacity < 1:
        ar.set_opacity(opacity)
    return ar


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


def ok(*mobs):
    for m in mobs:
        m.audit_ok = True
    return mobs[0] if len(mobs) == 1 else mobs


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    m.audit_ok = True
    return m


def dashed(a, b, color, sw=4):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=0.12)
    d.audit_ok = True
    return d


def earth_disc(c, r, edge=EDGE):
    d = Circle(radius=r, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


def to_scene(pts, c, s):
    """Metres (x, y) -> scene units around centre c with scale s (units per metre)."""
    pts = np.atleast_2d(pts)
    return np.array([c + s * np.array([p[0], p[1], 0.0]) for p in pts])


def in_box(pts, box, m=0.05):
    pts = np.atleast_2d(pts)
    return (pts[:, 0].min() > box[0] + m and pts[:, 0].max() < box[1] - m and
            pts[:, 1].min() > box[2] + m and pts[:, 1].max() < box[3] - m)


def obl(o, s, v):
    """Oblique sketch projection of a 3-D direction v = (x, y, z): x toward the viewer (down-left)."""
    return o + s * (v[0] * np.array([-0.55, -0.42, 0]) + v[1] * np.array([1.0, 0, 0]) + v[2] * np.array([0, 1.0, 0]))


def cost(x):
    """Sketch cost curve with a wrong (local) valley on the left and the right (global) one on the right."""
    return (x * x - 1) ** 2 - 0.3 * x


def descend(x, n=60, h=0.06):
    out = [x]
    for _ in range(n):
        x = x - h * (4 * x * (x * x - 1) - 0.3)
        out.append(x)
    return np.array(out)


COST_LEFT = descend(-1.55)
COST_NEAR = descend(0.55)
assert COST_LEFT[-1] < -0.9 and COST_NEAR[-1] > 0.9                # the far start ends in the wrong valley
assert cost(COST_NEAR[-1]) < cost(COST_LEFT[-1])                  # the right valley is the lower one


class Lecture(LectureScene):
    lecture_id = "m08.L3"
    title = "Initial orbit determination"

    # -- checks (as in M01-M08) -------------------------------------------------------
    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._layout_check()

    def wait(self, *args, **kwargs):
        super().wait(*args, **kwargs)
        self._layout_check()

    _headings: list = []
    _small: set = set()

    def heading(self, text):
        hd = super().heading(text)
        hd.is_heading = True
        self._headings.append(hd)
        return hd

    def mark_small(self, mob):
        for x in mob.get_family():
            self._small.add(x)

    def fitw(self, mob, w):
        if mob.width > w:
            k = w / mob.width
            for x in mob.get_family():
                fs = getattr(x, "font_size", None) if isinstance(x, (Text, MathTex)) else None
                if fs is not None:
                    lim = 44 if isinstance(x, MathTex) else 30
                    if fs * k < lim - 0.6:
                        print(f"SMALLFIT {fs * k:.1f} < {lim}: {getattr(x, 'text', None) or getattr(x, 'tex_string', '')[:60]}")
            mob.scale_to_fit_width(w)
            self.mark_small(mob)
        return mob

    def req(self, cond, n):
        if not cond:
            import inspect
            ln = inspect.currentframe().f_back.f_lineno
            self._find(f"layout check {n} failed (line {ln})")

    def _find(self, msg):
        if msg not in self._vf_seen:
            self._vf_seen.add(msg)
            self.visual_findings.append({"time": round(self.renderer.time, 1), "problem": msg})

    def _layout_check(self):
        from gnclab.visual_audit import TEXT_TYPES, _label, _visible
        for top in self.mobjects:
            if top is self._cite_mob or not _visible(top):
                continue
            head = getattr(top, "is_heading", False) or any(getattr(x, "is_heading", False) for x in self._headings
                                                             if top in x.get_family())

            def walk(m, small_ok=False):
                small_ok = small_ok or getattr(m, "small_ok", False) or m in self._small
                if not _visible(m):
                    return
                if isinstance(m, TEXT_TYPES):
                    l, r, b, t = m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]
                    if head:
                        if b < HEAD_Y0 - 0.02 or t > HEAD_Y1 + 0.02:
                            self._find(f"layout: heading '{_label(m)}' leaves the heading band")
                    elif l < CX0 - 0.02 or r > CX1 + 0.02 or b < CY0 - 0.02 or t > CY1 + 0.02:
                        self._find(f"layout: '{_label(m)}' leaves the content area")
                    fs = m.font_size
                    lim = 30 if isinstance(m, (Text, MarkupText)) else 44
                    if fs < lim - 0.6 and not small_ok and not head:
                        self._find(f"layout: '{_label(m)}' font {fs:.0f} < {lim}")
                    return
                if not m.submobjects and isinstance(m, VMobject) and len(m.points):
                    if not head:
                        P_ = m.points
                        if P_[:, 0].min() < CX0 - 0.05 or P_[:, 0].max() > CX1 + 0.05 or \
                                P_[:, 1].min() < CY0 - 0.05 or P_[:, 1].max() > CY1 + 0.05:
                            self._find(f"layout: a {type(m).__name__} leaves the content area "
                                       f"(x {P_[:, 0].min():.2f}..{P_[:, 0].max():.2f}, "
                                       f"y {P_[:, 1].min():.2f}..{P_[:, 1].max():.2f})")
                    if m.get_stroke_width() > 0 and float(np.max(m.get_stroke_opacities())) > 0.05 \
                            and m.get_stroke_width() < 3.9 and float(np.max(m.get_fill_opacities())) < 0.05:
                        self._find(f"layout: a {type(m).__name__} has stroke {m.get_stroke_width():.1f} < 4")
                for s in m.submobjects:
                    walk(s, small_ok)
            walk(top)

    # -- timing helpers (as in M01-M08) -----------------------------------------------
    def content(self):
        return [m for m in self.mobjects if m is not self._cite_mob]

    def S(self, text, cite=None, tone="normal"):
        if cite is None:
            self.clear_cite()
        return self.say(text, cite=cite, tone=tone)

    def swap(self, new, keep=(), rt=1.0):
        kept = set()
        for k in keep:
            if isinstance(k, Mobject):
                kept.update(k.get_family())

        def is_kept(m):
            leaves = [x for x in m.get_family() if not x.submobjects] or [m]
            return m in kept or all(x in kept for x in leaves)
        old = [m for m in self.content() if not is_kept(m)]
        old = [m for m in old if not any(o is not m and m in o.get_family() for o in old)]
        for m in old:
            for x in m.get_family():
                x.clear_updaters()
        new = new if isinstance(new, (list, tuple)) else [new]
        anims = [FadeOut(m) for m in old] + [FadeIn(a) if isinstance(a, Mobject) else prepare_animation(a)
                                             for a in new]
        if anims:
            self.play(*anims, run_time=rt)

    def seq(self, t, steps):
        steps = [(a, d) for a, d in steps if not (isinstance(a, (list, tuple)) and len(a) == 0)]
        total = sum(d for _, d in steps)
        room = t.remaining - 0.05
        k = min(1.0, room / total) if total > 0 else 1.0
        if k < 0.999:
            print(f"[seq] {self.renderer.time:.1f}s: squeezed by {k:.2f} (need {total:.1f} s, have {room:.1f} s)")
        for anims, d in steps:
            anims = anims if isinstance(anims, (list, tuple)) else [anims]
            self.play(*anims, run_time=max(0.3, d * k))

    def sent_times(self, t, text, tone="normal"):
        text = " ".join(text.split())
        cfg = TONES[tone]
        sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Za-z0-9\"'(])", text.strip()) if s.strip()]
        durs = []
        for s in sents:
            _, d = self._voice.wav(s, tone)
            durs.append(d - cfg["pre"] - GAP - cfg["post"])
        pauses = [QUESTION_PAUSE if s.rstrip().endswith("?") else SENTENCE_PAUSE for s in sents[:-1]]
        raw = sum(durs) + sum(pauses)
        speech = t.duration - cfg["pre"] - GAP - cfg["post"]
        k = speech / raw if raw > 0 else 1.0
        out, t0 = [], cfg["pre"]
        for i, d in enumerate(durs):
            out.append((t0, t0 + d * k))
            t0 += (d + (pauses[i] if i < len(pauses) else 0)) * k
        return out

    def at(self, t, rel):
        dt = t.start + rel - self.renderer.time
        if dt > 0.02:
            self.wait(dt)

    def key_after(self, t, text, cite):
        self.at(t, t.duration - OVL)
        return self.say(text, cite=cite, tone="key")

    def construct(self):
        self.intro()
        self.ch_guess()
        self.ch_gibbs()
        self.ch_hg()
        self.ch_angles()
        self.ch_gauss()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def plot_frame(self, x0, x1, y0, y1, xlab, ylab, xticks=(), yticks=()):
        """Axes in a box [x0, x1] x [y0, y1] (scene units) with tick labels; returns a group."""
        axes = VGroup(ok(arrow2([x0, y0, 0], [x1 + 0.3, y0, 0], GREY_B, 5, 0.2)),
                      ok(arrow2([x0, y0, 0], [x0, y1 + 0.3, 0], GREY_B, 5, 0.2)))
        labs = VGroup()
        for xs, txt in xticks:
            labs.add(ok(Line([xs, y0 - 0.1, 0], [xs, y0 + 0.1, 0], color=GREY_B, stroke_width=4)))
            labs.add(MathTex(txt, font_size=MS, color=GREY_B).move_to([xs, y0 - 0.42, 0]))
        for ys, txt in yticks:
            labs.add(ok(Line([x0 - 0.1, ys, 0], [x0 + 0.1, ys, 0], color=GREY_B, stroke_width=4)))
            labs.add(MathTex(txt, font_size=MS, color=GREY_B).next_to([x0 - 0.12, ys, 0], LEFT, buff=0.1))
        if xlab is not None:
            labs.add(xlab.next_to([x1 + 0.3, y0, 0], UP, buff=0.15).align_to([x1 + 0.3, 0, 0], RIGHT))
        if ylab is not None:
            labs.add(ylab.next_to([x0, y1 + 0.3, 0], RIGHT, buff=0.2))
        return VGroup(axes, labs)

    def cost_pic(self, x0, x1, y0, y1):
        """The sketch cost curve in a box; returns (curve, P)."""
        def P(x):
            return np.array([x0 + (x1 - x0) * (x + 1.6) / 3.2, y0 + (y1 - y0) * (cost(x) + 0.35) / 3.3, 0])
        xs = np.linspace(-1.6, 1.6, 200)
        return polyline([P(x) for x in xs], WHITE, 6), P

    def gibbs_pic(self, c, s):
        """Orbit, Earth and r1, r2, r3 of the Gibbs example (scene centre c, scale s)."""
        orb = polyline(to_scene(G_ELL, c, s), GREY_B, 5)
        earth = VGroup(earth_disc(c, 0.25),
                       VGroup(Text("Earth", font_size=TS, color=GREY_B), Text("drawn small", font_size=TS, color=GREY_B))
                       .arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, -2.7, 0]).align_to([CX0 + 0.15, 0, 0], LEFT))
        pts = [c + s * np.array([r[0], r[1], 0]) for r in G_R]
        arrs = [ok(arrow2(c, p, RC, 7, 0.24)) for p in pts]
        labs = []
        for k, p in enumerate(pts):
            d = (p - c) / np.linalg.norm(p - c)
            labs.append(MathTex(rf"\mathbf r_{k + 1}", font_size=MS, color=RC).move_to(p + 0.45 * d))
        return orb, earth, arrs, labs, pts

    def two_curves(self, x0, x1, y0, y1, rmin=6400e3, rmax=8400e3, qmax=2400e3):
        def P(r, q):
            return np.array([x0 + (x1 - x0) * (r - rmin) / (rmax - rmin), y0 + (y1 - y0) * q / qmax, 0])
        rs = np.linspace(rmin, rmax, 200)
        cs = polyline([P(r, rho_series(r)) for r in rs if rho_series(r) < qmax], MC, 7)
        cg = polyline([P(r, rho_geom(r)) for r in rs if rho_geom(r) < qmax], LC, 7)
        return cs, cg, P

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 8 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # Ceres sketch: the Sun, an orbit circle, the short observed arc, the place it was found again
        c = np.array([-3.3, -0.5, 0])
        rr = 2.2
        sun = ok(Circle(radius=0.25, color=YELLOW, stroke_width=4, fill_color=YELLOW, fill_opacity=1).move_to(c))
        orb = ok(Circle(radius=rr, color=GREY_B, stroke_width=4).move_to(c))
        seen = ok(Arc(radius=rr, start_angle=-20 * D2R, angle=9 * D2R, arc_center=c, color=MC, stroke_width=14))
        gap = ok(DashedVMobject(Arc(radius=rr + 0.28, start_angle=-11 * D2R, angle=70 * D2R, arc_center=c,
                                    color=GREY_B, stroke_width=5), num_dashes=14))
        found = Star(n=5, outer_radius=0.24, color=GC, fill_opacity=1).move_to(c + rr * dirv(59))
        ok(found)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.6, 2.4, 0])
        self.req(in_box([c + rr * dirv(a) for a in range(0, 360, 10)], LBOX), 1)
        cap = VGroup(Text("Ceres, 1801", font_size=TX, color=WHITE),
                     Text("seen for only about 9°", font_size=TS, color=MC),
                     Text("then the Sun hid it", font_size=TS, color=GREY_B),
                     Text("found again in December,", font_size=TS, color=GC),
                     Text("near Gauss's prediction", font_size=TS, color=GC)).arrange(DOWN, buff=0.3)
        self.fitw(cap, RW - 0.4)
        cap.move_to([RX, 0.2, 0])
        txt = ("Welcome to Module eight, lesson three. On the first of January, eighteen oh one, an astronomer in "
               "Palermo found a new object, Ceres. He followed it for only about nine degrees of its orbit, until "
               "the Sun obscured it. Then Gauss predicted where it would reappear, and in December it was found again, very near "
               "his prediction.")
        with self.S(txt, cite="Vallado §7.1, p. 425") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(sun), FadeIn(orb), FadeIn(sk), FadeIn(cap[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(seen), FadeIn(cap[1]), run_time=1.2)
            self.play(Create(gap), FadeIn(cap[2]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(found, scale=1.5), FadeIn(cap[3]), FadeIn(cap[4]), run_time=1.2)

        q = VGroup(Text("three sightings:", font_size=TX, color=WHITE),
                   MathTex(r"(\alpha, \delta)\ \text{at}\ t_1,\ t_2,\ t_3", font_size=MT, color=LC),
                   MathTex(r"\Downarrow", font_size=MT, color=GREY_B),
                   Text("an orbit", font_size=TX, color=GC)).arrange(DOWN, buff=0.3)
        self.fitw(q, RW - 0.4)
        q.move_to([RX, 0.2, 0])
        txt = ("To find the orbit, the mathematician Gauss used just two angles at three times, right ascension and declination. That "
               "was enough. Today you learn his method, and two simpler ones.")
        with self.S(txt, cite="Vallado §7.1, p. 425") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(q[0]), FadeIn(q[1])], keep=[sun, orb, seen, gap, found, sk], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(q[2]), FadeIn(q[3]), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module eight, lesson three. Lesson two connected two positions in a given time. Today you "
               "find a first orbit from a few observations. Lesson four then improves that orbit, with batch least "
               "squares.")
        with self.S(txt, cite="Vallado §10.4, p. 766; lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M08 L2 -------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("First, a short look back. Two helper functions, C and S, let one universal variable cover every "
               "orbit type. The coefficients f and g carry a state forward in time. And Lambert's problem finds "
               "the orbit through two positions, in a given time.")
        with self.S(txt, cite="Vallado §2.2.4, p. 62, Eq. (2-49); §2.3, p. 94 (Algorithm 8); §7.6, p. 467") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · get a velocity from three positions", font_size=TX),
            Text("2 · choose Gibbs or Herrick-Gibbs by the spacing", font_size=TX),
            Text("3 · find an orbit from three angle sightings", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, get a velocity from three positions. Second, choose "
               "between two methods by how far apart the positions are. Third, find an orbit from three angle "
               "sightings, with the method of Gauss.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Why a first orbit", "Gibbs: three positions", "Herrick-Gibbs: close together",
                        "Angles only", "Gauss's method", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: C and S over z
        m = mid(0)
        z0, z1, vmax = -15.0, 30.0, 1.6

        def P(z, v):
            return m + np.array([-1.7 + 3.4 * (z - z0) / (z1 - z0), -1.2 + 2.4 * v / vmax, 0])
        zs = np.linspace(z0, z1, 200)
        g = VGroup(ok(Line(P(z0, 0), P(z1, 0), color=GREY_B, stroke_width=4)),
                   polyline([P(z, stC(z)) for z in zs], VC, 6), polyline([P(z, stS(z)) for z in zs], ORANGE, 6))
        out.append(VGroup(g, cap(0, MathTex(r"C(z),\ S(z)", font_size=MS))))
        # 2: r = f r0 + g v0 (the arrows of the lesson-2 example: f about -0.5)
        m = mid(1)
        o = m + np.array([0.6, -1.1, 0])
        pf = o + np.array([-0.8, 0, 0])
        pr = o + np.array([-1.1, 2.0, 0])
        g = VGroup(ok(arrow2(o, pf, RC, 6, 0.18)), ok(arrow2(pf, pr, VC, 6, 0.2)), ok(arrow2(o, pr, MC, 6, 0.2)))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", font_size=MS))))
        # 3: Lambert transfers between the same two points
        m = mid(2)
        c = m + np.array([0.0, -1.2, 0])
        s = 1.5e-7
        g = VGroup(earth_disc(c, 0.1))
        for arc in L2_ARCS:
            g.add(polyline(to_scene(arc, c, s), GC, 5))
        g.add(Dot(c + s * L2_R1, radius=0.08, color=WHITE), Dot(c + s * L2_R2, radius=0.08, color=WHITE))
        out.append(VGroup(g, cap(2, MathTex(r"\mathbf r_1,\ \mathbf r_2,\ \Delta t", font_size=MS))))
        return out

    # ==================================================================
    # 1 · Why a first guess
    # ==================================================================
    def ch_guess(self):
        hd = self.heading("1 · Why a first orbit")
        x0, x1, y0, y1 = -6.0, -0.6, -1.9, 1.9
        curve, P = self.cost_pic(x0, x1, y0, y1)
        ax = VGroup(ok(arrow2([x0, y0 - 0.3, 0], [x1 + 0.3, y0 - 0.3, 0], GREY_B, 5, 0.2)))
        xl = VGroup()
        yl = Text("misfit vs. orbit", font_size=TS, color=GREY_B).move_to([x0 + 1.5, y1 + 0.5, 0])
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([x1 - 0.6, y1 + 0.5, 0])
        best = Dot(P(COST_NEAR[-1]), radius=0.13, color=GC)
        lb = Text("right answer", font_size=TS, color=GC).next_to([P(COST_NEAR[-1])[0], y0 - 0.3, 0], DOWN, buff=0.15)
        side = VGroup(Text("Lesson 4: batch fit", font_size=TX, color=WHITE),
                      Text("linear model around", font_size=TS, color=GREY_B),
                      Text("a reference orbit", font_size=TS, color=GREY_B),
                      Text("needs a starting orbit", font_size=TS, color=MC)).arrange(DOWN, buff=0.3)
        self.fitw(side, RW - 0.4)
        side.move_to([RX, 0.3, 0])
        txt = ("In lesson four, a batch fit matches an orbit to many measurements. It works with a linear model "
               "around a reference orbit. So it needs a starting orbit.")
        with self.S(txt, cite="lesson m08 L3; Vallado §10.3, p. 756") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(curve), FadeIn(ax), FadeIn(xl), FadeIn(yl), FadeIn(sk), FadeIn(side[0])],
                      rt=1.2)
            self.play(FadeIn(best), FadeIn(lb), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(side[3]), run_time=0.8)

        pic = [hd, curve, ax, xl, yl, sk, best, lb]
        far = Dot(P(COST_LEFT[0]), radius=0.13, color=MC)
        q = VGroup(Text("start far away:", font_size=TX, color=MC),
                   Text("what happens?", font_size=TX, color=MC)).arrange(DOWN, buff=0.3)
        self.fitw(q, RW - 0.4)
        q.move_to([RX, 0.3, 0])
        with self.S("Here is a question for you. What happens if the start is far off?", tone="question") as t:
            self.swap([FadeIn(q), FadeIn(far)], keep=pic, rt=0.8)
        self.wait(PAUSE)

        roll = polyline([P(x) for x in COST_LEFT], MC, 6)
        roll.set_stroke(opacity=0)
        wrong = Text("wrong answer", font_size=TS, color=BAD).next_to([P(COST_LEFT[-1])[0], y0 - 0.3, 0], DOWN,
                                                                     buff=0.15)
        near = Dot(P(COST_NEAR[0]), radius=0.13, color=GC)
        roll2 = polyline([P(x) for x in COST_NEAR], GC, 6)
        roll2.set_stroke(opacity=0)
        ans = VGroup(Text("may diverge,", font_size=TX, color=BAD),
                     Text("or settle on a wrong answer", font_size=TX, color=BAD),
                     Text("start near: right answer", font_size=TX, color=GC)).arrange(DOWN, buff=0.35)
        self.fitw(ans, RW - 0.4)
        ans.move_to([RX, 0.3, 0])
        txt = ("The iteration may diverge, or settle on a wrong answer. Here, it slides into the wrong valley. Only "
               "a start near the right answer finds it.")
        with self.S(txt, cite="Vallado §10.3, p. 756") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ans[0]), FadeIn(ans[1])], keep=pic + [far], rt=0.8)
            self.at(t, T[1][0])
            self.play(MoveAlongPath(far, roll), run_time=1.6, rate_func=smooth)
            self.play(FadeIn(wrong), run_time=0.6)
            self.at(t, T[2][0])
            self.play(FadeIn(near), FadeIn(ans[2]), run_time=0.6)
            self.play(MoveAlongPath(near, roll2), run_time=1.4, rate_func=smooth)

        key = VGroup(Text("initial orbit determination", font_size=TS, color=MC),
                     Text("a first orbit from", font_size=TS, color=WHITE),
                     Text("a few observations,", font_size=TS, color=WHITE),
                     Text("when little is known", font_size=TS, color=WHITE),
                     Text("two-body motion only", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(key, RW - 0.2)
        key.move_to([RX, 0.3, 0])
        txt = ("Initial orbit determination makes that first orbit, from a few observations, when you know little "
               "about the orbit. Every method in this lesson uses two body motion.")
        with self.S(txt, cite="Vallado §10.4, p. 766; §7.5.2, p. 465; lesson m08 L3", tone="key") as t:
            self.swap([FadeIn(key)], keep=pic + [far, wrong, near], rt=0.8)
            self.play(Circumscribe(key[0], color=MC, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 2 · Gibbs: three positions
    # ==================================================================
    def ch_gibbs(self):
        hd = self.heading("2 · Gibbs: three positions")
        c = np.array([-2.75, -0.15, 0])
        s = 2.75e-7
        orb, earth, arrs, labs, pts = self.gibbs_pic(c, s)
        self.req(in_box(to_scene(G_ELL, c, s), LBOX), 2)
        mot = ok(arrow2(pts[0], pts[0] + 0.55 * np.array([G_V0[0], G_V0[1], 0]) / np.linalg.norm(G_V0),
                        GREY_B, 6, 0.2))
        vdir = np.array([G_V2[0], G_V2[1], 0]) / np.linalg.norm(G_V2)
        vq = ok(DashedLine(pts[1], pts[1] + 1.1 * vdir, color=VC, stroke_width=6, dash_length=0.12))
        lq = MathTex(r"\mathbf v_2 = \ ?", font_size=MS, color=VC).next_to(pts[1] + 1.1 * vdir, RIGHT, buff=0.15)
        info = VGroup(Text("radar: three positions,", font_size=TS, color=WHITE),
                      Text("in time order", font_size=TS, color=WHITE),
                      Text("wanted: the middle velocity", font_size=TS, color=VC)).arrange(DOWN, buff=0.3)
        self.fitw(info, RW - 0.4)
        info.move_to([RX, -1.0, 0])
        txt = ("Say a radar gives you three positions of a satellite, r one, r two and r three, in time order. To "
               "know the orbit, you also need a velocity. The Gibbs method finds the middle one, v two.")
        with self.S(txt, cite="Vallado §7.5, p. 454; §7.5.1, p. 454") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), Create(orb)], rt=1.0)
            self.play(*[GrowArrow(a) for a in arrs], *[FadeIn(l) for l in labs], FadeIn(mot), FadeIn(info[0]),
                      FadeIn(info[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(vq), FadeIn(lq), FadeIn(info[2]), run_time=1.0)

        pic = [hd, earth, orb] + arrs + labs + [mot]
        plane = ok(Polygon(*to_scene(G_ELL[::6], c, s), stroke_width=0, fill_color=GC, fill_opacity=0.16))
        geo = VGroup(Text("one orbit, one plane", font_size=TX, color=GC),
                     Text("pure geometry:", font_size=TS, color=WHITE),
                     Text("vectors and lengths,", font_size=TS, color=WHITE),
                     Text("no times", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.3)
        self.fitw(geo, RW - 0.4)
        geo.move_to([RX, 0.4, 0])
        txt = ("Three positions on one orbit lie in one plane. The Gibbs method is pure geometry. It uses the three "
               "vectors and their lengths, but not the times.")
        with self.S(txt, cite="Vallado §7.5.1, pp. 455, 459; p. 460 (Algorithm 54)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(plane), FadeIn(geo[0])], keep=pic + [vq, lq], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(geo[1]), run_time=0.6)
            self.at(t, T[2][0])
            self.play(FadeIn(geo[2]), FadeIn(geo[3]), run_time=0.8)

        eqs = VGroup(MathTex(r"\mathbf N = r_1(\mathbf r_2\times\mathbf r_3) + r_2(\mathbf r_3\times\mathbf r_1)"
                             r" + r_3(\mathbf r_1\times\mathbf r_2)", font_size=MS),
                     MathTex(r"\mathbf D = \mathbf r_1\times\mathbf r_2 + \mathbf r_2\times\mathbf r_3"
                             r" + \mathbf r_3\times\mathbf r_1", font_size=MS),
                     MathTex(r"\mathbf S = \mathbf r_1(r_2-r_3) + \mathbf r_2(r_3-r_1) + \mathbf r_3(r_1-r_2)",
                             font_size=MS),
                     MathTex(r"\mathbf v_2 = \sqrt{\frac{\mu}{N D}}\left(\frac{\mathbf D\times\mathbf r_2}{r_2}"
                             r" + \mathbf S\right)", font_size=MT, color=VC)).arrange(DOWN, buff=0.4)
        self.fitw(eqs, CX1 - CX0 - 0.4)
        eqs.move_to(center_of(CBOX))
        txt = ("From cross products and lengths of the three vectors, you build three helper vectors, N, D and S. Then v two "
               "follows in one line.")
        with self.S(txt, cite="Vallado §7.5.1, pp. 456–460, Eq. (7-24), Algorithm 54; lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd], rt=0.8)
            self.play(LaggedStart(*[FadeIn(e) for e in eqs[:3]], lag_ratio=0.5), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[3]), run_time=1.0)

        # the computed example
        orb, earth, arrs, labs, pts = self.gibbs_pic(c, s)
        mot = ok(arrow2(pts[0], pts[0] + 0.55 * np.array([G_V0[0], G_V0[1], 0]) / np.linalg.norm(G_V0),
                        GREY_B, 6, 0.2))
        pic = [hd, earth, orb] + arrs + labs + [mot]
        sep = VGroup(angle_arc(c, 0.75, np.degrees(np.arctan2(G_R[0][1], G_R[0][0])),
                               np.degrees(np.arctan2(G_R[1][1], G_R[1][0])), MC),
                     angle_arc(c, 0.95, np.degrees(np.arctan2(G_R[1][1], G_R[1][0])),
                               np.degrees(np.arctan2(G_R[2][1], G_R[2][0])), MC))
        va = ok(arrow2(pts[1], pts[1] + 1.4 * vdir, VC, 8, 0.28))
        lv = MathTex(r"\mathbf v_2", font_size=MS, color=VC).next_to(pts[1] + 1.4 * vdir, RIGHT, buff=0.15)
        res = VGroup(Text("15 min apart, about 46°", font_size=TS, color=MC),
                     MathTex(rf"|\mathbf v_2| = {np.linalg.norm(G_V2) / 1e3:.3f}\ \mathrm{{km/s}}", font_size=MS, color=VC),
                     MathTex(r"\text{error} < 10^{-9}\ \mathrm{m/s}", font_size=MS, color=GC)).arrange(DOWN, buff=0.4)
        self.fitw(res, RW - 0.4)
        res.move_to([RX + 0.5, -0.6, 0])
        txt = ("Let's compute it. Take three positions, fifteen minutes apart, about forty six degrees from each "
               "other. Gibbs returns v two, and it matches the true velocity, to rounding error.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(orb)] + [FadeIn(a) for a in arrs] + [FadeIn(l) for l in labs]
                      + [FadeIn(mot)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(sep), FadeIn(res[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(va), FadeIn(lv), FadeIn(res[1]), run_time=1.0)
            self.play(FadeIn(res[2]), run_time=0.8)

        # coplanarity: a tilted sketch
        o = np.array([1.4, -2.2, 0])
        pl = ok(Polygon([0.6, -2.6, 0], [5.4, -2.6, 0], [6.5, -0.6, 0], [1.7, -0.6, 0],
                        stroke_color=GC, stroke_width=4, fill_color=GC, fill_opacity=0.15))
        a2 = ok(arrow2(o, [4.4, -1.85, 0], RC, 6, 0.2))
        a3 = ok(arrow2(o, [2.4, -1.0, 0], RC, 6, 0.2))
        tip1 = np.array([4.6, -0.2, 0])
        a1 = ok(arrow2(o, tip1, MC, 6, 0.2))
        shadow = VGroup(dashed(tip1, [4.6, -1.3, 0], GREY_B), dashed(o, [4.6, -1.3, 0], GREY_B))
        l2 = MathTex(r"\mathbf r_2", font_size=MS, color=RC).next_to([4.4, -1.85, 0], RIGHT, buff=0.12)
        l3 = MathTex(r"\mathbf r_3", font_size=MS, color=RC).next_to([2.4, -1.0, 0], LEFT, buff=0.1)
        l1 = MathTex(r"\mathbf r_1", font_size=MS, color=MC).next_to(tip1, RIGHT, buff=0.12)
        sk = Text("sketch, angle enlarged", font_size=TS, color=GREY_B).move_to([3.5, CY0 + 0.2, 0])
        cop = VGroup(Text("noisy data: r1 leaves", font_size=TS, color=WHITE),
                     Text("the plane of r2, r3", font_size=TS, color=WHITE),
                     Text("real sensors: up to 2–3°", font_size=TS, color=MC),
                     Text("set your tolerance first", font_size=TS, color=GC)).arrange(DOWN, buff=0.3)
        self.fitw(cop, 5.2)
        cop.move_to([-3.6, 0.3, 0])
        grp = VGroup(pl, a2, a3, a1, shadow, l2, l3, l1)
        self.req(grp.get_left()[0] > 0.2 and grp.get_top()[1] < CY1 and grp.get_bottom()[1] > CY0, 3)
        txt = ("Real data are noisy, so r one leaves the plane of the other two, a little. Test that angle first. "
               "The book reports up to two or three degrees for real sensor data. Set your tolerance before you "
               "solve.")
        with self.S(txt, cite="Vallado §7.5.1, p. 455; p. 460, Eq. (7-27); lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl), GrowArrow(a2), GrowArrow(a3), FadeIn(l2), FadeIn(l3), FadeIn(sk),
                       FadeIn(cop[0]), FadeIn(cop[1])], keep=[hd], rt=1.0)
            self.play(GrowArrow(a1), Create(shadow), FadeIn(l1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cop[2]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(cop[3]), run_time=0.8)

        # quick check: reversed order
        orb, earth, arrs, labs, pts = self.gibbs_pic(c, s)
        rl = [MathTex(rf"\mathbf r_{k}", font_size=MS, color=MC).move_to(lab) for k, lab in zip((3, 2, 1), labs)]
        pic = [hd, earth, orb] + arrs
        qq = VGroup(Text("same positions,", font_size=TX, color=MC),
                    Text("reverse order:", font_size=TX, color=MC),
                    MathTex(r"\mathbf v_2 = \ ?", font_size=MT, color=MC)).arrange(DOWN, buff=0.35)
        qq.move_to([RX + 0.4, 1.4, 0])
        with self.S("Time for a quick check. You pass the same positions in reverse order. What comes out?",
                    tone="question") as t:
            self.swap([FadeIn(earth), FadeIn(orb)] + [FadeIn(a) for a in arrs] + [FadeIn(l) for l in rl]
                      + [FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        vr = np.array([G_VREV[0], G_VREV[1], 0]) / np.linalg.norm(G_VREV)
        vb = ok(arrow2(pts[1], pts[1] + 1.4 * vr, BAD, 8, 0.28))
        vg = ok(arrow2(pts[1], pts[1] + 1.4 * vdir, VC, 8, 0.28, opacity=0.35))
        lb = Text("backward", font_size=TS, color=BAD).next_to(pts[1] + 1.4 * vr, RIGHT, buff=0.15)
        aa = VGroup(Text("same speed,", font_size=TX, color=BAD),
                    Text("opposite direction", font_size=TX, color=BAD),
                    MathTex(r"\mathbf N,\ \mathbf D,\ \mathbf S\ \text{flip sign}", font_size=MS, color=GREY_B)
                    ).arrange(DOWN, buff=0.35)
        self.fitw(aa, RW - 0.4)
        aa.move_to([RX + 0.4, 1.4, 0])
        self.req(lb.get_left()[0] > CX0 and lb.get_bottom()[1] > CY0, 4)
        txt = ("You get the same speed, pointing backward. All three helper vectors flip their sign, and so does v "
               "two.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(aa[0]), FadeIn(aa[1]), GrowArrow(vb), FadeIn(vg), FadeIn(lb)],
                      keep=pic + rl, rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(aa[2]), run_time=0.8)
        with self.S("So keep the time order. Out of order, Gibbs gives a wrong answer.",
                    cite="Vallado §7.5.1, p. 454", tone="key") as t:
            self.play(Indicate(vb, color=BAD, scale_factor=1.08), run_time=1.5)

    # ==================================================================
    # 3 · Herrick-Gibbs: close together
    # ==================================================================
    def ch_hg(self):
        hd = self.heading("3 · Herrick-Gibbs: close together")
        # a radar pass: a short arc with many observations (computed on the Gibbs orbit, 1 s apart)
        c = np.array([-2.75, -0.15, 0])
        s = 2.75e-7
        arc_all = path(G_R0, G_V0, 50 * 60.0, 120)
        orb = polyline(to_scene(arc_all, c, s), GREY_B, 5)
        earth = VGroup(earth_disc(c, 0.25),
                       VGroup(Text("Earth", font_size=TS, color=GREY_B), Text("drawn small", font_size=TS, color=GREY_B))
                       .arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, -2.7, 0]).align_to([CX0 + 0.15, 0, 0], LEFT))
        pass_pts = path(G_R0, G_V0, 4 * 60.0, 40)
        _pp = to_scene(pass_pts, c, s)
        dots = VGroup(polyline(_pp, HC, 14),
                      Text("one pass", font_size=TS, color=HC).next_to(_pp[-1], LEFT, buff=0.3))
        ok(dots)
        info = VGroup(Text("one radar pass:", font_size=TX, color=WHITE),
                      Text("hundreds of observations,", font_size=TS, color=HC),
                      Text("very close together", font_size=TS, color=HC),
                      Text("Gibbs: tolerable to about 1°,", font_size=TS, color=BAD),
                      Text("then degrades quickly", font_size=TS, color=BAD)).arrange(DOWN, buff=0.3)
        self.fitw(info, RW - 0.4)
        info.move_to([RX, 0.4, 0])
        self.req(in_box(to_scene(arc_all, c, s), LBOX), 5)
        txt = ("Now a single radar pass. It gives hundreds of observations, very close together. For very close "
               "vectors, Gibbs becomes unreliable. The book finds it works tolerably down to about one degree, then "
               "it degrades quickly.")
        with self.S(txt, cite="Vallado §7.5.2, p. 461; §7.5.1, p. 459") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), Create(orb), FadeIn(info[0])], rt=1.0)
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05), FadeIn(info[1]), FadeIn(info[2]),
                      run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(info[3]), FadeIn(info[4]), run_time=0.8)

        tay = VGroup(MathTex(r"\mathbf r(t) = \mathbf r_2 + \dot{\mathbf r}_2 (t-t_2) + \dots", font_size=MS),
                     MathTex(r"\ddot{\mathbf r} = -\frac{\mu\,\mathbf r}{r^3}", font_size=MT, color=MC),
                     Text("uses the times t1, t2, t3", font_size=TS, color=HC)).arrange(DOWN, buff=0.45)
        self.fitw(tay, CX1 - CX0 - 0.6)
        tay.move_to(center_of(CBOX))
        txt = ("The Herrick Gibbs method also uses the times. It expands the position in a Taylor series about the middle time. "
               "Then it replaces the acceleration with the two body law, minus mu r over r cubed.")
        with self.S(txt, cite="Vallado §7.5.2, pp. 462–465, Eq. (7-28); lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tay[2])], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(Write(tay[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(tay[1]), run_time=1.0)

        hg = VGroup(
            MathTex(r"\mathbf v_2 = -\Delta t_{32}\Big(\frac{1}{\Delta t_{21}\Delta t_{31}} + ", r"\frac{\mu}{12r_1^3}",
                    r"\Big)\mathbf r_1", font_size=MS),
            MathTex(r"+ (\Delta t_{32}-\Delta t_{21})\Big(\frac{1}{\Delta t_{21}\Delta t_{32}} + ",
                    r"\frac{\mu}{12r_2^3}", r"\Big)\mathbf r_2", font_size=MS),
            MathTex(r"+ \Delta t_{21}\Big(\frac{1}{\Delta t_{32}\Delta t_{31}} + ", r"\frac{\mu}{12r_3^3}",
                    r"\Big)\mathbf r_3", font_size=MS)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        hg[1].shift(0.9 * RIGHT)
        hg[2].shift(0.9 * RIGHT)
        mus = VGroup(hg[0][1], hg[1][1], hg[2][1])
        note = MathTex(r"\Delta t_{ij} = t_i - t_j", font_size=MS, color=GREY_B)
        blk = VGroup(hg, note).arrange(DOWN, buff=0.5)
        self.fitw(blk, CX1 - CX0 - 0.4)
        blk.move_to(center_of(CBOX))
        txt = ("The result is one weighted sum of the three positions. Without the yellow mu terms, it is a plain "
               "finite difference. The mu terms put the physics in.")
        with self.S(txt, cite="Vallado §7.5.2, p. 466 (Algorithm 55); lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hg), FadeIn(note)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(mus.animate.set_color(MC), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(mus, color=MC, scale_factor=1.1), run_time=1.5)

        q = VGroup(Text("3° apart, no noise:", font_size=TX, color=WHITE),
                   Text("how much do the mu terms matter?", font_size=TX, color=MC)).arrange(DOWN, buff=0.35)
        self.fitw(q, CX1 - CX0 - 0.6)
        q.move_to([0, 1.3, 0])
        with self.S("Before I show it. Three degrees apart, how much do the mu terms matter?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=0.8)
        self.wait(PAUSE)

        # bars on a log scale (error in m/s)
        y0b = -2.2
        xL, xR = -5.4, 5.4

        def X(err):
            return xL + (xR - xL) * (np.log10(err) + 4) / 5       # 1e-4 .. 10 m/s
        axis = VGroup(ok(Line([xL, y0b, 0], [xR, y0b, 0], color=GREY_B, stroke_width=4)))
        for e, txt_ in ((1e-3, r"1\ \mathrm{mm/s}"), (1.0, r"1\ \mathrm{m/s}")):
            axis.add(ok(Line([X(e), y0b - 0.1, 0], [X(e), y0b + 0.1, 0], color=GREY_B, stroke_width=4)),
                     MathTex(txt_, font_size=MS, color=GREY_B).move_to([X(e), y0b - 0.5, 0]))
        b0 = ok(Rectangle(width=X(H_ERR0) - xL, height=0.5, stroke_width=0, fill_color=BAD, fill_opacity=0.9)
                .move_to([(xL + X(H_ERR0)) / 2, -0.45, 0]))
        b1 = ok(Rectangle(width=X(H_ERR) - xL, height=0.5, stroke_width=0, fill_color=GC, fill_opacity=0.9)
                .move_to([(xL + X(H_ERR)) / 2, -1.35, 0]))
        t0 = MathTex(rf"\text{{without}}\ \mu:\ {H_ERR0:.1f}\ \mathrm{{m/s}}", font_size=MS, color=BAD)
        t0.next_to(b0, UP, buff=0.12).align_to(b0, LEFT)
        t1 = MathTex(rf"\text{{with}}\ \mu:\ {H_ERR * 1e3:.1f}\ \mathrm{{mm/s}}", font_size=MS, color=GC)
        t1.next_to(b1, RIGHT, buff=0.25)
        cap = Text("1 min apart (3°), velocity error, log scale", font_size=TS, color=GREY_B).move_to([0, 1.3, 0])
        self.req(t1.get_right()[0] < CX1 and t0.get_top()[1] < cap.get_bottom()[1] - 0.1, 6)
        self.req(t1.get_bottom()[1] > y0b + 0.1, 7)
        txt = ("Let's compute it, with positions one minute apart, three degrees. The simple difference is off by "
               "about three meters per second. With the mu terms, the error drops below two millimeters per second.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cap), FadeIn(axis)], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(GrowFromEdge(b0, LEFT), FadeIn(t0), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowFromEdge(b1, LEFT), FadeIn(t1), run_time=1.2)

        # the book's guidance on a spacing axis (log scale, degrees)
        ya = -0.6

        def A(deg):
            return -5.6 + 11.2 * (np.log10(deg) + 1) / 3             # 0.1 .. 100 deg
        sp = VGroup(ok(arrow2([-5.6, ya, 0], [5.85, ya, 0], GREY_B, 5, 0.2)))
        for d_, s_ in ((1, "1°"), (5, "5°"), (70, "70°")):
            sp.add(ok(Line([A(d_), ya - 0.12, 0], [A(d_), ya + 0.12, 0], color=GREY_B, stroke_width=4)),
                   Text(s_, font_size=TS, color=GREY_B).move_to([A(d_), ya - 0.62, 0]))
        band = ok(Rectangle(width=A(5) - A(1), height=0.6, stroke_width=0, fill_color=MC, fill_opacity=0.35)
                  .move_to([(A(1) + A(5)) / 2, ya, 0]))
        lband = Text("crossover", font_size=TS, color=MC).move_to([(A(1) + A(5)) / 2, ya + 0.65, 0])
        lhg = Text("Herrick-Gibbs better", font_size=TS, color=HC).move_to([A(0.3), ya + 1.4, 0])
        lg = Text("Gibbs better", font_size=TS, color=GC).move_to([A(20), ya + 1.4, 0])
        m3 = VGroup(Dot([A(3), ya, 0], radius=0.11, color=HC),
                    Text("3°: may be acceptable", font_size=TS, color=HC).move_to([A(3) - 0.2, ya - 1.25, 0]))
        m70 = VGroup(Dot([A(70), ya, 0], radius=0.11, color=BAD),
                     Text("70°: erroneous", font_size=TS, color=BAD).move_to([A(70) - 0.6, ya - 1.25, 0]))
        hgl = Text("for Herrick-Gibbs:", font_size=TS, color=GREY_B).move_to([-4.0, ya - 1.25, 0])
        noise = Text("closer vectors: noise hurts more", font_size=TS, color=WHITE).move_to([0, -2.75, 0])
        xl = Text("spacing between positions", font_size=TS, color=GREY_B).move_to([0, 1.9, 0])
        self.req(lhg.get_left()[0] > CX0 and lg.get_right()[0] < CX1 and m70[1].get_right()[0] < CX1, 8)
        self.req(hgl.get_right()[0] < m3[1].get_left()[0] - 0.1 and m3[1].get_right()[0] < m70[1].get_left()[0] - 0.1, 9)
        txt = ("So when do you use which? The book puts the crossover between one and five degrees. For Herrick "
               "Gibbs, it says three degrees may be acceptable, and seventy degrees erroneous. And the closer the vectors, "
               "the more the observation errors hurt.")
        with self.S(txt, cite="Vallado §7.5.2, p. 467; p. 462") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sp), FadeIn(xl)], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(band), FadeIn(lband), FadeIn(lhg), FadeIn(lg), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(hgl), FadeIn(m3), run_time=0.8)
            self.play(FadeIn(m70), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(noise), run_time=0.8)
        with self.S("Close together, use Herrick Gibbs. Far apart, use Gibbs. Where they cross depends on your "
                    "noise, and you measure it yourself in the notebook.", cite="Vallado §7.5.2, p. 467; lesson m08 L3",
                    tone="key") as t:
            self.play(Circumscribe(VGroup(band, lband), color=MC, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 4 · Angles only
    # ==================================================================
    def ch_angles(self):
        hd = self.heading("4 · Angles only")
        o = np.array([-3.5, -1.2, 0])
        s = 3.0
        al, de = 50 * D2R, 32 * D2R
        Lv = np.array([np.cos(de) * np.cos(al), np.cos(de) * np.sin(al), np.sin(de)])
        foot = np.array([Lv[0], Lv[1], 0.0])
        axes = VGroup(ok(arrow2(o, obl(o, s, [1.0, 0, 0]), GREY_B, 5, 0.2)),
                      ok(arrow2(o, obl(o, s, [0, 0.95, 0]), GREY_B, 5, 0.2)),
                      ok(arrow2(o, obl(o, s, [0, 0, 1.15]), GREY_B, 5, 0.2)))
        aL = ok(arrow2(o, obl(o, s, Lv), LC, 8, 0.26))
        drop = dashed(obl(o, s, Lv), obl(o, s, foot), GREY_B)
        base = dashed(o, obl(o, s, foot), GREY_B)
        # alpha arc in the equator plane, delta arc in the vertical plane (sampled, then projected)
        aa = polyline([obl(o, s * 0.3, [np.cos(x), np.sin(x), 0]) for x in np.linspace(0, al, 30)], MC, 5)
        dd = polyline([obl(o, s * 0.75, [np.cos(x) * np.cos(al), np.cos(x) * np.sin(al), np.sin(x)])
                       for x in np.linspace(0, de, 30)], MC, 5)
        la = MathTex(r"\alpha", font_size=MS, color=MC).move_to(obl(o, s * 0.5, [np.cos(al / 2), np.sin(al / 2), 0])
                                                                + np.array([0, -0.22, 0]))
        ld = MathTex(r"\delta", font_size=MS, color=MC).move_to(obl(o, s * 0.52, [np.cos(de / 2) * np.cos(al),
                                                                               np.cos(de / 2) * np.sin(al),
                                                                               np.sin(de / 2)]) + np.array([0.1, 0.28, 0]))
        lL = MathTex(r"\hat{\mathbf L}", font_size=MS, color=LC).next_to(obl(o, s, Lv), UR, buff=0.08)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.7, 2.4, 0])
        grp = VGroup(axes, aL, drop, base, aa, dd, la, ld, lL)
        self.req(grp.get_left()[0] > CX0 and grp.get_right()[0] < -0.3 and grp.get_top()[1] < CY1
                 and grp.get_bottom()[1] > CY0, 10)
        info = VGroup(Text("a telescope: no range", font_size=TX, color=WHITE),
                      Text("compares with known stars", font_size=TS, color=GREY_B),
                      Text("right ascension α", font_size=TS, color=MC),
                      Text("declination δ", font_size=TS, color=MC)).arrange(DOWN, buff=0.3)
        self.fitw(info, RW - 0.4)
        info.move_to([RX, 1.2, 0])
        txt = ("Now an optical sensor. A telescope sees no range. It compares the satellite with the known stars, "
               "and gives two angles, right ascension, alpha, and declination, delta.")
        with self.S(txt, cite="Vallado §7.3, pp. 433–434") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axes), FadeIn(sk), FadeIn(info[0])], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(aL), FadeIn(info[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(base), Create(drop), Create(aa), FadeIn(la), FadeIn(info[2]), run_time=1.0)
            self.play(Create(dd), FadeIn(ld), FadeIn(info[3]), run_time=1.0)

        eqL = MathTex(r"\hat{\mathbf L} = \begin{bmatrix}\cos\delta\cos\alpha\\ \cos\delta\sin\alpha\\"
                      r" \sin\delta\end{bmatrix}", font_size=MS, color=LC)
        eqL.move_to([RX, -1.4, 0])
        self.req(eqL.get_top()[1] < info.get_bottom()[1] - 0.15 and eqL.get_bottom()[1] > CY0, 11)
        with self.S("The two angles give a unit vector along the line of sight, L hat.",
                    cite="Vallado §7.3, p. 434, Eq. (7-4)") as t:
            self.play(FadeIn(lL), Write(eqL), run_time=1.5)

        # line of sight from a site on a turning Earth (sketch)
        cE = np.array([-3.6, -1.6, 0])
        rE = 1.3
        earth = earth_disc(cE, rE)
        sites = [cE + rE * dirv(a) for a in (52, 64, 76)]
        rays_dir = [dirv(30), dirv(55), dirv(85)]
        rays = [dashed(p, p + 2.3 * d, LC, 5) for p, d in zip(sites, rays_dir)]
        sd = [Dot(p, radius=0.1, color=WHITE) for p in sites]
        cands = VGroup(*[Dot(sites[1] + k * rays_dir[1], radius=0.08, color=MC) for k in (0.7, 1.3, 1.9)])
        ok(cands)
        lR = MathTex(r"\mathbf R_2", font_size=MS, color=WHITE).move_to(cE + 0.75 * dirv(64))
        lrho = MathTex(r"\rho_2\,?", font_size=MS, color=MC).next_to(cands[1], RIGHT, buff=0.15)
        turn = ok(CurvedArrow(cE + (rE + 0.3) * dirv(110), cE + (rE + 0.3) * dirv(165), radius=rE + 0.3,
                              color=GREY_B, stroke_width=5, tip_length=0.2))
        sk2 = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.7, 2.4, 0])
        allr = VGroup(*rays, earth, turn)
        self.req(allr.get_left()[0] > CX0 and allr.get_right()[0] < -0.3 and allr.get_top()[1] < CY1, 12)
        eqr = VGroup(MathTex(r"\mathbf r_i = \mathbf R_i + \rho_i\,\hat{\mathbf L}_i", font_size=MT, color=WHITE),
                     Text("ρ: unknown slant range", font_size=TS, color=MC),
                     Text("R: station, inertial frame,", font_size=TS, color=GREY_B),
                     Text("turns with the Earth", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(eqr, RW - 0.4)
        eqr.move_to([RX, 0.3, 0])
        txt = ("The satellite sits somewhere along that line. Its position is the station vector, plus an unknown slant "
               "range, rho, times L hat. And the station turns with the Earth, so it is in a different place at each "
               "time, in one common inertial frame.")
        with self.S(txt, cite="Vallado §7.3, p. 434, Eq. (7-5); §7.3.2, p. 442; lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(sk2), FadeIn(sd[1]), FadeIn(lR), Create(rays[1])], keep=[hd], rt=1.0)
            self.play(FadeIn(cands), FadeIn(lrho), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(eqr[0]), FadeIn(eqr[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(turn), FadeIn(sd[0]), FadeIn(sd[2]), Create(rays[0]), Create(rays[2]),
                      FadeIn(eqr[2]), FadeIn(eqr[3]), run_time=1.5)

        pic = [hd, earth, sk2, lR, turn] + sd + rays
        qq = VGroup(Text("an orbit needs six numbers", font_size=TX, color=WHITE),
                    Text("how many sightings?", font_size=TX, color=MC)).arrange(DOWN, buff=0.35)
        self.fitw(qq, RW - 0.4)
        qq.move_to([RX, 0.3, 0])
        with self.S("Time for a quick check. Every orbit needs six numbers. How many sightings do you need?",
                    tone="question") as t:
            self.swap([FadeIn(qq)], keep=pic, rt=0.8)
        self.wait(QPAUSE)

        aa_ = VGroup(MathTex(r"3 \times (\alpha, \delta) = 6", font_size=MT, color=GC),
                     Text("unknown: three ranges", font_size=TX, color=MC),
                     MathTex(r"\rho_1,\ \rho_2,\ \rho_3", font_size=MT, color=MC)).arrange(DOWN, buff=0.4)
        self.fitw(aa_, RW - 0.4)
        aa_.move_to([RX, 0.3, 0])
        with self.S("Three. Each sighting gives two angles, so three sightings make six numbers. What you must find are the "
                    "three ranges.", cite="Vallado §7.3, p. 433; §7.3.1, p. 435", tone="key") as t:
            self.swap([FadeIn(aa_[0])], keep=pic, rt=0.8)
            self.play(FadeIn(aa_[1]), FadeIn(aa_[2]), Indicate(VGroup(*rays), color=MC, scale_factor=1.02),
                      run_time=1.5)

    # ==================================================================
    # 5 · Gauss's method
    # ==================================================================
    def ch_gauss(self):
        hd = self.heading("5 · Gauss's method")
        c = np.array([-2.75, -0.15, 0])
        s = 2.75e-7
        orb, earth, arrs, labs, pts = self.gibbs_pic(c, s)
        p1 = c + s * C13[0] * np.array([G_R[0][0], G_R[0][1], 0])
        p3 = c + s * C13[1] * np.array([G_R[2][0], G_R[2][1], 0])
        a1s = ok(arrow2(c, p1, MC, 6, 0.2))
        a3s = ok(arrow2(p1, p1 + (p3 - c), MC, 6, 0.2))
        self.req(np.linalg.norm(p1 + (p3 - c) - pts[1]) < 1e-6, 13)
        u1 = (p1 - c) / np.linalg.norm(p1 - c)
        u3 = (pts[1] - p1) / np.linalg.norm(pts[1] - p1)
        l1s = MathTex(r"c_1\mathbf r_1", font_size=MS, color=MC).move_to((c + p1) / 2 + 0.55 * np.array([u1[1], -u1[0], 0]))
        l3s = MathTex(r"c_3\mathbf r_3", font_size=MS, color=MC).move_to(p1 + 0.3 * (pts[1] - p1) + 0.45 * np.array([-u3[1], u3[0], 0]) + np.array([-0.08, 0, 0]))
        eq = VGroup(MathTex(r"\mathbf r_2 = c_1\mathbf r_1 + c_3\mathbf r_3", font_size=MT, color=MC),
                    MathTex(r"c_1 = \frac{g_3}{f_1g_3 - f_3g_1}", font_size=MS),
                    MathTex(r"c_3 = \frac{-g_1}{f_1g_3 - f_3g_1}", font_size=MS),
                    Text("f, g: they need the orbit", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(eq, RW - 0.4)
        eq.move_to([RX, 0.3, 0])
        txt = ("Gauss starts from the plane. Three positions on one orbit share one plane. So r two is a weighted "
               "sum of r one and r three.")
        with self.S(txt, cite="Vallado §7.3.2, p. 439, Eq. (7-14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(orb)] + [FadeIn(a) for a in arrs] +
                      [FadeIn(l) for l in labs], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(a1s), FadeIn(l1s), run_time=1.0)
            self.play(GrowArrow(a3s), FadeIn(l3s), FadeIn(eq[0]), run_time=1.0)
        txt = ("The f and g coefficients of lesson two give those numbers. But f and g need the orbit, and you do "
               "not know it yet.")
        with self.S(txt, cite="Vallado §7.3.2, pp. 439–440; lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eq[1]), FadeIn(eq[2]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eq[3]), run_time=0.8)

        # the elimination picture: L2 x L3 is perpendicular to L2 and L3 (sketch)
        o = np.array([-4.0, -0.6, 0])
        sc = 1.8
        v2_, v3_ = np.array([1.4, 0.3, 0.0]), np.array([-0.3, 1.2, 0.0])
        nn = np.cross(v2_, v3_)
        nn = nn / np.linalg.norm(nn) * 1.4
        patch = ok(Polygon(obl(o, sc, -0.15 * v2_ - 0.15 * v3_), obl(o, sc, 1.1 * v2_ - 0.15 * v3_),
                           obl(o, sc, 1.1 * v2_ + 1.1 * v3_), obl(o, sc, -0.15 * v2_ + 1.1 * v3_),
                           stroke_width=0, fill_color=LC, fill_opacity=0.18))
        aL2 = ok(arrow2(o, obl(o, sc, v2_), LC, 7, 0.24))
        aL3 = ok(arrow2(o, obl(o, sc, v3_), LC, 7, 0.24))
        aN = ok(arrow2(o, obl(o, sc, nn), MC, 8, 0.26))
        lL2 = MathTex(r"\hat{\mathbf L}_2", font_size=MS, color=LC).next_to(obl(o, sc, v2_), LEFT, buff=0.12)
        lL3 = MathTex(r"\hat{\mathbf L}_3", font_size=MS, color=LC).next_to(obl(o, sc, v3_), RIGHT, buff=0.12)
        lN = MathTex(r"\hat{\mathbf L}_2\times\hat{\mathbf L}_3", font_size=MS, color=MC).next_to(obl(o, sc, nn), UP,
                                                                                                buff=0.12)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.7, 2.4, 0])
        grp = VGroup(patch, aL2, aL3, aN, lL2, lL3, lN)
        self.req(grp.get_left()[0] > CX0 and grp.get_right()[0] < -0.3 and grp.get_top()[1] < CY1
                 and grp.get_bottom()[1] > CY0, 14)
        el = VGroup(MathTex(r"c_1\mathbf r_1 - \mathbf r_2 + c_3\mathbf r_3 = \mathbf 0", font_size=MS),
                    MathTex(r"\mathbf r_i = \mathbf R_i + \rho_i\hat{\mathbf L}_i", font_size=MS, color=GREY_B),
                    MathTex(r"\cdot\,(\hat{\mathbf L}_2\times\hat{\mathbf L}_3):\ \ \text{only}\ \rho_1\ \text{left}",
                            font_size=MS, color=MC),
                    Text("the algebra: yours, on paper", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(el, RW - 0.3)
        el.move_to([RX, 0.3, 0])
        txt = ("Now write each position with its line of sight. That gives one vector equation, and three unknown "
               "ranges. Here is the trick. Take the dot product with L two cross L three. That vector is "
               "perpendicular to both, so their terms vanish, and only rho one is left.")
        with self.S(txt, cite="lesson m08 L3 (step 3); Vallado §7.3.2, p. 440, Eq. (7-5) substituted into (7-14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(el[0]), FadeIn(el[1])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sk), FadeIn(patch), GrowArrow(aL2), GrowArrow(aL3), FadeIn(lL2), FadeIn(lL3),
                      run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(aN), FadeIn(lN), FadeIn(el[2]), run_time=1.2)
        with self.S("The other two dot products work the same way. Doing the algebra is your job, on paper.",
                    cite="lesson m08 L3") as t:
            self.play(FadeIn(el[3]), run_time=0.8)

        # series, rho2(r2), closing equation, polynomial
        ser = VGroup(Text("first estimate: short series for f and g", font_size=TS, color=WHITE),
                     Text("(the series for f: derivation D4)", font_size=TS, color=GREY_B),
                     MathTex(r"\rho_2 = A + \frac{\mu B}{r_2^3}", font_size=MT, color=MC),
                     MathTex(r"r_2^2 = \rho_2^2 + 2\rho_2\,(\hat{\mathbf L}_2\cdot\mathbf R_2) + R_2^2", font_size=MS,
                             color=LC),
                     MathTex(r"r_2^8 + k_6\,r_2^6 + k_3\,r_2^3 + k_0 = 0", font_size=MT, color=WHITE)
                     ).arrange(DOWN, buff=0.38)
        self.fitw(ser, CX1 - CX0 - 0.6)
        ser.move_to(center_of(CBOX))
        txt = ("For a first estimate, use short series for f and g. They depend only on the unknown radius, r two. "
               "The series for f is your derivation, D four. The middle range becomes A plus mu B over r two cubed, "
               "where A and B are known numbers.")
        with self.S(txt, cite="lesson m08 L3 (step 4); Vallado §7.3.2, pp. 440–441") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ser[0])], keep=[hd], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(ser[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(ser[2]), run_time=1.0)
        txt = ("Close the loop with the geometry of the station. That gives a polynomial in r two, of degree "
               "eight. Only the powers eight, six, three and zero appear.")
        with self.S(txt, cite="Vallado §7.3, p. 435, Eq. (7-6); §7.3.2, p. 441, Eq. (7-16); lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ser[3]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(ser[4]), run_time=1.0)
            self.play(Indicate(ser[4], color=MC, scale_factor=1.06), run_time=1.2)

        # the computed example: two curves cross at the root
        x0, x1, y0, y1 = -5.1, 0.4, -2.3, 1.9
        cs, cg, P = self.two_curves(x0, x1, y0, y1)
        fr = self.plot_frame(x0, x1, y0, y1, MathTex(r"r_2\ (\mathrm{km})", font_size=MS, color=GREY_B),
                             Text("range (km)", font_size=TS, color=GREY_B),
                             xticks=[(P(7000e3, 0)[0], "7000"), (P(8000e3, 0)[0], "8000")],
                             yticks=[(P(0, 1000e3)[1], "1000"), (P(0, 2000e3)[1], "2000")])
        ls_ = VGroup(ok(Line(ORIGIN, 0.6 * RIGHT, color=MC, stroke_width=7)),
                     Text("from the series", font_size=TS, color=MC)).arrange(RIGHT, buff=0.2)
        lg_ = VGroup(ok(Line(ORIGIN, 0.6 * RIGHT, color=LC, stroke_width=7)),
                     Text("from the geometry", font_size=TS, color=LC)).arrange(RIGHT, buff=0.2)
        ls_.move_to([1.2, 2.35, 0], aligned_edge=LEFT)
        lg_.move_to([1.2, 1.8, 0], aligned_edge=LEFT)
        root = Dot(P(GA["r2"], rho_geom(GA["r2"])), radius=0.13, color=GC)
        rlab = VGroup(Text("the root:", font_size=TS, color=GC),
                      MathTex(rf"r_2 \approx {GA['r2'] / 1e3:,.0f}".replace(",", r"\,") + r"\ \mathrm{km}",
                              font_size=MS, color=GC)).arrange(RIGHT, buff=0.25)
        rlab.move_to([1.2, 1.1, 0], aligned_edge=LEFT)
        drop = dashed(P(GA["r2"], rho_geom(GA["r2"])), P(GA["r2"], 0), GC)
        ex = VGroup(Text("one station, 3 sightings", font_size=TS, color=WHITE),
                    Text("2 min apart", font_size=TS, color=WHITE),
                    Text("one positive root here", font_size=TS, color=GC),
                    Text("several: hard to choose", font_size=TS, color=GREY_B),
                    Text("the lesson check avoids it", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.28)
        self.fitw(ex, 5.4)
        ex.move_to([3.75, -1.0, 0])
        self.req(lg_.get_right()[0] < CX1 and ls_.get_right()[0] < CX1 and rlab.get_right()[0] < CX1, 15)
        self.req(ex.get_top()[1] < rlab.get_bottom()[1] - 0.1 and ex.get_left()[0] > x1 + 0.5, 16)
        txt = ("Let's compute it, for one station that sees a satellite three times, two minutes apart. Picture two "
               "curves. One is the range from the series, the other is the range from the geometry. Where they "
               "cross, the root, is your radius.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), FadeIn(ex[0]), FadeIn(ex[1])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(cs), FadeIn(ls_), run_time=1.2)
            self.play(Create(cg), FadeIn(lg_), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(root, scale=1.5), Create(drop), FadeIn(rlab), run_time=1.0)
        txt = ("Here there is one positive root. With several, choosing one is a known difficulty. The lesson check "
               "avoids that case.")
        with self.S(txt, cite="Vallado §7.3.2, p. 441; §7.3.1, p. 438; lesson m08 L3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ex[2]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(ex[3]), FadeIn(ex[4]), run_time=0.8)

        plot = [hd, fr, cs, cg, ls_, lg_, root, rlab, drop]
        qq = VGroup(Text("first estimate:", font_size=TX, color=MC),
                    Text("how far off?", font_size=TX, color=MC)).arrange(DOWN, buff=0.35)
        qq.move_to([3.75, -1.0, 0])
        with self.S("Before I show it. How far off is this first estimate?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=plot, rt=0.8)
        self.wait(PAUSE)

        an = VGroup(MathTex(rf"\text{{true radius: }} {GA_R2N / 1e3:,.0f}".replace(",", r"\,") + r"\ \mathrm{km}",
                            font_size=MS, color=WHITE),
                    MathTex(rf"\text{{position off by }} {GA_FIRST_ERR / 1e3:.1f}\ \mathrm{{km}}", font_size=MS,
                            color=BAD),
                    Text("series: approximate", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(an, 5.4)
        an.move_to([3.75, -1.0, 0])
        with self.S("The position is off by about four kilometers, because the series are only approximate.") as t:
            self.swap([FadeIn(an)], keep=plot, rt=0.8)

        # refinement: the middle range per pass
        n_show = 12
        ks = np.arange(n_show + 1)
        ymin, ymax = 873.5, 881.0
        x0, x1, y0, y1 = -5.2, -0.6, -2.2, 1.8

        def Q(k, v):
            return np.array([x0 + (x1 - x0) * k / n_show, y0 + (y1 - y0) * (v - ymin) / (ymax - ymin), 0])
        self.req(GA_RHO2[:n_show + 1].min() > ymin and GA_RHO2[:n_show + 1].max() < ymax, 18)
        fr2 = self.plot_frame(x0, x1, y0, y1, Text("pass", font_size=TS, color=GREY_B),
                              MathTex(r"\rho_2\ (\mathrm{km})", font_size=MS, color=GREY_B),
                              xticks=[(Q(0, ymin)[0], "0"), (Q(5, ymin)[0], "5"), (Q(10, ymin)[0], "10")],
                              yticks=[(Q(0, 875)[1], "875"), (Q(0, 880)[1], "880")])
        truth = dashed(Q(0, GA_RHO[1] / 1e3), Q(n_show, GA_RHO[1] / 1e3), GC)
        ltr = Text("truth", font_size=TS, color=GC).next_to(Q(n_show, GA_RHO[1] / 1e3), RIGHT, buff=0.3)
        line = polyline([Q(k, GA_RHO2[k]) for k in ks], MC, 5)
        dots = VGroup(*[Dot(Q(k, GA_RHO2[k]), radius=0.09, color=MC) for k in ks])
        ok(dots)
        loop = VGroup(Text("exact f and g", font_size=TS, color=WHITE),
                      Text("from the current state", font_size=TS, color=WHITE),
                      Text("then the ranges again", font_size=TS, color=WHITE),
                      Text("repeat until steady", font_size=TS, color=MC)).arrange(DOWN, buff=0.28)
        self.fitw(loop, 5.0)
        loop.move_to([3.7, 1.0, 0])
        res = MathTex(rf"\text{{{GA_NPASS} passes: error}} < 1\ \mathrm{{mm}}", font_size=MS, color=GC)
        self.fitw(res, 5.4)
        res.move_to([3.7, -1.9, 0])
        self.req(ltr.get_right()[0] < loop.get_left()[0] - 0.05 or ltr.get_top()[1] < loop.get_bottom()[1], 19)
        nw = {17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty one", 22: "twenty two",
              23: "twenty three"}[GA_NPASS]
        txt = ("So refine. Use exact f and g, from the current state, with the universal variable of lesson two. "
               "Then solve for the ranges again, and repeat until they stop changing. Here, the middle range "
               f"swings in, and after {nw} passes the position is right to below a millimeter.")
        with self.S(txt, cite="Vallado §7.3.2, pp. 441–442; lesson m08 L3 (step 7)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr2), FadeIn(loop[0]), FadeIn(loop[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(loop[2]), FadeIn(loop[3]), Create(truth), FadeIn(ltr), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(line), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.15), run_time=2.4)
            self.play(FadeIn(res), run_time=0.8)

        lim = VGroup(Text("best below about 60° between sightings", font_size=TX, color=WHITE),
                     Text("remarkably well at 10° or less", font_size=TX, color=GC),
                     Text("seldom exact: start for differential correction", font_size=TX, color=MC),
                     Text("(lesson 4)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.45)
        self.fitw(lim, CX1 - CX0 - 0.6)
        lim.move_to(center_of(CBOX))
        txt = ("According to the book, the method of Gauss works best below about sixty degrees between sightings, and "
               "remarkably well at ten or less. It seldom gives an exact answer. It is the start for differential "
               "correction, in lesson four.")
        with self.S(txt, cite="Vallado §7.3.2, p. 439 (after Long et al. 1989); p. 442", tone="key") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lim[0])], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(lim[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(lim[2]), FadeIn(lim[3]), run_time=0.8)
            self.ch_recap(t)            # starts just before this key clip ends (no long gap between key blocks)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 3), CY1 - ch * (i // 3 + 1)) for i in range(5)]
        cells[3] = (CX0 + cw * 0.5, cells[3][1])
        cells[4] = (CX0 + cw * 1.5, cells[4][1])
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: the cost valleys with a start near the right answer
        m = mid(0)
        curve, P = self.cost_pic(m[0] - 1.7, m[0] + 1.7, m[1] - 0.9, m[1] + 0.9)
        out.append(VGroup(curve, Dot(P(COST_NEAR[-1]), radius=0.09, color=GC),
                          cap(0, Text("start near the truth", font_size=TS))))
        # 2: Gibbs: three positions and v2
        m = mid(1)
        c = m + np.array([-0.3, -0.05, 0])
        s = 0.95e-7
        g = VGroup(polyline(to_scene(G_ELL, c, s), GREY_B, 4), earth_disc(c, 0.1))
        pts = [c + s * np.array([r[0], r[1], 0]) for r in G_R]
        for p in pts:
            g.add(ok(arrow2(c, p, RC, 5, 0.15)))
        vd = np.array([G_V2[0], G_V2[1], 0]) / np.linalg.norm(G_V2)
        g.add(ok(arrow2(pts[1], pts[1] + 0.7 * vd, VC, 6, 0.18)))
        out.append(VGroup(g, cap(1, Text("Gibbs: geometry", font_size=TS))))
        # 3: the spacing band
        m = mid(2)
        bar = VGroup(ok(Line(m + np.array([-1.7, 0, 0]), m + np.array([1.7, 0, 0]), color=GREY_B, stroke_width=4)),
                     ok(Rectangle(width=0.9, height=0.45, stroke_width=0, fill_color=MC, fill_opacity=0.4)
                        .move_to(m + np.array([-0.2, 0, 0]))),
                     Text("HG", font_size=TS, color=HC).move_to(m + np.array([-1.3, 0.55, 0])),
                     Text("Gibbs", font_size=TS, color=GC).move_to(m + np.array([1.1, 0.55, 0])))
        out.append(VGroup(bar, cap(2, Text("close: Herrick-Gibbs", font_size=TS))))
        # 4: a line of sight from the site
        m = mid(3)
        cE = m + np.array([-0.9, -0.35, 0])
        g = VGroup(earth_disc(cE, 0.5))
        st = cE + 0.5 * dirv(60)
        g.add(dashed(st, st + 1.9 * dirv(40), LC, 5), Dot(st, radius=0.07, color=WHITE),
              Dot(st + 1.3 * dirv(40), radius=0.08, color=MC))
        out.append(VGroup(g, cap(3, MathTex(r"\mathbf R + \rho\,\hat{\mathbf L}", font_size=MS))))
        # 5: the two curves and the root
        m = mid(4)
        cs, cg, Pq = self.two_curves(m[0] - 1.6, m[0] + 1.6, m[1] - 0.9, m[1] + 0.9)
        out.append(VGroup(cs, cg, Dot(Pq(GA["r2"], rho_geom(GA["r2"])), radius=0.08, color=GC),
                          cap(4, Text("degree 8 + refine", font_size=TS))))
        return out

    def ch_recap(self, t_prev):
        hd = self.heading("Recap")
        th = self.thumbs()
        txt = ("Here are the five ideas. A batch fit needs a first orbit near the truth. Gibbs finds the middle "
               "velocity from three positions, by geometry. For positions close together, Herrick Gibbs uses the "
               "times and the two body law. A telescope gives directions, so the ranges are unknown. And Gauss's "
               "method finds them, with a polynomial of degree eight and a refinement loop.")
        with self.key_after(t_prev, txt, cite="Vallado §10.3, p. 756; §7.5.1, p. 459; §7.5.2, p. 467; §7.3, "
                                              "p. 434; §7.3.2, pp. 441–442") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(hd)], rt=0.8)
            for k in range(5):
                self.at(t, max(0.0, T[k + 1][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=MC),
                     Text("four functions  ·  gnclab check m08.L3", font_size=TX, color=GREY_B),
                     Text("find the Gibbs crossover yourself  ·  D4", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the four functions, and run the lesson check. Find the "
                    "crossover between Gibbs and Herrick Gibbs with your own code. Then derive D four on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
