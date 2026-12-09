"""m04.L2 - Secular J2 effects and Sun-synchronous orbits (animated lecture).

Built on the approved M01 lectures, M03 L1-L4 and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M04 L1):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the example orbit is integrated (two-body + J2, Cowell), its
  osculating a and node come from the integrated state, the node rate curve comes from the
  lesson's averaged potential and the Lagrange equation (complex-step derivative), the
  Sun-synchronous inclinations are roots of that rate, the perigee rate is Vallado Eq. (9-39);
- all pictures are flat 2-D sketches; exaggerated shapes are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m04.py, lesson m04 L2): the lecture does not show or say the
closed form of the node rate (derivation D3), the Sun-synchronous cos i (derivation D4) or the
ratio of the perigee and node rates (derivation D5); the code below does not contain them
either: the node rate is the Lagrange equation applied to the lesson's averaged potential with a
complex-step derivative. The lecture gives only the lesson's own numbers for node rates and
Sun-synchronous inclinations (ISS about 5 deg/day, one turn in about 70 days; 97-100 deg between
300 and 1200 km; 98.6 deg at 800 km; critical 63.4 and 116.6 deg) and no node-time drift in
minutes, no frozen eccentricity (drills m04.nodal-rates, m04.sun-sync, m04.critical-frozen). It
does not answer the notebook question on mean versus initial a, nor the check-yourself questions.
It names D3, D4, D5, the notebook and "gnclab check m04.L2" instead.

Course conventions (lessons m04 L1, L2): a = +grad U (Vallado §8.2), U_J2 = -(mu/r) J2 (R/r)^2
P2(z/r); averaged R_bar = mu J2 R^2 (2 - 3 sin^2 i) / (4 a^3 eta^3), eta = sqrt(1 - e^2)
(Vallado Eq. 9-36); ECI z = the Earth's spin axis, fixed in inertial space. SI units, mu, R_E,
J2 as in the lesson. Every cited narration block is listed in L2_secular_j2.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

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
RC = WHITE                        # orbits, positions
VC = YELLOW                       # highlights, fits, the quantity asked for
JC = GREEN                        # J2: bulge, its pull, its effects
NC = "#58c4dd"                    # the node, the orbit plane, h (the course's BLUE accent)
SUNC = ORANGE                     # the Sun
PC = RED                          # perigee / line of apsides
EARTH = "#1f4e79"
ECEF_C = "#58c4dd"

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
DD = 180 / np.pi * DAY            # rad/s -> deg/day

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (lesson; Vallado constants)
R_E = 6378137.0                   # m (lesson)
J2 = 1.08262668e-3                # lesson
YEAR = 365.2421897                # days (Vallado §11.4.1, p. 863)
SUN = 2 * np.pi / (YEAR * DAY)    # rad/s, mean motion of the Sun
assert abs(SUN - 1.991063853e-7) < 1e-15                                   # Vallado p. 863
assert f"{SUN * DD:.4f}" == "0.9856"


def U_j2(r):
    """Lesson m04 L1 / Vallado Eq. (8-21), l = 2 zonal term. Takes complex arguments."""
    rr = np.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
    s = r[2] / rr
    return -(MU / rr) * J2 * (R_E / rr) ** 2 * 0.5 * (3 * s * s - 1)


def a_j2(r):
    """a = +grad U_J2 by the complex-step derivative (no closed-form components, as in L1)."""
    g = np.zeros(3)
    for k in range(3):
        rc = np.array(r, dtype=complex)
        rc[k] += 1e-20j
        g[k] = U_j2(rc).imag / 1e-20
    return g


def deriv(t, y):
    """Cowell: two-body + J2 (Vallado §8.4)."""
    r = y[:3]
    n = np.linalg.norm(r)
    return np.r_[y[3:], -MU * r / n ** 3 + a_j2(r)]


def r_bar(a, e, i):
    """Averaged J2 disturbing function (lesson; Vallado Eq. 9-36 rearranged). Complex-safe in i."""
    eta = np.sqrt(1 - e * e)
    return MU * J2 * R_E ** 2 / (4 * a ** 3 * eta ** 3) * (2 - 3 * np.sin(i) ** 2)


def node_rate(a, e, i):
    """Lagrange equation for the node (lesson; Vallado p. 649) with dR_bar/di by complex step.
    The closed form (derivation D3) is not written in this file."""
    n = np.sqrt(MU / a ** 3)
    eta = np.sqrt(1 - e * e)
    dRdi = r_bar(a, e, i + 1e-20j).imag / 1e-20
    return dRdi / (n * a * a * eta * np.sin(i))


def argp_rate(a, e, i):
    """Vallado Eq. (9-39), lesson form 3/4 n J2 (R/p)^2 (5 cos^2 i - 1)."""
    n = np.sqrt(MU / a ** 3)
    p = a * (1 - e * e)
    return 0.75 * n * J2 * (R_E / p) ** 2 * (5 * np.cos(i) ** 2 - 1)


# independent check of the complex step: a central difference of R_bar
for _i in (0.3, 1.2, 2.0):
    _h = 1e-6
    _fd = (r_bar(7.0e6, 0.01, _i + _h) - r_bar(7.0e6, 0.01, _i - _h)) / (2 * _h)
    assert abs(r_bar(7.0e6, 0.01, _i + 1e-20j).imag / 1e-20 - _fd) < 1e-6 * abs(_fd)

# the example orbit: ISS-like, 400 km circular speed, 51.6 deg (Vallado Table 9-4, p. 726)
A0 = R_E + 400e3
INC = 51.6 * D2R
OM0 = 40.0 * D2R                    # start node (arbitrary; chosen so the angle wraps in 20 days)
V0 = np.sqrt(MU / A0)
Y0 = np.r_[A0 * np.cos(OM0), A0 * np.sin(OM0), 0,
           -V0 * np.sin(OM0) * np.cos(INC), V0 * np.cos(OM0) * np.cos(INC), V0 * np.sin(INC)]
TP = 2 * np.pi * np.sqrt(A0 ** 3 / MU)
DAYS = 20
SOL = solve_ivp(deriv, (0, DAYS * DAY), Y0, method="DOP853", rtol=1e-10, atol=1e-6, dense_output=True)
assert SOL.success
TT = np.linspace(0, DAYS * DAY, 20001)
YY = SOL.sol(TT)
HH = np.cross(YY[:3].T, YY[3:].T)
OM_W = np.mod(np.arctan2(HH[:, 0], -HH[:, 1]), 2 * np.pi)          # osculating node, wrapped [0, 2pi)
OM_U = np.unwrap(OM_W)
assert abs(OM_U[0] - OM0) < 1e-9
EPS = np.sum(YY[3:] ** 2, 0) / 2 - MU / np.linalg.norm(YY[:3], axis=0)
A_OSC = -MU / (2 * EPS)                                             # osculating a (Module 3)
FIT = np.polyfit(TT, OM_U, 1)
RATE_FIT = FIT[0] * DD
RATE_ISS = node_rate(A0, 0.0, INC) * DD
assert f"{RATE_FIT:.1f}" == "-5.0" and f"{RATE_ISS:.1f}" == "-5.0"     # "about five degrees per day", west
TURN = 360 / abs(RATE_ISS)
assert 71.5 < TURN < 72.5                                           # "about seventy two days" (lesson: about 70)
WRAP_K = int(np.argmax(np.diff(OM_W) > np.pi))                      # where the wrapped angle jumps
assert 7 * DAY < TT[WRAP_K] < 9 * DAY and np.sum(np.diff(OM_W) > np.pi) == 1
RES = OM_U - np.polyval(FIT, TT)
assert np.degrees(np.ptp(RES)) < 0.1                                 # the ripple is small

# day 1: osculating a wiggles, the node drifts
M1 = TT <= DAY
A1_KM = (A_OSC[M1] - R_E) / 1e3                                     # altitude of a, km
A_SWING = np.ptp(A_OSC[M1]) / 1e3
assert 11 < A_SWING < 13 and f"{A_SWING:.0f}" == "12"                  # "about twelve kilometers"
N_ORB = DAY / TP
assert 15 < N_ORB < 16
_ab = [A_OSC[(TT >= k * TP) & (TT < (k + 1) * TP)].mean() for k in range(15)]
assert np.ptp(_ab) < 0.02 * np.ptp(A_OSC[M1])                       # orbit averages of a: no drift
OM1_DEG = np.degrees(OM_U[M1])
assert 4.5 < OM1_DEG[0] - OM1_DEG[-1] < 5.5                         # the node drops about 5 deg in a day

# quarter-orbit fits: the result depends on where the window starts
QF = []
for ph in np.linspace(0, 1, 41)[:-1]:
    m = (TT >= ph * TP) & (TT <= ph * TP + 0.25 * TP)
    QF.append(np.polyfit(TT[m], OM_U[m], 1)[0] * DD)
QF = np.array(QF)
Q_LO, Q_HI = QF.max(), QF.min()                                     # least and most negative
assert -1.5 < Q_LO < -0.8 and -9.5 < Q_HI < -8.3           # far from the 20-day fit
PH_LO = np.linspace(0, 1, 41)[:-1][int(np.argmax(QF))]
PH_HI = np.linspace(0, 1, 41)[:-1][int(np.argmin(QF))]
Q_LO_S, Q_HI_S = f"{Q_LO:.1f}", f"{Q_HI:.1f}"

# node rate against inclination, 400 km circular (computed, Lagrange route)
I_GRID = np.linspace(1.0, 179.0, 179) * D2R
NR = np.array([node_rate(A0, 0.0, i) * DD for i in I_GRID])
assert np.all(NR[I_GRID < 89.9 * D2R] < 0) and np.all(NR[I_GRID > 90.1 * D2R] > 0)
assert abs(node_rate(A0, 0.0, 90 * D2R)) < 1e-15                     # polar: no drift
NR_MAX = np.abs(NR).max()
assert 7.5 < NR_MAX < 8.5


def ss_incl(h_km):
    a = R_E + h_km * 1e3
    return brentq(lambda x: node_rate(a, 0.0, x) - SUN, 90.01 * D2R, 179 * D2R) / D2R


I_SS400 = ss_incl(400)
H_GRID = np.linspace(300, 1200, 46)
I_SS = np.array([ss_incl(h) for h in H_GRID])
assert np.all(np.diff(I_SS) > 0)                                    # grows with altitude
assert round(I_SS[0]) == 97 and round(I_SS[-1]) == 100               # "about 97 to 100 degrees" (lesson)
I_SS800 = ss_incl(800)
assert f"{I_SS800:.1f}" == "98.6"                                   # lesson / Vallado Example 11-2
# a slightly higher inclination: the node runs ahead of the Sun (east)
assert node_rate(A0, 0.0, (I_SS400 + 0.5) * D2R) > SUN > node_rate(A0, 0.0, (I_SS400 - 0.5) * D2R)

# perigee rate (Eq. 9-39) at 400 km, zeros at the critical inclinations
I_CRIT = np.degrees(np.arccos(np.sqrt(0.2)))
assert f"{I_CRIT:.1f}" == "63.4" and f"{180 - I_CRIT:.1f}" == "116.6"
assert abs(argp_rate(A0, 0.0, I_CRIT * D2R)) < 1e-15
AR = np.array([argp_rate(A0, 0.0, i) * DD for i in I_GRID])
AR_MAX = AR.max()
assert 15 < AR_MAX < 17 and AR.min() < 0
# sketch rates for the apsides animation (relative, from Eq. 9-39 at 45 deg and at the critical)
REL45 = 5 * np.cos(45 * D2R) ** 2 - 1
assert REL45 > 0


_W = "zero one two three four five six seven eight nine".split()


def words(x):
    """'2.6' -> 'two point six' (narration numbers as words)."""
    a, b = f"{abs(x):.1f}".split(".")
    return f"{_W[int(a)]} point {_W[int(b)]}"


# ----------------------------------------------------------------------------
# drawing helpers (as in M03 and M04 L1)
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


def earth_disc(c, r, edge=ECEF_C):
    d = Circle(radius=r, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def earth_ellipse(c, a, b, edge=ECEF_C):
    d = Ellipse(width=2 * a, height=2 * b, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


def sun_disc(c, r=0.45):
    g = VGroup(Circle(radius=r, color=SUNC, stroke_width=4, fill_color=SUNC, fill_opacity=1).move_to(c))
    for k in range(8):
        d = dirv(22.5 + 45 * k)
        g.add(Line(c + (r + 0.08) * d, c + (r + 0.3) * d, color=SUNC, stroke_width=5))
    for m in g:
        m.audit_ok = True
    return g


def ellipse_pts(F, a, e, w_deg, n=181):
    """Conic with focus F, semi-major a, eccentricity e, periapsis direction w (deg)."""
    p = a * (1 - e * e)
    out = []
    for nu in np.linspace(0, 2 * np.pi, n):
        r = p / (1 + e * np.cos(nu))
        out.append(F + r * dirv(w_deg + nu / D2R))
    return out


class Plot:
    """A simple 2-D plot frame: maps data (x, y) to scene points; grey axes with a few ticks."""

    def __init__(self, box, xlim, ylim, xticks=(), yticks=(), xfmt="{:g}", yfmt="{:g}", y0line=False):
        self.x0, self.x1, self.y0, self.y1 = box
        self.xl, self.yl = xlim, ylim
        g = VGroup()
        g.add(ok(arrow2([self.x0, self.y0, 0], [self.x1 + 0.35, self.y0, 0], GREY_B, 5, 0.2)))
        g.add(ok(arrow2([self.x0, self.y0, 0], [self.x0, self.y1 + 0.35, 0], GREY_B, 5, 0.2)))
        for xv in xticks:
            p = self.P(xv, ylim[0])
            g.add(ok(Line(p + 0.12 * DOWN, p + 0.12 * UP, color=GREY_B, stroke_width=4)))
            g.add(MathTex(xfmt.format(xv), font_size=MS, color=GREY_B).next_to(p, DOWN, buff=0.2))
        for yv in yticks:
            p = self.P(xlim[0], yv)
            g.add(ok(Line(p + 0.12 * LEFT, p + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            g.add(MathTex(yfmt.format(yv), font_size=MS, color=GREY_B).next_to(p, LEFT, buff=0.2))
        if y0line:
            g.add(dashed(self.P(xlim[0], 0), self.P(xlim[1], 0), GREY_B))
        self.axes = g

    def P(self, x, y):
        return np.array([self.x0 + (self.x1 - self.x0) * (x - self.xl[0]) / (self.xl[1] - self.xl[0]),
                         self.y0 + (self.y1 - self.y0) * (y - self.yl[0]) / (self.yl[1] - self.yl[0]), 0.0])

    def curve(self, xs, ys, color, sw=6):
        return polyline([self.P(x, y) for x, y in zip(xs, ys)], color, sw)


class Lecture(LectureScene):
    lecture_id = "m04.L2"
    title = "Secular J2 effects and Sun-synchronous orbits"

    # -- checks (as in M01-M04 L1) ----------------------------------------------------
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

    # -- timing helpers (as in M01-M04 L1) --------------------------------------------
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
        self.ch_osc()
        self.ch_node()
        self.ch_sun()
        self.ch_crit()
        self.ch_fit()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def sun_earth(self, c, R, th_deg, node_deg, re=0.32, ll=1.05):
        """Top view (from the north): the Sun at c, the Earth at angle th on a circle of radius R,
        the orbit plane of a near-polar orbit seen from above (a thin ellipse along the line of
        nodes, direction node_deg). Sketch, not to scale."""
        E = c + R * dirv(th_deg)
        g = VGroup(earth_disc(E, re))
        orb = Ellipse(width=2 * ll, height=2 * ll * 0.14, color=NC, stroke_width=6).move_to(E)
        orb.rotate(node_deg * D2R)
        g.add(ok(orb))
        return g, E

    def rate_plot(self, box, with_iss=False):
        """Node rate against inclination at 400 km (computed)."""
        pl = Plot(box, (0, 180), (-9, 9), xticks=(0, 90, 180), yticks=(-5, 0, 5), y0line=False)
        cur = pl.curve(I_GRID / D2R, NR, NC, 7)
        return pl, cur

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 4 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # the Sun-synchronous idea: the plane turns with the Sun over a year (sketch)
        c = np.array([-2.6, -0.45, 0])
        R = 2.15
        sun = sun_disc(c)
        ring = ok(DashedVMobject(Circle(radius=R, color=GREY_B, stroke_width=4).move_to(c), num_dashes=60))
        th = ValueTracker(-30.0)

        def scene_now():
            g, E = self.sun_earth(c, R, th.get_value(), th.get_value() + 60)
            g.add(dashed(E, c + 0.55 * (E - c) / np.linalg.norm(E - c) + 0.0, SUNC))
            return g
        se = always_redraw(scene_now)
        cap = VGroup(Text("RADARSAT (Canada)", font_size=TX, color=WHITE),
                     Text("watch the polar ice", font_size=TS, color=GREY_B),
                     Text("Sun-synchronous orbit", font_size=TS, color=NC)).arrange(DOWN, buff=0.3)
        self.fitw(cap, 5.6)
        cap.move_to([3.6, 0.9, 0])
        sk = Text("top view · sketch", font_size=TS, color=GREY_B).move_to([3.6, -2.6, 0])
        self.fitw(sk, 5.6)
        txt = ("Welcome to lesson two of Module four. Canada launched the Radarsat satellite to watch the motion of "
               "the polar ice. Its orbit is Sun synchronous. The orbit plane keeps the same angle to the Sun, all "
               "year long.")
        with self.S(txt, cite="Vallado §11.4.1, pp. 862, 864 (Example 11-2)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(sun), FadeIn(ring), FadeIn(se), FadeIn(cap[0]), FadeIn(cap[1]),
                      FadeIn(sk), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cap[2]), run_time=0.8)
            self.play(th.animate.set_value(150), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)

        why = VGroup(Text("the bulge turns the plane:", font_size=TS, color=JC),
                     Text("pick the right inclination", font_size=TS, color=JC)).arrange(DOWN, buff=0.15)
        self.fitw(why, 5.6)
        why.move_to([3.6, -1.0, 0])
        txt = ("No engine drives that turn. The Earth's bulge turns the plane, if you pick the right inclination. "
               "Today you see how.")
        with self.S(txt, cite="Vallado §11.4.1, p. 863") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(why), th.animate.set_value(300), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)
        se.clear_updaters()

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module four, lesson two. Lesson one gave you the J two force and a propagator. Now you see "
               "what that force does over days and months. Lesson three then adds air drag.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.08), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.08), run_time=1.2)

        # recap of M04 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th3 = self.l1_thumbs()
        txt = ("First, a short look back. J two pulls inward over the equator, and outward over the poles. "
               "The full energy stays constant, while the two body energy wiggles. And h z stays constant, so the "
               "orbit plane can only turn about the spin axis.")
        with self.S(txt, cite="Vallado §8.2, p. 521; §8.6.1, p. 547; §9.6.1, p. 655, Eq. (9-43)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th3[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ tell osculating from mean elements", font_size=MS),
            Tex(r"2 $\,\cdot\,$ use the J2 drift rates and design a Sun-synchronous orbit", font_size=MS),
            Tex(r"3 $\,\cdot\,$ measure a drift rate from a propagation", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, tell osculating elements from mean elements. Second, use "
               "the drift rates of J two, and design a Sun synchronous orbit. Third, measure a drift rate from a "
               "propagation.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Wiggle or drift?", "The node drifts", "Sun-synchronous orbits",
                        "The critical inclination", "Measure a drift rate", "Recap"])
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
            return np.array([CX0 + cw * i + cw / 2, 0.4, 0])
        # 1: the J2 field around the flattened Earth (computed gradient at 500 km)
        m = mid(0)
        g = VGroup(earth_ellipse(m, 0.85, 0.72))
        R500 = R_E + 500e3
        acc = []
        for k in range(16):
            lat = 90 - k * 22.5
            a = a_j2(R500 * np.array([np.cos(lat * D2R), 0.0, np.sin(lat * D2R)]))
            acc.append((lat, np.array([a[0], a[2], 0.0])))
        amax = max(np.linalg.norm(a) for _, a in acc)
        for lat, a in acc:
            p = m + 1.35 * dirv(lat)
            g.add(ok(arrow2(p, p + a / amax * 0.55, JC, 5, 0.15)))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf a_{J_2} = \nabla U_{J_2}", font_size=MS))))
        # 2: energy: two-body wiggles, full energy flat (sketch)
        m = mid(1)
        o = m + np.array([-1.6, -0.2, 0])
        xs = np.linspace(0, 3.2, 121)
        g = VGroup(polyline([o + np.array([x, 0.45 * np.cos(4 * np.pi * x / 1.07), 0]) for x in xs], VC, 5),
                   polyline([o, o + 3.2 * RIGHT], RC, 7))
        out.append(VGroup(g, cap(1, MathTex(r"E\ \text{constant}", font_size=MS))))
        # 3: h circles the spin axis at a fixed height
        m = mid(2)
        O = m + np.array([0, -1.2, 0])
        cz = O + 1.5 * UP
        g = VGroup(ok(arrow2(O, O + 2.6 * UP, GREY_B, 5, 0.2)),
                   ok(DashedVMobject(Ellipse(width=2.2, height=0.45, color=GREY_B, stroke_width=4).move_to(cz),
                                     num_dashes=30)),
                   ok(arrow2(O, cz + 1.1 * RIGHT, NC, 6, 0.22)))
        out.append(VGroup(g, cap(2, MathTex(r"h_z\ \text{constant}", font_size=MS))))
        return out

    # ==================================================================
    # 1 · Wiggle or drift?
    # ==================================================================
    def ch_osc(self):
        hd = self.heading("1 · Wiggle or drift?")
        # sketch: a path whose ellipse turns (exaggerated), and the osculating ellipse at one point
        F = np.array([LX + 0.2, -0.35, 0])
        p_s, e_s, beta = 1.3, 0.45, 0.12
        ths = np.linspace(0, 3.6 * np.pi, 600)
        rr = p_s / (1 + e_s * np.cos(ths * (1 - beta)))
        path = polyline([F + r * dirv(t / D2R) for r, t in zip(rr, ths)], GREY_B, 5)
        thP = 3.6 * np.pi
        rP = p_s / (1 + e_s * np.cos(thP * (1 - beta)))
        drdth = p_s * e_s * (1 - beta) * np.sin(thP * (1 - beta)) / (1 + e_s * np.cos(thP * (1 - beta))) ** 2
        hs = 1.0
        mus = hs * hs / p_s
        thd = hs / rP ** 2
        rv = rP * dirv(thP / D2R)
        vv = drdth * thd * dirv(thP / D2R) + rP * thd * dirv(thP / D2R + 90)
        evec = ((vv @ vv - mus / rP) * rv - (rv @ vv) * vv) / mus
        eo = np.linalg.norm(evec)
        wo = np.degrees(np.arctan2(evec[1], evec[0]))
        osc = ok(DashedVMobject(polyline(ellipse_pts(F, p_s / (1 - eo * eo), eo, wo, 241), VC, 6), num_dashes=70))
        Pp = F + rv
        assert abs(np.linalg.norm(rv) - (p_s / (1 + eo * np.cos(np.arctan2(rv[1], rv[0]) - wo * D2R)))) < 1e-9
        earth = earth_disc(F, 0.3)
        sat = Dot(Pp, radius=0.12, color=WHITE)
        vel = ok(arrow2(Pp, Pp + 0.9 * vv / np.linalg.norm(vv), WHITE, 6, 0.2))
        sk = Text("sketch, effect exaggerated", font_size=TS, color=GREY_B).move_to([LX, 2.45, 0])
        lab = VGroup(Text("true path", font_size=TS, color=GREY_B),
                     Text("osculating orbit", font_size=TS, color=VC)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        defn = VGroup(Text("osculating elements:", font_size=TX, color=VC),
                      Text("the two-body orbit it would", font_size=TS),
                      Text("follow if the perturbations", font_size=TS),
                      Text("stopped at this instant", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        self.fitw(defn, RW - 0.3)
        defn.move_to([RX, 1.1, 0])
        lab.move_to([RX, -1.3, 0])
        kiss = Text("osculate: Latin for kiss", font_size=TS, color=GREY_B).move_to([RX, -2.6, 0])
        self.fitw(kiss, RW - 0.3)
        txt = ("Take the position and velocity at one instant. Turn them into elements, with the formulas of Module "
               "three. You get the osculating orbit. It is the two body orbit the satellite would follow, if the "
               "perturbations stopped right now.")
        with self.S(txt, cite="Vallado §9.2, p. 616") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), Create(path), FadeIn(sk)], rt=1.5)
            self.play(FadeIn(sat), GrowArrow(vel), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Create(osc), FadeIn(defn[0]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(defn[1:]), FadeIn(lab), run_time=1.0)

        txt = ("The name comes from the Latin word for kiss. The ellipse touches the true path at this one point, "
               "with the same velocity. A moment later, you get a slightly different ellipse.")
        with self.S(txt, cite="Vallado §9.2, p. 616", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(kiss), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Indicate(sat, color=VC, scale_factor=1.6), run_time=1.2)

        # computed: one day of the ISS-like orbit
        top = Plot((-4.4, 2.2, 0.35, 1.95), (0, 24), (A1_KM.min() - 1, A1_KM.max() + 1))
        bot = Plot((-4.4, 2.2, -2.55, -0.75), (0, 24), (OM1_DEG.min() - 0.5, OM1_DEG.max() + 0.5),
                   xticks=(0, 12, 24))
        hrs = TT[M1] / 3600
        ca = top.curve(hrs, A1_KM, VC, 4)
        co = bot.curve(hrs, OM1_DEG, NC, 7)
        la = MathTex(r"a", font_size=MT, color=VC).move_to([-5.6, 1.45, 0])
        lo = MathTex(r"\Omega", font_size=MT, color=NC).move_to([-5.6, -1.65, 0])
        hl = Text("hours", font_size=TS, color=GREY_B).move_to([3.4, -2.55, 0])
        ex = Text("400 km, 51.6°, integrated with J2", font_size=TS, color=GREY_B).move_to([-1.1, 2.5, 0])
        self.fitw(ex, 7.0)
        txt = ("Let's integrate a real case. Four hundred kilometers up, at fifty one point six degrees inclination, like "
               "the space station. Watch two osculating elements over one day. The semi-major axis and the node.")
        with self.S(txt, cite="Vallado §9.10, p. 726, Table 9-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ex), FadeIn(top.axes), FadeIn(bot.axes), FadeIn(la), FadeIn(lo), FadeIn(hl)],
                      keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(ca), run_time=2.0, rate_func=linear)
            self.play(Create(co), run_time=1.5, rate_func=linear)

        ta = VGroup(Text(f"swings {A_SWING:.0f} km", font_size=TS, color=VC),
                    Text("no drift", font_size=TS, color=VC)).arrange(DOWN, buff=0.2).move_to([4.6, 1.15, 0])
        to = VGroup(Text("drifts", font_size=TS, color=NC),
                    Text("5° per day", font_size=TS, color=NC)).arrange(DOWN, buff=0.2).move_to([4.6, -1.65, 0])
        txt = ("The semi-major axis swings by about twelve kilometers, twice per orbit. But on average, it does not "
               "move. The node is different. It drifts steadily, about five degrees in one day.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ta), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(to), Indicate(co, color=NC, scale_factor=1.02), run_time=1.2)

        # three kinds of change (sketch)
        pl = Plot((-5.6, 0.4, -2.4, 1.6), (0, 10), (-1.2, 3.4))
        ts_ = np.linspace(0, 10, 900)
        sec = 0.28 * ts_
        lp = 0.7 * np.sin(2 * np.pi * ts_ / 7.5)
        sp = 0.18 * np.sin(2 * np.pi * ts_ / 0.35)
        c_all = pl.curve(ts_, sec + lp + sp, GREY_B, 4)
        c_lp = pl.curve(ts_, sec + lp, JC, 6)
        c_sec = pl.curve(ts_, sec, VC, 7)
        kinds = VGroup(Text("short-period: ~ one orbit", font_size=TS, color=GREY_B),
                       Text("long-period: weeks", font_size=TS, color=JC),
                       Text("secular: unbounded", font_size=TS, color=VC)).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(kinds, 5.6)
        kinds.move_to([3.65, 0.4, 0])
        sk2 = Text("sketch", font_size=TS, color=GREY_B).move_to([-2.6, 2.3, 0])
        txt = ("The orbit textbook sorts the changes into three kinds. Short period terms repeat within about one "
               "orbit. Long period terms take weeks or more. And secular terms drift steadily, and grow without bound.")
        with self.S(txt, cite="Vallado §9.2, pp. 614–615, Fig. 9-1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl.axes), FadeIn(sk2), Create(c_all)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(kinds[0]), Indicate(c_all, color=WHITE, scale_factor=1.02), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(c_lp), FadeIn(kinds[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(c_sec), FadeIn(kinds[2]), run_time=1.2)

        mean = VGroup(Text("mean elements:", font_size=TS, color=WHITE),
                      Text("wiggles averaged out", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        self.fitw(mean, 5.6)
        mean.move_to([3.65, -2.3, 0])
        txt = ("Mean elements average the short period wiggles away. What is left changes smoothly. That makes them "
               "useful for planning far ahead.")
        with self.S(txt, cite="Vallado §9.2, p. 616") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(mean), FadeOut(c_all), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(c_lp, color=JC, scale_factor=1.02), run_time=1.2)

        q = Text("ruins a long prediction?", font_size=TS, color=VC).move_to([-2.6, 2.3, 0])
        self.fitw(q, 6.0)
        with self.S("Time for a quick check. Which kind of term ruins a long prediction?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, pl.axes, c_lp, c_sec, kinds, mean], rt=0.8)
        self.wait(QPAUSE)

        txt = "The secular one. An error in a secular rate grows without bound. A periodic error stays bounded."
        with self.S(txt, cite="Vallado §9.2, p. 615") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(c_sec, color=VC, scale_factor=1.05), Indicate(kinds[2], color=VC, scale_factor=1.08),
                      run_time=1.5)
            with self.key_after(t, "Osculating elements wiggle. Mean elements show the steady drift.",
                                cite="Vallado §9.2, pp. 615–616") as t2:
                self.seq(t2, [(Indicate(c_sec, color=VC, scale_factor=1.03), 1.5)])

    # ==================================================================
    # 2 · The node drifts
    # ==================================================================
    def ch_node(self):
        hd = self.heading("2 · The node drifts")
        yq = -1.7
        eq_line = ok(Line([CX0 + 0.2, yq, 0], [-0.4, yq, 0], color=GREY_B, stroke_width=5))
        eql = Text("equator", font_size=TS, color=GREY_B).move_to([-5.6, yq - 0.4, 0])
        p0 = np.array([-5.9, 2.0, 0])
        n_round = np.array([-1.0, yq, 0])
        n_bulge = np.array([-2.5, yq, 0])
        round_path = dashed(p0, n_round, GREY_B, 5)
        d0 = (n_round - p0) / np.linalg.norm(n_round - p0)
        # a quadratic Bezier from p0, initially along d0, that ends at n_bulge
        ctrl = p0 + d0 * 2.2
        bulge_path = ok(CubicBezier(p0, p0 + (ctrl - p0) * 2 / 3, n_bulge + (ctrl - n_bulge) * 2 / 3, n_bulge,
                                    color=WHITE, stroke_width=7))
        pulls = VGroup()
        for s in (0.2, 0.4, 0.6):
            p = bulge_path.point_from_proportion(s)
            pulls.add(ok(arrow2(p, p + 0.65 * DOWN, JC, 6, 0.18)))
        sk = Text("sketch, effect exaggerated", font_size=TS, color=GREY_B).move_to([-3.3, 2.5, 0])
        txt = ("Why does the node drift? The bulge adds a pull toward the equator. So the satellite bends down a "
               "little earlier than over a round Earth.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 658–659, Fig. 9-3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(eq_line), FadeIn(eql), FadeIn(sk), Create(round_path)], rt=1.2)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[GrowArrow(a) for a in pulls], lag_ratio=0.3), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(bulge_path), run_time=1.5)

        q = Text("where does it cross?", font_size=TS, color=VC).move_to([RX, 2.2, 0])
        self.fitw(q, RW - 0.3)
        with self.S("Before I show it. Where does it cross the equator now?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        nd0 = Dot(n_round, radius=0.13, color=GREY_B)
        nd1 = Dot(n_bulge, radius=0.14, color=NC)
        l0 = Text("round Earth", font_size=TS, color=GREY_B).next_to(nd0, DOWN, buff=0.45)
        l0.shift((nd0.get_x() - 0.3 - l0.get_left()[0]) * RIGHT)
        l1 = Text("with bulge", font_size=TS, color=NC).next_to(nd1, DOWN, buff=0.45)
        l1.shift((nd1.get_x() + 0.3 - l1.get_right()[0]) * RIGHT)
        assert l1.get_right()[0] + 0.5 < l0.get_left()[0]
        nodes = VGroup(*[Dot(n_bulge + k * 1.0 * LEFT, radius=0.11, color=NC) for k in (1, 2)])
        west = ok(arrow2(n_bulge + np.array([-0.55, 0.35, 0]), n_bulge + np.array([-2.35, 0.35, 0]), NC, 6, 0.22))
        # h circles the spin axis (computed from the integrated orbit, side view, as in L1)
        O = np.array([RX, -2.4, 0])
        L = 3.0
        hz = L * np.cos(INC)
        rad = L * np.sin(INC)
        cz = O + hz * UP
        HAZ = np.unwrap(np.arctan2(HH[:, 1], HH[:, 0]))
        th0 = HAZ[0]

        def tip(az):
            ang = az - th0 - 35 * D2R
            return cz + np.array([rad * np.cos(ang), 0.24 * rad * np.sin(ang), 0])
        zax = ok(arrow2(O, O + (hz + 1.1) * UP, GREY_B, 6, 0.22))
        cone = ok(DashedVMobject(polyline([tip(th0 + a) for a in np.linspace(0, 2 * np.pi, 121)], GREY_B, 4),
                                 num_dashes=50))
        tt = ValueTracker(0.0)

        def h_now():
            az = np.interp(tt.get_value(), TT, HAZ)
            p = tip(az)
            return VGroup(ok(arrow2(O, p, NC, 7, 0.26)),
                          polyline([tip(a) for a in np.linspace(HAZ[0], az, 40)], NC, 6) if az < HAZ[0] - 1e-4
                          else VGroup())
        hv = always_redraw(h_now)
        top_l = Text("like a spinning top", font_size=TS, color=NC).move_to([RX, 2.2, 0])
        def hl_pos():
            p = tip(np.interp(tt.get_value(), TT, HAZ))
            u = (p - O) / np.linalg.norm(p - O)
            return O + 0.55 * (p - O) + 0.4 * np.array([u[1], -u[0], 0])
        hl = MathTex(r"\mathbf h", font_size=MS, color=NC).move_to(hl_pos())
        hl.add_updater(lambda m: m.move_to(hl_pos()))
        d20 = Text("20 days, integrated", font_size=TS, color=GREY_B).move_to([RX, 1.5, 0])
        txt = ("Early. It reaches the equator before the point it would reach over a round Earth. Orbit after orbit, "
               "the node of a prograde orbit like ours slides backward, to the west. The orbit plane turns about the spin axis, like a spinning top.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 658–659, Fig. 9-3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(nd0), FadeIn(nd1), FadeIn(l0), FadeIn(l1), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nodes[0]), run_time=0.5)
            self.play(FadeIn(nodes[1]), GrowArrow(west), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(zax), FadeIn(cone), FadeIn(hv), FadeIn(hl), FadeIn(top_l), FadeIn(d20), run_time=0.8)
            self.play(tt.animate.set_value(TT[-1]), run_time=max(1.5, t.remaining - 0.3), rate_func=linear)
        hv.clear_updaters()
        hl.clear_updaters()

        # what does not drift
        rb = MathTex(r"\bar R = \frac{\mu J_2 R^2}{4a^3\eta^3}\left(2 - 3\sin^2 i\right)", font_size=MT)
        self.fitw(rb, CX1 - CX0 - 0.6)
        rb.move_to([0, 1.9, 0])
        eta = MathTex(r"\eta = \sqrt{1 - e^2}", font_size=MS, color=GREY_B).move_to([0, 0.75, 0])
        nom = Text("averaged over one orbit: no mean anomaly left", font_size=TS, color=JC).move_to([0, -0.2, 0])
        self.fitw(nom, CX1 - CX0 - 0.6)
        zero = MathTex(r"\left(\frac{da}{dt}\right)_{\!sec} = \left(\frac{de}{dt}\right)_{\!sec} = "
                       r"\left(\frac{di}{dt}\right)_{\!sec} = 0", font_size=MT, color=VC).move_to([0, -1.75, 0])
        self.fitw(zero, CX1 - CX0 - 0.6)
        txt = ("Now average the J two potential over one orbit. The result depends on a, e and i only. The mean "
               "anomaly has dropped out. So J two cannot drift the mean semi-major axis. And with h z constant, e and "
               "i cannot drift either.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 649, 655–656, 662, Eq. (9-36)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rb), FadeIn(eta)], keep=[hd], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(nom), run_time=0.9)
            self.at(t, T[3][0])
            self.play(Write(zero), run_time=1.8)

        lag = MathTex(r"\dot\Omega = \frac{1}{n a^2 \eta\,\sin i}\,\frac{\partial \bar R}{\partial i}", font_size=MT,
                      color=NC).move_to([-2.8, -1.2, 0])
        drift = VGroup(Text("drift:", font_size=TX, color=WHITE),
                       MathTex(r"\Omega,\ \omega,\ M", font_size=MT, color=NC)).arrange(RIGHT, buff=0.3)
        drift.move_to([3.4, -0.6, 0])
        d3 = Text("D3: derive the rate", font_size=TS, color=GREY_B).move_to([3.4, -1.9, 0])
        self.fitw(d3, RW - 0.4)
        txt = ("Three angles do drift. The node, the argument of perigee, and the mean anomaly. For the node, a "
               "Lagrange equation turns that average into a rate. Work it out yourself, in derivation D "
               "three.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 647, 649") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(drift)], keep=[hd, rb, eta], rt=1.0)
            self.at(t, T[2][0])
            self.play(Write(lag), run_time=1.8)
            self.at(t, T[3][0])
            self.play(FadeIn(d3), run_time=0.8)

        # the computed curve
        pl, cur = self.rate_plot((-4.2, 4.6, -2.3, 2.1))
        ylab = MathTex(r"\dot\Omega\ \ (^\circ/\text{day})", font_size=MS, color=NC).move_to([-2.3, 2.55, 0])
        xlab = MathTex(r"i\ (^\circ)", font_size=MS, color=GREY_B).move_to([5.6, -2.3, 0])
        zl = dashed(pl.P(0, 0), pl.P(180, 0), GREY_B)
        info = Text("400 km, circular · computed", font_size=TS, color=GREY_B).move_to([2.4, 2.55, 0])
        west_l = Text("west", font_size=TS, color=NC).move_to(pl.P(40, -2.0))
        east_l = Text("east", font_size=TS, color=NC).move_to(pl.P(140, 2.0))
        polar = Dot(pl.P(90, 0), radius=0.12, color=VC)
        txt = ("Let's compute this rate at four hundred kilometers, for every inclination. Prograde orbits drift west. "
               "Retrograde orbits drift east. And a polar orbit does not drift at all.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 656, 660, Fig. 9-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl.axes), FadeIn(ylab), FadeIn(xlab), FadeIn(zl), FadeIn(info)], keep=[hd], rt=1.0)
            self.play(Create(cur), run_time=1.8, rate_func=linear)
            self.at(t, T[1][0])
            self.play(FadeIn(west_l), run_time=0.7)
            self.at(t, T[2][0])
            self.play(FadeIn(east_l), run_time=0.7)
            self.at(t, T[3][0])
            self.play(FadeIn(polar), run_time=0.5)
            self.play(Indicate(polar, color=VC, scale_factor=1.6), run_time=0.9)

        iss = Dot(pl.P(51.6, RATE_ISS), radius=0.13, color=VC)
        iss_l = VGroup(MathTex(r"51.6^\circ:\ {" + f"{RATE_ISS:.1f}" + r"}^\circ/\text{day}", font_size=MS, color=VC),
                       MathTex(rf"\text{{one turn}} \approx {TURN:.0f}\ \text{{days}}", font_size=MS, color=VC)
                       ).arrange(DOWN, buff=0.2)
        iss_l.move_to(pl.P(55, 6.2))
        txt = ("Our space station orbit sits here. Its plane turns about five degrees per day, to the west. One full "
               "turn takes about seventy two days.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(iss), run_time=0.5)
            self.play(Indicate(iss, color=VC, scale_factor=1.6), run_time=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(iss_l[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(iss_l[1]), run_time=0.8)
            with self.key_after(t, "On average, J two leaves a, e and i alone. It turns the node and the perigee.",
                                cite="Vallado §9.6.1, pp. 647, 656") as t2:
                self.seq(t2, [(Indicate(cur, color=NC, scale_factor=1.02), 1.5)])

    # ==================================================================
    # 3 · Sun-synchronous orbits
    # ==================================================================
    def ch_sun(self):
        hd = self.heading("3 · Sun-synchronous orbits")
        c = np.array([-3.4, -0.3, 0])
        R = 2.2
        sun = sun_disc(c)
        ring = ok(DashedVMobject(Circle(radius=R, color=GREY_B, stroke_width=4).move_to(c), num_dashes=60))
        th = ValueTracker(0.0)
        mode = {"turn": False, "off": 0.0}

        def now():
            a = th.get_value()
            node = (a + mode["off"]) if mode["turn"] else 50.0
            g, E = self.sun_earth(c, R, a, node)
            to_sun = (c - E) / np.linalg.norm(c - E)
            g.add(dashed(E, E + 1.3 * to_sun, SUNC))
            s0 = np.degrees(np.arctan2(to_sun[1], to_sun[0]))
            n0 = node
            # the angle between the line of nodes and the Sun line, drawn at the Earth
            d = (n0 - s0 + 180) % 360 - 180
            g.add(angle_arc(E, 0.55, s0, s0 + d, VC, 5))
            return g
        se = always_redraw(now)
        rate = VGroup(MathTex(r"\dot\Omega_\odot = \frac{360^\circ}{365.2422\ \text{days}}", font_size=MT, color=SUNC),
                      MathTex(rf"= {SUN * DD:.4f}^\circ/\text{{day}}", font_size=MT, color=SUNC)).arrange(DOWN, buff=0.3)
        self.fitw(rate, RW - 0.4)
        rate.move_to([RX + 0.3, 1.6, 0])
        txt = ("Now use this drift on purpose. The Earth goes once around the Sun in a year. So the mean Sun moves "
               "east by just under one degree per day.")
        with self.S(txt, cite="Vallado §11.4.1, p. 863") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sun), FadeIn(ring), FadeIn(se)], rt=1.0)
            self.at(t, T[1][0])
            self.play(th.animate.set_value(30), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(rate[0]), run_time=1.0)
            self.play(FadeIn(rate[1]), run_time=0.8)

        fixed = Text("plane fixed in space", font_size=TS, color=GREY_B).move_to([RX + 0.3, -0.3, 0])
        chg = Text("angle to the Sun changes", font_size=TS, color=VC).move_to([RX + 0.3, -1.0, 0])
        self.fitw(chg, RW - 0.8)
        txt = ("A plane that stays fixed in space meets the Sun at a different angle each season. Three months later, "
               "the angle has changed by ninety degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(fixed), run_time=0.8)
            self.play(th.animate.set_value(120), FadeIn(chg), run_time=max(1.5, T[1][1] - (self.renderer.time - t.start)),
                      rate_func=linear)

        turn = Text("node turns with the Sun", font_size=TS, color=NC).move_to([RX + 0.3, -0.3, 0])
        same = Text("angle to the Sun stays", font_size=TS, color=VC).move_to([RX + 0.3, -1.0, 0])
        self.fitw(turn, RW - 0.8)
        self.fitw(same, RW - 0.8)
        txt = ("Now match the node rate to the Sun's rate. The line of nodes then keeps a constant angle to the Sun. "
               "That is a Sun synchronous orbit.")
        with self.S(txt, cite="Vallado §11.4.1, pp. 862–863") as t:
            T = self.sent_times(t, txt)
            mode["off"] = 50.0 - th.get_value()
            mode["turn"] = True
            self.play(FadeOut(fixed), FadeOut(chg), FadeIn(turn), FadeIn(same), run_time=1.0)
            self.play(th.animate.set_value(300), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)
        se.clear_updaters()

        # prediction: east or west -> retrograde
        pl, cur = self.rate_plot((-4.2, 4.6, -2.3, 2.1))
        ylab = MathTex(r"\dot\Omega\ \ (^\circ/\text{day})", font_size=MS, color=NC).move_to([-2.3, 2.55, 0])
        xlab = MathTex(r"i\ (^\circ)", font_size=MS, color=GREY_B).move_to([5.6, -2.3, 0])
        zl = dashed(pl.P(0, 0), pl.P(180, 0), GREY_B)
        q = Text("east or west?", font_size=TX, color=VC).move_to([2.6, 2.55, 0])
        with self.S("Before I show it. Must this node move east, or west?", tone="question") as t:
            self.swap([FadeIn(pl.axes), FadeIn(ylab), FadeIn(xlab), FadeIn(zl), FadeIn(cur), FadeIn(q)], keep=[hd],
                      rt=1.0)
        self.wait(PAUSE)

        sline = polyline([pl.P(0, SUN * DD), pl.P(180, SUN * DD)], SUNC, 5)
        sdot = Dot(pl.P(I_SS400, SUN * DD), radius=0.13, color=VC)
        slab = Text("Sun", font_size=TS, color=SUNC).move_to(pl.P(18, SUN * DD) + 0.35 * UP)
        sl = MathTex(rf"i \approx {I_SS400:.0f}^\circ", font_size=MS, color=VC).move_to(pl.P(70, 3))
        retro = Text("retrograde", font_size=TX, color=VC).move_to([2.6, 2.55, 0])
        txt = ("East, with the Sun. So the node rate must be positive. On our curve, that needs an inclination above "
               "ninety degrees. The orbit is retrograde.")
        with self.S(txt, cite="Vallado §11.4.1, p. 863; §9.6.1, Fig. 9-4") as t:
            T = self.sent_times(t, txt)
            self.play(Create(sline), FadeIn(slab), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sdot), FadeIn(sl), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeOut(q), FadeIn(retro), run_time=0.8)

        # inclination against altitude (computed)
        p2 = Plot((-4.0, 4.8, -2.2, 1.9), (300, 1200), (96, 101), xticks=(300, 800, 1200), yticks=(97, 100))
        c2 = p2.curve(H_GRID, I_SS, NC, 7)
        y2 = Text("Sun-synchronous inclination (°)", font_size=TS, color=NC).move_to([-0.4, 2.5, 0])
        x2 = Text("km", font_size=TS, color=GREY_B).move_to([5.6, -2.2, 0])
        d8 = Dot(p2.P(800, I_SS800), radius=0.13, color=VC)
        l8 = MathTex(rf"800\ \mathrm{{km}}:\ {I_SS800:.1f}^\circ", font_size=MS, color=VC).move_to(p2.P(560, 99.7))
        d4 = Text("D4: solve for i yourself", font_size=TS, color=GREY_B).move_to([2.6, -1.3, 0])
        txt = ("Across this range of low orbits, the inclination is about ninety seven to one hundred "
               "degrees. At eight hundred kilometers, it is ninety eight point six. Solve for the inclination yourself, "
               "in derivation D four.")
        with self.S(txt, cite="Vallado §11.4.1, pp. 863, 865 (Eq. 11-14, Example 11-2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(p2.axes), FadeIn(y2), FadeIn(x2)], keep=[hd], rt=1.0)
            self.play(Create(c2), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(d8), FadeIn(l8), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(d4), run_time=0.8)

        # local time of the node
        Ec = np.array([LX + 0.3, -0.35, 0])
        Re_ = 1.5
        earth = earth_disc(Ec, Re_)
        SDIR = 45.0                                   # direction of the Sun from the Earth (noon)
        night = ok(AnnularSector(inner_radius=0, outer_radius=Re_, angle=PI, start_angle=(SDIR + 90) * D2R,
                                 fill_color=BLACK, fill_opacity=0.5, stroke_width=0).move_arc_center_to(Ec))
        sunr = sun_disc(Ec + 3.3 * dirv(SDIR), 0.35)
        sray = ok(arrow2(Ec + 2.75 * dirv(SDIR), Ec + (Re_ + 0.15) * dirv(SDIR), SUNC, 5, 0.2))
        nod_ang = SDIR - 60.0                         # 08:00 = four hours (60 deg) before noon
        ndir = dirv(nod_ang)
        orbit_line = ok(Line(Ec - 2.4 * ndir, Ec + 2.4 * ndir, color=NC, stroke_width=6))
        an = Dot(Ec + 2.1 * ndir, radius=0.13, color=NC)
        anl = Text("node at 08:00", font_size=TS, color=NC).next_to(an, UR, buff=0.1)
        names = VGroup(Text("named by the local time", font_size=TS, color=WHITE),
                       Text("of the ascending node", font_size=TS, color=WHITE),
                       Text("e.g. an 0800 orbit", font_size=TS, color=VC)).arrange(DOWN, buff=0.2)
        self.fitw(names, RW - 0.8)
        names.move_to([RX + 0.2, 1.4, 0])
        uses = VGroup(VGroup(Text("steady sunlight", font_size=TS, color=SUNC),
                             Text("for the solar cells", font_size=TS, color=SUNC)).arrange(DOWN, buff=0.15),
                      Text("same viewing conditions", font_size=TS, color=SUNC)).arrange(DOWN, buff=0.35)
        self.fitw(uses, RW - 0.8)
        uses.move_to([RX + 0.2, -1.6, 0])
        txt = ("Then the satellite crosses the equator at the same local time, day after day. Such orbits are named by "
               "the local time of the ascending node. An eight o'clock orbit reaches its ascending node at eight in "
               "the morning.")
        with self.S(txt, cite="Vallado §11.4.1, p. 864, Fig. 11-11") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(night), FadeIn(sunr), FadeIn(sray), Create(orbit_line), FadeIn(an)],
                      keep=[hd], rt=1.2)
            self.play(FadeIn(anl), run_time=0.6)
            self.at(t, T[1][0])
            self.play(FadeIn(names[0]), FadeIn(names[1]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(names[2]), run_time=0.8)

        txt = "That gives the solar cells a steady supply of sunlight, and the cameras the same viewing conditions."
        with self.S(txt, cite="Vallado §11.4.1, p. 862") as t:
            self.seq(t, [(FadeIn(uses[0]), 1.0), (FadeIn(uses[1]), 1.0)])

        # keeping it: the window (sketch of the drift profile)
        pw = Plot((-5.6, -0.4, -2.2, 1.6), (0, 10), (-1.25, 1.25))
        win = VGroup(dashed(pw.P(0, 1), pw.P(10, 1), GREY_B), dashed(pw.P(0, -1), pw.P(10, -1), GREY_B))
        ts_ = np.linspace(0, 5, 100)
        arc1 = [(t_, 1 - 2 * 4 * (t_ / 5) * (1 - t_ / 5)) for t_ in ts_]
        drift = VGroup(pw.curve([a for a, _ in arc1], [b for _, b in arc1], NC, 6),
                       pw.curve([a + 5 for a, _ in arc1], [b for _, b in arc1], NC, 6))
        burns = VGroup(*[Dot(pw.P(x, 1), radius=0.12, color=VC) for x in (0, 5, 10)])
        wl = Text("window", font_size=TS, color=GREY_B).move_to(pw.P(5, 1) + 0.45 * UP)
        nl = MathTex(r"\Delta\Omega", font_size=MS, color=NC).move_to([-4.9, 2.25, 0])
        tl = Text("time", font_size=TS, color=GREY_B).move_to(pw.P(9.0, -1.25) + 0.45 * DOWN)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to(pw.P(2.5, -1.25) + 0.45 * DOWN)
        keep = VGroup(Text("rate: most sensitive to i", font_size=TS, color=WHITE),
                      Text("the Sun's pull drifts i", font_size=TS, color=SUNC),
                      Text("burns change i, overshoot", font_size=TS, color=VC)).arrange(DOWN, aligned_edge=LEFT,
                                                                                        buff=0.4)
        self.fitw(keep, 5.9)
        keep.move_to([3.45, 0.0, 0])
        txt = ("The match does not hold by itself. The node rate is most sensitive to the inclination. And the Sun's "
               "own pull slowly drifts the inclination. So operators burn out of plane, to change the inclination. They overshoot on "
               "purpose, so the node drifts back through its window.")
        with self.S(txt, cite="Vallado §11.4.1, pp. 865–867, Eq. (11-17), Fig. 11-13") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pw.axes), FadeIn(win), FadeIn(wl), FadeIn(nl), FadeIn(tl), FadeIn(sk)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(keep[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(keep[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(keep[2]), FadeIn(burns[0]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(Create(drift[0]), FadeIn(burns[1]), run_time=1.2)
            self.play(Create(drift[1]), FadeIn(burns[2]), run_time=1.2)

        # quick check: inclination a little too high (zoomed computed curve)
        p3 = Plot((-4.4, 1.4, -2.2, 1.9), (I_SS400 - 2, I_SS400 + 2), (SUN * DD - 0.45, SUN * DD + 0.45))
        i3 = np.linspace(I_SS400 - 2, I_SS400 + 2, 81)
        c3 = p3.curve(i3, [node_rate(A0, 0.0, x * D2R) * DD for x in i3], NC, 7)
        s3 = polyline([p3.P(I_SS400 - 2, SUN * DD), p3.P(I_SS400 + 2, SUN * DD)], SUNC, 5)
        s3l = Text("Sun", font_size=TS, color=SUNC).move_to(p3.P(I_SS400 - 1.4, SUN * DD) + 0.4 * UP)
        x3 = MathTex(r"i", font_size=MS, color=GREY_B).move_to(p3.P(I_SS400 + 2, SUN * DD - 0.45) + np.array([0.5, 0, 0]))
        y3 = MathTex(r"\dot\Omega", font_size=MS, color=NC).move_to([-4.9, 2.3, 0])
        z3 = Text("400 km · computed, zoomed", font_size=TS, color=GREY_B).move_to([-0.7, 2.5, 0])
        nom = Dot(p3.P(I_SS400, SUN * DD), radius=0.12, color=WHITE)
        q = VGroup(Text("i a little too high:", font_size=TS, color=VC),
                   Text("node east or west", font_size=TS, color=VC),
                   Text("of the Sun?", font_size=TS, color=VC)).arrange(DOWN, buff=0.2)
        self.fitw(q, 4.4)
        q.move_to([4.3, 1.3, 0])
        with self.S("Time for a quick check. Your inclination is a little too high. Does the node run east or west of "
                    "the Sun?", tone="question") as t:
            self.swap([FadeIn(p3.axes), FadeIn(c3), FadeIn(s3), FadeIn(s3l), FadeIn(x3), FadeIn(y3), FadeIn(z3),
                       FadeIn(nom), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        ihi = I_SS400 + 1.0
        dhi = Dot(p3.P(ihi, node_rate(A0, 0.0, ihi * D2R) * DD), radius=0.13, color=VC)
        up = ok(arrow2(p3.P(ihi, SUN * DD), p3.P(ihi, node_rate(A0, 0.0, ihi * D2R) * DD) + 0.12 * DOWN, VC, 5, 0.18))
        ans = VGroup(Text("faster than the Sun:", font_size=TS, color=VC),
                     Text("the node runs east", font_size=TS, color=VC)).arrange(DOWN, buff=0.2)
        self.fitw(ans, 4.4)
        ans.move_to([4.3, -0.9, 0])
        txt = ("East. A higher inclination gives a faster eastward node. So the node runs ahead of the Sun.")
        with self.S(txt, cite="Vallado §11.4.1, pp. 865–866, Eq. (11-17)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(dhi), GrowArrow(up), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(ans), run_time=0.9)
            with self.key_after(t, "Sun synchronous orbits are retrograde. J two turns the node east, in step with the Sun.",
                                cite="Vallado §11.4.1, p. 863") as t2:
                self.seq(t2, [(Indicate(c3, color=NC, scale_factor=1.03), 1.5)])

    # ==================================================================
    # 4 · The critical inclination
    # ==================================================================
    def ch_crit(self):
        hd = self.heading("4 · The critical inclination")
        wd = MathTex(r"\dot\omega = \tfrac34\, n J_2 \left(\frac{R}{p}\right)^2", r"\left(5\cos^2 i - 1\right)",
                     font_size=MT)
        wd[1].set_color(PC)
        md = MathTex(r"\dot M = n\left[1 + \tfrac34 J_2\left(\frac{R}{p}\right)^2\eta\,\left(3\cos^2 i - 1\right)\right]",
                     font_size=MS, color=GREY_B)
        self.fitw(wd, CX1 - CX0 - 0.6)
        self.fitw(md, CX1 - CX0 - 0.6)
        wd.move_to([0, 1.8, 0])
        md.move_to([0, 0.3, 0])
        pdef = MathTex(r"p = a(1 - e^2)", font_size=MS, color=GREY_B).move_to([0, -0.9, 0])
        txt = ("The perigee drifts too. Its rate carries the factor five cosine squared i, minus one. The mean anomaly "
               "also gets a small J two term, on top of n.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 651–652, Eqs. (9-39), (9-41)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Write(wd[0])], rt=1.2)
            self.play(Write(wd[1]), FadeIn(pdef), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(wd[1], color=PC, scale_factor=1.1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(md), run_time=1.0)

        q = Text("perigee stops turning at which i?", font_size=TX, color=VC).move_to([0, -2.1, 0])
        self.fitw(q, CX1 - CX0 - 0.6)
        with self.S("Before I show it. At which inclination does the perigee stop turning?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        pl = Plot((-5.2, 1.0, -2.2, 1.6), (0, 180), (-6, 18), xticks=(0, 90, 180), yticks=(0, 15))
        cur = pl.curve(I_GRID / D2R, AR, PC, 7)
        y0 = dashed(pl.P(0, 0), pl.P(180, 0), GREY_B)
        yl = MathTex(r"\dot\omega\ \ (^\circ/\text{day})", font_size=MS, color=PC).move_to([-3.0, 2.35, 0])
        z1 = Dot(pl.P(I_CRIT, 0), radius=0.13, color=VC)
        z2 = Dot(pl.P(180 - I_CRIT, 0), radius=0.13, color=VC)
        zl = VGroup(MathTex(rf"5\cos^2 i = 1", font_size=MS, color=VC),
                    MathTex(rf"i = {I_CRIT:.1f}^\circ,\ {180 - I_CRIT:.1f}^\circ", font_size=MS, color=VC),
                    Text("critical inclination", font_size=TX, color=VC)).arrange(DOWN, buff=0.35)
        self.fitw(zl, 5.0)
        zl.move_to([4.0, 0.3, 0])
        info = Text("400 km · computed", font_size=TS, color=GREY_B).move_to([4.0, -2.2, 0])
        txt = ("Where five cosine squared i equals one. That happens at sixty three point four degrees, and again at one "
               "hundred sixteen point six. This is the critical inclination.")
        with self.S(txt, cite="Vallado §9.6.1, p. 660") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl.axes), FadeIn(y0), FadeIn(yl), FadeIn(info)], keep=[hd], rt=1.0)
            self.play(Create(cur), run_time=1.5)
            self.play(FadeIn(zl[0]), run_time=0.7)
            self.at(t, T[1][0])
            self.play(FadeIn(z1), FadeIn(z2), FadeIn(zl[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(zl[2]), run_time=0.8)

        # the line of apsides: turning at 45 deg, fixed at the critical inclination (sketch)
        F1, F2 = np.array([-3.3, -0.3, 0]), np.array([3.3, -0.3, 0])
        w = ValueTracker(0.0)
        ae, ee = 1.45, 0.5

        def pair():
            g = VGroup()
            for F, rel in ((F1, REL45), (F2, 0.0)):
                wd_ = 90 + w.get_value() * rel / REL45
                g.add(polyline(ellipse_pts(F, ae, ee, wd_), GREY_B, 5))
                per = F + ae * (1 - ee) * dirv(wd_)
                apo = F - ae * (1 + ee) * dirv(wd_)
                g.add(ok(Line(apo, per, color=PC, stroke_width=5)))
                g.add(Dot(per, radius=0.11, color=PC))
            return g
        pr = always_redraw(pair)
        e1, e2 = earth_disc(F1, 0.3), earth_disc(F2, 0.3)
        c1 = MathTex(r"i = 45^\circ", font_size=MS, color=WHITE).move_to([F1[0], 2.45, 0])
        c2 = MathTex(rf"i = {I_CRIT:.1f}^\circ", font_size=MS, color=VC).move_to([F2[0], 2.45, 0])
        sk = Text("line of apsides · sketch, rate exaggerated", font_size=TS, color=GREY_B).move_to([0, -2.75, 0])
        self.fitw(sk, CX1 - CX0 - 0.6)
        txt = ("Here is what that means. At forty five degrees, the long axis of the orbit turns, orbit after orbit. At the "
               "critical inclination, J two leaves it in place.")
        with self.S(txt, cite="Vallado §9.6.1, pp. 660–661, Fig. 9-5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e1), FadeIn(e2), FadeIn(pr), FadeIn(c1), FadeIn(c2), FadeIn(sk)], keep=[hd], rt=1.0)
            self.play(w.animate.set_value(140), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)
        pr.clear_updaters()

        # Molniya
        Ec = np.array([LX - 0.4, -0.9, 0])
        earth = earth_disc(Ec, 0.45)
        mol = polyline(ellipse_pts(Ec, 2.05, 0.72, -90.0 + 0.0), NC, 6)
        mol.rotate(-20 * D2R, about_point=Ec)
        eqd = dashed(Ec + 2.6 * LEFT, Ec + 2.6 * RIGHT, GREY_B)
        apo = Ec + 2.05 * (1 + 0.72) * dirv(70)
        mol_apo = Dot(apo, radius=0.13, color=VC)
        apl = Text("apogee: north", font_size=TS, color=VC).next_to(mol_apo, RIGHT, buff=0.25)
        info = VGroup(Text("Molniya orbits", font_size=TX, color=WHITE),
                      Text("Soviet communications", font_size=TS, color=GREY_B),
                      MathTex(rf"i \approx {I_CRIT:.1f}^\circ", font_size=MS, color=VC)).arrange(DOWN, buff=0.3)
        self.fitw(info, RW - 0.8)
        info.move_to([RX + 0.4, 0.6, 0])
        sk2 = Text("side view · sketch", font_size=TS, color=GREY_B).move_to([RX + 0.4, -2.2, 0])
        assert apo[1] < CY1 - 0.1
        txt = ("The Soviet Union used this for its Molniya communication orbits. They are very eccentric, with the "
               "apogee high over the northern latitudes. Near the critical inclination, it can stay there for a long "
               "time.")
        with self.S(txt, cite="Vallado §9.9.2, pp. 714–715; §9.6.1, p. 660") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(eqd), FadeIn(info[0]), FadeIn(info[1]), FadeIn(sk2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(mol), run_time=1.5)
            self.play(FadeIn(mol_apo), FadeIn(apl), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(info[2]), run_time=0.8)
            with self.key_after(t, "At the critical inclination, J two does not turn the perigee.",
                                cite="Vallado §9.6.1, p. 660") as t2:
                self.seq(t2, [(Indicate(info[2], color=VC, scale_factor=1.1), 1.5)])

    # ==================================================================
    # 5 · Measure a drift rate
    # ==================================================================
    def ch_fit(self):
        hd = self.heading("5 · Measure a drift rate")
        days = TT / DAY
        pw = Plot((-4.6, 5.6, -2.2, 1.9), (0, DAYS), (0, 360), xticks=(0, 10, 20), yticks=(0, 180, 360))
        # wrapped: draw as two pieces (no vertical line at the jump)
        cw1 = pw.curve(days[:WRAP_K + 1], np.degrees(OM_W[:WRAP_K + 1]), NC, 6)
        cw2 = pw.curve(days[WRAP_K + 1:], np.degrees(OM_W[WRAP_K + 1:]), NC, 6)
        yl = MathTex(r"\Omega\ (^\circ)", font_size=MS, color=NC).move_to([-3.6, 2.55, 0])
        xl = Text("days", font_size=TS, color=GREY_B).move_to([6.1, -1.3, 0])
        wl = Text("wrapped to 0…360°", font_size=TS, color=VC).move_to(pw.P(14, 200))
        txt = ("In the notebook, you measure these rates yourself. A propagation gives you osculating angles. They "
               "are wrapped into one turn. Here is the node of our orbit, over twenty days.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(pw.axes), FadeIn(yl), FadeIn(xl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(wl), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Create(cw1), run_time=1.2, rate_func=linear)
            self.play(Create(cw2), run_time=1.2, rate_func=linear)

        q = Text("one clean rate?", font_size=TX, color=VC).move_to([2.6, 2.55, 0])
        with self.S("How do you get one clean rate out of this?", tone="question") as t:
            self.play(FadeIn(q), Indicate(cw2, color=VC, scale_factor=1.02), run_time=1.2)
        self.wait(PAUSE)

        lo_u = np.degrees(OM_U).min()
        hi_u = np.degrees(OM_U).max()
        pu = Plot((-4.6, 5.6, -2.2, 1.9), (0, DAYS), (-70, 50), xticks=(0, 10, 20), yticks=(-60, 0, 40))
        assert lo_u > -70 and hi_u < 50
        cu = pu.curve(days, np.degrees(OM_U), NC, 6)
        cu.set_stroke(width=9)
        fit = dashed(pu.P(0, np.degrees(np.polyval(FIT, 0))), pu.P(DAYS, np.degrees(np.polyval(FIT, DAYS * DAY))),
                     VC, 4)
        fl = MathTex(rf"\text{{fit: }}{{{RATE_FIT:.1f}}}^\circ/\text{{day}}", font_size=MS, color=VC).move_to(pu.P(13, 25))
        s1 = Text("1 · unwrap", font_size=TX, color=NC).move_to([2.2, 2.55, 0])
        s2 = Text("2 · fit a straight line", font_size=TX, color=VC).move_to(pu.P(6.5, -45))
        txt = ("Two steps. First, unwrap the angle, so it is continuous. Then fit a straight line. Over many orbits, "
               "the wiggles average out. The slope is the secular rate.")
        with self.S(txt, cite="lesson m04 L2, Measuring a secular rate; Vallado §9.6.1, p. 660") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pu.axes)], keep=[hd, yl, xl], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(s1), Create(cu), run_time=1.5, rate_func=linear)
            self.at(t, T[2][0])
            self.play(FadeIn(s2), Create(fit), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(fl), run_time=0.8)

        # quick check: a quarter of an orbit
        hrs = TT / 3600
        mz = TT <= 1.5 * TP
        z_y = np.degrees(OM_U[mz])
        pz = Plot((-4.6, 1.6, -2.2, 1.9), (0, 1.5 * TP / 3600), (z_y.min() - 0.05, z_y.max() + 0.05))
        cz = pz.curve(hrs[mz], z_y, NC, 6)
        tl = pz.curve([0, 1.5 * TP / 3600], [np.degrees(np.polyval(FIT, 0)), np.degrees(np.polyval(FIT, 1.5 * TP))],
                      VC, 5)
        zy = MathTex(r"\Omega", font_size=MS, color=NC).move_to([-5.1, 2.4, 0])
        zx = Text("first 1.5 orbits", font_size=TS, color=GREY_B).move_to([-1.5, -2.65, 0])
        q2 = VGroup(Text("quarter orbit only:", font_size=TS, color=VC),
                    Text("the right rate?", font_size=TS, color=VC)).arrange(DOWN, buff=0.2)
        self.fitw(q2, 4.4)
        q2.move_to([4.2, 1.5, 0])
        with self.S("Time for a quick check. You fit over just a quarter of an orbit. Do you get the right rate?",
                    tone="question") as t:
            self.swap([FadeIn(pz.axes), FadeIn(cz), FadeIn(tl), FadeIn(zy), FadeIn(zx), FadeIn(q2)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        segs = VGroup()
        for ph in (PH_LO, PH_HI):
            m = (TT >= ph * TP) & (TT <= ph * TP + 0.25 * TP)
            k = np.polyfit(TT[m], OM_U[m], 1)
            ta, tb = TT[m][0] - 0.05 * TP, TT[m][-1] + 0.05 * TP
            segs.add(pz.curve([ta / 3600, tb / 3600], [np.degrees(np.polyval(k, ta)), np.degrees(np.polyval(k, tb))],
                              RED, 7))
        rng = VGroup(MathTex(r"\text{quarter orbit:}", font_size=MS, color=RED),
                     MathTex(rf"{{{Q_LO_S}}}\ \dots\ {{{Q_HI_S}}}^\circ/\text{{day}}", font_size=MS, color=RED),
                     MathTex(rf"\text{{20 days: }}{{{RATE_FIT:.1f}}}^\circ/\text{{day}}", font_size=MS, color=VC)
                     ).arrange(DOWN, buff=0.35)
        self.fitw(rng, 4.4)
        rng.move_to([4.2, -1.0, 0])
        lo_w, hi_w = words(Q_LO), words(Q_HI)
        txt = (f"No. The wiggle has not averaged out yet. Depending on the start, the rate comes out between minus "
               f"{lo_w} and minus {hi_w} degrees per day. Over twenty days, the fit gives minus five.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q2), Create(segs[0]), Create(segs[1]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(rng[0]), FadeIn(rng[1]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(rng[2]), run_time=0.8)
            with self.key_after(t, "Unwrap the angle. Then fit one straight line, over many orbits.", cite=None) as t2:
                self.seq(t2, [(Indicate(tl, color=VC, scale_factor=1.03), 1.5)])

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

        def box(i):
            x0, y0 = cells[i]
            return x0 + 0.5, x0 + cw - 0.5, y0 + 0.95, y0 + ch - 0.35

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: a wiggles, node drifts
        x0, x1, y0, y1 = box(0)
        ym = (y0 + y1) / 2
        xs = np.linspace(0, 1, 160)
        g = VGroup(polyline([[x0 + (x1 - x0) * x, ym + 0.45 + 0.22 * np.cos(2 * np.pi * 8 * x), 0] for x in xs], VC, 4),
                   polyline([[x0 + (x1 - x0) * x, ym - 0.1 - 0.75 * x, 0] for x in xs], NC, 6))
        out.append(VGroup(g, cap(0, Text("mean: wiggles out", font_size=TS))))
        # 2: node rate curve
        x0, x1, y0, y1 = box(1)
        pl = Plot((x0, x1, y0, y1), (0, 180), (-9, 9))
        g = VGroup(dashed(pl.P(0, 0), pl.P(180, 0), GREY_B), pl.curve(I_GRID / D2R, NR, NC, 5))
        out.append(VGroup(g, cap(1, MathTex(r"\dot\Omega:\ \text{west, 0, east}", font_size=MS))))
        # 3: Sun and the plane
        x0, x1, y0, y1 = box(2)
        c = np.array([(x0 + x1) / 2 - 0.4, (y0 + y1) / 2, 0])
        gg, E = self.sun_earth(c, 1.0, 20, 70, re=0.2, ll=0.6)
        g = VGroup(sun_disc(c, 0.25), gg)
        out.append(VGroup(g, cap(2, Text("turns with the Sun", font_size=TS))))
        # 4: critical inclination: fixed line of apsides
        x0, x1, y0, y1 = box(3)
        F = np.array([(x0 + x1) / 2 + 0.25, (y0 + y1) / 2 - 0.2, 0])
        g = VGroup(polyline(ellipse_pts(F, 0.75, 0.5, 90 + 90), GREY_B, 4), earth_disc(F, 0.15),
                   ok(Line(F + 0.75 * 1.5 * RIGHT, F + 0.75 * 0.5 * LEFT, color=PC, stroke_width=5)))
        g.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        out.append(VGroup(g, cap(3, MathTex(rf"i = {I_CRIT:.1f}^\circ:\ \dot\omega = 0", font_size=MS))))
        # 5: unwrap and fit
        x0, x1, y0, y1 = box(4)
        g = VGroup(polyline([[x0 + (x1 - x0) * x, y1 - 0.2 - (y1 - y0 - 0.4) * x + 0.06 * np.sin(2 * np.pi * 14 * x), 0]
                             for x in xs], NC, 5),
                   polyline([[x0, y1 - 0.2, 0], [x1, y0 + 0.2, 0]], VC, 5))
        out.append(VGroup(g, cap(4, Text("unwrap, fit a line", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Osculating elements wiggle, mean elements show the drift. J two turns the node, west for prograde "
               "orbits, east for retrograde ones. A Sun synchronous orbit turns its node with the Sun.")
        with self.S(txt, cite="Vallado §9.2, p. 616; §9.6.1, Fig. 9-4; §11.4.1, p. 863", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=NC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("At the critical inclination, the perigee stays put. And to measure a rate, unwrap, then fit a line over "
               "many orbits.")
        with self.S(txt, cite="Vallado §9.6.1, p. 660", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("three functions  ·  gnclab check m04.L2", font_size=TX, color=GREY_B),
                     Text("derive D3, D4, D5  ·  read: frozen orbits", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the three functions, and run the lesson check. Derive D "
                    "three, D four and D five on paper. And read the part on frozen orbits.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
