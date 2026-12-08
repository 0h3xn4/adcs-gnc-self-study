"""m02.L3 - Axisymmetric torque-free motion (animated lecture).

Built on the approved M01 lectures and M02 L1-L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01 L1-L3 and M02 L1):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy / scipy from the same values the
  narration uses (asserted below); every motion on screen is a numerical
  integration of Euler's equations and the kinematics dA/dt = -[w x] A;
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show or say the body nutation rate in
terms of the moments (derivation D5), the precession rate (derivation D6), the
relation between the spin rate about b3 and lambda (lesson exercise), the
order of the three rotations in the closed-form attitude (lesson exercise and
grader), why b3, omega and H are coplanar (check-yourself 1), which of the two
angles to b3 is larger for an oblate body (check-yourself 2; no angle between
omega and b3 is labelled or computed), or where a thruster push moves the spin
axis (check-yourself 3). It names them instead. No rate value is printed; the
motions are shown sped up where noted.

Course conventions (lesson L3; M&C write J_t, J_3 for I_t, I_a and L for the
torque): I = diag(I_t, I_t, I_a), b3 the symmetry axis; dw1/dt = -lambda w2,
dw2/dt = lambda w1, lambda > 0 = right-handed about +b3 seen in B
(M&C's body nutation rate w_p = -lambda); w = phidot h_hat + psidot b3;
cos(theta) = I_a w3 / |H| (M&C Eqs. 3.106-3.107). Every cited narration block
is listed in L3_axisymmetric.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp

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


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


GREYN = GREY_B                    # transverse body axes b1, b2
B3C = GREEN                       # symmetry axis b3 and the body cone
OM = YELLOW                       # omega
HC = "#58c4dd"                    # angular momentum H and the space cone (the course's BLUE accent)
WP = RED                          # transverse part omega_perp, and the torque in chapter 5
W2C = ORANGE                      # omega_2 in the rate plot (omega_1 is red)
C1, C2, C3 = RED, GREEN, "#58c4dd"   # lesson-2 colours (minor, intermediate, major), recap thumbnails only

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3


# ----------------------------------------------------------------------------
# math (numpy / scipy only)
# ----------------------------------------------------------------------------

def skew(e):
    return np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]], float)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def r2(x, nd=2):
    return float(np.round(x, nd)) + 0.0


def R2(a):
    """Passive rotation about axis 2 (M&C Eq. 2.110 form)."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]], float)


def run(I, w0, A0, tend):
    """Torque-free rigid body: dA/dt = -[w x] A (M&C Eq. 3.3), I dw/dt = -w x (I w) (Eq. 3.81)."""
    I = np.asarray(I, float)

    def f(t, y):
        A = y[:9].reshape(3, 3)
        w = y[9:]
        return np.concatenate([(-skew(w) @ A).ravel(), -np.cross(w, I * w) / I])
    return solve_ivp(f, (0, tend), np.concatenate([A0.ravel(), w0]), rtol=1e-11, atol=1e-12, dense_output=True)


# --- the two example bodies (It, It, Ia) in kg m^2 --------------------------------
IT = 10.0
IA_OB, IA_PR = 18.0, 4.0                 # oblate (coin), prolate (pencil)
I_OB = np.array([IT, IT, IA_OB])
I_PR = np.array([IT, IT, IA_PR])
for _I in (I_OB, I_PR):                 # both are possible inertias (triangle inequality, lesson 1)
    _s = np.sort(_I)
    assert _s[2] <= _s[0] + _s[1]
assert IA_OB > IT > IA_PR

W_OB = np.array([0.6, 0.0, 0.5])         # rad/s, the worked example (spoken: 0.6 and 0.5)
W_PR = np.array([0.4, 0.0, 0.5])         # rad/s, the pencil (no number shown)
H_OB = I_OB * W_OB
HN_OB = np.linalg.norm(H_OB)
COS_TH = IA_OB * W_OB[2] / HN_OB          # M&C Eq. (3.106)
TH_OB = np.arccos(COS_TH)
assert np.allclose(H_OB, [6, 0, 9]) and r2(HN_OB) == 10.82 and r2(COS_TH) == 0.83 and r2(np.degrees(TH_OB), 1) == 33.7
assert np.isclose(np.sin(TH_OB), IT * np.hypot(W_OB[0], W_OB[1]) / HN_OB)        # Eq. (3.107)


def setup(I, w0):
    """Initial attitude with H along n3, so the inertial frame has its third axis on H."""
    H = I * w0
    th = np.arccos(I[2] * w0[2] / np.linalg.norm(H))
    A0 = R2(-th)
    assert np.allclose(A0.T @ unit(H), [0, 0, 1])                                # H_N = |H| n3
    return A0, th


A0_OB, _ = setup(I_OB, W_OB)
A0_PR, TH_PR = setup(I_PR, W_PR)
T_END = 60.0
SOL_OB = run(I_OB, W_OB, A0_OB, T_END)
SOL_PR = run(I_PR, W_PR, A0_PR, T_END)


def state(sol, I, t):
    y = sol.sol(t)
    A, w = y[:9].reshape(3, 3), y[9:]
    return A, w, A[2], A.T @ w, A.T @ (I * w)          # A_BN, w_B, b3_N, w_N, H_N


_ts = np.linspace(0, T_END, 1201)
for _sol, _I, _w0, _th in ((SOL_OB, I_OB, W_OB, TH_OB), (SOL_PR, I_PR, W_PR, TH_PR)):
    _H0 = np.linalg.norm(_I * _w0)
    for _t in _ts[::10]:
        _A, _w, _b3, _wN, _HN = state(_sol, _I, _t)
        assert np.allclose(_HN, [0, 0, _H0], atol=1e-8)                           # H fixed in N
        assert abs(_w[2] - _w0[2]) < 1e-9                                         # w3 constant
        assert abs(np.hypot(_w[0], _w[1]) - np.hypot(_w0[0], _w0[1])) < 1e-9      # |w_perp| constant
        assert abs(np.arccos(np.clip(_b3[2], -1, 1)) - _th) < 1e-8                # nutation angle constant
        assert abs(np.linalg.det(np.array([_b3, _wN, _HN]))) < 1e-8               # b3, w, H coplanar
# the turning sense of w_perp in B: lambda > 0 (right-handed about +b3) for the oblate body, < 0 for the pencil
_ang_ob = np.unwrap(np.arctan2(*SOL_OB.sol(_ts)[[10, 9]]))
_ang_pr = np.unwrap(np.arctan2(*SOL_PR.sol(_ts)[[10, 9]]))
LAM_OB = (_ang_ob[-1] - _ang_ob[0]) / T_END
LAM_PR = (_ang_pr[-1] - _ang_pr[0]) / T_END
assert LAM_OB > 0.1 and LAM_PR < -0.1 and np.allclose(np.diff(_ang_ob), LAM_OB * np.diff(_ts), atol=1e-8)
assert np.sign(LAM_OB) == np.sign(W_OB[2]) and np.sign(LAM_PR) == -np.sign(W_PR[2])
# lesson sign convention vs M&C: dw1/dt = -lambda w2, dw2/dt = lambda w1
_y = SOL_OB.sol(7.0)[9:]
_wd = -np.cross(_y, I_OB * _y) / I_OB
assert np.allclose(_wd[:2], [-LAM_OB * _y[1], LAM_OB * _y[0]], atol=1e-8) and abs(_wd[2]) < 1e-12
# quick check: a coin with negative spin
SOL_NEG = run(I_OB, np.array([0.6, 0.0, -0.5]), np.eye(3), T_END)
_ang_ng = np.unwrap(np.arctan2(*SOL_NEG.sol(_ts)[[10, 9]]))
assert (_ang_ng[-1] - _ang_ng[0]) / T_END < -0.1                                  # lambda < 0: turns with the spin
# the rate plot: w1 like a cosine, w2 like a sine (same size), w3 flat
PLOT_T = 40.0
_tp = np.linspace(0, PLOT_T, 600)
W_PLOT = SOL_OB.sol(_tp)[9:]
assert np.allclose(W_PLOT[0], 0.6 * np.cos(LAM_OB * _tp), atol=1e-8)
assert np.allclose(W_PLOT[1], 0.6 * np.sin(LAM_OB * _tp), atol=1e-8)
assert np.allclose(W_PLOT[2], 0.5, atol=1e-10)
# precession of b3 about H is right-handed (the animation shows the integrated attitude)
_b3s = np.array([state(SOL_OB, I_OB, t)[2] for t in _ts])
_phi = np.unwrap(np.arctan2(_b3s[:, 1], _b3s[:, 0]))
assert np.all(np.diff(_phi) > 0)
PREC_OB = (_phi[-1] - _phi[0]) / T_END
_b3p = np.array([state(SOL_PR, I_PR, t)[2] for t in _ts])
PREC_PR = (np.unwrap(np.arctan2(_b3p[:, 1], _b3p[:, 0]))[-1] - np.arctan2(_b3p[0, 1], _b3p[0, 0])) / T_END
assert PREC_PR > 0
# cones (M&C Fig. 3.4): half-angles of the body cone (about b3) and the space cone (about H)
BETA_OB = np.arccos(W_OB[2] / np.linalg.norm(W_OB))                  # Eq. (3.114), not shown as a number
BETA_PR = np.arccos(W_PR[2] / np.linalg.norm(W_PR))
ALPHA_OB, ALPHA_PR = abs(TH_OB - BETA_OB), abs(TH_PR - BETA_PR)
assert BETA_OB > TH_OB and BETA_PR < TH_PR                            # oblate: space cone inside; prolate: outside
for _sol, _I, _al in ((SOL_OB, I_OB, ALPHA_OB), (SOL_PR, I_PR, ALPHA_PR)):
    for _t in _ts[::50]:
        _A, _w, _b3, _wN, _HN = state(_sol, _I, _t)
        assert abs(np.arccos(unit(_wN)[2]) - _al) < 1e-8                  # omega on the space cone
# the angular velocity splits into a part along H and a part along b3 (both constant)
for _t in _ts[::100]:
    _A, _w, _b3, _wN, _HN = state(SOL_OB, I_OB, _t)
    _ab = np.linalg.lstsq(np.stack([unit(_HN), _b3], 1), _wN, rcond=None)
    assert np.allclose(np.stack([unit(_HN), _b3], 1) @ _ab[0], _wN, atol=1e-9)

# --- chapter 5: gyroscopic stiffness, M&C Eq. (3.82) ----------------------------
TAU_D, DT_D = 0.01, 100.0                    # N m, s
H_SMALL, H_BIG = 5.0, 50.0                   # N m s
DTH_SMALL, DTH_BIG = TAU_D * DT_D / H_SMALL, TAU_D * DT_D / H_BIG
assert (r2(DTH_SMALL, 2), r2(DTH_BIG, 2)) == (0.2, 0.02)
assert round(np.degrees(DTH_SMALL)) == 11 and round(np.degrees(DTH_BIG)) == 1
assert np.isclose(DTH_BIG, DTH_SMALL / 10)
# exact turn for a torque fixed in space and perpendicular to H0: arctan(tau dt / H) (drawn); Eq. 3.82 is its small-angle form
ANG_SMALL, ANG_BIG = np.arctan(DTH_SMALL), np.arctan(DTH_BIG)
assert round(np.degrees(ANG_SMALL)) == 11 and round(np.degrees(ANG_BIG)) == 1


