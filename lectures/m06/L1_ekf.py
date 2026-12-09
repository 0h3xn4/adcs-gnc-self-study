"""m06.L1 - Extended Kalman filter (animated lecture).

Built on the approved M01 lectures and the M05 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M05):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy/mpmath from the same values the narration uses
  (asserted below): a Gaussian pushed through y = x^2, the measurement of the notebook's first target state,
  one step of the constant-velocity model (simulated cloud against the Q integral), the central and one-sided
  difference errors over step sizes, the bearing of a target that crosses the -x axis and one update with
  the raw and the wrapped innovation, and the range/bearing "banana" with its average NEES;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m06.py, lesson m06 L1): the lecture never shows or speaks a row of the
range/bearing Jacobian, its formula or its numbers (derivation D1, drills g_range_row and g_bearing_row:
it says only that one row lies along the line of sight and one across, as the lesson does, and leaves which
is which to D1); the finite-difference test shows error curves only, never Jacobian entries. It never shows
an element of the discrete process noise Q of the constant-velocity model (derivation D2, drill g_cv_q: the
one-step cloud and its 2-sigma ellipse carry no numbers). It never computes a wrapped bearing innovation in
degrees (drill g_bearing_innovation: the rays carry no angle values; only "almost 2 pi" is said, as in the
lesson). It never gives the polar-to-Cartesian bias or a standard deviation of the banana as a number or a
formula (drills g_polar_mean_bias and g_polar_y_std: the histogram along the line of sight has no number
ticks); only average NEES values are shown. It works no scalar Kalman update with numbers (drill
g_scalar_update). Inside this file the reference Jacobian comes from mpmath's numerical derivative at 40
digits and every filter Jacobian from central differences; no analytic Jacobian or Q formula is written down.

Course conventions (lesson m06 L1): x = [p_x, p_y, v_x, v_y], sensor s, d = p - s, h = [range; atan2(d_y,
d_x)], bearing counter-clockwise from +x; predict x^- = f(x^+), P^- = F P^+ F^T + Q; update nu = z - h(x^-),
S = H P^- H^T + R, K = P^- H^T S^-1, Joseph form; NEES eps = e^T P^-1 e, e = x - x_hat. Every cited narration
block is listed in L1_ekf.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import quad_vec
from scipy.linalg import expm
from scipy.stats import chi2

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map)
import mpmath as mp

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
EC = YELLOW                       # the estimate, the mean, highlights
NC = GREY_B                       # axes, captions
BC = "#58c4dd"                    # the linearisation: tangent, Jacobians, covariance, ellipse
BAD = RED                         # wrong: raw innovation, overconfident
OKC = GREEN                       # right: wrapped innovation, the chi-square band

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)

# ----------------------------------------------------------------------------
# numbers (numpy/scipy/mpmath only); narration and screen use exactly these
# ----------------------------------------------------------------------------
def wrap(a):
    """Angle into [-pi, pi) (the lesson's rule)."""
    return (a + np.pi) % (2 * np.pi) - np.pi


def h_rb(x, s=np.zeros(2)):
    """The lesson's range/bearing measurement (course example)."""
    d = np.asarray(x[:2], float) - s
    return np.array([np.hypot(d[0], d[1]), np.arctan2(d[1], d[0])])


def jac_cd(fun, x, eps, wrap_rows=()):
    """Central differences, one column per state; the rows in wrap_rows are angle differences."""
    x = np.asarray(x, float)
    cols = []
    for j in range(len(x)):
        d = np.zeros(len(x))
        d[j] = eps
        c = fun(x + d) - fun(x - d)
        for i in wrap_rows:
            c[i] = wrap(c[i])
        cols.append(c / (2 * eps))
    return np.array(cols).T


def jac_fwd(fun, x, eps):
    x = np.asarray(x, float)
    cols = []
    for j in range(len(x)):
        d = np.zeros(len(x))
        d[j] = eps
        cols.append((fun(x + d) - fun(x)) / eps)
    return np.array(cols).T


# intro recap of M05 L4: average of M = 100 chi-square(2) NEES values per step (consistent filter) and four times
# that (a filter with P four times too small); the 95 % band of the lesson
_rng0 = np.random.default_rng(2)
M_R, N_R = 100, 40
LO_R, HI_R = chi2.ppf(0.025, 2 * M_R) / M_R, chi2.ppf(0.975, 2 * M_R) / M_R
assert f"{LO_R:.2f}" == "1.63" and f"{HI_R:.2f}" == "2.41"
AVG_OK = chi2.rvs(2, size=(N_R, M_R), random_state=_rng0).mean(1)
AVG_OVER = 4 * chi2.rvs(2, size=(N_R, M_R), random_state=_rng0).mean(1)
assert np.mean((AVG_OK > LO_R) & (AVG_OK < HI_R)) > 0.9 and np.all(AVG_OVER > HI_R)
P_R = np.array([[1.6, 0.7], [0.7, 0.9]])
E_R = np.array([1.25, -0.35])

# chapter 1: x ~ N(1, 0.45^2) pushed through y = x^2; tangent at x_hat = 1 is y = 2x - 1
MU1, SIG1 = 1.0, 0.45
_rng1 = np.random.default_rng(11)
XS1 = MU1 + SIG1 * _rng1.standard_normal(20000)
YS1 = XS1 ** 2
HB1 = 0.25
HE1 = np.arange(0.0, 5.0 + HB1 / 2, HB1)
HIST1 = np.histogram(YS1, HE1)[0] / (len(YS1) * HB1)
_mode = HE1[np.argmax(HIST1)] + HB1 / 2
assert _mode < MU1 ** 2 and YS1.mean() > MU1 ** 2                     # peak left of f(mean), long right tail
_skew = np.mean((YS1 - YS1.mean()) ** 3) / YS1.std() ** 3
assert _skew > 0.8                                                    # clearly not symmetric: not a bell
SLOPE1 = 2 * MU1                                                       # derivative of x^2 at x_hat (by hand: d/dx x^2)
assert abs((((MU1 + 1e-6) ** 2) - ((MU1 - 1e-6) ** 2)) / 2e-6 - SLOPE1) < 1e-6
assert abs(1.1 ** 2 - (MU1 ** 2 + SLOPE1 * 0.1)) < 0.011               # near x_hat the tangent fits within 0.01

# chapter 2: the notebook's first target state, sensor at the origin
X_NB = np.array([-600.0, 300.0, 10.0, -2.0])
Z_NB = h_rb(X_NB)
assert f"{Z_NB[0]:.1f}" == "670.8" and f"{np.degrees(Z_NB[1]):.1f}" == "153.4"
# one row of H along the line of sight, one across (checked with central differences, never shown)
_H = jac_cd(h_rb, X_NB, 1e-3)
_u = (X_NB[:2]) / np.linalg.norm(X_NB[:2])
_rows = sorted([abs(_H[0, :2] @ _u) / np.linalg.norm(_H[0, :2]), abs(_H[1, :2] @ _u) / np.linalg.norm(_H[1, :2])])
assert _rows[0] < 1e-6 and abs(_rows[1] - 1) < 1e-9
assert np.allclose(_H[:, 2:], 0.0)                                     # velocity does not enter h
# constant-velocity model, one axis, dt = 1 s, white acceleration density q = 1: Phi and the Q integral
DT2, Q2 = 1.0, 1.0
A_CV = np.array([[0.0, 1.0], [0.0, 0.0]])
G_CV = np.array([[0.0], [1.0]])
PHI2 = expm(A_CV * DT2)
QD2 = quad_vec(lambda s: expm(A_CV * s) @ G_CV @ G_CV.T * Q2 @ expm(A_CV.T * s), 0.0, DT2,
               epsabs=1e-13, epsrel=1e-12)[0]
assert QD2[0, 0] > 0.05 * QD2[1, 1] and QD2[0, 1] > 0                  # not zero in the position row
# the same step simulated directly: 400 substeps of white acceleration, 600 runs from p = v = 0
_rng2 = np.random.default_rng(2)
_ns, _nr = 400, 600
_dts = DT2 / _ns
_acc = _rng2.standard_normal((_nr, _ns)) * np.sqrt(Q2 / _dts)
_v = np.cumsum(_acc * _dts, axis=1)
_p = np.cumsum(np.concatenate([np.zeros((_nr, 1)), _v[:, :-1]], axis=1) * _dts, axis=1)
CLOUD2 = np.c_[_p[:, -1], _v[:, -1]]
assert np.abs(np.cov(CLOUD2.T) - QD2).max() < 0.15 * QD2[1, 1]       # the cloud matches the integral
assert np.mean(np.abs(CLOUD2[:, 0]) > 0.2) > 0.5                       # most runs moved the position

# chapter 3: finite differences at the notebook state; reference Jacobian from mpmath at 40 digits
mp.mp.dps = 40


def _h_ref(x):
    J = np.zeros((2, 4))
    funs = [lambda a, b: mp.sqrt(a * a + b * b), lambda a, b: mp.atan2(b, a)]
    for i, fun in enumerate(funs):
        J[i, 0] = float(mp.diff(lambda a: fun(a, mp.mpf(x[1])), mp.mpf(x[0])))
        J[i, 1] = float(mp.diff(lambda b: fun(mp.mpf(x[0]), b), mp.mpf(x[1])))
    return J


H_REF = _h_ref(X_NB)
assert np.abs(H_REF - _H).max() < 1e-9
EPS3 = 10.0 ** np.linspace(2, -12, 57)
ERR_C = np.array([np.abs(jac_cd(h_rb, X_NB, e) - H_REF).max() for e in EPS3])
ERR_F = np.array([np.abs(jac_fwd(h_rb, X_NB, e) - H_REF).max() for e in EPS3])
I_BEST = int(np.argmin(ERR_C))
EPS_BEST = EPS3[I_BEST]
assert 1e-3 <= EPS_BEST <= 3e-3                                        # "about two millimeters"
assert np.all(np.diff(np.log10(ERR_C[:I_BEST - 3])) < 0)               # big steps: falls steadily
assert ERR_C[-1] > 1e6 * ERR_C[I_BEST] and ERR_C[0] > 1e6 * ERR_C[I_BEST]   # grows again below the best step
assert ERR_F.min() > 100 * ERR_C.min()                                 # one-sided never gets as close
LOGE = np.log10(np.clip(ERR_C, 1e-13, None))
LOGF = np.log10(np.clip(ERR_F, 1e-13, None))
assert LOGE.min() > -12.5 and max(LOGE.max(), LOGF.max()) < 0.5

# chapter 4: a target crosses the -x axis; bearing over 100 s; one update with the raw and the wrapped innovation
P4_0, V4 = np.array([-600.0, 250.0]), np.array([2.0, -5.0])
T4 = np.linspace(0.0, 100.0, 401)
PATH4 = P4_0 + T4[:, None] * V4
BRG4 = np.arctan2(PATH4[:, 1], PATH4[:, 0])
_j = int(np.argmax(np.abs(np.diff(BRG4))))
assert BRG4[_j] > 3.0 and BRG4[_j + 1] < -3.0 and abs(T4[_j] - 50.0) < 0.5   # jumps from +pi to -pi at 50 s
assert np.sum(np.abs(np.diff(BRG4)) > 1.0) == 1
X4_TRUE = np.array([-500.0, -30.0, 2.0, -5.0])                         # just below the line
X4_PRED = np.array([-500.0, 30.0, 2.0, -5.0])                          # the prediction, just above
P4 = np.diag([20.0 ** 2, 20.0 ** 2, 2.0 ** 2, 2.0 ** 2])
R4 = np.diag([5.0 ** 2, np.radians(0.5) ** 2])
Z4 = h_rb(X4_TRUE)
NU_RAW = Z4 - h_rb(X4_PRED)
NU_WR = NU_RAW.copy()
NU_WR[1] = wrap(NU_RAW[1])
assert -2 * np.pi < NU_RAW[1] < -2 * np.pi + 0.2 and abs(NU_WR[1]) < 0.2   # almost -2 pi; wrapped: tiny
_H4 = jac_cd(h_rb, X4_PRED, 1e-3, wrap_rows=(1,))
_S4 = _H4 @ P4 @ _H4.T + R4
_K4 = P4 @ _H4.T @ np.linalg.inv(_S4)
X4_RAW = X4_PRED + _K4 @ NU_RAW
X4_WR = X4_PRED + _K4 @ NU_WR
JUMP_KM = np.linalg.norm(X4_RAW[:2] - X4_PRED[:2]) / 1000
assert f"{JUMP_KM:.0f}" == "3"                                         # "about three kilometers"
assert np.linalg.norm(X4_WR[:2] - X4_TRUE[:2]) < 10.0                  # wrapped: lands next to the truth
assert abs(X4_RAW[1] - X4_PRED[1]) > 0.95 * 1000 * JUMP_KM             # the jump is across the line of sight

# chapter 5: one fix at range r = 1000 m (sigma 5 m) on +x; bearing sigma 1 deg and 15 deg; 300 samples
R5, SR5 = 1000.0, 5.0
N5 = 300
LO5, HI5 = chi2.ppf(0.005, 2 * N5) / N5, chi2.ppf(0.995, 2 * N5) / N5   # 99 % band for the average of 300


def banana(sdeg, seed=1):
    rng = np.random.default_rng(seed)
    st = np.radians(sdeg)
    th = st * rng.standard_normal(N5)
    rr = R5 + SR5 * rng.standard_normal(N5)
    pts = np.c_[rr * np.cos(th), rr * np.sin(th)]
    Pl = np.diag([SR5 ** 2, (R5 * st) ** 2])          # linearised covariance at (r, 0): J diag(sr^2, st^2) J^T
    e = pts - np.array([R5, 0.0])
    ne = np.einsum("ki,ki->k", e, np.linalg.solve(Pl, e.T).T)
    return pts, Pl, float(ne.mean())


_Jp = jac_cd(lambda rt: np.array([rt[0] * np.cos(rt[1]), rt[0] * np.sin(rt[1])]), np.array([R5, 0.0]), 1e-4)
assert np.allclose(_Jp @ np.diag([SR5 ** 2, np.radians(15) ** 2]) @ _Jp.T,
                   np.diag([SR5 ** 2, (R5 * np.radians(15)) ** 2]), rtol=1e-6)   # Pl is the linearisation
PTS_S, PL_S, NEES_S = banana(1.0)
PTS_L, PL_L, NEES_L = banana(15.0)
assert LO5 < NEES_S < HI5 and f"{NEES_S:.1f}" == "1.8"                  # "about one point eight, inside"
assert NEES_L > 50 * HI5 and round(NEES_L, -1) == 120.0                # "about one hundred twenty"
MEAN_L = PTS_L.mean(0)
assert MEAN_L[0] < R5 - 3 * SR5 and abs(MEAN_L[1]) < 3 * R5 * np.radians(15) / np.sqrt(N5)   # inside the arc
ALONG_L = PTS_L[:, 0]
assert ALONG_L.std() > 5 * SR5                                         # far wider than the ellipse along the LOS
assert abs(PTS_S[:, 0].mean() - R5) < SR5 and PTS_S[:, 0].std() < 1.2 * SR5   # 1 deg: the straight ellipse fits
HB5 = 10.0
HE5 = np.arange(680.0, 1030.0 + HB5 / 2, HB5)
HIST5 = np.histogram(ALONG_L, HE5)[0] / (N5 * HB5)
assert np.all((ALONG_L > HE5[0]) & (ALONG_L < HE5[-1]))                 # the histogram shows every sample

# ----------------------------------------------------------------------------
# drawing helpers (as in M05 L1-L3)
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


def ellipse(O, m, P, k, n_sig=2.0, color=EC, sw=6):
    Sq = sqrt_cov(P)
    ts = np.linspace(0, 2 * np.pi, 121)
    return polyline([O + k * to3(m + n_sig * Sq @ np.array([np.cos(t), np.sin(t)])) for t in ts], color, sw)


def cloud(O, pts, k, r=0.04, color=TRUE_C, opacity=0.8):
    g = VGroup(*[Dot(O + k * to3(p), radius=r, color=color, fill_opacity=opacity) for p in pts])
    for d in g:
        d.audit_ok = True
    g.audit_ok = True
    return g


def axes2(O, xl, xr, yd, yu, xlab=None, ylab=None, col=NC, xlab_up=False):
    """Two axis arrows through O (scene coords), lengths in scene units, optional Text labels."""
    ax = VGroup(ok(arrow2(O + xl * LEFT, O + xr * RIGHT, col, 4, 0.18)),
                ok(arrow2(O + yd * DOWN, O + yu * UP, col, 4, 0.18)))
    labs = VGroup()
    if xlab:
        t = Text(xlab, font_size=TS, color=col)
        t.next_to(O + xr * RIGHT, UP if xlab_up else DOWN, buff=0.15).align_to(O + xr * RIGHT, RIGHT)
        labs.add(t)
    if ylab:
        t = Text(ylab, font_size=TS, color=col)
        t.next_to(O + yu * UP, RIGHT, buff=0.15).shift(0.2 * DOWN)
        labs.add(t)
    return ax, labs


def segments(xs, ys, color, sw=4, opacity=1.0, ymax=None):
    """A polyline split where it leaves [-ymax, ymax] (scene y values given relative to the axis)."""
    out, cur = VGroup(), []
    for x, y in zip(xs, ys):
        if ymax is not None and abs(y) > ymax:
            if len(cur) > 1:
                out.add(polyline(cur, color, sw, opacity))
            cur = []
        else:
            cur.append(np.array([x, y, 0.0]))
    if len(cur) > 1:
        out.add(polyline(cur, color, sw, opacity))
    out.audit_ok = True
    return out


def chip(text, color, w=2.2, h=0.95, fs=TX):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))



