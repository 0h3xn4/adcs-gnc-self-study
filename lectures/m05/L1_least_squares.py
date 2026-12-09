"""m05.L1 - Random vectors and least squares (animated lecture).

Built on the approved M01 lectures and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M04):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the sample clouds, the covariance ellipses, P in the body frame, the
  failing Cholesky factorisation, the eigenvalues, the least-squares estimates and their
  covariances, the condition numbers and the error curves of the two solvers;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m05.py, lesson m05 L1): the lecture does not show or say the
variance of a x1 + b x2 (derivation D1) or the fused estimate of two scalar measurements
(derivation D2). It does not say which affine map of z gives samples of N(m, P) (the lesson
leaves it to the learner; drill m05.cholesky, g_sample): the code only morphs the picture of
the cloud. It shows no numeric Cholesky factor and no rule for its entries (drill g_chol_entry),
no standard deviation of an average (g_mean_std), no slope variance of a line fit
(g_line_slope_var), and no value of cond(H^T H) for a given cond(H) (g_cond_square). It does
not substitute H = Q1 R1 into the normal equations and gives no formula for P from R1 (the
lesson's two QR tasks). It does not answer the lesson's "See it" question (fraction of samples
inside the two-sigma ellipse) or the "Check yourself" questions. It names D1, D2, the notebook
and "gnclab check m05.L1" instead.

Course conventions (lesson m05 L1): mean m, covariance P = E[(x - m)(x - m)^T], estimation
error e = x_true - x_hat; y = H x + v, E[v v^T] = R; J = (y - H x)^T W (y - H x) (M&C Eq. 12.80
has an extra factor 1/2, same minimiser); W = R^-1; P = (H^T R^-1 H)^-1. Passive attitude matrix
A_BN with r_B = A_BN r_N (Module 1). Every cited narration block is listed in
L1_least_squares.sources.md.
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
DOT_C = WHITE                     # samples of a random vector
EC = YELLOW                       # covariance ellipse, mean, highlights
NC = GREY_B                       # frame N (east, north)
BC = "#58c4dd"                    # frame B; measurement strips (the course's BLUE accent)
NE_C = RED                        # normal equations
QR_C = GREEN                      # QR
EARTH = "#1f4e79"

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
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------


def cov2(s1, s2, rho):
    """NFBP §2.1.1, Eq. (2.5): variances on the diagonal, rho s1 s2 off it."""
    return np.array([[s1 * s1, rho * s1 * s2], [rho * s1 * s2, s2 * s2]])


def sqrt_cov(P):
    """A matrix S with S S^T = P (eigen form, also for a semi-definite P). Drawing only."""
    w, V = np.linalg.eigh(P)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None)))


S1, S2, RHO = 2.0, 1.0, 0.6                       # chapter 1: east sigma 2 m, north sigma 1 m
P0 = cov2(S1, S2, RHO)
assert np.allclose(P0, [[4.0, 1.2], [1.2, 1.0]])
assert np.all(np.linalg.eigvalsh(P0) > 0)

# the sample cloud: one fixed set of standard normals, used for every picture
_rng = np.random.default_rng(4)
_Z = _rng.standard_normal((900, 2))
K = 0.5                                           # scene units per metre (cloud pictures)
EMAX, NMAX = 5.9, 5.0                             # metres: the cloud stays inside the picture

TH = 30.0                                         # chapter 2: b1 turned 30 deg from n1 (passive)
A_BN = np.array([[np.cos(TH * D2R), np.sin(TH * D2R)], [-np.sin(TH * D2R), np.cos(TH * D2R)]])
assert np.allclose(A_BN @ A_BN.T, np.eye(2)) and abs(np.linalg.det(A_BN) - 1) < 1e-12
PB = A_BN @ P0 @ A_BN.T
assert f"{PB[0, 0]:.2f}" == "4.29" and f"{PB[1, 1]:.2f}" == "0.71" and f"{PB[0, 1]:.2f}" == "-0.70"
RHO_B = PB[0, 1] / np.sqrt(PB[0, 0] * PB[1, 1])
assert RHO_B < 0 < RHO                                                 # "the correlation has changed its sign"
B_SHIFT = np.array([1.0, 0.8])                                          # metres, in B

M3 = np.array([0.8, 0.5])                                               # chapter 3: target mean, metres
P1 = cov2(S1, S2, 1.0)                                                  # rho exactly one
assert np.allclose(P1, [[4.0, 2.0], [2.0, 1.0]])
try:
    np.linalg.cholesky(P1)
    CHOL_FAILS = False
except np.linalg.LinAlgError as _e:
    CHOL_FAILS = True
    CHOL_MSG = str(_e)
assert CHOL_FAILS and "positive definite" in CHOL_MSG
EIG1 = np.linalg.eigvalsh(P1)
assert abs(EIG1[0]) < 1e-12 and abs(EIG1[1] - 5.0) < 1e-12               # eigenvalues 0 and 5
_L0 = np.linalg.cholesky(P0)                                            # internal only, never shown
assert np.allclose(_L0 @ _L0.T, P0) and abs(_L0[0, 1]) == 0.0           # lower triangular, L L^T = P


def cloud_states():
    """All positions (metres) every sample takes in the lecture; keep samples inside the picture."""
    L = {r: np.linalg.cholesky(cov2(S1, S2, r)) for r in (0.0, RHO, 0.95)}
    st = {f"rho{r}": _Z @ L[r].T for r in L}
    st["B"] = st[f"rho{RHO}"] @ A_BN.T
    st["Bshift"] = st["B"] + B_SHIFT
    st["z"] = _Z.copy()
    st["target"] = M3 + _Z @ _L0.T
    st["semi"] = M3 + _Z @ sqrt_cov(P1).T
    keep = np.ones(len(_Z), bool)
    for v in st.values():
        keep &= (np.abs(v[:, 0]) < EMAX) & (np.abs(v[:, 1]) < NMAX)
    keep &= np.cumsum(keep) <= 260
    return {k: v[keep] for k, v in st.items()}


CLOUD = cloud_states()
NDOT = len(CLOUD["z"])
assert NDOT == 260
_xs = CLOUD[f"rho{RHO}"]
_Ps = np.cov(_xs.T)
assert np.allclose(np.sqrt(np.diag(_Ps)), [S1, S2], rtol=0.1) and abs(np.corrcoef(_xs.T)[0, 1] - RHO) < 0.05          # the drawn cloud matches P (sample check)

# chapter 4: a position in the plane from measurements along three directions (metres)


def u2(deg):
    return np.array([np.cos(deg * D2R), np.sin(deg * D2R)])


DIRS = [0.0, 75.0, 130.0]
SIGS = [0.5, 1.0, 2.0]                                                  # the third one is poor
H3 = np.array([u2(d) for d in DIRS])
R3 = np.diag(np.array(SIGS) ** 2)
X_TRUE = np.array([0.0, 0.0])                                           # used only to make the data
V_NOISE = np.random.default_rng(2).normal(size=3) * np.array(SIGS)
Y3 = H3 @ X_TRUE + V_NOISE


def wls(H, R, y):
    """Weighted least squares with W = R^-1 (M&C Eqs. 12.80-12.81); solved with QR (whitened)."""
    Lw = np.linalg.cholesky(np.linalg.inv(R))
    Hw, yw = Lw.T @ H, Lw.T @ y
    q, r = np.linalg.qr(Hw)
    x = solve_triangular(r, q.T @ yw)
    P = np.linalg.inv(H.T @ np.linalg.inv(R) @ H)                       # M&C Eq. 12.102
    return x, P


XH2, PH2 = wls(H3[:2], R3[:2, :2], Y3[:2])
XH3, PH3 = wls(H3, R3, Y3)
W3 = np.linalg.inv(R3)
assert np.allclose(np.diag(W3), [4.0, 1.0, 0.25])
assert np.allclose(H3.T @ W3 @ H3 @ XH3, H3.T @ W3 @ Y3)                 # the normal equations hold
assert np.allclose(np.linalg.solve(H3[:2], Y3[:2]), XH2)                  # two lines: the crossing point
INFO = [np.outer(H3[i], H3[i]) / SIGS[i] ** 2 for i in range(3)]
assert np.allclose(np.linalg.inv(PH3), INFO[0] + INFO[1] + INFO[2])       # information adds (M&C Eq. 12.86)
AREA = np.sqrt(np.linalg.det(PH3) / np.linalg.det(PH2))
assert AREA < 1 and f"{(1 - AREA) * 100:.0f}" == "9"                      # "loses nine percent of its area"
assert f"{XH2[0]:.2f}" == "0.09" and f"{XH2[1]:.2f}" == "-0.57"
assert f"{XH3[0]:.2f}" == "0.11" and f"{XH3[1]:.2f}" == "-0.63"
COND_4 = np.linalg.cond(H3[:2])

# chapter 5: two directions ten degrees apart, sigma 0.2 m each
DIRS5 = [0.0, 10.0]
SIG5 = 0.2
H5 = np.array([u2(d) for d in DIRS5])
P5 = SIG5 ** 2 * np.linalg.inv(H5.T @ H5)
COND5 = np.linalg.cond(H5)
assert f"{COND5:.0f}" == "11" and 10 < COND5 < 12                       # "about eleven"
COND5_1 = np.linalg.cond(np.array([u2(0.0), u2(1.0)]))
assert COND5_1 > 100                                                    # "one degree apart: over a hundred"
assert COND_4 < 2


def solver_errors():
    """Test problems with exact data (zero residual), built from a chosen condition number as in
    Ipsen's Algorithm 2 (p. 13): H = Q1 diag(s) V^T. Relative error of the normal equations and of
    QR; median of five draws for each condition number."""
    rng = np.random.default_rng(1)
    m, n = 40, 6
    ks = np.arange(0.0, 9.01, 0.5)
    out = []
    for k in ks:
        en, eq, cs = [], [], []
        for _ in range(5):
            Q1, _r = np.linalg.qr(rng.normal(size=(m, n)))
            V, _r = np.linalg.qr(rng.normal(size=(n, n)))
            H = Q1 @ np.diag(np.logspace(0, -k, n)) @ V.T
            x = rng.normal(size=n)
            x /= np.linalg.norm(x)
            y = H @ x
            try:
                xn = np.linalg.solve(H.T @ H, H.T @ y)
                en.append(min(1.0, np.linalg.norm(xn - x)))
            except np.linalg.LinAlgError:
                en.append(1.0)
            q, r = np.linalg.qr(H)
            eq.append(np.linalg.norm(solve_triangular(r, q.T @ y) - x))
            cs.append(np.linalg.cond(H))
        out.append((np.log10(np.median(cs)), np.log10(max(np.median(en), 1e-17)), np.log10(max(np.median(eq), 1e-17))))
    return np.array(out)


ERR = solver_errors()
_fitN = np.polyfit(ERR[2:15, 0], ERR[2:15, 1], 1)
_fitQ = np.polyfit(ERR[2:, 0], ERR[2:, 2], 1)
assert 1.7 < _fitN[0] < 2.3                                             # "grows like the square"
assert 0.7 < _fitQ[0] < 1.3                                             # QR: about cond times eps
assert ERR[-3, 1] > -2.0 and ERR[-3, 2] < -8.0                          # at 1e8: NE useless, QR fine
assert np.all(ERR[4:, 2] < ERR[4:, 1] - 2)                              # QR always far smaller from cond 100 on
EPS = 2.0 ** -52
assert f"{EPS:.2e}" == "2.22e-16"


# ----------------------------------------------------------------------------
# drawing helpers (as in M04)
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


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


def gw_line(c, R, th):
    g = VGroup(Line(c, c + R * dirv(th), color=YELLOW, stroke_width=6), Dot(c + R * dirv(th), radius=0.1, color=YELLOW))
    for m in g:
        m.audit_ok = True
    return g


def chip(text, color, w=2.2, h=0.95, fs=TX):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))


def to3(p):
    return np.array([p[0], p[1], 0.0])


def cloud(O, pts, k=K, r=0.045, color=DOT_C, opacity=0.8):
    g = VGroup(*[Dot(O + k * to3(p), radius=r, color=color, fill_opacity=opacity) for p in pts])
    for d in g:
        d.audit_ok = True
    g.audit_ok = True
    return g


def ellipse(O, m, P, k=K, n_sig=2.0, color=EC, sw=6):
    """The n_sig contour of N(m, P): x^T P^-1 x = n_sig^2 (a line segment if P is singular)."""
    S = sqrt_cov(P)
    ts = np.linspace(0, 2 * np.pi, 121)
    pts = [O + k * to3(m + n_sig * S @ np.array([np.cos(t), np.sin(t)])) for t in ts]
    return polyline(pts, color, sw)


def axes_ne(O, k=K, el=5.8, nl=5.4, color=NC, labels=True):
    e = ok(arrow2(O + k * el * LEFT, O + k * el * RIGHT, color, 4, 0.18))
    n = ok(arrow2(O + k * nl * DOWN, O + k * nl * UP, color, 4, 0.18))
    g = VGroup(e, n)
    lab = VGroup()
    if labels:
        lab.add(Text("east", font_size=TS, color=color).next_to(e.get_end(), DOWN, buff=0.15).shift(0.2 * LEFT)
                .add_background_rectangle(color="#0b1a2e", opacity=0.85, buff=0.05).set_z_index(3))
        lab.add(Text("north", font_size=TS, color=color).next_to(n.get_end(), RIGHT, buff=0.15).shift(0.2 * DOWN))
    return g, lab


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


class Lecture(LectureScene):
    lecture_id = "m05.L1"
    title = "Random vectors and least squares"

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
        self.ch_cloud()
        self.ch_map()
        self.ch_sample()
        self.ch_wls()
        self.ch_qr()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 5 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # sketch: Earth, Moon, a path, a spacecraft with its uncertainty ellipse
        ec, mc = np.array([-5.4, -1.45, 0]), np.array([-1.0, 1.7, 0])
        earth = earth_disc(ec, 0.8)
        moon = ok(Circle(radius=0.38, color=GREY_B, stroke_width=4, fill_color=GREY_D, fill_opacity=1).move_to(mc))
        a0, a1 = ec + 0.85 * dirv(40), mc + 0.45 * dirv(200)
        nrm = np.cross([0, 0, 1.0], a1 - a0)
        nrm = nrm / np.linalg.norm(nrm)
        path_pts = [a0 + s * (a1 - a0) + 0.8 * np.sin(np.pi * s) * nrm for s in np.linspace(0, 1, 40)]
        path = ok(DashedVMobject(polyline(path_pts, GREY_B, 4), num_dashes=30))
        sc = path_pts[22]
        craft = Dot(sc, radius=0.11, color=WHITE)
        unc = ok(Ellipse(width=1.3, height=0.6, color=EC, stroke_width=6).rotate(30 * D2R).move_to(sc))
        sk = Text("sketch, not to scale", font_size=TS, color=GREY_B).move_to([LX, -2.85, 0])
        self.fitw(sk, LBOX[1] - LBOX[0] - 0.2)
        facts = VGroup(Text("NASA navigation filters:", font_size=TX, color=WHITE),
                       Text("Gemini, Apollo: dozens", font_size=TS, color=GREY_B),
                       Text("Shuttle: over 100 missions", font_size=TS, color=GREY_B),
                       Text("Apollo onboard filters:", font_size=TX, color=WHITE),
                       Text("a square-root factorization", font_size=TS, color=EC)).arrange(DOWN, aligned_edge=LEFT,
                                                                                           buff=0.25)
        facts[3].shift(0.25 * DOWN)
        facts[4].shift(0.25 * DOWN)
        self.fitw(facts, RW - 0.3)
        facts.move_to([RX + 0.1, 0.35, 0])
        src = Text("source: NFBP, NASA 2018", font_size=TS, color=GREY_B).move_to([RX, -2.85, 0])
        self.fitw(src, RW - 0.2)
        txt = ("Welcome to Module five. Since the days of Gemini and Apollo, NASA navigators have flown Kalman filters, on "
               "dozens of missions, and on over one hundred flights of the Space Shuttle. Each filter gives its best estimate, and "
               "it also tells you how good that estimate is.")
        with self.S(txt, cite="NFBP, Editor's Preface, p. v; M&C §12.3.1, p. 450") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeOut(card), FadeIn(earth), FadeIn(moon), Create(path), FadeIn(facts[0]), FadeIn(src),
                      run_time=1.2)
            self.play(FadeIn(facts[1]), FadeIn(facts[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(craft), Create(unc), FadeIn(sk), run_time=1.2)

        txt = ("And Apollo's onboard filters already used a square root factorization, to fight numerical problems. You "
               "will see why at the end of this lecture.")
        with self.S(txt, cite="NFBP §7.1, p. 63") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(facts[3]), FadeIn(facts[4]), run_time=1.0)
            self.play(Indicate(facts[4], color=EC, scale_factor=1.08), run_time=1.2)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module five, lesson one. Module four ended with real orbit data, from TLE sets and SGP four. Now you "
               "learn to estimate. Lesson two turns least squares into the Kalman filter. And Module six extends it to "
               "nonlinear models and to attitude.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Circumscribe(mods[3], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[4][0])
            self.play(Circumscribe(mods[5], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)

        # recap of M04 L4 -------------------------------------------------------
        h_back = band_title("From Module 4, lesson 4")
        th = self.m04l4_thumbs()
        txt = ("First, a look back. Each TLE holds mean elements. They belong with SGP four. One turn about z, by "
               "the Greenwich sidereal angle, takes TEME to the pseudo Earth fixed frame. Elevation is the angle above "
               "the local horizon.")
        with self.S(txt, cite="Vallado §9.9.1, p. 708; §3.7.4, p. 233, Eq. (3-90); §4.4.3, p. 263") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k, si in enumerate((1, 3, 4)):
                self.at(t, max(0.0, T[si][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · push a mean and a covariance through a linear map", font_size=TX),
            Text("2 · draw correlated samples with a Cholesky factor", font_size=TX),
            Text("3 · solve weighted least squares and give its covariance", font_size=TX),
            Text("4 · explain why the normal equations lose digits", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do four things. First, push a mean and a covariance through a linear map. Second, draw "
               "correlated samples. Cholesky factors make them. Third, solve weighted least squares, and give its covariance. "
               "Fourth, explain why the normal equations lose digits.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, si in enumerate((1, 2, 4, 5)):     # sentence 3 continues goal 2
                self.at(t, max(0.0, T[si][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["A cloud and its covariance", "Push the cloud through a matrix", "Samples from a Cholesky factor",
                        "Weighted least squares", "Keep your digits: QR", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m04l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: TLE -> SGP4
        c = mid(0)
        a = chip("TLE", WHITE, 1.3, 0.75)
        b = chip("SGP4", BC, 1.5, 0.75)
        a.move_to(c + 1.05 * LEFT)
        b.move_to(c + 1.05 * RIGHT)
        g = VGroup(a, b, ok(arrow2(a.get_right() + 0.05 * RIGHT, b.get_left() + 0.05 * LEFT, BC, 6, 0.18)))
        out.append(VGroup(g, cap(0, Text("SGP4 only", font_size=TS))))
        # 2: GMST turn (top view)
        c = mid(1)
        R = 1.0
        g = VGroup(earth_disc(c, R), gw_line(c, R, 50), ok(arrow2(c, c + (R + 0.8) * RIGHT, GREY_B, 6, 0.22)),
                   angle_arc(c, 0.5, 0, 50, YELLOW))
        out.append(VGroup(g, cap(1, MathTex(r"R_3(\theta_{GMST})\,\mathbf r_{TEME}", font_size=MS))))
        # 3: elevation above the local horizon
        c = mid(2)
        s0 = c + np.array([-1.3, -0.65, 0])
        g = VGroup(dashed(s0 + 0.2 * LEFT, s0 + 2.8 * RIGHT, GREY_B, 4), ok(arrow2(s0, s0 + 1.2 * UP, GREEN, 6, 0.18)),
                   ok(arrow2(s0, s0 + 2.4 * dirv(35), YELLOW, 6, 0.18)), angle_arc(s0, 0.65, 0, 35, YELLOW, 5))
        out.append(VGroup(g, cap(2, VGroup(Text("el: above the", font_size=TS), Text("local horizon", font_size=TS)).arrange(DOWN, buff=0.12))))
        return out

    # ==================================================================
    # 1 · A cloud and its covariance
    # ==================================================================
    def ch_cloud(self):
        hd = self.heading("1 · A cloud and its covariance")
        O = np.array([LX, -0.15, 0])
        ax, axl = axes_ne(O)
        dots = cloud(O, CLOUD[f"rho{RHO}"])
        txt = ("Measurements are never perfect. Picture the position error of a drone, east and north, in meters. Each dot "
               "is one possible error. Together, they form a cloud.")
        with self.S(txt, cite="M&C §12.3.1, p. 451") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(axl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.01), run_time=2.0)

        defs = VGroup(MathTex(r"\mathbf m = E[\mathbf x]", font_size=MS),
                      MathTex(r"P = E\big[(\mathbf x-\mathbf m)(\mathbf x-\mathbf m)^T\big]", font_size=MS),
                      MathTex(r"P = \begin{bmatrix}\sigma_1^2 & \rho\,\sigma_1\sigma_2\\ "
                              r"\rho\,\sigma_1\sigma_2 & \sigma_2^2\end{bmatrix}", font_size=MS)
                      ).arrange(DOWN, buff=0.45)
        self.fitw(defs, RW - 0.2)
        defs.move_to([RX, 0.9, 0])
        mean_dot = Dot(O, radius=0.12, color=EC)
        ell = ellipse(O, np.zeros(2), P0)
        gauss = Text("Gaussian: m and P say it all", font_size=TS, color=EC)
        self.fitw(gauss, RW - 0.2)
        gauss.move_to([RX, -2.4, 0])
        txt = ("Two things describe the cloud. The mean m is its center. The covariance P holds the variances on its "
               "diagonal. Off the diagonal sits rho, times sigma one, times sigma two. Rho is the correlation "
               "coefficient. For a Gaussian, the mean and P describe everything.")
        with self.S(txt, cite="NFBP App. A, p. 105, Eqs. (A.1)–(A.2); §2.1.1, p. 11, Eq. (2.5); Vallado §10.2.1, p. 747") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(mean_dot), FadeIn(defs[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(defs[1]), Create(ell), run_time=1.5)
            self.play(FadeIn(defs[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(defs[2], color=EC, scale_factor=1.06), run_time=1.2)
            self.at(t, T[5][0])
            self.play(FadeIn(gauss), run_time=1.0)

        num = VGroup(VGroup(MathTex(r"\sigma_1 = 2\ \mathrm m,\quad \sigma_2 = 1\ \mathrm m", font_size=MS),
                            MathTex(r"\rho = 0.6", font_size=MS)).arrange(DOWN, buff=0.25),
                     VGroup(MathTex(r"P =", font_size=MT),
                            matrix_tex(P0, decimals=1, font_size=MT),
                            MathTex(r"\mathrm{m^2}", font_size=MS)).arrange(RIGHT, buff=0.2)).arrange(DOWN, buff=0.5)
        self.fitw(num, RW - 0.2)
        num.move_to([RX, 0.6, 0])
        # shadows: plus/minus one sigma along each axis
        y_sh = O[1] - K * 4.6
        x_sh = O[0] - K * 5.6
        sh_e = VGroup(ok(Line(O + K * np.array([-S1, 0, 0]) + (y_sh - O[1]) * UP, O + K * np.array([S1, 0, 0]) + (y_sh - O[1]) * UP,
                              color=EC, stroke_width=8)),
                      MathTex(r"\pm\sigma_1", font_size=MS, color=EC))
        sh_e[1].next_to(sh_e[0], RIGHT, buff=0.2)
        sh_n = VGroup(ok(Line(O + K * np.array([0, -S2, 0]) + (x_sh - O[0]) * RIGHT, O + K * np.array([0, S2, 0]) + (x_sh - O[0]) * RIGHT,
                              color=EC, stroke_width=8)),
                      MathTex(r"\pm\sigma_2", font_size=MS, color=EC))
        sh_n[1].next_to(sh_n[0], UP, buff=0.15).align_to([CX0 + 0.1, 0, 0], LEFT)
        elab = Text("ellipse: 2σ contour", font_size=TS, color=EC)
        self.fitw(elab, RW - 0.2)
        elab.move_to([RX, -2.5, 0])
        txt = ("Let's put in numbers. East has a sigma of two meters, so its variance is four. North has a sigma of one "
               "meter. With rho at zero point six, the corner terms are one point two. Look at the bars beside the axes. "
               "Each bar spans plus or minus one sigma. The ellipse is drawn at two sigma.")
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(num[0])], keep=[hd, ax, axl, dots, mean_dot, ell], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(num[1]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Create(sh_e[0]), FadeIn(sh_e[1]), run_time=1.0)
            self.play(Create(sh_n[0]), FadeIn(sh_n[1]), run_time=1.0)
            self.at(t, T[6][0])
            self.play(FadeIn(elab), Indicate(ell, color=EC, scale_factor=1.04), run_time=1.2)
            ell.set_stroke(EC)

        q = Text("rho close to one?", font_size=TX, color=EC).move_to([RX, -1.6, 0])
        with self.S("Before I show it. What happens to the cloud when rho gets close to one?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        d95 = cloud(O, CLOUD["rho0.95"])
        e95 = ellipse(O, np.zeros(2), cov2(S1, S2, 0.95))
        d00 = cloud(O, CLOUD["rho0.0"])
        e00 = ellipse(O, np.zeros(2), cov2(S1, S2, 0.0))
        l95 = MathTex(r"\rho = 0.95", font_size=MS, color=EC).move_to([RX, -1.6, 0])
        l00 = MathTex(r"\rho = 0", font_size=MS, color=EC).move_to([RX, -1.6, 0])
        txt = ("The cloud collapses toward a line. The two errors now move together. And with rho at zero, the ellipse lines up "
               "with east and north.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(l95), Transform(dots, d95), Transform(ell, e95),
                      num[0][1].animate.set_opacity(0.2), num[1].animate.set_opacity(0.2), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeOut(l95), FadeIn(l00), Transform(dots, d00), Transform(ell, e00), run_time=2.0)

        d06 = cloud(O, CLOUD[f"rho{RHO}"])
        e06 = ellipse(O, np.zeros(2), P0)
        with self.S("The covariance is the shape of the cloud. Variances on the diagonal, correlations off it.",
                    cite="NFBP App. A, p. 105; §2.1.1, p. 11, Eq. (2.5)", tone="key") as t:
            self.play(FadeOut(l00), Transform(dots, d06), Transform(ell, e06),
                      num[0][1].animate.set_opacity(1.0), num[1].animate.set_opacity(1.0), run_time=1.6)
            self.play(Indicate(num[1], color=EC, scale_factor=1.06), run_time=1.2)

    # ==================================================================
    # 2 · Push the cloud through a matrix
    # ==================================================================
    def ch_map(self):
        hd = self.heading("2 · Push the cloud through a matrix")
        O = np.array([LX, -0.15, 0])
        ax, axl = axes_ne(O)
        dots = cloud(O, CLOUD[f"rho{RHO}"])
        ell = ellipse(O, np.zeros(2), P0)
        b1 = ok(arrow2(O, O + 2.7 * dirv(TH), BC, 7, 0.24))
        b2 = ok(arrow2(O, O + 2.0 * dirv(TH + 90), BC, 7, 0.24))
        bl = VGroup(MathTex(r"\mathbf b_1", font_size=MS, color=BC).move_to(O + 2.95 * dirv(TH) + 0.35 * UP),
                    MathTex(r"\mathbf b_2", font_size=MS, color=BC).move_to(O + 2.2 * dirv(TH + 90) + 0.45 * LEFT))
        arc = angle_arc(O, 1.0, 0, TH, BC, 5)
        # the angle is named in the free right column, not on the dense cloud
        thl = MathTex(r"\mathbf b_1:\ 30^\circ\ \text{from east}", font_size=MT, color=BC).move_to([RX, -1.6, 0])
        self.fitw(thl, RW - 0.2)
        txt = ("Here is a typical task. You know this error in the frame N, east and north. You need it in a body frame B, "
               "turned by thirty degrees.")
        with self.S(txt, cite="Vallado §10.2.1, p. 747") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(axl), FadeIn(dots), FadeIn(ell)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(b1), GrowArrow(b2), FadeIn(bl), run_time=1.2)
            self.play(Create(arc), FadeIn(thl), run_time=0.8)

        rules = VGroup(MathTex(r"\mathbf y = A\,\mathbf x + \mathbf b", font_size=MT),
                       MathTex(r"\mathbf m_y = A\,\mathbf m + \mathbf b", font_size=MT, color=EC),
                       MathTex(r"P_y = A\,P\,A^T", font_size=MT, color=EC)).arrange(DOWN, buff=0.45)
        rules.move_to([RX, 1.2, 0])
        box = ok(SurroundingRectangle(rules[1:], color=EC, buff=0.2, stroke_width=4))
        txt = ("Any linear map, y equals A x plus b, moves the cloud. The mean simply follows. m y equals A m plus b. The "
               "covariance picks up A on both sides. P y equals A, times P, times A transpose.")
        with self.S(txt, cite="M&C §12.3.2, p. 452, Eq. (12.83); Example 12.4, p. 460; Eq. (12.131), p. 466") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(rules[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rules[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(rules[2]), run_time=1.0)
            self.play(Create(box), run_time=0.8)

        # rotate the picture so that b1 points right: the cloud as seen in B
        rot_grp = VGroup(ax, dots, ell, b1, b2)
        pb = VGroup(MathTex(r"P_B = A_{BN}\,P_N\,A_{BN}^T", font_size=MS),
                    VGroup(MathTex(r"P_B =", font_size=MT), matrix_tex(PB, decimals=2, font_size=MT),
                           MathTex(r"\mathrm{m^2}", font_size=MS)).arrange(RIGHT, buff=0.2)).arrange(DOWN, buff=0.4)
        self.fitw(pb, RW - 0.2)
        pb.move_to([RX, -1.6, 0])
        assert pb.get_top()[1] < box.get_bottom()[1] - 0.1
        bl2 = VGroup(MathTex(r"\mathbf b_1", font_size=MS, color=BC).move_to(O + 2.9 * RIGHT + 0.62 * DOWN)
                     .add_background_rectangle(color="#0b1a2e", opacity=0.85, buff=0.05).set_z_index(3),
                     MathTex(r"\mathbf b_2", font_size=MS, color=BC).move_to(O + 2.2 * UP + 0.45 * LEFT))
        txt = ("Let's compute it, with A B N for the thirty degree turn. In B, the variances are four point two nine and "
               "zero point seven one. And the correlation has changed its sign.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(axl), FadeOut(bl), FadeOut(arc), FadeOut(thl), FadeIn(pb[0]), run_time=0.8)
            self.play(Rotate(rot_grp, angle=-TH * D2R, about_point=O), run_time=2.0)
            self.play(FadeIn(bl2), FadeIn(pb[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(pb[1][1], color=EC, scale_factor=1.08), run_time=1.2)

        with self.S("The cloud itself did not move. Only your point of view did. The rule turns the numbers for you.",
                    tone="plain") as t:
            self.play(Indicate(ell, color=WHITE, scale_factor=1.04), run_time=1.5)
            ell.set_stroke(EC, opacity=1.0)

        q = Text("add b: does P change?", font_size=TX, color=EC)
        self.fitw(q, RW - 0.2)
        q.move_to(pb[0])
        with self.S("Before I show it. You add a constant b to every sample. Does P change?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, rot_grp, bl2, rules, box, pb[1]], rt=0.8)
        self.wait(PAUSE)

        shift = K * to3(B_SHIFT)
        mdot = Dot(O, radius=0.12, color=EC)
        bvec = ok(arrow2(O, O + shift, EC, 6, 0.2))
        ans = MathTex(r"\mathbf m_y = \mathbf b,\quad P_y\ \text{unchanged}", font_size=MS, color=EC)
        self.fitw(ans, RW - 0.2)
        ans.move_to(pb[0])
        txt = ("No. The whole cloud slides, and its shape stays. The constant b changes the mean only. These rules use "
               "only the linearity of the expected value. So the cloud need not be Gaussian.")
        with self.S(txt, cite="M&C §12.3.2, p. 452; Example 12.4, p. 460") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(mdot), run_time=0.6)
            self.play(VGroup(dots, ell, mdot).animate.shift(shift), GrowArrow(bvec), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ans), run_time=1.0)

        with self.S("Mean, A m plus b. Covariance, A times P times A transpose.",
                    cite="M&C Example 12.4, p. 460; Eq. (12.131), p. 466", tone="key") as t:
            self.play(Indicate(rules[1:], color=EC, scale_factor=1.06), run_time=1.6)

    # ==================================================================
    # 3 · Samples from a Cholesky factor
    # ==================================================================
    def ch_sample(self):
        hd = self.heading("3 · Samples from a Cholesky factor")
        O = np.array([LX, -0.15, 0])
        ax, axl = axes_ne(O)
        zd = cloud(O, CLOUD["z"], color=BC)
        zc = ellipse(O, np.zeros(2), np.eye(2), color=BC)
        zl = MathTex(r"\mathbf z \sim N(\mathbf 0, I)", font_size=MS, color=BC)
        chol = VGroup(MathTex(r"P = L\,L^T", font_size=MT, color=EC),
                      VGroup(MathTex(r"L =", font_size=MT),
                             MathTex(r"\begin{bmatrix} * & 0\\ * & * \end{bmatrix}", font_size=MT)).arrange(RIGHT, buff=0.2),
                      Text("lower triangular", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        top = VGroup(zl, chol).arrange(DOWN, buff=0.4).move_to([RX, 0, 0]).align_to([0, CY1 - 0.1, 0], UP)
        txt = ("To simulate measurement noise, you draw random samples with a given covariance. Your generator gives "
               "independent standard normals, z. Their cloud is round. So factor P first. The Cholesky factor L is lower "
               "triangular, and L times L transpose gives P.")
        with self.S(txt, cite="NFBP App. A, pp. 105–106, Eqs. (A.3)–(A.5); M&C §12.3.6, p. 462") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(axl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in zd], lag_ratio=0.01), FadeIn(zl), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Create(zc), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(chol[0]), run_time=1.0)
            self.play(FadeIn(chol[1]), FadeIn(chol[2]), run_time=1.0)

        tgt = ok(DashedVMobject(ellipse(O, M3, P0, color=EC), num_dashes=40))
        tdot = Dot(O + K * to3(M3), radius=0.11, color=EC)
        q = VGroup(MathTex(r"\mathbf x = \;?\;(\mathbf z)", font_size=MT, color=EC),
                   Text("mean m, covariance P", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        q.move_to([RX, CY0 + 0.15 + q.height / 2, 0])
        assert q.get_top()[1] < top.get_bottom()[1] - 0.1
        txt = "Here is a question for you. Which linear map of z, plus a shift, gives mean m and covariance P?"
        with self.S(txt, tone="question") as t:
            self.play(Create(tgt), FadeIn(tdot), FadeIn(q), run_time=1.2)
        self.wait(PAUSE)

        morph = cloud(O, CLOUD["target"], color=DOT_C)
        task = VGroup(Text("use the rule of chapter 2", font_size=TS, color=GREY_B),
                      Text("your task in the notebook", font_size=TS, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(task, RW - 0.2)
        task.move_to(q)
        txt = ("Use the rule from chapter two, and write the answer down yourself. Your sampling function in the notebook "
               "needs it. Here is what that map does to the cloud.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(task), run_time=0.8)
            self.at(t, max(0.0, T[2][0] - 0.4))
            self.play(Transform(zd, morph), FadeOut(zc), run_time=2.0)

        # rho = 1: semi-definite
        semi = cloud(O, CLOUD["semi"], color=DOT_C)
        eseg = ellipse(O, M3, P1, color=EC)
        p1 = VGroup(MathTex(r"\rho = 1", font_size=MT, color=EC),
                    VGroup(MathTex(r"P =", font_size=MT), matrix_tex(P1, decimals=1, font_size=MT)).arrange(RIGHT, buff=0.2)
                    ).arrange(DOWN, buff=0.35).move_to([RX, 1.2, 0])
        q2 = Text("Cholesky now?", font_size=TX, color=EC).move_to([RX, -1.2, 0])
        with self.S("Before I show it. What if rho is exactly one?", tone="question") as t:
            self.wait(1.2)     # hold the finished target cloud
            self.swap([FadeIn(p1), FadeIn(q2), Transform(zd, semi), FadeIn(eseg)], keep=[hd, ax, axl, tdot, zd],
                      rt=1.5)
        self.wait(PAUSE)

        err = VGroup(Text("cholesky(P):", font_size=TS, color=GREY_B),
                     Text("not positive definite", font_size=TS, color=RED)).arrange(DOWN, buff=0.15)
        self.fitw(err, RW - 0.2)
        eig = VGroup(MathTex(r"P = V\,D\,V^T", font_size=MT, color=EC),
                     MathTex(r"D = \mathrm{diag}(%d,\ %d)" % (round(EIG1[1]), round(abs(EIG1[0]))), font_size=MS)
                     ).arrange(DOWN, buff=0.3)
        low = VGroup(err, eig).arrange(DOWN, buff=0.4).move_to([RX, -1.35, 0])
        assert low.get_top()[1] < p1.get_bottom()[1] - 0.1
        txt = ("Let's try it. The Cholesky routine refuses. This P is only semi definite. One direction is known perfectly, "
               "and its eigenvalue is zero. Use the eigen decomposition, V times D times V transpose, instead.")
        with self.S(txt, cite="NFBP App. A, p. 106, Eq. (A.7); M&C Example 12.4, p. 459") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q2), FadeIn(err), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(eseg, color=WHITE, scale_factor=1.05), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(eig[1]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(eig[0]), run_time=1.0)

        with self.S("Cholesky needs a positive definite P. For a semi definite P, use the eigen decomposition.",
                    cite="NFBP App. A, pp. 105–106, Eqs. (A.4), (A.7)", tone="key") as t:
            self.play(Indicate(eig[0], color=EC, scale_factor=1.08), run_time=1.5)

    # ==================================================================
    # 4 · Weighted least squares
    # ==================================================================
    def ch_wls(self):
        hd = self.heading("4 · Weighted least squares")
        model = VGroup(MathTex(r"\mathbf y = H\,\mathbf x + \mathbf v", font_size=60),
                       MathTex(r"E[\mathbf v] = \mathbf 0,\qquad E[\mathbf v\mathbf v^T] = R", font_size=MS)
                       ).arrange(DOWN, buff=0.4).move_to([0, 0.9, 0])
        hist = Text("Gauss and Legendre, early 19th century", font_size=TS, color=GREY_B).move_to([0, -1.4, 0])
        txt = ("In the early nineteenth century, Gauss and Legendre developed least squares. Here is the model. The "
               "measurements y equal H times x, plus noise v. The noise has zero mean, and covariance R.")
        with self.S(txt, cite="M&C §12.3.2, pp. 451–452, Eqs. (12.78)–(12.79)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(hist)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(model[0]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(model[1]), run_time=1.0)

        O = np.array([LX, -0.15, 0])
        k4 = 0.85
        pbox = (LBOX[0] + 0.1, LBOX[1] - 0.1, CY0 + 0.1, CY1 - 0.1)
        frame = ok(Rectangle(width=pbox[1] - pbox[0], height=pbox[3] - pbox[2], color=GREY_D, stroke_width=4)
                   .move_to([(pbox[0] + pbox[1]) / 2, (pbox[2] + pbox[3]) / 2, 0]))
        st = [strip(O, k4, H3[i], Y3[i], SIGS[i], pbox) for i in range(3)]
        slab = [MathTex(rf"\sigma = {SIGS[i]:g}\ \mathrm m", font_size=MS, color=BC) for i in range(3)]
        # each label sits on its own band: 0.5 m left of the vertical strip, 2 m in the top-right corner of the
        # third band (its centre line leaves the box through the right edge), 1 m at the bottom right
        slab[0].move_to(O + np.array([-1.3, 2.55, 0]))
        slab[1].move_to(O + np.array([1.55, -2.55, 0]))
        slab[2].move_to(O + np.array([2.1, 2.55, 0]))
        txt = ("Let's make it concrete. You want a position in the plane. Each measurement sees the position along one "
               "direction, and that pins it to a strip. The thinner the strip, the more accurate the measurement.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(frame), model[0].animate.scale(0.75).move_to([RX, 2.35, 0])], keep=[hd, model[0]], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(st[0]), FadeIn(slab[0]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(st[1]), FadeIn(slab[1]), run_time=1.2)

        eqs = VGroup(MathTex(r"J(\mathbf x) = (\mathbf y - H\mathbf x)^T\,W\,(\mathbf y - H\mathbf x)", font_size=MS),
                     MathTex(r"H^T W H\,\hat{\mathbf x} = H^T W\,\mathbf y", font_size=MS, color=EC),
                     VGroup(MathTex(r"W = R^{-1} =", font_size=MS),
                            MathTex(r"\mathrm{diag}(4,\ 1)", font_size=MS)).arrange(RIGHT, buff=0.15)
                     ).arrange(DOWN, buff=0.4)
        self.fitw(eqs, RW - 0.2)
        assert np.allclose(np.diag(W3)[:2], [4.0, 1.0])
        ne = Text("normal equations", font_size=TS, color=GREY_B).next_to(eqs[1], DOWN, buff=0.12)
        eqs[2].next_to(ne, DOWN, buff=0.3)
        VGroup(eqs, ne).align_to([0, 1.95, 0], UP).set_x(RX)
        txt = ("Least squares with weights picks the x that makes the misfit J smallest. Set its gradient to zero, "
               "and you get the normal equations. The usual weight is R inverse, so accurate measurements count more.")
        with self.S(txt, cite="M&C §12.3.2, p. 452, Eqs. (12.80)–(12.81)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eqs[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[1]), FadeIn(ne), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(eqs[2]), run_time=1.0)

        xh = Dot(O + k4 * to3(XH2), radius=0.12, color=WHITE).set_z_index(2)
        e2 = ellipse(O, XH2, PH2, k=k4).set_z_index(2)     # stays above the third strip
        pf = MathTex(r"P = \big(H^T R^{-1} H\big)^{-1}", font_size=MT, color=EC)
        xv = VGroup(MathTex(r"\hat{\mathbf x} =", font_size=MS), matrix_tex([[XH2[0]], [XH2[1]]], decimals=2, font_size=MS),
                    MathTex(r"\mathrm m", font_size=MS)).arrange(RIGHT, buff=0.15)
        low = VGroup(pf, xv).arrange(DOWN, buff=0.25)
        self.fitw(low, RW - 0.2)
        low.move_to([RX, 0, 0]).align_to([0, CY0 + 0.1, 0], DOWN)
        assert low.get_top()[1] < eqs[2].get_bottom()[1] - 0.05, (low.get_top()[1], eqs[2].get_bottom()[1])
        crb = Text("Cramér–Rao bound reached", font_size=TS, color=GREY_B)
        self.fitw(crb, RW - 0.2)
        txt = ("With W equal to R inverse, the estimate is unbiased. Its covariance is H transpose, times R inverse, times "
               "H, inverted. For Gaussian noise, no unbiased estimator can do better. That is the Cramer Rao bound.")
        with self.S(txt, cite="M&C §12.3.2, p. 452, Eq. (12.83); §12.3.4, pp. 455–456, Eqs. (12.98)–(12.102)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(xh), FadeIn(xv)], keep=[hd, model[0], frame, *st[:2], slab[0], slab[1], eqs, ne], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeOut(eqs[0]), FadeIn(pf), Create(e2), run_time=1.5)
            self.at(t, T[2][0])
            crb.move_to(eqs[0])
            self.play(FadeIn(crb), run_time=1.0)

        txt = ("Look at this formula once more. It holds no measured values. So you know how good the answer will be, "
               "before you measure anything.")
        with self.S(txt, cite="M&C §12.3.4, p. 456; §12.3.6, p. 462", tone="plain") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(pf, color=EC, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(e2, color=WHITE, scale_factor=1.06), run_time=1.5)
            e2.set_stroke(EC, opacity=1.0)

        q = Text("poor third: shrink or grow?", font_size=TS, color=EC)
        self.fitw(q, RW - 0.2)
        q.move_to(crb)
        with self.S("Here is a prediction for you. A poor third measurement arrives. Does the ellipse shrink, or grow?",
                    tone="question") as t:
            self.swap([FadeIn(st[2]), FadeIn(slab[2]), FadeIn(q)],
                      keep=[hd, model[0], frame, *st[:2], slab[0], slab[1], eqs[1], eqs[2], ne, xh, e2, pf, xv], rt=1.0)
        self.wait(PAUSE)

        e3 = ellipse(O, XH3, PH3, k=k4)
        xh3 = Dot(O + k4 * to3(XH3), radius=0.12, color=WHITE)
        xv3 = VGroup(MathTex(r"\hat{\mathbf x} =", font_size=MS), matrix_tex([[XH3[0]], [XH3[1]]], decimals=2, font_size=MS),
                     MathTex(r"\mathrm m", font_size=MS)).arrange(RIGHT, buff=0.15)
        xv3.match_width(xv).move_to(xv)
        info = MathTex(r"P^{-1} = F_1 + F_2 + F_3", font_size=MS, color=EC)
        area = Text(f"ellipse area: −{(1 - AREA) * 100:.0f} %", font_size=TS, color=EC)
        grp = VGroup(info, area).arrange(DOWN, buff=0.2)
        self.fitw(grp, RW - 0.2)
        grp.move_to(VGroup(eqs[1], ne, eqs[2]))
        txt = ("It shrinks, a little. H transpose, times R inverse, times H, is the Fisher information. Information from "
               "new, independent measurements adds. So even a poor measurement helps. Here, the ellipse loses nine "
               "percent of its area.")
        with self.S(txt, cite="M&C §12.3.3, p. 453, Eq. (12.86); §12.3.4, p. 456, Eq. (12.100)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), Transform(e2, e3), Transform(xh, xh3), Transform(xv, xv3), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeOut(eqs[1]), FadeOut(ne), FadeOut(eqs[2]), FadeIn(info), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(area), run_time=1.0)

        with self.S("Weight each measurement by its inverse covariance. The information adds up, and P is its inverse. "
                    "That is the bridge to the Kalman filter.",
                    cite="M&C Eqs. (12.80), (12.86), (12.100), (12.102)", tone="key") as t:
            self.play(Indicate(info, color=EC, scale_factor=1.08), run_time=1.5)

    # ==================================================================
    # 5 · Keep your digits: QR
    # ==================================================================
    def ch_qr(self):
        hd = self.heading("5 · Keep your digits: QR")
        O = np.array([LX, -0.15, 0])
        k5 = 0.8
        pbox = (LBOX[0] + 0.1, LBOX[1] - 0.1, CY0 + 0.1, CY1 - 0.1)
        frame = ok(Rectangle(width=pbox[1] - pbox[0], height=pbox[3] - pbox[2], color=GREY_D, stroke_width=4)
                   .move_to([(pbox[0] + pbox[1]) / 2, (pbox[2] + pbox[3]) / 2, 0]))
        st = [strip(O, k5, H5[i], 0.0, SIG5, pbox) for i in range(2)]
        ang = Text("10° apart", font_size=TS, color=BC).move_to([RX, 1.9, 0])
        txt = "Before I show it. Two measurement directions are only ten degrees apart. What does the ellipse look like?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(frame), FadeIn(st[0]), FadeIn(st[1]), FadeIn(ang)], rt=1.0)
        self.wait(PAUSE)

        e5 = ellipse(O, np.zeros(2), P5, k=k5)
        cn = VGroup(MathTex(rf"\mathrm{{cond}}(H) \approx {COND5:.0f}", font_size=MT, color=EC),
                    MathTex(rf"1^\circ\ \text{{apart:}}\ \mathrm{{cond}}(H) > 100", font_size=MS)).arrange(DOWN, buff=0.35)
        self.fitw(cn, RW - 0.2)
        cn.move_to([RX, 0.3, 0])
        ill = VGroup(Text("low observability", font_size=TS, color=GREY_B),
                     Text("worse conditioning", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(ill, RW - 0.2)
        ill.move_to([RX, -1.6, 0])
        txt = ("Long and thin. One direction is barely observed, and the matrix to invert gets worse conditioned. Here, "
               "the condition number of H is about eleven. With only one degree between them, it is over a hundred.")
        with self.S(txt, cite="M&C §12.3.6, p. 462; Ipsen 2025, §1.3, p. 4") as t:
            T = self.sent_times(t, txt)
            self.play(Create(e5), run_time=1.5)
            self.play(FadeIn(ill), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(cn[0]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(cn[1]), run_time=1.0)

        sq = VGroup(MathTex(r"H^T H\,\hat{\mathbf x} = H^T\mathbf y", font_size=MT, color=NE_C),
                    MathTex(r"\mathrm{cond}(H^T H) = \mathrm{cond}(H)^2", font_size=MT, color=NE_C),
                    Text("numerically singular once cond(H) ≥ 10⁷", font_size=TS, color=GREY_B),
                    Text("(double precision)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(sq, CX1 - CX0 - 0.6)
        sq.move_to(center_of(CBOX))
        txt = ("The normal equations form H transpose H. That squares the condition number. In double precision, they "
               "become numerically singular once the condition number of H reaches ten to the seventh.")
        with self.S(txt, cite="Ipsen 2025, §1, p. 1, Eq. (1.2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sq[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(sq[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sq[2]), FadeIn(sq[3]), run_time=1.0)

        # the computed error plot
        x0, x1, y0, y1 = -5.3, 1.8, -2.2, 2.0

        def Pp(c, e):
            return np.array([x0 + (x1 - x0) * c / 9.0, y0 + (y1 - y0) * (e + 16.0) / 16.0, 0])
        axes = VGroup(ok(arrow2([x0, y0, 0], [x1 + 0.35, y0, 0], GREY_B, 5, 0.2)),
                      ok(arrow2([x0, y0, 0], [x0, y1 + 0.3, 0], GREY_B, 5, 0.2)))
        ticks = VGroup()
        for c in (0, 3, 6, 9):
            p = Pp(c, -16)
            ticks.add(ok(Line(p + 0.12 * DOWN, p + 0.12 * UP, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(rf"10^{{{c}}}", font_size=MS, color=GREY_B).move_to(p + 0.5 * DOWN))
        for e in (-16, -8, 0):
            p = Pp(0, e)
            ticks.add(ok(Line(p + 0.12 * LEFT, p + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(rf"10^{{{e}}}", font_size=MS, color=GREY_B).next_to(p, LEFT, buff=0.2))
        xl = Text("cond(H)", font_size=TS, color=GREY_B).next_to([x1 + 0.35, y0, 0], RIGHT, buff=0.2)
        yl = Text("error", font_size=TS, color=GREY_B).next_to([x0, y1 + 0.3, 0], RIGHT, buff=0.25)
        ne_pts = [Pp(c, e) for c, e, _ in ERR]
        qr_pts = [Pp(c, q) for c, _, q in ERR]
        cne = polyline(ne_pts, NE_C, 7)
        cqr = polyline(qr_pts, QR_C, 7)
        dne = VGroup(*[ok(Dot(p, radius=0.07, color=NE_C)) for p in ne_pts])
        dqr = VGroup(*[ok(Dot(p, radius=0.07, color=QR_C)) for p in qr_pts])
        lne = Text("normal equations", font_size=TS, color=NE_C)
        lqr = Text("QR", font_size=TX, color=QR_C)
        leg = VGroup(lne, lqr).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([(x1 + 0.6 + CX1) / 2, 0.6, 0])
        self.fitw(leg, CX1 - x1 - 0.55)
        v7 = dashed(Pp(7, -16), Pp(7, 0), GREY_B, 4)
        ex = Text("exact data, 40 × 6", font_size=TS, color=GREY_B).move_to([(x1 + 0.6 + CX1) / 2, -1.0, 0])
        l7 = MathTex(r"10^{7}", font_size=MS, color=GREY_B).move_to(Pp(7, 0) + 0.4 * UP)
        self.fitw(ex, CX1 - x1 - 0.55)
        txt = ("Let's compute it. Here are test problems with exact data, and two ways to solve them. With the normal equations, the "
               "error grows like the square of the condition number. With QR, it grows far more slowly. The dashed line "
               "marks ten to the seventh.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl), FadeIn(yl), FadeIn(ex)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(cne), FadeIn(dne), FadeIn(lne), run_time=2.0)
            self.at(t, T[3][0])
            self.play(Create(cqr), FadeIn(dqr), FadeIn(lqr), run_time=2.0)
            self.at(t, max(0.0, T[4][0] - 0.2))
            self.play(Create(v7), FadeIn(l7), run_time=0.8)

        bh = ok(Rectangle(width=0.9, height=2.6, color=WHITE, stroke_width=5))
        bq = ok(Rectangle(width=0.9, height=2.6, color=QR_C, stroke_width=5))
        br = ok(Rectangle(width=0.9, height=0.9, color=QR_C, stroke_width=5))
        tri = ok(Polygon([-0.45, 0.45, 0], [0.45, 0.45, 0], [0.45, -0.45, 0], stroke_width=0, fill_color=QR_C,
                         fill_opacity=0.5))
        gh = VGroup(bh, MathTex(r"H", font_size=MT).move_to(bh))
        gq = VGroup(bq, MathTex(r"Q_1", font_size=MT, color=QR_C).move_to(bq))
        gr = VGroup(br, tri.move_to(br))
        eqm = MathTex(r"=", font_size=MT)
        shapes = VGroup(gh, eqm, gq, gr).arrange(RIGHT, buff=0.35)
        gr.align_to(gq, UP)
        gr.add(MathTex(r"R_1", font_size=MT, color=QR_C).next_to(br, DOWN, buff=0.2))
        shapes.move_to([LX + 0.2, -0.3, 0])
        qtxt = VGroup(MathTex(r"Q_1^T Q_1 = I", font_size=MS, color=QR_C),
                      Text("R1: upper triangular", font_size=TS, color=GREY_B),
                      Text("never forms HᵀH", font_size=TS, color=EC),
                      Text("substitute it: a lesson task", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(qtxt, RW - 0.2)
        qtxt.move_to([RX, -0.2, 0])
        txt = ("QR is a preferred direct method. It writes H as Q one, times R one. Q one has orthonormal columns, and R "
               "one is upper triangular. It never forms H transpose H. Put it into the normal equations yourself. That "
               "is a task in the lesson.")
        with self.S(txt, cite="Ipsen 2025, §1, p. 1; Assumptions 4.1, p. 11; Algorithm 2, p. 13") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(shapes)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(qtxt[0]), Indicate(shapes[2], color=QR_C, scale_factor=1.05), run_time=1.2)
            self.play(FadeIn(qtxt[1]), Indicate(shapes[3], color=QR_C, scale_factor=1.05), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(qtxt[2]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(qtxt[3]), run_time=1.0)

        smoke = VGroup(Text("Bierman and Thornton (JPL report, 1976):", font_size=TX, color=WHITE),
                       Text("waiting for numerical trouble", font_size=TS, color=GREY_B),
                       Text("is like a smoker who will quit later", font_size=TS, color=GREY_B),
                       Text("scale the variables · double precision", font_size=TX, color=WHITE),
                       Text("only reduce the danger", font_size=TS, color=GREY_B),
                       Text("the cure: a stable algorithm", font_size=TX, color=EC)
                       ).arrange(DOWN, buff=0.28)
        smoke[3].shift(0.2 * DOWN)
        smoke[4].shift(0.2 * DOWN)
        smoke[5].shift(0.3 * DOWN)
        self.fitw(smoke, CX1 - CX0 - 0.6)
        smoke.move_to(center_of(CBOX))
        src = Text("quoted in NFBP §7.1", font_size=TS, color=GREY_B).move_to([0, -2.8, 0])
        txt = ("Back to Apollo, and its square root filters. Bierman and Thornton, in a JPL report, once compared engineers "
               "who wait for numerical trouble to smokers who promise to quit later. In their analogy, scaling your "
               "variables and using double precision only reduce the danger. The cure is a stable algorithm.")
        with self.S(txt, cite="NFBP §7.1, pp. 63–64") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(smoke[0]), FadeIn(src)], keep=[hd], rt=1.0)
            self.play(FadeIn(smoke[1]), FadeIn(smoke[2]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(smoke[3]), FadeIn(smoke[4]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(smoke[5]), run_time=1.0)

        with self.S("Scaling helps, but it is not the cure. Solve with QR, not with the normal equations.",
                    cite="NFBP §7.1, p. 64; Ipsen 2025, §1, p. 1", tone="key") as t:
            self.play(Indicate(smoke[5], color=EC, scale_factor=1.06), run_time=1.5)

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
        kt = 0.17
        sub = CLOUD[f"rho{RHO}"][::3]
        # 1: cloud and ellipse
        c = mid(0)
        g = VGroup(cloud(c, sub, k=kt, r=0.035), ellipse(c, np.zeros(2), P0, k=kt, sw=5))
        out.append(VGroup(g, cap(0, MathTex(r"P:\ \sigma^2\ \text{and}\ \rho\,\sigma_1\sigma_2", font_size=MS))))
        # 2: the turned cloud
        c = mid(1)
        g = VGroup(cloud(c, sub @ A_BN.T, k=kt, r=0.035), ellipse(c, np.zeros(2), PB, k=kt, sw=5))
        out.append(VGroup(g, cap(1, MathTex(r"P_y = A\,P\,A^T", font_size=MS))))
        # 3: round to ellipse
        c = mid(2)
        zz = CLOUD["z"][::3]
        g = VGroup(cloud(c + 0.85 * LEFT, zz, k=0.12, r=0.03, color=BC),
                   ok(arrow2(c + 0.1 * LEFT, c + 0.45 * RIGHT, GREY_B, 5, 0.16)),
                   ellipse(c + 1.25 * RIGHT, np.zeros(2), P0, k=0.12, sw=5))
        out.append(VGroup(g, cap(2, MathTex(r"P = L\,L^T", font_size=MS))))
        # 4: strips and the ellipse
        c = mid(3)
        bx = (c[0] - 1.6, c[0] + 1.6, c[1] - 0.75, c[1] + 0.75)
        g = VGroup(*[strip(c, 0.33, H3[i], Y3[i], SIGS[i], bx) for i in range(3)], ellipse(c, XH3, PH3, k=0.33, sw=5))
        out.append(VGroup(g, cap(3, MathTex(r"P = (H^T R^{-1} H)^{-1}", font_size=MS))))
        # 5: the two error curves
        c = mid(4)
        sx, sy = 3.0 / 9.0, 1.5 / 16.0
        org = c + np.array([-1.5, -0.75, 0])
        g = VGroup(polyline([org + np.array([sx * a, sy * (e + 16), 0]) for a, e, _ in ERR], NE_C, 5),
                   polyline([org + np.array([sx * a, sy * (q + 16), 0]) for a, _, q in ERR], QR_C, 5),
                   ok(Line(org, org + 3.1 * RIGHT, color=GREY_B, stroke_width=4)),
                   ok(Line(org, org + 1.6 * UP, color=GREY_B, stroke_width=4)))
        out.append(VGroup(g, cap(4, Text("QR keeps the digits", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("P is the shape of the cloud. A linear map gives A, times P, times A transpose. And Cholesky factors P as "
               "L times L transpose.")
        with self.S(txt, cite="NFBP App. A, p. 105, Eq. (A.4); §2.1.1, Eq. (2.5); M&C Example 12.4, p. 460", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("Least squares weights by R inverse, and the information adds. And QR keeps the digits that the normal "
               "equations lose.")
        with self.S(txt, cite="M&C Eqs. (12.81), (12.86), (12.102); Ipsen 2025, §1, p. 1", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EC),
                     Text("four functions  ·  gnclab check m05.L1", font_size=TX, color=GREY_B),
                     Text("normal equations first, then QR  ·  D1, D2", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the four functions, and run the lesson check. Start with the normal "
               "equations, read which check fails, then switch to QR. And derive D one and D two on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
