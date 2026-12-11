"""m07.L2 - PID and loop shaping (animated lecture).

Built on the approved M01 lectures and the later ones (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the margins are root-found on the example loop, the kick and the
  windup curves are simulated, the forward-Euler pole is computed; the only numbers taken
  from a source are the NASA digital-autopilot tables (NTRS 19760023114, p. 13);
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m07.py, lesson m07 L2): the lecture does not show or say the
gain crossover of wn^2/(s(s + 2 zeta wn)) (derivation D3) and uses no loop of that form; it
does not map a pole with Tustin or with the zero-order hold to a number (derivation D4,
drills m07.discretization); it shows no zero of a PI controller (drill m07.pid), no
difference equation of the derivative filter and no coefficient of it (drill m07.pid, lesson
exercise; the simulation below integrates the filter in continuous time, so the code holds no
such coefficient either), no gain margin of a loop k/(s(s + a)(s + b)) (drill m07.margins),
no delay margin and no pre-warp formula or value (drills m07.margins, m07.discretization).
It names D3, D4, the notebook and "gnclab check m07.L2" instead.

Course conventions (lesson m07 L2): unity feedback, L = C G, S = 1/(1 + L), T = L/(1 + L),
e = r - y; PID u = kp e + ki int e + kd de/dt; filtered derivative kd s/(tau_d s + 1) with
tau_d = (kd/kp)/N; back-calculation dI/dt = ki e + kaw (u_sat - v). FBS = Astrom & Murray,
Feedback Systems, 2nd ed. (v3.1.5); FBS writes P for the plant and T_f for tau_d.
Every cited narration block is listed in L2_pid_loop_shaping.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.optimize import brentq

from gnclab.lecture_anim import (BG, GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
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
LC = YELLOW                       # loop transfer function L, highlights
SC_ = "#58c4dd"                   # sensitivity S (the course's BLUE accent)
TC = GREEN                        # complementary sensitivity T; anti-windup / good variant
CRIT = RED                        # the critical point -1, danger, the bad variant
RC = GREY_B                       # reference, axes, limits
UC = WHITE                        # signals (output y, command u)
DC = ORANGE                       # derivative term

MT = 48
MS = 44
TX = 32
TS = 30
SW = 6

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3
D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
KP, KI = 2.0, 1.0                 # example PI controller C(s) = kp + ki/s
POLES = (1.0, 2.0, 4.0)           # plant G(s) = 8/((s+1)(s+2)(s+4)), DC gain 1


def G(s):
    return 8.0 / ((s + 1) * (s + 2) * (s + 4))


def C(s, kp=KP, ki=KI):
    return kp + ki / s


def L(w, k=1.0):
    s = 1j * np.asarray(w, dtype=float)
    return k * C(s) * G(s)


def phase_deg(w, k=1.0):
    """Continuous phase of L(jw) in degrees (starts near -90 at low frequency)."""
    w = np.atleast_1d(np.asarray(w, float))
    s = 1j * w
    ph = np.angle(C(s)) + np.angle(8.0 + 0j) - sum(np.arctan(w / p) for p in POLES)
    return ph / D2R


assert abs(G(0j) - 1) < 1e-15                                               # unit DC gain


def margins(k=1.0):
    wgc = brentq(lambda w: abs(L(w, k)) - 1, 1e-3, 1e2)
    pm = 180 + phase_deg(wgc, k)[0]
    wpc = brentq(lambda w: phase_deg(w, k)[0] + 180, 1e-2, 1e2)
    gm = 1 / abs(L(wpc, k))
    return wgc, pm, wpc, gm


WGC, PM, WPC, GM = margins()
WGC2, PM2, WPC2, GM2 = margins(2.0)
_wd = np.logspace(-3, 3, 400001)
MS_ = float(np.max(1 / np.abs(1 + L(_wd))))
W_MS = float(_wd[np.argmax(1 / np.abs(1 + L(_wd)))])
SM = 1 / MS_
assert f"{WGC:.2f}" == "1.35" and f"{PM:.0f}" == "54"
assert f"{WPC:.1f}" == "3.3" and f"{GM:.1f}" == "4.3"
assert f"{MS_:.1f}" == "1.7" and 1.70 < MS_ < 1.75
assert abs(GM2 - GM / 2) < 1e-9 and abs(WPC2 - WPC) < 1e-9                  # x2 gain: GM halves, same w_pc
assert f"{GM2:.1f}" == "2.1" and f"{PM2:.0f}" == "25" and PM2 < 30         # below the reasonable range
assert 30 <= PM <= 60 and 2 <= GM <= 5 and 0.5 <= SM <= 0.8                 # FBS p. 10-17 ranges
assert GM >= 1 / (1 - SM) and PM >= 2 * np.arcsin(SM / 2) / D2R             # FBS Eq. (10.7) holds here
# Ms = 2 -> sm = 1/2 -> gm >= 2, pm >= 2 arcsin(1/4) (FBS Eq. 10.7)
PM_MS2 = 2 * np.arcsin(0.25) / D2R
assert f"{PM_MS2:.0f}" == "29" and 1 / (1 - 0.5) == 2.0
# the phase crosses -180 exactly once on the plotted range (one crossing of each kind)
_ph = phase_deg(_wd)
assert np.sum(np.diff(np.sign(_ph + 180)) != 0) == 1
assert np.sum(np.diff(np.sign(np.abs(L(_wd)) - 1)) != 0) == 1
# no open-loop poles in the right half-plane (simplified Nyquist criterion, FBS Thm 10.1):
# poles of L are 0, -1, -2, -4; closed loop stable (roots of s(s+1)(s+2)(s+4) + 8(kp s + ki))
CL_POLES = np.roots(np.polyadd(np.poly([0, -1, -2, -4]), [8 * KP, 8 * KI]))
assert np.all(CL_POLES.real < 0)
CL2 = np.roots(np.polyadd(np.poly([0, -1, -2, -4]), [16 * KP, 16 * KI]))
assert np.all(CL2.real < 0)                                                 # doubled gain: still stable

# quick check of chapter 1: where |L| = 100, |S| is about 1/100 (FBS p. 12-14)
W100 = brentq(lambda w: abs(L(w)) - 100, 1e-4, 1.0)
S100 = abs(1 / (1 + L(W100)))
assert 0.009 < W100 < 0.011 and f"{S100:.3f}" == "0.010"

# Bode window of chapter 1 (log10 omega, log10 gain)
LW0, LW1 = -2.5, 1.3
LG0, LG1 = -3.0, 3.0
_wb = np.logspace(LW0, LW1, 600)
for _f in (np.abs(L(_wb)), np.abs(1 / (1 + L(_wb))), np.abs(L(_wb) / (1 + L(_wb)))):
    assert LG0 + 0.05 < np.log10(_f).min() and np.log10(_f).max() < LG1 - 0.05   # nothing leaves the plot

# ----------------------------------------------------------------------------
# simulations (chapter 3 kick, chapter 4 windup): plant by exact ZOH at 1 ms, the controller's
# filtered derivative integrated in continuous time (exponential of its own time constant)
# ----------------------------------------------------------------------------
from scipy.linalg import expm

DT = 1e-3
_den = np.poly([-p for p in POLES])
A_P = np.array([[0, 1, 0], [0, 0, 1], [-_den[3], -_den[2], -_den[1]]])
B_P = np.array([0.0, 0.0, 1.0])
C_P = np.array([8.0, 0.0, 0.0])
_M = expm(np.block([[A_P, B_P[:, None]], [np.zeros((1, 4))]]) * DT)
AD, BD = _M[:3, :3], _M[:3, 3]
assert abs(C_P @ np.linalg.solve(-A_P, B_P) - 1) < 1e-12                     # same plant, DC gain 1

KD, NF = 0.5, 5.0                 # PID derivative gain, filter factor N (FBS: N = 5..20)
TAU_D = (KD / KP) / NF
assert abs(TAU_D - 0.05) < 1e-15


def simulate(T_end, r_of_t, kd=0.0, d_on="y", umax=np.inf, kaw=0.0):
    """PID with filtered derivative kd s/(tau_d s + 1) acting on -y or on e, saturation and
    back-calculation dI/dt = ki e + kaw (u - v). Returns t, r, y, u, I."""
    n = int(round(T_end / DT))
    x = np.zeros(3)
    I = 0.0
    xf = 0.0                                   # low-pass state of the derivative signal
    ef = np.exp(-DT / TAU_D)
    out = np.zeros((n, 5))
    for k in range(n):
        t = k * DT
        r = r_of_t(t)
        y = C_P @ x
        e = r - y
        D = 0.0
        if kd > 0:
            sig = -y if d_on == "y" else e
            D = kd / TAU_D * (sig - xf)        # kd s/(tau_d s + 1) = (kd/tau_d)(1 - 1/(tau_d s + 1))
            xf = sig + (xf - sig) * ef         # exact for sig held over the step
        v = KP * e + I + D
        u = min(max(v, -umax), umax)
        out[k] = (t, r, y, u, I)
        I += (KI * e + kaw * (u - v)) * DT
        x = AD @ x + BD * u
    return out.T


# chapter 3: derivative kick (unit reference step at t = 0)
T_K = 8.0
KICK_E = simulate(T_K, lambda t: 1.0, kd=KD, d_on="e")
KICK_Y = simulate(T_K, lambda t: 1.0, kd=KD, d_on="y")
U_PK_E, U_PK_Y = KICK_E[3].max(), KICK_Y[3].max()
assert 11.5 < U_PK_E < 12.1 and 2.0 < U_PK_Y < 2.2 and U_PK_E / U_PK_Y > 5     # "a spike", "no spike"
assert abs(KICK_E[2, -1] - 1) < 0.01 and abs(KICK_Y[2, -1] - 1) < 0.01

# chapter 4: windup (reference 1.5 out of reach for |u| <= 1.1, then 0.8 at t = 8 s)
UMAX = 1.1
R1, R2, T_SW = 1.5, 0.8, 8.0
KAW = 2.0 * KI                                    # "a multiple of ki" (FBS p. 11-16)
T_W = 30.0


def r_wind(t):
    return R1 if t < T_SW else R2


WIND_0 = simulate(T_W, r_wind, umax=UMAX, kaw=0.0)
WIND_A = simulate(T_W, r_wind, umax=UMAX, kaw=KAW)
_k8 = int(round(T_SW / DT))


def stuck_time(sim):
    u = sim[3][_k8:]
    return np.argmax(u < UMAX - 1e-9) * DT


def settle_time(sim, band=0.02):
    y = sim[2][_k8:]
    return (np.where(np.abs(y - R2) > band)[0][-1] + 1) * DT


STUCK0, STUCKA = stuck_time(WIND_0), stuck_time(WIND_A)
SET0, SETA = settle_time(WIND_0), settle_time(WIND_A)
I_MAX0, I_MAXA = WIND_0[4].max(), WIND_A[4].max()
assert f"{STUCK0:.0f}" == "11" and STUCKA < 0.01                    # "about eleven seconds", "at once"
assert f"{SET0:.0f}" == "18" and f"{SETA:.0f}" == "6"
assert I_MAX0 > 5 and I_MAXA < 0.85 and f"{I_MAX0:.1f}" == "5.1"
assert np.max(WIND_0[2]) < UMAX + 1e-6                               # y never above the limit (DC gain 1)
assert np.all(np.abs(WIND_0[3]) <= UMAX + 1e-12)

# chapter 5: the stable half-plane under three substitutions; forward Euler with a fast pole
T_S = 0.1
S_FAST = -30.0
Z_FE = 1 + S_FAST * T_S                                             # s = (z - 1)/T  ->  z = 1 + sT
assert Z_FE == -2.0 and abs(Z_FE) > 1
Z_BE = 1 / (1 - S_FAST * T_S)                                       # s = (1 - 1/z)/T
assert abs(Z_BE - 0.25) < 1e-12 and abs(Z_BE) < 1


def disc_of(alpha):
    """Image of Re s <= 0 under s = (1/T)(z-1)/(alpha z + 1 - alpha) (Chen et al. Eq. 14)."""
    return 1 - 1 / (2 * alpha), 1 / (2 * alpha)


assert disc_of(0.5) == (0.0, 1.0) and disc_of(1.0) == (0.5, 0.5)
# numeric check of Eq. (14): points of the imaginary s axis land on the circle
for _a in (0.5, 1.0):
    _c, _r = disc_of(_a)
    for _wv in (0.3, 3.0, 30.0):
        _s = 1j * _wv
        _z = (1 + (1 - _a) * _s * T_S) / (1 - _a * _s * T_S)
        assert abs(abs(_z - _c) - _r) < 1e-12

# NASA digital autopilot study (NTRS 19760023114, Tables 1.1 and 1.2, p. 13): data, not computed
NTRS_T = ["continuous", "0.001", "0.01", "0.05", "0.1"]
NTRS_PM = [27.4, 27.4, 26.7, 24.3, 21.0]
NTRS_OV = {"continuous": 27.3, "0.05": 33.2, "0.1": 41.0}


# ----------------------------------------------------------------------------
# drawing helpers (as in M01-M06)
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


def P3(x, y):
    return np.array([x, y, 0.0])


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

    def curve(self, us, vs, color, sw=6):
        pts = [self.p(u, v) for u, v in zip(us, vs)]
        for q in pts:
            assert self.box[0] - 1e-6 <= q[0] <= self.box[1] + 1e-6 and self.box[2] - 1e-6 <= q[1] <= self.box[3] + 1e-6
        return polyline(pts, color, sw)

    def frame(self, color=GREY_B):
        x0, x1, y0, y1 = self.box
        return VGroup(ok(Line(P3(x0, y0), P3(x1 + 0.25, y0), color=color, stroke_width=4)),
                      ok(Line(P3(x0, y0), P3(x0, y1 + 0.15), color=color, stroke_width=4)))

    def hline(self, v, color=GREY_B, dash=True):
        a, b = P3(self.box[0], self.Y(v)), P3(self.box[1], self.Y(v))
        return dashed(a, b, color) if dash else ok(Line(a, b, color=color, stroke_width=4))

    def vline(self, u, color=GREY_B):
        return dashed(P3(self.X(u), self.box[2]), P3(self.X(u), self.box[3]), color)


def zplane(c, R, color=GREY_B):
    """A small z-plane: axes and the unit circle (dashed), centre c, unit radius R scene units."""
    ax = VGroup(ok(Line(c + (R * 1.55) * LEFT, c + (R * 1.55) * RIGHT, color=color, stroke_width=4)),
                ok(Line(c + (R * 1.3) * DOWN, c + (R * 1.3) * UP, color=color, stroke_width=4)))
    uc = ok(DashedVMobject(Circle(radius=R, color=WHITE, stroke_width=4).move_to(c), num_dashes=36))
    return ax, uc


def block(text, w=1.5, h=1.0, color=WHITE):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12, color=color, stroke_width=5)
    t = MathTex(text, font_size=MT, color=color).move_to(r)
    return VGroup(r, t)


def sumdot(c, r=0.28):
    g = VGroup(Circle(radius=r, color=WHITE, stroke_width=5).move_to(c))
    ok(g)
    return g


class Lecture(LectureScene):
    lecture_id = "m07.L2"
    title = "PID and loop shaping"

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
        self.ch_loop()
        self.ch_margins()
        self.ch_pid()
        self.ch_windup()
        self.ch_discrete()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def loop_diagram(self, c, k=1.0):
        """r -> (sum) -> C -> G -> y, with the output fed back to the sum (minus sign)."""
        sx = c[0] - 3.6
        sm = sumdot(P3(sx, c[1]))
        bC = block("C", 1.4, 1.0, LC).move_to(P3(c[0] - 1.3, c[1]))
        bG = block("G", 1.4, 1.0, WHITE).move_to(P3(c[0] + 1.3, c[1]))
        a_r = ok(arrow2(P3(sx - 1.5, c[1]), P3(sx - 0.3, c[1]), WHITE, 5, 0.2))
        a_e = ok(arrow2(P3(sx + 0.3, c[1]), bC.get_left(), WHITE, 5, 0.2))
        a_u = ok(arrow2(bC.get_right(), bG.get_left(), WHITE, 5, 0.2))
        yx = c[0] + 3.7
        a_y = ok(arrow2(bG.get_right(), P3(yx + 0.6, c[1]), WHITE, 5, 0.2))
        fb = VGroup(ok(Line(P3(yx, c[1]), P3(yx, c[1] - 1.3), color=WHITE, stroke_width=5)),
                    ok(Line(P3(yx, c[1] - 1.3), P3(sx, c[1] - 1.3), color=WHITE, stroke_width=5)),
                    ok(arrow2(P3(sx, c[1] - 1.3), P3(sx, c[1] - 0.3), WHITE, 5, 0.2)))
        lr = MathTex("r", font_size=MT).next_to(a_r, UP, buff=0.15)
        le = MathTex("e", font_size=MT).next_to(a_e, UP, buff=0.15)
        lu = MathTex("u", font_size=MT).next_to(a_u, UP, buff=0.15)
        ly = MathTex("y", font_size=MT).next_to(a_y, UP, buff=0.15)
        mn = MathTex("-", font_size=MT).move_to(P3(sx - 0.45, c[1] - 0.55))
        return VGroup(sm, bC, bG, a_r, a_e, a_u, a_y, fb, lr, le, lu, ly, mn)

    def gain_plot(self):
        pl = Plot(-5.2, 5.4, -2.2, 1.6, LW0, LW1, LG0, LG1, logx=True, logy=True)
        fr = pl.frame()
        ticks = VGroup()
        for wv, lab in ((0.01, "0.01"), (0.1, "0.1"), (1, "1"), (10, "10")):
            x = pl.X(wv)
            ticks.add(ok(Line(P3(x, pl.box[2] - 0.1), P3(x, pl.box[2] + 0.1), color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(lab, font_size=MS, color=GREY_B).move_to(P3(x, pl.box[2] - 0.42)))
        for gv, lab in ((0.01, "0.01"), (1, "1"), (100, "100")):
            y = pl.Y(gv)
            ticks.add(ok(Line(P3(pl.box[0] - 0.1, y), P3(pl.box[0] + 0.1, y), color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(lab, font_size=MS, color=GREY_B).next_to(P3(pl.box[0] - 0.1, y), LEFT, buff=0.12))
        wl = MathTex(r"\omega", font_size=MS, color=GREY_B).move_to(P3(pl.box[1] + 0.55, pl.box[2] + 0.35))
        one = pl.hline(1.0)
        w = np.logspace(LW0, LW1, 500)
        cL = pl.curve(w, np.abs(L(w)), LC, 7)
        cS = pl.curve(w, np.abs(1 / (1 + L(w))), SC_, 7)
        cT = pl.curve(w, np.abs(L(w) / (1 + L(w))), TC, 7)
        return pl, VGroup(fr, ticks, wl), one, cL, cS, cT

    def nyq_setup(self):
        """Nyquist window: origin o, scale k scene units per unit of L."""
        o = P3(4.45, 0.75)
        k = 1.85
        return o, k

    def nyq_curve(self, gain=1.0, color=LC):
        o, k = self.nyq_setup()
        w = np.logspace(-1.2, 2, 3000)
        z = L(w, gain)
        pts = [o + k * np.array([v.real, v.imag, 0]) for v in z]
        pts = [p for p in pts if p[1] > CY0 + 0.12 and p[0] > RBOX[0] + 0.1]
        return polyline(pts, color, 7)

    # ==================================================================
    # Intro
    # ==================================================================
    def jet(self, c, s=1.0):
        """A side view of a jet transport (sketch)."""
        body = Polygon(*[c + s * np.array(p) for p in [(-2.0, 0.1, 0), (1.6, 0.18, 0), (2.1, 0.0, 0), (1.6, -0.18, 0),
                                                        (-2.0, -0.12, 0), (-2.3, 0.0, 0)]],
                       color=WHITE, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
        fin = Polygon(*[c + s * np.array(p) for p in [(-2.0, 0.1, 0), (-2.35, 0.85, 0), (-1.9, 0.85, 0), (-1.45, 0.12, 0)]],
                      color=WHITE, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
        wing = Polygon(*[c + s * np.array(p) for p in [(0.3, -0.05, 0), (-0.6, -0.55, 0), (-0.25, -0.55, 0), (0.75, -0.05, 0)]],
                       color=WHITE, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
        g = VGroup(fin, body, wing)
        ok(g)
        return g

    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 7 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        jc = P3(-3.4, 1.0)
        jet = self.jet(jc, 1.05)
        pitch = ok(Arc(radius=1.0, start_angle=-12 * D2R, angle=30 * D2R, arc_center=jc + np.array([1.5, 0.05, 0]),
                       color=LC, stroke_width=6).add_tip(tip_length=0.2))
        cap1 = Text("jet pitch autopilot model", font_size=TS, color=GREY_B).move_to(P3(-3.4, -0.55))
        cap2 = Text("NASA study, 1976", font_size=TS, color=GREY_B).move_to(P3(-3.4, -1.15))
        self.fitw(cap1, 6.4)
        ana = Text("analog", font_size=TX, color=WHITE)
        dig = Text("digital", font_size=TX, color=LC)
        ad = VGroup(ana, ok(arrow2(ORIGIN, 1.0 * RIGHT, WHITE, 5, 0.2)), dig).arrange(RIGHT, buff=0.25).move_to(P3(-3.4, -1.95))
        # table: sample period, overshoot, phase margin (NTRS Tables 1.1, 1.2)
        rows = [("T", "overshoot", "PM")]
        for key in ("continuous", "0.05", "0.1"):
            pm = NTRS_PM[NTRS_T.index(key)]
            tt = "analog" if key == "continuous" else rf"{key}\ \mathrm{{s}}"
            rows.append((tt, rf"{NTRS_OV[key]:.0f}\,\%", rf"{pm:.0f}^\circ"))
        tab = VGroup()
        xs = (1.3, 3.5, 5.6)
        for i, row in enumerate(rows):
            y = 1.9 - 0.9 * i
            for j, cell in enumerate(row):
                if i == 0:
                    m = Text(cell, font_size=TS, color=GREY_B) if j else MathTex("T", font_size=MS, color=GREY_B)
                else:
                    col = CRIT if i == 3 and j else (LC if i == 2 and j else WHITE)
                    m = Text("analog", font_size=TS, color=WHITE) if cell == "analog" else MathTex(cell, font_size=MS, color=col)
                tab.add(m.move_to(P3(xs[j], y)))
        line = ok(Line(P3(0.4, 1.45), P3(6.4, 1.45), color=GREY_B, stroke_width=4))
        src = Text("rounded, Tables 1.1, 1.2", font_size=TS, color=GREY_B).move_to(P3(3.45, -1.6))
        self.fitw(src, 5.8)
        assert tab.get_right()[0] < CX1 and tab.get_bottom()[1] > src.get_top()[1] + 0.1
        txt = ("Welcome to Module seven, lesson two. Here is a real case. An old NASA study took a simple model of the "
               "pitch autopilot of a four engine jet, and ran it on a digital computer. With one sample every tenth of a "
               "second, the overshoot grew from about twenty seven to forty one percent. The phase margin fell from about "
               "twenty seven to twenty one degrees.")
        with self.S(txt, cite="NTRS 19760023114 (Parrish, Cook, McVey 1976), §1.0–1.1, pp. 2–3; Tables 1.1, 1.2, p. 13") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(jet), FadeIn(cap1), FadeIn(cap2), run_time=1.2)
            self.play(Create(pitch), run_time=1.0)
            self.at(t, T[2][0] + 1.0)
            self.play(FadeIn(ad), FadeIn(line), FadeIn(tab[0:3]), FadeIn(tab[3:6]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(tab[6:9]), run_time=0.8)
            self.play(FadeIn(tab[9:12]), FadeIn(src), run_time=0.8)
            self.play(Indicate(VGroup(tab[10]), color=CRIT, scale_factor=1.15), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Indicate(VGroup(tab[11]), color=CRIT, scale_factor=1.15), run_time=1.2)

        why = Text("the hold between samples adds phase lag", font_size=TS, color=LC)
        self.fitw(why, CX1 - CX0 - 0.4)
        why.move_to(P3(0, -2.75))
        txt = ("Why did it get worse? The study's answer is the hold between samples. It adds phase lag, and that lag "
               "eats phase margin. This lecture gives you the tools to see it.")
        with self.S(txt, cite="NTRS 19760023114, §1.0, p. 2") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(why), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module seven, lesson two. Lesson one gave you linear models and transfer functions. Now you close "
               "a loop around them. Lesson three then designs the controller from the full state.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of m07 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("First, a short look back. Near an equilibrium, the Jacobians give you a linear model. Its transfer "
               "function has poles, and they are the eigenvalues of the matrix A. A continuous system is stable when they lie in the left half "
               "plane, and a discrete one when they lie inside the unit circle.")
        with self.S(txt, cite="FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35); §9.5, p. 9-24; M&C §12.1.3, p. 436") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ read gain margin, phase margin and $M_s$", font_size=MS),
            Tex(r"2 $\,\cdot\,$ build a PID that survives noise, steps and limits", font_size=MS),
            Tex(r"3 $\,\cdot\,$ turn it into code at a fixed sample time", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, read the two classic margins of a loop, and its sensitivity "
               "peak. Second, build a PID that survives noise, setpoint steps and a saturated actuator. Third, turn it "
               "into code at a fixed sample time, and know what each method keeps.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The loop: L, S and T", "How far from minus one?", "A PID for real hardware",
                        "Windup", "From s to z", "Recap"])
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
        # 1: linearise: a curve and its tangent at the equilibrium
        m = mid(0)
        xs = np.linspace(-1.5, 1.5, 61)
        cur = polyline([m + np.array([x, 0.9 * np.sin(1.3 * x) - 0.25 * x ** 2, 0]) for x in xs], WHITE, 5)
        tan = ok(Line(m + np.array([-1.3, -1.3 * 1.17, 0]), m + np.array([1.3, 1.3 * 1.17, 0]), color=LC, stroke_width=5))
        g = VGroup(cur, tan, Dot(m, radius=0.1, color=LC))
        out.append(VGroup(g, cap(0, MathTex(r"A = \partial \mathbf f/\partial \mathbf x\,\big|_{*}", font_size=MS))))
        # 2: poles = eigenvalues of A
        m = mid(1)
        g = VGroup(ok(Line(m + 1.5 * LEFT, m + 1.5 * RIGHT, color=GREY_B, stroke_width=4)),
                   ok(Line(m + 1.2 * DOWN, m + 1.2 * UP, color=GREY_B, stroke_width=4)))
        for p in ((-0.9, 0.7), (-0.9, -0.7), (-0.3, 0.0)):
            q = m + np.array([p[0], p[1], 0])
            g.add(ok(VGroup(Line(q + 0.13 * UL, q + 0.13 * DR, color=LC, stroke_width=6),
                            Line(q + 0.13 * UR, q + 0.13 * DL, color=LC, stroke_width=6))))
        out.append(VGroup(g, cap(1, MathTex(r"\text{poles} = \lambda(A)", font_size=MS))))
        # 3: stable regions: left half plane, unit disc
        m = mid(2)
        a = m + 0.95 * LEFT
        b = m + 0.95 * RIGHT
        lhp = ok(Rectangle(width=0.8, height=2.0, stroke_width=0, fill_color=TC, fill_opacity=0.35).move_to(a + 0.4 * LEFT))
        ga = VGroup(lhp, ok(Line(a + 0.85 * LEFT, a + 0.85 * RIGHT, color=GREY_B, stroke_width=4)),
                    ok(Line(a + 1.0 * DOWN, a + 1.0 * UP, color=GREY_B, stroke_width=4)))
        disc = ok(Circle(radius=0.6, stroke_width=4, color=WHITE, fill_color=TC, fill_opacity=0.35).move_to(b))
        gb = VGroup(disc, ok(Line(b + 0.85 * LEFT, b + 0.85 * RIGHT, color=GREY_B, stroke_width=4)),
                    ok(Line(b + 1.0 * DOWN, b + 1.0 * UP, color=GREY_B, stroke_width=4)))
        out.append(VGroup(VGroup(ga, gb), cap(2, MathTex(r"\mathrm{Re}\,\lambda<0 \quad |\lambda|<1", font_size=MS))))
        return out

    # ==================================================================
    # 1 · The loop: L, S and T
    # ==================================================================
    def ch_loop(self):
        hd = self.heading("1 · The loop: L, S and T")
        dg = self.loop_diagram(P3(-0.6, 1.7))
        Leq = MathTex(r"L = C\,G", font_size=60, color=LC).move_to(P3(0, -1.2))
        txt = ("Picture the loop. The controller C drives the plant G. The output y is fed back and compared with the "
               "reference r. Going once around the loop gives the loop transfer function. L equals C times G.")
        with self.S(txt, cite="FBS §12.1, pp. 12-1–12-2, Fig. 12.1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(dg[0:7]), FadeIn(dg[8:12])], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(dg[7]), FadeIn(dg[12]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Write(Leq), run_time=1.5)

        eqS = MathTex(r"S = \frac{1}{1+L}", font_size=MT, color=SC_)
        eqT = MathTex(r"T = \frac{L}{1+L}", font_size=MT, color=TC)
        eqST = MathTex(r"S + T = 1", font_size=MT, color=WHITE)
        row = VGroup(eqS, eqT, eqST).arrange(RIGHT, buff=1.9).move_to(P3(0, -1.35))
        sS = VGroup(Text("r → e", font_size=TS, color=SC_), Text("noise → measured y", font_size=TS, color=SC_)).arrange(DOWN, buff=0.12)
        sT = Text("r → y", font_size=TS, color=TC)
        sS.next_to(eqS, DOWN, buff=0.3)
        sT.next_to(eqT, DOWN, buff=0.3)
        assert sS.get_right()[0] < sT.get_left()[0] - 0.2 and sS.get_bottom()[1] > CY0
        txt = ("Two closed loop functions follow from L. S is one over one plus L. It takes the reference to the error, "
               "and noise at the output to the measured output. T is L over one plus L. It takes the reference to the "
               "output. And S plus T is always one.")
        with self.S(txt, cite="FBS §12.1, p. 12-3, Table 12.1, Eq. (12.2); p. 12-4") as t:
            T = self.sent_times(t, txt)
            self.play(Leq.animate.scale(0.75).move_to(P3(5.3, 0.25)), run_time=1.0)
            self.play(Write(eqS), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(sS), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Write(eqT), run_time=1.2)
            self.play(FadeIn(sT), run_time=0.8)
            self.at(t, T[5][0])
            self.play(Write(eqST), run_time=1.2)

        pl, axes, one, cL, cS, cT = self.gain_plot()
        ex = MathTex(r"C = 2 + \tfrac{1}{s}, \quad G = \frac{8}{(s+1)(s+2)(s+4)}", font_size=MS, color=GREY_B)
        self.fitw(ex, 8.2)
        ex.move_to(P3(1.4, 2.25))
        labL = MathTex(r"|L|", font_size=MT, color=LC).move_to(pl.p(0.0045, abs(L(0.0045))) + np.array([0.55, 0.3, 0]))
        labS = MathTex(r"|S|", font_size=MT, color=SC_).move_to(pl.p(0.0045, abs(1 / (1 + L(0.0045)))) + np.array([0.6, 0.35, 0]))
        wT = 12.0
        labT = MathTex(r"|T|", font_size=MT, color=TC).move_to(pl.p(wT, abs(L(wT) / (1 + L(wT)))) + np.array([-0.7, -0.3, 0]))
        txt = ("Now look at the gain curves, for an example loop. A PI controller drives a third order plant. Where L is "
               "large, S is small. So errors and slow disturbances shrink. Where L is small, T is small. So sensor noise "
               "does not reach the output.")
        with self.S(txt, cite="FBS §12.1, p. 12-4; §12.3, p. 12-14", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(axes), FadeIn(one), FadeIn(ex)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(cL), FadeIn(labL), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Create(cS), FadeIn(labS), run_time=1.6)
            self.at(t, T[4][0])
            self.play(Create(cT), FadeIn(labT), run_time=1.6)

        xg = pl.X(WGC)
        lowz = ok(Rectangle(width=pl.X(0.1) - pl.box[0], height=pl.box[3] - pl.box[2], stroke_width=0,
                            fill_color=LC, fill_opacity=0.10).move_to(P3((pl.box[0] + pl.X(0.1)) / 2, (pl.box[2] + pl.box[3]) / 2)))
        highz = ok(Rectangle(width=pl.box[1] - pl.X(5.0), height=pl.box[3] - pl.box[2], stroke_width=0,
                             fill_color=TC, fill_opacity=0.10).move_to(P3((pl.X(5.0) + pl.box[1]) / 2, (pl.box[2] + pl.box[3]) / 2)))
        t_low = Text("tracking", font_size=TS, color=LC).move_to(P3(pl.X(0.012), pl.Y(0.15)))
        t_high = Text("noise", font_size=TS, color=TC).move_to(P3((pl.X(5.0) + pl.box[1]) / 2, pl.Y(150)))
        cross = Dot(pl.p(WGC, 1.0), radius=0.12, color=WHITE)
        wgl = MathTex(r"\omega_{gc}", font_size=MS, color=WHITE).next_to(cross, UP, buff=0.2).shift(0.25 * RIGHT)
        txt = ("This is called loop shaping. You choose C so that L is large at low frequency, and small at high frequency. Where it "
               "crosses one, it needs enough phase margin. And that crossing frequency sets how fast the closed loop responds.")
        with self.S(txt, cite="FBS §12.3, pp. 12-13–12-14, Fig. 12.8") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(lowz), FadeIn(t_low), run_time=1.0)
            self.play(FadeIn(highz), FadeIn(t_high), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cross, scale=0.5), FadeIn(wgl), run_time=1.0)
            self.play(Indicate(cross, color=WHITE, scale_factor=1.6), run_time=1.2)

        q = MathTex(r"|L| = 100 \;\Rightarrow\; |S| \approx\ ?", font_size=MS, color=LC).move_to(P3(2.6, 1.35))
        with self.S("Time for a quick check. Where L is one hundred, how big is S?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, axes, one, ex, cL, cS, cT, labL, labS, labT], rt=0.8)
        self.wait(QPAUSE)

        p100 = Dot(pl.p(W100, 100), radius=0.11, color=LC)
        s100 = Dot(pl.p(W100, S100), radius=0.11, color=SC_)
        vl = dashed(pl.p(W100, S100), pl.p(W100, 100), GREY_B)
        ans = MathTex(rf"|S| \approx {S100:.2f}", font_size=MS, color=SC_).move_to(P3(2.6, 0.55))
        ans1 = MathTex(r"\approx 1\,\%", font_size=MS, color=SC_).next_to(ans, RIGHT, buff=0.3)
        txt = ("Roughly one percent. Where L is one hundred, disturbances shrink about one hundred times, and the tracking error "
               "stays below one percent.")
        with self.S(txt, cite="FBS §12.3, p. 12-14", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(p100), Create(vl), FadeIn(s100), run_time=1.2)
            self.play(FadeIn(ans), FadeIn(ans1), run_time=1.0)

    # ==================================================================
    # 2 · How far from minus one?
    # ==================================================================
    def bode2(self):
        """Compact gain and phase panels of L for chapter 2 (left box)."""
        lw0, lw1 = -1.0, 1.0
        pg = Plot(-4.9, -0.6, 0.45, 2.55, lw0, lw1, -2.0, 1.3, logx=True, logy=True)
        pp = Plot(-4.9, -0.6, -2.6, -0.45, lw0, lw1, -270, -80, logx=True)
        w = np.logspace(lw0, lw1, 400)
        cg = pg.curve(w, np.abs(L(w)), LC, 6)
        cp = pp.curve(w, phase_deg(w), LC, 6)
        one = pg.hline(1.0)
        m180 = pp.hline(-180.0)
        lab = VGroup(MathTex(r"|L|", font_size=MS, color=LC).next_to(P3(pg.box[0], pg.box[3]), RIGHT, buff=0.1).shift(0.0 * UP),
                     MathTex(r"\angle L", font_size=MS, color=LC).move_to(P3(pp.box[1] - 0.4, pp.box[3] - 0.15)),
                     MathTex("1", font_size=MS, color=GREY_B).next_to(P3(pg.box[0], pg.Y(1.0)), LEFT, buff=0.12),
                     MathTex(r"-180^\circ", font_size=MS, color=GREY_B).next_to(P3(pp.box[0], pp.Y(-180)), LEFT, buff=0.1))
        lab[0].move_to(P3(pg.box[1] - 0.4, pg.box[3] - 0.15))
        fr = VGroup(pg.frame(), pp.frame())
        return pg, pp, VGroup(fr, one, m180), cg, cp, lab

    def ch_margins(self):
        hd = self.heading("2 · How far from minus one?")
        o, k = self.nyq_setup()
        ax = VGroup(ok(Line(P3(RBOX[0] + 0.1, o[1]), P3(CX1 - 0.05, o[1]), color=GREY_B, stroke_width=4)),
                    ok(Line(P3(o[0], CY0 + 0.1), P3(o[0], CY1 - 0.1), color=GREY_B, stroke_width=4)))
        uc = ok(DashedVMobject(Circle(radius=k, color=WHITE, stroke_width=4).move_to(o), num_dashes=48))
        m1 = o + k * LEFT
        crit = VGroup(Dot(m1, radius=0.13, color=CRIT))
        crit_l = MathTex("-1", font_size=MS, color=CRIT).move_to(m1 + np.array([-0.5, 0.55, 0]))
        ny = self.nyq_curve()
        cap = Text("L(jω), ω > 0", font_size=TS, color=LC).move_to(P3(1.75, 2.4))
        txt = ("Now the danger. The closed loop is in trouble when L comes close to minus one. Draw L of j omega for all "
               "positive frequencies. That is the Nyquist curve of our example loop.")
        with self.S(txt, cite="FBS §10.3, pp. 10-14–10-15, Fig. 10.11") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(uc)], rt=1.0)
            self.play(FadeIn(crit, scale=0.5), FadeIn(crit_l), run_time=0.9)
            self.play(Indicate(crit, color=CRIT, scale_factor=1.8), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(ny), FadeIn(cap), run_time=2.4)

        pg, pp, frs, cg, cp, labs = self.bode2()
        xpc, xgc = pg.X(WPC), pg.X(WGC)
        gmseg = ok(Line(pg.p(WPC, 1.0), pg.p(WPC, abs(L(WPC))), color=CRIT, stroke_width=7))
        pmseg = ok(Line(pp.p(WGC, -180.0), pp.p(WGC, phase_deg(WGC)[0]), color=TC, stroke_width=7))
        vg = dashed(pg.p(WGC, 1.0), pp.p(WGC, -270), GREY_B)
        vp = dashed(pp.p(WPC, -180.0), pg.p(WPC, 10 ** -2.0), GREY_B)
        pgc = MathTex(r"\omega_{pc}", font_size=MS, color=CRIT).next_to(pp.p(WPC, -180), DOWN, buff=0.25).shift(0.4 * LEFT)
        ggc = MathTex(r"\omega_{gc}", font_size=MS, color=TC).next_to(pg.p(WGC, 1.0), UP, buff=0.2).shift(0.2 * LEFT)
        # Nyquist: 1/GM point and PM angle
        pgm = Dot(o + k * np.array([-1 / GM, 0, 0]), radius=0.1, color=CRIT)
        gml = MathTex(r"-1/GM", font_size=MS, color=CRIT).move_to(pgm.get_center() + np.array([-0.445, 0.42, 0]))
        zg = L(WGC)
        ang0 = np.pi
        ang1 = np.angle(zg)
        pmarc = ok(Arc(radius=k, start_angle=ang1, angle=-np.pi - ang1, arc_center=o, color=TC, stroke_width=9))
        amid = (ang1 - np.pi) / 2
        pml = MathTex(r"PM", font_size=MS, color=TC).move_to(o + (k + 0.5) * np.array([np.cos(amid), np.sin(amid), 0]))
        txt = ("Two classic numbers measure the distance. Where the phase reaches minus one hundred eighty degrees, the gain "
               "margin is one over the gain. It is the factor the gain can grow before the loop goes unstable. Where the gain crosses "
               "one, the phase margin is one hundred eighty degrees plus the phase. It is the extra lag the loop can take.")
        with self.S(txt, cite="FBS §10.3, pp. 10-15–10-16, Eqs. (10.5), (10.6), Fig. 10.11") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(frs), FadeIn(cg), FadeIn(cp), FadeIn(labs), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(vp), FadeIn(pgc), run_time=1.0)
            self.play(Create(gmseg), FadeIn(pgm, scale=0.5), FadeIn(gml), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(vg), FadeIn(ggc), run_time=1.0)
            self.play(Create(pmseg), Create(pmarc), FadeIn(pml), run_time=1.4)

        vals = VGroup(MathTex(rf"GM \approx {GM:.1f}", font_size=MS, color=CRIT),
                      MathTex(rf"PM \approx {PM:.0f}^\circ", font_size=MS, color=TC)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        vals.move_to(P3(1.75, -2.0))
        txt = (f"Let's compute them for the example. The gain margin is about four point three. The phase margin is about "
               f"fifty four degrees.")
        assert f"{GM:.1f}" == "4.3" and f"{PM:.0f}" == "54"
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(vals[0]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(vals[1]), run_time=0.9)

        msc = ok(Circle(radius=k * SM, color=SC_, stroke_width=6).move_to(m1))
        w_ms = W_MS
        zm = L(w_ms)
        pms = o + k * np.array([zm.real, zm.imag, 0])
        seg = ok(Line(m1, pms, color=SC_, stroke_width=6))
        msl = VGroup(MathTex(rf"M_s \approx {MS_:.1f}", font_size=MS, color=SC_), MathTex(r"\text{radius}\ 1/M_s", font_size=MS, color=SC_)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P3(1.85, -2.0))
        txt = ("One number covers both. The sensitivity peak, M s, is the largest value of S. Its inverse is the shortest "
               "distance from the curve to minus one. So the peak draws a circle that the curve must avoid.")
        with self.S(txt, cite="FBS §10.3, p. 10-16; §12.2, pp. 12-9–12-10, Fig. 12.5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(vals), FadeOut(pmarc), FadeOut(pml), FadeOut(pgm), FadeOut(gml), FadeIn(msl),
                      crit_l.animate.move_to(m1 + np.array([-k * SM - 0.4, 0.3, 0])), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(seg), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(msc), run_time=1.6)

        rule = VGroup(MathTex(r"M_s = 2:", font_size=MS, color=SC_),
                      MathTex(r"GM \ge 2,\ \ PM \ge 29^\circ", font_size=MS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        reas = VGroup(Text("reasonable:", font_size=TS, color=GREY_B),
                      MathTex(r"PM\ 30\text{--}60^\circ,\ \ GM\ 2\text{--}5", font_size=MS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        box2 = VGroup(rule, reas).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        self.fitw(box2, LBOX[1] - LBOX[0] - 0.2)
        box2.move_to(P3(LX, 0.0))
        txt = ("With a sensitivity peak of two, the gain margin is at least two, and the phase margin at least twenty nine "
               "degrees. Reasonable designs keep the phase margin between thirty and sixty degrees, and the gain margin "
               "between two and five.")
        assert f"{PM_MS2:.0f}" == "29"
        with self.S(txt, cite="FBS §10.3, pp. 10-16–10-17, Eq. (10.7)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rule)], keep=[hd, ax, uc, crit, crit_l, ny, cap, msc, seg, msl], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(reas), run_time=1.0)

        trap = VGroup(Text("Both margins fine,", font_size=TS, color=CRIT),
                      Text("curve still near −1:", font_size=TS, color=CRIT),
                      Text("the response rings.", font_size=TS, color=CRIT),
                      Text("Check the peak too.", font_size=TS, color=SC_)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        self.fitw(trap, LBOX[1] - LBOX[0] - 0.3)
        trap.move_to(P3(LX, 0.0))
        txt = ("Here is the trap. Both classic margins can look fine, while the curve still passes close to minus one. "
               "Then the step response can ring badly. So always check the sensitivity peak as well.")
        with self.S(txt, cite="FBS §10.3, pp. 10-16–10-17 (Example 10.8)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(trap[0:3])], keep=[hd, ax, uc, crit, crit_l, ny, cap, msc, seg, msl], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(trap[3]), run_time=0.8)
            self.play(Indicate(msc, color=SC_, scale_factor=1.15), run_time=1.2)

        q = MathTex(r"C \to 2\,C\ ?", font_size=MT, color=LC).move_to(P3(LX, 0.6))
        with self.S("Before I show it. You double the controller gain. What happens to the curve?", tone="question") as t:
            self.swap([FadeIn(q), crit_l.animate.move_to(m1 + np.array([-0.5, 0.55, 0]))],
                      keep=[hd, ax, uc, crit, crit_l, ny, cap], rt=1.0)
        self.wait(PAUSE)

        ny2 = self.nyq_curve(2.0, CRIT)
        p2 = Dot(o + k * np.array([-1 / GM2, 0, 0]), radius=0.1, color=CRIT)
        res = VGroup(MathTex(rf"GM:\ {GM:.1f} \to {GM2:.1f}", font_size=MS, color=CRIT),
                     MathTex(rf"PM:\ {PM:.0f}^\circ \to {PM2:.0f}^\circ", font_size=MS, color=CRIT)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        res.move_to(P3(LX, -1.0))
        txt = ("Every point moves twice as far from the origin. The curve swells toward minus one. The gain margin halves, "
               "and the phase margin drops to about twenty five degrees.")
        with self.S(txt, cite="FBS §10.3, p. 10-15") as t:
            T = self.sent_times(t, txt)
            self.play(TransformFromCopy(ny, ny2), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(p2, scale=0.5), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(res[0]), run_time=0.8)
            self.play(FadeIn(res[1]), run_time=0.8)

        key = VGroup(Text("A margin measures how far", font_size=TX, color=WHITE),
                     Text("the curve is from −1.", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.12).move_to(P3(LX, -2.5))
        self.fitw(key, LBOX[1] - LBOX[0] - 0.2)
        with self.S("Every margin measures how far the curve stays from minus one. So check all three of them, every time.", cite="FBS §10.3, pp. 10-15–10-17", tone="key") as t:
            self.play(FadeIn(key), run_time=1.0)

    # ==================================================================
    # 3 · A PID for real hardware
    # ==================================================================
    def ch_pid(self):
        hd = self.heading("3 · A PID for real hardware")
        pid = MathTex(r"u = ", r"k_p\, e", r" + k_i \!\int e\,dt", r" + k_d\, \dot e", font_size=MT).move_to(P3(0, 1.6))
        pid[1].set_color(WHITE)
        pid[2].set_color(SC_)
        pid[3].set_color(DC)
        labs = VGroup(Text("now", font_size=TS, color=WHITE), Text("past", font_size=TS, color=SC_),
                      Text("future", font_size=TS, color=DC))
        for lab_, part in zip(labs, pid[1:]):
            lab_.move_to(P3(part.get_center()[0], pid.get_bottom()[1] - 0.4))
        ee = MathTex(r"e = r - y", font_size=MS, color=GREY_B).move_to(P3(0, -0.6))
        txt = ("The textbook PID has three terms. A gain on the error now. A gain on its integral, which is the past. "
               "And a gain on its derivative, which anticipates the future.")
        with self.S(txt, cite="FBS §11.1, pp. 11-1–11-2, Eq. (11.1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Write(pid[0]), FadeIn(ee)], rt=1.0)
            for k in range(3):
                self.at(t, T[k + 1][0])
                self.play(FadeIn(pid[k + 1]), FadeIn(labs[k]), run_time=1.0)

        # derivative gain curves
        pl = Plot(-5.6, -0.5, -2.6, 1.0, -1.0, 3.0, -1.5, 2.5, logx=True, logy=True)
        w = np.logspace(-1.0, 3.0, 400)
        raw = np.abs(KD * 1j * w)
        filt = np.abs(KD * 1j * w / (TAU_D * 1j * w + 1))
        keep = raw <= 10 ** 2.5
        c_raw = pl.curve(w[keep], raw[keep], CRIT, 6)
        c_f = pl.curve(w, filt, DC, 7)
        fr = pl.frame()
        wl = MathTex(r"\omega", font_size=MS, color=GREY_B).move_to(P3(pl.box[1] + 0.5, pl.box[2] + 0.35))
        gl = Text("gain", font_size=TS, color=GREY_B).move_to(P3(pl.box[0] + 0.7, pl.box[3] + 0.45))
        lr = MathTex(r"k_d s", font_size=MS, color=CRIT).move_to(pl.p(60, KD * 60) + np.array([-0.95, 0.3, 0]))
        lf = MathTex(r"\frac{k_d s}{\tau_d s + 1}", font_size=MS, color=DC).move_to(pl.p(300, KD / TAU_D) + np.array([-0.2, -0.85, 0]))
        cap_ = MathTex(r"\to\ k_d/\tau_d", font_size=MS, color=DC).next_to(P3(pl.box[1], pl.Y(KD / TAU_D)), RIGHT, buff=0.25)
        nrule = MathTex(r"\tau_d = \frac{k_d/k_p}{N},\quad N = 5 \ldots 20", font_size=MS, color=WHITE).move_to(P3(RX + 0.3, -1.4))
        self.fitw(nrule, RW - 0.2)
        txt = ("Real hardware needs three changes. The first is the derivative. Its gain keeps growing with frequency, so "
               "it amplifies sensor noise. So you filter it. With a filter, the derivative levels off at k d over tau d.")
        with self.S(txt, cite="FBS §11.5, p. 11-19") as t:
            T = self.sent_times(t, txt)
            self.play(pid.animate.move_to(P3(0, 2.15)), FadeOut(labs), FadeOut(ee), run_time=1.0)
            self.play(FadeIn(fr), FadeIn(wl), FadeIn(gl), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(c_raw), FadeIn(lr), run_time=1.6)
            self.at(t, T[3][0])
            self.play(Create(c_f), FadeIn(lf), run_time=1.6)
            self.at(t, T[4][0])
            self.play(FadeIn(cap_), run_time=1.0)
        with self.S("For tau d, take the derivative time, k d over k p, and divide it by N. Feedback Systems puts N between five "
                    "and twenty.", cite="FBS §11.5, p. 11-19") as t:
            self.play(FadeIn(nrule), run_time=1.2)

        # derivative kick
        pu = Plot(-5.6, 5.4, -2.6, 1.9, 0, T_K, -1.0, 13.0)
        fr2 = pu.frame()
        n = len(KICK_E[0])
        idx = np.unique(np.r_[np.arange(0, 300, 2), np.arange(300, n, 25), n - 1])
        cue = pu.curve(KICK_E[0][idx], KICK_E[3][idx], CRIT, 6)
        cuy = pu.curve(KICK_Y[0][idx], KICK_Y[3][idx], TC, 7)
        tl = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(pu.box[1] + 0.5, pu.box[2] + 0.35))
        ul = MathTex(r"u", font_size=MS, color=GREY_B).move_to(P3(pu.box[0] - 0.45, pu.box[3] - 0.1))
        kick = Text("kick", font_size=TX, color=CRIT).move_to(pu.p(0, U_PK_E) + np.array([1.3, -0.2, 0]))
        lab_e = Text("D on e", font_size=TS, color=CRIT).move_to(P3(2.0, 1.3))
        lab_y = Text("D on −y", font_size=TS, color=TC).move_to(P3(2.0, 0.55))
        step = Text("reference steps 0 → 1 at t = 0", font_size=TS, color=GREY_B).move_to(P3(0.6, 2.45))
        self.fitw(step, 9.0)
        txt = ("The second change. If the derivative acts on the error, a step in the reference makes a huge spike in "
               "the command. That is the derivative kick. Let the derivative act on minus y instead.")
        with self.S(txt, cite="FBS §11.5, p. 11-20, Eq. (11.15); Fig. 11.1, p. 11-2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr2), FadeIn(tl), FadeIn(ul), FadeIn(step)], keep=[hd], rt=1.0)
            self.play(Create(cue), FadeIn(lab_e), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(kick), run_time=0.8)
            self.play(Indicate(kick, color=CRIT, scale_factor=1.2), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(cuy), FadeIn(lab_y), run_time=1.6)

        same = Text("disturbances and noise: same response", font_size=TS, color=WHITE).move_to(P3(0.8, -0.35))
        self.fitw(same, 9.0)
        txt = ("The responses to disturbances and to noise stay exactly the same. Only the response to the reference "
               "changes.")
        with self.S(txt, cite="FBS §11.5, p. 11-20") as t:
            self.play(FadeIn(same), run_time=1.0)

        key = Text("Filter D. Let it act on −y.", font_size=TX, color=WHITE).move_to(P3(0.8, -1.2))
        with self.S("Filter the derivative, and let it act on the measurement, not on the error.",
                    cite="FBS §11.5, pp. 11-19–11-20", tone="key") as t:
            self.play(FadeIn(key), run_time=1.0)

    # ==================================================================
    # 4 · Windup
    # ==================================================================
    def ch_windup(self):
        hd = self.heading("4 · Windup")
        py = Plot(-5.6, 5.4, 1.85, 2.75, 0, T_W, 0.0, 1.7)
        pu = Plot(-5.6, 5.4, 0.0, 1.45, 0, T_W, -0.3, 1.75)
        pI = Plot(-5.6, 5.4, -2.35, -0.95, 0, T_W, -1.0, 5.6)
        n = len(WIND_0[0])
        idx = np.r_[np.arange(0, n, 30), n - 1]
        fr = VGroup(py.frame(), pu.frame(), pI.frame())
        rr = polyline([py.p(0, R1), py.p(T_SW, R1), py.p(T_SW, R2), py.p(T_W, R2)], GREY_B, 5)
        lim = pu.hline(UMAX, CRIT)
        y0c = py.curve(WIND_0[0][idx], WIND_0[2][idx], UC, 6)
        u0c = pu.curve(WIND_0[0][idx], WIND_0[3][idx], DC, 6)
        i0c = pI.curve(WIND_0[0][idx], WIND_0[4][idx], CRIT, 6)
        yac = py.curve(WIND_A[0][idx], WIND_A[2][idx], TC, 6)
        uac = pu.curve(WIND_A[0][idx], WIND_A[3][idx], TC, 6)
        iac = pI.curve(WIND_A[0][idx], WIND_A[4][idx], TC, 6)
        ly = MathTex("y", font_size=MS, color=UC).move_to(P3(py.box[0] - 0.4, py.Y(0.85)))
        lu = MathTex("u", font_size=MS, color=DC).move_to(P3(pu.box[0] - 0.4, pu.Y(0.7)))
        lr = MathTex("r", font_size=MS, color=GREY_B).move_to(py.p(28.0, R2) + 0.33 * UP)
        llim = Text("u limit", font_size=TS, color=CRIT).move_to(pu.p(26.0, UMAX) + 0.28 * UP)
        lI = Text("integral", font_size=TS, color=CRIT).move_to(pI.p(25.0, 4.0))
        tl = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(pI.box[1] + 0.5, pI.box[2] + 0.35))
        txt = ("The third change is about limits. Real actuators have limits. While the command sits at its limit, the "
               "loop is broken. But the integrator keeps adding up the error.")
        with self.S(txt, cite="FBS §11.4, p. 11-15") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fr), FadeIn(tl), FadeIn(ly), FadeIn(lu)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(lim), FadeIn(llim), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(llim, color=CRIT, scale_factor=1.2), run_time=1.2)

        n8 = np.searchsorted(WIND_0[0][idx], T_SW)
        y0a = py.curve(WIND_0[0][idx][:n8 + 1], WIND_0[2][idx][:n8 + 1], UC, 6)
        u0a = pu.curve(WIND_0[0][idx][:n8 + 1], WIND_0[3][idx][:n8 + 1], DC, 6)
        i0a = pI.curve(WIND_0[0][idx][:n8 + 1], WIND_0[4][idx][:n8 + 1], CRIT, 6)
        stuck = ok(Line(pu.p(T_SW, UMAX + 0.14), pu.p(T_SW + STUCK0, UMAX + 0.14), color=CRIT, stroke_width=8))
        sl = MathTex(rf"\text{{stuck}} \approx {STUCK0:.0f}\ \mathrm{{s}}", font_size=MS, color=CRIT).next_to(stuck, UP, buff=0.1)
        assert sl.get_top()[1] < py.box[2] - 0.05
        txt = ("Watch it. The reference asks for one and a half, but the output can only reach about one point one. The "
               "integral charges up. Then the reference drops to zero point eight. The command stays stuck at the limit "
               "for about eleven more seconds, until the integral unwinds.")
        assert f"{STUCK0:.0f}" == "11"
        with self.S(txt, cite="FBS §11.4, pp. 11-15–11-16 (Example 11.5)") as t:
            T = self.sent_times(t, txt)
            self.play(Create(rr), FadeIn(lr), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(y0a), Create(u0a), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(lI), Create(i0a), run_time=1.5)
            self.at(t, T[3][0])
            self.remove(y0a, i0a, u0a)
            self.add(y0c, i0c, u0c)
            self.play(Create(stuck), FadeIn(sl), run_time=1.5)

        aw = MathTex(r"\dot I = k_i\, e + k_{aw}\,(u_{sat} - v)", font_size=MS, color=TC).move_to(P3(-0.2, -0.45))
        self.fitw(aw, 9.0)
        bg = ok(BackgroundRectangle(aw, color=BG, fill_opacity=1.0, buff=0.12))
        txt = ("Here is the fix. It is called back calculation. Compare the command before and after the limit. Feed that difference back "
               "into the integrator, with a gain k a w. Then the integral stops charging, and the command leaves the limit "
               "as soon as the error changes sign.")
        with self.S(txt, cite="FBS §11.4, pp. 11-16–11-17, Fig. 11.11; p. 11-18") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(bg), Write(aw), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeOut(bg), FadeOut(aw), run_time=0.6)
            self.play(Create(yac), Create(uac), Create(iac), run_time=2.0)

        q = Text("with back calculation: stuck for how long?", font_size=TS, color=TC).move_to(P3(0.2, -2.85))
        self.fitw(q, 10.0)
        with self.S("Time for a quick check. With back calculation, how long does the command stay at the limit?",
                    tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(QPAUSE)

        ans = MathTex(rf"\text{{stuck}} \approx 0\ \mathrm{{s}},\quad \text{{settled after}} \approx {SETA:.0f}\ \mathrm{{s}}"
                      rf"\ \ (\text{{not}}\ {SET0:.0f}\ \mathrm{{s}})", font_size=MS, color=TC).move_to(P3(0.2, -2.8))
        self.fitw(ans, 11.0)
        assert f"{SETA:.0f}" == "6" and f"{SET0:.0f}" == "18"
        txt = ("Not at all. It leaves the limit at once, and settles about six seconds after the drop, instead of "
               "eighteen.")
        with self.S(txt) as t:
            self.play(FadeOut(q), FadeIn(ans), run_time=1.0)
            self.play(Indicate(uac, color=TC, scale_factor=1.02), run_time=1.2)

        note = VGroup(MathTex(r"k_{aw} = \text{a multiple of } k_i", font_size=MS, color=GREY_B),
                      Text("or pause the integrator (notebook: clamping)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2)
        self.fitw(note, CX1 - CX0 - 0.3)
        note.move_to(P3(0, -0.05))
        txt = ("A good choice for k a w is a multiple of k i. Another fix pauses the integrator under a "
               "condition. The notebook uses one of those, called clamping. Either way, the integrator must not wind "
               "up while the actuator is saturated.")
        with self.S(txt, cite="FBS §11.4, p. 11-16; Exercise 11.11, p. 11-26", tone="key") as t:
            self.swap([FadeIn(note)], keep=[hd], rt=1.0)

    # ==================================================================
    # 5 · From s to z
    # ==================================================================
    def ch_discrete(self):
        hd = self.heading("5 · From s to z")
        pl = Plot(-5.6, 5.4, -1.6, 2.2, 0, 6.0, -1.3, 1.3)
        ts = np.linspace(0, 6.0, 400)
        sig = np.sin(1.3 * ts)
        Ts = 0.6
        cont = pl.curve(ts, sig, GREY_B, 5)
        stair = []
        for kk in range(int(6.0 / Ts)):
            t0, t1 = kk * Ts, (kk + 1) * Ts
            v = np.sin(1.3 * t0)
            stair += [pl.p(t0, v), pl.p(t1, v)]
        st = polyline(stair, LC, 7)
        dots = VGroup(*[Dot(pl.p(kk * Ts, np.sin(1.3 * kk * Ts)), radius=0.08, color=LC) for kk in range(int(6.0 / Ts))])
        ok(dots)
        fr = pl.frame()
        tl = MathTex("t", font_size=MS, color=GREY_B).move_to(P3(pl.box[1] + 0.5, pl.box[2] + 0.35))
        Tl = MathTex("T", font_size=MS, color=LC).move_to(pl.p(1.5 * Ts, np.sin(1.3 * Ts)) + 0.75 * UP)
        lag = Text("the hold lags the signal", font_size=TS, color=LC).move_to(P3(0, -2.55))
        txt = ("Flight software runs at a fixed sample time T. It reads the sensor, computes, and holds the output "
               "constant until the next sample. That hold adds phase lag. The lag gets smaller as you sample faster.")
        with self.S(txt, cite="FBS §11.5, p. 11-22; NTRS 19760023114, §1.0, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fr), FadeIn(tl), Create(cont)], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(dots), run_time=1.0)
            self.play(Create(st), FadeIn(Tl), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(lag), run_time=1.0)

        gen = MathTex(r"s = \frac{1}{T}\,\frac{z-1}{\alpha z + 1 - \alpha}", font_size=MT).move_to(P3(0, 1.75))
        names = VGroup(MathTex(r"\alpha = 0", font_size=MS), Text("forward Euler", font_size=TS, color=CRIT),
                       MathTex(r"\alpha = 1", font_size=MS), Text("backward Euler", font_size=TS, color=SC_),
                       MathTex(r"\alpha = 1/2", font_size=MS), Text("Tustin", font_size=TS, color=TC))
        R = 0.95
        cs = [P3(-4.4, -1.15), P3(0.0, -1.15), P3(4.4, -1.15)]
        for i in range(3):
            names[2 * i].move_to(cs[i] + np.array([0, 1.95, 0]))
            names[2 * i + 1].move_to(cs[i] + np.array([0, -1.6, 0]))
        planes = [zplane(c, R) for c in cs]
        txt = ("To turn a controller into code, you rewrite it in terms of z. Forward Euler, backward Euler and Tustin are "
               "three cases of one formula.")
        with self.S(txt, cite="Chen et al., arXiv:2601.09549, §II-A, p. 2, Eq. (7); §II-C, Table I, p. 4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gen)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            for i in range(3):
                self.play(FadeIn(names[2 * i]), FadeIn(planes[i][0]), FadeIn(planes[i][1]), FadeIn(names[2 * i + 1]),
                          run_time=0.8)

        # images of the stable half-plane
        c0 = cs[0]
        hp = ok(Rectangle(width=3.2 * R, height=2.6 * R, stroke_width=0, fill_color=CRIT, fill_opacity=0.35)
                .move_to(c0 + np.array([R - 1.6 * R, 0, 0])))
        ext = ok(Line(c0 + 1.55 * R * LEFT, c0 + 2.2 * R * LEFT, color=GREY_B, stroke_width=4))
        hpe = ok(Line(c0 + np.array([R, -1.3 * R, 0]), c0 + np.array([R, 1.3 * R, 0]), color=CRIT, stroke_width=5))
        cb, rb = disc_of(1.0)
        d1 = ok(Circle(radius=rb * R, color=SC_, stroke_width=5, fill_color=SC_, fill_opacity=0.4).move_to(cs[1] + cb * R * RIGHT))
        ct, rt_ = disc_of(0.5)
        d2 = ok(Circle(radius=rt_ * R, color=TC, stroke_width=5, fill_color=TC, fill_opacity=0.4).move_to(cs[2] + ct * R * RIGHT))
        txt = ("Let's see where each one puts the stable half plane. Forward Euler gives a half plane, and much of it lies "
               "outside the unit circle. Backward Euler gives a small disc inside. And the Tustin method gives exactly the unit disc.")
        with self.S(txt, cite="Chen et al., arXiv:2601.09549, §II-B, pp. 3–4, Eqs. (14)–(15), Fig. 3") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(hp), Create(hpe), FadeIn(ext), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(d1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(d2), run_time=1.2)

        q = MathTex(r"s = -30,\ \ T = 0.1\ \mathrm{s}:\ \ \text{stable?}", font_size=MS, color=LC).move_to(P3(0, 1.75))
        with self.S("Before I show it. Take a fast pole at minus thirty, a sample time of zero point one seconds, and "
                    "forward Euler. Is it still stable?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd] + [m for pp in planes for m in pp] + list(names) + [hp, hpe, ext, d1, d2], rt=1.0)
        self.wait(PAUSE)

        zfe = MathTex(rf"z = 1 + sT = 1 + ({S_FAST:.0f})({T_S}) = {Z_FE:.0f}", font_size=MS, color=CRIT).move_to(P3(0, 1.75))
        # -2 lies outside the small plane: show it at the edge with an arrow
        px = c0 + np.array([Z_FE * R, 0, 0])
        mk = ok(VGroup(Line(px + 0.13 * UL, px + 0.13 * DR, color=LC, stroke_width=7),
                       Line(px + 0.13 * UR, px + 0.13 * DL, color=LC, stroke_width=7)))
        mkl = MathTex(rf"{Z_FE:.0f}", font_size=MS, color=LC).next_to(px, UP, buff=0.45).shift(0.15 * RIGHT)
        txt = ("No. Forward Euler puts z at one, minus thirty times zero point one. That is minus two. That is outside the unit circle. A stable pole has turned into an "
               "unstable one.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(q), FadeIn(zfe), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(mk, scale=0.5), FadeIn(mkl), run_time=1.0)
            self.play(Indicate(mk, color=CRIT, scale_factor=1.5), run_time=1.2)

        zoh = VGroup(Text("zero order hold:", font_size=TS, color=WHITE),
                     MathTex(r"A_d = e^{AT},\quad z = e^{sT}", font_size=MS, color=WHITE)).arrange(RIGHT, buff=0.3)
        zoh.move_to(P3(0, 1.75))
        zcap = Text("exact if u is constant over each step", font_size=TS, color=GREY_B).move_to(P3(0, 0.95))
        tw = VGroup(Text("Tustin bends the frequency axis.", font_size=TS, color=TC),
                    Text("Pre-warp the one frequency that matters.", font_size=TS, color=TC)).arrange(DOWN, buff=0.15)
        self.fitw(tw, CX1 - CX0 - 0.4)
        tw.move_to(P3(0, 0.0))
        sc_, zc_ = P3(-2.6, -1.75), P3(2.6, -1.75)
        Rz = 0.75
        sax = VGroup(ok(Line(sc_ + 1.4 * LEFT, sc_ + 1.4 * RIGHT, color=GREY_B, stroke_width=4)),
                     ok(Line(sc_ + 1.0 * DOWN, sc_ + 1.0 * UP, color=GREY_B, stroke_width=4)))
        zax, zuc = zplane(zc_, Rz)
        pp_ = sc_ + np.array([-0.8, 0.5, 0])
        pz_ = zc_ + Rz * np.exp(-0.5) * np.array([np.cos(1.0), np.sin(1.0), 0])     # illustration only: p = -1 + 2j, T = 0.5
        xs_ = ok(VGroup(Line(pp_ + 0.13 * UL, pp_ + 0.13 * DR, color=LC, stroke_width=6),
                        Line(pp_ + 0.13 * UR, pp_ + 0.13 * DL, color=LC, stroke_width=6)))
        xz_ = ok(VGroup(Line(pz_ + 0.13 * UL, pz_ + 0.13 * DR, color=LC, stroke_width=6),
                        Line(pz_ + 0.13 * UR, pz_ + 0.13 * DL, color=LC, stroke_width=6)))
        lp_ = MathTex("p", font_size=MS, color=LC).next_to(pp_, LEFT, buff=0.2)
        lz_ = MathTex(r"e^{pT}", font_size=MS, color=LC).next_to(pz_, RIGHT, buff=0.55).shift(0.35 * UP)
        mapa = ok(arrow2(sc_ + np.array([1.6, 0.0, 0]), zc_ + np.array([-1.6, 0.0, 0]), WHITE, 5, 0.22))
        sl_ = MathTex("s", font_size=MS, color=GREY_B).move_to(sc_ + np.array([1.25, -0.4, 0]))
        zl_ = MathTex("z", font_size=MS, color=GREY_B).move_to(zc_ + np.array([1.35, -0.4, 0]))
        zpic = VGroup(sax, zax, zuc, xs_, xz_, lp_, lz_, mapa, sl_, zl_)
        txt = ("The zero order hold method is exact when the input is constant over each step. Every pole lands exactly at e to "
               "the power of the pole times T.")
        with self.S(txt, cite="FBS §6.3, pp. 6-27–6-28, Eq. (6.28); §6.2, p. 6-13") as t:
            self.swap([FadeIn(zoh), FadeIn(zcap), FadeIn(zpic)], keep=[hd], rt=1.0)
        txt = ("The Tustin method keeps stability, but it bends the frequency axis, most strongly near the Nyquist frequency. If one "
               "frequency matters, like a resonance, pre warp it.")
        with self.S(txt, cite="Chen et al., arXiv:2601.09549, §I, pp. 1–2, Fig. 1; §II-C, p. 4, Eqs. (16), (19)") as t:
            self.play(FadeIn(tw), run_time=1.2)

        # back to the jet: phase margin vs sample period (NTRS Table 1.2)
        bp = Plot(-5.4, 4.4, -2.2, 1.6, -0.5, 4.5, 0.0, 30.0)
        frb = bp.frame()
        bars = VGroup()
        tlabs = VGroup()
        vlabs = VGroup()
        for i, (tt, pm) in enumerate(zip(NTRS_T, NTRS_PM)):
            x = bp.X(i)
            col = CRIT if i == 4 else (LC if i == 3 else WHITE)
            r_ = ok(Rectangle(width=1.05, height=bp.Y(pm) - bp.box[2], stroke_width=4, color=col,
                              fill_color=col, fill_opacity=0.45).move_to(P3(x, (bp.Y(pm) + bp.box[2]) / 2)))
            bars.add(r_)
            lab_ = Text("analog", font_size=TS, color=GREY_B) if tt == "continuous" else MathTex(tt, font_size=MS, color=GREY_B)
            tlabs.add(lab_.move_to(P3(x, bp.box[2] - 0.4)))
            vlabs.add(MathTex(rf"{pm:.0f}^\circ", font_size=MS, color=col).move_to(P3(x, bp.Y(pm) + 0.35)))
        xl = MathTex(r"T\ [\mathrm{s}]", font_size=MS, color=GREY_B).move_to(P3(bp.box[1] + 1.0, bp.box[2] - 0.4))
        yl = Text("phase margin", font_size=TS, color=GREY_B).move_to(P3(-3.6, 2.35))
        src = Text("jet autopilot study, Table 1.2", font_size=TS, color=GREY_B).move_to(P3(3.2, 2.35))
        self.fitw(src, 6.2)
        txt = ("Back to the jet. As the sample period grew to zero point one seconds, the phase margin fell from about "
               "twenty seven to twenty one degrees. So always check the margin of the discrete loop, with the hold and "
               "the delay included.")
        with self.S(txt, cite="NTRS 19760023114, Table 1.2, p. 13; §1.0, p. 2; FBS §9.6, p. 9-35", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(frb), FadeIn(xl), FadeIn(yl), FadeIn(src)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(b, DOWN), FadeIn(tl_), FadeIn(vl_))
                                    for b, tl_, vl_ in zip(bars, tlabs, vlabs)], lag_ratio=0.3), run_time=2.4)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(bars[4], vlabs[4]), color=CRIT, scale_factor=1.08), run_time=1.2)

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
        # 1: |L| large / small (loop shape)
        c = mid(0)
        pl = Plot(c[0] - 1.7, c[0] + 1.7, c[1] - 0.8, c[1] + 0.8, LW0, LW1, LG0, LG1, logx=True, logy=True)
        w = np.logspace(LW0, LW1, 200)
        g = VGroup(pl.hline(1.0), pl.curve(w, np.abs(L(w)), LC, 5), pl.curve(w, np.abs(1 / (1 + L(w))), SC_, 5))
        out.append(VGroup(g, cap(0, Text("L big low, small high", font_size=TS))))
        # 2: Nyquist with the Ms circle
        c = mid(1)
        k = 0.75
        o = c + np.array([0.7, 0.35, 0])
        wv = np.logspace(-0.45, 2, 600)
        z = L(wv)
        pts = [o + k * np.array([v.real, v.imag, 0]) for v in z]
        pts = [p for p in pts if p[1] > c[1] - 0.95]
        m1 = o + k * LEFT
        g = VGroup(ok(DashedVMobject(Circle(radius=k, color=WHITE, stroke_width=4).move_to(o), num_dashes=30)),
                   polyline(pts, LC, 5), ok(Circle(radius=k * SM, color=SC_, stroke_width=5).move_to(m1)),
                   Dot(m1, radius=0.08, color=CRIT))
        out.append(VGroup(g, cap(1, MathTex(r"GM,\ PM,\ M_s", font_size=MS))))
        # 3: kick vs no kick
        c = mid(2)
        pu = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, 0, T_K, -1.0, 13.0)
        n = len(KICK_E[0])
        idx = np.unique(np.r_[np.arange(0, 300, 4), np.arange(300, n, 80), n - 1])
        g = VGroup(pu.curve(KICK_E[0][idx], KICK_E[3][idx], CRIT, 4), pu.curve(KICK_Y[0][idx], KICK_Y[3][idx], TC, 5))
        out.append(VGroup(g, cap(2, Text("filter D, act on −y", font_size=TS))))
        # 4: windup
        c = mid(3)
        py = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, 0, T_W, 0.0, 1.7)
        n = len(WIND_0[0])
        idx = np.r_[np.arange(0, n, 150), n - 1]
        g = VGroup(py.hline(UMAX, CRIT), py.curve(WIND_0[0][idx], WIND_0[2][idx], UC, 4),
                   py.curve(WIND_A[0][idx], WIND_A[2][idx], TC, 5))
        out.append(VGroup(g, cap(3, Text("stop windup", font_size=TS))))
        # 5: z-plane: Tustin disc and forward Euler
        c = mid(4)
        R = 0.6
        a = c + np.array([-0.8, 0, 0])
        b = c + np.array([0.8, 0, 0])
        g = VGroup(ok(Rectangle(width=1.0, height=1.5, stroke_width=0, fill_color=CRIT, fill_opacity=0.35).move_to(a + 0.1 * LEFT)),
                   ok(DashedVMobject(Circle(radius=R, color=WHITE, stroke_width=4).move_to(a), num_dashes=24)),
                   ok(Circle(radius=R, color=TC, stroke_width=4, fill_color=TC, fill_opacity=0.4).move_to(b)))
        out.append(VGroup(g, cap(4, Text("choose the map", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Make L large where you want tracking, and small where the sensor noise is. Every margin measures how far the curve stays from minus "
               "one, so check both margins and the sensitivity peak. Filter the derivative, and let it act on the "
               "measurement. Stop the integrator from winding up at the limit. And choose the discrete method with care, "
               "then check the margin of the sampled loop.")
        with self.S(txt, cite="FBS §12.3, p. 12-14; §10.3, pp. 10-15–10-17; §11.4–11.5; Chen §II-B; NTRS p. 2",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=LC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=LC),
                     Text("PID, margins, discretize  ·  gnclab check m07.L2", font_size=TX, color=GREY_B),
                     Text("on paper: D3 and D4", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Build the PID class, the margins and the discretize function, and "
                    "run the lesson check. Then derive D three and D four on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