class Lecture(LectureScene):
    lecture_id = "m06.L1"
    title = "Extended Kalman filter"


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


    def construct(self):
        self.intro()
        self.ch_ekf()
        self.ch_rb()
        self.ch_fd()
        self.ch_wrap()
        self.ch_banana()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 6 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        rows = [("Gemini and Apollo era", "dozens of missions"), ("Space Shuttle", "well over 100 missions"),
                ("robotic missions", "numerous")]
        boxes = VGroup(*[ok(RoundedRectangle(width=11.6, height=0.95, corner_radius=0.15, stroke_color=BC, stroke_width=5,
                                             fill_color="#13253d", fill_opacity=1)) for _ in rows])
        boxes.arrange(DOWN, buff=0.3).move_to([0, 1.1, 0])
        cards = VGroup()
        for b, (a, c) in zip(boxes, rows):
            ta = Text(a, font_size=TX, color=WHITE).move_to(b).align_to(b, LEFT).shift(0.4 * RIGHT)
            tc = Text(c, font_size=TX, color=EC).move_to(b).align_to(b, RIGHT).shift(0.4 * LEFT)
            cards.add(VGroup(b, ta, tc))
        nofail = Text("no failure ever attributed to an EKF", font_size=40, color=OKC)
        self.fitw(nofail, CX1 - CX0 - 0.6)
        nofail.move_to([0, -1.45, 0])
        src = Text("source: NFBP (NASA, 2018), Editor's Preface", font_size=TS, color=GREY_B).move_to([0, -2.55, 0])
        txt = ("Welcome to Module six. NASA's navigation best practice report opens with a remarkable record. NASA "
               "navigators ran extended Kalman filters for dozens of missions in the Gemini and Apollo era, and for well "
               "over one hundred Shuttle missions. No failure was ever attributed to an EKF.")
        with self.S(txt, cite="NFBP, Editor's Preface, p. v") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[2][0] - 0.3))
            self.play(FadeOut(card), FadeIn(cards[0]), FadeIn(src), run_time=1.0)
            self.play(FadeIn(cards[1]), run_time=0.9)
            self.play(FadeIn(cards[2]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(nofail, shift=0.2 * UP), run_time=1.0)

        warn = VGroup(Text("but: no guaranteed convergence", font_size=40, color=BAD),
                      Text("the threat of divergence made attitude", font_size=TX, color=WHITE),
                      Text("engineers slow to adopt it at first", font_size=TX, color=WHITE),
                      Text("source: Markley and Crassidis, Ch. 1", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(warn, CX1 - CX0 - 0.6)
        warn.move_to([0, 0.1, 0])
        txt = ("Yet Markley and Crassidis add a warning. Unlike the linear filter, the EKF has no guaranteed convergence. "
               "At first, the threat of divergence made attitude engineers slow to adopt it. Today you see where that "
               "weakness comes from.")
        with self.S(txt, cite="M&C Ch. 1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(warn[0])], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(warn[1:]), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module six, lesson one. Module five gave you the linear Kalman filter, and tests of its honesty. "
               "Today you extend it to nonlinear models. Later in this module, the same idea estimates attitude.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Circumscribe(mods[4], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M05 L4 -------------------------------------------------------
        h_back = band_title("From Module 5, lesson 4")
        th = self.m05_thumbs()
        txt = ("First, a short look back. NEES measures the error in units of the covariance. Averaged over many runs, it "
               "must stay inside a chi square band. Above the band, the filter is overconfident.")
        with self.S(txt, cite="Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7), (11)–(14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · derive measurement Jacobians", font_size=TX),
            Text("and test them with finite differences", font_size=TX),
            Text("2 · build a range and bearing EKF", font_size=TX),
            Text("with correct angle innovations", font_size=TX),
            Text("3 · explain linearization error", font_size=TX),
            Text("and test consistency with NEES", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        for i_ in (1, 3, 5):
            goals[i_].shift(0.55 * RIGHT)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, you derive measurement Jacobians, and test them with finite "
               "differences. Second, you build a range and bearing filter, and you handle its angles correctly. Third, you "
               "explain linearization error, and test consistency with NEES.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["From KF to EKF", "Range and bearing", "Test the Jacobian", "Wrap the angle",
                        "When the line bends", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m05_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.15)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        c = mid(0)
        k = 0.85
        g = VGroup(ellipse(c, np.zeros(2), P_R, k, sw=6), Dot(c, radius=0.09, color=EC),
                   ok(arrow2(c, c + k * to3(E_R), WHITE, 6, 0.2)))
        out.append(VGroup(g, cap(0, MathTex(r"\epsilon = \mathbf e^T P^{-1}\mathbf e", font_size=MS))))

        def band_plot(c, vals, col):
            x0 = c[0] - 1.8
            kx, ky = 3.6 / (N_R - 1), 2.4 / (AVG_OVER.max() + 0.3)
            yb = c[1] - 1.3
            band = ok(Rectangle(width=3.6, height=ky * (HI_R - LO_R), stroke_width=0, fill_color=OKC, fill_opacity=0.4)
                      .move_to([c[0], yb + ky * (LO_R + HI_R) / 2, 0]))
            base = ok(Line([x0, yb, 0], [x0 + 3.6, yb, 0], color=NC, stroke_width=4))
            return VGroup(base, band, polyline([[x0 + kx * i, yb + ky * v, 0] for i, v in enumerate(vals)], col, 5))
        out.append(VGroup(band_plot(mid(1), AVG_OK, EC), cap(1, VGroup(
            Text("average NEES", font_size=TS), Text("inside the band", font_size=TS)).arrange(DOWN, buff=0.12))))
        out.append(VGroup(band_plot(mid(2), AVG_OVER, BAD), cap(2, VGroup(
            Text("above the band", font_size=TS, color=BAD), Text("overconfident", font_size=TS, color=BAD)
        ).arrange(DOWN, buff=0.12))))
        return out

    # ==================================================================
    # 1 · From KF to EKF
    # ==================================================================
    def parabola_plot(self, O, kx, ky, x0=-0.2, x1=2.45, straight=False):
        """y = x^2 (or its tangent at 1 when straight=True) in scene coordinates around origin O."""
        xs = np.linspace(x0, x1, 120)
        ys = 2 * MU1 * xs - MU1 ** 2 if straight else xs ** 2
        return polyline([O + np.array([kx * x, ky * y, 0]) for x, y in zip(xs, ys)], WHITE, 6)

    def ch_ekf(self):
        hd = self.heading("1 · From KF to EKF")
        # input bell -> y = x^2 -> output histogram (computed)
        Oa = np.array([-6.3, -1.4, 0])
        kxa, kya = 0.95, 2.1
        xa = np.linspace(-0.4, 2.4, 120)
        pdf_a = np.exp(-0.5 * ((xa - MU1) / SIG1) ** 2) / (SIG1 * np.sqrt(2 * np.pi))
        bell = polyline([Oa + np.array([kxa * (x + 0.4), kya * p, 0]) for x, p in zip(xa, pdf_a)], BC, 6)
        base_a = ok(Line(Oa, Oa + 2.8 * kxa * RIGHT, color=NC, stroke_width=4))
        cap_a = Text("input: a bell", font_size=TS, color=GREY_B).move_to(Oa + np.array([1.35, -0.55, 0]))
        arr = ok(arrow2([-3.15, 0.2, 0], [-1.55, 0.2, 0], WHITE, 6, 0.24))
        fl = MathTex(r"y = x^2", font_size=MS, color=WHITE).next_to(arr, UP, buff=0.2)
        Oc = np.array([-0.9, -1.4, 0])
        kxc, kyc = 1.38, 2.6
        bars = VGroup(*[ok(Rectangle(width=kxc * HB1 * 0.88, height=max(kyc * hh, 0.01), stroke_width=0, fill_color=WHITE,
                                     fill_opacity=0.7).move_to(Oc + np.array([kxc * (e0 + HB1 / 2), kyc * hh / 2, 0])))
                        for e0, hh in zip(HE1[:-1], HIST1)])
        assert kyc * HIST1.max() < 3.9 and Oc[0] + kxc * HE1[-1] < CX1
        base_c = ok(Line(Oc, Oc + kxc * HE1[-1] * RIGHT, color=NC, stroke_width=4))
        cap_c = Text("output: lopsided, no longer a bell", font_size=TS, color=GREY_B).move_to(
            Oc + np.array([kxc * 2.5, -0.55, 0]))
        txt = ("Many orbit and attitude problems use nonlinear models. Push a Gaussian through a curved function, and its "
               "shape changes. Let's compute it for y equals x squared.")
        with self.S(txt, cite="M&C §12.3.7.2, pp. 466–467") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(base_a), Create(bell), FadeIn(cap_a)], rt=1.2)
            self.at(t, T[1][0])
            self.play(GrowArrow(arr), FadeIn(fl), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(base_c), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.04),
                      run_time=1.8)
            self.play(FadeIn(cap_c), run_time=0.8)

        # the curve and its tangent at the estimate
        O = np.array([-6.0, -2.5, 0])
        kx, ky = 2.0, 0.82
        P = lambda x, y: O + np.array([kx * x, ky * y, 0])
        ax = VGroup(ok(arrow2(P(-0.25, 0), P(2.6, 0), NC, 4, 0.18)), ok(arrow2(P(0, -0.3), P(0, 6.3), NC, 4, 0.18)))
        curve = self.parabola_plot(O, kx, ky)
        cl = MathTex(r"y = f(x)", font_size=MS, color=WHITE).move_to(P(1.55, 5.6))
        dot = Dot(P(MU1, MU1 ** 2), radius=0.12, color=EC)
        tick = dashed(P(MU1, 0), P(MU1, MU1 ** 2), EC, 4)
        xl = MathTex(r"\hat x", font_size=MS, color=EC).next_to(P(MU1, 0), DOWN, buff=0.15)
        tan = polyline([P(x, 2 * MU1 * x - MU1 ** 2) for x in (0.3, 2.15)], BC, 7)
        near = polyline([P(x, x ** 2) for x in np.linspace(0.8, 1.2, 20)], EC, 12)
        tl = Text("tangent", font_size=TX, color=BC).move_to(P(2.45, 2.0))
        taylor = VGroup(Text("near the estimate:", font_size=TX, color=WHITE),
                        Text("almost a straight line", font_size=TX, color=EC),
                        Text("first-order Taylor series", font_size=TX, color=BC)).arrange(DOWN, buff=0.25)
        self.fitw(taylor, RW - 0.2)
        taylor.move_to([RX, 1.35, 0])
        txt = ("The extended Kalman filter makes one bet. Close to the current estimate, the curve is nearly a straight "
               "line. That line is the first order Taylor series.")
        with self.S(txt, cite="M&C §12.3.7.2, p. 467") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(curve), FadeIn(cl), FadeIn(dot), FadeIn(tick), FadeIn(xl)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(tan), FadeIn(tl), run_time=1.5)
            self.play(Create(near), FadeIn(taylor[0:2]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(taylor[2]), run_time=1.0)

        jac = VGroup(Text("its slopes: the Jacobians", font_size=TX, color=BC),
                     MathTex(r"F = \frac{\partial f}{\partial \mathbf x}\Big|_{\hat{\mathbf x}^+}", font_size=MT, color=BC),
                     MathTex(r"H = \frac{\partial h}{\partial \mathbf x}\Big|_{\hat{\mathbf x}^-}", font_size=MT, color=BC)
                     ).arrange(DOWN, buff=0.35)
        self.fitw(jac, RW - 0.2)
        jac.move_to([RX, -1.3, 0])
        txt = ("Its slopes are the Jacobians. F is the derivative of the motion model f, at the last estimate. H is the "
               "derivative of the measurement model h, at the predicted state.")
        with self.S(txt, cite="M&C §12.3.7.2, p. 467, Table 12.3") as t:
            T = self.sent_times(t, txt)
            self.play(taylor.animate.shift(0.25 * UP), FadeIn(jac[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(jac[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(jac[2]), run_time=1.0)

        # the table
        def cell(*lines, col):
            return VGroup(*[MathTex(s, font_size=MS, color=col) for s in lines]).arrange(DOWN, buff=0.25)
        hm = Text("mean: f and h", font_size=TX, color=EC)
        hc = VGroup(Text("covariance and gain:", font_size=TX, color=BC), Text("F and H", font_size=TX, color=BC)).arrange(DOWN, buff=0.1)
        r1 = Text("predict", font_size=TX, color=WHITE)
        r2 = Text("update", font_size=TX, color=WHITE)
        c11 = cell(r"\hat{\mathbf x}^- = f(\hat{\mathbf x}^+)", col=EC)
        c12 = cell(r"P^- = F P^+ F^T + Q", col=BC)
        c21 = cell(r"\boldsymbol\nu = \mathbf z - h(\hat{\mathbf x}^-)", r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\boldsymbol\nu",
                   col=EC)
        c22 = cell(r"S = H P^- H^T + R", r"K = P^- H^T S^{-1}", col=BC)
        xs_ = [-4.9, -1.3, 3.6]
        ys_ = [2.2, 0.9, -1.3]
        for m, (i, j) in zip([hm, hc, r1, r2, c11, c12, c21, c22],
                             [(0, 1), (0, 2), (1, 0), (2, 0), (1, 1), (1, 2), (2, 1), (2, 2)]):
            m.move_to([xs_[j], ys_[i], 0])
        grid = VGroup(ok(Line([-6.4, 1.65, 0], [6.4, 1.65, 0], color=NC, stroke_width=4)),
                      ok(Line([-6.4, 0.1, 0], [6.4, 0.1, 0], color=NC, stroke_width=4)),
                      ok(Line([1.1, 2.7, 0], [1.1, -2.6, 0], color=NC, stroke_width=4)))
        txt = ("Here is the whole rule. The mean goes through the real functions, f and h. The covariance and the gain use "
               "the Jacobians.")
        with self.S(txt, cite="M&C §12.3.7.2, p. 467, Table 12.3; §12.3.7.1, p. 466, Eq. (12.131)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(grid), FadeIn(r1), FadeIn(r2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hm), FadeIn(c11), FadeIn(c21), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(hc), FadeIn(c12), FadeIn(c22), run_time=1.2)

        with self.S("In plain words, the estimate rides the curve. Its uncertainty rides the tangent line.",
                    tone="plain") as t:
            self.seq(t, [(Indicate(VGroup(c11, c21), color=EC, scale_factor=1.05), 1.3),
                         (Indicate(VGroup(c12, c22), color=BC, scale_factor=1.05), 1.3)])

        jos = VGroup(Text("covariance update: the Joseph form", font_size=TX, color=WHITE),
                     MathTex(r"P^+ = (I - KH)\,P^-\,(I - KH)^T + K R K^T", font_size=MT, color=BC),
                     Text("valid for any gain K", font_size=TX, color=WHITE),
                     MathTex(r"\text{optimal } K:\ \ P^+ = (I - KH)\,P^-", font_size=MS, color=GREY_B),
                     Text("numerical problems? Use the Joseph form.", font_size=TX, color=EC)).arrange(DOWN, buff=0.35)
        self.fitw(jos, CX1 - CX0 - 0.6)
        jos.move_to([0, 0.0, 0])
        txt = ("For the covariance update, use the Joseph form. It is valid for any gain, and with the optimal gain it "
               "equals the short form. Markley and Crassidis suggest it when numerical problems are a concern. Numerical "
               "errors can make a covariance lose its positive definiteness.")
        with self.S(txt, cite="M&C §12.3.7.1, pp. 464–465, Eqs. (12.124), (12.127); §12.3.7.4, p. 468") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(jos[0]), FadeIn(jos[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(jos[2]), FadeIn(jos[3]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(jos[4]), run_time=1.0)

        sq = VGroup(Text("square root filters: always positive definite", font_size=TS, color=GREY_B),
                    Text("but typically 50–150 % more computing time", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(sq, CX1 - CX0 - 0.6)
        sq.move_to([0, -2.55, 0])
        txt = ("Square root filters go one step further. They guarantee a positive definite covariance, but they typically need "
               "between fifty and one hundred fifty percent more computing time.")
        with self.S(txt, cite="M&C §12.3.7.4, p. 469") as t:
            self.seq(t, [(FadeIn(sq), 1.0)])

        # quick check: linear models
        O2 = np.array([-5.9, -2.5, 0])
        P2 = lambda x, y: O2 + np.array([kx * x, ky * y, 0])
        ax2 = VGroup(ok(arrow2(P2(-0.25, 0), P2(2.6, 0), NC, 4, 0.18)), ok(arrow2(P2(0, -0.3), P2(0, 6.3), NC, 4, 0.18)))
        curve2 = self.parabola_plot(O2, kx, ky)
        tan2 = polyline([P2(x, 2 * MU1 * x - MU1 ** 2) for x in (0.3, 2.15)], BC, 7)
        dot2 = Dot(P2(MU1, MU1 ** 2), radius=0.12, color=EC)
        q = VGroup(Text("f and h linear:", font_size=TX, color=EC),
                   Text("what is the EKF then?", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        q.move_to([RX, 1.2, 0])
        with self.S("Time for a quick check. Suppose f and h are linear. What does the EKF become?",
                    tone="question") as t:
            self.swap([FadeIn(ax2), FadeIn(curve2), FadeIn(tan2), FadeIn(dot2), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        lin = self.parabola_plot(O2, kx, ky, x0=0.25, x1=2.15, straight=True)
        lin.set_stroke(WHITE, 6)
        ans = VGroup(Text("the Kalman filter of Module 5", font_size=TX, color=WHITE),
                     MathTex(r"f = \Phi\mathbf x\ \Rightarrow\ F = \Phi", font_size=MS, color=BC),
                     MathTex(r"h = H\mathbf x\ \Rightarrow\ \text{Jacobian} = H", font_size=MS,
                             color=BC)).arrange(DOWN, buff=0.3)
        for m_ in ans:
            self.fitw(m_, RW - 0.2)
        ans.move_to([RX, -1.0, 0])
        txt = ("The Kalman filter of Module five. Each Jacobian is then just the model matrix, so the tangent line and the "
               "curve are the same.")
        with self.S(txt, cite="M&C §12.3.7.1, p. 465, Table 12.1; §12.3.7.2, p. 467, Table 12.3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ans[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Transform(curve2, lin), FadeIn(ans[1:]), run_time=2.0)

        key = VGroup(Text("the linear filter,", font_size=TX, color=EC),
                     Text("on tangent lines that move", font_size=TX, color=EC),
                     Text("with the estimate", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        self.fitw(key, RW - 0.2)
        key.move_to([RX, -1.5, 0])
        txt = "The EKF is the linear filter, run on tangent lines that move with every new estimate."
        with self.S(txt, cite="M&C §12.3.7.2, p. 467", tone="key") as t:
            self.seq(t, [(FadeOut(q), 0.6), (ans.animate.shift(1.5 * UP), 0.8), (FadeIn(key), 1.0)])

    # ==================================================================
    # 2 · Range and bearing
    # ==================================================================
    def ch_rb(self):
        hd = self.heading("2 · Range and bearing")
        S2 = np.array([-1.3, -1.6, 0])
        k2 = 0.0065
        tgt = S2 + k2 * to3(X_NB[:2])
        assert tgt[0] > CX0 + 0.5 and tgt[1] < CY1 - 0.5
        sen = Dot(S2, radius=0.13, color=WHITE)
        sl = MathTex(r"\mathbf s", font_size=MS, color=WHITE).next_to(sen, DOWN, buff=0.15)
        xax = dashed(S2, S2 + 1.15 * RIGHT, NC, 4)
        tg = Dot(tgt, radius=0.13, color=EC)
        tgl = MathTex(r"\mathbf p", font_size=MS, color=EC).move_to(tgt + 0.62 * np.array([0.31, -0.95, 0]))
        vel = ok(arrow2(tgt, tgt + 0.09 * to3(X_NB[2:]), EC, 6, 0.2))
        los = ok(Line(S2, tgt, color=WHITE, stroke_width=5))
        u = (tgt - S2) / np.linalg.norm(tgt - S2)
        nrm = np.array([-u[1], u[0], 0])
        rl = MathTex(r"r", font_size=MS, color=WHITE).move_to((S2 + tgt) / 2 + 0.35 * nrm)
        arc = ok(Arc(radius=0.7, start_angle=0, angle=Z_NB[1], arc_center=S2, color=EC, stroke_width=5))
        thl = MathTex(r"\theta", font_size=MS, color=EC).move_to(S2 + 1.05 * np.array([np.cos(Z_NB[1] / 2),
                                                                                         np.sin(Z_NB[1] / 2), 0]))
        txt = ("Here is the example of this lesson. A sensor sits at a fixed point, and a target moves in the plane. The sensor "
               "measures the range r, and the bearing theta, counterclockwise from the x axis.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sen), FadeIn(sl), FadeIn(tg), FadeIn(tgl), GrowArrow(vel)], rt=1.2)
            self.at(t, T[2][0])
            self.play(Create(los), FadeIn(rl), run_time=1.0)
            self.play(FadeIn(xax), Create(arc), FadeIn(thl), run_time=1.2)

        eqs = VGroup(MathTex(r"\mathbf x = [\,p_x,\ p_y,\ v_x,\ v_y\,]", font_size=MS, color=WHITE),
                     MathTex(r"h(\mathbf x) = \begin{bmatrix} \sqrt{d_x^2 + d_y^2} \\ \operatorname{atan2}(d_y, d_x)"
                             r"\end{bmatrix}", font_size=MS, color=WHITE),
                     MathTex(r"\mathbf d = \mathbf p - \mathbf s", font_size=MS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(eqs, RW - 0.2)
        eqs.move_to([RX, 1.15, 0])
        nb = VGroup(Text("notebook target:", font_size=TS, color=GREY_B),
                    MathTex(r"r = %.1f\ \text{m},\quad \theta = %.1f^\circ" % (Z_NB[0], np.degrees(Z_NB[1])),
                            font_size=MS, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(nb, RW - 0.2)
        nb.move_to([RX, -2.2, 0])
        txt = ("The state holds position and velocity. The measurement uses a square root and a two-argument arc "
               "tangent, and both are nonlinear. For your notebook's first target, that is a range of about six hundred "
               "seventy one meters, at a bearing of about one hundred fifty three degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eqs[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[1]), FadeIn(eqs[2]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(nb), run_time=1.0)

        along = dashed(tgt - 1.2 * u, tgt + 1.2 * u, BC, 5)
        across = dashed(tgt - 1.2 * nrm, tgt + 1.2 * nrm, BC, 5)
        rows = VGroup(VGroup(Text("rows of H:", font_size=TX, color=BC),
                             Text("one along the line of sight", font_size=TX, color=BC)).arrange(DOWN, buff=0.15),
                      Text("one across it", font_size=TX, color=BC),
                      Text("which is which? D1", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(rows, RW - 0.2)
        rows.move_to([RX, -1.85, 0])
        txt = ("The Jacobian H has one row for the range, and one for the bearing. Drawn on this picture, one row points "
               "along the line of sight, and the other across it. Find out which is which in derivation D one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rows[0])], keep=[hd, sen, sl, tg, tgl, vel, los, rl, arc, thl, xax, eqs], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(along), Create(across), FadeIn(rows[1]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(rows[2]), run_time=1.0)

        # the constant-velocity model: one step, many times
        Oq = np.array([-3.9, -0.25, 0])
        kq = 0.78
        axq = VGroup(ok(arrow2(Oq + 2.3 * LEFT, Oq + 2.4 * RIGHT, NC, 4, 0.18)),
                     ok(arrow2(Oq + 2.65 * DOWN, Oq + 2.85 * UP, NC, 4, 0.18)))
        axl = VGroup(Text("position", font_size=TS, color=NC).next_to(Oq + 2.4 * RIGHT, DOWN, buff=0.15).align_to(
            Oq + 2.4 * RIGHT, RIGHT), Text("velocity", font_size=TS, color=NC).next_to(Oq + 2.85 * UP, RIGHT, buff=0.15))
        XR = 2.6                                          # centre of the wider right column in this picture
        WR = CX1 - (Oq[0] + 2.7) - 0.2
        cvt = VGroup(Text("nearly constant velocity", font_size=TX, color=WHITE),
                     Text("noise: random acceleration", font_size=TX, color=WHITE),
                     Text("linear model: F is exact", font_size=TX, color=BC)).arrange(DOWN, buff=0.3)
        self.fitw(cvt, WR)
        cvt.move_to([XR, 1.4, 0])
        assert np.allclose(jac_cd(lambda x: PHI2 @ x, np.array([3.0, -1.0]), 1e-3), PHI2)   # F = Phi exactly
        txt = ("The target flies at nearly constant velocity. Random acceleration nudges only its velocity. This model is "
               "linear, so its F is exact.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axq), FadeIn(axl), FadeIn(cvt[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(cvt[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cvt[2]), run_time=1.0)

        vseg = dashed(Oq + kq * 2.0 * DOWN + 0.15 * RIGHT, Oq + kq * 2.0 * UP + 0.15 * RIGHT, BAD, 6)
        vlab = VGroup(Text("noise enters", font_size=TS, color=BAD), Text("the velocity", font_size=TS, color=BAD)
                      ).arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(Oq + kq * 1.6 * DOWN + 0.15 * RIGHT, RIGHT, buff=0.25)
        qq = VGroup(Text("after one step:", font_size=TX, color=EC),
                    Text("noise in the position?", font_size=TX, color=EC)).arrange(DOWN, buff=0.2)
        qq.move_to([XR, -1.0, 0])
        with self.S("Before I show it. Does the position get any noise during one step?", tone="question") as t:
            self.seq(t, [([Create(vseg), FadeIn(vlab), FadeIn(qq)], 1.2)])
        self.wait(PAUSE)

        pts = cloud(Oq, CLOUD2, kq, r=0.035, opacity=0.7)
        ell = ellipse(Oq, np.zeros(2), QD2, kq, color=BC, sw=6)
        assert np.abs(CLOUD2[:, 1]).max() * kq < 2.6 and np.abs(CLOUD2[:, 0]).max() * kq < 2.6
        integ = VGroup(MathTex(r"Q = \int_0^{\Delta t}\Phi(s)\,G q G^T\Phi(s)^T ds", font_size=MS, color=BC),
                       Text("position entry: derivation D2", font_size=TX, color=EC)).arrange(DOWN, buff=0.35)
        self.fitw(integ, WR)
        integ.move_to([XR, -1.2, 0])
        txt = ("Yes. Let's simulate one step many times. The velocity carries the noise into the position, so the cloud "
               "tilts. The integral from Module five gives exactly this ellipse, so Q is not zero in the position rows. "
               "Derive that entry yourself, in D two.")
        with self.S(txt, cite="M&C §6.2.4, p. 258, Eq. (6.84)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qq), FadeIn(pts), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeOut(vseg), FadeOut(vlab), Create(ell), FadeIn(integ[0]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(integ[1]), run_time=1.0)

    # ==================================================================
    # 3 · Test the Jacobian
    # ==================================================================
    def ch_fd(self):
        hd = self.heading("3 · Test the Jacobian")
        O = np.array([-5.4, -0.9, 0])
        kx, ky = 1.6, 1.1
        P = lambda x, y: O + np.array([kx * x, ky * y, 0])
        g = lambda x: 1.6 * np.sin(x)
        xs = np.linspace(0.15, 2.95, 100)
        curve = polyline([P(x, g(x)) for x in xs], WHITE, 6)
        x0, e = 1.0, 0.85
        d0 = Dot(P(x0, g(x0)), radius=0.11, color=EC)
        dm = Dot(P(x0 - e, g(x0 - e)), radius=0.1, color=WHITE)
        dp = Dot(P(x0 + e, g(x0 + e)), radius=0.1, color=WHITE)
        sl_sec = (g(x0 + e) - g(x0 - e)) / (2 * e)
        sec = polyline([P(x, g(x0) + sl_sec * (x - x0)) for x in (x0 - 0.95, x0 + 0.95)], EC, 6)
        sl_tan = 1.6 * np.cos(x0)
        tan = polyline([P(x, g(x0) + sl_tan * (x - x0)) for x in (x0 - 0.95, x0 + 0.95)], BC, 6)
        base = ok(Line(P(0, 0), P(3.1, 0), color=NC, stroke_width=4))
        lm = MathTex(r"x - \varepsilon", font_size=MS, color=WHITE).next_to(P(x0 - e, 0), DOWN, buff=0.15)
        lp = MathTex(r"x + \varepsilon", font_size=MS, color=WHITE).next_to(P(x0 + e, 0), DOWN, buff=0.15)
        ticks = VGroup(dashed(P(x0 - e, 0), P(x0 - e, g(x0 - e)), GREY_B, 4), dashed(P(x0 + e, 0), P(x0 + e, g(x0 + e)),
                                                                                  GREY_B, 4))
        sk = Text("sketch, large step", font_size=TS, color=GREY_B).move_to(P(0.6, 2.2) + 0.3 * (UP + LEFT))
        fdq = MathTex(r"\frac{\partial h}{\partial x_j} \approx \frac{h(\mathbf x + \varepsilon\,\mathbf e_j) - "
                      r"h(\mathbf x - \varepsilon\,\mathbf e_j)}{2\varepsilon}", font_size=MT, color=EC)
        self.fitw(fdq, CX1 - CX0 - 0.4)
        fdq.move_to([0, -2.35, 0])
        assert P(3.1, 0)[0] < SPLIT - 0.3 and P(x0, g(x0) + 0.95 * sl_tan)[1] < CY1
        txt = ("A hand derived H can hide a sign error. So test it against finite differences. Move one state a small "
               "step forward, and a small step back. Divide the change in h by twice the step.")
        with self.S(txt, cite="Vallado §10.4.1, p. 764, Eq. (10-17)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(base), Create(curve), FadeIn(d0), FadeIn(tan), FadeIn(sk)], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(dm), FadeIn(dp), FadeIn(ticks), FadeIn(lm), FadeIn(lp), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(sec), FadeIn(fdq), run_time=1.5)

        cmp_ = VGroup(Text("central: x + ε and x − ε", font_size=TX, color=EC),
                      Text("more accurate", font_size=TX, color=WHITE),
                      Text("one-sided: x + ε only", font_size=TX, color=WHITE),
                      Text("fewer function calls", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.25)
        self.fitw(cmp_, RW - 0.3)
        cmp_.move_to([RX, 0.9, 0])
        txt = ("Orbit determination uses the same trick. The orbit book of Module three uses the name central differencing. "
               "This method is more accurate than a one sided step. But it needs more runs of the model. For a six "
               "element orbit state, the book counts twelve trajectories.")
        with self.S(txt, cite="Vallado §10.4.1, pp. 763–764, Eq. (10-17); §10.6, p. 782") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(cmp_[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cmp_[1:]), run_time=1.2)

        q = Text("smaller step = better match?", font_size=40, color=EC)
        self.fitw(q, CX1 - CX0 - 0.6)
        q.move_to([0, 0.3, 0])
        with self.S("Before I show it. Does a smaller step always give a better match?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        # error of the central and the one-sided difference over the step size (computed)
        Ox, Oy = -4.9, -2.3
        kx3, ky3 = 10.6 / 14.0, 4.5 / 12.0
        Pp = lambda le, lr: np.array([Ox + kx3 * (le + 12.0), Oy + ky3 * (lr + 12.0), 0])
        ax3 = VGroup(ok(arrow2(Pp(-12.2, -12), Pp(2.4, -12), NC, 4, 0.18)), ok(arrow2(Pp(-12, -12.2), Pp(-12, 0.6), NC, 4, 0.18)))
        xt = VGroup(*[MathTex(r"10^{%d}" % v, font_size=MS, color=NC).next_to(Pp(v, -12), DOWN, buff=0.12)
                      for v in (-12, -8, -4, 0)])
        yt = VGroup(*[MathTex(r"10^{%d}" % v, font_size=MS, color=NC).next_to(Pp(-12, v), LEFT, buff=0.12)
                      for v in (-8, -4)])
        xlab = Text("step ε (m)", font_size=TS, color=NC).next_to(Pp(2.4, -12), UP, buff=0.15).align_to(Pp(2.4, -12), RIGHT)
        ylab = Text("Jacobian error", font_size=TS, color=NC).next_to(Pp(-12, 0.6), RIGHT, buff=0.35).shift(0.08 * UP)
        le = np.log10(EPS3)
        one = polyline([Pp(a, b) for a, b in zip(le, LOGF)], WHITE, 5)
        best = Dot(Pp(np.log10(EPS_BEST), LOGE[I_BEST]), radius=0.11, color=EC)
        bl = dashed(Pp(np.log10(EPS_BEST), LOGE[I_BEST]), Pp(np.log10(EPS_BEST), -4.6), EC, 4)
        blab = Text("best: about 2 mm", font_size=TX, color=EC).next_to(Pp(np.log10(EPS_BEST), -4.6), UP, buff=0.12)
        blab.align_to(Pp(np.log10(EPS_BEST), 0) + 0.15 * RIGHT, RIGHT)
        lc = Text("central", font_size=TX, color=EC).move_to(Pp(1.0, -8.0))
        lo_ = Text("one-sided", font_size=TX, color=WHITE).move_to(Pp(-0.4, -1.4))
        assert f"{EPS_BEST * 1000:.0f}" == "2"
        txt = ("Let's compute it at your notebook's target. Big steps give a poor match. Smaller steps help, down to about "
               "two millimeters. Below that, the error grows again. And the one sided step never gets as close.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax3), FadeIn(xt), FadeIn(yt), FadeIn(xlab), FadeIn(ylab)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            n2 = I_BEST + 1
            part1 = polyline([Pp(a, b) for a, b in zip(le[:n2], LOGE[:n2])], EC, 6)
            self.play(Create(part1), FadeIn(lc), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(best), Create(bl), FadeIn(blab), run_time=1.2)
            self.at(t, T[3][0])
            part2 = polyline([Pp(a, b) for a, b in zip(le[I_BEST:], LOGE[I_BEST:])], EC, 6)
            self.play(Create(part2), run_time=1.6)
            cen = VGroup(part1, part2)
            self.at(t, T[4][0])
            self.play(Create(one), FadeIn(lo_), run_time=1.6)

        key = Text("trust H only when central differences agree", font_size=TX, color=EC)
        self.fitw(key, CX1 - CX0 - 0.6)
        key.move_to([0.8, 2.5, 0])
        txt = "Trust a hand derived Jacobian only when central differences agree with it, over several step sizes."
        with self.S(txt, cite="Vallado §10.4.1, p. 764, Eq. (10-17)", tone="key") as t:
            self.seq(t, [([FadeOut(ylab), FadeIn(key)], 1.0), (Indicate(cen, color=EC, scale_factor=1.0), 1.3)])

    # ==================================================================
    # 4 · Wrap the angle
    # ==================================================================
    def ch_wrap(self):
        hd = self.heading("4 · Wrap the angle")
        S4 = np.array([-0.9, -0.3, 0])
        k4 = 0.0085
        Pw = lambda p: S4 + k4 * to3(p)
        sen = Dot(S4, radius=0.13, color=WHITE)
        sl = MathTex(r"\mathbf s", font_size=MS, color=WHITE).next_to(sen, DOWN, buff=0.15)
        negx = dashed(S4, S4 + 5.4 * LEFT, NC, 4)
        nxl = MathTex(r"-x", font_size=MS, color=NC).next_to(S4 + 5.4 * LEFT, DOWN, buff=0.15).shift(0.3 * RIGHT)
        path = dashed(Pw(PATH4[0]), Pw(PATH4[-1]), GREY_B, 4)
        assert Pw(PATH4[0])[0] > CX0 and Pw(PATH4[-1])[1] > CY0
        tr = ValueTracker(0.0)
        tgt = always_redraw(lambda: Dot(Pw(P4_0 + tr.get_value() * V4), radius=0.13, color=EC))
        tgt.audit_ok = True
        Ob = np.array([0.8, -0.3, 0])
        kxb, kyb = 5.4 / 100.0, 2.3 / np.pi
        Pb = lambda tt, b: Ob + np.array([kxb * tt, kyb * b, 0])
        axb = VGroup(ok(arrow2(Pb(0, 0), Pb(104, 0), NC, 4, 0.18)), ok(Line(Pb(0, -np.pi - 0.1), Pb(0, np.pi + 0.1),
                                                                            color=NC, stroke_width=4)))
        yl = VGroup(MathTex(r"\pi", font_size=MS, color=NC).next_to(Pb(0, np.pi), LEFT, buff=0.15),
                    MathTex(r"0", font_size=MS, color=NC).next_to(Pb(0, 0), LEFT, buff=0.15),
                    MathTex(r"-\pi", font_size=MS, color=NC).next_to(Pb(0, -np.pi), LEFT, buff=0.15))
        bands = VGroup(dashed(Pb(0, np.pi), Pb(100, np.pi), GREY_B, 4), dashed(Pb(0, -np.pi), Pb(100, -np.pi), GREY_B, 4))
        bl = Text("bearing", font_size=TS, color=NC).next_to(Pb(0, np.pi), UP, buff=0.2).shift(0.6 * RIGHT)
        tl = Text("time", font_size=TS, color=NC).next_to(Pb(104, 0), DOWN, buff=0.15).align_to(Pb(104, 0), RIGHT)
        seg1 = polyline([Pb(a, b) for a, b in zip(T4[:_j + 1], BRG4[:_j + 1])], WHITE, 6)
        seg2 = polyline([Pb(a, b) for a, b in zip(T4[_j + 1:], BRG4[_j + 1:])], WHITE, 6)
        jump = dashed(Pb(T4[_j], BRG4[_j]), Pb(T4[_j + 1], BRG4[_j + 1]), BAD, 5)
        jl = Text("jump", font_size=TX, color=BAD).next_to(Pb(T4[_j], 1.0), RIGHT, buff=0.25)
        txt = ("Now a trap that looks harmless. The two-argument arc tangent returns angles between minus pi and plus pi. Let's "
               "fly a target across the negative x axis, and plot its bearing.")
        with self.S(txt, cite="NumPy 2.5 documentation, arctan2, Returns") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sen), FadeIn(sl), FadeIn(negx), FadeIn(nxl), FadeIn(path), FadeIn(tgt)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(axb), FadeIn(yl), FadeIn(bands), FadeIn(bl), FadeIn(tl), run_time=1.2)
            self.at(t, T[2][0])
            self.play(tr.animate.set_value(T4[_j]), Create(seg1), run_time=2.4, rate_func=linear)

        txt = ("At the crossing, the bearing jumps from plus pi to minus pi. Nothing physical happened. Only the number "
               "wrapped around.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(jump), FadeIn(jl), run_time=1.0)
            self.play(tr.animate.set_value(100.0), Create(seg2), run_time=2.0, rate_func=linear)
            self.at(t, T[2][0])
            self.play(Indicate(jump, color=BAD, scale_factor=1.0), run_time=1.2)

        # the question: prediction just above the line, measurement just below
        S5 = np.array([2.2, -0.25, 0])
        k5 = 0.0095
        Pq = lambda p: S5 + k5 * to3(p)
        sen2 = Dot(S5, radius=0.13, color=WHITE)
        sl2 = MathTex(r"\mathbf s", font_size=MS, color=WHITE).next_to(sen2, DOWN, buff=0.15)
        negx2 = dashed(S5, S5 + 6.6 * LEFT, NC, 4)
        pp, pt = Pq(X4_PRED[:2]), Pq(X4_TRUE[:2])
        assert pp[0] > CX0 + 0.8
        ray_p = ok(Line(S5, pp, color=EC, stroke_width=6))
        ray_m = ok(Line(S5, pt, color=WHITE, stroke_width=6))
        dpred = Dot(pp, radius=0.12, color=EC)
        dtrue = Dot(pt, radius=0.12, color=WHITE)
        lpred = Text("prediction", font_size=TX, color=EC).next_to(pp, LEFT, buff=0.25).shift(0.35 * UP)
        lmeas = Text("measurement", font_size=TX, color=WHITE).next_to(pt, LEFT, buff=0.25).shift(0.35 * DOWN)
        qtxt = MathTex(r"\nu_\theta = z_\theta - h_\theta(\hat{\mathbf x}^-) = \ ?", font_size=MT, color=EC).move_to([2.9, 2.1, 0])
        txt = ("Here is a question for you. The prediction lies just above the line, and the measurement just below. "
               "How large is the raw bearing innovation?")
        with self.S(txt, tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.swap([FadeIn(sen2), FadeIn(sl2), FadeIn(negx2), Create(ray_p), FadeIn(dpred), FadeIn(lpred),
                       Create(ray_m), FadeIn(dtrue), FadeIn(lmeas)], keep=[hd], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(qtxt), run_time=1.0)
        self.wait(QPAUSE)

        a0 = np.arctan2(X4_PRED[1], X4_PRED[0])
        big = ok(Arc(radius=1.0, start_angle=a0, angle=NU_RAW[1], arc_center=S5, color=BAD, stroke_width=6))
        bigl = MathTex(r"\approx -2\pi", font_size=MT, color=BAD).move_to(S5 + np.array([1.85, -0.2, 0]))
        jdir = (X4_RAW[:2] - X4_PRED[:2]) / np.linalg.norm(X4_RAW[:2] - X4_PRED[:2])
        jend = pp + (2.55 - pp[1]) / jdir[1] * to3(jdir)
        jarr = ok(arrow2(pp, jend, BAD, 7, 0.28))
        jlab = VGroup(Text("one update:", font_size=TX, color=BAD),
                      Text("jumps about 3 km", font_size=TX, color=BAD)).arrange(DOWN, buff=0.15)
        jlab.next_to(jend, RIGHT, buff=0.3).shift(0.55 * DOWN)
        txt = ("Almost minus two pi, although the real error is tiny. Let's run one filter update with it. The estimate "
               "jumps about three kilometers away.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qtxt), Create(big), FadeIn(bigl), run_time=2.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(jarr), run_time=1.5)
            self.play(FadeIn(jlab), run_time=0.8)

        small = ok(Arc(radius=3.2, start_angle=a0, angle=NU_WR[1], arc_center=S5, color=OKC, stroke_width=7))
        dnew = Dot(Pq(X4_WR[:2]), radius=0.1, color=OKC)
        fix = VGroup(Text("wrap into [−π, π)", font_size=TX, color=OKC),
                     VGroup(Text("the update lands", font_size=TX, color=OKC),
                            Text("next to the truth", font_size=TX, color=OKC)).arrange(DOWN, buff=0.15)
                     ).arrange(DOWN, buff=0.2)
        self.fitw(fix, 6.0)
        fix.move_to([2.9, 2.0, 0])
        txt = ("One line of code fixes it. Wrap every angle innovation back into the range from minus pi to plus pi. Now the "
               "same update lands next to the truth.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(big), FadeOut(bigl), FadeOut(jarr), FadeOut(jlab), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(small), FadeIn(fix[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(dnew), FadeIn(fix[1]), run_time=1.2)

        with self.S("Wrap every angle innovation, before it reaches the filter.", tone="key") as t:
            self.seq(t, [(Indicate(small, color=OKC, scale_factor=1.0), 1.4)])

    # ==================================================================
    # 5 · When the line bends
    # ==================================================================
    def ch_banana(self):
        hd = self.heading("5 · When the line bends")
        S6 = np.array([-6.2, -0.15, 0])
        k6 = 0.0043
        sen = Dot(S6, radius=0.13, color=WHITE)
        sl = MathTex(r"\mathbf s", font_size=MS, color=WHITE).next_to(sen, DOWN, buff=0.15)
        los = dashed(S6, S6 + (R5 * k6 + 0.5) * RIGHT, NC, 4)
        rl = Text("range 1000 m ± 5 m", font_size=TS, color=WHITE).move_to(S6 + np.array([1.85, 0.45, 0]))
        cen = S6 + R5 * k6 * RIGHT
        assert cen[0] + 0.5 < SPLIT - 0.3

        vis = np.abs(PTS_L[:, 1]) * k6 < 2.65            # the same samples in both clouds (a few far ones cropped)
        assert np.sum(~vis) <= 8

        def pts_mob(pts):
            return cloud(S6, pts[vis], k6, r=0.035, color=WHITE, opacity=0.75)
        cs, cl_ = pts_mob(PTS_S), pts_mob(PTS_L)
        es = ellipse(S6, np.array([R5, 0.0]), PL_S, k6, color=BC, sw=6)
        el = ellipse(S6, np.array([R5, 0.0]), PL_L, k6, color=BC, sw=6)
        lab = VGroup(Text("samples: possible positions", font_size=TS, color=WHITE),
                     Text("blue: the EKF's ellipse (2σ)", font_size=TS, color=BC)).arrange(DOWN, aligned_edge=LEFT,
                                                                                        buff=0.2)
        self.fitw(lab, RW - 0.2)
        lab.move_to([RX, 2.2, 0])
        txt = ("Back to the bet from chapter one. The EKF assumes that the true state is close enough to the estimate, for "
               "the straight line to hold. Let's test it on one fix. The range is good to five meters, but the bearing is "
               "uncertain.")
        with self.S(txt, cite="M&C §12.3.7.2, p. 467") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sen), FadeIn(sl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(los), FadeIn(rl), run_time=1.2)

        s1 = Text("bearing error 1°", font_size=TX, color=EC).move_to([RX, 0.6, 0])
        # inset: the 1° cloud and its ellipse, magnified 6 times
        k_in = 6 * k6
        ic = np.array([RX, -1.55, 0])
        ibox = ok(Rectangle(width=3.0, height=3.0, stroke_color=GREY_B, stroke_width=4).move_to(ic))
        assert np.abs(PTS_S[:, 1]).max() * k_in < 1.45 and np.abs(PTS_S[:, 0] - R5).max() * k_in < 1.45
        ipts = cloud(ic - k_in * R5 * RIGHT, PTS_S, k_in, r=0.035, color=WHITE, opacity=0.75)
        iell = ellipse(ic - k_in * R5 * RIGHT, np.array([R5, 0.0]), PL_S, k_in, color=BC, sw=5)
        ilab = Text("×6", font_size=TS, color=GREY_B).next_to(ibox.get_corner(UR), DL, buff=0.12)
        mark = ok(Rectangle(width=0.45, height=0.6, stroke_color=GREY_B, stroke_width=4).move_to(cen))
        ins = VGroup(ibox, ipts, iell, ilab, mark)
        txt = ("With one degree of bearing error, the possible positions form a thin line. The straight ellipse of the EKF "
               "fits them well.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(cs), FadeIn(s1), FadeIn(lab[0]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(es), FadeIn(lab[1]), FadeIn(ins), run_time=1.2)

        s15 = Text("bearing error 15°", font_size=TX, color=EC).move_to([RX, 0.6, 0])
        with self.S("Now make the bearing error fifteen degrees. What happens to the cloud?", tone="question") as t:
            self.seq(t, [([FadeOut(s1), FadeOut(ins)], 0.4), (FadeIn(s15), 0.6)])
        self.wait(PAUSE)

        txt = "The cloud bends into an arc, a banana. The ellipse stays straight. It cannot follow the curve."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(rl), Transform(cs, cl_), run_time=2.0)
            self.at(t, T[1][0])
            self.play(Transform(es, el), run_time=1.5)

        # histogram along the line of sight (no number ticks)
        Oh = np.array([0.6, -2.0, 0])
        kxh = 5.6 / (HE5[-1] - HE5[0])
        kyh = 1.6 / HIST5.max()
        Ph = lambda d, yy: Oh + np.array([kxh * (d - HE5[0]), yy, 0])
        hb = VGroup(*[ok(Rectangle(width=kxh * HB5 * 0.85, height=max(kyh * hh, 0.01), stroke_width=0, fill_color=WHITE,
                                   fill_opacity=0.7).move_to(Ph(e0 + HB5 / 2, kyh * hh / 2)))
                      for e0, hh in zip(HE5[:-1], HIST5)])
        hbase = ok(Line(Ph(HE5[0], 0), Ph(HE5[-1], 0), color=NC, stroke_width=4))
        hx = Text("← toward the sensor", font_size=TS, color=NC).next_to(hbase, DOWN, buff=0.2).align_to(hbase, LEFT)
        htitle = Text("along the line of sight", font_size=TS, color=WHITE).move_to([RX, 2.4, 0])
        self.fitw(htitle, RW - 0.2)
        mline = dashed(Ph(MEAN_L[0], 0), Ph(MEAN_L[0], 2.5), EC, 5)
        cline = dashed(Ph(R5, 0), Ph(R5, 2.5), BC, 5)
        cll = Text("ellipse centre", font_size=TS, color=BC).next_to(Ph(R5, 2.5), UP, buff=0.12)
        cll.align_to([CX1 - 0.05, 0, 0], RIGHT)
        ml = Text("cloud mean", font_size=TS, color=EC).move_to(Ph(MEAN_L[0], 2.05))
        ml.align_to(Ph(MEAN_L[0], 0) + 0.15 * LEFT, RIGHT)
        assert cll.get_bottom()[1] - ml.get_top()[1] > 0.3
        assert Ph(HE5[-1], 0)[0] < CX1
        mdot = Dot(S6 + k6 * to3(MEAN_L), radius=0.09, color=EC)
        txt = ("Now look at the middle. The mean of the cloud sits inside the arc, closer to the sensor than the center of "
               "the ellipse. Converting range and bearing to x and y is biased. A first order expansion cannot see that bias. "
               "It first appears at second order.")
        with self.S(txt, cite="Wang & Bao 2020, §III.A, p. 2, Eqs. (7)–(8)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(s15), FadeOut(lab), FadeIn(hbase), FadeIn(hx), FadeIn(htitle),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in hb], lag_ratio=0.03), run_time=1.8)
            self.at(t, T[1][0])
            self.play(Create(mline), FadeIn(ml), FadeIn(mdot), Create(cline), FadeIn(cll), run_time=1.5)

        xg = np.linspace(R5 - 4 * SR5, R5 + 4 * SR5, 60)
        yg = np.exp(-0.5 * ((xg - R5) / SR5) ** 2)
        gauss = polyline([Ph(x, 3.9 * y) for x, y in zip(xg, yg)], BC, 6)
        oc = VGroup(Text("the EKF's P here:", font_size=TX, color=BC),
                    Text("far too small", font_size=TX, color=BAD),
                    Text("→ overconfident", font_size=TX, color=BAD)).arrange(DOWN, buff=0.15)
        self.fitw(oc, 4.4)
        oc.move_to([2.6, 1.05, 0])
        assert 2 * SR5 * 2 == 20.0
        txt = ("Now look along the line of sight. There, the ellipse is only twenty meters thick. The real cloud spreads "
               "far toward the sensor. So in that direction, the covariance of the EKF is too small. The filter is overconfident.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(ml), FadeOut(cll), Create(gauss), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(hb, color=WHITE, scale_factor=1.03), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(oc), run_time=1.2)

        # the NEES test on both clouds (computed)
        Ln = np.array([0.9, -0.2, 0])
        kn = 1.15
        Pn = lambda v: Ln + kn * v * RIGHT
        nl = ok(arrow2(Pn(0), Pn(4.8), NC, 4, 0.18))
        nband = ok(Rectangle(width=kn * (HI5 - LO5), height=0.7, stroke_width=0, fill_color=OKC, fill_opacity=0.45)
                   .move_to(Pn((LO5 + HI5) / 2)))
        nt = VGroup(*[MathTex(str(v), font_size=MS, color=NC).next_to(Pn(v), DOWN, buff=0.45) for v in (0, 2, 4)])
        d1 = Dot(Pn(NEES_S), radius=0.13, color=EC)
        d1l = Text("1°: about 1.8", font_size=TX, color=EC).next_to(Pn(NEES_S), UP, buff=1.05)
        far = ok(arrow2(Pn(3.0), Pn(4.9), BAD, 8, 0.3))
        farl = Text("15°: about 120", font_size=TX, color=BAD).next_to(Pn(4.0), UP, buff=0.4)
        farl.align_to([CX1 - 0.05, 0, 0], RIGHT)
        ntitle = VGroup(Text("average NEES, 300 samples", font_size=TS, color=WHITE),
                        Text("green: 99 % band", font_size=TS, color=OKC)).arrange(DOWN, buff=0.15)
        for m_ in ntitle:
            self.fitw(m_, RW - 0.2)
        ntitle.move_to([RX, 1.9, 0])
        assert f"{NEES_S:.1f}" == "1.8" and round(NEES_L, -1) == 120 and Pn(4.9)[0] < CX1
        txt = ("The NEES test from Module five sees it too. Score every sample against the ellipse, and average. With one "
               "degree, the average comes out near one point eight. That is inside the band. For the bent cloud, the "
               "average is about one hundred twenty.")
        with self.S(txt, cite="Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7), (11), (12), (14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ntitle), FadeIn(nl), FadeIn(nband), FadeIn(nt)],
                      keep=[hd, sen, sl, los, cs, es, mdot], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(d1), FadeIn(d1l), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(far), FadeIn(farl), run_time=1.2)

        key = VGroup(Text("a straight ellipse cannot", font_size=TX, color=EC),
                     Text("follow a curved cloud", font_size=TX, color=EC),
                     Text("mean off, P too small", font_size=TX, color=BAD),
                     Text("along the line of sight", font_size=TX, color=BAD)).arrange(DOWN, buff=0.12)
        self.fitw(key, RW - 0.2)
        key.move_to([RX, -2.1, 0])
        txt = ("A straight ellipse cannot follow a curved cloud. Its mean is off, and along the line of sight its P is too small. So always ask "
               "how accurate the linearization is.")
        with self.S(txt, cite="M&C §12.3.7.4, p. 469", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(key[0:2]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(key[2:]), run_time=1.0)

        txt = ("Markley and Crassidis give an attitude example. A direct linearization of the quaternion kinematics "
               "loses the normalization. Later in this module, you meet that problem again.")
        with self.S(txt, cite="M&C §12.3.7.4, p. 469") as t:
            self.seq(t, [(Indicate(key[0:2], color=EC, scale_factor=1.05), 1.3)])

        with self.S("Lesson five comes back to this picture, with the unscented transform.") as t:
            self.seq(t, [(Indicate(cs, color=WHITE, scale_factor=1.03), 1.4)])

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
            return mob.move_to([x0 + cw / 2, y0 + 0.47, 0])

        def two(a, b, col=WHITE):
            return VGroup(Text(a, font_size=TS, color=col), Text(b, font_size=TS, color=col)).arrange(DOWN, buff=0.1)
        # 1: curve and tangent
        c = mid(0) + np.array([-1.3, -0.85, 0])
        kx, ky = 1.1, 0.34
        g = VGroup(self.parabola_plot(c, kx, ky, x0=0.0, x1=2.4),
                   polyline([c + np.array([kx * x, ky * (2 * x - 1), 0]) for x in (0.35, 2.1)], BC, 5),
                   Dot(c + np.array([kx, ky, 0]), radius=0.08, color=EC))
        out.append(VGroup(g, cap(0, two("mean: the curve", "P: the tangent"))))
        # 2: range and bearing
        c = mid(1) + np.array([1.2, -0.7, 0])
        tg = c + np.array([-2.2, 1.1, 0])
        g = VGroup(Dot(c, radius=0.08, color=WHITE), ok(Line(c, tg, color=WHITE, stroke_width=5)),
                   Dot(tg, radius=0.09, color=EC), dashed(c, c + 0.8 * RIGHT, NC, 4),
                   ok(Arc(radius=0.45, start_angle=0, angle=np.arctan2(1.1, -2.2), arc_center=c, color=EC, stroke_width=5)))
        out.append(VGroup(g, cap(1, two("range and bearing:", "h is nonlinear"))))
        # 3: the error curves
        c = mid(2)
        x0, y0 = c[0] - 1.7, c[1] - 0.85
        kx3, ky3 = 3.4 / 14.0, 1.7 / 12.0
        le = np.log10(EPS3)
        g = VGroup(ok(Line([x0, y0, 0], [x0 + 3.5, y0, 0], color=NC, stroke_width=4)),
                   polyline([[x0 + kx3 * (a + 12), y0 + ky3 * (b + 12), 0] for a, b in zip(le, LOGF)], WHITE, 4),
                   polyline([[x0 + kx3 * (a + 12), y0 + ky3 * (b + 12), 0] for a, b in zip(le, LOGE)], EC, 5))
        out.append(VGroup(g, cap(2, two("test H with", "central differences"))))
        # 4: wrapped versus raw innovation
        c = mid(3) + np.array([0.9, -0.1, 0])
        a0 = np.arctan2(X4_PRED[1], X4_PRED[0])
        g = VGroup(dashed(c, c + 2.2 * LEFT, NC, 4),
                   ok(Line(c, c + 2.0 * np.array([np.cos(a0), np.sin(a0), 0]), color=EC, stroke_width=5)),
                   ok(Line(c, c + 2.0 * np.array([np.cos(-a0), np.sin(-a0), 0]), color=WHITE, stroke_width=5)),
                   ok(Arc(radius=0.5, start_angle=a0, angle=NU_RAW[1], arc_center=c, color=BAD, stroke_width=5)),
                   ok(Arc(radius=1.7, start_angle=a0, angle=NU_WR[1], arc_center=c, color=OKC, stroke_width=6)))
        out.append(VGroup(g, cap(3, two("wrap every", "angle innovation"))))
        # 5: the banana and the straight ellipse
        c = mid(4) + np.array([-0.7, 0.08, 0])
        kb = 0.0012
        vis = PTS_L[np.abs(PTS_L[:, 1]) * kb < 0.7]
        g = VGroup(cloud(c, vis, kb, r=0.025, color=WHITE, opacity=0.7),
                   ellipse(c, np.array([R5, 0.0]), PL_L, kb, color=BC, sw=4), Dot(c, radius=0.07, color=WHITE))
        out.append(VGroup(g, cap(4, two("bent cloud: biased", "and overconfident"))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The mean rides the curve, and the covariance rides the tangent line. Range and bearing measurements are "
               "nonlinear. Test every Jacobian with central differences. Wrap every angle innovation. And when the cloud "
               "bends, the EKF becomes biased and overconfident. NEES shows it.")
        with self.S(txt, cite="M&C p. 467, Table 12.3; Vallado Eq. (10-17); Wang & Bao 2020, p. 2; Chen et al. 2023, p. 7",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EC),
                     Text("seven functions  ·  gnclab check m06.L1", font_size=TX, color=GREY_B),
                     Text("derive D1 and D2 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the seven functions, and run the lesson check. Then derive D one and "
               "D two on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
