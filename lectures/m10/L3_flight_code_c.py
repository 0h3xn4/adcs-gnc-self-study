"""m10.L3 - Flight code in C: the pictures.

The words are in L3_flight_code_c.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here and asserted.

Examiner rule: not shown are the polynomial for the cheap normalisation (D5), the transfer function of the integrator (D6), a
number out of one step of the contract's rate controller (drills), a general rule for the gaps between float numbers (drill),
why "unchanged" is better than "reset" (the learner's question), and the answers to the check-yourself questions. The windup
loop is a generic PI loop with the conditional integration of Caparroz et al., not the contract's algorithm. The C lines on
screen are counter-examples, never a part of gnc.c.
Sources: L3_flight_code_c.sources.md.
"""

from fractions import Fraction

from manim import *
import numpy as np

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

# ---- the clock in the desert: one tenth, cut off after 23 places behind the binary point (24 bits), 100 hours in tenths
_TENTH = Fraction(1, 10)
_CUT = Fraction(int(_TENTH * 2 ** 23), 2 ** 23)
REST = float(_TENTH - _CUT)
assert f"{REST:.2g}" == "9.5e-08" and f"{REST * 36000 * 100:.4f}" == "0.3433" and abs(687 / .3433 - 2000) < 5

# ---- a clock that adds 1 ms to a float again and again. Between two powers of two, every step is rounded in the same way.
F = np.float32


def float_clock():
    real, shown, t, n = [0.0], [0.0], F(0), 0
    while t < 1:
        t = F(t + F(.001))
        n += 1
    while True:
        real.append(n * .001), shown.append(float(t))
        inc = float(F(t + F(.001))) - float(t)
        if inc == 0:
            return np.array(real), np.array(shown)
        top = 2.0 ** np.ceil(np.log2(float(t) + inc / 2))
        k = int(np.ceil((top - float(t)) / inc))
        t, n = F(float(t) + k * inc), n + k


REAL, SHOWN = float_clock()
assert abs(np.interp(3600, REAL, SHOWN) - 3530.2) < .1 and abs(REAL[-1] - 25150.9) < .1 and SHOWN[-1] == 32768
assert 3600 - np.interp(3600, REAL, SHOWN) > 60 and np.interp(5 * 3600, REAL, SHOWN) > 5 * 3600 and 6.9 < REAL[-1] / 3600 < 7.1
assert f"{np.spacing(SHOWN[-1].astype(F)) * 1000:.0f}" == "4" and F(32768) + F(.001) == F(32768)
assert 24 * 3600 * 1000 == 86_400_000
assert round(24 * np.log10(2)) == 7 and round(53 * np.log10(2)) == 16

# ---- not a number
SAMPLES = np.array([.2, .1, -.1, np.nan, .3, .2])
SUM = np.cumsum(SAMPLES)
assert np.allclose(SUM[:3], [.2, .3, .2]) and np.isnan(SUM[3:]).all()
assert not (np.nan > 1) and not (np.nan < -1) and not np.isfinite(np.nan) and not np.isfinite(np.inf) and np.isfinite(0.0)

# ---- windup: a rate loop with a limited motor. Plant w' = (4 u - w)/0.25, PI, the output is limited to 0.5
REF, KP, KI, UMAX, H = 1.5, .6, 6.0, .5, .004


def rate_loop(stop, tend=2.5):
    w = ui = over = 0.0
    W, U = [], []
    for k in range(round(tend / H)):
        e = (REF if k * H >= .2 - 1e-12 else 0) - w
        if not stop or over == 0:
            ui += KI * H * e
        uc = KP * e + ui
        u = min(max(uc, -UMAX), UMAX)
        over = u - uc
        W.append(w), U.append(u)
        w += H * (4 * u - w) / .25
    return np.arange(len(W)) * H, np.array(W), np.array(U)


TR, W_UP, U_UP = rate_loop(False)
_, W_OK, U_OK = rate_loop(True)
assert round(100 * (W_UP.max() / REF - 1)) == 25 and round(100 * (W_OK.max() / REF - 1)) == 2
T_THERE, T_FULL = TR[W_UP > REF][0], TR[U_UP >= UMAX - 1e-12][-1]
assert T_FULL > T_THERE + .3

# ---- twins: the same PI step, once with another order of one product, once in float
_g = np.random.default_rng(7)
_tb = np.arange(2000) * H
_R, _W = np.where(_tb % 2 < 1, 1.5, -1.0), 1.2 * np.sin(2 * PI * .4 * _tb) + .05 * _g.standard_normal(2000)


def twin(f, order):
    kp, ki, um, h, ui, over, out = f(KP), f(KI), f(UMAX), f(H), f(0), f(0), []
    for w, r in zip(_W.astype(f), _R.astype(f)):
        e = r - w
        if over == 0:
            ui = ui + (ki * h * e if order == 0 else ki * (e * h))
        uc = kp * e + ui
        u = min(max(uc, -um), um)
        over = u - uc
        out.append(float(u))
    return np.array(out)


_A = twin(np.float64, 0)
D_ORDER, D_FLOAT = np.abs(_A - twin(np.float64, 1)).max(), np.abs(_A - twin(np.float32, 0)).max()
assert f"{D_ORDER:.0e}" == "1e-16" and f"{D_FLOAT:.0e}" == "2e-07" and D_FLOAT / D_ORDER > 1e9


