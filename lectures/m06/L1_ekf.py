"""m06.L1 - The extended Kalman filter: the pictures.

The words are in L1_ekf.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture never shows a row of the range and bearing Jacobian, never says which
of the two arrows belongs to which row (derivation D1), never shows an element of the Q of the
motion model (derivation D2), never works out a wrapped innovation in degrees, gives no number and
no formula for the bias or the spread of the banana, and does not answer the question about the
shape of the bounds. Inside this file all Jacobians are central differences, Q is a numerical integral.
Sources: L1_ekf.sources.md.
"""

from manim import *
import numpy as np
from scipy.linalg import expm
from scipy.stats import chi2

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

CURVE, LINE = "#7fc4ff", "#ffb454"                       # the curve f or h, the tangent F or H
SEA = "#12304d"


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def h(x):
    return np.array([np.hypot(x[0], x[1]), np.arctan2(x[1], x[0])])


def slopes(x, e=1e-3):
    """The Jacobian of h, by central differences."""
    out = []
    for u in np.eye(len(x)):
        d = h(x + e * u) - h(x - e * u)
        out.append([d[0] / (2 * e), wrap(d[1]) / (2 * e)])
    return np.array(out).T


def update(xh, P, z, R, extra=0.0, turn=True):
    """One measurement. extra: underweighting (NFBP Eq. 4.36). turn: wrap the angle."""
    H, nu = slopes(xh), z - h(xh)
    if turn:
        nu[1] = wrap(nu[1])
    K = P @ H.T @ np.linalg.inv((1 + extra) * H @ P @ H.T + R)
    J = np.eye(len(xh)) - K @ H
    return xh + K @ nu, J @ P @ J.T + K @ R @ K.T, nu


# ---------------------------------------------------------------------------- the ship: east, north, and the two speeds
_A = np.zeros((4, 4))
_A[0, 2] = _A[1, 3] = 1
F = expm(_A)
WIND = .05 * sum(expm(_A * s) @ np.diag([0, 0, 1, 1.0]) @ expm(_A * s).T for s in (np.arange(400) + .5) / 400) / 400
RAD = np.diag([25, np.radians(.5) ** 2])
P0 = np.diag([2500, 2500, 25, 25.0])
SHIP = np.array([-600.0, 300, 10, -2])
WEST = np.array([-600.0, 200, 1, -5])


def sail(x0, n, seed, turn=True):
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(WIND)
    x, P = x0.copy(), P0.copy()
    xh = x + np.sqrt(np.diag(P0)) * rng.normal(size=4)
    X, E, C, N = [], [], [], []
    for k in range(n):
        if k:
            x, xh, P = F @ x + L @ rng.normal(size=4), F @ xh, F @ P @ F.T + WIND
        z = h(x) + np.sqrt(np.diag(RAD)) * rng.normal(size=2)
        z[1] = wrap(z[1])
        if k == 0:
            first = xh.copy()
        xh, P, nu = update(xh, P, z, RAD, turn=turn)
        X.append(x)
        E.append(xh)
        C.append(P)
        N.append(nu)
    return [np.array(a) for a in (X, E, C, N)] + [first]


assert f"{h(SHIP)[0]:.0f} {np.degrees(h(SHIP)[1]):.0f}" == "671 153" and 5.5 < 670.8 * np.radians(.5) < 6
X1, E1, C1_, _, START = sail(SHIP, 120, 0)
SIG = np.sqrt(np.array([np.diag(P) for P in C1_]))
assert (np.abs(SIG[10, :2] - 3) < .15).all() and (np.abs(SIG[10, 2:] - .64) < .03).all()
LO, HI = chi2.ppf([.025, .975], 400) / 100
NEES = np.array([[(x - e) @ np.linalg.solve(P, x - e) for x, e, P in zip(*sail(SHIP, 120, s)[:3])] for s in range(100)]).mean(0)
assert f"{NEES.mean():.1f} {NEES[0]:.1f}" == "4.0 5.6" and (NEES[:3] > HI).all() and ((NEES > LO) & (NEES < HI)).sum() == 114

XG, EG, _, NG, _ = sail(WEST, 80, 3)
XB, EB, _, NB, _ = sail(WEST, 80, 3, turn=False)
JUMP = int(np.argmax(np.abs(NB[:, 1]) > 3))
BADE, GOODE = (np.hypot(*(a - b)[:, :2].T) for a, b in ((XB, EB), (XG, EG)))
assert JUMP == 43 and BADE[JUMP - 1] < 3.5 and 950 < BADE[JUMP] < 970 and 1900 < BADE.max() < 1950 and GOODE[5:].max() < 10


# ---------------------------------------------------------------------------- the car, one curve
def brake(v):
    return (np.asarray(v) / 10) ** 2


def through(s, n=10000):
    z = np.random.default_rng(1).normal(size=n)
    z = (z - z.mean()) / z.std()
    v = 50 + s * z
    return v, brake(v)


V2, B2 = through(2)
V15, B15 = through(15)
assert abs(B2.mean() - 25) < .05 and 27 < B15.mean() < 27.4 and round(brake(52) - 27, 2) == .04 and brake(80) - 55 == 9


# ---------------------------------------------------------------------------- one echo at 1000 m
def echo(deg, n=300):
    rng = np.random.default_rng(2)
    r, a = 1000 + 10 * rng.normal(size=n), np.radians(deg) * rng.normal(size=n)
    pts, P = np.c_[r * np.cos(a), r * np.sin(a)], np.diag([100, (1000 * np.radians(deg)) ** 2])
    d = pts - [1000, 0]
    return pts, P, np.einsum("ij,jk,ik->i", d, np.linalg.inv(P), d).mean()


THIN, PT, NT = echo(1)
BENT, PB, NB_ = echo(15)
assert f"{NT:.1f}" == "2.0" and 30 < NB_ < 34


def first_fix(extra, n=4000):
    """The first echo of a good radar (1 m, half a degree) after a poor guess (100 m)."""
    rng = np.random.default_rng(1)
    p, P, R = np.array([1000.0, 0]), np.eye(2) * 1e4, np.diag([1, np.radians(.5) ** 2])
    xh, e, s = p + 100 * rng.normal(size=(n, 2)), [], []
    for g in xh:
        x, Pp, _ = update(g, P, h(p) + np.sqrt(np.diag(R)) * rng.normal(size=2), R, extra)
        e.append(p - x)
        s.append(np.diag(Pp))
    return np.sqrt((np.array(e) ** 2).mean(0))[0], np.sqrt(np.mean(s, 0))[0]


REAL, SAID = first_fix(0)
REAL2, SAID2 = first_fix(.2)
assert 8 < REAL < 8.9 and 1.25 < SAID < 1.35 and round(REAL2) == 18 and round(SAID2) == 17
assert abs(1000 - np.sqrt(1e6 - 1e4) - 5) < .02

