"""m06.L5 - Unscented Kalman filter (animated lecture).

Built on the approved M01 lectures and the earlier M06 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses (asserted below):
  three sigma points of x ~ N(1, 0.45^2) pushed through y = x^2 against 20 000 samples; five scaled sigma points
  of a 2-D Gaussian and their weights while alpha shrinks; the range/bearing "banana" of lesson 1 (same samples)
  with the unscented mean, ellipse and average NEES; a linear map; one UKF update of a target position with a
  range/bearing measurement; two bearings near +-180 deg; a two-peak density; the average of two unit quaternions;
- after every animation a layout check reports content outside the grid, text below the phone minimum sizes and
  lines thinner than 4.

Examiner rule (gnclab/content/m06.py, lesson m06 L5): the lecture never shows or speaks the unscented variance of
a quadratic or which parameters make it exact (derivation D8, drill g_ut_scalar_var: it says only "exact only for
some parameter choices, find out which in D8", as the lesson does; the scene code checks that statement without
showing it). It never shows the three formulas of the transform (mean, P_yy, P_xy: the lesson's "write the three
formulas yourself"); it says only that all three are weighted sums over the points, as the lesson does. It works
no weight set [lambda, Wm0, Wc0, Wi] that a drill draw can produce (drill g_ut_weights: alpha in {1, 0.5,
0.8}, kappa in {0, 1, 2, 3 - n}; the weights depend only on alpha^2 (n + kappa)): chapter 1 uses alpha = 1,
kappa = 1.5 (alpha^2 (n + kappa) = 2.5, asserted to be outside every draw), chapter 2 shows numbers only for
alpha = 0.3; while alpha shrinks, only bars without numbers move. It does not answer the
notebook's "See it" question (which filter is overconfident at the start) and shows no EKF/UKF NEES run of the
notebook. It does not say how the grader checks anything.

Course conventions (lesson m06 L5): n states, parameters alpha, beta, kappa, lambda = alpha^2 (n + kappa) - n,
L L^T = (n + lambda) P with the lower Cholesky factor, points X0 = x_bar, Xi = x_bar + L[:, i],
X(n+i) = x_bar - L[:, i]; weights Wm0 = lambda/(n + lambda), Wc0 = Wm0 + 1 - alpha^2 + beta,
Wi = 1/(2(n + lambda)); update S = Pzz + R, K = Pxz S^-1, x+ = x- + K(z - z_hat), P+ = P- - K S K^T.
Every cited narration block is listed in L5_ukf.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.stats import chi2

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
TRUE_C = WHITE                    # the real (nonlinear) functions, truth, samples
EC = YELLOW                       # the sigma points, the unscented mean and ellipse, highlights
NC = GREY_B                       # axes, captions
BC = "#58c4dd"                    # the linearisation (tangent, EKF ellipse) and the prior covariance
BAD = RED                         # wrong: raw angle average, overconfident, negative weight
OKC = GREEN                       # right: wrapped average, the chi-square band

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)


# ----------------------------------------------------------------------------
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
def sigma_points(xm, P, a, b, k):
    """The lesson's scaled sigma points and weights (Vedvik & Karlgaard Eqs. 4, 7; lower Cholesky, lesson order)."""
    xm = np.atleast_1d(np.asarray(xm, float))
    n = len(xm)
    lam = a ** 2 * (n + k) - n
    Lc = np.linalg.cholesky((n + lam) * np.atleast_2d(P))
    X = np.vstack([xm] + [xm + Lc[:, i] for i in range(n)] + [xm - Lc[:, i] for i in range(n)])
    wm = np.full(2 * n + 1, 1.0 / (2 * (n + lam)))
    wc = wm.copy()
    wm[0] = lam / (n + lam)
    wc[0] = lam / (n + lam) + 1 - a ** 2 + b
    return X, wm, wc, lam, Lc


def ut(f, xm, P, a, b, k):
    """Unscented transform (used inside this file only; the lecture never writes these sums down)."""
    X, wm, wc, lam, _ = sigma_points(xm, P, a, b, k)
    Y = np.array([np.atleast_1d(f(x)) for x in X])
    ym = wm @ Y
    dY, dX = Y - ym, X - wm @ X
    Pyy = np.einsum("k,ki,kj->ij", wc, dY, dY)
    Pxy = np.einsum("k,ki,kj->ij", wc, dX, dY)
    return X, Y, ym, Pyy, Pxy


def table1(n):
    """First column of Vedvik & Karlgaard Table 1 ("UKF1"): alpha = sqrt(3/L), beta = 3/L - 1, kappa = 0."""
    return np.sqrt(3.0 / n), 3.0 / n - 1.0, 0.0


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


# intro recap (M06 L4): nothing numeric

# chapter 1: x ~ N(1, 0.45^2), y = x^2; three points with alpha = 1, kappa = 1.5 (n = 1, beta = 2)
MU1, SIG1 = 1.0, 0.45
A1, B1, K1 = 1.0, 2.0, 1.5
X1, WM1, WC1, LAM1, _ = sigma_points([MU1], [[SIG1 ** 2]], A1, B1, K1)
X1 = X1[:, 0]
Y1 = X1 ** 2
UT1 = float(WM1 @ Y1)
EKF1 = MU1 ** 2                                                    # the tangent (EKF) mean: h at the mean
_rng1 = np.random.default_rng(11)
XS1 = MU1 + SIG1 * _rng1.standard_normal(20000)
MC1 = float((XS1 ** 2).mean())
assert abs(LAM1 - 1.5) < 1e-12 and abs(np.sqrt(1 + LAM1) - np.sqrt(2.5)) < 1e-12        # sqrt(n + lambda) = sqrt 2.5
assert f"{np.sqrt(1 + LAM1):.2f}" == "1.58" and f"{np.sqrt(1 + LAM1):.1f}" == "1.6"      # "about one point six sigma"
assert np.allclose(WM1, [0.6, 0.2, 0.2])                                                  # "zero point six", "zero point two"
# the weights depend only on c = alpha^2 (n + kappa); c = 2.5 is not alpha^2 (n + kappa) for any of the
# drill's draws (alpha in {1, 0.5, 0.8}, kappa in {0, 1, 2, 3 - n}, n = 1..6), so no drill answer is shown
assert all(abs(_a ** 2 * (_n + _k) - 2.5) > 1e-9 for _a in (1.0, 0.5, 0.8) for _n in range(1, 7)
           for _k in (0, 1, 2, 3 - _n))
assert f"{UT1:.2f}" == "1.20" and f"{MC1:.2f}" == "1.20" and f"{EKF1:.2f}" == "1.00"
assert abs(UT1 - (MU1 ** 2 + SIG1 ** 2)) < 1e-12                                         # exact for the quadratic
assert abs((UT1 - EKF1) - SIG1 ** 2) < 1e-12 and f"{SIG1 ** 2:.4f}" == "0.2025"          # missing part = tr(MP)
X1_LBL = [f"{v:.2f}" for v in X1]
assert X1_LBL == ["1.00", "1.71", "0.29"]

# chapter 2: a 2-D Gaussian; first setting of Table 1 (n = 2), then alpha shrinks to 0.3 (kappa = 0)
P2 = np.array([[1.6, 0.7], [0.7, 0.9]])
M2 = np.zeros(2)
A2, B2, K2 = table1(2)
A2_END = 0.3
X2, WM2, WC2, LAM2, L2 = sigma_points(M2, P2, A2, B2, K2)
assert abs(np.sqrt(2 + LAM2) - np.sqrt(3)) < 1e-12 and abs(WM2[0] - 1 / 3) < 1e-12        # Table 1, L = 2
X2E, WM2E, WC2E, LAM2E, L2E = sigma_points(M2, P2, A2_END, 2.0, 0.0)
assert LAM2E < 0 and f"{WM2E[0]:.1f}" == "-10.1" and f"{WM2E[1]:.2f}" == "2.78"          # "about minus ten"
assert f"{np.sqrt(2 + LAM2E):.2f}" == "0.42"
for _a in np.linspace(A2, A2_END, 25):                                                   # Luo Eq. (5): any alpha
    _X, _wm, _, _, _ = sigma_points(M2, P2, _a, 2.0, 0.0)
    assert abs(_wm.sum() - 1) < 1e-12 and np.allclose(_wm @ _X, M2)
    assert np.allclose(np.einsum("k,ki,kj->ij", _wm, _X - M2, _X - M2), P2)
assert all(np.allclose(L2 @ L2.T, (2 + LAM2) * P2) for _ in [0]) and abs(L2[0, 1]) < 1e-15   # lower triangular
# Table 1, second column: alpha = 1e-3, beta = 2, kappa = 0 gives w0 = 1 - 1e6 (any L)
for _n in (1, 2, 4):
    _, _w, _, _, _ = sigma_points(np.zeros(_n), np.eye(_n), 1e-3, 2.0, 0.0)
    assert abs(_w[0] - (1 - 1e6)) < 1e-3

# chapter 3: the banana of lesson 1 (same samples), unscented transform with the first setting of Table 1
R5, SR5, SDEG5, N5 = 1000.0, 5.0, 15.0, 300
ST5 = np.radians(SDEG5)
_rng5 = np.random.default_rng(1)
_th = ST5 * _rng5.standard_normal(N5)
_rr = R5 + SR5 * _rng5.standard_normal(N5)
PTS5 = np.c_[_rr * np.cos(_th), _rr * np.sin(_th)]
P5 = np.diag([SR5 ** 2, ST5 ** 2])


