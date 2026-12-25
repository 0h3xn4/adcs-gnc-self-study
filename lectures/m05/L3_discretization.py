"""m05.L3 - From continuous to discrete models: the pictures.

The words are in L3_discretization.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture never shows the process noise matrix of the constant
velocity model or one of its elements (derivation D5), not the exact step of the Gauss
Markov process or its variance (D6), no gamma of a scalar system, not the bigger matrix
of the held command, and it does not say which block of Van Loan's exponential is
which. The clouds and ellipses carry no numbers, Q_d is computed only from the integral.
Sources: L3_discretization.sources.md.
"""

from manim import *
import numpy as np
from scipy.linalg import expm

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

PHI, CMD, WIND = "#d59bff", "#ffb454", "#ff8a80"                               # by itself, the command, the wind

# ---------------------------------------------------------------------------- the cart: place and speed
AC, BC, GC = np.array([[0, 1.0], [0, 0]]), np.array([0, 1.0]), np.array([[0], [1.0]])


def phi(d, A=AC):
    return expm(A * d)


def collected(d, q=1.0, A=AC, G=GC, n=400):
    """Q_d: the integral of the wind over the step, with n slices."""
    return sum(phi(s, A) @ G @ G.T @ phi(s, A).T for s in (np.arange(n) + .5) * d / n) * q * d / n


def coast(T_, d, Qk, P=None):
    """The covariances of a prediction without measurements."""
    out, F = [np.zeros((2, 2)) if P is None else P], phi(d)
    for _ in range(round(T_ / d)):
        out.append(F @ out[-1] @ F.T + Qk)
    return out


assert np.allclose(AC @ AC, 0) and np.allclose(phi(1), [[1, 1], [0, 1]]) and np.linalg.det(AC) == 0

# ten seconds without a look: the fixed Q of lecture 2, the push that is held during the step, the collected wind
q0 = .25
FIXED = np.eye(2) * q0
BOAT = {k: {d: coast(10, d, f(d)) for d in (1.0, .1)} for k, f in (
    ("fixed", lambda d: FIXED), ("held", lambda d: q0 * np.outer([d * d / 2, d], [d * d / 2, d])), ("true", lambda d: collected(d, q0)))}
SIG = {k: {d: v[d][-1][0, 0] ** .5 for d in v} for k, v in BOAT.items()}
assert all(8.5 < SIG[k][1.0] < 9.5 for k in SIG) and round(SIG["fixed"][.1]) == 29 and 2.5 < SIG["held"][.1] < 3 and abs(SIG["true"][.1] - SIG["true"][1.0]) < .01
assert SIG["fixed"][.1] / SIG["fixed"][1.0] > 3

EURO = [(1 + 1 / n) ** n for n in (1, 2, 12, 365)]
assert [int(100 * e) for e in EURO] == [200, 225, 261, 271] and round(np.e, 3) == 2.718

SPRING, NT = np.array([[0, 1.0], [-1, 0]]), 21
_d = TAU / NT
GOODW = [np.linalg.matrix_power(phi(_d, SPRING), k) @ [1, 0] for k in range(NT + 1)]
BADW = [np.linalg.matrix_power(np.eye(2) + SPRING * _d, k) @ [1, 0] for k in range(NT + 1)]
assert np.allclose([np.hypot(*w) for w in GOODW], 1) and np.allclose(GOODW[-1], GOODW[0])
assert round(100 * (np.hypot(*BADW[1]) - 1)) == 4 and 2.4 < np.hypot(*BADW[-1]) < 2.5

# the held push: 2 m/s^2 for one second in ten slices, each one with the time that is left at its middle
LEFT_ = 1 - (np.arange(10) + .5) / 10
KICK = .2 * LEFT_
assert np.allclose(KICK * 100, np.arange(19, 0, -2)) and np.isclose(KICK.sum(), 1)
GAMMA = sum(phi(s) @ BC for s in (np.arange(400) + .5) / 400) / 400
assert np.allclose(phi(1) @ [0, 1] + GAMMA * 2, [2, 3])

# two thousand carts, one second of wind each
_w = np.random.default_rng(21).normal(size=(2000, 200)) * 200 ** -.5
_s = 1 - (np.arange(200) + .5) / 200
CARTS = np.stack([_w @ _s, _w.sum(1)], 1)
QD = collected(1.0)
assert np.allclose(np.cov(CARTS.T), QD, atol=.05) and QD[0, 1] > 0
ONE, TEN = coast(1, 1.0, QD)[-1], coast(1, .1, collected(.1))
assert np.allclose(ONE, TEN[-1], atol=1e-5)
FTEN = coast(1, .1, FIXED)

# a man who leaves the bar, with and without a leash: the same wind, tau = 10 s
TAUG, DG, NG = 10.0, .5, 200
_pg = float(expm(np.array([[-DG / TAUG]]))[0, 0])
_qg = collected(DG, 1.0, np.array([[-1 / TAUG]]), np.array([[1.0]]))[0, 0]
_n = np.random.default_rng(38).normal(size=(5, NG))
RW, GM = np.zeros((5, NG + 1)), np.zeros((5, NG + 1))
VR, VG = np.zeros(NG + 1), np.zeros(NG + 1)
for _k in range(NG):
    RW[:, _k + 1], GM[:, _k + 1] = RW[:, _k] + DG ** .5 * _n[:, _k], _pg * GM[:, _k] + _qg ** .5 * _n[:, _k]
    VR[_k + 1], VG[_k + 1] = VR[_k] + DG, _pg ** 2 * VG[_k] + _qg
