"""m01.L1 - Frames and direction cosine matrices (animated lecture).

Every cited narration block is listed in L1_frames_and_dcms.sources.md.
All 3-D pictures use a small orthographic projection (``View``) so that
labels stay flat and readable on a phone; the camera is a pair of
ValueTrackers (azimuth, elevation) that can move slowly.

Conventions (M&C): passive attitude matrix, r_B = A_BN r_N, the rows of
A_BN are the body axes in N components.
"""

from manim import *
import numpy as np

from gnclab.lecture_anim import LectureScene

GREYN = GREY_B                    # reference frame N
C1, C2, C3 = RED, GREEN, BLUE     # body axes b1, b2, b3
VEC = YELLOW                      # the physical vector / the Euler axis
MT = 48                           # default MathTex size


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


# ----------------------------------------------------------------------------
# orthographic 3-D projection
# ----------------------------------------------------------------------------

class View:
    def __init__(self, origin, scale, az=35, el=22):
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

    def __init__(self, view, getv, color, label=None, size=44, sw=7, tip=0.26, buff=0.33, base=None,
                 loff=(0, 0, 0)):
        super().__init__()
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
        self.arrow.set_z_index(self.view.depth(b0 + 0.6 * v))
        if self.lab is not None:
            u = b - a
            n = np.linalg.norm(u)
            d = u / n if n > 1e-3 else UP
            self.lab.move_to(b + d * self.buff + self.loff)
            self.lab.set_z_index(10)


def frame3(view, getR, names, colors, length=1.0, size=44, sw=7):
    """Three arrows = rows of getR() (axes written in the view's base frame)."""
    return VGroup(*[Vec3(view, (lambda i=i: length * np.asarray(getR())[i]), colors[i],
                         names[i], size=size, sw=sw) for i in range(3)])


def comp_box(view, getv, color, width=3):
    """Dashed lines from the tip of v to its foot in the 1-2 plane and to axes 1 and 2."""
    def build():
        v = np.asarray(getv(), float)
        P, F = view.p(v), view.p([v[0], v[1], 0])
        X, Y = view.p([v[0], 0, 0]), view.p([0, v[1], 0])
        g = VGroup(DashedLine(P, F, color=color, stroke_width=width, dash_length=0.08),
                   DashedLine(F, X, color=color, stroke_width=width, dash_length=0.08),
                   DashedLine(F, Y, color=color, stroke_width=width, dash_length=0.08))
        g.set_z_index(-5)
        return g
    return always_redraw(build)


def arc3(view, a, b, radius, color, t_max=1.0, width=5):
    """Arc between directions a and b (great circle) at the given radius."""
    def build():
        tm = t_max() if callable(t_max) else t_max
        pts = [view.p(radius * slerp(a, b, s)) for s in np.linspace(0, max(tm, 1e-3), 30)]
        m = VMobject(color=color, stroke_width=width).set_points_smoothly(pts)
        m.set_z_index(20)
        return m
    return always_redraw(build)


def col_vec(values, size=44, decimals=2, color=WHITE):
    m = DecimalMatrix([[v] for v in values], element_to_mobject_config={"num_decimal_places": decimals,
                                                                         "font_size": size},
                      v_buff=0.75, bracket_h_buff=0.15)
    m.set_color(color)
    return m


def live_col(getvals, size=44, color=WHITE):
    m = col_vec(getvals(), size=size, color=color)

    def upd(mob):
        for ent, v in zip(mob.get_entries(), getvals()):
            ent.set_value(v)
    m.add_updater(upd)
    return m


# ----------------------------------------------------------------------------
# numerical experiment for the "trap" chapter (computed on screen)
# ----------------------------------------------------------------------------

