"""Building blocks for lectures that follow a script file.

A lecture is two files: ``LN_<slug>.script.md`` (what is said) and
``LN_<slug>.py`` (what is seen). The scene has one method per passage, named
after it (``open.1`` -> ``p_open_1``), and cues its animations on the words::

    class Lecture(ScriptedLecture):
        def p_open_1(self, t):
            self.show([FadeIn(self.star)])
            t.at("three numbers", Write(self.numbers))

A cue names words that are in the script, so it still fits when the narration
is recorded again, faster or slower. A cue that the script does not contain
is an error.

The module also holds the shared picture tools: a flat 3-D projection
(``View``), vectors and frames that follow a rotation (``Vec3``, ``frame3``),
a spacecraft and a book as shaded solids, and column vectors with fixed width.
"""

from __future__ import annotations

import inspect
import re
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from manim import (BLUE, DEGREES, DOWN, GREEN, GREY_B, LEFT, ORIGIN, RED, RIGHT, UP, WHITE, YELLOW, Arrow, Create,
                   Cross, DashedLine, FadeIn, FadeOut, Line, MathTex, Mobject, Polygon, Text, VGroup, VMobject)

from gnclab.lecture_anim import LectureScene, LectureTools, _LectureMixin
from gnclab.lecture_script import load_script
from gnclab.narration import Narration

# -- layout grid (scene units; the frame is 14.22 x 8) and sizes -------------------
HEAD_Y0, HEAD_Y1 = 3.0, 3.75
CX0, CX1, CY0, CY1 = -6.6, 6.6, -3.1, 2.8
LBOX, RBOX, FULL = (CX0, -0.3, CY0, CY1), (0.3, CX1, CY0, CY1), (CX0, CX1, CY0, CY1)
LX, RX = -3.45, 3.45
MT, MS, TX, TS, SW = 48, 44, 32, 30, 7      # MathTex, small MathTex, Text, small Text, arrow stroke

# -- colours, one meaning each -------------------------------------------------------
GREYN = GREY_B                              # reference frame N
C1, C2, C3 = RED, GREEN, BLUE               # body axes b1, b2, b3
AXES = [C1, C2, C3]
VEC = YELLOW                                # the vector we look at, highlights


FONT = "Inter"                             # apt package fonts-inter (tools/setup-render.sh of gnclab-lectures)
Text.set_default(font=FONT)


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


def txt(s, size=TX, color=WHITE, **kw):
    return Text(s, font_size=size, color=color, **kw)


def tex(*s, size=MT, color=WHITE, **kw):
    return MathTex(*s, font_size=size, color=color, **kw)


def column(*mobs, buff=0.4, left=True):
    return VGroup(*mobs).arrange(DOWN, buff=buff, **({"aligned_edge": LEFT} if left else {}))


# -- rotations (numpy) ---------------------------------------------------------------

def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skew(e):
    return np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]], float)


def A_ax(e, th):
    """Passive rotation about the axis e, M&C Eq. (2.108)."""
    e = unit(e)
    return np.cos(th) * np.eye(3) - np.sin(th) * skew(e) + (1 - np.cos(th)) * np.outer(e, e)


def R1(a):
    return A_ax([1, 0, 0], a)


def R2(a):
    return A_ax([0, 1, 0], a)


def R3(a):
    return A_ax([0, 0, 1], a)


def slerp(a, b, t):
    a, b = unit(a), unit(b)
    om = np.arccos(np.clip(a @ b, -1, 1))
    return a if om < 1e-6 else (np.sin((1 - t) * om) * a + np.sin(t * om) * b) / np.sin(om)


# -- numbers -------------------------------------------------------------------------

def r2(x, nd=2):
    return float(np.round(x, nd)) + 0.0


def fnum(x, d=2):
    """Fixed width: a phantom minus for values that are not negative (never "-0.00")."""
    x = r2(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=2, size=MT, color=WHITE):
    """A column vector of numbers."""
    return Grid([[v] for v in vals], size=size, color=color, d=d)