def conv(x):
    return np.array([x[0] * np.cos(x[1]), x[0] * np.sin(x[1])])


A5, B5, K5 = table1(2)
X5, Y5, UM5, UP5, _ = ut(conv, np.array([R5, 0.0]), P5, A5, B5, K5)
PL5 = np.diag([SR5 ** 2, (R5 * ST5) ** 2])                          # the EKF's (lesson 1) linearised covariance


def avg_nees(m, P):
    e = PTS5 - m
    return float(np.einsum("ki,ki->k", e, np.linalg.solve(P, e.T).T).mean())


NEES_EKF5 = avg_nees(np.array([R5, 0.0]), PL5)
NEES_UT5 = avg_nees(UM5, UP5)
LO5, HI5 = chi2.ppf(0.005, 2 * N5) / N5, chi2.ppf(0.995, 2 * N5) / N5
MEAN5 = PTS5.mean(0)
assert round(NEES_EKF5, -1) == 120.0                                             # "about one hundred twenty"
assert LO5 < NEES_UT5 < HI5 and f"{NEES_UT5:.1f}" == "1.8"                       # "about one point eight", in band
assert UM5[0] < R5 - 20 and abs(UM5[0] - MEAN5[0]) < 3 * np.sqrt(UP5[0, 0] / N5) + 1   # inside the arc, near cloud
assert np.sqrt(UP5[0, 0]) > 5 * SR5                                              # much wider along the line of sight
assert np.allclose(np.hypot(Y5[:, 0], Y5[:, 1]), X5[:, 0])                       # the points lie on their range arcs
assert np.allclose(X5[[1, 3], 1], 0) and f"{abs(X5[1, 0] - R5):.0f}" == "9"       # "differ only in range, by about nine metres"
assert abs(X5[1, 0] - R5) * 0.004 < 0.12                                          # at this scale they sit on the centre dot
assert f"{np.degrees(np.sqrt(2 + 1.0) * ST5):.0f}" == "26"

# chapter 4: a linear map is exact for any parameters; the mean of a quadratic is exact; the EKF misses tr(MP)
M4 = np.array([[0.9, -0.5], [0.4, 0.8]])
C4 = np.array([0.4, 0.3])
for _p in [(1.0, 2.0, 0.0), (0.5, 0.0, 1.0), table1(2), (0.3, 2.0, 0.0)]:
    _X, _Y, _ym, _Pyy, _Pxy = ut(lambda x: M4 @ x + C4, M2, P2, *_p)
    assert np.allclose(_ym, M4 @ M2 + C4) and np.allclose(_Pyy, M4 @ P2 @ M4.T) and np.allclose(_Pxy, P2 @ M4.T)
_Mq = np.array([[1.0, 0.3], [0.3, -0.6]])
_xq = np.array([0.7, -0.4])
for _p in [(1.0, 2.0, 0.0), (0.5, 0.0, 1.0), table1(2)]:
    _, _, _ym, _, _ = ut(lambda x: x @ _Mq @ x, _xq, P2, *_p)
    assert abs(_ym[0] - (_xq @ _Mq @ _xq + np.trace(_Mq @ P2))) < 1e-9          # mean exact
    assert abs(_ym[0] - _xq @ _Mq @ _xq) > 0.1                                   # EKF (h at the mean) misses tr(MP)
# D8 (never shown): the variance of x^2 is exact for some parameters, not for others
_rngv = np.random.default_rng(4)
_exact_var = 2 * SIG1 ** 4 + 4 * MU1 ** 2 * SIG1 ** 2                               # x ~ N(1, s^2): Var(x^2), by Monte Carlo below
assert abs(np.var((MU1 + SIG1 * _rngv.standard_normal(2_000_000)) ** 2) - _exact_var) < 0.01
_v_ok = ut(lambda x: x ** 2, [MU1], [[SIG1 ** 2]], *table1(1))[3][0, 0]
_v_bad = ut(lambda x: x ** 2, [MU1], [[SIG1 ** 2]], 1.0, 0.0, 0.0)[3][0, 0]
assert abs(_v_ok - _exact_var) < 1e-9 and abs(_v_bad - _exact_var) > 0.05


# chapter 5: one UKF update of a target position, range/bearing from a sensor at the origin
def h_rb(x):
    return np.array([np.hypot(x[0], x[1]), np.arctan2(x[1], x[0])])


XM6 = np.array([-600.0, 300.0])
P6 = np.array([[2500.0, 1200.0], [1200.0, 1600.0]])
R6 = np.diag([10.0 ** 2, np.radians(2.0) ** 2])
XT6 = np.array([-540.0, 250.0])
Z6 = h_rb(XT6)
A6, B6, K6 = table1(2)
X6, Zp6, ZH6, PZZ6, PXZ6 = ut(h_rb, XM6, P6, A6, B6, K6)
S6 = PZZ6 + R6
K6G = PXZ6 @ np.linalg.inv(S6)
XP6 = XM6 + K6G @ (Z6 - ZH6)
PP6 = P6 - K6G @ S6 @ K6G.T
assert np.all(np.abs(Zp6[:, 1] - np.pi) > 0.3)                                    # bearings stay away from +-pi
assert np.linalg.norm(XP6 - XT6) < 0.4 * np.linalg.norm(XM6 - XT6)               # the update moves toward the truth
assert np.all(np.linalg.eigvalsh(PP6) > 0) and np.linalg.eigvalsh(PP6).max() < np.linalg.eigvalsh(P6).min()
# linear h: the UKF update equals the Kalman filter update (any parameters)
_H = np.array([[1.0, 0.5], [-0.3, 1.2]])
for _p in [table1(2), (1.0, 2.0, 0.0), (0.5, 0.0, 1.0)]:
    _, _, _zh, _Pzz, _Pxz = ut(lambda x: _H @ x, XM6, P6, *_p)
    _S = _Pzz + np.eye(2)
    _K = _Pxz @ np.linalg.inv(_S)
    _Skf = _H @ P6 @ _H.T + np.eye(2)
    _Kkf = P6 @ _H.T @ np.linalg.inv(_Skf)
    assert np.allclose(_S, _Skf) and np.allclose(_K, _Kkf) and np.allclose(P6 - _K @ _S @ _K.T, (np.eye(2) - _Kkf @ _H) @ P6)
# two bearings near the -x axis: the raw average points the wrong way
BR7 = np.radians([170.0, -170.0])
RAW7 = float(BR7.mean())
REF7 = BR7[0]
GOOD7 = float(wrap(REF7 + np.mean(wrap(BR7 - REF7))))
assert abs(RAW7) < 1e-12 and abs(abs(GOOD7) - np.pi) < 1e-9

# chapter 6: a two-peak density and the one Gaussian with the same mean and variance; two unit quaternions
XG8 = np.linspace(-4.0, 4.0, 241)


def npdf(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * np.sqrt(2 * np.pi))


MIX8 = 0.5 * npdf(XG8, -1.6, 0.5) + 0.5 * npdf(XG8, 1.6, 0.5)
_m8 = 0.0
_v8 = 0.5 ** 2 + 1.6 ** 2
GAU8 = npdf(XG8, _m8, np.sqrt(_v8))
_dx8 = XG8[1] - XG8[0]
assert abs((XG8 * MIX8).sum() * _dx8 - _m8) < 1e-6 and abs((XG8 ** 2 * MIX8).sum() * _dx8 - _v8) < 1e-3
assert GAU8[120] > 5 * MIX8[120]                                                  # the Gaussian peaks where the truth is low
HALF9 = np.radians(25.0)                                                          # rotations of -50 and +50 deg, one axis
Q9A = np.array([-np.sin(HALF9), np.cos(HALF9)])                                    # (axis part, q4) in the plane of the axis
Q9B = np.array([np.sin(HALF9), np.cos(HALF9)])
Q9M = 0.5 * (Q9A + Q9B)
assert abs(np.linalg.norm(Q9A) - 1) < 1e-12 and f"{np.linalg.norm(Q9M):.2f}" == "0.91"


# ----------------------------------------------------------------------------
# drawing helpers (as in M05/M06 lectures)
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


def dashed(a, b, color, sw=4):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=0.12)
    d.audit_ok = True
    return d


def to3(p):
    return np.array([p[0], p[1], 0.0])


def sqrt_cov(P):
    w, V = np.linalg.eigh(P)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None)))


def ellipse_pts(O, m, P, k, n_sig=2.0, ky=None):
    Sq = sqrt_cov(P)
    ky = k if ky is None else ky
    ts = np.linspace(0, 2 * np.pi, 121)
    out = []
    for t in ts:
        v = np.asarray(m, float) + n_sig * Sq @ np.array([np.cos(t), np.sin(t)])
        out.append(O + np.array([k * v[0], ky * v[1], 0.0]))
    return out


def ellipse(O, m, P, k, n_sig=2.0, color=EC, sw=6, ky=None):
    return polyline(ellipse_pts(O, m, P, k, n_sig, ky), color, sw)


def dashed_ellipse(O, m, P, k, n_sig=2.0, color=EC, sw=5, ky=None):
    pts = ellipse_pts(O, m, P, k, n_sig, ky)
    g = VGroup(*[polyline(pts[i:i + 3], color, sw) for i in range(0, len(pts) - 2, 6)])
    g.audit_ok = True
    return g


def cloud(O, pts, k, r=0.04, color=TRUE_C, opacity=0.8):
    g = VGroup(*[Dot(O + k * to3(p), radius=r, color=color, fill_opacity=opacity) for p in pts])
    for d in g:
        d.audit_ok = True
    g.audit_ok = True
    return g


