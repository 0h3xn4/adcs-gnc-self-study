"""m08.L4 - Batch least-squares orbit determination (animated lecture).

Built on the approved M01 lectures and M04/M05/M08 L1-L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M08):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration uses
  (asserted below): one simulated tracking scenario (two-body LEO orbit, one station that turns with
  the Earth, range and range rate during six passes in 12 h), the 42-equation integration of the
  state and the state transition matrix, the nudge test, the batch fit, the divergent fit, the
  covariance per number of passes, the residual checks and the NEES runs;
- the Earth pictures are flat 2-D sketches and say so;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m08.py, lesson m08 L4): the lecture does not show or say any element
of the gravity gradient G (derivation D5: "its elements are your derivation, D five") or of the
measurement partials H tilde (derivation D6); the code forms both only inside the integration and
the fit. It computes no range rate from given vectors (drill m08.od-models), no element of a product
of transition matrices, and no weighted mean of two sensors (drill m08.lsq). It does not show or say
which direction of the epoch error is weakest with one station (the lesson's prediction for the
project), and it does not pose the check-yourself questions as such.

Course conventions (lesson m08 L4): SI units, mu = 3.986004418e14 m^3/s^2, x = [r; v] in ECI,
rho = r - R, rho_dot = rho . (v - R_dot) / rho, R_dot = omega_E x R, Phi(t, t0), A = dF/dx,
H_k = H~_k Phi(t_k, t0), W_k = R_k^-1, Lambda = sum H^T W H, P0 = Lambda^-1,
rms = sqrt(sum y^T W y / (2 m)). Every cited narration block is listed in L4_batch_od.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp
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


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
RC = WHITE                        # positions, the reference orbit, range
VC = "#58c4dd"                    # velocities, range rate (the course's BLUE accent)
DC = YELLOW                       # deviations, the STM, highlights
OKC = GREEN                       # converged, consistent
BAD = RED                         # divergence, wrong sigmas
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
# numbers (numpy / scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (lesson, Module 8 constants)
R_E = 6378137.0                   # m (lesson)
W_E = 7.2921159e-5                # rad/s (Vallado Eq. 6-15)


def f42(t, y):
    """State and STM together (lesson; Vallado Eq. 10-27): x_dot = F(x), Phi_dot = A Phi,
    A = [[0, I], [G, 0]] (Vallado Eq. 10-41). G is formed here only; it is never shown (D5)."""
    r = y[:3]
    rn = np.linalg.norm(r)
    G = MU / rn ** 5 * (3 * np.outer(r, r) - rn ** 2 * np.eye(3))
    Ph = y[6:].reshape(6, 6)
    return np.concatenate([y[3:6], -MU * r / rn ** 3, np.vstack([Ph[3:], G @ Ph[:3]]).ravel()])


def prop(x0, ts):
    """42 equations in one call; returns the states and Phi(t_k, 0) at the times ts."""
    y0 = np.concatenate([x0, np.eye(6).ravel()])
    s = solve_ivp(f42, (0, ts[-1]), y0, t_eval=ts, rtol=1e-11, atol=1e-9, method="DOP853")
    Y = s.y.T
    return Y[:, :6], Y[:, 6:].reshape(-1, 6, 6)


def f6(t, y):
    r = y[:3]
    return np.concatenate([y[3:], -MU * r / np.linalg.norm(r) ** 3])


def prop6(x0, ts):
    """The full nonlinear two-body propagation (no STM)."""
    return solve_ivp(f6, (0, ts[-1]), x0, t_eval=ts, rtol=1e-12, atol=1e-10, method="DOP853").y.T


# the scenario: 500 km circular orbit, 51.6 deg; one station at 48 deg latitude
A_ORB = R_E + 500e3
INC = 51.6 * D2R
V0 = np.sqrt(MU / A_ORB)
X0 = np.array([A_ORB, 0, 0, 0, V0 * np.cos(INC), V0 * np.sin(INC)])
PER = 2 * np.pi * np.sqrt(A_ORB ** 3 / MU)
LAT, LON = 48 * D2R, 0.0


def site(t):
    """Station position and velocity in ECI: R turns with the Earth, R_dot = omega_E x R (Eq. 6-14)."""
    th = LON + W_E * np.asarray(t, float)
    S = R_E * np.stack([np.cos(LAT) * np.cos(th), np.cos(LAT) * np.sin(th), np.full_like(th, np.sin(LAT))], -1)
    return S, np.cross([0, 0, W_E], S)


def hmeas(X, t):
    """Range and range rate (lesson; Vallado Algorithm 26, p. 260)."""
    S, SV = site(t)
    d = X[:, :3] - S
    dv = X[:, 3:] - SV
    r = np.linalg.norm(d, axis=1)
    return np.stack([r, np.sum(d * dv, 1) / r], -1), d, dv, r


def htilde(d, dv, r):
    """The 2 x 6 measurement partials (formed inside the fit only; never shown, D6)."""
    H = np.zeros((len(r), 2, 6))
    u = d / r[:, None]
    H[:, 0, :3] = u
    rr = np.sum(u * dv, 1)
    H[:, 1, :3] = (dv - rr[:, None] * u) / r[:, None]
    H[:, 1, 3:] = u
    return H


SPAN = 12 * 3600.0
TG = np.arange(0, SPAN + 1, 30.0)                 # 30 s samples
_XG = prop6(X0, TG)
_S, _ = site(TG)
_D = _XG[:, :3] - _S
EL = np.arcsin(np.sum(_D * _S, 1) / (np.linalg.norm(_D, axis=1) * R_E)) / D2R   # elevation above the horizon
VIS = EL > 10.0
TMEAS = TG[VIS]
_IDX = np.where(VIS)[0]
PASSES = np.split(_IDX, np.where(np.diff(_IDX) > 1)[0] + 1)
NPASS, M = len(PASSES), len(TMEAS)
assert NPASS == 6 and M == 75                     # six passes, 75 times, two measurements each
SIG = np.array([10.0, 0.05])                       # m, m/s (assumed and true noise)
WM = np.diag(1 / SIG ** 2)
ZTRUE = hmeas(prop6(X0, TMEAS), TMEAS)[0]
_rng = np.random.default_rng(4)
ZM = ZTRUE + _rng.standard_normal(ZTRUE.shape) * SIG


def normal_eq(xg, Zm, ts, sig=SIG):
    """One pass through the data: residuals y_k, H_k = H~_k Phi(t_k, 0), Lambda, sum H^T W y, rms."""
    W = np.diag(1 / sig ** 2)
    X, Ph = prop(xg, ts)
    Zc, d, dv, r = hmeas(X, ts)
    y = Zm - Zc
    H = np.einsum('kij,kjl->kil', htilde(d, dv, r), Ph)
    L = np.einsum('kji,jl,klm->im', H, W, H)
    b = np.einsum('kji,jl,kl->i', H, W, y)
    rms = np.sqrt(np.einsum('ki,ij,kj->', y, W, y) / (2 * len(ts)))
    return L, b, rms, y, H


def batch(xg, Zm, ts, nit=7, sig=SIG):
    """Differential correction (lesson; Vallado §10.3, Algorithm 67). RMS before each correction."""
    hist = []
    for _ in range(nit):
        L, b, rms, y, H = normal_eq(xg, Zm, ts, sig)
        dx = np.linalg.solve(L, b)
        xg = xg + dx
        hist.append(rms)
    L, b, rms, y, H = normal_eq(xg, Zm, ts, sig)
    hist.append(rms)
    return xg, np.linalg.inv(L), hist, y


# ---- chapter 1: one pass (the third), dense curves for the plot, dots at the 30 s samples ----------
_P3 = PASSES[2]
P3_T0 = TG[_P3[0]]
P3_TS = TG[_P3]
P3_DUR = (P3_TS[-1] - P3_TS[0]) / 60
assert abs(P3_DUR - 7.0) < 1e-9                  # "about seven minutes"
P3_TD = np.arange(P3_TS[0], P3_TS[-1] + 0.1, 5.0)
P3_ZD = hmeas(prop6(X0, P3_TD), P3_TD)[0]
P3_ZS = hmeas(prop6(X0, P3_TS), P3_TS)[0]
_kmin = int(np.argmin(P3_ZD[:, 0]))
assert 0 < _kmin < len(P3_TD) - 1
assert P3_ZD[_kmin - 1, 1] < 0 < P3_ZD[_kmin + 1, 1]            # range rate crosses zero at the range minimum
assert np.all(P3_ZD[:_kmin, 1] < 0) and np.all(P3_ZD[_kmin + 1:, 1] > 0)
P3_TMIN = (P3_TD[_kmin] - P3_TS[0]) / 60
assert 500e3 < P3_ZD[:, 0].min() < 700e3 and P3_ZD[:, 0].max() < 2000e3
assert np.abs(P3_ZD[:, 1]).max() < 7e3

# ---- chapter 2: nudge 100 m outward, one orbit; STM line versus two nonlinear runs -------------------
TN = np.linspace(0, PER, 97)
_XR, PHN = prop(X0, TN)
DX0 = np.zeros(6)
DX0[:3] = 100.0 * X0[:3] / np.linalg.norm(X0[:3])
_XREF = prop6(X0, TN)
_XNUD = prop6(X0 + DX0, TN)
GAP_NL = np.linalg.norm(_XNUD[:, :3] - _XREF[:, :3], axis=1)
GAP_LIN = np.linalg.norm(np.einsum('kij,j->ki', PHN, DX0)[:, :3], axis=1)
assert f"{GAP_NL[-1] / 1e3:.2f}" == "1.89" and f"{GAP_LIN[-1] / 1e3:.2f}" == "1.89"
GAP_DIFF = np.max(np.abs(GAP_NL - GAP_LIN))
assert 0.005 < GAP_DIFF < 0.05                    # "a few centimeters"
DET = np.linalg.det(PHN[-1])
assert f"{DET:.10f}" == "1.0000000000" and abs(DET - 1) > 1e-13   # one, to ten decimals
_J = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])
assert np.abs(PHN[-1].T @ _J @ PHN[-1] - _J).max() < 1e-6 * np.abs(PHN[-1]).max() ** 2
_X1, _P1 = prop(X0, np.array([0.0, 0.5 * PER]))            # composition check (code only)
_X2, _P2 = prop(_X1[-1], np.array([0.0, 0.5 * PER]))
assert np.abs(_P2[-1] @ _P1[-1] - PHN[-1]).max() < 1e-6 * np.abs(PHN[-1]).max()
assert np.linalg.norm(_XR[-1] - _XREF[-1]) < 1e-3                # the 42-equation run carries the same orbit

# ---- chapter 3: Lambda per number of passes (at the true orbit; no measured values enter) -------------
SIGPOS_K = []
for _k in range(1, NPASS + 1):
    _ts = TG[np.concatenate(PASSES[:_k])]
    _L = normal_eq(X0, hmeas(prop6(X0, _ts), _ts)[0], _ts)[0]
    SIGPOS_K.append(np.sqrt(np.trace(np.linalg.inv(_L)[:3, :3])))
SIGPOS_K = np.array(SIGPOS_K)
assert SIGPOS_K[0] > 1e7                          # one pass: not determined (tens of thousands of km)
COND1 = np.linalg.cond(normal_eq(X0, hmeas(prop6(X0, TG[PASSES[0]]), TG[PASSES[0]])[0], TG[PASSES[0]])[0])
assert COND1 > 1e17                               # one pass: Lambda singular to double precision (no number shown)
assert f"{SIGPOS_K[1]:.0f}" == "111" and f"{SIGPOS_K[-1]:.0f}" == "10"
assert np.all(np.diff(SIGPOS_K) < 0)
# the same Lambda from noisy data at the same orbit (Lambda does not use the measured values)
_La = normal_eq(X0, ZTRUE, TMEAS)[0]
_Lb = normal_eq(X0, ZM, TMEAS)[0]
assert np.allclose(_La, _Lb, rtol=0, atol=1e-12 * np.abs(_La).max())

# ---- chapter 4: the batch fit from a guess about 2.7 km and 2.7 m/s off ---------------------------------
GUESS = np.array([2000, -1500, 1000, 2.0, -1.5, 1.0])
assert f"{np.linalg.norm(GUESS[:3]) / 1e3:.1f}" == "2.7" and f"{np.linalg.norm(GUESS[3:]):.1f}" == "2.7"
XH, P0, RMS, YFIN = batch(X0 + GUESS, ZM, TMEAS)
RMS_S = [f"{r:,.0f}" if r >= 100 else (f"{r:.1f}" if r >= 10 else f"{r:.2f}") for r in RMS[:7]]
assert RMS_S == ["12,131", "2,408", "2,033", "34.0", "2.08", "0.99", "0.99"], RMS_S
assert abs(RMS[6] - RMS[5]) / RMS[5] < 1e-6                     # the sixth correction changes nothing
assert abs(RMS[5] - RMS[4]) / RMS[4] > 0.1
_, _, RMS_FAR, _ = batch(X0 + 5 * GUESS, ZM, TMEAS, nit=3)
assert all(b > a for a, b in zip(RMS_FAR, RMS_FAR[1:])) and RMS_FAR[-1] > 1e10   # diverges

# ---- chapter 5: covariance, residuals, wrong sigmas, NEES ---------------------------------------------
SIGPOS = np.sqrt(np.trace(P0[:3, :3]))
SIGXYZ = np.sqrt(np.diag(P0)[:3])
assert f"{SIGPOS:.1f}" == "10.1" and [f"{s:.1f}" for s in SIGXYZ] == ["3.9", "4.9", "7.9"]
assert abs(np.sqrt(np.sum(SIGXYZ ** 2)) - SIGPOS) < 1e-9
NRES = YFIN / SIG                                  # normalised residuals (75 x 2)
assert f"{RMS[-1]:.2f}" == "0.99" and np.abs(NRES).max() < 3.5
_rng3 = np.random.default_rng(9)
ZM3 = ZTRUE + _rng3.standard_normal(ZTRUE.shape) * SIG * 3        # true noise three times the assumed
_, _, RMS3, Y3 = batch(XH, ZM3, TMEAS, nit=3)
NRES3 = Y3 / SIG
assert f"{RMS3[-1]:.1f}" == "3.0" and np.abs(NRES3).max() < 9.5
# NEES: 1000 runs with new noise; each run is one linearised correction from the true orbit
L0T, _, _, _, H0T = normal_eq(X0, ZTRUE, TMEAS)
P0T = np.linalg.inv(L0T)
NMC = 1000
_EPS = np.random.default_rng(3).standard_normal((NMC, M, 2)) * SIG
_ELIN = np.einsum('mji,jl,nml->ni', H0T, WM, _EPS) @ P0T.T
NEES = np.einsum('ni,ij,nj->n', _ELIN, L0T, _ELIN)
NEES_MEAN = NEES.mean()
assert f"{NEES_MEAN:.2f}" == "6.02"
for _n in range(2):                                               # the linear step equals the full fit
    _xf, _, _, _ = batch(X0, ZTRUE + _EPS[_n], TMEAS, nit=3)
    assert np.linalg.norm((_xf - X0) - _ELIN[_n]) < 1e-3 * SIGPOS
NB = 20
HIST_NEES, _ = np.histogram(NEES, bins=NB, range=(0, NB))
assert HIST_NEES.sum() > 0.99 * NMC
CHI6 = chi2.pdf(np.linspace(0, NB, 201), 6) * NMC                 # expected counts per unit bin

# ---- intro: the book's example (Vallado Example 10-4, pp. 769-772) -------------------------------------
_SIGS_BOOK = np.array([270.0, 201.0, 328.0])                       # m, the book's 1-sigma per axis
assert f"{np.sqrt(np.sum(_SIGS_BOOK ** 2)):.0f}" == "470"           # the book's "total of 470 m"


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


def arc_pts(c, r, a0, a1, n=80):
    return [np.asarray(c, float) + r * dirv(a) for a in np.linspace(a0, a1, n)]


def in_box(pts, box, m=0.05):
    pts = np.atleast_2d(pts)
    return (pts[:, 0].min() > box[0] + m and pts[:, 0].max() < box[1] - m and
            pts[:, 1].min() > box[2] + m and pts[:, 1].max() < box[3] - m)


def dot(p, color, r=0.08):
    return ok(Dot(np.asarray(p, float), radius=r, color=color))


def box_label(tex, color=WHITE, w=None, h=0.9):
    t = MathTex(tex, font_size=MS, color=color)
    w = w or t.width + 0.5
    r = ok(RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=4))
    return VGroup(r, t.move_to(r))


class Lecture(LectureScene):
    lecture_id = "m08.L4"
    title = "Batch least-squares orbit determination"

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
        self.ch_measure()
        self.ch_stm()
        self.ch_normal()
        self.ch_dc()
        self.ch_trust()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def plot_frame(self, x0, x1, y0, y1, xlab, ylab, xticks=(), yticks=(), xaxis_y=None, xlab_right=False):
        """Axes in a box [x0, x1] x [y0, y1] (scene units) with tick labels; returns a group."""
        ya = y0 if xaxis_y is None else xaxis_y
        axes = VGroup(ok(arrow2([x0, ya, 0], [x1 + 0.3, ya, 0], GREY_B, 5, 0.2)),
                      ok(arrow2([x0, y0, 0], [x0, y1 + 0.3, 0], GREY_B, 5, 0.2)))
        labs = VGroup()
        for xs, txt in xticks:
            labs.add(ok(Line([xs, ya - 0.1, 0], [xs, ya + 0.1, 0], color=GREY_B, stroke_width=4)))
            labs.add(MathTex(txt, font_size=MS, color=GREY_B).move_to([xs, ya - 0.42, 0]))
        for ys, txt in yticks:
            labs.add(ok(Line([x0 - 0.1, ys, 0], [x0 + 0.1, ys, 0], color=GREY_B, stroke_width=4)))
            labs.add(MathTex(txt, font_size=MS, color=GREY_B).next_to([x0 - 0.12, ys, 0], LEFT, buff=0.1))
        if xlab is not None and xlab_right:
            labs.add(xlab.next_to([x1 + 0.3, ya, 0], RIGHT, buff=0.12))
        elif xlab is not None:
            labs.add(xlab.next_to([x1 + 0.3, ya, 0], UP, buff=0.15).align_to([x1 + 0.3, 0, 0], RIGHT))
        if ylab is not None:
            labs.add(ylab.next_to([x0, y1 + 0.3, 0], RIGHT, buff=0.2))
        return VGroup(axes, labs)

    def station_pic(self, c=np.array([-3.4, -2.0, 0]), re_=1.0, ro=3.0, a_st=55.0, a_sat=120.0, arc=(165, 15)):
        """Flat sketch: Earth, station, orbit arc, satellite, and the vectors R, r and rho."""
        earth = earth_disc(c, re_)
        orbit = polyline(arc_pts(c, ro, arc[0], arc[1]), GREY_B, 5)
        pst = c + re_ * dirv(a_st)
        psat = c + ro * dirv(a_sat)
        st = ok(Square(side_length=0.24, color=WHITE, fill_color=WHITE, fill_opacity=1).move_to(pst))
        sat = dot(psat, WHITE, 0.12)
        aR = ok(arrow2(c, pst, GREY_B, 6, 0.2))
        ar = ok(arrow2(c, psat, RC, 6, 0.22))
        arho = ok(arrow2(pst, psat, DC, 7, 0.24))
        return dict(c=c, earth=earth, orbit=orbit, st=st, sat=sat, aR=aR, ar=ar, arho=arho, pst=pst, psat=psat)

    def bars_log(self, vals, x0, x1, y0, y1, lo, hi, color, labels=None, w=0.5):
        """Bars on a log10 axis from 10**lo to 10**hi; a bar above hi is clipped (returns clipped flags)."""
        n = len(vals)
        xs = [x0 + (x1 - x0) * (i + 0.5) / n for i in range(n)]
        bars, clip = VGroup(), []
        for i, v in enumerate(vals):
            h = (np.log10(v) - lo) / (hi - lo)
            clip.append(h > 1)
            h = min(max(h, 0.02), 1.0) * (y1 - y0)
            col = color[i] if isinstance(color, (list, tuple)) else color
            bars.add(ok(Rectangle(width=w, height=h, stroke_width=0, fill_color=col, fill_opacity=0.85)
                        .move_to([xs[i], y0 + h / 2, 0])))
        return bars, xs, clip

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

        # sketch: a pass over a station, few and many measurements
        c = np.array([-3.4, -1.9, 0])
        earth = earth_disc(c, 1.1)
        orbit = polyline(arc_pts(c, 2.75, 165, 15), GREY_B, 5)
        pst = c + 1.1 * dirv(80)
        st = ok(Square(side_length=0.24, color=WHITE, fill_color=WHITE, fill_opacity=1).move_to(pst))
        few = VGroup(*[dot(c + 2.75 * dirv(a), DC, 0.1) for a in np.linspace(118, 98, 10)])
        few.set_z_index(2)                                               # the ten stay visible on top
        many = VGroup(*[dot(c + 2.75 * dirv(a), VC, 0.07) for a in np.linspace(140, 40, 40)])
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.6, 2.4, 0])
        self.req(in_box(np.array(arc_pts(c, 2.75, 165, 15)), LBOX), 1)
        cap1 = VGroup(Text("GEOS-III, January 1995", font_size=TX, color=WHITE),
                      Text("station in Hawaii", font_size=TS, color=GREY_B),
                      Text("10 observations", font_size=TS, color=DC),
                      MathTex(r"\approx 470\ \mathrm m\ \ (1\sigma)", font_size=MS, color=DC)).arrange(DOWN, buff=0.25)
        self.fitw(cap1, RW - 0.4)
        cap1.move_to([RX, 1.2, 0])
        cap2 = VGroup(Text("30–50 per pass, one station", font_size=TS, color=VC),
                      MathTex(r"\approx 10\ \mathrm m", font_size=MS, color=VC)).arrange(DOWN, buff=0.25)
        self.fitw(cap2, RW - 0.4)
        cap2.move_to([RX, -1.6, 0])
        self.req(cap2.get_top()[1] < cap1.get_bottom()[1] - 0.3, 2)
        txt = ("Welcome to Module eight, lesson four. In January nineteen ninety five, a station in Hawaii tracked "
               "the satellite Geos three. The book fits just ten of those observations. That gives the position to "
               "about four hundred seventy meters.")
        with self.S(txt, cite="Vallado §10.4, pp. 769–771 (Example 10-4, Table 10-2)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), FadeIn(st), Create(orbit), FadeIn(sk), FadeIn(cap1[0]),
                      FadeIn(cap1[1]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(d) for d in few], lag_ratio=0.15), FadeIn(cap1[2]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(cap1[3]), run_time=0.8)

        txt = ("In the actual experiment, one station took thirty to fifty observations per pass. That gave about "
               "ten meters. More data, and a more precise force model, gave the better orbit.")
        with self.S(txt, cite="Vallado §10.4, p. 772 (Example 10-4)") as t:
            T = self.sent_times(t, txt)
            self.play(LaggedStart(*[FadeIn(d) for d in many], lag_ratio=0.05), FadeIn(cap2[0]), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(cap2[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Indicate(many, color=WHITE, scale_factor=1.05), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module eight, lesson four. Lesson three gave you a first orbit from three observations. Today "
               "you refine it with all the data at once. Lesson five then turns to relative motion.")
        with self.S(txt, cite="lesson m08 L4; Vallado §10.3, p. 756") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M08 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("First, a short look back. Gibbs finds the middle velocity from three positions, by geometry. For "
               "positions close together, Herrick Gibbs uses the times and the two body law. And Gauss's method "
               "finds the unknown ranges, from three directions.")
        with self.S(txt, cite="Vallado §7.5, p. 454; §7.5.2, p. 462; §7.3, p. 434; §7.3.2, pp. 439–442") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · integrate the state transition matrix", font_size=TX),
            Text("2 · linearise range and range rate", font_size=TX),
            Text("3 · run differential correction, judge the covariance", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, integrate the state transition matrix. Second, linearize "
               "range, and range rate. Third, run differential correction, and judge the covariance.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["What a station measures", "The state transition matrix", "Normal equations",
                        "Differential correction", "Can you trust P?", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: Gibbs: three positions spread out, the velocity at the middle one
        m = mid(0)
        c = m + np.array([0.0, -1.3, 0])
        g = VGroup(earth_disc(c, 0.3), polyline(arc_pts(c, 2.0, 150, 30), GREY_B, 4))
        for a in (140, 90, 40):
            g.add(ok(arrow2(c, c + 2.0 * dirv(a), RC, 5, 0.16)))
        g.add(ok(arrow2(c + 2.0 * dirv(90), c + 2.0 * dirv(90) + 0.9 * LEFT, VC, 6, 0.2)))
        out.append(VGroup(g, cap(0, Text("Gibbs: geometry", font_size=TS))))
        # 2: Herrick-Gibbs: three positions close together
        m = mid(1)
        c = m + np.array([0.0, -1.3, 0])
        g = VGroup(earth_disc(c, 0.3), polyline(arc_pts(c, 2.0, 150, 30), GREY_B, 4))
        for a in (98, 90, 82):
            g.add(ok(arrow2(c, c + 2.0 * dirv(a), RC, 5, 0.16)))
        out.append(VGroup(g, cap(1, Text("Herrick-Gibbs", font_size=TS))))
        # 3: Gauss: three lines of sight from a station, ranges unknown
        m = mid(2)
        c = m + np.array([-0.4, -1.4, 0])
        st = c + 0.8 * dirv(70)
        g = VGroup(earth_disc(c, 0.8))
        for a in (115, 85, 55):
            g.add(dashed(st, st + 2.0 * dirv(a), DC, 5))
        g.add(ok(Square(side_length=0.18, color=WHITE, fill_color=WHITE, fill_opacity=1).move_to(st)))
        g.add(MathTex(r"\rho\,?", font_size=MS, color=DC).move_to(st + 1.5 * dirv(30) + 0.3 * UP))
        out.append(VGroup(g, cap(2, Text("Gauss: 3 directions", font_size=TS))))
        return out

    # ==================================================================
    # 1 · What a station measures
    # ==================================================================
    def ch_measure(self):
        hd = self.heading("1 · What a station measures")
        # batch versus sequential: the six passes on a 12 h time line (computed)
        tx0, tx1, ty = -5.6, 5.6, 1.2

        def TLX(t):
            return tx0 + (tx1 - tx0) * t / SPAN
        tl = ok(arrow2([tx0, ty, 0], [tx1 + 0.4, ty, 0], GREY_B, 5, 0.2))
        tlab = VGroup(MathTex("0", font_size=MS, color=GREY_B).move_to([tx0, ty - 0.45, 0]),
                      MathTex(r"12\ \mathrm h", font_size=MS, color=GREY_B).move_to([tx1, ty - 0.45, 0]))
        pdots = VGroup(*[ok(Rectangle(width=max(0.12, TLX(TG[p_[-1]]) - TLX(TG[p_[0]])), height=0.4, stroke_width=0,
                                      fill_color=VC, fill_opacity=0.9).move_to([(TLX(TG[p_[0]]) + TLX(TG[p_[-1]])) / 2,
                                                                                ty, 0])) for p_ in PASSES])
        brace = ok(BraceBetweenPoints([tx0, ty + 0.35, 0], [tx1, ty + 0.35, 0], UP, color=DC))
        btxt = Text("all passes at once → one state at epoch", font_size=TS, color=DC)
        self.fitw(btxt, CX1 - CX0 - 0.4)
        btxt.next_to(brace, UP, buff=0.12)
        e0 = MathTex(r"\hat{\mathbf x}_0", font_size=MT, color=DC).move_to([tx0, ty - 1.2, 0])
        kf = VGroup(Text("Kalman filter (Module 5):", font_size=TS, color=GREY_B),
                    Text("updates as the data arrive", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2)
        self.fitw(kf, CX1 - CX0 - 0.4)
        kf.move_to([0.6, -1.9, 0])
        steps_ = VGroup(*[ok(arrow2([TLX(TG[PASSES[k][0]]), ty - 0.9, 0], [TLX(TG[PASSES[k + 1][0]]), ty - 0.9, 0],
                                    GREY_B, 5, 0.18)) for k in range(NPASS - 1)])
        self.req(btxt.get_top()[1] < CY1 and kf.get_top()[1] < ty - 1.2, 24)
        txt = ("Batch means all the data at once. The fit uses every pass together, and it gives one state, at one "
               "epoch. The Kalman filter of Module five works through the data one step at a time instead.")
        with self.S(txt, cite="Vallado §10.1, p. 734; lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(tl), FadeIn(tlab), LaggedStart(*[FadeIn(d) for d in pdots],
                                                                          lag_ratio=0.2)], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(brace), FadeIn(btxt), FadeIn(e0), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(kf), LaggedStart(*[GrowArrow(a_) for a_ in steps_], lag_ratio=0.3), run_time=1.8)

        P = self.station_pic()
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.6, 2.4, 0])
        self.req(in_box(np.array(arc_pts(P["c"], 3.0, 165, 15)), LBOX) and P["c"][1] - 1.0 > CY0, 3)
        _u = P["psat"] - P["pst"]
        _n = np.array([_u[1], -_u[0], 0]) / np.linalg.norm(_u)          # normal, to the right of rho
        _ur = (P["psat"] - P["c"]) / np.linalg.norm(P["psat"] - P["c"])
        lR = MathTex(r"\mathbf R", font_size=MS, color=GREY_B).move_to(
            (P["c"] + P["pst"]) / 2 + np.array([0.3, -0.2, 0]))
        lr = MathTex(r"\mathbf r", font_size=MS, color=RC).move_to(
            (P["c"] + P["psat"]) / 2 + 0.35 * np.array([-_ur[1], _ur[0], 0]))
        lrho = MathTex(r"\boldsymbol\rho", font_size=MS, color=DC).move_to((P["pst"] + P["psat"]) / 2 + 0.35 * _n)
        eq1 = MathTex(r"\boldsymbol\rho = \mathbf r - \mathbf R", font_size=MT, color=DC)
        eq1.move_to([RX, 1.9, 0])
        spin = Text("R turns with the Earth", font_size=TS, color=GREY_B).move_to([RX, 1.05, 0])
        txt = ("A ground station turns with the Earth, and it tracks the satellite. The vector from the station to "
               "the satellite is rho. It is the satellite's position, minus the station's position.")
        with self.S(txt, cite="Vallado §4.4, p. 260 (Algorithm 26); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(P["earth"]), FadeIn(sk), Create(P["orbit"]), FadeIn(P["st"]),
                       GrowArrow(P["aR"]), FadeIn(lR), FadeIn(spin)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(P["sat"]), GrowArrow(P["ar"]), FadeIn(lr), GrowArrow(P["arho"]), FadeIn(lrho),
                      run_time=1.5)
            self.at(t, T[2][0])
            self.play(Write(eq1), run_time=1.5)

        meas = VGroup(MathTex(r"\rho = |\boldsymbol\rho|", font_size=MS, color=RC),
                      MathTex(r"\dot\rho = \frac{\boldsymbol\rho\cdot(\mathbf v - \dot{\mathbf R})}{\rho}",
                              font_size=MS, color=VC),
                      MathTex(r"\dot{\mathbf R} = \boldsymbol\omega_E\times\mathbf R", font_size=MS, color=GREY_B)
                      ).arrange(DOWN, buff=0.35)
        self.fitw(meas, RW - 0.4)
        meas.move_to([RX, -1.0, 0])
        self.req(meas.get_top()[1] < eq1.get_bottom()[1] - 0.2 and meas.get_bottom()[1] > CY0 + 0.05, 4)
        txt = ("The station measures two numbers. The range is the length of rho. The range rate is the relative "
               "velocity, projected on the line of sight. The station's own velocity comes from the Earth's spin.")
        with self.S(txt, cite="Vallado §4.4, p. 260 (Algorithm 26); §6.4, p. 339, Eq. (6-14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(meas[0])], keep=[hd, sk, eq1] + [P[k] for k in
                                                ("earth", "orbit", "st", "sat", "aR", "ar", "arho")] + [lR, lr, lrho],
                      rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(meas[1]), Indicate(P["arho"], color=VC, scale_factor=1.05), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeOut(spin), FadeIn(meas[2]), run_time=1.0)

        real = VGroup(Text("left out: signal delays,", font_size=TS, color=GREY_B),
                      Text("sensor biases, site errors", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.2)
        self.fitw(real, RW - 0.3)
        real.move_to([RX, 1.75, 0])
        self.req(real.get_bottom()[1] > meas.get_top()[1] + 0.3, 25)
        txt = ("A real system also models signal delays in the atmosphere, sensor biases, and errors in the station "
               "position. This lesson leaves them out.")
        with self.S(txt, cite="Vallado §4.2.1, p. 246; §10.8.5, p. 827; §10.8.6, p. 828; lesson m08 L4") as t:
            self.play(FadeOut(eq1), FadeIn(real), run_time=1.0)

        # one pass: range (km) and range rate (km/s) over time (min)
        tm = (P3_TD - P3_TS[0]) / 60
        tms = (P3_TS - P3_TS[0]) / 60
        ax0, ax1, ay0, ay1 = -5.0, -0.9, -2.3, 1.6
        bx0, bx1 = 1.6, 5.4
        rmax = 2000.0

        def PR(tt, rk):
            return np.array([ax0 + (ax1 - ax0) * tt / 7.0, ay0 + (ay1 - ay0) * rk / rmax, 0])
        ymid = (ay0 + ay1) / 2

        def PV(tt, vk):
            return np.array([bx0 + (bx1 - bx0) * tt / 7.0, ymid + (ay1 - ymid) * vk / 7.0, 0])
        frR = self.plot_frame(ax0, ax1, ay0, ay1, Text("min", font_size=TS, color=GREY_B),
                              Text("range (km)", font_size=TS, color=RC), xlab_right=True,
                              xticks=[(PR(0, 0)[0], "0"), (PR(7, 0)[0], "7")],
                              yticks=[(PR(0, 1000)[1], "1000"), (PR(0, 2000)[1], "2000")])
        frV = self.plot_frame(bx0, bx1, ay0, ay1, Text("min", font_size=TS, color=GREY_B),
                              Text("range rate (km/s)", font_size=TS, color=VC), xlab_right=True,
                              xticks=[(PV(7, 0)[0], "7")],
                              yticks=[(PV(0, 5)[1], "5"), (PV(0, 0)[1], "0"), (PV(0, -5)[1], "-5")], xaxis_y=ymid)
        cR = polyline([PR(a, b / 1e3) for a, b in zip(tm, P3_ZD[:, 0])], RC, 6)
        cV = polyline([PV(a, b / 1e3) for a, b in zip(tm, P3_ZD[:, 1])], VC, 6)
        dR = VGroup(*[dot(PR(a, b / 1e3), RC, 0.08) for a, b in zip(tms, P3_ZS[:, 0])])
        dV = VGroup(*[dot(PV(a, b / 1e3), VC, 0.08) for a, b in zip(tms, P3_ZS[:, 1])])
        self.req(in_box(cR.points, CBOX) and in_box(cV.points, CBOX), 5)
        cm = Text("computed: 500 km orbit, one pass", font_size=TS, color=GREY_B).move_to([0, 2.45, 0])
        txt = ("Let's compute one pass, for a satellite five hundred kilometers up. The station sees it for about "
               "seven minutes. The range falls, and then it rises again.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(frR), FadeIn(frV), FadeIn(cm)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in dR], lag_ratio=0.1),
                      LaggedStart(*[FadeIn(d) for d in dV], lag_ratio=0.1), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Create(cR), Create(cV), run_time=2.0)

        q = Text("range rate = 0 where?", font_size=TX, color=DC)
        q.move_to([0, 2.45, 0])
        pic = [hd, frR, frV, cR, cV, dR, dV]
        with self.S("Time for a quick check. Where is the range rate zero?", tone="question") as t:
            self.swap([FadeIn(q)], keep=pic, rt=0.8)
        self.wait(QPAUSE)

        pmin = PR(P3_TMIN, P3_ZD[_kmin, 0] / 1e3)
        pz = PV(P3_TMIN, 0.0)
        mk1 = ok(Circle(radius=0.2, color=DC, stroke_width=6).move_to(pmin))
        mk2 = ok(Circle(radius=0.2, color=DC, stroke_width=6).move_to(pz))
        vl = dashed(PV(P3_TMIN, -7.0), PV(P3_TMIN, 7.0), DC)
        a = Text("at closest approach", font_size=TX, color=DC).move_to([0, 2.45, 0])
        txt = "At closest approach. There the range stops falling, so its rate crosses zero."
        with self.S(txt, cite="Vallado §4.4, p. 260 (Algorithm 26)") as t:
            self.swap([ReplacementTransform(q, a)], keep=pic + [q], rt=0.8)
            self.play(Create(mk1), Create(mk2), Create(vl), run_time=1.5)
        with self.S("Range says how far. Range rate says how fast that distance changes.", tone="key") as t:
            self.play(Indicate(VGroup(mk1, mk2), color=WHITE, scale_factor=1.15), run_time=1.5)

    # ==================================================================
    # 2 · The state transition matrix
    # ==================================================================
    def ch_stm(self):
        hd = self.heading("2 · The state transition matrix")
        c = np.array([-4.6, -2.7, 0])
        s = 4.0
        ref = polyline(arc_pts(c, s, 90, 25), GREY_B, 6)
        dev = polyline([c + (s + 0.2 + 0.4 * (90 - a) / 65) * dirv(a) for a in np.linspace(90, 25, 80)], DC, 6)
        self.req(in_box(np.array(arc_pts(c, s, 90, 25)), LBOX) and in_box(dev.points, LBOX), 6)
        p0, p0d = c + s * dirv(90), c + (s + 0.2) * dirv(90)
        p1, p1d = c + s * dirv(25), c + (s + 0.6) * dirv(25)
        d0 = ok(arrow2(p0 + 0.02 * DOWN, p0d + 0.1 * UP, DC, 6, 0.14))
        d1 = ok(arrow2(p1, p1d, DC, 7, 0.22))
        l0 = MathTex(r"\delta\mathbf x_0", font_size=MS, color=DC).next_to(p0d, UP, buff=0.12)
        l1 = MathTex(r"\delta\mathbf x(t)", font_size=MS, color=DC).next_to(p1, DL, buff=0.1)
        lref = MathTex(r"\mathbf x^*(t)", font_size=MS, color=GREY_B).move_to(c + (s - 0.7) * dirv(55))
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.6, -2.7, 0])
        self.req(l1.get_right()[0] < -0.2 and l0.get_top()[1] < CY1, 7)
        eqs = VGroup(MathTex(r"\mathbf x = \mathbf x^* + \delta\mathbf x", font_size=MS),
                     MathTex(r"\delta\mathbf x(t) = \Phi(t, t_0)\,\delta\mathbf x_0", font_size=MT, color=DC)
                     ).arrange(DOWN, buff=0.45)
        self.fitw(eqs, RW - 0.3)
        eqs.move_to([RX, 1.5, 0])
        txt = ("Your first orbit at epoch is a little off. Write the true state as the reference, plus a small deviation, "
               "delta x. To first order, one matrix carries that deviation from the epoch to any later time. It is "
               "called Phi, the state transition matrix.")
        with self.S(txt, cite="Vallado §10.6, p. 779, Eqs. (10-23), (10-26); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(ref), FadeIn(lref), FadeIn(sk)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[0]), GrowArrow(d0), FadeIn(l0), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(dev), GrowArrow(d1), FadeIn(l1), run_time=1.8)
            self.at(t, T[3][0])
            self.play(FadeIn(eqs[1]), run_time=1.0)

        grid = VGroup(*[ok(Square(side_length=0.3, stroke_color=DC, stroke_width=4))
                        .move_to([RX - 0.9 + 0.32 * i, -1.0 - 0.32 * j, 0]) for i in range(6) for j in range(6)])
        gl = MathTex(r"\frac{\partial\mathbf x(t)}{\partial\mathbf x_0}", font_size=MS, color=DC)
        gl.next_to(grid, RIGHT, buff=0.35)
        self.req(gl.get_right()[0] < CX1 and grid.get_top()[1] < eqs.get_bottom()[1] - 0.2
                 and grid.get_bottom()[1] > CY0, 26)
        txt = ("In plain words, this matrix is a table of sensitivities. Each entry says how much one part of the later state "
               "moves, when one part of the epoch state changes.")
        with self.S(txt, cite="Vallado §10.6, p. 779", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(grid), FadeIn(gl), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(grid[14], color=WHITE, scale_factor=1.6), run_time=1.5)

        var = VGroup(MathTex(r"\dot\Phi(t, t_0) = A(t)\,\Phi(t, t_0)", font_size=MS, color=DC),
                     MathTex(r"\Phi(t_0, t_0) = I", font_size=MS),
                     MathTex(r"A = \frac{\partial\mathbf F}{\partial\mathbf x}\Big|_{\mathbf x^*(t)}", font_size=MS)
                     ).arrange(DOWN, buff=0.35)
        self.fitw(var, RW - 0.4)
        var.move_to([RX, -1.3, 0])
        self.req(var.get_top()[1] < eqs.get_bottom()[1] - 0.2, 8)
        pic = [hd, ref, lref, sk, eqs, d0, l0, dev, d1, l1]
        txt = ("Phi obeys a simple rule. Its rate is A times Phi, and it starts as the identity. A holds the partial "
               "derivatives of the dynamics, taken along the reference orbit.")
        with self.S(txt, cite="Vallado §10.6, pp. 779–780, Eqs. (10-25), (10-27); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(grid), FadeOut(gl), run_time=0.6)
            self.at(t, T[1][0])
            self.play(FadeIn(var[0]), run_time=1.0)
            self.play(FadeIn(var[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(var[2]), run_time=1.0)

        mat = Matrix([["0", "I"], ["G", "0"]], element_to_mobject=MathTex,
                     element_to_mobject_config={"font_size": 72}, h_buff=1.3, v_buff=1.1)
        ok(*mat.get_brackets())
        for br in mat.get_brackets():
            br.set_stroke(width=0)
        ent = mat.get_entries()
        ent[1].set_color(VC)
        ent[2].set_color(DC)
        blk = VGroup(MathTex("A =", font_size=72), mat).arrange(RIGHT, buff=0.3).move_to([-2.9, 0.4, 0])
        gpart = ent[2]
        ipart = ent[1]
        dims = Text("each block 3 × 3", font_size=TS, color=GREY_B).next_to(blk, DOWN, buff=0.45)
        side = VGroup(Text("position changes", font_size=TS, color=VC),
                      Text("with velocity: I", font_size=TS, color=VC),
                      Text("G: gravity gradient", font_size=TS, color=DC),
                      Text("its elements: derivation D5", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.25)
        VGroup(side[0], side[1]).arrange(DOWN, buff=0.15)
        side.arrange(DOWN, buff=0.3)
        self.fitw(side, RW - 0.3)
        side.move_to([RX, 0.3, 0])
        self.req(side.get_right()[0] < CX1 - 0.05, 27)
        txt = ("For two body motion, A has a simple block shape. The top right block is the identity, because the "
               "position changes with the velocity. The bottom left block is the gravity gradient, G. Its elements "
               "are your derivation, D five.")
        with self.S(txt, cite="Vallado §10.7, p. 805, Eq. (10-41); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(blk), FadeIn(dims)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(ipart, color=VC, scale_factor=1.3), FadeIn(side[0]), FadeIn(side[1]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(gpart, color=DC, scale_factor=1.3), FadeIn(side[2]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(side[3]), run_time=0.8)

        stack = MathTex(r"\begin{bmatrix} \mathbf x \\ \Phi \end{bmatrix}", font_size=72)
        cnt = VGroup(MathTex(r"6", font_size=MS, color=RC), MathTex(r"36", font_size=MS, color=DC)
                     ).arrange(DOWN, buff=0.55)
        stack.move_to([-3.2, 0.2, 0])
        cnt.next_to(stack, RIGHT, buff=0.4)
        tot = MathTex(r"6 + 36 = 42\ \text{equations}", font_size=MT, color=DC).move_to([RX, 0.9, 0])
        one = Text("one integration, together", font_size=TX, color=WHITE).move_to([RX, -0.3, 0])
        why = Text("A needs the state", font_size=TS, color=GREY_B).move_to([RX, -1.3, 0])
        self.fitw(tot, RW - 0.3)
        self.fitw(why, RW - 0.3)
        txt = ("Here is the trap. The matrix A depends on the reference orbit itself. So you integrate the six state equations "
               "and the thirty six matrix equations together. That is forty two equations, in one integration.")
        with self.S(txt, cite="Vallado §10.6, p. 780; lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(why)], keep=[hd], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(stack), FadeIn(cnt), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(tot), FadeIn(one), run_time=1.0)

        # the nudge test
        x0, x1, y0, y1 = -5.2, 1.0, -2.4, 1.6
        gmax = 2.0

        def G(tmin, km):
            return np.array([x0 + (x1 - x0) * tmin / (PER / 60), y0 + (y1 - y0) * km / gmax, 0])
        tmn = TN / 60
        fr = self.plot_frame(x0, x1, y0, y1, Text("min", font_size=TS, color=GREY_B),
                             Text("gap (km)", font_size=TS, color=DC),
                             xticks=[(G(0, 0)[0], "0"), (G(PER / 60, 0)[0], f"{PER / 60:.0f}")],
                             yticks=[(G(0, 1)[1], "1"), (G(0, 2)[1], "2")])
        line = polyline([G(a, b / 1e3) for a, b in zip(tmn, GAP_LIN)], DC, 7)
        dts = VGroup(*[dot(G(tmn[k], GAP_NL[k] / 1e3), WHITE, 0.12) for k in range(0, len(TN), 8)])
        dts.set_z_index(3)
        self.req(in_box(line.points, CBOX), 9)
        q = VGroup(Text("nudge 100 m out", font_size=TS, color=DC),
                   Text("gap after", font_size=TS, color=DC),
                   Text("one orbit?", font_size=TS, color=DC)).arrange(DOWN, buff=0.2)
        self.fitw(q, 4.4)
        q.move_to([4.3, 1.2, 0])
        with self.S("Let's test it. Nudge the start one hundred meters outward. After one orbit, how far off is the "
                    "satellite?", tone="question") as t:
            self.swap([FadeIn(fr), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        leg = VGroup(Text("dots: two full runs", font_size=TS, color=WHITE),
                     MathTex(r"\text{line: } \Phi\,\delta\mathbf x_0", font_size=MS, color=DC),
                     MathTex(r"%.2f\ \mathrm{km}" % (GAP_LIN[-1] / 1e3), font_size=MT, color=DC)
                     ).arrange(DOWN, buff=0.35)
        self.fitw(leg, 4.3)
        leg.move_to([4.3, -1.0, 0])
        self.req(leg.get_left()[0] > x1 + 0.6 and leg.get_top()[1] < q.get_bottom()[1] - 0.2, 10)
        txt = ("Let's compute it. The dots are two full nonlinear runs. The line is Phi times the nudge. After one "
               "orbit, the gap has grown to about one point nine kilometers, and the two agree to a few centimeters.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in dts], lag_ratio=0.1), FadeIn(leg[0]), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Create(line), FadeIn(leg[1]), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(leg[2]), run_time=0.8)

        pic = [hd, fr, q, dts, line, leg]
        qq = MathTex(r"\det\Phi = \ ?", font_size=MT, color=DC).move_to([-2.0, 2.5, 0])
        with self.S("Time for a quick check. What is the determinant of Phi, after that orbit?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=pic, rt=0.8)
        self.wait(QPAUSE)

        aa = VGroup(MathTex(r"\Phi^T J\,\Phi = J", font_size=MS),
                    MathTex(r"\det\Phi = " + f"{DET:.10f}", font_size=MS, color=OKC)).arrange(RIGHT, buff=0.6)
        self.fitw(aa, 7.4)
        aa.move_to([(x0 + x1) / 2, 2.5, 0])
        self.req(aa.get_bottom()[1] > y1 + 0.35 and aa.get_right()[0] < q.get_left()[0] - 0.1, 11)
        txt = ("The answer is one, to ten decimal places. Two body motion is a Hamiltonian flow. So Phi is symplectic, and its "
               "determinant stays one. That gives you a free test for your code.")
        with self.S(txt, cite="Cunningham, Margolis & Woffinden, AAS 26-795 (NTRS 20260005716), p. 4, Eqs. (9)–(11); "
                              "lesson m08 L4", tone="key") as t:
            self.swap([ReplacementTransform(qq, aa)], keep=pic + [qq], rt=1.0)
            self.play(Circumscribe(aa[1], color=OKC, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 3 · Normal equations
    # ==================================================================
    def ch_normal(self):
        hd = self.heading("3 · Normal equations")
        b0 = box_label(r"\delta\mathbf x_0", DC, w=1.9)
        b1 = box_label(r"\delta\mathbf x(t_k)", DC, w=2.4)
        b2 = box_label(r"\delta\mathbf z_k", VC, w=1.9)
        row = VGroup(b0, b1, b2).arrange(RIGHT, buff=2.2).move_to([0, 1.5, 0])
        a01 = ok(arrow2(b0.get_right() + 0.1 * RIGHT, b1.get_left() + 0.1 * LEFT, WHITE, 6, 0.22))
        a12 = ok(arrow2(b1.get_right() + 0.1 * RIGHT, b2.get_left() + 0.1 * LEFT, WHITE, 6, 0.22))
        l01 = MathTex(r"\Phi(t_k, t_0)", font_size=MS, color=DC).next_to(a01, UP, buff=0.15)
        l12 = MathTex(r"\tilde H_k", font_size=MS, color=VC).next_to(a12, UP, buff=0.15)
        self.fitw(VGroup(row, l01, l12), CX1 - CX0 - 0.3)
        hint = VGroup(Text("h: predicted range and range rate", font_size=TS, color=GREY_B),
                      MathTex(r"\tilde H_k = \partial\mathbf h/\partial\mathbf x:\ 2\times 6", font_size=MS, color=VC),
                      Text("one element: derivation D6", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        hint.move_to([0, -1.0, 0])
        self.req(hint.get_top()[1] < row.get_bottom()[1] - 0.3, 12)
        txt = ("Now link each measurement to the epoch. The model h predicts the range and range rate from a state. "
               "Its partials, H tilde, form a matrix with two rows and six columns. One of its elements is your derivation, D six.")
        with self.S(txt, cite="lesson m08 L4; Vallado §10.4.1, pp. 762–763") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(b0), GrowArrow(a01), FadeIn(l01), FadeIn(b1)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hint[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(GrowArrow(a12), FadeIn(l12), FadeIn(b2), FadeIn(hint[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(hint[2]), run_time=0.8)

        chain = MathTex(r"H_k = \tilde H_k\,\Phi(t_k, t_0)", font_size=MT, color=WHITE)
        chain.move_to([0, -0.4, 0])
        six = Text("every measurement → the same six numbers at epoch", font_size=TS, color=DC)
        self.fitw(six, CX1 - CX0 - 0.4)
        six.move_to([0, -1.8, 0])
        top = [hd, b0, b1, b2, a01, a12, l01, l12]
        txt = ("Chain the two. H k is H tilde k, times Phi from the epoch to t k. So every measurement, at any time, "
               "speaks about the same six numbers at epoch.")
        with self.S(txt, cite="Vallado §10.4.1, p. 763, Eq. (10-16); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chain)], keep=top, rt=1.0)
            self.play(Indicate(VGroup(l01, l12), color=WHITE, scale_factor=1.1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(six), Indicate(b0, color=DC, scale_factor=1.1), run_time=1.5)

        neq = VGroup(MathTex(r"\mathbf y_k = \mathbf z_k - \mathbf h(\mathbf x^*(t_k))", font_size=MS),
                     MathTex(r"W_k = R_k^{-1}", font_size=MS, color=GREY_B),
                     MathTex(r"\Lambda = \sum_k H_k^T W_k H_k", font_size=MT, color=DC),
                     MathTex(r"\Lambda\,\delta\hat{\mathbf x}_0 = \sum_k H_k^T W_k\,\mathbf y_k", font_size=MT,
                             color=DC))
        VGroup(neq[0], neq[1]).arrange(RIGHT, buff=0.8)
        VGroup(VGroup(neq[0], neq[1]), neq[2], neq[3]).arrange(DOWN, buff=0.45)
        self.fitw(neq, CX1 - CX0 - 0.6)
        neq.move_to([0, 0.1, 0])
        txt = ("Stack the residuals, y k, the measured minus the predicted values. Weight each one by its inverse "
               "variance, so a precise measurement counts more than a noisy one. The correction that minimizes the weighted sum of squares solves the normal equations.")
        with self.S(txt, cite="Vallado §10.3, p. 757, Eq. (10-14); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(neq[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(neq[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(neq[2]), run_time=1.0)
            self.play(FadeIn(neq[3]), run_time=1.0)

        info = VGroup(Text("information matrix", font_size=TX, color=DC),
                      MathTex(r"%d \times 2 = %d\ \text{measurements} \ \rightarrow\ 6\times 6" % (M, 2 * M),
                              font_size=MS)).arrange(DOWN, buff=0.3)
        self.fitw(info, CX1 - CX0 - 0.6)
        info.move_to([0, -2.4, 0])
        self.req(info.get_top()[1] < neq.get_bottom()[1] - 0.15, 13)
        txt = ("Lambda is the information matrix. Every measurement adds its own share. Here, seventy five times two "
               "measurements build one system for six unknowns.")
        with self.S(txt, cite="lesson m08 L4", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Circumscribe(neq[2], color=DC, stroke_width=5, buff=0.1), FadeIn(info[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(info[1]), run_time=1.0)

        q = Text("does Λ use the measured values?", font_size=TX, color=DC).move_to([0, -2.4, 0])
        self.fitw(q, CX1 - CX0 - 0.6)
        with self.S("Here is a question for you. Does Lambda depend on the measured values?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, neq], rt=0.8)
        self.wait(QPAUSE)

        # sigma of position per number of passes (log axis 1 m .. 1000 m)
        x0, x1, y0, y1 = -4.6, 0.8, -2.3, 1.7
        lo, hi = 0.0, 3.0
        bars, xs, clip = self.bars_log(SIGPOS_K, x0, x1, y0, y1, lo, hi,
                                       [BAD] + [OKC] * (NPASS - 1), w=0.6)
        assert clip == [True] + [False] * (NPASS - 1)

        def Y(v):
            return y0 + (y1 - y0) * (np.log10(v) - lo) / (hi - lo)
        fr = self.plot_frame(x0, x1, y0, y1, Text("passes", font_size=TS, color=GREY_B),
                             Text("position sigma (m)", font_size=TS, color=OKC), xlab_right=True,
                             xticks=[(xs[i], str(i + 1)) for i in range(NPASS)],
                             yticks=[(Y(1), "1"), (Y(10), "10"), (Y(100), "100"), (Y(1000), "1000")])
        top1 = VGroup(Text("not determined", font_size=TS, color=BAD), Text("(Λ singular)", font_size=TS, color=BAD)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        top1.next_to([xs[0] + 0.35, y1 - 0.3, 0], RIGHT, buff=0.1).align_to([0, y1 - 0.2, 0], UP)
        self.req(top1.get_left()[0] > xs[0] and top1.get_right()[0] < x1, 14)
        vals = VGroup(MathTex(f"{SIGPOS_K[1]:.0f}", font_size=MS, color=OKC).next_to(bars[1], UP, buff=0.12),
                      MathTex(f"{SIGPOS_K[-1]:.0f}", font_size=MS, color=OKC).next_to(bars[-1], UP, buff=0.12))
        ans = VGroup(Text("No.", font_size=TX, color=OKC),
                     Text("partials and", font_size=TS, color=WHITE),
                     Text("weights only", font_size=TS, color=WHITE),
                     Text("→ before data", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.25)
        self.fitw(ans, 3.6)
        ans.move_to([4.7, 0.6, 0])
        self.req(ans.get_left()[0] > x1 + 1.9, 15)
        cmp_ = Text("computed", font_size=TS, color=GREY_B).move_to([4.7, -1.4, 0])
        txt = ("No. It holds only partials and weights. So you can compute it before any data arrive, and see how "
               "much each pass helps.")
        with self.S(txt, cite="Vallado §10.3, p. 757") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ans[0]), FadeIn(ans[1]), FadeIn(ans[2])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fr), FadeIn(ans[3]), FadeIn(cmp_), run_time=1.0)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.3), run_time=2.2)
        txt = ("With one pass, the position is not determined at all. Two passes give about one hundred ten meters. "
               "All six give about ten.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(top1), Indicate(bars[0], color=BAD, scale_factor=1.05), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(vals[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(vals[1]), run_time=0.8)

    # ==================================================================
    # 4 · Differential correction
    # ==================================================================
    def ch_dc(self):
        hd = self.heading("4 · Differential correction")
        steps = [r"\text{integrate } \mathbf x^*,\ \Phi", r"\text{residuals } \mathbf y_k,\ H_k",
                 r"\text{solve for } \delta\hat{\mathbf x}_0", r"\mathbf x_0^* \leftarrow \mathbf x_0^* + "
                                                                r"\delta\hat{\mathbf x}_0"]
        pos = [np.array([-3.3, 1.5, 0]), np.array([3.3, 1.5, 0]), np.array([3.3, -1.6, 0]),
               np.array([-3.3, -1.6, 0])]
        boxes = VGroup()
        for s_, p in zip(steps, pos):
            b = box_label(s_, WHITE, w=5.2, h=1.1)
            self.fitw(b, 5.6)
            boxes.add(b.move_to(p))
        arrs = VGroup(ok(arrow2(boxes[0].get_right() + 0.1 * RIGHT, boxes[1].get_left() + 0.1 * LEFT, DC, 6, 0.22)),
                      ok(arrow2(boxes[1].get_bottom() + 0.1 * DOWN, boxes[2].get_top() + 0.1 * UP, DC, 6, 0.22)),
                      ok(arrow2(boxes[2].get_left() + 0.1 * LEFT, boxes[3].get_right() + 0.1 * RIGHT, DC, 6, 0.22)),
                      ok(arrow2(boxes[3].get_top() + 0.1 * UP, boxes[0].get_bottom() + 0.1 * DOWN, DC, 6, 0.22)))
        self.req(in_box(np.vstack([b.get_critical_point(d) for b in boxes for d in (UL, DR)]), CBOX), 16)
        txt = ("The problem is not linear, so you iterate. Solve for the correction, add it to the reference, and "
               "integrate again. Then recompute the residuals and the partials, and solve again. This is "
               "differential correction.")
        with self.S(txt, cite="Vallado §10.3, p. 756; lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(boxes[2])], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(arrs[2]), FadeIn(boxes[3]), run_time=1.0)
            self.play(GrowArrow(arrs[3]), FadeIn(boxes[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(arrs[0]), FadeIn(boxes[1]), run_time=1.0)
            self.play(GrowArrow(arrs[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Indicate(arrs, color=WHITE, scale_factor=1.05), run_time=1.5)

        txt = ("In plain words, each loop asks one question. Which small change at epoch explains all the residuals "
               "best? You apply it, and ask again.")
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(boxes[2], color=DC, scale_factor=1.06), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(boxes[3], color=DC, scale_factor=1.06), run_time=1.5)

        st = VGroup(MathTex(r"\text{rms} = \sqrt{\frac{1}{2m}\sum_k \mathbf y_k^T W_k\,\mathbf y_k}", font_size=MS),
                    MathTex(r"\left|\frac{\text{rms}_{old} - \text{rms}_{new}}{\text{rms}_{old}}\right| \le \epsilon",
                            font_size=MS, color=DC)).arrange(DOWN, buff=0.35)
        self.fitw(st, 6.0)
        st.move_to([0, 0.0, 0])
        txt = ("When do you stop? The book watches the weighted RMS of the residuals. When it stops changing, you "
               "quit.")
        with self.S(txt, cite="Vallado §10.3, p. 757, Eq. (10-13); §10.4, p. 768, Eq. (10-18); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(st[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(st[1]), run_time=1.0)

        # the run: rms per iteration on a log axis
        x0, x1, y0, y1 = -5.4, 0.6, -2.4, 1.7
        lo, hi = -0.5, 5.0
        n = 7
        bars, xs, clip = self.bars_log(RMS[:n], x0, x1, y0, y1, lo, hi, [DC] * 5 + [OKC] * 2, w=0.55)
        assert not any(clip)

        def Y(v):
            return y0 + (y1 - y0) * (np.log10(v) - lo) / (hi - lo)
        fr = self.plot_frame(x0, x1, y0, y1, Text("iteration", font_size=TS, color=GREY_B),
                             Text("weighted RMS", font_size=TS, color=DC), xlab_right=True,
                             xticks=[(xs[0], "0"), (xs[3], "3"), (xs[6], "6")],
                             yticks=[(Y(1), "1"), (Y(100), "100"), (Y(10000), r"10^4")])
        one = dashed([x0, Y(1), 0], [x1 + 0.2, Y(1), 0], OKC)
        q = VGroup(Text("guess off by", font_size=TS, color=GREY_B),
                   MathTex(r"2.7\ \mathrm{km},\ \ 2.7\ \mathrm{m/s}", font_size=MS, color=DC),
                   Text("iterations?", font_size=TX, color=DC)).arrange(DOWN, buff=0.3)
        self.fitw(q, 4.2)
        q.move_to([4.4, 1.1, 0])
        with self.S("Let's run it. The first guess is off by about two point seven kilometers. How many iterations do "
                    "you need?", tone="question") as t:
            self.swap([FadeIn(fr), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        lab = VGroup(MathTex(RMS_S[0].replace(",", r"{,}"), font_size=MS, color=DC).next_to(bars[0], RIGHT, buff=0.08)
                     .align_to(bars[0], UP),
                     MathTex(RMS_S[5], font_size=MS, color=OKC).next_to(bars[5], UP, buff=0.12))
        self.req(lab[0].get_top()[1] < CY1 and lab[0].get_bottom()[1] > bars[1].get_top()[1] + 0.05, 18)
        note = VGroup(Text("≈ 1 after 5 steps", font_size=TS, color=OKC),
                      Text("then no change: stop", font_size=TS, color=OKC)).arrange(DOWN, buff=0.25)
        self.fitw(note, 4.4)
        note.move_to([4.4, -1.2, 0])
        txt = ("Here it is. The RMS falls from about twelve thousand, to close to one, after five corrections. The "
               "next one changes nothing. The book seldom needs more than six or seven iterations, from a good start.")
        with self.S(txt, cite="Vallado §10.3, p. 757") as t:
            T = self.sent_times(t, txt)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:6]], lag_ratio=0.35), FadeIn(lab[0]),
                      run_time=2.4)
            self.play(Create(one), FadeIn(lab[1]), FadeIn(note[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(GrowFromEdge(bars[6], DOWN), FadeIn(note[1]), run_time=1.0)

        flo, fhi = 4.0, 11.0                                              # own log axis: 10^4 .. 10^11
        far, xsf, clipf = self.bars_log(RMS_FAR[:4], 3.6, 5.8, y0, y1, flo, fhi, BAD, w=0.4)
        assert not any(clipf)

        def YF(v):
            return y0 + (y1 - y0) * (np.log10(v) - flo) / (fhi - flo)
        base = VGroup(ok(Line([3.5, y0, 0], [5.9, y0, 0], color=GREY_B, stroke_width=4)),
                      ok(Line([3.5, y0, 0], [3.5, y1, 0], color=GREY_B, stroke_width=4)))
        for v, tx_ in ((1e5, r"10^5"), (1e10, r"10^{10}")):
            base.add(ok(Line([3.4, YF(v), 0], [3.6, YF(v), 0], color=GREY_B, stroke_width=4)))
            base.add(MathTex(tx_, font_size=MS, color=GREY_B).next_to([3.4, YF(v), 0], LEFT, buff=0.1))
        topf = Text("start 5× farther: diverges", font_size=TX, color=BAD).move_to([3.5, 2.55, 0])
        ftit = Text("weighted RMS", font_size=TS, color=BAD)
        ftit.align_to([6.3, 0, 0], RIGHT).set_y(y1 + 0.25)
        base.add(ftit)
        g5 = VGroup()
        self.req(topf.get_left()[0] > 0.3 and topf.get_right()[0] < CX1 and base.get_left()[0] > 2.0
                 and ftit.get_top()[1] < topf.get_bottom()[1] - 0.1 and ftit.get_right()[0] < CX1, 19)
        txt = ("Here is the trap. Start five times farther away, and the same fit diverges. The RMS grows with every "
               "step. A start close to the truth is why lesson three exists.")
        with self.S(txt, cite="Vallado §10.3, p. 756", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(topf)], keep=[hd, fr, bars, lab, one], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(base), LaggedStart(*[GrowFromEdge(b, DOWN) for b in far], lag_ratio=0.35),
                      run_time=2.0)

    # ==================================================================
    # 5 · Can you trust P?
    # ==================================================================
    def ch_trust(self):
        hd = self.heading("5 · Can you trust P?")
        pc = VGroup(MathTex(r"P_0 = \Lambda^{-1}", font_size=72, color=DC),
                    MathTex(r"\sigma_x,\ \sigma_y,\ \sigma_z = %.1f,\ %.1f,\ %.1f\ \mathrm m" % tuple(SIGXYZ),
                            font_size=MS),
                    MathTex(r"\text{position: } \approx %.0f\ \mathrm m\ (1\sigma)" % SIGPOS, font_size=MT, color=OKC)
                    ).arrange(DOWN, buff=0.45)
        self.fitw(pc, CX1 - CX0 - 0.6)
        pc.move_to([0, 0.7, 0])
        warn = Text("accurate only if the models match reality", font_size=TX, color=BAD)
        self.fitw(warn, CX1 - CX0 - 0.6)
        warn.move_to([0, -2.4, 0])
        txt = ("Your fit gives you more than a state. The inverse of Lambda is the covariance, P zero. Here it says "
               "the position is known to about ten meters.")
        with self.S(txt, cite="Vallado §10.3, p. 757, Eq. (10-14); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(Write(pc[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(pc[1]), FadeIn(pc[2]), run_time=1.0)
        with self.S("But the book adds a warning. These numbers are accurate only if your models match reality. So "
                    "you check them, twice.", cite="Vallado §10.3, p. 757") as t:
            self.play(FadeIn(warn), run_time=1.0)

        # normalised residuals
        x0, x1, y0, y1 = -5.6, 3.0, -2.5, 1.9
        ym = (y0 + y1) / 2
        vmax = 10.0

        def Pn(i, v):
            return np.array([x0 + (x1 - x0) * i / M, ym + (y1 - ym) * v / vmax, 0])
        band = ok(Rectangle(width=x1 - x0, height=Pn(0, 1)[1] - Pn(0, -1)[1], stroke_width=0, fill_color=OKC,
                            fill_opacity=0.18).move_to([(x0 + x1) / 2, ym, 0]))
        fr = self.plot_frame(x0, x1, y0, y1, None, Text("residual / sigma", font_size=TS, color=WHITE),
                             yticks=[(Pn(0, 5)[1], "5"), (Pn(0, 0)[1], "0"), (Pn(0, -5)[1], "-5")], xaxis_y=ym)

        def cloud(Y_):
            return VGroup(*[dot(Pn(i + 0.5, Y_[i, j]), (RC, VC)[j], 0.06) for i in range(M) for j in range(2)])
        c1 = cloud(NRES)
        c3 = cloud(NRES3)
        self.req(in_box(np.array([d.get_center() for d in c3]), CBOX), 20)
        r1 = MathTex(r"\text{rms} = %.2f" % RMS[-1], font_size=MT, color=OKC).move_to([4.9, 0.9, 0])
        k1 = VGroup(Text("range", font_size=TS, color=RC), Text("range rate", font_size=TS, color=VC),
                    Text("in time order", font_size=TS, color=GREY_B)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([4.9, -1.5, 0])
        txt = ("First check, the normalized residuals. Divide each residual by its sigma. Ours scatter around zero, "
               "and their RMS is zero point nine nine, close to one.")
        with self.S(txt, cite="lesson m08 L4; Vallado §10.4, p. 768, Eq. (10-18)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), FadeIn(band), FadeIn(k1)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in c1], lag_ratio=0.01), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(r1), run_time=0.8)

        q = VGroup(Text("true noise", font_size=TS, color=BAD),
                   Text("= 3 × assumed:", font_size=TS, color=BAD),
                   Text("rms = ?", font_size=TX, color=BAD)).arrange(DOWN, buff=0.15)
        self.fitw(q, 3.4)
        q.move_to([4.9, 2.1, 0])
        self.req(q.get_bottom()[1] > r1.get_top()[1] + 0.1, 21)
        with self.S("Now make the true noise three times bigger than you assumed. What happens to the RMS?",
                    tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        r3 = MathTex(r"\text{rms} = %.1f" % RMS3[-1], font_size=MT, color=BAD).move_to(r1)
        txt = ("It rises to about three. A large RMS means a model error, or sigmas that are too optimistic. And the "
               "covariance is then too small, by a factor of three in sigma.")
        with self.S(txt, cite="lesson m08 L4; Vallado §10.3, p. 757") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(c1), FadeIn(c3), ReplacementTransform(r1, r3), run_time=1.8)
            self.at(t, T[1][0])
            self.play(Indicate(r3, color=BAD, scale_factor=1.1), run_time=1.2)

        # NEES
        nees = VGroup(MathTex(r"\epsilon = \mathbf e^T P_0^{-1}\,\mathbf e", font_size=MT, color=DC),
                      MathTex(r"\mathbf e = \hat{\mathbf x}_0 - \mathbf x_{0,true}", font_size=MS, color=GREY_B),
                      MathTex(r"\chi^2,\ 6\ \text{degrees of freedom: mean } 6", font_size=MS)
                      ).arrange(DOWN, buff=0.35)
        self.fitw(nees, CX1 - CX0 - 0.6)
        nees.move_to([0, 0.6, 0])
        txt = ("Second check, in simulation. Repeat the fit with new noise, and compute the NEES. That is e transposed, "
               "times P inverse, times e. For a consistent estimator, it follows a chi square law. Its mean is six, one "
               "for each state element.")
        with self.S(txt, cite="Chen et al., arXiv:1807.08855, §II, p. 2, Eq. (18); Chen et al., arXiv:2306.07225, "
                              "§III.A, p. 6, Eqs. (10)–(11); lesson m08 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nees[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(nees[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(nees[2]), run_time=1.0)

        hx0, hx1, hy0, hy1 = -5.6, 1.6, -2.4, 1.2
        cmax = 160.0
        assert HIST_NEES.max() < cmax and CHI6.max() < cmax

        def H(xv, cnt):
            return np.array([hx0 + (hx1 - hx0) * xv / NB, hy0 + (hy1 - hy0) * cnt / cmax, 0])
        bars = VGroup()
        for i, cnt in enumerate(HIST_NEES):
            if cnt == 0:
                continue
            h = H(0, cnt)[1] - hy0
            bars.add(ok(Rectangle(width=(hx1 - hx0) / NB * 0.92, height=h, stroke_width=0, fill_color=VC,
                                  fill_opacity=0.75).move_to([H(i + 0.5, 0)[0], hy0 + h / 2, 0])))
        curve = polyline([H(xv, cv) for xv, cv in zip(np.linspace(0, NB, 201), CHI6)], DC, 6)
        mline = dashed(H(NEES_MEAN, 0), H(NEES_MEAN, cmax), OKC, 5)
        fr2 = self.plot_frame(hx0, hx1, hy0, hy1, MathTex(r"\epsilon", font_size=MS, color=GREY_B),
                              Text("runs", font_size=TS, color=GREY_B),
                              xticks=[(H(0, 0)[0], "0"), (H(6, 0)[0], "6"), (H(12, 0)[0], "12")])
        res = VGroup(Text("1000 runs,", font_size=TS, color=WHITE), Text("new noise", font_size=TS, color=WHITE),
                     Text("(linearised fits)", font_size=TS, color=GREY_B),
                     MathTex(r"\text{mean} = %.2f" % NEES_MEAN, font_size=MT, color=OKC),
                     MathTex(r"\chi^2_6\ \text{curve}", font_size=MS, color=DC)).arrange(DOWN, buff=0.3)
        self.fitw(res, 4.4)
        res.move_to([4.3, -0.2, 0])
        self.req(res.get_left()[0] > hx1 + 0.4, 22)
        txt = ("Let's run a thousand fits. The average NEES comes out at six point zero two. Here, the covariance "
               "matches the real errors.")
        with self.S(txt, cite="Chen et al., arXiv:2306.07225, §III.A, p. 6, Eq. (11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr2), FadeIn(res[0]), FadeIn(res[1]), FadeIn(res[2])], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), run_time=2.0)
            self.at(t, T[1][0])
            self.play(Create(mline), FadeIn(res[3]), Create(curve), FadeIn(res[4]), run_time=1.5)

        lim = VGroup(Text("P knows only your models", font_size=TX, color=BAD),
                     Text("station off by 500 m → orbit off by ≥ 500 m, unless estimated", font_size=TS, color=WHITE),
                     Text("force-model errors grow with time", font_size=TS, color=WHITE))
        lim.arrange(DOWN, buff=0.5)
        self.fitw(lim, CX1 - CX0 - 0.2)
        lim.move_to([0, 0.2, 0])
        txt = ("One limit remains. P knows only the models you gave it. A station position that is off by five hundred "
               "meters puts at least that error into the orbit, unless the fit estimates it. And even a perfect epoch "
               "state degrades over time, through force model errors.")
        with self.S(txt, cite="Vallado §10.8.5, p. 827; §10.8.4, p. 825; §10.3, p. 757", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(lim[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lim[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(lim[2]), run_time=1.0)
            self.ch_recap(t)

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
        # 1: station, rho
        m = mid(0)
        c = m + np.array([-0.3, -0.55, 0])
        g = VGroup(earth_disc(c, 0.45), polyline(arc_pts(c, 1.4, 160, 20), GREY_B, 4))
        pst, psat = c + 0.45 * dirv(55), c + 1.4 * dirv(120)
        g.add(ok(arrow2(pst, psat, DC, 6, 0.18)), dot(psat, WHITE, 0.08))
        out.append(VGroup(g, cap(0, MathTex(r"\rho,\ \dot\rho", font_size=MS))))
        # 2: the nudge gap
        m = mid(1)

        def G(tmin, km):
            return m + np.array([-1.6 + 3.2 * tmin / (PER / 60), -0.9 + 1.8 * km / 2.0, 0])
        g = VGroup(polyline([G(a, b / 1e3) for a, b in zip(TN / 60, GAP_LIN)], DC, 5),
                   ok(Line(G(0, 0), G(PER / 60, 0), color=GREY_B, stroke_width=4)))
        out.append(VGroup(g, cap(1, MathTex(r"\delta\mathbf x(t) = \Phi\,\delta\mathbf x_0", font_size=MS))))
        # 3: the normal equations
        m = mid(2)
        g = VGroup(*[ok(Square(side_length=0.22, stroke_color=DC, stroke_width=4)
                        .move_to(m + np.array([(i - 2.5) * 0.24, (j - 2.5) * 0.24 - 0.2, 0])))
                     for i in range(6) for j in range(6)])
        out.append(VGroup(g, cap(2, MathTex(r"\Lambda = \sum H^T W H", font_size=MS))))
        # 4: rms bars
        m = mid(3)
        g = VGroup()
        for i, v in enumerate(RMS[:7]):
            h = 1.7 * max(np.log10(v) + 0.5, 0.05) / 5.5
            g.add(ok(Rectangle(width=0.3, height=h, stroke_width=0, fill_color=OKC if i >= 5 else DC,
                               fill_opacity=0.85).move_to(m + np.array([-1.3 + 0.42 * i, -0.9 + h / 2, 0]))))
        out.append(VGroup(g, cap(3, Text("iterate: RMS settles", font_size=TS))))
        # 5: NEES histogram
        m = mid(4)
        g = VGroup()
        for i, cnt in enumerate(HIST_NEES[:16]):
            h = 1.7 * cnt / 160
            if h > 0.01:
                g.add(ok(Rectangle(width=0.17, height=h, stroke_width=0, fill_color=VC, fill_opacity=0.8)
                         .move_to(m + np.array([-1.5 + 0.19 * i, -0.9 + h / 2, 0]))))
        out.append(VGroup(g, cap(4, Text("NEES: check P", font_size=TS))))
        return out

    def ch_recap(self, t_prev):
        hd = self.heading("Recap")
        th = self.thumbs()
        txt = ("Here are the five ideas. A station measures range and range rate. The transition matrix carries a small error from the "
               "epoch to any time. The normal equations collect every measurement into one six by six system. You "
               "iterate until the weighted RMS stops changing. And you trust P only after the residuals and the NEES "
               "agree with it.")
        with self.key_after(t_prev, txt, cite="Vallado §4.4, p. 260; §10.6, pp. 779–780; §10.3, pp. 756–757; "
                                              "Chen et al. 2018, p. 2") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(hd)], rt=0.8)
            for k in range(5):
                self.at(t, max(0.0, T[k + 1][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=DC),
                     Text("five functions  ·  gnclab check m08.L4", font_size=TX, color=GREY_B),
                     Text("predict the weakest direction first  ·  D5, D6", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the five functions, and run the lesson check. Before the "
                    "project, decide which direction one station sees worst. Then derive D five and D six on "
                    "paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
