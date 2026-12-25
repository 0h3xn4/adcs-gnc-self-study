"""m01.L1 - Frames and direction cosine matrices: the pictures.

The words are in L1_frames_and_dcms.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Conventions (M&C): passive attitude matrix, r_B = A_BN r_N; the rows of A_BN
are the body axes in N components. Sources: L1_frames_and_dcms.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_anim import course_map
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
A30 = R3(30 * DEGREES)
R_N = np.array([0.60, 0.80, 0.90])                       # the arrow to the Sun
R_B = A30 @ R_N
S_N = np.array([0.36, 0.48, 0.80])                       # the star of the opening (a unit vector)
S_B = A30 @ S_N
assert np.allclose(np.round(R_B, 2), [0.92, 0.39, 0.90])
assert np.allclose(np.round(A30, 2), [[0.87, 0.50, 0], [-0.50, 0.87, 0], [0, 0, 1]])
assert abs(np.linalg.norm(S_N) - 1) < 1e-12 and np.allclose(np.round(S_B, 2), [0.55, 0.24, 0.80])
assert abs(R_N @ R_N - 1.81) < 1e-12 and abs(R_B @ R_B - 1.81) < 1e-12
assert np.allclose(np.round(A30[0] * R_N, 2), [0.52, 0.40, 0])
assert np.allclose(np.round(A30[0] ** 2, 2), [0.75, 0.25, 0])
assert np.allclose(np.round(A30[0] * A30[1], 2), [-0.43, 0.43, 0])
assert np.allclose(R3(0.3), [[np.cos(.3), np.sin(.3), 0], [-np.sin(.3), np.cos(.3), 0], [0, 0, 1]])
assert np.allclose(R1(0.3), [[1, 0, 0], [0, np.cos(.3), np.sin(.3)], [0, -np.sin(.3), np.cos(.3)]])
assert np.allclose(R2(0.3), [[np.cos(.3), 0, -np.sin(.3)], [0, 1, 0], [np.sin(.3), 0, np.cos(.3)]])
# the book: 90 deg about axis 1, then 90 deg about its own axis 3, and the other order
Q = PI / 2
A_13 = np.round(R3(Q) @ R1(Q)) + 0.0
A_31 = np.round(R1(Q) @ R3(Q)) + 0.0
assert np.allclose(A_13, [[0, 0, 1], [-1, 0, 0], [0, -1, 0]])       # "the third, minus the first, minus the second"
E_BOOK = unit([1, -1, 1])
assert np.allclose(A_13 @ E_BOOK, E_BOOK) and np.allclose(A_ax(E_BOOK, 120 * DEGREES), A_13)
assert np.allclose(A_13[2], [0, -1, 0]) and np.allclose(A_13[0], [0, 0, 1])   # cover to you, spine down
assert np.allclose(A_31[2], [1, 0, 0]) and np.allclose(-A_31[0], [0, -1, 0])  # upright, spine to you
# the small-angle trap, in double precision
assert np.cos(1e-8) == 1.0 and np.arccos((np.trace(A_ax([1, 2, 3], 1e-8)) - 1) / 2) == 0.0


def trap_data():
    """Median relative error of the angle read back from A(e, t), 40 random axes."""
    axes = [unit(v) for v in np.random.default_rng(1).normal(size=(40, 3))]
    xs = np.arange(-9.0, -0.99, 0.1)
    out = []
    for lx in xs:
        t = 10.0 ** lx
        ea, eb = [], []
        for e in axes:
            M = A_ax(e, t)
            c = (np.trace(M) - 1) / 2
            s = np.linalg.norm([M[1, 2] - M[2, 1], M[2, 0] - M[0, 2], M[0, 1] - M[1, 0]]) / 2
            ea.append(abs(np.arccos(np.clip(c, -1, 1)) - t) / t)
            eb.append(abs(np.arctan2(s, c) - t) / t)
        out.append([np.log10(max(np.median(x), 1e-17)) for x in (ea, eb)])
    return xs, *np.array(out).T


TRAP = trap_data()
assert TRAP[2].max() < -15 and all(TRAP[1][TRAP[0] < -7.95] == 0.0)


def flat(o, L, a):
    """Point at angle a and distance L from o in the plane of the screen."""
    return np.asarray(o) + L * np.array([np.cos(a), np.sin(a), 0])


class Lecture(ScriptedLecture):
    LEADS = {
        "frames.3": "the order of the arrows",
        "chain.4": "does the order matter?",
        "back.11": "back to the angle",
    }

    # ============================================================ small shared pictures
    def stars(self, n=34, avoid=(), seed=7):
        rng = np.random.default_rng(seed)
        out = VGroup()
        while len(out) < n:
            p = np.array([rng.uniform(CX0, CX1), rng.uniform(CY0, CY1), 0])
            if not any(x0 < p[0] < x1 and y0 < p[1] < y1 for x0, x1, y0, y1 in avoid):
                out.add(Dot(p, radius=float(rng.choice([0.02, 0.03, 0.04])), color=GREY_B))
        return out

    def named(self, mob, label, color=WHITE, where=UP, buff=0.25):
        return VGroup(mob, txt(label, TS, color).next_to(mob, where, buff=buff))

    def frames_picture(self, getR, box=LBOX, r=None, az=None, el=26, pad=0.62, labels=True, craft=False, sweep=60):
        """Grey N, coloured B (rows of getR()), optionally the arrow r and the spacecraft."""
        v = View(az if az is not None else 55 if craft else 5, el)
        pts = [np.zeros(3)] + list(1.25 * np.eye(3)) + ([r] if r is not None else [])
        pts += [1.25 * R3(a * DEGREES)[i] for a in range(0, sweep + 1, 10) for i in (0, 1)]
        v.fit(pts, box, pad=pad)
        N = frame3(v, lambda: 1.25 * np.eye(3), NLAB if labels else [None] * 3, [GREYN] * 3, live=False)
        B = frame3(v, lambda: 1.25 * np.asarray(getR()), BLAB if labels else [None] * 3, AXES)
        out = [v, N, B]
        if r is not None:
            out.append(Vec3(v, lambda: r, VEC, r"\mathbf r", sw=9, tip=0.3, live=False))
        if craft:
            out.append(spacecraft(v, getR, 0.8))
        return out

    # ============================================================ opening
    def p_open_1(self, t):
        v = View(52, 22).at((-3.6, -0.7), 2.1)
        self.craft = spacecraft(v, lambda: A30, live=False)
        tr = v.p(np.array([-0.05, 0.2, 0.02]) @ A30)
        self.cam = VGroup(Circle(0.17, color=WHITE, fill_color="#1b2430", fill_opacity=1, stroke_width=4),
                          Dot(radius=0.07, color=BLUE_B)).move_to(tr)
        self.star = Star(n=5, outer_radius=0.3, inner_radius=0.13, color=YELLOW, fill_opacity=1, stroke_width=4)
        self.star.move_to([4.6, 2.1, 0])
        self.sky = self.stars(avoid=[(-5.6, 0.3, -3.1, 1.5), (0.2, 6.6, -3.1, 0.9), (3.8, 5.4, 1.4, 2.8)])
        d = unit(self.star.get_center() - tr)
        side = np.array([-d[1], d[0], 0])
        cone = Polygon(tr, tr + 7.4 * d + 0.7 * side, tr + 7.4 * d - 0.7 * side, stroke_width=0, fill_color=BLUE_B,
                       fill_opacity=0.14)
        self.ray = DashedLine(self.star.get_center() - 0.4 * d, tr + 0.25 * d, color=VEC, stroke_width=4,
                              dash_length=0.14)
        self.nB = colv(S_B, color=C3).move_to([1.7, -1.5, 0])
        self.lB = txt("star tracker", TS, C3).next_to(self.nB, UP, buff=0.3)
        lab = txt("star tracker", TS).next_to(self.cam, UP, buff=0.95).shift(0.5 * LEFT)
        ln = Line(lab.get_bottom() + 0.08 * DOWN, self.cam.get_top(), color=WHITE, stroke_width=4)
        self.show([FadeIn(self.sky), FadeIn(self.craft)], rt=1.5)
        t.at("star tracker", FadeIn(self.cam, scale=2), FadeIn(lab), Create(ln))
        t.at("looks at the stars", FadeIn(cone), rt=1.2)
        t.at("a bright star", FadeIn(self.star, scale=3), rt=1.0)
        t.do(Create(self.ray), rt=1.2)
        t.at("as three numbers", FadeOut(lab), FadeOut(ln), FadeOut(cone), FadeIn(self.lB),
             FadeIn(self.nB, shift=0.3 * DOWN), rt=1.2)

    def p_open_2(self, t):
        self.nN = colv(S_N, color=GREYN).move_to([5.0, -1.5, 0])
        self.lN = txt("star catalog", TS, GREYN).next_to(self.nN, UP, buff=0.3).align_to(self.lB, UP)
        t.at("star catalog", FadeIn(self.lN), Indicate(self.star, color=YELLOW, scale_factor=1.5))
        t.at("as three numbers", FadeIn(self.nN, shift=0.3 * DOWN))
        ne = tex(r"\neq", size=72, color=RED).move_to([3.4, -1.5, 0])
        t.at("three different numbers", FadeIn(ne, scale=1.6))
        self.ne = ne
        t.at("the same star", Indicate(self.star, color=YELLOW, scale_factor=1.8), Indicate(self.ray, color=VEC), nth=2)
        t.at("nobody made", Indicate(self.nB, color=WHITE, scale_factor=1.12),
             Indicate(self.nN, color=WHITE, scale_factor=1.12))

    def p_open_3(self, t):
        v, N, B, craft = self.frames_picture(lambda: A30, craft=True, labels=False, az=20, box=(-6.6, -0.2, -3.1, 2.8))
        for m in (*B, craft):
            m.clear_updaters()
        ray = Vec3(v, lambda: 1.35 * S_N, VEC, None, sw=6, live=False)
        star = self.star.copy().scale(0.8).move_to(v.p(1.55 * S_N))
        cB = VGroup(txt("star tracker", TS, C3), colv(S_B, color=C3), txt("along these axes:", TS, C3))
        cN = VGroup(txt("star catalog", TS, GREYN), colv(S_N, color=GREYN), txt("along these axes:", TS, GREYN))
        for c, x in ((cB, 1.9), (cN, 5.0)):
            c.arrange(DOWN, buff=0.25).move_to([x, 1.1, 0])
            c[2].set_opacity(0)
        self.show([FadeIn(craft), FadeIn(ray), FadeIn(star), FadeIn(VGroup(cB[:2])), FadeIn(VGroup(cN[:2]))], rt=1.2)
        t.at("spacecraft's own axes", *[GrowArrow(b.arrow) for b in B], rt=1.2)
        t.at("fixed among the stars", *[GrowArrow(n.arrow) for n in N], rt=1.2)
        q = CurvedDoubleArrow([1.9, -0.45, 0], [5.0, -0.45, 0], angle=0.9, color=WHITE, stroke_width=5,
                              tip_length=0.22)
        t.at("what connects", Create(q), rt=1.0)
        att = txt("attitude", 48, VEC, weight="BOLD").move_to([3.45, -2.35, 0])
        t.at("oriented in space", *[Indicate(b.arrow, color=c, scale_factor=1.08) for b, c in zip(B, AXES)], rt=1.2)
        t.at("the attitude", FadeIn(att, scale=1.3))

    def p_open_4(self, t):
        kick = txt("Module 1 · Lesson 1", TS, BLUE_B)
        name = txt("Frames and direction cosine matrices", 42, weight="BOLD")
        VGroup(kick, name).arrange(DOWN, buff=0.25).move_to([0, 2.0, 0])
        cB, cN = colv(S_B, color=C3, size=56), colv(S_N, color=GREYN, size=56)
        box = Grid([["?"] * 3] * 3, size=56, color=VEC, dx=0.9, dy=0.75)
        row = VGroup(cB, tex("=", size=60), box, cN).arrange(RIGHT, buff=0.4).move_to([0, -0.9, 0])
        self.show([FadeIn(kick), FadeIn(name)], rt=1.0)
        t.at("a single matrix", FadeIn(cB), FadeIn(row[1]), FadeIn(cN), FadeIn(box.br))
        t.at("nine numbers", LaggedStart(*[FadeIn(m, scale=1.5) for r in box.e for m in r], lag_ratio=0.15), rt=1.8)
        t.at("Finding that matrix", Circumscribe(box, color=VEC, stroke_width=5, buff=0.15), rt=1.8)
        t.at("one step at a time", LaggedStart(*[Indicate(box.row(i), color=WHITE) for i in range(3)], lag_ratio=0.5),
             rt=2.4)

    def p_open_5(self, t):
        v = View(25, 22)
        a = ValueTracker(-50 * DEGREES)
        c0 = np.array([-3.4, -1.3, 0])
        target = Star(n=5, outer_radius=0.3, inner_radius=0.13, color=YELLOW, fill_opacity=1, stroke_width=4)
        target.move_to([4.6, 1.2, 0])
        aim = float(np.arctan2(*(target.get_center() - c0)[[1, 0]]))

        def scope():
            body = VGroup(Rectangle(width=2.4, height=0.8, fill_color=GREY_B, fill_opacity=1, stroke_color=WHITE,
                                    stroke_width=4).shift(0.35 * RIGHT),
                          Rectangle(width=0.7, height=1.05, fill_color=GREY_C, fill_opacity=1, stroke_color=WHITE,
                                    stroke_width=4).shift(1.1 * LEFT),
                          *[Rectangle(width=1.2, height=0.45, fill_color=BLUE_E, fill_opacity=1, stroke_color=BLUE,
                                      stroke_width=4).shift(s * 0.75 * UP) for s in (1, -1)])
            return body.rotate(a.get_value(), about_point=ORIGIN).shift(c0)
        tel = always_redraw(scope)
        name = txt("Hubble Space Telescope", 36).move_to([0, 2.45, 0])
        los = DashedLine(flat(c0, 1.7, aim), target.get_center() - 0.4 * unit(target.get_center() - c0), color=YELLOW,
                         stroke_width=4, dash_length=0.15)
        hrs = txt("one spot, for hours", TX, VEC).move_to([1.6, -0.9, 0])
        self.show([FadeIn(self.stars(avoid=[(-5.6, -1.2, -3.1, 0.8), (-3.6, 3.6, 2.0, 2.8), (3.8, 5.4, .5, 1.9),
                                            (-0.8, 4, -1.4, -.4)])), FadeIn(tel), FadeIn(target)], rt=1.0)
        t.at("Hubble", FadeIn(name))
        t.at("it has to stare", a.animate.set_value(aim), rt=1.6)
        t.do(Create(los), rt=0.8)
        t.at("for hours", FadeIn(hrs))
        big = txt("off target by less than 0.007 arcsec", 40, YELLOW, weight="BOLD").move_to([0, 2.0, 0])
        eye = VGroup(Ellipse(width=0.7, height=0.4, color=WHITE, stroke_width=4), Dot(radius=0.09)).move_to([-5.6, -0.7, 0])
        hair = Line([5.2, -1.15, 0], [5.2, -0.25, 0], color="#c98f5a", stroke_width=9)
        rays = VGroup(*[Line(eye.get_right(), p, color=GREY_B, stroke_width=4) for p in (hair.get_top(), hair.get_bottom())])
        dist = txt("about 1.5 km", TX).move_to([0, -1.6, 0])
        hl = txt("a human hair", TS).next_to(hair, DOWN, buff=0.35)
        t.go("seven thousandths")
        self.show([FadeIn(big)], rt=1.0)
        t.at("human hair", FadeIn(eye), FadeIn(hair, scale=2), FadeIn(hl), Create(rays), rt=1.2)
        t.at("one and a half", FadeIn(dist))

    def p_open_6(self, t):
        def block(s, w, c, x, y):
            r = RoundedRectangle(width=w, height=0.95, corner_radius=0.1, fill_color="#13253d", fill_opacity=1,
                                 stroke_color=c, stroke_width=4)
            return VGroup(r, txt(s, TX, c)).move_to([x, y, 0])
        base = block("a way to write down direction", 9.9, VEC, 0, -1.7)
        ups = [block(s, 3.1, WHITE, x, -0.55) for s, x in (("sensors", -3.4), ("filters", 0), ("controllers", 3.4))]
        q = txt("“Which way does it point?”", 40).move_to([0, 1.6, 0])
        self.show([FadeIn(q)], rt=0.8)
        for u, w in zip(ups, ("before sensors", "before filters", "before controllers")):
            t.at(w, FadeIn(u, shift=0.4 * DOWN), rt=0.6)
        t.at("a clean way", FadeIn(base, shift=0.4 * UP))
        t.at("it starts here", Indicate(base, color=VEC, scale_factor=1.05))

    def p_open_7(self, t):
        m = course_map(self.lecture_id)
        self.mark_small(m)
        m.scale_to_fit_height(min(m.height, 5.5)).move_to([0, -0.15, 0])
        self.show([FadeIn(m)])
        boxes, _, les = m
        t.at("lesson one", Indicate(les[0], color=YELLOW, scale_factor=1.1))
        t.at("Euler angles and quaternions", Indicate(VGroup(les[1], les[2]), color=WHITE, scale_factor=1.08), rt=1.4)
        t.at("Module six", Circumscribe(boxes[5], color=YELLOW, stroke_width=5, buff=0.1), rt=1.8)
        t.at("the matrix we build", Indicate(les[0], color=YELLOW, scale_factor=1.1))

    def p_open_8(self, t):
        ic = [VGroup(arrow2(ORIGIN, [1.5, 0.9, 0], VEC, 8, 0.3)), tex(r"\mathbf a\cdot\mathbf b", size=68),
              tex(r"M\,\mathbf x", size=68)]
        cols = VGroup(*[VGroup(VGroup(m).move_to(ORIGIN), txt(s, TX, GREY_B).move_to([0, -1.2, 0])) for m, s in
                        zip(ic, ("vectors", "dot product", "matrix times vector"))])
        for c, x in zip(cols, (-4.6, -0.4, 4.2)):
            c.move_to([x, 0.2, 0])
        self.show([FadeIn(txt("What you need", 38, weight="BOLD").move_to([0, 2.3, 0]))], rt=0.8)
        for c, w in zip(cols, ("what a vector is", "a dot product", "multiply a matrix")):
            t.at(w, FadeIn(c, shift=0.3 * UP))
        t.at("a bit rusty", Indicate(cols[1], color=VEC, scale_factor=1.15), rt=1.4)

    def p_open_9(self, t):
        head = txt("After this lecture you can", 38, weight="BOLD").move_to([0, 2.3, 0])
        rows = column(*[txt(f"{k}   {s}", 34) for k, s in enumerate(
            ("say what the attitude matrix does to numbers", "read where each spacecraft axis points",
             "build simple turns, and combine them in order", "describe any attitude as one single turn"), 1)], buff=0.6)
        rows.move_to([0, -0.5, 0])
        for r in rows:
            r[0].set_color(VEC)
        self.show([FadeIn(head)], rt=0.8)
        for r, w in zip(rows, ("Explain what", "Read directly", "Build the matrix", "And describe")):
            t.at(w, FadeIn(r, shift=0.3 * RIGHT), rt=0.8)

    # ============================================================ 1 what is a frame
    def p_frames_1(self, t):
        v = View(25, 22).fit([[0, 0, 0], *1.3 * A30, [0, 0, -1]], (-3.2, 3.2, -3.0, 2.8), pad=0.4)
        craft = spacecraft(v, lambda: A30, live=False)
        ax = frame3(v, lambda: 1.35 * A30, [None] * 3, AXES, live=False)
        name = txt("reference frame", 44, VEC, weight="BOLD").move_to([4.0, 0.2, 0])
        self.show([FadeIn(craft)])
        t.at("own axes", *[GrowArrow(a.arrow) for a in ax], rt=1.4)
        t.at("a reference frame", FadeIn(name, scale=1.2), craft.animate.shift(0.6 * LEFT), ax.animate.shift(0.6 * LEFT))

    def p_frames_2(self, t):
        v = View(38, 24).fit([[0, 0, 0], *1.1 * np.eye(3)], (-6.6, -0.3, -2.9, 2.6), pad=0.5)
        ax = frame3(v, lambda: np.eye(3), ["1", "2", "3"], [WHITE] * 3, live=False)
        ones = VGroup(*[tex("1", size=MS, color=VEC).move_to(v.p(0.55 * np.eye(3)[i]) + np.array(o))
                        for i, o in enumerate(((0.05, 0.38, 0), (0.0, 0.38, 0), (0.32, 0, 0)))])
        ra = VGroup(*[right_angle3(v, np.eye(3)[i], np.eye(3)[j], 0.16, VEC) for i, j in ((0, 1), (1, 2), (0, 2))])
        t.go("three arrows")
        self.show([GrowArrow(a.arrow) for a in ax], rt=1.4)
        t.do(*[FadeIn(a.lab) for a in ax], rt=0.5)
        t.at("length one", FadeIn(ones))
        t.at("perpendicular", Create(ra))
        w = View(38, 24).fit([[0, 0, 0], *1.5 * np.eye(3), [1.5, 1.5, 0]], (0.5, 6.5, -2.9, 2.6), pad=0.35)
        q = lambda pts, c: Polygon(*[w.p(p) for p in pts], stroke_width=0, fill_color=c, fill_opacity=1)  # noqa: E731
        s = 1.5
        room = VGroup(q([(0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0)], "#6e5a43"),
                      q([(0, 0, 0), (0, s, 0), (0, s, s), (0, 0, s)], "#3f4f63"),
                      q([(0, 0, 0), (s, 0, 0), (s, 0, s), (0, 0, s)], "#33414f"))
        edges = frame3(w, lambda: 1.1 * np.eye(3), [None] * 3, [WHITE] * 3, live=False)
        t.at("corner of a room", FadeIn(room), rt=1.2)
        t.at("The three edges", *[GrowArrow(a.arrow) for a in edges], rt=1.6)

    def p_frames_3(self, t):
        v = View(20, 34).fit([[0, 0, 0], *1.25 * np.eye(3)], LBOX, pad=0.55)
        ax = frame3(v, lambda: 1.15 * np.eye(3), ["1", "2", "3"], [WHITE] * 3, live=False)
        arc = arc3(v, [1, 0, 0], [0, 1, 0], 0.62, VEC, 7)
        tip = arrow2(arc.point_from_proportion(0.93), arc.point_from_proportion(1), VEC, 7, 0.28)
        steps = column(txt("right hand:", TX, GREY_B), txt("fingers along axis 1", TX), txt("curl them towards axis 2", TX),
                       txt("thumb: axis 3", TX, VEC), buff=0.45).move_to([RX, 0.3, 0])
        self.show([], rt=0.5)
        t.at("right hand", FadeIn(steps[0]))
        t.at("along the first axis", GrowArrow(ax[0].arrow), FadeIn(ax[0].lab), FadeIn(steps[1]))
        t.at("curl them", GrowArrow(ax[1].arrow), FadeIn(ax[1].lab), FadeIn(steps[2]), rt=0.8)
        t.do(Create(arc), FadeIn(tip), rt=1.0)
        t.at("Your thumb", GrowArrow(ax[2].arrow), FadeIn(ax[2].lab), FadeIn(steps[3]), rt=1.2)
        name = txt("right-handed", 44, GREEN, weight="BOLD").move_to([RX, -2.2, 0])
        t.at("is called right-handed", FadeIn(name, scale=1.2))
        t.at("every frame", Circumscribe(name, color=GREEN, stroke_width=5), rt=1.6)

    def p_frames_4(self, t):
        v = View(25, 28).at((-4.6, -1.6), 1.7)
        ax = frame3(v, lambda: np.eye(3), [None] * 3, [WHITE] * 3, live=False)
        o = Dot(v.p([0, 0, 0]), radius=0.13, color=VEC)
        ol = txt("origin", TX, VEC).next_to(o, DOWN, buff=0.3)
        g = VGroup(ax, o)
        self.show([FadeIn(ax)])
        t.at("an origin", FadeIn(o, scale=2), FadeIn(ol))
        orb = Ellipse(width=2.6, height=1.5, color=GREY_B, stroke_width=4).move_to([4.2, 1.6, 0])
        earth = Dot(orb.get_center() + 0.5 * LEFT, radius=0.25, color=BLUE)
        ob = VGroup(orb, earth, txt("orbits: position matters", TS, GREY_B).next_to(orb, DOWN, buff=0.25))
        t.at("For orbits", FadeIn(ob))
        att = txt("attitude: only directions matter", TX, VEC).move_to([2.6, -2.4, 0])
        t.at("For attitude", FadeIn(att))
        ghost = ax.copy().set_opacity(0.3)
        self.add(ghost)
        t.at("slide a frame", FadeOut(ol), g.animate.shift([3.4, 1.7, 0]), rt=1.4)
        t.do(g.animate.shift([1.0, -0.9, 0]), rt=1.2)

    def _turning(self):
        a = ValueTracker(0)
        return a, self.frames_picture(lambda: R3(a.get_value() * DEGREES), craft=True, sweep=40)

    def p_frames_5(self, t):
        a, (v, N, B, craft) = self._turning()
        name = txt("body frame B", 40, WHITE, weight="BOLD").move_to([RX, 1.7, 0])
        labs = tex(r"\mathbf b_1", r",\ ", r"\mathbf b_2", r",\ ", r"\mathbf b_3", size=60).move_to([RX, 0.5, 0])
        for k, c in zip((0, 2, 4), AXES):
            labs[k].set_color(c)
        s1 = txt("attached to the spacecraft", TX).move_to([RX, -0.8, 0])
        s2 = txt("tied to its stiff structure", TX, GREY_B).move_to([RX, -1.7, 0])
        self.show([FadeIn(craft)])
        t.at("the body frame", FadeIn(name))
        t.at("b one, b two", FadeIn(labs), *[GrowArrow(b.arrow) for b in B], *[FadeIn(b.lab) for b in B], rt=1.6)
        self.add(B)
        t.at("attached to", FadeIn(s1))
        t.at("When the spacecraft turns", a.animate.set_value(38), rt=2.2)
        t.at("a stiff structure", FadeIn(s2))
        t.at("everybody measures", a.animate.set_value(12), rt=2.4)

    def p_frames_6(self, t):
        a, (v, N, B, craft) = self._turning()
        name = txt("reference frame N", 40, GREYN, weight="BOLD").move_to([RX, 1.7, 0])
        labs = tex(r"\mathbf n_1,\ \mathbf n_2,\ \mathbf n_3", size=60, color=GREYN).move_to([RX, 0.5, 0])
        s1 = txt("fixed among the stars", TX).move_to([RX, -0.7, 0])
        s2 = column(txt("tied to several hundred", TX, VEC), txt("radio sources, far", TX, VEC),
                    txt("outside our galaxy", TX, VEC), buff=0.18).move_to([RX, -2.1, 0])
        rng = np.random.default_rng(3)
        src = VGroup(*[VGroup(Dot(p, radius=0.06, color=VEC), Circle(0.13, color=VEC, stroke_width=4).move_to(p))
                       for p in [v.p(1.22 * unit(d)) for d in rng.normal(size=(60, 3))]
                       if LBOX[0] + .2 < p[0] < LBOX[1] - .2 and CY0 + .2 < p[1] < CY1 - .2
                       and all(np.linalg.norm(p - n.lab.get_center()) > 0.6 for n in N)][:16])
        self.show([], rt=0.5)
        t.at("the reference frame", FadeIn(name))
        t.at("n one, n two", FadeIn(labs), *[GrowArrow(b.arrow) for b in N], *[FadeIn(b.lab) for b in N], rt=1.6)
        t.at("fixed among the stars", FadeIn(s1))
        t.at("several hundred", LaggedStart(*[FadeIn(s, scale=2) for s in src], lag_ratio=0.1), FadeIn(s2), rt=2.0)
        t.at("outside our galaxy", LaggedStart(*[Indicate(s, scale_factor=1.6) for s in src], lag_ratio=0.05), rt=1.8)

    def p_frames_7(self, t):
        a, (v, N, B, craft) = self._turning()
        a.set_value(18)
        for m in B:
            m.refresh()
        craft.refresh()
        N[2].lab.shift(0.7 * LEFT)
        k1 = txt("N: grey, never moves", TX, GREYN).move_to([RX, 1.5, 0])
        k2 = txt("B: turns with the spacecraft", TX).move_to([RX, 0.6, 0])
        k2[0].set_color(C1), k2[1].set_color(C2)
        k3 = column(txt("attitude:", 36, VEC, weight="BOLD"), txt("how is B turned,", TX, VEC),
                    txt("compared with N?", TX, VEC), buff=0.2).move_to([RX, -1.4, 0])
        self.show([], rt=0.5)
        t.at("N is grey", FadeIn(N), FadeIn(k1))
        t.at("B is in colour", FadeIn(craft), FadeIn(B), FadeIn(k2))
        t.at("it rotates with", a.animate.set_value(38), rt=2.0)
        t.at("The attitude is", FadeIn(k3))
        t.at("How is the coloured", a.animate.set_value(16), rt=2.0)
        t.do(a.animate.set_value(30), rt=1.6)

    # ============================================================ 2 one arrow, two sets of numbers
    def _arrow_picture(self, a=0):
        self.a = ValueTracker(a)
        self.getR = lambda: R3(self.a.get_value() * DEGREES)
        self.v, self.N, self.B, self.r = self.frames_picture(self.getR, r=R_N)

    def p_arrow_1(self, t):
        self._arrow_picture()
        c = self.v.p(1.32 * R_N)
        self.sun = VGroup(Circle(0.2, color=VEC, fill_opacity=1, stroke_width=4), *[
            Line(flat(ORIGIN, 0.3, q), flat(ORIGIN, 0.44, q), color=VEC, stroke_width=4)
            for q in np.linspace(0, TAU, 9)[:-1]]).move_to(c)
        sc = spacecraft(View(5, 26).at(self.v.p([0, 0, 0]), 1.1), lambda: np.eye(3), live=False)
        self.show([FadeIn(sc)], rt=0.8)
        s1 = txt("a real thing in space", TX, VEC).move_to([RX, 1.2, 0])
        s2 = column(txt("a length", TX), txt("a direction", TX), txt("no numbers yet", TX, GREY_B), buff=0.4)
        s2.move_to([RX, -0.6, 0])
        t.at("This yellow arrow", GrowArrow(self.r.arrow), FadeIn(self.r.lab), FadeIn(self.sun), rt=1.4)
        t.at("any numbers yet", FadeIn(s2[2]))
        t.at("a real thing", FadeIn(s1))
        t.at("It has a length", FadeIn(s2[0]))
        t.at("a direction", FadeIn(s2[1]), rt=0.7)
        t.at("which axes you choose", Indicate(self.r.arrow, color=VEC, scale_factor=1.08))

    def p_arrow_2(self, t):
        q = column(txt("How far does it reach", TX), txt("along the first axis?", TX), buff=0.2).move_to([RX, 0.6, 0])
        self.show([FadeIn(self.N)], keep=[self.r, self.sun])
        t.at("How far", FadeIn(q), Indicate(self.N[0], color=WHITE, scale_factor=1.1), rt=1.2)

    def _numbers(self, x, vals, name, color):
        c = colv(vals, color=color, size=52).move_to([x, 0.75, 0])
        return VGroup(tex(name, size=52, color=color).next_to(c, UP, buff=0.3), c)

    def p_arrow_3(self, t):
        self.show([], keep=[self.r, self.N, self.sun], rt=0.6)
        t.do(FadeOut(self.sun), rt=0.5)
        sh = [shadow(self.v, R_N, np.eye(3)[i]) for i in range(3)]
        t.at("drops a shadow", Create(sh[0]), rt=1.6)
        g = Grid([[x] for x in R_N], size=56, color=GREYN).move_to([RX, 0.3, 0])
        t.at("first component", FadeIn(g.br), FadeIn(g.e[0][0]))
        t.at("the second axis", Create(sh[1]), rt=1.0)
        t.at("the third", Create(sh[2]), rt=1.0)
        t.at("zero point six", Indicate(sh[0], color=VEC, scale_factor=1.0), Indicate(g.e[0][0], color=VEC), rt=0.9)
        t.at("zero point eight", FadeIn(g.e[1][0]), Indicate(sh[1], color=VEC, scale_factor=1.0), rt=0.9)
        t.at("zero point nine", FadeIn(g.e[2][0]), Indicate(sh[2], color=VEC, scale_factor=1.0), rt=0.9)
        lab = tex(r"\mathbf r_N =", size=56, color=GREYN).next_to(g, LEFT, buff=0.25)
        t.at("r in N", FadeIn(lab))
        self.shN = sh

    def p_arrow_4(self, t):
        o, L, q = np.array([-6.0, -1.5, 0]), 4.6, 38 * DEGREES
        tip = flat(o, L, q)
        foot = np.array([tip[0], o[1], 0])
        ax = arrow2(o, o + 5.4 * RIGHT, GREYN)
        la = tex(r"\mathbf n_1", color=GREYN).next_to(ax.get_end(), DOWN, buff=0.2)
        r = arrow2(o, tip, VEC, 9, 0.3)
        lr = tex(r"\mathbf r", color=VEC).next_to(tip, UP, buff=0.12)
        dash = DashedLine(tip, foot, color=VEC, stroke_width=4)
        sh = Line(o, foot, color=VEC, stroke_width=14).set_opacity(0.85)
        ang = VGroup(Arc(0.95, 0, q, arc_center=o, color=WHITE, stroke_width=5),
                     tex(r"\vartheta", size=MS).move_to(flat(o, 1.35, q / 2)))
        f = tex(r"\mathbf r\cdot\mathbf n_1", "=", r"|\mathbf r|", r"\cos\vartheta", size=60).move_to([3.6, 1.0, 0])
        w = txt("= length of the shadow", TX, VEC).move_to([3.6, -0.3, 0])
        self.show([GrowArrow(ax), FadeIn(la), GrowArrow(r), FadeIn(lr)])
        t.at("a dot product", Create(dash), Create(sh), rt=1.2)
        t.at("If you take the dot", FadeIn(f[0]))
        t.at("the length of the arrow", FadeIn(f[1:3]), Indicate(r, color=VEC, scale_factor=1.05))
        t.at("the cosine of the angle", FadeIn(f[3]), FadeIn(ang))
        t.at("exactly how long", FadeIn(w), Indicate(sh, color=WHITE, scale_factor=1.0))
        t.at("think of a shadow", Circumscribe(VGroup(f, w), color=VEC, stroke_width=5, buff=0.25), rt=1.8)

    def p_arrow_5(self, t):
        self.colN = self._numbers(1.9, R_N, r"\mathbf r_N", GREYN)
        self.show([FadeIn(self.N), FadeIn(self.r), FadeIn(self.colN), *[FadeIn(m.arrow) for m in self.B]])
        for m in self.B:
            m.lab.set_opacity(0)
        self.add(self.B)
        ta = turn_arrow(self.v, [0, 0, 1], 0.28, 1.0)
        deg = tex(r"30^\circ", color=VEC).next_to(ta, RIGHT, buff=0.3)
        self.bring_to_front(self.r)
        t.at("rotates by thirty", FadeIn(ta), FadeIn(deg), self.a.animate.set_value(30), rt=3.0)
        t.do(*[m.lab.animate.set_opacity(1) for m in self.B[:2]], rt=0.6)
        t.at("the arrow stays", Indicate(self.r.arrow, color=VEC, scale_factor=1.08), rt=1.4)

    def p_arrow_6(self, t):
        self.colQ = VGroup(tex(r"\mathbf r_B", size=52, color=C3), tex("?", size=80, color=C3)).arrange(DOWN, buff=0.6)
        self.colQ.move_to([5.0, 1.1, 0])
        self.show([FadeIn(self.colQ)], keep=[self.N, self.B, self.r, self.colN])
        t.at("three shadows", *[Indicate(b.arrow, color=c, scale_factor=1.08) for b, c in zip(self.B, AXES)], rt=1.4)

    def p_arrow_7(self, t):
        g = Grid([[x] for x in R_B], size=52, color=C3).move_to([5.0, 0.75, 0])
        lb = tex(r"\mathbf r_B", size=52, color=C3).next_to(g, UP, buff=0.3).align_to(self.colN[0], DOWN)
        self.colB = VGroup(lb, g)
        sh = [shadow(self.v, R_N, A30[i], AXES[i]) for i in range(3)]
        t.at("They have", FadeOut(self.colQ[1]), ReplacementTransform(self.colQ[0], lb), FadeIn(g.br), rt=0.8)
        for i, w in enumerate(("The first shadow", "The second has shrunk", "The third is still")):
            t.at(w, Create(sh[i]), rt=1.2)
            t.at(("zero point nine two", "zero point three nine", "zero point nine")[i], FadeIn(g.e[i][0], scale=1.4),
                 rt=0.6, nth=2 if i == 2 else 1)
        self.same = VGroup(self.colB, *sh)
        t.at("the one we turned about", Indicate(self.B[2].arrow, color=C3, scale_factor=1.1), rt=1.2)

    def p_arrow_8(self, t):
        sq = lambda v, c, y: tex("+".join(f"{x:.2f}^2" for x in v), size=56, color=c).move_to([0, y, 0])  # noqa: E731
        n, b = sq(R_N, GREYN, 1.6), sq(R_B, C3, -0.6)
        rn, rb = [tex(f"= {v @ v:.2f}", size=56, color=c).next_to(m, RIGHT, buff=0.25)
                  for v, m, c in ((R_N, n, GREYN), (R_B, b, C3))]
        for g in (VGroup(n, rn), VGroup(b, rb)):
            g.move_to([0.8, g.get_center()[1], 0])
        ln, lb = txt("in N", TX, GREYN).move_to([-5.9, 1.6, 0]), txt("in B", TX, C3).move_to([-5.9, -0.6, 0])
        same = txt("same arrow, same length", 36, VEC).move_to([0, -2.3, 0])
        t.go("Square the three", lead=0.4)
        self.show([FadeIn(ln), FadeIn(n)])
        t.at("one point eight one", FadeIn(rn))
        t.at("the same in B", FadeIn(lb), FadeIn(b))
        t.at("one point eight one", FadeIn(rb), nth=2)
        t.at("The length of the arrow", FadeIn(same), rt=1.0)
        t.at("the same arrow", Circumscribe(VGroup(rn, rb), color=VEC, stroke_width=5, buff=0.2), rt=1.8)

    def p_arrow_9(self, t):
        L = 2.1
        a = ValueTracker(0)
        out = []
        for o, frame_turns in ((np.array([-4.0, -1.7, 0]), True), (np.array([2.5, -1.7, 0]), False)):
            fixed = VGroup(arrow2(o, o + L * RIGHT, GREYN, 6), arrow2(o, o + L * UP, GREYN, 6))
            va = 55 * DEGREES if frame_turns else 25 * DEGREES
            if frame_turns:
                mov = always_redraw(lambda o=o: VGroup(arrow2(o, flat(o, L, a.get_value()), C1),
                                                       arrow2(o, flat(o, L, a.get_value() + Q), C2)))
                vec = arrow2(o, flat(o, 2.6, va), VEC, 9, 0.3)
            else:
                mov = VGroup(arrow2(o, o + L * RIGHT, C1), arrow2(o, o + L * UP, C2))
                vec = always_redraw(lambda o=o, va=va: arrow2(o, flat(o, 2.6, va + a.get_value()), VEC, 9, 0.3))
            out.append((fixed, mov, vec))
        h1, h2 = txt("passive view", 36, VEC).move_to([-3.5, 2.2, 0]), txt("active view", 36).move_to([3.5, 2.2, 0])
        c1, c2 = txt("the frame turns", TX).move_to([-3.5, -2.5, 0]), txt("the arrow turns", TX).move_to([3.5, -2.5, 0])
        t.go("the passive view")
        self.show([FadeIn(h1), FadeIn(VGroup(*out[0])), FadeIn(c1)])
        self.add(*out[0], *out[1])
        self.remove(*out[1])
        t.at("describe it in", a.animate.set_value(30 * DEGREES), rt=1.8)
        t.go("There is also")
        a.set_value(0)
        t.do(FadeIn(h2), *[FadeIn(m) for m in out[1]], FadeIn(c2), rt=0.8)
        t.at("vector itself turns", a.animate.set_value(30 * DEGREES), rt=1.8)
        sg = txt("opposite signs", TS, RED).move_to([0.45, 1.0, 0])
        t.at("opposite signs", FadeIn(sg))
        box = SurroundingRectangle(VGroup(h1, c1, *out[0]), color=VEC, buff=0.2, stroke_width=5)
        t.at("This course always", Create(box))

    def p_arrow_10(self, t):
        n, b = self._numbers(1.9, R_N, r"\mathbf r_N", GREYN), self._numbers(5.0, R_B, r"\mathbf r_B", C3)
        self.a.set_value(0)
        for m in self.B:
            m.refresh()
            m.lab.set_opacity(0)
            m.add_updater(lambda m: m.refresh())        # the last picture change removed it
        w = column(txt("one arrow,", TX, VEC), txt("many sets of numbers", TX, VEC), buff=0.2).move_to([RX, -1.8, 0])
        self.show([FadeIn(self.N), FadeIn(self.B), FadeIn(self.r)])
        self.add(self.B, self.r)
        t.at("One arrow", FadeIn(w), FadeIn(n))
        t.at("When a spacecraft turns", self.a.animate.set_value(30), rt=2.2)
        t.do(*[m.lab.animate.set_opacity(1) for m in self.B[:2]], rt=0.6)
        t.at("only their numbers", FadeIn(b, shift=0.3 * RIGHT))

    # ============================================================ 3 building the matrix
    def p_build_1(self, t):
        self._arrow_picture(30)
        v = self.v
        rng = np.random.default_rng(4)
        dirs = [d for d in (unit(x) for x in rng.normal(size=(40, 3))) if d @ v.toward > -0.3 and d[2] > 0 and v.p(1.2 * d)[0] > CX0][:9]
        many = VGroup(*[arrow2(v.p([0, 0, 0]), v.p(1.15 * d), VEC, 5, 0.2).set_opacity(0.75) for d in dirs])
        box = VGroup(RoundedRectangle(width=2.1, height=1.2, corner_radius=0.15, color=VEC, stroke_width=5),
                     txt("recipe?", TX, VEC)).move_to([RX, 0.4, 0])
        i, o = tex(r"\mathbf r_N", size=60, color=GREYN).move_to([1.1, 0.4, 0]), \
            tex(r"\mathbf r_B", size=60, color=C3).move_to([5.8, 0.4, 0])
        ar = [arrow2(i.get_right() + .12 * RIGHT, box.get_left() + .1 * LEFT, WHITE, 5, 0.2),
              arrow2(box.get_right() + .1 * RIGHT, o.get_left() + .12 * LEFT, WHITE, 5, 0.2)]
        self.show([FadeIn(self.B), FadeIn(self.r)])
        t.at("sees many stars", FadeOut(self.r), LaggedStart(*[GrowArrow(m) for m in many], lag_ratio=0.12), rt=2.2)
        t.at("a recipe", FadeIn(box, scale=1.2))
        t.at("turns the N numbers", FadeIn(i), GrowArrow(ar[0]))
        t.at("into its B numbers", GrowArrow(ar[1]), FadeIn(o))

    def top_view(self, L=3.3, a=30 * DEGREES, o=(-4.7, -2.3, 0)):
        o = np.array(o)
        n = VGroup(arrow2(o, o + (L + 0.5) * RIGHT, GREYN), arrow2(o, o + (L + 0.5) * UP, GREYN))
        l1 = tex(r"\mathbf n_1", color=GREYN).next_to(n[0].get_end(), DOWN, buff=0.12)
        l2 = tex(r"\mathbf n_2", color=GREYN).next_to(n[1].get_end(), RIGHT, buff=0.15)
        ax3 = VGroup(Circle(0.16, color=WHITE, stroke_width=4, fill_color="#0b1a2e", fill_opacity=1), Dot(radius=0.06)).move_to(o)
        return o, VGroup(n, l1, l2, ax3)

    def flat_axis(self, o, L, ang, color, name):
        return VGroup(arrow2(o, flat(o, L, ang), color, 9, 0.3),
                      place_label_at(tex(name, color=color), flat(o, L, ang), flat(ORIGIN, 1, ang)))

    def shadows2(self, o, L, ang, color):
        tip = flat(o, L, ang)
        x, y = np.array([tip[0], o[1], 0]), np.array([o[0], tip[1], 0])
        return (VGroup(DashedLine(tip, x, color=color, stroke_width=4), Line(o, x, color=color, stroke_width=14).set_opacity(.8)),
                VGroup(DashedLine(tip, y, color=color, stroke_width=4), Line(o, y, color=color, stroke_width=14).set_opacity(.8)))

    def p_build_2(self, t):
        L = 3.3
        self.o, self.tv = self.top_view(L)
        self.b1 = self.flat_axis(self.o, L, 30 * DEGREES, C1, r"\mathbf b_1")
        arc = VGroup(Arc(1.0, 0, 30 * DEGREES, arc_center=self.o, color=VEC, stroke_width=5),
                     tex(r"30^\circ", size=MS, color=VEC).move_to(flat(self.o, 1.5, 15 * DEGREES)))
        sx, sy = self.shadows2(self.o, L, 30 * DEGREES, C1)
        cap = txt("seen from above", TS, GREY_B).move_to([-1.6, 2.3, 0])
        self.show([FadeIn(self.tv), FadeIn(cap)])
        t.at("so b one now lies", FadeIn(self.b1), FadeIn(arc))
        g = Grid([[x] for x in A30[0]], size=56, color=C1).move_to([4.4, 0.4, 0])
        lab = tex(r"\mathbf b_1 \text{ in } N:", size=52, color=C1).next_to(g, LEFT, buff=0.35)
        t.at("Along n one", Create(sx))
        e1 = tex(r"\cos 30^\circ", size=MS, color=C1).next_to(sx[1], DOWN, buff=0.2)
        e2 = tex(r"\sin 30^\circ", size=MS, color=C1).next_to(sy[1], LEFT, buff=0.15)
        t.at("cosine thirty", FadeIn(e1), FadeIn(lab), FadeIn(g.br))
        t.at("zero point eight seven", FadeIn(g.e[0][0], scale=1.4), rt=0.7)
        t.at("Along n two", Create(sy), FadeIn(e2))
        t.at("one half", FadeIn(g.e[1][0], scale=1.4), rt=0.7)
        t.at("its shadow on n three", FadeIn(g.e[2][0], scale=1.4), Indicate(self.tv[3], color=WHITE), rt=1.0)
        self.b1parts = VGroup(arc, sx, sy, e1, e2, cap)

    def _dot_lines(self, i, y, color):
        a, r = A30[i], R_N
        p = np.round(a * r, 2) + 0.0
        term = lambda x: f"({x:.2f})" if x < 0 else f"{x:.2f}"  # noqa: E731
        l1 = tex(rf"\mathbf b_{i + 1}\cdot\mathbf r =", " + ".join(rf"{term(r2(a[k]))}\cdot {r[k]:.2f}" for k in range(3)),
                 size=MS)
        l2 = tex("=", " + ".join(term(x) for x in p), size=MS)
        l3 = tex("=", f"{a @ r:.2f}", size=56, color=color)
        l1[0].set_color(color)
        g = VGroup(l1, l2, l3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        return g.move_to([0, y, 0])

    def p_build_3(self, t):
        g = Grid([[x] for x in A30[0]], size=52, color=C1)
        r = Grid([[x] for x in R_N], size=52, color=VEC)
        pair = VGroup(tex(r"\mathbf b_1 =", color=C1, size=52), g, tex(r"\mathbf r =", color=VEC, size=52), r)
        pair.arrange(RIGHT, buff=0.3)
        pair[2:].shift(0.8 * RIGHT)
        pair.move_to([0, 1.5, 0])
        d = self._dot_lines(0, -1.4, C3)
        self.show([FadeIn(pair[:2])])
        t.at("our arrow r", FadeIn(pair[2:]))
        t.at("the dot product", FadeIn(d[0][0]))
        t.at("entry by entry", FadeIn(d[0][1]), LaggedStart(*[AnimationGroup(
            Indicate(g.e[k][0], color=WHITE), Indicate(r.e[k][0], color=WHITE)) for k in range(3)], lag_ratio=0.5), rt=2.0)
        t.at("is zero point five two", FadeIn(d[1]), rt=1.2)
        t.at("Together", FadeIn(d[2], scale=1.3))
        self.d1 = d

    def p_build_4(self, t):
        v, N, B, r = self.frames_picture(lambda: A30, r=R_N)
        sh = shadow(v, R_N, A30[0], C1)
        B.clear_updaters(), [b.clear_updaters() for b in B]
        N[2].lab.set_opacity(0)
        big = tex("0.92", size=80, color=C3).move_to([RX, 1.0, 0])
        w = column(txt("the same number,", TX), txt("without the picture", TX, VEC), buff=0.2).move_to([RX, -0.6, 0])
        self.show([FadeIn(N), FadeIn(B), FadeIn(r), FadeIn(sh), FadeIn(big)])
        t.at("from the picture", Indicate(sh, color=C1, scale_factor=1.0), rt=1.2)
        t.at("we didn't need", FadeIn(w))
        t.at("how b one lies", Indicate(B[0], color=C1, scale_factor=1.1), rt=1.4)

    def p_build_5(self, t):
        L = 3.0
        o, tv = self.top_view(L, o=(-3.6, -2.3, 0))
        b2 = self.flat_axis(o, L, 120 * DEGREES, C2, r"\mathbf b_2")
        ghost = DashedLine(o, o + 2.2 * LEFT, color=GREY_D, stroke_width=4)
        sx, sy = self.shadows2(o, L, 120 * DEGREES, C2)
        g = Grid([[x] for x in A30[1]], size=48, color=C2).move_to([4.6, 1.5, 0])
        lab = tex(r"\mathbf b_2 \text{ in } N:", size=48, color=C2).next_to(g, LEFT, buff=0.3)
        self.show([FadeIn(tv), FadeIn(ghost)])
        t.at("It has turned away", FadeIn(b2))
        t.at("first shadow is negative", Create(sx), FadeIn(lab), FadeIn(g.br))
        t.at("minus one half", FadeIn(g.e[0][0]), rt=0.6)
        t.at("zero point eight seven", FadeIn(g.e[1][0]), Create(sy), rt=0.8)
        t.at("and zero", FadeIn(g.e[2][0]), rt=0.5)
        a = tex(r"\mathbf b_2\cdot\mathbf r = ", f"{R_B[1]:.2f}", size=56, color=C2).move_to([4.0, -0.7, 0])
        b = tex(r"\mathbf b_3\cdot\mathbf r = ", f"{R_B[2]:.2f}", size=56, color=C3).move_to([4.0, -2.0, 0])
        t.at("The dot product", FadeIn(a))
        t.at("b three is still", FadeIn(b[0]), Indicate(tv[3], color=C3, scale_factor=1.6), rt=1.2)
        t.at("simply returns", FadeIn(b[1]))

    def p_build_6(self, t):
        rows = VGroup(*[tex(rf"\mathbf b_{i + 1}\cdot\mathbf r = {R_B[i]:.2f}", size=56, color=AXES[i]) for i in range(3)])
        rows.arrange(DOWN, buff=0.55).move_to([0, 0.1, 0])
        t.go("three dot products")
        self.show([LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in rows], lag_ratio=0.4)], rt=1.8)
        t.at("a different body axis", LaggedStart(*[Indicate(r, color=WHITE) for r in rows], lag_ratio=0.4), rt=1.8)
        A = Grid(A30, size=52)
        for i in range(3):
            A.row(i).set_color(AXES[i])
        rn, rb = Grid([[x] for x in R_N], size=52, color=VEC), Grid([[x] for x in R_B], size=52, color=C3)
        eq = VGroup(A, rn, tex("=", size=60), rb).arrange(RIGHT, buff=0.45).move_to([0, -0.2, 0])
        t.go("So stack the three")
        self.show([FadeIn(A.br), LaggedStart(*[FadeIn(A.row(i), shift=0.5 * LEFT) for i in range(3)], lag_ratio=0.4)], rt=2.0)
        t.at("one single matrix product", FadeIn(rn), FadeIn(eq[2]), FadeIn(rb.br), rt=0.8)
        for i in range(3):
            t.do(Indicate(A.row(i), color=WHITE, scale_factor=1.08), FadeIn(rb.e[i][0], scale=1.4), rt=0.5)
        self.eq6 = eq

    def p_build_7(self, t):
        f = tex(r"\mathbf r_B", "=", "A", "_{BN}", r"\;\mathbf r_N", size=96).move_to([0, 0.9, 0])
        f[0].set_color(C3), f[4].set_color(GREYN), f[2:4].set_color(VEC)
        name = txt("attitude matrix", 36, VEC).move_to([0, 2.4, 0])
        s1, s2 = f[4], f[0]
        ar = CurvedArrow(f[3].get_right() + np.array([-.1, -.25, 0]), f[3].get_left() + np.array([.1, -.25, 0]), angle=-1.6,
                         color=WHITE, stroke_width=5, tip_length=0.2)
        w = txt("from N to B: read right to left", TX).move_to([0, -0.9, 0])
        flow = VGroup(txt("numbers in N", TX, GREYN), tex(r"\longrightarrow", size=60), tex("A_{BN}", size=60, color=VEC),
                      tex(r"\longrightarrow", size=60), txt("numbers in B", TX, C3)).arrange(RIGHT, buff=0.35).move_to([0, -2.2, 0])
        self.show([FadeIn(f[2:4], scale=1.3), FadeIn(name)])
        t.at("r in B equals", FadeIn(f[0]), FadeIn(f[1]))
        t.at("times r in N", FadeIn(f[4]))
        t.at("from right to left", Create(ar), FadeIn(w))
        t.at("takes numbers", FadeIn(flow[:3]))
        t.at("gives you numbers", FadeIn(flow[3:]))

    def p_build_8(self, t):
        deg = [[30, 60, 90], [120, 30, 90], [90, 90, 0]]
        assert np.allclose(np.cos(np.radians(deg)), A30)
        G = Grid([[rf"\cos {d}^\circ" for d in r] for r in deg], size=48, dx=2.0, dy=0.95).move_to([-2.9, -0.4, 0])
        top = VGroup(*[tex(NLAB[j], color=GREYN).move_to([G.e[0][j].get_x(), 1.55, 0]) for j in range(3)])
        side = VGroup(*[tex(BLAB[i], color=AXES[i]).move_to([G.br.get_left()[0] - 0.45, G.e[i][0].get_y(), 0]) for i in range(3)])
        name = column(txt("direction cosine", 34, VEC), txt("matrix, DCM", 34, VEC), buff=0.2).move_to([4.3, 1.7, 0])
        f = tex(r"A_{ij} = \mathbf b_i\cdot\mathbf n_j", size=52).move_to([4.3, 0.1, 0])
        w = column(txt("= cosine of the", TX), txt("angle between them", TX), buff=0.18).move_to([4.3, -1.2, 0])
        self.show([FadeIn(G.br), FadeIn(top), FadeIn(side)])
        t.at("direction cosine matrix", FadeIn(name))
        t.at("Every entry", FadeIn(f), FadeIn(G.e[0][0]), Indicate(top[0]), Indicate(side[0]))
        t.at("the cosine of the angle", FadeIn(w))
        t.at("nothing more than", LaggedStart(*[FadeIn(G.e[i][j]) for i in range(3) for j in range(3) if i + j],
                                              lag_ratio=0.15), rt=1.6)

    def p_build_9(self, t):
        self.v9 = self.frames_picture(lambda: np.eye(3))
        v, N, B = self.v9
        [b.clear_updaters() for b in B]
        for b, n in zip(B, N):
            b.lab.set_opacity(0)
        lab = tex(r"\mathbf b_1 = \mathbf n_1,\ \ \mathbf b_2=\mathbf n_2,\ \ \mathbf b_3=\mathbf n_3", size=MS)
        lab.move_to([RX, 1.7, 0])
        self.q9 = tex("A_{BN} = \\;?", size=72, color=VEC).move_to([RX, -0.3, 0])
        self.show([FadeIn(N), FadeIn(B)])
        t.at("lined up", FadeIn(lab))
        t.at("What does the matrix", FadeIn(self.q9))
        self.k9 = [N, B, lab]

    def p_build_10(self, t):
        I = Grid([["1", "0", "0"], ["0", "1", "0"], ["0", "0", "1"]], size=56, dx=0.85).move_to([RX, -0.6, 0])
        self.show([FadeIn(I.br)], keep=self.k9, rt=0.8)
        t.at("cosine there is one", LaggedStart(*[FadeIn(I.e[i][i], scale=1.5) for i in range(3)], lag_ratio=0.3), rt=1.2)
        t.at("those cosines are zero", LaggedStart(*[FadeIn(I.e[i][j]) for i in range(3) for j in range(3) if i != j],
                                                    lag_ratio=0.1), rt=1.2)
        n = txt("identity matrix", 36, VEC).move_to([RX, -2.3, 0])
        t.at("the identity matrix", FadeIn(n))

    def p_build_11(self, t):
        A = Grid(A30, size=52)
        for i in range(3):
            A.row(i).set_color(AXES[i])
        rn, rb = Grid([[x] for x in R_N], size=52, color=VEC), Grid([[x] for x in R_B], size=52, color=C3)
        eq = VGroup(A, rn, tex("=", size=60), rb).arrange(RIGHT, buff=0.45).move_to([0, 0.5, 0])
        labs = [txt(s, TS, c).next_to(m, DOWN, buff=0.3) for s, c, m in
                (("in N", GREYN, rn), ("in B", C3, rb))]
        top = [tex(s, color=c).next_to(m, UP, buff=0.25) for s, c, m in
               ((r"A_{BN}", WHITE, A), (r"\mathbf r_N", VEC, rn), (r"\mathbf r_B", C3, rb))]
        self.show([FadeIn(A), FadeIn(top[0])])
        t.at("in N components", FadeIn(rn), FadeIn(top[1]), FadeIn(labs[0]))
        t.at("it returns", FadeIn(eq[2]), FadeIn(rb), FadeIn(top[2]), FadeIn(labs[1]))
        t.at("three dot products", LaggedStart(*[AnimationGroup(Indicate(A.row(i), color=WHITE), Indicate(rb.e[i][0], color=WHITE))
                                                 for i in range(3)], lag_ratio=0.6), rt=2.4)

    # ============================================================ 4 reading the matrix
    def p_read_1(self, t):
        env = VGroup(RoundedRectangle(width=3.6, height=2.3, corner_radius=0.1, color=WHITE, stroke_width=4),
                     VMobject(color=WHITE, stroke_width=4).set_points_as_corners([[-1.8, 1.05, 0], [0, -0.15, 0], [1.8, 1.05, 0]]))
        env.move_to([-3.6, 0.1, 0])
        self.G = Grid(A30, size=52).move_to([RX, 0.1, 0])
        lab = tex(r"A_{BN}", size=52, color=VEC).next_to(self.G, UP, buff=0.35)
        self.Glab = lab
        self.show([FadeIn(env)], rt=0.8)
        t.at("Somebody sends", Indicate(env, color=VEC, scale_factor=1.1), rt=0.9)
        t.do(FadeIn(self.G, shift=1.5 * RIGHT), FadeIn(lab), rt=1.2)
        q = txt("What does it tell you?", TX, VEC).move_to([RX, -2.0, 0])
        t.at("what it is telling you", FadeIn(q))
        t.at("read it directly", FadeOut(q), LaggedStart(*[Indicate(self.G.row(i), color=VEC) for i in range(3)],
                                                         lag_ratio=0.5), rt=1.8)

    def _read_picture(self):
        v, N, B, craft = self.frames_picture(lambda: A30, craft=True)
        N[2].lab.set_opacity(0)
        for m in (*B, craft):
            m.clear_updaters()
        self.rp = (v, N, B, craft)
        return self.rp

    def p_read_2(self, t):
        v, N, B, craft = self._read_picture()
        tags = VGroup(*[tex(BLAB[i], color=AXES[i]) for i in range(3)])
        self.G.generate_target()
        self.G.target.move_to([2.75, 0.1, 0])
        for i, m in enumerate(tags):
            m.move_to([6.0, self.G.e[i][0].get_y(), 0])
        self.show([FadeIn(N), FadeIn(B), FadeIn(craft), MoveToTarget(self.G), self.Glab.animate.set_x(2.75)],
                  keep=[self.G, self.Glab])
        for i, w in enumerate(("row one is", "row two is", "row three is")):
            t.at(w, self.G.row(i).animate.set_color(AXES[i]), FadeIn(tags[i]), rt=0.7)
        c = txt("written in N", TX, GREYN).move_to([RX, -1.7, 0])
        t.at("written in N components", FadeIn(c))
        t.at("just read its row", LaggedStart(*[Indicate(self.G.row(i), color=WHITE) for i in range(3)], lag_ratio=0.4), rt=1.4)
        self.tags, self.cN = tags, c

    def p_read_3(self, t):
        v, N, B, craft = self.rp
        beam = DashedLine(v.p(1.25 * A30[0]), v.p(1.75 * A30[0]), color=VEC, stroke_width=5)
        self.show([], keep=[N, B, craft, self.G, self.Glab, self.tags], rt=0.6)
        t.at("looks out along", Indicate(B[0], color=C1, scale_factor=1.1), rt=1.2)
        box = SurroundingRectangle(self.G.row(0), color=VEC, buff=0.13, stroke_width=5)
        t.at("Read row one", Create(box))
        for j, w in enumerate(("Zero point eight seven", "one half", "zero")):
            t.at(w, Indicate(self.G.e[0][j], color=VEC, scale_factor=1.35), rt=0.6, nth=1 if j < 2 else 2)
        notes = column(txt("mostly along grey axis 1", TS), txt("partly along grey axis 2", TS),
                       txt("not up or down", TS), buff=0.25).move_to([RX, -2.0, 0])
        for j, w in enumerate(("mostly along", "partly along", "not up or down")):
            t.at(w, FadeIn(notes[j]), Indicate(N[j], color=WHITE, scale_factor=1.1), rt=0.8)
        t.at("thirty degree turn", FadeIn(tex(r"30^\circ", color=VEC).move_to(v.p(1.12 * slerp([1, 0, 0], A30[0], .5)))),
             Create(arc3(v, [1, 0, 0], A30[0], 0.8, VEC)))

    def p_read_4(self, t):
        v, N, B, craft = self.rp
        self.show([self.G.row(0).animate.set_color(WHITE), self.G.row(1).animate.set_color(WHITE),
                   self.G.row(2).animate.set_color(WHITE)], keep=[N, B, craft, self.G, self.Glab])
        box = SurroundingRectangle(self.G.col(0), color=VEC, buff=0.13, stroke_width=5)
        t.at("Column one collects", Create(box), Indicate(N[0], color=WHITE, scale_factor=1.12), rt=1.2)
        c = VGroup(*[tex(NLAB[j], color=GREYN).next_to(self.G.br, DOWN, buff=0.25).set_x(self.G.col(j).get_x()) for j in range(3)])
        s = txt("columns: N seen from B", TX, VEC).move_to([RX, -2.2, 0])
        t.at("the columns are", FadeIn(c), FadeIn(s))
        t.at("read out column one", Indicate(self.G.col(0), color=VEC, scale_factor=1.15), rt=1.2)

    def p_read_5(self, t):
        v, N, B, craft = self.rp
        q = txt("Where do the panels face?", TX, VEC).move_to([RX, -1.8, 0])
        self.show([FadeIn(q)], keep=[N, B, craft, self.G, self.Glab])
        t.at("face along b two", Indicate(B[1], color=C2, scale_factor=1.12), rt=1.4)

    def p_read_6(self, t):
        v, N, B, craft = self.rp
        self.show([self.G.row(1).animate.set_color(C2)], keep=[N, B, craft, self.G, self.Glab], rt=0.8)
        box = SurroundingRectangle(self.G.row(1), color=C2, buff=0.13, stroke_width=5)
        t.at("row two is b two", Create(box))
        for j, w in enumerate(("minus one half", "zero point eight seven", "zero")):
            t.at(w, Indicate(self.G.e[1][j], color=VEC, scale_factor=1.35), rt=0.6, nth=1 if j < 2 else 2)
        n = column(txt("mostly along grey axis 2", TS), txt("partly back along grey axis 1", TS), buff=0.25)
        n.move_to([RX, -1.9, 0])
        t.at("mostly along n two", FadeIn(n[0]), rt=0.8)
        t.at("partly backwards", FadeIn(n[1]), rt=0.8)
        sun = VGroup(Circle(0.2, color=VEC, fill_opacity=1, stroke_width=4)).move_to([-0.8, 2.3, 0])
        t.at("where the Sun is", FadeIn(sun, scale=2))

    def p_read_7(self, t):
        G = Grid(A30, size=60, dx=1.75, dy=0.95).move_to([0, 0.1, 0])
        rt_ = VGroup(*[tex(BLAB[i], color=AXES[i], size=56).next_to(G.br, LEFT, buff=0.3).set_y(G.e[i][0].get_y()) for i in range(3)])
        ct = VGroup(*[tex(NLAB[j], color=GREYN, size=56).next_to(G.br, UP, buff=0.2).set_x(G.col(j).get_x()) for j in range(3)])
        w1 = txt("rows: body axes in N", 34).move_to([0, -1.8, 0])
        w2 = txt("columns: reference axes in B", 34, GREYN).move_to([0, -2.6, 0])
        self.show([FadeIn(G)])
        t.at("rows of A B N", FadeIn(rt_), FadeIn(w1), *[G.row(i).animate.set_color(AXES[i]) for i in range(3)])
        t.at("The columns are", FadeIn(ct), FadeIn(w2))
        t.at("remember the rows", Circumscribe(w1, color=VEC, stroke_width=5), LaggedStart(
            *[Indicate(G.row(i), color=WHITE) for i in range(3)], lag_ratio=0.3), rt=2.0)

    # ============================================================ 5 legal matrices
    def p_legal_1(self, t):
        self.G = Grid(A30, size=60).move_to([-3.4, 0, 0])
        ok = column(txt("each axis: length one", TX), txt("all axes: perpendicular", TX), txt("right-handed", TX), buff=0.5)
        ok.move_to([RX, 0.1, 0])
        self.show([FadeIn(self.G)])
        t.at("the axes of a frame", *[self.G.row(i).animate.set_color(AXES[i]) for i in range(3)])
        t.at("strict rules", LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in ok], lag_ratio=0.4), rt=1.6)
        bad = tex("0.78", size=60, color=RED).move_to(self.G.e[1][1])
        t.at("was corrupted", FadeOut(self.G.e[1][1]), FadeIn(bad, scale=1.6))
        cross = SurroundingRectangle(bad, color=RED, buff=0.1, stroke_width=5)
        t.at("the test will often", Create(cross))
        self.bad = VGroup(bad, cross)

    def p_legal_2(self, t):
        self.G = Grid(A30, size=60).move_to([-3.4, 0, 0])
        for i in range(3):
            self.G.row(i).set_color(AXES[i])
        a = A30[0] ** 2
        b = A30[0] * A30[1]
        l = [tex(r"\mathbf b_1\cdot\mathbf b_1", size=52, color=C1), tex(f"= {a[0]:.2f} + {a[1]:.2f}", f"= {a.sum():.0f}", size=52),
             tex(r"\mathbf b_1\cdot\mathbf b_2", size=52, color=C2), tex(f"= {b[0]:.2f} + {b[1]:.2f}", f"= {abs(b.sum()):.0f}", size=52)]
        column(l[0], l[1], buff=0.25).move_to([RX, 1.4, 0])
        column(l[2], l[3], buff=0.25).move_to([RX, -0.9, 0]).align_to(l[0], LEFT)
        self.show([FadeIn(self.G)])
        t.at("take row one", Indicate(self.G.row(0), color=WHITE), FadeIn(l[0]))
        t.at("Zero point seven five", FadeIn(l[1][0]))
        t.at("gives one", FadeIn(l[1][1]), rt=0.7)
        t.at("the dot product of two", Indicate(self.G.row(0), color=WHITE), Indicate(self.G.row(1), color=WHITE), FadeIn(l[2]))
        t.at("minus zero point four three", FadeIn(l[3][0]))
        t.at("that is zero", FadeIn(l[3][1]), rt=0.7)
        ok = tex(r"\checkmark", size=80, color=GREEN).move_to([-3.4, -2.2, 0])
        t.at("Our matrix passes", FadeIn(ok, scale=1.6))

    def p_legal_3(self, t):
        A = Grid(A30, size=MS, dx=1.4)
        T_ = Grid(A30.T, size=MS, dx=1.4)
        I = Grid([["1", "0", "0"], ["0", "1", "0"], ["0", "0", "1"]], size=48, dx=0.75)
        for i in range(3):
            A.row(i).set_color(AXES[i]), T_.col(i).set_color(AXES[i])
        eq = VGroup(A, T_, tex("=", size=60), I).arrange(RIGHT, buff=0.35).move_to([0, 1.0, 0])
        f = tex(r"A\,A^T = I", size=80, color=VEC).move_to([0, -1.5, 0])
        self.show([FadeIn(A)])
        t.at("times its own transpose", FadeIn(T_), FadeIn(f), rt=1.2)
        t.at("must be the identity", FadeIn(eq[2]), FadeIn(I))
        t.at("the ones on the diagonal", LaggedStart(*[Indicate(I.e[i][i], color=VEC, scale_factor=1.5) for i in range(3)], lag_ratio=.3), rt=1.4)
        w = VGroup(txt("ones: length one", TS), txt("zeros: perpendicular", TS)).arrange(RIGHT, buff=1.2).move_to([0, -2.7, 0])
        t.do(FadeIn(w[0]), rt=0.6)
        t.at("the zeros next to", FadeIn(w[1]), *[Indicate(I.e[i][j], color=VEC, scale_factor=1.4) for i in range(3) for j in range(3) if i != j], rt=1.4)

    def p_legal_4(self, t):
        A = Grid(A30, size=52, dx=1.65).move_to([-3.4, 0.6, 0])
        for i in range(3):
            A.row(i).set_color(AXES[i])
        la = tex(r"A_{BN}", size=56).next_to(A, UP, buff=0.3)
        B_ = Grid(A30.T, size=52, dx=1.65).move_to([3.4, 0.6, 0])
        for i in range(3):
            B_.col(i).set_color(AXES[i])
        lb = tex(r"A_{NB}", size=56, color=VEC).next_to(B_, UP, buff=0.3)
        f = tex(r"A_{BN}^{-1} = A_{BN}^T = A_{NB}", size=60, color=VEC).move_to([0, -2.2, 0])
        q = txt("back: from B to N?", TX).move_to([3.4, 0.6, 0])
        self.show([FadeIn(A), FadeIn(la)])
        t.at("go the other way", FadeIn(q))
        t.at("the transpose already is", FadeIn(f))
        ghosts = [[A.e[i][j].copy() for j in range(3)] for i in range(3)]
        t.at("you just swap", FadeOut(q), FadeIn(B_.br), *[ghosts[i][j].animate.move_to(B_.e[j][i]) for i in range(3)
                                                              for j in range(3)], rt=2.2)
        t.at("A N B is", FadeIn(lb))
        t.do(Indicate(f, color=WHITE, scale_factor=1.05), rt=1.2)

    def p_legal_5(self, t):
        dots = VGroup(*[Dot(radius=0.2, color=WHITE) for _ in range(9)]).arrange_in_grid(3, 3, buff=0.45).move_to([-4.3, 0.2, 0])
        rows = column(tex("9", r"\text{ numbers}", size=56), tex("-\\,3", r"\text{ lengths are one}", size=56),
                      tex("-\\,3", r"\text{ right angles}", size=56), tex("=\\,3", r"\text{ degrees of freedom}", size=56), buff=0.5)
        rows.move_to([2.4, 0.2, 0])
        rows[3].set_color(VEC)
        t.go("There are nine numbers")
        self.show([FadeIn(dots), FadeIn(rows[0])])
        t.at("Three conditions", FadeIn(rows[1]), dots[:3].animate.set_opacity(0.18))
        t.at("three more", FadeIn(rows[2]), dots[3:6].animate.set_opacity(0.18))
        t.at("nine minus six", FadeIn(rows[3]), dots[6:].animate.set_color(VEC))
        w = txt("next lesson: three angles", TX, GREY_B).move_to([0, -2.5, 0])
        t.at("in the next lesson", FadeIn(w))

    def _flip_picture(self, f):
        v = View(-10, 24)
        v.fit([np.zeros(3), *1.1 * A30, -1.1 * A30[2]], LBOX, pad=0.7)
        B = frame3(v, lambda: 1.1 * np.array([A30[0], A30[1], f() * A30[2]]), BLAB, AXES)
        return v, B

    def p_legal_6(self, t):
        f = ValueTracker(1.0)
        self.v6, self.B6 = self._flip_picture(f.get_value)
        G = Grid(A30, size=56).move_to([RX, 0.9, 0])
        neg = Grid(np.array([A30[0], A30[1], -A30[2]]), size=56).move_to([RX, 0.9, 0])
        for g in (G, neg):
            for i in range(3):
                g.row(i).set_color(AXES[i])
        self.show([FadeIn(self.B6), FadeIn(G)])
        self.add(self.B6)
        t.at("flip the blue axis", f.animate.set_value(-1.0), FadeOut(G.row(2)), FadeIn(neg.row(2)), rt=2.2)
        c = column(txt("lengths: still one", TX, GREEN), txt("angles: still 90°", TX, GREEN),
                   txt("transpose test: passed", TX, GREEN), buff=0.3).move_to([RX, -1.7, 0])
        t.at("All lengths", FadeIn(c[0]), rt=0.7)
        t.at("all angles", FadeIn(c[1]), rt=0.7)
        t.at("still passes the test", FadeIn(c[2]), rt=0.7)
        for b in self.B6:
            b.clear_updaters()

    def p_legal_7(self, t):
        q = column(txt("Can you turn a real", 36, VEC), txt("spacecraft into this?", 36, VEC), buff=0.2).move_to([RX, 0.2, 0])
        self.show([FadeIn(q)], keep=[self.B6], rt=0.8)

    def p_legal_8(self, t):
        v1 = View(-10, 24).at((-5.6, -0.7), 1.9)
        good = frame3(v1, lambda: A30, [None] * 3, AXES, live=False)
        mir = VGroup(good.copy()).flip(UP, about_point=[-3.0, 0, 0])
        ml = DashedLine([-3.0, -2.3, 0], [-3.0, 1.7, 0], color=WHITE, stroke_width=4)
        l1, l2 = txt("right-handed", TS, GREEN).move_to([-4.95, -2.75, 0]), txt("left-handed", TS, RED).move_to([-1.2, -2.75, 0])
        mt = txt("mirror", TS).move_to([-3.0, 2.1, 0])
        t.go("Try the right-hand")
        self.show([FadeIn(good), FadeIn(l1)], rt=0.8)
        t.at("become left-handed", FadeIn(mir), FadeIn(l2))
        t.at("in a mirror", Create(ml), FadeIn(mt))
        d = tex(r"\det A = \pm 1", size=64).move_to([RX + 0.5, 1.6, 0])
        a = tex(r"+1:\ \text{a real rotation}", size=52, color=GREEN).move_to([RX + 0.5, 0.0, 0])
        b = tex(r"-1:\ \text{a mirror image}", size=52, color=RED).move_to([RX + 0.5, -1.2, 0])
        t.at("the determinant", FadeIn(d))
        t.at("Plus one is", FadeIn(a))
        t.at("Minus one is", FadeIn(b))

    def p_legal_9(self, t):
        a = tex(r"A^{-1} = A^T", size=80, color=GREEN).move_to([0, 1.2, 0])
        b = tex(r"\det A = +1", size=80, color=GREEN).move_to([0, -1.0, 0])
        self.show([], rt=0.4)
        t.at("Its transpose", FadeIn(a))
        t.at("its determinant", FadeIn(b))
        t.do(Circumscribe(VGroup(a, b), color=VEC, stroke_width=5, buff=0.4), rt=1.6)

    # ============================================================ 6 building rotations
    def p_turn_1(self, t):
        ts = VGroup()
        for k, x in zip(range(3), (-4.4, 0, 4.4)):
            v = View(30, 25).at((x, -0.6), 1.5)
            f = frame3(v, lambda: np.eye(3), ["1", "2", "3"], [GREYN] * 3, live=False)
            f[k].arrow.set_color(VEC), f[k].lab.set_color(VEC)
            ts.add(VGroup(f, turn_arrow(v, np.eye(3)[k], 0.25, 0.72), tex(f"R_{k + 1}(a)", size=52, color=VEC).move_to([x, 2.2, 0])))
        g3 = ts[2]
        x0 = g3.get_x()
        g3.set_x(0)
        ex = tex(r"30^\circ", size=52, color=VEC).move_to([0, 2.2, 0])
        self.show([FadeIn(g3[0]), FadeIn(g3[1]), FadeIn(ex)], rt=0.8)
        t.at("any angle a", FadeOut(ex), FadeIn(g3[2]), rt=0.7)
        t.at("each of the three axes", g3.animate.set_x(x0), FadeIn(ts[0]), FadeIn(ts[1]), rt=1.6)
        t.at("the building blocks", LaggedStart(*[Indicate(g[2], color=WHITE) for g in ts], lag_ratio=0.3), rt=1.6)
        w = txt("rebuild them from a small sketch", TX).move_to([0, -2.7, 0])
        t.at("rebuild them", FadeIn(w))

    AL = 35 * DEGREES

    def p_turn_2(self, t):
        L = self.L = 3.2
        self.o, self.tv = self.top_view(L, o=(-4.2, -2.2, 0))
        self.qa = ValueTracker(0.001)
        o = self.o
        b1 = always_redraw(lambda: arrow2(o, flat(o, L, self.qa.get_value()), C1, 9, 0.3))
        b2 = always_redraw(lambda: arrow2(o, flat(o, L, self.qa.get_value() + Q), C2, 9, 0.3))
        arc = always_redraw(lambda: Arc(0.85, 0, self.qa.get_value(), arc_center=o, color=VEC, stroke_width=5))
        s1 = txt("axis 3 points at you", TX, GREY_B).move_to([RX + 0.2, 1.9, 0])
        s2 = txt("counterclockwise: positive", TX, VEC).move_to([RX + 0.2, 0.9, 0])
        pl = column(txt("plan:", TX, GREY_B), txt("1  find the shadows", TX), txt("2  write them as rows", TX), buff=0.3)
        pl.move_to([RX + 0.2, -1.2, 0])
        self.show([FadeIn(self.tv)])
        t.at("out of the screen", FadeIn(s1), Indicate(self.tv[3], color=VEC, scale_factor=1.8), rt=1.2)
        self.add(b1, b2, arc)
        t.at("turns by the angle", self.qa.animate.set_value(self.AL), rt=1.8)
        la = tex("a", color=VEC).move_to(flat(o, 1.2, self.AL / 2))
        t.at("counterclockwise", FadeIn(s2), FadeIn(la))
        t.at("Find the shadows", FadeIn(pl[:2]))
        t.at("write them as rows", FadeIn(pl[2]))
        self.kp = [self.tv, b1, b2, arc, la]

    def _sym(self, y=0.4):
        rows = [[r"\cos a", r"\sin a", "0"], [r"-\sin a", r"\cos a", "0"], ["0", "0", "1"]]
        g = Grid(rows, size=48, dx=1.5, dy=0.9).move_to([RX + 0.35, y, 0])
        for i in range(3):
            g.row(i).set_color(AXES[i])
        return g

    def p_turn_3(self, t):
        self.g3 = g = self._sym()
        sx, sy = self.shadows2(self.o, self.L, self.AL, C1)
        l1 = tex(r"\mathbf b_1", color=C1).next_to(flat(self.o, self.L, self.AL), UR, buff=0.05)
        self.show([FadeIn(l1), FadeIn(g.br)], keep=self.kp)
        t.at("the angle a with", Indicate(self.kp[4], color=WHITE, scale_factor=1.5))
        c = tex(r"\cos a", size=MS, color=C1).next_to(sx[1], DOWN, buff=0.18)
        s = tex(r"\sin a", size=MS, color=C1).next_to(sx[0], RIGHT, buff=0.15)
        t.at("along n one is", Create(sx), FadeIn(c))
        t.at("along n two is", Create(sy), FadeIn(s))
        t.at("the last entry", FadeIn(g.e[0][2]), rt=0.7)
        t.at("Row one is", FadeIn(g.e[0][0]), FadeIn(g.e[0][1]))
        t.do(Indicate(g.row(0), color=WHITE), rt=1.0)
        self.kp += [l1, g]

    def p_turn_4(self, t):
        g, o, L = self.g3, self.o, self.L
        l2 = tex(r"\mathbf b_2", color=C2).next_to(flat(o, L, self.AL + Q), UL, buff=0.05)
        sx, sy = self.shadows2(o, L, self.AL + Q, C2)
        ext = DashedLine(o, o + 2.1 * LEFT, color=GREY_D, stroke_width=4)
        self.show([FadeIn(l2), FadeIn(ext)], keep=self.kp)
        t.at("leans to the left", Indicate(self.kp[2], color=C2, scale_factor=1.05), rt=1.2)
        s = tex(r"-\sin a", size=MS, color=C2).next_to(sx[1], DOWN, buff=0.18)
        t.at("minus sine a", Create(sx), FadeIn(s), FadeIn(g.e[1][0]), rt=1.0)
        t.at("Its second shadow", Create(sy), FadeIn(g.e[1][1]), rt=1.0)
        t.do(FadeIn(g.e[1][2]), rt=0.4)
        t.at("row three is", FadeIn(g.row(2)), Indicate(self.tv[3], color=C3, scale_factor=1.8))
        name = tex("R_3(a)", size=60, color=VEC).next_to(g, UP, buff=0.35)
        t.at("we call it", FadeIn(name, scale=1.2))

    def _three(self):
        R = [[["1", "0", "0"], ["0", "c", "s"], ["0", "-s", "c"]], [["c", "0", "-s"], ["0", "1", "0"], ["s", "0", "c"]],
             [["c", "s", "0"], ["-s", "c", "0"], ["0", "0", "1"]]]
        val = {"c": np.cos(.3), "s": np.sin(.3), "-s": -np.sin(.3), "0": 0, "1": 1}
        for M, F in zip(R, (R1, R2, R3)):
            assert np.allclose([[val[x] for x in r] for r in M], F(.3))
        gs = VGroup(*[Grid(M, size=52, dx=0.95, dy=0.85) for M in R]).arrange(RIGHT, buff=0.8).move_to([0, 0.2, 0])
        nm = VGroup(*[tex(f"R_{k + 1}(a)", size=52, color=VEC).next_to(g, UP, buff=0.35) for k, g in enumerate(gs)])
        note = tex(r"c = \cos a,\quad s = \sin a", size=MS, color=GREY_B).move_to([0, -2.6, 0])
        return gs, nm, note

    def p_turn_5(self, t):
        gs, nm, note = self._three()
        self.th = (gs, nm, note)
        self.show([FadeIn(gs[2]), FadeIn(nm[2]), FadeIn(note)])

        def cross(g, k):
            return VGroup(*[SurroundingRectangle(m, color=GREY_B, buff=0.12, stroke_width=4) for m in (g.row(k), g.col(k))])
        t.at("about the first axis", FadeIn(gs[0]), FadeIn(nm[0]))
        c1 = cross(gs[0], 0)
        t.at("the first row and", Create(c1))
        t.at("about the second axis", FadeIn(gs[1]), FadeIn(nm[1]), FadeOut(c1))
        c2 = cross(gs[1], 1)
        t.at("the second row and", Create(c2))
        cs = [gs[0].e[1][1], gs[0].e[2][2], gs[1].e[0][0], gs[1].e[2][2], gs[2].e[0][0], gs[2].e[1][1]]
        t.at("two cosines", FadeOut(c2), *[Indicate(m, color=VEC, scale_factor=1.4) for m in cs])
        t.at("one sine with a plus", *[Indicate(m, color=GREEN, scale_factor=1.4) for m in (gs[0].e[1][2], gs[1].e[2][0], gs[2].e[0][1])], rt=0.9)
        t.at("one sine with a minus", *[Indicate(m, color=RED, scale_factor=1.4) for m in (gs[0].e[2][1], gs[1].e[0][2], gs[2].e[1][0])], rt=0.9)

    def p_turn_6(self, t):
        gs, nm, note = self.th
        self.show([], keep=[gs, nm, note], rt=0.4)
        plus, minus = [gs[0].e[1][2], gs[2].e[0][1], gs[1].e[2][0]], [gs[0].e[2][1], gs[2].e[1][0], gs[1].e[0][2]]
        t.at("For axes one and three", minus[0].animate.set_color(RED), minus[1].animate.set_color(RED))
        t.at("For axis two", minus[2].animate.set_color(RED))
        ctr = np.array([0, -2.2, 0])
        P = {k: ctr + 0.72 * np.array([np.cos(q), np.sin(q), 0]) for k, q in ((1, Q), (2, Q - TAU / 3), (3, Q - 2 * TAU / 3))}
        num = VGroup(*[tex(str(k), size=52, color=VEC).move_to(P[k] * np.array([1, .75, 0]) + np.array([0, -.55, 0])) for k in P])
        self_c = num.get_center()
        num.shift(np.array([0, -2.5, 0]) - self_c)
        ars = VGroup(*[arrow2(num[i].get_center() + .3 * unit(num[j].get_center() - num[i].get_center()),
                              num[j].get_center() - .3 * unit(num[j].get_center() - num[i].get_center()), WHITE, 5, 0.18)
                       for i, j in ((0, 1), (1, 2), (2, 0))])
        t.at("follow each other in a circle", FadeOut(note), FadeIn(num), Create(ars), rt=1.6)
        t.at("The plus sine", *[m.animate.set_color(GREEN) for m in plus])
        lab = [tex(f"({i},{j})", size=MS, color=GREEN).next_to(g, DOWN, buff=0.3) for g, i, j in
               ((gs[0], 2, 3), (gs[1], 3, 1), (gs[2], 1, 2))]
        for w, m, l in zip(("one two", "two three", "three one"), (plus[1], plus[0], plus[2]), (lab[2], lab[0], lab[1])):
            t.at(w, Indicate(m, color=GREEN, scale_factor=1.5), FadeIn(l), rt=0.7, nth=2 if w != "three one" else 1)

    def p_turn_7(self, t):
        L = 3.2
        o, tv = self.top_view(L, o=(-5.2, -2.2, 0))
        q = ValueTracker(0.001)
        b1 = always_redraw(lambda: arrow2(o, flat(o, L, q.get_value()), C1, 9, 0.3))
        w = txt("test it with 90°", 36, VEC).move_to([RX, 2.2, 0])
        self.show([FadeIn(tv), FadeIn(b1)])
        t.at("Test it with a case", FadeIn(w))
        t.at("ninety degrees about", q.animate.set_value(Q), rt=2.0)
        r1 = tex(r"\text{expected row 1:}\quad (0,\ 1,\ 0)", size=48, color=C1).move_to([RX - 0.1, 1.0, 0])
        t.at("so row one must be", FadeIn(r1))
        g = Grid([[r"\cos 90^\circ", r"\sin 90^\circ", "0"], [r"-\sin 90^\circ", r"\cos 90^\circ", "0"], ["0", "0", "1"]],
                 size=MS, dx=1.9, dy=0.8).move_to([RX - 0.05, -1.3, 0])
        n = Grid(np.round(R3(Q)) + 0.0, size=56, d=0, dx=1.2, dy=0.85).move_to(g)
        n.row(0).set_color(C1)
        t.at("Put ninety degrees", FadeIn(g))
        t.at("The cosine is zero", FadeOut(g), FadeIn(n), rt=1.2)
        t.at("Row one is zero", Circumscribe(n.row(0), color=VEC, stroke_width=5), rt=1.4)
        ok = tex(r"\checkmark", size=80, color=GREEN).next_to(n, RIGHT, buff=0.3)
        t.at("It works", FadeIn(ok, scale=1.5))

    def p_turn_8(self, t):
        P = Grid([["c", "s"], ["-s", "c"]], size=60, dx=1.1, dy=0.95).move_to([-3.4, 0.6, 0])
        A = Grid([["c", "-s"], ["s", "c"]], size=60, dx=1.1, dy=0.95).move_to([3.4, 0.6, 0])
        for g in (P, A):
            for i, j in ((0, 1), (1, 0)):
                g.e[i][j].set_color(VEC)
        l1, l2 = txt("passive: the frame turns", TX).move_to([-3.4, 2.1, 0]), txt("active: the vector turns", TX).move_to([3.4, 2.1, 0])
        self.show([FadeIn(P), FadeIn(l1)])
        t.at("the active view", FadeIn(l2), FadeIn(A.br), FadeIn(A.e[0][0]), FadeIn(A.e[1][1]))
        t.at("change places", *[FadeIn(A.e[i][j], scale=1.6) for i, j in ((0, 1), (1, 0))])
        w = VGroup(txt("WMAP spacecraft: a star tracker correction", TX, RED), txt("had the wrong sign", TX, RED))
        w.arrange(DOWN, buff=0.2).move_to([0, -1.4, 0])
        t.at("WMAP spacecraft", FadeIn(w))
        k = txt("from a book or a library: 90° test first", TX, VEC).move_to([0, -2.6, 0])
        t.at("from a book or a library", FadeIn(k))

    def p_turn_9(self, t):
        s = column(txt("1   draw the axes", 38), txt("2   find the shadows", 38), txt("3   write them as rows", 38),
                   txt("4   check with 90°", 38, VEC), buff=0.55).move_to([0, -0.1, 0])
        t.go("draw the axes")
        self.show([FadeIn(s[0], shift=0.3 * RIGHT)], rt=0.7)
        for r, w in zip(s[1:], ("find the shadows", "write them as rows", "check the result")):
            t.at(w, FadeIn(r, shift=0.3 * RIGHT), rt=0.7)

    # ============================================================ 7 combining turns
    def p_chain_1(self, t):
        names = (("stars", GREYN, "N"), ("body", WHITE, "B"), ("tracker", BLUE_B, "T"))
        fr = VGroup()
        for x, (n, c, s), ang in zip((-4.6, 0, 4.6), names, (0, 30, 75)):
            v = View(25, 25).at((x, -0.7), 1.25)
            f = frame3(v, lambda ang=ang: A_ax([.3, .2, 1], ang * DEGREES), [None] * 3,
                       [GREYN] * 3 if s == "N" else AXES if s == "B" else [BLUE_B] * 3, live=False)
            fr.add(VGroup(f, txt(n, 34, c).move_to([x, 1.7, 0])))
        links = VGroup(*[arrow2([x, 1.7, 0], [x + 1.5, 1.7, 0], VEC, 6, 0.24) for x in (-3.4, 1.1)])
        self.show([FadeIn(fr[0]), FadeIn(fr[1])])
        t.at("it has its own axes", FadeIn(fr[2], shift=0.4 * LEFT))
        t.at("three frames", LaggedStart(*[Indicate(g[1], color=VEC) for g in fr], lag_ratio=0.35), rt=1.8)
        t.at("from one end to the other", Create(links[0]), Create(links[1]), rt=1.4)
        w = txt("How do the matrices combine?", TX, VEC).move_to([0, -2.6, 0])
        t.at("how to combine", FadeIn(w))

    def _boxes(self, names, xs, y=1.3):
        b = VGroup(*[VGroup(Circle(0.5, color=WHITE, stroke_width=5), tex(n, size=56)).move_to([x, y, 0]) for n, x in zip(names, xs)])
        for q in b:
            q[1].move_to(q[0])
        return b

    def _link(self, a, b, label):
        ar = arrow2(a.get_right() + .1 * RIGHT, b.get_left() + .1 * LEFT, VEC, 6, 0.24)
        return VGroup(ar, tex(label, size=52, color=VEC).next_to(ar, UP, buff=0.15))

    def p_chain_2(self, t):
        self.bx = self._boxes("FGH", (-4.5, 0, 4.5))
        self.l1, self.l2 = self._link(self.bx[0], self.bx[1], "A_{GF}"), self._link(self.bx[1], self.bx[2], "A_{HG}")
        e = [tex(r"\mathbf r_G", "=", r"A_{GF}", r"\,\mathbf r_F", size=56), tex(r"\mathbf r_H", "=", r"A_{HG}", r"\,\mathbf r_G", size=56),
             tex(r"\mathbf r_H", "=", r"A_{HG}", r"A_{GF}", r"\,\mathbf r_F", size=64)]
        e[0].move_to([-3.2, -0.5, 0]), e[1].move_to([3.2, -0.5, 0]), e[2].move_to([0, -1.75, 0])
        t.go("three frames")
        self.show([LaggedStart(*[FadeIn(b, scale=1.3) for b in self.bx], lag_ratio=0.3)], rt=1.4)
        t.at("The first matrix", FadeIn(self.l1), FadeIn(e[0]))
        t.at("The second matrix", FadeIn(self.l2), FadeIn(e[1]))
        t.at("So you multiply", FadeIn(e[2][3:]), rt=0.8)
        t.at("and then you multiply", FadeIn(e[2][:3]), rt=0.8)
        br = Brace(e[2][2:4], DOWN, color=VEC, buff=0.12)
        lab = tex("A_{HF}", size=56, color=VEC).next_to(br, DOWN, buff=0.1)
        t.at("make a single matrix", FadeIn(br), FadeIn(lab))
        t.at("directly from F to H", Indicate(self.bx[0], color=VEC), Indicate(self.bx[2], color=VEC), rt=1.2)

    def p_chain_3(self, t):
        f = MathTex(r"A_{HF}=A_{HG}\,A_{GF}", font_size=84).move_to([0, -0.9, 0])
        g = f[0]                                          # glyphs: A H F = A H G A G F
        self.f3 = f
        self.show([FadeIn(f)], keep=[self.bx, self.l1, self.l2])
        t.at("The first turn stands", Indicate(g[7:10], color=VEC), Indicate(self.l1, color=WHITE), rt=1.4)
        w = txt("first turn", TS, VEC).next_to(g[7:10], DOWN, buff=0.4)
        t.do(FadeIn(w), rt=0.5)
        w2 = txt("next turn", TS).next_to(g[4:7], DOWN, buff=0.4)
        t.at("Every new turn", FadeIn(w2), Indicate(g[4:7], color=VEC), rt=1.2)
        t.at("that touch each other", FadeOut(w), FadeOut(w2), g[6].animate.set_color(RED), g[8].animate.set_color(RED))
        ul = VGroup(*[Line(m.get_corner(DL) + .12 * DOWN, m.get_corner(DR) + .12 * DOWN, color=RED, stroke_width=5) for m in (g[6], g[8])])
        t.at("here G and G", Create(ul))
        bad = MathTex(r"A_{GF}\,A_{HG}", font_size=64, color=GREY_B).move_to([0, -2.5, 0])
        bc = strike(bad)
        t.at("they don't match", FadeIn(bad), Create(bc))

    def _book(self, box, getR, axes=True):
        v = View(-78, 30)
        pts = [np.array(p) for p in ((-.8, -.8, -.7), (.8, .8, .8), (-.8, .8, .7), (.8, -.8, -.7))]
        v.fit(pts, box, pad=0.25)
        b = book(v, getR)
        ax = frame3(v, lambda: 1.0 * np.asarray(getR()), ["1", "2", "3"], AXES, live=True)
        return v, b, ax

    def _two_turns(self):
        """The book that turns about axis 1 and axis 3, in the order self.order."""
        self.k1, self.k3 = ValueTracker(0), ValueTracker(0)
        self.order = "13"

        def getR():
            a1, a3 = self.k1.get_value() * Q, self.k3.get_value() * Q
            return R3(a3) @ R1(a1) if self.order == "13" else R1(a1) @ R3(a3)
        self.vb, self.bk, self.bax = self._book((-6.4, 0.6, -3.0, 2.8), getR)

    def p_chain_4(self, t):
        self._two_turns()
        try_ = txt("Try it with a book", 38, VEC).move_to([RX + 0.6, 2.1, 0])
        s = column(txt("cover up, spine on the left", TX), txt("axis 1: right", TX, C1), txt("axis 2: away from you", TX, C2),
                   txt("axis 3: up", TX, C3), buff=0.4).move_to([RX + 0.15, -0.3, 0])
        self.show([], rt=0.4)
        t.at("you can try that", FadeIn(try_))
        t.at("Take a book", FadeIn(self.bk))
        t.at("the cover facing up", FadeIn(s[0]))
        for i, w in enumerate(("Axis one points", "axis two points", "axis three points")):
            t.at(w, GrowArrow(self.bax[i].arrow), FadeIn(self.bax[i].lab), FadeIn(s[i + 1]), rt=0.8)
        self.add(self.bax)

    def _steps(self, a, b):
        return column(txt(a, TX), txt(b, TX), buff=0.5).move_to([RX + 0.1, 0.9, 0])

    def p_chain_5(self, t):
        s = self._steps("1.  90° about axis 1", "2.  90° about its own axis 3")
        s[0][-5:].set_color(C1), s[1][-5:].set_color(C3)
        self.show([], keep=[self.bk, self.bax], rt=0.4)
        t.at("ninety degrees about axis one", FadeIn(s[0]), Indicate(self.bax[0].arrow, color=C1), rt=0.8)
        t.at("the cover comes up", self.k1.animate.set_value(1), rt=2.0)
        t.at("about its own axis three", FadeIn(s[1]), Indicate(self.bax[2].arrow, color=C3), rt=0.8)
        t.at("Turn it counterclockwise", self.k3.animate.set_value(1), rt=2.0)
        r = column(txt("standing on its spine,", TX, VEC), txt("cover facing you", TX, VEC), buff=0.2).move_to([RX + 0.5, -1.4, 0])
        t.at("standing on its spine", FadeIn(r))

    def p_chain_6(self, t):
        self.show([self.k1.animate.set_value(0), self.k3.animate.set_value(0)], keep=[self.bk, self.bax], rt=1.4)
        self.order = "31"
        s = self._steps("1.  90° about axis 3", "2.  90° about its own axis 1")
        s[0][-5:].set_color(C3), s[1][-5:].set_color(C1)
        t.at("First ninety degrees", FadeIn(s[0]), rt=0.6)
        t.at("counterclockwise on the table", self.k3.animate.set_value(1), rt=2.0)
        t.at("about its own axis one", FadeIn(s[1]), Indicate(self.bax[0].arrow, color=C1), rt=0.8)
        t.at("points away from you", self.k1.animate.set_value(1), rt=2.0)
        r = column(txt("upright,", TX, VEC), txt("spine towards you", TX, VEC), buff=0.2).move_to([RX + 0.5, -1.4, 0])
        t.at("stands upright", FadeIn(r))

    def p_chain_7(self, t):
        g = []
        for x, M, s in ((-3.4, A_13, r"R_3\,R_1"), (3.4, A_31, r"R_1\,R_3")):
            v, b, ax = self._book((x - 2.6, x + 2.6, -0.9, 2.8), lambda M=M: M)
            [m.clear_updaters() for m in (b, *ax)]
            ax2 = VGroup(*[m.arrow for m in ax])
            f = VGroup(tex(s + "=", size=52), Grid(M, size=MS, d=0, dx=0.85, dy=0.62)).arrange(RIGHT, buff=0.25).move_to([x, -2.0, 0])
            g.append((b, ax2, f))
        self.show([FadeIn(g[0][0]), FadeIn(g[0][1]), FadeIn(g[1][0]), FadeIn(g[1][1])])
        t.at("If you multiply R three", FadeIn(g[0][2]))
        t.at("R one by R three", FadeIn(g[1][2]))
        ne = tex(r"\neq", size=84, color=RED).move_to([0, -1.0, 0])
        t.at("With ordinary numbers", FadeIn(ne, scale=1.5))
        t.at("With rotations it does", Indicate(ne, color=RED, scale_factor=1.4))

    def p_chain_8(self, t):
        self.bx = self._boxes("FGHK", (-5.4, -1.8, 1.8, 5.4))
        self.lk = [self._link(self.bx[i], self.bx[i + 1], s) for i, s in enumerate(("A_{GF}", "A_{HG}", "A_{KH}"))]
        self.f8 = MathTex(r"A_{HF}=A_{HG}\,A_{GF}", font_size=76).move_to([0.6, -1.2, 0])
        self.show([FadeIn(self.bx[:3]), FadeIn(self.lk[0]), FadeIn(self.lk[1]), FadeIn(self.f8)])
        t.at("a fourth frame K", FadeIn(self.bx[3], scale=1.4), FadeIn(self.lk[2]))
        q = txt("where?", TX, VEC).move_to([0, -2.6, 0])
        t.at("Where do you put", FadeIn(q))

    def p_chain_9(self, t):
        f = MathTex(r"A_{KF}=A_{KH}\,A_{HG}\,A_{GF}", font_size=76).move_to([0, -1.2, 0])
        g = f[0]                                           # A K F = A K H A H G A G F
        self.show([FadeIn(g[7:])], keep=[self.bx, *self.lk], rt=0.8)
        t.at("A K H", FadeIn(g[4:7], shift=0.6 * RIGHT), rt=0.8)
        t.at("H meets H", g[6].animate.set_color(RED), g[8].animate.set_color(RED), rt=0.7)
        t.at("G meets G", g[9].animate.set_color(BLUE_B), g[11].animate.set_color(BLUE_B), rt=0.7)
        t.at("K and F", g[5].animate.set_color(VEC), g[12].animate.set_color(VEC))
        t.at("exactly the matrix", FadeIn(g[:4]), Indicate(self.bx[0], color=VEC), Indicate(self.bx[3], color=VEC), rt=1.2)

    def p_chain_10(self, t):
        f = VGroup(txt("newest", TX, GREY_B), tex(r"\cdots\ A_{KH}\ A_{HG}\ A_{GF}", size=76), txt("first", TX, VEC))
        f[1].move_to([0, 0.8, 0])
        f[0].next_to(f[1], DOWN, buff=0.4).align_to(f[1], LEFT)
        f[2].next_to(f[1], DOWN, buff=0.4).align_to(f[1], RIGHT)
        w = txt("the order matters", 40, VEC, weight="BOLD").move_to([0, -1.9, 0])
        self.show([FadeIn(f[1])])
        t.at("The first turn", FadeIn(f[2]), rt=0.7)
        t.at("each new one", FadeIn(f[0]), rt=0.7)
        t.at("the order matters", FadeIn(w, scale=1.2))

    # ============================================================ 8 Euler's theorem
    def p_euler_1(self, t):
        self._two_turns()
        s = self._steps("first about axis 1", "then about axis 3").shift(0.6 * UP)
        self.show([FadeIn(self.bk), FadeIn(self.bax)])
        self.add(self.bk, self.bax)
        t.at("one about axis one", FadeIn(s[0]), self.k1.animate.set_value(1), rt=1.4)
        t.at("one about axis three", FadeIn(s[1]), self.k3.animate.set_value(1), rt=1.4)
        t.at("lay it flat again", self.k1.animate.set_value(0), self.k3.animate.set_value(0), rt=1.4)
        self.ghost = VGroup(*[arrow2(self.vb.p([0, 0, 0]), self.vb.p(A_13[i]), AXES[i], 12, 0.3).set_opacity(0.35) for i in range(3)])
        g = txt("goal: the faint axes", TS, GREY_B).move_to([RX + 0.5, -0.4, 0])
        t.at("the same final position", FadeIn(self.ghost), FadeIn(g))
        w = column(txt("in one smooth motion?", TX, VEC)).move_to([RX + 0.5, -1.7, 0])
        t.at("one smooth motion", FadeIn(w))

    def p_euler_2(self, t):
        q = column(txt("one axis,", 40, VEC), txt("one spin?", 40, VEC), buff=0.25).move_to([RX + 0.5, 0.2, 0])
        self.show([FadeIn(q)], keep=[self.bk, self.bax, self.ghost], rt=0.8)

    def p_euler_3(self, t):
        a = txt("Euler's theorem", 48, VEC, weight="BOLD").move_to([0, 1.8, 0])
        P = [np.array(p) for p in ([-5.2, -1.2, 0], [-3.2, 0.3, 0], [-1.0, -1.6, 0], [1.2, 0.2, 0], [3.0, -1.4, 0], [5.0, -0.4, 0])]
        wig = VMobject(color=GREY_B, stroke_width=5).set_points_smoothly(P)
        s, e = Dot(P[0], radius=0.14), Dot(P[-1], radius=0.14)
        l1, l2 = txt("start", TS).next_to(s, DOWN, buff=0.25), txt("end", TS).next_to(e, DOWN, buff=0.25)
        one = ArcBetweenPoints(P[0], P[-1], angle=0.7, color=VEC, stroke_width=8)
        w1 = txt("any sequence of turns", TS, GREY_B).move_to([0.9, 0.75, 0])
        w2 = txt("one turn about one fixed axis", TX, VEC).move_to([0, -2.85, 0])
        self.show([FadeIn(s), FadeIn(e), FadeIn(l1), FadeIn(l2)])
        t.at("However complicated", Create(wig), FadeIn(w1), rt=2.2)
        t.at("with one turn", Create(one), FadeIn(w2), rt=1.6)
        t.at("Euler's theorem", FadeIn(a, scale=1.2))

    def p_euler_4(self, t):
        c = np.array([-3.7, -2.6, 0])
        top = VGroup(Polygon(c, c + np.array([-1.7, 2.2, 0]), c + np.array([1.7, 2.2, 0]), color=BLUE_D, fill_color=BLUE_E,
                             fill_opacity=1, stroke_width=4),
                     Ellipse(width=3.4, height=0.9, color=BLUE_D, fill_color=BLUE_D, fill_opacity=1, stroke_width=4).move_to(c + 2.2 * UP),
                     Line(c + 2.2 * UP, c + 3.3 * UP, color=GREY_B, stroke_width=12))
        ax = arrow2(c, c + 4.9 * UP, VEC, 7, 0.3)
        le = tex(r"\mathbf e", color=VEC, size=56).next_to(ax.get_end(), RIGHT, buff=0.15)
        ph = ValueTracker(0)
        dots = always_redraw(lambda: VGroup(*[Dot(c + 2.2 * UP + np.array([1.3 * np.cos(ph.get_value() + k), 0.34 * np.sin(ph.get_value() + k), 0]),
                                                  radius=0.12, color=col) for k, col in ((0, C1), (2.1, C2), (4.2, WHITE))]))
        self.show([FadeIn(top), FadeIn(dots)])
        t.at("a spinning top", ph.animate(rate_func=linear).set_value(5), rt=2.4)
        t.at("the points on the axis", GrowArrow(ax), FadeIn(le), ph.animate(rate_func=linear).set_value(8), rt=1.6)
        f = tex(r"A\,\mathbf e = \mathbf e", size=84, color=VEC).move_to([RX, 1.0, 0])
        t.at("before and after", ph.animate(rate_func=linear).set_value(12), rt=1.8)
        t.at("times e gives e again", FadeIn(f, scale=1.2))
        w = column(txt("e: an eigenvector of A", TX), txt("its eigenvalue: 1", TX), buff=0.3).move_to([RX, -0.8, 0])
        t.at("an eigenvector", FadeIn(w[0]))
        t.at("eigenvalue is one", FadeIn(w[1]), rt=0.7)

    def p_euler_5(self, t):
        a = ValueTracker(0)
        getR = lambda: A_ax(E_BOOK, a.get_value() * 120 * DEGREES)  # noqa: E731
        v, bk, bax = self._book((-6.4, 0.6, -3.0, 2.8), getR)
        ev = VGroup(DashedLine(v.p(-0.9 * E_BOOK), v.p(1.15 * E_BOOK), color=VEC, stroke_width=6))
        le = tex(r"\mathbf e", color=VEC, size=52).next_to(v.p(1.15 * E_BOOK), RIGHT, buff=0.1)
        X = RX + 0.4
        e = tex(r"\mathbf e = \tfrac{1}{\sqrt 3}\,(1,\,-1,\,1)", size=52, color=VEC).move_to([X, 2.2, 0])
        ang = tex(r"\varphi = 120^\circ", size=52, color=VEC).move_to([X, 1.25, 0])
        self.show([FadeIn(bk), FadeIn(self.ghost)])
        self.add(bk)
        t.at("the axis one", FadeIn(e), Create(ev), FadeIn(le))
        t.at("The angle is", FadeIn(ang))
        M = Grid(A_13, size=MS, d=0, dx=0.78, dy=0.68)
        i = Grid([["1"], ["-1"], ["1"]], size=MS, color=VEC, dy=0.68)
        o = Grid([["1"], ["-1"], ["1"]], size=MS, color=VEC, dy=0.68)
        eq = VGroup(M, i, tex("="), o).arrange(RIGHT, buff=0.18).move_to([X, -0.7, 0])
        t.at("check the axis by hand", FadeIn(M), FadeIn(i))
        for k, w in enumerate(("the third number", "then minus the first", "then minus the second")):
            t.at(w, Indicate(M.row(k), color=WHITE, scale_factor=1.1), Indicate(i.e[(2, 0, 1)[k]][0], color=WHITE, scale_factor=1.4), rt=0.8)
        t.at("That gives", FadeIn(eq[2:]))
        t.at("Now watch", a.animate(rate_func=smooth).set_value(1), rt=3.0)
        ok = txt("the same final attitude", TX, GREEN).move_to([X, -2.4, 0])
        t.at("exactly on the faint", FadeIn(ok))

    def _split(self):
        """The vector x, split along and across the axis (a drawing in perspective)."""
        c = np.array([-3.8, -2.7, 0])
        ctr = c + 2.9 * UP
        rx, ry = 2.2, 0.62
        th = ValueTracker(-0.35)
        pt = lambda q: ctr + np.array([rx * np.cos(q), ry * np.sin(q), 0])  # noqa: E731
        ax = arrow2(c, c + 4.9 * UP, VEC, 7, 0.3)
        le = tex(r"\mathbf e", color=VEC, size=52).next_to(ax.get_end(), RIGHT, buff=0.15)
        ring = Ellipse(width=2 * rx, height=2 * ry, color=GREY_B, stroke_width=4).move_to(ctr)
        return c, ctr, th, pt, ax, le, ring

    def p_euler_6(self, t):
        c, ctr, th, pt, ax, le, ring = self._split()
        x = arrow2(c, pt(-0.35), WHITE, 9, 0.3)
        lx = tex(r"\mathbf x", size=52).next_to(pt(-0.35), DR, buff=0.08)
        par = arrow2(c, ctr, BLUE_B, 12, 0.3)
        per = arrow2(ctr, pt(-0.35), GREEN, 9, 0.3)
        self.show([GrowArrow(ax), FadeIn(le)])
        t.at("the other way", FadeIn(tex(r"\mathbf e,\ \varphi \ \longrightarrow\ A\,?", size=64).move_to([RX, 1.9, 0])))
        t.at("Take any vector", GrowArrow(x), FadeIn(lx))
        w = [column(txt("part along the axis", TX, BLUE_B), tex(r"\mathbf x_{\parallel}", size=60, color=BLUE_B), buff=0.2),
             column(txt("part across the axis", TX, GREEN), tex(r"\mathbf x_{\perp}", size=60, color=GREEN), buff=0.2)]
        w[0].move_to([RX, 0.1, 0]), w[1].move_to([RX, -1.7, 0]).align_to(w[0], LEFT)
        t.at("One part lies", GrowArrow(par), FadeIn(w[0]))
        t.at("The other part", GrowArrow(per), FadeIn(w[1]))
        self.sp = [ax, le, par, x, lx, per]

    def p_euler_7(self, t):
        """Looking down the axis: the across part on its circle, with its two new pieces."""
        o, R = np.array([-3.5, -0.2, 0]), 2.4
        ph = 50 * DEGREES
        circ = Circle(R, color=GREY_B, stroke_width=4).move_to(o)
        dot = VGroup(Circle(0.16, color=VEC, stroke_width=4), Dot(radius=0.06, color=VEC)).move_to(o)
        xp = arrow2(o, flat(o, R, 0), GREEN, 8, 0.28)
        ex = arrow2(o, flat(o, R, Q), GREY_B, 6, 0.26)
        lx = tex(r"\mathbf x_\perp", color=GREEN).next_to(flat(o, R, 0), DOWN, buff=0.22).shift(0.35 * LEFT)
        lex = tex(r"\mathbf e\times\mathbf x_\perp", color=GREY_B).next_to(flat(o, 0.72 * R, Q), LEFT, buff=0.15)
        new = arrow2(o, flat(o, R, -ph), WHITE, 9, 0.3)
        px, py = o + R * np.cos(ph) * RIGHT, o + R * np.sin(ph) * DOWN
        c_ = Line(o, px, color=GREEN, stroke_width=14).set_opacity(.8)
        s_ = Line(o, py, color=RED, stroke_width=14).set_opacity(.8)
        d = VGroup(DashedLine(flat(o, R, -ph), px, color=GREEN, stroke_width=4), DashedLine(flat(o, R, -ph), py, color=RED, stroke_width=4))
        w = column(txt("along the axis:", TX, BLUE_B), tex(r"\mathbf x_\parallel \ \text{ stays}", size=52, color=BLUE_B),
                   txt("across the axis:", TX), tex(r"\cos\varphi\ \mathbf x_\perp", size=56, color=GREEN),
                   tex(r"-\,\sin\varphi\ (\mathbf e\times\mathbf x_\perp)", size=56, color=RED), buff=0.35).move_to([RX, 0, 0])
        cap = txt("seen along the axis", TS, GREY_B).move_to([-3.5, -2.9, 0])
        t.go("doesn't change at all")
        self.show([FadeIn(w[:2])], keep=self.sp, rt=0.9)
        t.go("The perpendicular part")
        self.show([FadeIn(circ), FadeIn(dot), FadeIn(xp), FadeIn(lx), FadeIn(cap), FadeIn(w[2])], keep=[w[0], w[1]])
        t.at("After a turn by", GrowArrow(new), rt=1.0)
        t.at("cosine phi times itself", Create(c_), Create(d[0]), FadeIn(w[3]))
        t.at("minus sine phi", Create(s_), Create(d[1]), FadeIn(w[4]))
        t.at("the cross product", GrowArrow(ex), FadeIn(lex))

    def p_euler_8(self, t):
        o1, o2 = np.array([-3.4, -0.2, 0]), np.array([3.4, -0.2, 0])
        a = ValueTracker(0)

        def ride(o, plat, world):
            r = VGroup(Circle(1.15, color=WHITE, fill_color="#5a3f7a", fill_opacity=1, stroke_width=4).move_to(o),
                       *[Line(o, flat(o, 1.15, plat + k * TAU / 6), color=GREY_B, stroke_width=4) for k in range(6)],
                       Dot(flat(o, 0.75, plat + 0.5), radius=0.16, color=YELLOW))
            trees = VGroup(*[Triangle(color=GREEN, fill_color=GREEN_E, fill_opacity=1, stroke_width=4).scale(0.26)
                             .move_to(flat(o, 2.0, world + k * TAU / 5)) for k in range(5)])
            return VGroup(r, trees)
        g1 = always_redraw(lambda: ride(o1, a.get_value(), 0))
        g2 = always_redraw(lambda: ride(o2, 0, -a.get_value()))
        l1, l2 = txt("seen from outside", TX).move_to([-3.4, 2.5, 0]), txt("seen from the ride", TX, VEC).move_to([3.4, 2.5, 0])
        w = txt("the frame turns forwards, the world turns backwards", TX).move_to([0, -2.85, 0])
        t.go("we use the passive view")
        self.show([FadeIn(g1), FadeIn(l1)])
        t.at("The frame turns forwards", a.animate(rate_func=linear).set_value(1.2), rt=1.8)
        t.at("when you sit in that", FadeIn(g2), FadeIn(l2), rt=0.8)
        t.at("everything outside", a.animate(rate_func=linear).set_value(2.4), rt=1.8)
        t.at("a merry-go-round", FadeIn(w), a.animate(rate_func=linear).set_value(5.2), rt=3.6)

    def _formula(self, y=1.6, size=56):
        f = tex(r"A(\mathbf e,\varphi)=", r"\cos\varphi\, I", r"\,-\,\sin\varphi\,[\mathbf e\times]", r"\,+\,(1-\cos\varphi)\,\mathbf e\,\mathbf e^T",
                size=size).move_to([0, y, 0])
        f[1].set_color(GREEN), f[2].set_color(RED), f[3].set_color(BLUE_B)
        return f

    def p_euler_9(self, t):
        f = self._formula()
        self.show([FadeIn(f)], rt=1.4)
        w1 = VGroup(txt("keep the part along the axis,", TX), txt("shrink the rest by the cosine", TX)).arrange(DOWN, buff=0.15)
        w1.move_to([-3.2, -1.9, 0])
        w2 = VGroup(txt("the sideways part,", TX, RED), txt("with its minus sign", TX, RED)).arrange(DOWN, buff=0.15).move_to([3.4, -1.9, 0])
        t.at("The first and the last", Indicate(f[1], color=WHITE), Indicate(f[3], color=WHITE), FadeIn(w1), rt=1.4)
        t.at("The middle term", Indicate(f[2], color=WHITE), FadeIn(w2), rt=1.2)
        X = tex(r"[\mathbf e\times]\,\mathbf x = \mathbf e\times\mathbf x", size=56, color=RED).move_to([0, 0.0, 0])
        t.at("The brackets", FadeIn(X))

    def p_euler_10(self, t):
        f = self._formula(2.25, 48)
        g1 = Grid([[r"\cos a", "0", "0"], ["0", r"\cos a", "0"], ["0", "0", "1"]], size=MS, dx=1.25, dy=0.75)
        g2 = Grid([["0", r"\sin a", "0"], [r"-\sin a", "0", "0"], ["0", "0", "0"]], size=MS, dx=1.45, dy=0.75)
        for x in (.3, 1.1):
            e = np.array([0, 0, 1.0])
            assert np.allclose(np.cos(x) * np.eye(3) + (1 - np.cos(x)) * np.outer(e, e), np.diag([np.cos(x), np.cos(x), 1]))
            assert np.allclose(-np.sin(x) * skew(e), [[0, np.sin(x), 0], [-np.sin(x), 0, 0], [0, 0, 0]])
        [g1.e[i][i].set_color(GREEN if i < 2 else BLUE_B) for i in range(3)]
        g2.e[0][1].set_color(RED), g2.e[1][0].set_color(RED)
        s = VGroup(g1, tex("+", size=60), g2).arrange(RIGHT, buff=0.4).move_to([0, 0.35, 0])
        r = Grid([[r"\cos a", r"\sin a", "0"], [r"-\sin a", r"\cos a", "0"], ["0", "0", "1"]], size=MS, dx=1.45, dy=0.7)
        res = VGroup(tex("=", size=60), r, tex(r"= R_3(a)", size=60, color=VEC)).arrange(RIGHT, buff=0.35).move_to([0.2, -2.0, 0])
        self.show([FadeIn(f)])
        e3 = tex(r"\mathbf e = (0,0,1)", size=MS, color=VEC).move_to([0, 0.4, 0])
        t.at("Take the third axis", FadeIn(e3))
        t.at("The formula then gives", FadeOut(e3), FadeIn(g1), rt=0.8)
        t.at("plus sine a above", FadeIn(s[1]), FadeIn(g2))
        t.at("a one in the corner", Indicate(g1.e[2][2], color=WHITE, scale_factor=1.5))
        t.at("That is R three", FadeIn(res))
        t.at("special cases", Circumscribe(res[2], color=VEC, stroke_width=5), rt=1.6)

    def p_euler_11(self, t):
        a = ValueTracker(0)
        e = unit([0.5, 0.3, 1.0])
        v = View(25, 22).fit([np.zeros(3), 1.45 * e, *[A_ax(e, q)[i] for q in np.linspace(0, 1.6, 8) for i in range(3)]], LBOX, pad=0.5)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: A_ax(e, a.get_value()), [None] * 3, AXES)
        ev = Vec3(v, lambda: 1.45 * e, VEC, r"\mathbf e", sw=9, tip=0.3, live=False)
        s = column(txt("any attitude", 38), txt("= one turn, one angle,", 38), txt("one axis", 38), buff=0.25).move_to([RX, 1.0, 0])
        f = tex(r"A\,\mathbf e=\mathbf e", size=72, color=VEC).move_to([RX, -1.5, 0])
        self.show([FadeIn(N), FadeIn(B), FadeIn(ev)])
        self.add(B, ev)
        t.at("is one turn", a.animate.set_value(1.5), FadeIn(s), rt=2.6)
        t.at("the axis is the direction", FadeIn(f), Indicate(ev.arrow, color=VEC, scale_factor=1.08), rt=1.2)

    # ============================================================ 9 the angle back
    def p_back_1(self, t):
        e = unit([0.4, 0.2, 1.0])
        M = A_ax(e, 35 * DEGREES)
        v = View(25, 25).fit([np.zeros(3), *1.1 * np.eye(3), *1.1 * M], LBOX, pad=0.5)
        want = frame3(v, lambda: 1.1 * np.eye(3), [None] * 3, [GREYN] * 3, live=False)
        is_ = frame3(v, lambda: 1.1 * M, [None] * 3, AXES, live=False)
        w1, w2 = txt("where it should be", TX, GREYN).move_to([RX, 1.8, 0]), txt("where it is", TX).move_to([RX, 1.0, 0])
        w2.set_color_by_gradient(C1, C2, C3)
        self.show([FadeIn(is_)], rt=0.8)
        t.at("where the spacecraft is", FadeIn(w2), is_.animate(rate_func=there_and_back).scale(1.05), rt=1.0)
        t.at("where it should be", FadeIn(want), FadeIn(w1))
        q = VGroup(txt("How big is the error?", 36, VEC), txt("one number: the angle", TX)).arrange(DOWN, buff=0.35).move_to([RX, -1.0, 0])
        t.at("how big that error", FadeIn(q[0]))
        arcs = VGroup(*[arc3(v, np.eye(3)[i], M[i], 0.95, VEC) for i in range(2)])
        t.at("the angle of the single", FadeIn(q[1]), Create(arcs))

    def p_back_2(self, t):
        s = ValueTracker(0)
        ANG = 100 * DEGREES
        ee = lambda: unit([np.cos(s.get_value()) * 0.9, np.sin(s.get_value()) * 0.9, 0.5 + 0.35 * np.sin(2 * s.get_value())])  # noqa: E731
        getR = lambda: A_ax(ee(), ANG)  # noqa: E731
        v = View(35, 22)
        smp = [np.zeros(3), *np.eye(3)]
        for q in np.linspace(0, TAU, 25):
            s.set_value(q)
            smp += [*getR(), 1.3 * ee()]
        s.set_value(0)
        v.fit(smp, LBOX, pad=0.45)
        B, ev = frame3(v, getR, [None] * 3, AXES), Vec3(v, lambda: 1.3 * ee(), VEC, r"\mathbf e", sw=8)
        cells = [[DecimalNumber(0, 2, font_size=48) for _ in range(3)] for _ in range(3)]
        br = Grid([["-0.00"] * 3] * 3, size=48, dx=1.5, dy=0.85).move_to([RX, 0.8, 0])

        def put(m, i, j):
            m.set_value(r2(getR()[i, j]))
            m.set_color(VEC if i == j else WHITE)
            m.move_to(br.e[i][j]).align_to(br.e[i][j], RIGHT)
        for i in range(3):
            for j in range(3):
                put(cells[i][j], i, j)
                cells[i][j].add_updater(lambda m, i=i, j=j: put(m, i, j))
        nums = VGroup(*[m for r in cells for m in r])
        diag = VGroup(*[SurroundingRectangle(br.e[i][i], color=VEC, buff=0.1, stroke_width=4) for i in range(3)])
        tr = tex(rf"\text{{trace}} = {np.trace(getR()):.2f}", size=60, color=VEC).move_to([RX, -1.5, 0])
        self.show([FadeIn(B), FadeIn(ev), FadeIn(br.br), FadeIn(nums)])
        self.add(B, ev, nums)
        t.at("on the diagonal", Create(diag))
        t.at("called the trace", FadeIn(tr), FadeOut(diag))
        t.at("when I move the axis", s.animate(rate_func=linear).set_value(TAU), rt=8.0)
        w = txt("it depends only on the angle", TX).move_to([RX, -2.5, 0])
        t.at("depends on the angle", FadeIn(w), Indicate(tr, color=WHITE))
        for m in nums:
            m.clear_updaters()

    def p_back_3(self, t):
        f = tex(r"\varphi = \arccos\big(\,?\,\big)", size=80, color=VEC).move_to([0, 1.2, 0])
        w = txt("a simple function of the trace", TX, GREY_B).move_to([0, 0.1, 0])
        card = VGroup(RoundedRectangle(width=6.6, height=1.7, corner_radius=0.15, color=GREEN, stroke_width=5),
                      VGroup(txt("Derivation D1", 38, GREEN, weight="BOLD"), txt("in the lesson: yours to find", TX)).arrange(DOWN, buff=0.2))
        card[1].move_to(card[0])
        card.move_to([0, -1.8, 0])
        self.show([], rt=0.4)
        t.at("the inverse cosine", FadeIn(f), FadeIn(w))
        t.at("derivation D one", FadeIn(card, scale=1.1))

    def p_back_4(self, t):
        bx = lambda m, c=WHITE: VGroup(SurroundingRectangle(m, color=c, buff=0.25, stroke_width=4, corner_radius=0.1), m)  # noqa: E731
        s = VGroup(bx(tex(r"\varphi = 10^{-8}", size=52)), bx(txt("matrix", TX)), bx(tex(r"\arccos", size=52)), bx(tex("?", size=64, color=VEC), VEC))
        s.arrange(RIGHT, buff=1.0).move_to([0, 0.6, 0])
        ar = [arrow2(s[i].get_right() + .12 * RIGHT, s[i + 1].get_left() + .12 * LEFT, WHITE, 5, 0.2) for i in range(3)]
        self.pipe = VGroup(s, *ar)
        w = txt("a very small error angle, in radians", TX, GREY_B).move_to([0, -1.0, 0])
        trap = txt("a trap", 44, RED, weight="BOLD").move_to([0, 2.3, 0])
        self.show([], rt=0.4)
        t.at("there is a trap", FadeIn(trap, scale=1.3))
        t.at("We take an angle", FadeIn(s[0]), FadeIn(w))
        t.at("build the matrix", GrowArrow(ar[0]), FadeIn(s[1]))
        t.at("read the angle back", GrowArrow(ar[1]), FadeIn(s[2]))
        t.do(GrowArrow(ar[2]), FadeIn(s[3]), rt=0.8)

    def p_back_5(self, t):
        z = tex("0", size=72, color=RED).move_to(self.pipe[0][3])
        keep = [self.pipe[0][0], self.pipe[0][1], self.pipe[0][2], self.pipe[0][3][0], *self.pipe[1:]]
        self.show([FadeIn(z, scale=2)], keep=keep, rt=0.8)
        a = txt("exactly zero", 40, RED).move_to([0, -1.1, 0])
        t.at("but exactly zero", FadeIn(a, scale=1.2), rt=0.8)
        b = txt("“pointing: perfect”", TX, GREY_B).move_to([0, -2.2, 0])
        t.at("your software thinks", FadeIn(b))

    def _curve(self, fn, color, x0=-1.7, x1=1.7, box=LBOX, yr=(-1.15, 1.15)):
        ax = Axes(x_range=[x0, x1, 1], y_range=[*yr, 1], x_length=box[1] - box[0] - 0.4, y_length=3.6, tips=False,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_ticks": False}).move_to(center_of(box) + 0.1 * DOWN)
        return ax, ax.plot(fn, color=color, stroke_width=8)

    def p_back_6(self, t):
        ax, c = self._curve(np.cos, RED, box=(-6.4, 0.4, -3.1, 2.8))
        lab = tex(r"\cos\varphi", color=RED, size=52).move_to([-5.4, 1.9, 0])
        q = ValueTracker(0.0)
        dot = always_redraw(lambda: Dot(ax.c2p(q.get_value(), np.cos(q.get_value())), radius=0.14, color=VEC))
        self.show([FadeIn(ax), FadeIn(lab)])
        t.at("the cosine curve", Create(c), rt=1.2)
        self.add(dot)
        t.at("almost flat", FadeIn(ax.plot(lambda x: 1.0, x_range=[-0.6, 0.6], color=WHITE, stroke_width=4).shift(0.12 * UP)))
        t.at("If you move a little", q.animate.set_value(0.28), rt=1.2)
        t.do(q.animate.set_value(-0.28), rt=1.2)
        n = column(tex(r"\cos 10^{-8} =", size=48), tex("0.9999999999999999", "5", size=48), buff=0.3).move_to([RX + 0.35, 1.0, 0])
        n[1][1].set_color(RED)
        from decimal import Decimal, getcontext
        getcontext().prec = 30
        assert str(1 - Decimal("1e-16") / 2).startswith("0.99999999999999995")
        t.at("the cosine differs", FadeIn(n))
        t.at("the seventeenth decimal", Indicate(n[1][1], color=RED, scale_factor=1.7), rt=1.2)
        s = column(txt("the computer stores", TX), tex("1", size=72, color=RED), buff=0.3).move_to([RX + 0.35, -1.4, 0])
        t.at("the computer stores", FadeIn(s))

    def p_back_7(self, t):
        ax, c = self._curve(np.sin, GREEN, box=(-6.4, 0.4, -3.1, 2.8))
        lab = tex(r"\sin\varphi", color=GREEN, size=52).move_to([-5.4, 1.9, 0])
        q = ValueTracker(0.0)
        dot = always_redraw(lambda: Dot(ax.c2p(q.get_value(), np.sin(q.get_value())), radius=0.14, color=VEC))
        self.show([FadeIn(ax), FadeIn(lab), Create(c)], rt=1.4)
        self.add(dot)
        t.at("it is steep", q.animate.set_value(0.45), rt=1.0)
        t.do(q.animate.set_value(0.1), rt=0.8)
        s = tex(r"\sin 10^{-8} \approx 10^{-8}", size=56, color=GREEN).move_to([RX + 0.4, 0.8, 0])
        w = txt("nothing is lost", TX).move_to([RX + 0.4, -0.4, 0])
        t.at("of about the same size", FadeIn(s))
        t.at("So nothing is lost", FadeIn(w))

    def p_back_8(self, t):
        f = self._formula(2.1, 52)
        self.show([FadeIn(f)])
        G = Grid([[r"\cdot", "A_{12}", "A_{13}"], ["A_{21}", r"\cdot", "A_{23}"], ["A_{31}", "A_{32}", r"\cdot"]], size=48, dx=1.35, dy=0.9)
        G.move_to([-3.4, -0.7, 0])
        t.at("on opposite sides", FadeIn(G))
        pr = [(G.e[0][1], G.e[1][0], C1), (G.e[0][2], G.e[2][0], C2), (G.e[1][2], G.e[2][1], C3)]
        t.do(*[m.animate.set_color(c) for a, b, c in pr for m in (a, b)], rt=0.8)
        d = tex(r"A - A^T", size=72, color=VEC).move_to([3.4, 0.1, 0])
        t.at("If you subtract", FadeIn(d))
        t.at("everything cancels", f[1].animate.set_opacity(0.25), f[3].animate.set_opacity(0.25), Indicate(f[2], color=RED), rt=1.2)
        w = column(txt("its size gives the sine", TX), txt("its direction gives the axis", TX), buff=0.35).move_to([3.4, -1.5, 0])
        t.at("the sine is hidden", FadeIn(w[0]))
        t.at("the direction of the axis", FadeIn(w[1]))

    def p_back_9(self, t):
        xs, ac, at = TRAP
        ax = Axes(x_range=[0, 8, 1], y_range=[0, 18, 4], x_length=8.6, y_length=4.2, tips=False,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_tip": False}).move_to([0.5, 0.45, 0])
        xt = VGroup(*[tex(f"10^{{{k}}}", size=MS).next_to(ax.c2p(k + 9, 0), DOWN, buff=0.2) for k in (-9, -7, -5, -3, -1)])
        yt = VGroup(*[tex(f"10^{{{k}}}", size=MS).next_to(ax.c2p(0, k + 17), LEFT, buff=0.2) for k in (-17, -13, -9, -5, -1)])
        xl = txt("true angle (rad)", TS, GREY_B).next_to(xt, DOWN, buff=0.12)
        yl = txt("relative error", TS, GREY_B).rotate(Q).next_to(yt, LEFT, buff=0.2)
        head = tex(r"\varphi = \mathrm{atan2}(\,\sin\varphi,\ \cos\varphi\,)", size=60, color=VEC).move_to([0, 0.4, 0])
        self.show([], rt=0.4)
        t.at("a function called", FadeIn(head))
        t.go("Here is the comparison")
        self.show([Create(ax), FadeIn(VGroup(xt, yt, xl, yl))], rt=1.2)

        def line(y, c):
            pts = [ax.c2p(x + 9, v + 17) for x, v in zip(xs[::-1], y[::-1])]
            return VMobject(color=c, stroke_width=7).set_points_as_corners(pts)
        l1 = txt("inverse cosine", TS, RED).move_to(ax.c2p(5.7, 12.5))
        l2 = txt("arc tangent", TS, GREEN).move_to(ax.c2p(5.7, 3.6))
        t.at("In red", FadeIn(l1), Create(line(ac, RED), rate_func=linear), rt=4.0)
        t.at("In green", FadeIn(l2), Create(line(at, GREEN), rate_func=linear), rt=3.0)

    def p_back_10(self, t):
        ax = Axes(x_range=[0, 3.4, 1], y_range=[-0.1, 1.15, 1], x_length=8.6, y_length=3.0, tips=False,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_ticks": False}).move_to([-1.6, 0.9, 0])
        c = ax.plot(np.sin, x_range=[0, PI], color=GREEN, stroke_width=8)
        lab = tex(r"\sin\varphi", color=GREEN, size=52).move_to(ax.c2p(PI / 2, 0.72))
        l0, l1 = tex("0^\\circ", size=MS).next_to(ax.c2p(0, 0), DOWN, buff=0.2), tex("180^\\circ", size=MS).next_to(ax.c2p(PI, 0), DOWN, buff=0.45)
        self.show([FadeIn(ax), FadeIn(l0), FadeIn(l1), Create(c), FadeIn(lab)], rt=1.4)
        z = Circle(0.35, color=RED, stroke_width=6).move_to(ax.c2p(PI, 0))
        t.at("one hundred and eighty", Create(z))
        w = txt("the axis disappears from the difference", TX, RED).move_to([0, -1.7, 0])
        t.at("the axis disappears", FadeIn(w))
        w2 = txt("the lesson text shows both cases", TX).move_to([0, -2.6, 0])
        t.at("The lesson text", FadeIn(w2))

    def p_back_11(self, t):
        f = tex(r"\varphi = \mathrm{atan2}(\,\sin\varphi,\ \cos\varphi\,)", size=72, color=GREEN).move_to([0, 0.9, 0])
        b = tex(r"\varphi = \arccos(\cdots)", size=60, color=GREY_B).move_to([0, -1.4, 0])
        self.show([], rt=0.4)
        t.at("use the sine", FadeIn(f))
        t.at("never the inverse cosine", FadeIn(b), Create(strike(b)), rt=1.2)

    # ============================================================ recap
    def p_recap_1(self, t):
        st = Star(n=5, outer_radius=0.35, inner_radius=0.15, color=YELLOW, fill_opacity=1, stroke_width=4).move_to([0, 2.0, 0])
        cB, cN = colv(S_B, color=C3, size=56).move_to([-3.6, -0.9, 0]), colv(S_N, color=GREYN, size=56).move_to([3.6, -0.9, 0])
        lB, lN = txt("camera", TX, C3).next_to(cB, UP, buff=0.3), txt("catalog", TX, GREYN).next_to(cN, UP, buff=0.3)
        rays = [DashedLine(st.get_center() + 0.45 * unit(l.get_center() - st.get_center()), l.get_top() + .15 * UP, color=VEC, stroke_width=4) for l in (lB, lN)]
        q = tex(r"\overset{A_{BN}}{\longleftarrow}", size=72, color=VEC).move_to([0, -0.9, 0])
        self.show([], rt=0.4)
        t.at("We started with a star", FadeIn(st, scale=2))
        t.at("a camera on the spacecraft", Create(rays[0]), FadeIn(lB), FadeIn(cB))
        t.at("from a catalog", Create(rays[1]), FadeIn(lN), FadeIn(cN))
        t.at("connect them", FadeIn(q, scale=1.3))

    def p_recap_2(self, t):
        G = Grid(A30, size=56).move_to([-3.2, -0.3, 0])
        lab = tex(r"A_{BN}", size=56, color=VEC).next_to(G, UP, buff=0.35)
        w = column(tex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", size=52), txt("rows = body axes", TX), tex(r"A_{NB} = A_{BN}^T", size=52),
                   tex(r"\det A = +1", size=52), buff=0.6).move_to([RX, -0.2, 0])
        self.show([FadeIn(G), FadeIn(lab)])
        t.at("It takes the numbers", FadeIn(w[0]))
        t.at("Its rows are", FadeIn(w[1]), *[G.row(i).animate.set_color(AXES[i]) for i in range(3)])
        t.at("Its transpose", FadeIn(w[2]))
        t.at("its determinant", FadeIn(w[3]))

    def p_recap_3(self, t):
        rows = column(txt("build:  shadows as rows, check with 90°", 34), txt("combine:  first turn on the right", 34),
                      txt("understand:  one turn about one axis", 34), buff=0.8).move_to([0, 0, 0])
        for r, n in zip(rows, (6, 8, 11)):
            r[:n].set_color(VEC)
        self.show([], rt=0.4)
        for r, w in zip(rows, ("build the simple rotations", "You combine turns", "every attitude is")):
            t.at(w, FadeIn(r, shift=0.3 * RIGHT))

    def p_recap_4(self, t):
        rows = column(txt("1   play with axis and angle in the explorer", 34), txt("2   watch the trace", 34),
                      txt("3   write the functions yourself", 34), txt("4   run the grader", 34), buff=0.6).move_to([0, 0, 0])
        for r in rows:
            r[0].set_color(VEC)
        self.show([], rt=0.4)
        for r, w in zip(rows, ("play with the axis", "Watch what the trace", "write the functions", "let the grader")):
            t.at(w, FadeIn(r, shift=0.3 * RIGHT))

    def p_recap_5(self, t):
        nine = VGroup(*[Dot(radius=0.2, color=WHITE) for _ in range(9)]).arrange_in_grid(3, 3, buff=0.45).move_to([-3.6, 0.6, 0])
        three = VGroup(*[Dot(radius=0.2, color=VEC) for _ in range(3)]).arrange(DOWN, buff=0.45).move_to([3.0, 0.6, 0])
        l1, l2 = txt("9 numbers", TX).next_to(nine, DOWN, buff=0.4), txt("3 angles?", TX, VEC).next_to(three, DOWN, buff=0.4)
        ar = arrow2([-1.9, 0.6, 0], [2.0, 0.6, 0], WHITE, 6, 0.26)
        self.show([], rt=0.4)
        t.at("We use nine numbers", FadeIn(nine), FadeIn(l1))
        t.at("just use three angles", GrowArrow(ar), FadeIn(three), FadeIn(l2))
        b = txt("one attitude breaks it", TX, RED).move_to([0, -1.6, 0])
        t.at("there it breaks down", FadeIn(b))
        n = txt("Lesson 2: Euler angles", 40, WHITE, weight="BOLD").move_to([0, -2.6, 0])
        t.at("lesson two is about", FadeIn(n))


def place_label_at(lab, tip, d):
    place_label(lab, tip, d)
    return lab
