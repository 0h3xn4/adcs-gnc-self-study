"""m05.L1 - Random vectors and least squares: the pictures.

The words are in L1_least_squares.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

The marble is Example 10-1 and 10-2 of Vallado.

Examiner rule: this lecture does not show the variance of a x1 + b x2 (derivation
D1) or the fused estimate of two scalar measurements (D2), not how to turn standard
normals into samples of N(m, P), no numeric Cholesky factor, no standard deviation
of an average and no variance of a fitted slope (drills), no condition number of
H^T H for a given one of H, not what remains when H = Q1 R1 is put into the normal
equations, and not the fraction of points inside a two-sigma ellipse.
Sources: L1_least_squares.sources.md.
"""

import math

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

BAD = RED
# ---------------------------------------------------------------------------- the marble
XM = np.arange(1, 9.0)
YM = np.array([1, 1, 2, 3, 3, 4, 4, 6.0])
HM = np.c_[np.ones(8), XM]
assert (HM.T @ HM).tolist() == [[8, 36], [36, 204]] and (HM.T @ YM).tolist() == [24, 136]


def cost(a, b, y=YM):
    return float(((y - a - b * XM) ** 2).sum())


def fit(y, w=None):
    w = np.ones(8) if w is None else np.asarray(w, float)
    return np.linalg.solve(HM.T @ (HM * w[:, None]), HM.T @ (w * y))


A0, B0 = fit(YM)
assert abs(A0) < 1e-12 and abs(B0 - 2 / 3) < 1e-12 and round(cost(A0, B0), 2) == 1.33 and round(10 * B0, 1) == 6.7
assert cost(3, 0) == 20 and cost(0, .5) == 7 and cost(1, .5) == 3 and (YM - 3).sum() == 0
Q7 = np.polynomial.Polynomial.fit(XM, YM, 7)
assert np.allclose(Q7(XM), YM) and round(Q7(9)) == 69 and round(Q7(10)) == 427
YB = YM.copy()
YB[6] = 7
AB, BB = fit(YB)
AW, BW = fit(YB, [4, 4, 4, 4, 4, 4, .25, 4])
assert (round(AB, 2), round(BB, 2)) == (-.43, .85) and round(BW, 2) == .73 and 4 / .25 == 16
_v = np.random.default_rng(3).normal(0, .5, (400, 8))
AB400 = np.linalg.lstsq(HM, (2 / 3 * XM + _v).T, rcond=None)[0].T
assert round(-36 / math.sqrt(8 * 204), 1) == -.9 and round(np.corrcoef(AB400.T)[0, 1], 1) == -.9

# ---------------------------------------------------------------------------- the boat
PN = cov2(2, 1, .6)
assert np.allclose(PN, [[4, 1.2], [1.2, 1]])
ABN = R3(30 * PI / 180)[:2, :2]
PB = ABN @ PN @ ABN.T
assert np.allclose(PB.round(2), [[4.29, -.70], [-.70, .71]]) and round(PB[0, 0] ** .5, 1) == 2.1 and round(PB[1, 1] ** .5, 2) == .84
assert np.allclose(np.linalg.eigvalsh(cov2(2, 1, 1)), [0, 5])
try:
    np.linalg.cholesky(cov2(2, 1, 1))
    raise AssertionError("a semi-definite matrix has no Cholesky factor")
except np.linalg.LinAlgError:
    pass


def udir(d):
    return np.array([np.cos(d * PI / 180), np.sin(d * PI / 180)])


SD = ((0, .5), (75, 1.0), (130, 2.0))                                          # direction (deg), sigma (m)
INFO = [np.outer(udir(d), udir(d)) / s ** 2 for d, s in SD]
P2, P3 = np.linalg.inv(INFO[0] + INFO[1]), np.linalg.inv(sum(INFO))
assert round(100 * (1 - math.sqrt(np.linalg.det(P3) / np.linalg.det(P2)))) == 9


def pair(d, s=.2):
    H = np.array([udir(0), udir(d)])
    return s * s * np.linalg.inv(H.T @ H)


assert round(math.sqrt(np.linalg.eigvalsh(pair(10)).max()) / .2) == 8


# ---------------------------------------------------------------------------- sixteen digits (plain floats: the same on every computer)
def slope_normal(clock):
    n = sx = sxx = sy = sxy = 0.0
    for x, y in zip(XM, YM):
        x, y = float(clock + x), float(y)
        n, sx, sxx, sy, sxy = n + 1, sx + x, sxx + x * x, sy + y, sxy + x * y
    rest = n * sxx - sx * sx
    return sxx, rest, (n * sxy - sx * sy) / rest if rest else None


def slope_qr(clock):
    h = [float(clock + x) for x in XM]
    q1 = [1 / math.sqrt(8)] * 8
    for _ in range(2):                                                         # Gram-Schmidt, twice
        c = 0.0
        for a, b in zip(q1, h):
            c += a * b
        h = [b - c * a for a, b in zip(q1, h)]
    r = math.sqrt(sum(v * v for v in h))
    return sum(v / r * float(y) for v, y in zip(h, YM)) / r


CLOCK = 100_000_000
EXACT = sum((CLOCK + k) ** 2 for k in range(1, 9))
SXX, REST, SLOPE = slope_normal(CLOCK)
assert EXACT == 80000007200000204 and int(SXX) == 80000007200000208 and len(str(EXACT)) == 17
assert slope_normal(0)[1] == 336 and REST == 384 and round(SLOPE, 2) == .58 and round(slope_qr(CLOCK), 3) == .667
assert slope_normal(2 * CLOCK)[1] == 0 and 3 < CLOCK / 86400 / 365.25 < 3.3

# ---------------------------------------------------------------------------- three lighthouses
LH = np.array([[0, 0], [10, 0], [3, 8.0]])
RNG = np.array([7.3, 5.6, 5.1])
WAY = [np.array([2, 1.0])]
for _ in range(4):
    _e = WAY[-1] - LH
    _n = np.linalg.norm(_e, axis=1)
    WAY.append(WAY[-1] + np.linalg.lstsq(_e / _n[:, None], RNG - _n, rcond=None)[0])
STEP = [np.linalg.norm(b - a) for a, b in zip(WAY, WAY[1:])]
assert round(STEP[0], 1) == 4.1 and round(STEP[1], 1) == 1.1 and round(1000 * STEP[2]) == 34 and 1000 * STEP[3] < .5
assert max(abs(np.linalg.norm(LH - [6, 4], axis=1) - RNG)) < .11