class Grid(VGroup):
    """A matrix whose entries can be reached: ``g.e[i][j]``, ``g.row(i)``, ``g.col(j)``."""

    def __init__(self, rows, size=MT, color=WHITE, d=2, dx=None, dy=None):
        super().__init__()
        cell = [[MathTex(x if isinstance(x, str) else f"{r2(x, d):.{d}f}", font_size=size, color=color)
                 for x in r] for r in rows]
        w = max(m.width for r in cell for m in r)
        h = max(m.height for r in cell for m in r)
        dx, dy = dx or w + 0.45, dy or max(h + 0.28, 0.62)
        nr, nc = len(cell), len(cell[0])
        for i, r in enumerate(cell):
            for j, m in enumerate(r):
                m.move_to([(j - (nc - 1) / 2) * dx, ((nr - 1) / 2 - i) * dy, 0])
                if not isinstance(rows[i][j], str):       # numbers: right edges line up
                    m.align_to([(j - (nc - 1) / 2) * dx + w / 2, 0, 0], RIGHT)
        self.e = cell
        x0, x1 = -(nc - 1) / 2 * dx - w / 2 - 0.2, (nc - 1) / 2 * dx + w / 2 + 0.2
        y = (nr - 1) / 2 * dy + h / 2 + 0.16
        self.br = VGroup(*[VMobject(color=color, stroke_width=4).set_points_as_corners(
            [[x + s * 0.16, y, 0], [x, y, 0], [x, -y, 0], [x + s * 0.16, -y, 0]]) for x, s in ((x0, 1), (x1, -1))])
        self.add(self.br, *[m for r in cell for m in r])

    def row(self, i):
        return VGroup(*self.e[i])

    def col(self, j):
        return VGroup(*[r[j] for r in self.e])


# -- flat 3-D projection --------------------------------------------------------------

class View:
    """Orthographic projection seen from azimuth az and elevation el (degrees)."""

    def __init__(self, az=25, el=25):
        self.az, self.el = az * DEGREES, el * DEGREES
        self.s, self.o = 1.0, np.zeros(3)

    @property
    def toward(self):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        return np.array([ca * ce, sa * ce, se])

    def raw(self, v):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        v = np.asarray(v, float)
        return np.array([-sa * v[0] + ca * v[1], -se * ca * v[0] - se * sa * v[1] + ce * v[2], 0.0])

    def p(self, v):
        return self.o + self.s * self.raw(v)

    def fit(self, pts, box, pad=0.6, smax=3.0):
        P = np.array([self.raw(v) for v in pts])
        w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        self.s = min((box[1] - box[0] - 2 * pad) / max(w, 1e-6), (box[3] - box[2] - 2 * pad) / max(h, 1e-6), smax)
        self.o = center_of(box) - self.s * (P.min(0) + P.max(0)) / 2
        return self

    def at(self, center, scale):
        self.s, self.o = scale, np.array([center[0], center[1], 0.0])
        return self


def arrow2(a, b, color, sw=SW, tip=0.24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.linalg.norm(b - a) < 0.05:
        b = a + 0.05 * RIGHT
    return Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
                 max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40)


def strike(mob, color=RED, sw=7):
    """A cross over something wrong. It runs through the text on purpose, so the visual audit accepts it."""
    c = Cross(mob, stroke_color=color, stroke_width=sw)
    for m in c.get_family():
        m.audit_ok = True
    return c


def place_label(lab, tip, d, gap=0.1):
    """Put a label just beyond an arrow tip, in the arrow's direction on screen."""
    n = np.linalg.norm(d[:2])
    d = d / n if n > 1e-3 else UP
    lab.move_to(tip + d * (gap + 0.5 * (lab.width * abs(d[0]) + lab.height * abs(d[1]))))


class Vec3(VGroup):
    """A 3-D vector (a function of time) as a flat arrow with an optional label."""

    def __init__(self, view, getv, color, label=None, size=MS, sw=SW, tip=0.24, loff=(0, 0, 0), base=None, live=True):
        super().__init__()
        self.view, self.getv, self.col, self.sw, self.tip = view, getv, color, sw, tip
        self.base = base or (lambda: np.zeros(3))
        self.loff = np.array(loff, float)
        self.arrow = arrow2(ORIGIN, RIGHT, color)
        self.add(self.arrow)
        self.lab = MathTex(label, font_size=size, color=color) if label else None
        if self.lab is not None:
            self.add(self.lab)
        self.refresh()
        if live:
            self.add_updater(lambda m: m.refresh())

    def refresh(self):
        b0, v = np.asarray(self.base(), float), np.asarray(self.getv(), float)
        a, b = self.view.p(b0), self.view.p(b0 + v)
        op = float(self.arrow.get_stroke_opacity())            # keep a dimmed or faded state
        self.arrow.become(arrow2(a, b, self.col, self.sw, self.tip)).set_opacity(op)
        if self.lab is not None:
            place_label(self.lab, b, b - a)
            self.lab.shift(self.loff)
        return self


