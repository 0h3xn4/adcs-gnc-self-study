"""m04.L1 - Cowell's method and the J2 acceleration (animated lecture).

Built on the approved M01 lectures and M03 L1-L4 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M03):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the J2 pull is the numerical gradient of the potential, the example
  orbits are integrated, and the energy wiggle, the swing of a, h_z and the steps of the
  variable-step integrator are real computations;
- all pictures are flat 2-D sketches; exaggerated shapes are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m04.py, lesson m04 L1): the lecture does not show or say the
components of the J2 acceleration (derivation D1) and the code below does not contain them
either: the J2 pull is the complex-step gradient of U_J2. It does not expand the J2 term of
the energy (derivation D2; only E = v^2/2 - U0 - U_J2, as in the lesson), it gives no J2
acceleration in mm/s^2 and no radial component as a function of latitude (drills
m04.j2-accel), no J2 energy term in kJ/kg (drill m04.j2-energy), no node rate (Lesson 2), no
recommended rtol/atol and no error-versus-rtol curve (the notebook's tolerance study is a
prediction exercise). It names D1, D2, the notebook and "gnclab check m04.L1" instead.

Course conventions (lesson m04 L1): a = +grad U (Vallado §8.2), U0 = mu/r,
U_J2 = -(mu/r) J2 (R/r)^2 P2(z/r), P2(x) = (3x^2 - 1)/2 (Vallado Eqs. 8-20, 8-21, 8-11),
ECI z = the Earth's spin axis, fixed in inertial space; E = v^2/2 - U0 - U_J2. SI units,
mu, R_E, J2 as in the lesson. Every cited narration block is listed in
L1_cowell_and_j2.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp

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
RC = WHITE                        # position r, full energy E
VC = YELLOW                       # velocity, two-body energy, highlights
GC = RED                          # point-mass gravity
JC = GREEN                        # J2: bulge, its pull, its potential
DC = ORANGE                       # drag
SC_ = "#58c4dd"                   # Sun and Moon; h (the course's BLUE accent)
HC = "#58c4dd"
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

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (lesson; Vallado constants: 398 600.4418 km^3/s^2)
R_E = 6378137.0                   # m (lesson; Vallado constants: 6378.137 km)
J2 = 1.08262668e-3                # lesson; Vallado constants: J2 0.001 082 626 7, C20bar -484.1653717e-6
B_E = 6356751.6005629             # m, semi-minor axis (Vallado constants page)
assert abs(-(-484.1653717e-6) * np.sqrt(5) - J2) < 1e-11        # Eq. (8-23): lesson value = -C20bar sqrt(5)
assert f"{J2 * 1e3:.2f}" == "1.08"
J3 = -2.5327e-6                   # Vallado constants table
J2_J3 = J2 / abs(J3)
assert 400 < J2_J3 < 450 and round(J2_J3, -1) == 430          # "more than four hundred times"
assert round((R_E - B_E) / 1e3) == 21 and f"{R_E / 1e3:.0f}" == "6378" and f"{B_E / 1e3:.0f}" == "6357"


def U_j2(r):
    """Vallado Eq. (8-21), l = 2 zonal term, with J2 = -C20 (Eq. 8-20) and P2 from Eq. (8-11).
    Written so that it also takes complex arguments (complex-step gradient below)."""
    rr = np.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
    s = r[2] / rr
    return -(MU / rr) * J2 * (R_E / rr) ** 2 * 0.5 * (3 * s * s - 1)


def a_j2(r):
    """a = +grad U_J2 (Vallado §8.2, p. 522), by the complex-step derivative: exact to rounding,
    and no closed-form components are written in this file (derivation D1)."""
    g = np.zeros(3)
    h = 1e-20
    for k in range(3):
        rc = np.array(r, dtype=complex)
        rc[k] += 1j * h
        g[k] = U_j2(rc).imag / h
    return g


def deriv(t, y, j2=True):
    """Cowell's formulation as six first-order equations (Vallado §8.4, Eq. 8-3 and p. 526)."""
    r = y[:3]
    n = np.linalg.norm(r)
    acc = -MU * r / n ** 3
    if j2:
        acc = acc + a_j2(r)
    return np.r_[y[3:], acc]


def energy_2b(y):
    return y[3:] @ y[3:] / 2 - MU / np.linalg.norm(y[:3])


def energy_full(y):
    return energy_2b(y) - U_j2(y[:3])                       # E = v^2/2 - U0 - U_J2 (lesson)


# the complex step against a central difference (independent check of the gradient)
for _p in (np.array([7.0e6, 1.0e6, 2.5e6]), np.array([-3.0e6, 4.0e6, -5.0e6])):
    _fd = np.array([(U_j2(_p + 1.0 * e_) - U_j2(_p - 1.0 * e_)) / 2.0 for e_ in np.eye(3)])
    assert np.allclose(a_j2(_p), _fd, rtol=1e-6, atol=1e-12)

# intro: Landsat 4 and 6 (Vallado §8.5, p. 536): ~800 km, 1-min step ~47 m, 3-min step ~936 m (average)
T800 = 2 * np.pi * np.sqrt((R_E + 800e3) ** 3 / MU) / 60
assert 100 < T800 < 102                                   # about 100 one-minute steps per revolution
N1, N3 = int(round(T800)), int(round(T800 / 3))
assert N1 == 101 and N3 == 34

# chapter 1: a low orbit at 500 km, 100 steps per revolution (Vallado p. 536)
R500 = R_E + 500e3
T500 = 2 * np.pi * np.sqrt(R500 ** 3 / MU)
STEPS_DAY = 86400 / T500 * 100
assert f"{T500 / 60:.1f}" == "94.6" and 1.5 < T500 / 3600 < 1.6               # "about an hour and a half"
assert f"{STEPS_DAY:,.0f}" == "1,522" and 1500 < STEPS_DAY < 1550            # "about fifteen hundred"

# chapter 2: the J2 pull at 500 km over the equator and over the pole (computed)
G500 = MU / R500 ** 2
A_EQ = a_j2(np.array([R500, 0.0, 0.0]))
A_PO = a_j2(np.array([0.0, 0.0, R500]))
RAT_EQ = A_EQ[0] / G500                                   # radial component / point-mass gravity
RAT_PO = A_PO[2] / G500
assert RAT_EQ < 0 and abs(A_EQ[1]) < 1e-18 and abs(A_EQ[2]) < 1e-18       # inward, purely radial
assert RAT_PO > 0 and abs(A_PO[0]) < 1e-18 and abs(A_PO[1]) < 1e-18       # outward, purely radial
assert abs(RAT_PO / -RAT_EQ - 2) < 1e-12                                   # twice as strong
assert abs(-RAT_EQ - 1.5 * J2 * (R_E / R500) ** 2) < 1e-15                  # the lesson's check value
assert f"{-RAT_EQ * 1e3:.1f}" == "1.4"                                      # "one point four thousandths"

# no twist about the spin axis: (r x a_J2)_z = 0 at random points (Vallado Eq. 8-25: m = 0)
_rng = np.random.default_rng(4)
TORQ = max(abs(np.cross(p, a_j2(p))[2]) / (np.linalg.norm(p) * np.linalg.norm(a_j2(p)))
           for p in _rng.normal(size=(20, 3)) * 7e6)
assert TORQ < 1e-14

