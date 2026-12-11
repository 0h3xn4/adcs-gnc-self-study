"""m07.L3 - State feedback (animated lecture).

Built on the approved M01 lectures and M07 L1-L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M07):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the pendulum poles and the pole path, the rank of the controllability
  matrix, the moving and the stuck pole, the speed and effort ratio of two pole placements,
  the LQR responses, the distance of each Nyquist curve to -1 and the phase margins, the
  disturbance responses with and without the integrator, the observer response;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m07.py, lesson m07 L3): the lecture shows no gain K and no
observer gain L as numbers (drills m07.pole-placement: companion-form K, double-integrator
observer gain), no determinant of a controllability matrix of a random pair (drill
m07.controllability; the only example is two identical copies, whose columns are equal), no
scalar LQR gain or closed-loop pole (derivation D5, drill m07.lqr), no augmented A_a, B_a
(lesson exercise) and no "slowest eigenvalue" answer (drill m07.separation). It names D5,
the notebook and "gnclab check m07.L3" instead.

Course conventions (lesson m07 L3): u = -K x, x_dot = (A - B K) x; W_c = [B, AB, ..., A^(n-1) B];
Ackermann K = [0 ... 0 1] W_c^-1 alpha_c(A); J = int (x'Qx + u'Ru) dt, K = R^-1 B'P,
A'P + PA - PBR^-1B'P + Q = 0; z_dot = y - r, u = -K_x x - K_i z; observer
xhat_dot = A xhat + B u + L (y - C xhat), e = x - xhat, e_dot = (A - LC) e. FBS = Astrom & Murray,
Feedback Systems, 2nd ed. (v3.1.5; FBS writes Q_x, Q_u, S for Q, R, P and W_r for W_c).
Every cited narration block is listed in L3_state_feedback.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.linalg import expm, solve_continuous_are
from scipy.signal import place_poles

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
LW = LBOX[1] - LBOX[0]


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
KC = YELLOW                       # controller / state-feedback poles, highlights
OC = "#58c4dd"                    # observer, estimate (the course's BLUE accent)
GOOD = GREEN                      # LQR, integral action, the good variant
BAD = RED                         # unstable / unreachable / the bad variant
AX = GREY_B                       # axes, references
UC = ORANGE                       # control effort u

MT = 48
MS = 44
TX = 32
TS = 30
SW = 6

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
D2R = np.pi / 180


# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
def lqr(A, B, Q, R):
    P = solve_continuous_are(A, B, Q, R)
    return np.linalg.solve(R, B.T @ P), P


def sim(Acl, x0, T, n=1201, Bd=None, d_of_t=None):
    """x' = Acl x (+ Bd d(t), d piecewise constant per step), exact per step."""
    t = np.linspace(0, T, n)
    dt = t[1] - t[0]
    m = len(x0)
    X = np.zeros((n, m))
    X[0] = x0
    E = expm(Acl * dt)
    if Bd is not None:
        M = np.zeros((m + 1, m + 1))
        M[:m, :m] = Acl
        M[:m, m] = Bd
        Ed = expm(M * dt)[:m, m]
    for k in range(n - 1):
        X[k + 1] = E @ X[k]
        if Bd is not None:
            X[k + 1] += Ed * d_of_t(t[k])
    return t, X


def loop_at_input(K, A, B, w):
    """L(jw) = K (jw I - A)^-1 B: the loop broken at the plant input (u = -K x)."""
    n = A.shape[0]
    return np.array([(K @ np.linalg.solve(1j * ww * np.eye(n) - A, B))[0, 0] for ww in w])


def pm_of(Lw, w):
    m = np.abs(Lw)
    idx = np.where(np.diff(np.sign(m - 1)) != 0)[0]
    assert len(idx) == 1                                       # one gain crossover
    return 180 + np.angle(Lw[idx[0]]) / D2R


# -- the balance model (FBS Example 5.4, Eq. 5.5, mgl/Jt = 1, l/Jt = 1, c = 0, linearised) --
AP = np.array([[0.0, 1.0], [1.0, 0.0]])
BP = np.array([[0.0], [1.0]])
EIG_OL = np.sort(np.linalg.eigvals(AP).real)
assert np.allclose(EIG_OL, [-1.0, 1.0])


def place(A, B, poles):
    return place_poles(A, B, poles).gain_matrix


ZETA = 0.7


def design(wc):
    p = wc * np.array([-ZETA + 1j * np.sqrt(1 - ZETA ** 2), -ZETA - 1j * np.sqrt(1 - ZETA ** 2)])
    return place(AP, BP, p), p


# chapter 1: the pole path while the gains of one design grow from 0 to 1
K_PATH, P_PATH = design(2.0)


def path_eigs(s):
    r = np.linalg.eigvals(AP - BP @ (s * K_PATH))
    if np.all(np.abs(r.imag) < 1e-9):
        return sorted(r.real, reverse=True)                     # marker 0 starts at +1
    return [complex(x) for x in sorted(r, key=lambda z: -z.imag)]


_ss = np.linspace(0, 1, 401)
_pe = [path_eigs(s) for s in _ss]
assert np.isclose(np.real(_pe[0][0]), 1.0) and np.isclose(np.real(_pe[0][1]), -1.0)
assert np.allclose(np.sort_complex(np.array(_pe[-1], complex)), np.sort_complex(P_PATH))
assert np.all(np.real(_pe[-1]) < 0)
TH0 = 0.2
T1 = 6.0
_t1, X_OL = sim(AP, np.array([TH0, 0.0]), T1)
_t1, X_CL = sim(AP - BP @ K_PATH, np.array([TH0, 0.0]), T1)
assert X_OL[-1, 0] > 10 and abs(X_CL[-1, 0]) < 1e-3              # falls / stays up

# chapter 2: two identical copies x_i' = x_i + u (FBS Fig. 7.3 idea)
A2 = np.eye(2)
B2 = np.array([[1.0], [1.0]])
WC2 = np.hstack([B2, A2 @ B2])
assert np.linalg.matrix_rank(WC2) == 1 and np.allclose(WC2, 1.0)
K2S = [np.array([[1.0, 1.0]]), np.array([[3.0, 0.5]]), np.array([[0.0, 5.0]])]
MOV2 = []
for _k in K2S:
    _ev = np.sort(np.linalg.eigvals(A2 - B2 @ _k).real)
    assert np.isclose(_ev[1], 1.0)                               # one pole stays at +1
    MOV2.append(_ev[0])
assert np.allclose(MOV2, [-1.0, -2.5, -4.0])

# chapter 3: two pole placements, four times apart
K_SLOW, P_SLOW = design(1.0)
K_FAST, P_FAST = design(4.0)
T3 = 6.0
_t3, XS = sim(AP - BP @ K_SLOW, np.array([TH0, 0.0]), T3, n=2401)
_t3, XF = sim(AP - BP @ K_FAST, np.array([TH0, 0.0]), T3, n=2401)
US = -(XS @ K_SLOW.T)[:, 0]
UF = -(XF @ K_FAST.T)[:, 0]


def settle(t, x, band=0.01):
    return t[min(np.where(np.abs(x) > band)[0][-1] + 1, len(t) - 1)]


TS_S, TS_F = settle(_t3, XS[:, 0]), settle(_t3, XF[:, 0])
PK_S, PK_F = np.abs(US).max(), np.abs(UF).max()
assert 3.9 < TS_S / TS_F < 4.1                                   # "four times sooner"
assert 8.0 < PK_F / PK_S < 9.0 and f"{PK_F / PK_S:.1f}" == "8.5"   # "more than eight times"

# chapter 4: LQR on the double integrator (lesson "See it"), Q = diag(1, 0)
AD = np.array([[0.0, 1.0], [0.0, 0.0]])
BD = np.array([[0.0], [1.0]])
CD = np.array([[1.0, 0.0]])
QD = np.diag([1.0, 0.0])
RS = [0.01, 0.1, 1.0, 10.0]
T4 = 10.0
LQ = {}
for _r in RS:
    _K, _P = lqr(AD, BD, QD, np.array([[_r]]))
    _t4, _X = sim(AD - BD @ _K, np.array([1.0, 0.0]), T4)
    LQ[_r] = (_K, _X, -(_X @ _K.T)[:, 0])
