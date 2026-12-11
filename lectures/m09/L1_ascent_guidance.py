"""m09.L1 - Ascent guidance: gravity turn and linear tangent steering (animated lecture).

Built on the approved M01 lectures and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code:

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration
  uses (asserted below): the thrust acceleration of the notebook's example vehicle, the
  gravity-turn fan, the turn rates, the targeted example ascent and the V^2/r comparison;
- all pictures are flat 2-D sketches; sketches that are not to scale say so.

Examiner rule (gnclab/content/m09.py, lesson m09 L1): the lecture does not show or say the
round-planet turn rate (derivation D1; only the lesson's check "at circular speed and level
flight the path does not turn") and does not show the costate solution or tan(theta) in
costate symbols (derivation D2; only the three facts and the resulting law
tan(theta) = tan(theta0) - c t, as in the lesson). The sliding-point picture of the law uses
no costate names. It gives no drill numbers. The targeting example uses a target that differs
from the notebook's (20 km, 1700 m/s instead of 18 km, 1680 m/s), shows no Newton iteration
history and no linear-pitch comparison (notebook exercise), and is solved here with
scipy.optimize.root, not with the course's Newton method, so this file holds no reference
solution of the graded lts_target.

Course conventions (lesson m09 L1): flat planet, uniform gravity g > 0 pointing down, point
mass, no drag, no lift; state [x, h, v_x, v_h]; thrust pitch theta and flight-path angle
gamma measured from the local horizontal; a(t) = F/m(t), mdot = F/(Isp g0), g0 = 9.80665.
Every cited narration block is listed in L1_ascent_guidance.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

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
TC = "#58c4dd"                    # thrust (the course's BLUE accent)
VC = YELLOW                       # velocity, highlights
GC = RED                          # gravity, misses
OC = GREEN                        # optimal steering, solved trajectory, the round-planet term
HZ = GREY_B                       # local horizontal, axes, notes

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
G0 = 9.80665                      # m/s^2, only converts Isp (lesson; Vallado §6.7, p. 373)
F_T, M0, ISP = 15600.0, 4900.0, 311.0      # the notebook's example vehicle (lesson "Do it")
G = 1.62                          # m/s^2, lunar gravity of the lesson
MDOT = F_T / (ISP * G0)


def acc(t):
    return F_T / (M0 - MDOT * t)


A0, A400 = acc(0.0), acc(400.0)
assert f"{A0:.1f}" == "3.2" and 5.4 < A400 < 5.55                     # "three point two", "near five and a half"
assert f"{MDOT:.2f}" == "5.11"

# lunar constants (Vallado Table D-3, p. 1041)
MU_MOON = 4902.799e9              # m^3/s^2
R_MOON = 1738.0e3                 # m
G_SURF = MU_MOON / R_MOON ** 2
assert f"{G_SURF:.2f}" == "1.62"                                         # the lesson's g


# chapter 2: gravity turn (thrust along the velocity; Han et al. Eqs. 1a-1d with +a for ascent)
def gt_rhs(t, y):
    V, gam = y[0], y[1]
    return [acc(t) - G * np.sin(gam), -G * np.cos(gam) / V, V * np.cos(gam), V * np.sin(gam)]


GDOT30 = -G * np.cos(85 * D2R) / 30.0 / D2R          # deg/s at 30 m/s, gamma = 85 deg
GDOT1000 = -G * np.cos(85 * D2R) / 1000.0 / D2R
assert f"{-GDOT30:.2f}" == "0.27" and 0.24 < -GDOT30 < 0.3              # "about a quarter degree per second"
assert abs(GDOT30 / GDOT1000 - 1000 / 30) < 1e-9 and GDOT30 / GDOT1000 > 30   # "more than thirty times slower"

FAN_G0 = (84.0, 86.0, 88.0)
FAN_T = 420.0                     # s: seven minutes
FAN = []
for _g0 in FAN_G0:
    _s = solve_ivp(gt_rhs, (0, FAN_T), [30.0, _g0 * D2R, 0.0, 0.0], rtol=1e-10, atol=1e-8, dense_output=True)
    assert _s.success
    _tt = np.linspace(0, FAN_T, 421)
    FAN.append((_g0, _tt, _s.sol(_tt)))
FAN_END = [np.degrees(y[1, -1]) for _, _, y in FAN]
assert [round(v) for v in FAN_END] == [12, 29, 55]                        # "twelve, twenty nine and fifty five"
assert FAN_END[2] - FAN_END[0] > 40                                         # four degrees become tens of degrees
FAN_XMAX = max(y[2].max() for _, _, y in FAN)
FAN_HMAX = max(y[3].max() for _, _, y in FAN)
assert 200e3 < FAN_XMAX < 230e3 and 180e3 < FAN_HMAX < 200e3

# chapter 3-4: the targeted example (flat Moon, our vehicle), target 20 km, 1700 m/s, v_h = 0
HF, VXF = 20000.0, 1700.0


def lts_rhs(k0, c):
    def f(t, y):
        th = np.arctan(k0 - c * t)
        return [y[2], y[3], acc(t) * np.cos(th), acc(t) * np.sin(th) - G]
    return f


def fly(p, n=301):
    k0, c, tf = p
    s = solve_ivp(lts_rhs(k0, c), (0, tf), [0, 0, 0, 0], rtol=1e-11, atol=1e-9, dense_output=True)
    assert s.success
    tt = np.linspace(0, tf, n)
    return tt, s.sol(tt)


def misses(p):
    y = fly(p, 2)[1][:, -1]
    return np.array([y[1] - HF, y[2] - VXF, y[3]])


P_GUESS = np.array([np.tan(45 * D2R), 1e-3, VXF / A0])   # lesson: 45 deg, small c, t_f ~ v_xf / a(0)
_sol = root(lambda p: misses(p) / np.array([1e3, 1e2, 1e2]), P_GUESS, method="hybr", options={"xtol": 1e-13})
assert _sol.success
P_OPT = _sol.x
M_GUESS = misses(P_GUESS)
M_OPT = misses(P_OPT)
assert np.all(np.abs(M_OPT) < np.array([1e-3, 1e-4, 1e-4]))                # all three misses vanish
TH0 = np.degrees(np.arctan(P_OPT[0]))
THF = np.degrees(np.arctan(P_OPT[0] - P_OPT[1] * P_OPT[2]))
TF = P_OPT[2]
assert round(TH0) == 39 and round(THF) == 7 and 435 < TF < 445            # "thirty nine", "about seven", "about 440 s"
assert f"{P_GUESS[2] / 60:.0f}" == "9"                                     # first guess: "about nine minutes"
assert 100e3 < M_GUESS[0] < 110e3 and M_GUESS[2] > 500                      # "a hundred kilometers too high", climbing fast
assert f"{M_GUESS[0] / 1e3:.0f}" == "104" and f"{M_GUESS[1]:.0f}" == "339" and f"{M_GUESS[2]:.0f}" == "534"
T_OPT, Y_OPT = fly(P_OPT)
T_GS, Y_GS = fly(P_GUESS)
assert abs(Y_OPT[1, -1] - HF) < 1e-3 and Y_OPT[1].max() <= HF + 1.0         # climbs to 20 km and levels off
TAN_T = P_OPT[0] - P_OPT[1] * T_OPT
TH_T = np.degrees(np.arctan(TAN_T))
_chord = TH0 + (THF - TH0) * T_OPT / TF
BEND = np.max(TH_T - _chord)
assert 2.0 < BEND < 2.2 and np.min(TH_T - _chord) > -1e-9                  # bends, up to two degrees off the chord

# chapter 5: V^2/r on the Moon (Chapman 1958, Eq. 6: g - u^2/r; Vallado Table D-3)
V17 = 1700.0
CENT17 = V17 ** 2 / R_MOON
V_CIRC = np.sqrt(MU_MOON / R_MOON)
assert f"{CENT17:.2f}" == "1.66" and f"{G_SURF:.2f}" == "1.62"
assert 1675 < V_CIRC < 1685 and V17 > V_CIRC                               # 1.7 km/s is past circular speed

# recap of M08 L5: a CW drift (Vallado §6.8, Eq. at p. 393) and a Monte Carlo cloud (computed)
N_CW = 2 * np.pi / 5554.0         # rad/s, a 400 km-like chief (period about 92.6 min), sketch only


def cw_rhs(t, y):
    x, yy, xd, yd = y
    return [xd, yd, 3 * N_CW ** 2 * x + 2 * N_CW * yd, -2 * N_CW * xd]


_cw = solve_ivp(cw_rhs, (0, 2 * 2 * np.pi / N_CW), [-200.0, 0.0, 0.0, 0.0], rtol=1e-10, atol=1e-8,
                dense_output=True)
CW_PTS = _cw.sol(np.linspace(0, 2 * 2 * np.pi / N_CW, 241))
assert CW_PTS[1, -1] > 5000 and abs(CW_PTS[0]).max() < 1500                 # drifts ahead (lower deputy), bounded radially
MC = np.random.default_rng(9).multivariate_normal([0, 0], [[1.0, 0.55], [0.55, 0.6]], size=300)


# ----------------------------------------------------------------------------
# drawing helpers (as in M04 L1)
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


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


def ground(x0, x1, y):
    g = VGroup(ok(Line([x0, y, 0], [x1, y, 0], color=HZ, stroke_width=5)))
    for xx in np.arange(x0 + 0.15, x1, 0.45):
        g.add(ok(Line([xx, y, 0], [xx - 0.2, y - 0.2, 0], color=HZ, stroke_width=4)))
    return g


class Plot:
    """A plot frame: data box (xmin..xmax, ymin..ymax) mapped to a scene box."""

    def __init__(self, sx0, sx1, sy0, sy1, xmax, ymax, xmin=0.0, ymin=0.0):
        self.sx0, self.sx1, self.sy0, self.sy1 = sx0, sx1, sy0, sy1
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax

    def P(self, x, y):
        return np.array([self.sx0 + (self.sx1 - self.sx0) * (x - self.xmin) / (self.xmax - self.xmin),
                         self.sy0 + (self.sy1 - self.sy0) * (y - self.ymin) / (self.ymax - self.ymin), 0.0])

    def axes(self, xlab=None, ylab=None):
        ax = VGroup(ok(arrow2([self.sx0, self.sy0, 0], [self.sx1 + 0.35, self.sy0, 0], HZ, 5, 0.2)),
                    ok(arrow2([self.sx0, self.sy0, 0], [self.sx0, self.sy1 + 0.35, 0], HZ, 5, 0.2)))
        labs = VGroup()
        if xlab is not None:
            labs.add(xlab.next_to([self.sx1, self.sy0, 0], DOWN, buff=0.2).align_to([self.sx1 + 0.35, 0, 0], RIGHT))
        if ylab is not None:
            labs.add(ylab.next_to([self.sx0, self.sy1 + 0.35, 0], RIGHT, buff=0.2))
        return ax, labs

    def curve(self, xs, ys, color, sw=6):
        return polyline([self.P(x, y) for x, y in zip(xs, ys)], color, sw)


class Lecture(LectureScene):
    lecture_id = "m09.L1"
    title = "Ascent guidance: gravity turn and linear tangent steering"

    # -- checks (as in M04 L1) -------------------------------------------------------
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

    # -- timing helpers (as in M04 L1) -----------------------------------------------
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
        self.ch_model()
        self.ch_turn()
        self.ch_vacuum()
        self.ch_target()
        self.ch_limits()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def fan_plot(self, sx0=-5.6, sx1=-0.6, sy0=-2.3, sy1=1.9):
        pl = Plot(sx0, sx1, sy0, sy1, 230e3, 200e3)
        ax, labs = pl.axes(Text("downrange", font_size=TS, color=HZ), Text("altitude", font_size=TS, color=HZ))
        cols = [GC, VC, OC]
        curves = VGroup(*[pl.curve(y[2], y[3], col, 6) for (_, _, y), col in zip(FAN, cols)])
        return pl, ax, labs, curves, cols

    def lts_plot(self, sx0, sx1, sy0, sy1):
        xmax = max(Y_OPT[0].max(), 1.0) * 1.05
        pl = Plot(sx0, sx1, sy0, sy1, xmax, 1.3 * HF)
        return pl

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        card.remove(card[1])
        head = VGroup(Text("Ascent guidance: gravity turn", font_size=48, weight="BOLD", color=WHITE),
                      Text("and linear tangent steering", font_size=48, weight="BOLD", color=WHITE)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        sub = Text("Module 9 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(head, sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # the Shuttle ascent as a sketch: a table through the air, PEG above about 43 km
        gy = -2.45
        gnd = ground(-6.3, 6.3, gy)
        pts = [np.array([-5.6 + 11.0 * s, gy + 4.3 * np.sin(np.pi / 2 * s) ** 0.8, 0]) for s in np.linspace(0, 1, 121)]
        k43 = 26
        low = polyline(pts[: k43 + 1], HZ, 7)
        high = polyline(pts[k43:], VC, 8)
        mark = Dot(pts[k43], radius=0.12, color=WHITE)
        lab43 = VGroup(Text("boosters off", font_size=TS, color=WHITE),
                       MathTex(r"\approx 43\ \mathrm{km}", font_size=MS)).arrange(DOWN, buff=0.12)
        lab43.next_to(pts[k43], RIGHT, buff=0.35).shift(0.8 * DOWN)
        tab = VGroup(Text("stored", font_size=TS, color=HZ), Text("pitch table", font_size=TS, color=HZ)
                     ).arrange(DOWN, buff=0.1).move_to([-5.2, 0.05, 0])
        peg = Text("PEG: closed loop", font_size=TX, color=VC).move_to([2.2, 2.35, 0])
        ticks = VGroup(*[Dot(pts[k], radius=0.07, color=VC) for k in range(k43 + 8, 121, 8)])
        rerun = MathTex(r"\text{re-run every } 1.94\ \mathrm{s}", font_size=MS, color=VC).move_to([3.4, -0.6, 0])
        sk = Text("sketch, not to scale", font_size=TS, color=HZ).move_to([4.4, -1.6, 0])
        assert lab43.get_bottom()[1] > gy + 0.1 and tab.get_bottom()[1] > gy + 0.1
        txt = ("Welcome to Module nine. Picture the Space Shuttle on its way to orbit. Through the dense air, it flew a "
               "stored table of pitch commands. At about forty three kilometers, its two solid boosters fell away. "
               "From there, a guidance law called PEG steered the orbiter to its target orbit.")
        with self.S(txt, cite="Mahajan & Condon 2025, p. 1; Hanson et al. 1995, p. 311") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(gnd), FadeIn(sk), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(low), FadeIn(tab), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(mark), FadeIn(lab43), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Create(high), FadeIn(peg), run_time=2.0)

        txt = ("PEG did not plan once and hope for the best. The Shuttle ran it again every one point nine four seconds. "
               "Today, you learn the steering law inside it.")
        with self.S(txt, cite="Mahajan & Condon 2025, p. 2") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in ticks], lag_ratio=0.15), FadeIn(rerun), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Indicate(high, color=WHITE, scale_factor=1.02), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module nine, lesson one. Module eight ended with relative motion and Monte Carlo runs. Now you "
               "guide a rocket up. Lessons two and three then bring a lander down.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Circumscribe(mods[7], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), Indicate(lessons[2], color=YELLOW,
                                                                                    scale_factor=1.08), run_time=1.5)

        # recap of M08 L5 -------------------------------------------------------
        h_back = band_title("From Module 8, lesson 5")
        th = self.m08l5_thumbs()
        txt = ("First, a short look back. Near a chief on a circular orbit, the linear Hill equations describe "
               "the relative motion. A term that grows with time makes the deputy drift. In a Monte Carlo, you draw random "
               "errors and run again and again. Its error shrinks with one over the square root of the number of runs.")
        with self.S(txt, cite="Vallado §6.8, pp. 393, 396; Hanson & Beard 2010, pp. 1–2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            self.at(t, max(0.0, T[1][0] - 0.4))
            self.play(FadeIn(th[0][0]), FadeIn(th[0][2]), run_time=1.0)
            self.play(Create(th[0][1]), run_time=1.8)
            self.at(t, max(0.0, T[3][0] - 0.2))
            self.play(FadeIn(th[1][0]), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(d) for d in th[1][1]], lag_ratio=0.004), FadeIn(th[1][2]), run_time=1.8)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · write the gravity-turn equations and their assumptions", font_size=TX),
            Text("2 · explain why linear tangent steering is optimal", font_size=TX),
            Text("3 · target an ascent with Newton's method", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, write the gravity turn equations, with their assumptions. "
               "Second, explain why linear tangent steering is optimal over a flat planet. Third, target an ascent "
               "with Newton's method.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One flat-planet model", "The gravity turn", "Optimal steering in vacuum",
                        "Targeting: three unknowns", "Where the flat model fails", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m08l5_thumbs(self):
        out = []
        # 1: CW drift (computed), in-track to the right, radial up
        c = np.array([-3.3, 0.3, 0])
        sx = 5.2 / (CW_PTS[1].max() - CW_PTS[1].min())
        sy = 1.6 / 1400.0
        x0 = c[0] - 2.6
        path = polyline([np.array([x0 + sx * (yy - CW_PTS[1].min()), c[1] + sy * xx, 0])
                         for xx, yy in zip(CW_PTS[0], CW_PTS[1])], VC, 6)
        chief = VGroup(Dot([x0 + sx * (0 - CW_PTS[1].min()), c[1], 0], radius=0.12, color=WHITE),
                       Text("chief", font_size=TS, color=WHITE).next_to([x0 + sx * (0 - CW_PTS[1].min()), c[1], 0],
                                                                         UP, buff=0.2),
                       ok(dashed([x0 - 0.1, c[1], 0], [x0 + 5.3, c[1], 0], HZ)))
        cap = VGroup(Text("CW: the deputy drifts", font_size=TS), Text("(computed, sketch scale)", font_size=TS,
                                                                       color=HZ)).arrange(DOWN, buff=0.12)
        cap.move_to([c[0], -2.3, 0])
        out.append(VGroup(chief, path, cap))
        # 2: Monte Carlo cloud (computed samples)
        c2 = np.array([3.3, 0.2, 0])
        frame = ok(RoundedRectangle(width=5.4, height=3.6, corner_radius=0.15, color=HZ, stroke_width=4).move_to(c2))
        dots = VGroup(*[Dot(c2 + np.array([0.55 * p[0], 0.55 * p[1], 0]), radius=0.035, color=TC) for p in MC])
        cap2 = MathTex(r"\text{Monte Carlo: error} \propto 1/\sqrt{N}", font_size=MS)
        self.fitw(cap2, 5.8)
        cap2.move_to([c2[0], -2.3, 0])
        assert all(abs(p[0]) * 0.55 < 2.5 and abs(p[1]) * 0.55 < 1.6 for p in MC)
        out.append(VGroup(frame, dots, cap2))
        return out

    # ==================================================================
    # 1 · One flat-planet model
    # ==================================================================
    def ch_model(self):
        hd = self.heading("1 · One flat-planet model")
        gy = -2.3
        gnd = ground(CX0 + 0.2, -0.6, gy)
        P = np.array([-3.6, -0.6, 0])
        veh = Dot(P, radius=0.14, color=WHITE)
        GAM, THE = 50.0, 32.0
        vv = ok(arrow2(P, P + 2.2 * dirv(GAM), VC, 8, 0.28))
        tv = ok(arrow2(P, P + 2.2 * dirv(THE), TC, 8, 0.28))
        gv = ok(arrow2(P, P + 1.3 * DOWN, GC, 8, 0.26))
        hor = dashed(P + 0.2 * LEFT, P + 2.7 * RIGHT, HZ)
        a_g = angle_arc(P, 1.35, 0, GAM, VC)
        a_t = angle_arc(P, 0.85, 0, THE, TC)
        l_v = MathTex(r"\mathbf v", font_size=MS, color=VC).move_to(P + 2.5 * dirv(GAM) + 0.25 * LEFT)
        l_t = MathTex(r"a", font_size=MS, color=TC).move_to(P + 2.55 * dirv(THE) + 0.15 * DOWN)
        l_g = MathTex(r"g", font_size=MS, color=GC).move_to(P + 1.1 * DOWN + 0.4 * LEFT)
        l_ga = MathTex(r"\gamma", font_size=MS, color=VC).move_to(P + 1.6 * dirv(GAM + 20))
        l_th = MathTex(r"\theta", font_size=MS, color=TC).move_to(P + 1.12 * dirv(THE / 2) + 0.05 * RIGHT)
        xa = ok(arrow2([CX0 + 0.4, gy - 0.45, 0], [CX0 + 1.6, gy - 0.45, 0], HZ, 5, 0.2))
        xl = MathTex(r"x", font_size=MS, color=HZ).next_to(xa, RIGHT, buff=0.15)
        ha = ok(arrow2([CX0 + 0.4, gy + 0.2, 0], [CX0 + 0.4, gy + 1.4, 0], HZ, 5, 0.2))
        hl = MathTex(r"h", font_size=MS, color=HZ).next_to(ha, RIGHT, buff=0.15)
        flat = Text("flat planet, uniform g", font_size=TS, color=HZ).move_to([LX, 2.4, 0])
        nodrag = Text("point mass · no drag, no lift", font_size=TS, color=HZ).move_to([LX, 1.85, 0])
        self.fitw(nodrag, LBOX[1] - LBOX[0] - 0.2)
        st = MathTex(r"\text{state: }[\,x,\ h,\ v_x,\ v_h\,]", font_size=MS).move_to([RX, 2.35, 0])
        txt = ("Every idea today uses one simple model. A point mass flies in a vertical plane, over a flat planet. "
               "Gravity g is uniform and points down. There is no drag and no lift. The state is downrange x, altitude "
               "h, and the rates of both.")
        with self.S(txt, cite="lesson m09 L1 (model); Mahajan & Condon 2025, Eqs. (1)–(2), p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(gnd), FadeIn(veh), FadeIn(xa), FadeIn(xl), FadeIn(ha), FadeIn(hl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(flat), run_time=0.8)
            self.at(t, T[2][0])
            self.play(GrowArrow(gv), FadeIn(l_g), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(nodrag), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(st), run_time=1.0)

        txt = ("Two angles, both measured from the local horizontal. Theta is where the thrust points. Gamma is where the "
               "velocity points.")
        with self.S(txt, cite="Mahajan & Condon 2025, Eq. (20), p. 6 (in-plane angle from the horizontal)") as t:
            T = self.sent_times(t, txt)
            self.play(Create(hor), run_time=0.8)
            self.at(t, T[1][0])
            self.play(GrowArrow(tv), FadeIn(l_t), Create(a_t), FadeIn(l_th), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(vv), FadeIn(l_v), Create(a_g), FadeIn(l_ga), run_time=1.2)

        eom = MathTex(r"\dot v_x = a\cos\theta", r",\ \ ", r"\dot v_h = a\sin\theta - g", font_size=MS)
        self.fitw(eom, RW - 0.2)
        eom.move_to([RX, 1.4, 0])
        am = MathTex(r"a(t) = \frac{F}{m(t)},\qquad \dot m = \frac{F}{I_{sp}\, g_0}", font_size=MS)
        self.fitw(am, RW - 0.2)
        am.move_to([RX, 0.25, 0])
        txt = ("The engine burns at full thrust. The mass flow is the thrust, divided by the exhaust speed. That speed "
               "is the specific impulse times g zero. So the mass drops, and the thrust acceleration increases.")
        with self.S(txt, cite="Vallado §6.7, p. 373; Mahajan & Condon 2025, Eq. (3), p. 3") as t:
            T = self.sent_times(t, txt)
            self.play(Write(eom), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Write(am), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(am[0][0:4], color=TC, scale_factor=1.2), run_time=1.2)

        pl = Plot(RBOX[0] + 0.9, CX1 - 0.9, -2.55, -1.1, 440.0, 6.0)
        ax, labs = pl.axes(MathTex(r"t", font_size=MS, color=HZ), None)
        ts = np.linspace(0, 440, 120)
        ac = pl.curve(ts, acc(ts), TC, 6)
        v0 = MathTex(rf"{A0:.1f}", font_size=MS, color=TC).next_to(pl.P(0, A0), LEFT, buff=0.15)
        v4 = MathTex(rf"{A400:.1f}\ \mathrm{{m/s^2}}", font_size=MS, color=TC).next_to(pl.P(400, A400), UP, buff=0.15)
        v4.shift(0.6 * LEFT)
        d4 = Dot(pl.P(400, A400), radius=0.08, color=TC)
        ex = Text("notebook vehicle", font_size=TS, color=HZ).move_to(pl.P(260, 1.0) + 0.05 * UP)
        assert v4.get_top()[1] < am.get_bottom()[1] - 0.05
        txt = ("Now put in the numbers of the notebook's example vehicle. The thrust acceleration starts at about three "
               "point two meters per second squared, and after four hundred seconds it is near five point five.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ax), FadeIn(labs), FadeIn(ex), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(ac), FadeIn(v0), run_time=1.5)
            self.at(t, T[1][0] + 0.55 * (T[1][1] - T[1][0]))
            self.play(FadeIn(d4), FadeIn(v4), run_time=1.0)

        with self.S("Flat planet, uniform gravity, full thrust. The steering law you derive today rests on this model.",
                    cite="Mahajan & Condon 2025, p. 2 (flat-Earth assumption), p. 5", tone="key") as t:
            self.play(Circumscribe(VGroup(flat, nodrag), color=VC, stroke_width=5, buff=0.12), run_time=1.6)

    # ==================================================================
    # 2 · The gravity turn
    # ==================================================================
    def ch_turn(self):
        hd = self.heading("2 · The gravity turn")
        gy = -2.4
        gnd = ground(CX0 + 0.2, -0.4, gy)
        # a sketch of a turning path, with the thrust along the velocity
        pts = [np.array([-6.0, gy + 0.05 + 0.6 * s, 0]) for s in np.linspace(0, 1, 6)][:-1] + \
              [np.array([-6.0 + 5.2 * s, gy + 0.65 + 3.3 * (1 - (1 - s) ** 2.2), 0]) for s in np.linspace(0, 1, 80)]
        path = polyline(pts, HZ, 5)
        k = 30
        P = pts[k]
        u = (pts[k + 1] - pts[k - 1]) / np.linalg.norm(pts[k + 1] - pts[k - 1])
        veh = Dot(P, radius=0.14, color=WHITE)
        tv = ok(arrow2(P, P + 1.5 * u, TC, 11, 0.3))
        vv = ok(arrow2(P, P + 2.3 * u, VC, 5, 0.24))
        gv = ok(arrow2(P, P + 1.2 * DOWN, GC, 8, 0.26))
        lab = VGroup(Text("thrust along", font_size=TS, color=TC), Text("the velocity", font_size=TS, color=TC))
        lab.arrange(DOWN, buff=0.1).move_to(P + np.array([2.75, -0.8, 0]))
        lv = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(P + 2.3 * u, LEFT, buff=0.15)
        lg = MathTex(r"g", font_size=MS, color=GC).next_to(P + 1.2 * DOWN, RIGHT, buff=0.2)
        qa = VGroup(MathTex(r"\text{dense air: } \alpha = 0", font_size=MS, color=WHITE),
                    VGroup(MathTex(r"Q\alpha = q\,\alpha", font_size=MS),
                           Text("q: dynamic pressure", font_size=TS, color=HZ)).arrange(DOWN, buff=0.2)
                    ).arrange(DOWN, buff=0.3)
        self.fitw(qa, RW - 0.2)
        qa.move_to([RX, 1.85, 0])
        assert qa.get_top()[1] < CY1
        txt = ("First, the dense air. A simple pitch profile flies at zero angle of attack through the region of high "
               "dynamic pressure. That keeps the load indicator Q alpha small. Q alpha is the dynamic pressure, times "
               "the angle of attack.")
        with self.S(txt, cite="Hanson et al. 1995, pp. 309, 313") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(gnd), Create(path)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(qa[0]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(qa[1]), run_time=1.0)

        name = Text("gravity turn", font_size=MT, color=VC).move_to([RX, 0.55, 0])
        txt = "So the thrust points along the velocity. Then only gravity can bend the path. This is called a gravity turn."
        with self.S(txt, cite="Han et al. 2024, §II.A, p. 4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(veh), GrowArrow(tv), GrowArrow(vv), FadeIn(lab), FadeIn(lv), run_time=1.2)
            self.at(t, T[1][0])
            self.play(GrowArrow(gv), FadeIn(lg), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(name, scale=1.1), run_time=1.0)

        e1 = MathTex(r"\dot V = a - g\sin\gamma", font_size=MT)
        e2 = MathTex(r"\dot\gamma = -\frac{g\cos\gamma}{V}", font_size=MT, color=VC)
        eqs = VGroup(e1, e2).arrange(DOWN, buff=0.35)
        self.fitw(eqs, RW - 0.2)
        eqs.move_to([RX, -0.75, 0])
        sg = VGroup(Text("paper: a landing, thrust -T/m", font_size=TS, color=HZ),
                    Text("ascent: +a", font_size=TS, color=HZ)).arrange(DOWN, buff=0.12)
        self.fitw(sg, RW - 0.2)
        sg.move_to([RX, -2.5, 0])
        assert sg.get_top()[1] < eqs.get_bottom()[1] - 0.1 and eqs.get_top()[1] < qa.get_bottom()[1] - 0.05
        txt = ("Two equations describe it. The speed grows with a, minus the part of g along the path. The flight path "
               "angle turns down at g cosine gamma, divided by V. The paper treats a landing, with the thrust term "
               "reversed. For an ascent, it is plus a.")
        with self.S(txt, cite="Han et al. 2024, Eqs. (1a)–(1b), p. 4 (descent; thrust sign converted)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeOut(name)], keep=[hd, gnd, path, veh, tv, vv, lab, lv, gv, lg, qa], rt=0.5)
            self.at(t, T[1][0])
            self.play(Write(e1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(e2), run_time=1.4)
            self.at(t, T[3][0])
            self.play(FadeIn(sg), run_time=0.8)

        with self.S("Look at the turn rate. Is it fast or slow at low speed?", tone="question") as t:
            self.play(Indicate(e2[0][-1], color=WHITE, scale_factor=1.5), run_time=1.2)
        self.wait(QPAUSE)

        r30 = MathTex(rf"V = 30:\ \ |\dot\gamma| \approx {-GDOT30:.2f}\,^\circ/\mathrm s", font_size=MS, color=VC)
        r1k = MathTex(rf"V = 1000:\ \ |\dot\gamma| \approx {-GDOT1000:.3f}\,^\circ/\mathrm s", font_size=MS, color=HZ)
        rr = VGroup(r30, r1k).arrange(DOWN, buff=0.3)
        self.fitw(rr, RW - 0.2)
        rr.move_to([RX, 1.85, 0])
        at85 = MathTex(r"\gamma = 85^\circ,\ \ g = 1.62", font_size=MS, color=HZ).move_to([RX, 0.8, 0])
        txt = ("Fast. At thirty meters per second, and gamma eighty five degrees, the path turns about a quarter of a degree "
               "per second. At a thousand meters per second, it turns more than thirty times slower.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(r30), FadeIn(at85)], keep=[hd, gnd, path, veh, tv, vv, lab, lv, gv, lg, eqs], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(r1k), run_time=1.0)

        kick = VGroup(Text("vertical lift-off,", font_size=TS), Text("then pitch-over", font_size=TS)).arrange(DOWN, buff=0.1)
        kick.move_to([-3.5, gy + 0.55, 0])
        assert kick.get_right()[0] < lab.get_left()[0] - 0.08 or kick.get_top()[1] < lab.get_bottom()[1] - 0.15
        k_arc = ok(arrow2(kick.get_left() + 0.1 * LEFT, np.array([-5.85, gy + 0.62, 0]), VC, 6, 0.2))
        assert kick.get_left()[0] > -5.4 and kick.get_bottom()[1] > gy + 0.08
        assert kick.get_left()[0] > CX0 and kick.get_top()[1] < -1.2
        txt = ("That is why the first seconds matter. In one NASA design method, the vehicle lifts off vertically, and "
               "then pitches over at a few constant rates. In a gravity turn, this early pitch-over sets up the whole turn.")
        with self.S(txt, cite="Hanson et al. 1995, p. 314; Fig. 4, p. 315") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(kick), Create(k_arc), run_time=1.2)

        pl, ax, labs, curves, cols = self.fan_plot()
        qq = VGroup(Text("start angle: change it by 2°", font_size=TS, color=VC),
                    Text("end: a little or a lot?", font_size=TS, color=VC)).arrange(DOWN, buff=0.15)
        self.fitw(qq, RW - 0.2)
        qq.move_to([RX, 1.8, 0])
        with self.S("Before I show it. Change the starting angle by just two degrees. Does the end change a little, or "
                    "a lot?", tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(labs), FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        leg = VGroup()
        for (g0, _, y), col, ge in zip(FAN, cols, FAN_END):
            leg.add(MathTex(rf"\gamma_0 = {g0:.0f}^\circ \ \to\ {ge:.0f}^\circ", font_size=MS, color=col))
        leg.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(leg, RW - 0.3)
        leg.move_to([RX, -0.35, 0])
        fl = VGroup(Text("flat Moon, our vehicle", font_size=TS, color=HZ),
                    Text("start 30 m/s · 7 minutes", font_size=TS, color=HZ)).arrange(DOWN, buff=0.12)
        self.fitw(fl, RW - 0.2)
        fl.move_to([RX, -2.4, 0])
        txt = ("Let's fly it. Three turns start at thirty meters per second, at eighty four, eighty six, and eighty eight "
               "degrees. Seven minutes later, the flight path angles are about twelve, twenty nine, and fifty five "
               "degrees. So a few degrees at the start become tens of degrees at the end.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fl)], keep=[hd, ax, labs], rt=0.8)
            self.play(*[Create(c) for c in curves], run_time=2.5, rate_func=linear)
            self.at(t, T[1][0])
            self.play(FadeIn(leg), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(leg, color=WHITE, scale_factor=1.05), run_time=1.5)

        # the round planet: the horizon turns (no formula: derivation D1)
        c0 = np.array([-3.3, -3.4, 0])
        R0 = 3.3
        arc = ok(Arc(radius=R0, start_angle=30 * D2R, angle=120 * D2R, arc_center=c0, color=HZ, stroke_width=6))
        hz = VGroup()
        for ang in (130, 90, 50):
            p = c0 + R0 * dirv(ang)
            tg = dirv(ang - 90)
            hz.add(dashed(p - 0.85 * tg, p + 0.85 * tg, OC))
            hz.add(ok(arrow2(p, p + 0.75 * dirv(ang), HZ, 5, 0.18)))
            hz.add(Dot(p, radius=0.09, color=WHITE))
        hl_ = Text("local horizontal", font_size=TS, color=OC).move_to([-3.3, -2.6, 0])
        hz.add(hl_)
        rp = Text("round planet: the horizon turns", font_size=TX, color=OC).move_to([0, 2.4, 0])
        d1 = VGroup(Tex(r"one extra term in $\dot\gamma$", font_size=MS, color=OC),
                    Text("derive it: D1", font_size=TX, color=VC),
                    Text("check: circular speed", font_size=TS),
                    Tex(r"and level flight $\Rightarrow\ \dot\gamma = 0$", font_size=MS)).arrange(DOWN, buff=0.3)
        self.fitw(d1, RW - 0.2)
        d1.move_to([RX, 0.2, 0])
        assert arc.get_top()[1] < 1.6 and min(m.get_bottom()[1] for m in hz) > CY0 and hl_.get_top()[1] < c0[1] + R0 * np.sin(30 * D2R) - 0.1
        txt = ("On a round planet, the local horizontal itself turns as you fly downrange. That adds one more piece to the "
               "turn rate. You find it yourself, in derivation D one. Here is your check. At circular speed and level flight, "
               "the path must not turn.")
        with self.S(txt, cite="Ridderhof et al. 2022, §II, p. 5 (term not shown: D1); Chapman 1958, Eq. (6), p. 11") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(arc), FadeIn(rp)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(m) for m in hz], lag_ratio=0.3), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(d1[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(d1[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(d1[2]), FadeIn(d1[3]), run_time=1.0)

        with self.S("Thrust along the velocity, and gravity does the turning. The turn is fastest at low speed, so the "
                    "early pitch kick decides it.", cite="Han et al. 2024, §II.A, Eq. (1b), p. 4", tone="key") as t:
            self.swap([FadeIn(ax), FadeIn(labs), FadeIn(curves), FadeIn(leg)], keep=[hd], rt=1.0)
            self.play(Indicate(leg[0], color=WHITE, scale_factor=1.08), run_time=1.4)

    # ==================================================================
    # 3 · Optimal steering in vacuum
    # ==================================================================
    def ch_vacuum(self):
        hd = self.heading("3 · Optimal steering in vacuum")
        ex = VGroup(Text("closed-loop vacuum guidance", font_size=TX, color=WHITE),
                    Text("IGM · Saturn", font_size=TX, color=VC),
                    Text("PEG · Shuttle", font_size=TX, color=VC),
                    Text("after the bulk of the atmosphere", font_size=TS, color=HZ)).arrange(DOWN, buff=0.35)
        self.fitw(ex, CX1 - CX0 - 0.4)
        ex.move_to([0, 0.4, 0])
        txt = ("Now leave the air behind. Above the bulk of the atmosphere, launchers typically switch to closed loop vacuum "
               "guidance. Examples are IGM on the Saturn rockets, and PEG on the Shuttle.")
        with self.S(txt, cite="Hanson et al. 1995, p. 310") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(ex[0]), FadeIn(ex[3]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ex[1]), run_time=0.8)
            self.play(FadeIn(ex[2]), run_time=0.8)

        # the target picture
        gy = -2.4
        gnd = ground(CX0 + 0.2, -0.3, gy)
        hy = gy + 2.6
        hline = dashed([CX0 + 0.3, hy, 0], [-0.4, hy, 0], HZ)
        hlab = MathTex(r"h_f", font_size=MS, color=HZ).move_to([CX0 + 0.75, hy + 0.35, 0])
        endp = np.array([-1.7, hy, 0])
        tgt = Dot(endp, radius=0.13, color=OC)
        vx = ok(arrow2(endp, endp + 1.1 * RIGHT, OC, 8, 0.26))
        vxl = MathTex(r"v_{x,f}", font_size=MS, color=OC).next_to(endp + 1.1 * RIGHT, UP, buff=0.15)
        vh0 = MathTex(r"v_h = 0", font_size=MS, color=OC).next_to(endp, DOWN, buff=0.3).shift(0.3 * LEFT)
        free = VGroup(ok(DoubleArrow([-3.6, gy + 0.55, 0], [-1.2, gy + 0.55, 0], color=HZ, stroke_width=5, buff=0,
                                     tip_length=0.2)),
                      MathTex(r"x_f\ \text{free}", font_size=MS, color=HZ).move_to([-5.0, gy + 0.55, 0]))
        q1 = VGroup(Text("least propellant?", font_size=TX, color=VC),
                    Text("full thrust the whole burn", font_size=TS, color=HZ),
                    Text("= shortest burn", font_size=TX, color=VC)).arrange(DOWN, buff=0.3)
        self.fitw(q1, RW - 0.2)
        q1.move_to([RX, 1.2, 0])
        txt = ("Here is the question. Which pitch history reaches the target with the least propellant? The engine runs at "
               "full thrust the whole time. So the mass flow is fixed, and less propellant simply means a shorter burn.")
        with self.S(txt, cite="Mahajan & Condon 2025, Eq. (4), p. 4; p. 5 (thrust at its maximum the whole burn)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gnd), FadeIn(q1[0])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(q1[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(q1[2]), run_time=0.8)

        three = MathTex(r"3\ \text{conditions},\ \ t_f\ \text{unknown}", font_size=MS).move_to([RX, -1.6, 0])
        self.fitw(three, RW - 0.2)
        txt = ("The target is an altitude, a horizontal speed, and zero vertical speed. The downrange distance is free. "
               "That makes three conditions, and the burn time is unknown.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(hline), FadeIn(hlab), FadeIn(tgt), GrowArrow(vx), FadeIn(vxl), FadeIn(vh0), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(free), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(three), run_time=0.9)

        Hm = MathTex(r"H = \lambda_x v_x + \lambda_h v_h", r"+ \lambda_{v_x} a\cos\theta", r"+ \lambda_{v_h}(a\sin\theta - g)",
                     font_size=MS)
        self.fitw(Hm, CX1 - CX0 - 0.4)
        Hm.move_to([0, 1.75, 0])
        cs = MathTex(r"\dot\lambda = -\frac{\partial H}{\partial\,(\text{state})}", font_size=MT, color=VC).move_to([0, 0.35, 0])
        txt = ("Pontryagin's principle gives the tool. You write a Hamiltonian, with one costate for each state. Each "
               "costate changes at minus the derivative of H, with respect to its own state.")
        with self.S(txt, cite="Mahajan & Condon 2025, Eqs. (5), (10)–(11), pp. 4 (flat planet, known a(t), as in the lesson)") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(Hm)], keep=[hd], rt=1.2)
            self.at(t, T[2][0])
            self.play(Write(cs), run_time=1.2)

        facts = VGroup(Tex(r"1 $\,\cdot\,$ $H$ has no $x$, no $h$ $\Rightarrow$ $\lambda_x, \lambda_h$ constant", font_size=MS),
                       Tex(r"2 $\,\cdot\,$ $x_f$ free $\Rightarrow$ $\lambda_x = 0$", font_size=MS),
                       Tex(r"3 $\,\cdot\,$ thrust along $-[\lambda_{v_x}, \lambda_{v_h}]$", font_size=MS, color=TC)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(facts, CX1 - CX0 - 0.6)
        facts.move_to([0, -1.5, 0])
        txt = ("Three facts do all the work. H contains neither x nor h, so their costates stay constant. The downrange is "
               "free, so the costate of x is zero. And the best thrust points against the velocity costate.")
        with self.S(txt, cite="Mahajan & Condon 2025, p. 5 (constant gravity); p. 6, after Eq. (21); Eq. (6), p. 4") as t:
            T = self.sent_times(t, txt)
            for k in range(3):
                self.at(t, T[k + 1][0])
                self.play(FadeIn(facts[k], shift=0.2 * RIGHT), run_time=0.9)

        law = MathTex(r"\tan\theta(t) = \tan\theta_0 - c\,t", font_size=60, color=OC).move_to([0, 1.7, 0])
        d2 = Text("put them together: derivation D2", font_size=TX, color=VC).move_to([0, 0.5, 0])
        two = MathTex(r"\text{two numbers: } \tan\theta_0,\ c", font_size=MS).move_to([0, -0.6, 0])
        txt = ("Put them together, in derivation D two, and the linear tangent law comes out. The tangent of the pitch "
               "angle falls linearly with time. Two numbers define the whole steering history. They are the starting "
               "tangent and the rate c.")
        with self.S(txt, cite="Mahajan & Condon 2025, Eq. (22), p. 6 (linear tangent law); Hanson et al. 1995, p. 319") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(d2)], keep=[hd], rt=0.8)
            self.play(Write(law), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(two), run_time=1.0)

        # plain words: a point sliding down a vertical line at constant speed; the thrust points at it
        O = np.array([-5.6, -2.3, 0])
        LXp = -2.2
        sc = 3.4
        kk = [P_OPT[0] - P_OPT[1] * tt for tt in (0.0, TF)]
        assert O[1] + sc * kk[0] < 0.7 and O[1] + sc * kk[1] > O[1] + 0.25
        line = dashed([LXp, O[1] + sc * kk[0] + 0.4, 0], [LXp, O[1] - 0.4, 0], HZ)
        marks = VGroup(*[Dot([LXp, O[1] + sc * (P_OPT[0] - P_OPT[1] * tk), 0], radius=0.05, color=HZ)
                         for tk in np.arange(0.0, TF + 1e-9, 50.0)])
        tt_ = ValueTracker(0.0)

        def pnt():
            return np.array([LXp, O[1] + sc * (P_OPT[0] - P_OPT[1] * tt_.get_value()), 0])

        dot = always_redraw(lambda: Dot(pnt(), radius=0.13, color=VC))
        sight = always_redraw(lambda: dashed(O, pnt(), TC, 4))
        ray = always_redraw(lambda: ok(arrow2(O, O + 2.0 * (pnt() - O) / np.linalg.norm(pnt() - O), TC, 9, 0.28)))
        hz = dashed(O + 0.2 * LEFT, [LXp + 0.5, O[1], 0], HZ)
        ang = always_redraw(lambda: angle_arc(O, 1.1, 0, np.degrees(np.arctan2(pnt()[1] - O[1], pnt()[0] - O[0])), TC))
        def th_pos():
            a_ = np.degrees(np.arctan2(pnt()[1] - O[1], pnt()[0] - O[0]))
            return O + 1.55 * dirv(a_) + 0.34 * dirv(a_ + 90)

        thl = MathTex(r"\theta", font_size=MS, color=TC).move_to(th_pos())
        thl.add_updater(lambda m: m.move_to(th_pos()))
        rate = Text("constant speed", font_size=TS, color=VC).next_to([LXp, O[1] + sc * kk[0], 0], RIGHT, buff=0.3)
        tick = Text("dots: every 50 s", font_size=TS, color=HZ).next_to(rate, DOWN, buff=0.2).align_to(rate, LEFT)
        assert tick.get_right()[0] < RX - 0.6
        txt = ("In plain words, picture a point that slides down a vertical line, at constant speed. The thrust always "
               "points at it.")
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(line), FadeIn(marks), FadeIn(hz), FadeIn(dot), FadeIn(sight), FadeIn(ray), FadeIn(ang),
                       FadeIn(thl), FadeIn(rate), FadeIn(tick),
                       law.animate.move_to([RX + 0.6, 1.7, 0]).scale(0.8)], keep=[hd, law], rt=1.0)
            self.at(t, T[1][0])
            self.play(tt_.animate.set_value(TF), run_time=max(2.0, t.remaining - 0.3), rate_func=linear)
        for m in (dot, sight, ray, ang, thl):
            m.clear_updaters()

        anyT = VGroup(Text("costates: no thrust term", font_size=TS),
                      Text("→ any known a(t)", font_size=TX, color=OC),
                      Tex(r"$x_f$ fixed $\Rightarrow$ bilinear tangent", font_size=MS, color=HZ)).arrange(DOWN, buff=0.3)
        self.fitw(anyT, RW - 0.2)
        anyT.move_to([RX, -1.6, 0])
        assert anyT.get_top()[1] < -0.55
        txt = ("The costate equations do not contain the thrust. So the law holds for any known thrust history. Fix the "
               "downrange as well, and you get the bilinear tangent law instead.")
        with self.S(txt, cite="Mahajan & Condon 2025, Eqs. (10)–(11), p. 4; Eq. (21), p. 6; p. 2") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(anyT[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(anyT[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(anyT[2]), run_time=0.8)

        # quick check: is theta linear in time?
        pa = Plot(-5.6, -1.0, -2.4, 1.5, TF * 1.05, 1.0)
        pb = Plot(1.0, 5.6, -2.4, 1.5, TF * 1.05, 45.0)
        axa, la = pa.axes(MathTex(r"t", font_size=MS, color=HZ), MathTex(r"\tan\theta", font_size=MS, color=OC))
        axb, lb = pb.axes(MathTex(r"t", font_size=MS, color=HZ), MathTex(r"\theta", font_size=MS, color=TC))
        with self.S("Time for a quick check. The tangent is linear in time. Is the pitch angle linear too?",
                    tone="question") as t:
            self.swap([FadeIn(axa), FadeIn(la), FadeIn(axb), FadeIn(lb)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        ca = pa.curve(T_OPT, TAN_T, OC, 7)
        cb = pb.curve(T_OPT, TH_T, TC, 7)
        chord = polyline([pb.P(0, TH0), pb.P(TF, THF)], HZ, 4)
        chord = ok(DashedVMobject(chord, num_dashes=30))
        l0 = MathTex(rf"{TH0:.0f}^\circ", font_size=MS, color=TC).next_to(pb.P(0, TH0), RIGHT, buff=0.25).shift(0.25 * UP)
        l1 = MathTex(rf"{THF:.0f}^\circ", font_size=MS, color=TC).next_to(pb.P(TF, THF), UP, buff=0.25)
        bends = Text("bends: up to 2°", font_size=TS, color=TC).move_to(pb.P(TF * 0.7, 34.0))
        txt = ("No. Here is the example from the next chapter. Its pitch falls from thirty nine degrees to about seven. The "
               "tangent is a straight line. The angle bends away from a line, here by up to two degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(ca), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(cb), FadeIn(l0), FadeIn(l1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(chord), FadeIn(bends), run_time=1.2)

        with self.S("In vacuum, over a flat planet, with the downrange free, steering with a tangent that is linear in "
                    "time is optimal.", cite="Hanson et al. 1995, p. 319; Mahajan & Condon 2025, Eq. (22), p. 6",
                    tone="key") as t:
            self.play(Indicate(ca, color=WHITE, scale_factor=1.03), run_time=1.5)

    # ==================================================================
    # 4 · Targeting: three unknowns
    # ==================================================================
    def ch_target(self):
        hd = self.heading("4 · Targeting: three unknowns")
        pv = MathTex(r"p = (\tan\theta_0,\ c,\ t_f)", font_size=MT, color=VC).move_to([0, 2.15, 0])
        Fp = MathTex(r"F(p) = \begin{bmatrix} h(t_f) - h_f \\ v_x(t_f) - v_{x,f} \\ v_h(t_f) \end{bmatrix} = 0",
                     font_size=MS).move_to([-2.6, 0.0, 0])
        bv = Text("two-point boundary-value problem", font_size=TS, color=HZ).move_to([0, -2.6, 0])
        txt = ("Now find the two numbers, and the burn time. That is three unknowns, for three conditions. This is a two "
               "point boundary value problem.")
        with self.S(txt, cite="Mahajan & Condon 2025, p. 6 (TPBVP)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Write(pv)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(Fp), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(bv), run_time=0.8)

        nw = VGroup(Text("fly it → misses F(p)", font_size=TX),
                    Text("finite-difference Jacobian J", font_size=TX),
                    MathTex(r"p \leftarrow p - J^{-1}F(p)", font_size=MT, color=VC)).arrange(DOWN, buff=0.4)
        self.fitw(nw, RW - 0.3)
        nw.move_to([RX, 0.0, 0])
        txt = ("In the notebook, you simply fly the trajectory to measure the three misses. Then Newton's method updates the "
               "unknowns, with a finite difference Jacobian.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(nw[0]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(nw[1]), run_time=0.9)
            self.play(Write(nw[2]), run_time=1.2)

        # the example: guess and solution (computed)
        pl = Plot(-5.9, 0.0, -2.5, 1.9, 1.05 * max(Y_GS[0].max(), Y_OPT[0].max()), 1.0 * Y_GS[1].max())
        ax, labs = pl.axes(Text("downrange", font_size=TS, color=HZ), Text("altitude", font_size=TS, color=HZ))
        hfl = dashed(pl.P(0, HF), pl.P(pl.xmax, HF), OC)
        hft = MathTex(r"h_f = 20\ \mathrm{km}", font_size=MS, color=OC).next_to(pl.P(pl.xmax, HF), UP, buff=0.12)
        hft.align_to(pl.P(pl.xmax, HF), RIGHT)
        cg = pl.curve(Y_GS[0], Y_GS[1], GC, 6)
        co = pl.curve(Y_OPT[0], Y_OPT[1], OC, 7)
        tgt = MathTex(r"\text{target: } 20\ \mathrm{km},\ 1700\ \mathrm{m/s}", font_size=MS, color=OC)
        self.fitw(tgt, RW - 0.2)
        tgt.move_to([RX, 2.3, 0])
        gs = VGroup(MathTex(r"\text{guess: } 45^\circ,\ c = 0.001", font_size=MS, color=GC),
                    MathTex(rf"t_f \approx {P_GUESS[2]:.0f}\ \mathrm s", font_size=MS, color=GC)).arrange(DOWN, buff=0.2)
        self.fitw(gs, RW - 0.2)
        gs.move_to([RX, 1.3, 0])
        mg = VGroup(MathTex(r"F(p) =", font_size=MS, color=GC),
                    MathTex(r"\begin{bmatrix} +%.0f\ \mathrm{km} \\ +%.0f\ \mathrm{m/s} \\ +%.0f\ \mathrm{m/s}\end{bmatrix}"
                            % (M_GUESS[0] / 1e3, M_GUESS[1], M_GUESS[2]), font_size=MS, color=GC)).arrange(RIGHT, buff=0.2)
        mg.move_to([RX, -0.6, 0])
        txt = ("Here is an example. Our vehicle must reach twenty kilometers, at one point seven kilometers per "
               "second. We start from forty five degrees, a small turning rate, and a burn of about nine minutes. It misses badly. It ends about "
               "a hundred kilometers too high, and still climbing fast.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(labs), Create(hfl), FadeIn(hft), FadeIn(tgt)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(gs), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Create(cg), run_time=1.8)
            self.at(t, T[3][0])
            self.play(FadeIn(mg), run_time=1.0)

        so = MathTex(rf"\text{{solution: }} {TH0:.0f}^\circ,\ t_f \approx {TF:.0f}\ \mathrm s", font_size=MS, color=OC)
        self.fitw(so, RW - 0.2)
        so.move_to([RX, 1.35, 0])
        mo = VGroup(MathTex(r"F(p) =", font_size=MS, color=OC),
                    MathTex(r"\begin{bmatrix} 0 \\ 0 \\ 0 \end{bmatrix}", font_size=MS, color=OC)).arrange(RIGHT, buff=0.2)
        mo.move_to([RX, -0.6, 0])
        rf_ = Text("(root-finder solution)", font_size=TS, color=HZ)
        self.fitw(rf_, RW - 0.4)
        rf_.move_to([RX + 0.15, -1.95, 0])
        txt = ("A root finder corrects all three unknowns. The solution starts at thirty nine degrees, and burns for about "
               "four hundred forty seconds. All three misses go to zero.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rf_), cg.animate.set_stroke(opacity=0.35)], keep=[hd, ax, labs, hfl, hft, tgt, cg], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(so), Create(co), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(mo), run_time=1.0)

        with self.S("Fly, measure the misses, correct the unknowns, and repeat. The loop stops when all three misses vanish.",
                    tone="key") as t:
            self.play(Circumscribe(mo, color=OC, stroke_width=5, buff=0.12), run_time=1.6)

    # ==================================================================
    # 5 · Where the flat model fails
    # ==================================================================
    def ch_limits(self):
        hd = self.heading("5 · Where the flat model fails")
        ce = MathTex(r"-\dot v_h = g", r"- \frac{u^2}{r}", font_size=MT).move_to([RX, 1.95, 0])
        ce[1].set_color(OC)
        lab = VGroup(Text("u: horizontal speed", font_size=TS, color=HZ),
                     Text("coasting: no thrust,", font_size=TS, color=HZ),
                     Text("no lift, no drag", font_size=TS, color=HZ),
                     Text("flat model: no u²/r term", font_size=TS, color=OC)).arrange(DOWN, buff=0.08)
        self.fitw(lab, RW - 0.2)
        lab.move_to([RX, 0.4, 0])
        assert lab.get_top()[1] < ce.get_bottom()[1] - 0.05
        pl = Plot(-5.8, -0.9, -2.3, 1.6, 1.85, 2.0)
        ax, labs = pl.axes(MathTex(r"u\ \mathrm{(km/s)}", font_size=MS, color=HZ),
                           MathTex(r"\mathrm{m/s^2}", font_size=MS, color=HZ))
        vs = np.linspace(0, 1.85, 120)
        cur = pl.curve(vs, (vs * 1e3) ** 2 / R_MOON, OC, 7)
        gl = polyline([pl.P(0, G_SURF), pl.P(1.85, G_SURF)], GC, 6)
        gtx = MathTex(r"g", font_size=MS, color=GC).next_to(pl.P(1.85, G_SURF), RIGHT, buff=0.15)
        ctx = MathTex(r"u^2/r", font_size=MS, color=OC).next_to(pl.P(1.85, 1850.0 ** 2 / R_MOON), RIGHT, buff=0.15)
        txt = ("A real planet is round. When you coast, the vertical acceleration holds gravity, minus the horizontal "
               "speed squared over r. We call this second part the centrifugal term. The flat model leaves it out.")
        with self.S(txt, cite="Chapman 1958, Eq. (6), p. 11; pp. 1, 15 (centrifugal term)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(labs)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(ce), run_time=1.5)
            self.play(FadeIn(lab[0]), FadeIn(lab[1]), FadeIn(lab[2]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(lab[3]), run_time=0.8)

        q = Text("at 1.7 km/s: how big is u²/r?", font_size=TX, color=VC).move_to([RX, -1.1, 0])
        self.fitw(q, RW - 0.2)
        with self.S("Our example ends near orbital speed. How big is the centrifugal part there?",
                    tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(QPAUSE)

        dv = Dot(pl.P(V17 / 1e3, CENT17), radius=0.11, color=WHITE)
        dv17 = VGroup(dashed(pl.P(V17 / 1e3, 0), pl.P(V17 / 1e3, CENT17), HZ),
                      MathTex(r"1.7", font_size=MS, color=HZ).next_to(pl.P(V17 / 1e3, 0.25), LEFT, buff=0.12))
        ans = VGroup(MathTex(rf"\frac{{u^2}}{{R}} \approx {CENT17:.2f}", font_size=MS, color=OC),
                     MathTex(rf"g \approx {G_SURF:.2f}\ \mathrm{{m/s^2}}", font_size=MS, color=GC)).arrange(RIGHT, buff=0.6)
        self.fitw(ans, RW - 0.2)
        ans.move_to([RX, -1.1, 0])
        moon = Text("Moon: R = 1738 km (surface)", font_size=TS, color=HZ).move_to([RX, -2.35, 0])
        self.fitw(moon, RW - 0.2)
        txt = ("Let's compute it with the lunar radius and gravity parameter. The centrifugal term is about one point six "
               "six meters per second squared. Lunar gravity is about one point six two. They almost cancel.")
        with self.S(txt, cite="Vallado Table D-3, p. 1041 (R = 1738.0 km, μ = 4902.799 km³/s²)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(moon)], keep=[hd, ax, labs, ce, lab, q], rt=0.6)
            self.play(Create(cur), Create(gl), FadeIn(gtx), FadeIn(ctx), run_time=1.8)
            self.at(t, T[1][0])
            self.play(FadeOut(q), FadeIn(ans[0]), FadeIn(dv), FadeIn(dv17), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ans[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Indicate(dv, color=WHITE, scale_factor=1.5), run_time=1.2)

        peg = VGroup(Text("PEG: same law form", font_size=TS),
                     Text("better final-state prediction", font_size=TS),
                     Text("re-run every cycle", font_size=TS, color=VC)).arrange(DOWN, buff=0.25)
        self.fitw(peg, RW - 0.2)
        peg.move_to([RX, -1.65, 0])
        assert peg.get_top()[1] < lab.get_bottom()[1] - 0.15
        txt = ("So near burnout, the flat model overstates the net pull down. PEG keeps the linear tangent form. But it "
               "predicts the final state with a better method, and it runs again every cycle.")
        with self.S(txt, cite="Chapman 1958, Eq. (6), p. 11; Mahajan & Condon 2025, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(peg[0])], keep=[hd, ax, labs, ce, lab, cur, gl, gtx, ctx, dv, dv17], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(peg[1]), run_time=0.8)
            self.play(FadeIn(peg[2]), run_time=0.8)

        with self.S("So the flat model gives the structure of the steering law. But near orbital speed, the loop "
                    "has to correct it again and again.", cite="Mahajan & Condon 2025, p. 2", tone="key") as t:
            self.play(Circumscribe(peg[2], color=VC, stroke_width=5, buff=0.12), run_time=1.6)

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
        # 1: the model
        c = mid(0)
        P = c + np.array([-0.6, -0.5, 0])
        g = VGroup(ok(Line(c + np.array([-1.7, -0.85, 0]), c + np.array([1.7, -0.85, 0]), color=HZ, stroke_width=5)),
                   Dot(P, radius=0.1, color=WHITE), ok(arrow2(P, P + 1.3 * dirv(35), TC, 7, 0.22)),
                   ok(arrow2(P + 1.6 * RIGHT + 0.6 * UP, P + 1.6 * RIGHT + 0.6 * UP + 0.7 * DOWN, GC, 7, 0.2)),
                   angle_arc(P, 0.6, 0, 35, TC))
        out.append(VGroup(g, cap(0, Text("flat, full thrust", font_size=TS))))
        # 2: the fan
        c = mid(1)
        pl = Plot(c[0] - 1.6, c[0] + 1.5, c[1] - 0.8, c[1] + 0.8, 230e3, 200e3)
        g = VGroup(*[pl.curve(y[2], y[3], col, 5) for (_, _, y), col in zip(FAN, [GC, VC, OC])])
        out.append(VGroup(g, cap(1, Text("kick sets the turn", font_size=TS))))
        # 3: the law
        c = mid(2)
        pa = Plot(c[0] - 1.5, c[0] + 1.5, c[1] - 0.75, c[1] + 0.75, TF, 1.0)
        g = VGroup(pa.curve(T_OPT, TAN_T, OC, 6))
        out.append(VGroup(g, cap(2, MathTex(r"\tan\theta = \tan\theta_0 - c\,t", font_size=MS, color=OC))))
        # 4: targeting
        c = mid(3)
        pt = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, 1.05 * max(Y_GS[0].max(), Y_OPT[0].max()),
                  Y_GS[1].max())
        g = VGroup(pt.curve(Y_GS[0], Y_GS[1], GC, 4), pt.curve(Y_OPT[0], Y_OPT[1], OC, 6))
        out.append(VGroup(g, cap(3, MathTex(r"F(p) = 0", font_size=MS, color=OC))))
        # 5: V^2/r vs g
        c = mid(4)
        pv = Plot(c[0] - 1.5, c[0] + 1.5, c[1] - 0.8, c[1] + 0.8, 1.85, 2.0)
        vs = np.linspace(0, 1.85, 60)
        g = VGroup(pv.curve(vs, (vs * 1e3) ** 2 / R_MOON, OC, 6), polyline([pv.P(0, G_SURF), pv.P(1.85, G_SURF)], GC, 5))
        out.append(VGroup(g, cap(4, MathTex(r"u^2/r \approx g", font_size=MS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Everything rests on one model, with a flat planet, full thrust, and angles from the horizontal. A gravity "
               "turn keeps the thrust on the velocity, so the first kick shapes the whole turn. In vacuum, over a flat "
               "planet, with the downrange free, the pitch tangent drops linearly in time. You find the three unknowns by flying and correcting. Near orbital speed, "
               "the centrifugal term nearly cancels gravity, so the loop must keep correcting.")
        with self.S(txt, cite="Mahajan & Condon 2025, pp. 2, 5, 6, Eq. (22); Han et al. 2024, Eqs. (1a)–(1b); "
                              "Chapman 1958, p. 11", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=TC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("four functions  ·  gnclab check m09.L1", font_size=TX, color=GREY_B),
                     Text("derive D1 and D2 on paper first", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the four functions, and run the lesson check. Then derive D one "
                    "and D two on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
