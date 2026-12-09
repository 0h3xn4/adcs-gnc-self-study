"""m05.L2 - Recursive least squares and the Kalman filter (animated lecture).

Built on the approved M01 lectures and M05 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M05):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the lesson-one measurements processed recursively and in another order, the
  predicted cloud and covariance, the innovation and its covariance, the corrected estimate, the
  Monte Carlo cloud of a filter with a wrong gain, the single-precision update, and the Kalman
  filter versus batch least squares on a random constant;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m05.py, lesson m05 L2): the lecture never shows or says a formula
for the Kalman gain, scalar or matrix (derivation D3, drills g_scalar_gain, g_scalar_update), the
Joseph form as a formula or the true variance for an arbitrary gain (derivation D4, drill
g_joseph_scalar), an element-wise formula of F P F^T (drill g_cv_predict), or the posterior
variance of a random constant after n measurements (drill g_random_constant). No numeric gain is
shown. It does not show the process-noise matrix of the constant-velocity model (Lesson 3, D5)
or write e+ in terms of e- and v (step 1 of the lesson's derivation). It does not answer the
"Check yourself" questions (no list of three reasons, nothing on what Q = 0 does to the gain or to
a manoeuvring target, nothing on sensors slower than the filter) or the notebook question on the
gain with Q = 0. It names D3, D4, the notebook and "gnclab check m05.L2" instead.

Course conventions (lesson m05 L2): x_(k+1) = F x_k + w_k, w ~ N(0, Q); z_k = H x_k + v_k,
v ~ N(0, R); minus = before the measurement, plus = after; nu = z - H x^-, S = H P^- H^T + R;
x^+ = x^- + K nu. M&C write Phi for F and y for z (Table 12.2). Every cited narration block is
listed in L2_kalman_filter.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.linalg import solve_triangular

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
DOT_C = WHITE                     # samples, estimates
EC = YELLOW                       # covariance ellipse, highlights, the Kalman filter
NC = GREY_B                       # axes
BC = "#58c4dd"                    # measurements (strips), batch least squares
BAD = RED                         # the short form where it fails
OKC = GREEN                       # Joseph form
EARTH = "#1f4e79"

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
OVL = 0.3
D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------


def sqrt_cov(P):
    """A matrix S with S S^T = P (eigen form). Drawing only."""
    w, V = np.linalg.eigh(P)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None)))


def info_update(xm, Pm, H, R, z):
    """Recursive least squares in information form (lesson; M&C Eqs. 12.84-12.86):
    (P+)^-1 = (P-)^-1 + H^T R^-1 H,  (P+)^-1 x+ = (P-)^-1 x- + H^T R^-1 z."""
    Ri = np.linalg.inv(R)
    Ip = np.linalg.inv(Pm) + H.T @ Ri @ H
    Pp = np.linalg.inv(Ip)
    xp = Pp @ (np.linalg.inv(Pm) @ xm + H.T @ Ri @ z)
    return xp, Pp


def wls(H, R, y):
    """Batch weighted least squares, W = R^-1, solved with QR on the whitened problem (lesson 1)."""
    Lw = np.linalg.cholesky(np.linalg.inv(R))
    q, r = np.linalg.qr(Lw.T @ H)
    x = solve_triangular(r, q.T @ (Lw.T @ y))
    P = np.linalg.inv(H.T @ np.linalg.inv(R) @ H)
    return x, P


def u2(deg):
    return np.array([np.cos(deg * D2R), np.sin(deg * D2R)])


# chapter 1: the three measurements of lesson one (same directions, sigmas and noise seed as M05 L1)
DIRS = [0.0, 75.0, 130.0]
SIGS = [0.5, 1.0, 2.0]
H3 = np.array([u2(d) for d in DIRS])
R3 = np.diag(np.array(SIGS) ** 2)
V_NOISE = np.random.default_rng(2).normal(size=3) * np.array(SIGS)
Y3 = H3 @ np.zeros(2) + V_NOISE
XH2, PH2 = wls(H3[:2], R3[:2, :2], Y3[:2])                          # estimate from the first two
XH3, PH3 = wls(H3, R3, Y3)                                          # batch, all three (lesson one)
XR, PR = info_update(XH2, PH2, H3[2:3], R3[2:3, 2:3], Y3[2:3])        # recursive: prior + the third
assert np.allclose(XR, XH3, atol=1e-12) and np.allclose(PR, PH3, atol=1e-12)
X31, P31 = wls(H3[[2, 0]], np.diag([SIGS[2] ** 2, SIGS[0] ** 2]), Y3[[2, 0]])   # other order: 3, 1 ...
XO, PO = info_update(X31, P31, H3[1:2], R3[1:2, 1:2], Y3[1:2])        # ... then 2
assert np.allclose(XO, XH3, atol=1e-12) and np.allclose(PO, PH3, atol=1e-12)
assert f"{XH3[0]:.2f}" == "0.11" and f"{XH3[1]:.2f}" == "-0.63"      # lesson one's numbers

# chapters 2-3: a drone on a straight corridor, state [position m, velocity m/s], step 1 s
DT = 1.0
F = np.array([[1.0, DT], [0.0, 1.0]])
X_PLUS = np.array([0.0, 2.0])
P_PLUS = np.diag([4.0, 1.0])
Q = np.diag([0.25, 0.25])
FPF = F @ P_PLUS @ F.T
P_MINUS = FPF + Q
X_MINUS = F @ X_PLUS
assert np.allclose(FPF, [[5.0, 1.0], [1.0, 1.0]]) and abs(np.linalg.det(F) - 1.0) < 1e-12
assert abs(np.linalg.det(FPF) - np.linalg.det(P_PLUS)) < 1e-12                 # "its area stays the same"
assert np.linalg.det(P_MINUS) > np.linalg.det(P_PLUS)                            # "and it grows"
assert np.allclose(P_MINUS, [[5.25, 1.0], [1.0, 1.25]]) and np.allclose(X_MINUS, [2.0, 2.0])
H = np.array([[1.0, 0.0]])
R = np.array([[1.0]])                                                            # sigma 1 m
Z = np.array([4.0])
NU = Z - H @ X_MINUS
S = H @ P_MINUS @ H.T + R
assert np.allclose(NU, [2.0]) and np.allclose(S, [[6.25]])
assert abs(NU[0]) < np.sqrt(S[0, 0])                                             # "well within one sigma"
X_UPD, P_UPD = info_update(X_MINUS, P_MINUS, H, R, Z)
assert X_MINUS[0] < X_UPD[0] < Z[0]                                              # "only part of the way"
assert f"{X_UPD[1]:.2f}" == "2.32" and X_UPD[1] > X_MINUS[1]                     # the velocity changes too
_xd, _ = info_update(X_MINUS, np.diag(np.diag(P_MINUS)), H, R, Z)
assert abs(_xd[1] - X_MINUS[1]) < 1e-12                                          # no tilt: velocity would stay
WIDE = 2.0                                                                       # a very uncertain prediction
X_WIDE, P_WIDE = info_update(X_MINUS, WIDE * P_MINUS, H, R, Z)
assert X_UPD[0] < X_WIDE[0] < Z[0] and Z[0] - X_WIDE[0] < 0.2                   # "almost all the way to the line"
# the gain the filter actually uses (internal; never shown): it minimises the trace of P+
_K = P_MINUS @ H.T @ np.linalg.inv(S)
_I2 = np.eye(2)


def joseph(K, Pm, H, R):
    """M&C Eq. (12.124); internal only, the formula is never shown (derivation D4)."""
    A = _I2 - K @ H
    return A @ Pm @ A.T + K @ R @ K.T


assert np.allclose(joseph(_K, P_MINUS, H, R), P_UPD) and np.allclose(P_MINUS - _K @ H @ P_MINUS, P_UPD)
assert np.allclose(_K[:, 0] * NU[0] + X_MINUS, X_UPD)                             # x+ = x- + K nu
for _dk in ([0.05, 0.0], [0.0, 0.05], [-0.05, 0.02]):                            # K minimises tr P+
    assert np.trace(joseph(_K + np.array(_dk)[:, None], P_MINUS, H, R)) > np.trace(P_UPD)

# chapter 4: a gain that is off; ten thousand simulated errors
K_OFF = np.array([[0.5], [0.5]])
P_J = joseph(K_OFF, P_MINUS, H, R)
P_SHORT = (_I2 - K_OFF @ H) @ P_MINUS
assert abs(P_SHORT[0, 1] - P_SHORT[1, 0]) > 1.0                                  # "not even symmetric"
assert np.allclose(P_J, P_J.T)
_rng = np.random.default_rng(3)
N_MC = 10000
_em = _rng.standard_normal((N_MC, 2)) @ np.linalg.cholesky(P_MINUS).T
_v = _rng.standard_normal(N_MC) * np.sqrt(R[0, 0])
E_PLUS = _em - (K_OFF @ (H @ _em.T + _v[None, :])).T                            # true error after the update
P_MC = np.cov(E_PLUS.T)
assert np.allclose(P_MC, P_J, atol=0.1)                                          # "fits the cloud"
assert f"{P_SHORT[0, 1]:.2f}" == "0.50" and f"{P_SHORT[1, 0]:.2f}" == "-1.62"
# single precision: prior sigma 100 m (and 1 m/s, rho 0.9), sensor sigma 1 cm
P32 = np.array([[1.0e4, 90.0], [90.0, 1.0]])
R32 = np.array([[1.0e-4]])


def update32(P, R_):
    f = np.float32
    P_, H_, R_ = P.astype(f), H.astype(f), R_.astype(f)
    S_ = H_ @ P_ @ H_.T + R_
    K_ = P_ @ H_.T @ np.linalg.inv(S_)
    A_ = np.eye(2, dtype=f) - K_ @ H_
    return A_ @ P_, A_ @ P_ @ A_.T + K_ @ R_ @ K_.T


PS32, PJ32 = update32(P32, R32)
_, PEX = info_update(np.zeros(2), P32, H, R32, np.zeros(1))                      # double precision
assert PS32[0, 0] == 0.0                                                          # "the position variance is zero"
assert abs(PJ32[0, 0] - PEX[0, 0]) / PEX[0, 0] < 1e-3 and f"{PEX[0, 0]:.1e}" == "1.0e-04"
assert np.min(np.linalg.eigvalsh(PJ32.astype(float))) > 0

# chapter 4, third reason: scalar example (h = 1), true variance against the gain (internal formulas only)
PS_, RS_ = 4.0, 1.0
_kk = np.linspace(0.0, 1.4, 1401)
_jv = (1 - _kk) ** 2 * PS_ + _kk ** 2 * RS_          # true variance (Joseph), never shown as a formula
_sv = (1 - _kk) * PS_                                # short form
KS_ = _kk[np.argmin(_jv)]
assert abs(np.interp(KS_, _kk, _jv) - np.interp(KS_, _kk, _sv)) < 1e-6           # they meet at the best gain
assert np.all(_jv >= _jv.min()) and np.all(_sv[_kk > 1.0] < 0) and np.all(_jv > 0)  # short form below zero beyond one
_d = 0.05
assert (np.interp(KS_ + _d, _kk, _jv) - _jv.min()) < 0.1 * abs(np.interp(KS_ + _d, _kk, _sv) - np.interp(KS_, _kk, _sv))

# chapter 5: a random constant (F = 1, Q = 0, H = 1), the Kalman filter versus batch least squares
N5 = 25
X0_HAT, P0_5, R5 = 0.0, 4.0, 1.0
X_TRUE5 = 1.2
Z5 = X_TRUE5 + np.random.default_rng(7).standard_normal(N5) * np.sqrt(R5)


def kf_scalar(zs):
    x, P = X0_HAT, P0_5
    xs, nus, Ss = [x], [], []
    for z in zs:
        Sk = P + R5                                   # predict is the identity (F = 1, Q = 0)
        nu = z - x
        Kk = P / Sk                                   # internal only
        x, P = x + Kk * nu, (1 - Kk) * P
        xs.append(x)
        nus.append(nu)
        Ss.append(Sk)
    return np.array(xs), np.array(nus), np.array(Ss)


KF5, NU5, S5 = kf_scalar(Z5)
BATCH5 = [X0_HAT]
for _k in range(1, N5 + 1):
    _Hb = np.ones((_k + 1, 1))
    _Rb = np.diag([P0_5] + [R5] * _k)
    BATCH5.append(wls(_Hb, _Rb, np.r_[X0_HAT, Z5[:_k]])[0][0])
BATCH5 = np.array(BATCH5)
DIFF5 = np.max(np.abs(BATCH5 - KF5))
assert DIFF5 < 1e-14                                  # "about ten to the minus fifteen": round-off
assert DIFF5 > 0
DIFF_TEX = r"%d\times 10^{%d}" % (round(DIFF5 / 10.0 ** np.floor(np.log10(DIFF5))), np.floor(np.log10(DIFF5)))
assert DIFF_TEX == r"7\times 10^{-16}"
IN_BAND = np.mean(np.abs(NU5) < 2 * np.sqrt(S5))
assert IN_BAND >= 0.9


# ----------------------------------------------------------------------------
# drawing helpers (as in M05 L1)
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


def earth_disc(c, r, edge=BC):
    d = Circle(radius=r, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def chip(text, color, w=2.2, h=0.95, fs=TX):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))


def to3(p):
    return np.array([p[0], p[1], 0.0])


def cloud(O, pts, k, r=0.045, color=DOT_C, opacity=0.8):
    g = VGroup(*[Dot(O + k * to3(p), radius=r, color=color, fill_opacity=opacity) for p in pts])
    for d in g:
        d.audit_ok = True
    g.audit_ok = True
    return g


def clip_poly(poly, box):
    """Sutherland-Hodgman: clip a convex polygon (2-D points) to an axis-aligned box."""
    x0, x1, y0, y1 = box
    edges = [(lambda p: p[0] >= x0, lambda a, b: a + (b - a) * (x0 - a[0]) / (b[0] - a[0])),
             (lambda p: p[0] <= x1, lambda a, b: a + (b - a) * (x1 - a[0]) / (b[0] - a[0])),
             (lambda p: p[1] >= y0, lambda a, b: a + (b - a) * (y0 - a[1]) / (b[1] - a[1])),
             (lambda p: p[1] <= y1, lambda a, b: a + (b - a) * (y1 - a[1]) / (b[1] - a[1]))]
    out = [np.asarray(p, float) for p in poly]
    for inside, cut in edges:
        src, out = out, []
        for i, cur in enumerate(src):
            prev = src[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cut(prev, cur))
    return out


def ellipse(O, m, P, k, n_sig=2.0, color=EC, sw=6, box=None, Sq=None):
    """The n_sig contour of N(m, P): x^T P^-1 x = n_sig^2; clipped to a scene box if given.
    Sq (with Sq Sq^T = P) fixes the parametrisation, so that a Transform between two ellipses is smooth."""
    if Sq is None:
        Sq = sqrt_cov(P)
    assert np.allclose(Sq @ Sq.T, P)
    ts = np.linspace(0, 2 * np.pi, 121)
    pts = [O + k * to3(m + n_sig * Sq @ np.array([np.cos(t), np.sin(t)])) for t in ts]
    if box is not None:
        pts = [to3(p) for p in clip_poly([p[:2] for p in pts[:-1]], box)]
        pts.append(pts[0])
    return polyline(pts, color, sw)


def strip(O, k, u, y, sig, box, color=BC):
    """All points x with |u.x - y| <= sig: a band, clipped to the picture box (scene coords)."""
    uu = np.asarray(u, float)
    t = np.array([-uu[1], uu[0]])
    L = 40.0
    c = uu * y
    corners = [c + uu * sig + t * L, c - uu * sig + t * L, c - uu * sig - t * L, c + uu * sig - t * L]
    sc = [np.array([O[0], O[1]]) + k * p for p in corners]
    pts = clip_poly(sc, box)
    band = Polygon(*[to3(p) for p in pts], stroke_width=0, fill_color=color, fill_opacity=0.22)
    a = [np.array([O[0], O[1]]) + k * (c + t * L), np.array([O[0], O[1]]) + k * (c - t * L)]
    seg = clip_poly([a[0], a[1], a[1] + 1e-9, a[0] + 1e-9], box)
    xs = np.array(seg)
    i0, i1 = np.argmin(xs @ t), np.argmax(xs @ t)
    line = Line(to3(xs[i0]), to3(xs[i1]), color=color, stroke_width=5)
    band.audit_ok = True
    line.audit_ok = True
    return VGroup(band, line)


# the phase plane of chapters 2-4: position (m) to the right, velocity (m/s) up
KP = 0.40
PBOX = (LBOX[0] + 0.1, LBOX[1] - 0.1, CY0 + 0.1, CY1 - 0.1)
PL, VAX = -4.8, -1.3                                   # the frame: left axis at p = PL, position axis at v = VAX
P_ORG = np.array([PBOX[0] + 0.55 - KP * PL, -0.1, 0.0])   # scene point of (0, 0); v = 5.3 stays below the labels
YAX = P_ORG[1] + KP * VAX                              # scene height of the position axis


def pp(p, v):
    return P_ORG + KP * np.array([p, v, 0.0])


def phase_axes():
    # an L-shaped frame below and left of every ellipse, so no ellipse crosses a tick label
    xl = pp(PL, 0)[0]
    ax = VGroup(ok(arrow2([xl, YAX, 0], [PBOX[1] - 0.1, YAX, 0], NC, 4, 0.18)),
                ok(arrow2([xl, YAX, 0], [xl, PBOX[3] - 0.15, 0], NC, 4, 0.18)))
    lab = VGroup(Text("position (m)", font_size=TS, color=NC), Text("velocity (m/s)", font_size=TS, color=NC))
    lab[1].next_to([xl, PBOX[3] - 0.15, 0], RIGHT, buff=0.15).shift(0.2 * DOWN)
    ticks = VGroup()
    for p in (0, 2, 4, 6, 8):
        ticks.add(ok(Line(pp(p, VAX) + 0.1 * DOWN, pp(p, VAX) + 0.1 * UP, color=NC, stroke_width=4)))
        ticks.add(MathTex(str(p), font_size=MS, color=NC).next_to(pp(p, VAX), DOWN, buff=0.15))
    last = ticks[-1]
    for v in (0, 2, 4):
        ticks.add(ok(Line([xl - 0.1, pp(0, v)[1], 0], [xl + 0.1, pp(0, v)[1], 0], color=NC, stroke_width=4)))
        ticks.add(MathTex(str(v), font_size=MS, color=NC).next_to([xl, pp(0, v)[1], 0], LEFT, buff=0.15))
    lab[0].next_to(last, DOWN, buff=0.12).align_to([PBOX[1] - 0.1, 0, 0], RIGHT)
    return ax, lab, ticks


class Lecture(LectureScene):
    lecture_id = "m05.L2"
    title = "Recursive least squares and the Kalman filter"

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
        self.ch_recursive()
        self.ch_predict()
        self.ch_update()
        self.ch_joseph()
        self.ch_batch()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 5 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # sketch: Earth, an orbit arc, a spacecraft whose uncertainty ellipse shrinks at a measurement
        ec = np.array([-4.3, -1.7, 0])
        earth = earth_disc(ec, 1.0)
        orbit = ok(Arc(radius=2.3, start_angle=-10 * D2R, angle=120 * D2R, arc_center=ec, color=GREY_B,
                       stroke_width=4))
        sc = ec + 2.3 * dirv(55)
        craft = Dot(sc, radius=0.11, color=WHITE)
        unc = ok(Ellipse(width=1.5, height=0.7, color=EC, stroke_width=6).rotate(-35 * D2R).move_to(sc))
        unc2 = ok(Ellipse(width=0.7, height=0.4, color=EC, stroke_width=6).rotate(-35 * D2R).move_to(sc))
        sk = Text("sketch, not to scale", font_size=TS, color=GREY_B).move_to([LX, -2.85, 0])
        facts = VGroup(Text("Space Shuttle navigation:", font_size=TX, color=WHITE),
                       Text("covariance update, one", font_size=TS, color=GREY_B),
                       Text("measurement at a time", font_size=TS, color=GREY_B),
                       Text("successful flight heritage", font_size=TS, color=GREY_B),
                       Text("but no guarantee that P", font_size=TS, color=EC),
                       Text("stays positive definite", font_size=TS, color=EC)).arrange(DOWN, aligned_edge=LEFT,
                                                                                         buff=0.22)
        facts[4].shift(0.25 * DOWN)
        facts[5].shift(0.25 * DOWN)
        self.fitw(facts, RW - 0.3)
        facts.move_to([RX + 0.1, 0.35, 0])
        src = Text("source: NFBP, NASA 2018", font_size=TS, color=GREY_B).move_to([RX, -2.85, 0])
        txt = ("Welcome to lesson two of Module five. The Space Shuttle's navigation filter updated its covariance one "
               "measurement at a time. That form had a successful flight record. Yet NASA's best practice report warns "
               "that it cannot guarantee a positive definite covariance.")
        with self.S(txt, cite="NFBP §2.3.1, p. 26") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeOut(card), FadeIn(earth), Create(orbit), FadeIn(craft), Create(unc), FadeIn(sk),
                      FadeIn(facts[0]), FadeIn(src), run_time=1.2)
            self.play(FadeIn(facts[1]), FadeIn(facts[2]), Transform(unc, unc2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(facts[3]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(facts[4]), FadeIn(facts[5]), run_time=1.0)

        txt = "Today you build a Kalman filter. And you will see why the form of one single line matters."
        with self.S(txt) as t:
            self.play(Indicate(facts[4:], color=EC, scale_factor=1.06), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module five, lesson two. Lesson one gave you covariance and least squares. Now they become the "
               "Kalman filter. Lesson three turns continuous models into discrete ones. And Module six makes the filter "
               "nonlinear, for attitude.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Circumscribe(mods[5], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)

        # recap of M05 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("First, a short look back. The covariance is the shape of the error cloud. A linear map turns P into A, "
               "times P, times A transpose. And in least squares, the information of independent measurements adds.")
        with self.S(txt, cite="NFBP App. A, p. 105; M&C Example 12.4, p. 460; §12.3.3, p. 453, Eq. (12.86)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · write the prediction and update steps from memory", font_size=TX),
            Text("2 · use the Joseph form, and say when the short form is wrong", font_size=TX),
            Text("3 · show: no process noise = batch least squares", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, you write the prediction and update steps from memory. Second, "
               "you use the Joseph form, and say when the short form is wrong. Third, you show that a filter without "
               "process noise is least squares on the whole batch.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["From batch to recursive", "Predict: the cloud moves", "Update: the surprise corrects",
                        "The Joseph form", "Kalman filter = least squares", "Recap"])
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
        P0 = np.array([[4.0, 1.2], [1.2, 1.0]])
        pts = np.random.default_rng(4).standard_normal((140, 2)) @ np.linalg.cholesky(P0).T
        pts = pts[(np.abs(pts[:, 0]) < 5.5) & (np.abs(pts[:, 1]) < 3.0)][:110]
        kt = 0.33
        # 1: cloud and ellipse
        c = mid(0)
        out.append(VGroup(VGroup(cloud(c, pts, kt, r=0.04), ellipse(c, np.zeros(2), P0, kt, sw=5)),
                          cap(0, Text("P: cloud shape", font_size=TS))))
        # 2: the turned cloud
        c = mid(1)
        th = 30 * D2R
        A = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
        out.append(VGroup(VGroup(cloud(c, pts @ A.T, kt, r=0.04), ellipse(c, np.zeros(2), A @ P0 @ A.T, kt, sw=5)),
                          cap(1, MathTex(r"P_y = A\,P\,A^T", font_size=MS))))
        # 3: strips and the ellipse
        c = mid(2)
        bx = (c[0] - 1.9, c[0] + 1.9, c[1] - 1.4, c[1] + 1.4)
        g = VGroup(*[strip(c, 0.55, H3[i], Y3[i], SIGS[i], bx) for i in range(3)], ellipse(c, XH3, PH3, 0.55, sw=5))
        out.append(VGroup(g, cap(2, Text("information adds", font_size=TS))))
        return out

    # ==================================================================
    # 1 · From batch to recursive
    # ==================================================================
    def ch_recursive(self):
        hd = self.heading("1 · From batch to recursive")
        pbox = (CX0 + 0.1, -1.5, CY0 + 0.1, CY1 - 0.1)
        O = np.array([(pbox[0] + pbox[1]) / 2, -0.15, 0])
        k4 = 0.72
        RX, RW = (-1.2 + CX1) / 2, CX1 + 1.2
        frame = ok(Rectangle(width=pbox[1] - pbox[0], height=pbox[3] - pbox[2], color=GREY_D, stroke_width=4)
                   .move_to([(pbox[0] + pbox[1]) / 2, (pbox[2] + pbox[3]) / 2, 0]))
        st = [strip(O, k4, H3[i], Y3[i], SIGS[i], pbox) for i in range(3)]
        e2 = ellipse(O, XH2, PH2, k4)
        x2 = Dot(O + k4 * to3(XH2), radius=0.12, color=WHITE)
        # batch versus recursive bookkeeping
        rows = VGroup(*[ok(Rectangle(width=2.2, height=0.32, color=BC, stroke_width=4, fill_color=BC,
                                     fill_opacity=0.35)) for _ in range(5)]).arrange(DOWN, buff=0.08)
        bl = Text("batch: H grows", font_size=TS, color=BC)
        bgrp = VGroup(bl, rows).arrange(DOWN, buff=0.25)
        rec = chip("recursive: keep x̂ and P", EC, w=RW - 0.4, h=0.9, fs=TS)
        side = VGroup(bgrp, rec).arrange(DOWN, buff=0.5).move_to([RX, 0.15, 0])
        txt = ("In lesson one, the least squares fit used all three measurements at once. But on a flight computer, "
               "measurements arrive one after another. You do not want to solve a growing problem at every step.")
        with self.S(txt, cite="M&C §12.3.6, p. 462; Åström and Murray §8.4, p. 8-18") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(frame), FadeIn(st[0]), FadeIn(st[1]), FadeIn(st[2])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bl), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(r, shift=0.2 * DOWN) for r in rows], lag_ratio=0.4), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rec), run_time=1.0)

        pl = MathTex(r"\hat{\mathbf x}^-,\ P^-", font_size=MS, color=EC)
        pl.move_to(O + k4 * to3(XH2) + np.array([-1.6, 1.35, 0]))
        lab2 = VGroup(Text("prior =", font_size=TS, color=EC), Text("one more measurement", font_size=TS, color=EC)
                      ).arrange(RIGHT, buff=0.2)
        self.fitw(lab2, RW - 0.2)
        lab2.move_to([RX, 2.3, 0])
        txt = ("Here is the trick. Your current estimate is itself a measurement of x, with covariance P minus. So start "
               "from it, and add each new measurement with least squares.")
        with self.S(txt, cite="M&C §12.3.3, p. 453") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(st[0]), FadeIn(st[1]), FadeIn(x2), Create(e2), FadeIn(pl), FadeIn(lab2)],
                      keep=[hd, frame], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(st[2]), run_time=1.2)

        eqs = VGroup(MathTex(r"(P^+)^{-1} = (P^-)^{-1} + H^T R^{-1} H", font_size=MS, color=EC),
                     MathTex(r"(P^+)^{-1}\hat{\mathbf x}^+ = (P^-)^{-1}\hat{\mathbf x}^- + H^T R^{-1}\mathbf z",
                             font_size=MS)).arrange(DOWN, buff=0.45)
        self.fitw(eqs, RW - 0.15)
        eqs.move_to([RX, 0.4, 0])
        rls = Text("recursive least squares", font_size=TX, color=GREY_B).move_to([RX, -1.4, 0])
        e3 = ellipse(O, XH3, PH3, k4)
        x3 = Dot(O + k4 * to3(XH3), radius=0.12, color=WHITE)
        txt = ("Information adds. The new inverse covariance is the old one, plus H transpose, times R inverse, times H. "
               "The estimate is weighted in the same way. This is recursive least squares.")
        with self.S(txt, cite="M&C §12.3.3, p. 453, Eqs. (12.84)–(12.86)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eqs[0]), run_time=1.0)
            self.play(Transform(e2, e3), Transform(x2, x3), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(eqs[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(rls), run_time=0.8)

        txt = ("In plain words, the old ellipse and the new strip are two pieces of information. Least squares merges "
               "them. You never need the older measurements again.")
        with self.S(txt, cite="M&C §12.3.6, p. 462", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(e2, color=WHITE, scale_factor=1.04), run_time=1.2)
            self.play(Indicate(st[2], color=BC, scale_factor=1.03), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(eqs[0], color=EC, scale_factor=1.05), run_time=1.2)

        q = Text("does the order matter?", font_size=TX, color=EC).move_to([RX, -2.4, 0])
        with self.S("Before I show it. Does the order of the measurements matter?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        e31 = ellipse(O, X31, P31, k4, color=BC, box=pbox)
        e_o = ellipse(O, XO, PO, k4, color=BC)
        lo = Text("order 3, 1, 2: the same", font_size=TS, color=BC)
        lb = Text("= batch of lesson 1", font_size=TS, color=BC)
        grp = VGroup(lo, lb).arrange(DOWN, buff=0.2)
        self.fitw(grp, RW - 0.2)
        grp.move_to([RX, -2.2, 0])
        txt = ("Let's compute it. Now the third one comes first. The final ellipse is the same, and so is the batch "
               "answer of lesson one. A sum does not care about the order.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeOut(rls), FadeOut(pl), Create(e31), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Transform(e31, e_o), FadeIn(lo), run_time=1.8)
            self.play(Indicate(e2, color=WHITE, scale_factor=1.05), FadeIn(lb), run_time=1.2)

        mil = VGroup(Text("matrix inversion lemma:", font_size=TS, color=GREY_B),
                     VGroup(Text("invert only a matrix", font_size=TS, color=EC),
                            Text("of the measurement's size", font_size=TS, color=EC)).arrange(DOWN, buff=0.15)
                     ).arrange(DOWN, buff=0.2)
        self.fitw(mil, RW - 0.2)
        mil.move_to([RX, -1.75, 0])
        txt = ("One more step gives the form that a filter uses. The matrix inversion lemma rewrites the update, so that "
               "you invert only a matrix of the measurement's size.")
        with self.S(txt, cite="M&C §12.3.3, p. 453, Eqs. (12.87)–(12.90)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(grp), FadeIn(mil[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(mil[1]), run_time=1.0)

        with self.S("Your old estimate is one more measurement. Information adds, one measurement at a time.",
                    cite="M&C §12.3.3, p. 453, Eq. (12.86)", tone="key") as t:
            self.play(Indicate(eqs[0], color=EC, scale_factor=1.06), run_time=1.5)

    # ==================================================================
    # 2 · Predict: the cloud moves
    # ==================================================================
    def predict_cloud(self):
        zz = np.random.default_rng(5).standard_normal((400, 2))
        ww = np.random.default_rng(6).standard_normal((400, 2))
        a = X_PLUS + zz @ np.linalg.cholesky(P_PLUS).T
        b = a @ F.T
        c = b + ww @ np.linalg.cholesky(Q).T
        keep = np.ones(len(a), bool)
        for s in (a, b, c):
            keep &= (s[:, 0] > PL + 0.3) & (s[:, 0] < 8.4) & (s[:, 1] > VAX + 0.15) & (s[:, 1] < 5.3)
        keep &= np.cumsum(keep) <= 220
        return a[keep], b[keep], c[keep]

    def ch_predict(self):
        hd = self.heading("2 · Predict: the cloud moves")
        ax, axl, ticks = phase_axes()
        ca, cb, cc = self.predict_cloud()
        assert len(ca) == 220
        dots = cloud(P_ORG, ca, KP)
        e0 = ellipse(P_ORG, X_PLUS, P_PLUS, KP)
        xd = Dot(pp(*X_PLUS), radius=0.12, color=EC)
        st0 = VGroup(VGroup(MathTex(r"\hat{\mathbf x}^+ =", font_size=MS), matrix_tex([[0.0], [2.0]], decimals=0,
                                                                                         font_size=MS)).arrange(RIGHT, buff=0.15),
                     VGroup(MathTex(r"P^+ =", font_size=MS), matrix_tex(P_PLUS, decimals=0, font_size=MS)).arrange(
                         RIGHT, buff=0.15)).arrange(RIGHT, buff=0.5)
        self.fitw(st0, RW - 0.2)
        st0.move_to([RX, -2.2, 0])
        txt = ("Now the state moves. Picture a drone, flying along a straight corridor. Its state holds position and "
               "velocity. Here is its estimate, with a cloud of possible errors.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(axl), FadeIn(ticks)], rt=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(xd), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.01), Create(e0), FadeIn(st0),
                      run_time=2.0)

        model = VGroup(MathTex(r"\mathbf x_{k+1} = F\,\mathbf x_k + \mathbf w_k", font_size=MS),
                       MathTex(r"\mathbf w_k \sim N(\mathbf 0, Q)", font_size=MS, color=GREY_B),
                       MathTex(r"\mathbf z_k = H\,\mathbf x_k + \mathbf v_k", font_size=MS),
                       MathTex(r"\mathbf v_k \sim N(\mathbf 0, R)", font_size=MS, color=GREY_B),
                       Text("white, uncorrelated", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.28)
        self.fitw(model, RW - 0.2)
        model.move_to([RX, 0.55, 0])
        assert model.get_bottom()[1] > st0.get_top()[1] + 0.1
        txt = ("The model has two lines. The next state is F times x, plus a process noise w. Its covariance is Q. The "
               "measurement z is H times x, plus a noise v, with covariance R. Both noises are white, and they are "
               "uncorrelated.")
        with self.S(txt, cite="M&C Table 12.2, p. 467; pp. 464–465, Eq. (12.128); NFBP §1.1, pp. 2–3, Eqs. (1.5), (1.8), (1.9), (1.13)–(1.16)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(model[0]), FadeIn(model[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(model[2]), FadeIn(model[3]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(model[4]), run_time=0.8)

        fm = VGroup(VGroup(MathTex(r"F =", font_size=MS), matrix_tex(F, decimals=0, font_size=MS)).arrange(RIGHT, buff=0.15),
                    MathTex(r"\Delta t = 1\ \mathrm s", font_size=MS, color=GREY_B)).arrange(RIGHT, buff=0.5)
        self.fitw(fm, RW - 0.2)
        fm.move_to([RX, 1.6, 0])
        q = VGroup(Text("no measurement:", font_size=TX, color=EC), Text("what happens?", font_size=TX, color=EC)
                   ).arrange(DOWN, buff=0.15)
        self.fitw(q, RW - 0.2)
        q.move_to([RX, 0.0, 0])
        with self.S("Before I show it. With no measurement, what does the ellipse do?", tone="question") as t:
            self.swap([FadeIn(fm), FadeIn(q)], keep=[hd, ax, axl, ticks, dots, e0, xd, st0], rt=1.0)
        self.wait(PAUSE)

        # same parametrisation: e0's points mapped through F (the in-between maps I + t(F - I) have det 1,
        # so the area stays the same during the Transform), then the square root of P- closest to F Sq0
        Sq1 = F @ sqrt_cov(P_PLUS)
        A = sqrt_cov(P_MINUS)
        W_, _, Vt_ = np.linalg.svd(np.linalg.solve(A, Sq1))
        Sq2 = A @ (W_ @ Vt_)
        assert all(abs(np.linalg.det(np.eye(2) + t_ * (F - np.eye(2))) - 1) < 1e-12 for t_ in np.linspace(0, 1, 11))
        e1 = ellipse(P_ORG, X_MINUS, FPF, KP, Sq=Sq1)
        e2 = ellipse(P_ORG, X_MINUS, P_MINUS, KP, Sq=Sq2)
        d1 = cloud(P_ORG, cb, KP)
        d2 = cloud(P_ORG, cc, KP)
        lf = Text("F: tilts, same area", font_size=TS, color=EC)
        lq = Text("Q: it grows", font_size=TS, color=EC)
        lg = VGroup(lf, lq).arrange(DOWN, buff=0.25)
        self.fitw(lg, RW - 0.2)
        lg.move_to([RX, 0.0, 0])
        txt = ("Watch. F moves each position by its velocity, times one second. The ellipse tilts, but its area stays "
               "the same. Then Q adds new uncertainty, and the ellipse grows.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), Transform(dots, d1), Transform(e0, e1), xd.animate.move_to(pp(*X_MINUS)),
                      run_time=2.2)
            self.at(t, T[1][0])
            self.play(FadeIn(lf), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Transform(dots, d2), Transform(e0, e2), FadeIn(lq), run_time=1.8)

        pred = VGroup(MathTex(r"\hat{\mathbf x}^-_{k+1} = F\,\hat{\mathbf x}^+_k", font_size=MT, color=EC),
                      MathTex(r"P^-_{k+1} = F\,P^+_k\,F^T + Q", font_size=MT, color=EC),
                      VGroup(Text("minus: prior, before z", font_size=TS, color=GREY_B),
                             Text("plus: posterior, after z", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
                      ).arrange(DOWN, buff=0.4)
        for m_ in pred:
            self.fitw(m_, RW - 0.2)
        pred.move_to([RX, 0.9, 0])
        txt = ("That is the linear map rule of lesson one, plus Q. The predicted estimate is F times x hat plus. Its "
               "covariance is F, times P plus, times F transpose, plus Q. Minus marks values before the measurement, "
               "plus marks values after it.")
        with self.S(txt, cite="M&C §12.3.7.1, pp. 464–466, Eqs. (12.122), (12.129), (12.131)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pred[0])], keep=[hd, ax, axl, ticks, dots, e0, xd, st0], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(pred[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(pred[2]), run_time=0.8)

        pm = VGroup(MathTex(r"P^- =", font_size=MS), matrix_tex(P_MINUS, decimals=2, font_size=MS)).arrange(RIGHT, buff=0.15)
        self.fitw(pm, RW - 0.2)
        pm.move_to([RX, -2.1, 0])
        txt = ("Let's compute it. The position variance grows from four to five point two five. And the corner terms "
               "become one. Position and velocity errors are now correlated.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(st0), FadeIn(pm), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(pm[1], color=EC, scale_factor=1.06), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(e0, color=WHITE, scale_factor=1.04), run_time=1.2)

        with self.S("The prediction step pushes the cloud through F, and Q adds new uncertainty.",
                    cite="M&C Eqs. (12.129), (12.131), pp. 465–466", tone="key") as t:
            self.play(Indicate(pred[1], color=EC, scale_factor=1.06), run_time=1.5)

    # ==================================================================
    # 3 · Update: the surprise corrects
    # ==================================================================
    def ch_update(self):
        hd = self.heading("3 · Update: the surprise corrects")
        ax, axl, ticks = phase_axes()
        e_m = ellipse(P_ORG, X_MINUS, P_MINUS, KP)
        xm = Dot(pp(*X_MINUS), radius=0.12, color=EC)
        sbox = (PBOX[0], PBOX[1], YAX + 0.03, PBOX[3] - 0.55)    # above the axis, below the z label
        stp = strip(P_ORG, KP, [1.0, 0.0], Z[0], 1.0, sbox)
        zl = MathTex(r"z = 4\ \mathrm m", font_size=MS, color=BC).next_to(axl[1], RIGHT, buff=0.45)
        assert zl.get_right()[0] < PBOX[1] and zl.get_left()[0] < pp(Z[0], 0)[0] < zl.get_right()[0]
        # the innovation along the position axis
        ya = YAX - 1.2
        nu_ar = ok(arrow2([pp(X_MINUS[0], 0)[0], ya, 0], [pp(Z[0], 0)[0], ya, 0], WHITE, 6, 0.2))
        nu_l = MathTex(r"\nu", font_size=MT, color=WHITE).next_to(nu_ar, LEFT, buff=0.15)
        nu_eq = VGroup(MathTex(r"\nu = \mathbf z - H\hat{\mathbf x}^-", font_size=MS),
                       MathTex(r"= 4 - 2 = 2\ \mathrm m", font_size=MS)).arrange(RIGHT, buff=0.2)
        hrow = VGroup(MathTex(r"H =", font_size=MS), matrix_tex(H, decimals=0, font_size=MS),
                      MathTex(r"R = 1\ \mathrm{m^2}", font_size=MS, color=GREY_B)).arrange(RIGHT, buff=0.2)
        hrow[2].shift(0.3 * RIGHT)
        top = VGroup(hrow, nu_eq).arrange(DOWN, buff=0.35)
        self.fitw(top, RW - 0.2)
        top.move_to([RX, 2.0, 0])
        txt = ("Now a measurement arrives. The position sensor reads four meters, with a sigma of one meter. You "
               "predicted two. The difference is the innovation, nu. It is your surprise.")
        with self.S(txt, cite="M&C §12.3.7.1, p. 464, Eq. (12.122); NFBP §1.1.5, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(axl), FadeIn(ticks), FadeIn(e_m), FadeIn(xm)], rt=1.0)
            self.play(FadeIn(stp), FadeIn(zl), FadeIn(hrow), run_time=1.2)
            self.at(t, T[3][0])
            self.play(GrowArrow(nu_ar), FadeIn(nu_l), FadeIn(nu_eq), run_time=1.2)

        s_eq = VGroup(MathTex(r"S = H\,P^-H^T + R", font_size=MT, color=EC),
                      MathTex(r"= 5.25 + 1 = 6.25\ \mathrm{m^2}", font_size=MS)).arrange(DOWN, buff=0.25)
        self.fitw(s_eq, RW - 0.2)
        s_eq.move_to([RX, 0.2, 0])
        sq = np.sqrt(S[0, 0])
        sbar = ok(Line([pp(X_MINUS[0] - sq, 0)[0], ya - 0.5, 0], [pp(X_MINUS[0] + sq, 0)[0], ya - 0.5, 0],
                       color=EC, stroke_width=8))
        sbl = MathTex(r"\pm\sqrt S", font_size=MS, color=EC).next_to(sbar, LEFT, buff=0.15)
        txt = ("The covariance of nu is S. That is H, times P minus, times H transpose, plus R. It tells you how big a "
               "surprise should be. Here S is six point two five, so a surprise of two is well within one sigma.")
        with self.S(txt, cite="Chen et al. 2018, §II.A, Eqs. (9), (13); M&C Eq. (12.126), p. 464") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(s_eq[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(sbar), FadeIn(sbl), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(s_eq[1]), run_time=1.0)

        upd = VGroup(MathTex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\,\nu", font_size=MT, color=EC),
                     Text("K: the smallest trace of P⁺", font_size=TS, color=GREY_B),
                     Text("derive it yourself: D3, D4", font_size=TS, color=EC)).arrange(DOWN, buff=0.3)
        self.fitw(upd, RW - 0.2)
        upd.move_to([RX, 0.1, 0])
        txt = ("Then you correct the prediction. The new estimate is x hat minus, plus a gain K, times nu. The Kalman "
               "gain is the K that makes the trace of P plus smallest. You derive it yourself, in D three and D four.")
        with self.S(txt, cite="M&C §12.3.7.1, pp. 463–464, Eqs. (12.122), (12.125)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(upd[0])], keep=[hd, ax, axl, ticks, e_m, xm, stp, zl, top, nu_ar, nu_l], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(upd[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(upd[2]), run_time=1.0)

        e_p = ellipse(P_ORG, X_UPD, P_UPD, KP, color=WHITE)
        xp = Dot(pp(*X_UPD), radius=0.12, color=WHITE)
        mv = ok(arrow2(pp(*X_MINUS), pp(*X_UPD), WHITE, 6, 0.2))
        vel = VGroup(Text("velocity:", font_size=TS, color=GREY_B),
                     MathTex(rf"{X_MINUS[1]:.2f} \to {X_UPD[1]:.2f}\ \mathrm{{m/s}}", font_size=MS)).arrange(RIGHT, buff=0.2)
        self.fitw(vel, RW - 0.2)
        vel.move_to([RX, -2.2, 0])
        txt = ("Let's see what it does. The estimate moves toward the measurement, but only part of the way. And look. "
               "The velocity changes too, although you measured only position. The tilted ellipse links the two.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(GrowArrow(mv), xm.animate.set_opacity(0.4), run_time=1.5)
            self.play(FadeIn(xp), Create(e_p), e_m.animate.set_stroke(opacity=0.4), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(vel), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Indicate(e_m, color=EC, scale_factor=1.04), run_time=1.2)

        txt = ("In plain words, the filter moves from its prediction toward the measurement. The gain decides how far, "
               "for every part of the state.")
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(mv, color=WHITE, scale_factor=1.1), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(vel, color=EC, scale_factor=1.06), run_time=1.2)

        q = Text("a very uncertain prediction?", font_size=TX, color=EC)
        self.fitw(q, RW - 0.2)
        q.move_to(vel)
        with self.S("Before I show it. Your prediction is very uncertain. Who gets more weight?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, ax, axl, ticks, e_m, xm, stp, zl, top, nu_ar, nu_l, upd, e_p, xp, mv],
                      rt=0.8)
        self.wait(PAUSE)

        e_w = ellipse(P_ORG, X_MINUS, WIDE * P_MINUS, KP, Sq=np.sqrt(WIDE) * sqrt_cov(P_MINUS))
        e_wp = ellipse(P_ORG, X_WIDE, P_WIDE, KP, color=WHITE)
        xw = Dot(pp(*X_WIDE), radius=0.12, color=WHITE)
        mvw = ok(arrow2(pp(*X_MINUS), pp(*X_WIDE), WHITE, 6, 0.2))
        ans = Text("the measurement", font_size=TX, color=BC)
        self.fitw(ans, RW - 0.2)
        ans.move_to(q)
        txt = ("The measurement. With a wide ellipse, the estimate jumps almost all the way to the measurement line. A large covariance puts "
               "more weight on the residual. A small one trusts the old estimate more.")
        with self.S(txt, cite="M&C §12.3.3, pp. 453–454") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(ans), FadeOut(e_p), FadeOut(xp), FadeOut(mv), Transform(e_m, e_w), run_time=1.5)
            self.play(GrowArrow(mvw), FadeIn(xw), Create(e_wp), run_time=1.5)

        with self.S("The update adds K times the surprise. The more uncertain the prediction, the more the measurement "
                    "counts.", cite="M&C §12.3.3, pp. 453–454; Eq. (12.122), p. 464", tone="key") as t:
            self.play(Indicate(upd[0], color=EC, scale_factor=1.06), run_time=1.5)

    # ==================================================================
    # 4 · The Joseph form
    # ==================================================================
    def ch_joseph(self):
        hd = self.heading("4 · The Joseph form")
        jbox = VGroup(Text("Joseph form", font_size=40, color=OKC),
                      Text("P⁺ for any gain K", font_size=TX, color=WHITE),
                      Text("derive it yourself: D4", font_size=TS, color=EC)).arrange(DOWN, buff=0.3)
        frame_j = ok(SurroundingRectangle(jbox, color=OKC, buff=0.3, stroke_width=5))
        jg = VGroup(frame_j, jbox).move_to([0, 1.45, 0])
        txt = ("Now the covariance after the update. Write the new error with the old error and the noise, and take its "
               "covariance. That gives the Joseph form. It holds for any gain.")
        with self.S(txt, cite="M&C §12.3.7.1, p. 464, Eq. (12.124); NFBP §1.1.5, p. 6, Eqs. (1.39)–(1.41)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[2][0])
            self.play(Create(frame_j), FadeIn(jbox[0]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(jbox[1]), FadeIn(jbox[2]), run_time=1.0)

        sf = VGroup(Text("short form", font_size=40, color=WHITE),
                    MathTex(r"P^+ = (I - K H)\,P^-", font_size=MT),
                    Text("equal to Joseph only for the optimal K", font_size=TS, color=EC)).arrange(DOWN, buff=0.3)
        self.fitw(sf, CX1 - CX0 - 0.6)
        sf.move_to([0, -1.75, 0])
        txt = ("Put in the optimal gain, and simplify. You get the short form, I minus K times H, all times P minus. The "
               "two agree only for the optimal gain.")
        with self.S(txt, cite="M&C Eq. (12.127), p. 465; NFBP §1.1.5, p. 6; §2.3.1, p. 26") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(sf[0]), FadeIn(sf[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(sf[2]), run_time=1.0)

        ekf = Text("Module 6, EKF: the gain is never exactly optimal", font_size=TS, color=GREY_B)
        self.fitw(ekf, CX1 - CX0 - 0.6)
        q = Text("gain off: trust the short form?", font_size=TX, color=EC)
        qq = VGroup(ekf, q).arrange(DOWN, buff=0.35).move_to([0, -0.75, 0])
        assert qq.get_top()[1] < jg.get_bottom()[1] - 0.25 and jg.get_top()[1] < CY1
        txt = ("This matters. In the extended filter of Module six, the gain cannot be exactly optimal.")
        with self.S(txt, cite="NFBP §1.1.5, p. 6") as t:
            self.swap([FadeIn(ekf), sf[1].animate.move_to([0, -2.4, 0])], keep=[hd, jg, sf[1]], rt=1.0)
        with self.S("Before I show it. Your gain is off. Can you still trust the short form?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        # Monte Carlo: errors after an update with a gain that is off
        k6 = 0.55
        O = np.array([LX + 0.15, 0.05, 0])
        bl = O + np.array([-2.6, -2.45, 0])                                        # corner of the L-shaped frame
        axe = VGroup(ok(arrow2(bl, bl + 5.3 * RIGHT, NC, 4, 0.18)), ok(arrow2(bl, bl + 4.95 * UP, NC, 4, 0.18)))
        zt = VGroup(ok(Line(O + (bl[1] - O[1] - 0.1) * UP, O + (bl[1] - O[1] + 0.1) * UP, color=NC, stroke_width=4)),
                    ok(Line([bl[0] - 0.1, O[1], 0], [bl[0] + 0.1, O[1], 0], color=NC, stroke_width=4)))
        axl = VGroup(Text("position error", font_size=TS, color=NC).next_to(bl + 2.65 * RIGHT, DOWN, buff=0.12),
                     Text("velocity error", font_size=TS, color=NC).next_to(bl + 4.95 * UP, RIGHT, buff=0.15)
                     .shift(0.2 * DOWN), zt)
        sub = E_PLUS[:400]
        sub = sub[(np.abs(sub[:, 0]) < 4.4) & (np.abs(sub[:, 1]) < 3.8)][:300]
        assert len(sub) == 300
        dots = cloud(O, sub, k6, r=0.04)
        ej = ellipse(O, np.zeros(2), P_J, k6, color=OKC)
        mc = Text("10 000 simulated errors", font_size=TS, color=GREY_B)
        lj = Text("Joseph: fits the cloud", font_size=TS, color=OKC)
        ps = VGroup(MathTex(r"(I - K H)\,P^- =", font_size=MS, color=BAD),
                    matrix_tex(P_SHORT, decimals=2, font_size=MS)).arrange(DOWN, buff=0.25)
        ns = Text("not symmetric", font_size=TX, color=BAD)
        right = VGroup(mc, lj, ps, ns).arrange(DOWN, buff=0.35)
        self.fitw(right, RW - 0.2)
        right.move_to([RX, 0.0, 0])
        # boxes around the two off-diagonal entries, found from the glyph positions
        mw, mcn = ps[1].width, ps[1].get_center()
        inner = [g for g in ps[1][0] if abs(g.get_center()[0] - mcn[0]) < 0.4 * mw]
        tr = VGroup(*[g for g in inner if g.get_center()[0] > mcn[0] and g.get_center()[1] > mcn[1]])
        bl_ = VGroup(*[g for g in inner if g.get_center()[0] < mcn[0] and g.get_center()[1] < mcn[1]])
        assert len(tr) == 4 and len(bl_) == 5                                      # "0.50" and "-1.62"
        corner = VGroup(*[SurroundingRectangle(e, color=BAD, buff=0.1, stroke_width=5, corner_radius=0.1)
                          for e in (tr, bl_)])
        ok(corner, *corner)
        txt = ("Let's compute it with a gain that is off, and simulate ten thousand errors. The Joseph covariance fits "
               "the cloud. The short form is not even symmetric.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axe), FadeIn(axl), FadeIn(mc)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.01), run_time=1.6)
            self.at(t, T[1][0])
            self.play(Create(ej), FadeIn(lj), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(ps), FadeIn(ns), run_time=1.0)
            self.play(Create(corner), run_time=0.8)

        r2 = VGroup(Text("round-off:", font_size=TX, color=WHITE),
                    Text("Joseph is a sum of symmetric terms", font_size=TS, color=OKC),
                    Text("a P that is not positive definite:", font_size=TS, color=GREY_B),
                    Text("much less likely, not impossible", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(r2, CX1 - CX0 - 0.6)
        r2.move_to([0, 1.2, 0])
        txt = ("Round-off is the second reason. Joseph's form is a sum of symmetric terms. A covariance that is not "
               "positive definite becomes much less likely, though not impossible.")
        with self.S(txt, cite="NFBP §1.1.5, p. 6; M&C §12.3.7.4, p. 468") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(r2[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(r2[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(r2[2]), FadeIn(r2[3]), run_time=1.0)

        sp = VGroup(Text("single precision", font_size=TX, color=WHITE),
                    Text("prior 100 m, sensor 1 cm", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2)
        res = VGroup(VGroup(Text("short form:", font_size=TX, color=BAD),
                            MathTex(r"\sigma_p^2 = 0", font_size=MT, color=BAD)).arrange(RIGHT, buff=0.3),
                     VGroup(Text("Joseph:", font_size=TX, color=OKC),
                            MathTex(r"\sigma_p^2 = 1.0\times 10^{-4}\ \mathrm{m^2}", font_size=MT, color=OKC)
                            ).arrange(RIGHT, buff=0.3),
                     VGroup(Text("exact:", font_size=TX, color=GREY_B),
                            MathTex(r"\sigma_p^2 = 1.0\times 10^{-4}\ \mathrm{m^2}", font_size=MT, color=GREY_B)
                            ).arrange(RIGHT, buff=0.3)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        grp = VGroup(sp, res).arrange(DOWN, buff=0.45)
        self.fitw(grp, CX1 - CX0 - 0.6)
        grp.move_to([0, -0.2, 0])
        txt = ("Let's compute it in single precision. The prior sigma is a hundred meters. The sensor sigma is one "
               "centimeter. The short form says the position variance is zero. Joseph gets it right.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sp)], keep=[hd], rt=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(res[0]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(res[1]), FadeIn(res[2]), run_time=1.0)

        cj = self.joseph_plot()

        with self.S("The Joseph form is right for any gain, and safer with round-off. It costs a few more matrix "
                    "products.", cite="M&C §12.3.3, p. 453, Eq. (12.91); §12.3.7.1, p. 464; NFBP §1.1.5, p. 6",
                    tone="key") as t:
            self.play(Indicate(cj, color=OKC, scale_factor=1.03), run_time=1.5)

    def joseph_plot(self):
        hd = self._headings[-1]
        x0, x1, y0, y1 = -5.6, 2.2, -2.5, 2.4
        vmin, vmax, kmax = -2.0, 4.4, 1.4

        def Pt(k, v):
            return np.array([x0 + (x1 - x0) * k / kmax, y0 + (y1 - y0) * (v - vmin) / (vmax - vmin), 0])
        ks = np.linspace(0.0, kmax, 71)
        jv = (1 - ks) ** 2 * PS_ + ks ** 2 * RS_
        sv = (1 - ks) * PS_
        axes = VGroup(ok(arrow2(Pt(0, 0), [x1 + 0.4, Pt(0, 0)[1], 0], GREY_B, 5, 0.2)),
                      ok(arrow2(Pt(0, vmin), [x0, y1 + 0.35, 0], GREY_B, 5, 0.2)))
        gl = MathTex("K", font_size=MS, color=GREY_B).next_to([x1 + 0.4, Pt(0, 0)[1], 0], DOWN, buff=0.15)
        one = VGroup(ok(Line(Pt(1, 0) + 0.12 * DOWN, Pt(1, 0) + 0.12 * UP, color=GREY_B, stroke_width=4)),
                     MathTex("1", font_size=MS, color=GREY_B).next_to(Pt(1, 0), UP, buff=0.2))
        cj = polyline([Pt(k, v) for k, v in zip(ks, jv)], OKC, 7)
        cs = polyline([Pt(k, v) for k, v in zip(ks, sv)], BAD, 7)
        kd = dashed(Pt(KS_, vmin), Pt(KS_, vmax - 0.6), EC, 4)
        kl = MathTex(r"K^*", font_size=MS, color=EC).next_to(Pt(KS_, vmax - 0.6), UP, buff=0.1)
        leg = VGroup(Text("true variance", font_size=TS, color=OKC), Text("(Joseph)", font_size=TS, color=OKC),
                     Text("short form", font_size=TS, color=BAD), Text("scalar example", font_size=TS, color=GREY_B)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        leg[2].shift(0.2 * DOWN)
        leg[3].shift(0.4 * DOWN)
        self.fitw(leg, CX1 - x1 - 0.9)
        leg.move_to([(x1 + 0.6 + CX1) / 2, 0.6, 0])
        txt = ("There is a third reason. Here is the true variance against the gain, in a scalar example. Near the best "
               "gain the curve is flat, so a small gain error costs little. The short form is a straight line through "
               "that point. It is wrong at first order, and beyond a gain of one it even drops below zero.")
        with self.S(txt, cite="Åström and Murray §8.4, p. 8-19 (completed square)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(gl), FadeIn(one)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(cj), FadeIn(leg[0]), FadeIn(leg[1]), FadeIn(leg[3]), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Create(kd), FadeIn(kl), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(cs), FadeIn(leg[2]), run_time=1.8)
            self.at(t, T[4][0] - 0.2)
            self.play(Indicate(cs, color=BAD, scale_factor=1.03), run_time=1.2)
        return cj

    # ==================================================================
    # 5 · Kalman filter = least squares
    # ==================================================================
    def ch_batch(self):
        hd = self.heading("5 · Kalman filter = least squares")
        lines = VGroup(MathTex(r"Q = 0", font_size=MT, color=EC),
                       MathTex(r"\mathbf x_k = F^k\,\mathbf x_0", font_size=MT),
                       MathTex(r"\mathbf z_k = H F^k\,\mathbf x_0 + \mathbf v_k", font_size=MT),
                       Text("batch least squares for x₀, prior = one more measurement", font_size=TS, color=GREY_B)
                       ).arrange(DOWN, buff=0.45)
        self.fitw(lines, CX1 - CX0 - 0.6)
        lines.move_to(center_of(CBOX))
        txt = ("Last idea. Set Q to zero. Then every state is F to the k, times x zero. So every measurement is a "
               "measurement of x zero, and batch least squares can solve for it, with the prior as one more measurement.")
        with self.S(txt, cite="M&C §12.3.3, p. 453; §12.3.7.1, p. 464") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(lines[0])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lines[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(lines[2]), run_time=1.0)
            self.play(FadeIn(lines[3]), run_time=1.0)

        # the plot: a random constant, 25 measurements
        x0, x1, y0, y1 = -5.6, 2.8, -2.15, 2.3
        LGX = (x1 + 0.5 + CX1) / 2
        LGW = CX1 - x1 - 0.7
        vmin, vmax = -1.0, 3.5

        def Pt(k, v):
            return np.array([x0 + (x1 - x0) * k / N5, y0 + (y1 - y0) * (v - vmin) / (vmax - vmin), 0])
        axes = VGroup(ok(arrow2(Pt(0, vmin), [x1 + 0.4, Pt(0, vmin)[1], 0], GREY_B, 5, 0.2)),
                      ok(arrow2(Pt(0, vmin), [x0, y1 + 0.35, 0], GREY_B, 5, 0.2)))
        ticks = VGroup()
        for k in (0, 10, 20):
            p = Pt(k, vmin)
            ticks.add(ok(Line(p + 0.12 * DOWN, p + 0.12 * UP, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(k), font_size=MS, color=GREY_B).move_to(p + 0.45 * DOWN))
        for v in (0, 1, 2, 3):
            p = Pt(0, v)
            ticks.add(ok(Line(p + 0.12 * LEFT, p + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(v), font_size=MS, color=GREY_B).next_to(p, LEFT, buff=0.38))
        xl = Text("step k", font_size=TS, color=GREY_B).move_to(Pt(15, vmin) + 0.45 * DOWN)
        zd = VGroup(*[ok(Dot(Pt(k + 1, Z5[k]), radius=0.07, color=GREY_B)) for k in range(N5)])
        kfl = polyline([Pt(k, KF5[k]) for k in range(N5 + 1)], EC, 7)
        rings = VGroup(*[ok(Circle(radius=0.13, color=BC, stroke_width=5).move_to(Pt(k, BATCH5[k]))) for k in range(N5 + 1)])
        leg = VGroup(Text("measurements", font_size=TS, color=GREY_B), Text("Kalman filter", font_size=TS, color=EC),
                     Text("batch", font_size=TS, color=BC)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        leg.move_to([LGX, 1.7, 0])
        self.fitw(leg, LGW)
        txt = ("Let's compute it. A constant, measured twenty five times with noise. The yellow line is the Kalman filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in zd], lag_ratio=0.05), FadeIn(leg[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(kfl), FadeIn(leg[1]), run_time=1.8)

        q = VGroup(Text("batch:", font_size=TS, color=EC), Text("how far off?", font_size=TS, color=EC)).arrange(DOWN, buff=0.12)
        self.fitw(q, LGW)
        q.move_to([LGX, -0.4, 0])
        with self.S("Before I show it. How far from this line is batch least squares?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        dlab = VGroup(Text("largest gap:", font_size=TS, color=BC),
                      MathTex(DIFF_TEX, font_size=MS, color=BC)).arrange(DOWN, buff=0.15)
        self.fitw(dlab, LGW)
        dlab.move_to(q)
        txt = ("Nowhere. The rings sit on the line. The largest gap is round-off. The Kalman gain is the gain of "
               "sequential least squares.")
        with self.S(txt, cite="M&C §12.3.7.1, p. 464; §12.3.3, p. 453") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), LaggedStart(*[Create(r) for r in rings], lag_ratio=0.08), FadeIn(leg[2]), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dlab), run_time=1.0)

        txt = ("In plain words, the filter does not beat least squares. It finds the same answer, without storing the "
               "old data.")
        with self.S(txt, cite="M&C §12.3.6, p. 462; Åström and Murray §8.4, p. 8-18", tone="plain") as t:
            self.play(Indicate(kfl, color=EC, scale_factor=1.03), run_time=1.5)

        # the innovations of the same run
        wmin, wmax = -4.6, 4.6

        def Pn(k, v):
            return np.array([x0 + (x1 - x0) * k / N5, (y0 + y1) / 2 + (y1 - y0) * v / (wmax - wmin), 0])
        axn = VGroup(ok(arrow2(Pn(0, 0), [x1 + 0.4, Pn(0, 0)[1], 0], GREY_B, 5, 0.2)),
                     ok(arrow2(Pn(0, wmin), [x0, y1 + 0.35, 0], GREY_B, 5, 0.2)))
        up = polyline([Pn(k + 1, 2 * np.sqrt(S5[k])) for k in range(N5)], EC, 5)
        lo = polyline([Pn(k + 1, -2 * np.sqrt(S5[k])) for k in range(N5)], EC, 5)
        nd = VGroup(*[ok(Dot(Pn(k + 1, NU5[k]), radius=0.08, color=WHITE)) for k in range(N5)])
        nl = VGroup(MathTex(r"\nu_k", font_size=MS, color=WHITE), MathTex(r"\pm 2\sqrt{S_k}", font_size=MS, color=EC)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fitw(nl, LGW)
        nl.move_to([LGX, 1.5, 0])
        wl = VGroup(Text("white:", font_size=TS, color=GREY_B), Text("no pattern", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(wl, LGW)
        wl.move_to([LGX, -0.6, 0])
        assert all(abs(NU5[k]) < wmax for k in range(N5)) and 2 * np.sqrt(S5[0]) < wmax
        txt = ("The same run shows the surprises, with a band of two square roots of S. For a correct filter, nu has zero "
               "mean and covariance S, and it is white. Lesson four turns this into a test.")
        with self.S(txt, cite="Chen et al. 2018, §II.A, Eqs. (13)–(15); Åström and Murray §8.4, p. 8-18") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axn), FadeIn(nl[0])], keep=[hd, xl], rt=1.0)
            self.play(LaggedStart(*[FadeIn(d) for d in nd], lag_ratio=0.05), run_time=1.5)
            self.play(Create(up), Create(lo), FadeIn(nl[1]), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(wl), run_time=1.0)

        with self.S("With Q equal to zero, the Kalman filter is batch least squares, one measurement at a time.",
                    cite="M&C §12.3.7.1, p. 464; §12.3.3, p. 453", tone="key") as t:
            self.play(Indicate(nd, color=EC, scale_factor=1.05), run_time=1.5)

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
        # 1: prior plus a strip
        c = mid(0)
        bx = (c[0] - 1.9, c[0] + 1.9, c[1] - 0.8, c[1] + 0.8)
        g = VGroup(strip(c, 0.38, H3[2], Y3[2], SIGS[2], bx), ellipse(c, XH2, PH2, 0.38, sw=5, color=GREY_B),
                   ellipse(c, XH3, PH3, 0.38, sw=5))
        out.append(VGroup(g, cap(0, Text("information adds", font_size=TS))))
        # 2: predict: tilt and grow
        c = mid(1) + 0.3 * DOWN
        kt = 0.2
        g = VGroup(ellipse(c, np.array([-1.0, -1.0]), P_PLUS, kt, sw=5, color=GREY_B),
                   ellipse(c, np.array([1.0, -1.0]), P_MINUS, kt, sw=5))
        out.append(VGroup(g, cap(1, MathTex(r"P^- = F P^+ F^T + Q", font_size=MS))))
        # 3: update: strip and posterior
        c = mid(2) + 0.3 * DOWN
        bx = (c[0] - 1.9, c[0] + 1.9, c[1] - 0.8, c[1] + 0.8)
        off = -np.array([3.0, 2.0])
        g = VGroup(strip(c, kt, [1.0, 0.0], Z[0] + off[0], 1.0, bx), ellipse(c, X_MINUS + off, P_MINUS, kt, sw=5),
                   ellipse(c, X_UPD + off, P_UPD, kt, sw=5, color=WHITE))
        out.append(VGroup(g, cap(2, MathTex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\nu", font_size=MS))))
        # 4: Joseph: cloud and ellipse
        c = mid(3)
        e4 = E_PLUS[:200]
        e4 = e4[(np.abs(e4[:, 0]) < 2.6) & (np.abs(e4[:, 1]) < 2.6)][:150]
        g = VGroup(cloud(c, e4, 0.25, r=0.03), ellipse(c, np.zeros(2), P_J, 0.25, sw=5, color=OKC))
        out.append(VGroup(g, cap(3, Text("Joseph: any gain", font_size=TS))))
        # 5: KF = batch
        c = mid(4)
        sx, sy = 3.0 / N5, 1.4 / 3.0
        org = c + np.array([-1.5, -0.75, 0])
        g = VGroup(polyline([org + np.array([sx * k, sy * (KF5[k] + 0.5), 0]) for k in range(N5 + 1)], EC, 5),
                   *[ok(Circle(radius=0.07, color=BC, stroke_width=4).move_to(org + np.array([sx * k, sy * (BATCH5[k] + 0.5), 0])))
                     for k in range(0, N5 + 1, 3)])
        out.append(VGroup(g, cap(4, Text("Q = 0: least squares", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Information adds, so your old estimate is one more measurement. The prediction step pushes the cloud through "
               "F, and adds Q. And the update adds K times the surprise. The Joseph form holds for any gain. And without "
               "process noise, the filter is least squares.")
        with self.S(txt, cite="M&C Eqs. (12.86), (12.122), (12.124), (12.129), (12.131); NFBP §1.1.5, p. 6",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            assert len(T) == 5
            self.play(Indicate(th[0][0], color=EC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EC),
                     Text("four functions  ·  gnclab check m05.L2", font_size=TX, color=GREY_B),
                     Text("mind the indexing convention  ·  D3, D4", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the four functions, and run the lesson check. Read the indexing "
               "convention first. And derive D three and D four on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
