"""m02.L1 - Inertia: composite bodies and principal axes (animated lecture).

Built on the approved M01 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01 L1-L3):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show the closed-form eigenvalues of a
2x2 block (derivation D2), any cylinder moment or the end-face shift of D1,
the two-part "reduced mass" shortcut of the composite drill, any box-inertia
formula (graded function inertia_box), the fix that makes the eigenvector frame
right-handed (lesson exercise), the proof of the parallel-axis theorem (lesson
exercise) or why the validity test needs the principal moments (lesson
exercise). It names them instead. The part inertias are given as numbers.

Course conventions (lesson L1 and M&C; M&C write J for the inertia, the course
writes I): H = I omega about the centre of mass; I = sum m (|rho|^2 I3 - rho rho^T);
I_O = I_cm + m (|r|^2 I3 - r r^T); I_B = A_BN I_N A_BN^T (passive A_BN);
A_PB I_B A_PB^T = diag(I1, I2, I3), rows of A_PB = principal axes in B,
ascending I1 <= I2 <= I3. Every cited narration block is listed in
L1_inertia.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map, matrix_tex)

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


GREYN = GREY_B                    # reference axes
C1, C2, C3 = RED, GREEN, BLUE     # body axes 1, 2, 3 (when two frames are shown)
OM = YELLOW                       # omega
HC = "#58c4dd"                    # angular momentum H (the course's BLUE accent)
CMC = GREEN                       # centre of mass marker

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

def inertia_points(ms, rhos):
    """M&C Eq. (3.64): sum m (|rho|^2 I3 - rho rho^T)."""
    return sum(m * ((r @ r) * np.eye(3) - np.outer(r, r)) for m, r in zip(ms, np.asarray(rhos, float)))


def shift(m, r):
    """The parallel-axis term of M&C Eq. (3.67)."""
    r = np.asarray(r, float)
    return m * ((r @ r) * np.eye(3) - np.outer(r, r))


def R1(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]], float)


def r1(x, nd=1):
    return float(np.round(x, nd)) + 0.0


# chapter 1: a dumbbell, 2 kg at +rho and -rho, rho = (1, 0.5, 0) m
M_DB = 2.0
RHO = np.array([1.0, 0.5, 0.0])
I_DB = inertia_points([M_DB, M_DB], [RHO, -RHO])
assert np.allclose(I_DB, [[1, -2, 0], [-2, 4, 0], [0, 0, 5]])
assert np.isclose(I_DB[0, 0], 2 * M_DB * RHO[1] ** 2) and np.isclose(I_DB[1, 1], 2 * M_DB * RHO[0] ** 2)  # m * distance^2
assert (abs(RHO[1]), abs(RHO[0])) == (0.5, 1.0)                     # distances from b1 and from b2
W1, W2 = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
H1, H2 = I_DB @ W1, I_DB @ W2
assert np.allclose(H1, [1, -2, 0]) and np.allclose(H2, [-2, 4, 0])
assert abs(np.cross(H1, W1)[2]) > 1 and abs(np.cross(H2, W2)[2]) > 1   # not parallel

# chapter 2: bus + panel (part inertias given as numbers, about each part's own CM, bus axes)
M_BUS, I_BUS = 100.0, np.diag([40.0, 30.0, 35.0])
M_PAN, I_PAN = 20.0, np.diag([1.6, 0.2, 1.8])
R_PAN = np.array([0.0, 2.4, 0.6])                                    # panel CM from the bus CM (m)
M_TOT = M_BUS + M_PAN
R_CM = (M_BUS * np.zeros(3) + M_PAN * R_PAN) / M_TOT                 # M&C Eq. (3.54)
assert np.allclose(R_CM, [0, 0.4, 0.1])
I_PAN_O = I_PAN + shift(M_PAN, R_PAN)                                # panel about the bus CM (Eq. 3.67)
assert (r1(I_PAN[0, 0]), r1(I_PAN_O[0, 0])) == (1.6, 124.0)
assert np.isclose(I_PAN_O[0, 0] - I_PAN[0, 0], M_PAN * (R_PAN[1] ** 2 + R_PAN[2] ** 2))
assert all(shift(M_PAN, R_PAN)[k, k] >= 0 for k in range(3))
I_SC = I_BUS + shift(M_BUS, np.zeros(3) - R_CM) + I_PAN + shift(M_PAN, R_PAN - R_CM)   # Eq. (3.68)
assert np.allclose(np.round(I_SC, 1), [[143.6, 0, 0], [0, 36.2, -24.0], [0, -24.0, 132.8]])
# independent check: the same inertia from point clouds (no parallel-axis theorem)
_rng = np.random.default_rng(1)


def _cloud(m, I_diag, center, n=4000):
    """A symmetric point cloud with the given mass and principal moments about its CM."""
    a = np.array(I_diag, float)
    s2 = (a.sum() / 2 - a) / m                                        # second moments sum m x_k^2 = m s2_k
    P = _rng.normal(size=(n, 3))
    P = np.vstack([P, -P])                                            # zero mean
    C = (P.T @ P) / len(P)
    P = P @ np.linalg.inv(np.linalg.cholesky(C)).T                    # whitened: identity covariance
    P = P * np.sqrt(s2)                                               # sum m x_k x_l = m s2_k delta_kl
    return np.full(len(P), m / len(P)), P + center


_mb, _pb = _cloud(M_BUS, np.diag(I_BUS), np.zeros(3))
_mp, _pp = _cloud(M_PAN, np.diag(I_PAN), R_PAN)
_ms, _ps = np.concatenate([_mb, _mp]), np.vstack([_pb, _pp])
_c = (_ms[:, None] * _ps).sum(0) / _ms.sum()
assert np.allclose(_c, R_CM, atol=1e-9)
assert np.allclose(inertia_points(_ms, _ps - _c), I_SC, atol=1e-6)

# chapter 3: I_N = diag(10, 20, 30), frame B = N turned 30 deg about axis 1
I_N = np.diag([10.0, 20.0, 30.0])
A30 = R1(30 * DEGREES)
I_B = A30 @ I_N @ A30.T
assert np.allclose(np.round(I_B, 2), [[10, 0, 0], [0, 22.5, 4.33], [0, 4.33, 27.5]])
assert np.isclose(np.trace(I_B), 60) and np.isclose(np.trace(I_N), 60)
assert np.allclose(np.linalg.eigvalsh(I_B), [10, 20, 30])
_w = A30 @ np.array([0.3, -0.2, 0.5])
assert np.allclose(I_B @ _w, A30 @ (I_N @ np.array([0.3, -0.2, 0.5])))   # H_B = A H_N

# chapter 4: principal axes of the spacecraft
EIG, VEC = np.linalg.eigh(I_SC)
assert np.allclose(np.round(EIG, 1), [30.6, 138.4, 143.6]) and np.all(np.diff(EIG) > 1)
assert np.linalg.det(VEC) < 0                                         # eigh's columns: a left-handed frame here
assert np.allclose(I_SC @ VEC, VEC @ np.diag(EIG))
assert np.allclose(np.abs(VEC[:, 2]), [1, 0, 0])                      # largest moment: b1
TILT = np.degrees(np.arctan2(VEC[2, 0], VEC[1, 0]))
TILT = (TILT + 90) % 180 - 90                                         # axis direction, sign free
assert round(TILT, 1) == 13.2 and round(TILT) == 13
TILT2 = TILT + 90
_e2 = np.array([0, np.cos(np.radians(TILT2)), np.sin(np.radians(TILT2))])
assert np.allclose(np.cross(I_SC @ _e2, _e2), 0, atol=1e-9)
_e1 = np.array([0, np.cos(np.radians(TILT)), np.sin(np.radians(TILT))])
assert np.allclose(I_SC @ _e1, EIG[0] * _e1) and round(EIG[0]) == 31
A_PB = VEC.T.copy()
assert np.allclose(np.abs(A_PB @ I_SC @ A_PB.T - np.diag(EIG)), 0, atol=1e-9)

# chapter 5: triangle inequality
assert EIG[2] <= EIG[0] + EIG[1] and r1(EIG[0] + EIG[1]) == 169.0
assert 6 > 2 + 3
_rng2 = np.random.default_rng(7)
for _ in range(200):                                                   # random bodies always pass
    _m = _rng2.uniform(0.1, 2, 6)
    _p = _rng2.normal(size=(6, 3))
    _ev = np.linalg.eigvalsh(inertia_points(_m, _p))
    assert _ev[2] <= _ev[0] + _ev[1] + 1e-12 and _ev[0] >= -1e-12
_pl = inertia_points([1, 2, 3], [[1, 0, 0], [0, 1, 0], [-1, -1, 0]])  # all mass in one plane
_ev = np.linalg.eigvalsh(_pl)
assert np.isclose(_ev[2], _ev[0] + _ev[1])


# ----------------------------------------------------------------------------
# number formats and helpers
# ----------------------------------------------------------------------------

def fnum(x, d=1):
    x = r1(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=1, **kw):
    body = r" \\ ".join(fnum(v, d) for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", **kw)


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


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


def plane_axes(o, lx, ly, labx, laby, col=GREYN, colx=None, coly=None, neg=0.0, sw=5):
    """Two axis arrows from o (right and up), labels at the tips; optional dashed negative parts."""
    o = np.asarray(o, float)
    colx, coly = colx or col, coly or col
    ax = arrow2(o, o + lx * RIGHT, colx, sw, 0.22)
    ay = arrow2(o, o + ly * UP, coly, sw, 0.22)
    lab_x = MathTex(labx, font_size=MS, color=colx).next_to(ax.get_end(), DOWN, buff=0.15)
    lab_y = MathTex(laby, font_size=MS, color=coly).next_to(ay.get_end(), LEFT, buff=0.15)
    g = VGroup(ax, ay, lab_x, lab_y)
    if neg > 0:
        g.add(DashedLine(o, o + neg * LEFT, color=colx, stroke_width=4, dash_length=0.12),
              DashedLine(o, o + neg * DOWN, color=coly, stroke_width=4, dash_length=0.12))
    return g


def cm_mark(p, r=0.16, color=CMC):
    """Centre-of-mass marker: a ring with a dot."""
    p = np.asarray(p, float)
    return VGroup(Circle(r, color=color, stroke_width=5).move_to(p), Dot(p, radius=0.06, color=color))


class Craft:
    """Side view of the spacecraft in the b2-b3 plane (b2 right, b3 up), scale s units per metre."""

    def __init__(self, o, s):
        self.o, self.s = np.asarray(o, float), s

    def p(self, v23):
        return self.o + self.s * np.array([v23[0], v23[1], 0.0])

    def body(self, pan_angle=0.0):
        s = self.s
        bus = Square(1.0 * s, color=WHITE, stroke_width=5, fill_color=GREY_E, fill_opacity=1).move_to(self.o)
        pc = self.p(R_PAN[1:])
        pan = Rectangle(width=0.95 * s, height=0.09 * s, color=HC, stroke_width=4, fill_color=HC,
                        fill_opacity=0.8).move_to(pc)
        if pan_angle:
            pan.rotate(pan_angle, about_point=pc)
        inner = pc - 0.475 * s * np.array([np.cos(pan_angle), np.sin(pan_angle), 0.0])
        boom = Line(self.p([0.5, 0.3]), inner, color=GREY_B, stroke_width=5)
        bus.audit_ok = pan.audit_ok = boom.audit_ok = True
        return VGroup(boom, bus, pan)


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m02.L1"
    title = "Inertia: composite bodies and principal axes"

    # -- checks (as in M01) ----------------------------------------------------------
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

    # -- timing helpers (as in M01) --------------------------------------------------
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
        self.ch_what()
        self.ch_shift()
        self.ch_frame()
        self.ch_principal()
        self.ch_valid()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def pencil(self, length=4.6, h=0.5):
        body = Rectangle(width=length, height=h, color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1)
        tip = Polygon(body.get_corner(UR), body.get_corner(DR), body.get_right() + 0.6 * RIGHT,
                      color=WHITE, stroke_width=5, fill_color=GREY_D, fill_opacity=1)
        return VGroup(body, tip)

    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 2 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # intended spin about the long axis, then a flat spin
        pc = np.array([-3.6, -1.2, 0])
        pen = self.pencil(4.0).move_to(pc)
        axis = DashedLine(pc + 2.7 * LEFT, pc + 2.9 * RIGHT, color=GREEN, stroke_width=4, dash_length=0.14)
        swirl = Arc(radius=0.55, start_angle=-0.3 * PI, angle=1.6 * PI, color=GREEN, stroke_width=6)
        swirl.add_tip(tip_length=0.2)
        swirl.stretch(0.35, 0).move_to(pc + 1.4 * LEFT)
        swirl.audit_ok = True
        lab1 = Text("intended spin", font_size=TS, color=GREEN).move_to(pc + np.array([0, -1.2, 0]))
        cap = Text("pencil shape (sketch)", font_size=TS, color=GREY_B).move_to(pc + np.array([0, 1.05, 0]))
        fc = np.array([2.9, -0.8, 0])
        pen2 = self.pencil(2.8, 0.42).move_to(fc)
        ring = VGroup(Circle(0.2, color=RED, stroke_width=5).move_to(fc), Dot(fc, radius=0.07, color=RED))
        ring.audit_ok = True
        lab2 = Text("flat spin", font_size=TS, color=RED).move_to([5.4, -2.4, 0])
        txt = ("Welcome to Module two. Explorer one, the first satellite the United States launched successfully, "
               "was shaped like a pencil. It was meant to spin about its long axis. Instead, it ended up in a flat "
               "spin, turning about an axis at right angles to that one.")
        with self.S(txt, cite="M&C §3.3.3.2, p. 88") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(pen), FadeIn(cap), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(axis), Create(swirl), FadeIn(lab1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(pen2), FadeIn(ring), FadeIn(lab2), run_time=1.0)
            self.play(Rotate(pen2, angle=PI, about_point=fc), run_time=max(1.5, min(3.0, t.remaining - 0.5)),
                      rate_func=linear)

        txt = ("The book traces this to energy loss in its flexible wire antennas. Which axis it ends up on depends "
               "on the moments of inertia. That is lesson two. Today, you build the inertia itself.")
        with self.S(txt, cite="M&C §3.3.3.2, p. 88") as t:
            T = self.sent_times(t, txt)
            self.play(Rotate(pen2, angle=PI, about_point=fc), run_time=2.0, rate_func=linear)
            self.at(t, T[1][0])
            self.play(Indicate(lab2, color=RED, scale_factor=1.15), run_time=1.2)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is where you are. Module two, lesson one. Module one showed how the attitude follows from "
               "omega. Now you learn where omega comes from. Lesson two brings Euler's equations, and in Module "
               "seven you control the attitude.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(mods[0], color=WHITE, scale_factor=1.08), run_time=1.5)
            self.at(t, T[4][0])
            self.play(Indicate(lessons[1], color=WHITE, scale_factor=1.08), run_time=1.4)
            self.play(Circumscribe(mods[6], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of M01 L4 -------------------------------------------------------
        h_back = band_title("From Module 1, lesson 4")
        th = self.l4_thumbs()
        txt = ("Here is a quick look back at lesson four of Module one. Kinematics gives the attitude from the rate, "
               "without any torques. The quaternion rate is omega times q, divided by two. And Runge Kutta four "
               "takes four slopes for every step.")
        with self.S(txt, cite="M&C Ch. 3, p. 67; §3.2.1, p. 71, Eq. (3.18); Vallado §8.5, p. 529, Eq. (8-6)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ build a spacecraft's inertia from its parts", font_size=MS),
            Tex(r"2 $\,\cdot\,$ write an inertia matrix in another frame", font_size=MS),
            Tex(r"3 $\,\cdot\,$ find the principal axes, and test a matrix", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, build the inertia of a spacecraft from its parts. "
               "Second, write an inertia matrix in another frame. Third, find the principal moments, and test "
               "whether a matrix can be an inertia at all.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["What inertia does", "Shift and add", "Turning the frame", "Principal axes",
                        "Which matrices are possible", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            x0 = CX0 + cw * i
            if mob.width > cw - 0.25:
                mob.scale_to_fit_width(cw - 0.25)
            return mob.move_to([x0 + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.7, 0])
        # 1: rate in, attitude out
        c = mid(0)
        g = VGroup(MathTex(r"\boldsymbol\omega(t)", font_size=MT, color=OM).move_to(c + 1.0 * UP),
                   arrow2(c + 0.45 * UP, c + 0.65 * DOWN, WHITE, 6, 0.24),
                   MathTex(r"\mathbf q(t)", font_size=MT, color=WHITE).move_to(c + 1.15 * DOWN))
        out.append(VGroup(g, cap(0, Text("only kinematics", font_size=TS, color=GREY_B))))
        # 2: the kinematic equation (course form)
        g = MathTex(r"\dot{\mathbf q} = \tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes\mathbf q",
                    font_size=MT).move_to(mid(1))
        out.append(VGroup(g, cap(1, Text("newest turn left", font_size=TS, color=GREY_B))))
        # 3: RK4, four slopes per step
        c = mid(2)
        xs = np.linspace(-1.5, 1.5, 40)
        f = lambda x: 0.35 * np.sin(1.3 * x) + 0.12 * x
        curve = VMobject(stroke_color=WHITE, stroke_width=5).set_points_smoothly([c + np.array([x, f(x), 0]) for x in xs])
        g = VGroup(curve)
        # four distinct slope segments (two different ones at the midpoint, as in Vallado Fig. 8-2), lifted off the curve
        for x, dd in ((-1.2, 0.0), (0.0, 0.45), (0.0, -0.45), (1.2, 0.0)):
            d = 0.35 * 1.3 * np.cos(1.3 * x) + 0.12 + dd
            u = np.array([1, d, 0]) / np.hypot(1, d)
            p = c + np.array([x, f(x) + 0.22, 0])
            g.add(Line(p - 0.42 * u, p + 0.42 * u, color=OM, stroke_width=6))
        g.add(*[Dot(c + np.array([x, f(x), 0]), radius=0.08, color=OM) for x in (-1.2, 0.0, 1.2)])
        out.append(VGroup(g, cap(2, Text("RK4: 4 slopes", font_size=TS, color=GREY_B))))
        return out

    # ==================================================================
    # 1 · What inertia does
    # ==================================================================
    def ch_what(self):
        h = self.heading("1 · What inertia does")
        # translation: p = m v, parallel
        pm = np.array([LX - 1.4, 0.3, 0])
        dot = Dot(pm, radius=0.22, color=WHITE)
        va = arrow2(pm, pm + 1.6 * RIGHT + 0.5 * UP, OM, 7, 0.26)
        pa = arrow2(pm + 0.7 * DOWN, pm + 0.7 * DOWN + 2.6 * (np.array([1.6, 0.5, 0]) / 1.676), HC, 7, 0.26)
        vl = MathTex(r"\mathbf v", font_size=MS, color=OM).next_to(va.get_end(), UP, buff=0.15)
        pl = MathTex(r"\mathbf p = m\mathbf v", font_size=MS, color=HC).next_to(pa.get_end(), RIGHT, buff=0.2)
        same = Text("same direction", font_size=TS, color=GREY_B).move_to([LX, -2.2, 0])
        hf = MathTex(r"\mathbf H", "=", "I", r"\boldsymbol\omega", font_size=64).move_to([RX, 0.6, 0])
        hf[0].set_color(HC)
        hf[3].set_color(OM)
        hcap = Text("about the center of mass", font_size=TS, color=GREY_B).move_to([RX, -0.6, 0])
        txt = ("In Module one, the rate omega was given. Now you ask where it comes from. A moving mass has momentum, "
               "mass times velocity, and it points along the velocity. A turning body has angular momentum H. It is "
               "the inertia matrix, times omega.")
        with self.S(txt, cite="M&C Ch. 3, p. 67; §3.3.2, p. 81, Eq. (3.66)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h)], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(dot), GrowArrow(va), FadeIn(vl), run_time=1.2)
            self.play(GrowArrow(pa), FadeIn(pl), FadeIn(same), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(hf), FadeIn(hcap), run_time=1.5)

        # the dumbbell
        o = np.array([LX, -0.5, 0])
        s = 1.6
        ax = plane_axes(o, 2.9, 3.0, r"\mathbf b_1", r"\mathbf b_2", neg=2.9)
        p1, p2 = o + s * RHO, o - s * RHO
        rod = Line(p2, p1, color=GREY_B, stroke_width=8)
        masses = VGroup(Dot(p1, radius=0.24, color=WHITE), Dot(p2, radius=0.24, color=WHITE))
        mlab = MathTex(r"2\ \mathrm{kg}", font_size=MS).next_to(p1, UR, buff=0.2)
        rod.audit_ok = True
        wa = arrow2(o, o + 2.0 * RIGHT, OM, 10, 0.3)
        wa.audit_ok = True
        wl = MathTex(r"\boldsymbol\omega", font_size=56, color=OM).move_to(o + np.array([1.5, -0.45, 0]))
        HS = 0.6
        dumb = VGroup(ax, rod, masses)
        hq = MathTex(r"\mathbf H = \;?", font_size=56, color=HC).move_to([RX, -2.0, 0])
        with self.S("Here is a dumbbell, spinning about b one. Which way does its angular momentum point?",
                    tone="question") as t:
            self.swap([FadeIn(dumb), FadeIn(mlab), GrowArrow(wa), FadeIn(wl),
                       hf.animate.move_to([RX, 2.2, 0]), FadeIn(hq)], keep=[h, hf], rt=1.2)
        self.wait(PAUSE)

        defn = MathTex(r"I = \sum_i m_i\left(\|\boldsymbol\rho_i\|^2 I_3 - \boldsymbol\rho_i\boldsymbol\rho_i^T\right)",
                       font_size=MT).move_to([RX, 0.7, 0])
        rhoa = arrow2(o, p1, WHITE, 5, 0.2)
        rhoa.audit_ok = True
        rhol = MathTex(r"\boldsymbol\rho", font_size=MS).move_to(o + s * RHO * 0.5 + np.array([-0.15, 0.45, 0]))
        txt = ("Let's build I and find out. The inertia adds up every mass, times a matrix made from its position, "
               "rho. Here, rho is measured from the center of mass.")
        with self.S(txt, cite="M&C §3.3.2, p. 80, Eq. (3.64)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(hq), run_time=0.6)
            self.at(t, T[1][0])
            self.play(Write(defn), run_time=2.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(rhoa), FadeIn(rhol), run_time=1.2)

        # distances from the axes
        d1 = VGroup(DashedLine(p1, [p1[0], o[1], 0], color=RED, stroke_width=5, dash_length=0.1),
                    DashedLine(p2, [p2[0], o[1], 0], color=RED, stroke_width=5, dash_length=0.1))
        d1l = MathTex(r"0.5\ \mathrm{m}", font_size=MS, color=RED).next_to(d1[1], LEFT, buff=0.12)
        d2 = VGroup(DashedLine(p1, [o[0], p1[1], 0], color=GREEN, stroke_width=5, dash_length=0.1),
                    DashedLine(p2, [o[0], p2[1], 0], color=GREEN, stroke_width=5, dash_length=0.1))
        d2l = MathTex(r"1\ \mathrm{m}", font_size=MS, color=GREEN).next_to(d2[1], DOWN, buff=0.15)
        for m_ in (d1, d2):
            for x in m_:
                x.audit_ok = True
        diag = MathTex(r"I_{11} = \sum_i m_i\,(\rho_{i2}^2 + \rho_{i3}^2)", font_size=MS).move_to([RX, -0.6, 0])
        off = MathTex(r"I_{12} = -\sum_i m_i\,\rho_{i1}\rho_{i2}", font_size=MS, color=RED).move_to([RX, -1.9, 0])
        txt = ("In plain words, each diagonal element is a moment of inertia. It adds up each mass, times its "
               "squared distance from that axis. Here, the masses sit half a meter from b one, and one meter from b two. Off "
               "the diagonal, the elements carry a minus sign.")
        with self.S(txt, cite="M&C §3.3.2, p. 81, Eq. (3.69)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(diag)], keep=[h, hf, defn, dumb, mlab, wa, wl], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(d1), FadeIn(d1l), run_time=1.2)
            self.play(Create(d2), FadeIn(d2l), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(off), run_time=1.0)

        mat = VGroup(MathTex("I =", font_size=MT), matrix_tex(I_DB, decimals=0, font_size=MT)).arrange(RIGHT, buff=0.25)
        mat.move_to([RX, 0.1, 0])
        unit_ = MathTex(r"\mathrm{kg\,m^2}", font_size=MS, color=GREY_B).next_to(mat, RIGHT, buff=0.2)
        hres = VGroup(MathTex(r"\mathbf H =", font_size=MT, color=HC), colv(H1, d=0, font_size=MT, color=HC)
                      ).arrange(RIGHT, buff=0.2).move_to([RX, -2.0, 0])
        Ha = arrow2(o, o + HS * s / 1.6 * np.array([H1[0], H1[1], 0]) * 1.25, HC, 10, 0.3)
        Hl = MathTex(r"\mathbf H", font_size=56, color=HC).next_to(Ha.get_end(), RIGHT, buff=0.15)
        txt = ("Let's compute it. Each mass is two kilograms. The diagonal is one, four and five. The off-diagonal "
               "element is minus two. Multiply by omega, and H is one, minus two, zero. It points mostly along "
               "minus b two, far away from omega.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(mat[0])], keep=[h, hf, dumb, mlab, wa, wl, d1, d2, d1l, d2l], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(mat[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(mat[1], color=RED, scale_factor=1.05), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(hres), run_time=1.0)
            self.play(GrowArrow(Ha), FadeIn(Hl), run_time=1.5)

        conv = VGroup(Text("products of inertia:", font_size=TX),
                      MathTex(r"I_{k\ell}\ \text{ or }\ -I_{k\ell}\,?", font_size=MT, color=RED),
                      Text("note point and frame", font_size=TX, color=OM)).arrange(DOWN, buff=0.35)
        conv.move_to([RX, 0.2, 0])
        txt = ("Here is a trap. Some authors call the off-diagonal elements the products of inertia. Others use "
               "their negatives. So check the sign convention of every data sheet. And always note the reference "
               "point, and the frame.")
        with self.S(txt, cite="M&C §3.3.2, p. 82 and footnote 6; p. 80") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(conv[0])], keep=[h, hf, dumb, mlab, wa, wl, Ha, Hl], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(conv[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(conv[2]), run_time=1.0)

        wa2 = arrow2(o, o + 2.0 * UP, OM, 10, 0.3)
        wa2.audit_ok = True
        wl2 = MathTex(r"\boldsymbol\omega", font_size=56, color=OM).move_to(o + np.array([0.45, 1.55, 0]))
        qq = MathTex(r"\boldsymbol\omega \parallel \mathbf b_2:\ \ \mathbf H \parallel \boldsymbol\omega\,?",
                     font_size=MT, color=OM).move_to([RX, 0.4, 0])
        with self.S("Time for a quick check. Now spin it about b two. Does H line up with omega?",
                    tone="question") as t:
            self.swap([FadeIn(qq), ReplacementTransform(wa, wa2), ReplacementTransform(wl, wl2)],
                      keep=[h, hf, dumb, mlab, wa, wl], rt=1.2)
        self.wait(QPAUSE)

        Ha2 = arrow2(o, o + HS * s / 1.6 * np.array([H2[0], H2[1], 0]) * 1.0, HC, 10, 0.3)
        Hl2 = MathTex(r"\mathbf H", font_size=56, color=HC).next_to(Ha2.get_end(), LEFT, buff=0.15)
        hres2 = VGroup(MathTex(r"\mathbf H =", font_size=MT, color=HC), colv(H2, d=0, font_size=MT, color=HC)
                       ).arrange(RIGHT, buff=0.2).move_to([RX, -1.6, 0])
        txt = "No. Now H is minus two, four, and zero. It leans toward minus b one."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(hres2), run_time=1.0)
            self.play(GrowArrow(Ha2), FadeIn(Hl2), run_time=1.5)
            with self.key_after(t, "H is the inertia matrix, times omega. In general, H and omega point in "
                                   "different directions.", cite="M&C Ch. 3, p. 67; §3.3.2, p. 81, Eq. (3.66)") as t2:
                self.seq(t2, [(Circumscribe(hf, color=HC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 2 · Shift and add
    # ==================================================================
    def ch_shift(self):
        h = self.heading("2 · Shift and add")
        cr = Craft([-5.0, -0.7, 0], 1.45)
        body = cr.body()
        O = cr.p([0, 0])
        Pc = cr.p(R_PAN[1:])
        ax = VGroup(arrow2(cr.p([-1.05, -1.35]), cr.p([-0.1, -1.35]), GREYN, 5, 0.2),
                    arrow2(cr.p([-1.05, -1.35]), cr.p([-1.05, -0.4]), GREYN, 5, 0.2))
        ax.add(MathTex(r"\mathbf b_2", font_size=MS, color=GREYN).next_to(ax[0].get_end(), RIGHT, buff=0.12),
               MathTex(r"\mathbf b_3", font_size=MS, color=GREYN).next_to(ax[1].get_end(), RIGHT, buff=0.12))
        cms = VGroup(cm_mark(O, color=WHITE), cm_mark(Pc, color=WHITE))
        labs = VGroup(Text("bus 100 kg", font_size=TS).next_to(cr.p([0, 0.5]), UP, buff=0.2),
                      Text("panel 20 kg", font_size=TS, color=HC).next_to(cr.p([2.4, 0.65]), UP, buff=0.45))
        own = VGroup(Text("given: each part", font_size=TX, color=GREY_B),
                     Text("about its own CM", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.15).move_to([RX, 2.15, 0])
        txt = ("Suppose you know each part's inertia about that part's own center of mass. But the spacecraft "
               "turns about its overall center of mass. How do you move the reference point?")
        with self.S(txt, cite="M&C §3.3.2, p. 81, Eq. (3.68)", tone="question") as t:
            self.swap([FadeIn(h), FadeIn(body), FadeIn(cms), FadeIn(labs), FadeIn(ax)], rt=1.2)
            self.seq(t, [(FadeIn(own), 1.0)])
        self.wait(PAUSE)

        pat = MathTex(r"I_O", "=", r"I_{cm}", "+", r"m\left(\|\mathbf r\|^2 I_3 - \mathbf r\mathbf r^T\right)",
                      font_size=MT).move_to([RX, 0.9, 0])
        pat[4].set_color(OM)
        ra = arrow2(O, Pc, OM, 7, 0.26)
        ra.audit_ok = True
        rl = MathTex(r"\mathbf r", font_size=56, color=OM).move_to((O + Pc) / 2 + np.array([0.1, -0.45, 0]))
        Ol = MathTex("O", font_size=MS).move_to(O + np.array([-0.3, -0.38, 0]))
        txt = ("Use the parallel axis theorem. Keep the part's own inertia, and add its mass, times the same kind of "
               "matrix. This time it is built from r, the offset of the part's center of mass.")
        with self.S(txt, cite="M&C §3.3.2, p. 81, Eq. (3.67)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pat[:3])], keep=[h, body, cms, labs, ax], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(pat[3:]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(GrowArrow(ra), FadeIn(rl), FadeIn(Ol), run_time=1.5)

        qs = Text("smaller moment possible?", font_size=TX, color=OM).move_to([RX, -0.6, 0])
        with self.S("Before I show it. Can this shift ever make a moment smaller?", tone="question") as t:
            self.seq(t, [(FadeIn(qs), 1.0)])
        self.wait(PAUSE)

        dd = MathTex(r"m\left(\|\mathbf r\|^2 - r_k^2\right) \ge 0", font_size=MT, color=GREEN).move_to([RX, -0.6, 0])
        _ang = np.arctan2(*(Pc - O)[1::-1])
        circ = DashedVMobject(Arc(np.linalg.norm(Pc - O), _ang - 0.55, 0.47, arc_center=O, color=OM, stroke_width=5),
                              num_dashes=8)
        circ.audit_ok = True
        num = MathTex(rf"I_{{11}}:\ {I_PAN[0, 0]:.1f}\ \to\ {I_PAN_O[0, 0]:.1f}", font_size=MT, color=HC)
        num.move_to([RX, -2.1, 0])
        txt = ("No. Each diagonal term of the shift is the mass, times the squared distance from that axis. That is "
               "never negative. For the panel, the moment about the first axis grows from one point six to one "
               "hundred twenty four.")
        with self.S(txt, cite="M&C §3.3.2, p. 81, Eq. (3.67)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qs), FadeIn(dd), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(circ), run_time=1.5)
            self.play(FadeIn(num), run_time=1.0)

        # composite
        cmc = cr.p(R_CM[1:])
        cmk = cm_mark(cmc, r=0.2, color=CMC)
        steps = VGroup(Text("1. total mass and CM", font_size=TX),
                       Text("2. shift each part to the CM", font_size=TX),
                       Text("3. add", font_size=TX)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        steps.move_to([RX, 1.2, 0])
        cmf = MathTex(r"\mathbf r_{cm} = \frac{\sum_k m_k\mathbf r_k}{\sum_k m_k}", font_size=MT).move_to([RX, -1.5, 0])
        sh2 = VGroup(arrow2(cmc, O, CMC, 5, 0.18), arrow2(cmc, Pc, CMC, 5, 0.18))
        for x in sh2:
            x.audit_ok = True
        txt = ("Now the whole spacecraft, in three steps. First, add the masses, and find the overall center of mass. "
               "Then shift each part to that point. Then add them all up. The book says this is how inertias are "
               "computed in practice.")
        with self.S(txt, cite="M&C §3.3.1, p. 78, Eq. (3.54); §3.3.2, p. 81, Eq. (3.68)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(steps[0])], keep=[h, body, cms, labs, ax], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(cmf), FadeIn(cmk), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(steps[1]), Create(sh2), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[2]), run_time=0.8)

        cmv = VGroup(MathTex(r"\mathbf r_{cm} =", font_size=MT), colv(R_CM, d=1, font_size=MT)).arrange(RIGHT, buff=0.2)
        cmv.move_to([RX, 1.6, 0])
        tot = VGroup(MathTex("I =", font_size=MT), matrix_tex(I_SC, decimals=1, font_size=MT)).arrange(RIGHT, buff=0.25)
        if tot.width > RBOX[1] - RBOX[0] - 0.2:
            tot.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(tot)
        tot.move_to([RX, -1.3, 0])
        gl = tot[1][0]
        mins = [i for i, g in enumerate(gl) if g.width > 3.5 * g.height and g.height < 0.1]
        assert len(mins) == 2, mins          # the two -24.0 entries are the only negatives
        rowb = VGroup(*[SurroundingRectangle(VGroup(*gl[i:i + 5]), color=RED, stroke_width=5, buff=0.08) for i in mins])
        txt = ("Let's compute it. The center of mass moves zero point four meters toward the panel, and zero point "
               "one up. Here is the total inertia. Note the minus twenty four. The offset of the panel put it there.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cmv)], keep=[h, body, cms, labs, ax, cmk, sh2], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tot), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(rowb), run_time=1.2)

        body_t = cr.body(pan_angle=25 * DEGREES)
        qq = Text("panel mounted at an angle:", font_size=TX, color=OM).move_to([RX, 1.0, 0])
        qq2 = Text("add its matrix right away?", font_size=TX, color=OM).move_to([RX, 0.3, 0])
        with self.S("Time for a quick check. The panel is mounted at an angle. Can you add its matrix right away?",
                    tone="question") as t:
            self.swap([ReplacementTransform(body, body_t), FadeIn(qq), FadeIn(qq2)],
                      keep=[h, body, labs, ax, cmk], rt=1.2)
        self.wait(QPAUSE)

        no = VGroup(Text("No: same frame first", font_size=TX, color=RED),
                    Text("turn its matrix", font_size=TX), Text("into the bus frame", font_size=TX)
                    ).arrange(DOWN, buff=0.2)
        no.move_to([RX, -1.4, 0])
        txt = ("No. All parts must use the same frame before you add them. So first, turn the panel's matrix into "
               "the bus frame. That is the next idea.")
        with self.S(txt, cite="M&C §3.3.2, p. 81, Eq. (3.68)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(no[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(no[1:]), run_time=1.0)
            with self.key_after(t, "Shift every part to the overall center of mass, in one common frame, then add. "
                                   "A shift never makes a moment smaller.",
                                cite="M&C §3.3.2, p. 81, Eqs. (3.67), (3.68)") as t2:
                keyf = MathTex(r"I = \sum_k \left[\,I_k + m_k\left(\|\mathbf d_k\|^2 I_3 - \mathbf d_k\mathbf d_k^T\right)\right]",
                               font_size=MS, color=GREEN)
                keyf.move_to([0, 2.3, 0])
                self.swap([FadeOut(qq), FadeOut(qq2), FadeIn(keyf)], keep=[h, body_t, labs, ax, cmk, no], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=OM, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 3 · Turning the frame
    # ==================================================================
    def ch_frame(self):
        h = self.heading("3 · Turning the frame")
        o = np.array([LX + 0.2, -0.6, 0])
        L = 2.3
        blk = Rectangle(width=2.6, height=1.3, color=WHITE, stroke_width=5, fill_color=GREY_E, fill_opacity=1).move_to(o)
        blk.audit_ok = True
        Nax = VGroup(arrow2(o, o + L * RIGHT, GREYN, 5, 0.22), arrow2(o, o + L * UP, GREYN, 5, 0.22))
        Nax.add(MathTex(r"\mathbf n_2", font_size=MS, color=GREYN).next_to(Nax[0].get_end(), DOWN, buff=0.15),
                MathTex(r"\mathbf n_3", font_size=MS, color=GREYN).next_to(Nax[1].get_end(), LEFT, buff=0.15))
        a = 30 * DEGREES
        b2d = np.array([np.cos(a), np.sin(a), 0])          # row 2 of R1(30): b2 = (0, cos, sin) in N
        b3d = np.array([-np.sin(a), np.cos(a), 0])         # row 3: b3 = (0, -sin, cos)
        assert np.allclose(A30[1, 1:], b2d[:2]) and np.allclose(A30[2, 1:], b3d[:2])
        Bax = VGroup(arrow2(o, o + L * b2d, C2, 7, 0.24), arrow2(o, o + L * b3d, C3, 7, 0.24))
        Bax.add(MathTex(r"\mathbf b_2", font_size=MS, color=C2).move_to(o + (L + 0.35) * b2d),
                MathTex(r"\mathbf b_3", font_size=MS, color=C3).move_to(o + (L + 0.35) * b3d))
        arc = Arc(1.65, 0, a, arc_center=o, color=OM, stroke_width=5)
        al = MathTex(r"30^\circ", font_size=MS, color=OM).move_to(o + 2.15 * np.array([np.cos(a / 2), np.sin(a / 2), 0]))
        for x in (Nax[0], Nax[1], Bax[0], Bax[1], arc):
            x.audit_ok = True
        q = VGroup(Text("same body, same point,", font_size=TX, color=GREY_B),
                   Text("new frame", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.15).move_to([RX, 2.15, 0])
        txt = "Same body, same point, but a new frame. The numbers in I change. But how?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h), FadeIn(blk), FadeIn(Nax), FadeIn(q)], rt=1.0)
            self.seq(t, [([FadeIn(Bax), Create(arc), FadeIn(al)], 1.2)])
        self.wait(PAUSE)

        l1 = VGroup(MathTex(r"\mathbf H_B = A_{BN}\mathbf H_N", font_size=MS),
                    MathTex(r"\boldsymbol\omega_B = A_{BN}\boldsymbol\omega_N", font_size=MS)
                    ).arrange(DOWN, buff=0.25).move_to([RX, 0.6, 0])
        l2 = MathTex(r"I_B", "=", r"A_{BN}", r"\,I_N\,", r"A_{BN}^T", font_size=60).move_to([RX, -0.9, 0])
        l2[2].set_color(OM)
        l2[4].set_color(OM)
        txt = ("H and omega are vectors. In the new frame, both are multiplied by A B N. Put that into H equals I "
               "omega. The matrix gets A B N on the left, and the transpose on the right.")
        with self.S(txt, cite="M&C §3.3.2, pp. 80–81, Eq. (3.66) and footnote 5; §2.4, p. 28, Eq. (2.52)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(l1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Write(l2), run_time=1.8)

        mN = VGroup(MathTex(r"I_N =", font_size=MS), matrix_tex(I_N, decimals=0, font_size=MS)).arrange(RIGHT, buff=0.2)
        mB = VGroup(MathTex(r"I_B =", font_size=MS), matrix_tex(I_B, decimals=2, font_size=MS)).arrange(RIGHT, buff=0.2)
        mN.move_to([RX, 1.5, 0])
        mB.move_to([RX, -1.3, 0])
        ar = arrow2([RX - 1.6, 0.55, 0], [RX - 1.6, -0.2, 0], OM, 6, 0.22)
        arl = MathTex(r"A_{BN}=R_1(30^\circ)", font_size=MS, color=OM).next_to(ar, RIGHT, buff=0.2)
        offb = VGroup(*[SurroundingRectangle(mB[1], color=RED, stroke_width=5, buff=0.02)])
        txt = ("Let's compute it. In N, the moments are ten, twenty and thirty. Turn the frame thirty degrees about "
               "the first axis. Off-diagonal elements appear, four point three three.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(mN)], keep=[h, blk, Nax, Bax, arc, al], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(ar), FadeIn(arl), FadeIn(mB), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(mB[1], color=RED, scale_factor=1.05), run_time=1.2)

        tq = Text("sum of the diagonal?", font_size=TX, color=OM).move_to([LX, -2.6, 0])
        with self.S("Before I show it. What happens to the sum of the diagonal?", tone="question") as t:
            self.seq(t, [(FadeIn(tq), 1.0)])
        self.wait(PAUSE)

        tr = VGroup(MathTex(r"10+20+30 = 60", font_size=MS, color=GREEN),
                    MathTex(r"10+22.5+27.5 = 60", font_size=MS, color=GREEN)).arrange(DOWN, buff=0.2)
        tr.move_to([LX, -2.45, 0])
        ev = MathTex(r"\text{eigenvalues: } 10,\ 20,\ 30", font_size=MS, color=GREEN).move_to([LX, 2.2, 0])
        txt = ("It stays sixty. The trace does not change, by the cyclic rule for traces. The eigenvalues do not "
               "change either. That gives you a free test for your code.")
        with self.S(txt, cite="M&C §2.1, p. 20, Eq. (2.11c); §3.3.2, p. 82, Eq. (3.70)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(tq), FadeIn(tr), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeOut(VGroup(blk, Nax, Bax, arc, al)), FadeIn(ev), run_time=1.2)
            with self.key_after(t, "The inertia turns with A B N on both sides. Its trace and its eigenvalues stay "
                                   "the same.", cite="M&C §3.3.2, p. 81, Eq. (3.66); §2.1, p. 20, Eq. (2.11c)") as t2:
                keyf = MathTex(r"I_B = A_{BN}\,I_N\,A_{BN}^T", font_size=60, color=GREEN).move_to([LX, 0.0, 0])
                self.swap([FadeIn(keyf)], keep=[h, mN, mB, ar, arl, tr, ev], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=OM, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 4 · Principal axes
    # ==================================================================
    def dial(self, c, R, th):
        """omega (unit, angle th in the b2-b3 plane) and the direction of H = I omega."""
        c = np.asarray(c, float)

        def wdir():
            a = th.get_value() * DEGREES
            return np.array([np.cos(a), np.sin(a), 0])

        def hdir():
            a = th.get_value() * DEGREES
            hv = I_SC @ np.array([0, np.cos(a), np.sin(a)])
            v = np.array([hv[1], hv[2], 0])
            return v / np.linalg.norm(v)
        base = VGroup(Circle(R, color=GREY_D, stroke_width=4).move_to(c),
                      DashedLine(c + (R + 0.25) * LEFT, c + (R + 0.25) * RIGHT, color=GREYN, stroke_width=4, dash_length=0.12),
                      DashedLine(c + (R + 0.25) * DOWN, c + (R + 0.25) * UP, color=GREYN, stroke_width=4, dash_length=0.12))
        # axis names on a small triad at the lower left, so they never meet the H and omega labels
        base.add(plane_axes(c + np.array([-R - 0.6, -R + 0.05, 0]), 0.7, 0.7, r"\mathbf b_2", r"\mathbf b_3", sw=4))
        for x in base[:3]:
            x.audit_ok = True
        Ha = always_redraw(lambda: arrow2(c, c + R * hdir(), HC, 10, 0.3))
        Wa = always_redraw(lambda: arrow2(c, c + R * wdir(), OM, 7, 0.26))
        perp = lambda d: np.array([-d[1], d[0], 0])
        Hl = always_redraw(lambda: MathTex(r"\mathbf H", font_size=MS, color=HC)
                           .move_to(c + (R + 0.45) * hdir() + 0.32 * perp(hdir())))
        Wl = always_redraw(lambda: MathTex(r"\boldsymbol\omega", font_size=MS, color=OM)
                           .move_to(c + (R + 0.45) * wdir() - 0.32 * perp(wdir())))
        for m in (Ha, Wa):
            m.audit_ok = True
        return base, VGroup(Ha, Wa, Hl, Wl)

    def ch_principal(self):
        h = self.heading("4 · Principal axes")
        cr = Craft([-5.4, -0.6, 0], 1.3)
        body = cr.body()
        cmc = cr.p(R_CM[1:])
        cmk = cm_mark(cmc, r=0.18)
        sc_cap = Text("our spacecraft", font_size=TS, color=GREY_B).move_to([LX, -2.6, 0])
        c = np.array([RX, -0.65, 0])
        R = 1.7
        th = ValueTracker(60.0)
        base, live = self.dial(c, R, th)
        dcap = Text("H shown as a direction", font_size=TS, color=GREY_B).move_to([RX, 2.4, 0])
        txt = "Back to our spacecraft. Is there a spin direction where H and omega line up?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h), FadeIn(body), FadeIn(cmk), FadeIn(sc_cap), FadeIn(base), FadeIn(live),
                       FadeIn(dcap)], rt=1.2)
        self.wait(PAUSE)

        p1 = DashedLine(c - (R + 0.1) * np.array([np.cos(TILT * DEGREES), np.sin(TILT * DEGREES), 0]),
                        c + (R + 0.1) * np.array([np.cos(TILT * DEGREES), np.sin(TILT * DEGREES), 0]),
                        color=WHITE, stroke_width=5, dash_length=0.12)
        p2 = DashedLine(c - (R + 0.1) * np.array([np.cos(TILT2 * DEGREES), np.sin(TILT2 * DEGREES), 0]),
                        c + (R + 0.1) * np.array([np.cos(TILT2 * DEGREES), np.sin(TILT2 * DEGREES), 0]),
                        color=WHITE, stroke_width=5, dash_length=0.12)
        p1.audit_ok = p2.audit_ok = True
        txt = ("Watch omega turn in this plane. H follows, but off to the side. At two directions, the arrows line "
               "up. The book puts it this way. H and omega are parallel exactly when the body spins about a "
               "principal axis.")
        with self.S(txt, cite="M&C §3.3.2, p. 83") as t:
            T = self.sent_times(t, txt)
            self.play(th.animate(rate_func=smooth).set_value(TILT), run_time=max(2.5, T[2][0] - 0.3))
            self.play(Create(p1), run_time=1.0)
            self.play(th.animate(rate_func=smooth).set_value(TILT2), run_time=2.5)
            self.play(Create(p2), run_time=1.0)

        f = MathTex(r"A_{PB}\,I_B\,A_{PB}^T = \mathrm{diag}(I_1,\,I_2,\,I_3)", font_size=MT).move_to([0, 1.5, 0])
        names = VGroup(Text("eigenvectors: principal axes", font_size=TX, color=WHITE),
                       Text("eigenvalues: principal moments", font_size=TX, color=WHITE)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([0, -0.4, 0])
        rows = Tex(r"rows of $A_{PB}$: the axes, in B components", font_size=MS, color=GREY_B).move_to([0, -2.2, 0])
        txt = ("These directions are the eigenvectors of I. The eigenvalues are the principal moments. In the "
               "principal frame, I is diagonal.")
        with self.S(txt, cite="M&C §3.3.2, p. 82, Eqs. (3.70), (3.71)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(names[0])], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(names[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(f), FadeIn(rows), run_time=1.5)

        body2 = cr.body()
        cmk2 = cm_mark(cmc, r=0.18)
        L = 1.15
        u1 = np.array([np.cos(TILT * DEGREES), np.sin(TILT * DEGREES), 0])
        u2 = np.array([np.cos(TILT2 * DEGREES), np.sin(TILT2 * DEGREES), 0])
        pax = VGroup(DashedLine(cmc - L * u1, cmc + L * u1, color=OM, stroke_width=5, dash_length=0.12),
                     DashedLine(cmc - 1.15 * u2, cmc + 1.15 * u2, color=OM, stroke_width=5, dash_length=0.12))
        for x in pax:
            x.audit_ok = True
        mom = VGroup(MathTex(rf"I_1 = {EIG[0]:.1f}", font_size=MT, color=OM),
                     MathTex(rf"I_2 = {EIG[1]:.1f}", font_size=MT, color=OM),
                     MathTex(rf"I_3 = {EIG[2]:.1f}\ \ (\mathbf b_1)", font_size=MT, color=WHITE)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX + 0.2, 1.1, 0])
        tilt = MathTex(rf"\text{{minor axis: }} {TILT:.1f}^\circ \text{{ from }} \mathbf b_2", font_size=MS, color=OM)
        tilt.move_to([RX, -1.3, 0])
        asc = Tex(r"course order: $I_1 \le I_2 \le I_3$", font_size=MS, color=GREY_B).move_to([RX, -2.4, 0])
        txt = ("Let's compute it for our spacecraft. The moments are thirty point six, one hundred thirty eight point "
               "four, and one hundred forty three point six. The largest belongs to b one, which points out of the "
               "screen. This course sorts them from small to large. And the minor axis is tilted about thirteen "
               "degrees from b two.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(body2), FadeIn(cmk2)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(mom[:2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(mom[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(asc), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Create(pax), FadeIn(tilt), run_time=1.5)

        eg = VGroup(Text("np.linalg.eigh:", font_size=TX, color=WHITE),
                    Text("axes as columns", font_size=TX, color=WHITE),
                    MathTex(rf"\det = {np.linalg.det(VEC):.0f}", font_size=MT, color=RED)
                    ).arrange(DOWN, buff=0.3).move_to([RX, 0.9, 0])
        need = MathTex(r"\text{need } \det A_{PB} = +1", font_size=MT, color=GREEN).move_to([RX, -1.0, 0])
        ex = Text("the fix: your exercise", font_size=TX, color=OM).move_to([RX, -2.3, 0])
        txt = ("Here is a trap. An eigenvector is fixed only up to its sign. NumPy's eigen solver returns the axis "
               "vectors as columns, and here they form a left handed frame. Its determinant is minus one. Your "
               "principal frame must be right handed. Finding a fix that keeps all three eigenvectors is your "
               "exercise in the lesson.")
        with self.S(txt, cite="M&C §2.8, p. 40; §2.4, p. 28") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eg[0])], keep=[h, body2, cmk2, pax], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eg[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(eg[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(need), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(ex), run_time=1.0)

        # symmetry facts
        cyl = VGroup(Ellipse(width=2.2, height=0.6, color=WHITE, stroke_width=5).move_to([LX, 1.2, 0]),
                     Line([LX - 1.1, 1.2, 0], [LX - 1.1, -1.4, 0], color=WHITE, stroke_width=5),
                     Line([LX + 1.1, 1.2, 0], [LX + 1.1, -1.4, 0], color=WHITE, stroke_width=5),
                     Arc(1.1, PI, PI, arc_center=[LX, -1.4, 0], color=WHITE, stroke_width=5).stretch(0.6 / 2.2, 1,
                                                                                                    about_point=[LX, -1.4, 0]))
        sym = DashedLine([LX, -2.4, 0], [LX, 2.2, 0], color=OM, stroke_width=5, dash_length=0.12)
        for x in list(cyl) + [sym]:
            x.audit_ok = True
        f1 = VGroup(Text("symmetry axis:", font_size=TX, color=OM),
                    Text("a principal axis", font_size=TX, color=OM)).arrange(DOWN, buff=0.15).move_to([RX, 1.2, 0])
        f2 = Text("two equal moments:", font_size=TX).move_to([RX, -0.4, 0])
        f3 = Text("any perpendicular pair", font_size=TX).move_to([RX, -1.1, 0])
        txt = ("Two more facts. Any axis of rotational symmetry is a principal axis. And when two moments are equal, "
               "any perpendicular pair in that plane will do.")
        with self.S(txt, cite="M&C §3.3.2, p. 82; §3.3.3.1, p. 87") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cyl), Create(sym)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(f1), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(f2), FadeIn(f3), run_time=1.2)

        th.set_value(70)
        base2, live2 = self.dial(c, R, th)
        qd = Text("spin about the minor axis:", font_size=TX, color=OM).move_to([LX, 1.4, 0])
        qd2 = Text("where does H point?", font_size=TX, color=OM).move_to([LX, 0.7, 0])
        with self.S("Time for a quick check. Spin the spacecraft about its minor axis. Where does H point?",
                    tone="question") as t:
            self.swap([FadeIn(base2), FadeIn(live2), FadeIn(qd), FadeIn(qd2)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        ans = MathTex(rf"\mathbf H = {EIG[0]:.1f}\,\boldsymbol\omega", font_size=MT, color=HC).move_to([LX, -1.0, 0])
        txt = "Along omega. H is thirty point six times omega."
        with self.S(txt) as t:
            self.seq(t, [(th.animate(rate_func=smooth).set_value(TILT), 2.0), (FadeIn(ans), 1.0)])
            with self.key_after(t, "Each principal axis is an eigenvector of I. Only about such an axis do H and "
                                   "omega line up.", cite="M&C §3.3.2, pp. 82–83, Eq. (3.70)") as t2:
                self.seq(t2, [(Circumscribe(ans, color=OM, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 5 · Which matrices are possible
    # ==================================================================
    def bars(self, vals, x0, base_y, sc, w=0.9, cols=(OM, OM, OM), labels=True, gap=0.5):
        g = VGroup()
        for i, v in enumerate(vals):
            r = Rectangle(width=w, height=max(sc * v, 0.02), stroke_width=0, fill_color=cols[i], fill_opacity=0.85)
            r.move_to([x0 + i * (w + gap), base_y + sc * v / 2, 0])
            g.add(r)
        labs = VGroup(*[MathTex(f"I_{i + 1}", font_size=MS).move_to([x0 + i * (w + gap), base_y - 0.4, 0])
                        for i in range(len(vals))]) if labels else VGroup()
        return g, labs

    def ch_valid(self):
        h = self.heading("5 · Which matrices are possible")
        q = VGroup(Text("Not every symmetric matrix", font_size=TX), Text("is an inertia.", font_size=TX),
                   Text("Which rule do the", font_size=TX, color=OM),
                   Text("principal moments obey?", font_size=TX, color=OM)).arrange(DOWN, buff=0.25)
        q.move_to([0, 0.2, 0])
        txt = "Not every symmetric matrix is an inertia. Which rule must the principal moments obey?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h)], rt=0.8)
            self.seq(t, [(FadeIn(q[:2]), 1.0), (FadeIn(q[2:]), 1.0)])
        self.wait(PAUSE)

        # a point mass above the 1-2 plane: its height rho3
        o = np.array([LX, -1.6, 0])
        plane = Polygon(o + np.array([-2.5, -0.5, 0]), o + np.array([1.5, -0.5, 0]), o + np.array([2.5, 0.5, 0]),
                        o + np.array([-1.5, 0.5, 0]), color=GREY_B, stroke_width=4, fill_color=GREY_E, fill_opacity=0.8)
        pl = Tex(r"plane of axes 1, 2", font_size=MS, color=GREY_B).move_to(o + np.array([0, -1.0, 0]))
        pm = o + np.array([0.6, 2.6, 0])
        mass = Dot(pm, radius=0.22, color=WHITE)
        hgt = DashedLine(pm, o + np.array([0.6, 0, 0]), color=OM, stroke_width=5, dash_length=0.1)
        hl = MathTex(r"\rho_3", font_size=MS, color=OM).next_to(hgt, RIGHT, buff=0.15)
        plane.audit_ok = hgt.audit_ok = True
        f1 = VGroup(MathTex(r"I_1 + I_2 - I_3", font_size=MT),
                    MathTex(r"= 2\int \rho_3^2\,dm \;\ge\; 0", font_size=MT)).arrange(DOWN, buff=0.2).move_to([RX, 1.75, 0])
        f2 = MathTex(r"I_k \le I_\ell + I_m", font_size=60, color=GREEN).move_to([RX, -0.3, 0])
        tri = Text("triangle inequality", font_size=TX, color=GREEN).move_to([RX, -1.2, 0])
        f1c = Text("(principal axes)", font_size=TS, color=GREY_B).move_to([RX, 0.55, 0])
        txt = ("Add two principal moments, and subtract the third. What is left is twice the sum of each mass, times "
               "its squared height above the plane of axis one and axis two. That is never negative. So each principal "
               "moment is at most the sum of the other two. This is the triangle inequality.")
        with self.S(txt, cite="M&C §3.3.2, p. 82, Eqs. (3.72), (3.73)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(plane), FadeIn(pl), FadeIn(mass)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(hgt), FadeIn(hl), FadeIn(f1), FadeIn(f1c), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(f2), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(tri), run_time=1.0)

        flat = Text("equal: all mass in one plane", font_size=TX).move_to([RX, -1.75, 0])
        pos = VGroup(Text("positive, unless all", font_size=TX),
                     Text("mass is on one line", font_size=TX)).arrange(DOWN, buff=0.15).move_to([RX, -2.55, 0])
        txt = ("Equality means all the mass lies in one plane, like a flat plate. And the moments are all positive, "
               "unless all the mass lies on one straight line.")
        with self.S(txt, cite="M&C §3.3.2, p. 82, Eq. (3.73)") as t:
            T = self.sent_times(t, txt)
            self.play(mass.animate.move_to(o + np.array([0.6, 0.0, 0])), FadeOut(hgt), FadeOut(hl),
                      FadeIn(flat), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(pos), run_time=1.0)

        # our spacecraft, then the quick check
        sc = 0.022
        b1, l1 = self.bars(EIG, -5.6, -1.9, sc, cols=(OM, OM, HC))
        stack = VGroup(Rectangle(width=0.9, height=sc * EIG[0], stroke_width=0, fill_color=OM, fill_opacity=0.85),
                       Rectangle(width=0.9, height=sc * EIG[1], stroke_width=0, fill_color=OM, fill_opacity=0.5))
        stack[0].move_to([-1.4, -1.9 + sc * EIG[0] / 2, 0])
        stack[1].move_to([-1.4, -1.9 + sc * EIG[0] + sc * EIG[1] / 2, 0])
        sl = MathTex(r"I_1{+}I_2", font_size=MS).move_to([-1.4, -2.3, 0])
        base = Line([-6.2, -1.9, 0], [-0.7, -1.9, 0], color=GREY_B, stroke_width=4)
        ok = MathTex(rf"{EIG[2]:.1f} \le {EIG[0]:.1f} + {EIG[1]:.1f}", font_size=MT, color=GREEN).move_to([RX, 1.6, 0])
        txt = ("Our spacecraft passes. One hundred forty three point six is less than thirty point six plus one "
               "hundred thirty eight point four.")
        with self.S(txt) as t:
            self.swap([Create(base), FadeIn(b1), FadeIn(l1)], keep=[h], rt=1.2)
            self.seq(t, [([FadeIn(stack), FadeIn(sl)], 1.2), (FadeIn(ok), 1.0)])

        sc2 = 0.5
        b2, l2 = self.bars([2, 3, 6], 1.0, -1.9, sc2, cols=(OM, OM, RED))
        st2 = VGroup(Rectangle(width=0.9, height=sc2 * 2, stroke_width=0, fill_color=OM, fill_opacity=0.85),
                     Rectangle(width=0.9, height=sc2 * 3, stroke_width=0, fill_color=OM, fill_opacity=0.5))
        st2[0].move_to([5.2, -1.9 + sc2, 0])
        st2[1].move_to([5.2, -1.9 + 2 * sc2 + 1.5 * sc2, 0])
        sl2 = MathTex(r"I_1{+}I_2", font_size=MS).move_to([5.2, -2.3, 0])
        base2 = Line([0.4, -1.9, 0], [6.0, -1.9, 0], color=GREY_B, stroke_width=4)
        qv = MathTex(r"2,\ 3,\ 6\ ?", font_size=56, color=OM).move_to([RX, 1.6, 0])
        with self.S("Time for a quick check. Principal moments two, three and six. Could that be a real body?",
                    tone="question") as t:
            self.swap([Create(base2), FadeIn(b2), FadeIn(l2), FadeIn(qv)], keep=[h, base, b1, l1, stack, sl], rt=1.2)
        self.wait(QPAUSE)

        no = MathTex(r"6 > 2 + 3", font_size=56, color=RED).move_to([RX, 1.6, 0])
        why = Text("why principal moments? (lesson)", font_size=TS, color=GREY_B).move_to([0, 2.4, 0])
        txt = ("No. Six is more than two plus three. The lesson asks you why this test needs the principal moments, "
               "and not just any diagonal.")
        with self.S(txt, cite="M&C §3.3.2, p. 82, Eq. (3.73)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(st2), FadeIn(sl2), ReplacementTransform(qv, no), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(why), run_time=1.0)
            with self.key_after(t, "Each principal moment is at most the sum of the other two.",
                                cite="M&C §3.3.2, p. 82, Eq. (3.73)") as t2:
                self.seq(t2, [(Circumscribe(VGroup(b2, st2), color=RED, stroke_width=5, buff=0.15), 2.0)])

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
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.45, 0])
        # 1: H and omega apart
        c = mid(0) + 0.3 * LEFT
        g = VGroup(arrow2(c, c + 1.3 * RIGHT, OM, 7, 0.24), arrow2(c, c + np.array([0.6, -1.0, 0]) * 0.9, HC, 7, 0.24),
                   MathTex(r"\boldsymbol\omega", font_size=MS, color=OM).move_to(c + np.array([1.55, 0.3, 0])),
                   MathTex(r"\mathbf H", font_size=MS, color=HC).move_to(c + np.array([0.95, -0.85, 0])))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf H = I\boldsymbol\omega", font_size=MS))))
        # 2: shift and add
        c = mid(1)
        g = VGroup(Square(0.8, color=WHITE, stroke_width=5, fill_color=GREY_E, fill_opacity=1).move_to(c + 1.0 * LEFT),
                   Line(c + 0.6 * LEFT + 0.2 * UP, c + 0.5 * RIGHT + 0.4 * UP, color=GREY_B, stroke_width=5),
                   Rectangle(width=0.9, height=0.12, color=HC, fill_color=HC, fill_opacity=0.8, stroke_width=4
                             ).move_to(c + 0.9 * RIGHT + 0.4 * UP),
                   cm_mark(c + 0.55 * LEFT + 0.1 * UP, r=0.14))
        out.append(VGroup(g, cap(1, Text("shift, then add", font_size=TS))))
        # 3: frame change
        g = MathTex(r"I_B = A_{BN}\,I_N\,A_{BN}^T", font_size=MS).move_to(mid(2))
        out.append(VGroup(g, cap(2, Text("trace stays the same", font_size=TS))))
        # 4: principal axes
        c = mid(3)
        u = np.array([np.cos(TILT * DEGREES), np.sin(TILT * DEGREES), 0])
        g = VGroup(DashedLine(c - 1.7 * u, c + 1.7 * u, color=WHITE, stroke_width=5, dash_length=0.12),
                   arrow2(c, c + 1.5 * u, HC, 12, 0.3), arrow2(c, c + 1.5 * u, OM, 5, 0.22))
        out.append(VGroup(g, cap(3, MathTex(r"\mathbf H \parallel \boldsymbol\omega", font_size=MS))))
        # 5: triangle
        c = mid(4)
        g = VGroup(*[Rectangle(width=0.45, height=hh, stroke_width=0, fill_color=col, fill_opacity=0.85
                               ).move_to(c + np.array([x, hh / 2 - 0.7, 0]))
                     for x, hh, col in ((-0.8, 0.5, OM), (-0.15, 0.75, OM), (0.5, 1.15, HC))])
        out.append(VGroup(g, cap(4, MathTex(r"I_k \le I_\ell + I_m", font_size=MS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("H is I times omega, and it need not point along omega. Shift each part to the overall center of "
               "mass, then add. A new frame puts A B N on both sides, and keeps the trace. Each principal axis is an "
               "eigenvector, where H lines up with omega.")
        with self.S(txt, cite="M&C §3.3.2, pp. 81–83, Eqs. (3.66)–(3.68), (3.70); §2.1, p. 20", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=OM, scale_factor=1.1), run_time=0.9)
            for k in range(1, 4):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        with self.S("And no principal moment is larger than the other two added together.",
                    cite="M&C §3.3.2, p. 82, Eq. (3.73)", tone="key") as t:
            self.seq(t, [(FadeIn(th[4], scale=0.9), 0.9)])

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=OM),
                     Text("inertia_explorer()  ·  D1, D2  ·  gnclab check m02.L1", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Play with the inertia explorer, and watch two moments cross. "
                    "Then derive D one and D two on paper, and run the lesson check. See you in lesson two.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