# the slope of the distance to the east, with several steps
import mpmath as mp                                                             # noqa: E402
mp.mp.dps = 40
_true = mp.diff(lambda a: mp.sqrt(a * a + 300 ** 2), -600)
STEP = 10.0 ** np.arange(2, -12.1, -.5)
WRONG = np.array([abs(float((mp.mpf(float(np.hypot(-600 + s, 300) - np.hypot(-600 - s, 300))) / (2 * mp.mpf(float(s))) - _true))) for s in STEP])
assert 1e-3 < WRONG[0] < 1e-2 and 1e-7 < WRONG[4] < 1e-6 and 1e-11 < WRONG[8] < 1e-10 and 1e-4 < STEP[WRONG.argmin()] < 2e-2 and WRONG[-1] > 1e-3


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "radar.1": "back to the harbour",
        "open.5": "try this",
        "clock.1": "a trap with angles",
        "sure.4": "8 m of error from a 1 m sensor?",
        "sure.9": "a good sensor can hurt you twice",
    }

    # ============================================================ shared pictures
    def antenna(self, at, k=1.0, color=WHITE):
        """The radar from above: a small tower with a turning bar."""
        return VGroup(Circle(.2, color=color, fill_color=GREY_D, fill_opacity=1, stroke_width=5), Line([-.42, 0, 0], [.42, 0, 0], color=color, stroke_width=10).rotate(PI / 3)).scale(k).move_to(pic(at))

    def tower(self, at, k=1.0):
        """The radar from the side."""
        g = VGroup(Polygon([-.35, 0, 0], [.35, 0, 0], [.15, 2, 0], [-.15, 2, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4),
                   ArcBetweenPoints(np.array([.2, 1.9, 0]), np.array([.2, 2.9, 0]), angle=-2.0, color=WHITE, stroke_width=9))
        return g.scale(k, about_point=ORIGIN).shift(pic(at))

    def water(self, y0=-3.1, y1=2.8, x0=-6.6, x1=6.6):
        m = Rectangle(width=x1 - x0, height=y1 - y0, stroke_width=0, fill_color=SEA, fill_opacity=.75).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        m.audit_ok = True
        return m

    def fog(self, op=.35, seed=4):
        rng = np.random.default_rng(seed)
        g = VGroup(*[Ellipse(width=w, height=.35 * w, stroke_width=0, fill_color=GREY_B, fill_opacity=op * .5).move_to([x, y, 0]) for x, y, w in zip(rng.uniform(-4.5, 4.5, 12), rng.uniform(-1.6, 1.9, 12), rng.uniform(2, 3.6, 12))])
        g.audit_ok = True
        return g

    def arcs(self, o, deg, n=3, color=MEAS, r0=.7, dr=.45, half=.35):
        return VGroup(*[Arc(radius=r0 + dr * k, start_angle=np.radians(deg) - half, angle=2 * half, arc_center=pic(o), color=color, stroke_width=6) for k in range(n)])

    def braking(self, xr=(0, 100), yr=(0, 100), o=(-5.4, -2.3), w=6.6, hh=4.4, xt=(50, 100), yt=(25, 100)):
        """The braking rule as a chart."""
        g, P = self.graph(xr, yr, yt, xname="km/h", o=o, w=w, h=hh, yname="metres")
        for v in xt:
            g.add(txt(str(v), 30, GREY_B).move_to(P(v, yr[0]) + .35 * DOWN))
        g[-len(xt) - 2].shift(1.5 * RIGHT)
        v = np.linspace(*xr, 90)
        return g, P, self.curve(P, v, brake(v), CURVE, 7)

    def tangent(self, P, a, b, color=LINE):
        return Line(P(a, 25 + (a - 50)), P(b, 25 + (b - 50)), color=color, stroke_width=7)

    def bars_of(self, x, lo, hi, n, o, w, hgt, color, turn=False, peak=None):
        """A histogram along a line."""
        c, e = np.histogram(x, n, (lo, hi))
        c = c / (peak or c.max())
        k = w / (hi - lo)
        g = VGroup()
        for q, a, b in zip(c, e[:-1], e[1:]):
            if q > .004:
                g.add(Rectangle(width=k * (b - a) * .92, height=max(hgt * q, .02), stroke_width=0, fill_color=color, fill_opacity=.9).move_to([o[0] + k * ((a + b) / 2 - lo), o[1] + hgt * q / 2, 0]))
        g.audit_ok = True
        if turn:
            g.rotate(PI / 2, about_point=pic(o))
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.water()), FadeIn(b := self.boat((3.6, .6), 1.6, 200))], rt=.4)
        t.at("You can't see the water", FadeIn(self.fog(.8)), b.animate.set_opacity(.12))
        t.at("there's a radar", FadeIn(self.antenna((-4.6, -1.4), 1.8)))
        t.at("short pulses", LaggedStart(*[FadeIn(a) for a in self.arcs((-4.6, -1.4), 14, 8, r0=1.0, dr=.85, half=.22)], lag_ratio=.25), rt=1.6)
        t.at("an echo comes back", FadeIn(self.arcs((3.3, .4), 193, 3, GREEN, r0=.9, dr=.6, half=.3)))

    def p_open_2(self, t):
        a, b = np.array([-4.6, -1.8, 0]), np.array([3.2, 1.2, 0])
        self.show([FadeIn(self.antenna(a, 1.6)), FadeIn(self.boat(b, 1.4, 200))], rt=.4)
        t.at("How far away", Create(Line(a, b, color=MEAS, stroke_width=7)), FadeIn(T("how far", -1.7, .7, 46, MEAS)))
        t.at("in which direction", Create(DashedLine(a, a + [4.5, 0, 0], color=GREY_B, stroke_width=4)), Create(Arc(radius=2.2, start_angle=0, angle=np.arctan2(3.0, 7.8), arc_center=a, color=EST, stroke_width=8)), FadeIn(T("which direction", .7, -1.2, 46, EST)))
        t.at("That's all", FadeIn(T("a distance and an angle", 0, -2.7, 46)))

    def p_open_3(self, t):
        o = (-1.0, -1.8)
        self.show([FadeIn(self.cross_axes(o, (4.4, 3.6), ("east", "north"), back=.25)), FadeIn(self.boat((2.0, .6), 1.4, 20))], rt=.4)
        t.at("so many metres east", FadeIn(self.span([-1.0, -2.2, 0], [2.0, -2.2, 0], EST)))
        t.at("so many metres north", FadeIn(self.span([-1.4, -1.8, 0], [-1.4, .6, 0], EST)))
        t.at("and how fast", FadeIn(arrow2([2.9, .95, 0], [4.6, 1.55, 0], GREEN, sw=9)))
        t.at("speaks one language", FadeIn(T("radar: distance, angle", -4.2, 2.3, 34, MEAS)))
        t.at("speaks another one", FadeIn(T("map: east, north", -4.2, 1.6, 34, EST)))

    def p_open_4(self, t):
        self.show([FadeIn(T("module 5", 0, 2.55, 36, GREY_A))], rt=.4)
        t.at("you built a filter", FadeIn(VGroup(*self.flow([["predict"], ["compare"], ["correct"]], 1.2, w=3.2, size=40))))
        t.at("F for the motion", FadeIn(tex(r"\mathbf x_{\text{new}} = \mathbf F\,\mathbf x", size=76, color=EST).move_to([-3.3, -.8, 0])))
        t.at("H for the sensor", FadeIn(tex(r"\mathbf z = \mathbf H\,\mathbf x", size=76, color=MEAS).move_to([3.3, -.8, 0])))
        t.at("Straight lines only", FadeIn(T("straight lines only", 0, -2.2, 50, RED)))

    def p_open_5(self, t):
        self.show([], rt=.2)
        t.at("a distance as a matrix", FadeIn(tex(r"\text{distance} \;=\; \begin{bmatrix} ? & ? \end{bmatrix}\begin{bmatrix} \text{east} \\ \text{north}\end{bmatrix}", size=76).move_to([0, .4, 0])))

    def p_open_6(self, t):
        self.show([], rt=.2)
        t.at("squares in it", FadeIn(tex(r"\sqrt{\text{east}^2 + \text{north}^2}", size=84, color=MEAS).move_to([0, 1.7, 0])))
        t.at("Gravity gets weaker", FadeIn(tex(r"\frac{\mu}{r^2}", size=96).move_to([-3.4, -.6, 0])), FadeIn(T("gravity", -3.4, -2.1, 40)))
        t.at("a sine and a cosine", FadeIn(tex(r"\sin\theta,\ \cos\theta", size=76).move_to([3.2, -.6, 0])), FadeIn(T("a turning satellite", 3.2, -2.1, 40)))

    def p_open_7(self, t):
        self.show([], rt=.2)
        t.at("nineteen sixties", FadeIn(T("1960s", -4.6, 1.9, 60, EST)))
        t.at("extended Kalman filter", FadeIn(T("extended Kalman filter", 1.2, 1.9, 56)))
        t.at("or E K F", FadeIn(T("EKF", 1.2, .7, 76, EST)))
        t.at("more than one hundred flights", FadeIn(sat((-3.2, -1.4, 0), 1.8)), FadeIn(T("Space Shuttle: 100+ flights", 1.6, -1.4, 42)))

    def p_open_8(self, t):
        self.goals(t, ["See what a curve does to a bell", "Build the filter for the ship", "Find its weak spots, before they find you"],
                   ["goes wrong with curves", "build the filter", "weak spots"], "After this lecture, you can", 42, .7)

    # ============================================================ 1 - bend
    def p_bend_1(self, t):
        self.show([FadeIn(Rectangle(width=13.2, height=1.1, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([0, -1.6, 0])), FadeIn(c := self.car(-5.4, -1.6).scale(1.3))], rt=.4)
        t.at("rolls when you brake", c.animate.move_to([2.2, -1.6, 0]), rt=1.6)
        t.at("divide it by ten", FadeIn(tex(r"\frac{v}{10}", size=96, color=EST).move_to([-3.0, 1.1, 0])))
        t.at("multiply the result", FadeIn(tex(r"\frac{v}{10}\cdot\frac{v}{10}", size=96, color=EST).move_to([1.6, 1.1, 0])))
        t.at("the braking distance", FadeIn(self.span([-5.4, -2.5, 0], [2.2, -2.5, 0], CURVE)), FadeIn(T("metres", 3.6, -2.5, 40, CURVE)))

    def p_bend_2(self, t):
        g, P, c = self.braking()
        self.show([FadeIn(g)], rt=.4)
        t.at("twenty five metres", FadeIn(Dot(P(50, 25), radius=.14, color=EST)), FadeIn(T("50 km/h: 25 m", 4.0, 1.4, 44)))
        t.at("one hundred metres", FadeIn(Dot(P(100, 100), radius=.14, color=EST)), FadeIn(T("100 km/h: 100 m", 4.0, .5, 44)))
        t.at("That's a curve", Create(c), rt=1.2)

    def p_bend_3(self, t):
        self.show([], rt=.2)
        t.at("a good one", FadeIn(T("50 km/h, sigma 2", 0, 2.1, 50, EST)))
        t.at("a small bell", FadeIn(self.bell((0, -1.3), .45, 2.6, CLOUD, fill=(-3.4, 3.4))), FadeIn(Line([-5, -1.3, 0], [5, -1.3, 0], color=GREY_B, stroke_width=4)), FadeIn(T("50", 0, -1.8, 40)))
        t.at("about the braking distance", FadeIn(T("and the braking distance?", 0, -2.7, 46, MEAS)))

    def sent(self, v, b, s, lo, hi):
        """The bell of speeds under the curve, the bell of distances beside it."""
        o, w, hh = (-3.2, -1.1), 6.4, 3.8
        g, P = self.chart(o, w, hh, (0, 100), (0, 100))
        c = self.curve(P, np.linspace(0, 100, 90), brake(np.linspace(0, 100, 90)), CURVE, 7)
        n = 60
        under = self.bars_of(v, 0, 100, n, (0, 0), w, 1.35, EST).flip(RIGHT, about_point=ORIGIN).shift([o[0], o[1] - .12, 0])
        beside = self.bars_of(b, 0, 100, n, (0, 0), hh, 2.6, MEAS)
        beside.rotate(PI / 2, about_point=ORIGIN).shift([o[0] - .12, o[1], 0])
        return g, P, c, under, beside

    def p_bend_4(self, t):
        g, P, c, u, b = self.sent(V2, B2, 2, 40, 60)
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("ten thousand possible speeds", FadeIn(u), FadeIn(T("speeds", 1.9, -2.2, 38, EST)))
        t.at("what comes out", FadeIn(b), FadeIn(T("distances", -5.0, .85, 38, MEAS)))
        t.at("It's a bell again", FadeIn(T("a bell again", 4.9, 1.2, 46, GREEN)))
        t.at("almost straight", FadeIn(Circle(.42, color=EST, stroke_width=6).move_to(P(50, 25))))

    def p_bend_5(self, t):
        g, P, c, u, b = self.sent(V15, B15, 15, 0, 100)
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("sigma is fifteen", FadeIn(u), FadeIn(T("sigma 15", 4.6, -2.0, 40, EST)))
        t.at("through the same rule", FadeIn(b), FadeIn(T("distances", -5.0, 2.4, 38, MEAS)))

    def lop(self):
        """The distances of the bad speedometer as a wide histogram."""
        b = self.bars_of(B15, 0, 90, 60, (-5.6, -1.7), 11.2, 3.4, MEAS)
        g = VGroup(Line([-5.6, -1.7, 0], [5.8, -1.7, 0], color=GREY_B, stroke_width=4))
        for v in (0, 25, 50, 75):
            g.add(txt(str(v), 32, GREY_B).move_to([-5.6 + 11.2 * v / 90, -2.05, 0]))
        return g.add(txt("metres", 32, GREY_B).move_to([5.0, -2.05, 0])), b

    def p_bend_6(self, t):
        g, b = self.lop()
        self.show([FadeIn(g), FadeIn(b)], rt=.6)
        t.at("still a bell", FadeIn(T("Is this still a bell?", 2.4, 2.0, 50, EST)))

    def p_bend_7(self, t):
        g, b = self.lop()
        self.show([FadeIn(g), FadeIn(b)], rt=.4)
        t.at("It's lopsided", FadeIn(T("lopsided", 3.2, 2.2, 52, EST)))
        t.at("it's cut short", FadeIn(arrow2([-6.0, .6, 0], [-5.4, -.5, 0], RED, sw=8)), FadeIn(T("cut short", -5.4, 1.1, 38, RED)))
        t.at("a long tail", FadeIn(arrow2([4.0, .3, 0], [4.0, -1.3, 0], RED, sw=8)), FadeIn(T("a long tail", 4.0, .7, 38, RED)))

    def p_bend_8(self, t):
        g, b = self.lop()
        at = lambda v: -5.6 + 11.2 * v / 90                                      # noqa: E731
        self.show([FadeIn(g), FadeIn(b.set_opacity(.45)), FadeIn(DashedLine([at(25), -1.7, 0], [at(25), 2.0, 0], color=EST, stroke_width=6)), FadeIn(T("25", at(25) - .5, 2.3, 44, EST))], rt=.4)
        t.at("more than twenty seven", FadeIn(Line([at(B15.mean()), -1.7, 0], [at(B15.mean()), 2.0, 0], color=RED, stroke_width=8)), FadeIn(T("27.2", at(27.2) + .75, 2.3, 44, RED)))
        t.at("isn't the curve of the average", FadeIn(T("average of the curve", 3.6, 1.3, 38, RED)), FadeIn(tex(r"\ne", size=60).move_to([3.6, .65, 0])), FadeIn(T("curve of the average", 3.6, 0, 38, EST)))

    def p_bend_9(self, t):
        self.show([], rt=.2)
        t.at("a middle and a width", FadeIn(self.bell((-4.4, .4), .5, 1.6)), FadeIn(tex(r"\hat{\mathbf x},\ \mathbf P", size=64, color=EST).move_to([-4.4, -.4, 0])))
        t.at("through a straight line", FadeIn(Line([-1.6, .6, 0], [1.0, 2.1, 0], color=LINE, stroke_width=8)), FadeIn(self.bell((4.2, .9), .5, 1.3, GREEN)))
        t.at("through a curve", FadeIn(VMobject(color=CURVE, stroke_width=8).set_points_smoothly([[-1.6, -2.1, 0], [-.3, -1.8, 0], [.6, -1.1, 0], [1.0, -.3, 0]])),
             FadeIn(self.bars_of(B15, 0, 90, 40, (2.7, -2.2), 3.4, 1.4, RED)))
        t.at("the whole story", FadeIn(T("not the whole story", 4.2, -2.75, 36, RED)))

    def p_bend_10(self, t):
        g, P, c = self.braking(o=(-5.4, -2.3), w=5.6)
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("If the bell is narrow", FadeIn(self.zone(P, 47, 53, 0, 100, GREEN, .4)), FadeIn(T("narrow: fine", 3.7, 1.4, 46, GREEN)))
        t.at("how curved the world is", FadeIn(self.zone(P, 20, 80, 0, 100, RED, .22)), FadeIn(T("wide: trouble", 3.7, .5, 46, RED)))
        t.at("inside your uncertainty", FadeIn(T("how curved is it", 3.6, -.9, 38, EST)), FadeIn(T("inside your uncertainty?", 3.6, -1.55, 38, EST)))

    # ============================================================ 2 - tangent
    def p_tangent_1(self, t):
        self.show([FadeIn(self.globe((-3.6, -.1), 2.2, land=True))], rt=.4)
        t.at("a flat map", FadeIn(s := Square(2.6, color=EST, stroke_width=6, fill_color=GREY_D, fill_opacity=.6).move_to([3.4, .3, 0])), FadeIn(VGroup(*[Line([2.1, y, 0], [4.7, y + d, 0], color=GREY_B, stroke_width=4) for y, d in ((-.5, .4), (.5, .2))], *[Line([x, -1.0, 0], [x + .2, 1.6, 0], color=GREY_B, stroke_width=4) for x in (2.7, 3.7)])))
        t.at("almost flat", FadeIn(Square(.25, color=EST, stroke_width=5).move_to([-3.2, .4, 0])), FadeIn(DashedLine([-3.0, .45, 0], [2.0, .9, 0], color=EST, stroke_width=4)), FadeIn(T("almost flat", 3.4, -1.7, 44, EST)))

    def p_tangent_2(self, t):
        self.show([], rt=.2)
        for k, (cue, w) in enumerate((("fifty kilometres per hour", 45), ("Closer.", 15), ("And closer", 4))):
            o = np.array([-4.4 + 4.4 * k, 0, 0])
            v = np.linspace(50 - w, 50 + w, 60)
            c = VMobject(color=CURVE, stroke_width=8).set_points_as_corners([o + np.array([1.7 * (a - 50) / w, 1.45 * (brake(a) - 25) / w, 0]) for a in v if abs(1.45 * (brake(a) - 25) / w) < 1.9])
            t.at(cue, FadeIn(Square(3.9, color=GREY_B, stroke_width=5).move_to(o)), FadeIn(c), FadeIn(Dot(o, radius=.13, color=EST)), FadeIn(T(f"± {w} km/h", o[0], -2.5, 40)))
        t.at("looks like a line", FadeIn(T("a line", 4.4, 2.4, 44, LINE)))

    def p_tangent_3(self, t):
        g, P, c = self.braking()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("It's the tangent", Create(self.tangent(P, 27, 92)), FadeIn(T("the tangent", 4.0, 1.4, 48, LINE)))
        t.at("in one point", FadeIn(Dot(P(50, 25), radius=.15, color=EST)))
        t.at("the steepness is exactly one", FadeIn(T("steepness 1", 4.0, .2, 46)))
        t.at("One kilometre per hour more", FadeIn(T("1 km/h more: 1 m more", 3.8, -.7, 36)))

    def p_tangent_4(self, t):
        g, P, c = self.braking()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.tangent(P, 27, 92)), FadeIn(Dot(P(50, 25), radius=.15, color=EST))], rt=.4)
        t.at("You drive fifty two", FadeIn(T("52 km/h", 4.2, 1.4, 52, EST)))
        t.at("what does the line say", FadeIn(T("the line: ?", 4.2, .3, 44, LINE)))
        t.at("what does the curve say", FadeIn(T("the curve: ?", 4.2, -.5, 44, CURVE)))

    def p_tangent_5(self, t):
        self.show([], rt=.2)
        t.at("The line says", FadeIn(T("the line:", -4.0, 1.5, 48, LINE)))
        t.at("twenty five plus two", FadeIn(T("25 + 2 = 27 m", 1.0, 1.5, 52, LINE)))
        t.at("The curve says", FadeIn(T("the curve:", -4.0, .3, 48, CURVE)), FadeIn(T("27.04 m", 1.0, .3, 52, CURVE)))
        t.at("four centimetres", FadeIn(T("4 cm apart", 0, -1.7, 56, GREEN)))

    def p_tangent_6(self, t):
        g, P, c = self.braking()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.tangent(P, 27, 92))], rt=.4)
        t.at("fifty five metres", FadeIn(Dot(P(80, 55), radius=.14, color=LINE)), FadeIn(T("the line: 55 m", 4.0, .6, 42, LINE)))
        t.at("sixty four", FadeIn(Dot(P(80, 64), radius=.14, color=CURVE)), FadeIn(T("the curve: 64 m", 4.0, 1.4, 42, CURVE)))
        t.at("wrong by nine metres", FadeIn(Line(P(80, 55), P(80, 64), color=RED, stroke_width=9)), FadeIn(T("9 m wrong", 4.0, -.5, 50, RED)))

    def p_tangent_7(self, t):
        o = np.array([-1.2, -.6, 0])
        f = lambda x: o + np.array([x, .28 * x + .16 * x * x, 0])                # noqa: E731
        self.show([FadeIn(VMobject(color=CURVE, stroke_width=8).set_points_smoothly([f(x) for x in np.linspace(-3.6, 3.4, 40)]))], rt=.4)
        t.at("your best guess", FadeIn(Dot(o, radius=.17, color=EST)), FadeIn(T("best guess", o[0] + .3, -1.4, 42, EST)))
        t.at("a straight line there", Create(Line(o - np.array([3.2, .9, 0]), o + np.array([3.6, 1.0, 0]), color=LINE, stroke_width=8)))
        t.at("do your statistics", FadeIn(self.bell(o, .55, 1.5, EST).rotate(np.arctan(.28), about_point=o)), FadeIn(T("the bell sits on the line", 3.4, -2.3, 42, LINE)))

    def p_tangent_8(self, t):
        self.show([], rt=.2)
        t.at("we should say it", FadeIn(T("the assumption", 0, 2.0, 50, EST)))
        t.at("close to your guess", FadeIn(T("the truth is close to the guess", 0, .6, 52)))
        t.at("It never checks it", FadeIn(T("the filter never checks this", 0, -1.4, 48, RED)))

    def p_tangent_9(self, t):
        f = lambda x: np.array([x, -2.4 + .044 * (x + 5) ** 2, 0])          # noqa: E731
        s = lambda x: .088 * (x + 5)                                    # noqa: E731
        xs = (-3.0, -.6, 1.8, 3.6)
        d = lambda x, L=1.5: np.array([1, s(x), 0]) / np.hypot(1, s(x)) * L      # noqa: E731
        self.show([FadeIn(VMobject(color=CURVE, stroke_width=8).set_points_smoothly([f(x) for x in np.linspace(-5, 5.0, 60)]))], rt=.4)
        ln = lambda x: VGroup(Line(f(x) - d(x), f(x) + d(x), color=LINE, stroke_width=8), Dot(f(x), radius=.14, color=EST))   # noqa: E731
        t.at("When the guess moves", FadeIn(ln(xs[0])))
        t.at("In every step", LaggedStart(*[FadeIn(ln(x)) for x in xs[1:]], lag_ratio=.5), rt=1.8)
        t.at("while it flies", FadeIn(T("new slopes in every step", -2.4, 1.9, 44, LINE)))

    def p_tangent_10(self, t):
        self.show([], rt=.2)
        t.at("the world is curved", FadeIn(T("the world is curved", 0, 1.5, 50, CURVE)))
        t.at("treat it as straight", FadeIn(T("near the best guess: straight", 0, .2, 50, LINE)))
        t.at("a better guess", FadeIn(T("better guess, new line", 0, -1.2, 50, EST)))

    # ============================================================ 3 - roads
    def box2(self, name, a, b, y, color):
        r = RoundedRectangle(width=2.2, height=1.5, corner_radius=.15, color=color, stroke_width=6).move_to([0, y, 0])
        return VGroup(r, tex(name, size=84, color=color).move_to(r), arrow2([-2.6, y, 0], [-1.25, y, 0], WHITE), arrow2([1.25, y, 0], [2.6, y, 0], WHITE), txt(a, 38).move_to([-4.5, y, 0]), txt(b, 38).move_to([4.5, y, 0]))

    def p_roads_1(self, t):
        self.show([FadeIn(T("motion and sensor", 0, 2.5, 38, GREY_A))], rt=.4)
        t.at("The motion is a function", FadeIn(self.box2("f", "ship now", "ship later", 1.1, CURVE)))
        t.at("The sensor is a function", FadeIn(self.box2("h", "ship now", "radar shows", -1.3, CURVE)))

    def p_roads_2(self, t):
        self.show([], rt=.2)
        t.at("called capital F", FadeIn(tex(r"\mathbf F = \text{slope of } f", size=80, color=LINE).move_to([0, 1.7, 0])))
        t.at("called capital H", FadeIn(tex(r"\mathbf H = \text{slope of } h", size=80, color=LINE).move_to([0, .3, 0])))
        t.at("were the world itself", FadeIn(T("module 5: the world itself", 0, -1.4, 42, GREY_A)))
        t.at("only the straight lines", FadeIn(T("now: lines that touch it", 0, -2.2, 42, LINE)))

    def p_roads_3(self, t):
        self.show([], rt=.2)
        t.at("the curve and the line", FadeIn(tex(r"f,\ h", size=110, color=CURVE).move_to([-3, 1.2, 0])), FadeIn(tex(r"\mathbf F,\ \mathbf H", size=110, color=LINE).move_to([3, 1.2, 0])))
        t.at("When do you use", FadeIn(T("when which one?", 0, -1.2, 56, EST)))

    def p_roads_4(self, t):
        f = lambda x: np.array([x, -1.6 + .3 * (x + 2.6) ** 2 * .5, 0])          # noqa: E731
        self.show([FadeIn(VMobject(color=CURVE, stroke_width=8).set_points_smoothly([f(x) for x in np.linspace(-2.6, 2.6, 30)]))], rt=.4)
        t.at("your best guess", FadeIn(Dot([.6, -2.5, 0], radius=.16, color=EST)), FadeIn(T("one number", 2.4, -2.5, 38, EST)))
        t.at("through any curve", Create(DashedLine([.6, -2.3, 0], f(.6), color=EST, stroke_width=5)), Create(DashedLine(f(.6), [-3.4, f(.6)[1], 0], color=EST, stroke_width=5)), FadeIn(Dot([-3.6, f(.6)[1], 0], radius=.16, color=EST)))
        t.at("it's exact", FadeIn(T("easy and exact", -2.8, 2.2, 48, GREEN)))

    def p_roads_5(self, t):
        self.show([], rt=.2)
        t.at("your uncertainty", FadeIn(self.bell((-4.0, .1), .55, 1.8, EST)), FadeIn(T("a width", -4.0, -.5, 42, EST)))
        t.at("doesn't fit through", FadeIn(m := VMobject(color=CURVE, stroke_width=8).set_points_smoothly([[-.6, .2, 0], [.8, .5, 0], [1.8, 1.3, 0], [2.2, 2.3, 0]])), FadeIn(strike(m)))
        t.at("has to take the line", FadeIn(Line([-.6, -2.3, 0], [2.4, -1.0, 0], color=LINE, stroke_width=8)), FadeIn(T("take the line", 4.6, -1.6, 42, LINE)))

    def two(self):
        a = VGroup(T("the guess", -4.2, 1.6, 48, EST), arrow2([-1.7, 1.6, 0], [.4, 1.6, 0], CURVE, sw=9), T("the curve  f, h", 3.4, 1.6, 48, CURVE))
        b = VGroup(T("the uncertainty", -4.2, -.6, 46, EST), arrow2([-1.7, -.6, 0], [.4, -.6, 0], LINE, sw=9), T("the line  F, H", 3.4, -.6, 48, LINE))
        return a, b

    def p_roads_6(self, t):
        a, b = self.two()
        self.show([], rt=.2)
        t.at("there are two roads", FadeIn(T("two roads", 0, -2.4, 50)))
        t.at("takes the curve", FadeIn(a))
        t.at("takes the line", FadeIn(b))

    XM = r"\hat{\mathbf x}^-"
    XP = r"\hat{\mathbf x}^+"

    def p_roads_7(self, t):
        self.show([], rt=.2)
        t.at("the prediction", FadeIn(T("predict", 0, 2.3, 44, GREY_A)))
        t.at("f of the old guess", FadeIn(tex(self.XM + r" = ", "f", r"(" + self.XP + ")", size=92).move_to([0, 1.0, 0]).set_color_by_tex("f", CURVE)))
        t.at("F times P times F transpose", FadeIn(tex(r"\mathbf P^- = ", r"\mathbf F", r"\,\mathbf P^+", r"\mathbf F^{\mathsf T}", r"+ \mathbf Q", size=92).move_to([0, -.9, 0])))
        t.at("the same as in module five", FadeIn(T("as in module 5", 0, -2.3, 40, GREY_A)))

    def p_roads_8(self, t):
        self.show([], rt=.2)
        t.at("What did we expect", FadeIn(tex(r"h(" + self.XM + ")", size=96, color=CURVE).move_to([0, 1.5, 0])))
        t.at("The measurement minus", FadeIn(tex(r"\boldsymbol\nu = \mathbf z - h(" + self.XM + ")", size=96).move_to([0, -.3, 0])))
        t.at("the innovation", FadeIn(T("the surprise, the innovation", 0, -1.9, 46, EST)))

    def p_roads_9(self, t):
        self.show([], rt=.2)
        t.at("S is H times P", FadeIn(tex(r"\mathbf S = \mathbf H\,\mathbf P^-\mathbf H^{\mathsf T} + \mathbf R", size=80).move_to([0, 2.0, 0])))
        t.at("The gain is P", FadeIn(tex(r"\mathbf K = \mathbf P^-\mathbf H^{\mathsf T}\,\mathbf S^{-1}", size=80).move_to([0, .6, 0])))
        t.at("the new guess is the old", FadeIn(tex(self.XP + " = " + self.XM + r" + \mathbf K\,\boldsymbol\nu", size=80, color=EST).move_to([0, -.8, 0])))
        t.at("H is a slope", FadeIn(T("only here, H is a slope", 0, -2.3, 44, LINE)))

    def p_roads_10(self, t):
        self.show([], rt=.2)
        t.at("What happens", FadeIn(Line([-3.4, -1.4, 0], [3.4, 1.4, 0], color=CURVE, stroke_width=9)), FadeIn(T("f and h are straight: what now?", 0, 2.3, 48, EST)))

    def p_roads_11(self, t):
        self.show([FadeIn(Line([-3.4, -1.0, 0], [3.4, 1.6, 0], color=CURVE, stroke_width=16))], rt=.4)
        t.at("the line itself", Create(Line([-3.4, -1.0, 0], [3.4, 1.6, 0], color=LINE, stroke_width=6)))
        t.at("the filter of module five", FadeIn(T("= the filter of module 5", 0, 2.3, 48, GREEN)))
        t.at("the old one", FadeIn(T("the old filter, on a tangent", 0, -2.3, 46, EST)))

    def p_roads_12(self, t):
        a, b = self.two()
        self.show([], rt=.2)
        t.at("The guess rides", FadeIn(a))
        t.at("the uncertainty rides", FadeIn(b))

    # ============================================================ 4 - radar
    KM = .0092
    RO = np.array([2.1, -1.4, 0])

    def m2(self, x, o=None, k=None):
        o, k = self.RO if o is None else pic(o), k or self.KM
        return o + k * np.array([x[0], x[1], 0])

    def harbour(self, ship=True):
        g = VGroup(self.cross_axes(self.RO, (3.4, 3.4), ("east", "north"), back=.3), self.antenna(self.RO, 1.2))
        g.add(DashedLine(self.RO, self.RO + 6.9 * LEFT, color=GREY_D, stroke_width=4))
        return VGroup(g, self.boat(self.m2(SHIP), 1.1, np.degrees(np.arctan2(-2, 10)))) if ship else g

    def p_radar_1(self, t):
        self.show([], rt=.2)
        r = [("How far east", "how far east", EST), ("how far north", "how far north", EST), ("speed to the east", "speed to the east", GREEN), ("speed to the north", "speed to the north", GREEN)]
        for k, (cue, s, c) in enumerate(r):
            t.at(cue, FadeIn(T(s, -2.6, 1.8 - 1.1 * k, 46, c)), rt=.6)
        t.at("we call it x", FadeIn(tex(r"\mathbf x = \begin{bmatrix} p_x \\ p_y \\ v_x \\ v_y \end{bmatrix}", size=72).move_to([3.4, .1, 0])))

    def p_radar_2(self, t):
        p = self.m2(SHIP)
        self.show([FadeIn(self.harbour(False))], rt=.4)
        t.at("six hundred metres", FadeIn(self.span(self.RO + .3 * DOWN, [p[0], self.RO[1] - .3, 0], EST)), FadeIn(T("600 m", -.4, -2.2, 40, EST)))
        t.at("three hundred metres", FadeIn(self.span([p[0], self.RO[1], 0], p + .1 * DOWN, EST)), FadeIn(T("300 m", p[0] + .9, -.3, 40, EST)))
        t.at("It sails to the east", FadeIn(self.boat(p, 1.1, -11)), FadeIn(arrow2(p + [.9, -.18, 0], p + [2.7, -.54, 0], GREEN, sw=8)), FadeIn(T("10 m/s east, 2 m/s south", -2.2, 2.4, 38, GREEN)))

    def triangle(self):
        p = self.m2(SHIP)
        c = np.array([p[0], self.RO[1], 0])
        return p, c, VGroup(Line(self.RO, c, color=GREY_A, stroke_width=6), Line(c, p, color=GREY_A, stroke_width=6))

    def p_radar_3(self, t):
        p, c, g = self.triangle()
        self.show([FadeIn(self.harbour())], rt=.4)
        t.at("a right triangle", Create(g))
        t.at("Six hundred on one side", FadeIn(T("600", -.4, -1.85, 42)))
        t.at("three hundred on the other", FadeIn(T("300", p[0] - .5, -.2, 42)))
        t.at("the long side", Create(Line(self.RO, p, color=MEAS, stroke_width=8)))
        t.at("Six hundred and seventy", FadeIn(T("670.8 m", .3, .75, 48, MEAS)))

    def p_radar_4(self, t):
        p = self.m2(SHIP)
        self.show([FadeIn(self.harbour()), FadeIn(Line(self.RO, p, color=MEAS, stroke_width=6))], rt=.4)
        t.at("the one to the east", Create(Line(self.RO, self.RO + 3 * RIGHT, color=EST, stroke_width=9)), FadeIn(T("0°", 4.2, -1.85, 40, EST)))
        t.at("north is ninety", FadeIn(T("90°", 2.75, 1.0, 40)))
        t.at("west is one hundred and eighty", FadeIn(T("180°", -2.4, -1.85, 40)))
        t.at("one hundred and fifty three", Create(Arc(radius=1.35, start_angle=0, angle=h(SHIP)[1], arc_center=self.RO, color=EST, stroke_width=9)), FadeIn(T("153°", .4, .55, 52, EST)))

    def p_radar_5(self, t):
        self.show([], rt=.2)
        t.at("with two inputs", FadeIn(self.mono("arctan2(north, east)", 0, 2.1, 50, EST)))
        o = np.array([0, -1.0, 0])
        t.at("not only their ratio", FadeIn(self.cross_axes(o, (2.0, 1.5), ("", ""), back=1.0)))
        t.at("north west", FadeIn(arrow2(o, o + [-2.4, 1.2, 0], MEAS, sw=9)), FadeIn(T("north west", -4.6, .3, 40, MEAS)))
        t.at("south east", FadeIn(arrow2(o, o + [2.4, -1.2, 0], CLOUD, sw=9)), FadeIn(T("south east", 4.6, -2.2, 40, CLOUD)))
        t.at("the right corner", FadeIn(T("both signs: the right corner", 2.0, -2.85, 36, GREEN)))

    def p_radar_6(self, t):
        self.show([], rt=.2)
        t.at("our function h", FadeIn(tex(r"h", size=110, color=CURVE).move_to([0, .3, 0])), FadeIn(RoundedRectangle(width=2, height=2.4, corner_radius=.2, color=CURVE, stroke_width=6).move_to([0, .3, 0])))
        t.at("Four numbers go in", FadeIn(tex(r"\begin{matrix} p_x \\ p_y \\ v_x \\ v_y \end{matrix}", size=64).move_to([-4, .3, 0])), FadeIn(arrow2([-3.0, .3, 0], [-1.2, .3, 0], WHITE)))
        t.at("two numbers come out", FadeIn(arrow2([1.2, .3, 0], [2.6, .3, 0], WHITE)))
        t.at("Distance and bearing", FadeIn(T("distance", 4.4, .9, 46, MEAS)), FadeIn(T("bearing", 4.4, -.3, 46, EST)))

    def p_radar_7(self, t):
        self.show([], rt=.2)
        o, d = np.array([-5.2, -1.6, 0]), 7.0
        a = np.radians(18)
        u, v = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        self.play(FadeIn(self.antenna(o, 1.3)), FadeIn(Line(o, o + d * u, color=GREY_B, stroke_width=4)), run_time=.4)
        t.at("five metres", FadeIn(Line(o + (d - .6) * u, o + (d + .6) * u, color=MEAS, stroke_width=12)), FadeIn(T("± 5 m", *(o + (d + 1.6) * u)[:2], 44, MEAS)))
        t.at("half a degree", FadeIn(T("± 0.5°", -2.4, -1.5, 44, EST)), FadeIn(Polygon(o, o + d * u + .7 * v, o + d * u - .7 * v, stroke_width=0, fill_color=EST, fill_opacity=.3)))
        t.at("six metres", FadeIn(Line(o + d * u - .7 * v, o + d * u + .7 * v, color=EST, stroke_width=12)), FadeIn(T("6 m to the side", *(o + d * u + 1.3 * v)[:2], 40, EST)))
        t.at("worse and worse", FadeIn(T("far away: worse", 3.2, -2.3, 42, RED)))

    def p_radar_8(self, t):
        self.show([], rt=.2)
        t.at("with constant speed", FadeIn(VGroup(*[self.boat((-5 + 3.2 * k, 1.3), 1.0).set_opacity(.3 + .23 * k) for k in range(4)])))
        t.at("the next position", FadeIn(T("new place = old place + speed × time", 0, -.3, 46)))
        t.at("F is exact", FadeIn(T("straight already: F is exact", 0, -1.9, 48, GREEN)))

    def p_radar_9(self, t):
        self.show([FadeIn(self.water(-.9, 2.8)), FadeIn(self.boat((-1.5, 1.0), 1.8, 8))], rt=.4)
        t.at("The wind pushes", FadeIn(VGroup(*[arrow2([-5.4, 1.9 - .6 * i, 0], [-3.6, 1.9 - .6 * i, 0], RED, sw=8) for i in range(3)])), FadeIn(T("the wind", -4.5, 2.4, 38, RED)))
        t.at("shakes the speed", FadeIn(T("wind → speed → place", 0, -1.6, 48)))
        t.at("work out this Q", FadeIn(tex(r"\mathbf Q = \ ?", size=84, color=EST).move_to([0, -2.6, 0])))

    def p_radar_10(self, t):
        self.show([], rt=.2)
        t.at("the motion is straight", FadeIn(T("the ship: a curved sensor", 0, 2.0, 46, MEAS)))
        t.at("For a satellite", FadeIn(T("a satellite: often a curved motion", 0, .9, 46, CLOUD)))
        t.at("You write down f", FadeIn(VGroup(*self.flow([["f and h"], ["slopes"], ["filter"]], -1.2, w=2.8, size=44))))

    # ============================================================ 5 - slopes
    def hollow(self, marks=()):
        """The table H: two rows, four columns, empty places."""
        g = VGroup()
        for i in range(2):
            for j in range(4):
                g.add(Square(1.05, color=GREY_B, stroke_width=4).move_to([-1.7 + 1.15 * j, .5 - 1.15 * i, 0]))
        return g

    def p_slopes_1(self, t):
        self.show([], rt=.2)
        t.at("So there was one slope", FadeIn(T("1 in, 1 out: 1 slope", 0, 1.3, 50)))
        t.at("four numbers in", FadeIn(T("4 in, 2 out: ? slopes", 0, -.6, 56, EST)))

    def p_slopes_2(self, t):
        g = self.hollow()
        self.show([], rt=.2)
        t.at("Two times four", FadeIn(T("2 × 4 = 8", 0, 2.3, 50, EST)))
        t.at("one row for each", FadeIn(g), FadeIn(T("distance", -4.2, .5, 40, MEAS)), FadeIn(T("bearing", -4.2, -.65, 40, MEAS)))
        t.at("one column for each", FadeIn(VGroup(*[tex(s, size=48).move_to([-1.7 + 1.15 * j, 1.4, 0]) for j, s in enumerate(("p_x", "p_y", "v_x", "v_y"))])))
        t.at("This table is H", FadeIn(tex(r"\mathbf H", size=100, color=LINE).move_to([4.6, 0, 0])))
        t.at("call it a Jacobian", FadeIn(T("Jacobian", 0, -2.3, 54, LINE)))

    def p_slopes_3(self, t):
        self.show([FadeIn(self.harbour())], rt=.4)
        p = self.m2(SHIP)
        t.at("push this input", FadeIn(arrow2(p + [.8, 0, 0], p + [2.0, 0, 0], EST, sw=10)), FadeIn(T("1 m to the east", -1.4, 2.4, 42, EST)))
        t.at("how many metres", Create(Line(self.RO, p, color=MEAS, stroke_width=7)), FadeIn(T("distance: how much?", -1.2, -2.2, 42, MEAS)))

    def p_slopes_4(self, t):
        o, p = np.array([-4.8, -1.6, 0]), np.array([1.6, .8, 0])
        u = (p - o) / np.linalg.norm(p - o)
        v = np.array([-u[1], u[0], 0])
        self.show([FadeIn(self.antenna(o, 1.3)), FadeIn(self.boat(p, 1.0, 20)), FadeIn(Line(o, p - .6 * u, color=GREY_B, stroke_width=5))], rt=.4)
        t.at("straight away from you", FadeIn(arrow2(p + .7 * u, p + 2.3 * u, MEAS, sw=10)))
        t.at("the distance grows", FadeIn(T("distance grows", 4.6, .6, 38, MEAS)))
        t.at("push it to the side", FadeIn(arrow2(p + .4 * v, p + 1.7 * v, EST, sw=10)))
        t.at("the direction changes", FadeIn(T("direction changes", -1.6, 2.3, 38, EST)))

    def p_slopes_5(self, t):
        o, p = np.array([-4.8, -1.6, 0]), np.array([1.6, .8, 0])
        u = (p - o) / np.linalg.norm(p - o)
        v = np.array([-u[1], u[0], 0])
        self.show([FadeIn(self.antenna(o, 1.3)), FadeIn(DashedLine(o, p + 2.6 * u, color=GREY_B, stroke_width=4)), FadeIn(Dot(p, radius=.12))], rt=.4)
        t.at("One points along", FadeIn(arrow2(p, p + 1.7 * u, WHITE, sw=10)))
        t.at("the other one across", FadeIn(arrow2(p, p + 1.7 * v, WHITE, sw=10)))
        t.at("Which one is which", FadeIn(T("which is which? how long?", 1.4, -1.6, 46, EST)))
        t.at("first derivation", FadeIn(T("derivation D1", 1.4, -2.5, 42, GREY_A)))

    def p_slopes_6(self, t):
        self.show([], rt=.2)
        t.at("how do you know", FadeIn(T("How do you know that it's right?", 0, .3, 54, EST)))

    def p_slopes_7(self, t):
        self.show([], rt=.2)
        t.at("A wrong sign", FadeIn(tex(r"-\;\longleftrightarrow\;+", size=110, color=RED).move_to([0, 1.7, 0])))
        t.at("doesn't crash", FadeIn(T("the program runs", 0, .1, 48)))
        t.at("a bit worse", FadeIn(T("the filter gets a bit worse", 0, -.9, 48)))
        t.at("everywhere else", FadeIn(T("you look everywhere else", 0, -2.0, 48, RED)))

    def nudge(self):
        o = np.array([-3.4, -.7, 0])
        f = lambda x: o + np.array([x, .45 * x + .22 * x * x, 0])                # noqa: E731
        return o, f, VMobject(color=CURVE, stroke_width=8).set_points_smoothly([f(x) for x in np.linspace(-2.4, 2.2, 40)])

    def p_slopes_8(self, t):
        o, f, c = self.nudge()
        self.show([FadeIn(c), FadeIn(Dot(o, radius=.13, color=EST))], rt=.4)
        t.at("a little bit up", FadeIn(Dot(f(1.4), radius=.14, color=MEAS)))
        t.at("a little bit down", FadeIn(Dot(f(-1.4), radius=.14, color=MEAS)))
        t.at("Take the difference", Create(Line(f(-1.4), f(1.4), color=MEAS, stroke_width=7)), FadeIn(tex(r"\frac{h(x+\varepsilon) - h(x-\varepsilon)}{2\,\varepsilon}", size=76, color=MEAS).move_to([3.2, .5, 0])))
        t.at("a central difference", FadeIn(T("central difference", 3.2, -1.3, 46, EST)))

    def p_slopes_9(self, t):
        o, f, c = self.nudge()
        u = np.array([1, .45, 0])
        self.show([FadeIn(c), FadeIn(Dot(o, radius=.13, color=EST)), FadeIn(DashedLine(o - 2.2 * u, o + 2.3 * u, color=GREY_B, stroke_width=5))], rt=.4)
        t.at("If you only go up", Create(Line(o, f(1.4), color=RED, stroke_width=8)), FadeIn(T("only up: too steep", 3.2, 1.3, 42, RED)))
        t.at("go both ways", Create(Line(f(-1.4), f(1.4), color=GREEN, stroke_width=8)), FadeIn(T("both ways: right", 3.2, .3, 42, GREEN)))
        t.at("twice the work", FadeIn(T("twice the work, much better", 3.2, -1.2, 34)))

    def valley(self):
        """The error of the slope over the step size, both in powers of ten."""
        g, Q = self.chart((-4.4, -1.9), 10.2, 4.1, (0, 13), (0, 12))
        P = lambda e, y: Q(2 - e, y + 12)                                        # noqa: E731
        for e, s in ((2, "100 m"), (0, "1 m"), (-2, "1 cm")):
            g.add(txt(s, 32, GREY_B).move_to(P(e, -12) + .4 * DOWN))
        g.add(txt("smaller steps →", 34, GREY_B).move_to([3.6, -2.3, 0]), txt("error of the slope", 32, GREY_B).move_to([-4.4, 2.5, 0], aligned_edge=LEFT))
        for e in (-3, -7, -11):
            g.add(tex(f"10^{{{e}}}", size=44, color=GREY_B).move_to(P(2, e) + .65 * LEFT))
        return g, P

    def p_slopes_10(self, t):
        g, P = self.valley()
        L, E = np.log10(STEP), np.log10(WRONG)
        self.show([FadeIn(g)], rt=.4)
        for cue, k in (("one hundred metres", 0), ("With one metre", 4), ("With one centimetre", 8)):
            new = [FadeIn(Dot(P(L[k], E[k]), radius=.15, color=EST))]
            if k:
                new.append(Create(self.curve(P, L[k - 4:k + 1], E[k - 4:k + 1], CLOUD, 7)))
            t.at(cue, *new)

    def p_slopes_11(self, t):
        g, P = self.valley()
        L, E = np.log10(STEP), np.log10(WRONG)
        self.show([FadeIn(g), FadeIn(self.curve(P, L[:9], E[:9], CLOUD, 7))], rt=.4)
        t.at("Smaller must be better", FadeIn(T("smaller = better?", 3.0, 1.2, 46, EST)))

    def p_slopes_12(self, t):
        g, P = self.valley()
        L, E = np.log10(STEP), np.log10(WRONG)
        self.show([FadeIn(g), FadeIn(self.curve(P, L[:9], E[:9], CLOUD, 7))], rt=.4)
        t.at("it gets worse again", Create(self.curve(P, L[8:-2], E[8:-2], RED, 7)), rt=1.6)
        t.at("almost the same number", FadeIn(T("1.234567890123", 1.6, 2.1, 38)), FadeIn(T("− 1.234567890122", 1.35, 1.5, 38)))
        t.at("a sweet spot", FadeIn(Circle(.45, color=GREEN, stroke_width=7).move_to(P(-2.6, E.min() + .3))), FadeIn(T("sweet spot", 1.6, -1.45, 40, GREEN)))

    def p_slopes_13(self, t):
        self.show([], rt=.2)
        t.at("by hand", FadeIn(T("1 · derive it by hand", 0, 1.6, 50)))
        t.at("central differences", FadeIn(T("2 · test it with central differences", 0, .4, 50, EST)))
        t.at("several step sizes", FadeIn(T("3 · with several step sizes", 0, -.8, 50, EST)))
        t.at("saved yourself a week", FadeIn(T("saves you a week", 0, -2.3, 44, GREEN)))

    # ============================================================ 6 - clock
    def clockface(self, at, hh, mm, k=1.0):
        o = pic(at)
        g = VGroup(Circle(1.3 * k, color=WHITE, stroke_width=6).move_to(o), *[Line(o + 1.1 * k * np.array([np.sin(a), np.cos(a), 0]), o + 1.25 * k * np.array([np.sin(a), np.cos(a), 0]), color=GREY_B, stroke_width=5) for a in np.arange(12) * PI / 6])
        for a, L, w in (((hh + mm / 60) * PI / 6, .7, 10), (mm * PI / 30, 1.05, 6)):
            g.add(Line(o, o + L * k * np.array([np.sin(a), np.cos(a), 0]), color=EST, stroke_width=w))
        return g

    def p_clock_1(self, t):
        self.show([], rt=.2)
        t.at("two minutes to midnight", FadeIn(self.clockface((-3.4, .4), 11, 58, 1.3)), FadeIn(T("23:58", -3.4, -2.0, 54)))
        t.at("one minute after midnight", FadeIn(self.clockface((3.4, .4), 0, 1, 1.3)), FadeIn(T("00:01", 3.4, -2.0, 54)))
        t.at("How late", FadeIn(T("how late?", 0, -2.8, 44, EST)))

    def p_clock_2(self, t):
        self.show([], rt=.2)
        t.at("Three minutes", FadeIn(T("you: 3 minutes late", 0, 1.8, 52, GREEN)))
        t.at("zero hours and one minute", FadeIn(self.mono("00:01 - 23:58", 0, .2, 54)))
        t.at("almost one day too early", FadeIn(self.mono("= -23 h 57 min", 0, -1.0, 54, RED)))

    def border(self, o=(1.8, -.2), R=2.3):
        o = pic(o)
        g = VGroup(Circle(R, color=GREY_B, stroke_width=5).move_to(o), self.antenna(o, 1.2), Line(o, o + (R + .5) * LEFT, color=RED, stroke_width=8))
        return o, R, g

    def p_clock_3(self, t):
        o, R, g = self.border()
        self.show([FadeIn(g[:2])], rt=.2)
        t.at("The bearing has a midnight", FadeIn(g[2]))
        t.at("minus one hundred and eighty", Create(Arc(radius=R, start_angle=0, angle=-PI * .985, arc_center=o, color=CLOUD, stroke_width=10)), FadeIn(T("−180°", -2.3, -1.0, 48, CLOUD)))
        t.at("plus one hundred and eighty", Create(Arc(radius=R, start_angle=0, angle=PI * .985, arc_center=o, color=MEAS, stroke_width=10)), FadeIn(T("+180°", -2.3, .6, 48, MEAS)))
        t.at("in the west", FadeIn(T("west", -4.6, -.2, 44, RED)))

    def p_clock_4(self, t):
        o = np.array([4.6, -.2, 0])
        self.show([FadeIn(self.antenna(o, 1.4)), FadeIn(DashedLine(o, o + 9.8 * LEFT, color=RED, stroke_width=6))], rt=.4)
        t.at("it sails to the south", FadeIn(b := self.boat((-3.6, 1.7), 1.2, -80)), FadeIn(arrow2([-2.6, 2.0, 0], [-2.6, .7, 0], GREEN, sw=8)))
        t.at("Just before it crosses", b.animate.move_to([-3.6, .55, 0]), FadeIn(T("almost +180°", .2, .7, 46, MEAS)))
        t.at("A second later", b.animate.move_to([-3.6, -.95, 0]), FadeIn(T("almost −180°", .2, -1.1, 46, CLOUD)))
        t.at("moved five metres", FadeIn(T("5 metres, but a full circle in the number", 0, -2.6, 42, RED)))

    def p_clock_5(self, t):
        o = np.array([.6, -.1, 0])
        self.show([FadeIn(self.antenna(o, 1.2)), FadeIn(DashedLine(o, o + 6.9 * LEFT, color=RED, stroke_width=5))], rt=.4)
        a = np.radians(172)
        t.at("one side of the jump", FadeIn(Line(o, o + 6 * np.array([np.cos(a), np.sin(a), 0]), color=EST, stroke_width=7)), FadeIn(T("predicted", -4.8, 1.3, 40, EST)))
        t.at("reports the other side", FadeIn(Line(o, o + 6 * np.array([np.cos(a), -np.sin(a), 0]), color=MEAS, stroke_width=7)), FadeIn(T("measured", -4.8, -1.4, 40, MEAS)))
        t.at("almost a full turn", Create(m := Arc(radius=1.6, start_angle=a, angle=-2 * a, arc_center=o, color=RED, stroke_width=9)), FadeIn(T("surprise: almost", 4.4, .5, 40, RED)), FadeIn(T("a full turn", 4.4, -.15, 40, RED)))
        t.at("it multiplies", FadeIn(tex(r"\mathbf K\,\boldsymbol\nu", size=84, color=RED).move_to([4.4, -1.4, 0])))

    CK, CO = .0016, (3.4, -.7)

    def p_clock_6(self, t):
        pt = lambda x: self.m2(x, self.CO, self.CK)                       # noqa: E731
        self.show([FadeIn(self.antenna(self.CO, 1.0)), FadeIn(DashedLine(pic(self.CO), pic(self.CO) + 8 * LEFT, color=RED, stroke_width=4)), FadeIn(VMobject(color=TRUTH, stroke_width=8).set_points_as_corners([pt(x) for x in XB])),
                   FadeIn(T("the ship", 2.4, -1.4, 38, TRUTH))], rt=.4)
        J = JUMP
        k = J + int(BADE[J:J + 15].argmax())
        t.at("In one single step", Create(arrow2(pt(EB[J - 1]), pt(EB[J]), RED, sw=8)), FadeIn(T("1 step: almost 1 km", -3.2, 0, 42, RED)))
        t.at("because the speed got", Create(VMobject(color=RED, stroke_width=6).set_points_as_corners([pt(x) for x in EB[J:k + 1]])), rt=1.4)
        t.at("almost two kilometres off", FadeIn(Dot(pt(EB[k]), radius=.15, color=RED)), FadeIn(T("almost 2 km off", -3.2, .9, 42, RED)))

    def p_clock_7(self, t):
        self.show([], rt=.2)
        t.at("And the ship", FadeIn(self.boat((0, .6), 2.4, -80)), FadeIn(T("And the ship?", 0, -2.0, 54, EST)))

    def p_clock_8(self, t):
        self.show([], rt=.2)
        t.at("It just sailed on", FadeIn(T("the ship: fine", 0, 1.6, 50, GREEN)))
        t.at("the radar was right", FadeIn(T("the radar: fine", 0, .5, 50, GREEN)))
        t.at("The only mistake", FadeIn(T("the only mistake: a subtraction", 0, -1.2, 50, RED)))

    def p_clock_9(self, t):
        o = np.array([-3.8, -.2, 0])
        a = np.radians(165)
        self.show([FadeIn(Circle(1.9, color=GREY_B, stroke_width=4).move_to(o)), *[FadeIn(Line(o, o + 1.9 * np.array([np.cos(a), s * np.sin(a), 0]), color=c, stroke_width=8)) for s, c in ((1, EST), (-1, MEAS))]], rt=.4)
        t.at("more than half a turn", Create(Arc(radius=1.2, start_angle=a, angle=-2 * a, arc_center=o, color=RED, stroke_width=9)), FadeIn(T("more than half a turn?", 3.0, 1.6, 44)))
        t.at("the long way around", FadeIn(T("the long way", 3.0, .6, 44, RED)))
        t.at("add or subtract a full turn", FadeIn(T("± one full turn", 3.0, -.6, 48, EST)))
        t.at("the short way", Create(Arc(radius=2.15, start_angle=a, angle=2 * PI - 2 * a, arc_center=o, color=GREEN, stroke_width=12)))
        t.at("called wrapping", FadeIn(T("wrapping", 3.0, -1.9, 60, GREEN)))

    def p_clock_10(self, t):
        g, P = self.graph((0, 80), (0, 2000), (), yname="error of the place", w=7.6)
        g.add(txt("2 km", 30, GREY_B).move_to(P(0, 2000) + .55 * LEFT))
        self.show([FadeIn(g), FadeIn(self.curve(P, range(len(BADE)), BADE, RED, 6)), FadeIn(T("without", 4.6, 1.2, 44, RED))], rt=.4)
        t.at("follows the same ship", Create(self.curve(P, range(len(GOODE)), GOODE, GREEN, 8)), FadeIn(T("with one line more", 4.4, -1.7, 34, GREEN)))
        t.at("a few metres", FadeIn(T("a few metres", 4.4, -2.25, 34, GREEN)))

    def p_clock_11(self, t):
        self.show([], rt=.2)
        t.at("subtracts two angles", FadeIn(T("subtract two angles", 0, 1.8, 52)))
        t.at("wrap the difference", FadeIn(T("wrap the difference", 0, .6, 60, GREEN)))
        t.at("really crosses the border", FadeIn(T("test it with a target that crosses", 0, -1.4, 48, EST)))

    # ============================================================ 7 - voyage
    VO, VK = (0, -1.5), .0098

    def path(self, X, color, sw=7):
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([self.m2(x, self.VO, self.VK) for x in X])

    def p_voyage_1(self, t):
        self.show([FadeIn(self.water()), FadeIn(self.antenna(self.VO, 1.3))], rt=.4)
        b = self.boat(self.m2(X1[0], self.VO, self.VK), 1.0, -11)
        p = self.path(X1, TRUTH)
        self.add(b)
        t.at("passes the radar", MoveAlongPath(b, p, rate_func=linear), Create(p, rate_func=linear), rt=2.6)
        t.at("once per second", FadeIn(self.arcs(self.VO, 60, 4, MEAS, r0=.6, dr=.4, half=.4)))

    def p_voyage_2(self, t):
        o, k = (-3.0, -.3), .018
        self.show([FadeIn(Dot(pic(o), radius=.15, color=TRUTH)), FadeIn(T("the ship", -3.0, -.85, 38, TRUTH))], rt=.4)
        d = (START - X1[0])[:2] * k
        q = (o[0] + d[0], o[1] + d[1])
        t.at("fifty metres", FadeIn(self.ell(q, k, P0[:2, :2], EST, 2.0, fill=.12)), FadeIn(Dot(pic(q), radius=.13, color=EST)), FadeIn(T("place: sigma 50 m", 3.7, .9, 44, EST)))
        t.at("five metres per second", FadeIn(T("speed: sigma 5 m/s", 3.7, 0, 44, EST)))

    def p_voyage_3(self, t):
        k = .13
        self.show([FadeIn(T("after 1 echo", -3.6, -2.2, 42))], rt=.4)
        t.at("shrinks to a small ellipse", FadeIn(self.ell((-3.6, .1), k, C1_[0][:2, :2], EST, 2.0, fill=.15)))
        t.at("After ten seconds", FadeIn(self.ell((2.6, .1), k, C1_[10][:2, :2], EST, 2.0, fill=.15)), FadeIn(T("after 10 s: about 3 m", 2.6, -2.2, 42, EST)))
        t.at("collects many echoes", FadeIn(T("many echoes, one ship", 0, 2.4, 44, GREEN)))

    def p_voyage_4(self, t):
        g, P = self.graph((0, 30), (0, 5.5), (1, 3, 5), yname="sigma of the speed, m/s")
        self.show([FadeIn(g)], rt=.4)
        t.at("the filter finds it anyway", Create(self.curve(P, range(31), SIG[:31, 2], EST, 8)), rt=1.8)
        t.at("After ten seconds", FadeIn(Dot(P(10, SIG[10, 2]), radius=.15, color=GREEN)), FadeIn(T("10 s: 0.6 m/s", 4.5, -.6, 42, GREEN)))

    def p_voyage_5(self, t):
        self.show([], rt=.2)
        t.at("isn't a proof", FadeIn(T("looks good ≠ is good", 0, 1.0, 54)))
        t.at("is honest", FadeIn(T("Is the filter honest?", 0, -.9, 56, EST)))

    def nees(self):
        g, P = self.graph((0, 120), (0, 7), (2, 4, 6), yname="NEES, average of 100 runs")
        return g, P, self.zone(P, 0, 120, LO, HI)

    def p_voyage_6(self, t):
        g, P, z = self.nees()
        self.show([], rt=.2)
        t.at("one hundred times", FadeIn(T("100 runs", 4.7, 1.6, 48)))
        t.at("with the ruler", FadeIn(tex(r"\mathbf e^{\mathsf T}\,\mathbf P^{-1}\,\mathbf e", size=64).move_to([4.7, .4, 0])))
        t.at("That's the NEES", FadeIn(g))
        t.at("come out at four", FadeIn(z), FadeIn(DashedLine(P(0, 4), P(120, 4), color=GREEN, stroke_width=5)), FadeIn(T("4 states: 4", 4.7, -1.1, 44, GREEN)))

    def p_voyage_7(self, t):
        g, P, z = self.nees()
        self.show([FadeIn(g), FadeIn(z)], rt=.4)
        t.at("here's the result", Create(self.curve(P, range(120), NEES, CLOUD, 6), rate_func=linear), rt=1.8)
        t.at("four point zero", FadeIn(T("average 4.0", 4.6, .9, 48, GREEN)))
        t.at("keeps its promise", FadeIn(T("honest", 4.6, -.2, 52, GREEN)))

    def p_voyage_8(self, t):
        g, P, z = self.nees()
        self.show([FadeIn(g), FadeIn(z), FadeIn(self.curve(P, range(120), NEES, CLOUD, 6))], rt=.4)
        t.at("the very left", FadeIn(Circle(.42, color=RED, stroke_width=7).move_to(P(1, 5.2))))
        t.at("five point six", FadeIn(Dot(P(0, NEES[0]), radius=.13, color=RED)), FadeIn(T("5.6", -4.2, P(0, NEES[0])[1] + .35, 46, RED)))
        t.at("too sure of itself", FadeIn(T("too sure,", 4.7, .8, 44, RED)), FadeIn(T("at the start", 4.7, .15, 44, RED)))

    def p_voyage_9(self, t):
        self.show([], rt=.2)
        t.at("with your own filter", FadeIn(T("your filter, your errors, your bounds", 0, 1.6, 48)))
        t.at("change their shape", FadeIn(T("the bounds change their shape", 0, .2, 50, EST)))
        t.at("think about why", FadeIn(T("Why?", 0, -1.6, 76, EST)))

    def p_voyage_10(self, t):
        self.show([], rt=.2)
        t.at("the guess is good", FadeIn(T("good guess: it works", 0, 1.2, 54, GREEN)))
        t.at("when the guess was poor", FadeIn(T("poor guess: trouble", 0, -.6, 54, RED)))

    # ============================================================ 8 - banana
    BO, BK = (-5.6, 0.0), .0094

    def echo_pic(self, pts, color=CLOUD):
        return self.specks([self.m2(p, self.BO, self.BK) for p in pts], color, .04)

    def egg(self, P, n=2.0):
        return self.ell(self.m2([1000, 0], self.BO, self.BK), self.BK, P + np.diag([25, 0]), EST, n, sw=6)

    def p_banana_1(self, t):
        o, q = pic(self.BO), self.m2([1000, 0], self.BO, self.BK)
        self.show([FadeIn(self.antenna(o, 1.2))], rt=.4)
        t.at("one thousand metres", Create(Line(o + .4 * RIGHT, q, color=GREY_B, stroke_width=5)), FadeIn(self.boat(q, 1.0, 90)), FadeIn(T("1000 m", -1.2, .5, 46)))
        t.at("ten metres", FadeIn(T("distance: sigma 10 m", -1.6, -1.4, 44, MEAS)))
        t.at("one degree", FadeIn(T("bearing: sigma 1°", -1.6, -2.2, 44, EST)))

    B2O, B2K = (.2, -.15), .0052

    def base(self, wide=False):
        o = pic(self.B2O if wide else self.BO)
        q = self.m2([1000, 0], o, self.B2K if wide else self.BK)
        return VGroup(self.antenna(o, 1.2), Line(o + .4 * RIGHT, q, color=GREY_D, stroke_width=4))

    def p_banana_2(self, t):
        self.show([FadeIn(self.base())], rt=.4)
        t.at("three hundred ships", FadeIn(self.echo_pic(THIN)), FadeIn(T("300 possible ships", -1.6, 1.4, 44, CLOUD)))

    def p_banana_3(self, t):
        self.show([FadeIn(self.base()), FadeIn(self.echo_pic(THIN))], rt=.4)
        t.at("A straight ellipse", FadeIn(self.egg(PT)), FadeIn(T("the filter", 5.2, 1.5, 40, EST)))
        t.at("two point zero", FadeIn(T("ruler: 2.0", -1.6, 1.6, 52, GREEN)))
        t.at("exactly right", FadeIn(T("2 numbers: 2 is right", -1.6, -1.6, 42, GREEN)))

    def p_banana_4(self, t):
        self.show([FadeIn(self.base(True))], rt=.4)
        a = np.radians(15)
        o = pic(self.B2O)
        t.at("Fifteen degrees", FadeIn(Polygon(o, o + 5 * np.array([np.cos(a), np.sin(a), 0]), o + 5 * np.array([np.cos(a), -np.sin(a), 0]), stroke_width=0, fill_color=EST, fill_opacity=.25)), FadeIn(T("sigma 15°", -3.6, 1.2, 52, EST)))
        t.at("What will the cloud", FadeIn(T("the cloud: ?", -3.6, -.6, 52, CLOUD)))

    def bent(self):
        """The cloud of the wide bearing, as far as two sigma."""
        s = 1000 * np.radians(30)
        return [FadeIn(self.base(True)), FadeIn(self.specks([self.m2(p, self.B2O, self.B2K) for p in BENT if abs(p[1]) < s], CLOUD, .04))]

    def slab(self):
        m = self.ell(self.m2([1000, 0], self.B2O, self.B2K), self.B2K, PB, EST, 2.0, sw=6)
        m.audit_ok = True
        return m

    def p_banana_5(self, t):
        self.show(self.bent(), rt=.8)
        t.at("on a circle around", Create(a := Arc(radius=1000 * self.B2K, start_angle=-.5, angle=1.0, arc_center=pic(self.B2O), color=GREEN, stroke_width=4)))
        a.audit_ok = True
        t.at("looks like a banana", FadeIn(T("a banana", -3.4, 1.4, 60, EST)))

    def p_banana_6(self, t):
        self.show(self.bent(), rt=.4)
        t.at("It's still straight", FadeIn(self.slab()), FadeIn(T("the filter: straight", -3.4, 1.4, 44, EST)))
        t.at("at the ends of the banana", FadeIn(VGroup(*[Circle(.55, color=RED, stroke_width=6).move_to(self.m2([905, y], self.B2O, self.B2K)) for y in (420, -420)])), FadeIn(T("ships far outside", -3.4, -1.4, 44, RED)))

    def p_banana_7(self, t):
        self.show([*self.bent(), FadeIn(self.slab())], rt=.4)
        q = self.m2([1000, 0], self.B2O, self.B2K)
        t.at("First, the middle", FadeIn(Dot(q, radius=.14, color=EST)))
        t.at("closer to you", FadeIn(arrow2(q + [-.2, 0, 0], q + [-1.5, 0, 0], RED, sw=9)), FadeIn(T("the average ship:", -3.4, 1.4, 42, RED)), FadeIn(T("closer", -3.4, .75, 42, RED)))
        t.at("called a bias", FadeIn(T("a bias", -3.4, -1.2, 56, RED)))

    def p_banana_8(self, t):
        self.show([], rt=.2)
        d = BENT[:, 0] - 1000
        k = .031
        x = lambda v: 4.2 + k * v                                                # noqa: E731
        t.at("Along the line of sight", FadeIn(VGroup(Line([-6.2, -1.6, 0], [5.6, -1.6, 0], color=GREY_B, stroke_width=4), txt("← towards the radar", 34, GREY_B).move_to([-4.2, -2.1, 0]))))
        t.at("ten metres", FadeIn(self.bell((4.2, -1.6), k * 10, 3.4, EST)), FadeIn(T("the filter", 4.2, 2.3, 40, EST)))
        t.at("much deeper than that", FadeIn(self.bars_of(np.clip(d, -330, 30), -330, 30, 60, (x(-330), -1.6), k * 360, 3.0, CLOUD)), FadeIn(T("the banana", 0, .6, 42, CLOUD)))
        t.at("more than thirty", FadeIn(T("ruler: 30, not 2", -3.4, 1.8, 50, RED)))

    def p_banana_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The sensor is fine", "the sensor: fine", GREEN), ("The Jacobian is right", "the Jacobian: right", GREEN), ("The code is right", "the code: right", GREEN), ("The straight line itself", "the straight line is the problem", RED)], 0, 1.8, 1.15, 48)

    def p_banana_10(self, t):
        self.show([], rt=.2)
        c = lambda x, bent: self.specks([np.array([x + (-.55 * y * y if bent else 0) + .05 * a, y, 0]) for a, y in zip(np.random.default_rng(1).normal(size=200), np.clip(np.random.default_rng(3).normal(size=200) * .75, -1.6, 1.6))], CLOUD, .04)   # noqa: E731
        e = lambda x: Ellipse(width=.45, height=3.3, color=EST, stroke_width=6).move_to([x, 0, 0])   # noqa: E731
        t.at("how curved the world", FadeIn(T("how curved, inside the uncertainty?", 0, 2.4, 44)))
        t.at("fits the cloud", FadeIn(c(-3.4, False)), FadeIn(e(-3.4)), FadeIn(T("go ahead", -3.4, -2.3, 46, GREEN)))
        t.at("If you see a banana", FadeIn(c(3.4, True)), FadeIn(e(3.4)), FadeIn(T("another idea: lecture 5", 3.4, -2.3, 42, RED)))

    # ============================================================ 9 - sure
    def p_sure_1(self, t):
        self.show([], rt=.2)
        t.at("a better radar", FadeIn(self.tower((-3.6, -1.8), 1.3)))
        t.at("one metre", FadeIn(T("distance: sigma 1 m", 2.0, .4, 54, MEAS)))

    def p_sure_2(self, t):
        o = (-3.4, 0)
        self.show([FadeIn(self.antenna((-6.0, 0), 1.0)), FadeIn(Line([-5.6, 0, 0], [1.4, 0, 0], color=GREY_B, stroke_width=4)), FadeIn(Dot([1.4, 0, 0], radius=.14, color=TRUTH)), FadeIn(T("1000 m", -2.4, .45, 42))], rt=.4)
        t.at("one hundred metres", FadeIn(Circle(1.4, color=EST, stroke_width=6, fill_color=EST, fill_opacity=.12).move_to([2.2, .7, 0])), FadeIn(Dot([2.2, .7, 0], radius=.13, color=EST)), FadeIn(T("guess: sigma 100 m", 2.2, 2.45, 42, EST)))
        t.at("the first echo", FadeIn(self.arcs((-6.0, 0), 0, 3, MEAS, r0=.8, dr=.4, half=.4)))

    def p_sure_3(self, t):
        self.show([FadeIn(Line([-4.6, -1.9, 0], [4.6, -1.9, 0], color=GREY_B, stroke_width=4))], rt=.4)
        t.at("one point three metres", FadeIn(self.bar(-2.2, -1.9, .42 * SAID, EST, "the filter says", "1.3 m", w=1.6, size=42)))
        t.at("four thousand times", FadeIn(T("4000 tries", -2.2, 2.2, 40, GREY_A)))
        t.at("more than eight metres", FadeIn(self.bar(2.2, -1.9, .42 * REAL, RED, "the real error", "8.4 m", w=1.6, size=42)))

    def p_sure_4(self, t):
        self.show([], rt=.2)
        t.at("Where do eight metres", FadeIn(T("1 m in, 8 m out?", 0, .3, 64, RED)))

    def p_sure_5(self, t):
        o = np.array([-14.5, -.3, 0])
        R = 16.0
        a = .12
        g = o + R * np.array([np.cos(a), np.sin(a), 0])
        u = np.array([-np.sin(a), np.cos(a), 0])
        arc = Arc(radius=R, start_angle=-.165, angle=.345, arc_center=o, color=CURVE, stroke_width=8)
        self.show([FadeIn(arrow2([-6.2, -.3, 0], [-4.4, -.3, 0], GREY_B)), FadeIn(T("from the radar", -4.6, -.85, 36, GREY_B))], rt=.4)
        t.at("is a circle around", Create(arc), FadeIn(T("the circle", -.4, 2.4, 40, CURVE)))
        t.at("a straight line", Create(Line(g + .9 * u, g - 4.6 * u, color=LINE, stroke_width=8)), FadeIn(T("the line", 4.0, -2.2, 40, LINE)))
        t.at("at its poor guess", FadeIn(Dot(g, radius=.15, color=EST)), FadeIn(T("the guess", 2.9, 1.9, 40, EST)))
        p = o + R * np.array([1, 0, 0])
        q = o + R / np.cos(a) * np.array([1, 0, 0])
        t.at("five metres apart", FadeIn(Dot(p, radius=.13, color=TRUTH)), FadeIn(Line(p, q, color=RED, stroke_width=12)), FadeIn(T("5 m apart", 4.0, -.35, 42, RED)))

    def p_sure_6(self, t):
        self.show([], rt=.2)
        t.at("hidden in the noise", FadeIn(T("old radar: hidden in the noise", 0, 2.1, 44)))
        t.at("the Space Shuttle", FadeIn(sat((-4.6, -.2, 0), 1.6)), FadeIn(T("Space Shuttle, early 1970s", 1.4, -.2, 44, EST)))
        t.at("becomes too sure", FadeIn(T("poor guess + precise sensor = too sure", 0, -1.7, 44, RED)))
        t.at("ignore new measurements", FadeIn(T("and it stops listening", 0, -2.6, 44, RED)))

    def p_sure_7(self, t):
        self.show([], rt=.2)
        t.at("trust the echo", FadeIn(tex(r"\mathbf S = \mathbf H\,\mathbf P\,\mathbf H^{\mathsf T} + \mathbf R", size=84).move_to([0, 1.8, 0])))
        t.at("twenty percent", FadeIn(tex(r"\mathbf S = ", "1.2", r"\;\mathbf H\,\mathbf P\,\mathbf H^{\mathsf T} + \mathbf R", size=84).move_to([0, .2, 0]).set_color_by_tex("1.2", EST)))
        t.at("a smaller gain", FadeIn(T("larger S, smaller gain", 0, -1.2, 44)))
        t.at("called underweighting", FadeIn(T("underweighting", 0, -2.3, 54, EST)))

    def p_sure_8(self, t):
        self.show([FadeIn(Line([-4.6, -1.9, 0], [4.6, -1.9, 0], color=GREY_B, stroke_width=4))], rt=.4)
        t.at("claims seventeen metres", FadeIn(self.bar(-2.2, -1.9, .17 * SAID2, EST, "the filter says", "17 m", w=1.6, size=42)))
        t.at("eighteen", FadeIn(self.bar(2.2, -1.9, .17 * REAL2, RED, "the real error", "18 m", w=1.6, size=42)))
        t.at("it's a true one", FadeIn(T("worse, but true", 0, 2.45, 48, GREEN)))

    def p_sure_9(self, t):
        self.show([], rt=.2)
        t.at("The short formula", FadeIn(tex(r"(\mathbf I - \mathbf K\mathbf H)\,\mathbf P^-", size=72, color=GREY_A).move_to([0, 1.9, 0])))
        t.at("can come out negative", FadeIn(T("rounding: below zero?", 0, .8, 42, RED)))
        t.at("called the Joseph form", FadeIn(tex(r"\mathbf P^+ = (\mathbf I - \mathbf K\mathbf H)\,\mathbf P^-(\mathbf I - \mathbf K\mathbf H)^{\mathsf T} + \mathbf K\,\mathbf R\,\mathbf K^{\mathsf T}", size=64, color=EST).move_to([0, -.8, 0])), FadeIn(T("Joseph form", 0, -2.0, 46, EST)))

    def p_sure_10(self, t):
        self.show([], rt=.2)
        t.at("comes with a guarantee", FadeIn(T("Kalman filter: guaranteed", 0, 1.8, 50, GREEN)))
        t.at("has no such guarantee", FadeIn(T("extended filter: no guarantee", 0, .5, 50, RED)))
        t.at("it would run away", FadeIn(self.sat_path()))

    def sat_path(self):
        x = np.linspace(0, 1, 50)
        return VGroup(Line([-4.6, -2.0, 0], [4.6, -2.0, 0], color=TRUTH, stroke_width=6), VMobject(color=RED, stroke_width=7).set_points_smoothly([[-4.6 + 9 * a, -2.0 + .12 * np.sin(18 * a) + 1.9 * a ** 5, 0] for a in x]))

    def p_sure_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("In Gemini and Apollo", "Gemini, Apollo", WHITE), ("on the Shuttle", "Space Shuttle", WHITE), ("robotic missions", "many robotic missions", WHITE)], 0, 2.0, 1.0, 48)
        t.at("no failure was ever", FadeIn(T("no failure traced back to an EKF", 0, -1.3, 50, GREEN)))
        t.at("they tested exactly that", FadeIn(T("because they tested the weak spots", 0, -2.4, 42, EST)))

    def p_sure_12(self, t):
        self.show([], rt=.2)
        t.at("a dangerous pair", FadeIn(T("poor guess + sharp sensor: danger", 0, 1.7, 50, RED)))
        self.rows(t, [("a decent guess", "start with a decent guess", WHITE), ("be careful", "be careful in the first steps", WHITE), ("one hundred times", "test it 100 times", GREEN)], 0, .3, 1.05, 46)

    # ============================================================ recap
    def p_recap_1(self, t):
        g, P, c = self.braking(o=(-3.6, -2.3), w=6.8)
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("a small bell hardly", FadeIn(self.zone(P, 46, 54, 0, 100, GREEN, .35)))
        t.at("the world is straight", Create(self.tangent(P, 27, 92)))

    def p_recap_2(self, t):
        a, b = self.two()
        self.show([], rt=.2)
        t.at("For the guess, you take", FadeIn(a))
        t.at("The uncertainty takes", FadeIn(b))

    def p_recap_3(self, t):
        self.show([], rt=.2)
        t.at("The slopes live", FadeIn(T("Jacobian: derive it", 0, 1.8, 50, LINE)))
        t.at("you test it", FadeIn(T("test it: up and down", 0, .5, 50, EST)))
        t.at("you wrap the result", FadeIn(T("angles: wrap", 0, -1.0, 50, GREEN)))

    def p_recap_4(self, t):
        self.show(self.bent(), rt=.4)
        t.at("becomes a banana", FadeIn(self.slab()))
        t.at("too sure", FadeIn(T("too sure", -3.4, 1.4, 52, RED)))
        t.at("So you count", FadeIn(T("so count, many runs", -3.4, -1.4, 40, GREEN)))

    def p_recap_5(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The measurement", "the measurement", WHITE), ("its Jacobian", "its Jacobian", WHITE), ("the motion model", "the motion model", WHITE), ("the prediction", "the prediction", WHITE), ("the update", "the update", WHITE)], -2.6, 2.1, .95, 44)
        t.at("your own ship", FadeIn(self.boat((3.6, .2), 2.4, 15)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        t.at("a sigma of five metres", FadeIn(T("sigma = 5 m", 0, 1.8, 56, MEAS)))
        t.at("Who tells you that", FadeIn(T("Who says that?", 0, .5, 52, EST)))
        self.rows(t, [("gets warm", "warm", RED)], -3.6, -1.4, 1, 48)
        t.at("or old", FadeIn(T("old", 0, -1.4, 48, RED)))
        t.at("slowly drifts", FadeIn(T("drifting", 3.6, -1.4, 48, RED)))

    def p_recap_7(self, t):
        self.show([FadeIn(sat((-3.6, .3, 0), 2.4))], rt=.4)
        t.at("look inside the sensors", FadeIn(T("inside the sensors", 2.6, .9, 52, EST)))
        t.at("read their datasheets", FadeIn(T("lecture 2: sensor models", 2.6, -.4, 44)))
