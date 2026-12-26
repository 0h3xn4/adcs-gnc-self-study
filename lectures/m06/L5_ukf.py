"""m06.L5 - Unscented Kalman filter: the pictures.

The words are in L5_ukf.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture never shows or says the unscented variance of a square, its formula,
or which settings make it exact (derivation D8). It does not write the three weighted sums
("write the three formulas yourself"), it only says that they are weighted sums. Weights with
numbers appear only for alpha^2 (n + kappa) = 2.5 and for alpha = 0.3, kappa = 0, which no drill
can draw. The question of the notebook (which filter is too sure at the start, and why) is not
answered, and no such run is shown.
Sources: L5_ukf.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

SCOUT, OLD, CURVE, SEE_ = "#ffb454", EST, "#c792ea", EST


def points(m, P, a, k=0.0, b=2.0):
    """Scaled sigma points (Vedvik & Karlgaard 2024, Eqs. 4 and 7): points, mean weights, covariance weights."""
    n = len(m)
    lam = a * a * (n + k) - n
    L = np.linalg.cholesky((n + lam) * np.asarray(P, float))
    X = np.vstack([m, m + L.T, m - L.T])
    w = np.full(2 * n + 1, .5 / (n + lam))
    w[0] = lam / (n + lam)
    c = w.copy()
    c[0] += 1 - a * a + b
    return X, w, c


# ---------------------------------------------------------------------------- the pizza baker
WIDE, VAR = 30.0, 40.0
PX, PW, _ = points(np.array([WIDE]), [[VAR]], 1, 1.5)
PX = PX[:, 0]
assert np.allclose(PX, [30, 40, 20]) and np.allclose(PW, [.6, .2, .2]) and round(np.sqrt(VAR), 1) == 6.3
MANY = np.random.default_rng(3).normal(WIDE, np.sqrt(VAR), 100000)
assert round((MANY ** 2).mean()) == 940 and np.isclose(PW @ PX ** 2, 940) and np.isclose(PW @ (PX - 30) ** 2, 40) and (400 + 1600) / 2 == 1000

# ---------------------------------------------------------------------------- scouts for an ellipse
COV = np.array([[1.6, .7], [.7, .9]])
ROOT = np.linalg.cholesky(COV)
for _a in (np.sqrt(1.5), 1.0, .6, .3):
    _X, _w, _c = points(np.zeros(2), COV, _a)
    assert np.isclose(_w.sum(), 1) and np.allclose(_w @ _X, 0) and np.allclose((_w[:, None] * _X).T @ _X, COV)
assert f"{_w[0]:.0f} {_w[1]:.1f}" == "-10 2.8"
assert np.isclose(points(np.zeros(2), COV, 1e-3)[1][0], 1 - 1e6)


# ---------------------------------------------------------------------------- the banana (one echo at 1000 m, as in lecture one)
def place(e):
    e = np.atleast_2d(e)
    return np.c_[e[:, 0] * np.cos(e[:, 1]), e[:, 0] * np.sin(e[:, 1])]


ECHO, RE = np.array([1000.0, 0]), np.diag([10.0 ** 2, np.radians(15) ** 2])
EX, EW, EC = points(ECHO, RE, np.sqrt(1.5), 0, .5)                                # first recipe of Table 1 for two numbers
EY = place(EX)
MID = EW @ EY
PM = (EC[:, None] * (EY - MID)).T @ (EY - MID)
_r = np.random.default_rng(1)
SHIPS = place(np.c_[_r.normal(1000, 10, 200000), _r.normal(0, np.radians(15), 200000)])
RULER = np.einsum("ij,jk,ik->i", SHIPS - MID, np.linalg.inv(PM), SHIPS - MID).mean()
PB = np.diag([100, (1000 * np.radians(15)) ** 2])
RULER0 = np.einsum("ij,jk,ik->i", SHIPS - [1000, 0], np.linalg.inv(PB), SHIPS - [1000, 0]).mean()
assert round(np.degrees(EX[2, 1])) == 26 and round(MID[0]) == round(SHIPS[:, 0].mean()) == 966
assert round(np.sqrt(PM[0, 0])) == 49 and round(SHIPS[:, 0].std()) == 48 and f"{RULER:.1f}" == "2.0" and RULER0 > 30

# ---------------------------------------------------------------------------- the lane
LX, LW, LC = points(np.array([400.0]), [[175 ** 2 / 2.5]], 1, 1.5, 0)
LX = LX[:, 0]
LZ = np.hypot(LX, 300)
ZH = LW @ LZ
S = LC @ (LZ - ZH) ** 2 + 20 ** 2
GAIN = LC @ ((LX - 400) * (LZ - ZH)) / S
NEW, SNEW = 400 + GAIN * (560 - ZH), np.sqrt(175 ** 2 / 2.5 - GAIN ** 2 * S)
assert np.allclose(LX, [400, 575, 225]) and [round(z) for z in LZ] == [500, 649, 375] and round(175 / np.sqrt(2.5)) == 111
assert round(ZH) == 505 and round(560 - ZH) == 55 and f"{GAIN:.1f}" == "1.2" and round(NEW) == 467 and round(GAIN * (560 - ZH)) == 67
assert round(np.sqrt(560 ** 2 - 300 ** 2)) == 473 and round(SNEW) == 26
assert round(np.cos(np.radians(50)), 2) == .64 and f"{np.cos(np.radians(25)):.2f}" == "0.91"


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "open.5": "a strange name",
        "pizza.4": "30 squared = 900?",
        "more.4": "you know this from Module 5",
        "filter.1": "put the scouts to work",
        "limits.6": "does it help?",
    }

    # ============================================================ shared pictures
    def pizza(self, at, d, k=.062, name=True):
        """A pizza, d centimetres wide."""
        o, r = pic(at), d * k / 2
        g = VGroup(Circle(r, color="#b8843c", fill_color="#e8b54a", fill_opacity=1, stroke_width=9).move_to(o))
        for q, a in ((.55, .4), (.6, 1.9), (.5, 3.3), (.62, 4.9), (.05, 0)):
            g.add(Dot(o + r * q * np.array([np.cos(a), np.sin(a), 0]), radius=.17 * r, color="#c0392b"))
        if name:
            g.add(txt(f"{d:g} cm", 38).move_to(o + (r + .4) * DOWN))
        g.audit_ok = True
        return g

    W = np.array([[-5.6, 1.6], [-3.6, 1.45], [-1.6, 1.0], [.3, .1], [1.9, -1.0], [3.2, -2.1]])

    def slide(self, closed=True):
        """A closed water slide with a bend, and the water."""
        m = VMobject(color="#2f7fb5", stroke_width=95).set_points_smoothly([pic(p) for p in self.W])
        n = VMobject(color="#5fb3e6", stroke_width=75).set_points_smoothly([pic(p) for p in self.W])
        w = Rectangle(width=5.4, height=.7, stroke_width=0, fill_color="#1f5f8b", fill_opacity=1).move_to([3.7, -2.75, 0])
        g = VGroup(w, m, n)
        if closed:
            g.add(VMobject(color="#1d4e70", stroke_width=60).set_points_smoothly([pic(p) for p in self.W[1:5]]))
        g.audit_ok = True
        return g

    def kid(self, at, c=SCOUT, k=1.0):
        o = pic(at)
        g = VGroup(Circle(.17 * k, color=c, fill_color=c, fill_opacity=1, stroke_width=0).move_to(o + .22 * k * UP), Line(o + .06 * k * UP, o + .3 * k * DOWN, color=c, stroke_width=12 * k))
        return g

    def mats(self, x, c=GREEN):
        return Rectangle(width=1.3, height=.22, color=c, fill_color=c, fill_opacity=1, stroke_width=0).move_to([x, -2.3, 0])

    def dough(self, o=(-5.4, -2.3), w=6.6, h=4.4):
        """Dough over width: the curve, with the function P(width, dough)."""
        g, P = self.graph((10, 45), (0, 2050), (), xname="", yname="dough", o=o, w=w, h=h)
        x = np.linspace(10, 45, 60)
        g.add(self.curve(P, x, x ** 2, CURVE, 7), txt("width", 34, GREY_B).move_to(P(45, 0) + .75 * RIGHT))
        return g, P

    def drop(self, P, x, c=SCOUT, label=None, r=.13):
        g = VGroup(DashedLine(P(x, 0), P(x, x * x), color=c, stroke_width=5), DashedLine(P(x, x * x), P(10, x * x), color=c, stroke_width=5), Dot(P(x, x * x), radius=r, color=c))
        if label:
            g.add(txt(f"{x:g}", 36, c).move_to(P(x, 0) + .4 * DOWN))
        return g

    def bars3(self, X, W, o, k=.13, h=3.0, c=SCOUT, base=30, names=None):
        """Weights as bars over the scouts."""
        o = pic(o)
        g = VGroup(Line(o + 2.4 * LEFT, o + 2.4 * RIGHT, color=GREY_B, stroke_width=5))
        for i, (x, w) in enumerate(zip(X, W)):
            p = o + k * (x - base) * RIGHT
            g.add(Rectangle(width=.5, height=h * w, color=c, fill_color=c, fill_opacity=.8, stroke_width=0).move_to(p + h * w / 2 * UP), txt(f"{100 * w:.0f}%", 38).move_to(p + (h * w + .35) * UP), txt(f"{x:g}", 38, c).move_to(p + .4 * DOWN))
        return g

    def team(self, o, k, a, color=SCOUT, r=.13, cov=COV):
        X = points(np.zeros(2), cov, a)[0]
        return VGroup(*[Dot(pic(o) + k * np.array([x, y, 0]), radius=r, color=color) for x, y in X])

    BO, BK = (.2, -.15), .0052

    def m2(self, x):
        return pic(self.BO) + self.BK * np.array([x[0], x[1], 0])

    def radar(self, at, k=1.2):
        return VGroup(Circle(.2, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5), Line([-.42, 0, 0], [.42, 0, 0], color=WHITE, stroke_width=10).rotate(PI / 3)).scale(k).move_to(pic(at))

    def bent(self):
        s = 1000 * np.radians(30)
        return self.specks([self.m2(p) for p in SHIPS[:300] if abs(p[1]) < s], CLOUD, .04)

    def egg(self, m, P, c, n=2.0, sw=7):
        e = self.ell(self.m2(m), self.BK, P, c, n, sw=sw)
        e.audit_ok = True
        return e

    def five(self, r=.14):
        g = VGroup(*[Dot(self.m2(y), radius=r, color=SCOUT) for y in EY])
        g.audit_ok = True
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.slide())], rt=.6)
        t.at("a whole school class", *[FadeIn(self.kid((-6.3 + .35 * (j % 3), 2.35 - .1 * (j % 2)), c)) for j, c in enumerate((SCOUT, GREEN, "#ff8a80"))])
        t.at("put the mats", FadeIn(self.mats(3.2)), FadeIn(T("?", 4.6, -1.9, 60, SEE_)))

    def p_open_2(self, t):
        self.show([FadeIn(self.slide())], rt=.4)
        a, b = pic(self.W[0]), pic(self.W[1])
        t.at("the first metre", FadeIn(arrow2(a, a + 1.1 * (b - a), RED, sw=12)))
        t.at("you draw a straight line", FadeIn(DashedLine(b, b + 4.6 * (b - a), color=RED, stroke_width=8)))
        t.at("the mats at the end of", FadeIn(self.mats(0).move_to(b + 4.75 * (b - a) + .15 * DOWN)))
        t.at("in the wrong place", FadeIn(T("wrong place", 4.6, 1.7, 48, RED)))

    def p_open_3(self, t):
        self.show([FadeIn(self.slide())], rt=.4)
        k = [self.kid((-5.6 + dx, 2.3), SCOUT, 1.2) for dx in (-.6, 0, .6)]
        t.at("You ask three children", *[FadeIn(x) for x in k])
        t.at("where they come out", *[x.animate.move_to([2.7 + .55 * j, -2.1, 0]) for j, x in enumerate(k)], rt=1.6)
        t.at("you put the mats there", FadeIn(Rectangle(width=2.0, height=.22, color=GREEN, fill_color=GREEN, fill_opacity=1, stroke_width=0).move_to([3.25, -2.6, 0])), FadeIn(T("right place", 4.6, .4, 48, GREEN)))

    def p_open_4(self, t):
        self.show([FadeIn(self.card(["old: a straight line", "from one point"], (-3.4, .8, 0), 5.6, 42, RED))], rt=.4)
        t.at("the extended Kalman filter", FadeIn(T("EKF", -3.4, -.9, 60, RED)))
        t.at("The second way", FadeIn(self.card(["new: a few scouts", "through the curve"], (3.4, .8, 0), 5.6, 42, GREEN)))
        t.at("a few scouts", FadeIn(T("today", 3.4, -.9, 60, GREEN)))

    def p_open_5(self, t):
        self.show([], rt=.2)
        t.at("the unscented Kalman", FadeIn(T("unscented Kalman filter", 0, 1.5, 54)))
        t.at("U K F", FadeIn(T("UKF", 0, 0, 100, SCOUT)))
        t.at("the late nineteen", FadeIn(T("late 1990s", 0, -1.7, 48, GREY_A)))

    def p_open_6(self, t):
        self.show([FadeIn(self.radar(self.BO))], rt=.4)
        t.at("The banana", FadeIn(self.bent()))
        t.at("a straight ellipse", FadeIn(self.egg([1000, 0], PB, OLD)))
        t.at("Here it is", FadeIn(T("today: solved", -3.4, 1.4, 52, GREEN)))

    def p_open_7(self, t):
        self.goals(t, ["Choose the scouts and their weights", "What they get exactly right", "Build a filter with them", "When it's worth the work"],
                   ["choose the scouts", "exactly right", "build a filter", "when it's worth"], "After this lecture", 44, .6)

    # ============================================================ 1 - pizza
    def p_pizza_1(self, t):
        self.show([FadeIn(self.pizza((-4.2, .2), 30, .075))], rt=.4)
        t.at("some are smaller", FadeIn(self.pizza((-.6, .2), 22, .075)), FadeIn(self.pizza((3.4, .2), 38, .075)))
        t.at("about six centimetres", FadeIn(T("average 30 cm, sigma about 6 cm", 0, -2.5, 46)))

    def p_pizza_2(self, t):
        g, P = self.dough()
        self.show([], rt=.2)
        t.at("on its area", FadeIn(g))
        t.at("the width times the width", FadeIn(tex(r"d = w^2", size=110, color=CURVE).move_to([4.2, 1.4, 0])))
        t.at("that's nine hundred", FadeIn(self.drop(P, 30, WHITE, True)), FadeIn(T("30 × 30 = 900", 4.2, -.2, 48)))

    def p_pizza_3(self, t):
        self.show([], rt=.2)
        t.at("one thousand pizzas", *[FadeIn(self.pizza((-5.2 + 1.5 * j, 1.0), d, .035, False)) for j, d in enumerate((30, 24, 35, 28, 40, 21, 31, 33))])
        t.at("Nine hundred", FadeIn(T("900 each?", 0, -1.3, 64, SEE_)))

    def p_pizza_4(self, t):
        self.show([], rt=.2)
        t.at("the average dough is", FadeIn(T("30 → 900 ?", 0, 2.2, 50, GREY_A)))
        t.at("One is twenty wide", FadeIn(self.pizza((-3.9, -.2), 20, .072)), FadeIn(self.pizza((3.9, -.2), 40, .072)))
        t.at("the average is thirty", FadeIn(T("average 30", 0, -.2, 46)))

    def p_pizza_5(self, t):
        self.show([], rt=.2)
        t.at("The small one needs", FadeIn(self.bar(-3.6, -2.0, 4 * .23, SCOUT, "20 cm", "400", 1.5, 42)))
        t.at("The large one needs", FadeIn(self.bar(-1.0, -2.0, 16 * .23, SCOUT, "40 cm", "1600", 1.5, 42)))
        t.at("is one thousand", FadeIn(DashedLine([-4.6, -2 + 2.3, 0], [1.4, -2 + 2.3, 0], color=GREEN, stroke_width=7)), FadeIn(T("average: 1000", 4.2, .3, 48, GREEN)))
        t.at("Not nine hundred", FadeIn(T("not 900", 4.2, -.7, 48, RED)))

    def p_pizza_6(self, t):
        self.show([], rt=.2)
        t.at("the average of the outputs", FadeIn(T("average of the outputs", 0, 1.4, 54, GREEN)))
        t.at("isn't the output", FadeIn(tex(r"\ne", size=120).move_to([0, .1, 0])), FadeIn(T("output of the average", 0, -1.2, 54, RED)))

    def p_pizza_7(self, t):
        self.show([], rt=.2)
        t.at("one hundred thousand", FadeIn(T("100 000 pizzas", 0, 1.9, 50)))
        t.at("nine hundred and forty", FadeIn(T("940", 0, .3, 110, GREEN)))
        t.at("you order dough for", FadeIn(T("ordered: 900. Out of dough.", 0, -1.6, 48, RED)))

    def p_pizza_8(self, t):
        g, P = self.dough()
        self.show([FadeIn(g)], rt=.4)
        t.at("the best guess, and it", FadeIn(self.drop(P, 30, RED, True)))
        t.at("Thirty in", FadeIn(T("30 in, 900 out", 4.2, .9, 48, RED)))
        t.at("exactly this mistake", FadeIn(T("truth: 940", 4.2, -.2, 48, GREEN)))

    def p_pizza_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("moves the average", "a bent curve moves the average", CURVE), ("only sends the middle", "the EKF only sends the middle", RED), ("so it misses that", "so it misses the move", RED)], 0, 1.3, 1.3, 50)

    # ============================================================ 2 - scouts
    def p_scouts_1(self, t):
        x = np.linspace(-1.8, 1.8, 50)
        self.show([FadeIn(T("Julier and Uhlmann", 0, 2.2, 42, GREY_A))], rt=.4)
        t.at("we have a curve and a bell", FadeIn(VMobject(color=CURVE, stroke_width=8).set_points_as_corners([[-3.6 + u, .3 + .45 * u * u * .7 + .35 * np.sin(2.2 * u), 0] for u in x])), FadeIn(self.bell((3.4, -.3), .6, 1.6, SCOUT)))
        t.at("keep the curve", FadeIn(T("keep it", -3.6, -1.4, 50, GREEN)))
        t.at("replace the bell", FadeIn(T("replace it", 3.4, -1.4, 50, SCOUT)))

    BB = (0, -1.4)

    def p_scouts_2(self, t):
        b = self.bell(self.BB, .13 * np.sqrt(VAR), 2.6, GREY_B)
        o = pic(self.BB)
        self.show([FadeIn(b), FadeIn(Line(o + 4 * LEFT, o + 4 * RIGHT, color=GREY_B, stroke_width=5))], rt=.4)

        def s(x):
            return VGroup(Dot(o + .13 * (x - 30) * RIGHT, radius=.17, color=SCOUT), txt(f"{x:g}", 42, SCOUT).move_to(o + .13 * (x - 30) * RIGHT + .5 * DOWN))
        t.at("One in the middle", FadeIn(s(30)))
        t.at("at forty, and at twenty", FadeIn(s(40)), FadeIn(s(20)))
        t.at("sigma points", FadeIn(T("sigma points = scouts", 0, 2.2, 52, SCOUT)))

    def p_scouts_3(self, t):
        self.show([], rt=.2)
        t.at("Which one should count more", *[FadeIn(self.kid((x, .5), SCOUT, 2.4)) for x in (-3, 0, 3)], FadeIn(T("Who counts more?", 0, -1.6, 56, SEE_)))

    def p_scouts_4(self, t):
        g = self.bars3(PX, PW, (0, -1.6), .24, 4.6)
        self.show([FadeIn(g[0])], rt=.4)
        t.at("sixty percent", FadeIn(g[1:4]))
        t.at("twenty percent each", FadeIn(g[4:]))
        t.at("one hundred percent", FadeIn(T("60 + 20 + 20 = 100 %", 0, 2.35, 44, GREEN)))

    def p_scouts_5(self, t):
        self.show([FadeIn(self.bars3(PX, PW, (-3.2, -1.6), .17, 4.4))], rt=.4)
        t.at("so the average is thirty", FadeIn(T("average 30", 3.4, 1.4, 50, GREEN)))
        t.at("The middle one has", FadeIn(T("middle: 0", 3.4, .2, 46)))
        t.at("Ten times ten", FadeIn(T("outside: 10 × 10 = 100", 3.4, -.8, 44)))

    def p_scouts_6(self, t):
        self.show([], rt=.2)
        t.at("Twenty percent of one", FadeIn(tex(r"0.2 \cdot 100 + 0.2 \cdot 100 = 40", size=88).move_to([0, 1.7, 0])))
        t.at("about six point three", FadeIn(tex(r"\sqrt{40} \approx 6.3", size=100, color=GREEN).move_to([0, .1, 0])))
        t.at("the same average, and", FadeIn(T("3 pizzas = the whole crowd", 0, -1.7, 50, SCOUT)))

    def p_scouts_7(self, t):
        g, P = self.dough()
        self.show([FadeIn(g)], rt=.4)
        for cue, x, s, y in (("Twenty gives", 20, "20 → 400", 1.5), ("Thirty gives", 30, "30 → 900", .6), ("Forty gives", 40, "40 → 1600", -.3)):
            t.at(cue, FadeIn(self.drop(P, x, SCOUT, True)), FadeIn(T(s, 4.2, y, 48, SCOUT)))
        t.at("just calculate three", FadeIn(T("no slopes", 4.2, -1.7, 48, GREEN)))

    def p_scouts_8(self, t):
        self.show([], rt=.2)
        for cue, s, y in (("Sixty percent of nine", r"0.6 \cdot 900 = 540", 2.0), ("Twenty percent of four", r"0.2 \cdot 400 = 80", .95), ("Twenty percent of sixteen", r"0.2 \cdot 1600 = 320", -.1)):
            t.at(cue, FadeIn(tex(s, size=80).move_to([0, y, 0])))
        t.at("Nine hundred and forty", FadeIn(Line([-3, -.8, 0], [3, -.8, 0], color=WHITE, stroke_width=5)), FadeIn(T("940", 0, -1.7, 90, GREEN)))

    def p_scouts_9(self, t):
        self.show([], rt=.2)
        t.at("The same as with", FadeIn(T("100 000 pizzas: 940", 0, 1.3, 54)))
        t.at("we only needed three", FadeIn(T("3 scouts: 940", 0, 0, 54, GREEN)))
        t.at("there must be a trick", FadeIn(T("A trick?", 0, -1.6, 54, SEE_)))

    def p_scouts_10(self, t):
        self.show([], rt=.2)
        t.at("carry the average and", FadeIn(T("average + spread", 0, .8, 60, SCOUT)))
        t.at("that's all you need", FadeIn(T("enough for the right average here", 0, -.8, 48, GREEN)))

    def p_scouts_11(self, t):
        self.show([], rt=.2)
        t.at("Don't replace the curve", FadeIn(T("keep the curve", 0, 2.1, 50, CURVE)))
        t.at("by a few chosen points", FadeIn(VGroup(*self.flow([["bell"], ["scouts"], ["curve"], ["average"]], .2, [WHITE, SCOUT, CURVE, GREEN], w=2.4, size=42))))
        t.at("the weighted average", FadeIn(T("send, then take the weighted average", 0, -1.9, 46, GREEN)))

    # ============================================================ 3 - more
    MO, MK = (0, -.2), 1.25

    def p_more_1(self, t):
        self.show([], rt=.2)
        t.at("east and north", FadeIn(self.cross_axes((-.2, -.4), (4.0, 2.6), ("east", "north"), back=.7)))
        t.at("now we have an ellipse", FadeIn(self.ell((-.2, -.4), 1.1, COV, CLOUD, 1.6, sw=7)))
        t.at("Where should they stand", FadeIn(T("Where?", 4.4, 1.7, 56, SEE_)))

    def p_more_2(self, t):
        d = self.team((-3.2, 0), 1.0, np.sqrt(1.5))
        self.show([FadeIn(self.ell((-3.2, 0), 1.0, COV, CLOUD, np.sqrt(3), sw=6))], rt=.4)
        t.at("One stands in the middle", FadeIn(d[0]))
        t.at("that's two pairs", FadeIn(d[1:]))
        t.at("two n plus one", FadeIn(tex(r"2n + 1", size=120, color=SCOUT).move_to([3.4, 1.0, 0])))
        t.at("that's thirteen", FadeIn(T("n = 6: 13 scouts", 3.4, -.6, 48)))

    def p_more_3(self, t):
        o = pic(self.MO)
        self.show([FadeIn(self.ell(self.MO, self.MK, COV, CLOUD, 1.7, sw=7)), FadeIn(Dot(o, radius=.15, color=SCOUT))], rt=.4)
        t.at("in which directions", *[FadeIn(DashedLine(o, o + 2.6 * np.array([np.cos(a), np.sin(a), 0]), color=GREY_A, stroke_width=5)) for a in np.radians([0, 30, 60, 90])], FadeIn(T("?", 3.6, 1.5, 80, SEE_)))

    def p_more_4(self, t):
        self.show([], rt=.2)
        t.at("the square root of a matrix", FadeIn(T("square root of a matrix", 0, 2.0, 50)))
        t.at("L times L transposed", FadeIn(tex(r"\mathbf L\,\mathbf L^T = \mathbf P", size=130, color=SCOUT).move_to([0, .3, 0])))
        t.at("The Cholesky factor", FadeIn(T("Cholesky factor", 0, -1.6, 50, GREEN)))

    def p_more_5(self, t):
        o, k, a = pic((-2.6, 0)), 1.0, np.sqrt(3)
        d = self.team((-2.6, 0), k, np.sqrt(1.5), r=.17)
        c = [k * a * np.array([*ROOT[:, j], 0]) for j in (0, 1)]
        self.show([FadeIn(self.ell((-2.6, 0), k, COV, CLOUD, a, sw=6)), FadeIn(d[0])], rt=.4)
        t.at("Each column of L", FadeIn(tex(r"\mathbf L = \begin{bmatrix}\ \mathbf l_1 & \mathbf l_2\ \end{bmatrix}", size=84).move_to([3.6, 1.3, 0])))
        t.at("along the first column", FadeIn(arrow2(o, o + c[0], WHITE, sw=9)), FadeIn(d[1]), FadeIn(tex(r"\mathbf l_1", size=64).move_to(o + c[0] + [.55, .1, 0])))
        t.at("the same way backwards", FadeIn(arrow2(o, o - c[0], GREY_B, sw=6)), FadeIn(d[3]))
        t.at("with the second column", FadeIn(arrow2(o, o + c[1], WHITE, sw=9)), FadeIn(arrow2(o, o - c[1], GREY_B, sw=6)), FadeIn(d[2]), FadeIn(d[4]), FadeIn(tex(r"\mathbf l_2", size=64).move_to(o + c[1] + [0, .5, 0])))

    def p_more_6(self, t):
        o, a = pic((-2.6, 0)), np.sqrt(3)
        w, V = np.linalg.eigh(COV)
        self.show([FadeIn(self.ell((-2.6, 0), 1.0, COV, CLOUD, a, sw=6)), FadeIn(self.team((-2.6, 0), 1.0, np.sqrt(1.5), r=.16))], rt=.4)
        t.at("the axes of the ellipse", *[FadeIn(DashedLine(o - a * np.sqrt(w[j]) * pic(V[:, j]), o + a * np.sqrt(w[j]) * pic(V[:, j]), color=GREY_A, stroke_width=5)) for j in (0, 1)])
        t.at("Any square root", FadeIn(T("any root works", 3.6, 1.2, 48, GREEN)))
        t.at("the lower Cholesky", FadeIn(T("here: lower Cholesky", 3.6, 0, 44, SCOUT)))

    def p_more_7(self, t):
        a = ValueTracker(np.sqrt(1.0))
        o = (-3.2, .2)
        d = always_redraw(lambda: self.team(o, .95, a.get_value(), r=.16))
        self.show([FadeIn(self.ell(o, .95, COV, CLOUD, 1.6, sw=6)), FadeIn(d)], rt=.4)
        t.at("the root of n plus lambda", FadeIn(tex(r"\mathbf L\,\mathbf L^T = (n + \lambda)\,\mathbf P", size=74, color=SCOUT).move_to([3.3, .9, 0])))
        t.at("go further out", a.animate.set_value(1.45), FadeIn(T("larger λ: further out", 3.4, -.7, 44)), rt=1.6)
        self.stop(d)

    def p_more_8(self, t):
        self.show([], rt=.2)
        t.at("The middle gets lambda", FadeIn(tex(r"W_0 = \frac{\lambda}{n + \lambda}", size=86, color=SCOUT).move_to([-3.3, .9, 0])), FadeIn(T("middle", -3.3, -.7, 44)))
        t.at("every other scout gets", FadeIn(tex(r"W_i = \frac{1}{2(n + \lambda)}", size=86, color=SCOUT).move_to([3.3, .9, 0])), FadeIn(T("each of the others", 3.3, -.7, 44)))
        t.at("they count less", FadeIn(T("far away: count less. Close: count more", 0, -2.2, 46)))

    def p_more_9(self, t):
        self.show([], rt=.2)
        for j, a in enumerate((np.sqrt(1.5), 1.0, .5)):
            t.at(("Whatever you choose", "the right average", "the right covariance")[j], FadeIn(self.ell((-4.2 + 4.2 * j, .5), .75, COV, CLOUD, 1.7, sw=6)), FadeIn(self.team((-4.2 + 4.2 * j, .5), .75, a, r=.12)))
        t.at("the same bell", FadeIn(T("always the same bell", 0, -2.0, 52, GREEN)))

    def p_more_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("two n plus one", "2n + 1 scouts", SCOUT), ("a pair along each", "one middle, a pair per column of the root", WHITE), ("They always carry", "always the right average and covariance", GREEN)], 0, 1.3, 1.3, 46)

    # ============================================================ 4 - knobs
    def dials(self, hot=None, y=.6):
        g = VGroup()
        for j, (s, a) in enumerate(((r"\alpha", 2.3), (r"\beta", 1.2), (r"\kappa", 3.9))):
            c = SCOUT if hot in (None, j) else GREY_D
            o = np.array([-4 + 4 * j, y, 0])
            g.add(VGroup(Circle(.95, color=c, fill_color=GREY_E, fill_opacity=1, stroke_width=7).move_to(o), Line(o, o + .8 * np.array([np.cos(a), np.sin(a), 0]), color=c, stroke_width=12), tex(s, size=90, color=c).move_to(o + 1.6 * DOWN)))
        return g

    def p_knobs_1(self, t):
        self.show([], rt=.2)
        g = self.dials()
        t.at("You do", FadeIn(T("three knobs", 0, 2.35, 48)))
        for j, cue in enumerate(("Alpha, beta, and", "beta, and kappa", "kappa")):
            t.at(cue, FadeIn(g[j]), rt=.6)
        t.at("what they do", FadeIn(T("What do they do?", 0, -2.4, 50, SEE_)))

    def p_knobs_2(self, t):
        a = ValueTracker(np.sqrt(1.5))
        o = (-3.4, 0)
        d = always_redraw(lambda: self.team(o, .95, a.get_value(), r=.15))
        self.show([FadeIn(self.ell(o, .95, COV, CLOUD, 1.7, sw=6)), FadeIn(d)], rt=.4)
        t.at("Alpha is the important", FadeIn(tex(r"\alpha", size=130, color=SCOUT).move_to([3.4, 1.7, 0])))
        t.at("lambda is alpha squared", FadeIn(tex(r"\lambda = \alpha^2 (n + \kappa) - n", size=72).move_to([3.4, .1, 0])))
        t.at("stay close to the middle", a.animate.set_value(.35), FadeIn(T("small α: close", 3.4, -1.4, 48)), rt=1.8)
        self.stop(d)

    def p_knobs_3(self, t):
        self.show([], rt=.2)
        t.at("Why would you", FadeIn(T("Why so close?", 0, .3, 64, SEE_)))

    def p_knobs_4(self, t):
        land = Polygon([2.6, 3.0, 0], [6.8, 3.0, 0], [6.8, -3.2, 0], [1.6, -3.2, 0], [2.2, -1.2, 0], [1.8, .6, 0], stroke_width=0, fill_color="#3f6b3f", fill_opacity=1)
        land.audit_ok = True
        o = pic((-.4, -.3))
        self.show([FadeIn(self.boat(o, 1.0, 40))], rt=.4)
        t.at("close to a coast", FadeIn(land))
        d = VGroup(*[Dot(o + x, radius=.16, color=SCOUT) for x in (3.2 * RIGHT, 3.2 * LEFT, 1.8 * UP, 1.8 * DOWN)])
        t.at("stands on the land", FadeIn(d), FadeIn(Circle(.45, color=RED, stroke_width=7).move_to(d[0])))
        t.at("keep the scouts closer", d.animate.scale(.45, about_point=o), rt=1.2)

    def p_knobs_5(self, t):
        self.show([FadeIn(Line([-5, 0, 0], [2.6, 0, 0], color=GREY_B, stroke_width=5))], rt=.4)
        t.at("they need huge weights", FadeIn(T("close: huge weights", 0, 2.35, 46)))
        t.at("zero point three", FadeIn(T("α = 0.3, n = 2", 4.5, -.9, 46, SCOUT)))
        u = .19
        t.at("plus two point eight", *[FadeIn(Rectangle(width=.8, height=2.8 * u * 1.4, stroke_width=0, fill_color=GREEN, fill_opacity=.9).move_to([x, 2.8 * u * .7, 0])) for x in (-4.4, -2.9, .5, 2.0)], *[FadeIn(T("+2.8", x, 1.15, 40, GREEN)) for x in (-4.4, -2.9, .5, 2.0)])
        t.at("minus ten", FadeIn(Rectangle(width=.8, height=10.1 * u * 1.2, stroke_width=0, fill_color=RED, fill_opacity=.9).move_to([-1.2, -10.1 * u * .6, 0])), FadeIn(T("−10", .1, -1.6, 50, RED)))

    def p_knobs_6(self, t):
        self.show([], rt=.2)
        t.at("the sum is still one", FadeIn(tex(r"4 \cdot 2.78 - 10.11 = 1", size=92).move_to([0, 1.5, 0])))
        t.at("zero point zero zero one", FadeIn(tex(r"\alpha = 0.001", size=92, color=SCOUT).move_to([0, 0, 0])))
        t.at("minus one million", FadeIn(tex(r"W_0 \approx -1\,000\,000", size=92, color=RED).move_to([0, -1.5, 0])))

    def p_knobs_7(self, t):
        self.show([], rt=.2)
        t.at("With negative weights", FadeIn(T("negative weights", 0, 2.0, 52, RED)))
        t.at("a negative variance", FadeIn(T("a variance below zero?", 0, .8, 48)))
        t.at("your square root fails", FadeIn(tex(r"\sqrt{-0.01}", size=120, color=RED).move_to([0, -.9, 0])), FadeIn(T("the filter stops", 0, -2.3, 46, RED)))

    def p_knobs_8(self, t):
        self.show([FadeIn(self.dials(1))], rt=.4)
        t.at("The weight of the middle", FadeIn(T("the middle weight, for the covariance", 0, 2.35, 44)))
        t.at("the papers suggest two", FadeIn(tex(r"\beta = 2", size=96, color=SCOUT).move_to([0, -2.4, 0])))
        t.at("That's your derivation", FadeIn(T("why? D8", 4.2, -2.4, 48, SEE_)))

    def p_knobs_9(self, t):
        self.show([FadeIn(self.dials(2))], rt=.4)
        t.at("it's zero", FadeIn(tex(r"\kappa = 0", size=96, color=SCOUT).move_to([4, -2.4, 0])))
        t.at("a good reason", FadeIn(T("leave it at zero", -1.4, -2.4, 48, GREEN)))

    def p_knobs_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Alpha sets", "α: how far the scouts go", SCOUT), ("large negative weight", "small α: large negative middle weight", RED), ("Beta is two", "β = 2 for a bell, κ is usually 0", GREEN)], 0, 1.3, 1.3, 48)

    # ============================================================ 5 - bend
    def p_bend_1(self, t):
        o, a = pic(self.BO), np.radians(15)
        self.show([FadeIn(self.radar(self.BO))], rt=.4)
        t.at("one thousand metres", Create(Line(o + .4 * RIGHT, self.m2([1000, 0]), color=GREY_B, stroke_width=5)), FadeIn(T("1000 m", -3.4, 1.8, 50)))
        t.at("good to ten metres", FadeIn(T("distance: ±10 m", -3.4, .7, 44)))
        t.at("Fifteen degrees", FadeIn(Polygon(o, o + 5 * np.array([np.cos(a), np.sin(a), 0]), o + 5 * np.array([np.cos(a), -np.sin(a), 0]), stroke_width=0, fill_color=OLD, fill_opacity=.25)), FadeIn(T("bearing: ±15°", -3.4, -.2, 44, OLD)))
        t.at("bent around the radar", FadeIn(self.bent()))

    def p_bend_2(self, t):
        o = np.array([-1.0, -.2, 0])
        ax = VGroup(arrow2(o + 4.6 * LEFT, o + 5.0 * RIGHT, GREY_B, sw=5), arrow2(o + 2.6 * DOWN, o + 2.7 * UP, GREY_B, sw=5), txt("bearing", 36, GREY_B).move_to(o + [5.9, 0, 0]), txt("distance", 36, GREY_B).move_to(o + [1.2, 2.6, 0]))
        self.show([FadeIn(ax)], rt=.4)
        t.at("One in the middle", FadeIn(Dot(o, radius=.17, color=SCOUT)))
        t.at("more or less distance", *[FadeIn(Dot(o + 1.5 * s * UP, radius=.17, color=SCOUT)) for s in (1, -1)], FadeIn(T("+17 m", o[0] - 1.1, o[1] + 1.5, 38)), FadeIn(T("−17 m", o[0] - 1.1, o[1] - 1.5, 38)))
        t.at("more or less bearing", *[FadeIn(Dot(o + 3.2 * s * RIGHT, radius=.17, color=SCOUT)) for s in (1, -1)])
        t.at("twenty six degrees", FadeIn(T("+26°", o[0] + 3.2, o[1] - .55, 42)), FadeIn(T("−26°", o[0] - 3.2, o[1] - .55, 42)))
        assert round(10 * np.sqrt(3)) == 17

    def p_bend_3(self, t):
        self.show([FadeIn(self.radar(self.BO))], rt=.4)
        t.at("with sine and cosine", FadeIn(tex(r"\begin{aligned}x &= r\cos\theta\\ y &= r\sin\theta\end{aligned}", size=84).move_to([-3.6, .6, 0])))
        t.at("they land on the banana", FadeIn(self.bent()), FadeIn(self.five()))
        t.at("through the real curve", FadeIn(T("the real curve", -3.6, -1.4, 46, GREEN)))

    def p_bend_4(self, t):
        self.show([FadeIn(self.radar(self.BO)), FadeIn(self.bent()), FadeIn(self.five())], rt=.4)
        t.at("the average of the scouts", FadeIn(T("average of the five", -3.4, 1.4, 44, GREEN)))
        t.at("their spread around", FadeIn(T("spread of the five", -3.4, .4, 44, GREEN)))
        t.at("simple weighted sums", FadeIn(T("weighted sums", -3.4, -1.2, 50, SCOUT)))

    def p_bend_5(self, t):
        self.show([FadeIn(self.radar(self.BO)), FadeIn(self.bent()), FadeIn(self.five())], rt=.4)
        t.at("where's the new middle", FadeIn(T("the middle: ?", -3.4, .6, 56, SEE_)))

    def p_bend_6(self, t):
        self.show([FadeIn(self.radar(self.BO)), FadeIn(self.bent()), FadeIn(self.five())], rt=.4)
        t.at("nine hundred and sixty six metres", FadeIn(Dot(self.m2(MID), radius=.2, color=GREEN)), FadeIn(T("scouts: 966 m", -3.4, 1.2, 48, GREEN)))
        t.at("two hundred thousand random", FadeIn(T("200 000 ships:", -3.4, -.4, 44, CLOUD)))
        t.at("is at nine hundred", FadeIn(T("966 m", -3.4, -1.2, 48, CLOUD)))

    def p_bend_7(self, t):
        self.show([], rt=.2)
        for cue, x, v, c, n in (("said ten metres", -4, 10, RED, "old filter"), ("say forty nine", 0, 49, GREEN, "5 scouts"), ("ships say forty eight", 4, 48, CLOUD, "200 000 ships")):
            t.at(cue, FadeIn(self.bar(x, -1.9, v * .075, c, n, f"{v} m", 1.7, 44)))

    def p_bend_8(self, t):
        self.show([FadeIn(self.radar(self.BO)), FadeIn(self.bent())], rt=.4)
        t.at("For the straight ellipse", FadeIn(e := self.egg([1000, 0], PB, RED)), FadeIn(T("old: more than 30", -3.4, 1.2, 46, RED)))
        t.at("For the new ellipse", FadeOut(e), FadeIn(self.egg(MID, PM, GREEN)), FadeIn(T("new: 2.0", -3.4, 0, 60, GREEN)))
        t.at("honest again", FadeIn(T("honest", -3.4, -1.4, 50, GREEN)))

    def p_bend_9(self, t):
        self.show([FadeIn(self.radar(self.BO)), FadeIn(self.bent()), FadeIn(self.egg(MID, PM, GREEN))], rt=.4)
        t.at("where no ship can be", *[FadeIn(Circle(.3, color=RED, stroke_width=6).move_to(self.m2([905, y]))) for y in (140, -140)], FadeIn(T("no ships here", -3.4, 1.2, 46, RED)))
        t.at("the best straight bell", FadeIn(T("a straight bell", -3.4, -.4, 46, GREEN)), FadeIn(T("for a crooked cloud", -3.4, -1.1, 46, GREEN)))

    def p_bend_10(self, t):
        self.show([FadeIn(self.radar(self.BO))], rt=.4)
        t.at("land on the banana", FadeIn(self.bent()), FadeIn(self.five()))
        t.at("an honest ellipse", FadeIn(self.egg(MID, PM, GREEN)), FadeIn(T("an honest ellipse", -3.4, .7, 48, GREEN)))
        t.at("still an ellipse", FadeIn(T("but still an ellipse", -3.4, -.6, 46)))

    # ============================================================ 6 - exact
    def shape(self, x, kind, c=CURVE):
        u = np.linspace(-1.2, 1.2, 60)
        f = {0: .7 * u, 1: 1.1 * u ** 2 - .8, 2: .8 * np.sin(3.2 * u) - .1 * u}[kind]
        return VMobject(color=c, stroke_width=9).set_points_as_corners([[x + a, .9 + b, 0] for a, b in zip(u, f)])

    def p_exact_1(self, t):
        self.show([], rt=.2)
        t.at("how good is this", FadeIn(T("How good is it?", 0, 2.35, 50, SEE_)))
        t.at("three cases", *[FadeIn(self.shape(-4.2 + 4.2 * j, j)) for j in range(3)], *[FadeIn(T(s, -4.2 + 4.2 * j, -1.2, 44)) for j, s in enumerate(("a line", "a square", "the rest"))])

    def p_exact_2(self, t):
        self.show([FadeIn(self.shape(-3.6, 0))], rt=.4)
        t.at("The average is exact", FadeIn(T("average: exact", 2.6, 1.5, 52, GREEN)))
        t.at("the covariance is exact", FadeIn(T("covariance: exact", 2.6, .4, 52, GREEN)))
        t.at("every setting of the knobs", FadeIn(T("with every setting", 2.6, -.9, 46)))

    def p_exact_3(self, t):
        self.show([FadeIn(T("a test for your code", 0, 2.35, 46, SEE_))], rt=.4)
        t.at("Take a matrix", FadeIn(VGroup(*self.flow([["scouts"], ["$\\mathbf M"], ["collect"]], .8, [SCOUT, CURVE, GREEN], w=2.8, size=44, msize=70))))
        t.at("M P M transposed", FadeIn(tex(r"\mathbf M\,\mathbf P\,\mathbf M^T", size=110, color=GREEN).move_to([0, -1.3, 0])))

    def p_exact_4(self, t):
        self.show([FadeIn(self.shape(-4.2, 1))], rt=.4)
        t.at("the average is exact", FadeIn(T("average: exact", -4.2, -1.0, 44, GREEN)))
        t.at("the curve at the middle", FadeIn(T("curve at the middle", 2.2, 1.7, 46)))
        t.at("plus one extra term", FadeIn(T("+ a term with the covariance", 2.2, .7, 44, GREEN)))
        t.at("Nine hundred, plus", FadeIn(tex(r"900 + 40 = 940", size=100).move_to([2.2, -1.0, 0])))

    def p_exact_5(self, t):
        self.show([], rt=.2)
        t.at("x transposed M x", FadeIn(tex(r"y = \mathbf x^T\,\mathbf M\,\mathbf x", size=104, color=CURVE).move_to([0, 1.7, 0])))
        m = tex(r"\text{average} = \hat{\mathbf x}^T\mathbf M\hat{\mathbf x}", r"+\operatorname{tr}(\mathbf M\mathbf P)", size=92).move_to([0, 0, 0])
        t.at("the trace of M times P", FadeIn(m[0]), FadeIn(m[1].set_color(GREEN)))
        t.at("Kalman filter doesn't", FadeIn(T("the EKF misses the green part", 0, -1.7, 48, RED)))

    def p_exact_6(self, t):
        self.show([], rt=.2)
        t.at("the spread of a square", FadeIn(T("spread of a square", 0, 1.4, 54)))
        t.at("only exact for some", FadeIn(T("exact only for some settings", 0, .1, 48, SCOUT)))
        t.at("the derivation of this", FadeIn(T("which ones? D8", 0, -1.5, 54, SEE_)))

    def p_exact_7(self, t):
        self.show([FadeIn(self.shape(-4.0, 2))], rt=.4)
        t.at("very good, but not exact", FadeIn(T("good, not exact", 2.6, 1.4, 54, SCOUT)))
        t.at("forty nine metres", FadeIn(T("banana: 49 m, truth 48 m", 2.6, .1, 44)))
        t.at("The wilder the curve", FadeIn(T("wilder curve, larger gap", 2.6, -1.2, 44, RED)))

    def p_exact_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("For a straight line", "a line: all exact", GREEN), ("For a square", "a square: the average is exact", GREEN), ("For everything else", "the rest: a good approximation", SCOUT)], 0, 1.3, 1.3, 50)

    # ============================================================ 7 - filter
    def p_filter_1(self, t):
        self.show([], rt=.2)
        t.at("Predict, and correct", FadeIn(VGroup(*self.flow([["predict"], ["correct"]], .8, [CLOUD, GREEN], w=3.6, size=50))))
        t.at("You already know", FadeIn(T("almost nothing new", 0, -1.3, 50, SCOUT)))

    SG, SK = (3.4, -.3), 1.0

    def sea(self, scouts=False, asks=False):
        o, r = pic(self.SG), pic((-5.4, -1.9))
        g = VGroup(self.radar(r), self.ell(self.SG, self.SK, COV, CLOUD, np.sqrt(3), sw=6))
        d = self.team(self.SG, self.SK, np.sqrt(1.5), r=.15) if scouts else Dot(o, radius=.15, color=CLOUD)
        if asks:
            g.add(*[DashedLine(r + .4 * (x.get_center() - r) / np.linalg.norm(x.get_center() - r), x.get_center(), color=SCOUT, stroke_width=4) for x in d])
        g.add(d)
        g.audit_ok = True
        return g

    def p_filter_2(self, t):
        self.show([FadeIn(self.sea())], rt=.4)
        t.at("A new echo comes in", FadeIn(T("a new echo", -3.6, 1.9, 46, MEAS)))
        t.at("What do we expect", FadeIn(T("What do we expect?", -2.8, .8, 50, SEE_)))

    def p_filter_3(self, t):
        self.show([FadeIn(self.sea())], rt=.4)
        t.at("five scouts around", FadeIn(self.team(self.SG, self.SK, np.sqrt(1.5), r=.15)))
        t.at("what would the radar say", FadeIn(self.sea(True, True)), FadeIn(T("5 answers", -3.8, 1.9, 48, SCOUT)))
        t.at("is our expected echo", FadeIn(tex(r"\text{average} = \hat{\mathbf z}", size=84, color=GREEN).move_to([-3.4, .7, 0])))

    def p_filter_4(self, t):
        self.show([], rt=.2)
        t.at("the five answers differ", FadeIn(Line([-4.5, .8, 0], [4.5, .8, 0], color=GREY_B, stroke_width=5)), *[FadeIn(Dot([x, .8, 0], radius=.18, color=SCOUT)) for x in (-3.3, -1.5, .1, 1.6, 3.2)], FadeIn(T("five answers", 0, 1.9, 46)))
        t.at("P z z", FadeIn(tex(r"\mathbf P_{zz}", size=120, color=SCOUT).move_to([0, -.6, 0])), FadeIn(T("spread of the answers", 0, -1.9, 46)))

    def p_filter_5(self, t):
        self.show([], rt=.2)
        t.at("go together with the places", FadeIn(self.card(["places", "state"], (-4.0, .9, 0), 3.0, 46, CLOUD)), FadeIn(self.card(["answers", "measurement"], (4.0, .9, 0), 3.6, 46, SCOUT)))
        t.at("P x z", FadeIn(DoubleArrow([-2.4, .9, 0], [2.1, .9, 0], color=GREEN, stroke_width=11, buff=0)), FadeIn(tex(r"\mathbf P_{xz}", size=110, color=GREEN).move_to([-.1, 1.9, 0])))
        t.at("This is the bridge", FadeIn(T("the bridge", 0, -1.2, 58, GREEN)))

    def p_filter_6(self, t):
        self.show([], rt=.2)
        t.at("S is P z z", FadeIn(tex(r"\mathbf S = \mathbf P_{zz} + \mathbf R", size=116, color=SCOUT).move_to([0, 1.3, 0])))
        t.at("The gain is P x z", FadeIn(tex(r"\mathbf K = \mathbf P_{xz}\,\mathbf S^{-1}", size=116, color=GREEN).move_to([0, -.4, 0])))
        t.at("Exactly as you know it", FadeIn(T("as you know it", 0, -2.1, 48)))

    def p_filter_7(self, t):
        self.show([], rt=.2)
        t.at("The new guess is", FadeIn(tex(r"\hat{\mathbf x}^{+} = \hat{\mathbf x}^{-} + \mathbf K\,(\mathbf z - \hat{\mathbf z})", size=104).move_to([0, 1.4, 0])))
        t.at("the new covariance", FadeIn(tex(r"\mathbf P^{+} = \mathbf P^{-} - \mathbf K\,\mathbf S\,\mathbf K^T", size=104).move_to([0, -.2, 0])))
        t.at("Not a single derivative", FadeIn(T("not a single derivative", 0, -2.0, 50, GREEN)))

    def p_filter_8(self, t):
        self.show([], rt=.2)
        t.at("through the motion", FadeIn(VGroup(*self.flow([["scouts"], ["motion"], ["collect"], ["+ Q"]], 1.0, [SCOUT, CURVE, GREEN, WHITE], w=2.4, size=42))))
        t.at("is a straight line", FadeIn(T("a line: the Kalman filter is exact", 0, -1.4, 48, GREEN)))

    def p_filter_9(self, t):
        self.show([FadeIn(T("another test", 0, 2.35, 46, SEE_))], rt=.4)
        t.at("Give your new filter", FadeIn(tex(r"\mathbf z = \mathbf H\,\mathbf x", size=110, color=CURVE).move_to([0, 1.0, 0])))
        t.at("exactly the same numbers", FadeIn(T("UKF = Kalman filter, number by number", 0, -.7, 46, GREEN)))
        t.at("don't go on", FadeIn(T("not the same? Stop and search", 0, -2.0, 46, RED)))

    def p_filter_10(self, t):
        self.show([], rt=.2)
        t.at("the expected measurement", FadeIn(tex(r"\hat{\mathbf z}\qquad \mathbf P_{zz}\qquad \mathbf P_{xz}", size=116, color=SCOUT).move_to([0, 1.1, 0])), FadeIn(T("from the scouts", 0, -.2, 46, SCOUT)))
        t.at("it's the normal", FadeIn(T("then: the normal Kalman filter", 0, -1.8, 50, GREEN)))

    # ============================================================ 8 - lane
    LO_, LK = (-4.6, -2.3), .0125

    def lp(self, x, y=300):
        return pic(self.LO_) + self.LK * np.array([x, y, 0])

    def lane(self):
        g = VGroup(Rectangle(width=12.4, height=.7, stroke_width=0, fill_color="#1f5f8b", fill_opacity=1).move_to([.2, self.lp(0)[1], 0]), self.radar(self.LO_, 1.1), DashedLine(self.lp(0, 25), self.lp(0, 270), color=GREY_B, stroke_width=5), txt("300 m", 36, GREY_B).move_to(self.lp(0, 150) + .85 * LEFT))
        g.audit_ok = True
        return g

    def lscout(self, x, z=None, up=.65):
        g = VGroup(Dot(self.lp(x), radius=.15, color=SCOUT), txt(f"{x:g}", 38, SCOUT).move_to(self.lp(x) + up * UP))
        if z:
            g.add(Line(self.lp(0, 0), self.lp(x), color=SCOUT, stroke_width=5), txt(f"{z:g}", 36).move_to(self.lp(x) + np.array([.5, -.56, 0])))
        g.audit_ok = True
        return g

    def p_lane_1(self, t):
        self.show([FadeIn(self.lane()[0])], rt=.4)
        t.at("A ship drives", FadeIn(self.boat(self.lp(430), .9)))
        t.at("three hundred metres", FadeIn(self.lane()[1:]))
        t.at("the distance to the ship", FadeIn(DashedLine(self.lp(0, 0), self.lp(420), color=MEAS, stroke_width=7)))
        t.at("along the lane", FadeIn(DoubleArrow(self.lp(0) + .75 * UP, self.lp(430) + .75 * UP, color=SEE_, stroke_width=7, buff=0)), FadeIn(T("how far?", self.lp(215)[0], self.lp(0)[1] + 1.12, 38, SEE_)))

    def p_lane_2(self, t):
        self.show([FadeIn(self.lane())], rt=.4)
        t.at("Your guess is", FadeIn(T("400 m, sigma 111 m", 2.6, -1.6, 46)))
        t.at("One at four hundred", FadeIn(self.lscout(400)))
        t.at("two hundred and twenty", FadeIn(self.lscout(225)))
        t.at("five hundred and seventy", FadeIn(self.lscout(575)))

    def p_lane_3(self, t):
        self.show([FadeIn(self.lane())], rt=.4)
        t.at("with Pythagoras", FadeIn(tex(r"\sqrt{x^2 + 300^2}", size=80).move_to([3.6, -1.7, 0])))
        t.at("The first scout says", FadeIn(self.lscout(400, 500)))
        t.at("The near one says", FadeIn(self.lscout(225, 375)))
        t.at("the far one says", FadeIn(self.lscout(575, 649)))

    def three(self, marks=True):
        """The three answers on one axis."""
        x = lambda z: -5 + (z - 350) * .033                                       # noqa: E731
        g = VGroup(Line([-5.6, .2, 0], [5.6, .2, 0], color=GREY_B, stroke_width=5))
        for z in (375, 500, 649):
            g.add(VGroup(Dot([x(z), .2, 0], radius=.17, color=SCOUT), txt(f"{z}", 46, SCOUT).move_to([x(z), -.4, 0])))
        return g, x

    def p_lane_4(self, t):
        g, x = self.three()
        self.show([FadeIn(g)], rt=.4)
        t.at("one hundred and twenty five", FadeIn(DoubleArrow([x(375), .75, 0], [x(500), .75, 0], color=WHITE, stroke_width=7, buff=.05)), FadeIn(T("125", x(437), 1.3, 48)))
        t.at("one hundred and forty nine", FadeIn(DoubleArrow([x(500), .75, 0], [x(649), .75, 0], color=WHITE, stroke_width=7, buff=.05)), FadeIn(T("149", x(575), 1.3, 48)))
        t.at("What does this", FadeIn(T("Why not the same?", 0, -1.8, 52, SEE_)))

    def p_lane_5(self, t):
        g, x = self.three()
        self.show([FadeIn(g)], rt=.4)
        t.at("The curve bends", FadeIn(T("the curve bends", 0, 2.1, 52, CURVE)))
        t.at("five hundred and five metres", FadeIn(Line([x(505), -.1, 0], [x(505), .9, 0], color=GREEN, stroke_width=10)), FadeIn(T("505", x(505) + .4, 1.3, 50, GREEN)))
        t.at("would say five hundred", FadeIn(T("EKF: 500     scouts: 505", 0, -1.8, 50)))

    def p_lane_6(self, t):
        self.show([FadeIn(self.lane()), FadeIn(self.lscout(225, 375)), FadeIn(self.lscout(575, 649))], rt=.4)
        t.at("P x z is positive", FadeIn(tex(r"P_{xz} > 0", size=96, color=GREEN).move_to([3.6, -1.1, 0])))
        t.at("further down the lane", FadeIn(T("longer echo: further", 3.4, -2.2, 42, GREEN)))

    def p_lane_7(self, t):
        self.show([], rt=.2)
        t.at("the real echo", FadeIn(T("the real echo", 0, 2.35, 40, GREY_A)))
        t.at("Five hundred and sixty", FadeIn(T("echo: 560 ± 20 m", 0, 1.5, 50, MEAS)))
        t.at("fifty five more", FadeIn(T("surprise: 560 − 505 = 55", 0, .5, 50)))
        t.at("The gain is", FadeIn(T("gain: 1.2", 0, -.5, 50, SCOUT)))
        t.at("sixty seven metres", FadeIn(T("400 + 67 = 467 m", 0, -1.8, 60, GREEN)))

    def p_lane_8(self, t):
        k, o = .0085, (-3.4, -1.6)
        x = lambda v: o[0] + k * (v - 400) * 1.6                                   # noqa: E731
        self.show([FadeIn(Line([-6.4, -1.6, 0], [2.4, -1.6, 0], color=GREY_B, stroke_width=5)), FadeIn(self.bell((x(400), -1.6), k * 1.6 * 111, .9, GREY_B, span=1.95))], rt=.4)
        t.at("four hundred and seventy three", FadeIn(DashedLine([x(473), -1.6, 0], [x(473), 2.4, 0], color=TRUTH, stroke_width=6)), FadeIn(T("truth 473", x(473) + 1.5, 2.1, 42)))
        t.at("six metres off", FadeIn(T("467: 6 m off", 4.4, 1.0, 46, GREEN)))
        t.at("twenty six metres", FadeIn(self.bell((x(467), -1.6), k * 1.6 * SNEW, .9 * 111 / SNEW * .85, GREEN)), FadeIn(T("sigma 111 → 26 m", 4.2, -.1, 42, GREEN)))

    def p_lane_9(self, t):
        self.show([], rt=.2)
        t.at("It only asks questions", FadeIn(VGroup(*self.flow([["scouts"], ["your sensor"], ["answers"]], 1.0, [SCOUT, CURVE, GREEN], w=3.4, size=44))))
        t.at("a formula, a table", FadeIn(T("formula, table, computer program: all fine", 0, -1.3, 46)))

    def p_lane_10(self, t):
        self.show([], rt=.2)
        t.at("Place the scouts", FadeIn(VGroup(*self.flow([["place"], ["ask"], ["collect"], ["correct"]], 1.0, [SCOUT, CURVE, GREEN, WHITE], w=2.4, size=44))))
        t.at("never has to look inside", FadeIn(T("it never looks inside", 0, -1.4, 50, GREEN)))

    # ============================================================ 9 - limits
    def clock(self, o, R=1.9):
        o = pic(o)
        g = VGroup(Circle(R, color=GREY_B, stroke_width=4).move_to(o), arrow2(o, o + R * UP, GREY_B, sw=5), txt("0°", 38, GREY_B).move_to(o + (R + .35) * UP))
        g.audit_ok = True
        return g

    @staticmethod
    def beam(o, deg, R, c):
        a = np.radians(90 - deg)
        return arrow2(pic(o), pic(o) + R * np.array([np.cos(a), np.sin(a), 0]), c, sw=10)

    def p_limits_1(self, t):
        o = (-3.0, .1)
        self.show([FadeIn(self.clock(o))], rt=.4)
        t.at("plus one hundred and seventy", FadeIn(self.beam(o, 170, 1.9, SCOUT)), FadeIn(T("+170°", -1.7, -2.2, 46, SCOUT)))
        t.at("has minus one hundred", FadeIn(self.beam(o, -170, 1.9, SCOUT)), FadeIn(T("−170°", -4.4, -2.2, 46, SCOUT)))
        t.at("almost in the same direction", FadeIn(T("almost the same", 3.4, .3, 50)))

    def p_limits_2(self, t):
        self.show([], rt=.2)
        t.at("What's the average", FadeIn(tex(r"\frac{170 + (-170)}{2} =\ ?", size=120, color=SEE_).move_to([0, .3, 0])))

    def p_limits_3(self, t):
        o = (-3.0, .1)
        self.show([FadeIn(self.clock(o)), FadeIn(self.beam(o, 170, 1.9, SCOUT)), FadeIn(self.beam(o, -170, 1.9, SCOUT))], rt=.4)
        t.at("Straight ahead", FadeIn(self.beam(o, 0, 1.9, RED)), FadeIn(T("raw average: 0°", 3.2, 1.6, 48, RED)))
        t.at("one direction as a reference", FadeIn(T("reference 170°:", 3.2, .3, 46)), FadeIn(T("differences 0° and 20°", 3.2, -.5, 46)))
        t.at("wrap the result", FadeIn(self.beam(o, 180, 1.9, GREEN)), FadeIn(T("average: 180°", 3.2, -1.7, 50, GREEN)))
        assert (170 + (0 + 20) / 2) == 180

    def p_limits_4(self, t):
        o = np.array([-3.2, -1.6, 0])
        R = 3.0
        u = [np.array([np.cos(a), np.sin(a), 0]) for a in np.radians([65, 115])]
        self.show([FadeIn(Arc(radius=R, start_angle=np.radians(35), angle=np.radians(110), arc_center=o, color=GREY_B, stroke_width=5)), *[FadeIn(arrow2(o, o + R * v, SCOUT, sw=10)) for v in u]], rt=.4)
        t.at("isn't a quaternion any", FadeIn(DashedLine(o + R * u[0], o + R * u[1], color=GREY_B, stroke_width=5)), FadeIn(arrow2(o, o + R * (u[0] + u[1]) / 2, RED, sw=11)))
        t.at("zero point nine one", FadeIn(T("length 0.91", 2.8, 1.2, 58, RED)), FadeIn(T("not 1", 2.8, 0, 50, RED)))

    def p_limits_5(self, t):
        self.show([], rt=.2)
        a = VGroup(RoundedRectangle(width=4.2, height=1.6, corner_radius=.15, color=SEE_, stroke_width=6, fill_color="#3a3416", fill_opacity=1), tex(r"\hat{\mathbf q}", size=90, color=SEE_)).move_to([-3.3, 1.0, 0])
        b = VGroup(Rectangle(width=4.2, height=1.6, color=CURVE, stroke_width=6, fill_color="#2b2140", fill_opacity=1), VGroup(*[Dot([x, y, 0], radius=.12, color=SCOUT) for x, y in ((0, 0), (1, 0), (-1, 0), (.3, .45), (-.3, -.45))])).move_to([3.3, 1.0, 0])
        t.at("The address and the note", FadeIn(a), FadeIn(b), FadeIn(T("address", -3.3, -.3, 46, SEE_)), FadeIn(T("note: 3 numbers", 3.3, -.3, 46, CURVE)))
        t.at("John Crassidis", FadeIn(T("Crassidis and Markley", 0, 2.35, 40, GREY_A)))
        t.at("The scouts stand on", FadeIn(SurroundingRectangle(b, color=SCOUT, stroke_width=6, buff=.1)))
        t.at("U S Q U E", FadeIn(T("USQUE", 0, -1.7, 76, GREEN)))

    def p_limits_6(self, t):
        self.show([], rt=.2)
        t.at("one hundred and sixty", FadeIn(T("start: up to 160° wrong", 0, 2.2, 48, RED)))
        t.at("almost eight hours", FadeIn(Rectangle(width=8 * 1.15, height=.75, stroke_width=0, fill_color=RED, fill_opacity=.85).move_to([-6 + 4 * 1.15, .8, 0])), FadeIn(T("EKF: almost 8 hours", -1.4, .8, 42)))
        t.at("less than thirty minutes", FadeIn(Rectangle(width=.5 * 1.15, height=.75, stroke_width=0, fill_color=GREEN, fill_opacity=.95).move_to([-6 + .25 * 1.15, -.8, 0])), FadeIn(T("scouts: under 30 minutes", -1.6, -.8, 42, GREEN)))

    def p_limits_7(self, t):
        self.show([], rt=.2)
        x = np.linspace(-2.2, 2.2, 60)
        t.at("with a good start", FadeIn(T("good start: no difference", 0, 2.3, 48, GREEN)))
        t.at("If your bell is small", FadeIn(VMobject(color=CURVE, stroke_width=8).set_points_as_corners([[u * 1.6, -1.2 + .55 * u * u, 0] for u in x])), FadeIn(Line([.2, -1.2 + .55 * (.75 ** 2 - 1.5 * .625), 0], [2.6, -1.2 + .55 * (.75 ** 2 + 1.5 * .875), 0], color=RED, stroke_width=6)), FadeIn(d := VGroup(*[Dot([1.6 * u, -1.2 + .55 * u * u, 0], radius=.11, color=SCOUT) for u in (.6, .75, .9)])))
        t.at("see the same thing", FadeIn(Circle(.6, color=GREEN, stroke_width=6).move_to(d)))

    def p_limits_8(self, t):
        self.show([], rt=.2)
        t.at("one matrix square root", FadeIn(T("+ 1 matrix square root", 0, 1.9, 48, RED)))
        t.at("two n plus one calls", FadeIn(T("+ 2n + 1 calls of your sensor function", 0, .8, 48, RED)))
        t.at("never have to write", FadeIn(T("− no Jacobian, fewer mistakes", 0, -.9, 50, GREEN)))

    def p_limits_9(self, t):
        x = np.linspace(-3.4, 3.4, 120)
        s = np.sqrt(1.6 ** 2 + .25)
        y = .5 * (np.exp(-2 * (x - 1.6) ** 2) + np.exp(-2 * (x + 1.6) ** 2)) / .5
        g = np.exp(-x ** 2 / (2 * s * s)) / s
        o = np.array([-2.6, -1.4, 0])

        def c(v, col):
            return VMobject(color=col, stroke_width=8).set_points_as_corners([o + np.array([a, 2.4 * b, 0]) for a, b in zip(x, v)])
        self.show([FadeIn(Line(o + 3.6 * LEFT, o + 3.6 * RIGHT, color=GREY_B, stroke_width=5))], rt=.4)
        t.at("in the left harbour", FadeIn(c(y, CLOUD)), FadeIn(T("left", -4.2, -2.0, 40)), FadeIn(T("right", -1.0, -2.0, 40)))
        t.at("puts it in the middle", FadeIn(c(g, RED)), FadeIn(T("one bell: on land", 4.1, 1.4, 40, RED)))
        t.at("particle filters", FadeIn(T("particle filters:", 4.0, -.2, 38, GREEN)), FadeIn(T("thousands of points", 4.0, -.9, 38, GREEN)))

    def p_limits_10(self, t):
        r = VGroup(Polygon([-.25, 0, 0], [.25, 0, 0], [.25, 2.0, 0], [0, 2.6, 0], [-.25, 2.0, 0], color=WHITE, fill_color=GREY_C, fill_opacity=1, stroke_width=4), Polygon([-.25, 0, 0], [-.6, -.4, 0], [-.25, .6, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4), Polygon([.25, 0, 0], [.6, -.4, 0], [.25, .6, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4)).move_to([-5.0, 0, 0])
        o = np.array([-2.4, .9, 0])
        ch = VGroup(ArcPolygon(o + 1.1 * LEFT, o + 1.1 * RIGHT, arc_config=[{"angle": -PI * .9}, {"angle": 0}], color=SCOUT, fill_color=SCOUT, fill_opacity=.7, stroke_width=4), *[Line(o + x * RIGHT, o + 1.6 * DOWN, color=GREY_B, stroke_width=4) for x in (-1.05, -.4, .4, 1.05)], Dot(o + 1.65 * DOWN, radius=.16, color=WHITE))
        self.show([FadeIn(r)], rt=.4)
        t.at("tested a parachute", FadeIn(ch))
        t.at("the real data", FadeIn(T("real flight data", 3.2, 1.3, 48)))
        t.at("almost the same", FadeIn(T("same path", 3.2, .1, 48)))
        t.at("a smaller uncertainty", FadeIn(T("smaller uncertainty", 3.2, -1.1, 48, GREEN)))

    def p_limits_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("when the curve is strong", "strong curve or bad start: scouts help", GREEN), ("With a small bell", "small bell: both the same", WHITE), ("only one bell", "still only one bell", RED)], 0, 1.3, 1.3, 48)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.slide())], rt=.4)
        k = [self.kid((-5.6 + dx, 2.3), SCOUT, 1.2) for dx in (-.6, 0, .6)]
        t.at("You send a few scouts", *[FadeIn(x) for x in k])
        t.at("where they come out", *[x.animate.move_to([2.7 + .55 * j, -2.1, 0]) for j, x in enumerate(k)], rt=1.6)

    def p_recap_2(self, t):
        self.show([], rt=.2)
        t.at("Each scout has a weight", FadeIn(VGroup(*self.flow([["scouts", "+ weights"], ["curve"], ["average", "+ spread"], ["Kalman", "filter"]], .6, [SCOUT, CURVE, GREEN, WHITE], w=2.4, size=38))))
        t.at("tell you what to expect", FadeIn(T("what do we expect?", 0, -1.6, 48, GREEN)))

    def p_recap_3(self, t):
        self.show([], rt=.2)
        for cue, s, y, c in (("One places", "sigma_points", 2.0, SCOUT), ("One sends them", "unscented_transform", .9, CURVE), ("one is the update", "ukf_update", -.2, GREEN)):
            t.at(cue, FadeIn(self.mono(s, 0, y, 48, c)))
        t.at("against each other", FadeIn(T("then: old filter against new filter", 0, -1.8, 46)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("module 6: done", 0, 2.4, 46, GREEN))], rt=.4)
        for k, (cue, s) in enumerate((("for curved worlds", "a filter for curves"), ("Models of real sensors", "real sensors"), ("from two arrows", "attitude from two arrows"), ("The attitude filter that", "the attitude filter"), ("without a single", "no derivatives"))):
            t.at(cue, FadeIn(T(f"{k + 1} · {s}", 0, 1.4 - .85 * k, 46)), rt=.6)

    def p_recap_5(self, t):
        self.show([FadeIn(sat((-3.4, .3, 0), 2.6))], rt=.4)
        t.at("where we are, and", FadeIn(T("we know where we are", 2.6, 1.0, 46, GREEN)))
        t.at("We've only watched", FadeIn(T("we've only watched", 2.6, -.4, 46, SEE_)))

    def p_recap_6(self, t):
        o = np.array([-3.4, .2, 0])
        w = VGroup(Circle(1.6, color=WHITE, stroke_width=18).move_to(o), Circle(.35, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=6).move_to(o), *[Line(o + .35 * d, o + 1.55 * d, color=WHITE, stroke_width=14) for d in (np.array([np.cos(a), np.sin(a), 0]) for a in (PI, 0, -PI / 2))])
        self.show([], rt=.2)
        t.at("We take the wheel", FadeIn(w))
        t.at("just hard enough", Rotate(w, -.7, about_point=o), rt=1.0)
        t.at("That's control", FadeIn(T("module 7: control", 2.8, .3, 54, GREEN)))
