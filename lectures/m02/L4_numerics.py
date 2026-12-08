"""m02.L4 - Numerics and the gravity-gradient torque (animated lecture).

Built on the approved M01 lectures and M02 L1-L3 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01 L1-L4 and M02 L1):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below): the RK4 runs, the drift study, the
  oscillation test and the gravity-gradient example are real computations;
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show or say the RK4 factor for dx/dt = a x
(derivation D8; the oscillation test is shown as computed points only, no factor
value is printed), the first component of the gravity-gradient torque for a
diagonal I (derivation D7; only the vector form of the lesson is shown, and one
worked example as numbers), the step-doubling factor (lesson: "derive the factor
yourself"), the step-for-tolerance rule (graded function, drill), the
|tau| = ... sin cos form for a tilt (drill), why the H drift sees attitude
errors and the energy drift does not (lesson question; the energy drift is not
plotted), and what a drift that only halves per halving means (check-yourself 1).
It names them instead.

Course conventions (lesson L4; M&C write J for I and L for the torque):
x = [q; omega], dq/dt = 1/2 [omega; 0] (x) q (scalar last), I domega/dt =
-omega x I omega + tau(t, q, omega); H_N = A(q)^T I omega; tau_gg =
3 mu / R^3 n x (I n), n the unit nadir vector in body components.
Every cited narration block is listed in L4_numerics.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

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


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


OM = YELLOW                       # omega
HC = "#58c4dd"                    # angular momentum H (the course's BLUE accent)
TQ = RED                          # torque
NC = GREEN                        # nadir vector
QC = WHITE                        # attitude q
EARTH = "#1f4e79"

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3


# ----------------------------------------------------------------------------
# math (numpy only)
# ----------------------------------------------------------------------------

def qmul(p, q):
    """Quaternion product, scalar last, M&C convention (A(p (x) q) = A(p) A(q))."""
    pv, ps, qv, qs = p[:3], p[3], q[:3], q[3]
    return np.r_[ps * qv + qs * pv - np.cross(pv, qv), ps * qs - pv @ qv]


def att(q):
    """Attitude matrix A(q) (passive, scalar last), M&C Eq. (2.125)."""
    v, s = q[:3], q[3]
    X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return (s * s - v @ v) * np.eye(3) + 2 * np.outer(v, v) - 2 * s * X


def rhs(t, x, I, tau):
    """M&C Eqs. (3.79d), (3.81): one state of seven numbers."""
    q, w = x[:4], x[4:]
    return np.r_[0.5 * qmul(np.r_[w, 0.0], q), np.linalg.solve(I, -np.cross(w, I @ w) + tau(t, q, w))]


def no_torque(t, q, w):
    return np.zeros(3)


def rk4(f, t, x, h):
    """Vallado Eq. (8-6): stage times t, t + h/2 (twice), t + h, each with its own stage state."""
    k1 = f(t, x)
    k2 = f(t + h / 2, x + h / 2 * k1)
    k3 = f(t + h / 2, x + h / 2 * k2)
    k4 = f(t + h, x + h * k3)
    return x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def propagate(x0, I, T, dt, tau=no_torque):
    x, t, out = x0.copy(), 0.0, [x0.copy()]
    for _ in range(int(round(T / dt))):
        x = rk4(lambda tt, xx: rhs(tt, xx, I, tau), t, x, dt)
        x[:4] /= np.linalg.norm(x[:4])          # normalise q after each full step (Module 1)
        t += dt
        out.append(x.copy())
    return np.array(out)


def drift_H(X, I):
    """Lesson L4: max_k |H_N(t_k) - H_N(t_0)| / |H_N(t_0)|, H_N = A(q)^T I omega."""
    H = np.array([att(x[:4]).T @ I @ x[4:] for x in X])
    return float(np.max(np.linalg.norm(H - H[0], axis=1)) / np.linalg.norm(H[0]))


# chapter 1: one derivative of the 7-number state
I_T = np.diag([10.0, 15.0, 20.0])
W0 = np.array([0.4, 0.05, -0.3])
X0 = np.r_[0.0, 0.0, 0.0, 1.0, W0]
XD = rhs(0.0, X0, I_T, no_torque)
assert np.allclose(XD, [0.2, 0.025, -0.15, 0.0, 0.0075, -0.08, -0.005])
assert np.allclose(XD[:3], W0 / 2) and XD[3] == 0.0                      # q = identity: half of omega, and a zero

# chapter 2: four derivative calls per step (counted)
_calls = []
rk4(lambda t, x: (_calls.append(t), -x)[1], 0.0, np.ones(1), 1.0)
assert _calls == [0.0, 0.5, 0.5, 1.0]

# chapter 3: pure oscillation, real RK4 steps (no factor printed: derivation D8)


def osc_run(h, n):
    f = lambda t, y: np.array([y[1], -y[0]])
    y, out = np.array([1.0, 0.0]), [np.array([1.0, 0.0])]
    for _ in range(n):
        y = rk4(f, 0.0, y, h)
        out.append(y.copy())
    return np.array(out)


OSC_IN = osc_run(1.0, 60)                                                # about six steps per turn
OSC_OUT = osc_run(3.0, 3)                                                # step too large
R_IN, R_OUT = np.linalg.norm(OSC_IN, axis=1), np.linalg.norm(OSC_OUT, axis=1)
assert 2 * np.pi / 1.0 > 6 and 2 * np.pi / 1.0 < 6.5                    # "about six steps per turn"
assert np.all(np.diff(R_IN) < 0) and R_IN[1] > 0.99 and R_IN[-1] < 0.75   # slowly inward
assert np.all(np.diff(R_OUT) > 0) and R_OUT[-1] > 3                      # grows

# chapter 4: drift study (torque-free tumbling body, 120 s)
DTS = [0.4, 0.2, 0.1]
DRIFT = [drift_H(propagate(X0, I_T, 120.0, dt), I_T) for dt in DTS]
RATIO = [DRIFT[0] / DRIFT[1], DRIFT[1] / DRIFT[2]]
assert [f"{d:.1e}" for d in DRIFT] == ["4.8e-06", "3.0e-07", "1.9e-08"]
assert [round(r) for r in RATIO] == [16, 16] and all(15.5 < r < 16.5 for r in RATIO)
TAU_BUG = 5e-7                                                           # N m, a torque that should be zero
DRIFT_BUG = [drift_H(propagate(X0, I_T, 120.0, dt, lambda t, q, w: np.array([0, 0, TAU_BUG])), I_T) for dt in DTS]
assert abs(DRIFT_BUG[1] / DRIFT_BUG[2] - 1) < 0.01                      # does not shrink with the step
assert DRIFT_BUG[2] > 100 * DRIFT[2]

# chapter 5: gravity-gradient torque at 500 km (course constants, Vallado p. 31)
MU = 3.986004418e14
R_E = 6378137.0
R_ORB = R_E + 500e3
K_GG = 3 * MU / R_ORB ** 3
N_MM = np.sqrt(MU / R_ORB ** 3)                                          # mean motion, circular orbit
assert np.isclose(K_GG, 3 * N_MM ** 2)
assert f"{K_GG:.1e}" == "3.7e-06"
I_G = np.diag([140.0, 160.0, 40.0])                                      # b3 = long axis = minimum inertia
TILT = 20.0
_s, _c = np.sin(np.radians(TILT)), np.cos(np.radians(TILT))
N_B = np.array([-_s, 0.0, _c])                                           # nadir in B (b2 out of the screen)
TAU_G = K_GG * np.cross(N_B, I_G @ N_B)
assert np.allclose(np.round(N_B, 2), [-0.34, 0, 0.94])
assert abs(TAU_G[0]) < 1e-15 and abs(TAU_G[2]) < 1e-15 and round(TAU_G[1] * 1e6) == -118
assert abs(TAU_G @ N_B) < 1e-18                                          # perpendicular to n
assert np.allclose(np.cross(np.array([0, 0, 1.0]), I_G @ np.array([0, 0, 1.0])), 0)   # zero along a principal axis
# restoring: on screen b3 = (s, -c), b2 out of the screen; tau along -b2 turns b3 clockwise, toward nadir (0, -1)
assert TAU_G[1] < 0
_tmax = max(abs(K_GG * np.cross(np.array([-np.sin(a), 0, np.cos(a)]), I_G @ np.array([-np.sin(a), 0, np.cos(a)]))[1])
            for a in np.linspace(0, np.pi / 2, 181))
assert 1e-4 < _tmax < 2e-4 and I_G[0, 0] - I_G[2, 2] == 100              # "of order 1e-4 N m at most"


# ----------------------------------------------------------------------------
# number formats and helpers
# ----------------------------------------------------------------------------

def r1(x, nd=1):
    return float(np.round(x, nd)) + 0.0


def fnum(x, d=1):
    x = r1(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=1, **kw):
    body = r" \\ ".join(fnum(v, d) for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", **kw)


def sci(x, d=1):
    m, e = f"{x:.{d}e}".split("e")
    return rf"{m}\times 10^{{{int(e)}}}"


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


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    return m


def earth_cap(c, r, y_cut, color=EARTH):
    """The part of a disc (centre c, radius r) above y_cut: the visible top of the Earth."""
    c = np.asarray(c, float)
    a0 = np.arcsin((y_cut - c[1]) / r)
    angs = np.linspace(a0, np.pi - a0, 60)
    pts = [c + r * np.array([np.cos(a), np.sin(a), 0]) for a in angs]
    m = Polygon(*pts, color=HC, stroke_width=4, fill_color=color, fill_opacity=1)
    m.audit_ok = True
    return m


def curved(c, r, a0, a1, color, sw=6, tip=0.22):
    """A circular arc arrow around c from angle a0 to a1 (radians)."""
    arc = Arc(radius=r, start_angle=a0, angle=a1 - a0, arc_center=np.asarray(c, float), color=color, stroke_width=sw)
    arc.add_tip(tip_length=tip)
    arc.audit_ok = True
    return arc


class Lecture(LectureScene):
    lecture_id = "m02.L4"
    title = "Numerics and the gravity-gradient torque"

    # -- checks (as in M01 and M02 L1) -------------------------------------------------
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
                        P = m.points
                        if P[:, 0].min() < CX0 - 0.05 or P[:, 0].max() > CX1 + 0.05 or \
                                P[:, 1].min() < CY0 - 0.05 or P[:, 1].max() > CY1 + 0.05:
                            self._find(f"layout: a {type(m).__name__} leaves the content area "
                                       f"(x {P[:, 0].min():.2f}..{P[:, 0].max():.2f}, y {P[:, 1].min():.2f}..{P[:, 1].max():.2f})")
                    if m.get_stroke_width() > 0 and float(np.max(m.get_stroke_opacities())) > 0.05 \
                            and m.get_stroke_width() < 3.9 and float(np.max(m.get_fill_opacities())) < 0.05:
                        self._find(f"layout: a {type(m).__name__} has stroke {m.get_stroke_width():.1f} < 4")
                for s in m.submobjects:
                    walk(s, small_ok)
            walk(top)

    # -- timing helpers (as in M01 and M02 L1) -----------------------------------------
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
        self.ch_state()
        self.ch_step()
        self.ch_choose()
        self.ch_drift()
        self.ch_gg()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def satellite(self, top, length, w=0.55, tip_r=0.17):
        """Sketch: a box with a boom down to a tip mass."""
        top = np.asarray(top, float)
        box = Square(w, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(top)
        end = top + length * DOWN
        boom = Line(top + 0.5 * w * DOWN, end, color=GREY_B, stroke_width=6)
        tip = Dot(end, radius=tip_r, color=WHITE)
        for m in (box, boom, tip):
            m.audit_ok = True
        return VGroup(boom, box, tip)

    def dumbbell(self, c, tilt_deg, L=1.45, r=0.24):
        """Long axis b3 along (sin, -cos) on screen: tilt 0 = b3 straight down (nadir)."""
        c = np.asarray(c, float)
        a = np.radians(tilt_deg)
        u = np.array([np.sin(a), -np.cos(a), 0.0])
        rod = Line(c - L * u, c + L * u, color=GREY_B, stroke_width=9)
        m1, m2 = Dot(c + L * u, radius=r, color=WHITE), Dot(c - L * u, radius=r, color=WHITE)
        rod.audit_ok = True
        return VGroup(rod, m1, m2)

    def stage_diagram(self, o, sx, sy, show=4):
        """RK4 stages on a sample ODE (computed): stage points and their slope segments (screen scale sx, sy)."""
        f = lambda t, y: 1.6 * np.cos(2.2 * t) - 0.9 * y
        y0, h = -0.25, 1.0
        k1 = f(0, y0)
        k2 = f(h / 2, y0 + h / 2 * k1)
        k3 = f(h / 2, y0 + h / 2 * k2)
        k4 = f(h, y0 + h * k3)
        o = np.asarray(o, float)

        def P(t, y):
            return o + np.array([sx * t, sy * y, 0.0])
        pts = [(0.0, y0, k1), (h / 2, y0 + h / 2 * k1, k2), (h / 2, y0 + h / 2 * k2, k3), (h, y0 + h * k3, k4)]
        # exact solution for reference (fine RK4)
        ts = np.linspace(0, h, 81)
        ys = [y0]
        for i in range(80):
            ys.append(rk4(f, ts[i], np.array([ys[-1]]), ts[1] - ts[0])[0])
        curve = VMobject(stroke_color=GREY_B, stroke_width=4).set_points_smoothly([P(t, y) for t, y in zip(ts, ys)])
        curve.audit_ok = True
        segs, dots, labs = [], [], []
        offs = [UL, UP, DOWN, UR]
        for i, (t, y, k) in enumerate(pts):
            d = np.array([sx, sy * k, 0.0])
            d /= np.linalg.norm(d)
            p = P(t, y)
            seg = Line(p - 0.5 * d, p + 0.5 * d, color=OM, stroke_width=7)
            seg.audit_ok = True
            dot = Dot(p, radius=0.09, color=OM)
            lab = MathTex(str(i + 1), font_size=MS, color=OM).next_to(p, offs[i], buff=0.22)
            segs.append(seg), dots.append(dot), labs.append(lab)
        assert abs(k2 - k3) > 0.2                                        # two different midpoint slopes
        return curve, segs, dots, labs, P

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 2 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        earth = earth_cap([2.6, -9.2, 0], 6.6, -3.05)
        elab = Text("Earth", font_size=TS, color=WHITE).move_to([2.6, -2.85, 0])
        sat = self.satellite([2.6, 0.0, 0], 1.7)
        # generic drawing: M&C p. 8 says nothing about TRAAC's shape, so the caption does not name it
        cap = VGroup(Text("gravity-gradient boom", font_size=TS, color=GREY_B),
                     Text("(generic sketch)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        cap.move_to([-1.6, -0.1, 0])
        nad = DashedLine([2.6, -1.95, 0], [2.6, -2.55, 0], color=NC, stroke_width=5, dash_length=0.1)
        nad.audit_ok = True
        txt = ("Welcome to lesson four. The Transit Research and Attitude Control satellite, launched in nineteen sixty "
               "two, was the first to show it. Gravity gradient torques can keep one axis of a spacecraft pointed at the Earth.")
        with self.S(txt, cite="M&C Ch. 1, p. 8") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(earth), FadeIn(elab), FadeIn(sat), FadeIn(cap), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(nad), Indicate(sat[0], color=NC, scale_factor=1.05), run_time=1.5)

        txt = "Today you meet that torque. And you build the tool to simulate it, a numerical integrator you can trust."
        with self.S(txt) as t:
            self.seq(t, [(Wiggle(sat, scale_value=1.05, rotation_angle=0.06 * TAU), 2.0)])

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module two, lesson four, the last lesson of the module. Next comes the module project, a "
               "tumbling spacecraft simulator. And in Module four, you propagate orbits with the same kind of tools.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Circumscribe(mods[3], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of M02 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("A quick look back at lesson three. For a symmetric body, omega three stays constant, and omega perp "
               "circles b three. Seen from space, b three cones around the fixed H, at a constant angle. And a torque "
               "across a large H turns it only slowly.")
        with self.S(txt, cite="M&C §3.3.4.1, pp. 90–92, Eqs. (3.94), (3.106); §3.3.3.1, p. 85, Eq. (3.82)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ propagate $\mathbf q$ and $\boldsymbol\omega$ together with RK4", font_size=MS),
            Tex(r"2 $\,\cdot\,$ choose the step, and check it with drift", font_size=MS),
            Tex(r"3 $\,\cdot\,$ compute the gravity-gradient torque and its size", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
            self.mark_small(goals)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, propagate q and omega together with Runge Kutta four. Second, choose "
               "the step, and check it with conservation drift. Third, compute the gravity gradient torque, and judge "
               "its size.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One state, two equations", "Inside one RK4 step", "Choosing the step",
                        "Drift: a free health check", "The gravity-gradient torque", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            x0 = CX0 + cw * i
            if mob.width > cw - 0.25:
                mob.scale_to_fit_width(cw - 0.25)
                self.mark_small(mob)
            return mob.move_to([x0 + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])
        # 1: omega_perp circles b3 (seen down the symmetry axis)
        c = mid(0)
        ring = DashedVMobject(Circle(1.1, color=RED, stroke_width=5).move_to(c), num_dashes=26)
        for x in ring:
            x.audit_ok = True
        wp = arrow2(c, c + 1.1 * np.array([np.cos(0.8), np.sin(0.8), 0]), RED, 7, 0.24)
        turn = curved(c, 1.45, 0.3, 1.5, YELLOW, 5, 0.2)
        g = VGroup(ring, wp, turn, Dot(c, radius=0.1, color=GREEN))
        out.append(VGroup(g, cap(0, MathTex(r"\omega_3\ \text{constant}", font_size=MS))))
        # 2: b3 cones around the fixed H
        c = mid(1) + 1.3 * DOWN
        Hc = arrow2(c, c + 2.6 * UP, HC, 7, 0.26)
        th = 0.45
        b3 = arrow2(c, c + 2.1 * np.array([np.sin(th), np.cos(th), 0]), GREEN, 7, 0.24)
        ell = Ellipse(width=2 * 2.1 * np.sin(th), height=0.4, color=GREEN, stroke_width=4).move_to(
            c + 2.1 * np.cos(th) * UP)
        ell = DashedVMobject(ell, num_dashes=22)
        for x in ell:
            x.audit_ok = True
        g = VGroup(ell, Hc, b3)
        out.append(VGroup(g, cap(1, MathTex(r"\theta\ \text{constant}", font_size=MS))))
        # 3: a torque across a large H
        c = mid(2) + 1.2 * DOWN
        g = VGroup(arrow2(c, c + 2.4 * UP, HC, 9, 0.28), arrow2(c + 2.4 * UP, c + 2.4 * UP + 0.7 * RIGHT, RED, 6, 0.2))
        out.append(VGroup(g, cap(2, MathTex(r"\text{turn rate} = \tau / H", font_size=MS))))
        return out

    # ==================================================================
    # 1 · One state, two equations
    # ==================================================================
    def ch_state(self):
        h = self.heading("1 · One state, two equations")
        xv = MathTex(r"\mathbf x = \begin{bmatrix}\mathbf q\\ \boldsymbol\omega\end{bmatrix}", font_size=MT)
        xv[0][3].set_color(QC)
        xv[0][4].set_color(OM)
        xv.move_to([-4.7, 0.9, 0])
        n7 = Text("7 numbers", font_size=TS, color=GREY_B).next_to(xv, DOWN, buff=0.4)
        xd = MathTex(r"\dot{\mathbf x} = \begin{bmatrix}\tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}"
                     r"\otimes\mathbf q\\[6pt] I^{-1}\left(-\boldsymbol\omega\times I\boldsymbol\omega"
                     r"+\boldsymbol\tau(t,\mathbf q,\boldsymbol\omega)\right)\end{bmatrix}", font_size=MS)
        xd.move_to([1.7, 0.9, 0])
        l1 = Text("kinematics (Module 1)", font_size=TS, color=GREY_B)
        l2 = Text("Euler's equations (lesson 2)", font_size=TS, color=GREY_B)
        VGroup(l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([1.7, -1.7, 0])
        txt = ("In Module one, omega was given. Now omega follows from Euler's equations, and the torque may depend on "
               "the attitude. So q and omega move together, as one state of seven numbers. The book calls these two "
               "equations a complete description of the motion of a rigid body.")
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eqs. (3.79d), (3.81)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h)], rt=0.8)
            self.at(t, T[2][0])
            self.play(Write(xv), FadeIn(n7), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(xd), run_time=1.5)
            self.play(FadeIn(l1), FadeIn(l2), run_time=1.0)

        # the loop
        c = np.array([0.0, -0.3, 0])
        pw, pq, pt = c + np.array([-3.0, -1.6, 0]), c + np.array([0.0, 1.9, 0]), c + np.array([3.0, -1.6, 0])
        nw = MathTex(r"\boldsymbol\omega", font_size=64, color=OM).move_to(pw)
        nq = MathTex(r"\mathbf q", font_size=64, color=QC).move_to(pq)
        nt = MathTex(r"\boldsymbol\tau", font_size=64, color=TQ).move_to(pt)

        def link(a, b, col):
            d = (b - a) / np.linalg.norm(b - a)
            return arrow2(a + 0.55 * d, b - 0.55 * d, col, 7, 0.28)
        a1, a2, a3 = link(pw, pq, OM), link(pq, pt, QC), link(pt, pw, TQ)
        t1 = Text("drives", font_size=TS, color=OM).move_to((pw + pq) / 2 + np.array([-1.0, 0.25, 0]))
        t2 = Text("can change", font_size=TS, color=QC).move_to((pq + pt) / 2 + np.array([1.25, 0.25, 0]))
        t3 = Text("drives", font_size=TS, color=TQ).move_to((pt + pw) / 2 + np.array([0, -0.45, 0]))
        txt = "In plain words, it is a loop. Omega drives the attitude. The attitude can change the torque. And the torque drives omega."
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eqs. (3.79d), (3.81)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(nw), FadeIn(nq), FadeIn(nt)], keep=[h], rt=1.0)
            for k, (ar, lb) in enumerate(((a1, t1), (a2, t2), (a3, t3))):
                self.at(t, T[k + 1][0])
                self.play(GrowArrow(ar), FadeIn(lb), run_time=1.2)

        # one derivative, computed
        ilab = MathTex(r"I = \mathrm{diag}(10,\ 15,\ 20)\ \mathrm{kg\,m^2}", font_size=MS).move_to([0, 2.25, 0])
        xc = colv(X0, d=2, font_size=MS).move_to([-2.4, -0.8, 0])
        xdc = colv(XD, d=4, font_size=MS).move_to([3.0, -0.8, 0])
        xl = MathTex(r"\mathbf x", font_size=MT).next_to(xc, UP, buff=0.2)
        xdl = MathTex(r"\dot{\mathbf x}", font_size=MT).next_to(xdc, UP, buff=0.2)
        mid = arrow2(xc.get_right() + 0.3 * RIGHT, xdc.get_left() + 0.3 * LEFT, GREY_B, 6, 0.24)
        top, bot = xc.get_top()[1] - 0.1, xc.get_bottom()[1] + 0.1
        ysplit = top - (top - bot) * 4 / 7
        xL = xc.get_left()[0]
        bq = Brace(Line([xL, top, 0], [xL, ysplit + 0.05, 0]), LEFT, buff=0.1, color=QC)
        bw = Brace(Line([xL, ysplit - 0.05, 0], [xL, bot, 0]), LEFT, buff=0.1, color=OM)
        lq = MathTex(r"\mathbf q", font_size=MS, color=QC).next_to(bq, LEFT, buff=0.15)
        lw = MathTex(r"\boldsymbol\omega", font_size=MS, color=OM).next_to(bw, LEFT, buff=0.15)
        txt = ("Let's compute one derivative. The moments of inertia are ten, fifteen and twenty. Start at the identity "
               "quaternion, with omega zero point four, zero point zero five, and minus zero point three. The first "
               "four rates are just half of omega, and a zero. The last three come from Euler's equations.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ilab)], keep=[h], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(xc), FadeIn(xl), FadeIn(bq), FadeIn(bw), FadeIn(lq), FadeIn(lw), run_time=1.5)
            self.at(t, T[3][0])
            self.play(GrowArrow(mid), FadeIn(xdl), FadeIn(xdc), run_time=1.5)
            self.at(t, T[4][0])
            self.play(Indicate(lw, color=OM, scale_factor=1.2), run_time=1.2)

    # ==================================================================
    # 2 · Inside one RK4 step
    # ==================================================================
    def ch_step(self):
        h = self.heading("2 · Inside one RK4 step")
        o = np.array([-5.6, -0.6, 0])
        curve, segs, dots, labs, P = self.stage_diagram(o, 4.4, 1.6)
        axis = arrow2([-6.2, -2.1, 0], [-0.5, -2.1, 0], GREY_B, 5, 0.2)
        ticks = VGroup()
        tl = VGroup()
        for tt, tex in ((0.0, r"t_0"), (0.5, r"t_0 + \tfrac{h}{2}"), (1.0, r"t_0 + h")):
            x = o[0] + 4.4 * tt
            ticks.add(Line([x, -2.2, 0], [x, -2.0, 0], color=GREY_B, stroke_width=5))
            tl.add(MathTex(tex, font_size=MS, color=GREY_B).move_to([x, -2.65, 0]))
        txt = ("Now step the whole state with Runge Kutta four. It evaluates the derivative four times. Once at the start, twice at "
               "the midpoint, and once at the end. Each time, it uses its own trial state.")
        with self.S(txt, cite="Vallado §8.5, p. 529, Eq. (8-6)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), Create(axis), FadeIn(ticks), FadeIn(tl), Create(curve)], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(dots[0]), Create(segs[0]), FadeIn(labs[0]), run_time=0.9)
            self.play(FadeIn(dots[1]), Create(segs[1]), FadeIn(labs[1]), run_time=0.9)
            self.play(FadeIn(dots[2]), Create(segs[2]), FadeIn(labs[2]), run_time=0.9)
            self.play(FadeIn(dots[3]), Create(segs[3]), FadeIn(labs[3]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(*[Indicate(d, color=WHITE, scale_factor=1.6) for d in dots[1:3]], run_time=1.2)

        tq = MathTex(r"\boldsymbol\tau(", r"t", r",\ \mathbf q,\ \boldsymbol\omega)", font_size=MT, color=TQ)
        tq.move_to([RX, 2.2, 0])
        tquest = MathTex(r"t = \;?", font_size=MT, color=OM).next_to(tq, DOWN, buff=0.3)
        with self.S("Before I show it. Your torque needs a time. Which time should it get?", tone="question") as t:
            self.seq(t, [([FadeIn(tq), FadeIn(tquest)], 1.2)])
        self.wait(PAUSE)

        # the orbit: where the spacecraft is at each stage time (step drawn large)
        ec = np.array([RX, -5.0, 0])
        earth = earth_cap(ec, 2.4, -3.05)
        orb = Arc(radius=4.3, start_angle=np.radians(62), angle=np.radians(56), arc_center=ec, color=GREY_B,
                  stroke_width=4)
        orb.audit_ok = True
        angs = [108.0, 90.0, 72.0]
        sp = [ec + 4.3 * np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0]) for a in angs]
        sats = VGroup(*[Square(0.3, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(p)
                        for p in sp])
        slab = VGroup(MathTex("1", font_size=MS, color=OM).next_to(sp[0], UP, buff=0.45),
                      MathTex("2,\\,3", font_size=MS, color=OM).next_to(sp[1], UP, buff=0.45),
                      MathTex("4", font_size=MS, color=OM).next_to(sp[2], UP, buff=0.45))
        big = Text("step drawn large", font_size=TS, color=GREY_B).move_to([RX, -2.0, 0])
        ans = MathTex(r"t = t_\text{stage},\ \ \mathbf x = \mathbf x_\text{stage}", font_size=MS, color=OM)
        ans.move_to(tquest)
        txt = ("The stage time, with the stage state. A gravity gradient torque depends on where the spacecraft is in "
               "its orbit. So at every stage, it sits at a different point. Hand your torque the start time instead, and "
               "that error shows up in your result.")
        with self.S(txt, cite="Vallado §8.5, p. 529, Eq. (8-6); M&C §3.3.6.1, p. 104, Eq. (3.155)") as t:
            T = self.sent_times(t, txt)
            self.play(ReplacementTransform(tquest, ans), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(earth), Create(orb), FadeIn(big), run_time=1.2)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(s) for s in sats], lag_ratio=0.4), FadeIn(slab), run_time=1.8)
            self.at(t, T[3][0])
            self.play(Indicate(slab[0], color=RED, scale_factor=1.3), run_time=1.2)

        qc = MathTex(r"\text{calls per step} = \;?", font_size=MS, color=OM).move_to([RX, 0.45, 0])
        with self.S("Time for a quick check. How many times does one step call your torque function?",
                    tone="question") as t:
            self.seq(t, [(FadeIn(qc), 1.0)])
        self.wait(QPAUSE)

        qa = MathTex(r"\text{calls per step} = 4", font_size=MS, color=OM).move_to(qc)
        norm = MathTex(r"\text{then}\quad \mathbf q \leftarrow \mathbf q / \|\mathbf q\|", font_size=MS,
                       color=QC).move_to([LX, 2.25, 0])
        with self.S("Four times, once for every stage.", cite="Vallado §8.5, p. 529, Eq. (8-6)") as t:
            self.seq(t, [(ReplacementTransform(qc, qa), 1.0),
                         (LaggedStart(*[Indicate(d, color=WHITE, scale_factor=1.6) for d in dots], lag_ratio=0.3), 1.4)])
            with self.key_after(t, "Every stage gets its own time and its own state. After the full step, normalize q, "
                                   "as in Module one.", cite="Vallado §8.5, p. 529, Eq. (8-6)") as t2:
                T2 = self.sent_times(t2, "Every stage gets its own time and its own state. After the full step, "
                                         "normalize q, as in Module one.", "key")
                self.play(Circumscribe(VGroup(ans), color=OM, stroke_width=5, buff=0.15), run_time=1.5)
                self.at(t2, T2[1][0])
                self.play(FadeIn(norm), run_time=1.0)

    # ==================================================================
    # 3 · Choosing the step
    # ==================================================================
    def ch_choose(self):
        h = self.heading("3 · Choosing the step")
        law = MathTex(r"\text{error} \approx C\,\Delta t^4", font_size=MT).move_to([LX, 2.0, 0])
        base_y = -2.0
        b1 = Rectangle(width=1.1, height=3.0, stroke_width=0, fill_color=TQ, fill_opacity=0.85)
        b1.move_to([LX - 1.3, base_y + 1.5, 0])
        b2 = Rectangle(width=1.1, height=3.0 / 16, stroke_width=0, fill_color=TQ, fill_opacity=0.85)
        b2.move_to([LX + 1.3, base_y + 3.0 / 32, 0])
        base = Line([LX - 2.4, base_y, 0], [LX + 2.4, base_y, 0], color=GREY_B, stroke_width=4)
        bl = VGroup(MathTex(r"\Delta t", font_size=MS).move_to([LX - 1.3, base_y - 0.45, 0]),
                    MathTex(r"\Delta t/2", font_size=MS).move_to([LX + 1.3, base_y - 0.45, 0]))
        d16 = MathTex(r"\div 16", font_size=MT, color=OM).move_to([LX + 1.3, base_y + 1.0, 0])
        txt = ("How big should the step be? Runge Kutta four has a global error of fourth order. So for a smooth problem and a small "
               "enough step, the error behaves like a constant, times the step to the fourth power. Halve the step, and the error drops by "
               "about sixteen.")
        with self.S(txt, cite="Vallado §8.5, p. 529") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h)], rt=0.8)
            self.at(t, T[2][0])
            self.play(Write(law), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(base), FadeIn(b1), FadeIn(bl[0]), run_time=0.9)
            self.play(FadeIn(b2), FadeIn(bl[1]), FadeIn(d16), run_time=0.9)

        # resolve the fastest motion (sampling picture)
        ox, oy, sx, sy = 0.7, -0.3, 0.55, 1.0
        sig = lambda tt: 0.85 * np.sin(0.55 * tt) + 0.4 * np.sin(4.2 * tt)
        ts = np.linspace(0, 10, 400)
        P = lambda tt: np.array([ox + sx * tt, oy + sy * sig(tt), 0])
        true = VMobject(stroke_color=WHITE, stroke_width=5).set_points_smoothly([P(tt) for tt in ts])
        coarse_t = np.arange(0, 10.01, 1.5)
        coarse = polyline([P(tt) for tt in coarse_t], TQ, 5)
        cdots = VGroup(*[Dot(P(tt), radius=0.09, color=TQ) for tt in coarse_t])
        true.audit_ok = coarse.audit_ok = True
        cap1 = Text("fast part missed", font_size=TS, color=TQ).move_to([RX, -2.2, 0])
        cap0 = Text("fastest motion sets the step", font_size=TS, color=GREY_B).move_to([RX, 2.2, 0])
        txt = ("The step must also resolve the fastest motion you want to track. Here a slow tumble carries a fast "
               "wobble. Large steps simply miss the wobble.")
        with self.S(txt, cite="Vallado §8.5.1, p. 536") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(cap0), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(true), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Create(coarse), FadeIn(cdots), FadeIn(cap1), run_time=1.5)

        # stability: pure oscillation
        c1 = np.array([LX, -0.3, 0])
        s1 = 2.0
        circ = Circle(s1, color=GREY_B, stroke_width=5).move_to(c1)
        cax = VGroup(DashedLine(c1 + 2.3 * LEFT, c1 + 2.3 * RIGHT, color=GREY_D, stroke_width=4, dash_length=0.1),
                     DashedLine(c1 + 2.3 * DOWN, c1 + 2.3 * UP, color=GREY_D, stroke_width=4, dash_length=0.1))
        for x in cax:
            x.audit_ok = True
        circ.audit_ok = True
        ctxt = Text("exact: stays on the circle", font_size=TS, color=GREY_B).move_to([LX, 2.55, 0])
        q2 = Text("about 6 steps per turn", font_size=TS, color=OM).move_to([LX, -3.0 + 0.15, 0])
        with self.S("Before I show it. A pure oscillation, with a fairly large step. What does Runge Kutta do to its energy?",
                    tone="question") as t:
            self.swap([FadeIn(cax), Create(circ), FadeIn(ctxt), FadeIn(q2)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        pin = [c1 + s1 * np.array([y[0], y[1], 0]) for y in OSC_IN]
        # dots only (no joining line): 60 points, about 57 degrees apart, would draw a web
        cols = color_gradient([OM, ORANGE], len(pin))
        sdots = VGroup(*[Dot(p, radius=0.075, color=cc) for p, cc in zip(pin, cols)])
        spiral = DashedVMobject(Circle(s1 * R_IN[-1], color=ORANGE, stroke_width=4).move_to(c1), num_dashes=40)
        spiral.audit_ok = True
        inl = Text("RK4: slowly inward", font_size=TS, color=OM).move_to([LX, -3.0 + 0.15, 0])
        txt = ("Let's compute it. The exact motion stays on the circle. Runge Kutta spirals slowly inward. It loses energy, a "
               "little in every step.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in sdots], lag_ratio=0.6), FadeOut(q2), run_time=3.5)
            self.play(Create(spiral), run_time=0.8)
            self.play(FadeIn(inl), run_time=0.8)

        c2 = np.array([RX, 0.0, 0])
        s2 = 2.4 / R_OUT[-1]
        circ2 = Circle(s2, color=GREY_B, stroke_width=5).move_to(c2)
        circ2.audit_ok = True
        pout = [c2 + s2 * np.array([y[0], y[1], 0]) for y in OSC_OUT]
        sp2 = polyline(pout, TQ, 5)
        sp2.audit_ok = True
        sd2 = VGroup(*[Dot(p, radius=0.09, color=TQ) for p in pout])
        out_l = Text("step too large: grows", font_size=TS, color=TQ).move_to([RX, 2.55, 0])
        d8 = Text("the factor: derivation D8", font_size=TS, color=GREY_B).move_to([RX, -3.0 + 0.15, 0])
        txt = ("For this test, each step multiplies the state by a fixed factor. Its formula is derivation D eight. The "
               "method is stable while that factor has a magnitude of at most one. Make the step too large, and the "
               "factor exceeds one. Then the solution grows.")
        with self.S(txt, cite="Doehring et al. 2024, §2.2, p. 4, Eq. (2.7)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(d8), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(circ2), FadeIn(out_l), run_time=1.0)
            self.play(Create(sp2, rate_func=linear), FadeIn(sd2, lag_ratio=0.5), run_time=2.0)

        # step doubling
        y0 = 0.3
        line = Line([-5.6, y0, 0], [5.6, y0, 0], color=GREY_B, stroke_width=5)
        pa, pb = np.array([2.8, y0, 0]), np.array([-1.6, y0, 0])
        ma = VGroup(Line(pa + 0.3 * DOWN, pa + 0.3 * UP, color=TQ, stroke_width=7),
                    MathTex(r"x(\Delta t)", font_size=MS, color=TQ).move_to(pa + 0.85 * UP))
        mb = VGroup(Line(pb + 0.3 * DOWN, pb + 0.3 * UP, color=OM, stroke_width=7),
                    MathTex(r"x(\Delta t/2)", font_size=MS, color=OM).move_to(pb + 0.85 * UP))
        br = BraceBetweenPoints(pb + 0.35 * DOWN, pa + 0.35 * DOWN, DOWN, color=WHITE)
        brl = Text("difference: you know it", font_size=TS).next_to(br, DOWN, buff=0.2)
        unk = Text("true value: unknown", font_size=TS, color=GREY_B).move_to([0, 2.2, 0])
        fac = Text("error of the finer run: derive the factor (lesson)", font_size=TS, color=GREY_B).move_to([0, -2.4, 0])
        txt = ("So how do you measure the error? Run the same case twice. Use your step once, and half of it once. This is the "
               "classic way to check the step of a Runge Kutta method. You never know the true answer. But with the "
               "error model, the difference of the two runs gives you the error of the finer one.")
        with self.S(txt, cite="Fehlberg 1968, Introduction, pp. 1–2; Fehlberg 1969, p. 16") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(line)], keep=[h], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ma), run_time=0.9)
            self.play(FadeIn(mb), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(unk), run_time=1.0)
            self.at(t, T[5][0])
            self.play(GrowFromCenter(br), FadeIn(brl), run_time=1.2)
            self.play(FadeIn(fac), run_time=1.0)

        emb = VGroup(Text("embedded Runge-Kutta methods:", font_size=TX),
                     Text("two orders in every step,", font_size=TX),
                     Text("step adapts to their difference", font_size=TX)).arrange(DOWN, buff=0.25)
        emb.move_to([0, 1.2, 0])
        fixed = Text("this course: a fixed step, chosen by a study", font_size=TX, color=OM).move_to([0, -1.3, 0])
        txt = ("Embedded Runge Kutta methods do a similar check inside every step. They compute two "
               "results of different order, and adjust the step from their difference. This course uses a fixed step, "
               "so you choose it with a study like this one.")
        with self.S(txt, cite="Vallado §8.5, pp. 530–531; §8.5.1, p. 536") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(emb[0])], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(emb[1:]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(fixed), run_time=1.0)
            with self.key_after(t, "Measure the error, instead of assuming it. Halve the step, and compare.",
                                cite="Fehlberg 1969, p. 16") as t2:
                self.seq(t2, [(Circumscribe(fixed, color=OM, stroke_width=5, buff=0.15), 1.8)])

    # ==================================================================
    # 4 · Drift: a free health check
    # ==================================================================
    def lg(self, dt, val):
        x = -4.6 + 2.3 * np.log2(dt / 0.1)
        y = -2.1 + 1.05 * (np.log10(val) + 8)
        return np.array([x, y, 0.0])

    def ch_drift(self):
        h = self.heading("4 · Drift: a free health check")
        c = np.array([LX, -0.4, 0])
        box = Rectangle(width=2.4, height=1.2, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1).move_to(c)
        box.audit_ok = True
        Ha = arrow2(c, c + np.array([1.2, 2.4, 0]), HC, 9, 0.3)
        Hl = MathTex(r"\mathbf H_N", font_size=MT, color=HC).next_to(Ha.get_end(), RIGHT, buff=0.15)
        Ha.audit_ok = True
        f1 = MathTex(r"T = \text{const}", font_size=MT).move_to([RX, 1.6, 0])
        f2 = MathTex(r"\mathbf H_N = A(\mathbf q)^T I\boldsymbol\omega = \text{const}", font_size=MT, color=HC)
        f2.move_to([RX, 0.5, 0])
        tf = Text("no torque, exact motion", font_size=TS, color=GREY_B).move_to([RX, 2.5, 0])
        txt = ("Without torque, the exact motion keeps two things constant. The kinetic energy, and the angular "
               "momentum vector, seen in the inertial frame. Your numerical solution does not keep them exactly.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eqs. (3.77), (3.79b)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(box), FadeIn(tf)], rt=1.0)
            self.play(Rotate(box, angle=0.5 * PI, about_point=c), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(f1), GrowArrow(Ha), FadeIn(Hl), Rotate(box, angle=0.5 * PI, about_point=c), run_time=1.5)
            self.play(FadeIn(f2), Rotate(box, angle=0.4 * PI, about_point=c), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Rotate(box, angle=0.4 * PI, about_point=c), Ha.animate.rotate(0.05, about_point=c),
                      Hl.animate.shift(0.12 * LEFT), run_time=1.5)

        dH = MathTex(r"\delta H = \max_k \frac{\|\mathbf H_N(t_k) - \mathbf H_N(t_0)\|}{\|\mathbf H_N(t_0)\|}",
                     font_size=MS).move_to([RX, -1.6, 0])
        txt = ("So measure how far they wander. The drift of H is the largest change of H in N, divided by its starting "
               "size. It needs no reference solution at all.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Write(dH), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Circumscribe(dH, color=HC, stroke_width=5, buff=0.1), run_time=1.5)

        # log-log axes
        x0, x1 = self.lg(0.1, 1e-8)[0] - 0.4, self.lg(0.4, 1e-8)[0] + 0.5
        yb, yt = self.lg(0.1, 1e-8)[1] - 0.15, self.lg(0.1, 1e-4)[1] + 0.2
        ax = VGroup(Line([x0, yb, 0], [x1, yb, 0], color=GREY_B, stroke_width=4),
                    Line([x0, yb, 0], [x0, yt, 0], color=GREY_B, stroke_width=4))
        tk = VGroup()
        for e in (-8, -6, -4):
            y = self.lg(0.1, 10.0 ** e)[1]
            tk.add(Line([x0 - 0.1, y, 0], [x0 + 0.1, y, 0], color=GREY_B, stroke_width=4),
                   MathTex(rf"10^{{{e}}}", font_size=MS, color=GREY_B).move_to([x0 - 0.75, y, 0]))
        for d in DTS:
            x = self.lg(d, 1e-8)[0]
            tk.add(Line([x, yb - 0.1, 0], [x, yb + 0.1, 0], color=GREY_B, stroke_width=4),
                   MathTex(f"{d:g}", font_size=MS, color=GREY_B).move_to([x, yb - 0.45, 0]))
        axl = VGroup(MathTex(r"\Delta t\ (\mathrm{s})", font_size=MS, color=GREY_B).move_to([x1 + 1.0, yb - 0.45, 0]),
                     MathTex(r"\delta H", font_size=MS, color=HC).move_to([x0 + 0.55, yt + 0.05, 0]))
        ex = Text("tumbling body, 120 s", font_size=TS, color=GREY_B).move_to([3.6, 2.45, 0])
        with self.S("Before I show it. You cut the step in half. How much smaller does the drift get?",
                    tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(tk), FadeIn(axl), FadeIn(ex)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        pts = [self.lg(d, v) for d, v in zip(DTS, DRIFT)]
        dline = polyline(pts[::-1], HC, 6)
        dline.audit_ok = True
        pdots = VGroup(*[Dot(p, radius=0.11, color=HC) for p in pts])
        vals = VGroup(*[MathTex(rf"{d:g}\,\mathrm{{s}}:\ \ {sci(v)}", font_size=MS) for d, v in zip(DTS, DRIFT)])
        vals.arrange(DOWN, aligned_edge=RIGHT, buff=0.55).move_to([4.6, 0.6, 0])
        rats = VGroup(*[MathTex(rf"\div {r:.1f}", font_size=MS, color=OM) for r in RATIO])
        for k, r in enumerate(rats):
            r.move_to([vals.get_left()[0] - 0.9, (vals[k].get_y() + vals[k + 1].get_y()) / 2, 0])
        txt = ("Let's compute it. Take a tumbling body with moments ten, fifteen and twenty, and run it for two "
               "minutes. At a step of "
               "zero point four seconds, the drift is about five in a million. Each halving divides it by about "
               "sixteen. That is fourth order, as promised.")
        with self.S(txt, cite="Vallado §8.5, p. 529") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[2][0])
            self.play(FadeIn(pdots[0]), FadeIn(vals[0]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(pdots[1]), FadeIn(vals[1]), FadeIn(rats[0]), run_time=1.0)
            self.play(FadeIn(pdots[2]), FadeIn(vals[2]), FadeIn(rats[1]), Create(dline), run_time=1.2)

        bpts = [self.lg(d, v) for d, v in zip(DTS, DRIFT_BUG)]
        bline = polyline(bpts[::-1], TQ, 6)
        bline.audit_ok = True
        bdots = VGroup(*[Dot(p, radius=0.11, color=TQ) for p in bpts])
        blab = Text("with a stray torque", font_size=TS, color=TQ).move_to(bpts[1] + 0.55 * UP)
        mdl = VGroup(Text("flat drift: a model error", font_size=TS, color=TQ),
                     Text("sign? frame of I? torque?", font_size=TS, color=TQ)).arrange(DOWN, buff=0.15)
        mdl.move_to([3.9, -1.6, 0])
        txt = ("Here is the trap. Add a tiny torque that should not be there, say from a bug. Now the drift no longer "
               "shrinks with the step. Such a drift does not come from the step size. Look for an error in the model, "
               "such as a wrong sign, or a wrong frame for the inertia.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58); Vallado §8.5, p. 529") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Create(bline), FadeIn(bdots), FadeIn(blab), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(mdl), run_time=1.2)
            with self.key_after(t, "Drift is a free health check. With Runge Kutta four, it should fall at least about "
                                   "sixteen fold per halving, once the step is small.", cite="Vallado §8.5, p. 529") as t2:
                self.seq(t2, [(Circumscribe(VGroup(pdots, dline), color=HC, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 5 · The gravity-gradient torque
    # ==================================================================
    def ch_gg(self):
        h = self.heading("5 · The gravity-gradient torque")
        cm = np.array([LX + 0.3, 0.15, 0])
        earth = earth_cap([LX + 0.3, -5.2, 0], 2.6, -3.05)
        elab = Text("Earth", font_size=TS).move_to([LX + 0.3, -2.85, 0])
        db = self.dumbbell(cm, TILT)
        u = np.array([np.sin(np.radians(TILT)), -np.cos(np.radians(TILT)), 0])
        pn, pf = cm + 1.45 * u, cm - 1.45 * u
        gn = arrow2(pn + 0.25 * DOWN, pn + 1.1 * DOWN, NC, 7, 0.24)
        gf = arrow2(pf + 0.25 * DOWN, pf + 0.85 * DOWN, NC, 7, 0.24)
        gn.audit_ok = gf.audit_ok = True
        nts = Text("forces not to scale", font_size=TS, color=GREY_B).move_to([LX, 2.5, 0])
        txt = ("Now a real torque. Gravity weakens with distance, as one over r squared. So it pulls a little harder on "
               "the near end of a spacecraft than on the far end. Any body that is not symmetric feels a torque from "
               "this.")
        with self.S(txt, cite="M&C §3.3.6.1, pp. 103–104, Eq. (3.153)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(elab), FadeIn(db)], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(gn), GrowArrow(gf), FadeIn(nts), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(db, color=WHITE, scale_factor=1.05), run_time=1.2)

        form = MathTex(r"\boldsymbol\tau_{gg} = \frac{3\mu}{R^3}\,\hat{\mathbf n}\times\left(I\,\hat{\mathbf n}\right)",
                       font_size=MT).move_to([RX, 1.9, 0])
        form[0][0:4].set_color(TQ)
        leg = VGroup(Text("R: orbit radius", font_size=TS),
                     Text("n: unit nadir vector, in B", font_size=TS, color=NC)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        leg.move_to([RX, 0.35, 0])
        d7 = Text("its components: derivation D7", font_size=TS, color=GREY_B).move_to([RX, -0.8, 0])
        nad = DashedLine(cm + 0.2 * DOWN, cm + 2.6 * DOWN, color=NC, stroke_width=5, dash_length=0.12)
        nad.audit_ok = True
        nl = MathTex(r"\hat{\mathbf n}", font_size=MS, color=NC).move_to(cm + np.array([-0.45, -2.1, 0]))
        txt = ("Expand gravity to first order across the body, for a spherical Earth. The torque is three mu over R "
               "cubed, times n cross I n. Here, R is the orbit radius, and n is the unit nadir vector, in body "
               "components.")
        with self.S(txt, cite="M&C §3.3.6.1, p. 104, Eq. (3.155)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(gn), FadeOut(gf), FadeOut(nts), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Write(form), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(leg), Create(nad), FadeIn(nl), run_time=1.2)
            self.play(FadeIn(d7), run_time=0.8)

        arc = Arc(radius=1.9, start_angle=-PI / 2, angle=np.radians(TILT), arc_center=cm, color=OM, stroke_width=5)
        arc.audit_ok = True
        al = MathTex(r"20^\circ", font_size=MS, color=OM).move_to(cm + 2.3 * np.array([np.sin(np.radians(10)),
                                                                                      -np.cos(np.radians(10)), 0])
                                                                + np.array([0.15, 0.0, 0]))
        b3l = MathTex(r"\mathbf b_3", font_size=MS).move_to(pn + np.array([0.55, 0.1, 0]))
        b2s = VGroup(Circle(0.16, color=WHITE, stroke_width=4).move_to(cm + np.array([-1.05, 0.55, 0])),
                     Dot(cm + np.array([-1.05, 0.55, 0]), radius=0.05, color=WHITE))
        b2l = MathTex(r"\mathbf b_2", font_size=MS).next_to(b2s, LEFT, buff=0.12)
        wq = Text("which way?", font_size=TX, color=OM).move_to([RX, -1.9, 0])
        with self.S("Before I show it. The long axis is tilted twenty degrees. Which way does the torque turn it?",
                    tone="question") as t:
            self.seq(t, [([Create(arc), FadeIn(al), FadeIn(b3l), FadeIn(b2s), FadeIn(b2l)], 1.2), (FadeIn(wq), 0.8)])
        self.wait(PAUSE)

        ivals = MathTex(r"I = \mathrm{diag}(140,\,160,\,40)", font_size=MS).move_to([2.85, 0.6, 0])
        nrow = MathTex(r"\hat{\mathbf n}_B = (" + ",\\ ".join(f"{r1(v, 2):.2f}" for v in N_B) + ")", font_size=MS,
                       color=NC).move_to([2.85, -0.35, 0])
        trow = VGroup(MathTex(r"\boldsymbol\tau =", font_size=MS, color=TQ),
                      colv(TAU_G * 1e6, d=0, font_size=MS, color=TQ),
                      MathTex(r"\mu\mathrm{N\,m}", font_size=MS, color=TQ)).arrange(RIGHT, buff=0.2)
        trow.move_to([2.85, -1.95, 0])
        alt = Text("500 km altitude", font_size=TS, color=GREY_B).move_to([LX, 2.5, 0])
        turn = curved(cm, 1.95, -PI / 2 + np.radians(TILT) + 0.03, -PI / 2 + 0.06, TQ, 7, 0.26)
        txt = ("Let's compute it, at five hundred kilometers. The moments are one hundred forty, one hundred sixty and "
               "forty, and the small one belongs to b three, the long axis. The torque is about minus one hundred "
               "eighteen micro newton meters, about b two. It turns b three back toward the Earth.")
        with self.S(txt, cite="Vallado §1.3.5, p. 31") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(alt), FadeIn(ivals)], keep=[h, earth, elab, db, form, nad, nl, arc, al, b3l, b2s, b2l],
                      rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nrow), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(trow), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeOut(arc), FadeOut(al), run_time=0.5)
            self.play(Create(turn), run_time=1.5)

        rule = VGroup(Text("minimum axis turns", font_size=TX, color=OM),
                      Text("toward the nadir", font_size=TX, color=OM)).arrange(DOWN, buff=0.15).move_to([RX, -0.5, 0])
        boom = VGroup(Text("gravity-gradient booms", font_size=TS, color=GREY_B),
                      Text("use this, passively", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        boom.move_to([RX, -2.2, 0])
        zero = MathTex(r"\text{tilt } 0:\ \ \boldsymbol\tau = \mathbf 0", font_size=MS, color=NC).move_to([RX, 0.7, 0])
        txt = ("At zero tilt, the nadir lies along a principal axis, and the torque is zero. In general, the torque "
               "tends to align the axis of minimum inertia with the nadir. Gravity gradient booms with a tip mass use "
               "this for passive stabilization.")
        with self.S(txt, cite="M&C §3.3.6.1, pp. 104–105") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(zero)], keep=[h, earth, elab, db, form, nad, nl, b2s, b2l, b3l], rt=1.0)
            # clockwise, from 20 degrees to tilt 0 (b3 along the nadir)
            self.play(Rotate(db, angle=-np.radians(TILT), about_point=cm),
                      b3l.animate.move_to(cm + 1.45 * DOWN + np.array([0.8, 0.1, 0])), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rule), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(boom), run_time=1.0)

        k1 = MathTex(r"\frac{3\mu}{R^3} = 3n^2", font_size=MT).move_to([RX, 0.4, 0])
        k1c = Text("n: mean motion (circular)", font_size=TS, color=GREY_B).next_to(k1, DOWN, buff=0.25)
        k2 = MathTex(rf"\approx {sci(K_GG)}\ \mathrm{{s^{{-2}}}}\ \ (500\ \mathrm{{km}})", font_size=MS).move_to([RX, -1.3, 0])
        k3 = MathTex(r"\Delta I = 100:\ \ |\boldsymbol\tau| \sim 10^{-4}\ \mathrm{N\,m}", font_size=MS,
                     color=TQ).move_to([RX, -2.45, 0])
        txt = ("How strong is this torque? It shrinks as one over R cubed. In a circular orbit, three mu over R cubed "
               "equals three times the mean motion squared.")
        with self.S(txt, cite="M&C §3.3.6.1, p. 104; §3.3.8, p. 114, Eqs. (3.180), (3.181)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(k1)], keep=[h, earth, elab, db, form, nad, nl, b2s, b2l, b3l], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(k1c), run_time=1.0)

        txt = ("For five hundred kilometers, the value is about three point seven millionths per second squared. Take "
               "inertia differences of one hundred. Then the torque is at most of order one ten thousandth of a newton "
               "meter.")
        with self.S(txt, cite="Vallado §1.3.5, p. 31") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(k2), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(k3), run_time=1.0)

        spin = Ellipse(width=1.6, height=0.45, color=OM, stroke_width=6).move_to(cm + 1.95 * UP)
        spin = DashedVMobject(spin, num_dashes=18)
        for x in spin:
            x.audit_ok = True
        sq = VGroup(Text("spin about the nadir:", font_size=TX, color=OM),
                    Text("can the torque stop it?", font_size=TX, color=OM)).arrange(DOWN, buff=0.15)
        sq.move_to([RX, 0.2, 0])
        with self.S("Time for a quick check. The body spins about the nadir vector. Can this torque stop it?",
                    tone="question") as t:
            self.swap([FadeIn(spin), FadeIn(sq)], keep=[h, earth, elab, db, form, nad, nl, b2s, b2l, b3l], rt=1.2)
        self.wait(QPAUSE)

        perp = MathTex(r"\boldsymbol\tau \perp \hat{\mathbf n}", font_size=64, color=TQ).move_to([RX, -1.5, 0])
        txt = "No. The torque is always perpendicular to n. So it gives no stability about the nadir vector."
        with self.S(txt, cite="M&C §3.3.6.1, pp. 104–105") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(perp), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(spin, color=RED, scale_factor=1.1), run_time=1.2)
            with self.key_after(t, "The gravity gradient torque turns the axis of minimum inertia toward the Earth. "
                                   "About the nadir itself, you need some other control.",
                                cite="M&C §3.3.6.1, p. 105") as t2:
                self.seq(t2, [(Circumscribe(db, color=OM, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 3), CY1 - ch * (i // 3 + 1)) for i in range(5)]
        cells[3] = (-3.3 - cw / 2, cells[3][1])                           # row 2 spread wide: captions apart
        cells[4] = (3.3 - cw / 2, cells[4][1])
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
                self.mark_small(mob)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: the loop
        c = mid(0)
        pw, pq, pt = c + np.array([-1.2, -0.55, 0]), c + np.array([0, 0.7, 0]), c + np.array([1.2, -0.55, 0])
        g = VGroup(MathTex(r"\boldsymbol\omega", font_size=MS, color=OM).move_to(pw),
                   MathTex(r"\mathbf q", font_size=MS, color=QC).move_to(pq),
                   MathTex(r"\boldsymbol\tau", font_size=MS, color=TQ).move_to(pt))
        for a, b, col in ((pw, pq, OM), (pq, pt, QC), (pt, pw, TQ)):
            d = (b - a) / np.linalg.norm(b - a)
            g.add(arrow2(a + 0.35 * d, b - 0.35 * d, col, 5, 0.18))
        out.append(VGroup(g, cap(0, Text("7-number state", font_size=TS))))
        # 2: four stages
        c = mid(1)
        g = VGroup(Line(c + np.array([-1.5, -0.6, 0]), c + np.array([1.5, -0.6, 0]), color=GREY_B, stroke_width=4))
        for x, y in ((-1.2, -0.1), (0.0, 0.45), (0.0, -0.05), (1.2, 0.6)):
            g.add(Dot(c + np.array([x, y, 0]), radius=0.1, color=OM))
        out.append(VGroup(g, cap(1, Text("stage time and state", font_size=TS))))
        # 3: error bars, step and half step (as in chapter 3)
        c = mid(2)
        g = VGroup(Line(c + np.array([-1.1, -0.7, 0]), c + np.array([1.1, -0.7, 0]), color=GREY_B, stroke_width=4),
                   Rectangle(width=0.6, height=1.4, stroke_width=0, fill_color=TQ, fill_opacity=0.85)
                   .move_to(c + np.array([-0.5, 0.0, 0])),
                   Rectangle(width=0.6, height=1.4 / 16, stroke_width=0, fill_color=TQ, fill_opacity=0.85)
                   .move_to(c + np.array([0.5, -0.7 + 1.4 / 32, 0])),
                   MathTex(r"\div 16", font_size=MS, color=OM).move_to(c + np.array([0.6, 0.0, 0])))
        out.append(VGroup(g, cap(2, MathTex(r"\text{error}\approx C\,\Delta t^4", font_size=MS))))
        # 4: drift line
        c = mid(3)
        g = VGroup(Line(c + np.array([-1.3, -0.7, 0]), c + np.array([1.3, -0.7, 0]), color=GREY_B, stroke_width=4),
                   Line(c + np.array([-1.3, -0.7, 0]), c + np.array([-1.3, 0.8, 0]), color=GREY_B, stroke_width=4),
                   polyline([c + np.array([-1.0, -0.55, 0]), c + np.array([1.1, 0.65, 0])], HC, 6))
        out.append(VGroup(g, cap(3, MathTex(r"\delta H:\ \div 16\ \text{per halving}", font_size=MS))))
        # 5: gravity gradient
        c = mid(4) + 0.1 * UP
        nd = DashedLine(c + 0.9 * DOWN, c + 1.2 * DOWN, color=NC, stroke_width=5, dash_length=0.08)
        nd.audit_ok = True
        g = VGroup(self.dumbbell(c + 0.15 * UP, 0.0, L=0.75, r=0.14), nd)
        out.append(VGroup(g, cap(4, Text("minimum axis to nadir", font_size=TS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        # one key block (two key blocks in a row leave a 1.4 s gap between them)
        txt = ("q and omega form one state. Every Runge Kutta stage gets its own time and its own state. The error falls about "
               "sixteen fold per halving, once the step is small enough. And drift is a free health check. Gravity "
               "gradient turns the axis of minimum inertia toward the Earth.")
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eqs. (3.79d), (3.81); Vallado §8.5, p. 529, Eq. (8-6); "
                              "M&C §3.3.6.1, p. 105", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=OM, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=OM),
                     Text("drift vs step  ·  D7, D8  ·  gnclab check m02.L4", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Plot the drift against the step, and write down the slope you "
                    "expect first. Then derive D seven and D eight on paper, and run the lesson check. See you in the "
                    "module project.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
