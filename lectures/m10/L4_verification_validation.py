"""m10.L4 - Verification and validation: the pictures.

The words are in L4_verification_validation.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here and asserted.

Our example is only the vertical motion of a drone whose mass and thrust differ from the data sheet. It isn't the simulator of
the lesson, and the two ends of a range are searched step by step from their definition.

Examiner rule: not shown are the number of flights as a formula (D7), the middle of the Wilson range (D8), the quantiles that
give the ends directly, the bound after n good flights, the spread of an even distribution, the share outside of some sigmas,
what 100 good flights are worth, what a simulation can never verify in this module, what to say to a colleague who only throws
again (the check-yourself questions), and which parameters matter in the learner's own simulator.
Sources: L4_verification_validation.sources.md.
"""

from manim import *
import numpy as np
from scipy import stats

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_drone import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_landing import *
from gnclab.lecture_orbits import *

D = PI / 180
PUSH, PULL, BEST, BAD, RATE, PLACE = MEAS, "#ff6b6b", GREEN, "#ff6b6b", "#c792ea", "#7fc4ff"

# ---- drones that differ: the pilot holds the height with the gains of L2, the true acceleration of the thrust is "a" times his
H, T_END, LIMIT = .004, 10.0, 30.0


def sink(heavy, strong, keep=False):
    """How deep each drone sinks in 10 s (cm). heavy, strong: shares by which mass and thrust differ from the data sheet."""
    a = (1 + np.atleast_1d(strong)) / (1 + np.atleast_1d(heavy))
    z, v, add, low, path = np.zeros_like(a), np.zeros_like(a), np.zeros_like(a), np.zeros_like(a), []
    for k in range(round(T_END / H)):
        if keep and k % 25 == 0:
            path.append(100 * z)
        acc = 9.81 - a * (9.81 + 4.0 * z + 3.6 * v + add)
        add = add + .3 * z * H
        v = v + acc * H
        z = z + v * H
        low = np.maximum(low, z)
    return (100 * low, np.array(path)) if keep else 100 * low


def throw(seed, n, most=.1):
    u = np.random.default_rng(seed).uniform(-most, most, (n, 2))
    return u[:, 0], u[:, 1]


assert f"{sink(.1, 0)[0]:.0f}" == "23" and f"{sink(0, -.1)[0]:.0f}" == "26" and sink(.1, -.1)[0] > 50
FORTY = [sink(*throw(s, 40), keep=True) for s in (1, 2, 3)]
GOOD = [int((f[0] <= LIMIT).sum()) for f in FORTY]
assert GOOD == [40, 38, 36]
HEAVY, STRONG = throw(1, 400)
LOW = sink(HEAVY, STRONG)
FAIL = LOW > LIMIT
assert FAIL.sum() == 26 and HEAVY[FAIL].min() > 0 and STRONG[FAIL].max() < 0 and 50 < LOW.max() < 52
LOW5 = sink(*throw(1, 400, .05))
assert LOW5.max() < LIMIT and sink(.05, -.05)[0] < LIMIT
_a = np.linspace(.8, 1, 2001)
A_LIM = _a[np.argmax(sink(0, _a - 1) <= LIMIT)]         # the weakest thrust per weight that still passes
_g = (np.arange(4000) + .5) / 4000 * .2 - .1
TRUE = float(np.mean([((1 + _g) / (1 + m) >= A_LIM).mean() for m in _g]))
assert f"{100 * TRUE:.0f}" == "92" and f"{1 / (1 - TRUE):.0f}" == "13"
ALL40, ALL20 = TRUE ** 40, TRUE ** 20
assert f"{100 * ALL40:.0f}" == "4" and 20 <= 100 * ALL20 < 21.5


# ---- the two ends of a range, from their definition
def search(f):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) else (mid, hi)
    return lo


def ends(k, n):
    lo = 0.0 if k == 0 else search(lambda p: stats.binom.sf(k - 1, n, p) >= .025)
    hi = 1.0 if k == n else search(lambda p: stats.binom.cdf(k, n, p) <= .025)
    return lo, hi


R36, R374 = ends(36, 40), ends(int((~FAIL).sum()), 400)
assert (~FAIL).sum() == 374 and [f"{100 * x:.0f}" for x in (*R36, *R374)] == ["76", "97", "91", "96"]
assert 3.5 < (R36[1] - R36[0]) / (R374[1] - R374[0]) < 4.5
assert stats.binom.sf(35, 40, .6) < 1e-4 and stats.binom.sf(35, 40, .7) < .003
KS = [int((sink(*throw(s, 40)) <= LIMIT).sum()) for s in range(1, 51)]
RS = [ends(k, 40) for k in KS]
assert all(a <= TRUE <= b for a, b in RS)
_n = np.arange(1, 3000)
N0, N1 = int(_n[.99 ** _n <= .1][0]), int(_n[stats.binom.cdf(1, _n, .01) <= .1][0])
assert (N0, N1) == (230, 388)
assert int(_n[(1 - .0027) ** _n <= .1][0]) == 852 and int(_n[stats.binom.cdf(1, _n, .0027) <= .1][0]) == 1440