_pk = [np.abs(LQ[r][2]).max() for r in RS]
_st = [settle(_t4, LQ[r][1][:, 0], 0.02) for r in RS]
assert all(a > b for a, b in zip(_pk, _pk[1:]))                  # smaller R: larger command
assert all(a < b for a, b in zip(_st[:3], _st[1:3]))             # smaller R: faster
assert _st[RS.index(0.1)] < _st[RS.index(1.0)]
W_NY = np.logspace(-3, 3, 60001)
K_LQ = LQ[1.0][0]
L_LQ = loop_at_input(K_LQ, AD, BD, W_NY)
for _r in RS:                                                     # |1 + L| >= 1 for every R
    assert np.abs(1 + loop_at_input(LQ[_r][0], AD, BD, W_NY)).min() > 1 - 1e-9
PM_LQ = pm_of(L_LQ, W_NY)
assert PM_LQ >= 60 and f"{PM_LQ:.0f}" == "66"
L_PP = loop_at_input(K_SLOW, AP, BP, W_NY)
DIST_PP = np.abs(1 + L_PP).min()
PM_PP = pm_of(L_PP, W_NY)
assert DIST_PP < 0.75 and f"{PM_PP:.0f}" == "42"                 # cuts into the circle

# chapter 5: integral action; constant push d on the double integrator from t = 2 s
T_D = 2.0
T5 = 20.0
D1, D2 = 0.5, 1.0
AA = np.block([[AD, np.zeros((2, 1))], [CD, np.zeros((1, 1))]])  # code only (lesson exercise)
BA = np.vstack([BD, [[0.0]]])
K_AUG, _ = lqr(AA, BA, np.diag([1.0, 0.0, 1.0]), np.eye(1))
assert np.all(np.linalg.eigvals(AA - BA @ K_AUG).real < 0)


def dist_run(d, integ):
    f = (lambda t: d if t >= T_D else 0.0)
    if integ:
        return sim(AA - BA @ K_AUG, np.zeros(3), T5, n=2001, Bd=np.array([0.0, 1.0, 0.0]), d_of_t=f)
    return sim(AD - BD @ K_LQ, np.zeros(2), T5, n=2001, Bd=np.array([0.0, 1.0]), d_of_t=f)


_t5, XN1 = dist_run(D1, False)
_t5, XI1 = dist_run(D1, True)
_t5, XN2 = dist_run(D2, False)
_t5, XI2 = dist_run(D2, True)
assert f"{XN1[-1, 0]:.2f}" == "0.50" and f"{XN2[-1, 0]:.2f}" == "1.00"   # offset doubles
assert abs(XI1[-1, 0]) < 1e-3 and abs(XI2[-1, 0]) < 1e-3                # stays at zero

# chapter 6: observer, position measured only; observer poles 3x the LQR poles (as the notebook)
P_CTRL = np.linalg.eigvals(AD - BD @ K_LQ)
P_OBS = 3 * P_CTRL
L_OB = place(AD.T, CD.T, P_OBS).T                                 # code only (drill)
assert np.allclose(np.sort_complex(np.linalg.eigvals(AD - L_OB @ CD)), np.sort_complex(P_OBS))
assert np.allclose(np.sort_complex(np.linalg.eigvals(AD.T - CD.T @ L_OB.T)), np.sort_complex(P_OBS))  # duality
assert np.linalg.matrix_rank(np.vstack([CD, CD @ AD])) == 2       # (A, C) observable
# observer running beside the state feedback u = -K x; estimate starts at zero
T6 = 6.0
_M6 = np.block([[AD - BD @ K_LQ, np.zeros((2, 2))], [L_OB @ CD - BD @ K_LQ, AD - L_OB @ CD]])
_t6, X6 = sim(_M6, np.array([1.0, 0.8, 0.0, 0.0]), T6)
assert abs(X6[-1, 1] - X6[-1, 3]) < 1e-3 and abs(X6[0, 1] - X6[0, 3]) > 0.5
_ttr = _t6[np.where(np.abs(X6[:, 1] - X6[:, 3]) > 0.02)[0][-1] + 1]
assert 1.0 < _ttr < 3.0                                           # "locks on within a few seconds"
# separation: [x; e] coordinates, block triangular, poles = union
ACL = np.block([[AD - BD @ K_LQ, BD @ K_LQ], [np.zeros((2, 2)), AD - L_OB @ CD]])
assert np.allclose(np.sort_complex(np.linalg.eigvals(ACL)), np.sort_complex(np.r_[P_CTRL, P_OBS]))
_AC = AD - BD @ K_LQ - L_OB @ CD
L_OBS = np.array([(K_LQ @ np.linalg.solve(1j * ww * np.eye(2) - _AC, L_OB))[0, 0] *
                  (CD @ np.linalg.solve(1j * ww * np.eye(2) - AD, BD))[0, 0] for ww in W_NY])
PM_OB = pm_of(L_OBS, W_NY)
DIST_OB = np.abs(1 + L_OBS).min()
assert f"{PM_OB:.0f}" == "41" and DIST_OB < 0.7

# recap of m07 L2: its example loop C = 2 + 1/s, G = 8/((s+1)(s+2)(s+4))
def L2loop(w):
    s = 1j * np.asarray(w, float)
    return (2 + 1 / s) * 8 / ((s + 1) * (s + 2) * (s + 4))


_w2 = np.logspace(-3, 3, 200001)
SM2 = float(np.min(np.abs(1 + L2loop(_w2))))
assert 0.55 < SM2 < 0.6


# ----------------------------------------------------------------------------
# drawing helpers (as in M01-M07)
# ----------------------------------------------------------------------------
def P3(x, y):
    return np.array([x, y, 0.0])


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
        for x in m.get_family():
            x.audit_ok = True
    return mobs[0] if len(mobs) == 1 else mobs


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    m.audit_ok = True
    return m


def dashed(a, b, color, sw=4, dash=0.12):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=dash)
    ok(d)
    return d


def xmark(p, color, r=0.15, sw=7):
    p = np.asarray(p, float)
    g = VGroup(Line(p + r * UL, p + r * DR, color=color, stroke_width=sw),
               Line(p + r * UR, p + r * DL, color=color, stroke_width=sw))
    ok(g)
    return g


class Plot:
    """A rectangular plot area with a linear or log10 mapping on each axis."""

    def __init__(self, x0, x1, y0, y1, u0, u1, v0, v1, logx=False, logy=False):
        self.box = (x0, x1, y0, y1)
        self.u0, self.u1, self.v0, self.v1 = u0, u1, v0, v1
        self.logx, self.logy = logx, logy

    def X(self, u):
        u = np.log10(u) if self.logx else u
        return self.box[0] + (u - self.u0) / (self.u1 - self.u0) * (self.box[1] - self.box[0])

    def Y(self, v):
        v = np.log10(v) if self.logy else v
        return self.box[2] + (v - self.v0) / (self.v1 - self.v0) * (self.box[3] - self.box[2])

    def p(self, u, v):
        return P3(self.X(u), self.Y(v))

    def curve(self, us, vs, color, sw=6, clip=False):
        pts = [self.p(u, v) for u, v in zip(us, vs)]
        if clip:
            pts = [q for q in pts if self.box[2] - 1e-6 <= q[1] <= self.box[3] + 1e-6]
        for q in pts:
            assert self.box[0] - 1e-6 <= q[0] <= self.box[1] + 1e-6 and self.box[2] - 1e-6 <= q[1] <= self.box[3] + 1e-6
        return polyline(pts, color, sw)

    def frame(self, color=GREY_B, zero=None):
        x0, x1, y0, y1 = self.box
        yb = y0 if zero is None else self.Y(zero)
        return VGroup(ok(Line(P3(x0, yb), P3(x1 + 0.25, yb), color=color, stroke_width=4)),
                      ok(Line(P3(x0, y0), P3(x0, y1 + 0.15), color=color, stroke_width=4)))

    def hline(self, v, color=GREY_B):
        return dashed(P3(self.box[0], self.Y(v)), P3(self.box[1], self.Y(v)), color)

    def vline(self, u, color=GREY_B):
        return dashed(P3(self.X(u), self.box[2]), P3(self.X(u), self.box[3]), color)


