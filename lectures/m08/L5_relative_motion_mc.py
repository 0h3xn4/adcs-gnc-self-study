"""m08.L5 - Relative motion and Monte Carlo (animated lecture).

Built on the approved M01 lectures and M04/M05/M08 L1-L4 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M08):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration uses
  (asserted below): the RIC example (two satellites on one circular orbit, 1 km apart), the CW motions
  (from the transition matrix Phi = expm(A t)), the two-burn transfer, its cost against the flight time,
  the Monte Carlo of the first burn (exact rotation of the burn, seed 7), the linear covariance, the
  scatter of the sigma estimate over 40 seeds, and the zero-failure probability (1 - p)^N;
- sketches (the Shuttle/LDEF pictures, the commanded and actual burn, the 1 km picture) say "sketch";
- plots whose two axes have different scales say "axes not to scale" and carry no in-track ticks;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m08.py, lesson m08 L5): the lecture does not show or say the CW solution
x(t) or any row of Phi (derivation D7: "its radial row is your derivation, D seven"), nor the condition
on ydot0 that removes the drift (D8: "that condition is your derivation, D eight"); the closed ellipse
starts on the in-track axis with no radial offset and its start velocity is not shown. It shows no
drift rate and no drift per orbit (drill m08.cw phasing): the drift plots have no in-track ticks. It
shows no cross-track formula (drill m08.cw cross-track). It does not show the first-order covariance
of the burn error nor its trace (drill m08.monte-carlo exec-sigma), the binomial standard error (drill
mc-std-err), or the inequality / formula for the number of zero-failure runs (drill zero-fail: "the
lesson gives the rule, and the drill makes you use it"); it shows only (1 - p)^N (Hanson & Beard
Eq. 26) for p = 2 % (not a drill value). It does not use the lesson's notebook case (2 km to 100 m,
0.4 orbit, 2 % and 1 deg) and does not pose the check-yourself questions as such.

Course conventions (lesson m08 L5): SI units, mu = 3.986004418e14 m^3/s^2, R_E = 6378.137 km, RIC:
x = R radial (r_c / r_c), z = C along h_c, y = I = z x x; rho = r_d - r_c, omega = h_c / r_c^2,
CW: xdd - 3n^2 x - 2n yd = 0, ydd + 2n xd = 0, zdd + n^2 z = 0; Phi = [[Phi_rr, Phi_rv], [Phi_vr, Phi_vv]].
Every cited narration block is listed in L5_relative_motion_mc.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.linalg import expm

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
RAD = RED                         # R axis (radial)
INT = GREEN                       # I axis (in-track)
CRS = "#58c4dd"                   # C axis (cross-track)
DEP = ORANGE                      # the deputy and its path
BURN = YELLOW                     # burns, highlights, the question
SMP = "#58c4dd"                   # Monte Carlo samples
LIN = GREEN                       # linear covariance, agreement
BAD = RED                         # errors, wrong results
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
RC0 = R_E + 400e3                 # circular chief orbit, 400 km altitude
N_ = np.sqrt(MU / RC0 ** 3)       # mean motion (lesson)
TP = 2 * np.pi / N_               # chief period
A_CW = np.zeros((6, 6))           # CW as x_dot = A x (lesson; Vallado Eq. 6-61, omega = n)
A_CW[:3, 3:] = np.eye(3)
A_CW[3, 0], A_CW[3, 4], A_CW[4, 3], A_CW[5, 2] = 3 * N_ ** 2, 2 * N_, -2 * N_, -N_ ** 2


def stm(t):
    """Phi(t) = e^{A t} (lesson). Only used numerically; no row is ever shown (D7)."""
    return expm(A_CW * t)


def blocks(t):
    P = stm(t)
    return P[:3, :3], P[:3, 3:], P[3:, :3], P[3:, 3:]


def traj(x0, t_end, k=240):
    return np.array([stm(t) @ x0 for t in np.linspace(0, t_end, k + 1)])


# ---- chapter 1: two satellites on one circular orbit, 1 km apart (deputy ahead)
_th = 1000.0 / RC0
_vc = np.sqrt(MU / RC0)
E1_RC, E1_VC = np.array([RC0, 0, 0.0]), np.array([0, _vc, 0.0])
E1_RD = RC0 * np.array([np.cos(_th), np.sin(_th), 0.0])
E1_VD = _vc * np.array([-np.sin(_th), np.cos(_th), 0.0])
E1_RHO = E1_RD - E1_RC
E1_W = np.cross(E1_RC, E1_VC) / RC0 ** 2                         # omega = h_c / r_c^2 (lesson)
E1_DN = E1_VD - E1_VC                                            # rho_dot seen in N
E1_WR = np.cross(E1_W, E1_RHO)
E1_DR = E1_DN - E1_WR                                            # rho_dot seen in RIC (lesson)
assert abs(np.linalg.norm(E1_RHO) - 1000.0) < 1e-3
assert f"{np.linalg.norm(E1_DN):.2f}" == "1.13" and f"{np.linalg.norm(E1_WR):.2f}" == "1.13"
assert np.linalg.norm(E1_DR) < 1e-9                              # the deputy sits still in RIC

# ---- chapter 2: CW motions (RIC components, metres)
L_X0 = np.array([-1000.0, 0, 0, 0, 1.5 * N_ * 1000.0, 0])       # 1 km below, circular (start velocity never shown)
L_T = 0.4 * TP
L_PATH = traj(L_X0, L_T)
assert np.allclose(L_PATH[:, 0], -1000.0, atol=1e-6) and L_PATH[-1, 1] > 3000   # stays 1 km below, moves ahead
F_X0 = np.array([0.0, 1000.0, 0, N_ * 1000.0 / 2, 0, 0])         # closed loop, starts 1 km ahead (no radial offset)
F_PATH = traj(F_X0, TP)
assert abs(F_PATH[:, 0].max() - 500) < 1 and abs(F_PATH[:, 0].min() + 500) < 1
assert abs(F_PATH[:, 1].max() - 1000) < 1 and abs(F_PATH[:, 1].min() + 1000) < 1  # 2 : 1 (Vallado p. 400)
assert np.linalg.norm(F_PATH[-1] - F_X0) < 1e-6                 # closed after one orbit
D_X0 = np.array([250.0, 0, 0, 0, 0, 0])                          # 250 m above, at rest in RIC: drifts behind
D_T = 1.5 * TP
D_PATH = traj(D_X0, D_T)
assert D_PATH[-1, 1] < -10e3 and D_PATH[:, 1].max() < 1e-6       # behind, and never ahead

# ---- chapter 3: two-burn transfer, 3 km behind to 200 m behind, 0.35 orbit
T_X0 = np.array([0.0, -3000.0, 0, 0, 0, 0])
T_RF = np.array([0.0, -200.0, 0])
T_TOF = 0.35 * TP
assert f"{T_TOF / 60:.0f}" == "32"


def two_burn(x0, rf, tof):
    """Lesson m08 L5: r_f = Phi_rr r0 + Phi_rv v0+; dv1 = v0+ - v0; dv2 cancels the arrival velocity."""
    Prr, Prv, Pvr, Pvv = blocks(tof)
    v0p = np.linalg.solve(Prv, rf - Prr @ x0[:3])
    vf = Pvr @ x0[:3] + Pvv @ v0p
    return v0p - x0[3:], -vf, v0p


T_DV1, T_DV2, T_V0P = two_burn(T_X0, T_RF, T_TOF)
T_PATH = traj(np.r_[T_X0[:3], T_V0P], T_TOF)
assert np.linalg.norm(T_PATH[-1, :3] - T_RF) < 1e-6
assert f"{np.linalg.norm(T_DV1):.2f}" == "1.41" and f"{np.linalg.norm(T_DV2):.2f}" == "1.41"
assert f"{np.linalg.norm(T_DV1) + np.linalg.norm(T_DV2):.2f}" == "2.82"
assert T_DV1[0] < -1.3 and 0 < T_DV1[1] < 0.4                    # "mostly downward"
assert -800 < T_PATH[:, 0].min() < -700 and T_PATH[:, 0].max() < 1e-6
COST_F = np.linspace(0.2, 0.9, 71)
COST = np.array([sum(np.linalg.norm(d) for d in two_burn(T_X0, T_RF, f * TP)[:2]) for f in COST_F])
assert np.all(np.diff(COST) < 0) and COST.max() < 6.0            # here: more time, less fuel
COST_23 = sum(np.linalg.norm(d) for d in two_burn(T_X0, T_RF, 2 / 3 * TP)[:2])
assert COST_23 < 1.0                                             # "below one meter per second"
assert abs(np.linalg.det(blocks(TP)[1])) < 1e-6 * N_ ** -3       # Phi_rv singular at one full orbit

# ---- chapter 4: Monte Carlo of the first burn (2 %, 0.5 deg), seed 7
SIG_M, SIG_A = 0.02, 0.5 * D2R
N_MC, SEED = 2000, 7


def rodrigues(v, k):
    th = np.linalg.norm(k)
    k = k / th
    return v * np.cos(th) + np.cross(k, v) * np.sin(th) + k * (k @ v) * (1 - np.cos(th))


def burn_samples(dv, sm, sa, n, rng):
    """Lesson error model: |dv_act| = (1 + eps)|dv|, tilt by a e1 + b e2 perpendicular to dv (exact rotation)."""
    d = dv / np.linalg.norm(dv)
    e1 = np.cross(d, [0, 0, 1.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    eps, a, b = rng.normal(0, sm, n), rng.normal(0, sa, n), rng.normal(0, sa, n)
    return np.array([(1 + eps[i]) * rodrigues(dv, a[i] * e1 + b[i] * e2) for i in range(n)])


_, PRV, _, _ = blocks(T_TOF)
MC_DV = burn_samples(T_DV1, SIG_M, SIG_A, N_MC, np.random.default_rng(SEED)) - T_DV1   # burn errors
MC_MISS = MC_DV @ PRV.T                                          # CW is linear: miss = Phi_rv dv
assert np.allclose(burn_samples(T_DV1, SIG_M, SIG_A, N_MC, np.random.default_rng(SEED)) - T_DV1, MC_DV)  # same seed, same runs
_d = T_DV1 / np.linalg.norm(T_DV1)
_P_DV = np.linalg.norm(T_DV1) ** 2 * (SIG_M ** 2 * np.outer(_d, _d) + SIG_A ** 2 * (np.eye(3) - np.outer(_d, _d)))
P_MISS = PRV @ _P_DV @ PRV.T                                     # linear covariance (computed, never shown)
MC_SIG = MC_MISS.std(axis=0, ddof=1)
LIN_SIG = np.sqrt(np.diag(P_MISS))
assert f"{MC_SIG[1]:.0f}" == "70" and f"{LIN_SIG[1]:.0f}" == "71"            # in-track 1 sigma
assert f"{MC_SIG[0]:.0f}" == "36" and f"{LIN_SIG[0]:.0f}" == "36"            # radial 1 sigma
assert abs(MC_SIG[1] / LIN_SIG[1] - 1) < 0.02 and abs(MC_SIG[0] / LIN_SIG[0] - 1) < 0.02   # "within two percent"
_ev, _evec = np.linalg.eigh(P_MISS[:2, :2])
assert abs(_evec[1, 1]) > 0.9 and _ev[1] > 5 * _ev[0]     # long axis within 26 deg of in-track
_along = MC_DV @ _d
_e1 = np.cross(_d, [0, 0, 1.0])
_e1 /= np.linalg.norm(_e1)
_across = MC_DV @ _e1                                            # in-plane, perpendicular to the burn
assert _along.std() > 2 * _across.std()                         # stretched along the burn

# ---- chapter 5: the scatter of the in-track sigma estimate over 40 seeds
SE_N = (100, 400, 1600)
SE_EST = []
for _n in SE_N:
    _e = []
    for _s in range(40):
        _m = (burn_samples(T_DV1, SIG_M, SIG_A, _n, np.random.default_rng(1000 + _s)) - T_DV1) @ PRV.T
        _e.append(_m[:, 1].std(ddof=1))
    SE_EST.append(np.array(_e))
SE_SPREAD = [e.std(ddof=1) for e in SE_EST]
assert [f"{s:.1f}" for s in SE_SPREAD] == ["4.4", "2.2", "1.1"]
assert all(1.8 < SE_SPREAD[i] / SE_SPREAD[i + 1] < 2.2 for i in range(2))       # 4x runs: about half
assert min(e.min() for e in SE_EST) > 60 and max(e.max() for e in SE_EST) < 84
P_FAIL, N_CLEAN = 0.02, 150
P_CLEAN = (1 - P_FAIL) ** N_CLEAN                                # Hanson & Beard Eq. (26)
assert f"{100 * P_CLEAN:.1f}" == "4.8"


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


def cloud(points, color, r=0.028, opacity=0.75):
    """Many small diamonds as ONE VMobject (one leaf for the layout check)."""
    m = VMobject(stroke_width=0, fill_color=color, fill_opacity=opacity)
    for p in points:
        p = np.asarray(p, float)
        q = [p + r * UP, p + r * RIGHT, p + r * DOWN, p + r * LEFT, p + r * UP]
        m.start_new_path(q[0])
        m.add_points_as_corners(q[1:])
    m.audit_ok = True
    return m


def ellipse_pts(P2, c, s, k=1.0, n=120):
    """k-sigma ellipse of a 2x2 covariance [[in-track, ...]] drawn around c with scale s."""
    ev, evec = np.linalg.eigh(P2)
    t = np.linspace(0, 2 * np.pi, n)
    pts = (evec @ np.diag(k * np.sqrt(ev)) @ np.vstack([np.cos(t), np.sin(t)])).T
    return [c + s * np.array([p[0], p[1], 0.0]) for p in pts]


def out_of_page(p, color, r=0.2):
    g = VGroup(Circle(radius=r, color=color, stroke_width=5).move_to(p), Dot(p, radius=0.06, color=color))
    return ok(g)


def into_page(p, color, r=0.2):
    d = r * 0.7
    g = VGroup(Circle(radius=r, color=color, stroke_width=5).move_to(p),
               Line(p + d * (UP + LEFT) / np.sqrt(2), p + d * (DOWN + RIGHT) / np.sqrt(2), color=color, stroke_width=5),
               Line(p + d * (UP + RIGHT) / np.sqrt(2), p + d * (DOWN + LEFT) / np.sqrt(2), color=color, stroke_width=5))
    return ok(g)


class Lecture(LectureScene):
    lecture_id = "m08.L5"
    title = "Relative motion and Monte Carlo"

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
        self.ch_frame()
        self.ch_cw()
        self.ch_target()
        self.ch_errors()
        self.ch_runs()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def ric_axes(self, o, left, right, down, up, ticks_x=(), ticks_y=(), chief_lab=True):
        """In-track (I) to the right, radial (R) up, chief at o. Ticks: (scene offset, tex)."""
        o = np.asarray(o, float)
        g = VGroup(ok(arrow2(o + left * RIGHT, o + right * RIGHT, INT, 5, 0.2)),
                   ok(arrow2(o + down * UP, o + up * UP, RAD, 5, 0.2)))
        g.add(Text("I", font_size=TX, color=INT).next_to(o + right * RIGHT, DOWN, buff=0.12).shift(0.1 * LEFT))
        g.add(Text("R", font_size=TX, color=RAD).next_to(o + up * UP, LEFT, buff=0.15).shift(0.1 * DOWN))
        for xs, tx in ticks_x:
            g.add(ok(Line(o + xs * RIGHT + 0.1 * DOWN, o + xs * RIGHT + 0.1 * UP, color=GREY_B, stroke_width=4)))
            g.add(MathTex(tx, font_size=MS, color=GREY_B).move_to(o + xs * RIGHT + 0.45 * DOWN))
        for ys, tx in ticks_y:
            g.add(ok(Line(o + ys * UP + 0.1 * LEFT, o + ys * UP + 0.1 * RIGHT, color=GREY_B, stroke_width=4)))
            g.add(MathTex(tx, font_size=MS, color=GREY_B).next_to(o + ys * UP + 0.12 * LEFT, LEFT, buff=0.1))
        ch = dot(o, WHITE, 0.11)
        g.add(ch)
        if chief_lab:
            g.add(Text("chief", font_size=TS, color=WHITE).next_to(o, UR, buff=0.12))
        return g

    def mover(self, path_pts, color=DEP, r=0.12):
        """A dot that follows path_pts (uniform in time) and a growing trail; returns (dot, trail, anim)."""
        pts = [np.asarray(p, float) for p in path_pts]
        d = dot(pts[0], color, r)
        trail = polyline([pts[0], pts[0] + 0.001 * RIGHT], color, 5)

        def upd(m, a):
            k = a * (len(pts) - 1)
            i = min(int(k), len(pts) - 2)
            f = k - i
            m.move_to(pts[i] * (1 - f) + pts[i + 1] * f)

        def upd_trail(m, a):
            k = max(2, int(a * (len(pts) - 1)) + 1)
            m.set_points_as_corners(pts[:k] if k > 1 else [pts[0], pts[0] + 0.001 * RIGHT])
        return d, trail, [UpdateFromAlphaFunc(d, upd, rate_func=linear),
                          UpdateFromAlphaFunc(trail, upd_trail, rate_func=linear)]

    def to_ric(self, pts, o, sx, sy):
        """RIC metres (x radial, y in-track) -> scene (in-track right, radial up)."""
        o = np.asarray(o, float)
        return [o + np.array([sy * p[1], sx * p[0], 0.0]) for p in np.atleast_2d(pts)]

    def shuttle(self, c, w=2.4, h=0.7):
        body = ok(RoundedRectangle(width=w, height=h, corner_radius=0.25, stroke_color=WHITE, stroke_width=5,
                                   fill_color=GREY_D, fill_opacity=1).move_to(c))
        return body

    def ldef(self, c, w=0.9, h=0.4):
        return ok(Rectangle(width=w, height=h, stroke_color=BURN, stroke_width=5, fill_color=GREY_E,
                            fill_opacity=1).move_to(c))

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 8 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # sketch 1: the direct approach, braking plume on the target
        orb = self.shuttle([-4.6, -0.3, 0])
        lorb = Text("Orbiter", font_size=TS, color=WHITE).next_to(orb, DOWN, buff=0.25)
        tgt = self.ldef([-1.4, -0.3, 0])
        ltgt = Text("LDEF", font_size=TS, color=BURN).next_to(tgt, DOWN, buff=0.25)
        nose = np.array([-3.4, -0.3, 0])
        plume = VGroup(*[ok(arrow2(nose + 0.1 * RIGHT, np.array([-1.95, -0.3 + dy, 0]), BAD, 5, 0.18))
                         for dy in (-0.25, 0.0, 0.25)])
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.6, 2.4, 0])
        lsim = Text("simulated", font_size=TS, color=BAD).move_to([-2.75, 0.45, 0])
        cap = VGroup(Text("Shuttle retrieves LDEF", font_size=TX, color=WHITE),
                     Text("(NASA report, 1978)", font_size=TS, color=GREY_B),
                     Text("Gemini, Apollo: the braking", font_size=TS, color=BAD),
                     Text("plume hit the target", font_size=TS, color=BAD),
                     Text("Orbiter ≈ 10 × heavier", font_size=TS, color=WHITE),
                     Text("than LDEF", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.25)
        self.fitw(cap, RW - 0.4)
        cap.move_to([RX, 0.2, 0])
        txt = ("Welcome to Module eight, lesson five. In nineteen seventy eight, a NASA report described how the "
               "Space Shuttle could retrieve a satellite called LDEF. On Gemini and Apollo, the chaser braked with "
               "its jets near the target, and the plume hit the target. The Orbiter is about ten times heavier than "
               "LDEF. Simulations showed that braking the same way could disturb LDEF significantly.")
        with self.S(txt, cite="Hall, NASA TM-78668, pp. 1, 3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(orb), FadeIn(lorb), FadeIn(tgt), FadeIn(ltgt), FadeIn(sk),
                      FadeIn(cap[0]), FadeIn(cap[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cap[2]), FadeIn(cap[3]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(cap[4]), FadeIn(cap[5]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(LaggedStart(*[GrowArrow(a) for a in plume], lag_ratio=0.2), FadeIn(lsim), run_time=1.0)
            self.play(Wiggle(tgt, scale_value=1.15, rotation_angle=0.08 * TAU), run_time=1.5)

        # sketch 2: R-bar, coming up from below
        cE = np.array([-2.8, -8.8, 0])
        earth = polyline(arc_pts(cE, 6.2, 70, 110), EDGE, 6)
        tgt2 = self.ldef([-2.8, 1.7, 0])
        ltgt2 = Text("LDEF", font_size=TS, color=BURN).next_to(tgt2, RIGHT, buff=0.3)
        rbar = dashed([-2.8, 1.4, 0], [-2.8, -2.4, 0], RAD, 5)
        lrbar = Text("R-bar", font_size=TS, color=RAD).move_to([-4.3, 0.6, 0])
        orb2 = self.shuttle([-2.8, -1.7, 0], w=1.8, h=0.55)
        up = ok(arrow2([-2.8, -1.3, 0], [-2.8, 0.2, 0], DEP, 6, 0.22))
        lE = Text("Earth", font_size=TS, color=EDGE).move_to([-5.95, -2.75, 0])
        cap2 = VGroup(Text("R-bar approach:", font_size=TX, color=WHITE),
                      Text("come up from below", font_size=TS, color=WHITE),
                      Text("orbital mechanics brakes", font_size=TS, color=INT),
                      Text("the closing speed", font_size=TS, color=INT),
                      Text("today: relative motion", font_size=TX, color=BURN)).arrange(DOWN, buff=0.3)
        self.fitw(cap2, RW - 0.4)
        cap2.move_to([RX, 0.2, 0])
        self.req(earth.get_bottom()[1] > CY0 and lrbar.get_left()[0] > CX0, 1)
        txt = ("One answer was the R bar approach, from below the target. There, orbital mechanics itself brakes "
               "the closing speed. To plan such an approach, you need relative motion. That is today's topic.")
        with self.S(txt, cite="Hall, NASA TM-78668, pp. 4, 41") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tgt2), FadeIn(ltgt2), Create(rbar), FadeIn(lrbar), FadeIn(orb2), FadeIn(earth),
                       FadeIn(lE), FadeIn(sk), FadeIn(cap2[0]), FadeIn(cap2[1])], keep=[sk], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(up), FadeIn(cap2[2]), FadeIn(cap2[3]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(cap2[4]), run_time=0.8)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module eight, lesson five, the last lesson of the module. Lesson four fitted an orbit to "
               "tracking data, with batch least squares. Today, a second spacecraft flies close to a first one. "
               "After this, the module project and the exam follow.")
        with self.S(txt, cite="lesson m08 L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M08 L4 -------------------------------------------------------
        h_back = band_title("From lesson 4")
        th = self.l4_thumbs()
        txt = ("First, a short look back. The state transition matrix carries a small error from the epoch to a "
               "later time. The normal equations collect all measurements into one system. And the covariance, P, "
               "says how well you know the state, if your models are right.")
        with self.S(txt, cite="Vallado §10.4.1, Eq. (10-16); §10.3, pp. 756–757, Eq. (10-14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · describe a deputy's motion in the RIC frame", font_size=TX),
            Text("2 · target a two-burn rendezvous", font_size=TX),
            Text("3 · run a Monte Carlo of burn errors, and size it", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, describe the motion of a nearby spacecraft in the RIC "
               "frame. Second, target a rendezvous with two burns. Third, run a Monte Carlo of burn errors, and "
               "size it.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The RIC frame", "The CW equations", "Two-burn targeting", "Burn errors and Monte Carlo",
                        "How many runs?", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: reference arc and a nearby arc that drifts away
        m = mid(0)
        c = m + np.array([0.0, -2.6, 0])
        ref = polyline(arc_pts(c, 3.0, 125, 55), WHITE, 5)
        dev = polyline([c + (3.0 + 0.5 * (125 - a) / 70) * dirv(a) for a in np.linspace(125, 55, 60)], BURN, 5)
        out.append(VGroup(ref, dev, cap(0, MathTex(r"\delta\mathbf x(t) = \Phi\,\delta\mathbf x_0", font_size=MS))))
        # 2: the normal equations, a 6 x 6 grid
        m = mid(1)
        g = VGroup(*[ok(Square(side_length=0.22, stroke_color=BURN, stroke_width=4)
                        .move_to(m + np.array([(i - 2.5) * 0.24, (j - 2.5) * 0.24 - 0.2, 0])))
                     for i in range(6) for j in range(6)])
        out.append(VGroup(g, cap(1, MathTex(r"\Lambda = \sum H^T W H", font_size=MS))))
        # 3: the covariance as an ellipse
        m = mid(2)
        el = ok(Ellipse(width=2.6, height=1.0, color=LIN, stroke_width=5).rotate(20 * D2R).move_to(m + 0.2 * DOWN))
        out.append(VGroup(el, dot(m + 0.2 * DOWN, WHITE, 0.08), cap(2, MathTex(r"P_0 = \Lambda^{-1}", font_size=MS))))
        return out

    # ==================================================================
    # 1 · The RIC frame
    # ==================================================================
    def ric_pic(self, a, ce, ro):
        """Chief on its orbit at angle a (deg), RIC axes (R, I; C out of the page) and the deputy behind."""
        pc = ce + ro * dirv(a)
        g = VGroup()
        g.add(ok(arrow2(pc, pc + 1.0 * dirv(a), RAD, 6, 0.2)))
        g.add(ok(arrow2(pc, pc + 1.0 * dirv(a + 90), INT, 6, 0.2)))
        g.add(out_of_page(pc, CRS, 0.24))
        g.add(dot(pc, WHITE, 0.1))
        g.add(Text("R", font_size=TX, color=RAD).move_to(pc + 1.3 * dirv(a)))
        g.add(Text("I", font_size=TX, color=INT).move_to(pc + 1.3 * dirv(a + 90)))
        g.add(Text("C", font_size=TX, color=CRS).move_to(pc + 0.55 * dirv(a - 60)))
        g.add(dot(ce + (ro - 0.1) * dirv(a - 20), DEP, 0.11))
        return g

    def ch_frame(self):
        hd = self.heading("1 · The RIC frame")
        ce = np.array([-3.3, -1.15, 0])
        ro = 2.35
        earth = earth_disc(ce, 1.0)
        orbit = polyline(arc_pts(ce, ro, 15, 165), GREY_B, 5)
        self.req(in_box(arc_pts(ce, ro, 15, 165), LBOX), 1)
        tr = ValueTracker(55.0)
        pic = always_redraw(lambda: self.ric_pic(tr.get_value(), ce, ro))
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.7, 2.4, 0])
        info = VGroup(Text("chief: the target", font_size=TX, color=WHITE),
                      Text("deputy: the chaser", font_size=TX, color=DEP)).arrange(DOWN, buff=0.3)
        self.fitw(info, RW - 0.4)
        info.move_to([RX, 1.7, 0])
        txt = ("Rendezvous happens close to a target, the chief. You describe the chaser, the deputy, relative to "
               "it, in a frame that turns with the chief's orbit.")
        with self.S(txt, cite="lesson m08 L5; Vallado §6.8, pp. 388–389") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), Create(orbit), FadeIn(pic), FadeIn(sk), FadeIn(info[0])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(info[1]), run_time=0.6)
            self.play(tr.animate.set_value(95.0), run_time=2.5, rate_func=smooth)

        axes = VGroup(Text("R: radial, away from Earth", font_size=TS, color=RAD),
                      Text("C: cross-track, along h", font_size=TS, color=CRS),
                      Text("I: in-track, completes the set", font_size=TS, color=INT),
                      Text("(circular chief: along v)", font_size=TS, color=INT)).arrange(DOWN, buff=0.3,
                                                                                       aligned_edge=LEFT)
        self.fitw(axes, RW - 0.1)
        axes.move_to([RX, -0.8, 0])
        self.req(axes.get_top()[1] < info.get_bottom()[1] - 0.2, 2)
        txt = ("This module calls it RIC. R points radially, away from the Earth. C points along the chief's angular "
               "momentum, across the track. And I completes the set. For a circular chief, it points along the "
               "velocity.")
        with self.S(txt, cite="lesson m08 L5; Vallado §6.8, p. 389, Fig. 6-25") as t:
            T = self.sent_times(t, txt)
            for k, j in ((1, 0), (2, 1), (3, 2)):
                self.at(t, T[k][0])
                self.play(FadeIn(axes[j], shift=0.2 * RIGHT), run_time=0.7)
            self.at(t, T[4][0])
            self.play(FadeIn(axes[3]), run_time=0.7)

        # the trap: other axes
        o1, o2 = np.array([-3.6, -0.2, 0]), np.array([2.4, -0.2, 0])
        t1 = VGroup(ok(arrow2(o1, o1 + 1.6 * UP, RAD, 7, 0.24)), ok(arrow2(o1, o1 + 1.6 * RIGHT, INT, 7, 0.24)),
                    into_page(o1, CRS, 0.26),
                    Text("R", font_size=TX, color=RAD).next_to(o1 + 1.6 * UP, LEFT, buff=0.15),
                    Text("I, travel", font_size=TX, color=INT).next_to(o1 + 1.6 * RIGHT, DOWN, buff=0.2),
                    Text("C", font_size=TX, color=CRS).next_to(o1 + 0.26 * (DOWN + LEFT) / np.sqrt(2), DL, buff=0.1))
        t2 = VGroup(ok(arrow2(o2, o2 + 1.6 * DOWN, WHITE, 7, 0.24)), ok(arrow2(o2, o2 + 1.6 * RIGHT, WHITE, 7, 0.24)),
                    out_of_page(o2, WHITE, 0.26),
                    Text("+Z, to Earth", font_size=TX, color=WHITE).next_to(o2 + 1.6 * DOWN, RIGHT, buff=0.2),
                    Text("+X, travel", font_size=TX, color=WHITE).next_to(o2 + 1.6 * RIGHT, UP, buff=0.2),
                    Text("+Y", font_size=TX, color=WHITE).next_to(o2 + 0.26 * LEFT, LEFT, buff=0.15))
        l1 = Text("this course: RIC", font_size=TX, color=WHITE).move_to([o1[0] + 0.5, 2.3, 0])
        l2 = Text("Shuttle LVLH, 1978", font_size=TX, color=WHITE).move_to([o2[0] + 0.9, 2.3, 0])
        cwn = Text("Clohessy-Wiltshire: other axes again", font_size=TS, color=GREY_B).move_to([0, -2.4, 0])
        warn = Text("state your axes", font_size=TX, color=BURN).move_to([0, -2.4, 0])
        self.req(t2.get_right()[0] < CX1 and t2.get_bottom()[1] > -2.0 and t1.get_left()[0] > CX0, 3)
        txt = ("Here is the trap. The Shuttle's frame put plus Z toward the Earth, and plus X along the direction "
               "of travel. Clohessy and Wiltshire used yet other axes, and several signs change. So always state "
               "your axes.")
        with self.S(txt, cite="Hall, NASA TM-78668, p. 12; Vallado §6.8, p. 389 (footnote)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(t1), FadeIn(l1)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(t2), FadeIn(l2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cwn), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeOut(cwn), FadeIn(warn), run_time=0.8)

        # velocity seen in the turning frame
        eqs = VGroup(MathTex(r"\boldsymbol\rho = \mathbf r_d - \mathbf r_c", font_size=MT),
                     MathTex(r"\boldsymbol\omega = \frac{\mathbf h_c}{r_c^2}", font_size=MT),
                     MathTex(r"\dot{\boldsymbol\rho}\big|_{RIC} = \dot{\boldsymbol\rho}\big|_{N}", r"-\ \boldsymbol\omega"
                             r"\times\boldsymbol\rho", font_size=MT)).arrange(DOWN, buff=0.5)
        eqs[2][1].set_color(BURN)
        eqs.move_to([0, 0.1, 0])
        txt = ("Now the velocity. The frame turns with omega, the chief's h over r squared. So the velocity you see "
               "in RIC is the inertial difference, minus omega cross rho.")
        with self.S(txt, cite="lesson m08 L5; Vallado §1.3.2, p. 24, Eq. (1-18); §3.4.2, p. 167, Eq. (3-25)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eqs[0])], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Write(eqs[2]), run_time=1.5)

        # example: one orbit, 1 km apart (sketch, separation enlarged)
        cE = np.array([-3.4, -2.2, 0])
        ro2 = 3.6
        earth2 = earth_disc(cE, 0.8)
        orb2 = polyline(arc_pts(cE, ro2, 40, 140), GREY_B, 5)
        pcs, pds = cE + ro2 * dirv(75), cE + ro2 * dirv(100)
        vcs = ok(arrow2(pcs, pcs + 1.3 * dirv(165), WHITE, 6, 0.2))
        vds = ok(arrow2(pds, pds + 1.3 * dirv(190), DEP, 6, 0.2))
        lc = Text("chief", font_size=TS, color=WHITE).next_to(pcs, UR, buff=0.25)
        ld = Text("deputy", font_size=TS, color=DEP).next_to(pds, UL, buff=0.15)
        sk2 = Text("sketch, 1 km enlarged", font_size=TS, color=GREY_B).move_to([-3.4, 2.4, 0])
        pic = VGroup(earth2, orb2, dot(pcs, WHITE, 0.11), dot(pds, DEP, 0.11), vcs, vds, lc, ld, sk2)
        self.req(in_box(arc_pts(cE, ro2, 40, 140), LBOX) and vds.get_left()[0] > CX0, 4)
        q = VGroup(Text("one circular orbit,", font_size=TX, color=WHITE),
                   Text("1 km apart:", font_size=TX, color=WHITE),
                   Text("how fast, seen", font_size=TX, color=BURN),
                   Text("from the chief?", font_size=TX, color=BURN)).arrange(DOWN, buff=0.3)
        self.fitw(q, RW - 0.4)
        q.move_to([RX, 1.55, 0])
        with self.S("Two satellites share one circular orbit, one kilometer apart. Seen from the chief, how fast "
                    "does the deputy move?", tone="question") as t:
            self.swap([FadeIn(pic), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        res = VGroup(MathTex(rf"|\dot{{\boldsymbol\rho}}|_N| = {np.linalg.norm(E1_DN):.2f}\ \mathrm{{m/s}}",
                             font_size=MS, color=WHITE),
                     MathTex(rf"|\boldsymbol\omega\times\boldsymbol\rho| = {np.linalg.norm(E1_WR):.2f}\ \mathrm{{m/s}}",
                             font_size=MS, color=BURN),
                     MathTex(r"\dot{\boldsymbol\rho}\big|_{RIC} = 0", font_size=MT, color=LIN)).arrange(DOWN, buff=0.4)
        self.fitw(res, RW - 0.4)
        res.move_to([RX, -1.45, 0])
        self.req(res.get_top()[1] < q.get_bottom()[1] - 0.15, 5)
        txt = ("Let's compute it. The inertial velocities differ by one point one three meters per second. Omega "
               "cross rho is just as large. Subtract it, and you get zero. The deputy simply sits there.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(res[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(res[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(res[2], scale=1.2), run_time=0.8)

        bug = VGroup(Text("forget ω × ρ:", font_size=TX, color=BAD),
                     Text("off by about 1 m/s at 1 km", font_size=TX, color=BAD)).arrange(DOWN, buff=0.3)
        self.fitw(bug, RW - 0.4)
        bug.move_to([RX, 1.2, 0])
        txt = ("Forget omega cross rho, and you are off by about one meter per second, at one kilometer. The lesson "
               "calls this the most common bug.")
        with self.S(txt, cite="lesson m08 L5", tone="key") as t:
            self.swap([FadeIn(bug)], keep=[hd, pic, res], rt=0.8)
            self.play(Circumscribe(res[1], color=BURN, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 2 · The CW equations
    # ==================================================================
    def ch_cw(self):
        hd = self.heading("2 · The CW equations")
        ce = np.array([-3.4, -2.9, 0])
        ro = 4.3
        orbit = polyline(arc_pts(ce, ro, 52, 128), WHITE, 6)
        self.req(in_box(arc_pts(ce, ro, 52, 128), LBOX), 6)
        pc = ce + ro * dirv(90)
        chief = dot(pc, WHITE, 0.12)
        dep = dot(pc + np.array([-0.35, -0.25, 0]), DEP, 0.11)
        zone = ok(DashedVMobject(Circle(radius=0.75, color=GREY_B, stroke_width=4).move_to(pc), num_dashes=18))
        lorb = Text("circular chief orbit", font_size=TS, color=WHITE).move_to([-3.4, -0.4, 0])
        lz = Text("a few km", font_size=TS, color=GREY_B).next_to(zone, RIGHT, buff=0.3).shift(0.5 * UP)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.7, 2.4, 0])
        cond = VGroup(Text("linearise about it,", font_size=TX, color=WHITE),
                      MathTex(r"n = \sqrt{\mu / a^3}", font_size=MS, color=WHITE),
                      Text("within a few km", font_size=TX, color=GREY_B),
                      Text("no other forces", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(cond, RW - 0.4)
        cond.move_to([RX, 0.2, 0])
        self.req(lz.get_right()[0] < -0.2, 7)
        txt = ("Now the motion. Linearize the deputy's two body motion about a circular chief orbit, with mean "
               "motion n. This holds while the two stay within a few kilometers, with no other forces.")
        with self.S(txt, cite="lesson m08 L5; Vallado §6.8, pp. 388, 393; p. 411") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(orbit), FadeIn(chief), FadeIn(lorb), FadeIn(sk), FadeIn(cond[0]),
                       FadeIn(cond[1])], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dep), Create(zone), FadeIn(lz), FadeIn(cond[2]), FadeIn(cond[3]), run_time=1.0)

        e1 = MathTex(r"\ddot x - 3n^2x", r"- 2n\dot y", r"= 0", font_size=MT)
        e2 = MathTex(r"\ddot y", r"+ 2n\dot x", r"= 0", font_size=MT)
        e3 = MathTex(r"\ddot z + n^2 z = 0", font_size=MT, color=CRS)
        eqs = VGroup(e1, e2, e3).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to([-1.6, 0.6, 0])
        e1[1].set_color(BURN)
        e2[1].set_color(BURN)
        lcor = Text("Coriolis terms", font_size=TX, color=BURN).move_to([3.9, 2.2, 0])
        br = ok(Brace(VGroup(e1, e2), RIGHT, color=GREY_B))
        lin = Text("in-plane: coupled", font_size=TS, color=GREY_B).next_to(br, RIGHT, buff=0.25)
        lz3 = Text("cross-track: its own oscillator", font_size=TS, color=CRS).move_to([0.2, -1.9, 0])
        names = Text("x = R,  y = I,  z = C", font_size=TS, color=GREY_B).move_to([0, -2.65, 0])
        self.req(lcor.get_left()[0] > eqs.get_right()[0] + 0.2 and lin.get_right()[0] < CX1 and lcor.get_bottom()[1] > lin.get_top()[1], 8)
        self.req(lz3.get_top()[1] < e3.get_bottom()[1] - 0.1, 9)
        txt = ("You get the CW equations, also called Hill's equations. The yellow terms are Coriolis terms. Cross "
               "track motion is a separate oscillator. The in plane motion is coupled.")
        with self.S(txt, cite="Vallado §6.8, p. 393, Eq. (6-61); §6.8.1; lesson m08 L5") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(eqs), FadeIn(names)], keep=[hd], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(lcor), Indicate(VGroup(e1[1], e2[1]), color=BURN, scale_factor=1.1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(lz3), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(br), FadeIn(lin), run_time=0.8)

        top = VGroup(MathTex(r"\mathbf x(t) = \Phi(t)\,\mathbf x_0,", font_size=MT),
                     MathTex(r"\Phi(t) = e^{At}", font_size=MT)).arrange(RIGHT, buff=0.5).move_to([0, 2.1, 0])
        cs = 0.42
        g0 = np.array([-2.6, 0.9, 0])
        grid = VGroup(*[ok(Square(side_length=cs - 0.04, stroke_color=GREY_B, stroke_width=4)
                           .move_to(g0 + np.array([j * cs, -i * cs, 0]))) for i in range(6) for j in range(6)])
        row = ok(SurroundingRectangle(VGroup(*grid[:6]), color=BURN, stroke_width=6, buff=0.06))
        lrow = Text("radial row: D7", font_size=TX, color=BURN).next_to(row, RIGHT, buff=0.35)
        sc = Text("closed form: sin nt, cos nt", font_size=TX, color=WHITE).next_to(grid, RIGHT, buff=0.5).shift(0.4 * DOWN)
        self.req(lrow.get_right()[0] < CX1 and grid.get_bottom()[1] > CY0 + 0.2, 10)
        txt = ("The equations are linear, and they do not change with time. So one matrix, Phi of t, carries the "
               "state forward, written with sine and cosine of n t. Its radial row is your derivation, D seven.")
        with self.S(txt, cite="lesson m08 L5; Vallado §6.8.1, pp. 396–397 (Algorithm 48)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(top)], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(s) for s in grid], lag_ratio=0.02), FadeIn(sc), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(row), FadeIn(lrow), run_time=1.0)

        # prediction: a deputy 1 km below on a circular orbit
        o = np.array([-3.0, 0.9, 0])
        sx, sy = 1.6e-3, 2.2e-3                      # scene units per metre (radial, in-track): not to scale
        ax = self.ric_axes(o, -3.3, 9.3, -2.2, 1.5, ticks_y=[(-1000 * sx, r"-1\ \mathrm{km}")])
        pts = self.to_ric(L_PATH[:, :2], o, sx, sy)
        self.req(in_box(pts, CBOX), 11)
        nts = Text("axes not to scale", font_size=TS, color=GREY_B).move_to([4.2, -2.7, 0])
        d, trail, anims = self.mover(pts)
        q = VGroup(Text("1 km below, circular:", font_size=TX, color=WHITE),
                   Text("ahead, or behind?", font_size=TX, color=BURN)).arrange(DOWN, buff=0.3).move_to([3.8, 2.0, 0])
        self.req(q.get_right()[0] < CX1 and q.get_bottom()[1] > o[1] + 0.3, 12)
        with self.S("Here is a question for you. A deputy flies on a circular orbit, one kilometer below. Does it "
                    "fall behind, or move ahead?", tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(d), FadeIn(nts), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        ahead = Text("ahead: shorter period", font_size=TX, color=DEP).move_to([3.8, -1.7, 0])
        txt = ("It moves ahead. The lower orbit has the shorter period, so the deputy gains on the chief.")
        with self.S(txt, cite="Vallado §6.8.2, pp. 401, 407; Hall, NASA TM-78668, p. 41") as t:
            self.add(trail)
            self.play(*anims, run_time=min(4.0, t.remaining - 1.2))
            self.play(FadeIn(ahead), run_time=0.8)

        # the closed loop (2 : 1)
        o2 = np.array([-1.6, -0.3, 0])
        s = 2.4e-3                                   # equal scales
        ax2 = self.ric_axes(o2, -3.2, 3.2, -1.9, 1.9,
                            chief_lab=False)
        ax2.add(Text("chief", font_size=TS, color=WHITE).next_to(o2, DR, buff=0.12))
        pts2 = self.to_ric(F_PATH[:, :2], o2, s, s)
        self.req(in_box(pts2, (CX0, 2.0, CY0, CY1)), 13)
        d2, trail2, anims2 = self.mover(pts2)
        lab = VGroup(Text("closed loop", font_size=TX, color=DEP),
                     Text("around the chief", font_size=TX, color=DEP),
                     Text("±1 km in-track", font_size=TS, color=WHITE),
                     Text("±0.5 km radial", font_size=TS, color=WHITE),
                     Text("equal scales", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(lab, 4.6)
        lab.move_to([4.35, 0.2, 0])
        self.req(lab.get_left()[0] > o2[0] + 3.3 and lab.get_right()[0] < CX1, 14)
        txt = ("Give it a different start, and the deputy loops around the chief instead. This closed path is an "
               "ellipse, twice as long in track as it is tall.")
        with self.S(txt, cite="Vallado §6.8.2, p. 400, Eq. (6-64); p. 405") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax2), FadeIn(d2), FadeIn(lab[0]), FadeIn(lab[1])], keep=[hd], rt=1.0)
            self.add(trail2)
            self.play(*anims2, run_time=3.5)
            self.at(t, T[1][0])
            self.play(FadeIn(lab[2]), FadeIn(lab[3]), FadeIn(lab[4]), run_time=0.8)

        # the secular drift
        o3 = np.array([5.5, -1.5, 0])
        sx3, sy3 = 1.55e-3, 0.78e-3
        ax3 = self.ric_axes(o3, -11.8, 0.8, -0.1, 3.0, chief_lab=False)
        ax3.add(Text("chief", font_size=TS, color=WHITE).next_to(o3 + 0.2 * DOWN, DL, buff=0.1))
        pts3 = self.to_ric(D_PATH[:, :2], o3, sx3, sy3)
        self.req(in_box(pts3, CBOX), 15)
        d3, trail3, anims3 = self.mover(pts3)
        drift = VGroup(Text("drifts away:", font_size=TX, color=DEP),
                       Text("secular drift", font_size=TX, color=DEP)).arrange(DOWN, buff=0.25).move_to([-3.6, -2.4, 0])
        fix = VGroup(Text("one condition on", font_size=TX, color=BURN),
                     MathTex(r"\dot y_0\ \text{removes it:}\ \ \text{D8}", font_size=MS, color=BURN)
                     ).arrange(DOWN, buff=0.25).move_to([2.2, -2.45, 0])
        nts3 = Text("axes not to scale", font_size=TS, color=GREY_B).move_to([-4.6, 2.45, 0])
        self.req(fix.get_bottom()[1] > CY0 and drift.get_right()[0] < fix.get_left()[0] - 0.2, 16)
        self.req(min(p[1] for p in pts3) > -1.4 and fix.get_top()[1] < o3[1] - 0.2, 17)
        txt = ("In general, the in track position also has a term that grows with time. That is the secular drift. "
               "One condition on the initial in track rate removes it. That condition is your derivation, D eight.")
        with self.S(txt, cite="Vallado §6.8.1, p. 396; §6.8.2, p. 407; lesson m08 L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax3), FadeIn(d3), FadeIn(nts3)], keep=[hd], rt=1.0)
            self.add(trail3)
            self.play(*anims3, run_time=3.0)
            self.play(FadeIn(drift), run_time=0.6)
            self.at(t, T[2][0])
            self.play(FadeIn(fix), run_time=0.8)
        with self.S("Without that one condition, the deputy drifts away.", cite="lesson m08 L5; Vallado §6.8.2, "
                    "p. 407", tone="key") as t:
            self.play(Circumscribe(fix, color=BURN, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 3 · Two-burn targeting
    # ==================================================================
    def transfer_pic(self, o, s, burns=True):
        pts = self.to_ric(T_PATH[:, :2], o, s, s)
        start = self.to_ric([T_X0[:2]], o, s, s)[0]
        goal = self.to_ric([T_RF[:2]], o, s, s)[0]
        k = 0.9                                      # scene units per m/s for the burn arrows
        b1 = ok(arrow2(start, start + k * np.array([T_DV1[1], T_DV1[0], 0]), BURN, 8, 0.26))
        b2 = ok(arrow2(goal, goal + k * np.array([T_DV2[1], T_DV2[0], 0]), BURN, 8, 0.26))
        return pts, start, goal, b1, b2

    def ch_target(self):
        hd = self.heading("3 · Two-burn targeting")
        o = np.array([4.2, 1.2, 0])
        s = 3.0e-3
        ax = self.ric_axes(o, -10.6, 2.0, -1.0, 1.3, chief_lab=False)
        ax.add(Text("chief", font_size=TS, color=WHITE).next_to(o, UR, buff=0.12))
        pts, start, goal, b1, b2 = self.transfer_pic(o, s)
        self.req(in_box(pts, CBOX), 18)
        ps = dot(start, DEP, 0.13)
        pg = ok(Circle(radius=0.16, color=LIN, stroke_width=6).move_to(goal))
        lg = Text("goal: 200 m behind", font_size=TS, color=LIN).move_to([0, 1.85, 0]).align_to([o[0] - 0.3, 0, 0], RIGHT)
        ls = Text("start: 3 km behind, at rest", font_size=TS, color=DEP).move_to([0, 1.85, 0]).align_to([CX0 + 0.2, 0, 0], LEFT)
        tf = Text("flight time: 32 min", font_size=TS, color=WHITE).move_to([-3.2, -1.4, 0])
        self.req(lg.get_right()[0] < o[0] - 0.1 and ls.get_right()[0] < lg.get_left()[0] - 0.2, 19)
        txt = ("Now a rendezvous. The deputy waits three kilometers behind the chief. You want it two hundred meters "
               "behind, thirty two minutes later.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(ps), FadeIn(ls)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(pg), FadeIn(lg), FadeIn(tf), run_time=0.8)

        eqs = VGroup(MathTex(r"\Phi = \begin{bmatrix}\Phi_{rr} & \Phi_{rv}\\ \Phi_{vr} & \Phi_{vv}\end{bmatrix}",
                             font_size=MT),
                     MathTex(r"\mathbf r_f = \Phi_{rr}\,\mathbf r_0 + ", r"\Phi_{rv}\,\mathbf v_0^+", font_size=MT),
                     MathTex(r"\Delta\mathbf v_1 = \mathbf v_0^+ - \mathbf v_0", font_size=MT, color=BURN),
                     Text("burn 2 cancels the arrival velocity", font_size=TX, color=BURN)).arrange(DOWN, buff=0.4)
        eqs[1][1].set_color(DEP)
        self.fitw(eqs, CX1 - CX0 - 0.6)
        eqs.move_to([0, 0.0, 0])
        txt = ("Split Phi into three by three blocks. The final position is Phi r r times the start position, plus "
               "Phi r v times the new start velocity. Solve that for the velocity. The first burn is the change to it, "
               "and the second burn cancels the velocity on arrival.")
        with self.S(txt, cite="lesson m08 L5; Vallado §6.8.2, pp. 408–410, Eq. (6-66)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eqs[0])], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(Write(eqs[1]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(eqs[1][1], color=DEP, scale_factor=1.1), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(eqs[2]), run_time=0.8)
            self.play(FadeIn(eqs[3]), run_time=0.8)

        d, trail, anims = self.mover(pts)
        ax_ = self.ric_axes(o, -10.6, 2.0, -1.0, 1.3, chief_lab=False)
        ax_.add(Text("chief", font_size=TS, color=WHITE).next_to(o, UR, buff=0.12))
        pg_ = ok(Circle(radius=0.16, color=LIN, stroke_width=6).move_to(goal))
        n1 = np.linalg.norm(T_DV1)
        res = VGroup(MathTex(rf"\Delta v_1 = {n1:.2f}", font_size=MS, color=BURN),
                     MathTex(rf"\Delta v_2 = {np.linalg.norm(T_DV2):.2f}", font_size=MS, color=BURN),
                     MathTex(rf"\text{{total}}\ {n1 + np.linalg.norm(T_DV2):.2f}\ \mathrm{{m/s}}", font_size=MS,
                             color=WHITE)).arrange(RIGHT, buff=0.6).move_to([0, -2.55, 0])
        self.fitw(res, CX1 - CX0 - 0.4)
        lb1 = Text("burn 1", font_size=TS, color=BURN).next_to(b1.get_end(), LEFT, buff=0.2)
        lb2 = Text("burn 2", font_size=TS, color=BURN).next_to(b2.get_end(), RIGHT, buff=0.3).shift(0.3 * DOWN)
        self.req(lb1.get_left()[0] > CX0 and lb2.get_right()[0] < CX1 and res.get_top()[1] < min(p[1] for p in pts) - 0.6, 20)
        txt = ("Let's compute it. The first burn is one point four one meters per second, mostly downward. On "
               "arrival, a second burn of the same size stops the deputy. In total, two point eight two meters per "
               "second.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax_), FadeIn(d), FadeIn(pg_)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(b1), FadeIn(lb1), FadeIn(res[0]), run_time=1.0)
            self.add(trail)
            self.play(*anims, run_time=2.5)
            self.at(t, T[2][0])
            self.play(GrowArrow(b2), FadeIn(lb2), FadeIn(res[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(res[2]), run_time=0.8)

        # quick check: more time?
        x0, x1, y0, y1 = -4.6, 1.4, -1.8, 1.9

        def P(f, c):
            return np.array([x0 + (x1 - x0) * f / 0.9, y0 + (y1 - y0) * c / 6.0, 0])
        fr = VGroup(ok(arrow2([x0, y0, 0], [x1 + 0.4, y0, 0], GREY_B, 5, 0.2)),
                    ok(arrow2([x0, y0, 0], [x0, y1 + 0.4, 0], GREY_B, 5, 0.2)))
        for f, tx in ((0.25, "0.25"), (0.5, "0.5"), (0.75, "0.75")):
            fr.add(ok(Line(P(f, 0) + 0.1 * DOWN, P(f, 0) + 0.1 * UP, color=GREY_B, stroke_width=4)),
                   MathTex(tx, font_size=MS, color=GREY_B).move_to(P(f, 0) + 0.45 * DOWN))
        for c, tx in ((2, "2"), (4, "4"), (6, "6")):
            fr.add(ok(Line(P(0, c) + 0.1 * LEFT, P(0, c) + 0.1 * RIGHT, color=GREY_B, stroke_width=4)),
                   MathTex(tx, font_size=MS, color=GREY_B).next_to(P(0, c) + 0.12 * LEFT, LEFT, buff=0.1))
        fr.add(MathTex("0", font_size=MS, color=GREY_B).next_to(P(0, 0), DL, buff=0.1))
        fr.add(Text("flight time (orbits)", font_size=TS, color=GREY_B).move_to([-1.6, -2.9, 0]))
        fr.add(Text("total Δv (m/s)", font_size=TS, color=GREY_B).next_to([x0, y1 + 0.4, 0], RIGHT, buff=0.2))
        here = dot(P(0.35, 2.0 * n1), BURN, 0.12)
        q = VGroup(Text("more flight time:", font_size=TX, color=WHITE),
                   Text("more fuel, or less?", font_size=TX, color=BURN)).arrange(DOWN, buff=0.3)
        q.move_to([4.2, 1.0, 0])
        self.req(q.get_left()[0] > x1 + 0.6, 21)
        with self.S("Time for a quick check. Give the transfer more time. Do you need more fuel, or less?",
                    tone="question") as t:
            self.swap([FadeIn(fr), FadeIn(here), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        curve = polyline([P(f, c) for f, c in zip(COST_F, COST)], DEP, 6)
        two3 = dot(P(2 / 3, COST_23), LIN, 0.12)
        a = VGroup(Text("here: less", font_size=TX, color=LIN),
                   MathTex(rf"\tfrac{{2}}{{3}}\ \text{{orbit:}}\ {COST_23:.2f}\ \mathrm{{m/s}}", font_size=MS, color=LIN),
                   Text("singular flight times:", font_size=TX, color=BAD),
                   Text("one full orbit is one", font_size=TX, color=BAD)).arrange(DOWN, buff=0.3)
        self.fitw(a, 4.6)
        a.move_to([4.2, 0.0, 0])
        txt = ("Less, in this example. With two thirds of an orbit, you need under one meter per second in total. Watch out, "
               "though. For some flight times, the r v block of Phi is singular, and one full orbit is such a time. "
               "Avoid those times.")
        with self.S(txt, cite="lesson m08 L5") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(curve), FadeIn(a[0])], keep=[hd, fr, here], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(two3), FadeIn(a[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(a[2]), FadeIn(a[3]), run_time=0.8)
        with self.S("So targeting is one linear solve, as long as the flight time stays away from those singular "
                    "points.", cite="lesson m08 L5", tone="key") as t:
            self.play(Circumscribe(VGroup(a[2], a[3]), color=BAD, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 4 · Burn errors and Monte Carlo
    # ==================================================================
    def ch_errors(self):
        hd = self.heading("4 · Burn errors and Monte Carlo")
        o = np.array([-5.0, -2.0, 0])
        cmd_end = o + 3.6 * dirv(28)
        act_end = o + 4.1 * dirv(42)
        cmd = dashed(o, cmd_end, WHITE, 6)
        act = ok(arrow2(o, act_end, BURN, 8, 0.28))
        lcmd = Text("commanded", font_size=TS, color=WHITE).move_to(o + 3.0 * dirv(28) + 0.9 * dirv(-62))
        lact = Text("actual", font_size=TS, color=BURN).next_to(act_end, UP, buff=0.15)
        tilt = ok(Arc(radius=2.4, start_angle=28 * D2R, angle=14 * D2R, arc_center=o, color=CRS, stroke_width=5))
        sk = Text("sketch, errors enlarged", font_size=TS, color=GREY_B).move_to([-3.7, 2.45, 0])
        self.req(lcmd.get_right()[0] < -0.2 and lact.get_top()[1] < CY1, 22)
        info = VGroup(Text("never exactly", font_size=TX, color=WHITE),
                      Text("as commanded", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.25)
        info.move_to([RX, 1.9, 0])
        txt = ("No thruster gives exactly the commanded delta v. The thrust profile is never ideal.")
        with self.S(txt, cite="Vallado §8.6.4, p. 591") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(cmd), FadeIn(lcmd), FadeIn(sk), FadeIn(info)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(act), FadeIn(lact), run_time=1.0)

        model = VGroup(MathTex(r"|\Delta\mathbf v_{act}| = (1+\epsilon)\,|\Delta\mathbf v|", font_size=MS, color=BURN),
                       MathTex(r"\epsilon \sim N(0, \sigma_m)", font_size=MS, color=BURN),
                       Text("tilt a e1 + b e2, ⊥ to Δv", font_size=TS, color=CRS),
                       MathTex(r"a,\ b \sim N(0, \sigma_a)", font_size=MS, color=CRS)).arrange(DOWN, buff=0.3)
        self.fitw(model, RW - 0.3)
        model.move_to([RX, -0.6, 0])
        self.req(model.get_top()[1] < info.get_bottom()[1] - 0.15 and model.get_bottom()[1] > CY0, 23)
        txt = ("This lesson models two independent errors. The size is off by a small fraction. And the direction "
               "tilts by a small angle, perpendicular to the burn.")
        with self.S(txt, cite="lesson m08 L5") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(model[0]), FadeIn(model[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(tilt), FadeIn(model[2]), FadeIn(model[3]), run_time=1.0)

        # the sampled burn errors (in the orbit plane: along the burn, across it)
        c = np.array([-3.2, -0.2, 0])
        k = 0.28 / 0.01                              # scene units per (m/s): 0.28 per cm/s
        pts = [c + k * np.array([u, v, 0]) for u, v in zip(_along, _across)]
        self.req(in_box(pts, LBOX), 24)
        cl = cloud(pts, SMP, 0.03)
        axc = VGroup(ok(arrow2(c + 3.1 * LEFT, c + 3.1 * RIGHT, GREY_B, 5, 0.2)),
                     ok(arrow2(c + 1.8 * DOWN, c + 2.4 * UP, GREY_B, 5, 0.2)))
        la = Text("horizontal: along the burn", font_size=TS, color=GREY_B).move_to([c[0], -2.85, 0])
        lx = Text("across", font_size=TS, color=GREY_B).next_to(c + 2.4 * UP, RIGHT, buff=0.15)
        _b0 = np.array([CX0 + 0.3, -2.2, 0])
        tick = VGroup(ok(Line(_b0, _b0 + k * 0.05 * RIGHT, color=GREY_B, stroke_width=6)),
                      MathTex(r"5\ \mathrm{cm/s}", font_size=MS, color=GREY_B).next_to(_b0 + k * 0.05 * RIGHT, RIGHT, buff=0.2))
        self.req(max(p[1] for p in pts) < 2.0 and min(p[1] for p in pts) > -1.9 and tick.get_right()[0] < c[0] - 0.15, 34)
        txt2 = VGroup(Text("2 % size, 0.5° tilt", font_size=TX, color=WHITE),
                      Text("2000 runs, seed 7", font_size=TX, color=WHITE),
                      Text("size: stretches along", font_size=TS, color=BURN),
                      Text("tilt: spreads sideways", font_size=TS, color=CRS)).arrange(DOWN, buff=0.3)
        self.fitw(txt2, RW - 0.4)
        txt2.move_to([RX + 0.3, 0.2, 0])
        self.req(la.get_left()[0] > CX0 and lx.get_right()[0] < -0.2, 25)
        txt = ("Let's sample it. Two percent in size and half a degree in pointing, two thousand times, with a fixed "
               "seed. The size errors stretch the cloud along the burn. The pointing errors spread it sideways.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axc), FadeIn(la), FadeIn(lx), FadeIn(txt2[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(cl), FadeIn(tick), FadeIn(txt2[1]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(txt2[2]), run_time=0.7)
            self.at(t, T[3][0])
            self.play(FadeIn(txt2[3]), run_time=0.7)

        run = VGroup(Text("each dot: one possible burn", font_size=TS, color=WHITE),
                     Text("fly each one, then count", font_size=TS, color=BURN)).arrange(DOWN, buff=0.25)
        self.fitw(run, RW - 0.2)
        run.move_to([RX, -2.3, 0])
        self.req(run.get_top()[1] < txt2.get_bottom()[1] - 0.1 and run.get_bottom()[1] > CY0, 33)
        txt = ("In plain words, each dot is one possible burn. A Monte Carlo flies the transfer once with each of "
               "them, and then computes statistics.")
        with self.S(txt, cite="lesson m08 L5", tone="plain") as t:
            self.play(FadeIn(run[0]), run_time=0.8)
            self.play(FadeIn(run[1]), run_time=0.8)

        lin = VGroup(MathTex(r"\delta\mathbf r_f = \Phi_{rv}\,\delta\mathbf v_0", font_size=MT),
                     MathTex(r"P_{miss} = \Phi_{rv}\,P_{\Delta v}\,\Phi_{rv}^T", font_size=MT, color=LIN),
                     Text("linear covariance analysis", font_size=TX, color=LIN)).arrange(DOWN, buff=0.5)
        lin.move_to([0, 0.3, 0])
        txt = ("Because the CW model is linear, the r v block of Phi maps a velocity error at the start to a position "
               "error at arrival. The same matrix maps the covariance. That is linear covariance analysis.")
        with self.S(txt, cite="lesson m08 L5; Vallado §10.6, p. 781, Eq. (10-29); §10.8.4, p. 825") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(lin[0])], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(lin[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(lin[2]), run_time=0.8)

        # the misses at arrival
        cm = np.array([-2.3, -0.3, 0])
        sm = 0.0142                                  # scene units per metre, equal scales
        mp = [cm + sm * np.array([p[1], p[0], 0]) for p in MC_MISS]
        self.req(in_box(mp, (CX0, 2.4, -2.45, CY1)), 26)
        cl2 = cloud(mp, SMP, 0.028, 0.7)
        P2 = np.array([[P_MISS[1, 1], P_MISS[1, 0]], [P_MISS[0, 1], P_MISS[0, 0]]])   # (in-track, radial)
        e1 = polyline(ellipse_pts(P2, cm, sm, 1.0), LIN, 7)
        e3 = ok(DashedVMobject(polyline(ellipse_pts(P2, cm, sm, 3.0), LIN, 5), num_dashes=40))
        self.req(in_box(ellipse_pts(P2, cm, sm, 3.0), (CX0, 2.4, -2.45, CY1)), 27)
        axm = VGroup(ok(arrow2(cm + 4.2 * LEFT, cm + 4.3 * RIGHT, INT, 5, 0.2)),
                     ok(arrow2(cm + 2.6 * DOWN, cm + 2.6 * UP, RAD, 5, 0.2)),
                     Text("in-track", font_size=TS, color=INT).next_to(cm + 4.3 * RIGHT, UP, buff=0.3).align_to(cm + 4.3 * RIGHT, RIGHT),
                     Text("radial", font_size=TS, color=RAD).next_to(cm + 2.6 * UP, RIGHT, buff=0.15),
                     ok(Line([CX0 + 0.3, -2.7, 0], [CX0 + 0.3 + 100 * sm, -2.7, 0], color=GREY_B, stroke_width=6)),
                     MathTex(r"100\ \mathrm m", font_size=MS, color=GREY_B).next_to([CX0 + 0.3 + 100 * sm, -2.7, 0], RIGHT, buff=0.2))
        q = VGroup(Text("which way does", font_size=TX, color=BURN),
                   Text("the miss spread", font_size=TX, color=BURN),
                   Text("the most?", font_size=TX, color=BURN)).arrange(DOWN, buff=0.25)
        self.fitw(q, 3.9)
        q.move_to([4.5, 1.7, 0])
        with self.S("Before I show it. Which way does the arrival miss spread the most?", tone="question") as t:
            self.swap([FadeIn(axm), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        res = VGroup(Text("in-track 1σ", font_size=TX, color=WHITE),
                     MathTex(rf"\text{{MC}}\ {MC_SIG[1]:.0f}\ \mathrm m", font_size=MS, color=SMP),
                     MathTex(rf"\text{{linear}}\ {LIN_SIG[1]:.0f}\ \mathrm m", font_size=MS, color=LIN),
                     Text("1σ solid, 3σ dashed", font_size=TS, color=LIN)).arrange(DOWN, buff=0.3)
        self.fitw(res, 4.1)
        res.move_to([4.5, -1.2, 0])
        self.req(res.get_top()[1] < q.get_bottom()[1] - 0.15 and res.get_bottom()[1] > CY0, 28)
        txt = ("Mostly in track. Here are the two thousand misses, with the linear ellipses on top. The Monte Carlo "
               "gives seventy meters, one sigma, in track. The linear result gives seventy one. They agree within two "
               "percent.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(cl2), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(e1), Create(e3), FadeIn(res[3]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(res[0]), FadeIn(res[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(res[2]), run_time=0.8)
        txt = ("Use both. The linear result checks the Monte Carlo. And when the Monte Carlo runs a nonlinear "
               "simulation, it checks the linearization.")
        with self.S(txt, cite="lesson m08 L5", tone="key") as t:
            self.play(Circumscribe(VGroup(res[1], res[2]), color=LIN, stroke_width=5, buff=0.12), run_time=1.5)

    # ==================================================================
    # 5 · How many runs?
    # ==================================================================
    def ch_runs(self):
        hd = self.heading("5 · How many runs?")
        x0, x1 = -3.4, 4.0
        lo, hi = 60.0, 84.0

        def X(v):
            return x0 + (x1 - x0) * (v - lo) / (hi - lo)
        ys = (1.6, 0.1, -1.4)
        rows = []
        for i, (n, est, y) in enumerate(zip(SE_N, SE_EST, ys)):
            ln = ok(Line([x0, y, 0], [x1, y, 0], color=GREY_D, stroke_width=4))
            dts = VGroup(*[dot([X(v), y + 0.16 * ((j % 3) - 1), 0], SMP, 0.07) for j, v in enumerate(est)])
            lab = MathTex(rf"N = {n}", font_size=MS, color=WHITE).next_to([x0, y, 0], LEFT, buff=0.3)
            sp = MathTex(rf"\pm\,{SE_SPREAD[i]:.1f}\ \mathrm m", font_size=MS, color=BURN).next_to([x1, y, 0], RIGHT,
                                                                                               buff=0.35)
            rows.append(VGroup(ln, dts, lab, sp))
        axis = VGroup(ok(Line([x0, -2.2, 0], [x1, -2.2, 0], color=GREY_B, stroke_width=4)))
        for v in (60, 70, 80):
            axis.add(ok(Line([X(v), -2.3, 0], [X(v), -2.1, 0], color=GREY_B, stroke_width=4)),
                     MathTex(rf"{v}", font_size=MS, color=GREY_B).move_to([X(v), -2.6, 0]))
        axis.add(Text("1σ (m)", font_size=TS, color=GREY_B).next_to([x1, -2.2, 0], RIGHT, buff=0.3))
        hdr = Text("in-track 1σ, 40 seeds each", font_size=TS, color=GREY_B).move_to([0.3, 2.45, 0])
        self.req(all(r.get_left()[0] > CX0 and r.get_right()[0] < CX1 for r in rows), 29)
        self.req(axis[-1].get_right()[0] < CX1 and axis[-1].get_bottom()[1] > CY0, 30)
        txt = ("Monte Carlo results are random too. Run the same study with forty different seeds, and the sigma along "
               "the track comes out different every time.")
        with self.S(txt, cite="Hanson & Beard, NASA/TP-2010-216447, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axis), FadeIn(hdr), FadeIn(rows[0][0]), FadeIn(rows[0][2])], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in rows[0][1]], lag_ratio=0.05), run_time=2.0)
        txt = ("With a hundred runs, the estimates scatter by about four meters. Four times the runs cut the "
               "scatter in half, and four times again cut it in half again.")
        with self.S(txt, cite="Hanson & Beard, NASA/TP-2010-216447, §1, pp. 2–3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(rows[0][3]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(rows[1][0]), FadeIn(rows[1][2]), FadeIn(rows[1][1]), run_time=1.0)
            self.play(FadeIn(rows[1][3]), run_time=0.6)
            self.play(FadeIn(rows[2][0]), FadeIn(rows[2][2]), FadeIn(rows[2][1]), run_time=1.0)
            self.play(FadeIn(rows[2][3]), run_time=0.6)

        # zero failures
        q = VGroup(Text("no run fails:", font_size=TX, color=WHITE),
                   Text("is the risk then zero?", font_size=TX, color=BURN)).arrange(DOWN, buff=0.3).move_to([0, 0.6, 0])
        with self.S("Now failures. Say no run fails. Is the risk then zero?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        gx0, gx1, gy0, gy1 = -5.2, 0.6, -2.1, 1.3

        def G(nn, pr):                               # log scale, 0.001 .. 1
            return np.array([gx0 + (gx1 - gx0) * nn / 300, gy0 + (gy1 - gy0) * (np.log10(pr) + 3) / 3, 0])
        fr = VGroup(ok(arrow2(G(0, 1e-3), G(300, 1e-3) + 0.4 * RIGHT, GREY_B, 5, 0.2)),
                    ok(arrow2(G(0, 1e-3), G(0, 1) + 0.4 * UP, GREY_B, 5, 0.2)))
        for nn in (100, 200, 300):
            fr.add(ok(Line(G(nn, 1e-3) + 0.1 * DOWN, G(nn, 1e-3) + 0.1 * UP, color=GREY_B, stroke_width=4)),
                   MathTex(rf"{nn}", font_size=MS, color=GREY_B).move_to(G(nn, 1e-3) + 0.45 * DOWN))
        for pr, tx in ((1.0, "1"), (0.1, "0.1"), (0.01, "0.01"), (0.001, "0.001")):
            fr.add(ok(Line(G(0, pr) + 0.1 * LEFT, G(0, pr) + 0.1 * RIGHT, color=GREY_B, stroke_width=4)),
                   MathTex(tx, font_size=MS, color=GREY_B).next_to(G(0, pr) + 0.12 * LEFT, LEFT, buff=0.1))
        fr.add(MathTex(r"N", font_size=MS, color=GREY_B).next_to(G(300, 1e-3) + 0.4 * RIGHT, UP, buff=0.15))
        fr.add(Text("log scale", font_size=TS, color=GREY_B).move_to([-1.5, 1.1, 0]))
        eq = MathTex(r"P(\text{0 fail}) = (1-p)^N", font_size=MT, color=WHITE).move_to([-2.3, 2.2, 0])
        nn = np.arange(0, 301)
        curve = polyline([G(k_, (1 - P_FAIL) ** k_) for k_ in nn], BURN, 6)
        five = dashed(G(0, 0.05), G(300, 0.05), BAD, 4)
        l5 = Text("5 %", font_size=TS, color=BAD).move_to(G(270, 0.05) + 0.35 * UP)
        mk = dot(G(N_CLEAN, P_CLEAN), BURN, 0.12)
        side = VGroup(MathTex(r"p = 2\,\%", font_size=MS, color=BURN),
                      MathTex(rf"N = {N_CLEAN}:\ {100 * P_CLEAN:.1f}\,\%", font_size=MS, color=BURN),
                      Text("all clean, by chance", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.35)
        self.fitw(side, 4.6)
        side.move_to([4.0, 0.3, 0])
        self.req(l5.get_left()[0] > gx0 + 0.1 and eq.get_top()[1] < CY1 and side.get_left()[0] > gx1 + 0.8, 31)
        txt = ("No. If the true failure rate is p, all N runs still succeed with probability, one minus p, raised "
               "to the power N. At two percent, one hundred fifty runs all succeed about five percent of the time.")
        with self.S(txt, cite="Hanson & Beard, NASA/TP-2010-216447, App. A.4.1, p. 54, Eq. (26)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), Write(eq)], keep=[hd], rt=1.2)
            self.play(Create(curve), FadeIn(side[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(five), FadeIn(l5), FadeIn(mk), FadeIn(side[1]), FadeIn(side[2]), run_time=1.2)

        bound = VGroup(Text("clean runs: a bound,", font_size=TX, color=WHITE),
                       Text("at a stated confidence", font_size=TX, color=WHITE),
                       Text("the rule: lesson + drill", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(bound, 5.0)
        bound.move_to([4.0, 0.3, 0])
        txt = ("So clean runs only bound the failure rate, at a stated confidence. The lesson gives the rule for the "
               "number of runs, and the drill makes you use it.")
        with self.S(txt, cite="Hanson & Beard, App. A.4.1, p. 54; lesson m08 L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bound[0]), FadeIn(bound[1])], keep=[hd, fr, eq, curve, five, l5, mk], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(bound[2]), run_time=0.8)

        # the seed
        c1, c2 = np.array([-3.4, -0.2, 0]), np.array([1.6, -0.2, 0])
        ks = 0.0062
        a1 = cloud([c1 + ks * np.array([p[1], p[0], 0]) for p in MC_MISS], SMP, 0.025, 0.7)
        a2 = cloud([c2 + ks * np.array([p[1], p[0], 0]) for p in MC_MISS], SMP, 0.025, 0.7)
        s1 = Text("seed 7", font_size=TX, color=WHITE).move_to(c1 + 2.0 * UP)
        s2 = Text("seed 7, again", font_size=TX, color=WHITE).move_to(c2 + 2.0 * UP)
        eqs = MathTex(r"=", font_size=72, color=LIN).move_to((c1 + c2) / 2)
        rec = Text("fix it, record it", font_size=TX, color=BURN).move_to([-0.9, -2.4, 0])
        self.req(a2.get_right()[0] < CX1 and a1.get_left()[0] > CX0, 32)
        txt = ("And always fix and record the seed. The same seed regenerates the whole sequence, so your runs can "
               "be repeated, and reviewed.")
        with self.S(txt, cite="Hanson & Beard, §4.5, p. 29; lesson m08 L5", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(a1), FadeIn(s1), FadeIn(rec)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(a2), FadeIn(s2), FadeIn(eqs), run_time=1.0)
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
        # 1: RIC axes
        m = mid(0) + np.array([-0.6, -0.6, 0])
        g = VGroup(ok(arrow2(m, m + 1.1 * UP, RAD, 6, 0.2)), ok(arrow2(m, m + 1.4 * RIGHT, INT, 6, 0.2)),
                   into_page(m, CRS, 0.2))
        out.append(VGroup(g, cap(0, MathTex(r"-\,\boldsymbol\omega\times\boldsymbol\rho", font_size=MS))))
        # 2: the lower deputy moving ahead, and the closed loop
        m = mid(1)
        s = 0.7e-3
        g = VGroup(polyline(self.to_ric(F_PATH[:, :2], m + 0.6 * LEFT, s, s), DEP, 5), dot(m + 0.6 * LEFT, WHITE, 0.07),
                   ok(arrow2(m + np.array([0.6, -0.6, 0]), m + np.array([1.6, -0.6, 0]), DEP, 5, 0.18)))
        out.append(VGroup(g, cap(1, Text("ahead · loop · drift", font_size=TS))))
        # 3: the transfer
        m = mid(2)
        s = 0.95e-3
        o = m + np.array([1.5, 0.45, 0])
        g = VGroup(polyline(self.to_ric(T_PATH[:, :2], o, s, s), DEP, 5), dot(o, WHITE, 0.07))
        st = self.to_ric([T_X0[:2]], o, s, s)[0]
        g.add(ok(arrow2(st, st + 0.5 * np.array([T_DV1[1], T_DV1[0], 0]), BURN, 5, 0.15)))
        out.append(VGroup(g, cap(2, Text("two burns, one solve", font_size=TS))))
        # 4: misses and the linear ellipse
        m = mid(3)
        s = 0.0042
        P2 = np.array([[P_MISS[1, 1], P_MISS[1, 0]], [P_MISS[0, 1], P_MISS[0, 0]]])
        g = VGroup(cloud([m + s * np.array([p[1], p[0], 0]) for p in MC_MISS[:800]], SMP, 0.02, 0.7),
                   polyline(ellipse_pts(P2, m, s, 3.0), LIN, 5))
        out.append(VGroup(g, cap(3, Text("Monte Carlo check", font_size=TS))))
        # 5: the shrinking scatter
        m = mid(4)
        g = VGroup()
        for i, w in enumerate((2.4, 1.2, 0.6)):
            g.add(ok(Line(m + np.array([-w / 2, 0.55 - 0.55 * i, 0]), m + np.array([w / 2, 0.55 - 0.55 * i, 0]),
                          color=SMP, stroke_width=10)))
        out.append(VGroup(g, cap(4, Text("4 × runs, ½ scatter", font_size=TS))))
        return out

    def ch_recap(self, t_prev):
        hd = self.heading("Recap")
        th = self.thumbs()
        txt = ("Here are the five ideas. State your axes, and subtract omega cross rho. A deputy on a lower circular "
               "orbit moves ahead. And any deputy drifts unless one condition holds. Two burns come from one linear solve. Burn errors map "
               "linearly to a miss, and a Monte Carlo checks that map. And four times the runs only cut the "
               "scatter in half, so size your Monte Carlo.")
        with self.key_after(t_prev, txt, cite="lesson m08 L5; Vallado §6.8, pp. 389, 401, 407; Hanson & Beard, "
                                              "pp. 2–3") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(hd)], rt=0.8)
            for k, j in enumerate((1, 2, 4, 5, 6)):
                self.at(t, max(0.0, T[j][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=BURN),
                     Text("seven functions  ·  gnclab check m08.L5", font_size=TX, color=GREY_B),
                     Text("four motions in the explorer  ·  D7, D8", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the seven functions, and run the lesson check. Find the "
                    "four motions in the explorer. Then derive D seven and D eight on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
