"""m01.L1 - Frames and direction cosine matrices (animated lecture, v7 visuals).

The narration is the verified v6 script (frozen). The visuals were rebuilt
from scratch in v7 on a fixed layout grid:

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Most slides use a left panel (picture) and a right panel (numbers and
formulas), split at x = 0. Rules kept by the code:

- a slide changes only at the start of a say block, and the old content is
  cross-faded with the new content in one animation (never an empty screen);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- live numbers use a fixed-width format (a phantom minus sign);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4 (as "layout:"
  findings in the visual audit).

Every cited narration block is listed in L1_frames_and_dcms.sources.md.
Conventions (M&C): passive attitude matrix, r_B = A_BN r_N, the rows of
A_BN are the body axes in N components.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 col_vector, course_map, matrix_tex)

# ----------------------------------------------------------------------------
# layout grid (scene units; frame 14.22 x 8)
# ----------------------------------------------------------------------------
HEAD_Y0, HEAD_Y1 = 3.0, 3.75
CX0, CX1, CY0, CY1 = -6.6, 6.6, -3.1, 2.8
SPLIT = 0.0                     # left panel | right panel
GUTTER = 0.3
LBOX = (CX0, SPLIT - GUTTER, CY0, CY1)
RBOX = (SPLIT + GUTTER, CX1, CY0, CY1)
RX = (RBOX[0] + RBOX[1]) / 2    # centre line of the right panel
LX = (LBOX[0] + LBOX[1]) / 2


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
GREYN = GREY_B                    # reference frame N
C1, C2, C3 = RED, GREEN, BLUE     # body axes b1, b2, b3
VEC = YELLOW                      # the physical vector, the Euler axis, highlights

# sizes (phone minimum: MathTex 44, Text 30, stroke 4)
MT = 48
MS = 44
TX = 32
TS = 30
SW = 7                            # arrow stroke

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.0                      # quick-check pause (intended silence)
OVL = 0.3                         # a key sentence starts 0.3 s into the tail silence of the answer clip



# ----------------------------------------------------------------------------
# math (numpy only)
# ----------------------------------------------------------------------------

def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skew(e):
    return np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]], float)


def A_ax(e, th):
    """M&C Eq. (2.108): A(e, th) = cos th I - sin th [e x] + (1 - cos th) e e^T."""
    e = unit(e)
    return np.cos(th) * np.eye(3) - np.sin(th) * skew(e) + (1 - np.cos(th)) * np.outer(e, e)


def R1(a):
    return A_ax([1, 0, 0], a)


def R3(a):
    return A_ax([0, 0, 1], a)


# M&C Eq. (2.164), middle line: the elementary rotations
assert np.allclose(R3(0.3), [[np.cos(0.3), np.sin(0.3), 0], [-np.sin(0.3), np.cos(0.3), 0], [0, 0, 1]])
assert np.allclose(R1(0.3), [[1, 0, 0], [0, np.cos(0.3), np.sin(0.3)], [0, -np.sin(0.3), np.cos(0.3)]])
assert np.allclose(A_ax([0, 1, 0], 0.3), [[np.cos(0.3), 0, -np.sin(0.3)], [0, 1, 0], [np.sin(0.3), 0, np.cos(0.3)]])


def slerp(a, b, t):
    a, b = unit(a), unit(b)
    om = np.arccos(np.clip(a @ b, -1, 1))
    if om < 1e-6:
        return a
    return (np.sin((1 - t) * om) * a + np.sin(t * om) * b) / np.sin(om)


def r2(x, nd=2):
    """Round and remove negative zero."""
    return float(np.round(x, nd)) + 0.0


# chapters 1-3: A_BN = R3(30 deg), r_N = (0.6, 0.8, 0.9)
A30 = R3(30 * DEGREES)
R_N = np.array([0.60, 0.80, 0.90])
R_B = A30 @ R_N
assert np.allclose(np.round(R_B, 2), [0.92, 0.39, 0.90])            # narration: 0.92, 0.39, 0.9
R_B60 = R3(60 * DEGREES) @ R_N
assert np.allclose(np.round(R_B60, 2), [0.99, -0.12, 0.90])
assert np.allclose(np.round(A30, 2), [[0.87, 0.50, 0], [-0.50, 0.87, 0], [0, 0, 1]])
DOT11 = A30[0] * A30[0]                                              # 0.75, 0.25, 0
DOT12 = A30[0] * A30[1]                                              # -0.43, 0.43, 0
assert np.allclose(np.round(DOT11[:2], 2), [0.75, 0.25]) and abs(DOT11.sum() - 1) < 1e-12
assert np.allclose(np.round(DOT12[:2], 2), [-0.43, 0.43]) and abs(DOT12.sum()) < 1e-12

# chapter 4 / 6: 90 deg about axis 1, then 90 deg about the new axis 3 (newest on the left)
A_LEFT = R3(PI / 2) @ R1(PI / 2)
A_RIGHT = R1(PI / 2) @ R3(PI / 2)
assert np.allclose(A_LEFT[0], [0, 0, 1]) and np.allclose(A_RIGHT[0], [0, 1, 0])   # red axis: n3 / n2
A_TWO = A_LEFT
_v = np.array([A_TWO[1, 2] - A_TWO[2, 1], A_TWO[2, 0] - A_TWO[0, 2], A_TWO[0, 1] - A_TWO[1, 0]])
TH_TWO = np.arctan2(np.linalg.norm(_v) / 2, (np.trace(A_TWO) - 1) / 2)
E_TWO = unit(_v)
assert np.allclose(A_ax(E_TWO, TH_TWO), A_TWO) and np.allclose(A_TWO @ E_TWO, E_TWO)
E_INT = np.round(E_TWO * np.sqrt(3)).astype(int)
assert np.allclose(E_TWO * np.sqrt(3), E_INT)                       # e = (1, -1, 1)/sqrt 3
TH_DEG = int(round(np.degrees(TH_TWO)))
assert abs(np.degrees(TH_TWO) - TH_DEG) < 1e-9 and TH_DEG == 120

# chapter 5 quick check
assert np.allclose(R3(PI / 2)[0], [0, 1, 0])

# chapter 6 trap
assert np.cos(1e-8) == 1.0 and np.arccos(np.cos(1e-8)) == 0.0


def trap_data():
    """Median relative error of the angle read back from A(e, t), 40 random axes."""
    rng = np.random.default_rng(1)
    axes = [unit(v) for v in rng.normal(size=(40, 3))]
    xs = np.arange(-9.0, -0.99, 0.1)
    ang_acos, ang_atan = [], []
    floor = 1e-17
    for lx in xs:
        t = 10.0 ** lx
        ea, eb = [], []
        for e in axes:
            M = A_ax(e, t)
            c = (np.trace(M) - 1) / 2
            v = np.array([M[1, 2] - M[2, 1], M[2, 0] - M[0, 2], M[0, 1] - M[1, 0]])
            ea.append(abs(np.arccos(np.clip(c, -1, 1)) - t) / t)
            eb.append(abs(np.arctan2(np.linalg.norm(v) / 2, c) - t) / t)
        ang_acos.append(np.log10(max(np.median(ea), floor)))
        ang_atan.append(np.log10(max(np.median(eb), floor)))
    return xs, np.array(ang_acos), np.array(ang_atan)


TRAP = trap_data()
_i7 = int(np.argmin(np.abs(TRAP[0] + 7)))
assert 0.005 < 10 ** TRAP[1][_i7] < 0.02          # "about one percent" at 1e-7 rad
assert TRAP[2].max() < -15                        # arc tangent: machine precision everywhere
assert all(TRAP[1][TRAP[0] < -7.95] == 0.0)       # exactly zero at and below 1e-8 (relative error 1)


# ----------------------------------------------------------------------------
# number formats
# ----------------------------------------------------------------------------

def fnum(x, d=2):
    """Fixed width: a phantom minus for non-negative values (no '-0.00')."""
    x = r2(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=2, **kw):
    """Column vector with a reserved sign slot: same width for every value."""
    body = r" \\ ".join(fnum(v, d) for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", **kw)


def plain_fmt(v, d):
    t = f"{float(v):.{d}f}"
    return t[1:] if t.startswith("-") and float(t) == 0 else t


def entries(mt, rows, d=2, phantom=False):
    """Glyph groups of the entries of a one-piece bracketed matrix (matrix_tex /
    col_vector / colv): out[i][j]. The bracket glyphs are split evenly."""
    glyphs = list(mt[0].submobjects)
    if phantom:
        strs = [[("-" if r2(v, d) < 0 else "") + f"{abs(r2(v, d)):.{d}f}" for v in r] for r in rows]
    else:
        strs = [[plain_fmt(v, d) for v in r] for r in rows]
    n = sum(len(s) for r in strs for s in r)
    nb = len(glyphs) - n
    assert nb > 0 and nb % 2 == 0, (len(glyphs), n)
    k = nb // 2
    out = []
    for r in strs:
        row = []
        for s in r:
            row.append(VGroup(*glyphs[k:k + len(s)]))
            k += len(s)
        out.append(row)
    return out


def symmat(rows, size=MT):
    body = r" \\ ".join(" & ".join(r) for r in rows)
    return MathTex(r"\left[\,\begin{array}{rrr}" + body + r"\end{array}\,\right]", font_size=size)


def sym_entries(mt, rows):
    """Glyph groups of a symbolic matrix whose entries are 'c', 's', '-s', '0', '1'."""
    glyphs = list(mt[0].submobjects)
    n = sum(len(s) for r in rows for s in r)
    k = (len(glyphs) - n) // 2
    out = []
    for r in rows:
        row = []
        for s in r:
            row.append(VGroup(*glyphs[k:k + len(s)]))
            k += len(s)
        out.append(row)
    return out


# ----------------------------------------------------------------------------
# orthographic 3-D projection, fitted into a panel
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
        """Scale and place so that the projected points (plus `pad` for labels) fill `box`."""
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
    """Put a label just beyond an arrow tip, in the arrow's screen direction."""
    n = np.linalg.norm(d[:2])
    d = d / n if n > 1e-3 else UP
    r = 0.5 * (lab.width * abs(d[0]) + lab.height * abs(d[1]))
    lab.move_to(tip + d * (gap + r))


class Vec3(VGroup):
    """A 3-D vector (function of time) drawn as a flat arrow, with an optional label."""

    def __init__(self, view, getv, color, label=None, size=MS, sw=SW, tip=0.24, opacity=1.0,
                 loff=(0, 0, 0), base=None, live=True):
        super().__init__()
        self.view, self.getv, self.col, self.sw, self.tip, self.op = view, getv, color, sw, tip, opacity
        self.base = base or (lambda: np.zeros(3))
        self.loff = np.array(loff, float)
        self.arrow = arrow2(ORIGIN, RIGHT, color, opacity=opacity)
        self.add(self.arrow)
        self.lab = MathTex(label, font_size=size, color=color) if label else None
        if self.lab is not None:
            self.add(self.lab)
        self.refresh()
        if live:
            self.add_updater(lambda m: m.refresh())

    def refresh(self):
        b0 = np.asarray(self.base(), float)
        v = np.asarray(self.getv(), float)
        a, b = self.view.p(b0), self.view.p(b0 + v)
        op = float(self.arrow.get_stroke_opacity())       # keep a dimmed / faded state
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


def shadow_lines(view, v, color, sw=4):
    """Dashed lines from the tip of v to its foot in the 1-2 plane, from the foot
    to axes 1 and 2, and from the tip to axis 3; thick segments on the three axes."""
    v = np.asarray(v, float)
    O, P, F = view.p([0, 0, 0]), view.p(v), view.p([v[0], v[1], 0])
    X, Y, Z = view.p([v[0], 0, 0]), view.p([0, v[1], 0]), view.p([0, 0, v[2]])
    pairs = [(F, X), (F, Y)]
    if abs(v[2]) > 1e-6:
        pairs = [(P, F)] + pairs + [(P, Z)]
    dash = VGroup(*[DashedLine(a, b, color=color, stroke_width=sw, dash_length=0.1) for a, b in pairs
                    if np.linalg.norm(b - a) > 0.05])
    segs = VGroup(*[Line(O, E, color=color, stroke_width=12).set_opacity(0.9) for E in (X, Y, Z)
                    if np.linalg.norm(E - O) > 0.05])
    return dash, segs