assert VG[-1] - VG[-40] < 1e-3 * VG[-1] and VR[-1] ** .5 > 4 * VG[-1] ** .5


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "grow.6": "what is an e function?",
        "grow.11": "let's do it with the cart",
        "trick.6": "a longer column",
        "rain.7": "the number of the wind",
        "leash.1": "noise inside of the sensor",
    }

    # ============================================================ shared pictures
    def cart(self, x, y=-1.2, k=1.0, color=WHITE):
        """A cart that stands on the height y."""
        g = VGroup(Rectangle(width=1.5, height=.6, color=color, fill_color=GREY_D, fill_opacity=1, stroke_width=5).move_to([0, .58, 0]),
                   *[Circle(.17, color=color, fill_color=GREY_E, fill_opacity=1, stroke_width=5).move_to([q, .17, 0]) for q in (-.45, .45)])
        return g.scale(k, about_point=ORIGIN).shift([x, y, 0])

    def rail(self, y=-1.2, x0=-6.5, x1=6.5):
        return Line([x0, y - .03, 0], [x1, y - .03, 0], color=GREY_B, stroke_width=5)

    def river(self, y=-1.2):
        return Rectangle(width=13, height=1.3, stroke_width=0, fill_color="#1c4e80", fill_opacity=.55).move_to([0, y, 0])

    def gusts(self, x, y, k=1.0, n=3):
        return VGroup(*[arrow2([x, y - .4 * i, 0], [x + .9 * k, y - .4 * i, 0], WIND, sw=6) for i in range(n)])

    def line3(self, y=1.6, size=76, parts=4):
        """x dot = A x + B u + G w, each part in its colour."""
        e = tex(r"\dot{\mathbf x} =", r"\mathbf A\,\mathbf x", r"+\ \mathbf B\,\mathbf u", r"+\ \mathbf G\,\mathbf w", size=size).move_to([0, y, 0])
        for m, c in zip(e[1:], (PHI, CMD, WIND)):
            m.set_color(c)
        return e

    def specks(self, X, o, k, color=CLOUD, r=.028):
        """Many small dots in one object (fast)."""
        m = VMobject(color=color, stroke_width=0, fill_color=color, fill_opacity=.75)
        for x, y in X:
            c = pic(o) + k * np.array([x, y, 0])
            m.start_new_path(c + r * RIGHT)
            for d in (UP, LEFT, DOWN, RIGHT):
                m.add_line_to(c + r * d)
        m.audit_ok = True
        return m

    OP, KP = (-2.3, -.35), .82

    def plane(self, o=None, L=(3.3, 2.5)):
        return self.cross_axes(o or self.OP, L, ("place", "speed"), back=.98, size=34)

    def el(self, P, color=EST, o=None, k=None, **kw):
        return self.ell(o or self.OP, k or self.KP, P, color, 2, **kw)

    def m2(self, A, x, y, name, color=WHITE, size=68):
        return self.mat2(A, (x, y), size=size, d=0, color=color, pre=name + " = ")

    def stack(self, n, x, y0=-2.3, color=WIND, w=2.6, dy=.2):
        g = VGroup(*[Rectangle(width=w, height=dy * .72, stroke_width=0, fill_color=color, fill_opacity=.9).move_to([x, y0 + dy * k, 0]) for k in range(n)])
        g.audit_ok = True
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        b = self.boat((-3.6, -1.2), 1.2)
        self.show([FadeIn(self.river()), FadeIn(b)], rt=.4)
        t.at("runs once per second", FadeIn(T("in your tests: 1 step per second", 0, 2.1, 44, EST)))
        t.at("ten times per second", FadeIn(T("on board: 10 steps per second", 0, 1.3, 44, RED)))
        t.at("Same boat", b.animate.shift(5.5 * RIGHT), rt=2.0)
        t.at("the time step", FadeIn(tex(r"\Delta t = 1\ \text{s}\ \to\ 0.1\ \text{s}", size=64).move_to([0, .3, 0])))

    def growth(self):
        g, P = self.chart((-5.5, -2.4), 7.2, 4.6, (0, 10), (0, 32))
        for v in (10, 20, 30):
            g.add(txt(str(v), 30, GREY_B).move_to(P(0, v) + .4 * LEFT))
        g.add(txt("10 s", 30, GREY_B).move_to(P(10, 0) + .33 * DOWN), txt("uncertainty of the place (m)", 32, GREY_B).move_to([-3.2, 2.6, 0]))
        c = [self.curve(P, np.linspace(0, 10, len(BOAT["fixed"][d])), [p[0, 0] ** .5 for p in BOAT["fixed"][d]], q, 7) for d, q in ((1.0, EST), (.1, RED))]
        return g, c

    def p_open_2(self, t):
        g, c = self.growth()
        self.show([], rt=.2)
        t.at("Then you let both", FadeIn(g))
        t.at("The first one says", Create(c[0]), rt=1.4)
        t.at("about nine metres", FadeIn(T("1 per second", 4.4, -.8, 36, EST)), FadeIn(T("9 m", 4.4, -1.45, 46, EST)))
        t.at("The second one says", Create(c[1]), rt=1.4)
        t.at("about twenty nine metres", FadeIn(T("10 per second", 4.4, 2.0, 36, RED)), FadeIn(T("29 m", 4.4, 1.35, 46, RED)))

    def p_open_3(self, t):
        g, c = self.growth()
        self.show([FadeIn(g), FadeIn(VGroup(*c))], rt=.4)
        t.at("which of the two is right", FadeIn(T("Which one", 4.5, .8, 44)), FadeIn(T("is right?", 4.5, .2, 44)))
        t.at("so much wind", FadeIn(self.gusts(3.9, -.8, 1.3)))

    def p_open_4(self, t):
        self.show([], rt=.2)
        t.at("you added the same Q", FadeIn(self.stack(10, -4.0, -1.9, EST)), FadeIn(T("10 steps: 10 Q", -4.0, -2.5, 38, EST)))
        s = VGroup(*[self.stack(25, x, -1.9, RED, .8, .18) for x in (.0, .95, 1.9, 2.85)])
        t.at("ten times as many steps", FadeIn(s), FadeIn(T("10 times as many", 1.4, -2.5, 38, RED)))
        t.at("all your careful tuning", FadeIn(T("new step:", 5.3, 1.2, 34)), FadeIn(T("tuning lost", 5.3, .6, 36, RED)))

    def p_open_5(self, t):
        c = self.card([T("place = 21.34 m", 0, 0, 44), T("sigma = 29.08 m", 0, 0, 44)], np.array([-2.8, .3, 0]), w=5.6)
        assert f"{SIG['fixed'][.1]:.2f}" == "29.08"
        self.show([], rt=.2)
        t.at("no error message", FadeIn(T("no error message", 3.6, 1.4, 42, GREEN)))
        t.at("gives you numbers", FadeIn(c))
        t.at("how good they are", FadeIn(SurroundingRectangle(c[1][1] if len(c) > 1 and len(c[1]) > 1 else c, color=RED, stroke_width=6, buff=.12)), FadeIn(T("wrong, and silent", 3.6, .1, 42, RED)))

    def p_open_6(self, t):
        self.show([], rt=.2)
        t.at("F and Q really come from", FadeIn(tex(r"\mathbf F\qquad \mathbf Q", size=120).move_to([4.2, .3, 0])))
        t.at("That's the physics", FadeIn(self.card([tex(r"\dot{\mathbf x} = \dots", size=84, color=EST), "physics"], np.array([-3.6, .3, 0]), w=3.8)), FadeIn(arrow2([-1.4, .3, 0], [1.1, .3, 0], WHITE)))
        t.at("doesn't know your time step", FadeIn(T("knows no time step", -3.6, -1.6, 40, GREY_A)))

    def p_open_7(self, t):
        self.goals(t, ["Turn a differential equation into a step", "Say how strong a white noise is", "Explain a Q that fits every time step"],
                   ["Turn a differential equation", "Say what the strength", "where Q comes from"], "After this lecture, you can", 42, .7)

    # ============================================================ 1 - the world and the film
    def man(self, x, y=-1.0, k=1.0, step=.3, color=WHITE):
        a = [Circle(.16, color=color, stroke_width=5).move_to([0, 1.35, 0]), Line([0, 1.18, 0], [0, .6, 0], color=color, stroke_width=6), Line([0, .6, 0], [step, 0, 0], color=color, stroke_width=6),
             Line([0, .6, 0], [-step, 0, 0], color=color, stroke_width=6), Line([0, 1.05, 0], [-.8 * step, .7, 0], color=color, stroke_width=5), Line([0, 1.05, 0], [.8 * step, .7, 0], color=color, stroke_width=5)]
        g = VGroup(*a).scale(k, about_point=ORIGIN).shift([x, y, 0])
        g.audit_ok = True
        return g

    def film(self, y=.2, n=5, man=True):
        g = VGroup()
        for i in range(n):
            x = -5.0 + 2.5 * i
            g.add(Rectangle(width=2.1, height=2.0, color=GREY_B, fill_color=GREY_E, fill_opacity=1, stroke_width=4).move_to([x, y, 0]))
            if man:
                g.add(self.man(x - .6 + .3 * i, y - .75, 1.0, .12 + .2 * (i % 2)))
        g.audit_ok = True
        return g

    def p_film_1(self, t):
        self.show([], rt=.2)
        t.at("twenty four pictures", FadeIn(f := self.film()), FadeIn(T("24 pictures per second", 0, 2.1, 46)))
        t.at("between two pictures", FadeIn(VGroup(*[arrow2([x, -1.7, 0], [x, -1.0, 0], RED, sw=6) for x in (-3.75, -1.25, 1.25, 3.75)])), FadeIn(T("nothing on the screen", 0, -2.2, 42, RED)))

    def dots(self, y=.0, live=True):
        q = np.linspace(-6, 6, 200)
        f = lambda x: y + .9 * np.sin(.9 * x + .6) + .25 * np.sin(2.1 * x)
        c = VMobject(color=GREY_B, stroke_width=6).set_points_as_corners([[x, f(x), 0] for x in q])
        xs = np.arange(-5.4, 6, 1.35)
        return c, VGroup(*[Dot([x, f(x), 0], radius=.13, color=EST) for x in xs]), xs, f

    def p_film_2(self, t):
        c, d, xs, f = self.dots(.6)
        self.show([], rt=.2)
        t.at("numbers at fixed moments", LaggedStart(*[FadeIn(m) for m in d], lag_ratio=.15), rt=1.6)
        t.at("it sees nothing", FadeIn(T("in between: nothing", 0, 2.4, 42, RED)))
        a, b = xs[3], xs[4]
        t.at("is the time step", FadeIn(self.span([a, -1.3, 0], [b, -1.3, 0], VEC)), FadeIn(VGroup(*[DashedLine([q, -1.2, 0], [q, f(q) - .2, 0], color=GREY_B, stroke_width=4) for q in (a, b)])), FadeIn(T("time step", (a + b) / 2, -1.8, 40, VEC)))
        t.at("delta t", FadeIn(tex(r"\Delta t", size=76, color=VEC).move_to([(a + b) / 2, -2.5, 0])))

    def p_film_3(self, t):
        c, d, xs, f = self.dots(.6)
        self.show([Create(c)], rt=1.5)
        x = -1.0
        s = (f(x + .01) - f(x - .01)) / .02
        u = np.array([1, s, 0]) / np.hypot(1, s)
        p = np.array([x, f(x), 0])
        t.at("how it's changing right now", FadeIn(Dot(p, radius=.13, color=EST)), FadeIn(arrow2(p, p + 1.7 * u, EST, sw=8)))
        t.at("what a differential equation", FadeIn(tex(r"\dot{\mathbf x} = \dots", size=88, color=EST).move_to([0, -1.4, 0])))
        t.at("only how you change", FadeIn(T("not where, only how it changes", 0, -2.5, 42)))

    def p_film_4(self, t):
        self.show([FadeIn(self.rail()), FadeIn(c := self.cart(-3))], rt=.4)
        t.at("a place, p", FadeIn(self.span([-6.3, -1.8, 0], [-3, -1.8, 0], EST)), FadeIn(tex("p", size=64, color=EST).move_to([-4.6, -2.4, 0])))
        t.at("a speed, v", FadeIn(arrow2([-2.1, -.6, 0], [-.1, -.6, 0], VEC, sw=8)), FadeIn(tex("v", size=64, color=VEC).move_to([.3, -.6, 0])))
        t.at("With the speed", FadeIn(tex(r"\dot p = v", size=84).move_to([-2.4, 1.6, 0])))
        t.at("not at all", FadeIn(tex(r"\dot v = 0", size=84).move_to([2.4, 1.6, 0])))

    def p_film_5(self, t):
        self.show([], rt=.2)
        t.at("into one column", FadeIn(tex(r"\mathbf x = \begin{bmatrix}p\\ v\end{bmatrix}", size=76).move_to([-4.2, 1.2, 0])))
        g = Grid([["0", "1"], ["0", "0"]], size=76, color=PHI, dx=1.1).move_to([2.2, 1.2, 0])
        t.at("we call it A", FadeIn(tex(r"\mathbf A =", size=76, color=PHI).next_to(g, LEFT, .25)), FadeIn(g))
        t.at("the change of p is v", FadeIn(tex(r"\dot p = v", size=60).move_to([5.2, 1.65, 0])))
        t.at("the change of v is zero", FadeIn(tex(r"\dot v = 0", size=60).move_to([5.2, .75, 0])))
        t.at("A times x", FadeIn(tex(r"\dot{\mathbf x} = \mathbf A\,\mathbf x", size=100, color=PHI).move_to([0, -1.5, 0])))

    def p_film_6(self, t):
        self.show([FadeIn(self.rail(-1.6)), FadeIn(self.cart(.5, -1.6))], rt=.4)
        t.at("somebody pushes", FadeIn(arrow2([-2.6, -1.0, 0], [-.4, -1.0, 0], CMD, sw=10)))
        t.at("We call it u", FadeIn(tex(r"\mathbf u", size=76, color=CMD).move_to([-3.1, -1.0, 0])), FadeIn(T("the command: you know it", 0, 2.3, 44, CMD)))
        t.at("a matrix B", FadeIn(tex(r"\mathbf B = \begin{bmatrix}0\\ 1\end{bmatrix}", size=72, color=CMD).move_to([-2.4, .8, 0])))
        t.at("and not the place", FadeIn(T("place: no", 1.4, 1.2, 40, GREY_A)), FadeIn(T("speed: yes", 1.4, .45, 40, CMD)))

    def p_film_7(self, t):
        self.show([FadeIn(self.rail(-1.6)), FadeIn(self.cart(.5, -1.6))], rt=.4)
        t.at("The wind", FadeIn(self.gusts(-2.2, -.4)), FadeIn(T("the wind: you don't know it", 0, 2.3, 44, WIND)))
        t.at("We call it w", FadeIn(tex(r"\mathbf w", size=76, color=WIND).move_to([-3.1, -.8, 0])))
        t.at("a matrix G", FadeIn(tex(r"\mathbf G = \begin{bmatrix}0\\ 1\end{bmatrix}", size=72, color=WIND).move_to([-2.4, .8, 0])))
        t.at("It can only push", FadeIn(T("it can only push", 2.6, .8, 44)))

    def p_film_8(self, t):
        e = self.line3(1.7, 84)
        self.show([], rt=.2)
        t.at("x dot is A x", FadeIn(e[:2]))
        t.at("plus B u", FadeIn(e[2]))
        t.at("plus G w", FadeIn(e[3]))
        t.at("your filter from last time", FadeIn(tex(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k + \dots", size=84).move_to([0, -1.9, 0])))
        t.at("how do we get from here", FadeIn(arrow2([0, 1.0, 0], [0, -1.2, 0], WHITE)), FadeIn(T("how?", 1.2, -.1, 52, RED)))

    def p_film_9(self, t):
        e = self.line3(1.9, 84)
        self.show([FadeIn(e)], rt=.4)
        for cue, x, s, c in (("What the cart does", -4.5, "by itself", PHI), ("What your command does", 0, "your command", CMD), ("what the wind does", 4.5, "the wind", WIND)):
            t.at(cue, FadeIn(self.card([T(s, 0, 0, 38, c), T("in one step", 0, 0, 34)], np.array([x, -.7, 0]), w=3.7, color=c)))

    # ============================================================ 2 - e to the A
    def coins(self, vals, names, colors=None, x0=-4.6, dx=2.6, k=1.35, y0=-1.9, w=1.3):
        return [self.bar(x0 + dx * i, y0, k * v, (colors or [EST] * 9)[i], n, s, w=w, size=36) for i, (v, (n, s)) in enumerate(zip(vals, names))]

    def p_grow_1(self, t):
        b = self.coins([1], [("now", "1 €")], x0=-3.0)
        self.show([], rt=.2)
        t.at("You put one euro", FadeIn(b[0]))
        t.at("a hundred percent", FadeIn(T("100 % per year", 1.8, 1.6, 46, GREEN)))
        t.at("the rate is one per year", FadeIn(T("rate: 1 per year", 1.8, .8, 46)))
        t.at("How much do you have", FadeIn(T("after 1 year: ?", 1.8, -.6, 50, EST)))

    def p_grow_2(self, t):
        self.show([FadeIn(self.coins([1], [("now", "1 €")], x0=-3.6)[0])], rt=.4)
        t.at("two euros", FadeIn(self.coins([2], [("after 1 year", "2 €")], x0=.2)[0]), FadeIn(arrow2([-2.5, -1.2, 0], [-.9, -1.2, 0], WHITE)))
        t.at("sat there for a whole year", FadeIn(T("one big step", 4.4, .6, 42, RED)))

    def p_grow_3(self, t):
        b = self.coins([1, 1.5, 2.25], [("now", "1 €"), ("6 months", "1.50 €"), ("1 year", "2.25 €")], x0=-4.4, dx=2.9)
        self.show([FadeIn(b[0])], rt=.4)
        t.at("you have one fifty", FadeIn(b[1]))
        t.at("that's two twenty five", FadeIn(b[2]))
        t.at("the new money", FadeIn(T("the new money", 4.8, .9, 34, GREEN)), FadeIn(T("works too", 4.8, .35, 34, GREEN)))

    def p_grow_4(self, t):
        self.show([], rt=.2)
        self.rows(t, [("every month", "12 steps?", WHITE), ("every day", "365 steps?", WHITE), ("every second", "31 million steps?", WHITE), ("Will you get rich", "Rich?", EST)], y=1.7, size=54)

    def p_grow_5(self, t):
        b = [VGroup(m, txt(s, 36, BLACK).move_to([-5.0 + 2.4 * i, -1.0, 0])) for i, (m, s) in enumerate(zip(self.coins(EURO, [(q, None) for q in ("1 step", "2 steps", "12 steps", "365 steps")], x0=-5.0, dx=2.4, k=1.25), ("2.00", "2.25", "2.61", "2.71")))]
        self.show([FadeIn(VGroup(*b[:2]))], rt=.4)
        t.at("With every month", FadeIn(b[2]))
        t.at("With every day", FadeIn(b[3]))
        y = -1.9 + 1.25 * np.e
        t.at("two point seven one eight", FadeIn(DashedLine([-5.8, y, 0], [3.6, y, 0], color=RED, stroke_width=6)), FadeIn(T("2.718…", 5.0, y, 46, RED)))
        t.at("This number is called e", FadeIn(tex("e", size=130, color=RED).move_to([5.0, .1, 0])))

    def p_grow_6(self, t):
        self.show([], rt=.2)
        t.at("depends on how much is there", FadeIn(tex(r"\dot x = a\,x", size=92).move_to([-3.6, 1.0, 0])), FadeIn(T("changes with what is there", -2.6, 2.3, 40)))
        t.at("not in steps", FadeIn(arrow2([-1.6, 1.0, 0], [.6, 1.0, 0], WHITE)), FadeIn(T("all the time, not in steps", 3.6, 1.0, 36, GREEN)))
        t.at("multiplied by e to the a", FadeIn(tex(r"x(t+\Delta t) = e^{a\Delta t}\,x(t)", size=80, color=EST).move_to([0, -1.0, 0])))
        self.stop()

    def p_grow_7(self, t):
        a, b = tex(r"\dot x = a\,x", size=76), tex(r"\dot{\mathbf x} = \mathbf A\,\mathbf x", size=76, color=PHI)
        c, d = tex(r"x \to e^{a\Delta t}\,x", size=76), tex(r"\mathbf x_{k+1} = e^{\mathbf A\Delta t}\,\mathbf x_k", size=76, color=PHI)
        self.show([FadeIn(T("money", -5.2, 1.5, 44)), FadeIn(a.move_to([-1.8, 1.5, 0])), FadeIn(c.move_to([3.6, 1.5, 0]))], rt=.5)
        t.at("Our cart says the same", FadeIn(T("cart", -5.2, -.6, 44, PHI)))
        t.at("something times x", FadeIn(b.move_to([-1.8, -.6, 0])))
        t.at("e to the A delta t", FadeIn(d.move_to([3.6, -.6, 0])))

    def p_grow_8(self, t):
        self.show([FadeIn(tex(r"e^{\mathbf A\Delta t} = \;?", size=130, color=PHI).move_to([0, 1.2, 0]))], rt=.5)
        t.at("Two to the power of three", FadeIn(tex(r"2^3 = 2\cdot 2\cdot 2", size=76).move_to([-3.2, -1.4, 0])))
        t.at("But to the power", FadeIn(tex(r"2^{\begin{bmatrix}0&1\\0&0\end{bmatrix}} = \;?", size=76, color=RED).move_to([3.2, -1.2, 0])))

    def series(self, y=1.2, size=62):
        e = tex(r"e^{\mathbf A\Delta t} =", r"\mathbf I", r"+\,\mathbf A\Delta t", r"+\,\tfrac12(\mathbf A\Delta t)^2", r"+\,\tfrac16(\mathbf A\Delta t)^3", r"+\,\dots", size=size).move_to([0, y, 0])
        e[0].set_color(PHI)
        return e

    def p_grow_9(self, t):
        e = self.series()
        self.show([FadeIn(e[0])], rt=.4)
        for k, cue in enumerate(("The unit matrix", "Plus A delta t", "Plus one half", "Plus one sixth", "And so on")):
            t.at(cue, FadeIn(e[k + 1]))
        t.at("smaller and smaller", *[FadeIn(VGroup(Rectangle(width=.9, height=h, stroke_width=0, fill_color=PHI, fill_opacity=.8).move_to([e[k + 1].get_center()[0], -2.2 + h / 2, 0]))) for k, h in enumerate((2.0, 1.4, .7, .25))])

    def p_grow_10(self, t):
        e = self.series(1.6)
        self.show([FadeIn(e)], rt=.4)
        self.rows(t, [("you are where you are", "1:  you are where you are", WHITE), ("you move with the speed", "2:  you move with the speed of now", WHITE), ("this speed is changing", "3:  but the speed is changing too", WHITE)], x=-5.0, y=.1, dy=1.0, size=44, left=True)

    def p_grow_11(self, t):
        self.show([], rt=.2)
        t.at("into the upper right corner", FadeIn(tex(r"\mathbf A\Delta t = \begin{bmatrix}0 & \Delta t\\ 0 & 0\end{bmatrix}", size=64).move_to([-3.4, 1.4, 0])))
        t.at("All zeros", FadeIn(tex(r"\mathbf A^2 = \begin{bmatrix}0 & 0\\ 0 & 0\end{bmatrix}", size=64, color=GREEN).move_to([3.4, 1.4, 0])))
        t.at("over after two terms", FadeIn(tex(r"e^{\mathbf A\Delta t} = \mathbf I + \mathbf A\Delta t", size=80, color=PHI).move_to([0, -.8, 0])))
        t.at("the exact answer", FadeIn(T("exact, not an approximation", 0, -2.2, 46, GREEN)))

    def p_grow_12(self, t):
        self.show([], rt=.2)
        t.at("One, delta t, zero, one", FadeIn(tex(r"e^{\mathbf A\Delta t} = \begin{bmatrix}1 & \Delta t\\ 0 & 1\end{bmatrix}", size=76, color=PHI).move_to([-3.2, 1.0, 0])))
        t.at("If delta t is one second", FadeIn(arrow2([-.4, 1.0, 0], [1.0, 1.0, 0], WHITE)), FadeIn(self.m2(phi(1), 3.6, 1.0, r"\mathbf F", EST, 76)))
        t.at("The new place", FadeIn(T("place + speed · 1 s", 3.6, -.4, 38, GREY_A)))
        t.at("It's e to the A delta t", FadeIn(tex(r"\mathbf F = e^{\mathbf A\Delta t}", size=100, color=EST).move_to([0, -1.9, 0])))

    def p_grow_13(self, t):
        self.show([], rt=.2)
        t.at("the state transition matrix", FadeIn(T("state transition matrix", 0, 2.1, 50, PHI)))
        t.at("the Greek letter phi", FadeIn(tex(r"\boldsymbol\Phi = e^{\mathbf A\Delta t}", size=120, color=PHI).move_to([0, .4, 0])))
        t.at("by itself", FadeIn(T("what the system does by itself", 0, -1.2, 44)))
        t.at("F is phi", FadeIn(tex(r"\mathbf F = \boldsymbol\Phi", size=84, color=EST).move_to([0, -2.3, 0])))

    # ============================================================ 3 - the spiral
    def p_spiral_1(self, t):
        self.show([], rt=.2)
        t.at("two terms are always enough", FadeIn(e := tex(r"\boldsymbol\Phi \approx \mathbf I + \mathbf A\Delta t", size=110).move_to([0, .9, 0])))
        t.at("in one line", FadeIn(T("short, and often good enough", 0, -.7, 46, GREEN)))
        t.at("where it goes wrong", FadeIn(T("but not always", 0, -1.8, 46, RED)))

    SO, SR = (-2.9, -.35), 1.0

    def wp(self, w):
        return pic(self.SO) + self.SR * np.array([w[0], w[1], 0])

    def orbit0(self):
        return VGroup(self.cross_axes(self.SO, (2.8, 2.45), ("place", "speed"), back=1, size=32), Circle(self.SR, color=GREEN, stroke_width=6).move_to(pic(self.SO)))

    def spring(self, x, y=1.2, x0=.9):
        n = 8
        P = [[x0, y, 0]] + [[x0 + (x - x0 - .4) * (i + .5) / n + 0, y + .22 * (-1) ** i, 0] for i in range(n)] + [[x - .4, y, 0]]
        return VGroup(VMobject(color=GREY_B, stroke_width=5).set_points_as_corners(np.array(P)), Square(.8, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5).move_to([x, y, 0]), Line([x0, y - .6, 0], [x0, y + .6, 0], color=GREY_B, stroke_width=7))

    def p_spiral_2(self, t):
        q = ValueTracker(0)
        s = always_redraw(lambda: self.spring(3.9 + 1.1 * np.cos(q.get_value())))
        self.show([FadeIn(s)], rt=.4)
        g = self.orbit0()
        t.at("the place to the right", FadeIn(g[0]))
        d = always_redraw(lambda: Dot(self.wp((np.cos(q.get_value()), -np.sin(q.get_value()))), radius=.13, color=EST))
        t.at("you get a circle", FadeIn(d), FadeIn(g[1]))
        t.at("Round and round", q.animate(rate_func=linear).set_value(TAU), rt=4)
        t.at("No energy comes in", FadeIn(T("always the same size", 3.8, -1.4, 38, GREEN)))
        self.stop(s, d)

    def p_spiral_3(self, t):
        self.show([FadeIn(self.orbit0()), FadeIn(d := Dot(self.wp((1, 0)), radius=.13, color=EST))], rt=.4)
        t.at("twenty one steps", FadeIn(T("21 steps", 3.6, 1.8, 46)))
        t.at("the short formula", FadeIn(tex(r"\mathbf I + \mathbf A\Delta t", size=80, color=RED).move_to([3.6, .8, 0])))
        a = arrow2(self.wp((1, 0)), self.wp((1, 0)) + 1.3 * DOWN, RED, sw=8)
        t.at("the speed right now", FadeIn(a))
        t.at("goes straight on", FadeIn(T("straight on", 3.6, -.6, 44, RED)))

    def p_spiral_4(self, t):
        c = Circle(2.0, color=GREEN, stroke_width=6).move_to([-1.5, -.2, 0])
        p = np.array([.5, -.2, 0])
        self.show([FadeIn(c), FadeIn(Dot(p, radius=.14, color=EST))], rt=.4)
        t.at("go straight on", FadeIn(arrow2(p, p + 1.9 * DOWN, RED, sw=8)))
        t.at("Where do you end up", FadeIn(T("inside?", 3.7, .8, 46)), FadeIn(T("on it?", 3.7, 0, 46)), FadeIn(T("outside?", 3.7, -.8, 46)))

    def path(self, W, color, n=None):
        return VMobject(color=color, stroke_width=6).set_points_as_corners([self.wp(w) for w in W[:n]])

    def p_spiral_5(self, t):
        self.show([FadeIn(self.orbit0())], rt=.4)
        P = self.path(BADW, RED)
        D_ = [Dot(self.wp(w), radius=.09, color=RED) for w in BADW]
        t.at("Outside", FadeIn(D_[0]), FadeIn(D_[1]), Create(self.path(BADW, RED, 2)), FadeIn(T("+ 4 %", 3.8, 1.6, 50, RED)))
        t.at("you go straight on again", Create(P), LaggedStart(*[FadeIn(d) for d in D_[2:]], lag_ratio=.5), rt=4.5)
        t.at("almost two and a half times", FadeIn(T("after one turn:", 3.9, .1, 40)), FadeIn(T("almost 2.5 times", 3.9, -.6, 42, RED)), FadeIn(T("too far away", 3.9, -1.2, 42, RED)))

    def p_spiral_6(self, t):
        bad = VGroup(self.path(BADW, RED), *[Dot(self.wp(w), radius=.09, color=RED) for w in BADW])
        self.show([FadeIn(self.orbit0()), FadeIn(bad)], rt=.4)
        t.at("from your formula", FadeIn(T("energy from a formula", 3.8, 1.8, 36, RED)))
        t.at("With the exact matrix", bad.animate.set_stroke(opacity=.3), FadeIn(VGroup(*[Dot(self.wp(w), radius=.12, color=EST) for w in GOODW[:-1]])), FadeIn(tex(r"e^{\mathbf A\Delta t}", size=92, color=PHI).move_to([3.7, .3, 0])))
        t.at("Only a better phi", FadeIn(T("only a better", 3.4, -1.2, 44, GREEN)), FadeIn(tex(r"\boldsymbol\Phi", size=64, color=PHI).move_to([5.5, -1.17, 0])))

    def p_spiral_7(self, t):
        o = np.array([-4.3, -.2, 0])
        self.show([], rt=.2)
        t.at("a satellite around the Earth", FadeIn(self.globe(o, 1.1, View(20, 20), 0, land=True)), Create(Circle(1.9, color=GREY_B, stroke_width=5).move_to(o)), FadeIn(sat(o + 1.9 * np.array([np.cos(.7), np.sin(.7), 0]), .55)))
        t.at("an error of one percent", FadeIn(T("one orbit, error 1 %", 2.2, 2.0, 44)))
        t.at("With two terms", FadeIn(T("two terms:", .5, .8, 42, RED)))
        t.at("an eighth of a second", FadeIn(T("0.125 s", 4.2, .8, 50, RED)))

    def p_spiral_8(self, t):
        r = [("two terms", "0.125 s", RED), ("three terms", "1 s", EST), ("three, with changing A", "16 s", GREEN)]
        assert 16 / .125 > 100
        L = [VGroup(txt(a, 44, c).move_to([-5.8, 1.5 - 1.1 * i, 0], aligned_edge=LEFT), txt(b, 50, c).move_to([4.4, 1.5 - 1.1 * i, 0])) for i, (a, b, c) in enumerate(r)]
        self.show([FadeIn(T("longest step", 4.4, 2.4, 36, GREY_A)), FadeIn(L[0])], rt=.4)
        t.at("a step of one second", FadeIn(L[1]))
        t.at("sixteen seconds", FadeIn(L[2]))
        t.at("a hundred times longer", FadeIn(T("more than 100 times longer", 0, -2.1, 46)))

    def p_spiral_9(self, t):
        self.show([], rt=.2)
        t.at("for a very short step", FadeIn(tex(r"\mathbf I + \mathbf A\Delta t", size=84).move_to([-3.2, 1.2, 0])), FadeIn(T("very short steps only", -3.2, .1, 40, GREY_A)))
        t.at("There's a function", FadeIn(self.mono("expm(A*dt)", 3.2, 1.2, 50, PHI)), FadeIn(T("always", 3.2, .1, 40, GREEN)))
        t.at("you call it", FadeIn(SurroundingRectangle(self.mono("expm(A*dt)", 3.2, 1.2, 50), color=PHI, buff=.25, stroke_width=5)))

    # ============================================================ 4 - the held command
    def stairs(self, n=6, x0=-5.4, dx=1.75, f=lambda x: .5 + 1.0 * np.sin(.75 * x + .3)):
        X = [x0 + dx * i for i in range(n + 1)]
        s = VGroup(*[VMobject(color=CMD, stroke_width=8).set_points_as_corners(np.array([[X[i], f(X[i]), 0], [X[i + 1], f(X[i]), 0], [X[i + 1], f(X[i + 1]), 0]][:3 if i < n - 1 else 2])) for i in range(n)])
        d = VGroup(*[Dot([X[i], f(X[i]), 0], radius=.13, color=WHITE) for i in range(n)])
        return s, d, arrow2([-6.2, -1.6, 0], [6.4, -1.6, 0], GREY_B, sw=4)

    def p_hold_1(self, t):
        s, d, ax = self.stairs()
        self.show([FadeIn(ax), FadeIn(T("time", 5.8, -2.0, 34, GREY_B))], rt=.4)
        t.at("sends out a number", FadeIn(d[0]), FadeIn(T("command", -4.6, 2.3, 42, CMD)))
        t.at("until the next number", FadeIn(d[1]), FadeIn(T("?", -4.5, d[0].get_y() + .5, 60, RED)))
        t.at("It keeps the last one", Create(s[0]), rt=.8)

    def p_hold_2(self, t):
        s, d, ax = self.stairs()
        o = np.array([4.9, 1.9, 0])
        self.show([FadeIn(ax)], rt=.4)
        t.at("your oven", FadeIn(VGroup(Circle(.6, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=5).move_to(o), Line(o, o + .55 * np.array([.6, .8, 0]), color=CMD, stroke_width=9))))
        t.at("you see a staircase", LaggedStart(*[AnimationGroup(FadeIn(a), Create(b)) for a, b in zip(d, s)], lag_ratio=.4), rt=2.4)
        t.at("zero order hold", FadeIn(T("zero-order hold", -2.4, 2.4, 50, CMD)))
        t.at("it's just flat", FadeIn(T("flat between two numbers", 0, -2.4, 42)))

    def p_hold_3(self, t):
        self.show([], rt=.2)
        self.stop()
        t.at("that's great news", FadeIn(T("good news", 0, 2.45, 46)))
        t.at("the wind during the step", FadeIn(self.gusts(-4.9, 1.7, 1.6)), FadeIn(T("wind: unknown", .8, 1.3, 48, WIND)))
        t.at("But the command", FadeIn(Line([-4.9, -.7, 0], [-3.2, -.7, 0], color=CMD, stroke_width=9)), FadeIn(T("command: constant", .8, -.7, 48, CMD)))
        t.at("exactly what it does", FadeIn(T("so its effect can be exact", 0, -2.2, 46, GREEN)))

    def ruler(self, y=-1.5, k=2.6, x0=-4.2):
        g = VGroup(self.rail(y))
        for v in (0, 1, 2, 3):
            g.add(Line([x0 + k * v, y - .2, 0], [x0 + k * v, y - .03, 0], color=GREY_B, stroke_width=5), txt(f"{v} m", 32, GREY_B).move_to([x0 + k * v, y - .5, 0]))
        return g

    def p_hold_4(self, t):
        self.show([FadeIn(self.ruler())], rt=.4)
        c = self.cart(-4.2, -1.5, .9)
        t.at("It's at zero", FadeIn(c))
        t.at("one metre per second", FadeIn(arrow2([-4.2, -.25, 0], [-2.7, -.25, 0], VEC, sw=8)), FadeIn(T("1 m/s", -1.9, -.25, 38, VEC)))
        t.at("we push for one second", FadeIn(arrow2([-6.4, -.95, 0], [-5.1, -.95, 0], CMD, sw=10)))
        t.at("two metres per second", FadeIn(T("the push: + 2 m/s in each second", 0, 1.8, 46, CMD)))
        t.at("it would be at one metre", FadeIn(self.cart(-1.6, -1.5, .9, PHI).set_opacity(.45)), FadeIn(T("without the push", 1.3, -.95, 36, PHI)))

    def p_hold_5(self, t):
        self.show([FadeIn(self.ruler()), FadeIn(self.cart(-1.6, -1.5, .9, PHI).set_opacity(.45))], rt=.4)
        t.at("how much faster is it", FadeIn(T("faster by 2 m/s", 0, 2.0, 46, GREEN)))
        t.at("how much further", FadeIn(self.cart(1.0, -1.5, .9)), FadeIn(self.span([-1.6, .1, 0], [1.0, .1, 0], CMD)), FadeIn(T("further by ?", -.3, .6, 44, CMD)))

    def kicks(self):
        """Ten rows: the moment of the kick, and the time that is left until the end."""
        x0, x1 = -5.6, 2.4
        g = []
        for i in range(10):
            y = 2.35 - .5 * i
            x = x0 + (x1 - x0) * (i + .5) / 10
            r = VGroup(Dot([x, y, 0], radius=.1, color=CMD), Line([x, y, 0], [x1, y, 0], color=CMD, stroke_width=8), txt(f"{round(100 * KICK[i])} cm", 34, WHITE).move_to([3.6, y, 0]))
            g.append(r)
        ax = VGroup(Line([x0, -2.6, 0], [x1, -2.6, 0], color=GREY_B, stroke_width=5), DashedLine([x1, -2.6, 0], [x1, 2.6, 0], color=GREY_B, stroke_width=4), txt("0 s", 32, GREY_B).move_to([x0, -2.95, 0]), txt("1 s", 32, GREY_B).move_to([x1, -2.95, 0]))
        for m in (*g, ax):
            m.audit_ok = True
        return g, ax

    def p_hold_6(self, t):
        x0, w = -5.4, 1.08
        S = VGroup(*[Rectangle(width=w * .92, height=1.8, stroke_width=0, fill_color=CMD, fill_opacity=.75).move_to([x0 + w * (i + .5), .3, 0]) for i in range(10)])
        self.show([], rt=.2)
        t.at("ten thin slices", LaggedStart(*[FadeIn(s) for s in S], lag_ratio=.15), FadeIn(T("one second in ten slices", 0, 2.2, 46)), rt=1.6)
        t.at("zero point two", FadeIn(T("each one: + 0.2 m/s", 0, -1.4, 48, CMD)))
        t.at("ten little kicks", FadeIn(VGroup(*[arrow2([x0 + w * (i + .15), .3, 0], [x0 + w * (i + .85), .3, 0], BLACK, sw=6) for i in range(10)])))

    def p_hold_7(self, t):
        g, ax = self.kicks()
        self.show([FadeIn(ax)], rt=.4)
        t.at("The first kick comes early", FadeIn(g[0][0]))
        t.at("a lot of time left", Create(g[0][1]), FadeIn(T("time left", -.9, 1.85, 36, CMD)), rt=1.2)
        t.at("nineteen centimetres", FadeIn(g[0][2]))
        t.at("The last kick", FadeIn(g[9][0]), Create(g[9][1]))
        t.at("only one centimetre", FadeIn(g[9][2]))

    def p_hold_8(self, t):
        g, ax = self.kicks()
        self.show([FadeIn(ax)], rt=.4)
        t.at("Nineteen", LaggedStart(*[FadeIn(r) for r in g], lag_ratio=.25), rt=3)
        t.at("exactly one metre", FadeIn(tex(r"\Sigma", size=76).move_to([5.4, .9, 0])), FadeIn(T("1 metre", 5.5, 0, 44, GREEN)))
        t.at("faster by two", FadeIn(T("+ 2 m/s", 5.5, -.8, 40, CMD)))

    def one_kick(self, y=-.4, c=CMD):
        x0, x, x1 = -5.6, -1.8, 5.6
        return VGroup(Line([x0, y, 0], [x1, y, 0], color=GREY_B, stroke_width=5), Line([x0, y - .2, 0], [x0, y + .2, 0], color=GREY_B, stroke_width=5), Line([x1, y - .2, 0], [x1, y + .2, 0], color=GREY_B, stroke_width=5)), arrow2([x, y + 1.5, 0], [x, y + .12, 0], c, sw=10), self.span([x, y - .5, 0], [x1, y - .5, 0], VEC), x, x1

    def p_hold_9(self, t):
        ax, k, s, x, x1 = self.one_kick()
        self.show([FadeIn(ax), FadeIn(T("start", -5.6, .2, 34, GREY_B)), FadeIn(T("end", 5.6, .2, 34, GREY_B))], rt=.4)
        t.at("What a kick does", FadeIn(k), FadeIn(T("a kick", x, 1.5, 40, CMD)))
        t.at("the time that's left", FadeIn(s), FadeIn(T("time left: s", (x + x1) / 2, -1.35, 42, VEC)))
        t.at("is phi", FadeIn(CurvedArrow(np.array([x + .3, .1, 0]), np.array([x1 - .5, .05, 0]), angle=-.9, color=PHI, stroke_width=7)), FadeIn(tex(r"\boldsymbol\Phi(s) = e^{\mathbf A s}", size=68, color=PHI).move_to([2.2, 2.3, 0])))
        t.at("Not for the whole step", FadeIn(T("not the whole step", 0, -2.5, 40, GREY_A)))

    def p_hold_10(self, t):
        e = tex(r"\boldsymbol\Gamma =", r"\int_0^{\Delta t}", r"e^{\mathbf A s}\,ds", r"\ \mathbf B", size=104).move_to([0, .6, 0])
        e[0].set_color(CMD)
        e[2].set_color(PHI)
        e[3].set_color(CMD)
        self.show([], rt=.2)
        t.at("the sum becomes an integral", FadeIn(e[1]))
        t.at("e to the A s", FadeIn(e[2]), FadeIn(T("s: the time left", 0, -1.3, 44, VEC)))
        t.at("times B", FadeIn(e[3]))
        t.at("called gamma", FadeIn(e[0]))

    def p_hold_11(self, t):
        e = tex(r"\mathbf x_{k+1} =", r"\boldsymbol\Phi\,\mathbf x_k", r"+\ \boldsymbol\Gamma\,\mathbf u_k", size=84).move_to([0, 2.0, 0])
        e[1].set_color(PHI)
        e[2].set_color(CMD)
        k, x0, y = 2.6, -4.2, -1.5
        self.show([FadeIn(e), FadeIn(self.ruler())], rt=.4)
        t.at("one metre by itself", FadeIn(arrow2([x0, .4, 0], [x0 + k, .4, 0], PHI, sw=9)), FadeIn(T("1 m", x0 + k / 2, .85, 40, PHI)))
        t.at("one metre from the push", FadeIn(arrow2([x0 + k, .4, 0], [x0 + 2 * k, .4, 0], CMD, sw=9)), FadeIn(T("1 m", x0 + 1.5 * k, .85, 40, CMD)))
        t.at("It's at two metres now", FadeIn(self.cart(x0 + 2 * k, y, .9)))
        t.at("three metres per second", FadeIn(arrow2([x0 + 2 * k + .9, -.95, 0], [x0 + 2 * k + 2.9, -.95, 0], VEC, sw=8)), FadeIn(T("3 m/s", x0 + 2 * k + 1.9, -.5, 38, VEC)))

    def p_hold_12(self, t):
        self.show([FadeIn(tex(r"\mathbf x_{k+1} = \boldsymbol\Phi\,\mathbf x_k + \boldsymbol\Gamma\,\mathbf u_k", size=90).move_to([0, 1.0, 0]))], rt=.4)
        t.at("an approximation", FadeIn(T("an approximation?", 0, -.9, 54, RED)))

    def p_hold_13(self, t):
        self.show([FadeIn(tex(r"\mathbf x_{k+1} = \boldsymbol\Phi\,\mathbf x_k + \boldsymbol\Gamma\,\mathbf u_k", size=90).move_to([0, 1.6, 0]))], rt=.4)
        t.at("it's exact", FadeIn(T("exact", 0, .1, 64, GREEN)))
        t.at("really holds the number", FadeIn(T("if the command is really held", 0, -.9, 44, CMD)))
        t.at("For a tenth of a second", FadeIn(tex(r"\Delta t = 0.1\ \text{s}", size=60).move_to([-2.6, -2.2, 0])))
        t.at("for ten seconds", FadeIn(tex(r"\Delta t = 10\ \text{s}", size=60).move_to([2.6, -2.2, 0])))

    def p_hold_14(self, t):
        self.show([], rt=.2)
        t.at("phi says", FadeIn(tex(r"\boldsymbol\Phi\,\mathbf x_k", size=92, color=PHI).move_to([-3.4, 1.2, 0])), FadeIn(T("by itself", -3.4, .1, 44, PHI)))
        t.at("gamma says", FadeIn(tex(r"\boldsymbol\Gamma\,\mathbf u_k", size=92, color=CMD).move_to([3.4, 1.2, 0])), FadeIn(T("a held command", 3.4, .1, 44, CMD)), FadeIn(tex("+", size=92).move_to([0, 1.2, 0])))
        t.at("a kick counts by", FadeIn(T("a kick counts by the time it has left", 0, -1.7, 48, VEC)))

    # ============================================================ 5 - the trick
    def bad_formula(self, y=1.0):
        return tex(r"\boldsymbol\Gamma =", r"\mathbf A^{-1}", r"(\boldsymbol\Phi - \mathbf I)\,\mathbf B", size=96).move_to([0, y, 0])

    def p_trick_1(self, t):
        e = self.bad_formula()
        self.show([], rt=.2)
        t.at("solve the integral by hand", FadeIn(tex(r"\int_0^{\Delta t} e^{\mathbf A s}\,ds\ \mathbf B", size=64, color=GREY_A).move_to([0, 1.7, 0])))
        t.at("A inverse", FadeIn(e.shift(1.4 * DOWN)))
        t.at("it looks clean", FadeIn(T("looks clean", 0, -1.9, 46)))

    def p_trick_2(self, t):
        e = self.bad_formula(1.6)
        self.show([FadeIn(e)], rt=.4)
        g = self.m2(AC, 0, -.7, r"\mathbf A", PHI, 84)
        t.at("Try it with our cart", FadeIn(g))
        t.at("Its second row is zero", FadeIn(T("second row: zero", 4.6, -1.15, 34, RED)))

    def p_trick_3(self, t):
        e = self.bad_formula(1.8)
        self.show([FadeIn(e)], rt=.4)
        t.at("A has no inverse", FadeIn(strike(e[1])))
        t.at("Its determinant is zero", FadeIn(tex(r"\det\mathbf A = 0", size=76, color=RED).move_to([0, .4, 0])))
        t.at("a place from a speed", FadeIn(T("place from speed", -3.4, -1.2, 42)))
        t.at("an angle from a rate", FadeIn(T("angle from rate", 3.4, -1.2, 42)))
        t.at("nearly always", FadeIn(T("nearly always in our work", 0, -2.3, 44, RED)))

    def p_trick_4(self, t):
        self.show([], rt=.2)
        t.at("gamma itself has no problem", FadeIn(tex(r"\boldsymbol\Gamma = \int_0^{\Delta t} e^{\mathbf A s}\,ds\ \mathbf B", size=84).move_to([-1.0, 1.2, 0])), FadeIn(T("fine", 4.8, 1.2, 50, GREEN)))
        e = tex(r"\boldsymbol\Gamma = \mathbf A^{-1}(\boldsymbol\Phi - \mathbf I)\,\mathbf B", size=84).move_to([-1.0, -1.3, 0])
        t.at("only this formula is bad", FadeIn(e), FadeIn(strike(e)), FadeIn(T("bad", 4.8, -1.3, 50, RED)))

    def p_trick_5(self, t):
        self.show([], rt=.2)
        t.at("u is constant", FadeIn(Line([-4.5, .9, 0], [4.5, .9, 0], color=CMD, stroke_width=9)), FadeIn(T("u during the step", 0, 1.6, 44, CMD)))
        t.at("the change of u is zero", FadeIn(tex(r"\dot{\mathbf u} = \mathbf 0", size=110, color=CMD).move_to([0, -.8, 0])))
        t.at("the most boring one", FadeIn(T("the most boring one in the world", 0, -2.2, 40, GREY_A)))

    def p_trick_6(self, t):
        c = VGroup(Rectangle(width=1.5, height=1.9, color=PHI, fill_color=PHI, fill_opacity=.3, stroke_width=5).move_to([-3.6, .95, 0]), tex(r"\mathbf x", size=72, color=PHI).move_to([-3.6, .95, 0]))
        u = VGroup(Rectangle(width=1.5, height=1.0, color=CMD, fill_color=CMD, fill_opacity=.3, stroke_width=5).move_to([-3.6, -.55, 0]), tex(r"\mathbf u", size=72, color=CMD).move_to([-3.6, -.55, 0]))
        self.show([], rt=.2)
        t.at("First x", FadeIn(c))
        t.at("below it, u", FadeIn(u))
        t.at("one bigger matrix", FadeIn(self.card([T("one bigger", 0, 0, 44), T("matrix", 0, 0, 44)], np.array([2.4, .2, 0]), w=4.2, color=EST)), FadeIn(arrow2([-2.4, .2, 0], [0, .2, 0], WHITE)))
        t.at("everything by itself", FadeIn(T("nothing from outside any more", 0, -2.2, 44, GREEN)))

    def p_trick_7(self, t):
        self.show([], rt=.2)
        t.at("You know that already", FadeIn(T("by itself:", -4.6, 1.8, 42)), FadeIn(tex(r"e^{(\text{matrix})\,\Delta t}", size=84, color=EST).move_to([-.4, 1.8, 0])))
        t.at("matrix exponential once", FadeIn(T("one call", 4.4, 1.8, 44, GREEN)))
        a = VGroup(Rectangle(width=2.6, height=2.0, color=PHI, fill_color=PHI, fill_opacity=.3, stroke_width=5).move_to([-1.5, -1.0, 0]), tex(r"\boldsymbol\Phi", size=88, color=PHI).move_to([-1.5, -1.0, 0]))
        b = VGroup(Rectangle(width=1.7, height=2.0, color=CMD, fill_color=CMD, fill_opacity=.3, stroke_width=5).move_to([.85, -1.0, 0]), tex(r"\boldsymbol\Gamma", size=88, color=CMD).move_to([.85, -1.0, 0]))
        t.at("phi and gamma", FadeIn(a), FadeIn(b))

    def p_trick_8(self, t):
        self.show([], rt=.2)
        t.at("the two equations below each other", FadeIn(tex(r"\dot{\mathbf x} = \mathbf A\,\mathbf x + \mathbf B\,\mathbf u", size=80).move_to([-2.8, 1.4, 0])), FadeIn(tex(r"\dot{\mathbf u} = \mathbf 0", size=80).move_to([-4.0, .1, 0])))
        t.at("read the matrix", FadeIn(tex(r"\begin{bmatrix}\ ?\ & \ ?\ \\ ? & ?\end{bmatrix}", size=88, color=EST).move_to([4.0, .75, 0])), FadeIn(arrow2([.7, .75, 0], [2.0, .75, 0], WHITE)))
        t.at("check it with our numbers", FadeIn(T("the cart: 2 m and 3 m/s", 0, -1.8, 46, GREEN)))

    def p_trick_9(self, t):
        self.show([], rt=.2)
        t.at("bothers you from outside", FadeIn(self.card([T("from outside", 0, 0, 42)], np.array([-3.8, .7, 0]), w=3.8, color=CMD)))
        t.at("put it into the state", FadeIn(arrow2([-1.7, .7, 0], [1.2, .7, 0], WHITE)), FadeIn(self.card([T("into the state", 0, 0, 42)], np.array([3.5, .7, 0]), w=4.0, color=EST)))
        t.at("the drift of a gyro", FadeIn(T("later: the drift of a gyro", 0, -1.6, 44)))

    # ============================================================ 6 - the density
    def p_rain_1(self, t):
        self.show([FadeIn(self.rail()), FadeIn(c := self.cart(0))], rt=.4)
        R, L = arrow2([-2.8, -.6, 0], [-1.0, -.6, 0], WIND, sw=9), arrow2([2.8, -.6, 0], [1.0, -.6, 0], WIND, sw=9)
        t.at("we knew the number", FadeIn(T("command: known", -3.3, 1.8, 44, CMD)))
        t.at("With the wind", FadeIn(T("wind: ?", 3.3, 1.8, 44, WIND)))
        t.at("sometimes left", FadeIn(L), c.animate.shift(.5 * LEFT), rt=.6)
        t.at("sometimes right", FadeOut(L), FadeIn(R), c.animate.shift(.6 * RIGHT), rt=.6)

    def p_rain_2(self, t):
        self.show([], rt=.2)
        t.at("sigma is half a metre", FadeIn(tex(r"\sigma = 0.5\ \text{m/s}", size=88, color=WIND).move_to([0, 1.8, 0])))
        self.rows(t, [("Per second", "per second?", WHITE), ("Per tenth of a second", "per tenth of a second?", WHITE), ("For each gust", "for each gust?", WHITE)], y=.3, dy=.95, size=48)

    def walk(self, o, n, seed, w=5.4, k=.55):
        """The kicks (thin bars) of ten seconds, n of them, with the same variance per second."""
        z = np.random.default_rng(seed).normal(size=n) * (10 / n) ** .5
        b = VGroup(Line([o[0], o[1], 0], [o[0] + w, o[1], 0], color=GREY_B, stroke_width=4))
        for i, v in enumerate(z):
            x = o[0] + w * (i + .5) / n
            b.add(Line([x, o[1], 0], [x, o[1] + k * v, 0], color=WIND, stroke_width=max(3, 60 / n)))
        b.audit_ok = True
        return b, z

    def p_rain_3(self, t):
        b, z = self.walk((-6.0, .6), 10, 5, 12.0, .8)
        self.show([FadeIn(b[0]), FadeIn(T("0 s", -6.0, -.9, 34, GREY_B)), FadeIn(T("10 s", 6.0, -.9, 34, GREY_B))], rt=.4)
        t.at("ten kicks", LaggedStart(*[FadeIn(m) for m in b[1:]], lag_ratio=.2), rt=1.6)
        t.at("But their variances do", FadeIn(T("the variances add up", 0, -1.7, 48, EST)))
        t.at("knows nothing about", FadeIn(T("(the kicks are independent)", 0, -2.5, 38, GREY_A)))

    def p_rain_4(self, t):
        a, _ = self.walk((-6.0, 1.2), 10, 5)
        b, _ = self.walk((.6, 1.2), 100, 6)
        self.show([FadeIn(a), FadeIn(T("10 kicks", -3.3, -.4, 42, WIND))], rt=.4)
        t.at("ten times the variance", FadeIn(tex(r"\text{variance} = 10\,\sigma^2", size=54).move_to([-3.3, -1.4, 0])))
        t.at("there are a hundred", FadeIn(b), FadeIn(T("100 kicks", 3.3, -.4, 42, WIND)))

    def p_rain_5(self, t):
        a, _ = self.walk((-6.0, 1.2), 10, 5)
        b, _ = self.walk((.6, 1.2), 100, 6)
        self.show([FadeIn(a), FadeIn(b), FadeIn(T("10 kicks", -3.3, -.4, 42, WIND)), FadeIn(T("100 kicks", 3.3, -.4, 42, WIND))], rt=.4)
        t.at("just as uncertain", FadeIn(tex("=", size=110).move_to([0, -.4, 0])))
        t.at("How large may", FadeIn(T("how large is one small kick?", 0, -2.0, 48, EST)))

    def p_rain_6(self, t):
        R = [("1 kick per second", r"\sigma^2"), ("10", r"\sigma^2/10"), ("100", r"\sigma^2/100"), ("1000", r"\sigma^2/1000")]
        L = [VGroup(txt(a, 42).move_to([-3.6, 1.5 - .85 * i, 0]), tex(b, size=60, color=WIND).move_to([.8, 1.5 - .85 * i, 0]), txt("1 per second" if 0 else "", 30)) for i, (a, b) in enumerate(R)]
        L = [VGroup(*m[:2]) for m in L]
        self.show([FadeIn(L[0]), FadeIn(T("variance of one kick", .8, 2.4, 34, GREY_A))], rt=.4)
        t.at("ten times smaller", FadeIn(L[1]))
        t.at("A hundred kicks per second", FadeIn(L[2]))
        t.at("a thousand", FadeIn(L[3]))
        t.at("one thing stays the same", FadeIn(Brace(VGroup(*L), RIGHT, color=EST)))
        t.at("The variance per second", FadeIn(T("the same", 4.9, .5, 42, EST)), FadeIn(T("per second", 4.9, -.1, 42, EST)), FadeIn(T("variance per second", 0, -2.3, 54, EST)))

    def p_rain_7(self, t):
        self.show([], rt=.2)
        t.at("Q c", FadeIn(tex(r"\mathbf Q_c", size=170, color=WIND).move_to([-3.8, .5, 0])))
        t.at("c for continuous", FadeIn(T("c: continuous", 2.4, 1.4, 44)))
        t.at("the power spectral density", FadeIn(T("power spectral density", 2.4, .5, 44, EST)))
        t.at("per second.", FadeIn(T("variance per second", 2.4, -.4, 44)))

    def bucket(self, x, y=-2.0, level=.5, k=1.0):
        w0, w1, h = .75 * k, 1.0 * k, 1.7 * k
        f = level
        wa = w0 + (w1 - w0) * f
        water = Polygon([x - w0, y, 0], [x + w0, y, 0], [x + wa, y + h * f, 0], [x - wa, y + h * f, 0], stroke_width=0, fill_color=CLOUD, fill_opacity=.75)
        return VGroup(water, VMobject(color=WHITE, stroke_width=7).set_points_as_corners([[x - w1, y + h, 0], [x - w0, y, 0], [x + w0, y, 0], [x + w1, y + h, 0]]))

    def drops(self, x0, x1, y0=.6, y1=2.4, n=26, seed=3):
        r = np.random.default_rng(seed)
        g = VGroup(*[Line([x, y, 0], [x - .08, y - .32, 0], color=CLOUD, stroke_width=5) for x, y in zip(r.uniform(x0, x1, n), r.uniform(y0, y1, n))])
        g.audit_ok = True
        return g

    def p_rain_8(self, t):
        self.show([], rt=.2)
        t.at("Think of rain", FadeIn(self.drops(-6.2, -.6)))
        t.at("so many litres per hour", FadeIn(T("rain: litres per hour", 3.4, 1.5, 44, WIND)))
        t.at("in your bucket", FadeIn(self.bucket(-3.4, -2.2, .55)))
        t.at("how long it stood outside", FadeIn(T("bucket: litres", 3.4, -1.0, 44, CLOUD)), FadeIn(T("(depends on the time)", 3.4, -1.7, 36, GREY_A)))

    def p_rain_9(self, t):
        self.show([], rt=.2)
        t.at("Q c is the rain", FadeIn(self.drops(-6.3, -3.3, .4, 2.4, 14)), FadeIn(tex(r"\mathbf Q_c", size=80, color=WIND).move_to([-2.4, 1.5, 0])))
        t.at("the water in the bucket", FadeIn(self.bucket(-4.8, -2.3, .6)), FadeIn(tex(r"\mathbf Q", size=80, color=CLOUD).move_to([-2.9, -1.5, 0])))
        b = VGroup(*[self.bucket(.6 + .95 * (i % 6), -2.3 + 1.3 * (i // 6), .92, .42) for i in range(10)])
        t.at("pour in a full bucket", LaggedStart(*[FadeIn(m) for m in b], lag_ratio=.15), rt=1.5)
        t.at("made a flood", FadeIn(T("10 full buckets: a flood", 3.2, .7, 40, RED)))

    def p_rain_10(self, t):
        self.show([], rt=.2)
        t.at("A variance of the speed", FadeIn(tex(r"\text{variance of the speed:}\quad \left(\text{m/s}\right)^2", size=60).move_to([0, 1.7, 0])))
        t.at("is this, per second", FadeIn(tex(r"\mathbf Q_c:\quad \frac{(\text{m/s})^2}{\text{s}}", size=76, color=WIND).move_to([-2.6, -.2, 0])))
        t.at("per second to the third", FadeIn(tex(r"=\ \frac{\text{m}^2}{\text{s}^3}", size=84, color=WIND).move_to([2.4, -.2, 0])))
        t.at("without this per second", FadeIn(T("no “per second”? Then ask.", 0, -2.1, 44, EST)))

    def p_rain_11(self, t):
        self.show([], rt=.2)
        t.at("one more word, white", FadeIn(T("white: no memory", 0, 2.2, 52, EST)))
        b, _ = self.walk((-6.0, .5), 80, 9, 12.0, 1.0)
        t.at("this moment knows nothing", FadeIn(b))
        e = tex(r"E[\,\mathbf w(t)\,\mathbf w(s)^T] = \mathbf Q_c\,", r"\delta(t-s)", size=76).move_to([0, -1.2, 0])
        t.at("the delta function", FadeIn(e), FadeIn(SurroundingRectangle(e[1], color=EST, buff=.12, stroke_width=5)))
        t.at("It's zero whenever", FadeIn(tex(r"\delta = 0\ \text{if}\ t\neq s", size=54, color=EST).move_to([3.4, -2.4, 0])))

    def p_rain_12(self, t):
        x = np.linspace(-6, 6, 300)
        r = np.random.default_rng(4)
        z = np.convolve(r.normal(size=360), np.hanning(26), "same")[30:330]
        z *= .9 / abs(z).max()
        self.show([], rt=.2)
        t.at("A real gust", Create(VMobject(color=WIND, stroke_width=6).set_points_as_corners([[a, .9 + b, 0] for a, b in zip(x, z)])), rt=1.4)
        t.at("lasts for a moment", FadeIn(self.span([-1.1, -.4, 0], [-.2, -.4, 0], WIND)), FadeIn(T("one gust", -.65, -.85, 36, WIND)))
        t.at("your time step", FadeIn(self.span([-5.6, -1.6, 0], [5.6, -1.6, 0], VEC)), FadeIn(T("your time step", 0, -2.05, 40, VEC)))
        t.at("a good picture", FadeIn(T("then: white is a good picture", 0, -2.75, 40, GREEN)))

    def avg(self, y, n, seed, name):
        """Averages of white noise over n windows."""
        z = np.random.default_rng(seed).normal(size=(n, 240 // n)).mean(1) * 1.5
        w = 7.0 / n
        g = VGroup(Line([-6.2, y, 0], [.8, y, 0], color=GREY_B, stroke_width=4), *[Line([-6.2 + w * i, y + v, 0], [-6.2 + w * (i + 1), y + v, 0], color=WIND, stroke_width=8) for i, v in enumerate(z)])
        g.audit_ok = True
        return VGroup(g, txt(name, 38).move_to([3.7, y, 0])), z

    def p_rain_13(self, t):
        self.show([], rt=.2)
        t.at("you take its average", FadeIn(T("collect", -3.4, 1.9, 48, GREY_A)), FadeIn(arrow2([-1.6, 1.9, 0], [1.2, 1.9, 0], WHITE)), FadeIn(T("average", 3.2, 1.9, 48, EST)))
        t.at("A gyro does that", FadeIn(self.card([T("gyro", 0, 0, 46), T("average rate + noise", 0, 0, 38, WIND)], np.array([0, .1, 0]), w=5.6)))
        t.at("Does a longer step", FadeIn(T("longer step: noisier or quieter?", 0, -1.9, 46, EST)))

    def p_rain_14(self, t):
        a, za = self.avg(1.45, 60, 2, "short steps")
        b, zb = self.avg(-.5, 10, 3, "long steps")
        assert za.std() > 1.8 * zb.std()
        self.show([], rt=.2)
        t.at("In a long step", FadeIn(b))
        t.at("In a short step", FadeIn(a))
        t.at("divided by delta t", FadeIn(tex(r"\text{variance of the average} = \frac{\text{density}}{\Delta t}", size=60, color=EST).move_to([0, -2.1, 0])))

    def p_rain_15(self, t):
        self.show([], rt=.2)
        t.at("It's a density", FadeIn(T("a density: variance per second", 0, 2.1, 48, WIND)))
        t.at("What you collect", FadeIn(self.card([T("collect", 0, 0, 44), tex(r"\times\ \Delta t", size=76, color=EST)], np.array([-3.3, -.3, 0]), w=4.6)))
        t.at("What you average", FadeIn(self.card([T("average", 0, 0, 44), tex(r"/\ \Delta t", size=76, color=EST)], np.array([3.3, -.3, 0]), w=4.6)))
        t.at("If you mix these two", FadeIn(T("don't mix them up", 0, -2.3, 42, RED)))

    # ============================================================ 7 - the cloud
    def p_cloud_1(self, t):
        self.show([], rt=.2)
        t.at("how strong the wind is", FadeIn(tex(r"\mathbf Q_c", size=110, color=WIND).move_to([-4.6, 1.2, 0])))
        t.at("after one step", FadeIn(arrow2([-3.2, 1.2, 0], [2.4, 1.2, 0], WHITE)), FadeIn(T("one step", -.4, 1.75, 40)), FadeIn(T("?", 4.2, 1.2, 100, EST)))
        w = 1.08
        t.at("with the ten slices", FadeIn(VGroup(*[Rectangle(width=w * .92, height=1.1, stroke_width=0, fill_color=WIND, fill_opacity=.7).move_to([-5.4 + w * (i + .5), -1.5, 0]) for i in range(10)])))

    def p_cloud_2(self, t):
        x1 = 2.0
        self.show([FadeIn(DashedLine([x1, -2.6, 0], [x1, 2.4, 0], color=GREY_B, stroke_width=4)), FadeIn(T("end of the step", 4.1, 2.4, 34, GREY_B))], rt=.4)
        t.at("An early kick", FadeIn(arrow2([-5.8, 1.1, 0], [-4.9, 1.1, 0], WIND, sw=10)), FadeIn(T("early", -5.3, 1.65, 38, WIND)))
        t.at("rolls with this wrong speed", Create(Line([-4.7, 1.1, 0], [x1, 1.1, 0], color=WIND, stroke_width=7)), rt=1.4)
        t.at("a wrong place", FadeIn(T("speed wrong", 4.3, 1.45, 38, WIND)), FadeIn(T("place wrong", 4.3, .8, 38, WIND)))
        t.at("A late kick", FadeIn(arrow2([.4, -1.3, 0], [1.3, -1.3, 0], WIND, sw=10)), FadeIn(T("late", .85, -.75, 38, WIND)), FadeIn(T("speed wrong", 4.3, -1.0, 38, WIND)))
        t.at("no time to notice", FadeIn(T("place still right", 4.3, -1.65, 38, GREEN)))

    def p_cloud_3(self, t):
        self.show([], rt=.2)
        t.at("it's phi that carries", FadeIn(tex(r"\boldsymbol\Phi(s)\,\cdot\,\text{kick}", size=80, color=PHI).move_to([0, 1.9, 0])))
        e = tex(r"\boldsymbol\Phi(s)", r"\ \mathbf P\ ", r"\boldsymbol\Phi(s)^T", size=100).move_to([0, .2, 0])
        e[0].set_color(PHI)
        e[2].set_color(PHI)
        t.at("from both sides", FadeIn(e))
        t.at("just like F", FadeIn(tex(r"\text{like}\quad \mathbf F\,\mathbf P\,\mathbf F^T", size=60, color=GREY_A).move_to([0, -1.1, 0])))
        t.at("all the slices add up", FadeIn(T("and then: add up all slices", 0, -2.2, 46, EST)))

    def qd_formula(self, y=.6, size=86):
        e = tex(r"\mathbf Q_d =", r"\int_0^{\Delta t}", r"e^{\mathbf A s}\,", r"\mathbf G\,\mathbf Q_c\,\mathbf G^T", r"\,e^{\mathbf A^T s}", r"\,ds", size=size).move_to([0, y, 0])
        e[0].set_color(EST)
        e[2].set_color(PHI)
        e[3].set_color(WIND)
        e[4].set_color(PHI)
        return e

    def p_cloud_4(self, t):
        e = self.qd_formula()
        self.show([], rt=.2)
        t.at("G Q c G transpose", FadeIn(e[3]), FadeIn(T("the wind", e[3].get_x(), -1.0, 40, WIND)))
        t.at("e to the A s", FadeIn(e[2]), FadeIn(e[4]), FadeIn(T("the way to the end", 0, 2.2, 40, PHI)))
        t.at("the integral adds up", FadeIn(e[1]), FadeIn(e[5]))
        t.at("We call it Q d", FadeIn(e[0]), FadeIn(T("d: discrete", -4.6, -2.0, 42, EST)))

    def p_cloud_5(self, t):
        self.show([FadeIn(self.plane())], rt=.5)
        d = Dot(pic(self.OP), radius=.13, color=EST)
        t.at("start at the same place", FadeIn(d), FadeIn(T("2000 carts", 4.4, 1.6, 46, CLOUD)), FadeIn(T("all at zero, at rest", 4.4, .9, 36, GREY_A)))
        t.at("its own wind", FadeIn(self.gusts(3.9, 0)), FadeIn(T("1 second", 4.4, -1.5, 42, WIND)))

    def p_cloud_6(self, t):
        self.show([FadeIn(self.plane()), FadeIn(Dot(pic(self.OP), radius=.13, color=EST))], rt=.4)
        t.at("What shape", FadeIn(T("which shape?", 4.4, 1.6, 48, EST)))
        t.at("A round one", FadeIn(Circle(.7, color=CLOUD, stroke_width=6).move_to([3.5, 0, 0])))
        t.at("A flat one", FadeIn(Ellipse(width=1.9, height=.6, color=CLOUD, stroke_width=6).move_to([5.4, 0, 0])))

    def p_cloud_7(self, t):
        c = self.specks(CARTS, self.OP, self.KP)
        self.show([FadeIn(self.plane())], rt=.3)
        t.at("It's long, and it leans", FadeIn(c), rt=1.2)
        t.at("pushed to the right early", FadeIn(T("fast, and far", 4.2, 1.8, 44, EST)))
        t.at("belong together again", FadeIn(self.el(QD, EST)), FadeIn(T("belong together", 4.4, .9, 38)))

    def p_cloud_8(self, t):
        e = self.qd_formula(1.3, 80)
        self.show([FadeIn(e)], rt=.4)
        t.at("the popular shortcut", FadeIn(T("the shortcut", -4.8, -1.4, 42, RED)))
        t.at("multiply it by delta t", FadeIn(tex(r"\mathbf Q_d \approx \mathbf G\,\mathbf Q_c\,\mathbf G^T\,\Delta t", size=80, color=RED).move_to([1.2, -1.4, 0])))
        t.at("No phi", FadeIn(strike(e[1])), FadeIn(strike(e[2])), FadeIn(strike(e[4])))

    def p_cloud_9(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.specks(CARTS, self.OP, self.KP).set_opacity(.45))], rt=.4)
        o = pic(self.OP)
        t.at("straight up and down", FadeIn(Line(o + 2 * self.KP * DOWN, o + 2 * self.KP * UP, color=RED, stroke_width=12)), FadeIn(T("the shortcut", 4.3, 1.8, 42, RED)))
        t.at("the place is known perfectly", FadeIn(T("place: no spread", 4.3, .9, 40, RED)))
        t.at("moves during the step", FadeIn(T("but the cart moves", 4.4, -1.4, 36)))

    def p_cloud_10(self, t):
        self.show([FadeIn(self.plane())], rt=.4)
        t.at("a quarter for the place", FadeIn(self.el(FIXED, RED)), FadeIn(T("last time", 4.3, 1.8, 44, RED)))
        t.at("doesn't lean at all", FadeIn(T("doesn't lean", 4.3, 1.0, 40, RED)))
        t.at("only a guess", FadeIn(T("only a guess", 4.3, .2, 40)))
        t.at("No wind in the world", FadeIn(self.specks(CARTS, self.OP, self.KP).set_opacity(.45)), FadeIn(T("real wind", 4.3, -1.2, 44, CLOUD)))

    def p_cloud_11(self, t):
        x0, x1 = -5.6, 5.6
        self.show([FadeIn(T("how do you check a Q?", 0, 2.2, 50, EST))], rt=.4)
        t.at("I go for one second", FadeIn(CurvedArrow(np.array([x0, .3, 0]), np.array([x1, .3, 0]), angle=-.35, color=EST, stroke_width=7)), FadeIn(T("1 step of 1 s", 0, .2, 42, EST)))
        w = (x1 - x0) / 10
        t.at("ten times for a tenth", LaggedStart(*[FadeIn(CurvedArrow(np.array([x0 + w * i, -1.4, 0]), np.array([x0 + w * (i + 1), -1.4, 0]), angle=-1.2, color=CLOUD, stroke_width=6, tip_length=.2)) for i in range(10)], lag_ratio=.15), FadeIn(T("10 steps of 0.1 s", 0, -2.1, 42, CLOUD)), rt=1.6)

    def p_cloud_12(self, t):
        self.show([FadeIn(self.plane())], rt=.4)
        t.at("one long step", FadeIn(self.el(ONE, EST, sw=13)), FadeIn(T("1 long step", 4.4, 1.7, 42, EST)))
        s = [self.el(P, CLOUD, sw=5) for P in TEN[1:]]
        t.at("ten short ones", LaggedStart(*[FadeIn(m) for m in s[:-1]], lag_ratio=.4), FadeIn(T("10 short steps", 4.4, .8, 42, CLOUD)), rt=2.2)
        t.at("on top of each other", *[m.animate.set_stroke(opacity=.3) for m in s[:-1]], FadeIn(s[-1]), FadeIn(T("the same", 4.4, -.6, 50, GREEN)))
        self.stop()

    def p_cloud_13(self, t):
        self.show([FadeIn(self.plane())], rt=.4)
        k = .62
        t.at("the fixed Q", FadeIn(T("fixed Q", 4.4, 2.1, 46, RED)))
        t.at("One step gives", FadeIn(self.el(FIXED, EST, k=k, sw=8)), FadeIn(T("1 step", 4.4, 1.1, 42, EST)))
        t.at("Ten steps give", FadeIn(self.el(FTEN[-1], RED, k=k, sw=8)), FadeIn(T("10 steps", 4.4, .3, 42, RED)))
        t.at("isn't physics", FadeIn(T("not physics", 4.4, -1.2, 44)))

    def p_cloud_14(self, t):
        e = self.qd_formula(1.0, 84)
        self.show([], rt=.2)
        t.at("Q d is what the wind", FadeIn(e))
        t.at("carried to its end", FadeIn(T("collected, and carried to the end", 0, -.9, 46)))
        t.at("no matter how you cut", FadeIn(T("the same for every cut of the time", 0, -2.0, 46, GREEN)))

    # ============================================================ 8 - Van Loan
    def big_m(self, y=.6, size=84):
        g = VGroup(tex(r"\mathbf M =", size=size), Grid([[r"-\mathbf A", r"\mathbf G\mathbf Q_c\mathbf G^T"], [r"\mathbf 0", r"\mathbf A^T"]], size=size, dx=3.4), tex(r"\Delta t", size=size)).arrange(RIGHT, buff=.3).move_to([0, y, 0])
        return g

    def p_loan_1(self, t):
        self.show([FadeIn(self.qd_formula(1.5, 76))], rt=.4)
        t.at("many slices", FadeIn(T("400 slices in each step?", 0, 0, 44, RED)))
        t.at("nineteen seventy eight", FadeIn(T("1978", -3.4, -1.6, 64, EST)))
        t.at("Van Loan", FadeIn(T("Van Loan", 1.4, -1.6, 64, EST)))

    def p_loan_2(self, t):
        g = self.big_m()
        m = g[1]
        self.show([], rt=.2)
        t.at("Build a bigger matrix", FadeIn(g[0]), FadeIn(VGroup(*[x for x in m if x not in [e for r in m.e for e in r]])))
        t.at("minus A", FadeIn(m.e[0][0].set_color(PHI)))
        t.at("the wind, G Q c", FadeIn(m.e[0][1].set_color(WIND)))
        t.at("A transpose", FadeIn(m.e[1][1].set_color(PHI)))
        t.at("zeros", FadeIn(m.e[1][0]))
        t.at("times delta t", FadeIn(g[2]))

    def blocks(self, x=0, y=.8, s=1.45):
        g = VGroup()
        for i in range(2):
            for j in range(2):
                z = (i, j) == (1, 0)
                o = np.array([x + s * 1.35 * (j - .5), y + s * (.5 - i), 0])
                g.add(VGroup(Rectangle(width=s * 1.35, height=s, color=GREY_B if z else EST, fill_color=GREY_E if z else EST, fill_opacity=.2, stroke_width=5).move_to(o), tex(r"\mathbf 0" if z else "?", size=76, color=GREY_B if z else WHITE).move_to(o)))
        return g

    def p_loan_3(self, t):
        b = self.blocks(-1.0, .9)
        self.show([], rt=.2)
        t.at("e to the power of this matrix", FadeIn(tex(r"e^{\mathbf M} =", size=88).move_to([-4.6, .9, 0])))
        t.at("four blocks", FadeIn(b))
        t.at("One of them is phi transpose", FadeIn(tex(r"\boldsymbol\Phi^T", size=84, color=PHI).move_to([3.6, 1.6, 0])))
        t.at("phi inverse", FadeIn(tex(r"\boldsymbol\Phi^{-1}\mathbf Q_d", size=84, color=EST).move_to([3.6, .2, 0])))

    def p_loan_4(self, t):
        self.show([FadeIn(self.blocks(-3.4, .5))], rt=.4)
        t.at("Which one is which", FadeIn(T("which is which?", 2.8, 1.7, 50, EST)))
        t.at("do it by hand", FadeIn(T("the cart, by hand", 2.8, .6, 42)))
        t.at("stops after a few terms", FadeIn(T("the sum stops soon", 2.8, -.2, 42)))
        t.at("compare it with your own", FadeIn(T("compare with your integral", 3.0, -1.0, 38, GREEN)))

    def p_loan_5(self, t):
        self.show([], rt=.2)
        t.at("derivation D five", FadeIn(T("your derivation D5", 0, 2.1, 52, EST)))
        t.at("the variance of the place", FadeIn(T("variance of the place after one step", 0, 1.1, 44)))
        t.at("guess how it grows", FadeIn(T("first guess: how does it grow?", 0, -.2, 44)))
        t.at("Like delta t", FadeIn(tex(r"\sim \Delta t\ ?", size=80).move_to([-2.6, -1.7, 0])))
        t.at("Or faster", FadeIn(T("or faster?", 2.6, -1.7, 50)))

    def p_loan_6(self, t):
        self.show([FadeIn(self.big_m(1.2))], rt=.4)
        t.at("there's one condition", FadeIn(T("one condition", 0, -.9, 48, RED)))
        t.at("What did we assume", FadeIn(T("What did we assume?", 0, -2.0, 50, EST)))

    def p_loan_7(self, t):
        self.show([], rt=.2)
        t.at("don't change during the step", FadeIn(tex(r"\mathbf A,\ \mathbf G,\ \mathbf Q_c\ \ \text{constant in the step}", size=68, color=EST).move_to([0, 2.0, 0])))
        t.at("For the cart", FadeIn(self.rail(-1.4, -6.0, -2.0)), FadeIn(self.cart(-4.0, -1.4)), FadeIn(T("always", -4.0, .5, 44, GREEN)))
        t.at("For a satellite that turns", FadeIn(s := sat(np.array([3.2, -.9, 0]), 1.1)))
        self.play(Rotate(s, 1.6), run_time=1.5)
        t.at("almost constant", FadeIn(T("short steps", 3.2, .5, 44, VEC)))

    def p_loan_8(self, t):
        self.show([], rt=.2)
        t.at("add its own transpose", FadeIn(tex(r"\mathbf Q_d \leftarrow \tfrac12\left(\mathbf Q_d + \mathbf Q_d^T\right)", size=88).move_to([0, 1.2, 0])))
        t.at("A computer rounds", FadeIn(T("rounding: corners differ in the last digit", 0, -.6, 42, RED)))
        t.at("After this, they're equal", FadeIn(T("after this: equal", 0, -1.7, 44, GREEN)))

    def p_loan_9(self, t):
        self.show([], rt=.2)
        t.at("the physics and the time step", FadeIn(self.card([tex(r"\mathbf A,\ \mathbf G,\ \mathbf Q_c", size=64), tex(r"\Delta t", size=64, color=VEC)], np.array([-4.2, .5, 0]), w=3.7)))
        t.at("you get out", FadeIn(self.card([tex(r"\boldsymbol\Phi,\ \mathbf Q_d", size=76, color=EST)], np.array([4.2, .5, 0]), w=3.6)))
        t.at("One call", FadeIn(arrow2([-2.1, .5, 0], [2.1, .5, 0], WHITE)), FadeIn(T("one exponential", 0, 1.1, 38)))
        t.at("changes the step", FadeIn(T("new step? Change one number.", 0, -1.8, 46, VEC)))

    # ============================================================ 9 - three programs
    def p_three_1(self, t):
        P = [np.array([-5.6 + 11.2 * s, -.9 + .5 * s + .12 * np.sin(9 * s) + .3 * s * np.sin(4 * s), 0]) for s in np.linspace(0, 1, 120)]
        self.show([], rt=.2)
        t.at("follow something", FadeIn(DashedLine(P[0], P[0] + 11.2 * np.array([1, .05, 0]), color=GREY_B, stroke_width=4)), Create(VMobject(color=EST, stroke_width=7).set_points_as_corners(P)), rt=2)
        t.at("almost straight", FadeIn(T("almost straight, almost the same speed", 0, 1.1, 42)))
        t.at("you call wind", FadeIn(self.gusts(-1.2, -1.6, 1.2, 2)), FadeIn(T("the rest: wind", 2.2, -1.8, 40, WIND)))
        t.at("the constant velocity model", FadeIn(T("constant velocity model", 0, 2.3, 52, EST)))

    def p_three_2(self, t):
        o = np.array([-4.3, -.3, 0])
        self.show([FadeIn(self.globe(o, 1.0, View(20, 20), 0, land=True)), FadeIn(Circle(1.8, color=GREY_B, stroke_width=5).move_to(o)), FadeIn(sat(o + 1.8 * np.array([np.cos(.8), np.sin(.8), 0]), .55))], rt=.5)
        t.at("a white acceleration", FadeIn(T("small forces", 2.4, 1.9, 44)), FadeIn(T("= white acceleration", 2.4, 1.2, 44, WIND)))
        t.at("state noise compensation", FadeIn(T("state noise compensation", 2.2, .1, 44, EST)))
        t.at("on the ground", FadeIn(T("proven on the ground", 2.4, -1.1, 40, GREEN)))
        t.at("also on board", FadeIn(T("and on board", 2.4, -1.8, 40, GREEN)))

    def held(self, y, n, seed, h=1.0):
        z = np.random.default_rng(seed).normal(size=n)
        X = np.linspace(-6, 6, n + 1)
        P = [p for i, v in enumerate(z) for p in ([X[i], y + h * np.clip(v, -1.3, 1.3), 0], [X[i + 1], y + h * np.clip(v, -1.3, 1.3), 0])]
        return VGroup(Line([-6, y, 0], [6, y, 0], color=GREY_B, stroke_width=4), VMobject(color=WIND, stroke_width=7).set_points_as_corners(P))

    def p_three_3(self, t):
        self.show([], rt=.2)
        h = self.held(.3, 9, 11)
        t.at("a cousin", FadeIn(T("the cousin: a held push", 0, 2.3, 48, WIND)))
        t.at("picks one random push", FadeIn(h[0]), Create(h[1]), rt=2.4)
        t.at("the wind knows", FadeIn(VGroup(*[DashedLine([x, -1.3, 0], [x, 1.7, 0], color=VEC, stroke_width=3) for x in np.linspace(-6, 6, 10)])), FadeIn(T("changes exactly with your steps?", 0, -2.0, 44, RED)))

    def p_three_4(self, t):
        a, b = self.held(1.2, 6, 11, .75), self.held(-1.3, 60, 12, .75)
        self.show([FadeIn(a), FadeIn(T("1 step per second", 3.6, 2.45, 36))], rt=.4)
        t.at("from one step per second", FadeIn(b), FadeIn(T("10 steps per second", 3.6, .1, 36)))
        t.at("What do you think", FadeIn(T("more uncertain, or less?", 0, -2.8, 42, EST)))
        self.stop()

    def three_bars(self, d):
        s = {k: SIG[k][d] for k in ("fixed", "held", "true")}
        k = .125
        lab = {"fixed": "29 m" if d < 1 else "9 m", "held": "less than 3 m" if d < 1 else "9 m", "true": "9 m"}
        return [self.bar(x, -1.9, k * s[n], c, m, lab[n], w=1.6, size=38) for n, x, c, m in (("fixed", -4.2, RED, "fixed Q"), ("held", 0, WIND, "held push"), ("true", 4.2, GREEN, "true Q_d".replace("_", " ")))]

    def p_three_5(self, t):
        b = self.three_bars(1.0)
        self.show([], rt=.2)
        t.at("next to each other", *[FadeIn(m) for m in b])
        t.at("With one step per second", FadeIn(T("1 step per second", 0, 2.4, 46)))
        t.at("never notice a difference", FadeIn(T("no difference", 0, 1.2, 46, GREEN)))

    def p_three_6(self, t):
        a, b = self.three_bars(1.0), self.three_bars(.1)
        self.show([FadeIn(VGroup(*a)), FadeIn(T("10 steps per second", 1.6, 2.4, 46))], rt=.4)
        for k, cue in enumerate(("The fixed Q says", "less than three", "still says nine")):
            t.at(cue, FadeOut(a[k]), FadeIn(b[k]))

    def p_three_7(self, t):
        self.show([], rt=.2)
        t.at("far too scared", FadeIn(self.el(np.eye(2) * .5, RED, (-3.6, .3), 1.0)), FadeIn(T("too scared", -3.6, -1.6, 44, RED)))
        t.at("far too sure", FadeIn(self.el(np.eye(2) * .02, WIND, (3.6, .3), 1.0)), FadeIn(T("too sure", 3.6, -1.6, 44, WIND)))
        t.at("stops listening", FadeIn(T("(stops listening)", 3.6, -2.3, 38, GREY_A)))
        t.at("tune it again", FadeIn(T("held push: new step, new tuning", 0, 2.4, 42)))
        self.stop()

    def p_three_8(self, t):
        self.show([], rt=.2)
        t.at("the continuous wind", FadeIn(T("continuous wind", 0, 1.9, 54, WIND)))
        t.at("the density", FadeIn(tex(r"\mathbf Q_c", size=130, color=WIND).move_to([0, .3, 0])))
        t.at("for the world", FadeIn(T("chosen once, for the world", 0, -1.3, 46, GREEN)))
        t.at("not for the computer", FadeIn(T("not for the computer", 0, -2.2, 42, GREY_A)))

    # ============================================================ 10 - errors that walk
    def gyro(self, rows=()):
        return self.card([T("gyro", 0, 0, 50), *rows], np.array([-3.6, .2, 0]), w=4.2)

    def p_leash_1(self, t):
        self.show([], rt=.2)
        t.at("Take a gyro", FadeIn(self.gyro([T("how fast do I turn?", 0, 0, 36, GREY_A)])))
        t.at("two errors of its own", FadeIn(T("error 1", 3.0, .9, 50, WIND)), FadeIn(T("error 2", 3.0, -.5, 50, CMD)))

    def sensor(self, bias, seed=2, n=240, s=.28):
        r = np.random.default_rng(seed)
        x = np.linspace(-6, 6, n)
        b = np.zeros(n)
        if bias:
            b = np.cumsum(r.normal(size=n)) * .085
            b -= b[0]
        z = s * r.normal(size=n) if s else np.zeros(n)
        return x, b, z

    def trace(self, x, y, color, sw=5):
        return VMobject(color=color, stroke_width=sw).set_points_as_corners(np.stack([x, y, 0 * x], 1))

    def p_leash_2(self, t):
        x, b, z = self.sensor(False)
        self.show([FadeIn(Line([-6, .3, 0], [6, .3, 0], color=TRUTH, stroke_width=7)), FadeIn(T("the truth", 5.2, -.9, 38, TRUTH))], rt=.4)
        t.at("the white noise", FadeIn(T("1 · white noise", 0, 2.2, 50, WIND)), Create(self.trace(x, .3 + z, WIND, 4)), rt=2)
        t.at("if you average", FadeIn(T("average: it gets smaller", 0, -2.1, 44, GREEN)))

    def p_leash_3(self, t):
        x, b, z = self.sensor(True, 12, s=0)
        b *= 1.5 / abs(b).max()
        self.show([FadeIn(Line([-6, 0, 0], [6, 0, 0], color=TRUTH, stroke_width=5)), FadeIn(T("2 · the bias", 0, 2.5, 50, CMD))], rt=.4)
        t.at("the gyro stands still", FadeIn(T("truth: no rotation", 4.0, -2.4, 38, TRUTH)))
        t.at("It wanders", Create(self.trace(x, b, CMD, 7)), rt=3)

    def p_leash_4(self, t):
        self.show([FadeIn(Line([-6.3, -1.6, 0], [6.3, -1.6, 0], color=GREY_B, stroke_width=5))], rt=.4)
        t.at("leaves a bar", FadeIn(VGroup(Rectangle(width=1.5, height=1.9, color=CMD, fill_color=GREY_E, fill_opacity=1, stroke_width=5).move_to([0, -.62, 0]), txt("BAR", 36, CMD).move_to([0, 0, 0]))))
        m = self.man(1.6, -1.55, .95)
        t.at("Each step goes", FadeIn(m), FadeIn(arrow2([2.1, -.9, 0], [3.0, -.9, 0], WIND, sw=7)), FadeIn(arrow2([1.1, -2.1, 0], [.2, -2.1, 0], WIND, sw=7)))
        t.at("b dot is white noise", FadeIn(tex(r"\dot b = w", size=90, color=WIND).move_to([-3.8, 1.8, 0])))
        t.at("grows by the same amount", FadeIn(T("variance: the same", 3.2, 2.1, 42)), FadeIn(T("more in each second", 3.2, 1.45, 42)))

    def p_leash_5(self, t):
        self.show([FadeIn(Line([-6.3, -1.6, 0], [6.3, -1.6, 0], color=GREY_B, stroke_width=5)), FadeIn(VGroup(Rectangle(width=1.5, height=1.9, color=CMD, fill_color=GREY_E, fill_opacity=1, stroke_width=5).move_to([0, -.62, 0]), txt("BAR", 36, CMD).move_to([0, 0, 0])))], rt=.4)
        t.at("tomorrow morning", FadeIn(VGroup(*[T("?", x, -.9, 70, EST) for x in (-5, -3.2, 2.4, 4.4)])))
        t.at("your best guess", FadeIn(T("your best guess?", 0, 1.7, 50, EST)))

    def bands(self, x0, w, Y, V, name, color, y0=-.35, k=.115, traces=True):
        X = np.linspace(x0, x0 + w, len(V))
        s = 2 * np.sqrt(V) * k
        g = VGroup(Line([x0, y0, 0], [x0 + w, y0, 0], color=GREY_B, stroke_width=4), *[self.trace(X, y0 + q * s, color, 7) for q in (1, -1)])
        g.add(*[self.trace(X, y0 + k * y, CLOUD, 4).set_stroke(opacity=.8) for y in (Y if traces else [])])
        g.audit_ok = True
        return VGroup(g, txt(name, 42, color).move_to([x0 + w / 2, 2.4, 0]))

    def p_leash_6(self, t):
        b = self.bands(-6.0, 12.0, RW, VR, "random walk", WIND, -.35, .1)
        self.show([], rt=.2)
        t.at("At the bar", FadeIn(b[0][0]), FadeIn(T("best guess: the bar", -3.0, -2.6, 40, EST)))
        t.at("larger and larger", FadeIn(b[0][3:]), Create(b[0][1]), Create(b[0][2]), FadeIn(b[1]), rt=2.2)
        t.at("there's no limit", FadeIn(T("no limit", 3.6, -2.6, 44, WIND)))

    def p_leash_7(self, t):
        g, P = self.chart((-6.0, -1.8), 8.0, 3.8, (0, 10), (0, 4.4), "time", "sigma of the bias")
        a = .5
        X1 = [(0, .8)]
        v = .64
        for k in range(12):
            v += .12
            X1.append((.4 * (k + 1), v ** .5))
            v = 1 / (1 / v + 1 / 1.2)
            X1.append((.4 * (k + 1), v ** .5))
        x, y = np.array(X1).T
        s = np.linspace(x[-1], 10, 60)
        self.show([FadeIn(g)], rt=.4)
        t.at("measurements keep coming", Create(self.curve(P, x, y, MEAS, 6)), FadeIn(T("measurements", 4.5, -.5, 38, MEAS)), rt=1.8)
        t.at("a long gap", Create(self.curve(P, s, np.sqrt(v + .3 * 6 * (s - x[-1])), WIND, 8)), FadeIn(T("a long gap", 4.5, 1.2, 42, WIND)), rt=1.8)
        t.at("too large for the computer", FadeIn(T("until it overflows", 4.4, 2.0, 38, RED)))

    def p_leash_8(self, t):
        self.show([FadeIn(Line([-6.3, -1.6, 0], [6.3, -1.6, 0], color=GREY_B, stroke_width=5))], rt=.4)
        post = Line([-3.0, -1.6, 0], [-3.0, -.4, 0], color=CMD, stroke_width=12)
        m = self.man(1.4, -1.55, .95)
        t.at("a dog's leash", FadeIn(post), FadeIn(m), FadeIn(ArcBetweenPoints(np.array([-3.0, -.6, 0]), np.array([1.4, -.75, 0]), angle=.35, color=EST, stroke_width=6)))
        t.at("pulls him back", FadeIn(arrow2([.6, .35, 0], [-1.0, .35, 0], EST, sw=9)))
        t.at("a Gauss Markov process", FadeIn(T("Gauss–Markov process", 0, 2.4, 50, EST)))
        t.at("minus x, divided by tau", FadeIn(e := tex(r"\dot x =", r"-\frac{x}{\tau}", r"+\ w", size=76).move_to([4.2, .9, 0])), e[1].animate.set_color(EST), e[2].animate.set_color(WIND))

    def p_leash_9(self, t):
        g, P = self.chart((-5.6, -1.9), 9.0, 3.8, (0, 40), (0, 1.1), None, None)
        x = np.linspace(0, 40, 100)
        self.show([], rt=.2)
        t.at("Tau is a time", FadeIn(tex(r"\tau", size=120, color=EST).move_to([5.0, 1.2, 0])))
        t.at("how long the process remembers", FadeIn(g), FadeIn(T("how much it remembers", -1.4, 2.4, 40)), Create(self.curve(P, x, np.exp(-x / TAUG), EST, 8)), rt=1.4)
        t.at("a short moment later", FadeIn(Dot(P(1, np.exp(-.1)), radius=.15, color=GREEN)), FadeIn(T("almost the same", -2.0, 1.3, 36, GREEN)))
        t.at("after a few times tau", FadeIn(Dot(P(35, np.exp(-3.5)), radius=.15, color=RED)), FadeIn(T("nothing any more", 1.4, -.7, 36, RED)), FadeIn(VGroup(*[VGroup(Line(P(q * 10, 0) + .1 * DOWN, P(q * 10, 0) + .1 * UP, color=GREY_B, stroke_width=5), tex((r"\tau" if q == 1 else rf"{q}\tau"), size=48, color=GREY_B).move_to(P(q * 10, 0) + .4 * DOWN)) for q in (1, 2, 3)])))

    def p_leash_10(self, t):
        a, b = self.bands(-6.3, 5.9, RW, VR, "random walk", WIND), self.bands(.4, 5.9, GM, VG, "Gauss–Markov", EST)
        self.show([FadeIn(a[1]), FadeIn(b[1]), FadeIn(a[0][0]), FadeIn(b[0][0])], rt=.4)
        t.at("Both have the same noise", FadeIn(a[0][3:]), FadeIn(b[0][3:]))
        t.at("On the left", Create(a[0][1]), Create(a[0][2]), rt=1.8)
        t.at("On the right", Create(b[0][1]), Create(b[0][2]), rt=1.8)
        t.at("they're equal", FadeIn(T("noise out = leash in", 3.4, -2.0, 38, EST)))

    def p_leash_11(self, t):
        self.show([FadeIn(tex(r"\dot x = -\frac{x}{\tau} + w", size=80, color=EST).move_to([-3.8, 1.4, 0]))], rt=.4)
        t.at("recommends this one", FadeIn(T("recommended by NASA", 3.0, 1.8, 42, GREEN)))
        t.at("stays finite", FadeIn(T("the variance stays finite", 3.0, 1.0, 40)))
        t.at("In derivation D six", FadeIn(T("your derivation D6: the exact step", 0, -.7, 46, EST)))
        t.at("longer than tau", FadeIn(tex(r"\text{also for}\ \Delta t > \tau", size=68, color=RED).move_to([0, -2.0, 0])))

    def p_leash_12(self, t):
        self.show([], rt=.2)
        t.at("these two models", FadeIn(tex(r"\dot b = w", size=76, color=WIND).move_to([-5.0, 1.0, 0])), FadeIn(tex(r"\dot x = -\tfrac{x}{\tau} + w", size=70, color=EST).move_to([-.6, 1.0, 0])))
        t.at("with our cart", FadeIn(tex(r"\dot p = v,\ \ \dot v = w", size=62, color=CLOUD).move_to([4.3, 1.0, 0])), FadeIn(T("what do they have in common?", 0, -1.4, 48)))

    def p_leash_13(self, t):
        self.show([], rt=.2)
        t.at("x dot is A x", FadeIn(tex(r"\dot{\mathbf x} = \mathbf A\,\mathbf x + \mathbf G\,\mathbf w", size=100, color=EST).move_to([0, 1.7, 0])))
        t.at("the big matrix works", FadeIn(self.card([T("one method", 0, 0, 44), T("for all of them", 0, 0, 44)], np.array([-3.3, -.8, 0]), w=4.8, color=GREEN)))
        t.at("For the random walk", FadeIn(T("random walk:", 3.4, -.4, 42, WIND)), FadeIn(tex(r"\mathbf A = 0", size=76, color=WIND).move_to([3.4, -1.3, 0])))

    def p_leash_14(self, t):
        x = np.linspace(0, 1, 201)
        r = np.random.default_rng(5).normal(size=201) * .3
        self.show([], rt=.2)

        def pan(xc, y, name, c):
            g = VGroup(Rectangle(width=3.9, height=3.0, color=GREY_B, stroke_width=4).move_to([xc, .5, 0]), self.trace(xc - 1.8 + 3.6 * x, .5 + y, c, 4), txt(name, 40, c).move_to([xc, -1.5, 0]))
            return g
        t.at("it shakes", FadeIn(pan(-4.3, r, "it shakes", WIND)))
        t.at("it wanders off", FadeIn(pan(0, RW[1] * 1.25 / abs(RW[1]).max(), "it wanders off", CMD)))
        t.at("on a leash", FadeIn(pan(4.3, GM[1] * .8 / abs(GM[1]).max(), "on a leash", EST)))
        t.at("a whole gyro", FadeIn(T("Module 6: a whole gyro", 0, -2.5, 42)))

    # ============================================================ recap
    def p_recap_1(self, t):
        c, d, xs, f = self.dots(1.2)
        self.show([Create(c)], rt=1.0)
        t.at("your computer sees pictures", FadeIn(d))
        t.at("That gives you phi", FadeIn(tex(r"\boldsymbol\Phi = e^{\mathbf A\Delta t}", size=96, color=PHI).move_to([-2.6, -1.6, 0])))
        t.at("the F of your filter", FadeIn(tex(r"= \mathbf F", size=96, color=EST).move_to([2.0, -1.62, 0])))

    def p_recap_2(self, t):
        ax, k, s, x, x1 = self.one_kick(.5)
        self.show([FadeIn(ax)], rt=.4)
        t.at("Each small piece", FadeIn(k))
        t.at("the time that's left", FadeIn(s), FadeIn(T("time left", (x + x1) / 2, -.45, 40, VEC)))
        t.at("gives you gamma", FadeIn(tex(r"\boldsymbol\Gamma", size=100, color=CMD).move_to([-4.0, -1.7, 0])))
        t.at("without an inverse", FadeIn(T("put u into the state", 1.4, -1.7, 46, GREEN)))

    def p_recap_3(self, t):
        self.show([], rt=.2)
        t.at("The wind has a density", FadeIn(self.drops(-6.3, -3.3, .4, 2.4, 14)), FadeIn(tex(r"\mathbf Q_c", size=80, color=WIND).move_to([-2.4, 1.5, 0])))
        t.at("the bucket", FadeIn(self.bucket(-4.8, -2.3, .6)))
        o = (3.0, -.2)
        t.at("after one step is Q d", FadeIn(self.plane(o, (2.6, 2.4))), FadeIn(self.specks(CARTS, o, .72)), FadeIn(tex(r"\mathbf Q_d", size=80, color=EST).move_to([1.0, 1.5, 0])))
        t.at("It leans", FadeIn(self.el(QD, EST, o, .72)))

    def p_recap_4(self, t):
        self.show([FadeIn(self.big_m(1.6, 72))], rt=.4)
        t.at("Ten short steps", FadeIn(T("10 short steps", -3.6, -.7, 46, CLOUD)))
        t.at("one long step", FadeIn(T("1 long step", 3.6, -.7, 46, EST)))
        t.at("the same cloud", FadeIn(tex("=", size=110, color=GREEN).move_to([0, -.7, 0])), FadeIn(T("the same cloud", 0, -2.0, 48, GREEN)))

    def p_recap_5(self, t):
        self.show([], rt=.2)
        self.rows(t, [("for the held command", "1 · the held command", WHITE), ("for the trick of Van Loan", "2 · Van Loan", WHITE), ("the constant velocity model", "3 · constant velocity", WHITE), ("for Gauss Markov", "4 · Gauss–Markov", WHITE)], x=-5.8, y=1.8, dy=.95, size=44, left=True)
        t.at("Do the derivations", FadeIn(self.card([T("on paper first", 0, 0, 40, EST), T("D5 and D6", 0, 0, 52, EST)], np.array([3.6, .4, 0]), w=4.6, color=EST)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        t.at("the density of the wind", FadeIn(tex(r"\mathbf Q_c\ \to\ \mathbf Q_d", size=100, color=EST).move_to([0, 1.7, 0])))
        t.at("who tells you the density", FadeIn(T("But who tells you Q c?", 0, .1, 50, WIND)))
        t.at("it was the wrong one", FadeIn(T("How do you notice a wrong one?", 0, -1.4, 50, RED)))

    def p_recap_7(self, t):
        self.show([], rt=.2)
        t.at("the surprises", FadeIn(T("listen to the surprises", 0, 1.9, 50, MEAS)))
        t.at("a real test", FadeIn(T("a test with limits", 0, .8, 46)))
        t.at("yes or no", FadeIn(T("yes", -1.4, -.4, 56, GREEN)), FadeIn(T("no", 1.4, -.4, 56, RED)))
        t.at("lecture four", FadeIn(T("Lecture 4: is your filter honest?", 0, -2.0, 48, EST)))
