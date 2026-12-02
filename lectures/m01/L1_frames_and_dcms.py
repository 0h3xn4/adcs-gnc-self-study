"""m01.L1 - Frames and direction cosine matrices (animated lecture, v6).

Six ideas, each as: situation -> picture -> name -> formula -> plain words ->
worked numbers -> prediction pause -> quick check (question, pause, answer on
the picture, one key sentence). The recap is a montage of the six pictures.

Every cited narration block is listed in L1_frames_and_dcms.sources.md.
3-D pictures use a small orthographic projection (``View``) so that labels
stay flat and readable on a phone.

Script rules (learner review 2): no colons or semicolons in narration, no
lone interjections, questions as real questions with tone="question",
tone="key" for rules and tone="plain" for plain-words restatements, and a
slide is never removed inside the say block that talks about it (removals
happen at the start of a later block).

Conventions (M&C): passive attitude matrix, r_B = A_BN r_N, the rows of
A_BN are the body axes in N components.
"""

import re

from manim import *
import numpy as np

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 col_vector, course_map, matrix_tex)

GREYN = GREY_B                    # reference frame N
C1, C2, C3 = RED, GREEN, BLUE     # body axes b1, b2, b3
VEC = YELLOW                      # the physical vector / the Euler axis
MT = 48                           # default MathTex size
PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.0                      # quick-check pause (intended silence)
OVL = 0.3                         # a key sentence starts 0.3 s into the tail silence of the answer clip

# Wider column spacing for numeric matrices that get labels above their columns.
WIDE = TexTemplate()
WIDE.add_to_preamble(r"\setlength{\arraycolsep}{10pt}")


# ----------------------------------------------------------------------------
# small math helpers (numpy only)
# ----------------------------------------------------------------------------

def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skew(e):
    return np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]], float)


def A_ax(e, th):
    """M&C Eq. (2.108): passive attitude matrix for axis e, angle th."""
    e = unit(e)
    return np.cos(th) * np.eye(3) - np.sin(th) * skew(e) + (1 - np.cos(th)) * np.outer(e, e)


def R1(a):
    return A_ax([1, 0, 0], a)


def R3(a):
    return A_ax([0, 0, 1], a)


def slerp(a, b, t):
    a, b = unit(a), unit(b)
    om = np.arccos(np.clip(a @ b, -1, 1))
    if om < 1e-6:
        return a
    return (np.sin((1 - t) * om) * a + np.sin(t * om) * b) / np.sin(om)


def clean(x, nd=2):
    """Round and remove negative zero, so live numbers never flicker to '-0.00'."""
    return float(np.round(x, nd)) + 0.0


# worked example used through chapters 1-3 and 5
A30 = R3(30 * DEGREES)
# r is chosen so that all three shadows lie well away from the axes in the
# chapter-1 view (az 25 deg, el 25 deg) and from each other.
R_N = np.array([0.60, 0.80, 0.90])
R_B = A30 @ R_N
assert np.allclose(np.round(R_B, 2), [0.92, 0.39, 0.90])
R_B60 = R3(60 * DEGREES) @ R_N
assert np.allclose(np.round(R_B60, 2), [0.99, -0.12, 0.90])
# chapter 4 / 6 example: 90 deg about axis 1, then 90 deg about the new axis 3
A_TWO = R3(PI / 2) @ R1(PI / 2)
_tr = np.trace(A_TWO)
TH_TWO = np.arctan2(np.linalg.norm([A_TWO[1, 2] - A_TWO[2, 1], A_TWO[2, 0] - A_TWO[0, 2],
                                    A_TWO[0, 1] - A_TWO[1, 0]]) / 2, (_tr - 1) / 2)
E_TWO = unit([A_TWO[1, 2] - A_TWO[2, 1], A_TWO[2, 0] - A_TWO[0, 2], A_TWO[0, 1] - A_TWO[1, 0]])
assert np.allclose(A_ax(E_TWO, TH_TWO), A_TWO) and abs(np.degrees(TH_TWO) - 120) < 1e-9


# ----------------------------------------------------------------------------
# orthographic 3-D projection
# ----------------------------------------------------------------------------

class View:
    def __init__(self, origin, scale, az=50, el=30):
        self.o = np.array([origin[0], origin[1], 0.0])
        self.s = scale
        self.az = ValueTracker(az * DEGREES)
        self.el = ValueTracker(el * DEGREES)

    def _trig(self):
        a, e = self.az.get_value(), self.el.get_value()
        return np.cos(a), np.sin(a), np.cos(e), np.sin(e)

    def p(self, v):
        ca, sa, ce, se = self._trig()
        v = np.asarray(v, float)
        return self.o + self.s * np.array([-sa * v[0] + ca * v[1],
                                           -se * ca * v[0] - se * sa * v[1] + ce * v[2], 0.0])

    def depth(self, v):
        ca, sa, ce, se = self._trig()
        v = np.asarray(v, float)
        return ce * ca * v[0] + ce * sa * v[1] + se * v[2]


def flat_arrow(a, b, color, sw=7, tip=0.26):
    if np.linalg.norm(b - a) < 0.06:
        b = a + 0.06 * RIGHT
    return Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
                 max_tip_length_to_length_ratio=0.4, max_stroke_width_to_length_ratio=30)


class Vec3(VGroup):
    """An arrow for a 3-D vector given by a function; follows the view."""

    def __init__(self, view, getv, color, label=None, size=44, sw=7, tip=0.26, buff=0.36, base=None,
                 loff=(0, 0, 0), opacity=1.0):
        super().__init__()
        self.opacity = opacity
        self.loff = np.array(loff, float)
        self.view, self.getv, self.col, self.sw, self.tip, self.buff = view, getv, color, sw, tip, buff
        self.base = base or (lambda: np.zeros(3))
        self.arrow = flat_arrow(ORIGIN, RIGHT, color)
        self.add(self.arrow)
        self.lab = MathTex(label, font_size=size, color=color) if label else None
        if self.lab is not None:
            self.add(self.lab)
        self.add_updater(lambda m: m.refresh())
        self.refresh()

    def refresh(self):
        b0 = np.asarray(self.base(), float)
        v = np.asarray(self.getv(), float)
        a, b = self.view.p(b0), self.view.p(b0 + v)
        self.arrow.become(flat_arrow(a, b, self.col, self.sw, self.tip))
        if self.opacity < 1:
            self.arrow.set_opacity(self.opacity)
        self.arrow.set_z_index(self.view.depth(b0 + 0.6 * v))
        if self.lab is not None:
            u = b - a
            n = np.linalg.norm(u)
            d = u / n if n > 1e-3 else UP
            self.lab.move_to(b + d * self.buff + self.loff)
            self.lab.set_z_index(10)


def frame3(view, getR, names, colors, length=1.0, size=44, sw=7, loffs=None, opacity=1.0):
    loffs = loffs or [(0, 0, 0)] * 3
    return VGroup(*[Vec3(view, (lambda i=i: length * np.asarray(getR())[i]), colors[i],
                         names[i], size=size, sw=sw, loff=loffs[i], opacity=opacity) for i in range(3)])


def comp_box(view, getv, color, width=4):
    """Dashed lines from the tip of v to its foot in the 1-2 plane and to axes 1 and 2."""
    def build():
        v = np.asarray(getv(), float)
        P, F = view.p(v), view.p([v[0], v[1], 0])
        X, Y = view.p([v[0], 0, 0]), view.p([0, v[1], 0])
        g = VGroup(DashedLine(P, F, color=color, stroke_width=width, dash_length=0.1),
                   DashedLine(F, X, color=color, stroke_width=width, dash_length=0.1),
                   DashedLine(F, Y, color=color, stroke_width=width, dash_length=0.1))
        g.set_z_index(-5)
        return g
    return always_redraw(build)


def shadows3(view, v, color=VEC):
    """Static shadows of a fixed vector v: dashed construction lines plus a
    thick segment on each axis (the three components)."""
    v = np.asarray(v, float)
    O, P, F = view.p([0, 0, 0]), view.p(v), view.p([v[0], v[1], 0])
    X, Y, Z = view.p([v[0], 0, 0]), view.p([0, v[1], 0]), view.p([0, 0, v[2]])
    dash = VGroup(*[DashedLine(a, b, color=color, stroke_width=4, dash_length=0.1)
                    for a, b in ((P, F), (F, X), (F, Y), (P, Z))]).set_z_index(-5)
    segs = VGroup(*[Line(O, E, color=color, stroke_width=12).set_opacity(0.85).set_z_index(15)
                    for E in (X, Y, Z)])
    return dash, segs


def arc3(view, a, b, radius, color, width=5):
    pts = [view.p(radius * slerp(a, b, s)) for s in np.linspace(0, 1, 30)]
    m = VMobject(color=color, stroke_width=width).set_points_smoothly(pts)
    m.set_z_index(20)
    return m


def cells(mt, nrows, ncols):
    """Entries of a one-piece LaTeX bmatrix (from matrix_tex / col_vector), as
    rows[i][j] = VGroup of glyphs. Bracket glyphs are left out."""
    g = list(mt[0].submobjects)
    L, R = mt.get_left()[0], mt.get_right()[0]
    content = [m for m in g if m.get_left()[0] > L + 0.12 and m.get_right()[0] < R - 0.12
               and m.height < 0.6 * mt.height]
    content.sort(key=lambda m: -m.get_center()[1])
    rows_g = []
    for m in content:
        y = m.get_center()[1]
        for r in rows_g:
            if abs(r[0] - y) < 0.25:
                r[1].append(m)
                break
        else:
            rows_g.append([y, [m]])
    assert len(rows_g) == nrows, len(rows_g)
    out = []
    for _, ms in rows_g:
        ms.sort(key=lambda m: m.get_left()[0])
        ents = [[ms[0]]]
        for a, b in zip(ms, ms[1:]):
            if b.get_left()[0] - a.get_right()[0] > 0.18:
                ents.append([b])
            else:
                ents[-1].append(b)
        assert len(ents) == ncols, len(ents)
        out.append([VGroup(*e) for e in ents])
    return out


