"""m09.L1 - Ascent guidance: the pictures.

The words are in L1_ascent_guidance.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here and asserted.

Examiner rule: not the turn rate over a round planet (D1), only that there is one more piece and that it gives zero on a
circle. Not the solution of the costates and not the tangent in costate symbols (D2), only the three facts and the law, as
in the lesson. No history of the Newton rounds, no comparison with a constant or linear pitch angle and no gravity loss
(notebook and drills). The target (20 km, 1700 m/s) isn't the one of the notebook. This file holds no solver for the
steering law: the two numbers of the example stand here as results, and they are flown.
Sources: L1_ascent_guidance.sources.md.
"""

from manim import *
import numpy as np
from scipy.integrate import solve_ivp

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *
from gnclab.lecture_orbits import Conic, On

D = PI / 180
PUSH, SPEED, PULL, BEST, UPC, SIDE = MEAS, "#7fc4ff", "#ff6b6b", GREEN, "#ff9e64", "#c792ea"
MOON_ = "#8a93a6"

# the example rocket on the flat Moon
F_, M_, VE, GM_ = 15600.0, 4900.0, 311 * 9.80665, 1.62
FLOW = F_ / VE
assert f"{FLOW:.1f}" == "5.1"


def acc(t):
    return F_ / (M_ - FLOW * t)


assert f"{acc(0):.1f}" == "3.2" and f"{acc(400):.1f}" == "5.5"


def drop(gam0, V0=30.0, T=420.0):
    """Thrust along the way: speed, angle, distance, height on a grid of 1 s."""
    s = solve_ivp(lambda t, y: [acc(t) - GM_ * np.sin(y[1]), -GM_ * np.cos(y[1]) / y[0], y[0] * np.cos(y[1]), y[0] * np.sin(y[1])], (0, T), [V0, gam0 * D, 0, 0], rtol=1e-9, atol=1e-7, dense_output=True)
    return s.sol(np.linspace(0, T, 211))


FAN = {g: drop(g) for g in (84, 86, 88)}
assert [f"{FAN[g][1, -1] / D:.0f}" for g in (84, 86, 88)] == ["12", "29", "55"]
TURN = GM_ * np.cos(85 * D) / 30 / D
assert f"{TURN:.2f}" == "0.27"

# the light on the wall: start, fall in each second, seconds. A result of the search, flown here.
WALL = (.81957, .00160099, 438.8465)


def flight(pitch, T, mu=None):
    """Distance, height and the two speeds for a pitch angle over the time. mu: a round Moon."""
    R = 1738e3

    def f(t, y):
        g = GM_ if mu is None else mu / (R + y[1]) ** 2 - y[2] ** 2 / (R + y[1])
        side = 0 if mu is None else -y[2] * y[3] / (R + y[1])
        th = pitch(t)
        return [y[2] if mu is None else y[2] * R / (R + y[1]), y[3], acc(t) * np.cos(th) + side, acc(t) * np.sin(th) - g]

    return solve_ivp(f, (0, T), [0, 0, 0, 0], rtol=1e-9, atol=1e-6, dense_output=True).sol(np.linspace(0, T, 221))


def light(t):
    return WALL[0] - WALL[1] * t


BESTWAY = flight(lambda t: np.arctan(light(t)), WALL[2])
assert abs(BESTWAY[1, -1] - 20000) < 20 and abs(BESTWAY[2, -1] - 1700) < .1 and abs(BESTWAY[3, -1]) < .1
assert f"{BESTWAY[0, -1] / 1000:.0f}" == "320" and f"{WALL[2]:.0f}" == "439"
ANG = [np.degrees(np.arctan(light(t))) for t in (0, 100, 200, 300, 400, WALL[2])]
assert f"{ANG[0]:.0f}" == "39" and ANG[-1] < 7 and f"{ANG[0] - ANG[1]:.0f}" == "6" and f"{ANG[3] - ANG[4]:.1f}" == "8.6"
assert f"{light(0):.2f}" == "0.82" and f"{light(WALL[2]):.2f}" == "0.12"
THROW = flight(lambda t: np.arctan(1 - .001 * t), 1700 / acc(0))
assert f"{THROW[1, -1] / 1000 - 20:.0f}" == "104" and f"{THROW[2, -1] - 1700:.0f}" == "339" and f"{THROW[3, -1]:.0f}" == "534"
ROUND = flight(lambda t: np.arctan(light(t)), WALL[2], 4902.799e9)
assert f"{ROUND[1, -1] / 1000:.0f}" == "39" and f"{ROUND[3, -1]:.0f}" == "197"
STEEP = flight(lambda t: np.arctan(np.tan(ANG[0] * D + D) - WALL[1] * t), WALL[2])
assert f"{STEEP[1, -1] / 1000 - 20:.0f}" == "7"
assert f"{1700 ** 2 / 1738e3:.2f}" == "1.66" and f"{4902.799e9 / 1738e3 ** 2:.2f}" == "1.62"

