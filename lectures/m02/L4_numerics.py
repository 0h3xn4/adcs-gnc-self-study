"""m02.L4 - Numerics and the gravity-gradient torque: the pictures.

The words are in L4_numerics.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the factor of the Runge-Kutta method
or its stability border (derivation D8), the first component of the gravity
torque (D7), the factor of the step doubling and the formula for the step
(exercises), the exact answer of step.5, the scalar form of the torque for a
tilt, or why the energy does not see what the arrow H sees (question).

Conventions: state x = [q, omega], scalar last, passive A(q). n is the unit
vector from the satellite to the centre of the Earth, in body axes.
Sources: L4_numerics.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
I_S = np.diag([10., 15, 20])
X_0 = np.array([0, 0, 0, 1, .4, .05, -.3])


def slope(x, tau=np.zeros(3)):
    """The change of all seven numbers (M&C Eqs. 3.79d and 3.81)."""
    v, s, w = x[:3], x[3], x[4:]
    return np.concatenate([.5 * (s * w - np.cross(w, v)), [-.5 * w @ v], np.linalg.solve(I_S, tau - np.cross(w, I_S @ w))])


def rk4(f, x, h):
    a = f(x)
    b = f(x + h / 2 * a)
    c = f(x + h / 2 * b)
    return x + h / 6 * (a + 2 * b + 2 * c + f(x + h * c))


XDOT = slope(X_0)
assert np.allclose(XDOT, [.2, .025, -.15, 0, .0075, -.08, -.005])


def drift(h, tau=np.zeros(3), T=120):
    """The largest change of H in the inertial frame, divided by the length of H."""
    x, H, D_ = X_0, I_S @ X_0[4:], []
    for _ in range(round(T / h)):
        x = rk4(lambda y: slope(y, tau), x, h)
        x = np.concatenate([x[:4] / np.linalg.norm(x[:4]), x[4:]])
        D_.append(np.linalg.norm((I_S @ x[4:]) @ A_q(x[:4]) - H))
    return max(D_) / np.linalg.norm(H)


STEPS = [.4, .2, .1]
CLEAN = [drift(h) for h in STEPS]
STRAY = [drift(h, np.array([0, 0, 5e-7])) for h in STEPS]
assert np.allclose(np.round(np.array(CLEAN) * 1e6, 3), [4.820, .303, .019], atol=2e-3) and np.allclose(np.round(np.array(STRAY) * 1e6, 1), [6.1, 4.4, 4.3], atol=.051)


def circle(h, n):
    """n Runge-Kutta steps of a point that runs on a circle with 1 rad/s."""
    z = [1 + 0j]
    for _ in range(n):
        z.append(rk4(lambda y: 1j * y, z[-1], h))
    return np.array(z)


assert round(abs(circle(1, 60)[-1]), 2) == .69 and round(abs(circle(.5, 120)[-1]), 2) == .99
assert 3 < abs(circle(3, 3)[-1]) < 3.5 and round(abs(circle(3, 10)[-1])) == 60 and round(TAU, 1) == 6.3
# gravity
MU, RE = 3.986004418e14, 6378.137e3
RO = RE + 500e3
G3 = 3 * MU / RO ** 3
I_G = np.diag([140., 160, 40])
TILT = 20 * D
N_B = np.array([-np.sin(TILT), 0, np.cos(TILT)])
TAU_G = G3 * np.cross(N_B, I_G @ N_B)
PULL = 2 * MU / RO ** 3 * 5 * 5
T_LIB = TAU / np.sqrt(G3 * (140 - 40) / 160) / 60                  # M&C Eq. (3.183), swing about axis 2
assert round(G3 * 1e6, 1) == 3.7 and np.allclose(np.round(TAU_G * 1e6), [0, -118, 0]) and round(PULL * 1e6) == 61 and round(PULL / 9.81 * 1e6) == 6
assert round(T_LIB) == 69 and round(RO / 1e3) == 6878 and round(np.sqrt(MU / RO) / 1e3, 1) == 7.6 and round(G3 * 60 * 1e4) == 2
EARTH, WARN = "#1f4f8f", "#ffb35c"


def T(s, x, y, size=36, c=WHITE, **kw):
    return txt(s, size, c, **kw).move_to([x, y, 0])


def HD(s):
    return FadeIn(txt(s, 38, GREY_B).move_to([0, 2.45, 0]))


class Lecture(BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ small shared pictures
    def f(self, parts, cols=(), size=80, at=(0, 0, 0)):
        m = MathTex(*parts, font_size=size)
        for k, c in dict(cols).items():
            m[k].set_color(c)
        return m.move_to(at)

    def earth(self, x=-3.4, top=-2.1, w=5.6, r=7.0):
        """The top of the Earth at the lower edge."""
        c = np.array([x, top - r, 0])
        a = np.arcsin(w / 2 / r)
        P = [c + r * np.array([np.sin(q), np.cos(q), 0]) for q in np.linspace(-a, a, 40)]
        return Polygon(*P, [x + w / 2, -3.05, 0], [x - w / 2, -3.05, 0], color=C3, fill_color=EARTH, fill_opacity=1, stroke_width=3)

    def longsat(self, o, a, k=1.0, axes=True, boom=False):
        """A long satellite, seen from its axis 2: axis 1 to the right, axis 3 down. a: turn to the left (rad)."""
        o = np.array([o[0], o[1], 0.])
        g = VGroup()
        if boom:
            g.add(Line([0, -.4, 0], [0, -1.75, 0], color=GREY_B, stroke_width=6), Circle(.17, color=GREY_A, fill_color=GREY_A, fill_opacity=1).move_to([0, -1.85, 0]),
                  Rectangle(width=1.0, height=.9, color=GOLD_, fill_color=GOLD_, fill_opacity=1, stroke_width=3), *[Rectangle(width=.8, height=.3, color=PANEL, fill_color=PANEL, fill_opacity=1, stroke_width=2).move_to([s * .95, 0, 0]) for s in (-1, 1)])
        else:
            g.add(Rectangle(width=.62, height=2.3, color=GOLD_, fill_color=GOLD_, fill_opacity=1, stroke_width=3), Rectangle(width=.62, height=.35, color=GREY_A, fill_color=GREY_A, fill_opacity=1, stroke_width=2).move_to([0, -1.0, 0]))
        g.scale(k, about_point=ORIGIN).rotate(a, about_point=ORIGIN).shift(o)
        if axes:
            e1, e3 = np.array([np.cos(a), np.sin(a), 0]), np.array([np.sin(a), -np.cos(a), 0])
            for e, L, c, lab in ((e1, 1.3, C1, BLAB[0]), (e3, 1.9, C3, BLAB[2])):
                l_ = tex(lab, size=52, color=c)
                g.add(arrow2(o, o + L * k * e, c, 9, .26), l_)
                place_label(l_, o + L * k * e, e)
        return g

    def rod(self, o, a, L=1.6):
        """Two equal masses on a rod. a: turn from upright (rad), to the left as seen from the front."""
        o = np.array([o[0], o[1], 0.])
        u = np.array([np.sin(a), -np.cos(a), 0])
        return VGroup(Line(o - L * u, o + L * u, color=GREY_B, stroke_width=9), *[Circle(.26, color=GOLD_, fill_color=GOLD_, fill_opacity=1).move_to(o + s * L * u) for s in (1, -1)]), o + L * u, o - L * u

    def orbit(self, o, r, k=0.0, R=1.15):
        """The Earth and an orbit."""
        o = np.array([o[0], o[1], 0.])
        return VGroup(Circle(R, color=C3, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(o), Circle(r, color=GREY_D, stroke_width=4).move_to(o))

    def state(self, x, name, d=3, size=50):
        """The seven numbers as a column, quaternion above rate."""
        g = Grid([[v] for v in x], size=size, d=d, dy=.62)
        for k in range(7):
            g.e[k][0].set_color(CS if k == 3 else VEC if k < 3 else C2)
        return VGroup(tex(name, size=size + 10), g).arrange(DOWN, buff=.25)

    # ============================================================ opening
    def p_open_1(self, t):
        o = np.array([-3.4, -.2, 0])
        q = ValueTracker(60)
        s = always_redraw(lambda: self.craft_top(flat(o, 2.2, q.get_value() * D), q.get_value() + 90, .5))
        self.show([FadeIn(self.orbit(o, 2.2)), FadeIn(s)], rt=.7)
        self.add(s)
        t.at("Landsat four and Landsat six", FadeIn(T("Landsat 4 and 6", 3.4, 2.0, 40)), q.animate(rate_func=linear).set_value(140), rt=2.0)
        t.at("with a time step of one minute", FadeIn(T("step: 1 minute", 3.4, .9, 38, C2)), q.animate(rate_func=linear).set_value(220), rt=2.2)
        t.at("with a time step of three", FadeIn(T("step: 3 minutes", 3.4, .1, 38, C1)), q.animate(rate_func=linear).set_value(300), rt=2.2)
        self.stop(s)
        t.at("The physics was the same", FadeIn(T("the same physics", 3.4, -1.1, 36, GREY_B)))

    def p_open_2(self, t):
        self.show([HD("the error of the position")], rt=.6)
        t.at("wrong by about forty seven", FadeIn(self.bar(-3.2, -1.9, 3.1 * 47 / 940, C2, "1 minute", "47 m", 1.5, 38)))
        t.at("by more than nine hundred", FadeIn(self.bar(-.4, -1.9, 3.1, C1, "3 minutes", "over 900 m", 1.5, 38)))
        t.at("twenty times larger", FadeIn(T("20 times larger", 4.2, .8, 40, VEC)))
        t.at("didn't complain", FadeIn(T("and no warning", 4.2, -.2, 40)))

    def p_open_3(self, t):
        self.show([FadeIn(tex(r"1\,234.567\,890\,123", size=96).move_to([0, .9, 0]))])
        t.at("whether you can trust", FadeIn(txt("Can you trust it?", 48, VEC).move_to([0, -.8, 0])))

    def p_open_4(self, t):
        self.goals(t, ("the complete simulator: attitude and rate", "choose the time step", "three ways to check the result"), ("We build the complete", "We choose the time step", "and we learn three ways"), "the first half")

    def p_open_5(self, t):
        o = np.array([-3.4, .6, 0])
        self.show([FadeIn(self.earth())], rt=.6)
        a = VGroup(Rectangle(width=1.0, height=.9, color=GOLD_, fill_color=GOLD_, fill_opacity=1, stroke_width=3), *[Rectangle(width=.8, height=.3, color=PANEL, fill_color=PANEL, fill_opacity=1, stroke_width=2).move_to([s * .95, 0, 0]) for s in (-1, 1)]).shift(o)
        t.at("one of the Transit series", FadeIn(a), FadeIn(T("Transit, 1963", 3.4, 2.0, 40)), rt=.8)
        k = ValueTracker(.05)
        b = always_redraw(lambda: VGroup(Line(o + [0, -.45, 0], o + [0, -.45 - 1.3 * k.get_value(), 0], color=GREY_B, stroke_width=6), Circle(.17, color=GREY_A, fill_color=GREY_A, fill_opacity=1).move_to(o + [0, -.55 - 1.3 * k.get_value(), 0])))
        t.at("unfolded a long boom", FadeIn(b), rt=.3)
        self.add(b)
        t.do(k.animate.set_value(1), rt=2.0)
        self.stop(b)
        self.lines(t, (("without any fuel", T("no fuel", 3.4, .9, 38)), ("It only used gravity", T("only gravity", 3.4, .2, 40, C2)), ("the same torque acts on every", T("acts on every satellite", 3.4, -1.0, 38, TC))))

    def p_open_6(self, t):
        self.show([HD("from before")], rt=.6)
        r = [self.f([r"\dot q", "=", r"\tfrac12\,\boldsymbol\omega\otimes q"], {0: VEC}, 76, (0, 1.2, 0)), self.f([r"I\,\dot{\boldsymbol\omega}", "=", r"-\,\boldsymbol\omega\times I\boldsymbol\omega", "+", TAU_], {0: C2, 2: HC, 4: TC}, 76, (0, -.1, 0)), T("Runge-Kutta: four looks, one step", 0, -1.5, 40)]
        self.lines(t, (("the equation for the quaternion", r[0]), ("Euler's equations from lesson", r[1]), ("the Runge Kutta method", r[2])))

    def p_open_7(self, t):
        self.goals(t, ("put attitude and rate into one simulation", "choose a time step, and prove that it is good", "use H as a free health check", "compute the torque of gravity, and its effect"),
                   ("Put attitude and rate", "Choose a time step", "Use the angular momentum", "And compute the torque"), "After this lecture you can")

    # ============================================================ 1 state
    def p_state_1(self, t):
        self.show([HD("two equations")], rt=.6)
        a = self.tile2(("Module 1", r"\dot q = \tfrac12\,\boldsymbol\omega\otimes q", "attitude"), (-3.5, 0, 0), VEC)
        b = self.tile2(("Module 2", r"I\dot{\boldsymbol\omega} = -\boldsymbol\omega\times I\boldsymbol\omega + \boldsymbol\tau", "rate"), (3.5, 0, 0), C2)
        t.at("the turning rate came from outside", FadeIn(a))
        t.at("an equation for the rate itself", FadeIn(b))

    def tile2(self, rows, at, color, w=6.0):
        g = VGroup(txt(rows[0], 36, GREY_B), tex(rows[1], size=52, color=color), txt(rows[2], 38, color)).arrange(DOWN, buff=.4)
        return VGroup(RoundedRectangle(width=w, height=3.2, corner_radius=.2, color=color, stroke_width=5), g).move_to(at)

    def p_state_2(self, t):
        g, ar = self.flow([("all rates",), ("then", "all attitudes")], y=.3, colors=[C2, VEC], w=3.8, size=38)
        self.show([], rt=.3)
        t.do(FadeIn(txt("one after the other?", 46, VEC).move_to([0, 2.2, 0])), rt=.8)
        t.at("First compute all the rates", FadeIn(g[0]))
        t.at("and then the attitude", FadeIn(ar), FadeIn(g[1]))

    def ring4(self, at=(0, 0, 0), k=1.0):
        """rate -> attitude -> torque -> rate"""
        P = [np.array(p) * k + np.array(at) for p in ([-3.4, 1.2, 0], [3.4, 1.2, 0], [0, -1.6, 0])]
        N = [VGroup(RoundedRectangle(width=3.2 * k, height=1.2 * k, corner_radius=.2, color=c, stroke_width=5, fill_color="#10141b", fill_opacity=1), txt(s, 38 * k, c)).move_to(p) for p, s, c in zip(P, ("rate", "attitude", "torque"), (C2, VEC, TC))]
        A = [arrow2(P[0] + [1.75 * k, 0, 0], P[1] + [-1.75 * k, 0, 0], WHITE, 9), arrow2(P[1] + [-.2 * k, -.75 * k, 0], P[2] + [1.75 * k, .1 * k, 0], WHITE, 9), arrow2(P[2] + [-1.75 * k, .1 * k, 0], P[0] + [.2 * k, -.75 * k, 0], WHITE, 9)]
        return N, A

    def p_state_3(self, t):
        N, A = self.ring4((0, 0, 0))
        self.show([FadeIn(N[0])], rt=.6)
        t.at("The rate changes the attitude", GrowArrow(A[0]), FadeIn(N[1]))
        t.at("the attitude can change the torque", GrowArrow(A[1]), FadeIn(N[2]))
        t.at("Think of sunlight", FadeIn(T("sunlight on a panel", 0, -2.8, 36, GREY_B)))
        t.at("And the torque changes the rate", GrowArrow(A[2]))
        t.at("So it's a circle", FadeIn(txt("a circle", 46, VEC).move_to([0, .15, 0])))

    def p_state_4(self, t):
        g = self.state(X_0, r"\mathbf x", 2)
        g.move_to([-3.6, -.1, 0])
        self.show([FadeIn(g[0])], rt=.6)
        t.at("Four for the quaternion", FadeIn(g[1].br), FadeIn(VGroup(*[g[1].e[k][0] for k in range(4)])), FadeIn(txt("attitude: 4", 38, VEC).move_to([.4, (g[1].e[1][0].get_y() + g[1].e[2][0].get_y()) / 2, 0])))
        t.at("and three for the rate", FadeIn(VGroup(*[g[1].e[k][0] for k in range(4, 7)])), FadeIn(txt("rate: 3", 38, C2).move_to([0.1, g[1].e[5][0].get_y(), 0])))
        t.at("This list is called the state", FadeIn(txt("the state", 48, WHITE, weight="BOLD").move_to([4.2, .9, 0])))
        t.at("anything about the past", FadeIn(T("no need for the past", 4.2, 0, 34, GREY_B)))

    def p_state_5(self, t):
        self.show([HD("one function: state in, change out")], rt=.6)
        t.at("It takes the state", FadeIn(self.f([r"\mathbf x = \begin{bmatrix} q\\ \boldsymbol\omega\end{bmatrix}"], {}, 72, (-4.6, .2, 0))))
        ar = arrow2([-2.9, .2, 0], [-1.7, .2, 0], WHITE)
        t.at("gives back the rate of change", GrowArrow(ar), FadeIn(self.f([r"\dot{\mathbf x} ="], {}, 72, (-.7, .2, 0))))
        a, b = tex(r"\tfrac12\,\boldsymbol\omega\otimes q", size=64, color=VEC).move_to([3.4, .85, 0]), tex(r"I^{-1}\left(\boldsymbol\tau - \boldsymbol\omega\times I\boldsymbol\omega\right)", size=64, color=C2).move_to([3.4, -.5, 0])
        br = VGroup(*[VMobject(color=WHITE, stroke_width=5).set_points_as_corners([[x + s * .2, 1.5, 0], [x, 1.5, 0], [x, -1.15, 0], [x + s * .2, -1.15, 0]]) for x, s in ((.35, 1), (6.45, -1))])
        t.at("The first four come", FadeIn(br), FadeIn(a))
        t.at("The last three come", FadeIn(b))
        t.at("we solve with the inertia", FadeIn(T("the rate part: solve, do not divide", 0, -2.2, 36, GREY_B)))

    def two_states(self):
        a, b = self.state(X_0, r"\mathbf x", 2), self.state(XDOT, r"\dot{\mathbf x}", 3)
        a.move_to([-4.4, -.25, 0]), b.move_to([-1.2, -.25, 0])
        b.shift([0, a[1].get_y() - b[1].get_y(), 0])
        return a, b

    def p_state_6(self, t):
        a, b = self.two_states()
        self.show([FadeIn(T("moments 10, 15, 20", 3.6, 2.0, 38))], rt=.6)
        t.at("lined up with the reference", FadeIn(a[0]), FadeIn(a[1].br), FadeIn(VGroup(*[a[1].e[k][0] for k in range(4)])))
        t.at("the rates are zero point four", FadeIn(VGroup(*[a[1].e[k][0] for k in range(4, 7)])))
        t.at("with half of these rates", FadeIn(b[0]), FadeIn(b[1].br), FadeIn(T("half of the rates", 3.6, .8, 38, VEC)))
        t.at("Zero point two, zero", FadeIn(VGroup(*[b[1].e[k][0] for k in range(3)])))
        t.at("The fourth one doesn't change", FadeIn(b[1].e[3][0]), FadeIn(T("the fourth: 0", 3.6, 0, 38, CS)))

    def p_state_7(self, t):
        a, b = self.two_states()
        self.show([FadeIn(a), FadeIn(b[0]), FadeIn(b[1].br), FadeIn(VGroup(*[b[1].e[k][0] for k in range(4)]))], rt=.6)
        t.at("They change as well", FadeIn(VGroup(*[b[1].e[k][0] for k in range(4, 7)])), FadeIn(T("without any torque", 3.6, 1.2, 38, C2)))
        t.at("The largest change is about", Create(SurroundingRectangle(b[1].e[5][0], color=TC, stroke_width=5, buff=.1)))
        t.at("seven numbers go in", FadeIn(T("7 in, 7 out", 3.6, -.2, 46, VEC)))
        t.at("the heart of every", FadeIn(T("the heart of a simulator", 3.6, -1.2, 36)))

    def p_state_8(self, t):
        self.show([FadeIn(self.f([r"\mathbf x = \begin{bmatrix} q\\ \boldsymbol\omega\end{bmatrix}"], {}, 84, (-3.6, .3, 0)))], rt=.6)
        t.at("form one state with seven", FadeIn(T("one state: 7 numbers", 3.0, 1.2, 40)))
        t.at("One function gives the change", FadeIn(T("one function", 3.0, .3, 40, VEC)))
        t.at("integrated together", FadeIn(T("integrated together", 3.0, -.6, 40, C2)))

    # ============================================================ 2 stages
    def rk_pic(self, o=(-6.0, -1.9), w=6.6, h=3.9):
        """One step of the method for y' = 1.2 - 0.8 y: the curve, the four trial points and the slopes."""
        g, P = self.chart(o, w, h, (0, 1.75), (0, 1.5))
        fn = lambda y: 1.2 - .8 * y  # noqa: E731
        ys = lambda x: 1.5 - 1.35 * np.exp(-.8 * x)  # noqa: E731
        H = 1.5
        y0 = .15
        k1 = fn(y0)
        k2 = fn(y0 + H / 2 * k1)
        k3 = fn(y0 + H / 2 * k2)
        k4 = fn(y0 + H * k3)
        pts = [(0, y0, k1), (H / 2, y0 + H / 2 * k1, k2), (H / 2, y0 + H / 2 * k2, k3), (H, y0 + H * k3, k4)]
        x = np.linspace(0, 1.72, 60)
        c = self.curve(P, x, ys(x), GREY_B, 5)
        S = []
        for (a, b, k), col in zip(pts, (VEC, C2, C2, C1)):
            d = P(1, k) - P(0, 0)
            d = .55 * d / np.linalg.norm(d)
            S.append(VGroup(Line(P(a, b) - d, P(a, b) + d, color=col, stroke_width=8), Dot(P(a, b), radius=.11, color=col)))
        yn = y0 + H / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        tk = VGroup(*[VGroup(DashedLine(P(a, 0), P(a, 1.42), color=GREY_D, stroke_width=4), txt(s, TS, GREY_B).move_to(P(a, 0) + [0, -.38, 0])) for a, s in ((0, "start"), (H / 2, "middle"), (H, "end"))])
        return g, P, c, S, Dot(P(H, yn), radius=.15, color=WHITE), tk

    def p_stages_1(self, t):
        g, P, c, S, e, tk = self.rk_pic()
        self.show([FadeIn(g), FadeIn(tk)], rt=.7)
        t.at("the Runge Kutta method of order four", FadeIn(T("Runge-Kutta, order 4", 3.6, 2.0, 40)))
        self.lines(t, (("Once at the beginning", [FadeIn(S[0]), FadeIn(T("1 at the start", 3.6, 1.0, 36, VEC))]), ("twice in the middle", [FadeIn(S[1]), FadeIn(S[2]), FadeIn(T("2 in the middle", 3.6, .3, 36, C2))]), ("and once at the end", [FadeIn(S[3]), FadeIn(T("1 at the end", 3.6, -.4, 36, C1))])))
        t.at("and makes the step", FadeIn(c), FadeIn(e), FadeIn(T("average, then the step", 3.6, -1.5, 36)))

    def p_stages_2(self, t):
        g, P, c, S, e, tk = self.rk_pic()
        self.show([FadeIn(g), FadeIn(tk), FadeIn(S[0]), FadeIn(txt("stages", 46, VEC, weight="BOLD").move_to([3.6, 2.0, 0]))], rt=.7)
        y0, k1 = .15, 1.2 - .8 * .15
        t.at("makes a trial step first", Create(DashedLine(P(0, y0), P(.75, y0 + .75 * k1), color=C2, stroke_width=6)), FadeIn(T("a trial step", 3.6, 1.0, 38, C2)))
        t.at("already in the middle", FadeIn(S[1]))
        t.at("What would the state be there", FadeIn(T("which state is there?", 3.6, .1, 36)))
        t.at("what would the slope be", FadeIn(T("which slope is there?", 3.6, -.6, 36)))

    def p_stages_3(self, t):
        self.show([FadeIn(self.f([TAU_, r"(\,t,\ \mathbf x\,)"], {0: TC}, 110, (0, 1.2, 0)))], rt=.7)
        t.at("Which time, and which state", FadeIn(self.f([r"t = \;?", r"\qquad", r"\mathbf x = \;?"], {0: VEC, 2: VEC}, 96, (0, -.6, 0))))

    def p_stages_4(self, t):
        g, P, c, S, e, tk = self.rk_pic()
        self.show([FadeIn(g), FadeIn(tk), FadeIn(VGroup(*S))], rt=.6)
        t.do(FadeIn(T("time and state of the stage", 3.5, 1.9, 34, C2)), rt=.7)
        t.at("the torque at the middle", *[FadeIn(tex(TAU_, size=60, color=TC).move_to(m[1].get_center() + [.55, -.16, 0])) for m in S])
        t.at("But it's a classic mistake", FadeIn(T("the classic mistake:", 3.5, .4, 34, C1)))
        t.at("to use it for all four stages", FadeIn(T("one torque for all four", 3.5, -.3, 34, C1)))

    def p_stages_5(self, t):
        o = np.array([-3.6, -3.4, 0])
        R = 3.9
        arc = Arc(radius=R, start_angle=50 * D, angle=80 * D, arc_center=o, color=GREY_D, stroke_width=4)
        q = ValueTracker(118)

        def make():
            p = flat(o, R, q.get_value() * D)
            u = -unit(p - o)
            return VGroup(arrow2(p, p + 1.1 * u, TC, 9, .28), self.craft_top(p, q.get_value() + 90, .55))
        s = always_redraw(make)
        self.show([FadeIn(self.earth(-3.6, -1.5, 5.6, 1.9 + 2.2)), FadeIn(arc), FadeIn(s)], rt=.7)
        self.add(s)
        t.at("seven and a half kilometres", FadeIn(T("7.6 km in every second", 3.5, 1.8, 38)), q.animate(rate_func=linear).set_value(90), rt=2.6)
        t.at("the direction to the Earth changes", FadeIn(T("the direction changes", 3.5, 1.0, 36, TC)), q.animate(rate_func=linear).set_value(64), rt=2.6)
        self.stop(s)
        t.at("If you freeze the torque", FadeIn(T("a frozen torque is wrong", 3.5, -.3, 34, C1)))
        t.at("nobody warns you", FadeIn(T("and no warning", 3.5, -1.0, 34, C1)))

    def p_stages_6(self, t):
        self.show([HD("after the full step")], rt=.6)
        t.at("You divide the quaternion", FadeIn(self.f([r"q", r"\ \leftarrow\ ", r"\frac{q}{\lVert q\rVert}"], {0: VEC, 2: VEC}, 100, (0, .7, 0))))
        t.at("You do it once per step", FadeIn(T("once per step, after the average", 0, -1.1, 38)))
        t.at("The rates are not touched", FadeIn(T("the rates stay as they are", 0, -1.9, 38, C2)))

    def p_stages_7(self, t):
        g, P, c, S, e, tk = self.rk_pic()
        self.show([FadeIn(g), FadeIn(tk), FadeIn(VGroup(*S))], rt=.6)
        t.at("its own time and its own", FadeIn(T("own time, own state", 3.5, 1.4, 38)))
        t.at("and the torque does too", FadeIn(T("own torque", 3.5, .6, 38, TC)))
        t.at("After the step", FadeIn(e), FadeIn(self.f([r"\lVert q\rVert = 1"], {0: VEC}, 64, (3.5, -.6, 0))))

    # ============================================================ 3 step
    def p_step_1(self, t):
        l = Line([-5.4, .2, 0], [5.4, .2, 0], color=GREY_B, stroke_width=6)
        self.show([FadeIn(l)], rt=.6)
        t.do(FadeIn(VGroup(T("short steps", -4.4, 1.6, 40, C2), T("accurate, but slow", -4.0, .9, 34, C2))), rt=.7)
        t.at("Long steps are fast", FadeIn(VGroup(T("long steps", 4.4, 1.6, 40, C1), T("fast, but wrong", 4.2, .9, 34, C1))))
        t.at("Somewhere in between", FadeIn(Dot([-.8, .2, 0], radius=.18, color=VEC)), FadeIn(T("a good choice", -.8, -.6, 40, VEC)))

    def sampled(self, o, w, h, n, col, K=3.0, name=None):
        g, P = self.chart(o, w, h, (0, TAU * K), (-1.2, 1.2))
        x = np.linspace(0, TAU * K, 200)
        xs = np.linspace(0, TAU * K, n + 1)
        return VGroup(g, self.curve(P, x, np.sin(x), GREY_B, 5)), VGroup(self.curve(P, xs, np.sin(xs), col, 6), *[Dot(P(a, np.sin(a)), radius=.09, color=col) for a in xs])

    def p_step_2(self, t):
        self.show([HD("rule 1: look for the fastest motion")], rt=.6)
        a, b = self.sampled((-6.2, -1.8), 5.6, 3.2, 4, C1), self.sampled((.6, -1.8), 5.6, 3.2, 30, C2)
        t.at("Imagine that you film", FadeIn(a[0]))
        t.at("one picture every two seconds", FadeIn(a[1]))
        t.at("You'll miss most", FadeIn(T("most of it is missing", -3.4, -2.4, 34, C1)))
        t.at("The step has to follow", FadeIn(b[0]), FadeIn(b[1]), FadeIn(T("the step follows", 3.4, -2.4, 34, C2)))

    def p_step_3(self, t):
        g, P = self.chart((-6.0, -1.7), 12.0, 3.4, (0, 60), (-1.4, 1.4))
        g.add(T("60 s", 5.6, -2.05, TS, GREY_B))
        x = np.linspace(0, 60, 700)
        slow = self.curve(P, x, np.sin(TAU * x / 60), GREY_B, 7)
        fast = self.curve(P, x, np.sin(TAU * x / 60) + .22 * np.sin(TAU * x / 3), VEC, 5)
        self.show([FadeIn(g)], rt=.5)
        t.at("The satellite may tumble slowly", Create(slow), FadeIn(T("slow: once per minute", -3.6, 2.4, 36, GREY_B)), rt=1.8)
        t.at("there may be a nutation", Create(fast), FadeIn(T("fast: a few seconds", 3.4, 2.4, 36, VEC)), rt=2.0)
        t.at("the fast part decides", FadeIn(T("the fast part decides about the step", 0, -2.7, 40, VEC)))

    def p_step_4(self, t):
        self.show([HD("rule 2: how the error shrinks")], rt=.6)
        t.at("The method has order four", FadeIn(self.f([r"\text{error} \sim (\text{step})^4"], {}, 76, (-3.2, 1.0, 0))))
        t.at("if you cut the step in half", FadeIn(self.f([r"\text{half the step}"], {}, 64, (-3.2, -.5, 0))))
        t.at("It gets sixteen times smaller", FadeIn(self.bar(2.2, -1.9, 3.7, C1, "step", None, 1.2)), FadeIn(self.bar(4.6, -1.9, 3.7 / 16, C2, "half", "1 / 16", 1.2)))
        t.at("Two times two times", FadeIn(self.f([r"2\times 2\times 2\times 2 = 16"], {0: VEC}, 64, (-3.2, -1.6, 0))))

    def p_step_5(self, t):
        self.show([FadeIn(T("the error now: 100 m", 0, 1.6, 46, C1))], rt=.7)
        t.at("one tenth of a metre", FadeIn(T("allowed: 0.1 m", 0, .5, 46, C2)))
        t.at("By what factor", FadeIn(txt("How much shorter must the step be?", 44, VEC).move_to([0, -1.2, 0])))

    def p_step_6(self, t):
        self.show([FadeIn(T("needed: 1000 times smaller", 0, 2.45, 38, C1))], rt=.7)
        g = VGroup()
        for k, (a, b) in enumerate((("1/2", "16"), ("1/4", "256"), ("1/8", "4096"))):
            y = 1.3 - 1.1 * k
            g.add(VGroup(T(a + " of the step", -3.0, y, 42), arrow2([-.6, y, 0], [.8, y, 0], WHITE, 7), T(b + " times smaller", 3.6, y, 42, C2)))
        self.lines(t, (("With half the step", g[0]), ("With a quarter of the step", g[1]), ("With one eighth", g[2])))
        t.at("something between four and eight", FadeIn(T("between 4 and 8:  the exact value is a drill", 0, -2.4, 38, VEC)))

    def p_step_7(self, t):
        a, b = self.sampled((-6.2, -1.6), 5.6, 3.2, 2, C1, 4.23), self.sampled((.6, -1.6), 5.6, 3.2, 4, C1, 4.23)
        self.show([HD("be careful"), FadeIn(a[0]), FadeIn(b[0])], rt=.6)
        t.at("once per minute", FadeIn(a[1]))
        t.at("twice per minute", FadeIn(b[1]))
        t.at("It's still useless", FadeIn(T("both are useless", 0, -2.5, 40, C1)))

    def p_step_8(self, t):
        self.show([HD("two rules")], rt=.6)
        t.do(FadeIn(txt("1   the fastest motion sets the step", 42).move_to([0, .9, 0])), rt=.7)
        t.at("half the step gives about", FadeIn(txt("2   half the step: 1/16 of the error", 42, VEC).move_to([0, -.4, 0])))

    # ============================================================ 4 stable
    def spiral(self, o, R, h, n, col=VEC, sw=4, r=.07):
        z = circle(h, n)
        P = [np.array([o[0] + R * c.real, o[1] + R * c.imag, 0]) for c in z]
        return P, VGroup(*[VGroup(Line(a, b, color=col, stroke_width=sw), Dot(b, radius=r, color=col)) for a, b in zip(P, P[1:])])

    def ringo(self, o, R):
        return VGroup(Circle(R, color=GREY_B, stroke_width=5).move_to([o[0], o[1], 0]), Dot([o[0], o[1], 0], radius=.07, color=GREY_B))

    def p_stable_1(self, t):
        o = np.array([-3.4, -.2, 0])
        q = ValueTracker(0)
        d = always_redraw(lambda: Dot(flat(o, 2.3, q.get_value()), radius=.16, color=VEC))
        self.show([HD("much too long?")], rt=.6)
        t.at("a bit worse and worse", FadeIn(T("a bit worse and worse?", 3.4, 1.6, 38, VEC)))
        t.at("A point that runs around", FadeIn(self.ringo(o, 2.3)), FadeIn(d), FadeIn(T("the simplest motion", 3.4, .8, 38)), rt=.6)
        self.add(d)
        t.do(q.animate(rate_func=linear).set_value(5), rt=max(2.0, t.remaining - .4))
        self.stop(d)

    def p_stable_2(self, t):
        o = np.array([-3.4, -.1, 0])
        P, s = self.spiral(o, 2.4, 1.0, 60)
        self.show([FadeIn(self.ringo(o, 2.4)), FadeIn(T("one turn: 6.3 s", 3.4, 1.8, 38))], rt=.6)
        t.at("a step of one second", FadeIn(T("step: 1 s", 3.4, 1.0, 42, VEC)), FadeIn(Dot(P[0], radius=.1, color=VEC)))
        t.do(LaggedStart(*[FadeIn(m) for m in s[:6]], lag_ratio=.8), rt=2.0)
        t.at("they spiral inwards", LaggedStart(*[FadeIn(m) for m in s[6:]], lag_ratio=.6), rt=3.0)
        t.at("the radius is down to", FadeIn(T("after 60 steps:", 3.4, -.4, 38)), FadeIn(T("radius 0.69", 3.4, -1.1, 44, C1)))

    def p_stable_3(self, t):
        self.show([HD("what it means for a satellite")], rt=.6)
        g, P = self.chart((-6.0, -1.9), 6.4, 3.6, (0, 60), (-1.1, 1.1), "time", None)
        z = circle(.5, 0)
        x = np.linspace(0, 60, 500)
        r = abs(circle(1, 1)[-1])
        t.at("The wobble gets smaller", FadeIn(g[:2]), Create(self.curve(P, x, r ** x * np.cos(x), VEC, 5)), FadeIn(T("the wobble shrinks", 3.6, 1.5, 38, VEC)), rt=2.0)
        t.at("The energy goes down", FadeIn(T("energy gets lost", 3.6, .7, 38)))
        t.at("very happy about the good dampers", FadeIn(T("good dampers?", 3.6, -.5, 38, C2)))
        t.at("it's only your integrator", FadeIn(T("no: your integrator", 3.6, -1.3, 40, C1)))

    def p_stable_4(self, t):
        a, b = np.array([-3.5, -.2, 0]), np.array([3.5, -.2, 0])
        P1, s1 = self.spiral(a, 1.9, 1.0, 60, C1, 4, .05)
        P2, s2 = self.spiral(b, 1.9, .5, 120, C2, 4, .05)
        self.show([FadeIn(self.ringo(a, 1.9)), FadeIn(s1), FadeIn(T("step 1 s:  0.69", -3.5, 2.35, 38, C1))], rt=.7)
        t.at("With steps of half a second", FadeIn(self.ringo(b, 1.9)), FadeIn(T("step 0.5 s", 3.5, 2.35, 38, C2)))
        t.do(LaggedStart(*[FadeIn(m) for m in s2], lag_ratio=.5), rt=2.4)
        t.at("the radius is still", FadeIn(T("0.99", 3.5, .4, 44, C2)))
        t.at("it soon becomes tiny", FadeIn(T("always there, but soon tiny", 0, -2.7, 38, VEC)))

    def p_stable_5(self, t):
        o = np.array([-3.4, -.1, 0])
        self.show([FadeIn(self.ringo(o, 1.9)), FadeIn(T("step: 3 s", 3.4, 1.4, 46, VEC))], rt=.7)
        t.at("two steps for one turn", FadeIn(T("about 2 steps per turn", 3.4, .5, 38)))
        t.at("What do you expect", FadeIn(txt("inwards, even faster?", 42, VEC).move_to([3.4, -.8, 0])))

    def p_stable_6(self, t):
        o = np.array([-3.6, -.2, 0])
        P, s = self.spiral(o, .78, 3.0, 3, C1, 7, .1)
        assert max(abs(p[1]) for p in P) < 2.9 and min(p[0] for p in P) > -6.6
        self.show([FadeIn(self.ringo(o, .78)), FadeIn(Dot(P[0], radius=.1, color=C1))], rt=.4)
        t.at("It flies away", LaggedStart(*[Create(m) for m in s], lag_ratio=.9), rt=2.2)
        t.at("the radius is more than three", FadeIn(T("3 steps: radius 3.4", 3.4, 1.9, 38, C1)))
        t.at("After ten steps", FadeIn(T("10 steps: radius 60", 3.4, 1.2, 38, C1)))
        t.at("This is called instability", FadeIn(txt("instability", 46, VEC, weight="BOLD").move_to([3.4, .1, 0])))
        t.at("multiplies the size by a certain", FadeIn(T("each step: size × factor", 3.4, -1.0, 36)))
        t.at("If it's larger than one", FadeIn(T("factor above 1: it explodes", 3.4, -1.7, 36, C1)))

    def p_stable_7(self, t):
        self.show([FadeIn(T("size × factor", 0, 1.7, 46))], rt=.6)
        t.at("in derivation D eight", FadeIn(T("the factor: your derivation D8", 0, .5, 44, VEC)))
        t.at("It is a short polynomial", FadeIn(T("a short polynomial", 0, -.5, 38)))
        t.at("where the border is", FadeIn(T("then you know where the border is", 0, -1.3, 38)))

    def p_stable_8(self, t):
        a, b = np.array([-3.5, -.4, 0]), np.array([3.5, -.4, 0])
        z = [1 + 0j]
        for _ in range(14):
            z.append(z[-1] * (1 + .4j))
        k = 2.1 / abs(z[-1])
        E = VGroup(*[Line(a + k * np.array([p.real, p.imag, 0]), a + k * np.array([q.real, q.imag, 0]), color=C1, stroke_width=6) for p, q in zip(z, z[1:])])
        P2, s2 = self.spiral(b, 1.9, 1.0, 40, C2, 4, .05)
        self.show([FadeIn(self.ringo(a, k)), FadeIn(T("forward Euler", -3.5, 2.35, 38, C1))], rt=.7)
        t.at("it always spirals outwards", LaggedStart(*[Create(m) for m in E], lag_ratio=.8), rt=2.0)
        t.at("The simple one adds energy", FadeIn(T("adds energy", -3.5, -2.8, 38, C1)))
        t.at("Runge Kutta takes a little", FadeIn(self.ringo(b, 1.9)), FadeIn(s2), FadeIn(T("Runge-Kutta 4", 3.5, 2.35, 38, C2)), FadeIn(T("takes a little away", 3.5, -2.8, 38, C2)))

    def p_stable_9(self, t):
        a, b = np.array([-3.5, .2, 0]), np.array([3.6, .2, 0])
        P1, s1 = self.spiral(a, 1.7, 1.0, 30, C2, 4, .05)
        P2, s2 = self.spiral(b, .6, 3.0, 3, C1, 7, .09)
        self.show([FadeIn(self.ringo(a, 1.7)), FadeIn(s1)], rt=.6)
        t.at("loses a little energy", FadeIn(T("a little energy lost", -3.5, -2.2, 38, C2)))
        t.at("the solution explodes", FadeIn(self.ringo(b, .6)), LaggedStart(*[Create(m) for m in s2], lag_ratio=.9), FadeIn(T("it explodes", 3.5, -2.2, 38, C1)), rt=1.4)
        t.at("It's the method", FadeIn(T("not physics: the method", 0, -2.85, 36, VEC)))

    # ============================================================ 5 double
    def p_double_1(self, t):
        self.show([HD("rules are no proof")], rt=.6)
        t.at("how accurate is this number", FadeIn(T("How accurate is this number?", 0, 1.0, 46, VEC)))
        t.at("a number as an answer", FadeIn(T("the answer should be a number", 0, -.1, 38)))
        t.at("You don't have the exact", FadeIn(T("the exact solution: unknown", 0, -1.2, 38, C1)))

    def ruler(self, x0, h, n, col, y):
        g = VGroup(Line([x0, y, 0], [x0 + 6.4, y, 0], color=GREY_B, stroke_width=5))
        for k in range(n):
            a, b = x0 + 6.4 * k / n, x0 + 6.4 * (k + 1) / n
            g.add(ArcBetweenPoints([a, y, 0], [b, y, 0], angle=-PI / 1.6, color=col, stroke_width=6))
        return g

    def p_double_2(self, t):
        self.show([HD("compute it twice")], rt=.6)
        a, b = self.ruler(-6.0, 1, 4, VEC, .5), self.ruler(-6.0, 1, 8, C2, -1.5)
        t.at("Once with your step", FadeIn(a), FadeIn(T("your step: result 1", 3.6, .8, 38, VEC)))
        t.at("once with half of it", FadeIn(b), FadeIn(T("half the step: result 2", 3.6, -1.2, 38, C2)))
        t.at("This is called step doubling", FadeIn(txt("step doubling", 46, WHITE, weight="BOLD").move_to([0, -2.6, 0])))

    def axis_res(self, y=.2):
        """The two results on a line. The place of the truth is hidden on purpose (not to scale)."""
        l = Line([-6.0, y, 0], [6.0, y, 0], color=GREY_B, stroke_width=5)
        a = VGroup(Dot([-3.6, y, 0], radius=.17, color=VEC), txt("result 1", 38, VEC).move_to([-3.6, y - .75, 0]))
        b = VGroup(Dot([1.4, y, 0], radius=.17, color=C2), txt("result 2", 38, C2).move_to([1.4, y - .75, 0]))
        c = VGroup(Rectangle(width=2.6, height=1.5, color=GREY_B, fill_color="#222a35", fill_opacity=1, stroke_width=4).move_to([4.6, y, 0]), txt("truth: ?", 40).move_to([4.6, y, 0]))
        return l, a, b, c

    def p_double_3(self, t):
        l, a, b, c = self.axis_res()
        self.show([FadeIn(l), FadeIn(a), FadeIn(b)], rt=.7)
        t.at("How can two wrong results", FadeIn(c), FadeIn(txt("How wrong are they?", 46, VEC).move_to([0, 2.0, 0])))

    def p_double_4(self, t):
        l, a, b, c = self.axis_res(.4)
        self.show([FadeIn(l), FadeIn(a), FadeIn(b), FadeIn(c)], rt=.6)
        t.at("The second result is much closer", FadeIn(T("closer, and we know how many times", 0, 2.2, 38, C2)))
        br = VGroup(Line([-3.6, 1.1, 0], [1.4, 1.1, 0], color=WHITE, stroke_width=6), *[Line([x, .95, 0], [x, 1.25, 0], color=WHITE, stroke_width=6) for x in (-3.6, 1.4)])
        t.at("the distance between the two", FadeIn(br), FadeIn(T("this distance we can see", -1.1, 1.5, 34)))
        t.at("the part of the error that has disappeared", FadeIn(T("the part that has disappeared", 0, -1.6, 38)))
        t.at("which part is left", FadeIn(T("so you can work out the part that is left", 0, -2.4, 38, VEC)))

    def p_double_5(self, t):
        g, ar = self.flow([("two results",), ("the error", "of result 2"), ("the step", "you need")], y=.4, colors=[WHITE, C2, VEC], w=3.3, size=34)
        self.show([FadeIn(g[0]), FadeIn(T("your exercise in the lesson", 0, 2.3, 38, GREY_B))], rt=.7)
        t.at("gives you the error of the finer", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("compute the step you need", FadeIn(ar[1]), FadeIn(g[2]))
        t.at("better than trying", FadeIn(T("no more trying", 0, -1.6, 38, VEC)))

    def p_double_6(self, t):
        self.show([FadeIn(T("methods that check themselves", 0, 2.4, 40))], rt=.6)
        x0, y = -5.6, .3
        w = [1.2, .7, .45, .45, .6, 1.0, 1.7, 2.0, 1.4, 1.0]
        g = VGroup(Line([x0, y, 0], [x0 + sum(w), y, 0], color=GREY_B, stroke_width=5))
        for q in w:
            g.add(ArcBetweenPoints([x0, y, 0], [x0 + q, y, 0], angle=-PI / 1.6, color=C2, stroke_width=6))
            x0 += q
        t.at("make the step longer or shorter", FadeIn(g[0]), LaggedStart(*[Create(m) for m in g[1:]], lag_ratio=.7), rt=2.2)
        t.at("They are called embedded", FadeIn(txt("embedded methods", 46, VEC, weight="BOLD").move_to([0, -1.0, 0])))
        t.at("is Runge Kutta Fehlberg", FadeIn(T("for example Runge-Kutta-Fehlberg", 0, -1.9, 36)))

    def p_double_7(self, t):
        self.show([FadeIn(T("this course: a fixed step", 0, 2.3, 42, VEC))], rt=.6)
        r = [T(s, 0, y, 38, c) for s, y, c in (("easy to understand", 1.1, WHITE), ("fast", .4, WHITE), ("the same work every time", -.3, WHITE), ("but the check is your job", -1.6, C1))]
        self.lines(t, (("easier to understand", r[0]), ("it's fast", r[1]), ("the same amount of work", r[2]), ("do the check yourself", r[3])))

    def p_double_8(self, t):
        a, b = self.ruler(-3.2, 1, 4, VEC, 1.1), self.ruler(-3.2, 1, 8, C2, -.4)
        self.show([FadeIn(T("don't guess the step", 0, 2.45, 40))], rt=.6)
        t.at("with the full step", FadeIn(a))
        t.at("with half the step", FadeIn(b))
        t.at("use the difference", FadeIn(T("the difference tells you the error", 0, -1.8, 40, VEC)))

    # ============================================================ 6 health
    def p_health_1(self, t):
        self.show([HD("without a torque")], rt=.6)
        t.at("The energy, and the angular", FadeIn(self.f(["T", r"= \text{constant}"], {0: C2}, 76, (-3.4, .9, 0))), FadeIn(self.f([HV + "_N", r"= \text{constant}"], {0: HC}, 76, (3.4, .9, 0))))
        t.at("In your simulation, they do", FadeIn(T("in a simulation: they change a little", 0, -.5, 38)))
        t.at("everything that changes there", FadeIn(T("every change is an error", 0, -1.5, 42, VEC)))

    def p_health_2(self, t):
        g, ar = self.flow([("$" + HV + "_B = I" + OM,), ("$" + HV + r"_N = A^T\mathbf H_B",), ("compare with", "the beginning")], y=.9, colors=[C2, HC, VEC], w=3.5, size=34)
        self.show([HD("at every step")], rt=.5)
        self.lines(t, (("you compute H in the body", g[0]), ("take it to the inertial frame", [FadeIn(ar[0]), FadeIn(g[1])]), ("how far it has moved", [FadeIn(ar[1]), FadeIn(g[2])])))
        f = MathTex(r"\text{drift}", "=", r"\frac{\lVert \mathbf H_N(t)-\mathbf H_N(0)\rVert}{\lVert\mathbf H_N(0)\rVert}", font_size=72).move_to([0, -1.6, 0])
        f[0].set_color(VEC)
        t.at("We call this the drift", FadeIn(f[0]))
        t.at("You divide by the length", FadeIn(f[1:]))

    def table(self, vals, col, n, y0=1.2):
        g = VGroup()
        for k in range(n):
            y = y0 - 1.1 * k
            g.add(VGroup(txt(f"{STEPS[k]} s", 42).move_to([-4.2, y, 0]), vals[k].move_to([-1.0, y, 0])))
        return g

    def nums(self, v, c):
        s = {3: "0.30", 2: "0.019"}
        return [tex(rf"{q}\times 10^{{-6}}", size=62, color=c) for q in v]

    def p_health_3(self, t):
        v = self.nums(("4.8", "0.30", "0.019"), C2)
        g = self.table(v, C2, 1)
        self.show([FadeIn(T("moments 10, 15, 20", 3.8, 1.6, 34, GREY_B)), FadeIn(T("two minutes, no torque", 3.8, 1.0, 34, GREY_B))], rt=.6)
        t.at("With a step of zero point four", FadeIn(T("step", -4.2, 2.3, 36, GREY_B)), FadeIn(T("drift", -1.0, 2.3, 36, GREY_B)), FadeIn(g[0][0]))
        t.at("about five parts in a million", FadeIn(g[0][1]))
        t.at("one number alone", FadeIn(T("one number alone", 3.8, -.4, 38, VEC)), FadeIn(T("does not say much", 3.8, -1.0, 38, VEC)))

    def p_health_4(self, t):
        v = self.nums(("4.8", "0.30", "0.019"), C2)
        g = self.table(v, C2, 1)
        self.show([FadeIn(T("step", -4.2, 2.3, 36, GREY_B)), FadeIn(T("drift", -1.0, 2.3, 36, GREY_B)), FadeIn(g), FadeIn(txt("0.2 s", 42).move_to([-4.2, .1, 0])), FadeIn(txt("?", 54, VEC).move_to([-1.0, .1, 0]))])
        t.at("if everything is right", FadeIn(txt("Your prediction?", 44, VEC).move_to([3.6, .6, 0])))

    def p_health_5(self, t):
        v = self.nums(("4.8", "0.30", "0.019"), C2)
        g = self.table(v, C2, 3)
        self.show([FadeIn(T("step", -4.2, 2.3, 36, GREY_B)), FadeIn(T("drift", -1.0, 2.3, 36, GREY_B)), FadeIn(g[0])], rt=.6)
        t.at("it falls to zero point three", FadeIn(g[1]), FadeIn(T("÷ 16", 1.6, .65, 40, VEC)))
        t.at("it falls to zero point zero one", FadeIn(g[2]), FadeIn(T("÷ 16", 1.6, -.45, 40, VEC)))
        t.at("Now you can believe", FadeIn(T("a good sign", 4.6, .1, 42, C2)))

    def p_health_6(self, t):
        self.show([FadeIn(T("now with a mistake", 0, 2.4, 40, C1))], rt=.6)
        t.at("Half a millionth of a newton", FadeIn(self.f([TAU_, r"_{\text{stray}} = 0.5\times 10^{-6}\ \mathrm{N\,m}"], {0: TC, 1: TC}, 76, (0, 1.0, 0))))
        t.at("that could be a wrong sign", FadeIn(T("a wrong sign", 0, -.4, 38)))
        t.at("an inertia matrix in the wrong", FadeIn(T("an inertia in the wrong frame", 0, -1.1, 38)))
        t.at("the same three runs", FadeIn(T("the same three runs", 0, -2.2, 38, VEC)))

    def p_health_7(self, t):
        v = self.nums(("6.1", "4.4", "4.3"), C1)
        g = self.table(v, C1, 3)
        w = self.nums(("4.8", "0.30", "0.019"), C2)
        for k, m in enumerate(w):
            m.move_to([3.1, 1.2 - 1.1 * k, 0])
        self.show([FadeIn(T("step", -4.2, 2.3, 36, GREY_B)), FadeIn(T("with the mistake", -1.0, 2.3, 34, C1)), FadeIn(g[0])], rt=.4)
        t.at("Four point four", FadeIn(g[1]), rt=.5)
        t.at("Four point three", FadeIn(g[2]), rt=.5)
        t.at("almost the same as before", FadeIn(T("without", 3.1, 2.3, 34, C2)), FadeIn(VGroup(*w)))
        t.at("the drift stops falling", Create(SurroundingRectangle(VGroup(g[1][1], g[2][1]), color=C1, stroke_width=5, buff=.2)))
        t.at("It comes from the model", FadeIn(T("not the step: the model", 0, -2.4, 42, VEC)))

    def loglog(self):
        g, P = self.chart((-5.1, -2.0), 6.3, 4.0, (np.log10(.08), np.log10(.5)), (-8.1, -4.9))
        L = np.log10
        for h in STEPS:
            g.add(Line(P(L(h), -8.1), P(L(h), -8.1) + [0, -.14, 0], color=GREY_B, stroke_width=4), txt(f"{h}", TS, GREY_B).move_to(P(L(h), -8.1) + [0, -.42, 0]))
        for k in (-8, -7, -6, -5):
            g.add(Line(P(L(.08), k), P(L(.08), k) + [-.14, 0, 0], color=GREY_B, stroke_width=4), tex(rf"10^{{{k}}}", size=44, color=GREY_B).move_to(P(L(.08), k) + [-.6, 0, 0]))
        # the lower axis runs along the bottom
        g[1].become(Line(P(L(.08), -8.1), P(L(.5), -8.1), color=GREY_B, stroke_width=4))
        def line(v, c):
            p = [P(L(h), L(q)) for h, q in zip(STEPS, v)]
            return VGroup(VMobject(color=c, stroke_width=7).set_points_as_corners(p), *[Dot(q, radius=.12, color=c) for q in p])
        return g, line(CLEAN, C2), line(STRAY, C1)

    def p_health_8(self, t):
        g, a, b = self.loglog()
        self.show([FadeIn(T("look at how it changes", 4.0, 2.3, 34))], rt=.6)
        t.at("the step to the right", FadeIn(g), FadeIn(T("step (s)", .2, -2.85, TS, GREY_B)), FadeIn(T("drift", -4.6, 2.4, TS, GREY_B)))
        t.at("Then order four is", FadeIn(a), FadeIn(T("order 4: slope 4", 4.1, -.6, 38, C2)))
        t.at("a mistake in the model is", FadeIn(b), FadeIn(T("a mistake: it goes flat", 4.1, 1.2, 36, C1)))

    def p_health_9(self, t):
        self.show([HD("remember lesson 2")], rt=.6)
        t.at("keeps the energy constant", FadeIn(T("a wrong sign keeps the energy", 0, 1.1, 40, C1)), FadeIn(T("and the length of H", 0, .4, 40, C1)))
        t.at("Look at the whole arrow", FadeIn(T("so look at the whole arrow, in the inertial frame", 0, -.9, 38, HC)))
        t.at("there's a question about", FadeIn(T("Why? A question of the lesson.", 0, -2.0, 38, VEC)))

    def p_health_10(self, t):
        g, a, b = self.loglog()
        self.show([FadeIn(g), FadeIn(T("H stands still", 4.1, 1.9, 38, HC))], rt=.6)
        t.at("its drift has to fall", FadeIn(a), FadeIn(T("half the step: ÷ 16", 4.1, .4, 38, C2)))
        t.at("If it doesn't fall", FadeIn(b), FadeIn(T("if not: the model", 4.1, -.9, 38, C1)))

    # ============================================================ 7 gravity
    def p_gravity_1(self, t):
        self.show([FadeIn(self.earth()), FadeIn(self.craft_top(np.array([-3.4, .9, 0]), 20, .9))], rt=.7)
        t.at("It comes from gravity", FadeIn(arrow2([-3.4, .3, 0], [-3.4, -1.3, 0], TC, 11, .32)), FadeIn(T("gravity", 3.4, 1.5, 44, TC)))
        t.at("Satellites are in free fall", FadeIn(T("free fall: every part is pulled", 3.4, .5, 34)))
        t.at("So why should it turn", FadeIn(txt("Why should it turn?", 42, VEC).move_to([3.4, -.7, 0])))

    def p_gravity_2(self, t):
        r, lo, hi = self.rod((-3.4, .5), 0, 1.35)
        self.show([FadeIn(self.earth()), FadeIn(r)], rt=.7)
        t.at("Gravity gets weaker with distance", FadeIn(T("weaker with distance", 3.4, 1.8, 38)))
        t.at("is pulled a little more strongly", FadeIn(arrow2(lo + [.6, 0, 0], lo + [.6, -1.05, 0], TC, 12, .3)), FadeIn(arrow2(hi + [.6, 0, 0], hi + [.6, -.7, 0], TC, 12, .3)), FadeIn(T("near side: a little more", 3.4, .8, 36, TC)), FadeIn(T("far side: a little less", 3.4, .1, 36, TC)))
        t.at("The difference is tiny", FadeIn(T("tiny, but always there", 3.4, -1.1, 38, VEC)))

    def p_gravity_3(self, t):
        o = np.array([-3.4, 1.7, 0])
        self.show([FadeIn(self.earth())], rt=.5)
        t.at("Take a boom", FadeIn(self.longsat(o, 0, 1.15, False, True)), FadeIn(T("5 kg", -4.6, -.45, 36)), FadeIn(T("5 m", -2.6, .5, 36)))
        t.at("at an altitude of five hundred", FadeIn(T("altitude 500 km", 3.4, 1.8, 38)))
        t.at("The extra force on this mass", FadeIn(tex(r"61\times 10^{-6}\ \mathrm{N}", size=76, color=TC).move_to([3.4, .5, 0])))
        t.at("what six milligrams weigh", FadeIn(T("the weight of 6 milligrams", 3.4, -.7, 36)))
        t.at("A few grains of sand", FadeIn(T("a few grains of sand", 3.4, -1.4, 36, VEC)))

    def p_gravity_4(self, t):
        A, B = (-3.4, .4), (3.4, .4)
        r1, lo, hi = self.rod(A, 0, 1.3)
        r2, l2, h2 = self.rod(B, PI / 2, 1.3)
        E = VGroup(self.earth(-3.4), self.earth(3.4))
        self.show([FadeIn(E[0]), FadeIn(E[1])], rt=.6)
        t.at("If the rod points straight down", FadeIn(r1))
        t.at("the lower mass is pulled", FadeIn(arrow2(lo, lo + [0, -.95, 0], TC, 12, .3)), FadeIn(arrow2(hi + [.5, .2, 0], hi + [.5, -.45, 0], TC, 12, .3)))
        t.at("it doesn't turn anything", FadeIn(T("no turn", -5.4, .4, 38, VEC)))
        t.at("If the rod is horizontal", FadeIn(r2))
        t.at("at the same distance", *[FadeIn(arrow2(p, p + [0, -.85, 0], TC, 12, .3)) for p in (l2, h2)])
        t.at("Nothing turns either", FadeIn(T("no turn", 3.4, 1.4, 38, VEC)))

    def p_gravity_5(self, t):
        r, lo, hi = self.rod((-3.4, .4), 45 * D, 1.6)
        self.show([FadeIn(self.earth()), FadeIn(r)])
        t.at("halfway between the two", FadeIn(txt("And now?", 50, VEC).move_to([3.4, .4, 0])))

    def p_gravity_6(self, t):
        a = ValueTracker(45 * D)
        o = (-3.4, .25)
        r = always_redraw(lambda: self.rod(o, a.get_value(), 1.5)[0])

        def fr():
            _, lo, hi = self.rod(o, a.get_value(), 1.5)
            return VGroup(arrow2(lo, lo + [0, -.75, 0], TC, 12, .3), arrow2(hi, hi + [0, .75, 0], TC, 12, .3))
        F = always_redraw(fr)
        self.show([FadeIn(self.earth()), FadeIn(r)], rt=.4)
        self.add(r)
        t.at("the lower mass is pulled more", FadeIn(F[0]), rt=.6)
        t.at("compared with the center", FadeIn(F[1]), FadeIn(T("compared with the center", 3.4, 1.8, 36, TC)), rt=.6)
        self.add(F)
        t.at("they turn the rod until", a.animate.set_value(0), rt=3.0)
        self.stop(r, F)
        t.at("a very weak hand", FadeIn(T("a very weak hand", 3.4, .5, 40, VEC)), FadeIn(T("it puts long bodies upright", 3.4, -.2, 34)))

    def gg(self, y=0.0, size=96, x=0):
        m = MathTex(TAU_, "=", r"\frac{3\,\mu}{R^3}", r"\;\mathbf n\times(I\,\mathbf n)", font_size=size).move_to([x, y, 0])
        m[0].set_color(TC), m[2].set_color(C3), m[3].set_color(VEC)
        return m

    def p_gravity_7(self, t):
        f = self.gg(-.1, 104)
        self.show([HD("add it up over all the mass")], rt=.6)
        t.at("All the details of the shape", FadeIn(T("only the inertia matrix is left", 0, 1.6, 40)))
        t.at("The torque is three times mu", FadeIn(f[:3]))
        t.at("n cross the inertia times n", FadeIn(f[3]))

    def p_gravity_8(self, t):
        f = self.gg(1.9, 76)
        self.show([FadeIn(f)], rt=.6)
        o = np.array([-3.6, -1.9, 0])
        s = np.array([-3.6, .55, 0])
        e = Circle(.95, color=C3, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(o)
        t.at("Mu is a constant that says", FadeIn(self.f([r"\mu", r"\ \text{how strongly the Earth pulls}"], {0: C3}, 48, (3.1, .5, 0))))
        t.at("The radius is the distance", FadeIn(e), FadeIn(self.craft_top(s, 0, .5)), FadeIn(DashedLine(o, s + [0, -.4, 0], color=C3, stroke_width=5)), FadeIn(tex("R", size=56, color=C3).move_to([-4.1, -.5, 0])), FadeIn(self.f([r"R", r"\ \text{from the center of the Earth}"], {0: C3}, 48, (3.1, -.4, 0))))
        t.at("n is an arrow of length one", FadeIn(arrow2(s + [.55, .1, 0], s + [.55, -1.15, 0], VEC, 12, .32)), FadeIn(tex(r"\mathbf n", size=60, color=VEC).move_to(s + [.95, -.6, 0])), FadeIn(self.f([r"\mathbf n", r"\ \text{points down: nadir}"], {0: VEC}, 48, (3.1, -1.3, 0))))
        t.at("n has to be written", FadeIn(self.f([r"\mathbf n", r"\ \text{in the axes of the body}"], {0: VEC, 1: C2}, 48, (3.1, -2.2, 0))))

    def p_gravity_9(self, t):
        self.show([HD("a pattern that you know")], rt=.6)
        t.at("we had omega cross", FadeIn(self.f([OM, r"\times (I", OM, ")"], {0: VEC, 2: VEC}, 88, (-3.4, 1.1, 0))))
        t.at("it's n cross the inertia", FadeIn(self.f([r"\mathbf n", r"\times (I", r"\mathbf n", ")"], {0: VEC, 2: VEC}, 88, (3.4, 1.1, 0))))
        t.at("when the two arrows are parallel", FadeIn(self.f([r"\mathbf n\parallel I\mathbf n:\quad", TAU_, r"= \mathbf 0"], {1: TC}, 76, (0, -.6, 0))))
        t.at("when n lies along a principal", FadeIn(T("n along a principal axis: no torque", 0, -1.9, 40, C2)))

    def p_gravity_10(self, t):
        f = self.gg(-.2, 96)
        self.show([FadeIn(T("near side: more.  far side: less.", 0, 1.8, 42))], rt=.6)
        t.at("that makes a torque", FadeIn(f[:2]))
        t.at("It depends on the inertia", FadeIn(f[3]))
        t.at("and on the distance cubed", FadeIn(f[2]))

    # ============================================================ 8 rest
    def p_rest_1(self, t):
        o = np.array([-3.4, .5, 0])
        self.show([FadeIn(self.earth())], rt=.5)
        t.at("The satellite has the moments", FadeIn(self.f([r"I = 140,\ 160,\ 40"], {}, 64, (3.4, 1.8, 0))))
        t.at("So axis three is the easy one", FadeIn(self.longsat(o, TILT, 1.0)), FadeIn(T("axis 3: the long axis", 3.4, .9, 36, C3)))
        t.at("It flies at five hundred", FadeIn(T("altitude 500 km", 3.4, .1, 36)))
        t.at("tilted by twenty degrees", FadeIn(DashedLine(o, o + [0, -2.3, 0], color=GREY_B, stroke_width=4)), FadeIn(Arc(radius=1.55, start_angle=-90 * D, angle=TILT, arc_center=o, color=VEC, stroke_width=7)), FadeIn(self.f([r"\text{tilt } 20^\circ"], {0: VEC}, 60, (3.4, -.8, 0))))

    def p_rest_2(self, t):
        self.show([HD("the factor in front")], rt=.6)
        t.at("we add the radius of the Earth", FadeIn(self.f([r"R = 6378 + 500 = 6878\ \mathrm{km}"], {}, 72, (0, 1.0, 0))))
        t.at("Then three mu divided", FadeIn(MathTex(r"\frac{3\,\mu}{R^3} = 3.7\times 10^{-6}", r"\ \frac{1}{\mathrm s^2}", font_size=80).move_to([0, -.9, 0]).set_color(C3)))

    def p_rest_3(self, t):
        self.show([HD("the arrow n, in the body")], rt=.5)
        n = VGroup(tex(r"\mathbf n =", size=60, color=VEC), Grid([[f"{x:.2f}"] for x in r2v(N_B)], size=56, dy=.75)).arrange(RIGHT, buff=.2).move_to([-4.6, .4, 0])
        t.at("minus zero point three four", FadeIn(n))
        h = VGroup(tex(r"I\mathbf n =", size=60), Grid([[f"{x:.1f}"] for x in r2v(I_G @ N_B, 1)], size=56, dy=.75)).arrange(RIGHT, buff=.2).move_to([-.9, .4, 0])
        t.at("We multiply by the inertia", FadeIn(h))
        u = VGroup(tex(TAU_ + " =", size=60, color=TC), Grid([["0"], [f"{TAU_G[1] * 1e6:.0f}"], ["0"]], size=56, dy=.75, color=TC), tex(r"\times 10^{-6}", size=52, color=TC)).arrange(RIGHT, buff=.2).move_to([3.7, .4, 0])
        t.at("we take the cross product", FadeIn(u[0]))
        t.at("The result points along", FadeIn(u[1:]))
        t.at("one hundred and eighteen", FadeIn(T("118 millionths of a newton metre, about axis 2", 0, -2.0, 38, TC)))

    def p_rest_4(self, t):
        a = ValueTracker(TILT)
        o = np.array([-3.4, .5, 0])
        s = always_redraw(lambda: self.longsat(o, a.get_value(), 1.0))
        self.show([FadeIn(self.earth()), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("It turns the long axis back", a.animate.set_value(0), FadeIn(CurvedArrow(o + 2.2 * np.array([np.sin(.75), -np.cos(.75), 0]), o + 2.2 * np.array([np.sin(.42), -np.cos(.42), 0]), angle=-.35, color=TC, stroke_width=8, tip_length=.28)), FadeIn(T("back to the Earth", 3.4, 1.8, 40, TC)), rt=2.4)
        self.stop(s)
        x = np.linspace(-1.5, 1.5, 40)
        c = np.array([3.4, -1.3, 0])
        t.at("That's the marble in the bowl", FadeIn(VMobject(color=GREY_B, stroke_width=9).set_points_smoothly([c + [q, .6 * q * q, 0] for q in x])), FadeIn(Dot(c + [0, .27, 0], radius=.25, color=C2)))

    def p_rest_5(self, t):
        q = ValueTracker(0)
        o = np.array([-3.4, .5, 0])
        s = always_redraw(lambda: self.longsat(o, TILT * np.cos(q.get_value()), 1.0, False))
        self.show([FadeIn(self.earth()), FadeIn(s)], rt=.4)
        self.add(s)
        t.at("It swings through", q.animate(rate_func=linear).set_value(5), rt=3.4)
        t.at("This slow swinging is called", FadeIn(txt("libration", 48, VEC, weight="BOLD").move_to([3.4, 1.7, 0])), q.animate(rate_func=linear).set_value(8), rt=2.0)
        t.at("takes sixty nine minutes", FadeIn(T("one swing: 69 minutes", 3.4, .5, 40)), q.animate(rate_func=linear).set_value(12), rt=2.6)
        t.at("a pendulum with a lot", FadeIn(T("a very slow pendulum", 3.4, -.4, 36, GREY_B)), q.animate(rate_func=linear).set_value(5 * PI), rt=2.0)
        self.stop(s)

    def p_rest_6(self, t):
        o = np.array([-3.4, .4, 0])
        self.show([FadeIn(self.earth()), FadeIn(self.longsat(o, -PI / 2, 1.0))])
        t.at("for example axis one", FadeIn(T("axis 1 points down", 3.4, 1.5, 38, C1)))
        t.at("Could the satellite rest", FadeIn(txt("Can it rest like this?", 42, VEC).move_to([3.4, .3, 0])))

    def p_rest_7(self, t):
        a = ValueTracker(-PI / 2)
        o = np.array([-3.4, .4, 0])
        s = always_redraw(lambda: self.longsat(o, a.get_value(), 1.0, False))
        self.show([FadeIn(self.earth()), FadeIn(s), FadeIn(T("on paper: yes", 3.4, 2.0, 38))], rt=.5)
        self.add(s)
        t.at("not in reality", FadeIn(T("in reality: no", 3.4, 1.3, 38, C1)))
        t.at("The smallest tilt makes it", a.animate(rate_func=lambda x: x ** 3).set_value(0), rt=3.0)
        self.stop(s)
        t.at("wants the axis with the smallest", FadeIn(T("the smallest moment", 3.4, -.1, 40, C3)), FadeIn(T("points to the Earth", 3.4, -.8, 40, C3)))

    def p_rest_8(self, t):
        o = np.array([-3.4, 1.4, 0])
        self.show([FadeIn(self.earth())], rt=.5)
        t.at("The satellite unfolds a long boom", FadeIn(self.longsat(o, 0, 1.15, False, True)), FadeIn(T("a long boom, a small mass", 3.4, 1.8, 36)))
        t.at("two of the moments much larger", FadeIn(T("two moments: large", 3.4, .9, 36)))
        t.at("the third one stays small", FadeIn(T("the third: small", 3.4, .2, 36, C3)))
        t.at("for free", FadeIn(T("upright, for free", 3.4, -.7, 38, C2)))
        t.at("settle upside down", FadeIn(T("unfold it at the right moment!", 3.4, -1.7, 34, C1)))

    def p_rest_9(self, t):
        o = np.array([-3.4, .5, 0])
        self.show([FadeIn(self.earth()), FadeIn(self.longsat(o, 0, 1.0, False)), FadeIn(self.f([TAU_, r"\sim\mathbf n\times(I\mathbf n)"], {0: TC}, 72, (3.4, 1.2, 0)))])
        t.at("Which one", FadeIn(txt("Which motion is free?", 42, VEC).move_to([3.4, -.2, 0])))

    def p_rest_10(self, t):
        v = View(24, 18).at((-3.4, .6), 1.15)
        a = ValueTracker(0)
        s = Solid(v, lambda: R3(a.get_value()), box_faces((0, 0, 0), (.6, .6, 2.2), {"*": GOLD_, "+1": PANEL, "-3": GREY_A}), 1.0)
        self.show([FadeIn(self.earth()), FadeIn(s)], rt=.5)
        self.add(s)
        t.at("always at a right angle", FadeIn(self.f([TAU_, r"\perp\mathbf n"], {0: TC}, 84, (3.4, 1.6, 0))))
        t.at("can turn about this line", FadeIn(DashedLine(v.p([0, 0, 1.75]), v.p([0, 0, -2.0]), color=VEC, stroke_width=5)), a.animate(rate_func=linear).set_value(5), FadeIn(T("free: about the line down", 3.4, .4, 36, VEC)), rt=3.4)
        self.stop(s)
        t.at("like a small wheel", FadeIn(T("a wheel or magnetic coils", 3.4, -.8, 34, C2)))

    def p_rest_11(self, t):
        self.show([HD("if you don't want it")], rt=.6)
        t.at("Then it's a disturbance", FadeIn(txt("a disturbance torque", 46, TC, weight="BOLD").move_to([0, 1.2, 0])))
        t.at("about two ten thousandths", FadeIn(self.f([r"\text{up to about } 2\times 10^{-4}\ \mathrm{N\,m}"], {}, 68, (0, 0, 0))))
        t.at("it adds up", FadeIn(T("the wheels have to work against it, on every orbit", 0, -1.3, 36)))
        t.at("You'll need this in the project", FadeIn(T("you need it in the project", 0, -2.2, 36, VEC)))

    def p_rest_12(self, t):
        o = np.array([-3.4, .5, 0])
        q = ValueTracker(0)
        s = always_redraw(lambda: self.longsat(o, TILT * np.sin(q.get_value()), 1.0, False))
        self.show([FadeIn(self.earth()), FadeIn(s)], rt=.5)
        self.add(s)
        t.do(q.animate(rate_func=linear).set_value(3), FadeIn(T("smallest moment: down", 3.4, 1.3, 36, C3)), rt=2.4)
        t.at("lets it swing around", q.animate(rate_func=linear).set_value(TAU), FadeIn(T("it swings around that", 3.4, .5, 36)), rt=2.4)
        self.stop(s)
        t.at("gravity can't do anything", FadeIn(T("about that line: nothing", 3.4, -.6, 36, C1)))

    # ============================================================ recap
    def p_recap_1(self, t):
        o = np.array([-3.4, -.3, 0])
        q = ValueTracker(20)
        s = always_redraw(lambda: self.craft_top(flat(o, 2.1, q.get_value() * D), q.get_value() + 90, .5))
        self.show([FadeIn(self.orbit(o, 2.1)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("The computer printed", q.animate(rate_func=linear).set_value(150), FadeIn(T("wrong by 900 metres", 3.4, 1.0, 38, C1)), rt=3.0)
        self.stop(s)
        t.at("looked just as good", FadeIn(T("and it looked good", 3.4, .2, 38)))

    def p_recap_2(self, t):
        self.show([FadeIn(T("one state: 7 numbers", 0, 1.8, 42, VEC))], rt=.8)
        t.at("Every stage of the method", FadeIn(T("every stage: own time, state and torque", 0, .5, 40)))
        t.at("The fastest motion sets", FadeIn(T("the fastest motion sets the step", 0, -.8, 40, C2)))

    def p_recap_3(self, t):
        g, a, b = self.loglog()
        self.show([FadeIn(T("don't believe it: check it", 3.6, 2.35, 34, VEC))], rt=.6)
        t.at("You compute with half", FadeIn(T("compute twice", 4.1, 1.2, 38)))
        t.at("Its drift should fall", FadeIn(g), FadeIn(a), FadeIn(T("drift ÷ 16", 4.1, .2, 38, C2)))
        t.at("If it stays", FadeIn(b), FadeIn(T("if it stays: the model", 4.1, -.8, 36, C1)))

    def p_recap_4(self, t):
        o = np.array([-3.4, .5, 0])
        q = ValueTracker(0)
        s = always_redraw(lambda: self.longsat(o, TILT * np.cos(q.get_value()), 1.0, False))
        self.show([FadeIn(self.earth()), FadeIn(s)], rt=.5)
        self.add(s)
        t.at("the smallest moment towards", FadeIn(T("smallest moment: down", 3.4, 1.2, 36, C3)), q.animate(rate_func=linear).set_value(4), rt=2.6)
        t.at("swing like a very slow", FadeIn(T("a very slow pendulum", 3.4, .3, 36)), q.animate(rate_func=linear).set_value(3 * PI), rt=2.6)
        self.stop(s)

    def p_recap_5(self, t):
        r = column(*[txt(f"{k}   {s}", 38) for k, s in enumerate(("D7: the first component of the torque", "D8: the factor of Runge-Kutta", "the last functions of this module", "the drift study: first write down the slope"), 1)], buff=.6).move_to([0, -.1, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([HD("your turn")], rt=.6)
        self.lines(t, (("In derivation D seven", r[0]), ("In D eight", r[1]), ("Then you write the last", r[2]), ("write down the slope", r[3])))

    def p_recap_6(self, t):
        g, ar = self.flow([("the project", "of Module 2"), ("the exam",)], y=.3, colors=[C2, VEC], w=4.0, size=40)
        self.show([HD("what comes next")], rt=.6)
        t.at("for the project of this module", FadeIn(g[0]))
        t.at("After that comes the exam", FadeIn(ar), FadeIn(g[1]))

    def p_recap_7(self, t):
        r = [T(s, 0, y, 42, c) for s, y, c in (("Module 1: how it moves", 1.8, GREY_B), ("Module 2: why it moves", .8, GREY_B), ("Module 3: where it is", -.6, VEC))]
        self.show([FadeIn(r[0])], rt=.7)
        self.lines(t, (("In Module two", r[1]), ("In the next module", r[2])))


def r2v(v, d=2):
    return np.round(v, d) + 0.0