def symmat(rows, size=48):
    body = r" \\ ".join(r"\;" + " & ".join(r) + r"\;" for r in rows)
    return MathTex(r"\begin{bmatrix}" + body + r"\end{bmatrix}", font_size=size)


def fmt2(x):
    x = clean(x)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.2f}"


# ----------------------------------------------------------------------------
# numerical experiment for the "trap" (computed on screen)
# ----------------------------------------------------------------------------

def trap_data():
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
            a1 = np.arccos(np.clip(c, -1, 1))
            a2 = np.arctan2(np.linalg.norm(v) / 2, c)
            ea.append(abs(a1 - t) / t)
            eb.append(abs(a2 - t) / t)
        ang_acos.append(np.log10(max(np.median(ea), floor)))
        ang_atan.append(np.log10(max(np.median(eb), floor)))
    return xs, np.array(ang_acos), np.array(ang_atan)


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m01.L1"
    title = "Frames and direction cosine matrices"

    # -- helpers ---------------------------------------------------------
    def content(self):
        return [m for m in self.mobjects if m is not self._cite_mob]

    def subhead(self, text):
        return Text(text, font_size=38, weight="BOLD", color=WHITE).to_edge(UP, buff=0.4)

    def S(self, text, cite=None, tone="normal"):
        """say(); an uncited block also clears the previous citation."""
        if cite is None:
            self.clear_cite()
        return self.say(text, cite=cite, tone=tone)

    def fade_old(self, keep=()):
        """FadeOut animations for everything on screen except `keep`. Used only as
        the FIRST step of a new say block, so a slide is never removed while the
        narration about it is still running."""
        mobs = [m for m in self.content() if m not in keep]
        for m in mobs:
            m.clear_updaters()
        return [FadeOut(m) for m in mobs]

    def seq(self, t, steps):
        """Play steps [(anims, seconds), ...] one after another inside a say clip.
        Durations shrink only if the clip is too short (warned on stdout)."""
        steps = [(a, d) for a, d in steps if not (isinstance(a, (list, tuple)) and len(a) == 0)]
        total = sum(d for _, d in steps)
        room = t.remaining - 0.05
        k = min(1.0, room / total) if total > 0 else 1.0
        if k < 0.999:
            print(f"[seq] {self.renderer.time:.1f}s: squeezed by {k:.2f} (need {total:.1f} s, have {room:.1f} s)")
        for anims, d in steps:
            anims = anims if isinstance(anims, (list, tuple)) else [anims]
            self.play(*anims, run_time=max(0.3, d * k))

    def sent_times(self, text, tone="normal"):
        """(start, end) of each sentence inside the clip, measured from the
        per-sentence audio (the clip is synthesized one sentence at a time)."""
        text = " ".join(text.split())
        cfg = TONES[tone]
        sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Za-z0-9\"'(])", text.strip()) if s.strip()]
        out, t0 = [], cfg["pre"]
        for s in sents:
            _, d = self._voice.wav(s, tone)
            dur = d - cfg["pre"] - GAP - cfg["post"]
            out.append((t0, t0 + dur))
            t0 += dur + (QUESTION_PAUSE if s.rstrip().endswith("?") else SENTENCE_PAUSE)
        return out

    def at(self, t, rel):
        dt = t.start + rel - self.renderer.time
        if dt > 0.02:
            self.wait(dt)

    def construct(self):
        self.intro()
        self.intro_context()
        self.ch_two_frames()
        self.ch_rows()
        self.ch_tests()
        self.ch_order()
        self.ch_shadows()
        self.ch_euler()
        self.ch_recap()

    # ------------------------------------------------------------------
    def intro(self):
        card_ = self.title_card("Module 1 · about 13 minutes").to_edge(UP, buff=0.9)
        v0 = View((0.0, -1.9), 1.5)
        t0 = ValueTracker(0)
        e0 = unit([0.3, -0.5, 1.0])
        N0 = frame3(v0, lambda: np.eye(3), ["", "", ""], [GREYN] * 3, sw=5)
        B0 = frame3(v0, lambda: A_ax(e0, t0.get_value()), ["", "", ""], [C1, C2, C3], sw=6)
        with self.S("Welcome to lesson one. Markley and Crassidis put it plainly. Attitude determination is "
                    "basically about estimating one matrix. It turns vectors from a frame fixed in space into a "
                    "frame fixed in the spacecraft.",
                    cite="M&C §2.8, p. 40") as t:
            self.seq(t, [(FadeIn(card_, shift=0.3 * UP), 1.5), ([FadeIn(N0), FadeIn(B0)], 1.5),
                         (t0.animate(rate_func=smooth).set_value(70 * DEGREES), 6.0)])

    # ------------------------------------------------------------------
    # Intro (learner decision): why -> where we are -> prerequisites ->
    # learning goals -> agenda. No chapter number.
    def telescope(self):
        """A simple side view of a space telescope, boresight along +x."""
        tube = RoundedRectangle(width=2.4, height=0.8, corner_radius=0.12, fill_color=GREY_C,
                                fill_opacity=1, stroke_color=WHITE, stroke_width=4)
        door = Rectangle(width=0.22, height=0.95, fill_color=GREY_D, fill_opacity=1, stroke_color=WHITE,
                         stroke_width=4).next_to(tube, RIGHT, buff=0)
        boom = Line(UP * 1.5, DOWN * 1.5, color=GREY_B, stroke_width=5).move_to(tube.get_center() + 0.2 * LEFT)
        pan_u = Rectangle(width=0.55, height=0.95, fill_color=BLUE_E, fill_opacity=1, stroke_color=BLUE,
                          stroke_width=4).move_to(boom.get_top() + 0.3 * UP)
        pan_d = pan_u.copy().move_to(boom.get_bottom() + 0.3 * DOWN)
        b1 = Arrow(tube.get_center(), tube.get_center() + 2.4 * RIGHT, buff=0, color=C1, stroke_width=7,
                   max_tip_length_to_length_ratio=0.15)
        b1l = MathTex(r"\mathbf b_1", font_size=MT, color=C1).next_to(b1.get_end(), UP, buff=0.15)
        return VGroup(boom, pan_u, pan_d, tube, door, b1, b1l)

    def intro_context(self):
        rng = np.random.default_rng(7)
        stars = VGroup(*[Dot([x, y, 0], radius=0.03, color=GREY_B)
                         for x, y in zip(rng.uniform(-7, 7, 45), rng.uniform(-3.8, 3.8, 45))
                         if not (x < 1.5 and y > 1.8) and not (-1.5 < x < 4.2 and y < -2.4)])   # keep text areas clear
        target = Star(n=5, outer_radius=0.32, inner_radius=0.14, color=YELLOW, fill_opacity=1).move_to([4.6, 1.9, 0])
        tel = self.telescope()
        c0 = np.array([-3.0, -1.3, 0])
        tel.shift(c0 - tel[3].get_center())
        aim = np.arctan2(*(target.get_center() - c0)[[1, 0]])
        start = -30 * DEGREES
        tel.rotate(start, about_point=c0)
        tel[6].rotate(-start)          # keep the label upright
        job1 = Text("1 · Determine: where does it point?", font_size=32, color=WHITE)
        job2 = Text("2 · Control: turn it to the target", font_size=32, color=WHITE)
        jobs = VGroup(job1, job2).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_corner(UL, buff=0.6)

        txt = ("Here is why it matters. Attitude determination and control has two jobs. Find out which way "
               "the spacecraft points. Then turn it to where you want.")
        with self.S(txt, cite="M&C Ch. 1, p. 1") as t:
            T = self.sent_times(txt)
            self.seq(t, [(self.fade_old(), 0.8), ([FadeIn(stars), FadeIn(target), FadeIn(tel)], 1.5)])
            self.at(t, T[2][0])
            self.play(FadeIn(job1, shift=0.2 * RIGHT), Indicate(tel[5], color=C1, scale_factor=1.15), run_time=1.5)
            self.at(t, T[3][0])
            lab = tel[6]
            tel_body = VGroup(*tel[:6])
            self.play(FadeIn(job2, shift=0.2 * RIGHT), run_time=0.8)
            self.play(Rotate(tel_body, aim - start, about_point=c0),
                      lab.animate.move_to(lab.get_center() + (rotate_vector(tel[5].get_end() - c0, aim - start)
                                                               - (tel[5].get_end() - c0))),
                      run_time=max(1.5, min(2.5, t.remaining - 0.6)), rate_func=smooth)

        los = DashedLine(tel[5].get_end(), target.get_center(), color=YELLOW, stroke_width=4, dash_length=0.15)
        name = Text("Hubble Space Telescope", font_size=34, color=WHITE).move_to([1.3, -2.9, 0])
        with self.S("Take the Hubble Space Telescope. It holds its mirror on one spot in the sky for several "
                    "hours, to collect faint light.",
                    cite="M&C Ch. 1, p. 3") as t:
            self.seq(t, [([FadeOut(jobs)], 0.8), (FadeIn(name), 1.0), (Create(los), 1.5),
                         (Indicate(target, color=YELLOW, scale_factor=1.4), 1.5)])

        big = Text("drift < 0.007 arcsec", font_size=44, color=YELLOW, weight="BOLD")
        hair = Text("= a human hair seen from 1.5 km", font_size=32, color=WHITE)
        acc = VGroup(big, hair).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_corner(UL, buff=0.6)
        txt = ("It drifts by no more than seven thousandths of an arcsecond. That is a human hair, seen from "
               "about one and a half kilometres.")
        with self.S(txt, cite="M&C Ch. 1, p. 6") as t:
            T = self.sent_times(txt)
            self.seq(t, [(FadeIn(big, shift=0.2 * DOWN), 1.5)])
            self.at(t, T[1][0])
            self.play(FadeIn(hair, shift=0.2 * DOWN), run_time=1.5)

        # where we are
        cmap = course_map(self.lecture_id).move_to(ORIGIN)
        mods, ltitle, lessons = cmap
        txt = ("This is where you are. Module one, lesson one, the first lecture of the course. Euler angles "
               "and quaternions come next. In Module six, you build an attitude filter on top of them.")
        with self.S(txt) as t:
            T = self.sent_times(txt)
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(cmap), 1.5)])
            self.at(t, T[2][0])
            self.play(Indicate(VGroup(lessons[1], lessons[2]), color=WHITE, scale_factor=1.08), run_time=1.6)
            self.at(t, T[3][0])
            self.play(Circumscribe(mods[5], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.8)

        # prerequisites (first lecture: no recap)
        need_h = Text("What you need", font_size=38, weight="BOLD", color=WHITE).to_edge(UP, buff=0.8)
        v_ic = VGroup(Arrow(ORIGIN, 1.3 * RIGHT + 0.7 * UP, buff=0, color=YELLOW, stroke_width=7),
                      MathTex(r"\mathbf r", font_size=56, color=YELLOW))
        v_ic[1].next_to(v_ic[0].get_end(), RIGHT, buff=0.15)
        d_ic = MathTex(r"\mathbf a \cdot \mathbf b", font_size=60)
        m_ic = MathTex(r"M\,\mathbf x", font_size=60)
        icons = VGroup(v_ic, d_ic, m_ic)
        caps = VGroup(Text("vectors", font_size=32, color=GREY_B), Text("dot products", font_size=32, color=GREY_B),
                      Text("matrix times vector", font_size=32, color=GREY_B))
        cols = VGroup(*[VGroup(i, c).arrange(DOWN, buff=0.45) for i, c in zip(icons, caps)]).arrange(RIGHT, buff=1.3)
        cols.move_to(0.3 * DOWN)
        with self.S("You only need vectors, dot products, and a matrix times a vector.") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(need_h), 0.8),
                         (LaggedStart(*[FadeIn(c, shift=0.2 * UP) for c in cols], lag_ratio=0.5), 2.2)])

        # learning goals
        gh = Text("After this lecture you can", font_size=38, weight="BOLD", color=WHITE).to_edge(UP, buff=0.6)
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ say what $A_{BN}$ does to a vector's numbers", font_size=42),
            Tex(r"2 $\,\cdot\,$ read the body axes from the rows of $A_{BN}$", font_size=42),
            Tex(r"3 $\,\cdot\,$ write $R_1, R_2, R_3$ and chain rotations in order", font_size=42),
            Tex(r"4 $\,\cdot\,$ find the axis and angle of a rotation", font_size=42),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        if goals.width > 12.6:
            goals.scale_to_fit_width(12.6)
        goals.next_to(gh, DOWN, buff=0.7)
        txt = ("By the end, you can do four things. Say what A B N does to a vector's numbers. Read the body axes from "
               "its rows. Write the elementary rotations, and chain them in order. And find the axis and angle "
               "of a rotation.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(txt, "key")
            self.seq(t, [(self.fade_old(), 0.6), (FadeIn(gh), 0.8)])
            for k in range(4):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        # agenda
        ah = Text("The route", font_size=38, weight="BOLD", color=WHITE).to_edge(UP, buff=0.6)
        route = agenda(["One arrow, two sets of numbers", "What the rows mean",
                        "Two tests for a real attitude matrix", "Order matters", "Build a rotation from shadows",
                        "One axis, one angle", "Recap"]).next_to(ah, DOWN, buff=0.6)
        with self.S("Here is the route. Six ideas, then a short recap.") as t:
            self.seq(t, [(self.fade_old(), 0.6), (FadeIn(ah), 0.6),
                         (LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.4)])

    # ------------------------------------------------------------------
    def ch1_picture(self, tb, n3_label=r"\mathbf n_3"):
        v = View((-3.9, -1.2), 2.6, az=25, el=25)
        LA = 1.25
        getR = lambda: R3(tb.get_value() * 30 * DEGREES)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", n3_label], [GREYN] * 3, length=LA)
        rv = Vec3(v, lambda: R_N, VEC, r"\mathbf r", sw=9, tip=0.3, loff=(0.12, 0.05, 0))
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", ""], [C1, C2, C3], length=LA,
                   loffs=[(0.1, -0.05, 0), (0.1, 0.15, 0), (0, 0, 0)])
        return v, getR, N, rv, B

    def ch_two_frames(self):
        h = self.heading("1 · One arrow, two sets of numbers")
        tb = ValueTracker(0)
        v, getR, N, rv, B = self.ch1_picture(tb)
        with self.S("Picture this. The yellow arrow points from your spacecraft to the Sun. What are its three "
                    "numbers? That depends on whose axes you use. The arrow itself exists on its own, without "
                    "any frame.",
                    cite="M&C §2.4, p. 25") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0), (FadeIn(N), 1.5), ([GrowArrow(rv.arrow), FadeIn(rv.lab)], 1.5)])
            self.add(rv)

        dash, segs = shadows3(v, R_N)
        rN = col_vector(R_N, font_size=MT, color=GREYN).move_to(RIGHT * 2.0 + UP * 0.5)
        lN = MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).next_to(rN, UP, buff=0.3)
        with self.S("Take the grey frame, N. Drop the arrow's shadow onto each grey axis. Those three shadows "
                    "are its components in N. Zero point six, zero point eight, and zero point nine.",
                    cite="M&C §2.4, p. 25, Eq. (2.41)") as t:
            self.seq(t, [(Create(dash), 2.0), (Create(segs[0]), 0.8), (Create(segs[1]), 0.8),
                         (Create(segs[2]), 0.8), ([FadeIn(rN), FadeIn(lN)], 1.5)])

        for vec in B[:2]:
            vec.lab.set_opacity(0)
        with self.S("Now a second frame arrives. It is the body frame, B. It will turn thirty degrees about "
                    "the vertical axis.") as t:
            self.seq(t, [([FadeOut(dash), FadeOut(segs)], 1.0), (FadeIn(B), 1.5)])

        rB = always_redraw(lambda: col_vector([clean(x) for x in getR() @ R_N], font_size=MT, color=C3)
                           .move_to(RIGHT * 4.6 + UP * 0.5))
        lB = MathTex(r"\mathbf r_B", font_size=MT, color=C3).move_to(RIGHT * 4.6 + UP * 0.5 + UP * 1.5)
        lB.align_to(lN, UP)
        n3lab = MathTex(r"\mathbf n_3{=}\mathbf b_3", font_size=44, color=GREYN)
        with self.S("Here it turns. Watch the arrow. It stays exactly where it was. Only the numbers change. "
                    "The book calls this the passive view. A fixed vector is described in a new frame.",
                    cite="M&C §2.4, p. 26") as t:
            n3lab.move_to(N[2].lab.get_center())
            self.seq(t, [([FadeIn(rB), FadeIn(lB)], 1.5),
                         (tb.animate(rate_func=smooth).set_value(1), 4.0),
                         ([B[0].lab.animate.set_opacity(1), B[1].lab.animate.set_opacity(1)], 1.5),
                         (Transform(N[2].lab, n3lab), 1.5)])

        eq = MathTex(r"\mathbf r_B", "=", r"A_{BN}", r"\,\mathbf r_N", font_size=60).move_to(RIGHT * 3.3 + DOWN * 1.9)
        eq[0].set_color(C3); eq[3].set_color(GREYN)
        rl = Text("read right to left, from N to B", font_size=30, color=GREY_B).next_to(eq, DOWN, buff=0.3)
        with self.S("The matrix that converts the numbers is the attitude matrix, A B N. r in B equals A B N "
                    "times r in N. Read the subscripts from right to left. The matrix takes you from N to B.",
                    cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            self.seq(t, [(Write(eq), 2.5), (FadeIn(rl), 1.5)])

        # worked example: full-width computation
        Am = matrix_tex(A30, font_size=MT)
        rn = col_vector(R_N, font_size=MT, color=GREYN)
        rb = col_vector(R_B, font_size=MT, color=C3)
        eqs = VGroup(Am, MathTex(r"\cdot", font_size=60), rn, MathTex("=", font_size=60), rb).arrange(RIGHT, buff=0.35)
        labs = VGroup(MathTex(r"A_{BN}", font_size=44).next_to(Am, UP, buff=0.25),
                      MathTex(r"\mathbf r_N", font_size=44, color=GREYN).next_to(rn, UP, buff=0.25),
                      MathTex(r"\mathbf r_B", font_size=44, color=C3).next_to(rb, UP, buff=0.25))
        grp = VGroup(eqs, labs).move_to(DOWN * 0.3)
        arows = cells(Am, 3, 3)
        brows = cells(rb, 3, 1)
        for r_ in brows:
            r_[0].set_opacity(0)
        txt = ("Let's check it with real numbers. Row one of the matrix, times r in N, gives zero point nine two. "
               "Row two gives zero point three nine. Row three gives zero point nine. Those are exactly the "
               "numbers we saw in B.")
        with self.S(txt, cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            T = self.sent_times(txt)
            self.seq(t, [(self.fade_old(keep=[h]), 0.8), (FadeIn(grp), 1.2)])
            for i in range(3):
                self.at(t, T[i + 1][0])
                anims = [VGroup(*arows[i]).animate.set_color(VEC), brows[i][0].animate.set_opacity(1)]
                if i > 0:
                    anims.append(VGroup(*arows[i - 1]).animate.set_color(WHITE))
                self.play(*anims, run_time=1.2)
            self.at(t, T[4][0])
            self.play(VGroup(*arows[2]).animate.set_color(WHITE), Indicate(rb, color=C3, scale_factor=1.15),
                      run_time=1.5)

        # quick check
        tb2 = ValueTracker(1)
        v2, getR2, N2, rv2, B2 = self.ch1_picture(tb2, n3_label=r"\mathbf n_3{=}\mathbf b_3")
        rN2 = col_vector(R_N, font_size=MT, color=GREYN).move_to(RIGHT * 2.0 + UP * 0.5)
        lN2 = MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).next_to(rN2, UP, buff=0.3)
        rB2 = always_redraw(lambda: col_vector([clean(x) for x in getR2() @ R_N], font_size=MT, color=C3)
                            .move_to(RIGHT * 4.6 + UP * 0.5))
        lB2 = MathTex(r"\mathbf r_B", font_size=MT, color=C3).move_to(RIGHT * 4.6 + UP * 1.5).align_to(lN2, UP)
        with self.S("Time for a quick check. The body turns on, to sixty degrees. Which numbers change, r in N, or r in B?",
                    tone="question") as t:
            self.seq(t, [(self.fade_old(keep=[h]), 0.8),
                         ([FadeIn(N2), FadeIn(B2), FadeIn(rv2), FadeIn(rN2), FadeIn(lN2), FadeIn(rB2), FadeIn(lB2)], 1.2)])
        self.wait(QPAUSE)

        with self.S("Only r in B changes. r in N stays zero point six, zero point eight, zero point nine, because "
                    "the arrow itself does not move.",
                    cite="M&C §2.4, p. 26") as t:
            self.seq(t, [(tb2.animate(rate_func=smooth).set_value(2), 3.5),
                         (Indicate(VGroup(rN2, lN2), color=WHITE, scale_factor=1.15), 1.5)])
            self.at(t, t.duration - OVL)
            eqk = MathTex(r"\mathbf r_B", "=", r"A_{BN}", r"\,\mathbf r_N", font_size=60).move_to(RIGHT * 3.3 + DOWN * 1.9)
            eqk[0].set_color(C3); eqk[3].set_color(GREYN)
            with self.S("One arrow has many sets of numbers, and A B N turns the N numbers into the B numbers.",
                        cite="M&C §2.8, p. 40, Eq. (2.99)", tone="key") as t2:
                self.seq(t2, [(Write(eqk), 2.0)])

    # ------------------------------------------------------------------
    def ch_rows(self):
        h = self.heading("2 · What the rows mean")
        v = View((-4.1, -1.3), 2.6)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3{=}\mathbf b_3"], [GREYN] * 3)
        B = frame3(v, lambda: A30, [r"\mathbf b_1", r"\mathbf b_2", ""], [C1, C2, C3],
                   loffs=[(0.1, -0.1, 0), (0.1, 0.25, 0), (0, 0, 0)])
        Am = matrix_tex(A30, font_size=44, tex_template=WIDE).move_to(RIGHT * 3.75 + DOWN * 0.4)
        lab = MathTex(r"A_{BN}=", font_size=MT).next_to(Am, LEFT, buff=0.2)
        E = cells(Am, 3, 3)
        with self.S("Someone hands you this matrix. Where does b one point?") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0), ([FadeIn(Am), FadeIn(lab)], 1.5),
                         ([FadeIn(N), FadeIn(B)], 1.5)])

        arc = arc3(v, [1, 0, 0], A30[0], 0.75, VEC)
        ang = MathTex(r"30^\circ", font_size=44, color=VEC).move_to(v.p(1.0 * slerp([1, 0, 0], A30[0], 0.5)) + 0.45 * DOWN + 0.35 * LEFT)
        cosl = MathTex(r"=\cos 30^\circ", font_size=44, color=VEC).next_to(Am, DOWN, buff=0.45).align_to(Am, LEFT)
        with self.S("Start with one entry. Row one, column one, is the dot product of b one with n one. Both have "
                    "length one, so the entry is the cosine of the angle between them. That is why it is called a "
                    "direction cosine matrix.",
                    cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.seq(t, [(E[0][0].animate.set_color(VEC), 1.0), (Indicate(E[0][0], color=VEC, scale_factor=1.3), 1.5),
                         ([Create(arc), FadeIn(ang)], 1.5), (FadeIn(cosl), 1.5)])

        b1box = comp_box(v, lambda: A30[0], C1)
        cap = MathTex(r"\text{row 1} = \mathbf b_1 \text{ in } N", font_size=44, color=C1).move_to(cosl, aligned_edge=LEFT)
        with self.S("Now read the whole first row. It holds the cosines of b one with n one, n two and n three. "
                    "So row one is the body axis b one, written in N components.",
                    cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            self.seq(t, [([FadeOut(arc), FadeOut(ang), FadeOut(cosl)], 0.8), (VGroup(*E[0]).animate.set_color(C1), 1.5),
                         (Create(b1box), 2.0), (FadeIn(cap), 1.5)])

        cosrow = VGroup(*[MathTex(rf"\cos {d}^\circ", font_size=44, color=VEC) for d in (30, 60, 90)])
        for k, cm in enumerate(cosrow):
            cm.move_to([E[0][k].get_center()[0], Am.get_top()[1] + 0.45, 0])
        txt = ("Check it on the picture. b one is thirty degrees from n one, so the cosine is zero point eight "
               "seven. It is sixty degrees from n two, so zero point five. It is ninety degrees from n three, "
               "so zero.")
        with self.S(txt) as t:
            T = self.sent_times(txt)
            for k in range(3):
                self.at(t, T[k + 1][0])
                self.play(FadeIn(cosrow[k]), run_time=1.5)

        with self.S("Here is a question for you. The rows are the body axes in N. What do the columns hold?",
                    tone="question") as t:
            self.seq(t, [([FadeOut(cosrow), FadeOut(cap)], 1.0)])
        self.wait(PAUSE)

        cap2 = MathTex(r"\text{column 1} = \mathbf n_1 \text{ in } B", font_size=44).move_to(cap, aligned_edge=LEFT)
        with self.S("The columns are the reference axes, written in B components. Column one is n one, as seen "
                    "from the body.",
                    cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            b1box.clear_updaters()
            self.seq(t, [([FadeOut(b1box), VGroup(*E[0]).animate.set_color(WHITE)], 1.0),
                         (VGroup(*[r[0] for r in E]).animate.set_color(VEC), 1.5), (FadeIn(cap2), 1.5),
                         (Indicate(N[0].lab, color=WHITE, scale_factor=1.4), 1.5)])

        # quick check
        with self.S("Time for a quick check. Where in the matrix do you read b two?", tone="question") as t:
            self.seq(t, [([FadeOut(cap2), VGroup(*[r[0] for r in E]).animate.set_color(WHITE)], 1.0)])
        self.wait(QPAUSE)

        cap3 = MathTex(r"\text{row 2} = \mathbf b_2 \text{ in } N", font_size=44, color=C2).move_to(cap, aligned_edge=LEFT)
        with self.S("Row two. It reads minus zero point five, zero point eight seven, and zero. That is b two, "
                    "written in N.",
                    cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            self.seq(t, [(VGroup(*E[1]).animate.set_color(C2), 1.5), (FadeIn(cap3), 1.5),
                         (Indicate(B[1], color=C2, scale_factor=1.0), 1.5)])
            self.at(t, t.duration - OVL)
            with self.S("The rows of A B N are the body axes in N, and the columns are the reference axes in B.",
                        cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)", tone="key") as t2:
                self.seq(t2, [(Circumscribe(Am, color=VEC, stroke_width=5, buff=0.3), 2.0)])

    # ------------------------------------------------------------------
    def ch_tests(self):
        h = self.heading("3 · Two tests for a real attitude matrix")
        v = View((-4.0, -1.0), 2.3)
        tb = ValueTracker(1)
        flip = ValueTracker(1)
        getR = lambda: R3(tb.get_value() * 30 * DEGREES)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        b3 = Vec3(v, lambda: flip.get_value() * getR()[2], C3, r"\mathbf b_3", loff=(0.45, 0, 0))
        b3.lab.set_opacity(0)
        B = VGroup(Vec3(v, lambda: getR()[0], C1, r"\mathbf b_1", loff=(0.1, -0.1, 0)),
                   Vec3(v, lambda: getR()[1], C2, r"\mathbf b_2", loff=(0.1, 0.25, 0)), b3)
        with self.S("A practical worry. A number got corrupted on its way to you. Is it still a real attitude "
                    "matrix? How do you check?") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0), ([FadeIn(N), FadeIn(B)], 1.5)])

        e1 = MathTex(r"A_{NB}\,A_{BN} = I", font_size=56).move_to(RIGHT * 3.3 + UP * 1.7)
        e2 = MathTex(r"A^T A = I", font_size=56).move_to(RIGHT * 3.3 + UP * 0.6)
        e3 = MathTex(r"A^{-1} = A^T", font_size=56, color=VEC).move_to(RIGHT * 3.3 + DOWN * 0.5)
        with self.S("Test one is a round trip. Go from N to B, then back from B to N. You must land where you "
                    "started. So the transpose times the matrix is the identity, and the inverse is simply the "
                    "transpose.",
                    cite="M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48)") as t:
            self.seq(t, [(tb.animate(rate_func=smooth).set_value(0), 2.0), (Write(e1), 1.5),
                         (tb.animate(rate_func=smooth).set_value(1), 2.0), (Write(e2), 1.5), (FadeIn(e3), 1.5)])

        txt = VGroup(Text("rows: length one", font_size=32), Text("rows: perpendicular", font_size=32)
                     ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(RIGHT * 3.3 + DOWN * 1.9)
        with self.S("In plain words, the rows are unit vectors, and they are perpendicular to each other. The "
                    "rows are the body axes.",
                    cite="M&C §2.4, p. 27", tone="plain") as t:
            self.seq(t, [(FadeIn(txt[0]), 1.5), (Indicate(VGroup(B[0], B[1]), scale_factor=1.0, color=WHITE), 1.5),
                         (FadeIn(txt[1]), 1.5)])

        w1a = MathTex(r"\cos^2 30^\circ + \cos^2 60^\circ + 0^2", font_size=44)
        w1b = MathTex(r"= 0.75 + 0.25 = 1", font_size=44)
        l1 = Text("row 1 · row 1", font_size=30, color=C1)
        w2 = MathTex(r"(0.87)(-0.50) + (0.50)(0.87) = 0", font_size=44)
        l2 = Text("row 1 · row 2", font_size=30, color=C2)
        col = VGroup(l1, w1a, w1b, l2, w2).arrange(DOWN, buff=0.28).move_to(RIGHT * 3.4 + DOWN * 0.2)
        l2.shift(0.25 * DOWN); w2.shift(0.25 * DOWN)
        if col.get_right()[0] > 6.7:
            col.shift((col.get_right()[0] - 6.7) * LEFT)
        txt2 = ("Check our matrix. Row one dotted with itself gives zero point seven five plus zero point two "
                "five. That is one. Row one dotted with row two gives minus zero point four three plus zero point "
                "four three. That is zero.")
        with self.S(txt2) as t:
            T = self.sent_times(txt2)
            self.seq(t, [([FadeOut(e1), FadeOut(e2), FadeOut(e3), FadeOut(txt)], 0.8), ([FadeIn(l1), Write(w1a)], 1.5)])
            self.at(t, T[1][0])
            self.play(Write(w1b), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(l2), Write(w2), run_time=2.0)

        d1 = MathTex(r"\det A = \pm 1", font_size=56).move_to(RIGHT * 3.3 + UP * 1.6)
        d2 = MathTex(r"\text{attitude: } \det A = +1", font_size=48, color=GREEN).move_to(RIGHT * 3.3 + UP * 0.5)
        with self.S("Test two is the determinant. For an orthogonal matrix it is plus one or minus one, and a "
                    "real attitude has plus one.",
                    cite="M&C §2.4, p. 28; §2.8, p. 40") as t:
            self.seq(t, [([FadeOut(col)], 0.8), (Write(d1), 1.5), (FadeIn(d2), 1.5)])

        with self.S("Time for a quick check. I flip the blue axis upside down. Is this still an attitude matrix?",
                    tone="question") as t:
            self.seq(t, [(flip.animate(rate_func=smooth).set_value(-1), 2.5), (b3.lab.animate.set_opacity(1), 1.0)])
        self.wait(QPAUSE)

        d4 = MathTex(r"\det = -1", font_size=52, color=RED).move_to(RIGHT * 3.3 + DOWN * 0.9)
        d5 = Text("left-handed: not an attitude", font_size=32, color=RED).next_to(d4, DOWN, buff=0.3)
        with self.S("No. The rows still pass test one, but the determinant is now minus one. The frame has "
                    "turned inside out, from right handed to left handed. Attitude matrices never do that.",
                    cite="M&C §2.4, p. 28; §2.5, p. 31; §2.8, p. 40") as t:
            self.seq(t, [(FadeIn(d4), 1.5), (FadeIn(d5), 1.5)])
            self.at(t, t.duration - OVL)
            with self.S("A real attitude matrix has its transpose as its inverse, and a determinant of plus one.",
                        cite="M&C §2.4, pp. 27–28; §2.8, p. 40", tone="key") as t2:
                self.seq(t2, [(Circumscribe(VGroup(d1, d2), color=VEC, stroke_width=5, buff=0.3), 2.0)])

    # ------------------------------------------------------------------
    def ch_order(self):
        h = self.heading("4 · Order matters")
        t1, t2, t3, t4 = [ValueTracker(0) for _ in range(4)]
        vl, vr = View((-3.5, -0.6), 1.8), View((3.5, -0.6), 1.8)
        RL = lambda: R3(t2.get_value() * PI / 2) @ R1(t1.get_value() * PI / 2)
        RR = lambda: R1(t4.get_value() * PI / 2) @ R3(t3.get_value() * PI / 2)
        bn = [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"]
        NL = frame3(vl, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=5)
        NR = frame3(vr, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=5)
        BL = frame3(vl, RL, bn, [C1, C2, C3])
        BR = frame3(vr, RR, bn, [C1, C2, C3])
        tl = Text("axis 1, then axis 3", font_size=32).move_to(LEFT * 3.5 + UP * 2.4)
        tr = Text("axis 3, then axis 1", font_size=32).move_to(RIGHT * 3.5 + UP * 2.4)
        with self.S("Your drone turns ninety degrees about its axis one, then ninety degrees about its new axis "
                    "three. A second drone does the same two turns in the opposite order.") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0), ([FadeIn(NL), FadeIn(BL), FadeIn(tl)], 1.5),
                         ([FadeIn(NR), FadeIn(BR), FadeIn(tr)], 1.5)])

        with self.S("Do they end up facing the same way?", tone="question") as t:
            pass
        self.wait(PAUSE)

        txt = ("Let's watch, one turn at a time. The left drone turns about axis one, and then about axis three. "
               "The right drone turns about axis three, and then about axis one.")
        with self.S(txt) as t:
            T = self.sent_times(txt)
            self.at(t, T[1][0])
            self.seq(t, [(t1.animate(rate_func=smooth).set_value(1), 1.8), (t2.animate(rate_func=smooth).set_value(1), 1.8)])
            self.at(t, T[2][0])
            self.seq(t, [(t3.animate(rate_func=smooth).set_value(1), 1.8), (t4.animate(rate_func=smooth).set_value(1), 1.8)])

        ml = matrix_tex(np.round(R3(PI / 2) @ R1(PI / 2)), decimals=0, font_size=44).move_to(LEFT * 3.5 + DOWN * 2.55)
        mr = matrix_tex(np.round(R1(PI / 2) @ R3(PI / 2)), decimals=0, font_size=44).move_to(RIGHT * 3.5 + DOWN * 2.55)
        ne = MathTex(r"\neq", font_size=72, color=RED).move_to(DOWN * 2.55)
        txt = ("They end up different. Look at the red axis. On the left, it now points along n three. On the "
               "right, it points along n two. The two matrices are different too.")
        with self.S(txt) as t:
            T = self.sent_times(txt)
            self.at(t, T[2][0])
            self.play(Indicate(BL[0].lab, color=C1, scale_factor=1.5), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(BR[0].lab, color=C1, scale_factor=1.5), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(ml), FadeIn(mr), FadeIn(ne), run_time=1.5)

        # chain F -> G -> H (-> K in the quick check)
        names = ["F", "G", "H", "K"]
        xs = [-5.3, -1.77, 1.77, 5.3]
        frames = []
        for x, nm, a in zip(xs, names, [0, 35, 70, 105]):
            vv = View((x - 0.15, 0.35), 1.1)
            R = A_ax(unit([0.2, 0.3, 1]), a * DEGREES)
            fr = frame3(vv, lambda R=R: R, ["", "", ""], [C1, C2, C3], sw=6)
            fr.add(Text(nm, font_size=44).move_to([x, -0.85, 0]))
            frames.append(fr)
        arrows, alabs = [], []
        for k in range(3):
            ar = CurvedArrow(np.array([xs[k] + 0.6, 1.65, 0]), np.array([xs[k + 1] - 0.6, 1.65, 0]), angle=-0.6,
                             color=VEC, stroke_width=5)
            arrows.append(ar)
            alabs.append(MathTex(rf"A_{{{names[k + 1]}{names[k]}}}", font_size=44, color=VEC).next_to(ar, UP, buff=0.1))
        eq = MathTex(r"A_{HF}", "=", r"A_{H", r"G", r"}\,A_{", r"G", r"F}", font_size=64).move_to(DOWN * 2.3)
        with self.S("How do you write a chain of turns? Go from frame F to G, then from G to H. The combined "
                    "matrix is A H G times A G F. The two G's in the middle sit next to each other, and cancel.",
                    cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            self.seq(t, [(self.fade_old(keep=[h]), 0.8), (FadeIn(VGroup(*frames[:3])), 1.5),
                         ([Create(arrows[0]), FadeIn(alabs[0])], 1.5), ([Create(arrows[1]), FadeIn(alabs[1])], 1.5),
                         (Write(eq), 2.0), ([eq[3].animate.set_color(RED), eq[5].animate.set_color(RED)], 1.5)])

        with self.S("In plain words, the newest rotation stands on the left.",
                    cite="M&C §2.4, p. 27, Eq. (2.47)", tone="plain") as t:
            self.seq(t, [(Indicate(VGroup(eq[2], eq[3], eq[4]), color=VEC, scale_factor=1.2), 1.5)])

        with self.S("Time for a quick check. A fourth frame, K, comes after H. Where does A K H go in the chain?",
                    tone="question") as t:
            self.seq(t, [([FadeIn(frames[3]), Create(arrows[2]), FadeIn(alabs[2])], 1.5)])
        self.wait(QPAUSE)

        eq2 = MathTex(r"A_{KF}", "=", r"A_{KH}", r"\,A_{HG}\,A_{GF}", font_size=64).move_to(DOWN * 2.3)
        eq2[2].set_color(VEC)
        with self.S("It goes on the far left. A K F equals A K H times A H G times A G F.",
                    cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            self.seq(t, [(ReplacementTransform(eq, eq2), 2.0), (Indicate(eq2[2], color=VEC, scale_factor=1.3), 1.5)])
            self.at(t, t.duration - OVL)
            with self.S("Chains read right to left, so the newest rotation always stands on the left.",
                        cite="M&C §2.4, p. 27, Eq. (2.47)", tone="key") as t2:
                self.seq(t2, [(Circumscribe(eq2, color=VEC, stroke_width=5, buff=0.3), 2.0)])

    # ------------------------------------------------------------------
    def shadow_axes(self, o, L):
        n1 = flat_arrow(o, o + L * RIGHT, GREYN, 6)
        n2 = flat_arrow(o, o + L * UP, GREYN, 6)
        ln1 = MathTex(r"\mathbf n_1", font_size=48, color=GREYN).next_to(n1.get_end(), RIGHT, buff=0.15)
        ln2 = MathTex(r"\mathbf n_2", font_size=48, color=GREYN).next_to(n2.get_end(), UP, buff=0.15).shift(0.35 * RIGHT)
        n3 = VGroup(Circle(0.16, color=WHITE, stroke_width=4).move_to(o), Dot(o, radius=0.06))
        return VGroup(n1, n2, ln1, ln2, n3)

    def ch_shadows(self):
        h = self.heading("5 · Build a rotation from shadows")
        o = np.array([-4.3, -1.7, 0])
        L = 2.9
        a = ValueTracker(0.001)
        A_ = 30 * DEGREES
        axes = self.shadow_axes(o, L)
        ln3 = Text("axis 3 = out of the screen", font_size=30, color=GREY_B).move_to(np.array([-3.6, -3.3, 0]))

        def bvec(k):
            def f():
                ang = a.get_value() + (0 if k == 1 else PI / 2)
                return flat_arrow(o, o + L * np.array([np.cos(ang), np.sin(ang), 0]), C1 if k == 1 else C2, 8)
            return always_redraw(f)
        b1, b2 = bvec(1), bvec(2)

        def blab(k):
            def f():
                ang = a.get_value() + (0 if k == 1 else PI / 2)
                d = np.array([np.cos(ang), np.sin(ang), 0])
                nrm = np.array([-np.sin(ang), np.cos(ang), 0])
                return MathTex(r"\mathbf b_%d" % k, font_size=48, color=C1 if k == 1 else C2).move_to(
                    o + (L + 0.3) * d + 0.45 * nrm)
            return always_redraw(f)
        lb1, lb2 = blab(1), blab(2)
        arc = always_redraw(lambda: Arc(1.1, 0, a.get_value(), arc_center=o, color=VEC, stroke_width=5))
        la = MathTex("a", font_size=48, color=VEC).move_to(o + 1.45 * np.array([np.cos(A_ / 2), np.sin(A_ / 2), 0]))
        with self.S("You never need to memorize a rotation matrix. Turn frame N by an angle a "
                    "about its third axis, in the positive sense. Axis three points out of the screen, and does "
                    "not change.",
                    cite="M&C §2.9.1, p. 42") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0), ([FadeIn(axes), FadeIn(ln3)], 1.5)])
            self.add(b1, b2, lb1, lb2, arc)
            self.seq(t, [(a.animate(rate_func=smooth).set_value(A_), 3.0), (FadeIn(la), 1.5)])

        c, s = np.cos(A_), np.sin(A_)
        tip1 = o + L * np.array([c, s, 0])
        p1x = DashedLine(tip1, o + L * c * RIGHT, color=C1, stroke_width=4)
        p1y = DashedLine(tip1, o + L * s * UP, color=C1, stroke_width=4)
        seg1x = Line(o, o + L * c * RIGHT, color=C1, stroke_width=12)
        seg1y = Line(o, o + L * s * UP, color=C1, stroke_width=12)
        t1x = MathTex(r"\cos a", font_size=44, color=C1).next_to(seg1x, DOWN, buff=0.25).shift(RIGHT * 0.6)
        t1y = MathTex(r"\sin a", font_size=44, color=C1)
        t1y.move_to(o + np.array([0.2 + t1y.width / 2, L * s - 0.42, 0]))
        M = MathTex(r"R_3(a)=", r"\begin{bmatrix}", r"\;\cos a & \sin a & 0\;", r"\\", r"\;-\sin a & \cos a & 0\;",
                    r"\\", r"\;0 & 0 & 1\;", r"\end{bmatrix}", font_size=48).move_to(RIGHT * 3.25 + DOWN * 0.2)
        row1 = MathTex(r"\cos a \quad \sin a \quad 0", font_size=48, color=C1).move_to(RIGHT * 3.3 + UP * 1.5)
        with self.S("Row one is b one, written in N. So drop b one's shadows. On n one, the shadow is cosine a. "
                    "On n two, it is sine a. Row one reads cosine a, sine a, zero.",
                    cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.seq(t, [([Create(p1x), Create(seg1x)], 1.5), (FadeIn(t1x), 1.0), ([Create(p1y), Create(seg1y)], 1.5),
                         (FadeIn(t1y), 1.0), (FadeIn(row1, shift=0.2 * RIGHT), 1.5)])

        tip2 = o + L * np.array([-s, c, 0])
        p2x = DashedLine(tip2, o + L * (-s) * RIGHT, color=C2, stroke_width=4)
        seg2x = Line(o, o + L * (-s) * RIGHT, color=C2, stroke_width=12)
        p2y = DashedLine(tip2, o + L * c * UP, color=C2, stroke_width=4)
        t2x = MathTex(r"-\sin a", font_size=44, color=C2).next_to(seg2x, DOWN, buff=0.25)
        row2 = MathTex(r"-\sin a \quad \cos a \quad 0", font_size=48, color=C2).next_to(row1, DOWN, buff=0.35)
        with self.S("Now b two. It leans back over n one, so its first shadow is minus sine a. Its second "
                    "shadow is cosine a. That is row two. Row three is simply zero, zero, one.",
                    cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            M[2].set_color(C1); M[4].set_color(C2)
            self.seq(t, [([FadeOut(VGroup(p1x, p1y))], 1.0), ([Create(p2x), Create(seg2x), Create(p2y)], 1.5),
                         (FadeIn(t2x), 1.0), (FadeIn(row2, shift=0.2 * RIGHT), 1.5),
                         ([ReplacementTransform(row1, M[2]), ReplacementTransform(row2, M[4]),
                           FadeIn(VGroup(M[0], M[1], M[3], M[5], M[6], M[7]))], 2.0)])

        mats = [[["1", "0", "0"], ["0", "c", "s"], ["0", "-s", "c"]],
                [["c", "0", "-s"], ["0", "1", "0"], ["s", "0", "c"]],
                [["c", "s", "0"], ["-s", "c", "0"], ["0", "0", "1"]]]
        Mm = VGroup()
        for i, mm in enumerate(mats):
            mat = symmat(mm, 48)
            lab = MathTex(f"R_{i + 1}=", font_size=48).next_to(mat, LEFT, buff=0.15)
            Mm.add(VGroup(lab, mat))
        Mm.arrange(RIGHT, buff=0.6)
        if Mm.width > 12.9:                 # stay inside the frame; 48 * 0.92 = 44 minimum
            Mm.scale(max(12.9 / Mm.width, 0.92))
        Mm.move_to(UP * 0.4)
        EM = [cells(Mm[i][1], 3, 3) for i in range(3)]
        hidden = [EM[1][0][2], EM[1][2][0]]
        for g_ in hidden:
            g_.set_opacity(0)
        qs = VGroup(*[MathTex("?", font_size=48, color=VEC).move_to(g_) for g_ in hidden])
        note = MathTex(r"c=\cos a,\quad s=\sin a", font_size=44, color=GREY_B).next_to(Mm, DOWN, buff=0.6)
        bx1 = SurroundingRectangle(EM[0][1][2], color=VEC, buff=0.07, stroke_width=5)
        bx3 = SurroundingRectangle(EM[2][0][1], color=VEC, buff=0.07, stroke_width=5)
        with self.S("The book writes all three elementary rotations. For axes one and three, the plus sine sits "
                    "above the diagonal.",
                    cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t:
            self.seq(t, [(self.fade_old(keep=[h]), 0.8), ([FadeIn(Mm), FadeIn(qs)], 1.5), (FadeIn(note), 1.0),
                         (Create(bx1), 1.5), (Create(bx3), 1.5)])

        with self.S("Before I fill in axis two, here is a question. Where do you expect its plus sine?",
                    tone="question") as t:
            self.seq(t, [(Indicate(qs, color=VEC, scale_factor=1.3), 1.5)])
        self.wait(PAUSE)

        bx2 = SurroundingRectangle(EM[1][2][0], color=VEC, buff=0.07, stroke_width=5)
        cyc = Text("+sin at (1,2), (2,3), (3,1): a cycle", font_size=32, color=VEC).move_to(note)
        with self.S("It sits below the diagonal, in row three. That is different from axes one and three. The "
                    "positions follow a cycle. One two, two three, three one.",
                    cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t:
            self.seq(t, [([FadeOut(qs)] + [g_.animate.set_opacity(1) for g_ in hidden], 1.5), (Create(bx2), 1.5),
                         (ReplacementTransform(note, cyc), 1.5)])

        # quick check: R3(90 deg), row one
        o2 = np.array([-4.6, -2.2, 0])
        L2 = 2.9
        q = ValueTracker(0.0)
        axes2 = self.shadow_axes(o2, L2)
        qb1 = always_redraw(lambda: flat_arrow(o2, o2 + L2 * np.array([np.cos(q.get_value()), np.sin(q.get_value()), 0]), C1, 8))
        qlb = always_redraw(lambda: MathTex(r"\mathbf b_1", font_size=48, color=C1).move_to(
            o2 + (L2 - 0.5) * np.array([np.cos(q.get_value()), np.sin(q.get_value()), 0])
            + 0.6 * np.array([np.sin(q.get_value()), -np.cos(q.get_value()), 0])))
        qtxt = MathTex(r"R_3(90^\circ)\!:\ \ \text{row 1} = \;?", font_size=52).move_to(RIGHT * 2.6 + UP * 1.0)
        with self.S("Time for a quick check. Turn N by ninety degrees about axis three. What is row one of the new matrix?",
                    tone="question") as t:
            self.seq(t, [(self.fade_old(keep=[h]), 0.8), ([FadeIn(axes2), FadeIn(qb1), FadeIn(qlb)], 1.2),
                         (FadeIn(qtxt), 1.0)])
        self.wait(QPAUSE)

        sx = always_redraw(lambda: Line(o2, o2 + L2 * max(np.cos(q.get_value()), 0.002) * RIGHT, color=C1,
                                        stroke_width=12).set_opacity(0.85))
        sy = always_redraw(lambda: Line(o2, o2 + L2 * max(np.sin(q.get_value()), 0.002) * UP, color=C1,
                                        stroke_width=12).set_opacity(0.85))
        ans = VGroup(MathTex(r"\text{row 1} =", font_size=52), matrix_tex([[0, 1, 0]], decimals=0, font_size=52)
                     ).arrange(RIGHT, buff=0.25).move_to(RIGHT * 2.6 + DOWN * 0.4)
        with self.S("Row one is zero, one, zero. b one now lies along n two. Its shadow on n one is zero, and its "
                    "shadow on n two is one.",
                    cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.add(sx, sy)
            self.seq(t, [(q.animate(rate_func=smooth).set_value(PI / 2), 3.0), (FadeIn(ans), 1.5)])
            self.at(t, t.duration - OVL)
            with self.S("Build any rotation from shadows, because row i is b i, projected onto the N axes.",
                        cite="M&C §2.4, pp. 25–26, Eq. (2.43b)", tone="key") as t2:
                self.seq(t2, [(Circumscribe(ans, color=VEC, stroke_width=5, buff=0.3), 2.0)])

    # ------------------------------------------------------------------
    def ch_euler(self):
        h = self.heading("6 · One axis, one angle")
        v = View((-3.4, -1.0), 2.2, az=35, el=24)
        tb = ValueTracker(0)
        getR = lambda: A_ax(E_TWO, tb.get_value() * TH_TWO)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3, sw=5)
        ghost = frame3(v, lambda: A_TWO, ["", "", ""], [C1, C2, C3], sw=12, opacity=0.3)
        gtxt = Text("faint: the drone after its two turns", font_size=30, color=GREY_B).to_edge(DOWN, buff=0.35).to_edge(LEFT, buff=0.6)
        with self.S("Back to the drone from idea four. It needed two turns to reach its attitude.") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0), (FadeIn(N), 1.2), ([FadeIn(ghost), FadeIn(gtxt)], 1.2)])

        with self.S("Can one single turn about one axis do it?", tone="question") as t:
            pass
        self.wait(PAUSE)

        ev = Vec3(v, lambda: 1.45 * E_TWO, VEC, r"\mathbf e", sw=9, tip=0.3)
        Ae = MathTex(r"A\,\mathbf e = \mathbf e", font_size=64, color=VEC).move_to(RIGHT * 3.4 + UP * 1.6)
        lam = Text("e: eigenvector, eigenvalue 1", font_size=32).next_to(Ae, DOWN, buff=0.4)
        with self.S("Euler's theorem says yes, always. There is an axis, e, that has the same components in both "
                    "frames. So the matrix times e equals e. The axis e is an eigenvector of the matrix, with "
                    "eigenvalue one.",
                    cite="M&C §2.8, pp. 40–41, Eq. (2.100)") as t:
            self.seq(t, [([GrowArrow(ev.arrow), FadeIn(ev.lab)], 1.5), (Write(Ae), 1.5), (FadeIn(lam), 1.5)])
            self.add(ev)

        def trail(i):
            def build():
                tt = tb.get_value()
                pts = [v.p(A_ax(E_TWO, s_ * TH_TWO)[i]) for s_ in np.linspace(0, max(tt, 1e-3), 40)]
                return VMobject(stroke_width=4, color=[C1, C2, C3][i]).set_points_smoothly(pts)
            return always_redraw(build)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3])
        for vec in B:
            vec.lab.set_opacity(0)
        trails = VGroup(*[trail(i) for i in range(3)])
        nums = VGroup(MathTex(r"\mathbf e = \tfrac{1}{\sqrt3}(1,\,-1,\,1)", font_size=48),
                      MathTex(r"\vartheta = 120^\circ", font_size=48)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        nums.move_to(RIGHT * 3.4 + DOWN * 1.2)
        with self.S("Let's compute it for our drone. The axis is one, minus one, one, divided by root three. The "
                    "angle is one hundred twenty degrees. Now watch one single turn about the yellow axis. It lands "
                    "exactly on the faint frame.") as t:
            self.seq(t, [(FadeIn(nums[0]), 1.5), (FadeIn(nums[1]), 1.5), (FadeIn(B), 1.0)])
            self.add(trails)
            self.seq(t, [(tb.animate(rate_func=smooth).set_value(1), 5.0)])

        h2 = self.subhead("6 · One axis, one angle")
        f = MathTex(r"A(\mathbf e,\vartheta)", "=", r"\cos\vartheta\, I_3", r"\;-\;\sin\vartheta\,[\mathbf e\times]",
                    r"\;+\;(1-\cos\vartheta)\,\mathbf e\mathbf e^T", font_size=50).move_to(UP * 0.9)
        with self.S("The book writes this single turn as a formula in the axis and the angle.",
                    cite="M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108)") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h2), 0.6), (Write(f), 2.5)])

        pw = VGroup(Text("along e: nothing changes", font_size=34, color=VEC),
                    Text("around e: everything turns by ϑ", font_size=34)).arrange(DOWN, buff=0.35).move_to(DOWN * 1.2)
        with self.S("In plain words, along the axis nothing changes. Around the axis, everything turns by the "
                    "angle theta.",
                    cite="M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108)", tone="plain") as t:
            self.seq(t, [(FadeIn(pw[0]), 1.5), (FadeIn(pw[1]), 1.5)])

        h3 = self.subhead("6 · Reading the angle back")
        v2 = View((-4.0, -1.0), 1.8, az=35, el=24)
        sw_ = ValueTracker(0)
        getE = lambda: unit([np.cos(sw_.get_value()) * 0.8, np.sin(sw_.get_value()) * 0.8,
                             0.6 + 0.3 * np.sin(2 * sw_.get_value())])
        getR2 = lambda: A_ax(getE(), TH_TWO)
        N2 = frame3(v2, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=5)
        B2 = frame3(v2, getR2, ["", "", ""], [C1, C2, C3])
        e2 = Vec3(v2, lambda: 1.4 * getE(), VEC, r"\mathbf e", sw=8)
        trl = MathTex(r"\mathrm{tr}\,A =", font_size=60).move_to(RIGHT * 2.4 + UP * 1.5)
        anchor = trl.get_right() + 0.3 * RIGHT
        trn = always_redraw(lambda: MathTex(fmt2(np.trace(getR2())), font_size=60, color=VEC)
                            .move_to(anchor, aligned_edge=LEFT))
        sub = Text("angle fixed at 120°, axis moving", font_size=30, color=GREY_B).move_to(RIGHT * 3.1 + UP * 0.5)
        with self.S("Now go backwards. Given the matrix, how do you get the angle? Watch the trace, the sum of "
                    "the diagonal, while the axis swings around. It does not move, because the trace depends only "
                    "on the angle.",
                    cite="M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h3), 0.6),
                         ([FadeIn(N2), FadeIn(B2), FadeIn(e2), FadeIn(trl), FadeIn(trn), FadeIn(sub)], 1.5),
                         (sw_.animate(rate_func=linear).set_value(TAU), 7.0)])

        d1 = MathTex(r"\vartheta = \cos^{-1}\!\big(\, f(\mathrm{tr}\,A)\,\big)", font_size=52).move_to(RIGHT * 3.1 + DOWN * 0.8)
        d2 = Text("derive f yourself: derivation D1", font_size=30, color=VEC).next_to(d1, DOWN, buff=0.35)
        with self.S("The angle is an inverse cosine of a simple function of the trace. Derive that function "
                    "yourself. It is derivation D one.",
                    cite="M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)") as t:
            self.seq(t, [(Write(d1), 1.5), (FadeIn(d2), 1.5)])

        xs, acs, ats = trap_data()
        h4 = self.subhead("6 · The small-angle trap, computed")
        q = MathTex(r"\vartheta = 10^{-8}\ \text{rad}:\quad \cos^{-1}(\dots) = \,?", font_size=52).move_to(UP * 0.3)
        ans = MathTex(r"= 0 \ \text{exactly}", font_size=52, color=RED).next_to(q, DOWN, buff=0.4)
        why = MathTex(r"\cos(10^{-8}) = 1.0 \ \text{in double precision}", font_size=44, color=VEC).next_to(ans, DOWN, buff=0.4)
        txt = ("Here is a trap. Take a tiny angle, ten to the minus eight radians. Build its matrix, then read the "
               "angle back with the inverse cosine. You get zero. Exactly zero. In double precision, the cosine of "
               "ten to the minus eight is exactly one.")
        with self.S(txt) as t:
            T = self.sent_times(txt)
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h4), 0.6), (Write(q), 2.0)])
            self.at(t, T[3][0])
            self.play(FadeIn(ans), run_time=1.2)
            self.at(t, T[5][0])
            self.play(FadeIn(why), run_time=1.2)

        ax = Axes(x_range=[0, 8, 1], y_range=[0, 18, 4], x_length=8.6, y_length=4.6,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_tip": False},
                  tips=False).move_to(UP * 0.1 + LEFT * 0.2)
        xt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=44).next_to(ax.c2p(k + 9, 0), DOWN, buff=0.2)
                      for k in (-9, -7, -5, -3, -1)])
        yt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=44).next_to(ax.c2p(0, k + 17), LEFT, buff=0.2)
                      for k in (-17, -13, -9, -5, -1)])
        xl = Text("true angle (rad)", font_size=30, color=GREY_B).next_to(xt, DOWN, buff=0.15)
        yl = Text("relative error", font_size=30, color=GREY_B).rotate(PI / 2).next_to(yt, LEFT, buff=0.2)
        deco = VGroup(xt, yt, xl, yl)
        red = ax.plot_line_graph(xs + 9, acs + 17, line_color=RED, add_vertex_dots=False, stroke_width=6)
        grn = ax.plot_line_graph(xs + 9, ats + 17, line_color=GREEN, add_vertex_dots=False, stroke_width=6)
        leg = VGroup(Text("inverse cosine", font_size=30, color=RED),
                     Text("arc tangent", font_size=30, color=GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to(ax.c2p(6.3, 15.5))   # empty upper-right corner of the plot
        with self.S("Now the whole picture, for forty random axes. In red, the inverse cosine. As the angle "
                    "shrinks, the error climbs. Below about ten to the minus eight, the answer is exactly zero.") as t:
            self.seq(t, [(self.fade_old(keep=[h4]), 0.8), ([Create(ax), FadeIn(deco)], 1.5),
                         (FadeIn(leg[0]), 1.0), (Create(red, rate_func=linear), 4.0)])

        with self.S("The fix is the two argument arc tangent. Feed it the cosine from the trace, and the sine "
                    "from the antisymmetric part, the matrix minus its transpose. In green, the error stays at "
                    "machine precision all the way down.",
                    cite="M&C §2.9.1, p. 43, Eqs. (2.112), (2.114)") as t:
            self.seq(t, [(FadeIn(leg[1]), 1.0), (Create(grn, rate_func=linear), 4.0)])

        i7 = int(np.argmin(np.abs(xs + 7)))
        vline = DashedLine(ax.c2p(2, 0), ax.c2p(2, 18), color=WHITE, stroke_width=4, dash_length=0.12)
        with self.S("Time for a quick check. Your software must read back an angle of ten to the minus seven radians. Which "
                    "formula do you trust?", tone="question") as t:
            self.seq(t, [(Create(vline), 1.5)])
        self.wait(QPAUSE)

        dr = Dot(ax.c2p(2, acs[i7] + 17), radius=0.12, color=RED)
        dg = Dot(ax.c2p(2, ats[i7] + 17), radius=0.12, color=GREEN)
        tr_ = MathTex(r"\approx 1\%", font_size=44, color=RED).next_to(dr, DL, buff=0.2)
        with self.S("The arc tangent. At ten to the minus seven radians, the inverse cosine is already off by "
                    "about one percent. The arc tangent stays at machine precision.") as t:
            self.seq(t, [(FadeIn(dg, scale=2), 1.0), (Indicate(leg[1], color=GREEN, scale_factor=1.3), 1.5),
                         ([FadeIn(dr, scale=2), FadeIn(tr_)], 1.5)])
            self.at(t, t.duration - OVL)
            with self.S("Every attitude is one turn about one axis, and for small angles you read the angle back "
                        "with the arc tangent.",
                        cite="M&C §2.8, p. 40; §2.9.1, p. 43, Eqs. (2.112), (2.114)", tone="key") as t2:
                self.seq(t2, [(Circumscribe(leg[1], color=VEC, stroke_width=5, buff=0.3), 2.0)])

    # ------------------------------------------------------------------
    def thumbs(self):
        """Six small pictures for the recap montage (3 x 2 grid)."""
        cx, cy = [-4.6, 0.0, 4.6], [1.15, -1.95]
        ctr = [(cx[i % 3], cy[i // 3]) for i in range(6)]
        out = []

        def mini(i, getR, extra=None, scale=1.0, az=25, el=25, names=("", "", "")):
            x, y = ctr[i]
            vv = View((x - 0.2, y - 0.35), scale, az=az, el=el)
            g = VGroup(frame3(vv, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=5))
            if getR is not None:
                g.add(frame3(vv, getR, list(names), [C1, C2, C3], sw=6))
            if extra is not None:
                g.add(extra(vv))
            return g

        def cap(i, mob):
            x, y = ctr[i]
            return mob.move_to([x, y - 1.05, 0])

        # 1: one arrow, two sets of numbers
        g1 = mini(0, None, lambda vv: Vec3(vv, lambda: R_N, VEC, None, sw=8, tip=0.24))
        out.append(VGroup(g1, cap(0, MathTex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", font_size=44))))
        # 2: rows
        g2 = mini(1, lambda: A30)
        out.append(VGroup(g2, cap(1, MathTex(r"\text{row } i = \mathbf b_i \text{ in } N", font_size=44))))
        # 3: two tests
        g3 = mini(2, lambda: A30)
        c3 = VGroup(MathTex(r"A^TA = I", font_size=44), MathTex(r"\det A = +1", font_size=44)).arrange(RIGHT, buff=0.4)
        out.append(VGroup(g3, cap(2, c3)))
        # 4: chains
        x, y = ctr[3]
        g4 = VGroup()
        for k, a in enumerate([0, 45, 90]):
            vv = View((x - 1.3 + 1.3 * k, y - 0.25), 0.55)
            R = A_ax(unit([0.2, 0.3, 1]), a * DEGREES)
            g4.add(frame3(vv, lambda R=R: R, ["", "", ""], [C1, C2, C3], sw=5))
        out.append(VGroup(g4, cap(3, MathTex(r"A_{HF} = A_{HG}\,A_{GF}", font_size=44))))
        # 5: shadows (2-D)
        x, y = ctr[4]
        o = np.array([x - 0.8, y - 0.65, 0])
        Ls = 1.4
        c, s = np.cos(30 * DEGREES), np.sin(30 * DEGREES)
        tip = o + Ls * np.array([c, s, 0])
        g5 = VGroup(flat_arrow(o, o + Ls * RIGHT, GREYN, 5), flat_arrow(o, o + Ls * UP, GREYN, 5),
                    flat_arrow(o, tip, C1, 7),
                    DashedLine(tip, o + Ls * c * RIGHT, color=C1, stroke_width=4),
                    DashedLine(tip, o + Ls * s * UP, color=C1, stroke_width=4))
        out.append(VGroup(g5, cap(4, MathTex(r"\cos a,\ \sin a,\ 0", font_size=44))))
        # 6: one axis, one angle
        g6 = mini(5, lambda: A_TWO, lambda vv: Vec3(vv, lambda: 1.3 * E_TWO, VEC, None, sw=8, tip=0.24),
                  az=35, el=24)
        out.append(VGroup(g6, cap(5, MathTex(r"A\,\mathbf e = \mathbf e", font_size=44))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.seq(t, [(self.fade_old(), 0.8), (FadeIn(h), 1.0)])

        th = self.thumbs()
        txt = ("One arrow has many sets of numbers, and A B N translates them. The rows of A B N are the body "
               "axes in N. An attitude matrix has its transpose as inverse, and determinant plus one. Chains read "
               "right to left. You can build any rotation from shadows. Every attitude is one turn about one axis, "
               "and small angles need the arc tangent.")
        with self.S(txt, cite="M&C §2.4, pp. 25–28; §2.8, p. 40; §2.9.1, p. 43", tone="key") as t:
            T = self.sent_times(txt, "key")
            for k in range(6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("axis_angle_explorer()  ·  gnclab check m01.L1", font_size=32, color=GREY_B)).arrange(DOWN, buff=0.4)
        with self.S("Next, open the lesson notebook and play with the axis angle explorer. Then run the grader. "
                    "See you in lesson two.") as t:
            self.seq(t, [(self.fade_old(), 1.0), (FadeIn(nxt), 1.5)])
        self.play(FadeOut(nxt), run_time=0.5)