def frame3(view, getR, labels, colors, length=1.0, sw=SW, loffs=None, live=True, size=MS, base=None):
    """Three axes; the rows of getR() are the axes."""
    loffs = loffs or [(0, 0, 0)] * 3
    return VGroup(*[Vec3(view, (lambda i=i: length * np.asarray(getR())[i]), colors[i], labels[i] or None, size=size,
                         sw=sw, loff=loffs[i], live=live, base=base) for i in range(3)])


NLAB = [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"]
BLAB = [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"]


def shadow(view, v, axis, color=VEC, sw=4):
    """The perpendicular from the tip of v to an axis (dashed), and the shadow on it (thick)."""
    v, axis = np.asarray(v, float), unit(axis)
    foot = (v @ axis) * axis
    a, b = view.p(v), view.p(foot)
    dash = DashedLine(a, b, color=color, stroke_width=sw, dash_length=0.1) if np.linalg.norm(a - b) > 0.05 else VGroup()
    return VGroup(dash, Line(view.p([0, 0, 0]), b, color=color, stroke_width=13).set_opacity(0.85))


def arc3(view, a, b, radius, color, sw=5):
    pts = [view.p(radius * slerp(a, b, s)) for s in np.linspace(0, 1, 30)]
    return VMobject(color=color, stroke_width=sw).set_points_smoothly(pts)


def turn_arrow(view, axis, radius=0.35, height=0.9, a0=-150, a1=110, color=VEC, sw=5, ref=None):
    """A circular arrow around an axis, in the positive (right-hand) direction."""
    e = unit(axis)
    u = unit(np.cross(e, ref if ref is not None else ([0, 0, 1] if abs(e[2]) < 0.9 else [1, 0, 0])))
    w = np.cross(e, u)
    pts = [view.p(height * e + radius * (np.cos(q) * u + np.sin(q) * w)) for q in np.linspace(a0, a1, 40) * DEGREES]
    return VGroup(VMobject(color=color, stroke_width=sw).set_points_smoothly(pts[:-3]),
                  arrow2(pts[-5], pts[-1], color, sw=sw, tip=0.2))


def right_angle3(view, a, b, size=0.2, color=WHITE, at=(0, 0, 0)):
    a, b, o = unit(a) * size, unit(b) * size, np.asarray(at, float)
    return VMobject(color=color, stroke_width=4).set_points_as_corners(
        [view.p(o + a), view.p(o + a + b), view.p(o + b)])


# -- shaded solids ---------------------------------------------------------------------

def _shade(color, k):
    from manim import ManimColor
    r, g, b = ManimColor(color).to_rgb()
    return ManimColor.from_rgb((r * k, g * k, b * k))


def box_faces(center, size, colors):
    """The six faces of a box: (corners, outward normal, colour). colors: one, or a dict by face ('+1' ... '-3')."""
    c, h = np.asarray(center, float), np.asarray(size, float) / 2
    out = []
    for i in range(3):
        for s in (1, -1):
            j, k = [q for q in range(3) if q != i]
            pts = []
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                p = c.copy()
                p[i] += s * h[i]
                p[j] += a * h[j]
                p[k] += b * h[k]
                pts.append(p)
            n = np.zeros(3)
            n[i] = s
            col = colors.get(f"{'+' if s > 0 else '-'}{i + 1}", colors.get("*")) if isinstance(colors, dict) else colors
            out.append((np.array(pts), n, col))
    return out


class Solid(VGroup):
    """Shaded flat faces that follow a rotation. Face corners are in body components; the rows of getR() are
    the body axes, so a body point x lies at x @ R. Faces are drawn from the farthest to the nearest."""

    LIGHT = unit([0.5, 0.2, 0.9])

    def __init__(self, view, getR, faces, scale=1.0, live=True, center=(0, 0, 0)):
        super().__init__()
        self.view, self.getR, self.faces, self.k, self.c0 = view, getR, faces, scale, np.asarray(center, float)
        for _ in faces:
            self.add(Polygon(ORIGIN, RIGHT, UP, stroke_width=1.5, fill_opacity=1))
        self.refresh()
        if live:
            self.add_updater(lambda m: m.refresh())

    def refresh(self):
        R = np.asarray(self.getR())
        op = [float(m.get_fill_opacity()) for m in self.submobjects]
        level = max(op) if op else 1.0
        items = sorted(((f[0].mean(0) @ R) @ self.view.toward, i) for i, f in enumerate(self.faces))
        for m, (_, i) in zip(self.submobjects, items):
            pts, n, col = self.faces[i]
            nn = n @ R
            seen = nn @ self.view.toward > 1e-3
            P = [self.view.p(self.c0 + self.k * (p @ R)) for p in pts]
            m.set_points_as_corners([*P, P[0]])
            c = _shade(col, 0.55 + 0.45 * max(0.0, float(nn @ self.LIGHT)))
            m.set_fill(c, opacity=level if seen else 0).set_stroke(_shade(col, 0.35), width=1.5,
                                                                     opacity=level if seen else 0)
            m.seen = seen
        return self


def spacecraft(view, getR, scale=1.0, live=True, center=(0, 0, 0)):
    """The lecture spacecraft: body, telescope along b1, solar panels that face along b2 and stick out along b3."""
    f = box_faces((0, 0, 0), (0.5, 0.34, 0.34), "#c9a24a")
    f += box_faces((0, 0, 0.55), (0.34, 0.03, 0.62), {"+2": "#2f5fb3", "-2": "#6b7480", "*": "#6b7480"})
    f += box_faces((0, 0, -0.55), (0.34, 0.03, 0.62), {"+2": "#2f5fb3", "-2": "#6b7480", "*": "#6b7480"})
    a = np.linspace(0, 2 * np.pi, 13)
    for q0, q1 in zip(a, a[1:]):
        p = [[x, 0.13 * np.cos(q), 0.13 * np.sin(q)] for x, q in ((0.25, q0), (0.5, q0), (0.5, q1), (0.25, q1))]
        m = (q0 + q1) / 2
        f.append((np.array(p), np.array([0, np.cos(m), np.sin(m)]), "#dfe4ea"))
    f.append((np.array([[0.5, 0.13 * np.cos(q), 0.13 * np.sin(q)] for q in a[:-1]]), np.array([1.0, 0, 0]), "#1b2430"))
    return Solid(view, getR, f, scale, live, center)


def book(view, getR, scale=1.0, live=True):
    """A closed book: cover towards +3, spine on the -1 side, title reading direction along +1."""
    page, cover = "#efe9da", "#b5443c"
    f = box_faces((0, 0, 0), (0.95, 1.3, 0.2), {"+3": cover, "-3": "#8f342e", "-1": "#7a2a25", "*": page})
    for y0, y1, x1 in ((0.28, 0.42, 0.3), (0.08, 0.18, 0.18)):        # two title bars on the cover
        f.append((np.array([[-0.32, y0, 0.102], [x1, y0, 0.102], [x1, y1, 0.102], [-0.32, y1, 0.102]]),
                  np.array([0, 0, 1.0]), "#f3d9a4"))
    s = Solid(view, getR, f, scale, live)
    return s


# -- the scene ---------------------------------------------------------------------------

class Beat:
    """One passage while it is narrated. Times are relative to its start."""

    def __init__(self, scene, passage):
        self.scene, self.passage = scene, passage
        self.start, self.duration = scene.renderer.time, passage.duration

    @property
    def remaining(self) -> float:
        return max(0.05, self.start + self.duration - self.scene.renderer.time)

    def go(self, phrase, nth=1, lead=0.15, end=False):
        """Hold the picture until ``phrase`` is spoken."""
        target = self.start + self.passage.when(phrase, nth, end) - lead
        dt = target - self.scene.renderer.time
        if dt > 0.03:
            self.scene.hold(dt)
        elif dt < -0.6:
            self.scene.late.append({"passage": self.passage.block.id, "phrase": phrase, "late": round(-dt, 1)})

    def do(self, *anims, rt=1.0):
        lead, self.scene._lead = self.scene._lead, None
        if lead is not None and lead in self.scene.mobjects:         # the key phrase makes room for the picture
            anims = (FadeOut(lead), *anims)
        self.scene.play(*anims, run_time=min(rt, max(0.25, self.remaining - 0.05)))

    def at(self, phrase, *anims, rt=1.0, nth=1, lead=0.15, end=False):
        self.go(phrase, nth, lead, end)
        self.do(*anims, rt=rt)


class ScriptedLecture(LectureTools, LectureScene):
    """A lecture that plays the passages of its script file one after another."""

    needs_voice = False
    script = None
    _headings: list = []
    _small: set = set()
    LEADS: dict = {}                     # passage id -> a key phrase, shown until the first picture comes
    STILL_MAX = 13.0                     # s; a picture that stays longer without a change is reported

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        src = Path(inspect.getfile(cls))
        file = src.with_name(src.stem + ".script.md")
        if not file.exists():                         # a variant of a lecture (the preview)
            return
        cls.script = load_script(file)
        cls.lecture_id, cls.title = cls.script.lecture_id, cls.script.title
        cls._headings, cls._small = [], set()
        ids = {"p_" + b.id.replace(".", "_") for b in cls.script.blocks}
        extra = [n for n in dir(cls) if re.fullmatch(r"p_\w+_\d+", n) and n not in ids]
        if extra:
            raise AttributeError(f"methods without a passage in the script: {extra}")
        wrong = [k for k in cls.LEADS if "p_" + k.replace(".", "_") not in ids]
        if wrong:
            raise AttributeError(f"key phrases without a passage in the script: {wrong}")

    def setup(self):
        super().setup()
        self.late, self.stills = [], []
        self._last_change, self.head, self._new_head = 0.0, None, None
        self.narr = Narration(self.script)
        self._lead, self._lead_text = None, ""

    def hold(self, dt):
        """Wait with a still picture (much faster than a wait that runs the updaters)."""
        self.wait(dt, frozen_frame=True)

    def play(self, *args, **kwargs):
        now = self.renderer.time
        if now - self._last_change > self.STILL_MAX:
            self.stills.append({"from": round(self._last_change, 1), "seconds": round(now - self._last_change, 1)})
        super().play(*args, **kwargs)
        self._last_change = self.renderer.time

    def wait(self, *args, **kwargs):
        last = self._last_change
        super().wait(*args, **kwargs)
        self._last_change = last

    def construct(self):
        for ch in self.script.chapters:
            self.chapter(re.sub(r"^\d+ · ", "", ch.title) if ch is self.script.chapters[0] else ch.title)
            if ch is not self.script.chapters[0]:
                self._new_head = self._make_heading(ch.title)
            for b in ch.blocks:
                with self.passage(b.id) as t:
                    self._lead_text = self.LEADS.get(b.id, "")
                    f = getattr(self, "p_" + b.id.replace(".", "_"), None)
                    if f:
                        f(t)
                    if self._new_head is not None:        # a chapter that starts without show()
                        self.show([])

    def _make_heading(self, text):
        h = Text(text, font_size=38, weight="BOLD", color=WHITE)
        h.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
        h.is_heading = True
        self._headings.append(h)
        return h

    @contextmanager
    def passage(self, block_id):
        p = self.narr.passage(block_id)
        b, start = p.block, self.renderer.time
        self.add_sound(str(p.wav))
        self.cues += [(start + a, start + z, s) for a, z, s in p.subtitles()]
        end = p.words[-1][1]
        self.narration.append({"id": b.id, "start": round(start + p.lead, 3), "end": round(start + end, 3),
                               "text": p.said, "tone": b.tone, "wav": p.wav.name, "source": p.source})
        self._narrating_until = start + end
        if b.cite:
            self.citations.append({"time": round(start, 1), "cite": b.cite, "text": b.text})
            self._show_cite(b.cite)
        else:
            self.clear_cite()
        yield Beat(self, p)
        left = start + p.duration - self.renderer.time
        if left > 0.02:
            self.hold(left)
        elif left < -0.1:
            self.late.append({"passage": b.id, "phrase": "(end)", "late": round(-left, 1)})

    def show(self, new=(), keep=(), rt=1.0):
        """Cross-fade to a new picture. The heading stays, or changes when a new chapter has begun."""
        keep, new = list(keep), list(new) if isinstance(new, (list, tuple)) else [new]
        if self._new_head is not None:
            self.head, self._new_head = self._new_head, None
            new.append(FadeIn(self.head))
        elif self.head is not None:
            keep.append(self.head)
        self._lead = None
        if self._lead_text:
            self._lead, self._lead_text = txt(self._lead_text, 46, GREY_B).move_to([0, 0.6, 0]), ""
            new.append(FadeIn(self._lead))
        self.swap(new, keep=keep, rt=rt)


__all__ = [n for n in dir() if not n.startswith("_")]