def trap_data():
    rng = np.random.default_rng(1)
    axes = [unit(v) for v in rng.normal(size=(40, 3))]
    xs = np.arange(-9.0, -0.99, 0.1)
    ang_acos, ang_atan, ax_anti, ax_sym = [], [], [], []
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
        d = 10.0 ** lx
        th = np.pi - d
        ea, eb = [], []
        for e in axes:
            M = A_ax(e, th)
            c = (np.trace(M) - 1) / 2
            v = np.array([M[1, 2] - M[2, 1], M[2, 0] - M[0, 2], M[0, 1] - M[1, 0]])
            e1 = v / (2 * np.sin(th))
            S = 0.5 * (M + M.T) - c * np.eye(3)
            k = int(np.argmax(np.diag(S)))
            e2 = S[:, k] / np.linalg.norm(S[:, k])
            e2 = e2 * np.sign(e2 @ e)
            ea.append(np.linalg.norm(e1 - e))
            eb.append(np.linalg.norm(e2 - e))
        ax_anti.append(np.log10(max(np.median(ea), floor)))
        ax_sym.append(np.log10(max(np.median(eb), floor)))
    return xs, np.array(ang_acos), np.array(ang_atan), np.array(ax_anti), np.array(ax_sym)


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m01.L1"
    title = "Frames and direction cosine matrices"

    # -- helpers ---------------------------------------------------------
    def clear_all(self, rt=0.6):
        self.clear_cite()
        mobs = [m for m in self.mobjects if m is not self._cite_mob]
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=rt)
        for m in list(self.mobjects):
            self.remove(m)

    def construct(self):
        self.intro()
        self.ch_two_frames()
        self.ch_direction_cosines()
        self.ch_properties()
        self.ch_chaining()
        self.ch_passive_active()
        self.ch_elementary()
        self.ch_euler()
        self.ch_axis_angle()
        self.ch_inverse()
        self.ch_trap()
        self.ch_recap()

    # ------------------------------------------------------------------
    def intro(self):
        card = self.title_card("Module 1 · about 11 minutes").to_edge(UP, buff=0.9)
        v0 = View((0.0, -1.9), 1.5)
        t0 = ValueTracker(0)
        e0 = unit([0.3, -0.5, 1.0])
        N0 = frame3(v0, lambda: np.eye(3), ["", "", ""], [GREYN] * 3, sw=5)
        B0 = frame3(v0, lambda: A_ax(e0, t0.get_value()), ["", "", ""], [C1, C2, C3], sw=6)
        with self.say("Welcome to lesson one. Here is a bold claim from Markley and Crassidis: "
                      "attitude determination is basically the study of how to estimate one matrix. That matrix "
                      "takes vectors from a frame fixed in space to a frame fixed in the spacecraft.",
                      cite="M&C §2.8, p. 40") as t:
            self.play(FadeIn(card, shift=0.3 * UP), run_time=min(2, t.remaining))
            self.play(FadeIn(N0), FadeIn(B0), run_time=min(1.5, t.remaining))
            self.play(t0.animate.set_value(70 * DEGREES), run_time=t.remaining, rate_func=smooth)
        for m in (N0, B0):
            m.clear_updaters()
        self.play(FadeOut(card), FadeOut(N0), FadeOut(B0), run_time=0.6)

        v = View((-4.0, -0.6), 2.3)
        tb = ValueTracker(0)
        e = unit([0.3, -0.5, 1.0])
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        B = frame3(v, lambda: A_ax(e, tb.get_value()), [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"],
                   [C1, C2, C3])
        qs = VGroup(Text("What do its nine numbers mean?", font_size=32),
                    Text("Why does the order matter?", font_size=32),
                    Text("Where is the numerical trap?", font_size=32)).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        qs.move_to(RIGHT * 2.6 + UP * 0.2)
        with self.say("In the next eleven minutes we take that matrix apart. What do its nine numbers mean? "
                      "Why does the order matter when you chain two of them? And where does it hide a "
                      "numerical trap? Let's go.") as t:
            T = t.remaining
            self.play(FadeIn(N), FadeIn(B), run_time=0.15 * T)
            self.play(tb.animate.set_value(70 * DEGREES),
                      LaggedStart(*[FadeIn(q, shift=0.2 * RIGHT) for q in qs], lag_ratio=0.6),
                      run_time=0.8 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_two_frames(self):
        h = self.heading("One vector, two frames")
        v = View((-3.3, -0.9), 2.3)
        self.v1 = v
        r = np.array([0.55, 0.85, 0.75])
        tb = ValueTracker(0)
        eB, thB = unit([0.6, -0.5, 0.6]), 60 * DEGREES
        getR = lambda: A_ax(eB, tb.get_value() * thB)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        rv = Vec3(v, lambda: r, VEC, r"\mathbf r", sw=9, tip=0.3)
        with self.say("Here is a reference frame, N, in grey, and a vector in yellow. Think of it as the "
                      "direction to the Sun. The vector has an existence of its own, independent of any frame.",
                      cite="M&C §2.4, p. 25") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(N), run_time=0.3 * T)
            self.play(GrowArrow(rv.arrow), FadeIn(rv.lab), run_time=0.3 * T)
            self.add(rv)

        box = comp_box(v, lambda: r, VEC)
        rN = col_vec(r, color=GREYN).move_to(RIGHT * 2.3 + UP * 0.6)
        lN = MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).next_to(rN, UP, buff=0.3)
        with self.say("To put numbers on it, project it onto the three grey axes. Each component is a dot "
                      "product of one axis with the vector. That column is r in N.",
                      cite="M&C §2.4, p. 25, Eq. (2.41)") as t:
            T = t.remaining
            self.play(Create(box), run_time=0.4 * T)
            self.play(FadeIn(rN), FadeIn(lN), run_time=0.3 * T)

        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3])
        rB = live_col(lambda: getR() @ r, color=C3).move_to(RIGHT * 5.0 + UP * 0.6)
        lB = MathTex(r"\mathbf r_B", font_size=MT, color=C3).next_to(rB, UP, buff=0.3)
        with self.say("Now bring in a second frame: the body frame B, with red, green and blue axes. "
                      "Watch the yellow arrow. It does not move. But in B it has a different triple of numbers.",
                      cite="M&C §2.4, p. 25, Eq. (2.41)") as t:
            T = t.remaining
            self.play(FadeOut(box), FadeIn(B), FadeIn(rB), FadeIn(lB), run_time=0.2 * T)
            self.play(tb.animate.set_value(1), run_time=0.7 * T)

        eq = MathTex(r"\mathbf r_B", "=", r"A_{BN}", r"\,\mathbf r_N", font_size=60).move_to(RIGHT * 3.65 + DOWN * 1.55)
        eq[0].set_color(C3); eq[3].set_color(GREYN)
        rl = MathTex(r"\text{read right to left: } N \to B", font_size=40).next_to(eq, DOWN, buff=0.35)
        with self.say("The attitude matrix, A B N, converts one triple into the other. r in B equals A B N "
                      "times r in N. Read the subscripts from right to left: from N, to B.",
                      cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            T = t.remaining
            self.play(Write(eq), run_time=0.45 * T)
            self.play(FadeIn(rl, shift=0.2 * UP), run_time=0.25 * T)

        note = Text("passive  =  alias", font_size=34, color=VEC).move_to(rl)
        with self.say("The book calls this the passive interpretation, or the alias sense. The vector stays "
                      "fixed. Only the frame that describes it changes. Let the camera turn for a moment, "
                      "and convince yourself that the yellow arrow never moves.",
                      cite="M&C §2.4, p. 26") as t:
            T = t.remaining
            self.play(FadeOut(rl), FadeIn(note), run_time=0.15 * T)
            self.play(v.az.animate.set_value(105 * DEGREES), run_time=0.4 * T, rate_func=smooth)
            self.play(v.az.animate.set_value(35 * DEGREES), run_time=0.4 * T, rate_func=smooth)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_direction_cosines(self):
        h = self.heading("Why \"direction cosines\"?")
        v = View((-4.3, -0.9), 2.2)
        eB, thB = unit([0.6, -0.5, 0.6]), 60 * DEGREES
        Rm = A_ax(eB, thB)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        B = frame3(v, lambda: Rm, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3])
        arc = arc3(v, [1, 0, 0], Rm[0], 0.55, VEC)
        th11 = MathTex(r"\theta_{11}", font_size=44, color=VEC).move_to(v.p(0.75 * slerp([1, 0, 0], Rm[0], 0.5)) + 0.15 * DOWN)
        el = MathTex(r"A_{ij}", "=", r"\mathbf b_i", r"\cdot", r"\mathbf n_j", "=", r"\cos\theta_{ij}",
                     font_size=56).move_to(RIGHT * 3.0 + UP * 1.9)
        el[2].set_color(C1); el[4].set_color(GREYN); el[6].set_color(VEC)
        with self.say("Why the name, direction cosine matrix? Look at one element. Row i, column j, is the "
                      "dot product of body axis b i with reference axis n j. Both have length one, so the "
                      "element is the cosine of the angle between them. Nine elements, nine cosines.",
                      cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(N), FadeIn(B), run_time=0.2 * T)
            self.play(Write(el), run_time=0.35 * T)
            self.play(Create(arc), FadeIn(th11), run_time=0.25 * T)

        M = DecimalMatrix(Rm, element_to_mobject_config={"num_decimal_places": 2, "font_size": 44},
                          h_buff=1.55, v_buff=0.8).move_to(RIGHT * 4.1 + DOWN * 0.75)
        lab = MathTex(r"A_{BN}=", font_size=MT).next_to(M, LEFT, buff=0.2)
        rows = M.get_rows()
        rbox = SurroundingRectangle(rows[0], color=C1, buff=0.12, stroke_width=5)
        b1box = comp_box(v, lambda: Rm[0], C1)
        cap = MathTex(r"\text{row } 1 = \mathbf b_1 \text{ in } N", font_size=44, color=C1).next_to(M, DOWN, buff=0.35)
        with self.say("Now the most useful reading trick. Row one of A B N is the body axis b one, written "
                      "in N components. Rows two and three are b two and b three.",
                      cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            T = t.remaining
            self.play(FadeOut(arc), FadeOut(th11), FadeIn(M), FadeIn(lab), run_time=0.25 * T)
            self.play(Create(rbox), Create(b1box), FadeIn(cap), run_time=0.4 * T)
            self.play(Indicate(B[0].lab, color=C1, scale_factor=1.4), run_time=0.25 * T)

        cols = M.get_columns()
        cbox = SurroundingRectangle(cols[0], color=GREYN, buff=0.12, stroke_width=5)
        cap2 = MathTex(r"\text{column } 1 = \mathbf n_1 \text{ in } B", font_size=44, color=GREYN).move_to(cap)
        with self.say("And the columns? Column j is the reference axis n j, written in B components. "
                      "So, a quick question: where does the body x axis point in inertial space? "
                      "Just read the first row.",
                      cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            T = t.remaining
            self.play(FadeOut(b1box), ReplacementTransform(rbox, cbox), ReplacementTransform(cap, cap2),
                      run_time=0.3 * T)
            self.play(Indicate(N[0].lab, color=WHITE, scale_factor=1.4), run_time=0.2 * T)
            rbox2 = SurroundingRectangle(rows[0], color=C1, buff=0.12, stroke_width=5)
            self.play(ReplacementTransform(cbox, rbox2), run_time=0.25 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_properties(self):
        h = self.heading("Two properties you can always test")
        v = View((-3.4, -0.9), 2.3)
        eB, thB = unit([0.6, -0.5, 0.6]), 60 * DEGREES
        tb = ValueTracker(1)
        flip = ValueTracker(1)
        getR = lambda: A_ax(eB, tb.get_value() * thB)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        B = VGroup(Vec3(v, lambda: getR()[0], C1, r"\mathbf b_1"),
                   Vec3(v, lambda: getR()[1], C2, r"\mathbf b_2"),
                   Vec3(v, lambda: flip.get_value() * getR()[2], C3, r"\mathbf b_3"))
        e1 = MathTex(r"A_{NB}\,A_{BN} = I", font_size=56).move_to(RIGHT * 3.4 + UP * 1.9)
        e2 = MathTex(r"A^T A = I", font_size=56).move_to(RIGHT * 3.4 + UP * 0.8)
        e3 = MathTex(r"A^{-1} = A^T", font_size=56, color=VEC).move_to(RIGHT * 3.4 + DOWN * 0.3)
        with self.say("Go from N to B, and then back from B to N. You must land where you started, so the "
                      "product is the identity. That makes A orthogonal: A transpose A is I. Its inverse is "
                      "simply its transpose.",
                      cite="M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48)") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(N), FadeIn(B), run_time=0.15 * T)
            self.play(tb.animate.set_value(0), Write(e1), run_time=0.3 * T)
            self.play(tb.animate.set_value(1), run_time=0.25 * T)
            self.play(Write(e2), FadeIn(e3), run_time=0.25 * T)

        e4 = MathTex(r"\mathbf x_B\cdot\mathbf y_B = \mathbf x_N\cdot\mathbf y_N", font_size=52).move_to(RIGHT * 3.4 + DOWN * 1.5)
        with self.say("A useful consequence: lengths and angles survive the change of frame. A dot product "
                      "gives the same number in every frame.",
                      cite="M&C §2.4, p. 28, Eq. (2.50)") as t:
            self.play(Write(e4), run_time=0.6 * t.remaining)

        d1 = MathTex(r"\det A = \pm 1", font_size=56).move_to(RIGHT * 3.4 + UP * 1.9)
        d2 = MathTex(r"\text{attitude: } \det A = +1", font_size=52, color=GREEN).move_to(RIGHT * 3.4 + UP * 0.8)
        d3 = Text("SO(3)", font_size=40, color=GREEN).next_to(d2, DOWN, buff=0.35)
        d4 = MathTex(r"\det = -1", font_size=52, color=RED).move_to(RIGHT * 3.4 + DOWN * 1.0)
        d5 = Text("left-handed: never an attitude", font_size=32, color=RED).next_to(d4, DOWN, buff=0.3)
        with self.say("Now the determinant. For an orthogonal matrix it can only be plus one or minus one, and "
                      "attitude matrices are the proper ones, with plus one: the group S O three. Minus one, "
                      "like the axis flip shown here, would turn the frame inside out, from right handed to left handed. "
                      "That is never an attitude.",
                      cite="M&C §2.4, p. 28; §2.8, p. 40; §2.5, p. 31") as t:
            T = t.remaining
            self.play(FadeOut(VGroup(e1, e2, e3, e4)), run_time=0.08 * T)
            self.play(Write(d1), run_time=0.15 * T)
            self.play(FadeIn(d2), FadeIn(d3), run_time=0.2 * T)
            self.play(flip.animate.set_value(-1), run_time=0.2 * T)
            self.play(FadeIn(d4), FadeIn(d5), run_time=0.15 * T)
            self.play(flip.animate.set_value(1), run_time=0.15 * T)
        self.clear_all()

        h2 = self.heading("Nine numbers, three degrees of freedom")
        cells = VGroup(*[Square(1.0, stroke_color=WHITE, stroke_width=4, fill_color=BLUE, fill_opacity=0.35)
                         for _ in range(9)]).arrange_in_grid(3, 3, buff=0.12).move_to(LEFT * 3.2 + DOWN * 0.3)
        n9 = MathTex("9", font_size=72).next_to(cells, RIGHT, buff=0.8)
        line = VGroup(MathTex(r"9", font_size=64), MathTex(r"-\,6", font_size=64, color=RED),
                      MathTex(r"=\,3", font_size=64, color=GREEN)).arrange(RIGHT, buff=0.35).move_to(RIGHT * 3.3 + UP * 0.6)
        sub = Text("six constraints: A Aᵀ is symmetric", font_size=30, color=RED).move_to(RIGHT * 3.3 + DOWN * 0.6)
        sub2 = Text("three independent parameters", font_size=30, color=GREEN).move_to(RIGHT * 3.3 + DOWN * 1.4)
        with self.say("Count the freedom. Nine numbers. Orthogonality gives six scalar constraints, not nine, "
                      "because A A transpose is symmetric. That leaves three independent parameters.",
                      cite="M&C §2.9.1, p. 42") as t:
            T = t.remaining
            self.play(FadeIn(h2), FadeIn(cells), FadeIn(line[0]), run_time=0.2 * T)
            self.play(cells.animate.set_fill(BLUE, 0.12).set_stroke(GREY_D),
                      FadeIn(line[1]), FadeIn(sub), run_time=0.35 * T)
            self.play(FadeIn(line[2]), FadeIn(sub2), run_time=0.3 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_chaining(self):
        h = self.heading("Chaining frames")
        names = ["F", "G", "H"]
        xs = [-4.6, 0.0, 4.6]
        ang = [0, 40, 80]
        groups = VGroup()
        for x, nm, a in zip(xs, names, ang):
            vv = View((x - 0.2, 0.2), 1.35)
            R = A_ax(unit([0.2, 0.3, 1]), a * DEGREES)
            fr = frame3(vv, lambda R=R: R, ["", "", ""], [C1, C2, C3], sw=6)
            fr.add(Text(nm, font_size=44, color=WHITE).move_to([x, -1.1, 0]))
            groups.add(fr)
        ar1 = CurvedArrow(np.array([-3.4, 1.4, 0]), np.array([-1.1, 1.4, 0]), angle=-0.6, color=VEC)
        ar2 = CurvedArrow(np.array([1.2, 1.4, 0]), np.array([3.5, 1.4, 0]), angle=-0.6, color=VEC)
        l1 = MathTex(r"A_{GF}", font_size=44, color=VEC).next_to(ar1, UP, buff=0.1)
        l2 = MathTex(r"A_{HG}", font_size=44, color=VEC).next_to(ar2, UP, buff=0.1)
        eq = MathTex(r"A_{HF}", "=", r"A_{H", r"G", r"}\,A_{", r"G", r"F}", font_size=64).move_to(DOWN * 2.4)
        with self.say("Suppose you go from frame F to frame G, and then from G to H. The combined matrix is "
                      "A H G times A G F. Look at the subscripts: the inner G's touch, and cancel.",
                      cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(groups), run_time=0.2 * T)
            self.play(Create(ar1), FadeIn(l1), run_time=0.15 * T)
            self.play(Create(ar2), FadeIn(l2), run_time=0.15 * T)
            self.play(Write(eq), run_time=0.25 * T)
            self.play(eq[3].animate.set_color(RED), eq[5].animate.set_color(RED), run_time=0.15 * T)

        self.clear_all(0.4)
        h = self.heading("Newest rotation on the left")
        e321 = MathTex(r"A_{321}", "=", r"A(\mathbf e_1,\psi)", r"\,A(\mathbf e_2,\theta)", r"\,A(\mathbf e_3,\phi)",
                       font_size=58).move_to(UP * 0.9)
        e321[4].set_color(GREEN); e321[3].set_color(VEC); e321[2].set_color(RED)
        order = VGroup(Text("1st", font_size=34, color=GREEN).next_to(e321[4], DOWN, buff=0.5),
                       Text("2nd", font_size=34, color=VEC).next_to(e321[3], DOWN, buff=0.5),
                       Text("3rd", font_size=34, color=RED).next_to(e321[2], DOWN, buff=0.5))
        arr = Arrow(e321[4].get_bottom() + DOWN * 1.35 + RIGHT * 0.6, e321[2].get_bottom() + DOWN * 1.35 + LEFT * 0.6,
                    buff=0, color=WHITE, stroke_width=6)
        with self.say("So the newest rotation always stands on the left. In the book's Euler angle "
                      "sequences, like three two one, the first rotation is written on the far right, and the "
                      "last one on the far left.",
                      cite="M&C §2.9.6, p. 52, Eq. (2.152); p. 54, Eq. (2.161); p. 55, Eq. (2.164)") as t:
            T = t.remaining
            self.play(FadeIn(h), Write(e321), run_time=0.35 * T)
            self.play(LaggedStart(*[FadeIn(o, shift=0.2 * UP) for o in order], lag_ratio=0.5), run_time=0.35 * T)
            self.play(GrowArrow(arr), run_time=0.2 * T)
        self.clear_all(0.4)

        h = self.heading("Does the order matter?")
        t1, t2, t3, t4 = [ValueTracker(0) for _ in range(4)]
        vl, vr = View((-3.5, -0.5), 1.8), View((3.5, -0.5), 1.8)
        RL = lambda: R3(t2.get_value() * PI / 2) @ R1(t1.get_value() * PI / 2)
        RR = lambda: R1(t4.get_value() * PI / 2) @ R3(t3.get_value() * PI / 2)
        bn = [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"]
        nn = [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"]
        NL = frame3(vl, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=4)
        NR = frame3(vr, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=4)
        BL = frame3(vl, RL, bn, [C1, C2, C3])
        BR = frame3(vr, RR, bn, [C1, C2, C3])
        tl = MathTex(r"\text{axis 1, then axis 3}", font_size=44).move_to(LEFT * 3.5 + UP * 2.3)
        tr = MathTex(r"\text{axis 3, then axis 1}", font_size=44).move_to(RIGHT * 3.5 + UP * 2.3)
        with self.say("Does the order really matter? Let's compute it. On the left: ninety degrees about "
                      "axis one, then ninety degrees about the new axis three. On the right: the same two "
                      "turns, in the opposite order.") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(NL), FadeIn(NR), FadeIn(BL), FadeIn(BR), FadeIn(tl), FadeIn(tr),
                      run_time=0.15 * T)
            self.play(t1.animate.set_value(1), t3.animate.set_value(1), run_time=0.35 * T)
            self.play(t2.animate.set_value(1), t4.animate.set_value(1), run_time=0.35 * T)

        ml = MathTex(r"\begin{bmatrix}0&0&1\\-1&0&0\\0&-1&0\end{bmatrix}", font_size=44).move_to(LEFT * 3.5 + DOWN * 2.6)
        mr = MathTex(r"\begin{bmatrix}0&1&0\\0&0&1\\1&0&0\end{bmatrix}", font_size=44).move_to(RIGHT * 3.5 + DOWN * 2.6)
        ne = MathTex(r"\neq", font_size=72, color=RED).move_to(DOWN * 2.6)
        with self.say("Two different attitudes. Compare the red axis: on the left it ends up along n three, "
                      "on the right along n two. The products of the two matrices differ, so always keep "
                      "track of the order.") as t:
            T = t.remaining
            self.play(FadeIn(ml), FadeIn(mr), FadeIn(ne), run_time=0.3 * T)
            self.play(Indicate(BL[0].lab, color=C1, scale_factor=1.5), Indicate(BR[0].lab, color=C1, scale_factor=1.5),
                      run_time=0.3 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_passive_active(self):
        h = self.heading("Passive versus active")
        L = 2.3
        th = 30 * DEGREES
        phi = 62 * DEGREES
        oL, oR = np.array([-4.6, -2.0, 0]), np.array([1.9, -2.0, 0])
        a = ValueTracker(0)

        def frame2(o, ang, col1, col2, lab1, lab2):
            d1 = np.array([np.cos(ang), np.sin(ang), 0]); d2 = np.array([-np.sin(ang), np.cos(ang), 0])
            g = VGroup(flat_arrow(o, o + L * d1, col1, 6), flat_arrow(o, o + L * d2, col2, 6))
            if lab1:
                g.add(MathTex(lab1, font_size=44, color=col1).move_to(o + (L + 0.4) * d1),
                      MathTex(lab2, font_size=44, color=col2).move_to(o + (L + 0.4) * d2))
            return g

        # left: alias. vector fixed, frame turns +th
        fixL = frame2(oL, 0, GREY_D, GREY_D, "", "")
        movL = always_redraw(lambda: frame2(oL, a.get_value() * th, C1, C2, r"\mathbf e'_1", r"\mathbf e'_2"))
        xL = flat_arrow(oL, oL + 2.0 * np.array([np.cos(phi), np.sin(phi), 0]), VEC, 8)
        # right: alibi. frame fixed, vector turns -th
        fixR = frame2(oR, 0, C1, C2, r"\mathbf e_1", r"\mathbf e_2")
        xR = always_redraw(lambda: flat_arrow(oR, oR + 2.0 * np.array([np.cos(phi - a.get_value() * th),
                                                                         np.sin(phi - a.get_value() * th), 0]), VEC, 8))
        tL = Text("alias (passive)", font_size=34).move_to(np.array([-3.4, 2.4, 0]))
        tR = Text("alibi (active)", font_size=34).move_to(np.array([3.3, 2.4, 0]))
        sL = Text("frame turns, vector stays", font_size=30, color=GREY_B).next_to(tL, DOWN, buff=0.2)
        sR = Text("frame stays, vector turns", font_size=30, color=GREY_B).next_to(tR, DOWN, buff=0.2)
        with self.say("There is a second way to read a rotation matrix. On the left, the passive or alias "
                      "sense: the frame turns, the vector stays. On the right, the active or alibi sense: "
                      "the frame stays, and the vector moves.",
                      cite="M&C §2.4, p. 26") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(fixL), FadeIn(movL), FadeIn(xL), FadeIn(tL), FadeIn(sL), run_time=0.25 * T)
            self.play(FadeIn(fixR), FadeIn(xR), FadeIn(tR), FadeIn(sR), run_time=0.25 * T)
            self.play(a.animate.set_value(1), run_time=0.4 * T)

        arcL = Arc(0.8, 0, th, arc_center=oL, color=WHITE, stroke_width=5)
        arcR = Arc(1.3, phi - th, th, arc_center=oR, color=WHITE, stroke_width=5)
        lL = MathTex(r"+\theta", font_size=44).move_to(oL + 1.25 * np.array([np.cos(th / 2), np.sin(th / 2), 0]) + 0.1 * DOWN)
        lR = MathTex(r"-\theta", font_size=44).move_to(oR + 1.8 * np.array([np.cos(phi - th / 2), np.sin(phi - th / 2), 0]))
        res = MathTex(r"A^T(\mathbf e,\vartheta) = A(\mathbf e,-\vartheta)", font_size=48, color=VEC).move_to(RIGHT * 4.3 + DOWN * 2.55)
        with self.say("Same size of rotation, opposite sense. Turning the frame forward gives the same "
                      "numbers as turning the vector backward. In matrix terms: the transpose is the "
                      "rotation by minus the angle.",
                      cite="M&C §2.4, p. 26; §2.9.1, p. 43, Eq. (2.111b)") as t:
            T = t.remaining
            self.play(Create(arcL), Create(arcR), FadeIn(lL), FadeIn(lR), run_time=0.35 * T)
            self.play(Write(res), run_time=0.35 * T)
        self.clear_all()

        h = self.heading("Here is the trap")
        warn = VGroup(Text("one sign", font_size=60, color=RED),
                      Text("wrong in flight software", font_size=40),
                      Text("WMAP: star tracker velocity-aberration correction", font_size=30, color=GREY_B))
        warn.arrange(DOWN, buff=0.45).move_to(UP * 0.2)
        with self.say("Here is the trap. Overlooking this sign has caused real errors in flight software. "
                      "The book gives one example: the velocity aberration correction for star tracker "
                      "measurements on the Wilkinson Microwave Anisotropy Probe had the wrong sign. "
                      "Luckily, it was easy to fix.",
                      cite="M&C §2.4, p. 26, footnote 1; Ch. 1, p. 4") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(warn[0], scale=1.3), run_time=0.25 * T)
            self.play(FadeIn(warn[1]), run_time=0.2 * T)
            self.play(FadeIn(warn[2]), run_time=0.2 * T)

        rule = VGroup(Text("This course: passive, like the book.", font_size=36, color=VEC),
                      Text("New library? Test it with a 90° case", font_size=32),
                      Text("that you can draw by hand.", font_size=32)).arrange(DOWN, buff=0.35).move_to(DOWN * 2.0)
        with self.say("This course follows the book and uses the passive sense everywhere. When you pick up "
                      "a new library, test its convention with a ninety degree case that you can draw by hand.",
                      cite="M&C §2.4, p. 26") as t:
            T = t.remaining
            self.play(warn.animate.shift(UP * 0.9), run_time=0.2 * T)
            self.play(FadeIn(rule), run_time=0.3 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_elementary(self):
        h = self.heading("Elementary rotation about axis 3")
        o = np.array([-3.6, -1.6, 0])
        L = 2.9
        a = ValueTracker(0.001)
        A_ = 35 * DEGREES
        n1 = flat_arrow(o, o + L * RIGHT, GREYN, 6)
        n2 = flat_arrow(o, o + L * UP, GREYN, 6)
        ln1 = MathTex(r"\mathbf n_1", font_size=48, color=GREYN).next_to(n1.get_end(), RIGHT, buff=0.15)
        ln2 = MathTex(r"\mathbf n_2", font_size=48, color=GREYN).next_to(n2.get_end(), UP, buff=0.15)
        n3 = VGroup(Circle(0.16, color=WHITE, stroke_width=4).move_to(o), Dot(o, radius=0.06))
        ln3 = MathTex(r"\mathbf n_3 = \mathbf b_3 \text{ (out of the screen)}", font_size=44,
                      color=GREY_B).move_to(np.array([-3.6, -3.25, 0]))

        def bvec(k):
            def f():
                ang = a.get_value() + (0 if k == 1 else PI / 2)
                return flat_arrow(o, o + L * np.array([np.cos(ang), np.sin(ang), 0]), C1 if k == 1 else C2, 8)
            return always_redraw(f)
        b1, b2 = bvec(1), bvec(2)
        lb1 = always_redraw(lambda: MathTex(r"\mathbf b_1", font_size=48, color=C1).move_to(
            o + (L + 0.45) * np.array([np.cos(a.get_value()), np.sin(a.get_value()), 0])))
        lb2 = always_redraw(lambda: MathTex(r"\mathbf b_2", font_size=48, color=C2).move_to(
            o + (L + 0.45) * np.array([-np.sin(a.get_value()), np.cos(a.get_value()), 0])))
        arc = always_redraw(lambda: Arc(1.1, 0, a.get_value(), arc_center=o, color=VEC, stroke_width=5))
        la = MathTex("a", font_size=48, color=VEC).move_to(o + 1.45 * np.array([np.cos(A_ / 2), np.sin(A_ / 2), 0]))
        with self.say("Let's build the simplest attitude matrix by hand. Turn frame N by an angle a about its "
                      "third axis, in the positive, right handed sense. Axis three points out of the screen "
                      "and does not change.",
                      cite="M&C §2.9.1, p. 42") as t:
            T = t.remaining
            self.play(FadeIn(h), GrowArrow(n1), GrowArrow(n2), FadeIn(ln1), FadeIn(ln2), FadeIn(n3), FadeIn(ln3),
                      run_time=0.25 * T)
            self.add(b1, b2, lb1, lb2, arc)
            self.play(a.animate.set_value(A_), run_time=0.45 * T)
            self.play(FadeIn(la), run_time=0.1 * T)

        c, s = np.cos(A_), np.sin(A_)
        tip1 = o + L * np.array([c, s, 0])
        p1x = DashedLine(tip1, o + L * c * RIGHT, color=C1, stroke_width=4)
        p1y = DashedLine(tip1, o + L * s * UP, color=C1, stroke_width=4)
        seg1x = Line(o, o + L * c * RIGHT, color=C1, stroke_width=12)
        seg1y = Line(o, o + L * s * UP, color=C1, stroke_width=12)
        t1x = MathTex(r"\cos a", font_size=44, color=C1).next_to(seg1x, DOWN, buff=0.25).shift(RIGHT * 0.6)
        t1y = MathTex(r"\sin a", font_size=44, color=C1).next_to(seg1y, LEFT, buff=0.15).shift(UP * 0.3)
        M = MathTex(r"R_3(a)=", r"\begin{bmatrix}", r"\cos a & \sin a & 0", r"\\", r"-\sin a & \cos a & 0",
                    r"\\", r"0 & 0 & 1", r"\end{bmatrix}", font_size=48)
        M.move_to(RIGHT * 3.4 + DOWN * 0.2)
        row1 = MathTex(r"\cos a \quad \sin a \quad 0", font_size=48, color=C1).move_to(RIGHT * 3.6 + UP * 1.4)
        with self.say("Project b one onto the grey axes. Its shadow on n one has length cosine a. Its shadow "
                      "on n two has length sine a. Those projections are the first row: cosine a, sine a, zero.",
                      cite="M&C §2.4, p. 25, Eq. (2.43b)") as t:
            T = t.remaining
            self.play(Create(p1x), Create(seg1x), run_time=0.2 * T)
            self.play(FadeIn(t1x), run_time=0.1 * T)
            self.play(Create(p1y), Create(seg1y), run_time=0.2 * T)
            self.play(FadeIn(t1y), run_time=0.1 * T)
            self.play(FadeIn(row1, shift=0.2 * RIGHT), run_time=0.2 * T)

        tip2 = o + L * np.array([-s, c, 0])
        p2x = DashedLine(tip2, o + L * (-s) * RIGHT, color=C2, stroke_width=4)
        seg2x = Line(o, o + L * (-s) * RIGHT, color=C2, stroke_width=12)
        p2y = DashedLine(tip2, o + L * c * UP, color=C2, stroke_width=4)
        t2x = MathTex(r"-\sin a", font_size=44, color=C2).next_to(seg2x, DOWN, buff=0.25)
        row2 = MathTex(r"-\sin a \quad \cos a \quad 0", font_size=48, color=C2).next_to(row1, DOWN, buff=0.35)
        with self.say("Now b two. It leans back over n one, so its first component is minus sine a. Its "
                      "second component is cosine a. That is row two. And row three is simply zero, zero, one.",
                      cite="M&C §2.4, p. 25, Eq. (2.43b)") as t:
            T = t.remaining
            self.play(FadeOut(VGroup(p1x, p1y)), Create(p2x), Create(seg2x), Create(p2y), run_time=0.25 * T)
            self.play(FadeIn(t2x), run_time=0.1 * T)
            self.play(FadeIn(row2, shift=0.2 * RIGHT), run_time=0.2 * T)
            M[2].set_color(C1); M[4].set_color(C2)
            self.play(ReplacementTransform(row1, M[2]), ReplacementTransform(row2, M[4]),
                      FadeIn(VGroup(M[0], M[1], M[3], M[5], M[6], M[7])), run_time=0.3 * T)

        gm = MathTex(r"A_{EI} = R_3(\theta_{\rm GMST})", font_size=44, color=VEC).next_to(M, DOWN, buff=0.5)
        with self.say("This is exactly the book's matrix for a rotation about e three. You meet it in practice: "
                      "going from the geocentric inertial frame to the Earth fixed frame is this matrix, "
                      "with the Greenwich mean sidereal time angle.",
                      cite="M&C §2.9.6, p. 55, Eq. (2.164); §2.6.3, p. 32, Eq. (2.67)") as t:
            T = t.remaining
            self.play(Circumscribe(M, color=VEC), run_time=0.35 * T)
            self.play(FadeIn(gm, shift=0.2 * UP), run_time=0.3 * T)
        self.clear_all()

        h = self.heading("All three elementary rotations")
        mats = [[["1", "0", "0"], ["0", "c", "s"], ["0", "-s", "c"]],
                [["c", "0", "-s"], ["0", "1", "0"], ["s", "0", "c"]],
                [["c", "s", "0"], ["-s", "c", "0"], ["0", "0", "1"]]]
        Mm = VGroup()
        for i, mm in enumerate(mats):
            mat = Matrix(mm, element_to_mobject=MathTex, element_to_mobject_config={"font_size": 48},
                         h_buff=0.9, v_buff=0.75)
            lab = MathTex(f"R_{i + 1}=", font_size=48).next_to(mat, LEFT, buff=0.15)
            Mm.add(VGroup(lab, mat))
        Mm.arrange(RIGHT, buff=0.7).move_to(UP * 0.3)
        note = MathTex(r"c=\cos a,\quad s=\sin a", font_size=44, color=GREY_B).next_to(Mm, DOWN, buff=0.6)
        plus = [(1, 2), (2, 0), (0, 1)]
        boxes = VGroup(*[SurroundingRectangle(Mm[i][1].get_rows()[r][cidx], color=VEC, buff=0.12, stroke_width=5)
                         for i, (r, cidx) in enumerate(plus)])
        cyc = Text("+sin at (1,2), (2,3), (3,1): cyclic", font_size=34, color=VEC).move_to(note)
        with self.say("Here are all three, as the book writes them. Find the plus sine in each: row one column "
                      "two, row two column three, row three column one, a cyclic order. The trap is R two: its "
                      "plus sine sits below the diagonal, so it looks flipped compared with the other two.",
                      cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t:
            T = t.remaining
            self.play(FadeIn(h), LaggedStart(*[FadeIn(m, shift=0.2 * UP) for m in Mm], lag_ratio=0.4),
                      FadeIn(note), run_time=0.25 * T)
            self.play(Create(boxes[2]), run_time=0.1 * T)
            self.play(Create(boxes[0]), run_time=0.1 * T)
            self.play(Create(boxes[1]), FadeOut(note), FadeIn(cyc), run_time=0.15 * T)
            self.play(Circumscribe(Mm[1], color=RED, stroke_width=6), run_time=0.3 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_euler(self):
        h = self.heading("Euler's theorem")
        v = View((-3.2, -1.0), 2.3)
        e = unit([0.35, 0.45, 0.82])
        th = 130 * DEGREES
        tb = ValueTracker(1)
        getR = lambda: A_ax(e, tb.get_value() * th)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3])
        ev = Vec3(v, lambda: 1.45 * e, VEC, r"\mathbf e", sw=9, tip=0.3)
        Ae = MathTex(r"A\,\mathbf e = \mathbf e", font_size=64, color=VEC).move_to(RIGHT * 3.4 + UP * 1.6)
        lam = MathTex(r"\lambda = 1", font_size=56).next_to(Ae, DOWN, buff=0.5)
        with self.say("Take any attitude, however twisted it looks. Euler's theorem says: it is a rotation about "
                      "one fixed axis, e. That axis has the same components in both frames, so A times e equals "
                      "e: an eigenvector of A, with eigenvalue one.",
                      cite="M&C §2.8, pp. 40–41, Eq. (2.100)") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(N), FadeIn(B), run_time=0.2 * T)
            self.play(GrowArrow(ev.arrow), FadeIn(ev.lab), run_time=0.2 * T)
            self.add(ev)
            self.play(Write(Ae), run_time=0.25 * T)
            self.play(FadeIn(lam), run_time=0.15 * T)

        def trail(i):
            def build():
                tt = tb.get_value()
                pts = [v.p(A_ax(e, s * th)[i]) for s in np.linspace(0, max(tt, 1e-3), 40)]
                m = VMobject(stroke_width=3, color=[C1, C2, C3][i]).set_points_smoothly(pts)
                m.set_stroke(opacity=0.8)
                return m
            return always_redraw(build)
        trails = VGroup(*[trail(i) for i in range(3)])
        with self.say("Watch it happen. Start from N, and make one single turn about the yellow axis. Every "
                      "grey axis sweeps along a circle onto its body axis, and the axis itself never moves.") as t:
            T = t.remaining
            self.play(tb.animate.set_value(0), run_time=0.15 * T)
            self.add(trails)
            self.play(tb.animate.set_value(1), run_time=0.6 * T, rate_func=smooth)
            self.play(v.az.animate.set_value(v.az.get_value() + 30 * DEGREES), run_time=0.2 * T)

        ch = MathTex(r"(\lambda-1)\,[\lambda^2+\lambda(1-\mathrm{tr}A)+1]=0", font_size=44).move_to(RIGHT * 3.4 + DOWN * 1.2)
        odd = Text("true in 3-D (odd dimension)", font_size=30, color=GREY_B).next_to(ch, DOWN, buff=0.35)
        with self.say("Why must such an axis exist? For any proper orthogonal three by three matrix, the "
                      "characteristic equation has the factor lambda minus one. So lambda equals one is always "
                      "a root. This works in any odd number of dimensions.",
                      cite="M&C §2.8, p. 41, Eq. (2.104); §2.9.1, pp. 43–44") as t:
            T = t.remaining
            self.play(Write(ch), run_time=0.45 * T)
            self.play(FadeIn(odd), run_time=0.2 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_axis_angle(self):
        h = self.heading("The axis-angle formula")
        v = View((-3.6, -1.6), 2.6, az=40, el=18)
        e = unit([0.0, 0.0, 1.0])
        x = np.array([0.85, 0.15, 0.9])
        par = (x @ e) * e
        perp = x - par
        ang = ValueTracker(0)
        th = 70 * DEGREES

        def xrot():
            return A_ax(e, ang.get_value()) @ x
        ev = Vec3(v, lambda: 1.45 * e, VEC, r"\mathbf e", sw=8)
        xv0 = Vec3(v, lambda: x, GREY_B, r"\mathbf x", sw=6)
        xpar = Vec3(v, lambda: par, BLUE, r"\mathbf x_\parallel", sw=8, buff=0.0, loff=(-0.55, -0.2, 0))
        xperp = Vec3(v, lambda: xrot() - par, RED, r"\mathbf x_\perp", sw=8, base=lambda: par)
        xr = Vec3(v, xrot, GREEN, None, sw=7)
        r = np.linalg.norm(perp)
        circ = always_redraw(lambda: VMobject(color=GREY_B, stroke_width=3).set_points_smoothly(
            [v.p(par + r * np.array([np.cos(s), np.sin(s), 0])) for s in np.linspace(0, TAU, 60)]))
        rs = VGroup(MathTex(r"\mathbf x = \mathbf x_\parallel + \mathbf x_\perp", font_size=56),
                    MathTex(r"\mathbf x_\parallel \text{: unchanged}", font_size=48, color=BLUE),
                    MathTex(r"\mathbf x_\perp \text{: turns by } \vartheta", font_size=48, color=RED)
                    ).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(RIGHT * 3.4 + UP * 0.2)
        alcap = Text("drawn as alibi, like M&C Fig. 2.6", font_size=30, color=GREY_B).move_to(np.array([-3.2, -3.3, 0]))
        with self.say("Where does the formula for A come from? Split any vector into a part along the axis, "
                      "and a part perpendicular to it. The rotation leaves the parallel part alone. It turns "
                      "only the perpendicular part, through the angle theta, around a circle.",
                      cite="M&C §2.9.1, p. 42, Eqs. (2.105)–(2.107)") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(ev), FadeIn(xv0), FadeIn(rs[0]), FadeIn(alcap), run_time=0.2 * T)
            self.play(FadeIn(xpar), FadeIn(xperp), FadeIn(circ), FadeIn(rs[1]), run_time=0.25 * T)
            self.add(xr)
            self.play(ang.animate.set_value(-th), FadeIn(rs[2]), run_time=0.45 * T)

        f = MathTex(r"A(\mathbf e,\vartheta)", "=", r"\cos\vartheta\, I_3", r"\;-\;\sin\vartheta\,[\mathbf e\times]",
                    r"\;+\;(1-\cos\vartheta)\,\mathbf e\mathbf e^T", font_size=50)
        f.move_to(DOWN * 0.2)
        sk = MathTex(r"[\mathbf e\times]=\begin{bmatrix}0&-e_3&e_2\\e_3&0&-e_1\\-e_2&e_1&0\end{bmatrix}",
                     font_size=44).move_to(DOWN * 2.3)
        with self.say("Write that out for every vector, and you get the attitude matrix in terms of axis and "
                      "angle: cosine theta times the identity, minus sine theta times the cross product matrix "
                      "of e, plus one minus cosine theta, times e e transpose.",
                      cite="M&C §2.9.1, p. 42, Eq. (2.108); §2.5, p. 29, Eq. (2.55)") as t:
            T = t.remaining
            self.play(*[FadeOut(m) for m in (ev, xv0, xpar, xperp, xr, circ, rs, alcap)], run_time=0.15 * T)
            self.play(Write(f), run_time=0.5 * T)
            self.play(FadeIn(sk), run_time=0.2 * T)

        box = SurroundingRectangle(f[3], color=RED, buff=0.1, stroke_width=5)
        lab = Text("passive: the frame turns", font_size=32, color=RED).next_to(f, UP, buff=0.6)
        with self.say("Look at that minus sign. The book chooses it so the formula describes the frame "
                      "turning in the positive sense: the passive reading. Flip the angle, and you get the "
                      "transpose. Also notice that adding a full turn, two pi, changes nothing.",
                      cite="M&C §2.9.1, pp. 42–43, Eqs. (2.107), (2.111b)") as t:
            T = t.remaining
            self.play(Create(box), FadeIn(lab), run_time=0.35 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_inverse(self):
        h = self.heading("From the matrix back to axis and angle")
        v = View((-3.4, -0.9), 2.3)
        th = 100 * DEGREES
        s = ValueTracker(0)
        getE = lambda: unit([np.cos(s.get_value()) * 0.8, np.sin(s.get_value()) * 0.8, 0.6 + 0.3 * np.sin(2 * s.get_value())])
        getR = lambda: A_ax(getE(), th)
        N = frame3(v, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=4)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3])
        ev = Vec3(v, lambda: 1.4 * getE(), VEC, r"\mathbf e", sw=8)
        trl = MathTex(r"\mathrm{tr}\,A =", font_size=60).move_to(RIGHT * 2.5 + UP * 1.4)
        trn = DecimalNumber(np.trace(getR()), num_decimal_places=3, font_size=60, color=VEC).next_to(trl, RIGHT, buff=0.25)
        trn.add_updater(lambda m: m.set_value(np.trace(getR())))
        sub = Text("angle fixed at 100°, axis moving", font_size=30, color=GREY_B).move_to(RIGHT * 3.4 + UP * 0.4)
        with self.say("Now go backwards: from a matrix to its axis and angle. First the angle. The trace, the "
                      "sum of the diagonal, depends only on the angle, not on the axis. Let's check it: I "
                      "keep the angle fixed and swing the axis around. The trace does not move.",
                      cite="M&C §2.9.1, p. 43, Eq. (2.112)") as t:
            T = t.remaining
            self.play(FadeIn(h), FadeIn(N), FadeIn(B), FadeIn(ev), FadeIn(trl), FadeIn(trn), FadeIn(sub),
                      run_time=0.2 * T)
            self.play(s.animate.set_value(TAU), run_time=0.75 * T, rate_func=linear)

        d1 = MathTex(r"\mathrm{tr}\,A = f(\vartheta)\ \ \Rightarrow\ \ \vartheta", font_size=52).move_to(RIGHT * 3.4 + DOWN * 0.8)
        d2 = Text("derive f yourself: lesson D1", font_size=32, color=VEC).next_to(d1, DOWN, buff=0.4)
        with self.say("The book gives the closed form, and the angle as an inverse cosine of a simple function of "
                      "the trace. "
                      "Derive that relation yourself first, on paper. It is derivation D one in the lesson.",
                      cite="M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)") as t:
            T = t.remaining
            self.play(Write(d1), run_time=0.4 * T)
            self.play(FadeIn(d2), run_time=0.2 * T)
        self.clear_all()

        h = self.heading("The axis")
        ax = MathTex(r"\mathbf e = \frac{1}{2\sin\vartheta}\begin{bmatrix}A_{23}-A_{32}\\A_{31}-A_{13}\\A_{12}-A_{21}\end{bmatrix}",
                     font_size=56).move_to(UP * 0.4)
        sub = Text("antisymmetric part of A: only the sine term survives", font_size=32, color=GREY_B).next_to(ax, DOWN, buff=0.5)
        with self.say("Then the axis. Subtract A transpose from A. Only the sine term survives. The three "
                      "off-diagonal differences, divided by two sine theta, give e.",
                      cite="M&C §2.9.1, p. 43, Eq. (2.114); §2.5, p. 29") as t:
            T = t.remaining
            self.play(FadeIn(h), Write(ax), run_time=0.55 * T)
            self.play(FadeIn(sub), run_time=0.2 * T)

        c0 = VGroup(MathTex(r"\vartheta = 0", font_size=52, color=VEC),
                    MathTex(r"A = I_3", font_size=48), Text("axis undefined", font_size=32, color=GREY_B)).arrange(DOWN, buff=0.35)
        c1 = VGroup(MathTex(r"\vartheta = 180^\circ", font_size=52, color=VEC),
                    MathTex(r"A + I_3 = 2\,\mathbf e\mathbf e^T", font_size=48),
                    Text("normalize any nonzero\ncolumn; sign free", font_size=32, color=GREY_B, line_spacing=1.2)).arrange(DOWN, buff=0.35)
        VGroup(c0, c1).arrange(RIGHT, buff=1.6).move_to(DOWN * 0.3)
        with self.say("Two special cases. At zero degrees, A is the identity, and the axis is undefined. "
                      "At one hundred eighty degrees, the sine is zero. Then the book normalizes any "
                      "nonzero column of A plus I, which equals two e e transpose. Its sign does not matter there.",
                      cite="M&C §2.9.1, p. 43, Eqs. (2.111c), (2.115)") as t:
            T = t.remaining
            self.play(FadeOut(ax), FadeOut(sub), run_time=0.1 * T)
            self.play(FadeIn(c0, shift=0.2 * UP), run_time=0.25 * T)
            self.play(FadeIn(c1, shift=0.2 * UP), run_time=0.3 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def plot_axes(self, xlabel, ylabel):
        ax = Axes(x_range=[0, 8, 1], y_range=[0, 18, 4], x_length=9.0, y_length=4.9,
                  axis_config={"color": GREY_B, "stroke_width": 3, "include_tip": False},
                  tips=False).move_to(DOWN * 0.45 + LEFT * 0.9)
        xt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=34).next_to(ax.c2p(k + 9, 0), DOWN, buff=0.2)
                      for k in (-9, -7, -5, -3, -1)])
        yt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=34).next_to(ax.c2p(0, k + 17), LEFT, buff=0.2)
                      for k in (-17, -13, -9, -5, -1)])
        xl = Text(xlabel, font_size=30, color=GREY_B).next_to(xt, DOWN, buff=0.15)
        yl = Text(ylabel, font_size=30, color=GREY_B).rotate(PI / 2).next_to(yt, LEFT, buff=0.2)
        return ax, VGroup(xt, yt, xl, yl)

    def ch_trap(self):
        xs, acs, ats, anti, sym = trap_data()
        h = self.heading("The numerical trap, computed")
        ax, deco = self.plot_axes("angle (rad)", "relative error")
        red = ax.plot_line_graph(xs + 9, acs + 17, line_color=RED, add_vertex_dots=False, stroke_width=6)
        grn = ax.plot_line_graph(xs + 9, ats + 17, line_color=GREEN, add_vertex_dots=False, stroke_width=6)
        leg = VGroup(MathTex(r"\arccos", font_size=44, color=RED),
                     MathTex(r"\mathrm{atan2}(\sin,\cos)", font_size=44, color=GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to(RIGHT * 4.9 + UP * 1.9)
        with self.say("The trouble starts close to zero and one eighty. Let's compute it, in double precision, "
                      "for forty random axes. In red, the angle from the inverse cosine of the trace. In green, "
                      "the two argument arc tangent, with the sine from the antisymmetric part.") as t:
            T = t.remaining
            self.play(FadeIn(h), Create(ax), FadeIn(deco), run_time=0.25 * T)
            self.play(FadeIn(leg[0]), Create(red), run_time=0.35 * T, rate_func=linear)
            self.play(FadeIn(leg[1]), Create(grn), run_time=0.3 * T, rate_func=linear)

        # computed annotation points
        i4 = int(np.argmin(abs(xs - (-5))))
        half = Dot(ax.c2p(xs[i4] + 9, acs[i4] + 17), color=WHITE, radius=0.1)
        halft = Text("half the digits gone", font_size=30).next_to(half, LEFT, buff=0.25).shift(DOWN * 0.15)
        z = Rectangle(width=ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0] + 0.3, height=0.5, color=RED, stroke_width=4)
        z.move_to(ax.c2p(0.5, 17))
        zt = Text("returns exactly 0", font_size=30, color=RED).next_to(z, UP, buff=0.15, aligned_edge=LEFT)
        with self.say("Look at the red curve. As the angle shrinks, the error climbs. At ten to the minus five "
                      "radians, about half of the sixteen digits are gone. Below about ten to the minus "
                      "eight, the inverse cosine returns exactly zero. The green curve stays at machine "
                      "precision all the way.") as t:
            T = t.remaining
            self.play(FadeIn(half), FadeIn(halft), run_time=0.3 * T)
            self.play(Create(z), FadeIn(zt), run_time=0.3 * T)

        ex = MathTex(r"\cos(10^{-8}) = 1.0", font_size=48, color=VEC).move_to(ax.c2p(6.4, 14.8))
        ex2 = Text("in double precision", font_size=30, color=VEC).next_to(ex, DOWN, buff=0.2)
        bg = BackgroundRectangle(VGroup(ex, ex2), fill_color=self.camera.background_color, fill_opacity=0.9, buff=0.2)
        with self.say("Why? Near zero, the cosine is flat. In double precision, the cosine of ten to the minus "
                      "eight is exactly one. The whole answer was hiding in bits that were never stored.") as t:
            T = t.remaining
            self.play(FadeIn(bg), Write(ex), FadeIn(ex2), run_time=0.5 * T)
        self.clear_all()

        h = self.heading("And near 180°")
        f = MathTex(r"\tfrac12(A+A^T)-\cos\vartheta\, I_3 = (1-\cos\vartheta)\,\mathbf e\mathbf e^T",
                    font_size=52).move_to(UP * 0.8)
        sub = Text("symmetric part of the axis-angle formula: the sine term drops out", font_size=30,
                   color=GREY_B).next_to(f, DOWN, buff=0.45)
        sub2 = Text("at exactly 180°, this is the book's  A + I = 2eeᵀ", font_size=30, color=GREY_B).next_to(sub, DOWN, buff=0.3)
        with self.say("Now the other end. Take the symmetric part of the axis angle formula. The cross "
                      "product matrix is skew, so the sine term drops out, and what is left is one minus "
                      "cosine theta, times e e transpose. At exactly one eighty, it is the book's A plus I.",
                      cite="M&C §2.9.1, pp. 42–43, Eqs. (2.108), (2.115); §2.5, p. 29") as t:
            T = t.remaining
            self.play(FadeIn(h), Write(f), run_time=0.5 * T)
            self.play(FadeIn(sub), run_time=0.15 * T)
            self.play(FadeIn(sub2), run_time=0.15 * T)
        self.clear_all(0.4)

        h = self.heading("Axis error near 180°, computed")
        ax, deco = self.plot_axes("distance from 180° (rad)", "axis error")
        red = ax.plot_line_graph(xs + 9, anti + 17, line_color=RED, add_vertex_dots=False, stroke_width=6)
        grn = ax.plot_line_graph(xs + 9, sym + 17, line_color=GREEN, add_vertex_dots=False, stroke_width=6)
        leg = VGroup(Text("antisymmetric part", font_size=30, color=RED),
                     Text("symmetric part", font_size=30, color=GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to(RIGHT * 4.9 + UP * 1.9)
        with self.say("Here is the axis error close to one eighty degrees. Red: the axis from the "
                      "antisymmetric part. Green: the axis from the largest column of the symmetric part.") as t:
            T = t.remaining
            self.play(FadeIn(h), Create(ax), FadeIn(deco), run_time=0.25 * T)
            self.play(FadeIn(leg[0]), Create(red), run_time=0.35 * T, rate_func=linear)
            self.play(FadeIn(leg[1]), Create(grn), run_time=0.3 * T, rate_func=linear)

        slope = Text("grows like 1 / distance", font_size=30, color=RED).move_to(ax.c2p(3.2, 12.0))
        with self.say("The red error grows as one over the distance to one eighty, because we divide by a "
                      "sine that goes to zero. The green error stays tiny: there, one minus cosine is close "
                      "to two, its largest value. Near one eighty, use the symmetric part.") as t:
            T = t.remaining
            self.play(FadeIn(slope), red.animate.set_stroke(width=11), run_time=0.4 * T)
            self.play(red.animate.set_stroke(width=6), grn.animate.set_stroke(width=11), run_time=0.3 * T)
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_recap(self):
        h = self.heading("Three things to remember")
        items = VGroup(
            VGroup(Text("1", font_size=48, color=VEC), MathTex(r"\text{rows of } A_{BN} = \text{body axes in } N", font_size=46)),
            VGroup(Text("2", font_size=48, color=VEC), MathTex(r"A_{HF} = A_{HG}A_{GF}:\ \text{newest on the left}", font_size=46)),
            VGroup(Text("3", font_size=48, color=VEC), MathTex(r"\text{one axis, one angle; care near } 0^\circ, 180^\circ", font_size=46)),
        )
        for it in items:
            it.arrange(RIGHT, buff=0.5)
        items.arrange(DOWN, aligned_edge=LEFT, buff=0.7).move_to(DOWN * 0.2)
        with self.say("Three things to remember. One: the rows of A B N are the body axes, written in N. "
                      "Two: chains read right to left, with the newest rotation on the left. Three: every "
                      "rotation is one turn about one axis, and getting that axis and angle back needs care "
                      "near zero and one eighty degrees.",
                      cite="M&C §2.4, pp. 26–27; §2.8, p. 40; §2.9.1, p. 43") as t:
            T = t.remaining
            self.play(FadeIn(h), run_time=0.1 * T)
            for it in items:
                self.play(FadeIn(it, shift=0.2 * RIGHT), run_time=0.25 * T)

        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("axis_angle_explorer()  ·  gnclab check m01.L1", font_size=32, color=GREY_B)).arrange(DOWN, buff=0.4)
        self.clear_cite()
        with self.say("Now open the lesson notebook. Play with the axis angle explorer, then write the lesson "
                      "one functions yourself, and run the grader for Module 1, Lesson 1. See you in lesson two.") as t:
            T = t.remaining
            self.play(FadeOut(items), FadeOut(h), run_time=0.2 * T)
            self.play(FadeIn(nxt), run_time=0.3 * T)
        self.play(FadeOut(nxt), run_time=1.0)