class SPlane:
    """Complex plane window: centre c of the origin, k scene units per unit, extents in units."""

    def __init__(self, o, k, re0, re1, im0, im1):
        self.o, self.k = np.asarray(o, float), k
        self.re0, self.re1, self.im0, self.im1 = re0, re1, im0, im1

    def p(self, z):
        z = complex(z)
        return self.o + self.k * np.array([z.real, z.imag, 0.0])

    def axes(self, labels=True):
        g = VGroup(ok(Line(self.p(self.re0), self.p(self.re1), color=AX, stroke_width=4)),
                   ok(Line(self.p(1j * self.im0), self.p(1j * self.im1), color=AX, stroke_width=4)))
        if labels:
            g.add(MathTex(r"\mathrm{Re}", font_size=MS, color=AX).next_to(self.p(self.re1), DOWN, buff=0.15).shift(0.3 * LEFT))
            g.add(MathTex(r"\mathrm{Im}", font_size=MS, color=AX).next_to(self.p(1j * self.im1), RIGHT, buff=0.15).shift(0.2 * DOWN))
        return g

    def lhp(self, color=GOOD, op=0.12):
        w = -self.re0 * self.k
        h = (self.im1 - self.im0) * self.k
        r = Rectangle(width=w, height=h, stroke_width=0, fill_color=color, fill_opacity=op)
        r.move_to(self.p(complex(self.re0 / 2, (self.im0 + self.im1) / 2)))
        return ok(r)

    def tick(self, x, lab, color=AX, up=False):
        q = self.p(x)
        g = VGroup(ok(Line(q + 0.1 * DOWN, q + 0.1 * UP, color=color, stroke_width=4)),
                   MathTex(lab, font_size=MS, color=color).next_to(q, UP if up else DOWN, buff=0.38))
        return g


def block(text, w=1.5, h=1.0, color=WHITE):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12, color=color, stroke_width=5)
    t = MathTex(text, font_size=MT, color=color).move_to(r)
    return VGroup(r, t)


