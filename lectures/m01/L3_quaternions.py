"""m01.L3 - Quaternions (animated lecture).

Built on the approved L1 and L2 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in L1 and L2):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show the multiplied-out A(q) or any of
its elements in symbols (derivation D4), the second-order form of the scalar
part of a small error quaternion (derivation D5), either quaternion product
written out (the lesson's "find the one difference yourself" exercise), or the
DCM-to-quaternion formulas (drill / grader). It points to them instead. The
code below composes rotations through attitude matrices and scipy only, so no
product formula appears in this file either.

Course conventions (M&C): passive attitude matrix, r_B = A_BN r_N,
quaternion q = [q_v; q4] with the scalar LAST, q = [e sin(phi/2); cos(phi/2)],
A(q) = (q4^2 - |q_v|^2) I - 2 q4 [q_v x] + 2 q_v q_v^T,
product with A(q (x) p) = A(q) A(p).
Every cited narration block is listed in L3_quaternions.sources.md.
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
C1, C2, C3 = RED, GREEN, BLUE     # body axes 1, 2, 3
VEC = YELLOW                      # quaternion, highlights
QV = YELLOW                       # vector part
Q4 = "#58c4dd"                    # scalar part (the course's BLUE accent)

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3


# ----------------------------------------------------------------------------
# math (numpy only; no quaternion product is written out in this file)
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


def quat(e, phi):
    """M&C Eq. (2.124), scalar last."""
    return np.concatenate([unit(e) * np.sin(phi / 2), [np.cos(phi / 2)]])


def A_q(q):
    """M&C Eq. (2.125), first line (the lesson's formula)."""
    q = np.asarray(q, float)
    v, s = q[:3], q[3]
    return (s * s - v @ v) * np.eye(3) - 2 * s * skew(v) + 2 * np.outer(v, v)


def conj(q):
    """M&C Eq. (2.91)."""
    return np.concatenate([-np.asarray(q[:3]), [q[3]]])


def r2(x, nd=2):
    return float(np.round(x, nd)) + 0.0


_rng = np.random.default_rng(3)
for _ in range(5):
    _e, _p = _rng.normal(size=3), _rng.uniform(-6, 6)
    _q = quat(_e, _p)
    assert np.allclose(A_q(_q), A_ax(_e, _p))                         # (2.125) = (2.108)
    assert np.allclose(A_q(_q), _Rot.from_quat(_q).as_matrix().T)     # independent library (passive = transpose)
    assert np.allclose(A_q(-_q), A_q(_q))                             # 2:1 mapping
    assert np.allclose(A_q(conj(_q)), A_q(_q).T)                      # conjugate = inverse turn

# chapter 1: axis (2, 3, 6)/7, angle 120 deg
E0 = unit([2, 3, 6])
PHI0 = 120 * DEGREES
Q0 = quat(E0, PHI0)
assert (r2(np.sin(PHI0 / 2)), r2(np.cos(PHI0 / 2))) == (0.87, 0.5)
assert np.allclose(np.round(Q0, 2), [0.25, 0.37, 0.74, 0.50])
assert abs(np.linalg.norm(Q0) - 1) < 1e-12
IDQ = quat(E0, 0.0)
assert np.allclose(IDQ, [0, 0, 0, 1])

# chapter 2: the matrix, and the four squares
A0 = A_q(Q0)
assert np.allclose(A0, A_ax(E0, PHI0))
assert np.allclose(np.round(A0, 2), [[-0.38, 0.93, 0.00], [-0.56, -0.22, 0.80], [0.74, 0.30, 0.60]])
assert np.allclose(np.round(Q0 ** 2, 2), [0.06, 0.14, 0.55, 0.25]) and np.argmax(Q0 ** 2) == 2
Q180 = quat(E0, PI)
assert np.allclose(np.round(Q180 ** 2, 2), [0.08, 0.18, 0.73, 0.00]) and np.argmax(Q180 ** 2) == 2 and abs(Q180[3]) < 1e-12
# the squares follow from the matrix alone (scipy recovers q from A, sign free)
for _q in (Q0, Q180):
    _qb = _Rot.from_matrix(A_q(_q).T).as_quat()
    assert np.allclose(_qb ** 2, _q ** 2)

# chapter 3: one full turn flips q, two turns bring it back
assert np.allclose(quat(E0, PHI0 + TAU), -Q0) and np.allclose(quat(E0, PHI0 + 2 * TAU), Q0)
assert np.allclose(A_q(quat(E0, PHI0 + TAU)), A0)
assert np.allclose(A_q([0, 0, 0, -1.0]), np.eye(3))

# chapter 4: two turns, B = 60 deg about n3, then C = 50 deg about b1
A_BN = A_ax([0, 0, 1], 60 * DEGREES)
A_CB = A_ax([1, 0, 0], 50 * DEGREES)
A_CN = A_CB @ A_BN
Q_BN, Q_CB = quat([0, 0, 1], 60 * DEGREES), quat([1, 0, 0], 50 * DEGREES)
# Hamilton's product (scipy composes with it) needs the reversed order: q_CN = q_BN (.) q_CB
_qcn_h = (_Rot.from_quat(Q_BN) * _Rot.from_quat(Q_CB)).as_quat()
assert np.allclose(A_q(_qcn_h), A_CN)
_qwrong = (_Rot.from_quat(Q_CB) * _Rot.from_quat(Q_BN)).as_quat()
assert np.linalg.norm(A_q(_qwrong) - A_CN) > 0.3                      # the other order is another attitude
Q0C = conj(Q0)
assert np.allclose(np.round(Q0C, 2), [-0.25, -0.37, -0.74, 0.50])
assert np.allclose(A_q(Q0C) @ A0, np.eye(3))

# chapter 5: the error, 20 deg about the third axis
Q_REF = Q0
DQ = quat([0, 0, 1], 20 * DEGREES)
A_ACT = A_q(DQ) @ A_q(Q_REF)                                          # actual attitude
assert np.allclose(A_q(DQ), A_ACT @ A_q(Q_REF).T)                     # A(dq) = A(q) A(q_ref)^T
assert np.allclose(np.round(DQ, 2), [0, 0, 0.17, 0.98])
assert (r2(2 * DQ[2]), round(np.degrees(2 * DQ[2]))) == (0.35, 20)     # 2 dq_v ~ small rotation vector
assert round(np.degrees(2 * np.arccos(-DQ[3]))) == 340                 # naive angle from -dq
assert round(np.degrees(2 * np.arccos(abs(-DQ[3])))) == 20             # with |dq4|
assert round(np.degrees(2 * np.arccos(0.995))) == 11                   # quick check


# ----------------------------------------------------------------------------
# number formats and helpers (as in L2)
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


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m01.L3"
    title = "Quaternions"

    # -- checks (as in L1 and L2) ---------------------------------------------------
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

    # -- timing helpers (as in L1 and L2) -------------------------------------------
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


    # -- small drawing helpers -------------------------------------------------
    @staticmethod
    def seg(a, b, color, sw=5):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if np.linalg.norm(b - a) < 0.03:
            return VMobject()
        return Line(a, b, color=color, stroke_width=sw)

    def half_circle(self, c, R, get_half, ylab=True):
        """The circle of the half angle: x = q4 = cos(phi/2), y = e.q_v = sin(phi/2)."""
        c = np.asarray(c, float)
        L = R + 0.35
        axes_ = VGroup(Line(c + L * LEFT, c + L * RIGHT, color=GREY_B, stroke_width=4),
                       Line(c + L * DOWN, c + L * UP, color=GREY_B, stroke_width=4))
        circ = Circle(R, color=GREY_B, stroke_width=4).move_to(c)
        xl = MathTex("q_4", font_size=MS, color=Q4).next_to(axes_[0].get_end(), RIGHT, buff=0.12)
        static = VGroup(axes_, circ, xl)
        if ylab:
            static.add(MathTex(r"\mathbf e\cdot\mathbf q_v", font_size=MS, color=QV)
                       .next_to(axes_[1].get_end(), RIGHT, buff=0.12).shift(0.15 * DOWN))

        def P():
            h = get_half()
            return c + R * np.array([np.cos(h), np.sin(h), 0])
        px = always_redraw(lambda: self.seg(c, [P()[0], c[1], 0], Q4, 9))
        py = always_redraw(lambda: self.seg([P()[0], c[1], 0], P(), QV, 9))
        rad = always_redraw(lambda: self.seg(c, P(), WHITE, 5))
        dot = always_redraw(lambda: Dot(P(), radius=0.13, color=WHITE))
        return static, VGroup(px, py, rad, dot), P

    def axis_view(self, box, mats, extra=(), pad=0.5, az=35, el=20):
        v = View(az, el)
        pts = [np.zeros(3)] + [1.2 * np.eye(3)[i] for i in range(3)] + [np.asarray(x, float) for x in extra]
        for M in mats:
            pts += [M[i] for i in range(3)]
        return v.fit(pts, box, pad=pad)

    def qform(self, size=MT):
        f = MathTex(r"\mathbf q", "=", r"\begin{bmatrix}\mathbf e\,\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix}",
                    font_size=size)
        return f

    def construct(self):
        self.intro()
        self.ch_define()
        self.ch_matrix()
        self.ch_double()
        self.ch_chain()
        self.ch_error()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 1 · about 10 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])
        # timeline 1970 -> mid-1970s -> 1979
        y0 = -1.0
        xs = [-4.3, 0.0, 4.3]
        line = Line([xs[0] - 0.9, y0, 0], [xs[2] + 0.9, y0, 0], color=GREY_B, stroke_width=5)
        dots = VGroup(*[Dot([x, y0, 0], radius=0.14, color=c) for x, c in zip(xs, (GREY_B, VEC, GREEN))])
        yrs = VGroup(*[Text(s, font_size=TX, color=c).next_to(d, UP, buff=0.25)
                       for s, d, c in zip(("1970", "mid-1970s", "1979"), dots, (GREY_B, VEC, GREEN))])
        labs = VGroup(VGroup(Text("first known attitude", font_size=TS), Text("Kalman filter paper:", font_size=TS),
                             Text("Euler angles", font_size=TS, color=GREY_B)),
                      VGroup(Text("quaternion", font_size=TS, color=VEC), Text("filters gain", font_size=TS),
                             Text("prominence", font_size=TS)),
                      VGroup(Text("QUEST", font_size=TS, color=GREEN), Text("quaternion estimator", font_size=TS),
                             Text("for Magsat", font_size=TS)))
        for g, d in zip(labs, dots):
            g.arrange(DOWN, buff=0.12).next_to(d, DOWN, buff=0.3)
        txt = ("Welcome to lesson three. The first known paper on an attitude Kalman filter used Euler angles. A few "
               "years later, filters that used the quaternion had gained prominence. And the Magsat mission, "
               "launched at the end of that decade, got Quest, a quaternion estimator.")
        with self.S(txt, cite="M&C Ch. 1, pp. 2–3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Create(line), FadeIn(dots[0]), FadeIn(yrs[0]), FadeIn(labs[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(dots[1]), FadeIn(yrs[1]), FadeIn(labs[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(dots[2]), FadeIn(yrs[2]), FadeIn(labs[2]), run_time=1.5)

        four = VGroup(*[MathTex(s, font_size=56, color=c) for s, c in
                        zip(("q_1", "q_2", "q_3", "q_4"), (QV, QV, QV, Q4))]).arrange(RIGHT, buff=0.6)
        boxes = VGroup(*[SurroundingRectangle(m, color=c, buff=0.2, stroke_width=5)
                         for m, c in zip(four, (QV, QV, QV, Q4))])
        fg = VGroup(four, boxes).move_to([0, 1.0, 0])
        why = Text("why four numbers?", font_size=TX, color=WHITE).move_to([0, -1.2, 0])
        txt = ("Quest was the first algorithm of its kind suited to onboard computers. It is still the most widely "
               "used. In this lecture, you find out why four numbers won.")
        with self.S(txt, cite="M&C Ch. 1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(labs[2], color=GREEN, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.swap([FadeIn(fg), FadeIn(why)], rt=1.2)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is where you are. Module one, lesson three. Lesson two showed where three angles break down. "
               "Lesson four makes the quaternion move in time, and in Module six it carries the attitude filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[1], color=WHITE, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=WHITE, scale_factor=1.08), run_time=1.4)
            self.play(Circumscribe(mods[5], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of lesson 2 -----------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("A quick look back at lesson two. Yaw, pitch and roll turn about the moving axis set, and A B N is R one, "
               "times R two, times R three. At ninety degrees of pitch, yaw and roll share one axis. And any three "
               "numbers have a singular point somewhere.")
        with self.S(txt, cite="M&C §2.9.6, pp. 55, 57–58, Eq. (2.164); §2.9.2, p. 45") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back), FadeIn(th[0], scale=0.9)], rt=1.0)
            for k in (1, 2):
                self.at(t, max(0.0, T[k][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ build $\mathbf q$ from axis and angle, and $A(\mathbf q)$ from $\mathbf q$", font_size=MS),
            Tex(r"2 $\,\cdot\,$ chain turns with the M\&C product, and spot Hamilton's", font_size=MS),
            Tex(r"3 $\,\cdot\,$ compute an attitude error that works for $\mathbf q$ and $-\mathbf q$", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, build the quaternion from an axis and an angle, and "
               "then its matrix. Second, chain two turns, and tell the two products apart. Third, compute the "
               "attitude error, and get it right for both q and minus q.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Four numbers from axis and angle", "A matrix without trigonometry",
                        "Two quaternions, one attitude", "Chaining turns", "The attitude error", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def box(i):
            x0 = CX0 + cw * i
            return (x0 + 0.4, x0 + cw - 0.4, -1.3, CY1 - 0.2)

        def cap(i, mob):
            x0 = CX0 + cw * i
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
            return mob.move_to([x0 + cw / 2, -2.2, 0])

        def R1(a):
            return A_ax([1, 0, 0], a)

        def R2(a):
            return A_ax([0, 1, 0], a)

        def R3(a):
            return A_ax([0, 0, 1], a)
        A_e = R1(20 * DEGREES) @ R2(30 * DEGREES) @ R3(40 * DEGREES)
        v = View(35, 20).fit([np.zeros(3)] + [np.eye(3)[k] for k in range(3)] + [A_e[k] for k in range(3)],
                             box(0), pad=0.1)
        g = VGroup(frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False),
                   frame3(v, lambda: A_e, [None] * 3, [C1, C2, C3], sw=6, live=False))
        out.append(VGroup(g, cap(0, MathTex(r"A_{BN}=R_1R_2R_3", font_size=MS))))
        v = View(30, 18)
        dirs = [(R1(20 * DEGREES) @ R2(PI / 2) @ R3(40 * DEGREES))[0], R3(40 * DEGREES)[1], np.array([0, 0, 1.0])]
        v.fit([np.zeros(3), [0, 0, -1.0]] + list(dirs), box(1), pad=0.1)
        g = VGroup(DashedLine(v.p([0, 0, -1.0]), v.p([0, 0, 1.0]), color=C3, stroke_width=4),
                   *[arrow2(v.p([0, 0, 0]), v.p(d), c, 7, 0.22) for d, c in zip(dirs, (C1, C2, C3))])
        out.append(VGroup(g, cap(1, MathTex(r"\theta = 90^\circ:\ \text{lock}", font_size=MS))))
        x0 = CX0 + 2 * cw
        g = VGroup(Text("3 numbers:", font_size=TS, color=WHITE), Text("a singular point", font_size=TS, color=RED),
                   Text("somewhere", font_size=TS, color=RED)).arrange(DOWN, buff=0.2)
        g.move_to([x0 + cw / 2, 0.9, 0])
        out.append(VGroup(g, cap(2, Text("so: 4 numbers", font_size=TS, color=GREEN))))
        return out

    # ==================================================================
    # 1 · Four numbers from axis and angle
    # ==================================================================
    def ch_define(self):
        h = self.heading("1 · Four numbers from axis and angle")
        ph = ValueTracker(0.0)
        getR = lambda: A_ax(E0, ph.get_value() * DEGREES)
        mats = [A_ax(E0, s) for s in np.linspace(0, PHI0, 7)]
        v = self.axis_view(LBOX, mats, extra=[1.6 * E0, -0.3 * E0], pad=0.45)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3, sw=5)
        B = frame3(v, getR, [None] * 3, [C1, C2, C3], sw=6)
        eax = Vec3(v, lambda: 1.6 * E0, VEC, r"\mathbf e", sw=8, tip=0.28, live=False)
        eax_line = DashedLine(v.p(-0.3 * E0), v.p([0, 0, 0]), color=VEC, stroke_width=4, dash_length=0.1)

        def trace():
            p = ph.get_value() * DEGREES
            if p < 0.05:
                return VMobject()
            pts = [v.p(0.8 * A_ax(E0, s)[0]) for s in np.linspace(0, p, 30)]
            return VMobject(stroke_color=C1, stroke_width=5, stroke_opacity=0.7, fill_opacity=0).set_points_smoothly(pts)
        tr = always_redraw(trace)
        give = VGroup(MathTex(r"\mathbf e = (2,\ 3,\ 6)/7", font_size=MS, color=VEC),
                      MathTex(r"\varphi = 120^\circ", font_size=MS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        give.move_to([RX, 1.9, 0])
        txt = ("Lesson one showed you a key fact. Any attitude is one single turn, by an angle phi, about a fixed "
               "axis, e. Here the axis is two sevenths, three sevenths and six sevenths, and the angle is one "
               "hundred twenty degrees.")
        with self.S(txt, cite="M&C §2.8, p. 40; §2.9.1, p. 42, Eq. (2.108)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(N)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(eax.arrow), FadeIn(eax.lab), FadeIn(eax_line), FadeIn(B), run_time=1.5)
            self.add(tr)
            self.at(t, T[2][0])
            self.play(FadeIn(give), run_time=1.0)
            self.play(ph.animate(rate_func=smooth).set_value(120), run_time=max(1.5, min(3.0, t.remaining - 0.6)))

        how = Text("how many numbers?", font_size=TX, color=VEC).move_to([RX, 0.2, 0])
        with self.S("How many numbers do you need to store this turn?", tone="question") as t:
            self.seq(t, [(FadeIn(how), 1.0)])
        self.wait(PAUSE)

        qf = self.qform()
        qf[2].set_color(WHITE)
        qf.move_to([RX - 0.3, 1.5, 0])
        lv = MathTex(r"\mathbf q_v", font_size=MS, color=QV)
        l4 = MathTex(r"q_4", font_size=MS, color=Q4)
        br = qf[2]
        lv.move_to([br.get_right()[0] + 0.3 + lv.width / 2, br.get_center()[1] + br.height / 4, 0])
        l4.move_to([br.get_right()[0] + 0.3 + l4.width / 2, br.get_center()[1] - br.height / 4, 0])
        last = Text("scalar part: last", font_size=TS, color=Q4).move_to([RX, 0.05, 0])
        txt = ("The quaternion uses four. Its first three numbers are the axis, times the sine of half the angle. "
               "The fourth number is the cosine of half the angle. It is the scalar part, and in this course it "
               "comes last.")
        with self.S(txt, cite="M&C §2.9.3, p. 45, Eq. (2.124); §2.7, p. 37, Eq. (2.81)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(qf[0]), FadeIn(qf[1]), FadeIn(br)], keep=[h, N, B, eax, eax_line, tr], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(lv), Indicate(eax, color=VEC, scale_factor=1.05), run_time=1.3)
            self.at(t, T[2][0])
            self.play(FadeIn(l4), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(last), run_time=1.0)

        hh = ValueTracker(0.0)
        cst, cdyn, _ = self.half_circle([RX - 0.5, -1.45, 0], 1.15, lambda: hh.get_value() * DEGREES)
        arcl = always_redraw(lambda: Arc(0.5, 0, max(hh.get_value(), 0.5) * DEGREES, arc_center=[RX - 0.5, -1.45, 0],
                                         color=WHITE, stroke_width=4))
        hlab = MathTex(r"\varphi/2", font_size=MS).move_to([RX + 1.95, -0.35, 0])
        unit_ = MathTex(r"\|\mathbf q\| = 1", font_size=MS, color=GREEN).move_to([RX + 2.0, -2.4, 0])
        txt = ("In plain words, the vector part points along the axis, and grows with the angle, up to half a turn. The four numbers "
               "always have length one. Four numbers and one rule leave three free numbers, like the attitude itself.")
        with self.S(txt, cite="M&C §2.9.3, p. 46; §2.9.1, p. 42", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(cst), FadeIn(cdyn), FadeIn(arcl)], keep=[h, N, B, eax, eax_line, tr, qf[0], qf[1], br, lv, l4],
                      rt=1.0)
            self.play(hh.animate(rate_func=smooth).set_value(60), FadeIn(hlab), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(unit_), Indicate(cst[1], color=GREEN, scale_factor=1.0), run_time=1.5)

        calc = VGroup(MathTex(r"\varphi/2 = 60^\circ", font_size=MT),
                      MathTex(rf"\sin = {np.sin(PHI0 / 2):.2f},\ \ \cos = {np.cos(PHI0 / 2):.2f}", font_size=MT)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, 1.6, 0])
        qcol = colv(Q0, font_size=MT)
        qlab = MathTex(r"\mathbf q =", font_size=MT)
        qg = VGroup(qlab, qcol).arrange(RIGHT, buff=0.25).move_to([RX, -1.35, 0])
        txt = ("Let's compute it for our turn. Half the angle is sixty degrees. Its sine is zero point eight seven, "
               "and its cosine is zero point five. So q is zero point two five, zero point three seven, zero point "
               "seven four, and zero point five.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(calc[0])], keep=[h, N, B, eax, eax_line, tr], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(calc[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(qg), run_time=1.2)

        # trap: scalar first
        first = colv([Q0[3], Q0[0], Q0[1], Q0[2]], font_size=MT)
        last_ = colv(Q0, font_size=MT)
        first.move_to([-3.2, -0.6, 0])
        last_.move_to([3.2, -0.6, 0])
        hf = Tex(r"scalar first, called $q_0$", font_size=MS, color=GREY_B).move_to([-3.2, 1.75, 0])
        hl = Tex(r"this course: scalar last, $q_4$", font_size=MS, color=Q4).move_to([3.2, 1.75, 0])
        rh = first.height / 4
        yf = first.get_top()[1] - rh / 2 - 0.05
        yl_ = last_.get_bottom()[1] + rh / 2 + 0.05
        bf = arrow2([first.get_left()[0] - 1.1, yf, 0], [first.get_left()[0] - 0.15, yf, 0], Q4, 7, 0.26)
        bl = arrow2([last_.get_left()[0] - 1.1, yl_, 0], [last_.get_left()[0] - 0.15, yl_, 0], Q4, 7, 0.26)
        txt = ("Here is a trap. Some authors call the scalar q zero, and put it first. Markley and Crassidis, and "
               "this course, put it last, as q four. So always check where the scalar sits.")
        with self.S(txt, cite="M&C §2.7, p. 38") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hf), FadeIn(first), GrowArrow(bf), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(hl), FadeIn(last_), GrowArrow(bl), run_time=1.5)

        # quick check: no turn
        hz = ValueTracker(60.0)
        cc = np.array([-3.0, -0.5, 0])
        cst2, cdyn2, _ = self.half_circle(cc, 1.6, lambda: hz.get_value() * DEGREES)
        qq = MathTex(r"\varphi = 0^\circ:\ \ \mathbf q = \;?", font_size=MT, color=VEC).move_to([3.3, 1.75, 0])
        with self.S("Time for a quick check. What is q when there is no turn at all?", tone="question") as t:
            self.swap([FadeIn(cst2), FadeIn(cdyn2), FadeIn(qq)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        ans = VGroup(MathTex(r"\mathbf q =", font_size=MT), colv(IDQ, d=0, font_size=MT)).arrange(RIGHT, buff=0.25)
        ans.move_to([3.3, -0.55, 0])
        idl = Text("the identity quaternion", font_size=TX, color=GREEN).move_to([3.3, -2.55, 0])
        txt = "Zero, zero, zero, and one. Half of zero has sine zero and cosine one. This is the identity quaternion."
        with self.S(txt, cite="M&C §2.7, p. 39, Eq. (2.90)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ans), run_time=1.0)
            self.at(t, T[1][0])
            self.play(hz.animate(rate_func=smooth).set_value(0), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(idl), run_time=1.0)
            keyf = self.qform(MT)
            keyf.move_to([3.3, 1.75, 0])
            with self.key_after(t, "The quaternion is the axis times the sine of half the angle, with the cosine of "
                                   "half the angle last.", cite="M&C §2.9.3, p. 45, Eq. (2.124)") as t2:
                self.swap([FadeIn(keyf)], keep=[h, cst2, cdyn2, ans, idl], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 2 · A matrix without trigonometry
    # ==================================================================
    def ch_matrix(self):
        h = self.heading("2 · A matrix without trigonometry")
        qg = VGroup(MathTex(r"\mathbf q =", font_size=MT), colv(Q0, font_size=MT)).arrange(RIGHT, buff=0.25)
        qg.move_to([-3.6, 0, 0])
        arr = arrow2([-1.4, 0, 0], [0.8, 0, 0], VEC, 7, 0.28)
        aq = MathTex(r"A_{BN} = \;?", font_size=56, color=VEC).move_to([3.2, 0, 0])
        txt = ("Your software stores q. To turn a vector into body components, you need A B N. How do you get it "
               "from q?")
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h), FadeIn(qg)], rt=1.0)
            self.seq(t, [([GrowArrow(arr), FadeIn(aq)], 1.2)])
        self.wait(PAUSE)

        f1 = MathTex(r"A(\mathbf e,\varphi) = \cos\varphi\, I - \sin\varphi\,[\mathbf e\times] + (1-\cos\varphi)\,"
                     r"\mathbf e\mathbf e^T", font_size=MS, color=GREY_B).move_to([0, 2.0, 0])
        mid = VGroup(arrow2([0, 1.2, 0], [0, 0.1, 0], VEC, 6, 0.25),
                     Text("half angles", font_size=TX, color=VEC)).arrange(RIGHT, buff=0.3).move_to([0.9, 0.65, 0])
        f2 = MathTex(r"A(\mathbf q)", "=", r"(q_4^2 - \|\mathbf q_v\|^2)\, I", "-", r"2q_4[\mathbf q_v\times]", "+",
                     r"2\,\mathbf q_v\mathbf q_v^T", font_size=MT).move_to([0, -0.7, 0])
        txt = ("Start from the axis and angle formula of lesson one. Write the sine and cosine of phi with half "
               "angles. Then every term becomes a product of two quaternion numbers.")
        with self.S(txt, cite="M&C §2.9.1, p. 42, Eq. (2.108); §2.9.3, p. 45, Eq. (2.125)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(f1)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(mid), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(f2), run_time=2.0)

        cmp_ = VGroup(VGroup(MathTex(r"A_{BN}", font_size=MT, color=GREY_B),
                             Text("9 numbers, 6 constraints", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.25),
                      VGroup(MathTex(r"\mathbf q", font_size=MT, color=VEC),
                             Text("4 numbers, 1 constraint", font_size=TX, color=VEC)).arrange(DOWN, buff=0.25)
                      ).arrange(RIGHT, buff=1.4).move_to([0, -1.2, 0])
        notrig = Text("quadratic in q · no sine, no cosine", font_size=TX, color=GREEN).move_to([0, 0.55, 0])
        txt = ("The result is quadratic in q. It has no sine and no cosine at all. And it needs four numbers with "
               "one constraint, instead of nine numbers with six.")
        with self.S(txt, cite="M&C §2.9.3, p. 46; §2.9.1, p. 42") as t:
            T = self.sent_times(t, txt)
            self.swap([f2.animate.move_to([0, 1.9, 0])], keep=[h, f2], rt=1.2)
            self.play(FadeIn(notrig), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cmp_[0]), run_time=1.0)
            self.play(FadeIn(cmp_[1]), run_time=1.0)

        mat = VGroup(MathTex(r"A(\mathbf q) =", font_size=MT), matrix_tex(A0, font_size=MT)).arrange(RIGHT, buff=0.25)
        mat.move_to([-3.0, 0.7, 0])
        same = MathTex(r"= A(\mathbf e,\,120^\circ)", font_size=MT, color=GREEN).next_to(mat, DOWN, buff=0.4)
        same.align_to(mat[1], LEFT)
        v = self.axis_view((0.6, CX1, -1.6, CY1), [A0], pad=0.3)
        Nf = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False)
        Bf = frame3(v, lambda: A0, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3], sw=6, live=False)
        d4 = Text("expand A(q) by hand: derivation D4", font_size=TX, color=VEC).move_to([0, -2.6, 0])
        rowbox = SurroundingRectangle(mat[1], color=C1, stroke_width=5, buff=0.05)
        rowbox.stretch_to_fit_height(mat[1].height / 3 + 0.05).align_to(mat[1], UP).shift(0.02 * UP)
        txt = ("Let's compute it for our example. This is A of q. Each row is one body axis, written in N, as in "
               "lesson one. Multiplying the formula out by hand is derivation D four.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(mat[0])], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(mat[1]), FadeIn(same), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(Nf), FadeIn(Bf), run_time=1.0)
            self.play(Create(rowbox), Indicate(Bf[0], color=C1, scale_factor=1.1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(d4), run_time=1.0)

        # back from a matrix: the four squares
        phv = ValueTracker(120.0)
        base_y, sc, bw = -1.7, 4.6, 0.95
        bxs = [-4.4, -2.9, -1.4, 0.1]
        bcol = [QV, QV, QV, Q4]

        def sq():
            return quat(E0, phv.get_value() * DEGREES) ** 2

        def bars():
            s = sq()
            k = int(np.argmax(s))
            g = VGroup()
            for i in range(4):
                hgt = max(sc * s[i], 0.02)
                r = Rectangle(width=bw, height=hgt, stroke_width=0, fill_color=bcol[i],
                              fill_opacity=1.0 if i == k else 0.45)
                r.move_to([bxs[i], base_y + hgt / 2, 0])
                g.add(r)
                g.add(MathTex(fnum(s[i]).replace(r"\phantom{-}", ""), font_size=46, color=WHITE)
                      .next_to([bxs[i], base_y + hgt, 0], UP, buff=0.15))
            return g
        bg = always_redraw(bars)
        base = Line([bxs[0] - 0.75, base_y, 0], [bxs[3] + 0.75, base_y, 0], color=GREY_B, stroke_width=4)
        names = VGroup(*[MathTex(f"q_{i + 1}^2", font_size=MS, color=bcol[i]).move_to([bxs[i], base_y - 0.55, 0])
                         for i in range(4)])
        side = VGroup(Text("from the trace and", font_size=TX), Text("the diagonal of A", font_size=TX),
                      Text("use the largest", font_size=TX, color=VEC)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        side.move_to([4.2, 0.9, 0])
        txt = ("You can also go back, from a matrix to q. The trace and the diagonal give all four squares, from q "
               "one squared to q four squared. The book uses the largest one, because that keeps numerical errors small.")
        with self.S(txt, cite="M&C §2.9.3, p. 48, Eq. (2.135)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(base), FadeIn(names)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bg), FadeIn(side[:2]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(side[2]), run_time=1.0)

        q180 = MathTex(r"\varphi = 180^\circ", font_size=MT, color=VEC).move_to([4.2, -1.0, 0])
        with self.S("Time for a quick check. The turn grows to one hundred eighty degrees. Which square drops to zero?",
                    tone="question") as t:
            self.seq(t, [(FadeIn(q180), 1.0)])
        self.wait(QPAUSE)

        fail = MathTex(r"\div\, q_4\ \text{fails}", font_size=MT, color=RED).move_to([4.2, -2.2, 0])
        txt = ("q four squared. Half the angle is ninety degrees, and its cosine is zero. So a method that always "
               "divides by q four fails here.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(phv.animate(rate_func=smooth).set_value(180), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fail), run_time=1.0)
            with self.key_after(t, "A of q is quadratic in q, and it needs no trigonometry. To go back, use the "
                                   "largest of the four squares.", cite="M&C §2.9.3, pp. 45–48, Eqs. (2.125), (2.135)") as t2:
                self.seq(t2, [(Circumscribe(VGroup(bg, names), color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 3 · Two quaternions, one attitude
    # ==================================================================
    def ch_double(self):
        h = self.heading("3 · Two quaternions, one attitude")
        ph = ValueTracker(0.0)
        getR = lambda: A_ax(E0, ph.get_value() * DEGREES)
        mats = [A_ax(E0, s) for s in np.linspace(0, TAU, 13)]
        v = self.axis_view((CX0, -2.2, -2.4, CY1), mats, extra=[1.5 * E0], pad=0.25)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5)
        B = frame3(v, getR, [None] * 3, [C1, C2, C3], sw=6)
        eax = Vec3(v, lambda: 1.5 * E0, VEC, r"\mathbf e", sw=7, tip=0.26, live=False)
        cc = np.array([0.1, -0.25, 0])
        cst, cdyn, P = self.half_circle(cc, 1.25, lambda: ph.get_value() * DEGREES / 2)
        cnt = always_redraw(lambda: MathTex(rf"\varphi = {int(round(ph.get_value())):d}^\circ", font_size=MT)
                            .move_to([-4.4, -2.75, 0]))
        qlive = always_redraw(lambda: VGroup(MathTex(r"\mathbf q =", font_size=MT),
                                             colv(quat(E0, ph.get_value() * DEGREES), font_size=MT)
                                             ).arrange(RIGHT, buff=0.2).move_to([4.6, -0.25, 0]))
        txt = ("Turn the body one full circle, three hundred sixty degrees. It is back where it started. Is the "
               "quaternion back as well?")
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h), FadeIn(N), FadeIn(B), FadeIn(eax), FadeIn(cst), FadeIn(cdyn), FadeIn(cnt),
                       FadeIn(qlive)], rt=1.2)
        self.wait(PAUSE)

        flip = Text("q flipped sign", font_size=TX, color=RED).move_to([4.4, 2.2, 0])
        back = Text("720°: q back", font_size=TX, color=GREEN).move_to([4.4, 2.2, 0])
        txt = ("Watch closely. After one full turn, the frame is back. But the point has moved only half of the "
               "way around its circle. The quaternion now has the opposite sign. Only after seven hundred twenty degrees is "
               "the quaternion back where it began.")
        with self.S(txt, cite="M&C §2.9.3, p. 47") as t:
            T = self.sent_times(t, txt)
            self.play(ph.animate(rate_func=linear).set_value(360), run_time=max(3.0, T[2][0] - 0.3))
            self.at(t, T[2][0])
            self.play(FadeIn(flip), Indicate(cdyn[3], color=RED, scale_factor=1.6), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeOut(flip), ph.animate(rate_func=linear).set_value(720),
                      run_time=max(2.0, min(4.0, t.remaining - 1.4)))
            self.play(FadeIn(back), run_time=0.8)

        # q and -q
        self.remove(cnt)
        cnt2 = MathTex(r"\varphi = 120^\circ", font_size=MT).move_to([-4.4, -2.75, 0])
        Rq = 1.25
        pq = cc + Rq * np.array([np.cos(PHI0 / 2), np.sin(PHI0 / 2), 0])
        dots2 = VGroup(Dot(pq, radius=0.14, color=WHITE), Dot(2 * cc - pq, radius=0.14, color=RED))
        dlabs = VGroup(MathTex(r"\mathbf q", font_size=MS).next_to(dots2[0], RIGHT, buff=0.15).shift(0.25 * DOWN),
                       MathTex(r"-\mathbf q", font_size=MS, color=RED).next_to(dots2[1], DR, buff=0.08))
        dia = DashedLine(pq, 2 * cc - pq, color=GREY_B, stroke_width=4, dash_length=0.1)
        same = VGroup(MathTex(r"A(-\mathbf q) = A(\mathbf q)", font_size=MT),
                      Text("2 : 1", font_size=40, color=VEC)).arrange(DOWN, buff=0.5).move_to([4.4, 0.6, 0])
        txt = ("Why is that allowed? A of q is quadratic. Flip the sign of all four numbers, and every product of two "
               "keeps its sign. So q and minus q give the same attitude matrix.")
        with self.S(txt, cite="M&C §2.9.3, p. 47") as t:
            T = self.sent_times(t, txt)
            self.swap([ph.animate.set_value(PHI0 / DEGREES), FadeIn(cnt2)],
                      keep=[h, N, B, eax, cst, cdyn], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(same[0]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(dots2[1]), FadeIn(dlabs), Create(dia), FadeIn(same[1]), run_time=1.5)

        with self.S("In plain words, every attitude has two quaternions, on opposite sides of the circle.",
                    cite="M&C §2.9.3, p. 47", tone="plain") as t:
            self.seq(t, [(Indicate(VGroup(dots2[1], dlabs), color=RED, scale_factor=1.3), 1.5),
                         (Indicate(cdyn[3], color=WHITE, scale_factor=1.6), 1.2)])

        # keep q4 >= 0 ? -> a jump
        hv = ValueTracker(70.0)
        half = Polygon(*[cc + Rq * np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(-PI / 2, PI / 2, 40)],
                       stroke_width=0, fill_color=GREEN, fill_opacity=0.2)
        half.audit_ok = True

        def kept():
            a = hv.get_value() * DEGREES
            p = np.array([np.cos(a), np.sin(a), 0])
            if p[0] < 0:
                p = -p
            return Dot(cc + Rq * p, radius=0.16, color=GREEN)
        kd = always_redraw(kept)
        keep_t = VGroup(Tex(r"keep only $q_4 \ge 0$", font_size=MS, color=GREEN),
                        Text("q jumps", font_size=TX, color=RED)).arrange(DOWN, buff=0.5).move_to([4.4, 0.4, 0])
        txt = ("You could keep only the half where q four is not negative. But then a smooth turn makes q jump across "
               "the circle. So the two to one mapping cannot be removed without jumps. The book calls it a minor "
               "annoyance.")
        with self.S(txt, cite="M&C §2.9.3, pp. 47–48") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(half), FadeIn(keep_t[0]), ph.animate.set_value(140)],
                      keep=[h, N, B, eax, cst, cdyn], rt=1.2)
            self.add(kd)
            hv.set_value(70)
            self.at(t, T[1][0])
            self.play(ph.animate(rate_func=linear).set_value(220), hv.animate(rate_func=linear).set_value(110),
                      run_time=3.0)
            self.play(FadeIn(keep_t[1]), run_time=0.8)

        qm = VGroup(MathTex(r"\mathbf q =", font_size=MT), colv([0, 0, 0, -1], d=0, font_size=MT)).arrange(RIGHT, buff=0.2)
        qm.move_to([4.4, 0.3, 0])
        qq = Text("which attitude?", font_size=TX, color=VEC).move_to([4.4, -2.0, 0])
        with self.S("Time for a quick check. A file says q is zero, zero, zero, minus one. Which attitude is that?",
                    tone="question") as t:
            self.swap([FadeIn(qm), FadeIn(qq)], keep=[h, N, B, eax, cst, cdyn], rt=1.2)
        self.wait(QPAUSE)

        idt = MathTex(r"A(\mathbf q) = I", font_size=MT, color=GREEN).move_to([4.4, -2.0, 0])
        txt = "No turn at all. It is minus the identity quaternion, and A of q is the identity matrix."
        with self.S(txt, cite="M&C §2.7, p. 39, Eq. (2.90); §2.9.3, p. 47") as t:
            self.seq(t, [(ph.animate(rate_func=smooth).set_value(360), 2.0),
                         ([FadeOut(qq), FadeIn(idt)], 1.0)])
            with self.key_after(t, "q and minus q are the same attitude. Every attitude has exactly two quaternions.",
                                cite="M&C §2.9.3, p. 47") as t2:
                self.seq(t2, [(Circumscribe(VGroup(cst, cdyn), color=VEC, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 4 · Chaining turns
    # ==================================================================
    def ch_chain(self):
        h = self.heading("4 · Chaining turns")
        s1, s2 = ValueTracker(0.0), ValueTracker(0.0)
        getB = lambda: A_ax([0, 0, 1], s1.get_value() * 60 * DEGREES)
        getC = lambda: A_ax([1, 0, 0], s2.get_value() * 50 * DEGREES) @ getB()
        mats = [A_BN, A_CN] + [A_ax([0, 0, 1], s * 60 * DEGREES) for s in np.linspace(0, 1, 5)] + \
               [A_ax([1, 0, 0], s * 50 * DEGREES) @ A_BN for s in np.linspace(0, 1, 5)]
        v = self.axis_view(LBOX, mats, pad=0.5)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3, sw=5)
        Bg = frame3(v, getB, [None] * 3, [C1, C2, C3], sw=4, opacity=0.35)
        Cf = frame3(v, getC, [None] * 3, [C1, C2, C3], sw=7)
        Am = MathTex(r"A_{CN}", "=", r"A_{CB}", r"\,A_{BN}", font_size=MT, color=GREY_B).move_to([RX, 1.8, 0])
        steps = VGroup(MathTex(r"60^\circ \text{ about } \mathbf n_3", font_size=MS),
                       MathTex(r"50^\circ \text{ about new } \mathbf b_1", font_size=MS)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX, -1.9, 0])
        txt = ("Your drone turns sixty degrees about n three, then fifty degrees about its new axis b one. In lesson one, "
               "you multiplied the matrices. A C N equals A C B times A B N.")
        with self.S(txt, cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(N), FadeIn(Bg), FadeIn(Cf)], rt=1.0)
            self.play(FadeIn(steps[0]), s1.animate(rate_func=smooth).set_value(1), run_time=1.6)
            self.play(FadeIn(steps[1]), s2.animate(rate_func=smooth).set_value(1), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(Am), run_time=1.5)

        Qm = MathTex(r"\mathbf q_{CN}", "=", r"\mathbf q_{CB}", r"\;\square\;", r"\mathbf q_{BN}", font_size=MT,
                     color=VEC).move_to([RX, 0.4, 0])
        with self.S("Can you chain quaternions the same way?", tone="question") as t:
            self.seq(t, [(FadeIn(Qm), 1.0)])
        self.wait(PAUSE)

        Qm2 = MathTex(r"\mathbf q_{CN}", "=", r"\mathbf q_{CB}", r"\otimes", r"\mathbf q_{BN}", font_size=MT,
                      color=VEC).move_to([RX, 0.4, 0])
        rule = MathTex(r"A(\mathbf q\otimes\mathbf p) = A(\mathbf q)\,A(\mathbf p)", font_size=MT,
                       color=GREEN).move_to([RX, -0.9, 0])
        txt = ("Yes, with a quaternion product. This course uses the product of Markley and Crassidis. With it, the "
               "matrix of a product is the product of the two matrices, in the same order. So the newest turn "
               "stands on the left, as before.")
        with self.S(txt, cite="M&C §2.7, p. 37, Eq. (2.82a); §2.9.3, p. 47, Eq. (2.133)") as t:
            T = self.sent_times(t, txt)
            self.play(ReplacementTransform(Qm, Qm2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeOut(steps), FadeIn(rule), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(VGroup(Am[2], Qm2[2]), color=WHITE, scale_factor=1.2), run_time=1.5)

        mc = VGroup(Text("course product (M&C)", font_size=TX, color=GREEN),
                    MathTex(r"A(\mathbf q\otimes\mathbf p) = A(\mathbf q)\,A(\mathbf p)", font_size=MT, color=GREEN)
                    ).arrange(DOWN, buff=0.3).move_to([0, 1.7, 0])
        ham = VGroup(Tex(r"Hamilton's product $\leftrightarrow$ M\&C's $\odot$", font_size=MS, color=RED),
                     MathTex(r"A(\mathbf q\odot\mathbf p) = A(\mathbf p)\,A(\mathbf q)", font_size=MT, color=RED)
                     ).arrange(DOWN, buff=0.3).move_to([0, -0.5, 0])
        txt = ("Here is the trap. Hamilton introduced quaternions in the nineteenth century. His product matches the "
               "book's second product, written with a circled dot. With it, the order is reversed.")
        with self.S(txt, cite="M&C §2.7, pp. 37–38, Eqs. (2.82b), (2.83); §2.9.3, p. 47") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(mc)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(ham[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(ham[1]), run_time=1.2)
            self.play(Indicate(ham[1], color=RED, scale_factor=1.08), run_time=1.2)

        chk = VGroup(Text("before you reuse a formula:", font_size=TX, color=WHITE),
                     Text("scalar first or last?  which product?", font_size=TX, color=VEC)
                     ).arrange(DOWN, buff=0.2).move_to([0, -2.4, 0])
        one = Text("they differ in one place: find it (lesson)", font_size=TS, color=GREY_B)
        txt = ("The two products differ in exactly one place. Finding it is your exercise in the lesson. And the "
               "book gives clear advice. Before you reuse a quaternion formula, check its conventions.")
        with self.S(txt, cite="M&C §2.7, pp. 37–38") as t:
            T = self.sent_times(t, txt)
            self.play(VGroup(mc, ham).animate.shift(0.35 * UP), run_time=1.0)
            one.next_to(ham, DOWN, buff=0.3)
            self.play(FadeIn(one), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(chk), run_time=1.5)

        # conjugate
        cc = np.array([-3.4, -0.4, 0])
        Rr = 1.5
        cst, _, _ = self.half_circle(cc, Rr, lambda: PHI0 / 2)
        pq = cc + Rr * np.array([np.cos(PHI0 / 2), np.sin(PHI0 / 2), 0])
        pc = cc + Rr * np.array([np.cos(PHI0 / 2), -np.sin(PHI0 / 2), 0])
        dq = VGroup(Line(cc, pq, color=WHITE, stroke_width=5), Dot(pq, radius=0.13, color=WHITE),
                    MathTex(r"\mathbf q", font_size=MS).move_to(pq + np.array([-0.35, -0.2, 0])))
        dc = VGroup(Line(cc, pc, color=RED, stroke_width=5), Dot(pc, radius=0.13, color=RED),
                    MathTex(r"\mathbf q^*", font_size=MS, color=RED).next_to(pc, DR, buff=0.08))
        cols = VGroup(colv(Q0, font_size=MT), arrow2(ORIGIN, 1.1 * RIGHT, RED, 6, 0.24), colv(Q0C, font_size=MT, color=RED)
                      ).arrange(RIGHT, buff=0.3).move_to([3.1, 0.6, 0])
        inv = MathTex(r"\mathbf q^* = \mathbf q^{-1}", font_size=MT, color=RED).move_to([3.1, -2.1, 0])
        txt = ("One more tool. To undo a turn, flip the sign of the vector part. For a unit quaternion, this "
               "conjugate is the inverse.")
        with self.S(txt, cite="M&C §2.7, p. 39, Eqs. (2.91), (2.95); §2.9.3, p. 46") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cst), FadeIn(dq), FadeIn(cols[0])], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(TransformFromCopy(dq, dc), GrowArrow(cols[1]), FadeIn(cols[2]), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(inv), run_time=1.2)

        # quick check: Hamilton order
        slot = VGroup(MathTex(r"\text{Hamilton:}\ \ \mathbf q_{CN} =", font_size=MT, color=RED),
                      Square(1.35, color=WHITE, stroke_width=5), MathTex(r"\odot", font_size=MT, color=RED),
                      Square(1.35, color=WHITE, stroke_width=5)).arrange(RIGHT, buff=0.3).move_to([0, 0.9, 0])
        chips = VGroup(MathTex(r"\mathbf q_{CB}", font_size=MT, color=VEC), MathTex(r"\mathbf q_{BN}", font_size=MT,
                                                                                   color=VEC)).arrange(RIGHT, buff=1.5)
        chips.move_to([0, -1.2, 0])
        newest = Text("newest turn", font_size=TS, color=VEC).next_to(chips[0], DOWN, buff=0.25)
        with self.S("Time for a quick check. With Hamilton's product, where does the newest turn go?",
                    tone="question") as t:
            self.swap([FadeIn(slot), FadeIn(chips), FadeIn(newest)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        txt = "On the right, because the order is reversed. The oldest turn now stands on the left."
        with self.S(txt, cite="M&C §2.7, p. 37, Eq. (2.83); §2.9.3, p. 47") as t:
            T = self.sent_times(t, txt)
            self.play(chips[0].animate.move_to(slot[3]), FadeOut(newest), run_time=1.5)
            self.at(t, T[1][0])
            self.play(chips[1].animate.move_to(slot[1]), run_time=1.5)
            keyf = MathTex(r"\mathbf q_{CN} = \mathbf q_{CB}\otimes\mathbf q_{BN}", font_size=MT, color=GREEN)
            keyf.move_to([0, -1.6, 0])
            with self.key_after(t, "With the book's product, quaternions chain like matrices. Always check which "
                                   "product a source uses.", cite="M&C §2.9.3, p. 47, Eq. (2.133); §2.7, p. 38") as t2:
                self.swap([FadeIn(keyf)], keep=[h, slot, chips], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 5 · The attitude error
    # ==================================================================
    def ch_error(self):
        h = self.heading("5 · The attitude error")
        A_R = A_q(Q_REF)
        v = self.axis_view(LBOX, [A_R, A_ACT], pad=0.5)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=4)
        Rf = frame3(v, lambda: A_R, [None] * 3, [WHITE] * 3, sw=5, opacity=0.6, live=False)
        Bf = frame3(v, lambda: A_ACT, [None] * 3, [C1, C2, C3], sw=7, live=False)
        leg = VGroup(Text("reference", font_size=TX, color=WHITE), Text("actual", font_size=TX, color=C1)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([RX, 2.2, 0])
        txt = "Your spacecraft should hold a reference attitude, q ref. It actually sits at q. How far off is it?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h), FadeIn(N), FadeIn(Rf), FadeIn(leg[0])], rt=1.0)
            self.seq(t, [([FadeIn(Bf), FadeIn(leg[1])], 1.2)])
        self.wait(PAUSE)

        f1 = MathTex(r"\delta\mathbf q = \mathbf q\otimes\mathbf q_{ref}^{-1}", font_size=MT, color=VEC).move_to([RX, 0.7, 0])
        f2 = MathTex(r"A(\delta\mathbf q) = A(\mathbf q)\,A(\mathbf q_{ref})^T", font_size=MS).move_to([RX, -0.6, 0])
        f3g = VGroup(*[Text(x, font_size=TS, color=GREY_B) for x in
                       ("the turn from", "where you should be", "to where you are")]
                     ).arrange(DOWN, buff=0.12).move_to([RX, -2.1, 0])
        txt = ("The error quaternion is q, times the inverse of q ref. In matrices, it is A of q, times A of q ref "
               "transposed. It is the turn from where you should be, to where you are.")
        with self.S(txt, cite="M&C §7.2, p. 289, Eq. (7.2); §2.7, p. 39, Eq. (2.95); §2.9.3, p. 47, Eq. (2.133)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(f1), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(f2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(f3g), Indicate(Bf, color=WHITE, scale_factor=1.0), run_time=1.5)

        dqg = VGroup(MathTex(r"\delta\mathbf q =", font_size=MT, color=VEC), colv(DQ, font_size=MT, color=VEC)
                     ).arrange(RIGHT, buff=0.2).move_to([RX, 0.1, 0])
        off = MathTex(r"20^\circ \text{ about axis } 3", font_size=MS).move_to([RX, 2.2, 0])
        txt = ("Let's compute it. Here the body is twenty degrees off, about its third axis. The error quaternion "
               "is zero, zero, zero point one seven, and zero point nine eight.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(off)], keep=[h, N, Rf, Bf], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dqg), run_time=1.5)

        small = MathTex(r"2\,\delta\mathbf q_v \approx \delta\boldsymbol\theta", font_size=MT, color=GREEN)
        small.move_to([RX, -2.0, 0])
        rad = MathTex(rf"2\,\delta q_3 = {2 * DQ[2]:.2f}\ \mathrm{{rad}} \approx 20^\circ", font_size=MS, color=GREEN)
        rad.move_to([RX, -2.0, 0])
        txt = ("For a small error, twice the vector part is the small rotation vector. Here that is zero point "
               "three five radians, about twenty degrees. The book's regulation controllers feed back this vector part.")
        with self.S(txt, cite="M&C §2.10, p. 59, Eq. (2.184); §7.2, p. 290, Eq. (7.7)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(small), run_time=1.2)
            self.at(t, T[1][0])
            self.play(ReplacementTransform(small, rad), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(dqg[1], color=VEC, scale_factor=1.08), run_time=1.5)

        # the sign trap on an angle circle
        cc = np.array([-3.4, -0.5, 0])
        Ra = 2.0
        u = lambda a: cc + Ra * np.array([np.cos(a), np.sin(a), 0])
        a_ref, a_act = PI / 2, PI / 2 - 20 * DEGREES
        circ = Circle(Ra, color=GREY_B, stroke_width=4).move_to(cc)
        refm = VGroup(Line(cc, u(a_ref), color=WHITE, stroke_width=5), Dot(u(a_ref), radius=0.13, color=WHITE))
        actm = VGroup(Line(cc, u(a_act), color=C1, stroke_width=6), Dot(u(a_act), radius=0.13, color=C1))
        reft = Text("reference", font_size=TS, color=WHITE).next_to(u(a_ref), UP, buff=0.12).shift(0.95 * LEFT + 0.12 * UP)
        actt = Text("actual", font_size=TS, color=C1).move_to(u(a_act) + np.array([1.2, 0.2, 0]))
        pic = VGroup(circ, refm, actm, reft, actt)
        mq = VGroup(MathTex(r"-\delta\mathbf q =", font_size=MT, color=RED), colv(-DQ, font_size=MT, color=RED)
                    ).arrange(RIGHT, buff=0.2).move_to([3.4, 0.4, 0])
        txt = "Here is the trap. Your filter outputs minus q instead, the same attitude. What happens to the error?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(pic)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        long_ = Arc(Ra * 0.62, a_ref, 340 * DEGREES, arc_center=cc, color=RED, stroke_width=8)
        naive = MathTex(r"2\arccos(\delta q_4) = 340^\circ", font_size=MT, color=RED).move_to([3.4, -2.2, 0])
        txt = ("The error quaternion changes sign as well. Now q four is minus zero point nine eight. Read naively, two "
               "times its arc cosine gives three hundred forty degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(mq), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(naive), Create(long_), run_time=2.0)

        trk = ValueTracker(0.0)
        mover = always_redraw(lambda: Dot(cc + Ra * 0.62 * np.array([np.cos(a_ref + trk.get_value() * DEGREES),
                                                                    np.sin(a_ref + trk.get_value() * DEGREES), 0]),
                                          radius=0.15, color=RED))
        unw = Text("unwinding", font_size=40, color=RED, weight="BOLD").move_to([3.4, 2.2, 0])
        txt = ("A control law that ignores this sign does not always take the shortest path. In the book's example, "
               "the error first grows, and only then shrinks. This is called unwinding. The fix uses the sign of q four.")
        with self.S(txt, cite="M&C §7.2, p. 291, Eqs. (7.7), (7.12); §7.6, p. 313") as t:
            T = self.sent_times(t, txt)
            self.add(mover)
            self.play(trk.animate(rate_func=smooth).set_value(340), run_time=max(2.5, T[1][0] - 0.2))
            self.at(t, T[2][0])
            self.play(FadeIn(unw), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(mq[1], color=RED, scale_factor=1.08), run_time=1.2)

        short = Arc(Ra * 0.82, a_ref, -20 * DEGREES, arc_center=cc, color=GREEN, stroke_width=10)
        good = MathTex(r"2\arccos|\delta q_4| = 20^\circ", font_size=MT, color=GREEN).move_to([3.4, -2.2, 0])
        txt = ("For the angle, use the absolute value of q four. Then two times its arc cosine gives twenty "
               "degrees. That holds for q, and for minus q.")
        with self.S(txt, cite="M&C §2.9.3, pp. 45, 47, Eq. (2.124)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(good), Create(short)], keep=[h, pic, mq, long_, unw], rt=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(short, color=GREEN, scale_factor=1.15), run_time=1.5)

        qn = MathTex(r"\delta q_4 = -0.995", font_size=56, color=VEC).move_to([0, 0.8, 0])
        qs = Text("large or small?", font_size=TX, color=VEC).move_to([0, -0.6, 0])
        with self.S("Time for a quick check. The error has q four equal to minus zero point nine nine five. Is the "
                    "error large or small?", tone="question") as t:
            self.swap([FadeIn(qn), FadeIn(qs)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        a11 = MathTex(r"2\arccos(0.995) \approx 11^\circ", font_size=MT, color=GREEN).move_to([0, -0.6, 0])
        txt = "Small. The absolute value is zero point nine nine five, so the angle is about eleven degrees."
        with self.S(txt) as t:
            self.seq(t, [([FadeOut(qs), FadeIn(a11)], 1.5)])
            keyf = MathTex(r"\delta\mathbf q = \mathbf q\otimes\mathbf q_{ref}^{-1}, \quad "
                           r"\text{angle} = 2\arccos|\delta q_4|", font_size=MT, color=VEC).move_to([0, -2.2, 0])
            with self.key_after(t, "The error is q times the inverse of q ref. For its angle, use the absolute value "
                                   "of q four.", cite="M&C §7.2, p. 289, Eq. (7.2); §2.9.3, p. 47") as t2:
                self.swap([FadeIn(keyf)], keep=[h, qn, a11], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.2), 2.0)])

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

        def circ_pic(i, pts):
            c = mid(i)
            r = (ch - 1.2) / 2
            g = VGroup(Circle(r, color=GREY_B, stroke_width=4).move_to(c),
                       Line(c + (r + 0.2) * LEFT, c + (r + 0.2) * RIGHT, color=GREY_B, stroke_width=4))
            for a, col in pts:
                p = c + r * np.array([np.cos(a), np.sin(a), 0])
                g.add(Line(c, p, color=col, stroke_width=5), Dot(p, radius=0.1, color=col))
            return g
        # 1: half angle
        out.append(VGroup(circ_pic(0, [(PHI0 / 2, WHITE)]),
                          cap(0, MathTex(r"\mathbf e\sin\tfrac{\varphi}{2},\ \cos\tfrac{\varphi}{2}", font_size=MS))))
        # 2: matrix, no trig
        g = VGroup(MathTex(r"A(\mathbf q)", font_size=MT), Text("quadratic, no trig", font_size=TS, color=GREEN)
                   ).arrange(DOWN, buff=0.3).move_to(mid(1))
        out.append(VGroup(g, cap(1, Text("4 numbers, 1 rule", font_size=TS))))
        # 3: q and -q
        out.append(VGroup(circ_pic(2, [(PHI0 / 2, WHITE), (PHI0 / 2 + PI, RED)]),
                          cap(2, MathTex(r"A(-\mathbf q) = A(\mathbf q)", font_size=MS))))
        # 4: product
        g = MathTex(r"\mathbf q_{CN} = \mathbf q_{CB}\otimes\mathbf q_{BN}", font_size=MS, color=VEC).move_to(mid(3))
        out.append(VGroup(g, cap(3, Text("chains like matrices", font_size=TS))))
        # 5: error angle
        c = mid(4)
        r = (ch - 1.2) / 2
        g = VGroup(Circle(r, color=GREY_B, stroke_width=4).move_to(c),
                   Arc(r * 0.8, PI / 2, -20 * DEGREES, arc_center=c, color=GREEN, stroke_width=8),
                   Arc(r * 0.55, PI / 2, 340 * DEGREES, arc_center=c, color=RED, stroke_width=5))
        out.append(VGroup(g, cap(4, MathTex(r"2\arccos|\delta q_4|", font_size=MS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The quaternion is the axis times the sine of half the angle, with the cosine last. A of q is "
               "quadratic, with no trigonometry. q and minus q are the same attitude. The book's product chains in "
               "the same order as the matrices. And for the error angle, use the absolute value of q four.")
        with self.S(txt, cite="M&C §2.9.3, pp. 45–47, Eqs. (2.124), (2.125), (2.133); §7.2, p. 289", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=VEC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("double_cover()  ·  D4, D5  ·  gnclab check m01.L3", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Run the double cover plot, and watch q flip sign after one turn. "
                    "Then derive D four and D five on paper, and run the lesson check. See you in lesson four.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
