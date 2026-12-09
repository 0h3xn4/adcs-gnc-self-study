"""m07.L1 - Linear systems (animated lecture).

Built on the approved M01 lectures and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M04):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the drag tangent, the finite-difference errors, the modes e^(lambda t)
  and lambda^k, the transfer function of the spring-mass example, its step response and the
  measured rise and settling times;
- all pictures are flat 2-D sketches; sketches are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m07.py, lesson m07 L1): the lecture does not show or say any
entry of the cart-pole A or B (derivation D1, drill m07 cart-pole entries) and no cart-pole
eigenvalue; it shows no pendulum Jacobian (drill), no overshoot formula and no overshoot value
for a given zeta (derivation D2, drills), no peak-time formula (drill), no good step size for
the central difference (the lesson asks the learner to find it) and no central-difference error
curve. It names D1, D2, the notebook and "gnclab check m07.L1" instead.

Course conventions (lesson m07 L1): x_dot = f(x, u), equilibrium f(x*, u*) = 0,
delta x_dot = A delta x + B delta u with A = df/dx|*, B = df/du|* (FBS Eqs. 6.34-6.35);
G(s) = C (sI - A)^-1 B + D; standard second-order system wn^2/(s^2 + 2 zeta wn s + wn^2);
discrete time x_{k+1} = A_d x_k. FBS = Astrom & Murray, Feedback Systems, 2nd ed. (printed
pages chapter-page). Every cited narration block is listed in L1_linear_systems.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.linalg import expm
from scipy.signal import ss2tf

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
RW = RBOX[1] - RBOX[0]


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
NC = WHITE                        # the nonlinear model, true values
LC = "#58c4dd"                    # the linear model, tangent (the course's BLUE accent)
HC = YELLOW                       # highlights, operating point, eigenvalue
SC = GREEN                        # stable
UC = RED                          # unstable, errors
GC = GREY_B

MT = 48
MS = 44
TX = 32
TS = 30
SW = 6

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
# chapter 1: air drag of the FBS car (FBS §4.1, p. 4-3): F_a = 1/2 rho Cd A v^2
RHO, CD, AREA = 1.3, 0.32, 2.4
KD = 0.5 * RHO * CD * AREA
V0 = 20.0


def drag(v):
    return KD * v * v


F0 = drag(V0)
SLOPE = 2 * KD * V0                                        # dF/dv at 20 m/s (computed)


def tangent(v):
    return F0 + SLOPE * (v - V0)


assert f"{F0:.0f}" == "200" and f"{SLOPE:.0f}" == "20"     # "about two hundred newtons", "about twenty"
ERR21 = drag(21) - tangent(21)
assert f"{ERR21:.1f}" == "0.5"                             # "off by half a newton"
T40, D40 = tangent(40), drag(40)
assert f"{T40:.0f}" == "599" and f"{D40:.0f}" == "799"     # "six hundred", "eight hundred"
assert abs((D40 - T40) / D40 - 0.25) < 1e-12              # "twenty five percent low"

# chapter 2: forward difference of sin at x = 1 (double precision)
FD_X = 1.0
FD_H = np.logspace(-1, -15, 57)
FD_E = np.array([abs((np.sin(FD_X + h) - np.sin(FD_X)) / h - np.cos(FD_X)) for h in FD_H])
FD_BEST = FD_H[np.argmin(FD_E)]
assert 1e-9 < FD_BEST < 1e-7                               # "near ten to the minus eight"
assert FD_E[-1] / FD_E.min() > 1e6                         # "millions of times larger"
_k = int(np.argmin(FD_E))
assert np.all(np.diff(np.log(FD_E[:_k - 6])) < 0)          # truncation side: falls with h (regular part)
TR_LINE = 0.5 * np.sin(FD_X) * FD_H                        # |f''| h / 2 (Shi Eq. 2.1, T1)
assert np.allclose(FD_E[:8], TR_LINE[:8], rtol=0.06)       # large h: the error follows the h line
EPS = np.finfo(float).eps
RO_LINE = 2 * EPS * abs(np.sin(FD_X)) / FD_H               # 2 eps_f / h with eps_f = eps |f| (Shi Eq. 2.1, T2)

# chapter 3: modes
T_MODE = np.linspace(0, 8, 401)
SIG_DEC, SIG_GROW, OM = -0.5, 0.12, 1.5
assert np.exp(SIG_GROW * 8) < 2.65                         # the growing mode stays inside the plot
K_STEPS = np.arange(11)
HALF = 0.5
assert np.exp(HALF * 8) > 50 and HALF ** 10 < 1e-3         # quick check: e^(t/2) grows, 0.5^k shrinks
# the double integrator (FBS p. 5-13): eigenvalues 0, x1 grows linearly
A_DI = np.array([[0.0, 1.0], [0.0, 0.0]])
assert np.allclose(np.linalg.eigvals(A_DI), 0)
assert np.allclose(expm(A_DI * 3.0) @ np.array([0.0, 1.0]), [3.0, 1.0])

# chapter 4: spring-mass (FBS Example 3.1, p. 3-12), x = (q_dot, q), y = q
M_S, C_S, K_S = 1.0, 1.0, 4.0
A_S = np.array([[-C_S / M_S, -K_S / M_S], [1.0, 0.0]])
B_S = np.array([[1.0 / M_S], [0.0]])
C_SM = np.array([[0.0, 1.0]])
D_S = np.array([[0.0]])
NUM, DEN = ss2tf(A_S, B_S, C_SM, D_S)
assert np.allclose(NUM, [[0, 0, 1]], atol=1e-12) and np.allclose(DEN, [1, 1, 4])   # G = 1/(s^2 + s + 4)
EIG_S = np.linalg.eigvals(A_S)
assert np.allclose(sorted(np.roots(DEN), key=np.imag), sorted(EIG_S, key=np.imag))  # poles = eig(A)
assert np.allclose(EIG_S.real, -0.5) and f"{abs(EIG_S.imag).max():.2f}" == "1.94"
G0 = float(-(C_SM @ np.linalg.solve(A_S, B_S))[0, 0] + D_S[0, 0])
assert abs(G0 - 0.25) < 1e-15                              # "one quarter"


def step_resp(A, B, C, t):
    """y(t) = C A^-1 (e^{At} - I) B for x(0) = 0, D = 0 (FBS Eq. 6.22), by the matrix exponential."""
    Ai = np.linalg.inv(A)
    return np.array([(C @ Ai @ (expm(A * tt) - np.eye(len(A))) @ B)[0, 0] for tt in t])


T_ST = np.linspace(0, 12, 1201)
Y_ST = step_resp(A_S, B_S, C_SM, T_ST)
assert abs(Y_ST[-1] - G0) < 0.005                          # the step settles at G(0)
T_FINE = np.linspace(0, 12, 120001)
Y_FINE = step_resp(A_S, B_S, C_SM, T_FINE[::10])
Y_FINE = np.interp(T_FINE, T_FINE[::10], Y_FINE)
_i10 = int(np.argmax(Y_FINE >= 0.1 * G0))
_i90 = int(np.argmax(Y_FINE >= 0.9 * G0))
T10, T90 = T_FINE[_i10], T_FINE[_i90]
TR = T90 - T10
_out = np.where(abs(Y_FINE - G0) > 0.02 * G0)[0]
TSET = T_FINE[_out[-1] + 1]
assert f"{TR:.1f}" == "0.6" and f"{TSET:.1f}" == "7.1"    # "about six tenths", "about seven seconds"
T_PK = T_ST[int(np.argmax(Y_ST))]

# chapter 5: the same spring, divided by its final value = the standard second-order system
ZETA = C_S / (2 * np.sqrt(K_S * M_S))
WN = np.sqrt(K_S / M_S)
assert ZETA == 0.25 and WN == 2.0                          # "zeta is one quarter, omega n is two"
assert np.allclose(DEN, [1, 2 * ZETA * WN, WN ** 2])
POLE = -ZETA * WN + 1j * WN * np.sqrt(1 - ZETA ** 2)
assert np.isclose(POLE, EIG_S[np.argmax(EIG_S.imag)])      # lesson's pole formula = eig(A)
assert np.isclose(abs(POLE), WN) and np.isclose(-POLE.real / abs(POLE), ZETA)   # |lambda| = wn, zeta = -Re/|lambda| (FBS p. 7-21)
TS_RULE = 4 / (ZETA * WN)
assert TS_RULE == 8.0 and TSET < TS_RULE                   # "eight seconds", measured about seven


def std2(zeta, wn, t):
    """Unit step response of wn^2/(s^2 + 2 zeta wn s + wn^2), in state space (FBS Eq. 7.23 form)."""
    A = np.array([[0.0, 1.0], [-wn ** 2, -2 * zeta * wn]])
    B = np.array([[0.0], [wn ** 2]])
    C = np.array([[1.0, 0.0]])
    return step_resp(A, B, C, t)


Y_N1 = std2(ZETA, WN, T_ST)
Y_N2 = std2(ZETA, 2 * WN, T_ST)
assert np.allclose(Y_N1, Y_ST / G0, atol=1e-9)             # normalized spring = standard form
assert abs(Y_N1.max() - Y_N2.max()) < 2e-3                 # same peak height ("keeps its shape")
assert abs(T_ST[np.argmax(Y_N2)] * 2 - T_ST[np.argmax(Y_N1)]) < 0.03   # twice as fast
YMAX_N = Y_N1.max()

# intro recap: sigma points (n = 2) of a covariance ellipse, pushed through a polar-to-x,y map
P_REC = np.array([[0.30, 0.10], [0.10, 0.12]])
LAM_REC = 1.0
L_REC = np.linalg.cholesky((2 + LAM_REC) * P_REC)
assert np.allclose(L_REC @ L_REC.T, 3 * P_REC)
SIG_REC = [np.zeros(2)] + [L_REC[:, i] for i in range(2)] + [-L_REC[:, i] for i in range(2)]
assert len(SIG_REC) == 5                                   # 2n + 1


# ----------------------------------------------------------------------------
# drawing helpers (as in M04 L1)
# ----------------------------------------------------------------------------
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


def dashed(a, b, color, sw=4, dash=0.12):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=dash)
    d.audit_ok = True
    return d


def line(a, b, color, sw=4):
    m = Line(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw)
    m.audit_ok = True
    return m


class Plot:
    """Linear (or log) map from data to a scene box, with plain arrow axes."""

    def __init__(self, box, xr, yr, logx=False, logy=False):
        self.box, self.xr, self.yr, self.logx, self.logy = box, xr, yr, logx, logy

    def P(self, x, y):
        X0, X1, Y0, Y1 = self.box
        if self.logx:
            x = np.log10(x)
        if self.logy:
            y = np.log10(y)
        x0, x1 = self.xr
        y0, y1 = self.yr
        return np.array([X0 + (X1 - X0) * (x - x0) / (x1 - x0), Y0 + (Y1 - Y0) * (y - y0) / (y1 - y0), 0.0])

    def axes(self, xorig=None, yorig=None, color=GC):
        X0, X1, Y0, Y1 = self.box
        ox = self.P(self.xr[0] if xorig is None else xorig, self.yr[0] if yorig is None else yorig)
        ax = ok(arrow2([X0, ox[1], 0], [X1 + 0.3, ox[1], 0], color, 5, 0.2))
        ay = ok(arrow2([ox[0], Y0, 0], [ox[0], Y1 + 0.3, 0], color, 5, 0.2))
        return VGroup(ax, ay)

    def curve(self, xs, ys, color, sw=6):
        return polyline([self.P(x, y) for x, y in zip(xs, ys)], color, sw)


def splane(c, sx, sy, hx, hy, shade=False):
    """A complex plane: axes centred at c, half-widths hx, hy (scene), scale sx, sy per unit."""
    g = VGroup()
    if shade:
        g.add(ok(Rectangle(width=hx, height=2 * hy, stroke_width=0, fill_color=SC, fill_opacity=0.16)
                 .move_to(c + np.array([-hx / 2, 0, 0]))))
        g.add(ok(Rectangle(width=hx, height=2 * hy, stroke_width=0, fill_color=UC, fill_opacity=0.16)
                 .move_to(c + np.array([hx / 2, 0, 0]))))
    g.add(ok(arrow2(c + hx * LEFT, c + (hx + 0.25) * RIGHT, GC, 5, 0.2)))
    g.add(ok(arrow2(c + hy * DOWN, c + (hy + 0.25) * UP, GC, 5, 0.2)))

    def S(z):
        return c + np.array([sx * np.real(z), sy * np.imag(z), 0.0])
    return g, S


def pole_x(p, color=HC, r=0.16):
    g = VGroup(Line(p + r * (UL), p + r * (DR), color=color, stroke_width=7),
               Line(p + r * (UR), p + r * (DL), color=color, stroke_width=7))
    for m in g:
        m.audit_ok = True
    return g


def rocket(base, tilt_deg, scale=1.0, gimbal_deg=0.0):
    """Sketch: rocket body standing on a gimballed nozzle; base = gimbal point."""
    up = np.array([-np.sin(tilt_deg * DEGREES), np.cos(tilt_deg * DEGREES), 0])
    rt = np.array([up[1], -up[0], 0])
    w, h = 0.55 * scale, 2.6 * scale
    p0 = base + 0.12 * scale * up
    body = Polygon(p0 - w / 2 * rt, p0 + w / 2 * rt, p0 + w / 2 * rt + h * up, p0 + h * 1.18 * up,
                   p0 - w / 2 * rt + h * up, color=NC, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
    nd = np.array([-np.sin((tilt_deg + gimbal_deg) * DEGREES), np.cos((tilt_deg + gimbal_deg) * DEGREES), 0])
    nr = np.array([nd[1], -nd[0], 0])
    nz = Polygon(base + 0.1 * scale * nr, base - 0.1 * scale * nr, base - 0.5 * scale * nd - 0.24 * scale * nr,
                 base - 0.5 * scale * nd + 0.24 * scale * nr, color=GC, stroke_width=5, fill_color=GC, fill_opacity=0.6)
    gim = Dot(base, radius=0.07 * scale + 0.03, color=HC)
    g = VGroup(body, nz, gim)
    for m in g:
        m.audit_ok = True
    return g


def cartpole(c, theta_deg, scale=1.0, labels=True):
    """Sketch: cart on a track, massless rod, point mass; theta from the upward vertical."""
    w, h = 1.4 * scale, 0.55 * scale
    cart = Rectangle(width=w, height=h, color=NC, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1).move_to(c)
    wh = VGroup(*[Circle(radius=0.13 * scale, color=NC, stroke_width=4).move_to(c + np.array([s * 0.42 * w, -h / 2 - 0.13 * scale, 0]))
                  for s in (-1, 1)])
    track = Line(c + np.array([-1.6 * w, -h / 2 - 0.27 * scale, 0]), c + np.array([1.6 * w, -h / 2 - 0.27 * scale, 0]),
                 color=GC, stroke_width=4)
    piv = c + np.array([0, h / 2, 0])
    L = 2.0 * scale
    tip = piv + L * np.array([np.sin(theta_deg * DEGREES), np.cos(theta_deg * DEGREES), 0])
    rod = Line(piv, tip, color=NC, stroke_width=6)
    mass = Dot(tip, radius=0.17 * scale + 0.03, color=HC)
    g = VGroup(track, wh, cart, rod, mass)
    for m in g.get_family():
        m.audit_ok = True
    extra = VGroup()
    if labels:
        vert = dashed(piv, piv + (L + 0.1) * UP, GC, 4)
        arc = Arc(radius=0.9 * scale, start_angle=PI / 2, angle=-theta_deg * DEGREES, arc_center=piv, color=HC, stroke_width=5)
        arc.audit_ok = True
        mid = piv + 1.25 * scale * np.array([np.sin(theta_deg / 2 * DEGREES), np.cos(theta_deg / 2 * DEGREES), 0])
        th = MathTex(r"\theta", font_size=MS, color=HC).move_to(mid + 0.12 * RIGHT)
        u = ok(arrow2(c + np.array([-w / 2 - 1.0 * scale, 0, 0]), c + np.array([-w / 2 - 0.05, 0, 0]), LC, 6, 0.22))
        ul = MathTex("u", font_size=MS, color=LC).next_to(u, UP, buff=0.12)
        extra = VGroup(vert, arc, th, u, ul)
    return g, extra


class Lecture(LectureScene):
    lecture_id = "m07.L1"
    title = "Linear systems"

    # -- checks (as in M01-M04) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M04) -----------------------------------------------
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
        self.ch_linearize()
        self.ch_fd()
        self.ch_stability()
        self.ch_tf()
        self.ch_step()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 7 · about 8 minutes", font_size=TS, color=GC)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        gnd_y = -2.2
        rb = np.array([-3.2, gnd_y + 0.6, 0])
        rk = rocket(rb, 0.0, 1.25, gimbal_deg=0.0)
        thrust = ok(arrow2(rb + np.array([0, -1.45, 0]), rb + np.array([0, -0.7, 0]), HC, 7, 0.24))
        r_lab = Text("rocket on a gimbal nozzle", font_size=TS, color=GC).move_to([-3.2, -2.75, 0])
        cp, cpx = cartpole(np.array([3.3, -1.55, 0]), 0.0, 1.05, labels=False)
        c_lab = Text("cart and pendulum", font_size=TS, color=GC).move_to([3.3, -2.75, 0])
        top = Text("balance systems (sketch)", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        txt = ("Welcome to Module seven, on control. Picture a rocket standing on its engine. The textbook Feedback "
               "Systems calls this a balance system. Its center of mass sits above a pivot. A nozzle on a gimbal, at "
               "the bottom, keeps the body upright, like your hand under a balancing stick.")
        with self.S(txt, cite="FBS §3.2, Example 3.2, p. 3-12, Fig. 3.6") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(rk), FadeIn(r_lab), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(top), FadeIn(cp), FadeIn(c_lab), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Indicate(rk[2], color=HC, scale_factor=2.0), Indicate(rk[1], color=HC, scale_factor=1.2), run_time=1.5)

        rk2 = rocket(rb, 16.0, 1.25, gimbal_deg=0.0)
        cp2, _ = cartpole(np.array([3.3, -1.55, 0]), 24.0, 1.05, labels=False)
        lin = Text("design tools of this module: linear models", font_size=TS, color=LC)
        self.fitw(lin, CX1 - CX0 - 0.4)
        lin.move_to([1.6, 2.45, 0])
        txt = ("Left alone, the upright position is unstable. The body tips over. To design the controller that "
               "catches it, you start from an approximate linear model.")
        with self.S(txt, cite="FBS §3.2, Example 3.3, p. 3-14; §5.3, Example 5.7, p. 5-14; §6.4, p. 6-29") as t:
            T = self.sent_times(t, txt)
            self.play(Transform(rk, rk2), Transform(cp, cp2), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeOut(top), FadeIn(lin), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module seven, lesson one. Module six gave you filters that estimate the state. This lesson "
               "gives you linear models and their language. The next lessons use them to design PID loops, state "
               "feedback, and attitude control.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Circumscribe(mods[5], color=GC, stroke_width=5, buff=0.1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[Indicate(lessons[k], color=YELLOW, scale_factor=1.06) for k in (1, 2, 3)],
                                  lag_ratio=0.4), run_time=2.0)

        # recap of M06 L5 -------------------------------------------------------
        h_back = band_title("From Module 6, lesson 5")
        th = self.m06l5_thumbs()
        txt = ("First, a short look back at the unscented filter. It places two n plus one sigma points around the "
               "mean. Each point goes through the nonlinear function, and you take a weighted mean and covariance. "
               "The gain is then the cross covariance, times the inverse of the innovation covariance.")
        with self.S(txt, cite="Vedvik & Karlgaard, NASA/TM-20240001235, §2.1, pp. 5–6, Eqs. (4), (6), (9), (10)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · linearize a model about an equilibrium", font_size=TX),
            Text("2 · decide stability from the eigenvalues", font_size=TX),
            Text("3 · get G(s) and read a step response", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Linearize a model about an equilibrium, by hand and with finite "
               "differences. Decide stability from the eigenvalues, in continuous and in discrete time. And get a "
               "transfer function, and read its step response.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Zoom in: linearize", "Jacobians by finite differences", "Stability from eigenvalues",
                        "Transfer functions", "Step-response metrics", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m06l5_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        sc = 1.6
        # 1: covariance ellipse with 2n + 1 sigma points
        m = mid(0)
        ev, V = np.linalg.eigh(P_REC)
        ell = Ellipse(width=2 * sc * np.sqrt(3 * ev[1]), height=2 * sc * np.sqrt(3 * ev[0]), color=LC, stroke_width=5)
        ell.rotate(np.arctan2(V[1, 1], V[0, 1])).move_to(m)
        ell.audit_ok = True
        pts = VGroup(*[Dot(m + sc * np.array([p[0], p[1], 0]), radius=0.09, color=HC) for p in SIG_REC])
        out.append(VGroup(ell, pts, cap(0, MathTex(r"2n+1\ \text{sigma points}", font_size=MS))))
        # 2: pushed through a nonlinear h (polar to x, y): a bent cloud
        m = mid(1)

        def h(p):
            r, b = 1.3 + 0.9 * p[0], 0.9 + 1.4 * p[1]
            return np.array([r * np.cos(b), r * np.sin(b)])
        src = [m + np.array([-1.1, -0.3, 0]) + 0.9 * np.array([p[0], p[1], 0]) for p in SIG_REC]
        dst_c = m + np.array([0.15, -0.9, 0])
        dst = [dst_c + 0.95 * np.array([*h(p), 0]) for p in SIG_REC]
        g = VGroup(*[Dot(s, radius=0.07, color=GC) for s in src],
                   *[Dot(d, radius=0.09, color=HC) for d in dst],
                   ok(arrow2(m + np.array([-0.55, 0.45, 0]), m + np.array([0.25, 0.85, 0]), GC, 5, 0.18)),
                   MathTex("h", font_size=MS, color=GC).move_to(m + np.array([-0.35, 1.05, 0])))
        out.append(VGroup(g, cap(1, VGroup(Text("weighted mean", font_size=TS),
                                            Text("and covariance", font_size=TS)).arrange(DOWN, buff=0.1))))
        # 3: the gain
        m = mid(2)
        f = VGroup(MathTex(r"S = P_{zz} + R", font_size=MT), MathTex(r"K = P_{xz}\,S^{-1}", font_size=MT, color=HC)
                   ).arrange(DOWN, buff=0.45).move_to(m)
        out.append(VGroup(f, cap(2, Text("the gain", font_size=TS))))
        return out

    # ==================================================================
    # 1 · Zoom in: linearize
    # ==================================================================
    def ch_linearize(self):
        hd = self.heading("1 · Zoom in: linearize")
        pl = Plot((-5.25, 0.1, -2.2, 2.3), (0, 45), (0, 1000))
        ax = pl.axes()
        vs = np.linspace(0, 45, 181)
        cur = pl.curve(vs, drag(vs), NC, 7)
        xl = Text("v (m/s)", font_size=TS, color=GC).move_to(pl.P(22.5, 0) + 0.45 * DOWN)
        yl = Text("drag (N)", font_size=TS, color=GC).next_to(pl.P(0, 1000), RIGHT, buff=0.25).shift(0.1 * UP)
        ticks = VGroup()
        for v in (20, 40):
            ticks.add(ok(line(pl.P(v, 0) + 0.1 * DOWN, pl.P(v, 0) + 0.1 * UP, GC)))
            ticks.add(Text(str(v), font_size=TS, color=GC).move_to(pl.P(v, 0) + 0.45 * DOWN))
        xl.move_to(pl.P(9, 0) + 0.45 * DOWN)
        for F in (200, 800):
            ticks.add(ok(line(pl.P(0, F) + 0.1 * LEFT, pl.P(0, F) + 0.1 * RIGHT, GC)))
            ticks.add(Text(str(F), font_size=TS, color=GC).next_to(pl.P(0, F), LEFT, buff=0.15))
        op = Dot(pl.P(V0, F0), radius=0.11, color=HC)
        info = VGroup(MathTex(r"F = \tfrac12\,\rho\,C_d\,A\,v^2", font_size=MT),
                      Text("textbook car values", font_size=TS, color=GC),
                      MathTex(rf"F(20\,\mathrm{{m/s}}) \approx {F0:.0f}\ \mathrm{{N}}", font_size=MS, color=HC)
                      ).arrange(DOWN, buff=0.4)
        self.fitw(info, RW - 0.3)
        info.move_to([RX, 0.9, 0])
        assert ticks.get_left()[0] > CX0
        txt = ("Start with something simple. A car drives at twenty meters per second. Air drag grows with the square "
               "of the speed. With the textbook's typical car numbers, that is about two hundred newtons.")
        with self.S(txt, cite="FBS §4.1, p. 4-3 (aerodynamic drag, typical parameters)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(xl), FadeIn(yl), FadeIn(ticks)], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(cur), FadeIn(info[0]), run_time=1.8)
            self.at(t, T[3][0])
            self.play(FadeIn(info[1]), FadeIn(op, scale=1.5), FadeIn(info[2]), run_time=1.0)

        tan = pl.curve(np.array([V0 - F0 / SLOPE, 45]), tangent(np.array([V0 - F0 / SLOPE, 45])), LC, 6)
        # zoom window: speeds 17..23 m/s, drawn on the right
        zx = (RBOX[0] + 0.5, CX1 - 0.3, -2.7, 0.2)
        zp = Plot(zx, (17, 23), (drag(17) - 5, drag(23) + 5))
        frame_z = ok(Rectangle(width=zx[1] - zx[0], height=zx[3] - zx[2], color=HC, stroke_width=4).move_to(
            [(zx[0] + zx[1]) / 2, (zx[2] + zx[3]) / 2, 0]))
        vz = np.linspace(17, 23, 61)
        zc = zp.curve(vz, drag(vz), NC, 7)
        zt = zp.curve(vz, tangent(vz), LC, 5)
        zdot = Dot(zp.P(V0, F0), radius=0.1, color=HC)
        zlab = Text("zoom: 17 to 23 m/s", font_size=TS, color=HC).move_to([(zx[0] + zx[1]) / 2, zx[3] + 0.35, 0])
        box_main = ok(Rectangle(width=pl.P(23, 0)[0] - pl.P(17, 0)[0], height=pl.P(0, drag(23))[1] - pl.P(0, drag(17))[1],
                                color=HC, stroke_width=4).move_to((pl.P(17, drag(17)) + pl.P(23, drag(23))) / 2))
        tl = Text("tangent = linear model", font_size=TS, color=LC).move_to([RX, 1.95, 0])
        txt = ("Now zoom in close to twenty meters per second. The curve looks almost straight. That straight line, the "
               "tangent, is the linear model. Near the operating point, it approximates the curve well.")
        with self.S(txt, cite="FBS §6.4, p. 6-30") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(box_main)], keep=[hd, ax, xl, yl, ticks, cur, op], rt=0.8)
            self.play(FadeIn(frame_z), FadeIn(zlab), Create(zc), FadeIn(zdot), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(tan), Create(zt), FadeIn(tl), run_time=1.8)

        sl = MathTex(rf"\text{{slope}} = \frac{{dF}}{{dv}} \approx {SLOPE:.0f}\ \tfrac{{\mathrm{{N}}}}{{\mathrm{{m/s}}}}",
                     font_size=MS, color=LC)
        self.fitw(sl, RW - 0.3)
        sl.move_to([RX, 1.0, 0])
        e21 = MathTex(rf"v = 21:\ \text{{off by }} {ERR21:.1f}\ \mathrm{{N}}", font_size=MS, color=NC)
        self.fitw(e21, RW - 0.3)
        e21.move_to([RX, -0.1, 0])
        txt = ("Let's compute it. The slope is about twenty newtons, per meter per second. At twenty one meters per "
               "second, the line is off by half a newton.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sl)], keep=[hd, ax, xl, yl, ticks, cur, op, tan, tl], rt=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(e21), run_time=0.9)

        q = Text("at 40 m/s: still good?", font_size=TX, color=HC)
        self.fitw(q, RW - 0.3)
        q.move_to([RX, -1.2, 0])
        with self.S("Before I show it. At forty meters per second, how good is the line?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        d_t = Dot(pl.P(40, T40), radius=0.11, color=LC)
        d_n = Dot(pl.P(40, D40), radius=0.11, color=NC)
        gap = ok(DoubleArrow(pl.P(40, T40) + 0.12 * UP, pl.P(40, D40) + 0.12 * DOWN, buff=0, color=UC,
                             stroke_width=6, tip_length=0.2))
        a40 = VGroup(MathTex(rf"\text{{line}}: {T40:.0f}\ \mathrm{{N}}", font_size=MS, color=LC),
                     MathTex(rf"\text{{true}}: {D40:.0f}\ \mathrm{{N}}", font_size=MS, color=NC),
                     Text("25 % too low", font_size=TX, color=UC)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(a40, RW - 0.3)
        a40.move_to([RX, -1.4, 0])
        txt = ("Not good. The line says six hundred newtons. The true drag is eight hundred. The line is twenty five "
               "percent too low.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(d_t), FadeIn(d_n)], keep=[hd, ax, xl, yl, ticks, cur, op, tan, tl, sl, e21], rt=0.9)
            self.play(FadeIn(a40[0]), run_time=0.7)
            self.at(t, T[2][0])
            self.play(FadeIn(a40[1]), run_time=0.7)
            self.at(t, T[3][0])
            self.play(GrowFromCenter(gap), FadeIn(a40[2]), run_time=1.0)

        # the general form
        f1 = MathTex(r"\dot{\mathbf x} = \mathbf f(\mathbf x, \mathbf u)", r",\qquad",
                     r"\mathbf f(\mathbf x^*, \mathbf u^*) = \mathbf 0", font_size=MT)
        f1[2].set_color(HC)
        f2 = MathTex(r"\delta\dot{\mathbf x} = A\,\delta\mathbf x + B\,\delta\mathbf u", font_size=60, color=LC)
        f3 = MathTex(r"A = \frac{\partial \mathbf f}{\partial \mathbf x}\Big|_{*}", r",\qquad",
                     r"B = \frac{\partial \mathbf f}{\partial \mathbf u}\Big|_{*}", font_size=MT)
        fs = VGroup(f1, f2, f3).arrange(DOWN, buff=0.35)
        self.fitw(fs, CX1 - CX0 - 0.6)
        fs.move_to([0, 1.3, 0])
        txt = ("The same idea works for a whole state vector. An equilibrium is a state and an input where f is zero. "
               "Write small deviations, delta x and delta u, and keep only the first order terms. Then A is the "
               "Jacobian of f with respect to x, and B is the Jacobian with respect to u.")
        with self.S(txt, cite="FBS §6.4, p. 6-30, Eqs. (6.33)–(6.35)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(f1[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(f1[1]), FadeIn(f1[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(f2), run_time=1.8)
            self.at(t, T[3][0])
            self.play(FadeIn(f3), run_time=1.2)

        # column j: nudge state j
        cols = VGroup()
        cw, chh = 0.62, 0.55
        c0 = np.array([-3.4, -2.05, 0])
        for i in range(4):
            for j in range(4):
                r = Square(side_length=0.5, color=GC, stroke_width=4, fill_color=LC if j == 1 else "#13253d",
                           fill_opacity=0.55 if j == 1 else 1.0)
                r.move_to(c0 + np.array([(j - 1.5) * cw, (1.5 - i) * chh, 0]))
                r.audit_ok = True
                cols.add(r)
        alab = MathTex("A", font_size=MT).next_to(cols, LEFT, buff=0.3)
        jl = MathTex(r"\text{column } j", font_size=MS, color=LC).next_to(cols, UP, buff=0.15)
        nud = VGroup(MathTex(r"\text{column } j \text{ of } A:", font_size=MS, color=LC),
                     MathTex(r"\text{nudge } x_j", font_size=MS, color=HC),
                     MathTex(r"\to\ \text{how every rate changes}", font_size=MS)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fitw(nud, 6.2)
        nud.move_to([2.6, -2.05, 0])
        jl.move_to(cols[1].get_top() + 0.4 * UP)
        txt = "In plain words, column j of A tells you how all the rates change, when you nudge state j."
        with self.S(txt, tone="plain") as t:
            self.swap([FadeIn(cols), FadeIn(alab)], keep=[hd, fs], rt=0.8)
            self.play(FadeIn(nud[0]), FadeIn(nud[1]), run_time=1.0)
            self.play(FadeIn(nud[2]), run_time=1.0)

        # the cart-pole: equilibrium, D1
        cp, cpx = cartpole(np.array([-3.0, -1.0, 0]), 28.0, 1.0, labels=True)
        st = MathTex(r"\mathbf x = \begin{bmatrix} p & \theta & \dot p & \dot\theta \end{bmatrix}^T", font_size=MS)
        self.fitw(st, RW - 0.2)
        st.move_to([RX, 1.6, 0])
        eqp = VGroup(Text("θ = 0, at rest, u = 0:", font_size=TS, color=GC),
                     Text("an equilibrium", font_size=TS, color=HC)).arrange(DOWN, buff=0.15).move_to([RX, 0.3, 0])
        d1 = VGroup(MathTex(r"A,\ B\ \text{about upright} = \;?", font_size=MS, color=LC),
                    Text("your derivation D1", font_size=TX, color=LC)).arrange(DOWN, buff=0.3).move_to([RX, -1.5, 0])
        self.fitw(d1, RW - 0.2)
        thf = Text("θ from straight up", font_size=TS, color=HC).move_to([-3.0, 2.45, 0])
        txt = ("Your notebook does this for a cart with a pendulum. The angle is measured from straight up. Upright and "
               "at rest, with no force, is an equilibrium. Its A and B are your derivation D one.")
        with self.S(txt, cite="lesson m07 L1 (cart-pole model, FBS Eq. (3.9) without friction, J = 0)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cp), FadeIn(st)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(cpx), FadeIn(thf), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(eqp), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(d1), run_time=0.9)

        key = VGroup(Text("linear model =", font_size=TX, color=LC),
                     Text("tangent at an equilibrium", font_size=TX, color=LC)).arrange(DOWN, buff=0.15)
        self.fitw(key, RW - 0.3)
        key.move_to([RX, 1.0, 0])
        with self.S("A linear model is the tangent at an equilibrium. It holds near that point. Far away, check it "
                    "against the nonlinear model.", cite="FBS §6.4, p. 6-30", tone="key") as t:
            self.swap([FadeIn(key), FadeIn(ax), FadeIn(cur), FadeIn(tan), FadeIn(op), FadeIn(d_t), FadeIn(d_n),
                       FadeIn(gap), FadeIn(xl), FadeIn(ticks), FadeIn(yl)], keep=[hd], rt=1.0)
            self.play(Indicate(op, color=HC, scale_factor=1.6), run_time=1.2)
            self.play(Indicate(gap, color=UC, scale_factor=1.15), run_time=1.2)

    # ==================================================================
    # 2 · Jacobians by finite differences
    # ==================================================================
    def ch_fd(self):
        hd = self.heading("2 · Jacobians by finite differences")
        # secant picture on sin(x) near x = 1 (h exaggerated)
        pl = Plot((-6.2, -0.6, -2.0, 2.0), (0.0, 2.2), (0.0, 1.15))
        ax = pl.axes()
        xs = np.linspace(0.05, 2.2, 160)
        cur = pl.curve(xs, np.sin(xs), NC, 7)
        x0, hh = 1.0, 0.6
        p0 = pl.P(x0, np.sin(x0))
        pf = pl.P(x0 + hh, np.sin(x0 + hh))
        pb = pl.P(x0 - hh, np.sin(x0 - hh))

        def ext(a, b, k=0.35):
            d = b - a
            return a - k * d, b + k * d
        ta, tb = pl.P(x0 - 0.75, np.sin(x0) - 0.75 * np.cos(x0)), pl.P(x0 + 0.75, np.sin(x0) + 0.75 * np.cos(x0))
        tan = line(ta, tb, LC, 6)
        fa, fb = ext(p0, pf, 0.25)
        fwd = line(fa, fb, UC, 5)
        ca, cb = ext(pb, pf, 0.12)
        cen = line(ca, cb, SC, 5)
        dots = VGroup(Dot(p0, radius=0.1, color=HC), Dot(pf, radius=0.09, color=NC), Dot(pb, radius=0.09, color=NC))
        hb = ok(BraceBetweenPoints(pl.P(x0, 0) + 0.05 * DOWN, pl.P(x0 + hh, 0) + 0.05 * DOWN, DOWN, color=GC))
        hl = MathTex("h", font_size=MS, color=GC).next_to(hb, DOWN, buff=0.08)
        fwf = MathTex(r"\frac{f(x+h) - f(x)}{h}", font_size=MS, color=UC)
        cef = MathTex(r"\frac{f(x+h) - f(x-h)}{2h}", font_size=MS, color=SC)
        nf = Text("forward", font_size=TS, color=UC)
        nc = Text("central", font_size=TS, color=SC)
        g1 = VGroup(nf, fwf).arrange(DOWN, buff=0.2).move_to([RX + 0.2, 1.4, 0])
        g2 = VGroup(nc, cef).arrange(DOWN, buff=0.2).move_to([RX + 0.2, -0.9, 0])
        sk = Text("step h exaggerated", font_size=TS, color=GC).move_to([LX, 2.45, 0])
        txt = ("You can derive A by hand. You can also let the computer nudge each state. A forward difference takes one "
               "small step ahead, and divides the change by the step. A central difference steps both ways, and divides "
               "by twice the step.")
        with self.S(txt, cite="Shi et al., arXiv:2110.06380, §1, p. 2, Eq. (1.2); §3, p. 9, Eq. (3.11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), Create(cur), FadeIn(dots[0]), FadeIn(sk)], rt=1.0)
            self.play(Create(tan), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dots[1]), FadeIn(hb), FadeIn(hl), run_time=0.8)
            self.play(Create(fwd), FadeIn(g1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(dots[2]), Create(cen), FadeIn(g2), run_time=1.2)

        o1 = MathTex(r"\text{error} \propto h", font_size=MS, color=UC).next_to(g1, DOWN, buff=0.25)
        o2 = MathTex(r"\text{error} \propto h^2", font_size=MS, color=SC).next_to(g2, DOWN, buff=0.25)
        txt = ("Both have a truncation error from the Taylor series. For the forward difference, it shrinks like the "
               "step. For the central difference, it shrinks like the step squared.")
        with self.S(txt, cite="Shi et al., §2, p. 4, Eq. (2.1); §3, p. 9, Example 1; NASA TM-86382, p. 2, Eq. (2)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(tan, color=LC), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(o1), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(o2), run_time=0.9)

        # the error plot (forward difference, sin at 1), computed
        ep = Plot((-5.6, 5.4, -2.05, 2.0), (-1, -15), (-10, 0), logx=False, logy=False)

        def P(h, e):
            return ep.P(np.log10(h), np.log10(e))
        axes = VGroup(ok(arrow2([-5.6, -2.05, 0], [5.75, -2.05, 0], GC, 5, 0.2)),
                      ok(arrow2([-5.6, -2.05, 0], [-5.6, 2.35, 0], GC, 5, 0.2)))
        xt = VGroup()
        for e_ in (-1, -4, -8, -12, -15):
            xt.add(ok(line(ep.P(e_, -10) + 0.1 * DOWN, ep.P(e_, -10) + 0.1 * UP, GC)))
            xt.add(MathTex(rf"10^{{{e_}}}", font_size=MS, color=GC).move_to(ep.P(e_, -10) + 0.5 * DOWN))
        hlab = Text("step h (smaller to the right)", font_size=TS, color=GC)
        yt = VGroup()
        for e_ in (0, -5, -10):
            if e_ == -10:
                continue
            yt.add(ok(line(ep.P(-1, e_) + 0.1 * LEFT, ep.P(-1, e_) + 0.1 * RIGHT, GC)))
            yt.add(MathTex(rf"10^{{{e_}}}", font_size=MS, color=GC).next_to(ep.P(-1, e_), LEFT, buff=0.28))
        elab = Text("error", font_size=TS, color=GC).next_to(ep.P(-1, 0), RIGHT, buff=0.5)
        k = int(np.argmin(FD_E))
        left_pts = [P(h, e) for h, e in zip(FD_H[:k + 1], FD_E[:k + 1])]
        right_pts = [P(h, e) for h, e in zip(FD_H[k:], FD_E[k:])]
        c_left = polyline(left_pts, UC, 6)
        c_right = polyline(right_pts, UC, 6)
        dl = VGroup(*[Dot(p, radius=0.05, color=UC) for p in left_pts])
        dr = VGroup(*[Dot(p, radius=0.05, color=UC) for p in right_pts])
        tit = Text("forward difference of sin x at x = 1 (computed)", font_size=TS, color=GC)
        self.fitw(tit, CX1 - CX0 - 0.4)
        tit.move_to([0, 2.55, 0])
        txt = "So make the step as small as you can? What happens at ten to the minus fifteen?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(axes), FadeIn(xt), FadeIn(yt), FadeIn(elab), FadeIn(tit)], keep=[hd], rt=1.0)
            hlab.move_to(ep.P(-8, -10) + 1.05 * DOWN)
            self.seq(t, [(Create(c_left), 1.6), (FadeIn(dl), 0.6)])
        self.wait(PAUSE)

        trl = polyline([P(h, e) for h, e in zip(FD_H, TR_LINE) if e >= 1e-10], LC, 4)
        trl = DashedVMobject(trl, num_dashes=40)
        trl.audit_ok = True
        rol = polyline([P(h, e) for h, e in zip(FD_H, RO_LINE) if e >= 1e-10 and e < 1e-2], HC, 4)
        rol = DashedVMobject(rol, num_dashes=40)
        rol.audit_ok = True
        ltr = Text("truncation", font_size=TS, color=LC).move_to(P(1e-4, TR_LINE[np.argmin(abs(FD_H - 1e-4))]) + np.array([-0.9, -0.6, 0]))
        _h = FD_H[np.argmin(abs(FD_H - 1e-11))]
        lro = Text("round-off", font_size=TS, color=HC).move_to(P(_h, 2 * EPS * np.sin(FD_X) / _h) + np.array([-0.9, 0.3, 0]))
        txt = ("Here is the trap. Each value of f carries a tiny round off error. Dividing by a tiny step blows it up. "
               "That part of the error grows like epsilon over the step.")
        with self.S(txt, cite="NASA TM-86382, pp. 1–2, Eq. (3); Shi et al., §1, p. 2, Eq. (1.3); §2, p. 4, Eq. (2.1)") as t:
            T = self.sent_times(t, txt)
            self.play(Create(c_right), FadeIn(dr), run_time=2.0)
            self.at(t, T[3][0])
            self.play(Create(rol), FadeIn(lro), run_time=1.5)

        best = Dot(P(FD_BEST, FD_E.min()), radius=0.12, color=WHITE)
        bl = MathTex(r"h \approx 10^{-8}", font_size=MS, color=WHITE).move_to(best.get_center() + np.array([3.1, -0.15, 0]))
        txt = ("Let's read the computed curve. Too big, and truncation wins. Too small, and round off wins. The best "
               "forward step sits in between, near ten to the minus eight.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(c_left, color=LC, scale_factor=1.0), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(trl), FadeIn(ltr), run_time=1.3)
            self.at(t, T[2][0])
            self.play(Indicate(c_right, color=HC, scale_factor=1.0), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(best, scale=1.6), FadeIn(bl), run_time=0.9)

        cq = VGroup(Text("central difference: its sweet spot?", font_size=TS, color=SC),
                    Text("find it in the notebook", font_size=TS, color=GC),
                    Text("goal: 1e-8 accuracy", font_size=TS, color=GC)).arrange(DOWN, buff=0.12)
        self.fitw(cq, 7.4)
        cq.move_to([0.9, 1.6, 0])
        txt = ("Where is the sweet spot for the central difference? Find it yourself, in the notebook. The lesson "
               "check wants an accuracy of ten to the minus eight.")
        with self.S(txt) as t:
            self.swap([FadeIn(cq)], keep=[hd, axes, xt, yt, elab, c_left, c_right, dl, dr, trl, rol, ltr, lro, best, bl], rt=0.9)
            self.play(Indicate(cq[0], color=SC, scale_factor=1.05), run_time=1.3)

        kk = Text("best step: truncation = round-off", font_size=TX, color=WHITE)
        self.fitw(kk, 7.4)
        kk.move_to(cq)
        with self.S("The best step balances the truncation error against the round off error.",
                    cite="NASA TM-86382, p. 3, Eq. (8)", tone="key") as t:
            self.swap([FadeIn(kk)], keep=[hd, axes, xt, yt, elab, c_left, c_right, dl, dr, trl, rol, ltr, lro, best, bl], rt=0.9)
            self.play(Indicate(best, color=WHITE, scale_factor=1.6), run_time=1.3)

    # ==================================================================
    # 3 · Stability from eigenvalues
    # ==================================================================
    def mode_plot(self, box):
        return Plot(box, (0, 8), (-1.3, 2.7))

    def ch_stability(self):
        hd = self.heading("3 · Stability from eigenvalues")
        c = np.array([-3.6, -0.45, 0])
        sp, Sx = splane(c, 2.6, 0.8, 2.5, 2.2, shade=True)
        lre = MathTex(r"\mathrm{Re}\,\lambda", font_size=MS, color=GC).move_to(c + np.array([2.25, -0.45, 0]))
        lim = MathTex(r"\mathrm{Im}\,\lambda", font_size=MS, color=GC).move_to(c + np.array([0.75, 2.15, 0]))
        mp = self.mode_plot((0.6, 5.8, -2.45, 1.3))
        max_ = mp.axes(yorig=0)
        tl = MathTex("t", font_size=MS, color=GC).move_to(mp.P(8, 0) + np.array([0.5, -0.4, 0]))
        sig = ValueTracker(SIG_DEC)
        om = ValueTracker(0.0)

        def mode_curve():
            s_, w_ = sig.get_value(), om.get_value()
            y = np.exp(s_ * T_MODE) * np.cos(w_ * T_MODE)
            col = SC if s_ < -1e-3 else (UC if s_ > 1e-3 else HC)
            return mp.curve(T_MODE, y, col, 6)

        def lam_dots():
            s_, w_ = sig.get_value(), om.get_value()
            col = SC if s_ < -1e-3 else (UC if s_ > 1e-3 else HC)
            g = VGroup(Dot(Sx(s_ + 1j * w_), radius=0.13, color=col))
            if w_ > 1e-3:
                g.add(Dot(Sx(s_ - 1j * w_), radius=0.13, color=col))
            return g
        mc = always_redraw(mode_curve)
        ld = always_redraw(lam_dots)
        ml = MathTex(r"e^{\lambda t}", font_size=MT, color=WHITE).move_to(mp.P(4, 2.7) + 0.25 * UP)
        txt = ("Now the big question. Does the linear system return to its equilibrium, or run away? Its free motion "
               "is a sum of modes, e to the lambda t, one for each eigenvalue lambda of A, when the eigenvalues are distinct.")
        with self.S(txt, cite="FBS §5.3, p. 5-12; §9.5, p. 9-23") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sp), FadeIn(lre), FadeIn(lim), FadeIn(max_), FadeIn(tl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ld), FadeIn(ml), Create(mc), run_time=1.8)

        txt = ("Watch one mode, as lambda moves. In the left half plane, it decays. Cross the imaginary axis, and it "
               "grows. An imaginary part adds an oscillation.")
        with self.S(txt, cite="FBS §9.2, p. 9-4, Fig. 9.2; §6.2, p. 6-10") as t:
            T = self.sent_times(t, txt)
            self.wait(0.6)
            self.at(t, T[1][0])
            self.play(Indicate(mc, color=SC, scale_factor=1.0), run_time=1.0)
            self.at(t, T[2][0])
            self.play(sig.animate.set_value(SIG_GROW), run_time=2.2)
            self.at(t, T[3][0])
            self.play(sig.animate.set_value(-0.3), run_time=1.2)
            self.play(om.animate.set_value(OM), run_time=1.6)

        thm = VGroup(Text("Theorem 5.1:", font_size=TS, color=GC),
                     MathTex(r"\text{asympt. stable} \iff \mathrm{Re}\,\lambda_i < 0\ \ \text{for all } i",
                             font_size=MS, color=SC)).arrange(RIGHT, buff=0.3)
        self.fitw(thm, CX1 - CX0 - 0.4)
        thm.move_to([0, 2.4, 0])
        txt = ("This is theorem five point one in the textbook. The system is asymptotically stable, if and only if "
               "every eigenvalue has a negative real part.")
        with self.S(txt, cite="FBS §5.3, p. 5-13, Theorem 5.1") as t:
            self.play(FadeIn(thm), run_time=1.0)
            self.play(Indicate(sp[0], color=SC, scale_factor=1.0), run_time=1.5)

        di = VGroup(MathTex(r"\ddot q = 0:\ \ \lambda = 0,\,0", font_size=MS, color=UC),
                    MathTex(r"q(t) = q_0 + \dot q_0\, t", font_size=MS, color=UC)).arrange(DOWN, buff=0.3)
        self.fitw(di, 5.4)
        di.move_to([3.6, -2.4, 0])
        txt = ("Right on the imaginary axis, a mode at best keeps oscillating. A double integrator has both "
               "eigenvalues at zero. It even drifts away along a straight line.")
        with self.S(txt, cite="FBS §5.3, p. 5-13; §6.2, p. 6-11, Proposition 6.3") as t:
            T = self.sent_times(t, txt)
            self.play(sig.animate.set_value(0.0), run_time=1.6)
            self.at(t, T[1][0])
            mc.clear_updaters()
            ld.clear_updaters()
            line_di = mp.curve(np.array([0, 8]), np.array([0.0, 2.6]), UC, 6)
            self.play(FadeOut(mc), FadeOut(ld), FadeIn(Dot(Sx(0), radius=0.13, color=UC)), Create(line_di),
                      FadeIn(di), FadeOut(ml), run_time=1.6)

        # discrete time
        cu = np.array([-3.6, -0.3, 0])
        R = 1.75
        disk = ok(Circle(radius=R, stroke_width=0, fill_color=SC, fill_opacity=0.18).move_to(cu))
        circ = ok(Circle(radius=R, color=SC, stroke_width=5).move_to(cu))
        dax = VGroup(ok(arrow2(cu + 2.6 * LEFT, cu + 2.75 * RIGHT, GC, 5, 0.2)),
                     ok(arrow2(cu + 2.45 * DOWN, cu + 2.6 * UP, GC, 5, 0.2)))
        one = MathTex("1", font_size=MS, color=SC).move_to(cu + np.array([R + 0.25, -0.35, 0]))
        sp2 = self.mode_plot((0.6, 5.8, -2.45, 1.3))
        sax = sp2.axes(yorig=0)
        kl = MathTex("k", font_size=MS, color=GC).move_to(sp2.P(8, 0) + np.array([0.5, -0.4, 0]))
        lam_d = ValueTracker(0.8)
        TK = K_STEPS * 0.8

        def stems():
            l_ = lam_d.get_value()
            col = SC if abs(l_) < 1 else UC
            g = VGroup()
            for kk_, tt in zip(K_STEPS, TK):
                y = l_ ** kk_
                y = min(y, 2.6)
                g.add(ok(line(sp2.P(tt, 0), sp2.P(tt, y), col, 5)), Dot(sp2.P(tt, y), radius=0.08, color=col))
            return g

        def ddot():
            l_ = lam_d.get_value()
            return Dot(cu + np.array([R * l_, 0, 0]), radius=0.13, color=SC if abs(l_) < 1 else UC)
        stg = always_redraw(stems)
        dd = always_redraw(ddot)
        rec = MathTex(r"\mathbf x_{k+1} = A_d\,\mathbf x_k", r"\ \Rightarrow\ ", r"\mathbf x_k = A_d^{\,k}\,\mathbf x_0",
                      font_size=MS)
        self.fitw(rec, CX1 - CX0 - 0.4)
        rec.move_to([0, 2.45, 0])
        mk = MathTex(r"\lambda^k", font_size=MT).move_to(sp2.P(4, 2.7) + 0.25 * UP)
        txt = ("Discrete time is different. The state is multiplied by A d at every step. So the test is the size of "
               "each eigenvalue. If every eigenvalue lies inside the unit circle, the system is stable.")
        with self.S(txt, cite="M&C §12.1.3, p. 436, Eq. (12.49a); FBS §3.2, p. 3-14") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(dax), FadeIn(rec), FadeIn(sax), FadeIn(kl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(stg), FadeIn(dd), FadeIn(mk), run_time=1.0)
            self.at(t, T[2][0])
            self.play(lam_d.animate.set_value(1.08), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(disk), Create(circ), FadeIn(one), lam_d.animate.set_value(0.8), run_time=1.6)

        q = MathTex(r"\lambda = +\tfrac12:\ \text{stable?}", font_size=MT, color=HC).move_to([0, 2.45, 0])
        nl = VGroup(ok(arrow2([-3.4, 0.0, 0], [3.6, 0.0, 0], GC, 5, 0.2)),
                    ok(line([0, -0.15, 0], [0, 0.15, 0], GC, 5)), ok(line([2.8, -0.15, 0], [2.8, 0.15, 0], GC, 5)),
                    MathTex("0", font_size=MS, color=GC).move_to([0, -0.55, 0]),
                    MathTex("1", font_size=MS, color=GC).move_to([2.8, -0.55, 0]),
                    Dot([1.4, 0, 0], radius=0.16, color=HC),
                    MathTex(r"\tfrac12", font_size=MS, color=HC).move_to([1.4, 0.6, 0]))
        with self.S("Time for a quick check. An eigenvalue is plus one half. Is that stable?", tone="question") as t:
            stg.clear_updaters()
            dd.clear_updaters()
            self.swap([FadeIn(q), FadeIn(nl)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        # answer: two panels
        cL = np.array([-3.4, 0.75, 0])
        spL, SL = splane(cL, 1.2, 1.0, 1.9, 1.1, shade=True)
        dL = Dot(SL(HALF), radius=0.13, color=UC)
        pL = Plot((-5.6, -1.2, -2.75, -0.45), (0, 8), (0, 2.6))
        aL = pL.axes()
        yL = np.exp(HALF * T_MODE)
        keep = yL < 2.5
        cL_ = pL.curve(T_MODE[keep], yL[keep], UC, 6)
        tipL = ok(arrow2(pL.P(T_MODE[keep][-8], yL[keep][-8]), pL.P(T_MODE[keep][-1], yL[keep][-1]) + 0.12 * UP, UC, 6, 0.22))
        cR = np.array([3.4, 0.75, 0])
        Rr = 0.95
        ucR = VGroup(ok(Circle(radius=Rr, stroke_width=0, fill_color=SC, fill_opacity=0.18).move_to(cR)),
                     ok(Circle(radius=Rr, color=SC, stroke_width=5).move_to(cR)),
                     ok(arrow2(cR + 1.5 * LEFT, cR + 1.65 * RIGHT, GC, 5, 0.2)),
                     ok(arrow2(cR + 1.15 * DOWN, cR + 1.3 * UP, GC, 5, 0.2)))
        dR = Dot(cR + Rr * HALF * RIGHT, radius=0.13, color=SC)
        pR = Plot((1.2, 5.6, -2.75, -0.45), (0, 10), (0, 2.6))
        aR = pR.axes()
        stR = VGroup()
        for kk_ in K_STEPS:
            stR.add(ok(line(pR.P(kk_, 0), pR.P(kk_, 2.4 * HALF ** kk_), SC, 5)),
                    Dot(pR.P(kk_, 2.4 * HALF ** kk_), radius=0.07, color=SC))
        labL = MathTex(r"e^{t/2}\ \text{grows}", font_size=MS, color=UC).move_to([-3.4, 2.3, 0])
        labR = MathTex(r"(\tfrac12)^k\ \text{shrinks}", font_size=MS, color=SC).move_to([3.4, 2.3, 0])
        cap1 = Text("continuous", font_size=TS, color=GC).move_to(cL + np.array([-1.0, -1.45, 0]) + 0.0 * UP)
        cap2 = Text("discrete", font_size=TS, color=GC).move_to(cR + np.array([-1.0, -1.45, 0]))
        cap1.move_to([-3.4, 2.4, 0])
        labL.move_to([-2.3, -1.5, 0])
        cap2.move_to([3.4, 2.4, 0])
        labR.move_to([4.0, -1.3, 0])
        txt = ("It depends on the clock. In continuous time, the exponential grows. In discrete time, the powers of "
               "one half shrink.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(spL), FadeIn(ucR), FadeIn(cap1), FadeIn(cap2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(dL, scale=1.5), FadeIn(aL), Create(cL_), FadeIn(tipL), FadeIn(labL), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(dR, scale=1.5), FadeIn(aR), FadeIn(stR), FadeIn(labR), run_time=1.6)
        with self.S("Continuous time needs a negative real part. Discrete time is stable when every magnitude is below one.",
                    cite="FBS §5.3, p. 5-13, Theorem 5.1; M&C §12.1.3, p. 436", tone="key") as t:
            self.play(Indicate(spL[0], color=SC, scale_factor=1.0), run_time=1.2)
            self.play(Indicate(ucR[1], color=SC, scale_factor=1.1), run_time=1.2)

    # ==================================================================
    # 4 · Transfer functions
    # ==================================================================
    def spring_pic(self, c):
        """Sketch: wall, spring, damper, mass; force u and position q."""
        wall = VGroup(line(c + np.array([-2.2, -0.9, 0]), c + np.array([-2.2, 0.9, 0]), GC, 6))
        for k in range(6):
            y = -0.8 + 0.32 * k
            wall.add(line(c + np.array([-2.2, y, 0]), c + np.array([-2.45, y - 0.2, 0]), GC, 4))
        zz = [c + np.array([-2.2, 0.4, 0])]
        for k in range(9):
            zz.append(c + np.array([-1.95 + 0.17 * k, 0.4 + (0.2 if k % 2 == 0 else -0.2), 0]))
        zz.append(c + np.array([-0.4, 0.4, 0]))
        spring = polyline(zz, NC, 5)
        dmp = VGroup(line(c + np.array([-2.2, -0.4, 0]), c + np.array([-1.3, -0.4, 0]), NC, 5),
                     line(c + np.array([-1.3, -0.62, 0]), c + np.array([-1.3, -0.18, 0]), NC, 5),
                     line(c + np.array([-1.45, -0.7, 0]), c + np.array([-0.85, -0.7, 0]), NC, 5),
                     line(c + np.array([-1.45, -0.1, 0]), c + np.array([-0.85, -0.1, 0]), NC, 5),
                     line(c + np.array([-0.85, -0.7, 0]), c + np.array([-0.85, -0.1, 0]), NC, 5),
                     line(c + np.array([-1.3, -0.4, 0]), c + np.array([-0.4, -0.4, 0]), NC, 5))
        mass = ok(Rectangle(width=1.2, height=1.3, color=NC, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
                  .move_to(c + np.array([0.2, 0.0, 0])))
        u = ok(arrow2(c + np.array([0.8, 0, 0]), c + np.array([1.9, 0, 0]), LC, 7, 0.24))
        ul = MathTex("u", font_size=MS, color=LC).next_to(u, UP, buff=0.12)
        qa = ok(arrow2(c + np.array([0.2, -1.1, 0]), c + np.array([1.1, -1.1, 0]), HC, 5, 0.2))
        ql = MathTex("q", font_size=MS, color=HC).next_to(qa, RIGHT, buff=0.15)
        kl = MathTex("k", font_size=MS, color=GC).move_to(c + np.array([-1.2, 0.95, 0]))
        cl = MathTex("c", font_size=MS, color=GC).move_to(c + np.array([-1.15, -1.15, 0]))
        ml = MathTex("m", font_size=MS, color=WHITE).move_to(mass)
        return VGroup(wall, spring, dmp, mass, ml, u, ul, qa, ql, kl, cl)

    def ch_tf(self):
        hd = self.heading("4 · Transfer functions")
        blk = ok(RoundedRectangle(width=2.6, height=1.4, corner_radius=0.15, color=LC, stroke_width=6).move_to([0, 1.35, 0]))
        gl = MathTex("G(s)", font_size=60, color=LC).move_to(blk)
        ua = ok(arrow2([-3.6, 1.35, 0], [-1.35, 1.35, 0], WHITE, 6, 0.24))
        ya = ok(arrow2([1.35, 1.35, 0], [3.6, 1.35, 0], WHITE, 6, 0.24))
        ulb = MathTex("U(s)", font_size=MS).next_to(ua, UP, buff=0.15)
        ylb = MathTex("Y(s)", font_size=MS).next_to(ya, UP, buff=0.15)
        g_eq = MathTex(r"G(s) = \frac{Y(s)}{U(s)}", r"= C\,(sI - A)^{-1}B + D", font_size=MT)
        self.fitw(g_eq, CX1 - CX0 - 0.6)
        g_eq.move_to([0, -0.55, 0])
        g_eq[1].set_color(LC)
        z0 = Text("zero initial state", font_size=TS, color=GC).move_to([0, -1.6, 0])
        txt = ("Often you care about one input and one output. Take the Laplace transform, with zero initial state. The "
               "ratio of output to input is the transfer function, G of s. On screen, you see how to build it from A, "
               "B, C and D.")
        with self.S(txt, cite="FBS §9.1, p. 9-2; §9.2, p. 9-4, Eq. (9.4); §6.3, p. 6-23; §9.5, p. 9-24") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ua), FadeIn(ulb), FadeIn(blk), FadeIn(gl), FadeIn(ya), FadeIn(ylb)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(z0), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Write(g_eq[0]), run_time=1.3)
            self.at(t, T[3][0])
            self.play(Write(g_eq[1]), run_time=1.6)

        dt = MathTex(r"\det(sI - A) = 0", font_size=MS, color=HC).move_to([-3.2, -2.45, 0])
        pe = MathTex(r"\text{poles of } G = \text{eigenvalues of } A", font_size=MS, color=HC)
        self.fitw(pe, 6.4)
        pe.move_to([2.9, -2.45, 0])
        txt = ("G blows up where the matrix in brackets cannot be inverted. That happens exactly at the eigenvalues "
               "of A, the system matrix. So these eigenvalues are the poles of G.")
        with self.S(txt, cite="FBS §9.5, p. 9-24") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(z0), FadeIn(dt), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(pe), run_time=1.0)
            self.play(Indicate(pe, color=HC, scale_factor=1.05), run_time=1.2)

        # spring-mass example
        pic = self.spring_pic(np.array([-3.6, 0.9, 0]))
        nums = Text("m = 1,  c = 1,  k = 4", font_size=TX, color=GC).move_to([-3.6, -0.8, 0])
        mats = VGroup(MathTex("A =", font_size=MS), matrix_tex(A_S.tolist(), 0, font_size=MS),
                      MathTex(r",\ B =", font_size=MS), matrix_tex(B_S.tolist(), 0, font_size=MS)).arrange(RIGHT, buff=0.15)
        cm = VGroup(MathTex("C =", font_size=MS), matrix_tex(C_SM.tolist(), 0, font_size=MS),
                    MathTex(r",\ \ \mathbf x = (\dot q,\ q)", font_size=MS)).arrange(RIGHT, buff=0.15)
        mg = VGroup(mats, cm).arrange(DOWN, buff=0.35)
        self.fitw(mg, RW - 0.2)
        mg.move_to([RX + 0.1, 1.2, 0])
        txt = ("Let's compute an example. A mass on a spring, with damping. Mass one, damping one, spring constant "
               "four. The output is the position.")
        with self.S(txt, cite="FBS §3.2, Example 3.1, pp. 3-11 to 3-12") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pic[:5])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nums), FadeIn(pic[9:]), FadeIn(mats), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(pic[5:9]), FadeIn(cm), run_time=1.0)

        gs = MathTex(r"G(s) = \frac{1}{s^2 + s + 4}", font_size=60, color=LC).move_to([RX + 0.1, -0.4, 0])
        c = np.array([RX + 0.2, -2.25, 0])
        spg = VGroup(ok(arrow2(c + 2.3 * LEFT, c + 1.4 * RIGHT, GC, 5, 0.2)), ok(arrow2(c + 0.8 * DOWN, c + 0.85 * UP, GC, 5, 0.2)))
        xs = VGroup(*[pole_x(c + np.array([0.9 * p.real, 0.33 * p.imag, 0]), HC, 0.13) for p in EIG_S])
        pr = MathTex(rf"-\tfrac12 \pm {abs(EIG_S.imag).max():.2f}\,j", font_size=MS, color=HC).move_to(c + np.array([-3.2, 0.25, 0]))
        pr.next_to(xs[np.argmax(EIG_S.imag)], LEFT, buff=0.2)
        txt = ("Here is G. Its denominator is a quadratic, with coefficients one, one and four. Its two poles are a complex pair, with real part minus "
               "one half. They match the eigenvalues of A.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(nums), Write(gs), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(spg), FadeIn(xs), FadeIn(pr), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(xs, color=HC, scale_factor=1.2), run_time=1.2)

        q = Text("constant push u = 1: where does q end up?", font_size=TX, color=HC)
        self.fitw(q, CX1 - CX0 - 0.6)
        q.move_to([0, 2.45, 0])
        pl = Plot((-5.6, 5.0, -2.4, 1.6), (0, 12), (0, 0.4))
        axs = pl.axes()
        tk = VGroup()
        for tt in (4, 8, 12):
            tk.add(ok(line(pl.P(tt, 0) + 0.1 * DOWN, pl.P(tt, 0) + 0.1 * UP, GC)),
                   MathTex(str(tt), font_size=MS, color=GC).move_to(pl.P(tt, 0) + 0.45 * DOWN))
        tsl = Text("t (s)", font_size=TS, color=GC).move_to(pl.P(12, 0) + np.array([0.75, 0.4, 0]))
        ql = MathTex("q", font_size=MS, color=GC).next_to(pl.P(0, 0.4), RIGHT, buff=0.25)
        stp = pl.curve(T_ST, Y_ST, NC, 6)
        with self.S("Before I show it. You push with a constant force of one. Where does the position end up?",
                    tone="question") as t:
            self.swap([FadeIn(q), FadeIn(axs), FadeIn(tk), FadeIn(tsl), FadeIn(ql)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        fin = dashed(pl.P(0, G0), pl.P(12, G0), HC, 5)
        g0 = MathTex(rf"G(0) = -C A^{{-1}} B + D = {G0:.2f}", font_size=MS, color=HC)
        self.fitw(g0, CX1 - CX0 - 0.6)
        g0.move_to([0.4, 2.45, 0])
        stab = Text("stable system: final value of a unit step", font_size=TS, color=HC).move_to([1.6, 1.85, 0])
        txt = ("At G of zero, which is one quarter. For a state space model, G of zero is minus C A inverse B, plus D. "
               "It is the final value of a unit step, if the system is stable.")
        with self.S(txt, cite="FBS §6.3, pp. 6-20, 6-24, Eq. (6.22); §9.5, p. 9-23") as t:
            T = self.sent_times(t, txt)
            self.play(Create(stp), run_time=2.2)
            self.play(Create(fin), run_time=0.8)
            self.at(t, T[1][0])
            self.swap([FadeIn(g0)], keep=[hd, axs, tk, tsl, ql, stp, fin], rt=1.0)
        with self.S("Two facts to keep. The poles of G are the eigenvalues of A. And for a stable system, G of zero is the final value of a unit step.",
                    cite="FBS §9.5, pp. 9-23 to 9-24", tone="key") as t:
            self.play(FadeIn(stab), Indicate(fin, color=HC, scale_factor=1.0), run_time=1.3)
            self.play(Indicate(g0, color=HC, scale_factor=1.05), run_time=1.2)

    # ==================================================================
    # 5 · Step-response metrics
    # ==================================================================
    def ch_step(self):
        hd = self.heading("5 · Step-response metrics")
        pl = Plot((-5.4, 4.4, -2.45, 2.0), (0, 12), (0, 1.5))
        axs = pl.axes()
        tk = VGroup()
        for tt in (4, 8, 12):
            tk.add(ok(line(pl.P(tt, 0) + 0.1 * DOWN, pl.P(tt, 0) + 0.1 * UP, GC)),
                   MathTex(str(tt), font_size=MS, color=GC).move_to(pl.P(tt, 0) + 0.45 * DOWN))
        tsl = Text("t (s)", font_size=TS, color=GC).move_to(pl.P(12, 0) + np.array([0.75, 0.4, 0]))
        yl = MathTex(r"y / y_\infty", font_size=MS, color=GC).next_to(pl.P(0, 1.5), LEFT, buff=0.15)
        stp = pl.curve(T_ST, Y_N1, NC, 6)
        one = dashed(pl.P(0, 1), pl.P(12, 1), GC, 4)
        onel = MathTex("1", font_size=MS, color=GC).next_to(pl.P(0, 1), LEFT, buff=0.15)
        # rise time
        p10, p90 = pl.P(T10, 0.1), pl.P(T90, 0.9)
        r_d = VGroup(Dot(p10, radius=0.08, color=LC), Dot(p90, radius=0.08, color=LC),
                     dashed(pl.P(0, 0.1), p10, LC, 4), dashed(pl.P(0, 0.9), p90, LC, 4))
        r_l = MathTex(rf"T_r \approx {TR:.1f}\ \mathrm{{s}}", font_size=MS, color=LC).move_to(pl.P(T90, 0.9) + np.array([1.5, -0.55, 0]))
        r_n = VGroup(MathTex(r"10\,\%", font_size=MS, color=LC), MathTex(r"90\,\%", font_size=MS, color=LC))
        r_n[0].next_to(pl.P(0, 0.1), LEFT, buff=0.15)
        r_n[1].next_to(pl.P(0, 0.9), LEFT, buff=0.15)
        # overshoot
        pk = pl.P(T_PK, YMAX_N)
        o_a = ok(DoubleArrow(pl.P(T_PK, 1.0), pk, buff=0, color=UC, stroke_width=6, tip_length=0.18))
        o_l = Text("overshoot", font_size=TS, color=UC).next_to(pk, RIGHT, buff=0.3)
        # settling
        band = ok(Rectangle(width=pl.P(12, 0)[0] - pl.P(0, 0)[0], height=pl.P(0, 1.02)[1] - pl.P(0, 0.98)[1],
                            stroke_width=0, fill_color=SC, fill_opacity=0.45).move_to(pl.P(6, 1.0)))
        s_v = dashed(pl.P(TSET, 0), pl.P(TSET, 1.42), SC, 5)
        s_l = MathTex(rf"T_s \approx {TSET:.1f}\ \mathrm{{s}}", font_size=MS, color=SC).move_to(pl.P(TSET, 1.4) + np.array([1.55, 0.05, 0]))
        b_l = MathTex(r"\pm 2\,\%", font_size=MS, color=SC).move_to(pl.P(12, 1.0) + np.array([0.85, 0.3, 0]))
        nm = Text("our spring, divided by its final value", font_size=TS, color=GC).move_to([0, 2.5, 0])
        txt = ("Three numbers describe the shape of a step response. Rise time goes from ten to ninety percent of the "
               "final value. Overshoot is how far the first peak goes above the final value. Settling time is when "
               "the response stays within two percent.")
        with self.S(txt, cite="FBS §6.3, p. 6-21, Fig. 6.9") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axs), FadeIn(tk), FadeIn(tsl), FadeIn(yl), FadeIn(one),
                       FadeIn(nm)], rt=1.0)
            self.play(Create(stp), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(r_d), FadeIn(r_n), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowFromCenter(o_a), FadeIn(o_l), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(band), FadeIn(b_l), Create(s_v), run_time=1.2)

        txt = ("Let's measure them on our spring, divided by its final value. The rise time is about six tenths of a "
               "second. The settling time is about seven seconds.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(nm, color=WHITE, scale_factor=1.05), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(r_l), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(s_l), run_time=0.9)

        # poles of the standard second-order system
        c = np.array([-4.05, -0.6, 0])
        sc = 0.45
        spa = VGroup(ok(arrow2(c + 2.2 * LEFT, c + 1.35 * RIGHT, GC, 5, 0.2)), ok(arrow2(c + 2.2 * DOWN, c + 2.2 * UP, GC, 5, 0.2)))

        def S_(z):
            return c + sc * np.array([np.real(z), np.imag(z), 0])
        wnv = ValueTracker(WN)

        def poles():
            w_ = wnv.get_value()
            p = -ZETA * w_ + 1j * w_ * np.sqrt(1 - ZETA ** 2)
            g = VGroup(pole_x(S_(p)), pole_x(S_(np.conj(p))), line(c, S_(p), LC, 4))
            arc = Arc(radius=sc * w_, start_angle=np.angle(p), angle=2 * (np.pi - np.angle(p)), arc_center=c,
                      color=GC, stroke_width=4)
            arc.audit_ok = True
            return VGroup(DashedVMobject(arc, num_dashes=10), *g)
        pg = always_redraw(poles)
        pf = MathTex(r"\lambda = -\zeta\omega_n \pm j\,\omega_n\sqrt{1-\zeta^2}", font_size=MS, color=HC)
        self.fitw(pf, CX1 - CX0 - 0.4)
        pf.move_to([0, 2.45, 0])
        sform = MathTex(r"\frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}", font_size=MS, color=LC)
        pl2 = Plot((-1.2, 5.3, -2.45, 1.45), (0, 12), (0, 1.5))
        axs2 = pl2.axes()
        tk2 = VGroup()
        for tt in (4, 8, 12):
            tk2.add(ok(line(pl2.P(tt, 0) + 0.1 * DOWN, pl2.P(tt, 0) + 0.1 * UP, GC)),
                    MathTex(str(tt), font_size=MS, color=GC).move_to(pl2.P(tt, 0) + 0.45 * DOWN))
        st2 = pl2.curve(T_ST, Y_N1, NC, 6)
        one2 = dashed(pl2.P(0, 1), pl2.P(12, 1), GC, 4)
        sform.move_to([2.05, 1.95, 0])
        rl = MathTex(r"|\lambda| = \omega_n", font_size=MS, color=LC).move_to(S_(POLE) + np.array([-0.95, 0.45, 0]))
        txt = ("Our spring is now the standard second order system. Its poles sit on a circle of radius omega n. Their "
               "angle is set by the damping ratio, zeta.")
        with self.S(txt, cite="lesson m07 L1; FBS §7.3, p. 7-18, Eq. (7.22); p. 7-21") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(spa), FadeIn(pf), FadeIn(axs2), FadeIn(tk2), FadeIn(st2), FadeIn(one2)],
                      keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(pg), FadeIn(rl), run_time=1.3)
            self.at(t, T[2][0])
            self.play(Indicate(pf, color=HC, scale_factor=1.04), run_time=1.3)

        zv = VGroup(MathTex(r"\zeta = \tfrac14", font_size=MS, color=HC), MathTex(r"\omega_n = 2", font_size=MS, color=HC)).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([-5.6, 1.85, 0])
        with self.S("For our spring, zeta is one quarter, and omega n is two.") as t:
            self.play(FadeIn(zv), run_time=1.0)

        q = Text("double ωn, keep ζ: the overshoot?", font_size=TX, color=HC)
        self.fitw(q, CX1 - CX0 - 0.6)
        q.move_to([0, 2.45, 0])
        with self.S("Before I show it. Double omega n, and keep zeta. What happens to the overshoot?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, spa, pg, axs2, tk2, st2, one2, rl, zv], rt=0.9)
        self.wait(PAUSE)

        st3 = pl2.curve(T_ST, Y_N2, HC, 6)
        pkl = dashed(pl2.P(0, YMAX_N), pl2.P(12, YMAX_N), UC, 4)
        zv2 = VGroup(MathTex(r"\zeta = \tfrac14", font_size=MS, color=HC), MathTex(r"\omega_n = 4", font_size=MS, color=HC)).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to(zv)
        txt = ("Nothing. The poles move straight out, twice as far. The response keeps its shape, and runs twice as "
               "fast. Zeta sets the shape, and omega n sets the speed.")
        with self.S(txt, cite="FBS §7.3, p. 7-19, Fig. 7.8") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pkl)], keep=[hd, spa, pg, axs2, tk2, st2, one2, rl, zv], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeOut(rl), wnv.animate.set_value(2 * WN), Transform(zv, zv2), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(st3), run_time=1.8)

        d2 = VGroup(Text("overshoot: a function of ζ only", font_size=TX, color=UC),
                    Text("the formula: your derivation D2", font_size=TS, color=GC)).arrange(DOWN, buff=0.12)
        self.fitw(d2, CX1 - CX0 - 0.6)
        d2.move_to([0, 2.3, 0])
        txt = "The overshoot depends only on zeta. Derive the formula yourself, in derivation D two."
        with self.S(txt, cite="lesson m07 L1; FBS §7.3, p. 7-19") as t:
            pg.clear_updaters()
            self.swap([FadeIn(d2)], keep=[hd, spa, pg, axs2, tk2, st2, one2, zv, st3, pkl], rt=0.9)

        rule = VGroup(MathTex(r"T_s \approx \frac{4}{\zeta\,\omega_n} = 8\ \mathrm{s}", font_size=MS, color=SC),
                      MathTex(rf"\text{{measured: }} {TSET:.1f}\ \mathrm{{s}}", font_size=MS, color=WHITE),
                      Text("(ζ = 1/4, ωn = 2)", font_size=TS, color=GC)).arrange(DOWN, buff=0.3)
        self.fitw(rule, 4.9)
        rule.move_to([-3.75, -0.4, 0])
        txt = ("A rule of thumb gives the settling time as four over zeta omega n. For our spring, that is eight "
               "seconds. We measured about seven. It is an approximation, so measure on the response itself.")
        with self.S(txt, cite="FBS §7.3, p. 7-20, Table 7.1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rule[0]), FadeIn(rule[2])], keep=[hd, axs2, tk2, st2, st3, one2, pkl], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rule[1]), run_time=0.9)
        with self.S("Zeta sets the shape, and omega n sets the speed. Measure the metrics on the response itself.",
                    cite="FBS §7.3, p. 7-19", tone="key") as t:
            self.play(Indicate(rule[1], color=WHITE, scale_factor=1.08), run_time=1.3)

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
        # 1: tangent on the drag curve
        c = mid(0)
        p = Plot((c[0] - 1.6, c[0] + 1.6, c[1] - 0.9, c[1] + 0.9), (0, 45), (0, 1000))
        vs = np.linspace(0, 45, 61)
        g = VGroup(p.curve(vs, drag(vs), NC, 5),
                   p.curve(np.array([10, 45]), tangent(np.array([10.0, 45.0])), LC, 5),
                   Dot(p.P(V0, F0), radius=0.08, color=HC))
        out.append(VGroup(g, cap(0, Text("tangent", font_size=TS))))
        # 2: the V-shaped error curve
        c = mid(1)
        p = Plot((c[0] - 1.6, c[0] + 1.6, c[1] - 0.9, c[1] + 0.9), (-1, -15), (-10, 0))
        g = VGroup(polyline([p.P(np.log10(h), np.log10(e)) for h, e in zip(FD_H, FD_E)], UC, 5),
                   Dot(p.P(np.log10(FD_BEST), np.log10(FD_E.min())), radius=0.08, color=WHITE))
        out.append(VGroup(g, cap(1, Text("balance the errors", font_size=TS))))
        # 3: left half plane and unit circle
        c = mid(2)
        cl, cr = c + 0.85 * LEFT, c + 0.95 * RIGHT
        g = VGroup(ok(Rectangle(width=0.7, height=1.6, stroke_width=0, fill_color=SC, fill_opacity=0.3).move_to(cl + 0.35 * LEFT)),
                   ok(line(cl + 0.8 * DOWN, cl + 0.8 * UP, GC, 4)), ok(line(cl + 0.75 * LEFT, cl + 0.75 * RIGHT, GC, 4)),
                   ok(Circle(radius=0.6, stroke_width=4, color=SC, fill_color=SC, fill_opacity=0.3).move_to(cr)),
                   ok(line(cr + 0.8 * LEFT, cr + 0.8 * RIGHT, GC, 4)))
        out.append(VGroup(g, cap(2, MathTex(r"\mathrm{Re}\,\lambda < 0\ \ \cdot\ \ |\lambda| < 1", font_size=MS))))
        # 4: G(s) with its poles
        c = mid(3)
        g = VGroup(ok(RoundedRectangle(width=1.6, height=0.95, corner_radius=0.12, color=LC, stroke_width=5).move_to(c + 0.6 * LEFT)),
                   MathTex("G(s)", font_size=MS, color=LC).move_to(c + 0.6 * LEFT),
                   *[pole_x(c + np.array([1.2 + 0.5 * p_.real, 0.3 * p_.imag, 0]), HC, 0.12) for p_ in EIG_S])
        out.append(VGroup(g, cap(3, Text("poles = eig(A)", font_size=TS))))
        # 5: same shape, twice as fast
        c = mid(4)
        p = Plot((c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8), (0, 12), (0, 1.5))
        g = VGroup(p.curve(T_ST, Y_N1, NC, 5), p.curve(T_ST, Y_N2, HC, 5))
        out.append(VGroup(g, cap(4, Text("ζ: shape · ωn: speed", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        txt = ("A linear model is the tangent at an equilibrium. For the finite difference step, balance truncation "
               "against round off. Stable means negative real parts. In discrete time, magnitudes below one are enough. "
               "The eigenvalues of A are the poles of the transfer function. And zeta sets the shape of the step "
               "response, while omega n sets its speed.")
        with self.S("Here are the five ideas again, one picture each.") as t0:
            self.swap([FadeIn(hd)], rt=1.0)
            self.play(FadeIn(th[0], scale=0.9), run_time=0.9)
            with self.key_after(t0, txt, "FBS §6.4, p. 6-30; TM-86382, p. 3; FBS Thm. 5.1, p. 5-13; M&C p. 436; FBS pp. 9-24, 7-19") as t:
                T = self.sent_times(t, txt, "key")
                self.play(Indicate(th[0][1], color=LC, scale_factor=1.1), run_time=0.9)
                for k in range(1, 5):
                    self.at(t, max(0.0, T[k][0] - 0.3))
                    self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=HC),
                     Text("five functions  ·  gnclab check m07.L1", font_size=TX, color=GC),
                     Text("derive D1 and D2 on paper", font_size=TX, color=GC)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the five functions, and run the lesson check. Then derive "
                    "D one and D two on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