# chapter 4: the example orbit, 500 km circular speed, inclined 55 deg, start at the ascending node
INC = 55.0
V500 = np.sqrt(MU / R500)
Y0 = np.r_[R500, 0, 0, 0, V500 * np.cos(INC * D2R), V500 * np.sin(INC * D2R)]
DAYS = 6
SOL = solve_ivp(deriv, (0, DAYS * 86400), Y0, method="DOP853", rtol=1e-11, atol=1e-6, dense_output=True)
assert SOL.success
TS3 = np.linspace(0, 3 * T500, 601)
Y3 = SOL.sol(TS3)
EPS3 = np.array([energy_2b(y) for y in Y3.T])
EF3 = np.array([energy_full(y) for y in Y3.T])
assert np.ptp(EF3) / abs(EF3[0]) < 1e-9                                     # the full energy is flat
assert np.ptp(EPS3) / np.ptp(EF3) > 1e4                                     # the two-body energy is not
_d = np.diff(np.sign(np.diff(EPS3)))
assert np.sum(_d < 0) == 6 and np.sum(_d > 0) == 6                         # two wiggles per orbit (3 orbits)
A3 = -MU / (2 * EPS3)                                                       # a from the two-body energy (M03)
A_SWING = np.ptp(A3) / 1e3
assert 12.5 < A_SWING < 13.3 and f"{A_SWING:.0f}" == "13"                    # "about thirteen kilometers"
TSD = np.linspace(0, DAYS * 86400, 121)
YD = SOL.sol(TSD)
HD = np.cross(YD[:3].T, YD[3:].T)
assert np.ptp(HD[:, 2]) / np.linalg.norm(HD[0]) < 1e-9                      # h_z constant
assert np.ptp(HD[:, 0]) / np.linalg.norm(HD[0]) > 0.05                      # h_x changes: the plane turns
HAZ = np.unwrap(np.arctan2(HD[:, 1], HD[:, 0]))
assert np.all(np.diff(HAZ) < 0)                                             # it turns steadily one way

# chapter 5: default relative tolerance (SciPy docs: rtol 1e-3, atol 1e-6) on a 500 km position
ALLOW = 1e-3 * R500
assert f"{ALLOW / 1e3:.1f}" == "6.9" and 6.5e3 < ALLOW < 7.5e3              # "about seven kilometers"
assert 6e6 < R500 < 8e6 and f"{V500 / 1e3:.1f}" == "7.6"                    # "seven million", "seven and a half km/s"
# an eccentric example orbit (e = 0.7, perigee 1000 km): where the variable-step integrator steps
E_EX = 0.7
RP_EX = R_E + 1000e3
A_EX = RP_EX / (1 - E_EX)
VP_EX = np.sqrt(MU * (2 / RP_EX - 1 / A_EX))
T_EX = 2 * np.pi * np.sqrt(A_EX ** 3 / MU)
SOL_EX = solve_ivp(deriv, (0, T_EX), np.r_[RP_EX, 0, 0, 0, VP_EX, 0], method="DOP853", rtol=1e-10, atol=1e-6)
STEP_PTS = SOL_EX.y[:2].T
_rs = np.linalg.norm(SOL_EX.y[:3], axis=0)
_dts = np.diff(SOL_EX.t)
_rmid = (_rs[1:] + _rs[:-1]) / 2
assert 35 < len(SOL_EX.t) < 70
assert np.mean(_dts[_rmid < 2 * RP_EX]) * 8 < np.mean(_dts[_rmid > A_EX])   # short steps near perigee
assert np.sum(_rs < 2 * RP_EX) > 0.35 * len(_rs)                             # many steps in a short arc


# chapter 2: the field picture (meridian plane), computed with the gradient above
def field_samples(n=16, r=R500):
    out = []
    for k in range(n):
        lat = 90 - k * 360 / n
        p = r * np.array([np.cos(lat * D2R), 0.0, np.sin(lat * D2R)])
        a = a_j2(p)
        out.append((lat, np.array([a[0], a[2]])))
    return out


FIELD = field_samples()
_amax = max(np.linalg.norm(a) for _, a in FIELD)
assert abs(_amax / np.linalg.norm(A_PO) - 1) < 1e-9                         # the largest pull is at the poles


# ----------------------------------------------------------------------------
# drawing helpers (as in M03)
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


def smooth_curve(points, color, sw=5):
    m = VMobject(stroke_color=color, stroke_width=sw)
    m.set_points_smoothly([np.asarray(p, float) for p in points])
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


def out_sym(c, r=0.2, color=HC):
    """Vector out of the screen."""
    g = VGroup(Circle(r, color=color, stroke_width=5).move_to(c), Dot(c, radius=0.07, color=color))
    for m in g:
        m.audit_ok = True
    return g


def gw_line(c, R, th):
    """Greenwich meridian seen from above the north pole: a line from the centre to the rim."""
    g = VGroup(Line(c, c + R * dirv(th), color=YELLOW, stroke_width=6), Dot(c + R * dirv(th), radius=0.1, color=YELLOW))
    for m in g:
        m.audit_ok = True
    return g


def surface_point(phi, a, b):
    """(x, z) on the ellipse x^2/a^2 + z^2/b^2 = 1 whose outward normal makes angle phi with
    the equator (bisection; as in M03 L4)."""
    lo, hi = 0.0, np.pi / 2
    for _ in range(80):
        beta = (lo + hi) / 2
        x, z = a * np.cos(beta), b * np.sin(beta)
        ang = np.arctan2(z / b ** 2, x / a ** 2)
        lo, hi = (beta, hi) if ang < phi else (lo, beta)
    beta = (lo + hi) / 2
    return np.array([a * np.cos(beta), b * np.sin(beta)])