class Lecture(DronePictures, LandingPictures, ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "links.1": "many requirements, many tests",
        "spread.7": "what should you improve?",
        "recap.7": "how sure are you?",
    }

    # ============================================================ shared pictures
    def man_(self, at, k=1.0, c=GREY_B):
        return ok(VGroup(Circle(.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, .55, 0]), RoundedRectangle(width=.5, height=.8, corner_radius=.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, -.1, 0])).scale(k).shift(pic(at)))

    def tick_(self, at, k=1.0, c=BEST):
        return ok(VMobject(color=c, stroke_width=14 * k).set_points_as_corners([[at[0] - .3 * k, at[1], 0], [at[0] - .05 * k, at[1] - .28 * k, 0], [at[0] + .4 * k, at[1] + .35 * k, 0]]))

    def die(self, at, n, k=1.0, c=WHITE):
        """One face of a die."""
        g = VGroup(RoundedRectangle(width=1.3, height=1.3, corner_radius=.22, color=c, stroke_width=6, fill_color="#10141b", fill_opacity=1))
        for i, (x, y) in enumerate([(0, 0), (-1, 1), (1, -1), (1, 1), (-1, -1), (-1, 0), (1, 0)]):
            if {1: i == 0, 2: i in (1, 2), 3: i < 3, 4: 1 <= i <= 4, 5: i <= 4, 6: i > 0}[n]:
                g.add(Dot([.36 * x, .36 * y, 0], radius=.11, color=c))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def list_(self, at, lines, done=0, w=4.4, size=38, color=EST):
        """A list with ticks."""
        g = VGroup(RoundedRectangle(width=w, height=.95 * len(lines) + .5, corner_radius=.12, color=color, stroke_width=5, fill_color="#10141b", fill_opacity=1).move_to(pic(at)))
        for i, s in enumerate(lines):
            y = at[1] + .475 * (len(lines) - 1) - .95 * i
            g.add(T(s, 0, y, size).move_to([at[0] - w / 2 + 1.1, y, 0], aligned_edge=LEFT))
            if i < done:
                g.add(self.tick_((at[0] - w / 2 + .55, y), .65))
        return ok(g)

    # ============================================================ opening
    def pad(self):
        return ok(VGroup(Line([-6.4, -2.7, 0], [6.4, -2.7, 0], color="#5b8c5a", stroke_width=9)))

    def p_open_1(self, t):
        r = self.rocket((-3.4, -1.3), 0, .8, fire=False)
        self.show([FadeIn(self.pad()), FadeIn(r), FadeIn(T("4 June 1996", 2.8, 1.9, 50, GREY_A))], rt=.2)
        t.at("Ariane five", FadeIn(T("Ariane 5, flight 1", 2.8, .6, 54, EST)))
        t.at("it lifts off", self.go(r, lambda s: self.rocket((-3.4, -1.3 + 1.4 * s * s), 0, .8)), rt=2.2)

    def p_open_2(self, t):
        r = self.rocket((-3.4, .1), 0, .8)
        self.show([FadeIn(r)], rt=.1)
        t.at("thirty seven seconds", FadeIn(T("37 s", 2.8, 2.0, 72, EST)))
        t.at("turns to the side", self.go(r, lambda s: self.rocket((-3.4 + .6 * s, .1 + .4 * s), 75 * s, .8)), rt=1.2)
        t.at("tears it apart", FadeOut(r), *[FadeIn(Dot([-2.8 + 1.3 * np.cos(q) * u, .6 + 1.1 * np.sin(q) * u, 0], radius=.12, color=PUSH)) for q, u in zip(np.linspace(0, 6, 14), [.5, 1, .8, 1.2, .4, 1.1, .9, .6, 1.2, .7, 1, .5, .9, 1.1])], rt=.8)
        t.at("where it's pointing", FadeIn(self.block("which way?", (2.8, -.6), BAD, 4.4, 1.6, 50)))

    def p_open_3(self, t):
        a, b = self.block("box 1", (2.8, .9), GREY_B, 3.2, 1.5, 46), self.block("box 2", (2.8, -1.2), GREY_B, 3.2, 1.5, 46)
        self.show([FadeIn(a)], rt=.1)
        t.at("a large number", FadeIn(self.mono("a large number", -3.6, 1.6, 48, PUSH)))
        t.at("into a small space", FadeIn(ok(Rectangle(width=2.4, height=1.0, color=WHITE, stroke_width=7).move_to([-3.6, .2, 0]))), FadeIn(T("32 767", -3.6, .2, 46)), FadeIn(T("the largest that fits", -3.6, -.8, 40, GREY_A)))
        t.at("switched itself off", FadeIn(self.x_((5.2, .9), BAD, .4, 14)))
        t.at("a second box", FadeIn(b))
        t.at("It had failed", FadeIn(self.x_((5.2, -1.2), BAD, .4, 14)))

    def p_open_4(self, t):
        self.show([FadeIn(self.block("the same box", (0, 1.2), BEST, 4.8, 1.6, 50))], rt=.2)
        t.at("from Ariane four", FadeIn(T("Ariane 4: it worked", 0, -.3, 50, BEST)))
        t.at("how can a tested", FadeIn(T("tested, and it fails?", 0, -1.8, 58, EST)))

    def p_open_5(self, t):
        g, P = self.graph((0, 4), (0, 3), (), "to the side", (-6.0, -2.2), 5.6, 4.2, "height")
        x = np.linspace(0, 1, 40)
        self.show([FadeIn(g), FadeIn(self.curve(P, 1.0 * x ** 2.2, 2.8 * x, BEST, 7)), FadeIn(T("Ariane 4", -3.2, 2.0, 38, BEST))], rt=.3)
        t.at("another path", Create(self.curve(P, 3.6 * x ** 1.8, 2.8 * x, BAD, 7)), FadeIn(T("Ariane 5", -1.4, .6, 38, BAD)))
        t.at("The list of what", FadeIn(self.list_((3.4, .3), ["when", "how exact", "how long"], 0, 4.6, 42)))
        t.at("each test on the list", *[FadeIn(self.tick_((1.65, .3 + .95 - .95 * i), .65)) for i in range(3)])
        t.at("The list was wrong", FadeIn(T("the new path?", 3.6, -2.0, 50, BAD)))

    def p_open_6(self, t):
        self.show([FadeIn(self.drone((0, 1.6), 0, .9))], rt=.2)
        t.at("a hundred good flights", FadeIn(T("100 good flights", 0, .3, 52, BEST)))
        t.at("Were a hundred", FadeIn(T("enough?", -3.0, -1.4, 60, EST)))
        t.at("in the right world", FadeIn(T("the right world?", 2.8, -1.4, 60, PLACE)))

    def p_open_7(self, t):
        self.goals(t, ["verification and validation", "a sentence that can be tested", "dice for a hundred drones", "how sure, in a number"],
                   ["the difference between", "write a sentence", "throw dice", "how sure you are"], "After this lecture", 44, .55)

    # ============================================================ 1 - two questions
    def p_two_1(self, t):
        self.show([FadeIn(self.list_((-3.6, .2), ["flour", "eggs", "sugar"], 0, 4.0, 44)), FadeIn(T("a recipe", -3.6, 2.3, 44, EST))], rt=.2)
        cake = ok(VGroup(Rectangle(width=3.0, height=1.2, stroke_width=0, fill_color="#b77b45", fill_opacity=1).move_to([3.4, -.4, 0]), Rectangle(width=3.0, height=.35, stroke_width=0, fill_color="#f3e3d0", fill_opacity=1).move_to([3.4, .35, 0]), Line([1.6, -1.05, 0], [5.2, -1.05, 0], color=GREY_B, stroke_width=9)))
        t.at("Did I do everything", FadeIn(cake), *[FadeIn(self.tick_((-5.05, .2 + .95 - .95 * i), .65)) for i in range(3)])
        t.at("does it taste good", FadeIn(T("does it taste?", 3.4, 1.4, 48, EST)))
        t.at("no to the second", FadeIn(T("no!", 3.4, -1.9, 56, BAD)))

    def p_two_2(self, t):
        self.show([], rt=.1)
        t.at("two words", FadeIn(T("verification", -3.4, 1.9, 60, BEST)))
        t.at("Was the product", FadeIn(T("done right?", -3.4, .9, 50)))
        t.at("a list of requirements", FadeIn(self.list_((3.2, .2), ["it shall ...", "it shall ...", "it shall ..."], 0, 4.4, 42)))
        t.at("that it's met", *[FadeIn(self.tick_((1.55, .2 + .95 - .95 * i), .65)) for i in range(3)])

    def two_words(self, y=1.9):
        return FadeIn(T("verification", -3.4, y, 60, BEST)), FadeIn(T("done right?", -3.4, y - 1.0, 50))

    def p_two_3(self, t):
        self.show([*self.two_words()], rt=.1)
        t.at("second word", FadeIn(T("validation", 3.4, 1.9, 60, PLACE)))
        t.at("the right product", FadeIn(T("the right one?", 3.4, .9, 50)))
        t.at("into the world", FadeIn(self.drone((3.4, -.8), 0, .8)), FadeIn(self.ground(-2.2, 1.2, 5.6)))
        t.at("on trial", FadeIn(T("the list on trial", -3.4, -1.0, 50, PLACE)))

    def p_two_4(self, t):
        self.show([*self.two_words(), FadeIn(T("validation", 3.4, 1.9, 60, PLACE)), FadeIn(T("the right one?", 3.4, .9, 50))], rt=.1)
        t.at("Which of the two", FadeIn(T("which one was missing?", 0, -1.3, 58, EST)))

    def p_two_5(self, t):
        self.show([*self.two_words(), FadeIn(T("validation", 3.4, 1.9, 60, PLACE)), FadeIn(T("the right one?", 3.4, .9, 50)), FadeIn(self.tick_((-6.1, 1.85), .9))], rt=.1)
        t.at("Validation", FadeIn(self.x_((6.1, 1.9), BAD, .3, 14)))
        a, b = self.chain(["the box", "a simulated flight"], -.8, -3.1, 3.1, 5.0, 1.3, 40, [BAD, PLACE])
        t.at("test it together", *[FadeIn(m) for m in a + b])
        t.at("That was dropped", FadeIn(T("dropped", 0, -2.3, 54, BAD)))

    def p_two_6(self, t):
        self.show([FadeIn(self.block("our equations", (-4.4, .8), WHITE, 3.8, 1.3, 40)), FadeIn(self.block("the program", (0, .8), EST, 3.4, 1.3, 40)), FadeIn(self.block("the real drone", (4.4, .8), PLACE, 3.8, 1.3, 40))], rt=.2)
        t.at("solve our equations", FadeIn(ok(DoubleArrow([-4.4, -.1, 0], [-.2, -.1, 0], buff=0, color=BEST, stroke_width=8))), FadeIn(T("verification", -2.3, -.8, 46, BEST)))
        t.at("describe the real drone", FadeIn(ok(DoubleArrow([.2, -.1, 0], [4.4, -.1, 0], buff=0, color=PLACE, stroke_width=8))), FadeIn(T("validation", 2.3, -.8, 46, PLACE)))

    def p_two_7(self, t):
        self.show([FadeIn(self.dots_([(-4.65 + .19 * i, -.75 + .19 * j) for i in range(50) for j in range(12)], BEST, .06)), FadeIn(T("1000 good flights", 0, 2.1, 50, BEST))], rt=.3)
        t.at("Have you validated", FadeIn(T("validated?", 0, -1.8, 64, EST)))

    def dots_(self, pts, c, r=.07, op=1.0):
        m = VMobject(stroke_width=0, fill_color=c, fill_opacity=op)
        for x, y in pts:
            o = np.array([x, y, 0])
            m.start_new_path(o + r * RIGHT)
            for d in (UP, LEFT, DOWN, RIGHT):
                m.add_line_to(o + r * d)
        return ok(m)

    def p_two_8(self, t):
        b = ok(RoundedRectangle(width=5.6, height=3.8, corner_radius=.2, color=EST, stroke_width=6).move_to([-3.3, -.1, 0]))
        self.show([FadeIn(b), FadeIn(T("your model", -3.3, 2.25, 42, EST)), FadeIn(self.drone((-3.3, .4), 0, .9)), FadeIn(T("no", 0.4, 2.2, 60, BAD))], rt=.2)
        t.at("forgotten the wind", FadeIn(T("wind: 0", -3.3, -1.0, 46, BAD)))
        t.at("real flights", FadeIn(self.drone((3.7, .4), 14, .9)), *[FadeIn(self.vec((1.2, y), 0, 1.0, PLACE)) for y in (.9, .2)], FadeIn(self.ground(-1.8, 1.2, 6.2)))
        t.at("one mistake", FadeIn(T("1 mistake, 1000 times", 0, -2.65, 48, BAD)))

    def p_two_9(self, t):
        self.show([], rt=.1)
        t.at("Verification asks", FadeIn(T("verification: is the list met?", 0, 1.2, 52, BEST)))
        t.at("Validation asks", FadeIn(T("validation: does it work out there?", 0, -.1, 52, PLACE)))
        t.at("never mix them", FadeIn(T("two different things", 0, -1.6, 50, EST)))

    # ============================================================ 2 - a sentence
    def p_words_1(self, t):
        self.show([], rt=.1)
        t.at("shall hover precisely", FadeIn(self.card(["The drone shall", "hover precisely."], (0, .9, 0), 6.4, 54, EST)))
        t.at("everybody in the room", *[FadeIn(self.man_((x, -1.8), 1.5, GREY_A)) for x in (-3, -1, 1, 3)])

    def p_words_2(self, t):
        d = self.drone((0, 1.0), 0, 1.1)
        self.show([FadeIn(d), FadeIn(self.man_((-4.6, -1.6), 1.6, BEST)), FadeIn(self.ground(-2.6))], rt=.2)
        t.at("it moves a little", self.go(d, lambda s: self.drone((.25 * np.sin(4 * PI * s), 1.0 + .12 * np.sin(6 * PI * s)), 3 * np.sin(4 * PI * s), 1.1)), rt=2.0)
        t.at("Did it pass", FadeIn(T("passed?", 3.6, -1.2, 60, EST)))

    def p_words_3(self, t):
        self.show([FadeIn(self.mono("precisely", 0, 1.9, 60, EST))], rt=.2)
        t.at("a list of words", FadeIn(T("can't be tested:", -3.4, .7, 44, GREY_A)))
        t.at("Easy, fast", FadeIn(T("easy   fast   safe   robust", 0, -.3, 50)))
        t.at("Quickly, easily", FadeIn(T("quickly   easily   clearly", 0, -1.4, 50)))
        t.at("Precisely is one", FadeIn(self.x_((3.3, 1.9), BAD, .4, 14)))

    def p_words_4(self, t):
        self.show([], rt=.1)
        self.rows(t, [("In hover", "in hover, at 1 m,", PLACE), ("with the normal noise", "with the normal noise of the sensors,", PLACE), ("within ten centimetres", "within 10 cm on each axis,", BEST), ("from the third second", "from second 3 on", RATE)], 0, 1.9, .95, 50)
        t.at("say yes or no", FadeIn(T("yes or no", 0, -2.2, 60, EST)))

    def p_words_5(self, t):
        g, P = self.graph((0, 8), (-40, 40), (-10, 10), "time", (-5.8, -2.3), 7.0, 4.4, "error (cm)")
        x = np.linspace(0, 8, 260)
        y = 35 * np.exp(-.9 * x) * np.cos(2.2 * x) + 1.2 * np.sin(7.3 * x)
        assert abs(y[x >= 3]).max() < 10 < abs(y).max()
        self.show([FadeIn(g), FadeIn(self.zone(P, 3, 8, -10, 10)), FadeIn(self.curve(P, x, y, PUSH, 6))], rt=.3)
        t.at("Why not five", FadeIn(T("why not 5?", 4.4, 1.6, 46, EST)))
        t.at("Why not fifty", FadeIn(T("why not 50?", 4.4, .6, 46, EST)))
        t.at("write down the reason", FadeIn(T("write down why", 4.3, -.8, 42, BEST)))

    def ways(self, k):
        names = [("inspect", "look", PUSH), ("demonstrate", "show it", RATE), ("test", "measure", BEST), ("analyse", "calculate", PLACE)]
        return [FadeIn(VGroup(self.block(a, (-4.95 + 3.3 * i, 1.3), c, 3.2, 1.2, 36), T(b, -4.95 + 3.3 * i, .2, 42, GREY_A))) for i, (a, b, c) in enumerate(names) if i in k]

    def flag(self, at=(-4.95, -1.5)):
        x, y = at
        return ok(VGroup(Line([x - .9, y + .7, 0], [x - .9, y - .9, 0], color=GREY_B, stroke_width=9), Polygon([x - .9, y + .7, 0], [x + 1.0, y + .35, 0], [x - .9, y - .05, 0], stroke_width=0, fill_color=BAD, fill_opacity=1)))

    def p_words_6(self, t):
        self.show([], rt=.1)
        t.at("four ways", FadeIn(T("4 ways", 4.0, -1.4, 60, EST)))
        t.at("You can inspect", *self.ways([0]))
        t.at("a red flag", FadeIn(self.flag()))

    def p_words_7(self, t):
        self.show([*self.ways([0]), FadeIn(self.flag())], rt=.1)
        t.at("You can demonstrate", *self.ways([1]))
        t.at("reaches for them", FadeIn(self.man_((-2.2, -1.5), 1.6, RATE)), FadeIn(ok(Line([-1.8, -1.4, 0], [-.9, -.9, 0], color=RATE, stroke_width=12))))
        t.at("You can test it", *self.ways([2]))
        t.at("with instruments", FadeIn(ok(VMobject(color=BEST, stroke_width=7).set_points_as_corners([[.7 + .1 * i, -1.5 + .5 * np.sin(.9 * i) * np.cos(.31 * i), 0] for i in range(20)]))))
        t.at("you can analyse", *self.ways([3]))
        t.at("you calculate it", FadeIn(tex(r"\int f\,dt", size=76, color=PLACE).move_to([4.95, -1.4, 0])))

    def p_words_8(self, t):
        self.show([FadeIn(self.block("simulator", (0, 1.3), EST, 4.0, 1.4, 50)), FadeIn(T("1000 runs", 0, 0, 48, GREY_A))], rt=.2)
        t.at("Is that a test", FadeIn(T("a test", -3.0, -1.6, 60, BEST)))
        t.at("is it an analysis", FadeIn(T("or an analysis?", 2.6, -1.6, 60, PLACE)))

    def p_words_9(self, t):
        self.show([FadeIn(T("an analysis", 0, 2.0, 60, PLACE))], rt=.2)
        t.at("a thousand cases", FadeIn(self.dots_([(-6 + .19 * i, -.9 + .19 * j) for i in range(31) for j in range(11)], PLACE, .06)), FadeIn(T("all cases: computed", -3.2, -2.0, 42, PLACE)))
        t.at("really flown", FadeIn(self.dots_([(2.4, -.4), (3.6, .5), (4.9, .1)], BEST, .22)), FadeIn(T("a few: flown", 3.7, -2.0, 42, BEST)))

    def p_words_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("has a number", "a number", PLACE), ("a limit", "a limit", BEST), ("a condition", "a condition", RATE), ("the way in which", "a way to check it", PUSH)], 0, 1.8, 1.1, 56)

    # ============================================================ 3 - gaps and orphans
    LINKS = ((0, 0), (0, 1), (1, 1), (3, 2))

    def table(self, marks=True, k=1.0):
        g = VGroup()
        x0, y0, dx, dy = -2.2, 1.0, 1.5, .95
        for j in range(4):
            g.add(T(f"T{j + 1}", x0 + dx * j, y0 + .85, 42, PLACE))
        for i in range(4):
            g.add(T(f"R{i + 1}", x0 - 1.4, y0 - dy * i, 42, EST))
            for j in range(4):
                g.add(Rectangle(width=dx, height=dy, color=GREY_D, stroke_width=4).move_to([x0 + dx * j, y0 - dy * i, 0]))
        if marks:
            g.add(*[Dot([x0 + dx * j, y0 - dy * i, 0], radius=.2, color=BEST) for i, j in self.LINKS])
        return ok(g)

    def p_links_1(self, t):
        self.show([], rt=.1)
        t.at("you need a table", FadeIn(self.table(False)))
        t.at("In each row", FadeIn(T("requirements", -5.0, 2.2, 36, EST)))
        t.at("In each column", FadeIn(T("tests", 4.4, 1.85, 42, PLACE)))
        t.at("make a mark", *[FadeIn(Dot([-2.2 + 1.5 * j, 1.0 - .95 * i, 0], radius=.2, color=BEST)) for i, j in self.LINKS])

    def p_links_2(self, t):
        self.show([FadeIn(self.table())], rt=.1)
        t.at("Two things are wrong", FadeIn(T("2 mistakes", 5.0, .2, 46, EST)))

    def p_links_3(self, t):
        self.show([FadeIn(self.table())], rt=.1)
        t.at("the third row", FadeIn(ok(Rectangle(width=6.3, height=1.0, color=BAD, stroke_width=9).move_to([.05, -.9, 0]))))
        t.at("It's called a gap", FadeIn(T("a gap", 4.8, -.9, 54, BAD)))

    def p_links_4(self, t):
        self.show([FadeIn(self.table()), FadeIn(ok(Rectangle(width=6.3, height=1.0, color=BAD, stroke_width=5).move_to([.05, -.9, 0])))], rt=.1)
        t.at("the last column", FadeIn(ok(Rectangle(width=1.55, height=4.0, color=RATE, stroke_width=9).move_to([2.3, -.42, 0]))))
        t.at("called an orphan", FadeIn(T("an orphan", 4.9, 1.0, 50, RATE)))
        t.at("you don't need it", FadeIn(T("not needed?", 5.0, -.2, 38, GREY_A)))
        t.at("forgotten to write", FadeIn(T("forgotten?", 4.9, -1.6, 42, EST)))

    def p_links_5(self, t):
        self.show([FadeIn(self.block("requirement", (-4.0, .4), EST, 4.2, 1.6, 46)), FadeIn(self.block("test", (4.0, .4), PLACE, 3.6, 1.6, 46))], rt=.2)
        t.at("traceability", FadeIn(T("traceability", 0, 2.1, 56, BEST)))
        t.at("from the requirement to", FadeIn(arrow2([-1.8, .7, 0], [2.0, .7, 0], WHITE, sw=9, tip=.3)))
        t.at("and back", FadeIn(arrow2([2.0, .1, 0], [-1.8, .1, 0], WHITE, sw=9, tip=.3)))
        t.at("changes a requirement", FadeIn(T("changed", -4.0, -1.0, 46, BAD)))
        t.at("which tests", FadeIn(T("test again", 4.0, -1.0, 46, BAD)))

    def p_links_6(self, t):
        self.show([FadeIn(T("Ladee", -4.4, 2.0, 48, GREY_A))], rt=.2)
        t.at("names of the files", FadeIn(self.mono("wheel_lib", -3.4, .9, 48, EST)), FadeIn(self.mono("wheel_hrn", -3.4, 0, 48, EST)), FadeIn(self.mono("wheel_test", -3.4, -.9, 48, EST)))
        t.at("a program could collect", FadeIn(arrow2([-1.0, 0, 0], [.8, 0, 0], WHITE, sw=9, tip=.3)), FadeIn(self.list_((3.6, 0), ["requirement", "test", "exists?"], 0, 4.8, 42, BEST)))
        t.at("You'll write such", FadeIn(T("yours: trace_matrix", 0, -2.3, 46, PLACE)))

    def p_links_7(self, t):
        self.show([FadeIn(self.rocket((-4.6, 0), 40, .8)), FadeIn(self.list_((.2, .5), ["no gap", "no orphan"], 2, 4.4, 44))], rt=.2)
        t.at("the list can still", FadeIn(T("the list: wrong", .2, -1.4, 50, BAD)))
        t.at("only answers the first", FadeIn(T("only", 4.9, 1.0, 44, GREY_A)), FadeIn(T("verification", 4.9, .2, 44, BEST)))

    def p_links_8(self, t):
        self.show([], rt=.1)
        t.at("Every requirement needs", FadeIn(T("each requirement has a test", 0, .8, 56, EST)))
        t.at("every test needs", FadeIn(T("each test has a requirement", 0, -.7, 56, PLACE)))

    # ============================================================ 4 - dice
    def p_dice_1(self, t):
        self.show([FadeIn(self.drone((-3.2, .4), 0, 1.3))], rt=.2)
        t.at("eight hundred grams", FadeIn(T("800 g", 3.4, 1.4, 60, EST)))
        t.at("as strong as in", FadeIn(T("motors: 100 %", 3.4, .2, 50, EST)))
        t.at("doesn't exist", FadeIn(T("doesn't exist", 3.4, -1.4, 54, BAD)))

    def p_dice_2(self, t):
        self.show([FadeIn(self.drone((x, 1.2), 0, k)) for x, k in ((-4.4, .75), (0, .9), (4.4, .82))], rt=.1)
        t.at("glue", FadeIn(T("glue", -4.4, -.2, 48, PUSH)))
        t.at("battery", FadeIn(T("battery", 0, -.2, 48, RATE)))
        t.at("nothing is ever", FadeIn(T("nothing is fixed", 4.2, -.2, 44, PLACE)))
        t.at("one perfect flight", FadeIn(T("1 perfect flight says little", 0, -1.9, 50, BAD)))

    def p_dice_3(self, t):
        self.show([FadeIn(self.drone((-2.4, .8), 0, 1.0)), FadeIn(T("?", 2.6, .8, 150, EST))], rt=.2)
        t.at("cannot build a hundred", FadeIn(T("100 drones?", -2.4, -1.0, 50, BAD)))
        t.at("how the real one", FadeIn(T("the real one?", 2.6, -1.0, 50, PLACE)))

    def p_dice_4(self, t):
        self.show([], rt=.1)
        a, b = self.chain(["throw", "fly", "write down"], .9, -3.6, 4.0, 3.1, 1.3, 40, [EST, PLACE, BEST])
        t.at("throw dice", FadeIn(self.die((-6.0, .9), 5, .8, EST)), FadeIn(a[0]))
        t.at("it flies this drone", FadeIn(b[0]), FadeIn(a[1]))
        t.at("we write down", FadeIn(b[1]), FadeIn(a[2]))
        t.at("the next one", FadeIn(ok(VMobject(color=WHITE, stroke_width=7).set_points_as_corners([[4.0, .15, 0], [4.0, -.7, 0], [-3.6, -.7, 0]]))), FadeIn(arrow2([-3.6, -.7, 0], [-3.6, .15, 0], WHITE, sw=7, tip=.26)))
        t.at("Monte Carlo", FadeIn(T("Monte Carlo", 0, -1.6, 60, PUSH)))
        t.at("Ares rockets", FadeIn(T("NASA, Ares: engines, air, wind", 0, -2.6, 42, GREY_A)))

    def p_dice_5(self, t):
        self.show([FadeIn(T("ask the people who know", 0, 2.1, 46, EST))], rt=.2)
        x = np.linspace(-3, 3, 80)
        b = ok(VMobject(color=RATE, stroke_width=8).set_points_as_corners([[-3.6 + .8 * u, -1.3 + 2.4 * np.exp(-u * u / 2), 0] for u in x]))
        t.at("the bell curve", Create(b), FadeIn(ok(Line([-6.2, -1.3, 0], [-1.0, -1.3, 0], color=GREY_B, stroke_width=5))), FadeIn(T("measured", -3.6, -2.0, 42, RATE)))
        t.at("not more than ten", FadeIn(T("−10 %", 1.4, -2.0, 42)), FadeIn(T("+10 %", 5.4, -2.0, 42)), FadeIn(ok(Line([.8, -1.3, 0], [6.0, -1.3, 0], color=GREY_B, stroke_width=5))))
        t.at("equally likely", FadeIn(ok(Rectangle(width=4.0, height=1.5, stroke_width=0, fill_color=PUSH, fill_opacity=.7).move_to([3.4, -.55, 0]))))
        t.at("careful side", FadeIn(T("careful", 3.4, .75, 44, PUSH)))

    def p_dice_6(self, t):
        self.show([FadeIn(ok(Line([0, 2.3, 0], [0, -2.4, 0], color="#c8a165", stroke_width=22))), FadeIn(self.die((-3.6, .8), 5, 1.2, EST)), FadeIn(self.die((-2.2, -.6), 2, .9, EST))], rt=.2)
        t.at("only for the simulator", FadeIn(T("the true drone", -3.4, -2.0, 48, PLACE)))
        t.at("The pilot doesn't", FadeIn(self.man_((2.0, .4), 1.9, BEST)), FadeIn(T("the pilot", 3.4, -2.0, 48, BEST)))
        t.at("the data sheet", FadeIn(self.card(["data sheet", "800 g"], (4.7, .6, 0), 2.6, 40)))

    def p_dice_7(self, t):
        self.show([FadeIn(self.drone((-3.8, .7), 0, 1.0, push=(1.0, 1.0)))], rt=.2)
        t.at("ten percent off", FadeIn(T("mass ±10 %", 2.8, 1.8, 50, PUSH)))
        t.at("so can the thrust", FadeIn(T("thrust ±10 %", 2.8, .8, 50, RATE)))
        t.at("The requirement says", FadeIn(T("the first 10 s:", 2.8, -.6, 46, GREY_A)))
        t.at("thirty centimetres", FadeIn(T("never more than 30 cm down", 0, -1.9, 52, EST)))

    def sag(self, top=44, w=7.6, o=(-5.6, -2.4)):
        """A chart with time to the right and the depth pointing down."""
        g, P = self.graph((0, 10), (-top, 40), (), "time (s)", o, w, 4.8)
        for v in (0, -30):
            g.add(txt(str(-v), 32, GREY_B).move_to(P(0, v) + .45 * LEFT))
        g.add(ok(DashedLine(P(0, -LIMIT), P(10, -LIMIT), color=EST, stroke_width=6)))
        g.add(txt("cm down", 32, GREY_B).move_to([o[0] + w - .1, o[1] + .3, 0], aligned_edge=RIGHT))
        return g, P

    TT = np.arange(FORTY[0][1].shape[0]) * 25 * H

    def p_dice_8(self, t):
        g, P = self.sag()
        a, b = sink(.1, 0, True)[1][:, 0], sink(0, -.1, True)[1][:, 0]
        self.show([FadeIn(g)], rt=.2)
        t.at("The heaviest drone", Create(self.curve(P, self.TT, -a, PUSH, 7)), FadeIn(T("heavy: 23 cm", 4.5, 1.3, 44, PUSH)), rt=1.6)
        t.at("the weakest motors", Create(self.curve(P, self.TT, -b, RATE, 7)), FadeIn(T("weak: 26 cm", 4.5, .2, 46, RATE)), rt=1.6)
        t.at("Fine, too", FadeIn(T("both fine", 4.5, -1.2, 50, BEST)))

    def fan(self, P, k):
        low, path = FORTY[k]
        g = VGroup(*[self.curve(P, self.TT, -path[:, i], BAD if low[i] > LIMIT else BEST, 6 if low[i] > LIMIT else 4) for i in np.argsort(low)])
        return ok(g)

    def p_dice_9(self, t):
        g, P = self.sag()
        self.show([FadeIn(g)], rt=.2)
        t.at("Forty drones", FadeIn(T("40 drones", 4.5, 1.6, 50, PLACE)))
        t.at("Each line is", FadeIn(self.fan(P, 0)), rt=1.4)
        t.at("All green", FadeIn(T("40 of 40", 4.5, 0, 64, BEST)))

    def p_dice_10(self, t):
        g, P = self.sag()
        self.show([FadeIn(g), FadeIn(self.fan(P, 0)), FadeIn(T("40 of 40", 4.5, 1.4, 64, BEST))], rt=.1)
        t.at("sign that", FadeIn(T("sign it?", 4.5, -.4, 60, EST)))

    def p_dice_11(self, t):
        g, P = self.sag()
        a, b, c = [self.fan(P, k) for k in range(3)]
        self.show([FadeIn(g), FadeIn(a), FadeIn(T("40 of 40", 4.5, 1.8, 54, BEST))], rt=.1)
        t.at("two of the forty", FadeOut(a), FadeIn(b), FadeIn(T("38 of 40", 4.5, .7, 54, PUSH)))
        t.at("Now it's four", FadeOut(b), FadeIn(c), FadeIn(T("36 of 40", 4.5, -.4, 54, PUSH)))
        t.at("just lucky", FadeIn(T("lucky", 4.5, -1.9, 54, EST)))

    def p_dice_12(self, t):
        self.show([FadeIn(self.die((-4.8, 1.2), 3, 1.2, EST))], rt=.2)
        t.at("one throw", FadeIn(T("1 campaign = 1 throw", 1.0, 1.2, 56, EST)))
        t.at("look at the failures", FadeIn(T("1   look at the failures", 0, -.5, 50, BAD)))
        t.at("how sure we are", FadeIn(T("2   how sure are we?", 0, -1.7, 50, PLACE)))

    # ============================================================ 5 - failures
    def p_spread_1(self, t):
        self.show([FadeIn(T("2 of 40", -4.2, 1.6, 60, BAD))], rt=.2)
        t.at("that's not bad", FadeIn(T("not bad?", 0, 1.6, 50, GREY_A)))
        t.at("look at each failed", FadeIn(T("look at each one", 3.0, .3, 50, EST)))
        t.at("a mistake in the simulator", FadeIn(self.card(["a mistake in", "the simulator"], (-3.2, -1.5, 0), 5.0, 44, RATE)))
        t.at("a weak point", FadeIn(self.card(["a weak point", "in the design"], (3.2, -1.5, 0), 5.0, 44, PUSH)))

    def p_spread_2(self, t):
        self.show([FadeIn(T("flight 17", -4.0, 1.9, 50, BAD))], rt=.2)
        t.at("the seed", FadeIn(self.block("seed 1", (-4.0, .2), EST, 3.0, 1.4, 50)))
        t.at("the same dice", FadeIn(arrow2([-2.3, .2, 0], [-1.1, .2, 0], WHITE, sw=9, tip=.3)), *[FadeIn(self.die((.0 + 1.55 * i, .2), n, 1.0)) for i, n in enumerate((4, 1, 6, 3))])
        t.at("write down the seed", FadeIn(T("write it down", -4.0, -1.4, 44, EST)))
        t.at("look inside", FadeIn(T("the same flight, again", 2.4, -1.4, 48, BEST)))

    def cloud(self, most=.1, show=True):
        """Mass to the right, thrust upwards. (axes, P, green, red)"""
        g, P = self.graph((-.11, .11), (-.11, .11), (), "", (-6.0, -2.6), 6.2, 5.0)
        g = ok(VGroup(Rectangle(width=6.2, height=5.0, color=GREY_B, stroke_width=4).move_to([-2.9, -.1, 0]), Line(P(-.11, 0), P(.11, 0), color=GREY_D, stroke_width=4), Line(P(0, -.11), P(0, .11), color=GREY_D, stroke_width=4)))
        h, s = throw(1, 400, most)
        bad = sink(h, s) > LIMIT
        pts = [P(a, b)[:2] for a, b in zip(h, s)]
        return g, P, self.dots_([p for p, q in zip(pts, bad) if not q], BEST, .08), self.dots_([p for p, q in zip(pts, bad) if q] or [(-9, -9)], BAD, .13)

    def p_spread_3(self, t):
        g, P, a, b = self.cloud()
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.6)
        t.at("it's heavier", FadeIn(T("heavier", 2.3, -.1, 44, PUSH)), FadeIn(arrow2([.4, -.1, 0], [1.1, -.1, 0], PUSH, sw=8, tip=.26)))
        t.at("motors are weaker", FadeIn(T("weaker", 2.2, -2.2, 44, RATE)), FadeIn(arrow2([.85, -1.8, 0], [.85, -2.6, 0], RATE, sw=8, tip=.26)))
        t.at("The green ones", FadeIn(T("374 passed", 4.8, 1.8, 46, BEST)))
        t.at("the red ones", FadeIn(T("26 failed", 4.8, .9, 46, BAD)))

    def p_spread_4(self, t):
        g, P, a, b = self.cloud()
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.1)
        t.at("in common", FadeIn(T("in common?", 3.8, .4, 60, EST)))

    def p_spread_5(self, t):
        g, P, a, b = self.cloud()
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.1)
        t.at("in one corner", FadeIn(ok(Circle(1.35, color=BAD, stroke_width=8).move_to(P(.075, -.08)))))
        t.at("Heavy, and weak", FadeIn(T("heavy and weak", 4.0, 1.6, 48, BAD)))
        t.at("A heavy drone alone", FadeIn(Dot(P(.1, 0), radius=.2, color=PUSH)), FadeIn(T("heavy alone: fine", 4.0, .3, 44, PUSH)))
        t.at("Weak motors alone", FadeIn(Dot(P(0, -.1), radius=.2, color=RATE)), FadeIn(T("weak alone: fine", 4.0, -.6, 44, RATE)))
        t.at("more than fifty", FadeIn(T("both: 51 cm", 4.0, -1.9, 50, BAD)))

    def p_spread_6(self, t):
        self.show([FadeIn(self.die((-3.0, 1.0), 6, 1.4, PUSH)), FadeIn(self.die((-.9, 1.0), 1, 1.4, RATE))], rt=.2)
        t.at("the combinations", FadeIn(T("combinations", 3.6, 1.0, 54, EST)))
        t.at("only two numbers", FadeIn(T("2 numbers: a guess", 0, -.9, 48, GREY_A)))
        t.at("has twenty", FadeIn(T("20 numbers: no chance", 0, -2.0, 48, BAD)))

    def p_spread_7(self, t):
        self.show([], rt=.1)
        t.at("ask for a scale", FadeIn(self.card(["weigh each drone,", "send heavy ones back"], (-3.2, .9, 0), 6.0, 38, PUSH)))
        t.at("a better idea", FadeIn(self.card(["tell the pilot", "the true weight"], (3.6, .9, 0), 5.0, 38, BEST)))
        t.at("the whole campaign again", FadeIn(T("then: all 400 again", 0, -1.5, 54, EST)))

    def p_spread_8(self, t):
        self.show([FadeIn(self.man_((-4.4, -.6), 2.2, GREY_A))], rt=.2)
        t.at("much too careful", FadeIn(T("±10 %", 0, 1.2, 72, PUSH)))
        t.at("take five", FadeIn(arrow2([1.6, 1.2, 0], [3.0, 1.2, 0], WHITE, sw=9, tip=.3)), FadeIn(T("±5 %", 4.6, 1.2, 72, EST)))
        t.at("What happens", FadeIn(T("what happens?", 1.8, -1.2, 58, EST)))

    def p_spread_9(self, t):
        g, P, a, b = self.cloud(.05)
        self.show([FadeIn(g), FadeIn(a)], rt=.2)
        t.at("Four hundred out", FadeIn(T("400 of 400", 3.9, 1.6, 58, BEST)))
        t.at("The corner with", FadeIn(ok(DashedVMobject(Circle(1.2, color=BAD, stroke_width=8), num_dashes=22).move_to(P(.078, -.08)))))
        t.at("real drones haven't", FadeIn(T("the drones: the same", 3.7, .1, 40, GREY_A)))
        t.at("don't see it", FadeIn(T("we don't see it", 3.9, -1.3, 46, BAD)))

    def p_spread_10(self, t):
        self.show([], rt=.1)
        t.at("too little into", FadeIn(self.block("too little in", (-3.8, .8), BAD, 4.6, 1.5, 46)))
        t.at("too little comes out", FadeIn(arrow2([-1.3, .8, 0], [1.1, .8, 0], WHITE, sw=9, tip=.3)), FadeIn(self.block("too little out", (3.8, .8), BAD, 4.6, 1.5, 46)))
        t.at("take more, not less", FadeIn(T("not sure? take more", 0, -1.3, 56, EST)))

    def p_spread_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("as honest as", "honest dice", EST), ("Look at each failure", "look at each failure", BAD), ("keep the seed", "keep the seed", PLACE), ("don't make the range", "no smaller range for a nicer result", PUSH)], 0, 1.7, 1.1, 50)

    # ============================================================ 6 - how sure
    def line_(self, x0=.5, x1=1.0, y=-1.2, a=-5.8, b=5.8):
        """A line of pass rates in percent."""
        X = lambda p: a + (b - a) * (p - x0) / (x1 - x0)  # noqa: E731
        g = VGroup(Line([a, y, 0], [b, y, 0], color=GREY_B, stroke_width=6))
        for p in np.arange(x0, x1 + 1e-9, .1):
            g.add(Line([X(p), y - .15, 0], [X(p), y + .15, 0], color=GREY_B, stroke_width=5), T(f"{100 * p:.0f} %", X(p), y - .55, 38, GREY_B))
        return ok(g), X

    def p_sure_1(self, t):
        g, X = self.line_()
        self.show([FadeIn(g)], rt=.2)
        t.at("forty out of forty", FadeIn(Dot([X(1), -.8, 0], radius=.17, color=PLACE)), FadeIn(T("40", X(1), -.3, 44, PLACE)))
        t.at("then thirty eight", FadeIn(Dot([X(.95), -.8, 0], radius=.17, color=PLACE)), FadeIn(T("38", X(.95), -.3, 44, PLACE)))
        t.at("then thirty six", FadeIn(Dot([X(.9), -.8, 0], radius=.17, color=PLACE)), FadeIn(T("36", X(.9), -.3, 44, PLACE)))
        t.at("ninety two out of", FadeIn(ok(Line([X(TRUE), -1.2, 0], [X(TRUE), 1.2, 0], color=EST, stroke_width=8))), FadeIn(T("the truth: 92 %", X(TRUE) - .6, 1.7, 46, EST)))
        t.at("your one campaign", FadeIn(T("usually unknown", -3.0, 1.7, 48, GREY_A)))

    def p_sure_2(self, t):
        self.show([FadeIn(T("36 of 40", 0, 1.4, 80, PLACE))], rt=.2)
        t.at("That's ninety percent", FadeIn(T("90 %", 0, 0, 70)))
        t.at("into the report", FadeIn(T("in the report?", 0, -1.6, 56, EST)))

    def p_sure_3(self, t):
        g, X = self.line_()
        self.show([FadeIn(g), FadeIn(Dot([X(.9), -1.2, 0], radius=.2, color=PLACE)), FadeIn(T("36 of 40", X(.9), .9, 46, PLACE))], rt=.2)
        t.at("is a range", FadeIn(ok(Line([X(R36[0]), -.4, 0], [X(R36[1]), -.4, 0], color=EST, stroke_width=16))))
        t.at("a confidence interval", FadeIn(T("confidence interval", -2.6, 1.9, 52, EST)))
        t.at("where are its ends", FadeIn(T("?", X(R36[0]), .3, 64, EST)), FadeIn(T("?", X(R36[1]), .3, 64, EST)))

    def bars(self, p, lo=24, side="up"):
        """How often k of 40 flights are good, if the true share is p. Counted: k >= 36, or k <= 36."""
        X = lambda k: -5.8 + (k - lo) * .48  # noqa: E731
        g = VGroup(Line([-6.1, -2.0, 0], [-5.8 + (40 - lo) * .48 + .3, -2.0, 0], color=GREY_B, stroke_width=5))
        for k in range(lo, 41):
            q = stats.binom.pmf(k, 40, p)
            hit = k >= 36 if side == "up" else k <= 36
            g.add(Rectangle(width=.4, height=max(.03, 12.0 * q), stroke_width=0, fill_color=BAD if hit else PLACE, fill_opacity=1).move_to([X(k), -2.0, 0], aligned_edge=DOWN))
            if k in (24, 28, 32, 36, 40):
                g.add(T(str(k), X(k), -2.45, 36, GREY_B))
        return ok(g)

    def p_sure_4(self, t):
        g = self.bars(.6)
        self.show([FadeIn(T("good flights of 40", -3.0, 2.0, 40, GREY_B))], rt=.1)
        t.at("Only sixty out of", FadeIn(g), FadeIn(T("60 %", 4.8, 1.6, 64, PLACE)))
        t.at("Hardly ever", FadeIn(T("36 or more?", 4.8, .4, 44, BAD)), FadeIn(T("hardly ever", 4.8, -.4, 48, BAD)))
        s = T("70 %", 4.8, -1.8, 64, PLACE)
        t.at("a little better", self.go(g, lambda q: self.bars(.6 + .1 * q)), rt=1.6)
        t.at("Seventy", FadeIn(s))

    def p_sure_5(self, t):
        g = self.bars(.7)
        self.show([FadeIn(T("good flights of 40", -3.0, 2.0, 40, GREY_B)), FadeIn(g)], rt=.1)
        t.at("We go on", self.go(g, lambda q: self.bars(.7 + (R36[0] - .7) * q)), rt=2.0)
        t.at("two and a half of", FadeIn(T("red: 2.5 %", 4.7, 1.4, 52, BAD)))
        t.at("seventy six percent", FadeIn(T("76 %", 4.7, -.2, 80, EST)), FadeIn(T("the lower end", 4.7, -1.4, 42, GREY_A)))

    def p_sure_6(self, t):
        g = self.bars(.9, side="down")
        self.show([FadeIn(T("good flights of 40", -3.0, 2.0, 40, GREY_B)), FadeIn(g)], rt=.2)
        t.at("How good can", self.go(g, lambda q: self.bars(.9 + (R36[1] - .9) * q, side="down")), rt=2.0)
        t.at("ninety seven percent", FadeIn(T("97 %", 4.7, 1.2, 80, EST)), FadeIn(T("the upper end", 4.7, 0, 42, GREY_A)))
        t.at("from seventy six", FadeIn(T("76 to 97 %", 4.6, -1.5, 52, BEST)))

    def p_sure_7(self, t):
        g, X = self.line_()
        self.show([FadeIn(g), FadeIn(ok(Line([X(R36[0]), -.5, 0], [X(R36[1]), -.5, 0], color=EST, stroke_width=20)))], rt=.2)
        t.at("not so good", FadeIn(T("not so good", X(R36[0]) - .6, .4, 46, BAD)))
        t.at("very good", FadeIn(T("very good", X(R36[1]) - .2, .4, 46, BEST)))
        t.at("forty flights can tell", FadeIn(T("40 flights don't know more", 0, 1.9, 52, EST)))

    def p_sure_8(self, t):
        self.show([FadeIn(T("Clopper and Pearson", -2.4, 2.3, 44, EST))], rt=.2)
        t.at("a promise about", FadeIn(T("95 %: the recipe", 4.5, 2.3, 38, EST)))
        X = lambda p: -6.0 + 12 * (p - .62) / .38  # noqa: E731
        t.at("with fifty campaigns", FadeIn(ok(VGroup(*[Line([X(a), 1.55 - .083 * i, 0], [X(b), 1.55 - .083 * i, 0], color=PLACE, stroke_width=4) for i, (a, b) in enumerate(RS)]))), rt=1.2)
        t.at("inside each time", FadeIn(ok(Line([X(TRUE), 1.75, 0], [X(TRUE), -2.65, 0], color=EST, stroke_width=7))), FadeIn(T("50 of 50", -4.6, -1.0, 54, BEST)))

    def p_sure_9(self, t):
        self.show([FadeIn(T("Clopper and Pearson: a search", 0, 2.1, 44, GREY_A))], rt=.2)
        t.at("from Wilson", FadeIn(T("Wilson", -4.6, .9, 56, EST)))
        t.at("one quadratic equation", FadeIn(tex(r"(\hat p - p)^2 = z^2\,\frac{p\,(1-p)}{n}", size=72).move_to([1.6, .5, 0])))
        t.at("two solutions", FadeIn(T("2 solutions = 2 ends", 0, -1.1, 50, BEST)))
        t.at("derivation D eight", FadeIn(T("the middle: D8", 0, -2.2, 50, PUSH)))

    def p_sure_10(self, t):
        self.show([], rt=.1)
        t.at("a third one", FadeIn(tex(r"\hat p \pm z\sqrt{\frac{\hat p\,(1-\hat p)}{n}}", size=88).move_to([0, 1.1, 0])))
        t.at("a trap", FadeIn(T("a trap", 5.2, 1.1, 52, BAD)))
        t.at("all forty flights are", FadeIn(T("40 of 40: what comes out?", 0, -1.3, 54, EST)))

    def p_sure_11(self, t):
        self.show([FadeIn(tex(r"\hat p = 1:\quad 1 \pm z\sqrt{\frac{1\cdot 0}{40}} = 1 \pm 0", size=76).move_to([-.6, 1.2, 0]))], rt=.3)
        t.at("your drone is perfect", FadeIn(T("perfect, and completely sure?", 0, -.5, 50, BAD)), FadeIn(self.x_((5.9, 1.2), BAD, .4, 16)))
        t.at("always leave a doubt", FadeIn(T("the other two leave a doubt", 0, -1.8, 50, BEST)))

    def p_sure_12(self, t):
        g, X = self.line_()
        self.show([FadeIn(g), FadeIn(ok(Line([X(R36[0]), .9, 0], [X(R36[1]), .9, 0], color=EST, stroke_width=20))), FadeIn(T("40 flights", -3.8, .9, 46, EST))], rt=.2)
        t.at("four hundred", FadeIn(ok(Line([X(R374[0]), -.2, 0], [X(R374[1]), -.2, 0], color=BEST, stroke_width=20))), FadeIn(T("400 flights", -3.8, -.2, 46, BEST)))
        t.at("ninety one to", FadeIn(T("91 to 96 %", X(.93) - .3, .35, 38, BEST)))
        t.at("ten times the work", FadeIn(T("10 × the work, a quarter of the width", 0, 2.1, 46)))

    def p_sure_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("how many flights", "how many flights", EST), ("how many were good", "how many were good", BEST), ("what you can believe", "from here to there", PLACE)], 0, 1.3, 1.3, 58)

    # ============================================================ 7 - all green
    def grid_(self, n, c=BEST, bad=(), at=(-5.8, 1.3), k=.62, cols=10):
        return ok(VGroup(*[Square(.8 * k, stroke_width=0, fill_color=BAD if i in bad else c, fill_opacity=1).move_to([at[0] + k * (i % cols), at[1] - k * (i // cols), 0]) for i in range(n)]))

    def p_green_1(self, t):
        self.show([FadeIn(self.grid_(40))], rt=.3)
        t.at("our first campaign", FadeIn(T("40 of 40", 3.6, 1.0, 64, BEST)))
        t.at("fool themselves", FadeIn(T("careful!", 3.6, -.8, 56, BAD)))

    def p_green_2(self, t):
        self.show([], rt=.1)
        t.at("one in thirteen", FadeIn(self.grid_(13, BEST, (8,), (-3.7, 1.6), .62, 13)), FadeIn(T("1 in 13 sinks", 0, .6, 48, BAD)))
        t.at("not show you", FadeIn(T("40 flights, all green: how often?", 0, -1.3, 54, EST)))

    def p_green_3(self, t):
        g, P = self.graph((0, 40), (0, 1), (), "flights", (-5.6, -2.3), 7.0, 4.3)
        g.add(txt("100 %", 32, GREY_B).move_to(P(0, 1) + .65 * LEFT + .0 * UP))
        n = np.arange(0, 41)
        b = ok(VGroup(*[Rectangle(width=.13, height=4.3 * TRUE ** k, stroke_width=0, fill_color=BEST, fill_opacity=1).move_to(P(k, 0), aligned_edge=DOWN) for k in n[1:]]))
        self.show([FadeIn(g), FadeIn(T("all good so far", -1.6, 2.35, 40, GREY_A))], rt=.1)
        t.at("The first flight", FadeIn(b[0]), FadeIn(tex(r".92", size=64).move_to([4.6, 1.6, 0])))
        t.at("The first two", FadeIn(b[1]), FadeIn(tex(r".92 \cdot .92", size=64).move_to([4.6, .6, 0])))
        t.at("forty times", FadeIn(b[2:]), rt=1.4)
        t.at("about four percent", FadeIn(T("4 %", 4.6, -.8, 80, BAD)))

    def p_green_4(self, t):
        self.show([FadeIn(T("40 flights: 4 of 100 teams", 0, 1.9, 48, GREY_A))], rt=.1)
        t.at("only twenty times", FadeIn(T("20 flights: 20 of 100 teams", 0, .9, 48, BAD)))
        t.at("One team in five", *[FadeIn(self.man_((-3 + 1.5 * i, -.8), 1.1, BEST if i == 2 else GREY_B)) for i in range(5)])
        t.at("would've needed luck", FadeIn(T("a bad drone needs luck", 0, -2.4, 54, EST)))

    def p_green_5(self, t):
        self.show([], rt=.1)
        t.at("R is the pass rate", FadeIn(T("R: the pass rate", -3.3, 1.9, 48, PLACE)))
        t.at("C is how sure", FadeIn(T("C: how sure", 3.6, 1.9, 48, BEST)))
        t.at("R, times R", FadeIn(tex(r"R \cdot R \cdots R = R^n", size=88).move_to([0, .4, 0])))
        t.at("smaller than one minus", FadeIn(tex(r"R^n \le 1 - C", size=104, color=EST).move_to([0, -1.5, 0])))

    def p_green_6(self, t):
        self.show([], rt=.1)
        t.at("ninety nine out of", FadeIn(tex(r"R = 0.99", size=88, color=PLACE).move_to([-3.2, 1.2, 0])))
        t.at("ninety percent sure", FadeIn(tex(r"C = 0.90", size=88, color=BEST).move_to([3.2, 1.2, 0])))
        t.at("How many flights", FadeIn(T("how many flights?", 0, -1.0, 64, EST)))

    def p_green_7(self, t):
        g, P = self.graph((0, 400), (0, 1), (), "flights", (-5.6, -2.3), 7.4, 4.3)
        g.add(txt("1", 32, GREY_B).move_to(P(0, 1) + .35 * LEFT), txt("0.1", 32, GREY_B).move_to(P(0, .1) + .45 * LEFT))
        x = np.arange(0, 401, 4)
        self.show([FadeIn(g)], rt=.2)
        t.at("two hundred and thirty", FadeIn(T("230", 4.7, 1.4, 84, EST)))
        t.at("R to the power", Create(self.curve(P, x, .99 ** x, PLACE, 8)), FadeIn(tex(r"0.99^n", size=60, color=PLACE).move_to(P(130, .62))), rt=1.4)
        t.at("crosses the line", FadeIn(ok(DashedLine(P(0, .1), P(400, .1), color=BEST, stroke_width=6))), FadeIn(Dot(P(230, .1), radius=.17, color=EST)))
        t.at("derivation D seven", FadeIn(T("a formula: D7", 4.6, -.6, 42, PUSH)))

    def p_green_8(self, t):
        self.show([FadeIn(T("0 failures: 230", 0, 1.4, 60, BEST))], rt=.2)
        t.at("three hundred and eighty", FadeIn(T("1 failure: 388", 0, .1, 60, PUSH)))
        t.at("the same promise", FadeIn(T("the same promise", 0, -1.6, 48, GREY_A)))

    def p_green_9(self, t):
        self.show([FadeIn(self.rocket((-5.4, -.6), 0, .75))], rt=.2)
        t.at("twenty seven out of", FadeIn(T("27 of 10 000 may fail", 1.2, 1.9, 48, PLACE)))
        t.at("eight hundred and fifty", FadeIn(T("0 failures: 852", 1.2, .7, 52, BEST)))
        t.at("one thousand four hundred", FadeIn(T("1 failure: 1440", 1.2, -.3, 52, PUSH)))
        t.at("two thousand of them", FadeIn(T("usual: 2000", 1.2, -1.7, 52, EST)))

    def p_green_10(self, t):
        self.show([], rt=.1)
        t.at("two hundred and thirty", FadeIn(ok(Rectangle(width=4.6, height=.9, stroke_width=0, fill_color=BEST, fill_opacity=.8).move_to([-3.7, 1.2, 0]))), FadeIn(T("230", -3.7, 1.2, 50, "#0b1a2e")))
        t.at("There's a failure", FadeIn(ok(Rectangle(width=.25, height=.9, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([-2.4, 1.2, 0]))))
        t.at("simply go on", FadeIn(arrow2([-1.2, 1.2, 0], [3.4, 1.2, 0], WHITE, sw=12, tip=.35)))
        t.at("Then you stop", FadeIn(T("stop!", 4.9, 1.2, 54, EST)))
        t.at("What's wrong", FadeIn(T("what's wrong?", 0, -1.2, 60, EST)))

    def p_green_11(self, t):
        r = np.random.default_rng(35)
        y = np.concatenate([[0], np.cumsum(r.choice([-1, 1], 60))])
        k = int(np.argmax(y > 0))
        assert 9 <= k <= 45
        g, P = self.graph((0, 60), (-11, 5), (), "throws", (-5.6, -2.3), 7.0, 4.3)
        g.add(txt("0", 32, GREY_B).move_to(P(0, 0) + .35 * LEFT))
        self.show([FadeIn(g)], rt=.2)
        t.at("throwing a coin", Create(self.curve(P, range(k + 1), y[:k + 1], PUSH, 7)), FadeIn(T("heads − tails", -3.6, 2.35, 40, PUSH)), rt=1.6)
        t.at("heads is in front", FadeIn(Dot(P(k, 1), radius=.2, color=BAD)), FadeIn(T("stop here!", P(k, 1)[0] + 1.6, P(k, 1)[1] + .4, 42, BAD)))
        t.at("before the first one", FadeIn(T("first the number,", 4.3, -.4, 40, BEST)), FadeIn(T("then the flights", 4.3, -1.1, 40, BEST)))

    def p_green_12(self, t):
        self.show([FadeIn(self.grid_(100, BEST, (), (-5.6, 1.9), .46, 10).scale(.95))], rt=.2)
        t.at("ninety five percent sure", FadeIn(T("95 % sure of what?", 3.2, 1.2, 50, EST)))
        t.at("work that out", FadeIn(T("your turn", 3.2, -.2, 60, PUSH)))

    def p_green_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("isn't a proof", "all green isn't a proof", BEST), ("how much luck", "it says how much luck was needed", PLACE), ("plan the number", "first plan the number", EST), ("count each failure", "count each failure", BAD)], 0, 1.7, 1.1, 52)

    # ============================================================ 8 - to the sky
    NAMES = ("on the desk", "on a chip", "on the table", "in the air")

    def steps(self, n, at=2.0):
        """A staircase with n of its four steps."""
        g = VGroup()
        for i in range(n):
            x, y = -4.95 + 3.3 * i, -2.0 + .8 * i
            g.add(Rectangle(width=3.2, height=.8 * (i + 1), stroke_width=0, fill_color=[EST, PUSH, RATE, BEST][i], fill_opacity=.35).move_to([x, -2.6 + .4 * (i + 1), 0]), T(self.NAMES[i], x, y - .2, 38, [EST, PUSH, RATE, BEST][i]))
        return ok(g)

    def p_sky_1(self, t):
        self.show([FadeIn(self.steps(1))], rt=.2)
        t.at("software in the loop", FadeIn(T("software in the loop", -2.6, 1.8, 50, EST)))
        t.at("everything else is", FadeIn(T("all numbers", -4.6, .5, 44, GREY_A)))
        t.at("step by step", FadeIn(self.steps(4)), FadeIn(self.drone((4.95, 1.9), 0, .7)), rt=1.4)

    def p_sky_2(self, t):
        self.show([FadeIn(self.steps(2))], rt=.2)
        t.at("processor in the loop", FadeIn(T("processor in the loop", -2.6, 2.1, 48, PUSH)))
        t.at("to a chip like", FadeIn(self.block("chip", (-4.6, .3), PUSH, 2.2, 1.2, 44)))
        t.at("similar to the real", FadeIn(T("a cheap twin", -1.4, .3, 42, GREY_A)))
        self.rows(t, [("Is it fast enough", "fast enough?", WHITE), ("Do the parts talk", "do they talk?", WHITE), ("What does a delay", "and a delay?", WHITE)], 4.0, 1.2, 1.1, 44)

    def p_sky_3(self, t):
        self.show([], rt=.1)
        t.at("hardware in the loop", FadeIn(T("hardware in the loop", 0, 2.2, 50, RATE)))
        t.at("real flight electronics", FadeIn(self.block("flight computer", (-3.8, .1), RATE, 4.6, 1.7, 44)))
        t.at("plays the world", FadeIn(self.block("the world: a PC", (3.8, .1), PLACE, 4.6, 1.7, 44)))
        t.at("sends the sensor", FadeIn(arrow2([1.4, .5, 0], [-1.4, .5, 0], PLACE, sw=9, tip=.3)), FadeIn(T("sensors", 0, 1.1, 40, PLACE)))
        t.at("the commands for", FadeIn(arrow2([-1.4, -.3, 0], [1.4, -.3, 0], RATE, sw=9, tip=.3)), FadeIn(T("motors", 0, -.9, 40, RATE)))
        t.at("never leaves the table", FadeIn(ok(Line([-6.3, -1.9, 0], [6.3, -1.9, 0], color="#c8a165", stroke_width=14))))

    def p_sky_4(self, t):
        self.show([FadeIn(T("computer", -3.6, 1.3, 54, BEST)), FadeIn(self.tick_((-1.4, 1.3), .9)), FadeIn(T("wires", 2.6, 1.3, 54, BEST)), FadeIn(self.tick_((4.2, 1.3), .9))], rt=.2)
        t.at("still not real", FadeIn(T("what's not real?", 0, -1.0, 64, EST)))

    def p_sky_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The air", "the air", BAD), ("The motors, the propellers", "motors, propellers", BAD), ("the sensors with", "the sensors", BAD)], -3.7, 1.7, 1.1, 46)
        t.at("always a flight", FadeIn(self.drone((3.6, .9), 0, 1.0)), FadeIn(self.ground(-2.3, 1.0, 6.2)))
        t.at("tied down", FadeIn(ok(Line([3.6, .7, 0], [3.6, -2.25, 0], color=PUSH, stroke_width=6))))
        t.at("somebody at the switch", FadeIn(self.man_((1.6, -1.5), 1.4, BEST)))

    def p_sky_6(self, t):
        self.show([FadeIn(T("Ladee", -5.2, 2.0, 46, GREY_A))], rt=.2)
        t.at("into a box", FadeIn(self.block("box", (-4.6, 0), EST, 2.2, 1.5, 48)))
        t.at("They visited everybody", *[FadeIn(self.block(s, (3.4, y), PLACE, 3.8, 1.0, 40)) for s, y in (("part A", 1.4), ("part B", .1), ("part C", -1.2))], *[FadeIn(arrow2([-3.4, 0, 0], [1.4, y, 0], WHITE, sw=7, tip=.26)) for y in (1.4, .1, -1.2)])
        t.at("the mistakes early", FadeIn(T("visited: found early", -3.2, -1.9, 42, BEST)))
        t.at("critical ones late", FadeIn(T("not visited: late", 3.4, -2.4, 42, BAD)))

    def p_sky_7(self, t):
        self.show([FadeIn(self.steps(4))], rt=.2)
        t.at("the same flights", FadeIn(T("the same flights, the same limits", -1.6, 2.2, 46, EST)))
        t.at("If a flight is good here", FadeIn(self.tick_((-4.95, -1.2), .9)), FadeIn(self.tick_((-1.65, -.4), .9)))
        t.at("and bad there", FadeIn(self.x_((1.65, .5), BAD, .35, 14)))
        t.at("something that's new", FadeIn(T("look here", 1.65, 1.35, 44, BAD)))

    def p_sky_8(self, t):
        self.show([FadeIn(self.rocket((-5.0, .2), 40, .8)), FadeIn(self.block("the box, alone", (.6, 1.8), GREY_B, 4.6, 1.2, 42)), FadeIn(self.tick_((3.6, 1.8), .8))], rt=.2)
        t.at("the first lessons", FadeIn(T("the lessons:", .6, .5, 44, GREY_A)))
        t.at("Test the whole system", FadeIn(T("the whole system", .6, -.4, 50, EST)))
        t.at("the real hardware", FadeIn(T("real hardware", .6, -1.3, 50, RATE)))
        t.at("the real path", FadeIn(T("the real path", .6, -2.2, 50, PLACE)))

    def p_sky_9(self, t):
        self.show([FadeIn(self.drone((0, 1.9), 0, .8))], rt=.2)
        t.at("Test as you fly", FadeIn(T("Test as you fly,", 0, .1, 66, EST)))
        t.at("fly as you test", FadeIn(T("and fly as you test.", 0, -1.2, 66, BEST)))

    def p_sky_10(self, t):
        self.show([FadeIn(ok(Rectangle(width=6.4, height=5.0, color=WHITE, stroke_width=5, fill_color="#10141b", fill_opacity=1).move_to([0, -.2, 0]))), FadeIn(T("report", 0, 1.8, 48, EST))], rt=.2)
        self.rows(t, [("Which version", "version, dice, limits", WHITE), ("Each failure", "each failure", BAD), ("what you haven't shown", "not shown: ...", PUSH)], 0, .7, 1.1, 46)
        t.at("the most honest", FadeIn(self.tick_((4.4, -1.4), 1.2)))

    def p_sky_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("one more thing real", "each step: one more thing is real", RATE), ("the last one is", "the last step is the flight", BEST), ("the same flights", "same flights, same limits", EST), ("you haven't shown", "say what you haven't shown", PUSH)], 0, 1.7, 1.1, 50)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.1)
        t.at("Verification asks", FadeIn(T("the list?", -3.6, 1.6, 58, BEST)))
        t.at("Validation asks", FadeIn(T("the world?", 3.6, 1.6, 58, PLACE)))
        t.at("The box in the rocket", FadeIn(self.rocket((-.2, -.9), 40, .6)))
        t.at("The list didn't know", FadeIn(self.tick_((-3.6, .4), 1.0)), FadeIn(self.x_((3.6, .4), BAD, .4, 14)))

    def p_recap_2(self, t):
        self.show([], rt=.1)
        t.at("a number", FadeIn(T("number, limit, condition", 0, 1.8, 54, EST)))
        t.at("Each one needs", FadeIn(self.table().scale(.72).move_to([0, -.9, 0])))

    def p_recap_3(self, t):
        self.show([FadeIn(self.die((-4.8, 1.4), 5, 1.0, EST)), FadeIn(self.die((-4.8, -.4), 2, 1.0, EST))], rt=.1)
        g, P, a, b = self.cloud()
        t.at("a little different", FadeIn(VGroup(g, a, b).scale(.78).move_to([.2, 0, 0])))
        t.at("look at each failure", FadeIn(T("look", 4.8, .6, 50, BAD)))
        t.at("the dice honest", FadeIn(T("be honest", 4.8, -.8, 50, EST)))

    def p_recap_4(self, t):
        g, X = self.line_(y=-.2)
        self.show([FadeIn(g)], rt=.1)
        t.at("needs a range", FadeIn(ok(Line([X(R36[0]), .6, 0], [X(R36[1]), .6, 0], color=EST, stroke_width=20))))
        t.at("all green isn't", FadeIn(T("all green isn't a proof", 0, 1.9, 54, BEST)))
        t.at("before you start", FadeIn(T("first plan, then fly", 0, -2.0, 54, PUSH)))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("two recipes", "1   the ranges, the dice, the table", EST), ("the derivations", "2   derive D7 and D8", PUSH), ("the project", "3   the project: your own drone", BEST)], 0, 1.3, 1.3, 50)

    def p_recap_6(self, t):
        self.show([FadeIn(T("Module 1, lecture 1", 0, 2.3, 40, GREY_A))], rt=.2)
        star = ok(Star(5, outer_radius=.4, color=EST, fill_color=EST, fill_opacity=1, stroke_width=0).move_to([-5.2, .9, 0]))
        t.at("one star", FadeIn(star))
        t.at("two lists", FadeIn(tex(r"\begin{bmatrix} x\\ y\\ z\end{bmatrix}", size=56, color=PUSH).move_to([-3.4, .7, 0])), FadeIn(tex(r"\begin{bmatrix} x'\\ y'\\ z'\end{bmatrix}", size=56, color=PLACE).move_to([-1.8, .7, 0])))
        t.at("something is turned", FadeIn(self.vec((.4, .3), 40, 1.6, RATE)), FadeIn(self.vec((.4, .3), 130, 1.2, PUSH)))
        t.at("around the Earth", FadeIn(ok(VGroup(Circle(.55, stroke_width=0, fill_color=PLACE, fill_opacity=1).move_to([4.0, .9, 0]), Ellipse(width=3.4, height=1.7, color=WHITE, stroke_width=6).move_to([4.4, .9, 0])))))
        t.at("lie a little", FadeIn(self.dots_([(-4.6 + .5 * np.cos(q) * r, -1.6 + .35 * np.sin(q) * r) for q, r in zip(np.arange(24) * 2.4, np.sqrt(np.arange(24) / 8))], EST, .07)))
        t.at("make it fly", FadeIn(self.drone((1.6, -1.5), 0, 1.0)))

    def p_recap_7(self, t):
        self.show([], rt=.1)
        t.at("Not, it works", FadeIn(T("“it works”", 0, 2.0, 50, GREY_C)))
        self.rows(t, [("what I've shown", "what I've shown", BEST), ("here's how", "how", PLACE), ("what I don't know", "what I don't know yet", PUSH)], 0, .9, 1.0, 54)
        t.at("Go and fly", FadeIn(T("go and fly something", 0, -2.3, 58, EST)))
