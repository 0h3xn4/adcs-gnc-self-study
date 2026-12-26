"""m07.L1 - Linear systems: the pictures.

The words are in L1_linear_systems.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture shows no entry of the A or B of the cart with a stick and no eigenvalue
of it (derivation D1, drill, notebook question), no Jacobian of a pendulum (drill), no overshoot
formula, no overshoot value for a damping ratio, no formula for the time of the peak (derivation D2,
drills), and no good step or error curve for the central difference (the learner looks for it). It
does not show the identity for the numerator or a method for the notebook's function.
Sources: L1_linear_systems.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

AIR, LINE_ = "#7fc4ff", "#ffb454"

# ---------------------------------------------------------------------------- the car: air force v^2 / 2, 1000 kg, engine lag 0.5 s
KA = .5 * 1.3 * .32 * 2.4                                                          # FBS p. 4-3: 1/2 rho Cd A
assert round(KA, 1) == .5
MASS, LAG, VE, FE = 1000.0, .5, 20.0, 200.0


def air(v):
    return .5 * np.asarray(v, float) ** 2


assert air(VE) == FE and air(21) == 220.5 and FE + VE * 1 == 220 and air(40) == 800 and FE + VE * 20 == 600


def rate(x, u):
    return np.array([(x[1] - air(x[0])) / MASS, (u - x[1]) / LAG])


_h = 1e-4
AC = np.column_stack([(rate([VE + _h, FE], FE) - rate([VE - _h, FE], FE)) / (2 * _h), (rate([VE, FE + _h], FE) - rate([VE, FE - _h], FE)) / (2 * _h)])
BC = (rate([VE, FE], FE + _h) - rate([VE, FE], FE - _h)) / (2 * _h)
assert np.allclose(AC, [[-.02, .001], [0, -2]]) and np.allclose(BC, [0, 2]) and np.allclose(sorted(np.linalg.eigvals(AC)), [-2, -.02])

DT = .05
TC = np.arange(0, 160 + DT, DT)
REAL = [25.0]
for _ in TC[1:]:                                                                    # the real car rolls: Runge-Kutta, pedal at 200 N
    def _f(v):
        return (FE - air(v)) / MASS
    v = REAL[-1]
    k1 = _f(v); k2 = _f(v + DT / 2 * k1); k3 = _f(v + DT / 2 * k2); k4 = _f(v + DT * k3)
    REAL.append(v + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4))
REAL = np.array(REAL)
STRAIGHT = VE + 5 * np.exp(-TC / 50)
_i = int(round(50 / DT))
assert f"{REAL[_i]:.1f} {STRAIGHT[_i]:.1f}" == "21.7 21.8" and round(100 * np.exp(-1)) == 37

# ---------------------------------------------------------------------------- the slope of the sine curve with a computer
HS = 10.0 ** np.linspace(-1, -15, 57)
ERR = np.abs((np.sin(1 + HS) - np.sin(1)) / HS - np.cos(1))
assert -9 < np.log10(HS[ERR.argmin()]) < -8 and round(ERR[-1] / ERR[np.argmin(np.abs(HS - 1e-3))]) == 35

# ---------------------------------------------------------------------------- the kitchen scale: mass 1, friction 1, spring 4
AS = np.array([[-1.0, -4], [1, 0]])
POLES = np.roots([1, 1, 4])
assert np.allclose(sorted(POLES.imag), sorted(np.linalg.eigvals(AS).imag)) and np.allclose(POLES.real, -.5) and f"{POLES.imag.max():.2f}" == "1.94"
TS = np.linspace(0, 12, 12001)
YS = second_order(.25, 2, TS)                                                      # divided by the final value 1/4
assert np.isclose(-np.array([0, 1]) @ np.linalg.solve(AS, [1, 0]), .25)
RISE = TS[np.argmax(YS > .9)] - TS[np.argmax(YS > .1)]
FIRST = TS[np.argmax(YS > 1)]
SETTLE = TS[np.where(np.abs(YS - 1) > .02)[0][-1]]
assert f"{RISE:.1f}" == "0.6" and round(SETTLE) == 7 and .85 < FIRST < 1 and SETTLE > 10 * RISE and 4 / (.25 * 2) == 8
assert np.allclose(second_order(.25, 4, TS / 2), YS)
assert f"{np.exp(-.1):.2f}" == "0.90"
DOT = r"\dot{\mathbf x}"


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "nudge.7": "two problems at once",
    }

    # ============================================================ shared pictures
    def held(self, x=0.0, deg=0.0, y=-1.9, k=1.0):
        return VGroup(self.hand((x, y), k), self.broom((x, y), deg, k))

    def force(self, o=(-5.6, -2.3), w=7.2, h=4.3, vmax=44, fmax=1000):
        """The force of the air over the speed."""
        g, P = self.graph((0, vmax), (0, fmax), (), xname="", yname="force of the air", o=o, w=w, h=h)
        x = np.linspace(0, vmax, 80)
        g.add(self.curve(P, x, air(x), AIR, 8), txt("speed", 34, GREY_B).move_to(P(vmax, 0) + .65 * RIGHT))
        return g, P

    def tangent(self, P, a=9, b=44):
        return Line(P(a, FE + VE * (a - VE)), P(b, FE + VE * (b - VE)), color=LINE_, stroke_width=7)

    def push(self, F, air_, y=-.9, k=1.2):
        """The car with its two forces (N)."""
        g = VGroup(self.road(y - .2), self.side_car((0, y), k))
        g.add(arrow2([1.8, y + .5, 0], [1.8 + F / 100, y + .5, 0], IN_, sw=12), arrow2([-1.8, y + .5, 0], [-1.8 - air_ / 100, y + .5, 0], AIR, sw=12))
        return g

    def matA(self, at, size=72, cols=(1, 1), names=True):
        """The A of the car, column by column."""
        o = pic(at)
        num = [["-0.02", "0.001"], ["0", "-2"]]
        g = VGroup()
        for j in range(2):
            for i in range(2):
                m = tex(num[i][j] if cols[j] else ".", size=size, color=(STATE_, IN_)[j]).move_to(o + np.array([(j - .5) * 2.3, (.5 - i) * 1.25, 0]))
                g.add(m)
        for s in (-1, 1):
            x = o[0] + s * 2.45
            g.add(Line([x, o[1] - 1.25, 0], [x, o[1] + 1.25, 0], color=WHITE, stroke_width=6), *[Line([x, o[1] + u, 0], [x - s * .22, o[1] + u, 0], color=WHITE, stroke_width=6) for u in (-1.25, 1.25)])
        if names:
            g.add(txt("speed", 34, STATE_).move_to(o + np.array([-1.15, 1.65, 0])), txt("engine", 34, IN_).move_to(o + np.array([1.15, 1.65, 0])))
        g.audit_ok = True
        return g

    def step_plot(self, o=(-5.4, -2.4), w=7.9, h=4.3, tmax=10.0, ymax=1.6, yt=((1, "1"),), curve=True, color=OUT_):
        """The step response of the scale, divided by its final value."""
        g, P = self.graph((0, tmax), (0, ymax), (), xname="time (s)", o=o, w=w, h=h)
        for v, s in yt:
            g.add(txt(s, 32, GREY_B).move_to(P(0, v) + .5 * LEFT))
        g.add(DashedLine(P(0, 1), P(tmax, 1), color=GREY_B, stroke_width=4))
        if curve:
            g.add(self.resp(P, .25, 2, tmax, color))
        return g, P

    def resp(self, P, z, wn, tmax, color=OUT_, sw=8):
        x = np.linspace(0, tmax, 300)
        return self.curve(P, x, second_order(z, wn, x), color, sw)

    def expo(self, o, lam, w=3.4, h=1.7, tmax=5.0, color=GREEN, swing=0.0, a0=1.0, top=1.0):
        """A small curve a0 exp(lam t) cos(swing t) on a time axis."""
        x = np.linspace(0, tmax, 160)
        y = a0 * np.exp(lam * x) * np.cos(swing * x)
        g, P = self.chart(o, w, h, (0, tmax), (-top if swing else 0, top))
        g.add(self.curve(P, x, y, color, 7))
        return g

    def camsat(self, at, deg=0.0, k=2.4, beam=6.4):
        """A satellite with a camera that looks to the right."""
        g = VGroup(sat(ORIGIN, k, PI / 2), Rectangle(width=.28, height=.24, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to([.13 * k + .1, 0, 0]))
        if beam:
            g.add(Line([.13 * k + .3, 0, 0], [beam, 0, 0], color=EST, stroke_width=5))
        g.rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def door(self, x, deg, color="#b8843c", w=1.9):
        """A door from above; its hinge is at (x, -1.4). deg: how far it is open."""
        a = np.radians(deg)
        o = np.array([x, -1.4, 0])
        g = VGroup(Line(o + 1.0 * LEFT, o, color=GREY_B, stroke_width=16), Line(o + w * RIGHT, o + (w + .5) * RIGHT, color=GREY_B, stroke_width=16), Line(o, o + w * np.array([np.cos(a), np.sin(a), 0]), color=color, stroke_width=13), Dot(o, radius=.1))
        g.audit_ok = True
        return g

    def ball(self, x, y, r=.2):
        return Dot([x, y, 0], radius=r, color=IN_)

    # ============================================================ opening
    def p_open_1(self, t):
        h, b = self.hand((0, -1.9)), self.broom((0, -1.9))
        self.show([FadeIn(h), FadeIn(b)], rt=.6)
        t.at("the broom falls", Rotate(b, -82 * D, about_point=np.array([0, -1.9, 0])), rt=1.4)
        h2 = self.held(-3.9, 4)
        t.at("If you move your hand", FadeOut(b), FadeOut(h), FadeIn(h2), rt=.6)
        t.at("it stays up", FadeIn(T("moving hand: it stays up", 2.4, .6, 46, GREEN)))

    def p_open_2(self, t):
        self.show([FadeIn(self.held(-4.2, 0, -1.9, .95))], rt=.4)
        t.at("Engineers do it with rockets", FadeIn(r := self.rocket((2.6, -1.1), 0, .95)))
        t.at("The engine can swivel", Transform(r, self.rocket((2.6, -1.1), 0, .95, 14)))
        t.at("That's the hand that", FadeIn(T("the hand", 4.9, -1.6, 44, IN_)))

    def p_open_3(self, t):
        self.show([FadeIn(sat([2.4, .3, 0], 4.4, .3))], rt=.4)
        t.at("where the spacecraft is", FadeIn(self.card(["Where is it?"], (-4.0, 1.5, 0), 4.6, 42, GREY_B)))
        t.at("which way it points", FadeIn(self.card(["Which way", "does it point?"], (-4.0, -1.0, 0), 4.6, 42, GREY_B)))
        t.at("Now we push", FadeIn(Arc(radius=1.75, start_angle=.3, angle=2.2, arc_center=[2.4, .3, 0], color=IN_, stroke_width=11).add_tip(tip_length=.32)))
        t.at("called control", FadeIn(T("control", 2.4, -2.3, 64, IN_)))

    def p_open_4(self, t):
        self.show([FadeIn(self.rocket((-4.2, -1.1), 7, .95))], rt=.4)
        self.rows(t, [("Does it calm down", "Does it calm down?", GREEN), ("fall over", "Does it fall over?", RED), ("And how fast", "How fast?", WHITE)], 2.0, 1.4, 1.2, 50)

    def p_open_5(self, t):
        self.show([FadeIn(T("yes, you can", 0, 2.55, 38, GREY_B))], rt=.2)
        t.at("A few numbers", FadeIn(T("a few numbers = the whole story", 0, 1.9, 52, EST)))
        t.at("a broom, a car", FadeIn(self.held(-5.2, 0, -2.1, .72)), FadeIn(self.side_car((-1.9, -2.2), .85)), FadeIn(self.rocket((1.7, -1.5), 0, .62)), FadeIn(self.dial((4.9, -1.2), .2, .85)))

    def p_open_6(self, t):
        self.goals(t, ["Replace a curved model by a straight one", "See from a few numbers if it's stable", "Know what a transfer function is", "Read a step response"],
                   ["replace a curved", "from a few numbers", "a transfer function", "a step response"], "After this lecture", 44, .6)

    # ============================================================ 1 - words
    def p_words_1(self, t):
        self.show([], rt=.2)
        t.at("a car on a flat road", FadeIn(self.road(-1.3)), FadeIn(self.side_car((0, -1.1), 1.7)))
        t.at("on the pedal", FadeIn(T("your foot is on the pedal", 0, 1.9, 46, IN_)))

    def four(self, n):
        """The first n words, as rows."""
        r = [("$u", "input", "what you choose", IN_), ("$x", "state", "what predicts the future", STATE_), ("$y", "output", "what you look at", OUT_), ("$f", "model", "how the state changes", WHITE)]
        g = VGroup()
        for k, (s, a, b, c) in enumerate(r[:n]):
            y = 1.75 - 1.2 * k
            g.add(VGroup(tex(s[1:], size=84, color=c).move_to([-5.6, y, 0]), txt(a, 48, c).move_to([-4.6, y, 0], aligned_edge=LEFT), txt(b, 42).move_to([-1.6, y, 0], aligned_edge=LEFT)))
        return g

    def p_words_2(self, t):
        f = self.four(4)
        self.show([], rt=.2)
        t.at("The first word is input", FadeIn(f[0]))
        self.rows(t, [("In the car", "car: the pedal", IN_), ("In a rocket", "rocket: the angle of the engine", IN_), ("In a satellite", "satellite: the torque of the wheels", IN_)], 0, .2, 1.0, 44)

    def p_words_3(self, t):
        f = self.four(4)
        self.show([FadeIn(f[0])], rt=.4)
        t.at("The second word is state", FadeIn(f[1]))
        self.rows(t, [("it's the speed", "car: the speed", STATE_), ("For the broom", "broom: the angle, and how fast it changes", STATE_)], 0, -1.1, 1.0, 44)

    def p_words_4(self, t):
        f = self.four(4)
        self.show([FadeIn(f[:2])], rt=.4)
        t.at("The third word is output", FadeIn(f[2]))
        t.at("the speedometer", FadeIn(T("car: the speedometer", 0, -2.1, 44, OUT_)))

    def p_words_5(self, t):
        f = self.four(4)
        self.show([FadeIn(f[:3])], rt=.4)
        t.at("the fourth word is model", FadeIn(f[3]))
        t.at("x dot equals f", FadeOut(f[:3]), FadeIn(tex(DOT + r" = \mathbf f(\mathbf x,\, \mathbf u)", size=120).move_to([0, 1.2, 0])))
        t.at("how fast it changes", FadeIn(T("the dot: how fast it changes", 0, -.4, 44, STATE_)))

    def p_words_6(self, t):
        y = -1.8
        self.show([FadeIn(self.road(y - .2)), FadeIn(self.side_car((0, y), 1.2))], rt=.4)
        t.at("The engine pushes", FadeIn(arrow2([1.8, y + .5, 0], [4.6, y + .5, 0], IN_, sw=12)), FadeIn(T("engine F", 3.3, y + 1.1, 44, IN_)))
        t.at("The air pushes", FadeIn(arrow2([-1.8, y + .5, 0], [-3.8, y + .5, 0], AIR, sw=12)), FadeIn(T("air", -2.8, y + 1.1, 44, AIR)))
        t.at("divided by the mass", FadeIn(tex(r"\dot v = \frac{F - F_{\text{air}}(v)}{m}", size=84).move_to([0, 1.4, 0])))

    def p_words_7(self, t):
        self.show([FadeIn(self.push(200, 200))], rt=.4)
        t.at("What does the model say", FadeIn(tex(r"\dot v = \;?", size=110, color=EST).move_to([0, 1.5, 0])))

    def p_words_8(self, t):
        self.show([FadeIn(self.push(200, 200))], rt=.4)
        t.at("It says zero", FadeIn(tex(r"\mathbf f(\mathbf x^*,\, \mathbf u^*) = 0", size=100).move_to([0, 1.7, 0])))
        t.at("called an equilibrium", FadeIn(T("equilibrium", 0, -2.3, 56, GREEN)))

    def p_words_9(self, t):
        f = self.four(4)
        self.show([], rt=.2)
        t.at("The input is what", FadeIn(f[0]))
        t.at("The state is what", FadeIn(f[1]))
        t.at("The model tells you", FadeIn(VGroup(f[3]).shift(1.2 * UP)))
        t.at("at an equilibrium", FadeIn(T("equilibrium: nothing changes", 0, -2.0, 48, GREEN)))

    # ============================================================ 2 - zoom
    def p_zoom_1(self, t):
        self.show([FadeIn(self.road(-1.5)), FadeIn(self.side_car((-3.2, -1.3), 1.3))], rt=.4)
        t.at("with the square of the speed", FadeIn(tex(r"F_{\text{air}} \approx \tfrac12\, v^2", size=100, color=AIR).move_to([2.6, 1.5, 0])))
        t.at("at twenty metres", FadeIn(T("20 m/s", -3.2, 1.0, 50, STATE_)))
        t.at("Two hundred newtons", FadeIn(tex(r"\tfrac12 \cdot 400 = 200\ \text{N}", size=84).move_to([2.6, -.2, 0])))

    def p_zoom_2(self, t):
        g, P = self.force()
        self.show([FadeIn(g[0]), FadeIn(g[1])], rt=.4)
        t.at("To the right, the speed", FadeIn(g[-1]))
        t.at("Upwards, the force", FadeIn(g[2:-2]))
        t.at("It's a curve", FadeIn(g[-2]))
        t.at("And curves are hard", FadeIn(T("curves", 4.6, .8, 52, AIR)), FadeIn(T("are hard", 4.6, .1, 52, AIR)))

    def town(self, at, k=1.0):
        o = pic(at)
        g = VGroup(Rectangle(width=4.6, height=3.0, color=WHITE, fill_color="#e9e3d0", fill_opacity=1, stroke_width=5))
        for x in (-1.4, .1, 1.3):
            g.add(Line([x, -1.5, 0], [x + .2, 1.5, 0], color="#b9ad8d", stroke_width=9))
        for y in (-.7, .5):
            g.add(Line([-2.3, y, 0], [2.3, y + .2, 0], color="#b9ad8d", stroke_width=9))
        for x, y in ((-.7, -.1), (.7, 1.0), (-1.9, 1.0), (1.85, -.1), (-.65, -1.15), (.75, -1.05)):
            g.add(Square(.42, stroke_width=0, fill_color="#c0674a", fill_opacity=1).move_to([x, y, 0]))
        g.scale(k).move_to(o)
        g.audit_ok = True
        return g

    def p_zoom_3(self, t):
        self.show([], rt=.2)
        t.at("round like a ball", FadeIn(self.globe((-3.9, .1), 1.9, land=True)))
        t.at("the map of your town", FadeIn(self.town((3.2, .1))))
        t.at("We can do the same", FadeIn(T("same with our curve", -3.9, -2.4, 38, AIR)))
        t.at("it looks like a straight", FadeIn(T("very close: straight", 3.2, -2.2, 46, LINE_)))

    def p_zoom_4(self, t):
        g, P = self.force()
        self.show([FadeIn(g)], rt=.4)
        t.at("The equilibrium", FadeIn(Dot(P(20, 200), radius=.16, color=STATE_)), FadeIn(T("20 m/s", 0, 0, 38, STATE_).move_to(P(20, 200) + np.array([-.6, .6, 0]))))
        t.at("we draw the line", FadeIn(self.tangent(P)))
        t.at("called linearization", FadeIn(T("linearization", 4.5, .6, 48, LINE_)))

    def p_zoom_5(self, t):
        self.show([], rt=.2)
        t.at("The slope of one half", FadeIn(tex(r"\frac{d}{dv}\Big(\tfrac12 v^2\Big) = v", size=88).move_to([0, 1.55, 0])))
        t.at("the slope is twenty", FadeIn(tex(r"v = 20:\quad \text{slope } 20", size=88, color=LINE_).move_to([0, -.45, 0])))
        t.at("with twenty newtons more", FadeIn(T("1 m/s more = 20 N more", 0, -1.7, 50, LINE_)))

    def p_zoom_6(self, t):
        g, P = self.graph((18.5, 22.5), (160, 260), (), xname="", yname="force (N)", o=(-5.4, -2.2), w=6.6, h=4.1)
        x = np.linspace(18.5, 22.5, 60)
        g.add(txt("speed", 34, GREY_B).move_to(P(22.5, 160) + .65 * RIGHT))
        self.show([FadeIn(g), FadeIn(self.curve(P, x, air(x), AIR, 8)), FadeIn(Line(P(18.5, 170), P(22.5, 250), color=LINE_, stroke_width=6))], rt=.4)
        t.at("twenty one instead", FadeIn(DashedLine(P(21, 160), P(21, 220), color=STATE_, stroke_width=5)), FadeIn(T("21", 0, 0, 36, STATE_).move_to(P(21, 160) + .35 * DOWN)))
        t.at("The line says", FadeIn(T("line: 220 N", 4.6, 1.0, 42, LINE_)))
        t.at("The curve says", FadeIn(T("curve: 220.5 N", 4.6, .1, 42, AIR)))

    def far(self):
        g, P = self.force()
        return g, P, VGroup(self.tangent(P), Dot(P(20, 200), radius=.14, color=STATE_))

    def p_zoom_7(self, t):
        g, P, l = self.far()
        self.show([FadeIn(g), FadeIn(l)], rt=.4)
        t.at("at forty metres", FadeIn(DashedLine(P(40, 0), P(40, 950), color=STATE_, stroke_width=5)), FadeIn(T("40", 0, 0, 36, STATE_).move_to(P(40, 0) + .35 * DOWN)))
        t.at("still good", FadeIn(T("still good?", 4.4, .6, 52, EST)))

    def p_zoom_8(self, t):
        g, P, l = self.far()
        self.show([FadeIn(g), FadeIn(l)], rt=.4)
        t.at("six hundred newtons", FadeIn(Dot(P(40, 600), radius=.16, color=LINE_)), FadeIn(T("line: 600 N", 4.5, 1.4, 46, LINE_)))
        t.at("with eight hundred", FadeIn(Dot(P(40, 800), radius=.16, color=AIR)), FadeIn(T("real: 800 N", 4.5, .6, 46, AIR)))
        t.at("A quarter of the force", FadeIn(Line(P(40, 600), P(40, 800), color=RED, stroke_width=10)), FadeIn(T("25 % missing", 4.5, -.4, 46, RED)))

    def p_zoom_9(self, t):
        g, P, l = self.far()
        self.show([FadeIn(g), FadeIn(l)], rt=.4)
        t.at("It's right here", FadeIn(self.zone(P, 14, 26, 0, 1000, GREEN)), FadeIn(T("right here", 4.5, .9, 48, GREEN)))
        t.at("wrong over there", FadeIn(self.zone(P, 34, 44, 0, 1000, RED)), FadeIn(T("wrong there", 4.5, 0, 48, RED)))
        t.at("ask for the place", FadeIn(T("ask for the place", 4.4, -1.2, 36)))

    def p_zoom_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("A linear model is", "linear model = the touching line", LINE_), ("Close to that point", "close to the equilibrium: very good", GREEN), ("Far away", "far away: it can be badly wrong", RED)], 0, 1.3, 1.3, 50)

    # ============================================================ 3 - boxes
    def p_boxes_1(self, t):
        c = self.side_car((0, -.4), 1.5)
        self.show([FadeIn(c)], rt=.4)
        t.at("When you press the pedal", FadeOut(c), FadeIn(VGroup(*self.flow([["pedal"], ["engine"], ["speed"]], 1.3, [IN_, IN_, STATE_], w=2.7, size=46))))
        t.at("about half a second", FadeIn(T("half a second", 0, 0, 46, IN_)))
        t.at("a second number", FadeIn(tex(r"\mathbf x = \begin{bmatrix} v \\ F \end{bmatrix}", size=84, color=STATE_).move_to([0, -1.7, 0])))

    def p_boxes_2(self, t):
        self.show([], rt=.2)
        t.at("with twenty metres", FadeIn(T("equilibrium: 20 m/s, 200 N", 0, 2.0, 48, GREEN)))
        t.at("how far away we are", FadeIn(tex(r"\delta v = v - 20", size=100, color=STATE_).move_to([0, .6, 0])), FadeIn(tex(r"\delta F = F - 200", size=100, color=IN_).move_to([0, -.7, 0])))
        t.at("Delta v is one", FadeIn(tex(r"\delta v = 1:\ \ \text{1 m/s too fast}", size=66).move_to([0, -2.1, 0])))

    def p_boxes_3(self, t):
        o = np.array([-3.2, 0, 0])
        head = VGroup(Line(o + 2.2 * UP + 1.5 * LEFT, o + 2.2 * UP, color=GREY_B, stroke_width=16), Line(o + 2.27 * UP, o + 1.5 * UP, color=GREY_B, stroke_width=16), Polygon(o + [-.3, 1.5, 0], o + [.3, 1.5, 0], o + [.7, 1.1, 0], o + [-.7, 1.1, 0], stroke_width=0, fill_color=GREY_B, fill_opacity=1),
                      *[DashedLine(o + [x * .5, 1.0, 0], o + [x, -2.4, 0], color=AIR, stroke_width=5, dash_length=.2) for x in (-1, -.5, 0, .5, 1)])
        head.audit_ok = True
        self.show([], rt=.2)
        t.at("In a hot shower", FadeIn(head))
        t.at("thirty eight degrees", FadeIn(st := T("I need 38 °C", 2.8, 1.2, 50)), rt=.6)
        t.at("a bit too cold", FadeIn(strike(st)), FadeIn(T("a bit too cold: a bit more", 2.8, 0, 46, GREEN)))
        t.at("about the difference", FadeIn(T("the difference", 2.8, -1.5, 54, STATE_)))

    def p_boxes_4(self, t):
        self.show([FadeIn(self.road(-2.3, -6.5, -.6)), FadeIn(self.side_car((-3.6, -2.1), 1.1))], rt=.4)
        t.at("one metre per second", FadeIn(tex(r"\delta v = 1", size=88, color=STATE_).move_to([-3.6, 1.6, 0])))
        t.at("with twenty newtons more", FadeIn(T("20 N more air", -3.6, .4, 44, AIR)))
        t.at("one thousand kilograms", FadeIn(tex(r"-\frac{20\ \text{N}}{1000\ \text{kg}}", size=84).move_to([3.0, 1.2, 0])))
        t.at("zero point zero two", FadeIn(tex(r"\delta\dot v = -0.02", size=88, color=STATE_).move_to([3.0, -.7, 0])))

    def p_boxes_5(self, t):
        self.show([FadeIn(tex(r"\delta v = 1", size=80, color=STATE_).move_to([-4.0, .6, 0]))], rt=.4)
        t.at("the second number is zero", FadeIn(tex(r"\delta\dot v = -0.02", size=80).move_to([0, 1.2, 0])), FadeIn(tex(r"\delta\dot F = 0", size=80).move_to([0, -.1, 0])))
        t.at("one column", FadeIn(tex(r"\begin{bmatrix} -0.02 \\ 0 \end{bmatrix}", size=88, color=STATE_).move_to([4.2, .55, 0])), FadeIn(T("one column", 4.2, -1.4, 46, STATE_)))

    def p_boxes_6(self, t):
        self.show([FadeIn(tex(r"\delta F = 1", size=80, color=IN_).move_to([-4.0, .6, 0]))], rt=.4)
        t.at("zero point zero zero one", FadeIn(tex(r"\delta\dot v = 0.001", size=80).move_to([0, 1.2, 0])))
        t.at("with minus two", FadeIn(tex(r"\delta\dot F = -2", size=80).move_to([0, -.1, 0])))
        t.at("the second column", FadeIn(tex(r"\begin{bmatrix} 0.001 \\ -2 \end{bmatrix}", size=88, color=IN_).move_to([4.2, .55, 0])), FadeIn(T("second column", 4.2, -1.4, 46, IN_)))

    def p_boxes_7(self, t):
        self.show([FadeIn(self.matA((-2.0, .1)))], rt=.5)
        t.at("It's called A", FadeIn(tex(r"A =", size=84).move_to([-5.5, .1, 0])))
        t.at("Each column answers", FadeIn(T("a column:", 3.9, 1.3, 42, STATE_)), FadeIn(T("nudge one state,", 3.9, .5, 38)), FadeIn(T("see all the rates", 3.9, -.2, 38)))
        t.at("a Jacobian matrix", FadeIn(tex(r"A = \frac{\partial\mathbf f}{\partial\mathbf x}", size=76).move_to([3.9, -1.8, 0])))

    def p_boxes_8(self, t):
        self.show([], rt=.2)
        t.at("We nudge the pedal", FadeIn(tex(r"\delta u = 1", size=88, color=IN_).move_to([-4.0, .4, 0])))
        t.at("doesn't change at first", FadeIn(tex(r"\delta\dot v = 0", size=80).move_to([-.2, 1.1, 0])))
        t.at("starts to follow", FadeIn(tex(r"\delta\dot F = 2", size=80).move_to([-.2, -.2, 0])))
        t.at("the matrix B", FadeIn(tex(r"B = \begin{bmatrix} 0 \\ 2 \end{bmatrix}", size=96, color=IN_).move_to([4.0, .4, 0])))

    def p_boxes_9(self, t):
        q = MathTex(r"\delta\dot{\mathbf x}", "=", "A", r"\,\delta\mathbf x", "+", "B", r"\,\delta\mathbf u", font_size=130).move_to([0, 1.2, 0])
        q[2:4].set_color(STATE_), q[5:7].set_color(IN_)
        self.show([], rt=.2)
        t.at("Delta x dot equals", FadeIn(q))
        t.at("on its own", FadeIn(T("A: on its own", -3.2, -1.0, 50, STATE_)))
        t.at("your hand can do", FadeIn(T("B: your hand", 3.2, -1.0, 50, IN_)))

    def p_boxes_10(self, t):
        self.show([FadeIn(self.held(-3.6, 0))], rt=.4)
        t.at("the other one", FadeIn(T("the other", 2.8, .8, 56, EST)), FadeIn(T("equilibrium?", 2.8, 0, 56, EST)))

    def p_boxes_11(self, t):
        g = self.held(-4.4, 0)
        o = np.array([.2, 2.2, 0])
        b = self.broom((.2, 2.2), 180, 1.0)
        self.show([FadeIn(g)], rt=.4)
        t.at("when the broom hangs down", FadeIn(b), FadeIn(VGroup(Line(o + .9 * LEFT, o + .9 * RIGHT, color=GREY_B, stroke_width=10), Dot(o, radius=.13))))
        t.at("it comes back", Rotate(b, 14 * D, about_point=o, rate_func=there_and_back), rt=1.2)
        t.at("the upright broom doesn't", Rotate(g[1], -20 * D, about_point=np.array([-4.4, -1.9, 0])), rt=1.0)
        t.at("two different matrices", FadeIn(tex(r"A_{\text{up}} \ne A_{\text{down}}", size=80).move_to([4.2, .9, 0])))
        t.at("without its point", FadeIn(T("A needs its point", 4.2, -.5, 44, GREEN)))

    def p_boxes_12(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Nudge one state", "nudge one state: one column of A", STATE_), ("Do the same with", "nudge the input: B", IN_), ("A is the system", "A: the system.  B: your hand.", WHITE)], 0, 1.3, 1.3, 50)

    # ============================================================ 4 - nudge
    def p_nudge_1(self, t):
        self.show([FadeIn(tex(r"A = \;?\quad B = \;?", size=84, color=EST).move_to([0, 2.2, 0]))], rt=.4)
        t.at("with paper and pencil", FadeIn(self.card(["1 · paper", "exact"], (-3.4, .5, 0), 5.0, 50, GREEN)))
        t.at("let the computer do", FadeIn(self.card(["2 · computer", "to check"], (3.4, .5, 0), 5.0, 50, SLOW)))

    def slope(self, h=1.4, both=False):
        """The nudge on a curve: the picture and P."""
        g, P = self.chart((-6.0, -2.3), 6.6, 4.4, (0, 4), (0, 4))

        def f(x):
            return .5 + .22 * x * x
        x = np.linspace(0, 4, 60)
        g.add(self.curve(P, x, f(x), AIR, 8))
        a, b = 1.8 - (h if both else 0), 1.8 + h
        d = VGroup(Line(P(a, f(a)), P(b, f(b)), color=LINE_, stroke_width=7), *[Dot(P(u, f(u)), radius=.13, color=LINE_) for u in (a, b)], Dot(P(1.8, f(1.8)), radius=.13, color=STATE_), self.span(P(1.8, .22), P(b, .22), WHITE, "$h", size=44, side=-1))
        if both:
            d.add(self.span(P(a, .22), P(1.8, .22), WHITE, "$h", size=44, side=-1))
        d.audit_ok = True
        return g, d

    def p_nudge_2(self, t):
        g, d = self.slope()
        self.show([FadeIn(g), FadeIn(d[3])], rt=.4)
        t.at("one small step to the side", FadeIn(d[2]), FadeIn(d[4]))
        t.at("divided by the step", FadeIn(d[0]), FadeIn(d[1]), FadeIn(tex(r"\frac{f(x+h) - f(x)}{h}", size=70, color=LINE_).move_to([3.9, .8, 0])))

    def p_nudge_3(self, t):
        self.show([], rt=.2)
        t.at("how large should h", FadeIn(tex(r"h = \;?", size=130, color=EST).move_to([0, .9, 0])))
        t.at("The smaller the better", FadeIn(T("smaller = better?", 0, -1.0, 54)))

    def hills(self):
        x = np.linspace(-6.4, 6.4, 120)
        y = -1.9 + 2.9 * np.exp(-((x - .2) / 2.6) ** 2)
        m = Polygon(*[[a, b, 0] for a, b in zip(x, y)], [6.4, -3.0, 0], [-6.4, -3.0, 0], stroke_width=0, fill_color="#3d5a3a", fill_opacity=1)
        l = VMobject(color="#c9b27a", stroke_width=9).set_points_as_corners([[a, b, 0] for a, b in zip(x, y)])
        g = VGroup(m, l)
        g.audit_ok = True
        return g, lambda a: np.array([a, -1.9 + 2.9 * np.exp(-((a - .2) / 2.6) ** 2), 0])

    def person(self, p, c=EST):
        return VGroup(Circle(.17, stroke_width=0, fill_color=c, fill_opacity=1).move_to(p + .85 * UP), Line(p + .68 * UP, p + .06 * UP, color=c, stroke_width=13))

    def p_nudge_4(self, t):
        g, q = self.hills()
        self.show([FadeIn(g)], rt=.4)
        t.at("on a mountain path", FadeIn(self.person(q(-2.2))))
        t.at("how steep it is", FadeIn(T("How steep, right here?", -3.3, 2.0, 42, EST)))
        t.at("about one metre", FadeIn(T("watch: ± 1 m", 4.3, 2.0, 46, RED)))

    def p_nudge_5(self, t):
        g, q = self.hills()
        a, b = q(-2.2), q(3.0)
        self.show([FadeIn(g), FadeIn(self.person(a))], rt=.4)
        t.at("one kilometre", FadeIn(self.person(b)), FadeIn(T("1 km", 3.2, 1.6, 48)))
        t.at("nothing to do with", FadeIn(Line(a + .1 * UP, b + .1 * UP, color=RED, stroke_width=8)), FadeIn(T("too large", -4.2, 1.9, 54, RED)))

    def p_nudge_6(self, t):
        self.show([], rt=.2)
        t.at("one single step", FadeIn(Line([-6, -1.6, 0], [-1.0, -.9, 0], color="#c9b27a", stroke_width=12)), FadeIn(self.person(np.array([-4.3, -1.3, 0]))), FadeIn(self.person(np.array([-2.7, -1.1, 0]), GREY_B)))
        t.at("ten centimetres higher", FadeIn(T("real: 0.1 m up", 3.1, 1.4, 48, GREEN)))
        t.at("wiggles by a metre", FadeIn(T("watch: ± 1 m", 3.1, .3, 48, RED)))
        t.at("The step was too small", FadeIn(T("too small", -3.4, 1.9, 54, RED)))

    def p_nudge_7(self, t):
        self.show([], rt=.2)
        t.at("called truncation error", FadeIn(T("truncation error", -3.4, 1.9, 48, AIR)), FadeIn(tex(r"\sim h", size=110, color=AIR).move_to([-3.4, .4, 0])), FadeIn(T("shrinks with h", -3.4, -1.4, 42)))
        t.at("This is round-off", FadeIn(T("round-off", 3.4, 1.9, 48, RED)))
        t.at("divided by h, so", FadeIn(tex(r"\sim \frac{\varepsilon}{h}", size=92, color=RED).move_to([3.4, .3, 0])), FadeIn(T("grows when h is small", 3.4, -1.4, 42)))

    def p_nudge_8(self, t):
        g, P = self.graph((1, 15), (0, 10), (), xname="", yname="error", o=(-5.0, -2.1), w=7.8, h=4.2)
        for a, s in ((3, "-3"), (8, "-8"), (15, "-15")):
            g.add(tex(f"10^{{{s}}}", size=44, color=GREY_B).move_to(P(a, 0) + .4 * DOWN))
        for a in (-2, -8):
            g.add(tex(f"10^{{{a}}}", size=44, color=GREY_B).move_to(P(1, a + 10) + .62 * LEFT))
        g.add(txt("step h", 34, GREY_B).move_to(P(11.4, 0) + .4 * DOWN))
        x, y = -np.log10(HS), np.log10(ERR) + 10
        n = int(ERR.argmin())
        self.show([FadeIn(g)], rt=.4)
        a, b = self.curve(P, x[:n + 1], y[:n + 1], AIR, 7), self.curve(P, x[n:], y[n:], RED, 7)
        b.audit_ok = True
        t.at("it goes down", FadeIn(a))
        t.at("it turns around", FadeIn(b), FadeIn(Dot(P(x[n], y[n]), radius=.15, color=GREEN)))
        t.at("thirty five times", FadeIn(T("smallest step:", 4.75, .9, 36, RED)), FadeIn(T("35 times worse", 4.75, .2, 36, RED)))

    def p_nudge_9(self, t):
        g, d = self.slope(1.3, True)
        self.show([FadeIn(g), FadeIn(d[3])], rt=.4)
        t.at("one step ahead, and one", FadeIn(d[1]), FadeIn(d[2]), FadeIn(d[4]), FadeIn(d[5]))
        t.at("divide by two h", FadeIn(d[0]), FadeIn(tex(r"\frac{f(x+h) - f(x-h)}{2h}", size=52, color=LINE_).move_to([4.0, 1.4, 0])))
        t.at("shrinks with the square", FadeIn(tex(r"\text{truncation} \sim h^2", size=66, color=AIR).move_to([4.0, -.3, 0])))
        t.at("ten times smaller", FadeIn(T("10 times smaller: 1/100", 3.9, -1.5, 36)))

    def p_nudge_10(self, t):
        self.show([], rt=.2)
        t.at("a best step too", FadeIn(T("best step for the central difference?", 0, 1.3, 50, EST)))
        t.at("in the notebook", FadeIn(self.card(["your notebook"], (0, -.7, 0), 5.0, 50, GREEN)))

    def p_nudge_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Too large", "too large: the curve bends away", AIR), ("Too small", "too small: round-off wins", RED), ("The best step", "best: the two errors in balance", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ 5 - modes
    def roll(self, real=False, line=True, tmax=150):
        g, P = self.graph((0, tmax), (19.5, 25.3), (20, 25), xname="time (s)", yname="speed (m/s)", o=(-5.4, -2.3), w=7.6, h=4.2)
        i = slice(0, int(tmax / DT), 40)
        g.add(DashedLine(P(0, 20), P(tmax, 20), color=GREY_B, stroke_width=4))
        c = VGroup()
        if line:
            c.add(self.curve(P, TC[i], STRAIGHT[i], LINE_, 8))
        if real:
            c.add(self.curve(P, TC[i], REAL[i], AIR, 6))
        return g, P, c

    def p_modes_1(self, t):
        self.show([FadeIn(self.matA((-2.4, .2), names=False)), FadeIn(tex("A =", size=84).move_to([-5.85, .2, 0]))], rt=.4)
        t.at("so there's no input", FadeIn(tex(r"\delta u = 0", size=88, color=IN_).move_to([3.6, 1.4, 0])))
        t.at("five metres per second", FadeIn(tex(r"\delta v = 5", size=88, color=STATE_).move_to([3.6, .1, 0])))
        t.at("What happens now", FadeIn(T("And now?", 3.6, -1.4, 54, EST)))

    def p_modes_2(self, t):
        g, P, c = self.roll()
        self.show([FadeIn(g)], rt=.4)
        t.at("it loses two percent", FadeIn(T("2 % of the rest", 4.4, 1.4, 44)), FadeIn(T("each second", 4.4, .7, 44)))
        t.at("it's fast at the beginning", FadeIn(c))
        t.at("After fifty seconds", FadeIn(DashedLine(P(50, 19.5), P(50, STRAIGHT[_i]), color=GREEN, stroke_width=5)), FadeIn(Dot(P(50, STRAIGHT[_i]), radius=.14, color=GREEN)), FadeIn(T("50 s: 37 % left", 4.4, -.8, 44, GREEN)))

    def p_modes_3(self, t):
        self.show([], rt=.2)
        t.at("e to the lambda", FadeIn(tex(r"e^{\lambda t}", size=170, color=SLOW).move_to([-3.6, .9, 0])))
        t.at("lambda is minus", FadeIn(tex(r"\lambda = -0.02", size=90).move_to([2.8, 1.5, 0])))
        t.at("One divided by zero", FadeIn(tex(r"\frac{1}{0.02} = 50\ \text{s}", size=90, color=GREEN).move_to([2.8, -.5, 0])))

    def p_modes_4(self, t):
        self.show([], rt=.2)
        t.at("it also has two lambdas", FadeIn(tex(r"\lambda_1 = -0.02", size=84, color=SLOW).move_to([-3.4, 2.0, 0])), FadeIn(tex(r"\lambda_2 = -2", size=84, color=FAST).move_to([3.4, 2.0, 0])))
        t.at("That's the engine", FadeIn(self.expo((1.7, -1.4), -2, 3.6, 2.4, 6, FAST)))
        t.at("a slow part and a fast", FadeIn(self.expo((-5.2, -1.4), -.02, 3.6, 2.4, 6, SLOW)), FadeIn(T("slow", -3.4, -2.0, 44, SLOW)), FadeIn(T("fast", 3.5, -2.0, 44, FAST)))
        t.at("called a mode", FadeIn(T("mode", 0, -.2, 54, EST)))

    def p_modes_5(self, t):
        m = self.matA((-2.4, .2), names=False)
        self.show([FadeIn(m), FadeIn(tex("A =", size=84).move_to([-5.85, .2, 0]))], rt=.4)
        t.at("the eigenvalues of A", FadeIn(T("eigenvalues of A", 3.6, 1.6, 50, EST)))
        t.at("one corner of the matrix", FadeIn(Circle(.42, color=GREY_B, stroke_width=6).move_to([-3.55, -.43, 0])))
        t.at("on the diagonal", *[FadeIn(Ellipse(width=2.1, height=1.05, color=c, stroke_width=7).move_to(p)) for c, p in ((SLOW, [-3.55, .82, 0]), (FAST, [-1.25, -.43, 0]))])
        t.at("the computer finds them", FadeIn(self.mono("eigvals(A)", 3.6, .1, 48, GREEN)))

    def p_modes_6(self, t):
        g, P, c = self.roll(True)
        self.show([FadeIn(g)], rt=.4)
        t.at("the real car roll", FadeIn(c))
        t.at("the straight model says", FadeIn(DashedLine(P(50, 19.5), P(50, STRAIGHT[_i]), color=GREY_B, stroke_width=5)), FadeIn(T("line: 21.8 m/s", 4.4, 1.3, 46, LINE_)))
        t.at("The real one says", FadeIn(T("real: 21.7 m/s", 4.4, .4, 46, AIR)))

    def p_modes_7(self, t):
        self.show([], rt=.2)
        t.at("Both lambdas were", FadeIn(tex(r"\lambda < 0:\ \text{calms down}", size=80, color=GREEN).move_to([0, 1.2, 0])))
        t.at("one of them is positive", FadeIn(tex(r"\lambda > 0:\ \text{?}", size=100, color=RED).move_to([0, -.7, 0])))

    def p_modes_8(self, t):
        g, P = self.graph((0, 5), (0, 1.05), (), xname="time", o=(-6.0, -2.3), w=6.0, h=4.4)
        x = np.linspace(0, 5, 80)
        self.show([FadeIn(g)], rt=.4)
        t.at("the exponential grows", FadeIn(self.curve(P, x, .01 * np.exp(.92 * x), RED, 8)))
        b, o = self.broom((3.1, -1.9), 2, .95), np.array([3.1, -1.9, 0])
        t.at("the broom on your hand", FadeIn(self.hand((3.1, -1.9), .95)), FadeIn(b))
        t.at("it still falls", Rotate(b, -50 * D, about_point=o, rate_func=lambda u: u ** 3), rt=1.6)

    def p_modes_9(self, t):
        self.show([FadeIn(tex(r"\lambda = \sigma \pm j\,\omega", size=110).move_to([0, 2.0, 0]))], rt=.4)
        t.at("the thing swings", FadeIn(self.expo((-5.8, -2.4), -.22, 5.0, 3.0, 12, GREEN, 2.2)))
        t.at("says how fast it swings", FadeIn(T("imaginary part: how fast", 3.2, .4, 40, IN_)))
        t.at("smaller or larger", FadeIn(T("real part: dies or grows", 3.2, -.6, 40, GREEN)))

    def p_modes_10(self, t):
        g, P = self.smap_((-1.7, -.35), 1.4, (-3.0, 2.0), 1.75)
        self.show([FadeIn(g[2:])], rt=.4)
        t.at("Each lambda is a cross", FadeIn(self.x_(P(-1 + 1j))), FadeIn(self.x_(P(-1 - 1j))), FadeIn(self.x_(P(-2.2))))
        t.at("on the left side", FadeIn(g[0]), FadeIn(T("dies out", 0, 0, 38, GREEN).move_to(P(-2.2 - 1.45j))))
        t.at("asymptotically stable", FadeIn(T("all on the left:", 4.2, 1.5, 40, GREEN)), FadeIn(T("asymptotically", 4.2, .85, 40, GREEN)), FadeIn(T("stable", 4.2, .25, 40, GREEN)))
        t.at("A single cross", FadeIn(g[1]), FadeIn(self.x_(P(.9), RED)), FadeIn(T("one on the right:", 4.2, -.9, 40, RED)), FadeIn(T("it falls over", 4.2, -1.55, 40, RED)))

    def p_modes_11(self, t):
        g, P = self.smap_((-2.4, -.35), 1.4, (-2.4, 2.0), 1.75)
        self.show([FadeIn(g)], rt=.4)
        t.at("on the line in the middle", FadeIn(self.x_(P(1j))), FadeIn(self.x_(P(-1j))), FadeIn(self.x_(P(0))))
        t.at("good enough", FadeIn(T("good enough?", 3.7, .4, 54, EST)))

    def p_modes_12(self, t):
        self.show([], rt=.2)
        t.at("it swings forever", FadeIn(self.expo((-6.0, .2), 0, 4.0, 1.9, 12, EST, 2.0)), FadeIn(T("at best: forever", -4.0, -.3, 42, EST)))
        s, o = self.camsat((.9, -.6), 0, 2.4, 5.2), np.array([.9, -.6, 0])
        t.at("a satellite that turns", FadeIn(s))
        t.at("Both of its lambdas", FadeIn(tex(r"\lambda = 0,\ 0", size=80, color=RED).move_to([-4.0, -1.7, 0])))
        t.at("the angle grows", Rotate(s, 35 * D, about_point=o, rate_func=linear), rt=2.4)

    def p_modes_13(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Each eigenvalue", "one eigenvalue of A = one mode", EST), ("A negative real part", "negative real part: it dies out", GREEN), ("a positive one", "positive real part: it grows", RED), ("if all of them", "stable: all on the left side", WHITE)], 0, 1.7, 1.15, 48)

    # ============================================================ 6 - clock
    def p_clock_1(self, t):
        self.show([], rt=.2)
        t.at("time that flows", FadeIn(Line([-5.8, 1.5, 0], [5.8, 1.5, 0], color=SLOW, stroke_width=8)), FadeIn(T("time flows", -4.4, 2.1, 42, SLOW)))
        t.at("It works in steps", FadeIn(VGroup(*[Dot([x, -.3, 0], radius=.14, color=IN_) for x in np.linspace(-5.6, 5.6, 9)])), FadeIn(T("time in steps", -4.2, .3, 42, IN_)))
        t.at("It reads the sensors", FadeIn(T("read, calculate, command, wait", 0, -1.5, 48)))

    def bounces(self, n=5):
        """Heights of a ball after each bounce."""
        x, g = -5.6, VGroup()
        for k in range(n):
            h, w = 3.6 * .5 ** k, 2.9 * .5 ** (k / 2)
            u = np.linspace(-1, 1, 40) if k else np.linspace(0, 1, 20)
            g.add(VMobject(color=GREY_B, stroke_width=5).set_points_as_corners([[x + (w / 2 if k else 0) + w / 2 * a, -2.0 + h * (1 - a * a), 0] for a in u]))
            g.add(self.ball(x + (w / 2 if k else 0), -2.0 + h))
            x += w if k else w / 2
        g.audit_ok = True
        return g

    def p_clock_2(self, t):
        b = self.bounces()
        self.show([FadeIn(Line([-6.2, -2.2, 0], [4.4, -2.2, 0], color=GREY_B, stroke_width=7)), FadeIn(b[1])], rt=.4)
        t.at("only half of the height", FadeIn(b[0]), FadeIn(b[2:]))
        t.at("One metre, then fifty", FadeIn(T("1 m, 0.5 m, 0.25 m", 2.6, 1.6, 48, IN_)))
        t.at("we multiply by one half", FadeIn(T("each round: × ½", 2.6, .4, 48, GREEN)))

    def p_clock_3(self, t):
        self.show([], rt=.2)
        t.at("The next state is", FadeIn(tex(r"\mathbf x_{k+1} = A_d\, \mathbf x_k", size=110).move_to([0, 1.4, 0])))
        t.at("After ten rounds", FadeIn(tex(r"\mathbf x_{10} = A_d^{10}\, \mathbf x_0", size=100, color=IN_).move_to([0, -.3, 0])))
        t.at("It's a power", FadeIn(T("a power, not an exponential", 0, -1.9, 46, IN_)))

    def p_clock_4(self, t):
        self.show([FadeIn(Line([-6.2, -2.2, 0], [4.4, -2.2, 0], color=GREY_B, stroke_width=7)), FadeIn(self.bounces())], rt=.4)
        t.at("plus one half", FadeIn(tex(r"\lambda = +\tfrac12", size=100, color=IN_).move_to([2.9, 1.7, 0])))
        t.at("higher and higher", FadeIn(T("higher and higher?", 2.9, .3, 48, EST)))

    def p_clock_5(self, t):
        self.show([FadeIn(tex(r"\lambda = +\tfrac12", size=90, color=IN_).move_to([0, 2.0, 0]))], rt=.4)
        t.at("In flowing time", FadeIn(self.expo((-5.6, -1.7), .5, 4.2, 2.6, 4.4, RED, 0, .1)), FadeIn(T("flowing: grows", -3.5, -2.3, 46, RED)))
        g, P = self.chart((1.5, -1.7), 4.2, 2.6, (0, 5.4), (0, 1))
        g.add(*[Dot(P(k + .3, .5 ** k), radius=.13, color=GREEN) for k in range(6)])
        t.at("In steps, one half", FadeIn(g), FadeIn(T("steps: shrinks", 3.6, -2.3, 46, GREEN)))

    def p_clock_6(self, t):
        g, P = self.disc((-2.9, -.3), 1.75, False)
        self.show([FadeIn(g[:2])], rt=.4)
        z = .55 + .5j
        t.at("its distance from zero", FadeIn(self.x_(P(z))), FadeIn(Line(P(0), P(z), color=EST, stroke_width=6)))
        d = Circle(1.75, stroke_width=0, fill_color=GREEN, fill_opacity=.25).move_to(P(0))
        t.at("the inside of a circle", FadeIn(d), FadeIn(g[2:]), FadeIn(tex(r"|\lambda| < 1", size=110, color=GREEN).move_to([3.5, .4, 0])))

    def two_maps(self):
        a, P = self.smap_((-3.4, -.2), 1.5, (-1.9, 1.1), 1.4, names=False)
        b, Q = self.disc((3.6, -.2), 1.5)
        return a, P, b, Q

    def p_clock_7(self, t):
        a, P, b, Q = self.two_maps()
        self.show([FadeIn(a), FadeIn(b)], rt=.4)
        t.at("minus one and zero", FadeIn(self.x_(P(-1), GREEN)), FadeIn(self.x_(P(0), EST)), FadeIn(T("−1 and 0", -3.7, -2.65, 44)))
        t.at("a step every tenth", FadeIn(T("step 0.1 s", .1, 1.9, 40, IN_)), FadeIn(arrow2([-.8, 1.2, 0], [1.0, 1.2, 0], IN_)))
        t.at("zero point nine zero", FadeIn(Dot(Q(np.exp(-.1)), radius=.075, color=GREEN)), FadeIn(Dot(Q(1), radius=.075, color=EST)), FadeIn(T("0.90 and 1", 3.6, -2.65, 44)))

    def p_clock_8(self, t):
        a, P, b, Q = self.two_maps()
        self.show([FadeIn(a), FadeIn(b)], rt=.4)
        t.at("The factor is", FadeIn(tex(r"e^{\lambda\,\Delta t}", size=84, color=IN_).move_to([.15, 1.9, 0])), FadeIn(arrow2([-.8, 1.2, 0], [1.0, 1.2, 0], IN_)))
        t.at("on the left side", FadeIn(T("left side", -3.7, -2.65, 44, GREEN)))
        t.at("inside the circle", FadeIn(T("inside", 3.6, -2.65, 44, GREEN)))
        t.at("the edge becomes", FadeIn(Line(P(-1.4j), P(1.4j), color=EST, stroke_width=11)), FadeIn(Circle(1.5, color=EST, stroke_width=11).move_to(Q(0))))

    def p_clock_9(self, t):
        self.show([], rt=.2)
        t.at("your program calls", FadeIn(T("“unstable”, but it calms down?", 0, 1.4, 52, RED)))
        t.at("from the wrong world", FadeIn(T("Which test did you use?", 0, -.2, 54, GREEN)))

    def p_clock_10(self, t):
        self.show([], rt=.2)
        t.at("In flowing time", FadeIn(tex(r"\operatorname{Re}\lambda < 0", size=100, color=SLOW).move_to([-3.4, .7, 0])), FadeIn(T("flowing time", -3.4, 2.0, 48, SLOW)))
        t.at("In steps, all distances", FadeIn(tex(r"|\lambda| < 1", size=100, color=IN_).move_to([3.4, .7, 0])), FadeIn(T("in steps", 3.4, 2.0, 48, IN_)))
        t.at("which world", FadeIn(T("Which world are you in?", 0, -1.4, 54, EST)))

    # ============================================================ 7 - scale
    def p_scale_1(self, t):
        o = (-3.0, -1.0)
        d = self.dial(o, 0, 1.15)
        self.show([FadeIn(Line([-6.3, -2.75, 0], [6.3, -2.75, 0], color="#8a5a2b", stroke_width=14))], rt=.4)
        t.at("an old scale", FadeIn(d))
        b = VGroup(*self.dial(o, 0, 1.15, "flour")[-2:])
        p = d[-1]
        t.at("You put a bag of flour", FadeIn(b))
        y = second_order(.25, 2, np.linspace(0, 3.6, 400))

        def f(m, u):
            m.become(self.pointer(o, .25 * float(np.interp(u, np.linspace(0, 1, 400), y)), 1.15))
        t.at("The pointer jumps up", UpdateFromAlphaFunc(p, f), rt=3.0)
        t.at("then it stops", FadeIn(T("up, swing, stop", 3.2, .4, 52, OUT_)))

    def p_scale_2(self, t):
        self.show([FadeIn(self.dial((-4.4, -1.0), .25, 1.0, "flour"))], rt=.4)
        t.at("is the input", FadeIn(T("push u: input", 1.9, 2.1, 46, IN_)))
        t.at("The pointer is the output", FadeIn(T("pointer y: output", 1.9, 1.3, 46, OUT_)))
        t.at("The mass is one", FadeIn(T("mass 1, friction 1, spring 4", 1.9, .2, 42)))
        t.at("Then the acceleration", FadeIn(tex(r"\ddot y + \dot y + 4\,y = u", size=100).move_to([1.9, -1.3, 0])))

    def p_scale_3(self, t):
        self.show([FadeIn(self.block("linear", (0, .3), WHITE, 3.0, 1.9, 50))], rt=.4)
        t.at("e to the s t", FadeIn(tex(r"e^{st}", size=130, color=IN_).move_to([-4.9, .3, 0])), FadeIn(arrow2([-3.6, .3, 0], [-1.7, .3, 0], IN_)))
        t.at("the same exponential comes", FadeIn(tex(r"G\, e^{st}", size=130, color=OUT_).move_to([5.0, .3, 0])), FadeIn(arrow2([1.7, .3, 0], [3.4, .3, 0], OUT_)))
        t.at("larger or smaller", FadeIn(T("same shape, other size", 0, -1.9, 50)))

    def p_scale_4(self, t):
        g = Rectangle(width=.7, height=4.4, color=WHITE, fill_color="#a33", fill_opacity=.5, stroke_width=4).move_to([0, -.2, 0])
        self.show([FadeIn(g)], rt=.4)
        t.at("You send in red light", FadeIn(arrow2([-5.6, -.2, 0], [-.6, -.2, 0], RED, sw=26, tip=.5)))
        t.at("red light comes out", FadeIn(arrow2([.6, -.2, 0], [5.6, -.2, 0], RED, sw=11)))
        t.at("one number is enough", FadeIn(T("one number per colour", 3.7, 1.4, 38)))

    def p_scale_5(self, t):
        self.show([], rt=.2)
        t.at("the transfer function", FadeIn(T("transfer function", 0, 2.0, 54, EST)))
        t.at("We write G", FadeIn(tex(r"G(s)", size=160, color=EST).move_to([0, .3, 0])))
        t.at("which exponential", FadeIn(T("s: which one goes in", -3.4, -1.7, 40, IN_)))
        t.at("how much of it", FadeIn(T("G: how much comes out", 3.4, -1.7, 40, OUT_)))

    def p_scale_6(self, t):
        self.show([FadeIn(tex(r"\ddot y + \dot y + 4\,y = u", size=88).move_to([0, 2.0, 0]))], rt=.4)
        t.at("the same thing, times s", FadeIn(tex(r"\frac{d}{dt}\, e^{st} = s\, e^{st}", size=76, color=IN_).move_to([0, .4, 0])))
        t.at("So the speed is", FadeIn(tex(r"\dot y \to s\,y", size=84).move_to([-3.2, -1.2, 0])))
        t.at("The acceleration is", FadeIn(tex(r"\ddot y \to s^2 y", size=84).move_to([3.2, -1.2, 0])))

    def p_scale_7(self, t):
        self.show([], rt=.2)
        t.at("So s squared", FadeIn(tex(r"(s^2 + s + 4)\; y = u", size=100).move_to([0, 1.8, 0])))
        t.at("G is one, divided", FadeIn(tex(r"G(s) = \frac{1}{s^2 + s + 4}", size=108, color=EST).move_to([0, -.8, 0])))

    def p_scale_8(self, t):
        self.show([], rt=.2)
        t.at("there's a formula", FadeIn(tex(r"G(s) = C\,(sI - A)^{-1} B + D", size=92).move_to([0, .9, 0])))
        t.at("In the notebook", FadeIn(self.card(["notebook: ss_to_tf"], (0, -1.3, 0), 6.0, 46, GREEN)))

    def p_scale_9(self, t):
        q = tex(r"G(s) = \frac{1}{s^2 + s + 4}", size=120).move_to([0, .9, 0])
        self.show([FadeIn(q)], rt=.4)
        t.at("makes the bottom zero", FadeIn(tex(r"s^2 + s + 4 = 0 \;\; ?", size=88, color=RED).move_to([0, -1.4, 0])))

    def pole_map(self, o=(-2.7, -.35), k=1.05, y=2.35, x=(-2.6, 1.5)):
        g, P = self.smap_(o, k, x, y)
        return g, P, VGroup(*[self.x_(P(z)) for z in POLES])

    def p_scale_10(self, t):
        g, P, c = self.pole_map()
        self.show([FadeIn(g)], rt=.4)
        t.at("called a pole", FadeIn(T("poles", 3.5, 2.0, 54, EST)))
        t.at("The real part is", FadeIn(c), FadeIn(tex(r"-\tfrac12 \pm 1.94\, j", size=96, color=EST).move_to([3.5, .8, 0])))
        t.at("the eigenvalues of A", FadeIn(tex(r"A = \begin{bmatrix} -1 & -4 \\ 1 & 0 \end{bmatrix}", size=72).move_to([3.5, -.8, 0])))
        t.at("the same two numbers", FadeIn(T("eigenvalues = poles", 3.5, -2.2, 44, GREEN)))

    def p_scale_11(self, t):
        g, P, c = self.pole_map()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("an answer without pushing", FadeIn(T("answer without a push", 3.5, 1.5, 42)))
        t.at("what a mode is", FadeIn(T("= mode", 3.5, .8, 50, EST)))
        t.at("this scale swings", FadeIn(self.expo((1.6, -2.4), -.5, 3.8, 2.3, 9, OUT_, 1.94)))

    def p_scale_12(self, t):
        self.show([FadeIn(self.dial((-4.2, -.9), .25, 1.05, "flour"))], rt=.4)
        t.at("Take s equals zero", FadeIn(tex(r"s = 0:\ \ e^{0} = 1", size=84, color=IN_).move_to([2.4, 1.7, 0])))
        t.at("Put zero into G", FadeIn(tex(r"G(0) = \frac{1}{0 + 0 + 4} = \frac14", size=74, color=OUT_).move_to([2.4, -.1, 0])))
        t.at("the pointer stops", FadeIn(T("the final value", 2.4, -1.8, 48, OUT_)))

    def p_scale_13(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The transfer function says", "G(s): how much comes out", EST), ("Its poles are", "poles = eigenvalues of A", WHITE), ("G at zero is", "stable: G(0) = final value", OUT_)], 0, 1.3, 1.3, 52)

    # ============================================================ 8 - step
    def p_step_1(self, t):
        g, P = self.graph((-1, 6), (0, 1.6), (), xname="time", o=(-6.0, -1.9), w=5.4, h=3.6)
        q, Q = self.graph((-1, 6), (0, 1.6), (), xname="time", o=(1.0, -1.9), w=5.4, h=3.6)
        self.show([FadeIn(g)], rt=.4)
        t.at("called a step", FadeIn(VMobject(color=IN_, stroke_width=9).set_points_as_corners([P(-1, 0), P(0, 0), P(0, 1), P(6, 1)])), FadeIn(T("step", -3.4, 2.2, 50, IN_)))
        x = np.linspace(0, 6, 200)
        t.at("the step response", FadeIn(q), FadeIn(VMobject(color=OUT_, stroke_width=9).set_points_as_corners([Q(-1, 0)] + [Q(a, b) for a, b in zip(x, second_order(.25, 2, x))])), FadeIn(T("step response", 3.7, 2.2, 50, OUT_)))

    def p_step_2(self, t):
        o = np.array([-4.6, -1.2, 0])
        s = self.camsat(o, 0)
        self.show([FadeIn(s)], rt=.4)
        m = Dot(o + 6.8 * np.array([np.cos(.4), np.sin(.4), 0]), radius=.2, color=GREEN)
        t.at("to a new target", FadeIn(m))
        a = .4 / D
        x, y = np.linspace(0, 1, 300), second_order(.25, 2, np.linspace(0, 9, 300))
        s.last = 0.0

        def f(mob, u):
            v = a * float(np.interp(u, x, y))
            mob.rotate((v - mob.last) * D, about_point=o)
            mob.last = v
        t.at("while it's still swinging", UpdateFromAlphaFunc(s, f), rt=3.4)
        t.at("how long do I have", FadeIn(T("How long do I have to wait?", 1.6, -2.5, 46, EST)))

    def p_step_3(self, t):
        g, P = self.step_plot(tmax=5, yt=((1, "100%"), (.9, ""), (.1, "10%")))
        a, b = TS[np.argmax(YS > .1)], TS[np.argmax(YS > .9)]
        self.show([FadeIn(g)], rt=.4)
        t.at("The first is rise time", FadeIn(T("rise time", 4.9, 1.6, 50, IN_)))
        t.at("from ten percent", *[FadeIn(DashedLine(P(0, v), P(u, v), color=IN_, stroke_width=5)) for u, v in ((a, .1), (b, .9))], *[FadeIn(Dot(P(u, v), radius=.12, color=IN_)) for u, v in ((a, .1), (b, .9))])
        t.at("about six tenths", FadeIn(self.zone(P, a, b, 0, 1.6, IN_, .3)), FadeIn(T("0.6 s", 4.9, .7, 60, IN_)))

    def p_step_4(self, t):
        self.show([FadeIn(self.dial((-3.0, -.9), .25, 1.15, "flour"))], rt=.4)
        t.at("after one second", FadeIn(T("Read it after 1 s?", 3.0, .4, 54, EST)))

    def p_step_5(self, t):
        g, P = self.step_plot(tmax=7)
        self.show([FadeIn(g)], rt=.4)
        t.at("goes past the right value", FadeIn(Dot(P(FIRST, 1), radius=.16, color=EST)), FadeIn(T("right value,", 4.6, 1.6, 36, EST)), FadeIn(T("but still moving", 4.6, 1.0, 36, EST)))
        t.at("too much flour", FadeIn(T("too much", 0, 0, 40, RED).move_to(P(2.9, 1.42))))
        t.at("too little", FadeIn(T("too little", 0, 0, 40, SLOW).move_to(P(3.6, .55))))

    def p_step_6(self, t):
        g, P = self.step_plot(tmax=7)
        i = YS.argmax()
        self.show([FadeIn(g)], rt=.4)
        t.at("overshoot", FadeIn(T("overshoot", 4.9, 1.6, 50, RED)))
        t.at("above the final value", FadeIn(Line(P(TS[i], 1), P(TS[i], YS[i]), color=RED, stroke_width=11)))
        t.at("in percent", FadeIn(T("in percent of", 4.6, .7, 36)), FadeIn(T("the final value", 4.6, .1, 36)))
        t.at("a robot arm stops", FadeIn(Line([5.9, -.9, 0], [5.9, -2.5, 0], color=AIR, stroke_width=14)), FadeIn(arrow2([4.0, -1.7, 0], [5.6, -1.7, 0], GREY_A, sw=16)))

    def p_step_7(self, t):
        g, P = self.step_plot(tmax=10)
        self.show([FadeIn(g)], rt=.4)
        t.at("settling time", FadeIn(T("settling time", 4.6, 1.6, 44, GREEN)))
        t.at("a narrow band", FadeIn(self.zone(P, 0, 10, .98, 1.02, GREEN, .6)), FadeIn(T("± 2 %", 4.9, .8, 46, GREEN)))
        t.at("about seven seconds", FadeIn(DashedLine(P(SETTLE, 0), P(SETTLE, 1.5), color=GREEN, stroke_width=6)), FadeIn(T("7 s", 4.9, -.2, 64, GREEN)))

    def p_step_8(self, t):
        g, P = self.step_plot(tmax=10)
        x = np.sign(np.abs(YS - 1) - .02)
        hit = [j for j in np.where(np.diff(x) < 0)[0] if TS[j] < SETTLE - .2]
        assert len(hit) >= 3
        self.show([FadeIn(g), FadeIn(self.zone(P, 0, 10, .98, 1.02, GREEN, .6))], rt=.4)
        t.at("It must stay inside", FadeIn(T("must stay", 4.9, 1.6, 50, GREEN)))
        t.at("many times before", *[FadeIn(Dot(P(TS[j], YS[j]), radius=.13, color=RED)) for j in hit], FadeIn(T("not yet!", 4.9, .7, 46, RED)))

    def p_step_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Rise time says", "rise time: how fast it gets there", IN_), ("Overshoot says", "overshoot: how far past", RED), ("settling time says", "settling time: when it stays", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ 9 - dials
    def p_dials_1(self, t):
        self.show([FadeIn(self.dial((-4.7, -.6), .25, .85, None))], rt=.4)
        t.at("A car on its springs", FadeIn(self.side_car((-.2, -1.6), 1.2)))
        t.at("a heavy door", FadeIn(self.door(3.9, 50)))
        t.at("the same kind of equation", FadeIn(T("one kind of equation", 0, 2.0, 52, EST)))

    def p_dials_2(self, t):
        self.show([FadeIn(tex(r"G(s) = \frac{\omega_n^2}{s^2 + 2\,\zeta\,\omega_n\, s + \omega_n^2}", size=84).move_to([0, 1.35, 0]))], rt=.4)
        t.at("omega n, the natural", FadeIn(tex(r"\omega_n", size=100, color=IN_).move_to([-4.8, -.9, 0])), FadeIn(T("natural frequency: how fast", 1.0, -.9, 46, IN_)))
        t.at("The second is zeta", FadeIn(tex(r"\zeta", size=100, color=EST).move_to([-4.8, -2.1, 0])), FadeIn(T("damping ratio: how much friction", 1.0, -2.1, 46, EST)))

    def p_dials_3(self, t):
        self.show([FadeIn(tex(r"s^2 + 1\,s + 4", size=84).move_to([-3.6, 1.9, 0])), FadeIn(tex(r"s^2 + 2\zeta\omega_n\, s + \omega_n^2", size=76).move_to([3.0, 1.9, 0]))], rt=.4)
        t.at("the last number is", FadeIn(tex(r"\omega_n^2 = 4", size=88).move_to([-3.3, .4, 0])))
        t.at("so omega n is two", FadeIn(tex(r"\omega_n = 2", size=96, color=IN_).move_to([3.0, .4, 0])))
        t.at("The number in the middle", FadeIn(tex(r"2\,\zeta \cdot 2 = 1", size=88).move_to([-3.3, -1.3, 0])))
        t.at("So zeta is one", FadeIn(tex(r"\zeta = \tfrac14", size=96, color=EST).move_to([3.0, -1.3, 0])))

    def fam(self, zs, o=(-6.0, -2.4), w=8.0, h=4.4, tmax=14):
        g, P = self.graph((0, tmax), (0, 2.1), (), xname="time", o=o, w=w, h=h)
        g.add(DashedLine(P(0, 1), P(tmax, 1), color=GREY_B, stroke_width=4))
        return g, P, [self.resp(P, z, 1, tmax, c) for z, c in zs]

    def p_dials_4(self, t):
        g, P, c = self.fam(((0, RED), (.2, IN_), (1, GREEN), (2.2, SLOW)), tmax=16)
        self.show([FadeIn(g)], rt=.4)
        for cue, m, s, y, col in (("If zeta is zero", 0, "0: forever", 1.7, RED), ("If zeta is small", 1, "small: swings a bit", .8, IN_), ("If zeta is one", 2, "1: simply closes", -.1, GREEN), ("if zeta is even larger", 3, "large: creeps", -1.0, SLOW)):
            t.at(cue, FadeIn(c[m]), FadeIn(T(s, 4.45, y, 36, col)))

    def p_dials_5(self, t):
        g, P = self.step_plot(tmax=7)
        self.show([FadeIn(g)], rt=.4)
        t.at("make omega n twice", FadeIn(tex(r"\omega_n:\ 2 \to 4", size=70, color=IN_).move_to([4.5, 1.5, 0])))
        t.at("further past", FadeIn(T("further past?", 4.5, -.4, 44, EST)))

    def p_dials_6(self, t):
        g, P = self.step_plot(tmax=7)
        self.show([FadeIn(g)], rt=.4)
        t.at("exactly the same", FadeIn(self.resp(P, .25, 4, 7, IN_)))
        t.at("half the time", FadeIn(T("half the time", 4.5, 1.6, 44, IN_)))
        t.at("So omega n is the speed", FadeIn(tex(r"\omega_n:\ \text{speed}", size=68, color=IN_).move_to([4.5, -.5, 0])))
        t.at("zeta is the shape", FadeIn(tex(r"\zeta:\ \text{shape}", size=68, color=EST).move_to([4.5, -1.5, 0])))

    def p_dials_7(self, t):
        self.show([], rt=.2)
        t.at("depends only on zeta", FadeIn(tex(r"\text{overshoot} = \;?\,(\zeta)", size=100, color=EST).move_to([0, 1.1, 0])))
        t.at("one of your two derivations", FadeIn(self.card(["your derivation D2"], (0, -1.0, 0), 6.0, 50, GREEN)))

    def p_dials_8(self, t):
        g, P, c = self.pole_map((-2.2, -.35), 1.05, 2.35, (-2.6, 1.3))
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        z = POLES[np.argmax(POLES.imag)]
        t.at("The distance of the poles", FadeIn(Line(P(0), P(z), color=IN_, stroke_width=8)), FadeIn(tex(r"\text{distance} = \omega_n", size=70, color=IN_).move_to([3.7, 1.6, 0])))
        b = np.angle(z)
        t.at("zeta is the angle", FadeIn(Arc(radius=.75, start_angle=b, angle=PI - b, arc_center=P(0), color=EST, stroke_width=8)), FadeIn(tex(r"\text{angle: } \zeta", size=70, color=EST).move_to([3.7, .4, 0])))
        t.at("there's little damping", FadeIn(T("near the line: swings", 3.7, -1.0, 40, RED)))
        t.at("there's more", FadeIn(self.x_(P(-1.9 + .62j), GREEN)), FadeIn(self.x_(P(-1.9 - .62j), GREEN)), FadeIn(T("near the axis: damped", 3.7, -1.8, 40, GREEN)))

    def p_dials_9(self, t):
        self.show([], rt=.2)
        t.at("It's about four", FadeIn(tex(r"T_s \approx \frac{4}{\zeta\,\omega_n}", size=120).move_to([-3.3, .6, 0])))
        t.at("four divided by one half", FadeIn(tex(r"\frac{4}{0.5} = 8\ \text{s}", size=100, color=IN_).move_to([3.4, 1.3, 0])))
        t.at("we measured seven", FadeIn(T("measured: 7 s", 3.4, -.5, 50, OUT_)))
        t.at("a first guess", FadeIn(T("a first guess, no more", 0, -2.1, 50, EST)))

    def p_dials_10(self, t):
        g, P = self.smap_((1.6, -.2), 2.6, (-2.6, .55), .75, names=False)
        self.show([FadeIn(g)], rt=.4)
        t.at("closest to the vertical", FadeIn(self.x_(P(-.02), SLOW)), FadeIn(T("slow: decides", 0, 0, 44, SLOW).move_to(P(-.8 + .5j))))
        t.at("The engine was done", FadeIn(self.x_(P(-2), FAST)), FadeIn(T("engine", 0, 0, 44, FAST).move_to(P(-2 - .4j))))
        t.at("Measure the curve", FadeIn(T("measure the curve", 0, -2.65, 46, GREEN)))

    def p_dials_11(self, t):
        self.show([], rt=.2)
        t.at("Zeta sets the shape", FadeIn(tex(r"\zeta:\ \text{the shape}", size=88, color=EST).move_to([-3.2, 1.4, 0])))
        t.at("omega n sets the speed", FadeIn(tex(r"\omega_n:\ \text{the speed}", size=88, color=IN_).move_to([3.2, 1.4, 0])))
        t.at("The overshoot depends", FadeIn(tex(r"\text{overshoot: only } \zeta", size=80).move_to([0, -.2, 0])))
        t.at("the curve itself", FadeIn(T("measure the curve itself", 0, -1.8, 50, GREEN)))

    # ============================================================ recap
    def p_recap_1(self, t):
        g, P = self.force((-6.0, -2.3), 5.8, 4.2)
        self.show([FadeIn(g)], rt=.4)
        t.at("the line that touches", FadeIn(self.tangent(P)), FadeIn(Dot(P(20, 200), radius=.15, color=STATE_)))
        t.at("That gave you A", FadeIn(tex(r"\delta\dot{\mathbf x} = A\,\delta\mathbf x + B\,\delta\mathbf u", size=64).move_to([3.7, .9, 0])))
        t.at("near its point", FadeIn(T("only near its point", 3.7, -.6, 44, GREEN)))

    def p_recap_2(self, t):
        a, P, b, Q = self.two_maps()
        self.show([], rt=.2)
        t.at("on the left side", FadeIn(a), FadeIn(T("flowing time", -3.7, 2.25, 38)))
        t.at("inside the circle", FadeIn(b), FadeIn(T("in steps", 3.6, 2.25, 38)))
        t.at("small, but not too", FadeIn(T("step h: small, but not too small", 0, -2.75, 42, IN_)))

    def p_recap_3(self, t):
        g, P = self.step_plot((-6.0, -2.3), 6.2, 4.2, 8)
        self.show([FadeIn(tex(r"G(s)", size=120, color=EST).move_to([3.6, 1.6, 0]))], rt=.4)
        t.at("Its poles are the same", FadeIn(T("poles = eigenvalues", 3.6, .4, 44)))
        t.at("with a step, you see", FadeIn(g))
        t.at("how fast, how far past", FadeIn(T("how fast, how far,", 3.6, -.9, 44, OUT_)), FadeIn(T("how long", 3.6, -1.6, 44, OUT_)))

    def cart(self, at, deg=5.0, k=1.0):
        o = pic(at)
        g = VGroup(Line([-3.2, -1.02, 0], [3.2, -1.02, 0], color=GREY_B, stroke_width=6), RoundedRectangle(width=2.2, height=.75, corner_radius=.12, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to([0, -.4, 0]),
                   *[Circle(.21, color=WHITE, fill_color="#15181d", fill_opacity=1, stroke_width=5).move_to([x, -.8, 0]) for x in (-.65, .65)],
                   VGroup(Line(ORIGIN, 2.5 * UP, color="#c89b5a", stroke_width=12), Dot(2.5 * UP, radius=.24, color=EST)).rotate(-deg * D, about_point=ORIGIN), Dot(ORIGIN, radius=.1))
        g.scale(k, about_point=ORIGIN).shift(o)
        g.audit_ok = True
        return g

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("a cart with a stick", FadeIn(self.cart((-3.3, -.8))))
        t.at("You'll find its A", FadeIn(tex(r"A = \;?\quad B = \;?", size=96, color=EST).move_to([3.3, 1.1, 0])))
        t.at("which number makes", FadeIn(T("Which number", 3.3, -.6, 46)), FadeIn(T("makes it fall?", 3.3, -1.3, 46)))

    def p_recap_5(self, t):
        self.show([FadeIn(self.held(-4.4, 9, -1.9, .95))], rt=.4)
        a, b = self.block("look", (.9, 1.0), OUT_, 2.4, 1.2, 46), self.block("push", (4.6, 1.0), IN_, 2.4, 1.2, 46)
        t.at("we close the loop", FadeIn(a), FadeIn(b), FadeIn(arrow2([2.2, 1.0, 0], [3.3, 1.0, 0], WHITE)), FadeIn(VMobject(color=WHITE, stroke_width=6).set_points_as_corners([[4.6, .3, 0], [4.6, -.7, 0], [.9, -.7, 0], [.9, 0, 0]])), FadeIn(arrow2([.9, -.4, 0], [.9, .35, 0], WHITE)))
        t.at("only three letters", *[FadeIn(self.block("?", (1.4 + 1.35 * j, -2.0), EST, 1.05, 1.05, 50)) for j in range(3)])
        t.at("See you there", FadeIn(T("next: feedback", 2.75, 2.3, 46, GREEN)))