class Lecture(LectureScene):
    lecture_id = "m04.L1"
    title = "Cowell's method and the J2 acceleration"

    # -- checks (as in M01-M03) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M03) -----------------------------------------------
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
        self.ch_cowell()
        self.ch_bulge()
        self.ch_axis()
        self.ch_constant()
        self.ch_tol()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def ring_steps(self, c, R_disc, R_orb, n, col):
        """Earth and a circular orbit with n evenly spaced step dots (one revolution)."""
        g = VGroup(earth_disc(c, R_disc), ok(Circle(radius=R_orb, color=GREY_B, stroke_width=4).move_to(c)))
        dots = VGroup(*[Dot(c + R_orb * dirv(90 - 360 * k / n), radius=0.055, color=col) for k in range(n)])
        return g, dots

    def field_picture(self, c, R_disc, R_ring, flat=0.12, amax=0.85):
        """Meridian plane: the Earth (flattening exaggerated), a ring at 500 km (not to scale)
        and the computed J2 pull at 16 points of the ring."""
        earth = earth_ellipse(c, R_disc, R_disc * (1 - flat))
        ring = ok(DashedVMobject(Circle(radius=R_ring, color=GREY_B, stroke_width=4).move_to(c), num_dashes=48))
        axis_ = dashed(c + (R_disc * (1 - flat) + 0.05) * UP, c + (R_ring + amax + 0.1) * UP, GREY_B)
        arrows = VGroup()
        for lat, a in FIELD:
            p = c + R_ring * dirv(lat)
            d = np.array([a[0], a[1], 0.0]) / _amax * amax
            arrows.add(ok(arrow2(p, p + d, JC, 7, 0.22)))
        return earth, ring, axis_, arrows

    def energy_plot(self, x0=-5.4, x1=5.6, y0=-2.35, y1=0.95):
        """Two-body energy and full energy over three orbits (computed), offsets to scale."""
        ym = (y0 + y1) / 2
        span = np.ptp(EPS3)
        k = (y1 - y0 - 0.5) / span

        def P(t, v):
            return np.array([x0 + (x1 - x0) * t / (3 * T500), ym + k * v, 0])
        axes = VGroup(ok(arrow2(np.array([x0, y0, 0]), np.array([x1 + 0.35, y0, 0]), GREY_B, 5, 0.2)),
                      ok(arrow2(np.array([x0, y0, 0]), np.array([x0, y1 + 0.3, 0]), GREY_B, 5, 0.2)))
        ticks = VGroup()
        for n in (1, 2, 3):
            xx = x0 + (x1 - x0) * n / 3
            ticks.add(ok(Line([xx, y0 - 0.12, 0], [xx, y0 + 0.12, 0], color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(n), font_size=MS, color=GREY_B).move_to([xx, y0 - 0.45, 0]))
        orbits = Text("orbits", font_size=TS, color=GREY_B).move_to([x0 + (x1 - x0) * 0.5, y0 - 0.45, 0])
        c_eps = polyline([P(t, v - EPS3.mean()) for t, v in zip(TS3, EPS3)], VC, 6)
        c_e = polyline([P(t, v - EF3.mean()) for t, v in zip(TS3, EF3)], RC, 7)
        return axes, ticks, orbits, c_eps, c_e, P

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

        c1, c2 = np.array([-3.3, -0.55, 0]), np.array([3.3, -0.55, 0])
        rd, ro = 1.45, 1.45 * (R_E + 800e3) / R_E
        e1, d1 = self.ring_steps(c1, rd, ro, N1, YELLOW)
        e2, d2 = self.ring_steps(c2, rd, ro, N3, RED)
        top = Text("Landsat 4 and 6 · nearly circular · about 800 km", font_size=TS, color=GREY_B).move_to([0, 2.45, 0])
        self.fitw(top, CX1 - CX0 - 0.3)
        l1 = VGroup(Text("1-minute step", font_size=TS, color=YELLOW),
                    MathTex(r"\approx 47\ \mathrm{m}", font_size=MT, color=YELLOW)).arrange(RIGHT, buff=0.3)
        l2 = VGroup(Text("3-minute step", font_size=TS, color=RED),
                    MathTex(r"\approx 936\ \mathrm{m}", font_size=MT, color=RED)).arrange(RIGHT, buff=0.3)
        l1.move_to(c1 + np.array([0, ro + 0.55, 0]))
        l2.move_to(c2 + np.array([0, ro + 0.55, 0]))
        src = Text("data: Vallado §8.5 (McClain, 1990) · error, average", font_size=TS, color=GREY_B).move_to([0, -2.85, 0])
        self.fitw(src, CX1 - CX0 - 0.3)
        assert l1.get_top()[1] < top.get_bottom()[1] - 0.05 and src.get_top()[1] < c1[1] - ro - 0.05
        txt = ("Welcome to Module four. Here is a real case. The course textbook on orbits quotes data for Landsat four "
               "and Landsat six. Both orbits are nearly circular, about eight hundred kilometers up. With a fixed step of one "
               "minute, the computed orbit was off by about forty seven meters. With a three minute step, it was off "
               "by almost a kilometer.")
        with self.S(txt, cite="Vallado §8.5, p. 536") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeOut(card), FadeIn(e1), FadeIn(e2), FadeIn(top), FadeIn(src), run_time=1.2)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[FadeIn(d) for d in d1], lag_ratio=0.02), FadeIn(l1), run_time=1.8)
            self.at(t, T[5][0])
            self.play(LaggedStart(*[FadeIn(d) for d in d2], lag_ratio=0.05), FadeIn(l2), run_time=1.8)

        bad = Text("for one revolution: unacceptable", font_size=TS, color=RED)
        flat = Text("and without the Earth's flattening: no good long prediction", font_size=TS, color=JC)
        self.fitw(flat, CX1 - CX0 - 0.3)
        flat.move_to(top)
        txt = ("For one revolution, that is far too much. And the step size is not the only trap. Leave out the Earth's "
               "flattening, and long predictions fail.")
        with self.S(txt, cite="Vallado §8.5, p. 536; §8.2, p. 519") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bad.move_to(src))], keep=[e1, e2, d1, d2, l1, l2, top], rt=0.8)
            self.play(Indicate(l2, color=RED, scale_factor=1.1), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeOut(top), FadeIn(flat), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module four, lesson one. Module three gave you the ideal two body orbit. Now you add the forces "
               "it left out, starting with the Earth's bulge. Lesson two then shows what this bulge does to an orbit "
               "over many days.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Circumscribe(mods[2], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M03 L4 -------------------------------------------------------
        h_back = band_title("From Module 3, lesson 4")
        th = self.m03l4_thumbs()
        txt = ("First, a short look back at the last lesson. One turn about z, by the Greenwich angle, takes the inertial frame "
               "to the Earth fixed frame. Geodetic latitude follows the normal of the ellipsoid. And a local orbit frame "
               "rides along with the satellite.")
        with self.S(txt, cite="M&C §2.6.3, pp. 32, 34, Eq. (2.67); Vallado §3.3.3, p. 156") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ write the J2 pull as the gradient of a potential", font_size=MS),
            Tex(r"2 $\,\cdot\,$ set and check the tolerances of an integrator", font_size=MS),
            Tex(r"3 $\,\cdot\,$ say what J2 conserves, and under which assumptions", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, write the J two pull as the gradient of a potential. Second, "
               "set the tolerances of an integrator, and check them. Third, say what J two conserves, and under which "
               "assumptions.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Cowell: add every force", "The bulge: J2", "A field that does not turn",
                        "What stays constant", "Tolerances you can trust", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m03l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: GMST rotation (top view)
        m = mid(0)
        R = 1.1
        g = VGroup(earth_disc(m, R), gw_line(m, R, 60),
                   ok(arrow2(m, m + (R + 0.8) * RIGHT, GREY_B, 6, 0.22)),
                   MathTex(r"\hat{\mathbf x}", font_size=MS, color=GREY_B).move_to(m + (R + 1.05) * RIGHT + 0.35 * UP),
                   angle_arc(m, 0.5, 0, 60, YELLOW))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf r_{ECEF} = R_3(\theta)\,\mathbf r_{ECI}",
                                            font_size=MS))))
        # 2: geodetic latitude
        m = mid(1)
        a_, b_ = 1.6, 1.05
        ell = earth_ellipse(m, a_, b_)
        sx, sz = surface_point(50 * D2R, a_, b_)
        P = m + np.array([sx, sz, 0])
        hit = m + np.array([sx - sz / np.tan(50 * D2R), 0, 0])
        g = VGroup(ell, dashed(m + (a_ + 0.2) * LEFT, m + (a_ + 0.2) * RIGHT, GREY_B),
                   ok(Line(hit, P + 0.5 * dirv(50), color=YELLOW, stroke_width=5)), Dot(P, radius=0.09, color=WHITE),
                   angle_arc(hit, 0.4, 0, 50, YELLOW, 5))
        out.append(VGroup(g, cap(1, VGroup(Text("geodetic latitude:", font_size=TS),
                                                 Text("the normal", font_size=TS)).arrange(DOWN, buff=0.12))))
        # 3: RIC on an eccentric orbit
        m = mid(2)
        e, aa = 0.5, 1.25
        p = aa * (1 - e * e)
        Fc = m + np.array([-0.5, 0, 0])
        pts = [Fc + p / (1 + e * np.cos(u)) * np.array([np.cos(u), np.sin(u), 0]) for u in np.linspace(0, 2 * np.pi, 121)]
        u = 2.0
        Pq = Fc + p / (1 + e * np.cos(u)) * np.array([np.cos(u), np.sin(u), 0])
        Rv = np.array([np.cos(u), np.sin(u), 0.0])
        Iv = np.cross([0, 0, 1.0], Rv)
        g = VGroup(polyline(pts, GREY_B, 4), earth_disc(Fc, 0.15),
                   ok(arrow2(Pq, Pq + 0.7 * Rv, RED, 5, 0.18)), ok(arrow2(Pq, Pq + 0.7 * Iv, GREEN, 5, 0.18)),
                   Dot(Pq, radius=0.08, color=WHITE))
        out.append(VGroup(g, cap(2, Text("RIC rides along", font_size=TS))))
        return out

    # ==================================================================
    # 1 · Cowell: add every force
    # ==================================================================
    def ch_cowell(self):
        hd = self.heading("1 · Cowell: add every force")
        ec = np.array([-5.0, -1.7, 0])
        earth = earth_disc(ec, 1.0)
        sp = np.array([-2.7, 1.0, 0])
        sat = Dot(sp, radius=0.13, color=WHITE)
        u = (ec - sp) / np.linalg.norm(ec - sp)
        g_tip = sp + 1.7 * u
        gv = ok(arrow2(sp, g_tip, GC, 8, 0.28))
        gl = MathTex(r"-\frac{\mu}{r^3}\mathbf r", font_size=MS, color=GC).move_to(sp + 0.85 * u + np.array([-0.75, 0.3, 0]))
        # small extra pulls at the satellite (sketch, not to scale)
        vdir = np.array([-u[1], u[0], 0]) * -1                      # along-track, away from the gravity label
        aj = ok(arrow2(sp, sp + 0.75 * dirv(-95), JC, 6, 0.18))
        ad = ok(arrow2(sp, sp - 0.75 * vdir, DC, 6, 0.18))
        asm = ok(arrow2(sp, sp + 0.75 * dirv(25), SC_, 6, 0.18))
        labs = VGroup(Text("bulge", font_size=TS, color=JC).next_to(aj.get_end(), DOWN, buff=0.15),
                      Text("air", font_size=TS, color=DC).next_to(ad.get_end(), RIGHT, buff=0.15),
                      Text("Sun, Moon", font_size=TS, color=SC_).next_to(asm.get_end(), RIGHT, buff=0.15))
        sk = Text("sketch, not to scale", font_size=TS, color=GREY_B).move_to([LX, 2.45, 0])
        eq = MathTex(r"\ddot{\mathbf r}", r"= -\frac{\mu}{r^3}\,\mathbf r", r"+\ \mathbf a_{\text{pert}}",
                     font_size=60).move_to([RX + 0.2, 1.5, 0])
        eq[1].set_color(GC)
        eq[2].set_color(JC)
        cow = Text("Cowell's formulation", font_size=TX, color=GREY_B).move_to([RX + 0.2, 0.1, 0])
        txt = ("In Module three, gravity pulled toward the Earth's center, and nothing else. Real orbits feel more. The "
               "Earth's bulge, the air, the Sun and the Moon all add an extra pull, usually a small one. Cowell's formulation simply adds "
               "these accelerations to the two body term.")
        with self.S(txt, cite="Vallado §8.2, p. 519; §8.4, p. 525, Eq. (8-3)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(sat), GrowArrow(gv), FadeIn(gl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sk), GrowArrow(aj), FadeIn(labs[0]), run_time=0.9)
            self.play(GrowArrow(ad), FadeIn(labs[1]), run_time=0.9)
            self.play(GrowArrow(asm), FadeIn(labs[2]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(Write(eq), run_time=1.8)
            self.play(FadeIn(cow), run_time=0.8)

        ys = MathTex(r"\frac{d}{dt}\begin{bmatrix}\mathbf r\\ \mathbf v\end{bmatrix} = "
                     r"\begin{bmatrix}\mathbf v\\ -\mu\mathbf r/r^3 + \mathbf a_{\text{pert}}\end{bmatrix}",
                     font_size=MS)
        self.fitw(ys, RW - 0.2)
        ys.move_to([RX + 0.1, -1.05, 0])
        yd = MathTex(r"\mathbf a_{\text{pert}} = \mathbf a_{J_2} + \mathbf a_{\text{drag}} + \dots", font_size=MS, color=JC)
        self.fitw(yd, RW - 0.2)
        yd.move_to([RX + 0.1, -2.15, 0])
        ine = Text("in an inertial frame", font_size=TS, color=GREY_B).move_to([RX + 0.1, -2.8, 0])
        txt = ("For the computer, you write six first order equations. The state holds position and velocity, in an "
               "inertial frame. Every new force is one more term in the acceleration.")
        with self.S(txt, cite="Vallado §8.4, pp. 525–526; §8.6.1, p. 549 (footnote)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ys), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(ine), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(yd), run_time=1.0)
            self.play(Indicate(yd, color=JC, scale_factor=1.05), run_time=1.5)

        # the price: steps
        c = np.array([LX + 0.3, -0.4, 0])
        rd = 1.7
        ro = rd * R500 / R_E
        e5, d5 = self.ring_steps(c, rd, ro, 100, YELLOW)
        st = VGroup(MathTex(rf"500\ \mathrm{{km}}:\ T = {T500 / 60:.1f}\ \mathrm{{min}}", font_size=MS),
                    Text("about 100 steps per orbit", font_size=TS, color=YELLOW),
                    MathTex(rf"1\ \mathrm{{day}} \approx {STEPS_DAY:,.0f}".replace(",", r"\,") + r"\ \text{steps}",
                            font_size=MT, color=YELLOW)).arrange(DOWN, buff=0.45).move_to([RX, 0.0, 0])
        self.fitw(st[1], RW - 0.2)
        fix = Text("(fixed step, rule of thumb)", font_size=TS, color=GREY_B).next_to(st, DOWN, buff=0.3)
        txt = ("Here is the price. A low orbit takes about an hour and a half. With a fixed step, a rule of thumb is "
               "about a hundred steps per revolution. So one day takes about fifteen hundred steps.")
        with self.S(txt, cite="Vallado §8.5, p. 536") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e5), FadeIn(st[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in d5], lag_ratio=0.02), FadeIn(st[1]), FadeIn(fix), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(st[2]), run_time=1.0)

        enc = VGroup(Text("Encke: integrate only", font_size=TS, color=GREY_B),
                     Text("the small difference", font_size=TS, color=GREY_B),
                     Text("from a Kepler orbit", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(enc, RW - 0.2)
        enc.move_to([RX, -2.3, 0])
        assert enc.get_top()[1] < st.get_bottom()[1] - 0.2
        txt = ("Encke's method integrates only the small difference from a Kepler orbit. That can save many "
               "computations. Computers are fast today. So you stay with the direct approach. It takes any extra force "
               "you can write down.")
        with self.S(txt, cite="Vallado §8.3, pp. 523–524; §8.4, p. 525") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(fix), FadeIn(enc), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(st[2], color=YELLOW, scale_factor=1.08), run_time=1.5)

        q = Text("largest extra force?", font_size=TX, color=VC).move_to([RX, 2.3, 0])
        self.fitw(q, RW - 0.2)
        with self.S("Before I show it. Near the Earth, which extra force is the biggest?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, e5, d5], rt=0.8)
        self.wait(PAUSE)

        rank = VGroup(Text("near Earth", font_size=TS, color=GREY_B),
                      Text("1 · the bulge (J2)", font_size=TS, color=JC),
                      Text("2 · air drag", font_size=TS, color=DC),
                      Text("farther out", font_size=TS, color=GREY_B),
                      Text("Sun, Moon, solar pressure", font_size=TS, color=SC_)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(rank, RW - 0.3)
        rank.move_to([RX, 0.1, 0])
        rank[3].shift(0.2 * DOWN)
        rank[4].shift(0.2 * DOWN)
        txt = ("The bulge of the Earth. Next comes air drag, and in a satellite's last few orbits, drag can even win. "
               "Farther out, the Sun, the Moon and solar pressure take over.")
        with self.S(txt, cite="Vallado §8.6.1, p. 547; §8.6.2, p. 551") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rank[0]), FadeIn(rank[1])], keep=[hd, e5, d5], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(rank[2]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(rank[3]), FadeIn(rank[4]), run_time=0.8)

        eqk = eq.copy().move_to([RX, 0.9, 0])
        ysk = ys.copy().move_to([RX, -1.0, 0])
        with self.S("This formulation adds every force to one equation, and integrates the full state.",
                    cite="Vallado §8.4, pp. 525–526, Eq. (8-3)", tone="key") as t:
            self.swap([FadeIn(eqk), FadeIn(ysk)], keep=[hd, e5, d5], rt=0.8)
            self.play(Indicate(eqk[2], color=JC, scale_factor=1.15), run_time=1.5)

    # ==================================================================
    # 2 · The bulge: J2
    # ==================================================================
    def ch_bulge(self):
        hd = self.heading("2 · The bulge: J2")
        c = np.array([LX + 0.1, -0.35, 0])
        A_, F_ = 2.45, 0.2
        B_ = A_ * (1 - F_)
        circ = ok(DashedVMobject(Circle(radius=A_, color=GREY_B, stroke_width=4).move_to(c), num_dashes=60))
        ell = earth_ellipse(c, A_, B_)
        rR = ok(Line(c, c + A_ * RIGHT, color=WHITE, stroke_width=5))
        rB = ok(Line(c, c + B_ * UP, color=WHITE, stroke_width=5))
        lR = MathTex(rf"{R_E / 1e3:.0f}\ \mathrm{{km}}", font_size=MS).move_to(c + np.array([A_ / 2 + 0.1, -0.4, 0]))
        lB = MathTex(rf"{B_E / 1e3:.0f}\ \mathrm{{km}}", font_size=MS).move_to(c + np.array([1.15, B_ * 0.45, 0]))
        diff = MathTex(rf"R - b \approx {(R_E - B_E) / 1e3:.0f}\ \mathrm{{km}}", font_size=MT, color=JC).move_to([RX, 1.9, 0])
        exa = Text("flattening exaggerated", font_size=TS, color=GREY_B).move_to([RX, 1.0, 0])
        self.fitw(exa, RW - 0.2)
        txt = ("The Earth is not a perfect sphere. At the equator, its radius is about twenty one kilometers larger than "
               "at the poles. This picture exaggerates the flattening a lot.")
        with self.S(txt, cite="Vallado §3.2.2, p. 135, Fig. 3-2; Constants & Conversions (inside back cover)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(circ), FadeIn(ell)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(rR), Create(rB), FadeIn(lR), FadeIn(lB), run_time=1.2)
            self.play(FadeIn(diff), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(exa), run_time=0.8)

        u0 = MathTex(r"U_0 = \frac{\mu}{r}", font_size=MT).move_to([RX - 1.4, -0.4, 0])
        gr = MathTex(r"\mathbf a = +\nabla U", font_size=MT, color=VC).move_to([RX + 1.5, -0.4, 0])
        txt = ("Gravity comes from a potential function. In this course, the acceleration is plus its gradient. For a "
               "point mass, the potential is mu over r.")
        with self.S(txt, cite="Vallado §8.2, p. 522") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(gr), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(u0), run_time=1.0)

        uj = MathTex(r"U_{J_2} =", r"-\frac{\mu}{r}", r"\,J_2", r"\left(\frac{R}{r}\right)^{2}",
                     r"P_2\!\left(\frac{z}{r}\right)", font_size=MT, color=JC)
        self.fitw(uj, RW - 0.2)
        uj.move_to([RX, 1.75, 0])
        p2 = MathTex(r"P_2(x) = \tfrac12\,(3x^2 - 1)", font_size=MT).move_to([RX, 0.35, 0])
        txt = ("The bulge adds one term. It is minus mu over r, times J two, times R over r squared, times P two of z "
               "over r. P two is one half, times three x squared minus one.")
        with self.S(txt, cite="Vallado §8.6.1, p. 545, Eqs. (8-20), (8-21); p. 540, Eq. (8-11)") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(uj[0])], keep=[hd, circ, ell, rR, rB, lR, lB], rt=0.8)
            self.at(t, T[1][0])
            for k in range(1, 5):
                self.play(Write(uj[k]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Write(p2), run_time=1.5)

        fade = MathTex(r"U_{J_2} \propto \frac{1}{r^3}\ \ \text{vs.}\ \ U_0 \propto \frac{1}{r}", font_size=MT,
                       color=JC).move_to([RX, -1.1, 0])
        txt = ("Notice the extra factor, R over r squared. It makes the pull of the bulge fade faster with height than "
               "point mass gravity.")
        with self.S(txt, cite="Vallado §8.6.1, p. 545, Eq. (8-21)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(uj[3], color=WHITE, scale_factor=1.2), run_time=1.2)
            self.play(FadeIn(fade), run_time=1.0)

        # latitude on the picture
        lat = 40.0
        pz = c + np.array([A_ * np.cos(lat * D2R), B_ * np.sin(lat * D2R), 0]) * 1.0
        rv = ok(arrow2(c, c + 2.9 * dirv(lat), RC, 6, 0.22))
        arc = angle_arc(c, 0.75, 0, lat, VC)
        phl = MathTex(r"\phi_{gc}", font_size=MS, color=VC).move_to(c + 1.1 * dirv(lat / 2))
        zr = MathTex(r"\frac{z}{r} = \sin\phi_{gc}", font_size=MT, color=VC).move_to([RX, -0.95, 0])
        thou = MathTex(rf"J_2 \approx 1.08\times 10^{{-3}} \approx {round(J2_J3, -1):.0f}\,|J_3|", font_size=MS,
                       color=JC).move_to([RX, -2.25, 0])
        self.fitw(thou, RW - 0.2)
        txt = ("In plain words, z over r is the sine of the geocentric latitude. So this term changes with latitude, but "
               "not with longitude. J two itself is small, about ten to the minus three. Yet it is more than four hundred "
               "times larger than the next zonal coefficient, J three.")
        with self.S(txt, cite="Vallado §8.6.1, pp. 545, 547; J2/J3: Constants & Conversions (inside back cover)",
                    tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([GrowArrow(rv), Create(arc), FadeIn(phl)], keep=[hd, circ, ell, uj, p2], rt=0.8)
            self.play(FadeIn(zr), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(thou), run_time=1.0)

        # the computed field
        cf = np.array([LX + 0.1, -0.2, 0])
        earth, ring, axis_, arrows = self.field_picture(cf, 0.88, 1.6, amax=1.25)
        note = Text("ring at 500 km, not to scale", font_size=TS, color=GREY_B).move_to([RX, -2.75, 0])
        self.fitw(note, RW - 0.2)
        q = Text("equator: more pull or less?", font_size=TX, color=VC).move_to([RX, 2.3, 0])
        self.fitw(q, RW - 0.2)
        with self.S("Before I show it. Over the equator, does the bulge pull you harder, or less?", tone="question") as t:
            self.swap([FadeIn(earth), FadeIn(ring), FadeIn(axis_), FadeIn(note), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        i_eq = [k for k, (la, _) in enumerate(FIELD) if abs(la) < 1e-9][0]
        i_np = 0
        lab_eq = Text("equator: inward", font_size=TX, color=JC).move_to([RX, 1.45, 0])
        lab_po = VGroup(Text("poles: outward,", font_size=TX, color=JC),
                        Text("twice as strong", font_size=TX, color=JC)).arrange(DOWN, buff=0.12).move_to([RX, 0.45, 0])
        self.fitw(lab_po, RW - 0.2)
        comp = MathTex(r"\text{computed: } \nabla U_{J_2}", font_size=MS, color=GREY_B).move_to([RX, -1.2, 0])
        txt = ("Let's compute the gradient numerically, all around the Earth. Over the equator, the extra pull points "
               "inward. Over the poles, it points outward, and it is twice as strong.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(comp)], keep=[hd, earth, ring, axis_, note], rt=0.8)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.12), run_time=2.4)
            self.at(t, T[1][0])
            self.play(Indicate(arrows[i_eq], color=WHITE, scale_factor=1.3), FadeIn(lab_eq), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(arrows[i_np], color=WHITE, scale_factor=1.3), FadeIn(lab_po), run_time=1.2)

        num = VGroup(Text("500 km, over the equator:", font_size=TX),
                     MathTex(rf"\frac{{|\mathbf a_{{J_2}}|}}{{\mu/r^2}} \approx {-RAT_EQ * 1e3:.1f}\times 10^{{-3}}",
                             font_size=MS, color=JC)).arrange(DOWN, buff=0.35)
        self.fitw(num, RW - 0.2)
        num.move_to([RX, -1.25, 0])
        assert num.get_top()[1] < lab_po.get_bottom()[1] - 0.2
        txt = ("Now put in numbers. Five hundred kilometers above the equator, the J two pull is about one point four "
               "thousandths of point mass gravity. Small, yet leave it out, and long predictions fail.")
        with self.S(txt, cite="Vallado §8.2, p. 519") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(num[0])], keep=[hd, earth, ring, axis_, note, arrows, lab_eq, lab_po], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(num[1]), run_time=1.2)
            d1 = Text("D1: derive its z component", font_size=TS, color=GREY_B).move_to([RX, 2.3, 0])
            self.fitw(d1, RW - 0.2)
            with self.key_after(t, "The J two pull is the gradient of one potential. Derive its z component yourself, in "
                                   "derivation D one.", cite="Vallado §8.2, p. 522; §8.6.1, p. 545, Eq. (8-21)") as t2:
                self.seq(t2, [(FadeIn(d1), 1.0), (Indicate(arrows, color=JC, scale_factor=1.05), 1.5)])

    # ==================================================================
    # 3 · A field that does not turn
    # ==================================================================
    def ch_axis(self):
        hd = self.heading("3 · A field that does not turn")
        c1, c2 = np.array([-3.4, -0.45, 0]), np.array([3.4, -0.45, 0])
        Rd = 1.75
        spin = ValueTracker(0.0)
        s35 = np.cos(np.arcsin(1 / np.sqrt(3)))          # P2 = 0 at sin(lat) = 1/sqrt(3): band edge seen from above

        def zonal():
            g = VGroup(earth_disc(c1, Rd),
                       ok(Circle(radius=Rd * s35, color=JC, stroke_width=0, fill_color=JC, fill_opacity=0.35).move_to(c1)),
                       ok(Circle(radius=Rd * s35, color=JC, stroke_width=5).move_to(c1)),
                       gw_line(c1, Rd, 30 + spin.get_value()))
            return g

        def sectoral():
            g = VGroup(earth_disc(c2, Rd))
            for k in range(4):
                if k % 2 == 0:
                    w = AnnularSector(inner_radius=0, outer_radius=Rd, angle=PI / 2,
                                      start_angle=(k * 90 + 30 + spin.get_value()) * D2R, stroke_width=0,
                                      fill_color=DC, fill_opacity=0.45).move_arc_center_to(c2)
                    g.add(ok(w))
            g.add(gw_line(c2, Rd, 30 + spin.get_value()))
            return g
        zon = always_redraw(zonal)
        sec = always_redraw(sectoral)
        ax1 = VGroup(ok(arrow2(c1, c1 + (Rd + 0.9) * RIGHT, GREY_B, 6, 0.22)),
                     MathTex(r"\hat{\mathbf x}_{ECI}", font_size=MS, color=GREY_B).move_to(c1 + np.array([Rd + 0.75, 0.45, 0])))
        zs = out_sym(c1 + np.array([-Rd - 0.55, Rd - 0.1, 0]), color=WHITE)
        zl = MathTex(r"z", font_size=MS).next_to(zs, RIGHT, buff=0.12)
        view = Text("view from above the pole", font_size=TS, color=GREY_B).move_to([c1[0], 2.45, 0])
        self.fitw(view, 5.8)
        q = Text("does the J2 field turn too?", font_size=TX, color=VC).move_to([c1[0], -2.75, 0])
        self.fitw(q, 6.0)
        txt = "Here is a subtle point. The Earth turns under your satellite. Does the J two field turn with it?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(zon), FadeIn(ax1), FadeIn(zs), FadeIn(zl), FadeIn(view)], rt=1.0)
            self.play(spin.animate.set_value(60), FadeIn(q), run_time=max(1.0, t.remaining - 0.3), rate_func=linear)
        self.wait(PAUSE)

        same = Text("J2: the same at every turn", font_size=TS, color=JC).move_to([c1[0], -2.75, 0])
        self.fitw(same, 6.0)
        txt = ("No. In this module, the spin axis is the z axis of the inertial frame, and it stays fixed. The J two field "
               "is symmetric about that axis. Turning the Earth leaves it unchanged. So in the inertial frame, its "
               "potential does not depend on time.")
        with self.S(txt, cite="Vallado §8.6.1, p. 547") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(same), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(zs, zl), color=WHITE, scale_factor=1.3), run_time=1.2)
            self.at(t, T[2][0])
            self.play(spin.animate.set_value(180), run_time=max(1.5, T[3][1] - (self.renderer.time - t.start)),
                      rate_func=linear)

        prec = VGroup(Text("ignored here:", font_size=TS, color=GREY_B),
                      MathTex(r"\text{precession} \approx 50''/\text{year}", font_size=MS),
                      MathTex(r"\text{nutation} \lesssim 17''", font_size=MS),
                      Text("(both in longitude)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(prec, RW - 0.4)
        prec.move_to([c2[0], 0.2, 0])
        txt = ("We ignore the slow motion of the axis itself. Precession is about fifty arc seconds per year, measured in "
               "longitude. Nutation adds a small periodic nod, up to about seventeen arc seconds in longitude.")
        with self.S(txt, cite="Vallado §3.7, pp. 206–207") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(prec[0]), FadeIn(prec[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(prec[2]), FadeIn(prec[3]), run_time=0.8)

        tie = Text("it turns with the Earth", font_size=TS, color=DC).move_to([c2[0], -2.75, 0])
        self.fitw(tie, 6.0)
        view2 = Text("a longitude term (sketch)", font_size=TS, color=GREY_B).move_to([c2[0], 2.45, 0])
        txt = ("Terms that depend on longitude behave differently. They are tied to the turning Earth. So in the "
               "inertial frame, their potential changes with time.")
        with self.S(txt, cite="Vallado §8.6.1, pp. 548–549") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sec), FadeIn(view2)], keep=[hd, zon, ax1, zs, zl, view, same], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tie), spin.animate.set_value(300), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)
            with self.key_after(t, "Fix the spin axis, and keep only J two. Then the field does not change with time.",
                                cite="Vallado §8.6.1, p. 547") as t2:
                self.seq(t2, [(Indicate(same, color=JC, scale_factor=1.1), 1.5)])
        zon.clear_updaters()
        sec.clear_updaters()

    # ==================================================================
    # 4 · What stays constant
    # ==================================================================
    def ch_constant(self):
        hd = self.heading("4 · What stays constant")
        ef = MathTex(r"E = \frac{v^2}{2}", r"- \frac{\mu}{r}", r"- U_{J_2}", font_size=MT).move_to([-2.3, 2.15, 0])
        ef[2].set_color(JC)
        d2 = Text("D2: show that E is constant", font_size=TS, color=GREY_B)
        self.fitw(d2, 5.9)
        d2.move_to([3.55, 2.15, 0])
        txt = ("Gravity is a conservative force. Here the field also does not change with time. So the total energy, "
               "with the J two potential included, stays constant.")
        with self.S(txt, cite="Vallado §8.2, pp. 521–522") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[2][0])
            self.play(Write(ef), run_time=1.8)
            self.play(FadeIn(d2), run_time=0.8)

        axes, ticks, orbits, c_eps, c_e, P = self.energy_plot()
        q = MathTex(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r}\ :\ ?", font_size=MT, color=VC).move_to([3.55, 2.15, 0])
        with self.S("Before I show it. What happens to the old two body energy, v squared over two, minus mu over r?",
                    tone="question") as t:
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(orbits), FadeIn(q)], keep=[hd, ef], rt=1.0)
        self.wait(PAUSE)

        ex = Text("500 km, 55°, integrated", font_size=TS, color=GREY_B)
        self.fitw(ex, 5.9)
        ex.move_to([3.55, 2.15, 0])
        le = MathTex(r"E", font_size=MS, color=RC).move_to(P(3 * T500, 0) + np.array([0.4, 0.35, 0]))
        lt = MathTex(r"\varepsilon", font_size=MT, color=VC)
        txt = ("Let's integrate an example orbit. It is five hundred kilometers up, inclined fifty five degrees. The two "
               "body energy wiggles twice per orbit. The full energy E stays flat.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ex)], keep=[hd, ef, axes, ticks, orbits], rt=0.8)
            self.at(t, T[2][0])
            k_ = int(np.argmax(EPS3[50:200])) + 50
            lt.move_to(P(TS3[k_], EPS3[k_] - EPS3.mean()) + np.array([0.0, 0.4, 0]))
            self.play(Create(c_eps), run_time=2.0, rate_func=linear)
            self.play(FadeIn(lt), run_time=0.6)
            self.at(t, T[3][0])
            self.play(Create(c_e), FadeIn(le), run_time=1.5)

        trade = MathTex(r"\varepsilon = E + U_{J_2}", font_size=MT, color=VC)
        self.fitw(trade, 5.9)
        trade.move_to([3.55, 2.15, 0])
        txt = ("In plain words, energy moves back and forth between the two body part and the J two part. Their sum "
               "does not change.")
        with self.S(txt, tone="plain") as t:
            self.swap([FadeIn(trade)], keep=[hd, ef, axes, ticks, orbits, c_eps, c_e, le, lt], rt=0.8)
            self.play(Indicate(c_e, color=WHITE, scale_factor=1.03), run_time=1.5)

        asw = MathTex(rf"a = -\frac{{\mu}}{{2\varepsilon}}:\ \text{{swings }} {A_SWING:.0f}\ \mathrm{{km}}", font_size=MS,
                      color=VC)
        self.fitw(asw, 5.9)
        asw.move_to([3.55, 2.15, 0])
        txt = ("The semi-major axis computed from the two body energy swings too. Here it swings by about thirteen "
               "kilometers, every orbit.")
        with self.S(txt, cite="Vallado §1.3.3, p. 27, Eq. (1-21)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(asw)], keep=[hd, ef, axes, ticks, orbits, c_eps, c_e, le, lt], rt=0.8)
            self.at(t, T[1][0])
            self.play(Indicate(c_eps, color=VC, scale_factor=1.03), run_time=1.5)

        # h_z: the tip of h circles the spin axis at a fixed height (side view, computed directions)
        O = np.array([-3.4, -2.35, 0])
        L = 3.4
        hz = L * np.cos(INC * D2R)
        rad = L * np.sin(INC * D2R)
        cz = O + hz * UP
        th0 = HAZ[0]

        def tip(az):
            ang = az - th0 - 35 * D2R
            return cz + np.array([rad * np.cos(ang), 0.24 * rad * np.sin(ang), 0])
        zax = ok(arrow2(O, O + (hz + 1.2) * UP, GREY_B, 6, 0.22))
        zl = Text("spin axis z", font_size=TS, color=GREY_B).next_to(zax.get_end(), RIGHT, buff=0.2)
        path = ok(DashedVMobject(polyline([tip(th0 + a) for a in np.linspace(0, 2 * np.pi, 121)], GREY_B, 4), num_dashes=50))
        tt = ValueTracker(0.0)

        def h_now():
            az = np.interp(tt.get_value(), TSD, HAZ)
            p = tip(az)
            g = VGroup(ok(arrow2(O, p, HC, 7, 0.26)),
                       ok(dashed(p, cz, HC)),
                       polyline([tip(a) for a in np.linspace(HAZ[0], az, 40)], HC, 6) if az < HAZ[0] - 1e-4
                       else VGroup())
            return g
        hv = always_redraw(h_now)
        hl = MathTex(r"\mathbf h", font_size=MS, color=HC)

        def h_lab(m):
            m.move_to(O + 0.55 * (tip(np.interp(tt.get_value(), TSD, HAZ)) - O) + np.array([0.45, -0.1, 0]))
        h_lab(hl)
        hl.add_updater(h_lab)
        hzl = MathTex(r"h_z = \text{const}", font_size=MS, color=HC).move_to(cz + np.array([-1.6, 1.0, 0]))
        days = Text("over six days", font_size=TS, color=GREY_B).move_to([-3.4, 2.45, 0])
        side = VGroup(MathTex(r"\frac{\partial U_{J_2}}{\partial \lambda} = 0", font_size=MT, color=JC),
                      Text("no twist about z", font_size=TX, color=JC),
                      MathTex(rf"\text{{computed: }} (\mathbf r\times\mathbf a_{{J_2}})_z = 0", font_size=MS),
                      MathTex(r"h_x,\ h_y\ \text{change: plane turns}", font_size=MS, color=HC)
                      ).arrange(DOWN, buff=0.4)
        self.fitw(side, RW - 0.1)
        side.move_to([RX, 0.0, 0])
        assert path.get_left()[0] > CX0 and path.get_right()[0] < RBOX[0] - 0.05
        txt = ("Now the angular momentum. The J two field does not depend on longitude, so it has no twist about the spin "
               "axis. Then h z, the part of h along that axis, stays constant. The other two parts change, and the orbit "
               "plane slowly turns.")
        with self.S(txt, cite="Vallado §8.6.1, pp. 547, 550, Eq. (8-25)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(zax), FadeIn(zl), FadeIn(path), FadeIn(hv), FadeIn(hl), FadeIn(days)], keep=[hd], rt=1.0)
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=1.0)
            self.play(FadeIn(side[2]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(hzl), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(side[3]), tt.animate.set_value(TSD[-1]), run_time=max(2.0, t.remaining - 0.4),
                      rate_func=linear)
        hv.clear_updaters()
        hl.clear_updaters()

        # quick check: drag
        axes2, ticks2, orbits2, c_eps2, c_e2, P2 = self.energy_plot()
        le2 = MathTex(r"E", font_size=MS, color=RC).move_to(P2(3 * T500, 0) + np.array([0.4, 0.35, 0]))
        qd = Text("add drag: is E constant?", font_size=TX, color=DC)
        self.fitw(qd, 5.9)
        qd.move_to([3.55, 2.15, 0])
        with self.S("Time for a quick check. You add air drag. Is E still constant?", tone="question") as t:
            self.swap([FadeIn(ef), FadeIn(axes2), FadeIn(ticks2), FadeIn(orbits2), FadeIn(c_e2), FadeIn(le2), FadeIn(qd)],
                      keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        drop = polyline([P2(0, 0), P2(3 * T500, -0.4 * np.ptp(EPS3))], DC, 7)
        dl = Text("with drag (sketch)", font_size=TS, color=DC).move_to(P2(1.5 * T500, -0.2 * np.ptp(EPS3)) + 0.55 * DOWN)
        txt = ("No. Drag is not a conservative force. It takes energy away, and the semi-major axis shrinks. That is "
               "lesson three.")
        with self.S(txt, cite="Vallado §8.6.2, p. 551; §1.3.3, p. 27, Eq. (1-21)") as t:
            T = self.sent_times(t, txt)
            self.play(Create(drop), FadeIn(dl), run_time=1.5)
        with self.S("With J two, the total energy and h z stay constant. So any drift you see comes from your "
                    "integrator.", cite="Vallado §8.2, pp. 520–521", tone="key") as t:
            self.swap([], keep=[hd, ef, axes2, ticks2, orbits2, c_e2, le2], rt=0.8)
            self.play(Indicate(c_e2, color=WHITE, scale_factor=1.03), run_time=1.5)

    # ==================================================================
    # 5 · Tolerances you can trust
    # ==================================================================
    def ch_tol(self):
        hd = self.heading("5 · Tolerances you can trust")
        rule = MathTex(r"\text{local error}_k", r"\ <\ ", r"\text{atol}", r"+", r"\text{rtol}\cdot|y_k|", font_size=60)
        rule[2].set_color(VC)
        rule[4].set_color(JC)
        self.fitw(rule, CX1 - CX0 - 0.4)
        rule.move_to([0, 1.9, 0])
        doc = Text("SciPy solve_ivp: the solver picks each step", font_size=TS, color=GREY_B).move_to([0, 0.85, 0])
        with self.S("Now the integrator itself. In your notebook, the solver chooses the step size for you.",
                    cite="SciPy 1.18.1, solve_ivp documentation (first_step, max_step)") as t:
            self.swap([FadeIn(hd), FadeIn(doc)], rt=0.8)
        txt = ("Each local error estimate must stay below an absolute tolerance, plus a relative tolerance times the size "
               "of that component.")
        with self.S(txt, cite="SciPy 1.18.1, solve_ivp documentation (rtol, atol)") as t:
            self.play(Write(rule), run_time=2.0)

        # two scales in one state
        y_base = -2.2
        sc = 0.36                                       # units per decade
        bars = VGroup()
        for x, val, col, tex in ((-2.6, R500, RC, r"|\mathbf r| \approx 7\times 10^{6}\ \mathrm{m}"),
                                 (2.6, V500, VC, rf"|\mathbf v| \approx {V500 / 1e3:.1f}\times 10^{{3}}\ \mathrm{{m/s}}")):
            hgt = sc * np.log10(val)
            b = Rectangle(width=1.0, height=hgt, stroke_width=0, fill_color=col, fill_opacity=0.85)
            b.move_to([x - 1.6, y_base + hgt / 2, 0])
            lab = MathTex(tex, font_size=MS, color=col).next_to(b, RIGHT, buff=0.3).align_to(b, UP)
            bars.add(VGroup(b, lab))
        base = ok(Line([CX0 + 0.4, y_base, 0], [CX1 - 0.4, y_base, 0], color=GREY_B, stroke_width=4))
        logn = Text("log scale", font_size=TS, color=GREY_B).move_to([0, y_base - 0.4, 0])
        assert bars[0][0].get_top()[1] < doc.get_bottom()[1] - 0.1
        perc = Text("docs: a separate atol per component can help", font_size=TS, color=GREY_B)
        txt = ("Your state mixes two scales. Positions are about seven million meters. Velocities are about seven "
               "and a half kilometers per second. The documentation even suggests a separate absolute tolerance per component, when "
               "scales differ.")
        with self.S(txt, cite="SciPy 1.18.1, solve_ivp documentation (rtol, atol)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(base), FadeIn(logn)], keep=[hd, rule], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(bars[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(bars[1]), run_time=1.0)
            self.at(t, T[3][0])
            perc.move_to([0, 0.85, 0])
            self.fitw(perc, CX1 - CX0 - 0.4)
            self.play(FadeIn(perc), run_time=0.9)

        qq = MathTex(r"\text{default rtol} = 10^{-3}:\ \ \text{position error per step} = \;?", font_size=MS, color=VC)
        self.fitw(qq, CX1 - CX0 - 0.4)
        qq.move_to([0, 0.85, 0])
        with self.S("Time for a quick check. The default relative tolerance is ten to the minus three. How much position "
                    "error does it allow, per step?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd, rule, base, logn, bars], rt=0.8)
        self.wait(QPAUSE)

        ans = MathTex(rf"10^{{-3}} \times {R500 / 1e3:,.0f}".replace(",", r"\,") + rf"\ \mathrm{{km}} \approx {ALLOW / 1e3:.1f}\ \mathrm{{km}}\ \text{{per step}}",
                      font_size=MS, color=VC)
        self.fitw(ans, CX1 - CX0 - 0.4)
        ans.move_to([0, 0.85, 0])
        goal = Text("lesson check: below 5 m after one day", font_size=TS, color=JC)
        txt = ("About seven kilometers, in every single step. The lesson check asks for five meters after a whole day.")
        with self.S(txt, cite="SciPy 1.18.1, solve_ivp documentation (defaults rtol 1e-3, atol 1e-6)") as t:
            T = self.sent_times(t, txt)
            self.swap([ReplacementTransform(qq, ans)], keep=[hd, rule, qq], rt=1.0)
            self.at(t, T[1][0])
            goal.move_to([0, -0.5, 0])
            self.play(FadeIn(goal), run_time=0.9)

        # variable step on an eccentric orbit (computed step points)
        s_ = 5.4 / (2 * A_EX)
        F = np.array([-1.8, -0.25, 0])                       # focus; perigee to the right
        orb_pts = [F + s_ * np.array([x, y, 0]) for x, y in
                   ((A_EX * (1 - E_EX ** 2) / (1 + E_EX * np.cos(nu)) * np.cos(nu),
                     A_EX * (1 - E_EX ** 2) / (1 + E_EX * np.cos(nu)) * np.sin(nu)) for nu in np.linspace(0, 2 * np.pi, 241))]
        orb = smooth_curve(orb_pts, GREY_B, 4)
        earth = earth_disc(F, R_E * s_)
        dots = VGroup(*[Dot(F + s_ * np.array([x, y, 0]), radius=0.045, color=VC) for x, y in STEP_PTS])
        assert orb.get_left()[0] > CX0 + 0.05 and orb.get_right()[0] < RBOX[0] - 0.05
        info = VGroup(Text("example orbit, e = 0.7", font_size=TS, color=GREY_B),
                      Text("variable step (DOP853)", font_size=TS, color=GREY_B),
                      Text("each dot: one step", font_size=TS, color=VC)).arrange(DOWN, buff=0.3)
        self.fitw(info, RW - 0.3)
        info.move_to([RX, 1.2, 0])
        lp = Text("perigee: fast, short steps", font_size=TS, color=VC)
        la = Text("far out: slow, long steps", font_size=TS, color=VC)
        VGroup(lp, la).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, -1.3, 0])
        self.fitw(VGroup(lp, la), RW - 0.3)
        txt = ("A variable step method also adapts to the orbit. On an eccentric orbit, it takes short steps near "
               "perigee, where the satellite is fast. Far out, where the satellite is slow, it takes long steps. A fixed step would "
               "waste time far out, or be too coarse at perigee.")
        with self.S(txt, cite="Vallado §8.5, pp. 527, 530") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), Create(orb), FadeIn(info)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.08), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lp), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(la), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Indicate(dots, color=WHITE, scale_factor=1.05), run_time=1.5)

        chk = VGroup(Text("1 · choose the method, rtol and atol", font_size=TX),
                     Text("2 · halve both: same answer?", font_size=TX),
                     Tex(r"3 $\,\cdot\,$ watch the drift of $E$ and $h_z$", font_size=MS, color=JC)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        self.fitw(chk, CX1 - CX0 - 0.6)
        chk.move_to(center_of(CBOX))
        txt = "Then check your choice. Cut both tolerances in half, and see if the answer changes. And watch the drift of E and h z."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chk[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(chk[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(chk[2]), run_time=0.8)
            with self.key_after(t, "Choose the method and the tolerances. Then test them, with the quantities that must "
                                   "stay constant.", cite=None) as t2:
                self.seq(t2, [(Circumscribe(chk[2], color=JC, stroke_width=5, buff=0.12), 1.5)])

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
        # 1: Cowell: gravity plus small extra pulls
        c = mid(0)
        e1 = earth_disc(c + np.array([-1.0, -0.35, 0]), 0.42)
        sp = c + np.array([0.9, 0.6, 0])
        u = (e1.get_center() - sp) / np.linalg.norm(e1.get_center() - sp)
        tipg = sp + 1.0 * u
        g = VGroup(e1, Dot(sp, radius=0.1, color=WHITE), ok(arrow2(sp, tipg, GC, 7, 0.22)),
                   ok(arrow2(tipg, tipg + 0.6 * DOWN, JC, 7, 0.2)), ok(arrow2(tipg + 0.6 * DOWN, tipg + np.array([-0.5, -0.95, 0]), DC, 7, 0.2)))
        out.append(VGroup(g, cap(0, MathTex(r"\ddot{\mathbf r} = -\mu\mathbf r/r^3 + \mathbf a_{\text{pert}}", font_size=MS))))
        # 2: the J2 field
        c = mid(1)
        g = VGroup(earth_ellipse(c, 0.36, 0.31))
        for lat, a in FIELD:
            p = c + 0.6 * dirv(lat)
            d = np.array([a[0], a[1], 0.0]) / _amax * 0.56
            g.add(ok(arrow2(p, p + d, JC, 6, 0.15)))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf a_{J_2} = \nabla U_{J_2}", font_size=MS))))
        # 3: zonal field seen from the pole
        c = mid(2)
        Rd = 0.8
        g = VGroup(earth_disc(c, Rd),
                   ok(Circle(radius=Rd * 0.82, color=JC, stroke_width=0, fill_color=JC, fill_opacity=0.35).move_to(c)),
                   ok(Circle(radius=Rd * 0.82, color=JC, stroke_width=4).move_to(c)), gw_line(c, Rd, 30),
                   ok(Arc(radius=Rd + 0.25, start_angle=10 * D2R, angle=100 * D2R, arc_center=c, color=YELLOW, stroke_width=5)))
        out.append(VGroup(g, cap(2, Text("static field", font_size=TS))))
        # 4: E flat, two-body energy wiggles
        c = mid(3)
        o = c + np.array([-1.5, -0.1, 0])
        xs = np.linspace(0, 3.0, 121)
        wig = polyline([o + np.array([x, 0.4 * np.cos(4 * np.pi * x), 0]) for x in xs], VC, 4)
        g = VGroup(wig, polyline([o, o + 3.0 * RIGHT], RC, 6))
        out.append(VGroup(g, cap(3, MathTex(r"E,\ h_z\ \text{constant}", font_size=MS))))
        # 5: step dots on the eccentric orbit
        c = mid(4)
        s2 = 2.6 / (2 * A_EX)
        F = c + np.array([0.95, 0, 0])
        g = VGroup(earth_disc(F, max(0.08, R_E * s2)))
        for x, y in STEP_PTS:
            g.add(Dot(F + s2 * np.array([x, y, 0]), radius=0.03, color=VC))
        out.append(VGroup(g, cap(4, Text("verify tolerances", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Every force adds to one equation of motion. The J two pull is the gradient of one potential, inward at "
               "the equator, outward at the poles. With a fixed spin axis, that field does not change with time.")
        with self.S(txt, cite="Vallado §8.4, p. 525, Eq. (8-3); §8.6.1, pp. 545, 547", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=GC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("So the full energy and h z stay constant. And a variable step follows your tolerances, so choose them, and "
               "verify them.")
        with self.S(txt, cite="Vallado §8.2, p. 521; §8.5, p. 530", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("five functions  ·  gnclab check m04.L1", font_size=TX, color=GREY_B),
                     Text("sketch the tolerance study first  ·  D1, D2", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the five functions, and run the lesson check. Before the "
                    "tolerance study, sketch the result you expect. Then derive D one and D two on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
