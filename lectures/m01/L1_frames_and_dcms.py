"""m01.L1 - Frames and direction cosine matrices (animated lecture, v3).

Six ideas, each as: situation -> picture -> name -> formula -> plain words ->
worked numbers -> prediction pause -> takeaway card.

Every cited narration block is listed in L1_frames_and_dcms.sources.md.
3-D pictures use a small orthographic projection (``View``) so that labels
stay flat and readable on a phone.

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
PAUSE = 1.5                       # prediction pause (intended silence)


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
R_N = np.array([0.20, 0.90, 0.80])
assert np.allclose(np.round(A30 @ R_N, 2), [0.62, 0.68, 0.80])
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


def arc3(view, a, b, radius, color, width=5):
    pts = [view.p(radius * slerp(a, b, s)) for s in np.linspace(0, 1, 30)]
    m = VMobject(color=color, stroke_width=width).set_points_smoothly(pts)
    m.set_z_index(20)
    return m


class LiveCol(VGroup):
    """Column vector with live numbers. Fixed width: brackets are sized for '-0.00',
    numbers are right-aligned inside, so nothing ever touches a bracket."""

    def __init__(self, getvals, color=WHITE, size=48, dy=0.72):
        super().__init__()
        self.getvals = getvals
        self.nums = VGroup(*[DecimalNumber(0.0, num_decimal_places=2, font_size=size, color=color)
                             for _ in range(3)])
        w = DecimalNumber(-0.88, num_decimal_places=2, font_size=size).width
        h0 = self.nums[0].height
        pad = 0.18
        tick = 0.14
        top, bot = dy + h0 / 2 + 0.15, -dy - h0 / 2 - 0.15
        xl, xr = -w / 2 - pad - tick, w / 2 + pad + tick
        self.lb = VMobject(color=color, stroke_width=4).set_points_as_corners(
            [[xl + tick, top, 0], [xl, top, 0], [xl, bot, 0], [xl + tick, bot, 0]])
        self.rb = VMobject(color=color, stroke_width=4).set_points_as_corners(
            [[xr - tick, top, 0], [xr, top, 0], [xr, bot, 0], [xr - tick, bot, 0]])
        self.dy, self.pad, self.w = dy, pad + tick, w
        self.add(self.lb, self.rb, self.nums)
        self.add_updater(lambda m: m.refresh())
        self.refresh()

    def refresh(self):
        xr = self.rb.get_right()[0] - self.pad
        yc = (self.lb.get_top()[1] + self.lb.get_bottom()[1]) / 2
        for i, (n, v) in enumerate(zip(self.nums, self.getvals())):
            n.set_value(clean(v))
            n.move_to([xr - n.width / 2, yc + self.dy * (1 - i), 0])


def num_matrix(M, size=44, h_buff=1.5, color=WHITE):
    rows = [[f"{clean(x):.2f}" for x in r] for r in M]
    # bracket_h_buff leaves room for highlight boxes between entries and brackets
    m = Matrix(rows, element_to_mobject=MathTex, element_to_mobject_config={"font_size": size},
               h_buff=h_buff, v_buff=0.75, bracket_h_buff=0.42, element_alignment_corner=RIGHT)
    m.set_color(color)
    return m


def card(text):
    t = MarkupText(text, font_size=36, color=WHITE, line_spacing=1.2)
    if t.width > 11.5:
        t.scale_to_fit_width(11.5)
    k = Text("Takeaway", font_size=30, color=VEC)
    box = RoundedRectangle(corner_radius=0.25, width=max(t.width, k.width) + 1.2, height=t.height + 1.6,
                           stroke_color=VEC, stroke_width=5, fill_color=BLACK, fill_opacity=0.35)
    k.next_to(box.get_top(), DOWN, buff=0.3)
    t.next_to(k, DOWN, buff=0.3)
    return VGroup(box, k, t)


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

    def clear_all(self, rt=0.4):
        self.clear_cite()
        mobs = self.content()
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=rt)
        for m in list(self.mobjects):
            self.remove(m)

    def seq(self, t, steps):
        """Play steps [(anims, seconds), ...] one after another inside a say clip.
        Durations shrink only if the clip is too short (warned on stdout)."""
        total = sum(d for _, d in steps)
        room = t.remaining - 0.05
        k = min(1.0, room / total) if total > 0 else 1.0
        if k < 0.999:
            print(f"[seq] {self.title}: squeezed by {k:.2f} (need {total:.1f} s, have {room:.1f} s)")
        for anims, d in steps:
            anims = anims if isinstance(anims, (list, tuple)) else [anims]
            self.play(*anims, run_time=max(0.3, d * k))

    def show_card(self, t, text, fade_rest=True):
        c = card(text)
        steps = []
        if fade_rest:
            mobs = self.content()
            for m in mobs:
                m.clear_updaters()
            steps.append(([FadeOut(m) for m in mobs], 1.0))
        steps.append((FadeIn(c, scale=0.95), 1.5))
        self.seq(t, steps)
        return c

    def construct(self):
        self.intro()
        self.ch_two_frames()
        self.ch_rows()
        self.ch_tests()
        self.ch_order()
        self.ch_shadows()
        self.ch_euler()
        self.ch_recap()

    # ------------------------------------------------------------------
    def intro(self):
        card_ = self.title_card("Module 1 · about 10 minutes").to_edge(UP, buff=0.9)
        v0 = View((0.0, -1.9), 1.5)
        t0 = ValueTracker(0)
        e0 = unit([0.3, -0.5, 1.0])
        N0 = frame3(v0, lambda: np.eye(3), ["", "", ""], [GREYN] * 3, sw=5)
        B0 = frame3(v0, lambda: A_ax(e0, t0.get_value()), ["", "", ""], [C1, C2, C3], sw=6)
        with self.say("Welcome to lesson one. Markley and Crassidis put it plainly: attitude determination is "
                      "basically about estimating one matrix. It turns vectors from a frame fixed in space into a "
                      "frame fixed in the spacecraft. Today we take that matrix apart, one idea at a time.",
                      cite="M&C §2.8, p. 40") as t:
            self.seq(t, [(FadeIn(card_, shift=0.3 * UP), 1.5), ([FadeIn(N0), FadeIn(B0)], 1.5),
                         (t0.animate(rate_func=smooth).set_value(70 * DEGREES), 6.0)])
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_two_frames(self):
        h = self.heading("1 · One arrow, two sets of numbers")
        v = View((-3.7, -0.9), 2.35)
        tb = ValueTracker(0)
        getR = lambda: R3(tb.get_value() * 30 * DEGREES)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3)
        rv = Vec3(v, lambda: R_N, VEC, r"\mathbf r", sw=9, tip=0.3, loff=(0.15, 0.1, 0))
        with self.say("Picture this. The yellow arrow points from your spacecraft to the Sun. What are its three "
                      "numbers? Honestly, that depends on whose axes you use. The arrow itself exists on its own, "
                      "without any frame.",
                      cite="M&C §2.4, p. 25") as t:
            self.seq(t, [(FadeIn(h), 1.0), (FadeIn(N), 1.5), ([GrowArrow(rv.arrow), FadeIn(rv.lab)], 1.5)])
            self.add(rv)

        box = comp_box(v, lambda: R_N, VEC)
        rN = LiveCol(lambda: R_N, color=GREYN).move_to(RIGHT * 2.0 + UP * 0.5)
        lN = MathTex(r"\mathbf r_N", font_size=MT, color=GREYN).next_to(rN, UP, buff=0.3)
        with self.say("Take the grey frame, N. Drop the arrow's shadow onto each grey axis. Those three shadows "
                      "are its components in N: zero point two, zero point nine, and zero point eight.",
                      cite="M&C §2.4, p. 25, Eq. (2.41)") as t:
            self.seq(t, [(Create(box), 2.0), ([FadeIn(rN), FadeIn(lN)], 1.5)])

        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", ""], [C1, C2, C3],
                   loffs=[(0.1, -0.1, 0), (0.1, 0.25, 0), (0, 0, 0)])
        for vec in B[:2]:
            vec.lab.set_opacity(0)
        n3lab = MathTex(r"\mathbf n_3{=}\mathbf b_3", font_size=44, color=GREYN)
        with self.say("Now a second frame arrives: the body frame, B. It will turn thirty degrees about the "
                      "vertical axis. Before I turn it, predict: does the yellow arrow move?") as t:
            self.seq(t, [(FadeOut(box), 1.0), (FadeIn(B), 1.5)])
        self.wait(PAUSE)

        rB = LiveCol(lambda: getR() @ R_N, color=C3).move_to(RIGHT * 4.6 + UP * 0.5)
        lB = MathTex(r"\mathbf r_B", font_size=MT, color=C3).next_to(rB, UP, buff=0.3)
        with self.say("Here it turns. Watch the arrow: it stays exactly where it was. Only the numbers change. "
                      "The book calls this the passive view: a fixed vector, described in a new frame.",
                      cite="M&C §2.4, p. 26") as t:
            n3lab.move_to(N[2].lab.get_center())
            self.seq(t, [([FadeIn(rB), FadeIn(lB)], 1.5),
                         (tb.animate(rate_func=smooth).set_value(1), 4.0),
                         ([B[0].lab.animate.set_opacity(1), B[1].lab.animate.set_opacity(1)], 1.5),
                         (Transform(N[2].lab, n3lab), 1.5)])

        eq = MathTex(r"\mathbf r_B", "=", r"A_{BN}", r"\,\mathbf r_N", font_size=60).move_to(RIGHT * 3.3 + DOWN * 1.9)
        eq[0].set_color(C3); eq[3].set_color(GREYN)
        rl = Text("read right to left: from N to B", font_size=30, color=GREY_B).next_to(eq, DOWN, buff=0.3)
        with self.say("The matrix that converts the numbers is the attitude matrix, A B N. r in B equals A B N "
                      "times r in N. Read the subscripts from right to left: it takes you from N, to B.",
                      cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            self.seq(t, [(Write(eq), 2.5), (FadeIn(rl), 1.5)])

        # worked example: full-width computation
        Am = num_matrix(A30)
        rn = num_matrix(R_N.reshape(3, 1), color=GREYN, h_buff=1.2)
        rb = num_matrix((A30 @ R_N).reshape(3, 1), color=C3, h_buff=1.2)
        eqs = VGroup(Am, MathTex(r"\cdot", font_size=60), rn, MathTex("=", font_size=60), rb).arrange(RIGHT, buff=0.35)
        labs = VGroup(MathTex(r"A_{BN}", font_size=44).next_to(Am, UP, buff=0.25),
                      MathTex(r"\mathbf r_N", font_size=44, color=GREYN).next_to(rn, UP, buff=0.25),
                      MathTex(r"\mathbf r_B", font_size=44, color=C3).next_to(rb, UP, buff=0.25))
        grp = VGroup(eqs, labs).move_to(DOWN * 0.3)
        rb_entries = rb.get_entries()
        for e_ in rb_entries:
            e_.set_opacity(0)
        hl = [SurroundingRectangle(Am.get_rows()[i], color=VEC, buff=0.18, stroke_width=4) for i in range(3)]
        with self.say("Let's check it with real numbers. Row one of A, times r in N, gives zero point six two. Row "
                      "two gives zero point six eight. Row three gives zero point eight. Those are exactly the numbers "
                      "we saw in B. So here is the first takeaway. One arrow can have many sets of numbers. The "
                      "attitude matrix translates the N numbers into B numbers.",
                      cite="M&C §2.8, p. 40, Eq. (2.99)") as t:
            mobs = self.content()
            for m in mobs:
                m.clear_updaters()
            self.seq(t, [([FadeOut(m) for m in mobs if m is not h], 1.0), (FadeIn(grp), 1.5),
                         ([Create(hl[0]), rb_entries[0].animate.set_opacity(1)], 1.5),
                         ([ReplacementTransform(hl[0], hl[1]), rb_entries[1].animate.set_opacity(1)], 1.5),
                         ([ReplacementTransform(hl[1], hl[2]), rb_entries[2].animate.set_opacity(1)], 1.5)])
            self.show_card(t, "One arrow, many sets of numbers.\nA<sub>BN</sub> turns N numbers into B numbers.")
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_rows(self):
        h = self.heading("2 · What the rows mean")
        v = View((-3.9, -1.3), 2.7)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3{=}\mathbf b_3"], [GREYN] * 3)
        B = frame3(v, lambda: A30, [r"\mathbf b_1", r"\mathbf b_2", ""], [C1, C2, C3],
                   loffs=[(0.1, -0.1, 0), (0.1, 0.25, 0), (0, 0, 0)])
        Am = num_matrix(A30, h_buff=1.65).move_to(RIGHT * 3.55 + DOWN * 0.4)
        lab = MathTex(r"A_{BN}=", font_size=MT).next_to(Am, LEFT, buff=0.2)
        e11 = Am.get_entries()[0]
        arc = arc3(v, [1, 0, 0], A30[0], 0.75, VEC)
        ang = MathTex(r"30^\circ", font_size=44, color=VEC).move_to(v.p(1.0 * slerp([1, 0, 0], A30[0], 0.5)) + 0.45 * DOWN + 0.35 * LEFT)
        cosl = MathTex(r"=\cos 30^\circ", font_size=44, color=VEC).next_to(Am, DOWN, buff=0.45).align_to(Am, LEFT)
        with self.say("Next situation. Someone hands you this matrix and asks: where does the body x axis point? "
                      "Start with one entry. Row one, column one, is the dot product of b one with n one. Both have "
                      "length one, so the entry is the cosine of the angle between them. That is why it is called a "
                      "direction cosine matrix.",
                      cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.seq(t, [(FadeIn(h), 1.0), ([FadeIn(Am), FadeIn(lab)], 1.5), ([FadeIn(N), FadeIn(B)], 1.5),
                         (Indicate(e11, color=VEC, scale_factor=1.3), 1.5), ([Create(arc), FadeIn(ang)], 1.5),
                         (FadeIn(cosl), 1.5)])

        row1 = SurroundingRectangle(Am.get_rows()[0], color=C1, buff=0.17, stroke_width=5)
        b1box = comp_box(v, lambda: A30[0], C1)
        cap = MathTex(r"\text{row 1} = \mathbf b_1 \text{ in } N", font_size=44, color=C1).move_to(cosl, aligned_edge=LEFT)
        with self.say("Now read the whole first row. It holds the cosines of b one with n one, n two and n three. In "
                      "other words: row one is the body axis b one, written in N components. Check it on the picture. "
                      "b one is thirty degrees from n one: cosine, zero point eight seven. Sixty degrees from n two: "
                      "zero point five. Ninety degrees from n three: zero.",
                      cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            self.seq(t, [([FadeOut(arc), FadeOut(ang)], 1.0), (Create(row1), 1.5), (Create(b1box), 2.0),
                         (ReplacementTransform(cosl, cap), 1.5)])
            cosrow = VGroup(*[MathTex(rf"\cos {d}^\circ", font_size=44, color=VEC) for d in (30, 60, 90)])
            for k, cm in enumerate(cosrow):
                cm.move_to([Am.get_columns()[k].get_center()[0], Am.get_top()[1] + 0.45, 0])
            self.seq(t, [(FadeIn(cosrow[0]), 2.0), (FadeIn(cosrow[1]), 2.0), (FadeIn(cosrow[2]), 2.0)])

        with self.say("Your turn. If the rows are the body axes in N, what do the columns hold?") as t:
            self.seq(t, [(FadeOut(cosrow), 1.0)])
        self.wait(PAUSE)

        col1 = SurroundingRectangle(Am.get_columns()[0], color=WHITE, buff=0.17, stroke_width=5)
        cap2 = MathTex(r"\text{column 1} = \mathbf n_1 \text{ in } B", font_size=44).move_to(cap, aligned_edge=LEFT)
        with self.say("The columns are the reference axes, written in B components. Column one is n one, as seen from "
                      "the body. Takeaway two. Rows of A B N are the body axes in N. Columns are the reference axes in "
                      "B.",
                      cite="M&C §2.4, pp. 26–27, Eqs. (2.44)–(2.45)") as t:
            b1box.clear_updaters()
            self.seq(t, [([FadeOut(b1box), ReplacementTransform(row1, col1)], 1.5), (ReplacementTransform(cap, cap2), 1.5),
                         (Indicate(N[0].lab, color=WHITE, scale_factor=1.4), 1.5)])
            self.show_card(t, "Rows of A<sub>BN</sub> = body axes in N.\nColumns = reference axes in B.")
        self.clear_all()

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
        e1 = MathTex(r"A_{NB}\,A_{BN} = I", font_size=56).move_to(RIGHT * 3.3 + UP * 1.7)
        e2 = MathTex(r"A^T A = I", font_size=56).move_to(RIGHT * 3.3 + UP * 0.6)
        e3 = MathTex(r"A^{-1} = A^T", font_size=56, color=VEC).move_to(RIGHT * 3.3 + DOWN * 0.5)
        with self.say("A practical worry. A number got corrupted on its way to you. How do you check that a matrix "
                      "is still a real attitude matrix? Test one: go from N to B, then back from B to N. You must "
                      "land where you started. So A transpose times A is the identity, and the inverse is simply "
                      "the transpose.",
                      cite="M&C §2.4, pp. 26–27, Eqs. (2.44), (2.48)") as t:
            self.seq(t, [(FadeIn(h), 1.0), ([FadeIn(N), FadeIn(B)], 1.5),
                         (tb.animate(rate_func=smooth).set_value(0), 2.0), (Write(e1), 1.5),
                         (tb.animate(rate_func=smooth).set_value(1), 2.0), (Write(e2), 1.5), (FadeIn(e3), 1.5)])

        txt = VGroup(Text("rows: length one", font_size=32), Text("rows: perpendicular", font_size=32)
                     ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(RIGHT * 3.3 + DOWN * 1.9)
        with self.say("In plain words: the rows are unit vectors, and they are perpendicular to each other. Of course "
                      "they are. The rows are the body axes. Check our matrix. Row one dotted with itself: zero point "
                      "seven five, plus zero point two five. That is one. Row one dotted with row two: minus zero "
                      "point four three, plus zero point four three. That is zero.",
                      cite="M&C §2.4, p. 27") as t:
            self.seq(t, [(FadeIn(txt[0]), 1.5), (Indicate(VGroup(B[0], B[1]), scale_factor=1.0, color=WHITE), 1.5),
                         (FadeIn(txt[1]), 1.5)])

            w1 = MathTex(r"\cos^2 30^\circ + \cos^2 60^\circ + 0^2 = 0.75 + 0.25 = 1", font_size=38)
            if w1.width > 6.4:
                w1.scale_to_fit_width(6.4)
            w1.move_to(RIGHT * 3.4 + UP * 0.9)
            w2 = MathTex(r"(0.87)(-0.50) + (0.50)(0.87) = 0", font_size=44).move_to(RIGHT * 3.0 + DOWN * 0.6)
            l1 = Text("row 1 · row 1", font_size=30, color=C1).next_to(w1, UP, buff=0.2)
            l2 = Text("row 1 · row 2", font_size=30, color=C2).next_to(w2, UP, buff=0.2)
            self.seq(t, [([FadeOut(e1), FadeOut(e2), FadeOut(e3), FadeOut(txt)], 1.0),
                         ([FadeIn(l1), Write(w1)], 2.5), ([FadeIn(l2), Write(w2)], 2.5)])

        d1 = MathTex(r"\det A = \pm 1", font_size=56).move_to(RIGHT * 3.3 + UP * 1.6)
        d2 = MathTex(r"\text{attitude: } \det A = +1", font_size=48, color=GREEN).move_to(RIGHT * 3.3 + UP * 0.5)
        with self.say("Test two is the determinant. For an orthogonal matrix it is plus one or minus one, and a real "
                      "attitude has plus one. Now I flip the blue axis upside down. The rows still have length one, "
                      "and they are still perpendicular. Is this still an attitude?",
                      cite="M&C §2.4, p. 28; §2.8, p. 40") as t:
            self.seq(t, [([FadeOut(w1), FadeOut(w2), FadeOut(l1), FadeOut(l2)], 1.0), (Write(d1), 1.5),
                         (FadeIn(d2), 1.5), (flip.animate(rate_func=smooth).set_value(-1), 2.5),
                         (b3.lab.animate.set_opacity(1), 1.0)])
        self.wait(PAUSE)

        d4 = MathTex(r"\det = -1", font_size=52, color=RED).move_to(RIGHT * 3.3 + DOWN * 0.9)
        d5 = Text("left-handed: not an attitude", font_size=32, color=RED).next_to(d4, DOWN, buff=0.3)
        with self.say("No. The determinant is now minus one. The frame has turned inside out, from right handed to "
                      "left handed. Attitude matrices never do that. Takeaway three: two tests. A transpose A equals "
                      "the identity, and the determinant is plus one.",
                      cite="M&C §2.5, p. 31; §2.8, p. 40; §2.4, pp. 27–28") as t:
            self.seq(t, [(FadeIn(d4), 1.5), (FadeIn(d5), 1.5)])
            self.show_card(t, "Two tests: AᵀA = I and det A = +1.")
        self.clear_all()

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
        with self.say("Your drone turns ninety degrees about its axis one, then ninety degrees about its new axis "
                      "three. A second drone does the same two turns in the opposite order. Do they end up facing "
                      "the same way?") as t:
            self.seq(t, [(FadeIn(h), 1.0), ([FadeIn(NL), FadeIn(BL), FadeIn(tl)], 1.5),
                         ([FadeIn(NR), FadeIn(BR), FadeIn(tr)], 1.5)])
        self.wait(PAUSE)

        with self.say("Let's watch, one turn at a time. Left drone: axis one, then axis three. Right drone: axis "
                      "three, then axis one. Different. Look at the red axis. On the left it now points along n three. "
                      "On the right, along n two. The two matrices are different too.") as t:
            self.seq(t, [(t1.animate(rate_func=smooth).set_value(1), 2.0), (t2.animate(rate_func=smooth).set_value(1), 2.0),
                         (t3.animate(rate_func=smooth).set_value(1), 2.0), (t4.animate(rate_func=smooth).set_value(1), 2.0)])

            ml = MathTex(r"\begin{bmatrix}0&0&1\\-1&0&0\\0&-1&0\end{bmatrix}", font_size=44).move_to(LEFT * 3.5 + DOWN * 2.55)
            mr = MathTex(r"\begin{bmatrix}0&1&0\\0&0&1\\1&0&0\end{bmatrix}", font_size=44).move_to(RIGHT * 3.5 + DOWN * 2.55)
            ne = MathTex(r"\neq", font_size=72, color=RED).move_to(DOWN * 2.55)
            self.seq(t, [(Indicate(BL[0].lab, color=C1, scale_factor=1.5), 1.5),
                         (Indicate(BR[0].lab, color=C1, scale_factor=1.5), 1.5),
                         ([FadeIn(ml), FadeIn(mr), FadeIn(ne)], 1.5)])
        self.clear_all(0.4)

        h = self.subhead("4 · Order matters")
        names = ["F", "G", "H"]
        xs = [-4.6, 0.0, 4.6]
        groups = VGroup()
        for x, nm, a in zip(xs, names, [0, 40, 80]):
            vv = View((x - 0.2, 0.4), 1.3)
            R = A_ax(unit([0.2, 0.3, 1]), a * DEGREES)
            fr = frame3(vv, lambda R=R: R, ["", "", ""], [C1, C2, C3], sw=6)
            fr.add(Text(nm, font_size=44).move_to([x, -0.9, 0]))
            groups.add(fr)
        ar1 = CurvedArrow(np.array([-3.4, 1.6, 0]), np.array([-1.1, 1.6, 0]), angle=-0.6, color=VEC, stroke_width=5)
        ar2 = CurvedArrow(np.array([1.2, 1.6, 0]), np.array([3.5, 1.6, 0]), angle=-0.6, color=VEC, stroke_width=5)
        l1 = MathTex(r"A_{GF}", font_size=44, color=VEC).next_to(ar1, UP, buff=0.1)
        l2 = MathTex(r"A_{HG}", font_size=44, color=VEC).next_to(ar2, UP, buff=0.1)
        eq = MathTex(r"A_{HF}", "=", r"A_{H", r"G", r"}\,A_{", r"G", r"F}", font_size=64).move_to(DOWN * 2.3)
        with self.say("So how do you write a chain? Go from frame F to G, then from G to H. The combined matrix is A H "
                      "G times A G F. The inner G's sit next to each other, and cancel. In plain words: the newest "
                      "rotation stands on the left. Takeaway four: chains read right to left. The newest rotation "
                      "stands on the left.",
                      cite="M&C §2.4, p. 27, Eq. (2.47)") as t:
            self.seq(t, [([FadeIn(h), FadeIn(groups)], 1.5), ([Create(ar1), FadeIn(l1)], 1.5), ([Create(ar2), FadeIn(l2)], 1.5),
                         (Write(eq), 2.0), ([eq[3].animate.set_color(RED), eq[5].animate.set_color(RED)], 1.5)])
            self.show_card(t, "Chains read right to left:\nthe newest rotation stands on the left.")
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_shadows(self):
        h = self.heading("5 · Build a rotation from shadows")
        o = np.array([-4.3, -1.7, 0])
        L = 2.9
        a = ValueTracker(0.001)
        A_ = 30 * DEGREES
        n1 = flat_arrow(o, o + L * RIGHT, GREYN, 6)
        n2 = flat_arrow(o, o + L * UP, GREYN, 6)
        ln1 = MathTex(r"\mathbf n_1", font_size=48, color=GREYN).next_to(n1.get_end(), RIGHT, buff=0.15)
        ln2 = MathTex(r"\mathbf n_2", font_size=48, color=GREYN).next_to(n2.get_end(), UP, buff=0.15).shift(0.35 * RIGHT)
        n3 = VGroup(Circle(0.16, color=WHITE, stroke_width=4).move_to(o), Dot(o, radius=0.06))
        ln3 = Text("axis 3 = out of the screen", font_size=30, color=GREY_B).move_to(np.array([-3.6, -3.3, 0]))

        def bvec(k):
            def f():
                ang = a.get_value() + (0 if k == 1 else PI / 2)
                return flat_arrow(o, o + L * np.array([np.cos(ang), np.sin(ang), 0]), C1 if k == 1 else C2, 8)
            return always_redraw(f)
        b1, b2 = bvec(1), bvec(2)
        # labels sit beyond the tip and to the counter-clockwise side, so b1 never covers n1 (and b2 never n2)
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
        with self.say("Good news: you never need to memorize a rotation matrix. Turn frame N by an angle a about "
                      "its third axis, in the positive sense. Axis three points out of the screen, and does not "
                      "change.",
                      cite="M&C §2.9.1, p. 42") as t:
            self.seq(t, [(FadeIn(h), 1.0), ([GrowArrow(n1), GrowArrow(n2), FadeIn(ln1), FadeIn(ln2), FadeIn(n3),
                                             FadeIn(ln3)], 1.5)])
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
        with self.say("Row one is b one, written in N. So drop b one's shadows. On n one, the shadow is cosine a. On "
                      "n two, it is sine a. Row one: cosine a, sine a, zero.",
                      cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.seq(t, [([Create(p1x), Create(seg1x)], 1.5), (FadeIn(t1x), 1.0), ([Create(p1y), Create(seg1y)], 1.5),
                         (FadeIn(t1y), 1.0), (FadeIn(row1, shift=0.2 * RIGHT), 1.5)])

        tip2 = o + L * np.array([-s, c, 0])
        p2x = DashedLine(tip2, o + L * (-s) * RIGHT, color=C2, stroke_width=4)
        seg2x = Line(o, o + L * (-s) * RIGHT, color=C2, stroke_width=12)
        p2y = DashedLine(tip2, o + L * c * UP, color=C2, stroke_width=4)
        t2x = MathTex(r"-\sin a", font_size=44, color=C2).next_to(seg2x, DOWN, buff=0.25)
        row2 = MathTex(r"-\sin a \quad \cos a \quad 0", font_size=48, color=C2).next_to(row1, DOWN, buff=0.35)
        with self.say("Now b two. It leans back over n one, so its first shadow is minus sine a. Its second shadow "
                      "is cosine a. That is row two. And row three is simply zero, zero, one.",
                      cite="M&C §2.4, pp. 25–26, Eq. (2.43b)") as t:
            M[2].set_color(C1); M[4].set_color(C2)
            self.seq(t, [([FadeOut(VGroup(p1x, p1y))], 1.0), ([Create(p2x), Create(seg2x), Create(p2y)], 1.5),
                         (FadeIn(t2x), 1.0), (FadeIn(row2, shift=0.2 * RIGHT), 1.5),
                         ([ReplacementTransform(row1, M[2]), ReplacementTransform(row2, M[4]),
                           FadeIn(VGroup(M[0], M[1], M[3], M[5], M[6], M[7]))], 2.0)])

        Mn = num_matrix(A30).move_to(RIGHT * 3.6 + DOWN * 0.4)
        Mnl = MathTex(r"R_3(30^\circ)", font_size=48).next_to(Mn, UP, buff=0.35)
        with self.say("Put in thirty degrees. Zero point eight seven, zero point five, zero. Minus zero point five, "
                      "zero point eight seven, zero. Recognize it? It is the body frame from the start of the "
                      "lecture.") as t:
            self.seq(t, [(FadeOut(M), 1.0), ([FadeIn(Mn), FadeIn(Mnl)], 1.5),
                         (Circumscribe(Mn, color=VEC, stroke_width=5), 2.0)])
        self.clear_all(0.4)

        h = self.subhead("5 · Build a rotation from shadows")
        mats = [[["1", "0", "0"], ["0", "c", "s"], ["0", "-s", "c"]],
                [["c", "0", "?"], ["0", "1", "0"], ["?", "0", "c"]],
                [["c", "s", "0"], ["-s", "c", "0"], ["0", "0", "1"]]]
        Mm = VGroup()
        for i, mm in enumerate(mats):
            mat = Matrix(mm, element_to_mobject=MathTex, element_to_mobject_config={"font_size": 48},
                         h_buff=0.85, v_buff=0.75, bracket_h_buff=0.35)
            lab = MathTex(f"R_{i + 1}=", font_size=48).next_to(mat, LEFT, buff=0.15)
            Mm.add(VGroup(lab, mat))
        Mm.arrange(RIGHT, buff=0.5)
        if Mm.width > 12.9:                 # stay inside the frame; 48 * 0.92 = 44 minimum
            Mm.scale(max(12.9 / Mm.width, 0.92))
        Mm.move_to(UP * 0.4)
        note = MathTex(r"c=\cos a,\quad s=\sin a", font_size=44, color=GREY_B).next_to(Mm, DOWN, buff=0.6)
        bx1 = SurroundingRectangle(Mm[0][1].get_rows()[1][2], color=VEC, buff=0.12, stroke_width=5)
        bx3 = SurroundingRectangle(Mm[2][1].get_rows()[0][1], color=VEC, buff=0.12, stroke_width=5)
        with self.say("The book writes all three elementary rotations. For axes one and three, the plus sine sits "
                      "above the diagonal. Before I fill in axis two: where do you expect its plus sine?",
                      cite="M&C §2.9.6, p. 55, Eq. (2.164)") as t:
            self.seq(t, [(FadeIn(h), 1.0), (FadeIn(Mm), 1.5), (FadeIn(note), 1.0), (Create(bx1), 1.5),
                         (Create(bx3), 1.5)])
        self.wait(PAUSE)

        q1, q2 = Mm[1][1].get_rows()[0][2], Mm[1][1].get_rows()[2][0]
        ms = MathTex("-s", font_size=48).move_to(q1)
        ps = MathTex("s", font_size=48).move_to(q2)
        bx2 = SurroundingRectangle(ps, color=VEC, buff=0.12, stroke_width=5)
        cyc = Text("+sin at (1,2), (2,3), (3,1): a cycle", font_size=32, color=VEC).move_to(note)
        with self.say("Below the diagonal, in row three. Note the difference from axes one and three. The positions follow a cycle: one "
                      "two, two three, three one. Takeaway five: don't memorize rotations, build them from shadows. "
                      "Row i is b i, projected onto the N axes.",
                      cite="M&C §2.9.6, p. 55, Eq. (2.164); §2.4, pp. 25–26, Eq. (2.43b)") as t:
            self.seq(t, [([Transform(q1, ms), Transform(q2, ps)], 1.5), (Create(bx2), 1.5),
                         (ReplacementTransform(note, cyc), 1.5)])
            self.show_card(t, "Build rotations from shadows:\nrow i = b<sub>i</sub> projected onto the N axes.")
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_euler(self):
        h = self.heading("6 · One axis, one angle")
        v = View((-3.4, -1.0), 2.2, az=35, el=24)
        tb = ValueTracker(0)
        getR = lambda: A_ax(E_TWO, tb.get_value() * TH_TWO)
        N = frame3(v, lambda: np.eye(3), [r"\mathbf n_1", r"\mathbf n_2", r"\mathbf n_3"], [GREYN] * 3, sw=5)
        ghost = frame3(v, lambda: A_TWO, ["", "", ""], [C1, C2, C3], sw=12, opacity=0.3)
        gtxt = Text("faint: the drone after its two turns", font_size=30, color=GREY_B).move_to(np.array([-3.4, -3.3, 0]))
        with self.say("Back to the drone from idea four. It needed two turns to reach its attitude. Could one single "
                      "turn, about one fixed axis, do the same job?") as t:
            self.seq(t, [(FadeIn(h), 1.0), (FadeIn(N), 1.5), ([FadeIn(ghost), FadeIn(gtxt)], 1.5)])
        self.wait(PAUSE)

        ev = Vec3(v, lambda: 1.45 * E_TWO, VEC, r"\mathbf e", sw=9, tip=0.3)
        Ae = MathTex(r"A\,\mathbf e = \mathbf e", font_size=64, color=VEC).move_to(RIGHT * 3.4 + UP * 1.6)
        lam = Text("e: eigenvector, eigenvalue 1", font_size=32).next_to(Ae, DOWN, buff=0.4)
        with self.say("Euler's theorem says yes, always. There is an axis, e, that has the same components in both "
                      "frames. So A times e equals e: e is an eigenvector of A, with eigenvalue one.",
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
        with self.say("Let's compute it for our drone. The axis is one, minus one, one, divided by root three. The "
                      "angle is one hundred twenty degrees. Now watch one single turn about the yellow axis. It lands "
                      "exactly on the faint frame.") as t:
            self.seq(t, [(FadeIn(nums[0]), 1.5), (FadeIn(nums[1]), 1.5), (FadeIn(B), 1.0)])
            self.add(trails)
            self.seq(t, [(tb.animate(rate_func=smooth).set_value(1), 5.0)])
        self.clear_all(0.4)

        h = self.subhead("6 · One axis, one angle")
        f = MathTex(r"A(\mathbf e,\vartheta)", "=", r"\cos\vartheta\, I_3", r"\;-\;\sin\vartheta\,[\mathbf e\times]",
                    r"\;+\;(1-\cos\vartheta)\,\mathbf e\mathbf e^T", font_size=50).move_to(UP * 0.9)
        pw = VGroup(Text("along e: nothing changes", font_size=34, color=VEC),
                    Text("around e: everything turns by ϑ", font_size=34)).arrange(DOWN, buff=0.35).move_to(DOWN * 1.2)
        with self.say("The book writes this single turn as a formula in the axis and the angle. In plain words: "
                      "along the axis, nothing changes. Around the axis, everything turns by the angle theta.",
                      cite="M&C §2.9.1, p. 42, Eqs. (2.105)–(2.108)") as t:
            self.seq(t, [(FadeIn(h), 1.0), (Write(f), 3.0), (FadeIn(pw[0]), 1.5), (FadeIn(pw[1]), 1.5)])
        self.clear_all(0.4)

        h = self.subhead("6 · Reading the angle back")
        v2 = View((-4.0, -1.0), 1.8, az=35, el=24)
        sw_ = ValueTracker(0)
        getE = lambda: unit([np.cos(sw_.get_value()) * 0.8, np.sin(sw_.get_value()) * 0.8,
                             0.6 + 0.3 * np.sin(2 * sw_.get_value())])
        getR2 = lambda: A_ax(getE(), TH_TWO)
        N2 = frame3(v2, lambda: np.eye(3), ["", "", ""], [GREY_D] * 3, sw=5)
        B2 = frame3(v2, getR2, ["", "", ""], [C1, C2, C3])
        e2 = Vec3(v2, lambda: 1.4 * getE(), VEC, r"\mathbf e", sw=8)
        trl = MathTex(r"\mathrm{tr}\,A =", font_size=60).move_to(RIGHT * 2.4 + UP * 1.5)
        trn = DecimalNumber(0.0, num_decimal_places=2, font_size=60, color=VEC)
        trn.next_to(trl, RIGHT, buff=0.3)
        anchor = trn.get_left()
        trn.add_updater(lambda m: m.set_value(clean(np.trace(getR2()))).move_to(anchor, aligned_edge=LEFT))
        sub = Text("angle fixed at 120°, axis moving", font_size=30, color=GREY_B).move_to(RIGHT * 3.1 + UP * 0.5)
        d1 = MathTex(r"\vartheta = \cos^{-1}\!\big(\, f(\mathrm{tr}\,A)\,\big)", font_size=52).move_to(RIGHT * 3.1 + DOWN * 0.8)
        d2 = Text("derive f yourself: derivation D1", font_size=30, color=VEC).next_to(d1, DOWN, buff=0.35)
        with self.say("Now go backwards. Given A, how do you get the angle? Watch the trace, the sum of the "
                      "diagonal, while the axis swings around. It does not move: the trace depends only on the "
                      "angle. The angle is an inverse cosine of a simple function of the trace. Derive that function "
                      "yourself: it is derivation D one.",
                      cite="M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)") as t:
            self.seq(t, [(FadeIn(h), 1.0), ([FadeIn(N2), FadeIn(B2), FadeIn(e2), FadeIn(trl), FadeIn(trn), FadeIn(sub)], 1.5),
                         (sw_.animate(rate_func=linear).set_value(TAU), 7.0), (Write(d1), 1.5), (FadeIn(d2), 1.5)])
        self.clear_all(0.4)

        xs, acs, ats = trap_data()
        h = self.subhead("6 · The small-angle trap, computed")
        ax = Axes(x_range=[0, 8, 1], y_range=[0, 18, 4], x_length=8.6, y_length=4.6,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_tip": False},
                  tips=False).move_to(DOWN * 0.3 + LEFT * 0.4)
        xt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=36).next_to(ax.c2p(k + 9, 0), DOWN, buff=0.2)
                      for k in (-9, -7, -5, -3, -1)])
        yt = VGroup(*[MathTex(f"10^{{{k}}}", font_size=36).next_to(ax.c2p(0, k + 17), LEFT, buff=0.2)
                      for k in (-17, -13, -9, -5, -1)])
        xl = Text("true angle (rad)", font_size=30, color=GREY_B).next_to(xt, DOWN, buff=0.15)
        yl = Text("relative error", font_size=30, color=GREY_B).rotate(PI / 2).next_to(yt, LEFT, buff=0.2)
        deco = VGroup(xt, yt, xl, yl)
        q = MathTex(r"\vartheta = 10^{-8}\ \text{rad}:\quad \cos^{-1}(\dots) = \,?", font_size=52).move_to(UP * 0.3)
        with self.say("Here is a trap. Take a tiny angle: ten to the minus eight radians. Build its matrix, then read "
                      "the angle back with the inverse cosine. What do you get?") as t:
            self.seq(t, [(FadeIn(h), 1.0), (Write(q), 2.0)])
        self.wait(PAUSE)

        ans = MathTex(r"= 0 \ \text{exactly}", font_size=52, color=RED).next_to(q, DOWN, buff=0.4)
        why = MathTex(r"\cos(10^{-8}) = 1.0 \ \text{in double precision}", font_size=44, color=VEC).next_to(ans, DOWN, buff=0.4)
        with self.say("Zero. Exactly zero. Let's compute why: in double precision, the cosine of ten to the minus "
                      "eight is exactly one. The angle was hiding in digits that were never stored.") as t:
            self.seq(t, [(FadeIn(ans), 1.5), (FadeIn(why), 1.5)])

        red = ax.plot_line_graph(xs + 9, acs + 17, line_color=RED, add_vertex_dots=False, stroke_width=6)
        grn = ax.plot_line_graph(xs + 9, ats + 17, line_color=GREEN, add_vertex_dots=False, stroke_width=6)
        leg = VGroup(Text("inverse cosine", font_size=30, color=RED),
                     Text("arc tangent", font_size=30, color=GREEN)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        leg.move_to(ax.c2p(6.3, 15.5))   # empty upper-right corner of the plot
        with self.say("Now the whole picture, for forty random axes. In red, the inverse cosine. As the angle shrinks, "
                      "the error climbs, until, below about ten to the minus eight, the answer is exactly zero. The fix is the two argument arc tangent. Feed "
                      "it the cosine from the trace, and the sine from the antisymmetric part, A minus A transpose. In "
                      "green: the error stays at machine precision all the way down.",
                      cite="M&C §2.9.1, p. 43, Eqs. (2.112), (2.114)") as t:
            self.seq(t, [([FadeOut(q), FadeOut(ans), FadeOut(why)], 1.0), ([Create(ax), FadeIn(deco)], 1.5),
                         (FadeIn(leg[0]), 1.0), (Create(red, rate_func=linear), 4.0)])
            self.seq(t, [(FadeIn(leg[1]), 1.0), (Create(grn, rate_func=linear), 4.0)])

        with self.say("Takeaway six: every attitude is one turn about one axis. And to read a small angle back, use "
                      "the arc tangent, not the inverse cosine.",
                      cite="M&C §2.8, p. 40") as t:
            self.show_card(t, "Every attitude = one turn about one axis.\nSmall angles: use atan2, not arccos.")
        self.clear_all()

    # ------------------------------------------------------------------
    def ch_recap(self):
        h = self.heading("Recap")
        items = VGroup(
            MarkupText("<span foreground='#FFFF00'>1</span>  One arrow, many sets of numbers: A<sub>BN</sub> translates.", font_size=32),
            MarkupText("<span foreground='#FFFF00'>2</span>  Rows of A<sub>BN</sub> = body axes in N.", font_size=32),
            MarkupText("<span foreground='#FFFF00'>3</span>  Two tests: AᵀA = I and det A = +1.", font_size=32),
            MarkupText("<span foreground='#FFFF00'>4</span>  Chains read right to left.", font_size=32),
            MarkupText("<span foreground='#FFFF00'>5</span>  Build rotations from shadows.", font_size=32),
            MarkupText("<span foreground='#FFFF00'>6</span>  One axis, one angle; small angles: atan2.", font_size=32),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.38).move_to(DOWN * 0.2)
        with self.say("Let's recap. One: one arrow, many sets of numbers, and A B N translates between them. Two: "
                      "the rows of A B N are the body axes in N. Three: test A transpose A equals I, and determinant "
                      "plus one. Four: chains read right to left. Five: build rotations from shadows. Six: one axis, "
                      "one angle, and the arc tangent for small angles.",
                      cite="M&C §2.4, pp. 25–28; §2.8, p. 40") as t:
            self.seq(t, [(FadeIn(h), 1.0)] + [(FadeIn(it, shift=0.2 * RIGHT), 2.2) for it in items])

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("axis_angle_explorer()  ·  gnclab check m01.L1", font_size=32, color=GREY_B)).arrange(DOWN, buff=0.4)
        with self.say("Now open the lesson notebook. Play with the axis angle explorer. Then write the lesson one "
                      "functions yourself, and run the grader for Module 1, Lesson 1. See you in lesson two.") as t:
            self.seq(t, [([FadeOut(items), FadeOut(h)], 1.0), (FadeIn(nxt), 1.5)])
        self.play(FadeOut(nxt), run_time=0.5)
