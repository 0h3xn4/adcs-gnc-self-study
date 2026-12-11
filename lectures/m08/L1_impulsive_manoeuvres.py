"""m08.L1 - Impulsive manoeuvres and delta-v budgets (animated lecture).

Built on the approved lectures (M01 L1-L3, M04, M05): same layout grid, helpers and colours.

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code:

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration uses
  (asserted below): speeds by vis-viva, transfer costs and times, the crossing and the peak of the
  transfer curves (root finding and a bounded maximum), plane-change costs, mass ratios;
- all orbit pictures are flat 2-D sketches; sketches that are not to scale say so;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m08.py, lesson m08 L1): the lecture does not show or say the first
Hohmann burn in symbols (derivation D1) and does not show Vallado's scaled Hohmann cost, Eq. (6-5),
which contains it. It does not show the propellant-mass form of the rocket equation (the lesson
says "invert the equation yourself"; drill m08 prop-mass); the propellant curve is computed and
shown as numbers only. It does not name the cross product that gives the circular direction (the
lesson asks the learner to find it). It does not use the lesson's "Do it" case (400 km LEO to GEO
with 28.5 deg) or the drill shapes (GTO apogee to GEO); the worked examples are fixed: 7000 km to
21000 km radius, 10 deg, Isp 300 s, R = 20 with r_b = 60 r1. It names D1, the notebook and
"gnclab check m08.L1" instead.

Course conventions (lesson m08 L1): SI units, mu = 3.986004418e14 m^3/s^2, g0 = 9.80665 m/s^2,
pure two-body Earth, ECI frame. Every cited narration block is listed in
L1_impulsive_manoeuvres.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.optimize import brentq, minimize_scalar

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
VC = YELLOW                       # velocities
BC = RED                          # burns (delta-v)
HC = "#58c4dd"                    # Hohmann transfer (the course's BLUE accent)
BE = GREEN                        # bi-elliptic transfer
PC = ORANGE                       # propellant
OC = GREY_B                       # circular orbits, axes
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
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (lesson; Vallado constants)
G0 = 9.80665                      # m/s^2 (lesson)


def vv(r, a):
    """Vis-viva, Vallado Eq. (1-22): v^2 = mu (2/r - 1/a)."""
    return np.sqrt(MU * (2 / r - 1 / a))


def vcirc(r):
    return np.sqrt(MU / r)        # a = r (Vallado p. 320, v_circle)


# chapter 1: rocket equation, Isp 300 s, dry mass 1000 kg (computed example)
ISP = 300.0
VE = ISP * G0                     # effective exhaust speed (Vallado Ex. 6-13, p. 388)
MDRY = 1000.0
assert f"{VE:.0f}" == "2942" and f"{np.exp(1e3 / VE):.2f}" == "1.40"


def m_start(dv):
    """Start mass for a given dv and the fixed dry mass: Delta v = Isp g0 ln(m0/mf) solved for m0
    (no propellant formula is written out on screen)."""
    return MDRY * np.exp(dv / VE)


PROP = {k: m_start(k * 1e3) - MDRY for k in (1, 2, 4)}
assert [f"{PROP[k]:.0f}" for k in (1, 2, 4)] == ["405", "974", "2895"]
assert PROP[2] / PROP[1] > 2.3 and PROP[4] / PROP[1] > 7                   # "far more than double"
for _k in (1, 2, 4):                                                        # the rocket equation holds
    assert abs(ISP * G0 * np.log(m_start(_k * 1e3) / MDRY) - _k * 1e3) < 1e-9

# chapter 2: Hohmann from 7000 km to 21000 km radius (Vallado §6.3.1, Algorithm 36, computed)
R1, R2 = 7000e3, 21000e3
AT = (R1 + R2) / 2                                                           # Eq. (6-3)
VC1, VC2 = vcirc(R1), vcirc(R2)
VP, VA = vv(R1, AT), vv(R2, AT)
DV1, DV2 = VP - VC1, VC2 - VA
DVH = DV1 + DV2
TOF = np.pi * np.sqrt(AT ** 3 / MU)                                          # Eq. (6-3)
assert [f"{x / 1e3:.2f}" for x in (VC1, VP, VA, VC2)] == ["7.55", "9.24", "3.08", "4.36"]
assert [f"{x / 1e3:.2f}" for x in (DV1, DV2, DVH)] == ["1.70", "1.28", "2.97"]
assert f"{TOF / 3600:.1f}" == "2.3"
assert [f"{x / 1e3:.3f}" for x in (VP, VC1, DV1, VC2, VA, DV2, DVH)] == \
    ["9.242", "7.546", "1.696", "4.357", "3.081", "1.276", "2.972"]
assert abs(9.242 - 7.546 - 1.696) < 1e-9 and abs(4.357 - 3.081 - 1.276) < 1e-9 and abs(1.696 + 1.276 - 2.972) < 1e-9
assert VA < VC2                                                              # slower at the top
assert abs(VP * R1 - VA * R2) < 1e-6 * VP * R1                               # same h at both apsides


# chapter 3: Hohmann versus bi-elliptic, scaled by v_c1 (computed with vis-viva in canonical units)
def hoh_scaled(R):
    r1, r2 = 1.0, R
    a = (r1 + r2) / 2
    return (np.sqrt(2 / r1 - 1 / a) - 1) + (np.sqrt(1 / r2) - np.sqrt(2 / r2 - 1 / a))


def bi_scaled(R, Rs):
    """Three tangential burns, Vallado Algorithm 37 (p. 326), mu = r1 = 1."""
    r1, r2, rb = 1.0, R, Rs
    a1, a2 = (r1 + rb) / 2, (r2 + rb) / 2
    d1 = np.sqrt(2 / r1 - 1 / a1) - 1
    d2 = np.sqrt(2 / rb - 1 / a2) - np.sqrt(2 / rb - 1 / a1)
    d3 = np.sqrt(1 / r2) - np.sqrt(2 / r2 - 1 / a2)
    return abs(d1) + abs(d2) + abs(d3)


def bi_inf(R):
    """Far point at infinity: the limit of bi_scaled for Rs -> inf (checked below)."""
    return (np.sqrt(2) - 1) * (1 + np.sqrt(1 / R))


for _R in (5.0, 12.0, 30.0):
    assert abs(bi_scaled(_R, 1e12) - bi_inf(_R)) < 1e-5                    # limit is right
assert abs(hoh_scaled(3.0) - DVH / VC1) < 1e-12                              # same as chapter 2
R_CROSS = brentq(lambda R: hoh_scaled(R) - bi_inf(R), 5, 14)
R_PEAK = minimize_scalar(lambda R: -hoh_scaled(R), bounds=(5, 30), method="bounded",
                         options={"xatol": 1e-9}).x
assert f"{R_CROSS:.2f}" == "11.94" and abs(R_CROSS - 11.93876) < 1e-4       # Vallado Eq. (6-8)
assert f"{R_PEAK:.2f}" == "15.58" and abs(R_PEAK - 15.58176) < 1e-3         # Vallado Eq. (6-6)
RQ = 10.0                                                                     # quick check
assert hoh_scaled(RQ) < bi_inf(RQ) and hoh_scaled(RQ) < bi_scaled(RQ, 60)
RX_, RSX = 20.0, 60.0                                                         # example: R = 20, r_b = 60 r1
H20, B20 = hoh_scaled(RX_), bi_scaled(RX_, RSX)
assert f"{H20:.3f}" == "0.535" and f"{B20:.3f}" == "0.521" and f"{H20 - B20:.3f}" == "0.014"
assert (H20 - B20) / H20 < 0.03                                              # "under three percent"
T_H = 0.5 * ((1 + RX_) / 2) ** 1.5                                           # in periods of the start circle
T_B = 0.5 * ((1 + RSX) / 2) ** 1.5 + 0.5 * ((RX_ + RSX) / 2) ** 1.5
assert f"{T_H:.0f}" == "17" and f"{T_B:.0f}" == "211" and 12 < T_B / T_H < 13  # "about twelve times"

# chapter 4: plane changes (Vallado Eqs. (6-2)/(6-31), (6-19); computed)
V_LEO = 7.7e3
DV_1DEG = 2 * V_LEO * np.sin(0.5 * D2R)
assert f"{DV_1DEG:.0f}" == "134"
DI = 10.0
PC_IN = 2 * VC1 * np.sin(DI * D2R / 2)                                       # 10 deg on the inner circle
PC_OUT = 2 * VC2 * np.sin(DI * D2R / 2)                                      # 10 deg on the outer circle
assert f"{PC_IN / 1e3:.2f}" == "1.32" and f"{PC_OUT / 1e3:.2f}" == "0.76"
SEP = DV2 + PC_OUT                                                           # circularize, then turn
COMB = np.sqrt(VA ** 2 + VC2 ** 2 - 2 * VA * VC2 * np.cos(DI * D2R))         # one burn at the top
assert f"{SEP / 1e3:.2f}" == "2.04" and f"{COMB / 1e3:.2f}" == "1.43"
_va_vec = VA * np.array([1.0, 0, 0])
_vc_vec = VC2 * np.array([np.cos(DI * D2R), np.sin(DI * D2R), 0])
assert abs(np.linalg.norm(_vc_vec - _va_vec) - COMB) < 1e-6                 # law of cosines = vector difference

# chapter 5: circularize at a point of the transfer ellipse (true anomaly 70 deg), as vectors
E_T = (R2 - R1) / (R2 + R1)
P_T = AT * (1 - E_T ** 2)
NU = 70.0
R_NU = P_T / (1 + E_T * np.cos(NU * D2R))
_ur = np.array([np.cos(NU * D2R), np.sin(NU * D2R), 0.0])
_ut = np.array([-np.sin(NU * D2R), np.cos(NU * D2R), 0.0])
V_NU = np.sqrt(MU / P_T) * (E_T * np.sin(NU * D2R) * _ur + (1 + E_T * np.cos(NU * D2R)) * _ut)
VT_NU = vcirc(R_NU) * _ut                                                     # size sqrt(mu/r), at right angles to r
DV_NU = VT_NU - V_NU
assert abs(np.linalg.norm(V_NU) - vv(R_NU, AT)) < 1e-6                       # vis-viva agrees
assert abs(VT_NU @ _ur) < 1e-9 and np.cross(_ur, VT_NU)[2] > 0 and np.cross(_ur, V_NU)[2] > 0
assert V_NU @ _ur > 0 and abs(DV_NU @ _ur + V_NU @ _ur) < 1e-9                            # it removes the motion along r
assert abs(DV_NU @ V_NU) / (np.linalg.norm(DV_NU) * np.linalg.norm(V_NU)) < 0.9         # not along v
assert 0 < np.linalg.norm(DV_NU) < np.linalg.norm(V_NU)                         # not shown as a number

# chapter 5: the budget, same Isp: mass ratios multiply, so add delta-v first
RAT1, RAT2, RATT = np.exp(DV1 / VE), np.exp(DV2 / VE), np.exp(DVH / VE)
assert abs(RAT1 * RAT2 - RATT) < 1e-12
assert [f"{x:.3f}" for x in (RAT1, RAT2, RATT)] == ["1.780", "1.543", "2.746"]
assert abs(1.780 * 1.543 - 2.746) < 1e-3                                       # shown "≈" holds


# ----------------------------------------------------------------------------
# drawing helpers (as in M03-M05)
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


def ring(c, r, color=OC, sw=4):
    return ok(Circle(radius=r, color=color, stroke_width=sw).move_to(c))


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


def conic_pts(F, rp, ra, th0, th1, n=121, rot=0.0):
    """Points of an ellipse with focus F, periapsis rp along angle rot, apoapsis ra (scene units),
    from true anomaly th0 to th1 (degrees)."""
    a = (rp + ra) / 2
    e = (ra - rp) / (ra + rp)
    p = a * (1 - e * e)
    out = []
    for th in np.linspace(th0, th1, n):
        r = p / (1 + e * np.cos(th * D2R))
        out.append(F + r * dirv(th + rot))
    return out


class Lecture(LectureScene):
    lecture_id = "m08.L1"
    title = "Impulsive manoeuvres and delta-v budgets"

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

    def key_after(self, t, text, cite):
        self.at(t, t.duration - OVL)
        return self.say(text, cite=cite, tone="key")

    def construct(self):
        self.intro()
        self.ch_rocket()
        self.ch_hohmann()
        self.ch_bielliptic()
        self.ch_plane()
        self.ch_vectors()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def hohmann_picture(self, c, k):
        """Inner circle, outer circle, transfer half-ellipse (scene units = k * metres), to scale."""
        r1, r2 = R1 * k, R2 * k
        earth = earth_disc(c, 6378137.0 * k)
        c1 = ring(c, r1)
        c2 = ring(c, r2)
        tr = polyline(conic_pts(c, r1, r2, 0, 180), HC, 6)
        tr_back = ok(DashedVMobject(polyline(conic_pts(c, r1, r2, 180, 360), HC, 4), num_dashes=30))
        return earth, c1, c2, tr, tr_back

    def plot_frame(self, x0, x1, y0, y1, Rmin=5.0, Rmax=40.0, vmin=0.47, vmax=0.56):
        """Axes for Delta v / v_c1 against R (computed curves), zoomed y range."""
        def P(R, v):
            return np.array([x0 + (x1 - x0) * (R - Rmin) / (Rmax - Rmin), y0 + (y1 - y0) * (v - vmin) / (vmax - vmin), 0])
        axes = VGroup(ok(arrow2(np.array([x0, y0, 0]), np.array([x1 + 0.35, y0, 0]), OC, 5, 0.2)),
                      ok(arrow2(np.array([x0, y0, 0]), np.array([x0, y1 + 0.35, 0]), OC, 5, 0.2)))
        ticks = VGroup()
        for R in (10, 20, 30, 40):
            p = P(R, vmin)
            ticks.add(ok(Line(p + 0.12 * DOWN, p + 0.12 * UP, color=OC, stroke_width=4)))
            if R == 20:
                ticks.add(MathTex(str(R), font_size=MS, color=OC).move_to(p + 0.45 * DOWN))
        for v in (0.50, 0.54):
            p = P(Rmin, v)
            ticks.add(ok(Line(p + 0.12 * LEFT, p + 0.12 * RIGHT, color=OC, stroke_width=4)))
            ticks.add(MathTex(f"{v:.2f}", font_size=MS, color=OC).next_to(p, LEFT, buff=0.2))
        xl = MathTex(r"R = r_2/r_1", font_size=MS, color=OC).move_to(P(Rmax, vmin) + 0.45 * DOWN)
        xl.align_to(P(Rmax, vmin) + 0.5 * RIGHT, RIGHT)
        yl = MathTex(r"\Delta v / v_{c1}", font_size=MS, color=OC).next_to(P(Rmin, vmax) + 0.35 * UP, UP, buff=0.12)
        yl.align_to(P(Rmin, vmax) + 0.6 * LEFT, LEFT)
        Rs = np.linspace(Rmin, Rmax, 351)
        ch = polyline([P(R, hoh_scaled(R)) for R in Rs], HC, 7)
        Rb = [R for R in Rs if bi_inf(R) <= vmax]
        cb = polyline([P(R, bi_inf(R)) for R in Rb], BE, 7)
        return axes, ticks, xl, yl, ch, cb, P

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

        c = np.array([-3.0, -0.45, 0])
        rp, ra = 1.55, 2.45
        earth = earth_disc(c, 0.75)
        circ = ring(c, rp)
        ell = polyline(conic_pts(c, rp, ra, 0, 360, 181), HC, 6)
        sp = c + rp * RIGHT
        sat = Dot(sp, radius=0.12, color=WHITE)
        v0 = ok(arrow2(sp, sp + 1.1 * UP, VC, 7, 0.22))
        dv = ok(arrow2(sp + 1.1 * UP, sp + 1.6 * UP, BC, 8, 0.22))
        lv = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(v0, RIGHT, buff=0.2)
        ldv = MathTex(r"\Delta\mathbf v", font_size=MS, color=BC).next_to(dv, RIGHT, buff=0.2)
        sk = Text("sketch: one burn, new orbit", font_size=TS, color=GREY_B).move_to([c[0] - 0.4, 2.45, 0])
        info = VGroup(Text("Gemini 3 · 23 March 1965", font_size=TX, color=WHITE),
                      Text("first actual manoeuvre", font_size=TX, color=GREY_B),
                      Text("of a crewed spacecraft", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.18)
        self.fitw(info, RW - 0.8)
        info.move_to([RX + 0.3, 1.2, 0])
        imp = VGroup(Text("model: an instant", font_size=TX, color=BC),
                     Text("change of velocity", font_size=TX, color=BC)).arrange(DOWN, buff=0.15)
        imp.move_to([RX + 0.5, -1.4, 0])
        assert ell.get_left()[0] > CX0 and info.get_left()[0] > c[0] + ra - 0.6 + 0.3 and sk.get_bottom()[1] > c[1] + 2.0
        txt = ("Welcome to Module eight. On Gemini three, its crew flew the first actual "
               "maneuver of a crewed spacecraft. Historically, maneuvers like this are treated as instant changes "
               "of velocity. That is the model for this whole lesson.")
        with self.S(txt, cite="Vallado §6.1, p. 318") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), FadeIn(circ), FadeIn(sat), GrowArrow(v0), FadeIn(lv),
                      FadeIn(sk), FadeIn(info), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(dv), FadeIn(ldv), run_time=1.0)
            self.play(Create(ell), FadeIn(imp), run_time=1.6)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module eight, lesson one. Module seven closed the loops that point and steer a vehicle. "
               "Now you move the orbit itself. Lambert's problem comes next, and relative motion closes the module "
               "in lesson five.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Circumscribe(mods[6], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.2)
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.2)

        # recap of M07 L5 -------------------------------------------------------
        h_back = band_title("From Module 7, lesson 5")
        th = self.m07l5_thumbs()
        txt = ("First, a short look back at the last lesson. A fast rate loop runs inside a slower attitude loop. A mixer maps total "
               "thrust and torque to the four motor thrusts. And at the motor limits, your allocator gave up yaw first.")
        with self.S(txt, cite="FBS §12.6, pp. 12-27–12-28; Lee et al. 2010, §II, p. 2, Eq. (1); lesson m07 L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ go between $\Delta v$ and propellant mass", font_size=MS),
            Tex(r"2 $\,\cdot\,$ compute Hohmann and bi-elliptic transfers", font_size=MS),
            Tex(r"3 $\,\cdot\,$ combine a plane change with a speed change", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Go between delta v and propellant, with the rocket equation. "
               "Compute Hohmann and bi-elliptic transfers, and say when each one wins. And combine a plane change "
               "with a speed change, in one burn vector.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One kick, one log", "Vis-viva and Hohmann", "Three burns can win",
                        "Turning the plane", "Burns as vectors, and the budget", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m07l5_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: cascade: inner rate loop inside the outer attitude loop
        m = mid(0)
        outer = ok(RoundedRectangle(width=3.6, height=2.6, corner_radius=0.2, color=OC, stroke_width=5).move_to(m))
        inner = ok(RoundedRectangle(width=2.2, height=1.2, corner_radius=0.15, color=YELLOW, stroke_width=6).move_to(m + 0.35 * DOWN))
        g = VGroup(outer, inner, Text("attitude", font_size=TS, color=OC).move_to(m + 0.85 * UP),
                   Text("rate", font_size=TS, color=YELLOW).move_to(inner))
        out.append(VGroup(g, cap(0, Text("inner loop: fast", font_size=TS))))
        # 2: X quadrotor with four rotors
        m = mid(1)
        d = 0.95
        g = VGroup()
        for sx, sy, cw_ in ((1, 1, False), (-1, -1, False), (-1, 1, True), (1, -1, True)):
            p = m + np.array([sx * d, sy * d, 0])
            g.add(ok(Line(m, p, color=OC, stroke_width=6)))
            g.add(ok(Circle(radius=0.42, color=HC, stroke_width=5).move_to(p)))
            a0, da = (100, -200) if cw_ else (-100, 200)
            g.add(ok(Arc(radius=0.28, start_angle=a0 * D2R, angle=da * D2R, arc_center=p, color=WHITE,
                         stroke_width=4).add_tip(tip_length=0.12)))
        g.add(Square(0.4, color=WHITE, stroke_width=5, fill_color=EARTH, fill_opacity=1).move_to(m))
        for x in g:
            x.audit_ok = True
        out.append(VGroup(g, cap(1, MathTex(r"(T,\boldsymbol\tau)\ \to\ T_1\dots T_4", font_size=MS))))
        # 3: allocation: T, tau_x, tau_y kept, tau_z scaled down
        m = mid(2)
        bars = VGroup()
        names = [r"T", r"\tau_x", r"\tau_y", r"\tau_z"]
        hs = [1.7, 1.2, 1.0, 0.45]
        for i, (nm, h) in enumerate(zip(names, hs)):
            x = m[0] - 1.2 + 0.8 * i
            col = GREEN if i < 3 else RED
            b = Rectangle(width=0.5, height=h, color=col, fill_color=col, fill_opacity=0.6, stroke_width=4)
            b.move_to([x, m[1] - 0.9 + h / 2, 0])
            bars.add(ok(b), MathTex(nm, font_size=MS, color=col).move_to([x, m[1] - 1.35, 0]))
        ghost = ok(DashedVMobject(Rectangle(width=0.5, height=1.3, color=RED, stroke_width=4), num_dashes=16)
                   .move_to([m[0] + 1.2, m[1] - 0.9 + 0.65, 0]))
        out.append(VGroup(VGroup(bars, ghost), cap(2, Text("yaw gives way first", font_size=TS))))
        return out

    # ==================================================================
    # 1 · One kick, one log
    # ==================================================================
    def ch_rocket(self):
        hd = self.heading("1 · One kick, one log")
        cL, cR = np.array([LX, -0.5, 0]), np.array([RX, -0.5, 0])
        ro, re_ = 1.9, 0.85
        eL, oL = earth_disc(cL, re_), ring(cL, ro)
        eR, oR = earth_disc(cR, re_), ring(cR, ro)
        burn = ok(Arc(radius=ro, start_angle=-25 * D2R, angle=50 * D2R, arc_center=cL, color=PC, stroke_width=14))
        lab_f = Text("finite burn: minutes", font_size=TS, color=PC).move_to([LX, 2.2, 0])
        sp = cR + ro * RIGHT
        dot = Dot(sp, radius=0.12, color=WHITE)
        kick = ok(arrow2(sp, sp + 1.2 * UP, BC, 8, 0.24))
        lab_i = Text("impulse: same r, new v", font_size=TS, color=BC).move_to([RX, 2.2, 0])
        self.fitw(lab_i, RW - 0.2)
        rule = Text("fine if the burn is a small part of the period", font_size=TS, color=GREY_B).move_to([0, -2.85, 0])
        self.fitw(rule, CX1 - CX0 - 0.3)
        assert oL.get_bottom()[1] > rule.get_top()[1] + 0.05 and lab_f.get_bottom()[1] > oL.get_top()[1] + 0.05
        txt = ("Real burns are not instant. They can last several minutes. Yet if a burn takes only a small part of "
               "the orbital period, you can treat it as an instant kick. Same position, new velocity.")
        with self.S(txt, cite="Vallado §6.1, p. 318; §7.7, p. 499; §6.3, p. 321") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(eL), FadeIn(oL)], rt=1.0)
            self.play(Create(burn), FadeIn(lab_f), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(eR), FadeIn(oR), FadeIn(dot), run_time=0.8)
            self.play(GrowArrow(kick), FadeIn(lab_i), run_time=1.0)
            self.play(FadeIn(rule), run_time=0.8)

        eq = MathTex(r"\Delta v", r"=", r"I_{sp}\,g_0", r"\,\ln\frac{m_0}{m_f}", font_size=60).move_to([0, 1.7, 0])
        eq[2].set_color(PC)
        ve = MathTex(r"v_e = I_{sp}\,g_0", r"\ \ \text{(effective exhaust speed)}", font_size=MS).move_to([0, 0.35, 0])
        self.fitw(ve, CX1 - CX0 - 0.4)
        ve[0].set_color(PC)
        bx = -1.6
        b0 = VGroup(ok(Rectangle(width=1.2, height=0.7, color=OC, fill_color=OC, fill_opacity=0.5, stroke_width=4)),
                    ok(Rectangle(width=1.2, height=1.2, color=PC, fill_color=PC, fill_opacity=0.5, stroke_width=4))
                    ).arrange(UP, buff=0)
        b0.move_to([bx, -1.85, 0])
        b1 = ok(Rectangle(width=1.2, height=0.7, color=OC, fill_color=OC, fill_opacity=0.5, stroke_width=4))
        b1.align_to(b0, DOWN).set_x(1.6)
        l0 = MathTex(r"m_0", font_size=MS).next_to(b0, LEFT, buff=0.3)
        l1 = MathTex(r"m_f", font_size=MS).next_to(b1, RIGHT, buff=0.3)
        arr = ok(arrow2([bx + 0.85, -2.2, 0], [1.6 - 0.85, -2.2, 0], BC, 6, 0.2))
        assert b0.get_top()[1] < ve.get_bottom()[1] - 0.1
        txt = ("What does a kick cost? The ideal rocket equation answers it. Delta v equals the specific impulse, "
               "times g zero, times the log of the start mass over the final mass. Specific impulse times g zero is "
               "the effective exhaust speed.")
        with self.S(txt, cite="Vallado §6.7.1, p. 373; Ex. 6-13, p. 388") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(b0), FadeIn(l0)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(Write(eq), run_time=1.8)
            self.play(GrowArrow(arr), FadeIn(b1), FadeIn(l1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(ve), run_time=1.0)

        # the curve: propellant for a 1000 kg dry mass, Isp 300 s (computed)
        x0, x1, y0, y1 = -5.6, 1.4, -2.3, 1.9
        dvmax, pmax = 4.2e3, 3.2e3

        def P(dv, mp):
            return np.array([x0 + (x1 - x0) * dv / dvmax, y0 + (y1 - y0) * mp / pmax, 0])
        axes = VGroup(ok(arrow2(P(0, 0), P(dvmax, 0) + 0.35 * RIGHT, OC, 5, 0.2)),
                      ok(arrow2(P(0, 0), P(0, pmax) + 0.35 * UP, OC, 5, 0.2)))
        ticks = VGroup()
        for k in (1, 2, 3, 4):
            p = P(k * 1e3, 0)
            ticks.add(ok(Line(p + 0.12 * DOWN, p + 0.12 * UP, color=OC, stroke_width=4)),
                      MathTex(str(k), font_size=MS, color=OC).move_to(p + 0.45 * DOWN))
        xl = MathTex(r"\Delta v\ \ (\mathrm{km/s})", font_size=MS, color=OC).move_to(P(dvmax, 0) + np.array([-0.6, 0.55, 0]))
        yl = Text("propellant (kg)", font_size=TS, color=PC).next_to(P(0, pmax), RIGHT, buff=0.3)
        info = VGroup(Text("dry mass 1000 kg", font_size=TX), MathTex(r"I_{sp} = 300\ \mathrm{s}", font_size=MS)
                      ).arrange(DOWN, buff=0.25).move_to([4.4, 1.6, 0])
        qq = VGroup(MathTex(r"2\times\Delta v", font_size=MT, color=VC),
                    Text("2 × propellant?", font_size=TX, color=VC)).arrange(DOWN, buff=0.25).move_to([4.4, -0.4, 0])
        self.fitw(qq, 4.0)
        with self.S("Before I show it. You double the delta v. Does the propellant double too?", tone="question") as t:
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl), FadeIn(yl), FadeIn(info), FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        dvs = np.linspace(0, 4.1e3, 120)
        curve = polyline([P(d, m_start(d) - MDRY) for d in dvs], PC, 7)
        dots = VGroup(*[Dot(P(k * 1e3, PROP[k]), radius=0.11, color=WHITE) for k in (1, 2, 4)])
        labs = VGroup(MathTex(rf"{PROP[1]:.0f}", font_size=MS).next_to(dots[0], UP, buff=0.2).shift(0.25 * LEFT),
                      MathTex(rf"{PROP[2]:.0f}", font_size=MS).next_to(dots[1], UP, buff=0.2).shift(0.3 * LEFT),
                      MathTex(rf"{PROP[4]:.0f}\ \mathrm{{kg}}", font_size=MS).next_to(dots[2], LEFT, buff=0.25))
        comp = Text("computed", font_size=TS, color=GREY_B).move_to([4.4, -2.3, 0])
        assert labs[2].get_left()[0] > labs[1].get_right()[0] + 0.1 or labs[2].get_bottom()[1] > labs[1].get_top()[1] + 0.1
        txt = ("Let's compute it, for a specific impulse of three hundred seconds and a dry mass of one thousand "
               "kilograms. One kilometer per second needs about four hundred kilograms of propellant. Two kilometers "
               "per second need almost a thousand. Four need almost three thousand.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(comp)], keep=[hd, axes, ticks, xl, yl, info], rt=0.8)
            self.play(Create(curve), run_time=2.0)
            for k in range(3):
                self.at(t, T[k + 1][0])
                self.play(FadeIn(dots[k], scale=1.5), FadeIn(labs[k]), run_time=0.8)

        fac = MathTex(rf"\text{{each km/s: }} \times {np.exp(1e3 / VE):.2f}", font_size=MS, color=PC).move_to([4.4, -0.4, 0])
        self.fitw(fac, 4.4)
        note = VGroup(Text("formula: derive it", font_size=TS, color=GREY_B),
                      Text("in the notebook", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(note, 4.4)
        note.move_to([4.4, -1.3, 0])
        fac.move_to([4.4, -0.1, 0])
        assert fac.get_bottom()[1] > note.get_top()[1] + 0.15 and note.get_bottom()[1] > comp.get_top()[1] + 0.1
        txt = ("In plain words. Each extra kilometer per second multiplies the start mass by the same factor. So the "
               "last kilometers per second are the most expensive ones. Because of the log, the propellant grows "
               "exponentially with delta v. Turn the equation around yourself, in the notebook.")
        with self.S(txt, cite="Vallado §6.7.1, p. 373", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(fac)],
                      keep=[hd, axes, ticks, xl, yl, info, curve, dots, labs, comp], rt=0.8)
            self.play(Indicate(dots[2], color=WHITE, scale_factor=1.6), run_time=1.4)
            self.at(t, T[3][0])
            self.play(Indicate(curve, color=WHITE, scale_factor=1.02), FadeIn(note), run_time=1.5)

    # ==================================================================
    # 2 · Vis-viva and Hohmann
    # ==================================================================
    def ch_hohmann(self):
        hd = self.heading("2 · Vis-viva and Hohmann")
        # an ellipse with speed arrows at the low and the high point (lengths to scale)
        c = np.array([-2.5, -0.6, 0])
        rp, ra = 0.9, 2.7
        ell = polyline(conic_pts(c, rp, ra, 0, 360, 181), HC, 6)
        earth = earth_disc(c, 0.45)
        kv = 1.6 / vv(rp, (rp + ra) / 2)
        Pp, Pa = c + rp * RIGHT, c + ra * LEFT
        ap = ok(arrow2(Pp, Pp + kv * vv(rp, (rp + ra) / 2) * UP, VC, 7, 0.22))
        aa = ok(arrow2(Pa, Pa + kv * vv(ra, (rp + ra) / 2) * DOWN, VC, 7, 0.22))
        lf = Text("fast", font_size=TS, color=VC).next_to(ap, RIGHT, buff=0.2)
        ls = Text("slow", font_size=TS, color=VC).next_to(aa, RIGHT, buff=0.2)
        vis = MathTex(r"v^2 = \mu\left(\frac{2}{r} - \frac{1}{a}\right)", font_size=60).move_to([RX + 0.3, 1.3, 0])
        circ = MathTex(r"a = r:\quad v_c = \sqrt{\mu/r}", font_size=MT, color=OC).move_to([RX + 0.3, -0.6, 0])
        assert ls.get_left()[0] > CX0 and ell.get_top()[1] < CY1
        txt = ("To size each kick, you need the speed at every point of an orbit. The vis-viva equation gives it. "
               "Speed squared equals mu, times two over r, minus one over a. On a circle, a equals r, so the speed "
               "is the square root of mu over r.")
        with self.S(txt, cite="Vallado §1.3.3, p. 27, Eq. (1-22); §6.3, p. 320") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), Create(ell)], rt=1.2)
            self.play(GrowArrow(ap), FadeIn(lf), run_time=0.9)
            self.play(GrowArrow(aa), FadeIn(ls), run_time=0.9)
            self.at(t, T[1][0])
            self.play(Write(vis), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(circ), run_time=1.0)

        txt = ("In plain words. Close in, you move fast. Far out, you move slowly. And at the same radius, a bigger "
               "orbit means a higher speed. With a little geometry, that is all a transfer needs.")
        with self.S(txt, cite="Vallado §1.3.3, p. 27, Eq. (1-22)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(ap, color=WHITE, scale_factor=1.15), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(aa, color=WHITE, scale_factor=1.15), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(vis, color=WHITE, scale_factor=1.05), run_time=1.2)

        # the Hohmann picture, to scale
        k = 2.7 / R2
        c = np.array([-3.25, -0.3, 0])
        earth, c1, c2, tr, tr_back = self.hohmann_picture(c, k)
        p1, p2 = c + R1 * k * RIGHT, c + R2 * k * LEFT
        sat = Dot(p1, radius=0.11, color=WHITE)
        b1 = ok(arrow2(p1, p1 + 0.9 * UP, BC, 8, 0.22))
        b2 = ok(arrow2(p2, p2 + 0.75 * DOWN, BC, 8, 0.22))
        n1 = MathTex(r"1", font_size=MS, color=BC).next_to(b1, RIGHT, buff=0.15)
        n2 = MathTex(r"2", font_size=MS, color=BC).next_to(b2, LEFT, buff=0.15)
        lr1 = MathTex(r"r_1", font_size=MS, color=OC).move_to(c + 1.3 * dirv(-18))
        lr2 = MathTex(r"r_2", font_size=MS, color=OC).move_to(c + 2.7 * dirv(-40) + np.array([0.45, -0.1, 0]))
        tsc = Text("to scale", font_size=TS, color=GREY_B).move_to([-5.6, 2.45, 0])
        assert c2.get_left()[0] > CX0 and c2.get_bottom()[1] > CY0 and lr2.get_right()[0] < SPLIT - 0.1
        txt = ("Now move from a small circle to a big one, in the same plane. The Hohmann transfer uses an ellipse "
               "that touches both circles. Burn one along the velocity, on the inner circle. Coast half an ellipse. "
               "Then burn two, on the outer circle.")
        with self.S(txt, cite="Vallado §6.3.1, pp. 322–323, Fig. 6-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(c1), FadeIn(c2), FadeIn(lr1), FadeIn(lr2), FadeIn(tsc), FadeIn(sat)],
                      keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(tr_back), run_time=0.8)
            self.at(t, T[2][0])
            self.play(GrowArrow(b1), FadeIn(n1), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(tr), MoveAlongPath(sat, tr), run_time=2.2)
            self.at(t, T[4][0])
            self.play(GrowArrow(b2), FadeIn(n2), run_time=1.0)

        at_ = MathTex(r"a_t = \frac{r_1 + r_2}{2}", font_size=MT, color=HC).move_to([RX + 0.3, 1.6, 0])
        tt = MathTex(r"t = \pi\sqrt{a_t^3/\mu}", font_size=MT, color=HC).move_to([RX + 0.3, 0.1, 0])
        txt = ("The transfer ellipse has a semi-major axis equal to the mean of the two radii. The coast takes half "
               "its period, pi times the square root of a cubed over mu.")
        with self.S(txt, cite="Vallado §6.3.1, p. 323, Eq. (6-3)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(at_), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tt), run_time=1.0)

        pic = [hd, earth, c1, c2, tr, tr_back, lr1, lr2, tsc, sat, b1, b2, n1, n2]
        q = VGroup(Text("at the top:", font_size=TX, color=VC),
                   Text("faster or slower", font_size=TX, color=VC),
                   Text("than the outer circle?", font_size=TX, color=VC)).arrange(DOWN, buff=0.15)
        self.fitw(q, RW - 0.4)
        q.move_to([RX + 0.3, 0.6, 0])
        with self.S("Here is a question for you. At the top of the ellipse, are you faster or slower than the outer "
                    "circle?", tone="question") as t:
            self.swap([FadeIn(q)], keep=pic, rt=0.8)
        self.wait(PAUSE)

        kk = 0.3 / 1e3     # scene units per m/s for the speed arrows at the top
        va_a = ok(arrow2(p2, p2 + kk * VA * DOWN, VC, 7, 0.2))
        vc_a = ok(DashedLine(p2 + 0.22 * LEFT, p2 + 0.22 * LEFT + kk * VC2 * DOWN, color=OC, stroke_width=4, dash_length=0.1))
        assert (p2 + kk * VC2 * DOWN)[1] > CY0
        b2x = ok(arrow2(p2 + kk * VA * DOWN, p2 + kk * VC2 * DOWN, BC, 9, 0.2))     # burn 2 continues v (tangential)
        n2x = MathTex(r"2", font_size=MS, color=BC).next_to(b2x, LEFT, buff=0.3)
        assert n2x.get_left()[0] > CX0
        tab = VGroup(
            MathTex(rf"r_1 = {R1 / 1e3:.0f},\ r_2 = {R2 / 1e3:.0f}\ \mathrm{{km}}", font_size=MS),
            MathTex(rf"\text{{top: }} {VA / 1e3:.2f}\ \to\ {VC2 / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=VC),
        ).arrange(DOWN, buff=0.45)
        self.fitw(tab, RW - 0.2)
        tab.move_to([RX + 0.2, 1.2, 0])
        txt = ("Let's compute it, from a radius of seven thousand kilometers to three times that. At the top, you move "
               "at three point zero eight kilometers per second. The outer circle needs four point three six. So you "
               "are slower, and burn two adds the rest.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tab[0])], keep=[x for x in pic if x not in (b2, n2)], rt=0.8)
            self.at(t, T[1][0])
            self.play(GrowArrow(va_a), FadeIn(tab[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(vc_a), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(b2x), FadeIn(n2x), run_time=0.8)

        res = VGroup(
            MathTex(rf"\Delta v_1 = {VP / 1e3:.3f} - {VC1 / 1e3:.3f} = {DV1 / 1e3:.3f}", font_size=MS, color=BC),
            MathTex(rf"\Delta v_2 = {VC2 / 1e3:.3f} - {VA / 1e3:.3f} = {DV2 / 1e3:.3f}", font_size=MS, color=BC),
            MathTex(rf"\text{{total }} {DVH / 1e3:.3f}\ \mathrm{{km/s}},\ \ t \approx {TOF / 3600:.1f}\ \mathrm{{h}}", font_size=MS),
        ).arrange(DOWN, buff=0.4)
        self.fitw(res, RW - 0.2)
        res.move_to([RX + 0.2, -1.4, 0])
        assert res.get_top()[1] < tab.get_bottom()[1] - 0.2
        txt = ("Burn one adds one point seven zero kilometers per second. Burn two adds one point two eight. The "
               "coast takes about two point three hours.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(res[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(res[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(res[2]), run_time=1.0)

        d1 = Text("D1: write burn 1 in symbols", font_size=TS, color=GREY_B).move_to([RX + 0.2, 2.4, 0])
        self.fitw(d1, RW - 0.2)
        with self.S("Between two circles in one plane, the Hohmann transfer is the cheapest one with two burns. Put burn "
                    "one into symbols yourself, in derivation D one.",
                    cite="Vallado §6.3.1, p. 322; Fig. 6-4, p. 323", tone="key") as t:
            self.swap([FadeIn(d1)], keep=[x for x in pic if x not in (b2, n2)] + [va_a, vc_a, b2x, n2x, tab, res], rt=0.8)
            self.play(Indicate(tr, color=WHITE, scale_factor=1.03), run_time=1.5)

    # ==================================================================
    # 3 · Three burns can win
    # ==================================================================
    def ch_bielliptic(self):
        hd = self.heading("3 · Three burns can win")
        c = np.array([-1.5, -0.35, 0])
        r1, r2, rb = 0.6, 1.45, 2.75
        earth = earth_disc(c, 0.35)
        o1, o2 = ring(c, r1), ring(c, r2)
        t1 = polyline(conic_pts(c, r1, rb, 0, 180), BE, 6)
        t2 = polyline(conic_pts(c, r2, rb, 180, 360), BE, 6)
        pa, pb, pc = c + r1 * RIGHT, c + rb * LEFT, c + r2 * RIGHT
        sat = Dot(pa, radius=0.11, color=WHITE)
        ba = ok(arrow2(pa, pa + 0.8 * UP, BC, 8, 0.22))
        bb = ok(arrow2(pb, pb + 0.7 * DOWN, BC, 8, 0.22))
        bc = ok(arrow2(pc, pc + 0.7 * DOWN, BC, 8, 0.22))
        n = [MathTex(s, font_size=MS, color=BC) for s in "123"]
        n[0].next_to(ba, RIGHT, buff=0.15)
        n[1].next_to(bb, LEFT, buff=0.15)
        n[2].next_to(bc, RIGHT, buff=0.15)
        lab = VGroup(Text("1 · out, past the target", font_size=TS),
                     Text("2 · raise the low point", font_size=TS),
                     Text("3 · slow down onto it", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(lab, 4.8)
        lab.move_to([4.1, 0.3, 0])
        tsc = Text("sketch, not to scale", font_size=TS, color=GREY_B).move_to([4.1, -2.5, 0])
        assert t1.get_left()[0] > CX0 + 0.3 and lab.get_left()[0] > c[0] + r2 + 0.9 and n[1].get_left()[0] > CX0
        txt = ("Now a strange idea. Go out past the target, far beyond it. Raise the low point out there. Then fall "
               "back and slow down onto the target circle. This is the bi-elliptic transfer. It uses three burns.")
        with self.S(txt, cite="Vallado §6.3.1, pp. 323–324, Fig. 6-5; Algorithm 37, p. 326") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(o1), FadeIn(o2), FadeIn(sat), FadeIn(tsc)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(ba), FadeIn(n[0]), FadeIn(lab[0]), run_time=0.8)
            self.play(Create(t1), MoveAlongPath(sat, t1), run_time=1.8)
            self.at(t, T[2][0])
            self.play(GrowArrow(bb), FadeIn(n[1]), FadeIn(lab[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Create(t2), MoveAlongPath(sat, t2), run_time=1.8)
            self.play(GrowArrow(bc), FadeIn(n[2]), FadeIn(lab[2]), run_time=0.8)

        axes, ticks, xl, yl, ch, cb, P = self.plot_frame(-5.0, 1.4, -1.8, 1.6)
        lh = Text("Hohmann", font_size=TS, color=HC).move_to(P(30, hoh_scaled(30)) + 0.45 * UP)
        lb = VGroup(Text("bi-elliptic,", font_size=TS, color=BE), Text("far point at infinity", font_size=TS, color=BE)
                    ).arrange(DOWN, buff=0.1)
        self.fitw(lb, 4.6)
        lb.move_to([4.2, -1.3, 0])
        pt_c = P(R_CROSS, hoh_scaled(R_CROSS))
        pt_p = P(R_PEAK, hoh_scaled(R_PEAK))
        vc_ = dashed(P(R_CROSS, 0.47), pt_c, WHITE)
        vp_ = dashed(P(R_PEAK, 0.47), pt_p, WHITE)
        lc = MathTex(rf"{R_CROSS:.2f}", font_size=MS).move_to(P(R_CROSS, 0.47) + 0.45 * DOWN)
        lp = MathTex(rf"{R_PEAK:.2f}", font_size=MS).move_to(P(R_PEAK, 0.47) + 0.95 * DOWN)
        assert lc.get_bottom()[1] > lp.get_top()[1] - 0.6 and lp.get_bottom()[1] > CY0 and lp.get_left()[0] > lc.get_left()[0]
        assert lp.get_right()[0] < P(20, 0.47)[0] + 0.5
        comp = Text("computed", font_size=TS, color=GREY_B).move_to([4.2, 2.3, 0])
        txt = ("Let's compute the total cost of both, divided by the speed of the first circle, against the radius "
               "ratio R. The blue curve is Hohmann. The green curve is the bi-elliptic limit, with the far point at "
               "infinity. They cross at R equal to eleven point nine four. The Hohmann curve has its top at "
               "fifteen point five eight.")
        with self.S(txt, cite="Vallado §6.3.2, pp. 328–330, Eqs. (6-4), (6-6), (6-7), (6-8), Fig. 6-6") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl), FadeIn(yl), FadeIn(comp)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(ch), FadeIn(lh), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(cb), FadeIn(lb), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(vc_), FadeIn(lc), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Create(vp_), FadeIn(lp), run_time=1.0)

        plot = [hd, axes, ticks, xl, yl, ch, cb, lh, lb, vc_, vp_, lc, lp, comp]
        q = VGroup(MathTex(r"R = 10", font_size=MT, color=VC), Text("which one wins?", font_size=TX, color=VC)
                   ).arrange(DOWN, buff=0.2).move_to([4.2, 0.6, 0])
        vq = dashed(P(RQ, 0.47), P(RQ, 0.56), VC)
        with self.S("Time for a quick check. Your ratio is ten. Which transfer wins?", tone="question") as t:
            self.swap([FadeIn(q), Create(vq)], keep=plot, rt=0.8)
        self.wait(QPAUSE)

        dq_h = Dot(P(RQ, hoh_scaled(RQ)), radius=0.13, color=HC)
        dq_b = Dot(P(RQ, bi_inf(RQ)), radius=0.13, color=BE)
        ans = Text("Hohmann", font_size=TX, color=HC).move_to([4.2, -0.3, 0])
        with self.S("Below eleven point nine four, Hohmann is better. Above fifteen point five eight, the bi-elliptic "
                    "transfer can be better, but it may need a very large intermediate orbit.",
                    cite="Vallado §6.3.2, p. 330", tone="key") as t:
            self.seq(t, [([FadeIn(dq_h, scale=1.5), FadeIn(dq_b, scale=1.5), FadeIn(ans)], 1.0),
                         (Indicate(dq_h, color=WHITE, scale_factor=1.6), 1.2), (Indicate(lp, color=WHITE), 1.2)])

        ex_h = Dot(P(RX_, H20), radius=0.13, color=HC)
        ex_b = Dot(P(RX_, B20), radius=0.13, color=BE)
        tab = VGroup(MathTex(r"R = 20,\ r_b = 60\,r_1", font_size=MS),
                     MathTex(rf"\Delta v / v_{{c1}}:\ {H20:.3f} \to {B20:.3f}", font_size=MS),
                     Text("time, in periods", font_size=TS, color=GREY_B),
                     Text("of the first circle:", font_size=TS, color=GREY_B),
                     MathTex(rf"{T_H:.0f}\ \to\ {T_B:.0f}", font_size=MT, color=RED)).arrange(DOWN, buff=0.22)
        self.fitw(tab, 4.7)
        tab.move_to([4.2, 0.0, 0])
        txt = ("But it costs time. Let's compute one case, R equal to twenty, with the far point at sixty times r one. "
               "The three burns save under three percent of delta v. The trip takes about twelve times longer.")
        with self.S(txt, cite="Vallado §6.3.2, p. 330; §6.3.1, p. 323, Eq. (6-3)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tab[0]), FadeIn(ex_h), FadeIn(ex_b)],
                      keep=[hd, axes, ticks, xl, yl, ch, cb, lh, vc_, vp_, lc, lp, comp], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(tab[1]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(tab[2]), FadeIn(tab[3]), FadeIn(tab[4]), run_time=0.9)

    # ==================================================================
    # 4 · Turning the plane
    # ==================================================================
    def ch_plane(self):
        hd = self.heading("4 · Turning the plane")
        O = np.array([-5.6, -1.9, 0])
        k = 3.6
        v1t = O + k * RIGHT
        v2t = O + k * 1.2 * dirv(32)
        a1 = ok(arrow2(O, v1t, VC, 8, 0.26))
        a2 = ok(arrow2(O, v2t, VC, 8, 0.26))
        ad = ok(arrow2(v1t, v2t, BC, 8, 0.26))
        l1 = MathTex(r"\mathbf v_1", font_size=MS, color=VC).next_to(a1, DOWN, buff=0.2)
        l2 = MathTex(r"\mathbf v_2", font_size=MS, color=VC).move_to(O + 2.2 * dirv(32) + 0.45 * dirv(122))
        ld = MathTex(r"\Delta\mathbf v", font_size=MS, color=BC).next_to(ad.get_center(), RIGHT, buff=0.3)
        arc = angle_arc(O, 1.1, 0, 32, WHITE)
        la = MathTex(r"\Delta\theta", font_size=MS).move_to(O + 1.6 * dirv(14))
        lc = MathTex(r"\Delta v = \sqrt{v_1^2 + v_2^2 - 2 v_1 v_2 \cos\Delta\theta}", font_size=MS).move_to([3.3, 1.4, 0])
        self.fitw(lc, 6.3)
        assert v2t[1] < CY1 and ld.get_right()[0] < lc.get_left()[0] + 3.0
        txt = ("A burn changes the velocity vector, not only its size. Draw the old velocity and the new one, with "
               "the angle between them. The burn closes the triangle. The law of cosines gives its size.")
        with self.S(txt, cite="Vallado §6.3, p. 321, Eq. (6-2); §6.5.1, p. 352, Eq. (6-31)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), GrowArrow(a1), FadeIn(l1)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(a2), FadeIn(l2), Create(arc), FadeIn(la), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(ad), FadeIn(ld), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Write(lc), run_time=1.6)

        # same speed: isosceles
        w1 = O + k * dirv(0)
        w2 = O + k * dirv(32)
        b1, b2 = ok(arrow2(O, w1, VC, 8, 0.26)), ok(arrow2(O, w2, VC, 8, 0.26))
        bd = ok(arrow2(w1, w2, BC, 8, 0.26))
        m1 = MathTex(r"v", font_size=MS, color=VC).next_to(b1, DOWN, buff=0.2)
        m2 = MathTex(r"v", font_size=MS, color=VC).move_to(O + 1.9 * dirv(32) + 0.4 * dirv(122))
        arc2 = angle_arc(O, 1.1, 0, 32, WHITE)
        li = MathTex(r"\Delta i", font_size=MS).move_to(O + 1.55 * dirv(14))
        pc = MathTex(r"\Delta v = 2v\sin\frac{\Delta i}{2}", font_size=MT, color=BC).move_to([3.3, 1.4, 0])
        circ = Text("circular orbit, same speed", font_size=TS, color=GREY_B).move_to([3.3, 0.3, 0])
        one = MathTex(rf"7.7\ \mathrm{{km/s}},\ 1^\circ:\ \approx {DV_1DEG:.0f}\ \mathrm{{m/s}}", font_size=MS).move_to([3.3, -0.9, 0])
        self.fitw(one, 6.3)
        txt = ("Keep the speed, and only turn the plane. The triangle has two equal sides. The cost is two v, times "
               "the sine of half the angle. At seven point seven kilometers per second, one degree already costs "
               "about one hundred thirty four meters per second.")
        with self.S(txt, cite="Vallado §6.4.2, p. 343, Eq. (6-19)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(b1), GrowArrow(b2), FadeIn(m1), FadeIn(m2), FadeIn(arc2), FadeIn(li)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(bd), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(pc), FadeIn(circ), run_time=1.4)
            self.at(t, T[3][0])
            self.play(FadeIn(one), run_time=1.0)

        tri = [hd, b1, b2, m1, m2, bd, arc2, li, pc, circ]
        q60 = MathTex(r"\Delta i = 60^\circ:\ \ \Delta v = \ ?", font_size=MT, color=VC).move_to([3.3, -0.9, 0])
        with self.S("Time for a quick check. You turn a circular orbit by sixty degrees. How big is the burn?",
                    tone="question") as t:
            self.swap([FadeIn(q60)], keep=tri, rt=0.8)
        self.wait(QPAUSE)
        w3 = O + k * dirv(60)
        b3 = ok(arrow2(O, w3, VC, 8, 0.26))
        bd3 = ok(arrow2(w1, w3, BC, 8, 0.26))
        arc3 = angle_arc(O, 1.1, 0, 60, WHITE)
        l60 = MathTex(r"60^\circ", font_size=MS).move_to(O + 1.6 * dirv(30))
        a60 = MathTex(r"\Delta v = v", font_size=MT, color=BC).move_to([3.3, -0.9, 0])
        assert abs(2 * np.sin(30 * D2R) - 1) < 1e-12 and w3[1] < CY1
        with self.S("The triangle is equilateral. The burn equals the whole orbital speed. Plane changes are expensive.",
                    cite="Vallado §6.4.2, p. 343", tone="key") as t:
            self.seq(t, [([FadeOut(b2), FadeOut(bd), FadeOut(arc2), FadeOut(li), FadeOut(m2), FadeOut(q60),
                           GrowArrow(b3), Create(arc3), FadeIn(l60)], 1.2),
                         ([GrowArrow(bd3), FadeIn(a60)], 1.0), (Indicate(bd3, color=WHITE, scale_factor=1.1), 1.4)])

        # where: the Hohmann example circles, 10 deg on each
        kk = 2.6 / 1.5e3
        y0 = -1.7
        xs = (-5.0, -2.2)
        bars = VGroup()
        for x, val, col in ((xs[0], PC_IN, BC), (xs[1], PC_OUT, BC)):
            r = Rectangle(width=1.1, height=val * kk, color=col, fill_color=col, fill_opacity=0.6, stroke_width=4)
            r.move_to([x, y0 + val * kk / 2, 0])
            bars.add(ok(r))
        bl = VGroup(MathTex(rf"{PC_IN / 1e3:.2f}", font_size=MS).next_to(bars[0], UP, buff=0.15),
                    MathTex(rf"{PC_OUT / 1e3:.2f}", font_size=MS).next_to(bars[1], UP, buff=0.15))
        bx = VGroup(VGroup(Text("7000 km", font_size=TS), MathTex(rf"{VC1 / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=VC)
                           ).arrange(DOWN, buff=0.1).move_to([xs[0], y0 - 0.7, 0]),
                    VGroup(Text("21000 km", font_size=TS), MathTex(rf"{VC2 / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=VC)
                           ).arrange(DOWN, buff=0.1).move_to([xs[1], y0 - 0.7, 0]))
        hdr = MathTex(r"10^\circ\ \text{on a circle, km/s}", font_size=MS, color=BC).move_to([-3.6, 1.55, 0])
        self.fitw(hdr, 5.8)
        assert bx[0].get_right()[0] < bx[1].get_left()[0] - 0.1 and bx[0].get_bottom()[1] > CY0
        assert bl[0].get_top()[1] < hdr.get_bottom()[1] - 0.1
        q = Text("where is it cheapest?", font_size=TX, color=VC).move_to([3.4, 0.3, 0])
        with self.S("Before I show it. Where in the orbit is a plane change cheapest?", tone="question") as t:
            self.swap([FadeIn(q), FadeIn(hdr), FadeIn(bx)], keep=[hd], rt=0.8)
        self.wait(PAUSE)

        # nodes: two orbit planes seen edge-on to the line of nodes (sketch)
        cn = np.array([3.4, -0.4, 0])
        e_eq = ok(Ellipse(width=5.2, height=1.4, color=OC, stroke_width=5).move_to(cn))
        nodes = VGroup(Dot(cn + 2.6 * LEFT, radius=0.13, color=WHITE), Dot(cn + 2.6 * RIGHT, radius=0.13, color=WHITE))
        # the tilted orbit seen at an angle: it meets the equator orbit only at the two ends (sketch)
        tilt = 20 * D2R
        pts_in = [cn + np.array([2.6 * np.cos(u), 0.7 * np.sin(u) * np.cos(tilt) + 1.6 * np.sin(u) * np.sin(tilt), 0])
                  for u in np.linspace(0, 2 * np.pi, 121)]
        e_in = polyline(pts_in, HC, 5)
        ln = Text("nodes: only shared points", font_size=TS).move_to([3.4, 1.9, 0])
        self.fitw(ln, RW - 0.4)
        skn = Text("sketch · grey: equator plane", font_size=TS, color=GREY_B).move_to([3.4, -2.3, 0])
        txt = ("Where you are slow. The smaller the speed, the smaller the cost. And a pure inclination change must "
               "happen at a node, where the orbit crosses the equator. Only there do the old and the new orbit share "
               "a point.")
        with self.S(txt, cite="Vallado §6.4.2, pp. 342–343, Fig. 6-10") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bars[0]), FadeIn(bl[0])], keep=[hd, hdr, bx], rt=0.9)
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(bl[1]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Create(e_eq), Create(e_in), run_time=1.4)
            self.play(FadeIn(nodes, scale=1.5), FadeIn(ln), FadeIn(skn), run_time=1.0)

        # combined at the top of the example transfer
        O2 = np.array([-5.8, -2.0, 0])
        kc = 1.05 / 1e3
        ta = O2 + kc * VA * RIGHT
        tc = O2 + kc * VC2 * dirv(DI * 4)                  # angle drawn 4x for legibility
        ca = ok(arrow2(O2, ta, VC, 8, 0.24))
        cc = ok(arrow2(O2, tc, OC, 8, 0.24))
        cd = ok(arrow2(ta, tc, BC, 8, 0.24))
        lca = MathTex(rf"{VA / 1e3:.2f}", font_size=MS, color=VC).next_to(ca, DOWN, buff=0.2)
        lcc = MathTex(rf"{VC2 / 1e3:.2f}", font_size=MS, color=OC).move_to(O2 + 0.5 * kc * VC2 * dirv(DI * 4) + 0.45 * dirv(DI * 4 + 90))
        lan = MathTex(r"10^\circ", font_size=MS).move_to(O2 + 1.6 * dirv(DI * 2) + 0.1 * RIGHT)
        arcc = angle_arc(O2, 1.0, 0, DI * 4, WHITE)
        exa = Text("angle drawn larger", font_size=TS, color=GREY_B).move_to([-3.6, 1.5, 0])
        tabc = VGroup(Text("at the top, 10° plane change:", font_size=TS),
                      MathTex(rf"\text{{separate: }} {DV2 / 1e3:.2f} + {PC_OUT / 1e3:.2f} = {SEP / 1e3:.2f}", font_size=MS),
                      MathTex(rf"\text{{combined: }} {COMB / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=BC)
                      ).arrange(DOWN, buff=0.4)
        self.fitw(tabc, RW - 0.2)
        tabc.move_to([RX + 0.1, 0.2, 0])
        assert tc[1] < exa.get_bottom()[1] - 0.1 and lcc.get_top()[1] < exa.get_bottom()[1]
        txt = ("Better still, combine it with a speed change. Take our transfer, with a ten degree plane change at "
               "the top. Separate burns cost two point zero four kilometers per second. One combined burn costs one "
               "point four three.")
        with self.S(txt, cite="Vallado §6.5, p. 350; §6.5.1, p. 352, Eq. (6-31)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(ca), FadeIn(lca), FadeIn(exa)], keep=[hd], rt=0.9)
            self.at(t, T[1][0])
            self.play(GrowArrow(cc), FadeIn(lcc), Create(arcc), FadeIn(lan), FadeIn(tabc[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(tabc[1]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(GrowArrow(cd), FadeIn(tabc[2]), run_time=1.0)

        with self.S("Turn the plane where you are slow, and do it in the same burn as a speed change.",
                    cite="Vallado §6.4.2, p. 343; §6.5, p. 350", tone="key") as t:
            self.seq(t, [(Indicate(cd, color=WHITE, scale_factor=1.1), 1.3), (Indicate(tabc[2], color=BC), 1.3)])

    # ==================================================================
    # 5 · Burns as vectors, and the budget
    # ==================================================================
    def ch_vectors(self):
        hd = self.heading("5 · Burns as vectors, and the budget")
        k = 2.8 / R2
        F = np.array([-1.6, -1.0, 0])
        rp, ra = R1 * k, R2 * k
        ell = polyline(conic_pts(F, rp, ra, 0, 360, 181), HC, 6)
        earth = earth_disc(F, 0.55)            # Earth drawn smaller here (sketch)
        kv = 0.25 / 1e3
        pp = F + rp * RIGHT
        vp = ok(arrow2(pp, pp + kv * VC1 * UP, VC, 7, 0.22))
        bp = ok(arrow2(pp + kv * VC1 * UP, pp + kv * VP * UP, BC, 8, 0.22))
        lvp = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(vp, RIGHT, buff=0.2)
        lbp = MathTex(r"\Delta\mathbf v\parallel\mathbf v", font_size=MS, color=BC).next_to(bp, RIGHT, buff=0.2)
        txt_r = VGroup(Text("a burn is a vector", font_size=TX), Text("in the inertial frame", font_size=TX)
                       ).arrange(DOWN, buff=0.15).move_to([4.3, 1.9, 0])
        assert ell.get_left()[0] > CX0 and (pp + kv * VP * UP)[1] < CY1 and lbp.get_right()[0] < txt_r.get_left()[0] + 2.5
        txt = ("A size alone cannot fire an engine. Using the motor needs a direction too. Here, each burn is a vector "
               "in the inertial frame. The first burn of our transfer points along the velocity.")
        with self.S(txt, cite="Vallado §6.3, p. 320, Eq. (6-1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), Create(ell)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(txt_r), run_time=0.9)
            self.at(t, T[3][0])
            self.play(GrowArrow(vp), FadeIn(lvp), run_time=0.9)
            self.play(GrowArrow(bp), FadeIn(lbp), run_time=0.9)

        # circularize at true anomaly 70 deg
        Pn = F + R_NU * k * dirv(NU)
        sat = Dot(Pn, radius=0.12, color=WHITE)
        ra_ = ok(arrow2(F, Pn, WHITE, 5, 0.2))
        lr = MathTex(r"\mathbf r", font_size=MS).move_to(F + 0.78 * R_NU * k * dirv(NU) + 0.3 * dirv(NU + 90))
        assert np.linalg.norm(lr.get_center() - F) > 0.55 + 0.25
        # the velocities at the dot, drawn from a copy of the point above the orbit (clear of the ellipse)
        O2 = np.array([0.7, 0.55, 0])
        kv2 = 0.33 / 1e3
        link = dashed(Pn, O2, GREY_B)
        rdir = dashed(O2, O2 + 0.9 * _ur, WHITE)
        vn = ok(arrow2(O2, O2 + kv2 * V_NU, VC, 7, 0.22))
        vt = ok(arrow2(O2, O2 + kv2 * VT_NU, GREEN, 7, 0.22))
        dvn = ok(arrow2(O2 + kv2 * V_NU, O2 + kv2 * VT_NU, BC, 7, 0.2))
        rang = ok(VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(
            [O2 + 0.3 * _ur, O2 + 0.3 * _ur + 0.3 * _ut, O2 + 0.3 * _ut]))
        lvn = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(O2 + kv2 * V_NU, UP, buff=0.12)
        lvt = MathTex(r"\mathbf v_{target}", font_size=MS, color=GREEN).next_to(O2 + kv2 * VT_NU, LEFT, buff=0.15)
        lrd = MathTex(r"\parallel\mathbf r", font_size=MS).next_to(O2 + 0.9 * _ur, LEFT, buff=0.12)
        _top = F[1] + np.sqrt(rp * ra)                        # top of the ellipse
        assert lvt.get_left()[0] > CX0 and lvn.get_top()[1] < CY1 and lvt.get_bottom()[1] > _top + 0.2
        assert (O2 + kv2 * VT_NU)[1] > _top + 0.3
        rules = VGroup(Text("target velocity:", font_size=TX, color=GREEN),
                       MathTex(r"\text{size } \sqrt{\mu/r}", font_size=MS),
                       Text("in the plane, at right", font_size=TS),
                       Text("angles to r, same sense", font_size=TS),
                       MathTex(r"\Delta\mathbf v = \mathbf v_{target} - \mathbf v", font_size=MS, color=BC)
                       ).arrange(DOWN, buff=0.22)
        self.fitw(rules, 5.0)
        rules.move_to([3.95, -0.15, 0])
        for m in (lvn, lvt, lr, lrd):
            assert m.get_right()[0] < rules.get_left()[0] - 0.05 and m.get_top()[1] < CY1
        txt = ("Now circularize at any point of an ellipse. First decide the target velocity. Its size is the "
               "circular speed at that radius. It lies in the plane, at right angles to r, in the same sense of "
               "motion. The burn is the target minus the current velocity.")
        with self.S(txt, cite="Vallado §6.3, pp. 320–321, Eq. (6-2); lesson m08 L1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sat), GrowArrow(ra_), FadeIn(lr), Create(link), GrowArrow(vn), FadeIn(lvn)],
                      keep=[hd, earth, ell], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rules[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(rules[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Create(rdir), FadeIn(lrd), GrowArrow(vt), FadeIn(lvt), Create(rang), FadeIn(rules[2]),
                      FadeIn(rules[3]), run_time=1.2)
            self.at(t, T[4][0])
            self.play(GrowArrow(dvn), FadeIn(rules[4]), run_time=1.0)

        pic = [hd, earth, ell, sat, ra_, lr, link, rdir, lrd, vn, vt, dvn, rang, lvn, lvt, rules]
        txt = ("This burn is not along the velocity. It also removes the motion along r. So work with "
               "vectors, not with speeds.")
        with self.S(txt, cite="Vallado §6.3, p. 321, Eq. (6-2)", tone="plain") as t:
            self.seq(t, [(Indicate(dvn, color=WHITE, scale_factor=1.2), 1.4), (Indicate(ra_, color=WHITE, scale_factor=1.05), 1.4)])
        nb = Text("which cross product?", font_size=TX, color=VC).move_to([3.95, 2.35, 0])
        self.fitw(nb, 5.0)
        with self.S("Here is a question for you. Which cross product gives that direction? Work it out in the "
                    "notebook. The lesson check applies your burn, and integrates the orbit.", tone="question") as t:
            self.swap([FadeIn(nb)], keep=pic, rt=0.8)
            self.play(Indicate(vt, color=WHITE, scale_factor=1.1), run_time=1.5)

        # the budget
        kb = 1.25 / 1e3
        x0, yb = -5.2, -2.2
        segs = [(DV1, BC, r"\Delta v_1"), (DV2, BC, r"\Delta v_2")]
        stack = VGroup()
        y = yb
        for val, col, nm in segs:
            r = ok(Rectangle(width=1.4, height=val * kb, color=col, fill_color=col, fill_opacity=0.55, stroke_width=4))
            r.move_to([x0, y + val * kb / 2, 0])
            stack.add(VGroup(r, MathTex(nm, font_size=MS, color=col).next_to(r, RIGHT, buff=0.25)))
            y += val * kb
        mr = ok(DashedVMobject(Rectangle(width=1.4, height=0.6, color=WHITE, stroke_width=4), num_dashes=20))
        mr.move_to([x0, y + 0.3, 0])
        ml = Text("+ margin", font_size=TS).next_to(mr, RIGHT, buff=0.25)
        top_y = y + 0.6
        assert top_y < CY1 - 0.1
        bud = VGroup(Text("each manoeuvre:", font_size=TS), Text("nominal + margin", font_size=TS, color=GREY_B),
                     Text("margin from lesson 5", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.25)
        self.fitw(bud, 5.6)
        bud.move_to([2.9, 1.4, 0])
        txt = ("Last, the budget. A mission can be designed with a fuel budget for its task, and to keep its orbit for "
               "the design lifetime. In this course, each maneuver gets a nominal value and a margin. Lesson five gives "
               "you a Monte Carlo for that margin.")
        with self.S(txt, cite="Vallado §11.2, p. 851; lesson m08 L1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(stack[0])], keep=[hd], rt=1.0)
            self.play(FadeIn(stack[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(bud[0]), FadeIn(bud[1]), Create(mr), FadeIn(ml), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(bud[2]), run_time=0.8)

        mult = MathTex(rf"{RAT1:.3f}", r"\times", rf"{RAT2:.3f}", r"\approx", rf"{RATT:.3f}", font_size=MT)
        mult[0].set_color(BC)
        mult[2].set_color(BC)
        mult[4].set_color(PC)
        cap1 = Text("mass ratios", font_size=TS, color=GREY_B)
        cap2 = Text("ratio of the total", font_size=TS, color=PC)
        grp = VGroup(cap1, mult, cap2).arrange(DOWN, buff=0.35)
        self.fitw(grp, 5.6)
        grp.move_to([2.9, -1.4, 0])
        assert grp.get_top()[1] < bud.get_bottom()[1] - 0.15
        txt = ("Because of the log, add the delta v first, and convert to mass once. Let's check it on our transfer. "
               "The mass ratios of the two burns multiply to the ratio of the total.")
        with self.S(txt, cite="Vallado §6.7.1, p. 373", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(VGroup(stack, mr), color=WHITE, scale_factor=1.04), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(cap1), FadeIn(mult), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cap2), run_time=1.0)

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
        # 1: the propellant curve
        c = mid(0)
        o = c + np.array([-1.4, -0.55, 0])
        g = VGroup(ok(Line(o, o + 2.9 * RIGHT, color=OC, stroke_width=4)), ok(Line(o, o + 1.8 * UP, color=OC, stroke_width=4)),
                   polyline([o + np.array([2.8 * d / 4.1e3, 1.7 * (m_start(d) - MDRY) / (m_start(4.1e3) - MDRY), 0])
                             for d in np.linspace(0, 4.1e3, 60)], PC, 6))
        out.append(VGroup(g, cap(0, MathTex(r"\Delta v = I_{sp}g_0\ln\frac{m_0}{m_f}", font_size=MS))))
        # 2: Hohmann
        c = mid(1)
        kk = 1.05 / R2
        g = VGroup(earth_disc(c, 6378137.0 * kk), ring(c, R1 * kk), ring(c, R2 * kk),
                   polyline(conic_pts(c, R1 * kk, R2 * kk, 0, 180), HC, 6))
        out.append(VGroup(g, cap(1, Text("Hohmann: 2 burns", font_size=TS))))
        # 3: the two curves
        c = mid(2)
        o = c + np.array([-1.5, -0.9, 0])

        def Q(R, v):
            return o + np.array([3.0 * (R - 5) / 35, 1.8 * (v - 0.47) / 0.09, 0])
        Rs = np.linspace(5, 40, 120)
        g = VGroup(ok(Line(o, o + 3.1 * RIGHT, color=OC, stroke_width=4)), ok(Line(o, o + 1.9 * UP, color=OC, stroke_width=4)),
                   polyline([Q(R, hoh_scaled(R)) for R in Rs], HC, 6),
                   polyline([Q(R, bi_inf(R)) for R in Rs if bi_inf(R) <= 0.56], BE, 6))
        out.append(VGroup(g, cap(2, MathTex(r"R > 15.58", font_size=MS))))
        # 4: velocity triangle
        c = mid(3)
        o = c + np.array([-1.3, -0.8, 0])
        g = VGroup(ok(arrow2(o, o + 1.4 * RIGHT, VC, 6, 0.18)), ok(arrow2(o, o + 2.4 * dirv(32), OC, 6, 0.18)),
                   ok(arrow2(o + 1.4 * RIGHT, o + 2.4 * dirv(32), BC, 6, 0.18)))
        out.append(VGroup(g, cap(3, Text("turn where slow", font_size=TS))))
        # 5: budget stack
        c = mid(4)
        g = VGroup(*[ok(Rectangle(width=1.0, height=h, color=BC, fill_color=BC, fill_opacity=0.55, stroke_width=4))
                     for h in (0.75, 0.55)]).arrange(UP, buff=0)
        g.add(ok(DashedVMobject(Rectangle(width=1.0, height=0.35, color=WHITE, stroke_width=4), num_dashes=14)))
        g[2].next_to(g[1], UP, buff=0)
        g.move_to(c)
        out.append(VGroup(g, cap(4, Text("add Δv, then one log", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        txt = ("Here are the five ideas again, one picture each. A short burn is an instant kick, and its cost in mass is "
               "a log. The Hohmann transfer is the cheapest with two burns between circles. Past fifteen point five "
               "eight, three burns can win, but they take much longer. Turn the plane where you are slow, together with a "
               "speed change. And add delta v first, then convert once.")
        with self.S(txt, cite="Vallado §6.7.1, p. 373; §6.3.1, p. 322; §6.3.2, p. 330; §6.4.2, p. 343; §6.5, p. 350",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(hd)], rt=1.0)
            for k in range(5):
                self.at(t, max(0.0, T[k + 1][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("eight functions  ·  gnclab check m08.L1", font_size=TX, color=GREY_B),
                     Text("then derivation D1 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the eight functions, and run the lesson check. Then derive "
                    "D one on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
