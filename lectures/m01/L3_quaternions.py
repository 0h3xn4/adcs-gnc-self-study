"""m01.L3 - Quaternions: the pictures.

The words are in L3_quaternions.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the elements of A(q) in symbols
(derivation D4), the Taylor form of the small error quaternion (D5), either
quaternion product written out or the place where the two products differ
(exercise of the lesson), or the formulas of the way back from a matrix
(graded function).

Conventions (M&C): scalar part last, passive attitude matrix, product with
A(q x p) = A(q) A(p). Sources: L3_quaternions.sources.md.
"""

from manim import *
import numpy as np
from scipy.spatial.transform import Rotation as _Rot

from gnclab.lecture_anim import course_map
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
D = DEGREES
CS = BLUE_B                                                      # colour of the scalar part; the vector part is VEC


def Q(e, a):
    """Quaternion of a turn by a about e, scalar last (M&C Eq. 2.124)."""
    return np.append(unit(e) * np.sin(a / 2), np.cos(a / 2))


def A_q(q):
    """Attitude matrix (M&C Eq. 2.125, first line)."""
    v, s = q[:3], q[3]
    return (s * s - v @ v) * np.eye(3) - 2 * s * skew(v) + 2 * np.outer(v, v)


def then(first, second):
    """The quaternion of two turns, from an independent library (scipy: active, Hamilton order)."""
    return (_Rot.from_quat(first) * _Rot.from_quat(second)).as_quat()


E_BOOK = unit([1, -1, 1])
Q_BOOK = Q(E_BOOK, 120 * D)
A_13 = R3(90 * D) @ R1(90 * D)                                   # first about axis 1, then about axis 3
A_31 = R1(90 * D) @ R3(90 * D)
assert np.allclose(Q_BOOK, [.5, -.5, .5, .5]) and np.allclose(A_q(Q_BOOK), A_13)
assert r2(np.sin(60 * D)) == 0.87 and r2(E_BOOK[0]) == 0.58
QA, QB = Q([1, 0, 0], 90 * D), Q([0, 0, 1], 90 * D)
assert np.allclose(np.round(QA, 2), [.71, 0, 0, .71]) and np.allclose(np.round(QB, 2), [0, 0, .71, .71])
assert np.allclose(np.abs(then(QA, QB) @ Q_BOOK), 1) and np.allclose(A_q(then(QA, QB)), A_13)
assert np.allclose(A_q(then(QB, QA)), A_31)                      # the other order: the book upright
for _e, _a in (([2, 3, 6], 2.1), ([1, -4, 2], 5.0)):             # A(q) against the axis and angle form
    assert np.allclose(A_q(Q(_e, _a)), A_ax(_e, _a)) and np.allclose(A_q(-Q(_e, _a)), A_ax(_e, _a))
assert np.allclose(Q([0, 0, 1], TAU), [0, 0, 0, -1]) and np.allclose(Q([0, 0, 1], 2 * TAU), [0, 0, 0, 1])
assert np.allclose(Q(-E_BOOK, 240 * D), -Q_BOOK)                 # the other way round, by 240 degrees
Q_TEST = Q([0, 1, 0], 20 * D)
assert np.allclose(np.round(Q_TEST, 2), [0, .17, 0, .98])
Q_GEN = Q([2, 3, 6], 120 * D)                                    # a general example for the bar chart
assert np.allclose(np.round(Q_GEN ** 2, 2), [.06, .14, .55, .25])
# the shortcut near 180 degrees, from a matrix with six digits
Q_180 = Q(E_BOOK, 179.9 * D)
M6 = np.round(A_q(Q_180), 6)
_q4 = np.sqrt(1 + np.trace(M6)) / 2
_v = np.array([M6[1, 2] - M6[2, 1], M6[2, 0] - M6[0, 2], M6[0, 1] - M6[1, 0]]) / (4 * _q4)
assert r2(np.linalg.norm(_v)) == 0.87 and r2(np.linalg.norm(Q_180[:3])) == 1.0
_c = _Rot.from_matrix(np.linalg.svd(M6.T)[0] @ np.linalg.svd(M6.T)[2]).as_quat()
assert min(np.abs(_c - Q_180).max(), np.abs(_c + Q_180).max()) < 1e-6
# the error example: 30 degrees wanted, 50 degrees reached, about axis 3
Q_REF, Q_NOW = Q([0, 0, 1], 30 * D), Q([0, 0, 1], 50 * D)
DQ = then(_Rot.from_quat(Q_REF).inv().as_quat(), Q_NOW)
assert np.allclose(DQ, Q([0, 0, 1], 20 * D)) and np.allclose(A_q(DQ), A_q(Q_NOW) @ A_q(Q_REF).T)
assert np.allclose(np.round(DQ, 2), [0, 0, .17, .98]) and r2(2 * DQ[2]) == 0.35 and round(np.degrees(2 * DQ[2])) == 20
assert round(np.degrees(2 * np.arccos(DQ[3]))) == 20 and round(np.degrees(2 * np.arccos(-DQ[3]))) == 340


def _settle(a, sign=False, kp=1.0, kd=2.0, dt=0.01):
    """One axis, unit inertia, torque of M&C Eq. (7.7) or (7.12): the angle (degrees) at which it stops."""
    a, w = a * D, 0.0
    for _ in range(4000):
        s = np.sign(np.cos(a / 2)) if sign else 1.0
        w += dt * (-kp * s * np.sin(a / 2) - kd * w)
        a += dt * w
    return round(np.degrees(a))


# with the opposite sign, the controller goes from the half angle 190 degrees to 360 degrees: 340 degrees of turn
assert _settle(20) == 0 and _settle(380) == 720 and _settle(380, sign=True) == 360

GH = r"\tfrac{\varphi}{2}"


def flat(o, L, a):
    return np.asarray(o) + L * np.array([np.cos(a), np.sin(a), 0])


def qcol(vals, size=MT, d=2, name=None):
    """A quaternion as a column: vector part yellow, scalar part blue."""
    g = Grid([[v] for v in vals], size=size, d=d)
    for k in range(3):
        g.e[k][0].set_color(VEC)
    g.e[3][0].set_color(CS)
    if name is None:
        return g
    return VGroup(tex(name + " =", size=size + 4), g).arrange(RIGHT, buff=0.2)