# ----------------------------------------------------------------------------
# lesson-2 recap pictures (as in lectures/m02/L2_euler_equations.py)
# ----------------------------------------------------------------------------
IV = np.array([1.0, 2.0, 3.0])
iI = 1.0 / IV


def family_path(two_T, n=160):
    """Closed path(s) where the sphere |H| = 1 meets the ellipsoid sum H_i^2/I_i = 2T (M&C Eq. 3.85)."""
    ph = np.linspace(0, TAU, n)
    if two_T > iI[1]:
        a = np.sqrt((iI[0] - two_T) / (iI[0] - iI[1]))
        b = np.sqrt((iI[0] - two_T) / (iI[0] - iI[2]))
        H2_, H3_ = a * np.cos(ph), b * np.sin(ph)
        H1_ = np.sqrt(np.clip(1 - H2_ ** 2 - H3_ ** 2, 0, None))
        return [np.stack([s * H1_, H2_, H3_], 1) for s in (1, -1)]
    a = np.sqrt((two_T - iI[2]) / (iI[0] - iI[2]))
    b = np.sqrt((two_T - iI[2]) / (iI[1] - iI[2]))
    H1_, H2_ = a * np.cos(ph), b * np.sin(ph)
    H3_ = np.sqrt(np.clip(1 - H1_ ** 2 - H2_ ** 2, 0, None))
    return [np.stack([H1_, H2_, s * H3_], 1) for s in (1, -1)]


LV_MINOR = iI[1] + 0.55 * (iI[0] - iI[1])
LV_MAJOR = iI[2] + 0.5 * (iI[1] - iI[2])
for _lv in (LV_MINOR, LV_MAJOR):
    for _p in family_path(_lv):
        assert np.allclose(np.linalg.norm(_p, axis=1), 1, atol=1e-9) and np.allclose((_p ** 2) @ iI, _lv, atol=1e-9)


# ----------------------------------------------------------------------------
# drawing helpers
# ----------------------------------------------------------------------------

class View:
    """Orthographic view of N (n3 up on the screen), as in M02 L2."""

    def __init__(self, az=40, el=20):
        self.az, self.el = az * DEGREES, el * DEGREES
        self.s, self.o = 1.0, np.zeros(3)

    def raw(self, v):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        v = np.asarray(v, float)
        return np.array([-sa * v[0] + ca * v[1], -se * ca * v[0] - se * sa * v[1] + ce * v[2], 0.0])

    def dir(self):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        return np.array([ce * ca, ce * sa, se])

    def p(self, v):
        return self.o + self.s * self.raw(v)

    def fit(self, pts, box, pad=0.5, smax=3.0):
        P = np.array([self.raw(v) for v in pts])
        w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        bw, bh = box[1] - box[0] - 2 * pad, box[3] - box[2] - 2 * pad
        self.s = min(bw / max(w, 1e-6), bh / max(h, 1e-6), smax)
        c = (P.min(0) + P.max(0)) / 2
        self.o = center_of(box) - self.s * c
        return self


_vt = View(-62, 16)
_x, _y = _vt.raw([1, 0, 0]), _vt.raw([0, 1, 0])
_ex = np.array([_vt.raw(e)[:2] for e in np.eye(3)])           # screen images of n1, n2, n3
_M = np.vstack([_ex.T, _vt.dir()])                            # rows: screen x, screen y, toward the viewer
assert np.linalg.det(_M) > 0.999                              # a proper (right-handed) view, not a mirror


def arrow2(a, b, color, sw=SW, tip=0.24, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.linalg.norm(b - a) < 0.05:
        b = a + 0.05 * RIGHT
    ar = Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
               max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40)
    if opacity < 1:
        ar.set_opacity(opacity)
    return ar


def place_label(lab, tip, d, gap=0.1):
    n = np.linalg.norm(d[:2])
    d = d / n if n > 1e-3 else UP
    r = 0.5 * (lab.width * abs(d[0]) + lab.height * abs(d[1]))
    lab.move_to(tip + d * (gap + r))


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity, fill_opacity=0)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    return m


def hull2(P):
    """Convex hull of 2-D points (monotone chain), counter-clockwise."""
    P = sorted(set((round(float(x), 6), round(float(y), 6)) for x, y in P))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def perp_basis(a):
    a = unit(a)
    t = np.array([1.0, 0, 0]) if abs(a[0]) < 0.9 else np.array([0, 1.0, 0])
    u = unit(np.cross(a, t))
    return u, np.cross(a, u)


def ring(view, c, a, R, n=72):
    u, v = perp_basis(a)
    s = np.linspace(0, TAU, n + 1)
    return np.array([c + R * (np.cos(x) * u + np.sin(x) * v) for x in s])


def cylinder(view, a, R, h, color=WHITE, fill=GREY_D, fop=0.55):
    """A cylinder (disk or pencil) centred at the origin, axis a (in N), radius R, half-length h."""
    a = unit(a)
    top, bot = ring(view, h * a, a, R), ring(view, -h * a, a, R)
    P = np.array([view.p(x)[:2] for x in np.vstack([top, bot])])
    H = hull2(P)
    g = VGroup(Polygon(*[np.array([x, y, 0]) for x, y in H], stroke_color=color, stroke_width=4,
                       fill_color=fill, fill_opacity=fop))
    front = top if a @ view.dir() >= 0 else bot
    g.add(polyline([view.p(x) for x in front], color, 4))
    g.audit_ok = True
    for x in g:
        x.audit_ok = True
    return g


def cone(view, a, gamma, L, color, fop=0.16):
    """A cone with its apex at the origin, axis a, half-angle gamma, slant length L."""
    a = unit(a)
    c = L * np.cos(gamma) * a
    rim = ring(view, c, a, L * np.sin(gamma))
    P = np.array([view.p(x)[:2] for x in rim] + [view.p([0, 0, 0])[:2]])
    H = hull2(P)
    poly = Polygon(*[np.array([x, y, 0]) for x, y in H], stroke_color=color, stroke_width=4,
                   fill_color=color, fill_opacity=fop)
    d = view.dir()
    pts = [view.p(x) for x in rim]
    front = [(x - c) @ d >= -1e-9 for x in rim]
    g = VGroup(poly)
    i, n = 0, len(rim)
    while i < n - 1:                    # rim: solid in front, faint behind
        j = i
        while j + 1 < n and front[j + 1] == front[i]:
            j += 1
        seg = pts[i:min(j + 2, n)]
        if len(seg) >= 2:
            g.add(polyline(seg, color, 4, 1.0 if front[i] else 0.35))
        i = j + 1
    g.audit_ok = True
    for x in g:
        x.audit_ok = True
    return g


def vec3(view, v, color, sw=SW, tip=0.26):
    ar = arrow2(view.p([0, 0, 0]), view.p(v), color, sw, tip)
    ar.audit_ok = True
    return ar


def lab3(view, v, tex, color, size=MS, side=None, gap=0.12):
    """Label at the tip of v, pushed outward along the screen direction of v (or along side)."""
    lab = MathTex(tex, font_size=size, color=color)
    tip = view.p(v)
    d = tip - view.p([0, 0, 0]) if side is None else np.asarray(side, float)
    place_label(lab, tip, d, gap)
    return lab


def spin_arc(c, r, color, cw=False, sw=6, start=0.25 * PI, span=1.5 * PI):
    a = Arc(radius=r, start_angle=start, angle=-span if cw else span, arc_center=c, color=color, stroke_width=sw)
    a.add_tip(tip_length=0.22)
    a.audit_ok = True
    return a


def free_spot(lab, tip, obst, gaps=(0.15, 0.45), up=0.02):
    """Move lab next to tip, to the side with the most clearance from the obstacle points (screen coords)."""
    obst = np.array([np.asarray(q, float)[:2] for q in obst])
    hw, hh = lab.width / 2, lab.height / 2
    best = None
    for gi, g in enumerate(gaps):
        for ang in np.linspace(0, TAU, 32, endpoint=False):
            u = np.array([np.cos(ang), np.sin(ang)])
            c = np.asarray(tip, float)[:2] + u * (g + abs(u[0]) * hw + abs(u[1]) * hh)
            dx = np.clip(np.abs(obst[:, 0] - c[0]) - hw, 0, None)
            dy = np.clip(np.abs(obst[:, 1] - c[1]) - hh, 0, None)
            score = min(np.hypot(dx, dy).min(), 0.3) + up * u[1] - 0.04 * gi
            if best is None or score > best[0]:
                best = (score, c)
    lab.move_to([best[1][0], best[1][1], 0])
    return lab


def box_pts(m, n=8):
    """Points on the bounding box of a mobject (obstacles for free_spot)."""
    l, r, b, t = m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]
    xs, ys = np.linspace(l, r, n), np.linspace(b, t, n)
    return [[x, b] for x in xs] + [[x, t] for x in xs] + [[l, y] for y in ys] + [[r, y] for y in ys]


def seg_pts(a, b, n=20):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return [a + k * (b - a) for k in np.linspace(0, 1, n)]