class Lecture(DronePictures, LandingPictures, ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "open.7": "from the large computer to the chip",
        "move.5": "two ways to get there",
        "move.7": "the header: a contract",
        "rules.2": "rule one: memory",
        "guard.4": "is a limiter enough?",
        "guard.12": "one more trap",
        "limit.10": "a more careful contract",
        "digits.16": "the length of the quaternion",
        "twin.12": "the compiler",
        "recap.6": "the largest question",
    }

    # ============================================================ shared pictures
    def chip(self, at, k=1.0, color=EST, s=""):
        g = VGroup()
        for x in (-.54, -.18, .18, .54):
            for y in (-1, 1):
                g.add(Line([x, .75 * y, 0], [x, 1.1 * y, 0], color=GREY_B, stroke_width=7), Line([.75 * y, x, 0], [1.1 * y, x, 0], color=GREY_B, stroke_width=7))
        g.add(RoundedRectangle(width=1.5, height=1.5, corner_radius=.1, color=color, stroke_width=6, fill_color="#10141b", fill_opacity=1))
        if s:
            g.add(T(s, 0, 0, 44, color))
        return ok(g.scale(k).shift(pic(at)))

    def code(self, lines, at, size=36, w=None, color=GREY_B):
        """Lines of code in a frame: strings or (string, colour)."""
        g = VGroup()
        for i, x in enumerate(lines):
            s, c = x if isinstance(x, tuple) else (x, WHITE)
            m = Text(s.strip() or ".", font=MONO, font_size=size, color=c)
            if not s.strip():
                m.set_opacity(0)
            m.move_to([.26 * size / 36 * (len(s) - len(s.lstrip())), -.62 * size / 36 * i, 0], aligned_edge=LEFT)
            g.add(m)
        b = RoundedRectangle(width=w or g.width + .8, height=g.height + .7, corner_radius=.12, color=color, stroke_width=4, fill_color="#10141b", fill_opacity=1).move_to(g)
        return ok(VGroup(b, g).move_to([*at, 0]))

    def man_(self, at, k=1.0, c=GREY_B):
        return ok(VGroup(Circle(.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, .55, 0]), RoundedRectangle(width=.5, height=.8, corner_radius=.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, -.1, 0])).scale(k).shift(pic(at)))

    def door(self, at, k=1.0, open_=False):
        w = 1.7 if not open_ else .5
        return ok(VGroup(Rectangle(width=1.7, height=3.0, color="#c89b5a", stroke_width=9, fill_color="#0b1a2e", fill_opacity=1), Rectangle(width=w, height=3.0, stroke_width=0, fill_color="#6b4a2a", fill_opacity=1).move_to([-.85 + w / 2, 0, 0]), Dot([-.85 + .85 * w, 0, 0], radius=.09, color=EST)).scale(k).shift(pic(at)))

    def coats(self, at, taken, n=8, k=1.0):
        """A row of hooks, some with a coat."""
        g = VGroup(Line([-.45, 0, 0], [n * .9 - .45, 0, 0], color="#c89b5a", stroke_width=12))
        for i in range(n):
            g.add(Line([.9 * i, 0, 0], [.9 * i, -.35, 0], color=GREY_B, stroke_width=6))
            if i in taken:
                g.add(Polygon([.9 * i, -.3, 0], [.9 * i - .34, -.6, 0], [.9 * i - .3, -1.7, 0], [.9 * i + .3, -1.7, 0], [.9 * i + .34, -.6, 0], stroke_width=0, fill_color=[PUSH, RATE, PLACE][i % 3], fill_opacity=1))
        return ok(g.scale(k).move_to([*at, 0]))

    def box_(self, at, s="state", c=BEST, w=2.2):
        return self.block(s, at, c, w, 1.0, 40)

    def ruler(self, y, scale=1.0, x0=-6.0, x1=6.0, color=PLACE):
        """A strange ruler: the marks get wider apart. Four marks between two powers of two."""
        g = VGroup(Line([x0, y, 0], [x1, y, 0], color=color, stroke_width=6))
        v = [2.0 ** e * (1 + j / 4) for e in range(-4, 4) for j in range(4)] + [16.0]
        P_ = lambda u: x0 + (x1 - x0) * u / 16  # noqa: E731
        for u in [0] + v:
            g.add(Line([P_(u), y, 0], [P_(u), y + .45 * scale, 0], color=color, stroke_width=4))
        return ok(g), P_

    # ============================================================ opening
    def sky(self, x=-3.6, y=.8):
        """A radar and the window in which it looks."""
        return ok(VGroup(Line([-6.4, -2.4, 0], [6.4, -2.4, 0], color="#c8a165", stroke_width=9), Line([-5.4, -2.35, 0], [-5.4, -1.7, 0], color=GREY_B, stroke_width=9),
                         Arc(.75, 20 * D, 100 * D, arc_center=[-5.1, -1.3, 0], color=GREY_A, stroke_width=10).rotate(-60 * D)))

    def missile(self, at, k=1.0, deg=205):
        """A missile that flies to the lower left."""
        g = VGroup(Polygon([.8, 0, 0], [.4, .16, 0], [-.7, .16, 0], [-.7, -.16, 0], [.4, -.16, 0], stroke_width=0, fill_color=GREY_A, fill_opacity=1), Polygon([-.7, .16, 0], [-.95, .4, 0], [-.45, .16, 0], stroke_width=0, fill_color=BAD, fill_opacity=1), Polygon([-.7, -.16, 0], [-.95, -.4, 0], [-.45, -.16, 0], stroke_width=0, fill_color=BAD, fill_opacity=1))
        return ok(g.rotate(deg * D, about_point=ORIGIN).scale(k, about_point=ORIGIN).shift(pic(at)))

    def gate(self, at, c=EST):
        return ok(DashedVMobject(Rectangle(width=2.6, height=1.5, color=c, stroke_width=7), num_dashes=24).move_to([*at, 0]))

    def p_open_1(self, t):
        self.show([FadeIn(self.sky()), FadeIn(T("February 1991", 3.6, 2.0, 48, GREY_A))], rt=.2)
        t.at("a battery of air", FadeIn(self.missile((-3.4, -1.7), .6, 60)), FadeIn(self.missile((-2.6, -1.7), .6, 60)))
        t.at("more than one hundred", FadeIn(T("on for more than 100 h", 2.8, .5, 50, EST)))

    def p_open_2(self, t):
        m = self.missile((4.8, 1.9), .9)
        self.show([FadeIn(self.sky()), FadeIn(m)], rt=.2)
        t.at("where to look next", FadeIn(self.gate((1.4, .3))), FadeIn(T("look here", 1.4, 1.4, 38, EST)))
        t.at("How fast the missile", FadeIn(T("speed", -3.6, 1.9, 48, PLACE)))
        t.at("how much time has", FadeIn(T("× time", -3.6, 1.1, 48, PUSH)))

    def p_open_3(self, t):
        self.show([FadeIn(self.sky()), FadeIn(self.gate((-1.9, 1.2)))], rt=.1)
        m = self.missile((4.2, 1.6), .9)
        t.at("nothing there", FadeIn(T("nothing here", -1.9, 2.3, 40, GREY_A)))
        t.at("The missile hits", FadeIn(m), rt=.3)
        t.do(self.go(m, lambda s: self.missile((4.2 - 1.6 * s, 1.6 - .9 * s), .9)), rt=1.2)
        t.at("Twenty eight of", FadeIn(T("28 people", 3.6, -1.4, 54, BAD)))

    def p_open_4(self, t):
        self.show([FadeIn(T("the radar: fine", 0, 1.6, 54, BEST))], rt=.2)
        t.at("The formula was right", FadeIn(T("the formula: right", 0, .5, 54, BEST)))
        t.at("what was wrong", FadeIn(T("what was wrong?", 0, -1.3, 60, EST)))

    def p_open_5(self, t):
        self.show([FadeIn(self.clock((-4.4, .4), .1, 1.4))], rt=.2)
        t.at("tenths of a second", FadeIn(T("one tick = 0.1 s", 2.2, 1.9, 48)))
        t.at("cannot be written exactly", FadeIn(self.mono("0.1 =", -.9, .7, 44)), FadeIn(self.mono("0.0999999046...", 3.4, .7, 44, PUSH)))
        t.at("a third of a second", FadeIn(T("after 100 h: 0.34 s wrong", 2.2, -1.2, 50, BAD)))
        assert f"{float(_CUT):.10f}" == "0.0999999046"

    def p_open_6(self, t):
        self.show([FadeIn(T("0.34 s", 0, 2.0, 60, EST))], rt=.2)
        t.at("almost seven hundred", FadeIn(self.gate((-3.6, .1))), FadeIn(self.missile((3.6, .1), .9)), FadeIn(ok(DoubleArrow([-2.1, .1, 0], [2.6, .1, 0], buff=0, color=BAD, stroke_width=8, tip_length=.28))), FadeIn(T("687 m", .2, .8, 54, BAD)))
        t.at("one day later", FadeIn(T("the new program: 1 day later", 0, -1.8, 50, GREY_A)))

    def p_open_7(self, t):
        pc = ok(VGroup(RoundedRectangle(width=3.0, height=2.0, corner_radius=.12, color=PLACE, stroke_width=7, fill_color="#16304a", fill_opacity=1), Line([-1, -1.4, 0], [1, -1.4, 0], color=PLACE, stroke_width=9)).shift([-3.8, .5, 0]))
        self.show([], rt=.1)
        t.at("on a large computer", FadeIn(pc), FadeIn(self.drone((-3.8, .5), 0, .6)))
        t.at("to the real chip", FadeIn(self.vec((-1.8, .5), 0, 3.6, WHITE)), FadeIn(self.chip((3.6, .5), 1.0)))
        t.at("right on paper", FadeIn(T("right on paper", -3.8, -1.7, 46, BEST)))
        t.at("wrong in the air", FadeIn(T("wrong in the air?", 3.6, -1.7, 46, BAD)))

    def p_open_8(self, t):
        self.goals(t, ["why flight code is boring", "what to do with nonsense from a sensor", "when a number stops counting", "how to prove: C = Python"],
                   ["the rules that keep", "sensor that sends nonsense", "when a number stops", "how to prove"], "After this lecture", 44, .55)

    # ============================================================ 1 - to the chip
    def p_move_1(self, t):
        self.show([FadeIn(self.block("Python", (-3.8, .6), PLACE, 3.8, 1.8, 58))], rt=.2)
        self.rows(t, [("easy to read", "easy to read", WHITE), ("easy to change", "easy to change", WHITE), ("you can plot", "easy to plot", WHITE)], 2.8, 1.6, 1.0, 46)
        t.at("the design model", FadeIn(T("the design model", -3.8, -1.0, 48, PLACE)))
        t.at("it won't fly", FadeIn(T("it won't fly", 2.8, -1.8, 52, BAD)))

    def p_move_2(self, t):
        self.show([FadeIn(self.drone((-3.4, .4), 0, 1.0))], rt=.2)
        t.at("is a computer, too", FadeIn(self.chip((-3.4, -1.7), .6)))
        t.at("put Python on it", FadeIn(T("Python on it?", 3.0, .3, 60, EST)))

    def ticks_(self, y, late=None, color=BEST):
        g = VGroup(Line([-6.0, y, 0], [6.0, y, 0], color=GREY_B, stroke_width=5))
        for i in range(13):
            x = -6.0 + i
            g.add(Line([x, y - .15, 0], [x, y + .15, 0], color=GREY_B, stroke_width=5))
            if i < 12:
                w = .45 if late is None or i not in late else late[i]
                g.add(Rectangle(width=w, height=.55, stroke_width=0, fill_color=color if w < 1 else BAD, fill_opacity=.9).move_to([x + w / 2, y + .42, 0]))
        return ok(g)

    def p_move_3(self, t):
        self.show([], rt=.1)
        t.at("Hundreds of times", FadeIn(self.ticks_(1.2)), FadeIn(T("flight code: always on time", 0, 2.3, 44, BEST)))
        t.at("a lot of work", FadeIn(self.ticks_(-1.1, {3: 1.7, 8: 2.4})), FadeIn(T("Python: it cleans up, sometimes", 0, 0, 44, PLACE)))
        t.at("For a falling drone", FadeIn(T("too late", 3.2, -2.2, 50, BAD)))

    def p_move_4(self, t):
        self.show([], rt=.1)
        t.at("written in C", FadeIn(T("C", -4.0, .5, 230, EST)))
        self.rows(t, [("a very plain one", "old and plain", WHITE), ("It does what you write", "does what you write", WHITE), ("many good tools", "many tools that check it", BEST)], 2.4, 1.6, 1.25, 48)

    def p_move_5(self, t):
        self.show([], rt=.1)
        t.at("drew its controllers", FadeIn(self.block("a drawing", (-4.4, 1.2), PLACE, 3.4, 1.3, 44)))
        t.at("a program wrote", FadeIn(self.vec((-2.5, 1.2), 0, 1.9, WHITE)), FadeIn(self.block("C", (1.0, 1.2), EST, 2.2, 1.3, 56)), FadeIn(T("Ladee", 4.2, 1.2, 46, GREY_A)))
        t.at("by hand", FadeIn(self.block("Python", (-4.4, -1.3), PLACE, 3.4, 1.3, 44)), FadeIn(self.vec((-2.5, -1.3), 0, 1.9, BEST)), FadeIn(T("by hand", -1.55, -.8, 38, BEST)), FadeIn(self.block("C", (1.0, -1.3), EST, 2.2, 1.3, 56)), FadeIn(T("you", 4.2, -1.3, 50, BEST)))

    def p_move_6(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The multiplication of quaternions", "1  quaternions: multiply, normalise", EST), ("One step of the complementary", "2  one step of the filter", BEST), ("one step of the rate", "3  one step of the rate controller", RATE)], -4.6, 1.4, 1.2, 50, True)
        t.at("runs the fastest", FadeIn(T("the fastest part", 0, -2.3, 46, GREY_A)))

    def p_move_7(self, t):
        self.show([], rt=.1)
        paper = ok(VGroup(Rectangle(width=4.6, height=4.6, color=WHITE, stroke_width=6, fill_color="#10141b", fill_opacity=1), T("contract", 0, 1.8, 46, EST)).shift([-3.6, -.1, 0]))
        t.at("called a header", FadeIn(T("a header: gnc.h", 3.0, 1.7, 50, EST)))
        t.at("what goes in", FadeIn(paper), *[FadeIn(T(s, -3.6, y, 38)) for s, y in (("what goes in", .8), ("what comes out", 0), ("if it's wrong", -.8))])
        t.at("You sign it", FadeIn(ok(VMobject(color=BEST, stroke_width=7).set_points_smoothly([[-4.8, -1.9, 0], [-4.4, -1.5, 0], [-4.1, -2.0, 0], [-3.7, -1.5, 0], [-3.3, -1.95, 0], [-2.6, -1.6, 0]]))), FadeIn(T("the drone relies on it", 3.0, -.4, 46, BEST)))

    def twins(self, y=.6, k=1.0):
        return self.block("Python model", (-3.7, y), PLACE, 4.6, 1.6, 44), self.block("C code", (3.7, y), EST, 4.6, 1.6, 44)

    def p_move_8(self, t):
        a, b = self.twins()
        self.show([], rt=.1)
        t.at("The Python model", FadeIn(a))
        t.at("the C code", FadeIn(b))
        t.at("most important question", FadeIn(T("the question?", 0, -1.5, 60, EST)))

    def p_move_9(self, t):
        a, b = self.twins()
        self.show([FadeIn(a), FadeIn(b), FadeIn(T("= ?", 0, .6, 80, EST))], rt=.2)
        t.at("does the C code look", FadeIn(T("looks good?", -3.7, -1.0, 44, GREY_A)))
        t.at("does it run", FadeIn(T("runs?", 3.7, -1.0, 44, GREY_A)))
        t.at("If the C code is its", FadeIn(T("a twin: all tests count for both", 0, -2.2, 48, BEST)))

    def p_move_10(self, t):
        self.show([], rt=.1)
        t.at("We write a twin", FadeIn(T("1  write a twin, by simple rules", 0, .8, 54, EST)))
        t.at("we prove that", FadeIn(T("2  prove that it's a twin", 0, -.8, 54, BEST)))

    # ============================================================ 2 - rules
    def p_rules_1(self, t):
        self.show([], rt=.1)
        t.at("more than a hundred rules", FadeIn(ok(VGroup(*[Rectangle(width=3.6, height=.3, color=GREY_B, stroke_width=3, fill_color="#2a3342", fill_opacity=1).move_to([-3.6, -1.6 + .32 * i, 0]) for i in range(9)]))), FadeIn(T("100 rules and more", -3.6, 1.9, 44, GREY_A)))
        t.at("he wrote down ten", FadeIn(T("10", 3.4, .6, 190, EST)))
        t.at("They're strict", FadeIn(T("small and strict", 3.4, -1.4, 48)))

    def p_rules_2(self, t):
        self.show([], rt=.1)
        t.at("ask for memory", FadeIn(T("may I have some memory?", 0, 2.0, 48, GREY_A)))
        t.at("called malloc", FadeIn(self.mono("malloc", 0, 1.1, 54, EST)))
        c = self.coats((0, -1.2), (0, 1, 3))
        t.at("like a coat check", FadeIn(c))
        t.at("You ask for a hook", FadeOut(c), FadeIn(self.coats((0, -1.2), (0, 1, 3, 4))))

    def p_rules_3(self, t):
        self.show([FadeIn(self.coats((0, .9), (0, 2, 5)))], rt=.3)
        t.at("go wrong", FadeIn(T("what could go wrong?", 0, -1.6, 58, EST)))

    def p_rules_4(self, t):
        self.show([], rt=.1)
        t.at("all the hooks are taken", FadeIn(self.coats((-3.4, 1.4), range(8), 8, .8)), FadeIn(T("all taken", 3.4, 1.4, 48, BAD)))
        t.at("only single ones", FadeIn(self.coats((-3.4, -.5), (0, 2, 4, 6), 8, .8)), FadeIn(T("no five in a row", 3.4, -.5, 48, BAD)))
        t.at("how long you wait", FadeIn(T("how long do you wait? nobody knows", 0, -2.2, 46, BAD)))

    def p_rules_5(self, t):
        self.show([FadeIn(T("no new memory after the start", 0, 2.0, 54, BEST))], rt=.4)
        cells = ok(VGroup(*[Square(1.1, color=EST, stroke_width=6, fill_color=EST, fill_opacity=.2).move_to([-1.8 + 1.2 * i, -.6, 0]) for i in range(4)]))
        t.at("Each array has", FadeIn(self.mono("double q[4]", 0, .7, 50)))
        t.at("A quaternion has four", FadeIn(cells))
        t.at("four numbers tomorrow", FadeIn(T("4 today, 4 tomorrow", 0, -2.1, 48, GREY_A)))

    def pile(self, n, x=-3.6, y=-2.3, danger=False):
        g = VGroup(*[Rectangle(width=2.4, height=.42, color=EST if not (danger and i > 7) else BAD, stroke_width=4, fill_color="#16304a", fill_opacity=1).move_to([x, y + .21 + .47 * i, 0]) for i in range(n)])
        return ok(g)

    def p_rules_6(self, t):
        self.show([], rt=.1)
        t.at("doesn't call itself", FadeIn(self.mono("f calls f calls f ...", 2.6, 1.7, 40, BAD)))
        p = self.pile(1)
        t.at("puts something on a", FadeIn(p), rt=.3)
        t.do(self.go(p, lambda s: self.pile(1 + int(5 * s))), rt=1.4)
        t.at("called the stack", FadeIn(T("the stack", 2.6, .5, 52, EST)))
        t.at("How high does", FadeIn(T("how high?", 2.6, -.6, 52)))
        t.at("too high", self.go(p, lambda s: self.pile(6 + int(4 * s), danger=True)), FadeIn(ok(DashedLine([-6.2, 1.55, 0], [-1.2, 1.55, 0], color=BAD, stroke_width=6))), rt=1.0)

    def p_rules_7(self, t):
        self.show([], rt=.1)
        t.at("until it's good enough", FadeIn(self.code(["repeat until good"], (-3.3, .8), 36, 5.9, BAD)), FadeIn(self.x_((-3.3, -.5), BAD, .3, 12)))
        t.at("at most ten times", FadeIn(self.code(["repeat 10 times"], (3.3, .8), 38, 5.6, BEST)), FadeIn(ok(VMobject(color=BEST, stroke_width=12).set_points_as_corners([[3.0, -.5, 0], [3.2, -.75, 0], [3.65, -.2, 0]]))))
        t.at("always comes to an end", FadeIn(T("it always comes to an end", 0, -1.9, 52, BEST)))

    def p_rules_8(self, t):
        self.show([], rt=.1)
        t.at("What do these", *[FadeIn(self.card([s], (x, .8, 0), 3.8, 36, c)) for s, x, c in (("no new memory", -4.35, EST), ("no recursion", 0, RATE), ("limited loops", 4.2, PUSH))])
        t.at("in common", FadeIn(T("in common?", 0, -1.2, 60, EST)))

    def p_rules_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("How much memory", "how much memory?", EST), ("How long does", "how long?", PUSH), ("Does it always finish", "does it always finish?", RATE)], -3.3, 1.4, 1.2, 46)
        t.at("mean by boring", FadeIn(T("boring:", 3.6, 1.0, 58, BEST)))
        t.at("Nothing surprises you", FadeIn(T("no surprises", 3.6, 0, 54, BEST)))

    def p_rules_10(self, t):
        self.show([], rt=.1)
        t.at("no secret memory", FadeIn(T("no secret memory", 0, 2.0, 54, BEST)))
        t.at("a static variable", FadeIn(self.code([("static double sum;", BAD)], (0, .6), 46)))
        t.at("it's a trap", FadeIn(T("handy, and a trap", 0, -1.1, 54, BAD)))

    def p_rules_11(self, t):
        self.show([FadeIn(self.code(["double add(double x)", "{", ("   static double sum = 0;", BAD), "   sum = sum + x;", "   return sum;", "}"], (-3.0, .1), 32))], rt=.3)
        t.at("you get one", FadeIn(self.mono("add(1)  1", 3.9, 1.2, 46)))
        t.at("you get two", FadeIn(self.mono("add(1)  2", 3.9, .2, 46, BAD)))
        t.at("How do you want", FadeIn(T("how do you test that?", 3.7, -2.4, 42, EST)))
        out, s = [], 0
        for _ in range(2):
            s += 1
            out.append(s)
        assert out == [1, 2]

    def p_rules_12(self, t):
        self.show([FadeIn(self.block("controller", (0, .9), RATE, 3.4, 1.6, 48))], rt=.2)
        b = self.box_((0, .9), "sum", BAD, 1.6)
        t.at("has to remember", FadeOut(b), rt=.3)
        x = self.box_((0, -1.6))
        t.at("put it on the table", FadeIn(x), FadeIn(ok(DoubleArrow([0, -1.05, 0], [0, .05, 0], buff=0, color=BEST, stroke_width=8, tip_length=.25))))
        t.at("The caller owns", FadeIn(self.man_((-3.6, -1.6), 1.2, BEST)), FadeIn(T("the caller owns it", 3.8, -1.6, 42, BEST)))
        t.at("The same input", FadeIn(self.vec((-4.4, .9), 0, 2.5, WHITE)), FadeIn(self.vec((1.9, .9), 0, 2.5, WHITE)), FadeIn(T("same in", -4.6, 1.5, 40)), FadeIn(T("same out", 4.6, 1.5, 40)))

    def p_rules_13(self, t):
        self.show([FadeIn(T("each function gives a status", 0, 2.0, 50, EST))], rt=.4)
        t.at("Zero means", FadeIn(self.mono("0", -3.8, .6, 80, BEST)), FadeIn(T("all good", 1.0, .6, 50, BEST)))
        t.at("A negative number", FadeIn(self.mono("-1", -3.8, -.7, 80, BAD)), FadeIn(T("careful with my result", 1.0, -.7, 50, BAD)))
        t.at("A warning that nobody", FadeIn(T("somebody has to read it", 0, -2.2, 46, GREY_A)))

    def p_rules_14(self, t):
        self.show([], rt=.1)
        self.rows(t, [("No new memory", "no new memory in flight", EST), ("calls itself", "no recursion", RATE), ("loop without an end", "no endless loop", PUSH), ("no secrets", "no secrets", BAD), ("always a status", "always a status", BEST)], 0, 1.9, .98, 50)

    # ============================================================ 3 - guard
    def p_guard_1(self, t):
        self.show([FadeIn(self.block("gyro", (-4.2, .4), RATE, 2.6, 1.4, 48)), FadeIn(self.chip((3.8, .4), 1.0)), FadeIn(ok(Line([-2.8, .4, 0], [2.6, .4, 0], color=WHITE, stroke_width=8)))], rt=.3)
        gap = ok(VGroup(Rectangle(width=.9, height=.5, stroke_width=0, fill_color="#0b1a2e", fill_opacity=1), Line([-.45, .15, 0], [-.2, -.25, 0], color=BAD, stroke_width=8), Line([.45, -.15, 0], [.2, .25, 0], color=BAD, stroke_width=8)).shift([0, .4, 0]))
        t.at("a cable gets loose", FadeIn(gap))
        t.at("isn't a number at all", FadeIn(T("not a number", 0, -1.4, 58, BAD)))

    def p_guard_2(self, t):
        self.show([], rt=.1)
        t.at("Not a number", FadeIn(self.mono("NaN", 0, 1.3, 110, BAD)))
        t.at("Zero divided by zero", FadeIn(tex(r"\frac{0}{0}", size=110).move_to([-3.4, -.9, 0])), FadeIn(T("not a number", 1.6, -.9, 46, GREY_A)))
        t.at("It's contagious", FadeIn(T("contagious", 1.6, -2.1, 56, BAD)))

    def p_guard_3(self, t):
        f = lambda v: "NaN" if np.isnan(v) else f"{v:.1f}"  # noqa: E731
        X = np.linspace(-4.0, 5.4, 6)
        self.show([FadeIn(T("gyro", -5.8, 1.0, 42, RATE)), FadeIn(T("sum", -5.8, -.7, 42, EST)), *[FadeIn(self.mono(f(v), x, 1.0, 46, WHITE)) for v, x in zip(SAMPLES[:3], X)], *[FadeIn(self.mono(f(v), x, -.7, 46, EST)) for v, x in zip(SUM[:3], X)]], rt=.3)
        t.at("One of them is", FadeIn(self.mono("NaN", X[3], 1.0, 46, BAD)))
        t.at("the sum is nan", FadeIn(self.mono("NaN", X[3], -.7, 46, BAD)))
        t.at("The next sample", *[FadeIn(self.mono(f(v), x, 1.0, 46, WHITE)) for v, x in zip(SAMPLES[4:], X[4:])])
        t.at("doesn't recover", *[FadeIn(self.mono("NaN", x, -.7, 46, BAD)) for x in X[4:]])
        t.at("the integrator is dead", FadeIn(T("dead for the rest of the flight", 0, -2.2, 48, BAD)))

    def p_guard_4(self, t):
        self.show([], rt=.1)
        t.at("larger than the limit", FadeIn(self.code(["if (u >  1)  u =  1;"], (0, 1.3), 46)))
        t.at("smaller than the negative", FadeIn(self.code(["if (u < -1)  u = -1;"], (0, 0), 46)))
        t.at("stop the nan", FadeIn(T("does it stop NaN?", 0, -1.8, 58, EST)))

    def p_guard_5(self, t):
        self.show([], rt=.1)
        t.at("larger than one", FadeIn(self.mono("NaN >  1 ?", -3.2, 1.7, 48)), FadeIn(T("no", 1.4, 1.7, 56, BAD)))
        t.at("smaller than minus one", FadeIn(self.mono("NaN < -1 ?", -3.2, .7, 48)), FadeIn(T("no", 1.4, .7, 56, BAD)))
        t.at("lets the nan through", FadeIn(self.block("limiter", (-1.0, -1.4), WHITE, 2.8, 1.2, 44)), FadeIn(self.vec((-5.2, -1.4), 0, 2.5, BAD)), FadeIn(self.vec((.6, -1.4), 0, 2.5, BAD)), FadeIn(self.mono("NaN", 4.6, -1.4, 56, BAD)))

    def p_guard_6(self, t):
        d = self.door((-4.4, -.4), 1.0)
        self.show([FadeIn(d), FadeIn(self.man_((-2.6, -1.1), 1.5, BEST))], rt=.2)
        t.at("Is this a finite", FadeIn(self.mono("isfinite(x) ?", 2.4, 1.9, 50, BEST)))
        for cue, a, b, y, c in (("says yes to all", "1.5   0", "yes", .8, BEST), ("no to infinity", "+∞   −∞", "no", -.4, BAD), ("and to nan", "NaN", "no", -1.6, BAD)):
            t.at(cue, FadeIn(T(a, .9, y, 50)), FadeIn(T(b, 4.4, y, 50, c)))

    def p_guard_7(self, t):
        self.show([], rt=.1)
        t.at("The time step can", FadeIn(tex(r"\Delta t = 0", size=90, color=BAD).move_to([-3.4, 1.3, 0])))
        t.at("you divide by zero", FadeIn(tex(r"\frac{\omega - \omega_{\rm before}}{\Delta t}", size=90).move_to([-3.4, -.6, 0])))
        t.at("only zeros", FadeIn(tex(r"q = (0,\,0,\,0,\,0)", size=80, color=BAD).move_to([3.3, 1.3, 0])))
        t.at("a length of one", FadeIn(T("length 1? impossible", 3.3, -.6, 44)))

    def p_guard_8(self, t):
        self.show([FadeIn(self.door((-3.6, -.2), 1.1)), FadeIn(self.mono("NaN", -5.6, -.2, 46, BAD))], rt=.2)
        t.at("What should the", FadeIn(T("and now?", 2.8, 1.0, 60, EST)))
        t.at("Stop the program", FadeIn(T("stop the program?", 2.8, -.5, 50)))

    def p_guard_9(self, t):
        self.show([FadeIn(self.drone((-4.6, 1.2), 0, .7)), FadeIn(self.ground(-2.5, -6.4, -2.8))], rt=.2)
        t.at("only the ground", FadeIn(self.vec((-4.6, .7), -90, 2.6, BAD, 12)))
        t.at("The normalisation gives", FadeIn(self.card(["bad quaternion", "“no turn” + status −1"], (2.0, 1.1, 0), 7.0, 44, EST)))
        t.at("The rate controller gives", FadeIn(self.card(["bad rate or time step", "zero torque + status −1"], (2.0, -1.4, 0), 7.0, 44, RATE)))

    def p_guard_10(self, t):
        self.show([], rt=.1)
        t.at("the accelerometer sends", FadeIn(self.block("accelerometer", (-4.2, 1.2), MEAS, 4.3, 1.2, 40)), FadeIn(self.x_((-1.5, 1.2), BAD, .4, 14)))
        t.at("the doorkeeper", FadeIn(self.door((.2, 0), 1.0)), FadeIn(self.man_((1.8, -.7), 1.5, BEST)))
        t.at("believes the gyro", FadeIn(self.block("gyro", (-4.2, -1.2), RATE, 4.3, 1.2, 40)), FadeIn(self.vec((-1.95, -1.2), 0, 1.1, RATE)), FadeIn(T("not an error", 4.8, .3, 44, BEST)))

    def p_guard_11(self, t):
        self.show([FadeIn(T("bad input:", 0, 2.0, 48, GREY_A))], rt=.2)
        t.at("leaves its state", FadeIn(self.box_((-3.2, .5), "state", BEST, 3.0)), FadeIn(T("unchanged", -3.2, -.6, 50, BEST)))
        t.at("doesn't set it to zero", FadeIn(self.box_((3.2, .5), "0", BAD, 3.0)), FadeIn(self.x_((3.2, -.75), BAD, .4, 14)))
        t.at("Why is that better", FadeIn(T("why?", 0, -1.9, 70, EST)))

    def p_guard_12(self, t):
        self.show([], rt=.1)
        o = (-4.6, -1.4)
        t.at("turn a small arrow", FadeIn(self.vec(o, 0, 2.2, WHITE, 12)), FadeIn(self.vec(o, 90, 2.2, BEST, 5)))
        t.at("comes from the old second", FadeIn(self.code([("x = -y;", WHITE)], (2.6, 1.4), 48, 4.6)))
        t.at("from the old first one", FadeIn(self.code([("y =  x;", BAD)], (2.6, -.2), 48, 4.6, BAD)))
        t.at("that one is gone", FadeIn(T("the old x is gone", 2.6, -1.7, 48, BAD)))
        x, y = 1.0, 0.0
        x = -y
        y = x
        assert (x, y) == (0, 0)

    def p_guard_13(self, t):
        o = (-4.6, -1.4)
        self.show([FadeIn(ok(DashedLine([-4.6, -1.4, 0], [-4.6, .8, 0], color=BEST, stroke_width=7)))], rt=.1)
        t.at("it disappears", FadeIn(Dot([*o, 0], radius=.14, color=BAD)), FadeIn(T("(0, 0)", -4.6, -2.1, 44, BAD)))
        t.at("called aliasing", FadeIn(T("aliasing", 2.4, 2.0, 54, EST)))
        t.at("your own small variables", FadeIn(self.code([("a = -y;", BEST), ("b =  x;", BEST), "x = a;", "y = b;"], (2.4, -.3), 44, 4.2, BEST)))
        t.at("copy the result", FadeIn(self.vec(o, 90, 2.2, BEST, 12)))

    def p_guard_14(self, t):
        self.show([], rt=.1)
        t.at("Check at the door", FadeIn(self.door((-4.6, -.2), 1.1)))
        self.rows(t, [("Is it finite", "finite?", EST), ("is the time step", "time step > 0?", EST), ("has the quaternion", "a length?", EST), ("give a safe answer", "else: safe answer + status", BEST)], 1.8, 1.6, 1.1, 50)

    # ============================================================ 4 - limits
    def p_limit_1(self, t):
        self.show([FadeIn(T("the rate controller", 0, 2.0, 54, RATE))], rt=.3)
        t.at("It's a PID", *[FadeIn(self.block("PID", (x, .3), RATE, 2.6, 1.3, 50)) for x in (-3.6, 0, 3.6)], *[FadeIn(T(s, x, -.8, 40, GREY_A)) for s, x in (("roll", -3.6), ("pitch", 0), ("yaw", 3.6))])
        t.at("The commands jump", FadeIn(T("commands jump", -3.2, -2.1, 48, EST)))
        t.at("the motors have limits", FadeIn(T("motors have limits", 3.2, -2.1, 48, BAD)))

    def jump(self, o, w=5.0, h=1.5, c=EST):
        x, y = o
        return ok(VMobject(color=c, stroke_width=9).set_points_as_corners([[x, y, 0], [x + .35 * w, y, 0], [x + .35 * w, y + h, 0], [x + w, y + h, 0]]))

    def p_limit_2(self, t):
        self.show([], rt=.1)
        t.at("jumps from one moment", FadeIn(self.jump((-6.0, .2))), FadeIn(T("wanted rate", -3.6, -.6, 42, EST)))
        t.at("The D part looks", FadeIn(T("D: how fast does the error change?", 0, -1.7, 48, RATE)))
        t.at("What does it do", FadeIn(T("?", 3.6, 1.0, 130, EST)))

    def spike(self, o, w=5.0, h=2.2, c=BAD):
        x, y = o
        return ok(VMobject(color=c, stroke_width=9).set_points_as_corners([[x, y, 0], [x + .34 * w, y, 0], [x + .35 * w, y + h, 0], [x + .36 * w, y, 0], [x + w, y, 0]]))

    def p_limit_3(self, t):
        self.show([FadeIn(self.spike((-6.0, -.3)))], rt=.3)
        t.at("The motors get a kick", FadeIn(T("D on the error: a kick", -3.4, -1.3, 42, BAD)))
        w = W_OK
        x0, y0, W, HH = .9, -.3, 5.2, 2.0
        n = TR <= 1.6
        c = ok(VMobject(color=BEST, stroke_width=9).set_points_as_corners([[x0 + W * a / 1.6, y0 + HH * b / 1.7, 0] for a, b in zip(TR[n][::4], w[n][::4])]))
        t.at("how fast the measured", FadeIn(c), FadeIn(T("D on the measurement", 3.5, -1.3, 42, BEST)))
        t.at("The drone cannot jump", FadeIn(T("a drone can't jump", 0, -2.4, 48, GREY_A)))

    def p_limit_4(self, t):
        self.show([], rt=.1)
        t.at("As long as the command", FadeIn(T("command constant:", 0, 1.8, 48, GREY_A)), FadeIn(T("both ways are equal", 0, .8, 56, BEST)))
        t.at("the brake still brakes", FadeIn(T("the brake still brakes", 0, -.8, 52, RATE)))

    def motor(self, share, at=(-4.4, -2.0), h=3.6):
        x, y = at
        return ok(VGroup(Rectangle(width=1.3, height=h, color=WHITE, stroke_width=6).move_to([x, y + h / 2, 0]), Rectangle(width=1.18, height=max(.02, h * min(1, share) - .1), stroke_width=0, fill_color=PUSH if share < .98 else BAD, fill_opacity=1).move_to([x, y + .05 + max(.02, h * min(1, share) - .1) / 2, 0])))

    def p_limit_5(self, t):
        m = self.motor(.5)
        self.show([FadeIn(m)], rt=.2)
        t.at("full power", self.go(m, lambda s: self.motor(.5 + .5 * s)), FadeIn(T("full", -2.9, 1.5, 46, BAD)), rt=1.0)
        t.at("You ask for more", FadeIn(self.vec((-4.4, 1.7), 90, .9, EST, 12)))
        t.at("the loop is open", FadeIn(self.block("controller", (1.0, .4), RATE, 3.2, 1.3, 44)), FadeIn(self.block("motor", (5.0, .4), PUSH, 2.4, 1.3, 44)), FadeIn(self.x_((3.2, .4), BAD, .3, 12)))
        t.at("nobody listens", FadeIn(T("nobody listens", 3.0, -1.3, 48, BAD)))

    def p_limit_6(self, t):
        self.show([FadeIn(self.motor(1.0)), FadeIn(T("full", -2.9, 1.5, 46, BAD))], rt=.2)
        t.at("the patient accountant", FadeIn(self.man_((1.2, .3), 1.8, BEST)), FadeIn(T("I", 3.0, .4, 110, BEST)))
        t.at("in the meantime", FadeIn(T("what does it do?", 2.4, -1.8, 54, EST)))

    def account(self, k, x=-.2, y=-2.2):
        g = VGroup(*[RoundedRectangle(width=1.5, height=.32, corner_radius=.1, stroke_width=0, fill_color=BEST if i < 7 else BAD, fill_opacity=1).move_to([x, y + .36 * i, 0]) for i in range(k)])
        return ok(g)

    def p_limit_7(self, t):
        a = self.account(2)
        self.show([FadeIn(self.motor(1.0)), FadeIn(T("full", -2.9, 1.5, 46, BAD)), FadeIn(a)], rt=.1)
        t.at("and adds", self.go(a, lambda s: self.account(2 + int(9.99 * s))), rt=2.0)
        t.at("the account is overflowing", FadeIn(T("overflowing", 4.0, 1.4, 48, BAD)))
        t.at("to be emptied", FadeIn(T("must be emptied", 4.0, .2, 48)))
        t.at("shoots over its target", FadeIn(T("so it shoots over", 4.0, -1.0, 48, BAD)))

    def rateplot(self, w=7.6):
        g, P = self.graph((0, 2.5), (0, 2.1), (1.5,), xname="time (s)", yname="rate (rad/s)", o=(-5.4, -2.1), w=w, h=4.0)
        return VGroup(ok(g), ok(DashedLine(P(.2, 1.5), P(2.5, 1.5), color=WHITE, stroke_width=4))), P

    def p_limit_8(self, t):
        g, P = self.rateplot()
        self.show([FadeIn(T("windup", 4.6, 2.0, 56, BAD))], rt=.3)
        t.at("The command jumps", FadeIn(g))
        n = TR <= T_THERE
        t.at("The rate reaches", Create(self.curve(P, TR[n][::4], W_UP[n][::4], BAD, 9)), rt=1.2)
        t.at("still pushes with full", FadeIn(self.zone(P, T_THERE, T_FULL, 0, 2.1, PUSH, .3)), FadeIn(T("still full", *P(.72, .45)[:2], 34, PUSH)))
        t.at("It shoots over", Create(self.curve(P, TR[~n][::4], W_UP[~n][::4], BAD, 9)), FadeIn(T("25 % over", 4.6, .8, 50, BAD)), rt=1.4)

    def p_limit_9(self, t):
        g, P = self.rateplot()
        self.show([FadeIn(g), FadeIn(self.curve(P, TR[::4], W_UP[::4], BAD, 6)), FadeIn(T("25 % over", 4.6, 1.7, 46, BAD))], rt=.2)
        t.at("the accountant stops", FadeIn(T("at the limit:", 4.6, .5, 42, GREY_A)), FadeIn(T("stop counting", 4.6, -.1, 44, BEST)))
        t.at("The same command", Create(self.curve(P, TR[::4], W_OK[::4], BEST, 9)), rt=1.8)
        t.at("only two percent", FadeIn(T("2 % over", 4.6, -1.3, 50, BEST)))

    def p_limit_10(self, t):
        self.show([], rt=.1)
        t.at("over the limit", FadeIn(T("1  over the limit?", 0, 1.7, 52, BAD)))
        t.at("push further in", FadeIn(T("2  error pushes further out?", 0, .6, 52, BAD)))
        t.at("Only if both", FadeIn(T("both: stop counting", 0, -.8, 54, EST)))
        t.at("counting is welcome", FadeIn(T("the error pulls back: count", 0, -2.0, 50, BEST)))

    def p_limit_11(self, t):
        self.show([FadeIn(T("the order matters", 0, 2.1, 52, EST))], rt=.3)
        b, a = self.chain(["update", "use"], .8, -1.9, 1.9, 2.4, 1.1, 42, [BEST, WHITE])
        c, d = self.chain(["use", "update"], -.7, -1.9, 1.9, 2.4, 1.1, 42, [WHITE, BEST])
        t.at("First update the", *[FadeIn(m) for m in (*b, *a)])
        t.at("the other way round", *[FadeIn(m) for m in (*c, *d)])
        t.at("they're not the same", FadeIn(T("≠", 4.6, .05, 90, BAD)))
        t.at("derivation D six", FadeIn(T("in numbers: D6", 0, -2.2, 48, GREY_A)))

    def p_limit_12(self, t):
        self.show([FadeIn(T("“a good rate controller, please”", 0, 1.8, 50, GREY_A))], rt=.3)
        t.at("a hundred correct", FadeIn(ok(VGroup(*[Square(.36, color=PLACE, stroke_width=4).move_to([-4.4 + .48 * (i % 20), .7 - .48 * (i // 20), 0]) for i in range(100)]))))
        t.at("you cannot compare", FadeIn(T("100 good answers, none is a twin", 0, -2.3, 48, BAD)))

    def p_limit_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("D part looks", "D: looks at the measurement", RATE), ("the I part stops", "I: stops at the limit", BEST), ("the order is written", "the order: written down", EST)], 0, 1.3, 1.3, 54)

    # ============================================================ 5 - digits
    def p_digits_1(self, t):
        g, P_ = self.ruler(.4)
        self.show([FadeIn(T("a strange ruler", 0, 2.0, 52, PLACE))], rt=.3)
        t.at("a fixed number of marks", FadeIn(g))
        t.at("the marks are close", FadeIn(T("close", -5.4, -.4, 42)))
        t.at("the wider the gaps", FadeIn(T("wide gaps", 4.6, -.4, 42, BAD)), FadeIn(ok(DoubleArrow([P_(14), .15, 0], [P_(16), .15, 0], buff=0, color=BAD, stroke_width=7, tip_length=.2))))

    def p_digits_2(self, t):
        self.show([], rt=.1)
        t.at("called double", FadeIn(self.mono("double", -3.4, 1.5, 60, BEST)))
        t.at("fifty three bits", FadeIn(T("53 bits", -3.4, .3, 48)))
        t.at("sixteen digits", FadeIn(T("16 digits", -3.4, -.6, 52, BEST)))
        t.at("called float", FadeIn(self.mono("float", 3.4, 1.5, 60, EST)))
        t.at("twenty four bits", FadeIn(T("24 bits", 3.4, .3, 48)))
        t.at("seven digits", FadeIn(T("7 digits", 3.4, -.6, 52, EST)))

    def p_digits_3(self, t):
        self.show([FadeIn(self.mono("1234567", 0, .9, 100, EST))], rt=.2)
        t.at("the problem", FadeIn(T("where is the problem?", 0, -1.2, 58, EST)))

    def p_digits_4(self, t):
        self.show([FadeIn(self.chip((-4.6, .9), .9, EST, "float"))], rt=.2)
        t.at("something tiny to something", FadeIn(ok(Circle(1.5, stroke_width=0, fill_color=PLACE, fill_opacity=1).move_to([1.0, .3, 0]))), FadeIn(T("+", 3.2, .3, 80)), FadeIn(Dot([4.4, .3, 0], radius=.07, color=PUSH)))
        t.at("A thousand times", FadeIn(T("1000 times a second, for hours", 0, -2.1, 48, BAD)))

    def p_digits_5(self, t):
        self.show([FadeIn(self.clock((-4.6, .2), .02, 1.3))], rt=.2)
        t.at("in each step", FadeIn(self.code(["float t = 0;", "t = t + 0.001f;"], (2.0, .9), 46)))
        t.at("one millisecond", FadeIn(T("every millisecond", 2.0, -.8, 46, GREY_A)))
        t.at("We let it run", FadeIn(T("now wait ...", 2.0, -2.0, 50, EST)))

    def clockplot(self):
        g, P = self.graph((0, 10), (0, 10.5), (3, 6, 9), xname="real time (h)", yname="float clock (h)", o=(-5.4, -2.2), w=7.0, h=4.3)
        x = np.append(REAL, 10 * 3600.) / 3600
        y = np.append(SHOWN, SHOWN[-1]) / 3600
        return VGroup(ok(g), ok(DashedLine(P(0, 0), P(10, 10), color=GREY_B, stroke_width=4))), P, x, y

    def part(self, P, x, y, a, b, c):
        X = np.linspace(a, b, 60)
        return ok(self.curve(P, X, np.interp(X, x, y), c, 9))

    def p_digits_6(self, t):
        g, P, x, y = self.clockplot()
        self.show([FadeIn(g), Create(self.part(P, x, y, 0, 4, PUSH))], rt=1.5)
        t.at("a minute slow", FadeIn(T("1 h: 70 s slow", 4.6, 1.8, 46, BAD)))
        t.at("falls between two marks", FadeIn(T("rounded down,", 4.6, .5, 42)), FadeIn(T("each time", 4.6, -.1, 42)))
        t.at("worst kind of error", FadeIn(T("same sign: worst", 4.6, -1.4, 42, BAD)))
        assert f"{3600 - np.interp(1, x, y) * 3600:.0f}" == "70"

    def p_digits_7(self, t):
        g, P, x, y = self.clockplot()
        self.show([FadeIn(g), FadeIn(self.part(P, x, y, 0, 4, PUSH))], rt=.2)
        t.at("it's suddenly fast", Create(self.part(P, x, y, 4, REAL[-1] / 3600, BAD)), FadeIn(T("5 h: too fast", 4.6, 1.8, 46, BAD)), rt=1.4)
        t.at("It stops", Create(self.part(P, x, y, REAL[-1] / 3600, 10, BAD)), FadeIn(T("7 h: it stops", 4.6, .3, 52, BAD)), rt=1.2)

    def p_digits_8(self, t):
        self.show([FadeIn(self.clock((-4.2, .2), .75, 1.6)), FadeIn(self.mono("t = t + 0.001f;", 2.4, 1.2, 46))], rt=.3)
        t.at("How can a clock", FadeIn(T("adding, and standing still?", 2.2, -.8, 44, EST)))

    def p_digits_9(self, t):
        self.show([], rt=.1)
        y = .3
        marks = ok(VGroup(Line([-6.0, y, 0], [6.0, y, 0], color=PLACE, stroke_width=6), *[Line([x, y - .4, 0], [x, y + .4, 0], color=PLACE, stroke_width=8) for x in (-4.0, 4.0)]))
        t.at("four milliseconds", FadeIn(marks), FadeIn(ok(DoubleArrow([-3.9, -.6, 0], [3.9, -.6, 0], buff=0, color=PLACE, stroke_width=6, tip_length=.25))), FadeIn(T("gap: 4 ms", 0, -1.1, 46, PLACE)))
        t.at("You add one", FadeIn(self.vec((-4.0, .95), 0, 2.0, PUSH, 13)), FadeIn(T("+ 1 ms", -3.0, 1.6, 46, PUSH)))
        t.at("the nearest mark is", FadeIn(ok(CurvedArrow([-2.0, .8, 0], [-3.85, .5, 0], color=BAD, stroke_width=9, angle=-1.3))), FadeIn(T("back again", .3, .95, 44, BAD)))
        t.at("called absorption", FadeIn(T("absorption", 0, -2.3, 58, EST)))

    def p_digits_10(self, t):
        self.show([], rt=.1)
        t.at("the time now", FadeIn(tex(r"\Delta t = t_{\rm now} - t_{\rm before}", size=96).move_to([0, 1.5, 0])))
        t.at("Then the time step", FadeIn(tex(r"\Delta t = 0", size=110, color=BAD).move_to([-3.2, -.4, 0])))
        t.at("you divide by it", FadeIn(tex(r"\frac{1}{\Delta t}", size=110, color=BAD).move_to([3.2, -.4, 0])))
        t.at("at the door", FadeIn(T("check it at the door", 0, -2.2, 50, BEST)))

    def p_digits_11(self, t):
        self.show([], rt=.1)
        t.at("You count", FadeIn(self.code(["ticks = ticks + 1;"], (0, 1.6), 50, None, BEST)))
        t.at("have no gaps", FadeIn(ok(VGroup(Line([-6, .1, 0], [6, .1, 0], color=BEST, stroke_width=6), *[Line([-6 + .5 * i, -.1, 0], [-6 + .5 * i, .3, 0], color=BEST, stroke_width=5) for i in range(25)]))), FadeIn(T("whole numbers: no gaps", 0, -.7, 46, BEST)))
        t.at("eighty six million", FadeIn(self.mono("86 400 000 + 1 = 86 400 001", 0, -2.0, 46)))

    def p_digits_12(self, t):
        self.show([FadeIn(self.clock((-4.4, .3), .1, 1.4))], rt=.2)
        t.at("count in whole numbers", FadeIn(T("the desert: whole numbers, too", 1.9, 1.3, 42)))
        t.at("why did it go", FadeIn(T("so why?", 1.9, -.6, 70, EST)))

    def p_digits_13(self, t):
        self.show([], rt=.1)
        t.at("somebody needs seconds", FadeIn(T("count", -5.0, 1.8, 46, BEST)), FadeIn(T("× 0.1 = seconds", -.8, 1.8, 46)))
        t.at("what one third is", FadeIn(self.mono("1/3  = 0.333333...", -.8, .6, 46, GREY_A)))
        t.at("It was cut off", FadeIn(self.mono("0.1 -> 0.0999999046", -.8, -.5, 46, BAD)))
        t.at("The count was right", FadeIn(T("count: right", -3.4, -2.0, 48, BEST)))
        t.at("the translation was", FadeIn(T("translation: wrong", 3.0, -2.0, 48, BAD)))

    def p_digits_14(self, t):
        g, P = self.graph((0, 110), (0, .4), (.1, .2, .3), xname="hours", yname="error of the clock (s)", o=(-5.4, -2.1), w=7.4, h=4.0)
        self.show([FadeIn(ok(g)), Create(self.curve(P, [0, 110], [0, REST * 36000 * 110], BAD, 9))], rt=1.0)
        t.at("After eight hours", FadeIn(Dot(P(8, REST * 288000), radius=.13, color=WHITE)), FadeIn(T("8 h: a fifth", 4.4, .1, 42)))
        t.at("After one hundred", FadeIn(Dot(P(100, REST * 3.6e6), radius=.13, color=WHITE)), FadeIn(T("100 h: deadly", 4.5, 2.0, 42, BAD)))
        t.at("very long run times", FadeIn(T("“very long”?", 4.4, -1.2, 42, GREY_A)))

    def p_digits_15(self, t):
        self.show([], rt=.1)
        t.at("Count in whole", FadeIn(T("1  count in whole numbers", 0, 1.5, 54, BEST)))
        t.at("subtract the two counts", FadeIn(T("2  subtract first, then translate", 0, .2, 54, EST)))
        t.at("the error stays small", FadeIn(tex(r"(n_{\rm now} - n_{\rm before})\cdot 0.001", size=84).move_to([0, -1.5, 0])))

    def p_digits_16(self, t):
        self.show([], rt=.1)
        t.at("its length changes", FadeIn(tex(r"\|q\| = 1.0000001", size=90, color=EST).move_to([0, 1.5, 0])))
        t.at("a square root", FadeIn(tex(r"\frac{q}{\sqrt{\ \cdots\ }}", size=100).move_to([-3.4, -.6, 0])), FadeIn(T("slow", -3.4, -2.2, 46, BAD)))
        t.at("a pretty trick", FadeIn(T("without a root?", 3.2, -.4, 50, BEST)))
        t.at("derivation D five", FadeIn(T("D5", 3.2, -1.4, 60, EST)))

    def p_digits_17(self, t):
        self.show([], rt=.1)
        self.rows(t, [("about seven digits", "float: 7 digits", EST), ("it can disappear", "large + tiny = large", BAD), ("count time in whole", "time: whole numbers", BEST), ("test as long as", "test as long as you fly", WHITE)], 0, 1.7, 1.2, 54)

    # ============================================================ 6 - twins
    def p_twin_1(self, t):
        self.show([FadeIn(T("it compiles, it runs", 0, 1.8, 54, GREY_A))], rt=.3)
        t.at("read the code very", FadeIn(self.man_((-3.4, -.4), 1.8, EST)), FadeIn(self.code(["x = ...", "y = ..."], (.4, -.3), 44)))
        t.at("reads over it", FadeIn(T("you read over", 4.4, 0, 44, BAD)), FadeIn(T("your mistakes", 4.4, -.7, 44, BAD)))

    def b2b(self):
        a, b = self.block("Python", (0, 1.3), PLACE, 3.4, 1.3, 48), self.block("C code", (0, -1.3), EST, 3.4, 1.3, 48)
        i = self.block("same\ninputs", (-5.0, 0), WHITE, 2.4, 1.6, 42)
        return i, a, b, [ok(arrow2([-3.7, s * .3, 0], [-1.85, s * 1.1, 0], WHITE, sw=7, tip=.25)) for s in (1, -1)], [ok(arrow2([1.85, s * 1.1, 0], [3.5, s * .3, 0], WHITE, sw=7, tip=.25)) for s in (1, -1)], T("= ?", 4.7, 0, 80, EST)

    def p_twin_2(self, t):
        i, a, b, u, v, e = self.b2b()
        self.show([], rt=.1)
        t.at("thousands of inputs", FadeIn(i))
        t.at("To the model", FadeIn(u[0]), FadeIn(a))
        t.at("to the C code", FadeIn(u[1]), FadeIn(b))
        t.at("we compare each number", *[FadeIn(m) for m in v], FadeIn(e))

    def p_twin_3(self, t):
        x = np.linspace(-6, 6, 200)
        self.show([FadeIn(ok(VMobject(color=PLACE, stroke_width=8).set_points_as_corners([[a, .9 + .5 * np.sin(1.4 * a), 0] for a in x])))], rt=.4)
        t.at("Beautiful, normal", FadeIn(T("only beautiful ones?", 0, -1.3, 58, EST)))

    def p_twin_4(self, t):
        self.show([FadeIn(T("mistakes live at the edges", 0, 2.1, 50, EST))], rt=.2)
        t.at("goes into its limit", FadeIn(self.card(["into the limit", "and out"], (-4.2, .4, 0), 3.9, 40, PUSH)))
        t.at("the doorkeeper refuses", FadeIn(self.card(["refused at", "the door"], (0, .4, 0), 3.7, 40, MEAS)))
        t.at("whole box of nonsense", FadeIn(self.card([Text("NaN  inf", font=MONO, font_size=38), Text("dt = 0", font=MONO, font_size=38), Text("q = 0", font=MONO, font_size=38)], (4.2, .2, 0), 3.7, 40, BAD)))

    def p_twin_5(self, t):
        self.show([], rt=.1)
        t.at("the fifteenth digit", FadeIn(self.mono("0.42713509618824 1", -.6, 1.4, 54, PLACE)), FadeIn(self.mono("0.42713509618824 3", -.6, .3, 54, EST)))
        t.at("Is that a mistake", FadeIn(T("a mistake?", 0, -1.6, 62, EST)))

    def p_twin_6(self, t):
        self.show([], rt=.1)
        a, b = (.1 * .2) * .3, .1 * (.2 * .3)
        assert a != b
        t.at("in which order you", FadeIn(tex(r"(a\,b)\,c \ =\ a\,(b\,c)", size=90).move_to([0, 1.7, 0])), FadeIn(T("at school", 5.0, 1.7, 38, GREY_A)))
        t.at("For a computer", FadeIn(self.mono(f"(0.1*0.2)*0.3 = {a!r}", 0, .4, 38, PLACE)), FadeIn(self.mono(f"0.1*(0.2*0.3) = {b!r}", 0, -.5, 38, EST)))
        t.at("rounds after each step", FadeIn(T("rounded after each step", 0, -1.9, 50, BAD)))

    def scale_(self, y=-.2):
        """Differences between twins: from 1e-17 to 1e-5."""
        X = lambda v: -5.6 + 11.2 * (np.log10(v) + 17) / 12  # noqa: E731
        g = VGroup(Line([-5.8, y, 0], [5.8, y, 0], color=GREY_B, stroke_width=6))
        for e in range(-16, -4, 2):
            g.add(Line([X(10.0 ** e), y - .15, 0], [X(10.0 ** e), y + .15, 0], color=GREY_B, stroke_width=5), tex(rf"10^{{{e}}}", size=44, color=GREY_A).move_to([X(10.0 ** e), y - .6, 0]))
        return ok(g), X

    def p_twin_7(self, t):
        g, X = self.scale_()
        self.show([FadeIn(g)], rt=.3)
        t.at("A line, and", FadeIn(ok(DashedLine([0, -1.5, 0], [0, 1.9, 0], color=EST, stroke_width=8))))
        t.at("is rounding", FadeIn(T("rounding", -3.0, 1.2, 50, BEST)))
        t.at("is a mistake", FadeIn(T("a mistake", 3.0, 1.2, 50, BAD)))
        t.at("where do you draw", FadeIn(T("where?", 0, -2.3, 56, EST)))

    def p_twin_8(self, t):
        g, X = self.scale_()
        self.show([FadeIn(g)], rt=.2)
        dot = lambda v, c: ok(VGroup(Dot([X(v), -.2, 0], radius=.2, color=c), Line([X(v), 0, 0], [X(v), .8, 0], color=c, stroke_width=6)))  # noqa: E731
        t.at("the order of one", FadeIn(dot(D_ORDER, BEST)), FadeIn(T("another order", X(D_ORDER) + .5, 1.2, 42, BEST)))
        t.at("the whole thing in float", FadeIn(dot(D_FLOAT, BAD)), FadeIn(T("in float", X(D_FLOAT), 1.2, 42, BAD)))
        t.at("more than a billion", FadeIn(T("a billion times larger", 0, -2.0, 48, EST)))

    def p_twin_9(self, t):
        g, X = self.scale_()
        self.show([FadeIn(g), *[FadeIn(Dot([X(v), -.2, 0], radius=.2, color=c)) for v, c in ((D_ORDER, BEST), (D_FLOAT, BAD))]], rt=.2)
        t.at("the line", FadeIn(T("where is the line?", 0, 1.6, 58, EST)))

    def p_twin_10(self, t):
        g, X = self.scale_()
        self.show([FadeIn(g), *[FadeIn(Dot([X(v), -.2, 0], radius=.2, color=c)) for v, c in ((D_ORDER, BEST), (D_FLOAT, BAD))]], rt=.1)
        t.at("the ninth place", FadeIn(ok(DashedLine([X(1e-9), -.15, 0], [X(1e-9), 1.5, 0], color=EST, stroke_width=9))), FadeIn(tex(r"10^{-9}", size=80, color=EST).move_to([X(1e-9), 2.0, 0])))
        t.at("you chase ghosts", FadeIn(T("too low: ghosts", -3.2, -1.9, 46, PLACE)))
        t.at("a real mistake walks", FadeIn(T("too high: blind", 3.4, -1.9, 46, BAD)))

    def p_twin_11(self, t):
        self.show([], rt=.1)
        t.at("The same C code", FadeIn(self.block("C code", (-3.8, 1.2), EST, 3.4, 1.3, 48)), FadeIn(self.block("C code", (-3.8, -.8), EST, 3.4, 1.3, 48)), FadeIn(T("same input, twice", -3.6, -2.2, 42, GREY_A)))
        t.at("to the last bit", FadeIn(T("=", 0, .2, 110, BEST)), FadeIn(T("equal to the last bit", 3.6, 1.2, 40, BEST)))
        t.at("there's a secret", FadeIn(T("not equal:", 3.6, -.3, 44, BAD)), FadeIn(T("a secret inside", 3.6, -1.0, 44, BAD)))

    def p_twin_12(self, t):
        self.show([], rt=.1)
        t.at("called fast math", FadeIn(self.mono("-ffast-math", 0, 2.0, 56, BAD)))
        t.at("there is no nan", FadeIn(T("“there is no NaN”", 0, .9, 50)))
        t.at("throw away your guard", FadeIn(self.door((-3.4, -1.1), .85, True)), FadeIn(self.man_((-1.6, -1.5), 1.2, GREY_D)), FadeIn(self.x_((-1.6, -1.3), BAD, .45, 12)))
        t.at("come in", FadeIn(self.mono("isfinite(NaN): yes", 3.0, -1.2, 40, BAD)))

    def p_twin_13(self, t):
        self.show([], rt=.1)
        t.at("Show me all warnings", FadeIn(self.mono("-Wall -Wextra -pedantic", 0, 1.6, 50, BEST)))
        t.at("not a single one", FadeIn(T("warnings left: 0", 0, .1, 60, BEST)))
        t.at("counts as a mistake", FadeIn(T("a warning = a mistake", 0, -1.6, 50, BAD)))

    def p_twin_14(self, t):
        self.show([], rt=.1)
        t.at("You keep them", FadeIn(T("green tests: keep them for ever", 0, 2.0, 50, BEST)))
        b, a = self.chain(["on the desk", "like the real chip", "the real one"], 0, -4.5, 4.5, 3.8, 1.4, 32, [PLACE, EST, PUSH])
        t.at("ran again after", FadeIn(b[0]))
        t.at("a processor like", FadeIn(a[0]), FadeIn(b[1]))
        t.at("the real flight electronics", FadeIn(a[1]), FadeIn(b[2]))
        t.at("they found other things", FadeIn(T("each step finds other mistakes", 0, -1.8, 46, GREY_A)))

    def p_twin_15(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The same inputs", "same inputs, also the ugly ones", WHITE), ("A tolerance between", "a line between rounding and mistakes", EST), ("no difference at all", "run twice: no difference at all", BEST)], 0, 1.3, 1.3, 50)

    # ============================================================ recap
    def p_recap_1(self, t):
        a, b = self.twins(.9)
        self.show([], rt=.1)
        t.at("The Python model", FadeIn(a), FadeIn(T("what we want", -3.7, -.4, 44, PLACE)))
        t.at("The C code is", FadeIn(b), FadeIn(T("what can fly", 3.7, -.4, 44, EST)))
        t.at("the contract between", FadeIn(T("the contract: every detail", 0, -1.8, 50, BEST)))

    def p_recap_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("All memory is there", "all memory before the start", EST), ("Nothing calls itself", "no recursion", RATE), ("each loop ends", "each loop ends", PUSH), ("nothing is secret", "no secrets", BAD), ("everybody says", "always a status", BEST)], 0, 1.8, .98, 50)

    def p_recap_3(self, t):
        self.show([], rt=.1)
        self.rows(t, [("stopped at the door", "nonsense: stop it at the door", BAD), ("The D part looks", "D: the measurement", RATE), ("The I part stops", "I: stops at the limit", BEST)], 0, 1.3, 1.3, 54)

    def p_recap_4(self, t):
        g, P_ = self.ruler(1.0)
        self.show([], rt=.1)
        t.at("Numbers have gaps", FadeIn(g))
        t.at("Count time", FadeIn(T("time: whole numbers", 0, -.2, 54, BEST)))
        t.at("compare the twins", FadeIn(T("compare the twins", 0, -1.6, 54, EST)))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Read the contract", "1  read the contract", EST), ("write the functions", "2  write the functions", BEST), ("the derivations", "3  derive D5 and D6", PUSH)], -3.0, 1.3, 1.3, 56, True)

    def p_recap_6(self, t):
        self.show([], rt=.1)
        t.at("A hundred flights", FadeIn(ok(VGroup(*[Dot([-5.4 + .5 * (i % 10), 1.8 - .42 * (i // 10), 0], radius=.14, color=BEST) for i in range(100)]))), FadeIn(T("100 good flights", -3.2, -2.7, 42, BEST)))
        t.at("Can you now promise", FadeIn(T("safe?", 3.4, 1.2, 80, EST)))
        t.at("How sure", FadeIn(T("how sure?", 3.4, -.5, 60, EST)))
