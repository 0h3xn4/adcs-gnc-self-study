"""m02.L2 - Euler's equations and spin stability (animated lecture).

Built on the approved M01 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01 L1-L3 and M02 L1):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show the linearised spin constant k
(derivation D3, drill "spin frequency"; M&C Eq. 3.84 is not shown either),
the component form of Euler's equations with wheels (derivation D4), the
proof that |H| and T are constant (lesson exercise: dot with I w and w), why
a sign error keeps both constant (check-yourself question 1), or which moment
H^2/(2T) is compared with to find the polhode family (lesson question, drill
"polhode"). It names them instead. The spin-stability result itself and the
major-axis rule are stated at the level of the lesson's Read section.

Course conventions (lesson L2 and M&C; M&C write J for the inertia and L for
the torque, the course writes I and tau): dH/dt|_N = tau about the CM;
transport theorem dv/dt|_N = dv/dt|_B + w x v (M&C Eq. 3.14 in components);
I dw/dt = -w x (I w) + tau (M&C Eqs. 3.80-3.81); with wheels
I dw/dt = -w x (I w + h) - dh/dt + tau, I = whole spacecraft with the wheels
not spinning, h = wheel momentum relative to the body (M&C Problem 3.8, p. 120);
T = 1/2 w^T I w; principal moments ascending I1 <= I2 <= I3 (minor,
intermediate, major). Every cited narration block is listed in
L2_euler_equations.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map, matrix_tex)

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


GREYN = GREY_B                    # reference axes, body frame when vectors are shown
C1, C2, C3 = RED, GREEN, BLUE     # minor, intermediate, major axis
OM = YELLOW                       # omega
HC = "#58c4dd"                    # angular momentum H (the course's BLUE accent)
VV = GREEN                        # a generic vector v (chapter 1)
WH = RED                          # wheel momentum h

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


def euler_rhs(I, w, tau=np.zeros(3), h=np.zeros(3), hdot=np.zeros(3), sgn=1.0):
    """Course form: I dw/dt = -w x (I w + h) - dh/dt + tau (M&C Eqs. 3.80-3.81; Problem 3.8).
    I may be a full matrix: solve, never divide by the diagonal."""
    I = np.asarray(I, float)
    return np.linalg.solve(I, sgn * (-np.cross(w, I @ w + h)) - hdot + tau)


def att_rhs(I, sgn=1.0):
    """State (A_BN flattened, w): dA/dt = -[w x] A (M&C Eq. 3.3), Euler's equations, no torque."""
    def f(t, y):
        A = y[:9].reshape(3, 3)
        w = y[9:]
        return np.concatenate([(-skew(w) @ A).ravel(), euler_rhs(I, w, sgn=sgn)])
    return f


# --- chapter 1: transport theorem, a vector fixed in N seen from B --------------
W1 = np.array([0.0, 0.0, 0.5])
V1 = np.array([0.6, 0.8, 0.0])
WXV = np.cross(W1, V1)
assert np.allclose(WXV, [-0.4, 0.3, 0.0]) and np.allclose(-WXV, [0.4, -0.3, 0.0])
ALPHA_V = np.degrees(np.arctan2(V1[1], V1[0]))          # v fixed in N at this angle (B ends aligned with N)
assert abs(ALPHA_V - 53.13) < 0.01
# check of Eq. (3.14) in the course form: v_N fixed, v_B = A_BN v_N, d/dt v_B = -w x v_B
_th = 0.3
_A = lambda t: np.array([[np.cos(0.5 * t), np.sin(0.5 * t), 0], [-np.sin(0.5 * t), np.cos(0.5 * t), 0], [0, 0, 1.0]])
_vN = np.array([0.2, -0.7, 0.4])
_d = (_A(_th + 1e-6) @ _vN - _A(_th - 1e-6) @ _vN) / 2e-6
assert np.allclose(_d, -np.cross(W1, _A(_th) @ _vN), atol=1e-8)

# --- chapter 2: Euler's equations --------------------------------------------
ID = np.diag([1.0, 2.0, 3.0])
W2 = np.array([0.3, 0.0, 0.4])
H2 = ID @ W2
WD2 = euler_rhs(ID, W2)
assert np.allclose(H2, [0.3, 0.0, 1.2]) and np.allclose(np.cross(W2, H2), [0, -0.24, 0])
assert np.allclose(WD2, [0, 0.12, 0])
IF = np.array([[1.0, 0, 0], [0, 2.0, 0.6], [0, 0.6, 3.0]])
RHS_F = -np.cross(W2, IF @ W2)
WD_SOLVE = euler_rhs(IF, W2)
WD_DIV = RHS_F / np.diag(IF)
assert np.allclose(np.round(WD_SOLVE, 2), [0.10, 0.14, -0.05]) and np.allclose(np.round(WD_DIV, 2), [0.10, 0.12, -0.02])
W_PA = np.array([0, 0, 0.4])
assert np.allclose(np.cross(W_PA, ID @ W_PA), 0) and np.allclose(euler_rhs(ID, W_PA), 0)

# --- chapter 3: wheels -----------------------------------------------------------
HW = np.array([0.0, 0.0, 0.6])
W_UP = -np.linalg.solve(ID, HW)                       # total momentum stays zero: I w + h = 0
assert np.allclose(W_UP, [0, 0, -0.2])
W3 = np.array([0.1, 0.0, 0.0])
PUSH = -np.cross(W3, HW)
assert np.allclose(PUSH, [0, 0.06, 0])
# the push changes the body rate even with hdot = 0 (constant wheel speed)
assert np.allclose(euler_rhs(ID, W3, h=HW), np.linalg.solve(ID, -np.cross(W3, ID @ W3) + PUSH))
assert np.linalg.norm(euler_rhs(ID, W3, h=HW)) > 0.01

# --- chapter 4: invariants, sign error -----------------------------------------
IV = np.array([1.0, 2.0, 3.0])                         # principal moments (kg m^2) of the test body
W4 = np.array([0.3, 0.2, 0.4])


def run_att(I, w0, tend, sgn=1.0, A0=np.eye(3), n=None):
    y0 = np.concatenate([A0.ravel(), w0])
    sol = solve_ivp(att_rhs(np.diag(I), sgn), (0, tend), y0, rtol=1e-10, atol=1e-12, dense_output=True)
    return sol


_ok = run_att(IV, W4, 20.0).y[:, -1]
_bad = run_att(IV, W4, 20.0, sgn=-1.0).y[:, -1]
HN0 = IV * W4
HN_OK = _ok[:9].reshape(3, 3).T @ (IV * _ok[9:])
HN_BAD = _bad[:9].reshape(3, 3).T @ (IV * _bad[9:])
T0 = 0.5 * W4 @ (IV * W4)
for _y in (_ok, _bad):
    assert abs(np.linalg.norm(IV * _y[9:]) - np.linalg.norm(HN0)) < 1e-8
    assert abs(0.5 * _y[9:] @ (IV * _y[9:]) - T0) < 1e-8
assert np.allclose(np.round(HN0, 2), [0.30, 0.40, 1.20]) and np.allclose(np.round(HN_OK, 2), [0.30, 0.40, 1.20])
assert np.allclose(np.round(HN_BAD, 2), [1.06, -0.51, 0.55])
assert (r2(np.linalg.norm(HN0)), round(T0, 3)) == (1.3, 0.325)

# polhode geometry on the unit momentum sphere (H = 1), principal moments IV
iI = 1.0 / IV


def family_path(two_T, n=160):
    """Closed path(s) where the sphere |H| = 1 meets the ellipsoid sum H_i^2/I_i = 2T (M&C Eq. 3.85)."""
    ph = np.linspace(0, TAU, n)
    if two_T > iI[1]:                       # circles the minor axis +-b1
        a = np.sqrt((iI[0] - two_T) / (iI[0] - iI[1]))
        b = np.sqrt((iI[0] - two_T) / (iI[0] - iI[2]))
        H2_, H3_ = a * np.cos(ph), b * np.sin(ph)
        H1_ = np.sqrt(np.clip(1 - H2_ ** 2 - H3_ ** 2, 0, None))
        return [np.stack([s * H1_, H2_, H3_], 1) for s in (1, -1)]
    a = np.sqrt((two_T - iI[2]) / (iI[0] - iI[2]))      # circles the major axis +-b3
    b = np.sqrt((two_T - iI[2]) / (iI[1] - iI[2]))
    H1_, H2_ = a * np.cos(ph), b * np.sin(ph)
    H3_ = np.sqrt(np.clip(1 - H1_ ** 2 - H2_ ** 2, 0, None))
    return [np.stack([H1_, H2_, s * H3_], 1) for s in (1, -1)]


MINOR_LEVELS = [iI[1] + f * (iI[0] - iI[1]) for f in (0.25, 0.55, 0.85)]
MAJOR_LEVELS = [iI[2] + f * (iI[1] - iI[2]) for f in (0.2, 0.5, 0.8)]
for _lv in MINOR_LEVELS + MAJOR_LEVELS:
    for _p in family_path(_lv):
        assert np.allclose(np.linalg.norm(_p, axis=1), 1, atol=1e-9)
        assert np.allclose((_p ** 2) @ iI, _lv, atol=1e-9)
BETA0 = np.arctan(np.sqrt(IV[2] * (IV[1] - IV[0]) / (IV[0] * (IV[2] - IV[1]))))     # M&C Eq. (3.90)
assert abs(np.degrees(BETA0) - 60) < 1e-9


def separatrix(sgn, n=160):
    u = np.array([np.cos(BETA0), 0, sgn * np.sin(BETA0)])
    ph = np.linspace(0, TAU, n)
    return np.outer(np.cos(ph), u) + np.outer(np.sin(ph), [0, 1.0, 0])


for _s in (1, -1):
    assert np.allclose((separatrix(_s) ** 2) @ iI, iI[1], atol=1e-9)         # 2T = H^2/I2 (Eq. 3.89)
LV_DEMO = MINOR_LEVELS[1]                                                   # the path traced first
assert iI[2] < LV_DEMO < iI[0]                                              # Eq. (3.86)


def trace_H(H0, tend, n=400):
    f = lambda t, H: -np.cross(H * iI, H)                                   # dH_B/dt = -w x H_B (Eq. 3.80)
    sol = solve_ivp(f, (0, tend), H0, rtol=1e-10, atol=1e-12, t_eval=np.linspace(0, tend, n))
    return sol.y.T


H_DEMO0 = family_path(LV_DEMO)[0][0]
H_DEMO = trace_H(H_DEMO0, 9.0)
assert np.allclose((H_DEMO ** 2) @ iI, LV_DEMO, atol=1e-8)

# energy loss sketch: keep |H|, remove energy (an added damping term, not a physical model)
EPS = 0.1


def damped(t, H):
    w = H * iI
    hh = H / np.linalg.norm(H)
    return -np.cross(w, H) - EPS * (w - (w @ hh) * hh)


_sd = solve_ivp(damped, (0, 120), unit([1.0, 0.1, 0.08]), rtol=1e-9, atol=1e-11, t_eval=np.linspace(0, 120, 2400))
H_DAMP = _sd.y.T
_TD = (H_DAMP ** 2) @ iI
assert np.allclose(np.linalg.norm(H_DAMP, axis=1), 1, atol=1e-6)
assert np.all(np.diff(_TD) < 1e-9) and _TD[0] > iI[1] and abs(_TD[-1] - iI[2]) < 0.01 and abs(H_DAMP[-1, 2]) > 0.99

