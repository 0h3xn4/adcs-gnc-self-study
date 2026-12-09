"""m08.L2 - Universal variables and Lambert's problem (animated lecture).

Built on the approved M01 lectures and M04/M05 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M05):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the three example paths, the Newton steps, f and g, the family of transfers,
  the time-of-flight curve, the bisection and the burns of the porkchop cell are real computations
  with the universal-variable propagator and the universal-variable Lambert solver of the lesson;
- all pictures are flat 2-D sketches; where the Earth is drawn small, the caption says so;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m08.py, lesson m08 L2): the lecture does not show or say the
Taylor series of C(z) (derivation D3; the reference value in the trap demo is computed with
mpmath from the closed form at 50 digits, not with a series), it gives no formula and no number
for the semi-major axis of the minimum-energy transfer (derivation D2), no chord or semi-perimeter,
it does not show v1 = (r2 - f r1)/g or v2 (the lesson says "get v1 and v2 yourself"; the code
below forms them only to check the propagation), it computes no transfer angle for given numbers
(drill m08.lambert-geometry), no injection delta-v from C3 (drill m08.departure), and it does
not show or explain the notebook's porkchop grid (a prediction exercise; the ridge is not
discussed). It names D2, D3, the notebook and "gnclab check m08.L2" instead.

Course conventions (lesson m08 L2): SI units, mu = 3.986004418e14 m^3/s^2, alpha = 1/a =
2/r0 - v0^2/mu, z = alpha chi^2, Stumpff C, S (Vallado c2, c3, psi = z), A = sin(dth)
sqrt(r1 r2 / (1 - cos dth)), y(z), sqrt(mu) dt(z) as in the lesson; prograde means h_z > 0.
Every cited narration block is listed in L2_lambert.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import mpmath as mp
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
RC = WHITE                        # positions r0, r1, r2
VC = "#58c4dd"                    # velocities (the course's BLUE accent)
EC = GREEN                        # ellipse, z > 0
PC = YELLOW                       # parabola, z = 0, highlights, iteration steps
HYC = RED                         # hyperbola, z < 0
CC = "#58c4dd"                    # Stumpff C
SC = ORANGE                       # Stumpff S
TC = YELLOW                       # the transfer that answers the question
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
MU = 3.986004418e14               # m^3/s^2 (lesson, Module 8 constants table)
R_E = 6378137.0                   # m (lesson)
SMU = np.sqrt(MU)


def stC(z):
    """Stumpff C (lesson; Vallado Eq. 2-49 c2). Closed forms only; the pictures never use |z| < 1e-6."""
    if z > 1e-6:
        s = np.sqrt(z)
        return (1 - np.cos(s)) / z
    if z < -1e-6:
        s = np.sqrt(-z)
        return (np.cosh(s) - 1) / (-z)
    return 0.5                    # Vallado Algorithm 1 (p. 63); used only for z = 0 exactly here


def stS(z):
    """Stumpff S (lesson; Vallado Eq. 2-49 c3)."""
    if z > 1e-6:
        s = np.sqrt(z)
        return (s - np.sin(s)) / s ** 3
    if z < -1e-6:
        s = np.sqrt(-z)
        return (np.sinh(s) - s) / s ** 3
    return 1 / 6


def kepler_F(chi, r0n, vr0, alpha, dt):
    """Universal Kepler equation of the lesson (Vallado Eq. 2-50 rearranged): RHS - sqrt(mu) dt."""
    z = alpha * chi * chi
    return r0n * vr0 / SMU * chi ** 2 * stC(z) + (1 - alpha * r0n) * chi ** 3 * stS(z) + r0n * chi - SMU * dt


def kepler_r(chi, r0n, vr0, alpha):
    """Radius at chi (Vallado Eq. 2-50, second line): the slope of the time equation (Algorithm 8)."""
    z = alpha * chi * chi
    return chi ** 2 * stC(z) + r0n * vr0 / SMU * chi * (1 - z * stS(z)) + r0n * (1 - z * stC(z))


def kepler(r0, v0, dt, chi0=None, tol=1e-9, nmax=60):
    """Universal-variable propagation (lesson; Vallado Algorithm 8, pp. 93-94): Newton on chi,
    then the Lagrange coefficients f, g, fdot, gdot (Vallado Eq. 2-68)."""
    r0n = np.linalg.norm(r0)
    vr0 = r0 @ v0 / r0n
    alpha = 2 / r0n - v0 @ v0 / MU
    if chi0 is None:
        chi0 = SMU * alpha * dt if alpha > 1e-12 else SMU * dt / r0n
    chi = chi0
    hist = [chi]
    for _ in range(nmax):
        F = kepler_F(chi, r0n, vr0, alpha, dt)
        chi_n = chi - F / kepler_r(chi, r0n, vr0, alpha)
        hist.append(chi_n)
        if abs(chi_n - chi) < tol:
            chi = chi_n
            break
        chi = chi_n
    else:
        raise RuntimeError("Newton did not converge")
    z = alpha * chi * chi
    f = 1 - chi ** 2 / r0n * stC(z)
    g = dt - chi ** 3 / SMU * stS(z)
    r = f * r0 + g * v0
    rn = np.linalg.norm(r)
    fd = SMU / (rn * r0n) * (alpha * chi ** 3 * stS(z) - chi)
    gd = 1 - chi ** 2 / rn * stC(z)
    return r, fd * r0 + gd * v0, dict(f=f, g=g, fd=fd, gd=gd, hist=hist, chi=chi, alpha=alpha, rn=rn)


def transfer_angle(R1, R2, prograde=True):
    """Lesson: cos gives [0, pi]; the sign of (r1 x r2)_z against the wanted sense picks the way."""
    r1, r2 = np.linalg.norm(R1), np.linalg.norm(R2)
    th = np.arccos(np.clip(R1 @ R2 / (r1 * r2), -1, 1))
    cz = np.cross(R1, R2)[2]
    if (prograde and cz < 0) or (not prograde and cz >= 0):
        th = 2 * np.pi - th
    return th


def lam_A(r1, r2, th):
    return np.sin(th) * np.sqrt(r1 * r2 / (1 - np.cos(th)))        # lesson; Vallado Eq. (7-60)


def lam_y(z, r1, r2, A):
    return r1 + r2 + A * (z * stS(z) - 1) / np.sqrt(stC(z))         # lesson; Vallado p. 490


def lam_tof(z, r1, r2, A):
    """sqrt(mu) dt(z) = (y/C)^(3/2) S + A sqrt(y) (lesson; Vallado p. 491); dt in s, nan if y <= 0."""
    y = lam_y(z, r1, r2, A)
    if y <= 0:
        return np.nan
    return ((y / stC(z)) ** 1.5 * stS(z) + A * np.sqrt(y)) / SMU


def lambert(R1, R2, dt, prograde=True, lo=None, up=4 * np.pi ** 2, tol=1e-6):
    """Universal-variable Lambert by bisection (lesson; Vallado Algorithm 58, pp. 492-493)."""
    r1, r2 = np.linalg.norm(R1), np.linalg.norm(R2)
    th = transfer_angle(R1, R2, prograde)
    A = lam_A(r1, r2, th)
    if lo is None:
        lo = -4 * np.pi
        while np.isnan(lam_tof(lo, r1, r2, A)):          # Algorithm 58: readjust the lower bound until y > 0
            lo += 0.01
    hist = []
    for _ in range(300):
        z = (lo + up) / 2
        t = lam_tof(z, r1, r2, A)
        hist.append((lo, up, z, t))
        if np.isnan(t) or t <= dt:
            lo = z
        else:
            up = z
        if abs(t - dt) < tol:
            break
    y = lam_y(z, r1, r2, A)
    f = 1 - y / r1
    g = A * np.sqrt(y / MU)
    gd = 1 - y / r2
    v1 = (R2 - f * R1) / g                                # check only; never shown (lesson: "yourself")
    v2 = (gd * R2 - R1) / g
    return v1, v2, dict(z=z, th=th, A=A, hist=hist, y=y, f=f, g=g, gd=gd)


def path(r0, v0, t_end, n=240, stop=None):
    """Sample a trajectory with the universal propagator (continuation: each guess is the last chi)."""
    pts, chi = [r0.copy()], None
    for t in np.linspace(0, t_end, n + 1)[1:]:
        r, _, d = kepler(r0, v0, t, chi0=chi)
        chi = d["chi"]
        if stop is not None and stop(r):
            break
        pts.append(r)
    return np.array(pts)


def u2(deg, r=1.0):
    return r * np.array([np.cos(deg * D2R), np.sin(deg * D2R), 0.0])


# ---- chapter 1: three starts from the same point (computed with the same propagator) -----------
R0 = np.array([7000e3, 0.0, 0.0])
V_ESC = np.sqrt(2 * MU / 7000e3)
SPEEDS = (8.4e3, V_ESC, 12.0e3)
ALPHAS = [2 / 7000e3 - v * v / MU for v in SPEEDS]
assert ALPHAS[0] > 0 and abs(ALPHAS[1]) * 7000e3 < 1e-12 and ALPHAS[2] < 0
A_ELL = 1 / ALPHAS[0]
T_ELL = 2 * np.pi * np.sqrt(A_ELL ** 3 / MU)
assert f"{V_ESC / 1e3:.1f}" == "10.7"

# ---- chapter 1: Stumpff values at z = 0 and the cancellation trap ------------------------------
assert abs(stC(1e-5) - 0.5) < 1e-6 and abs(stS(1e-5) - 1 / 6) < 1e-6 and abs(stC(-1e-5) - 0.5) < 1e-6
Z_TRAP = 1e-12
C_NAIVE = (1 - np.cos(np.sqrt(Z_TRAP))) / Z_TRAP                 # the closed form in double precision
mp.mp.dps = 50
C_TRUE = float((1 - mp.cos(mp.sqrt(mp.mpf(Z_TRAP)))) / mp.mpf(Z_TRAP))   # the same formula at 50 digits
assert f"{C_NAIVE:.6f}" == "0.500044" and f"{C_TRUE:.12f}" == "0.500000000000"
assert abs(C_NAIVE - C_TRUE) / C_TRUE > 5e-5                     # wrong in the fifth digit

# ---- chapter 2: one propagation step (40 min) ---------------------------------------------------
K_R0 = np.array([7000e3, 0.0, 0.0])
K_V0 = np.array([1.5e3, 8.6e3, 0.0])
K_DT = 40 * 60.0
K_R, K_V, K_D = kepler(K_R0, K_V0, K_DT)
K_ALPHA = K_D["alpha"]
assert K_ALPHA > 0                                                # an ellipse
K_HIST = K_D["hist"]
assert abs(K_HIST[0] - SMU * K_ALPHA * K_DT) < 1e-9              # Vallado's first guess (Algorithm 8)
K_NEWTON = [f"{c:.3f}" for c in K_HIST[:5]]
assert K_NEWTON[3] == K_NEWTON[4] and K_NEWTON[2] != K_NEWTON[3]  # stops changing (3 decimals) after 3 steps
assert K_NEWTON[0].startswith("4529") and K_NEWTON[3].startswith("5104")
# the slope of the time equation is the radius (Vallado divides by r)
_h = 1e-3
_slope = (kepler_F(K_D["chi"] + _h, 7000e3, K_R0 @ K_V0 / 7000e3, K_ALPHA, 0) -
          kepler_F(K_D["chi"] - _h, 7000e3, K_R0 @ K_V0 / 7000e3, K_ALPHA, 0)) / (2 * _h)
assert abs(_slope / K_D["rn"] - 1) < 1e-7                        # d(sqrt(mu) dt)/dchi = r
assert abs((_slope / SMU) / (K_D["rn"] / SMU) - 1) < 1e-7          # so the plotted dt(chi) has slope r / sqrt(mu)
K_F, K_G = K_D["f"], K_D["g"]
assert f"{K_F:.2f}" == "-0.51" and f"{K_G:.0f}" == "1419"
K_WRONSK = K_F * K_D["gd"] - K_D["fd"] * K_G
assert abs(K_WRONSK - 1) < 1e-12
assert f"{K_WRONSK:.9f}" == "1.000000000"
# an independent check of the step: a fine fixed-step RK4 of the two-body equation
def _rk4(r, v, T, n=4000):
    h = T / n
    def acc(x):
        return -MU * x / np.linalg.norm(x) ** 3
    for _ in range(n):
        k1r, k1v = v, acc(r)
        k2r, k2v = v + h / 2 * k1v, acc(r + h / 2 * k1r)
        k3r, k3v = v + h / 2 * k2v, acc(r + h / 2 * k2r)
        k4r, k4v = v + h * k3v, acc(r + h * k3r)
        r = r + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r)
        v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return r, v
_rr, _vv = _rk4(K_R0, K_V0, K_DT)
assert np.linalg.norm(_rr - K_R) < 1.0                            # within a metre
# zero time: f = 1, g = 0
_r0z, _, _dz = kepler(K_R0, K_V0, 0.0, chi0=0.0)
assert abs(_dz["f"] - 1) < 1e-15 and abs(_dz["g"]) < 1e-15

# ---- chapter 3: Lambert example (r1 = 7000 km, r2 = 12000 km, 110 deg apart) ----------------------
L_R1 = np.array([7000e3, 0.0, 0.0])
L_R2 = 12000e3 * u2(110)
FAMILY = (25, 30, 45, 70, 120)                                    # minutes
FAM = {}
for _T in FAMILY:
    _v1, _v2, _d = lambert(L_R1, L_R2, _T * 60.0)
    _end, _, _ = kepler(L_R1, _v1, _T * 60.0)
    assert np.linalg.norm(_end - L_R2) < 0.05                     # lands on r2 (centimetres)
    FAM[_T] = (_v1, _d["z"], path(L_R1, _v1, _T * 60.0, 160))
assert FAM[25][1] < 0 and all(FAM[T][1] > 0 for T in FAMILY[1:])  # 25 min: hyperbola; the rest: ellipses
assert abs(transfer_angle(L_R1, L_R2, True) / D2R - 110) < 1e-9
assert abs(transfer_angle(L_R1, L_R2, False) / D2R - 250) < 1e-9
LONG_T = 120
_v1l, _, _dl = lambert(L_R1, L_R2, LONG_T * 60.0, prograde=False)
assert np.cross(L_R1, _v1l)[2] < 0 and _dl["z"] > 0               # retrograde, an ellipse, the long way
LONG_PATH = path(L_R1, _v1l, LONG_T * 60.0, 200)
_end, _, _ = kepler(L_R1, _v1l, LONG_T * 60.0)
assert np.linalg.norm(_end - L_R2) < 0.05
assert abs(lam_A(7000e3, 12000e3, np.pi - 1e-12)) < 1e-2 * 7000e3  # A -> 0 at 180 deg

# ---- chapter 4: the time-of-flight curve and the bisection (45 min) ---------------------------------
L_TH = transfer_angle(L_R1, L_R2, True)
L_A = lam_A(7000e3, 12000e3, L_TH)
assert L_A > 0
Z_LO_Y = -4 * np.pi
assert np.isnan(lam_tof(Z_LO_Y, 7000e3, 12000e3, L_A))           # y < 0 at -4 pi: the bound must move
# where y = 0 (bisection on y; the curve starts there)
_a, _b = -4 * np.pi, 0.0
for _ in range(80):
    _m = (_a + _b) / 2
    _a, _b = (_m, _b) if lam_y(_m, 7000e3, 12000e3, L_A) < 0 else (_a, _m)
Z_Y0 = _b
ZMAX_PLOT = 12.0
ZS = np.linspace(Z_Y0 + 1e-9, ZMAX_PLOT, 400)
TOFS = np.array([lam_tof(z, 7000e3, 12000e3, L_A) for z in ZS]) / 60
assert np.all(np.isfinite(TOFS)) and np.all(np.diff(TOFS) > 0)   # the curve only rises
assert TOFS[0] < 0.5 and 130 < TOFS[-1] < 145
T_ZERO = lam_tof(1e-9, 7000e3, 12000e3, L_A) / 60                 # parabola
assert 20 < T_ZERO < 30                                           # 20 min is left of z = 0
DT_EX = 45 * 60.0
BIS_LO, BIS_UP = -4.0, 12.0                                       # the demo bracket (on the plot)
assert lam_tof(BIS_LO, 7000e3, 12000e3, L_A) < DT_EX < lam_tof(BIS_UP, 7000e3, 12000e3, L_A)
B_V1, B_V2, B_D = lambert(L_R1, L_R2, DT_EX, lo=BIS_LO, up=BIS_UP)
B_HIST = B_D["hist"]
N_BIS = len(B_HIST)
assert 28 <= N_BIS <= 34
Z_EX = B_D["z"]
assert f"{Z_EX:.2f}" == "3.37" and Z_EX > 0
B_END, _, _ = kepler(L_R1, B_V1, DT_EX)
MISS = np.linalg.norm(B_END - L_R2)
assert MISS < 0.01                                                 # below a centimetre
# the full-bracket solution (Algorithm 58 start) gives the same answer
_v1f, _, _df = lambert(L_R1, L_R2, DT_EX)
assert np.linalg.norm(_v1f - B_V1) < 1e-3 and abs(_df["z"] - Z_EX) < 1e-6

# ---- chapter 5: one porkchop cell (circular 7000 km -> circular 12000 km, 45 min) --------------------
VC1 = np.sqrt(MU / 7000e3) * np.array([0.0, 1.0, 0.0])
VT2 = np.sqrt(MU / 12000e3) * u2(200)                             # circular, prograde, at 110 deg
assert abs(VT2 @ L_R2) / (12000e3 * np.linalg.norm(VT2)) < 1e-12 and np.cross(L_R2, VT2)[2] > 0
DV1 = np.linalg.norm(B_V1 - VC1)
DV2 = np.linalg.norm(VT2 - B_V2)
DVT = DV1 + DV2
assert f"{DV1 / 1e3:.2f}" == "1.50" and f"{DV2 / 1e3:.2f}" == "1.56" and f"{DVT / 1e3:.2f}" == "3.07"
# C3 example: Mars 2018, best short-way departure C3 7.7 km^2/s^2 (Vallado p. 956)
C3_MARS = 7.7
VINF = np.sqrt(C3_MARS)
assert f"{VINF:.1f}" == "2.8"

# ---- intro: a heliocentric sketch (mu = 1, AU, TU), Earth at 1 AU, Mars at 1.524 AU ---------------------


def _helio():
    """The same solver at a scaled geometry: only t sqrt(mu / L^3) matters for the shape (sketch)."""
    L = 1.0e7
    R1, R2 = L * np.array([1.0, 0.0, 0.0]), 1.524 * L * u2(150)
    dt = 3.6 * np.sqrt(L ** 3 / MU)
    v1, _, d = lambert(R1, R2, dt)
    assert d["z"] > 0
    return path(R1, v1, dt, 120) / L, R2 / L


HELIO, HELIO_R2 = _helio()
assert np.linalg.norm(HELIO[-1] - HELIO_R2) < 1e-6


# ----------------------------------------------------------------------------
# drawing helpers (as in M04/M05)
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


class Lecture(LectureScene):
    lecture_id = "m08.L2"
    title = "Universal variables and Lambert's problem"

    # -- checks (as in M01-M05) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M05) -----------------------------------------------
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
        self.ch_universal()
        self.ch_fg()
        self.ch_lambert()
        self.ch_solve()
        self.ch_porkchop()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def plot_frame(self, x0, x1, y0, y1, xlab, ylab, xticks=(), yticks=()):
        """Axes in a box [x0, x1] x [y0, y1] (scene units) with tick labels; returns (group, P)."""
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

    def stumpff_plot(self, x0=-5.9, x1=-0.9, y0=-2.3, y1=1.6, z0=-15.0, z1=30.0, vmax=1.6, ticks=True):
        def P(z, v):
            return np.array([x0 + (x1 - x0) * (z - z0) / (z1 - z0), y0 + (y1 - y0) * v / vmax, 0])
        zs = np.linspace(z0, z1, 361)
        cC = polyline([P(z, stC(z)) for z in zs], CC, 7)
        cS = polyline([P(z, stS(z)) for z in zs], SC, 7)
        neg = ok(Rectangle(width=P(0, 0)[0] - x0, height=y1 - y0, stroke_width=0, fill_color=HYC, fill_opacity=0.14)
                 .move_to([(x0 + P(0, 0)[0]) / 2, (y0 + y1) / 2, 0]))
        pos = ok(Rectangle(width=x1 - P(0, 0)[0], height=y1 - y0, stroke_width=0, fill_color=EC, fill_opacity=0.10)
                 .move_to([(x1 + P(0, 0)[0]) / 2, (y0 + y1) / 2, 0]))
        xt = [(P(0, 0)[0], "0"), (P(-10, 0)[0], "-10"), (P(20, 0)[0], "20")] if ticks else []
        fr = self.plot_frame(x0, x1, y0, y1, MathTex("z", font_size=MS, color=GREY_B), None, xticks=xt)
        lC = MathTex("C", font_size=MS, color=CC).move_to(P(-12.5, stC(-12.5)) + np.array([0.5, 0.25, 0]))
        lS = MathTex("S", font_size=MS, color=SC).move_to(P(-12.5, stS(-12.5)) + np.array([0.0, 0.42, 0]))
        return VGroup(neg, pos), fr, cC, cS, lC, lS, P

    def tof_plot(self, x0=-5.5, x1=1.2, y0=-2.3, y1=1.9, tmax=150.0):
        z0, z1 = Z_Y0 - 2.5, ZMAX_PLOT

        def P(z, t):
            return np.array([x0 + (x1 - x0) * (z - z0) / (z1 - z0), y0 + (y1 - y0) * t / tmax, 0])
        neg = [P(z, t) for z, t in zip(ZS, TOFS) if z <= 0]
        pos = [P(z, t) for z, t in zip(ZS, TOFS) if z >= 0]
        neg.append(P(0, T_ZERO))
        pos.insert(0, P(0, T_ZERO))
        cneg = polyline(neg, HYC, 7)
        cpos = polyline(pos, EC, 7)
        zero = dashed(P(0, 0), P(0, tmax), PC)
        fr = self.plot_frame(x0, x1, y0, y1, MathTex("z", font_size=MS, color=GREY_B),
                             Text("flight time (min)", font_size=TS, color=GREY_B),
                             yticks=[(P(0, 50)[1], "50"), (P(0, 100)[1], "100")])
        return fr, cneg, cpos, zero, P

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 8 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # heliocentric sketch: Sun, Earth and Mars orbits, a transfer arc
        c = np.array([-2.7, -0.45, 0])
        s = 1.5
        sun = ok(Circle(radius=0.22, color=YELLOW, stroke_width=4, fill_color=YELLOW, fill_opacity=1).move_to(c))
        o_e = ok(Circle(radius=s, color=VC, stroke_width=4).move_to(c))
        o_m = ok(Circle(radius=1.524 * s, color=RED, stroke_width=4).move_to(c))
        arc = polyline([c + s * np.array([p[0], p[1], 0]) for p in HELIO], TC, 7)
        pe = Dot(c + s * RIGHT, radius=0.12, color=VC)
        pm = Dot(c + s * np.array([HELIO_R2[0], HELIO_R2[1], 0]), radius=0.12, color=RED)
        le = Text("Earth", font_size=TS, color=VC).move_to(c + np.array([0.66, -0.45, 0]))
        lm = Text("Mars", font_size=TS, color=RED).next_to(pm, UL, buff=0.08)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.6, 2.4, 0])
        self.req(in_box([c + 1.524 * s * dirv(a) for a in range(0, 360, 10)], LBOX), 1)
        cap = VGroup(Text("Earth to Mars, 2018", font_size=TX, color=WHITE),
                     Text("best short-way transfer:", font_size=TS, color=GREY_B),
                     MathTex(r"C_3 \approx 7.7\ \mathrm{km^2/s^2}", font_size=MS, color=TC),
                     Text("one point on the map", font_size=TS, color=GREY_B),
                     Text("= one transfer orbit", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.28)
        self.fitw(cap, RW - 0.4)
        cap.move_to([RX, 0.0, 0])
        txt = ("Welcome to Module eight, lesson two. Picture the twenty eighteen launch window to Mars. Planners "
               "map every pair of departure and arrival dates. Each point on that map is a new transfer orbit. "
               "The best short way transfer needed a C three of about seven point seven.")
        with self.S(txt, cite="Vallado §12.3, pp. 954–956") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(sun), FadeIn(o_e), FadeIn(o_m), FadeIn(sk), FadeIn(pe), FadeIn(le),
                      FadeIn(cap[0]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(arc), FadeIn(pm), FadeIn(lm), FadeIn(cap[3]), FadeIn(cap[4]), run_time=1.8)
            self.at(t, T[4][0])
            self.play(FadeIn(cap[1]), FadeIn(cap[2]), run_time=1.0)

        q = VGroup(MathTex(r"\mathbf r_1,\ \mathbf r_2,\ \Delta t", font_size=MT, color=WHITE),
                   MathTex(r"\Downarrow", font_size=MT, color=GREY_B),
                   Text("which orbit?", font_size=TX, color=TC)).arrange(DOWN, buff=0.3)
        q.move_to([RX, 0.0, 0])
        txt = ("Each of those orbits answers one question. Here are two positions and a flight time. Which orbit "
               "connects them? That is Lambert's problem, and today you solve it.")
        with self.S(txt, cite="Vallado §12.3, p. 954; §7.6, p. 467") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(q[0])], keep=[sun, o_e, o_m, sk, pe, le, pm, lm, arc], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(q[1]), FadeIn(q[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(arc, color=TC, scale_factor=1.04), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module eight, lesson two. Lesson one gave you burns and transfers between circles. Today you "
               "connect any two points in a given time. Lesson three then uses f and g again, to find orbits from "
               "observations.")
        with self.S(txt, cite="Vallado §7.6, p. 467") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M08 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("First, a short look back. The rocket equation turns delta v into propellant, through a logarithm. "
               "The Hohmann transfer is the cheapest two burn path between two circles, and it always takes half "
               "an ellipse. And a plane change is cheapest where the speed is low.")
        with self.S(txt, cite="Vallado §6.7.1, p. 373; §6.3.1, p. 323, Fig. 6-4, Eq. (6-3); §6.4.2, p. 343, "
                              "Eq. (6-19)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · propagate any orbit with one universal variable", font_size=TX),
            Text("2 · solve Lambert's problem, short way or long way", font_size=TX),
            Text("3 · read a porkchop grid of delta-v", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, propagate any orbit with one universal variable. Second, "
               "solve Lambert's problem, the short way or the long way. Third, read a porkchop grid of delta v.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One equation for every orbit", "Propagate with f and g", "Lambert: two points and a time",
                        "Solve for z", "The porkchop grid", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: rocket equation (log curve of delta-v over the mass ratio)
        m = mid(0)
        o = m + np.array([-1.5, -1.2, 0])
        xs = np.linspace(1.0, 8.0, 80)
        curve = polyline([o + np.array([(x - 1) / 7 * 3.0, np.log(x) / np.log(8) * 2.3, 0]) for x in xs], TC, 6)
        ax = VGroup(ok(Line(o, o + 3.2 * RIGHT, color=GREY_B, stroke_width=4)),
                    ok(Line(o, o + 2.5 * UP, color=GREY_B, stroke_width=4)))
        out.append(VGroup(ax, curve, cap(0, MathTex(r"\Delta v = I_{sp}\,g_0 \ln\frac{m_0}{m_f}", font_size=MS))))
        # 2: Hohmann
        m = mid(1)
        F = m + np.array([0.45, 0, 0])
        r1, r2 = 0.6, 1.35
        at, e = (r1 + r2) / 2, (r2 - r1) / (r1 + r2)
        half = [F + at * (1 - e * e) / (1 + e * np.cos(u)) * np.array([np.cos(u), np.sin(u), 0])
                for u in np.linspace(0, np.pi, 80)]
        g = VGroup(earth_disc(F, 0.22), ok(Circle(radius=r1, color=GREY_B, stroke_width=4).move_to(F)),
                   ok(Circle(radius=r2, color=GREY_B, stroke_width=4).move_to(F)), polyline(half, TC, 6))
        out.append(VGroup(g, cap(1, Text("half an ellipse", font_size=TS))))
        # 3: plane change: velocity triangle at low and high speed
        m = mid(2)
        p = m + np.array([-1.2, -0.9, 0])
        g = VGroup(ok(arrow2(p, p + 2.4 * dirv(15), VC, 6, 0.2)), ok(arrow2(p, p + 2.4 * dirv(45), VC, 6, 0.2)),
                   ok(arrow2(p + 2.4 * dirv(15), p + 2.4 * dirv(45), RED, 6, 0.2)),
                   ok(arrow2(p + 0.3 * UP, p + 0.3 * UP + 1.0 * dirv(70), VC, 6, 0.18)))
        out.append(VGroup(g, cap(2, MathTex(r"2v\sin\frac{\Delta i}{2}", font_size=MS))))
        return out

    # ==================================================================
    # 1 · One equation for every orbit
    # ==================================================================
    def ch_universal(self):
        hd = self.heading("1 · One equation for every orbit")
        c = np.array([-1.45, -1.5, 0])
        s = 1.55e-7
        box = (CX0 + 0.1, -0.2, CY0 + 0.1, 2.55)

        def stop(r):
            p = c + s * np.array([r[0], r[1], 0])
            return not in_box(p, box, 0.0)
        paths = []
        for v, col, tend in ((SPEEDS[0], EC, T_ELL), (SPEEDS[1], PC, 4 * 3600.0), (SPEEDS[2], HYC, 4 * 3600.0)):
            pts = path(R0, np.array([0.0, v, 0.0]), tend, 400, stop=stop)
            paths.append(polyline(to_scene(pts, c, s), col, 7))
            self.req(len(pts) > 20, 2)
        self.req(in_box(to_scene(path(R0, np.array([0.0, SPEEDS[0], 0.0]), T_ELL, 300), c, s), box), 3)
        earth = earth_disc(c, R_E * s)
        start = Dot(c + s * np.array([R0[0], 0, 0]), radius=0.1, color=WHITE)
        lab0 = MathTex(r"\mathbf r_0", font_size=MS, color=RC).next_to(start, DR, buff=0.1)
        rows = VGroup(Text("ellipse · solve for E", font_size=TS, color=EC),
                      Text("parabola · solve for B", font_size=TS, color=PC),
                      Text("hyperbola · solve for H", font_size=TS, color=HYC)).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(rows, RW - 0.4)
        rows.move_to([RX, 0.6, 0])
        three = Text("three separate solvers", font_size=TS, color=GREY_B).move_to([RX, -1.3, 0])
        txt = ("In Module three, you solved Kepler's equation for the ellipse and the hyperbola. Those were two "
               "different equations. A parabola needs a third one. Three orbit types, three separate solvers.")
        with self.S(txt, cite="Vallado §2.2.5, pp. 65, 69, 71 (Algorithms 2–4)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(start), FadeIn(lab0)], rt=1.0)
            self.play(Create(paths[0]), FadeIn(rows[0]), run_time=1.5)
            self.play(Create(paths[2]), FadeIn(rows[2]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(paths[1]), FadeIn(rows[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(three), run_time=0.8)

        al = MathTex(r"\alpha = \frac{1}{a} = \frac{2}{r_0} - \frac{v_0^2}{\mu}", font_size=MT)
        self.fitw(al, RW - 0.3)
        al.move_to([RX, 1.7, 0])
        sg = VGroup(MathTex(r"\alpha > 0", r"\ \ \text{ellipse}", font_size=MS, color=EC),
                    MathTex(r"\alpha = 0", r"\ \ \text{parabola}", font_size=MS, color=PC),
                    MathTex(r"\alpha < 0", r"\ \ \text{hyperbola}", font_size=MS, color=HYC)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, -0.5, 0])
        one = Text("one equation for all three", font_size=TS, color=WHITE).move_to([RX, -2.4, 0])
        self.req(sg.get_top()[1] < al.get_bottom()[1] - 0.2, 4)
        txt = ("The universal variable, chi, removes that split. One equation now covers all three. Whether one "
               "number is positive or negative tells you the type. It is alpha, one over the semi-major axis, and you get it from "
               "the starting radius and speed.")
        with self.S(txt, cite="Vallado §2.2.4, p. 58; §2.3, pp. 92–93 (Algorithm 8)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(one)], keep=[hd, earth, start, lab0] + paths, rt=1.0)
            self.at(t, T[2][0])
            self.play(Write(al), run_time=1.6)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[FadeIn(r) for r in sg], lag_ratio=0.4), run_time=1.8)

        # the Stumpff functions
        regions, fr, cC, cS, lC, lS, P = self.stumpff_plot()
        defs = VGroup(MathTex(r"C(z) = \frac{1-\cos\sqrt z}{z}", font_size=MS, color=CC),
                      MathTex(r"S(z) = \frac{\sqrt z-\sin\sqrt z}{\sqrt{z^3}}", font_size=MS, color=SC),
                      Text("z < 0: cosh and sinh", font_size=TS, color=HYC),
                      MathTex(r"z = \alpha\chi^2", font_size=MS)).arrange(DOWN, buff=0.38)
        self.fitw(defs, RW - 0.4)
        defs.move_to([RX, 0.1, 0])
        txt = ("The equation needs two helper functions, C and S, the Stumpff functions. For positive z, they use "
               "the cosine and sine of root z. For negative z, they switch to the hyperbolic versions. And z is "
               "alpha times the square of that variable.")
        with self.S(txt, cite="Vallado §2.2.4, p. 62, Eq. (2-49)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(regions), FadeIn(fr)], keep=[hd], rt=1.0)
            self.play(Create(cC), FadeIn(lC), Create(cS), FadeIn(lS), run_time=1.8)
            self.at(t, T[1][0])
            self.play(FadeIn(defs[0]), FadeIn(defs[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(defs[2]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(defs[3]), run_time=0.8)

        d1 = Dot(P(0, 0.5), radius=0.11, color=PC)
        d2 = Dot(P(0, 1 / 6), radius=0.11, color=PC)
        v1 = MathTex(r"C(0) = \tfrac12,\ \ S(0) = \tfrac16", font_size=MS, color=PC).move_to([RX, -2.55, 0])
        self.req(v1.get_top()[1] < defs.get_bottom()[1] - 0.15, 24)
        v2 = VGroup()
        txt = ("Look at z equals zero. Both curves pass straight through it, with no jump. There, C is one half, and "
               "S is one sixth. So the same code serves the ellipse, the parabola and the hyperbola.")
        with self.S(txt, cite="Vallado §2.2.4, p. 63 (Algorithm 1)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(d1), FadeIn(d2), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(v1), FadeIn(v2), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Indicate(regions, scale_factor=1.0, color=WHITE), run_time=1.5)

        qq = VGroup(Text("near z = 0:", font_size=TS, color=GREY_B),
                    MathTex(r"1-\cos\sqrt z\ \ \ \text{with}\ \ z = 10^{-12}", font_size=MS),
                    MathTex(r"C = \ ?", font_size=MT, color=PC)).arrange(DOWN, buff=0.4)
        self.fitw(qq, RW - 0.4)
        qq.move_to([RX, 0.2, 0])
        with self.S("Here is the trap. Near zero, the formula takes one minus the cosine of a tiny angle. What does "
                    "a computer give you?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd, regions, fr, cC, cS, lC, lS, d1, d2, v1, v2], rt=0.8)
        self.wait(PAUSE)

        ans = VGroup(MathTex(r"\text{closed form: }\ " + f"{C_NAIVE:.6f}", font_size=MS, color=HYC),
                     MathTex(r"\text{true: }\ " + f"{C_TRUE:.12f}", font_size=MS, color=EC),
                     Text("two nearly equal numbers,", font_size=TS, color=GREY_B),
                     Text("subtracted: digits lost", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(ans, RW - 0.4)
        ans.move_to([RX, 0.0, 0])
        txt = ("Let's compute it, for z equal to ten to the minus twelve. The closed form already goes wrong "
               "in the fifth digit. The true value is one half, to twelve digits. Two nearly equal numbers were subtracted, "
               "and the digits were lost.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ans[0])], keep=[hd, regions, fr, cC, cS, lC, lS, d1, d2, v1, v2], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(ans[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(ans[2]), FadeIn(ans[3]), run_time=0.8)

        rule = VGroup(Text("near z = 0: use a series", font_size=TX, color=PC),
                      Text("its terms: derivation D3", font_size=TS, color=GREY_B),
                      MathTex(r"\text{check: rel. error} < 10^{-12}", font_size=MS, color=GREY_B)
                      ).arrange(DOWN, buff=0.4)
        self.fitw(rule, RW - 0.4)
        rule.move_to([RX, 0.0, 0])
        with self.S("Near zero, switch to a series. Its terms are your derivation, D three. The lesson check wants a "
                    "relative error below ten to the minus twelve, everywhere.",
                    cite="Vallado §2.2.4, p. 63 (Algorithm 1); lesson m08 L2", tone="key") as t:
            self.swap([FadeIn(rule)], keep=[hd, regions, fr, cC, cS, lC, lS, d1, d2, v1, v2], rt=0.8)
            self.play(Circumscribe(rule[0], color=PC, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 2 · Propagate with f and g
    # ==================================================================
    def ch_fg(self):
        hd = self.heading("2 · Propagate with f and g")
        eq = MathTex(r"\sqrt\mu\,\Delta t = \frac{r_0 v_{r0}}{\sqrt\mu}\chi^2 C(z) + (1-\alpha r_0)\chi^3 S(z) + r_0\chi",
                     font_size=MS)
        self.fitw(eq, CX1 - CX0 - 0.4)
        eq.move_to([0, 2.2, 0])
        # the time curve of the example (dt in minutes over chi)
        r0n, vr0 = 7000e3, K_R0 @ K_V0 / 7000e3
        cmax = 6500.0
        chis = np.linspace(0, cmax, 300)
        tts = np.array([(kepler_F(x, r0n, vr0, K_ALPHA, 0) / SMU) / 60 for x in chis])
        self.req(np.all(np.diff(tts) > 0), 5)
        tmax = 60.0
        self.req(tts[-1] < tmax, 6)
        x0, x1, y0, y1 = -5.6, -0.6, -2.5, 0.8

        def P(chi, tm):
            return np.array([x0 + (x1 - x0) * chi / cmax, y0 + (y1 - y0) * tm / tmax, 0])
        curve = polyline([P(x, tt) for x, tt in zip(chis, tts)], WHITE, 7)
        fr = self.plot_frame(x0, x1, y0, y1, MathTex(r"\chi", font_size=MS, color=GREY_B), None,
                             yticks=[(P(0, 40)[1], "40")])
        tl = Text("time (min)", font_size=TS, color=GREY_B).move_to([x0 + 1.3, y1 + 0.45, 0])
        target = dashed(P(0, 40), P(cmax, 40), PC)
        known = VGroup(MathTex(r"\text{known: }\ \mathbf r_0,\ \mathbf v_0,\ \Delta t", font_size=MS),
                       MathTex(r"\text{find: }\ \chi", font_size=MS, color=PC)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(known, RW - 0.4)
        known.move_to([RX, 0.3, 0])
        txt = ("Now propagate. You know the start, r zero and v zero, and a time step. The universal Kepler equation "
               "links that time to the universal variable.")
        with self.S(txt, cite="Vallado §2.2.4, p. 62, Eq. (2-50); lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(known[0])], rt=0.8)
            self.at(t, T[2][0])
            self.play(Write(eq), FadeIn(known[1]), run_time=1.8)

        # Newton steps (the first two are visible on the plot)
        c0, c1, c2 = K_HIST[0], K_HIST[1], K_HIST[2]

        def tm(c):
            return kepler_F(c, r0n, vr0, K_ALPHA, 0) / SMU / 60
        steps = VGroup()
        for a, b in ((c0, c1), (c1, c2)):
            steps.add(dashed(P(a, 0), P(a, tm(a)), GREY_B))
            steps.add(ok(Line(P(a, tm(a)), P(b, 40), color=PC, stroke_width=5)))
        g0 = MathTex(r"\chi_0 = \sqrt\mu\,\alpha\,\Delta t", font_size=MS, color=PC)
        slope = MathTex(r"\text{slope} = r/\sqrt\mu", font_size=MS, color=WHITE)
        side = VGroup(g0, slope).arrange(DOWN, buff=0.45)
        self.fitw(side, RW - 0.4)
        side.move_to([RX, 0.0, 0])
        txt = ("You solve it with Newton's method. The slope of this curve is the radius divided by root mu. For an ellipse, "
               "Newton starts from root mu, times alpha, times the time step.")
        with self.S(txt, cite="Vallado §2.3, pp. 93–94 (Algorithm 8)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), FadeIn(tl), Create(curve), FadeIn(target)], keep=[hd, eq], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(slope), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(g0), Create(steps[0]), Create(steps[1]), run_time=1.5)
            self.play(Create(steps[2]), Create(steps[3]), run_time=1.0)

        its = VGroup(*[MathTex(rf"\chi_{k} = {K_NEWTON[k]}", font_size=MS, color=PC if k == 3 else WHITE)
                       for k in range(4)]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        unit = MathTex(r"\chi\ \text{in}\ \sqrt{\mathrm m}", font_size=MS, color=GREY_B)
        col = VGroup(its, unit).arrange(DOWN, buff=0.4)
        col.move_to([RX, -0.3, 0])
        txt = ("Let's run it, for a forty minute step on this ellipse. Newton starts near four thousand five "
               "hundred. After three steps, the variable stops changing in the third decimal.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(its[0]), FadeIn(unit)], keep=[hd, eq, fr, tl, curve, target, steps], rt=0.8)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(x) for x in its[1:]], lag_ratio=0.5), run_time=1.8)

        # f and g: the new position as a mix of the old state
        cE = np.array([-3.6, -2.2, 0])
        sc = 3.7e-7
        arc_pts = path(K_R0, K_V0, K_DT, 160)
        arc = polyline(to_scene(arc_pts, cE, sc), GREY_B, 5)
        pR0 = cE + sc * np.array([K_R0[0], 0, 0])
        pFR0 = cE + sc * np.array([K_F * K_R0[0], 0, 0])
        pR = cE + sc * np.array([K_R[0], K_R[1], 0])
        self.req(in_box(np.array([pR0, pFR0, pR, cE]), LBOX) and in_box(to_scene(arc_pts, cE, sc), LBOX), 7)
        self.req(np.allclose(pFR0 + sc * K_G * np.array([K_V0[0], K_V0[1], 0]), pR), 8)
        earth = earth_disc(cE, 0.22)
        small = Text("Earth drawn small", font_size=TS, color=GREY_B).move_to([RX, -2.7, 0])
        a_r0 = ok(arrow2(cE, pR0, RC, 7, 0.24))
        a_v0 = ok(arrow2(pR0 + 0.25 * RIGHT, pR0 + 0.25 * RIGHT + 1.4 * K_V0 / np.linalg.norm(K_V0), VC, 7, 0.24))
        a_fr0 = ok(arrow2(cE, pFR0, RC, 6, 0.22, opacity=0.6))
        a_gv0 = ok(arrow2(pFR0, pR, VC, 6, 0.24))
        a_r = ok(arrow2(cE, pR, TC, 8, 0.28))
        l_r0 = MathTex(r"\mathbf r_0", font_size=MS, color=RC).next_to(pR0, DOWN, buff=0.15)
        l_v0 = MathTex(r"\mathbf v_0", font_size=MS, color=VC).next_to(a_v0.get_end(), RIGHT, buff=0.12)
        l_fr0 = MathTex(r"f\,\mathbf r_0", font_size=MS, color=RC).next_to(pFR0, DOWN, buff=0.15)
        l_gv0 = MathTex(r"g\,\mathbf v_0", font_size=MS, color=VC).move_to((pFR0 + pR) / 2 + np.array([-0.6, 0.0, 0]))
        l_r = MathTex(r"\mathbf r", font_size=MS, color=TC).move_to((cE + pR) / 2 + np.array([0.45, 0.0, 0]))
        self.req(l_fr0.get_left()[0] > CX0 and l_gv0.get_left()[0] > CX0, 9)
        fg = VGroup(MathTex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", font_size=MT, color=TC),
                    MathTex(r"f = 1-\frac{\chi^2}{r_0}C", font_size=MS),
                    MathTex(r"g = \Delta t-\frac{\chi^3}{\sqrt\mu}S", font_size=MS),
                    MathTex(r"\mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0", font_size=MS, color=GREY_B))
        VGroup(fg[1], fg[2]).arrange(RIGHT, buff=0.3)
        VGroup(fg[0], VGroup(fg[1], fg[2]), fg[3]).arrange(DOWN, buff=0.4)
        self.fitw(fg, RW - 0.15)
        fg.move_to([RX, 0.9, 0])
        txt = ("Then f and g build the new position from the old state. The new r is f times r zero, plus g times v "
               "zero. The velocity works the same way, with f dot and g dot.")
        with self.S(txt, cite="Vallado §2.3, p. 94 (Algorithm 8), Eq. (2-68); lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(small), Create(arc), GrowArrow(a_r0), FadeIn(l_r0), GrowArrow(a_v0),
                       FadeIn(l_v0)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(fg[0]), GrowArrow(a_fr0), FadeIn(l_fr0), run_time=1.0)
            self.play(GrowArrow(a_gv0), FadeIn(l_gv0), run_time=1.0)
            self.play(GrowArrow(a_r), FadeIn(l_r), FadeIn(fg[1]), FadeIn(fg[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fg[3]), run_time=0.8)

        nums = VGroup(MathTex(rf"f = {K_F:.2f}", font_size=MS, color=RC),
                      MathTex(rf"g = {K_G:,.0f}".replace(",", r"\,") + r"\ \mathrm s", font_size=MS, color=VC)
                      ).arrange(RIGHT, buff=0.7)
        nums.move_to([RX, -1.85, 0])
        self.req(nums.get_top()[1] < fg.get_bottom()[1] - 0.1 and nums.get_bottom()[1] > small.get_top()[1] + 0.1, 10)
        txt = ("In plain words, the new position is a mix of where you were, and where you were heading. Here, f is "
               "about minus one half, so that part points backward.")
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(VGroup(a_fr0, a_gv0), color=WHITE, scale_factor=1.03), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(nums), run_time=0.8)
            self.play(Indicate(a_fr0, color=WHITE, scale_factor=1.1), run_time=1.2)

        pic = [hd, earth, small, arc, a_r0, l_r0, a_v0, l_v0, a_fr0, l_fr0, a_gv0, l_gv0, a_r, l_r]
        qq = MathTex(r"\Delta t = 0:\ \ f = \ ?\ \ \ g = \ ?", font_size=MT, color=PC)
        self.fitw(qq, RW - 0.4)
        qq.move_to([RX, 0.6, 0])
        with self.S("Time for a quick check. You propagate for zero seconds. What are f and g?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=pic, rt=0.8)
        self.wait(QPAUSE)

        aa = MathTex(r"\Delta t = 0:\ \ f = 1,\ \ g = 0", font_size=MT, color=EC)
        self.fitw(aa, RW - 0.4)
        aa.move_to(qq)
        wr = VGroup(MathTex(r"f\dot g - \dot f g = 1", font_size=MT, color=WHITE),
                    MathTex(r"\text{this step: }\ " + f"{K_WRONSK:.9f}", font_size=MS, color=GREY_B)
                    ).arrange(DOWN, buff=0.35)
        self.fitw(wr, RW - 0.4)
        wr.move_to([RX, -1.4, 0])
        txt = "The coefficient f equals one, and g equals zero. The mix returns r zero itself."
        with self.S(txt, cite="lesson m08 L2 (f, g with chi = 0)") as t:
            self.swap([ReplacementTransform(qq, aa)], keep=pic + [qq], rt=1.0)
            self.play(FadeOut(a_fr0), FadeOut(l_fr0), FadeOut(a_gv0), FadeOut(l_gv0), FadeOut(a_r), FadeOut(l_r),
                      Indicate(a_r0, color=TC, scale_factor=1.08), run_time=1.5)
        with self.S("Here is one more check, for every step. The value of f times g dot, minus f dot times g, is "
                    "always one. This follows from the constant angular momentum.", cite="Vallado §2.3.1, pp. 83–84, Eq. (2-63)",
                    tone="key") as t:
            self.play(FadeIn(a_fr0), FadeIn(l_fr0), FadeIn(a_gv0), FadeIn(l_gv0), FadeIn(a_r), FadeIn(l_r),
                      FadeIn(wr), run_time=1.2)
            self.play(Circumscribe(wr[0], color=WHITE, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 3 · Lambert: two points and a time
    # ==================================================================
    def lam_pic(self, c, s):
        earth = VGroup(earth_disc(c, 0.2),
                       Text("Earth drawn small", font_size=TS, color=GREY_B).move_to([c[0] - 0.3, CY0 + 0.3, 0]))
        p1 = c + s * np.array([L_R1[0], L_R1[1], 0])
        p2 = c + s * np.array([L_R2[0], L_R2[1], 0])
        a1 = ok(arrow2(c, p1, RC, 7, 0.24))
        a2 = ok(arrow2(c, p2, RC, 7, 0.24))
        l1 = MathTex(r"\mathbf r_1", font_size=MS, color=RC).next_to(p1, DOWN, buff=0.15)
        l2 = MathTex(r"\mathbf r_2", font_size=MS, color=RC).next_to(p2, LEFT, buff=0.15)
        return earth, a1, a2, l1, l2, p1, p2

    def ch_lambert(self):
        hd = self.heading("3 · Lambert: two points and a time")
        c = np.array([-3.0, -1.95, 0])
        s = 2.6e-7
        earth, a1, a2, l1, l2, p1, p2 = self.lam_pic(c, s)
        arcs = {}
        for T in FAMILY:
            pts = to_scene(FAM[T][2], c, s)
            self.req(in_box(pts, LBOX), 11)
            arcs[T] = polyline(pts, HYC if FAM[T][1] < 0 else EC, 6)
        prob = VGroup(MathTex(r"\text{given: }\ \mathbf r_1,\ \mathbf r_2,\ \Delta t", font_size=MS),
                      MathTex(r"\text{find: }\ \mathbf v_1,\ \mathbf v_2", font_size=MS, color=TC)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        uses = VGroup(Text("orbit determination,", font_size=TS, color=GREY_B),
                      Text("intercept, rendezvous", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2)
        self.fitw(prob, RW - 0.4)
        self.fitw(uses, RW - 0.2)
        prob.move_to([RX, 1.8, 0])
        uses.move_to([RX, 0.5, 0])
        txt = ("Now turn the problem around. You know two positions, r one and r two, and the flight time between "
               "them. You want the orbit. That is Lambert's problem. You meet it in orbit determination, intercept "
               "and rendezvous.")
        with self.S(txt, cite="Vallado §7.6, p. 467; §7.1, p. 425") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), GrowArrow(a1), FadeIn(l1), GrowArrow(a2), FadeIn(l2)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(prob), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(uses), run_time=0.8)

        q = Text("flight time  →  orbit ?", font_size=TX, color=PC).move_to([RX, -1.6, 0])
        with self.S("Before I show it. How does the flight time change the orbit?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, earth, a1, a2, l1, l2, prob, uses], rt=0.8)
        self.wait(PAUSE)

        leg = VGroup(Text("25 min · hyperbola", font_size=TS, color=HYC),
                     Text("30, 45, 70, 120 min", font_size=TS, color=EC),
                     Text("ellipses", font_size=TS, color=EC)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to([RX, -1.35, 0])
        cm = Text("computed", font_size=TS, color=GREY_B).move_to([RX, -2.7, 0])
        txt = ("Let's compute five of them. A short flight needs a fast and flat path. The twenty five minute "
               "path is a hyperbola, in red. Longer flights swing higher, on ellipses, in green.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cm)], keep=[hd, earth, a1, a2, l1, l2, prob, uses], rt=0.8)
            self.at(t, T[1][0])
            self.play(Create(arcs[25]), FadeIn(leg[0]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[Create(arcs[T_]) for T_ in FAMILY[1:]], lag_ratio=0.5), FadeIn(leg[1]),
                      FadeIn(leg[2]), run_time=2.4)

        me = VGroup(Text("smallest a:", font_size=TS, color=WHITE),
                    Text("minimum-energy transfer", font_size=TS, color=PC),
                    Text("its size: derivation D2", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.25)
        self.fitw(me, RW - 0.15)
        me.move_to([RX, 1.2, 0])
        txt = ("Among all ellipses through these two points, one has the smallest semi-major axis. That is the minimum energy transfer. "
               "Its size is your derivation, D two.")
        with self.S(txt, cite="Vallado §7.6.1, pp. 470, 472–473") as t:
            self.swap([FadeIn(me)], keep=[hd, earth, a1, a2, l1, l2, leg, cm] + list(arcs.values()), rt=0.8)

        # short way / long way: two large panels on the left, the angle rule in the right column
        ss = 1.45e-7
        rule = VGroup(MathTex(r"\cos\Delta\theta = \frac{\mathbf r_1\cdot\mathbf r_2}{r_1 r_2}", font_size=MS),
                      MathTex(r"\Rightarrow\ 0 \le \Delta\theta \le 180^\circ", font_size=MS),
                      MathTex(r"(\mathbf r_1\times\mathbf r_2)_z \gtrless 0\,?", font_size=MS, color=PC),
                      Text("compare with the", font_size=TS, color=PC),
                      Text("sense of motion", font_size=TS, color=PC)).arrange(DOWN, buff=0.25)
        self.fitw(rule, 3.9)
        rule.move_to([4.6, -0.2, 0])
        pics, labs = VGroup(), VGroup()
        for pts, col, lab in ((FAM[45][2], EC, r"\text{short: } \Delta\theta = 110^\circ"),
                              (LONG_PATH, TC, r"\text{long: } \Delta\theta = 250^\circ")):
            cc = ORIGIN
            sp = to_scene(pts, cc, ss)
            q1 = cc + ss * np.array([L_R1[0], L_R1[1], 0])
            q2 = cc + ss * np.array([L_R2[0], L_R2[1], 0])
            k = len(pts) // 2
            pa, pb = sp[k], sp[k + 3]
            pics.add(VGroup(earth_disc(cc, 0.12), ok(arrow2(cc, q1, RC, 6, 0.2)), ok(arrow2(cc, q2, RC, 6, 0.2)),
                            VGroup(polyline(sp, col, 7),
                                   ok(arrow2(pa, pa + 0.3 * (pb - pa) / np.linalg.norm(pb - pa), WHITE, 6, 0.2)))))
            labs.add(MathTex(lab, font_size=MS, color=col))
        pics.arrange(RIGHT, buff=1.3, aligned_edge=DOWN)
        room_h = (CY1 - 0.05) - (CY0 + 0.15) - labs[0].height - 0.3
        room_h -= 0.45
        k_ = min(room_h / pics.height, 7.6 / pics.width)
        pics.scale(k_)
        for m_ in pics.get_family():
            if isinstance(m_, Arrow):
                m_.set_stroke(width=6)
        pics.move_to([-2.3, 0, 0]).align_to([0, CY0 + 0.6, 0], DOWN)
        rl = VGroup()
        for pic, (d1_, d2_) in zip(pics, ((DOWN, LEFT), (UP + 0.4 * LEFT, RIGHT))):
            e_, a1_, a2_ = pic[0], pic[1], pic[2]
            rl.add(MathTex(r"\mathbf r_1", font_size=MS, color=RC).next_to(a1_.get_end(), d1_, buff=0.15))
            rl.add(MathTex(r"\mathbf r_2", font_size=MS, color=RC).next_to(a2_.get_end(), d2_, buff=0.15))
        for pic, lb in zip(pics, labs):
            lb.next_to(pic, UP, buff=0.3)
            if lb.get_left()[0] < CX0 + 0.1:
                lb.shift((CX0 + 0.1 - lb.get_left()[0]) * RIGHT)
        top_ = max(lb.get_top()[1] for lb in labs)
        for lb in labs:
            lb.align_to([0, top_, 0], UP)
        self.req(labs.get_top()[1] < CY1 - 0.02 and labs[0].get_right()[0] < labs[1].get_left()[0] - 0.1
                 and pics.get_left()[0] > CX0 and pics.get_right()[0] < rule.get_left()[0] - 0.2, 12)
        panels = VGroup(VGroup(*pics[0][:3], rl[0], rl[1], pics[0][3], labs[0]),
                        VGroup(*pics[1][:3], rl[2], rl[3], pics[1][3], labs[1]))
        txt = ("There is a second choice. From r one to r two, you can go the short way, through less than one "
               "hundred eighty degrees. Or you go the long way, through more. Both are valid orbits, so you must say "
               "which one you want.")
        with self.S(txt, cite="Vallado §7.6, p. 468, Fig. 7-8; p. 469, Eq. (7-33)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(panels[0][:5]), FadeIn(panels[1][:5])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(panels[0][5]), FadeIn(panels[0][6]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(panels[1][5]), FadeIn(panels[1][6]), run_time=1.5)

        txt = ("Here is the trap. The dot product gives the angle only between zero and one hundred eighty degrees. "
               "The sense of motion decides the rest. Check whether the z part of r one cross r two is positive or "
               "negative, and compare it with the motion you want.")
        with self.S(txt, cite="lesson m08 L2; Vallado §7.6, p. 469, Eq. (7-33)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(rule[0]), FadeIn(rule[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rule[2:]), run_time=1.0)

        # 180 degrees: no plane
        c8 = np.array([-2.2, -0.5, 0])
        s8 = 1.6e-7
        q1 = c8 + s8 * np.array([7000e3, 0, 0])
        q2 = c8 + s8 * np.array([-12000e3, 0, 0])
        many = VGroup()
        for k, h in enumerate((1.9, 1.1, -1.1, -1.9)):
            xs = np.linspace(0, np.pi, 60)
            mid = (q1 + q2) / 2
            ax = (q1 - q2)[0] / 2
            many.add(polyline([mid + np.array([ax * np.cos(u), h * np.sin(u), 0]) for u in xs], GREY_B, 5))
        g8 = VGroup(earth_disc(c8, 0.16), ok(arrow2(c8, q1, RC, 6, 0.2)), ok(arrow2(c8, q2, RC, 6, 0.2)), many)
        self.req(in_box(np.vstack([m.points for m in many]), LBOX), 14)
        t8 = VGroup(MathTex(r"\Delta\theta = 180^\circ", font_size=MT, color=HYC),
                    Text("no unique plane", font_size=TS, color=WHITE),
                    MathTex(r"A = 0", font_size=MT, color=HYC),
                    Text("sketch", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.4)
        t8.move_to([RX + 0.5, 0.2, 0])
        txt = ("One case breaks the method. At exactly one hundred eighty degrees, r one and r two do not fix a plane. "
               "The constant A becomes zero, and the method stops.")
        with self.S(txt, cite="Vallado §7.6, p. 468; p. 492 (Algorithm 58)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(g8[:3]), FadeIn(t8[0]), FadeIn(t8[3])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[Create(m) for m in many], lag_ratio=0.3), FadeIn(t8[1]), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(t8[2]), run_time=0.8)
        with self.S("Two positions, a flight time, and the direction of motion give one orbit. Just keep away from "
                    "one hundred eighty degrees.", cite="Vallado §7.6, p. 468", tone="key") as t:
            self.play(Indicate(t8[0], color=HYC, scale_factor=1.1), run_time=1.5)

    # ==================================================================
    # 4 · Solve for z
    # ==================================================================
    def ch_solve(self):
        hd = self.heading("4 · Solve for z")
        eqs = VGroup(MathTex(r"A = \sin\Delta\theta\,\sqrt{\frac{r_1 r_2}{1-\cos\Delta\theta}}", font_size=MS),
                     MathTex(r"y(z) = r_1 + r_2 + A\,\frac{zS(z)-1}{\sqrt{C(z)}}", font_size=MS),
                     MathTex(r"\sqrt\mu\,\Delta t(z) = \left(\frac{y}{C}\right)^{3/2} S + A\sqrt y", font_size=MS,
                             color=PC)).arrange(DOWN, buff=0.45)
        self.fitw(eqs, CX1 - CX0 - 0.6)
        eqs.move_to(center_of(CBOX))
        txt = ("The universal variable solves Lambert's problem too. From the two radii and the transfer angle, you "
               "compute one constant, A. Then each trial value of z gives a number y, and a flight time.")
        with self.S(txt, cite="Vallado §7.6.4, pp. 489–491, Eqs. (7-59), (7-60); lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(eqs[1]), run_time=1.0)
            self.play(FadeIn(eqs[2]), run_time=1.0)

        fr, cneg, cpos, zero, P = self.tof_plot()
        xm = (P(Z_Y0 - 2.5, 0)[0] + P(0, 0)[0]) / 2
        lh = Text("hyperbola", font_size=TS, color=HYC).move_to([xm, 0.9, 0])
        le = Text("ellipse", font_size=TS, color=EC).move_to([P(3.0, 0)[0], 0.2, 0])
        lp = Text("parabola", font_size=TS, color=PC).next_to(P(0, 128), RIGHT, buff=0.12)
        self.req(lh.get_left()[0] > P(Z_Y0 - 2.5, 0)[0] + 0.05 and lh.get_right()[0] < P(0, 0)[0] - 0.05, 15)
        self.req(lp.get_left()[0] > P(0, 0)[0] and le.get_bottom()[1] > P(3.0, lam_tof(3.0, 7000e3, 12000e3, L_A) / 60)[1] + 0.3, 16)
        self.req(le.get_top()[1] < lp.get_bottom()[1] - 0.05 or le.get_left()[0] > lp.get_right()[0] + 0.05, 17)
        ybound = Dot(P(Z_Y0, 0), radius=0.12, color=WHITE)
        side = VGroup(Text("flight time only rises:", font_size=TS, color=WHITE),
                      Text("one z for each time", font_size=TS, color=WHITE),
                      MathTex(r"\text{start: } y = 0", font_size=MS, color=GREY_B)).arrange(DOWN, buff=0.4)
        self.fitw(side, 4.4)
        side.move_to([4.2, 0.3, 0])
        txt = ("Plot that flight time against z. Negative z gives a hyperbola, positive z an ellipse. The curve only "
               "rises, so each flight time crosses the curve once. Below, y must stay positive, and that sets where the "
               "curve begins.")
        with self.S(txt, cite="Vallado §7.6.4, p. 492, Fig. 7-13; p. 493 (Algorithm 58); lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), Create(cneg), Create(cpos)], keep=[hd], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(zero), FadeIn(lh), FadeIn(le), FadeIn(lp), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(ybound), FadeIn(side[2]), run_time=1.0)

        plot = [hd, fr, cneg, cpos, zero, lh, le, lp, ybound]
        qq = VGroup(Text("very short flight:", font_size=TS, color=PC),
                    Text("z left or right of 0?", font_size=TS, color=PC)).arrange(DOWN, buff=0.3)
        self.fitw(qq, 4.4)
        qq.move_to([4.2, 0.3, 0])
        with self.S("Time for a quick check. Your flight time is very short. Which side of zero is z on?",
                    tone="question") as t:
            self.swap([FadeIn(qq)], keep=plot, rt=0.8)
        self.wait(QPAUSE)

        z20 = None
        for z, tt in zip(ZS, TOFS):
            if tt >= 20:
                z20 = z
                break
        self.req(z20 is not None and z20 < 0, 18)
        l20 = dashed(P(Z_Y0 - 2.5, 20), P(z20, 20), PC)
        d20 = Dot(P(z20, 20), radius=0.11, color=HYC)
        a20 = Text("20 min: z < 0", font_size=TX, color=HYC)
        a20.move_to(qq)
        with self.S("On the left. A short flight needs a hyperbola, and a hyperbola has negative z.",
                    cite="Vallado §7.6.4, p. 492, Fig. 7-13", tone="key") as t:
            self.swap([FadeIn(a20), Create(l20), FadeIn(d20)], keep=plot, rt=1.0)
            self.play(Indicate(cneg, color=HYC, scale_factor=1.03), run_time=1.5)

        # bisection
        target = dashed(P(Z_Y0 - 2.5, 45), P(ZMAX_PLOT, 45), PC)
        tlab = MathTex(r"45\ \mathrm{min}", font_size=MS, color=PC).next_to(P(ZMAX_PLOT, 45), DOWN, buff=0.15)
        tlab.align_to(P(ZMAX_PLOT, 0), RIGHT)
        _zr = (tlab.get_left()[0] - P(Z_Y0 - 2.5, 0)[0]) / (P(ZMAX_PLOT, 0)[0] - P(Z_Y0 - 2.5, 0)[0]) * (ZMAX_PLOT - Z_Y0 + 2.5) + Z_Y0 - 2.5
        self.req(tlab.get_top()[1] < P(0, 45)[1] and P(_zr, lam_tof(_zr, 7000e3, 12000e3, L_A) / 60)[1] > tlab.get_top()[1] + 0.15, 25)
        yb = P(0, 0)[1] - 0.5

        def bracket(lo, up):
            a, b = P(lo, 0), P(up, 0)
            g = VGroup(ok(Line([a[0], yb, 0], [b[0], yb, 0], color=PC, stroke_width=8)),
                       ok(Line([a[0], yb - 0.18, 0], [a[0], yb + 0.18, 0], color=PC, stroke_width=6)),
                       ok(Line([b[0], yb - 0.18, 0], [b[0], yb + 0.18, 0], color=PC, stroke_width=6)))
            return g

        def probe(z):
            tt = lam_tof(z, 7000e3, 12000e3, L_A) / 60
            return VGroup(dashed(P(z, 0), P(z, tt), WHITE), Dot(P(z, tt), radius=0.1, color=WHITE))
        steps = VGroup(VGroup(Text("too short:", font_size=TS, color=WHITE),
                              Text("lower end up", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.15),
                       VGroup(Text("too long:", font_size=TS, color=WHITE),
                              Text("upper end down", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(steps, 4.4)
        steps.move_to([4.2, 1.5, 0])
        br0 = bracket(BIS_LO, BIS_UP)
        self.req(br0.get_bottom()[1] > CY0 + 0.05, 19)
        txt = ("To find z, the book uses bisection. Start with a bracket. Compute the flight time in the middle. Too "
               "short? Move the lower end up. Too long? Move the upper end down.")
        with self.S(txt, cite="Vallado §7.6.4, pp. 489, 491; p. 493 (Algorithm 58)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(target), FadeIn(tlab), FadeIn(br0)], keep=plot, rt=1.0)
            lo, up, z, tt = B_HIST[0]
            pr = probe(z)
            self.at(t, T[2][0])
            self.play(FadeIn(pr), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[0]), run_time=0.8)
            self.at(t, T[5][0])
            self.play(FadeIn(steps[1]), run_time=0.8)

        cur_br, cur_pr = br0, pr
        res = VGroup(MathTex(rf"\text{{{N_BIS} halvings}}", font_size=MS, color=WHITE),
                     MathTex(rf"z = {Z_EX:.2f} > 0", font_size=MT, color=EC),
                     Text("an ellipse", font_size=TS, color=EC)).arrange(DOWN, buff=0.35)
        self.fitw(res, 4.4)
        res.move_to([4.2, -1.2, 0])
        nw = {28: "twenty eight", 29: "twenty nine", 30: "thirty", 31: "thirty one", 32: "thirty two",
              33: "thirty three", 34: "thirty four"}[N_BIS]
        txt = (f"Let's run it, for forty five minutes. Each step halves the bracket. After {nw} steps, the time "
               "matches to a microsecond, at z of about three point three seven. That is positive, so the transfer is "
               "an ellipse.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            for k in range(1, 6):
                lo, up, z, tt = B_HIST[k]
                nb, npr = bracket(lo, up), probe(z)
                self.play(Transform(cur_br, nb), FadeOut(cur_pr), FadeIn(npr), run_time=0.75)
                cur_pr = npr
            self.at(t, T[2][0])
            self.play(FadeIn(res[0]), run_time=0.8)
            fin = Dot(P(Z_EX, 45), radius=0.13, color=EC)
            self.play(FadeOut(cur_pr), FadeOut(cur_br), FadeIn(fin), FadeIn(res[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(res[2]), run_time=0.8)

        nb_ = VGroup(Text("Newton: fast, but can fail", font_size=TS, color=HYC),
                     Text("on hard hyperbolic cases", font_size=TS, color=HYC),
                     Text("bisection: works on all,", font_size=TS, color=EC),
                     Text("about 5 % slower", font_size=TS, color=EC)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        nb_.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(nb_, CX1 - CX0 - 0.6)
        nb_.move_to(center_of(CBOX))
        txt = ("Why not Newton's method? It works on most problems, but it can fail on hard hyperbolic cases. "
               "The bisection method works on all orbit types, and the book reports it is only about five percent slower.")
        with self.S(txt, cite="Vallado §7.6.4, p. 491") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nb_[0]), FadeIn(nb_[1])], keep=[hd], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(nb_[2]), FadeIn(nb_[3]), run_time=0.8)

        fgl = VGroup(MathTex(r"f = 1-\frac{y}{r_1}", font_size=MS),
                     MathTex(r"g = A\sqrt{\frac{y}{\mu}}", font_size=MS),
                     MathTex(r"\dot g = 1-\frac{y}{r_2}", font_size=MS)).arrange(RIGHT, buff=0.8)
        self.fitw(fgl, CX1 - CX0 - 0.6)
        fgl.move_to([0, 1.4, 0])
        job = VGroup(MathTex(r"\mathbf r_2 = f\,\mathbf r_1 + g\,\mathbf v_1", font_size=MT, color=TC),
                     MathTex(r"\mathbf v_1,\ \mathbf v_2:\ \text{your job, in the notebook}", font_size=MS, color=GREY_B)
                     ).arrange(DOWN, buff=0.45)
        self.fitw(job, CX1 - CX0 - 0.6)
        job.move_to([0, -0.9, 0])
        txt = ("With z found, three coefficients follow. First, f equals one minus y over r one. Next, g equals A times "
               "the root of y over mu. And g dot equals one minus y over r two. Turning them into v one and v two is your job, in the notebook.")
        with self.S(txt, cite="Vallado §7.6.4, p. 491; p. 493 (Algorithm 58); lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fgl[0])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fgl[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(fgl[2]), FadeIn(job[0]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(job[1]), run_time=0.8)

        # test: propagate v1 and land on r2
        c = np.array([-3.0, -1.95, 0])
        s = 2.6e-7
        earth, a1, a2, l1, l2, p1, p2 = self.lam_pic(c, s)
        tr = polyline(to_scene(path(L_R1, B_V1, DT_EX, 160), c, s), TC, 7)
        miss_mm = MISS * 1e3
        self.req(miss_mm < 10, 20)
        chk = VGroup(Text("propagate v1 for 45 min", font_size=TS, color=WHITE),
                     Text("with your Kepler solver", font_size=TS, color=WHITE),
                     MathTex(r"\text{miss at } \mathbf r_2 < 1\ \mathrm{cm}", font_size=MS, color=EC)
                     ).arrange(DOWN, buff=0.35)
        self.fitw(chk, RW - 0.4)
        chk.move_to([RX, 0.6, 0])
        txt = ("Then test the answer. Propagate v one with your Kepler solver, for forty five minutes. You land on r "
               "two, within a centimeter.")
        with self.S(txt, cite="lesson m08 L2 (how the grader checks a Lambert solution)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), GrowArrow(a1), FadeIn(l1), GrowArrow(a2), FadeIn(l2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(tr), FadeIn(chk[0]), FadeIn(chk[1]), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(chk[2]), Flash(p2, color=EC, line_length=0.3), run_time=1.0)
        with self.S("The bisection on z gives you the orbit. Propagation checks it.", tone="key",
                    cite="Vallado §7.6.4, p. 491; lesson m08 L2") as t:
            self.play(Indicate(tr, color=TC, scale_factor=1.03), run_time=1.5)

    # ==================================================================
    # 5 · The porkchop grid
    # ==================================================================
    def ch_porkchop(self):
        hd = self.heading("5 · The porkchop grid")
        # empty grid: departure time (x), time of flight (y)
        gx0, gx1, gy0, gy1 = -6.0, -1.2, -2.2, 1.9
        n = 6
        cells = VGroup()
        for i in range(n):
            for j in range(n):
                w, h = (gx1 - gx0) / n, (gy1 - gy0) / n
                cells.add(ok(Rectangle(width=w, height=h, stroke_color=GREY_B, stroke_width=4)
                             .move_to([gx0 + (i + 0.5) * w, gy0 + (j + 0.5) * h, 0])))
        hi = cells[2 * n + 3].copy().set_stroke(PC, width=8).set_fill(PC, opacity=0.5)
        ok(hi)
        xl = Text("departure time", font_size=TS, color=GREY_B).move_to([(gx0 + gx1) / 2, gy0 - 0.45, 0])
        yl = Text("flight time", font_size=TS, color=GREY_B).move_to([(gx0 + gx1) / 2, gy1 + 0.45, 0])
        # the cell's transfer (same geometry as before)
        c = np.array([1.0, -0.8, 0])
        s = 1.6e-7
        o1 = ok(Circle(radius=7000e3 * s, color=GREY_B, stroke_width=4).move_to(c))
        o2 = ok(Circle(radius=12000e3 * s, color=GREY_B, stroke_width=4).move_to(c))
        earth = VGroup(earth_disc(c, 0.18),
                       Text("Earth drawn small", font_size=TS, color=GREY_B).move_to([4.4, CY0 + 0.3, 0]))
        tp = to_scene(path(L_R1, B_V1, DT_EX, 160), c, s)
        self.req(in_box([c + 12000e3 * s * dirv(a) for a in range(0, 360, 5)], (gx1 + 0.2, 3.4, CY0, CY1)), 21)
        tr = polyline(tp, TC, 7)
        q1 = c + s * np.array([L_R1[0], 0, 0])
        q2 = c + s * np.array([L_R2[0], L_R2[1], 0])
        b1 = VGroup(Dot(q1, radius=0.12, color=HYC), MathTex(r"\Delta v_1", font_size=MS, color=HYC).move_to(q1 + 1.32 * RIGHT))
        b2 = VGroup(Dot(q2, radius=0.12, color=HYC), MathTex(r"\Delta v_2", font_size=MS, color=HYC).move_to(q2 + 0.6 * dirv(110)))
        txt = ("Now repeat this many times. Pick a departure time and a flight time. Solve Lambert's problem, and add "
               "up the two burns. That is one cell of a porkchop grid.")
        with self.S(txt, cite="Vallado §12.3, p. 954; lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(cells), FadeIn(xl), FadeIn(yl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hi), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(earth), Create(o1), Create(o2), Create(tr), run_time=1.5)
            self.play(FadeIn(b1), FadeIn(b2), run_time=0.8)

        val = VGroup(MathTex(rf"\Delta v_1 \approx {DV1 / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=HYC),
                     MathTex(rf"\Delta v_2 \approx {DV2 / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=HYC),
                     MathTex(rf"\text{{cell: }} {DVT / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MT, color=PC)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(val, 3.45)
        val.move_to([4.85, 1.2, 0])
        self.req(val.get_left()[0] > 3.05, 22)
        txt = ("Let's compute one cell. The chaser circles at a radius of seven thousand kilometers, the target "
               "at twelve thousand. With a forty five minute flight, the two burns add up to about three point one kilometers "
               "per second.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Indicate(o1, color=WHITE, scale_factor=1.03), run_time=1.0)
            self.play(Indicate(o2, color=WHITE, scale_factor=1.02), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(val[0]), FadeIn(val[1]), run_time=0.8)
            self.play(FadeIn(val[2]), run_time=0.8)

        c3 = VGroup(Text("escape trips:", font_size=TS, color=GREY_B),
                    MathTex(r"C_3 = v_\infty^2 = 2\,\varepsilon", font_size=MT),
                    MathTex(rf"\text{{Mars 2018: }} C_3 \approx 7.7\ \Rightarrow\ v_\infty \approx {VINF:.1f}\ \mathrm{{km/s}}",
                            font_size=MS, color=TC)).arrange(DOWN, buff=0.35)
        self.fitw(c3, CX1 - CX0 - 0.6)
        c3.move_to([0, 0.2, 0])
        txt = ("For a trip that escapes the Earth, planners plot C three instead. It is v infinity squared, twice the "
               "orbital energy. For the Mars window of twenty eighteen, C three was about seven point seven. So v infinity at "
               "departure was about two point eight kilometers per second.")
        with self.S(txt, cite="Vallado §1.3.3, p. 27; §12.2, p. 950; §12.3, p. 956; lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(c3[0]), FadeIn(c3[1])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(c3[2]), run_time=1.0)

        nb = VGroup(Text("notebook: a full grid, LEO to LEO", font_size=TX, color=WHITE),
                    Text("predict the cheap valleys first", font_size=TX, color=PC)).arrange(DOWN, buff=0.4)
        self.fitw(nb, CX1 - CX0 - 0.6)
        nb.move_to([0, -0.7, 0])
        cells2 = cells.copy()
        for x in cells2:
            ok(x)
        cells2.scale(0.55).move_to([0, 1.6, 0])
        self.req(cells2.get_bottom()[1] > nb.get_top()[1] + 0.2, 23)
        txt = ("Your notebook fills a whole grid, for a transfer between two low orbits. Before you run it, where do "
               "you expect the cheap valleys? Write down your answer first.")
        with self.S(txt, cite="lesson m08 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cells2), FadeIn(nb[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nb[1]), run_time=0.8)
        with self.S("Each cell is one Lambert solution. The grid shows where a transfer is cheap.",
                    cite="Vallado §12.3, pp. 954–955", tone="key") as t:
            self.play(Circumscribe(cells2, color=PC, stroke_width=5, buff=0.1), run_time=1.5)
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
        # 1: Stumpff curves through z = 0
        m = mid(0)
        _, _, cC, cS, _, _, P = self.stumpff_plot(m[0] - 1.6, m[0] + 1.6, m[1] - 0.9, m[1] + 0.9, ticks=False)
        g = VGroup(cC, cS, Dot(P(0, 0.5), radius=0.08, color=PC), Dot(P(0, 1 / 6), radius=0.08, color=PC))
        out.append(VGroup(g, cap(0, MathTex(r"C(z),\ S(z)", font_size=MS))))
        # 2: f r0 + g v0
        m = mid(1)
        o = m + np.array([0.55, -1.15, 0])
        sc = 1.9e-7
        pf = o + sc * np.array([K_F * K_R0[0], 0, 0])
        pr = o + sc * np.array([K_R[0], K_R[1], 0])
        g = VGroup(ok(arrow2(o, pf, RC, 6, 0.18)), ok(arrow2(pf, pr, VC, 6, 0.2)), ok(arrow2(o, pr, TC, 6, 0.2)))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", font_size=MS))))
        # 3: the family of transfers
        m = mid(2)
        c = m + np.array([-0.2, -0.9, 0])
        s = 0.95e-7
        g = VGroup(earth_disc(c, 0.1))
        for T in FAMILY:
            g.add(polyline(to_scene(FAM[T][2], c, s), HYC if FAM[T][1] < 0 else EC, 5))
        out.append(VGroup(g, cap(2, MathTex(r"\mathbf r_1,\ \mathbf r_2,\ \Delta t", font_size=MS))))
        # 4: flight time over z
        m = mid(3)
        z0, z1 = Z_Y0 - 2.5, ZMAX_PLOT

        def Q(z, t):
            return m + np.array([-1.6 + 3.2 * (z - z0) / (z1 - z0), -0.9 + 1.8 * t / 150, 0])
        g = VGroup(polyline([Q(z, t) for z, t in zip(ZS, TOFS) if z <= 0], HYC, 5),
                   polyline([Q(z, t) for z, t in zip(ZS, TOFS) if z >= 0], EC, 5),
                   Dot(Q(Z_EX, 45), radius=0.08, color=PC))
        out.append(VGroup(g, cap(3, Text("bisect on z", font_size=TS))))
        # 5: a grid with one cell
        m = mid(4)
        g = VGroup()
        for i in range(4):
            for j in range(4):
                r = ok(Rectangle(width=0.55, height=0.42, stroke_color=GREY_B, stroke_width=4)
                       .move_to(m + np.array([(i - 1.5) * 0.55, (j - 1.5) * 0.42, 0])))
                if (i, j) == (2, 1):
                    r.set_fill(PC, opacity=0.6)
                g.add(r)
        out.append(VGroup(g, cap(4, Text("Lambert per cell", font_size=TS))))
        return out

    def ch_recap(self, t_prev):
        hd = self.heading("Recap")
        th = self.thumbs()
        txt = ("Here are the five ideas. C and S let one variable cover every orbit type, with a series near zero. "
               "Then f and g carry the old state to the new one. Lambert's problem takes two positions, a flight time "
               "and a direction. You solve it with a bisection on z. And a porkchop grid repeats it, cell by cell.")
        with self.key_after(t_prev, txt, cite="Vallado §2.2.4, pp. 62–63; §2.3, p. 94; §7.6, p. 468; §7.6.4, "
                                              "p. 491; §12.3, p. 954") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(hd)], rt=0.8)
            for k in range(5):
                self.at(t, max(0.0, T[k + 1][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=PC),
                     Text("four functions  ·  gnclab check m08.L2", font_size=TX, color=GREY_B),
                     Text("predict the porkchop first  ·  D2, D3", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the four functions, and run the lesson check. Before you "
                    "plot the porkchop, sketch where you expect the valleys. Then derive D two and D three on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