class Lecture(ScriptedLecture):

    # ============================================================ small shared pictures
    def book_pic(self, getR, c=(-3.4, -0.3), s=1.75, labels=True, live=True):
        v = View(-62, 30).at(c, s)
        b = book(v, getR, 0.8, live=live)
        ax = frame3(v, lambda: 1.15 * np.asarray(getR()), BLAB if labels else [None] * 3, AXES, live=live, sw=6)
        return v, b, ax

    def spin_pic(self, a, c=(-4.4, -0.3), s=1.5, craft=True):
        """A frame that turns about the vertical axis by the tracker a (degrees)."""
        v = View(25, 26).at(c, s)
        getR = lambda: R3(a.get_value() * D)  # noqa: E731
        N = frame3(v, lambda: 1.2 * np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: 1.2 * getR(), [BLAB[0], BLAB[1], None], AXES)
        sc = spacecraft(v, getR, 0.85) if craft else VGroup()
        return v, N, B, sc

    def circle_q(self, o=(1.2, -0.3, 0), R=1.9, names=True):
        o = np.array(o, float)
        g = VGroup(Line(o + (R + .45) * LEFT, o + (R + .45) * RIGHT, color=GREY_B, stroke_width=4),
                   Line(o + (R + .4) * DOWN, o + (R + .4) * UP, color=GREY_B, stroke_width=4),
                   Circle(R, color=GREY_B, stroke_width=4).move_to(o))
        if names:
            g.add(tex(r"q_4", color=CS, size=MS).next_to(o + (R + .45) * RIGHT, RIGHT, buff=0.12),
                  tex(r"\mathbf q_v", color=VEC, size=MS).next_to(o + (R + .4) * UP, RIGHT, buff=0.15))
        return o, R, g

    def point(self, o, R, half_deg, color=WHITE, arms=True):
        p = flat(o, R, half_deg * D)
        g = VGroup()
        if arms:
            if abs(p[0] - o[0]) > 0.04:
                g.add(Line(o, [p[0], o[1], 0], color=CS, stroke_width=10))
            if abs(p[1] - o[1]) > 0.04:
                g.add(Line([p[0], o[1], 0], p, color=VEC, stroke_width=10))
        return g.add(Line(o, p, color=color, stroke_width=5), Dot(p, radius=0.14, color=color))

    def live_q(self, a, at, size=MT, e=(0, 0, 1)):
        return always_redraw(lambda: qcol(Q(e, a.get_value() * D), size=size).move_to(at))

    def live_deg(self, a, at, size=52, pre=r"\varphi ="):
        ref = MathTex(pre, r"0^\circ", font_size=size).move_to(at)
        l, y = ref[0].get_left() + 0.25 * LEFT, ref[1].get_bottom()[1]
        x = ref[1].get_left()[0] - 0.1

        def make():
            n = tex(rf"{round(a.get_value())}^\circ", size=size)
            return VGroup(ref[0].copy().move_to(l, aligned_edge=LEFT), n.move_to([x, y, 0], aligned_edge=DL))
        return always_redraw(make)

    def bars(self, vals, x0=1.2, y0=-2.0, h=3.6, dx=1.25, colors=None, names=None, w=0.75, nums=True):
        g = VGroup()
        for k, x in enumerate(vals):
            c = (colors or [VEC, VEC, VEC, CS])[k]
            b = Rectangle(width=w, height=max(0.03, h * x), color=c, fill_color=c, fill_opacity=0.85, stroke_width=2)
            b.move_to([x0 + k * dx, y0, 0], aligned_edge=DOWN)
            n = tex((names or [f"q_{i}^2" for i in range(1, 5)])[k], size=MS, color=c).move_to([x0 + k * dx, y0 - 0.42, 0])
            u = tex(f"{x:.2f}", size=MS).next_to(b, UP, buff=0.12) if nums else VGroup()
            g.add(VGroup(b, n, u))
        return g

    def stop(self, *mobs):
        for m in mobs:
            for f in m.get_family():
                f.clear_updaters()

    def goals(self, t, rows, cues, head=None, size=34, buff=0.6):
        r = column(*[txt(f"{k}   {s}", size) for k, s in enumerate(rows, 1)], buff=buff).move_to([0, -0.5 if head else -0.1, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([FadeIn(txt(head, 38, weight="BOLD").move_to([0, 2.3, 0]))] if head else [], rt=0.8 if head else 0.3)
        for m, w in zip(r, cues):
            t.at(w, FadeIn(m, shift=0.3 * RIGHT), rt=0.7)
        return r

    # ============================================================ opening
    def sky(self, n=34, seed=5, x=(-6.4, 6.4), y=(-2.9, 2.7)):
        rng = np.random.default_rng(seed)
        return VGroup(*[Dot([rng.uniform(*x), rng.uniform(*y), 0], radius=rng.uniform(.015, .04), color=GREY_A) for _ in range(n)])

    def p_open_1(self, t):
        v = View(-50, 20).at((-3.6, -0.4), 1.7)
        q = ValueTracker(0)
        getR = lambda: A_ax([0.2, 0.3, 1], q.get_value()) @ R3(0.4)  # noqa: E731
        sc = spacecraft(v, getR, 1.2)
        sky = self.sky(x=(-0.6, 6.4))
        self.show([FadeIn(sky), FadeIn(sc)])
        self.add(sc)
        n = txt("Magsat, 1979", 40, weight="BOLD").move_to([-3.6, 2.3, 0])
        t.at("a satellite called Magsat", FadeIn(n), q.animate(rate_func=linear).set_value(0.3), rt=1.6)
        T = [np.array(p) for p in ([1.2, 1.9, 0], [3.6, 0.9, 0], [5.4, 2.2, 0], [2.4, -1.4, 0], [5.6, -0.9, 0])]
        st = VGroup(*[Star(outer_radius=0.24, color=VEC, fill_color=VEC, fill_opacity=1).move_to(p) for p in T])
        t.at("again and again", FadeIn(st), q.animate(rate_func=linear).set_value(0.55), rt=1.4)
        l = VGroup(*[DashedLine([-3.0, -0.3, 0], p, color=VEC, stroke_width=4) for p in T])
        t.at("from many measurements", LaggedStart(*[Create(x) for x in l], lag_ratio=0.25), rt=1.8)
        t.at("do it fast", FadeIn(txt("which attitude? fast!", 36, VEC).move_to([2.6, -2.6, 0])))
        self.stop(sc)

    def _cabinet(self):
        g = VGroup()
        for x in (-0.95, 0, 0.95):
            g.add(Rectangle(width=0.85, height=2.4, color=GREY_B, fill_color=GREY_E, fill_opacity=1, stroke_width=4).move_to([x, 0, 0]))
            g.add(*[Circle(0.24, color=GREY_B, stroke_width=4).move_to([x, y, 0]) for y in (0.7, 0.05)])
            g.add(*[Line([x - .25, y, 0], [x + .25, y, 0], color=GREEN, stroke_width=4) for y in (-0.5, -0.75)])
        return g

    def p_open_2(self, t):
        cab = self._cabinet().move_to([-3.6, 0.5, 0])
        self.show([FadeIn(cab), FadeIn(txt("a good method", TX).move_to([-3.6, 2.3, 0]))])
        t.at("not practical for most", FadeIn(txt("too slow for most missions", TX, RED).move_to([-3.6, -1.5, 0])))
        v = View(-50, 20).at((3.5, 0.4), 1.25)
        sc = spacecraft(v, lambda: R3(0.4), 1.2, live=False)
        chip = VGroup(Square(0.8, color=GREEN, fill_color="#123a22", fill_opacity=1, stroke_width=4),
                      *[Line([s * .4, y, 0], [s * .6, y, 0], color=GREEN, stroke_width=4) for s in (-1, 1) for y in (-.2, 0, .2)])
        chip.move_to([5.4, -0.9, 0])
        t.at("Malcolm Shuster developed", FadeIn(txt("a faster method", TX).move_to([3.5, 2.3, 0])), FadeIn(sc))
        t.at("suited to computers on board", FadeIn(chip, scale=1.4), FadeIn(txt("runs on board", TX, GREEN).move_to([3.5, -1.9, 0])))
        t.at("still the most widely", FadeIn(txt("still the most widely used", TX, VEC).move_to([3.5, -2.7, 0])))

    def p_open_3(self, t):
        w = txt("QUEST", 72, VEC, weight="BOLD").move_to([0, 1.9, 0])
        self.show([FadeIn(w, scale=1.2)])
        l = txt("QUaternion ESTimator", 44).move_to([0, 0.9, 0])
        l[:2].set_color(VEC), l[10:13].set_color(VEC)
        t.at("short for quaternion estimator", FadeIn(l))
        G = Grid([[r"\cdot"] * 3] * 3, size=60, dx=0.6, dy=0.5).move_to([-3.6, -0.9, 0])
        y = VGroup(*[tex(s, size=72, color=c) for s, c in ((r"\psi", C3), (r"\theta", C2), (r"\varphi", C1))]).arrange(RIGHT, buff=0.5).move_to([3.6, -0.9, 0])
        t.at("there is no matrix", FadeIn(G), Create(strike(G)))
        t.at("there are no yaw", FadeIn(y), Create(strike(y)))
        q = VGroup(*[tex(f"q_{k}", size=88, color=CS if k == 4 else VEC) for k in range(1, 5)]).arrange(RIGHT, buff=0.9).move_to([0, -2.5, 0])
        t.at("There is a quaternion", LaggedStart(*[FadeIn(m, scale=1.4) for m in q], lag_ratio=0.25), rt=1.4)

    def p_open_4(self, t):
        box = RoundedRectangle(width=6.0, height=2.6, corner_radius=0.2, color=GREY_B, fill_color="#16263d", fill_opacity=1, stroke_width=4).move_to([-3.4, 0.5, 0])
        code = column(txt("q = library.magic(A)", 34, GREEN), txt("# never touch this", TX, GREY_B), buff=0.4).move_to(box)
        qm = txt("?", 110, RED, weight="BOLD").move_to([-3.4, -2.0, 0])
        self.show([FadeIn(box), FadeIn(code)])
        t.at("never quite know", FadeIn(qm, scale=1.5))
        v = View(25, 22).at((3.5, -0.5), 1.8)
        e = unit([0.5, 0.3, 1.0])
        a = ValueTracker(0)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: A_ax(e, a.get_value()), [None] * 3, AXES)
        ev = Vec3(v, lambda: 1.35 * e, VEC, r"\mathbf e", sw=9, tip=0.3, live=False)
        t.at("the most important idea", FadeIn(N), FadeIn(B), FadeIn(ev))
        self.add(B)
        t.at("at the end of lesson one", a.animate.set_value(1.6), FadeIn(txt("one turn, one axis", TX, VEC).move_to([3.5, 2.4, 0])), rt=2.4)
        self.stop(B)

    def p_open_5(self, t):
        m = course_map(self.lecture_id)
        self.mark_small(m)
        m.scale_to_fit_height(min(m.height, 5.5)).move_to([0, -0.15, 0])
        self.show([FadeIn(m)])
        les = m[2]
        t.at("In lesson one", Indicate(les[0], color=YELLOW, scale_factor=1.1))
        t.at("one single turn", Indicate(les[0], color=YELLOW, scale_factor=1.05))
        t.at("In lesson two", Indicate(les[1], color=YELLOW, scale_factor=1.1))
        t.go("but at one pitch angle")
        y = VGroup(*[tex(s, size=100, color=c) for s, c in ((r"\psi", C3), (r"\theta", C2), (r"\varphi", C1))]).arrange(RIGHT, buff=1.2).move_to([0, 0.9, 0])
        self.show([FadeIn(y), FadeIn(txt("pitch 90°: gimbal lock", 36, RED).move_to([0, -0.7, 0]))])
        t.at("no set of three numbers", Create(strike(y)), FadeIn(txt("every set of 3 numbers has a bad point", 36).move_to([0, -1.9, 0])))

    def p_open_6(self, t):
        g = VGroup(*[VGroup(txt(n, 90, c, weight="BOLD"), txt(s, TX, GREY_B)).arrange(DOWN, buff=0.4) for n, c, s in
                     (("3", RED, "not enough"), ("4", VEC, "today"), ("9", GREY_B, "more than we need"))])
        for m, x in zip(g, (-4.4, 0, 4.4)):
            m.move_to([x, 0.6, 0])
        self.show([FadeIn(g[0])], rt=0.6)
        t.at("nine are far more", FadeIn(g[2]))
        t.at("Today we take four", FadeIn(g[1], scale=1.4))
        t.at("in lesson four", FadeIn(txt("next lesson: how they change with time", TX, GREY_B).move_to([0, -2.2, 0])))

    def p_open_7(self, t):
        self.goals(t, ("write down the quaternion of a turn", "go from quaternion to matrix, and back", "combine two turns, without the trap",
                       "compute how far off the spacecraft is"),
                   ("Write down the quaternion", "Get from a quaternion", "Combine two turns", "And compute how far"), "After this lecture you can")

    # ============================================================ 1 one turn, four numbers
    def p_half_1(self, t):
        self.k = [ValueTracker(0) for _ in range(3)]              # first turn, second turn, single turn
        getR = lambda: (A_ax(E_BOOK, self.k[2].get_value() * 120 * D) if self.k[2].get_value() > 0  # noqa: E731
                        else R3(self.k[1].get_value() * 90 * D) @ R1(self.k[0].get_value() * 90 * D))
        v, b, ax = self.book_pic(getR)
        self.bk = (v, b, ax)
        s = column(txt("90° about axis 1", TX), txt("90° about axis 3", TX), buff=0.35).move_to([RX, 1.9, 0])
        s[0][-5:].set_color(C1), s[1][-5:].set_color(C3)
        self.show([FadeIn(b), FadeIn(ax)])
        self.add(b, ax)
        t.at("ninety degrees about axis one", self.k[0].animate.set_value(1), FadeIn(s[0]), rt=1.5)
        t.at("ninety degrees about axis three", self.k[1].animate.set_value(1), FadeIn(s[1]), rt=1.5)
        t.at("a single turn", self.k[0].animate.set_value(0), self.k[1].animate.set_value(0), rt=0.7)
        ev = DashedLine(v.p(-1.9 * E_BOOK), v.p(2.1 * E_BOOK), color=VEC, stroke_width=6).set_z_index(5)
        le = tex(r"\mathbf e", color=VEC, size=56).next_to(v.p(2.1 * E_BOOK), UR, buff=0.08).set_z_index(5)
        f = tex(r"\mathbf e = \tfrac{1}{\sqrt 3}\,(1,\,-1,\,1)", size=56, color=VEC).move_to([RX, 0.0, 0])
        g = tex(r"\varphi = 120^\circ", size=56).move_to([RX, -1.1, 0])
        t.at("The axis was one", Create(ev), FadeIn(le), FadeIn(f))
        t.at("The angle was", FadeIn(g), self.k[2].animate.set_value(1), rt=1.8)
        self.stop(b, ax)
        self.ev = VGroup(ev, le)

    def p_half_2(self, t):
        _, b, ax = self.bk
        a = VGroup(txt("axis", 38, VEC), txt("3 numbers", TX, GREY_B)).arrange(DOWN, buff=0.3).move_to([2.0, 1.0, 0])
        c = VGroup(txt("angle", 38, CS), txt("1 number", TX, GREY_B)).arrange(DOWN, buff=0.3).move_to([5.0, 1.0, 0])
        self.show([], keep=[b, ax, self.ev], rt=0.4)
        t.at("You need the axis", FadeIn(a))
        t.at("and you need the angle", FadeIn(c))
        t.at("four numbers would be", FadeIn(txt("3 + 1 = 4", 60).move_to([RX, -1.0, 0]), scale=1.2))

    def q_def(self, size=72, at=(RX, 0.2, 0)):
        """q = [e sin(phi/2); cos(phi/2)] with reachable parts."""
        r1 = MathTex(r"\mathbf e", r"\,\sin", GH, font_size=size)
        r2_ = MathTex(r"\cos", GH, font_size=size)
        r1[0].set_color(VEC), r2_[0].set_color(CS)
        r2_.next_to(r1, DOWN, buff=0.45)
        body = VGroup(r1, r2_)
        w, h = body.width / 2 + 0.25, body.height / 2 + 0.22
        c = body.get_center()
        br = VGroup(*[VMobject(color=WHITE, stroke_width=5).set_points_as_corners(
            [c + [s * (w - .2), h, 0], c + [s * w, h, 0], c + [s * w, -h, 0], c + [s * (w - .2), -h, 0]]) for s in (-1, 1)])
        lhs = tex("q =", size=size).next_to(br, LEFT, buff=0.25)
        g = VGroup(lhs, br, r1, r2_).move_to(at)
        return g

    def p_half_3(self, t):
        self.qd = f = self.q_def(84, (0, 0.3, 0))
        self.show([FadeIn(txt("take half of the angle", 36).move_to([0, 2.3, 0]))], rt=0.6)
        t.at("Take half of the angle", FadeIn(f[0]), FadeIn(f[1]), FadeIn(f[2][2]), FadeIn(f[3][1]))
        t.at("The first three numbers", FadeIn(f[2][0], scale=1.4))
        t.at("multiplied by the sine", FadeIn(f[2][1]))
        t.at("is the cosine", FadeIn(f[3][0], scale=1.3))
        l = VGroup(txt("3 numbers", TX, VEC).next_to(f[1], RIGHT, buff=0.6).set_y(f[2].get_y()),
                   txt("1 number", TX, CS).next_to(f[1], RIGHT, buff=0.6).set_y(f[3].get_y()))
        t.at("Axis times sine", FadeIn(l[0]), Indicate(f[2], color=VEC))
        t.at("and then the cosine", FadeIn(l[1]), Indicate(f[3], color=CS))

    def p_half_4(self, t):
        f = self.q_def(60, (-3.9, 0.2, 0))
        self.show([FadeIn(f)], rt=0.8)
        X = 3.2
        l = [tex(GH, r"= 60^\circ", size=60).move_to([X, 2.0, 0]), tex(r"\sin 60^\circ = 0.87", size=56, color=VEC).move_to([X, 0.9, 0]),
             tex(r"0.58 \times 0.87 = 0.50", size=56, color=VEC).move_to([X, -0.3, 0]), tex(r"\cos 60^\circ = 0.50", size=56, color=CS).move_to([X, -1.9, 0])]
        assert r2(E_BOOK[0] * np.sin(60 * D)) == 0.5
        t.at("half of it is sixty", FadeIn(l[0]))
        t.at("The sine of sixty", FadeIn(l[1]))
        t.at("Each entry of the axis", FadeIn(l[2][0][:4]))
        t.at("if you multiply the two", FadeIn(l[2][0][4:]))
        t.at("The cosine of sixty", FadeIn(l[3]))

    def p_half_5(self, t):
        v, b, ax = self.book_pic(lambda: A_13, live=False)
        q = qcol([r"\tfrac12", r"-\tfrac12", r"\tfrac12", r"\tfrac12"], size=64)
        g = VGroup(tex("q =", size=72), q).arrange(RIGHT, buff=0.3).move_to([RX, 0.3, 0])
        self.show([FadeIn(b), FadeIn(ax), FadeIn(g[0]), FadeIn(q.br)])
        for k, w in enumerate(("one half", "minus one half")):
            t.at(w, FadeIn(q.e[k][0], scale=1.4), rt=0.5)
        t.do(FadeIn(q.e[2][0], scale=1.4), rt=0.5)
        t.do(FadeIn(q.e[3][0], scale=1.4), rt=0.5)
        t.at("Two turns of ninety", Indicate(b, color=WHITE, scale_factor=1.05))
        t.at("fits into four numbers", Circumscribe(q, color=GREEN, stroke_width=5), rt=1.2)
        self.hb = (v, b, ax, g, q)

    def p_half_6(self, t):
        v, b, ax, g, q = self.hb
        ev = Vec3(v, lambda: 1.45 * E_BOOK, VEC, None, sw=11, tip=0.34, live=False)
        self.show([g.animate.shift(1.0 * LEFT)], keep=[b, ax, g], rt=0.5)
        br = Brace(VGroup(*[q.e[k][0] for k in range(3)]), RIGHT, buff=0.45, color=VEC)
        n1 = column(txt("vector", TX, VEC), txt("part", TX, VEC), buff=0.12).next_to(br, RIGHT, buff=0.15)
        t.at("called the vector part", FadeIn(br), FadeIn(n1))
        t.at("That arrow lies along", GrowArrow(ev.arrow))
        n2 = VGroup(txt("scalar part", TX, CS), tex("q_4", size=52, color=CS)).arrange(DOWN, buff=0.15)
        n2.next_to(q.br, RIGHT, buff=0.35).align_to(q.br, DOWN)
        t.at("the scalar part", FadeIn(n2[0]))
        t.at("as q four", FadeIn(n2[1]))

    def p_half_7(self, t):
        f = self.q_def(84, (0, -0.4, 0))
        self.show([FadeIn(f)], rt=0.8)
        h = [SurroundingRectangle(m, color=RED, stroke_width=5, buff=0.1) for m in (f[2][2], f[3][1])]
        t.at("Why on earth", *[Create(x) for x in h], FadeIn(txt("why half?", 46, RED, weight="BOLD").move_to([0, 2.1, 0])))
        t.at("not the whole one", *[Indicate(m, color=RED, scale_factor=1.3) for m in (f[2][2], f[3][1])])

    def p_half_8(self, t):
        a, b = [VGroup(RoundedRectangle(width=2.2, height=1.6, corner_radius=0.2, color=VEC, stroke_width=5), tex(GH, size=88)) for _ in range(2)]
        a.move_to([-4.6, 0.6, 0]), b.move_to([-1.0, 0.6, 0])
        x = tex(r"\times", size=80).move_to([-2.8, 0.6, 0])
        self.show([FadeIn(a), FadeIn(txt("one number", TX, GREY_B).move_to([-4.6, 1.72, 0]))])
        t.at("multiply two of its numbers", FadeIn(x), FadeIn(b), FadeIn(txt("another one", TX, GREY_B).move_to([-1.0, 1.72, 0])))
        e = VGroup(tex("=", size=80), VGroup(RoundedRectangle(width=2.6, height=1.6, corner_radius=0.2, color=GREEN, stroke_width=5), tex(r"\varphi", size=96)))
        e[0].move_to([1.1, 0.6, 0]), e[1].move_to([3.6, 0.6, 0])
        t.at("every entry of the matrix", FadeIn(e[0]), FadeIn(txt("the matrix", TX, GREY_B).next_to(e[1], UP, buff=0.25)))
        t.at("make the whole angle", FadeIn(e[1], scale=1.3))
        t.at("twice the turn", FadeIn(txt("with the whole angle in q: twice the turn", TX, RED).move_to([0, -1.9, 0])))

    def p_half_9(self, t):
        f = self.q_def(84, (0, 0.1, 0))
        self.show([FadeIn(f[:2]), FadeIn(f[2][2]), FadeIn(f[3][1])])
        t.at("axis times the sine", FadeIn(f[2][:2], scale=1.2))
        t.at("the last one is", FadeIn(f[3][0], scale=1.2))

    # ============================================================ 2 how to read a quaternion
    def _bars2(self, a):
        """The sizes of the two parts as bars that follow the angle."""
        def make():
            h = a.get_value() * D / 2
            g = VGroup()
            for x, s, c, n in ((0.6, abs(np.sin(h)), VEC, "vector part"), (2.9, np.cos(h), CS, "scalar part")):
                b = Rectangle(width=0.9, height=max(0.02, 3.2 * abs(s)), color=c, fill_color=c, fill_opacity=0.85, stroke_width=2)
                g.add(b.move_to([x, -1.9, 0], aligned_edge=DOWN), txt(n, 30, c).move_to([x, -2.35, 0]))
            return g
        return always_redraw(make)

    def p_read_1(self, t):
        self.a = a = ValueTracker(0)
        v, N, B, sc = self.spin_pic(a)
        self.sp = [N, sc, B]
        self.show([FadeIn(N), FadeIn(sc), FadeIn(B)])
        self.add(sc, B)
        tr = turn_arrow(v, [0, 0, 1], radius=0.3, height=1.05)
        t.at("about the vertical axis", FadeIn(tr))
        self.dg = self.live_deg(a, (-4.4, -2.75, 0))
        t.at("an angle of zero", FadeIn(self.dg))
        self.tr = tr
        self.add(self.dg)

    def p_read_2(self, t):
        a = self.a
        self.br, self.qc = self._bars2(a), self.live_q(a, (5.5, 0.1, 0))
        self.show([FadeIn(self.br)], keep=[*self.sp, self.tr, self.dg], rt=0.8)
        self.add(*self.sp, self.dg, self.br)
        t.at("the quaternion is zero", FadeIn(self.qc))
        self.add(self.qc)
        n = txt("identity: nothing has turned", TX, GREEN).move_to([3.0, 2.4, 0])
        t.at("the identity quaternion", FadeIn(n))
        self.idn = n

    def _turn_to(self, t, cue, deg, rt=2.0):
        keep = [*self.sp, self.tr, self.dg, self.br, self.qc]
        self.show([], keep=keep, rt=0.4)
        for m in (self.sp[1], self.sp[2], self.dg, self.br, self.qc):
            self.add(m)
        t.at(cue, self.a.animate.set_value(deg), rt=rt)

    def p_read_3(self, t):
        self._turn_to(t, "turn to ninety", 90)
        s = tex(r"\tfrac{90^\circ}{2} = 45^\circ", size=52).move_to([1.8, 2.3, 0])
        t.at("Half of that", FadeIn(s))
        t.at("So we get", Indicate(self.qc, color=WHITE, scale_factor=1.12))

    def p_read_4(self, t):
        self._turn_to(t, "one hundred and eighty", 180)
        s = tex(r"\tfrac{180^\circ}{2} = 90^\circ", size=52).move_to([1.8, 2.3, 0])
        t.at("Half of it", FadeIn(s))
        t.at("The quaternion is", Indicate(self.qc, color=WHITE, scale_factor=1.12))
        w = tex("q_4 = 0", size=60, color=RED).move_to([2.9, -1.3, 0])
        t.at("has disappeared", FadeIn(w))
        t.at("remember this case", Indicate(w, color=RED, scale_factor=1.3))

    def p_read_5(self, t):
        self._turn_to(t, "two pointers", 0, 1.6)
        t.at("from zero to half", self.a.animate(rate_func=linear).set_value(180), rt=3.4)
        t.at("A quaternion with a last", self.a.animate.set_value(15), rt=1.6)
        t.at("a small turn", FadeIn(txt("last number near 1: a small turn", TX, CS).move_to([2.6, 2.4, 0])))

    def _duo(self, start=0, at=(0.7, -0.4, 0)):
        self.a = a = ValueTracker(start)
        v, N, B, sc = self.spin_pic(a)
        o, R, base = self.circle_q(at, 1.65)
        P = always_redraw(lambda: self.point(o, R, a.get_value() / 2))
        dg = self.live_deg(a, (-4.4, -2.75, 0))
        self.du = dict(N=N, sc=sc, B=B, base=base, P=P, dg=dg, o=o, R=R)
        return [N, sc, B, base, P, dg]

    def _keep_duo(self, *more, rt=0.4):
        d = self.du
        k = [d[x] for x in ("N", "sc", "B", "base", "P", "dg")]
        self.show(list(more), keep=k, rt=rt)
        self.add(d["sc"], d["B"], d["P"], d["dg"])

    def p_read_6(self, t):
        N, sc, B, base, P, dg = self._duo(0)
        self.show([FadeIn(N), FadeIn(sc), FadeIn(B), FadeIn(dg)])
        t.at("Draw a circle", Create(base[2]))
        t.at("the scalar part to the right", FadeIn(base[0]), FadeIn(base[3]))
        t.at("the vector part upwards", FadeIn(base[1]), FadeIn(base[4]))
        t.at("a point on this circle", FadeIn(P))
        self.add(sc, B, dg, P)
        t.at("turns by ninety degrees", self.a.animate.set_value(90), rt=2.0)
        self.h45 = VGroup(txt("half the angle", TX).move_to([4.9, -1.9, 0]), tex(GH, size=60).move_to([4.9, -1.0, 0]))
        t.at("by forty five", FadeIn(self.h45))

    def p_read_7(self, t):
        f = tex(r"q_1^2 + q_2^2 + q_3^2 + q_4^2 = 1", size=54).move_to([3.8, 2.4, 0])
        self._keep_duo()
        t.at("Square the four numbers", FadeIn(f))
        t.at("you always get one", self.a.animate(rate_func=linear).set_value(250), rt=2.0)
        g = column(txt("the book:", TX, GREY_B), tex(r"4 \times \tfrac14 = 1", size=56), buff=0.25).move_to([4.9, 0.2, 0])
        t.at("For the book", FadeIn(g), self.a.animate(rate_func=linear).set_value(330), rt=1.4)
        t.at("a unit quaternion", FadeIn(txt("unit quaternion", TX, VEC).move_to([4.9, -1.9, 0])))

    def p_read_8(self, t):
        h = [txt(s, 36, c, weight="BOLD") for s, c in (("quaternion", VEC), ("matrix", GREY_B))]
        rows = [("4 numbers", "1 condition", "4 − 1 = 3"), ("9 numbers", "6 conditions", "9 − 6 = 3")]
        cols = VGroup(*[VGroup(hh, *[txt(s, 34) for s in r]).arrange(DOWN, buff=0.5).move_to([x, 0.5, 0]) for hh, r, x in zip(h, rows, (-3.4, 3.4))])
        self.show([FadeIn(cols[0][:3])])
        t.at("Four minus one", FadeIn(cols[0][3]))
        t.at("The matrix had nine", FadeIn(cols[1]))
        f = tex(r"q \;\leftarrow\; \frac{q}{\lVert q\rVert}", size=68, color=GREEN).move_to([0, -2.2, 0])
        t.at("You divide the four", FadeIn(f, scale=1.2))

    def p_read_9(self, t):
        q = qcol(Q_TEST, size=68, name="q").move_to([-3.2, 0.2, 0])
        assert np.allclose(np.round(Q_TEST, 2)[[0, 2]], 0)
        self.show([FadeIn(q)])
        t.at("what can you say", FadeIn(txt("about which axis?", 36).move_to([RX, 0.9, 0])), FadeIn(txt("a large or a small turn?", 36).move_to([RX, -0.3, 0])))
        self.q9 = q

    def p_read_10(self, t):
        q = self.q9
        g = q[1]
        t.go("Only the second number")
        self.show([Circumscribe(g.e[1][0], color=VEC, stroke_width=5)], keep=[q])
        t.at("about axis two", FadeIn(txt("axis 2: pitch", 36, C2).move_to([RX, 1.9, 0])))
        t.at("The last number is", Circumscribe(g.e[3][0], color=CS, stroke_width=5), FadeIn(txt("near 1: a small turn", 36, CS).move_to([RX, 0.7, 0])))
        t.at("the cosine of ten degrees", FadeIn(tex(r"\cos 10^\circ = 0.98", size=56).move_to([RX, -0.7, 0])))
        t.at("the turn is twenty", FadeIn(tex(r"\varphi = 2 \times 10^\circ = 20^\circ", size=60, color=VEC).move_to([RX, -1.9, 0])))
        assert r2(np.cos(10 * D)) == 0.98

    def p_read_11(self, t):
        q = qcol([f"q_{k}" for k in range(1, 5)], size=68).move_to([-3.4, 0, 0])
        l = VGroup(txt("which axis?", 38, VEC).move_to([0.9, 0.65, 0]), txt("how big?", 38, CS).move_to([0.6, -1.15, 0]))
        self.show([FadeIn(q)], rt=0.8)
        l[0].align_to([-0.9, 0, 0], LEFT), l[1].align_to([-0.9, 0, 0], LEFT)
        t.at("shows you the axis", FadeIn(l[0]))
        t.at("shows you how big", FadeIn(l[1]))
        t.at("The four squares", FadeIn(txt("squares add up to 1", 36, GREEN).move_to([3.9, -2.6, 0])))

    # ============================================================ 3 from the quaternion to the matrix
    def p_matrix_1(self, t):
        a, b, c = tex(r"\mathbf r_N", size=84, color=GREYN).move_to([-5.2, -0.6, 0]), tex(r"\mathbf r_B", size=84, color=C3).move_to([5.2, -0.6, 0]), \
            VGroup(RoundedRectangle(width=2.8, height=1.7, corner_radius=0.2, color=WHITE, stroke_width=5), tex("A(q)", size=72)).move_to([0, -0.6, 0])
        self.show([FadeIn(tex("q", size=100, color=VEC).move_to([0, 2.0, 0]))])
        t.at("the numbers of a star", FadeIn(a), FadeIn(txt("a star in N", TX, GREY_B).next_to(a, DOWN, buff=0.35)))
        t.at("get its numbers in B", FadeIn(b), FadeIn(txt("the same star in B", TX, C3).next_to(b, DOWN, buff=0.35).shift(0.5 * LEFT)))
        t.at("we need the attitude matrix", FadeIn(c), GrowArrow(arrow2([-4.4, -0.6, 0], [-1.6, -0.6, 0], WHITE)), GrowArrow(arrow2([1.6, -0.6, 0], [4.4, -0.6, 0], WHITE)))
        t.at("build it from", GrowArrow(arrow2([0, 1.5, 0], [0, 0.4, 0], VEC)))

    def _axis_form(self, y, size=60):
        f = MathTex("A", "=", r"\cos\varphi\; I", r"\;-\;\sin\varphi\,[\mathbf e\times]", r"\;+\;(1-\cos\varphi)\,\mathbf e\,\mathbf e^T", font_size=size)
        for k, c in ((2, C1), (3, C2), (4, C3)):
            f[k].set_color(c)
        return f.move_to([0, y, 0])

    def p_matrix_2(self, t):
        f = self._axis_form(0.6, 64)
        self.show([FadeIn(f[:2])], rt=0.8)
        t.at("The cosine times", FadeIn(f[2]))
        t.at("Minus the sine", FadeIn(f[3]))
        t.at("And one minus the cosine", FadeIn(f[4]))
        self.af = f

    def p_matrix_3(self, t):
        f = self.af
        r = [tex(r"\sin\varphi \;=\; 2\,\sin", GH, r"\,\cos", GH, size=64).move_to([0, 0.2, 0]),
             tex(r"\cos\varphi \;=\; \cos^2", GH, r"\;-\;\sin^2", GH, size=64).move_to([0, -1.5, 0])]
        self.show([f.animate.scale(0.8).move_to([0, 2.2, 0])], keep=[f], rt=0.9)
        t.at("our quaternion knows only", FadeIn(txt("whole angle → half angle", 34, VEC).move_to([0, 1.3, 0])))
        t.at("The sine of an angle", FadeIn(r[0]))
        t.at("And the cosine of", FadeIn(r[1]))

    def p_matrix_4(self, t):
        f = self._axis_form(2.2, 51)
        L = [(r"\cos\varphi", r"q_4^2 - \lVert\mathbf q_v\rVert^2", C1), (r"\sin\varphi\,[\mathbf e\times]", r"2\,q_4\,[\mathbf q_v\times]", C2),
             (r"(1-\cos\varphi)\,\mathbf e\,\mathbf e^T", r"2\,\mathbf q_v\,\mathbf q_v^T", C3)]
        self.show([FadeIn(f)], rt=0.8)
        for k, ((a, b, c), w1, w2) in enumerate(zip(L, ("The cosine in front", "In the second piece", "In the last piece"),
                                                    ("becomes q four squared", "we get two times", "it becomes two times"))):
            y = 0.75 - 1.35 * k
            t.at(w1, FadeIn(tex(a, size=56, color=c).move_to([-3.4, y, 0])), Indicate(f[k + 2], color=WHITE), rt=0.8)
            t.at(w2, GrowArrow(arrow2([-1.3, y, 0], [0.5, y, 0], WHITE, 6)), FadeIn(tex(b, size=56, color=c).move_to([3.2, y, 0])), rt=0.9)

    def q_form(self, y, size=60):
        f = MathTex("A(q)", "=", r"(q_4^2 - \lVert\mathbf q_v\rVert^2)\,I", r"\;-\;2\,q_4\,[\mathbf q_v\times]", r"\;+\;2\,\mathbf q_v\,\mathbf q_v^T", font_size=size)
        for k, c in ((2, C1), (3, C2), (4, C3)):
            f[k].set_color(c)
        return f.move_to([0, y, 0])

    def p_matrix_5(self, t):
        f = self.q_form(1.3, 62)
        self.show([FadeIn(f)])
        a = VGroup(tex(r"\sin", size=64), tex(r"\cos", size=64)).arrange(RIGHT, buff=0.7).move_to([-3.6, -0.6, 0])
        t.at("All the sines", FadeIn(a), rt=0.6)
        t.do(Create(strike(a)), rt=0.7)
        t.at("products of two", FadeIn(tex(r"q_i\,q_j", size=72, color=VEC).move_to([3.4, -0.6, 0])))
        t.at("multiply two halves", FadeIn(txt("two halves make a whole", TX, VEC).move_to([3.4, -1.6, 0])))
        t.at("for a computer", FadeIn(txt("only × and +", 36, GREEN).move_to([0, -2.6, 0])))

    def p_matrix_6(self, t):
        f = self.q_form(2.2, 50)
        q = qcol([r"\tfrac12", r"-\tfrac12", r"\tfrac12", r"\tfrac12"], size=48, name="q").move_to([-5.0, -0.7, 0])
        self.show([FadeIn(f), FadeIn(q)])
        X = 1.6
        t.at("so its square is", FadeIn(tex(r"q_4^2 = \tfrac14", size=56, color=CS).move_to([X - 2.2, 0.9, 0])), rt=0.7)
        t.at("the squared length", FadeIn(tex(r"\lVert\mathbf q_v\rVert^2 = \tfrac34", size=56, color=VEC).move_to([X + 2.2, 0.9, 0])), rt=0.7)
        a = tex(r"\tfrac14 - \tfrac34 = -\tfrac12", size=60, color=C1).move_to([X, -0.4, 0])
        t.at("The difference is", FadeIn(a))
        t.at("The last piece adds", FadeIn(tex(r"2 \times \tfrac14 = +\tfrac12", size=60, color=C3).move_to([X, -1.5, 0])))
        t.at("So the diagonal", FadeIn(txt("diagonal:  0   0   0", 36).move_to([X, -2.6, 0])))
        assert np.allclose(np.diag(A_q(Q_BOOK)), 0)

    def p_matrix_7(self, t):
        v, b, ax = self.book_pic(lambda: A_13, live=False)
        M = Grid(A_13, size=60, d=0, dx=1.0, dy=0.85)
        g = VGroup(tex("A =", size=64), M).arrange(RIGHT, buff=0.25).move_to([RX, 0.7, 0])
        off = [M.e[i][j] for i in range(3) for j in range(3) if i != j]
        self.show([FadeIn(g[0]), FadeIn(M.br), *[FadeIn(M.e[i][i]) for i in range(3)]], rt=0.8)
        t.at("either cancel each other", *[FadeIn(m) for m in off])
        t.at("one single entry", *[Circumscribe(M.e[i][j], color=VEC, stroke_width=5) for i, j in ((0, 2), (1, 0), (2, 1))], rt=1.4)
        t.at("Row one says", FadeIn(b), FadeIn(ax), M.row(0).animate.set_color(C1))
        t.at("exactly the matrix", FadeIn(txt("the same as in lesson 1", TX, GREEN).move_to([RX, -1.6, 0])))

    def p_matrix_8(self, t):
        G = Grid([["?"] * 3] * 3, size=64, dx=1.4, dy=1.0, color=VEC)
        g = VGroup(tex("A(q) =", size=68), G).arrange(RIGHT, buff=0.3).move_to([0, 0.4, 0])
        self.show([FadeIn(g)])
        t.at("derivation D four", FadeIn(txt("derivation D4", 40, weight="BOLD").move_to([0, -1.9, 0])))
        t.at("multiply it out once", *[Indicate(G.e[i][j], color=GREEN, scale_factor=1.3) for i in range(3) for j in range(3)], rt=1.4)

    def p_matrix_9(self, t):
        f = self.q_form(0.6, 62)
        self.show([FadeIn(f)])
        t.at("no sine in it", FadeIn(txt("no sine, no cosine", 36).move_to([-3.2, -1.5, 0])))
        t.at("no angle at which", FadeIn(txt("no bad point", 36, GREEN).move_to([3.4, -1.5, 0])))

    # ============================================================ 4 two quaternions for one attitude
    def p_double_1(self, t):
        ms = self._duo(0)
        self.show([FadeIn(m) for m in ms])
        self.add(*ms)
        t.at("we take our simple turn", self.a.animate.set_value(90), rt=1.8)
        t.at("we don't stop", self.a.animate.set_value(180), rt=1.6)
        self.a.set_value(180)

    def p_double_2(self, t):
        self._keep_duo()
        t.do(self.a.animate.set_value(0), rt=1.0)
        t.at("On the left the spacecraft", self.a.animate(rate_func=linear).set_value(170), rt=4.0)
        t.at("After three hundred", self.a.animate(rate_func=linear).set_value(360), rt=3.0)
        w = txt("one full turn", TX, GREEN).move_to([-4.4, 2.4, 0])
        t.at("back exactly where", FadeIn(w))
        o, R = self.du["o"], self.du["R"]
        s = VGroup(Dot(flat(o, R, 0), radius=0.14, color=GREY_B), txt("start", TS, GREY_B).move_to(o + np.array([R + 0.75, -0.55, 0])))
        t.at("the opposite side", FadeIn(s), Indicate(self.du["P"][-1], color=RED, scale_factor=1.8))
        self.d2 = [w, s]

    def p_double_3(self, t):
        q0, q1 = [qcol(x, size=MS, d=0) for x in ([0, 0, 0, 1], [0, 0, 0, -1])]
        g = VGroup(VGroup(tex(r"0^\circ", size=MS), q0).arrange(DOWN, buff=0.25), VGroup(tex(r"360^\circ", size=MS), q1).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=0.45, aligned_edge=UP)
        g.move_to([5.0, 0.0, 0])
        self._keep_duo()
        t.at("the cosine is minus one", FadeIn(g[1]))
        t.at("The attitude is the same", FadeIn(g[0]))
        t.at("the opposite sign", Indicate(q0.e[3][0], color=RED, scale_factor=1.5), Indicate(q1.e[3][0], color=RED, scale_factor=1.5))

    def p_double_4(self, t):
        t.go("Only after a second")
        self._keep_duo(rt=0.3)
        t.do(self.a.animate(rate_func=linear).set_value(720), rt=3.2)
        t.at("does the point come home", Indicate(self.du["P"][-1], color=GREEN, scale_factor=2))
        t.go("the hour hand of a clock")
        c = np.array([-3.4, -0.1, 0])
        face = VGroup(Circle(2.2, color=WHITE, stroke_width=5).move_to(c), *[Line(c + 1.95 * np.array([np.sin(k * TAU / 12), np.cos(k * TAU / 12), 0]),
                      c + 2.2 * np.array([np.sin(k * TAU / 12), np.cos(k * TAU / 12), 0]), color=WHITE, stroke_width=5) for k in range(12)],
                      tex("3", size=52).move_to(c + 1.6 * RIGHT))
        h = ValueTracker(0)
        hand = always_redraw(lambda: Line(c, c + 1.3 * np.array([np.sin(h.get_value() * TAU / 12), np.cos(h.get_value() * TAU / 12), 0]), color=VEC, stroke_width=12))
        self.show([FadeIn(face), FadeIn(hand)])
        self.add(hand)
        t.at("goes around twice", h.animate(rate_func=linear).set_value(24), rt=2.4)
        w = VGroup(txt("3 at night", 38, BLUE_B).move_to([RX, 0.7, 0]), txt("or 3 in the afternoon?", 38, VEC).move_to([RX, -0.5, 0]))
        t.at("points to three", h.animate.set_value(27), rt=0.8)
        t.at("whether it is night", FadeIn(w))
        self.stop(hand)

    def p_double_5(self, t):
        f = tex("q", size=120, color=VEC).move_to([-3.0, 0.7, 0])
        g = tex("-q", size=120, color=RED).move_to([3.0, 0.7, 0])
        self.show([FadeIn(f), FadeIn(g)])
        t.at("Is that only true", FadeIn(txt("the same attitude: always?", 40).move_to([0, -1.6, 0])))

    def p_double_6(self, t):
        f = self.q_form(1.7, 58)
        self.show([FadeIn(f)])
        t.at("products of two", FadeIn(tex(r"q_i\,q_j", size=80, color=VEC).move_to([-3.2, -0.6, 0])))
        t.at("minus times minus", FadeIn(tex(r"(-q_i)(-q_j) = q_i\,q_j", size=72).move_to([2.2, -0.6, 0])))
        t.at("Not a single entry", FadeIn(tex("A(-q) = A(q)", size=80, color=GREEN).move_to([0, -2.3, 0]), scale=1.2))

    def p_double_7(self, t):
        a = ValueTracker(0)
        v, b, ax = self.book_pic(lambda: A_ax(E_BOOK, a.get_value() * D))
        ev = DashedLine(v.p(-1.25 * E_BOOK), v.p(1.35 * E_BOOK), color=VEC, stroke_width=6)
        self.show([FadeIn(b), FadeIn(ax), FadeIn(ev)])
        self.add(b, ax)
        h = [txt("+120°", 40, GREEN).move_to([1.9, 2.2, 0]), txt("−240°", 40, RED).move_to([5.0, 2.2, 0])]
        t.at("Turning by one hundred", a.animate.set_value(120), FadeIn(h[0]), rt=2.0)
        t.do(a.animate.set_value(0), rt=0.6)
        t.at("two hundred and forty", a.animate.set_value(-240), FadeIn(h[1]), rt=2.4)
        H = [r"\tfrac12", r"-\tfrac12", r"\tfrac12", r"\tfrac12"]
        q0 = qcol(H, size=50).move_to([1.9, 0.1, 0])
        q1 = qcol([x[1:] if x[0] == "-" else "-" + x for x in H], size=50).move_to([5.0, 0.1, 0])
        t.at("the first way gives", FadeIn(q0))
        t.at("The second way gives", FadeIn(q1))
        t.at("one result", FadeIn(txt("one attitude", 36, GREEN).move_to([RX, -2.55, 0])))
        self.stop(b, ax)

    def p_double_8(self, t):
        o, R, base = self.circle_q((-3.4, -0.2, 0), 2.1)
        half = Arc(R, -PI / 2, PI, arc_center=o, color=GREEN, stroke_width=12)
        h = ValueTracker(20)
        P = always_redraw(lambda: self.point(o, R, h.get_value(), arms=False))
        self.show([FadeIn(base)])
        t.at("q four must never", Create(half), FadeIn(tex(r"q_4 \ge 0", size=60, color=GREEN).move_to([RX, 1.9, 0])))
        t.at("when a spacecraft turns smoothly", FadeIn(P), rt=0.5)
        self.add(P)
        t.do(h.animate(rate_func=linear).set_value(90), rt=2.0)
        j = DashedLine(flat(o, R, 90 * D), flat(o, R, -90 * D), color=RED, stroke_width=6)
        t.at("suddenly jump", h.animate(rate_func=lambda s: 1.0 if s > 0.5 else 0.0).set_value(-90), Create(j),
             FadeIn(txt("a jump at 180°", 36, RED).move_to([RX, 0.6, 0])), rt=0.6)
        t.at("We are back at three", h.animate(rate_func=linear).set_value(-50), FadeIn(txt("3 free numbers: trouble again", TX).move_to([RX, -0.7, 0])), rt=1.4)
        t.at("live with the two signs", FadeIn(txt("better: accept q and −q", 34, VEC).move_to([RX, -2.0, 0])))
        self.stop(P)

    def p_double_9(self, t):
        f = VGroup(tex("q", size=110, color=VEC), txt("and", 36, GREY_B), tex("-q", size=110, color=VEC)).arrange(RIGHT, buff=0.6).move_to([0, 1.0, 0])
        self.show([FadeIn(f)])
        t.at("the same attitude", FadeIn(txt("the same attitude", 42, GREEN).move_to([0, -0.5, 0])))
        t.at("unless you have checked", FadeIn(txt("check the sign before you compare", 36).move_to([0, -1.9, 0])))

    # ============================================================ 5 from the matrix to the quaternion
    def p_back_1(self, t):
        A = A_q(Q_GEN)
        M = Grid(A, size=52)
        g = VGroup(tex("A =", size=60), M).arrange(RIGHT, buff=0.25).move_to([-3.2, 0.5, 0])
        self.show([FadeIn(g)])
        self.gA = g
        t.at("works with quaternions", GrowArrow(arrow2([0.3, 0.5, 0], [2.4, 0.5, 0], WHITE)),
             FadeIn(qcol(["?"] * 4, size=60, name="q").move_to([4.6, 0.5, 0])))

    def p_back_2(self, t):
        A = A_q(Q_GEN)
        M = Grid(A, size=48)
        g = VGroup(tex("A =", size=56), M).arrange(RIGHT, buff=0.2).move_to([-3.45, 0.5, 0])
        bs = self.bars(Q_GEN ** 2, x0=1.7, y0=-1.9, h=5.4)
        self.show([FadeIn(g)], rt=0.8)
        d = VGroup(*[M.e[i][i] for i in range(3)])
        t.at("the sum of the diagonal", d.animate.set_color(VEC))
        t.at("the size of q four", FadeIn(bs[3], shift=0.3 * UP))
        t.at("And each diagonal entry", LaggedStart(*[FadeIn(b, shift=0.3 * UP) for b in bs[:3]], lag_ratio=0.35), rt=1.8)
        off = VGroup(*[M.e[i][j] for i in range(3) for j in range(3) if i != j])
        t.at("The entries beside", off.animate.set_color(CS), FadeIn(txt("signs", TX, CS).move_to([-3.4, -1.6, 0])))

    def _flow(self, items, y=0.6, colors=None, w=3.4, size=32):
        g = VGroup()
        n = len(items)
        for k, s in enumerate(items):
            c = (colors or [WHITE] * n)[k]
            b = RoundedRectangle(width=w, height=1.7, corner_radius=0.2, color=c, stroke_width=5)
            lab = VGroup(*[txt(x, size, c) if not x.startswith("$") else tex(x[1:], size=52, color=c) for x in s]).arrange(DOWN, buff=0.18)
            g.add(VGroup(b, lab).move_to([(k - (n - 1) / 2) * (w + 1.2), y, 0]))
        ar = VGroup(*[arrow2(g[k].get_right() + 0.1 * RIGHT, g[k + 1].get_left() + 0.1 * LEFT, WHITE) for k in range(n - 1)])
        return g, ar

    def p_back_3(self, t):
        g, ar = self._flow((("from the trace:", "$q_4"), ("divide by", "$q_4"), ("the other three", "$q_1,\\,q_2,\\,q_3")))
        self.show([FadeIn(txt("the shortcut", 38, VEC).move_to([0, 2.3, 0]))], rt=0.6)
        t.at("First compute q four", FadeIn(g[0]))
        t.at("Then divide", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("you have the other three", GrowArrow(ar[1]), FadeIn(g[2]))
        t.at("it works perfectly", FadeIn(txt("fine for most attitudes", 34, GREEN).move_to([0, -1.6, 0])))
        self.fl = (g, ar)

    def p_back_4(self, t):
        g, ar = self.fl
        self.show([], keep=[g, ar], rt=0.4)
        t.at("For which turns", FadeIn(txt("when does it fail?", 42, RED, weight="BOLD").move_to([0, -1.7, 0])), Indicate(g[1], color=RED))

    def p_back_5(self, t):
        ax = Axes(x_range=[0, 180, 45], y_range=[0, 30, 10], x_length=6.4, y_length=4.2, tips=False, axis_config={"color": GREY_B, "stroke_width": 4}).move_to([-2.7, 0.0, 0])
        f = lambda x: 1 / np.cos(x * D / 2)  # noqa: E731
        c = ax.plot(f, x_range=[0, 176.1, 0.5], color=RED, stroke_width=8)
        tx = VGroup(*[tex(rf"{x}^\circ", size=MS).next_to(ax.c2p(x, 0), DOWN, buff=0.2) for x in (0, 90, 180)])
        self.show([FadeIn(ax), FadeIn(tx), FadeIn(tex(r"\frac{1}{q_4}", size=60, color=RED).next_to(ax.c2p(0, 25), RIGHT, buff=0.3))])
        z = tex(r"q_4 = 0", size=60, color=RED).move_to([4.2, 1.6, 0])
        t.at("one hundred and eighty degrees", FadeIn(z), Create(DashedLine(ax.c2p(180, 0), ax.c2p(180, 30), color=GREY_B, stroke_width=4)))
        t.at("divide by zero", FadeIn(tex(r"\div\,0", size=84, color=RED).move_to([4.2, 0.2, 0]), scale=1.3))
        t.at("the trouble begins before", Create(c), rt=2.0)
        t.at("a large error in", FadeIn(column(txt("a small error", TX), txt("grows large", TX), buff=0.2).move_to([4.2, -1.6, 0])))

    def p_back_6(self, t):
        M = Grid([[f"{r2(x, 6):.6f}" for x in r] for r in M6], size=MS, dx=2.3, dy=0.75)
        self.show([FadeIn(tex(r"\varphi = 179.9^\circ", size=60, color=VEC).move_to([0, 2.3, 0]))])
        t.at("with six digits", FadeIn(M.move_to([0, 0.75, 0])))
        b = VGroup(txt("shortcut: length of the vector part", TX).move_to([-2.4, -1.25, 0]), tex("0.87", size=64, color=RED).move_to([3.4, -1.25, 0]))
        t.at("The shortcut gives", FadeIn(b))
        t.at("where it should be", FadeIn(txt("it should be", TX).move_to([-0.6, -2.05, 0])), FadeIn(tex("1.00", size=64, color=GREEN).move_to([3.4, -2.05, 0])))
        t.at("thirteen percent", FadeIn(txt("13 % off", 40, RED, weight="BOLD").move_to([5.3, -1.65, 0]), scale=1.3))

    def p_back_7(self, t):
        bs = self.bars(Q_GEN ** 2, x0=-5.4, y0=-1.9, h=5.4)
        self.show([FadeIn(bs)])
        l = DashedLine([-6.2, -1.9 + 5.4 / 4, 0], [-0.9, -1.9 + 5.4 / 4, 0], color=WHITE, stroke_width=4)
        t.at("the largest square is", Create(l), FadeIn(tex(r"\tfrac14", size=52).next_to(l, RIGHT, buff=0.15)))
        X = 3.7
        st = column(txt("1   all four squares", 34), txt("2   find the largest", 34, GREEN), txt("3   divide by it", 34), buff=0.55).move_to([X, 0.7, 0])
        t.at("compute all four", FadeIn(st[0]))
        t.at("look for the largest", Circumscribe(bs[2], color=GREEN, stroke_width=6), FadeIn(st[1]))
        t.at("divide by that number", FadeIn(st[2]))
        t.at("one part in a million", FadeIn(column(txt("our example:", TX, GREY_B), txt("error below 0.000001", 34, GREEN), buff=0.2).move_to([X, -1.9, 0])))

    def p_back_8(self, t):
        o, R, base = self.circle_q((-3.4, -0.2, 0), 2.1)
        P, W = self.point(o, R, 60, VEC, False), self.point(o, R, 240, RED, False)
        lp = tex("q", size=60, color=VEC).move_to(flat(o, R + 0.45, 60 * D))
        lw = tex("-q", size=60, color=RED).move_to(flat(o, R + 0.55, 240 * D))
        self.show([FadeIn(base), FadeIn(P), FadeIn(W), FadeIn(lp), FadeIn(lw)])
        t.at("You are free to choose", FadeIn(txt("both are right", 36).move_to([RX, 1.8, 0])))
        t.at("with a positive q four", FadeIn(txt("one attitude: take q₄ > 0", 34).move_to([RX, 0.6, 0])), Indicate(P[-1], color=GREEN, scale_factor=2))
        t.at("closer to the last", FadeIn(column(txt("a moving spacecraft:", 34), txt("stay near the last one", 34, VEC), buff=0.2).move_to([RX, -1.0, 0])))
        tr = VGroup(*[Dot(flat(o, R, x * D), radius=0.09, color=VEC) for x in (15, 26, 37, 48)])
        t.do(LaggedStart(*[FadeIn(x) for x in tr], lag_ratio=0.3), rt=1.2)

    def p_back_9(self, t):
        bs = self.bars(Q_GEN ** 2, x0=-1.9, y0=-1.6, h=5.4)
        self.show([FadeIn(bs)])
        t.at("find the largest", Circumscribe(bs[2], color=GREEN, stroke_width=6))
        t.at("divide by that one", FadeIn(txt("divide by the largest", 36, GREEN).move_to([0, -2.75, 0])))

    # ============================================================ 6 combining turns
    def p_chain_1(self, t):
        f = tex("A", "=", r"A_{\text{next}}", r"\;A_{\text{first}}", size=80).move_to([0, 1.4, 0])
        f[3].set_color(VEC)
        g = tex("q", "=", r"q_{\text{next}}", r"\;?\;", r"q_{\text{first}}", size=80).move_to([0, -1.0, 0])
        g[4].set_color(VEC), g[3].set_color(RED)
        self.show([FadeIn(f[:2])], rt=0.6)
        t.at("The first turn stood", FadeIn(f[3], shift=0.4 * LEFT))
        t.at("the new one on the left", FadeIn(f[2], shift=0.4 * RIGHT))
        t.at("a product of two", FadeIn(g[2:]))
        t.at("again a quaternion", FadeIn(g[:2]))

    def p_chain_2(self, t):
        a = VGroup(txt("two quaternions", TX, GREY_B), txt("16 ×", 64, GREEN)).arrange(DOWN, buff=0.35).move_to([-3.4, 1.5, 0])
        b = VGroup(txt("two matrices", TX, GREY_B), txt("27 ×", 64)).arrange(DOWN, buff=0.35).move_to([3.4, 1.5, 0])
        t.go("only sixteen")
        self.show([FadeIn(a)])
        t.at("twenty seven", FadeIn(b))
        f = tex("q", "=", r"q_{\text{next}}", r"\otimes", r"q_{\text{first}}", size=88).move_to([0, -0.9, 0])
        f[4].set_color(VEC), f[3].set_color(GREEN)
        t.at("a small circle", FadeIn(f[3], scale=1.6))
        t.at("the same as for matrices", FadeIn(f[:3]), FadeIn(f[4]))
        t.at("First turn on the right", FadeIn(txt("first turn on the right", 34, VEC).move_to([2.6, -2.3, 0])))

    def p_chain_3(self, t):
        self.k = [ValueTracker(0), ValueTracker(0)]
        getR = lambda: R3(self.k[1].get_value() * 90 * D) @ R1(self.k[0].get_value() * 90 * D)  # noqa: E731
        v, b, ax = self.book_pic(getR, (-4.2, -0.2), 1.55)
        self.show([FadeIn(b), FadeIn(ax)])
        self.add(b, ax)
        qb, qa = qcol(QB, size=MS), qcol(QA, size=MS)
        g = VGroup(qb, tex(r"\otimes", size=68, color=GREEN), qa).arrange(RIGHT, buff=0.35).move_to([2.6, 0.2, 0])
        n1, n2 = txt("first", TX, GREY_B).next_to(qa, UP, buff=0.3), txt("second", TX, GREY_B).next_to(qb, UP, buff=0.3)
        t.at("ninety degrees about axis one", self.k[0].animate.set_value(1), rt=1.6)
        t.at("Its quaternion is", FadeIn(qa), FadeIn(n1))
        t.at("ninety degrees about axis three", self.k[1].animate.set_value(1), rt=1.6)
        t.at("That is zero", FadeIn(qb), FadeIn(n2))
        t.at("Multiply them", FadeIn(g[1], scale=1.5))
        self.stop(b, ax)
        self.c3 = (b, ax, VGroup(g, n1, n2))

    def p_chain_4(self, t):
        b, ax, g = self.c3
        t.go("The result is", lead=0.6)
        self.show([g.animate.shift(0.95 * LEFT)], keep=[b, ax, g], rt=0.5)
        r = VGroup(tex("=", size=60), qcol(Q_BOOK, size=MS)).arrange(RIGHT, buff=0.3).next_to(g[0], RIGHT, buff=0.3)
        t.do(FadeIn(r))
        t.at("the quaternion we wrote", Circumscribe(r[1], color=GREEN, stroke_width=6), rt=1.4)
        t.at("the same four numbers", FadeIn(txt("one turn of 120°: the same q", TX, GREEN).move_to([2.9, -2.4, 0])))

    def p_chain_5(self, t):
        a, b = tex(r"\odot", size=150, color=BLUE_B).move_to([-3.4, 0.7, 0]), tex(r"\otimes", size=150, color=GREEN).move_to([3.4, 0.7, 0])
        self.show([FadeIn(txt("two products!", 40, RED, weight="BOLD").move_to([0, 2.4, 0]))], rt=0.6)
        t.at("The original one", FadeIn(a), FadeIn(txt("Hamilton, 1844", 34).move_to([-3.4, -0.9, 0])))
        t.at("The other one is", FadeIn(b), FadeIn(txt("our book, this course", 34).move_to([3.4, -0.9, 0])))
        t.at("one single place", FadeIn(txt("the formulas differ in one place", 34, VEC).move_to([0, -2.3, 0])))

    def p_chain_6(self, t):
        g = []
        for x, M, s, c, w in ((-3.4, A_13, r"q_{\text{next}} \otimes q_{\text{first}}", GREEN, "right"), (3.4, A_31, r"q_{\text{next}} \odot q_{\text{first}}", RED, "wrong")):
            v, b, ax = self.book_pic(lambda M=M: M, (x, 0.75), 1.3, labels=False, live=False)
            g.append((VGroup(b, ax), VGroup(tex(s, size=56, color=c), txt(w, 34, c)).arrange(DOWN, buff=0.25).move_to([x, -2.1, 0])))
        self.show([FadeIn(g[0][0]), FadeIn(g[0][1])])
        f = tex(r"q_{\text{first}} \odot q_{\text{next}}", size=60, color=BLUE_B).move_to([3.4, 0.9, 0])
        t.at("the order turns around", FadeIn(f))
        t.at("If you mix up", FadeOut(f), FadeIn(g[1][1][0]))
        t.at("the other experiment", FadeIn(g[1][0]))
        t.at("the attitude is wrong", FadeIn(g[1][1][1], scale=1.4))

    def p_chain_7(self, t):
        q = Grid([["0"], ["0"], ["0"], ["1"]], size=68).move_to([0, 0.3, 0])
        self.show([FadeIn(q)])
        a = VGroup(txt("scalar last", 38, VEC), txt("(this course)", TX, GREY_B)).arrange(DOWN, buff=0.2).move_to([-4.3, 1.4, 0])
        b = VGroup(txt("scalar first", 38, BLUE_B), tex("q_0", size=52, color=BLUE_B)).arrange(DOWN, buff=0.2).move_to([4.3, 1.4, 0])
        t.at("as the last number", FadeIn(a), q.e[3][0].animate.set_color(VEC))
        t.at("Other authors put", FadeIn(b))
        t.at("nothing has turned", FadeIn(txt("no turn", 40, VEC).move_to([-4.3, -1.0, 0])))
        t.at("half a turn about", FadeIn(txt("180° about axis 3", 40, BLUE_B).move_to([4.3, -1.0, 0])))
        t.at("who wrote them", Indicate(q, color=RED, scale_factor=1.15))

    def p_chain_8(self, t):
        box = RoundedRectangle(width=7.0, height=2.6, corner_radius=0.2, color=GREY_B, fill_color="#16263d", fill_opacity=1, stroke_width=4).move_to([0, 0.6, 0])
        self.show([FadeIn(box), FadeIn(txt("import quaternions", 38, GREEN).move_to([0, 1.1, 0]))])
        t.at("The documentation says nothing", FadeIn(txt("conventions: (not documented)", TX, GREY_B).move_to([0, 0.1, 0])))
        t.at("What do you do", FadeIn(txt("what do you do?", 42, VEC).move_to([0, -1.9, 0])))

    def p_chain_9(self, t):
        a = VGroup(txt("Test 1", 38, VEC, weight="BOLD"), txt("ask for a 90° turn", TX), txt("where is the cosine?", TX)).arrange(DOWN, buff=0.35).move_to([-3.5, 0.6, 0])
        b = VGroup(txt("Test 2", 38, VEC, weight="BOLD"), txt("combine two turns", TX), txt("same as the matrices?", TX)).arrange(DOWN, buff=0.35).move_to([3.5, 0.6, 0])
        t.go("You test it with")
        self.show([FadeIn(a[0]), FadeIn(b[0])])
        t.at("Ask the library", FadeIn(a[1]))
        t.at("look where the cosine", FadeIn(a[2]))
        t.at("Then let it combine", FadeIn(b[1]))
        t.at("compare the result", FadeIn(b[2]))
        t.at("After these two tests", FadeIn(txt("now you know the conventions", 36, GREEN).move_to([0, -1.9, 0])))

    def p_chain_10(self, t):
        a, b = tex(r"q \otimes p", size=100, color=GREEN).move_to([-3.2, 0.8, 0]), tex(r"q \odot p", size=100, color=BLUE_B).move_to([3.2, 0.8, 0])
        self.show([FadeIn(a), FadeIn(b)])
        t.at("I'm not going to tell", FadeIn(txt("where do they differ?", 42, VEC).move_to([0, -1.0, 0])))
        t.at("your own numbers", FadeIn(txt("lesson 3: find it yourself", TX, GREY_B).move_to([0, -2.1, 0])))

    def p_chain_11(self, t):
        f = tex("q", "=", r"q_{\text{next}}", r"\otimes", r"q_{\text{first}}", size=88).move_to([0, 1.2, 0])
        f[3].set_color(GREEN), f[4].set_color(VEC)
        self.show([FadeIn(f)])
        t.at("which product they use", FadeIn(txt("which product?", 38).move_to([-3.3, -1.1, 0])))
        t.at("where they put", FadeIn(txt("scalar first or last?", 38).move_to([3.3, -1.1, 0])))

    # ============================================================ 7 attitude error
    def dial(self, o=(-3.4, -0.2, 0), R=2.2):
        """The spacecraft from above. Angles are counted from the right, counterclockwise."""
        o = np.array(o, float)
        return o, R, Circle(R, color=GREY_D, stroke_width=4).move_to(o)

    def hand(self, o, L, deg, color, sw=9, dashed=False):
        p = flat(o, L, deg * D)
        return DashedLine(o, p, color=color, stroke_width=sw, dash_length=0.15) if dashed else arrow2(o, p, color, sw, 0.3)

    def craft_top(self, o, deg, k=1.0):
        b = VGroup(Rectangle(width=0.9, height=0.7, color="#c9a24a", fill_color="#c9a24a", fill_opacity=1, stroke_width=2),
                   Rectangle(width=0.35, height=0.4, color=GREY_A, fill_color=GREY_A, fill_opacity=1, stroke_width=2).move_to([0.6, 0, 0]),
                   *[Rectangle(width=0.34, height=0.95, color="#2f5fb3", fill_color="#2f5fb3", fill_opacity=1, stroke_width=2).move_to([0, s * 0.85, 0]) for s in (-1, 1)])
        return b.scale(k).rotate(deg * D, about_point=ORIGIN).shift(o)

    def p_error_1(self, t):
        o, R, ring = self.dial()
        s = Star(outer_radius=0.28, color=VEC, fill_color=VEC, fill_opacity=1).move_to(flat(o, R + 0.4, 30 * D))
        c = self.craft_top(o, 50)
        self.show([FadeIn(ring), FadeIn(c), FadeIn(s)])
        w, n = self.hand(o, R, 30, GREEN, dashed=True), self.hand(o, R, 50, WHITE)
        t.at("it isn't quite there", GrowArrow(n))
        l = VGroup(txt("should be", 36, GREEN).move_to([RX, 1.3, 0]), txt("is", 36).move_to([RX, 0.4, 0]))
        t.at("that it should have", Create(w), FadeIn(l[0]))
        t.at("that it has", FadeIn(l[1]), Indicate(n, color=WHITE))
        arc = Arc(1.5, 30 * D, 20 * D, arc_center=o, color=RED, stroke_width=9)
        t.at("the turn between", Create(arc), FadeIn(txt("the turn between them?", 36, RED).move_to([RX, -0.9, 0])))
        self.e1 = [ring, c, s, w, n, arc]

    def p_error_2(self, t):
        f = tex(r"q - q_{\text{ref}}", size=96).move_to([0, 1.3, 0])
        self.show([FadeIn(f)])
        t.at("is not a turn", Create(strike(f)), FadeIn(txt("not a turn: its length is not 1", 34, RED).move_to([0, -0.1, 0])))
        t.at("Which turn takes me", FadeIn(txt("Which turn leads from “should be” to “is”?", 36, VEC).move_to([0, -1.7, 0])))
        assert abs(np.linalg.norm(Q_NOW - Q_REF) - 1) > 0.5

    def p_error_3(self, t):
        v = View(25, 22).at((-3.6, -0.3), 1.8)
        e = unit([0.45, 0.55, 0.8])
        k = ValueTracker(1)
        ev = always_redraw(lambda: arrow2(v.p([0, 0, 0]), v.p(k.get_value() * 1.3 * e), VEC, 11, 0.34))
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        A = qcol(["q_1", "q_2", "q_3", "q_4"], size=56, name="q").move_to([1.7, 0.7, 0])
        B = qcol(["-q_1", "-q_2", "-q_3", "q_4"], size=56, name="q^{-1}").move_to([4.8, 0.7, 0])
        self.show([FadeIn(N), FadeIn(ev), FadeIn(A)])
        self.add(ev)
        t.at("Keep q four", FadeIn(B[0]), FadeIn(B[1].br), FadeIn(B[1].e[3][0]))
        t.at("change the sign", *[FadeIn(B[1].e[i][0], scale=1.4) for i in range(3)])
        t.at("That turns the axis around", k.animate.set_value(-1), rt=1.6)
        t.at("the inverse of a unit", FadeIn(txt("undoes the turn", 36, GREEN).move_to([RX, -2.0, 0])))
        self.stop(ev)

    def err_form(self, y, size=84):
        f = tex(r"\delta q", "=", "q", r"\otimes", r"q_{\text{ref}}^{-1}", size=size).move_to([0, y, 0])
        f[0].set_color(RED), f[3].set_color(GREEN), f[4].set_color(VEC)
        return f

    def p_error_4(self, t):
        f = self.err_form(1.3, 100)
        t.go("First undo the attitude")
        self.show([FadeIn(f[4], shift=0.4 * LEFT), FadeIn(txt("1. undo “should be”", TX, VEC).move_to([3.0, 0.0, 0]))])
        t.at("then apply the attitude", FadeIn(f[2:4], shift=0.4 * RIGHT), FadeIn(txt("2. apply “is”", TX).move_to([-2.4, 0.0, 0])))
        t.at("So the error quaternion", FadeIn(f[:2]))
        q = VGroup(txt("exactly on target:", 34), qcol([0, 0, 0, 1], size=MS, d=0)).arrange(RIGHT, buff=0.5).move_to([0, -1.75, 0])
        t.at("exactly where it should", FadeIn(q))

    def p_error_5(self, t):
        ring, c, s, w, n, arc = [m.copy() for m in self.e1]
        o, R = np.array([-3.4, -0.2, 0]), 2.2
        self.show([FadeIn(ring), FadeIn(s)], rt=0.7)
        lw = tex(r"30^\circ", size=52, color=GREEN).move_to([-0.35, 1.1, 0])
        ln = tex(r"50^\circ", size=52).move_to(flat(o, R + 0.55, 56 * D))
        t.at("turned by thirty degrees", Create(w), FadeIn(lw))
        t.at("turned by fifty degrees", FadeIn(c), GrowArrow(n), FadeIn(ln))
        q = qcol(DQ, size=52, name=r"\delta q").move_to([RX + 0.2, 0.9, 0])
        t.at("The formula gives", FadeIn(q))
        t.at("half is ten degrees", FadeIn(tex(r"\cos 10^\circ = 0.98", size=52, color=CS).move_to([RX + 0.2, -1.2, 0])))
        t.at("the error is twenty", Create(arc), FadeIn(tex(r"\text{error} = 20^\circ", size=60, color=RED).move_to([RX + 0.2, -2.3, 0])))

    def p_error_6(self, t):
        q = qcol(DQ, size=56, name=r"\delta q").move_to([-4.2, 0.2, 0])
        self.show([FadeIn(q)])
        g = q[1]
        t.at("the sine of an angle is", FadeIn(tex(r"\sin x \approx x", size=60, color=GREY_B).move_to([2.6, 2.2, 0])))
        t.at("take the vector part", Circumscribe(VGroup(*[g.e[i][0] for i in range(3)]), color=VEC, stroke_width=5))
        t.at("Two times zero point", FadeIn(tex(r"2 \times 0.17 \approx 0.35\ \mathrm{rad}", size=60, color=VEC).move_to([2.6, 0.8, 0])))
        t.at("that is twenty degrees", FadeIn(tex(r"= 20^\circ", size=60, color=VEC).move_to([2.6, -0.3, 0])))
        f = tex(r"2\,\delta\mathbf q_v \approx \text{the small turn that is left}", size=52, color=GREEN).move_to([1.6, -2.0, 0])
        t.at("The doubled vector part", FadeIn(f))

    def p_error_7(self, t):
        g, ar = self._flow((("error", r"$\delta\mathbf q_v"), ("gain", r"$-\,k"), ("wheels", "torque")), y=1.0, colors=[RED, WHITE, GREEN], w=3.0)
        self.show([FadeIn(g[0])], rt=0.8)
        t.at("multiplies them by a gain", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("gives them to the wheels", GrowArrow(ar[1]), FadeIn(g[2]))
        t.at("Large error", FadeIn(txt("large error: large torque", 34).move_to([0, -0.9, 0])))
        t.at("brakes with the rotation", FadeIn(txt("plus a brake: the rotation rate", 34).move_to([0, -1.7, 0])))
        t.at("in Module seven", FadeIn(txt("Module 7", 34, GREY_B).move_to([0, -2.6, 0])))

    def p_error_8(self, t):
        f = self.err_form(1.0, 96)
        self.show([FadeIn(f)])
        t.at("two times its vector", FadeIn(tex(r"\text{small error:}\quad 2\,\delta\mathbf q_v", size=64, color=VEC).move_to([0, -1.2, 0])))

    # ============================================================ 8 the long way round
    def p_long_1(self, t):
        o, R, ring = self.dial()
        k = ValueTracker(40)
        c = always_redraw(lambda: self.craft_top(o, k.get_value()))
        n = always_redraw(lambda: self.hand(o, R, k.get_value(), WHITE))
        w = self.hand(o, R, 30, GREEN, dashed=True)
        self.show([FadeIn(ring), FadeIn(c), FadeIn(w), FadeIn(n)])
        self.add(c, n)
        a = Arc(1.6, 30 * D, 10 * D, arc_center=o, color=GREEN, stroke_width=9)
        t.at("ten degrees away", Create(a), FadeIn(tex(r"10^\circ", size=60, color=GREEN).move_to([RX, 1.4, 0])))
        t.at("the other way", k.animate(rate_func=smooth).set_value(390), rt=4.0)
        t.at("three hundred and fifty", FadeIn(tex(r"350^\circ\,!", size=72, color=RED).move_to([RX, 0.0, 0]), scale=1.3))
        t.at("What has happened", FadeIn(txt("why?", 46, RED, weight="BOLD").move_to([RX, -1.6, 0])))
        self.stop(c, n)

    def p_long_2(self, t):
        a = tex(r"\delta q", size=110, color=VEC).move_to([-3.0, 0.8, 0])
        b = tex(r"-\delta q", size=110, color=RED).move_to([3.0, 0.8, 0])
        self.show([FadeIn(txt("think of the two signs", 38).move_to([0, 2.4, 0]))], rt=0.6)
        t.at("Think of the two signs", FadeIn(a), FadeIn(b))
        t.at("What does the controller see", FadeIn(txt("what does the controller see?", 38, VEC).move_to([0, -1.4, 0])))

    def p_long_3(self, t):
        a, b = qcol(DQ, size=56, name=r"\delta q"), qcol(-DQ, size=56, name=r"-\delta q")
        a.move_to([-3.6, 0.6, 0]), b.move_to([2.8, 0.6, 0])
        self.show([FadeIn(a)])
        t.at("With the opposite sign", FadeIn(b))
        t.at("the same error", FadeIn(txt("the same attitude", TX, GREEN).move_to([0, -1.35, 0])))
        t.at("looks only at the vector", *[Circumscribe(VGroup(*[g[1].e[i][0] for i in range(3)]), color=VEC, stroke_width=5) for g in (a, b)], rt=1.4)
        t.at("the wrong direction", FadeIn(txt("pushes back", 36, GREEN).move_to([-3.4, -2.3, 0])), FadeIn(txt("pushes the wrong way", 36, RED).move_to([3.4, -2.3, 0])))

    def _zeros(self):
        o, R, base = self.circle_q((-3.0, -0.2, 0), 2.1)
        z = VGroup(*[Circle(0.24, color=GREEN, stroke_width=7).move_to(flat(o, R, a)) for a in (0, PI)])
        return o, R, base, z

    def p_long_4(self, t):
        o, R, base, z = self._zeros()
        h = ValueTracker(190)
        P = always_redraw(lambda: self.point(o, R, h.get_value(), RED))
        self.show([FadeIn(base), FadeIn(P)])
        self.add(P)
        X = RX + 0.4
        t.at("There are two places", Create(z), rt=1.0)
        t.at("one on the right", Indicate(z[0], color=VEC, scale_factor=1.6), rt=0.7)
        t.at("one on the left", Indicate(z[1], color=VEC, scale_factor=1.6), rt=0.7)
        t.at("start close to the left", Indicate(P[-1], color=WHITE, scale_factor=1.8), FadeIn(txt("start: near the left one", 34).move_to([X, 1.2, 0])))
        t.at("only comes to rest", FadeIn(txt("rest: only at the right one", 34, GREEN).move_to([X, 0.2, 0])))
        t.at("it pushes away", h.animate.set_value(250), FadeOut(z[1]), rt=1.6)
        t.at("all the way around", h.animate.set_value(360), rt=2.4)
        t.at("three hundred and forty", FadeIn(txt("340°, not 20°", 40, VEC, weight="BOLD").move_to([X, -1.0, 0])))
        self.stop(P)

    def p_long_5(self, t):
        o = np.array([-3.2, -0.2, 0])
        pts = [o + (0.45 + 0.27 * q / TAU * 1.6) * np.array([np.cos(q), np.sin(q), 0]) for q in np.linspace(0, 3.6 * TAU, 160)]
        rope = VMobject(color=VEC, stroke_width=8).set_points_smoothly(pts)
        c = Circle(0.42, color=GREY_B, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to(o)
        self.show([FadeIn(c)], rt=0.6)
        t.at("It is called unwinding", FadeIn(txt("unwinding", 56, RED, weight="BOLD").move_to([RX, 1.5, 0])))
        t.at("unwind a rope", Create(rope), rt=2.0)
        t.at("It costs time", FadeIn(txt("lost time", 36).move_to([RX, 0.0, 0])))
        t.at("sweep across the Sun", FadeIn(txt("the Sun in the telescope", 36).move_to([RX, -1.0, 0])))

    def p_long_6(self, t):
        g, ar = self._flow((("look at", r"$\delta q_4"), ("negative?",), ("change the", "sign of all four")), y=1.1, colors=[CS, WHITE, GREEN], w=3.3)
        t.go("look at its last number")
        self.show([FadeIn(g[0])])
        t.at("If it is negative", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("change the sign of all", GrowArrow(ar[1]), FadeIn(g[2]))
        t.at("the short way", FadeIn(txt("now the vector part shows the short way", 34, GREEN).move_to([0, -0.8, 0])))
        t.at("multiplying with the sign", FadeIn(tex(r"\operatorname{sign}(\delta q_4)\;\delta\mathbf q_v", size=68, color=VEC).move_to([0, -2.1, 0])))

    def p_long_7(self, t):
        f = tex(r"2\cos^{-1}(\delta q_4)", size=76).move_to([0, 2.0, 0])
        t.go("take the inverse cosine")
        self.show([FadeIn(f)])
        t.at("With plus zero point", FadeIn(tex(r"+0.98\ldots \;\to\; 20^\circ", size=64, color=GREEN).move_to([-3.4, 0.4, 0])))
        t.at("With minus zero point", FadeIn(tex(r"-0.98\ldots \;\to\; 340^\circ", size=64, color=RED).move_to([3.4, 0.4, 0])))
        t.at("Take the absolute value", FadeIn(tex(r"2\cos^{-1}\lvert\delta q_4\rvert = 20^\circ", size=80, color=VEC).move_to([0, -1.6, 0]), scale=1.15))

    def p_long_8(self, t):
        a = tex(r"\cos^{-1}", size=100).move_to([-3.2, 0.6, 0])
        b = tex(r"\mathrm{atan2}", size=100).move_to([3.2, 0.6, 0])
        self.show([FadeIn(a)])
        t.at("a bad choice for very", FadeIn(txt("remember lesson 1", TX, GREY_B).move_to([-3.2, -0.7, 0])))
        t.at("a second formula", FadeIn(b))
        t.at("Decide for yourself", FadeIn(txt("which one for a telescope?", 40, VEC).move_to([0, -2.0, 0])))

    def p_long_9(self, t):
        f = tex(r"\delta q_4 < 0\;?", size=100, color=RED).move_to([-3.2, 0.5, 0])
        g = tex(r"\delta q \;\to\; -\delta q", size=84, color=GREEN).move_to([3.2, 0.5, 0])
        t.go("the sign of its last")
        self.show([FadeIn(f)])
        t.at("change all four signs", FadeIn(g))
        t.at("the long way round", FadeIn(txt("or it may take the long way round", 36).move_to([0, -1.7, 0])))

    # ============================================================ recap
    def p_recap_1(self, t):
        v = View(25, 22).at((-3.6, -0.4), 1.8)
        e = unit([0.5, 0.3, 1.0])
        a = ValueTracker(0)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: A_ax(e, a.get_value()), [None] * 3, AXES)
        ev = Vec3(v, lambda: 1.35 * e, VEC, r"\mathbf e", sw=9, tip=0.3, live=False)
        self.show([FadeIn(N), FadeIn(B), FadeIn(ev)])
        self.add(B)
        t.at("a single turn", a.animate.set_value(1.6), rt=2.0)
        f = self.q_def(72, (RX, 0.6, 0))
        t.at("The axis times the sine", FadeIn(f[:3]))
        t.at("and then the cosine", FadeIn(f[3]))
        t.at("The four squares", FadeIn(tex(r"\lVert q\rVert = 1", size=64, color=GREEN).move_to([RX, -1.9, 0])))
        self.stop(B)

    def p_recap_2(self, t):
        f = self.q_form(1.7, 58)
        self.show([FadeIn(f)])
        t.at("the largest of the four", FadeIn(txt("back: divide by the largest", 36, GREEN).move_to([0, 0.0, 0])))
        t.at("two quaternions, with", FadeIn(tex("A(-q) = A(q)", size=72, color=VEC).move_to([0, -1.6, 0])))

    def p_recap_3(self, t):
        f = tex(r"q", "=", r"q_{\text{next}}", r"\otimes", r"q_{\text{first}}", size=76).move_to([0, 1.7, 0])
        f[3].set_color(GREEN), f[4].set_color(VEC)
        self.show([FadeIn(f)])
        t.at("two different products", FadeIn(tex(r"\otimes \;\neq\; \odot", size=72, color=RED).move_to([0, 0.3, 0])))
        t.at("Then we computed the error", FadeIn(self.err_form(-1.2, 76)))
        t.at("the short way or", FadeIn(txt("sign of the last number: short or long way", TX).move_to([0, -2.5, 0])))

    def p_recap_4(self, t):
        l = column(txt("nobody can picture it", 34), txt("keep the length at 1", 34), txt("watch sign and conventions", 34), buff=0.5).move_to([-3.4, 0.0, 0])
        r = column(txt("never locks", 38, GREEN), txt("cheap to compute", 38, GREEN), buff=0.6).move_to([3.8, 0.0, 0])
        self.show([FadeIn(txt("the price", 36, GREY_B, weight="BOLD").move_to([-3.4, 2.0, 0]))], rt=0.6)
        for m, w in zip(l, ("Nobody can look at", "keep the length", "watch the sign")):
            t.at(w, FadeIn(m), rt=0.7)
        t.at("For that", FadeIn(txt("what you get", 36, GREY_B, weight="BOLD").move_to([3.8, 2.0, 0])), rt=0.6)
        t.at("never locks", FadeIn(r[0]), rt=0.7)
        t.at("cheap to compute", FadeIn(r[1]), rt=0.7)

    def p_recap_5(self, t):
        self.goals(t, ("notebook: turn the frame by 720°", "find where the two products differ", "derivations D4 and D5 on paper", "write the six functions"),
                   ("turn the frame by", "Find the place", "Then write the six", "let the grader test"), "Your turn", size=36)

    def p_recap_6(self, t):
        a = ValueTracker(0)
        v, N, B, sc = self.spin_pic(a, (-3.4, 0.0), 1.7)
        self.show([FadeIn(N), FadeIn(sc), FadeIn(B)])
        self.add(sc, B)
        t.at("But a gyro tells you", a.animate(rate_func=linear).set_value(80), FadeIn(tex(r"\boldsymbol\omega", size=100, color=VEC).move_to([1.6, 0.8, 0])), rt=3.0)
        t.at("into a new quaternion", GrowArrow(arrow2([2.4, 0.8, 0], [4.2, 0.8, 0], WHITE)), FadeIn(tex("q(t)", size=88, color=VEC).move_to([5.3, 0.8, 0])),
             a.animate(rate_func=linear).set_value(130), rt=2.0)
        t.at("That is lesson four", FadeIn(txt("Lesson 4: Attitude kinematics", 42, weight="BOLD").move_to([0, -2.6, 0])))
        self.stop(sc, B)