# --- chapter 5: three flat boxes, spin 1 rad/s about each axis plus a 0.01 rad/s wobble --------------
BOX = (0.85, 0.6, 0.08)                     # half sizes along b1, b2, b3 (a thin plate, sides sqrt(2) : 1)
assert abs((BOX[0] / BOX[1]) ** 2 - 2) < 0.01
_pl = np.array([BOX[1] ** 2, BOX[0] ** 2, BOX[0] ** 2 + BOX[1] ** 2])        # thin plate: I ~ (Ly^2, Lx^2, Lx^2 + Ly^2)
assert np.allclose(_pl / _pl[0], IV, atol=0.02)
A0S = [np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float),                  # spin axis b_k along n3
       np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float),
       np.eye(3)]
for _k, _A0 in enumerate(A0S):
    assert np.allclose(_A0[_k], [0, 0, 1]) and abs(np.linalg.det(_A0) - 1) < 1e-12
SPIN_T = 34.0
SPIN = []
for _k in range(3):
    _w0 = np.full(3, 0.01)
    _w0[_k] = 1.0
    SPIN.append(run_att(IV, _w0, SPIN_T, A0=A0S[_k]))
_ts = np.linspace(0, SPIN_T, 700)
for _k in (0, 2):
    _wk = SPIN[_k].sol(_ts)[9 + _k]
    assert _wk.min() > 0.99                                                 # stays a steady spin
    _ax = np.array([SPIN[_k].sol(t)[:9].reshape(3, 3)[_k] for t in _ts])
    assert _ax[:, 2].min() > 0.98                                           # spin axis stays up
_w2 = SPIN[1].sol(_ts)[10]
assert _w2.min() < -0.99                                                     # intermediate: the spin reverses
_ax2 = np.array([SPIN[1].sol(t)[:9].reshape(3, 3)[1] for t in _ts])
assert _ax2[:, 2].min() < -0.98                                              # b2 points down: flipped
SHOW_T = 22.0                                                                # the animation stops here: flipped, steady
assert SPIN[1].sol(SHOW_T)[:9].reshape(3, 3)[1][2] < -0.99
for _k in (0, 2):
    assert SPIN[_k].sol(SHOW_T)[:9].reshape(3, 3)[_k][2] > 0.98
PLOT_T = 60.0
_tp = np.linspace(0, PLOT_T, 1200)
W_PLOT = SPIN[1].sol(np.clip(_tp, 0, SPIN_T)) if PLOT_T <= SPIN_T else run_att(
    IV, np.array([0.01, 1.0, 0.01]), PLOT_T, A0=A0S[1]).sol(_tp)
W_PLOT = W_PLOT[9:]
_sg = np.sign(W_PLOT[1])
FLIPS = _tp[1:][_sg[1:] != _sg[:-1]]
assert len(FLIPS) >= 3 and r2(W_PLOT[1].max(), 1) == 1.0 and r2(W_PLOT[1].min(), 1) == -1.0

# --- chapter 6: energy of a pure spin, T = H^2/(2 I_i), H = 1 --------------------
E_SPIN = 1.0 / (2 * IV)
assert np.allclose(np.round(E_SPIN, 2), [0.50, 0.25, 0.17]) and np.argmin(E_SPIN) == 2
# a thin uniform disk: the symmetry axis has the largest moment (point cloud, M&C Eq. 3.64)
_rng = np.random.default_rng(2)
_r, _a = np.sqrt(_rng.uniform(0, 1, 20000)), _rng.uniform(0, TAU, 20000)
_P = np.stack([_r * np.cos(_a), _r * np.sin(_a), np.zeros_like(_r)], 1)
_Id = sum(((p @ p) * np.eye(3) - np.outer(p, p)) for p in _P[:4000])
assert _Id[2, 2] > 1.8 * max(_Id[0, 0], _Id[1, 1])


# ----------------------------------------------------------------------------
# number formats and drawing helpers (as in M01 L3)
# ----------------------------------------------------------------------------