# first straight up, then level: burn, coast, and level with the engine a little above the horizon
_h = lambda n: solve_ivp(lambda t, y: [y[1], acc(t) - GM_], (0, n), [0, 0], rtol=1e-9).y[:, -1]  # noqa: E731
UP1 = 105.628
assert abs(_h(UP1) @ [1, 0] + _h(UP1)[1] ** 2 / 2 / GM_ - 20000) < 20
LEVEL = 487.53
_v = np.linspace(UP1, LEVEL, 4001)
assert abs(np.trapezoid(np.sqrt(acc(_v) ** 2 - GM_ ** 2), _v) - 1700) < .5
assert f"{LEVEL:.0f}" == "488" and f"{(LEVEL - WALL[2]) * FLOW:.0f}" == "249"


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "law.1": "look at the tangent",
        "aim.1": "which numbers hit the target?",
        "aim.10": "three traps",
    }

    # ============================================================ shared pictures
    def ship(self, at, deg=0.0, k=1.0, fire=True, color="#d8dce6"):
        """The little rocket. deg: the pitch from the horizontal."""
        g = VGroup(Polygon([-.5, .24, 0], [.35, .24, 0], [.72, 0, 0], [.35, -.24, 0], [-.5, -.24, 0], color=WHITE, fill_color=color, fill_opacity=1, stroke_width=3))
        if fire:
            g.add_to_back(Polygon([-.5, .17, 0], [-.5, -.17, 0], [-1.05, 0, 0], stroke_width=0, fill_color=PUSH, fill_opacity=.95))
        return ok(g.scale(k, about_point=ORIGIN).rotate(deg * D, about_point=ORIGIN).shift(pic(at)))

    def land_(self, y=-2.2, x0=-6.5, x1=6.5, holes=True):
        g = VGroup(Line([x0, y, 0], [x1, y, 0], color=MOON_, stroke_width=9))
        if holes:
            for x in np.arange(x0 + 1.1, x1 - .6, 2.3):
                g.add(Arc(.34, 200 * D, 140 * D, color=MOON_, stroke_width=5, arc_center=[x, y - .08, 0]))
        return ok(g)

    def vec(self, a, deg, L, color, sw=9):
        a = pic(a)
        return ok(arrow2(a, a + L * np.array([np.cos(deg * D), np.sin(deg * D), 0]), color, sw=sw, tip=.27))

    def ang(self, a, d0, d1, r, color):
        return ok(Arc(r, d0 * D, (d1 - d0) * D, color=color, stroke_width=6, arc_center=pic(a)))

    def track(self, o, k, Y, color=BEST, sw=7, a=1.0, up=1.0):
        """A flown way: k units per km, the height up times larger."""
        n = max(2, int(a * (Y.shape[1] - 1)) + 1)
        o = pic(o)
        p = [o + k / 1000 * np.array([Y[0, i], up * Y[1, i], 0]) for i in range(n)]
        return ok(VMobject(color=color, stroke_width=sw).set_points_as_corners(p))

    def flyer(self, o, k, Y, pitch, color=BEST, up=1.0, size=.6):
        def f(a):
            i = int(a * (Y.shape[1] - 1))
            p = pic(o) + k / 1000 * np.array([Y[0, i], up * Y[1, i], 0])
            return ok(VGroup(self.track(o, k, Y, color, 7, a, up), self.ship(p, pitch(a), size)))
        return f

    def wall(self, o=(-4.6, -1.9), k=3.2, w=3.2):
        """The torch, one metre in front of the wall. Returns the picture and tan -> point on the wall."""
        o = pic(o)
        P = lambda q: o + np.array([w, k * q, 0])  # noqa: E731
        g = VGroup(Line(P(-.12), P(1.02), color=GREY_B, stroke_width=12), DashedLine(o, P(0), color=GREY_D, stroke_width=4),
                   RoundedRectangle(width=.62, height=.3, corner_radius=.08, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=3).move_to(o + [-.2, 0, 0]))
        return ok(g), P, o

    def beam(self, P, o, q, r=.13):
        return ok(VGroup(Line(o, P(q), color=EST, stroke_width=7), Dot(P(q), radius=r, color=EST)))

    def knob(self, at, name, a=0.0, k=1.0):
        c = pic(at)
        d = np.array([np.sin(a), np.cos(a), 0])
        return ok(VGroup(Circle(.62 * k, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5).move_to(c), Line(c + .15 * k * d, c + .55 * k * d, color=EST, stroke_width=9), T(name, c[0], c[1] - 1.05 * k, 38)))

    def price(self, x, y, name, color, w=2.6):
        t = ok(RoundedRectangle(width=w, height=1.0, corner_radius=.12, color=color, fill_color="#14141c", fill_opacity=1, stroke_width=5).move_to([x, y, 0]))
        return ok(VGroup(t, Dot([x - w / 2 + .25, y, 0], radius=.08, color=color), T(name, x + .12, y, 38, color)))

    # ============================================================ opening
    def eagle(self, at, k=1.0):
        a = VGroup(Polygon([-.6, .1, 0], [-.45, .75, 0], [.45, .75, 0], [.6, .1, 0], color=WHITE, fill_color="#c9ced8", fill_opacity=1, stroke_width=3), Rectangle(width=.22, height=.22, color=WHITE, fill_color="#223", fill_opacity=1, stroke_width=2).move_to([-.17, .46, 0]),
                   Rectangle(width=1.5, height=.5, color=WHITE, fill_color="#c89b3c", fill_opacity=1, stroke_width=3).move_to([0, -.17, 0]), Line([-.7, -.3, 0], [-1.1, -.95, 0], color=WHITE, stroke_width=5), Line([.7, -.3, 0], [1.1, -.95, 0], color=WHITE, stroke_width=5))
        return ok(a.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_open_1(self, t):
        self.show([FadeIn(self.land_()), FadeIn(self.eagle((-3.6, -.9), 1.3))], rt=.4)
        t.at("Their only ride home", FadeIn(ok(Arc(9.5, 66 * D, 48 * D, color=GREY_B, stroke_width=5, arc_center=[0, -7.4, 0]))), FadeIn(ok(sat([1.6, 1.98, 0], 1.6, -.17))), FadeIn(T("the ride home", 3.9, 1.0, 40, GREY_A)))
        t.at("no second try", FadeIn(T("one engine, one try", 1.8, -.9, 50, EST)))

    def p_open_2(self, t):
        self.show([FadeIn(self.land_()), FadeIn(ok(ArcBetweenPoints([-5.6, -2.1, 0], [3.4, .6, 0], angle=-.75, color=BEST, stroke_width=8)))], rt=.4)
        t.at("seven minutes and a quarter", FadeIn(T("7 min 15 s", -1.4, 1.9, 56)))
        t.at("eighteen kilometres high", FadeIn(ok(arrow2([3.4, -2.1, 0], [3.4, .4, 0], UPC, sw=7, tip=.24))), FadeIn(T("18 km", 4.5, -.9, 48, UPC)))
        t.at("one point seven kilometres per second", FadeIn(self.vec((3.5, .6), 0, 2.4, SPEED, 11)), FadeIn(T("1.69 km/s", 4.9, 1.3, 48, SPEED)))

    def p_open_3(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("it's just on", FadeIn(self.ship((-3.4, -.4), 50, 1.7)), FadeIn(T("engine: on", -3.4, 1.7, 44, PUSH)))
        t.at("Where do you point", *[FadeIn(self.vec((1.6, -1.4), q, 2.6, GREY_A)) for q in (5, 35, 65, 90)], FadeIn(T("which direction?", 3.4, 1.9, 52, EST)))

    def p_open_4(self, t):
        self.show([], rt=.1)
        self.rows(t, [("where we are", "navigation: where are we?", GREY_A), ("how to hold a direction", "control: how do we hold it?", GREY_A), ("which way we should take", "guidance: which way?", EST)], 0, 1.3, 1.35, 56)

    def p_open_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("the exhaust velocity", "Module 8: exhaust velocity, less mass", SPEED), ("Newton's method", "Module 3: Newton's method", PUSH), ("And from school", "school: sine, cosine, tangent", BEST)], 0, 1.3, 1.35, 52)

    def p_open_6(self, t):
        self.goals(t, ["When gravity does the steering", "The best direction for every second", "Finding the numbers for your target", "What's wrong, and how rockets live with it"],
                   ["lets gravity do the steering", "the best direction for every", "the numbers for your own target", "where our simple picture"], "After this lecture", 44, .5)

    # ============================================================ 1 - world
    def p_world_1(self, t):
        self.show([], rt=.1)
        t.at("The ground is flat", FadeIn(self.land_(holes=False)))
        t.at("Gravity pulls straight down", *[FadeIn(self.vec((x, 1.2), -90, 1.5, PULL)) for x in (-5, -3, -1, 1)])
        t.at("There's no air", FadeIn(T("no air", 4.2, 1.0, 52)))
        t.at("just a point", FadeIn(ok(Dot([4.2, -.6, 0], radius=.16, color=EST))), FadeIn(T("a point", 4.2, -1.2, 44, EST)))

    def moon(self, at, R):
        g = VGroup(Circle(R, color=WHITE, fill_color=MOON_, fill_opacity=.85, stroke_width=4).move_to(pic(at)))
        for x, y, r in ((-.4, .35, .2), (.3, .1, .14), (-.1, -.45, .24), (.45, -.35, .1), (.15, .6, .1)):
            g.add(Circle(r * R, stroke_width=3, color="#6b7488", fill_color="#6b7488", fill_opacity=.6).move_to(pic(at) + R * np.array([x, y, 0])))
        return ok(g)

    def p_world_2(self, t):
        self.show([FadeIn(self.moon((-3.4, -.2), 2.1))], rt=.2)
        t.at("Are we allowed", FadeIn(ok(Line([1.0, .2, 0], [6.0, .2, 0], color=MOON_, stroke_width=10))), FadeIn(T("flat?", 3.5, 1.2, 64, EST)))

    def p_world_3(self, t):
        o = np.array([-3.4, -.2, 0])
        self.show([FadeIn(self.moon(o[:2], 2.1))], rt=.3)
        t.at("three hundred kilometres long", FadeIn(ok(Arc(2.25, 90 * D, -320 / 1738, color=EST, stroke_width=14, arc_center=o))), FadeIn(T("our flight: 320 km", 3.2, 1.3, 46, EST)))
        t.at("almost eleven thousand", FadeIn(T("around it: 10 900 km", 3.2, .3, 46, GREY_A)))
        t.at("there's a catch", FadeIn(T("a catch at the end", 3.2, -1.4, 50, RED)))

    def p_world_4(self, t):
        p = np.array([1.0, .3, 0])
        self.show([FadeIn(self.land_(-2.0)), FadeIn(self.ship(p, 35, 1.0))], rt=.4)
        t.at("that's x", FadeIn(ok(arrow2([-5.8, -1.6, 0], [1.0, -1.6, 0], WHITE, sw=7, tip=.24))), FadeIn(tex("x", size=80).move_to([-2.4, -1.1, 0])))
        t.at("that's h", FadeIn(ok(arrow2([1.0, -1.5, 0], [1.0, -.3, 0], UPC, sw=7, tip=.24))), FadeIn(tex("h", size=80, color=UPC).move_to([1.6, -.95, 0])))
        t.at("How fast to the side", FadeIn(self.vec((1.9, .3), 0, 2.4, SPEED)), FadeIn(tex("v_x", size=80, color=SPEED).move_to([5.0, .3, 0])))
        t.at("how fast up", FadeIn(self.vec((1.0, 1.0), 90, 1.0, SPEED)), FadeIn(tex("v_h", size=80, color=SPEED).move_to([1.8, 1.7, 0])))

    def p_world_5(self, t):
        o = np.array([-4.4, -1.7, 0])
        self.show([FadeIn(ok(DashedLine(o, o + [6.2, 0, 0], color=GREY_B, stroke_width=5)))], rt=.4)
        t.at("where the rocket points", FadeIn(self.ship(o, 60, 1.3)), FadeIn(self.vec(o + .95 * np.array([.5, .866, 0]), 60, 2.6, PUSH)))
        t.at("the pitch, theta", FadeIn(self.ang(o, 0, 60, 2.5, PUSH)), FadeIn(tex(r"\theta", size=88, color=PUSH).move_to(o + 2.95 * np.array([.77, .64, 0]))), FadeIn(T("pitch: points", 4.2, 1.6, 46, PUSH)))
        t.at("where it flies", FadeIn(self.vec(o, 25, 4.6, SPEED)))
        t.at("the flight path angle, gamma", FadeIn(self.ang(o, 0, 25, 3.7, SPEED)), FadeIn(tex(r"\gamma", size=88, color=SPEED).move_to(o + [4.1, .8, 0])), FadeIn(T("path: flies", 4.2, .7, 46, SPEED)))
        t.at("Zero is flat", FadeIn(T("0° flat, 90° up", 4.2, -2.4, 42, GREY_A)))

    def p_world_6(self, t):
        self.show([FadeIn(ok(Rectangle(width=7.4, height=3.2, stroke_width=0, fill_color="#1f4f8f", fill_opacity=.6).move_to([-2.7, -.2, 0])))], rt=.4)
        t.at("a boat that crosses", FadeIn(self.boat((-5.2, -1.3), .9)))
        t.at("The nose points", FadeIn(self.vec((-5.2, -.6), 90, 1.9, PUSH)))
        t.at("the water carries", *[FadeIn(self.vec((x, 1.0), 0, .9, SPEED, 6)) for x in (-3.4, -1.6, -.2)])
        t.at("moves in another one", FadeIn(self.vec((-5.0, -1.0), 33, 3.3, EST, 11)))
        t.at("gravity is the river", FadeIn(T("gravity", 4.0, .6, 56, PULL)), FadeIn(T("is the river", 4.0, -.2, 50)))

    def p_world_7(self, t):
        self.show([FadeIn(self.ship((-3.4, 0), 0, 2.4))], rt=.4)
        t.at("fifteen thousand six hundred", FadeIn(T("push: 15 600 N", 3.0, 1.2, 50, PUSH)))
        t.at("four thousand nine hundred", FadeIn(T("mass: 4900 kg", 3.0, .1, 50)))
        t.at("five kilos of fuel", FadeIn(T("burns: 5 kg each second", 3.2, -1.0, 40, UPC)))

    def p_world_8(self, t):
        g, P = self.graph((0, 440), (0, 6.4), (2, 4, 6), xname="time (s)", yname="acceleration (m/s²)", o=(-5.6, -2.1), w=6.8, h=3.9)
        x = np.linspace(0, 430, 80)
        self.show([FadeIn(g)], rt=.4)
        t.at("the rocket gets lighter", FadeIn(tex(r"a(t) = \frac{F}{m(t)}", size=84, color=PUSH).move_to([4.2, 1.2, 0])))
        t.at("three point two metres", FadeIn(ok(Dot(P(0, acc(0)), radius=.15, color=PUSH))), FadeIn(ok(T("3.2", P(0, acc(0))[0] + .6, P(0, acc(0))[1] - .4, 42, PUSH))))
        t.at("it's five and a half", Create(ok(self.curve(P, x, acc(x), PUSH, 8))), FadeIn(ok(T("5.5", P(400, acc(400))[0] - .3, P(400, acc(400))[1] + .5, 42, PUSH))))

    def p_world_9(self, t):
        a = np.array([-3.4, -1.0, 0])
        self.show([FadeIn(self.ship(a, 90, 1.3))], rt=.3)
        t.at("one point six metres", FadeIn(self.vec(a + [1.3, 1.0, 0], -90, 1.62, PULL, 13)), FadeIn(ok(T("gravity 1.6", -.4, .2, 44, PULL))))
        t.at("twice as strong", FadeIn(self.vec(a + [-1.3, -.6, 0], 90, 3.18, PUSH, 13)), FadeIn(ok(T("push 3.2", -5.3, 2.1, 42, PUSH))))
        t.at("eats half of your push", FadeIn(T("straight up:", 4.1, .7, 48)), FadeIn(T("half is lost", 4.1, -.1, 52, RED)))

    def p_world_10(self, t):
        self.show([], rt=.1)
        t.at("Flat ground", FadeIn(self.card(["flat ground", "constant gravity", "no air, full thrust"], (-3.2, .2, 0), 5.4, 46, GREY_B)))
        t.at("the angle theta", FadeIn(tex(r"\theta(t)\ ?", size=150, color=EST).move_to([3.4, .2, 0])))

    # ============================================================ 2 - turn
    def p_turn_1(self, t):
        self.show([FadeIn(ok(Line([-6.5, -2.4, 0], [6.5, -2.4, 0], color=GROUND, stroke_width=9)))], rt=.4)
        t.at("we have air", *[FadeIn(self.vec((-6.0, y), 0, 1.6, SPEED, 5)) for y in (1.4, .4, -.6, -1.6)], FadeIn(T("air", -5.3, 2.0, 46, SPEED)))
        t.at("a long, thin tube", FadeIn(self.rocket((0, -1.4), 0, .95)), FadeIn(T("long, thin, light", 3.8, .3, 50)))

    def palm(self, at, deg):
        g = VGroup(RoundedRectangle(width=1.9, height=.36, corner_radius=.17, stroke_width=0, fill_color=SKIN, fill_opacity=1), Line([-.9, 0, 0], [-1.6, 0, 0], color="#3b6ea5", stroke_width=30))
        return ok(g.rotate(deg * D).shift(pic(at)))

    def p_turn_2(self, t):
        self.show([FadeIn(self.side_car((-3.4, -1.7), 1.7))], rt=.3)
        t.at("your flat hand", FadeIn(self.palm((2.4, .9), 0)), *[FadeIn(self.vec((5.9, y), 180, 1.7, SPEED, 6)) for y in (1.6, .9, .2)])
        t.at("Now you tilt it", FadeIn(self.palm((2.4, -1.5), 28)), *[FadeIn(self.vec((5.9, y), 180, 1.7, SPEED, 6)) for y in (-.9, -1.6, -2.3)])
        t.at("What do you feel", FadeIn(T("?", .2, -1.3, 90, EST)))

    def p_turn_3(self, t):
        o = np.array([-3.6, -.3, 0])
        self.show([FadeIn(self.ship(o, 32, 2.0, False))], rt=.3)
        t.at("flies through the air", *[FadeIn(self.vec((1.2, y), 180, 1.5, SPEED, 7)) for y in (1.5, .7, -.1, -.9)])
        t.at("the angle of attack", FadeIn(ok(Line(o, o + [2.4, 0, 0], color=GREY_B, stroke_width=4))), FadeIn(self.ang(o, 0, 32, 1.9, EST)), FadeIn(tex(r"\alpha", size=84, color=EST).move_to(o + [2.25, .55, 0])), FadeIn(T("angle of attack", 4.2, 1.5, 44, EST)))
        t.at("Multiply it by the pressure", FadeIn(tex(r"Q\,\alpha", size=110, color=RED).move_to([4.2, .3, 0])), FadeIn(T("bends the rocket", 4.2, -.7, 42, RED)))
        t.at("keeps this angle at zero", FadeIn(T("so: α = 0 in thick air", 0, -2.4, 50, BEST)))

    def p_turn_4(self, t):
        o = np.array([-4.2, -1.8, 0])
        self.show([FadeIn(self.ship(o, 90, 1.2))], rt=.3)
        t.at("only pushes forward", FadeIn(self.vec(o + [0, 1.0, 0], 90, 2.0, PUSH)))
        t.at("from straight up to flat", FadeIn(self.ship((3.2, 1.0), 0, 1.2)), FadeIn(ok(DashedVMobject(ArcBetweenPoints(o + [.6, 1.4, 0], [1.9, 1.0, 0], angle=-1.0, color=GREY_A, stroke_width=6), 22))), FadeIn(T("how?", .6, -1.0, 70, EST)))

    def p_turn_5(self, t):
        x = np.linspace(0, 4.4, 50)
        y = 1.55 * x - .36 * x ** 2
        p = [np.array([-6.0 + a, -2.0 + 1.6 * b, 0]) for a, b in zip(x, y)]
        self.show([FadeIn(ok(Line([-6.5, -2.2, 0], [6.5, -2.2, 0], color=GROUND, stroke_width=8)))], rt=.2)
        t.at("Throw a ball", Create(ok(VMobject(color=GREY_A, stroke_width=6).set_points_as_corners(p))), FadeIn(ok(Dot(p[-1], radius=.17, color=EST))))
        f = self.flyer((1.2, -2.0), .026, FAN[86][2:], lambda a: np.degrees(FAN[86][1, int(a * 210)]), size=.65)
        g = f(0)
        t.at("the same with a rocket", FadeIn(g), self.go(g, f), rt=2.6)
        t.at("a gravity turn", FadeIn(T("gravity turn", -.6, 2.0, 60, BEST)))

    def turnq(self):
        a = MathTex(r"\dot V", "=", "a", "-", r"g\,\sin\gamma", font_size=100).move_to([-2.9, 1.2, 0])
        b = MathTex(r"\dot\gamma", "=", "-", r"{g\,\cos\gamma", r"\over", "V}", font_size=100).move_to([-2.9, -1.1, 0])
        a[2].set_color(PUSH), a[4].set_color(PULL), b[3].set_color(PULL), b[5].set_color(SPEED)
        return a, b

    def p_turn_6(self, t):
        a, _ = self.turnq()
        self.show([], rt=.1)
        t.at("for the speed, V", FadeIn(a[:2]))
        t.at("The thrust makes it larger", FadeIn(a[2]))
        t.at("takes a part away", FadeIn(a[3:]))
        t.at("straight up, gravity", FadeIn(self.ship((3.2, 1.1), 90, 1.0)), FadeIn(ok(T("full share", 5.0, 1.1, 40, PULL))))
        t.at("If you fly flat", FadeIn(self.ship((3.3, -1.0), 0, 1.0)), FadeIn(ok(T("nothing", 5.3, -1.0, 40, BEST))))

    def p_turn_7(self, t):
        a, b = self.turnq()
        o = np.array([3.4, -.2, 0])
        self.show([FadeIn(a)], rt=.3)
        t.at("the angle gamma", FadeIn(b[:2]))
        t.at("only pushes forward", FadeIn(self.ship(o, 40, 1.2)), FadeIn(self.vec(o, 40, 2.4, PUSH)))
        t.at("part of gravity across", FadeIn(self.vec(o, -90, 2.2, PULL)), FadeIn(self.vec(o, -50, 2.2 * np.cos(40 * D), EST)), FadeIn(b[2:4]))
        t.at("We divide by the speed", FadeIn(b[4:]))

    def p_turn_8(self, t):
        _, b = self.turnq()
        self.show([FadeIn(b.move_to([0, .9, 0]))], rt=.4)
        t.at("When does the way bend", FadeIn(T("quickly? slowly?", 0, -1.4, 60, EST)))

    def p_turn_9(self, t):
        self.show([], rt=.1)
        t.at("Take eighty five degrees", FadeIn(T("85°, on the Moon", 0, 2.2, 44, GREY_A)))
        t.at("thirty metres per second", FadeIn(self.bar(-2.6, -1.9, 2.7, EST, "30 m/s", "0.27° per s", 1.6, 44)))
        t.at("one thousand metres", FadeIn(self.bar(2.6, -1.9, 2.7 * 30 / 1000, EST, "1000 m/s", "0.008° per s", 1.6, 44)))

    def p_turn_10(self, t):
        self.show([FadeIn(self.land_())], rt=.2)
        t.at("straight up", FadeIn(self.ship((-1.8, -.6), 90, 1.5)), FadeIn(ok(DashedLine([-1.8, .6, 0], [-1.8, 2.3, 0], color=GREY_A, stroke_width=6))), FadeIn(T("90° ?", 2.4, .2, 80, EST)))

    def p_turn_11(self, t):
        self.show([FadeIn(self.land_())], rt=.2)
        t.at("the cosine is zero", FadeIn(tex(r"\cos 90^\circ = 0", size=88).move_to([3.4, 1.4, 0])), FadeIn(self.ship((-4.8, -.8), 90, 1.1)), FadeIn(ok(arrow2([-4.8, .1, 0], [-4.8, 2.3, 0], GREY_A, sw=6, tip=.24))))
        t.at("the pitch kick", FadeIn(self.ship((-2.0, -.8), 80, 1.1)), FadeIn(ok(arrow2([-2.6, .5, 0], [-1.6, .5, 0], EST, sw=10, tip=.28))), FadeIn(T("pitch kick", 3.4, .2, 56, EST)))
        t.at("gravity does the rest", FadeIn(ok(ArcBetweenPoints([-1.8, .1, 0], [1.0, 2.0, 0], angle=-.8, color=BEST, stroke_width=7))))

    FO, FK, FC = (-6.0, -2.3), .0225, {84: "#7fc4ff", 86: EST, 88: "#ff9e64"}

    def p_turn_12(self, t):
        o = np.array([-3.2, -2.1, 0])
        self.show([FadeIn(self.land_(-2.1, holes=False))], rt=.3)
        for g, c, w, y in ((84, "The first one", "84°", 1.2), (86, "the second one", "86°", .2), (88, "the third one", "88°", -.8)):
            t.at(c, FadeIn(ok(Line(o, o + 4.2 * np.array([np.cos(g * D), np.sin(g * D), 0]), color=self.FC[g], stroke_width=7))), FadeIn(T(w, 2.4, y, 60, self.FC[g])))

    def p_turn_13(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False))], rt=.1)
        m = {g: self.flyer(self.FO, self.FK, FAN[g][2:], lambda a, g=g: np.degrees(FAN[g][1, int(a * 210)]), self.FC[g], size=.5) for g in FAN}
        h = VGroup(*[m[g](0) for g in FAN])
        t.at("Seven minutes later", FadeIn(h), rt=.2)
        t.do(self.go(h, lambda a: VGroup(*[m[g](a) for g in FAN])), rt=1.7)
        for g, c, w, y in ((84, "nearly flat", "84° to 12°", .2), (86, "at twenty nine", "86° to 29°", 1.1), (88, "with fifty five degrees", "88° to 55°", 2.0)):
            t.at(c, FadeIn(T(w, 3.6, y, 50, self.FC[g])))
        t.at("Four degrees at the start", FadeIn(T("4° become 43°", 3.6, -1.2, 54, RED)))

    def p_turn_14(self, t):
        o = np.array([-3.0, -4.6, 0])
        f = lambda q: o + 5.0 * np.array([np.sin(q * D), np.cos(q * D), 0])  # noqa: E731
        self.show([FadeIn(ok(Arc(4.5, 52 * D, 76 * D, color=MOON_, stroke_width=10, arc_center=o)))], rt=.4)
        for q, c in ((-22, "The ground bends away"), (22, "your horizontal line turns")):
            e = np.array([np.cos(q * D), -np.sin(q * D), 0])
            t.at(c, FadeIn(ok(Line(f(q) - 1.5 * e, f(q) + 1.5 * e, color=EST, stroke_width=6))), FadeIn(self.ship(f(q), -q, .6)))
        t.at("derivation D one", FadeIn(self.card(["derivation D1:", "one more piece"], (3.9, 1.2, 0), 4.4, 44, EST)))
        t.at("has to give zero", FadeIn(tex(r"\text{on a circle:}\ \dot\gamma = 0", size=64, color=BEST).move_to([3.7, -.8, 0])))

    def p_turn_15(self, t):
        a, b = self.turnq()
        self.show([FadeIn(b.move_to([0, 1.1, 0]))], rt=.4)
        t.at("quickly at low speed", FadeIn(T("slow: bends quickly", 0, -.9, 52, EST)))
        t.at("the small kick", FadeIn(T("the kick decides", 0, -1.9, 52, RED)))

    # ============================================================ 3 - best
    def p_best_1(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("wherever we like", FadeIn(self.ship((-3.0, -.6), 45, 1.4)), *[FadeIn(self.vec(np.array([-3.0, -.6, 0]) + 1.3 * np.array([np.cos(q * D), np.sin(q * D), 0]), q, 1.4, GREY_A, 7)) for q in (0, 45, 90, 135)])
        t.at("the best direction", FadeIn(T("the best one?", 3.4, .4, 60, EST)))

    def p_best_2(self, t):
        self.show([], rt=.1)
        t.at("with the least fuel", FadeIn(self.block("least fuel", (-3.4, .7), UPC, 4.4, 1.5, 54)))
        t.at("five kilos in every second", FadeIn(T("always 5 kg per second", 0, -1.3, 46, GREY_A)))
        t.at("the shortest time", FadeIn(tex("=", size=110).move_to([0, .7, 0])), FadeIn(self.block("least time", (3.4, .7), BEST, 4.4, 1.5, 54)))

    def boxway(self, k=1.0):
        a, b, c = np.array([-5.4, -2.0, 0]), np.array([-5.4, 1.0, 0]), np.array([3.6, 1.0, 0])
        return a, b, c

    def p_best_3(self, t):
        a, b, c = self.boxway()
        self.show([FadeIn(self.land_())], rt=.2)
        t.at("go straight up", FadeIn(ok(arrow2(a, b, UPC, sw=10, tip=.3))), FadeIn(ok(T("20 km", -4.3, -.5, 46, UPC))))
        t.at("push to the side", FadeIn(ok(arrow2(b, c, SPEED, sw=10, tip=.3))), FadeIn(ok(T("1700 m/s", -.8, 1.6, 46, SPEED))))
        t.at("What's wrong", FadeIn(T("what's wrong?", 1.4, -.6, 56, EST)))

    def p_best_4(self, t):
        a, b, c = self.boxway()
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("a hundred and six seconds", FadeIn(ok(Line(a, a + [0, 1.45, 0], color=PUSH, stroke_width=12))), FadeIn(ok(T("burn 106 s", -3.9, -1.3, 40, PUSH))))
        t.at("coast to the top", FadeIn(ok(DashedLine(a + [0, 1.45, 0], b, color=GREY_A, stroke_width=7))), FadeIn(ok(T("coast", -4.6, .3, 40, GREY_A))))
        t.at("Then we fly level", FadeIn(ok(Line(b, c, color=PUSH, stroke_width=12))))
        t.at("a bit above the horizon", FadeIn(self.ship((-1.2, 1.0), 25, .95)), FadeIn(ok(T("nose up", -1.2, 1.9, 40, UPC))))
        t.at("four hundred and eighty eight", FadeIn(T("488 s of burning", 2.4, -.7, 54, RED)))

    def p_best_5(self, t):
        self.show([], rt=.1)
        t.at("Four hundred and thirty nine", FadeIn(self.bar(-4.2, -1.9, 488 / 150, RED, "up, then level", "488 s", 1.5, 38)), FadeIn(self.bar(-.8, -1.9, 439 / 150, BEST, "best", "439 s", 1.5, 38)))
        t.at("a quarter of a ton", FadeIn(T("250 kg saved", 3.9, 1.1, 52, BEST)))
        t.at("two tons and two hundred kilos", FadeIn(T("Apollo 11 plan:", 3.9, -.4, 42, GREY_A)), FadeIn(T("2240 kg in all", 3.9, -1.1, 44, GREY_A)))

    def p_best_6(self, t):
        self.show([FadeIn(self.land_()), FadeIn(self.ship((-2.6, -.6), 90, 1.5))], rt=.3)
        t.at("straight up first", FadeIn(self.vec((-1.4, .4), -90, 1.8, PULL, 12)), FadeIn(T("why so expensive?", 2.9, .3, 54, EST)))

    def p_best_7(self, t):
        a, b = np.array([-6.0, -2.2, 0]), np.array([-.6, 1.9, 0])
        u = (b - a) / np.linalg.norm(b - a)
        n = int(np.linalg.norm(b - a) / .55)
        st = [a + .55 * i * u for i in range(n + 1)]
        pts = []
        for p, q in zip(st[:-1], st[1:]):
            pts += [p, [p[0], q[1], 0]]
        man = lambda p: ok(VGroup(Circle(.17, color=EST, fill_color=EST, fill_opacity=1).move_to(p + [0, 1.15, 0]), Line(p + [0, .95, 0], p + [0, .45, 0], color=EST, stroke_width=11), Line(p + [0, .45, 0], p + [-.2, 0, 0], color=EST, stroke_width=8), Line(p + [0, .45, 0], p + [.2, 0, 0], color=EST, stroke_width=8)))  # noqa: E731
        self.show([FadeIn(ok(VMobject(color=GREY_B, stroke_width=6).set_points_as_corners([*pts, st[-1]])))], rt=.4)
        t.at("you want to walk up", FadeIn(man(st[5] + [-.26, .4, 0])), FadeIn(ok(arrow2(st[8] + [.5, -.6, 0], st[5] + [.5, -.6, 0], PULL, sw=9, tip=.28))))
        t.at("you stay where you are", FadeIn(T("work, no progress", 3.4, 1.6, 46, RED)))
        t.at("Build up the speed", FadeIn(T("early: speed to the side", 3.2, .2, 44, SPEED)))
        t.at("only as much as you", FadeIn(T("up: only what you need", 3.2, -.8, 44, UPC)))

    def p_best_8(self, t):
        self.show([], rt=.1)
        rng = np.random.default_rng(3)
        g = VGroup()
        for _ in range(16):
            x = np.linspace(0, 1, 30)
            y = 3.2 * x ** rng.uniform(.3, 1.8) * rng.uniform(.6, 1.1)
            g.add(ok(VMobject(color=GREY_B, stroke_width=3).set_points_as_corners([[-6.2 + 5.6 * a, -2.0 + b, 0] for a, b in zip(x, y)])))
        t.at("endlessly many ways", FadeIn(g))
        t.at("Pontryagin's principle", FadeIn(T("Pontryagin", 3.4, 1.4, 56, EST)))
        t.at("You work with prices", FadeIn(self.price(3.4, -.3, "a price", BEST, 3.4)))

    def prices(self, crossed=False, const=False):
        r = [("to the side", 1.7, SPEED), ("upwards", .5, UPC), ("height", -.7, GREY_A), ("distance", -1.9, GREY_A)]
        return [VGroup(ok(T(n, -3.6, y, 46, c)), self.price(.2, y, "price", c)) for n, y, c in r]

    def p_best_9(self, t):
        p = self.prices()
        self.show([], rt=.1)
        t.at("to the side worth", FadeIn(p[0]))
        t.at("upwards worth", FadeIn(p[1]))
        t.at("one more metre of height", FadeIn(p[2]), FadeIn(p[3]))
        t.at("is costates", FadeIn(T("costates", 4.6, 1.1, 56, EST)), FadeIn(tex(r"\lambda", size=120, color=EST).move_to([4.6, -.4, 0])))

    def p_best_10(self, t):
        p = self.prices()
        self.show([FadeIn(q) for q in p], rt=.4)
        t.at("The ground is flat", FadeIn(T("1 · same everywhere", 4.4, 1.1, 32, EST)))
        t.at("don't change during", FadeIn(ok(T("constant", 3.0, -.7, 42, BEST))), FadeIn(ok(T("constant", 3.0, -1.9, 42, BEST))))

    def p_best_11(self, t):
        p = self.prices()
        self.show([FadeIn(q) for q in p], rt=.3)
        t.at("Nobody asks how far", FadeIn(T("2 · arrive anywhere", 4.5, 1.1, 34, EST)))
        t.at("its price is zero", FadeIn(ok(T("zero", 2.8, -1.9, 50, RED))), FadeIn(ok(self.x_([1.2, -1.9, 0], RED))))
        t.at("The engineers of Apollo", FadeIn(T("Apollo: no throttle", 4.4, -.2, 36, GREY_A)))

    def p_best_12(self, t):
        o = np.array([-4.4, -1.8, 0])
        self.show([], rt=.1)
        t.at("points where you get", FadeIn(T("3 · best value for the thrust", 0, 2.0, 46, EST)))
        t.at("speed to the side", FadeIn(self.vec(o, 0, 3.6, SPEED)), FadeIn(ok(T("price: side", -2.4, -2.35, 40, SPEED))))
        t.at("speed upwards", FadeIn(self.vec(o, 90, 2.6, UPC)), FadeIn(ok(T("price: up", -4.4, 1.2, 40, UPC))))
        t.at("Then point up more", FadeIn(self.vec(o, np.degrees(np.arctan(2.6 / 3.6)), 4.44, PUSH, 13)), FadeIn(ok(T("thrust", .3, .9, 48, PUSH))), FadeIn(self.ship((3.9, -.4), np.degrees(np.arctan(2.6 / 3.6)), 1.6)))

    def p_best_13(self, t):
        self.show([], rt=.1)
        t.at("At the start of the flight", FadeIn(self.block("early", (-3.2, .5), UPC, 3.4, 1.5, 60)))
        t.at("or at the end", FadeIn(self.block("late", (3.2, .5), SPEED, 3.4, 1.5, 60)), FadeIn(T("when is up worth more?", 0, -1.6, 52, EST)))

    def p_best_14(self, t):
        self.show([FadeIn(self.land_())], rt=.2)
        t.at("a lot of time to become", FadeIn(self.vec((-4.6, -2.0), 90, 3.8, UPC, 13)), FadeIn(ok(T("early", -5.7, .4, 44, UPC))))
        t.at("nearly none", FadeIn(self.vec((-1.8, -2.0), 90, .7, UPC, 13)), FadeIn(ok(T("late", -1.8, -.8, 44, UPC))))
        t.at("begins steep", *[FadeIn(self.ship((x, y), q, .8)) for x, y, q in ((1.2, -1.1, 62), (2.8, .1, 40), (4.7, .9, 16))])
        t.at("derivation D two", FadeIn(T("how exactly: D2", 4.2, 2.0, 46, EST)))

    def p_best_15(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("the fastest one", FadeIn(T("best: the fastest", 0, 2.0, 54, BEST)))
        f = self.flyer((-6.0, -2.1), .036, BESTWAY, lambda a: np.degrees(np.arctan(light(a * WALL[2]))), up=3.6, size=.8)
        g = f(0)
        t.at("At the start, it's steep", FadeIn(g), self.go(g, f), rt=2.4)

    # ============================================================ 4 - law
    def lawq(self, at=(0, 1.3), size=110):
        m = MathTex(r"\tan\theta(t)", "=", r"\tan\theta_0", "-", "c", r"\,t", font_size=size).move_to(pic(at))
        m[0].set_color(PUSH), m[2].set_color(EST), m[4].set_color(EST)
        return m

    def p_law_1(self, t):
        m = self.lawq((0, 1.0))
        self.show([], rt=.1)
        t.at("The tangent of theta", FadeIn(m[0]))
        t.at("The value at the start", FadeIn(m[1:3]))
        t.at("minus c times the time", FadeIn(m[3:]))
        t.at("the linear tangent law", FadeIn(T("linear tangent law", 0, -.8, 60, BEST)))
        t.at("over a flat ground", FadeIn(T("flat ground, no air: the best", 0, -1.9, 44, GREY_A)))

    def p_law_2(self, t):
        w, P, o = self.wall()
        self.show([], rt=.1)
        t.at("in front of a wall", FadeIn(w), FadeIn(ok(T("1 m", -3.0, -2.5, 40, GREY_A))))
        b = self.beam(P, o, .82)
        t.at("Point the light", FadeIn(b))
        t.at("how high the light is", FadeIn(ok(DoubleArrow(P(0) + [.4, 0, 0], P(.82) + [.4, 0, 0], color=PUSH, buff=0, stroke_width=7, tip_length=.25))), FadeIn(ok(tex(r"\tan\theta", size=80, color=PUSH).move_to([.2, -.4, 0]))))
        t.at("let the light slide down", self.go(b, lambda a: self.beam(P, o, .82 - .7 * a)), rt=3.0)
        t.at("nothing gets you up there", FadeIn(T("constant speed", 4.2, .8, 44, BEST)), FadeIn(T("that's the law", 4.2, -.2, 46)))

    def p_law_3(self, t):
        w, P, o = self.wall()
        self.show([FadeIn(w)], rt=.3)
        q = [light(s) for s in (0, 100, 200, 300, 400)]
        t.at("eighty two centimetres", FadeIn(self.beam(P, o, q[0])), FadeIn(T("start: 82 cm, 39°", 3.7, 1.5, 44, EST)))
        t.at("sixteen centimetres", *[FadeIn(self.beam(P, o, a, .1).set_stroke(opacity=.45)) for a in q[1:]], FadeIn(T("16 cm per 100 s", 3.7, .3, 44)))
        t.at("only twelve centimetres", FadeIn(self.beam(P, o, light(WALL[2]))), FadeIn(T("end: 12 cm, 7°", 3.7, -.9, 44, BEST)))

    def p_law_4(self, t):
        w, P, o = self.wall()
        self.show([FadeIn(w), FadeIn(self.beam(P, o, .5))], rt=.3)
        t.at("the angle fall evenly", FadeIn(self.ang(o, 0, np.degrees(np.arctan2(3.2 * .5, 3.2)), 1.5, PUSH)), FadeIn(T("the angle, too?", 3.6, .4, 58, EST)))

    def p_law_5(self, t):
        g, P = self.graph((0, 440), (0, 46), (20, 40), xname="time (s)", yname="pitch angle (°)", o=(-5.6, -2.1), w=6.8, h=3.9)
        x = np.linspace(0, 438, 90)
        self.show([FadeIn(g)], rt=.3)
        t.at("In the first hundred", Create(ok(self.curve(P, x, np.degrees(np.arctan(light(x))), PUSH, 8))), FadeIn(T("first 100 s: 6°", 4.2, 1.4, 44)))
        t.at("In the fourth hundred", FadeIn(self.zone(P, 300, 400, 0, 44, PUSH)), FadeIn(T("fourth 100 s: 8.6°", 4.2, .5, 42, PUSH)))
        t.at("the angle is a curve", FadeIn(ok(DashedLine(P(0, ANG[0]), P(438.8, ANG[-1]), color=GREY_A, stroke_width=5))), FadeIn(T("a curve, no line", 4.2, -.9, 44, RED)))

    def p_law_6(self, t):
        self.show([FadeIn(self.lawq((0, 1.5)))], rt=.4)
        t.at("There's no thrust", FadeIn(T("no thrust in it, no mass", 0, .1, 52, EST)))
        t.at("for a strong engine", FadeIn(self.ship((-3.6, -1.5), 30, 1.5)), FadeIn(self.ship((3.6, -1.5), 30, .7)))
        t.at("Only the two numbers", FadeIn(T("same form", 0, -1.5, 48, BEST)))

    def p_law_7(self, t):
        self.show([], rt=.1)
        t.at("does matter", FadeIn(self.land_()), FadeIn(self.x_([3.8, -1.8, 0], RED)), FadeIn(ok(T("exactly there", 3.8, -1.1, 40, RED))))
        t.at("one line divided by another", FadeIn(tex(r"\tan\theta = \frac{\text{a line in } t}{\text{a line in } t}", size=88, color=EST).move_to([-1.2, 1.2, 0])))
        t.at("the bilinear tangent law", FadeIn(T("bilinear tangent law", -2.2, -.8, 48, BEST)))

    def p_law_8(self, t):
        self.show([], rt=.1)
        t.at("The guidance of the Saturn", FadeIn(self.block("Saturn V: IGM", (-3.4, 1.0), GREY_A, 5.4, 1.4, 48)))
        t.at("the one of the Space Shuttle", FadeIn(self.block("Shuttle: PEG", (3.4, 1.0), GREY_A, 5.4, 1.4, 48)))
        t.at("Both were based", FadeIn(T("this law, flat ground", 0, -.7, 52, BEST)))
        t.at("the newest big rockets", FadeIn(T("SLS: a relative", 0, -1.8, 46, EST)))

    def p_law_9(self, t):
        self.show([FadeIn(ok(Rectangle(width=13.2, height=2.3, stroke_width=0, fill_color="#1f4f8f", fill_opacity=.45).move_to([0, -1.9, 0]))), FadeIn(ok(Line([-6.6, -3.0, 0], [6.6, -3.0, 0], color=GROUND, stroke_width=8)))], rt=.4)
        t.at("it follows a stored table", FadeIn(ok(ArcBetweenPoints([-5.6, -2.9, 0], [-3.6, -.75, 0], angle=-.5, color=EST, stroke_width=9))), FadeIn(ok(T("thick air: a table, α = 0", 1.2, -1.9, 44, EST))))
        t.at("the smart guidance", FadeIn(ok(ArcBetweenPoints([-3.6, -.75, 0], [4.2, 1.5, 0], angle=-.55, color=BEST, stroke_width=9))), FadeIn(ok(T("vacuum: the law", 2.8, .1, 44, BEST))))
        t.at("forty three kilometres", FadeIn(ok(T("Shuttle: 43 km", -4.7, .0, 36, GREY_A))))

    def p_law_10(self, t):
        self.show([FadeIn(self.lawq((0, .9), 120))], rt=.4)
        t.at("Two numbers describe", FadeIn(T("two numbers", 0, -1.2, 60, EST)))

    # ============================================================ 5 - aim
    def knobs(self, y=.3, a=(0, 0, 0)):
        return [self.knob((x, y), n, q) for x, n, q in zip((-5.2, -2.7, -.2), ("start", "slide", "stop"), a)]

    def p_aim_1(self, t):
        k = self.knobs()
        self.show([], rt=.1)
        for q, c, w, y in zip(k, ("How steep do we start", "How fast does the light", "when do we switch off"), (r"\tan\theta_0", "c", "t_f"), (1.5, .3, -.9)):
            t.at(c, FadeIn(q), FadeIn(tex(w, size=88, color=EST).move_to([4.0, y, 0])))

    def p_aim_2(self, t):
        self.show([FadeIn(q) for q in self.knobs()], rt=.3)
        for c, w, y, k in (("The right height", "height: 20 km", 1.5, UPC), ("the right speed to the side", "side: 1700 m/s", .3, SPEED), ("climb or to fall", "up: 0 m/s", -.9, PULL)):
            t.at(c, FadeIn(T(w, 4.0, y, 48, k)))
        t.at("That fits", FadeIn(T("3 and 3", -2.7, -2.2, 50, BEST)))

    def p_aim_3(self, t):
        self.show([], rt=.1)
        t.at("We're at the right height", FadeIn(T("height: right", -3.0, .9, 52, BEST)), FadeIn(T("speed: right", -3.0, -.3, 52, BEST)))
        t.at("Isn't that good", FadeIn(self.ship((3.4, .2), 25, 1.6)), FadeIn(T("still climbing: good?", 0, -1.9, 52, EST)))

    def p_aim_4(self, t):
        o = np.array([-1.6, -.2, 0])
        self.show([FadeIn(self.moon(o[:2], 1.5))], rt=.3)
        t.at("for one moment only", FadeIn(ok(DashedVMobject(Circle(1.85, color=BEST, stroke_width=6).move_to(o), 40))), FadeIn(ok(T("wanted", 1.6, -1.6, 42, BEST))))
        orb = Conic(1.0, .22)
        s = On(orb, (o[0], o[1]), 1.98, 200 * D)
        t.at("higher and higher", FadeIn(ok(s.path(RED, 7))))
        t.at("not the one that you wanted", FadeIn(T("another orbit", 4.3, .9, 48, RED)))

    def basket(self, at):
        x, y = at
        return ok(VGroup(Ellipse(width=1.5, height=.4, color=UPC, stroke_width=8).move_to([x, y, 0]), *[Line([x + a, y - .1, 0], [x + .55 * a, y - .95, 0], color=GREY_A, stroke_width=4) for a in (-.7, -.35, 0, .35, .7)]))

    def throw(self, h, end, color):
        a = np.array([-5.6, -1.6, 0])
        b = pic(end)
        s = np.linspace(0, 1, 40)
        return ok(VMobject(color=color, stroke_width=6).set_points_as_corners([a + q * (b - a) + np.array([0, 4 * h * q * (1 - q), 0]) for q in s]))

    def p_aim_5(self, t):
        self.show([FadeIn(self.basket((3.2, .3)))], rt=.3)
        t.at("look where we arrive", FadeIn(T("fly, look, correct", -3.2, 2.0, 50, EST)))
        t.at("The first throw misses", Create(self.throw(1.5, (5.6, -.9), RED)))
        t.at("and you correct", Create(self.throw(1.3, (3.2, .45), BEST)))

    def p_aim_6(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("Forty five degrees", FadeIn(ok(T("45°", -4.9, 2.1, 46, EST))))
        t.at("five hundred and thirty four seconds", FadeIn(ok(T("534 s", -2.9, 2.1, 46, EST))))
        t.at("the result is terrible", Create(self.track((-6.0, -2.1), .0135, THROW, RED, 8, up=2.4)), FadeIn(self.x_(pic((-6.0, -2.1)) + .0135 * np.array([BESTWAY[0, -1] / 1000, 2.4 * 20, 0]), BEST)))
        t.at("kilometres too high", FadeIn(T("+ 104 km", 4.0, 1.3, 54, UPC)))
        t.at("per second too fast", FadeIn(T("+ 339 m/s", 4.0, .2, 54, SPEED)))
        t.at("more than five hundred", FadeIn(T("climbs: 534 m/s", 4.0, -.9, 48, PULL)))

    def p_aim_7(self, t):
        k = self.knobs()
        self.show([FadeIn(q) for q in k], rt=.3)
        r = [T(n, 4.6, y, 44, c) for n, y, c in (("height", 1.5, UPC), ("side", .3, SPEED), ("up", -.9, PULL))]
        t.at("changes all three", *[FadeIn(q) for q in r], *[FadeIn(ok(Line([.7, .3, 0], [3.3, y, 0], color=GREY_B, stroke_width=4))) for y in (1.5, .3, -.9)], FadeIn(T("which way?", -2.7, -2.2, 54, EST)))

    def p_aim_8(self, t):
        k = self.knob((-5.2, .3), "start", 0)
        self.show([FadeIn(k)], rt=.3)
        t.at("a tiny bit", self.go(k, lambda a: self.knob((-5.2, .3), "start", .45 * a)), FadeIn(ok(T("+", -4.2, 1.0, 56, EST))))
        c = [VGroup(*[ok(Square(.85, color=k, fill_color=k, fill_opacity=.45, stroke_width=3).move_to([-1.2 + 1.0 * j, 1.3 - 1.0 * i, 0])) for i, k in enumerate((UPC, SPEED, PULL))]) for j in range(3)]
        t.at("the three results change", FadeIn(c[0]))
        t.at("Then the second knob", FadeIn(c[1]))
        t.at("and the third one", FadeIn(c[2]))
        t.at("the Jacobian", FadeIn(T("Jacobian", 4.2, .9, 56, EST)), FadeIn(T("9 slopes", 4.2, 0, 44)))

    def p_aim_9(self, t):
        self.show([], rt=.1)
        t.at("Newton's method", FadeIn(tex(r"\mathbf p \leftarrow \mathbf p - J^{-1}\,\mathbf F(\mathbf p)", size=104, color=EST).move_to([0, 1.2, 0])))
        for w, c, x in (("turn", "You turn the knobs", -4.2), ("fly", "you fly again", 0), ("look", "you look again", 4.2)):
            t.at(c, FadeIn(self.block(w, (x, -.9), WHITE, 2.6, 1.2, 50)), *([FadeIn(ok(arrow2([x - 2.8, -.9, 0], [x - 1.4, -.9, 0], WHITE, sw=7, tip=.24)))] if x > -4 else []))

    def p_aim_10(self, t):
        self.show([], rt=.1)
        t.at("A hundred thousand metres", FadeIn(self.bar(-3.6, -1.8, 3.6, UPC, "metres", "100 000", 1.7, 44)))
        t.at("five hundred metres per second", FadeIn(self.bar(-.6, -1.8, .05, SPEED, "metres/s", "500", 1.7, 44)))
        t.at("divide each miss", FadeIn(tex(r"\frac{\text{miss}}{\text{typical size}}", size=92, color=BEST).move_to([4.0, .3, 0])))

    def p_aim_11(self, t):
        a = np.array([-5.4, -.2, 0])
        self.show([FadeIn(ok(Dot(a, radius=.16, color=EST)))], rt=.2)
        t.at("jump too far", FadeIn(ok(arrow2(a, [5.0, -.2, 0], RED, sw=10, tip=.3))), FadeIn(T("too far: t < 0", 3.6, .7, 48, RED)))
        t.at("take only half", FadeIn(ok(arrow2(a + [0, -.7, 0], [-.2, -.9, 0], PUSH, sw=10, tip=.3))), FadeIn(ok(T("half", .8, -.9, 44, PUSH))))
        t.at("half of that again", FadeIn(ok(arrow2(a + [0, -1.4, 0], [-2.8, -1.6, 0], BEST, sw=10, tip=.3))), FadeIn(ok(T("half again", -1.3, -1.6, 44, BEST))))

    def p_aim_12(self, t):
        g, P = self.graph((0, 10), (0, 6), (), xname="knob", yname="result", o=(-5.8, -2.2), w=6.6, h=4.0)
        x = np.linspace(.3, 9.7, 70)
        n = np.random.default_rng(6).normal(0, .38, 70)
        self.show([FadeIn(g)], rt=.3)
        t.at("Your tiny turn", FadeIn(ok(DashedLine(P(.3, 1.2), P(9.7, 4.6), color=GREY_A, stroke_width=5))))
        t.at("If your simulation is sloppy", FadeIn(ok(self.curve(P, x, 1.2 + 3.4 * (x - .3) / 9.4 + n, RED, 5))), FadeIn(T("sloppy: noise", 4.1, 1.2, 48, RED)))
        t.at("much more exactly", FadeIn(ok(Line(P(.3, 1.2), P(9.7, 4.6), color=BEST, stroke_width=8))), FadeIn(T("exact: a slope", 4.1, 0, 48, BEST)))

    def p_aim_13(self, t):
        self.show([FadeIn(self.land_())], rt=.1)
        o, k, up = (-6.0, -2.1), .031, 3.6
        f = self.flyer(o, k, BESTWAY, lambda a: np.degrees(np.arctan(light(a * WALL[2]))), up=up, size=.75)
        g = f(0)
        t.at("Thirty nine degrees", FadeIn(g), self.go(g, f), FadeIn(ok(T("39°", -5.3, -.4, 42, EST))), rt=2.6)
        t.at("exactly at twenty kilometres", FadeIn(ok(T("20 km, 1700 m/s", 4.0, 1.4, 42, BEST))))
        t.at("seven minutes and nineteen", FadeIn(T("ours: 7 min 19 s", -2.4, 1.9, 48)))
        t.at("seven minutes and eighteen", FadeIn(T("Apollo 11: 7 min 18 s", 3.2, -1.3, 44, GREY_A)))

    def p_aim_14(self, t):
        self.show([FadeIn(q) for q in self.knobs(.8)], rt=.3)
        t.at("Fly the ascent", FadeIn(T("fly", 4.0, 1.4, 54)))
        t.at("look at the miss", FadeIn(T("look", 4.0, .4, 54)))
        t.at("let Newton correct", FadeIn(T("correct with Newton", 3.8, -.6, 40, EST)))

    # ============================================================ 6 - round
    def p_round_1(self, t):
        o = np.array([-1.6, -3.9, 0])
        R = 4.4
        self.show([FadeIn(ok(Arc(R, 25 * D, 130 * D, color=MOON_, stroke_width=11, arc_center=o)))], rt=.4)
        s = o + [0, R + .75, 0]
        fall = lambda v, n: [s + np.array([v * q, -.55 * q * q, 0]) for q in np.linspace(0, n, 40)]  # noqa: E731
        t.at("it falls down", Create(ok(VMobject(color=GREY_A, stroke_width=6).set_points_as_corners(fall(.9, 1.22)))))
        t.at("it falls further away", Create(ok(VMobject(color=PUSH, stroke_width=6).set_points_as_corners(fall(1.9, 1.62)))))
        t.at("the ground bends away", Create(ok(Arc(R + .75, 90 * D, -62 * D, color=BEST, stroke_width=8, arc_center=o))))
        t.at("That's an orbit", FadeIn(T("an orbit", 4.8, 1.1, 54, BEST)))

    def p_round_2(self, t):
        self.show([], rt=.1)
        t.at("the less you feel gravity", FadeIn(tex(r"g", r"\ -\ ", r"\frac{v^2}{r}", size=130).move_to([0, 1.1, 0])))
        t.at("the centrifugal term", FadeIn(T("centrifugal term", 0, -1.2, 56, EST)))
        t.at("our flat Moon doesn't", FadeIn(T("missing on the flat Moon", 0, -2.1, 46, RED)))

    def p_round_3(self, t):
        self.show([FadeIn(tex(r"\frac{v^2}{r}", size=130, color=EST).move_to([-3.6, .6, 0]))], rt=.4)
        t.at("One tenth", FadeIn(T("a tenth?", 2.0, 1.3, 58)))
        t.at("maybe half", FadeIn(T("a half?", 2.0, .1, 58)))

    def p_round_4(self, t):
        self.show([], rt=.1)
        t.at("the term is one point six six", FadeIn(self.bar(-4.2, -1.8, 1.66 * 1.9, EST, "v²/r", "1.66", 1.6, 46)))
        t.at("Gravity is one point six two", FadeIn(self.bar(-1.2, -1.8, 1.62 * 1.9, PULL, "gravity", "1.62", 1.6, 46)))
        t.at("nothing pulls us", FadeIn(T("no pull left", 3.7, 1.0, 54, BEST)))
        t.at("our flat Moon still pulls", FadeIn(T("flat Moon: full pull", 3.7, -.3, 44, RED)))

    def p_round_5(self, t):
        g, P = self.graph((0, 1750), (0, 1.9), (.5, 1, 1.5), xname="speed (m/s)", yname="v²/r (m/s²)", o=(-5.6, -2.1), w=6.8, h=3.9)
        x = np.linspace(0, 1700, 80)
        self.show([FadeIn(g), FadeIn(ok(DashedLine(P(0, 1.62), P(1750, 1.62), color=PULL, stroke_width=6))), FadeIn(ok(T("gravity", P(500, 0)[0], P(0, 1.62)[1] + .35, 38, PULL)))], rt=.3)
        t.at("At four hundred metres", FadeIn(ok(Dot(P(400, 400 ** 2 / 1738e3), radius=.15, color=EST))), FadeIn(T("400 m/s: 0.09", 4.2, 1.2, 46)))
        t.at("At eight hundred", FadeIn(ok(Dot(P(800, 800 ** 2 / 1738e3), radius=.15, color=EST))), FadeIn(T("800 m/s: 0.37", 4.2, .3, 46)))
        t.at("grows with the square", Create(ok(self.curve(P, x, x ** 2 / 1738e3, EST, 8))), FadeIn(T("1700 m/s: 1.66", 4.2, -.6, 46, EST)))

    def p_round_6(self, t):
        self.show([FadeIn(self.land_())], rt=.2)
        o, k, up = (-6.0, -2.1), .028, 3.2
        t.at("our perfect program", FadeIn(self.track(o, k, BESTWAY, BEST, 7, up=up)), FadeIn(ok(T("flat: 20 km", 4.6, -.4, 40, BEST))))
        t.at("but at thirty nine", Create(self.track(o, k, ROUND, RED, 8, up=up)), FadeIn(ok(T("round: 39 km", 4.8, 1.5, 40, RED))))
        t.at("almost two hundred", FadeIn(T("climbs with 197 m/s", -2.6, 1.8, 46, RED)))

    def p_round_7(self, t):
        self.show([FadeIn(self.lawq((0, .9), 110).set_opacity(.5))], rt=.3)
        t.at("for nothing", FadeIn(T("useless?", 0, -1.2, 70, EST)))

    def p_round_8(self, t):
        self.show([], rt=.1)
        t.at("only the numbers are wrong", FadeIn(self.lawq((0, 1.8), 84)), FadeIn(T("form: good, numbers: wrong", 0, .7, 48)))
        t.at("again and again", *[FadeIn(self.block("calculate", (x, -.8), EST, 3.0, 1.1, 42)) for x in (-4.6, 0, 4.6)], *[FadeIn(ok(arrow2([x, -.8, 0], [x + 1.4, -.8, 0], WHITE, sw=6, tip=.22))) for x in (-3.0, 1.6)])
        t.at("about every two seconds", FadeIn(T("Shuttle: every 1.94 s", 0, -2.3, 48, BEST)))

    def p_round_9(self, t):
        a, b = np.array([-5.6, -1.8, 0]), np.array([4.6, 1.4, 0])
        m = np.array([-2.0, -1.8, 0])
        self.show([FadeIn(ok(VMobject(color=GREY_B, stroke_width=12).set_points_as_corners([a, m, [-2.0, 1.4, 0], b]))), FadeIn(self.x_(b, BEST))], rt=.4)
        t.at("a wrong turn", FadeIn(ok(Line(m, [1.2, -1.8, 0], color=RED, stroke_width=12))), FadeIn(ok(Dot([1.2, -1.8, 0], radius=.2, color=EST))))
        t.at("makes a new one", FadeIn(ok(VMobject(color=BEST, stroke_width=12).set_points_as_corners([[1.2, -1.6, 0], [1.2, -.3, 0], [4.6, -.3, 0], [4.6, 1.2, 0]]))), FadeIn(T("a new way from here", 3.6, -2.4, 42, BEST)))

    def p_round_10(self, t):
        self.show([], rt=.1)
        t.at("closed loop guidance", FadeIn(self.card(["closed loop", "looks where it is", "calculates again"], (-3.3, .4, 0), 5.2, 46, BEST)))
        t.at("that's open loop", FadeIn(self.card(["open loop", "a stored table", "doesn't look"], (3.3, .4, 0), 5.2, 46, RED)))

    def p_round_11(self, t):
        self.show([FadeIn(self.land_())], rt=.2)
        o, k, up = (-6.0, -2.1), .028, 4.0
        t.at("one degree too steep", FadeIn(self.track(o, k, BESTWAY, BEST, 7, up=up)), FadeIn(self.track(o, k, STEEP, RED, 7, up=up)), FadeIn(T("start: 1° too steep", -2.6, 2.0, 46, RED)))
        t.at("seven kilometres too high", FadeIn(ok(T("+ 7 km", 4.3, .9, 50, RED))))

    def p_round_12(self, t):
        hill = [[-6.5, -2.2, 0], [-1.0, -2.2, 0], [.2, -1.3, 0], [1.2, -.7, 0], [2.4, -1.5, 0], [3.4, -2.2, 0], [6.5, -2.2, 0]]
        self.show([FadeIn(ok(VMobject(color=MOON_, stroke_width=9).set_points_smoothly(hill)))], rt=.3)
        t.at("almost along the ground", FadeIn(ok(arrow2([-4.6, -1.8, 0], [.2, -1.5, 0], RED, sw=8, tip=.28))), FadeIn(ok(T("least fuel", -3.0, -1.2, 40, RED))))
        t.at("for ten seconds", FadeIn(ok(VMobject(color=BEST, stroke_width=9).set_points_smoothly([[-4.9, -1.9, 0], [-4.9, -.6, 0], [-3.8, .8, 0], [.5, 1.7, 0], [4.6, 2.0, 0]]))), FadeIn(ok(T("first 10 s: up", -2.2, 0, 44, BEST))))
        t.at("there are hills", FadeIn(ok(T("hills", 1.2, -.1, 46, GREY_A))))

    def p_round_13(self, t):
        self.show([FadeIn(self.lawq((0, 1.2), 104))], rt=.3)
        t.at("the flat picture gets wrong", FadeIn(T("near orbital speed: wrong numbers", 0, -.4, 46, RED)))
        t.at("again and again", FadeIn(T("so: again and again, until the end", 0, -1.6, 48, BEST)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False))], rt=.1)
        t.at("the nose in the wind", FadeIn(T("thick air: α = 0", 3.5, 1.6, 48, SPEED)))
        t.at("gravity bends it", *[FadeIn(self.track(self.FO, self.FK, FAN[g][2:], self.FC[g], 7)) for g in FAN], FadeIn(T("gravity turn", 3.5, .5, 48, BEST)))
        t.at("decides the whole turn", FadeIn(T("the kick decides", 3.5, -.6, 48, RED)))

    def p_recap_2(self, t):
        self.show([FadeIn(self.land_())], rt=.2)
        t.at("The best way is the fastest", FadeIn(T("fastest = least fuel", 0, 2.0, 50, BEST)))
        t.at("An early push upwards", FadeIn(self.track((-6.0, -2.1), .036, BESTWAY, BEST, 8, up=3.6)))
        t.at("So you start steep", FadeIn(self.ship((-4.6, -.9), 45, .9)), FadeIn(self.ship((3.8, .35), 8, .9)))

    def p_recap_3(self, t):
        w, P, o = self.wall()
        b = self.beam(P, o, .82)
        self.show([FadeIn(w), FadeIn(b)], rt=.3)
        t.at("slides down a wall", self.go(b, lambda a: self.beam(P, o, .82 - .7 * a)), rt=2.4)
        t.at("a straight line in time", FadeIn(self.lawq((3.4, .6), 66)))

    def p_recap_4(self, t):
        self.show([], rt=.1)
        self.rows(t, [("flying in the computer", "fly in the computer", WHITE), ("looking at the miss", "look at the miss", WHITE), ("correcting it with Newton", "correct with Newton", EST), ("again and again", "again and again on the way", BEST)], 0, 1.5, 1.1, 52)

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["notebook", "fly the turn", "hit your target", "try a straight angle"], (-3.4, 0, 0), 5.4, 42, EST)))
        t.at("On paper", FadeIn(self.card(["paper", "D1: round planet", "D2: the law"], (3.4, 0, 0), 5.0, 42, BEST)))

    def p_recap_6(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("somebody has to land", FadeIn(self.ship((-1.6, .9), 125, 1.2)), FadeIn(self.x_([2.2, -2.0, 0], RED)))
        t.at("where you arrive, exactly", FadeIn(T("exactly there", 4.5, -1.3, 44, RED)))
        t.at("no speed at all", FadeIn(T("speed 0", 4.5, -.4, 44, SPEED)))
        t.at("the next lecture", FadeIn(T("next: landing", 0, 2.1, 56, EST)))