def chip(text, color, w=2.2, h=0.95, fs=TX):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))


def sdot(p, color=EC, r=0.11):
    d = Dot(np.asarray(p, float), radius=r, color=color)
    d.audit_ok = True
    return d


class Lecture(LectureScene):
    lecture_id = "m06.L5"
    title = "Unscented Kalman filter"

    # -- checks (as in M01-M06) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M06) -----------------------------------------------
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
        self.ch_points()
        self.ch_sigma()
        self.ch_push()
        self.ch_exact()
        self.ch_update()
        self.ch_limits()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 6 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        rows = [("ASPIRE sounding rocket", "Wallops, 7 Sep 2018"), ("test of the parachute", "for Mars 2020"),
                ("NASA report, 2024", "UKF and DDF")]
        boxes = VGroup(*[ok(RoundedRectangle(width=11.6, height=0.95, corner_radius=0.15, stroke_color=BC, stroke_width=5,
                                             fill_color="#13253d", fill_opacity=1)) for _ in rows])
        boxes.arrange(DOWN, buff=0.3).move_to([0, 1.0, 0])
        cards = VGroup()
        for b, (a, c) in zip(boxes, rows):
            ta = Text(a, font_size=TX, color=WHITE).move_to(b).align_to(b, LEFT).shift(0.4 * RIGHT)
            tc = Text(c, font_size=TX, color=EC).move_to(b).align_to(b, RIGHT).shift(0.4 * LEFT)
            cards.add(VGroup(b, ta, tc))
        res = VGroup(Text("trajectory: nearly the same as the older filter", font_size=TX, color=WHITE),
                     Text("uncertainties: smaller", font_size=40, color=OKC)).arrange(DOWN, buff=0.25)
        self.fitw(res, CX1 - CX0 - 0.6)
        res.move_to([0, -1.55, 0])
        src = Text("source: Vedvik & Karlgaard, NASA/TM-20240001235", font_size=TS, color=GREY_B)
        self.fitw(src, CX1 - CX0 - 0.6)
        src.move_to([0, -2.75, 0])
        txt = ("Welcome to the last lesson of Module six. In September twenty eighteen, a sounding rocket called Aspire tested "
               "the parachute for Mars twenty twenty. In twenty twenty-four, a NASA report rebuilt its flight from the real "
               "sensor data, with sigma point filters. One of them was the unscented Kalman filter. The trajectories came out "
               "nearly the same as with the older linearized filter, but the uncertainties came out smaller.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §3.2, p. 21; §1, p. 3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeOut(card), FadeIn(cards[0]), FadeIn(src), run_time=1.0)
            self.play(FadeIn(cards[1]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(cards[2]), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(res[0]), run_time=1.0)
            self.at(t, T[4][0] + 0.55 * (T[4][1] - T[4][0]))
            self.play(FadeIn(res[1], shift=0.2 * UP), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module six, lesson five. In lesson one, the EKF linearized the model. Today's filter does not. After "
               "this lesson come the module project and the drone lab.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.06), run_time=1.5)

        # recap of M06 L4 -------------------------------------------------------
        h_back = band_title("From lesson 4: the MEKF")
        th = self.l4_thumbs()
        txt = ("First, a short look back at the MEKF. The estimate is a full unit quaternion, and the error is a small "
               "rotation vector, three numbers. The filter estimates this error, together with the bias error. After the "
               "update, the reset moves the error into the quaternion, and sets it back to zero.")
        with self.S(txt, cite="M&C §6.1.3, p. 239, Eqs. (6.11)–(6.12); §6.2.1.2, pp. 242–243, Eqs. (6.23a), (6.24)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · build scaled sigma points", font_size=TX),
            Text("and their weights", font_size=TX),
            Text("2 · say when the unscented transform", font_size=TX),
            Text("is exact", font_size=TX),
            Text("3 · run the UKF update", font_size=TX),
            Text("and compare it with the EKF", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        for i_ in (1, 3, 5):
            goals[i_].shift(0.55 * RIGHT)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Build scaled sigma points and their weights. Say when the unscented "
               "transform is exact. And run the UKF update, and compare it with the EKF.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Points, not tangents", "Sigma points and weights", "Push them through", "When is it exact?",
                        "The UKF update", "Cost and limits", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six short ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.3), 2.2)])

    def l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])
        # 1: estimate (yellow) and a small error rotation to the true attitude (white)
        c = mid(0) + np.array([-0.6, -1.1, 0])
        a_hat, a_err = np.radians(55), np.radians(18)
        g = VGroup(ok(arrow2(c, c + 2.6 * np.array([np.cos(a_hat), np.sin(a_hat), 0]), EC, 7, 0.26)),
                   ok(arrow2(c, c + 2.6 * np.array([np.cos(a_hat + a_err), np.sin(a_hat + a_err), 0]), WHITE, 6, 0.24)),
                   ok(Arc(radius=1.9, start_angle=a_hat, angle=a_err, arc_center=c, color=BAD, stroke_width=6)))
        dl = MathTex(r"\delta\boldsymbol\vartheta", font_size=MS, color=BAD).move_to(
            c + 2.05 * np.array([np.cos(a_hat + a_err / 2), np.sin(a_hat + a_err / 2), 0]) + np.array([0.5, 0.1, 0]))
        out.append(VGroup(g, dl, cap(0, MathTex(r"q^{true} = \delta q(\delta\boldsymbol\vartheta)\otimes\hat q",
                                                font_size=MS))))
        # 2: the six error states
        col = MathTex(r"\Delta\mathbf x = \begin{bmatrix}\delta\boldsymbol\vartheta\\ \Delta\boldsymbol\beta\end{bmatrix}",
                      font_size=MT, color=WHITE).move_to(mid(1) + 0.1 * UP)
        out.append(VGroup(col, cap(1, VGroup(Text("6 error states", font_size=TS),
                                              Text("3 attitude, 3 bias", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.1))))
        # 3: reset: the error moves into the quaternion and goes back to zero
        c = mid(2) + np.array([0.0, 0.1, 0])
        q = MathTex(r"\hat q", font_size=MT, color=EC).move_to(c + np.array([1.05, 0, 0]))
        e = MathTex(r"\delta\hat{\boldsymbol\vartheta}", font_size=MT, color=BAD).move_to(c + np.array([-1.15, 0, 0]))
        ar = ok(arrow2(c + np.array([-0.55, 0, 0]), c + np.array([0.6, 0, 0]), WHITE, 6, 0.22))
        z = MathTex(r"\delta\hat{\boldsymbol\vartheta}\leftarrow 0", font_size=MS, color=WHITE).move_to(c + np.array([0, -1.15, 0]))
        out.append(VGroup(q, e, ar, z, cap(2, VGroup(Text("reset after", font_size=TS),
                                                     Text("the update", font_size=TS)).arrange(DOWN, buff=0.1))))
        return out

    # ==================================================================
    # 1 · Points, not tangents
    # ==================================================================
    def ch_points(self):
        hd = self.heading("1 · Points, not tangents")
        O = np.array([-6.0, -1.75, 0])
        kx, ky = 1.75, 0.66
        P = lambda x, y: O + np.array([kx * x, ky * y, 0])
        assert P(2.55, 2.55 ** 2)[1] < CY1 and P(2.55, 0)[0] < SPLIT - 0.3
        ax = VGroup(ok(arrow2(P(-0.2, 0), P(2.75, 0), NC, 4, 0.18)), ok(arrow2(P(0, -0.15), P(0, 6.85), NC, 4, 0.18)))
        xs = np.linspace(-0.1, 2.55, 120)
        curve = polyline([P(x, x ** 2) for x in xs], WHITE, 6)
        cl = MathTex(r"y = x^2", font_size=MS, color=WHITE).move_to(P(1.35, 5.4))
        tan = polyline([P(x, 2 * MU1 * x - MU1 ** 2) for x in (0.6, 2.3)], BC, 7)
        tl = Text("tangent (EKF)", font_size=TS, color=BC).move_to([-1.3, -1.15, 0])
        # the input bell hangs below the x axis
        xb = np.linspace(-0.2, 2.4, 120)
        bell = polyline([P(x, 0) + np.array([0, -0.15 - 0.95 * SIG1 * np.sqrt(2 * np.pi) * npdf(x, MU1, SIG1), 0]) for x in xb],
                        WHITE, 5)
        bell_l = Text("input: a bell", font_size=TS, color=NC).next_to(P(2.45, 0), DOWN, buff=0.35)
        bell_l.align_to([SPLIT - 0.35, 0, 0], RIGHT)
        prem = VGroup(Text("premise:", font_size=TX, color=GREY_B),
                      Text("a Gaussian is easier", font_size=TX, color=EC),
                      Text("to approximate than", font_size=TX, color=WHITE),
                      Text("a nonlinear function", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.22)
        self.fitw(prem, RW - 0.2)
        prem.move_to([RX, 1.2, 0])
        txt = ("In lesson one, the EKF replaced the curve by its tangent line. The unscented filter turns this around. It "
               "rests on one premise. It should be easier to approximate a Gaussian distribution than an arbitrary nonlinear "
               "function.")
        with self.S(txt, cite="Markley et al. 2005, §VI, p. 17; §I, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), Create(curve), FadeIn(cl)], rt=1.2)
            self.play(Create(tan), FadeIn(tl), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(bell), FadeIn(bell_l), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(prem[0]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(prem[1:]), run_time=1.2)

        # three points on the x axis, pushed up to the curve
        xd = [sdot(P(x, 0)) for x in X1]
        yd = [sdot(P(x, x ** 2)) for x in X1]
        ups = [dashed(P(x, 0), P(x, x ** 2), EC, 4) for x in X1]
        steps = VGroup(Text("1 · pick a few points", font_size=TX, color=EC),
                       Text("2 · push each through y = x²", font_size=TX, color=WHITE),
                       Text("3 · weighted average", font_size=TX, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(steps, RW - 0.2)
        steps.move_to([RX, 1.1, 0])
        txt = ("So keep the function exact. Replace the bell by a few chosen points, the sigma points. Push every point "
               "through the function. Then take a weighted average of the results.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §1, p. 3; §2.1, p. 5, Eqs. (4)–(6)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(prem), FadeOut(tan), FadeOut(tl), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(steps[0]), *[FadeIn(d, scale=0.5) for d in xd], run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(steps[1]), *[Create(u) for u in ups], *[FadeIn(d) for d in yd], run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[2]), run_time=1.0)

        nums = VGroup(MathTex(r"\bar x = 1,\quad \sigma = 0.45", font_size=MS, color=WHITE),
                      MathTex(r"\alpha = 1,\quad \kappa = 1.5", font_size=MS, color=GREY_B),
                      MathTex(r"x:\ \ 1,\ \ 1 \pm %.2f\,\sigma" % np.sqrt(1 + LAM1), font_size=MS, color=EC),
                      MathTex(r"W:\ \ %.1f,\ \ %.1f,\ \ %.1f" % tuple(WM1), font_size=MS, color=EC)
                      ).arrange(DOWN, buff=0.35)
        self.fitw(nums, RW - 0.2)
        nums.move_to([RX, 1.2, 0])
        txt = ("Let's try it on y equals x squared, with mean one, and sigma zero point four five. Take three points. One at "
               "the mean, and one on each side, at about one point six sigma. The centre weighs zero point six, and each "
               "side zero point two.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4), (7) (α = 1, κ = 1.5)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(steps), FadeOut(bell_l), FadeIn(nums[0:2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(nums[3]), run_time=1.0)

        ekf_l = MathTex(r"\text{tangent: } 1.00", font_size=MS, color=BC)
        ut_l = MathTex(r"\text{3 points: } ?", font_size=MS, color=EC)
        res = VGroup(ekf_l, ut_l).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(res, RW - 0.2)
        res.move_to([RX, -1.55, 0])
        hl_e = dashed(P(0, EKF1), P(2.0, EKF1), BC, 5)
        with self.S("With the tangent, the mean is one. Where will the weighted mean land?", tone="question") as t:
            self.seq(t, [([FadeIn(res), Create(hl_e)], 1.2)])
        self.wait(PAUSE)

        ut_v = MathTex(r"\text{3 points: } %.2f" % UT1, font_size=MS, color=EC)
        mc_v = MathTex(r"\text{20 000 samples: } %.2f" % MC1, font_size=MS, color=WHITE)
        ut_v.move_to(ut_l, aligned_edge=LEFT)
        self.fitw(mc_v, RW - 0.2)
        mc_v.next_to(ut_v, DOWN, buff=0.35).align_to(ut_v, LEFT)
        hl_u = dashed(P(0, UT1), P(2.0, UT1), EC, 5)
        mdot = sdot(P(0, UT1), EC, 0.12)
        txt = ("At one point two zero. Let's check it with twenty thousand random samples. Their mean is one point two zero, "
               "too. The three points saw the bend. The tangent did not.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(ReplacementTransform(ut_l, ut_v), Create(hl_u), FadeIn(mdot), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(mc_v), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(VGroup(*yd), color=EC, scale_factor=1.3), run_time=1.2)

        key = VGroup(Text("approximate the distribution,", font_size=TX, color=EC),
                     Text("not the function", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(key, RW - 0.2)
        key.move_to([RX, 1.2, 0])
        with self.S("Approximate the distribution, not the function. Keep the function exact.",
                    cite="Markley et al. 2005, §VI, p. 17", tone="key") as t:
            self.seq(t, [([FadeOut(nums), FadeOut(cl), FadeIn(key)], 1.0)])

    # ==================================================================
    # 2 · Sigma points and weights
    # ==================================================================
    def ch_sigma(self):
        hd = self.heading("2 · Sigma points and weights")
        Oe = np.array([-3.45, -0.15, 0])
        ke = 0.72
        assert np.abs(np.array(ellipse_pts(Oe, M2, P2, ke, np.sqrt(3)))[:, 1] - Oe[1]).max() < 2.7
        e1 = ellipse(Oe, M2, P2, ke, n_sig=1.0, color=BC, sw=6)
        e3 = dashed_ellipse(Oe, M2, P2, ke, n_sig=np.sqrt(2 + LAM2), color=GREY_B, sw=4)
        mean = sdot(Oe, EC, 0.12)
        e1l = Text("P (1σ)", font_size=TS, color=BC).move_to(Oe + np.array([-2.2, 1.9, 0]))
        f1 = VGroup(MathTex(r"\lambda = \alpha^2(n + \kappa) - n", font_size=MS, color=WHITE),
                    MathTex(r"L L^T = (n + \lambda)\,P", font_size=MS, color=WHITE)).arrange(DOWN, buff=0.3)
        self.fitw(f1, RW - 0.2)
        f1.move_to([RX, 2.05, 0])
        txt = ("Now with n states, a mean, and a covariance P. You choose three parameters, alpha, beta and kappa. Alpha and "
               "kappa give lambda, and n plus lambda scales P.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 5, Eqs. (4), (7)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(e1), FadeIn(mean), FadeIn(e1l)], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(f1[0]), run_time=1.0)
            self.play(FadeIn(f1[1]), Create(e3), run_time=1.2)

        cols = [ok(arrow2(Oe, Oe + ke * to3(L2[:, i]), EC, 6, 0.22)) for i in range(2)]
        cl = VGroup(MathTex(r"L_{:,1}", font_size=MS, color=EC).move_to(Oe + ke * to3(L2[:, 0]) + np.array([0.4, 0.75, 0])),
                    MathTex(r"L_{:,2}", font_size=MS, color=EC).move_to(Oe + ke * to3(L2[:, 1]) + np.array([-1.0, 0.05, 0])))
        pts = [sdot(Oe + ke * to3(x)) for x in X2[1:]]
        f2 = MathTex(r"\mathcal X_0 = \bar{\mathbf x},\quad \mathcal X_{i},\ \mathcal X_{n+i} = \bar{\mathbf x} \pm L_{:,i}",
                     font_size=MS, color=EC)
        self.fitw(f2, RW - 0.2)
        f2.move_to([RX, 0.75, 0])
        cnt = Text("2n + 1 points (here 5)", font_size=TX, color=WHITE).move_to([RX, -0.05, 0])
        txt = ("Any matrix square root works. The course takes the lower Cholesky factor, L, of the scaled P. The sigma "
               "points are the mean, and the mean plus and minus each column of L. That makes two n plus one points.")
        with self.S(txt, cite="Luo et al. 2010, §3.1, p. 6, Eq. (3); Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (4)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(*[GrowArrow(c) for c in cols], FadeIn(cl), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(f2), *[FadeIn(p, scale=0.5) for p in pts], run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(cnt), run_time=1.0)

        f3a = MathTex(r"W^m_0 = \frac{\lambda}{n+\lambda}", font_size=MS, color=WHITE)
        f3c = MathTex(r"W_i = \frac{1}{2(n+\lambda)}", font_size=MS, color=WHITE)
        f3b = MathTex(r"W^c_0 = \frac{\lambda}{n+\lambda} + 1 - \alpha^2 + \beta", font_size=MS, color=WHITE)
        f3 = VGroup(f3a, f3b, f3c)
        VGroup(VGroup(f3a, f3c).arrange(RIGHT, buff=0.7), f3b).arrange(DOWN, buff=0.3)
        self.fitw(f3, RW - 0.2)
        f3.move_to([RX, -1.95, 0])
        txt = ("Each point gets a weight. The centre point has two, one for the mean, and one for the covariance. All other "
               "points share one weight.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(cnt), FadeIn(f3[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(f3[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(f3[2]), run_time=1.0)

        echk = dashed_ellipse(Oe, M2, P2, ke, n_sig=1.0, color=EC, sw=6)
        txt = ("In plain words, the weighted points have exactly the mean and the covariance of the bell. That holds for any "
               "choice of the parameters.")
        with self.S(txt, cite="Luo et al. 2010, §3.1, p. 6, Eq. (5)", tone="plain") as t:
            self.seq(t, [(Create(echk), 1.5), (Indicate(e1l, color=EC, scale_factor=1.1), 1.2)])

        # quick check: shrink alpha (bars without numbers while it moves)
        alpha = ValueTracker(A2)

        def pts_now():
            X_, _, _, _, _ = sigma_points(M2, P2, alpha.get_value(), 2.0, 0.0)
            return X_

        def wts_now():
            _, w_, _, _, _ = sigma_points(M2, P2, alpha.get_value(), 2.0, 0.0)
            return w_
        live = always_redraw(lambda: VGroup(*[sdot(Oe + ke * to3(x)) for x in pts_now()[1:]]))
        live.audit_ok = True
        Ob = np.array([2.0, 0.85, 0])
        kb = 0.7                                  # bar height = kb * sign(w) * sqrt(|w|) (square-root scale)
        sq = lambda w: kb * np.sign(w) * np.sqrt(abs(w))
        bx = [Ob[0] + 0.0, Ob[0] + 1.05, Ob[0] + 1.85, Ob[0] + 2.65, Ob[0] + 3.45]
        assert Ob[1] + sq(WM2E[0]) > CY0 + 0.35 and Ob[1] + sq(WM2E[1]) < 2.1 and bx[-1] + 0.4 < CX1
        assert sq(WM2[0]) > 0.35 and sq(WM2[1]) > 0.25            # visible at the start of the quick check

        def bars():
            w_ = wts_now()
            g = VGroup()
            for j, x0 in enumerate(bx):
                h = sq(w_[j])
                col = (BAD if h < 0 else EC) if j == 0 else WHITE
                r = Rectangle(width=0.5, height=max(abs(h), 0.03), stroke_width=0, fill_color=col, fill_opacity=0.85)
                r.move_to([x0, Ob[1] + h / 2, 0])
                r.audit_ok = True
                g.add(r)
            return g
        bar = always_redraw(bars)
        bar.audit_ok = True
        base = ok(Line([bx[0] - 0.45, Ob[1], 0], [bx[-1] + 0.45, Ob[1], 0], color=NC, stroke_width=4))
        blab = VGroup(MathTex(r"W_0", font_size=MS, color=EC).move_to([bx[0] - 1.0, Ob[1] + 0.35, 0]),
                      Text("others", font_size=TS, color=WHITE).move_to([(bx[1] + bx[-1]) / 2, Ob[1] - 0.4, 0]))
        btitle = Text("mean weights, √ scale", font_size=TS, color=GREY_B).move_to([RX + 0.3, 2.45, 0])
        aval = always_redraw(lambda: MathTex(r"\alpha = %.2f" % alpha.get_value(), font_size=MS, color=WHITE)
                             .move_to([Oe[0], 2.35, 0]))
        aval.audit_ok = True
        txt = "Time for a quick check. Shrink alpha. What happens to the centre weight?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(live), FadeIn(bar), FadeIn(base), FadeIn(blab), FadeIn(btitle), FadeIn(aval)],
                      keep=[hd, e1, mean, echk], rt=1.0)
        self.wait(QPAUSE)

        w0l = MathTex(r"W_0 \approx %.1f" % WM2E[0], font_size=MS, color=BAD).move_to([bx[0] + 1.6, -1.0, 0])
        wil = MathTex(r"\text{others} \approx %.2f" % WM2E[1], font_size=MS, color=WHITE)
        wil.next_to(w0l, DOWN, buff=0.3).align_to(w0l, LEFT)
        tab = MathTex(r"\alpha = 10^{-3}:\ \ W_0 = 1 - 10^6", font_size=MS, color=BAD)
        self.fitw(tab, RW - 0.2)
        tab.move_to([RX, -2.6, 0])
        assert wil.get_bottom()[1] > tab.get_top()[1] + 0.1
        txt = ("Watch the points. They move in toward the mean, and the centre weight falls below zero. At alpha zero point "
               "three, it is about minus ten. The NASA table lists alpha equal to ten to the minus three, with a centre weight of one minus a "
               "million.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1") as t:
            T = self.sent_times(t, txt)
            self.play(alpha.animate.set_value(A2_END), run_time=3.0, rate_func=smooth)
            self.at(t, T[2][0])
            self.play(FadeIn(w0l), FadeIn(wil), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(tab), run_time=1.0)

        txt = ("Beta enters only the centre covariance weight. For a Gaussian, beta equal to two is the suggested value. Kappa "
               "is another tuning parameter, and zero is a common choice. But a negative lambda can make the covariance "
               "estimate lose its positive definiteness.")
        notes = VGroup(MathTex(r"\beta = 2\ \text{for a Gaussian}", font_size=MS, color=WHITE),
                       MathTex(r"\kappa = 0\ \text{common}", font_size=MS, color=WHITE),
                       MathTex(r"\lambda < 0\!: P\ \text{may lose}", font_size=MS, color=BAD),
                       Text("positive definiteness", font_size=TX, color=BAD)).arrange(DOWN, buff=0.28)
        self.fitw(notes, RW - 0.2)
        notes.move_to([RX, 0.2, 0])
        with self.S(txt, cite="Luo et al. 2010, §3.1, p. 7; Vedvik & Karlgaard 2024, §2.1, pp. 5–6, Eq. (7), Table 1") as t:
            T = self.sent_times(t, txt)
            for m in (bar, live, aval):
                m.clear_updaters()
            self.swap([FadeIn(notes[0])], keep=[hd, e1, mean, echk, live, aval], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(notes[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(notes[2:]), run_time=1.0)

        key = VGroup(Text("small α: points close,", font_size=TX, color=EC),
                     Text("centre weight far below 0", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        self.fitw(key, RW - 0.2)
        key.move_to([RX, -2.35, 0])
        txt = "Small alpha keeps the points close, and makes the centre weight large and negative."
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 6, Table 1", tone="key") as t:
            self.seq(t, [(FadeIn(key), 1.0), (Indicate(live, color=EC, scale_factor=1.2), 1.2)])

    # ==================================================================
    # 3 · Push them through
    # ==================================================================
    def ch_push(self):
        hd = self.heading("3 · Push them through")
        S0 = np.array([-6.35, -0.15, 0])
        k5 = 0.004
        cen = S0 + R5 * k5 * RIGHT
        vis = np.abs(PTS5[:, 1]) * k5 < 2.6
        assert np.sum(~vis) <= 6 and cen[0] + 0.6 < SPLIT - 0.3
        sen = Dot(S0, radius=0.13, color=WHITE)
        sl = MathTex(r"\mathbf s", font_size=MS, color=WHITE).next_to(sen, DOWN, buff=0.15)
        cl = cloud(S0, PTS5[vis], k5, r=0.035, color=WHITE, opacity=0.7)
        el = ellipse(S0, np.array([R5, 0.0]), PL5, k5, color=BC, sw=6)
        lab = VGroup(Text("range 1000 m ± 5 m", font_size=TS, color=WHITE),
                     Text("bearing ± 15°", font_size=TS, color=WHITE),
                     Text("blue: the EKF's ellipse (2σ)", font_size=TS, color=BC)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        self.fitw(lab, RW - 0.2)
        lab.move_to([RX, 2.0, 0])
        Ln = np.array([1.0, -2.2, 0])
        kn = 1.15
        Pn = lambda v: Ln + kn * v * RIGHT
        nl = ok(arrow2(Pn(0), Pn(4.75), NC, 4, 0.18))
        nband = ok(Rectangle(width=kn * (HI5 - LO5), height=0.6, stroke_width=0, fill_color=OKC, fill_opacity=0.45)
                   .move_to(Pn((LO5 + HI5) / 2)))
        nt = VGroup(*[MathTex(str(v), font_size=MS, color=NC).next_to(Pn(v), DOWN, buff=0.35) for v in (0, 2, 4)])
        ntitle = VGroup(Text("average NEES", font_size=TS, color=WHITE),
                        Text("green: 99 % band", font_size=TS, color=OKC)).arrange(DOWN, buff=0.12)
        self.fitw(ntitle, RW - 0.2)
        ntitle.move_to([RX, -0.85, 0])
        far = ok(arrow2(Pn(3.0), Pn(4.75), BAD, 8, 0.3))
        farl = Text("EKF ≈ 120", font_size=TS, color=BAD).next_to(Pn(3.9), UP, buff=0.35)
        farl.align_to([CX1 - 0.05, 0, 0], RIGHT)
        assert Pn(4.75)[0] < CX1
        txt = ("Back to the hard case of lesson one. We measure range and bearing, and the bearing noise is fifteen degrees. In x and y, "
               "the possible positions bend into a banana. The straight ellipse of the EKF scored an average NEES of about "
               "one hundred twenty.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sen), FadeIn(sl), FadeIn(lab[0:2])], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cl), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(el), FadeIn(lab[2]), FadeIn(ntitle), FadeIn(nl), FadeIn(nband), FadeIn(nt), run_time=1.2)
            self.play(GrowArrow(far), FadeIn(farl), run_time=1.0)

        sp = [sdot(S0 + k5 * to3(y), EC, 0.12) for y in Y5]
        rays = VGroup(*[dashed(S0, S0 + k5 * to3(y), EC, 4) for y in Y5[[0, 2, 4]]])
        sp_l = VGroup(Text("5 sigma points, about 1.7σ", font_size=TS, color=EC),
                      Text("ring: 2 of them (range ± 9 m)", font_size=TS, color=EC)).arrange(DOWN, buff=0.12)
        self.fitw(sp_l, RW - 0.2)
        sp_l.move_to([RX, 0.55, 0])
        ring = ok(Circle(radius=0.24, color=EC, stroke_width=4).move_to(S0 + k5 * to3(Y5[0])))
        txt = ("Now take five sigma points in range and bearing, at about one point seven sigma. Two of them differ only "
               "in range, by about nine metres, so they sit almost on the centre point. Push each one through the conversion to "
               "x and y. They land right on the bent cloud.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, pp. 5–6, Eqs. (4), (8), Table 1") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(lab[0:2]), FadeIn(sp_l[0]), run_time=1.0)
            self.play(Create(rays), *[FadeIn(p, scale=0.5) for p in sp], run_time=1.8)
            self.at(t, T[1][0])
            self.play(Create(ring), FadeIn(sp_l[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(VGroup(*sp), color=EC, scale_factor=1.4), run_time=1.2)

        with self.S("Where does their weighted mean land? On the arc, or inside it?", tone="question") as t:
            self.seq(t, [(Indicate(sp[0], color=EC, scale_factor=1.5), 1.2)])
        self.wait(PAUSE)

        um = sdot(S0 + k5 * to3(UM5), EC, 0.13)
        cm = Dot(S0 + k5 * to3(MEAN5), radius=0.07, color=WHITE)
        cm.audit_ok = True
        ue = ellipse(S0, UM5, UP5, k5, color=EC, sw=7)
        good = Dot(Pn(NEES_UT5), radius=0.14, color=EC)
        goodl = Text("unscented ≈ 1.8", font_size=TS, color=EC).next_to(Pn(1.0), UP, buff=0.35)
        goodl.align_to([RBOX[0] + 0.1, 0, 0], LEFT)
        assert goodl.get_right()[0] < farl.get_left()[0] - 0.1
        txt = ("Inside the arc, close to the mean of the cloud. The weighted spread gives a new ellipse, much wider along the "
               "line of sight. Its average NEES is about one point eight. That is inside the band.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(um, scale=0.5), FadeIn(cm), *[p.animate.set_opacity(0.35) for p in sp], FadeOut(rays), FadeOut(ring),
                      run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(ue), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(good, scale=0.5), FadeIn(goodl), run_time=1.0)

        hw = VGroup(Text("mean, covariance and", font_size=TX, color=WHITE),
                    Text("cross covariance:", font_size=TX, color=WHITE),
                    Text("all weighted sums", font_size=TX, color=WHITE),
                    Text("write them yourself", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(hw, RW - 0.2)
        hw.move_to([RX, 1.3, 0])
        txt = ("The mean, the covariance, and the cross covariance are all weighted sums over the points. Write the three "
               "formulas yourself, in the notebook. Watch which deviations enter the cross covariance, and its shape.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 6, Eq. (9)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(sp_l), FadeOut(lab[2]), FadeIn(hw[0:3]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hw[3]), run_time=1.0)

        with self.S("The points follow the bend, so the mean and the ellipse follow it too.", tone="key") as t:
            self.seq(t, [(Indicate(ue, color=EC, scale_factor=1.03), 1.4)])

    # ==================================================================
    # 4 · When is it exact?
    # ==================================================================
    def ch_exact(self):
        hd = self.heading("4 · When is it exact?")
        Oa = np.array([-4.6, -0.1, 0])
        Ob = np.array([3.4, -0.1, 0])
        k = 0.55
        Xl, Yl, yml, Pyl, _ = ut(lambda x: M4 @ x + C4, M2, P2, *table1(2))
        ea = ellipse(Oa, M2, P2, k, n_sig=np.sqrt(3), color=BC, sw=6)
        pa = VGroup(*[sdot(Oa + k * to3(x)) for x in Xl])
        eb = ellipse(Ob, M4 @ M2 + C4, M4 @ P2 @ M4.T, k, n_sig=np.sqrt(3), color=BC, sw=6)
        pb = VGroup(*[sdot(Ob + k * to3(y)) for y in Yl])
        ub = dashed_ellipse(Ob, yml, Pyl, k, n_sig=np.sqrt(3), color=EC, sw=6)
        for g_, O_ in ((ea, Oa), (eb, Ob)):
            pts_ = g_.points
            assert pts_[:, 1].max() < 2.0 and pts_[:, 1].min() > -2.3 and pts_[:, 0].min() > CX0 and pts_[:, 0].max() < CX1
        arr = ok(arrow2([-2.0, 0.6, 0], [0.8, 0.6, 0], WHITE, 6, 0.24))
        fl = MathTex(r"\mathbf y = M\mathbf x + \mathbf c", font_size=MS, color=WHITE).next_to(arr, UP, buff=0.2)
        txt = "Time for a quick check. The function is linear. Is the unscented transform exact?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(hd), Create(ea), FadeIn(pa), GrowArrow(arr), FadeIn(fl)], rt=1.2)
        self.wait(QPAUSE)

        yes = VGroup(Text("exact for any α, β, κ", font_size=TX, color=OKC),
                     Text("mean, covariance, cross covariance", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.2)
        self.fitw(yes, CX1 - CX0 - 0.6)
        yes.move_to([0, -2.45, 0])
        txt = ("Yes, for any alpha, beta and kappa. The weighted points carry the exact mean and covariance. A linear map "
               "moves them exactly. So the mean, the covariance, and the cross covariance all come out exact.")
        with self.S(txt, cite="Luo et al. 2010, §3.1, p. 6, Eq. (5)") as t:
            T = self.sent_times(t, txt)
            self.play(Create(eb), run_time=1.2)
            self.at(t, T[1][0])
            self.play(TransformFromCopy(pa, pb), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Create(ub), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(yes), run_time=1.0)

        q1 = MathTex(r"E[\mathbf x^T M \mathbf x] = ", r"\bar{\mathbf x}^T M\bar{\mathbf x}", r" + ",
                     r"\operatorname{tr}(MP)", font_size=MT, color=WHITE)
        self.fitw(q1, CX1 - CX0 - 0.6)
        q1.move_to([0, 1.9, 0])
        b2 = VGroup(Text("Taylor series about the mean:", font_size=TX, color=GREY_B),
                    Text("nothing beyond second order", font_size=TX, color=WHITE),
                    Text("unscented mean: exact", font_size=TX, color=EC)).arrange(DOWN, buff=0.25)
        self.fitw(b2, CX1 - CX0 - 0.6)
        b2.move_to([0, -0.3, 0])
        txt = ("Now a quadratic, x transposed M x. Its true mean is the function at the mean, plus a second order term with P. "
               "The unscented mean matches the true mean up to that second order term. For a quadratic, nothing else is "
               "left, so the mean is exact.")
        with self.S(txt, cite="Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(q1[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(q1[1:]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(b2[0:2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(b2[2]), run_time=1.0)

        br1 = Brace(q1[1], DOWN, color=BC)
        brl = Text("EKF", font_size=TX, color=BC).next_to(br1, DOWN, buff=0.12)
        br2 = Brace(q1[3], DOWN, color=BAD)
        brl2 = Text("missed", font_size=TX, color=BAD).next_to(br2, DOWN, buff=0.12)
        ex = MathTex(r"y = x^2:\quad 1.00 + 0.2025 = %.4f" % UT1, font_size=MS, color=EC)
        self.fitw(ex, CX1 - CX0 - 0.6)
        ex.move_to([0, -2.4, 0])
        txt = ("The EKF uses only the function at the mean. It misses the trace of M times P. In our first example, that was the "
               "missing zero point two zero.")
        with self.S(txt, cite="M&C §12.3.7.2, p. 467, Table 12.3; Ebeigbe et al. 2021, §II.A, p. 3, Eq. (9)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(b2[0:2]), b2[2].animate.move_to([0, -0.85, 0]), GrowFromCenter(br1), FadeIn(brl),
                      run_time=1.2)
            self.at(t, T[1][0])
            self.play(GrowFromCenter(br2), FadeIn(brl2), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ex), run_time=1.0)

        d8 = VGroup(Text("the variance of a quadratic:", font_size=TX, color=WHITE),
                    Text("exact only for some α, β, κ", font_size=TX, color=WHITE),
                    Text("which ones? derivation D8", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(d8, CX1 - CX0 - 0.6)
        d8.move_to([0, -1.25, 0])
        txt = ("The variance of a quadratic is another story. It is exact only for some parameter choices. Find out which in "
               "derivation D eight.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 5, Eq. (7) (checked numerically)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(ex), FadeOut(b2[2]), FadeIn(d8[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(d8[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(d8[2]), run_time=1.0)

        key = VGroup(Text("linear: exact", font_size=TX, color=OKC),
                     Text("quadratic: the mean is exact", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        key.move_to([0, -1.25, 0])
        txt = "Linear maps are exact. For a quadratic, the mean is exact, and the EKF misses the trace term."
        with self.S(txt, cite="Luo et al. 2010, §3.1, p. 6, Eq. (5); Ebeigbe et al. 2021, §II.A, p. 3, Eqs. (9)–(10)",
                    tone="key") as t:
            self.seq(t, [([FadeOut(d8), FadeIn(key)], 1.0), (Indicate(VGroup(br2, brl2), color=BAD, scale_factor=1.05), 1.2)])

    # ==================================================================
    # 5 · The UKF update
    # ==================================================================
    def upd_eq(self):
        l1 = MathTex(r"S = P_{zz} + R,\qquad K = P_{xz}\,S^{-1}", font_size=MS, color=WHITE)
        l2a = MathTex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K(\mathbf z - \hat{\mathbf z})", font_size=MS, color=WHITE)
        l2b = MathTex(r"P^+ = P^- - K S K^T", font_size=MS, color=WHITE)
        eq = VGroup(l1, VGroup(l2a, l2b).arrange(RIGHT, buff=0.9)).arrange(DOWN, buff=0.3)
        self.fitw(eq, CX1 - CX0 - 0.4)
        eq.move_to([0, -2.35, 0])
        return eq

    def ch_update(self):
        hd = self.heading("5 · The UKF update")
        Ox = np.array([-3.5, 0.85, 0])
        kx = 0.0105
        Oz = np.array([3.0, 0.85, 0])
        kr, kt = 0.019, 0.13                    # scene units per metre of range and per degree of bearing
        D = np.diag([kr, kt * 180 / np.pi])

        def pz(z):
            return Oz + to3(D @ (np.asarray(z) - ZH6))

        def ellz(m, P, col, sw=6):
            return polyline(ellipse_pts(Oz, D @ (m - ZH6), D @ P @ D, 1.0), col, sw)
        px = lambda x: Ox + kx * to3(x - XM6)
        ex0 = ellipse(Ox, np.zeros(2), P6, kx, color=BC, sw=6)
        xs = VGroup(*[sdot(px(x)) for x in X6])
        xl = Text("state: position", font_size=TS, color=NC).move_to(Ox + np.array([0, 1.6, 0]))
        zl = Text("range and bearing", font_size=TS, color=NC).move_to(Oz + np.array([0, 1.6, 0]))
        hz = ok(arrow2([-1.6, 1.85, 0], [0.4, 1.85, 0], WHITE, 6, 0.22))
        hzl = MathTex(r"h", font_size=MS, color=WHITE).next_to(hz, DOWN, buff=0.1)
        zs = VGroup(*[sdot(pz(z)) for z in Zp6])
        zh = sdot(pz(ZH6), EC, 0.14)
        zhl = MathTex(r"\hat{\mathbf z}", font_size=MS, color=EC).next_to(pz(ZH6), UP, buff=0.12).shift(0.25 * RIGHT)
        ezz = ellz(ZH6, PZZ6, EC, 6)
        es = ellz(ZH6, S6, WHITE, 5)
        for e_ in (ezz, es, ex0):
            assert e_.points[:, 1].max() < 2.3 and e_.points[:, 1].min() > -0.6 and e_.points[:, 0].max() < CX1
        sl = MathTex(r"S", font_size=MS, color=WHITE).next_to(es, RIGHT, buff=0.15)
        txt = ("Now let's build the filter. Take sigma points from the prior, and push them through h. Their weighted sums give "
               "the predicted measurement, z hat, its covariance, and the cross covariance with the state. Add R, and you get "
               "S.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, p. 6, Eqs. (8)–(9); Markley et al. 2005, §VI, pp. 17–18, "
                              "Eqs. (91)–(93)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(ex0), FadeIn(xl), FadeIn(zl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(xs, scale=0.5), GrowArrow(hz), FadeIn(hzl), run_time=1.2)
            self.play(TransformFromCopy(xs, zs), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(zh), FadeIn(zhl), Create(ezz), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(es), FadeIn(sl), run_time=1.2)

        eq = self.upd_eq()
        zz = sdot(pz(Z6), WHITE, 0.13)
        zzl = MathTex(r"\mathbf z", font_size=MS, color=WHITE).next_to(pz(Z6), LEFT, buff=0.32)
        inn = ok(arrow2(pz(ZH6), pz(Z6), EC, 5, 0.2))
        xn = sdot(px(XP6), EC, 0.13)
        exn = ellipse(Ox, XP6 - XM6, PP6, kx, color=EC, sw=7)
        mv = ok(arrow2(px(XM6), px(XP6), EC, 5, 0.2))
        txt = ("The gain is the cross covariance, times S inverse. The state moves by the gain, times the innovation. And P "
               "shrinks by K, times S, times K transposed.")
        with self.S(txt, cite="Markley et al. 2005, §VI, p. 17, Eqs. (88a)–(88b); Vedvik & Karlgaard 2024, §2.1, p. 6, "
                              "Eq. (10)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eq[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(zz), FadeIn(zzl), GrowArrow(inn), run_time=1.0)
            self.play(FadeIn(eq[1][0]), GrowArrow(mv), FadeIn(xn), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(eq[1][1]), Create(exn), xs.animate.set_opacity(0.3), run_time=1.5)

        q = Text("h linear: what is this update?", font_size=TX, color=EC)
        self.fitw(q, CX1 - CX0 - 0.6)
        q.move_to([0, -0.95, 0])
        with self.S("Time for a quick check. If h is linear, what does this update become?", tone="question") as t:
            self.seq(t, [(FadeIn(q), 1.0)])
        self.wait(QPAUSE)

        a = Text("exactly the Kalman filter of Module 5", font_size=TX, color=OKC)
        self.fitw(a, CX1 - CX0 - 0.6)
        a.move_to([0, -0.95, 0])
        txt = ("Exactly the Kalman filter of Module five. The sigma points then give the same S, and the same gain, as the "
               "linear filter.")
        with self.S(txt, cite="Luo et al. 2010, §3.1, p. 6, Eq. (5); M&C §12.3.7.1, p. 465, Table 12.1") as t:
            self.seq(t, [([FadeOut(q), FadeIn(a)], 1.0), (Indicate(eq[0], color=OKC, scale_factor=1.04), 1.3)])

        # time update and the angle trap
        tu = VGroup(Text("time update:", font_size=TX, color=GREY_B),
                    Text("points through f, then add Q", font_size=TX, color=WHITE),
                    Text("CV model linear: KF prediction exact", font_size=TX, color=OKC)).arrange(DOWN, buff=0.3)
        self.fitw(tu, CX1 - CX0 - 0.6)
        tu.move_to([0, 0.6, 0])
        txt = ("For the time update, push the points through f, and add Q. Your constant velocity model is linear, so the "
               "Kalman prediction is already exact.")
        with self.S(txt, cite="Luo et al. 2010, §3.2.1, p. 9, Eq. (11b); p. 10, Eq. (14a)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tu[0:2])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tu[2]), run_time=1.0)

        Oa = np.array([-1.3, -0.3, 0])
        ra = 2.6
        ray = lambda ang, col, sw=6: ok(arrow2(Oa, Oa + ra * np.array([np.cos(ang), np.sin(ang), 0]), col, sw, 0.24))
        r1, r2 = ray(BR7[0], WHITE), ray(BR7[1], WHITE)
        l1 = MathTex(r"+170^\circ", font_size=MS, color=WHITE).move_to(Oa + np.array([-1.8, 0.95, 0]))
        l2 = MathTex(r"-170^\circ", font_size=MS, color=WHITE).move_to(Oa + np.array([-1.8, -0.95, 0]))
        rr = ray(RAW7, BAD, 7)
        rrl = VGroup(Text("raw average:", font_size=TX, color=BAD), MathTex(r"0^\circ", font_size=MS, color=BAD)
                     ).arrange(RIGHT, buff=0.2).next_to(Oa + ra * RIGHT, UP, buff=0.35)
        rg = ray(GOOD7, OKC, 9)
        rgl = Text("relative to a reference, wrapped: 180°", font_size=TX, color=OKC)
        self.fitw(rgl, CX1 - CX0 - 0.6)
        rgl.move_to([0, -2.4, 0])
        txt = ("Angles need care again. Take two bearings, plus and minus one hundred seventy degrees. Their raw "
               "average is zero, the opposite direction. Average relative to a reference angle instead, and wrap every "
               "residual.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(r1), GrowArrow(r2), FadeIn(l1), FadeIn(l2)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(rr), FadeIn(rrl), run_time=1.2)
            self.at(t, T[3][0])
            self.play(GrowArrow(rg), FadeIn(rgl), run_time=1.2)

        key = VGroup(Text("the standard Kalman form;", font_size=TX, color=EC),
                     Text("the moments come from the points", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(key, CX1 - CX0 - 0.6)
        key.move_to([0, 0.4, 0])
        eq2 = self.upd_eq()
        txt = "The update keeps the standard Kalman form. Only the predicted moments come from the sigma points."
        with self.S(txt, cite="Markley et al. 2005, §I, p. 2", tone="key") as t:
            self.swap([FadeIn(key), FadeIn(eq2)], keep=[hd], rt=1.0)

    # ==================================================================
    # 6 · Cost and limits
    # ==================================================================
    def ch_limits(self):
        hd = self.heading("6 · Cost and limits")
        c1 = chip("1 Cholesky factor per update", WHITE, w=7.4, h=0.85)
        c2 = chip("2n + 1 calls of h per update", WHITE, w=7.4, h=0.85)
        c3 = chip("no Jacobians", OKC, w=7.4, h=0.85)
        c4 = chip("not differentiable? fine", OKC, w=7.4, h=0.85)
        grid = VGroup(c1, c2, c3, c4).arrange(DOWN, buff=0.25)
        self.fitw(grid, CX1 - CX0 - 0.4)
        grid.move_to([0, 0.35, 0])
        assert grid.get_top()[1] < CY1 and grid.get_bottom()[1] > CY0
        txt = ("Here is what it costs. Per update, one Cholesky factor, and two n plus one calls of h. In return, you need no "
               "Jacobians at all. It even works for functions that are not differentiable.")
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §2.1, pp. 5–6, Eqs. (4), (8); Markley et al. 2005, §I, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(c1)], rt=1.0)
            self.at(t, T[1][0] + 0.4 * (T[1][1] - T[1][0]))
            self.play(FadeIn(c2), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(c3), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(c4), run_time=0.9)

        Og = np.array([-5.9, -2.5, 0])
        kxg, kyg = 0.66, 6.0
        Pg = lambda x, y: Og + np.array([kxg * (x + 4.0), kyg * y, 0])
        assert Pg(4.0, 0)[0] < SPLIT - 0.3 and Pg(0, MIX8.max())[1] < 0.2
        gbase = ok(Line(Pg(-4.0, 0), Pg(4.0, 0), color=NC, stroke_width=4))
        mix = polyline([Pg(x, y) for x, y in zip(XG8, MIX8)], WHITE, 6)
        gau = polyline([Pg(x, y) for x, y in zip(XG8, GAU8)], EC, 6)
        gl = VGroup(Text("true: two peaks", font_size=TS, color=WHITE),
                    Text("one Gaussian,", font_size=TS, color=EC),
                    Text("same mean and P", font_size=TS, color=EC)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        self.fitw(gl, RW - 0.2)
        gl.move_to([RX, 0.6, 0])
        nxt = VGroup(Text("next steps: particle filters,", font_size=TS, color=WHITE),
                     Text("Gaussian sum filters", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        self.fitw(nxt, RW - 0.2)
        nxt.move_to([RX, -1.0, 0])
        txt = ("But it still rests on a Gaussian. When the true distribution has two peaks, heavy tails, or a strong skew, a "
               "mean and a covariance are not enough. Particle filters are the next step. Gaussian sum filters are another.")
        with self.S(txt, cite="Markley et al. 2005, §I, p. 2; Luo et al. 2010, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gbase), Create(mix)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(gau), FadeIn(gl), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(nxt), run_time=1.0)

        # attitude: the average of unit quaternions is shorter than one
        Oq = np.array([-3.4, -0.6, 0])
        rq = 2.0
        circ = ok(Circle(radius=rq, color=NC, stroke_width=4).move_to(Oq))
        qa = ok(arrow2(Oq, Oq + rq * to3(Q9A), WHITE, 6, 0.24))
        qb = ok(arrow2(Oq, Oq + rq * to3(Q9B), WHITE, 6, 0.24))
        qm = ok(arrow2(Oq, Oq + rq * to3(Q9M), BAD, 8, 0.26))
        qml = MathTex(r"\|\bar q\| = %.2f" % np.linalg.norm(Q9M), font_size=MS, color=BAD)
        qml.move_to([RX, 0.9, 0])
        ql = VGroup(Text("two unit quaternions", font_size=TX, color=WHITE),
                    Text("(± 50° about one axis)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15).move_to([RX, 2.1, 0])
        fix = VGroup(Text("fix: a 3-component attitude", font_size=TX, color=OKC),
                     Text("error and a reset,", font_size=TX, color=OKC),
                     Text("as in the MEKF", font_size=TX, color=OKC)).arrange(DOWN, buff=0.15)
        self.fitw(fix, RW - 0.2)
        fix.move_to([RX, -1.0, 0])
        assert Oq[1] - rq > CY0 and Oq[1] + rq < CY1 and Oq[0] - rq > CX0
        txt = ("Attitude needs one more idea. A plain unscented filter averages quaternions. Here, the average of two unit "
               "quaternions has length zero point nine one, not one.")
        with self.S(txt, cite="Markley et al. 2005, §I, p. 2; §VI, p. 18") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(circ), FadeIn(ql)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(qa), GrowArrow(qb), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(qm), FadeIn(qml), run_time=1.2)

        txt = ("Again, the fix is the idea of the MEKF. Crassidis and Markley used a three-component attitude error, and a reset, "
               "inside an unscented filter.")
        with self.S(txt, cite="Markley et al. 2005, §VI, p. 18, Eqs. (94)–(95)") as t:
            self.seq(t, [(FadeIn(fix), 1.2)])

        # quick check: large initial errors
        Ob = np.array([-5.6, -0.15, 0])
        kh = 1.25
        bar_e = ok(Rectangle(width=kh * 8.0 * 0.97, height=0.7, stroke_width=0, fill_color=BC, fill_opacity=0.85))
        bar_e.move_to(Ob + np.array([kh * 8.0 * 0.97 / 2, 0.7, 0]))
        bar_u = ok(Rectangle(width=kh * 0.5, height=0.7, stroke_width=0, fill_color=EC, fill_opacity=0.9))
        bar_u.move_to(Ob + np.array([kh * 0.5 / 2, -0.6, 0]))
        assert bar_e.get_right()[0] < CX1
        bl = VGroup(Text("EKF: almost 8 h", font_size=TX, color=BC).next_to(bar_e, UP, buff=0.15).align_to(bar_e, LEFT),
                    Text("unscented: under 30 min", font_size=TX, color=EC).next_to(bar_u, RIGHT, buff=0.3))
        cap = VGroup(Text("time to an error below 0.1°", font_size=TS, color=GREY_B),
                     Text("simulation: initial errors −50°, 50°, 160°", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(cap, CX1 - CX0 - 0.6)
        cap.move_to([0, -2.0, 0])
        small = Text("small initial errors: both agree within 1 µrad", font_size=TS, color=WHITE)
        self.fitw(small, CX1 - CX0 - 0.6)
        small.move_to([0, -2.75, 0])
        qq = Text("far-off start: which converges first?", font_size=TX, color=EC)
        self.fitw(qq, CX1 - CX0 - 0.6)
        qq.move_to([0, 1.9, 0])
        with self.S("Time for a quick check. The initial attitude is far off. Which filter converges first?",
                    tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        txt = ("In their simulation, the errors started at minus fifty, fifty, and one hundred sixty degrees. The EKF took "
               "almost eight hours to get below a tenth of a degree. The unscented filter took under thirty minutes. With small "
               "initial errors, the two agreed to within one millionth of a radian.")
        with self.S(txt, cite="Markley et al. 2005, §VI, p. 19; M&C §6.2.5, Example 6.2, p. 263") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(cap), run_time=1.0)
            self.at(t, T[1][0])
            self.play(GrowFromEdge(bar_e, LEFT), FadeIn(bl[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(GrowFromEdge(bar_u, LEFT), FadeIn(bl[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(small), run_time=1.0)

        key = VGroup(Text("helps with a bending model and a poor start;", font_size=TX, color=EC),
                     Text("still one Gaussian", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        self.fitw(key, CX1 - CX0 - 0.6)
        key.move_to([0, 0.4, 0])
        txt = "It helps with a bending model, and with a poor start. But it still rests on one Gaussian."
        with self.S(txt, cite="Vedvik & Karlgaard 2024, §1, p. 3; §4, p. 26; Markley et al. 2005, §I, p. 2; §VI, p. 19",
                    tone="key") as t:
            self.swap([FadeIn(key)], keep=[hd], rt=1.0)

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
            return mob.move_to([x0 + cw / 2, y0 + 0.47, 0])

        def two(a, b, col=WHITE):
            return VGroup(Text(a, font_size=TS, color=col), Text(b, font_size=TS, color=col)).arrange(DOWN, buff=0.1)
        # 1: parabola and three points
        c = mid(0) + np.array([-1.2, -0.85, 0])
        kx, ky = 0.95, 0.27
        g = VGroup(polyline([c + np.array([kx * x, ky * x ** 2, 0]) for x in np.linspace(0, 2.5, 60)], WHITE, 5),
                   *[sdot(c + np.array([kx * x, ky * x ** 2, 0]), EC, 0.08) for x in X1])
        out.append(VGroup(g, cap(0, two("approximate the", "distribution"))))
        # 2: ellipse with five points
        c = mid(1)
        kk = 0.36
        g = VGroup(ellipse(c, M2, P2, kk, n_sig=np.sqrt(3), color=BC, sw=5),
                   *[sdot(c + kk * to3(x), EC, 0.08) for x in X2])
        out.append(VGroup(g, cap(1, two("2n + 1 points", "from Cholesky"))))
        # 3: banana with the unscented ellipse
        c = mid(2) + np.array([-0.1, 0.0, 0])
        kb = 0.0014
        S0 = c - R5 * kb * RIGHT + 0.0 * UP
        vis = np.abs(PTS5[:, 1]) * kb < 0.8
        g = VGroup(cloud(S0, PTS5[vis], kb, r=0.025, color=WHITE, opacity=0.7),
                   ellipse(S0, UM5, UP5, kb, color=EC, sw=5))
        out.append(VGroup(g, cap(2, two("the points", "follow the bend"))))
        # 4: linear exact, quadratic mean exact
        c = mid(3)
        g = VGroup(Text("linear: exact", font_size=TS, color=OKC),
                   Text("quadratic:", font_size=TS, color=EC), Text("mean exact", font_size=TS, color=EC)
                   ).arrange(DOWN, buff=0.12).move_to(c)
        out.append(VGroup(g, cap(3, two("EKF misses", "tr(MP)", BAD))))
        # 5: the update
        c = mid(4)
        g = VGroup(MathTex(r"K = P_{xz} S^{-1}", font_size=MS, color=WHITE)).move_to(c)
        self.fitw(g, cw - 0.3)
        out.append(VGroup(g, cap(4, two("the Kalman form,", "moments by points"))))
        # 6: quaternion average inside the circle
        c = mid(5) + np.array([0, -0.15, 0])
        rr = 0.7
        g = VGroup(ok(Circle(radius=rr, color=NC, stroke_width=4).move_to(c)),
                   ok(arrow2(c, c + rr * to3(Q9A), WHITE, 5, 0.18)), ok(arrow2(c, c + rr * to3(Q9B), WHITE, 5, 0.18)),
                   ok(arrow2(c, c + rr * to3(Q9M), BAD, 6, 0.18)))
        out.append(VGroup(g, cap(5, two("still Gaussian;", "attitude: a reset"))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Approximate the distribution, not the function. Build two n plus one points from the Cholesky factor, with "
               "their weights. Push them through, and the points follow the bend. Linear maps are exact, and so is the mean "
               "of a quadratic. The update keeps the Kalman form. And the filter still rests on one Gaussian.")
        with self.S(txt, cite="Markley et al. 2005, §§I, VI; Vedvik & Karlgaard 2024, §2.1; Luo et al. 2010, Eq. (5); "
                              "Ebeigbe et al. 2021", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EC),
                     Text("three functions  ·  gnclab check m06.L5", font_size=TX, color=GREY_B),
                     Text("derive D8 on paper  ·  gnclab drill m06.L5", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for m_ in nxt:
            self.fitw(m_, CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the three functions, and run the lesson check. Then derive D eight on "
               "paper, and run the drill.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
