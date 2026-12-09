"""m01.L2 - Euler angles and gimbal lock (animated lecture).

Built on the approved L1 lecture (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in L1):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show the multiplied-out 3-2-1 matrix
(derivation D2), the inverse rate map (derivation D3) or which elements give
the angles back (drills). It points to them instead. Reference matrices are
checked against scipy here, not written out.

Course conventions (M&C): passive attitude matrix, r_B = A_BN r_N,
A_BN = R1(phi) R2(theta) R3(psi) with yaw psi, pitch theta, roll phi.
Every cited narration block is listed in L2_euler_angles.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.spatial.transform import Rotation as _Rot

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 col_vector, course_map, matrix_tex)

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


GREYN = GREY_B                    # reference frame N
C1, C2, C3 = RED, GREEN, BLUE     # axes 1, 2, 3 (roll, pitch, yaw)
VEC = YELLOW                      # vectors, highlights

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

def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skew(e):
    return np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]], float)


def A_ax(e, th):
    """M&C Eq. (2.108)."""
    e = unit(e)
    return np.cos(th) * np.eye(3) - np.sin(th) * skew(e) + (1 - np.cos(th)) * np.outer(e, e)


def R1(a):
    return A_ax([1, 0, 0], a)


def R2(a):
    return A_ax([0, 1, 0], a)


def R3(a):
    return A_ax([0, 0, 1], a)


def A321(psi, th, ph):
    """A_BN = R1(roll) R2(pitch) R3(yaw), first turn on the right (M&C Eq. 2.164, renamed)."""
    return R1(ph) @ R2(th) @ R3(psi)


# M&C Eq. (2.164), middle line: the three elementary factors
assert np.allclose(R3(0.3), [[np.cos(0.3), np.sin(0.3), 0], [-np.sin(0.3), np.cos(0.3), 0], [0, 0, 1]])
assert np.allclose(R2(0.3), [[np.cos(0.3), 0, -np.sin(0.3)], [0, 1, 0], [np.sin(0.3), 0, np.cos(0.3)]])
assert np.allclose(R1(0.3), [[1, 0, 0], [0, np.cos(0.3), np.sin(0.3)], [0, -np.sin(0.3), np.cos(0.3)]])
# the same 3-2-1 attitude from an independent library (passive matrix = transpose of scipy's active one)
for _a in [(40, 30, 20), (-120, 70, 150), (10, -80, -30)]:
    assert np.allclose(A321(*np.radians(_a)), _Rot.from_euler("ZYX", _a, degrees=True).as_matrix().T)


def r2(x, nd=2):
    return float(np.round(x, nd)) + 0.0


# chapter 1: yaw 40, pitch 30, roll 20 (deg); r_N from lesson 1
PSI, TH, PH = 40 * DEGREES, 30 * DEGREES, 20 * DEGREES
A_EX = A321(PSI, TH, PH)
R_N = np.array([0.60, 0.80, 0.90])
R_1 = R3(PSI) @ R_N
R_2 = R2(TH) @ R_1
R_B = R1(PH) @ R_2
assert np.allclose(R_B, A_EX @ R_N)
assert np.allclose(np.round(R_1, 2), [0.97, 0.23, 0.90])
assert np.allclose(np.round(R_2, 2), [0.39, 0.23, 1.27])
assert np.allclose(np.round(R_B, 2), [0.39, 0.65, 1.11])
A_123 = R3(PSI) @ R2(TH) @ R1(PH)             # roll first, yaw last (the 1-2-3 sequence)
assert np.linalg.norm(A_123[0] - A_EX[0]) > 0.3  # b1 clearly elsewhere

# chapter 2: atan2 versus arctan(y/x)
Y1, X1 = np.sin(150 * DEGREES), np.cos(150 * DEGREES)
assert (r2(Y1), r2(X1)) == (0.5, -0.87)
assert round(np.degrees(np.arctan(Y1 / X1))) == -30 and round(np.degrees(np.arctan2(Y1, X1))) == 150
Y2, X2 = np.sin(-150 * DEGREES), np.cos(-150 * DEGREES)
assert (r2(Y2), r2(X2)) == (-0.5, -0.87)
assert round(np.degrees(np.arctan(Y2 / X2))) == 30 and round(np.degrees(np.arctan2(Y2, X2))) == -150


# chapter 3: the rate map omega = M [psi_dot, theta_dot, phi_dot]^T (lesson / M&C Eq. 3.34, renamed)
def M_rates(th, ph):
    e = np.eye(3)
    return np.column_stack([R1(ph) @ R2(th) @ e[2], R1(ph) @ e[1], e[0]])


YAW_B = M_rates(TH, PH) @ [1.0, 0, 0]              # pure yaw rate, 1 deg/s
assert np.allclose(YAW_B, A_EX[:, 2])               # = third column of A_BN = n3 in B
assert np.allclose(np.round(YAW_B, 2), [-0.50, 0.30, 0.81])
for _t in np.radians([0, 30, 60, 80, 89]):
    assert abs(abs(np.linalg.det(M_rates(_t, PH))) - abs(np.cos(_t))) < 1e-12   # |det M| = |cos theta|

# chapter 4: fixed body rate, pitch rising (deg/s); computed by solving M x = omega
W_FIX = np.array([0.3, 0.4, 0.5])


def yaw_rate(th_deg):
    return np.linalg.solve(M_rates(np.radians(th_deg), PH), W_FIX)[0]


RATE_PTS = {60: yaw_rate(60), 80: yaw_rate(80), 89: yaw_rate(89)}
assert (r2(RATE_PTS[60], 1), r2(RATE_PTS[80], 1), round(RATE_PTS[89])) == (1.2, 3.5, 35)
assert abs(yaw_rate(0)) < 1.0                        # "under one degree per second" at zero pitch
assert abs(yaw_rate(89.0) * np.cos(np.radians(89.0)) - yaw_rate(60) * np.cos(np.radians(60))) < 1e-9  # ~ 1/cos
# lock: at pitch 90 the roll axis b1 lies on the yaw axis line (n3)
assert np.allclose(A321(PSI, PI / 2, PH)[0], [0, 0, -1])


# ----------------------------------------------------------------------------
# number formats
# ----------------------------------------------------------------------------

def fnum(x, d=2):
    x = r2(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=2, **kw):
    body = r" \\ ".join(fnum(v, d) for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", **kw)


# ----------------------------------------------------------------------------
# orthographic 3-D projection (as in L1)
# ----------------------------------------------------------------------------

class View:
    def __init__(self, az=40, el=20):
        self.az, self.el = az * DEGREES, el * DEGREES
        self.s, self.o = 1.0, np.zeros(3)

    def raw(self, v):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        v = np.asarray(v, float)
        return np.array([-sa * v[0] + ca * v[1], -se * ca * v[0] - se * sa * v[1] + ce * v[2], 0.0])

    def p(self, v):
        return self.o + self.s * self.raw(v)

    def fit(self, pts, box, pad=0.6, smax=3.0):
        P = np.array([self.raw(v) for v in pts])
        w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        bw, bh = box[1] - box[0] - 2 * pad, box[3] - box[2] - 2 * pad
        self.s = min(bw / max(w, 1e-6), bh / max(h, 1e-6), smax)
        c = (P.min(0) + P.max(0)) / 2
        self.o = center_of(box) - self.s * c
        return self


def arrow2(a, b, color, sw=SW, tip=0.24, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.linalg.norm(b - a) < 0.05:
        b = a + 0.05 * RIGHT
    ar = Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
               max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40)
    if opacity < 1:
        ar.set_opacity(opacity)
    return ar


def place_label(lab, tip, d, gap=0.1):
    n = np.linalg.norm(d[:2])
    d = d / n if n > 1e-3 else UP
    r = 0.5 * (lab.width * abs(d[0]) + lab.height * abs(d[1]))
    lab.move_to(tip + d * (gap + r))


class Vec3(VGroup):
    def __init__(self, view, getv, color, label=None, size=MS, sw=SW, tip=0.24, opacity=1.0,
                 loff=(0, 0, 0), base=None, live=True, text=False):
        super().__init__()
        self.view, self.getv, self.col, self.sw, self.tip, self.op = view, getv, color, sw, tip, opacity
        self.base = base or (lambda: np.zeros(3))
        self.loff = np.array(loff, float)
        self.arrow = arrow2(ORIGIN, RIGHT, color, opacity=opacity)
        self.add(self.arrow)
        if label:
            self.lab = Text(label, font_size=TS, color=color) if text else MathTex(label, font_size=size, color=color)
            self.add(self.lab)
        else:
            self.lab = None
        self.refresh()
        if live:
            self.add_updater(lambda m: m.refresh())

    def refresh(self):
        b0 = np.asarray(self.base(), float)
        v = np.asarray(self.getv(), float)
        a, b = self.view.p(b0), self.view.p(b0 + v)
        op = float(self.arrow.get_stroke_opacity())
        self.arrow.become(arrow2(a, b, self.col, self.sw, self.tip))
        self.arrow.set_opacity(op)
        if self.lab is not None:
            place_label(self.lab, b, b - a)
            self.lab.shift(self.loff)
        return self


def frame3(view, getR, labels, colors, length=1.0, sw=SW, opacity=1.0, loffs=None, live=True, size=MS):
    loffs = loffs or [(0, 0, 0)] * 3
    return VGroup(*[Vec3(view, (lambda i=i: length * np.asarray(getR())[i]), colors[i], labels[i] or None,
                         size=size, sw=sw, opacity=opacity, loff=loffs[i], live=live) for i in range(3)])


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


def sphere_pts(r=1.0, n=14):
    out = []
    for a in np.linspace(0, TAU, n, endpoint=False):
        for b in np.linspace(-PI / 2, PI / 2, 7):
            out.append(r * np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]))
    return out


def ring3(view, u, v, r, color, sw=6):
    pts = [view.p(r * (np.cos(t) * np.asarray(u) + np.sin(t) * np.asarray(v))) for t in np.linspace(0, TAU, 73)]
    return VMobject(color=color, stroke_width=sw).set_points_smoothly(pts)


def gimbal(view, getang, radii=(2.0, 1.55, 1.1), sw=6):
    """Three nested gimbal rings: outer turns about n3 (yaw), middle about its axis 2
    (pitch), inner about its axis 1 (roll); a small body frame on the platform."""
    r0, r1, r2_ = radii

    def build():
        psi, th, ph = getang()
        F1 = R3(psi)
        F2 = R2(th) @ F1
        F3 = R1(ph) @ F2
        n3 = np.array([0, 0, 1.0])
        g = VGroup()
        g.add(Line(view.p(-(r0 + 0.45) * n3), view.p(-r0 * n3), color=GREY_B, stroke_width=6),
              Line(view.p(r0 * n3), view.p((r0 + 0.45) * n3), color=GREY_B, stroke_width=6))
        g.add(ring3(view, F1[1], F1[2], r0, C3, sw))
        for s in (1, -1):
            g.add(Line(view.p(s * r1 * F1[1]), view.p(s * r0 * F1[1]), color=C2, stroke_width=6))
        g.add(ring3(view, F2[0], F2[1], r1, C2, sw))
        for s in (1, -1):
            g.add(Line(view.p(s * r2_ * F2[0]), view.p(s * r1 * F2[0]), color=C1, stroke_width=6))
        g.add(ring3(view, F3[0], F3[2], r2_, C1, sw))
        for i, c in enumerate((C1, C2, C3)):
            g.add(arrow2(view.p([0, 0, 0]), view.p(0.75 * F3[i]), c, 5, 0.16))
        return g
    return always_redraw(build)


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m01.L2"
    title = "Euler angles and gimbal lock"

    # -- checks (as in L1) ---------------------------------------------------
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

    # -- timing helpers (as in L1) -------------------------------------------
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
        self.ch_turns()
        self.ch_back()
        self.ch_rates()
        self.ch_lock()
        self.ch_noescape()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 1 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.move_to([0, 0, 0]).align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])
        ang = [ValueTracker(0), ValueTracker(0), ValueTracker(0)]
        get = lambda: (ang[0].get_value() * DEGREES, ang[1].get_value() * DEGREES, ang[2].get_value() * DEGREES)
        vg = View(55, 22)
        vg.fit(sphere_pts(2.45), (1.2, CX1, CY0, 0.9), pad=0.05)
        gim = gimbal(vg, get)
        cap = VGroup(Text("gimbal platform (sketch)", font_size=TX),
                     Text("three gimbals", font_size=TX, color=VEC)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        cap.move_to([-3.6, -1.6, 0]).align_to([CX0 + 0.4, 0, 0], LEFT)
        txt = ("Welcome to lesson two. Apollo's guidance platform hung inside three gimbals. Its designers knew "
               "that such a platform can run into gimbal lock. Their plan was to avoid it with "
               "operational procedures, and with a warning of approaching trouble.")
        with self.S(txt, cite="NASA TN D-8227 (Holley et al. 1976), p. 5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(gim), FadeIn(cap[0]), run_time=1.5)
            self.play(FadeIn(cap[1]), ang[0].animate(rate_func=smooth).set_value(35), run_time=1.6)
            self.at(t, T[2][0])
            self.play(ang[1].animate(rate_func=smooth).set_value(25), run_time=1.8)
            self.play(ang[2].animate(rate_func=smooth).set_value(30), run_time=max(1.5, min(3.0, t.remaining - 0.6)))

        opts = VGroup(VGroup(Text("4 gimbals", font_size=TX, color=GREY_B), Text("no lock", font_size=TX, color=GREY_B)
                             ).arrange(DOWN, aligned_edge=LEFT, buff=0.15),
                      VGroup(Text("3 gimbals", font_size=TX, color=WHITE),
                             Text("simpler, lighter, cheaper", font_size=TX, color=VEC)
                             ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)).arrange(DOWN, aligned_edge=LEFT, buff=0.7)
        opts.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.4, 0], UP)
        near = Text("pitch near 90°: almost locked", font_size=TX, color=RED)
        near.align_to([CX0 + 0.3, 0, 0], LEFT).move_to([near.get_center()[0], -1.9, 0])
        txt = ("Four gimbals would have avoided the problem. Apollo used three, because three were simpler, "
               "lighter and cheaper. In this lecture, you find out where the lock comes from.")
        with self.S(txt, cite="NASA TN D-8227 (Holley et al. 1976), p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(opts[0])], keep=[gim], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(opts[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(ang[1].animate(rate_func=smooth).set_value(82), FadeIn(near), run_time=2.0)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is where you are. Module one, lesson two. Lesson one gave you the attitude matrix. "
               "Quaternions come next, and in Module six they carry the attitude filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[0], color=WHITE, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=WHITE, scale_factor=1.08), run_time=1.4)
            self.play(Circumscribe(mods[5], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of lesson 1 -----------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("A quick look back at lesson one. r in B equals A B N times r in N. Each row of A B N is one body "
               "axis, written in N. And chains read right to left, so the newest turn stands on the left.")
        with self.S(txt, cite="M&C §2.8, p. 40, Eq. (2.99); §2.4, pp. 26–27, Eqs. (2.45), (2.47)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ build $A_{BN}$ from yaw, pitch and roll", font_size=MS),
            Tex(r"2 $\,\cdot\,$ read the angles back, quadrant included", font_size=MS),
            Tex(r"3 $\,\cdot\,$ explain why the angle rates blow up at $90^\circ$ pitch", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Build the attitude matrix from yaw, pitch and roll. Read the "
               "angles back, without losing the quadrant. And explain why the angle rates blow up at ninety "
               "degrees of pitch.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The route")
        route = agenda(["Three turns in a row", "Reading the angles back", "How the angles move",
                        "Gimbal lock", "No way around it", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def box(i):
            x0 = CX0 + cw * i
            return (x0 + 0.4, x0 + cw - 0.4, -1.4, CY1 - 0.2)

        def cap(i, mob):
            x0 = CX0 + cw * i
            assert mob.width < cw - 0.1, mob.width
            return mob.move_to([x0 + cw / 2, -2.3, 0])

        A30 = R3(30 * DEGREES)
        v = View(40, 20).fit([np.zeros(3), R_N] + [np.eye(3)[k] for k in range(3)] + [A30[k] for k in range(3)],
                             box(0), pad=0.1)
        g = VGroup(frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False),
                   frame3(v, lambda: A30, [None] * 3, [C1, C2, C3], sw=6, live=False),
                   Vec3(v, lambda: R_N, VEC, None, sw=8, live=False))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", font_size=MS))))
        v = View(60, 40).fit([np.zeros(3)] + [np.eye(3)[k] for k in range(3)] + [A30[k] for k in range(3)],
                             box(1), pad=0.1)
        g = VGroup(frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False),
                   frame3(v, lambda: A30, [None] * 3, [C1, C2, C3], sw=6, live=False))
        out.append(VGroup(g, cap(1, MathTex(r"\text{row } i = \mathbf b_i \text{ in } N", font_size=MS))))
        x0 = CX0 + 2 * cw
        g = VGroup()
        for k, a in enumerate([0, 45, 90]):
            vv = View(40, 20)
            R = A_ax(unit([0.2, 0.3, 1]), a * DEGREES)
            xc = x0 + cw / 2 + (k - 1) * 1.35
            vv.fit([np.zeros(3)] + [R[j] for j in range(3)], (xc - 0.55, xc + 0.55, -0.6, 1.6), pad=0.0)
            g.add(frame3(vv, lambda R=R: R, [None] * 3, [C1, C2, C3], sw=5, live=False))
        out.append(VGroup(g, cap(2, MathTex(r"A_{HF} = A_{HG}\,A_{GF}", font_size=MS))))
        return out

    # ==================================================================
    # 1 · Three turns in a row
    # ==================================================================
    def turn_view(self, box, pad=0.5):
        v = View(35, 20)
        pts = [np.zeros(3)] + [1.25 * np.eye(3)[i] for i in range(3)]
        for s in np.linspace(0, 1, 6):
            for M in (R3(s * PSI), R2(s * TH) @ R3(PSI), A321(PSI, TH, s * PH), R1(s * PH),
                      R2(s * TH) @ R1(PH), A_123 if s == 1 else R3(s * PSI) @ R2(TH) @ R1(PH)):
                pts += [M[i] for i in range(3)]
        return v.fit(pts, box, pad=pad)

    def ch_turns(self):
        h = self.heading("1 · Three turns in a row")
        ty, tp, tr = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        getR = lambda: R1(tr.get_value() * PH) @ R2(tp.get_value() * TH) @ R3(ty.get_value() * PSI)
        v = self.turn_view(LBOX)
        LN = 1.25
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3,
                   length=LN, sw=5)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3])
        for vec in B:
            vec.lab.set_opacity(0)
        steps = VGroup(Tex(r"yaw $\psi$: axis 3", font_size=MS, color=C3),
                       Tex(r"pitch $\theta$: new axis 2", font_size=MS, color=C2),
                       Tex(r"roll $\phi$: newest axis 1", font_size=MS, color=C1)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        steps.move_to([RX, 1.6, 0])
        txt = ("Picture a spacecraft that points at the Earth. Its attitude is often described by three angles, "
               "one turn after another. Each turn is about an axis of the frame you have just reached, not "
               "of the original frame.")
        with self.S(txt, cite="M&C §2.9.6, pp. 52, 55, Eq. (2.152)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(N)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(B), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(B, color=WHITE, scale_factor=1.0), run_time=1.5)

        txt = ("Watch the three two one sequence. First yaw, about axis three. Then pitch, about the new axis two. "
               "Finally roll, about the newest axis one.")
        with self.S(txt, cite="M&C §2.9.6, p. 55") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(steps[0]), Indicate(B[2].arrow, color=C3, scale_factor=1.1), run_time=0.9)
            self.play(ty.animate(rate_func=smooth).set_value(1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(steps[1]), Indicate(B[1].arrow, color=C2, scale_factor=1.1), run_time=0.9)
            self.play(tp.animate(rate_func=smooth).set_value(1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[2]), Indicate(B[0].arrow, color=C1, scale_factor=1.1), run_time=0.9)
            self.play(tr.animate(rate_func=smooth).set_value(1), *[vec.lab.animate.set_opacity(1) for vec in B],
                      run_time=max(1.0, min(1.5, t.remaining - 0.7)))

        boxes = VGroup(*[Square(0.8, color=c, stroke_width=5) for c in (C1, C2, C3)]).arrange(RIGHT, buff=0.2)
        qs = VGroup(*[MathTex("?", font_size=MS, color=VEC).move_to(b) for b in boxes])
        lhs = MathTex(r"A_{BN} =", font_size=MT)
        form0 = VGroup(lhs, boxes).arrange(RIGHT, buff=0.25).move_to([RX, -0.7, 0])
        qs.become(VGroup(*[MathTex("?", font_size=MS, color=VEC).move_to(b) for b in boxes]))
        with self.S("Before I write the matrix, here is a question. Which turn stands on the right?",
                    tone="question") as t:
            self.seq(t, [([FadeIn(form0), FadeIn(qs)], 1.2)])
        self.wait(PAUSE)

        form = MathTex(r"A_{BN}", "=", r"R_1(\phi)", r"\,R_2(\theta)", r"\,R_3(\psi)", font_size=MT)
        form[2].set_color(C1)
        form[3].set_color(C2)
        form[4].set_color(C3)
        form.move_to([RX, -0.7, 0])
        rl = CurvedArrow(form[4].get_bottom() + 0.15 * DOWN, form[2].get_bottom() + 0.15 * DOWN, angle=-0.9,
                         color=VEC, stroke_width=5, tip_length=0.22)
        rlt = Text("first turn on the right", font_size=TS, color=VEC).next_to(rl, DOWN, buff=0.15)
        txt = ("The yaw turn does, because it comes first. A B N equals R one of roll, times R two of pitch, times "
               "R three of yaw. It is the chain rule from lesson one.")
        with self.S(txt, cite="M&C §2.9.6, p. 55, Eq. (2.164); §2.4, p. 27, Eq. (2.47)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qs[2]), ReplacementTransform(boxes[2], form[4]), Indicate(steps[0], color=C3),
                      run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeOut(qs[:2]), ReplacementTransform(lhs, VGroup(form[0], form[1])),
                      ReplacementTransform(boxes[1], form[3]), ReplacementTransform(boxes[0], form[2]), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Create(rl), FadeIn(rlt), run_time=1.5)

        vecf = MathTex(r"\mathbf r_B", "=", r"R_1", r"\,R_2", r"\,R_3", r"\,\mathbf r_N", font_size=MT)
        vecf[2].set_color(C1)
        vecf[3].set_color(C2)
        vecf[4].set_color(C3)
        vecf.move_to([RX, -2.6, 0])
        with self.S("In plain words, the first turn acts first on the vector. So it stands next to the vector, on "
                    "the right.", cite="M&C §2.4, p. 27, Eq. (2.47)", tone="plain") as t:
            self.seq(t, [(FadeIn(vecf), 1.2), (Indicate(VGroup(vecf[4], vecf[5]), color=VEC, scale_factor=1.25), 1.6)])

        # worked example (full width)
        xs = [-5.3, -1.77, 1.77, 5.3]
        cols = [colv(x, font_size=MS) for x in (R_N, R_1, R_2, R_B)]
        for c, x in zip(cols, xs):
            c.move_to([x, 0.1, 0])
        cols[0].set_color(GREYN)
        cols[3].set_color(C3)
        tops = VGroup(MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).move_to([xs[0], 1.5, 0]),
                      MathTex(r"\mathbf r_B", font_size=MT, color=C3).move_to([xs[3], 1.5, 0]))
        arrs, alabs, names = [], [], []
        for k, (nm, deg, c) in enumerate([("R_3", 40, C3), ("R_2", 30, C2), ("R_1", 20, C1)]):
            a = arrow2(cols[k].get_right() + 0.15 * RIGHT, cols[k + 1].get_left() + 0.15 * LEFT, c, 6, 0.22)
            arrs.append(a)
            alabs.append(MathTex(rf"{nm}({deg}^\circ)", font_size=MS, color=c).move_to([a.get_center()[0], 1.5, 0]))
            names.append(Text(["yaw", "pitch", "roll"][k], font_size=TS, color=c).next_to(a, DOWN, buff=0.3))
        title = Text("yaw 40°, pitch 30°, roll 20°", font_size=TX, color=WHITE).move_to([0, 2.3, 0])
        txt = ("Let's push a vector through, with yaw forty, pitch thirty, and roll twenty degrees. Start with "
               "r in N. Yaw gives the first new set of numbers. Pitch gives the second. Roll gives r in B.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(title)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(cols[0]), FadeIn(tops[0]), run_time=1.0)
            for k in range(3):
                self.at(t, max(0.0, T[k + 2][0] - 0.2))
                self.play(GrowArrow(arrs[k]), FadeIn(alabs[k]), FadeIn(names[k]), run_time=0.6)
                self.play(FadeIn(cols[k + 1], shift=0.2 * RIGHT), *( [FadeIn(tops[1])] if k == 2 else []),
                          run_time=0.7)

        # notation trap
        hdr = VGroup(Text("this course", font_size=TX, color=WHITE), Text("M&C", font_size=TX, color=WHITE))
        rows_ = [("yaw, axis 3", r"\psi", r"\phi", C3), ("pitch, axis 2", r"\theta", r"\theta", C2),
                 ("roll, axis 1", r"\phi", r"\psi", C1)]
        tab = VGroup()
        for i, (nm, a, b, c) in enumerate(rows_):
            y = 1.0 - 1.0 * i
            tab.add(VGroup(Text(nm, font_size=TX, color=c).move_to([-3.6, y, 0]),
                           MathTex(a, font_size=56, color=c).move_to([0.6, y, 0]),
                           MathTex(b, font_size=56, color=c).move_to([3.8, y, 0])))
        hdr[0].move_to([0.6, 2.1, 0])
        hdr[1].move_to([3.8, 2.1, 0])
        swapm = VGroup(SurroundingRectangle(VGroup(tab[0][2], tab[2][2]), color=RED, buff=0.15, stroke_width=5))
        mc = MathTex(r"A_{321}(\phi,\theta,\psi) = A(\mathbf e_1,\psi)\,A(\mathbf e_2,\theta)\,A(\mathbf e_3,\phi)",
                     font_size=MS, color=GREY_B).move_to([0, -2.2, 0])
        txt = ("Here is a trap for when you open the book. Markley and Crassidis name the angles by their order in "
               "the sequence. So the book's first angle, phi, is our yaw, and its last angle is our roll. Always check which convention "
               "a source uses.")
        with self.S(txt, cite="M&C §2.9.6, p. 55, Eqs. (2.161), (2.164)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hdr), FadeIn(VGroup(*[r_[0] for r_ in tab])), FadeIn(VGroup(*[r_[1] for r_ in tab]))],
                      keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(VGroup(*[r_[2] for r_ in tab])), FadeIn(mc), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(swapm), run_time=1.2)
            self.play(Indicate(VGroup(tab[0], tab[2]), color=RED, scale_factor=1.05), run_time=1.4)

        # twelve sequences
        asym = ["1-2-3", "1-3-2", "2-3-1", "2-1-3", "3-1-2", "3-2-1"]
        symm = ["1-2-1", "1-3-1", "2-3-2", "2-1-2", "3-1-3", "3-2-3"]
        chips = self.chips(asym, symm)
        l1 = Text("all three axes differ: Tait-Bryan", font_size=TX, color=WHITE).move_to([0, 2.2, 0])
        l2 = Text("first axis = last axis", font_size=TX, color=WHITE).move_to([0, -0.2, 0])
        b321 = SurroundingRectangle(chips[0][5], color=VEC, buff=0.12, stroke_width=5)
        b313 = SurroundingRectangle(chips[1][4], color=VEC, buff=0.12, stroke_width=5)
        txt = ("Three, two, one is one of twelve valid sequences. In six of them, all three axes differ. "
               "In the other six, the first and last axes are the same, as in three, one, three.")
        with self.S(txt, cite="M&C §2.9.6, pp. 54–55") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chips[0][5]), Create(b321)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(l1), FadeIn(VGroup(*chips[0][:5])), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(l2), FadeIn(chips[1]), run_time=1.5)
            self.play(Create(b313), run_time=1.0)

        # quick check: roll first, yaw last
        vL = self.turn_view((CX0, -0.3, -1.3, 2.0), pad=0.3)
        vR = self.turn_view((0.3, CX1, -1.3, 2.0), pad=0.3)
        qa, qb, qc = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        getQ = lambda: R3(qc.get_value() * PSI) @ R2(qb.get_value() * TH) @ R1(qa.get_value() * PH)
        NL = frame3(vL, lambda: np.eye(3), [None] * 3, [GREY_C] * 3, length=LN, sw=5)
        NR = frame3(vR, lambda: np.eye(3), [None] * 3, [GREY_C] * 3, length=LN, sw=5)
        BL = frame3(vL, lambda: A_EX, [r"\mathbf b_1", None, None], [C1, C2, C3])
        BR = frame3(vR, getQ, [r"\mathbf b_1", None, None], [C1, C2, C3])
        tl = Text("yaw, pitch, roll", font_size=TX).move_to([(CX0 - 0.3) / 2, 2.45, 0])
        tr_ = Text("roll, pitch, yaw", font_size=TX).move_to([(0.3 + CX1) / 2, 2.45, 0])
        with self.S("Time for a quick check. Keep the same three angles, but do roll first and yaw last. Is it the "
                    "same attitude?", tone="question") as t:
            self.swap([FadeIn(NL), FadeIn(BL), FadeIn(tl), FadeIn(NR), FadeIn(BR), FadeIn(tr_)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        n123 = Text("the 1-2-3 sequence", font_size=TX, color=VEC).move_to([(0.3 + CX1) / 2, -1.7, 0])
        with self.S("No. That is the one two three sequence, and it lands somewhere else. Look at b one.",
                    cite="M&C §2.9.6, p. 54") as t:
            self.seq(t, [(qa.animate(rate_func=smooth).set_value(1), 1.3),
                         (qb.animate(rate_func=smooth).set_value(1), 1.3),
                         (qc.animate(rate_func=smooth).set_value(1), 1.3),
                         ([FadeIn(n123), Indicate(VGroup(BL[0], BR[0]), color=C1, scale_factor=1.1)], 1.4)])
            keyf = MathTex(r"A_{BN}", "=", r"R_1(\phi)", r"\,R_2(\theta)", r"\,R_3(\psi)", font_size=56)
            keyf[2].set_color(C1)
            keyf[3].set_color(C2)
            keyf[4].set_color(C3)
            keyf.move_to([0, -2.45, 0])
            with self.key_after(t, "A B N is R one, times R two, times R three. The first turn stands on the right.",
                                cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t2:
                self.swap([FadeIn(keyf)], keep=[h, NL, NR, BL, BR, tl, tr_], rt=1.2)
                self.seq(t2, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    def chips(self, asym, symm):
        def row(names, y):
            g = VGroup(*[Text(s, font_size=36, color=WHITE) for s in names]).arrange(RIGHT, buff=0.75)
            return g.move_to([0, y, 0])
        return VGroup(row(asym, 1.3), row(symm, -1.1))

    # ==================================================================
    # 2 · Reading the angles back
    # ==================================================================
    def ch_back(self):
        h = self.heading("2 · Reading the angles back")
        cells = VGroup(*[Square(1.0, color=WHITE, stroke_width=4) for _ in range(9)]).arrange_in_grid(3, 3, buff=0.12)
        lab = MathTex(r"A_{BN}", font_size=MT)
        grid = VGroup(lab, cells).arrange(DOWN, buff=0.3).move_to([LX, 0.0, 0])
        q = MathTex(r"\psi,\ \theta,\ \phi\ =\ ?", font_size=56, color=VEC).move_to([RX, 0.6, 0])
        with self.S("Now go backwards. Someone hands you A B N. How do you get the three angles back?",
                    tone="question") as t:
            self.swap([FadeIn(h), FadeIn(grid)], rt=1.0)
            self.seq(t, [(FadeIn(q), 1.0)])

        simple = VGroup(*[cells[k] for k in (0, 1, 2, 5, 8)])
        d2 = Text("multiply it out: derivation D2", font_size=TS, color=VEC).move_to([RX, 2.2, 0])
        info = VGroup(VGroup(Tex(r"pitch $\theta$", font_size=MS, color=C2),
                             Tex(r"$\sin^{-1}$ of one element", font_size=MS)).arrange(DOWN, aligned_edge=LEFT, buff=0.15),
                      VGroup(Tex(r"yaw $\psi$, roll $\phi$", font_size=MS, color=VEC),
                             Tex(r"atan2 of two elements", font_size=MS)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to([RX, -0.6, 0])
        txt = ("Multiply the product out once, on paper. That is derivation D two. You will find that the first "
               "row and the third column are simple. Pitch comes from one element, with an arc sine. For yaw and "
               "roll, you use atan2 on two elements each.")
        with self.S(txt, cite="M&C §2.9.6, pp. 55, 57, Eqs. (2.164), (2.171)–(2.172)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(d2)], keep=[h, grid], rt=1.0)
            self.at(t, T[2][0])
            self.play(*[c.animate.set_fill(VEC, opacity=0.35) for c in simple], run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(info[0]), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(info[1]), run_time=1.2)

        # ranges
        cl, cr = np.array([-3.4, -0.6, 0]), np.array([3.3, -0.6, 0])
        R_ = 1.7
        half = Arc(R_, -PI / 2, PI, arc_center=cl, color=C2, stroke_width=10)
        full = Circle(R_, color=VEC, stroke_width=10).move_to(cr)
        hl = Tex(r"pitch $\theta$", font_size=MS, color=C2).move_to([cl[0], 2.1, 0])
        fl = Tex(r"yaw $\psi$, roll $\phi$", font_size=MS, color=VEC).move_to([cr[0], 2.1, 0])
        p90 = MathTex(r"+90^\circ", font_size=MS, color=C2).next_to(cl + R_ * UP, LEFT, buff=0.25)
        m90 = MathTex(r"-90^\circ", font_size=MS, color=C2).next_to(cl + R_ * DOWN, LEFT, buff=0.25)
        dots = VGroup(Dot(cl + R_ * UP, radius=0.1, color=C2), Dot(cl + R_ * DOWN, radius=0.1, color=C2))
        txt = ("Pitch is the principal value of the arc sine. So it stays between minus ninety and plus ninety "
               "degrees. Yaw and roll cover the full circle.")
        with self.S(txt, cite="M&C §2.9.6, p. 57") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hl)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(half), FadeIn(dots), FadeIn(p90), FadeIn(m90), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(fl), Create(full), run_time=1.8)

        # atan2 on the unit circle
        c0, Rc = np.array([-3.4, -0.35, 0]), 2.1
        axes_ = VGroup(Line(c0 + (Rc + 0.4) * LEFT, c0 + (Rc + 0.4) * RIGHT, color=GREY_B, stroke_width=4),
                       Line(c0 + (Rc + 0.4) * DOWN, c0 + (Rc + 0.4) * UP, color=GREY_B, stroke_width=4))
        circ = Circle(Rc, color=GREY_B, stroke_width=4).move_to(c0)
        xl = MathTex("x", font_size=MS, color=GREY_B).next_to(axes_[0].get_end(), DOWN, buff=0.15)
        yl = MathTex("y", font_size=MS, color=GREY_B).next_to(axes_[1].get_end(), RIGHT, buff=0.15)
        pic = VGroup(axes_, circ, xl, yl)
        ang = ValueTracker(150 * DEGREES)
        P = lambda: c0 + Rc * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0])
        pt = always_redraw(lambda: Dot(P(), radius=0.14, color=VEC))
        rad = always_redraw(lambda: Line(c0, P(), color=VEC, stroke_width=5))
        prx = always_redraw(lambda: DashedLine(P(), [P()[0], c0[1], 0], color=VEC, stroke_width=4, dash_length=0.1))
        pry = always_redraw(lambda: DashedLine(P(), [c0[0], P()[1], 0], color=VEC, stroke_width=4, dash_length=0.1))

        def vals(y, x):
            g = VGroup(MathTex(rf"y = {fnum(y)}", font_size=MT), MathTex(rf"x = {fnum(x)}", font_size=MT))
            g.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX - 0.6, 1.7, 0])
            return g

        v1 = vals(Y1, X1)
        with self.S("Here is a question. Why use atan2, and not the ordinary arc tangent of y over x?", tone="question") as t:
            self.swap([FadeIn(pic), FadeIn(rad), FadeIn(pt)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        wrong = -30 * DEGREES
        wr = VGroup(DashedLine(c0, c0 + Rc * np.array([np.cos(wrong), np.sin(wrong), 0]), color=RED, stroke_width=5),
                    Dot(c0 + Rc * np.array([np.cos(wrong), np.sin(wrong), 0]), radius=0.14, color=RED))
        r_at = MathTex(r"\tan^{-1}(y/x) = -30^\circ", font_size=MT, color=RED).move_to([RX, -0.2, 0])
        r_bad = Text("wrong half of the circle", font_size=TX, color=RED).next_to(r_at, DOWN, buff=0.3)
        txt = ("Let's compute it. Take a yaw of one hundred fifty degrees. Its two numbers are y, zero point five, "
               "and x, minus zero point eight seven. The arc tangent of y over x gives minus thirty degrees. That is "
               "the wrong half of the circle.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(pt, color=VEC, scale_factor=1.6), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(pry), FadeIn(v1[0]), run_time=1.0)
            self.play(Create(prx), FadeIn(v1[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(r_at), Create(wr), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(r_bad), run_time=1.0)

        good = always_redraw(lambda: Arc(0.7, 0, ang.get_value() if ang.get_value() < PI else ang.get_value() - TAU,
                                         arc_center=c0, color=GREEN, stroke_width=8))
        r_ok = MathTex(r"\mathrm{atan2}(y, x) = 150^\circ", font_size=MT, color=GREEN).move_to([RX, -2.3, 0])
        with self.S("atan2 looks at both signs. It gives the angle of the point x, y. So it returns one hundred "
                    "fifty degrees.", cite="M&C §2.9.6, p. 56") as t:
            self.seq(t, [(Create(good), 1.5), (FadeIn(r_ok), 1.2), (Indicate(pt, color=GREEN, scale_factor=1.6), 1.0)])

        v2 = vals(Y2, X2)
        q2 = MathTex(r"\mathrm{atan2}(y, x) = \;?", font_size=MT, color=GREEN).move_to([RX, -0.6, 0])
        with self.S("Time for a quick check. Now both numbers are negative. What does atan2 return?",
                    tone="question") as t:
            self.swap([FadeIn(v2), FadeIn(q2), ang.animate(rate_func=smooth).set_value(210 * DEGREES)],
                      keep=[h, pic, pt, rad, prx, pry, good], rt=2.0)
        self.wait(QPAUSE)

        wrong2 = 30 * DEGREES
        wr2 = VGroup(DashedLine(c0, c0 + Rc * np.array([np.cos(wrong2), np.sin(wrong2), 0]), color=RED, stroke_width=5),
                     Dot(c0 + Rc * np.array([np.cos(wrong2), np.sin(wrong2), 0]), radius=0.14, color=RED))
        a2 = MathTex(r"\mathrm{atan2}(y, x) = -150^\circ", font_size=MT, color=GREEN).move_to([RX, -0.6, 0])
        b2 = MathTex(r"\tan^{-1}(y/x) = +30^\circ", font_size=MT, color=RED).move_to([RX, -2.0, 0])
        with self.S("Minus one hundred fifty degrees, in the third quadrant. The ordinary arc tangent would say plus "
                    "thirty degrees, on the other side of the circle.") as t:
            T = self.sent_times(t, "Minus one hundred fifty degrees, in the third quadrant. The ordinary arc tangent "
                                   "would say plus thirty degrees, on the other side of the circle.")
            self.play(ReplacementTransform(q2, a2), Indicate(pt, color=GREEN, scale_factor=1.6), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(b2), Create(wr2), run_time=1.5)
            with self.key_after(t, "Read the full-circle angles with atan2, because it keeps the quadrant.",
                                cite="M&C §2.9.6, pp. 56–57, Eq. (2.172)") as t2:
                self.seq(t2, [(Circumscribe(a2, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 3 · How the angles move
    # ==================================================================
    def rate_view(self, box, pad=0.6):
        v = View(30, 18)
        pts = [np.zeros(3)] + [1.3 * np.eye(3)[i] for i in range(3)] + [-1.4 * np.eye(3)[2]]
        for th in np.radians(np.linspace(30, 90, 7)):
            pts += [1.5 * A321(PSI, th, PH)[0], 1.5 * R3(PSI)[1]]
        pts += [1.5 * np.array([0, 0, 1.0])]
        return v.fit(pts, box, pad=pad)

    def rate_axes(self, v, getth):
        """Physical axes of the three angle rates, in N: roll = b1, pitch = axis 2 after yaw, yaw = n3."""
        L = 1.5
        roll = Vec3(v, lambda: L * A321(PSI, getth(), PH)[0], C1, "roll", sw=10, tip=0.3, text=True)
        pitch = Vec3(v, lambda: L * R3(PSI)[1], C2, "pitch", sw=10, tip=0.3, text=True)
        yaw = Vec3(v, lambda: L * np.array([0, 0, 1.0]), C3, "yaw", sw=10, tip=0.3, text=True)
        return VGroup(roll, pitch, yaw)

    def ch_rates(self):
        h = self.heading("3 · How the angles move")
        v = self.rate_view(LBOX)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, length=1.3, sw=5)
        B = frame3(v, lambda: A_EX, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3], sw=6,
                   live=False)
        gy = VGroup(Text("gyros fixed to the body", font_size=TX),
                    MathTex(r"\to\ \boldsymbol\omega \text{ in } B", font_size=MT, color=VEC)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX, 1.3, 0])
        with self.S("Spacecraft gyros are almost always fixed to the body. So they give you the body rate, omega, "
                    "in B components.", cite="M&C §4.7, p. 140; §3.2.6, p. 77") as t:
            self.swap([FadeIn(h), FadeIn(N), FadeIn(B)], rt=1.0)
            self.seq(t, [(FadeIn(gy[0]), 1.2), (FadeIn(gy[1]), 1.2)])

        q = MathTex(r"\dot\psi,\ \dot\theta,\ \dot\phi = \;?", font_size=56, color=VEC).move_to([RX, -1.0, 0])
        with self.S("How fast do the three angles change?", tone="question") as t:
            self.seq(t, [(FadeIn(q), 1.0)])
        self.wait(PAUSE)

        ax = self.rate_axes(v, lambda: TH)
        rates = np.array([0.7, 0.6, 0.75])           # roll, pitch, yaw (picture only)
        dirs = [A_EX[0], R3(PSI)[1], np.array([0, 0, 1.0])]
        p0 = np.zeros(3)
        chain = VGroup()
        for k in range(3):
            p1 = p0 + rates[k] * 1.5 * dirs[k]
            chain.add(arrow2(v.p(p0), v.p(p1), [C1, C2, C3][k], 6, 0.2))
            p0 = p1
        OM = p0
        om = Vec3(v, lambda: OM, VEC, r"\boldsymbol\omega", sw=9, tip=0.3, live=False)
        summ = MathTex(r"\boldsymbol\omega = \text{sum of three rates}", font_size=MS, color=VEC).move_to([RX, -1.0, 0])
        txt = ("Each angle turns about its own axis. Roll turns about b one. Pitch turns about the middle axis, "
               "the second axis after yaw. Yaw turns about n three. The body rate is the sum of the three rates, "
               "each along its own axis.")
        with self.S(txt, cite="M&C §3.2.5, p. 74, Eq. (3.34)") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[h, N, gy], rt=1.0)
            for k, i in enumerate((0, 1, 2)):
                self.at(t, T[k + 1][0])
                self.play(GrowArrow(ax[i].arrow), FadeIn(ax[i].lab), run_time=1.0)
            self.add(ax)
            self.at(t, T[4][0])
            self.play(FadeOut(q), LaggedStart(*[Create(c) for c in chain], lag_ratio=0.8), run_time=2.0)
            self.play(GrowArrow(om.arrow), FadeIn(om.lab), FadeIn(summ), run_time=1.2)

        f = MathTex(r"\boldsymbol\omega", "=", r"\begin{bmatrix}\dot\phi\\0\\0\end{bmatrix}", "+",
                    r"R_1(\phi)", r"\begin{bmatrix}0\\\dot\theta\\0\end{bmatrix}", "+", r"R_1(\phi)\,R_2(\theta)",
                    r"\begin{bmatrix}0\\0\\\dot\psi\end{bmatrix}", font_size=MT)
        f.move_to([0, 0.9, 0])
        f[2].set_color(C1)
        f[5].set_color(C2)
        f[8].set_color(C3)
        under = VGroup(Text("roll", font_size=TX, color=C1).next_to(f[2], DOWN, buff=0.35),
                       Text("pitch", font_size=TX, color=C2).next_to(VGroup(f[4], f[5]), DOWN, buff=0.35),
                       Text("yaw", font_size=TX, color=C3).next_to(VGroup(f[7], f[8]), DOWN, buff=0.35))
        under.align_to(under[0], DOWN)
        txt = ("In B components, it reads like this. Each rate is rotated into B by the turns that come after it. "
               "Roll needs no turn. Pitch needs R one. Yaw needs R one and R two.")
        with self.S(txt, cite="M&C §3.2.5, pp. 74–75, Eqs. (3.34), (3.43)") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(f)], keep=[h], rt=2.0)
            self.play(FadeIn(under), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(f[2], color=C1, scale_factor=1.15), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(f[4], color=C2, scale_factor=1.2), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Indicate(f[7], color=C3, scale_factor=1.15), run_time=1.2)

        mf = MathTex(r"\boldsymbol\omega = M\,[\,\dot\psi,\ \dot\theta,\ \dot\phi\,]^T", font_size=MT).move_to([0, -1.5, 0])
        d3 = Text("the inverse of M: derivation D3", font_size=TX, color=VEC).move_to([0, -2.6, 0])
        txt = ("So omega is a matrix M, times the three angle rates. To move the angles forward in time, you need "
               "the inverse of M. Derive it yourself. It is derivation D three.")
        with self.S(txt, cite="M&C §3.2.5, p. 74, Eqs. (3.35), (3.38)") as t:
            T = self.sent_times(t, txt)
            self.play(Write(mf), run_time=1.8)
            self.at(t, T[1][0])
            self.play(Indicate(mf, color=VEC, scale_factor=1.05), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(d3), run_time=1.2)

        # quick check: pure yaw rate
        dim = [f[2], f[3], f[4], f[5], f[6]]
        qq = Text("only yaw turns: 1 °/s", font_size=TX, color=C3).move_to([0, -1.5, 0])
        with self.S("Time for a quick check. Only yaw is turning, at one degree per second. Where does omega point?",
                    tone="question") as t:
            self.swap([FadeIn(qq), *[m.animate.set_opacity(0.25) for m in dim + list(under[:2])]],
                      keep=[h, f, under], rt=1.2)
        self.wait(QPAUSE)

        calc = VGroup(MathTex(r"R_1(20^\circ)\,R_2(30^\circ)", font_size=MS, color=C3),
                      col_vector([0, 0, 1], decimals=0, font_size=MS, color=C3),
                      MathTex("=", font_size=MT), colv(YAW_B, font_size=MS, color=VEC),
                      MathTex(r"^\circ\!/\mathrm s", font_size=MS, color=VEC)).arrange(RIGHT, buff=0.25)
        calc.move_to([0, -1.7, 0])
        n3B = MathTex(r"=\ 1^\circ\!/\mathrm s\cdot\mathbf n_3 \text{ in } B", font_size=MS, color=VEC).next_to(calc, RIGHT, buff=0.3)
        grp = VGroup(calc, n3B)
        if grp.width > CX1 - CX0 - 0.4:
            grp.scale_to_fit_width(CX1 - CX0 - 0.4)
        grp.move_to([0, -1.75, 0])
        txt = ("Along n three. Let's compute it. With roll twenty and pitch thirty degrees, omega in B is minus zero "
               "point five, zero point three, and zero point eight one. That is one degree per second along n three, written in B.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(calc[:3])], keep=[h, f, under], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(calc[3:]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(n3B), run_time=1.2)
            with self.key_after(t, "The body rate is the sum of the three angle rates, each along its own axis.",
                                cite="M&C §3.2.5, p. 74, Eq. (3.34)") as t2:
                self.swap([*[m.animate.set_opacity(1) for m in dim + list(under[:2])]],
                          keep=[h, f, under, calc, n3B], rt=1.2)
                self.seq(t2, [(Circumscribe(f, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 4 · Gimbal lock
    # ==================================================================
    def ch_lock(self):
        h = self.heading("4 · Gimbal lock")
        th = ValueTracker(30)
        getth = lambda: th.get_value() * DEGREES
        v = self.rate_view(LBOX, pad=0.55)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, length=1.3, sw=5)
        line = DashedLine(v.p([0, 0, -1.55]), v.p([0, 0, 1.55]), color=C3, stroke_width=4, dash_length=0.12)
        ax = self.rate_axes(v, getth)
        rd = always_redraw(lambda: MathTex(rf"\theta = {int(round(th.get_value())):d}^\circ", font_size=60, color=C2)
                           .move_to([RX, 1.8, 0]))
        with self.S("Before I tilt the pitch, here is a question. Where does the roll axis go at ninety degrees?",
                    tone="question") as t:
            self.swap([FadeIn(h), FadeIn(N), FadeIn(line), FadeIn(ax), FadeIn(rd)], rt=1.2)
        self.wait(PAUSE)

        same = VGroup(Text("roll axis and yaw axis:", font_size=TX), Text("one line", font_size=TX, color=VEC)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([RX, 0.55, 0])
        txt = ("Watch. The roll axis swings down, onto the line of the yaw axis. At ninety degrees, the two lie on "
               "one line.")
        with self.S(txt, cite="M&C §2.9.6, pp. 57–58") as t:
            T = self.sent_times(t, txt)
            self.play(th.animate(rate_func=smooth).set_value(90), run_time=4.0)
            self.at(t, T[2][0])
            self.play(FadeIn(same), Indicate(line, color=VEC, scale_factor=1.0), run_time=1.5)

        # spin demo at lock: yaw and roll move the body about the same line
        sy, sr = ValueTracker(0), ValueTracker(0)
        getL = lambda: A321(PSI + sy.get_value() * DEGREES, PI / 2, PH + sr.get_value() * DEGREES)
        Bl = frame3(v, getL, [None] * 3, [C1, C2, C3], length=1.0, sw=6)
        lockt = Text("gimbal lock", font_size=44, color=VEC, weight="BOLD").move_to([RX, -2.4, 0])
        sumd = VGroup(Text("only their sum or", font_size=TX), Text("difference is known", font_size=TX)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([RX, -1.0, 0])
        txt = ("Now yaw and roll turn the body about the same line. The matrix only tells you their sum or their "
               "difference, not each one. One degree of freedom is gone from the description. This is gimbal lock.")
        with self.S(txt, cite="M&C §2.9.6, pp. 57–58, Eq. (2.173)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(Bl)], keep=[h, N, line, ax, rd, same], rt=1.0)
            self.play(sy.animate(rate_func=there_and_back).set_value(60), run_time=2.0)
            self.play(sr.animate(rate_func=there_and_back).set_value(60), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(sumd), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(lockt, scale=1.2), run_time=1.2)

        plane_pts = [v.p(s1 * 1.55 * np.array([0, 0, 1.0]) + s2 * 1.55 * R3(PSI)[1]) for s1, s2 in
                     ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        plane = Polygon(*plane_pts, stroke_width=0, fill_color=VEC, fill_opacity=0.15)
        plane.audit_ok = True
        dm = MathTex(r"|\det M| = |\cos\theta|", font_size=60).move_to([RX, 0.4, 0])
        d0 = MathTex(r"\theta = 90^\circ:\ \det M = 0", font_size=MT, color=RED).move_to([RX, -0.9, 0])
        ni = Text("M has no inverse", font_size=TX, color=RED).move_to([RX, -2.0, 0])
        txt = ("The rate map shows the same thing. The determinant of M has the size of the cosine of pitch. At "
               "ninety degrees it is zero, so M has no inverse.")
        with self.S(txt, cite="M&C §3.2.5, p. 74, Eqs. (3.36)–(3.37)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(plane)], keep=[h, N, line, ax, rd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(dm), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(d0), run_time=1.2)
            self.play(FadeIn(ni), run_time=1.0)

        # the rate blow-up, computed
        axp = Axes(x_range=[0, 90, 10], y_range=[0, 40, 10], x_length=9.0, y_length=4.3,
                   axis_config={"color": GREY_B, "stroke_width": 4, "include_tip": False}, tips=False)
        axp.move_to([0.6, 0.35, 0])
        xt = VGroup(*[MathTex(f"{k}", font_size=MS).next_to(axp.c2p(k, 0), DOWN, buff=0.2) for k in (0, 30, 60, 90)])
        yt = VGroup(*[MathTex(f"{k}", font_size=MS).next_to(axp.c2p(0, k), LEFT, buff=0.2) for k in (0, 20, 40)])
        xl = Text("pitch θ (deg)", font_size=TS, color=GREY_B).next_to(xt, DOWN, buff=0.15)
        yl = Text("yaw rate (°/s)", font_size=TS, color=GREY_B).rotate(PI / 2).next_to(yt, LEFT, buff=0.2)
        ticks = VGroup(*[Line(axp.c2p(k, 0), axp.c2p(k, 0) + 0.12 * DOWN, color=GREY_B, stroke_width=4)
                         for k in (0, 30, 60, 90)],
                       *[Line(axp.c2p(0, k), axp.c2p(0, k) + 0.12 * LEFT, color=GREY_B, stroke_width=4)
                         for k in (0, 20, 40)])
        deco = VGroup(xt, yt, xl, yl, ticks)
        with self.S("So what happens to the yaw rate near ninety degrees?", tone="question") as t:
            self.swap([Create(axp), FadeIn(deco)], keep=[h], rt=1.5)
        self.wait(PAUSE)

        ths = np.linspace(0, 89, 179)
        curve = axp.plot_line_graph(ths, [yaw_rate(x) for x in ths], line_color=VEC, add_vertex_dots=False,
                                    stroke_width=6)
        vline = DashedLine(axp.c2p(90, 0), axp.c2p(90, 40), color=RED, stroke_width=4, dash_length=0.12)
        marks = VGroup()
        for k, (deg, txt_) in enumerate([(60, f"{RATE_PTS[60]:.1f}"), (80, f"{RATE_PTS[80]:.1f}"),
                                         (89, f"{RATE_PTS[89]:.0f}")]):
            d = Dot(axp.c2p(deg, RATE_PTS[deg]), radius=0.11, color=VEC)
            lab = MathTex(txt_, font_size=MS, color=VEC)
            if deg == 89:
                lab.next_to(d, LEFT, buff=0.2)
            else:
                lab.next_to(d, UP, buff=0.25)
            marks.add(VGroup(d, lab))
        wtxt = MathTex(r"\boldsymbol\omega_B = (0.3,\ 0.4,\ 0.5)\ ^\circ\!/\mathrm s", font_size=MS, color=GREY_B)
        wtxt.move_to(axp.c2p(32, 34))
        txt = ("Let's compute it. Keep a small, fixed body rate, and raise the pitch. At sixty degrees, the yaw rate "
               "is one point two degrees per second. At eighty degrees, it is three point five. At eighty nine degrees, about thirty "
               "five. It grows like one over the cosine of pitch, without bound.")
        with self.S(txt, cite="M&C §3.2.5, p. 75") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(wtxt), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(curve, rate_func=linear), run_time=max(2.0, T[2][0] - T[1][0] - 0.2))
            for k in range(3):
                self.at(t, T[k + 2][0])
                self.play(FadeIn(marks[k], scale=1.5), run_time=0.9)
            self.at(t, T[5][0])
            self.play(Create(vline), run_time=1.2)

        # quick check: strapdown spacecraft
        vg = View(55, 22)
        vg.fit(sphere_pts(2.45), (0.4, CX1, CY0, CY1), pad=0.1)
        ga = [ValueTracker(40), ValueTracker(60), ValueTracker(20)]
        gim = gimbal(vg, lambda: tuple(x.get_value() * DEGREES for x in ga))
        sd = VGroup(Text("strapdown spacecraft:", font_size=TX), Text("pitch through 90°", font_size=TX)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        sd.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.2, 0], UP)
        qm = Text("anything physical breaks?", font_size=TX, color=VEC).next_to(sd, DOWN, buff=0.4, aligned_edge=LEFT)
        with self.S("Time for a quick check. A strapdown spacecraft pitches through ninety degrees. Does anything "
                    "physical break?", tone="question") as t:
            self.swap([FadeIn(sd), FadeIn(qm)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        ans = VGroup(Text("strapdown: no.", font_size=TX, color=GREEN),
                     Text("only the numbers break", font_size=TX, color=GREEN),
                     Text("gimbal platform:", font_size=TX, color=RED),
                     Text("the lock is physical", font_size=TX, color=RED)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        ans[2].shift(0.35 * DOWN)
        ans[3].shift(0.35 * DOWN)
        ans.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.2, 0], UP)
        txt = ("No. Only the three numbers that describe the attitude break down. On a gimbal platform, like "
               "Apollo's, the angles are real gimbal angles, and the lock is physical.")
        with self.S(txt, cite="M&C §3.2.5, p. 75; NASA TN D-8227, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ans[:2])], keep=[h], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(gim), FadeIn(ans[2:]), run_time=1.5)
            self.play(ga[1].animate(rate_func=smooth).set_value(90), run_time=max(1.5, min(3.0, t.remaining - 0.4)))
            with self.key_after(t, "For a strapdown spacecraft, the lock lives only in the description. At ninety "
                                   "degrees of pitch, yaw and roll "
                                   "share one axis.", cite="M&C §2.9.6, pp. 56–58; §3.2.5, p. 75") as t2:
                self.seq(t2, [(Circumscribe(ans[:2], color=VEC, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 5 · No way around it
    # ==================================================================
    def ch_noescape(self):
        h = self.heading("5 · No way around it")
        asym = ["1-2-3", "1-3-2", "2-3-1", "2-1-3", "3-1-2", "3-2-1"]
        symm = ["1-2-1", "1-3-1", "2-3-2", "2-1-2", "3-1-3", "3-2-3"]
        chips = self.chips(asym, symm)
        with self.S("Could a smarter choice of three angles avoid the lock?", tone="question") as t:
            self.swap([FadeIn(h), FadeIn(chips)], rt=1.2)
        self.wait(PAUSE)

        locks = VGroup(*[Text("all six lock", font_size=TS, color=RED).next_to(r, DOWN, buff=0.3) for r in chips])
        three = VGroup(Text("any 3 numbers", font_size=TX, color=WHITE),
                       MathTex(r"\to", font_size=MT),
                       Text("a singular point somewhere", font_size=TX, color=RED)).arrange(RIGHT, buff=0.3)
        three.move_to([0, -2.6, 0])
        txt = ("No. Symmetric sequences lock too, just at other angles. And there is a deeper reason. No set of "
               "three numbers describes every attitude without a singular point somewhere.")
        with self.S(txt, cite="M&C §2.9.6, pp. 56–57; §2.9.2, p. 45") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(locks[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(locks[1]), Indicate(chips[1], color=RED, scale_factor=1.05), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(three), run_time=1.5)

        four = VGroup(Text("4 numbers: the quaternion", font_size=TX, color=WHITE),
                      Text("no singularity · lesson 3", font_size=TX, color=GREEN)).arrange(DOWN, buff=0.3)
        four.move_to([0, 0.3, 0])
        txt = ("That is why the book calls the quaternion the parameterization of choice for estimation and "
               "control. It avoids these singularities. You meet it in lesson three.")
        with self.S(txt, cite="M&C §7.6, p. 313") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(four[0]), three.animate.move_to([0, 2.0, 0])], keep=[h, three], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(four[1]), run_time=1.2)

        # Earth-pointing picture
        ec = np.array([-3.4, -1.7, 0])
        earth = Circle(1.3, color=BLUE, fill_color=BLUE_E, fill_opacity=1, stroke_width=4).move_to(ec)
        orbit = Arc(2.9, 60 * DEGREES, 60 * DEGREES, arc_center=ec, color=GREY_B, stroke_width=4)
        scp = ec + 2.9 * UP
        sc = Square(0.45, color=WHITE, fill_color=GREY_C, fill_opacity=1, stroke_width=4).move_to(scp)
        roll = arrow2(scp + 0.3 * RIGHT, scp + 1.6 * RIGHT, C1, 8, 0.28)
        yaw = arrow2(scp + 0.3 * DOWN, scp + 1.25 * DOWN, C3, 8, 0.28)
        lr = Text("roll: close to the motion", font_size=TS, color=C1).next_to(roll, RIGHT, buff=0.2)
        ly = Text("yaw: close to Earth-pointing", font_size=TS, color=C3).move_to([0.3, 0.35, 0]).align_to(lr, LEFT)
        use = VGroup(Text("3-2-1: common for", font_size=TX), Text("Earth-pointing spacecraft", font_size=TX),
                     Text("small angles: simple forms", font_size=TX, color=VEC)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        use.align_to(lr, LEFT).align_to([0, -0.6, 0], UP)
        txt = ("Euler angles stay useful, though. Three, two, one is common for Earth-pointing spacecraft, with roll "
               "close to the direction of motion and yaw close to the direction of the Earth. And sequences like three, two, one have handy small-angle forms.")
        with self.S(txt, cite="M&C §2.9.6, pp. 55–56") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(orbit), FadeIn(sc)], keep=[h], rt=1.2)
            self.play(FadeIn(use[:2]), run_time=1.0)
            self.play(GrowArrow(roll), FadeIn(lr), run_time=1.0)
            self.play(GrowArrow(yaw), FadeIn(ly), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(use[2]), run_time=1.0)

        k3 = VGroup(Text("any 3 numbers: a lock somewhere", font_size=TX, color=RED),
                    Text("estimation and control: the quaternion", font_size=TX, color=GREEN)
                    ).arrange(DOWN, buff=0.5).move_to(center_of(CBOX))
        with self.S("Any three numbers lock somewhere. That is why estimation and control use the quaternion.",
                    cite="M&C §2.9.2, p. 45; §7.6, p. 313", tone="key") as t:
            self.swap([FadeIn(k3)], keep=[h], rt=1.2)
            self.seq(t, [(Circumscribe(k3, color=VEC, stroke_width=5, buff=0.25), 2.0)])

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

        def pic_box(i):
            x0, y0 = cells[i]
            return (x0 + 0.35, x0 + cw - 0.35, y0 + 0.85, y0 + ch - 0.15)

        def cap(i, mob):
            x0, y0 = cells[i]
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.45, 0])

        # 1: three turns
        v = View(35, 20).fit([np.zeros(3)] + [np.eye(3)[k] for k in range(3)] + [A_EX[k] for k in range(3)],
                             pic_box(0), pad=0.1)
        g = VGroup(frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False),
                   frame3(v, lambda: A_EX, [None] * 3, [C1, C2, C3], sw=6, live=False))
        f1 = MathTex(r"A_{BN}=R_1R_2R_3", font_size=MS)
        out.append(VGroup(g, cap(0, f1)))
        # 2: atan2
        x0, y0 = cells[1]
        cc = np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])
        rr = (ch - 1.1) / 2
        a = 150 * DEGREES
        g = VGroup(Circle(rr, color=GREY_B, stroke_width=4).move_to(cc),
                   Arc(0.4, 0, a, arc_center=cc, color=GREEN, stroke_width=6),
                   Line(cc, cc + rr * np.array([np.cos(a), np.sin(a), 0]), color=VEC, stroke_width=5),
                   Dot(cc + rr * np.array([np.cos(a), np.sin(a), 0]), radius=0.1, color=VEC))
        out.append(VGroup(g, cap(1, MathTex(r"\mathrm{atan2}(y,x)", font_size=MS))))
        # 3: rate axes
        v = View(30, 18)
        L = 1.0
        dirs = [A_EX[0], R3(PSI)[1], np.array([0, 0, 1.0])]
        v.fit([np.zeros(3)] + [L * d for d in dirs], pic_box(2), pad=0.1)
        g = VGroup(*[arrow2(v.p([0, 0, 0]), v.p(L * d), c, 7, 0.22) for d, c in zip(dirs, (C1, C2, C3))])
        out.append(VGroup(g, cap(2, MathTex(r"\boldsymbol\omega = \text{sum of 3 rates}", font_size=MS))))
        # 4: lock
        v = View(30, 18)
        dirs = [A321(PSI, PI / 2, PH)[0], R3(PSI)[1], np.array([0, 0, 1.0])]
        v.fit([np.zeros(3)] + [L * d for d in dirs], pic_box(3), pad=0.1)
        g = VGroup(DashedLine(v.p([0, 0, -1.0]), v.p([0, 0, 1.0]), color=C3, stroke_width=4),
                   *[arrow2(v.p([0, 0, 0]), v.p(L * d), c, 7, 0.22) for d, c in zip(dirs, (C1, C2, C3))])
        out.append(VGroup(g, cap(3, MathTex(r"\theta = 90^\circ:\ \text{lock}", font_size=MS))))
        # 5: quaternion
        x0, y0 = cells[4]
        g = VGroup(Text("3 numbers: lock", font_size=TS, color=RED), Text("4 numbers: none", font_size=TS, color=GREEN)
                   ).arrange(DOWN, buff=0.35).move_to([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])
        out.append(VGroup(g, cap(4, Text("quaternion next", font_size=TS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("A B N is R one, times R two, times R three, with the first turn on the right. Read yaw and roll back "
               "with atan2. The body rate is the sum of three angle rates, each on its own axis. At ninety degrees of "
               "pitch, yaw and roll share one axis. And no three numbers avoid a lock everywhere.")
        with self.S(txt, cite="M&C §2.9.6, pp. 55–58; §3.2.5, pp. 74–75; §2.9.2, p. 45", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=VEC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("euler_explorer()  ·  gnclab check m01.L2", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. In the Euler explorer, set the pitch to ninety, and move yaw "
                    "and roll. Then run the lesson check. See you in lesson three.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
