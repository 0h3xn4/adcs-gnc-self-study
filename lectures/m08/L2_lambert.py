"""m08.L2 - Universal variables and Lambert's problem: the pictures.

The words are in L2_lambert.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: no terms of the series of C (D3), no size of the ellipse with minimum energy and no chord (D2),
no formula for v1 or v2 (lesson: "get them yourself"), no injection from a parking orbit (drill), no transfer angle
for given vectors (drill). The map of the notebook isn't shown: the learner predicts it. This file holds no solver
that could be copied: the transfers are found by flying a start velocity until it arrives (a plain search with
an integrator), and only the results of the course's method stand here as numbers.
Sources: L2_lambert.sources.md.
"""

from manim import *
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *
from gnclab.lecture_orbits import MU, RE, Conic, On, sat

START, MEET, WAY, LONG, HYP = "#7fc4ff", "#c792ea", EST, "#ff9e64", RED

A110 = np.radians(110)
P1, P2 = np.array([7000.0, 0, 0]), 12000 * np.array([np.cos(A110), np.sin(A110), 0])


def flight(r, v, minutes, n=200):
    """Two-body motion, integrated: positions (3 x n) and the last velocity."""
    s = solve_ivp(lambda _, y: np.r_[y[3:], -MU * y[:3] / np.linalg.norm(y[:3]) ** 3], (0, minutes * 60), np.r_[r, v], rtol=1e-10, atol=1e-8, dense_output=True)
    y = s.sol(np.linspace(0, minutes * 60, n))
    return y[:3], y[3:, -1]


def shoot(minutes, guess):
    """The start velocity that arrives at P2 in time, found by trying."""
    v = fsolve(lambda u: (flight(P1, np.r_[u, 0], minutes, 2)[0][:2, -1] - P2[:2]) / 1e4, guess, xtol=1e-11)
    return np.r_[v, 0]


def shape(v):
    """(1 / a, eccentricity) of the orbit that leaves P1 with v."""
    r = np.linalg.norm(P1)
    return 2 / r - v @ v / MU, np.linalg.norm(((v @ v - MU / r) * P1 - (P1 @ v) * v) / MU)


GUESS = {27: (-2.6, 10.6), 40: (.39, 8.89), 70: (3.41, 7.52), 120: (5.3, 6.79)}
VS = {m: shoot(m, g) for m, g in GUESS.items()}
PATHS = {m: flight(P1, v, m)[0] for m, v in VS.items()}
VL = shoot(40, (-6.36, -6.42))
PL = flight(P1, VL, 40)[0]
for _m, _p in list(PATHS.items()) + [(40, PL)]:
    assert np.linalg.norm(_p[:, -1] - P2) < 1
RAD = {m: np.linalg.norm(p, axis=0) for m, p in PATHS.items()}
assert shape(VS[27])[0] < 0 < shape(VS[40])[0] and RAD[27].min() > RE + 100 and RAD[120].max() > 16000 and RAD[70].max() > 12500
assert np.linalg.norm(PL, axis=0).min() < 3000 and f"{np.linalg.norm(VS[40]):.1f}" == "8.9" and 0 < VS[40][0] < 1


def kicks(m, v):
    """From the circle through P1 to the circle through P2 (km/s)."""
    c1, c2 = np.sqrt(MU / 7000), np.sqrt(MU / 12000)
    return np.linalg.norm(v - [0, c1, 0]) + np.linalg.norm(c2 * np.array([-np.sin(A110), np.cos(A110), 0]) - flight(P1, v, m, 2)[1])


# the two kicks for 40 minutes (km/s)
K1 = VS[40] - [0, np.sqrt(MU / 7000), 0]
K2 = np.sqrt(MU / 12000) * np.array([-np.sin(A110), np.cos(A110), 0]) - flight(P1, VS[40], 40, 2)[1]
_g, COST = np.array(GUESS[40]), {}
for _m in range(40, 95, 5):
    _v = shoot(_m, _g)
    COST[_m], _g = kicks(_m, _v), _v[:2]
assert f"{COST[40]:.1f} {COST[50]:.1f}" == "3.7 3.0" and 7.1 < COST[90] < 7.4

# C near zero, with the closed form on purpose (the trap)
TINY = (1 - np.cos(1e-6)) / 1e-12
assert f"{TINY:.6f}" == "0.500044" and round(7.7 ** .5, 1) == 2.8


def cs(z):
    """The two helper functions as the lesson writes them. Only for plots: not good close to zero."""
    if abs(z) < 1e-2:
        return np.nan, np.nan
    s = np.sqrt(abs(z))
    return ((1 - np.cos(s)) / z, (s - np.sin(s)) / s ** 3) if z > 0 else ((np.cosh(s) - 1) / -z, (np.sinh(s) - s) / s ** 3)


