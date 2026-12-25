"""m05.L4 - Tuning, consistency and smoothing: the pictures.

The words are in L4_consistency.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture never works out a NEES value from a given two dimensional
error and P, does not say how many degrees of freedom the sum over the flights has, does not
name the rank of a concrete system, does not solve the balance of the steady state
(derivation D7) and gives no numbers of a scalar smoother step.
Sources: L4_consistency.sources.md.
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

FUT, OK_, BAD, SHY = "#d59bff", GREEN, "#ff8a80", "#7fc4ff"                       # the future, honest, too sure, too scared

# ---------------------------------------------------------------------------- the boat: place and speed, one second per step
F = np.array([[1, 1.0], [0, 1]])
_A, _G = np.array([[0, 1.0], [0, 0]]), np.diag([0, 1.0])
WIND1 = sum(expm(_A * s) @ _G @ expm(_A * s).T for s in (np.arange(400) + .5) / 400) / 400
P0 = np.diag([10, 1.0])


def fleet(ratio, q=.1, flights=100, steps=50, seed=7):
    """The same mission many times. ratio: the wind that the filter believes, over the true wind."""
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(WIND1 * q)
    x, xh, P = rng.normal(size=(flights, 2)) * np.sqrt(np.diag(P0)), np.zeros((flights, 2)), P0.copy()
    out = [np.einsum("ij,jk,ik->i", x, np.linalg.inv(P), x)]
    for _ in range(steps):
        x = x @ F.T + rng.normal(size=(flights, 2)) @ L.T
        z = x[:, 0] + rng.normal(size=flights)
        xh, P = xh @ F.T, F @ P @ F.T + q * ratio * WIND1
        S = P[0, 0] + 1
        K = P[:, 0] / S
        xh = xh + (z - xh[:, 0])[:, None] * K
        P = P - np.outer(K, K) * S
        e = x - xh
        out.append(np.einsum("ij,jk,ik->i", e, np.linalg.inv(P), e))
    return np.array(out)


def voyage(ratio, q, steps, seed, gap=()):
    """One flight. Returns truth, estimate, P, prediction, predicted P, scaled surprises."""
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(WIND1 * q)
    x, xh, P = rng.normal(size=2) * np.sqrt(np.diag(P0)), np.zeros(2), P0.copy()
    X, XF, PF, XP, PP, NU = [x], [xh], [P], [xh], [P], []
    for k in range(1, steps + 1):
        x = F @ x + L @ rng.normal(size=2)
        z = x[0] + rng.normal()
        xh, P = F @ xh, F @ P @ F.T + q * ratio * WIND1
        XP.append(xh)
        PP.append(P)
        if k not in gap:
            S = P[0, 0] + 1
            K = P[:, 0] / S
            NU.append((z - xh[0]) / S ** .5)
            xh, P = xh + K * (z - xh[0]), P - np.outer(K, K) * S
        X.append(x)
        XF.append(xh)
        PF.append(P)
    return [np.array(a) for a in (X, XF, PF, XP, PP, NU)]


def smooth(XF, PF, XP, PP):
    xs, Ps = XF.copy(), PF.copy()
    for k in range(len(XF) - 2, -1, -1):
        C = PF[k] @ F.T @ np.linalg.inv(PP[k + 1])
        xs[k], Ps[k] = XF[k] + C @ (xs[k + 1] - XP[k + 1]), PF[k] + C @ (Ps[k + 1] - PP[k + 1]) @ C.T
    return xs, Ps


LO, HI = chi2.ppf([.025, .975], 200) / 100
assert f"{LO:.2f} {HI:.2f}" == "1.63 2.41"
RUNS = {r: fleet(r) for r in (1, .25, 4)}
MEAN = {r: a.mean(1) for r, a in RUNS.items()}
assert ((MEAN[1] < LO) | (MEAN[1] > HI)).sum() == 2 and len(MEAN[1]) == 51
assert [round(MEAN[r][5:].mean(), 1) for r in (1, .25, 4)] == [2.0, 4.6, 1.3]
ONE = RUNS[1][:, 8]
assert [f"{v:.1f}" for v in ONE[:3]] == ["2.0", "0.7", "1.4"] and 7 < ONE.max() < 7.2 and ONE.argmax() == 49
ALL = RUNS[1].ravel()
assert len(ALL) == 5100 and .045 < (ALL > 6).mean() < .055 and .6 < (ALL < 2).mean() < .66 and abs(chi2.sf(6, 2) - .05) < .001

LONG = {r: voyage(r, .1, 4000, 1)[5][20:] for r in (1, .25, 4, .1)}
NIS = {r: (v ** 2).mean() for r, v in LONG.items()}
LAG = {r: (v[1:] * v[:-1]).sum() / (v ** 2).sum() for r, v in LONG.items()}
assert [f"{NIS[r]:.1f}" for r in (1, .25, 4)] == ["1.0", "1.4", "0.8"] and abs(LAG[1]) < .03 and f"{LAG[.1]:.1f}" == "0.5"

LX, LXF, LPF, *_ = voyage(1e-3, .1, 150, 40)
LERR, LSIG = np.abs(LX - LXF)[:, 0], 2 * LPF[:, 0, 0] ** .5
assert 11 < LERR.max() < 11.5 and .7 < LSIG[-1] < .75 and LERR[:15].max() < 3.7

TUN = range(20, 36)
TX_, TXF, TPF, TXP, TPP, _ = voyage(1, .02, 60, 5, TUN)
TXS, TPS = smooth(TXF, TPF, TXP, TPP)
TSF, TSS = TPF[:, 0, 0] ** .5, TPS[:, 0, 0] ** .5
assert f"{TSF[35]:.1f}" == "6.9" and f"{TSS[28]:.1f}" == "1.2" and np.isclose(TSF[-1], TSS[-1]) and (TSS <= TSF + 1e-12).all()


def weights(q, n=20):
    """How much each of n old measurements still counts in a filter for one number."""
    P, w = 1e6, np.zeros(0)
    for _ in range(n):
        P += q
        K = P / (P + 1)
        w, P = np.append(w * (1 - K), K), (1 - K) * P
    return w


WGOOD, WNONE = weights(.15), weights(0)
assert np.allclose(WNONE, .05, atol=1e-4) and WGOOD[-1] > .3 and WGOOD[0] < .001


def teeth(p0, q, n):
    """Variance before and after each measurement (R = 1) of a random walk."""
    out, p = [(0, p0)], p0
    for k in range(1, n + 1):
        a = p + q
        p = a / (a + 1)
        out += [(k, a), (k, p)]
    return np.array(out)


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def river(self, y=-1.2):
        return Rectangle(width=13, height=1.3, stroke_width=0, fill_color="#1c4e80", fill_opacity=.55).move_to([0, y, 0])

    def gusts(self, x, y, k=1.0, n=3):
        return VGroup(*[arrow2([x, y - .4 * i, 0], [x + .9 * k, y - .4 * i, 0], BAD, sw=6) for i in range(n)])

    def specks(self, pts, color=CLOUD, r=.03, op=.75):
        """Many small dots in one object (fast)."""
        m = VMobject(color=color, stroke_width=0, fill_color=color, fill_opacity=op)
        for c in pts:
            m.start_new_path(c + r * RIGHT)
            for d in (UP, LEFT, DOWN, RIGHT):
                m.add_line_to(c + r * d)
        m.audit_ok = True
        return m

    def graph(self, xr, yr, yt=(), xname="time", o=(-5.6, -2.4), w=8.0, h=4.4, yname=None):
        g, P = self.chart(o, w, h, xr, yr)
        for v in yt:
            g.add(txt(str(v), 30, GREY_B).move_to(P(xr[0], v) + .4 * LEFT))
        g.add(txt(xname, 30, GREY_B).move_to([o[0] + w - .5, o[1] - .35, 0]))
        if yname:
            g.add(txt(yname, 32, GREY_B).move_to([o[0], o[1] + h + .35, 0], aligned_edge=LEFT))
        return g, P

    def zone(self, P, x0, x1, lo, hi, color=OK_, op=.28):
        return Polygon(P(x0, lo), P(x1, lo), P(x1, hi), P(x0, hi), stroke_width=0, fill_color=color, fill_opacity=op)

    def area(self, P, xs, lo, hi, color, op=.3):
        m = Polygon(*[P(x, y) for x, y in zip(xs, hi)], *[P(x, y) for x, y in zip(xs[::-1], np.asarray(lo)[::-1])], stroke_width=0, fill_color=color, fill_opacity=op)
        m.audit_ok = True
        return m

    def shuttle(self, at, k=1.0, deg=0.0):
        """A small winged spacecraft from the side."""
        b = VMobject(color=WHITE, fill_color=GREY_B, fill_opacity=1, stroke_width=4).set_points_as_corners([[-1.4, -.3, 0], [.9, -.3, 0], [1.5, -.12, 0], [1.2, .12, 0], [.8, .32, 0], [-1.0, .34, 0], [-1.5, 1.0, 0], [-1.75, 1.0, 0], [-1.4, -.3, 0]])
        w = VMobject(color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4).set_points_as_corners([[-1.35, -.2, 0], [.35, -.2, 0], [-.9, -.62, 0], [-1.45, -.62, 0], [-1.35, -.2, 0]])
        return VGroup(b, w).scale(k, about_point=ORIGIN).rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))

    def nees(self, size=84):
        return tex(r"\varepsilon = \mathbf e^{\mathsf T}\,\mathbf P^{-1}\,\mathbf e", size=size)

    def nis(self, size=84):
        return tex(r"\varepsilon_\nu = \boldsymbol\nu^{\mathsf T}\,\mathbf S^{-1}\,\boldsymbol\nu", size=size)

    def average(self, r, color):
        g, P = self.graph((0, 50), (0, 7), (2, 4, 6), yname="average over 100 flights")
        return g, P, self.zone(P, 0, 50, LO, HI), self.curve(P, range(51), MEAN[r], color, 7)

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([], rt=.2)
        t.at("Space Shuttle", FadeIn(s := self.shuttle((-1.2, .2), 1.7)))
        t.at("very good sensors", FadeIn(T("very good sensors", 0, -1.9, 46, GREEN)))
        t.at("a strange way", FadeIn(T("a strange filter", 0, -2.6, 46, RED)))

    def funnel(self):
        g, P = self.graph((0, 10), (0, 10), xname="time")
        x = np.linspace(0, 10, 120)
        return g, P, x, .35 + 8.6 * np.exp(-1.6 * x), 5.4 + 3.6 * np.exp(-.8 * x) + .25 * np.sin(2.2 * x)

    def p_open_2(self, t):
        g, P, x, s, e = self.funnel()
        self.show([FadeIn(g)], rt=.4)
        t.at("the first few measurements", FadeIn(VGroup(*[Dot(P(q, 0), radius=.12, color=MEAS) for q in (.4, .9, 1.4, 1.9)])))
        t.at("Its sigma got small", Create(self.curve(P, x, s, EST, 7)), FadeIn(T("its sigma", 4.6, -1.7, 40, EST)), rt=1.4)
        t.at("the real error was still large", Create(self.curve(P, x, e, RED, 7)), FadeIn(T("the real error", 4.6, .3, 40, RED)), rt=1.4)

    def p_open_3(self, t):
        self.show([FadeIn(self.shuttle((-3.6, .2), 1.2))], rt=.4)
        t.at("you're wrong", FadeIn(VGroup(*[arrow2([3.6, 1.5 - .9 * k, 0], [.6, 1.0 - .55 * k, 0], MEAS, sw=8) for k in range(3)])), FadeIn(T("You're wrong!", 4.6, 2.2, 44, MEAS)))
        t.at("ignore them", FadeIn(Line([.1, -1.1, 0], [.1, 1.7, 0], color=RED, stroke_width=14)))
        t.at("it didn't listen any more", FadeIn(T("so sure that it doesn't listen", 0, -2.2, 46, RED)))

    def p_open_4(self, t):
        self.show([], rt=.2)
        t.at("how do you notice it", FadeIn(T("How do you notice it?", 0, 1.9, 50)))
        t.at("a number and a sigma", FadeIn(self.card([T("place = 21.3 m", 0, 0, 46), T("sigma = 0.4 m", 0, 0, 46)], np.array([0, -.1, 0]), w=5.8)))
        t.at("both look fine", FadeIn(T("looks fine ...", 0, -2.0, 46, EST)))

    def p_open_5(self, t):
        self.show([FadeIn(self.river()), FadeIn(self.boat((-2.6, -1.2), 1.2))], rt=.4)
        t.at("a clean Q from the wind", FadeIn(self.gusts(-5.6, -.8, 1.3)), FadeIn(tex(r"\mathbf Q", size=96).move_to([-3.6, 1.4, 0])))
        t.at("somebody has chosen", FadeIn(T("chosen by hand", .6, 1.4, 44, MEAS)))
        t.at("ten times too small", FadeIn(T("right? or 10 times too small?", 2.6, .5, 38, RED)))
        t.at("The filter runs", FadeIn(T("it runs in both cases", 2.6, -2.5, 40)))

    def p_open_6(self, t):
        self.show([], rt=.2)
        t.at("Is this filter honest", FadeIn(T("Is this filter honest?", 0, 1.7, 60, EST)))
        t.at("I'm wrong by about", FadeIn(T("it says: about 2 m wrong", 0, .1, 46)))
        t.at("is it then really", FadeIn(T("and really: about 2 m wrong?", 0, -1.0, 46, GREEN)))

    def p_open_7(self, t):
        self.goals(t, ["Test if a filter is honest", "Say what is wrong, if it isn't", "Go back over the data, for the past"],
                   ["Test if a filter", "Say what's wrong", "go back over"], "After this lecture, you can", 42, .7)

    # ============================================================ 1 - honest
    def sun(self, at, r=.4):
        g = VGroup(Circle(r, color=YELLOW, fill_color=YELLOW, fill_opacity=1), *[Line(1.3 * r * np.array([np.cos(a), np.sin(a), 0]), 1.75 * r * np.array([np.cos(a), np.sin(a), 0]), color=YELLOW, stroke_width=5) for a in np.arange(8) * PI / 4])
        return g.move_to([*at, 0])

    def rain(self, at, k=1.0):
        g = VGroup(*[Circle(r, color=GREY_B, fill_color=GREY_B, fill_opacity=1, stroke_width=0).move_to([x, y, 0]) for x, y, r in ((-.32, 0, .24), (0, .13, .32), (.34, 0, .24))],
                   *[Line([x, -.32, 0], [x - .1, -.6, 0], color=CLOUD, stroke_width=5) for x in (-.3, 0, .3)])
        g.audit_ok = True
        return g.scale(k).move_to([*at, 0])

    def p_honest_1(self, t):
        self.show([], rt=.2)
        t.at("tomorrow it rains", FadeIn(self.rain((-3.2, .7), 2.2)), FadeIn(T("tomorrow: rain, 70 %", -3.2, -1.3, 42)))
        t.at("the sun is shining", FadeIn(self.sun((3.4, .7), .75)), FadeIn(T("the next day", 3.4, -1.3, 42)))
        t.at("Did he lie", FadeIn(T("Did he lie?", 0, -2.4, 50, EST)))

    def p_honest_2(self, t):
        self.show([], rt=.2)
        t.at("thirty percent", FadeIn(T("70 % rain, 30 % dry", 0, 2.2, 46)))
        d = [self.rain((-5.4 + 1.2 * k, .5), 1.0) if k not in (2, 5, 8) else self.sun((-5.4 + 1.2 * k, .5), .28) for k in range(10)]
        t.at("Take all the days", LaggedStart(*[FadeIn(m) for m in d], lag_ratio=.2), rt=2.0)
        t.at("seven out of ten", FadeIn(T("7 of 10", 0, -.9, 56, CLOUD)))
        t.at("he's honest", FadeIn(T("honest", 0, -2.1, 56, GREEN)))

    def p_honest_3(self, t):
        self.show([FadeIn(Line([-6, .2, 0], [6, .2, 0], color=GREY_B, stroke_width=4))], rt=.4)
        x = np.linspace(-5.6, 5.6, 60)
        v = np.random.default_rng(3).normal(size=60)
        v = np.clip((v - v.mean()) / v.std(), -2.4, 2.4)
        t.at("P says how sure", FadeIn(Rectangle(width=12, height=2.0, stroke_width=0, fill_color=EST, fill_opacity=.25).move_to([0, .2, 0])), FadeIn(tex(r"\pm\sqrt{P}", size=60, color=EST).move_to([5.7, 1.65, 0])))
        t.at("over many errors", FadeIn(VGroup(*[Dot([a, .2 + .95 * b, 0], radius=.08, color=CLOUD) for a, b in zip(x, v)])))
        t.at("the error is zero", FadeIn(T("1 · on average: zero", -3.2, -2.5, 42)))
        t.at("as wide as P says", FadeIn(T("2 · as wide as P says", 3.2, -2.5, 42, EST)))

    def p_honest_4(self, t):
        self.show([], rt=.2)
        t.at("is called consistent", FadeIn(T("consistent", 0, 1.9, 72, EST)))
        t.at("how wrong it can be", FadeIn(T("it knows how wrong it can be", 0, .7, 46)))
        t.at("A bad sensor", FadeIn(T("large errors: allowed", 0, -.9, 46, GREEN)))
        t.at("tells you so", FadeIn(T("large errors and a small sigma: not allowed", 0, -2.0, 42, RED)))

    def p_honest_5(self, t):
        self.show([], rt=.2)
        for x, cue, c, a, b in ((-3.3, "wrong by five metres", GREEN, "error 5 m", "says 5 m"), (3.3, "wrong by three metres", RED, "error 3 m", "says 10 cm")):
            t.at(cue, FadeIn(self.card([T(a, 0, 0, 50), T(b, 0, 0, 50, c)], np.array([x, .3, 0]), w=4.8, color=c)))

    def p_honest_6(self, t):
        a, b = np.array([-3.4, .3, 0]), np.array([3.4, .3, 0])
        self.show([FadeIn(sat(a, 1.6)), FadeIn(sat(b, 1.6)), FadeIn(Line([0, -2.9, 0], [0, 2.7, 0], color=GREY_B, stroke_width=4))], rt=.4)
        t.at("You can plan with", FadeIn(Circle(1.35, color=GREEN, stroke_width=6).move_to(a)))
        t.at("a larger distance", FadeIn(sat(a + [-1.9, 1.3, 0], 1.2)), FadeIn(T("far enough", -3.4, -2.2, 42, GREEN)))
        t.at("With the second one", FadeIn(Circle(.52, color=RED, stroke_width=6).move_to(b)))
        t.at("much too close", FadeIn(sat(b + [.55, .5, 0], 1.2)), FadeIn(T("too close", 3.4, -2.2, 42, RED)))

    def p_honest_7(self, t):
        self.show([], rt=.2)
        t.at("the real errors", FadeIn(T("real errors = what the filter says", 0, .9, 52, EST)))
        t.at("You have to count", FadeIn(T("one number is not enough: count", 0, -.7, 46)))

    # ============================================================ 2 - the ruler
    def p_ruler_1(self, t):
        self.show([], rt=.2)
        t.at("a measure for one error", FadeIn(arrow2([-3, .8, 0], [3, .8, 0], RED, sw=10)))
        t.at("the error is three metres", FadeIn(T("3 m", 0, 1.5, 56, RED)))
        t.at("Is that a lot", FadeIn(T("Is that a lot?", 0, -.8, 54, EST)))

    def ones(self, x, s, color):
        """An error of three metres next to a bell of sigma s."""
        k = .22
        o = (x, -1.3)
        return VGroup(Line([x - 3, -1.3, 0], [x + 3, -1.3, 0], color=GREY_B, stroke_width=4), self.bell(o, k * s, 2.6 if s == 1 else 1.8, color, 1.0, min(3.4, 2.9 / k / s)), Dot([x + 3 * k, -1.3, 0], radius=.13, color=RED))

    def p_ruler_2(self, t):
        a, b = self.ones(-3.4, 6, GREEN), self.ones(3.4, 1, BAD)
        self.show([], rt=.2)
        t.at("sigma is six metres", FadeIn(a), FadeIn(T("sigma 6 m", -3.4, 2.1, 44)))
        t.at("three is nothing special", FadeIn(T("3 m: normal", -3.4, -2.2, 44, GREEN)))
        t.at("If it said, one metre", FadeIn(b), FadeIn(T("sigma 1 m", 3.4, 2.1, 44)))
        t.at("three is a lot", FadeIn(T("3 m: a lot", 3.4, -2.2, 44, RED)))
        t.at("We count in sigmas", FadeIn(T("count in sigmas", 0, .9, 38, EST)))

    def p_ruler_3(self, t):
        self.show([], rt=.2)
        t.at("divide the error by sigma", FadeIn(tex(r"\frac{e}{\sigma}", size=110).move_to([-2.6, 1.5, 0])))
        t.at("we square it", FadeIn(arrow2([-1.5, 1.5, 0], [.2, 1.5, 0], WHITE)), FadeIn(tex(r"\frac{e^2}{\sigma^2}", size=110, color=EST).move_to([1.6, 1.5, 0])))
        t.at("with a sigma of six", FadeIn(tex(r"\frac{3^2}{6^2} = \frac14", size=84, color=GREEN).move_to([-3.2, -1.3, 0])))
        t.at("with a sigma of one", FadeIn(tex(r"\frac{3^2}{1^2} = 9", size=84, color=RED).move_to([3.2, -1.3, 0])))

    PX = cov2(1.5, 1.0, .85)
    _w, _V = np.linalg.eigh(PX)
    EL, ES = _V[:, 1] * 1.75, _V[:, 0] * 1.75

    def leaning(self, o=(0, -.2), k=1.0, big=True):
        return VGroup(self.cross_axes(o, (3.4, 2.3), ("place", "speed"), back=.95, size=34), self.ell(o, k, self.PX, EST, 1.5, fill=.12))

    def p_ruler_4(self, t):
        self.show([], rt=.2)
        t.at("a place and a speed", FadeIn(self.leaning()[0]))
        t.at("P is an ellipse", FadeIn(self.leaning()[1]), FadeIn(tex(r"\mathbf P", size=80, color=EST).move_to([-3.2, -1.7, 0])))
        t.at("count in sigmas now", FadeIn(T("which sigma?", 4.6, -1.7, 44, RED)))

    def p_ruler_5(self, t):
        o = np.array([0, -.2, 0])
        self.show([FadeIn(self.leaning())], rt=.4)
        a, b = (o + np.array([*(v * np.sign(v[1])), 0]) for v in (self.EL, self.ES))
        t.at("these two errors", FadeIn(arrow2(o, a, GREEN, sw=9)), FadeIn(arrow2(o, b, RED, sw=9)))
        t.at("The first one is normal", FadeIn(T("normal", 3.9, 1.5, 46, GREEN)))
        t.at("The second one is strange", FadeIn(T("strange", -3.6, 1.6, 46, RED)))

    def p_ruler_6(self, t):
        o1, o2 = np.array([-3.6, -.1, 0]), np.array([3.6, -.1, 0])
        W = self._V @ np.diag(self._w ** -.5) @ self._V.T
        k = .8
        X = draws(self.PX, 160, 6)
        X = X[np.einsum("ij,jk,ik->i", X, np.linalg.inv(self.PX), X) < 7]

        def pic2(o, M, kk):
            g = VGroup(self.specks([o + kk * np.array([*(M @ q), 0]) for q in X], CLOUD, .04), self.ell(o, kk, M @ self.PX @ M.T, EST, 1.0, sw=7))
            for v, c in ((self.EL, GREEN), (self.ES, RED)):
                v = M @ (v * np.sign(v[1]))
                g.add(arrow2(o, o + kk * np.array([*v, 0]), c, sw=8))
            return g
        self.show([FadeIn(pic2(o1, np.eye(2), .95))], rt=.6)
        t.at("becomes a circle", FadeIn(arrow2([-1.0, -.1, 0], [.9, -.1, 0], WHITE)), FadeIn(pic2(o2, W, .72)))
        t.at("This is called whitening", FadeIn(T("whitening", 0, 2.5, 46, EST)))
        t.at("a square root of P", FadeIn(tex(r"\mathbf P^{-1/2}", size=60).move_to([0, .55, 0])))
        t.at("all directions are equal", FadeIn(T("all directions are equal", 3.4, -2.75, 36)))

    def p_ruler_7(self, t):
        o = np.array([-3.8, -.1, 0])
        q = o + np.array([1.7, 1.25, 0])
        self.show([FadeIn(VGroup(arrow2(o - [2.3, 0, 0], o + [2.6, 0, 0], GREY_B, sw=4), arrow2(o - [0, 2.3, 0], o + [0, 2.6, 0], GREY_B, sw=4))), FadeIn(Circle(1.0, color=EST, stroke_width=7).move_to(o)), FadeIn(Dot(q, radius=.13, color=RED))], rt=.4)
        t.at("from the middle to the point", FadeIn(Line(o, q, color=RED, stroke_width=8)))
        t.at("you square it", FadeIn(T("(length)²", -1.2, 2.2, 44, RED)))
        t.at("the error, times P inverse", FadeIn(tex(r"\mathbf e^{\mathsf T}\,\mathbf P^{-1}\,\mathbf e", size=100).move_to([3.0, .3, 0])))

    def p_ruler_8(self, t):
        self.show([FadeIn(self.nees(100).move_to([0, 1.6, 0]))], rt=.4)
        t.at("the normalized estimation", FadeIn(T("normalized estimation error squared", 0, .2, 44)))
        t.at("N E E S", FadeIn(T("NEES", 0, -.9, 64, EST)))
        t.at("how large is this error", FadeIn(T("how large is it, if I believe the filter?", 0, -2.2, 42, GREY_A)))

    def p_ruler_9(self, t):
        self.show([], rt=.2)
        t.at("if the filter is honest", FadeIn(T("honest filter:", 0, 1.9, 48, GREEN)))
        t.at("divided by its own sigma", FadeIn(tex(r"\frac{e^2}{\sigma^2}", size=120).move_to([0, .2, 0])))
        t.at("squared, on average", FadeIn(T("on average: ?", 0, -1.8, 52, EST)))

    def p_ruler_10(self, t):
        self.show([], rt=.2)
        t.at("One.", FadeIn(T("1 state: on average 1", 0, 2.0, 50, EST)))
        t.at("a place and a speed", FadeIn(self.card([T("place", 0, 0, 42), T("1", 0, 0, 64, EST)], np.array([-3.2, -.1, 0]), w=3.0)), FadeIn(self.card([T("speed", 0, 0, 42), T("1", 0, 0, 64, EST)], np.array([1.0, -.1, 0]), w=3.0)), FadeIn(tex("+", size=90).move_to([-1.1, -.1, 0])))
        t.at("you get two", FadeIn(T("= 2", 4.4, -.1, 72, GREEN)))

    def p_ruler_11(self, t):
        self.show([], rt=.2)
        t.at("The error, times P inverse", FadeIn(self.nees(110).move_to([0, 1.5, 0])))
        t.at("the number of states", FadeIn(tex(r"\bar\varepsilon = n", size=100, color=GREEN).move_to([-3.4, -.6, 0])), FadeIn(T("n = number of states", 2.8, -.6, 44, GREEN)))
        t.at("No metres any more", FadeIn(T("no metres, no seconds", 0, -2.2, 44)))

    # ============================================================ 3 - a hundred flights
    def flight1(self):
        g, P = self.graph((0, 50), (0, 8), (2, 4, 6, 8), yname="NEES of one flight")
        return g, P, self.curve(P, range(51), ONE, CLOUD, 5)

    def p_hundred_1(self, t):
        g, P, c = self.flight1()
        self.show([FadeIn(g)], rt=.4)
        t.at("we expect two", FadeIn(DashedLine(P(0, 2), P(50, 2), color=GREEN, stroke_width=5)), FadeIn(T("expected: 2", 4.6, -1.3, 40, GREEN)))
        t.at("And we get two", Create(c, rate_func=linear), rt=2.5)
        t.at("there's even a seven", FadeIn(Circle(.25, color=RED, stroke_width=6).move_to(P(49, ONE[49]))), FadeIn(T("7", 3.4, P(49, ONE[49])[1], 56, RED)))

    def p_hundred_2(self, t):
        g, P, c = self.flight1()
        self.show([FadeIn(g), FadeIn(c), FadeIn(Circle(.25, color=RED, stroke_width=6).move_to(P(49, ONE[49])))], rt=.4)
        t.at("Is a seven bad", FadeIn(T("Is a 7 bad?", 4.6, .6, 46, RED)))
        t.at("stop the mission", FadeIn(T("stop?", 4.6, -.3, 46)))

    def hist(self):
        g, P = self.graph((0, 12), (0, .5), xname="NEES", w=10.6, o=(-5.6, -2.0), h=4.0)
        for v in (2, 4, 6, 8, 10):
            g.add(txt(str(v), 30, GREY_B).move_to(P(v, 0) + .33 * DOWN))
        h, e = np.histogram(ALL, np.arange(0, 12.5, .5), density=True)
        h = h * (ALL < 12).mean()
        b = VGroup(*[Polygon(P(a, 0), P(c, 0), P(c, y), P(a, y), color="#0c0f14", stroke_width=2, fill_color=RED if a >= 6 else CLOUD, fill_opacity=.9) for a, c, y in zip(e[:-1], e[1:], h)])
        b.audit_ok = True
        return g, P, b

    def p_hundred_3(self, t):
        g, P, b = self.hist()
        for m in b:
            m.set_fill(CLOUD)
        self.show([FadeIn(g)], rt=.4)
        t.at("five thousand errors", FadeIn(b), FadeIn(T("5,100 errors, honest filter", 1.8, 2.4, 40)))
        t.at("chi square", FadeIn(self.curve(P, x := np.linspace(0, 12, 100), chi2.pdf(x, 2), EST, 7)), FadeIn(tex(r"\chi^2", size=100, color=EST).move_to([1.4, .9, 0])))
        t.at("the number of states", FadeIn(T("2 states: 2 degrees of freedom", 2.0, -.2, 36, EST)))

    def p_hundred_4(self, t):
        g, P, b = self.hist()
        self.show([FadeIn(g), FadeIn(b)], rt=.4)
        t.at("five percent", FadeIn(DashedLine(P(6, 0), P(6, .3), color=RED, stroke_width=5)), FadeIn(T("5 % above 6", 2.5, .9, 46, RED)))
        t.at("two or three of them", FadeIn(T("2 or 3 in 50 steps", 2.5, 1.7, 42)))
        t.at("tells you almost nothing", FadeIn(T("one flight says almost nothing", 0, 2.45, 36, EST)))

    def p_hundred_5(self, t):
        g, P = self.graph((0, 50), (0, 8), (2, 4, 6, 8), yname="NEES")
        self.show([FadeIn(g)], rt=.4)
        cs = VGroup(*[self.curve(P, range(51), np.minimum(RUNS[1][:, k], 8), CLOUD, 4).set_stroke(width=1.5, opacity=.3) for k in range(0, 100, 2)])
        cs.audit_ok = True
        t.at("a hundred times", FadeIn(cs), FadeIn(T("100 flights", 4.6, 1.6, 44, CLOUD)), rt=1.5)
        t.at("Monte Carlo", FadeIn(T("Monte Carlo", 4.6, .7, 44, EST)))
        t.at("at each moment", FadeIn(Line(P(25, 0), P(25, 8), color=EST, stroke_width=7)), FadeIn(T("average", 4.6, -.6, 40)), FadeIn(T("at each moment", 4.6, -1.1, 36)))

    def p_hundred_6(self, t):
        g, P, z, c = self.average(1, EST)
        self.show([FadeIn(g), FadeIn(DashedLine(P(0, 2), P(50, 2), color=GREEN, stroke_width=5))], rt=.4)
        t.at("what the average does", Create(c), rt=1.6)
        t.at("close to two", FadeIn(T("close to 2", 4.6, -1.1, 42, GREEN)))
        t.at("wobbles a bit", FadeIn(T("it wobbles", 4.6, .2, 42, EST)))

    def p_hundred_7(self, t):
        g, P, z, c = self.average(1, EST)
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("How much may it wobble", FadeIn(T("How much", 4.6, .8, 44)), FadeIn(T("is allowed?", 4.6, .2, 44)))

    def p_hundred_8(self, t):
        g, P, z, c = self.average(1, EST)
        self.show([FadeIn(g)], rt=.4)
        t.at("We need a band", FadeIn(z))
        t.at("ninety five percent", FadeIn(T("95 % of the averages", 3.4, 1.7, 40, OK_)))
        t.at("one point six three", FadeIn(txt("1.63", 40, OK_).move_to(P(50, LO) + [.8, -.1, 0])))
        t.at("two point four one", FadeIn(txt("2.41", 40, OK_).move_to(P(50, HI) + [.8, .1, 0])))

    def p_hundred_9(self, t):
        self.show([], rt=.2)
        t.at("with one function", FadeIn(T("the band: one function in the lesson", 0, 2.0, 44)))
        s = VGroup(*[Square(.3, color=CLOUD, fill_color=CLOUD, fill_opacity=.7, stroke_width=2).move_to([-3.6 + .42 * (k % 18), .8 - .42 * (k // 18), 0]) for k in range(72)])
        s.audit_ok = True
        t.at("how many squares", FadeIn(s), FadeIn(T("how many squares in the sum?", 0, -1.3, 46, EST)))
        t.at("divide by the number", FadeIn(T("then divide by the number of flights", 0, -2.3, 42)))

    def p_hundred_10(self, t):
        g, P, z, c = self.average(1, EST)
        self.show([FadeIn(g), FadeIn(z)], rt=.4)
        t.at("It's inside nearly", Create(c), rt=1.4)
        out = [k for k in range(51) if not LO < MEAN[1][k] < HI]
        t.at("outside twice", FadeIn(VGroup(*[Circle(.2, color=RED, stroke_width=5).move_to(P(k, MEAN[1][k])) for k in out])), FadeIn(T("51 steps", 4.6, 1.2, 42)), FadeIn(T("2 outside", 4.6, .5, 42, RED)))
        t.at("That's fine", FadeIn(T("honest", 4.6, -.7, 50, GREEN)))

    def p_hundred_11(self, t):
        self.show([], rt=.2)
        g, P = self.graph((0, 4), (0, 4), (1, 2, 3, 4), xname="", w=8.4, yname="allowed average, 2 states")
        self.show([FadeIn(g), FadeIn(DashedLine(P(0, 2), P(4, 2), color=GREY_B, stroke_width=4))], rt=.4)
        for k, (n, cue) in enumerate(((100, "the band gets tighter"), (10, "with ten flights"), (1000, "With a thousand"))):
            x = {10: .8, 100: 2.0, 1000: 3.2}[n]
            lo, hi = chi2.ppf([.025, .975], 2 * n) / n
            t.at(cue, FadeIn(self.zone(P, x - .3, x + .3, lo, hi, OK_, .7)), FadeIn(txt(f"{n:,}" + (" flights" if n == 1000 else ""), 36).move_to(P(x, 0) + .4 * DOWN)))
        t.at("a bit wrong", FadeIn(T("more flights:", 4.8, .6, 36, EST)), FadeIn(T("a finer test", 4.8, .1, 36, EST)))

    def p_hundred_12(self, t):
        self.show([], rt=.2)
        t.at("One flight is weather", FadeIn(T("1 flight = weather", 0, 1.6, 54)))
        t.at("A hundred flights", FadeIn(T("100 flights = climate", 0, .4, 54, EST)))
        t.at("draw the band", FadeIn(T("average, draw the band, look", 0, -1.4, 46, GREEN)))

    # ============================================================ 4 - too sure, too scared
    def p_sure_1(self, t):
        self.show([FadeIn(self.river()), FadeIn(self.boat((-.8, -1.2), 1.2)), FadeIn(self.gusts(-4.6, -.8, 1.8))], rt=.4)
        t.at("the same wind", FadeIn(T("the real wind: 4", -3.4, 1.4, 44, BAD)))
        t.at("four times weaker", FadeIn(T("the filter thinks: 1", 3.2, 1.4, 44, EST)))
        t.at("All the rest is right", FadeIn(T("the rest is right", 0, -2.5, 40, GREY_A)))

    def p_sure_2(self, t):
        g, P, z, c = self.average(.25, RED)
        self.show([FadeIn(g), FadeIn(z)], rt=.4)
        t.at("go up, or down", FadeIn(arrow2([4.0, 0, 0], [4.0, 1.4, 0], WHITE)), FadeIn(arrow2([5.0, 0, 0], [5.0, -1.4, 0], WHITE)), FadeIn(T("?", 5.9, 0, 72, EST)))

    def p_sure_3(self, t):
        g, P, z, c = self.average(.25, RED)
        self.show([FadeIn(g), FadeIn(z)], rt=.4)
        t.at("It goes up", Create(c), rt=1.6)
        t.at("Far above the band", FadeIn(T("about 4.5", 4.6, .9, 46, RED)))
        t.at("P is too small", FadeIn(tex(r"\mathbf P", size=64, color=EST).move_to([3.7, -.2, 0])), FadeIn(T("too small", 5.2, -.2, 38, EST)))
        t.at("you get too much", FadeIn(tex(r"\mathbf e^{\mathsf T}\mathbf P^{-1}\mathbf e", size=52).move_to([4.6, -1.0, 0])), FadeIn(T("too large", 4.6, -1.7, 38, RED)))

    def p_sure_4(self, t):
        self.show([], rt=.2)
        t.at("overconfident", FadeIn(T("overconfident", 0, 1.8, 66, RED)))
        t.at("say optimistic", FadeIn(T("optimistic", 0, .6, 50)))
        t.at("filter smugness", FadeIn(T("“filter smugness”", 0, -.5, 50, EST)))
        t.at("doesn't know about something", FadeIn(T("something disturbs it that it doesn't know", 0, -2.0, 40, GREY_A)))

    def p_sure_5(self, t):
        g, P, z, c = self.average(4, SHY)
        self.show([FadeIn(g), FadeIn(z)], rt=.4)
        t.at("four times stronger", FadeIn(T("it thinks:", 4.6, 1.9, 40)), FadeIn(T("4 × the wind", 4.6, 1.3, 40)))
        t.at("The average falls", Create(c), rt=1.6)
        t.at("below the band", FadeIn(T("1.3", 4.6, .1, 52, SHY)))
        t.at("too scared", FadeIn(T("too scared", 4.6, -1.2, 46, SHY)))

    def p_sure_6(self, t):
        X, XF, *_ = voyage(1, .1, 60, 9)
        XS = voyage(40, .1, 60, 9)[1]
        g, P = self.graph((20, 60), (-1, 1), o=(-6.0, -2.4), w=12)
        lin = np.polyval(np.polyfit(range(20, 61), X[20:, 0], 3), range(20, 61))
        k = 1.05 * max(np.abs(XS[20:, 0] - lin).max(), np.abs(X[20:, 0] - lin).max())
        self.show([FadeIn(g), FadeIn(self.curve(P, range(20, 61), (X[20:, 0] - lin) / k, TRUTH, 7)), FadeIn(T("the truth", -4.6, 2.4, 38, TRUTH))], rt=.4)
        t.at("it runs after", Create(self.curve(P, range(20, 61), (XS[20:, 0] - lin) / k, SHY, 6)), FadeIn(T("a very scared filter", -.4, 2.4, 38, SHY)), rt=1.6)
        t.at("shakes more", FadeIn(T("shakes too much", 4.4, 2.4, 38, SHY)))

    def scale_(self, lab=True):
        g = VGroup(Rectangle(width=2.6, height=1.5, stroke_width=0, fill_color=RED, fill_opacity=.45).move_to([0, 1.7, 0]), Rectangle(width=2.6, height=1.1, stroke_width=0, fill_color=GREEN, fill_opacity=.45).move_to([0, .1, 0]), Rectangle(width=2.6, height=1.5, stroke_width=0, fill_color=SHY, fill_opacity=.45).move_to([0, -1.5, 0]))
        return g

    def p_sure_7(self, t):
        self.show([FadeIn(self.scale_())], rt=.4)
        t.at("which side", FadeIn(T("too sure?", 3.4, 1.7, 48, RED)), FadeIn(T("too scared?", 3.4, -1.5, 48, SHY)))

    def p_sure_8(self, t):
        self.show([FadeIn(self.scale_()), FadeIn(T("too sure", 3.4, 1.7, 48, RED)), FadeIn(T("too scared", 3.4, -1.5, 48, SHY))], rt=.4)
        t.at("The one above", FadeIn(SurroundingRectangle(VGroup(self.scale_()[0]), color=RED, stroke_width=8, buff=.05)), FadeIn(T("dangerous", -3.6, 1.7, 48, RED)))
        t.at("worse and worse", FadeIn(T("and it can get worse", -4.2, .9, 32)))

    def p_sure_9(self, t):
        b, ar = self.flow([["100 flights"], ["average"], ["band"]], 1.2, [CLOUD, EST, OK_], w=3.2, size=40)
        self.show([], rt=.2)
        t.at("You run the hundred flights", FadeIn(b), FadeIn(ar))
        t.at("Above the band", FadeIn(T("above: Q up", -3.2, -.8, 48, RED)))
        t.at("Below, it may trust", FadeIn(T("below: Q down", 3.2, -.8, 48, SHY)))
        t.at("then you try again", FadeIn(T("and again", 0, -2.2, 46)))

    def p_sure_10(self, t):
        self.show([FadeIn(self.scale_())], rt=.4)
        for cue, s, y, c in (("too sure", "too sure", 1.7, RED), ("too scared", "too scared", -1.5, SHY), ("Inside", "honest", .1, GREEN)):
            t.at(cue, FadeIn(T(s, 3.4, y, 54, c)))

    # ============================================================ 5 - in flight
    def p_flight_1(self, t):
        self.show([], rt=.2)
        e = tex(r"\mathbf e = ", r"\mathbf x", r"-\ \hat{\mathbf x}", size=110).move_to([0, 1.2, 0])
        t.at("you need the truth", FadeIn(e), e[1].animate.set_color(TRUTH))
        t.at("In a simulation", FadeIn(T("simulation: known", -3.4, -.8, 46, GREEN)))
        t.at("But in orbit", FadeIn(T("orbit: nobody knows", 3.2, -.8, 46, RED)), FadeIn(sat([3.2, -2.0, 0], 1.6)))

    def p_flight_2(self, t):
        self.show([FadeIn(sat([-3.4, .2, 0], 3.0))], rt=.4)
        t.at("still see in flight", FadeIn(T("What can you", 3.0, .8, 50)), FadeIn(T("still see?", 3.0, .1, 50, EST)))

    def p_flight_3(self, t):
        self.show([], rt=.2)
        t.at("The surprises", FadeIn(T("the surprise", 0, 2.4, 44, MEAS)))
        t.at("The measurement, minus", FadeIn(tex(r"\boldsymbol\nu = \mathbf z - \mathbf H\hat{\mathbf x}^-", size=84).move_to([0, 1.2, 0])))
        t.at("with the matrix S", FadeIn(tex(r"\mathbf S = \mathbf H\mathbf P^-\mathbf H^{\mathsf T} + \mathbf R", size=76, color=EST).move_to([0, -.2, 0])))
        t.at("times S inverse", FadeIn(self.nis(96).move_to([0, -1.9, 0]).set_color(GREEN)))

    def p_flight_4(self, t):
        self.show([FadeIn(self.nis(100).move_to([0, 1.6, 0]))], rt=.4)
        t.at("the normalized innovation", FadeIn(T("normalized innovation squared: NIS", 0, .2, 44)))
        t.at("the number of measurements", FadeIn(T("mean = number of measurements", 0, -1.0, 44, GREEN)))
        t.at("the mean should be one", FadeIn(T("our radar: 1", 0, -2.2, 52, EST)))

    def p_flight_5(self, t):
        self.show([], rt=.2)
        g, P = self.graph((0, 120), (0, 7), (2, 4, 6), yname="NIS of one flight", w=11.6)
        v = LONG[1][:121] ** 2
        self.show([FadeIn(g)], rt=.4)
        t.at("this one flight", Create(self.curve(P, range(121), np.minimum(v, 7), MEAS, 4)), rt=1.6)
        t.at("we average over time", FadeIn(self.span(P(0, 6.3), P(120, 6.3), EST)), FadeIn(T("average over time", 2.0, 2.4, 42, EST)))

    def p_flight_6(self, t):
        self.show([FadeIn(DashedLine([-5.5, -2.0 + 2.2, 0], [5.5, -2.0 + 2.2, 0], color=GREEN, stroke_width=5)), FadeIn(Line([-5.5, -2, 0], [5.5, -2, 0], color=GREY_B, stroke_width=4)), FadeIn(T("average NIS, 4,000 steps", 0, 2.4, 42))], rt=.4)
        for x, r, cue, c, s in ((-3.6, 1, "The honest one", GREEN, "honest"), (0, .25, "too sure, one point four", RED, "too sure"), (3.6, 4, "too scared, zero point eight", SHY, "too scared")):
            t.at(cue, FadeIn(self.bar(x, -2.0, 2.2 * NIS[r], c, s, None, w=1.5, size=40)), FadeIn(T(f"{NIS[r]:.1f}", x, -1.4, 48, "#10141b")))

    def p_flight_7(self, t):
        self.show([], rt=.2)
        t.at("Why are they smaller", FadeIn(T("too sure:", 0, 2.0, 48, RED)))
        t.at("just as wrong", FadeIn(T("NEES 4.6, should be 2", 0, .6, 48)), FadeIn(T("NIS 1.4, should be 1", 0, -.5, 48)), FadeIn(T("Why so small?", 0, -2.0, 48, EST)))

    def p_flight_8(self, t):
        self.show([], rt=.2)
        e = tex(r"\mathbf S = ", r"\mathbf H\mathbf P^-\mathbf H^{\mathsf T}", r"\ +\ ", r"\mathbf R", size=104).move_to([0, 1.3, 0])
        t.at("S has two parts", FadeIn(e))
        t.at("The uncertainty of the filter", e[1].animate.set_color(RED), FadeIn(T("filter: wrong", -1.0, -.1, 42, RED)))
        t.at("the noise of the radar", e[3].animate.set_color(GREEN), FadeIn(T("radar: right", 3.6, -.1, 42, GREEN)))
        t.at("a bit weaker", FadeIn(T("weaker, but it works in flight", 0, -1.8, 46, EST)))

    def p_flight_9(self, t):
        self.show([], rt=.2)
        for y, r, c, cue, s in ((1.3, 1, GREEN, "sound like rain", "rain"), (-1.0, .1, RED, "like a melody", "melody")):
            v = LONG[r][:70]
            m = self.curve(lambda a, b, y=y: np.array([-5.8 + a * .13, y + .36 * b, 0]), range(70), np.clip(v, -2.6, 2.6), c, 5)
            t.at(cue, FadeIn(Line([-5.8, y, 0], [3.4, y, 0], color=GREY_B, stroke_width=3)), Create(m), FadeIn(T(s, 4.9, y, 46, c)), rt=1.2)
        t.at("with the one before", FadeIn(T("compare each one with its neighbour", 0, -2.65, 38, EST)))

    def p_flight_10(self, t):
        self.show([], rt=.2)
        a = tex(r"\nu_k \cdot \nu_{k+1}", size=100).move_to([0, 1.8, 0])
        t.at("You multiply the neighbours", FadeIn(a))
        t.at("almost zero", FadeIn(T("honest: 0.0", -3.3, .2, 54, GREEN)))
        t.at("about one half", FadeIn(T("wind 10 × too weak: 0.5", 2.7, .2, 44, RED)))
        t.at("running behind", FadeIn(self.boat((3.6, -1.7), 1.0, 0, TRUTH)), FadeIn(self.boat((-.8, -1.7), 1.0, 0, EST)), FadeIn(T("truth", 3.6, -2.5, 36, TRUTH)), FadeIn(T("filter", -.8, -2.5, 36, EST)), FadeIn(arrow2([.2, -1.7, 0], [2.6, -1.7, 0], GREY_B)))

    def gate(self):
        g = VGroup(Line([-5.8, -.8, 0], [5.8, -.8, 0], color=GREY_B, stroke_width=4), self.bell((-1.6, -.8), 1.0, 2.6, CLOUD))
        return g, DashedLine([2.4, -1.2, 0], [2.4, 2.0, 0], color=RED, stroke_width=7)

    def p_flight_11(self, t):
        g, l = self.gate()
        self.show([FadeIn(g)], rt=.4)
        t.at("complete nonsense", FadeIn(d := Dot([4.6, -.8, 0], radius=.2, color=MEAS)))
        t.at("far too large", FadeIn(l), FadeIn(T("limit", 2.4, 2.35, 40, RED)))
        t.at("throws this measurement", FadeIn(strike(d)))
        t.at("This is called editing", FadeIn(T("editing", 0, -2.2, 56, EST)))

    def p_flight_12(self, t):
        self.show([], rt=.2)
        t.at("much too sure", FadeIn(T("too sure of itself", 0, 1.6, 52, RED)))
        t.at("it throws away", FadeIn(T("+  throws away what surprises it", 0, .4, 48, MEAS)))
        t.at("What happens", FadeIn(T("=  ?", 0, -1.2, 64, EST)))

    def p_flight_13(self, t):
        self.show([], rt=.2)
        t.at("the good measurements", FadeIn(gs := VGroup(*[Dot([-1.6 + 1.6 * k, 1.5, 0], radius=.2, color=GREEN) for k in range(3)])), FadeIn(VGroup(*[strike(m) for m in gs])), FadeIn(T("good ones, thrown away", 0, .7, 44)))
        t.at("with its eyes closed", FadeIn(T("it only predicts", 0, -.6, 48, RED)))
        t.at("make sure that the filter", FadeIn(T("first honest, then editing", 0, -2.0, 50, GREEN)))

    def p_flight_14(self, t):
        self.show([], rt=.2)
        t.at("you test the errors", FadeIn(T("simulation: errors and P", 0, 1.8, 50, TRUTH)))
        t.at("you test the surprises", FadeIn(T("flight: surprises and S", 0, .6, 50, MEAS)))
        t.at("the right size", FadeIn(T("the right size", -3.0, -1.4, 46)))
        t.at("have a memory", FadeIn(T("no memory", 3.0, -1.4, 46)))

    # ============================================================ 6 - lost
    def p_lost_1(self, t):
        self.show([FadeIn(self.river()), FadeIn(self.boat((-.4, -1.2), 1.2)), FadeIn(self.gusts(-3.6, -.8, 1.6))], rt=.4)
        t.at("almost no wind", FadeIn(T("the filter thinks: no wind", 0, 1.7, 48, EST)))
        t.at("A thousand times", FadeIn(T("1,000 times too small", 0, .7, 46, RED)))

    def lostg(self, n=151, yr=(0, 12)):
        g, P = self.graph((0, 150), yr, (4, 8, 12), xname="time (s)", yname="error (m)", w=8.6)
        g[-2].shift(1.3 * LEFT)
        g.add(txt("150", 30, GREY_B).move_to(P(150, 0) + [.1, -.35, 0]))
        return g, P

    def p_lost_2(self, t):
        x = np.arange(0, 21)
        g, P = self.graph((0, 20), (0, 7), (2, 4, 6), xname="time (s)", yname="error (m)")
        self.show([FadeIn(g)], rt=.4)
        t.at("The errors are small", Create(self.curve(P, x, LERR[:21], RED, 6)), FadeIn(T("the real error", 4.7, -.6, 38, RED)), rt=1.4)
        t.at("P gets smaller", FadeIn(self.area(P, x, 0 * x, LSIG[:21], EST, .3)), FadeIn(T("the promise", 4.7, -1.6, 38, EST)), rt=1.2)
        t.at("More data", FadeIn(T("more data,", 4.7, 1.5, 40)), FadeIn(T("more certainty", 4.7, .95, 40)))

    def p_lost_3(self, t):
        b, ar = self.flow([["P small"], ["gain small"], ["listens less"]], .9, [EST, EST, RED], w=3.2, size=40)
        self.show([], rt=.2)
        t.at("If P gets small", FadeIn(b[0]))
        t.at("the gain gets small", FadeIn(ar[0]), FadeIn(b[1]))
        t.at("listens a bit less", FadeIn(ar[1]), FadeIn(b[2]))
        t.at("its old estimate", FadeIn(tex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + \mathbf K\,\boldsymbol\nu,\qquad \mathbf K \to 0", size=76).move_to([0, -1.6, 0])))

    def p_lost_4(self, t):
        self.show([FadeIn(self.river()), FadeIn(self.boat((-3.4, -1.2), 1.1, 0, EST)), FadeIn(T("filter", -3.4, -2.3, 40, EST))], rt=.4)
        b = self.boat((-3.0, -1.2), 1.1, 0, TRUTH)
        t.at("pushes the boat away", FadeIn(b), b.animate.shift(6.6 * RIGHT), rt=2.4)
        t.at("The radar says so", FadeIn(T("truth", 3.6, -2.3, 40, TRUTH)), FadeIn(Dot([3.4, .1, 0], radius=.14, color=MEAS)), FadeIn(Dot([4.0, .25, 0], radius=.14, color=MEAS)), FadeIn(T("radar", 5.1, .2, 40, MEAS)))
        t.at("must be noise", FadeIn(T("“That must be noise.”", -2.6, 1.6, 50, EST)))

    def p_lost_5(self, t):
        g, P = self.lostg()
        x = np.arange(151)
        self.show([FadeIn(g)], rt=.4)
        t.at("The grey band", FadeIn(self.area(P, x, 0 * x, LSIG, GREY_A, .6)), FadeIn(T("its promise:", 4.8, -1.4, 38, GREY_A)))
        t.at("seventy centimetres", FadeIn(T("0.7 m", 4.8, -2.0, 46, GREY_A)))
        t.at("the red line", Create(self.curve(P, x, LERR, RED, 6)), FadeIn(T("the real error:", 4.8, 1.6, 38, RED)), rt=1.6)
        t.at("more than eleven", FadeIn(T("11 m", 4.8, 1.0, 46, RED)))

    def p_lost_6(self, t):
        g, P = self.lostg()
        x = np.arange(151)
        self.show([FadeIn(g), FadeIn(self.area(P, x, 0 * x, LSIG, GREY_A, .6)), FadeIn(self.curve(P, x, LERR, RED, 6))], rt=.4)
        t.at("Would it help to wait", FadeIn(T("just wait?", 4.8, .4, 48, EST)))

    def p_lost_7(self, t):
        self.show([], rt=.2)
        t.at("Each new measurement", FadeIn(T("one more measurement", 0, 2.0, 46, MEAS)))
        t.at("even more deaf", FadeIn(arrow2([0, 1.5, 0], [0, .8, 0], WHITE)), FadeIn(T("smaller P, less listening", 0, .3, 46, EST)))
        t.at("called divergence", FadeIn(T("divergence", 0, -1.7, 68, RED)))

    def p_lost_8(self, t):
        self.show([], rt=.2)
        t.at("what Q is good for", FadeIn(tex(r"\mathbf P^- = \mathbf F\mathbf P^+\mathbf F^{\mathsf T}", r"\ +\ \mathbf Q", size=96).move_to([0, 1.6, 0])))
        t.at("keeps the filter awake", FadeIn(T("a bit of doubt in each step", 0, .2, 48, EST)))
        t.at("fading memory", FadeIn(T("fading memory", 0, -1.6, 62, GREEN)))

    def p_lost_9(self, t):
        self.show([], rt=.2)

        def panel(x0, w, c):
            g = VGroup(Line([x0, -1.6, 0], [x0 + 5.5, -1.6, 0], color=GREY_B, stroke_width=4), *[Rectangle(width=.2, height=max(.02, 8.5 * v), stroke_width=0, fill_color=c, fill_opacity=.9).move_to([x0 + .2 + .27 * k, -1.6, 0], aligned_edge=DOWN) for k, v in enumerate(w)])
            g.audit_ok = True
            return g
        t.at("one number that hardly moves", FadeIn(T("how much old measurements count today", 0, 2.35, 40)))
        t.at("With a good Q", FadeIn(panel(-6.2, WGOOD, GREEN)), FadeIn(T("good Q", -3.4, -2.6, 44, GREEN)), FadeIn(T("old", -5.9, -2.0, 34, GREY_B)), FadeIn(T("new", -1.0, -2.0, 34, GREY_B)))
        t.at("With almost no Q", FadeIn(panel(.7, WNONE, RED)), FadeIn(T("almost no Q", 3.4, -2.6, 44, RED)), FadeIn(T("old", 1.0, -2.0, 34, GREY_B)), FadeIn(T("new", 5.9, -2.0, 34, GREY_B)))

    def p_lost_10(self, t):
        self.show([FadeIn(self.shuttle((-3.8, 1.2), 1.1))], rt=.4)
        t.at("The measurements weren't linear", FadeIn(self.curve(lambda a, b: np.array([3.6 + a, 1.0 + b, 0]), q := np.linspace(-1.8, 1.8, 40), .45 * q ** 2 - .4, MEAS, 7)))
        t.at("as if they were", FadeIn(Line([1.9, .0, 0], [5.5, 1.5, 0], color=EST, stroke_width=6)))
        t.at("a bit less seriously", FadeIn(T("take the first ones less seriously", 0, -.9, 44)))
        t.at("It's called underweighting", FadeIn(T("underweighting", 0, -2.0, 58, GREEN)))

    def p_lost_11(self, t):
        self.show([], rt=.2)
        t.at("A small P is a promise", FadeIn(T("a small P is a promise", 0, 1.5, 54, EST)))
        t.at("stops listening", FadeIn(T("if it's wrong: it stops listening", 0, .2, 48, RED)))
        t.at("never tells you", FadeIn(T("and it never tells you", 0, -1.3, 48)))

    # ============================================================ 7 - what you can never see
    def p_blind_1(self, t):
        self.show([], rt=.2)
        t.at("no Q in the world", FadeIn(T("no Q can help", 0, 1.0, 54, RED)))
        t.at("can't see what you want", FadeIn(T("the sensors can't see it", 0, -.6, 54, EST)))

    def pencil(self, at, k=1.0):
        """A six sided pencil that points at the camera."""
        h = [k * np.array([np.cos(a), np.sin(a), 0]) for a in np.arange(6) * PI / 3]
        g = VGroup(*[Polygon(ORIGIN, h[i], h[(i + 1) % 6], color="#8a6d1d", fill_color=["#f2c14e", "#e0a92f"][i % 2], fill_opacity=1, stroke_width=3) for i in range(6)])
        g.add(Circle(.62 * k, color="#e9cfa1", fill_color="#e9cfa1", fill_opacity=1), Circle(.16 * k, color=BLACK, fill_color="#222222", fill_opacity=1))
        g.audit_ok = True
        return g.shift(pic(at))

    def p_blind_2(self, t):
        p = self.pencil((-2.8, .1), 1.9)
        self.show([], rt=.2)
        t.at("point it straight", FadeIn(p))
        t.at("somebody rolls it", Rotate(p, TAU / 3, about_point=np.array([-2.8, .1, 0])), rt=2.6)
        t.at("The tip stays", FadeIn(T("the tip:", 3.2, 1.0, 46)), FadeIn(T("same place", 3.2, .3, 46, GREEN)))
        t.at("never notice", FadeIn(T("the roll: invisible", 3.2, -1.2, 46, RED)))

    def sunsat(self, x=-1.2):
        g = VGroup(self.sun((-5.2, .3), .55), arrow2([x - .9, .3, 0], [-4.0, .3, 0], YELLOW, sw=8), sat([x, .3, 0], 2.4))
        return g

    def p_blind_3(self, t):
        g = self.sunsat()
        self.show([FadeIn(g[0]), FadeIn(g[2])], rt=.4)
        t.at("the direction to the Sun", FadeIn(g[1]))
        a = Arc(.75, start_angle=-2.2, angle=4.4, color=RED, stroke_width=7).stretch(.45, 0).move_to([.5, .3, 0])
        t.at("You turn the satellite", FadeIn(a), FadeIn(Triangle(color=RED, fill_color=RED, fill_opacity=1).scale(.15).move_to(a.get_end())))
        t.at("doesn't change at all", FadeIn(T("measurement: the same", 3.5, 1.6, 36)))
        t.at("is invisible", FadeIn(T("1 of 3 angles is invisible", 0, -2.0, 50, RED)))

    def p_blind_4(self, t):
        self.show([], rt=.2)
        t.at("the information matrix", FadeIn(T("the information about three angles", 0, 2.4, 42)))
        y = -1.5
        bars = [self.bar(x, y, h, c, n, v, w=1.5, size=38) for x, h, c, n, v in ((-4.2, 2.4, GREEN, "across", None), (-1.0, 2.4, GREEN, "across", None), (3.4, 0, RED, "around the Sun line", "0"))]
        t.at("two of its three numbers", FadeIn(bars[0]), FadeIn(bars[1]))
        t.at("the third one is zero", FadeIn(bars[2]))
        t.at("a thousand times zero", FadeIn(tex(r"1000 \times 0 = 0", size=72, color=RED).move_to([0, -2.65, 0])))

    def p_blind_5(self, t):
        self.show([], rt=.2)
        t.at("Two directions get better", FadeIn(self.ell((-3.2, -.1), 1.0, np.diag([1.2, .12]), EST, 2.0, fill=.15)), FadeIn(T("better and better", 3.0, .8, 46, GREEN)))
        t.at("And the third one", FadeIn(T("and the third?", 3.0, -.6, 48, RED)))

    def p_blind_6(self, t):
        a = self.ell((-2.9, .2), 1.0, np.diag([.9, .9]), EST, 2.0, fill=.15)
        self.show([FadeIn(a)], rt=.4)
        t.at("stays as it was", Transform(a, self.ell((-2.9, .2), 1.0, np.diag([.9, .05]), EST, 2.0, fill=.15)), FadeIn(T("no Q: stays wide", 3.4, 1.6, 42)), rt=1.4)
        t.at("it even grows", FadeIn(T("with Q: grows", 3.4, .8, 42, RED)))
        t.at("becomes a cigar", Transform(a, self.ell((-2.9, .2), 1.0, np.diag([2.6, .05]), EST, 2.0, fill=.15)), rt=1.4)
        t.at("look at each direction", FadeIn(T("look at each direction of P", 0, -2.2, 48, EST)))

    def p_blind_7(self, t):
        self.show([], rt=.2)
        g = VGroup(*[Rectangle(width=.62, height=1.0, color=EST, stroke_width=4).move_to([-5.6 + .8 * k, .5, 0]) for k in range(15)])
        t.at("fifteen numbers", FadeIn(g), FadeIn(T("15 states", 0, 1.9, 48, EST)))
        t.at("you need a test", FadeIn(T("which one is invisible?", 0, -1.0, 48, RED)))

    def looks(self, k):
        s = (r"\mathbf H\,\mathbf x", r"\mathbf H\mathbf F\,\mathbf x", r"\mathbf H\mathbf F\mathbf F\,\mathbf x")[k]
        return self.card([T(("now", "1 step later", "2 steps later")[k], 0, 0, 38), tex(s, size=72, color=EST)], np.array([-4.3 + 4.3 * k, .5, 0]), w=3.6)

    def p_blind_8(self, t):
        self.show([], rt=.2)
        t.at("You look now", FadeIn(self.looks(0)))
        t.at("One step later", FadeIn(self.looks(1)))
        t.at("Then H, F, F", FadeIn(self.looks(2)))
        t.at("something new", FadeIn(T("each look can show something new", 0, -1.8, 46, GREEN)))

    def obs(self, size=76):
        return tex(r"\mathcal O = \begin{bmatrix}\mathbf H\\ \mathbf H\mathbf F\\ \mathbf H\mathbf F^2\\ \vdots\end{bmatrix}", size=size)

    def p_blind_9(self, t):
        self.show([], rt=.2)
        t.at("below each other", FadeIn(self.obs(84).move_to([-3.2, -.1, 0])))
        t.at("the observability matrix", FadeIn(T("observability matrix", 3.0, 1.6, 44, EST)))
        t.at("really different", FadeIn(T("how many different rows?", 3.0, .2, 40)))
        t.at("That's its rank", FadeIn(T("its rank", 3.0, -1.2, 54, GREEN)))

    def p_blind_10(self, t):
        self.show([], rt=.2)
        t.at("equal to the number", FadeIn(T("rank = number of states", 0, 1.9, 50, GREEN)))
        t.at("is called observable", FadeIn(T("observable: you find them all", 0, .9, 46)))
        t.at("If the rank is smaller", FadeIn(T("rank smaller", 0, -.7, 50, RED)))
        t.at("never shows up", FadeIn(T("one direction never shows up", 0, -1.7, 46)))

    def p_blind_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("what do you do", "What do you do?", EST), ("More measurements", "more measurements?", WHITE), ("A better sensor", "a better one of the same kind?", WHITE)], y=1.5, dy=1.3, size=50)

    def p_blind_12(self, t):
        g = self.sunsat(-.4)
        self.show([FadeIn(g)], rt=.4)
        t.at("a different look", FadeIn(T("a second direction", 3.9, 1.5, 44, GREEN)))
        t.at("the magnetic field", FadeIn(arrow2([.1, .8, 0], [1.4, 2.5, 0], CLOUD, sw=8)), FadeIn(T("field or star", 3.9, .7, 40, CLOUD)))
        t.at("all three angles", FadeIn(T("all three angles are visible", 0, -2.0, 50, GREEN)))

    def p_blind_13(self, t):
        self.show([], rt=.2)
        t.at("check the rank", FadeIn(T("first the rank, then the filter", 0, 1.0, 52, EST)))
        t.at("nothing to tune", FadeIn(T("can't see it = can't tune it", 0, -.8, 50, RED)))

    # ============================================================ 8 - the steady state
    def saw(self, n=14, p0=2.6):
        X = teeth(p0, .35, n)
        g, P = self.graph((0, n), (0, 3.0), yname="P", w=8.6)
        return g, P, X

    def p_settle_1(self, t):
        g, P, X = self.saw()
        self.show([FadeIn(g)], rt=.4)
        t.at("Then look at P", Create(self.curve(P, X[:, 0], X[:, 1], EST, 6)), rt=2.2)
        t.at("it changes quickly", FadeIn(T("fast", -3.9, 1.3, 44, RED)))
        t.at("it doesn't change", FadeIn(T("settled", 1.6, .6, 44, GREEN)))

    def p_settle_2(self, t):
        g, P, X = self.saw()
        S = X[-9:]
        g, P = self.graph((S[0, 0], S[-1, 0]), (.2, 1.1), yname="P", w=8.6)
        self.show([FadeIn(g), FadeIn(self.curve(P, S[:, 0], S[:, 1], EST, 7))], rt=.4)
        t.at("a bit less certain", FadeIn(T("wind: up", 4.9, 1.2, 46, BAD)), FadeIn(arrow2([4.9, -.2, 0], [4.9, .8, 0], BAD)))
        t.at("a bit more certain", FadeIn(T("measurement:", 4.95, -.8, 34, MEAS)), FadeIn(T("down", 4.9, -1.3, 46, MEAS)), FadeIn(arrow2([4.9, -1.6, 0], [4.9, -2.6, 0], MEAS)))

    def p_settle_3(self, t):
        g, P, X = self.saw()
        self.show([FadeIn(g), FadeIn(self.curve(P, X[:, 0], X[:, 1], EST, 6))], rt=.4)
        t.at("at this height", FadeIn(DashedLine(P(0, X[-1, 1]), P(14, X[-1, 1]), color=GREEN, stroke_width=5)))
        t.at("go to zero", FadeIn(T("Why not zero?", 4.85, -.4, 34, EST)))

    def p_settle_4(self, t):
        self.show([FadeIn(Line([-6, -1.6, 0], [6, -1.6, 0], color=GREY_B, stroke_width=4))], rt=.4)
        for x, cue, s, up, dn in ((-4.0, "If P is large", "P large", .8, 2.6), (0, "If P is small", "P small", .8, .25), (4.0, "In between", "balance", .8, .8)):
            c = GREEN if x == 4 else WHITE
            t.at(cue, FadeIn(VGroup(self.bar(x - .6, -1.6, up, BAD, w=.9), self.bar(x + .6, -1.6, dn, MEAS, w=.9), T(s, x, -2.2, 46, c))))
        t.at("the two are equal", FadeIn(T("the wind adds", -4.0, 2.3, 38, BAD)), FadeIn(T("the measurement takes away", 2.4, 2.3, 38, MEAS)))

    def p_settle_5(self, t):
        self.show([], rt=.2)
        t.at("called the steady state", FadeIn(T("steady state", 0, 2.0, 60, EST)))
        t.at("the gain doesn't change", FadeIn(tex(r"\mathbf K = \text{constant}", size=88).move_to([0, .6, 0])))
        t.at("once on the ground", FadeIn(T("compute once, use forever", 0, -.9, 48, GREEN)))
        t.at("For a small computer", FadeIn(T("F, H, Q, R stay the same", 0, -2.2, 42, GREY_A)))

    def p_settle_6(self, t):
        self.show([], rt=.2)
        t.at("In derivation D seven", FadeIn(T("derivation D7: yours", 0, 2.0, 52, EST)))
        t.at("what the wind adds", FadeIn(self.card([T("the wind adds", 0, 0, 42, BAD)], np.array([-3.7, -.2, 0]), w=4.6, color=BAD)))
        t.at("what the measurement takes", FadeIn(self.card([T("the look takes", 0, 0, 42, MEAS)], np.array([3.7, -.2, 0]), w=4.6, color=MEAS)))
        t.at("they're equal", FadeIn(tex("=", size=110).move_to([0, -.2, 0])))

    def p_settle_7(self, t):
        self.show([], rt=.2)
        t.at("must stay the same", FadeIn(T("the system stays the same", 0, 1.6, 50)))
        t.at("able to see what matters", FadeIn(T("the filter sees what matters", 0, .4, 50)))
        t.at("the gain has to change", FadeIn(T("if not: the gain keeps changing", 0, -1.4, 46, RED)))

    # ============================================================ 9 - going back
    def road(self, y=-.6):
        g = VGroup(Rectangle(width=13.2, height=1.1, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([0, y, 0]), DashedLine([-6.6, y, 0], [6.6, y, 0], color=WHITE, stroke_width=5, dash_length=.3))
        h = Polygon([-2.6, y - .75, 0], [-1.9, y + 1.6, 0], [1.9, y + 1.6, 0], [2.6, y - .75, 0], color=GREY_B, fill_color="#3a3f46", fill_opacity=1, stroke_width=5)
        return g, h

    def car(self, x, y=-.6, color=EST):
        return VGroup(RoundedRectangle(width=1.0, height=.5, corner_radius=.15, color=color, fill_color=color, fill_opacity=1), Rectangle(width=.4, height=.36, stroke_width=0, fill_color="#223", fill_opacity=1)).move_to([x, y, 0])

    def p_back_1(self, t):
        self.show([], rt=.2)
        t.at("One promise", FadeIn(T("one open promise", 0, 1.4, 46, GREY_A)))
        t.at("go back once more", FadeIn(T("go back once more", 0, .2, 58, FUT)), FadeIn(arrow2([3.5, -1.3, 0], [-3.5, -1.3, 0], FUT, sw=10)))

    def p_back_2(self, t):
        r, h = self.road()
        c = self.car(-5.4)
        self.show([FadeIn(r), FadeIn(c)], rt=.4)
        s = VGroup(sat([-5.4, 2.2, 0], 1.5), DashedLine([-5.4, 1.8, 0], [-5.4, -.2, 0], color=MEAS, stroke_width=5))
        t.at("with satellites", FadeIn(s))
        t.at("into a long tunnel", FadeIn(h), c.animate.shift(5.4 * RIGHT), rt=1.6)
        t.at("Where are you now", FadeIn(T("?", 0, .2, 84, EST)))
        t.at("less certain", FadeIn(T("less certain with each second", 0, -2.3, 46, RED)))

    def tun(self, xr=(12, 44), yr=(-15, 15)):
        g, P = self.graph(xr, yr, xname="", yname="error (m)", w=9.2, yt=(-10, 0, 10))
        z = self.zone(P, 20, 35, yr[0], yr[1], GREY_B, .22)
        g.add_to_back(z)
        g.add(txt("the tunnel", 34, GREY_A).move_to(P(27.5, yr[0]) + .35 * DOWN))
        x = np.arange(xr[0], xr[1] + 1)
        return g, P, x

    def p_back_3(self, t):
        g, P, x = self.tun()
        self.show([FadeIn(g)], rt=.4)
        s, e = 2 * TSF[x], (TX_ - TXF)[x, 0]
        t.at("sigma grows", FadeIn(self.area(P, x, -s, s, EST, .35)), FadeIn(T("2 sigma", 5.2, 1.9, 38, EST)))
        t.at("almost seven", FadeIn(T("sigma 6.9 m", 5.15, 1.2, 34, EST)))
        t.at("jumps to the right place", Create(self.curve(P, x, e, RED, 6)), FadeIn(T("real error", 5.2, -.4, 38, RED)), rt=1.4)

    def p_back_4(self, t):
        r, h = self.road()
        self.show([FadeIn(r), FadeIn(h), FadeIn(self.car(5.4))], rt=.4)
        t.at("in the middle of the tunnel", FadeIn(self.car(0, -.6, GREY_B)), FadeIn(T("?", 0, .4, 72, EST)))
        t.at("take the answer of the filter", FadeIn(T("still the answer of the filter?", 0, -2.3, 48, EST)))

    def p_back_5(self, t):
        r, h = self.road()
        self.show([FadeIn(r), FadeIn(h)], rt=.4)
        t.at("where you went in", FadeIn(self.car(-3.6)), FadeIn(arrow2([-3.6, .4, 0], [-1.2, .4, 0], EST, sw=8)))
        t.at("where you came out", FadeIn(self.car(3.6)), FadeIn(arrow2([3.6, .0, 0], [1.2, .0, 0], FUT, sw=8)))
        t.at("a detective story", FadeIn(T("the last page explains page 50", 0, -2.3, 48, EST)))

    def p_back_6(self, t):
        self.show([FadeIn(arrow2([-6, .6, 0], [6, .6, 0], GREY_B, sw=5)), FadeIn(Dot([-.5, .6, 0], radius=.17, color=RED)), FadeIn(T("the moment", -.5, 1.2, 38, RED))], rt=.4)
        t.at("called smoothing", FadeIn(T("smoothing", 0, 2.4, 54, FUT)))
        t.at("The filter uses", FadeIn(self.span([-6, .0, 0], [-.5, .0, 0], EST)), FadeIn(T("filter", -3.2, -.45, 42, EST)))
        t.at("The smoother uses", FadeIn(self.span([-6, -1.0, 0], [5.8, -1.0, 0], FUT)), FadeIn(T("smoother", 0, -1.45, 42, FUT)))
        t.at("Rauch, Tung", FadeIn(T("Rauch, Tung, Striebel, 1965", 0, -2.5, 40, GREY_A)))

    def steps(self, y=.9):
        X = [-5.2, -2.6, 0, 2.6, 5.2]
        return X, VGroup(*[Circle(.42, color=EST, fill_color="#10141b", fill_opacity=1, stroke_width=6).move_to([x, y, 0]) for x in X])

    def p_back_7(self, t):
        X, c = self.steps()
        self.show([FadeIn(c)], rt=.4)
        t.at("from the beginning to the end", LaggedStart(*[FadeIn(arrow2([a + .55, .9, 0], [b - .55, .9, 0], EST, sw=7)) for a, b in zip(X, X[1:])], lag_ratio=.4), rt=2.0)
        t.at("you store all", FadeIn(tex(r"\hat{\mathbf x}^+,\ \mathbf P^+,\ \hat{\mathbf x}^-,\ \mathbf P^-", size=64, color=EST).move_to([0, 2.2, 0])))
        t.at("the final one", FadeIn(Circle(.42, color=FUT, fill_color=FUT, fill_opacity=.6, stroke_width=6).move_to([5.2, .9, 0])), FadeIn(tex(r"\hat{\mathbf x}^s_N = \hat{\mathbf x}^+_N", size=84, color=FUT).move_to([0, -1.2, 0])))

    def p_back_8(self, t):
        X, c = self.steps(1.4)
        self.show([FadeIn(c), FadeIn(Circle(.42, color=FUT, fill_color=FUT, fill_opacity=.6, stroke_width=6).move_to([5.2, 1.4, 0]))], rt=.4)
        t.at("you walk back", LaggedStart(*[FadeIn(arrow2([b - .55, 1.4, 0], [a + .55, 1.4, 0], FUT, sw=7)) for a, b in list(zip(X, X[1:]))[::-1]], lag_ratio=.4), rt=2.0)
        t.at("predict for tomorrow", FadeIn(tex(r"\hat{\mathbf x}^-_{k+1}", size=80, color=EST).move_to([2.6, -.4, 0])), FadeIn(T("predicted", 2.6, -1.3, 38, EST)))
        t.at("what do we know today", FadeIn(tex(r"\hat{\mathbf x}^s_{k+1}", size=80, color=FUT).move_to([-2.6, -.4, 0])), FadeIn(T("known now", -2.6, -1.3, 38, FUT)))
        t.at("The difference is a surprise", FadeIn(tex("-", size=100).move_to([0, -.4, 0])), FadeIn(T("a surprise from the future", 0, -2.4, 46)))

    def p_back_9(self, t):
        e = tex(r"\hat{\mathbf x}^s_k =", r"\hat{\mathbf x}^+_k", r"+", r"\mathbf C_k", r"\big(\hat{\mathbf x}^s_{k+1} - \hat{\mathbf x}^-_{k+1}\big)", size=80).move_to([0, 1.5, 0])
        self.show([], rt=.2)
        t.at("The old estimate", FadeIn(e[:2]))
        t.at("plus a gain", FadeIn(e[2:4]))
        t.at("times a difference", FadeIn(e[4]))
        t.at("This gain is called C", e[3].animate.set_color(FUT))
        t.at("It's made of P", FadeIn(tex(r"\mathbf C_k = \mathbf P^+_k\,\mathbf F^{\mathsf T}\big(\mathbf P^-_{k+1}\big)^{-1}", size=80, color=FUT).move_to([0, -.4, 0])))
        t.at("tied together", FadeIn(T("how strongly today and tomorrow are tied", 0, -2.0, 42)))

    def p_back_10(self, t):
        g, P, x = self.tun()
        a, b = 2 * TSF[x], 2 * TSS[x]
        self.show([FadeIn(g)], rt=.4)
        t.at("like a trumpet", FadeIn(self.area(P, x, -a, a, EST, .35)), FadeIn(T("filter", 5.2, 1.9, 42, EST)))
        t.at("a thin lens", FadeIn(self.area(P, x, -b, b, FUT, .9)), FadeIn(T("smoother", 5.2, 1.0, 42, FUT)))
        t.at("one point two metres", FadeIn(T("sigma 1.2 m", 5.15, -.6, 34, FUT)))

    def p_back_11(self, t):
        X, c = self.steps(.6)
        self.show([FadeIn(c)], rt=.4)
        t.at("the very last point", FadeIn(Circle(.6, color=RED, stroke_width=7).move_to([5.2, .6, 0])))
        t.at("better than the filter", FadeIn(T("Is the smoother better here?", 0, -1.4, 50, EST)))

    def p_back_12(self, t):
        g, P = self.graph((0, 60), (0, 7), (2, 4, 6), yname="sigma (m)", w=9.2)
        self.show([FadeIn(g), FadeIn(self.curve(P, range(61), np.minimum(TSF, 7), EST, 6)), FadeIn(self.curve(P, range(61), np.minimum(TSS, 7), FUT, 6)), FadeIn(T("filter", 5.2, 1.6, 42, EST)), FadeIn(T("smoother", 5.2, .8, 42, FUT))], rt=.4)
        t.at("the same", FadeIn(Circle(.25, color=RED, stroke_width=6).move_to(P(60, TSF[60]))), FadeIn(T("the same", 5.2, -1.1, 42, RED)))
        t.at("never worse", FadeIn(T("before: never worse", .4, 2.55, 40, GREEN)))

    def p_back_13(self, t):
        self.show([], rt=.2)
        t.at("A control loop", FadeIn(self.card([T("in flight", 0, 0, 44, EST), T("answer now", 0, 0, 40), T("filter", 0, 0, 50, EST)], np.array([-3.4, .5, 0]), w=4.8, color=EST)))
        t.at("The smoother works", FadeIn(self.card([T("on the ground", 0, 0, 44, FUT), T("best path", 0, 0, 40), T("smoother", 0, 0, 50, FUT)], np.array([3.4, .5, 0]), w=4.8, color=FUT)))
        t.at("to calibrate a gyro", FadeIn(T("calibrate a gyro, check the filter", 0, -2.2, 44, GREEN)))

    def p_back_14(self, t):
        self.show([], rt=.2)
        t.at("A word of caution", FadeIn(T("short and easy to read", 0, 2.0, 46)))
        t.at("rounding errors", FadeIn(T("but: rounding errors", 0, 1.1, 46, RED)))
        t.at("one forward", FadeIn(arrow2([-5, -.5, 0], [-.3, -.5, 0], EST, sw=10)))
        t.at("one backward", FadeIn(arrow2([5, -.5, 0], [.3, -.5, 0], FUT, sw=10)), FadeIn(T("two filters", 0, -1.6, 48, GREEN)))

    def p_back_15(self, t):
        self.show([], rt=.2)
        t.at("knows the past", FadeIn(T("the filter knows the past", 0, 1.6, 52, EST)))
        t.at("knows the whole story", FadeIn(T("the smoother knows the whole story", 0, .4, 52, FUT)))
        t.at("use the filter to fly", FadeIn(T("fly with one, understand with the other", 0, -1.5, 44)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.2)
        t.at("an answer, and a promise", FadeIn(tex(r"\hat{\mathbf x}", size=120, color=EST).move_to([-2.4, 1.2, 0])), FadeIn(tex(r"\mathbf P", size=120, color=GREEN).move_to([2.4, 1.1, 0])), FadeIn(T("answer", -2.4, 0, 42)), FadeIn(T("promise", 2.4, 0, 42)))
        t.at("by counting", FadeIn(T("honest? count!", 0, -1.8, 52, EST)))

    def p_recap_2(self, t):
        self.show([], rt=.2)
        t.at("With the truth", FadeIn(self.nees(68).move_to([-3.4, 1.8, 0])))
        t.at("In flight", FadeIn(self.nis(68).move_to([3.4, 1.8, 0])))
        t.at("Above the band", FadeIn(T("above: too sure", 0, .2, 50, RED)))
        t.at("Below", FadeIn(T("below: too scared", 0, -1.8, 50, SHY)), FadeIn(T("inside: honest", 0, -.8, 50, GREEN)))

    def p_recap_3(self, t):
        g, P = self.lostg()
        x = np.arange(151)
        self.show([FadeIn(g)], rt=.4)
        t.at("the dangerous side", FadeIn(self.area(P, x, 0 * x, LSIG, GREY_A, .6)), Create(self.curve(P, x, LERR, RED, 6)), FadeIn(T("too sure", 4.8, 1.4, 44, RED)))
        t.at("Q keeps it awake", FadeIn(T("Q keeps", 4.8, -.6, 44, GREEN)), FadeIn(T("it awake", 4.8, -1.2, 44, GREEN)))

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("can see what you want", FadeIn(self.obs(60).move_to([-4.0, .3, 0])))
        t.at("The rank tells you", FadeIn(T("rank: visible?", -3.9, -2.1, 42, EST)))
        g, P, x = self.tun()
        a, b = 2 * TSF[x], 2 * TSS[x]
        m = VGroup(self.area(P, x, -a, a, EST, .35), self.area(P, x, -b, b, FUT, .9))
        m.scale(.62).move_to([3.0, .3, 0])
        t.at("go back once", FadeIn(m), FadeIn(T("back once: smoother", 3.0, -2.1, 42, FUT)))

    def p_recap_5(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The ruler", "1 · the ruler", WHITE), ("the band", "2 · the band", WHITE), ("the observability matrix", "3 · the observability matrix", WHITE), ("the smoother", "4 · the smoother", WHITE)], x=-6.0, y=1.9, dy=.9, size=42, left=True)
        t.at("inside the band", FadeIn(T("inside the band: well done", 0, -2.4, 46, GREEN)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        self.rows(t, [("fit a line", "fit a line", GREEN), ("run a filter", "run a filter", GREEN), ("turn physics", "turn physics into steps", GREEN), ("test all of it", "test it", GREEN)], x=-5.6, y=1.8, dy=1.0, size=46, left=True)
        t.at("In the project", FadeIn(self.card([T("the project", 0, 0, 44, EST), T("Module 5", 0, 0, 44)], np.array([3.8, .3, 0]), w=4.2, color=EST)))

    def p_recap_7(self, t):
        self.show([], rt=.2)
        t.at("the world was linear", FadeIn(tex(r"\mathbf F\,\mathbf x\qquad \mathbf H\,\mathbf x", size=100).move_to([0, 2.0, 0])))
        r = np.array([-4.6, -1.9, 0])
        p = np.array([1.6, .7, 0])
        t.at("a distance and an angle", FadeIn(Line(r, [2.4, -1.9, 0], color=GREY_B, stroke_width=4)), FadeIn(Dot(r, radius=.16, color=MEAS)), FadeIn(arrow2(r, p, MEAS, sw=7)), FadeIn(Arc(1.5, 0, float(np.arctan2(2.6, 6.2)), arc_center=r, color=MEAS, stroke_width=6)))
        t.at("a satellite that turns", FadeIn(sat([4.6, -.4, 0], 2.0, .5)))
        t.at("What then", FadeIn(T("What then?", 4.5, -2.2, 48, RED)))

    def p_recap_8(self, t):
        q = np.linspace(-3.6, 3.6, 80)
        f = lambda x: .12 * x ** 2 + .25 * x - 1.0
        self.show([FadeIn(self.curve(lambda a, b: np.array([a, b, 0]), q, f(q), MEAS, 7))], rt=.4)
        x0 = 1.0
        s = .24 * x0 + .25
        t.at("the world is straight", FadeIn(Line([x0 - 2.2, f(x0) - 2.2 * s, 0], [x0 + 2.2, f(x0) + 2.2 * s, 0], color=EST, stroke_width=7)), FadeIn(Dot([x0, f(x0), 0], radius=.15, color=RED)))
        t.at("our best guess", FadeIn(T("our best guess", 1.6, -1.9, 40, RED)))
        t.at("That's module six", FadeIn(T("Module 6: the extended Kalman filter", 0, 2.1, 50, EST)))