def arc3(view, a, b, radius, color, sw=5):
    pts = [view.p(radius * slerp(a, b, s)) for s in np.linspace(0, 1, 30)]
    return VMobject(color=color, stroke_width=sw).set_points_smoothly(pts)


def right_angle3(view, a, b, size=0.2, color=WHITE):
    a, b = unit(a) * size, unit(b) * size
    return VMobject(color=color, stroke_width=4).set_points_as_corners([view.p(a), view.p(a + b), view.p(b)])


def band_title(text):
    """Heading-band title that does not mark a chapter (intro slides, sub-steps)."""
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m01.L1"
    title = "Frames and direction cosine matrices"

    # -- checks -------------------------------------------------------------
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
        """Framework objects with small text by design (course map, title kicker)."""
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

    # -- timing helpers ------------------------------------------------------
    def content(self):
        return [m for m in self.mobjects if m is not self._cite_mob]

    def S(self, text, cite=None, tone="normal"):
        """say(); an uncited block also clears the previous citation."""
        if cite is None:
            self.clear_cite()
        return self.say(text, cite=cite, tone=tone)

    def swap(self, new, keep=(), rt=1.0):
        """Cross-fade: everything on screen (except `keep`) out, `new` in, in ONE
        animation. Used only as the first step of a say block."""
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
        """Play steps [(anims, seconds), ...] one after another inside a say clip."""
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
        """(start, end) of each sentence, relative to the clip start, from the
        per-sentence audio, scaled so that they fill the clip exactly."""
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
        """The key sentence starts 0.3 s into the tail silence of the answer clip."""
        self.at(t, t.duration - OVL)
        return self.say(text, cite=cite, tone="key")

    def construct(self):
        self.intro()
        self.ch_two_frames()
        self.ch_rows()
        self.ch_tests()
        self.ch_order()
        self.ch_shadows()
        self.ch_euler()
        self.ch_recap()

    # ==================================================================
    # Intro: why -> where we are -> prerequisites -> goals -> agenda
    # ==================================================================
    def spacecraft(self, c0, ang):
        """2-D spacecraft: body, boom with two panels, boresight arrow (index 4)."""
        body = RoundedRectangle(width=1.7, height=0.75, corner_radius=0.1, fill_color=GREY_C, fill_opacity=1,
                                stroke_color=WHITE, stroke_width=4)
        boom = Line(1.25 * DOWN, 1.25 * UP, color=GREY_B, stroke_width=5)
        pu = Rectangle(width=0.5, height=0.75, fill_color=BLUE_E, fill_opacity=1, stroke_color=BLUE,
                       stroke_width=4).move_to(1.6 * UP)
        pd = pu.copy().move_to(1.6 * DOWN)
        bore = arrow2(0.85 * RIGHT, 2.6 * RIGHT, VEC, sw=8, tip=0.3)
        g = VGroup(boom, pu, pd, body, bore)
        g.rotate(ang, about_point=ORIGIN).shift(c0)
        return g

    def intro(self):
        # 1 ---------------------------------------------------------------
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 1 · about 11 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.move_to([0, 0, 0]).align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])         # framework kicker (28)
        vl, vr = View(40, 20), View(40, 20)
        tips = [np.eye(3)[i] for i in range(3)] + [np.zeros(3)]
        e0 = unit([0.3, -0.5, 1.0])
        spin = [A_ax(e0, a)[i] for a in np.linspace(0, 70 * DEGREES, 8) for i in range(3)]
        vl.fit(tips + spin, (-6.4, -2.6, -2.45, 0.25), pad=0.2)
        vr.fit(tips + spin, (2.6, 6.4, -2.45, 0.25), pad=0.2)
        tt = ValueTracker(0)
        N0 = frame3(vl, lambda: np.eye(3), [None] * 3, [GREYN] * 3, sw=6)
        B0 = frame3(vr, lambda: A_ax(e0, tt.get_value()), [None] * 3, [C1, C2, C3], sw=6)
        capl = Text("fixed in space", font_size=TS, color=GREY_B).move_to([-4.5, -2.8, 0])
        capr = Text("fixed in the spacecraft", font_size=TS, color=GREY_B).move_to([4.5, -2.8, 0])
        capr.align_to([CX1 - 0.15, 0, 0], RIGHT)
        link = arrow2([-1.7, -1.0, 0], [1.7, -1.0, 0], VEC, sw=6, tip=0.3)
        A_lab = MathTex(r"A_{BN}", font_size=56, color=VEC).next_to(link, UP, buff=0.2)
        one = Text("one matrix", font_size=TS, color=VEC).next_to(link, DOWN, buff=0.25)
        txt = ("Welcome to lesson one. Markley and Crassidis put it plainly. Attitude determination is "
               "basically about estimating one matrix. It turns vectors from a frame fixed in space into a "
               "frame fixed in the spacecraft.")
        with self.S(txt, cite="M&C §2.8, p. 40") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(N0), FadeIn(B0), run_time=1.5)
            self.at(t, T[2][0])
            self.play(GrowArrow(link), FadeIn(A_lab), FadeIn(one), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(capl), FadeIn(capr), run_time=1.0)
            self.play(tt.animate(rate_func=smooth).set_value(70 * DEGREES),
                      run_time=max(1.5, min(4.0, t.remaining - 0.6)))

        # 2 ---------------------------------------------------------------
        rng = np.random.default_rng(7)
        pts = [(x, y) for x, y in zip(rng.uniform(CX0 + 0.2, CX1 - 0.2, 70), rng.uniform(CY0 + 0.2, CY1 - 0.2, 70))
               if not (x < 0.8 and y > 1.0) and not (-5.6 < x < 0.8 and y < 1.0) and not (x > 3.5 and y > 0.9)]
        stars = VGroup(*[Dot([x, y, 0], radius=0.035, color=GREY_B) for x, y in pts[:30]])
        target = Star(n=5, outer_radius=0.34, inner_radius=0.15, color=YELLOW, fill_opacity=1,
                      stroke_width=4).move_to([4.9, 1.7, 0])
        c0 = np.array([-2.9, -0.9, 0])
        start = -35 * DEGREES
        aim = float(np.arctan2(*(target.get_center() - c0)[[1, 0]]))
        sc = self.spacecraft(c0, start)
        job1 = Text("1 · determine: where does it point?", font_size=TX)
        job2 = Text("2 · control: turn it to the target", font_size=TX)
        jobs = VGroup(job1, job2).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        jobs.align_to([CX0 + 0.2, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        q = Text("?", font_size=48, color=VEC).next_to(sc[4].get_end(), DR, buff=0.1)
        txt = ("Here is why it matters. Attitude determination and control has two jobs. Find out which way "
               "the spacecraft points. Then turn it to where you want.")
        with self.S(txt, cite="M&C Ch. 1, p. 1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(stars), FadeIn(target), FadeIn(sc)], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(job1, shift=0.2 * RIGHT), FadeIn(q), Indicate(sc[4], color=VEC, scale_factor=1.1),
                      run_time=1.5)
            self.at(t, T[3][0] - 0.5)
            self.play(FadeIn(job2, shift=0.2 * RIGHT), FadeOut(q),
                      Rotate(sc, aim - start, about_point=c0), run_time=max(1.2, min(2.5, t.remaining - 0.4)),
                      rate_func=smooth)

        los = DashedLine(sc[4].get_end(), target.get_center() + 0.4 * LEFT * np.cos(aim) + 0.4 * DOWN * np.sin(aim),
                         color=YELLOW, stroke_width=4, dash_length=0.15)
        name = Text("Hubble Space Telescope", font_size=36, color=WHITE)
        name.align_to([CX0 + 0.2, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        hours = Text("one spot, for hours", font_size=TX, color=VEC).next_to(name, DOWN, aligned_edge=LEFT, buff=0.3)
        txt = ("Take the Hubble Space Telescope. It holds its mirror on one spot in the sky for several "
               "hours, to collect faint light.")
        with self.S(txt, cite="M&C Ch. 1, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(name)], keep=[stars, target, sc], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(los), run_time=1.5)
            self.play(FadeIn(hours), Indicate(target, color=YELLOW, scale_factor=1.4), run_time=1.5)

        big = Text("drift < 0.007 arcsec", font_size=48, color=YELLOW, weight="BOLD").move_to([0, 2.1, 0])
        eye = VGroup(Ellipse(width=0.7, height=0.4, color=WHITE, stroke_width=4),
                     Dot(radius=0.09, color=WHITE)).move_to([-5.4, -1.0, 0])
        hair = Line([5.4, -1.45, 0], [5.4, -0.55, 0], color=WHITE, stroke_width=5)
        ray1 = Line(eye.get_right(), hair.get_top(), color=GREY_B, stroke_width=4)
        ray2 = Line(eye.get_right(), hair.get_bottom(), color=GREY_B, stroke_width=4)
        dist = Text("about 1.5 km", font_size=TX).move_to([0, -0.15, 0])
        hl = Text("a human hair", font_size=TS).next_to(hair, DOWN, buff=0.3).align_to([CX1 - 0.2, 0, 0], RIGHT)
        diag = VGroup(eye, ray1, ray2, hair)
        txt = ("It drifts by no more than seven thousandths of an arcsecond. That is a human hair, seen from "
               "about one and a half kilometres.")
        with self.S(txt, cite="M&C Ch. 1, p. 6") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(big, shift=0.2 * DOWN)], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(diag), run_time=1.2)
            self.play(FadeIn(dist), FadeIn(hl), run_time=1.0)

        # where we are -------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)            # framework map (module labels are small by design)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of((CX0, CX1, CY0, CY1)))
        mods, ltitle, lessons = cmap
        txt = ("This is where you are. Module one, lesson one, the first lecture of the course. Euler angles "
               "and quaternions come next. In Module six, you build an attitude filter on top of them.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(VGroup(lessons[1], lessons[2]), color=WHITE, scale_factor=1.08), run_time=1.6)
            self.at(t, T[3][0])
            self.play(Circumscribe(mods[5], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.8)

        # prerequisites -----------------------------------------------------
        h_need = band_title("What you need")
        v_ic = VGroup(arrow2(ORIGIN, 1.4 * RIGHT + 0.8 * UP, VEC, sw=8, tip=0.3),
                      MathTex(r"\mathbf r", font_size=60, color=VEC))
        v_ic[1].next_to(v_ic[0].get_end(), RIGHT, buff=0.15)
        icons = VGroup(v_ic, MathTex(r"\mathbf a \cdot \mathbf b", font_size=64), MathTex(r"M\,\mathbf x", font_size=64))
        caps = VGroup(Text("vectors", font_size=TX, color=GREY_B), Text("dot products", font_size=TX, color=GREY_B),
                      Text("matrix times vector", font_size=TX, color=GREY_B))
        cols = VGroup(*[VGroup(i, c).arrange(DOWN, buff=0.5) for i, c in zip(icons, caps)]).arrange(RIGHT, buff=1.2)
        cols.move_to(center_of((CX0, CX1, CY0, CY1)))
        with self.S("You only need vectors, dot products, and a matrix times a vector.") as t:
            self.swap([FadeIn(h_need)], rt=0.8)
            self.seq(t, [(LaggedStart(*[FadeIn(c, shift=0.2 * UP) for c in cols], lag_ratio=0.5), 2.2)])

        # learning goals -------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ say what $A_{BN}$ does to a vector's numbers", font_size=MS),
            Tex(r"2 $\,\cdot\,$ read each body axis from its row", font_size=MS),
            Tex(r"3 $\,\cdot\,$ write $R_1, R_2, R_3$ and chain them in order", font_size=MS),
            Tex(r"4 $\,\cdot\,$ find the axis and angle of a rotation", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        goals.move_to(center_of((CX0, CX1, CY0, CY1)))
        txt = ("By the end, you can do four things. Say what A B N does to a vector's numbers. Read each body axis from "
               "its row. Write the elementary rotations, and chain them in order. And find the axis and angle "
               "of a rotation.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(4):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        # agenda ---------------------------------------------------------------
        h_route = band_title("The route")
        route = agenda(["One arrow, two sets of numbers", "What the rows mean",
                        "Two tests for a real attitude matrix", "Order matters", "Build a rotation from shadows",
                        "One axis, one angle", "Recap"])
        route.move_to(center_of((CX0, CX1, CY0, CY1)))
        with self.S("Here is the route. Six ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.4)])

    # ==================================================================
    # 1 · One arrow, two sets of numbers
    # ==================================================================
    CH1_COLS = (RX - 1.5, RX + 1.5)   # x of the r_N and r_B columns
    CH1_COLY = 1.15

    def ch1_picture(self, getR, n3_label=r"\mathbf n_3"):
        v = View(25, 30)
        LA = 1.3
        pts = [LA * np.eye(3)[i] for i in range(3)] + [R_N, 1.75 * R_N, np.zeros(3)] + \
              [LA * R3(a)[i] for a in np.linspace(0, 60 * DEGREES, 7) for i in range(2)]
        v.fit(pts, LBOX, pad=0.65)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", n3_label], [GREYN] * 3, length=LA)
        rv = Vec3(v, lambda: R_N, VEC, r"\mathbf r", sw=9, tip=0.3)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", None], [C1, C2, C3], length=LA)
        return v, N, rv, B

    def ch1_columns(self, getR=None):
        """r_N (static) and r_B (live if getR is given) as fixed-width columns with labels."""
        xN, xB = self.CH1_COLS
        y = self.CH1_COLY
        cN = colv(R_N, font_size=MT, color=GREYN).move_to([xN, y, 0])
        lN = MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).next_to(cN, UP, buff=0.3)
        if getR is None:
            return VGroup(lN, cN)
        cB = always_redraw(lambda: colv(np.asarray(getR()) @ R_N, font_size=MT, color=C3).move_to([xB, y, 0]))
        lB = MathTex(r"\mathbf r_B", font_size=MT, color=C3).move_to([xB, lN.get_center()[1], 0])
        return VGroup(lN, cN), VGroup(lB, cB)

    def eq_rB(self):
        eq = MathTex(r"\mathbf r_B", "=", r"A_{BN}", r"\,\mathbf r_N", font_size=60)
        eq[0].set_color(C3)
        eq[3].set_color(GREYN)
        return eq.move_to([RX, -0.95, 0])

    def ch_two_frames(self):
        h = self.heading("1 · One arrow, two sets of numbers")
        tb = ValueTracker(0)
        getR = lambda: R3(tb.get_value() * 30 * DEGREES)
        v, N, rv, B = self.ch1_picture(getR)
        sun_c = v.p(R_N * 1.55)
        sun = VGroup(Circle(0.22, color=VEC, fill_opacity=1, stroke_width=4),
                     *[Line(0.32 * np.array([np.cos(a), np.sin(a), 0]), 0.48 * np.array([np.cos(a), np.sin(a), 0]),
                            color=VEC, stroke_width=4) for a in np.linspace(0, TAU, 9)[:-1]]).move_to(sun_c)
        sun_t = Text("Sun", font_size=TS, color=VEC).next_to(sun, RIGHT, buff=0.2)
        txt = ("Picture this. The yellow arrow points from your spacecraft to the Sun. What are its three "
               "numbers? That depends on whose axes you use. The arrow itself exists on its own, without "
               "any frame.")
        with self.S(txt, cite="M&C §2.4, p. 25") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h)], rt=0.8)
            self.play(GrowArrow(rv.arrow), FadeIn(rv.lab), FadeIn(sun), FadeIn(sun_t), run_time=1.5)
            self.add(rv)
            self.at(t, T[3][0])
            self.play(FadeIn(N), run_time=1.5)
            self.at(t, T[4][0])
            self.play(N.animate.set_opacity(0.25), run_time=1.0)
            self.play(Indicate(rv.arrow, color=VEC, scale_factor=1.08), run_time=1.2)

        dash, segs = shadow_lines(v, R_N, VEC)
        colN = self.ch1_columns()
        ent = entries(colN[1], [[x] for x in R_N], phantom=True)
        for e in ent:
            e[0].set_opacity(0)
        txt = ("Take the grey frame, N. Drop the arrow's shadow onto each grey axis. Those three shadows "
               "are its components in N. Zero point six, zero point eight, and zero point nine.")
        with self.S(txt, cite="M&C §2.4, p. 25, Eq. (2.41)") as t:
            T = self.sent_times(t, txt)
            self.swap([N.animate.set_opacity(1), FadeOut(sun), FadeOut(sun_t)], keep=[h, rv, N, sun, sun_t], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(dash), run_time=1.5)
            self.play(Create(segs), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(colN), run_time=1.0)
            self.at(t, T[3][0])
            for k in range(3):
                self.play(ent[k][0].animate.set_opacity(1), Indicate(segs[k], color=VEC, scale_factor=1.0),
                          run_time=0.8)

        for vec in B[:2]:
            vec.lab.set_opacity(0)
        ring = [v.p([0.3 * np.cos(a_), 0.3 * np.sin(a_), 0.95]) for a_ in np.linspace(-2.2, 1.9, 40)]
        turn = VGroup(VMobject(color=VEC, stroke_width=5).set_points_smoothly(ring[:-2]),
                      arrow2(ring[-4], ring[-1], VEC, sw=5, tip=0.2))
        txt = ("Now a second frame arrives. It is the body frame, B. It will turn thirty degrees about "
               "the vertical axis.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(B)], keep=[h, rv, N, colN], rt=1.2)
            self.at(t, T[2][0])
            self.play(Create(turn), run_time=1.5)

        colB = self.ch1_columns(getR)[1]
        n3lab = MathTex(r"\mathbf n_3{=}\mathbf b_3", font_size=MS, color=GREYN)
        n3lab.move_to(N[2].lab.get_center()).align_to(N[2].lab, LEFT)
        pas = Text("passive view", font_size=36, color=WHITE).move_to([RX, -0.95, 0])
        txt = ("Here it turns. Keep your eye on the arrow. It stays exactly where it was. Only the numbers change. "
               "The book calls this the passive view. A fixed vector is described in a new frame.")
        with self.S(txt, cite="M&C §2.4, p. 26") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(colB)], keep=[h, rv, N, B, colN], rt=1.0)
            self.play(tb.animate(rate_func=smooth).set_value(1), run_time=3.5)
            self.at(t, T[1][0])
            self.play(Indicate(rv.arrow, color=VEC, scale_factor=1.08), run_time=1.2)
            self.play(B[0].lab.animate.set_opacity(1), B[1].lab.animate.set_opacity(1),
                      Transform(N[2].lab, n3lab), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(colB, color=C3, scale_factor=1.1), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(pas), run_time=1.0)

        eq = self.eq_rB()
        rl = CurvedArrow(eq[3].get_bottom() + 0.15 * DOWN, eq[0].get_bottom() + 0.15 * DOWN, angle=-1.0,
                         color=VEC, stroke_width=5, tip_length=0.22)
        rlt = Text("from N to B", font_size=TS, color=VEC).next_to(rl, DOWN, buff=0.15)
        txt = ("The matrix that converts the numbers is the attitude matrix, A B N. r in B equals A B N "
               "times r in N. Read the subscripts from right to left. The matrix takes you from N to B.")
        with self.S(txt, cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eq[2])], keep=[h, rv, N, B, colN, colB], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(VGroup(eq[0], eq[1], eq[3])), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(rl), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(rlt), run_time=1.0)

        # worked example (full width)
        Am = matrix_tex(A30, font_size=MT)
        rn = col_vector(R_N, font_size=MT, color=GREYN)
        rb = col_vector(R_B, font_size=MT, color=C3)
        prod = VGroup(Am, MathTex(r"\cdot", font_size=60), rn, MathTex("=", font_size=60), rb).arrange(RIGHT, buff=0.4)
        labs = VGroup(MathTex(r"A_{BN}", font_size=MT).next_to(Am, UP, buff=0.3),
                      MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).next_to(rn, UP, buff=0.3),
                      MathTex(r"\mathbf r_B", font_size=MT, color=C3).next_to(rb, UP, buff=0.3))
        for lab in labs[1:]:
            lab.align_to(labs[0], DOWN)
        grp = VGroup(prod, labs).move_to(center_of((CX0, CX1, CY0, CY1)))
        arows = entries(Am, A30)
        bents = entries(rb, [[x] for x in R_B])
        for e in bents:
            e[0].set_opacity(0)
        txt = ("Let's check it with real numbers. Row one of the matrix, times r in N, gives zero point nine two. "
               "Row two gives zero point three nine. Row three gives zero point nine. Those are exactly the "
               "numbers we saw in B.")
        with self.S(txt, cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(grp)], keep=[h], rt=1.2)
            for i in range(3):
                self.at(t, T[i + 1][0])
                anims = [VGroup(*arows[i]).animate.set_color(VEC), bents[i][0].animate.set_opacity(1)]
                if i > 0:
                    anims.append(VGroup(*arows[i - 1]).animate.set_color(WHITE))
                self.play(*anims, run_time=1.2)
            self.at(t, T[4][0])
            self.play(VGroup(*arows[2]).animate.set_color(WHITE), Indicate(rb, color=C3, scale_factor=1.15),
                      run_time=1.5)

        # quick check
        tb2 = ValueTracker(1)
        getR2 = lambda: R3(tb2.get_value() * 30 * DEGREES)
        v2, N2, rv2, B2 = self.ch1_picture(getR2, n3_label=r"\mathbf n_3{=}\mathbf b_3")
        colN2, colB2 = self.ch1_columns(getR2)
        with self.S("Time for a quick check. The body turns on, to sixty degrees. Which numbers change, r in N, or r in B?",
                    tone="question") as t:
            self.swap([FadeIn(N2), FadeIn(B2), FadeIn(rv2), FadeIn(colN2), FadeIn(colB2)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        with self.S("Only r in B changes. r in N stays zero point six, zero point eight, zero point nine, because "
                    "the arrow itself does not move.",
                    cite="M&C §2.4, p. 26") as t:
            self.play(tb2.animate(rate_func=smooth).set_value(2), run_time=3.5)
            self.play(Indicate(colN2, color=WHITE, scale_factor=1.12), run_time=1.5)
            self.play(Indicate(rv2.arrow, color=VEC, scale_factor=1.08), run_time=1.2)
            eqk = self.eq_rB()
            with self.key_after(t, "One arrow has many sets of numbers, and A B N turns the N numbers into the B numbers.",
                                cite="M&C §2.8, p. 40, Eq. (2.99)") as t2:
                self.seq(t2, [(Write(eqk), 2.0), (Circumscribe(eqk, color=VEC, stroke_width=5, buff=0.2), 1.8)])

    # ==================================================================
    # 2 · What the rows mean
    # ==================================================================
    def ch2_picture(self, box=(CX0, -0.9, CY0, CY1)):
        v = View(60, 40)
        pts = [1.0 * np.eye(3)[i] for i in range(3)] + [A30[i] for i in range(3)] + [np.zeros(3)]
        v.fit(pts, box, pad=0.75)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3{=}\mathbf b_3"], [GREYN] * 3)
        B = frame3(v, lambda: A30, [r"\mathbf b_1", r"\mathbf b_2", None], [C1, C2, C3])
        return v, N, B

    def ch_rows(self):
        h = self.heading("2 · What the rows mean")
        v, N, B = self.ch2_picture()
        rx = (-0.6 + CX1) / 2
        Am = matrix_tex(A30, font_size=MT)
        lab = MathTex(r"A_{BN}=", font_size=MT)
        mat = VGroup(lab, Am).arrange(RIGHT, buff=0.2).move_to([rx, 1.0, 0])
        E = entries(Am, A30)
        with self.S("Someone hands you this matrix. Where does b one point?") as t:
            self.swap([FadeIn(h), FadeIn(mat)], rt=1.0)
            self.seq(t, [([FadeIn(N), FadeIn(B)], 1.3), (Indicate(B[0].arrow, color=C1, scale_factor=1.1), 1.0)])

        arc = arc3(v, [1, 0, 0], A30[0], 0.75, VEC)
        mid = v.p(0.75 * slerp([1, 0, 0], A30[0], 0.5))
        ang = MathTex(r"30^\circ", font_size=MS, color=VEC)
        ang.move_to(mid + 0.6 * unit(mid - v.p([0, 0, 0])))
        f11 = MathTex(r"A_{11} = \mathbf b_1\cdot\mathbf n_1 = \cos 30^\circ", font_size=MS, color=VEC)
        f11.move_to([rx, -0.9, 0])
        txt = ("Start with one entry. Row one, column one, is the dot product of b one with n one. Both have "
               "length one, so the entry is the cosine of the angle between them. That is why it is called a "
               "direction cosine matrix.")
        with self.S(txt, cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            T = self.sent_times(t, txt)
            self.play(E[0][0].animate.set_color(VEC), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(E[0][0], color=VEC, scale_factor=1.3), FadeIn(f11[0][:3]), run_time=1.5)
            self.play(FadeIn(f11[0][3:8]), Indicate(VGroup(B[0].lab, N[0].lab), color=WHITE, scale_factor=1.2),
                      run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(arc), FadeIn(ang), run_time=1.5)
            self.play(FadeIn(f11[0][8:]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Circumscribe(Am, color=VEC, stroke_width=5, buff=0.15), run_time=1.8)

        dash = VGroup(*[DashedLine(v.p(A30[0]), v.p(p_), color=C1, stroke_width=4, dash_length=0.1)
                        for p_ in ([A30[0][0], 0, 0], [0, A30[0][1], 0])])
        cap = MathTex(r"\text{row 1} = \mathbf b_1 \text{ in } N", font_size=MT, color=C1).move_to([rx, -0.9, 0])
        txt = ("Now read the whole first row. It holds the cosines of b one with n one, n two and n three. "
               "So row one is the body axis b one, written in N components.")
        with self.S(txt, cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            T = self.sent_times(t, txt)
            self.swap([VGroup(*E[0]).animate.set_color(C1)], keep=[h, mat, N, B], rt=1.0)
            self.play(Create(dash), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(cap), run_time=1.2)

        cosrow = MathTex("(", r"\cos 30^\circ", r",\ ", r"\cos 60^\circ", r",\ ", r"\cos 90^\circ", ")",
                         font_size=MT, color=VEC).move_to([rx, -2.2, 0])
        cosrow = [VGroup(cosrow[0], cosrow[1]), VGroup(cosrow[2], cosrow[3]), VGroup(cosrow[4], cosrow[5], cosrow[6])]
        txt = ("Check it on the picture. b one is thirty degrees from n one, so the cosine is zero point eight "
               "seven. It is sixty degrees from n two, so the cosine is zero point five. It is ninety degrees "
               "from n three, so the cosine is zero.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            for k in range(3):
                self.at(t, T[k + 1][0])
                self.play(FadeIn(cosrow[k]), Indicate(N[k].lab, color=WHITE, scale_factor=1.25),
                          Indicate(E[0][k], color=C1, scale_factor=1.3), run_time=1.5)

        colbox = SurroundingRectangle(VGroup(*[E[i][0] for i in range(3)]), color=VEC, buff=0.12, stroke_width=5)
        with self.S("Here is a question for you. The rows are the body axes in N. What do the columns hold?",
                    tone="question") as t:
            self.swap([VGroup(*E[0]).animate.set_color(WHITE)], keep=[h, mat, N, B], rt=1.0)
            self.play(Create(colbox), run_time=1.2)
        self.wait(PAUSE)

        cap2 = MathTex(r"\text{column 1} = \mathbf n_1 \text{ in } B", font_size=MT).move_to([rx, -0.9, 0])
        with self.S("The columns are the reference axes, written in B components. Column one is n one, as seen "
                    "from the body.",
                    cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            self.swap([VGroup(*[E[i][0] for i in range(3)]).animate.set_color(VEC)], keep=[h, mat, N, B], rt=1.0)
            self.seq(t, [(FadeIn(cap2), 1.2), (Indicate(N[0], color=WHITE, scale_factor=1.15), 1.5)])

        with self.S("Time for a quick check. Where in the matrix do you read b two?", tone="question") as t:
            self.swap([VGroup(*[E[i][0] for i in range(3)]).animate.set_color(WHITE)], keep=[h, mat, N, B], rt=1.0)
            self.seq(t, [(Indicate(B[1].arrow, color=C2, scale_factor=1.1), 1.2)])
        self.wait(QPAUSE)

        cap3 = MathTex(r"\text{row 2} = \mathbf b_2 \text{ in } N", font_size=MT, color=C2).move_to([rx, -0.9, 0])
        with self.S("Row two. It reads minus zero point five, zero point eight seven, and zero. That is b two, "
                    "written in N.",
                    cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            T = self.sent_times(t, "Row two. It reads minus zero point five, zero point eight seven, and zero. "
                                   "That is b two, written in N.")
            self.play(VGroup(*E[1]).animate.set_color(C2), run_time=1.2)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[Indicate(E[1][k], color=C2, scale_factor=1.3) for k in range(3)], lag_ratio=0.5),
                      run_time=2.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cap3), Indicate(B[1], color=C2, scale_factor=1.0), run_time=1.5)
            with self.key_after(t, "The rows of A B N are the body axes in N, and the columns are the reference axes in B.",
                                cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t2:
                self.seq(t2, [(Circumscribe(Am, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 3 · Two tests for a real attitude matrix
    # ==================================================================
    def ch3_picture(self, flip=None):
        v = View(60, 40)
        pts = [np.eye(3)[i] for i in range(3)] + [A30[i] for i in range(3)] + [-A30[2], np.zeros(3)]
        v.fit(pts, LBOX, pad=0.7)
        f = (lambda: flip.get_value()) if flip is not None else (lambda: 1.0)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3, sw=5)
        for vec in N:
            vec.lab.set_opacity(0)
        b3 = Vec3(v, lambda: f() * A30[2], C3, r"\mathbf b_3", loff=(0.55, -0.05, 0))
        B = VGroup(Vec3(v, lambda: A30[0], C1, r"\mathbf b_1"), Vec3(v, lambda: A30[1], C2, r"\mathbf b_2"), b3)
        return v, N, B

    def ch_tests(self):
        h = self.heading("3 · Two tests for a real attitude matrix")
        v, N, B = self.ch3_picture()
        Am = matrix_tex(A30, font_size=MT)
        lab = MathTex(r"A_{BN}", font_size=MT)
        mat = VGroup(lab, Am).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([RX, 0.2, 0])
        E = entries(Am, A30)
        bad = SurroundingRectangle(E[0][1], color=RED, buff=0.1, stroke_width=5)
        q = Text("?", font_size=48, color=RED).next_to(bad, UP, buff=0.15)
        with self.S("A practical worry. A number got corrupted on its way to you. Is it still a real attitude "
                    "matrix? How do you check?") as t:
            self.swap([FadeIn(h), FadeIn(N), FadeIn(B), FadeIn(mat)], rt=1.2)
            self.seq(t, [([Create(bad), E[0][1].animate.set_color(RED)], 1.2), (Wiggle(E[0][1]), 1.2),
                         (FadeIn(q), 0.8)])

        # round trip diagram (left) and the equations (right)
        cN, cB = np.array([-4.9, -0.3, 0]), np.array([-1.7, -0.3, 0])
        nodes = VGroup(*[VGroup(Circle(0.55, color=c, stroke_width=5), MathTex(s, font_size=56, color=c).move_to(p))
                         for s, c, p in (("N", GREYN, cN), ("B", C3, cB))])
        for nd, p in zip(nodes, (cN, cB)):
            nd[0].move_to(p)
        top = CurvedArrow(cN + 0.6 * UP + 0.1 * RIGHT, cB + 0.6 * UP + 0.1 * LEFT, angle=-1.2, color=WHITE,
                          stroke_width=5, tip_length=0.25)
        bot = CurvedArrow(cB + 0.6 * DOWN + 0.1 * LEFT, cN + 0.6 * DOWN + 0.1 * RIGHT, angle=-1.2, color=VEC,
                          stroke_width=5, tip_length=0.25)
        ltop = MathTex(r"A_{BN}", font_size=MT).next_to(top, UP, buff=0.15)
        lbot = MathTex(r"A_{NB}", font_size=MT, color=VEC).next_to(bot, DOWN, buff=0.15)
        dot = Dot(cN + 0.6 * UP, radius=0.12, color=VEC)
        e1 = MathTex(r"A_{NB}\,A_{BN} = I", font_size=56).move_to([RX, 1.7, 0])
        e2 = MathTex(r"A_{BN}^T A_{BN} = I", font_size=56).move_to([RX, 0.35, 0])
        e3 = MathTex(r"A_{BN}^{-1} = A_{BN}^T", font_size=56, color=VEC).move_to([RX, -1.0, 0])
        txt = ("Test one is a round trip. Go from N to B, then back from B to N. You must land where you "
               "started. So the transpose times the matrix is the identity, and the inverse is simply the "
               "transpose.")
        with self.S(txt, cite="M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nodes)], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(top), FadeIn(ltop), run_time=1.3)
            self.play(Create(bot), FadeIn(lbot), run_time=1.3)
            self.at(t, T[2][0])
            self.add(dot)
            self.play(MoveAlongPath(dot, top), run_time=1.0)
            self.play(MoveAlongPath(dot, bot), run_time=1.0)
            self.play(Write(e1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Write(e2), run_time=1.4)
            self.play(FadeIn(e3), run_time=1.0)

        v2, N2, B2 = self.ch3_picture()
        marks = VGroup(right_angle3(v2, A30[0], A30[1]), right_angle3(v2, A30[0], A30[2]),
                       right_angle3(v2, A30[1], A30[2]))
        rows = VGroup(Text("rows: length one", font_size=TX), Text("rows: perpendicular", font_size=TX)
                      ).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([RX, -0.6, 0])
        with self.S("In plain words, the rows are unit vectors, and they are perpendicular to each other. The "
                    "rows are the body axes.",
                    cite="M&C §2.4, p. 27", tone="plain") as t:
            self.swap([FadeIn(N2), FadeIn(B2), e2.animate.move_to([RX, 1.6, 0])], keep=[h, e2], rt=1.2)
            self.seq(t, [(FadeIn(rows[0]), 1.0), (Indicate(B2, color=WHITE, scale_factor=1.0), 1.2),
                         ([FadeIn(rows[1]), Create(marks)], 1.4)])

        Am2 = matrix_tex(A30, font_size=MT)
        lab2 = MathTex(r"A_{BN}", font_size=MT)
        mat2 = VGroup(lab2, Am2).arrange(DOWN, buff=0.3).move_to([LX, 0.0, 0])
        E2 = entries(Am2, A30)
        VGroup(*E2[0]).set_color(C1)
        VGroup(*E2[1]).set_color(C2)
        l1 = MathTex(r"\mathbf b_1\cdot\mathbf b_1", font_size=MT, color=C1)
        w1 = MathTex(rf"= {DOT11[0]:.2f} + {DOT11[1]:.2f} = {DOT11.sum():.0f}", font_size=MT)
        l2 = MathTex(r"\mathbf b_1\cdot\mathbf b_2", font_size=MT, color=C2)
        w2 = MathTex(rf"= {DOT12[0]:.2f} + {DOT12[1]:.2f} = {abs(DOT12.sum()):.0f}", font_size=MT)
        calc = VGroup(VGroup(l1, w1).arrange(DOWN, buff=0.25, aligned_edge=LEFT),
                      VGroup(l2, w2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)).arrange(DOWN, buff=0.7,
                                                                                          aligned_edge=LEFT)
        calc.move_to([RX, 0.0, 0])
        txt2 = ("Check our matrix. Row one dotted with itself gives zero point seven five plus zero point two "
                "five. That is one. Row one dotted with row two gives minus zero point four three plus zero point "
                "four three. That is zero.")
        with self.S(txt2) as t:
            T = self.sent_times(t, txt2)
            self.swap([FadeIn(mat2)], keep=[h], rt=1.2)
            self.play(FadeIn(l1), run_time=0.8)
            self.play(Write(w1[0][:-2]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(w1[0][-2:]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(l2), run_time=0.8)
            self.play(Write(w2[0][:-2]), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(w2[0][-2:]), run_time=0.8)

        d1 = MathTex(r"\det A = \pm 1", font_size=56).move_to([RX, 1.2, 0])
        d1c = Text("for every orthogonal matrix", font_size=TS, color=GREY_B).next_to(d1, DOWN, buff=0.25)
        d2 = MathTex(r"\text{attitude: } \det A = +1", font_size=MT, color=GREEN).move_to([RX, -0.9, 0])
        with self.S("Test two is the determinant. For an orthogonal matrix it is plus one or minus one, and a "
                    "real attitude has plus one.",
                    cite="M&C §2.4, p. 28; §2.8, p. 40") as t:
            self.swap([Write(d1)], keep=[h, mat2], rt=1.5)
            self.seq(t, [(FadeIn(d1c), 1.0), (FadeIn(d2), 1.5)])

        flip = ValueTracker(1)
        v3, N3, B3 = self.ch3_picture(flip)
        B3[2].lab.set_opacity(0)
        with self.S("Time for a quick check. I flip the blue axis upside down. Is this still an attitude matrix?",
                    tone="question") as t:
            self.swap([FadeIn(N3), FadeIn(B3)], keep=[h, d1, d1c, d2], rt=1.2)
            self.seq(t, [(flip.animate(rate_func=smooth).set_value(-1), 2.5), (B3[2].lab.animate.set_opacity(1), 0.8)])
        self.wait(QPAUSE)

        a1 = MathTex(r"A^TA = I \ \checkmark", font_size=MT, color=GREEN).move_to([RX, 1.4, 0])
        a2 = MathTex(r"\det = -1", font_size=56, color=RED).move_to([RX, 0.1, 0])
        a3 = Text("left-handed: not an attitude", font_size=TX, color=RED).move_to([RX, -1.1, 0])
        with self.S("No. The rows still pass test one, but the determinant is now minus one. The frame has "
                    "turned inside out, from right handed to left handed. Attitude matrices never do that.",
                    cite="M&C §2.4, p. 28; §2.5, p. 31; §2.8, p. 40") as t:
            T = self.sent_times(t, "No. The rows still pass test one, but the determinant is now minus one. The frame "
                                   "has turned inside out, from right handed to left handed. Attitude matrices never "
                                   "do that.")
            self.swap([FadeIn(a1)], keep=[h, N3, B3], rt=1.0)
            self.play(FadeIn(a2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(a3), Indicate(B3[2], color=RED, scale_factor=1.0), run_time=1.5)
            k1 = MathTex(r"A^TA = I", font_size=56, color=GREEN).move_to([RX, 1.0, 0])
            k2 = MathTex(r"\det A = +1", font_size=56, color=GREEN).move_to([RX, -0.5, 0])
            with self.key_after(t, "A real attitude matrix has its transpose as its inverse, and a determinant of plus one.",
                                cite="M&C §2.4, pp. 27–28; §2.8, p. 40") as t2:
                self.swap([FadeIn(k1), FadeIn(k2), flip.animate(rate_func=smooth).set_value(1)],
                          keep=[h, N3, B3, flip], rt=1.5)
                self.seq(t2, [(Circumscribe(VGroup(k1, k2), color=VEC, stroke_width=5, buff=0.25), 2.0)])

    # ==================================================================
    # 4 · Order matters
    # ==================================================================
    def drone(self, view, getR, sw=SW):
        def body():
            R = np.asarray(getR())
            c = [0.32 * (s1 * R[0] + s2 * R[1]) for s1, s2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            return Polygon(*[view.p(p) for p in c], stroke_width=0, fill_color=GREY_C, fill_opacity=0.55)
        return always_redraw(body)

    def ch_order(self):
        h = self.heading("4 · Order matters")
        t1, t2, t3, t4 = [ValueTracker(0) for _ in range(4)]
        RL = lambda: R3(t2.get_value() * PI / 2) @ R1(t1.get_value() * PI / 2)
        RR = lambda: R1(t4.get_value() * PI / 2) @ R3(t3.get_value() * PI / 2)
        LN = 1.35
        samples = [np.zeros(3)] + [LN * np.eye(3)[i] for i in range(3)]
        for s in np.linspace(0, 1, 6):
            for M in (R1(s * PI / 2), R3(s * PI / 2) @ R1(PI / 2), R3(s * PI / 2), R1(s * PI / 2) @ R3(PI / 2)):
                samples += [M[i] for i in range(3)]
        vl, vr = View(40, 20), View(40, 20)
        vl.fit(samples, (CX0, -0.3, -1.35, CY1), pad=0.4)
        vr.fit(samples, (0.3, CX1, -1.35, CY1), pad=0.4)
        nl = [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"]
        NL = frame3(vl, lambda: np.eye(3), nl, [GREY_C] * 3, length=LN, sw=5)
        NR = frame3(vr, lambda: np.eye(3), nl, [GREY_C] * 3, length=LN, sw=5)
        BL = frame3(vl, RL, [None] * 3, [C1, C2, C3])
        BR = frame3(vr, RR, [None] * 3, [C1, C2, C3])
        DL, DR_ = self.drone(vl, RL), self.drone(vr, RR)
        tl = Text("axis 1, then axis 3", font_size=TX).move_to([(CX0 - 0.3) / 2, -2.3, 0])
        tr = Text("axis 3, then axis 1", font_size=TX).move_to([(0.3 + CX1) / 2, -2.3, 0])
        with self.S("Your drone turns ninety degrees about its axis one, then ninety degrees about its new axis "
                    "three. A second drone does the same two turns in the opposite order.") as t:
            T = self.sent_times(t, "Your drone turns ninety degrees about its axis one, then ninety degrees about its "
                                   "new axis three. A second drone does the same two turns in the opposite order.")
            self.swap([FadeIn(h), FadeIn(NL), FadeIn(DL), FadeIn(BL), FadeIn(tl)], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(NR), FadeIn(DR_), FadeIn(BR), FadeIn(tr), run_time=1.5)

        qm = Text("?", font_size=72, color=VEC).move_to([0, 0.2, 0])
        with self.S("Do they end up facing the same way?", tone="question") as t:
            self.play(FadeIn(qm, scale=1.5), run_time=min(1.0, t.remaining))
        self.wait(PAUSE)

        txt = ("Let's watch, one turn at a time. The left drone turns about axis one, and then about axis three. "
               "The right drone turns about axis three, and then about axis one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[h, NL, NR, BL, BR, DL, DR_, tl, tr], rt=0.6)
            self.at(t, T[1][0])
            self.play(Indicate(BL[0].arrow, color=C1, scale_factor=1.1), run_time=0.6)
            self.play(t1.animate(rate_func=smooth).set_value(1), run_time=1.6)
            self.play(Indicate(BL[2].arrow, color=C3, scale_factor=1.1), run_time=0.6)
            self.play(t2.animate(rate_func=smooth).set_value(1), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Indicate(BR[2].arrow, color=C3, scale_factor=1.1), run_time=0.6)
            self.play(t3.animate(rate_func=smooth).set_value(1), run_time=1.6)
            self.play(Indicate(BR[0].arrow, color=C1, scale_factor=1.1), run_time=0.6)
            self.play(t4.animate(rate_func=smooth).set_value(1), run_time=1.6)

        ml = matrix_tex(np.round(A_LEFT) + 0.0, decimals=0, font_size=MS).move_to([(CX0 - 0.3) / 2, -2.22, 0])
        mr = matrix_tex(np.round(A_RIGHT) + 0.0, decimals=0, font_size=MS).move_to([(0.3 + CX1) / 2, -2.22, 0])
        ne = MathTex(r"\neq", font_size=72, color=RED).move_to([0, -2.22, 0])
        txt = ("They end up different. Look at the red axis. On the left, it now points along n three. On the "
               "right, it points along n two. The two matrices are different too.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[h, NL, NR, BL, BR, DL, DR_], rt=0.8)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(BL[0].arrow, BR[0].arrow), color=C1, scale_factor=1.1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(NL[2].lab, color=WHITE, scale_factor=1.4), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(NR[1].lab, color=WHITE, scale_factor=1.4), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(ml), FadeIn(mr), FadeIn(ne), run_time=1.5)

        # chain F -> G -> H (-> K in the quick check); 4 slots, the first three centred
        names = ["F", "G", "H", "K"]
        pitch = 3.4
        xs = [-1.5 * pitch + k * pitch for k in range(4)]
        fy = 0.55
        frames = []
        for x, nm, a in zip(xs, names, [0, 35, 70, 105]):
            vv = View(40, 20)
            R = A_ax(unit([0.2, 0.3, 1]), a * DEGREES)
            vv.fit([np.zeros(3)] + [R[i] for i in range(3)], (x - 1.0, x + 1.0, fy - 0.9, fy + 0.9), pad=0.05)
            fr = frame3(vv, lambda R=R: R, [None] * 3, [C1, C2, C3], sw=6, live=False)
            fr.add(Text(nm, font_size=44).move_to([x, -0.75, 0]))
            frames.append(fr)
        arrows, alabs = [], []
        for k in range(3):
            ar = CurvedArrow(np.array([xs[k] + 0.75, 1.65, 0]), np.array([xs[k + 1] - 0.75, 1.65, 0]), angle=-0.6,
                             color=VEC, stroke_width=5, tip_length=0.22)
            arrows.append(ar)
            alabs.append(MathTex(rf"A_{{{names[k + 1]}{names[k]}}}", font_size=MS, color=VEC).next_to(ar, UP, buff=0.1))
        chain3 = VGroup(*frames[:3], arrows[0], alabs[0], arrows[1], alabs[1])
        chain3.shift(0.5 * pitch * RIGHT)
        eq = MathTex(r"A_{HF}=A_{HG}\,A_{GF}", font_size=64).move_to([0, -2.3, 0])
        # glyphs: A H F = A H G A G F  -> the two G's are 6 and 8
        gG = VGroup(eq[0][6], eq[0][8])
        txt = ("How do you write a chain of turns? Go from frame F to G, then from G to H. The combined "
               "matrix is A H G times A G F. The two G's in the middle sit next to each other, and cancel.")
        with self.S(txt, cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(VGroup(*frames[:3]))], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(arrows[0]), FadeIn(alabs[0]), run_time=1.2)
            self.play(Create(arrows[1]), FadeIn(alabs[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(eq), run_time=2.0)
            self.at(t, T[3][0])
            self.play(gG.animate.set_color(RED), run_time=1.0)
            self.play(Indicate(gG, color=RED, scale_factor=1.3), run_time=1.2)

        with self.S("In plain words, the newest rotation stands on the left.",
                    cite="M&C §2.4, p. 27, Eq. (2.47)", tone="plain") as t:
            self.seq(t, [([Indicate(eq[0][4:7], color=VEC, scale_factor=1.25), Indicate(alabs[1], color=VEC,
                                                                                         scale_factor=1.25)], 1.8)])

        with self.S("Time for a quick check. A fourth frame, K, comes after H. Where does A K H go in the chain?",
                    tone="question") as t:
            self.swap([chain3.animate.shift(0.5 * pitch * LEFT), gG.animate.set_color(WHITE)], keep=[h, chain3, eq], rt=1.2)
            self.seq(t, [([FadeIn(frames[3]), Create(arrows[2]), FadeIn(alabs[2])], 1.5)])
        self.wait(QPAUSE)

        eq2 = MathTex(r"A_{KF}=A_{KH}\,A_{HG}\,A_{GF}", font_size=64).move_to([0, -2.3, 0])
        VGroup(*eq2[0][4:7]).set_color(VEC)
        with self.S("It goes on the far left. A K F equals A K H times A H G times A G F.",
                    cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            self.seq(t, [(TransformMatchingShapes(eq, eq2), 2.0),
                         ([Indicate(eq2[0][4:7], color=VEC, scale_factor=1.3), Indicate(alabs[2], color=VEC,
                                                                                         scale_factor=1.3)], 1.5)])
            with self.key_after(t, "Chains read right to left, so the newest rotation always stands on the left.",
                                cite="M&C §2.4, p. 27, Eq. (2.47)") as t2:
                self.seq(t2, [(Circumscribe(eq2, color=VEC, stroke_width=5, buff=0.25), 2.0)])

    # ==================================================================
    # 5 · Build a rotation from shadows (2-D, axis 3 out of the screen)
    # ==================================================================
    def flat_axes(self, o, L):
        n1 = arrow2(o, o + L * RIGHT, GREYN, 6)
        n2 = arrow2(o, o + L * UP, GREYN, 6)
        ln1 = MathTex(r"\mathbf n_1", font_size=MT, color=GREYN).next_to(n1.get_end(), RIGHT, buff=0.15)
        ln2 = MathTex(r"\mathbf n_2", font_size=MT, color=GREYN).next_to(n2.get_end(), RIGHT, buff=0.2)
        n3 = VGroup(Circle(0.17, color=WHITE, stroke_width=4).move_to(o), Dot(o, radius=0.06))
        return VGroup(n1, n2, ln1, ln2, n3)

    def ch_shadows(self):
        h = self.heading("5 · Build a rotation from shadows")
        o = np.array([-4.2, -2.35, 0])
        L = 3.2
        A_ = 30 * DEGREES
        a = ValueTracker(0.001)
        axes = self.flat_axes(o, L)
        n3t = VGroup(MathTex(r"\mathbf n_3", font_size=MS, color=WHITE),
                     Text("out of the screen", font_size=TS, color=GREY_B)).arrange(RIGHT, buff=0.2)
        n3t.next_to(axes[4], RIGHT, buff=0.3).shift(0.45 * DOWN)

        def bdir(k):
            ang = a.get_value() + (0 if k == 1 else PI / 2)
            return np.array([np.cos(ang), np.sin(ang), 0])

        b1 = always_redraw(lambda: arrow2(o, o + L * bdir(1), C1, 8, 0.3))
        b2 = always_redraw(lambda: arrow2(o, o + L * bdir(2), C2, 8, 0.3))

        def blab(k):
            lab = MathTex(r"\mathbf b_%d" % k, font_size=MT, color=C1 if k == 1 else C2)
            lab.add_updater(lambda m: place_label(m, o + L * bdir(k), bdir(k)))
            place_label(lab, o + L * bdir(k), bdir(k))
            return lab
        lb1, lb2 = blab(1), blab(2)
        arc = always_redraw(lambda: Arc(0.75, 0, a.get_value(), arc_center=o, color=VEC, stroke_width=5))
        la = MathTex("a", font_size=MT, color=VEC).move_to(o + 1.05 * np.array([np.cos(A_ / 2), np.sin(A_ / 2), 0]))
        txt = ("You never need to memorize a rotation matrix. Turn frame N by an angle a "
               "about its third axis, in the positive sense. Axis three points out of the screen, and does "
               "not change.")
        with self.S(txt, cite="M&C §2.9.1, p. 42") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(axes)], rt=1.0)
            self.at(t, T[1][0])
            self.add(b1, b2, lb1, lb2, arc)
            self.play(a.animate(rate_func=smooth).set_value(A_), run_time=3.0)
            self.play(FadeIn(la), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(n3t), Indicate(axes[4], color=WHITE, scale_factor=1.5), run_time=1.5)

        c, s = np.cos(A_), np.sin(A_)
        tip1 = o + L * np.array([c, s, 0])
        p1 = VGroup(DashedLine(tip1, o + L * c * RIGHT, color=C1, stroke_width=4),
                    DashedLine(tip1, o + L * s * UP, color=C1, stroke_width=4))
        sx1 = Line(o, o + L * c * RIGHT, color=C1, stroke_width=12).set_opacity(0.9)
        sy1 = Line(o, o + L * s * UP, color=C1, stroke_width=12).set_opacity(0.9)
        t1x = MathTex(r"\cos a", font_size=MS, color=C1).next_to(sx1, DOWN, buff=0.2).align_to(sx1, RIGHT)
        t1y = MathTex(r"\sin a", font_size=MS, color=C1).move_to(o + np.array([0.75, L * s - 0.55, 0]))
        row1 = MathTex(r"\cos a", r"\quad", r"\sin a", r"\quad", "0", font_size=MT, color=C1)
        row1.move_to([RX, 1.6, 0])
        txt = ("Row one is b one, written in N. So drop b one's shadows. On the first axis of N, the shadow is cosine a. "
               "On the second, it is sine a. Row one reads cosine a, sine a, zero.")
        with self.S(txt, cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeOut(n3t)], keep=[h, axes, b1, b2, lb1, lb2, arc, la, n3t], rt=0.8)
            self.at(t, T[1][0])
            self.play(Create(p1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(sx1), FadeIn(t1x), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(sy1), FadeIn(t1y), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(row1, shift=0.2 * RIGHT), run_time=1.2)

        tip2 = o + L * np.array([-s, c, 0])
        ext = DashedLine(o, o + (L * s + 0.4) * LEFT, color=GREY_D, stroke_width=4)
        p2 = VGroup(DashedLine(tip2, o + L * (-s) * RIGHT, color=C2, stroke_width=4),
                    DashedLine(tip2, o + L * c * UP, color=C2, stroke_width=4))
        sx2 = Line(o, o + L * (-s) * RIGHT, color=C2, stroke_width=12).set_opacity(0.9)
        sy2 = Line(o, o + L * c * UP, color=C2, stroke_width=12).set_opacity(0.9)
        t2x = MathTex(r"-\sin a", font_size=MS, color=C2).next_to(sx2, DOWN, buff=0.2)
        t2y = MathTex(r"\cos a", font_size=MS, color=C2).move_to(o + np.array([0.75, L * c - 0.45, 0]))
        row2 = MathTex(r"-\sin a", r"\quad", r"\cos a", r"\quad", "0", font_size=MT, color=C2)
        M = MathTex(r"R_3(a)=", r"\left[\,\begin{array}{rrr}", r"\cos a & \sin a & 0", r"\\",
                    r"-\sin a & \cos a & 0", r"\\", r"0 & 0 & 1", r"\end{array}\,\right]", font_size=MS)
        M.move_to([RX, 0.2, 0])
        M[2].set_color(C1)
        M[4].set_color(C2)
        row1.generate_target()
        row1.target.move_to(M[2]).scale(M[2].width / row1.width)
        row2.move_to([RX, 0.5, 0])
        txt = ("Now b two. It leans back over n one, so its first shadow is minus sine a. Its second "
               "shadow is cosine a. That is row two. Row three is simply zero, zero, one.")
        with self.S(txt, cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ext)], keep=[h, axes, b1, b2, lb1, lb2, arc, la, row1], rt=1.0)
            self.play(Create(p2), run_time=1.2)
            self.play(Create(sx2), FadeIn(t2x), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(sy2), FadeIn(t2y), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(row2, shift=0.2 * RIGHT), run_time=1.0)
            self.at(t, T[3][0])
            self.play(ReplacementTransform(row1, M[2]), ReplacementTransform(row2, M[4]),
                      FadeIn(VGroup(M[0], M[1], M[3], M[5], M[6], M[7])), run_time=1.8)

        rows3 = [[["1", "0", "0"], ["0", "c", "s"], ["0", "-s", "c"]],
                 [["c", "0", "-s"], ["0", "1", "0"], ["s", "0", "c"]],
                 [["c", "s", "0"], ["-s", "c", "0"], ["0", "0", "1"]]]
        Mm = VGroup()
        for i, mm in enumerate(rows3):
            mat = symmat(mm, MS)
            lab = MathTex(f"R_{i + 1}=", font_size=MS)
            Mm.add(VGroup(lab, mat).arrange(RIGHT, buff=0.15))
        Mm.arrange(RIGHT, buff=0.45).move_to([0, 0.6, 0])
        EM = [sym_entries(Mm[i][1], rows3[i]) for i in range(3)]
        hidden = [EM[1][0][2], EM[1][2][0]]
        for g_ in hidden:
            g_.set_opacity(0)
        qs = VGroup(*[MathTex("?", font_size=MS, color=VEC).move_to(g_) for g_ in hidden])
        for qq in qs:
            qq.audit_ok = True
        note = MathTex(r"c=\cos a,\quad s=\sin a", font_size=MS, color=GREY_B).move_to([0, -1.6, 0])
        bx1 = SurroundingRectangle(EM[0][1][2], color=VEC, buff=0.08, stroke_width=5)
        bx3 = SurroundingRectangle(EM[2][0][1], color=VEC, buff=0.08, stroke_width=5)
        with self.S("The book writes all three elementary rotations. For axes one and three, the plus sine sits "
                    "above the diagonal.",
                    cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t:
            self.swap([FadeIn(Mm), FadeIn(qs), FadeIn(note)], keep=[h], rt=1.2)
            self.seq(t, [(Create(bx1), 1.2), (Create(bx3), 1.2)])

        with self.S("Before I fill in axis two, here is a question. Where do you expect its plus sine?",
                    tone="question") as t:
            self.seq(t, [(Indicate(qs, color=VEC, scale_factor=1.3), 1.5)])
        self.wait(PAUSE)

        bx2 = SurroundingRectangle(EM[1][2][0], color=VEC, buff=0.08, stroke_width=5)
        cyc = MathTex(r"+s \text{ at } (1,2),\ (2,3),\ (3,1)", font_size=MS, color=VEC).move_to([0, -1.6, 0])
        cyct = Text("a cycle", font_size=TX, color=VEC).next_to(cyc, DOWN, buff=0.3)
        with self.S("It sits below the diagonal, in row three. That is different from axes one and three. The "
                    "positions follow a cycle. One two, two three, three one.",
                    cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t:
            T = self.sent_times(t, "It sits below the diagonal, in row three. That is different from axes one and "
                                   "three. The positions follow a cycle. One two, two three, three one.")
            self.play(FadeOut(qs), *[g_.animate.set_opacity(1) for g_ in hidden], run_time=1.2)
            self.play(Create(bx2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeOut(note), FadeIn(cyc), FadeIn(cyct), run_time=1.2)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[Indicate(b, color=VEC, scale_factor=1.3) for b in (bx3, bx1, bx2)], lag_ratio=0.6),
                      run_time=2.0)

        # quick check: R3(90 deg), row one
        o2 = np.array([-4.6, -2.45, 0])
        L2 = 3.2
        q = ValueTracker(0.0)
        axes2 = self.flat_axes(o2, L2)
        axes2[3].next_to(axes2[1].get_end(), LEFT, buff=0.2)
        qd = lambda: np.array([np.cos(q.get_value()), np.sin(q.get_value()), 0])
        L3 = 2.5
        qb1 = always_redraw(lambda: arrow2(o2, o2 + L3 * qd(), C1, 9, 0.3))
        qlb = MathTex(r"\mathbf b_1", font_size=MT, color=C1)
        qlb.add_updater(lambda m: m.move_to(o2 + 1.6 * qd() + 0.45 * np.array([qd()[1], -qd()[0], 0])))
        qlb.move_to(o2 + 1.6 * qd() + 0.45 * np.array([qd()[1], -qd()[0], 0]))
        qtxt = MathTex(r"R_3(90^\circ):\ \ \text{row 1} = \;?", font_size=56).move_to([RX, 1.0, 0])
        with self.S("Time for a quick check. Turn N by ninety degrees about axis three. What is row one of the new matrix?",
                    tone="question") as t:
            self.swap([FadeIn(axes2), FadeIn(qb1), FadeIn(qlb)], keep=[h], rt=1.2)
            self.seq(t, [(FadeIn(qtxt), 1.0)])
        self.wait(QPAUSE)

        sx = always_redraw(lambda: Line(o2, o2 + L3 * max(qd()[0], 0.01) * RIGHT, color=C1, stroke_width=12).set_opacity(0.9))
        sy = always_redraw(lambda: Line(o2, o2 + L3 * max(qd()[1], 0.01) * UP, color=C1, stroke_width=12).set_opacity(0.9))
        row = np.round(R3(PI / 2)[0]) + 0.0
        ans = VGroup(MathTex(r"\text{row 1} =", font_size=56), matrix_tex([row], decimals=0, font_size=56)
                     ).arrange(RIGHT, buff=0.25).move_to([RX, -0.5, 0])
        with self.S("Row one is zero, one, zero. b one now lies along n two. Its shadow on the first axis of N is zero, and its "
                    "shadow on the second is one.",
                    cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.add(sx, sy)
            self.seq(t, [(FadeIn(ans), 1.2), (q.animate(rate_func=smooth).set_value(PI / 2), 3.0),
                         (Indicate(VGroup(sy), color=C1, scale_factor=1.0), 1.2)])
            with self.key_after(t, "Build any rotation from shadows, because row i is b i, projected onto each axis of N.",
                                cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t2:
                self.seq(t2, [(Circumscribe(ans, color=VEC, stroke_width=5, buff=0.25), 2.0)])

    # ==================================================================
    # 6 · One axis, one angle
    # ==================================================================
    def ch_euler(self):
        h = self.heading("6 · One axis, one angle")
        v = View(35, 22)
        tb = ValueTracker(0)
        getR = lambda: A_ax(E_TWO, tb.get_value() * TH_TWO)
        pts = [np.zeros(3), 1.4 * E_TWO] + [np.eye(3)[i] for i in range(3)] + \
              [A_ax(E_TWO, s * TH_TWO)[i] for s in np.linspace(0, 1, 9) for i in range(3)]
        v.fit(pts, LBOX, pad=0.5)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, sw=5)
        ghost = frame3(v, lambda: A_TWO, [None] * 3, [C1, C2, C3], sw=12, opacity=0.3)
        gtxt = VGroup(Text("faint frame:", font_size=TS, color=GREY_B),
                      Text("after the two turns", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT)
        gtxt.move_to([RX, 1.9, 0])
        with self.S("Back to the drone from idea four. It needed two turns to reach its attitude.") as t:
            self.swap([FadeIn(h), FadeIn(N)], rt=1.0)
            self.seq(t, [([FadeIn(ghost), FadeIn(gtxt)], 1.5)])

        with self.S("Can one single turn about one axis do it?", tone="question") as t:
            self.play(Indicate(ghost, color=WHITE, scale_factor=1.0), run_time=min(1.2, t.remaining))
        self.wait(PAUSE)

        ev = Vec3(v, lambda: 1.4 * E_TWO, VEC, r"\mathbf e", sw=9, tip=0.3)
        Ae = MathTex(r"A\,\mathbf e = \mathbf e", font_size=64, color=VEC).move_to([RX, 0.4, 0])
        lam = VGroup(Text("e: eigenvector of A,", font_size=TX), Text("eigenvalue 1", font_size=TX)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([RX, -1.2, 0])
        txt = ("Euler's theorem says yes, always. There is an axis, e, that has the same components in both "
               "frames. So the matrix times e equals e. The axis e is an eigenvector of the matrix, with "
               "eigenvalue one.")
        with self.S(txt, cite="M&C §2.8, pp. 40–41, Eq. (2.100)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(GrowArrow(ev.arrow), FadeIn(ev.lab), run_time=1.5)
            self.add(ev)
            self.at(t, T[2][0])
            self.play(Write(Ae), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(lam), run_time=1.2)

        def trail(i):
            def build():
                tt = max(tb.get_value(), 1e-3)
                ps = [v.p(A_ax(E_TWO, s_ * TH_TWO)[i]) for s_ in np.linspace(0, tt, 40)]
                return VMobject(stroke_width=4, color=[C1, C2, C3][i]).set_points_smoothly(ps)
            return always_redraw(build)
        B = frame3(v, getR, [None] * 3, [C1, C2, C3])
        trails = VGroup(*[trail(i) for i in range(3)])
        e_tex = r"\mathbf e = \tfrac{1}{\sqrt3}\,(" + r",\,".join(str(int(x)) for x in E_INT) + r")^T"
        nums = VGroup(MathTex(e_tex, font_size=MT), MathTex(rf"\vartheta = {TH_DEG}^\circ", font_size=MT)
                      ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([RX, -1.2, 0])
        txt = ("Let's compute it for our drone. The axis is one, minus one, one, divided by root three. The "
               "angle is one hundred twenty degrees. Now watch one single turn about the yellow axis. It lands "
               "exactly on the faint frame.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nums[0])], keep=[h, N, ghost, gtxt, ev, Ae], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(B), run_time=0.8)
            self.add(trails)
            self.play(tb.animate(rate_func=smooth).set_value(1), run_time=max(2.5, min(5.0, t.remaining - 0.6)))

        f = MathTex(r"A(\mathbf e,\vartheta)", "=", r"\cos\vartheta\, I_3", r"\;-\;\sin\vartheta\,[\mathbf e\times]",
                    r"\;+\;(1-\cos\vartheta)\,\mathbf e\mathbf e^T", font_size=52).move_to([0, 2.0, 0])
        with self.S("The book writes this single turn as a formula in the axis and the angle.",
                    cite="M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108)") as t:
            self.swap([Write(f)], keep=[h], rt=2.5)

        # plain words: along e nothing changes, around e everything turns
        base = np.array([-3.6, -2.75, 0])
        ctr = np.array([-3.6, -1.15, 0])
        rx_, ry_ = 1.7, 0.5
        TH0 = -2.4
        th = ValueTracker(TH0)
        eax = arrow2(base, base + 2.75 * UP, VEC, 8, 0.3)
        elab = MathTex(r"\mathbf e", font_size=MT, color=VEC).next_to(eax.get_end(), RIGHT, buff=0.15)
        ring = Ellipse(width=2 * rx_, height=2 * ry_, color=GREY_B, stroke_width=4).move_to(ctr)
        par = Line(base, ctr, color=VEC, stroke_width=14).set_opacity(0.6)
        pt = lambda: ctr + np.array([rx_ * np.cos(th.get_value()), ry_ * np.sin(th.get_value()), 0])
        xvec = always_redraw(lambda: arrow2(base, pt(), WHITE, 7, 0.26))
        perp = always_redraw(lambda: DashedLine(ctr, pt(), color=WHITE, stroke_width=4, dash_length=0.08))
        sweep = always_redraw(lambda: Arc(radius=0.55, start_angle=TH0, angle=th.get_value() - TH0 + 1e-3,
                                          arc_center=ctr, color=VEC, stroke_width=5).stretch(ry_ / rx_, 1, about_point=ctr))
        pic = VGroup(ring, par, eax, elab)
        pw = VGroup(VGroup(Text("along e:", font_size=TX, color=VEC), Text("nothing changes", font_size=TX, color=VEC)
                           ).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                    VGroup(Text("around e:", font_size=TX), Text("everything turns by ϑ", font_size=TX)
                           ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        pw.move_to([RX, -1.25, 0])
        with self.S("In plain words, along the axis nothing changes. Around the axis, everything turns by the "
                    "angle theta.",
                    cite="M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108)", tone="plain") as t:
            T = self.sent_times(t, "In plain words, along the axis nothing changes. Around the axis, everything turns "
                                   "by the angle theta.", "plain")
            self.swap([FadeIn(pic), FadeIn(xvec), FadeIn(perp)], keep=[h, f], rt=1.0)
            self.play(FadeIn(pw[0]), Indicate(par, color=VEC, scale_factor=1.0), run_time=1.2)
            self.at(t, T[1][0])
            self.add(sweep)
            self.play(FadeIn(pw[1]), th.animate(rate_func=smooth).set_value(TH0 + TH_TWO),
                      run_time=max(1.5, min(3.0, t.remaining - 0.4)))

        h3 = band_title("6 · Reading the angle back")
        v2 = View(35, 22)
        sw_ = ValueTracker(0)
        getE = lambda: unit([np.cos(sw_.get_value()) * 0.8, np.sin(sw_.get_value()) * 0.8,
                             0.6 + 0.3 * np.sin(2 * sw_.get_value())])
        getR2 = lambda: A_ax(getE(), TH_TWO)
        smp = [np.zeros(3)] + [np.eye(3)[i] for i in range(3)]
        for s_ in np.linspace(0, TAU, 25):
            sw_.set_value(s_)
            smp += [getR2()[i] for i in range(3)] + [1.4 * getE()]
        sw_.set_value(0)
        v2.fit(smp, LBOX, pad=0.55)
        N2 = frame3(v2, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5)
        B2 = frame3(v2, getR2, [None] * 3, [C1, C2, C3])
        e2 = Vec3(v2, lambda: 1.4 * getE(), VEC, r"\mathbf e", sw=8)
        trl = MathTex(r"\mathrm{tr}\,A =", font_size=60).move_to([RX - 0.9, 1.6, 0])
        anchor = trl.get_right() + 0.25 * RIGHT
        trn = always_redraw(lambda: MathTex(fnum(np.trace(getR2())), font_size=60, color=VEC)
                            .move_to(anchor, aligned_edge=LEFT))
        sub = VGroup(Text(f"angle fixed at {TH_DEG}°", font_size=TS, color=GREY_B),
                     Text("axis moving", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15).move_to([RX, 0.3, 0])
        with self.S("Now go backwards. Given the matrix, how do you get the angle? Watch the trace, the sum of "
                    "the diagonal, while the axis swings around. It does not move, because the trace depends only "
                    "on the angle.",
                    cite="M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)") as t:
            self.swap([FadeIn(h3), FadeIn(N2), FadeIn(B2), FadeIn(e2), FadeIn(trl), FadeIn(trn), FadeIn(sub)], rt=1.2)
            self.play(sw_.animate(rate_func=linear).set_value(TAU), run_time=max(3.0, min(9.0, t.remaining - 0.5)))

        d1 = MathTex(r"\vartheta = \cos^{-1}\!\big(\, f(\mathrm{tr}\,A)\,\big)", font_size=52).move_to([RX, -0.6, 0])
        d2 = VGroup(Text("derive f yourself:", font_size=TS, color=VEC), Text("derivation D1", font_size=TS, color=VEC)
                    ).arrange(DOWN, buff=0.15).move_to([RX, -2.1, 0])
        with self.S("The angle is an inverse cosine of a simple function of the trace. Derive that function "
                    "yourself. It is derivation D one.",
                    cite="M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)") as t:
            self.swap([FadeOut(sub)], keep=[h3, N2, B2, e2, trl, trn, sub], rt=0.6)
            self.seq(t, [(Write(d1), 1.5), (FadeIn(d2), 1.2)])

        # the small-angle trap: a pipeline
        xs, acs, ats = TRAP
        h4 = band_title("6 · The small-angle trap, computed")

        def box(m, color=WHITE):
            r = SurroundingRectangle(m, color=color, buff=0.22, stroke_width=4, corner_radius=0.1)
            return VGroup(r, m)
        s1 = box(MathTex(r"\vartheta = 10^{-8}\,\text{rad}", font_size=MS))
        s2 = box(Text("build A", font_size=TX))
        s3 = box(MathTex(r"\cos^{-1}(\dots)", font_size=MS))
        res = MathTex("0", font_size=64, color=RED)
        pipe = VGroup(s1, s2, s3, res).arrange(RIGHT, buff=0.85).move_to([0, 1.3, 0])
        links = VGroup(*[arrow2(pipe[k].get_right() + 0.1 * RIGHT, pipe[k + 1].get_left() + 0.1 * LEFT, WHITE, 5, 0.2)
                         for k in range(3)])
        exact = Text("exactly zero", font_size=TX, color=RED).next_to(res, DOWN, buff=0.45)
        exact.align_to([CX1 - 0.2, 0, 0], RIGHT)
        why = MathTex(r"\cos(10^{-8}) = 1 \ \text{ exactly, in double precision}", font_size=MS, color=VEC)
        why.move_to([0, -1.4, 0])
        txt = ("Here is a trap. Take a tiny angle, ten to the minus eight radians. Build its matrix, then read the "
               "angle back with the inverse cosine. You get zero. Exactly zero. In double precision, the cosine of "
               "ten to the minus eight is exactly one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h4)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(s1), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(links[0]), FadeIn(s2), run_time=1.0)
            self.play(Create(links[1]), FadeIn(s3), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(links[2]), FadeIn(res, scale=1.5), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(exact), run_time=0.8)
            self.at(t, T[5][0])
            self.play(FadeIn(why), run_time=1.2)

        ax = Axes(x_range=[0, 8, 1], y_range=[0, 18, 4], x_length=8.8, y_length=4.1,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_tip": False}, tips=False)
        ax.move_to([0.35, 0.55, 0])
        xt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=MS).next_to(ax.c2p(k + 9, 0), DOWN, buff=0.2)
                      for k in (-9, -7, -5, -3, -1)])
        yt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=MS).next_to(ax.c2p(0, k + 17), LEFT, buff=0.2)
                      for k in (-17, -13, -9, -5, -1)])
        xl = Text("true angle (rad)", font_size=TS, color=GREY_B).next_to(xt, DOWN, buff=0.15)
        yl = Text("relative error", font_size=TS, color=GREY_B).rotate(PI / 2).next_to(yt, LEFT, buff=0.2)
        ticks = VGroup(*[Line(ax.c2p(k, 0), ax.c2p(k, 0) + 0.12 * DOWN, color=GREY_B, stroke_width=4) for k in range(0, 9, 2)],
                       *[Line(ax.c2p(0, k), ax.c2p(0, k) + 0.12 * LEFT, color=GREY_B, stroke_width=4) for k in range(0, 18, 4)])
        deco = VGroup(xt, yt, xl, yl, ticks)
        red = ax.plot_line_graph(xs + 9, acs + 17, line_color=RED, add_vertex_dots=False, stroke_width=6)
        grn = ax.plot_line_graph(xs + 9, ats + 17, line_color=GREEN, add_vertex_dots=False, stroke_width=6)
        leg = VGroup(Text("inverse cosine", font_size=TS, color=RED),
                     Text("arc tangent", font_size=TS, color=GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to(ax.c2p(6.4, 15.5))
        with self.S("Now the whole picture, for forty random axes. In red, the inverse cosine. As the angle "
                    "shrinks, the error climbs. Below about ten to the minus eight, the answer is exactly zero.") as t:
            T = self.sent_times(t, "Now the whole picture, for forty random axes. In red, the inverse cosine. As the "
                                   "angle shrinks, the error climbs. Below about ten to the minus eight, the answer "
                                   "is exactly zero.")
            self.swap([Create(ax), FadeIn(deco)], keep=[h4], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(leg[0]), run_time=0.8)
            red_rev = ax.plot_line_graph((xs + 9)[::-1], (acs + 17)[::-1], line_color=RED, add_vertex_dots=False,
                                         stroke_width=6)
            self.play(Create(red_rev, rate_func=linear), run_time=max(2.0, min(4.5, t.remaining - 2.2)))
            self.at(t, T[3][0])
            zero = VGroup(*[Line(ax.c2p(0, 17), ax.c2p((-8.05 + 9), 17), color=RED, stroke_width=14).set_opacity(0.5)])
            self.play(Indicate(zero, color=RED, scale_factor=1.0), run_time=1.2)
            self.remove(zero)

        with self.S("The fix is the two argument arc tangent. Feed it the cosine from the trace, and the sine "
                    "from the antisymmetric part, the matrix minus its transpose. In green, the error stays at "
                    "machine precision all the way down.",
                    cite="M&C §2.9.1, p. 43, Eqs. (2.112), (2.114)") as t:
            T = self.sent_times(t, "The fix is the two argument arc tangent. Feed it the cosine from the trace, and the "
                                   "sine from the antisymmetric part, the matrix minus its transpose. In green, the "
                                   "error stays at machine precision all the way down.")
            self.play(FadeIn(leg[1]), run_time=1.0)
            self.at(t, T[2][0])
            grn_rev = ax.plot_line_graph((xs + 9)[::-1], (ats + 17)[::-1], line_color=GREEN, add_vertex_dots=False,
                                         stroke_width=6)
            self.play(Create(grn_rev, rate_func=linear), run_time=max(2.0, min(4.0, t.remaining - 0.4)))

        vline = DashedLine(ax.c2p(2, 0), ax.c2p(2, 18), color=WHITE, stroke_width=4, dash_length=0.12)
        with self.S("Time for a quick check. Your software must read back an angle of ten to the minus seven radians. Which "
                    "formula do you trust?", tone="question") as t:
            self.seq(t, [(Create(vline), 1.5)])
        self.wait(QPAUSE)

        i7 = _i7
        dr = Dot(ax.c2p(2, acs[i7] + 17), radius=0.13, color=RED)
        dg = Dot(ax.c2p(2, ats[i7] + 17), radius=0.13, color=GREEN)
        pct = 100 * 10 ** acs[i7]
        assert round(pct) == 1
        tr_ = MathTex(r"\approx %d\%%" % round(pct), font_size=MS, color=RED).next_to(dr, UR, buff=0.15)
        with self.S("The arc tangent. At ten to the minus seven radians, the inverse cosine is already off by "
                    "about one percent. The arc tangent stays at machine precision.") as t:
            T = self.sent_times(t, "The arc tangent. At ten to the minus seven radians, the inverse cosine is already "
                                   "off by about one percent. The arc tangent stays at machine precision.")
            self.play(FadeIn(dg, scale=2), Indicate(leg[1], color=GREEN, scale_factor=1.3), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(dr, scale=2), FadeIn(tr_), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(dg, color=GREEN, scale_factor=1.6), run_time=1.2)
            with self.key_after(t, "Every attitude is one turn about one axis, and for small angles you read the angle back "
                                   "with the arc tangent.",
                                cite="M&C §2.8, p. 40; §2.9.1, p. 43, Eqs. (2.112), (2.114)") as t2:
                self.seq(t2, [(Circumscribe(leg[1], color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        """Six small pictures for the recap montage (3 x 2 grid in the content area)."""
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 3), CY1 - ch * (i // 3 + 1)) for i in range(6)]   # lower-left corners
        out = []

        def pic_box(i):
            x0, y0 = cells[i]
            return (x0 + 0.35, x0 + cw - 0.35, y0 + 0.85, y0 + ch - 0.15)

        def cap(i, mob):
            x0, y0 = cells[i]
            assert mob.width < cw - 0.1, mob.width
            return mob.move_to([x0 + cw / 2, y0 + 0.45, 0])

        def mini(i, Rs, extra=()):
            vv = View(40, 20)
            pts = [np.zeros(3)] + [np.eye(3)[k] for k in range(3)] + [R[k] for R in Rs for k in range(3)] + list(extra)
            vv.fit(pts, pic_box(i), pad=0.1)
            g = VGroup(frame3(vv, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False))
            for R in Rs:
                g.add(frame3(vv, lambda R=R: R, [None] * 3, [C1, C2, C3], sw=6, live=False))
            return vv, g

        vv, g1 = mini(0, [], [R_N])
        g1.add(Vec3(vv, lambda: R_N, VEC, None, sw=8, live=False))
        out.append(VGroup(g1, cap(0, MathTex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", font_size=MS))))
        vv, g2 = mini(1, [A30])
        out.append(VGroup(g2, cap(1, MathTex(r"\text{row } i = \mathbf b_i \text{ in } N", font_size=MS))))
        vv, g3 = mini(2, [A30])
        out.append(VGroup(g3, cap(2, MathTex(r"A^T\!A = I,\;\det A = +1", font_size=MS))))
        # chain
        x0, y0 = cells[3]
        g4 = VGroup()
        for k, ang in enumerate([0, 45, 90]):
            vv = View(40, 20)
            R = A_ax(unit([0.2, 0.3, 1]), ang * DEGREES)
            xc = x0 + cw / 2 + (k - 1) * 1.35
            vv.fit([np.zeros(3)] + [R[j] for j in range(3)], (xc - 0.55, xc + 0.55, y0 + 1.0, y0 + ch - 0.3), pad=0.0)
            g4.add(frame3(vv, lambda R=R: R, [None] * 3, [C1, C2, C3], sw=5, live=False))
        out.append(VGroup(g4, cap(3, MathTex(r"A_{HF} = A_{HG}\,A_{GF}", font_size=MS))))
        # shadows
        x0, y0 = cells[4]
        o = np.array([x0 + cw / 2 - 0.8, y0 + 0.95, 0])
        Ls = 1.55
        c, s = np.cos(30 * DEGREES), np.sin(30 * DEGREES)
        tip = o + Ls * np.array([c, s, 0])
        g5 = VGroup(arrow2(o, o + Ls * RIGHT, GREYN, 5), arrow2(o, o + Ls * UP, GREYN, 5), arrow2(o, tip, C1, 7),
                    DashedLine(tip, o + Ls * c * RIGHT, color=C1, stroke_width=4),
                    DashedLine(tip, o + Ls * s * UP, color=C1, stroke_width=4))
        out.append(VGroup(g5, cap(4, MathTex(r"\cos a,\ \sin a,\ 0", font_size=MS))))
        vv, g6 = mini(5, [A_TWO], [1.3 * E_TWO])
        g6.add(Vec3(vv, lambda: 1.3 * E_TWO, VEC, None, sw=8, live=False))
        out.append(VGroup(g6, cap(5, MathTex(r"A\,\mathbf e = \mathbf e", font_size=MS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("One arrow has many sets of numbers, and A B N translates them. The rows of A B N are the body "
               "axes in N. An attitude matrix has its transpose as inverse, and determinant plus one. Chains read "
               "right to left. You can build any rotation from shadows. Every attitude is one turn about one axis, "
               "and small angles need the arc tangent.")
        with self.S(txt, cite="M&C §2.4, pp. 25–28; §2.8, p. 40; §2.9.1, p. 43", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=VEC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("axis_angle_explorer()  ·  gnclab check m01.L1", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of((CX0, CX1, CY0, CY1)))
        with self.S("Next, open the lesson notebook and play with the axis angle explorer. Then run the grader. "
                    "See you in lesson two.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