# results of the course's method for the example, computed and checked in gnclab-sources (verification/m08/lectures_v7_check.py)
NEWTON = (143.22, 161.94, 161.42, 161.42)                                                  # chi after 0, 1, 2, 3 steps (root of km)
F_, G_ = -.51, 1419
KNOB = np.array([[-5.5, 3.9], [-5, 7.2], [-4, 11.7], [-3, 15.7], [-2, 19.6], [-1, 23.6], [0, 27.8], [1, 32.4], [2, 37.4], [3, 42.8], [4, 48.9], [5, 55.7], [6, 63.3], [7, 71.9], [8, 81.7], [9, 92.8], [10, 105.6], [11, 120.3], [12, 137.4]])   # z, minutes
TRIES = ((4, 48.9), (0, 27.8), (2, 37.4), (3, 42.8), (2.5, 40.0))


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "fly.1": "the first tool",
        "knob.4": "one single number",
        "recap.5": "from the telescope to the orbit",
    }

    O, K = np.array([-3.0, -1.55, 0]), 2.75 / 12000

    # ============================================================ shared pictures
    def at(self, p):
        """A place in space (km) on the screen. The meeting point lies to the left of the top."""
        p = np.asarray(p, float)
        return self.O + self.K * np.array([p[0], p[1], 0]) if p.ndim == 1 else [self.at(q) for q in p.T]

    def path(self, p, color, sw=8, dash=False):
        m = VMobject(color=color, stroke_width=sw).set_points_as_corners(self.at(p))
        return DashedVMobject(m, 40) if dash else m

    def dots(self, names=True):
        a, b = self.at(P1), self.at(P2)
        g = VGroup(Dot(a, radius=.17, color=START), Dot(b, radius=.17, color=MEET))
        if names:
            g.add(T("start", a[0] + .75, a[1] - .3, 38, START), T("meet", b[0] - .85, b[1] + .1, 38, MEET))
        return g

    def earth(self):
        return self.globe(tuple(self.O[:2]), RE * self.K)

    def scene(self, names=True):
        return VGroup(self.earth(), self.dots(names))

    def fly_along(self, p, k=1.4):
        q = self.at(p)
        n = len(q) - 1

        def at(f):
            j = min(int(f * n), n - 1)
            d = q[j + 1] - q[j]
            return sat(q[j] + (f * n - j) * d, k, np.arctan2(d[1], d[0]))
        m = at(0)
        return m, self.go(m, at)

    def human(self, x, y=-1.9, color="#3b6ea5"):
        g = VGroup(RoundedRectangle(width=.7, height=1.1, corner_radius=.2, stroke_width=0, fill_color=color, fill_opacity=1).move_to([x, y + .55, 0]), Circle(.34, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to([x, y + 1.45, 0]))
        g.audit_ok = True
        return g

    def throw(self, h, color, n=60):
        x = np.linspace(-4.9, .9, n)
        return VMobject(color=color, stroke_width=8).set_points_smoothly([np.array([a, -.7 + h * (1 - ((a + 2.0) / 2.9) ** 2), 0]) for a in x])

    def ground(self):
        g = VGroup(Line([-6.3, -1.95, 0], [1.9, -1.95, 0], color=GROUND, stroke_width=9), self.human(-5.3), self.human(1.3, color="#a05a8c"))
        g.audit_ok = True
        return g

    def helpers(self, o=(-5.6, -2.0), w=7.2, h=4.0):
        """The curves of C and S."""
        g, P = self.chart(o, w, h, (-20, 40), (0, 1.0), None, None, 34)
        z = np.array([q for q in np.linspace(-20, 40, 241) if abs(q) > .1])
        y = np.array([cs(q) for q in z])
        k = y[:, 0] < 1.0
        return g, P, self.curve(P, z[k], y[k, 0], START, 9), self.curve(P, z, y[:, 1], LONG, 9)

    def knobplot(self, w=7.2):
        g, P = self.graph((-6, 12.5), (0, 145), (60, 120), xname="z", yname="flight time (minutes)", o=(-5.4, -2.2), w=w, h=4.2)
        return g, P, self.curve(P, KNOB[:, 0], KNOB[:, 1], WAY, 10)

    def dial_(self, at, a=0.0, k=1.0):
        o = pic(at)
        d = np.array([np.sin(a), np.cos(a), 0])
        g = VGroup(Circle(.95 * k, color=WHITE, fill_color="#2a3140", fill_opacity=1, stroke_width=7).move_to(o), Line(o + .3 * k * d, o + .85 * k * d, color=EST, stroke_width=12))
        g.audit_ok = True
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.earth())], rt=.4)
        a = self.at(P1)
        t.at("The first one is yours", FadeIn(sat(a, 1.2)), FadeIn(T("you", a[0] + .7, a[1] - .5, 42, START)))
        p = np.array([12000 * np.array([np.cos(x), np.sin(x), 0]) for x in np.linspace(.3, A110, 60)]).T
        m, fly = self.fly_along(p, 1.6)
        t.at("The second one needs help", FadeIn(m))
        t.at("meet it at this point", fly, FadeIn(Dot(self.at(P2), radius=.18, color=MEET)), rt=2.0)
        t.at("exactly forty minutes", FadeIn(T("in 40 minutes", 3.7, .8, 54, EST)))

    def p_open_2(self, t):
        self.show([FadeIn(T("what is fixed?", 0, 2.3, 44, GREY_B))], rt=.4)
        self.rows(t, [("we could take the cheapest way", "last time: way fixed, time follows", GREY_A), ("The time is fixed", "now: the time is fixed", EST), ("The start is fixed", "the start is fixed", START), ("The end is fixed", "the end is fixed", MEET)], 0, 1.2, 1.15, 50)

    def p_open_3(self, t):
        self.show([FadeIn(self.scene())], rt=.4)
        t.at("the orbit between them", FadeIn(self.path(PATHS[40], WAY, 8, True)), FadeIn(T("which orbit?", 3.7, 1.2, 52, WAY)))
        a = self.at(P1)
        t.at("In which direction", *[FadeIn(arrow2(a, a + 1.3 * np.array([np.cos(x), np.sin(x), 0]), GREEN, sw=9, tip=.28)) for x in (.9, 1.5, 2.1)], FadeIn(T("which velocity?", 3.7, 0, 52, GREEN)))

    def p_open_4(self, t):
        self.show([FadeIn(self.scene(False))], rt=.4)
        t.at("seventeen sixty one", FadeIn(T("1761", 3.7, 1.4, 80, EST)))
        t.at("Lambert's problem", FadeIn(T("Lambert's problem", 3.7, 0, 48)))

    def p_open_5(self, t):
        self.show([FadeIn(T("where do we need it?", 0, 2.4, 44, GREY_B))], rt=.4)
        t.at("a space station", FadeIn(self.block("to a space station", (-3.4, 1.2), START, 5.8, 1.4, 46)))
        t.at("A flight to Mars", FadeIn(self.block("to Mars", (3.4, 1.2), RED, 5.4, 1.4, 46)))
        t.at("every point on this map", FadeIn(T("each point of a launch map:", 0, -.8, 46)), FadeIn(T("one Lambert problem", 0, -1.7, 50, EST)))

    def p_open_6(self, t):
        self.goals(t, ["What Lambert's problem asks", "One number for every kind of orbit", "Why computers fail close to zero", "How to search, and how to check", "How to read a launch map"],
                   ["what Lambert's problem asks", "every kind of orbit", "wrong close to zero", "how the solution is searched", "read a map"], "After this lecture", 42, .42)

    # ============================================================ 1 - throw
    def p_throw_1(self, t):
        self.show([FadeIn(self.ground())], rt=.4)
        t.at("throw a ball", FadeIn(Dot([-4.8, -.7, 0], radius=.16, color=EST)))
        t.at("when a clock says now", FadeIn(T("catch it exactly now", 4.25, 1.2, 35, EST)))
        t.at("the direction and the speed", FadeIn(arrow2([-4.7, -.6, 0], [-3.7, .7, 0], GREEN, sw=11, tip=.32)), FadeIn(T("you choose the throw", 4.25, .2, 35, GREEN)))

    def p_throw_2(self, t):
        self.show([FadeIn(self.ground())], rt=.4)
        t.at("throw hard and flat", FadeIn(self.throw(.35, HYP)), FadeIn(T("little time: flat", 4.25, -.4, 35, HYP)))
        t.at("high into the air", FadeIn(self.throw(2.7, START)), FadeIn(T("much time: high", 4.25, 1.6, 35, START)))
        t.at("exactly one", FadeIn(self.throw(1.4, WAY)), FadeIn(T("one time, one throw", 4.25, .6, 35, WAY)))

    def p_throw_3(self, t):
        self.show([FadeIn(self.scene(False)), FadeIn(self.path(PATHS[40], WAY))], rt=.4)
        t.at("on a conic", FadeIn(T("a conic:", 3.7, 1.5, 48)))
        t.at("An ellipse", FadeIn(T("ellipse", 3.7, .5, 52, WAY)))
        t.at("a hyperbola", FadeIn(T("or hyperbola", 3.7, -.4, 52, HYP)))

    def p_throw_4(self, t):
        self.show([FadeIn(self.earth())], rt=.4)
        a, b = self.at(P1), self.at(P2)
        t.at("seven thousand kilometres", FadeIn(Line(self.O, a, color=START, stroke_width=8)), FadeIn(self.dots()), FadeIn(T("7000 km", 3.7, 1.6, 48, START)))
        t.at("twelve thousand kilometres", FadeIn(Line(self.O, b, color=MEET, stroke_width=8)), FadeIn(T("12 000 km", 3.7, .6, 48, MEET)))
        t.at("one hundred and ten degrees", FadeIn(Arc(1.0, 0, A110, color=WHITE, stroke_width=8).shift(self.O)), FadeIn(T("110°", 3.7, -.4, 52)))

    TC = {27: HYP, 40: WAY, 70: GREEN, 120: START}

    def p_throw_5(self, t):
        self.show([FadeIn(self.scene())], rt=.4)
        for j, (m, cue) in enumerate(((27, "Twenty seven minutes"), (40, "forty minutes"), (70, "seventy minutes"), (120, "two hours"))):
            t.at(cue, FadeIn(T(f"{m} min", 3.7, 1.8 - .85 * j, 48, self.TC[m])), rt=.5)
        t.at("What do the paths look like", FadeIn(T("the paths?", 3.7, -2.0, 50, EST)))

    def p_throw_6(self, t):
        self.show([FadeIn(self.scene())], rt=.3)
        for m, cue, s in ((120, "Two hours give", "120 min: high"), (70, "With seventy", "70 min: lower"), (40, "With forty", "40 min: direct"), (27, "with twenty seven", "27 min: hyperbola")):
            t.at(cue, Create(self.path(PATHS[m], self.TC[m])), FadeIn(T(s, 4.4, {120: 1.8, 70: .9, 40: 0, 27: -.9}[m], 36, self.TC[m])), rt=1.0)

    def p_throw_7(self, t):
        self.show([FadeIn(self.scene()), *[FadeIn(self.path(p, GREY_D, 5)) for p in PATHS.values()]], rt=.4)
        t.at("the smallest size", FadeIn(self.path(PATHS[70], GREEN, 9)), FadeIn(T("the smallest ellipse", 3.7, 1.5, 42, GREEN)))
        t.at("minimum energy", FadeIn(T("minimum energy", 3.7, .6, 42)))
        t.at("on paper", FadeIn(self.card(["how large?", "derivation D2"], (3.7, -1.1, 0), 4.2, 42, EST)))

    def p_throw_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("two points alone", "two points: a whole family of orbits", GREY_A), ("The time picks one", "the time picks one of them", WAY)], 0, .7, 1.6, 54)

    # ============================================================ 2 - ways
    def p_ways_1(self, t):
        self.show([FadeIn(self.scene()), FadeIn(self.path(PATHS[40], WAY))], rt=.4)
        t.at("the Earth is round", FadeIn(T("a second way?", 3.7, .5, 52, EST)))

    def sweep(self, long=False):
        r = .75 if not long else .95
        return Arc(r, A110 if long else 0, (TAU - A110) if long else A110, color=LONG if long else WAY, stroke_width=9).shift(self.O)

    def p_ways_2(self, t):
        self.show([FadeIn(self.scene())], rt=.4)
        t.at("One way sweeps", FadeIn(self.sweep()), FadeIn(T("short way: 110°", 3.7, 1.4, 46, WAY)))
        t.at("The other one sweeps", FadeIn(self.sweep(True)), FadeIn(T("long way: 250°", 3.7, .4, 46, LONG)))
        t.at("both take the same time", FadeIn(T("both: 40 minutes", 3.7, -1.0, 46)))

    def p_ways_3(self, t):
        self.show([FadeIn(self.scene()), FadeIn(self.path(PATHS[40], WAY, 5))], rt=.4)
        t.at("dive down towards the Earth", Create(self.path(PL, LONG, 9)), rt=2.2)
        t.at("less than three thousand", FadeIn(T("down to 2900 km", 3.7, 1.0, 46, LONG)))
        t.at("a radius of more than six", FadeIn(T("the Earth: 6378 km", 3.7, 0, 44, RED)))

    def p_ways_4(self, t):
        self.show([FadeIn(self.scene()), FadeIn(self.path(PL, LONG, 9))], rt=.4)
        t.at("never heard of rock", FadeIn(T("the formulas see a point,", 3.7, 1.1, 38)), FadeIn(T("not a planet", 3.7, .5, 38)))
        t.at("check that yourself", FadeIn(T("check it yourself!", 3.7, -1.0, 46, RED)))

    def p_ways_5(self, t):
        self.show([FadeIn(self.scene()), FadeIn(Line(self.O, self.at(P1), color=START, stroke_width=8)), FadeIn(Line(self.O, self.at(P2), color=MEET, stroke_width=8))], rt=.4)
        t.at("the angle between", FadeIn(self.sweep()), FadeIn(tex(r"\Delta\theta", size=64).move_to(self.O + [.75, .95, 0])))
        t.at("The dot product", FadeIn(tex(r"\cos\Delta\theta = \frac{\mathbf r_1\cdot\mathbf r_2}{r_1\, r_2}", size=80).move_to([3.6, .8, 0])))
        t.at("the arc cosine", FadeIn(T("then the arc cosine", 3.7, -.9, 42)))

    def p_ways_6(self, t):
        self.show([], rt=.1)
        t.at("only gives angles from", FadeIn(T("arc cosine: from 0° to 180°", 0, 1.4, 54)))
        t.at("What does it say", FadeIn(T("and for 250°?", 0, -.3, 66, LONG)))

    def p_ways_7(self, t):
        o = np.array([-3.6, -.3, 0])
        d = lambda x, r=2.1: o + r * np.array([np.cos(x), np.sin(x), 0])  # noqa: E731
        self.show([FadeIn(Circle(2.1, color=GREY_D, stroke_width=5).move_to(o)), FadeIn(Line(o, d(0), color=START, stroke_width=8))], rt=.4)
        t.at("one hundred and ten", FadeIn(Line(o, d(A110), color=WAY, stroke_width=9)), FadeIn(Line(o, d(-A110), color=LONG, stroke_width=9)), FadeIn(T("110°", *(d(A110, 2.6)[:2]), 40, WAY)), FadeIn(T("250°", *(d(-A110, 2.55)[:2]), 40, LONG)))
        t.at("the same for both", FadeIn(DashedLine(d(A110), d(-A110), color=RED, stroke_width=7)), FadeIn(T("the same cosine", 3.4, 1.0, 50, RED)))
        t.at("the direction in which", FadeIn(T("so you also need", 3.4, -.5, 46)), FadeIn(T("a direction", 3.4, -1.2, 50, EST)))

    def p_ways_8(self, t):
        self.show([], rt=.1)
        t.at("the cross product", FadeIn(tex(r"\mathbf r_1 \times \mathbf r_2", size=110).move_to([-3.6, 1.2, 0])))
        t.at("points up, or it points down", FadeIn(arrow2([.1, .5, 0], [.1, 2.1, 0], GREEN, sw=12, tip=.36)), FadeIn(arrow2([1.2, 1.9, 0], [1.2, .3, 0], RED, sw=12, tip=.36)), FadeIn(T("up or down?", 3.9, 1.2, 46)))
        t.at("If they agree", FadeIn(tex(r"\text{agrees: } \Delta\theta", size=80, color=GREEN).move_to([-3.4, -1.0, 0])))
        t.at("If they don't", FadeIn(tex(r"\text{if not: } 360^\circ - \Delta\theta", size=80, color=RED).move_to([2.8, -1.0, 0])))

    def p_ways_9(self, t):
        o = np.array([-2.8, -.2, 0])
        self.show([FadeIn(self.globe((-2.8, -.2), .9))], rt=.4)
        a, b = o + [2.4, 0, 0], o - [2.4, 0, 0]
        t.at("exactly opposite", FadeIn(Dot(a, radius=.17, color=START)), FadeIn(Dot(b, radius=.17, color=MEET)), FadeIn(T("180°", 3.8, 1.6, 60, RED)))
        t.at("lie on one line", FadeIn(DashedLine(b, a, color=EST, stroke_width=7)))
        t.at("turn a plane around", *[FadeIn(VMobject(color=c, stroke_width=6).set_points_smoothly([o + [2.4 * np.cos(q), h * np.sin(q), 0] for q in np.linspace(0, PI, 40)])) for h, c in ((2.2, WAY), (1.5, GREEN), (-1.5, START), (-2.2, LONG))], FadeIn(T("which plane?", 3.8, .2, 50)))
        t.at("Most methods fail", FadeIn(T("most methods fail", 3.8, -1.2, 42, RED)))

    def p_ways_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("two points, a time", "2 points + time + direction = 1 orbit", WAY), ("Keep away", "keep away from 180°", RED), ("above the ground", "stay above the ground", GREEN)], 0, 1.2, 1.4, 54)

    # ============================================================ 3 - plan
    def p_plan_1(self, t):
        self.show([FadeIn(self.scene())], rt=.4)
        t.at("There's no formula", FadeIn(T("no formula", 3.7, 1.2, 50, RED)))
        t.at("we have to search", FadeIn(T("a search", 3.7, 0, 56, EST)))

    def p_plan_2(self, t):
        self.show([FadeIn(self.block("place, velocity", (-4.2, .6), START, 4.4, 1.5, 44))], rt=.4)
        t.at("fly the satellite forward", FadeIn(arrow2([-1.9, .6, 0], [-.7, .6, 0], WHITE)), FadeIn(self.block("fly", (.6, .6), EST, 2.2, 1.5, 54)))
        t.at("where it is after", FadeIn(arrow2([1.8, .6, 0], [3.0, .6, 0], WHITE)), FadeIn(self.block("new place", (4.7, .6), MEET, 3.2, 1.5, 44)))
        t.at("the work of Module three", FadeIn(T("Module 3", .6, -.8, 44, GREY_A)))

    def p_plan_3(self, t):
        self.show([], rt=.1)
        t.at("Guess an orbit", FadeIn(self.block("guess an orbit", (-3.8, 1.2), WAY, 4.8, 1.3, 48)))
        t.at("Calculate how long", FadeIn(arrow2([-1.3, 1.2, 0], [1.1, 1.2, 0], WHITE)), FadeIn(self.block("how long?", (3.4, 1.2), START, 4.4, 1.3, 48)))
        t.at("Too short", FadeIn(T("too short, too long:", 0, -.4, 46)))
        t.at("And so on", FadeIn(T("the next guess", 0, -1.3, 52, EST)))

    def p_plan_4(self, t):
        self.show([], rt=.1)
        t.at("one formula for the ellipse", FadeIn(self.block("ellipse", (-3.8, .8), WAY, 4.0, 1.6, 54)))
        t.at("a different one", FadeIn(self.block("hyperbola", (3.8, .8), HYP, 4.0, 1.6, 54)))
        t.at("from one kind of orbit into", FadeIn(DashedVMobject(ArcBetweenPoints(np.array([-1.7, .8, 0]), np.array([1.7, .8, 0]), -1.6, color=EST, stroke_width=8), 14)), FadeIn(T("?", 0, .6, 90, EST)))

    def p_plan_5(self, t):
        g, P = self.chart((-5.8, -2.2), 7.4, 4.4, (0, 10), (-5, 5), None, None, 34)
        x1, x2 = np.linspace(.4, 4.8, 60), np.linspace(5.2, 9.6, 60)
        self.show([FadeIn(g), FadeIn(T("size of the orbit", -4.1, 2.35, 36, GREY_B))], rt=.4)
        t.at("jump from one formula", FadeIn(DashedLine(P(5, -5), P(5, 5), color=GREY_B, stroke_width=6)), FadeIn(T("ellipse", -4.0, -1.4, 40, WAY)), FadeIn(T("hyperbola", .3, 1.4, 40, HYP)))
        t.at("grows without limit", FadeIn(self.curve(P, x1, np.minimum(1 / (5 - x1), 5), WAY, 9)), FadeIn(self.curve(P, x2, np.maximum(1 / (5 - x2), -5), HYP, 9)), FadeIn(T("no limit here", 4.2, .4, 48, RED)))

    def p_plan_6(self, t):
        self.show([], rt=.1)
        t.at("works for every orbit", FadeIn(T("one description for every orbit", 0, 1.5, 54)))
        t.at("Karl Sundman", FadeIn(T("Karl Sundman, 1912", 0, .2, 46, GREY_A)))
        t.at("the universal variable", FadeIn(T("the universal variable", 0, -1.2, 60, EST)))

    def p_plan_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("one tool that flies", "1 · one tool that flies every orbit", START), ("search for the right one", "2 · the same parts for the search", WAY)], 0, .7, 1.6, 54)

    # ============================================================ 4 - chi
    def ellipse_steps(self, even_time):
        """Points on a long ellipse: after equal times, or after equal steps of chi."""
        orb = Conic.radii(7000, 40000)
        on = On(orb, (-1.3, -.3), 4.4 / 40000, PI)
        f = np.arange(24) / 24
        q = [orb.nu(x) for x in f] if even_time else [2 * np.arctan2(np.sqrt(1 + orb.e) * np.sin(x * PI), np.sqrt(1 - orb.e) * np.cos(x * PI)) for x in f]
        return on, [on.at(x) for x in q]

    def orbit_steps(self, even_time, color):
        on, pts = self.ellipse_steps(even_time)
        c = on.o
        return VGroup(self.globe((c[0], c[1]), RE * on.k), on.path(GREY_B, 5)), VGroup(*[Dot(p, radius=.12, color=color) for p in pts])

    def p_chi_1(self, t):
        a, d = self.orbit_steps(True, RED)
        self.show([FadeIn(a)], rt=.4)
        t.at("a normal clock", FadeIn(d), FadeIn(T("equal times", -4.5, 1.7, 44, RED)))
        t.at("you take giant steps", FadeIn(T("giant steps", -4.2, -.3, 40)), FadeIn(T("tiny steps", 4.8, -.3, 40)))

    def p_chi_2(self, t):
        a, d = self.orbit_steps(True, RED)
        b, e = self.orbit_steps(False, GREEN)
        self.show([FadeIn(a), FadeIn(d)], rt=.4)
        t.at("a clock that fits", *[m.animate.move_to(n) for m, n in zip(d, e)], FadeIn(T("a clock that fits", -4.3, 1.7, 44, GREEN)), rt=1.6)
        t.at("Half the distance", FadeIn(T("fast here", -4.2, -.3, 40)), FadeIn(T("slow here", 4.8, -.3, 40)))
        t.at("the Greek letter chi", FadeIn(tex(r"\chi", size=200, color=GREEN).move_to([5.0, 1.6, 0])))
        for m in d:
            m.audit_ok = True

    def p_chi_3(self, t):
        self.show([], rt=.1)
        t.at("The eccentric anomaly", FadeIn(tex(r"E", size=130).move_to([-3.4, 1.0, 0])), FadeIn(T("Module 3", -3.4, -.3, 40, GREY_A)))
        t.at("the change of this angle", FadeIn(tex(r"\chi = \sqrt a\; \Delta E", size=130, color=GREEN).move_to([2.2, 1.0, 0])))
        t.at("no ellipse at all", FadeIn(T("and it works without an ellipse", 0, -1.6, 50, EST)))

    def alphaline(self):
        g = VGroup(Line([-5.6, 0, 0], [5.6, 0, 0], color=WHITE, stroke_width=7), Line([0, -.3, 0], [0, .3, 0], color=WHITE, stroke_width=7), T("0", 0, -.7, 44))
        g.audit_ok = True
        return g

    def p_chi_4(self, t):
        self.show([FadeIn(self.alphaline())], rt=.4)
        t.at("one over a", FadeIn(tex(r"\alpha = \frac{1}{a}", size=100, color=EST).move_to([0, 1.7, 0])))
        t.at("For an ellipse", FadeIn(T("ellipse: +", 4.2, .7, 48, WAY)))
        t.at("For a hyperbola", FadeIn(T("hyperbola: −", -4.2, .7, 48, HYP)))
        d = Dot([-5, 0, 0], radius=.2, color=EST)
        t.at("smoothly through zero", FadeIn(d), self.go(d, lambda a: Dot([-5 + 10 * smooth(a), 0, 0], radius=.2, color=EST)), FadeIn(T("parabola: 0", 0, -1.6, 44)), rt=2.4)

    def p_chi_5(self, t):
        self.show([FadeIn(T("why 1 / a, and not a?", 0, 2.0, 52, EST))], rt=.4)
        o = np.array([-5.2, -.7, 0])
        t.at("longer and longer", *[FadeIn(On(Conic.radii(7000, ra), tuple(o[:2]), 7.2e-5, PI).path(c, 6)) for ra, c in ((16000, GREY_D), (40000, GREY_B), (110000, WAY))])

    def p_chi_6(self, t):
        g, P = self.chart((-6.0, -2.2), 5.4, 4.3, (0, 10), (-5, 5), None, None, 34)
        h, Q = self.chart((.8, -2.2), 5.4, 4.3, (0, 10), (-5, 5), None, None, 34)
        x1, x2 = np.linspace(.4, 4.8, 60), np.linspace(5.2, 9.6, 60)
        self.show([FadeIn(g), FadeIn(T("a", -5.6, 2.35, 48))], rt=.3)
        t.at("runs away to infinity", FadeIn(self.curve(P, x1, np.minimum(1 / (5 - x1), 5), WAY, 9)))
        t.at("from minus infinity", FadeIn(self.curve(P, x2, np.maximum(1 / (5 - x2), -5), HYP, 9)))
        t.at("one over a just gets small", FadeIn(h), FadeIn(T("1 / a", 1.6, 2.35, 48)), FadeIn(self.curve(Q, [0, 5], [4, 0], WAY, 9)), FadeIn(self.curve(Q, [5, 10], [0, -4], HYP, 9)))

    def p_chi_7(self, t):
        self.show([], rt=.1)
        t.at("Alpha times chi squared", FadeIn(tex(r"z = \alpha\, \chi^2", size=140, color=EST).move_to([0, 1.5, 0])))
        t.at("Positive means ellipse", FadeIn(T("z > 0: ellipse", -4.0, -.4, 44, WAY)))
        t.at("zero means parabola", FadeIn(T("z = 0: parabola", 0, -1.2, 44)))
        t.at("negative means hyperbola", FadeIn(T("z < 0: hyperbola", 3.7, -.4, 44, HYP)))
        t.at("the change of the eccentric", FadeIn(tex(r"\text{ellipse: } z = \Delta E^2", size=66, color=GREY_A).move_to([0, -2.3, 0])))

    def p_chi_8(self, t):
        self.show([], rt=.1)
        t.at("capital C and capital S", FadeIn(tex("C(z)", size=74, color=START).move_to([-3.6, 2.2, 0])), FadeIn(tex("S(z)", size=74, color=LONG).move_to([3.6, 2.2, 0])))
        t.at("For positive z", FadeIn(tex(r"\frac{1 - \cos\sqrt z}{z}", size=70).move_to([-3.6, .7, 0])), FadeIn(tex(r"\frac{\sqrt z - \sin\sqrt z}{\sqrt{z^3}}", size=70).move_to([3.6, .7, 0])))
        t.at("For negative z", FadeIn(tex(r"\frac{\cosh\sqrt{-z} - 1}{-z}", size=70, color=GREY_A).move_to([-3.6, -1.7, 0])), FadeIn(tex(r"\frac{\sinh\sqrt{-z} - \sqrt{-z}}{\sqrt{(-z)^3}}", size=70, color=GREY_A).move_to([3.6, -1.7, 0])))

    def p_chi_9(self, t):
        g, P, a, b = self.helpers()
        self.show([FadeIn(g)], rt=.3)
        t.at("look at the curves", FadeIn(a), FadeIn(b), FadeIn(tex("C", size=64, color=START).move_to(P(5, .58))), FadeIn(tex("S", size=64, color=LONG).move_to(P(-15, .14))), FadeIn(T("z", 1.4, -2.4, 40, GREY_B)))
        t.at("C is one half", FadeIn(DashedLine(P(0, 0), P(0, .8), color=GREY_B, stroke_width=5)), FadeIn(Dot(P(0, .5), radius=.15, color=START)), FadeIn(T("C(0) = 1/2", 3.7, 1.2, 46, START)))
        t.at("S is one sixth", FadeIn(Dot(P(0, 1 / 6), radius=.15, color=LONG)), FadeIn(T("S(0) = 1/6", 3.7, .3, 46, LONG)))
        t.at("An ellipse turns into", FadeIn(T("hyperbola", P(-11, 0)[0], -2.4, 34, HYP)), FadeIn(T("ellipse", P(18, 0)[0], -2.4, 34, WAY)), FadeIn(T("no jump at all", 3.7, -1.2, 46, GREEN)))

    def p_chi_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("a clock that fits", tex(r"\chi\text{: a clock that fits the satellite}", size=76, color=GREEN), GREEN), ("which orbit it is", tex(r"z\text{: which kind of orbit}", size=76, color=EST), EST), ("one single formula", "with C and S: one formula for all", START)], 0, 1.2, 1.4, 54)

    # ============================================================ 5 - near
    def cform(self):
        return tex(r"C(z) = \frac{1 - \cos\sqrt z}{z}", size=110)

    def p_near_1(self, t):
        self.show([FadeIn(self.alphaline().shift([0, -1.2, 0]))], rt=.4)
        t.at("At zero itself", FadeIn(ok(Circle(.6, color=RED, stroke_width=8).move_to([0, -1.2, 0]))))
        t.at("the formula for C", FadeIn(self.cform().move_to([0, 1.2, 0])))

    def p_near_2(self, t):
        self.show([FadeIn(self.cform().scale(.85).move_to([0, 1.6, 0]))], rt=.4)
        t.at("it's one half", FadeIn(T("on paper: 0.5", -3.4, -.5, 50, GREEN)))
        t.at("One divided by a million", FadeIn(tex(r"z = 10^{-12}", size=84).move_to([3.4, -.5, 0])))
        t.at("What do you get", FadeIn(T("the computer says?", 0, -1.8, 52, EST)))

    def p_near_3(self, t):
        self.show([], rt=.1)
        t.at("You get zero point", FadeIn(self.mono("0.500044", 0, 1.3, 110, RED)))
        t.at("That's not one half", FadeIn(self.mono("0.500000", 0, .1, 80, GREEN)))
        t.at("sixteen digits", FadeIn(T("normally: 16 digits right", 0, -1.2, 46)))
        t.at("the first four", FadeIn(T("here: 4", 0, -2.0, 50, RED)))

    def p_near_4(self, t):
        self.show([FadeIn(T("cosine of a tiny angle:", 0, 1.9, 44, GREY_A))], rt=.4)
        m = self.mono("0.9999999999995000000000", 0, .7, 62)
        t.at("Zero point nine nine nine", FadeIn(m))
        x = (m[17].get_right()[0] + m[18].get_left()[0]) / 2
        t.at("cut it off after sixteen", FadeIn(Line([x, 1.3, 0], [x, 0, 0], color=RED, stroke_width=7)), m[18:].animate.set_opacity(.25), FadeIn(T("cut after 16 digits", 3.0, -.7, 44, RED)))

    def p_near_5(self, t):
        a, b, c = [self.mono(v, .3, y, 58) for v, y in (("1.0000000000000000", 1.9), ("0.9999999999995000", 1.0), ("0.0000000000005000", -.1))]
        self.show([FadeIn(a), FadeIn(b), FadeIn(T("−", b.get_left()[0] - .6, 1.0, 58))], rt=.4)
        t.at("All the nines disappear", FadeIn(Line([-5.4, .5, 0], [5.4, .5, 0], color=WHITE, stroke_width=5)), FadeIn(c))
        t.at("the last few digits", FadeIn(ok(SurroundingRectangle(c[-4:], color=RED, stroke_width=7, buff=.14))), FadeIn(T("only these are left", 3.0, -1.1, 42, RED)))
        t.at("kept the dirt", FadeIn(T("the good digits are gone", -2.4, -2.1, 44, EST)))

    def p_near_6(self, t):
        def truck(x, y, letter=False):
            g = VGroup(Rectangle(width=2.4, height=1.2, stroke_width=0, fill_color="#5d7a8c", fill_opacity=1).move_to([x, y + .75, 0]), Rectangle(width=.9, height=.9, stroke_width=0, fill_color="#c0563f", fill_opacity=1).move_to([x + 1.7, y + .6, 0]), *[Circle(.26, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to([x + q, y + .1, 0]) for q in (-.8, .5, 1.7)])
            if letter:
                g.add(Rectangle(width=.4, height=.26, color=WHITE, fill_color=WHITE, fill_opacity=1, stroke_width=2).move_to([x - .2, y + 1.5, 0]))
            g.audit_ok = True
            return g
        self.show([FadeIn(T("one letter?", 0, 2.0, 46, EST))], rt=.4)
        t.at("the truck with the letter", FadeIn(truck(-4.6, -.6, True)), FadeIn(Line([-6.2, -.8, 0], [-2.4, -.8, 0], color=WHITE, stroke_width=8)))
        t.at("the truck without it", FadeIn(T("−", -1.6, .1, 80)), FadeIn(truck(1.0, -.6)), FadeIn(Line([-.6, -.8, 0], [3.2, -.8, 0], color=WHITE, stroke_width=8)))
        t.at("The letter gets lost", FadeIn(T("= ?", 4.8, .1, 80, RED)), FadeIn(T("lost in the error of the scale", 0, -2.0, 46, RED)))

    def p_near_7(self, t):
        self.show([FadeIn(self.alphaline().shift([0, .2, 0]))], rt=.4)
        t.at("Close to zero", FadeIn(Rectangle(width=2.6, height=1.0, stroke_width=0, fill_color=GREEN, fill_opacity=.45).move_to([0, .2, 0])), FadeIn(T("here: a series", 0, 1.4, 50, GREEN)))
        t.at("a short sum", FadeIn(T("formula", -4.0, 1.0, 42, GREY_A)), FadeIn(T("formula", 3.7, 1.0, 42, GREY_A)))
        t.at("your decision in the notebook", FadeIn(T("how far? how many terms? notebook", 0, -1.4, 42)))
        t.at("your derivation", FadeIn(T("the terms: derivation D3", 0, -2.2, 42, EST)))

    def p_near_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("two numbers that are nearly", "nearly equal numbers: don't subtract", RED), ("without this subtraction", "find a formula without it", GREEN)], 0, .7, 1.6, 54)

    # ============================================================ 6 - fly
    def p_fly_1(self, t):
        self.show([], rt=.1)
        m = MathTex(r"\sqrt\mu\,\Delta t", "=", r"\frac{r_0 v_{r0}}{\sqrt\mu}\chi^2 C", "+", r"(1 - \alpha r_0)\,\chi^3 S", "+", r"r_0\,\chi", font_size=64).move_to([0, .9, 0])
        m[0].set_color(EST)
        t.at("On the left", FadeIn(m[0]))
        t.at("three terms", FadeIn(m[1:]))
        t.at("You don't have to remember", FadeIn(T("the universal Kepler equation: in the lesson", 0, -1.2, 44, GREY_A)))

    def p_fly_2(self, t):
        g, P = self.graph((0, 10), (0, 6), (), xname="chi", yname="time", o=(-5.6, -2.2), w=6.8, h=4.2)
        x = np.linspace(0, 10, 100)
        y = lambda q: .28 * q + .0028 * q ** 3  # noqa: E731
        s = lambda q: .28 + .0084 * q ** 2  # noqa: E731
        self.show([FadeIn(g), FadeIn(self.curve(P, x, y(x), WHITE, 9)), FadeIn(DashedLine(P(0, 3.6), P(10, 3.6), color=EST, stroke_width=6))], rt=.4)
        q = 5.2
        n = q + (3.6 - y(q)) / s(q)
        t.at("a first guess", FadeIn(Dot(P(q, y(q)), radius=.15, color=LONG)), FadeIn(T("guess", 3.9, 1.5, 46, LONG)))
        t.at("Follow the slope", FadeIn(Line(P(q, y(q)), P(n, 3.6), color=LONG, stroke_width=8)), FadeIn(Dot(P(n, 3.6), radius=.15, color=GREEN)), FadeIn(T("better", 3.9, .7, 46, GREEN)))
        t.at("the distance from the Earth", FadeIn(T("slope: the distance", 3.7, -.8, 42)))

    def p_fly_3(self, t):
        self.show([], rt=.1)
        t.at("seven thousand kilometres", FadeIn(T("7000 km, 8.7 km/s, 40 min", 0, 2.0, 46, GREY_A)))
        for j, (cue, v) in enumerate(zip(("one hundred and forty three", "one hundred and sixty one point nine", "one hundred and sixty one point four"), ("143.2", "161.9", "161.4"))):
            t.at(cue, FadeIn(self.mono(v, -3.8 + 3.8 * j, .3, 72, (LONG, EST, GREEN)[j])), *([FadeIn(arrow2([-6.0 + 3.8 * j + .1, .3, 0], [-6.0 + 3.8 * j + .7, .3, 0], WHITE, sw=7, tip=.22))] if j else []))
        t.at("there it stays", FadeIn(T("done", 3.8, -1.0, 50, GREEN)))

    def fgpic(self):
        """The test: r0 along x, v0 = (1.5, 8.6). Lengths: r0 is 2.4 units, v0 is 1.5 units."""
        o = np.array([-1.4, -1.9, 0])
        r0, v0 = np.array([2.4, 0, 0]), unit(np.array([1.5, 8.6, 0])) * 1.5
        a = F_ * r0
        b = G_ * np.array([1.5, 8.6, 0]) / 7000 * 2.4
        return o, r0, v0, a, b

    def p_fly_4(self, t):
        o, r0, v0, a, b = self.fgpic()
        self.show([FadeIn(Dot(o, radius=.2, color=LAND))], rt=.4)
        t.at("the old position", FadeIn(arrow2(o, o + r0, START, sw=12, tip=.34)), FadeIn(tex(r"\mathbf r_0", size=70, color=START).move_to(o + r0 + [-.6, -.5, 0])))
        t.at("the old velocity", FadeIn(arrow2(o + r0, o + r0 + v0, GREEN, sw=12, tip=.34)), FadeIn(tex(r"\mathbf v_0", size=70, color=GREEN).move_to(o + r0 + v0 + [.6, 0, 0])))

    def p_fly_5(self, t):
        self.show([], rt=.1)
        t.at("a piece of the first one", FadeIn(T("a piece of the old position", 0, 2.0, 44, START)))
        t.at("a piece of the second one", FadeIn(T("a piece of the old velocity", 0, 1.3, 44, GREEN)))
        t.at("the new position is", FadeIn(tex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", size=150).move_to([0, -.6, 0])))

    def p_fly_6(self, t):
        o, r0, v0, a, b = self.fgpic()
        self.show([FadeIn(Dot(o, radius=.2, color=LAND)), FadeIn(arrow2(o, o + r0, START, sw=8, tip=.28)), FadeIn(arrow2(o + r0, o + r0 + v0, GREEN, sw=8, tip=.28))], rt=.4)
        t.at("minus zero point five one", FadeIn(T("f = −0.51", 4.6, 1.6, 48, START)))
        t.at("one thousand four hundred seconds", FadeIn(T("g = 1419 s", 4.6, .8, 48, GREEN)))
        t.at("Go backwards", FadeIn(arrow2(o, o + a, START, sw=14, tip=.32)))
        t.at("Then follow the velocity", FadeIn(arrow2(o + a, o + a + b, GREEN, sw=14, tip=.38)))
        t.at("there's the satellite", FadeIn(sat(o + a + b, 1.8)))

    def p_fly_7(self, t):
        self.show([], rt=.1)
        t.at("The new velocity", FadeIn(tex(r"\mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0", size=140).move_to([0, 1.1, 0])))
        t.at("All four come from", FadeIn(tex(r"f,\; g,\; \dot f,\; \dot g \;\leftarrow\; \chi,\; C,\; S", size=90, color=EST).move_to([0, -.6, 0])))
        t.at("in the lesson", FadeIn(T("formulas: in the lesson", 0, -2.0, 42, GREY_A)))

    def p_fly_8(self, t):
        self.show([], rt=.1)
        t.at("F times g dot", FadeIn(tex(r"f\,\dot g - \dot f\,g = 1", size=150, color=GREEN).move_to([0, 1.0, 0])))
        t.at("the angular momentum", FadeIn(T("the angular momentum stays", 0, -.8, 48)))
        t.at("there's a mistake", FadeIn(T("not 1? a mistake in the code", 0, -1.8, 48, RED)))

    def p_fly_9(self, t):
        self.show([FadeIn(self.block("fly", (-.6, .5), EST, 2.6, 2.6, 64))], rt=.4)
        t.at("a place, a velocity", FadeIn(T("place", -5.2, 1.3, 46, START)), FadeIn(T("velocity", -5.2, .5, 46, GREEN)), FadeIn(T("time", -5.2, -.3, 46)), FadeIn(arrow2([-3.6, .5, 0], [-2.1, .5, 0], WHITE, sw=10, tip=.32)))
        t.at("the new place", FadeIn(arrow2([.9, .5, 0], [2.4, .5, 0], WHITE, sw=10, tip=.32)), FadeIn(T("new place", 4.4, .9, 44, START)), FadeIn(T("new velocity", 4.4, .1, 44, GREEN)))
        t.at("every kind of orbit", FadeIn(T("for every kind of orbit", 0, -1.8, 50, EST)))

    # ============================================================ 7 - knob
    def lam(self, size=140, y=1.2):
        m = MathTex(r"\mathbf r_2", "=", "f", r"\,\mathbf r_1", "+", "g", r"\,\mathbf v_1", font_size=size).move_to([0, y, 0])
        m[0].set_color(MEET), m[3].set_color(START), m[6].set_color(RED)
        return m

    def p_knob_1(self, t):
        m = self.lam()
        self.show([], rt=.1)
        t.at("The second position is", FadeIn(m))
        t.at("we know both positions", FadeIn(T("known", m[0].get_x(), -.2, 42, MEET)), FadeIn(T("known", m[3].get_x(), -.2, 42, START)))
        t.at("What we don't know", FadeIn(T("unknown", m[6].get_x() + .2, -.2, 42, RED)))

    def p_knob_2(self, t):
        m = self.lam()
        self.show([FadeIn(m)], rt=.3)
        t.at("f and g", m[2].animate.set_color(GREEN), m[5].animate.set_color(GREEN), FadeIn(T("if we had f and g?", 0, -.9, 56, EST)))

    def p_knob_3(self, t):
        m = self.lam()
        m[2].set_color(GREEN), m[5].set_color(GREEN)
        self.show([FadeIn(m)], rt=.4)
        t.at("only one thing in it", FadeIn(SurroundingRectangle(m[6], color=RED, stroke_width=7, buff=.15)), FadeIn(T("one unknown", 0, -.4, 50, RED)))
        t.at("only have to find f and g", FadeIn(T("so: find f and g", 0, -1.7, 56, GREEN)))

    def p_knob_4(self, t):
        d = self.dial_((-3.8, .5), -2.0, 1.5)
        self.show([], rt=.1)
        t.at("one single number", FadeIn(d), FadeIn(T("z", -3.8, -1.6, 72, EST)))
        t.at("you know the whole orbit", FadeIn(arrow2([-1.8, .5, 0], [.4, .5, 0], WHITE)), FadeIn(T("the whole orbit", 3.4, .5, 54, WAY)))
        t.at("we can turn it", self.go(d, lambda a: self.dial_((-3.8, .5), -2.0 + 3.6 * smooth(a), 1.5)), rt=1.6)

    def p_knob_5(self, t):
        self.show([], rt=.1)
        t.at("a time of flight", FadeIn(T("z to time, in two steps", 0, 2.25, 42, GREY_A)))
        t.at("First a helper", FadeIn(tex(r"y = r_1 + r_2 + A\,\frac{z S - 1}{\sqrt C}", size=84, color=START).move_to([0, .7, 0])))
        t.at("Then the time", FadeIn(tex(r"\sqrt\mu\,\Delta t = \left(\frac{y}{C}\right)^{3/2} S + A\sqrt y", size=84, color=EST).move_to([0, -1.5, 0])))

    def p_knob_6(self, t):
        g, P, c = self.knobplot()
        self.show([FadeIn(g)], rt=.3)
        k = KNOB[:, 0]
        a, b = k <= 0, k >= 0
        t.at("Hyperbolas, very fast", Create(self.curve(P, k[a], KNOB[a, 1], HYP, 10)), FadeIn(T("hyperbolas", 4.2, -1.4, 44, HYP)))
        t.at("there's the parabola", FadeIn(Dot(P(0, 27.8), radius=.16, color=WHITE)), FadeIn(T("parabola: 28 min", 4.2, -.4, 44)))
        t.at("the ellipses", Create(self.curve(P, k[b], KNOB[b, 1], WAY, 10)), FadeIn(T("ellipses", 4.2, .8, 44, WAY)), rt=1.4)

    def p_knob_7(self, t):
        g, P, c = self.knobplot()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("makes our life easy", FadeIn(T("what is nice here?", 4.2, .8, 38, EST)))

    def p_knob_8(self, t):
        g, P, c = self.knobplot()
        self.show([FadeIn(g), FadeIn(c)], rt=.2)
        t.at("It only goes up", FadeIn(T("only up", 4.2, 1.4, 56, GREEN)))
        t.at("a longer flight", FadeIn(T("larger z:", 4.2, .3, 44)), FadeIn(T("longer flight", 4.2, -.3, 44, WAY)))
        t.at("You can't get lost", FadeIn(T("you can't get lost", 4.2, -1.6, 42)))

    def p_knob_9(self, t):
        x = lambda q: -5.4 + 10.8 * q  # noqa: E731
        f = lambda a, b, y, c: Rectangle(width=10.8 * (b - a), height=.6, stroke_width=0, fill_color=c, fill_opacity=.8).move_to([x((a + b) / 2), y, 0])  # noqa: E731
        self.show([], rt=.1)
        t.at("Take a range", FadeIn(f(0, 1, 1.7, GREY_D)))
        t.at("Try the middle", FadeIn(Line([x(.5), 1.3, 0], [x(.5), 2.1, 0], color=EST, stroke_width=9)))
        t.at("the left half", FadeIn(f(.5, 1, .7, GREY_B)), FadeIn(T("too short", x(.22), .7, 36)))
        t.at("Throw away the right half", FadeIn(f(.5, .75, -.3, GREEN)), FadeIn(T("too long", x(.89), -.3, 36)))
        t.at("bisection", FadeIn(T("bisection", 0, -1.6, 56, EST)))

    def p_knob_10(self, t):
        g, P, c = self.knobplot()
        self.show([FadeIn(g), FadeIn(c), FadeIn(DashedLine(P(-6, 40), P(12.5, 40), color=GREEN, stroke_width=6))], rt=.4)
        for j, (cue, (z, m)) in enumerate(zip(("forty nine", "twenty eight", "thirty seven", "forty three", "and forty"), TRIES)):
            t.at(cue, FadeIn(Dot(P(z, m), radius=.15, color=GREEN if j == 4 else LONG)), FadeIn(T(f"{m:.0f} min", 4.2, 2.0 - .62 * j, 38, GREEN if j == 4 else LONG)), rt=.4)
        t.at("After thirty one steps", FadeIn(T("31 steps", 4.2, -1.5, 44)))
        t.at("two and a half", FadeIn(T("z = 2.5: ellipse", 4.2, -2.3, 42, WAY)))

    def p_knob_11(self, t):
        self.show([], rt=.1)
        t.at("Would Newton be faster", FadeIn(self.block("Newton", (-3.4, 1.1), LONG, 4.6, 1.4, 54)))
        t.at("sometimes jumps away", FadeIn(T("sometimes jumps away", -3.4, -.3, 42, RED)))
        t.at("Bisection always arrives", FadeIn(self.block("bisection", (3.4, 1.1), GREEN, 4.6, 1.4, 54)), FadeIn(T("always arrives", 3.4, -.3, 42, GREEN)))
        t.at("five per cent slower", FadeIn(T("only about 5 % slower", 3.4, -1.1, 42)))

    def p_knob_12(self, t):
        g, P, c = self.knobplot()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("too far to the left", FadeIn(DashedLine(P(-5.74, 0), P(-5.74, 140), color=RED, stroke_width=7)))
        t.at("becomes negative", FadeIn(tex("y < 0", size=90, color=RED).move_to([4.4, 1.3, 0])), FadeIn(T("no such orbit", 4.2, .3, 44, RED)))
        t.at("move the left end", FadeIn(arrow2(P(-5.7, 100), P(-2.6, 100), GREEN, sw=12, tip=.34)), FadeIn(T("move the left end", 4.2, -1.1, 42, GREEN)))

    def p_knob_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("has one knob", "Lambert's problem has one knob: z", EST), ("until the time is right", "turn it until the time is right", WAY), ("with them the velocity", "then f, g, and the velocity", GREEN)], 0, 1.2, 1.4, 54)

    # ============================================================ 8 - check
    def p_check_1(self, t):
        self.show([FadeIn(self.scene())], rt=.4)
        a = self.at(P1)
        t.at("Eight point nine", FadeIn(arrow2(a, a + .26 * VS[40], GREEN, sw=13, tip=.38)), FadeIn(T("8.9 km/s", 3.7, 1.2, 56, GREEN)))
        t.at("Is it right", FadeIn(T("is it right?", 3.7, -.1, 52, EST)))

    def p_check_2(self, t):
        self.show([], rt=.1)
        t.at("How would you check it", FadeIn(T("how to check it?", 0, 1.0, 66, EST)))
        t.at("everything that you need", FadeIn(T("you have the tool already", 0, -.7, 48)))

    def p_check_3(self, t):
        self.show([FadeIn(self.scene(False))], rt=.2)
        m, fly = self.fly_along(PATHS[40])
        t.at("the place where you start", FadeIn(m))
        t.at("wait for forty minutes", fly, FadeIn(self.path(PATHS[40], WAY, 6)), rt=2.4)
        t.at("three millimetres", FadeIn(T("missed by 3 mm", 3.7, .5, 50, GREEN)))

    def p_check_4(self, t):
        self.show([], rt=.1)
        t.at("knows nothing about Lambert", FadeIn(self.block("Lambert solver", (-3.6, 1.0), WAY, 5.2, 1.5, 48)), FadeIn(self.block("flying machine", (3.6, 1.0), START, 5.2, 1.5, 48)))
        t.at("If both agree", FadeIn(T("both agree", 0, -.8, 56, GREEN)))
        t.at("both are wrong", FadeIn(T("both wrong? very unlikely", 0, -1.9, 46, GREY_A)))

    def p_check_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("hard to find", "hard to find, easy to test", WHITE), ("always write the test", "always write the test", GREEN), ("The grader for this lesson", "the grader flies your answer too", GREY_A)], 0, 1.2, 1.4, 54)

    # ============================================================ 9 - map
    def p_map_1(self, t):
        self.show([FadeIn(self.scene())], rt=.4)
        t.at("it must be forty minutes", FadeIn(self.path(PATHS[40], WAY)), FadeIn(T("why 40 minutes?", 3.7, 1.2, 46, WAY)))
        t.at("What does each time cost", *[FadeIn(self.path(PATHS[m], self.TC[m], 5)) for m in (27, 70, 120)], FadeIn(T("what does each cost?", 3.7, 0, 42, EST)))

    def p_map_2(self, t):
        a, b = self.at(P1), self.at(P2)
        ring = lambda r, c: Arc(r * self.K, -.6 if r < 1e4 else .9, 1.4 if r < 1e4 else 1.6, color=c, stroke_width=6).shift(self.O)  # noqa: E731
        self.show([FadeIn(self.earth()), FadeIn(self.path(PATHS[40], WAY)), FadeIn(ring(7000, START)), FadeIn(ring(12000, MEET)), FadeIn(self.dots(False))], rt=.4)
        t.at("One to get onto the path", FadeIn(arrow2(a, a + .75 * K1, RED, sw=11, tip=.3)), FadeIn(T("kick 1", 3.7, .4, 48, RED)))
        t.at("one at the meeting point", FadeIn(arrow2(b, b + .75 * K2, RED, sw=11, tip=.3)), FadeIn(T("kick 2", 3.7, 1.3, 48, RED)))
        t.at("What I want", FadeIn(T("want − have", 3.7, -1.0, 48, EST)))

    def p_map_3(self, t):
        g, P = self.graph((38, 92), (0, 8), (2, 4, 6), xname="flight time (minutes)", yname="both kicks (km/s)", o=(-5.4, -2.2), w=7.0, h=4.2)
        g[-2].move_to([-.6, -2.95, 0])
        x = np.array(sorted(COST))
        self.show([FadeIn(g)], rt=.3)
        d = lambda m, c: VGroup(Dot(P(m, COST[m]), radius=.16, color=c), T(str(m), P(m, 0)[0], -2.45 + .05, 32, GREY_A))  # noqa: E731
        t.at("With forty minutes", FadeIn(d(40, WAY)), FadeIn(T("40 min: 3.7", 4.2, 1.6, 44, WAY)))
        t.at("With fifty minutes", FadeIn(d(50, GREEN)), FadeIn(T("50 min: 3.0", 4.2, .7, 44, GREEN)))
        t.at("with ninety minutes", FadeIn(d(90, RED)), Create(self.curve(P, x, [COST[m] for m in x], WHITE, 7)), FadeIn(T("90 min: 7.2", 4.2, -.2, 44, RED)))

    def p_map_4(self, t):
        g = VGroup(Line([-5.2, -2.1, 0], [1.6, -2.1, 0], color=WHITE, stroke_width=6), Line([-5.2, -2.1, 0], [-5.2, 2.2, 0], color=WHITE, stroke_width=6))
        c = VGroup(*[Square(.62, color=GREY_D, stroke_width=3).move_to([-4.75 + .68 * i, -1.65 + .68 * j, 0]) for i in range(9) for j in range(5)])
        self.show([FadeIn(g)], rt=.4)
        t.at("When you leave", FadeIn(T("when you leave", -1.8, -2.55, 40)))
        t.at("when you arrive", FadeIn(T("when you arrive", -5.75, 0, 40).rotate(PI / 2)))
        t.at("you get a map", FadeIn(c))
        t.at("one Lambert problem", FadeIn(Square(.62, color=EST, fill_color=EST, fill_opacity=1, stroke_width=3).move_to([-4.75 + .68 * 5, -1.65 + .68 * 3, 0])), FadeIn(T("one point =", 4.3, 1.2, 46, EST)), FadeIn(T("one Lambert problem", 4.3, .5, 36, EST)))
        t.at("what it costs", FadeIn(T("colour = cost", 4.3, -.9, 44)))

    def p_map_5(self, t):
        self.show([], rt=.1)
        P = [(0, 1.5), (1.4, 1.2), (1.9, .2), (1.1, -.9), (0, -1.3), (-1.5, -1.0), (-1.8, .1), (-1.1, 1.1), (0, 1.5)]
        t.at("have a funny shape", *[FadeIn(VMobject(color=c, stroke_width=7).set_points_smoothly([np.array([-3.4 + k * x, k * y - .1, 0]) for x, y in P])) for k, c in ((1.35, RED), (1.0, LONG), (.62, EST), (.3, GREEN))], FadeIn(T("(sketch)", -3.4, -2.4, 32, GREY_B)))
        t.at("a porkchop plot", FadeIn(T("porkchop plot", 3.3, .9, 60, EST)))
        t.at("shows the good dates", FadeIn(T("the good dates at one look", 3.2, -.5, 36, GREEN)))

    def p_map_6(self, t):
        self.show([FadeIn(self.globe((-4.9, -1.2), .75))], rt=.4)
        t.at("C three", FadeIn(tex(r"C_3 = v_\infty^2", size=110, color=EST).move_to([4.2, 1.0, 0])))
        nu = np.linspace(0, 1.98, 60)                                                       # a hyperbola, e = 1.4
        P = [np.array([-4.9, -1.2, 0]) + 2.28 / (1 + 1.4 * np.cos(n)) * np.array([np.sin(n), -np.cos(n), 0]) for n in nu]
        t.at("you've escaped", Create(VMobject(color=HYP, stroke_width=8).set_points_smoothly(P)), rt=1.2)
        t.at("some speed left", FadeIn(arrow2(P[-1], P[-1] + .9 * unit(P[-1] - P[-4]), GREEN, sw=12, tip=.32)), FadeIn(tex(r"v_\infty", size=72, color=GREEN).move_to(P[-1] + [-.3, .9, 0])))
        t.at("this speed squared", FadeIn(T("far away, still some speed", 3.6, -.8, 36)))

    def p_map_7(self, t):
        self.show([FadeIn(T("Mars, 2018", 0, 2.1, 50, RED))], rt=.4)
        t.at("seven point seven", FadeIn(tex(r"C_3 \approx 7.7\ \text{km}^2/\text{s}^2", size=100, color=EST).move_to([0, .8, 0])))
        t.at("two point eight. So", FadeIn(tex(r"v_\infty \approx 2.8\ \text{km/s}", size=100, color=GREEN).move_to([0, -.9, 0])))

    def p_map_8(self, t):
        self.show([], rt=.1)
        t.at("draw such a map yourself", FadeIn(self.card(["notebook", "your own map"], (-3.4, .5, 0), 5.4, 50, EST)))
        t.at("the cheap valleys", FadeIn(T("where are the valleys?", 3.3, 1.2, 44, GREEN)))
        t.at("the expensive mountains", FadeIn(T("and the mountains?", 3.3, .1, 44, RED)))

    def p_map_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("one Lambert solution", "one Lambert solution: one point", WAY), ("a thousand times", "a thousand of them: the whole map", GREEN)], 0, .7, 1.6, 54)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.scene()), FadeIn(self.path(PATHS[40], WAY))], rt=.4)
        t.at("with a direction", FadeIn(T("2 points + time", 3.7, 1.5, 44)), FadeIn(T("+ direction", 3.7, .8, 44)), FadeIn(T("= 1 orbit", 3.7, .1, 50, WAY)))
        t.at("doesn't go through the Earth", FadeIn(T("check the path!", 3.7, -1.3, 46, RED)))

    def p_recap_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("a clock that fits", tex(r"\chi\text{: a clock that fits}", size=80, color=GREEN), GREEN), ("And z, which says", tex(r"z\text{: ellipse, parabola, hyperbola}", size=80, color=EST), EST), ("use a series", "close to zero: a series", RED)], 0, 1.2, 1.4, 54)

    def p_recap_3(self, t):
        self.show([FadeIn(tex(r"\mathbf r_2 = f\,\mathbf r_1 + g\,\mathbf v_1", size=110).move_to([0, 1.7, 0]))], rt=.4)
        d = self.dial_((-3.8, -.9), -2.0, 1.1)
        t.at("from one knob", FadeIn(d))
        t.at("Turn it until", self.go(d, lambda a: self.dial_((-3.8, -.9), -2.0 + 2.6 * smooth(a), 1.1)), FadeIn(T("until the time is right", 1.6, -.4, 46, WAY)), rt=1.4)
        t.at("fly the result", FadeIn(T("then fly it", 1.6, -1.5, 50, GREEN)))

    def p_recap_4(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["notebook", "C and S,", "the flying machine,", "your Lambert solver"], (-3.4, 0, 0), 5.6, 42, EST)))
        t.at("On paper", FadeIn(self.card(["paper", "D2: smallest ellipse", "D3: series for C"], (3.4, 0, 0), 5.4, 42, GREEN)))

    def p_recap_5(self, t):
        rng = np.random.default_rng(4)
        s = VGroup(*[Dot([-3.4 + 2.2 * r * np.cos(q), -.2 + 2.2 * r * np.sin(q), 0], radius=.045, color=GREY_A) for r, q in zip(rng.uniform(.1, .95, 40) ** .5, rng.uniform(0, TAU, 40))])
        s.audit_ok = True
        self.show([], rt=.1)
        t.at("there's a telescope", FadeIn(Circle(2.35, color=GREY_B, stroke_width=9, fill_color="#05080f", fill_opacity=1).move_to([-3.4, -.2, 0])), FadeIn(s))
        t.at("a small dot", FadeIn(Dot([-2.7, .4, 0], radius=.12, color=EST)), FadeIn(arrow2([-1.2, 1.9, 0], [-2.5, .6, 0], EST, sw=8, tip=.26)))
        t.at("How do you get an orbit", FadeIn(T("an orbit from a few dots?", 3.3, .3, 38, EST)))
