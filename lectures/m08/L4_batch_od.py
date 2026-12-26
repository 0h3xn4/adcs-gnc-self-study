"""m08.L4 - Batch orbit determination: the pictures.

The words are in L4_batch_od.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here or in gnclab-sources, and asserted.

Examiner rule: no element of the gravity gradient G (D5) and none of H with the wave (D6), and no page of the book that
prints them on screen. No range rate from given vectors, no product of two transition matrices and no weighted mean of
two sensors (drill). Not which direction is weakest with one station (the prediction in the project), and no answer to the
three questions at the end of the lesson. This file holds no implementation of the course functions: the passes come from
the plain geometry of a circle, the results of the fits stand here as numbers.
Sources: L4_batch_od.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *
from gnclab.lecture_orbits import MU, RE, Conic, On, sat

PLACE, VEL, SIGHT, STN, FAR, PHI = "#7fc4ff", GREEN, "#ff9e64", "#c792ea", GREY_B, "#f78fb3"
D = PI / 180

# the car: 30 m and 25 m/s, a laser with 6 m of noise, 13 measurements in one minute
TC_ = np.arange(0, 61, 5.0)
ZC_ = 30 + 25 * TC_ + np.random.default_rng(12).normal(0, 6, 13)
TWO = (ZC_[1] - ZC_[0]) / 5
LINE = np.polyfit(TC_, ZC_, 1)[::-1]
assert f"{TWO:.1f}" == "26.3" and round(ZC_[0] + 60 * TWO - 1530) == 76
assert abs(LINE[1] - 25) < .15 and round(1530 - LINE[0] - 60 * LINE[1]) == 4
GUESS_ = ZC_ - 20 * TC_                                                                     # against the guess 0 m, 20 m/s
assert round(GUESS_[0]) == 30 and round(GUESS_[-1]) == 319

# the satellite: a circle 500 km up, 51.6 degrees, seen from one station at 48 degrees latitude
AO, INC, LAT, WE = RE + 500, 51.6 * D, 48 * D, 7.2921159e-5
PER = TAU * np.sqrt(AO ** 3 / MU)
assert f"{PER / 60:.1f}" == "94.6"


def geometry(s):
    """Place of the satellite and of the station (km) at the times s."""
    u, w = TAU * np.asarray(s) / PER, WE * np.asarray(s)
    return AO * np.stack([np.cos(u), np.sin(u) * np.cos(INC), np.sin(u) * np.sin(INC)], -1), RE * np.stack([np.cos(LAT) * np.cos(w), np.cos(LAT) * np.sin(w), 0 * w + np.sin(LAT)], -1)


SEC = np.arange(0, 12 * 3600 + 1, 30.0)
_a, _b = geometry(SEC)
_d = _a - _b
UP_ = np.where(np.sum(_d * _b, 1) / np.linalg.norm(_d, axis=1) / RE > np.sin(10 * D))[0]    # more than 10 degrees above the horizon
PASS = np.split(UP_, np.where(np.diff(UP_) > 1)[0] + 1)
assert len(PASS) == 6 and len(UP_) == 75 and len(PASS[0]) == 7
assert [SEC[p[-1]] - SEC[p[0]] for p in PASS] == [180, 420, 420, 420, 420, 210]
SP = np.arange(SEC[PASS[2][0]], SEC[PASS[2][-1]] + 1, 5.0)
RANGE = np.linalg.norm(np.subtract(*geometry(SP)), axis=1)
RATE = np.gradient(RANGE, 5.0, edge_order=2)
assert 1630 < RANGE[0] < 1640 and 590 < RANGE.min() < 600 and round(RATE[0], 1) == -6.5 and round(RATE[-1], 1) == 6.4
assert 310 < WE * RE * np.cos(LAT) * 1000 < 312

# the second satellite starts 100 m further outside, with the same velocity
V0 = np.sqrt(MU / AO)
NEAR = Conic.apsis(AO + .1, V0)


def gap(s):
    q = NEAR.nu(s / NEAR.T)
    return 1000 * np.linalg.norm(NEAR.pos(q) - AO * np.array([np.cos(TAU * s / PER), np.sin(TAU * s / PER), 0]))


SG = np.linspace(0, PER, 97)
GAP = np.array([gap(s) for s in SG])
assert abs(GAP[0] - 100) < .01 and f"{GAP[-1]:.0f}" == "1888"

# results of the fits, computed in gnclab-sources (verification/m08/lectures_v7_check.py)
RMS = (12131, 2408, 2033, 34.0, 2.08, .99, .99)
OFF = (2.69, 48.9, 1.72, 1.40, .004, .004)                                                  # km: how far the start is from the truth
AWAY = (5.7e4, 5.1e5, 3.4e7, 5.9e10)
SIGMA = (3.9, 4.9, 7.9)
AFTER = (None, 111, 57, 28, 11, 10)                                                         # m, after 1 to 6 passes
NEES = (14, 47, 103, 143, 143, 132, 115, 80, 53, 46, 33, 29, 18, 14, 14, 5, 3, 2, 1, 1)
RES1 = (-0.4, 1.9, -1.4, -0.4, -1.3, 0.5, 0.6, -1.4, -1.8, -0.2, -0.5, 0.6, 1.7, 0.2, 1.0, -0.1, -1.3, 0.3, 1.0, -0.7, 0.8, -0.7, -0.8,
        -0.2, 2.1, -0.2, -0.9, 0.1, -1.3, -0.3, 0.8, 1.0, -0.1, -1.1, -0.9, 2.0, -1.3, -0.3, -0.8, -1.6, -0.9, 0.9, -1.0, -0.6, -1.5,
        -0.8, -0.1, 1.2, 0.1, 0.4, -0.2, 1.0, 0.5, -0.4, -1.3, 0.2, 0.7, -0.1, 0.2, 0.5, 1.6, 0.0, 2.1, 0.5, 1.6, 0.0, 0.2, 0.7, -0.8,
        -0.2, -1.1, 1.0, -0.0, -0.9, -0.1)
RES3 = (-2.0, -4.6, 3.7, 1.5, -1.1, -6.1, -0.2, 2.6, -1.9, -1.4, -1.0, -4.4, -0.1, 2.7, 2.5, 1.8, -5.5, -4.4, -0.0, 0.2, -0.1, -0.7, -2.9,
        -2.2, -3.4, -0.7, -0.5, -2.0, 3.5, 0.4, 1.7, -3.7, 1.1, -2.2, 0.5, 0.3, -4.6, -3.1, 1.4, -0.4, 3.0, 2.1, -0.8, -2.6, 2.3, 0.4,
        5.2, 3.8, -2.8, -2.3, 0.1, -0.1, -2.0, 1.1, -2.2, -0.4, 2.4, 4.3, 4.4, -0.1, -0.1, 3.7, -4.3, -2.5, 2.5, 0.9, 0.7, 1.6, 1.5, -3.5,
        1.2, -0.9, -2.6, -0.1, 2.1)
assert len(RES1) == len(RES3) == 75


def hills(x):
    """The valleys of the last lecture."""
    return (x * x - 1) ** 2 - .3 * x


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "car.6": "even the last number helps",
        "tiny.5": "a tool for small changes",
        "tiny.10": "where does the matrix come from?",
        "vote.11": "150 measurements",
        "again.5": "one number for the whole fit",
        "again.10": "and if the guess isn't good?",
        "trust.10": "the second check: a simulation",
        "recap.6": "and two satellites?",
    }

    # ============================================================ shared pictures
    G0, GR = np.array([-3.0, -6.6, 0]), 4.7

    def dish(self, at, k=1.0, turn=0.0):
        """A ground station."""
        g = VGroup(Line([0, 0, 0], [0, .55, 0], color=STN, stroke_width=9), Arc(.42, PI + .35, PI - .7, color=STN, stroke_width=10, arc_center=[0, .95, 0]), Dot([0, .85, 0], radius=.07, color=WHITE))
        return ok(g.scale(k, about_point=ORIGIN).rotate(turn, about_point=ORIGIN).shift(pic(at)))

    def ground(self, station=True):
        """The top of the Earth, a station and the way of the satellite over it."""
        g = VGroup(ok(Arc(self.GR, 48 * D, 84 * D, color=GROUND, stroke_width=9, arc_center=self.G0)))
        if station:
            g.add(self.dish(self.G0 + [0, self.GR, 0], .9))
        return g

    def way(self, a):
        """Place above the ground, a from -1 to 1."""
        q = (90 - 31 * a) * D
        return self.G0 + (self.GR + 2.75) * np.array([np.cos(q), np.sin(q), 0])

    def mouth(self):
        return self.G0 + np.array([0, self.GR + .8, 0])

    def pair(self, o=(-3.0, -.55), R=1.95, gap_=.0):
        o = pic(o)
        return VGroup(self.globe(o[:2], R * RE / AO * .86), ok(Circle(R, color=FAR, stroke_width=5).move_to(o)))

    def phi_table(self, o, k=.52):
        g = VGroup(*[Rectangle(width=k, height=k, color=GREY_B, stroke_width=2, fill_color=PHI if (i + 3) % 6 == j or i == j else "#1d2636", fill_opacity=.18).move_to([o[0] + (j - 2.5) * k, o[1] + (2.5 - i) * k, 0]) for i in range(6) for j in range(6)])
        return ok(g)

    def ladder(self, vals, unit_, xr, lo, hi, names, color, o=(-5.4, -2.2), w=7.4, h=4.2, yname=None):
        """Dots on a logarithmic scale."""
        g, P = self.chart(o, w, h, xr, (lo, hi))
        for v, s in names:
            g.add(txt(s, 30, GREY_B).move_to(P(xr[0], v) + [-.55, 0, 0]))
        if yname:
            g.add(txt(yname, 32, GREY_B).move_to([o[0], o[1] + h + .3, 0], aligned_edge=LEFT))
        d = [ok(Dot(P(i, np.log10(v)), radius=.15, color=color)) for i, v in enumerate(vals)]
        return g, P, d

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.ground())], rt=.4)
        s = ok(sat(self.way(-.9), 2, .5))
        t.at("flies over Hawaii", FadeIn(s), FadeIn(T("GEOS-3, January 1995", 3.4, 1.9, 42)))
        t.at("follows it and measures", self.go(s, lambda a: ok(VGroup(sat(self.way(-.9 + 1.3 * a), 2, .5 - a), DashedLine(self.mouth(), self.way(-.9 + 1.3 * a), color=SIGHT, stroke_width=5)))), rt=2.4)
        t.at("ten of these", FadeIn(T("10 measurements", 3.6, .6, 46, MEAS)))
        t.at("four hundred and seventy metres", FadeIn(T("about 470 m", 3.6, -.4, 56, RED)))

    def p_open_2(self, t):
        self.show([FadeIn(T("same satellite, two results", 0, 2.3, 38, GREY_A))], rt=.4)
        t.at("In a real experiment", FadeIn(self.card(["our calculation", "10 measurements", "simple models"], (-3.4, .3, 0), 5.0, 38, GREY_B)), FadeIn(T("470 m", -3.4, -1.9, 60, RED)))
        t.at("thirty to fifty", FadeIn(self.card(["the experiment", "30 to 50 in every pass", "precise models"], (3.3, .3, 0), 5.4, 38, EST)))
        t.at("about ten metres", FadeIn(T("about 10 m", 3.3, -1.9, 60, GREEN)))

    def p_open_3(self, t):
        rng = np.random.default_rng(4)
        self.show([], rt=.1)
        n = VGroup(*[self.mono(f"{q:.0f}", -4.0 + 1.35 * (i % 4) - .7, 1.6 - .75 * (i // 4), 36, CLOUD) for i, q in enumerate(rng.integers(700, 1900, 20))])
        t.at("just more of them", FadeIn(n))
        t.at("squeeze ten metres", FadeIn(arrow2([.6, .1, 0], [2.0, .1, 0], WHITE, sw=11, tip=.34)), FadeIn(T("10 m ?", 4.0, .1, 72, EST)))
        t.at("every one of them is wrong", FadeIn(T("every number is wrong", -2.6, -2.5, 44, RED)))

    def p_open_4(self, t):
        rng = np.random.default_rng(9)
        o = np.array([-3.0, -3.0, 0])
        a = np.linspace(36, 144, 170)
        p = [o + (4.0 + e) * np.array([np.cos(q * D), np.sin(q * D), 0]) for q, e in zip(a, rng.normal(0, .22, 170))]
        self.show([FadeIn(self.specks(p, CLOUD, .05))], rt=.4)
        t.at("explains all of them best", Create(ok(Arc(4.0, 32 * D, 116 * D, color=EST, stroke_width=9, arc_center=o))), rt=1.2)
        t.at("least squares", FadeIn(T("least squares", 3.9, 1.5, 54, EST)))
        t.at("is an orbit", FadeIn(T("for an orbit", 3.9, .5, 54)))

    def p_open_5(self, t):
        self.goals(t, ["What a station measures", "How a small error grows", "How all measurements vote", "Why we do it several times", "When you can trust the result"],
                   ["what a ground station measures", "how a small error", "how all measurements vote", "do it several times", "when you can trust"], "After this lecture", 42, .42)

    # ============================================================ 1 - car
    def roadside(self, x):
        y = -.2
        return ok(VGroup(Line([-6.3, y - .5, 0], [6.3, y - .5, 0], color=WHITE, stroke_width=5), Line([-6.3, y + .5, 0], [6.3, y + .5, 0], color=WHITE, stroke_width=5), self.car(x, y),
                         Line([-5.6, y, 0], [x - .55, y, 0], color=SIGHT, stroke_width=6), Dot([-5.8, y, 0], radius=.2, color=STN)))

    def p_car_1(self, t):
        g = self.roadside(-3.6)
        self.show([FadeIn(g)], rt=.4)
        t.at("with constant speed", self.go(g, lambda a: self.roadside(-3.6 + 8.2 * a)), rt=3.0)
        t.at("every five seconds", FadeIn(T("a distance every 5 s", 0, 1.6, 50, SIGHT)))
        t.at("typically six metres", FadeIn(T("noise: 6 m", 0, -2.0, 50, MEAS)))

    def p_car_2(self, t):
        self.show([FadeIn(self.roadside(1.2))], rt=.4)
        t.at("where the car was", FadeIn(T("place at the start: ?", 0, 1.9, 50, PLACE)))
        t.at("don't know its speed", FadeIn(T("speed: ?", 0, 1.1, 50, VEL)))
        t.at("at any time", FadeIn(T("2 numbers: then you know everything", 0, -2.0, 44)))

    def far(self, n=13):
        g, P = self.graph((0, 66), (0, 1700), (500, 1000, 1500), xname="time (s)", yname="distance (m)", o=(-5.3, -2.2), w=7.2, h=4.1)
        return g, P, [ok(Dot(P(a, b), radius=.12, color=MEAS)) for a, b in zip(TC_[:n], ZC_)]

    def p_car_3(self, t):
        g, P, d = self.far()
        self.show([FadeIn(g)], rt=.3)
        t.at("thirteen measurements", *[FadeIn(q) for q in d], FadeIn(T("13 measurements", 4.3, 1.5, 38, MEAS)))
        t.at("Two unknown numbers", FadeIn(T("2 unknowns", 4.3, .6, 42)))
        t.at("take the first two", *[q.animate.set_opacity(.2) for q in d[2:]], FadeIn(T("just the first 2?", 4.3, -.6, 40, EST)))

    def miss(self, both=False):
        g, P = self.graph((0, 66), (-20, 85), (0, 40, 80), xname="time (s)", yname="error of the place (m)", o=(-5.3, -2.0), w=7.2, h=3.9)
        a = self.curve(P, [0, 60], [ZC_[0] - 30, ZC_[0] - 30 + 60 * (TWO - 25)], RED, 9)
        b = self.curve(P, [0, 60], [LINE[0] - 30, LINE[0] - 30 + 60 * (LINE[1] - 25)], EST, 9)
        d = [ok(Dot(P(x, z - 30 - 25 * x), radius=.11, color=MEAS)) for x, z in zip(TC_, ZC_)]
        return g, P, ok(a), ok(b), d

    def p_car_4(self, t):
        g, P, a, b, d = self.miss()
        self.show([FadeIn(g), FadeIn(d[0]), FadeIn(d[1])], rt=.3)
        t.at("twenty six point three", FadeIn(T("from 2: 26.3 m/s", 4.4, 1.7, 38, RED)))
        t.at("The truth is", FadeIn(T("truth: 25 m/s", 4.4, 1.0, 38, GREEN)))
        t.at("seventy six metres", Create(a), FadeIn(T("76 m off", 4.4, -.2, 50, RED)), rt=1.2)

    def p_car_5(self, t):
        g, P, a, b, d = self.miss()
        self.show([FadeIn(g), FadeIn(a), *[FadeIn(q) for q in d[:2]]], rt=.2)
        t.at("take all thirteen", *[FadeIn(q) for q in d[2:]])
        t.at("fits best", Create(b), FadeIn(T("best line of 13", 4.4, 1.7, 40, EST)))
        t.at("one tenth of a metre", FadeIn(T("speed: 0.1 m/s off", 4.4, .8, 36, EST)))
        t.at("wrong by four metres", FadeIn(T("4 m off", 4.4, -.2, 50, EST)))

    def p_car_6(self, t):
        self.show([], rt=.1)
        t.at("even the last one", FadeIn(T("the last measurement, after 60 s:", 0, 1.9, 48, MEAS)))
        t.at("one metre further away", FadeIn(self.block("start: 1 m further", (-3.4, .4), PLACE, 5.8, 1.2, 42)))
        t.at("one metre larger", FadeIn(arrow2([-.2, .4, 0], [1.1, .4, 0], WHITE)), FadeIn(T("+ 1 m", 3.0, .4, 64, PLACE)))
        t.at("one metre per second faster", FadeIn(self.block("speed: 1 m/s faster", (-3.4, -1.4), VEL, 5.8, 1.2, 42)))
        t.at("sixty metres larger", FadeIn(arrow2([-.2, -1.4, 0], [1.1, -1.4, 0], WHITE)), FadeIn(T("+ 60 m", 3.0, -1.4, 64, VEL)))

    def rest(self):
        g, P = self.graph((0, 66), (0, 350), (100, 200, 300), xname="time (s)", yname="measured - guessed (m)", o=(-5.3, -2.0), w=7.2, h=3.9)
        return g, P, [ok(Dot(P(a, b), radius=.13, color=MEAS)) for a, b in zip(TC_, GUESS_)]

    def p_car_7(self, t):
        g, P, d = self.rest()
        self.show([FadeIn(g)], rt=.3)
        t.at("starts at zero", FadeIn(T("guess: 0 m", 4.4, 1.7, 42)))
        t.at("twenty metres per second", FadeIn(T("20 m/s", 4.4, 1.0, 42)))
        t.at("the first measurement is", FadeIn(d[0]))
        t.at("The last one is", *[FadeIn(q) for q in d[1:]])
        t.at("What was wrong", FadeIn(T("place or speed?", 4.4, -.5, 40, EST)))

    def p_car_8(self, t):
        g, P, d = self.rest()
        self.show([FadeIn(g), *[FadeIn(q) for q in d]], rt=.2)
        t.at("The thirty metres", FadeIn(ok(Circle(.3, color=PLACE, stroke_width=7).move_to(P(0, 30)))), FadeIn(T("at the start: place", 4.4, 1.2, 36, PLACE)))
        t.at("the difference grows", FadeIn(ok(self.curve(P, [0, 60], [32, 32 + 60 * 4.87], VEL, 8))), FadeIn(T("grows: speed", 4.4, .2, 42, VEL)))
        t.at("how to repair the guess", FadeIn(T("the pattern repairs", 4.4, -1.1, 34, EST)), FadeIn(T("the guess", 4.4, -1.65, 34, EST)))

    def p_car_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("You have a guess", "1 · a guess", WHITE), ("look at the differences", "2 · the differences", MEAS), ("which small change", "3 · which small change explains them?", EST), ("six unknown numbers", "orbit: 6 unknowns, same plan", PLACE)], 0, 1.5, 1.15, 50)

    # ============================================================ 2 - see
    def p_see_1(self, t):
        v = View(-20, 25).at(np.array([-3.0, -.4, 0]), 1.75)
        self.show([FadeIn(self.globe((-3.0, -.4), 1.75, v, land=True))], rt=.4)
        a = geometry(np.linspace(0, PER, 121))[0] / RE * 1.12
        t.at("five hundred kilometres high", FadeIn(ok(self.space_path(v, list(a), PLACE, 6, 1.0))), FadeIn(T("500 km high", 3.6, 1.5, 48, PLACE)))
        t.at("ninety five minutes", FadeIn(T("94.6 min per round", 3.6, .6, 44)))
        t.at("one single station", FadeIn(self.dish((3.6, -1.1), 1.0)), FadeIn(T("one station, 12 hours", 3.6, -1.7, 42, STN)))

    def p_see_2(self, t):
        x = lambda h: -5.8 + 11.6 * h / 12  # noqa: E731
        ax = VGroup(Line([x(0), -.6, 0], [x(12), -.6, 0], color=WHITE, stroke_width=6), *[VGroup(Line([x(h), -.75, 0], [x(h), -.45, 0], color=WHITE, stroke_width=5), T(f"{h} h", x(h), -1.15, 36)) for h in (0, 3, 6, 9, 12)])
        self.show([FadeIn(ok(ax))], rt=.4)
        b = [ok(Rectangle(width=max(.09, x(SEC[p[-1]] / 3600) - x(SEC[p[0]] / 3600)), height=1.3, stroke_width=0, fill_color=EST, fill_opacity=1).move_to([x(SEC[p].mean() / 3600), .2, 0])) for p in PASS]
        t.at("there are six passes", LaggedStart(*[FadeIn(q) for q in b], lag_ratio=.3), FadeIn(T("6 passes", 0, 1.9, 54, EST)), rt=1.6)
        t.at("take seven minutes", FadeIn(T("3 to 7 minutes each", 0, 1.2, 40)))
        t.at("seventy five moments", FadeIn(T("every 30 s: 75 moments", 0, -2.2, 48, MEAS)))

    def p_see_3(self, t):
        self.show([FadeIn(self.ground())], rt=.4)
        p = self.way(.35)
        t.at("the range", FadeIn(ok(sat(p, 2, -.2))), FadeIn(ok(Line(self.mouth(), p, color=SIGHT, stroke_width=8))), FadeIn(T("range", 3.8, 1.2, 60, SIGHT)))
        t.at("as rho", FadeIn(ok(tex(r"\rho", size=96, color=SIGHT).move_to((self.mouth() + p) / 2 + [.45, -.25, 0]))), FadeIn(tex(r"\rho", size=120, color=SIGHT).move_to([3.8, -.1, 0])))

    TRI = np.array([-5.6, -2.3, 0]), np.array([-4.5, .6, 0]), np.array([-1.0, 1.9, 0])

    def p_see_4(self, t):
        o, s, p = self.TRI
        self.show([FadeIn(ok(Arc(3.1, 8 * D, 75 * D, color=GROUND, stroke_width=8, arc_center=o))), FadeIn(ok(Dot(o, radius=.12, color=WHITE)))], rt=.3)
        t.at("the arrow r", FadeIn(ok(sat(p, 1.6))), FadeIn(ok(arrow2(o, p, PLACE, sw=9, tip=.28))), FadeIn(tex(r"\mathbf r", size=66, color=PLACE).move_to([-2.85, -.6, 0])))
        t.at("the arrow capital R", FadeIn(ok(arrow2(o, s, STN, sw=9, tip=.28))), FadeIn(tex(r"\mathbf R", size=66, color=STN).move_to([-5.6, -.7, 0])))
        t.at("from the station to", FadeIn(ok(arrow2(s, p, SIGHT, sw=9, tip=.28))), FadeIn(MathTex(r"\boldsymbol\rho", "=", r"\mathbf r", "-", r"\mathbf R", font_size=100).move_to([3.5, .9, 0]).set_color_by_tex(r"\boldsymbol\rho", SIGHT).set_color_by_tex(r"\mathbf R", STN)))
        t.at("Its length is", FadeIn(tex(r"\rho = |\boldsymbol\rho|", size=92, color=SIGHT).move_to([3.5, -.8, 0])))

    def p_see_5(self, t):
        self.show([FadeIn(self.ground())], rt=.3)
        p = self.way(.5)
        t.at("the range rate", FadeIn(ok(sat(p, 2, -.3))), FadeIn(ok(DashedLine(self.mouth(), p, color=SIGHT, stroke_width=6))), FadeIn(tex(r"\dot\rho", size=120, color=SIGHT).move_to([3.9, 1.2, 0])))
        t.at("seven kilometres per second", FadeIn(ok(arrow2(p, p + 1.7 * unit(self.way(.51) - self.way(.49)), VEL, sw=10, tip=.3))), FadeIn(T("7.6 km/s ?", 3.9, -.6, 54, VEL)))

    def p_see_6(self, t):
        y, m = 1.0, np.array([0, -1.9, 0])

        def scene(a):
            x = -5.4 + 10.8 * a
            return ok(VGroup(DashedLine(m, [x, y, 0], color=SIGHT, stroke_width=6), VGroup(Rectangle(width=1.5, height=.75, color=WHITE, fill_color=WHITE, fill_opacity=1), Rectangle(width=.5, height=.16, stroke_width=0, fill_color=RED, fill_opacity=1), Rectangle(width=.16, height=.5, stroke_width=0, fill_color=RED, fill_opacity=1)).move_to([x, y, 0])))
        g = scene(0)
        self.show([FadeIn(ok(Line([-6.4, .5, 0], [6.4, .5, 0], color=WHITE, stroke_width=5))), FadeIn(Dot(m, radius=.2, color=STN)), FadeIn(T("you", 0, -2.5, 36, STN)), FadeIn(g)], rt=.4)
        t.at("comes straight towards you", self.go(g, lambda a: scene(.4 * a)), FadeIn(T("gets shorter quickly", -4.0, -1.3, 40, GREEN)), rt=2.2)
        t.at("right next to you", self.go(g, lambda a: scene(.4 + .1 * a)), rt=.9)
        t.at("doesn't change at all", FadeIn(T("just now: no change", 3.9, -1.3, 40, EST)))

    def p_see_7(self, t):
        o, s, p = np.array([-5.6, -2.2, 0]), np.array([-5.4, -1.7, 0]), np.array([-3.0, .5, 0])
        u = unit(p - s)
        v = np.array([2.3, .1, 0])
        self.show([FadeIn(ok(self.dish((-5.4, -2.6), .9))), FadeIn(ok(DashedLine(s, p + 2.0 * u, color=SIGHT, stroke_width=5)))], rt=.3)
        t.at("the part of the velocity", FadeIn(ok(sat(p, 1.6))), FadeIn(ok(arrow2(p, p + v, VEL, sw=9, tip=.28))), FadeIn(ok(arrow2(p, p + (v @ u) * u, EST, sw=13, tip=.32))), FadeIn(ok(DashedLine(p + v, p + (v @ u) * u, color=GREY_A, stroke_width=4))))
        t.at("a dot product", FadeIn(MathTex(r"\dot\rho", "=", r"\frac{\boldsymbol\rho\cdot(\mathbf v - \dot{\mathbf R})}{\rho}", font_size=84).move_to([3.4, .7, 0]).set_color_by_tex(r"\dot\rho", EST)))
        t.at("compared to the station", FadeIn(tex(r"\text{station: } \dot{\mathbf R}", size=66, color=STN).move_to([3.5, -1.3, 0])))

    def p_see_8(self, t):
        v = View(20, 25).at(np.array([-3.2, -.4, 0]), 2.1)
        self.show([FadeIn(self.globe((-3.2, -.4), 2.1, v, land=True))], rt=.4)
        q = v.p([.62, -.25, .74])
        t.at("turns with the Earth", FadeIn(ok(Dot(q, radius=.15, color=STN))), FadeIn(ok(arrow2(q, q + [1.3, .1, 0], VEL, sw=10, tip=.3))))
        t.at("omega cross capital R", FadeIn(tex(r"\dot{\mathbf R} = \boldsymbol\omega_E \times \mathbf R", size=88).move_to([3.4, 1.0, 0])))
        t.at("three hundred metres per second", FadeIn(T("311 m/s", 3.4, -.4, 64, VEL)))

    def two(self):
        m = (SP - SP[0]) / 60
        g1, P1 = self.graph((0, 7.4), (0, 1800), (600, 1200, 1800), xname="time (min)", yname="range (km)", o=(-5.6, -2.0), w=4.8, h=3.7)
        g2, P2 = self.graph((0, 7.4), (-7, 7), (-6, 0, 6), xname="", yname="range rate (km/s)", o=(1.2, -2.0), w=4.8, h=3.7)
        return g1, P1, g2, P2, self.curve(P1, m, RANGE, SIGHT, 9), self.curve(P2, m, RATE, EST, 9), m

    def p_see_9(self, t):
        g1, P1, g2, P2, a, b, m = self.two()
        self.show([FadeIn(g1)], rt=.4)
        t.at("sixteen hundred kilometres", Create(a), rt=2.2)
        t.at("minus six and a half", FadeIn(g2), Create(b), rt=2.2)

    def p_see_10(self, t):
        g1, P1, g2, P2, a, b, m = self.two()
        self.show([FadeIn(q) for q in (g1, g2, a, b)], rt=.2)
        i = int(np.argmin(np.abs(RATE)))
        t.at("go through zero", FadeIn(ok(Circle(.3, color=WHITE, stroke_width=8).move_to(P2(m[i], 0)))), FadeIn(T("when, and why?", 3.6, -2.75, 40, EST)))

    def p_see_11(self, t):
        g1, P1, g2, P2, a, b, m = self.two()
        i = int(np.argmin(np.abs(RATE)))
        assert abs(i - int(np.argmin(RANGE))) <= 1
        self.show([FadeIn(q) for q in (g1, g2, a, b)], rt=.2)
        t.at("the range is smallest", FadeIn(ok(Circle(.3, color=WHITE, stroke_width=8).move_to(P1(m[i], RANGE[i])))), FadeIn(ok(Circle(.3, color=WHITE, stroke_width=8).move_to(P2(m[i], 0)))))
        t.at("comes closer", FadeIn(ok(T("closer", 2.2, -.75, 36, GREEN))))
        t.at("it flies away", FadeIn(ok(T("away", 5.4, .4, 36, RED))))

    def p_see_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The air slows", "the air slows the signal", GREY_A), ("a few metres too much", "the device shows too much", GREY_A), ("where the station stands", "where exactly is the station?", GREY_A)], 0, 1.8, .85, 44)
        t.at("Our only trouble is noise", FadeIn(T("here: only noise", 0, -.9, 52, EST)))
        t.at("ten metres in the range", FadeIn(T("range 10 m, range rate 0.05 m/s", 0, -1.9, 50, MEAS)))

    def p_see_13(self, t):
        self.show([], rt=.1)
        t.at("the range and the range rate", FadeIn(tex(r"\mathbf z = \begin{bmatrix}\rho\\ \dot\rho\end{bmatrix}", size=110, color=MEAS).move_to([-3.4, .5, 0])))
        t.at("you can predict both", FadeIn(self.block("orbit", (1.6, .5), PLACE, 2.4, 1.3, 50)), FadeIn(arrow2([3.0, .5, 0], [4.0, .5, 0], WHITE)), FadeIn(tex(r"\rho,\ \dot\rho", size=90).move_to([5.1, .5, 0])))
        t.at("minus the prediction", FadeIn(T("measured minus predicted", 0, -1.8, 56, EST)))

    # ============================================================ 3 - tiny
    def p_tiny_1(self, t):
        self.show([FadeIn(self.pair())], rt=.4)
        o = np.array([-3.0, -.55, 0])
        p = o + [1.95, 0, 0]
        t.at("then a second one", FadeIn(ok(Dot(p, radius=.13, color=PLACE))))
        t.at("a hundred metres", FadeIn(ok(Dot(p + [.35, 0, 0], radius=.13, color=EST))), FadeIn(T("100 m further outside", 3.7, 1.2, 40, EST)))
        t.at("The velocity is the same", FadeIn(ok(arrow2(p, p + [0, 1.3, 0], VEL, sw=8, tip=.24))), FadeIn(ok(arrow2(p + [.35, 0, 0], p + [.35, 1.3, 0], VEL, sw=8, tip=.24))), FadeIn(T("same velocity", 3.7, .3, 42, VEL)))

    def p_tiny_2(self, t):
        o = np.array([-3.0, -.55, 0])
        self.show([FadeIn(self.pair())], rt=.3)

        def two(a):
            q = TAU * a * .97
            lag = .13 * a
            return ok(VGroup(Dot(o + 1.95 * np.array([np.cos(q), np.sin(q), 0]), radius=.13, color=PLACE), Dot(o + 2.12 * np.array([np.cos(q - lag - .02), np.sin(q - lag - .02), 0]), radius=.13, color=EST)))
        g = two(0)
        t.at("fly one round", FadeIn(g), rt=.2)
        t.at("How far are they apart", self.go(g, two), FadeIn(T("still 100 m?", 3.7, .8, 56, EST)), FadeIn(T("(not to scale)", 3.7, -2.6, 30, GREY_B)), rt=2.6)

    def grow(self):
        g, P = self.graph((0, 100), (0, 2000), (500, 1000, 1500, 2000), xname="time (min)", yname="distance between them (m)", o=(-5.2, -2.0), w=7.0, h=3.9)
        return g, P, self.curve(P, SG / 60, GAP, EST, 9)

    def p_tiny_3(self, t):
        g, P, c = self.grow()
        self.show([FadeIn(g)], rt=.2)
        t.at("One thousand eight hundred", Create(c), FadeIn(T("1888 m", 4.3, 1.4, 64, EST)), rt=1.8)
        t.at("nineteen times more", FadeIn(T("19 times more", 4.3, .3, 44)))

    def p_tiny_4(self, t):
        self.show([FadeIn(T("100 m became 1888 m", 0, 2.1, 44, EST))], rt=.4)
        t.at("your prediction gets wrong", FadeIn(self.card(["bad news", "a wrong start,", "a very wrong prediction"], (-3.35, .2, 0), 5.8, 36, RED)))
        t.at("a late measurement tells", FadeIn(self.card(["good news", "a late measurement says", "a lot about the start"], (3.35, .2, 0), 5.8, 36, GREEN)))

    def p_tiny_5(self, t):
        self.show([], rt=.1)
        t.at("delta x zero", FadeIn(tex(r"\delta\mathbf x_0", size=110, color=EST).move_to([-4.6, 1.2, 0])))
        t.at("three for the place", FadeIn(T("3 for the place", -.3, 1.6, 44, PLACE)))
        t.at("three for the velocity", FadeIn(T("3 for the velocity", -.3, .85, 44, VEL)))
        m = MathTex(r"\delta\mathbf x(t)", "=", r"\Phi(t, t_0)", r"\,\delta\mathbf x_0", font_size=120).move_to([0, -1.2, 0])
        m[2].set_color(PHI), m[3].set_color(EST)
        t.at("is a matrix", FadeIn(m))

    def p_tiny_6(self, t):
        o = (-2.7, -.5)
        self.show([], rt=.1)
        t.at("state transition matrix", FadeIn(tex(r"\Phi", size=130, color=PHI).move_to([3.6, 1.2, 0])), FadeIn(T("state transition matrix", 3.6, .1, 38, PHI)))
        g = self.phi_table(o, .62)
        t.at("six rows and six columns", FadeIn(g))
        t.at("Each entry answers", g[2 * 6 + 4].animate.set_fill(EST, 1))
        t.at("If I change this number", FadeIn(ok(T("this at the start", -2.7 + 1.5 * .62, 1.75, 32, EST))))
        t.at("does that number change", FadeIn(ok(T("that later", -5.6, -.5 + .5 * .62, 32, EST))))

    def p_tiny_7(self, t):
        self.show([], rt=.1)
        t.at("If we double the change", FadeIn(tex(r"2\,\delta\mathbf x_0", size=110, color=EST).move_to([-3.4, .7, 0])))
        t.at("the gap later is doubled", FadeIn(arrow2([-1.4, .7, 0], [1.0, .7, 0], WHITE, sw=9, tip=.3)), FadeIn(tex(r"\Phi", size=80, color=PHI).move_to([-.2, 1.4, 0])), FadeIn(tex(r"2\,\delta\mathbf x(t)", size=110, color=EST).move_to([3.4, .7, 0])))
        t.at("Is that really true", FadeIn(T("true for a real orbit?", 0, -1.4, 54)))

    def p_tiny_8(self, t):
        self.show([FadeIn(T("at the start", -3.4, 2.1, 42, GREY_A)), FadeIn(T("the matrix is wrong by", 2.6, 2.1, 42, GREY_A))], rt=.4)
        for y, cue, a, b in ((1.0, "With a hundred metres", "100 m", "26 cm"), (0, "With one kilometre", "1 km", "26 m"), (-1.0, "And with ten kilometres", "10 km", "2.6 km")):
            t.at(cue, FadeIn(T(a, -3.4, y, 60, EST)), FadeIn(T(b, 2.6, y, 60, RED)))
        t.at("ten times the change", FadeIn(T("10 times", -3.4, -2.2, 44)))
        t.at("a hundred times the error", FadeIn(T("100 times", 2.6, -2.2, 44)))

    def p_tiny_9(self, t):
        x = np.linspace(-2.6, 2.6, 80)
        f = lambda q: np.array([-2.6 + 1.2 * q, -1.6 + .42 * q * q, 0])  # noqa: E731
        self.show([FadeIn(VMobject(color=PLACE, stroke_width=9).set_points_smoothly([f(q) for q in x])), FadeIn(T("the real world", -2.9, 1.7, 40, PLACE))], rt=.3)
        t.at("excellent for small", FadeIn(ok(Line(f(.5) + [-1.6, -.56, 0], f(.5) + [2.9, 1.015, 0], color=PHI, stroke_width=8))), FadeIn(ok(Dot(f(.5), radius=.16, color=EST))), FadeIn(T("small changes: excellent", 3.4, -1.4, 38, GREEN)))
        t.at("poor for large", FadeIn(T("large changes: poor", 3.6, 1.2, 38, RED)))

    def p_tiny_10(self, t):
        self.show([], rt=.1)
        t.at("That's the identity matrix", FadeIn(tex(r"\Phi(t_0, t_0) = I", size=110, color=PHI).move_to([0, 1.2, 0])))
        t.at("Phi dot is", FadeIn(tex(r"\dot\Phi = A\,\Phi", size=140).move_to([0, -.9, 0])))

    def amat(self, x=-2.6):
        c = [["0", GREY_A], ["I", VEL], ["G", RED], ["0", GREY_A]]
        g = VGroup(*[VGroup(Rectangle(width=1.7, height=1.7, color=GREY_B, stroke_width=3, fill_color=k, fill_opacity=.18), tex(s, size=96, color=k)).move_to([x + (i % 2) * 1.75, .75 - 1.75 * (i // 2), 0]) for i, (s, k) in enumerate(c)])
        for q in g:
            q[1].move_to(q[0])
        return ok(g)

    def p_tiny_11(self, t):
        g = self.amat()
        self.show([FadeIn(tex("A =", size=110).move_to([-5.0, -.1, 0]))], rt=.3)
        t.at("It has four blocks", FadeIn(g[0]), FadeIn(g[3]))
        t.at("A change of the velocity", FadeIn(g[1]), FadeIn(T("velocity moves the place", 3.6, .8, 34, VEL)))
        t.at("a change of the place", FadeIn(T("place changes the gravity", 3.6, -.9, 34, RED)))
        t.at("with the name G", FadeIn(g[2]))

    def p_tiny_12(self, t):
        self.show([FadeIn(self.globe((-4.9, -.6), 1.3))], rt=.3)
        c = np.array([-4.9, -.6, 0])
        a, b = np.array([-1.6, .6, 0]), np.array([-.6, 1.5, 0])
        t.at("the gravity gradient", FadeIn(T("G: gravity gradient", 3.6, 1.6, 46, RED)), FadeIn(ok(Dot(a, radius=.15, color=PLACE))), FadeIn(ok(arrow2(a, a + 1.5 * unit(c - a), RED, sw=10, tip=.28))))
        t.at("stronger or weaker", FadeIn(ok(Dot(b, radius=.15, color=EST))), FadeIn(ok(arrow2(b, b + 1.1 * unit(c - b), RED, sw=10, tip=.28))))
        t.at("your derivation", FadeIn(self.card(["derivation D5", "one element of G"], (3.6, -.9, 0), 5.0, 44, EST)))

    def p_tiny_13(self, t):
        self.show([], rt=.1)
        t.at("The six equations", FadeIn(self.block("orbit: 6", (-4.2, .9), PLACE, 3.6, 1.6, 56)))
        t.at("thirty six numbers", FadeIn(T("+", -1.8, .9, 72)), FadeIn(ok(self.block("matrix: 36", (.8, .9), PHI, 4.0, 1.6, 56))))
        t.at("forty two equations", FadeIn(T("= 42", 4.6, .9, 90, EST)))
        t.at("Why you should do it", FadeIn(T("why together? question 1 of the lesson", 0, -1.6, 44, GREY_A)))

    def p_tiny_14(self, t):
        rng = np.random.default_rng(8)
        self.show([], rt=.1)
        g = VGroup(*[self.mono(f"{q:+.2f}", -5.4 + 1.75 * (i % 4), 1.5 - .95 * (i // 4), 36, CLOUD if i != 9 else RED) for i, q in enumerate(rng.normal(0, 3, 16))])
        t.at("one wrong sign", FadeIn(g))
        t.at("ever find out", FadeIn(T("how do you find it?", 3.9, .3, 38, EST)))

    def p_tiny_15(self, t):
        g, P = self.chart((-5.6, -2.0), 6.0, 3.8, (0, 10), (0, 10), None, None, 34)
        x = np.linspace(.8, 9.4, 70)
        self.show([FadeIn(T("test 1: nudge the start", 3.6, 1.8, 42, EST))], rt=.3)
        t.at("Nudge the start a little", FadeIn(T("fly the real orbit", 3.6, 1.0, 40)))
        t.at("and compare", FadeIn(T("compare, for all 6", 3.6, .3, 40)))
        t.at("Choose the nudge with care", FadeIn(g), FadeIn(self.curve(P, x, .16 * (x - 5) ** 2 * 1.6 + 1.4, RED, 9)), FadeIn(ok(T("error of the test (sketch)", -2.9, 2.15, 32, RED))))
        t.at("If it's too large", FadeIn(ok(T("too large", -.9, -2.45, 34))))
        t.at("If it's too small", FadeIn(ok(T("too small", -4.7, -2.45, 34))))

    def p_tiny_16(self, t):
        rng = np.random.default_rng(3)
        z = rng.normal(size=(420, 2))
        z = z / np.maximum(1, np.linalg.norm(z, axis=1) / 1.7)[:, None]
        o = np.array([-2.9, -.2, 0])

        def cl(a):
            k = 1 + 2.4 * a
            q = 22 * D
            R = np.array([[np.cos(q), -np.sin(q)], [np.sin(q), np.cos(q)]])
            y = z @ np.diag([k, 1 / k]) @ R.T * .52
            return self.specks([o + [c, d, 0] for c, d in y], CLOUD, .045)
        g = cl(0)
        self.show([FadeIn(T("test 2: the dough", 3.8, 1.8, 46, EST))], rt=.3)
        t.at("a small cloud", FadeIn(g))
        t.at("longer and thinner", self.go(g, cl), rt=2.4)
        t.at("never more dough", FadeIn(T("same amount", 3.8, .8, 44)))
        t.at("the determinant of Phi", FadeIn(tex(r"\det\Phi = 1", size=104, color=PHI).move_to([3.8, -.5, 0])))
        t.at("ten decimal places", FadeIn(self.mono("1.0000000000", 3.8, -1.7, 48)))

    def p_tiny_17(self, t):
        self.show([], rt=.1)
        m = MathTex(r"\delta\mathbf x(t)", "=", r"\Phi", r"\,\delta\mathbf x_0", font_size=110).move_to([0, 1.5, 0])
        m[2].set_color(PHI), m[3].set_color(EST)
        t.at("Phi carries", FadeIn(m))
        t.at("only works for small", FadeIn(T("only for small changes", 0, .1, 52, RED)))
        t.at("with a nudge", FadeIn(T("test: a nudge", 0, -1.0, 48)))
        t.at("the determinant is one", FadeIn(T("test: determinant 1", 0, -1.9, 48)))

    # ============================================================ 4 - vote
    def p_vote_1(self, t):
        self.show([], rt=.1)
        t.at("a guess for the start", FadeIn(self.block("guess", (-5.0, .9), EST, 2.4, 1.2, 48)))
        t.at("we let this guess fly", FadeIn(arrow2([-3.7, .9, 0], [-2.7, .9, 0], WHITE)), FadeIn(self.block("fly", (-1.7, .9), PLACE, 1.8, 1.2, 48)))
        t.at("predict every measurement", FadeIn(arrow2([-.7, .9, 0], [.3, .9, 0], WHITE)), FadeIn(self.block("prediction", (2.2, .9), SIGHT, 3.6, 1.2, 46)))
        m = MathTex(r"\mathbf y_k", "=", r"\mathbf z_k", "-", r"\text{prediction}_k", font_size=100).move_to([0, -1.3, 0])
        m[0].set_color(EST), m[2].set_color(MEAS), m[4].set_color(SIGHT)
        t.at("that's the residual", FadeIn(m))

    def chain(self, upto=3):
        """start change - Phi - change then - H wave - change of the measurement."""
        b = [self.block(s, (x, .6), c, 2.9, 1.5, 38) for s, x, c in (("at the start", -4.9, EST), ("at time k", 0, PLACE), ("in the data", 4.9, MEAS))]
        a = [VGroup(arrow2([-3.45, .6, 0], [-1.5, .6, 0], PHI, sw=10, tip=.3), tex(r"\Phi", size=80, color=PHI).move_to([-2.45, 1.4, 0])),
             VGroup(arrow2([1.45, .6, 0], [3.4, .6, 0], SIGHT, sw=10, tip=.3), tex(r"\tilde H_k", size=80, color=SIGHT).move_to([2.4, 1.45, 0]))]
        return b, a

    def p_vote_2(self, t):
        b, a = self.chain()
        self.show([FadeIn(T("a small change ...", 0, 2.2, 42, GREY_A))], rt=.3)
        t.at("at the start would explain me", FadeIn(b[0]), FadeIn(b[2]), FadeIn(T("which change explains me?", 0, -1.4, 50)))
        t.at("Phi carries the change", FadeIn(a[0]), FadeIn(b[1]))

    def p_vote_3(self, t):
        b, a = self.chain()
        self.show([FadeIn(T("a small change ...", 0, 2.2, 42, GREY_A)), *[FadeIn(q) for q in (*b, a[0])]], rt=.2)
        t.at("another small matrix", FadeIn(a[1]))
        t.at("two rows and six columns", FadeIn(tex(r"\tilde H_k:\ 2\times 6", size=84, color=SIGHT).move_to([-3.0, -1.6, 0])))
        t.at("your derivation", FadeIn(self.card(["derivation D6", "one element"], (3.4, -1.7, 0), 4.6, 42, EST)))

    def p_vote_4(self, t):
        self.show([], rt=.1)
        m = MathTex("H_k", "=", r"\tilde H_k", r"\,\Phi(t_k, t_0)", font_size=130).move_to([0, 1.3, 0])
        m[2].set_color(SIGHT), m[3].set_color(PHI)
        t.at("Now multiply the two", FadeIn(m))
        t.at("the whole way in one step", FadeIn(T("start to data, in one step", 0, -.1, 48)))
        t.at("One metre for the place", FadeIn(tex(r"\text{car, after 60 s: } H = [\;1 \quad 60\;]", size=84, color=EST).move_to([0, -1.7, 0])))

    def p_vote_5(self, t):
        self.show([], rt=.1)
        t.at("one metre in the range", FadeIn(self.block("range: 1 m", (-3.4, .6), SIGHT, 5.0, 1.7, 50)))
        t.at("one metre per second", FadeIn(self.block("range rate: 1 m/s", (3.4, .6), EST, 6.0, 1.7, 50)))
        t.at("worry you more", FadeIn(T("which one worries you more?", 0, -1.7, 52)))

    def p_vote_6(self, t):
        self.show([], rt=.1)
        t.at("ten metres are normal", FadeIn(T("normal: 10 m", -3.3, 1.7, 42, GREY_A)))
        t.at("one metre is nothing", FadeIn(self.bar(-3.3, -1.7, .25, SIGHT, "range 1 m", "0.1 times normal", 1.6, 42)))
        t.at("five centimetres per second", FadeIn(T("normal: 0.05 m/s", 3.3, 1.9, 42, GREY_A)))
        t.at("twenty times more", FadeIn(ok(self.bar(3.3, -1.7, 2.3, EST, "range rate 1 m/s", "20 times normal", 1.6, 42))))

    def p_vote_7(self, t):
        self.show([], rt=.1)
        t.at("divide each residual", FadeIn(tex(r"\frac{\text{residual}}{\text{its normal noise}}", size=88).move_to([-3.3, .9, 0])))
        t.at("this is the weight", FadeIn(tex(r"W_k = R_k^{-1}", size=100, color=EST).move_to([3.4, .9, 0])))
        t.at("gets a loud voice", FadeIn(T("good device: loud", -3.3, -1.5, 50, GREEN)))
        t.at("gets a quiet voice", FadeIn(T("poor device: quiet", 3.4, -1.5, 34, RED)))

    def p_vote_8(self, t):
        self.show([], rt=.1)
        t.at("square these numbers", FadeIn(tex(r"\sum_k \mathbf y_k^T W_k\, \mathbf y_k", size=120).move_to([0, .9, 0])))
        t.at("as small as possible", FadeIn(T("as small as possible", 0, -1.0, 54, EST)))
        t.at("That's least squares", FadeIn(T("least squares", 0, -2.0, 46, GREY_A)))

    def neq(self, y=1.0, size=78):
        m = MathTex(r"\Big(\sum_k H_k^T W_k H_k\Big)", r"\,\delta\hat{\mathbf x}_0", "=", r"\sum_k H_k^T W_k\, \mathbf y_k", font_size=size).move_to([0, y, 0])
        m[1].set_color(EST)
        return m

    def p_vote_9(self, t):
        m = self.neq()
        m[0].set_opacity(.35)
        self.show([FadeIn(m)], rt=.4)
        t.at("On the right side", m[3].animate.set_color(MEAS))
        t.at("gives its vote", FadeIn(T("every measurement votes", 3.2, -.9, 38, MEAS)))
        t.at("in which direction", FadeIn(T("which direction, how much", 3.2, -1.7, 38)))

    def p_vote_10(self, t):
        m = self.neq()
        self.show([FadeIn(m)], rt=.2)
        t.at("there's a second sum", m[0].animate.set_color(PHI))
        t.at("capital Lambda", FadeIn(tex(r"\Lambda", size=110, color=PHI).move_to([-3.4, -.8, 0])), FadeIn(T("information matrix", -3.4, -1.8, 42, PHI)))
        t.at("There's no residual in it", FadeIn(T("no residual in it", 3.3, -.9, 44)))
        t.at("how much you've learned", FadeIn(T("what have you learned?", 3.3, -1.8, 42)))

    def p_vote_11(self, t):
        self.show([], rt=.1)
        r = VGroup(*[Line([-5.6, y, 0], [-3.2, y, 0], color=MEAS, stroke_width=4) for y in np.linspace(-2.2, 1.9, 40)])
        t.at("a hundred and fifty measurements", FadeIn(ok(r)), FadeIn(T("75 x 2 = 150", -4.4, 2.35, 38, MEAS)))
        t.at("only six rows", FadeIn(arrow2([-2.6, -.2, 0], [-1.2, -.2, 0], WHITE, sw=9, tip=.3)), FadeIn(self.phi_table((.7, -.2), .5)), FadeIn(T("6 x 6", .7, 1.8, 46, PHI)))
        t.at("solve six equations", FadeIn(arrow2([2.6, -.2, 0], [3.8, -.2, 0], WHITE, sw=9, tip=.3)), FadeIn(tex(r"\delta\hat{\mathbf x}_0", size=110, color=EST).move_to([5.0, -.2, 0])))

    def p_vote_12(self, t):
        self.show([], rt=.1)
        t.at("the place of the station", FadeIn(tex(r"\mathbf R(t)", size=130, color=STN).move_to([-3.2, .8, 0])), FadeIn(T("place of the station", -3.3, -.7, 40, STN)))
        t.at("the covariance of the noise", FadeIn(tex(r"R_k", size=130, color=MEAS).move_to([3.2, .8, 0])), FadeIn(T("covariance of the noise", 3.3, -.7, 40, MEAS)))
        t.at("what stands next to it", FadeIn(T("look at its neighbours", 0, -2.1, 46, EST)))

    def p_vote_13(self, t):
        self.show([], rt=.1)
        t.at("through H", FadeIn(self.block("H: which change?", (-3.4, 1.1), PHI, 5.8, 1.3, 46)))
        t.at("The weights say", FadeIn(self.block("W: how loud?", (3.4, 1.1), MEAS, 5.0, 1.3, 48)))
        t.at("one small system", FadeIn(tex(r"\Lambda\,\delta\hat{\mathbf x}_0 = \sum_k H_k^T W_k\,\mathbf y_k", size=100, color=EST).move_to([0, -1.2, 0])))

    # ============================================================ 5 - again
    def p_again_1(self, t):
        self.show([FadeIn(tex(r"\mathbf x_0 \;\leftarrow\; \mathbf x_0 + \delta\hat{\mathbf x}_0", size=120, color=EST).move_to([0, .9, 0]))], rt=.4)
        t.at("Are we done now", FadeIn(T("done?", 0, -.9, 64)))
        t.at("what you know about Phi", FadeIn(tex(r"\Phi\text{: only for ...}", size=72, color=PHI).move_to([0, -2.1, 0])))

    def loop(self):
        o = np.array([0, -.35, 0])
        at = [o + [0, 1.9, 0], o + [4.2, 0, 0], o + [0, -1.9, 0], o + [-4.2, 0, 0]]
        g = [self.block(s, p[:2], c, 3.9, 1.1, 42) for s, p, c in zip(("fly the start", "residuals, H", "solve", "correct"), at, (PLACE, MEAS, PHI, EST))]
        a = [ok(arrow2(p, q, WHITE, sw=8, tip=.28)) for p, q in ((o + [2.1, 1.6, 0], o + [3.6, .75, 0]), (o + [3.6, -.75, 0], o + [2.1, -1.6, 0]), (o + [-2.1, -1.6, 0], o + [-3.6, -.75, 0]), (o + [-3.6, .75, 0], o + [-2.1, 1.6, 0]))]
        return g, a

    def p_again_2(self, t):
        g, a = self.loop()
        self.show([], rt=.1)
        t.at("only work for small", FadeIn(ok(T("one step is", 0, -.1, 36, GREY_A))), FadeIn(ok(T("not enough", 0, -.6, 36, GREY_A))))
        t.at("We fly again", FadeIn(g[0]))
        t.at("New predictions", FadeIn(a[0]), FadeIn(g[1]))
        t.at("new matrices", FadeIn(a[1]), FadeIn(g[2]))
        t.at("a new change", FadeIn(a[2]), FadeIn(g[3]), FadeIn(a[3]))

    def valley(self):
        x = np.linspace(-1.5, 1.55, 160)
        f = lambda q: np.array([-1.6 + 2.6 * q, -2.0 + 1.75 * hills(q), 0])  # noqa: E731
        return VMobject(color=GROUND, stroke_width=9).set_points_as_corners([f(q) for q in x]), f

    def p_again_3(self, t):
        c, f = self.valley()
        self.show([FadeIn(c)], rt=.2)
        t.at("differential correction", FadeIn(T("differential correction", 2.6, 2.0, 46, EST)))
        p = [.42, .6, .78, .92, 1.0]
        t.at("At every step", LaggedStart(*[FadeIn(ok(Dot(f(q) + [0, .2, 0], radius=.16, color=EST))) for q in p], lag_ratio=.6), rt=2.2)

    def p_again_4(self, t):
        self.show([], rt=.1)
        t.at("smaller and smaller", LaggedStart(*[FadeIn(ok(Dot([-5.2 + 1.7 * i, .8, 0], radius=.55 * .6 ** i + .02, color=EST))) for i in range(7)], lag_ratio=.4), rt=1.8)
        t.at("never get exactly zero", FadeIn(T("never exactly zero", 0, -.7, 50)))
        t.at("What would you look at", FadeIn(T("when do you stop?", 0, -1.9, 54, EST)))

    def p_again_5(self, t):
        self.show([], rt=.1)
        t.at("divided by its noise", FadeIn(tex(r"\text{rms} = \sqrt{\frac{1}{2m}\sum_k \mathbf y_k^T W_k\,\mathbf y_k}", size=96).move_to([0, 1.0, 0])))
        t.at("It's called the RMS", FadeIn(T("root mean square", 0, -1.05, 46, GREY_A)))
        t.at("doesn't change any more", FadeIn(T("stop when it stands still", 0, -2.0, 52, EST)))

    def rms(self, n=7):
        g, P, d = self.ladder(RMS, "", (-.4, 6.6), -.5, 4.6, ((0, "1"), (2, "100"), (4, "10 000")), MEAS, o=(-5.0, -2.2), w=6.8, h=4.1, yname="RMS")
        g.add(txt("corrections", 30, GREY_B).move_to([-1.6, -2.95, 0]))
        for i in range(7):
            g.add(txt(str(i), 30, GREY_B).move_to(P(i, -.5) + [0, -.0, 0] + (.25 * DOWN)))
        return g, P, d

    def p_again_6(self, t):
        g, P, d = self.rms()
        self.show([FadeIn(g)], rt=.3)
        t.at("two point seven kilometres", FadeIn(T("guess: 2.7 km off", 4.2, 1.7, 40)))
        t.at("two point seven metres", FadeIn(T("and 2.7 m/s", 4.2, 1.0, 40)))
        t.at("a hundred and seventy", FadeIn(T("10 h later: 170 km", 4.2, 0, 40, RED)))
        t.at("more than twelve thousand", FadeIn(d[0]), FadeIn(T("RMS 12 131", 4.2, -1.1, 46, MEAS)))

    def p_again_7(self, t):
        g, P, d = self.rms()
        self.show([FadeIn(g), FadeIn(d[0])], rt=.2)
        for i, cue in enumerate(("two thousand four hundred", "Then two thousand", "Then thirty four", "Then two", "zero point nine nine", "One more correction"), 1):
            kw = {"nth": 2} if cue == "Then two" else {}
            t.at(cue, FadeIn(d[i]), FadeIn(self.mono(f"{RMS[i]:.0f}" if RMS[i] > 9 else (f"{RMS[i]:.1f}" if i == 4 else f"{RMS[i]:.2f}"), 4.4, 1.9 - .72 * (i - 1), 44, EST if i > 4 else MEAS)), **kw)

    def p_again_8(self, t):
        self.show([FadeIn(T("how far is the start from the truth?", 0, 2.2, 40, GREY_A))], rt=.3)
        t.at("the RMS was much smaller", FadeIn(self.bar(-3.6, -1.9, .3, PLACE, "guess", "2.7 km", 1.5, 42)))
        t.at("forty nine kilometres", FadeIn(self.bar(-.2, -1.9, 2.9, RED, "first correction", "49 km", 1.5, 42)))
        t.at("far too long", FadeIn(T("a step", 3.9, .5, 48)), FadeIn(T("much too long", 3.9, -.2, 48, RED)))

    def p_again_9(self, t):
        self.show([FadeIn(T("how far is the start from the truth?", 0, 2.2, 40, GREY_A))], rt=.2)
        for x, (n, s, h) in zip((-5.2, -2.6, 0, 2.6, 5.2), (("guess", "2.7 km", .17), ("1", "49 km", 2.7), ("2", "1.7 km", .11), ("3", "1.4 km", .09), ("4", "4 m", .03))):
            m = self.bar(x, -1.6, h, RED if n == "1" else (GREEN if n == "4" else PLACE), n, s, 1.3, 42)
            t.at({"guess": "The next steps", "1": "steps", "2": "repaired it", "3": "At the end", "4": "four metres"}[n], FadeIn(m), rt=.4)
        t.at("six or seven rounds", FadeIn(T("usually 6 or 7 rounds are enough", 0, -2.75, 42, EST)))

    def p_again_10(self, t):
        self.show([], rt=.1)
        t.at("five times further", FadeIn(self.block("guess: 13 km off", (0, .9), RED, 7.4, 1.8, 58)))
        t.at("What happens to the RMS", FadeIn(T("and the RMS?", 0, -1.4, 60, EST)))

    def p_again_11(self, t):
        g, P, d = self.ladder(AWAY, "", (-.4, 3.6), 4, 11.4, ((4, "10⁴"), (7, "10⁷"), (10, "10¹⁰")), RED, o=(-4.9, -2.0), w=6.0, h=3.9, yname="RMS")
        self.show([FadeIn(g)], rt=.1)
        for q, cue in zip(d, ("Fifty seven thousand", "five hundred thousand", "thirty three million", "Each step makes")):
            t.at(cue, FadeIn(q))
        t.at("into the right valley", FadeIn(T("first a good guess:", 3.9, .8, 42)), FadeIn(T("lecture 3", 3.9, 0, 52, EST)))

    def p_again_12(self, t):
        g, a = self.loop()
        self.show([], rt=.1)
        t.at("Fly the guess", FadeIn(g[0]))
        t.at("take the residuals", FadeIn(a[0]), FadeIn(g[1]))
        t.at("solve, correct", FadeIn(a[1]), FadeIn(g[2]))
        t.at("fly again", FadeIn(a[2]), FadeIn(g[3]), FadeIn(a[3]))
        t.at("Stop when the RMS", FadeIn(ok(T("until the RMS", 0, -.1, 36))), FadeIn(ok(T("stands still", 0, -.6, 36))))

    # ============================================================ 6 - trust
    def p_trust_1(self, t):
        self.show([FadeIn(ok(Dot([-3.0, 0, 0], radius=.2, color=GREEN)))], rt=.3)
        t.at("four metres away", FadeIn(ok(Dot([-1.6, .6, 0], radius=.2, color=EST))), FadeIn(ok(Line([-2.8, .09, 0], [-1.8, .51, 0], color=WHITE, stroke_width=5))), FadeIn(T("4 m", -2.6, .95, 44)), FadeIn(T("truth", -3.0, -.6, 40, GREEN)), FadeIn(T("answer", -1.2, 1.2, 40, EST)))
        t.at("nobody tells you the truth", FadeIn(ok(Line([-3.4, -.4, 0], [-2.6, .4, 0], color=RED, stroke_width=10))))
        t.at("how good your orbit is", FadeIn(T("how good is it?", 3.4, .2, 56)))

    def p_trust_2(self, t):
        self.show([], rt=.1)
        t.at("Lambda counts how much", FadeIn(self.block("learned", (-3.6, 1.1), PHI, 3.8, 1.3, 50)), FadeIn(tex(r"\Lambda", size=110, color=PHI).move_to([-3.6, -.5, 0])))
        t.at("you still don't know", FadeIn(arrow2([-1.4, 1.1, 0], [1.2, 1.1, 0], WHITE, sw=9, tip=.3)), FadeIn(self.block("not known", (3.6, 1.1), EST, 3.8, 1.3, 50)))
        t.at("P zero", FadeIn(tex(r"P_0 = \Lambda^{-1}", size=120, color=EST).move_to([3.0, -.6, 0])))

    def p_trust_3(self, t):
        self.show([], rt=.1)
        t.at("four, five, and eight", *[FadeIn(self.bar(-5.2 + 1.9 * i, -1.9, s / 7.9 * 2.9, PLACE, tex(r"\sigma_%s" % n, size=60, color=PLACE), f"{s} m", 1.1, 38)) for i, (s, n) in enumerate(zip(SIGMA, "xyz"))])
        t.at("ten metres", FadeIn(T("together: 10 m", 3.6, 1.5, 48, EST)))
        t.at("fits well", FadeIn(T("real error: 4 m", 3.6, .6, 44, GREEN)))
        t.at("the first guess was wrong", FadeIn(T("first guess: 2.7 km", 3.6, -.5, 44, GREY_A)))

    def p_trust_4(self, t):
        self.show([FadeIn(tex(r"P_0 = \Lambda^{-1}", size=110, color=EST).move_to([0, 1.5, 0]))], rt=.4)
        t.at("After the last measurement", FadeIn(self.block("after the last one?", (-3.3, -.7), WHITE, 5.8, 1.3, 42)))
        t.at("after the first pass", FadeIn(self.block("after the first pass?", (3.3, -.7), WHITE, 5.8, 1.3, 42)))

    def p_trust_5(self, t):
        self.show([], rt=.1)
        t.at("Before the satellite flies", FadeIn(T("before it flies!", 0, 2.15, 52, EST)))
        t.at("the matrices H", FadeIn(tex(r"\Lambda = \sum_k H_k^T W_k H_k", size=84, color=PHI).move_to([0, .75, 0])))
        t.at("no measured number", FadeIn(T("no measured number in it", 0, -.85, 44)))
        t.at("Do we need one station", FadeIn(self.dish((-2.9, -2.6), 1.1)), *[FadeIn(self.dish((x, -2.6), 1.1)) for x in (1.6, 2.9, 4.2)], FadeIn(T("or", -.6, -2.1, 44)))

    def p_trust_6(self, t):
        self.show([FadeIn(self.block("covariance", (-3.2, .6), EST, 4.6, 1.6, 54))], rt=.3)
        t.at("doesn't look at your data", FadeIn(self.block("your data", (3.2, .6), MEAS, 4.6, 1.6, 54)), FadeIn(ok(Line([0, -.4, 0], [0, 1.6, 0], color=RED, stroke_width=12))))
        t.at("something's wrong with your data", FadeIn(T("and if the data are wrong?", 0, -1.6, 52, RED)))

    def p_trust_7(self, t):
        self.show([], rt=.1)
        t.at("still says ten metres", FadeIn(T("\"10 m\"", -3.4, .8, 84, EST)), FadeIn(T("the covariance", -3.4, -.3, 40, GREY_A)))
        t.at("if your models are true", FadeIn(T("true only if", 3.3, 1.1, 48)), FadeIn(T("the models are true", 3.3, .4, 48, RED)))
        t.at("has to use the data", FadeIn(T("so: a check that uses the data", 0, -1.8, 50, GREEN)))

    def scat(self, y, color):
        g, P = self.graph((0, 75), (-10, 10), (-10, -3, 0, 3, 10), xname="measurement", yname="residual / its noise", o=(-5.4, -2.1), w=7.0, h=4.0)
        return g, P, ok(VGroup(*[Dot(P(i, v), radius=.07, color=color) for i, v in enumerate(y)])), ok(self.zone(P, 0, 75, -1, 1))

    def p_trust_8(self, t):
        g, P, d, z = self.scat(RES1, CLOUD)
        self.show([FadeIn(g)], rt=.3)
        t.at("divided each residual", FadeIn(d))
        t.at("a typical value is one", FadeIn(z), FadeIn(T("typical: 1", 4.2, 1.3, 46, GREEN)))
        t.at("zero point nine nine", FadeIn(T("RMS 0.99", 4.2, .1, 60, EST)))

    def p_trust_9(self, t):
        g, P, d, z = self.scat(RES3, RED)
        self.show([FadeIn(g), FadeIn(z)], rt=.2)
        t.at("three times larger", FadeIn(d), FadeIn(T("noise: 3 times larger", 4.2, 1.7, 36, RED)))
        t.at("the covariance is still small", FadeIn(T("covariance: 10 m", 4.2, .9, 38, GREY_A)))
        t.at("the RMS is now three", FadeIn(T("RMS 3.0", 4.2, -.2, 60, EST)))
        t.at("somebody lied to me", FadeIn(T("somebody lied!", 4.2, -1.4, 42, RED)))

    def p_trust_10(self, t):
        self.show([], rt=.1)
        t.at("a thousand times", FadeIn(T("1000 fits, each with new noise", 0, 1.7, 52, CLOUD)))
        t.at("the ruler of the covariance", FadeIn(tex(r"\epsilon = \mathbf e^T P_0^{-1}\,\mathbf e", size=120, color=EST).move_to([0, .1, 0])))
        t.at("the name NEES", FadeIn(T("NEES, Module 5 lecture 4", 0, -1.6, 46, GREY_A)))

    def p_trust_11(self, t):
        g, P = self.graph((0, 21), (0, 160), (50, 100, 150), xname="NEES", yname="number of fits (of 1000)", o=(-5.4, -2.1), w=7.0, h=3.9)
        b = VGroup(*[Polygon(P(i + .06, 0), P(i + .94, 0), P(i + .94, n), P(i + .06, n), stroke_width=0, fill_color=CLOUD, fill_opacity=.8) for i, n in enumerate(NEES)])
        self.show([FadeIn(g), FadeIn(ok(b))], rt=.4)
        t.at("the average should be six", FadeIn(ok(DashedLine(P(6, 0), P(6, 158), color=EST, stroke_width=8))), FadeIn(T("expected: 6", 4.2, 1.4, 48, EST)))
        t.at("six point zero two", FadeIn(T("found: 6.02", 4.2, .4, 48, GREEN)))
        t.at("you can believe it", FadeIn(T("10 m: honest", 4.2, -.8, 46)))

    def p_trust_12(self, t):
        self.show([FadeIn(ok(Line([-6.3, -2.2, 0], [6.3, -2.2, 0], color=GROUND, stroke_width=9)))], rt=.3)
        t.at("five hundred metres away", FadeIn(self.dish((-5.2, -2.1), 1.2)), FadeIn(ok(VGroup(*self.dish((-2.6, -2.1), 1.2)).set_opacity(.35))), FadeIn(ok(DoubleArrow([-5.2, -.45, 0], [-2.6, -.45, 0], color=RED, buff=0, stroke_width=6, tip_length=.25))), FadeIn(T("500 m", -3.9, .0, 44, RED)))
        t.at("wrong by at least that much", FadeIn(T("orbit: at least 500 m wrong", -2.9, 1.6, 42, RED)))
        t.at("a perfect start gets worse", FadeIn(T("and with time:", 3.8, .9, 42)), FadeIn(T("the forces are", 3.8, .1, 42)), FadeIn(T("not perfect", 3.8, -.5, 42)))

    def p_trust_13(self, t):
        self.show([], rt=.1)
        t.at("The covariance tells", FadeIn(self.block("covariance", (-3.3, 1.2), EST, 4.8, 1.3, 52)), FadeIn(T("how good, if the models are right", -3.35, 0, 32)))
        t.at("The RMS tells", FadeIn(self.block("RMS", (3.3, 1.2), MEAS, 4.8, 1.3, 52)), FadeIn(T("may you believe that?", 3.35, 0, 32)))
        t.at("look at both", FadeIn(T("always both", 0, -1.7, 60, GREEN)))

    # ============================================================ 7 - enough
    def p_enough_1(self, t):
        self.show([], rt=.1)
        g = VGroup(*[Rectangle(width=.75, height=1.8, stroke_width=0, fill_color=EST, fill_opacity=1).move_to([-5.0 + 2 * i, .7, 0]) for i in range(6)])
        t.at("six passes", FadeIn(g))
        t.at("Is one pass enough", *[q.animate.set_opacity(.15) for q in g[1:]], FadeIn(T("one pass?", 0, -1.6, 60)))

    def p_enough_2(self, t):
        self.show([], rt=.1)
        t.at("six numbers", FadeIn(T("unknown: 6", 0, 1.4, 60, PLACE)))
        t.at("seven moments", FadeIn(T("one pass: 7 x 2 = 14 numbers", 0, .1, 60, MEAS)))
        t.at("more than enough", FadeIn(T("more than enough?", 0, -1.4, 56, EST)))

    def p_enough_3(self, t):
        self.show([], rt=.1)
        t.at("a whole kilometre", FadeIn(self.block("start: 1 km moved", (-3.5, 1.0), PLACE, 5.6, 1.5, 44)))
        t.at("less than one metre", FadeIn(arrow2([-.5, 1.0, 0], [.95, 1.0, 0], WHITE)), FadeIn(self.block("range: below 1 m", (3.7, 1.0), SIGHT, 5.2, 1.5, 44)))
        t.at("The noise is ten metres", FadeIn(T("noise: 10 m", 3.6, -.5, 48, MEAS)))
        t.at("simply cannot see it", FadeIn(T("invisible in this pass", 0, -1.7, 54, RED)))

    def p_enough_4(self, t):
        g, P = self.graph((0, 66), (0, 1700), (500, 1000, 1500), xname="time (s)", yname="distance (m)", o=(-5.3, -2.2), w=7.2, h=4.1)
        self.show([FadeIn(g)], rt=.3)
        t.at("Thirteen measurements within", FadeIn(self.specks([P(3 + .03 * i, 105 + 25 * ((i * 7) % 5 - 2)) for i in range(13)], MEAS, .1)), FadeIn(T("13 at one moment", 4.3, 1.6, 36, MEAS)))
        t.at("where the car is", FadeIn(T("place: yes", 4.3, .7, 42, GREEN)))
        t.at("nothing about the speed", FadeIn(T("speed: no", 4.3, -.1, 42, RED)), *[FadeIn(ok(Line(P(3, 105), P(3 + 57, 105 + 57 * v), color=RED, stroke_width=5))) for v in (6, 15, 26)])
        t.at("say something different", FadeIn(T("say something new!", 4.3, -1.4, 34, EST)))

    def p_enough_5(self, t):
        self.show([FadeIn(T("uncertainty of the start (m)", 0, 2.2, 42, GREY_A)), FadeIn(ok(T("?", -5.0, -.9, 80, RED))), FadeIn(T("1 pass", -5.0, -2.35, 38))], rt=.2)
        for i, cue in enumerate(("a hundred and eleven", "it's fifty seven", "twenty eight", "it's eleven", "our ten metres"), 1):
            t.at(cue, FadeIn(self.bar(-5.0 + 2 * i, -1.9, AFTER[i] / 111 * 3.1, EST if i == 5 else PLACE, str(i + 1), f"{AFTER[i]}", 1.1, 40)))

    def p_enough_6(self, t):
        self.show([], rt=.1)
        t.at("observability", FadeIn(T("observability", 0, 1.7, 68, EST)))
        t.at("Can you see all six", *[FadeIn(ok(Circle(.42, color=PLACE if i != 4 else RED, stroke_width=7, fill_color=PLACE if i != 4 else BLACK, fill_opacity=.6).move_to([-3.75 + 1.5 * i, .1, 0]))) for i in range(6)])
        t.at("Lambda tells you", FadeIn(tex(r"\text{ask } \Lambda", size=96, color=PHI).move_to([0, -1.6, 0])))

    def p_enough_7(self, t):
        self.show([], rt=.1)
        t.at("for a whole month", FadeIn(T("a whole month?", 0, .9, 68)))
        t.at("a few millimetres", FadeIn(T("down to millimetres?", 0, -.6, 60, EST)))

    def p_enough_8(self, t):
        g, P = self.chart((-5.6, -2.0), 7.0, 4.0, (0, 10), (0, 10), "length of the data", "error (sketch)", 34)
        x = np.linspace(.7, 9.6, 90)
        a, b = 6.2 / x, .055 * x ** 2
        self.show([FadeIn(g)], rt=.3)
        t.at("the small errors of the model", FadeIn(self.curve(P, x, b, RED, 7)), FadeIn(T("model errors: grow", 4.2, 1.5, 36, RED)), FadeIn(self.curve(P, x, a, CLOUD, 7)), FadeIn(T("noise: averages out", 4.2, .7, 38, CLOUD)))
        t.at("gets worse, not better", FadeIn(self.curve(P, x, a + b, EST, 10)), FadeIn(T("together", 4.2, -.1, 42, EST)))
        i = int(np.argmin(a + b))
        t.at("a good length", FadeIn(ok(Dot(P(x[i], (a + b)[i]), radius=.18, color=GREEN))), FadeIn(T("a good length", 4.2, -1.2, 42, GREEN)))

    def p_enough_9(self, t):
        self.show([], rt=.1)
        t.at("the project", FadeIn(T("project: your own data", 0, 1.8, 54, EST)))
        t.at("which direction of the start", FadeIn(T("which direction is known worst?", 0, .4, 52)))
        t.at("write it down", FadeIn(T("1 · write it down", 0, -.9, 46, GREY_A)))
        t.at("let your covariance answer", FadeIn(T("2 · ask your covariance", 0, -1.8, 46, GREY_A)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.ground())], rt=.4)
        p = self.way(.35)
        t.at("the range and the range rate", FadeIn(ok(sat(p, 2, -.2))), FadeIn(ok(Line(self.mouth(), p, color=SIGHT, stroke_width=8))), FadeIn(tex(r"\rho \text{ and } \dot\rho", size=92, color=SIGHT).move_to([3.8, 1.2, 0])))
        t.at("the one start", FadeIn(T("wanted: one start", 3.8, -.2, 46, EST)))

    def p_recap_2(self, t):
        b, a = self.chain()
        self.show([], rt=.1)
        t.at("The matrix Phi", FadeIn(b[0]), FadeIn(a[0]), FadeIn(b[1]))
        t.at("H tells you", FadeIn(a[1]), FadeIn(b[2]))
        t.at("The residuals vote", FadeIn(T("the residuals vote", 0, -1.2, 50, EST)))
        t.at("how loud they are", FadeIn(T("the weights: how loud", 0, -2.1, 46, MEAS)))

    def p_recap_3(self, t):
        g, P, d = self.rms()
        self.show([FadeIn(g)], rt=.3)
        t.at("only good for small", FadeIn(d[0]), FadeIn(T("small changes only", 4.2, 1.5, 38, PHI)))
        t.at("correct again", *[FadeIn(q) for q in d[1:]], FadeIn(T("again and again", 4.2, .5, 42, EST)))
        t.at("a good first guess", FadeIn(T("needs a good guess", 4.2, -.6, 36)))

    def p_recap_4(self, t):
        self.show([], rt=.1)
        t.at("The inverse of the information", FadeIn(tex(r"P_0 = \Lambda^{-1}", size=120, color=EST).move_to([0, 1.3, 0])))
        t.at("if your models are right", FadeIn(T("if the models are right", 0, -.2, 50)))
        t.at("close to one", FadeIn(tex(r"\text{rms} \approx 1", size=110, color=GREEN).move_to([0, -1.6, 0])))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["notebook", "G and the 42 equations", "range, range rate", "the loop"], (-3.4, 0, 0), 5.8, 36, EST)))
        t.at("On paper", FadeIn(self.card(["paper", "D5: one element of G", "D6: one element of H"], (3.4, 0, 0), 5.8, 38, GREEN)))

    def p_recap_6(self, t):
        self.show([], rt=.1)
        a = ok(sat([-3.6, .2, 0], 2.6))
        b = ok(sat([2.2, .2, 0], 2.6))
        t.at("two satellites", FadeIn(a), FadeIn(b))
        t.at("wants to visit", FadeIn(ok(arrow2([-2.0, .2, 0], [.6, .2, 0], EST, sw=10, tip=.32))))
        t.at("you can fall behind", FadeIn(T("gas ... and you fall behind?", 0, -1.7, 50, RED)))
        t.at("the last lecture", FadeIn(T("next: relative motion", 0, 1.9, 48, EST)))
