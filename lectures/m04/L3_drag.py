"""m04.L3 - Atmospheric drag and orbit lifetime (animated lecture).

Built on the approved M01 lectures, M03 L1-L4 and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M04):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the density curve is the course table, the rotation factor, the
  exaggerated-drag spiral, the energy split, the decay history, the lifetimes and the
  uncertainty band are real computations;
- all pictures are flat 2-D sketches; exaggerated shapes are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m04.py, lesson m04 L3): the lecture does not show or say the
decay rate da/dt of a circular orbit (derivation D6), the change of a per revolution (drill
m04.decay), or the closed-form lifetime of a single scale height (derivation D7). It states
only what the lesson's Read section states: the lifetime is roughly H / |da/dt at the start|.
The code below does not contain the closed forms either: da/dt is evaluated as
(da/dE) * (v . a_D), with da/dE taken by a complex-step derivative of a(E) = -mu/(2E). It gives
no drag acceleration in micro-m/s^2 for given inputs (drill m04.drag), no speed relative to
the air in m/s (drill m04.drag: only the lesson's "about 0.5 km/s, about 6 %"), no density
inside a band at a given altitude and no scale height from a density ratio (drills
m04.atmosphere). It does not say whether the notebook's numerical decay is faster or slower
than the analytic rate (a prediction exercise), and its lifetime examples use B = 100 kg/m^2
(the notebook plots B = 20, 50, 150). It names D6, D7, the notebook and "gnclab check m04.L3".

Course conventions (lesson m04 L3): a_D = -(1/2)(rho/B)|v_rel| v_rel, B = m/(C_D A)
(Vallado Eq. 8-28, p. 551), v_rel = v - omega_E x r with omega_E = [0, 0, omega_E] in ECI,
rho(h) = rho0_k exp(-(h - h0_k)/H_k) with the 100-1000 km rows of Vallado Table 8-4,
h = |r| - R (spherical Earth). SI units, mu and R_E as in the lesson, omega_E from Vallado
p. 132. Every cited narration block is listed in L3_drag.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import quad, solve_ivp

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
EC = WHITE                        # total energy, semi-major axis, the satellite
VC = YELLOW                       # velocity, speed, kinetic energy, highlights
DC = ORANGE                       # drag
AC = "#58c4dd"                    # the air: its motion and its density (the course's BLUE accent)
PC = RED                          # potential energy
LC = GREEN                        # lifetimes and decay histories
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
DAY = 86400.0
YEAR = 365.25 * DAY

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (lesson; Vallado constants: 398 600.4418 km^3/s^2)
R_E = 6378137.0                   # m (lesson; Vallado constants: 6378.137 km)
W_E = 7.292115e-5                 # rad/s (Vallado §3.2, p. 132)

# Vallado Table 8-4, rows 100-1000 km (lesson: ATMO_TABLE): h0 (km), rho0 (kg/m^3), H (km)
ATMO = np.array([
    [100, 5.297e-7, 5.877], [110, 9.661e-8, 7.263], [120, 2.438e-8, 9.473], [130, 8.484e-9, 12.636],
    [140, 3.845e-9, 16.149], [150, 2.070e-9, 22.523], [180, 5.464e-10, 29.740], [200, 2.789e-10, 37.105],
    [250, 7.248e-11, 45.546], [300, 2.418e-11, 53.628], [350, 9.518e-12, 53.298], [400, 3.725e-12, 58.515],
    [450, 1.585e-12, 60.828], [500, 6.967e-13, 63.822], [600, 1.454e-13, 71.835], [700, 3.614e-14, 88.667],
    [800, 1.170e-14, 124.64], [900, 5.245e-15, 181.05], [1000, 3.019e-15, 268.00]])
ATMO[:, 0] *= 1e3
ATMO[:, 2] *= 1e3
assert len(ATMO) == 19


def rho(h):
    """Piecewise exponential (Vallado Eq. 8-33 with the course's spherical altitude); below the
    first row use the first row, above the last row the last row (lesson)."""
    k = max(0, int(np.searchsorted(ATMO[:, 0], h, side="right")) - 1)
    h0, r0, H = ATMO[k]
    return r0 * np.exp(-(h - h0) / H)


# the table is (nearly) continuous at the band edges (Table 8-4 caption: H adjusted for that)
_jumps = [abs(rho(ATMO[k + 1, 0] - 1e-6) / ATMO[k + 1, 1] - 1) for k in range(len(ATMO) - 1)]
assert max(_jumps) < 0.05


def a_drag(r, v, B, rotating=True):
    """Vallado Eq. (8-28), p. 551, with B = m/(C_D A) (p. 552), v_rel = v - omega_E x r (p. 552)."""
    vr = v - np.cross([0.0, 0.0, W_E], r) if rotating else v
    return -0.5 * rho(np.linalg.norm(r) - R_E) / B * np.linalg.norm(vr) * vr


def adot(a, B):
    """Decay rate of a circular orbit in non-rotating air, evaluated numerically as
    (da/dE)(E) * (v . a_D): Edot = v . a_D (Vallado Eq. 9-51) and E = -mu/(2a) (p. 676).
    da/dE by complex step: no closed form for da/dt is written in this file (derivation D6)."""
    r = np.array([a, 0.0, 0.0])
    v = np.array([0.0, np.sqrt(MU / a), 0.0])
    edot = v @ a_drag(r, v, B, rotating=False)
    E = -MU / (2 * a)
    hh = 1e-30 * abs(E)
    dadE = (-MU / (2 * (E + 1j * hh))).imag / hh
    return dadE * edot


def lifetime(h0, B, h_end=100e3, k=1.0):
    """Quasi-circular lifetime: integral of da / |da/dt| from a_end to a0 (lesson); k scales
    the density (uncertainty band)."""
    edges = [R_E + x for x in ATMO[:, 0] if h_end < x < h0]
    return quad(lambda a: 1.0 / (k * abs(adot(a, B))), R_E + h_end, R_E + h0, points=edges or None,
                limit=400)[0]


assert adot(R_E + 300e3, 100.0) < 0 and adot(R_E + 300e3, 100.0) < adot(R_E + 600e3, 100.0)   # it sinks, faster when low

# chapter 2: the turning air at 300 km over the equator
R300 = R_E + 300e3
V300 = np.sqrt(MU / R300)
AIR300 = W_E * R300
assert f"{AIR300 / 1e3:.2f}" == "0.49" and 0.45e3 < AIR300 < 0.55e3                 # "about half a km/s"
assert f"{V300 / 1e3:.1f}" == "7.7"
assert round(100 * AIR300 / V300) == 6                                              # "about six percent"
N300 = np.sqrt(MU / R300 ** 3)
assert abs(AIR300 / V300 - W_E / N300) < 1e-15                                     # r w / v = w / n (circular)
QF_EQ = (1 - W_E / N300 * np.cos(0.0)) ** 2
QF_PO = (1 - W_E / N300 * np.cos(90 * D2R)) ** 2
assert f"{QF_EQ:.2f}" == "0.88" and abs(QF_PO - 1) < 1e-12
# the same factor from the vectors: |v_rel|^2 / |v|^2 for the prograde equatorial orbit
_r = np.array([R300, 0, 0])
_v = np.array([0, V300, 0])
_vr = _v - np.cross([0, 0, W_E], _r)
assert abs(_vr @ _vr / (_v @ _v) - QF_EQ) < 1e-12
ARROW_X = 4.0                                                                       # air arrows drawn 4x too long

# chapter 3: the table on a log scale
RATIO = rho(150e3) / rho(1000e3)
assert 6.5e5 < RATIO < 7.0e5 and f"{np.log10(RATIO):.1f}" == "5.8"                 # "almost a million", "nearly six orders"
assert f"{ATMO[0, 2] / 1e3:.0f}" == "6" and f"{ATMO[-1, 2] / 1e3:.0f}" == "268"
H_GRID = np.linspace(100e3, 1000e3, 451)
LOGRHO = np.log10([rho(h) for h in H_GRID])
assert np.all(np.diff(LOGRHO) < 0)                                                  # density always falls
assert -15 < LOGRHO.min() and LOGRHO.max() < -6


# chapter 4: the drag paradox, integrated with drag made much stronger (B = 0.1 kg/m^2), equatorial,
# non-rotating air, from 400 km down to 250 km
B_DEMO = 0.1


def f_cowell(t, y, B):
    r, v = y[:3], y[3:]
    n = np.linalg.norm(r)
    return np.r_[v, -MU * r / n ** 3 + a_drag(r, v, B, rotating=False)]


_a0 = R_E + 400e3


def _hit250(t, y, B):
    return np.linalg.norm(y[:3]) - R_E - 250e3


_hit250.terminal = True
SOL_D = solve_ivp(f_cowell, (0, 40 * 5554.0), np.r_[_a0, 0, 0, 0, np.sqrt(MU / _a0), 0], args=(B_DEMO,),
                  method="DOP853", rtol=1e-10, atol=1e-6, events=_hit250, max_step=20.0, dense_output=True)
assert SOL_D.success and SOL_D.status == 1
T_D = SOL_D.t[-1]
TT_D = np.linspace(0, T_D, 1200)
YY_D = SOL_D.sol(TT_D)
HH_D = (np.linalg.norm(YY_D[:3], axis=0) - R_E) / 1e3
VV_D = np.linalg.norm(YY_D[3:], axis=0) / 1e3
ANG_D = np.unwrap(np.arctan2(YY_D[1], YY_D[0]))
REVS_D = ANG_D[-1] / (2 * np.pi)
assert 4.0 < REVS_D < 5.5                                                           # a few revolutions
assert np.all(np.diff(HH_D) < 1e-6)                                                 # it only sinks
assert f"{VV_D[0]:.2f}" == "7.67" and f"{VV_D[-1]:.2f}" == "7.75"                    # and the speed rises
N_READ = 90                                                                         # readout samples
_vr = np.array([float(f"{x:.2f}") for x in np.interp(np.linspace(0, T_D, N_READ), TT_D, VV_D)])
assert np.all(np.diff(_vr) >= 0)                                                    # the shown speed never drops
# energy split for a small step down (Vallado Eq. 9-52): dPE = 2 dE, dKE = -dE
_da = -1.0
_dE = -MU / (2 * (_a0 + _da)) + MU / (2 * _a0)
_dPE = -MU / (_a0 + _da) + MU / _a0
_dKE = MU / (2 * (_a0 + _da)) - MU / (2 * _a0)
assert _dE < 0 and abs(_dPE / _dE - 2) < 1e-6 and abs(_dKE / _dE + 1) < 1e-6

# chapter 5: a decay history, start 400 km, B = 100 kg/m^2
B_EX = 100.0
H0_EX = 400e3
LIFE = lifetime(H0_EX, B_EX)
LIFE150 = lifetime(H0_EX, B_EX, h_end=150e3)
assert 300 * DAY < LIFE < 320 * DAY and f"{LIFE / DAY:.0f}" == "309"               # "about ten months"
assert (LIFE - LIFE150) < 0.25 * DAY                                                # end altitude hardly matters
T_ABOVE300 = LIFE - lifetime(300e3, B_EX)
assert 0.85 < T_ABOVE300 / LIFE < 0.9                                               # "most of its life near the start"
T_LAST = lifetime(250e3, B_EX)
assert 10 * DAY < T_LAST < 12 * DAY                                                 # the last 150 km: "within days"
K400 = int(np.searchsorted(ATMO[:, 0], H0_EX, side="right")) - 1
H400 = ATMO[K400, 2]
assert f"{H400 / 1e3:.1f}" == "58.5"
ADOT0 = adot(R_E + H0_EX, B_EX)
T_H = H400 / abs(ADOT0)
assert 340 * DAY < T_H < 360 * DAY and 0.8 < LIFE / T_H < 1.0                       # "roughly H / |adot0|"


def _dh(t, y):
    return [adot(R_E + y[0], B_EX)]


def _hit100(t, y):
    return y[0] - 100e3


_hit100.terminal = True
SOL_H = solve_ivp(_dh, (0, 400 * DAY), [H0_EX], method="LSODA", rtol=1e-9, atol=1e-3, events=_hit100,
                  dense_output=True)
assert SOL_H.success and SOL_H.status == 1 and abs(SOL_H.t[-1] / LIFE - 1) < 1e-3    # same lifetime, two ways
TH = np.concatenate([np.linspace(0, 0.9 * SOL_H.t[-1], 300), np.linspace(0.9 * SOL_H.t[-1], SOL_H.t[-1], 200)[1:]])
HH = SOL_H.sol(TH)[0]

# chapter 6: lifetime against start altitude, B = 100 and B = 50, density x1/2 ... x2
HS = np.linspace(300e3, 700e3, 41)
LIFE_Y = np.array([lifetime(h, B_EX) / YEAR for h in HS])
LIFE_Y50 = np.array([lifetime(h, 50.0) / YEAR for h in HS])
assert np.all(np.diff(LIFE_Y) > 0) and np.all(LIFE_Y50 < LIFE_Y)                   # higher lives longer; sail shortens
LO_400, HI_400 = LIFE / 2, LIFE * 2                                                 # density x2, x1/2
assert abs(lifetime(H0_EX, B_EX, k=2.0) / LO_400 - 1) < 1e-9 and abs(lifetime(H0_EX, B_EX, k=0.5) / HI_400 - 1) < 1e-9
assert 4.5 < LO_400 / (30.4375 * DAY) < 5.5                                         # "about five months"
assert 1.6 < HI_400 / YEAR < 1.75                                                   # "about one point seven years"
assert 0.08 < LIFE_Y[0] and LIFE_Y[-1] < 200
L5_ALT = np.interp(np.log10(5.0), np.log10(LIFE_Y), HS)
L25_ALT = np.interp(np.log10(25.0), np.log10(LIFE_Y), HS)
assert 480e3 < L5_ALT < 520e3 and 580e3 < L25_ALT < 620e3


# ----------------------------------------------------------------------------
# drawing helpers (as in M03 / M04 L1)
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


def sun_disc(c, r):
    d = Circle(radius=r, color=YELLOW, stroke_width=4, fill_color=YELLOW, fill_opacity=0.85).move_to(c)
    d.audit_ok = True
    return d


def gw_line(c, R, th):
    """A meridian seen from above the north pole: a line from the centre to the rim."""
    g = VGroup(Line(c, c + R * dirv(th), color=YELLOW, stroke_width=6), Dot(c + R * dirv(th), radius=0.1, color=YELLOW))
    for m in g:
        m.audit_ok = True
    return g


def satellite(c, s=0.5):
    body = Square(side_length=s, color=WHITE, stroke_width=5, fill_color="#13253d", fill_opacity=1).move_to(c)
    body.audit_ok = True
    return body


class Plot:
    """A simple 2-D plot frame: maps data (x, y) to scene points; grey axes with a few ticks."""

    def __init__(self, box, xlim, ylim, xticks=(), yticks=(), xlab=None, ylab=None):
        self.x0, self.x1, self.y0, self.y1 = box
        self.xl, self.yl = xlim, ylim
        g = VGroup()
        g.add(ok(arrow2([self.x0, self.y0, 0], [self.x1 + 0.35, self.y0, 0], GREY_B, 5, 0.2)))
        g.add(ok(arrow2([self.x0, self.y0, 0], [self.x0, self.y1 + 0.35, 0], GREY_B, 5, 0.2)))
        for xv, tex in xticks:
            p = self.P(xv, ylim[0])
            g.add(ok(Line(p + 0.12 * DOWN, p + 0.12 * UP, color=GREY_B, stroke_width=4)))
            g.add(MathTex(tex, font_size=MS, color=GREY_B).next_to(p, DOWN, buff=0.2))
        for yv, tex in yticks:
            p = self.P(xlim[0], yv)
            g.add(ok(Line(p + 0.12 * LEFT, p + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            g.add(MathTex(tex, font_size=MS, color=GREY_B).next_to(p, LEFT, buff=0.2))
        self.axes = g

    def P(self, x, y):
        return np.array([self.x0 + (self.x1 - self.x0) * (x - self.xl[0]) / (self.xl[1] - self.xl[0]),
                         self.y0 + (self.y1 - self.y0) * (y - self.yl[0]) / (self.yl[1] - self.yl[0]), 0.0])

    def curve(self, xs, ys, color, sw=6):
        return polyline([self.P(x, y) for x, y in zip(xs, ys)], color, sw)


class Lecture(LectureScene):
    lecture_id = "m04.L3"
    title = "Atmospheric drag and orbit lifetime"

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
        self.ch_force()
        self.ch_air()
        self.ch_atmo()
        self.ch_paradox()
        self.ch_life()
        self.ch_range()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def atmo_plot(self):
        pl = Plot((-5.2, -0.95, -1.75, 2.05), (-15.0, -6.0), (100.0, 1000.0),
                  xticks=[(-14, r"10^{-14}"), (-11, r"10^{-11}"), (-8, r"10^{-8}")],
                  yticks=[(200, "200"), (600, "600"), (1000, "1000")])
        ylab = Text("altitude, km", font_size=TS, color=GREY_B).next_to(pl.P(-15, 1000) + 0.35 * UP, RIGHT, buff=0.25)
        xlab = Text("density, kg/m³ (log scale)", font_size=TS, color=GREY_B).move_to([(pl.x0 + pl.x1) / 2, -2.85, 0])
        self.fitw(xlab, 5.6)
        crv = pl.curve(LOGRHO, H_GRID / 1e3, AC, 6)
        dots = VGroup(*[Dot(pl.P(np.log10(r0), h0 / 1e3), radius=0.06, color=AC) for h0, r0, _ in ATMO])
        return pl, ylab, xlab, crv, dots

    def life_plot(self):
        """Lifetime against start altitude (log years), B = 100."""
        pl = Plot((-5.0, 1.0, -1.85, 2.0), (300.0, 700.0), (-1.3, 2.3),
                  xticks=[(300, "300"), (500, "500"), (700, "700")],
                  yticks=[(-1, "0.1"), (0, "1"), (1, "10"), (2, "100")])
        xlab = Text("start altitude, km", font_size=TS, color=GREY_B).move_to([(pl.x0 + pl.x1) / 2, -2.85, 0])
        ylab = Text("lifetime, years (log)", font_size=TS, color=GREY_B).move_to([pl.x0 + 0.9, 2.6, 0])
        crv = pl.curve(HS / 1e3, np.log10(LIFE_Y), LC, 7)
        lo = [pl.P(h / 1e3, np.log10(y / 2)) for h, y in zip(HS, LIFE_Y)]
        hi = [pl.P(h / 1e3, np.log10(y * 2)) for h, y in zip(HS, LIFE_Y)]
        band = Polygon(*(lo + hi[::-1]), stroke_width=0, fill_color=LC, fill_opacity=0.28)
        band.audit_ok = True
        return pl, xlab, ylab, crv, band

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 4 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        c = np.array([-3.6, -0.45, 0])
        Rd = 1.35
        earth = earth_disc(c, Rd)
        th = np.linspace(0, 3.2 * 2 * np.pi, 400)
        rr = Rd + 1.05 * (1 - th / th[-1]) ** 0.6 + 0.02
        spiral = polyline([c + r_ * np.array([np.cos(t_ + 1.2), np.sin(t_ + 1.2), 0]) for r_, t_ in zip(rr, th)], DC, 5)
        end = Dot(spiral.get_end(), radius=0.12, color=DC)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([c[0], 2.45, 0])
        info = VGroup(Text("Skylab · reentry 11 July 1979", font_size=TX, color=WHITE),
                      Text("last few orbits: not predictable", font_size=TS, color=DC),
                      Text("remote Australian impact: luck", font_size=TS, color=DC)).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(info, 7.2)
        info.move_to([2.85, 0.6, 0])
        txt = ("Welcome to lesson three of Module four. More than forty years ago, the space station Skylab reentered the "
               "atmosphere. The course textbook says that its last few orbits could not be predicted accurately. It came "
               "down in a remote part of Australia. That was luck.")
        with self.S(txt, cite="Vallado §10.10.2, p. 833; §11.2, p. 851; §9.6.2, p. 678") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), FadeIn(sk), FadeIn(info[0]), run_time=1.0)
            self.play(Create(spiral), run_time=2.2, rate_func=linear)
            self.play(FadeIn(end), run_time=0.4)
            self.at(t, T[2][0])
            self.play(FadeIn(info[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(info[2]), run_time=0.8)

        why = VGroup(Text("drag depends on the density", font_size=TS, color=AC),
                     Text("and the density is hard to know", font_size=TS, color=AC)).arrange(DOWN, buff=0.15)
        self.fitw(why, 7.2)
        why.move_to([2.85, -1.75, 0])
        assert why.get_top()[1] < info.get_bottom()[1] - 0.25
        txt = ("Why is that so hard? Drag depends on the air density, and the density is perhaps the most difficult "
               "parameter to determine. This lecture shows you how drag works, and how far you can trust a lifetime.")
        with self.S(txt, cite="Vallado §8.6.2, pp. 551–552") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(why), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(spiral, color=DC, scale_factor=1.03), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module four, lesson three. In lesson two, J two left the mean semi-major axis alone. Drag does "
               "not. Lesson four then reads two line element sets, which carry a drag term of their own.")
        with self.S(txt, cite="Vallado §9.6.1, p. 656; §2.4.1, p. 106") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M04 L2 -------------------------------------------------------
        h_back = band_title("From lesson 2")
        th3 = self.l2_thumbs()
        txt = ("First, a short look back. Under J two, the elements wiggle, but the mean semi-major axis does not drift. "
               "The node does drift, and a Sun synchronous orbit turns it with the Sun. At the critical inclination, the "
               "perigee does not drift.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 656, 660; §11.4.1, p. 863") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th3[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ compute drag with an exponential atmosphere", font_size=MS),
            Tex(r"2 $\,\cdot\,$ explain why drag shrinks the orbit and speeds it up", font_size=MS),
            Tex(r"3 $\,\cdot\,$ estimate the orbit lifetime, as a range", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, compute the drag force, using the course atmosphere. Second, explain "
               "why drag shrinks the orbit, and speeds the satellite up. Third, estimate the orbit lifetime, as a range.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The drag force", "Air that turns with the Earth", "A thin, exponential atmosphere",
                        "Energy and the drag paradox", "How long does it live?", "Give a range", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.4)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: osculating a wiggles, the mean stays flat
        m = mid(0)
        xs = np.linspace(-1.6, 1.6, 200)
        g = VGroup(polyline([m + np.array([x, 0.35 * np.sin(2 * np.pi * 3 * (x + 1.6) / 3.2), 0]) for x in xs], VC, 5),
                   dashed(m + 1.7 * LEFT, m + 1.7 * RIGHT, WHITE, 5))
        out.append(VGroup(g, cap(0, Text("mean a: no drift", font_size=TS))))
        # 2: the node line keeps its angle to the Sun
        m = mid(1)
        sc = m + np.array([-1.35, -0.6, 0])
        g = VGroup(sun_disc(sc, 0.32))
        for ang in (15, 40, 65):
            ep = sc + 2.2 * dirv(ang)
            g.add(earth_disc(ep, 0.16))
            g.add(ok(Line(ep - 0.45 * dirv(ang + 90), ep + 0.45 * dirv(ang + 90), color=AC, stroke_width=5)))
        out.append(VGroup(g, cap(1, VGroup(Text("node turns", font_size=TS), Text("with the Sun", font_size=TS)).arrange(DOWN, buff=0.12))))
        # 3: critical inclination: the line of apsides stays
        m = mid(2)
        F = m + np.array([0.55, 0, 0])
        pts = [F + 0.6 / (1 + 0.6 * np.cos(u)) * np.array([np.cos(u), np.sin(u), 0]) * 1.6 for u in np.linspace(0, 2 * np.pi, 121)]
        g = VGroup(polyline(pts, GREY_B, 4), earth_disc(F, 0.15),
                   ok(Line(F + 0.62 * RIGHT, F + 2.45 * LEFT, color=VC, stroke_width=5)))
        g.move_to(m)
        out.append(VGroup(g, cap(2, VGroup(MathTex(r"i = 63.4^\circ", font_size=MS), Text("perigee stays", font_size=TS)).arrange(DOWN, buff=0.12))))
        return out

    # ==================================================================
    # 1 · The drag force
    # ==================================================================
    def ch_force(self):
        hd = self.heading("1 · The drag force")
        c = np.array([LX + 0.2, 0.25, 0])
        sat = satellite(c, 1.0)
        face = ok(Line(c + np.array([0.5, -0.5, 0]), c + np.array([0.5, 0.5, 0]), color=WHITE, stroke_width=12))
        rng = np.random.default_rng(3)
        P0 = np.c_[rng.uniform(CX0 + 0.3, LBOX[1] - 0.3, 70), rng.uniform(-2.6, 2.4, 70), np.zeros(70)]
        P0 = P0[np.linalg.norm(P0[:, :2] - c[:2], axis=1) > 0.95]
        flow = ValueTracker(0.0)
        span = (LBOX[1] - 0.3) - (CX0 + 0.3)

        def air():
            s = flow.get_value()
            g = VGroup()
            for p in P0:
                x = (p[0] - (CX0 + 0.3) - s) % span + CX0 + 0.3
                g.add(Dot([x, p[1], 0], radius=0.045, color=GREY_B, fill_opacity=0.55))
            return g
        gas = always_redraw(air)
        vr = ok(arrow2(c + 0.6 * RIGHT, c + 2.3 * RIGHT, VC, 7, 0.26))
        vrl = MathTex(r"\mathbf v_{\text{rel}}", font_size=MS, color=VC).next_to(vr, UP, buff=0.15)
        ad = ok(arrow2(c + 0.6 * LEFT, c + 2.1 * LEFT, DC, 8, 0.28))
        adl = MathTex(r"\mathbf a_D", font_size=MS, color=DC).next_to(ad, UP, buff=0.15)
        al = MathTex(r"A", font_size=MS, color=WHITE).move_to(c + np.array([0.85, -0.85, 0]))
        wind = Text("air streams past", font_size=TS, color=GREY_B).move_to([LX, -2.7, 0])
        self.fitw(wind, LBOX[1] - LBOX[0] - 0.4)
        txt = ("Your satellite flies through a very thin gas. The air particles hold it back. The drag always points "
               "against the velocity relative to the air.")
        with self.S(txt, cite="Vallado §8.6.2, pp. 551–552") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(gas), FadeIn(sat), FadeIn(wind)], rt=1.0)
            self.play(flow.animate.set_value(1.2), run_time=max(1.0, T[1][0] - (self.renderer.time - t.start)),
                      rate_func=linear)
            self.play(flow.animate.set_value(2.4), GrowArrow(vr), FadeIn(vrl), run_time=1.2, rate_func=linear)
            self.at(t, T[2][0])
            self.play(flow.animate.set_value(4.4), GrowArrow(ad), FadeIn(adl), run_time=max(1.5, t.remaining - 0.3),
                      rate_func=linear)
        gas.clear_updaters()

        eq = MathTex(r"\mathbf a_D", r"= -\frac12\,\frac{\rho}{B}", r"\,\|\mathbf v_{\text{rel}}\|", r"\,\mathbf v_{\text{rel}}",
                     font_size=MT)
        eq[0].set_color(DC)
        eq[3].set_color(VC)
        self.fitw(eq, RW - 0.2)
        eq.move_to([RX, 1.9, 0])
        txt = ("The drag acceleration is minus one half, times rho over B, times the relative speed, times the relative "
               "velocity.")
        with self.S(txt, cite="Vallado §8.6.2, p. 551, Eq. (8-28)") as t:
            self.seq(t, [(Write(eq[0]), 0.6), (Write(eq[1]), 1.2), (Write(eq[2]), 1.0), (Write(eq[3]), 0.8)])

        pw = MathTex(r"\text{drag} \propto \rho\, v_{\text{rel}}^2", font_size=MT, color=DC).move_to([RX, 0.55, 0])
        txt = "In plain words, drag grows with the air density, and with the square of the speed."
        with self.S(txt, tone="plain", cite="Vallado §8.6.2, p. 551, Eq. (8-28)") as t:
            self.play(FadeIn(pw), run_time=1.0)
            self.play(Indicate(eq[1], color=WHITE, scale_factor=1.1), run_time=1.2)

        bdef = MathTex(r"B = \frac{m}{C_D\,A}", font_size=MT).move_to([RX - 1.35, 0.4, 0])
        cd = MathTex(r"C_D \approx 2.2", font_size=MS).move_to([RX + 1.75, 0.4, 0])
        aface = Text("A: area facing the flow", font_size=TS, color=WHITE)
        self.fitw(aface, RW - 0.3)
        aface.move_to([RX, -0.7, 0])
        att = Text("so A depends on the attitude", font_size=TS, color=GREY_B)
        self.fitw(att, RW - 0.3)
        att.move_to([RX, -1.3, 0])
        txt = ("B is the ballistic coefficient. It is the mass, over the drag coefficient times the area. For "
               "satellites, the drag coefficient is often near two point two. The area is the one that faces the flow, "
               "so it depends on the attitude.")
        with self.S(txt, cite="Vallado §8.6.2, pp. 551–552") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bdef)], keep=[hd, sat, vr, vrl, ad, adl, eq, gas, wind], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(cd), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Create(face), FadeIn(al), FadeIn(aface), run_time=1.0)
            self.play(FadeIn(att), run_time=0.8)

        q = MathTex(r"\frac{C_D\,A}{m}\ \text{large:}\ \ ?", font_size=MT, color=VC).move_to([RX, -2.5, 0])
        with self.S("Time for a quick check. Another team gives drag coefficient times area, over mass. Is a large "
                    "value good news?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.9)
        self.wait(QPAUSE)

        a1 = MathTex(r"B\ \text{large} \;\Rightarrow\; \text{little drag}", font_size=MS, color=WHITE)
        a2 = MathTex(r"\frac{C_D\,A}{m}\ \text{large} \;\Rightarrow\; \text{much drag}", font_size=MS, color=DC)
        ans = VGroup(a1, a2).arrange(DOWN, buff=0.4)
        self.fitw(ans, RW - 0.3)
        ans.move_to([RX, -1.45, 0])
        txt = ("No. That is one over B, so a large value means a lot of drag. Many organizations use this inverse.")
        with self.S(txt, cite="Vallado §8.6.2, p. 552") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(a1)], keep=[hd, sat, face, al, vr, vrl, ad, adl, eq, bdef, cd, gas, wind], rt=0.9)
            self.play(FadeIn(a2), run_time=0.9)
            with self.key_after(t, "A large B means little drag. Always check which form is in use.",
                                cite="Vallado §8.6.2, p. 552") as t2:
                self.seq(t2, [(Indicate(a1, color=WHITE, scale_factor=1.08), 1.5)])

    # ==================================================================
    # 2 · Air that turns with the Earth
    # ==================================================================
    def ch_air(self):
        hd = self.heading("2 · Air that turns with the Earth")
        c = np.array([LX - 0.85, -0.35, 0])
        Rd, Ro = 1.2, 2.1
        spin = ValueTracker(0.0)
        earth = earth_disc(c, Rd)
        mer = always_redraw(lambda: gw_line(c, Rd, 30 + spin.get_value()))
        orb = ok(DashedVMobject(Circle(radius=Ro, color=GREY_B, stroke_width=4).move_to(c), num_dashes=56))
        L_V = 2.3
        L_AIR = L_V * AIR300 / V300 * ARROW_X
        airs = VGroup()
        for ang in (45, 90, 135, 180, 225, 270, 315):
            p = c + Ro * dirv(ang)
            airs.add(ok(arrow2(p, p + L_AIR * dirv(ang + 90), AC, 6, 0.18)))
        sp = c + Ro * RIGHT
        sat = Dot(sp, radius=0.13, color=WHITE)
        va = ok(arrow2(sp, sp + L_V * UP, VC, 7, 0.26))
        vl = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(va.get_end(), LEFT, buff=0.2)
        xr = sp + 0.6 * RIGHT
        aa = ok(arrow2(xr, xr + L_AIR * UP, AC, 7, 0.2))
        al = MathTex(r"\boldsymbol\omega_E\times\mathbf r", font_size=MS, color=AC).next_to(aa, RIGHT, buff=0.12)
        airg = VGroup(aa, al)
        rel = ok(arrow2(xr, xr + (L_V - L_AIR) * UP, WHITE, 7, 0.26))
        rl = MathTex(r"\mathbf v_{\text{rel}}", font_size=MS, color=WHITE).next_to(rel, RIGHT, buff=0.12).shift(0.5 * DOWN)
        view = Text("view from above the pole", font_size=TS, color=GREY_B)
        self.fitw(view, LBOX[1] - LBOX[0] - 0.4)
        view.move_to([LX, 2.45, 0])
        exa = Text("air arrows 4× too long", font_size=TS, color=GREY_B)
        self.fitw(exa, LBOX[1] - LBOX[0] - 0.4)
        exa.move_to([LX, -2.85, 0])

        eq = MathTex(r"\mathbf v_{\text{rel}} = \mathbf v - \boldsymbol\omega_E\times\mathbf r", font_size=MT).move_to([RX, 1.9, 0])
        om = MathTex(r"\boldsymbol\omega_E = [0,\ 0,\ \omega_E]^T", font_size=MS, color=AC).move_to([RX, 0.85, 0])
        txt = ("The air is not at rest. Roughly, the atmosphere turns with the Earth. So drag uses your velocity relative "
               "to the air. You subtract omega cross r from v.")
        with self.S(txt, cite="Vallado §8.6.2, p. 552") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(mer), FadeIn(orb), FadeIn(view), FadeIn(sat)], rt=1.0)
            self.play(spin.animate.set_value(40), LaggedStart(*[GrowArrow(a) for a in airs], lag_ratio=0.15),
                      run_time=2.0, rate_func=linear)
            self.at(t, T[2][0])
            self.play(Write(eq), spin.animate.set_value(70), run_time=1.6, rate_func=linear)
            self.play(FadeIn(om), spin.animate.set_value(90), run_time=1.0, rate_func=linear)
        mer.clear_updaters()

        nums = VGroup(Text("300 km, over the equator:", font_size=TX),
                      MathTex(rf"\omega_E\, r \approx {AIR300 / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=AC),
                      MathTex(rf"v \approx {V300 / 1e3:.1f}\ \mathrm{{km/s}}\ \ (\approx {100 * AIR300 / V300:.0f}\,\%)",
                              font_size=MS, color=VC)).arrange(DOWN, buff=0.3)
        self.fitw(nums, RW - 0.3)
        nums.move_to([RX, -1.05, 0])
        txt = ("Let's put in numbers, three hundred kilometers above the equator. The air moves east at about half a "
               "kilometer per second. That is about six percent of your orbital speed.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nums[0]), GrowArrow(va), FadeIn(vl), FadeIn(exa)],
                      keep=[hd, earth, mer, orb, view, sat, airs, eq, om], rt=0.9)
            self.at(t, T[1][0])
            self.play(GrowArrow(aa), FadeIn(al), FadeIn(nums[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[2]), run_time=0.9)

        q = Text("prograde: drag up or down?", font_size=TS, color=VC)
        self.fitw(q, RW - 0.3)
        q.move_to([RX, -2.6, 0])
        with self.S("Before I show it. Your orbit is prograde. Does the turning air raise drag, or lower it?",
                    tone="question") as t:
            self.play(FadeIn(q), run_time=0.9)
        self.wait(PAUSE)

        qf = MathTex(r"\Big(1 - \frac{\omega_E}{n}\cos i\Big)^2", font_size=MT).move_to([RX, -0.1, 0])
        qv = MathTex(rf"i = 0^\circ:\ \approx {QF_EQ:.2f}", font_size=MS, color=WHITE).move_to([RX, -1.5, 0])
        fac = Text("rotation factor of the drag", font_size=TS, color=GREY_B)
        self.fitw(fac, RW - 0.3)
        fac.move_to([RX, 0.95, 0])
        txt = ("It lowers it. The air moves along with you, so the relative speed is smaller. For a circular orbit, the "
               "textbook's rotation factor is one minus the Earth's rate over the orbit rate, times the cosine of the "
               "inclination, all squared. "
               "Here it is about zero point eight eight.")
        with self.S(txt, cite="Vallado §9.6.2, p. 675; lesson m04 L3 (circular: rω/v = ω/n)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(rel), FadeIn(rl), airg.animate.shift((L_V - L_AIR) * UP)],
                      keep=[hd, earth, mer, orb, view, sat, airs, va, vl, aa, al, airg, exa, eq], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(fac), Write(qf), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(qv), run_time=0.9)

        qp = MathTex(r"i = 90^\circ:\ \cos i = 0\ \Rightarrow\ 1", font_size=MS, color=WHITE).move_to([RX, -2.5, 0])
        self.fitw(qp, RW - 0.3)
        txt = ("For a polar orbit, the cosine is zero, so the factor is one. In reality, the air higher up lags a little "
               "behind the Earth, and winds come on top. We ignore both.")
        with self.S(txt, cite="Vallado §9.6.2, p. 675; §8.6.2, p. 552") as t:
            self.play(FadeIn(qp), run_time=1.0)
            with self.key_after(t, "Use the velocity relative to the turning air. For a prograde orbit, it lowers the drag.",
                                cite="Vallado §8.6.2, p. 552; §9.6.2, p. 675") as t2:
                self.seq(t2, [(Indicate(rel, color=WHITE, scale_factor=1.08), 1.5)])

    # ==================================================================
    # 3 · A thin, exponential atmosphere
    # ==================================================================
    def ch_atmo(self):
        hd = self.heading("3 · A thin, exponential atmosphere")
        eq = MathTex(r"\rho(h) = \rho_{0,k}\,", r"\exp\!\Big(-\frac{h - h_{0,k}}{H_k}\Big)", font_size=MT)
        self.fitw(eq, RW - 0.2)
        eq.move_to([RX, 1.9, 0])
        band = MathTex(r"h_{0,k} \le h < h_{0,k+1}", font_size=MS, color=GREY_B).move_to([RX, 0.75, 0])
        hk = Text("H: the scale height", font_size=TS, color=AC).move_to([RX, -0.2, 0])
        txt = ("How dense is the air up there? The course uses a simple model. In each altitude band, the density falls "
               "exponentially, with its own scale height, H.")
        with self.S(txt, cite="Vallado §8.6.2, pp. 565–567, Eq. (8-33), Table 8-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[2][0])
            self.play(Write(eq), run_time=1.8)
            self.play(FadeIn(band), run_time=0.8)
            self.play(FadeIn(hk), run_time=0.8)

        e1 = MathTex(r"h = h_0 + H:\quad \rho = \rho_0 / e", font_size=MS, color=AC)
        self.fitw(e1, RW - 0.3)
        e1.move_to([RX, -1.25, 0])
        txt = "In plain words, go up by one scale height, and the density drops by a factor e."
        with self.S(txt, tone="plain", cite="Vallado §8.6.2, p. 565, Eq. (8-33)") as t:
            self.play(Indicate(eq[1], color=AC, scale_factor=1.06), run_time=1.2)
            self.play(FadeIn(e1), run_time=1.0)

        pl, ylab, xlab, crv, dots = self.atmo_plot()
        src = VGroup(Text("table: Vallado Table 8-4", font_size=TS, color=GREY_B),
                     Text("100 to 1000 km (CIRA-72)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        self.fitw(src, RW - 0.3)
        src.move_to([RX, -2.45, 0])
        txt = ("The numbers come from a table in the textbook, which calls it a very simple approach for general "
               "studies. Here it is on a log scale. The lines are almost straight, with a slope that changes band by band.")
        with self.S(txt, cite="Vallado §8.6.2, p. 567, Table 8-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl.axes), FadeIn(ylab), FadeIn(xlab), FadeIn(src)], keep=[hd, eq], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(crv), run_time=2.2, rate_func=linear)
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.08), run_time=1.5)

        qlab = MathTex(r"1000\ \mathrm{km} \to 150\ \mathrm{km}", font_size=MS, color=VC).move_to([RX, 0.85, 0])
        q = MathTex(r"\rho\ \times\ ?", font_size=MT, color=VC).move_to([RX, -0.05, 0])
        hs = VGroup(MathTex(rf"100\ \mathrm{{km}}:\ H \approx {ATMO[0, 2] / 1e3:.0f}\ \mathrm{{km}}", font_size=MS, color=AC),
                    MathTex(rf"1000\ \mathrm{{km}}:\ H = {ATMO[-1, 2] / 1e3:.0f}\ \mathrm{{km}}", font_size=MS, color=AC)
                    ).arrange(DOWN, buff=0.35)
        self.fitw(hs, RW - 0.3)
        hs.move_to([RX, 0.3, 0])
        lo_d, hi_d = dots[0], dots[-1]
        txt = ("Look at the scale heights. Near one hundred kilometers, H is only about six kilometers. At the top "
               "of the table, it is two hundred sixty eight kilometers.")
        with self.S(txt, cite="Vallado §8.6.2, p. 567, Table 8-4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(hs[0]), Indicate(lo_d, color=WHITE, scale_factor=2.0), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(hs[1]), Indicate(hi_d, color=WHITE, scale_factor=2.0), run_time=1.2)
        with self.S("So the density falls fast down low, and slowly higher up.",
                    cite="Vallado §8.6.2, p. 567, Table 8-4") as t:
            self.play(Indicate(crv, color=WHITE, scale_factor=1.02), run_time=1.5)

        with self.S("Before I show it. From a thousand kilometers down to a hundred fifty, how much denser is the air?",
                    tone="question") as t:
            self.swap([FadeIn(qlab), FadeIn(q)], keep=[hd, eq, pl.axes, ylab, xlab, crv, dots, src], rt=0.9)
        self.wait(PAUSE)

        p_hi = pl.P(np.log10(rho(1000e3)), 1000)
        p_lo = pl.P(np.log10(rho(150e3)), 150)
        u_hl = (p_lo - p_hi) / np.linalg.norm(p_lo - p_hi)      # chord from 1000 km to 150 km
        mk = VGroup(Dot(p_hi, radius=0.12, color=VC), Dot(p_lo, radius=0.12, color=VC),
                    ok(arrow2(p_hi + 0.2 * u_hl, p_lo - 0.2 * u_hl, VC, 6, 0.22)))
        ans = MathTex(rf"\rho\ \times {RATIO / 1e5:.1f}\cdot 10^{{5}}", font_size=MT, color=VC)
        ans.move_to([RX, -0.05, 0])
        ans2 = Text("almost a million times", font_size=TS, color=VC)
        self.fitw(ans2, RW - 0.3)
        ans2.move_to([RX, -0.95, 0])
        txt = ("Almost a million times. That is nearly six orders of magnitude. So drag is weak high up, and it grows "
               "fast as the orbit sinks.")
        with self.S(txt, cite="Vallado §8.6.2, p. 567, Table 8-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(mk[0]), FadeIn(mk[1]), Create(mk[2]), ReplacementTransform(q, ans)],
                      keep=[hd, eq, pl.axes, ylab, xlab, crv, dots, src, q, qlab], rt=1.2)
            self.play(FadeIn(ans2), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Indicate(crv, color=AC, scale_factor=1.02), run_time=1.5)

        real = VGroup(Text("real density depends on:", font_size=TS, color=GREY_B),
                      Text("solar flux (F10.7)", font_size=TS, color=VC),
                      Text("geomagnetic activity (Ap)", font_size=TS, color=VC),
                      Text("local time, latitude, season", font_size=TS, color=VC),
                      Text("NRLMSIS-00, JB-08, DTM", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(real, RW - 0.3)
        real.move_to([RX, -0.1, 0])
        txt = ("The real air is far more complex. Its density depends on the solar flux, on geomagnetic activity, and on "
               "local time, latitude and season. Real models capture this, with many more inputs.")
        with self.S(txt, cite="Vallado §8.6.2, pp. 553–556, 560, 566, Fig. 8-16") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(real[0])], keep=[hd, pl.axes, ylab, xlab, crv, dots, mk], rt=0.9)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(r) for r in real[1:4]], lag_ratio=0.5), run_time=2.4)
            self.at(t, T[2][0])
            self.play(FadeIn(real[4]), run_time=0.8)
            with self.key_after(t, "The density falls exponentially with height. So drag matters most for low orbits.",
                                cite="Vallado §8.6.2, pp. 551, 565, Eq. (8-33)") as t2:
                self.seq(t2, [(Indicate(crv, color=AC, scale_factor=1.02), 1.5)])

    # ==================================================================
    # 4 · Energy and the drag paradox
    # ==================================================================
    def ch_paradox(self):
        hd = self.heading("4 · Energy and the drag paradox")
        c = np.array([LX + 0.3, -0.9, 0])
        Rd = 1.25
        earth = earth_disc(c, Rd)
        arc = ok(Arc(radius=2.4, start_angle=20 * D2R, angle=140 * D2R, arc_center=c, color=GREY_B, stroke_width=4))
        sp = c + 2.4 * dirv(90)
        sat = Dot(sp, radius=0.13, color=WHITE)
        va = ok(arrow2(sp, sp + 1.7 * LEFT, VC, 7, 0.26))
        vl = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(va.get_end(), UP, buff=0.2)
        ad = ok(arrow2(sp, sp + 1.1 * RIGHT, DC, 8, 0.26))
        adl = MathTex(r"\mathbf a_D", font_size=MS, color=DC).next_to(ad.get_end(), UP, buff=0.2)
        ed = MathTex(r"\dot E = \mathbf v\cdot\mathbf a_D", r"\; < 0", font_size=MT).move_to([RX, 1.9, 0])
        ed[1].set_color(DC)
        chk = Text("in your code: a clean check", font_size=TS, color=GREY_B)
        self.fitw(chk, RW - 0.3)
        chk.move_to([RX, 1.0, 0])
        txt = ("Drag does negative work. The energy changes at the rate of the velocity, dotted with the drag "
               "acceleration. That rate is negative. Drag mainly changes the semi-major axis and the eccentricity. In your "
               "code, the energy rate is a clean check of the force model.")
        with self.S(txt, cite="Vallado §9.6.2, p. 676, Eq. (9-51); §8.6.2, p. 551") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(arc), FadeIn(sat), GrowArrow(va), FadeIn(vl)], rt=1.0)
            self.play(GrowArrow(ad), FadeIn(adl), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Write(ed), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(chk), run_time=0.8)

        ee = MathTex(r"E = -\frac{\mu}{2a}", font_size=MT, color=EC).move_to([RX - 1.3, -0.4, 0])
        imp = MathTex(r"E\downarrow\ \Rightarrow\ a\downarrow", font_size=MT, color=EC).move_to([RX + 1.6, -0.4, 0])
        small = ok(DashedVMobject(Arc(radius=2.0, start_angle=20 * D2R, angle=140 * D2R, arc_center=c, color=EC,
                                      stroke_width=5), num_dashes=24))
        txt = ("For a near circular orbit, the energy is minus mu over two a. Less energy means a smaller a. The orbit "
               "shrinks.")
        with self.S(txt, cite="Vallado §9.6.2, p. 676") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ee), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(imp), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Create(small), run_time=1.2)

        q = Text("drag pushes back: slower?", font_size=TX, color=VC)
        self.fitw(q, RW - 0.3)
        q.move_to([RX, -1.6, 0])
        with self.S("Before I show it. Drag pushes backward. Does the satellite slow down?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.9)
        self.wait(PAUSE)

        # the integrated spiral (drag exaggerated, height not to scale)
        cs = np.array([LX + 0.1, -0.3, 0])
        Re = 0.9
        R250, R400 = 1.35, 2.45                 # drawn radii at 250 and 400 km (height not to scale)
        kh = (R400 - R250) / 150.0             # per km (HH_D is in km)

        def rad(h_km):
            return R250 + kh * (h_km - 250.0)
        assert Re + 0.3 < rad(HH_D.min()) and abs(rad(HH_D.max()) - R400) < 0.01   # spiral stays outside the Earth

        def spt(i):
            ang = ANG_D[i] + np.pi / 2
            return cs + rad(HH_D[i]) * np.array([np.cos(ang), np.sin(ang), 0])
        pts = [spt(i) for i in range(len(TT_D))]
        tk = ValueTracker(0.0)

        def idx():
            return int(round(tk.get_value() * (len(TT_D) - 1)))

        def trail():
            i = max(1, idx())
            return polyline(pts[:i + 1], DC, 4)

        def head():
            return Dot(pts[idx()], radius=0.13, color=WHITE)
        tr = always_redraw(trail)
        hdot = always_redraw(head)
        e2 = earth_disc(cs, Re)
        start = ok(DashedVMobject(Circle(radius=rad(400.0), color=GREY_B, stroke_width=4).move_to(cs), num_dashes=60))

        def k_read():
            return int(round(tk.get_value() * (N_READ - 1)))
        tread = np.linspace(0, T_D, N_READ)
        hread = np.interp(tread, TT_D, HH_D)
        vread = np.interp(tread, TT_D, VV_D)
        hlab = MathTex(r"h =", font_size=MT, color=EC)
        vlab = MathTex(r"v =", font_size=MT, color=VC)
        hnum = always_redraw(lambda: MathTex(rf"{hread[k_read()]:.0f}\ \mathrm{{km}}", font_size=MT, color=EC)
                             .next_to(hlab, RIGHT, buff=0.25))
        vnum = always_redraw(lambda: MathTex(rf"{vread[k_read()]:.2f}\ \mathrm{{km/s}}", font_size=MT, color=VC)
                             .next_to(vlab, RIGHT, buff=0.25))
        hlab.move_to([RX - 1.5, 1.6, 0])
        vlab.move_to([RX - 1.5, 0.5, 0])
        cap = VGroup(Text("computed, drag exaggerated", font_size=TS, color=GREY_B),
                     MathTex(rf"B = {B_DEMO:.1f}\ \mathrm{{kg/m^2}}", font_size=MS, color=GREY_B),
                     Text("height not to scale", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2)
        self.fitw(cap, RW - 0.3)
        cap.move_to([RX, -1.7, 0])
        txt = ("Let's integrate it, with drag made much stronger, so you can see it. Watch the speed readout. As the "
               "orbit spirals down, the speed goes up, not down.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e2), FadeIn(start), FadeIn(tr), FadeIn(hdot), FadeIn(hlab), FadeIn(vlab), FadeIn(hnum),
                       FadeIn(vnum), FadeIn(cap)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(tk.animate.set_value(1.0), run_time=max(3.0, t.remaining - 1.2), rate_func=linear)
        for m in (tr, hdot, hnum, vnum):
            m.clear_updaters()

        base_y = -0.15
        u = 0.85
        xs_ = (RX - 1.9, RX, RX + 1.9)
        vals = (-1, -2, 1)
        cols = (EC, PC, VC)
        bars = VGroup()
        for x, v_, col in zip(xs_, vals, cols):
            r_ = Rectangle(width=1.0, height=abs(v_) * u, stroke_width=0, fill_color=col, fill_opacity=0.85)
            r_.move_to([x, base_y + v_ * u / 2, 0])
            bars.add(r_)
        baseline = ok(Line([RX - 2.7, base_y, 0], [RX + 2.7, base_y, 0], color=GREY_B, stroke_width=4))
        blab = VGroup(MathTex(r"\Delta E", font_size=MS, color=EC).move_to([xs_[0], base_y + 0.45, 0]),
                      MathTex(r"\Delta PE", font_size=MS, color=PC).move_to([xs_[1], base_y + 0.45, 0]),
                      MathTex(r"\Delta KE", font_size=MS, color=VC).move_to([xs_[2], base_y - 0.45, 0]))
        rel = MathTex(r"\Delta PE = 2\,\Delta E,\ \ \Delta KE = -\Delta E", font_size=MS).move_to([RX, -2.55, 0])
        self.fitw(rel, RW - 0.2)
        tag = Text("the drag paradox", font_size=TX, color=VC).move_to([RX, 1.75, 0])
        txt = ("This is the drag paradox. Drag removes some energy. The potential energy drops by twice that amount. "
               "The rest goes into kinetic energy, so the satellite speeds up.")
        with self.S(txt, cite="Vallado §9.6.2, pp. 676–677, Eq. (9-52), Table 9-3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tag), Create(baseline)], keep=[hd, e2, start, tr, hdot], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowFromEdge(bars[0], UP), FadeIn(blab[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowFromEdge(bars[1], UP), FadeIn(blab[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(blab[2]), run_time=1.0)
            self.play(FadeIn(rel), run_time=0.8)
        steps = VGroup(Text("1 · less kinetic energy", font_size=TS, color=VC),
                       Text("2 · too slow for gravity", font_size=TS, color=WHITE),
                       Text("3 · it falls inward:", font_size=TS, color=PC),
                       Text("    potential → kinetic", font_size=TS, color=PC)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(steps, RW - 0.3)
        steps.move_to([RX, 0.0, 0])
        txt = ("Here is a second way to see it. Drag lowers the kinetic energy a little. Then the satellite is too slow "
               "to balance gravity, and it falls inward. As it falls, it trades potential energy for kinetic energy, "
               "until the balance returns. This repeats, over and over.")
        with self.S(txt, cite="Vallado §9.6.2, p. 677") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(steps[0])], keep=[hd, e2, start, tr, hdot], rt=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(steps[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[2]), FadeIn(steps[3]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(Indicate(tr, color=DC, scale_factor=1.02), run_time=1.5)
            d6 = Text("D6: derive da/dt yourself", font_size=TS, color=GREY_B).move_to([RX, 2.45, 0])
            self.fitw(d6, RW - 0.4)
            with self.key_after(t, "Drag takes energy away. The orbit shrinks, and the satellite speeds up. Derive the "
                                   "decay rate yourself, in derivation D six.",
                                cite="Vallado §9.6.2, pp. 676–677, Table 9-3") as t2:
                self.seq(t2, [(Indicate(steps[0], color=VC, scale_factor=1.06), 1.5), (FadeIn(d6), 1.0)])

    # ==================================================================
    # 5 · How long does it live?
    # ==================================================================
    def ch_life(self):
        hd = self.heading("5 · How long does it live?")
        c = np.array([LX, -0.15, 0])
        rings = VGroup(earth_disc(c, 1.1))
        for k, r_ in enumerate((2.3, 2.0, 1.75, 1.55, 1.38)):
            rings.add(ok(Circle(radius=r_, color=LC, stroke_width=5, stroke_opacity=1.0 - 0.15 * k).move_to(c)))
        circ = Text("circular at every instant", font_size=TS, color=GREY_B)
        self.fitw(circ, LBOX[1] - LBOX[0] - 0.4)
        circ.move_to([LX, -2.85, 0])
        tl = MathTex(r"t_{\text{life}} = \int_{a_{\text{end}}}^{a_0} \frac{da}{|\dot a(a)|}", font_size=MT, color=LC)
        tl.move_to([RX, 0.9, 0])
        slow = Text("slow decay per revolution", font_size=TS, color=GREY_B)
        self.fitw(slow, RW - 0.3)
        slow.move_to([RX, -0.85, 0])
        txt = ("How long until it comes down? The decay is slow compared with one revolution. So treat the orbit as "
               "circular at every instant, and add up the time, from the start to the end.")
        with self.S(txt, cite="lesson m04 L3, Lifetime (quasi-circular decay)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(rings[0])], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(slow), LaggedStart(*[Create(r_) for r_ in rings[1:]], lag_ratio=0.3), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(circ), Write(tl), run_time=1.8)

        pl = Plot((-5.4, 1.0, -1.95, 2.0), (0.0, 360.0), (100.0, 420.0),
                  xticks=[(100, "100"), (200, "200"), (300, "300")],
                  yticks=[(100, "100"), (200, "200"), (300, "300"), (400, "400")])
        xlab = Text("days", font_size=TS, color=GREY_B).move_to([pl.x1 - 0.2, -2.85, 0])
        ylab = Text("altitude, km", font_size=TS, color=GREY_B).move_to([pl.x0 + 1.5, 2.6, 0])
        st = Dot(pl.P(0, 400), radius=0.12, color=LC)
        info = VGroup(Text("start 400 km", font_size=TS, color=LC),
                      MathTex(rf"B = {B_EX:.0f}\ \mathrm{{kg/m^2}}", font_size=MS, color=LC)).arrange(DOWN, buff=0.25)
        info.move_to([4.15, 1.9, 0])
        q = VGroup(Text("most of its life:", font_size=TS, color=VC),
                   Text("high or low?", font_size=TS, color=VC)).arrange(DOWN, buff=0.15)
        self.fitw(q, 4.4)
        q.move_to([4.15, 0.4, 0])
        with self.S("Before I show it. Where does the satellite spend most of its life? High up, or low down?",
                    tone="question") as t:
            self.swap([FadeIn(pl.axes), FadeIn(xlab), FadeIn(ylab), FadeIn(st), FadeIn(info), FadeIn(q)], keep=[hd],
                      rt=1.0)
        self.wait(PAUSE)

        hist = pl.curve(TH / DAY, HH / 1e3, LC, 7)
        endd = Dot(pl.P(LIFE / DAY, 100), radius=0.12, color=LC)
        lt = MathTex(rf"\approx {LIFE / DAY:.0f}\ \text{{days}}", font_size=MS, color=LC)
        lt.move_to([4.15, 0.4, 0])
        tenm = Text("about ten months", font_size=TS, color=LC)
        tenm.move_to([4.15, -0.45, 0])
        txt = ("Let's compute it. Start at four hundred kilometers, with B equal to one hundred. The orbit sinks slowly "
               "for months. Then it drops fast, and the last one hundred fifty kilometers take about eleven days.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), run_time=0.6)
            self.at(t, T[1][0])
            self.play(Create(hist), run_time=max(2.5, T[3][0] - (self.renderer.time - t.start) - 0.2), rate_func=linear)
            self.play(FadeIn(endd), FadeIn(lt), FadeIn(tenm), run_time=0.9)

        frac = VGroup(Text(f"{100 * T_ABOVE300 / LIFE:.0f} % of the life", font_size=TS, color=VC),
                      Text("above 300 km", font_size=TS, color=VC)).arrange(DOWN, buff=0.15)
        frac.move_to([4.15, -1.65, 0])
        seg = pl.curve(TH[TH <= T_ABOVE300] / DAY, HH[TH <= T_ABOVE300] / 1e3, VC, 9)
        txt = ("So most of the lifetime is spent near the start. The decay rate grows fast in denser air. The exact end "
               "altitude hardly matters.")
        with self.S(txt, tone="plain", cite="lesson m04 L3, Lifetime") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Create(seg), FadeIn(frac), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(endd, color=WHITE, scale_factor=1.4), run_time=1.2)

        p0 = pl.P(0, 400)
        p1 = pl.P(T_H / DAY, (H0_EX - H400) / 1e3)
        tan = dashed(p0, p1, WHITE, 5)
        hbar = VGroup(dashed(pl.P(0, (H0_EX - H400) / 1e3), p1, GREY_B, 4),
                      MathTex(r"H", font_size=MS, color=WHITE).next_to(pl.P(0, 400 - H400 / 2e3), RIGHT, buff=0.3))
        tH = MathTex(r"\frac{H}{|\dot a_0|}", rf"\approx {T_H / DAY:.0f}\ \text{{days}}", font_size=MS, color=WHITE)
        self.fitw(tH, 4.4)
        tH.move_to([4.15, -1.65, 0])
        d7 = Text("D7: the closed form", font_size=TS, color=GREY_B).move_to([4.15, -2.6, 0])
        txt = ("With one scale height, the integral has a closed form. That is derivation D seven. It shows that the "
               "lifetime is roughly H, over the starting decay rate.")
        with self.S(txt, cite="lesson m04 L3, Lifetime (D7)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(d7)], keep=[hd, pl.axes, xlab, ylab, st, info, hist, endd, lt, tenm], rt=0.8)
            self.at(t, T[2][0])
            self.play(Create(tan), run_time=1.5)
            self.play(FadeIn(hbar), FadeIn(tH), run_time=1.0)
            with self.key_after(t, "Most of the life is spent near the start. The lifetime is roughly H over the starting "
                                   "decay rate.", cite="lesson m04 L3, Lifetime") as t2:
                self.seq(t2, [(Indicate(tH, color=WHITE, scale_factor=1.08), 1.5)])

    # ==================================================================
    # 6 · Give a range
    # ==================================================================
    def ch_range(self):
        hd = self.heading("6 · Give a range")
        rows = VGroup(Text("density model", font_size=TX, color=AC),
                      Text("predicted solar flux", font_size=TX, color=VC),
                      MathTex(r"C_D,\ A\ (\text{attitude})", font_size=MS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        self.fitw(rows, RW - 0.4)
        rows.move_to([RX, 0.3, 0])
        top = Text("a lifetime depends on:", font_size=TS, color=GREY_B).move_to([RX, 2.3, 0])
        sc = np.array([LX, 0.75, 0])
        sun = sun_disc(sc, 0.8)
        rays = VGroup(*[ok(Line(sc + 1.0 * dirv(a), sc + 1.4 * dirv(a), color=YELLOW, stroke_width=5)) for a in range(0, 360, 30)])
        txt = ("A lifetime prediction is uncertain. It depends heavily on the density model, and on the predicted solar "
               "flux. The drag coefficient and the area add more doubt.")
        with self.S(txt, cite="Vallado §10.10.2, p. 833; §8.6.2, p. 552") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(top)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(rows[0]), run_time=0.8)
            self.play(FadeIn(rows[1]), FadeIn(sun), FadeIn(rays), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(rows[2]), run_time=0.8)

        xs = np.linspace(0, 1, 200)
        x0w, x1w, yw = CX0 + 0.5, LBOX[1] - 0.5, -1.6
        wave = polyline([[x0w + (x1w - x0w) * x, yw + 0.55 * np.sin(2 * np.pi * (2.2 * x - 0.25)), 0] for x in xs], VC, 6)
        wl = Text("11-year solar cycle (sketch)", font_size=TS, color=GREY_B)
        self.fitw(wl, LBOX[1] - LBOX[0] - 0.4)
        wl.move_to([LX, -2.75, 0])
        txt = ("The Sun drives large swings. Over its eleven year cycle, the incoming solar radiation changes strongly, "
               "and the density with it.")
        with self.S(txt, cite="Vallado §8.6.2, p. 555") as t:
            self.seq(t, [(Create(wave), 2.0), (FadeIn(wl), 0.8), (Indicate(rows[1], color=VC, scale_factor=1.08), 1.2)])

        pl, xlab, ylab, crv, band = self.life_plot()
        lab = VGroup(Text("computed", font_size=TS, color=GREY_B),
                     MathTex(rf"B = {B_EX:.0f}\ \mathrm{{kg/m^2}}", font_size=MS, color=LC)).arrange(DOWN, buff=0.2)
        lab.move_to([4.0, 1.9, 0])
        bl = VGroup(Text("band: density", font_size=TS, color=LC),
                    MathTex(r"\times\frac{1}{2}\ \dots\ \times 2", font_size=MS, color=LC)).arrange(DOWN, buff=0.2)
        bl.move_to([4.0, 0.35, 0])
        at400 = VGroup(Text("start at 400 km:", font_size=TS, color=WHITE),
                       Text("5 months to 1.7 years", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.15)
        self.fitw(at400, 4.6)
        at400.move_to([4.0, -1.1, 0])
        assert f"{HI_400 / YEAR:.1f}" == "1.7" and round(LO_400 / (30.4375 * DAY)) == 5
        mark = Line(pl.P(400, np.log10(LO_400 / YEAR)), pl.P(400, np.log10(HI_400 / YEAR)), color=WHITE, stroke_width=7)
        mark.audit_ok = True
        txt = ("Let's see what a factor of two in density does. Here is the computed lifetime against the start "
               "altitude, for B equal to one hundred. From four hundred kilometers, the answer now spans from about five "
               "months to about one point seven years.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl.axes), FadeIn(xlab), FadeIn(ylab)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(crv), FadeIn(lab), run_time=1.6)
            self.play(FadeIn(band), FadeIn(bl), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(mark), FadeIn(at400), run_time=1.0)

        l5 = dashed(pl.P(300, np.log10(5)), pl.P(700, np.log10(5)), WHITE, 5)
        l25 = dashed(pl.P(300, np.log10(25)), pl.P(700, np.log10(25)), PC, 5)
        t5 = Text("FCC: 5 years", font_size=TS, color=WHITE).next_to(pl.P(300, np.log10(5)), UP, buff=0.12)
        t5.align_to([pl.x0 + 0.25, 0, 0], LEFT)
        t25 = Text("IADC: 25 years", font_size=TS, color=PC).next_to(pl.P(300, np.log10(25)), UP, buff=0.12)
        t25.align_to([pl.x0 + 0.25, 0, 0], LEFT)
        txt = ("Debris rules use such numbers. The inter-agency debris guidelines recommend at most twenty five years in "
               "a protected region after the mission. A newer rule of the Federal Communications Commission allows no more than five "
               "years in low Earth orbit. With B equal to one hundred, five years means a start near five hundred "
               "kilometers.")
        with self.S(txt, cite="Shukla & Sawant 2024, arXiv:2408.13562, abstract, p. 1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeOut(at400), FadeOut(mark)], keep=[hd, pl.axes, xlab, ylab, crv, band, lab, bl], rt=0.6)
            self.at(t, T[1][0])
            self.play(Create(l25), FadeIn(t25), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(l5), FadeIn(t5), run_time=1.0)

        q = VGroup(Text("a drag sail:", font_size=TS, color=VC),
                   Text("longer or shorter?", font_size=TS, color=VC)).arrange(DOWN, buff=0.15)
        self.fitw(q, 4.6)
        q.move_to([4.0, -1.1, 0])
        with self.S("Time for a quick check. You add a drag sail. Does the lifetime get longer, or shorter?",
                    tone="question") as t:
            self.play(FadeIn(q), run_time=0.9)
        self.wait(QPAUSE)

        c50 = ok(DashedVMobject(pl.curve(HS / 1e3, np.log10(LIFE_Y50), DC, 6), num_dashes=40))
        sl = VGroup(Text("sail: more area,", font_size=TS, color=DC),
                    MathTex(r"B = 50\ \mathrm{kg/m^2}", font_size=MS, color=DC)).arrange(DOWN, buff=0.2)
        sl.move_to([4.0, -0.95, 0])
        mino = VGroup(Text("2016: a 14 m² sail", font_size=TS, color=GREY_B),
                      Text("deorbited a", font_size=TS, color=GREY_B),
                      Text("Minotaur stage", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.1)
        self.fitw(mino, 4.6)
        mino.move_to([4.0, -2.4, 0])
        txt = ("Shorter. The sail adds area, so B gets smaller, and drag grows at every altitude. A drag sail of fourteen "
               "square meters once brought down a Minotaur upper stage.")
        with self.S(txt, cite="Vallado §8.6.2, p. 552; Shukla & Sawant 2024, arXiv:2408.13562, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sl)], keep=[hd, pl.axes, xlab, ylab, crv, band, lab, bl, l5, l25, t5, t25], rt=0.8)
            self.play(Create(c50), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(mino), run_time=0.9)
            with self.key_after(t, "Lifetimes are uncertain. Give a range, not one number.",
                                cite="Vallado §10.10.2, p. 833") as t2:
                self.seq(t2, [(Indicate(band, color=LC, scale_factor=1.02), 1.5)])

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
            self.fitw(mob, cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: drag against v_rel
        c = mid(0)
        g = VGroup(satellite(c, 0.55), ok(arrow2(c + 0.35 * RIGHT, c + 1.5 * RIGHT, VC, 6, 0.2)),
                   ok(arrow2(c + 0.35 * LEFT, c + 1.4 * LEFT, DC, 6, 0.2)))
        out.append(VGroup(g, cap(0, MathTex(r"B = m/(C_D A)", font_size=MS))))
        # 2: turning air
        c = mid(1)
        g = VGroup(earth_disc(c, 0.55),
                   ok(Arc(radius=0.85, start_angle=-40 * D2R, angle=260 * D2R, arc_center=c, color=AC, stroke_width=5)))
        g.add(ok(arrow2(c + 0.85 * dirv(220), c + 0.85 * dirv(220) + 0.35 * dirv(310), AC, 5, 0.16)))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf v - \boldsymbol\omega_E\times\mathbf r", font_size=MS))))
        # 3: density curve
        c = mid(2)
        pts = [c + np.array([-1.4 + 2.8 * (lr - LOGRHO.min()) / np.ptp(LOGRHO), -0.65 + 1.3 * (h - 100e3) / 900e3, 0])
               for lr, h in zip(LOGRHO[::5], H_GRID[::5])]
        out.append(VGroup(polyline(pts, AC, 5), cap(2, Text("exponential bands", font_size=TS))))
        # 4: paradox bars
        c = mid(3)
        g = VGroup(ok(Line(c + 1.2 * LEFT, c + 1.2 * RIGHT, color=GREY_B, stroke_width=4)))
        for x, v_, col in ((-0.8, -1, EC), (0.0, -2, PC), (0.8, 1, VC)):
            r_ = Rectangle(width=0.45, height=abs(v_) * 0.32, stroke_width=0, fill_color=col, fill_opacity=0.85)
            r_.move_to(c + np.array([x, v_ * 0.16, 0]))
            g.add(r_)
        g.shift(0.25 * UP)
        out.append(VGroup(g, cap(3, Text("E down, v up", font_size=TS))))
        # 5: decay history
        c = mid(4)
        pts = [c + np.array([-1.4 + 2.8 * t_ / (360 * DAY), -0.7 + 1.4 * (h - 100e3) / 320e3, 0]) for t_, h in zip(TH[::4], HH[::4])]
        out.append(VGroup(polyline(pts, LC, 5), cap(4, MathTex(r"t_{\text{life}} \approx H/|\dot a_0|", font_size=MS))))
        # 6: the band
        c = mid(5)
        xs = np.linspace(-1.4, 1.4, 41)
        ys = -0.55 + 1.1 * (np.log10(LIFE_Y) - np.log10(LIFE_Y).min()) / np.ptp(np.log10(LIFE_Y))
        lo = [c + np.array([x, y - 0.22, 0]) for x, y in zip(xs, ys)]
        hi = [c + np.array([x, y + 0.22, 0]) for x, y in zip(xs, ys)]
        bd = Polygon(*(lo + hi[::-1]), stroke_width=0, fill_color=LC, fill_opacity=0.3)
        bd.audit_ok = True
        out.append(VGroup(VGroup(bd, polyline([c + np.array([x, y, 0]) for x, y in zip(xs, ys)], LC, 5)),
                          cap(5, Text("give a range", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("A large B means little drag. Drag uses the velocity relative to the turning air. And the density falls "
               "exponentially with height.")
        with self.S(txt, cite="Vallado §8.6.2, pp. 551–552, 565, Eqs. (8-28), (8-33)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=WHITE, scale_factor=1.1), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
            txt = ("Drag removes energy, the orbit shrinks, and the satellite speeds up. Most of the life is spent near "
                   "the start. And a lifetime is a range, not one number.")
            with self.key_after(t, txt, cite="Vallado §9.6.2, pp. 676–677; §10.10.2, p. 833") as t2:
                T = self.sent_times(t2, txt, "key")
                self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
                for k in range(1, 3):
                    self.at(t2, max(0.0, T[k][0] - 0.3))
                    self.play(FadeIn(th[k + 3], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("five functions  ·  gnclab check m04.L3", font_size=TX, color=GREY_B),
                     Text("predict the one-day decay first  ·  D6, D7", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the five functions, and run the lesson check. Before the one "
                    "day propagation, write down your prediction. Then derive D six and D seven on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