def fnum(x, d=2):
    x = r2(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=2, **kw):
    neg = any(r2(v, d) < 0 for v in vals)
    body = r" \\ ".join(fnum(v, d) if neg else f"{abs(r2(v, d)):.{d}f}" for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", **kw)


def rowv(vals, d=2):
    return r"(" + r",\ ".join(f"{r2(v, d):.{d}f}".replace("-0.00", "0.00") if r2(v, d) != 0 else "0"
                               for v in vals) + ")"


class View:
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

    def P2(self):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        return np.array([[-sa, ca, 0], [-se * ca, -se * sa, ce]])

    def p(self, v):
        return self.o + self.s * self.raw(v)

    def fit(self, pts, box, pad=0.6, smax=3.0):
        P = np.array([self.raw(v) for v in pts])
        w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        bw, bh = box[1] - box[0] - 2 * pad, box[3] - box[2] - 2 * pad
        self.s = min(bw / max(w, 1e-6), bh / max(h, 1e-6), smax)
        c = (P.min(0) + P.max(0)) / 2
        self.o = center_of(box) - self.s * c
        return self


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


def vec3(view, v, color, label=None, size=MS, sw=SW, tip=0.24, base=np.zeros(3), loff=(0, 0, 0)):
    a, b = view.p(base), view.p(np.asarray(base, float) + np.asarray(v, float))
    g = VGroup(arrow2(a, b, color, sw, tip))
    if label:
        lab = MathTex(label, font_size=size, color=color)
        place_label(lab, b, b - a)
        lab.shift(np.array(loff, float))
        g.add(lab)
    return g


def body_frame(view, length=1.2, labels=True, sw=5, color=GREYN):
    labs = [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"] if labels else [None] * 3
    return VGroup(*[vec3(view, length * np.eye(3)[i], color, labs[i], sw=sw, tip=0.2) for i in range(3)])


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity, fill_opacity=0)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    return m


def sphere_curve(view, pts, color, sw=5, back=0.22):
    """A curve on the sphere: solid in front, faint behind."""
    pts = np.asarray(pts, float)
    d = view.dir()
    front = pts @ d >= 0
    g = VGroup()
    i = 0
    n = len(pts)
    while i < n - 1:
        j = i
        while j + 1 < n and front[j + 1] == front[i]:
            j += 1
        seg = [view.p(x) for x in pts[i:min(j + 2, n)]]
        if len(seg) >= 2:
            g.add(polyline(seg, color, sw, 1.0 if front[i] else back))
        i = j + 1
    g.audit_ok = True
    return g


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m02.L2"
    title = "Euler's equations and spin stability"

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

    # -- pictures -------------------------------------------------------------------
    @staticmethod
    def spin_arc(c, r, color, cw=False, sw=6, start=0.25 * PI):
        ang = -1.5 * PI if cw else 1.5 * PI
        a = Arc(radius=r, start_angle=start, angle=ang, arc_center=c, color=color, stroke_width=sw)
        a.add_tip(tip_length=0.22)
        a.audit_ok = True
        return a

    def plane2(self, c, L, labels, ang=0.0, color=WHITE, sw=6, size=MS):
        """Two body axes in a top view, turned by ang (rad)."""
        g = VGroup()
        for k, lab in enumerate(labels):
            d = np.array([np.cos(ang + k * PI / 2), np.sin(ang + k * PI / 2), 0])
            ar = arrow2(c, c + L * d, color, sw, 0.24)
            g.add(ar)
            if lab:
                t = MathTex(lab, font_size=size, color=color)
                place_label(t, c + L * d, d)
                g.add(t)
        return g

    def sphere_base(self, view, R=1.0, labels=True):
        o = view.p([0, 0, 0])
        circ = Circle(radius=view.s * R, color=WHITE, stroke_width=4).move_to(o)
        circ.set_fill(HC, opacity=0.06)
        g = VGroup(circ)
        cols = [C1, C2, C3]
        names = ["minor", "intermediate", "major"]
        dots, labs = VGroup(), VGroup()
        d = view.dir()
        for i in range(3):
            for s in (1, -1):
                v = s * np.eye(3)[i]
                front = v @ d >= 0
                dots.add(Dot(view.p(v), radius=0.11, color=cols[i]).set_opacity(1.0 if front else 0.35))
            if labels:
                v = np.eye(3)[i]
                t = Text(names[i], font_size=TS, color=cols[i])
                dd = view.p(v) - o
                dd = dd / np.linalg.norm(dd[:2])
                place_label(t, o + view.s * R * dd, dd, gap=0.15)
                labs.add(t)
        g.add(dots, labs)
        g.audit_ok = True
        return g

    def box_wire(self, view, A, half, axis_k, base=np.zeros(3)):
        """Wireframe of a box (half sizes in B) at attitude A_BN, plus its spin axis b_k."""
        a, b, c = half
        V = np.array([[sx * a, sy * b, sz * c] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
        VN = V @ A + base                                       # rows: A^T v_B
        d = view.dir()
        g = VGroup()
        for i in range(8):
            for j in range(i + 1, 8):
                if np.sum(np.abs(V[i] - V[j]) > 1e-9) == 1:
                    mid = (VN[i] + VN[j]) / 2 - base
                    op = 1.0 if mid @ d >= -0.02 else 0.4
                    g.add(Line(view.p(VN[i]), view.p(VN[j]), color=WHITE, stroke_width=4, stroke_opacity=op))
        top = [VN[k] for k in (1, 3, 7, 5)]                     # the +b3 face ("screen")
        g.add(Polygon(*[view.p(x) for x in top], stroke_width=0, fill_color=GREY_B, fill_opacity=0.35))
        ax = A[axis_k] * 1.25
        g.add(arrow2(view.p(base), view.p(base + ax), [C1, C2, C3][axis_k], 7, 0.24))
        g.audit_ok = True
        return g

    def construct(self):
        self.intro()
        self.ch_frame()
        self.ch_euler()
        self.ch_wheels()
        self.ch_invariants()
        self.ch_stability()
        self.ch_dissipation()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 2 · about 10 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # spacecraft sketch with a wheel
        sc = np.array([-4.3, -1.5, 0])
        bus = Square(1.8, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(sc)
        pans = VGroup(Rectangle(width=1.0, height=0.7, color=HC, stroke_width=4, fill_color=HC, fill_opacity=0.3)
                      .next_to(bus, LEFT, buff=0.08),
                      Rectangle(width=1.0, height=0.7, color=HC, stroke_width=4, fill_color=HC, fill_opacity=0.3)
                      .next_to(bus, RIGHT, buff=0.08))
        wheel = VGroup(Circle(0.5, color=WH, stroke_width=5).move_to(sc), Line(sc, sc + 0.5 * UP, color=WH, stroke_width=5))
        wlab = Text("wheel", font_size=TS, color=WH).next_to(bus, DOWN, buff=0.2)
        cap = Text("sketch", font_size=TS, color=GREY_B).next_to(bus, UP, buff=0.25)
        craft = VGroup(bus, pans, wheel, wlab, cap)
        # momentum plot (sketch): body and wheels trade momentum, the total stays put
        ax = Axes(x_range=[0, 10, 10], y_range=[-1, 1, 1], x_length=6.2, y_length=2.6, tips=False,
                  axis_config={"stroke_width": 4, "color": GREY_B}).move_to([2.9, -1.45, 0])
        f_body = lambda x: 0.75 * np.sin(0.9 * x) * (1 - np.exp(-x))
        cb = ax.plot(f_body, x_range=[0, 10], color=HC, stroke_width=6)
        cw = ax.plot(lambda x: -f_body(x), x_range=[0, 10], color=WH, stroke_width=6)
        ct = ax.plot(lambda x: 0.0 * x, x_range=[0, 7.2], color=WHITE, stroke_width=7)
        lb = VGroup(Text("body", font_size=TS, color=HC), Text("wheels", font_size=TS, color=WH),
                    Text("total", font_size=TS, color=WHITE), Text("(sketch)", font_size=TS, color=GREY_B)
                    ).arrange(RIGHT, buff=0.45).next_to(ax, UP, buff=0.15)
        lb.audit_ok = True
        txt = ("Welcome to lesson two. Hubble carries reaction wheels. Its computer adds the momentum of the wheels "
               "to the momentum of the body. The wheels can shift momentum quickly, but the total changes only "
               "slowly.")
        with self.S(txt, cite="M&C §3.3.7, pp. 111–112") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(craft), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(ax), FadeIn(lb[:2]), FadeIn(lb[3]), run_time=1.0)
            self.play(Create(cb), Create(cw), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(lb[2]), Create(ct), run_time=1.5)

        jump = ax.plot(lambda x: 0.7 * (x - 7.2) / 0.3 if x < 7.5 else 0.7, x_range=[7.2, 10], color=YELLOW,
                       stroke_width=8)
        flag = VGroup(Text("gyro or wheel", font_size=TS, color=YELLOW), Text("sensor failed?", font_size=TS, color=YELLOW)
                      ).arrange(DOWN, buff=0.1).move_to([4.6, 1.25, 0])
        safe = Text("safe mode: 3 times (2002–2003)", font_size=TS, color=WHITE).move_to([1.6, 2.4, 0])
        txt = ("The computer removes the known torques from the change of the total. A large remainder points to a "
               "failed gyro or wheel sensor. This check put Hubble into a safe mode three times.")
        with self.S(txt, cite="M&C §3.3.7, p. 112, Eq. (3.173)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeOut(card), cb.animate.set_stroke(opacity=0.3), cw.animate.set_stroke(opacity=0.3)],
                      keep=[craft, ax, cb, cw, ct, lb], rt=0.8)
            self.at(t, T[1][0])
            self.play(Create(jump), FadeIn(flag), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(safe), run_time=1.0)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("Today you learn the equations behind that check. Module two, lesson two. Lesson one built the "
               "inertia. Now the body starts to move. Lesson three solves the symmetric spinner, and in Module "
               "seven you control the attitude.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[0], color=WHITE, scale_factor=1.08), run_time=1.4)
            self.at(t, T[4][0])
            self.play(Indicate(lessons[2], color=WHITE, scale_factor=1.08), run_time=1.4)
            self.play(Circumscribe(mods[6], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of lesson 1 -----------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("A quick look back at lesson one. H is I times omega, and it need not point along omega. On a "
               "principal axis, the two are parallel. And this course orders the principal moments from small to large. "
               "Minor, intermediate, major.")
        with self.S(txt, cite="M&C §3.3.2, pp. 81–83, Eqs. (3.66), (3.70)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ derive Euler's equations from Newton's law, with wheels", font_size=MS),
            Tex(r"2 $\,\cdot\,$ use $\|\mathbf H\|$ and $T$ to draw the torque-free motion", font_size=MS),
            Tex(r"3 $\,\cdot\,$ predict spin stability, with and without energy loss", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, derive Euler's equations from Newton's law, with wheels. "
               "Second, use two conserved quantities to draw the motion. Third, tell which spins are stable, "
               "with and without energy loss.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Newton in a turning frame", "Euler's equations", "Reaction wheels", "Two invariants",
                        "Spin stability", "Energy loss", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.3), 2.4)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            x0 = CX0 + cw * i
            return mob.move_to([x0 + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])
        c = mid(0) + np.array([-0.9, -1.0, 0])
        g = VGroup(arrow2(c, c + np.array([2.2, 0.6, 0]), OM, 7, 0.26), arrow2(c, c + np.array([1.2, 2.2, 0]), HC, 7, 0.26),
                   MathTex(r"\boldsymbol\omega", font_size=MS, color=OM).move_to(c + np.array([2.6, 0.5, 0])),
                   MathTex(r"\mathbf H", font_size=MS, color=HC).move_to(c + np.array([1.55, 2.45, 0])))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf H = I\boldsymbol\omega", font_size=MS))))
        c = mid(1) + np.array([-1.0, -1.0, 0])
        d = unit([1.0, 1.0, 0])
        g = VGroup(DashedLine(c - 0.3 * d, c + 3.0 * d, color=GREY_B, stroke_width=4),
                   arrow2(c, c + 2.6 * d, HC, 9, 0.28), arrow2(c, c + 1.5 * d, OM, 7, 0.26),
                   MathTex(r"\mathbf H", font_size=MS, color=HC).move_to(c + 2.6 * d + np.array([-0.45, 0.2, 0])),
                   MathTex(r"\boldsymbol\omega", font_size=MS, color=OM).move_to(c + 1.5 * d + np.array([0.45, -0.25, 0])))
        out.append(VGroup(g, cap(1, Text("principal axis", font_size=TS))))
        c = mid(2)
        bars = VGroup()
        for i, (hgt, col) in enumerate(zip((0.8, 1.6, 2.4), (C1, C2, C3))):
            r = Rectangle(width=0.75, height=hgt, stroke_width=0, fill_color=col, fill_opacity=0.9)
            r.move_to([c[0] - 1.1 + 1.1 * i, c[1] - 1.1 + hgt / 2, 0])
            bars.add(r, MathTex(f"I_{i + 1}", font_size=MS, color=col).next_to(r, UP, buff=0.12))
        out.append(VGroup(bars, cap(2, MathTex(r"I_1 \le I_2 \le I_3", font_size=MS))))
        return out

    # ==================================================================
    # 1 · Newton in a turning frame
    # ==================================================================
    def ch_frame(self):
        h = self.heading("1 · Newton in a turning frame")
        c = np.array([-3.4, -0.6, 0])
        bus = Square(2.0, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(c).rotate(15 * DEGREES)
        cmk = Dot(c, radius=0.1, color=WHITE)
        tau_v = np.array([1.6, 0.2, 0])
        H0 = np.array([0.4, 1.8, 0])
        k = ValueTracker(0.0)
        tau_ar = arrow2(c + np.array([0.0, -2.0, 0]), c + np.array([0.0, -2.0, 0]) + tau_v, RED, 8, 0.28)
        tau_l = MathTex(r"\boldsymbol\tau", font_size=MS, color=RED).next_to(tau_ar, RIGHT, buff=0.15)
        Har = always_redraw(lambda: arrow2(c, c + H0 + k.get_value() * tau_v, HC, 8, 0.28))
        Hl = always_redraw(lambda: MathTex(r"\mathbf H", font_size=MS, color=HC)
                           .move_to(c + H0 + k.get_value() * tau_v + np.array([0.35, 0.25, 0])))
        ghost = arrow2(c, c + H0, HC, 5, 0.22, opacity=0.35)
        law = MathTex(r"\left.\frac{d\mathbf H}{dt}\right|_N", "=", r"\boldsymbol\tau", font_size=56).move_to([3.3, 1.6, 0])
        law[0].set_color(HC)
        law[2].set_color(RED)
        about = Text("about the center of mass", font_size=TS, color=GREY_B).move_to([3.3, 0.2, 0])
        acc = Text("the CM may accelerate", font_size=TS, color=GREEN).move_to([3.3, -0.7, 0])
        nrot = Text("N: a frame that does not rotate", font_size=TS, color=YELLOW).move_to([3.3, -1.6, 0])
        txt = ("Push a spacecraft with a torque, tau. Its angular momentum about the center of mass, H, then changes "
               "at exactly that rate. This holds even when the center of mass accelerates. But the rate must be seen "
               "from a frame that does not rotate.")
        with self.S(txt, cite="M&C §3.3.1, pp. 78–79, Eqs. (3.53), (3.58)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(bus), FadeIn(cmk), GrowArrow(tau_ar), FadeIn(tau_l)], rt=1.0)
            self.at(t, T[1][0])
            self.add(ghost, Har, Hl)
            self.play(FadeIn(law), k.animate(rate_func=smooth).set_value(1.0), run_time=2.5)
            self.play(FadeIn(about), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(acc), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(nrot), Indicate(law[0], color=YELLOW, scale_factor=1.1), run_time=1.5)

        prob = VGroup(Tex(r"$I$ is constant only in the body frame B", font_size=MS),
                      Text("and B turns.", font_size=TX, color=GREY_B),
                      Tex(r"$\left.\frac{d\mathbf v}{dt}\right|_B = \;?$", font_size=56, color=YELLOW)
                      ).arrange(DOWN, buff=0.45).move_to([0, -0.3, 0])
        txt = ("Here is the problem. The inertia is constant only in the body frame, and the body turns. How does a "
               "vector change, seen from a turning frame?")
        with self.S(txt, tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.swap([FadeIn(prob[0])], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(prob[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(prob[2]), run_time=1.0)
        self.wait(PAUSE)

        # two panels: seen from N, riding with B
        cL, cR = np.array([-3.4, -0.9, 0]), np.array([3.4, -0.9, 0])
        th = ValueTracker(-20.0)   # b2 stays clear of v (labels never cross)
        av = ALPHA_V * DEGREES
        tL = Text("seen from N", font_size=TX, color=GREY_B).move_to([-3.4, 2.2, 0])
        tR = Text("riding with the body", font_size=TX, color=GREY_B).move_to([3.4, 2.2, 0])
        divider = DashedLine([0, -2.9, 0], [0, 1.4, 0], color=GREY_D, stroke_width=4)
        bL = always_redraw(lambda: self.plane2(cL, 1.6, [r"\mathbf b_1", r"\mathbf b_2"], th.get_value() * DEGREES))
        vL = VGroup(arrow2(cL, cL + 1.9 * np.array([np.cos(av), np.sin(av), 0]), VV, 8, 0.28),
                    MathTex(r"\mathbf v", font_size=MS, color=VV).move_to(cL + 2.3 * np.array([np.cos(av), np.sin(av), 0])))
        omL = self.spin_arc(cL, 0.45, OM)
        omLl = MathTex(r"\boldsymbol\omega", font_size=MS, color=OM).move_to(cL + np.array([-0.95, -0.45, 0]))
        bR = self.plane2(cR, 1.6, [r"\mathbf b_1", r"\mathbf b_2"], 0.0)

        def vR_():
            a = av - th.get_value() * DEGREES
            d = np.array([np.cos(a), np.sin(a), 0])
            return VGroup(arrow2(cR, cR + 1.9 * d, VV, 8, 0.28), MathTex(r"\mathbf v", font_size=MS, color=VV)
                          .move_to(cR + 2.3 * d))
        vR = always_redraw(vR_)
        txt = ("Take a vector that is fixed in space. On the left, the body frame turns under it. On the right, you "
               "ride along with the body. From there, the fixed vector seems to turn backward, at the same rate.")
        with self.S(txt, cite="M&C §3.1.3, p. 70, Eq. (3.14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tL), FadeIn(vL), FadeIn(divider)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.add(bL)
            self.play(FadeIn(omL), FadeIn(omLl), th.animate(rate_func=linear).set_value(-10), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tR), FadeIn(bR), FadeIn(vR), run_time=1.0)
            self.at(t, T[3][0])
            self.play(th.animate(rate_func=linear).set_value(0), run_time=max(2.0, t.remaining - 0.6))

        tt = MathTex(r"\left.\frac{d\mathbf v}{dt}\right|_N", "=", r"\left.\frac{d\mathbf v}{dt}\right|_B", "+",
                     r"\boldsymbol\omega\times\mathbf v", font_size=MT).move_to([0, 2.05, 0])
        tt[4].set_color(OM)
        txt = ("That is the transport theorem. The rate seen in N is the rate seen in B, plus omega cross the "
               "vector.")
        with self.S(txt, cite="M&C §3.1.3, p. 70, Eq. (3.14)") as t:
            T = self.sent_times(t, txt)
            for m in (bL, vR):
                m.clear_updaters()
            self.swap([FadeIn(tt)], keep=[h, vL, divider, bL, omL, omLl, bR, vR], rt=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(tt[4], color=OM, scale_factor=1.12), run_time=1.5)

        nums = VGroup(MathTex(r"\boldsymbol\omega = (0,\ 0,\ 0.5)", font_size=MS, color=OM),
                      MathTex(r"\mathbf v_B = " + rowv(V1, 1), font_size=MS, color=VV),
                      MathTex(r"\boldsymbol\omega\times\mathbf v = " + rowv(WXV, 1), font_size=MS),
                      MathTex(r"\left.\frac{d\mathbf v}{dt}\right|_B = " + rowv(-WXV, 1), font_size=MS, color=RED)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.32).move_to([-3.3, -0.75, 0])
        tip = cR + 1.9 * V1
        rate = VGroup(arrow2(tip, tip + 1.6 * (-WXV), RED, 7, 0.24))
        txt = ("Here is an example. The body turns at zero point five radians per second about b three. Right now, v "
               "has body components zero point six, zero point eight, and zero. Omega cross v is minus zero point four, "
               "zero point three, zero. So from the body, v moves the opposite way.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nums[0])], keep=[h, tt, divider, bR, vR], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(nums[2]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(nums[3]), GrowArrow(rate[0]), run_time=1.4)
            with self.key_after(t, "The rate of a vector depends on the frame you watch from. The two rates differ by omega cross "
                                   "the vector.", cite="M&C §3.1.3, p. 70, Eq. (3.14)") as t2:
                self.seq(t2, [(Circumscribe(tt, color=YELLOW, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 2 · Euler's equations
    # ==================================================================
    def ch_euler(self):
        h = self.heading("2 · Euler's equations")
        l1 = MathTex(r"\boldsymbol\tau", "=", r"\left.\frac{d\mathbf H}{dt}\right|_B", "+",
                     r"\boldsymbol\omega\times\mathbf H", font_size=MT)
        l2 = MathTex(r"\boldsymbol\tau", "=", r"I\dot{\boldsymbol\omega}", "+",
                     r"\boldsymbol\omega\times(I\boldsymbol\omega)", font_size=MT)
        l3 = MathTex(r"I\dot{\boldsymbol\omega}", "=", r"-\boldsymbol\omega\times(I\boldsymbol\omega)", "+",
                     r"\boldsymbol\tau", font_size=56)
        lines = VGroup(l1, l2, l3).arrange(DOWN, buff=0.55).move_to([0, 0.55, 0])
        box = SurroundingRectangle(l3, color=YELLOW, stroke_width=5, buff=0.28)
        note = Tex(r"$\mathbf H = I\boldsymbol\omega$, $\ I$ constant in B", font_size=MS, color=GREY_B)
        note.next_to(lines, RIGHT, buff=0.4).align_to(l2, DOWN)
        if note.get_right()[0] > CX1 - 0.1:
            note.next_to(l2, DOWN, buff=0.05).align_to(l2, RIGHT)
        txt = ("Now apply the theorem to H. Seen in the body, H is I times omega, and I is constant. So the torque "
               "equals I times omega dot, plus omega cross I omega. Rearranged, these are Euler's equations.")
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eqs. (3.80), (3.81)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(l1)], rt=1.0)
            self.at(t, T[2][0])
            self.play(TransformFromCopy(l1, l2), run_time=1.5)
            self.at(t, T[3][0])
            self.play(TransformFromCopy(l2, l3), run_time=1.5)
            self.play(Create(box), run_time=0.8)

        term = SurroundingRectangle(l3[2], color=OM, stroke_width=5, buff=0.06)
        tlab = Text("works even when the torque is zero", font_size=TX, color=OM).next_to(box, DOWN, buff=0.35)
        txt = ("In plain words, omega can change even with no torque. That happens whenever H and omega point in "
               "different directions.")
        with self.S(txt, cite="M&C §3.3.2, pp. 83–84, Eqs. (3.74), (3.81)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([Create(term), FadeIn(tlab)], keep=[h, l1, l2, l3, box], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(l3[2], color=OM, scale_factor=1.08), run_time=1.5)

        # worked example
        v = View(35, 20)
        Ws, Hs, Ds = 1.8, 1.0, 6.0
        v.fit([np.zeros(3), 1.3 * np.eye(3)[0], 1.3 * np.eye(3)[1], 1.3 * np.eye(3)[2], Ws * W2, Hs * H2, Ds * WD2],
              (CX0, -0.6, -2.9, 2.6), pad=0.85)
        fr = body_frame(v, 1.3)
        wa = vec3(v, Ws * W2, OM, r"\boldsymbol\omega", sw=8, tip=0.26)
        ha = vec3(v, Hs * H2, HC, r"\mathbf H", sw=8, tip=0.26)
        da = vec3(v, Ds * WD2, GREEN, r"\dot{\boldsymbol\omega}", sw=8, tip=0.26, loff=(-0.25, 0.5, 0))
        givens = MathTex(r"I = \mathrm{diag}(1,\ 2,\ 3)", font_size=MS).move_to([3.3, 2.1, 0])
        cols = VGroup()
        for lab, val, col, dd in ((r"\boldsymbol\omega", W2, OM, 1), (r"\mathbf H", H2, HC, 1),
                                  (r"\dot{\boldsymbol\omega}", WD2, GREEN, 2)):
            cols.add(VGroup(MathTex(lab, font_size=MS, color=col), colv(val, d=dd, font_size=MS, color=col)).arrange(DOWN, buff=0.25))
        cols.arrange(RIGHT, buff=0.2).move_to([RX, -0.3, 0])
        assert cols.get_left()[0] >= RBOX[0] and cols.get_right()[0] <= RBOX[1], (cols.get_left()[0], cols.get_right()[0])
        notq = MathTex(r"\boldsymbol\tau = \mathbf 0", font_size=MS, color=GREY_B).move_to([3.3, -2.55, 0])
        txt = ("Let's compute it. I is one, two, three, and omega is zero point three, zero, zero point four. Then H "
               "is zero point three, zero, one point two. It leans toward b three, away from omega. So omega dot is "
               "zero point one two along b two, with no torque at all.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), FadeIn(givens)], keep=[h], rt=1.0)
            self.play(FadeIn(wa), FadeIn(cols[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ha), FadeIn(cols[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(ha, color=HC, scale_factor=1.05), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(da), FadeIn(cols[2]), FadeIn(notq), run_time=1.4)

        # trap: full matrix
        Im = VGroup(MathTex("I =", font_size=MT), matrix_tex(IF, decimals=1, font_size=MT)).arrange(RIGHT, buff=0.2)
        Im.move_to([-3.4, 0.6, 0])
        same_w = MathTex(r"\boldsymbol\omega = (0.3,\ 0,\ 0.4)", font_size=MS, color=OM).move_to([-3.4, -1.6, 0])
        good = VGroup(Text("solve the system", font_size=TX, color=GREEN),
                      MathTex(r"\dot{\boldsymbol\omega} = " + rowv(WD_SOLVE), font_size=MS, color=GREEN)
                      ).arrange(DOWN, buff=0.25).move_to([3.3, 1.2, 0])
        bad = VGroup(Text("divide by the diagonal", font_size=TX, color=RED),
                     MathTex(r"\dot{\boldsymbol\omega} = " + rowv(WD_DIV) + r"\ \ \text{wrong}", font_size=MS, color=RED)
                     ).arrange(DOWN, buff=0.25).move_to([3.3, -0.9, 0])
        sim = Text("a simulator needs no principal axes", font_size=TX, color=GREY_B).move_to([0, -2.6, 0])
        txt = ("Here is a trap. If I has off-diagonal elements, you must solve a linear system for omega dot. "
               "Dividing by the diagonal gives the wrong answer. A simulator can simply use the full matrix. It does "
               "not need principal axes.")
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eq. (3.81)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(Im), FadeIn(same_w)], keep=[h], rt=1.0)
            self.play(FadeIn(good), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(bad), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(sim), run_time=1.0)

        # quick check: spin on a principal axis
        v2 = View(35, 20).fit([np.zeros(3)] + [1.3 * np.eye(3)[i] for i in range(3)] + [2.2 * np.eye(3)[2]],
                              (CX0, -0.6, -2.9, 2.6), pad=0.5)
        fr2 = body_frame(v2, 1.3)
        wa2 = vec3(v2, 2.5 * W_PA, OM, r"\boldsymbol\omega", sw=10, tip=0.28, loff=(0.45, -0.6, 0))
        ha2 = vec3(v2, 0.6 * ID @ W_PA, HC, r"\mathbf H", sw=6, tip=0.26, loff=(-0.5, 0, 0))
        qq = VGroup(Text("spin exactly about b3", font_size=TX), Text("no torque", font_size=TX, color=GREY_B),
                    MathTex(r"\dot{\boldsymbol\omega} = \;?", font_size=56, color=YELLOW)).arrange(DOWN, buff=0.35)
        qq.move_to([3.3, 0.6, 0])
        with self.S("Time for a quick check. Spin exactly about a principal axis, with no torque. Does omega change?",
                    tone="question") as t:
            self.swap([FadeIn(fr2), FadeIn(wa2), FadeIn(qq)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        ans = MathTex(r"\boldsymbol\omega\times\mathbf H = \mathbf 0", font_size=MT, color=GREEN).move_to([3.3, -1.7, 0])
        txt = "No. On a principal axis, H lies along omega, so their cross product is zero. The spin stays steady."
        with self.S(txt, cite="M&C §3.3.2, p. 83; §3.3.3.1, p. 85") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ha2), run_time=1.2)
            self.play(FadeIn(ans), run_time=1.0)
            keyf = MathTex(r"I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(I\boldsymbol\omega) + \boldsymbol\tau",
                           font_size=MT, color=YELLOW).move_to([3.3, -1.7, 0])
            with self.key_after(t, "Euler's equations. I omega dot equals minus omega cross I omega, plus the torque.",
                                cite="M&C §3.3.2, p. 84, Eqs. (3.80), (3.81)") as t2:
                self.swap([FadeIn(keyf)], keep=[h, fr2, wa2, ha2, qq[0], qq[1]], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=YELLOW, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 3 · Reaction wheels
    # ==================================================================
    def ch_wheels(self):
        h = self.heading("3 · Reaction wheels")
        c = np.array([-3.5, -0.5, 0])
        bang, wang = ValueTracker(0.0), ValueTracker(0.0)

        def body_():
            sq = Square(3.0, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(c)
            mark = Line(c + 1.15 * RIGHT, c + 1.45 * RIGHT, color=WHITE, stroke_width=7)
            return VGroup(sq, mark).rotate(bang.get_value(), about_point=c)

        def wheel_():
            w = VGroup(Circle(0.85, color=WH, stroke_width=6, fill_color=WH, fill_opacity=0.15).move_to(c),
                       Line(c, c + 0.85 * UP, color=WH, stroke_width=6), Dot(c, radius=0.08, color=WH))
            return w.rotate(wang.get_value(), about_point=c)
        bd = always_redraw(body_)
        wh = always_redraw(wheel_)
        top = Text("top view: wheel axis along b3", font_size=TS, color=GREY_B).move_to([-3.5, 2.2, 0])
        Ht = MathTex(r"\mathbf H", "=", r"I\boldsymbol\omega", "+", r"\mathbf h", font_size=56).move_to([3.3, 1.7, 0])
        Ht[4].set_color(WH)
        Ht[2].set_color(HC)
        n1 = VGroup(Text("h: wheel momentum,", font_size=TS, color=WH),
                    Text("relative to the body", font_size=TS, color=WH)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        n2 = VGroup(Text("I: whole spacecraft,", font_size=TS, color=HC),
                    Text("wheels not spinning", font_size=TS, color=HC)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        VGroup(n1, n2).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([3.4, 0.0, 0])
        assert VGroup(n1, n2).get_right()[0] <= RBOX[1] and VGroup(n1, n2).get_left()[0] >= RBOX[0]
        txt = ("Now add a reaction wheel. It stores momentum h, relative to the body. The total is I omega plus h. "
               "Here I is the whole spacecraft, with the wheels included but not spinning.")
        with self.S(txt, cite="M&C Problem 3.8, p. 120; §3.3.5.1, p. 100") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(bd), FadeIn(top)], rt=1.0)
            self.play(FadeIn(wh), run_time=0.8)
            self.at(t, T[1][0])
            self.play(wang.animate(rate_func=linear).set_value(2 * PI), FadeIn(n1), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(Ht), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(n2), run_time=1.0)

        eq = MathTex(r"I\dot{\boldsymbol\omega}", "=", r"-\boldsymbol\omega\times(I\boldsymbol\omega+\mathbf h)", "-",
                     r"\dot{\mathbf h}", "+", r"\boldsymbol\tau", font_size=56)
        for k_, dx_ in ((2, 0.12), (3, 0.3), (5, 0.3)):
            eq[k_:].shift(dx_ * RIGHT)
        eq.move_to([0, 0.6, 0])
        b1 = SurroundingRectangle(VGroup(eq[3], eq[4]), color=WH, stroke_width=5, buff=0.12)
        b2 = SurroundingRectangle(eq[2], color=OM, stroke_width=5, buff=0.12)
        assert b2.get_right()[0] + 0.04 < b1.get_left()[0] and b1.get_right()[0] + 0.04 < eq[5].get_left()[0]
        assert eq[1].get_right()[0] + 0.02 < b2.get_left()[0]
        l1 = Text("the wheel pushes the body", font_size=TX, color=WH).next_to(b1, DOWN, buff=0.35)
        l2 = Tex(r"includes $\boldsymbol\omega\times\mathbf h$", font_size=MS, color=OM).next_to(b2, UP, buff=0.35)
        txt = ("Repeat the same steps, and you get two new terms. The wheel acts on the body through minus h dot. "
               "And omega cross h couples the stored momentum to the body rate.")
        with self.S(txt, cite="M&C Problem 3.8, p. 120; §3.3.5.1, p. 102, Eq. (3.147)") as t:
            T = self.sent_times(t, txt)
            for m in (bd, wh):
                m.clear_updaters()
            self.swap([FadeIn(eq)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(b1), FadeIn(l1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(b2), FadeIn(l2), run_time=1.2)

        bang.set_value(0.0)
        wang.set_value(0.0)
        bd2 = always_redraw(body_)
        wh2 = always_redraw(wheel_)
        rest = Text("body at rest, wheel spins up", font_size=TX, color=GREY_B).move_to([3.4, 1.4, 0])
        with self.S("The body is at rest. Then the motor spins the wheel up. What does the body do?",
                    tone="question") as t:
            self.swap([FadeIn(bd2), FadeIn(wh2), FadeIn(top), FadeIn(rest)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        cons = VGroup(MathTex(r"I\boldsymbol\omega + \mathbf h = \mathbf 0", font_size=MT),
                      MathTex(r"h_3 = 0.6,\ \ I_3 = 3", font_size=MS, color=WH),
                      MathTex(rf"\omega_3 = {W_UP[2]:.1f}\ \mathrm{{rad/s}}", font_size=MT, color=HC)
                      ).arrange(DOWN, buff=0.4).move_to([3.3, -0.4, 0])
        wsp = self.spin_arc(c + np.array([2.1, -1.9, 0]), 0.35, HC, cw=True)
        txt = ("The body turns the other way. Internal torques cannot change the total momentum. With h at zero point six "
               "along b three, and I three equal to three, the body turns at minus zero point two radians per second.")
        with self.S(txt, cite="M&C §3.3.1, p. 78, Eq. (3.53); §3.3.7, p. 111") as t:
            T = self.sent_times(t, txt)
            self.play(wang.animate(rate_func=rate_functions.ease_in_quad).set_value(6 * PI),
                      bang.animate(rate_func=rate_functions.ease_in_quad).set_value(-0.7), run_time=3.0)
            wb, ww = 2 * 0.7 / 3.0, 2 * 6 * PI / 3.0          # end rates of the spin-up: both keep turning

            def turn(d, *extra):
                self.play(*extra, bang.animate(rate_func=linear).increment_value(-wb * d),
                          wang.animate(rate_func=linear).increment_value(ww * d), run_time=d)
            d = T[1][0] - (self.renderer.time - t.start)
            if d > 0.3:
                turn(d)
            turn(1.0, FadeIn(cons[0]))
            d = T[2][0] - (self.renderer.time - t.start)
            if d > 0.3:
                turn(d)
            turn(1.0, FadeIn(cons[1]))
            turn(1.0, FadeIn(cons[2]))
            if t.remaining > 0.4:
                turn(t.remaining - 0.1)

        v = View(35, 20)
        Ws, Hs, Ps = 7.0, 1.6, 16.0
        v.fit([np.zeros(3)] + [1.3 * np.eye(3)[i] for i in range(3)] + [Ws * W3, Hs * HW, Ps * PUSH],
              (CX0, -0.6, -2.9, 2.6), pad=0.85)
        fr = body_frame(v, 1.3)
        wa = vec3(v, Ws * W3, OM, r"\boldsymbol\omega", sw=8, tip=0.26, loff=(0.35, -0.3, 0))
        hb = vec3(v, Hs * HW, WH, r"\mathbf h", sw=8, tip=0.26, loff=(0.45, -0.35, 0))
        qq = VGroup(Text("wheel at constant speed", font_size=TX, color=WH), Text("body turns about b1", font_size=TX, color=OM),
                    Text("does the wheel push?", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.3).move_to([3.3, 1.2, 0])
        for m in (bd2, wh2):
            m.clear_updaters()
        with self.S("Time for a quick check. The wheel now runs at constant speed, and the body turns about b one. "
                    "Does the wheel still push on it?", tone="question") as t:
            self.swap([FadeIn(fr), FadeIn(wa), FadeIn(hb), FadeIn(qq)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        pa = vec3(v, Ps * PUSH, GREEN, None, sw=8, tip=0.26)
        pv = MathTex(r"-\boldsymbol\omega\times\mathbf h = (0,\ 0.06,\ 0)", font_size=MS, color=GREEN).move_to([3.3, -1.3, 0])
        d4 = Text("components: derivation D4", font_size=TS, color=GREY_B).move_to([3.55, -2.5, 0])
        txt = ("Yes. Omega cross h is not zero. With omega at zero point one about b one, and h at zero point six "
               "about b three, the push is zero point zero six along b two. Writing it out in components is "
               "derivation D four.")
        with self.S(txt, cite="M&C Problem 3.8, p. 120") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qq[2]), run_time=0.6)
            self.at(t, T[2][0])
            self.play(GrowArrow(pa[0]), FadeIn(pv), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(d4), run_time=1.0)
            keyf = MathTex(r"-\dot{\mathbf h}\quad\text{and}\quad-\boldsymbol\omega\times\mathbf h", font_size=MT,
                           color=YELLOW).move_to([3.3, -1.3, 0])
            with self.key_after(t, "A wheel acts on the body through minus h dot, and through omega cross h, even at "
                                   "constant speed.", cite="M&C Problem 3.8, p. 120") as t2:
                self.swap([FadeIn(keyf)], keep=[h, fr, wa, hb, pa, qq[0], qq[1], d4], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=YELLOW, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 4 · Two invariants
    # ==================================================================
    def sphere_view(self):
        v = View(38, 22)
        v.s = 1.8
        v.o = np.array([-3.4, -0.2, 0])
        return v

    def ch_invariants(self):
        h = self.heading("4 · Two invariants")
        c1 = VGroup(MathTex(r"\mathbf H_N = A_{BN}^T\, I\boldsymbol\omega", font_size=MT, color=HC),
                    Text("constant vector, so constant length", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.3)
        c2 = VGroup(MathTex(r"T = \tfrac12\,\boldsymbol\omega^T I\boldsymbol\omega", font_size=MT, color=OM),
                    Text("constant kinetic energy", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.3)
        VGroup(c1, c2).arrange(DOWN, buff=0.8).move_to([0, 0.3, 0])
        nt = MathTex(r"\boldsymbol\tau = \mathbf 0,\ \ \mathbf h = \mathbf 0", font_size=MS, color=GREY_B).move_to([0, -2.5, 0])
        txt = ("Now remove all torques and wheels. Two things stay constant. First, the angular momentum vector in "
               "inertial space, and so its length. Second, the kinetic energy T, equal to half of omega transpose I omega.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.75)–(3.77)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(nt)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(c1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(c2), run_time=1.2)

        # sign-error table
        hdr = VGroup(Text("after 20 s", font_size=TX, color=GREY_B), Text("correct", font_size=TX, color=GREEN),
                     Text("sign flipped", font_size=TX, color=RED))
        rows = [
            (MathTex(r"\|\mathbf H\|", font_size=MS), MathTex(f"{np.linalg.norm(HN_OK):.2f}", font_size=MS, color=GREEN),
             MathTex(f"{np.linalg.norm(IV * _bad[9:]):.2f}", font_size=MS, color=GREEN)),
            (MathTex("T", font_size=MS), MathTex(f"{0.5 * _ok[9:] @ (IV * _ok[9:]):.3f}", font_size=MS, color=GREEN),
             MathTex(f"{0.5 * _bad[9:] @ (IV * _bad[9:]):.3f}", font_size=MS, color=GREEN)),
            (MathTex(r"\mathbf H_N", font_size=MS), MathTex(rowv(HN_OK), font_size=MS, color=GREEN),
             MathTex(rowv(HN_BAD), font_size=MS, color=RED)),
        ]
        xs = [-5.0, -1.6, 3.4]
        ys = [1.6, 0.5, -0.5, -1.5]
        tab = VGroup()
        for j, m in enumerate(hdr):
            tab.add(m.move_to([xs[j], ys[0], 0]))
        for i, r in enumerate(rows):
            for j, m in enumerate(r):
                tab.add(m.move_to([xs[j], ys[i + 1], 0]))
        start = MathTex(r"\mathbf H_N(0) = " + rowv(HN0), font_size=MS, color=GREY_B).move_to([0, -2.6, 0])
        txt = ("Here is a trap for your simulator. In this run, the sign of omega cross I omega is flipped. Both "
               "numbers still stay constant. Of these checks, only the vector H in inertial space reveals the error.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(VGroup(*tab[:3]))], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(start), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(VGroup(*tab[3:9])), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(VGroup(*tab[9:12])), run_time=1.2)
            self.play(Indicate(tab[11], color=RED, scale_factor=1.1), run_time=1.2)

        # the sphere and the ellipsoid
        v = self.sphere_view()
        sb = self.sphere_base(v)
        Pm = v.P2()
        Cm = Pm @ np.diag(LV_DEMO * IV) @ Pm.T
        Lc = np.linalg.cholesky(Cm)
        ell_pts = [v.o + v.s * np.array([*(Lc @ [np.cos(a), np.sin(a)]), 0]) for a in np.linspace(0, TAU, 120)]
        ell = polyline(ell_pts, YELLOW, 4)
        ell.set_fill(YELLOW, opacity=0.07)
        ell.audit_ok = True
        # labels of the sphere move clear of the ellipse while it is shown
        lab_m, lab_i = sb[2][0], sb[2][1]
        home_m, home_i = lab_m.get_center().copy(), lab_i.get_center().copy()
        p_bl = min(ell_pts, key=lambda q: q[0] + q[1])
        away_m = p_bl + np.array([-lab_m.width / 2 - 0.05, -lab_m.height / 2 - 0.1, 0])
        away_i = np.array([ell.get_right()[0] + 0.12 + lab_i.width / 2, home_i[1], 0])
        assert away_m[0] - lab_m.width / 2 >= CX0 and away_i[0] + lab_i.width / 2 <= 2.0, (away_m, away_i)
        demo = VGroup(*[sphere_curve(v, p, C1, 7) for p in family_path(LV_DEMO)])     # circles the minor axis: minor colour
        kk = ValueTracker(0.0)

        def dot_():
            i = int(np.clip(kk.get_value(), 0, len(H_DEMO) - 1))
            x = H_DEMO[i]
            return Dot(v.p(x), radius=0.13, color=HC).set_opacity(1.0 if x @ v.dir() >= 0 else 0.4)
        dt = always_redraw(dot_)
        f1 = MathTex(r"\|\mathbf H_B\| = H", font_size=MT, color=WHITE).move_to([3.9, 1.8, 0])
        f2 = MathTex(r"\frac{H_1^2}{I_1} + \frac{H_2^2}{I_2} + \frac{H_3^2}{I_3} = 2T", font_size=MT, color=YELLOW
                     ).move_to([3.9, 0.3, 0])
        f3 = VGroup(Text("H moves where", font_size=TS, color=HC), Text("the two meet", font_size=TS, color=HC)
                    ).arrange(DOWN, buff=0.1).move_to([3.9, -1.4, 0])
        txt = ("Watch H in body components. Its length is fixed, so its tip stays on a sphere. The energy is fixed too, so "
               "H also stays on an ellipsoid. So H moves along the line where the two surfaces meet.")
        with self.S(txt, cite="M&C §3.3.3.1, pp. 85–86, Eq. (3.85)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sb)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(f1), Indicate(sb[0], color=WHITE, scale_factor=1.03), run_time=1.3)
            self.at(t, T[2][0])
            self.play(FadeIn(ell), FadeIn(f2), lab_m.animate.move_to(away_m), lab_i.animate.move_to(away_i),
                      run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(demo), FadeIn(f3), run_time=1.5)
            self.add(dt)
            self.play(kk.animate(rate_func=linear).set_value(len(H_DEMO) - 1), run_time=max(2.0, t.remaining - 0.5))

        fam = VGroup()
        for lv in MINOR_LEVELS:
            fam.add(*[sphere_curve(v, p, C1, 5) for p in family_path(lv)])
        for lv in MAJOR_LEVELS:
            fam.add(*[sphere_curve(v, p, C3, 5) for p in family_path(lv)])
        seps = VGroup(*[sphere_curve(v, separatrix(s), C2, 7) for s in (1, -1)])
        lab_min = Text("circle the minor axis", font_size=TS, color=C1)
        lab_maj = Text("circle the major axis", font_size=TS, color=C3)
        lab_sep = VGroup(Text("boundary curves:", font_size=TS, color=C2),
                         Text("the separatrices", font_size=TS, color=C2)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        lab_pol = VGroup(Text("path of omega:", font_size=TS, color=GREY_B),
                         Text("the polhode", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        VGroup(lab_min, lab_maj, lab_sep, lab_pol).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([3.9, 0.3, 0])
        txt = ("Here are many such paths. Some circle the major axis, others circle the minor axis. Between the two "
               "families run two boundary curves. They cross at the intermediate axis. The matching path of omega has "
               "its own name. You see it on the right.")
        with self.S(txt, cite="M&C §3.3.3.1, pp. 86–87, Eqs. (3.89), (3.90), Fig. 3.2; §3.3.3.3, p. 89") as t:
            T = self.sent_times(t, txt)
            dt.clear_updaters()
            self.swap([FadeIn(fam[6:]), FadeIn(lab_maj), lab_m.animate.move_to(home_m), lab_i.animate.move_to(home_i)],
                      keep=[h, sb], rt=1.2)
            self.play(FadeIn(fam[:6]), FadeIn(lab_min), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(seps), FadeIn(lab_sep), run_time=1.6)
            self.at(t, T[3][0])
            self.play(Indicate(sb[1][2], color=C2, scale_factor=1.8), Indicate(sb[1][3], color=C2, scale_factor=1.8),
                      run_time=1.4)
            self.at(t, T[4][0])
            self.play(FadeIn(lab_pol), run_time=1.0)

        rng_ = MathTex(r"I_{min} \le \frac{H^2}{2T} \le I_{max}", font_size=MT).move_to([3.9, 0.9, 0])
        which = VGroup(VGroup(Text("compare with", font_size=TS, color=YELLOW),
                              Text("which moment?", font_size=TS, color=YELLOW)).arrange(DOWN, buff=0.12),
                       VGroup(Text("your question", font_size=TS, color=GREY_B),
                              Text("in the lesson", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
                       ).arrange(DOWN, buff=0.4).move_to([3.9, -1.2, 0])
        txt = ("One number tells you the family. H squared over two T always lies between the smallest and the "
               "largest moment. Which moment you compare it with is your question in the lesson.")
        with self.S(txt, cite="M&C §3.3.3.1, p. 87, Eq. (3.86)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rng_)], keep=[h, sb, fam, seps], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(which), run_time=1.2)

        qq = VGroup(Text("a path around the", font_size=TS, color=YELLOW),
                    Text("intermediate axis?", font_size=TS, color=YELLOW)).arrange(DOWN, buff=0.12).move_to([3.9, 1.2, 0])
        with self.S("Time for a quick check. Does any path circle the intermediate axis?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=[h, sb, fam, seps], rt=1.0)
        self.wait(QPAUSE)

        no = VGroup(Text("no stable motion", font_size=TS, color=C2), Text("about that axis", font_size=TS, color=C2)
                    ).arrange(DOWN, buff=0.12).move_to([3.9, -0.4, 0])
        txt = ("No. Only the two boundary curves pass through the intermediate axis. There is no stable motion about that "
               "axis.")
        with self.S(txt, cite="M&C §3.3.3.1, p. 87") as t:
            self.seq(t, [(Indicate(seps, color=C2, scale_factor=1.0), 1.5), (FadeIn(no), 1.0)])
            keyf = VGroup(Text("constant length", font_size=TS, color=YELLOW),
                          Text("and energy:", font_size=TS, color=YELLOW),
                          Text("sphere meets ellipsoid", font_size=TS, color=YELLOW)).arrange(DOWN, buff=0.12)
            keyf.move_to([3.9, -2.1, 0])
            with self.key_after(t, "Constant length and constant energy. H moves where the sphere and the ellipsoid "
                                   "meet.", cite="M&C §3.3.3.1, pp. 85–86, Eq. (3.85)") as t2:
                self.swap([FadeIn(keyf)], keep=[h, sb, fam, seps, qq, no], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=YELLOW, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 5 · Spin stability
    # ==================================================================
    def ch_stability(self):
        h = self.heading("5 · Spin stability")
        xs = [-4.4, 0.0, 4.4]
        views = []
        for k in range(3):
            vk = View(30, 18)
            vk.s = 1.45
            vk.o = np.array([xs[k], 0.15, 0])
            views.append(vk)
        st = ValueTracker(0.0)

        def boxes(i):
            def f():
                tt = st.get_value()
                A = SPIN[i].sol(tt)[:9].reshape(3, 3)
                return self.box_wire(views[i], A, BOX, i)
            return f
        bx = [always_redraw(boxes(i)) for i in range(3)]
        labs = VGroup(*[Text(n, font_size=TX, color=col).move_to([xs[i], -2.35, 0])
                        for i, (n, col) in enumerate((("minor", C1), ("intermediate", C2), ("major", C3)))])
        sub = Text("flat box, I = diag(1, 2, 3), small wobble", font_size=TS, color=GREY_B).move_to([0, 2.35, 0])
        txt = ("Three flat boxes spin, one about each principal axis. Each starts with a tiny wobble. Which one "
               "will fail?")
        with self.S(txt, tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.swap([FadeIn(h), *[FadeIn(b) for b in bx], FadeIn(labs)], rt=1.2)
            self.play(FadeIn(sub), run_time=0.8)
        self.wait(PAUSE)

        txt = ("Watch them. The boxes on the minor and the major axis keep spinning steadily. The one on the "
               "intermediate axis does not. After about two turns, the box flips over.")
        with self.S(txt, cite="M&C §3.3.3.1, pp. 85–87") as t:
            self.play(st.animate(rate_func=linear).set_value(SHOW_T), run_time=max(4.0, t.remaining - 1.6))
            self.play(Indicate(labs[1], color=C2, scale_factor=1.15), run_time=1.2)

        # rates plot
        ax = Axes(x_range=[0, PLOT_T, 10], y_range=[-1.2, 1.2, 1], x_length=10.5, y_length=4.2, tips=False,
                  axis_config={"stroke_width": 4, "color": GREY_B}).move_to([-0.3, -0.35, 0])
        curves = VGroup(*[polyline([ax.c2p(x, y) for x, y in zip(_tp, W_PLOT[i])], col, 6)
                          for i, col in enumerate((C1, C2, C3))])
        ylab = VGroup(MathTex("+1", font_size=MS).next_to(ax.c2p(0, 1), LEFT, buff=0.32),
                      MathTex("-1", font_size=MS).next_to(ax.c2p(0, -1), LEFT, buff=0.32))
        xlab = MathTex(r"t = 60\ \mathrm{s}", font_size=MS).next_to(ax.c2p(PLOT_T, -1.2), DOWN, buff=0.15)
        xlab.align_to(ax.c2p(PLOT_T, 0), RIGHT)
        leg = VGroup(*[MathTex(fr"\omega_{i + 1}", font_size=MS, color=col) for i, col in enumerate((C1, C2, C3))]
                     ).arrange(DOWN, buff=0.25).next_to(ax, RIGHT, buff=0.3)
        per = Text("periodic, with a long period", font_size=TX, color=GREY_B).move_to([0, 2.35, 0])
        txt = ("Here are the body rates of the flipping box. Omega two swings from plus one to minus one, and back. "
               "Near a boundary curve, the motion is still periodic, with a long period. So the flips repeat.")
        with self.S(txt, cite="M&C §3.3.4.2, pp. 95–96") as t:
            T = self.sent_times(t, txt)
            for b in bx:
                b.clear_updaters()
            self.swap([Create(ax), FadeIn(ylab), FadeIn(xlab), FadeIn(leg)], keep=[h], rt=1.0)
            self.play(Create(curves[1]), run_time=2.5)
            self.play(Create(curves[0]), Create(curves[2]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(per), run_time=1.0)

        lin = MathTex(r"\ddot\omega_j = -k\,\omega_j", font_size=60).move_to([0, 1.7, 0])
        xx = np.linspace(0, 6, 80)
        cL, cR = np.array([-3.4, -1.0, 0]), np.array([3.4, -1.0, 0])
        osc = polyline([cL + np.array([x * 0.6 - 1.8, 0.7 * np.cos(2.2 * x), 0]) for x in xx], GREEN, 6)
        grow = polyline([cR + np.array([x * 0.6 - 1.8, 0.03 * np.exp(0.75 * x), 0]) for x in xx
                         if 0.03 * np.exp(0.75 * x) <= 1.5], RED, 6)
        baseL = Line(cL + np.array([-1.9, 0, 0]), cL + np.array([1.9, 0, 0]), color=GREY_B, stroke_width=4)
        baseR = Line(cR + np.array([-1.9, 0, 0]), cR + np.array([1.9, 0, 0]), color=GREY_B, stroke_width=4)
        kp = MathTex(r"k > 0:\ \text{oscillates}", font_size=MS, color=GREEN).move_to(cL + np.array([0, -1.55, 0]))
        kn = MathTex(r"k < 0:\ \text{grows}", font_size=MS, color=RED).move_to(cR + np.array([0, -1.55, 0]))
        d3 = Text("find k: derivation D3", font_size=TX, color=YELLOW).move_to([0, 0.55, 0])
        txt = ("Why does this happen? Linearize Euler's equations near the spin. For positive k, the wobble "
               "oscillates. For negative k, it grows exponentially. Finding k is derivation D three.")
        with self.S(txt, cite="M&C §3.3.3.1, p. 86") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lin)], keep=[h], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(baseL), Create(osc), FadeIn(kp), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(baseR), Create(grow), FadeIn(kn), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(d3), run_time=1.0)

        # tennis racket, phone, wing nut
        pc = np.array([-3.6, -0.5, 0])
        phone = VGroup(RoundedRectangle(width=1.7, height=3.2, corner_radius=0.25, color=WHITE, stroke_width=5,
                                        fill_color=GREY_D, fill_opacity=1).move_to(pc),
                       Dot(pc + np.array([-0.45, 1.25, 0]), radius=0.12, color=YELLOW))
        iax = DashedLine(pc + 1.6 * LEFT, pc + 1.6 * RIGHT, color=C2, stroke_width=5, dash_length=0.14)
        iax.audit_ok = True
        ilab = Text("intermediate axis", font_size=TS, color=C2).move_to(pc + np.array([0, -2.15, 0]))
        facts = VGroup(Text("tennis racket, phone:", font_size=TX), Text("an extra half turn", font_size=TX, color=YELLOW),
                       Text("Dzhanibekov, 1985:", font_size=TX), Text("a spinning wing nut", font_size=TX, color=YELLOW),
                       Text("flips after many turns", font_size=TX, color=YELLOW)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([2.9, 0.1, 0])
        facts[2].shift(0.25 * DOWN)
        facts[3:].shift(0.25 * DOWN)
        txt = ("You can see this on Earth. Throw a tennis racket or a phone, spinning about the intermediate axis. "
               "It makes an extra half turn. And in zero gravity, the cosmonaut Dzhanibekov saw a spinning wing nut "
               "flip suddenly, after many turns.")
        with self.S(txt, cite="Mardešić et al. 2020, p. 1; Suppl. Sec. 1, p. 9") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(phone), FadeIn(iax), FadeIn(ilab)], keep=[h], rt=1.0)
            self.play(FadeIn(facts[:2]), run_time=0.8)
            self.at(t, T[1][0])
            grp = VGroup(phone)
            self.play(Rotate(grp, angle=TAU, axis=RIGHT, about_point=pc), run_time=1.6, rate_func=linear)
            self.at(t, T[2][0])
            self.play(Rotate(grp, angle=PI, axis=UP, about_point=pc), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(facts[2:]), run_time=1.2)

        vq = View(30, 18)
        vq.s = 1.7
        vq.o = np.array([-3.4, 0.3, 0])
        sq = ValueTracker(0.0)
        mbox = always_redraw(lambda: self.box_wire(vq, SPIN[0].sol(sq.get_value())[:9].reshape(3, 3), BOX, 0))
        mlab = Text("minor", font_size=TX, color=C1).move_to([-3.4, -2.35, 0])
        qa = Text("rigid, no energy loss", font_size=TX, color=GREY_B).move_to([3.3, 2.0, 0])
        qm = VGroup(Text("spin about the minor", font_size=TX, color=YELLOW),
                    Text("axis: stable?", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.15).move_to([3.3, 0.9, 0])
        with self.S("Time for a quick check. A rigid body spins about its minor axis, with no energy loss. Is that "
                    "spin stable?", tone="question") as t:
            self.swap([FadeIn(mbox), FadeIn(mlab), FadeIn(qa), FadeIn(qm)], keep=[h], rt=1.0)
        self.wait(QPAUSE)

        yes = Text("yes: it stays steady", font_size=TX, color=GREEN).move_to([3.3, -0.3, 0])
        txt = "Yes. For a rigid body, the minor axis is stable too."
        with self.S(txt, cite="M&C §3.3.3.1, pp. 85–86") as t:
            self.play(FadeIn(yes), sq.animate(rate_func=linear).set_value(SHOW_T), run_time=max(1.5, t.remaining - 0.6))
            keyf = VGroup(Text("major or minor: stable", font_size=TX, color=YELLOW),
                          Text("intermediate: unstable", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.2)
            keyf.move_to([3.3, -1.75, 0])
            with self.key_after(t, "Spin about the major or the minor axis is stable. Spin about the intermediate axis "
                                   "is not.", cite="M&C §3.3.3.1, pp. 85–87") as t2:
                mbox.clear_updaters()
                self.swap([FadeIn(keyf)], keep=[h, mbox, mlab, qa, qm, yes], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=YELLOW, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 6 · Energy loss
    # ==================================================================
    def ch_dissipation(self):
        h = self.heading("6 · Energy loss")
        base_y = -2.4
        tv = ValueTracker(E_SPIN[0])
        Hbar = Rectangle(width=1.0, height=3.4, stroke_width=0, fill_color=HC, fill_opacity=0.9)
        Hbar.move_to([-4.6, base_y + 1.7, 0])
        Tbar = always_redraw(lambda: Rectangle(width=1.0, height=max(0.05, 6.8 * tv.get_value()), stroke_width=0,
                                               fill_color=OM, fill_opacity=0.9)
                             .move_to([-2.8, base_y + 3.4 * tv.get_value(), 0]))
        bl = Line([-5.4, base_y, 0], [-2.0, base_y, 0], color=GREY_B, stroke_width=4)
        lH = MathTex(r"\|\mathbf H\|", font_size=MS, color=HC).move_to([-4.6, base_y + 3.85, 0])
        lT = MathTex("T", font_size=MS, color=OM).move_to([-2.8, base_y + 3.85, 0])
        causes = VGroup(Text("fuel slosh", font_size=TX), Text("flexible parts", font_size=TX)
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.0, 1.2, 0])
        keepH = Text("internal forces keep H", font_size=TX, color=HC).move_to([3.0, -0.6, 0])
        loseT = Text("but energy drains away", font_size=TX, color=OM).move_to([3.0, -1.5, 0])
        txt = ("Real spacecraft are not perfectly rigid. Fuel slosh and flexible parts dissipate kinetic energy. But "
               "internal forces cannot change H. So the body keeps its momentum, and loses energy.")
        with self.S(txt, cite="M&C §3.3.5, p. 99; §3.3.5.2, p. 102; §3.3.3.2, p. 88; §3.3.1, p. 78, Eq. (3.53)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), Create(bl), FadeIn(Hbar), FadeIn(Tbar), FadeIn(lH), FadeIn(lT)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(causes), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(keepH), Indicate(Hbar, color=HC, scale_factor=1.05), run_time=1.3)
            self.at(t, T[3][0])
            self.play(FadeIn(loseT), tv.animate(rate_func=smooth).set_value(E_SPIN[2]), run_time=max(1.5, t.remaining - 0.6))

        # energy ladder
        lad_x0, lad_x1, y0, sc = -5.6, -1.6, -2.5, 9.0
        levels = VGroup()
        for i, (n, col) in enumerate((("minor", C1), ("intermediate", C2), ("major", C3))):
            y = y0 + sc * E_SPIN[i] - sc * E_SPIN[2] + 0.3
            levels.add(VGroup(Line([lad_x0, y, 0], [lad_x1, y, 0], color=col, stroke_width=8),
                              Text(n, font_size=TS, color=col).next_to([lad_x1, y, 0], RIGHT, buff=0.2)))
        ball = Dot(levels[0][0].get_center(), radius=0.2, color=WHITE)
        fT = MathTex(r"T = \frac{H^2}{2\,I_i}", font_size=56).move_to([4.0, 1.6, 0])
        fH = VGroup(Text("pure spin about axis i,", font_size=TS, color=GREY_B),
                    Text("H fixed", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.1).move_to([4.0, 0.2, 0])
        low = VGroup(Text("largest moment:", font_size=TS, color=C3),
                     Text("lowest energy", font_size=TS, color=C3)).arrange(DOWN, buff=0.1).move_to([4.0, -1.2, 0])
        txt = ("For a pure spin about one axis, the energy is H squared over two times that moment. With H fixed, the "
               "largest moment gives the lowest energy. So the energy drains toward a spin about the major axis.")
        with self.S(txt, cite="M&C §3.3.3.1, pp. 86–87, Eqs. (3.85), (3.86); §3.3.3.2, p. 88") as t:
            T = self.sent_times(t, txt)
            Tbar.clear_updaters()
            self.swap([FadeIn(levels), FadeIn(fT), FadeIn(fH)], keep=[h], rt=1.2)
            self.play(FadeIn(ball), run_time=0.6)
            self.at(t, T[1][0])
            self.play(FadeIn(low), Indicate(levels[2], color=C3, scale_factor=1.05), run_time=1.4)
            self.at(t, T[2][0])
            self.play(ball.animate.move_to(levels[1][0].get_center()), run_time=1.2)
            self.play(ball.animate.move_to(levels[2][0].get_center()), run_time=1.2)

        # the damped path on the sphere (sketch)
        v = self.sphere_view()
        sb = self.sphere_base(v)
        seps = VGroup(*[sphere_curve(v, separatrix(s), C2, 5) for s in (1, -1)])
        kk = ValueTracker(1.0)

        def path_():
            n = int(np.clip(kk.get_value(), 2, len(H_DAMP)))
            return sphere_curve(v, H_DAMP[:n], HC, 6, back=0.3)

        def head_():
            n = int(np.clip(kk.get_value(), 1, len(H_DAMP))) - 1
            x = H_DAMP[n]
            return Dot(v.p(x), radius=0.13, color=WHITE).set_opacity(1.0 if x @ v.dir() >= 0 else 0.45)
        pth = always_redraw(path_)
        hd = always_redraw(head_)
        sk = Text("sketch, damping added", font_size=TS, color=GREY_B).move_to([3.9, 2.2, 0])
        steps = VGroup(Text("1. wobble grows", font_size=TS, color=C1),
                       Text("2. crosses a separatrix", font_size=TS, color=C2),
                       Text("3. settles on major axis", font_size=TS, color=C3)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([3.9, 0.2, 0])
        n_cross = int(np.argmax((H_DAMP ** 2) @ iI < iI[1]))
        txt = ("Watch it on the sphere. Near the minor axis, the wobble slowly grows. Then the path crosses a boundary curve, "
               "and settles on the major axis. Which end it reaches depends on where it crosses.")
        with self.S(txt, cite="M&C §3.3.3.2, p. 88") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sb), FadeIn(seps), FadeIn(sk)], keep=[h], rt=1.0)
            self.add(pth, hd)
            self.at(t, T[1][0])
            self.play(FadeIn(steps[0]), kk.animate(rate_func=linear).set_value(n_cross), run_time=max(2.0, T[2][0] - T[1][0]))
            self.play(FadeIn(steps[1]), run_time=0.6)
            self.play(FadeIn(steps[2]), kk.animate(rate_func=linear).set_value(len(H_DAMP)),
                      run_time=max(2.0, T[3][0] - (self.renderer.time - t.start)))
            self.at(t, T[3][0])
            self.play(Indicate(sb[1][4], color=C3, scale_factor=1.8), Indicate(sb[1][5], color=C3, scale_factor=1.8),
                      run_time=1.4)

        # Explorer 1
        pc = np.array([-3.4, 0.6, 0])
        pen = self.pencil(3.8).move_to(pc)
        axl = DashedLine(pc + 2.6 * LEFT, pc + 2.8 * RIGHT, color=C1, stroke_width=5, dash_length=0.14)
        axl.audit_ok = True
        lab1 = Text("planned: spin about the long axis", font_size=TS, color=C1).move_to([-2.4, 1.7, 0])
        fc = np.array([3.3, -0.4, 0])
        pen2 = self.pencil(2.8, 0.42).move_to(fc)
        ring = VGroup(Circle(0.2, color=RED, stroke_width=5).move_to(fc), Dot(fc, radius=0.07, color=RED))
        ring.audit_ok = True
        lab2 = Text("flat spin", font_size=TX, color=RED).move_to([5.4, 1.7, 0])
        expl = Text("Explorer 1 (sketch)", font_size=TX, color=GREY_B).move_to([-3.4, -1.5, 0])
        ant = Text("energy loss in flexible wire antennas", font_size=TS, color=YELLOW).move_to([0, -2.6, 0])
        txt = ("That is what happened to Explorer one, from lesson one. It was meant to spin about its long axis, its "
               "minor axis. It ended up in a flat spin. The book attributes this to energy loss in its flexible wire "
               "antennas.")
        with self.S(txt, cite="M&C §3.3.3.2, p. 88") as t:
            T = self.sent_times(t, txt)
            for m in (pth, hd):
                m.clear_updaters()
            self.swap([FadeIn(pen), FadeIn(expl)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(axl), FadeIn(lab1), run_time=1.3)
            self.at(t, T[2][0])
            self.play(FadeIn(pen2), FadeIn(ring), FadeIn(lab2), run_time=0.8)
            self.play(Rotate(pen2, angle=PI, about_point=fc), run_time=1.5, rate_func=linear)
            self.at(t, T[3][0])
            self.play(FadeIn(ant), Rotate(pen2, angle=PI, about_point=fc), run_time=1.5, rate_func=linear)

        dc = np.array([-3.4, -0.4, 0])
        disk = VGroup(Ellipse(width=3.6, height=1.1, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1)
                      .move_to(dc))
        sax = arrow2(dc, dc + 2.2 * UP, C3, 7, 0.26)
        dq = VGroup(Text("disc-shaped spinner", font_size=TX), Text("with a damper", font_size=TX, color=GREY_B),
                    Text("spins about its symmetry axis", font_size=TS), Text("will it stay?", font_size=TX, color=YELLOW)
                    ).arrange(DOWN, buff=0.25).move_to([3.3, 0.6, 0])
        with self.S("Time for a quick check. A disc-shaped spinner has a damper. It spins about its symmetry axis. Will "
                    "it stay there?", tone="question") as t:
            self.swap([FadeIn(disk), GrowArrow(sax), FadeIn(dq)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        ya = VGroup(Text("yes: for a flat disc, the symmetry", font_size=TS, color=GREEN),
                    Text("axis has the largest moment", font_size=TS, color=GREEN)).arrange(DOWN, buff=0.12)
        ya.move_to([0, -2.35, 0])
        txt = ("Yes. For a flat disc, the symmetry axis has the largest moment. That is why spinners are often shaped "
               "more like discs than like pencils.")
        with self.S(txt, cite="M&C §3.3.3.2, p. 88; §3.3.2, p. 82, Eq. (3.73)") as t:
            self.seq(t, [(FadeIn(ya), 1.2), (Indicate(sax, color=C3, scale_factor=1.1), 1.5)])
            keyf = Text("with energy loss: only the major axis is stable", font_size=TX, color=YELLOW).move_to([0, -2.35, 0])
            with self.key_after(t, "With energy loss, only the major axis is stable.", cite="M&C §3.3.3.2, p. 88") as t2:
                self.swap([FadeIn(keyf)], keep=[h, disk, sax, dq], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=YELLOW, stroke_width=5, buff=0.15), 2.0)])

    def pencil(self, length=4.6, h=0.5):
        body = Rectangle(width=length, height=h, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1)
        tip = Polygon(body.get_corner(UR), body.get_corner(DR), body.get_right() + 0.6 * RIGHT,
                      color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1)
        return VGroup(body, tip)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 3), CY1 - ch * (i // 3 + 1)) for i in range(6)]
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.75 + (ch - 0.9) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: transport theorem
        c = mid(0)
        g = VGroup(self.plane2(c + np.array([-0.2, -0.5, 0]), 1.0, [None, None], 0.3, sw=5),
                   arrow2(c + np.array([-0.2, -0.5, 0]), c + np.array([0.95, 0.75, 0]), VV, 6, 0.22),
                   self.spin_arc(c + np.array([-0.2, -0.5, 0]), 0.3, OM, sw=5))
        out.append(VGroup(g, cap(0, MathTex(r"\tfrac{d}{dt}\big|_N = \tfrac{d}{dt}\big|_B + \boldsymbol\omega\times",
                                            font_size=MS))))
        # 2: Euler
        g = MathTex(r"I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times I\boldsymbol\omega + \boldsymbol\tau",
                    font_size=MS, color=YELLOW).move_to(mid(1))
        out.append(VGroup(g, cap(1, Text("Euler's equations", font_size=TS))))
        # 3: wheel
        c = mid(2)
        g = VGroup(Square(1.6, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(c),
                   Circle(0.5, color=WH, stroke_width=5).move_to(c), Line(c, c + 0.5 * UP, color=WH, stroke_width=5))
        out.append(VGroup(g, cap(2, MathTex(r"-\dot{\mathbf h},\ \ -\boldsymbol\omega\times\mathbf h", font_size=MS,
                                            color=WH))))
        # 4: sphere
        c = mid(3)
        v = View(38, 22)
        v.s = 1.0
        v.o = c
        g = VGroup(Circle(radius=1.0, color=WHITE, stroke_width=4).move_to(c),
                   *[sphere_curve(v, p, C1, 4) for p in family_path(MINOR_LEVELS[1])],
                   *[sphere_curve(v, p, C3, 4) for p in family_path(MAJOR_LEVELS[1])],
                   *[sphere_curve(v, separatrix(s), C2, 5) for s in (1, -1)])
        out.append(VGroup(g, cap(3, Text("two surfaces meet", font_size=TS))))
        # 5: intermediate unstable
        c = mid(4)
        xx = np.linspace(0, 1, 60)
        g = VGroup(Line(c + np.array([-1.6, 0, 0]), c + np.array([1.6, 0, 0]), color=GREY_B, stroke_width=4),
                   polyline([c + np.array([-1.6 + 3.2 * x, 0.8 * np.tanh(8 * (x - 0.3)) - 0.8 * np.tanh(8 * (x - 0.8)) - 0.8, 0])
                             for x in xx], C2, 6))
        out.append(VGroup(g, cap(4, Text("intermediate flips", font_size=TS, color=C2))))
        # 6: energy ladder
        c = mid(5)
        g = VGroup()
        for i, col in enumerate((C1, C2, C3)):
            y = c[1] + 0.8 - 0.75 * i
            g.add(Line([c[0] - 1.2, y, 0], [c[0] + 1.2, y, 0], color=col, stroke_width=7))
        g.add(Dot([c[0], c[1] + 0.8 - 1.5, 0], radius=0.15, color=WHITE))
        out.append(VGroup(g, cap(5, Text("loss: major axis wins", font_size=TS, color=C3))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The rate seen in space is the rate seen in the body, plus omega cross. Euler's equations follow from "
               "it. A wheel acts through minus h dot, and through omega cross h. Without torque or wheels, H moves where the "
               "sphere and the ellipsoid meet. The intermediate axis is unstable. And with energy loss, only the "
               "major axis is stable.")
        with self.S(txt, cite="M&C §3.1.3, p. 70; §3.3.2, p. 84; Problem 3.8, p. 120; §3.3.3, pp. 85–88",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=YELLOW, scale_factor=1.1), run_time=0.9)
            for k in range(1, 6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=YELLOW),
                     Text("polhode_explorer()  ·  intermediate_axis_demo()", font_size=TX, color=GREY_B),
                     Text("D3, D4  ·  gnclab check m02.L2", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.4).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Move the intermediate moment in the first demo, and watch "
                    "the flip in the second one. Then derive D three and D four on paper, and run the lesson check. "
                    "See you in lesson three.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
