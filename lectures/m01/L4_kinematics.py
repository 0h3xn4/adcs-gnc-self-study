"""m01.L4 - Attitude kinematics and integration: the pictures.

The words are in L4_kinematics.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not write out the 4x3 matrix Xi(q) (exercise
of the lesson), the rate of q4 in components (derivation D6), either quaternion
product in components, a measured order slope, the reason why forward Euler
grows the norm, or which method wins at which rate (questions of the lesson).

Conventions (M&C): passive attitude matrix, scalar part last, omega = rate of B
relative to N in B components, qdot = 1/2 [omega; 0] (x) q.
Sources: L4_kinematics.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
W = np.array([0.3, 0.0, 0.4])                                    # the gyro reading of the lecture, rad/s
WN = float(np.linalg.norm(W))
EW, H = W / WN, 0.1
assert np.isclose(WN, 0.5) and np.allclose(EW, [.6, 0, .8]) and round(np.degrees(WN)) == 29
assert np.isclose(WN * H, .05) and round(np.degrees(WN * H)) == 3


def step(w, h):
    """The quaternion of a step with a constant rate (M&C Eqs. 6.60-6.61)."""
    n = np.linalg.norm(w)
    return np.array([0, 0, 0, 1.0]) if n == 0 else Q(np.asarray(w) / n, n * h)


SHORT, EXACT = np.append(W * H / 2, 1.0), step(W, H)
assert np.allclose(SHORT[:3], [.015, 0, .02]) and np.allclose(np.round(EXACT, 5)[:3], SHORT[:3]) and r2(EXACT[3], 4) == 0.9997
assert WN * 60 == 30 and 4.7 < 30 / TAU < 5
for _w, _q in ((W, Q([1, 2, -1], 1.1)), ([.2, -.5, .1], Q([0, 1, 3], 2.5))):   # the step on the left, against matrices
    assert np.allclose(A_q(then(_q, step(_w, .3))), A_ax(_w, np.linalg.norm(_w) * .3) @ A_q(_q))


def qdot(w, q):
    """1/2 [w; 0] (x) q as a limit: the derivative of the exact step (checked against M&C Eq. 3.17)."""
    h = 1e-6
    a, b = step(w, h), step(w, -h)
    return (_mul(a, q) - _mul(b, q)) / (2 * h)


def _mul(q, p):                                                  # M&C Eq. (2.82a), for the numbers only
    return np.append(p[3] * q[:3] + q[3] * p[:3] - np.cross(q[:3], p[:3]), q[3] * p[3] - q[:3] @ p[:3])


assert abs(qdot([.4, -.2, .7], Q([1, 1, 2], 1.3)) @ Q([1, 1, 2], 1.3)) < 1e-9      # q . qdot = 0
# Runge-Kutta on xdot = x, one step of 1 s
K1 = 1.0
K2 = 1 + K1 / 2
K3 = 1 + K2 / 2
K4 = 1 + K3
AVG = (K1 + 2 * K2 + 2 * K3 + K4) / 6
assert (K1, K2, K3, K4) == (1, 1.5, 1.75, 2.75) and r2(AVG) == 1.71 and r2(1 + AVG) == 2.71 and r2(np.e) == 2.72


def rk4_norms(w, h, n):
    """The length of q after each Runge-Kutta step, without normalizing."""
    f = lambda t, q: 0.5 * _mul(np.append(w(t), 0), q)  # noqa: E731
    q, out = np.array([0, 0, 0, 1.0]), [1.0]
    for i in range(n):
        t = i * h
        a = f(t, q)
        b = f(t + h / 2, q + h / 2 * a)
        c = f(t + h / 2, q + h / 2 * b)
        d = f(t + h, q + h * c)
        q = q + h / 6 * (a + 2 * b + 2 * c + d)
        out.append(float(np.linalg.norm(q)))
    return np.array(out), q


NORMS, Q_END = rk4_norms(lambda t: np.array([.3 * np.cos(2 * t), .3 * np.sin(2 * t), .1]), .5, 120)
assert r2(NORMS[-1], 4) == 1.0007 and np.all(np.diff(NORMS) > 0)
assert r2(np.linalg.norm(A_q(Q_END)[0]), 4) == 1.0013 and np.isclose(np.linalg.norm(A_q(Q_END)[0]), NORMS[-1] ** 2)
# coning: a rate of 0.5 rad/s that goes around in the plane of b1 and b2, four cycles
CW, CT = 2.0, 4 * np.pi
CQ = [np.array([0, 0, 0, 1.0])]
for _k in range(4000):
    _t = (_k + .5) * CT / 4000
    CQ.append(_mul(step([.5 * np.cos(CW * _t), .5 * np.sin(CW * _t), 0], CT / 4000), CQ[-1]))
CQ = np.array(CQ)
C_ANG = np.degrees(2 * np.arccos(abs(CQ[-1][3])))
assert round(C_ANG) == 44 and abs(unit(CQ[-1][:3])[2]) > 0.95 and CT * CW / TAU == 4


def turn(e, a):
    """Active turn of a vector (for the arm trick)."""
    return A_ax(e, a).T


# the arm trick: x forward, y left, z up. Lift sideways, swing to the front, lower.
MOVES = [([1, 0, 0], -90), ([0, 0, 1], 90), ([0, 1, 0], 90)]
_arm, _thumb = np.array([0, 0, -1.0]), np.array([1.0, 0, 0])
for _e, _a in MOVES:
    assert abs(np.dot(_e, _arm)) < 1e-9                          # never a twist about the arm
    _arm, _thumb = turn(_e, _a * D) @ _arm, turn(_e, _a * D) @ _thumb
assert np.allclose(_arm, [0, 0, -1]) and np.allclose(_thumb, [0, 1, 0])     # the thumb of the right arm points left: to the body

OM = r"\boldsymbol\omega"
OMX = r"[\boldsymbol\omega\times]"
DT = r"\Delta t"


def plot(x, y, w, h, at, sx=None, sy=None):
    return Axes(x_range=[*x, sx or (x[1] - x[0])], y_range=[*y, sy or (y[1] - y[0])], x_length=w, y_length=h, tips=False,
                axis_config={"color": GREY_B, "stroke_width": 4, "include_ticks": bool(sx)}).move_to(at)


def rate(t):
    """A made-up rate curve for the sketches."""
    return 1.2 + 0.55 * np.sin(1.1 * t) + 0.3 * np.sin(2.3 * t + 1)


class Lecture(AttitudePictures, ScriptedLecture):

    # ============================================================ small shared pictures
    def eq_q(self, y=0, size=92, x=0):
        f = tex(r"\dot q", "=", r"\tfrac12", OM, r"\otimes", "q", size=size).move_to([x, y, 0])
        f[2].set_color(C2), f[3].set_color(VEC), f[4].set_color(GREEN)
        return f

    def eq_A(self, y=0, size=92, x=0):
        f = tex(r"\dot A", "=", "-", OMX, r"\,A", size=size).move_to([x, y, 0])
        f[3].set_color(VEC)
        return f

    def galaxy(self, c, k=1.0):
        rng = np.random.default_rng(2)
        g = VGroup(Dot(c, radius=0.13 * k, color="#fff0c0"))
        for arm in (0, PI):
            for q in np.linspace(0.3, 2.2 * PI, 46):
                r = 0.17 * k * q + rng.normal(0, 0.03)
                p = [r * np.cos(q + arm), 0.55 * r * np.sin(q + arm), 0]
                g.add(Dot(np.array(c) + p, radius=rng.uniform(.02, .045), color=interpolate_color(ManimColor("#fff0c0"), BLUE_B, q / 7)))
        return g.rotate(0.35, about_point=np.array(c, float))

    def body_om(self, c=(-3.6, -0.4), s=1.9, k=2.6, view=(35, 22), craft=True):
        """The body frame with the rate arrow of the example (k = length of the arrow per rad/s)."""
        v = View(*view).at(c, s)
        sc = spacecraft(v, lambda: np.eye(3), 0.8, live=False) if craft else VGroup()
        ax = frame3(v, lambda: 1.15 * np.eye(3), BLAB, AXES, live=False)
        om = Vec3(v, lambda: k * W, VEC, OM, sw=11, tip=0.32, live=False)
        return v, sc, ax, om

    # ============================================================ opening
    def p_open_1(self, t):
        v = View(-40, 18).at((-4.2, -0.5), 1.5)
        sc = spacecraft(v, lambda: R3(0.35), 1.2, live=False)
        gal = self.galaxy([4.4, 0.9, 0], 1.0)
        a = v.p(R3(0.35).T @ [0.65, 0, 0])
        beam = Polygon(a, [3.4, 1.6, 0], [3.4, 0.2, 0], color=VEC, fill_color=VEC, fill_opacity=0.12, stroke_width=0)
        self.show([FadeIn(sc), FadeIn(gal)])
        t.at("a long picture", FadeIn(beam))
        st = txt("star tracker", 34, GREEN).move_to([-4.2, 2.3, 0])
        t.at("the star tracker goes blind", FadeIn(st), rt=0.6)
        t.at("something bright", Create(strike(st)))
        t.at("no attitude at all", FadeIn(txt("no attitude for 60 s", 36, RED).move_to([-3.6, -2.5, 0])))
        t.at("the telescope has to stay", Indicate(gal, color=VEC, scale_factor=1.08))

    def p_open_2(self, t):
        a = VGroup(txt("last good attitude", 34), tex("q(0)", size=72, color=VEC)).arrange(DOWN, buff=0.4).move_to([-4.0, 1.0, 0])
        b = VGroup(txt("gyros: how fast it turns", 34), tex(OM + "(t)", size=72, color=VEC)).arrange(DOWN, buff=0.4).move_to([3.2, 1.0, 0])
        plus = tex("+", size=80).move_to([-0.8, 0.6, 0])
        t.go("You have the last")
        self.show([FadeIn(a)])
        t.at("and you have the gyros", FadeIn(plus), FadeIn(b[0]))
        t.at("how fast you are turning", FadeIn(b[1]))
        c = VGroup(tex(r"\Downarrow", size=72), tex(r"q(t)\,?", size=88, color=GREEN)).arrange(DOWN, buff=0.3).move_to([0, -1.6, 0])
        t.at("can you work out", FadeIn(c))

    def p_open_3(self, t):
        road = VMobject(color=GREY_D, stroke_width=46).set_points_smoothly([np.array(p, float) for p in ([-6.55, -1.5, 0], [-3.5, -0.9, 0], [0, 0.2, 0], [3.5, 0.3, 0], [6.55, 1.2, 0])])
        k = ValueTracker(0.1)
        tun = Rectangle(width=5.6, height=2.6, color=GREY_B, fill_color=GREY_E, fill_opacity=0.75, stroke_width=4).move_to([0.6, 0.15, 0])

        def car():
            s = k.get_value()
            p, q = road.point_from_proportion(s), road.point_from_proportion(min(1, s + 0.01))
            return Triangle(color=VEC, fill_color=VEC, fill_opacity=1).scale(0.32).stretch(0.75, 0).rotate(angle_of_vector(q - p) - PI / 2).move_to(p)
        c = always_redraw(car)
        self.show([FadeIn(road), FadeIn(tun), FadeIn(c)])
        self.add(c)
        t.at("loses the satellites", k.animate(rate_func=linear).set_value(0.4), FadeIn(txt("no signal", TX, RED).move_to([0.6, 1.8, 0])), rt=2.2)
        t.at("where you entered", FadeIn(txt("start + speed", TX, GREEN).move_to([-4.4, 0.7, 0])))
        t.at("moving the little arrow", k.animate(rate_func=linear).set_value(0.85), rt=3.0)
        e = Circle(0.6, color=RED, stroke_width=5).move_to(road.point_from_proportion(0.85))
        t.at("the errors add up", Create(e))
        self.stop(c)

    def p_open_4(self, t):
        g, ar = self.flow((("star tracker", "measures"), ("gyros carry", "it forward"), ("star tracker", "measures")), y=0.8,
                          colors=[GREEN, VEC, GREEN], w=3.4)
        self.show([FadeIn(g[0])], rt=0.8)
        t.at("In between two measurements", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("with the gyros", GrowArrow(ar[1]), FadeIn(g[2]))
        t.at("one half of the filter", FadeIn(txt("one half of the filter in Module 6", 36).move_to([0, -1.5, 0])))

    def p_open_5(self, t):
        X = [-4.4, 0, 4.4]
        h = VGroup(*[txt(s, 34, GREY_B).move_to([x, 1.9, 0]) for s, x in zip(("Lesson 1", "Lesson 3", "Lesson 3"), X)])
        a = tex("A,\\; \\mathbf e,\\; \\varphi", size=72).move_to([X[0], 0.6, 0])
        b = self.q_def(50, (X[1], 0.3, 0))
        c = tex(r"q_{\text{next}}", r"\otimes", r"q_{\text{first}}", size=60).move_to([X[2], 0.6, 0])
        c[1].set_color(GREEN), c[2].set_color(VEC)
        self.show([FadeIn(h[0]), FadeIn(a[0])])
        t.at("one turn about one axis", Indicate(a, color=VEC))
        t.at("packed that turn into", FadeIn(h[1]), FadeIn(b))
        t.at("we combined two turns", FadeIn(h[2]), FadeIn(c))
        t.at("the new one on the left", Indicate(c[0], color=GREEN, scale_factor=1.3), FadeIn(txt("new turn on the left", TX, GREEN).move_to([X[2], -0.7, 0])))
        t.at("does most of the work", Create(SurroundingRectangle(c, color=GREEN, stroke_width=5, buff=0.25)))

    def p_open_6(self, t):
        self.goals(t, ("explain the three numbers of a gyro", "write down how a quaternion changes", "move an attitude forward in time",
                       "recognise two silent traps"),
                   ("Explain what the three", "Write down the equation", "Move an attitude forward", "And recognise two traps"), "After this lecture you can")

    # ============================================================ 1 rate
    def p_rate_1(self, t):
        self.a = a = ValueTracker(0)
        v, N, B, sc = self.spin_pic(a, (-3.6, -0.2), 1.8)
        self.show([FadeIn(N), FadeIn(sc), FadeIn(B)])
        self.add(sc, B)
        t.at("one degree every second", FadeIn(txt("1° per second", 40, VEC).move_to([RX, 1.6, 0])), a.animate(rate_func=linear).set_value(25), rt=3.0)
        t.at("How fast is it turning", FadeIn(txt("how fast?", 40).move_to([RX, 0.1, 0])))
        t.at("about which axis", FadeIn(txt("about which axis?", 40).move_to([RX, -1.1, 0])))
        self.stop(sc, B)

    def p_rate_2(self, t):
        a, k = ValueTracker(0), ValueTracker(1.0)
        v = View(30, 22).at((-3.6, -1.0), 1.7)
        e = unit([0.25, 0.35, 1.0])
        sc = spacecraft(v, lambda: A_ax(e, a.get_value()), 1.0)
        om = Vec3(v, lambda: max(0.03, k.get_value()) * 1.5 * e, VEC, OM, size=64, sw=12, tip=0.34)
        self.show([FadeIn(sc)])
        self.add(sc)
        t.at("we call it omega", GrowArrow(om.arrow), FadeIn(om.lab))
        self.add(om)
        X = RX
        ta = turn_arrow(v, e, radius=0.55, height=0.75, sw=6)
        t.at("along the axis of the turn", FadeIn(txt("direction = axis of the turn", 34).move_to([X, 1.6, 0])))
        t.at("when your fingers curl", FadeIn(ta), a.animate(rate_func=linear).set_value(1.8), rt=2.6)
        t.at("its length is the speed", FadeIn(txt("length = speed of the turn", 34).move_to([X, 0.6, 0])))
        t.at("A long arrow", k.animate.set_value(1.35), a.animate(rate_func=linear).set_value(4.6), rt=2.0)
        t.at("No arrow", k.animate.set_value(0.02), FadeOut(ta), FadeOut(om.lab), rt=0.8)
        self.stop(sc, om)

    def p_rate_3(self, t):
        v, sc, ax, om = self.body_om()
        self.show([FadeIn(sc), FadeIn(ax), FadeIn(om)])
        S = VGroup(*[shadow(v, 2.6 * W, np.eye(3)[i], c) for i, c in ((0, C1), (2, C3))])
        g = VGroup(tex(OM + "=", size=64), Grid([[r"\omega_1"], [r"\omega_2"], [r"\omega_3"]], size=60)).arrange(RIGHT, buff=0.25).move_to([RX, 0.9, 0])
        g[0].set_color(VEC)
        t.at("bolted to the spacecraft", FadeIn(g[0]), FadeIn(g[1].br))
        t.at("along b one", FadeIn(S), *[FadeIn(g[1].e[i][0]) for i in range(3)])
        t.at("the rate of the body", FadeIn(txt("rate of the body, seen from N", TX).move_to([RX, -0.8, 0])))
        t.at("always body numbers", FadeIn(txt("always body numbers", 36, VEC).move_to([RX, -1.6, 0])))

    def p_rate_4(self, t):
        g = VGroup(tex(OM + "=", size=64, color=VEC), colv(W, d=1, size=60), tex(r"\mathrm{rad/s}", size=48)).arrange(RIGHT, buff=0.25).move_to([-3.6, 0.6, 0])
        self.show([FadeIn(g[0]), FadeIn(g[1].br)], rt=0.8)
        t.at("zero point three", *[FadeIn(g[1].e[i][0]) for i in range(3)])
        t.at("radians per second", FadeIn(g[2]))
        X = RX + 0.1
        t.at("The length of the arrow", FadeIn(tex(r"\lVert" + OM + r"\rVert = \sqrt{0.09 + 0.16}", size=60).move_to([X, 1.4, 0])))
        t.at("That is zero point five", FadeIn(tex(r"= 0.5\ \mathrm{rad/s}", size=64, color=VEC).move_to([X, 0.2, 0])))
        t.at("about twenty nine degrees", FadeIn(tex(r"\approx 29^\circ\ \text{per second}", size=60).move_to([X, -1.0, 0])))

    def p_rate_5(self, t):
        v, sc, ax, om = self.body_om()
        self.show([FadeIn(sc), FadeIn(ax), FadeIn(om)])
        f = VGroup(tex(r"\mathbf e = \frac{" + OM + r"}{\lVert" + OM + r"\rVert} =", size=60), colv(EW, d=1, size=60)).arrange(RIGHT, buff=0.25).move_to([RX, 1.0, 0])
        t.at("Divide the arrow by", FadeIn(f[0]))
        t.at("zero point six", FadeIn(f[1]))
        t.at("between b one and b three", FadeIn(arc3(v, [1, 0, 0], [0, 0, 1], 0.9, WHITE)))
        t.at("quite a fast turn", FadeIn(txt("a fast turn for a spacecraft", TX, GREY_B).move_to([RX, -1.6, 0])))

    def p_rate_6(self, t):
        a = VGroup(txt("gives the rate", 36), tex(OM, size=88, color=VEC)).arrange(DOWN, buff=0.5).move_to([-3.6, 0.8, 0])
        b = VGroup(txt("gives small angles", 36), tex(OM, DT, size=88)).arrange(DOWN, buff=0.5).move_to([3.6, 0.8, 0])
        b[1][0].set_color(VEC)
        self.level(a, b)
        self.show([FadeIn(txt("two kinds of gyros", TX, GREY_B).move_to([0, 2.4, 0]))], rt=0.7)
        t.at("The first kind", FadeIn(a))
        t.at("The second kind", FadeIn(b))
        t.at("a rate times a short time", FadeIn(txt("rate × short time = small angle", 36, GREEN).move_to([0, -1.7, 0])))

    def p_rate_7(self, t):
        a = VGroup(txt("kinematics", 44, VEC, weight="BOLD"), txt("how the attitude changes", TX), txt("when the rate is known", TX)).arrange(DOWN, buff=0.35).move_to([-3.6, 0.6, 0])
        b = VGroup(txt("dynamics", 44, GREY_B, weight="BOLD"), txt("why the rate changes:", TX), txt("torques and masses", TX), txt("Module 2", TX, GREY_B)).arrange(DOWN, buff=0.35).move_to([3.6, 0.4, 0])
        t.go("The question how a")
        self.show([FadeIn(a[1:])])
        t.at("is called kinematics", FadeIn(a[0], scale=1.2))
        t.at("As soon as torques", FadeIn(b[1:3]))
        t.at("we call it dynamics", FadeIn(b[0]), FadeIn(b[3]))
        t.at("we simply believe the gyros", Create(SurroundingRectangle(a, color=VEC, stroke_width=5, buff=0.3)))

    def p_rate_8(self, t):
        v, sc, ax, om = self.body_om()
        self.show([FadeIn(sc), FadeIn(ax), FadeIn(om)])
        r = column(txt("direction: the axis", 38), txt("length: the speed", 38), txt("three body numbers", 38, VEC), buff=0.55).move_to([RX, 0.2, 0])
        t.at("Its direction is", FadeIn(r[0]))
        t.at("its length is", FadeIn(r[1]))
        t.at("its three numbers along", FadeIn(r[2]))

    # ============================================================ 2 one very small turn
    def p_small_1(self, t):
        ax = plot((0, 6), (0, 2.4), 10.4, 3.4, [0, -0.1, 0])
        c = ax.plot(rate, x_range=[0, 6, .05], color=VEC, stroke_width=8)
        lab = VGroup(tex(r"\lVert" + OM + r"\rVert", size=52, color=VEC).next_to(ax.c2p(0, 2.4), UP, buff=0.1), tex("t", size=52).next_to(ax.c2p(6, 0), RIGHT, buff=0.15))
        self.show([FadeIn(ax), FadeIn(lab)])
        t.at("A whole minute of motion", Create(c), rt=2.0)
        cuts = VGroup(*[Line(ax.c2p(x, 0), ax.c2p(x, rate(x)), color=GREY_B, stroke_width=4) for x in np.arange(0.25, 6.01, 0.25)])
        t.at("We cut the time", LaggedStart(*[Create(m) for m in cuts], lag_ratio=0.05), rt=1.6)
        one = Polygon(ax.c2p(2.5, 0), ax.c2p(2.5, rate(2.5)), ax.c2p(2.75, rate(2.75)), ax.c2p(2.75, 0), color=GREEN, fill_color=GREEN, fill_opacity=0.9, stroke_width=4)
        t.at("just one of them", FadeIn(one))

    def p_small_2(self, t):
        v, sc, ax, om = self.body_om()
        X = RX
        self.show([FadeIn(sc), FadeIn(ax), FadeIn(om), FadeIn(tex(DT + r"= 0.1\ \mathrm{s}", size=60).move_to([X, 2.1, 0]))])
        t.at("one tiny turn", FadeIn(turn_arrow(v, W, radius=0.32, height=0.95)))
        t.at("The axis is the axis", FadeIn(tex(r"\text{axis: along } " + OM, size=56).move_to([X, 1.0, 0])))
        t.at("the speed times the time", FadeIn(tex(r"\text{angle: } \lVert" + OM + r"\rVert\," + DT, size=56).move_to([X, 0.0, 0])))
        t.at("times zero point one", FadeIn(tex(r"0.5 \times 0.1 = 0.05\ \mathrm{rad}", size=56, color=VEC).move_to([X, -1.0, 0])))
        t.at("about three degrees", FadeIn(tex(r"\approx 3^\circ", size=60, color=VEC).move_to([X, -2.0, 0])))

    def _tiny(self, y, size=76):
        f = tex(r"A(t + " + DT + ")", "=", r"A_{\text{tiny}}", "A(t)", size=size).move_to([0, y, 0])
        f[2].set_color(GREEN), f[3].set_color(VEC)
        return f

    def p_small_3(self, t):
        old = tex("A(t)", size=80, color=VEC).move_to([0.9, 0.9, 0])
        new = tex(r"A(t + " + DT + ")", size=74).move_to([-4.55, 0.9, 0])
        tiny = tex(r"A_{\text{tiny}}", size=80, color=GREEN).move_to([0.9, -1.4, 0])
        eq = tex("=", size=74).move_to([-2.25, 0.9, 0])
        self.show([FadeIn(old)], rt=0.8)
        t.at("the attitude after it", FadeIn(new), FadeIn(eq))
        t.at("so is the tiny turn", FadeIn(tiny))
        b = VGroup(*[DashedVMobject(RoundedRectangle(width=1.7, height=1.2, corner_radius=0.15, color=GREEN, stroke_width=5), num_dashes=26).move_to([x, 0.9, 0]) for x in (-0.95, 2.75)])
        t.at("On which side", FadeIn(b), *[FadeIn(tex("?", size=72, color=GREEN).move_to(m)) for m in b])

    def p_small_4(self, t):
        f = self._tiny(1.0, 84)
        self.show([FadeIn(f[3]), FadeIn(f[:2])], rt=0.5)
        t.do(FadeIn(f[2], shift=0.6 * DOWN), rt=0.8)
        t.at("the newest turn", FadeIn(txt("newest turn: left", 36, GREEN).move_to([-3.4, -0.7, 0])))
        t.at("already body numbers", FadeIn(txt("works on body numbers", 36, GREEN).move_to([3.4, -0.7, 0])))
        t.at("our rate is given in", FadeIn(txt("and the gyros give body numbers", 36).move_to([0, -1.8, 0])))

    def p_small_5(self, t):
        f = MathTex(r"A_{\text{tiny}}", "=", r"\cos\varphi\; I", r"\;-\;\sin\varphi\,[\mathbf e\times]", r"\;+\;(1-\cos\varphi)\,\mathbf e\,\mathbf e^T", font_size=58).move_to([0, 1.9, 0])
        for k, c in ((0, GREEN), (2, C1), (3, C2), (4, C3)):
            f[k].set_color(c)
        self.show([FadeIn(f)])
        g = [tex(s, size=54, color=c).move_to([x, 0.5, 0]) for s, c, x in ((r"\cos\varphi \approx 1", C1, -4.3), (r"\sin\varphi \approx \varphi", C2, 0), (r"1 - \cos\varphi \approx 0", C3, 4.2))]
        t.at("the cosine is almost one", FadeIn(g[0]), FadeIn(g[2]))
        t.at("the sine is almost", FadeIn(g[1]))
        r = tex(r"A_{\text{tiny}}", r"\approx", "I", "-", OMX, DT, size=88).move_to([0, -1.5, 0])
        r[0].set_color(GREEN), r[4].set_color(VEC)
        t.at("nearly the identity", FadeIn(r[:3]))
        t.at("Only a small piece", FadeIn(r[3:]))

    def p_small_6(self, t):
        f = tex(r"\frac{A(t + " + DT + r") - A(t)}{" + DT + "}", r"\approx", "-", OMX, r"\,A(t)", size=68).move_to([0, 1.4, 0])
        f[3].set_color(VEC)
        t.go("Take the new matrix")
        self.show([FadeIn(f[0])])
        t.at("The identity drops out", FadeIn(f[1:]))
        e = self.eq_A(-1.2, 100)
        t.at("The rate of change of A", FadeIn(e[:2]))
        t.at("is minus the cross product", FadeIn(e[2:]))

    def p_small_7(self, t):
        k = ValueTracker(0)
        c = np.array([-3.3, 0, 0])
        win = RoundedRectangle(width=5.4, height=2.8, corner_radius=0.3, color=GREY_B, stroke_width=9).move_to(c + 0.3 * UP)

        def station():
            g = VGroup()
            for j in range(-1, 4):
                x = c[0] + 1.7 * j - k.get_value()
                if abs(x - c[0]) < 2.2:
                    g.add(Line([x, -0.9, 0], [x, 1.0, 0], color=C2, stroke_width=10), Line([x - .4, 1.0, 0], [x + .4, 1.0, 0], color=C2, stroke_width=10))
            return g
        st = always_redraw(station)
        self.show([FadeIn(win), FadeIn(st), FadeIn(txt("from the train", TX, GREY_B).move_to([c[0], 2.3, 0]))])
        self.add(st)
        a1 = arrow2(c + [-1.0, -1.8, 0], c + [1.0, -1.8, 0], WHITE)
        a2 = arrow2(c + [1.0, -2.5, 0], c + [-1.0, -2.5, 0], C2)
        t.at("the train starts to move", GrowArrow(a1), k.animate(rate_func=linear).set_value(0.5), rt=1.6)
        t.at("the station seems to move", GrowArrow(a2), k.animate(rate_func=linear).set_value(1.6), rt=2.0)
        o = np.array([3.4, 0.3, 0])
        cam = RoundedRectangle(width=5.0, height=2.8, corner_radius=0.3, color=VEC, stroke_width=6).move_to(o)
        rng = np.random.default_rng(4)
        P = np.stack([rng.uniform(-4.4, 4.4, 40), rng.uniform(-1.2, 1.2, 40)], 1)
        s = ValueTracker(0)
        stars = always_redraw(lambda: VGroup(*[Dot(o + [x - s.get_value(), y, 0], radius=0.05, color=WHITE) for x, y in P if abs(x - s.get_value()) < 2.35]))
        t.at("When the spacecraft turns", FadeIn(cam), FadeIn(stars), FadeIn(txt("in the camera", TX, GREY_B).move_to([o[0], 2.3, 0])))
        self.add(stars)
        t.at("all the stars drift", s.animate(rate_func=linear).set_value(1.8), GrowArrow(arrow2(o + [1.0, -2.0, 0], o + [-1.0, -2.0, 0], VEC)), rt=2.6)
        t.at("so it gets the minus", FadeIn(tex("-", OMX, size=64, color=VEC).move_to(o + [0, -2.85, 0])))
        self.stop(st, stars)

    def p_small_8(self, t):
        f = self._tiny(1.2, 80)
        self.show([FadeIn(f)])
        t.at("so it goes on the left", Create(SurroundingRectangle(f[2], color=GREEN, stroke_width=5)))
        t.at("the equation of motion", FadeIn(self.eq_A(-1.1, 100)))

    # ============================================================ 3 the quaternion equation
    def p_quat_1(self, t):
        a = VGroup(txt("matrix", 40, GREY_B, weight="BOLD"), txt("9 numbers", 36), txt("6 conditions", 36)).arrange(DOWN, buff=0.45).move_to([-3.6, 0.5, 0])
        b = VGroup(txt("quaternion", 40, VEC, weight="BOLD"), txt("4 numbers", 36), txt("1 condition", 36)).arrange(DOWN, buff=0.45).move_to([3.6, 0.5, 0])
        self.level(a, b)
        self.show([FadeIn(a[0])], rt=0.8)
        t.at("nine numbers", FadeIn(a[1]))
        t.at("six conditions", FadeIn(a[2]))
        t.at("four numbers do", FadeIn(b))
        t.at("repeat the same steps", FadeIn(txt("the same steps again", 36, GREEN).move_to([0, -1.9, 0])))

    def _dq(self, size=76, at=(3.2, 0.4, 0)):
        top, bot = tex(r"\tfrac12", OM, DT, size=size), tex("1", size=size, color=CS)
        top[1].set_color(VEC)
        body = VGroup(top, bot).arrange(DOWN, buff=0.4)
        w, h, c = body.width / 2 + 0.25, body.height / 2 + 0.22, body.get_center()
        br = VGroup(*[VMobject(color=WHITE, stroke_width=5).set_points_as_corners(
            [c + [s * (w - .2), h, 0], c + [s * w, h, 0], c + [s * w, -h, 0], c + [s * (w - .2), -h, 0]]) for s in (-1, 1)])
        lhs = tex(r"q_{\text{tiny}} \approx", size=size).next_to(br, LEFT, buff=0.2)
        lhs.set_color(GREEN)
        return VGroup(lhs, br, top, bot).move_to(at)

    def p_quat_2(self, t):
        f = self.q_def(66, (-3.9, 0.5, 0))
        self.show([FadeIn(f)])
        g = self._dq(66, (2.9, 0.5, 0))
        t.at("the sine is the angle", FadeIn(tex(r"\sin\tfrac{\varphi}{2} \approx \tfrac{\varphi}{2}", size=54, color=GREY_B).move_to([-3.9, -1.6, 0])))
        t.at("So the vector part", FadeIn(g[0]), FadeIn(g[1]))
        t.at("one half, times omega", FadeIn(g[2]))
        t.at("for a tiny angle that is one", FadeIn(g[3], scale=1.4))

    def p_quat_3(self, t):
        a = VGroup(txt("short form", 36, GREEN), qcol([f"{x:.4f}" for x in SHORT], size=56)).arrange(DOWN, buff=0.4).move_to([-3.4, 0.3, 0])
        b = VGroup(txt("exact", 36), qcol([f"{x:.4f}" for x in EXACT], size=56)).arrange(DOWN, buff=0.4).move_to([3.4, 0.3, 0])
        self.show([FadeIn(a[0]), FadeIn(a[1].br)], rt=0.8)
        t.at("zero point zero one five", FadeIn(a[1]))
        t.at("The exact quaternion", FadeIn(b[0]), FadeIn(b[1].br), *[FadeIn(b[1].e[i][0]) for i in range(3)])
        t.at("nine nine nine seven", FadeIn(b[1].e[3][0]))
        t.at("already very good", FadeIn(txt("for a turn of 3°: very good", 36, VEC).move_to([0, -2.6, 0])))

    def p_quat_4(self, t):
        f = tex(r"q(t + " + DT + ")", r"\approx", r"q_{\text{tiny}}", r"\otimes", "q(t)", size=76).move_to([0, 1.6, 0])
        f[2].set_color(GREEN), f[3].set_color(GREEN), f[4].set_color(VEC)
        self.show([FadeIn(f)])
        g = tex("=", "q(t)", "+", r"\tfrac12\," + OM + r"\otimes q(t)\;" + DT, size=76).move_to([0, -0.5, 0])
        g[1].set_color(VEC), g[3].set_color(C2)
        t.at("has two parts", Indicate(f[2], color=WHITE))
        t.at("returns the old quaternion", FadeIn(g[:2]), FadeIn(txt("from the 1", TX, CS).move_to([g[1].get_x(), -1.6, 0])))
        t.at("adds a little bit", FadeIn(g[2:]), FadeIn(txt("from the small vector part", TX, C2).move_to([g[3].get_x() + 0.6, -1.6, 0])))

    def p_quat_5(self, t):
        f = self.eq_q(1.3, 120)
        t.go("and there it is")
        self.show([FadeIn(f[:2])], rt=0.7)
        t.at("is one half", FadeIn(f[2:]))
        o = VGroup(tex(OM + r"\;\to", size=60, color=VEC), qcol([r"\omega_1", r"\omega_2", r"\omega_3", "0"], size=52)).arrange(RIGHT, buff=0.25).move_to([-3.4, -1.4, 0])
        t.at("written here as a quaternion", FadeIn(o))
        t.at("the product of our book", Indicate(f[4], color=GREEN, scale_factor=1.5), FadeIn(txt("⊗ : the product of lesson 3", 34, GREEN).move_to([3.0, -1.4, 0])))

    def _duo(self, at=(1.7, -0.4, 0), R=1.9, arrow=False, a0=0):
        self.a = a = ValueTracker(a0)
        v, N, B, sc = self.spin_pic(a, (-4.2, -0.3), 1.35)
        o, R, base = self.circle_q(at, R)
        P = always_redraw(lambda: self.point(o, R, a.get_value() / 2, arms=False))
        dg = self.live_deg(a, (-4.4, -2.75, 0))

        def tan():
            h = a.get_value() / 2 * D
            p = flat(o, R, h)
            return arrow2(p, p + 1.25 * np.array([-np.sin(h), np.cos(h), 0]), GREEN, 9, 0.3)
        T = always_redraw(tan) if arrow else VGroup()
        self.du = [N, sc, B, base, P, dg, T]
        self.oc = (o, R)
        return self.du

    def _keep_duo(self, rt=0.4):
        self.show([], keep=self.du, rt=rt)
        for m in self.du:
            if m is not self.du[3] and m is not self.du[0]:
                self.add(m)

    def p_quat_6(self, t):
        self.show([FadeIn(m) for m in self._duo()])
        self.add(*self.du)
        t.at("one degree per second", self.a.animate(rate_func=linear).set_value(120), FadeIn(txt("the turn", TX).move_to([-4.4, 2.4, 0])), rt=3.0)
        t.at("half a degree per second", self.a.animate(rate_func=linear).set_value(200), FadeIn(txt("half as fast", TX, C2).move_to([5.2, 1.7, 0])), rt=2.2)
        t.at("moved half as fast", self.a.animate(rate_func=linear).set_value(300), FadeIn(tex(r"\tfrac12", size=72, color=C2).move_to([5.2, 0.7, 0])), rt=2.6)
        self.stop(*self.du)

    def p_quat_7(self, t):
        a = VGroup(txt("angles (lesson 2)", TX, GREY_B), tex(r"\frac{\cdots}{\cos\theta}", size=100, color=RED)).arrange(DOWN, buff=0.5).move_to([-3.6, 0.8, 0])
        f = self.eq_q(0, 84)
        b = VGroup(txt("quaternion", TX, GREY_B), f).arrange(DOWN, buff=0.7).move_to([3.3, 1.0, 0])
        self.show([FadeIn(a[0])], rt=0.7)
        t.at("the cosine of the pitch", FadeIn(a[1]))
        t.at("near ninety degrees", FadeIn(txt("infinite at 90° pitch", TX, RED).move_to([-3.6, -1.2, 0])))
        t.at("nothing is below a line", FadeIn(b))
        t.at("no sine and no cosine", FadeIn(txt("only products", TX).move_to([3.3, -0.5, 0])))
        t.at("this equation behaves well", FadeIn(txt("good for every attitude", TX, GREEN).move_to([3.3, -1.2, 0])))

    def p_quat_8(self, t):
        G = Grid([["?"] * 3] * 4, size=56, dx=1.0, dy=0.75, color=VEC)
        g = VGroup(tex(r"\dot q = \tfrac12", size=68), G, tex(OM, size=68, color=VEC)).arrange(RIGHT, buff=0.3).move_to([-2.6, 0.5, 0])
        self.show([FadeIn(g[0])], rt=0.7)
        t.at("a table with four rows", FadeIn(G))
        t.at("multiply that table by", FadeIn(g[2]))
        t.at("write down this table", *[Indicate(G.e[i][j], color=GREEN, scale_factor=1.3) for i in range(4) for j in range(3)])
        d = VGroup(txt("derivation D6", 38, weight="BOLD"), tex(r"\dot q_4 = \;?", size=76, color=CS)).arrange(DOWN, buff=0.45).move_to([4.2, 0.5, 0])
        t.at("in derivation D six", FadeIn(d))

    def p_quat_9(self, t):
        self.show([FadeIn(self.eq_q(0.8, 130))])
        t.at("it needs no sine", FadeIn(txt("no sine, no cosine", 36).move_to([-3.2, -1.4, 0])))
        t.at("works for every attitude", FadeIn(txt("every attitude", 36, GREEN).move_to([3.4, -1.4, 0])))

    # ============================================================ 4 a picture of the motion
    def p_circle_1(self, t):
        self.show([FadeIn(m) for m in self._duo(arrow=False)[:3]])
        self.add(*self.du[:3])
        t.at("half a radian per second", FadeIn(tex(r"0.5\ \mathrm{rad/s}", size=52, color=VEC).move_to([-4.4, 2.3, 0])), self.a.animate(rate_func=linear).set_value(2.5 * np.degrees(WN)), rt=2.5)
        t.at("you see our circle again", FadeIn(self.du[3]), FadeIn(self.du[4]))
        self.add(self.du[4])
        t.at("goes to the right", Indicate(self.du[3][3], color=CS, scale_factor=1.5))
        t.at("goes upwards", Indicate(self.du[3][4], color=VEC, scale_factor=1.5))
        self.stop(*self.du)

    def p_circle_2(self, t):
        a0 = self.a.get_value()
        old = self.du
        new = self._duo(arrow=True, a0=a0)
        self.remove(*old)
        self.add(*new[:5])
        self.show([], keep=new[:5], rt=0.3)
        self.add(*new[:3], new[4])
        t.do(self.a.animate(rate_func=linear).set_value(a0 + 2 * np.degrees(WN)), rt=2.0)
        t.at("The small green arrow", FadeIn(new[6]), FadeIn(tex(r"\dot q", size=60, color=GREEN).move_to([5.2, 1.9, 0])))
        self.add(new[6])
        t.at("a car on a round track", self.a.animate(rate_func=linear).set_value(330), rt=6.0)
        self.stop(*self.du)

    def p_circle_3(self, t):
        self.show([], keep=self.du, rt=0.3)
        o, R = self.oc
        p = flat(o, R, self.a.get_value() / 2 * D)
        r = Line(o, p, color=VEC, stroke_width=10)
        t.at("the length of the quaternion", Create(r), FadeIn(txt("the length of q?", 36, VEC).move_to([4.6, -2.75, 0])))
        t.at("the distance of the point", Indicate(r, color=WHITE))
        self.rl = r

    def p_circle_4(self, t):
        self.show([], keep=[*self.du, self.rl], rt=0.3)
        o, R = self.oc
        h = self.a.get_value() / 2 * D
        p, u, w = flat(o, R, h), np.array([np.cos(h), np.sin(h), 0]), np.array([-np.sin(h), np.cos(h), 0])
        sq = VMobject(color=WHITE, stroke_width=5).set_points_as_corners([p - .3 * u, p - .3 * u + .3 * w, p + .3 * w])
        t.at("The arrow is perpendicular", Create(sq))
        f = tex(r"q \cdot \dot q = 0", size=54).move_to([5.45, 1.4, 0])
        t.at("the distance stays exactly one", FadeIn(tex(r"\lVert q\rVert = 1", size=54, color=VEC).move_to([5.45, 2.3, 0])))
        t.at("the dot product of q", FadeIn(f))
        t.at("That holds for every motion", FadeIn(txt("always true", TX, GREEN).move_to([5.4, -2.6, 0])))

    def p_circle_5(self, t):
        o, R, base = self.circle_q((-3.4, -0.2, 0), 2.1)
        good = Dot(flat(o, R, 50 * D), radius=0.14, color=GREEN)
        self.show([FadeIn(base), FadeIn(good)])
        t.at("you will always have a proper", FadeIn(txt("start on it: stay on it", 36, GREEN).move_to([RX, 1.2, 0])))
        t.at("a free test", FadeIn(txt("a free test for software", 36, VEC).move_to([RX, 0.0, 0])))
        bad = Dot(flat(o, R * 1.22, 115 * D), radius=0.14, color=RED)
        t.at("your numbers leave the circle", FadeIn(bad, scale=2))
        t.at("the way you compute it", FadeIn(txt("off the circle: numerical error", 32, RED).move_to([RX, -1.2, 0])))

    def p_circle_6(self, t):
        a = tex(r"\lVert q\rVert = 1", size=110, color=VEC).move_to([0, 1.0, 0])
        self.show([FadeIn(a)])
        t.at("If the length changes", FadeIn(txt("a changing length = an error of the calculation", 36, RED).move_to([0, -1.2, 0])))

    # ============================================================ 5 constant rate
    def _steps_plot(self, kind):
        ax = plot((0, 6), (0, 2.4), 6.0, 3.2, [-3.2, 0.1, 0])
        lab = VGroup(tex(OM, size=52, color=VEC).next_to(ax.c2p(0, 2.4), UP, buff=0.1), tex("t", size=52).next_to(ax.c2p(6, 0), DOWN, buff=0.15))
        return ax, lab

    def p_exact_1(self, t):
        ax, lab = self._steps_plot(0)
        self.show([FadeIn(ax), FadeIn(lab)])
        l = Line(ax.c2p(0, 1.5), ax.c2p(6, 1.5), color=VEC, stroke_width=9)
        t.at("without any error", FadeIn(txt("no error at all", 40, GREEN).move_to([RX, 1.2, 0])))
        t.at("the rate stays constant", Create(l), rt=1.4)
        t.at("in size and in direction", FadeIn(column(txt("same size,", 36), txt("same direction", 36), buff=0.2).move_to([RX, -0.4, 0])))

    def p_exact_2(self, t):
        X = -3.6
        a = tex(r"\mathbf e = \frac{" + OM + r"}{\lVert" + OM + r"\rVert}", size=64, color=VEC).move_to([X, 1.6, 0])
        b = tex(r"\varphi = \lVert" + OM + r"\rVert\," + DT, size=64).move_to([X, -0.1, 0])
        t.go("The axis is omega")
        self.show([FadeIn(a)])
        t.at("The angle is the length", FadeIn(b))
        f = self.q_def(66, (3.4, 0.9, 0))
        f[0].become(tex(r"q_{\text{step}} =", size=66).move_to(f[0], aligned_edge=RIGHT))
        t.at("Take half of that angle", FadeIn(f))
        g = tex(r"q_{\text{new}}", "=", r"q_{\text{step}}", r"\otimes", r"q_{\text{old}}", size=76).move_to([0, -2.1, 0])
        g[2].set_color(GREEN), g[3].set_color(GREEN), g[4].set_color(VEC)
        t.at("Then multiply", FadeIn(g))

    def p_exact_3(self, t):
        a = tex(r"\varphi = 0.5 \times 0.1 = 0.05\ \mathrm{rad}", size=60).move_to([0, 2.1, 0])
        t.go("a tenth of a second")
        self.show([FadeIn(a)])
        q = qcol([f"{x:.4f}" for x in EXACT], size=60, name=r"q_{\text{step}}").move_to([-3.2, -0.5, 0])
        t.at("The quaternion of the step", FadeIn(q))
        g = tex(r"q_{\text{step}}", r"\otimes", r"q_{\text{old}}", "=", r"q_{\text{new}}", size=68).move_to([3.3, -0.4, 0])
        g[0].set_color(GREEN), g[1].set_color(GREEN), g[2].set_color(VEC)
        t.at("You multiply it with", FadeIn(g))

    def p_exact_4(self, t):
        a = ValueTracker(0)
        v = View(35, 22).at((-3.7, -0.4), 1.8)
        sc = spacecraft(v, lambda: A_ax(EW, a.get_value()), 1.0)
        om = Vec3(v, lambda: 1.45 * EW, VEC, OM, sw=11, tip=0.32, live=False)
        self.show([FadeIn(sc), FadeIn(om)])
        self.add(sc)
        X = RX
        t.at("the whole minute", FadeIn(tex(DT + r"= 60\ \mathrm{s}", size=64).move_to([X, 1.8, 0])))
        t.at("Sixty seconds, with", a.animate(rate_func=linear).set_value(30), FadeIn(tex(r"0.5 \times 60 = 30\ \mathrm{rad}", size=64, color=VEC).move_to([X, 0.7, 0])), rt=5.0)
        t.at("almost five full turns", FadeIn(txt(f"{30 / TAU:.1f} turns", 40).move_to([X, -0.5, 0])))
        t.at("One product of two", FadeIn(txt("one step, no error", 40, GREEN).move_to([X, -1.7, 0])))
        self.stop(sc)

    def p_exact_5(self, t):
        g = tex(r"\lVert q_{\text{step}}\rVert = 1", size=68, color=GREEN).move_to([-3.6, 1.2, 0])
        h = tex(r"\lVert q_{\text{old}}\rVert = 1", size=68, color=VEC).move_to([3.6, 1.2, 0])
        self.show([FadeIn(g)])
        t.at("The old attitude has", FadeIn(h))
        t.at("the product of two such", FadeIn(tex(r"\lVert q_{\text{step}} \otimes q_{\text{old}}\rVert = 1", size=80).move_to([0, -0.6, 0])))
        t.at("stays on the circle", FadeIn(txt("stays on the circle by itself", 38, GREEN).move_to([0, -2.1, 0])))

    def p_exact_6(self, t):
        a = tex(r"\mathbf e = \frac{" + OM + r"}{\lVert" + OM + r"\rVert}", size=84, color=VEC).move_to([-3.4, 0.5, 0])
        b = tex(r"\varphi = \lVert" + OM + r"\rVert\," + DT, size=84).move_to([3.4, 0.5, 0])
        self.show([FadeIn(a), FadeIn(b)])
        t.at("Can you find it", FadeIn(txt("when does this break?", 44, RED, weight="BOLD").move_to([0, -1.8, 0])))

    def p_exact_7(self, t):
        a = tex(r"\mathbf e = \frac{\mathbf 0}{0}", size=88, color=RED).move_to([-3.6, 0.75, 0])
        self.show([FadeIn(tex(OM + r"= \mathbf 0", size=72, color=VEC).move_to([-3.6, 2.5, 0]))])
        t.at("divide zero by zero", FadeIn(a))
        t.at("not a number", FadeIn(txt("NaN, everywhere", 38, RED).move_to([-3.6, -0.9, 0])))
        q = VGroup(txt("no turn: the identity", 36, GREEN), qcol([0, 0, 0, 1], size=60, d=0)).arrange(DOWN, buff=0.4).move_to([3.5, 0.5, 0])
        t.at("No turn, so the step", FadeIn(q))
        t.at("the grader will ask", FadeIn(txt("the grader tests this", TX, GREY_B).move_to([3.5, -2.2, 0])))

    def p_exact_8(self, t):
        ax = plot((0, 6), (0, 2.4), 8.4, 3.4, [-1.7, 0.1, 0])
        c = ax.plot(rate, x_range=[0, 6, .05], color=GREY_B, stroke_width=5)
        h = 0.5
        st = VGroup(*[Line(ax.c2p(x, rate(x + h / 2)), ax.c2p(x + h, rate(x + h / 2)), color=VEC, stroke_width=9) for x in np.arange(0, 6, h)])
        self.show([FadeIn(ax), Create(c), FadeIn(tex(OM, size=52, color=VEC).next_to(ax.c2p(0, 2.4), UP, buff=0.1))])
        t.at("treat it as constant", LaggedStart(*[Create(m) for m in st], lag_ratio=0.12), rt=1.8)
        t.at("this exact step is all", FadeIn(column(txt("one exact", 34, GREEN), txt("step each", 34, GREEN), buff=0.15).move_to([4.8, 0.9, 0])))
        t.at("only about ten lines", FadeIn(column(txt("about 10 lines", 34), txt("of code", 34), buff=0.15).move_to([4.8, -0.7, 0])))

    def p_exact_9(self, t):
        g = tex(r"q_{\text{new}}", "=", r"q_{\text{step}}", r"\otimes", r"q_{\text{old}}", size=100).move_to([0, 0.9, 0])
        g[2].set_color(GREEN), g[3].set_color(GREEN), g[4].set_color(VEC)
        self.show([FadeIn(g)])
        t.at("multiply it from the left", Indicate(g[2], color=GREEN))
        t.at("the case where nothing turns", FadeIn(tex(OM + r"= \mathbf 0 \;\to\; q_{\text{step}} = (0,\,0,\,0,\,1)", size=60, color=VEC).move_to([0, -1.4, 0])))

    # ============================================================ 6 changing rate
    def p_vary_1(self, t):
        ax = plot((0, 6), (0, 2.4), 8.4, 3.4, [-1.7, 0.1, 0])
        c = ax.plot(rate, x_range=[0, 6, .05], color=VEC, stroke_width=8)
        self.show([FadeIn(ax), Create(c), FadeIn(tex(OM, size=52, color=VEC).next_to(ax.c2p(0, 2.4), UP, buff=0.1))])
        b = VGroup(*[Line(ax.c2p(x, 0), ax.c2p(x, 2.3), color=GREY_B, stroke_width=4) for x in (0, 3, 6)])
        t.at("you often want longer steps", FadeIn(b), FadeIn(txt("long steps", 36).move_to([4.9, 1.3, 0])))
        l = Line(ax.c2p(0, rate(0)), ax.c2p(3, rate(0)), color=RED, stroke_width=8)
        t.at("only an approximation", Create(l), FadeIn(txt("not exact", 36, RED).move_to([4.9, 0.2, 0])))

    def p_vary_2(self, t):
        ax = plot((0, 1), (0, 1.3), 5.4, 3.4, [-3.4, 0.0, 0])
        f = lambda x: 1.15 * (1 - np.exp(-5 * x)) + 0.04  # noqa: E731
        c = ax.plot(f, x_range=[0, 1, .01], color=VEC, stroke_width=8)
        lab = VGroup(txt("speed", TX, VEC).next_to(ax.c2p(0, 1.3), UP, buff=0.12).shift(0.25 * RIGHT), txt("1 hour", TX).next_to(ax.c2p(1, 0), DOWN, buff=0.15))
        self.show([FadeIn(ax), FadeIn(lab)])
        d = Dot(ax.c2p(0, f(0)), radius=0.13, color=RED)
        l = Line(ax.c2p(0, f(0)), ax.c2p(1, f(0)), color=RED, stroke_width=8)
        t.at("to look once", FadeIn(d, scale=2), FadeIn(txt("one look, at the start", 36).move_to([RX, 1.4, 0])))
        t.at("you keep that speed", Create(l))
        t.at("the Euler method", FadeIn(txt("Euler method", 44, RED, weight="BOLD").move_to([RX, 0.2, 0])))
        t.at("just leaving a car park", Create(c), FadeIn(txt("the car really does this", TX, VEC).move_to([RX, -1.0, 0])), rt=1.6)

    def _exp(self):
        ax = Axes(x_range=[0, 1.0, 0.5], y_range=[1, 3, 1], x_length=5.6, y_length=4.4, tips=False, axis_config={"color": GREY_B, "stroke_width": 4}).move_to([-3.1, -0.1, 0])
        lab = VGroup(*[tex(s, size=MS).next_to(ax.c2p(x, 1), DOWN, buff=0.18) for s, x in (("0", 0), (r"\tfrac12", .5), ("1", 1))],
                     *[tex(str(y), size=MS).next_to(ax.c2p(0, y), LEFT, buff=0.18) for y in (1, 2, 3)])
        return ax, lab, ax.plot(np.exp, x_range=[0, 1, .01], color=VEC, stroke_width=8)

    def p_vary_3(self, t):
        ax, lab, c = self._exp()
        self.show([FadeIn(ax), FadeIn(lab)])
        t.at("as fast as it is large", FadeIn(tex(r"\dot x = x", size=76).move_to([RX, 1.8, 0])))
        t.at("It starts at one", FadeIn(Dot(ax.c2p(0, 1), radius=0.13, color=WHITE), scale=2))
        l = Line(ax.c2p(0, 1), ax.c2p(1, 2), color=RED, stroke_width=8)
        t.at("you end up at two", Create(l), FadeIn(VGroup(txt("one look:", 36), tex("2", size=68, color=RED)).arrange(RIGHT, buff=0.3).move_to([RX, 0.3, 0])))
        t.at("But the true answer", Create(c), FadeIn(VGroup(txt("true:", 36), tex("2.72", size=68, color=VEC)).arrange(RIGHT, buff=0.3).move_to([RX, -1.0, 0])), rt=1.4)
        self.ex = (ax, lab, c)

    def p_vary_4(self, t):
        n = VGroup(txt("Runge", 48, weight="BOLD"), txt("Kutta", 48, weight="BOLD")).arrange(RIGHT, buff=1.0, aligned_edge=UP).move_to([0, 2.0, 0])
        l = Line([-5, -0.6, 0], [5, -0.6, 0], color=GREY_B, stroke_width=6)
        e = VGroup(*[Line([x, -0.9, 0], [x, -0.3, 0], color=GREY_B, stroke_width=6) for x in (-5, 0, 5)])
        self.show([FadeIn(l), FadeIn(e), FadeIn(txt("one step", TX, GREY_B).move_to([0, 0.5, 0]))])
        t.at("Carl Runge", FadeIn(n), FadeIn(txt("around 1900", TX, GREY_B).move_to([0, 1.3, 0])))
        d = VGroup(*[Dot([x, -0.6, 0], radius=0.2, color=VEC) for x in (-5, -0.3, 0.3, 5)])
        k = VGroup(*[txt(s, 34, VEC).move_to([x, -1.6, 0]) for s, x in (("1", -5), ("2", -0.4), ("3", 0.4), ("4", 5))])
        t.at("Once at the start", FadeIn(d[0], scale=2), FadeIn(k[0]), rt=0.6)
        t.at("twice in the middle", FadeIn(d[1:3], scale=2), FadeIn(k[1:3]), rt=0.6)
        t.at("once at the end", FadeIn(d[3], scale=2), FadeIn(k[3]), rt=0.6)

    def p_vary_5(self, t):
        ax, lab, _ = self._exp()
        P = lambda x, y: ax.c2p(x, y)  # noqa: E731
        self.show([FadeIn(ax), FadeIn(lab), FadeIn(Dot(P(0, 1), radius=0.13, color=WHITE))])
        X = RX + 0.1
        r = column(txt("1   look at the start", TX), txt("2   trial step to the middle", TX, C1), txt("3   again, with speed 2", TX, C2), txt("4   to the end, with speed 3", TX, C3),
                   txt("average (middle × 2)", TX, VEC), buff=0.45).move_to([X, 0.1, 0])

        def go(x, k, c):
            return VGroup(Line(P(0, 1), P(x, 1 + k * x), color=c, stroke_width=7), Dot(P(x, 1 + k * x), radius=0.13, color=c))
        t.at("With the first speed", FadeIn(r[0]))
        t.at("a trial step to the middle", Create(go(.5, K1, C1)), FadeIn(r[1]))
        t.at("With this second speed", Create(go(.5, K2, C2)), FadeIn(r[2]))
        t.at("With the third speed", Create(go(1, K3, C3)), FadeIn(r[3]))
        t.at("Then we take an average", FadeIn(r[4]), Create(go(1, AVG, VEC)))

    def p_vary_6(self, t):
        f = MathTex(r"\frac{1 + 2 \times 1.5 + 2 \times 1.75 + 2.75}{6}", "=", "1.71", font_size=64).move_to([0, 0.6, 0])
        f[2].set_color(VEC)
        k = VGroup(*[tex(s, size=64, color=c) for s, c in (("1", WHITE), ("1.5", C1), ("1.75", C2), ("2.75", C3))]).arrange(RIGHT, buff=1.2).move_to([0, 2.2, 0])
        self.show([FadeIn(k[0])], rt=0.5)
        t.at("one point five", FadeIn(k[1]), rt=0.5)
        t.at("one point seven five", FadeIn(k[2]), rt=0.5)
        t.at("two point seven five", FadeIn(k[3]), rt=0.5)
        t.at("The average", FadeIn(f))
        r = VGroup(tex("1 + 1.71 = 2.71", size=68, color=VEC), tex(r"\text{true: } 2.72", size=68, color=GREEN)).arrange(RIGHT, buff=1.4).move_to([0, -1.4, 0])
        t.at("so we end at", FadeIn(r[0]))
        t.at("The true answer was", FadeIn(r[1]))

    def p_vary_7(self, t):
        a = Square(3.2, color=RED, fill_color=RED, fill_opacity=0.35, stroke_width=5).move_to([-3.6, 0.1, 0])
        b = Square(0.8, color=RED, fill_color=RED, fill_opacity=0.35, stroke_width=5).move_to([-0.4, -1.1, 0])
        self.show([FadeIn(txt("Runge-Kutta, 4th order", 38, VEC, weight="BOLD").move_to([2.8, 2.2, 0]))])
        t.at("The order tells you", FadeIn(a), FadeIn(txt("error", TX).move_to([-3.6, 2.05, 0])))
        t.at("with half the step", FadeIn(txt("half the step", TX).move_to([-0.4, -0.35, 0])))
        t.at("sixteen times smaller", TransformFromCopy(a, b), FadeIn(txt("error ÷ 16", 44, GREEN).move_to([3.6, 0.7, 0])))
        t.at("twice the work", FadeIn(txt("work × 2", 44).move_to([3.6, -0.5, 0])))

    def p_vary_8(self, t):
        self.show([FadeIn(self.eq_q(1.8, 88))])
        f = VGroup(*[tex(OM + s, size=60, color=VEC) for s in ("(t)", r"(t + \tfrac h2)", "(t + h)")]).arrange(RIGHT, buff=1.1).move_to([0, 0.0, 0])
        n = VGroup(*[txt(s, TX, GREY_B).move_to([m.get_x(), -0.9, 0]) for s, m in zip(("start", "middle, twice", "end"), f)])
        t.at("the rate at that moment", FadeIn(txt("use the rate of that moment", TX).move_to([0, 0.95, 0])), rt=0.6)
        t.at("at the start, in the middle", *[FadeIn(m) for m in (*f, *n)])
        bad = tex(OM + "(t)," + OM + "(t)," + OM + "(t)," + OM + "(t)", size=56, color=RED).move_to([0, -2.1, 0])
        t.at("the rate from the start", FadeIn(bad))
        t.at("most of the accuracy", Create(strike(bad)))

    def p_vary_9(self, t):
        ax = plot((0, 4), (0, 4), 5.4, 4.0, [-3.2, 0.0, 0], sx=1, sy=1)
        lab = VGroup(txt("error", TX).rotate(PI / 2).next_to(ax, LEFT, buff=0.2), txt("step", TX).next_to(ax, DOWN, buff=0.2))
        self.show([FadeIn(ax), FadeIn(lab)])
        r = column(txt("halve the step a few times", 34), txt("axes in powers of ten", 34), txt("predict the slopes first!", 36, VEC), buff=0.6).move_to([RX, 0.4, 0])
        t.at("You cut the step in half", FadeIn(r[0]))
        t.at("in powers of ten", FadeIn(r[1]))
        t.at("which slope you expect", FadeIn(r[2]), FadeIn(tex("?", size=150, color=VEC).move_to([-3.2, 0.1, 0])))

    def p_vary_10(self, t):
        l = Line([-5, 0.8, 0], [5, 0.8, 0], color=GREY_B, stroke_width=6)
        d = VGroup(*[Dot([x, 0.8, 0], radius=0.2, color=VEC) for x in (-5, -0.3, 0.3, 5)])
        self.show([FadeIn(l), FadeIn(d[0])])
        t.at("Runge Kutta looks four times", FadeIn(d[1:]))
        t.at("with half the step", FadeIn(txt("half the step: error ÷ 16", 42, GREEN).move_to([0, -1.2, 0])))

    # ============================================================ 7 staying on the circle
    def p_norm_1(self, t):
        o, R, base = self.circle_q((-3.4, -0.2, 0), 2.1)
        a = [Dot(flat(o, R * (1 + 0.012 * k), (10 + 26 * k) * D), radius=0.12, color=RED if k > 2 else VEC) for k in range(13)]
        self.show([FadeIn(base)])
        t.at("Our exact step stays", FadeIn(txt("exact step: on the circle", 36, GREEN).move_to([RX, 1.4, 0])))
        t.at("But Runge Kutta", FadeIn(txt("Runge-Kutta: ?", 36, VEC).move_to([RX, 0.2, 0])))
        t.at("after many steps", LaggedStart(*[FadeIn(m) for m in a], lag_ratio=0.3), rt=2.2)
        t.do(FadeIn(txt("(drift exaggerated)", TS, GREY_B).move_to([RX, -2.6, 0])), rt=0.5)

    def p_norm_2(self, t):
        ax = Axes(x_range=[0, 60, 20], y_range=[1, 1.0008, 0.0002], x_length=6.0, y_length=4.0, tips=False, axis_config={"color": GREY_B, "stroke_width": 4}).move_to([-2.6, -0.1, 0])
        lab = VGroup(*[tex(str(x), size=MS).next_to(ax.c2p(x, 1), DOWN, buff=0.18) for x in (0, 20, 40)], tex(r"60\ \mathrm{s}", size=MS).next_to(ax.c2p(60, 1), DOWN, buff=0.18),
                     tex("1", size=MS).next_to(ax.c2p(0, 1), LEFT, buff=0.18), tex("1.0004", size=MS).next_to(ax.c2p(0, 1.0004), LEFT, buff=0.18))
        g = VGroup(ax, lab)
        g.move_to([-2.55, -0.1, 0])
        c = VMobject(color=VEC, stroke_width=8).set_points_as_corners([ax.c2p(.5 * i, y) for i, y in enumerate(NORMS)])
        self.show([FadeIn(g), FadeIn(tex(r"\lVert q\rVert", size=56, color=VEC).next_to(ax.c2p(0, 1.0008), RIGHT, buff=0.3))])
        t.at("steps of half a second", Create(c), FadeIn(tex(r"\Delta t = 0.5\ \mathrm{s}", size=54).move_to([4.6, 1.7, 0])), rt=2.6)
        t.at("It is one point zero", FadeIn(tex("1.0007", size=76, color=RED).move_to([4.6, 0.4, 0])))
        t.at("it grows with time", Indicate(c, color=RED, scale_factor=1.03), FadeIn(txt("and it grows", 36).move_to([4.6, -0.9, 0])))

    def p_norm_3(self, t):
        a = tex(r"A \sim q_i\,q_j", size=68).move_to([-3.6, 1.6, 0])
        t.go("every entry of the matrix")
        self.show([FadeIn(a)])
        t.at("stretches every vector", FadeIn(txt("too long, twice:", 34, RED).move_to([-3.4, 0.3, 0])),
             FadeIn(tex(r"\text{vectors} \times 1.0013", size=60, color=RED).move_to([-3.4, -0.7, 0])))
        v, w = arrow2([1.6, -1.6, 0], [4.2, 0.6, 0], WHITE, 9), arrow2([1.6, -1.6, 0], [4.9, 1.19, 0], RED, 9)
        t.at("not a pure turn", GrowArrow(w), GrowArrow(v), FadeIn(txt("(exaggerated)", TS, GREY_B).move_to([5.0, -1.6, 0])))
        t.at("the matrix times its transpose", FadeIn(tex(r"A\,A^T \neq I", size=68, color=RED).move_to([-3.4, -2.2, 0])))

    def p_norm_4(self, t):
        f = tex(r"q \;\leftarrow\; \frac{q}{\lVert q\rVert}", size=110, color=GREEN).move_to([0, 1.0, 0])
        t.go("divide the four numbers")
        self.show([FadeIn(f)])
        t.at("This is called normalizing", FadeIn(txt("normalize", 44, weight="BOLD").move_to([0, -0.8, 0])))
        t.at("after every step", FadeIn(txt("after every step", 38, VEC).move_to([0, -1.8, 0])))

    def p_norm_5(self, t):
        a = tex(r"\lVert q\rVert = 1", size=110, color=GREEN).move_to([0, 1.0, 0])
        self.show([FadeIn(a)])
        t.at("Does that mean", FadeIn(txt("so the attitude is right?", 46, RED, weight="BOLD").move_to([0, -1.0, 0])))

    def p_norm_6(self, t):
        o, R, base = self.circle_q((-3.4, -0.2, 0), 2.1)
        off = flat(o, R * 1.25, 62 * D)
        on, true = flat(o, R, 62 * D), flat(o, R, 57 * D)
        d = Dot(off, radius=0.13, color=RED)
        self.show([FadeIn(base), FadeIn(d)])
        t.at("brings the point back", d.animate.move_to(on), rt=1.2)
        t.at("not to the right place", FadeIn(Dot(true, radius=0.13, color=GREEN)), FadeIn(txt("true", TS, GREEN).next_to(true, RIGHT, buff=0.3)))
        t.at("still be ten degrees off", FadeIn(txt("length perfect, 10° off", 34, RED).move_to([RX, 1.5, 0])))
        t.at("a wrong length is a warning", FadeIn(txt("wrong length: a warning", 34).move_to([RX, 0.4, 0])))
        t.at("a good length is not", FadeIn(txt("good length: not a proof", 34).move_to([RX, -0.4, 0])))
        t.at("you have to compare", FadeIn(txt("compare with smaller steps", 34, VEC).move_to([RX, -1.6, 0])))

    def p_norm_7(self, t):
        o, R, base = self.circle_q((-3.4, -0.2, 0), 2.1)
        self.show([FadeIn(base)])
        t.at("the length always grows", FadeIn(txt("Euler: the length", 38).move_to([RX, 1.3, 0])), FadeIn(txt("always grows", 38, RED).move_to([RX, 0.6, 0])))
        t.at("everything that you need", FadeIn(txt("why?", 56, VEC, weight="BOLD").move_to([RX, -0.7, 0])))
        t.at("Draw the circle", Indicate(base[2], color=VEC, scale_factor=1.05), FadeIn(txt("draw it, and take one step", TX, GREY_B).move_to([RX, -1.9, 0])))

    def p_norm_8(self, t):
        f = tex(r"q \;\leftarrow\; \frac{q}{\lVert q\rVert}", size=100, color=GREEN).move_to([0, 1.1, 0])
        self.show([FadeIn(f)])
        t.at("keeps it a valid attitude", FadeIn(txt("a valid attitude", 40, GREEN).move_to([-3.4, -1.3, 0])))
        t.at("whether it is the right", FadeIn(txt("not always the right one", 40, RED).move_to([3.4, -1.3, 0])))

    # ============================================================ 8 coning
    def _person(self, c=(-3.2, -0.1), s=1.55):
        """Seen from the front right. x forward, y left, z up; the right shoulder is at the origin of the arm."""
        v = View(-38, 14).at(c, s)
        sh = np.array([0, -0.42, 1.0])
        L = 1.05
        self.mv = [ValueTracker(0) for _ in MOVES]

        def R():
            M = np.eye(3)
            for k, (e, a) in zip(self.mv, MOVES):
                M = turn(e, k.get_value() * a * D) @ M
            return M
        head = Circle(0.36, color=GREY_A, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to(v.p([0, 0, 1.52]))
        nose = Line(v.p([0.2, 0, 1.5]), v.p([0.36, 0, 1.48]), color=GREY_A, stroke_width=7)
        body = Polygon(*[v.p(p) for p in ([0, -0.42, 1.05], [0, 0.42, 1.05], [0, 0.3, -0.35], [0, -0.3, -0.35])], color=GREY_A, fill_color=GREY_D, fill_opacity=1, stroke_width=4)
        larm = Line(v.p([0, 0.42, 1.0]), v.p([0, 0.5, -0.05]), color=GREY_A, stroke_width=16)

        def arm():
            M = R()
            h = sh + L * M @ np.array([0, 0, -1.0])
            return VGroup(Line(v.p(sh), v.p(h), color=C3, stroke_width=18), Dot(v.p(h), radius=0.17, color=C3),
                          arrow2(v.p(h), v.p(h + 0.55 * M @ np.array([1.0, 0, 0])), VEC, 13, 0.26))
        a = always_redraw(arm)
        return VGroup(larm, body, head, nose), a

    def p_coning_1(self, t):
        P, a = self._person()
        self.pers = (P, a)
        self.show([FadeIn(P), FadeIn(a)])
        self.add(a)
        X = RX + 0.2
        r = column(txt("arm down, thumb forward", 34, VEC), txt("1   lift it sideways", 34), txt("2   swing it to the front", 34), txt("3   lower it", 34), buff=0.5).move_to([X, 0.2, 0])
        t.at("the thumb pointing forward", FadeIn(r[0]))
        t.at("Now lift the arm", self.mv[0].animate.set_value(1), FadeIn(r[1]), rt=2.2)
        t.at("Then swing it", self.mv[1].animate.set_value(1), FadeIn(r[2]), rt=2.2)
        t.at("lower it again", self.mv[2].animate.set_value(1), FadeIn(r[3]), rt=1.6)

    def p_coning_2(self, t):
        P, a = self.pers
        self.show([], keep=[P, a], rt=0.4)
        self.add(a)
        X = RX + 0.2
        t.at("look at your thumb", Indicate(a[2], color=WHITE, scale_factor=1.3), FadeIn(txt("before: forward", 34).move_to([X, 1.8, 0])))
        t.at("it points towards your body", FadeIn(txt("now: towards the body", 34, VEC).move_to([X, 1.0, 0])))
        t.at("turned by ninety degrees", FadeIn(txt("90° about the arm", 40, RED).move_to([X, -0.2, 0])))
        t.at("shown zero the whole time", FadeIn(txt("a twist gyro shows 0", 36, GREEN).move_to([X, -1.4, 0])))
        self.stop(a)

    def p_coning_3(self, t):
        g = VGroup()
        for x, M, s in ((-3.6, R3(90 * D) @ R1(90 * D), "first 1, then 3"), (3.6, R1(90 * D) @ R3(90 * D), "first 3, then 1")):
            v, b, ax = self.book_pic(lambda M=M: M, (x, 0.6), 1.3, labels=False, live=False)
            g.add(VGroup(b, ax, txt(s, 34).move_to([x, -1.5, 0])))
        self.show([FadeIn(g[0])])
        t.at("The order of turns matters", FadeIn(g[1]))
        t.at("When the axis of the motion", FadeIn(txt("small turns about two axes can leave a turn about the third", 34, VEC).move_to([0, -2.6, 0])))

    def p_coning_4(self, t):
        v = View(28, 20).at((-3.4, -1.3), 2.6)
        A = 0.24
        p = ValueTracker(0)
        k = ValueTracker(1.0)                                     # 0: only about b1

        def getR():
            q = p.get_value()
            w = np.array([A * np.sin(q), -A * np.cos(q) * k.get_value(), 0])
            n = np.linalg.norm(w)
            return np.eye(3) if n < 1e-6 else A_ax(w / n, n)
        B = frame3(v, lambda: 1.2 * getR(), BLAB, AXES)
        cone = VMobject(color=VEC, stroke_width=6).set_points_smoothly([v.p(1.2 * A_ax(unit([np.sin(q), -np.cos(q), 0]), A)[2]) for q in np.linspace(0, TAU, 50)])
        k.set_value(0)
        self.show([FadeIn(B)])
        self.add(B)
        X = RX
        t.at("swings a little about b one", p.animate(rate_func=linear).set_value(2 * TAU), FadeIn(txt("swing about axis 1", 34, C1).move_to([X, 1.8, 0])), rt=2.0)
        t.at("and also about b two", k.animate.set_value(1), p.animate(rate_func=linear).set_value(3 * TAU), FadeIn(txt("and axis 2, a quarter later", 34, C2).move_to([X, 1.0, 0])), rt=1.6)
        t.at("It draws a small cone", Create(cone), p.animate(rate_func=linear).set_value(5 * TAU), FadeIn(txt("axis 3 draws a cone", 34, C3).move_to([X, -0.1, 0])), rt=3.0)
        t.at("call it coning", FadeIn(txt("coning", 56, VEC, weight="BOLD").move_to([X, -1.4, 0])))
        self.stop(B)

    def p_coning_5(self, t):
        s = ValueTracker(0)
        idx = lambda: int(np.clip(round(s.get_value() * 4000), 0, 4000))  # noqa: E731
        v1 = View(28, 26).at((-4.6, -0.1), 1.6)
        ax1 = frame3(v1, lambda: np.eye(3), BLAB, AXES, live=False)
        ring = VMobject(color=GREY_B, stroke_width=4).set_points_smoothly([v1.p([.8 * np.cos(q), .8 * np.sin(q), 0]) for q in np.linspace(0, TAU, 50)])
        om = Vec3(v1, lambda: .8 * np.array([np.cos(CW * CT * s.get_value()), np.sin(CW * CT * s.get_value()), 0]), VEC, OM, sw=11, tip=0.3)
        v2 = View(28, 26).at((0.2, -0.1), 1.6)
        N = frame3(v2, lambda: np.eye(3), [None] * 3, [GREYN] * 3, live=False)
        B = frame3(v2, lambda: A_q(CQ[idx()]), [None] * 3, AXES)
        cap = VGroup(txt("rate in the body", TX, GREY_B).move_to([-4.6, 2.55, 0]), txt("attitude", TX, GREY_B).move_to([0.2, 2.55, 0]))
        self.show([FadeIn(ax1), FadeIn(om), FadeIn(cap[0])])
        t.at("it turns around in the plane", Create(ring))
        X = 4.7
        t.at("The rate about b three", FadeIn(tex(r"\omega_3 = 0", size=60, color=C3).move_to([X, 1.6, 0])))
        t.at("the averages of the other", FadeIn(txt("averages: 0, 0", 34).move_to([X, 0.6, 0])))
        t.at("you might expect that", FadeIn(N), FadeIn(B), FadeIn(cap[1]), rt=0.6)
        self.add(om, B)
        t.do(s.animate(rate_func=linear).set_value(1), rt=5.0)
        t.at("turned by forty four degrees", FadeIn(tex(rf"{C_ANG:.0f}^\circ", size=90, color=RED).move_to([X, -0.7, 0]), scale=1.4))
        t.at("mostly about the third", FadeIn(txt("most: axis 3", 34, C3).move_to([X, -1.9, 0])))
        self.stop(om, B)

    def p_coning_6(self, t):
        a = VGroup(txt("the program", 36, GREY_B), txt("average rate = 0", 36), tex("0^\\circ", size=100)).arrange(DOWN, buff=0.45).move_to([-3.6, 0.6, 0])
        b = VGroup(txt("the truth", 36, GREY_B), txt("four cycles of coning", 36), tex(rf"{C_ANG:.0f}^\circ", size=100, color=RED)).arrange(DOWN, buff=0.45).move_to([3.6, 0.6, 0])
        self.level(a, b)
        self.show([FadeIn(a[0])], rt=0.6)
        t.at("the average rate over", FadeIn(a[1]))
        t.at("hasn't turned", FadeIn(a[2]))
        t.at("still wrong by forty four", FadeIn(b))
        t.at("the length of the quaternion", FadeIn(tex(r"\lVert q\rVert = 1:\ \text{no warning}", size=60, color=VEC).move_to([0, -2.1, 0])))

    def p_coning_7(self, t):
        o = np.array([-3.5, 0.0, 0])
        s = ValueTracker(0)

        def rig():
            a, b = 0.35 * np.sin(s.get_value()), 0.35 * np.cos(s.get_value())
            r1 = Ellipse(width=4.4 * np.cos(a), height=4.4, color=GREY_B, stroke_width=9).move_to(o)
            r2_ = Ellipse(width=3.2, height=3.2 * np.cos(b), color=GREY_A, stroke_width=9).move_to(o)
            c = VGroup(Rectangle(width=1.3, height=1.0, color=C2, fill_color="#123a22", fill_opacity=1, stroke_width=5), txt("gyros", 30, C2)).move_to(o).rotate(0.25 * a)
            return VGroup(r1, r2_, c)
        r = always_redraw(rig)
        self.show([FadeIn(r)])
        self.add(r)
        X = RX
        t.at("the Draper Laboratory", FadeIn(txt("Draper Laboratory, 1970s", 36, weight="BOLD").move_to([X, 1.9, 0])))
        t.at("swing about two axes", s.animate(rate_func=linear).set_value(3 * TAU), FadeIn(txt("rings swing about two axes", 34).move_to([X, 0.9, 0])), rt=3.5)
        t.at("a hundred times per second", FadeIn(txt("100 updates per second", 34).move_to([X, 0.1, 0])))
        t.at("a correction for coning", FadeIn(txt("with a coning correction", 34, GREEN).move_to([X, -0.7, 0])))
        t.at("What remained of the error", FadeIn(txt("left-over error grows with", TX, GREY_B).move_to([X, -1.7, 0])), rt=0.6)
        t.at("the shaking was faster", FadeIn(txt("faster shaking, longer steps", TX, RED).move_to([X, -2.3, 0])))
        self.stop(r)

    def p_coning_8(self, t):
        a = VGroup(txt("other gyros", 38), txt("no vibration", 38)).arrange(RIGHT, buff=2.0).move_to([0, 1.2, 0])
        self.show([FadeIn(a)])
        t.at("you can't change the gyros", Create(strike(a[0])))
        t.at("you can't stop", Create(strike(a[1])))
        t.at("in your software", FadeIn(txt("what can the software do?", 46, VEC, weight="BOLD").move_to([0, -1.0, 0])))

    def p_coning_9(self, t):
        a = VGroup(txt("shorter steps", 42, GREEN, weight="BOLD"), txt("the arrow hardly moves", TX), txt("within one step", TX)).arrange(DOWN, buff=0.35).move_to([-3.5, 0.9, 0])
        b = VGroup(txt("a correction", 42, GREEN, weight="BOLD"), txt("that knows how", TX), txt("the axis has moved", TX)).arrange(DOWN, buff=0.35).move_to([3.5, 0.9, 0])
        self.level(a, b)
        t.go("shorter steps", lead=0.4)
        self.show([FadeIn(a)])
        t.at("add a correction", FadeIn(b))
        t.at("The last test of the grader", FadeIn(txt("the last grader test: a coning motion", 36, VEC).move_to([0, -1.8, 0])))

    def p_coning_10(self, t):
        self.show([FadeIn(txt("a moving axis: turns do not simply add up", 40).move_to([0, 0.9, 0]))])
        t.at("An average rate of zero", FadeIn(txt("average rate zero ≠ no turn", 46, RED, weight="BOLD").move_to([0, -0.8, 0])))

    # ============================================================ recap
    def p_recap_1(self, t):
        v = View(-40, 18).at((-4.2, 0.55), 1.45)
        sc = spacecraft(v, lambda: R3(0.35), 1.2, live=False)
        gal = self.galaxy([4.6, 0.9, 0], 0.9)
        self.show([FadeIn(sc), FadeIn(gal)])
        f = tex("q(0)", "+", OM + "(t)", r"\;\to\;", "q(t)", size=80).move_to([0, -2.4, 0])
        f[0].set_color(VEC), f[2].set_color(VEC), f[4].set_color(GREEN)
        t.at("the last good attitude", FadeIn(f[0]))
        t.at("the gyros told you", FadeIn(f[1:3]))
        t.at("from one to the other", FadeIn(f[3:]))

    def p_recap_2(self, t):
        v, sc, ax, om = self.body_om()
        self.show([FadeIn(sc), FadeIn(ax), FadeIn(om)])
        t.at("this newest turn goes", FadeIn(txt("newest turn on the left", 36, GREEN).move_to([RX, 1.7, 0])))
        t.at("One half, times omega", FadeIn(self.eq_q(0.3, 88, RX)))
        t.at("It keeps the length", FadeIn(txt("length 1, never locks", 36, VEC).move_to([RX, -1.2, 0])))

    def p_recap_3(self, t):
        r = column(txt("constant rate: one exact turn", 38, GREEN), txt("changing rate: Runge-Kutta, four looks", 38), txt("then divide by the length", 38), txt("fast-moving axis: short steps", 38, VEC), buff=0.65).move_to([0, -0.1, 0])
        self.show([FadeIn(r[0])])
        t.at("When it changes", FadeIn(r[1]))
        t.at("After each step", FadeIn(r[2]))
        t.at("when the axis itself moves", FadeIn(r[3]))

    def p_recap_4(self, t):
        self.goals(t, ("derivation D6 on paper", "write the four functions", "compare three methods on a coning motion", "write down your prediction first"),
                   ("Do derivation D six", "then write the four", "you compare three methods", "Write down your prediction"), "Your turn", size=36)

    def p_recap_5(self, t):
        g = VGroup(*[VGroup(m, txt(s, TX, GREY_B)).arrange(DOWN, buff=0.45) for m, s in
                     ((tex("A", size=100), "matrix"), (tex(r"\psi,\,\theta,\,\varphi", size=80), "angles"), (tex("q", size=100, color=VEC), "quaternion"), (tex(r"\dot q", size=100, color=GREEN), "through time"))])
        for m, x in zip(g, (-5.0, -1.7, 1.7, 5.0)):
            m.move_to([x, 0.6, 0])
            m[0].set_y(0.9), m[1].set_y(-0.2)
        self.show([FadeIn(txt("Module 1 complete", 44, VEC, weight="BOLD").move_to([0, 2.3, 0]))])
        t.at("with a matrix", FadeIn(g[0]), rt=0.6)
        t.at("with angles", FadeIn(g[1]), rt=0.6)
        t.at("with a quaternion", FadeIn(g[2]), rt=0.6)
        t.at("move it through time", FadeIn(g[3]), rt=0.6)
        t.at("The exam of this module", FadeIn(txt("next: the exam of Module 1", 36).move_to([0, -1.9, 0])))

    def p_recap_6(self, t):
        s = ValueTracker(0)
        v = View(30, 20).at((-3.5, 0.0), 1.7)

        def getR():
            q = s.get_value()
            n = 0.10 + 0.5 * min(1.0, q / 12)
            return A_ax([0, 0, 1], q) @ A_ax([np.cos(0.6 * q), np.sin(0.6 * q), 0], n)
        sc = spacecraft(v, getR, 1.1)
        self.show([FadeIn(sc)])
        self.add(sc)
        X = RX
        t.at("Why does a spacecraft turn", FadeIn(txt("why does it turn like this?", 36).move_to([X, 1.6, 0])), s.animate(rate_func=linear).set_value(5), rt=3.0)
        t.at("begin to wobble", FadeIn(txt("why does it wobble?", 36, VEC).move_to([X, 0.5, 0])), s.animate(rate_func=linear).set_value(12), rt=3.6)
        t.at("we need its mass", s.animate(rate_func=linear).set_value(18), FadeIn(txt("how is the mass spread?", 36).move_to([X, -0.6, 0])), rt=3.0)
        t.at("That is Module two", FadeIn(txt("Module 2: Rigid-body dynamics", 38, weight="BOLD").move_to([0, -2.6, 0])))
        self.stop(sc)