def fnum(x, d=2):
    return f"{r2(x, d):.{d}f}"


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m02.L3"
    title = "Axisymmetric torque-free motion"

    # -- checks (as in M01) -----------------------------------------------------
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
                        P = m.points
                        if P[:, 0].min() < CX0 - 0.05 or P[:, 0].max() > CX1 + 0.05 or \
                                P[:, 1].min() < CY0 - 0.05 or P[:, 1].max() > CY1 + 0.05:
                            self._find(f"layout: a {type(m).__name__} leaves the content area "
                                       f"(x {P[:, 0].min():.2f}..{P[:, 0].max():.2f}, y {P[:, 1].min():.2f}..{P[:, 1].max():.2f})")
                    if m.get_stroke_width() > 0 and float(np.max(m.get_stroke_opacities())) > 0.05 \
                            and m.get_stroke_width() < 3.9 and float(np.max(m.get_fill_opacities())) < 0.05:
                        self._find(f"layout: a {type(m).__name__} has stroke {m.get_stroke_width():.1f} < 4")
                for s in m.submobjects:
                    walk(s, small_ok)
            walk(top)

    # -- timing helpers (as in M01) -----------------------------------------------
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

    def roll_to(self, tracker, t, rel, speed=1.0, anims=(), minimum=0.5):
        """Advance a time tracker in step with the clock until t.start + rel (linear), with extra animations."""
        dt = max(minimum, t.start + rel - self.renderer.time)
        self.play(tracker.animate(rate_func=linear).set_value(tracker.get_value() + speed * dt), *anims, run_time=dt)

    def run_for(self, tracker, value, t, reserve=0.5, minimum=1.5):
        """Run a time tracker to value over the rest of the clip (linear)."""
        self.play(tracker.animate(rate_func=linear).set_value(value), run_time=max(minimum, t.remaining - reserve))

    # -- 3-D scene of the spinning body in N -------------------------------------
    def space_scene(self, view, sol, I, tt, kind="disk", L=dict(H=2.7, w=2.05, b3=1.55), body=True,
                    trail=True, labels=True, plane=False, theta_arc=False):
        H0 = np.linalg.norm(I * sol.sol(0.0)[9:])

        def get():
            return state(sol, I, tt.get_value())
        g = VGroup()
        if body:
            if kind == "disk":
                g.add(always_redraw(lambda: cylinder(view, get()[2], 1.05, 0.14)))
            else:
                g.add(always_redraw(lambda: cylinder(view, get()[2], 0.22, 1.05)))
        if plane:
            def fan():
                _, _, b3, wN, _ = get()
                pts = [view.p([0, 0, 0]), view.p(L["b3"] * b3), view.p(L["w"] * unit(wN)), view.p([0, 0, L["H"]])]
                P = hull2(np.array([p[:2] for p in pts]))
                m = Polygon(*[np.array([x, y, 0]) for x, y in P], stroke_width=0, fill_color=WHITE, fill_opacity=0.16)
                m.audit_ok = True
                return m
            g.add(always_redraw(fan))
        if trail:
            def tr():
                t1 = tt.get_value()
                ts = np.linspace(0, max(t1, 1e-3), max(2, int(t1 * 12) + 2))
                pts = [view.p(L["b3"] * state(sol, I, s)[2]) for s in ts]
                m = DashedVMobject(polyline(pts, B3C, 4), num_dashes=max(2, int(len(ts) / 2)))
                m.audit_ok = True
                for x in m:
                    x.audit_ok = True
                return m
            g.add(always_redraw(tr))
        g.add(vec3(view, [0, 0, L["H"]], HC, 9, 0.3))
        g.add(always_redraw(lambda: vec3(view, L["b3"] * get()[2], B3C, 7)))
        g.add(always_redraw(lambda: vec3(view, L["w"] * unit(get()[3]), OM, 7)))
        if theta_arc:
            def arc():
                b3 = get()[2]
                n = unit(np.cross([0, 0, 1.0], b3))
                m_ = unit(np.cross(n, [0, 0, 1.0]))
                th = np.arccos(np.clip(b3[2], -1, 1))
                pts = [view.p(1.2 * (np.cos(s) * np.array([0, 0, 1.0]) + np.sin(s) * m_)) for s in np.linspace(0, th, 24)]
                m = polyline(pts, WHITE, 5)
                m.audit_ok = True
                return m
            g.add(always_redraw(arc))

            def arc_lab():
                b3 = get()[2]
                n = unit(np.cross([0, 0, 1.0], b3))
                m_ = unit(np.cross(n, [0, 0, 1.0]))
                th = np.arccos(np.clip(b3[2], -1, 1))
                # inside the arc, on the bisector between H and b3
                lab = MathTex(r"\theta", font_size=MS, color=WHITE)
                lab.move_to(view.p(0.8 * (np.cos(th / 2) * np.array([0, 0, 1.0]) + np.sin(th / 2) * m_)))
                return lab
            g.add(always_redraw(arc_lab))
        if labels:
            g.add(lab3(view, [0, 0, L["H"]], r"\mathbf H", HC, side=UP))

            def wl():
                wN = unit(get()[3])
                tip = view.p(L["w"] * wN)
                dx = tip[0] - view.p([0, 0, L["w"]])[0]
                side = RIGHT if dx >= 0 else LEFT
                lab = MathTex(r"\boldsymbol\omega", font_size=MS, color=OM)
                place_label(lab, tip, side + 0.25 * UP, 0.12)
                return lab

            def bl():
                _, _, b3, wN, _ = get()
                tip = view.p(L["b3"] * b3)
                lab = MathTex(r"\mathbf b_3", font_size=MS, color=B3C)
                th = np.arccos(np.clip(b3[2], -1, 1))
                obst = [view.p(L["b3"] * np.array([np.sin(th) * np.cos(x), np.sin(th) * np.sin(x), np.cos(th)]))
                        for x in np.linspace(0, TAU, 90)]                                # the precession ring
                obst += [view.p([0, 0, z]) for z in np.linspace(0, L["H"] + 0.3, 30)]     # H and its label
                obst += [view.p(k * L["w"] * unit(wN)) for k in np.linspace(0, 1.15, 25)]  # omega and its label
                obst += [view.p(k * L["b3"] * b3) for k in np.linspace(0, 0.8, 15)]       # the b3 shaft
                if body:                                                                  # the rim of the disk
                    rr, hh_ = (1.05, 0.14) if kind == "disk" else (0.22, 1.05)
                    obst += [view.p(x) for x in np.vstack([ring(view, hh_ * b3, b3, rr), ring(view, -hh_ * b3, b3, rr)])]
                return free_spot(lab, tip, obst)
            g.add(always_redraw(wl), always_redraw(bl))
        return g

    def construct(self):
        self.intro()
        self.ch_shape()
        self.ch_body()
        self.ch_space()
        self.ch_cones()
        self.ch_stiff()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 2 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # a spinner sweeps a telescope around its spin axis (generic sketch)
        v = View(-75, 14)
        v.s, v.o = 1.0, np.array([-3.2, -1.6, 0])
        drum = cylinder(v, [0, 0, 1], 0.85, 0.45, fop=0.9)
        sax = DashedLine(v.p([0, 0, -1.4]), v.p([0, 0, 1.6]), color=GREY_B, stroke_width=4, dash_length=0.12)
        sax.audit_ok = True
        spin = spin_arc(v.p([0, 0, 1.25]), 0.45, GREEN, sw=6)
        spin.stretch(0.35, 1)
        cap = Text("spinner (sketch)", font_size=TS, color=GREY_B).move_to([1.0, -2.75, 0])
        slab = Text("spin axis", font_size=TS, color=GREY_B).move_to(v.p([0, 0, -1.4]) + np.array([1.2, 0.1, 0]))
        cone_ang = 62 * DEGREES
        ph = ValueTracker(-0.6 * PI)
        BL = 3.6

        def beam_dir(p):
            return np.array([np.sin(cone_ang) * np.cos(p), np.sin(cone_ang) * np.sin(p), np.cos(cone_ang)])

        beam = always_redraw(lambda: Line(v.p([0, 0, 0.3]), v.p(np.array([0, 0, 0.3]) + BL * beam_dir(ph.get_value())),
                                          color=YELLOW, stroke_width=6))

        def sweep_():
            ps = np.linspace(-0.6 * PI, ph.get_value(), 60)
            m = polyline([v.p(np.array([0, 0, 0.3]) + BL * beam_dir(p)) for p in ps], YELLOW, 5, 0.6)
            m.audit_ok = True
            return m
        sweep = always_redraw(sweep_)
        beam.audit_ok = True
        jup_c = v.p(np.array([0, 0, 0.3]) + BL * beam_dir(0.0)) + np.array([1.35, 0.05, 0])
        jup = VGroup(Circle(0.75, color="#d9a066", stroke_width=5, fill_color="#d9a066", fill_opacity=0.35).move_to(jup_c),
                     *[Line(jup_c + np.array([-np.sqrt(0.75 ** 2 - y * y), y, 0]), jup_c + np.array([np.sqrt(0.75 ** 2 - y * y), y, 0]),
                            color="#b07a45", stroke_width=4) for y in (-0.35, 0.0, 0.3)])
        jup.audit_ok = True
        for x in jup:
            x.audit_ok = True
        jl = Text("Jupiter", font_size=TS, color="#d9a066").next_to(jup, DOWN, buff=0.2)
        txt = ("Welcome to lesson three. Pioneer ten and eleven were spinning spacecraft. As each one turned, the spin "
               "swept a telescope around the spin axis, to build up images of Jupiter.")
        with self.S(txt, cite="M&C Ch. 1, pp. 6–7, Fig. 1.3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(drum), Create(sax), FadeIn(cap), FadeIn(slab), Create(spin), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeOut(card), FadeIn(jup), FadeIn(jl), Create(beam), run_time=0.8)
            self.remove(card)
            self.add(sweep)
            self.run_for(ph, 1.2 * PI, t, reserve=0.3)

        hold = Text("hard to disturb", font_size=TX, color=HC).move_to([3.6, 1.9, 0])
        Ha = arrow2(v.p([0, 0, 0.5]), v.p([0, 0, 2.0]), HC, 9, 0.3)
        Ha.audit_ok = True
        Hl = MathTex(r"\mathbf H", font_size=MS, color=HC).next_to(Ha.get_end(), LEFT, buff=0.15)
        txt = ("The book names one more reason to spin. The direction of a spinning body's angular momentum is hard to "
               "disturb. Today you see exactly how a symmetric spinner moves.")
        with self.S(txt, cite="M&C Ch. 1, p. 6; §3.3.3.1, p. 84") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(Ha), FadeIn(Hl)], keep=[drum, sax, spin, cap, slab, beam, sweep, jup, jl],
                      rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hold), run_time=1.0)
            self.play(ph.animate(rate_func=linear).set_value(1.9 * PI), run_time=max(1.0, t.remaining - 0.6))

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module two, lesson three. Lesson two gave you Euler's equations. Today you solve them "
               "exactly, for a symmetric body. In lesson four, this exact answer becomes a test for your simulator.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            for m in (beam, sweep):
                m.clear_updaters()
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=WHITE, scale_factor=1.08), run_time=1.4)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=WHITE, scale_factor=1.08), run_time=1.4)

        # recap of lesson 2 -----------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("A quick look back at lesson two. Euler's equations give the rate of change of omega. Without torque, "
               "the size of H and the energy stay constant. So H, seen in the body, moves where a sphere meets an "
               "ellipsoid. And with energy loss, only the major axis is stable.")
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eq. (3.81); §3.3.3, pp. 85–88, Eq. (3.85)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k, si in enumerate((1, 2, 4)):
                self.at(t, max(0.0, T[si][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ solve the symmetric spinner in closed form", font_size=MS),
            Tex(r"2 $\,\cdot\,$ give nutation rate (with sign), precession rate, nutation angle", font_size=MS),
            Tex(r"3 $\,\cdot\,$ explain why a spinning body is stiff", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, solve the motion of a symmetric spinner in closed form. "
               "Second, give the nutation rate with its sign, the precession rate, and the nutation angle. Third, "
               "explain why a spinning body is stiff.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["A symmetric spinner", "Seen from the body", "Seen from space", "Two rolling cones",
                        "Gyroscopic stiffness", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.3), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            if mob.width > cw - 0.25:
                mob.scale_to_fit_width(cw - 0.25)
                self.mark_small(mob)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])
        g = MathTex(r"I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times I\boldsymbol\omega + \boldsymbol\tau",
                    font_size=MS, color=YELLOW).move_to(mid(0))
        out.append(VGroup(g, cap(0, Text("Euler's equations", font_size=TS))))
        c = mid(1)
        v = View(38, 22)
        v.s, v.o = 1.35, c
        g = VGroup(Circle(radius=1.35, color=WHITE, stroke_width=4).move_to(c))
        d = v.dir()
        for path, col in [(p, C1) for p in family_path(LV_MINOR)] + [(p, C3) for p in family_path(LV_MAJOR)]:
            front = path @ d >= 0
            i, n = 0, len(path)
            while i < n - 1:
                j = i
                while j + 1 < n and front[j + 1] == front[i]:
                    j += 1
                seg = [v.p(x) for x in path[i:min(j + 2, n)]]
                if len(seg) >= 2:
                    g.add(polyline(seg, col, 5, 1.0 if front[i] else 0.25))
                i = j + 1
        g.audit_ok = True
        out.append(VGroup(g, cap(1, Text("sphere meets ellipsoid", font_size=TS))))
        c = mid(2)
        g = VGroup()
        for i, (col, name) in enumerate(((C1, "minor"), (C2, "intermediate"), (C3, "major"))):
            y = c[1] + 0.9 - 0.85 * i
            g.add(Line([c[0] - 1.0, y, 0], [c[0] + 0.6, y, 0], color=col, stroke_width=7))
        g.add(Dot([c[0] - 0.2, c[1] + 0.9 - 1.7 + 0.22, 0], radius=0.15, color=WHITE))
        out.append(VGroup(g, cap(2, Text("with loss: major axis", font_size=TS, color=C3))))
        return out

    # ==================================================================
    # 1 · A symmetric spinner
    # ==================================================================
    def ch_shape(self):
        h = self.heading("1 · A symmetric spinner")
        vl, vr = View(-62, 16), View(-62, 16)
        vl.s, vl.o = 1.0, np.array([-3.3, -0.4, 0])
        vr.s, vr.o = 1.0, np.array([3.3, -0.4, 0])
        tilt = unit([0.25, -0.15, 1.0])
        disk = cylinder(vl, tilt, 1.35, 0.17)
        pen = cylinder(vr, tilt, 0.28, 1.35)
        b3l = vec3(vl, 2.1 * tilt, B3C)
        b3r = vec3(vr, 2.1 * tilt, B3C)
        b3ll = lab3(vl, 2.1 * tilt, r"\mathbf b_3", B3C)
        b3rl = lab3(vr, 2.1 * tilt, r"\mathbf b_3", B3C)
        inert = MathTex(r"I = \mathrm{diag}(I_t,\ I_t,\ I_a)", font_size=MT).move_to([0, 2.25, 0])
        ob = VGroup(Text("oblate (coin)", font_size=TX, color=WHITE), MathTex(r"I_a > I_t", font_size=MS)
                    ).arrange(DOWN, buff=0.15).move_to([-3.3, -2.45, 0])
        pr = VGroup(Text("prolate (pencil)", font_size=TX, color=WHITE), MathTex(r"I_a < I_t", font_size=MS)
                    ).arrange(DOWN, buff=0.15).move_to([3.3, -2.45, 0])
        txt = ("Take a body with a symmetry axis, b three. Two of its principal moments are equal. That is the "
               "transverse moment. The third one, about b three, is the axial moment.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 87, 90") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(disk), GrowArrow(b3l), FadeIn(b3ll)], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(inert), run_time=1.2)
        with self.S("When the axial moment is the larger one, the body has an oblate shape, like a coin.",
                    cite="M&C Fig. 3.4, p. 94") as t:
            self.seq(t, [(FadeIn(ob), 1.0)])
        with self.S("When it is the smaller one, the body has a prolate shape, like a pencil.", cite="M&C Fig. 3.4, p. 94") as t:
            self.seq(t, [([FadeIn(pen), GrowArrow(b3r), FadeIn(b3rl), FadeIn(pr)], 1.2)])

        disc_note = VGroup(Text("spin-stabilized spacecraft:", font_size=TX, color=GREY_B),
                           Text("often more like a disc", font_size=TX, color=YELLOW),
                           Text("spin axis = major axis", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.15)
        disc_note.move_to([3.3, -0.2, 0])
        txt = ("Spin stabilized spacecraft are often designed more like a disc than a pencil. Then the spin axis is the "
               "major axis, the one that stays stable with energy loss.")
        with self.S(txt, cite="M&C §3.3.3.2, p. 88") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(disc_note[0])], keep=[h, disk, b3l, b3ll, inert, ob], rt=1.0)
            self.play(FadeIn(disc_note[1]), Indicate(disk, color=WHITE, scale_factor=1.05), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(disc_note[2]), run_time=1.0)

        vw = View(-62, 16)
        vw.s, vw.o = 1.0, np.array([3.3, -0.5, 0])
        wax = unit([0.0, -0.5, 1.0])
        wheel = cylinder(vw, wax, 1.2, 0.2, color=HC, fill=GREY_D, fop=0.7)
        hub = cylinder(vw, wax, 0.25, 0.45, color=HC, fill=GREY_C, fop=1.0)
        wsa = vec3(vw, 1.7 * wax, B3C)
        wsl = lab3(vw, 1.7 * wax, r"\text{spin axis}", B3C)
        wcap = Text("ideal reaction wheel", font_size=TX, color=HC).move_to([3.3, -2.5, 0])
        txt = ("An ideal reaction wheel is such a symmetric body too. Its spin axis is the symmetry axis.")
        with self.S(txt, cite="M&C §3.3.5.1, p. 100") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(wheel), FadeIn(hub), FadeIn(wcap)], keep=[h, disk, b3l, b3ll, inert, ob], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(wsa), FadeIn(wsl), run_time=1.0)

        # omega on the disk: its part along b3 and the transverse part
        v = View(-62, 16)
        v.s, v.o = 1.15, np.array([LX, -0.9, 0])
        b3 = np.array([0, 0, 1.0])
        disk2 = cylinder(v, b3, 1.5, 0.17)
        sc = 2.9
        wv = sc * W_OB / np.linalg.norm(W_OB)
        w3v = np.array([0, 0, wv[2]])
        wpv = np.array([wv[0], 0, 0])
        b3a = vec3(v, [0, 0, 2.3], B3C)
        b3lb = lab3(v, [0, 0, 2.3], r"\mathbf b_3", B3C, side=UP)
        wa = vec3(v, wv, OM)
        wla = lab3(v, wv, r"\boldsymbol\omega", OM, side=RIGHT)
        comp = VGroup(DashedLine(v.p(wv), v.p(w3v), color=WP, stroke_width=5, dash_length=0.12),
                      DashedLine(v.p(wv), v.p(wpv), color=B3C, stroke_width=5, dash_length=0.12))
        for x in comp:
            x.audit_ok = True
        w3l = MathTex(r"\omega_3", font_size=MS, color=B3C).next_to(v.p(w3v), LEFT, buff=0.15)
        wpa = vec3(v, wpv, WP)
        wpl = MathTex(r"\boldsymbol\omega_\perp", font_size=MS, color=WP).next_to(v.p(wpv), DOWN, buff=0.2)
        q = VGroup(Text("Which part of omega", font_size=TX, color=YELLOW),
                   Text("stays constant?", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.15).move_to([RX, 1.6, 0])
        with self.S("Before I show it. Which part of omega stays constant?", tone="question") as t:
            self.swap([FadeIn(disk2), GrowArrow(b3a), FadeIn(b3lb), GrowArrow(wa), FadeIn(wla)], keep=[h], rt=1.2)
            self.seq(t, [([Create(comp), FadeIn(w3l), GrowArrow(wpa), FadeIn(wpl), FadeIn(q)], 1.2)])
        self.wait(PAUSE)

        e3 = MathTex(r"\dot\omega_3 = 0", font_size=60, color=B3C).move_to([RX, 0.2, 0])
        pair = VGroup(MathTex(r"\dot\omega_1 = -\lambda\,\omega_2", font_size=MT, color=WP),
                      MathTex(r"\dot\omega_2 = \phantom{-}\lambda\,\omega_1", font_size=MT, color=WP)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([RX, -1.75, 0])
        txt = ("It is omega three, the part along the symmetry axis. Write Euler's equations for this body. The third "
               "equation says that omega three never changes. The other two form a simple pair.")
        with self.S(txt, cite="M&C §3.3.4.1, p. 90, Eqs. (3.94a–c)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(w3l, color=B3C, scale_factor=1.3), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeOut(q), FadeIn(e3), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(pair), run_time=1.2)

        # the rate plot
        row = MathTex(r"\dot\omega_1 = -\lambda\,\omega_2,\qquad \dot\omega_2 = \lambda\,\omega_1,\qquad \dot\omega_3 = 0",
                      font_size=MS).move_to([0, 2.3, 0])
        nums = MathTex(r"I_t = 10,\ \ I_a = 18\ \mathrm{kg\,m^2};\qquad \omega(0) = (0.6,\ 0,\ 0.5)\ \mathrm{rad/s}",
                       font_size=MS, color=GREY_B).move_to([0, 1.5, 0])
        ax = Axes(x_range=[0, PLOT_T, 10], y_range=[-0.7, 0.7, 0.7], x_length=10.0, y_length=3.2, tips=False,
                  axis_config={"stroke_width": 4, "color": GREY_B, "include_ticks": False}).move_to([-0.5, -0.9, 0])
        cols = (WP, W2C, B3C)
        curves = [polyline([ax.c2p(x, y) for x, y in zip(_tp, W_PLOT[i])], cols[i], 6) for i in range(3)]
        names = [r"\omega_1", r"\omega_2", r"\omega_3"]
        ends = [W_PLOT[i][-1] for i in range(3)]
        assert min(abs(ends[0] - ends[1]), abs(ends[1] - ends[2]), abs(ends[0] - ends[2])) > 0.3
        leg = VGroup(*[MathTex(names[i], font_size=MS, color=cols[i]).next_to(ax.c2p(PLOT_T, ends[i]), RIGHT, buff=0.2)
                       for i in range(3)])
        ylab = VGroup(MathTex("0.6", font_size=MS).next_to(ax.c2p(0, 0.6), LEFT, buff=0.15),
                      MathTex("-0.6", font_size=MS).next_to(ax.c2p(0, -0.6), LEFT, buff=0.15))
        ticks = VGroup(*[Line(ax.c2p(0, y) + 0.1 * LEFT, ax.c2p(0, y) + 0.1 * RIGHT, color=GREY_B, stroke_width=4)
                         for y in (0.6, -0.6)])
        xlab = MathTex(r"t = 40\ \mathrm{s}", font_size=MS, color=GREY_B).next_to(ax.c2p(PLOT_T, -0.7), DOWN, buff=0.12)
        xlab.align_to(ax.c2p(PLOT_T, 0), RIGHT)
        txt = ("Let's compute it. The transverse moment is ten, the axial moment is eighteen. Omega one starts at zero "
               "point six, and omega three at zero point five. Omega three stays flat. Omega one and omega two swing "
               "like a cosine and a sine, with the same size.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(row), FadeIn(nums)], keep=[h], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(ax), FadeIn(ylab), FadeIn(ticks), FadeIn(xlab), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(curves[2]), FadeIn(leg[2]), run_time=1.5)
            self.at(t, T[4][0])
            self.play(Create(curves[0]), Create(curves[1]), FadeIn(leg[:2]), run_time=2.5)
            with self.key_after(t, "With two equal moments, omega three is constant. Only the transverse part of "
                                   "omega moves.", cite="M&C §3.3.4.1, pp. 90–91, Eqs. (3.94c), (3.97), (3.100)") as t2:
                self.seq(t2, [(Circumscribe(curves[2], color=B3C, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 2 · Seen from the body
    # ==================================================================
    def top_view(self, c, sol, tt, speed, R=1.35, axes_labels=True):
        """Looking down +b3: b1 right, b2 up, b3 toward you; omega_perp turns as integrated."""
        c = np.asarray(c, float)
        g = VGroup(arrow2(c, c + 1.9 * RIGHT, GREYN, 5, 0.22), arrow2(c, c + 1.9 * UP, GREYN, 5, 0.22))
        if axes_labels:
            g.add(MathTex(r"\mathbf b_1", font_size=MS, color=GREYN).next_to(c + 1.9 * RIGHT, DOWN, buff=0.15),
                  MathTex(r"\mathbf b_2", font_size=MS, color=GREYN).next_to(c + 1.9 * UP, LEFT, buff=0.15))
        dot3 = VGroup(Circle(0.17, color=B3C, stroke_width=5).move_to(c), Dot(c, radius=0.07, color=B3C))
        circ = DashedVMobject(Circle(R, color=WP, stroke_width=4).move_to(c), num_dashes=36)
        for x in list(g[:2]) + [circ, *circ]:
            x.audit_ok = True
        g.add(circ, dot3)

        def wp():
            w = sol.sol(speed * tt.get_value())[9:]
            d = np.array([w[0], w[1], 0]) / np.hypot(w[0], w[1])
            ar = arrow2(c, c + R * d, WP, 8, 0.28)
            ar.audit_ok = True
            return ar
        return g, always_redraw(wp)

    def ch_body(self):
        h = self.heading("2 · Seen from the body")
        c = np.array([LX + 0.3, -0.45, 0])
        tt = ValueTracker(0.0)
        SPD = 3.0
        base, wp = self.top_view(c, SOL_OB, tt, SPD)
        b3n = MathTex(r"\mathbf b_3\ \text{toward you}", font_size=MS, color=B3C).move_to([LX + 0.3, -2.75, 0])
        _rh_pts = [c + 1.7 * np.array([np.cos(a_), np.sin(a_), 0]) for a_ in np.linspace(1.0 * PI, 1.6 * PI, 30)]

        def wpl_():
            w = SOL_OB.sol(SPD * tt.get_value())[9:]
            d = np.array([w[0], w[1], 0]) / np.hypot(w[0], w[1])
            tip = c + 1.35 * d
            lab = MathTex(r"\boldsymbol\omega_\perp", font_size=MS, color=WP)
            obst = seg_pts(c, c + 1.9 * RIGHT) + seg_pts(c, c + 1.9 * UP) + seg_pts(c, c + 1.1 * d)
            obst += [c + 1.35 * np.array([np.cos(a_), np.sin(a_), 0]) for a_ in np.linspace(0, TAU, 72)]
            obst += box_pts(base[2]) + box_pts(base[3]) + box_pts(b3n) + _rh_pts
            return free_spot(lab, tip, obst)
        wpl = always_redraw(wpl_)
        info = VGroup(MathTex(r"\boldsymbol\omega_\perp = (\omega_1,\ \omega_2)", font_size=MS, color=WP),
                      MathTex(r"\|\boldsymbol\omega_\perp\| = \text{const}", font_size=MS),
                      MathTex(r"\text{rate } \lambda:\ \text{body nutation rate}", font_size=MS, color=YELLOW)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX + 0.3, 1.0, 0])
        spd = Text("motion 3x faster", font_size=TS, color=GREY_B).move_to([RX + 0.3, -2.6, 0])
        txt = ("Now ride along with the body. Look down the symmetry axis. Omega perp, the transverse part, does not "
               "change its length.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 90–91, Eqs. (3.97), (3.100)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(base), FadeIn(wp), FadeIn(b3n), FadeIn(wpl), FadeIn(spd)], rt=1.2)
            self.roll_to(tt, t, T[2][0])
            self.play(FadeIn(info[0]), FadeIn(info[1]), tt.animate(rate_func=linear).set_value(tt.get_value() + 1.0),
                      run_time=1.0)
            self.roll_to(tt, t, t.duration - 0.05)
        txt = "Omega perp turns around b three at a steady rate. This rate is the body nutation rate. The lesson calls it lambda."
        with self.S(txt, cite="M&C §3.3.4.1, pp. 90–91") as t:
            T = self.sent_times(t, txt)
            self.roll_to(tt, t, T[1][0])
            self.play(FadeIn(info[2]), tt.animate(rate_func=linear).set_value(tt.get_value() + 1.0), run_time=1.0)
            self.roll_to(tt, t, t.duration - 0.4)

        sign = VGroup(MathTex(r"\lambda > 0:", font_size=MS, color=YELLOW),
                      Text("right-handed about +b3", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.2)
        sign.move_to([RX, 1.5, 0])
        rh = spin_arc(c, 1.7, YELLOW, sw=6, start=1.0 * PI, span=0.6 * PI)
        mc = MathTex(r"\text{M\&C: } \omega_p = -\lambda", font_size=MS, color=RED).move_to([RX, 0.0, 0])
        d5 = Text("find lambda: D5", font_size=TX, color=YELLOW).move_to([RX, -1.2, 0])
        txt = ("Lambda is positive when omega perp turns right handed about plus b three. Here is a trap. The book's "
               "rate, omega p, has the opposite sign. So always state your convention. Finding lambda itself is "
               "derivation D five.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 90–91") as t:
            T = self.sent_times(t, txt)
            wp.clear_updaters()
            self.swap([FadeIn(sign), Create(rh)], keep=[h, base, wp, b3n, wpl, spd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(mc), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(d5), run_time=1.0)

        # oblate and prolate side by side, same spin
        cL, cR = np.array([-3.4, -0.55, 0]), np.array([3.4, -0.55, 0])
        tt2 = ValueTracker(0.0)
        bL, wL = self.top_view(cL, SOL_OB, tt2, SPD, R=1.3)
        bR, wR = self.top_view(cR, SOL_PR, tt2, SPD, R=1.3)
        sL = spin_arc(cL, 0.5, B3C, sw=6, start=0.6 * PI, span=1.3 * PI)
        sR = spin_arc(cR, 0.5, B3C, sw=6, start=0.6 * PI, span=1.3 * PI)
        tL = VGroup(Text("oblate", font_size=TX), MathTex(r"\omega_3 > 0", font_size=MS, color=B3C)
                    ).arrange(RIGHT, buff=0.3).move_to(cL + np.array([0, 2.75, 0]))
        tR = VGroup(Text("prolate", font_size=TX), MathTex(r"\omega_3 > 0", font_size=MS, color=B3C)
                    ).arrange(RIGHT, buff=0.3).move_to(cR + np.array([0, 2.75, 0]))
        assert W_OB[2] > 0 and W_PR[2] > 0
        txt = "Both bodies spin the same way. Does omega perp turn the same way?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(bL), FadeIn(bR), FadeIn(wL), FadeIn(wR), FadeIn(tL), FadeIn(tR)], keep=[h], rt=1.2)
            self.seq(t, [([Create(sL), Create(sR)], 1.2)])
        self.wait(PAUSE)

        same = Text("with the spin", font_size=TX, color=YELLOW).move_to(cL + np.array([0, -2.35, 0]))
        opp = Text("against the spin", font_size=TX, color=RED).move_to(cR + np.array([0, -2.35, 0]))
        txt = ("No. For the oblate body, omega perp turns with the spin. For the prolate body, it turns against it. So "
               "lambda has the sign of omega three for an oblate body, and the opposite sign for a prolate one.")
        with self.S(txt, cite="M&C §3.3.4.1, p. 91") as t:
            T = self.sent_times(t, txt)
            self.roll_to(tt2, t, T[1][0])
            self.play(FadeIn(same), tt2.animate(rate_func=linear).set_value(tt2.get_value() + 1.0), run_time=1.0)
            self.roll_to(tt2, t, T[2][0])
            self.play(FadeIn(opp), tt2.animate(rate_func=linear).set_value(tt2.get_value() + 1.0), run_time=1.0)
            self.roll_to(tt2, t, t.duration - 0.4)
            with self.key_after(t, "Seen from the body, omega perp circles b three at a constant rate. Its direction "
                                   "relative to the spin depends on the shape.", cite="M&C §3.3.4.1, pp. 90–91") as t2:
                for m in (wL, wR):
                    m.clear_updaters()
                self.seq(t2, [([Circumscribe(same, color=YELLOW, stroke_width=5, buff=0.12),
                                Circumscribe(opp, color=RED, stroke_width=5, buff=0.12)], 2.0)])

        c3 = np.array([LX + 0.3, -0.45, 0])
        tt3 = ValueTracker(0.0)
        b3_, w3_ = self.top_view(c3, SOL_NEG, tt3, SPD)
        s3 = spin_arc(c3, 0.5, B3C, cw=True, sw=6, start=0.4 * PI, span=1.3 * PI)
        tq = VGroup(Text("coin", font_size=TX), MathTex(r"\omega_3 < 0", font_size=MS, color=B3C)
                    ).arrange(RIGHT, buff=0.3).move_to([RX, 1.6, 0])
        qq = MathTex(r"\text{sign of } \lambda\,?", font_size=56, color=YELLOW).move_to([RX, 0.4, 0])
        with self.S("Time for a quick check. A coin spins with negative omega three. What sign has lambda?",
                    tone="question") as t:
            self.swap([FadeIn(b3_), FadeIn(w3_), Create(s3), FadeIn(tq), FadeIn(qq)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        neg = MathTex(r"\lambda < 0", font_size=60, color=YELLOW).move_to([RX, 0.4, 0])
        rule = Text("coin: same sign as the spin", font_size=TX, color=YELLOW).move_to([RX, -0.8, 0])
        txt = "Negative. For a coin, lambda has the sign of omega three, so omega perp turns with the spin."
        with self.S(txt, cite="M&C §3.3.4.1, p. 91") as t:
            T = self.sent_times(t, txt)
            self.play(ReplacementTransform(qq, neg), tt3.animate(rate_func=linear).set_value(1.0), run_time=1.0)
            self.roll_to(tt3, t, T[1][0], anims=[FadeIn(rule)])
            self.roll_to(tt3, t, t.duration - 0.3)
            w3_.clear_updaters()

    # ==================================================================
    # 3 · Seen from space
    # ==================================================================
    def ch_space(self):
        h = self.heading("3 · Seen from space")
        v = View(-62, 16)
        L = dict(H=2.7, w=2.05, b3=1.55)
        pts = [[0, 0, L["H"]], [0, 0, -0.5]]
        for s in np.linspace(0, 6.0, 40):
            A, _, b3, wN, _ = state(SOL_OB, I_OB, s)
            pts += [L["b3"] * b3, L["w"] * unit(wN)] + list(ring(v, 0.14 * b3, b3, 1.05)) + list(ring(v, -0.14 * b3, b3, 1.05))
        v.fit(pts, (CX0, -0.6, CY0 + 0.1, CY1 - 0.6), pad=0.35, smax=1.45)
        tt = ValueTracker(0.0)
        scene = self.space_scene(v, SOL_OB, I_OB, tt, plane=True, trail=False)
        fixed = Text("fixed in space", font_size=TS, color=HC).next_to(v.p([0, 0, L["H"]]), RIGHT, buff=0.35).shift(0.1 * UP)
        one = VGroup(Text("b3, omega, H:", font_size=TX), Text("always in one plane", font_size=TX, color=YELLOW)
                     ).arrange(DOWN, buff=0.15).move_to([RX + 0.4, 1.4, 0])
        why = Text("why: lesson exercise", font_size=TX, color=GREY_B).move_to([RX + 0.4, 0.2, 0])
        txt = ("Now step outside, into inertial space. Without torque, H is fixed. And at every moment, b three, "
               "omega and H lie in one plane. The reason is a short exercise in the lesson.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58); §3.3.4.1, p. 91") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(scene[0]), FadeIn(scene[2:])], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(fixed), Indicate(scene[2], color=HC, scale_factor=1.05), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(scene[1]), FadeIn(one), run_time=1.2)
            self.bring_to_front(*scene[2:])
            self.at(t, T[3][0])
            self.play(FadeIn(why), run_time=1.0)

        split = MathTex(r"\boldsymbol\omega = \dot\phi\,\hat{\mathbf h} + \dot\psi\,\mathbf b_3", font_size=60)
        split.move_to([RX + 0.4, -1.1, 0])
        split[0][0].set_color(OM)
        split[0][3:5].set_color(HC)
        split[0][-2:].set_color(B3C)
        const = MathTex(r"\dot\phi,\ \dot\psi\ \text{constant}", font_size=MS).move_to([RX + 0.4, -2.3, 0])
        txt = "So omega splits into two parts. One part is along H, and one is along b three. Both rates are constant."
        with self.S(txt, cite="M&C §3.3.4.1, p. 92") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(split), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(const), run_time=1.0)

        txt = ("In plain words, the body does two turns at once. It turns about the fixed H, and about its own "
               "symmetry axis.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 92–93", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.at(t, T[1][0])
            self.play(Indicate(split[0][3:5], color=HC, scale_factor=1.3), run_time=1.2)
            self.play(Indicate(split[0][-2:], color=B3C, scale_factor=1.3), run_time=1.2)

        trail = self.space_scene(v, SOL_OB, I_OB, tt, body=False, labels=False, plane=False)[0]
        names = VGroup(MathTex(r"\dot\phi:\ \text{inertial precession rate}", font_size=MS, color=YELLOW),
                       Text("M&C: inertial nutation rate", font_size=TS, color=RED),
                       Text("find it: derivation D6", font_size=TX, color=YELLOW)
                       ).arrange(DOWN, buff=0.35).move_to([RX, 0.9, 0])
        txt = ("Watch what that means. The body turns about the fixed H, and b three sweeps a cone around it. The "
               "course calls this rate the inertial precession rate. The book calls the same rate the inertial "
               "nutation rate. Finding it is derivation D six.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 92–93") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(trail)], keep=[h, scene, fixed, split], rt=0.8)
            self.play(tt.animate(rate_func=linear).set_value(T[2][0] - 1.0), run_time=T[2][0] - 1.0)
            self.play(FadeIn(names[0]), tt.animate(rate_func=linear).set_value(tt.get_value() + 1.5), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(names[1]), tt.animate(rate_func=linear).set_value(tt.get_value() + 1.5), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(names[2]), run_time=1.0)

        qt = VGroup(Text("Does the tilt of b3", font_size=TX, color=YELLOW),
                    Text("change?", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.15).move_to([RX + 0.4, 1.0, 0])
        with self.S("Before I show it. Does the tilt of b three change?", tone="question") as t:
            self.swap([FadeIn(qt)], keep=[h, scene, fixed, trail], rt=1.0)
        self.wait(PAUSE)

        _g = self.space_scene(v, SOL_OB, I_OB, tt, body=False, labels=False, trail=False, theta_arc=True)
        arc, thl = _g[-2], _g[-1]
        cosf = MathTex(r"\cos\theta = \frac{I_a\,\omega_3}{\|\mathbf H\|}", font_size=60).move_to([RX + 0.4, -0.6, 0])
        nam = Text("nutation angle: constant", font_size=TX, color=YELLOW).move_to([RX + 0.4, 1.0, 0])
        txt = ("No. The angle between b three and H stays constant. It is the nutation angle, theta. Its cosine is the "
               "axial moment times omega three, divided by the size of H.")
        with self.S(txt, cite="M&C §3.3.4.1, p. 92, Eqs. (3.106), (3.107)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qt), run_time=0.5)
            self.play(FadeIn(arc), FadeIn(thl), FadeIn(nam), run_time=0.8)
            self.play(tt.animate(rate_func=linear).set_value(tt.get_value() + max(1.5, T[2][0] - 1.2)),
                      run_time=max(1.5, T[2][0] - 1.2))
            self.at(t, T[2][0])
            self.play(Write(cosf), run_time=2.0)

        work = VGroup(MathTex(r"\|\mathbf H\| = \|I\boldsymbol\omega\| = " + fnum(HN_OB), font_size=MS),
                      MathTex(r"\cos\theta = \frac{18 \cdot 0.5}{" + fnum(HN_OB) + "} = " + fnum(COS_TH), font_size=MS),
                      MathTex(r"\theta = " + f"{np.degrees(TH_OB):.1f}" + r"^\circ", font_size=60, color=YELLOW)
                      ).arrange(DOWN, buff=0.35).move_to([RX + 0.4, -0.05, 0])
        txt = ("Let's compute it. H has a size of ten point eight two. The cosine is eighteen times zero point five, "
               "divided by that. That is zero point eight three, so theta is thirty three point seven degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(work[0])], keep=[h, scene, fixed, trail, arc, thl], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(work[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(work[2]), run_time=1.2)

        trap = VGroup(MathTex(r"\theta = \angle(\mathbf b_3, \mathbf H)", font_size=MS, color=YELLOW),
                      MathTex(r"\angle(\mathbf b_3, \boldsymbol\omega) \ne \theta", font_size=MS, color=RED),
                      Text("(body cone angle)", font_size=TS, color=RED),
                      MathTex(r"\omega_3 < 0\ \Rightarrow\ \theta > 90^\circ", font_size=MS)
                      ).arrange(DOWN, buff=0.3)
        trap[2].shift(0.15 * UP)
        trap.move_to([RX + 0.2, 0.4, 0])
        txt = ("Careful. Theta is not the angle between omega and b three. That one is the body cone angle, and in general "
               "it is different. And when omega three is negative, theta is larger than ninety degrees.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 92–93, Eqs. (3.106), (3.114)") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[h, scene, fixed, trail, arc, thl], rt=0.5)
            self.play(FadeIn(trap[0]), run_time=0.7)
            self.play(FadeIn(trap[1:3]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(trap[3]), run_time=1.0)

        con = VGroup(VGroup(Text("H not along", font_size=TX), Text("a principal axis", font_size=TX)).arrange(DOWN, buff=0.12),
                     Text("nutation", font_size=44, color=YELLOW),
                     Text("(the aerospace meaning)", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.35)
        con.move_to([RX + 0.2, 0.4, 0])
        txt = ("This motion has a name. H is not along a principal axis, and aerospace engineers call the result "
               "nutation. Other fields of mechanics use the word differently.")
        with self.S(txt, cite="M&C §3.3.3.1, p. 85 and footnote 7") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[h, scene, fixed, trail, arc, thl], rt=1.0)
            self.roll_to(tt, t, T[1][0])
            self.play(FadeIn(con[0]), FadeIn(con[1]), tt.animate(rate_func=linear).set_value(tt.get_value() + 1.2),
                      run_time=1.2)
            self.roll_to(tt, t, T[2][0])
            self.play(FadeIn(con[2]), tt.animate(rate_func=linear).set_value(tt.get_value() + 1.0), run_time=1.0)
            self.roll_to(tt, t, t.duration - OVL - 0.05)
            with self.key_after(t, "In space, H stays fixed, and b three cones around it at the constant nutation "
                                   "angle.", cite="M&C §3.3.4.1, pp. 91–93") as t2:
                self.seq(t2, [(tt.animate(rate_func=linear).set_value(tt.get_value() + 3.0), 3.0)])

    # ==================================================================
    # 4 · Two rolling cones
    # ==================================================================
    def cones_scene(self, v, sol, I, tt, beta, alpha, Lc=2.6):
        def get():
            return state(sol, I, tt.get_value())
        space = cone(v, [0, 0, 1.0], alpha, Lc, HC)
        body = always_redraw(lambda: cone(v, get()[2], beta, Lc, B3C, fop=0.14))
        Hax = vec3(v, [0, 0, Lc * 1.12], HC, 8, 0.28)
        b3ax = always_redraw(lambda: vec3(v, Lc * np.cos(beta) * 1.05 * get()[2], B3C, 6))
        wl = always_redraw(lambda: vec3(v, Lc * 1.08 * unit(get()[3]), OM, 8, 0.28))
        Hl = lab3(v, [0, 0, Lc * 1.12], r"\mathbf H", HC, side=UP)

        def wlab():
            _, _, b3, wN, _ = get()
            wN = unit(wN)
            tip = v.p(Lc * 1.08 * wN)
            lab = MathTex(r"\boldsymbol\omega", font_size=MS, color=OM)
            obst = [v.p(x) for x in ring(v, Lc * np.cos(beta) * b3, b3, Lc * np.sin(beta), 90)]          # body-cone rim
            obst += [v.p(x) for x in ring(v, Lc * np.cos(alpha) * np.array([0, 0, 1.0]), [0, 0, 1.0],
                                            Lc * np.sin(alpha), 90)]                                      # space-cone rim
            obst += [v.p([0, 0, z]) for z in np.linspace(0, Lc * 1.35, 30)]                               # H and its label
            obst += [v.p(k * Lc * np.cos(beta) * 1.05 * b3) for k in np.linspace(0, 1, 20)]               # b3 axis
            obst += [v.p(k * Lc * 1.08 * wN) for k in np.linspace(0, 0.9, 20)]                            # omega shaft
            return free_spot(lab, tip, obst)
        return VGroup(space, body, Hax, b3ax, wl, Hl, always_redraw(wlab))

    def ch_cones(self):
        h = self.heading("4 · Two rolling cones")
        v = View(-62, 16)
        Lc = 2.6
        pts = []
        for s in np.linspace(0, 6.0, 30):
            b3 = state(SOL_OB, I_OB, s)[2]
            c = Lc * np.cos(BETA_OB) * b3
            pts += list(ring(v, c, b3, Lc * np.sin(BETA_OB), 24))
        pts += [[0, 0, Lc * 1.15], [0, 0, 0]]
        v.fit(pts, (CX0, 0.6, CY0, CY1 - 0.6), pad=0.3, smax=1.6)
        tt = ValueTracker(0.0)
        sc = self.cones_scene(v, SOL_OB, I_OB, tt, BETA_OB, ALPHA_OB, Lc)
        space, body, Hax, b3ax, wl, Hl, wlab = sc
        lab_b = Text("body cone: fixed in B", font_size=TX, color=B3C).move_to([RX, 1.6, 0])
        lab_s = Text("space cone: fixed in N", font_size=TX, color=HC).move_to([RX, 0.7, 0])
        lab_w = Text("they touch along omega", font_size=TX, color=OM).move_to([RX, -0.2, 0])
        obl = Text("oblate", font_size=TX, color=GREY_B).move_to([RX, 2.4, 0])
        txt = ("Here is the whole motion in one picture. Around b three sits the body cone, fixed in the body. Around H "
               "sits the space cone, fixed in space. They touch along omega.")
        with self.S(txt, cite="M&C §3.3.4.1, p. 93; Fig. 3.4, p. 94") as t:
            T = self.sent_times(t, txt)
            old_h = self._headings[-2]                     # chapter 3 heading: fade it out before the new one comes in
            self.swap([FadeIn(obl), FadeIn(Hax), FadeIn(Hl)], keep=[old_h], rt=0.8)
            self.play(FadeOut(old_h), run_time=0.4)
            self.play(FadeIn(h), run_time=0.5)
            self.at(t, T[1][0])
            self.play(FadeIn(body), FadeIn(b3ax), FadeIn(lab_b), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(space), FadeIn(lab_s), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(wl), FadeIn(wlab), FadeIn(lab_w), run_time=1.0)

        roll = Text("rolls without slipping", font_size=TX, color=YELLOW).move_to([RX, -1.1, 0])
        txt = ("As the body turns, its cone rolls on the space cone, without slipping. The contact line is omega, the "
               "axis the body turns about at that moment.")
        with self.S(txt, cite="M&C §3.3.4.1, p. 93") as t:
            self.play(FadeIn(roll), run_time=0.8)
            self.run_for(tt, max(1.5, t.remaining - 0.4), t, reserve=0.4)
        q = VGroup(Text("pencil shape:", font_size=TX, color=YELLOW), Text("where is the space cone?", font_size=TX,
                                                                          color=YELLOW)).arrange(DOWN, buff=0.15)
        q.move_to([RX, -1.6, 0])
        with self.S("Time for a quick check. For a pencil shape, where is the space cone?", tone="question") as t:
            for m in (body, b3ax, wl, wlab):
                m.clear_updaters()
            self.swap([FadeIn(q)], keep=[h, obl, space, body, Hax, b3ax, wl, Hl, wlab, lab_b, lab_s],
                      rt=1.0)
        self.wait(QPAUSE)

        v2 = View(-62, 16)
        pts = []
        for s in np.linspace(0, 15.0, 30):
            b3 = state(SOL_PR, I_PR, s)[2]
            c = Lc * np.cos(BETA_PR) * b3
            pts += list(ring(v2, c, b3, Lc * np.sin(BETA_PR), 24))
        pts += [[0, 0, Lc * 1.15], [0, 0, 0]]
        v2.fit(pts, (CX0, 0.6, CY0, CY1 - 0.6), pad=0.3, smax=1.6)
        tt2 = ValueTracker(0.0)
        sc2 = self.cones_scene(v2, SOL_PR, I_PR, tt2, BETA_PR, ALPHA_PR, Lc)
        prl = Text("prolate", font_size=TX, color=GREY_B).move_to([RX, 2.4, 0])
        out = Text("space cone outside", font_size=TX, color=HC).move_to([RX, 1.2, 0])
        was = VGroup(Text("coin (oblate):", font_size=TX, color=GREY_B),
                     Text("Check yourself, question 2", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.15)
        was.move_to([RX, 0.1, 0])
        spd = Text("motion 2.5x faster", font_size=TS, color=GREY_B).move_to([RX, -2.6, 0])
        txt = ("Outside. For a prolate body, the space cone rolls on the outside of the body cone. For a coin, see "
               "check yourself, question two, in the lesson.")
        with self.S(txt, cite="M&C §3.3.4.1, p. 94, Fig. 3.4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sc2), FadeIn(prl), FadeIn(out), FadeIn(spd)], keep=[h], rt=1.2)
            self.roll_to(tt2, t, T[2][0], speed=2.5)
            self.play(FadeIn(was), tt2.animate(rate_func=linear).set_value(tt2.get_value() + 2.5), run_time=1.0)
            self.roll_to(tt2, t, t.duration - OVL - 0.05, speed=2.5)
            with self.key_after(t, "The body cone rolls on the space cone, and they touch along omega.",
                                cite="M&C §3.3.4.1, pp. 93–94") as t2:
                self.roll_to(tt2, t2, t2.duration - 0.4, speed=2.5)

        # the closed form: three rotations, order left to the learner
        tiles = VGroup(*[VGroup(RoundedRectangle(width=3.6, height=1.25, corner_radius=0.2, color=col, stroke_width=5),
                                MathTex(tex, font_size=MS, color=col))
                         for tex, col in ((r"R(\mathbf b_3,\ \dot\psi\, t)", B3C), (r"A(0)", WHITE),
                                          (r"R(\hat{\mathbf h}_N,\ \dot\phi\, t)", HC))])
        for tl in tiles:
            tl[1].move_to(tl[0])
        tiles[1].move_to([0.0, 1.2, 0])          # A(0) alone at the top: no left-to-right product reading
        tiles[0].move_to([-2.6, -0.45, 0])
        tiles[2].move_to([2.6, -0.45, 0])
        fixedB = Text("axis fixed in B", font_size=TX, color=B3C).next_to(tiles[0], DOWN, buff=0.25)
        fixedN = Text("axis fixed in N", font_size=TX, color=HC).next_to(tiles[2], DOWN, buff=0.25)
        top = Text("A(t) = a product of three rotations", font_size=TX).move_to([0, 2.4, 0])
        init = Text("initial attitude", font_size=TS, color=GREY_B).next_to(tiles[1], RIGHT, buff=0.3)
        txt = ("This picture also gives the closed form. Both turns run at constant rates, about axes that stay fixed. "
               "One axis is b three, fixed in the body. The other is H, fixed in space. Together with the initial "
               "attitude, the attitude is a product of three rotations.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 91–92") as t:
            T = self.sent_times(t, txt)
            for m in sc2:
                m.clear_updaters()
            self.swap([FadeIn(top)], keep=[h], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tiles[0]), FadeIn(fixedB), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(tiles[2]), FadeIn(fixedN), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(tiles[1]), FadeIn(init), run_time=1.0)

        order = Text("three factors, order = ?  (your task)", font_size=TX, color=YELLOW).move_to([0, -2.05, 0])
        grader = Text("check: numerical run, 1000 s ≈ 17 min", font_size=TX, color=GREY_B).move_to([0, -2.7, 0])
        txt = ("Their order is your task in the lesson. The automatic check compares your answer with a numerical "
               "run over about seventeen minutes of motion. A wrong order shows at once.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(order), Wiggle(tiles, scale_value=1.05), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(grader), run_time=1.0)

    # ==================================================================
    # 5 · Gyroscopic stiffness
    # ==================================================================
    def ch_stiff(self):
        h = self.heading("5 · Gyroscopic stiffness")
        o = np.array([LX - 0.6, -2.4, 0])
        Hlen = 3.6
        tip = o + Hlen * UP
        H0 = arrow2(o, tip, HC, 10, 0.32)
        H0.audit_ok = True
        Hl = MathTex(r"\mathbf H", font_size=56, color=HC).next_to(tip, LEFT, buff=0.2)
        ta = arrow2(o, o + 1.5 * RIGHT, WP, 8, 0.28)
        ta.audit_ok = True
        tl = MathTex(r"\boldsymbol\tau", font_size=56, color=WP).next_to(ta.get_end(), RIGHT, buff=0.15)
        q = VGroup(Text("a small torque across H:", font_size=TX, color=YELLOW),
                   Text("what does H do?", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.15).move_to([RX, 1.8, 0])
        with self.S("Now add a small torque, across H. What does H do?", tone="question") as t:
            self.swap([FadeIn(h), GrowArrow(H0), FadeIn(Hl)], rt=1.0)
            self.seq(t, [([GrowArrow(ta), FadeIn(tl), FadeIn(q)], 1.0)])
        self.wait(PAUSE)

        dlen = 1.3
        ang = np.arctan(dlen / Hlen)
        new = o + np.hypot(Hlen, dlen) * np.array([np.sin(ang), np.cos(ang), 0])
        dH = arrow2(tip, tip + dlen * RIGHT, WP, 7, 0.24)
        H1 = arrow2(o, new, HC, 9, 0.3, opacity=0.6)
        arc = Arc(radius=2.0, start_angle=PI / 2 - ang, angle=ang, arc_center=o, color=WHITE, stroke_width=5)
        for x in (dH, H1, arc):
            x.audit_ok = True
        dHl = MathTex(r"\boldsymbol\tau\,\Delta t", font_size=MS, color=WP).next_to(dH, UP, buff=0.15)
        al = MathTex(r"\Delta\vartheta", font_size=MS)
        al.move_to(o + np.array([2.0 * np.tan(ang) + 0.2 + al.width / 2, 2.0, 0]))   # right of the tilted H, at the arc end
        f1 = MathTex(r"\dot{\mathbf H} = \boldsymbol\tau", font_size=60).move_to([RX, 1.0, 0])
        f2 = MathTex(r"\|\Delta\mathbf H\| = \tau\,\Delta t \approx H\,\Delta\vartheta", font_size=60).move_to([RX, -0.6, 0])
        f3 = MathTex(r"\text{turn rate} = \tau / H", font_size=MS, color=YELLOW).move_to([RX, -2.0, 0])
        txt = ("The torque changes H, a little every second. When the torque is across H, the length of H barely "
               "changes. H turns instead. Over a short time, H turns by about the torque times that time, divided by H.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58); §3.3.3.1, p. 85, Eq. (3.82)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(f1), run_time=1.0)
            self.play(GrowArrow(dH), FadeIn(dHl), run_time=1.2)
            self.at(t, T[1][0])
            self.play(GrowArrow(H1), Create(arc), FadeIn(al), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(f2), run_time=1.5)
            self.play(FadeIn(f3), run_time=1.0)

        # worked example: two dials
        def dial(c, angle, Hval, color=HC):
            c = np.asarray(c, float)
            R = 1.9
            a0 = arrow2(c, c + R * UP, color, 8, 0.28)
            a1 = arrow2(c, c + R * np.array([np.sin(angle), np.cos(angle), 0]), color, 8, 0.28, opacity=0.6)
            ar = Arc(radius=1.3, start_angle=PI / 2 - angle, angle=angle, arc_center=c, color=WHITE, stroke_width=5)
            for x in (a0, a1, ar):
                x.audit_ok = True
            lab = MathTex(rf"H = {Hval:.0f}\ \mathrm{{N\,m\,s}}", font_size=MS, color=color).next_to(c, DOWN, buff=0.3)
            return VGroup(a0, a1, ar, lab)
        given = MathTex(r"\tau = 0.01\ \mathrm{N\,m},\quad \Delta t = 100\ \mathrm{s}", font_size=MS).move_to([0, 2.3, 0])
        cA, cB = np.array([-3.4, -1.3, 0]), np.array([3.0, -1.3, 0])
        dA = dial(cA, ANG_SMALL, H_SMALL)
        rA = MathTex(rf"\Delta\vartheta \approx {DTH_SMALL:.1f}\ \mathrm{{rad}} \approx {np.degrees(DTH_SMALL):.0f}^\circ",
                     font_size=MS, color=YELLOW).move_to(cA + np.array([0, 2.45, 0]))
        txt = ("Let's compute it. A torque of zero point zero one newton meters acts for one hundred seconds. With H "
               "equal to five, H turns by zero point two radians. That is about eleven degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(given)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(dA[0]), FadeIn(dA[3]), run_time=1.0)
            self.play(GrowArrow(dA[1]), Create(dA[2]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(rA), run_time=1.0)

        dB = dial(cB, ANG_BIG, H_BIG)
        qB = MathTex(r"\Delta\vartheta = \;?", font_size=56, color=YELLOW).move_to(cB + np.array([0, 2.45, 0]))
        with self.S("Time for a quick check. Now H is fifty. How far does it turn?", tone="question") as t:
            self.seq(t, [([FadeIn(dB[0]), FadeIn(dB[3]), FadeIn(qB)], 1.0)])
        self.wait(QPAUSE)

        rB = MathTex(rf"\Delta\vartheta \approx {DTH_BIG:.2f}\ \mathrm{{rad}} \approx {np.degrees(DTH_BIG):.0f}^\circ",
                     font_size=MS, color=YELLOW).move_to(cB + np.array([0, 2.45, 0]))
        txt = "One tenth as far, about one degree. That is gyroscopic stiffness."
        with self.S(txt, cite="M&C §3.3.3.1, p. 85, Eq. (3.82)") as t:
            T = self.sent_times(t, txt)
            self.play(GrowArrow(dB[1]), Create(dB[2]), ReplacementTransform(qB, rB), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(rB, color=YELLOW, scale_factor=1.1), run_time=1.2)

        # direction: along the torque vector
        o2 = np.array([LX - 0.6, -2.4, 0])
        H0b = arrow2(o2, o2 + Hlen * UP, HC, 10, 0.32)
        dHb = arrow2(o2 + Hlen * UP, o2 + Hlen * UP + dlen * RIGHT, WP, 7, 0.24)
        tab = arrow2(o2, o2 + 1.5 * RIGHT, WP, 8, 0.28)
        for x in (H0b, dHb, tab):
            x.audit_ok = True
        Hlb = MathTex(r"\mathbf H", font_size=56, color=HC).next_to(o2 + Hlen * UP, LEFT, buff=0.2)
        tlb = MathTex(r"\boldsymbol\tau", font_size=56, color=WP).next_to(tab.get_end(), RIGHT, buff=0.15)
        par = Text("same direction", font_size=TX, color=WP)
        par.align_to(o2 + 0.4 * RIGHT, LEFT).set_y(o2[1] + 1.8)
        rule = VGroup(Text("H moves along the torque", font_size=TX, color=YELLOW),
                      Text("not along the force", font_size=TX, color=RED),
                      Text("thruster: lesson question", font_size=TX, color=GREY_B)
                      ).arrange(DOWN, buff=0.3).move_to([RX, 0.6, 0])
        txt = ("Careful with the direction. H moves along the torque vector, not along the force that makes the "
               "torque. The thruster question in the lesson tests exactly this.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(H0b), FadeIn(Hlb), FadeIn(tab), FadeIn(tlb), FadeIn(rule[0])], keep=[h], rt=1.0)
            self.play(GrowArrow(dHb), FadeIn(par), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(rule[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rule[2]), run_time=1.0)

        # uses and cost
        cw = (CX1 - CX0) / 3
        xs = [CX0 + cw * (i + 0.5) for i in range(3)]
        v = View(-62, 18)
        v.s, v.o = 1.0, np.array([xs[0], 0.5, 0])
        disc = cylinder(v, [0, 0, 1], 1.1, 0.2)
        sarc = spin_arc(v.p([0, 0, 0.75]), 0.55, GREEN, sw=6)
        sarc.stretch(0.35, 1)
        Hs = arrow2(v.p([0, 0, 0.3]), v.p([0, 0, 1.9]), HC, 8, 0.28)
        Hs.audit_ok = True
        u1 = VGroup(disc, sarc, Hs, Text("spin stabilization", font_size=TS).move_to([xs[0], -1.6, 0]))
        c2 = np.array([xs[1], 0.5, 0])
        box = Square(2.0, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(c2)
        whl = VGroup(Circle(0.6, color=HC, stroke_width=6).move_to(c2), Line(c2, c2 + 0.6 * UP, color=HC, stroke_width=6))
        earth = Arc(radius=2.4, start_angle=0.35 * PI, angle=0.3 * PI, arc_center=c2 + np.array([0, -3.9, 0]),
                    color=GREEN, stroke_width=6)
        earth.audit_ok = True
        u2 = VGroup(box, whl, earth, VGroup(Text("momentum-bias", font_size=TS), Text("wheel", font_size=TS)
                                            ).arrange(DOWN, buff=0.12).move_to([xs[1], -1.75, 0]),
                    Text("roll and yaw", font_size=TS, color=GREY_B).move_to([xs[1], -2.6, 0]))
        u3 = VGroup(MathTex(r"\tau\,\Delta t = H\,\Delta\vartheta", font_size=MT, color=YELLOW).move_to([xs[2], 0.9, 0]),
                    Text("to turn on purpose:", font_size=TS).move_to([xs[2], -0.3, 0]),
                    VGroup(Text("large torque", font_size=TS, color=YELLOW), Text("or long time", font_size=TS, color=YELLOW)
                           ).arrange(DOWN, buff=0.12).move_to([xs[2], -1.05, 0]),
                    Text("the price", font_size=TS, color=RED).move_to([xs[2], -2.0, 0]))
        for g in (u1, u2, u3):
            for x in g:
                if isinstance(x, Text) and x.width > cw - 0.2:
                    x.scale_to_fit_width(cw - 0.2)          # the layout check reports it if it drops below 30
        txt = ("This is how spin stabilization holds one axis steady. A large enough momentum bias wheel helps keep an "
               "Earth pointing spacecraft steady in roll and in yaw.")
        with self.S(txt, cite="M&C §3.3.3.1, p. 84; Ch. 1, p. 8; §3.3.8, p. 116") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(u1)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(u2), run_time=1.2)
        txt = "There is a price, and it comes from the same equation. To turn that axis on purpose, you need a large torque, or a long time."
        with self.S(txt, cite="M&C §3.3.3.1, p. 85, Eq. (3.82)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(u3[0]), FadeIn(u3[3]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(u3[1:3]), run_time=1.0)
            with self.key_after(t, "A torque across H turns it at the torque divided by H. A large H makes a stiff "
                                   "axis.", cite="M&C §3.3.3.1, p. 85, Eq. (3.82)") as t2:
                self.seq(t2, [(Circumscribe(u3[0], color=YELLOW, stroke_width=5, buff=0.15), 2.0)])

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
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
                self.mark_small(mob)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: w3 flat, w1 swings
        c = mid(0)
        xs = np.linspace(0, 1, 60)
        g = VGroup(Line(c + np.array([-1.6, -0.75, 0]), c + np.array([1.6, -0.75, 0]), color=GREY_B, stroke_width=4),
                   polyline([c + np.array([-1.6 + 3.2 * x, 0.6, 0]) for x in xs], B3C, 6),
                   polyline([c + np.array([-1.6 + 3.2 * x, -0.1 + 0.5 * np.cos(2 * TAU * x), 0]) for x in xs], WP, 6))
        out.append(VGroup(g, cap(0, MathTex(r"\omega_3\ \text{constant}", font_size=MS))))
        # 2: omega_perp circles b3, sign from the shape
        c = mid(1)
        g = VGroup(DashedVMobject(Circle(0.75, color=WP, stroke_width=4).move_to(c + 0.15 * DOWN), num_dashes=24),
                   arrow2(c + 0.15 * DOWN, c + 0.15 * DOWN + 0.75 * unit([0.7, 0.7, 0]), WP, 7, 0.24),
                   spin_arc(c + 0.15 * DOWN, 1.05, YELLOW, sw=5, start=0.1 * PI, span=0.6 * PI),
                   Dot(c + 0.15 * DOWN, radius=0.08, color=B3C))
        for x in g[0]:
            x.audit_ok = True
        out.append(VGroup(g, cap(1, Text("seen from the body", font_size=TS))))
        # 3: b3 cones around H
        c = mid(2) + 0.55 * DOWN
        vv = View(-62, 16)
        vv.s, vv.o = 0.62, c
        b3 = np.array([np.sin(TH_OB), 0, np.cos(TH_OB)])
        g = VGroup(vec3(vv, [0, 0, 2.4], HC, 7, 0.24),
                   DashedVMobject(polyline([vv.p(1.9 * np.array([np.sin(TH_OB) * np.cos(s), np.sin(TH_OB) * np.sin(s),
                                                                   np.cos(TH_OB)])) for s in np.linspace(0, TAU, 60)],
                                           B3C, 4), num_dashes=24),
                   vec3(vv, 1.9 * b3, B3C, 6, 0.22))
        for x in g[1]:
            x.audit_ok = True
        out.append(VGroup(g, cap(2, MathTex(r"\theta\ \text{constant}", font_size=MS))))
        # 4: two cones
        c = mid(3) + 0.6 * DOWN
        vv = View(-62, 16)
        vv.s, vv.o = 0.55, c
        st = state(SOL_OB, I_OB, 0.0)
        g = VGroup(cone(vv, [0, 0, 1.0], ALPHA_OB, 2.4, HC), cone(vv, st[2], BETA_OB, 2.4, B3C, fop=0.14),
                   vec3(vv, 2.5 * unit(st[3]), OM, 6, 0.22))
        out.append(VGroup(g, cap(3, Text("rolling cones", font_size=TS))))
        # 5: stiffness
        c = mid(4) + 0.7 * DOWN
        g = VGroup(arrow2(c, c + 1.6 * UP, HC, 8, 0.26), arrow2(c + 1.6 * UP, c + 1.6 * UP + 0.5 * RIGHT, WP, 6, 0.2))
        out.append(VGroup(g, cap(4, MathTex(r"\text{turn rate} = \tau / H", font_size=MS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("For a symmetric body, omega three is constant. Seen from the body, omega perp circles b three, and the "
               "shape sets its direction relative to the spin. Seen from space, b three cones around the fixed H at a constant angle. The "
               "body cone rolls on the space cone. And a large H makes a stiff axis.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 90–94, Eqs. (3.94), (3.106); Fig. 3.4; §3.3.3.1, p. 85, Eq. (3.82)",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=YELLOW, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=YELLOW),
                     Text("nutation_cones()  ·  D5, D6  ·  gnclab check m02.L3", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Compare the cones of an oblate and a prolate body. Then derive D "
                    "five and D six on paper, and run the lesson check. See you in lesson four.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