class Lecture(LectureScene):
    lecture_id = "m07.L3"
    title = "State feedback"

    # -- checks (as in M01-M07) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M07) -----------------------------------------------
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

    def construct(self):
        self.intro()
        self.ch_feedback()
        self.ch_reach()
        self.ch_place()
        self.ch_lqr()
        self.ch_integral()
        self.ch_observer()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def pendulum(self, base, th=-0.35, l=1.9, color=WHITE, u_arrow=True):
        """Inverted pendulum on a pivot (sketch): rod at angle th from upright, ball, pivot arrow u."""
        tip = base + l * np.array([np.sin(-th), np.cos(th), 0])
        up = dashed(base, base + (l + 0.2) * UP, AX)
        rod = ok(Line(base, tip, color=color, stroke_width=7))
        ball = ok(Circle(radius=0.2, color=color, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1).move_to(tip))
        piv = ok(Dot(base, radius=0.1, color=color))
        g = VGroup(up, rod, ball, piv)
        arc = ok(Arc(radius=1.0, start_angle=PI / 2, angle=th, arc_center=base, color=KC, stroke_width=5))
        mid = PI / 2 + th / 2
        thl = MathTex(r"\theta", font_size=MS, color=KC).move_to(base + 1.0 * np.array([np.cos(mid), np.sin(mid), 0])
                                                                  + 0.38 * RIGHT + 0.1 * UP)
        g.add(arc, thl)
        if u_arrow:
            ua = ok(arrow2(base + 1.3 * LEFT, base + 0.2 * LEFT, UC, 6, 0.22))
            ul = MathTex("u", font_size=MS, color=UC).next_to(ua, UP, buff=0.12)
            g.add(ua, ul)
        return g

    def rocket(self, c, s=1.0):
        pts = [(-0.35, -1.3), (0.35, -1.3), (0.35, 1.0), (0.0, 1.7), (-0.35, 1.0)]
        body = Polygon(*[c + s * np.array([x, y, 0]) for x, y in pts], color=WHITE, stroke_width=5,
                       fill_color="#2a3f5f", fill_opacity=1)
        noz = Polygon(*[c + s * np.array([x, y, 0]) for x, y in [(-0.2, -1.3), (0.2, -1.3), (0.38, -1.75), (-0.02, -1.75)]],
                      color=KC, stroke_width=5, fill_color=KC, fill_opacity=0.3)
        g = VGroup(body, noz)
        ok(g)
        return g

    def two_copies(self, c):
        """u splits into two identical boxes S (FBS Fig. 7.3, right)."""
        b1 = block("S", 1.5, 0.95).move_to(c + np.array([1.4, 0.8, 0]))
        b2 = block("S", 1.5, 0.95).move_to(c + np.array([1.4, -0.8, 0]))
        sx = c[0] - 0.6
        g = VGroup(ok(Line(P3(c[0] - 2.4, c[1]), P3(sx, c[1]), color=UC, stroke_width=5)),
                   ok(Line(P3(sx, c[1] - 0.8), P3(sx, c[1] + 0.8), color=UC, stroke_width=5)),
                   ok(arrow2(P3(sx, c[1] + 0.8), b1.get_left(), UC, 5, 0.2)),
                   ok(arrow2(P3(sx, c[1] - 0.8), b2.get_left(), UC, 5, 0.2)),
                   ok(arrow2(b1.get_right(), b1.get_right() + 0.9 * RIGHT, WHITE, 5, 0.2)),
                   ok(arrow2(b2.get_right(), b2.get_right() + 0.9 * RIGHT, WHITE, 5, 0.2)),
                   b1, b2,
                   MathTex("u", font_size=MS, color=UC).move_to(P3(c[0] - 2.1, c[1] + 0.35)),
                   MathTex("x_1", font_size=MS).next_to(b1.get_right() + 0.9 * RIGHT, RIGHT, buff=0.1),
                   MathTex("x_2", font_size=MS).next_to(b2.get_right() + 0.9 * RIGHT, RIGHT, buff=0.1))
        return g

    def nyq(self, o, k):
        """Nyquist window: -1 point, circle of radius 1 around -1, axes."""
        ax = VGroup(ok(Line(o + 3.05 * k * LEFT, o + 0.75 * k * RIGHT, color=AX, stroke_width=4)),
                    ok(Line(o + 1.75 * k * DOWN, o + 0.6 * k * UP, color=AX, stroke_width=4)))
        m1 = o + k * LEFT
        circ = ok(Circle(radius=k, color=OC, stroke_width=6).move_to(m1))
        dot = Dot(m1, radius=0.12, color=BAD)
        lab = MathTex("-1", font_size=MS, color=BAD).move_to(m1 + np.array([-0.05, 0.42, 0]))
        return ax, circ, VGroup(dot, lab)

    def nyq_curve(self, Lw, o, k, color, box):
        pts = [o + k * np.array([z.real, z.imag, 0]) for z in Lw]
        pts = [q for q in pts if box[0] <= q[0] <= box[1] and box[2] <= q[1] <= box[3]]
        return polyline(pts, color, 7)

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 7 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        rc = P3(-3.3, 0.55)
        rk = self.rocket(rc, 1.0)
        flame = ok(arrow2(rc + np.array([0.18, -1.85, 0]), rc + np.array([0.45, -2.75, 0]), UC, 6, 0.22))
        cap1 = Text("rocket on its engine (sketch)", font_size=TS, color=GREY_B).move_to(P3(-3.3, -2.75))
        self.fitw(cap1, 6.0)
        pend = self.pendulum(P3(3.2, -1.2))
        cap2 = Text("model: inverted pendulum", font_size=TS, color=GREY_B).move_to(P3(3.2, -2.75))
        arr = ok(arrow2(P3(-1.2, 0.5), P3(0.9, 0.5), WHITE, 5, 0.22))
        txt = ("Welcome to Module seven, lesson three. Picture a rocket on its engine. The thrust pushes from below, "
               "and a swiveling nozzle keeps the body balanced upright. Feedback Systems calls these balance systems, "
               "and models them as an inverted pendulum.")
        with self.S(txt, cite="FBS §3.2, Example 3.2, p. 3-12, Fig. 3.6; §5.2, Example 5.4, p. 5-6, Fig. 5.4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(rk), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(flame), FadeIn(cap1), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(arr), FadeIn(pend), FadeIn(cap2), run_time=1.4)

        xs = MathTex(r"\mathbf x = \begin{bmatrix} \theta \\ \dot\theta \end{bmatrix}", font_size=MT, color=KC)
        xs.move_to(P3(0.0, 1.9))
        txt = ("Its state is the angle and how fast the angle changes. Today the controller sees both, and feeds all "
               "of them back.")
        with self.S(txt, cite="FBS §5.2, Example 5.4, p. 5-6") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(xs, shift=0.2 * DOWN), run_time=1.2)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is lesson three of the control module. Lesson two closed a loop around one measured output. "
               "Lesson four uses the full state for attitude control.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of m07 L2 ------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("First, a short look back. Make the loop gain large at low frequency and small at high frequency. "
               "The stability margin is the shortest distance from the curve to minus one. And a real PID filters its "
               "derivative, so high frequency sensor noise is amplified much less.")
        with self.S(txt, cite="FBS §12.3, p. 12-14; §10.3, pp. 10-15–10-16; §11.5, p. 11-19") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ test controllability and place poles", font_size=MS),
            Tex(r"2 $\,\cdot\,$ design an LQR and add integral action", font_size=MS),
            Tex(r"3 $\,\cdot\,$ build an observer and use separation", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Test whether the input reaches every state, and place the poles. "
               "Design an LQR, and add integral action. And build an observer, then use the separation principle.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Feed back the whole state", "Can the input reach it?", "Where to put the poles",
                        "LQR: pay for error and effort", "Integral action", "Observers and separation", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.3), 2.4)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.3)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: |L| and |S| of the L2 example loop
        m = mid(0)
        pl = Plot(m[0] - 1.7, m[0] + 1.7, m[1] - 1.1, m[1] + 1.1, -2.5, 1.3, -3.0, 3.0, logx=True, logy=True)
        w = np.logspace(-2.5, 1.3, 300)
        g = VGroup(pl.frame(), pl.hline(1.0), pl.curve(w, np.abs(L2loop(w)), KC, 5),
                   pl.curve(w, np.abs(1 / (1 + L2loop(w))), OC, 5))
        out.append(VGroup(g, cap(0, Text("loop shape", font_size=TS))))
        # 2: Nyquist curve with the circle of radius s_m around -1
        m = mid(1)
        k = 0.85
        o = m + np.array([0.75, 0.45, 0])
        wv = np.logspace(-0.45, 2, 600)
        pts = [o + k * np.array([v.real, v.imag, 0]) for v in L2loop(wv)]
        pts = [p for p in pts if p[1] > m[1] - 1.15]
        m1 = o + k * LEFT
        g = VGroup(ok(Line(o + 2.2 * LEFT, o + 0.6 * RIGHT, color=AX, stroke_width=4)),
                   ok(Line(o + 1.6 * DOWN, o + 0.5 * UP, color=AX, stroke_width=4)),
                   polyline(pts, KC, 5), ok(Circle(radius=k * SM2, color=OC, stroke_width=5).move_to(m1)),
                   Dot(m1, radius=0.09, color=BAD))
        out.append(VGroup(g, cap(1, Text("distance to −1", font_size=TS))))
        # 3: derivative gain, raw and filtered (kd = 0.5, tau_d = 0.05 as in L2)
        m = mid(2)
        pl = Plot(m[0] - 1.7, m[0] + 1.7, m[1] - 1.1, m[1] + 1.1, -1.0, 3.0, -1.5, 2.5, logx=True, logy=True)
        w = np.logspace(-1, 3, 300)
        raw = 0.5 * w
        keep = raw <= 10 ** 2.5
        g = VGroup(pl.frame(), pl.curve(w[keep], raw[keep], BAD, 5),
                   pl.curve(w, np.abs(0.5 * 1j * w / (0.05 * 1j * w + 1)), UC, 6))
        out.append(VGroup(g, cap(2, Text("filter the derivative", font_size=TS))))
        return out

    # ==================================================================
    # 1 · Feed back the whole state
    # ==================================================================
    def ch_feedback(self):
        hd = self.heading("1 · Feed back the whole state")
        pend = self.pendulum(P3(-3.4, -0.1), l=1.5)
        model = MathTex(r"\dot{\mathbf x} = A\mathbf x + B u", font_size=MT).move_to(P3(LX, -1.35))
        mats = MathTex(r"A = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix},\quad B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}",
                       font_size=MS).move_to(P3(LX, -2.45))
        txt = ("Here is the balance model. The state x holds the angle and its rate. The input u accelerates the pivot. "
               "Near upright, the model is linear, with two matrices, A and B.")
        with self.S(txt, cite="FBS §5.2, Example 5.4, p. 5-6, Eq. (5.5), linearized with c = 0") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(pend)], rt=1.2)
            self.at(t, T[3][0])
            self.play(Write(model), run_time=1.4)
            self.play(FadeIn(mats), run_time=1.0)

        sp = SPlane(P3(3.45, 0.2), 1.25, -2.2, 2.2, -2.1, 2.05)
        sax = sp.axes()
        lhp = sp.lhp()
        t1 = sp.tick(1.0, "+1", BAD)
        tm1 = sp.tick(-1.0, "-1", KC)
        p_un = xmark(sp.p(1.0), BAD)
        p_st = xmark(sp.p(-1.0), KC)
        txt = "Let's compute the eigenvalues of A. They are plus one and minus one. The pole at plus one is unstable. The rod falls."
        assert np.allclose(EIG_OL, [-1, 1])
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(sax), FadeIn(lhp), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(p_un, scale=0.5), FadeIn(p_st, scale=0.5), FadeIn(t1), FadeIn(tm1), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(p_un, color=BAD, scale_factor=1.6), run_time=1.2)

        law = MathTex(r"u = -K\mathbf x", font_size=MT, color=KC).move_to(P3(LX, -1.35))
        cl = MathTex(r"\dot{\mathbf x} = (A - BK)\,\mathbf x", font_size=MT, color=KC).move_to(P3(LX, -2.45))
        txt = ("Now feed back the whole state. u equals minus K times x. The closed loop is x dot equals A minus B times "
               "K, times x. Its eigenvalues are the new poles.")
        with self.S(txt, cite="FBS §7.2, p. 7-10, Eqs. (7.10)–(7.11); p. 7-11") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(model), FadeOut(mats), run_time=0.6)
            self.at(t, T[1][0])
            self.play(Write(law), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(cl), run_time=1.5)

        sign = VGroup(Text("FBS: u = −Kx", font_size=TS, color=GREY_B),
                      Text("some papers: u = +Kx", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        sign.move_to(P3(LX, 2.25))
        txt = "Watch the sign. Feedback Systems writes minus K x. Some papers write plus."
        with self.S(txt, cite="FBS §7.2, p. 7-10; Kashyap & Lessard, arXiv:2304.07576, §2, p. 2, Prop. 1") as t:
            self.play(FadeOut(pend), run_time=0.8)
            self.play(FadeIn(sign), run_time=0.9)

        q = Text("gains up: where does +1 go?", font_size=TS, color=KC).move_to(P3(LX, 0.9))
        with self.S("Before I show it. You slowly turn up the feedback. Where does the eigenvalue at plus one go?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        # pole path while the gains grow from 0 to the full design
        tr = [polyline([sp.p(e[i]) for e in _pe], KC, 4, 0.6) for i in range(2)]
        trk = ValueTracker(0.0)
        mk = [always_redraw(lambda i=i: xmark(sp.p(path_eigs(trk.get_value())[i]), BAD if np.real(path_eigs(trk.get_value())[i]) > 0 else KC))
              for i in range(2)]
        pth = Plot(-6.2, -1.0, -2.75, -0.75, 0, T1, -0.25, 1.2)
        fr = pth.frame(zero=0.0)
        ol = pth.curve(_t1, X_OL[:, 0], BAD, 6, clip=True)
        clc = pth.curve(_t1, X_CL[:, 0], KC, 7)
        lth = MathTex(r"\theta", font_size=MS, color=GREY_B).move_to(P3(-6.2 - 0.0, -0.4))
        ltt = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(-0.6, pth.Y(0.0) - 0.35))
        lol = Text("no feedback", font_size=TS, color=BAD).move_to(P3(-2.3, -0.55))
        lcl = Text("u = −Kx", font_size=TS, color=KC).move_to(P3(-2.6, pth.Y(0.0) + 0.45))
        txt = ("It slides left, crosses zero, and meets its partner. Then the two leave the axis as a pair. Once both sit "
               "in the left half plane, the rod stays up.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.remove(p_un, p_st)
            self.add(*mk)
            self.play(FadeOut(q), FadeOut(sign), FadeOut(law), FadeOut(cl), FadeIn(tr[0]), FadeIn(tr[1]), run_time=0.8)
            self.play(trk.animate.set_value(0.215), run_time=2.4, rate_func=linear)
            self.at(t, T[1][0])
            self.play(trk.animate.set_value(1.0), run_time=2.2, rate_func=linear)
            self.at(t, T[2][0])
            self.play(FadeIn(fr), FadeIn(lth), FadeIn(ltt), run_time=0.6)
            self.play(Create(ol), FadeIn(lol), run_time=1.2)
            self.play(Create(clc), FadeIn(lcl), run_time=1.2)
        for m in mk:
            m.clear_updaters()

        key = VGroup(Text("You choose K.", font_size=TX, color=WHITE),
                     Text("A − BK decides the motion.", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.12)
        self.fitw(key, LW)
        key.move_to(P3(LX, 1.7))
        with self.S("So state feedback moves the eigenvalues. You choose K, and the matrix A minus B times K decides the motion.",
                    cite="FBS §7.2, pp. 7-10–7-11", tone="key") as t:
            self.play(FadeIn(key), FadeOut(t1), FadeOut(tm1), run_time=1.0)

    # ==================================================================
    # 2 · Can the input reach it?
    # ==================================================================
    def ch_reach(self):
        hd = self.heading("2 · Can the input reach it?")
        tc = self.two_copies(P3(-2.2, 0.9))
        cap = Text("two identical systems, one input", font_size=TS, color=GREY_B).move_to(P3(-1.5, -0.85))
        txt = ("Can K move every eigenvalue? Picture two identical systems, driven by one input. The input pushes both "
               "the same way. You can never make them do different things.")
        with self.S(txt, cite="FBS §7.1, p. 7-6, Fig. 7.3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tc), FadeIn(cap), run_time=1.4)
            self.at(t, T[2][0])
            self.play(Indicate(VGroup(*tc[0:4]), color=UC, scale_factor=1.05), run_time=1.2)

        wc = MathTex(r"W_c = \begin{bmatrix} B & AB & \cdots & A^{n-1}B \end{bmatrix}", font_size=MT)
        rk = MathTex(r"\mathrm{rank}\,W_c = n \;\Leftrightarrow\; \text{controllable}", font_size=MS, color=GOOD)
        grp = VGroup(wc, rk).arrange(DOWN, buff=0.35).move_to(P3(0, 1.4))
        reach = Text("(FBS: reachability)", font_size=TS, color=GREY_B).next_to(rk, DOWN, buff=0.25)
        txt = ("Here is the test. Build the controllability matrix. Put B first, then A times B, then A squared times B, "
               "and so on. With one input, that is one column per state. When this matrix has full rank, the pair is controllable. Feedback Systems calls this "
               "reachability.")
        with self.S(txt, cite="FBS §7.1, p. 7-4, Eq. (7.3), Theorem 7.1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(wc)], keep=[hd], rt=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(rk), run_time=1.0)
            self.at(t, T[5][0])
            self.play(FadeIn(reach), run_time=0.8)

        ex = MathTex(r"\dot x_1 = x_1 + u,\quad \dot x_2 = x_2 + u", font_size=MS).move_to(P3(0, -1.05))
        wex = MathTex(r"W_c = \begin{bmatrix} 1 & 1 \\ 1 & 1 \end{bmatrix}", font_size=MS).move_to(P3(-1.6, -2.35))
        r1 = MathTex(r"\mathrm{rank} = 1 < 2", font_size=MS, color=BAD).move_to(P3(2.3, -2.35))
        assert np.linalg.matrix_rank(WC2) == 1
        txt = ("Let's test the simplest version. Two copies of x dot equals x plus u. The two columns come out equal. The "
               "rank is one, not two.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ex), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(wex), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(r1), run_time=0.9)

        sp = SPlane(P3(3.3, 0.4), 0.72, -4.8, 2.4, -1.6, 1.6)
        sax = sp.axes()
        lhp = sp.lhp()
        q = Text("can any K fix both?", font_size=TS, color=KC)
        self.fitw(q, LW)
        q.move_to(P3(LX, 1.6))
        one = sp.tick(1.0, "+1", BAD, up=True)
        pk = [xmark(sp.p(1.0) + 0.0 * UP, BAD), xmark(sp.p(1.0), BAD)]
        txt = "Time for a quick check. Both copies are unstable. Can any K make both stable?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(sax), FadeIn(lhp), FadeIn(q), FadeIn(one), FadeIn(pk[0]), FadeIn(pk[1])],
                      keep=[hd, wex, r1], rt=1.0)
            self.play(VGroup(wex, r1).animate.arrange(DOWN, buff=0.3).move_to(P3(LX - 0.3, -0.2)), run_time=0.9)
        self.wait(QPAUSE)

        klab = VGroup()
        movers = []
        for kk, ev in zip(K2S, MOV2):
            movers.append(xmark(sp.p(ev), KC))
        kts = [MathTex(rf"K = [\,{k[0, 0]:g},\ {k[0, 1]:g}\,]", font_size=MS, color=KC).move_to(P3(LX - 0.3, -1.95)) for k in K2S]
        stuck = Text("stays at +1", font_size=TS, color=BAD).move_to(sp.p(1.0) + np.array([0.75, -1.35, 0]))
        key = MathTex(r"\mathrm{rank}\,W_c = n:\ \text{poles of } A - BK \text{ anywhere}", font_size=MS, color=GOOD)
        self.fitw(key, CX1 - CX0 - 0.4)
        key.move_to(P3(0, -2.6))
        txt = ("No. Try any K you like. One pole moves, but the other stays at plus one. If an unreachable mode is "
               "unstable, no state feedback can fix it. With full rank, though, the poles of A minus B times K can go "
               "anywhere you like. Complex ones come in pairs.")
        with self.S(txt, cite="FBS §14.1, pp. 14-2–14-3, Eq. (14.1); §7.2, p. 7-15, Theorem 7.3", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(q), run_time=0.5)
            self.at(t, T[1][0])
            cur = pk[1]
            self.play(Transform(cur, movers[0]), FadeIn(kts[0]), run_time=1.3)
            self.play(Transform(cur, movers[1]), FadeOut(kts[0]), FadeIn(kts[1]), run_time=1.3)
            self.play(Transform(cur, movers[2]), FadeOut(kts[1]), FadeIn(kts[2]), run_time=1.3)
            self.at(t, T[2][0] + 0.3)
            self.play(FadeIn(stuck), Indicate(pk[0], color=BAD, scale_factor=1.6), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(key), run_time=1.0)

    # ==================================================================
    # 3 · Where to put the poles
    # ==================================================================
    def ch_place(self):
        hd = self.heading("3 · Where to put the poles")
        ack = MathTex(r"K = \begin{bmatrix} 0 & \cdots & 0 & 1 \end{bmatrix} W_c^{-1}\, \alpha_c(A)", font_size=MT, color=KC)
        ack.move_to(P3(0, 1.7))
        alp = MathTex(r"\alpha_c(s) = s^n + a_{n-1}s^{n-1} + \dots + a_0", font_size=MS).move_to(P3(0, 0.35))
        cap = Text("the polynomial you want", font_size=TS, color=GREY_B).next_to(alp, DOWN, buff=0.25)
        txt = ("With one input, the gain for your chosen poles is unique. Ackermann's formula computes it. Write the "
               "polynomial you want, evaluate it with the matrix A, and use the last row of the inverse controllability "
               "matrix.")
        with self.S(txt, cite="FBS §7.2, p. 7-15, Theorem 7.3, Eq. (7.21); Müllhaupt, arXiv:2311.05750, §3, p. 15, Theorem 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(ack), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(alp), FadeIn(cap), run_time=1.2)

        note = VGroup(Text("small n, learning: Ackermann", font_size=TS, color=WHITE),
                      Text("high order: better conditioned (place)", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.18)
        self.fitw(note, CX1 - CX0 - 0.6)
        note.move_to(P3(0, -1.9))
        txt = ("It is fine for small systems and for learning. For high order, Feedback Systems prefers a method "
               "with better numerical conditioning, such as place.")
        with self.S(txt, cite="FBS §7.2, p. 7-15") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(note[0]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(note[1]), run_time=0.9)

        pth = Plot(-5.6, 2.6, 0.75, 2.45, 0, T3, -0.1, 0.25)
        pu = Plot(-5.6, 2.6, -2.75, 0.15, 0, T3, -3.6, 0.7)
        frs = VGroup(pth.frame(zero=0.0), pu.frame(zero=0.0))
        lt = MathTex(r"\theta", font_size=MS, color=GREY_B).move_to(P3(-6.05, 1.6))
        lu = MathTex("u", font_size=MS, color=UC).move_to(P3(-6.05, -1.2))
        ltt = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(3.0, pu.Y(0.0) - 0.35))
        cs_t = pth.curve(_t3, XS[:, 0], WHITE, 6)
        cs_u = pu.curve(_t3, US, UC, 6)
        cf_t = pth.curve(_t3, XF[:, 0], BAD, 6)
        cf_u = pu.curve(_t3, UF, BAD, 6)
        q = VGroup(Text("poles 4× faster:", font_size=TS, color=KC), Text("command?", font_size=TS, color=KC)).arrange(DOWN, buff=0.12).move_to(P3(4.75, 1.9))
        self.fitw(q, 3.7)
        with self.S("Before I show it. You make the poles four times faster. What happens to the command?",
                    tone="question") as t:
            self.swap([FadeIn(frs), FadeIn(lt), FadeIn(lu), FadeIn(ltt), FadeIn(q)], keep=[hd], rt=1.0)
            self.play(Create(cs_t), Create(cs_u), run_time=1.6)
        self.wait(PAUSE)

        r1 = Text("4× sooner", font_size=TS, color=BAD).move_to(P3(4.6, 1.6))
        r2 = MathTex(rf"\text{{peak }} u:\ \times {PK_F / PK_S:.1f}", font_size=MS, color=BAD).move_to(P3(4.8, -1.55))
        txt = ("The angle settles four times sooner. But the peak command grows more than eight times. Large eigenvalues "
               "need large control signals.")
        with self.S(txt, cite="FBS §7.3, p. 7-22") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), Create(cf_t), run_time=1.4)
            self.play(FadeIn(r1), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(cf_u), run_time=1.4)
            self.play(FadeIn(r2), run_time=0.8)

        bx = VGroup(Text("FBS cart:", font_size=TS, color=GREY_B),
                    Text("fast poles: force", font_size=TS, color=BAD),
                    Text("≈ 3 × gravity", font_size=TS, color=BAD),
                    Text("slower poles: OK", font_size=TS, color=GOOD)).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        self.fitw(bx, 3.7)
        bx.move_to(P3(4.8, 1.45))
        txt = ("The book shows the same on a balance cart. The fast design needed a peak force almost three "
               "times gravity. Slower poles made it reasonable.")
        with self.S(txt, cite="FBS §7.3, Example 7.7, pp. 7-23–7-24, Fig. 7.11") as t:
            self.play(FadeOut(r1), FadeIn(bx), run_time=1.0)

        key = Text("Poles say where, not how much effort.", font_size=TX, color=WHITE)
        self.fitw(key, CX1 - CX0 - 0.4)
        key.move_to(P3(0, -2.7))
        with self.S("Pole placement tells you where the poles go. It does not tell you what that costs.",
                    cite="FBS §7.3, pp. 7-22–7-24", tone="key") as t:
            self.swap([FadeIn(key)], keep=[hd, frs, lt, lu, ltt, cs_t, cs_u, cf_t, cf_u, r2, bx], rt=0.8)
            self.play(key.animate.move_to(P3(-1.9, 1.6)), FadeOut(cs_t), FadeOut(cf_t), FadeOut(frs[0]), FadeOut(lt),
                      run_time=1.0)

    # ==================================================================
    # 4 · LQR
    # ==================================================================
    def ch_lqr(self):
        hd = self.heading("4 · LQR: pay for error and effort")
        J = MathTex(r"J = \int_0^\infty \big(", r"\mathbf x^T Q\, \mathbf x", r" + ", r"u^T R\, u", r"\big)\, dt",
                    font_size=MT).move_to(P3(0, 1.75))
        J[1].set_color(WHITE)
        J[3].set_color(UC)
        le = Text("state error", font_size=TS, color=WHITE).move_to(P3(J[1].get_center()[0], J.get_bottom()[1] - 0.35))
        lu = Text("effort", font_size=TS, color=UC).move_to(P3(J[3].get_center()[0], J.get_bottom()[1] - 0.35))
        txt = ("So ask a different question. What does a good motion cost? LQR adds up two penalties over time. x "
               "transpose Q x punishes state errors. u transpose R u punishes control effort.")
        with self.S(txt, cite="FBS §7.5, p. 7-28, Eq. (7.29)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=1.0)
            self.at(t, T[2][0])
            self.play(Write(J), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(le), Indicate(J[1], color=WHITE), run_time=1.1)
            self.at(t, T[4][0])
            self.play(FadeIn(lu), Indicate(J[3], color=UC), run_time=1.1)

        kp = MathTex(r"u = -K\mathbf x,\qquad K = R^{-1}B^T P", font_size=MT, color=GOOD).move_to(P3(0, -0.3))
        care = MathTex(r"A^TP + PA - PBR^{-1}B^TP + Q = 0", font_size=MT).move_to(P3(0, -1.5))
        stab = Text("reachable, Q > 0: one stabilizing P > 0", font_size=TS, color=GREY_B).move_to(P3(0, -2.55))
        txt = ("The best law is again u equals minus K x. The gain is R inverse, times B transpose, times P. And P solves the "
               "algebraic Riccati equation. For a reachable system with Q positive definite, there is one positive definite solution that makes the "
               "loop stable.")
        with self.S(txt, cite="FBS §7.5, pp. 7-28–7-29, Eqs. (7.30), (7.33)") as t:
            T = self.sent_times(t, txt)
            self.play(Write(kp), run_time=1.4)
            self.at(t, T[2][0])
            self.play(Write(care), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(stab), run_time=0.9)

        px = Plot(-5.6, 1.4, 0.6, 2.45, 0, T4, -0.2, 1.05)
        pu = Plot(-5.6, 1.4, -2.75, 0.0, 0, T4, -10.5, 2.4)
        frs = VGroup(px.frame(zero=0.0), pu.frame(zero=0.0))
        lx = MathTex("x", font_size=MS, color=GREY_B).move_to(P3(-6.05, 1.5))
        lu_ = MathTex("u", font_size=MS, color=UC).move_to(P3(-6.05, -1.4))
        ltt = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(1.8, pu.Y(0.0) - 0.35))
        cols = {0.01: BAD, 0.1: KC, 1.0: WHITE, 10.0: OC}
        cx = {r: px.curve(_t4, LQ[r][1][:, 0], cols[r], 6) for r in RS}
        cu = {r: pu.curve(_t4, LQ[r][2], cols[r], 6) for r in RS}
        title = MathTex(r"\ddot x = u,\ \ x(0) = 1", font_size=MS, color=GREY_B).move_to(P3(4.2, 2.2))
        labs = VGroup(*[MathTex(rf"R = {r:g}", font_size=MS, color=cols[r]) for r in RS]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        labs.move_to(P3(4.2, -0.4))
        txt = "Let's see the trade off on a double integrator, x double dot equals u. Here R equals one."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(frs), FadeIn(lx), FadeIn(lu_), FadeIn(ltt), FadeIn(title)], keep=[hd], rt=1.0)
            self.play(Create(cx[1.0]), Create(cu[1.0]), FadeIn(labs[2]), run_time=1.6)

        q = MathTex(r"R \to R/10\ ?", font_size=MT, color=KC).move_to(P3(4.2, 1.2))
        with self.S("Before I show it. You make R ten times smaller. Faster or slower?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        txt = ("Faster. Now effort is cheaper, so the controller uses more of it. Each smaller R gives a faster motion and "
               "a bigger command.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(q), Create(cx[0.1]), Create(cu[0.1]), FadeIn(labs[1]), run_time=1.4)
            self.at(t, T[2][0])
            self.play(Create(cx[0.01]), Create(cu[0.01]), FadeIn(labs[0]), run_time=1.2)
            self.play(Create(cx[10.0]), Create(cu[10.0]), FadeIn(labs[3]), run_time=1.2)

        bry = VGroup(MathTex(r"Q_{ii} = \frac{1}{x_{i,\max}^2},\qquad R_{jj} = \frac{1}{u_{j,\max}^2}", font_size=MT),
                     Text("then adjust: speed, damping, effort", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.4)
        bry.move_to(P3(0, 0.3))
        txt = ("How do you pick Q and R? Start with Bryson's rule. Use one over the largest acceptable value, squared. "
               "Then adjust the weights for speed, damping and effort.")
        with self.S(txt, cite="FBS Exercise 7.16, p. 7-36") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bry[0])], keep=[hd], rt=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(bry[1]), run_time=0.9)

        o, k = P3(3.3, 1.35), 1.35
        nbox = (RBOX[0] - 0.1, CX1, CY0, CY1)
        ax, circ, m1 = self.nyq(o, k)
        cLQ = self.nyq_curve(L_LQ, o, k, GOOD, nbox)
        cap = MathTex(r"L = K(sI - A)^{-1}B", font_size=MS, color=GOOD).move_to(P3(-3.3, 2.2))
        marg = VGroup(MathTex(r"GM:\ \tfrac{1}{2} \ldots \infty", font_size=MS, color=GOOD),
                      MathTex(r"PM \ge 60^\circ", font_size=MS, color=GOOD)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        marg.move_to(P3(-3.3, 0.6))
        txt = ("And here is a bonus. With one input and the full state, the LQR loop never enters the circle of radius one "
               "around minus one. So the gain margin runs from one half to infinity, and the phase margin is at least "
               "sixty degrees.")
        with self.S(txt, cite="Kashyap & Lessard, arXiv:2304.07576, §2, p. 2, Eq. (2); FBS §13.4, p. 13-23") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(m1), FadeIn(cap)], keep=[hd], rt=1.0)
            self.play(Create(cLQ), run_time=1.6)
            self.at(t, T[1][0] + 1.5)
            self.play(Create(circ), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(marg[0]), run_time=0.8)
            self.play(FadeIn(marg[1]), run_time=0.8)

        cPP = self.nyq_curve(L_PP, o, k, BAD, nbox)
        pp = VGroup(Text("slow pole placement:", font_size=TS, color=BAD),
                    MathTex(rf"PM \approx {PM_PP:.0f}^\circ", font_size=MS, color=BAD)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        pp.move_to(P3(-3.3, -1.6))
        txt = ("Pole placement gives no such promise. Let's check our slow design from chapter three. Its curve cuts into "
               "the circle, and its phase margin is only about forty two degrees.")
        assert f"{PM_PP:.0f}" == "42"
        with self.S(txt, cite="FBS §14.5, pp. 14-20–14-21; margins computed") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Create(cPP), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(pp), run_time=0.9)

        key = Text("LQR: you choose the trade-off, margins come with it.", font_size=TX, color=WHITE)
        self.fitw(key, CX1 - CX0 - 0.4)
        key.move_to(P3(0, -2.75))
        txt = "So with LQR you choose the trade off between error and effort. With one input, these margins come with it."
        with self.S(txt, cite="FBS §7.5, p. 7-28; Kashyap & Lessard, §2, p. 2", tone="key") as t:
            self.play(FadeOut(pp), FadeIn(key), run_time=1.0)

    # ==================================================================
    # 5 · Integral action
    # ==================================================================
    def ch_integral(self):
        hd = self.heading("5 · Integral action")
        pl = Plot(-5.6, 2.6, -2.75, 0.75, 0, T5, -0.15, 1.15)
        fr = pl.frame(zero=0.0)
        ly = MathTex("y", font_size=MS, color=GREY_B).move_to(P3(-6.05, 0.1))
        ltt = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(3.05, pl.Y(0.0) - 0.35))
        ref = pl.hline(0.0, AX)
        push = dashed(pl.p(T_D, -0.15), pl.p(T_D, 1.15), UC)
        pl_ = Text("push d starts", font_size=TS, color=UC).next_to(pl.p(T_D, 1.15), UP, buff=0.12)
        cn1 = pl.curve(_t5, XN1[:, 0], BAD, 6)
        ci1 = pl.curve(_t5, XI1[:, 0], GOOD, 7)
        cn2 = pl.curve(_t5, XN2[:, 0], BAD, 5)
        ci2 = pl.curve(_t5, XI2[:, 0], GOOD, 5)
        ln = Text("push d", font_size=TS, color=BAD).move_to(pl.p(14.0, XN1[-1, 0]) + 0.42 * UP)
        ln2 = Text("push 2d", font_size=TS, color=BAD).move_to(pl.p(14.0, XN2[-1, 0]) + 0.42 * UP)
        leg = Text("red: state feedback, no z", font_size=TS, color=BAD)
        leg.move_to(P3(-0.6, 1.35))
        assert leg.get_right()[0] < 2.7
        txt = ("State feedback hits the target only through an exact model. Now push the double integrator with a constant "
               "force. The output settles away from zero.")
        with self.S(txt, cite="FBS §7.4, p. 7-24; p. 7-26, Fig. 7.12") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fr), FadeIn(ly), FadeIn(ltt), FadeIn(ref)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(push), FadeIn(pl_), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(cn1), FadeIn(ln), FadeIn(leg), run_time=1.8)

        eqs = VGroup(MathTex(r"\dot z = y - r", font_size=MT, color=GOOD),
                     MathTex(r"u = -K_x\mathbf x - K_i z", font_size=MT, color=GOOD)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        eqs.move_to(P3(4.65, 1.6))
        self.fitw(eqs, 3.6)
        txt = ("Here is the fix. Add an integrator state z. Its rate is the tracking error, the output minus the reference. Design the LQR on x and z "
               "together. The control then feeds back z as well.")
        with self.S(txt, cite="FBS §7.4, p. 7-25, Eqs. (7.26)–(7.27)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eqs[0]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(eqs[1]), run_time=1.0)
            self.play(Create(ci1), run_time=1.6)

        why = MathTex(r"\dot z = 0 \;\Rightarrow\; y = r", font_size=MT, color=WHITE).move_to(P3(4.65, -0.6))
        txt = ("Why does it work? In any stable steady state, z stops changing. So its rate, the output minus the reference, is zero. The "
               "output sits exactly on the reference.")
        with self.S(txt, cite="FBS §7.4, p. 7-25", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.at(t, T[1][0])
            self.play(FadeIn(why), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(ci1, color=GOOD, scale_factor=1.02), run_time=1.2)

        q = MathTex(r"d \to 2d\ ?", font_size=MT, color=KC).move_to(P3(4.65, -1.75))
        self.fitw(q, 3.6)
        with self.S("Time for a quick check. The push doubles. What happens to the final error?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(QPAUSE)

        ans = VGroup(MathTex(rf"\text{{no }} z:\ {XN1[-1, 0]:.1f} \to {XN2[-1, 0]:.1f}", font_size=MS, color=BAD),
                     MathTex(r"\text{with } z:\ 0 \to 0", font_size=MS, color=GOOD)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fitw(ans, 3.5)
        ans.move_to(P3(4.8, -1.9))
        txt = ("Without the integrator, it doubles, from zero point five to one. With it, the error still goes to zero. "
               "That holds for any constant disturbance.")
        assert f"{XN1[-1, 0]:.1f}" == "0.5" and f"{XN2[-1, 0]:.1f}" == "1.0"
        with self.S(txt, cite="FBS §7.4, p. 7-26", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(q), Create(cn2), FadeIn(ln2), run_time=1.4)
            self.play(FadeIn(ans[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(ci2), FadeIn(ans[1]), run_time=1.4)

    # ==================================================================
    # 6 · Observers and separation
    # ==================================================================
    def ch_observer(self):
        hd = self.heading("6 · Observers and separation")
        meas = MathTex(r"y = C\mathbf x = \text{position only}", font_size=MS, color=GREY_B).move_to(P3(0, 2.2))
        obs = MathTex(r"\dot{\hat{\mathbf x}} = ", r"A\hat{\mathbf x} + Bu", r" + ", r"L\,(y - C\hat{\mathbf x})", font_size=MT)
        obs.move_to(P3(0, 1.05))
        obs[3].set_color(OC)
        l1 = Text("model copy", font_size=TS, color=WHITE).next_to(obs[1], DOWN, buff=0.3)
        l2 = Text("correction", font_size=TS, color=OC).next_to(obs[3], DOWN, buff=0.3)
        l1.align_to(obs[1], RIGHT)
        l2.align_to(obs[3], LEFT).shift(0.3 * RIGHT)
        txt = ("Usually you measure only y equals C x. On our double integrator, say you measure the position only. An "
               "observer runs a copy of the model, and corrects it with the output error, through a gain L.")
        with self.S(txt, cite="FBS §8.2, p. 8-7, Eq. (8.8)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(meas)], rt=1.0)
            self.at(t, T[2][0])
            self.play(Write(obs[0:2]), FadeIn(l1), run_time=1.4)
            self.play(Write(obs[2:]), FadeIn(l2), run_time=1.4)

        err = MathTex(r"\dot{\mathbf e} = (A - LC)\,\mathbf e", font_size=MT, color=OC).move_to(P3(-3.3, -1.05))
        dual = MathTex(r"\lambda(A - LC) = \lambda(A^T - C^TL^T)", font_size=MS, color=WHITE).move_to(P3(3.3, -1.05))
        self.fitw(dual, RW - 0.1)
        obsv = Text("needs (A, C) observable", font_size=TS, color=GREY_B).move_to(P3(3.3, -2.15))
        txt = ("The error e obeys e dot equals A minus L times C, times e. Choosing L is pole placement again, on A "
               "transpose and C transpose. That is duality. It needs the pair A, C to be observable.")
        with self.S(txt, cite="FBS §8.2, pp. 8-7–8-8, Eq. (8.9), Theorem 8.2") as t:
            T = self.sent_times(t, txt)
            self.play(Write(err), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Write(dual), run_time=1.4)
            self.at(t, T[3][0])
            self.play(FadeIn(obsv), run_time=0.9)

        pv = Plot(-5.6, 3.6, -2.6, 1.9, 0, T6, -0.75, 1.1)
        fr = pv.frame(zero=0.0)
        lv = Text("velocity", font_size=TS, color=GREY_B).move_to(P3(-4.6, 2.35))
        ltt = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(4.05, pv.Y(0.0) - 0.35))
        cv = pv.curve(_t6, X6[:, 1], WHITE, 6)
        ce = pv.curve(_t6, X6[:, 3], OC, 6)
        lt_ = Text("true", font_size=TS, color=WHITE).move_to(P3(5.2, 1.3))
        le_ = Text("estimate", font_size=TS, color=OC).move_to(P3(5.2, 0.6))
        txt = "Let's watch it. The estimate starts with the wrong velocity, and locks on within a few seconds."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), FadeIn(lv), FadeIn(ltt)], keep=[hd], rt=1.0)
            self.play(Create(cv), FadeIn(lt_), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Create(ce), FadeIn(le_), run_time=2.0)

        blk = MathTex(r"\frac{d}{dt}\begin{bmatrix} \mathbf x \\ \mathbf e \end{bmatrix} = "
                      r"\begin{bmatrix} A - BK & BK \\ 0 & A - LC \end{bmatrix}"
                      r"\begin{bmatrix} \mathbf x \\ \mathbf e \end{bmatrix}", font_size=MS)
        self.fitw(blk, CX1 - CX0 - 0.4)
        blk.move_to(P3(0, 1.95))
        ul = MathTex(r"u = -K\hat{\mathbf x}", font_size=MS, color=KC).move_to(P3(LX, -0.6))
        sp = SPlane(P3(4.6, -0.75), 0.6, -3.0, 1.2, -2.6, 2.6)
        sax = sp.axes(labels=False)
        pcs = VGroup(*[xmark(sp.p(z), KC) for z in P_CTRL])
        pos = VGroup(*[xmark(sp.p(z), OC) for z in P_OBS])
        lk = Text("A − BK", font_size=TS, color=KC).move_to(sp.p(P_CTRL[0]) + np.array([1.55, 0.3, 0]))
        _pu = [z for z in P_OBS if z.imag > 0][0]
        ll = Text("A − LC", font_size=TS, color=OC).next_to(sp.p(_pu), LEFT, buff=0.38)
        sep = Text("design K and L separately", font_size=TS, color=WHITE).move_to(P3(LX, -1.7))
        txt = ("Now feed back the estimate. Write the loop in x and e. It is block triangular. So its poles are the "
               "controller poles together with the observer poles. You design K and L separately. This is the separation "
               "principle.")
        with self.S(txt, cite="FBS §8.3, pp. 8-12–8-13, Eq. (8.18), Theorem 8.3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ul), FadeIn(sax)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(blk), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(pcs), FadeIn(lk), run_time=0.9)
            self.play(FadeIn(pos), FadeIn(ll), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(sep), run_time=0.9)

        q = Text("margins still safe?", font_size=TS, color=KC).move_to(P3(LX, -2.6))
        self.fitw(q, LW)
        with self.S("Time for a quick check. Separation holds. Are the LQR margins safe, too?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(QPAUSE)

        o, k = P3(3.3, 1.35), 1.35
        nbox = (RBOX[0] - 0.1, CX1, CY0, CY1)
        ax, circ, m1 = self.nyq(o, k)
        cLQ = self.nyq_curve(L_LQ, o, k, GOOD, nbox)
        cOB = self.nyq_curve(L_OBS, o, k, OC, nbox)
        res = VGroup(MathTex(rf"\text{{full state: }} PM \approx {PM_LQ:.0f}^\circ", font_size=MS, color=GOOD),
                     MathTex(rf"\text{{observer: }} PM \approx {PM_OB:.0f}^\circ", font_size=MS, color=OC)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(res, LW - 0.2)
        res.move_to(P3(-3.3, 0.9))
        txt = ("No. Let's compute it. With the observer, the phase margin drops from about sixty six to about forty one "
               "degrees, and the curve enters the circle. Separation gives nominal stability, not robustness.")
        assert f"{PM_LQ:.0f}" == "66" and f"{PM_OB:.0f}" == "41"
        with self.S(txt, cite="Kashyap & Lessard, arXiv:2304.07576, §2, p. 3 (citing Doyle 1978); FBS §8.3, p. 8-13") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(circ), FadeIn(m1), FadeIn(cLQ)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(res[0]), run_time=0.8)
            self.play(Create(cOB), FadeIn(res[1]), run_time=1.6)

        key = VGroup(Text("LQR + Kalman filter = LQG.", font_size=TS, color=WHITE),
                     Text("Check margins at plant input.", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        self.fitw(key, LW)
        key.move_to(P3(-3.3, -1.6))
        txt = ("The Kalman filter of Module five has this same structure, with its gain from an optimization. LQR plus a "
               "Kalman filter is called LQG. It has no guaranteed margins, so check them at the plant input.")
        with self.S(txt, cite="FBS §13.4, p. 13-23; Kashyap & Lessard, §2, p. 3 (Doyle 1978)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(key[0]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(key[1]), run_time=0.9)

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
            return np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.2)
            return mob.move_to([x0 + cw / 2, y0 + 0.35, 0])
        # 1: pole path
        c = mid(0)
        sp = SPlane(c + np.array([0.3, 0.0, 0]), 0.62, -2.3, 1.7, -1.3, 1.3)
        g = VGroup(sp.axes(labels=False), polyline([sp.p(e[0]) for e in _pe], KC, 4), polyline([sp.p(e[1]) for e in _pe], KC, 4),
                   xmark(sp.p(1.0), BAD, 0.11, 6), *[xmark(sp.p(z), KC, 0.11, 6) for z in P_PATH])
        out.append(VGroup(g, cap(0, MathTex(r"\lambda(A - BK)", font_size=MS))))
        # 2: stuck pole
        c = mid(1)
        sp = SPlane(c + np.array([0.9, 0.0, 0]), 0.42, -4.6, 1.8, -1.3, 1.3)
        g = VGroup(sp.axes(labels=False), xmark(sp.p(1.0), BAD, 0.12, 6), *[xmark(sp.p(v), KC, 0.1, 5) for v in MOV2])
        out.append(VGroup(g, cap(1, MathTex(r"\mathrm{rank}\,W_c < n:\ \text{stuck}", font_size=MS))))
        # 3: effort of fast poles
        c = mid(2)
        pu = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.9, c[1] + 0.7, 0, T3, -3.6, 0.7)
        g = VGroup(pu.frame(zero=0.0), pu.curve(_t3, US, UC, 5), pu.curve(_t3, UF, BAD, 5))
        out.append(VGroup(g, cap(2, Text("fast poles, big u", font_size=TS))))
        # 4: LQR Nyquist outside the circle
        c = mid(3)
        o, k = c + np.array([0.75, 0.55, 0]), 0.55
        box = (c[0] - 1.8, c[0] + 1.8, c[1] - 1.0, c[1] + 0.95)
        g = VGroup(ok(Circle(radius=k, color=OC, stroke_width=5).move_to(o + k * LEFT)),
                   self.nyq_curve(L_LQ, o, k, GOOD, box), Dot(o + k * LEFT, radius=0.08, color=BAD))
        g[1].set_stroke(width=5)
        out.append(VGroup(g, cap(3, Text("LQR: PM ≥ 60°", font_size=TS))))
        # 5: integral action
        c = mid(4)
        pl = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, 0, T5, -0.15, 1.15)
        g = VGroup(pl.frame(zero=0.0), pl.curve(_t5, XN1[:, 0], BAD, 5), pl.curve(_t5, XI1[:, 0], GOOD, 5))
        out.append(VGroup(g, cap(4, Text("integrator: y = r", font_size=TS))))
        # 6: separation
        c = mid(5)
        sp = SPlane(c + np.array([0.9, 0.0, 0]), 0.36, -3.0, 0.8, -2.5, 2.5)
        g = VGroup(sp.axes(labels=False), *[xmark(sp.p(z), KC, 0.11, 6) for z in P_CTRL],
                   *[xmark(sp.p(z), OC, 0.11, 6) for z in P_OBS])
        out.append(VGroup(g, cap(5, Text("poles: K and L", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Feeding back the whole state moves the poles of A minus B times K. It moves only the modes the input "
               "reaches. Fast poles cost large commands. LQR trades error against effort, and with one input it keeps "
               "a phase margin of at least sixty degrees. An integrator removes constant errors. And an observer adds its own "
               "poles, so check the margins again.")
        with self.S(txt, cite="FBS §7.1–7.5, §8.2–8.3, §13.4; §14.1; Kashyap & Lessard §2", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=KC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=KC),
                     Text("ctrb, place, LQR, LQI, observer  ·  gnclab check m07.L3", font_size=TX, color=GREY_B),
                     Text("on paper: D5, the scalar LQR", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Build the controllability test, the placement of the poles, the LQR, "
                    "integral action and the observer, and run the lesson check. Then derive D five on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
