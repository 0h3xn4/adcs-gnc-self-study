"""m06.L2 - Sensor models and the Allan variance: the pictures.

The words are in L2_sensor_models.script.md. Each method ``p_<chapter>_<n>`` draws one passage
of it (see gnclab/lecture_kit.py). Every number on screen is computed here from the same values
that the script speaks, and is asserted.

Examiner rule: this lecture does not say which of the two spreads of a sample grows with the
sample time (the open question of the lesson), gives no formula of the Allan variance of white
noise or of a random walk (derivations D3 and D4), does not say where K is read, converts no
angle random walk into radians, reads N only at one second, and gives no roll or pitch formula
and no reading of a tilted accelerometer at rest.
Sources: L2_sensor_models.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

NOISE, BIAS, IRON = "#7fc4ff", "#ffb454", "#ff8a80"

# ---------------------------------------------------------------------------- a gyro at rest: six hours, one sample per second, in degrees per hour
HOURS = 6 * 3600
_rng = np.random.default_rng(21)
WANDER = np.cumsum(.02 * _rng.normal(size=HOURS))
REST = 1.0 * _rng.normal(size=HOURS) + WANDER
_sum = np.r_[0, np.cumsum(REST)]


def changes(m):
    """All changes of the average between two neighbouring blocks of m samples, with every start."""
    return (_sum[2 * m:] - 2 * _sum[m:-m] + _sum[:-2 * m]) / m


TAUS = np.unique(np.logspace(0, np.log10(5400), 34).astype(int))
ADEV = np.array([np.sqrt((changes(m) ** 2).mean() / 2) for m in TAUS])
_k = 1234
assert np.isclose(changes(10)[_k], REST[_k + 10:_k + 20].mean() - REST[_k:_k + 10].mean())
assert len(changes(3600)) == HOURS - 2 * 3600 + 1 == 14401 and HOURS // 3600 == 6
assert f"{ADEV[0]:.1f}" == "1.0" and 70 < TAUS[ADEV.argmin()] < 90 and f"{ADEV.min():.2f}" == "0.15"
assert -2.1 < WANDER.min() < -1.7 and 2.3 < WANDER.max() < 2.7
_left, _right = TAUS <= 20, TAUS > 1000
assert abs(np.polyfit(np.log(TAUS[_left]), np.log(ADEV[_left]), 1)[0] + .5) < .05 and abs(np.polyfit(np.log(TAUS[_right]), np.log(ADEV[_right]), 1)[0] - .5) < .08

# two thousand gyros, noise only
COINS = np.cumsum(np.random.default_rng(5).normal(size=(2000, 400)), 1)
SPREAD = COINS.std(0)
assert 1.95 < SPREAD[399] / SPREAD[99] < 2.05
_b = np.array([3, 5, 4.0])
assert np.diff(_b).tolist() == [2, -1] and (np.diff(_b) ** 2).mean() / 2 == 1.25 and f"{1.25 ** .5:.1f}" == "1.1"
assert 30 / .01 == 3000 and .01 * 60 == .6
assert f"{np.hypot(9.81, 3):.2f}" == "10.26" and round(np.degrees(np.arctan2(3, 9.81))) == 17
_a = np.random.default_rng(1).uniform(-5, 5, (200000, 2))
ROLL = 1 / np.radians(np.sqrt((_a ** 2).sum(1).mean()))
assert round(ROLL) == 14 and .015 < 4000 * np.radians(1 / 3600) < .025


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "paper.2": "the datasheet",
        "sample.7": "how often do you ask?",
        "north.2": "a magnetometer measures everything",
    }

    # ============================================================ shared pictures
    def plane(self, at, k=1.0, deg=0.0, color=WHITE):
        """A small airliner from above, its nose in the direction deg."""
        b = Ellipse(width=2.4, height=.34, color=color, fill_color=color, fill_opacity=1, stroke_width=1)
        w = Polygon([.35, 0, 0], [-.35, 1.2, 0], [-.6, 1.2, 0], [-.25, 0, 0], [-.6, -1.2, 0], [-.35, -1.2, 0], color=color, fill_color=color, fill_opacity=1, stroke_width=1)
        s = Polygon([-.85, 0, 0], [-1.15, .45, 0], [-1.3, .45, 0], [-1.15, 0, 0], [-1.3, -.45, 0], [-1.15, -.45, 0], color=color, fill_color=color, fill_opacity=1, stroke_width=1)
        g = VGroup(w, s, b)
        return g.scale(k, about_point=ORIGIN).rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))

    def sea(self):
        m = Rectangle(width=13.2, height=5.9, stroke_width=0, fill_color="#12304d", fill_opacity=.75).move_to([0, -.15, 0])
        m.audit_ok = True
        return m

    def scale_(self, at, s, k=1.0):
        """A kitchen scale with a display."""
        o = pic(at)
        return VGroup(RoundedRectangle(width=4.2 * k, height=.35 * k, corner_radius=.12, color=WHITE, fill_color=GREY_B, fill_opacity=1, stroke_width=3).move_to(o + .95 * k * UP),
                      RoundedRectangle(width=3.6 * k, height=1.4 * k, corner_radius=.2, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to(o),
                      self.mono(s, o[0], o[1], int(60 * k), GREEN))

    def chip(self, at, k=1.0):
        """A gyro chip from above."""
        g = VGroup(*[Line([s * 1.0, y, 0], [s * 1.25, y, 0], color=GREY_B, stroke_width=6) for s in (-1, 1) for y in (-.6, -.2, .2, .6)],
                   RoundedRectangle(width=2, height=1.8, corner_radius=.12, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4),
                   Arc(radius=.5, start_angle=-.6, angle=4.4, color=EST, stroke_width=7), Dot(radius=.07, color=EST))
        return g.scale(k).move_to(pic(at))

    def trace(self, P, x, y, color, sw=3):
        m = VMobject(color=color, stroke_width=sw).set_points_as_corners([P(a, b) for a, b in zip(x, y)])
        m.audit_ok = True
        return m

    def shaky(self, o=(-5.6, -2.2), w=7.6, h=4.2):
        """The first forty minutes of a bias that wanders, with the noise on it (drawn larger than in the record)."""
        g, P = self.graph((0, 10), (-3, 6), (), o=o, w=w, h=h, yname="rate")
        rng = np.random.default_rng(8)
        x = np.linspace(0, 10, 420)
        b = 1.8 + np.cumsum(rng.normal(size=420)) * .07
        return g, P, x, b, b + .55 * rng.normal(size=420)

    def model(self, size=96):
        return tex(r"\tilde\omega", r"=", r"\omega", r"+", r"\beta", r"+", r"\eta_v", size=size).set_color_by_tex(r"\beta", BIAS).set_color_by_tex(r"\eta_v", NOISE)

    # ============================================================ opening
    def p_open_1(self, t):
        p = self.plane((-4.4, .3), 1.0, 8)
        self.show([FadeIn(self.sea()), FadeIn(p)], rt=.4)
        t.at("ten hours to go", FadeIn(DashedLine([-3.0, .5, 0], [5.6, 1.6, 0], color=GREY_B, stroke_width=5)), FadeIn(T("10 hours to go", 1.6, 1.9, 42)))
        t.at("satellite navigation fails", FadeIn(s := sat((1.0, -1.0, 0), 1.4)), FadeIn(strike(s)))
        t.at("where they are", FadeIn(T("Where are we?", 0, -2.4, 52, EST)))

    def p_open_2(self, t):
        self.show([FadeIn(self.chip((-4.6, 1.0), 1.2))], rt=.4)
        t.at("how fast the plane turns", FadeIn(T("how fast it turns", 1.4, 1.6, 46, EST)))
        t.at("add up every little turn", FadeIn(VGroup(*self.flow([["start"], ["+ all turns"], ["direction"]], -1.4, w=3.4, size=40))))
        t.at("where you are", FadeIn(T("and from that: the place", 1.4, .6, 42)))

    def p_open_3(self, t):
        self.show([FadeIn(self.chip((4.9, 1.7), .7))], rt=.4)
        t.at("a little bit wrong", FadeIn(T("a little bit wrong", 0, 1.9, 50, RED)))
        t.at("for ten hours", *[FadeIn(Rectangle(width=.8, height=.32 * (k + 1), stroke_width=0, fill_color=RED, fill_opacity=.85).move_to([-4.3 + .95 * k, -2.6 + .16 * (k + 1), 0])) for k in range(10)], rt=1.2)

    def p_open_4(self, t):
        self.show([FadeIn(self.plane((-3.0, .2), .7, 0)), FadeIn(Circle(1.9, color=EST, stroke_width=6).move_to([3.4, .2, 0])), FadeIn(DashedLine([-1.9, .2, 0], [3.2, .2, 0], color=GREY_B, stroke_width=4))], rt=.4)
        t.at("ten nautical miles", FadeIn(Line([3.4, .2, 0], [3.4, 2.1, 0], color=EST, stroke_width=6)), FadeIn(T("10 miles", 4.9, 2.4, 38, EST)))
        t.at("ninety five percent", FadeIn(T("95 %", 3.4, -.7, 44, EST)))
        t.at("one nautical mile per hour", FadeIn(T("10 hours: 1 nautical mile per hour", 0, -2.6, 46)))

    def p_open_5(self, t):
        self.show([FadeIn(T("the last lecture", 0, 2.6, 40, GREY_B))], rt=.2)
        t.at("sigma is five metres", FadeIn(T("sigma = 5 m", 0, 1.6, 60, EST)))
        t.at("nobody asked why", FadeIn(T("why?", 0, .3, 52)))
        t.at("a fairy tale", FadeIn(T("wrong number in, wrong and proud out", 0, -1.5, 46, RED)))

    def p_open_6(self, t):
        self.show([], rt=.2)
        t.at("where do these numbers", FadeIn(T("Where do the numbers come from?", 0, .8, 52)))
        t.at("measure them yourself", FadeIn(T("Can you measure them?", 0, -.6, 52, EST)))

    def p_open_7(self, t):
        self.goals(t, ["Write down the errors of a gyro", "Read a datasheet, and check it", "Use the Allan variance", "Know what the other sensors feel"],
                   ["inside a gyro", "read a datasheet", "the Allan variance", "three more sensors"], "After this lecture, you can", 42, .6)

    # ============================================================ 1 - table
    def p_table_1(self, t):
        self.show([FadeIn(s := self.scale_((0, -.4), "0 g", 1.4))], rt=.4)
        t.at("three grams", Transform(s, self.scale_((0, -.4), "3 g", 1.4)), FadeIn(T("nothing on it", 0, 2.2, 42)))

    def p_table_2(self, t):
        self.show([FadeIn(self.scale_((-3.4, -.2), "3 g", 1.1))], rt=.4)
        t.at("the same for everything", FadeIn(T("always + 3 g", 3.0, 1.2, 48)))
        t.at("you can subtract it", FadeIn(T("can be subtracted", 3.0, .1, 44, GREEN)))
        t.at("a bias", FadeIn(T("bias", 3.0, -1.4, 72, BIAS)))

    def p_table_3(self, t):
        self.show([FadeIn(s := self.scale_((-3.4, -.2), "3 g", 1.1))], rt=.4)
        for cue, n in (("jumps up", 2), ("Three, two", 4)):
            t.at(cue, Transform(s, self.scale_((-3.4, -.2), f"{n} g", 1.1)), rt=.3)
        t.at("That's noise", FadeIn(T("noise", 3.0, 1.0, 72, NOISE)))
        t.at("you can't subtract it", FadeIn(T("can't be predicted", 3.0, -.6, 44, RED)))

    def p_table_4(self, t):
        self.show([FadeIn(s := self.scale_((-3.4, -.2), "3 g", 1.1))], rt=.4)
        t.at("five grams", Transform(s, self.scale_((-3.4, -.2), "5 g", 1.1)), FadeIn(T("one hour later", 3.0, 1.2, 46)))
        t.at("It wanders", FadeIn(T("the bias wanders", 3.0, -.2, 50, BIAS)))

    def p_table_5(self, t):
        g, P, x, b, y = self.shaky()
        self.show([FadeIn(g), FadeIn(DashedLine(P(0, 0), P(10, 0), color=GREEN, stroke_width=5)), FadeIn(self.chip((4.6, 1.2), .9))], rt=.4)
        t.at("a shaking line", Create(self.trace(P, x, y, NOISE)), rt=1.5)
        t.at("away from zero", FadeIn(T("true: zero", 4.4, -1.0, 38, GREEN)))
        t.at("slowly wanders", Create(self.trace(P, x, b, BIAS, 7)), FadeIn(T("it wanders", 4.4, -.2, 38, BIAS)))

    def p_table_6(self, t):
        m = self.model()
        m.move_to([0, .8, 0])
        self.show([], rt=.2)
        t.at("The measured rate", FadeIn(m[:2]))
        t.at("the true rate", FadeIn(m[2]))
        t.at("plus the bias", FadeIn(m[3:5]))
        t.at("plus noise", FadeIn(m[5:]))
        t.at("is the measured one", FadeIn(T("measured", m[0].get_center()[0], -.6, 38)))
        t.at("is called beta", FadeIn(T("bias", m[4].get_center()[0], -.6, 38, BIAS)))
        t.at("is called eta", FadeIn(T("noise", m[6].get_center()[0], -.6, 38, NOISE)))

    def p_table_7(self, t):
        self.show([FadeIn(self.model(80).move_to([0, 1.8, 0]))], rt=.4)
        t.at("The change of beta", FadeIn(tex(r"\dot\beta = \eta_u", size=110, color=BIAS).move_to([0, .1, 0])))
        t.at("a tiny random push", FadeIn(T("tiny random pushes", 0, -1.4, 44)))
        t.at("a random walk", FadeIn(T("a random walk", 0, -2.4, 50, BIAS)))

    def p_table_8(self, t):
        self.show([FadeIn(self.chip((-3.2, .3), 1.5))], rt=.4)
        t.at("it doesn't say zero", FadeIn(T("no error, and not zero", 2.6, .8, 42)))
        t.at("Why not", FadeIn(T("Why?", 2.4, -.7, 72, EST)))

    def p_table_9(self, t):
        self.show([FadeIn(self.globe((-3.4, -.1), 2.1, land=True)), FadeIn(self.chip((-3.0, 1.35), .28))], rt=.4)
        t.at("turns once per day", FadeIn(CurvedArrow(np.array([-4.6, 2.35, 0]), np.array([-2.2, 2.35, 0]), angle=-.6, color=EST, stroke_width=8)))
        t.at("fifteen degrees per hour", FadeIn(T("15° per hour", 3.2, 1.2, 56, EST)))
        t.at("against the stars", FadeIn(T("a gyro feels every turn", 3.2, 0, 40)), FadeIn(T("against the stars", 3.2, -.6, 40)))

    def p_table_10(self, t):
        self.show([FadeIn(self.model(96).move_to([0, 1.5, 0])), FadeIn(tex(r"\dot\beta = \eta_u", size=84, color=BIAS).move_to([0, .1, 0]))], rt=.4)
        t.at("How strong is the shaking", FadeIn(T("shaking: how strong?", -3.4, -1.8, 40, NOISE)))
        t.at("how strong is the wandering", FadeIn(T("wandering: how strong?", 3.4, -1.8, 40, BIAS)))

    # ============================================================ 2 - walk
    def p_walk_1(self, t):
        self.show([], rt=.2)
        t.at("We want the angle", FadeIn(VGroup(*self.flow([["rate"], ["add up"], ["angle"]], .9, [NOISE, WHITE, EST], w=3.0, size=46))))
        t.at("second by second", FadeIn(tex(r"\text{angle} = \int \text{rate}\; dt", size=76).move_to([0, -1.6, 0])))

    def p_walk_2(self, t):
        self.show([FadeIn(Line([-6, -.6, 0], [6, -.6, 0], color=GREY_B, stroke_width=4)), FadeIn(d := Dot([0, -.6, 0], radius=.2, color=EST))], rt=.4)
        t.at("a coin", FadeIn(Circle(.75, color=EST, fill_color=GREY_D, fill_opacity=1, stroke_width=6).move_to([0, 1.5, 0])), FadeIn(T("?", 0, 1.5, 60, EST)))
        t.at("Heads", FadeIn(T("heads", -3.4, 1.5, 44)), d.animate.shift(1.2 * LEFT))
        t.at("Tails", FadeIn(T("tails", 3.4, 1.5, 44)), d.animate.shift(1.2 * RIGHT))

    def fan(self):
        g, P = self.graph((0, 400), (-60, 60), (), xname="seconds", yname="angle error", o=(-5.6, -2.3), w=8.2)
        x = np.arange(1, 401)
        for v in (100, 400):
            g.add(txt(str(v), 30, GREY_B).move_to(P(v, -60) + .33 * DOWN))
        g[2].move_to(P(250, -60) + .33 * DOWN)
        return g, P, x

    def p_walk_3(self, t):
        g, P, x = self.fan()
        self.show([FadeIn(g)], rt=.4)
        t.at("The average of all", FadeIn(DashedLine(P(0, 0), P(400, 0), color=GREEN, stroke_width=6)), FadeIn(T("the average", 4.7, .2, 38, GREEN)))
        t.at("But your own", Create(self.trace(P, x[::3], COINS[np.abs(COINS[:, -1] - 34).argmin()][::3], RED, 6)), rt=1.4)
        t.at("Nobody pulls it home", FadeIn(T("your gyro", 4.7, 1.6, 38, RED)))

    def p_walk_4(self, t):
        self.show([], rt=.2)
        t.at("after one hundred seconds", FadeIn(T("100 s: 1", 0, 1.3, 64)))
        t.at("four hundred seconds", FadeIn(T("400 s: ?", 0, -.6, 64, EST)))

    def p_walk_5(self, t):
        g, P, x = self.fan()
        self.show([FadeIn(g)], rt=.4)
        t.at("It's two, and not four", FadeIn(T("400 s: 2", 4.7, 2.0, 52, GREEN)))
        t.at("the square root of the time", FadeIn(tex(r"\sigma \propto \sqrt{t}", size=72, color=EST).move_to([4.7, .8, 0])))
        t.at("two thousand simulated gyros", FadeIn(VGroup(*[self.trace(P, x[::8], c[::8], NOISE, 2).set_stroke(opacity=.55) for c in COINS[:40]])), *[Create(self.curve(P, x, s * SPREAD, EST, 7)) for s in (1, -1)], rt=1.4)

    def p_walk_6(self, t):
        self.show([], rt=.2)
        t.at("the angle random walk", FadeIn(tex(r"\sigma_v", size=110, color=NOISE).move_to([-3.6, 1.2, 0])), FadeIn(T("angle random walk", 2.0, 1.2, 52, NOISE)))
        t.at("Radians per square root", FadeIn(tex(r"\frac{\text{rad}}{\sqrt{\text{s}}}", size=100).move_to([-3.6, -1.1, 0])))
        t.at("you get an angle", FadeIn(tex(r"\frac{\text{rad}}{\sqrt{\text{s}}}\cdot\sqrt{\text{s}} = \text{rad}", size=80, color=EST).move_to([2.2, -1.1, 0])))

    def p_walk_7(self, t):
        g, P = self.graph((0, 4), (0, 4.2), (1, 2, 4), xname="time", yname="angle error", o=(-5.6, -2.3), w=7.6)
        for v in (1, 4):
            g.add(txt(str(v), 30, GREY_B).move_to(P(v, 0) + .33 * DOWN))
        x = np.linspace(0, 4, 80)
        g[5].move_to(P(2.5, 0) + .33 * DOWN)
        self.show([FadeIn(g), FadeIn(self.curve(P, x, np.sqrt(x), NOISE, 7)), FadeIn(T("noise", 3.0, P(4, 2)[1], 42, NOISE))], rt=.4)
        t.at("in the same direction", Create(self.curve(P, x, x, BIAS, 8)))
        t.at("four times as far", FadeIn(T("bias", 3.0, P(4, 4)[1], 42, BIAS)))
        t.at("the bias always wins", FadeIn(T("the bias wins", 4.6, -1.2, 44, BIAS)))

    def p_walk_8(self, t):
        self.show([], rt=.2)
        t.at("the rate random walk", FadeIn(T("rate random walk", 1.6, 1.1, 54, BIAS)))
        t.at("Its symbol is sigma u", FadeIn(tex(r"\sigma_u", size=110, color=BIAS).move_to([-4.2, 1.1, 0])))
        t.at("is sigma v", FadeIn(tex(r"\sigma_v", size=110, color=NOISE).move_to([-4.2, -1.0, 0])), FadeIn(T("angle random walk", 1.6, -1.0, 54, NOISE)))

    def p_walk_9(self, t):
        self.show([], rt=.2)
        t.at("one nautical mile is", FadeIn(T("1 nautical mile = 1/60 degree", 0, 1.7, 52)))
        t.at("one hundredth of a degree", FadeIn(T("0.01° per hour", 0, .3, 60, EST)))
        t.at("half a nautical mile", FadeIn(T("0.6 miles, every hour", 0, -1.1, 48, GREEN)))
        t.at("good enough for the ocean", FadeIn(T("navigation grade", 0, -2.3, 48, GREEN)))

    def p_walk_10(self, t):
        o = np.array([-3.2, 0, 0])
        self.show([FadeIn(Circle(2.1, color=WHITE, stroke_width=6).move_to(o)), *[FadeIn(Line(o + 1.8 * np.array([np.sin(a), np.cos(a), 0]), o + 2.0 * np.array([np.sin(a), np.cos(a), 0]), color=GREY_B, stroke_width=5)) for a in np.arange(12) * PI / 6]], rt=.4)
        t.at("The hour hand", FadeIn(Line(o, o + 1.2 * np.array([np.sin(2.2), np.cos(2.2), 0]), color=EST, stroke_width=12)), FadeIn(T("30° per hour", 3.0, 1.2, 50, EST)))
        t.at("three thousand times faster", FadeIn(T("3000 × faster", 3.0, -.1, 50)), FadeIn(T("than the gyro may drift", 3.0, -.9, 40)))

    def p_walk_11(self, t):
        self.show([], rt=.2)
        t.at("The noise makes", FadeIn(T("noise: the angle walks", -1.4, 1.5, 48, NOISE)), FadeIn(tex(r"\sqrt t", size=84, color=NOISE).move_to([4.6, 1.5, 0])))
        t.at("The bias makes", FadeIn(T("bias: the angle runs", -1.4, 0, 48, BIAS)), FadeIn(tex(r"t", size=84, color=BIAS).move_to([4.6, 0, 0])))
        t.at("For a short moment", FadeIn(T("short: noise", -3.0, -2.0, 44, NOISE)))
        t.at("For a long flight", FadeIn(T("long: bias", 3.0, -2.0, 44, BIAS)))

    # ============================================================ 3 - paper
    def p_paper_1(self, t):
        self.show([FadeIn(self.chip((-3.6, .9), 1.1))], rt=.4)
        t.at("The tiny ones", FadeIn(T("a chip: cheap, light", -3.6, -.9, 40)))
        o = np.array([3.4, .9, 0])
        t.at("laser light", FadeIn(Polygon(*[o + 1.35 * np.array([np.sin(a), np.cos(a), 0]) for a in (0, 2 * PI / 3, 4 * PI / 3)], color=RED, stroke_width=8)), FadeIn(T("laser gyro", 3.4, -.9, 40, RED)))
        t.at("a thousandth of a degree", FadeIn(T("0.001° per hour", 3.4, -1.8, 44, GREEN)))

    COATS = (r"\frac{\text{deg}}{\sqrt{\text{h}}}", r"\frac{\text{deg/h}}{\sqrt{\text{Hz}}}", r"\frac{\text{rad}}{\sqrt{\text{s}}}")

    def coats(self, k):
        r = RoundedRectangle(width=3.6, height=2.5, corner_radius=.2, color=(EST, EST, GREEN)[k], stroke_width=5).move_to([-4.3 + 4.3 * k, .5, 0])
        return VGroup(r, tex(self.COATS[k], size=96).move_to(r))

    def p_paper_2(self, t):
        self.show([], rt=.2)
        t.at("in degrees per square", FadeIn(self.coats(0)), FadeIn(T("datasheet A", -4.3, -1.3, 38)))
        t.at("degrees per hour", FadeIn(self.coats(1)), FadeIn(T("datasheet B", 0, -1.3, 38)))
        t.at("And your code", FadeIn(self.coats(2)), FadeIn(T("your code", 4.3, -1.3, 38, GREEN)))

    def p_paper_3(self, t):
        self.show([FadeIn(VGroup(*[self.coats(k) for k in range(3)]))], rt=.4)
        t.at("three different things", FadeIn(T("three different things?", 0, -1.8, 50, EST)))

    def p_paper_4(self, t):
        self.show([FadeIn(VGroup(*[self.coats(k) for k in range(3)]))], rt=.4)
        t.at("sigma v", FadeIn(tex(r"\sigma_v", size=96, color=NOISE).move_to([-3.4, -1.9, 0])), FadeIn(T("the same number", .9, -1.9, 46, NOISE)))
        t.at("Hertz is one over", FadeIn(tex(r"1\ \text{Hz} = 1/\text{s}", size=60).move_to([.9, -2.7, 0])))

    def p_paper_5(self, t):
        self.show([], rt=.2)
        t.at("three thousand six hundred", FadeIn(tex(r"1\ \text{h} = 3600\ \text{s}", size=84).move_to([0, 1.8, 0])))
        t.at("is sixty", FadeIn(tex(r"\sqrt{1\ \text{h}} = \sqrt{3600\ \text{s}} = 60\,\sqrt{\text{s}}", size=84, color=EST).move_to([0, .2, 0])))
        t.at("you divide by sixty", FadeIn(T("divide by 60, not by 3600", 0, -1.7, 50, GREEN)))

    def p_paper_6(self, t):
        self.show([], rt=.2)
        t.at("a factor of sixty", FadeIn(T("60 × too sure", 0, 1.2, 68, RED)))
        t.at("won't crash", FadeIn(T("no crash, no warning", 0, -.3, 46)))
        t.at("It stops listening", FadeIn(T("the filter stops listening", 0, -1.6, 46, RED)))

    def p_paper_7(self, t):
        self.show([], rt=.2)
        t.at("what it does in one hour", FadeIn(T("What does it do in one hour?", 0, 1.9, 50, EST)))
        t.at("zero point seven degrees", FadeIn(tex(r"0.7\ \text{deg}/\sqrt{\text{h}}", size=84).move_to([-3.2, .2, 0])))
        t.at("after one hour", FadeIn(arrow2([-.3, .2, 0], [1.2, .2, 0], WHITE)), FadeIn(T("0.7° off", 3.2, .2, 56)))
        t.at("for this price", FadeIn(T("true, for this price?", 0, -1.8, 46, GREEN)))

    def p_paper_8(self, t):
        self.show([], rt=.2)
        t.at("somebody else's units", FadeIn(T("a promise in somebody else's units", 0, 1.6, 48)))
        t.at("into your own units", FadeIn(T("convert once, at the beginning", 0, .3, 48, EST)))
        t.at("write the unit", FadeIn(self.mono("sigma_v = ...  # rad/sqrt(s)", 0, -1.4, 42, GREEN)))

    # ============================================================ 4 - sample
    def p_sample_1(self, t):
        g, P = self.chart((-5.4, -2.3), 10.8, 4.0, (0, 10), (-3, 3))
        rng = np.random.default_rng(2)
        self.show([FadeIn(g)], rt=.4)
        t.at("jumps at every moment", FadeIn(self.trace(P, np.linspace(0, 10, 1500), np.clip(1.15 * rng.normal(size=1500), -3, 3), NOISE, 2)))
        t.at("its variance is infinite", FadeIn(T("the variance is infinite", 0, 2.4, 46, RED)))

    def drops(self, x0, x1, n, seed, y0=-.4, y1=2.6):
        rng = np.random.default_rng(seed)
        g = VGroup(*[Line([x, y, 0], [x - .06, y - .28, 0], color=NOISE, stroke_width=5) for x, y in zip(rng.uniform(x0, x1, n), rng.uniform(y0, y1, n))])
        g.audit_ok = True
        return g

    def bucket(self, x, lvl, y=-2.4, k=1.0):
        g = VGroup(Polygon([x - .62 * k, y, 0], [x + .62 * k, y, 0], [x + (.62 + .23 * lvl) * k, y + 1.35 * lvl * k, 0], [x - (.62 + .23 * lvl) * k, y + 1.35 * lvl * k, 0], stroke_width=0, fill_color=NOISE, fill_opacity=.85),
                   VMobject(color=WHITE, stroke_width=7).set_points_as_corners([[x - .85 * k, y + 1.35 * k, 0], [x - .62 * k, y, 0], [x + .62 * k, y, 0], [x + .85 * k, y + 1.35 * k, 0]]))
        return g

    def p_sample_2(self, t):
        self.show([], rt=.2)
        t.at("It's a density", FadeIn(tex(r"\sigma_v", size=90, color=NOISE).move_to([-4.6, 1.6, 0])), FadeIn(T("a density", -4.6, .5, 42)))
        t.at("like with rain", FadeIn(self.drops(-1.6, 5.6, 70, 3)))
        t.at("falls into a bucket", FadeIn(self.bucket(2.0, .55, k=1.2)))

    def p_sample_3(self, t):
        self.show([FadeIn(self.drops(-6, 6, 110, 4, .2))], rt=.4)
        t.at("a short time delta t", FadeIn(self.bucket(-4.2, .5)), FadeIn(tex(r"\Delta t", size=64, color=EST).move_to([-4.2, -2.85, 0])))
        t.at("one number", FadeIn(T("0.7", -4.2, -.55, 46, EST)))
        t.at("Then the next bucket", *[FadeIn(self.bucket(-1.4 + 2.8 * k, v)) for k, v in enumerate((.7, .35, .6))], *[FadeIn(T(s, -1.4 + 2.8 * k, -.55, 46, EST)) for k, s in enumerate(("1.1", "0.4", "0.9"))])

    def ask(self, k):
        r = [(r"\text{average of } \eta_v \text{ over } \Delta t", NOISE), (r"\text{sum of } \eta_u \text{ over } \Delta t", BIAS)][k]
        return VGroup(RoundedRectangle(width=11.4, height=1.7, corner_radius=.2, color=r[1], stroke_width=5), tex(r[0] + r":\quad \sigma =\ ?", size=70, color=r[1])).move_to([0, 1.3 - 2.3 * k, 0])

    def p_sample_4(self, t):
        self.show([], rt=.2)
        t.at("you average the noise", FadeIn(self.ask(0)))

    def p_sample_5(self, t):
        self.show([FadeIn(self.ask(0))], rt=.4)
        t.at("the little pushes", FadeIn(self.ask(1)))

    def p_sample_6(self, t):
        self.show([], rt=.2)
        t.at("One of the two gets larger", FadeIn(tex(r"\propto \sqrt{\Delta t}", size=96).move_to([-3.2, .9, 0])))
        t.at("The other one gets smaller", FadeIn(tex(r"\propto \frac{1}{\sqrt{\Delta t}}", size=96).move_to([3.2, .9, 0])))
        t.at("if you mix them up", FadeIn(T("which is which?", 0, -1.5, 60, EST)))

    def p_sample_7(self, t):
        self.show([], rt=.2)
        t.at("one hundred samples per second", FadeIn(T("100 per second: fine", 0, 1.6, 48, GREEN)))
        t.at("At one thousand", FadeIn(T("1000 per second: another gyro?", 0, .3, 48, RED)))
        t.at("the real one never changed", FadeIn(T("the real one never changed", 0, -1.4, 48)))

    def p_sample_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("on paper", "1 · work it out on paper", EST), ("read the pages", "2 · then read M&C, pages 144 to 147", WHITE), ("a little more exactly", "3 · then write the simulator", WHITE)], 0, 1.5, 1.3, 50)

    def p_sample_9(self, t):
        self.show([FadeIn(self.bucket(-4.4, .55, -1.2, 1.4))], rt=.4)
        t.at("belongs to the sensor", FadeIn(T("density: the sensor", 2.0, .9, 48, NOISE)))
        t.at("and to your clock", FadeIn(T("one sample: sensor and clock", 2.0, -.6, 44, EST)))

    # ============================================================ 5 - blocks
    def record(self, w=11.6, o=(-5.8, -1.9), h=3.8, yname="degrees per hour", every=36):
        g, P = self.graph((0, 6), (-5, 6), (), xname="hours", o=o, w=w, h=h, yname=yname)
        for v in (2, 4, 6):
            g.add(txt(str(v), 30, GREY_B).move_to(P(v, -5) + .33 * DOWN))
        g[2].move_to(P(5, -5) + .35 * DOWN)
        x = np.arange(HOURS)[::every] / 3600
        return g, P, x, REST[::every], WANDER[::every]

    def p_blocks_1(self, t):
        g, P, x, y, b = self.record()
        self.show([FadeIn(g)], rt=.4)
        t.at("and you record", Create(self.trace(P, x, y, NOISE, 2), rate_func=linear), rt=2.2)

    def p_blocks_2(self, t):
        g, P, x, y, b = self.record()
        self.show([FadeIn(g), FadeIn(self.trace(P, x, y, NOISE, 2))], rt=.4)
        t.at("the wandering is in there", Create(self.trace(P, x, b, BIAS, 7)))
        t.at("get them apart", FadeIn(T("noise + wandering", 2.6, 2.35, 44, EST)))

    def p_blocks_3(self, t):
        self.show([], rt=.2)
        t.at("sigma of the whole line", FadeIn(T("sigma of everything = one number", 0, .9, 50)))
        t.at("not enough", FadeIn(T("not enough: why?", 0, -.7, 54, EST)))

    def p_blocks_4(self, t):
        g, P, x, y, b = self.record()
        self.show([FadeIn(g), FadeIn(self.trace(P, x, y, NOISE, 2).set_stroke(opacity=.5)), FadeIn(self.trace(P, x, b, BIAS, 7))], rt=.4)
        s = [REST[:int(h_ * 3600)].std() for h_ in (.5, 6)]
        t.at("a longer record gives", FadeIn(DoubleArrow(P(.5, -s[0] + WANDER[:1800].mean()), P(.5, s[0] + WANDER[:1800].mean()), color=WHITE, stroke_width=8, buff=0)), FadeIn(DoubleArrow(P(5.9, -s[1] + REST.mean()), P(5.9, s[1] + REST.mean()), color=RED, stroke_width=8, buff=0)))
        t.at("The number never settles", FadeIn(T("longer record, larger sigma", 2.2, 2.35, 42, RED)))

    def cut(self, n=8, seed=11):
        """A piece of a record in blocks, with the average of each."""
        rng = np.random.default_rng(seed)
        m = 24
        y = .75 * rng.normal(size=n * m) + np.repeat(np.array([.2, .8, .1, .5, 1.2, .7, 1.4, .9])[:n], m)
        g, P = self.chart((-5.8, -2.1), 11.6, 4.0, (0, n * m), (-2.6, 3.4))
        lines = VGroup(*[DashedLine(P(k * m, -2.6), P(k * m, 3.4), color=GREY_B, stroke_width=4) for k in range(1, n)])
        av = [y[k * m:k * m + m].mean() for k in range(n)]
        bars = VGroup(*[Line(P(k * m + 1, a), P(k * m + m - 1, a), color=EST, stroke_width=10) for k, a in enumerate(av)])
        jumps = VGroup(*[Line(P(k * m + m, a), P(k * m + m, b), color=RED, stroke_width=10) for k, (a, b) in enumerate(zip(av[:-1], av[1:]))])
        return P, self.trace(P, np.arange(n * m), y, NOISE, 3), lines, bars, jumps

    def p_blocks_5(self, t):
        P, y, lines, bars, jumps = self.cut()
        self.show([FadeIn(y)], rt=.4)
        t.at("Cut the line", FadeIn(lines))
        t.at("Take the average", FadeIn(bars), FadeIn(T("the average of each block", -3.0, 2.4, 38, EST)))
        t.at("how much they change", FadeIn(jumps), FadeIn(T("the changes", 4.0, 2.4, 38, RED)))

    def tiny(self, k):
        g = VGroup()
        P = lambda x, y: np.array([-5.4 + 2.5 * x, -2.4 + .75 * y, 0])           # noqa: E731
        for j, v in enumerate((3, 5, 4)):
            g.add(Rectangle(width=2.1, height=.75 * v, stroke_width=0, fill_color=EST, fill_opacity=.35).move_to(P(j + .5, v / 2)), Line(P(j + .08, v), P(j + .92, v), color=EST, stroke_width=10), txt(str(v), 52, EST).move_to(P(j + .5, v / 2)))
        ch = VGroup(txt("+ 2", 46, RED).move_to(P(1.0, 5.75)), txt("− 1", 46, RED).move_to(P(2.0, 5.75)))
        return g, ch

    def p_blocks_6(self, t):
        g, ch = self.tiny(0)
        self.show([], rt=.2)
        t.at("three, five, and four", FadeIn(g))
        t.at("a change of two", FadeIn(ch[0]))
        t.at("it's minus one", FadeIn(ch[1]))

    def p_blocks_7(self, t):
        g, ch = self.tiny(0)
        self.show([FadeIn(g), FadeIn(ch)], rt=.4)
        t.at("Four, and one", FadeIn(tex(r"4,\ 1", size=68, color=RED).move_to([4.4, 2.1, 0])))
        t.at("two point five", FadeIn(T("average 2.5", 4.4, 1.0, 46)))
        t.at("One point two five", FadeIn(T("half: 1.25", 4.4, 0, 46, EST)), FadeIn(T("Allan variance", 4.4, -.65, 36, EST)))
        t.at("about one point one", FadeIn(T("root: 1.1", 4.4, -1.7, 46, GREEN)), FadeIn(T("Allan deviation", 4.4, -2.35, 36, GREEN)))

    def p_blocks_8(self, t):
        self.show([], rt=.2)
        a, b = np.array([-3.2, .3, 0]), np.array([3.2, .3, 0])
        t.at("two shaky ends", FadeIn(Line(a, b, color=RED, stroke_width=8)), *[FadeIn(VGroup(Dot(q, radius=.16, color=EST), DoubleArrow(q + 1.1 * DOWN, q + 1.1 * UP, color=EST, stroke_width=7, buff=0))) for q in (a, b)])
        t.at("the variance of both", FadeIn(tex(r"\sigma^2 + \sigma^2 = 2\,\sigma^2", size=80).move_to([0, 2.1, 0])))
        t.at("With the half", FadeIn(tex(r"\tfrac12 \cdot 2\,\sigma^2 = \sigma^2", size=80, color=GREEN).move_to([0, -1.9, 0])))

    def avar(self, size=84):
        return tex(r"\sigma^2(\tau) = \tfrac12\,\big\langle\,(\bar y_{\text{next}} - \bar y)^2\,\big\rangle", size=size, color=EST)

    def p_blocks_9(self, t):
        self.show([], rt=.2)
        t.at("a block tau", FadeIn(tex(r"\tau:\ \text{length of a block}", size=64).move_to([0, 2.1, 0])))
        t.at("is y bar", FadeIn(tex(r"\bar y:\ \text{average of a block}", size=64).move_to([0, 1.2, 0])))
        t.at("is one half", FadeIn(self.avar(92).move_to([0, -.3, 0])))
        t.at("a function of tau", FadeIn(T("for short blocks and for long ones", 0, -2.1, 46, GREEN)))

    def p_blocks_10(self, t):
        def row(y, starts, c):
            return VGroup(*[Rectangle(width=1.86, height=.42, color=c, stroke_width=4, fill_color=c, fill_opacity=.3).move_to([-5.7 + 1.9 * s + .95, y, 0]) for s in starts])
        self.show([FadeIn(Line([-5.7, 2.05, 0], [5.7, 2.05, 0], color=NOISE, stroke_width=10)), FadeIn(T("6 hours", 0, 2.42, 36, NOISE))], rt=.4)
        t.at("six blocks of one hour", FadeIn(row(1.5, range(6), EST)))
        t.at("five changes", FadeIn(T("5 changes", 0, .85, 46, EST)))
        t.at("start at every second", LaggedStart(*[FadeIn(row(-.1 - .3 * k, [.12 * k + 2 * j for j in range(2)], GREEN)) for k in range(6)], lag_ratio=.25), rt=1.6)
        t.at("more than fourteen thousand", FadeIn(T("14 401 changes", 3.4, -.6, 46, GREEN)))
        t.at("called overlapping", FadeIn(T("overlapping", 0, -2.6, 54, GREEN)))

    def p_blocks_11(self, t):
        self.show([], rt=.2)
        t.at("aren't independent", FadeIn(T("not independent: they share data", 0, 1.0, 48)))
        t.at("squeeze more", FadeIn(T("but more out of the same night", 0, -.5, 48, GREEN)))

    def p_blocks_12(self, t):
        self.show([], rt=.2)
        t.at("one simple question", FadeIn(self.avar(84).move_to([0, 1.6, 0])))
        t.at("average for the time tau", FadeIn(T("average for the time tau:", 0, -.3, 46)))
        t.at("how much does my", FadeIn(T("how much does it change to the next one?", 0, -1.2, 46, EST)))

    # ============================================================ 6 - curve
    def p_curve_1(self, t):
        g, P, x, y, b = self.record()
        self.show([FadeIn(g), FadeIn(self.trace(P, x, y, NOISE, 2))], rt=.4)
        t.at("one degree per hour", FadeIn(T("noise: 1 (each second)", -3.2, -2.85, 38, NOISE)))
        t.at("And the bias wanders", Create(self.trace(P, x, b, BIAS, 7)), FadeIn(T("bias: −1.8 to 2.5", 3.4, -2.85, 38, BIAS)))

    def paper(self):
        """Double logarithmic paper: tau in seconds, sigma in degrees per hour."""
        g, Q = self.chart((-4.6, -2.0), 7.6, 4.3, (0, 4), (-1.15, .3))
        P = lambda t_, s: Q(np.log10(t_), np.log10(s))                           # noqa: E731
        for k in range(1, 5):
            g.add(Line(Q(k, -1.15), Q(k, .3), color=GREY_D, stroke_width=4))
        for v in (0, -1):
            g.add(Line(Q(0, v), Q(4, v), color=GREY_D, stroke_width=4))
        for k, s in enumerate(("1 s", "10 s", "100 s", "1000 s")):
            g.add(txt(s, 32, GREY_B).move_to(Q(k, -1.15) + .4 * DOWN))
        g.add(txt("1", 34, GREY_B).move_to(Q(0, 0) + .4 * LEFT), txt("0.1", 34, GREY_B).move_to(Q(0, -1) + .5 * LEFT))
        g[1].become(Line(Q(0, -1.15), Q(4, -1.15), color=GREY_B, stroke_width=4))
        return g, P

    def allan(self, P, a=0, b=None):
        return VGroup(*[Dot(P(u, v), radius=.085, color=EST) for u, v in zip(TAUS[a:b], ADEV[a:b])], VMobject(color=EST, stroke_width=6).set_points_as_corners([P(u, v) for u, v in zip(TAUS[a:b], ADEV[a:b])]))

    LOW = int(ADEV.argmin())

    def p_curve_2(self, t):
        g, P = self.paper()
        self.show([], rt=.2)
        t.at("blocks of one second", FadeIn(T("1 s, 2 s, 5 s, 10 s, ... 5400 s", 0, 2.55, 42, EST)))
        t.at("a special paper", FadeIn(g))
        t.at("Each step to the right", FadeIn(T("→ 10 × longer", 4.7, -1.0, 40)))
        t.at("Each step up", FadeIn(T("↑ 10 × larger", 4.7, .2, 40)))

    def p_curve_3(self, t):
        g, P = self.paper()
        self.show([FadeIn(g)], rt=.4)
        t.at("what do you expect", FadeIn(T("?", -.8, .2, 130, EST)))
        t.at("average longer", FadeIn(T("longer: better?", 4.8, 1.0, 36, EST)))

    def p_curve_4(self, t):
        g, P = self.paper()
        self.show([FadeIn(g)], rt=.4)
        t.at("the noise rules", Create(self.allan(P, 0, self.LOW)), rt=1.6)
        t.at("minus one half", FadeIn(T("slope −1/2", 4.7, 1.6, 46, NOISE)))
        t.at("One hundred times longer", FadeIn(DashedLine(P(1, 1), P(100, .1), color=NOISE, stroke_width=6)), FadeIn(T("100 × longer:", 4.7, .4, 38)), FadeIn(T("10 × smaller", 4.7, -.2, 38)))

    def p_curve_5(self, t):
        g, P = self.paper()
        self.show([FadeIn(g), FadeIn(self.allan(P, 0, self.LOW + 1))], rt=.4)
        t.at("it turns around", Create(self.allan(P, self.LOW)), rt=1.6)
        t.at("plus one half", FadeIn(T("slope +1/2", 4.7, .9, 46, BIAS)))

    def p_curve_6(self, t):
        g, P = self.paper()
        self.show([FadeIn(g), FadeIn(self.allan(P))], rt=.4)
        q = P(TAUS[self.LOW], ADEV[self.LOW])
        t.at("there's a valley", FadeIn(Circle(.42, color=GREEN, stroke_width=7).move_to(q)))
        t.at("about eighty seconds", FadeIn(T("80 s", q[0], q[1] + .95, 48, GREEN)))
        t.at("Shorter, and you", FadeIn(T("noise", -3.0, -1.1, 40, NOISE)))
        t.at("Longer, and the bias", FadeIn(T("bias", 1.9, -1.1, 40, BIAS)))
        t.at("zero point one five", FadeIn(T("0.15° per hour", 4.9, 1.0, 38, GREEN)))

    def p_curve_7(self, t):
        g, P = self.paper()
        self.show([FadeIn(g), FadeIn(self.allan(P))], rt=.4)
        q = P(TAUS[self.LOW], .5)[0]
        t.at("The noise is on the left", FadeIn(Rectangle(width=q + 4.6, height=4.3, stroke_width=0, fill_color=NOISE, fill_opacity=.2).move_to([(q - 4.6) / 2, .15, 0])), FadeIn(T("noise", -2.4, 1.0, 46, NOISE).move_to([-1.0, 1.4, 0])))
        t.at("the wandering is on the right", FadeIn(Rectangle(width=3.0 - q, height=4.3, stroke_width=0, fill_color=BIAS, fill_opacity=.2).move_to([(q + 3.0) / 2, .15, 0])), FadeIn(T("wandering", 1.4, -1.35, 42, BIAS)))

    def p_curve_8(self, t):
        g, P = self.paper()
        self.show([FadeIn(g), FadeIn(self.allan(P))], rt=.4)
        t.at("go to one second", FadeIn(Circle(.3, color=NOISE, stroke_width=7).move_to(P(1, 1))))
        t.at("The value there is N", FadeIn(tex(r"N = \sigma_v", size=80, color=NOISE).move_to([4.8, 1.2, 0])))
        t.at("it's one point zero", FadeIn(T("here: 1.0", 4.8, 0, 46, NOISE)))

    def p_curve_9(self, t):
        g, P = self.paper()
        self.show([FadeIn(g), FadeIn(self.allan(P))], rt=.4)
        t.at("we call it K", FadeIn(tex(r"K = \sigma_u", size=80, color=BIAS).move_to([4.8, 1.2, 0])))
        t.at("on the rising line", FadeIn(self.allan(P, self.LOW + 4).copy().set_color(BIAS)))
        t.at("a special place", FadeIn(T("read it where?", 4.85, -.1, 36, EST)))
        t.at("your own derivation", FadeIn(T("derivation D4", 4.9, -.9, 36, GREY_A)))

    def p_curve_10(self, t):
        self.show([], rt=.2)
        u = np.linspace(-3.4, 3.4, 90)
        v = np.log10(10 ** -u + 14 + 10 ** u)
        t.at("a flat piece", FadeIn(VMobject(color=EST, stroke_width=9).set_points_as_corners([[1.5 * a, 1.25 * (b - v.min()) - .8, 0] for a, b in zip(u, v)])))
        t.at("called flicker noise", FadeIn(T("flicker noise: flat", 0, -1.6, 50, GREEN)))
        t.at("richer than the model", FadeIn(T("not in our simple model", 0, -2.5, 42, GREY_A)))

    def p_curve_11(self, t):
        self.show([], rt=.2)
        t.at("They go into Q", FadeIn(VGroup(*self.flow([["$\\sigma_v,\\ \\sigma_u"], ["$\\mathbf Q"], ["filter"]], 1.2, [NOISE, EST, WHITE], w=3.0, size=46))))
        t.at("only a start", FadeIn(T("a start, not the end", 0, -.8, 48)))
        t.at("that's called tuning", FadeIn(T("test with real data: tuning", 0, -2.0, 48, EST)))

    def p_curve_12(self, t):
        g, P = self.paper()
        self.show([FadeIn(g), FadeIn(self.allan(P))], rt=.4)
        t.at("Falling means noise", FadeIn(T("noise", -3.0, -1.1, 44, NOISE)))
        t.at("Rising means", FadeIn(T("bias", 2.0, -1.1, 44, BIAS)))
        t.at("The valley is the best", FadeIn(Circle(.42, color=GREEN, stroke_width=7).move_to(P(TAUS[self.LOW], ADEV[self.LOW]))), FadeIn(T("best time", 4.6, 1.0, 44, GREEN)))

    # ============================================================ 7 - floor
    def spring(self, a, b, n=6, w=.28):
        a, b = pic(a), pic(b)
        pts = [a] + [a + (b - a) * (k + .5) / n + (w if k % 2 else -w) * RIGHT for k in range(n)] + [b]
        return VMobject(color=WHITE, stroke_width=6).set_points_as_corners(pts)

    def cell(self, at, squash, k=1.0):
        """A mass on a spring in a box: the accelerometer."""
        x, y = at
        return VGroup(Square(2.6 * k, color=WHITE, stroke_width=6).move_to([x, y, 0]), self.spring((x, y - 1.3 * k), (x, y + (.35 - squash) * k)), Square(.75 * k, color=EST, fill_color=EST, fill_opacity=.9, stroke_width=0).move_to([x, y + (.72 - squash) * k, 0]))

    def phone(self, at, deg=0.0, k=1.0):
        return VGroup(RoundedRectangle(width=1.5 * k, height=2.8 * k, corner_radius=.2, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5), Rectangle(width=1.2 * k, height=2.2 * k, stroke_width=0, fill_color="#2b4a66", fill_opacity=1)).rotate(np.radians(deg)).move_to(pic(at))

    def p_floor_1(self, t):
        self.show([FadeIn(p := self.phone((-2.8, 0), 0, 1.3))], rt=.4)
        t.at("If you turn it", p.animate.rotate(PI / 2))
        t.at("the accelerometer", FadeIn(T("accelerometer", 3.0, .6, 54, EST)), FadeIn(T("knows where down is", 3.0, -.4, 40)))

    def p_floor_2(self, t):
        self.show([FadeIn(self.phone((-3.0, -.9), 90, 1.0)), FadeIn(Line([-6, -1.68, 0], [0, -1.68, 0], color=GREY_B, stroke_width=8))], rt=.4)
        t.at("its acceleration is zero", FadeIn(T("speed 0, acceleration 0", 3.0, 1.0, 44)))
        t.at("What does the accelerometer", FadeIn(T("accelerometer: ?", 3.0, -.4, 50, EST)))

    def p_floor_3(self, t):
        self.show([FadeIn(self.cell((-3.4, .1), .55)), FadeIn(Line([-6, -1.25, 0], [-.8, -1.25, 0], color=GREY_B, stroke_width=8))], rt=.4)
        t.at("nine point eight one", FadeIn(T("9.81 m/s², up", 3.2, 1.7, 56, EST)))
        t.at("The table holds", FadeIn(arrow2([-1.6, -1.2, 0], [-1.6, .9, 0], GREEN, sw=10)))
        t.at("It doesn't feel gravity", FadeIn(T("not gravity", 3.2, .2, 48, RED)))
        t.at("It feels the floor", FadeIn(T("the floor", 3.2, -.8, 56, GREEN)))

    def p_floor_4(self, t):
        c = self.cell((-3.4, 1.0), 0)
        self.show([FadeIn(c)], rt=.4)
        t.at("the phone fall", c.animate.shift(2.4 * DOWN), FadeIn(arrow2([-5.6, 1.6, 0], [-5.6, -1.6, 0], RED, sw=9)), rt=1.4)
        t.at("says zero", FadeIn(T("0", 3.0, 1.0, 100, EST)))
        t.at("An astronaut", FadeIn(T("free fall, weightless", 3.0, -.6, 46)))

    def p_floor_5(self, t):
        self.show([FadeIn(self.cell((-5.2, 1.0), .55, .7))], rt=.4)
        t.at("the specific force", FadeIn(T("specific force", 0, 2.2, 48, EST)))
        t.at("minus gravity", FadeIn(tex(r"\mathbf a - \mathbf g", size=96).move_to([0, 1.0, 0])))
        t.at("the attitude matrix", FadeIn(tex(r"\mathbf f_B = \mathbf A\,(\mathbf a - \mathbf g)", size=100, color=EST).move_to([0, -.5, 0])))
        t.at("Check it with the table", FadeIn(tex(r"\mathbf a = 0:\quad \mathbf f_B = -\mathbf A\,\mathbf g\ \ \text{(up)}", size=72, color=GREEN).move_to([0, -2.1, 0])))

    def drone(self, at, deg=0.0, k=1.0):
        g = VGroup(Line([-1.5, 0, 0], [1.5, 0, 0], color=WHITE, stroke_width=9), RoundedRectangle(width=1.0, height=.45, corner_radius=.12, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4),
                   *[Line([s * 1.5, 0, 0], [s * 1.5, .3, 0], color=WHITE, stroke_width=7) for s in (-1, 1)], *[Line([s * 1.5 - .6, .32, 0], [s * 1.5 + .6, .32, 0], color=GREY_B, stroke_width=8) for s in (-1, 1)])
        return g.scale(k, about_point=ORIGIN).rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))

    def p_floor_6(self, t):
        self.show([FadeIn(self.drone((-3.0, -.6), 0, 1.3))], rt=.4)
        t.at("this arrow points up", FadeIn(arrow2([-3.0, -.2, 0], [-3.0, 2.2, 0], EST, sw=11)))
        t.at("the roll and the pitch", FadeIn(T("roll", 3.2, 1.0, 56, GREEN)), FadeIn(T("pitch", 3.2, 0, 56, GREEN)))

    def p_floor_7(self, t):
        self.show([FadeIn(self.drone((-3.0, -.6), 0, 1.3)), FadeIn(arrow2([-3.0, -.2, 0], [-3.0, 2.2, 0], EST, sw=11))], rt=.4)
        t.at("And the yaw", FadeIn(T("yaw?", 3.2, .6, 72, RED)))
        t.at("I turn it", FadeIn(CurvedArrow(np.array([-4.2, 1.5, 0]), np.array([-1.8, 1.5, 0]), angle=1.6, color=RED, stroke_width=8)))

    def p_floor_8(self, t):
        self.show([FadeIn(self.drone((-3.0, -.6), 0, 1.3)), FadeIn(arrow2([-3.0, -.2, 0], [-3.0, 2.2, 0], EST, sw=11)), FadeIn(CurvedArrow(np.array([-4.2, 1.5, 0]), np.array([-1.8, 1.5, 0]), angle=1.6, color=RED, stroke_width=8))], rt=.4)
        t.at("Nothing at all", FadeIn(T("nothing changes", 3.2, 1.6, 50)))
        t.at("two of the three angles", FadeIn(T("1 arrow: 2 of 3 angles", 3.2, .3, 44, GREEN)))
        t.at("a blind spot", FadeIn(T("yaw: a blind spot", 3.2, -1.0, 48, RED)))

    def p_floor_9(self, t):
        self.show([FadeIn(self.drone((-3.0, -1.0), -14, 1.2))], rt=.4)
        t.at("isn't straight up", FadeIn(DashedLine([-3.0, -.6, 0], [-3.0, 2.2, 0], color=GREY_B, stroke_width=5)), FadeIn(arrow2([-3.0, -.6, 0], [-2.1, 2.3, 0], RED, sw=11)))
        t.at("as extra noise", FadeIn(T("simple filters: extra noise", 3.2, 1.6, 40)))
        t.at("a small check", FadeIn(tex(r"|\mathbf f| \approx 9.81\,?", size=76, color=EST).move_to([3.2, .2, 0])))
        t.at("we trust it less", FadeIn(T("if not: trust it less", 3.2, -1.2, 44, EST)))

    def p_floor_10(self, t):
        o = np.array([-3.4, -2.4, 0])
        k = .46
        self.show([FadeIn(arrow2(o, o + 9.81 * k * UP, GREY_B, sw=8)), FadeIn(T("9.81", -4.2, 0, 44))], rt=.4)
        t.at("three metres per second", FadeIn(arrow2(o + 9.81 * k * UP, o + 9.81 * k * UP + 3 * k * RIGHT, WHITE, sw=8)), FadeIn(T("3", -2.7, 2.45, 40)))
        t.at("seventeen degrees", FadeIn(arrow2(o, o + k * np.array([3, 9.81, 0]), RED, sw=11)), FadeIn(T("17° off", 3.0, 1.0, 60, RED)))
        t.at("ten point two six", FadeIn(T("length: 10.26, not 9.81", 3.0, -.4, 44)))

    def p_floor_11(self, t):
        self.show([], rt=.2)
        t.at("feels the floor", FadeIn(T("it feels the floor, not gravity", 0, 1.6, 50, EST)))
        t.at("roll and pitch", FadeIn(T("calm: roll and pitch", 0, .2, 50, GREEN)))
        t.at("never gives you yaw", FadeIn(T("never yaw", 0, -1.2, 50, RED)))

    # ============================================================ 8 - north
    def p_north_1(self, t):
        self.show([FadeIn(self.globe((-3.2, -.1), 1.9, land=True))], rt=.4)
        ln = VGroup(*[Arc(radius=r, start_angle=a, angle=b, arc_center=[-3.2 + s * c, -.1, 0], color=IRON, stroke_width=5) for s in (1, -1) for r, c, a, b in ((1.9, 1.4, -2.2 if s > 0 else PI - 2.2, 4.4), (1.3, 1.35, -1.9 if s > 0 else PI - 1.9, 3.8))])
        ln.audit_ok = True
        t.at("The magnetic field", FadeIn(ln))
        t.at("A magnetometer", FadeIn(T("magnetometer", 3.4, .9, 50, IRON)))
        t.at("you can compare", FadeIn(T("compare with a map", 3.4, -.2, 42)))

    def p_north_2(self, t):
        self.show([], rt=.2)
        t.at("The field of the earth", FadeIn(T("the earth", -4.2, 1.2, 48, CLOUD)))
        t.at("the field of the motors", FadeIn(T("+ the motors", 0, 1.2, 48, IRON)))
        t.at("a steel screw", FadeIn(T("+ a screw", 4.2, 1.2, 48, IRON)))
        t.at("adds them all up", FadeIn(tex(r"\mathbf m_B = \mathbf A\,\mathbf m + \mathbf b + \text{noise}", size=92).move_to([0, -1.2, 0])))

    def top(self, o, deg, k=1.0):
        """The drone from above with its screw and the field of the screw."""
        o = pic(o)
        u = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg)), 0])
        g = VGroup(*[Line(o - 1.0 * k * w, o + 1.0 * k * w, color=WHITE, stroke_width=8) for w in (u + np.array([-u[1], u[0], 0]), u - np.array([-u[1], u[0], 0]))], Circle(.35 * k, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to(o))
        return g.add(arrow2(o, o + 1.5 * k * u, IRON, sw=10))

    def p_north_3(self, t):
        self.show([FadeIn(self.top((-4.3, .5), 90))], rt=.4)
        t.at("the screw turns with it", FadeIn(self.top((0, .5), 45)), FadeIn(self.top((4.3, .5), 0)))
        t.at("a bias again", FadeIn(T("in the drone's axes: always the same", 0, -1.5, 44, IRON)))
        t.at("hard iron", FadeIn(T("hard iron", 0, -2.5, 54, IRON)))

    def p_north_4(self, t):
        self.show([], rt=.2)
        t.at("How could you find it", FadeIn(T("How do you find the bias?", 0, .3, 56, EST)))

    def p_north_5(self, t):
        o = np.array([-2.6, -.2, 0])
        a = np.linspace(0, TAU, 28, endpoint=False)
        rng = np.random.default_rng(3)
        ring = lambda c, col: VGroup(*[Dot(c + (1.75 + .06 * r) * np.array([np.cos(q), np.sin(q), 0]), radius=.075, color=col) for q, r in zip(a, rng.normal(size=28))])   # noqa: E731
        b = np.array([.95, .6, 0])
        ax = VGroup(arrow2(o - [2.6, 0, 0], o + [3.2, 0, 0], GREY_B, sw=4), arrow2(o - [0, 2.4, 0], o + [0, 2.7, 0], GREY_B, sw=4))
        self.show([FadeIn(ax)], rt=.4)
        t.at("a circle around zero", FadeIn(ring(o, CLOUD)))
        t.at("pushed to the side", FadeIn(ring(o + b, IRON)))
        t.at("the middle of the circle", FadeIn(arrow2(o, o + b, IRON, sw=10)), FadeIn(T("the bias", 4.0, 1.0, 50, IRON)))
        t.at("Subtract it", FadeIn(T("subtract it", 4.0, -.2, 46, GREEN)))

    def p_north_6(self, t):
        self.show([], rt=.2)
        t.at("the field of a motor", FadeIn(T("motors: change with the current", 0, 1.9, 44, IRON)))
        t.at("on a long arm", FadeIn(sat((-3.4, -.2, 0), 1.6)), FadeIn(Line([-3.4, -.2, 0], [1.4, -.2, 0], color=GREY_B, stroke_width=6)), FadeIn(Square(.35, color=IRON, fill_color=IRON, fill_opacity=1).move_to([1.5, -.2, 0])), FadeIn(T("on an arm", 3.6, -.2, 42)))
        t.at("a weak witness", FadeIn(T("indoors: a weak witness", 0, -2.2, 46, RED)))

    def p_north_7(self, t):
        self.show([], rt=.2)
        t.at("your own vehicle", FadeIn(T("the earth + your own vehicle", 0, 1.1, 52, IRON)))
        t.at("calibrate first", FadeIn(T("calibrate first, then use it", 0, -.5, 52, GREEN)))

    # ============================================================ 9 - stars
    def sky(self, seed=6, n=16, w=4.4, at=(-3.4, -.1)):
        rng = np.random.default_rng(seed)
        p = rng.uniform(-.44, .44, (n, 2)) * w
        return p, VGroup(Square(w, color=WHITE, stroke_width=6, fill_color="#05070d", fill_opacity=1).move_to(pic(at)))

    def p_stars_1(self, t):
        p, f = self.sky()
        o = np.array([-3.4, -.1, 0])
        d = VGroup(*[Dot(o + np.array([*q, 0]), radius=r, color=WHITE) for q, r in zip(p, np.random.default_rng(1).uniform(.04, .1, 16))])
        self.show([], rt=.2)
        t.at("a digital camera", FadeIn(f), FadeIn(T("star tracker", 3.0, 1.9, 52, EST)))
        t.at("finds the stars", FadeIn(d), *[FadeIn(Square(.34, color=GREEN, stroke_width=4).move_to(m)) for m in d[:6]])
        t.at("with a catalogue", FadeIn(T("+ catalogue", 3.0, .7, 44)))
        t.at("the full attitude", FadeIn(T("= the full attitude", 3.0, -.5, 48, GREEN)))

    def p_stars_2(self, t):
        self.show([], rt=.2)
        t.at("a few arcseconds", FadeIn(T("a few arcseconds", 0, 1.9, 56, EST)))
        t.at("is a coin", FadeIn(Circle(.3, color=EST, fill_color=EST, fill_opacity=.8).move_to([4.6, .2, 0])), FadeIn(Line([-5, .2, 0], [4.3, .2, 0], color=GREY_B, stroke_width=4)), FadeIn(T("a coin, 4 km away", 0, -.4, 44)))
        t.at("a finished quaternion", FadeIn(tex(r"\mathbf q", size=100, color=GREEN).move_to([0, -2.0, 0])))

    def cam(self):
        g = VGroup(Rectangle(width=1.6, height=1.2, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5).move_to([-4.6, 0, 0]), Polygon([-3.8, .3, 0], [-3.2, .65, 0], [-3.2, -.65, 0], [-3.8, -.3, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5))
        return g, DashedLine([-3.0, 0, 0], [3.4, 0, 0], color=EST, stroke_width=6)

    def p_stars_3(self, t):
        c, l = self.cam()
        self.show([FadeIn(c)], rt=.4)
        t.at("the boresight", FadeIn(l), FadeIn(T("boresight", 4.8, 0, 42, EST)))
        t.at("Across this line", FadeIn(CurvedArrow(np.array([2.0, -.9, 0]), np.array([2.0, .9, 0]), angle=.7, color=GREEN, stroke_width=8)), FadeIn(T("excellent", 2.4, 1.5, 42, GREEN)))
        t.at("Around this line", FadeIn(Arc(radius=.75, start_angle=.5, angle=5.2, arc_center=[-.9, 0, 0], color=RED, stroke_width=8).add_tip(tip_length=.25).stretch(.45, 0)), FadeIn(T("much worse", -.9, -1.5, 42, RED)))

    def p_stars_4(self, t):
        self.show([], rt=.2)
        t.at("worse in one direction", FadeIn(T("Why worse in one direction?", 0, .3, 56, EST)))

    def pair(self, x, move):
        p, f = self.sky(9, 14, 3.9, (x, .2))
        o = np.array([x, .2, 0])
        g = VGroup(f)
        for q in p:
            a = np.array([*(.86 * q), 0])
            g.add(Dot(o + a, radius=.05, color=GREY_B))
            b = move(a)
            g.add(Line(o + a, o + b, color=MEAS, stroke_width=6), Dot(o + b, radius=.07, color=WHITE))
        g.audit_ok = True
        return g

    def p_stars_5(self, t):
        self.show([], rt=.2)
        t.at("tilt the camera", FadeIn(self.pair(-3.3, lambda a: a + np.array([.25, .14, 0]))), FadeIn(T("tilt: all move", -3.3, -2.35, 42, GREEN)))
        c, s = np.cos(.16), np.sin(.16)
        t.at("Now turn the camera", FadeIn(self.pair(3.3, lambda a: np.array([c * a[0] - s * a[1], s * a[0] + c * a[1], 0]))), FadeIn(T("turn: the middle stays", 3.3, -2.35, 42, RED)))

    def p_stars_6(self, t):
        o = np.array([-5.2, -1.2, 0])
        a = .3
        u = np.array([np.cos(a), np.sin(a), 0])
        self.show([FadeIn(Line(o, o + 4.6 * RIGHT, color=GREY_B, stroke_width=8)), FadeIn(Dot(o, radius=.16, color=WHITE))], rt=.4)
        t.at("like a door", FadeIn(Line(o, o + 4.6 * u, color=WHITE, stroke_width=8)))
        t.at("far from the hinge", Create(Arc(radius=4.2, start_angle=0, angle=a, arc_center=o, color=GREEN, stroke_width=11)))
        t.at("close to the hinge", Create(Arc(radius=.7, start_angle=0, angle=a, arc_center=o, color=RED, stroke_width=11)))
        t.at("ten by ten degrees", FadeIn(T("camera: 10° × 10°", 3.2, 1.4, 44)))
        t.at("fourteen times less precise", FadeIn(T("14 × less precise", 3.2, 0, 48, RED)), FadeIn(T("around the boresight", 3.2, -.75, 38)))

    def p_stars_7(self, t):
        self.show([], rt=.2)
        t.at("The measured quaternion", FadeIn(tex(r"\mathbf q_{\text{meas}} = \delta\mathbf q \otimes \mathbf q_{\text{true}}", size=96).move_to([0, 1.6, 0])))
        t.at("in the axes of the camera", FadeIn(T("in the axes of the camera", 0, .2, 46, EST)))
        for k, (h_, c) in enumerate(((.35, GREEN), (.35, GREEN), (1.9, RED))):
            t.at("two small ones" if k < 2 else "a large one", FadeIn(Rectangle(width=1.1, height=h_, stroke_width=0, fill_color=c, fill_opacity=.9).move_to([-1.8 + 1.8 * k, -2.7 + h_ / 2, 0])), rt=.5)

    def p_stars_8(self, t):
        self.show([], rt=.2)
        t.at("on the other side", FadeIn(tex(r"\delta\mathbf q \otimes \mathbf q \;\ne\; \mathbf q \otimes \delta\mathbf q", size=100).move_to([0, 1.3, 0])))
        t.at("fixed in the sky", FadeIn(T("left: the camera's axes", -3.4, -.5, 42, GREEN)), FadeIn(T("right: the sky's axes", 3.4, -.5, 42, RED)))
        t.at("So always test that", FadeIn(T("the numbers look fine: test it", 0, -2.0, 46, EST)))

    def p_stars_9(self, t):
        c, l = self.cam()
        self.show([FadeIn(VGroup(c, l).shift(.6 * UP))], rt=.4)
        t.at("everything at once", FadeIn(T("everything, but not equally well", 0, 2.3, 44)))
        t.at("The weak direction", FadeIn(Arc(radius=.75, start_angle=.5, angle=5.2, arc_center=[-.5, .6, 0], color=RED, stroke_width=8).add_tip(tip_length=.25).stretch(.45, 0)), FadeIn(T("weak: around the line of sight", 0, -1.3, 46, RED)))
        t.at("it turns with the camera", FadeIn(T("it turns with the camera", 0, -2.3, 44)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.model(110).move_to([0, 1.2, 0]))], rt=.4)
        t.at("makes the angle walk", FadeIn(T("noise: walks", 3.4, -1.0, 48, NOISE)))
        t.at("The bias makes it run", FadeIn(T("bias: runs, and wanders", -2.6, -1.0, 48, BIAS)))

    def p_recap_2(self, t):
        g, P = self.paper()
        self.show([FadeIn(g)], rt=.4)
        t.at("Cut the record", Create(self.allan(P)), rt=1.4)
        t.at("The falling side", FadeIn(T("noise", -3.0, -1.1, 44, NOISE)))
        t.at("the rising side", FadeIn(T("bias", 2.0, -1.1, 44, BIAS)))
        t.at("the valley", FadeIn(Circle(.42, color=GREEN, stroke_width=7).move_to(P(TAUS[self.LOW], ADEV[self.LOW]))))

    def p_recap_3(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The accelerometer", "accelerometer: the floor, no yaw", EST), ("The magnetometer", "magnetometer: the earth and your screws", IRON), ("the star tracker", "star tracker: all, weak around its axis", GREEN)], 0, 1.4, 1.3, 46)

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("you build all these sensors", FadeIn(T("build the sensors in code", 0, 1.5, 50)))
        t.at("lie on the table", FadeIn(self.chip((-3.6, -1.0), 1.0)), FadeIn(T("one hour on the table", 1.8, -.6, 44, EST)))
        t.at("the sensor of the drone", FadeIn(T("your own data from module 4", 2.2, -1.6, 40, GREEN)))

    def p_recap_5(self, t):
        o = np.array([-3.0, -1.2, 0])
        self.show([FadeIn(Dot(o, radius=.15))], rt=.4)
        for cue, a, c in (("The accelerometer", 95, EST), ("The magnetometer", 30, IRON), ("Every star", 140, WHITE)):
            q = np.radians(a)
            t.at(cue, FadeIn(arrow2(o, o + 3.2 * np.array([np.cos(q), np.sin(q), 0]), c, sw=10)))
        t.at("Which attitude", FadeIn(T("Which attitude", 3.6, .6, 48, GREEN)), FadeIn(T("fits all of them best?", 3.6, -.1, 42, GREEN)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        t.at("nineteen sixty five", FadeIn(T("1965", 0, 1.4, 90, EST)))
        t.at("Grace Wahba", FadeIn(T("Grace Wahba", 0, -.2, 60)))
        t.at("in the next lecture", FadeIn(T("lecture 3: Wahba's problem", 0, -1.7, 46, GREEN)))