def run_of(P, ok):
    """The parts of a polyline where ok(point) is true."""
    out = [[]]
    for p in P:
        if ok(p):
            out[-1].append(p)
        elif out[-1]:
            out.append([])
    return [q for q in out if len(q) > 1]


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def table(self, o=(-6.0, -2.55), w=7.4, h=4.6, xr=(0, 9), yr=(0, 7), ticks=(2, 4, 6, 8), yt=(2, 4, 6)):
        g, P = self.chart(o, w, h, xr, yr)
        for x in ticks:
            g.add(txt(str(x), 30, GREY_B).move_to(P(x, yr[0]) + .33 * DOWN))
        for y in yt:
            g.add(txt(str(y), 30, GREY_B).move_to(P(xr[0], y) + .33 * LEFT))
        g.add(txt("x", 34, GREY_B).move_to(P(xr[1], yr[0]) + .33 * DOWN), txt("y", 34, GREY_B).move_to(P(xr[0], yr[1]) + .33 * LEFT))
        return g, P

    def pts(self, P, y=YM, color=MEAS, r=.11):
        return VGroup(*[Dot(P(a, b), radius=r, color=color) for a, b in zip(XM, y)])

    def ln(self, P, a, b, color=EST, x0=.0, x1=8.8, sw=7):
        return Line(P(x0, a + b * x0), P(x1, a + b * x1), color=color, stroke_width=sw)

    def res(self, P, a, b, y=YM, color=RED, sw=6):
        return VGroup(*[Line(P(u, v), P(u, a + b * u), color=color, stroke_width=sw) for u, v in zip(XM, y) if abs(v - a - b * u) > .02])

    def sqs(self, P, a, b, y=YM, color=RED):
        g = VGroup()
        for u, v in zip(XM, y):
            s = abs(P(u, v)[1] - P(u, a + b * u)[1])
            if s > .02:
                g.add(Square(s, color=color, fill_color=color, fill_opacity=.35, stroke_width=4).move_to((P(u, v) + P(u, a + b * u)) / 2, aligned_edge=ORIGIN).shift(s / 2 * LEFT))
        return g

    def marble(self, y=YM, line=None, color=EST):
        g, P = self.table()
        m = VGroup(g, self.pts(P, y))
        if line is not None:
            m.add_to_back(self.ln(P, *line, color))
        return m, P

    def bowl(self, o=(-2.6, -2.2), k=1.0):
        """The cost over a and b (the shape only)."""
        o = pic(o)

        def p(r, q):
            return o + k * np.array([2.3 * r * np.cos(q), .75 * r * np.sin(q) + 3.6 * r * r, 0])
        g = VGroup(*[VMobject(color=CLOUD, stroke_width=4, stroke_opacity=.35 + .5 * r).set_points_as_corners([p(r, q) for q in np.linspace(0, TAU, 70)]) for r in (.25, .45, .65, .85, 1.0)])
        g.add(*[VMobject(color=CLOUD, stroke_width=4, stroke_opacity=.6).set_points_as_corners([p(abs(r), q if r > 0 else q + PI) for r in np.linspace(-1, 1, 60)]) for q in np.linspace(0, PI, 5)[:-1]])
        return g, p

    def sats_pic(self, o, R=1.0):
        return self.globe(o, R, View(20, 20), 0, land=True)

    # ============================================================ opening
    def sky(self, seed=2, n=70, w=6.4, h=2.6):
        g = np.random.default_rng(seed)
        m = VGroup(*[Dot([g.uniform(-w, w), g.uniform(-h, h), 0], radius=g.uniform(.012, .035), color=GREY_A) for _ in range(n)])
        m.audit_ok = True
        return m

    def arc_pts(self, a, b, n=60):
        q = np.linspace(a, b, n)
        return [np.array([-1.5 + 4.2 * np.cos(x), -.6 + 2.2 * np.sin(x), 0]) for x in q]

    def p_open_1(self, t):
        self.show([FadeIn(self.sky())], rt=.5)
        P = self.arc_pts(2.75, 2.35, 7)
        t.at("a new point of light", FadeIn(Dot(P[0], radius=.12, color=MEAS)), FadeIn(T("1 January 1801", 3.6, 2.1, 44)))
        t.at("six weeks", LaggedStart(*[FadeIn(Dot(p, radius=.1, color=MEAS)) for p in P[1:]], lag_ratio=.3), rt=1.4)
        t.at("Then the Sun", FadeIn(Circle(.85, color=VEC, fill_color=VEC, fill_opacity=.9).move_to(P[-1] + np.array([1.5, .25, 0]))))
        t.at("Ceres", FadeIn(T("Ceres", 3.6, 1.2, 52, MEAS)))
        t.at("where to look", FadeIn(T("Where is it now?", 3.4, -.6, 46, RED)))

    def p_open_2(self, t):
        P = self.arc_pts(2.75, 2.35, 7)
        dots = VGroup(*[Dot(p, radius=.1, color=MEAS) for p in P])
        self.show([FadeIn(self.sky()), FadeIn(dots), FadeIn(Dot([-1.2, -.6, 0], radius=.3, color=VEC))], rt=.5)
        t.at("nine degrees", FadeIn(T("9° of 360°", -2.9, .75, 38, MEAS)))
        t.at("computed the orbit", Create(VMobject(color=VEC, stroke_width=6).set_points_as_corners(self.arc_pts(2.75, 2.75 - TAU, 120))), FadeIn(T("Gauss", 4.9, 2.4, 46, VEC)), rt=1.8)
        c = self.arc_pts(.25, .2, 2)[0]
        t.at("there it was", FadeIn(Dot(c, radius=.16, color=GREEN)), FadeIn(Circle(.4, color=GREEN, stroke_width=6).move_to(c)), FadeIn(T("December 1801", 4.8, -1.2, 40, GREEN)))

    def p_open_3(self, t):
        g = np.random.default_rng(5)
        q = np.linspace(2.9, .3, 15)
        base = [np.array([4.9 * np.cos(x), -2.0 + 3.4 * np.sin(x), 0]) for x in q]
        orb = VMobject(color=GREY_B, stroke_width=5).set_points_as_corners([np.array([4.9 * np.cos(x), -2.0 + 3.4 * np.sin(x), 0]) for x in np.linspace(3.0, .14, 90)])
        self.show([FadeIn(DashedVMobject(orb, 40)), FadeIn(self.sats_pic((0, -2.0), .8))], rt=.5)
        t.at("a point of light", *[FadeIn(Dot(p + np.array([g.normal(0, .16), g.normal(0, .16), 0]), radius=.1, color=MEAS)) for p in base])
        t.at("a little bit wrong", FadeIn(T("each one is a little bit wrong", 0, 2.4, 46, MEAS)))

    def p_open_4(self, t):
        b, a = self.flow((("many wrong", "numbers"), ("?",), ("one good", "answer")), y=.6, colors=[MEAS, WHITE, GREEN], w=3.2, size=38)
        self.show([], rt=.2)
        t.at("many measurements", FadeIn(b[0]))
        t.at("How do you get", FadeIn(a[0]), FadeIn(b[1]))
        t.at("one good answer", FadeIn(a[1]), FadeIn(b[2]))
        t.at("how good is it", FadeIn(T("± ?", 4.4, -1.1, 64, RED)))

    def p_open_5(self, t):
        b, a = self.flow((("measurements", "and a model"), ("estimator",), ("best guess",)), y=.6, colors=[MEAS, WHITE, EST], w=3.3, size=32)
        self.show([], rt=.2)
        t.at("an estimator", FadeIn(b[1]))
        t.at("measurements and a model", FadeIn(b[0]), FadeIn(a[0]))
        t.at("its best guess", FadeIn(a[1]), FadeIn(b[2]))
        t.at("how much you can trust", FadeIn(T("and how much you can trust it", 0, -1.4, 46, GREEN)))

    def p_open_6(self, t):
        self.goals(t, ["Find the best answer from wrong measurements", "Describe its error with a covariance matrix", "Compute it and keep your digits"],
                   ["Find the best answer", "Describe the error", "without losing your digits"], "After this lecture, you can", 40, .7)

    # ============================================================ 1 - noise
    def axis1(self, y=-1.4, w=6.0):
        return arrow2([-w, y, 0], [w, y, 0], GREY_B, sw=5)

    def tick(self, x, y, s, c, up=True, size=42):
        return VGroup(Line([x, y - .3, 0], [x, y + .3, 0], color=c, stroke_width=9), txt(s, size, c).move_to([x, y + (.75 if up else -.75), 0]))

    def p_noise_1(self, t):
        self.show([FadeIn(self.axis1(0))], rt=.5)
        for cue, x, s, c, up in (("The true value", -2.6, "true", TRUTH, True), ("The value that you measured", 3.0, "measured", MEAS, True), ("the value that you estimate", -.6, "estimated", EST, False)):
            t.at(cue, FadeIn(self.tick(x, 0, s, c, up)))

    def p_noise_2(self, t):
        ax = VGroup(self.axis1(0), self.tick(-2.6, 0, "true", TRUTH), self.tick(3.0, 0, "measured", MEAS))
        self.show([FadeIn(ax)], rt=.4)
        t.at("plus an error", FadeIn(self.span([-2.6, -.6, 0], [3.0, -.6, 0], RED)), FadeIn(tex("v", size=72, color=RED).move_to([.2, -1.15, 0])))
        t.at("never know the true value", FadeIn(T("never known", -2.6, 1.6, 40, GREY_B)))
        t.at("never know v", FadeIn(T("so never known", .2, -2.0, 40, GREY_B)))

    def p_noise_3(self, t):
        self.show([FadeIn(tex(r"v = \;?", size=130, color=RED).move_to([0, .1, 0]))], rt=.5)

    def hist(self, n, seed=1, o=(0, -2.3), w=1.25, dy=.17):
        """Values as stacked dots under a bell curve."""
        z = np.sort(np.random.default_rng(seed).normal(size=n))
        b, g = {}, VGroup()
        for q in np.random.default_rng(seed + 1).permutation(z):
            k = round(q / .2)
            b[k] = b.get(k, 0) + 1
            g.add(Dot([o[0] + w * .2 * k, o[1] + dy * (b[k] - .4), 0], radius=.075, color=MEAS))
        return g

    def p_noise_4(self, t):
        h = self.hist(170)
        self.show([FadeIn(self.axis1(-2.4))], rt=.4)
        t.at("again and again", LaggedStart(*[FadeIn(d) for d in h], lag_ratio=.02), rt=3.2)
        t.at("called the mean", FadeIn(DashedLine([0, -2.4, 0], [0, 1.7, 0], color=EST, stroke_width=6)), FadeIn(T("mean", 0, 2.1, 44, EST)))
        t.at("the standard deviation", FadeIn(self.span([0, .9, 0], [1.25, .9, 0], CLOUD)), FadeIn(tex(r"\sigma", size=80, color=CLOUD).move_to([2.0, .95, 0])), FadeIn(T("standard deviation", 4.4, .95, 34, CLOUD)))

    def p_noise_5(self, t):
        o = (0, -2.0)
        b = self.bell(o, 1.5, 3.6)
        self.show([FadeIn(self.axis1(-2.0)), FadeIn(b)], rt=.6)
        t.at("sixty eight out of a hundred", FadeIn(self.bell(o, 1.5, 3.6, fill=(-1, 1))), FadeIn(T("68 of 100", 0, -.9, 44)))
        t.at("within one sigma", FadeIn(self.span([-1.5, -2.35, 0], [1.5, -2.35, 0], CLOUD)), FadeIn(tex(r"\pm 1\sigma", size=52, color=CLOUD).move_to([0, -2.8, 0])))
        t.at("no limit", FadeIn(T("not a limit!", 4.4, .9, 46, RED)))
        t.at("every third value", FadeIn(self.bell(o, 1.5, 3.6, color=RED, fill=(1, 3.4))[0]), FadeIn(self.bell(o, 1.5, 3.6, color=RED, fill=(-3.4, -1))[0]))

    def p_noise_6(self, t):
        self.show([], rt=.2)
        t.at("sigma squared", FadeIn(tex(r"\sigma^2", size=130, color=CLOUD).move_to([-3.6, .8, 0])))
        t.at("the variance", FadeIn(T("variance", -3.6, -.6, 50, CLOUD)))
        t.at("the mean of the squared distance", FadeIn(tex(r"\sigma^2 = E\big[(x-\bar x)^2\big]", size=76).move_to([2.6, .8, 0])), FadeIn(T("E[ ] means: the mean of", 2.6, -.6, 42, GREY_B)))

    def p_noise_7(self, t):
        s = VGroup(RoundedRectangle(width=3.4, height=2.5, corner_radius=.3, color=GREY_A, fill_color=GREY_D, fill_opacity=.6, stroke_width=6).move_to([-3.6, -.6, 0]),
                   RoundedRectangle(width=1.9, height=.8, corner_radius=.1, color=GREY_A, fill_color=BLACK, fill_opacity=1, stroke_width=4).move_to([-3.6, .05, 0]))
        self.show([FadeIn(s)], rt=.5)
        t.at("one kilogram too much", FadeIn(self.mono("+1 kg", -3.6, .05, 40, RED)))
        ax = VGroup(arrow2([.2, -2.0, 0], [6.4, -2.0, 0], GREY_B, sw=5), self.tick(2.0, -2.0, "true", TRUTH, False))
        h = self.hist(80, 6, (4.4, -1.9), .55, .17)
        t.at("a hundred times", FadeIn(ax), LaggedStart(*[FadeIn(d) for d in h], lag_ratio=.02), rt=2)
        t.at("called a bias", FadeIn(self.span([2.0, 1.1, 0], [4.4, 1.1, 0], RED)), FadeIn(T("bias", 3.2, 1.6, 50, RED)))

    def p_noise_8(self, t):
        self.show([], rt=.2)
        t.at("the mean of v is zero", FadeIn(tex(r"E[v] = 0", size=110).move_to([0, 1.0, 0])))
        t.at("an assumption", FadeIn(T("an assumption!", 0, -.5, 50, RED)))
        t.at("not find a bias", FadeIn(T("least squares alone finds no bias", 0, -1.7, 44, GREY_B)))

    def p_noise_9(self, t):
        ax = VGroup(self.axis1(.2), self.tick(-2.8, .2, "true", TRUTH), self.tick(3.0, .2, "measured", MEAS), self.tick(-.4, .2, "estimated", EST))
        self.show([FadeIn(ax)], rt=.4)
        t.at("called the residual", FadeIn(self.span([-.4, -.5, 0], [3.0, -.5, 0], EST)), FadeIn(T("residual: you can compute it", 2.6, -1.0, 40, EST)))
        t.at("It's not the error", FadeIn(self.span([-2.8, -1.6, 0], [3.0, -1.6, 0], RED)), FadeIn(T("error: you never know it", .1, -2.1, 40, RED)))

    # ============================================================ 2 - the marble
    def p_marble_1(self, t):
        g, P = self.table()
        self.show([FadeIn(g)], rt=.6)
        t.at("A steel marble", FadeIn(m := Dot(P(0, 0), radius=.2, color=GREY_A)))
        t.at("Sensors along the edge", m.animate(rate_func=linear).move_to(P(8.6, 5.75)), rt=2.2)
        t.at("eight times", LaggedStart(*[FadeIn(d) for d in self.pts(P)], lag_ratio=.15), rt=1.0)

    def p_marble_2(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        t.at("one to eight", FadeIn(T("x", 3.6, 2.6, 40, GREY_B)), *[FadeIn(T(str(k + 1), 3.6, 2.0 - .62 * k, 38)) for k in range(8)])
        t.at("the values of y", FadeIn(T("y", 5.2, 2.6, 40, MEAS)), rt=.4)
        t.at("One, one, two", LaggedStart(*[FadeIn(T(str(int(YM[k])), 5.2, 2.0 - .62 * k, 38, MEAS)) for k in range(8)], lag_ratio=.6), rt=3.6)

    def p_marble_3(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        q = np.linspace(1, 8, 200)
        t.at("goes through all the points", Create(self.curve(P, q, Q7(q), RED)), rt=2)
        t.at("order seven", FadeIn(T("polynomial,", 4.6, 1.6, 40, RED)), FadeIn(T("order 7", 4.6, 1.0, 40, RED)))
        t.at("All residuals are zero", FadeIn(T("residuals: 0", 4.6, -.4, 42, GREEN)))

    def far(self):
        g, P = self.table(o=(-5.7, -2.55), w=7.2, xr=(0, 11), yr=(0, 450), ticks=(2, 4, 6, 8, 10), yt=())
        for y in (100, 200, 300, 400):
            g.add(txt(str(y), 30, GREY_B).move_to(P(0, y) + .1 * LEFT, aligned_edge=RIGHT))
        return g, P

    def p_marble_4(self, t):
        m, P = self.marble()
        q = np.linspace(1, 8, 200)
        self.show([FadeIn(m), FadeIn(self.curve(P, q, Q7(q), RED))], rt=.4)
        t.at("at place nine", FadeIn(T("x = 9:  ?", 4.7, 1.2, 48)))
        t.at("at place ten", FadeIn(T("x = 10:  ?", 4.7, .1, 48)))

    def p_marble_5(self, t):
        g, P = self.far()
        q = np.linspace(1, 10, 300)
        self.show([FadeIn(g), FadeIn(VGroup(*[Dot(P(a, b), radius=.09, color=MEAS) for a, b in zip(XM, YM)]))], rt=.4)
        t.at("sixty nine", Create(self.curve(P, q[q <= 9], Q7(q[q <= 9]), RED)), FadeIn(T("x = 9:  69", 4.7, 1.2, 46, RED)), rt=1)
        t.at("four hundred and twenty seven", Create(self.curve(P, q[q >= 9], np.minimum(Q7(q[q >= 9]), 450), RED)), FadeIn(T("x = 10:  427", 4.7, .1, 46, RED)), rt=1)

    def p_marble_6(self, t):
        m, P = self.marble()
        q = np.linspace(1, 8, 200)
        self.show([FadeIn(m), FadeIn(self.curve(P, q, Q7(q), RED))], rt=.4)
        t.at("It learned the noise", FadeIn(T("it learned", 4.7, 1.4, 44, RED)), FadeIn(T("the noise", 4.7, .75, 44, RED)))
        t.at("a perfect fit", FadeIn(T("perfect fit", 4.7, -.7, 42)), FadeIn(T("≠ knowledge", 4.7, -1.35, 42)))

    def p_marble_7(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        t.at("in a straight line", FadeIn(self.ln(P, .2, .62, GREY_B)))
        t.at("Y is a plus b", FadeIn(tex("y = a + b\\,x", size=70, color=EST).move_to([4.6, 1.6, 0])))
        t.at("two unknown numbers", FadeIn(T("2 unknowns", 4.6, .2, 42, EST)))
        t.at("eight measurements", FadeIn(T("8 measurements", 4.6, -.6, 34, MEAS)))

    def p_marble_8(self, t):
        m, P = self.marble()
        L = [self.ln(P, *q, GREY_B, sw=5) for q in ((.8, .45), (-.5, .75), (.2, .6), (1.6, .35))]
        self.show([FadeIn(m)], rt=.4)
        t.at("no line goes through", *[FadeIn(q) for q in L])
        t.at("which line is the best one", FadeIn(T("Which one", 4.7, 1.0, 46)), FadeIn(T("is the best?", 4.7, .35, 46)))
        t.at("how bad a line is", FadeIn(T("how bad?", 4.7, -1.2, 46, RED)))

    def p_marble_9(self, t):
        m, P = self.marble(line=(1, .5))
        self.show([FadeIn(m)], rt=.4)
        t.at("the distance between the point", FadeIn(self.res(P, 1, .5)), FadeIn(T("residual r", 4.6, 1.8, 44, RED)))
        t.at("square each of them", FadeIn(self.sqs(P, 1, .5)), FadeIn(tex("r^2", size=70, color=RED).move_to([4.6, .7, 0])))
        t.at("add them all up", FadeIn(tex(r"J = \sum_{i=1}^{8} r_i^2", size=66).move_to([4.6, -1.2, 0])))

    def p_marble_10(self, t):
        self.show([FadeIn(tex(r"\sum r_i^2", size=110, color=GREEN).move_to([-3, .2, 0]))], rt=.5)
        t.at("just add up", FadeIn(tex(r"\sum r_i\;?", size=110, color=RED).move_to([3, .2, 0])))

    def p_marble_11(self, t):
        m, P = self.marble(line=(3, 0))
        self.show([FadeIn(m)], rt=.4)
        up = VGroup(*[Line(P(u, v), P(u, 3), color=GREEN if v > 3 else RED, stroke_width=9) for u, v in zip(XM, YM) if v != 3])
        t.at("on the left are below", *[FadeIn(q) for q in up[:3]], FadeIn(tex("-2-2-1", size=52, color=RED).move_to([4.6, 1.7, 0])))
        t.at("on the right are above", *[FadeIn(q) for q in up[3:]], FadeIn(tex("+1+1+3", size=52, color=GREEN).move_to([4.6, .9, 0])))
        t.at("add up to zero", FadeIn(tex("= 0", size=60).move_to([4.6, 0, 0])))
        t.at("Squares can't do that", FadeIn(T("squares never cancel", 4.6, -1.4, 30, EST)))

    def p_marble_12(self, t):
        self.show([HD("the price of a residual")], rt=.3)

        def sq(n, x):
            u = .85
            g = VGroup(*[Square(u, color=RED, fill_color=RED, fill_opacity=.4, stroke_width=4).move_to([x + (i - (n - 1) / 2) * u, -2.0 + (j + .5) * u, 0]) for i in range(n) for j in range(n)])
            return VGroup(g, T(f"{n}", x, -2.5, 46), T(f"costs {n * n}", x, -2.0 + n * u + .45, 44, RED))
        t.go("squares do something else")
        self.play(FadeIn(sq(1, -4.4)), run_time=.5)
        t.at("A residual of two", FadeIn(sq(2, -1.2)))
        t.at("A residual of three", FadeIn(sq(3, 3.4)))

    def p_marble_13(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        old = None
        for k, (cue, a, b, v) in enumerate((("The flat line at three", 3, 0, 20), ("slope one half", 0, .5, 7), ("lift this one", 1, .5, 3))):
            g = VGroup(self.ln(P, a, b), self.res(P, a, b))
            t.at(cue, FadeIn(g), *([FadeOut(old)] if old else []), rt=.7)
            t.do(FadeIn(tex(f"J = {v}", size=64, color=(RED, MEAS, EST)[k]).move_to([4.6, 1.5 - 1.2 * k, 0])), rt=.4)
            old = g

    def p_marble_14(self, t):
        g, p = self.bowl()
        self.show([], rt=.2)
        t.at("over all possible a and b", FadeIn(VGroup(arrow2([-5.6, -2.7, 0], [.9, -2.7, 0], GREY_B, sw=5), T("a, b", 1.5, -2.7, 40, GREY_B), arrow2([-5.6, -2.7, 0], [-5.6, 2.4, 0], GREY_B, sw=5), T("J", -6.0, 2.3, 44, GREY_B))))
        t.at("It's a bowl", FadeIn(g))
        t.at("one lowest point", FadeIn(Dot(p(0, 0), radius=.17, color=EST)))
        t.at("the best line", FadeIn(T("the best line", 4.3, -1.9, 46, EST)), FadeIn(arrow2([2.2, -1.95, 0], p(0, 0) + .3 * RIGHT, EST, sw=5)))

    def p_marble_15(self, t):
        self.show([HD("least squares")], rt=.4)
        self.rows(t, (("choose the model first", "1   choose the model", WHITE),), y=1.0, size=52)
        t.at("the sum of the squared residuals", FadeIn(T("2   make this as small as possible:", 0, -.2, 48)), FadeIn(tex(r"J = \sum r_i^2", size=90, color=EST).move_to([0, -1.7, 0])))

    # ============================================================ 3 - solve
    def p_solve_1(self, t):
        g, p = self.bowl()
        self.show([FadeIn(g)], rt=.5)
        b = p(0, 0)
        t.at("it's flat", FadeIn(Line(b + 1.7 * LEFT, b + 1.7 * RIGHT, color=EST, stroke_width=8)), FadeIn(Line(b + np.array([-.8, -.5, 0]), b + np.array([.8, .5, 0]), color=GREEN, stroke_width=8)))
        t.at("the slope along a", FadeIn(tex(r"\frac{\partial J}{\partial a} = 0", size=72, color=EST).move_to([4.2, 1.2, 0])))
        t.at("the slope along b", FadeIn(tex(r"\frac{\partial J}{\partial b} = 0", size=72, color=GREEN).move_to([4.2, -.9, 0])))

    def p_solve_2(self, t):
        m, P = self.marble(line=(A0, B0))
        self.show([FadeIn(m), FadeIn(self.res(P, A0, B0))], rt=.5)
        t.at("the residuals add up", FadeIn(tex(r"\sum r_i = 0", size=66, color=EST).move_to([4.6, 1.7, 0])))
        t.at("the residuals times x", FadeIn(tex(r"\sum r_i\,x_i = 0", size=66, color=GREEN).move_to([4.6, .3, 0])))
        t.at("no shift", FadeIn(T("no shift helps", 4.6, -1.0, 40, EST)))
        t.at("no tilt", FadeIn(T("no tilt helps", 4.6, -1.7, 40, GREEN)))

    def p_solve_3(self, t):
        self.show([], rt=.2)
        for k, (cue, s, v, c) in enumerate((("How many points", r"\textstyle\sum 1", 8, WHITE), ("The sum of all x", r"\textstyle\sum x", 36, WHITE), ("The sum of all x squared", r"\textstyle\sum x^2", 204, WHITE), ("The sum of all y", r"\textstyle\sum y", 24, MEAS), ("the sum of x times y", r"\textstyle\sum x\,y", 136, MEAS))):
            y = 1.9 - 1.0 * k
            t.at(cue, FadeIn(tex(s, size=60, color=c).move_to([-1.4, y, 0], aligned_edge=RIGHT)), FadeIn(tex(f"= {v}", size=60, color=c).move_to([-1.0, y, 0], aligned_edge=LEFT)), rt=.7)

    def eqs(self, y=(1.7, .8), size=72):
        return [tex(s, size=size).move_to([0, q, 0]) for s, q in zip((r"8\,a + 36\,b = 24", r"36\,a + 204\,b = 136"), y)]

    def p_solve_4(self, t):
        e = self.eqs((1.2, 0), 84)
        self.show([], rt=.2)
        t.at("Eight a plus", FadeIn(e[0]))
        t.at("thirty six a plus", FadeIn(e[1]))
        t.at("Stop here", FadeIn(T("pause, and solve them on paper", 0, -1.8, 46, EST)))

    def p_solve_5(self, t):
        e = self.eqs((2.1, 1.2), 66)
        self.show([FadeIn(q) for q in e], rt=.4)
        t.at("Multiply the first one", FadeIn(tex(r"36\,a + 162\,b = 108", size=66, color=GREY_A).move_to([0, .2, 0])), FadeIn(T("first × 4.5", 4.9, .2, 38, GREY_B)))
        t.at("forty two b", FadeIn(Line([-3, -.3, 0], [3, -.3, 0], color=GREY_B, stroke_width=4)), FadeIn(tex(r"42\,b = 28", size=66).move_to([0, -.85, 0])))
        t.at("b is two thirds", FadeIn(tex(r"b = \tfrac{2}{3}", size=80, color=EST).move_to([-2.0, -2.2, 0])))
        t.at("a is zero", FadeIn(tex(r"a = 0", size=80, color=EST).move_to([2.2, -2.2, 0])))

    def p_solve_6(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        t.at("starts at zero", Create(self.ln(P, A0, B0)), FadeIn(tex(r"y = \tfrac23\,x", size=68, color=EST).move_to([4.6, 1.8, 0])), rt=1.2)
        t.at("most of the points", FadeIn(self.res(P, A0, B0)))
        t.at("one point three three", FadeIn(tex("J = 1.33", size=60).move_to([4.6, .3, 0])))
        t.at("at place ten", FadeIn(T("x = 10:  6.7", 4.7, -1.1, 46, GREEN)))

    def p_solve_7(self, t):
        self.show([], rt=.2)
        y = tex(r"\mathbf y = \begin{bmatrix} 1\\1\\2\\3\\3\\4\\4\\6 \end{bmatrix}", size=52, color=MEAS).move_to([-3.4, -.3, 0])
        t.at("one tall column", FadeIn(y))
        t.at("The unknown numbers", FadeIn(tex(r"\mathbf x = \begin{bmatrix} a\\b \end{bmatrix}", size=72, color=EST).move_to([3.0, .6, 0])))

    def big_eq(self, noise=True):
        g = VGroup(tex(r"\begin{bmatrix} 1\\1\\2\\3\\3\\4\\4\\6 \end{bmatrix}", size=48, color=MEAS), tex("=", size=60), tex(r"\begin{bmatrix} 1&1\\1&2\\1&3\\1&4\\1&5\\1&6\\1&7\\1&8 \end{bmatrix}", size=48), tex(r"\begin{bmatrix} a\\b \end{bmatrix}", size=56, color=EST), tex("+", size=60), tex(r"\mathbf v", size=70, color=RED)).arrange(RIGHT, buff=.4).move_to([0, .1, 0])
        return g

    def p_solve_8(self, t):
        g = self.big_eq()
        self.show([FadeIn(g[0]), FadeIn(g[3])], rt=.4)
        t.at("a matrix H", FadeIn(g[1]), FadeIn(g[2]), FadeIn(tex(r"\mathbf H", size=60).next_to(g[2], DOWN, buff=.15)))
        t.at("what would I measure", FadeIn(T("what would I", 4.6, 2.2, 36, GREY_A)), FadeIn(T("measure?", 4.6, 1.65, 36, GREY_A)))
        t.at("the row is one", FadeIn(Rectangle(width=g[2].width * .72, height=.42, color=VEC, stroke_width=5).move_to([g[2].get_x(), g[2].get_top()[1] - .3, 0])))
        t.at("the noise v", FadeIn(g[4]), FadeIn(g[5]))
        t.do(FadeIn(tex(r"\mathbf y = \mathbf H\mathbf x + \mathbf v", size=60, color=VEC).move_to([4.6, -2.3, 0])), rt=.6)

    def p_solve_9(self, t):
        self.show([], rt=.2)
        t.at("H transpose times H", FadeIn(tex(r"\mathbf H^T\mathbf H\,\hat{\mathbf x} = \mathbf H^T\mathbf y", size=110).move_to([0, .9, 0])))
        t.at("a little hat", FadeIn(tex(r"\hat{\mathbf x}\text{: the estimate, not the truth}", size=56, color=EST).move_to([0, -.7, 0])))
        t.at("the normal equations", FadeIn(T("the normal equations", 0, -2.0, 52, VEC)))

    def p_solve_10(self, t):
        def box(w, h, s, x, c, y=.2):
            return VGroup(Rectangle(width=w, height=h, color=c, fill_color=c, fill_opacity=.2, stroke_width=5), tex(s, size=48, color=c)).move_to([x, y, 0])
        g = VGroup(box(3.6, .8, r"\mathbf H^T", -4.4, CLOUD), box(.8, 3.6, r"\mathbf H", -1.5, CLOUD), tex("=", size=70).move_to([-.4, .2, 0]))
        self.show([FadeIn(g)], rt=.5)
        t.at("eight thousand", FadeIn(T("8000 rows", -1.5, -2.2, 40, CLOUD)))
        t.at("two by two", FadeIn(box(1.2, 1.2, r"2\times2", .8, EST)))
        t.at("it's six by six", FadeIn(VGroup(Rectangle(width=1.5, height=1.5, color=EST, fill_color=EST, fill_opacity=.2, stroke_width=5), tex(r"6\times6", size=52, color=EST)).move_to([4.4, .2, 0])), FadeIn(T("for an orbit", 4.4, -1.1, 42, EST)))

    def one_place(self):
        g, P = self.table()
        d = VGroup(*[Dot(P(4, 2.7 + q), radius=.11, color=MEAS) for q in (-.8, -.5, -.3, -.1, .15, .35, .6, .85)])
        return VGroup(g, d), P

    def p_solve_11(self, t):
        m, P = self.one_place()
        self.show([FadeIn(m[0])], rt=.4)
        t.at("at the same place", FadeIn(m[1]))
        t.at("Can you still find", FadeIn(T("Which line?", 4.7, .6, 48, RED)))

    def p_solve_12(self, t):
        m, P = self.one_place()
        self.show([FadeIn(m)], rt=.4)
        t.at("how high the line is", FadeIn(Dot(P(4, 2.7), radius=.16, color=EST)))
        a = ValueTracker(0)
        L = always_redraw(lambda: self.ln(P, 2.7 - 4 * a.get_value(), a.get_value(), x0=.6, x1=7.4))
        t.at("it can turn around", FadeIn(L), rt=.3)
        self.play(a.animate.set_value(.6), run_time=.9)
        self.play(a.animate.set_value(-.6), run_time=1.3)
        self.play(a.animate.set_value(.25), run_time=.9)
        self.stop(L)
        t.at("can't be inverted", FadeIn(tex(r"\det(\mathbf H^T\mathbf H) = 0", size=52, color=RED).move_to([4.7, 1.5, 0])))
        t.at("isn't observable", FadeIn(T("slope:", 4.7, .3, 42)), FadeIn(T("not observable", 4.6, -.35, 36, RED)))
        t.at("You need different data", FadeIn(T("different data!", 4.7, -1.7, 42, GREEN)))

    # ============================================================ 4 - weights
    def bad(self, line=None, color=EST):
        g, P = self.table(yr=(0, 8))
        d = self.pts(P, YB)
        d[6].set_color(BAD).scale(1.3)
        m = VGroup(g, d)
        if line is not None:
            m.add_to_back(self.ln(P, *line, color))
        return m, P

    def p_weight_1(self, t):
        g, P = self.table(yr=(0, 8))
        d = self.pts(P)
        self.show([FadeIn(g), FadeIn(d)], rt=.4)
        t.at("says seven", FadeIn(Circle(.17, color=GREY_B, stroke_width=4).move_to(P(7, 4))), d[6].animate.move_to(P(7, 7)).set_color(BAD).scale(1.3))
        t.do(FadeIn(T("7, not 4", 4.7, 1.4, 48, BAD)), rt=.4)

    def p_weight_2(self, t):
        m, P = self.bad((A0, B0), GREY_B)
        self.show([FadeIn(m)], rt=.4)
        t.at("seven good points", FadeIn(T("7 good points", 4.7, .9, 42, MEAS)))
        t.at("one bad one", FadeIn(T("1 bad point", 4.7, .1, 42, BAD)))

    def p_weight_3(self, t):
        m, P = self.bad((A0, B0), GREY_B)
        self.show([FadeIn(m)], rt=.4)
        L = self.ln(P, A0, B0)
        self.add(L)
        t.at("goes up to meet", Transform(L, self.ln(P, AB, BB, x0=.6)), rt=1.4)
        t.at("zero point six seven", FadeIn(T("slope  0.67", 4.7, 1.6, 44, GREY_B)))
        t.at("zero point eight five", FadeIn(T("slope  0.85", 4.7, .8, 44, EST)))
        t.at("One big residual", FadeIn(self.sqs(P, AB, BB, YB)))

    def p_weight_4(self, t):
        m, P = self.bad((A0, B0), GREY_B)
        self.show([FadeIn(m)], rt=.4)
        t.at("throw the bad point away", FadeIn(strike(Square(.6).move_to(P(7, 7)))))
        t.at("much larger than sigma", FadeIn(T("only if r ≫ σ", 4.7, 1.0, 44)))
        t.at("you will always be right", FadeIn(T("else you learn", 4.7, -.4, 40, RED)), FadeIn(T("nothing", 4.7, -1.0, 40, RED)))

    def sig_bars(self, P, s):
        return VGroup(*[Line(P(u, max(0, v - q)), P(u, min(8.9, v + q)), color=c, stroke_width=6) for u, v, q, c in zip(XM, YB, s, [MEAS] * 6 + [BAD, MEAS])])

    def p_weight_5(self, t):
        m, P = self.bad()
        self.show([FadeIn(m)], rt=.4)
        b = self.sig_bars(P, [.5] * 6 + [2, .5])
        t.at("seven of them are good", *[FadeIn(b[k]) for k in range(8) if k != 6], FadeIn(tex(r"\sigma = 0.5", size=58, color=MEAS).move_to([4.7, 1.4, 0])))
        t.at("a cheap one", FadeIn(b[6]), FadeIn(tex(r"\sigma = 2", size=58, color=BAD).move_to([4.7, .3, 0])))
        t.at("before you measured", FadeIn(T("known before", 4.7, -1.2, 40, GREY_B)))

    def p_weight_6(self, t):
        self.show([], rt=.2)
        t.at("divide each residual", FadeIn(tex(r"\left(\frac{r_i}{\sigma_i}\right)^2", size=92, color=EST).move_to([-3.8, .7, 0])))
        t.at("how many sigmas", FadeIn(T("How many sigmas away?", -3.6, -1.4, 34)))
        t.at("Three units", FadeIn(T("3 units away", 3.4, 1.8, 40, GREY_B)))
        t.at("for a good sensor", FadeIn(tex(r"\frac{3}{0.5} = 6\,\sigma", size=66, color=RED).move_to([3.4, .5, 0])))
        t.at("For the cheap one", FadeIn(tex(r"\frac{3}{2} = 1.5\,\sigma", size=66, color=GREEN).move_to([3.4, -1.3, 0])))

    def p_weight_7(self, t):
        self.show([], rt=.2)
        t.at("one over sigma squared", FadeIn(tex(r"J = \sum \frac{1}{\sigma_i^2}\, r_i^2", size=92).move_to([0, 1.0, 0])))
        t.at("That's its weight", FadeIn(tex(r"\text{weight}\; w_i = \frac{1}{\sigma_i^2}", size=64, color=EST).move_to([-3.2, -1.4, 0])))
        t.at("four times the sigma", FadeIn(T("σ × 4", 3.0, -1.0, 46, BAD)))
        t.at("sixteen times smaller", FadeIn(T("weight ÷ 16", 3.4, -1.8, 46, BAD)))

    def p_weight_8(self, t):
        m, P = self.bad((A0, B0), GREY_B)
        b = self.sig_bars(P, [.5] * 6 + [2, .5])
        self.show([FadeIn(m), FadeIn(b), FadeIn(DashedVMobject(self.ln(P, AB, BB, RED, x0=.6), 30))], rt=.4)
        t.go("the slope is")
        self.play(FadeIn(self.ln(P, AW, BW, x0=.3)), run_time=.6)
        self.play(FadeIn(T("slope", 4.7, 2.0, 40, GREY_B)), FadeIn(T("unweighted 0.85", 4.7, 1.2, 34, RED)), FadeIn(T("weighted 0.73", 4.7, .4, 34, EST)), FadeIn(T("before 0.67", 4.7, -.4, 34, GREY_B)), run_time=.5)

    def p_weight_9(self, t):
        self.show([HD("Gauss, 1809")], rt=.4)
        t.at("the sum of the squared differences", FadeIn(tex(r"\sum", r"w_i", r"(\text{observed} - \text{computed})^2", size=76).move_to([0, .5, 0])))
        t.at("numbers that measure", FadeIn(T("“numbers that measure the degree of precision”", 0, -1.0, 40, EST)))
        t.at("a minimum", FadeIn(T("= minimum", 0, -2.1, 50, GREEN)))

    def p_weight_10(self, t):
        self.show([], rt=.2)
        t.at("one matrix, R", FadeIn(tex(r"\mathbf R = \begin{bmatrix} \sigma_1^2 & & \\ & \sigma_2^2 & \\ & & \ddots \end{bmatrix}", size=64, color=MEAS).move_to([-3.4, 1.1, 0])))
        t.at("The best weight W", FadeIn(tex(r"\mathbf W = \mathbf R^{-1}", size=80, color=EST).move_to([3.4, 1.1, 0])))
        t.at("in the normal equations", FadeIn(tex(r"\mathbf H^T", r"\mathbf W", r"\mathbf H\,\hat{\mathbf x} = \mathbf H^T", r"\mathbf W", r"\mathbf y", size=92).set_color_by_tex("W", EST).move_to([0, -1.6, 0])))

    def p_weight_11(self, t):
        self.show([HD("weighted least squares")], rt=.4)
        t.at("the weight says how loud", FadeIn(self.bar(-2.2, -1.7, 3.0, MEAS, "good sensor")), FadeIn(self.bar(2.2, -1.7, 3.0 / 16, BAD, "cheap sensor")))
        t.at("know your sensors", FadeIn(T("first know your sensors", 0, -2.85, 40, EST)))

    # ============================================================ 5 - the cloud
    def p_cloud_1(self, t):
        m, P = self.marble(line=(A0, B0))
        self.show([FadeIn(m)], rt=.4)
        t.at("our a and b have errors", FadeIn(tex(r"a = 0 \pm\;?", size=64, color=EST).move_to([4.6, 1.2, 0])), FadeIn(tex(r"b = \tfrac23 \pm\;?", size=64, color=EST).move_to([4.6, .1, 0])))

    def ab_chart(self):
        g, P = self.chart((-6.0, -2.4), 6.2, 4.6, (-1.3, 1.3), (.42, .92))
        o = P(0, 2 / 3)
        g = VGroup(Line(P(-1.3, 2 / 3), P(1.3, 2 / 3), color=GREY_B, stroke_width=4), Line(P(0, .42), P(0, .92), color=GREY_B, stroke_width=4),
                   txt("a", 44, GREY_B).move_to(P(1.3, 2 / 3) + .3 * RIGHT), txt("b", 44, GREY_B).move_to(P(0, .92) + .3 * UP))
        return g, P, o

    def small_fit(self, k):
        g, P = self.chart((2.0, -1.8), 4.4, 3.4, (0, 9), (0, 7))
        y = 2 / 3 * XM + _v[k]
        return VGroup(g, *[Dot(P(a, max(0, b)), radius=.09, color=MEAS) for a, b in zip(XM, y)], self.ln(P, *AB400[k], x1=8.8, sw=5))

    def p_cloud_2(self, t):
        g, P, o = self.ab_chart()
        self.show([], rt=.2)
        t.at("what the truth is", FadeIn(tex(r"\text{truth: } a = 0,\; b = \tfrac23", size=52, color=TRUTH).move_to([3.9, 2.4, 0])))
        t.at("eight measurements", FadeIn(s := self.small_fit(0)))
        t.at("one point in this picture", FadeIn(g), FadeIn(Dot(P(*AB400[0]), radius=.11, color=CLOUD)))
        t.at("with new noise", FadeOut(s), FadeIn(self.small_fit(1)), FadeIn(Dot(P(*AB400[1]), radius=.11, color=CLOUD)))

    def p_cloud_3(self, t):
        g, P, o = self.ab_chart()
        self.show([FadeIn(g), FadeIn(VGroup(*[Dot(P(*AB400[k]), radius=.11, color=CLOUD) for k in (0, 1)]))], rt=.4)
        t.at("four hundred times", FadeIn(T("400 times", 4.0, 1.6, 50)))
        t.at("What shape", FadeIn(T("Which shape?", 4.0, .2, 50, EST)))

    def ab_cloud(self, P, sel=slice(None)):
        m = VGroup(*[Dot(P(a, b), radius=.05, color=CLOUD, fill_opacity=.85) for a, b in AB400[sel] if abs(a) < 1.3 and .42 < b < .92])
        m.audit_ok = True
        return m

    def p_cloud_4(self, t):
        g, P, o = self.ab_chart()
        self.show([FadeIn(g)], rt=.3)
        c = self.ab_cloud(P)
        self.play(LaggedStart(*[FadeIn(d) for d in c], lag_ratio=.005), run_time=1.8)
        t.at("a is too large", FadeIn(T("a too large", 4.0, 1.4, 48, RED)))
        t.at("b is almost always", FadeIn(T("b too small", 4.0, .5, 48, RED)))
        t.at("hold hands", FadeIn(Ellipse(width=2.6, height=1.2, color=EST, stroke_width=6).rotate(-.72).move_to(P(.62, .55))))

    def p_cloud_5(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        a = ValueTracker(B0)
        L = always_redraw(lambda: self.ln(P, 3 - 4.5 * a.get_value(), a.get_value(), x0=0, x1=8.6))
        t.at("the middle of the points", FadeIn(L), FadeIn(Triangle(color=EST, fill_color=EST, fill_opacity=1).scale(.22).move_to(P(4.5, 3) + .32 * DOWN)))
        t.at("starts too high", a.animate.set_value(.42), rt=1)
        t.at("it must climb less", FadeIn(T("a up,  b down", 4.7, 1.2, 42, RED)))
        t.at("like a seesaw", FadeIn(T("a seesaw", 4.7, .1, 46, EST)), a.animate.set_value(.66), rt=1.2)
        self.stop(L)

    def p_cloud_6(self, t):
        g, P, o = self.ab_chart()
        self.show([FadeIn(g), FadeIn(self.ab_cloud(P))], rt=.4)
        t.at("two sigmas", FadeIn(tex(r"\sigma_a,\;\sigma_b", size=68, color=CLOUD).move_to([3.9, 1.9, 0])))
        t.at("a third number", FadeIn(T("+ how they go together", 3.9, .8, 34, EST)))
        t.at("the covariance matrix", FadeIn(tex(r"\mathbf P", size=110, color=VEC).move_to([3.9, -.6, 0])), FadeIn(T("covariance matrix", 3.9, -1.7, 42, VEC)))

    OC, KC = (-3.3, -.35), .62

    def p_cloud_7(self, t):
        X = draws(PN, 260)
        self.show([FadeIn(self.cross_axes(self.OC, (2.9, 2.3)))], rt=.4)
        t.at("where a boat is", FadeIn(self.boat((3.9, .8), 1.6, 15)))
        t.at("an error to the east", FadeIn(T("two errors:", 3.9, -.6, 40)), FadeIn(T("east and north", 3.9, -1.2, 40)))
        t.at("we draw one point", LaggedStart(*[FadeIn(d) for d in self.cloud(self.OC, self.KC, X)], lag_ratio=.01), rt=1.6)

    def p_cloud_8(self, t):
        self.show([], rt=.2)
        t.at("as a column", FadeIn(tex(r"\mathbf e = \begin{bmatrix} e_1\\ e_2 \end{bmatrix}", size=64, color=CLOUD).move_to([-4.6, 1.2, 0])))
        t.at("as a row", FadeIn(tex(r"\begin{bmatrix} e_1\\ e_2 \end{bmatrix}\begin{bmatrix} e_1 & e_2 \end{bmatrix}", size=64, color=CLOUD).move_to([-.9, 1.2, 0])))
        t.at("a little matrix", FadeIn(tex(r"= \begin{bmatrix} e_1^2 & e_1e_2\\ e_1e_2 & e_2^2 \end{bmatrix}", size=64).move_to([3.7, 1.2, 0])))
        t.at("take the mean", FadeIn(tex(r"\mathbf P = E\big[\mathbf e\,\mathbf e^T\big]", size=100, color=VEC).move_to([0, -1.4, 0])))

    def pn(self, on=(1, 1), at=(3.7, .9), size=66):
        c = [r"\sigma_1^2", r"\rho\sigma_1\sigma_2" if on[1] else r"\cdot", r"\sigma_2^2"]
        return tex(r"\mathbf P = \begin{bmatrix} " + c[0] + " & " + c[1] + r"\\ " + c[1] + " & " + c[2] + r" \end{bmatrix}", size=size).move_to(pic(at))

    def cl(self, P=PN, n=260, ell=False, o=None, size=34):
        o = o or self.OC
        g = VGroup(self.cross_axes(o, (2.9, 2.3), size=size), self.cloud(o, self.KC, [q for q in draws(P, n) if abs(q[0]) < 4.6 and abs(q[1]) < 3.6]))
        if ell:
            g.add(self.ell(o, self.KC, P))
        return g

    def p_cloud_9(self, t):
        self.show([FadeIn(self.cl())], rt=.4)
        o, k = pic(self.OC), self.KC
        t.at("you find the variances", FadeIn(self.pn((1, 0))))
        t.at("two metres to the east", FadeIn(self.span(o + 2.3 * DOWN, o + 2.3 * DOWN + 2 * k * RIGHT, EST)), FadeIn(T("2 m", self.OC[0] + 1.75, -2.65, 32, EST)))
        t.at("one metre to the north", FadeIn(self.span(o + 3.15 * LEFT, o + 3.15 * LEFT + k * UP, EST)), FadeIn(T("1 m", -6.0, .75, 32, EST)))
        t.at("a four here", FadeIn(tex(r"\mathbf P = \begin{bmatrix} 4 & \cdot\,\\ \cdot & 1 \end{bmatrix}\ \text{m}^2", size=66, color=VEC).move_to([3.9, -1.3, 0])))

    def p_cloud_10(self, t):
        q = self.pn((1, 0), at=(3.7, 1.5), size=60)
        self.show([FadeIn(self.cl()), FadeIn(q)], rt=.4)
        t.at("rho times both sigmas", FadeOut(q), FadeIn(self.pn(at=(3.8, 1.5), size=60)))
        t.at("the correlation", FadeIn(tex(r"-1 \le \rho \le 1", size=56, color=GREY_A).move_to([3.7, .1, 0])))
        t.at("zero point six", FadeIn(tex(r"\rho = 0.6", size=56, color=EST).move_to([3.7, -.8, 0])))
        t.at("one point two", FadeIn(tex(r"\mathbf P = \begin{bmatrix} 4 & 1.2\\ 1.2 & 1 \end{bmatrix}\ \text{m}^2", size=62, color=VEC).move_to([3.7, -2.1, 0])))

    def p_cloud_11(self, t):
        ax = self.cross_axes(self.OC, (2.9, 2.3))
        self.show([FadeIn(ax)], rt=.4)
        c = lab = None
        for cue, r, s, col in (("At zero", 0, ("one error says nothing", "about the other"), CLOUD), ("zero point nine five", .95, ("one error almost", "gives you the other"), EST), ("with a minus", -.6, ("leans to", "the other side"), GREEN)):
            n = self.cloud(self.OC, self.KC, [q for q in draws(cov2(2, 1, r), 260) if abs(q[0]) < 4.6 and abs(q[1]) < 3.5], col)
            m = VGroup(tex(rf"\rho = {r}", size=80, color=col), txt(s[0], 34), txt(s[1], 34)).arrange(DOWN, buff=.35).move_to([4.2, .4, 0])
            t.at(cue, FadeIn(n), FadeIn(m), *([FadeOut(c), FadeOut(lab)] if c else []))
            c, lab = n, m

    def p_cloud_12(self, t):
        g, P, o = self.ab_chart()
        a = VGroup(g, self.ab_cloud(P)).scale(.72).move_to([-3.7, .2, 0])
        self.show([FadeIn(a)], rt=.4)
        t.at("minus zero point nine", FadeIn(tex(r"\rho \approx -0.9", size=60, color=EST).move_to([-3.7, -2.5, 0])))
        t.at("Real orbits", FadeIn(self.sats_pic((3.6, .4), 1.0)), FadeIn(Circle(1.7, color=VC, stroke_width=5).move_to([3.6, .4, 0])))
        t.at("The drag depends on the height", FadeIn(T("size of the orbit", 3.6, 2.5, 36, VC)), FadeIn(T("and drag: linked", 3.6, -1.9, 36, RED)))

    def p_cloud_13(self, t):
        g = self.cl()
        self.show([FadeIn(g)], rt=.4)
        t.at("as an ellipse", Create(self.ell(self.OC, self.KC, PN)), FadeIn(T("the ellipse of P", 3.9, 2.0, 42, EST)), rt=1.2)
        t.at("at the mean", FadeIn(Dot(pic(self.OC), radius=.12, color=RED)), FadeIn(T("middle: the mean", 3.9, 1.1, 38, RED)))
        t.at("For a Gaussian cloud", FadeIn(T("Gaussian:", 3.9, -.5, 40)), FadeIn(tex(r"\text{mean and }\mathbf P\text{ say it all}", size=50).move_to([3.9, -1.2, 0])))

    def p_cloud_14(self, t):
        self.show([FadeIn(self.cl(ell=True))], rt=.4)
        t.at("In one dimension", FadeIn(T("one number:", 3.9, 1.9, 40)), FadeIn(T("68 of 100 inside 1 σ", 3.9, 1.2, 38, CLOUD)))
        t.at("For an ellipse", FadeIn(T("an ellipse:", 3.9, -.1, 40)), FadeIn(T("How many inside?", 3.9, -.8, 38, EST)))
        t.at("Make your guess first", FadeIn(T("guess, then count them", 3.9, -2.0, 34, GREEN)))

    def p_cloud_15(self, t):
        self.show([FadeIn(self.cl(ell=True))], rt=.4)
        t.at("How wide it is", FadeIn(T("diagonal: how wide", 3.9, .9, 38, VEC)))
        t.at("how the errors go together", FadeIn(T("beside it:", 3.9, -.2, 38, GREEN)), FadeIn(T("how they go together", 3.9, -.8, 38, GREEN)))

    # ============================================================ 6 - turn the cloud
    def p_turn_1(self, t):
        self.show([FadeIn(self.cl(ell=True))], rt=.4)
        o = pic(self.OC)
        t.at("along the way", FadeIn(self.cross_axes(self.OC, (2.9, 2.1), ("along", "across"), 30, EST)), FadeIn(self.boat((3.9, 1.2), 1.4, 30)))
        t.at("thirty degrees", FadeIn(Arc(1.5, 0, PI / 6, color=EST, stroke_width=6).shift(o)), FadeIn(T("30°", self.OC[0] + 2.0, .13, 34, EST)))
        t.at("measure again", FadeIn(T("Measure again?", 3.9, -1.0, 44, RED)))

    def p_turn_2(self, t):
        self.show([FadeIn(self.cl(ell=True)), FadeIn(self.cross_axes(self.OC, (2.9, 2.1), ("along", "across"), 30, EST))], rt=.4)
        t.at("The cloud stays", FadeIn(T("the cloud stays", 3.9, 1.8, 42, CLOUD)))
        t.at("with other axes", FadeIn(T("other axes", 3.9, 1.0, 42, EST)))
        t.at("multiplied by an attitude matrix", FadeIn(tex(r"\mathbf e_B = \mathbf A\,\mathbf e_N", size=80, color=VEC).move_to([3.9, -.8, 0])))

    def p_turn_3(self, t):
        self.show([], rt=.2)
        t.at("the mean of the error", FadeIn(tex(r"\mathbf P_N = E\big[\mathbf e_N\,\mathbf e_N^T\big]", size=72).move_to([0, 1.8, 0])))
        t.at("If the column gets", FadeIn(tex(r"\mathbf P_B = E\big[", r"\mathbf A", r"\,\mathbf e_N\,\mathbf e_N^T\,", r"\mathbf A^T", r"\big]", size=72).set_color_by_tex("A", VEC).move_to([0, .3, 0])))
        t.at("out of the mean", FadeIn(tex(r"\mathbf P_B = ", r"\mathbf A", r"\,E\big[\mathbf e_N\,\mathbf e_N^T\big]\,", r"\mathbf A^T", size=72).set_color_by_tex("A", VEC).move_to([0, -1.4, 0])))

    def p_turn_4(self, t):
        self.show([], rt=.2)
        t.at("The new P", FadeIn(tex(r"\mathbf P_{\text{new}} = \mathbf A\,\mathbf P\,\mathbf A^T", size=130, color=VEC).move_to([0, .3, 0])))

    def turned(self, o=None, size=34):
        """The same cloud, drawn with the axes along and across lying straight."""
        o = o or self.OC
        X = [q for q in draws(PN, 260) @ ABN.T if abs(q[0]) < 5]
        return VGroup(self.cross_axes(o, (2.9, 2.1), ("along", "across"), 0, EST, size), self.cloud(o, self.KC, X), self.ell(o, self.KC, PB))

    def p_turn_5(self, t):
        self.show([FadeIn(self.cl(ell=True)), FadeIn(self.cross_axes(self.OC, (2.9, 2.1), ("along", "across"), 30, EST))], rt=.4)
        t.at("wider or narrower", FadeIn(T("along: more or less", 3.9, 1.3, 38)), FadeIn(T("than 2 m?", 3.9, .7, 38)))
        t.at("lean to the same side", FadeIn(T("same lean?", 3.9, -.7, 42, EST)))

    def p_turn_6(self, t):
        self.show([FadeIn(self.turned())], rt=.5)
        m = [self.mat2(q, (3.9, 1.3), 60) for q in ([["4.29", r"\cdot"], [r"\cdot", r"\cdot"]], [["4.29", r"\cdot"], [r"\cdot", "0.71"]], [["4.29", "-0.70"], ["-0.70", "0.71"]])]
        t.at("four point two nine", FadeIn(m[0]))
        t.at("two point one metres", FadeIn(T("σ along = 2.1 m", 3.9, -.3, 40, EST)))
        t.at("zero point eight four", FadeOut(m[0]), FadeIn(m[1]), FadeIn(T("σ across = 0.84 m", 3.9, -1.1, 40, EST)))
        t.at("the corner is now negative", FadeOut(m[1]), FadeIn(m[2]), FadeIn(T("leans the other way", 3.9, -2.1, 38, RED)))

    def p_turn_7(self, t):
        a, b = self.cl(ell=True, size=44), self.turned(size=44)
        for m, x in ((a, -3.4), (b, 3.4)):
            m.scale(.72).move_to([x, .9, 0])
        self.show([FadeIn(a), FadeIn(b)], rt=.5)
        t.at("the correlation has changed", FadeIn(tex(r"\rho = +0.6", size=52, color=CLOUD).move_to([-3.4, -1.3, 0])), FadeIn(tex(r"\rho = -0.4", size=52, color=EST).move_to([3.4, -1.3, 0])))
        t.at("without the name of its frame", FadeIn(tex(r"\text{always say the frame: }\ \mathbf P_N\ \text{or}\ \mathbf P_B", size=54, color=VEC).move_to([0, -2.5, 0])))

    def p_turn_8(self, t):
        o = self.OC
        g = self.cl(ell=True)
        self.show([FadeIn(g[0]), FadeIn(m := VGroup(g[1], g[2]))], rt=.4)
        t.at("A can be any matrix", FadeIn(tex(r"\mathbf y = \mathbf A\,\mathbf x + \mathbf b", size=70).move_to([3.9, 1.7, 0])))
        t.at("add a constant", FadeIn(tex(r"+\,\mathbf b", size=70, color=MEAS).move_to([3.9, .4, 0])))
        t.at("Then the middle moves", m.animate.shift(np.array([.7, .55, 0])), FadeIn(arrow2(pic(o), pic(o) + np.array([.7, .55, 0]), MEAS)))
        t.at("P doesn't change", FadeIn(tex(r"\mathbf P_y = \mathbf A\,\mathbf P\,\mathbf A^T", size=70, color=VEC).move_to([3.9, -1.0, 0])))

    def p_turn_9(self, t):
        g = np.random.default_rng(8)
        q = g.uniform(0, TAU, 260)
        r = 1.0 + .25 * np.sin(3 * q) + g.uniform(-.13, .13, 260)
        X = np.stack([r * np.cos(q), r * np.sin(q)], 1)
        A = np.array([[1.5, .7], [-.3, .9]])
        self.show([], rt=.2)
        t.at("must be Gaussian", FadeIn(self.cloud((-3.9, .3), 1.3, X)), FadeIn(T("not Gaussian at all", -3.9, -2.2, 36, CLOUD)))
        t.at("works for every cloud", FadeIn(arrow2([-1.4, .3, 0], [.6, .3, 0], VEC)), FadeIn(tex(r"\mathbf A", size=60, color=VEC).move_to([-.4, .9, 0])), FadeIn(self.cloud((3.7, .3), 1.3, X @ A.T, EST)))
        t.at("the map is linear", FadeIn(tex(r"\mathbf A\,\mathbf P\,\mathbf A^T\ \text{is still right}", size=50, color=EST).move_to([3.5, -2.2, 0])))

    # ============================================================ 7 - how good
    EST_EQ = r"\hat{\mathbf x} = (\mathbf H^T\mathbf W\mathbf H)^{-1}\mathbf H^T\mathbf W"

    def p_trust_1(self, t):
        self.show([FadeIn(tex(r"\hat{\mathbf x} = ", r"(\mathbf H^T\mathbf W\mathbf H)^{-1}\mathbf H^T\mathbf W", r"\;\mathbf y", size=84).move_to([0, .9, 0]))], rt=.5)
        t.at("a fixed matrix", FadeIn(Brace(Line([-2.4, .3, 0], [3.4, .3, 0]), DOWN, color=EST)), FadeIn(T("a fixed matrix", .5, -.7, 42, EST)))
        t.at("a linear map", FadeIn(T("so it is a linear map", 0, -2.0, 48, VEC)))

    def p_trust_2(self, t):
        self.show([], rt=.2)
        t.at("put in what y is", FadeIn(tex(r"\mathbf y = \mathbf H\,\mathbf x_{\text{true}} + \mathbf v", size=80).move_to([0, 1.5, 0])))
        t.at("the estimate is the truth", FadeIn(tex(r"\hat{\mathbf x} = ", r"\mathbf x_{\text{true}}", r" + ", r"(\mathbf H^T\mathbf W\mathbf H)^{-1}\mathbf H^T\mathbf W", r"\,\mathbf v", size=80).move_to([0, -.7, 0])))
        t.at("a fixed matrix times", FadeIn(T("truth + fixed matrix × noise", 0, -2.1, 44, EST)))

    def p_trust_3(self, t):
        o = (0, -2.0)
        self.show([FadeIn(self.axis1(-2.0)), FadeIn(self.bell(o, 1.3, 3.0))], rt=.4)
        t.at("the estimate is right", FadeIn(DashedLine([0, -2.0, 0], [0, 1.5, 0], color=TRUTH, stroke_width=6)), FadeIn(T("truth", 0, 1.9, 44, TRUTH)))
        t.at("unbiased", FadeIn(tex(r"E[\hat{\mathbf x}] = \mathbf x_{\text{true}}", size=60).move_to([-4.3, 1.2, 0])), FadeIn(T("unbiased", -4.3, .2, 44, GREEN)))
        t.at("A single answer", FadeIn(Dot([1.7, -2.0, 0], radius=.15, color=EST)), FadeIn(T("one answer", 4.2, -1.0, 40, EST)))

    def p_trust_4(self, t):
        self.show([], rt=.2)
        t.at("our rule again", FadeIn(tex(r"\mathbf P = \mathbf A\,\mathbf R\,\mathbf A^T,\qquad \mathbf A = (\mathbf H^T\mathbf W\mathbf H)^{-1}\mathbf H^T\mathbf W", size=60).move_to([0, 1.7, 0])))
        t.at("It looks long", FadeIn(tex(r"\mathbf P = (\mathbf H^T\mathbf W\mathbf H)^{-1}\,\mathbf H^T\mathbf W\,\mathbf R\,\mathbf W\mathbf H\,(\mathbf H^T\mathbf W\mathbf H)^{-1}", size=60).move_to([0, .1, 0])))
        t.at("the inverse of R", FadeIn(tex(r"\mathbf W = \mathbf R^{-1}:\quad \mathbf W\,\mathbf R\,\mathbf W = \mathbf W", size=64, color=EST).move_to([0, -1.6, 0])))

    def p_trust_5(self, t):
        self.show([], rt=.2)
        t.at("P is the inverse", FadeIn(tex(r"\mathbf P = \left(\mathbf H^T\mathbf R^{-1}\mathbf H\right)^{-1}", size=130, color=VEC).move_to([0, .3, 0])))

    def p_trust_6(self, t):
        self.show([FadeIn(tex(r"\mathbf P = \left(\mathbf H^T\mathbf R^{-1}\mathbf H\right)^{-1}", size=110).move_to([0, .8, 0]))], rt=.4)
        t.at("What's missing", FadeIn(T("What is missing?", 0, -1.4, 52, EST)))

    def p_trust_7(self, t):
        self.show([FadeIn(tex(r"\mathbf P = \left(\mathbf H^T\mathbf R^{-1}\mathbf H\right)^{-1}", size=90).move_to([0, 1.5, 0]))], rt=.4)
        t.at("There's no y", FadeIn(tex(r"\text{no } \mathbf y\,!", size=80, color=MEAS).move_to([0, .1, 0])))
        t.at("before you measure", FadeIn(T("known before the first measurement", 0, -1.2, 46, GREEN)))
        t.at("compare two sensors", FadeIn(T("compare sensors and places, years before launch", 0, -2.2, 38, GREY_A)))

    def p_trust_8(self, t):
        o, k = (-3.3, -.2), .8
        P = cov2(1.5, 1.0, .3)
        self.show([FadeIn(self.cross_axes(o, (2.9, 2.3), ("", ""))), FadeIn(self.ell(o, k, P))], rt=.4)
        t.at("one sensor is broken", FadeIn(self.cloud(o, k * .55, draws(P, 120, m=(4.4, 3.2)), RED)), FadeIn(T("the real errors", 3.8, 1.6, 42, RED)))
        t.at("P doesn't notice", FadeIn(T("what P believes", 3.8, .5, 42, EST)))
        t.at("a promise", FadeIn(T("only as true as your R", 3.8, -1.2, 38)))

    def p_trust_9(self, t):
        self.show([], rt=.2)
        t.at("Could a smarter method", FadeIn(self.axis1(-1.6, 5.6)), FadeIn(T("size of the error", 4.2, -2.3, 36, GREY_B)))
        t.at("a lower limit", FadeIn(Rectangle(width=3.2, height=2.6, color=RED, fill_color=RED, fill_opacity=.25, stroke_width=0).move_to([-3.6, -.3, 0])), FadeIn(Line([-2, -1.6, 0], [-2, 1.2, 0], color=RED, stroke_width=8)), FadeIn(T("nobody gets", -3.6, .1, 36, RED)), FadeIn(T("in here", -3.6, -.5, 36, RED)))
        t.at("Cramer and Rao", FadeIn(T("Cramér–Rao bound", -2, 1.7, 40, RED)))
        t.at("sits exactly on it", FadeIn(Dot([-2, -1.6, 0], radius=.2, color=EST)), FadeIn(T("least squares", .4, -1.0, 42, EST)), FadeIn(T("(Gaussian noise)", 3.8, .6, 36, GREY_B)))

    def p_trust_10(self, t):
        self.show([], rt=.2)
        t.at("The matrix inside", FadeIn(tex(r"\mathbf F = \mathbf H^T\mathbf R^{-1}\mathbf H", size=100, color=EST).move_to([0, 1.3, 0])))
        t.at("the information matrix", FadeIn(T("information matrix", 0, .1, 46, EST)))
        t.at("a small P", FadeIn(T("much information = small P", 0, -.9, 42)))
        t.at("You can add it", FadeIn(tex(r"\mathbf F = \mathbf F_1 + \mathbf F_2 + \dots", size=80, color=GREEN).move_to([0, -2.2, 0])))

    OS, KS = (-2.9, -.35), .85

    def strips(self, n):
        c = (MEAS, "#d59bff", GREEN)
        return VGroup(*[self.strip(self.OS, d, s, (2.4, 2.3, 2.1)[i], c[i], .3, self.KS) for i, (d, s) in enumerate(SD[:n])])

    def radar(self, deg, r, c):
        u = np.array([*udir(deg), 0])
        return VGroup(arrow2(pic(self.OS) - r * u, pic(self.OS) - (r - .9) * u, c, sw=8))

    def p_trust_11(self, t):
        self.show([FadeIn(self.boat(self.OS, 1.0, 20))], rt=.4)
        r = VGroup(Dot([-6.2, -.35, 0], radius=.16, color=MEAS), T("radar", -5.95, .2, 32, MEAS))
        t.at("This radar measures", FadeIn(r), FadeIn(DashedLine([-6.0, -.35, 0], [-3.6, -.35, 0], color=MEAS, stroke_width=5)))
        s = self.strips(1)
        t.at("a strip, and not a point", FadeIn(s), FadeIn(T("one measurement", 3.6, 1.2, 40, MEAS)), FadeIn(T("= one strip", 3.6, .6, 40, MEAS)))
        t.at("The sigma is", FadeIn(tex(r"\sigma = 0.5\ \text{m}", size=54, color=MEAS).move_to([3.6, -.7, 0])))

    def p_trust_12(self, t):
        s = self.strips(2)
        self.show([FadeIn(s[0]), FadeIn(self.boat(self.OS, .7, 20))], rt=.4)
        t.at("a second strip", FadeIn(s[1]), FadeIn(tex(r"\sigma = 1\ \text{m}", size=54, color="#d59bff").move_to([3.6, 1.2, 0])))
        t.at("you get an ellipse", Create(self.ell(self.OS, self.KS, P2, EST, 1)), FadeIn(T("two strips", 3.6, -.1, 40)), FadeIn(T("= an ellipse", 3.6, -.7, 40, EST)))

    def p_trust_13(self, t):
        s = self.strips(3)
        self.show([FadeIn(s[0]), FadeIn(s[1]), FadeIn(self.ell(self.OS, self.KS, P2, EST, 1))], rt=.4)
        t.at("a third one", FadeIn(s[2]), FadeIn(tex(r"\sigma = 2\ \text{m}", size=54, color=GREEN).move_to([3.6, 1.2, 0])))
        t.at("Should you use it", FadeIn(T("Use it?", 3.6, -.3, 50, RED)))

    def p_trust_14(self, t):
        o, k = (-3.3, -.35), 1.9
        self.show([FadeIn(self.ell(o, k, P2, GREY_A, 1, dashed=True)), FadeIn(T("two strips", 3.6, 1.7, 40, GREY_A))], rt=.4)
        t.at("Information is added", FadeIn(tex(r"\mathbf F_1 + \mathbf F_2 + \mathbf F_3", size=64, color=GREEN).move_to([3.6, .6, 0])))
        t.at("The ellipse gets smaller", FadeIn(self.ell(o, k, P3, EST, 1, fill=.25)), FadeIn(T("three strips", 3.6, -.5, 40, EST)))
        t.at("nine percent", FadeIn(T("area: −9 %", 3.6, -1.4, 44, EST)))

    def p_trust_15(self, t):
        a = ValueTracker(90)
        o, k = (-2.6, -.3), 1.35

        def make():
            d = a.get_value()
            g = VGroup(self.strip(o, 0, .2, 2.5, MEAS, .3, k), self.strip(o, d, .2, 2.5, "#d59bff", .3, k), self.ell(o, k, pair(d), EST, 1, sw=8, fill=.35))
            return g
        m = always_redraw(make)
        self.show([], rt=.2)
        t.at("two good strips", FadeIn(m), FadeIn(tex(r"\sigma = 0.2\ \text{m}\ \text{each}", size=50, color=MEAS).move_to([3.9, 1.8, 0])))
        t.at("a right angle", FadeIn(q := T("90° apart", 3.9, .7, 42)))
        t.at("Now I turn one", a.animate.set_value(10), rt=2.6)
        self.stop(m)
        t.at("only ten degrees", FadeOut(q), FadeIn(T("10° apart", 3.9, .7, 42)), rt=.5)
        t.at("eight times longer", FadeIn(T("8 × longer", 3.9, -.7, 50, RED)))

    def p_trust_16(self, t):
        self.show([FadeIn(self.sky(9, 60))], rt=.4)
        o = np.array([-3.4, -2.6, 0])
        s = [np.array([-3.9, 1.9, 0]), np.array([-2.9, 2.0, 0])]
        t.at("two stars that are close", *[FadeIn(Star(5, outer_radius=.22, inner_radius=.1, color=VEC, fill_color=VEC, fill_opacity=1).move_to(q)) for q in s], *[FadeIn(arrow2(o, q + .3 * DOWN, VEC, sw=5)) for q in s])
        t.at("where you point", FadeIn(T("pointing: good", 3.4, 1.0, 44, GREEN)))
        t.at("how you're rolled", FadeIn(T("roll: bad", 3.4, .1, 44, RED)), FadeIn(Ellipse(width=2.2, height=.6, color=RED, stroke_width=6).move_to([-3.4, -.4, 0])))
        t.at("almost the same thing", FadeIn(T("nearly the same information", 3.4, -1.6, 32, GREY_A)))

    # ============================================================ 8 - clouds on demand
    def p_make_1(self, t):
        b, a = self.flow((("truth",), ("+ noise",), ("your", "estimator"), ("compare",)), y=.7, colors=[TRUTH, MEAS, EST, WHITE], w=2.35, size=34)
        self.show([], rt=.2)
        for cue, k in (("You choose the truth", 0), ("you add noise", 1), ("you look at what comes out", 2)):
            t.at(cue, FadeIn(b[k]), *([FadeIn(a[k - 1])] if k else []))
        self.play(FadeIn(a[2]), FadeIn(b[3]), run_time=.5)
        t.at("exactly the covariance", FadeIn(T("noise with exactly this covariance", 0, -1.4, 44, MEAS)))

    def p_make_2(self, t):
        o = (-3.4, -.3)
        self.show([], rt=.2)
        t.at("Single numbers", FadeIn(self.mono("0.32  −1.14  0.58  …", 3.2, 1.9, 34, CLOUD)))
        t.at("a round cloud", FadeIn(self.cross_axes(o, (2.4, 2.3), (tex("z_1", size=44, color=GREY_B), tex("z_2", size=44, color=GREY_B)))), FadeIn(self.cloud(o, .75, draws(np.eye(2), 260))))
        t.at("the unit matrix", FadeIn(self.mat2([["1", "0"], ["0", "1"]], (3.5, .2), 70)))
        t.at("these numbers z", FadeIn(tex(r"\mathbf z", size=100, color=CLOUD).move_to([3.5, -1.8, 0])))

    def round2(self, target=True):
        a, b = (-4.2, -.1), (4.0, -.1)
        g = VGroup(self.cross_axes(a, (2.0, 2.0), ("", "")), self.cloud(a, .62, draws(np.eye(2), 220)), arrow2([-1.5, -.1, 0], [1.0, -.1, 0], EST))
        return g, VGroup(self.cross_axes(b, (2.4, 2.0), ("", "")), self.cloud(b, .45, draws(PN, 220), EST), self.ell(b, .45, PN, EST))

    def p_make_3(self, t):
        a, b = self.round2()
        self.show([FadeIn(a)], rt=.5)
        t.at("a tilted cigar", FadeIn(b[0]), FadeIn(b[2]), FadeIn(T("?", -.25, .7, 90, EST)))

    def p_make_4(self, t):
        self.show([], rt=.2)
        t.at("the square root of P", FadeIn(tex(r"\text{“}\sqrt{\mathbf P}\,\text{”}", size=90).move_to([-4.4, 1.3, 0])))
        t.at("the Cholesky factor", FadeIn(T("Cholesky factor", 2.4, 2.3, 42, EST)), FadeIn(tex(r"\mathbf L = \begin{bmatrix} \ast & \\ \ast & \ast \end{bmatrix}", size=76, color=EST).move_to([2.4, .75, 0])))
        z = tex("0", size=76, color=RED).move_to([3.95, 1.1, 0])
        for q in z.get_family():
            q.audit_ok = True
        t.at("zeros above", FadeIn(z))
        t.at("L times L transpose", FadeIn(tex(r"\mathbf L\,\mathbf L^T = \mathbf P", size=110, color=VEC).move_to([0, -1.6, 0])))

    def p_make_5(self, t):
        a, b = self.round2()
        g = VGroup(a, b).scale(.75).shift(.55 * UP)
        self.show([FadeIn(g)], rt=.4)
        t.at("you have z", FadeIn(tex(r"\mathbf z,\quad \mathbf L\mathbf L^T = \mathbf P,\quad \mathbf A\mathbf P\mathbf A^T", size=56, color=GREY_A).move_to([0, 2.5, 0])))
        t.at("What do you do", FadeIn(tex(r"\mathbf x = \;?", size=90, color=EST).move_to([0, -1.6, 0])))
        t.at("ten thousand points", FadeIn(T("then test it with 10 000 points", 0, -2.7, 40, GREEN)))

    def p_make_6(self, t):
        ax = self.cross_axes(self.OC, (2.9, 2.3), ("", ""))
        self.show([FadeIn(ax)], rt=.4)
        r = [.6, .9, .99, 1.0]
        c = self.cloud(self.OC, self.KC, draws(cov2(2, 1, .6), 220))
        self.play(FadeIn(c), run_time=.4)
        t.go("Let rho go")
        for q in r[1:]:
            self.play(Transform(c, self.cloud(self.OC, self.KC, draws(cov2(2, 1, q), 220))), run_time=.6)
        self.play(FadeIn(tex(r"\rho = 1", size=72, color=EST).move_to([3.8, 1.8, 0])), run_time=.4)
        t.at("semi definite", FadeIn(T("semi-definite", 3.8, .6, 44, RED)))
        t.at("Cholesky stops", FadeIn(self.mono("not positive", 3.8, -.6, 34, RED)), FadeIn(self.mono("definite!", 3.8, -1.2, 34, RED)))

    def p_make_7(self, t):
        g = VGroup(self.cross_axes(self.OC, (2.9, 2.3), ("", "")), self.cloud(self.OC, self.KC, draws(cov2(2, 1, 1), 220)))
        self.show([FadeIn(g)], rt=.4)
        u = np.array([2, 1, 0]) / math.sqrt(5)
        w = np.array([-1, 2, 0]) / math.sqrt(5)
        o = pic(self.OC)
        t.at("the eigenvectors of P", FadeIn(arrow2(o, o + 2.0 * u, EST)), FadeIn(arrow2(o, o + 1.1 * w, GREEN)), FadeIn(tex(r"\mathbf P = \mathbf V\,\mathbf D\,\mathbf V^T", size=66).move_to([3.8, 1.7, 0])))
        t.at("Here they're five", FadeIn(tex(r"\mathbf D = \begin{bmatrix} 5 & 0\\ 0 & 0 \end{bmatrix}", size=66, color=EST).move_to([3.8, 0, 0])))
        t.at("nothing happens", FadeIn(T("0: nothing happens here", 3.9, -1.7, 32, GREEN)))

    def p_make_8(self, t):
        self.show([], rt=.2)
        t.at("Cholesky suddenly stops", FadeIn(self.card([self.mono("LinAlgError: not positive definite", 0, 0, 34, RED)], (0, 1.3, 0), 9.6)))
        t.at("isn't a real covariance", FadeIn(T("P is no covariance anymore", 0, -.4, 48, RED)))
        t.at("In lecture two", FadeIn(T("how does this happen?  Lecture 2", 0, -1.8, 42, GREY_A)))

    # ============================================================ 9 - digits
    def p_digits_1(self, t):
        m, P = self.marble(line=(A0, B0))
        self.show([FadeIn(m)], rt=.4)
        t.at("a trap", FadeIn(T("the trap", 4.7, 1.0, 50, RED)), FadeIn(T("is in here:", 4.7, .2, 40, GREY_A)), FadeIn(tex(r"\mathbf H^T\mathbf H", size=80, color=RED).move_to([4.7, -.9, 0])))

    def p_digits_2(self, t):
        m, P = self.marble()
        self.show([FadeIn(m)], rt=.4)
        t.at("We take them as seconds", FadeIn(T("x: seconds on a clock", 4.6, 2.2, 30)))
        t.at("It shows", LaggedStart(*[FadeIn(self.mono(f"100 000 00{k}", 4.7, 1.2 - .75 * (k - 1), 36, MEAS)) for k in (1, 2, 3)], lag_ratio=.9), rt=3.4)
        t.do(FadeIn(self.mono("…", 4.7, -1.1, 36, MEAS)), rt=.3)

    def p_digits_3(self, t):
        self.show([], rt=.2)
        t.at("the slope must still be", FadeIn(tex(r"\text{slope} = \tfrac23 = 0.667\;?", size=90, color=EST).move_to([0, .3, 0])))

    def p_digits_4(self, t):
        self.show([HD("normal equations, double precision")], rt=.4)
        t.at("zero point five eight", FadeIn(self.mono("slope = 0.583", 0, .5, 66, RED)))
        t.at("No error, no warning", FadeIn(T("no error, no warning", 0, -.9, 46, GREY_A)))

    def num17(self, tail, y, c):
        a = self.mono("80 000 007 200 000 ", 0, 0, 52)
        b = self.mono(tail, 0, 0, 52, c)
        return VGroup(a, b).arrange(RIGHT, buff=.35).move_to([.6, y, 0])

    def p_digits_5(self, t):
        self.show([], rt=.2)
        t.at("the sum of all x squared", FadeIn(tex(r"\textstyle\sum x^2 =", size=64).move_to([-4.6, 2.2, 0])))
        t.at("seventeen digits", FadeIn(self.num17("204", 1.1, EST)))
        t.at("the last three", FadeIn(T("the marble", 4.6, 2.0, 38, EST)))
        t.at("about sixteen digits", FadeIn(T("the computer keeps about 16 digits", 0, -.2, 42, GREY_A)))
        t.at("it stores", FadeIn(self.num17("208", -1.5, RED)))

    def p_digits_6(self, t):
        self.show([], rt=.2)
        t.at("subtract two giants", FadeIn(tex(r"8\textstyle\sum x^2 - \left(\sum x\right)^2", size=76).move_to([0, 1.8, 0])), FadeIn(T("giant  −  giant", 0, .8, 42, GREY_B)))
        t.at("It should be", FadeIn(T("exact:  336", 0, -.2, 50, GREEN)))
        t.at("The computer gets", FadeIn(T("computer:  384", 0, -1.1, 50, RED)))
        t.at("it gets zero", FadeIn(T("clock at 200 million:  0", 0, -2.2, 46, RED)))

    def p_digits_7(self, t):
        self.show([], rt=.2)
        t.at("the condition number", FadeIn(tex(r"\operatorname{cond}(\mathbf H)", size=100, color=VEC).move_to([0, 1.7, 0])))
        a, b = (-3.6, -1.0), (3.6, -1.0)
        t.at("close to one", FadeIn(self.ell(a, .8, np.eye(2), GREEN, 1.3, 8)), FadeIn(T("near 1: good", -3.6, -2.6, 40, GREEN)))
        t.at("If it's huge", FadeIn(self.ell(b, .8, cov2(2.6, .12, 0), RED, 1.0, 8)), FadeIn(T("huge: one direction is weak", 3.4, -2.6, 36, RED)))

    def p_digits_8(self, t):
        self.show([], rt=.2)
        t.at("you square this number", FadeIn(tex(r"\operatorname{cond}(\mathbf H^T\mathbf H) = \operatorname{cond}(\mathbf H)^2", size=88, color=RED).move_to([0, 1.0, 0])))
        t.at("it's over once", FadeIn(tex(r"\text{over once } \operatorname{cond}(\mathbf H) \ge 10^7", size=68).move_to([0, -1.2, 0])), FadeIn(T("(double precision)", 0, -2.2, 38, GREY_B)))

    def p_digits_9(self, t):
        self.show([FadeIn(tex(r"\mathbf H^T\mathbf H", size=120).move_to([0, .8, 0]))], rt=.4)
        t.at("without ever doing that", FadeIn(strike(Rectangle(width=3.2, height=1.5).move_to([0, .8, 0]))), FadeIn(T("Is there another way?", 0, -1.2, 48, EST)))

    def qr_pic(self, y=.4):
        def box(w, h, s, c):
            return VGroup(Rectangle(width=w, height=h, color=c, fill_color=c, fill_opacity=.2, stroke_width=5), tex(s, size=60, color=c))
        tr = VGroup(Polygon([-.8, .8, 0], [.8, .8, 0], [.8, -.8, 0], color=EST, fill_color=EST, fill_opacity=.3, stroke_width=5), tex(r"\mathbf R_1", size=48, color=EST).move_to([.32, .35, 0]), tex("0", size=48, color=GREY_B).move_to([-.45, -.45, 0]))
        g = VGroup(box(1.6, 3.6, r"\mathbf H", CLOUD), tex("=", size=80), box(1.6, 3.6, r"\mathbf Q_1", GREEN), tr).arrange(RIGHT, buff=.45)
        tr.align_to(g[0], UP)
        return g.move_to([-2.9, y - .3, 0])

    def p_digits_10(self, t):
        g = self.qr_pic()
        self.show([FadeIn(g[0])], rt=.4)
        t.at("split into two matrices", FadeIn(g[1:]))
        t.at("perpendicular", FadeIn(T("columns: perpendicular,", 3.9, 1.6, 34, GREEN)), FadeIn(T("length 1", 3.9, 1.0, 34, GREEN)), FadeIn(tex(r"\mathbf Q_1^T\mathbf Q_1 = \mathbf I", size=54, color=GREEN).move_to([3.9, .2, 0])))
        t.at("a triangle", FadeIn(T("a triangle", 3.9, -.9, 40, EST)))
        t.at("Q R decomposition", FadeIn(T("QR decomposition", 3.9, -2.0, 42, VEC)))

    def p_digits_11(self, t):
        g = self.qr_pic()
        self.show([FadeIn(g)], rt=.4)
        t.at("It only turns things", FadeIn(tex(r"\mathbf Q_1\text{: harmless}", size=54, color=GREEN).move_to([3.9, 1.2, 0])))
        t.at("in the little triangle", FadeIn(tex(r"\operatorname{cond}(\mathbf R_1) = \operatorname{cond}(\mathbf H)", size=48, color=EST).move_to([3.7, -.2, 0])))
        t.at("not squared", FadeIn(T("not squared", 3.9, -1.4, 44, EST)))

    def p_digits_12(self, t):
        self.show([HD("same clock, same 16 digits")], rt=.4)
        t.go("It says")
        self.play(FadeIn(T("normal equations", -3.2, .8, 42, GREY_A)), FadeIn(self.mono("0.583", 3.0, .8, 60, RED)), run_time=.5)
        self.play(FadeIn(T("QR", -3.2, -.7, 48, GREY_A)), FadeIn(self.mono("0.667", 3.0, -.7, 60, GREEN)), run_time=.5)

    def p_digits_13(self, t):
        self.show([], rt=.2)
        t.at("Put them into", FadeIn(tex(r"\mathbf H = \mathbf Q_1\mathbf R_1\ \longrightarrow\ \mathbf H^T\mathbf H\,\hat{\mathbf x} = \mathbf H^T\mathbf y", size=72).move_to([0, 1.2, 0])))
        t.at("how much disappears", FadeIn(T("What is left?", 0, -.2, 48, EST)))
        t.at("find P from R one", FadeIn(tex(r"\mathbf P = \;?\quad\text{from } \mathbf R_1\text{ alone}", size=68, color=EST).move_to([0, -1.7, 0])))

    def p_digits_14(self, t):
        self.show([], rt=.2)
        t.at("from the first measurement", FadeIn(self.mono("100 000 003", -3.3, 1.2, 44, GREY_A)), FadeIn(arrow2([-.9, 1.2, 0], [.9, 1.2, 0], EST)), FadeIn(self.mono("3 s", 3.0, 1.2, 50, GREEN)))
        t.at("choose units", FadeIn(self.mono("7 000 000 m", -3.3, -.1, 44, GREY_A)), FadeIn(arrow2([-.9, -.1, 0], [.9, -.1, 0], EST)), FadeIn(self.mono("7.0 (10³ km)", 3.5, -.1, 42, GREEN)))
        t.at("This is called scaling", FadeIn(T("scaling: a good habit, but no cure", 0, -1.8, 46, VEC)))

    def p_digits_15(self, t):
        self.show([HD("Bierman and Thornton, JPL, 1976")], rt=.4)
        t.at("We will use the better method", FadeIn(T("later, when we see a problem", 0, .8, 46, GREY_A)))
        t.at("a smoker who promises", FadeIn(T("like a smoker who promises to stop", 0, -.6, 44, RED)), FadeIn(T("when the doctor finds something", 0, -1.3, 44, RED)))

    def p_digits_16(self, t):
        self.show([FadeIn(Circle(1.5, color=GREY_A, fill_color=GREY_C, fill_opacity=.8, stroke_width=3).move_to([-4.0, .2, 0])), FadeIn(VGroup(*[Circle(r, color=GREY_B, fill_color=GREY_D, fill_opacity=.7, stroke_width=0).move_to([-4 + x, .2 + y, 0]) for x, y, r in ((-.5, .5, .3), (.5, .2, .22), (-.1, -.6, .36), (.7, -.6, .16), (-.9, -.3, .16))]))], rt=.5)
        t.at("The navigation filter of Apollo", FadeIn(T("Apollo", 2.4, 1.9, 50)), rt=.6)
        t.at("with P itself", FadeIn(tex(r"\text{not}\ \mathbf P", size=76, color=RED).move_to([2.4, .6, 0])))
        t.at("a square root of it", FadeIn(tex(r"\text{but “}\sqrt{\mathbf P}\,\text{”}", size=76, color=GREEN).move_to([2.4, -.8, 0])))

    def p_digits_17(self, t):
        self.show([], rt=.2)
        t.at("on paper", FadeIn(T("on paper", -3.4, 1.6, 44, GREY_A)), FadeIn(tex(r"\mathbf H^T\mathbf H\,\hat{\mathbf x} = \mathbf H^T\mathbf y", size=70).move_to([-3.4, .3, 0])))
        t.at("in your program", FadeIn(T("in your program", 3.4, 1.6, 44, GREEN)), FadeIn(tex(r"\mathbf H = \mathbf Q_1\mathbf R_1", size=84, color=GREEN).move_to([3.4, .3, 0])))

    # ============================================================ 10 - back to the orbit
    def sea(self, k=.5, o=(-5.9, -2.7)):
        """The map with the lighthouses: a function (km) -> point."""
        o = pic(o)

        def P(q):
            return o + k * np.array([q[0], q[1], 0])
        g = VGroup(*[VGroup(Triangle(color=c, fill_color=c, fill_opacity=1).scale(.2), Dot(radius=.09, color=VEC).shift(.22 * UP)).move_to(P(q)) for q, c in zip(LH, (MEAS, "#d59bff", GREEN))])
        return g, P

    def ring(self, P, i, r, sw=5, dashed=False):
        q = np.linspace(0, TAU, 241)
        X = [P(LH[i] + r * np.array([np.cos(a), np.sin(a)])) for a in q]
        c = (MEAS, "#d59bff", GREEN)[i]
        g = VGroup(*[VMobject(color=c, stroke_width=sw).set_points_as_corners(s) for s in run_of(X, lambda p: -6.5 < p[0] < 1.4 and -2.95 < p[1] < 2.5)])
        return VGroup(*[DashedVMobject(m, 24) for m in g]) if dashed else g

    def p_orbit_1(self, t):
        self.show([], rt=.2)
        t.at("a line", FadeIn(Line([-5.8, -1.2, 0], [-2.0, 1.4, 0], color=EST, stroke_width=8)), FadeIn(T("easy", -3.9, -2.2, 42, GREEN)))
        t.at("An orbit isn't a line", FadeIn(self.sats_pic((3.8 - 1.564, .2), .45)), FadeIn(Ellipse(width=5.0, height=3.9, color=EST, stroke_width=8).move_to([3.8, .2, 0])), FadeIn(T("?", 4.6, .2, 90, RED)))

    def p_orbit_2(self, t):
        g, P = self.sea()
        self.show([], rt=.2)
        t.at("three lighthouses", FadeIn(g))
        for i, cue in enumerate(("Seven point three", "five point six", "five point one")):
            t.at(cue, FadeIn(self.ring(P, i, RNG[i])), FadeIn(T(f"{RNG[i]} km", 4.3, 1.8 - .8 * i, 46, (MEAS, "#d59bff", GREEN)[i])), rt=.6)
        t.at("Where are you", FadeIn(T("Where are you?", 4.4, -1.4, 40, EST)))

    def p_orbit_3(self, t):
        self.show([], rt=.2)
        t.at("a square root in it", FadeIn(tex(r"r_i = \sqrt{(x-x_i)^2 + (y-y_i)^2} + v_i", size=76).move_to([0, 1.2, 0])))
        t.at("not a matrix times x", FadeIn(tex(r"\neq \mathbf H\,\mathbf x + \mathbf v", size=76, color=RED).move_to([0, -.4, 0])))
        t.at("nonlinear", FadeIn(tex(r"\mathbf y = \mathbf h(\mathbf x) + \mathbf v\quad\text{nonlinear}", size=68, color=VEC).move_to([0, -2.0, 0])))

    def p_orbit_4(self, t):
        c = VMobject(color=CLOUD, stroke_width=8).set_points_as_corners([[x, -2.2 + .1 * (x + 5.8) ** 2, 0] for x in np.linspace(-5.8, .9, 80)])
        self.show([FadeIn(c)], rt=.4)
        t.at("a straight line", FadeIn(T("curved", 4.6, 1.5, 44, CLOUD)), FadeIn(T("straight?", 4.6, .5, 44, EST)))

    def p_orbit_5(self, t):
        g, P = self.sea()
        self.show([FadeIn(g)] + [FadeIn(self.ring(P, i, RNG[i], 4)) for i in range(3)], rt=.4)
        t.at("So take a guess", FadeIn(Dot(P(WAY[0]), radius=.15, color=EST)), FadeIn(T("a guess", 4.3, 1.9, 44, EST)))
        u = [(WAY[0] - q) / np.linalg.norm(WAY[0] - q) for q in LH]
        c = (MEAS, "#d59bff", GREEN)
        s = VGroup(*[Line(P(WAY[0] - 1.7 * np.array([-v[1], v[0]])), P(WAY[0] + 1.7 * np.array([-v[1], v[0]])), color=c[i], stroke_width=8) for i, v in enumerate(u)])
        t.at("look like straight strips", FadeIn(s), FadeIn(T("close up: straight", 4.4, .9, 34)))
        t.at("how each distance changes", FadeIn(tex(r"\mathbf H = \frac{\partial \mathbf h}{\partial \mathbf x}", size=76, color=VEC).move_to([4.3, -.8, 0])))

    def p_orbit_6(self, t):
        g, P = self.sea()
        self.show([FadeIn(g)] + [FadeIn(self.ring(P, i, RNG[i], 4)) for i in range(3)] + [FadeIn(Dot(P(WAY[0]), radius=.15, color=EST))], rt=.4)
        t.at("what you would measure", FadeIn(VGroup(*[DashedLine(P(q), P(WAY[0]), color=GREY_A, stroke_width=4) for q in LH])))
        t.at("These are the residuals", FadeIn(tex(r"\Delta\mathbf y = \mathbf y - \mathbf h(\mathbf x_c)", size=56, color=RED).move_to([4.2, 1.6, 0])))
        t.at("the best step", FadeIn(tex(r"\mathbf H\,\Delta\mathbf x \approx \Delta\mathbf y", size=64).move_to([4.2, .3, 0])), FadeIn(arrow2(P(WAY[0]), P(WAY[1]), EST, sw=8)))
        t.at("just the best step", FadeIn(T("a step, not a place", 4.2, -1.1, 38, EST)))

    def p_orbit_7(self, t):
        g, P = self.sea()
        self.show([FadeIn(g)] + [FadeIn(self.ring(P, i, RNG[i], 4)) for i in range(3)] + [FadeIn(Dot(P(WAY[0]), radius=.12, color=EST))], rt=.4)
        t.go("The first step")
        for k, (cue, s) in enumerate((("The first step", "4 km"), ("The second one", "1 km"), ("The third is", "34 m"), ("the fourth one", "< 0.5 m"))):
            m = [FadeIn(Dot(P(WAY[k + 1]), radius=.12, color=EST))]
            if k < 2:
                m.append(FadeIn(Line(P(WAY[k]), P(WAY[k + 1]), color=EST, stroke_width=6)))
            t.at(cue, *m, FadeIn(T(f"step {k + 1}:  {s}", 4.3, 1.9 - .85 * k, 44, EST if k < 3 else GREEN)), rt=.6)

    def p_orbit_8(self, t):
        self.show([], rt=.2)
        t.at("The Gauss method", FadeIn(T("differential correction", 0, 2.3, 48, VEC)))
        t.at("six numbers", FadeIn(tex(r"\mathbf x\text{: the six numbers of the orbit}", size=58, color=EST).move_to([0, 1.0, 0])))
        t.at("your orbit propagator", FadeIn(tex(r"\mathbf h\text{: your orbit propagator}", size=58).move_to([0, -.2, 0])))
        t.at("how each measurement would change", FadeIn(tex(r"\mathbf H\text{: change of each measurement per change of }\mathbf x", size=54, color=CLOUD).move_to([0, -1.4, 0])))

    def p_orbit_9(self, t):
        self.show([], rt=.2)
        t.at("a first guess", FadeIn(T("you need a first guess", 0, 1.5, 50)))
        t.at("the steps can run away", FadeIn(VMobject(color=RED, stroke_width=7).set_points_as_corners([[-3, -.6, 0], [-1.6, 0, 0], [-1.9, -1.4, 0], [.6, .4, 0], [.2, -2.2, 0], [4.8, .3, 0]])), FadeIn(Dot([-3, -.6, 0], radius=.14, color=EST)))
        t.at("An orbit does", FadeIn(T("line: no problem     orbit: be careful", 0, -2.7, 40, GREY_A)))

    # ============================================================ recap
    def p_recap_1(self, t):
        m, P = self.marble(line=(A0, B0))
        self.show([FadeIn(m)], rt=.4)
        t.at("true values plus noise", FadeIn(tex(r"\mathbf y = \mathbf H\mathbf x + \mathbf v", size=62).move_to([4.6, 1.6, 0])))
        t.at("make the squared residuals", FadeIn(self.sqs(P, A0, B0)), FadeIn(T("smallest squares", 4.6, .2, 34, RED)))

    def p_recap_2(self, t):
        self.show([], rt=.2)
        t.at("the inverse of R", FadeIn(tex(r"\mathbf W = \mathbf R^{-1}", size=84, color=EST).move_to([0, 1.2, 0])))
        t.at("the normal equations", FadeIn(tex(r"\mathbf H^T\mathbf W\mathbf H\,\hat{\mathbf x} = \mathbf H^T\mathbf W\,\mathbf y", size=96).move_to([0, -.9, 0])))

    def p_recap_3(self, t):
        self.show([FadeIn(self.cl(ell=True))], rt=.4)
        t.at("It moves with", FadeIn(tex(r"\mathbf A\,\mathbf P\,\mathbf A^T", size=80, color=VEC).move_to([3.9, 1.2, 0])))
        t.at("the inverse of the information", FadeIn(tex(r"\mathbf P = (\mathbf H^T\mathbf R^{-1}\mathbf H)^{-1}", size=60, color=EST).move_to([3.9, -.4, 0])))
        t.at("before you measure", FadeIn(T("known before", 3.9, -1.6, 40, GREEN)))

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("On paper", FadeIn(tex(r"\text{paper: } \mathbf H^T\mathbf H", size=84).move_to([0, 1.0, 0])))
        t.at("In the computer", FadeIn(tex(r"\text{computer: } \mathbf Q_1\mathbf R_1", size=84, color=GREEN).move_to([0, -.8, 0])))

    def p_recap_5(self, t):
        self.show([HD("now you")], rt=.4)
        self.rows(t, (("four functions", "four functions:  gnclab check m05.L1", WHITE), ("In derivation D one", "D1: two errors that hold hands", VEC), ("in D two", "D2: two measurements of one number", GREEN), ("guess where the answer", "first guess where the answer lies", RED)), y=1.4, dy=1.05, size=44)

    def p_recap_6(self, t):
        self.show([], rt=.2)
        P = [np.array([-5.2 + 1.3 * k, -.2 + .9 * np.sin(.5 * k), 0]) for k in range(9)]
        t.at("a new measurement every second", LaggedStart(*[FadeIn(VGroup(Dot(p, radius=.13, color=MEAS), Line(p + .9 * DOWN, p + .2 * DOWN, color=GREY_B, stroke_width=4))) for p in P], lag_ratio=.3), rt=2.2)
        t.at("from the beginning each time", FadeIn(T("Start again each time?", 0, 2.1, 50, RED)))

    def p_recap_7(self, t):
        b, a = self.flow((("last estimate", "and its P"), ("let them", "move"), ("correct with", "the new one")), y=.8, colors=[EST, CLOUD, MEAS], w=3.3, size=36)
        self.show([], rt=.2)
        t.at("You keep the last estimate", FadeIn(b[0]))
        t.at("you let them move", FadeIn(a[0]), FadeIn(b[1]))
        t.at("you correct them", FadeIn(a[1]), FadeIn(b[2]))
        t.at("That's the Kalman filter", FadeIn(T("Lecture 2: the Kalman filter", 0, -1.7, 50, VEC)))
