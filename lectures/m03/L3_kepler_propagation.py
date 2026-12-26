"""m03.L3 - Kepler's equation and propagation: the pictures.

The words are in L3_kepler_propagation.script.md. Each method
``p_<chapter>_<n>`` draws one passage of it (see gnclab/lecture_kit.py). Every
number on screen is computed here from the same values that the script speaks,
and is asserted.

Examiner rule: this lecture does not show the relation between tan(E/2) and nu
(derivation D5), the Newton step for Kepler's equation in one line (D6), the
coefficient f in terms of a, r0 and the change of E (D7), a safe start value for
Newton (task of the lesson), or the conservation law behind the check with f and
g, and it does not answer the check-yourself questions.

Orbits are drawn to scale. Sources: L3_kepler_propagation.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

# ---------------------------------------------------------------------------- numbers
MOL = Conic.radii(RE + 1794, RE + 38567)                             # the example of the lecture
EE, HOUR = MOL.e, 3600 / MOL.T                                       # one hour as a fraction of the period
deg = np.degrees
assert round(MOL.T / 3600) == 12 and round(EE, 2) == .69 and round(360 * HOUR) == 30
NU_H = [deg(MOL.nu(k * HOUR)) for k in range(4)]
assert [round(b - a) for a, b in zip(NU_H, NU_H[1:])] == [114, 26, 14]
E3, NU3 = MOL.ecc(.25), MOL.nu(.25)
assert round(deg(NU3)) == 154 and round(MOL.a * (1 - EE * np.cos(E3)) - RE, -4) == 30000 and 2.9 < .25 / HOUR < 3.1
UPPER = .5 + EE / PI
assert 8.5 < UPPER * MOL.T / 3600 < 8.7
M90 = 90 - deg(EE)                                                   # the clock when E is 90 degrees
assert round(deg(EE)) == 40 and round(M90) == 50 and abs(M90 / 360 * MOL.T / 60 - 100) < 1.0


def newton(M, e, E, n):
    """The guesses of Newton's method. The step itself is not shown in the lecture."""
    out = [E]
    for _ in range(n):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        out.append(E)
    return out


GOOD = newton(PI / 2, EE, PI / 2, 5)
assert np.allclose(np.round(deg(GOOD), 1)[:3], [90, 129.7, 123.3]) and np.allclose(np.round(deg(GOOD), 2)[3:], 123.19)
BAD = newton(.05, .99, .05, 11)
assert [round(x) for x in deg(BAD)[:4]] == [3, 255, 10, 116] and round(deg(BAD[-1])) == 37 and abs(BAD[9] - BAD[8]) < 1e-4 < abs(BAD[8] - BAD[7])
assert 4 < 48 * HOUR < 4.1


def h_of(M, e=2.0):
    """The hyperbolic anomaly by bisection."""
    a, b = 0.0, 20.0
    for _ in range(80):
        c = (a + b) / 2
        a, b = (c, b) if e * np.sinh(c) - c < M else (a, c)
    return a


assert round(h_of(10), 1) == 2.5 and round(h_of(20), 1) == 3.1 and np.sinh(20) > 2e8 and np.log(np.finfo(float).max) < 800


def fg(f):
    """f and g (s) after the fraction f of a period since periapsis."""
    r, v = MOL.pos(MOL.nu(f)), MOL.vel(MOL.nu(f))
    vp = MOL.vel(0)[1]
    return r[0] / MOL.rp, r[1] / vp, v[0] / MOL.rp, v[1] / vp


F1, F10, F3 = fg(60 / MOL.T), fg(600 / MOL.T), fg(3 * HOUR)
assert round(F1[0], 2) == 1.0 and round(F1[1]) == 60 and round(F10[0], 2) == .88 and round(F3[0], 1) == -4.0
assert all(np.isclose(a * d - c * b, 1) for a, b, c, d in (F1, F10, F3))

MC, EC, NUC = "#ffb35c", "#5fd7c8", VEC                               # mean, eccentric and true anomaly
R_, V_ = r"\mathbf r", r"\mathbf v"
C_, K_ = np.array([-3.4, -.2, 0.0]), 1.0e-4                           # centre of the ellipse and scale
FOC = C_ + [MOL.a * EE * K_, 0, 0]
A_, B_ = MOL.a * K_, MOL.b * K_


class Lecture(OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    ON = On(MOL, FOC, K_)

    def base(self, color=GREY_B, earth=True):
        return VGroup(*([self.globe(self.ON.o, RE * K_)] if earth else []), self.ON.path(color, 6))

    def craft(self, f, k=1.1):
        """The satellite, live. f: tracker, fraction of the period."""
        return self.fly(self.ON, f, k)

    def ang(self, o, a, r, color, s=None, size=60, a0=0.0, off=.3):
        """The arc of an angle with its symbol."""
        q = np.linspace(a0, a, 50)
        g = VGroup(VMobject(color=color, stroke_width=8).set_points_as_corners([o + r * np.array([np.cos(x), np.sin(x), 0]) for x in q]))
        if s:
            m = (a0 + a) / 2
            g.add(tex(s, size=size, color=color).move_to(o + (r + off) * np.array([np.cos(m), np.sin(m), 0])))
        return g

    def partner(self, E):
        return C_ + A_ * np.array([np.cos(E), np.sin(E), 0])

    def place(self, E):
        return C_ + np.array([A_ * np.cos(E), B_ * np.sin(E), 0])

    def circ(self, color=EC):
        return DashedVMobject(Circle(A_, color=color, stroke_width=5).move_to(C_), num_dashes=60)

    def clock(self, f, o=(3.6, -.3), R=1.6, live=True):
        """A clock with one hand: the mean anomaly. Zero is on the right."""
        o = np.array([*o, 0.0])
        face = VGroup(Circle(R, color=MC, stroke_width=6).move_to(o), *[Line(o + .86 * R * np.array([np.cos(x), np.sin(x), 0]), o + R * np.array([np.cos(x), np.sin(x), 0]), color=MC, stroke_width=5) for x in np.arange(0, TAU, PI / 2)])

        def hand():
            x = TAU * f.get_value()
            return arrow2(o, o + .82 * R * np.array([np.cos(x), np.sin(x), 0]), MC, 10, .3)
        return face, always_redraw(hand)

    def run(self, f, get, at, sym, color, size=56, d=0, unit_="°"):
        """A line of the form symbol = running number."""
        x, y = at
        m = DecimalNumber(get(), num_decimal_places=d, font_size=size, color=color, group_with_commas=False)
        m.add_updater(lambda z: z.set_value(get()).move_to([x + 1.55, y, 0], aligned_edge=RIGHT))
        m.move_to([x + 1.55, y, 0], aligned_edge=RIGHT)
        return VGroup(tex(sym + " =", size=size, color=color).move_to([x - .2, y, 0], aligned_edge=RIGHT), m, txt(unit_, 40, color).move_to([x + 1.65, y + (.05 if unit_ == "°" else 0), 0], aligned_edge=LEFT))

    def eq(self, size=96, at=(0, .2)):
        return self.num(["M", "=", "E", "-", r"e\,\sin E"], {0: MC, 2: EC, 4: EC}, size, at)

    # ============================================================ opening
    def p_open_1(self, t):
        f = ValueTracker(0)
        s = self.craft(f)
        self.show([FadeIn(self.base(GREY_D)), FadeIn(s), FadeIn(T("Molniya", 3.5, 2.0, 44, VEC))], rt=.7)
        self.add(s)
        t.at("Its orbit is long", f.animate(rate_func=linear).set_value(.1), rt=1.4)
        t.at("eighteen hundred kilometres", FadeIn(T("lowest: 1800 km", 3.5, .9, 38)), f.animate(rate_func=linear).set_value(.3), rt=1.8)
        t.at("almost forty thousand", FadeIn(T("highest: almost 40 000 km", 3.4, .1, 34)), f.animate(rate_func=linear).set_value(.5), rt=1.6)
        t.at("twelve hours", FadeIn(T("one round: 12 hours", 3.5, -.9, 40, MC)), f.animate(rate_func=linear).set_value(.99), rt=1.6)
        self.stop(s)

    def dish(self, at, turn, k=1.0):
        a = VMobject(color=GREY_A, stroke_width=8).set_points_smoothly([[.25 * x * x - .1, x * .75, 0] for x in np.linspace(-1, 1, 15)])
        g = VGroup(a, Line([-.1, 0, 0], [.55, 0, 0], color=GREY_A, stroke_width=6), Dot([.6, 0, 0], radius=.08, color=VEC))
        g.scale(k, about_point=ORIGIN).rotate(turn, about_point=ORIGIN).shift(np.array([*at, 0]))
        return VGroup(Polygon([at[0] - .35, at[1] - 1.1, 0], [at[0] + .35, at[1] - 1.1, 0], [at[0], at[1], 0], color=GREY_B, fill_color=GREY_D, fill_opacity=1, stroke_width=4), g)

    def p_open_2(self, t):
        self.show([FadeIn(Line([-6.4, -2.0, 0], [6.4, -2.0, 0], color=GREY_B, stroke_width=5)), FadeIn(self.dish((-3.2, -.9), 70 * D, 1.3))], rt=.6)
        t.at("exactly three hours ago", FadeIn(T("lowest point: 3 hours ago", 2.6, 1.2, 42, MC)))
        t.at("In which direction", FadeIn(T("Where is it now?", 2.6, .2, 48, VEC)))

    def ghost(self):
        return self.ON.at(PI / 2)

    def p_open_3(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(Dot(self.ON.at(0), radius=.13, color=WHITE))], rt=.6)
        t.at("a quarter of the time", FadeIn(T("3 h of 12 h: a quarter", 3.4, 1.4, 40, MC)))
        p = self.ghost()
        t.at("a quarter of the way", FadeIn(self.ang(self.ON.o, PI / 2, .8, GREY_A)), FadeIn(DashedLine(self.ON.o, p, color=GREY_A, stroke_width=5)), FadeIn(Circle(.22, color=GREY_A, stroke_width=5).move_to(p)), FadeIn(T("90°?", 3.4, .4, 48)))
        t.at("into empty space", FadeIn(T("empty space", 3.4, -.8, 44, RED)))

    def p_open_4(self, t):
        p, q = self.ghost(), self.ON.at(NU3)
        self.show([FadeIn(self.base(GREY_D)), FadeIn(Circle(.22, color=GREY_D, stroke_width=5).move_to(p))], rt=.6)
        t.at("one hundred and fifty four", FadeIn(Line(self.ON.o, q, color=NUC, stroke_width=6)), FadeIn(self.ang(self.ON.o, NU3, .85, NUC)), FadeIn(sat(q, 1.2, NU3)), FadeIn(T("154°", 3.4, .8, 64, NUC)))
        t.at("three more hours", FadeIn(Dot(self.ON.at(PI), radius=.13, color=MC)), FadeIn(T("3 more hours to the top", 3.4, -.5, 40, MC)))

    def p_open_5(self, t):
        self.show([HD("Johannes Kepler and the planet Mars")], rt=.6)
        mars = Conic(1.0, .0934)
        on = On(mars, (-3.2, -.5), 2.1)
        f = ValueTracker(.05)
        d = always_redraw(lambda: Dot(on.at(mars.nu(f.get_value())), radius=.15, color="#ff7a50"))
        t.at("the planet Mars", FadeIn(Circle(.32, color="#ffd24a", fill_color="#ffd24a", fill_opacity=1).move_to(on.o)), FadeIn(d))
        self.add(d)
        t.at("the orbit is an ellipse", Create(on.path(GREY_B, 5)), FadeIn(T("an ellipse", 3.4, .9, 44)), f.animate(rate_func=linear).set_value(.3), rt=1.8)
        t.at("where Mars is", FadeIn(T("But where on it?", 3.4, -.3, 42, VEC)), f.animate(rate_func=linear).set_value(.75), rt=3)
        self.stop(d)

    def p_open_6(self, t):
        g, ar = self.flow([("time",), ("?",), ("place",)], .6, (MC, WHITE, NUC), 3.0, 46)
        self.show([HD("what we want")], rt=.6)
        t.at("You give me a time", FadeIn(g[0]))
        t.at("I tell you the place", FadeIn(ar), FadeIn(g[1:]))
        t.at("This is called propagation", FadeIn(T("propagation", 0, -1.5, 54, VEC)))

    def p_open_7(self, t):
        self.goals(t, ["equal areas in equal times", "the true anomaly ν", "the period, which depends only on a"], ["The law of equal areas", "The true anomaly", "And the period"], "what you need from before", 40)

    def p_open_8(self, t):
        self.goals(t, ["explain the three anomalies", "solve Kepler's equation safely", "carry position and velocity forward"], ["Explain the three angles", "Solve Kepler's equation", "And carry position"], "after this lecture, you can", 40)

    # ============================================================ 1 the obvious way fails
    def p_uneven_1(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        m = [self.ON.at(MOL.nu(k / 12)) for k in range(12)]
        t.at("put a mark every hour", LaggedStart(*[FadeIn(Dot(p, radius=.12, color=MC)) for p in m], lag_ratio=.15), FadeIn(T("one mark every hour", 3.5, 1.5, 38, MC)), rt=2)
        t.at("the line to the satellite is short", LaggedStart(*[FadeIn(Line(self.ON.o, p, color=GREY_B, stroke_width=4)) for p in m], lag_ratio=.1), rt=1.6)
        t.at("it has to turn fast", FadeIn(T("near: fast", 3.5, .4, 40)), FadeIn(T("far: slow", 3.5, -.4, 40)))

    def p_uneven_2(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        cols = (C1, C2, C3)
        for k, (cue, s) in enumerate((("In the first hour", "114°"), ("In the second hour", "26°"), ("In the third hour", "14°"))):
            a, b = MOL.nu(k * HOUR), MOL.nu((k + 1) * HOUR)
            q = np.linspace(a, b, 30)
            w = Polygon(self.ON.o, *[self.ON.at(x) for x in q], color=cols[k], fill_color=cols[k], fill_opacity=.5, stroke_width=4)
            t.at(cue, FadeIn(w), FadeIn(T(f"hour {k + 1}:", 2.6, 1.4 - .95 * k, 42, cols[k])), FadeIn(T(s, 4.5, 1.4 - .95 * k, 46, cols[k])))
        t.at("doesn't grow evenly", FadeIn(T("not even at all", 3.5, -1.8, 42, VEC)))

    def p_uneven_3(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        q = np.linspace(PI / 2, 3 * PI / 2, 80)
        P = [self.place(x) for x in q]
        t.at("The upper half of the ellipse", Create(VMobject(color=VEC, stroke_width=10).set_points_as_corners(P)), FadeIn(T("half of the way", 3.5, 1.2, 42, VEC)))
        t.at("more than eight and a half", FadeIn(T("8.6 of 12 hours", 3.5, .2, 48, MC)))
        t.at("It hangs above the country", FadeIn(VGroup(*[Dot(self.ON.at(MOL.nu(k / 12)), radius=.12, color=MC) for k in range(2, 11)])))

    def p_uneven_4(self, t):
        self.show([FadeIn(tex(r"t\ =\ \ldots\ \nu\ \ldots\ ?", size=120, color=VEC).move_to([0, .3, 0]))])

    def p_uneven_5(self, t):
        self.show([HD("how fast does ν change?")], rt=.6)
        t.at("The angular momentum h", FadeIn(self.num([r"\dot\nu", "=", r"\frac{h}{r^2}"], {0: NUC, 2: HC}, 100, (0, .8))))
        t.at("the distance depends on nu", FadeIn(self.num([r"\nu", r"\ \rightarrow\ ", "r", r"\ \rightarrow\ ", r"\dot\nu", r"\ \rightarrow\ ", r"\nu"], {0: NUC, 2: RC, 4: NUC, 6: NUC}, 76, (0, -1.0))))
        t.at("you'd have to add up", FadeIn(T("add up over all the time in between", 0, -2.3, 38, GREY_A)))

    def swept(self, f):
        """The swept area, live."""
        return always_redraw(lambda: self.ON.wedge(0, max(f.get_value(), .002), MC, .55))

    def p_uneven_6(self, t):
        f = ValueTracker(0)
        w, s = self.swept(f), self.craft(f)
        self.show([FadeIn(self.base(GREY_D)), FadeIn(T("not the angle ...", 3.5, 1.6, 42, GREY_A))], rt=.6)
        t.at("Ask how the area changes", FadeIn(w), FadeIn(s), FadeIn(T("... but the area", 3.5, .9, 46, MC)))
        self.add(w, s)
        o = np.array([1.9, -1.0, 0])
        bar = always_redraw(lambda: Rectangle(width=max(.02, 3.2 * f.get_value()), height=.5, color=MC, fill_color=MC, fill_opacity=.8, stroke_width=0).move_to(o, aligned_edge=LEFT))
        t.do(FadeIn(Rectangle(width=3.2, height=.5, color=GREY_B, stroke_width=4).move_to(o, aligned_edge=LEFT)), FadeIn(bar), rt=.4)
        self.add(bar)
        t.at("the area grows evenly", f.animate(rate_func=linear).set_value(.85), FadeIn(T("grows evenly", 3.5, -1.9, 40, MC)), rt=3)
        self.stop(w, s, bar)

    def p_uneven_7(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.5)
        t.at("the true anomaly runs fast", FadeIn(T("ν: fast, then slow", 3.5, 1.0, 42, NUC)))
        t.at("the area that the line sweeps", *[FadeIn(self.ON.wedge(k / 6, (k + 1) / 6, (MC, "#c77f2e")[k % 2], .6)) for k in range(6)], FadeIn(T("area: even", 3.5, .1, 42, MC)))
        t.at("our door to the time", FadeIn(T("the way to the time", 3.5, -1.2, 40)))

    # ============================================================ 2 the clock
    def two(self, f, nums=False):
        face, hand = self.clock(f)
        return self.base(GREY_D), self.craft(f), face, hand

    def p_clock_1(self, t):
        f = ValueTracker(0)
        b, s, face, hand = self.two(f)
        self.show([FadeIn(b), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("Imagine a hand", FadeIn(face), FadeIn(hand))
        self.add(hand)
        t.at("At the lowest point", FadeIn(T("0", 5.6, -.3, 46, MC)))
        t.at("When the satellite is back", f.animate(rate_func=linear).set_value(1), rt=4.5)
        self.stop(s, hand)

    def p_clock_2(self, t):
        f = ValueTracker(0)
        b, s, face, hand = self.two(f)
        self.show([FadeIn(face), FadeIn(hand), FadeIn(b), FadeIn(s)], rt=.6)
        self.add(s, hand)
        t.at("It's called the mean anomaly", FadeIn(VGroup(txt("mean anomaly", 42, MC), tex("M", size=72, color=MC)).arrange(RIGHT, buff=.35).move_to([3.6, 2.0, 0])))
        t.at("If one quarter", f.animate(rate_func=linear).set_value(.25), rt=1.5)
        t.at("ninety degrees", FadeIn(T("90°", 3.6, .75, 38, MC)))
        t.at("If half of the period", f.animate(rate_func=linear).set_value(.5), rt=1.5)
        t.at("one hundred and eighty degrees", FadeIn(T("180°", 1.4, -.3, 38, MC)))
        self.stop(s, hand)

    def p_clock_3(self, t):
        self.show([HD("the mean motion")], rt=.6)
        t.at("small n", FadeIn(tex("n", size=110, color=MC).move_to([-3.6, .2, 0])))
        t.at("One full turn, divided", FadeIn(tex(r"= \frac{2\pi}{T}", size=100).move_to([-1.3, .2, 0])))
        t.at("the square root of mu", FadeIn(tex(r"= \sqrt{\frac{\mu}{a^3}}", size=100).move_to([2.4, .2, 0])))
        t.at("only depends on the size", FadeIn(T("depends only on the size a", 0, -2.0, 40, RC)))

    def p_clock_4(self, t):
        self.show([HD("from the time to M")], rt=.6)
        t.at("n times the time", FadeIn(self.num(["M", "=", "n", r"\,(t - t_p)"], {0: MC, 2: MC}, 100, (0, 1.2))), FadeIn(T("time since the lowest point", 1.3, .2, 36, GREY_A)))
        t.at("thirty degrees per hour", FadeIn(T("30° per hour", -2.6, -1.2, 44, MC)))
        t.at("After three hours", FadeIn(T("3 hours: 90°", 2.8, -1.2, 44, MC)))

    def p_clock_5(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(sat(self.ON.at(NU3), 1.1, NU3 + .9))], rt=.6)
        t.at("points to ninety degrees", FadeIn(DashedVMobject(Circle(A_, color=MC, stroke_width=4).move_to(C_), num_dashes=60)), FadeIn(arrow2(C_, C_ + [0, .97 * A_, 0], MC, 10, .3)), FadeIn(tex("M", size=60, color=MC).move_to(C_ + [.45, 1.1, 0])))
        t.at("Is there anything", FadeIn(T("anything there?", 3.5, .6, 46, VEC)))

    def p_clock_6(self, t):
        self.show([HD("the mean anomaly")], rt=.6)
        t.at("there's nothing", FadeIn(T("M points at nothing.", 0, 1.3, 48)))
        t.at("It's time", FadeIn(T("It's time, written as an angle.", 0, .1, 52, MC)))
        t.at("so confusing for many", FadeIn(T("confusing, but very useful", 0, -1.3, 38, GREY_A)))

    def p_clock_7(self, t):
        f = ValueTracker(0)
        b, s, face, hand = self.two(f)
        self.show([FadeIn(face), FadeIn(hand), FadeIn(b), FadeIn(s)], rt=.6)
        self.add(s, hand)
        t.at("both are zero", FadeIn(Dot(self.ON.at(0), radius=.13, color=VEC)), FadeIn(T("0°", 5.65, -.3, 38, VEC)))
        t.at("And at the highest point", f.animate(rate_func=linear).set_value(.5), rt=1.6)
        t.at("one hundred and eighty degrees", FadeIn(Dot(self.ON.at(PI), radius=.13, color=VEC)), FadeIn(T("180°", 1.4, -.3, 38, VEC)))
        t.at("Everywhere else", f.animate(rate_func=linear).set_value(1.1), rt=1.4)
        t.at("the satellite is ahead", f.animate(rate_func=linear).set_value(1.25), FadeIn(T("way up: ahead", 3.6, 2.2, 38, NUC)), rt=1.6)
        t.at("On the way down", f.animate(rate_func=linear).set_value(1.8), FadeIn(T("way down: behind", 3.6, -2.6, 38, NUC)), rt=1.6)
        self.stop(s, hand)

    def p_clock_8(self, t):
        g, ar = self.flow([("time",), ("$M", "even clock"), ("place",)], .5, (WHITE, MC, NUC), 3.2, 40)
        self.show([FadeIn(g[0])], rt=.5)
        t.at("the mean anomaly is time", FadeIn(g[1]))
        t.at("Time gives you M", GrowArrow(ar[0]))
        t.at("What we still need", FadeIn(g[2]), FadeIn(ar[1]), FadeIn(tex("?", size=80, color=VEC).move_to(ar[1].get_center() + [0, .55, 0])))

    # ============================================================ 3 the circle
    def p_circle_1(self, t):
        self.show([FadeIn(self.base())], rt=.6)
        t.at("we draw a circle around", Create(Circle(A_, color=EC, stroke_width=6).move_to(C_)), FadeIn(T("a circle around it", 3.5, 1.4, 40, EC)), rt=1.4)
        t.at("It has the same centre", FadeIn(Dot(C_, radius=.1, color=EC)))
        t.at("Its radius is the semi major", FadeIn(self.span(C_, C_ + [-A_, 0, 0], RC, "$a", 0, 48, -1)), FadeIn(T("radius a", 3.5, .5, 40, RC)))

    def p_circle_2(self, t):
        self.show([FadeIn(Circle(A_, color=EC, stroke_width=4).move_to(C_).set_stroke(opacity=.5)), FadeIn(Line(C_ - [A_, 0, 0], C_ + [A_, 0, 0], color=GREY_D, stroke_width=4))], rt=.6)
        k = ValueTracker(1)
        c = always_redraw(lambda: Ellipse(2 * A_, 2 * A_ * k.get_value(), color=GREY_A, stroke_width=7).move_to(C_))
        t.at("If you press the circle flat", FadeIn(c), rt=.4)
        self.add(c)
        self.play(k.animate.set_value(B_ / A_), run_time=1.4)
        xs = np.radians([35, 60, 90, 120, 145])
        t.at("moves straight down", *[FadeIn(arrow2(self.partner(x), self.place(x), VEC, 6, .16)) for x in xs])
        t.at("the short half axis b", FadeIn(tex(r"\times\ \frac{b}{a}", size=96, color=VEC).move_to([3.5, .4, 0])))
        self.stop(c)

    def three(self, E, partner=True, center=True, nu=False, sat_=True, clean=False):
        """The satellite, its partner on the circle and the angles."""
        p, q = self.place(E), self.partner(E)
        g = VGroup()
        if partner:
            g.add(DashedLine([p[0], C_[1], 0], q, color=GREY_A, stroke_width=4), Dot(q, radius=.13, color=EC))
        if center:
            g.add(Line(C_, q, color=EC, stroke_width=6), Dot(C_, radius=.09, color=EC), self.ang(C_, E, .5, EC, None if clean else "E", 56))
        if nu:
            n = np.arctan2(p[1] - FOC[1], p[0] - FOC[0])
            g.add(Line(FOC, p, color=NUC, stroke_width=6), self.ang(FOC, n, .9, NUC), *([] if clean else [tex(r"\nu", size=56, color=NUC).move_to(FOC + [.42, .32, 0])]))
        if sat_:
            g.add(sat(p, 1.1, np.arctan2(B_ * np.cos(E), -A_ * np.sin(E))))
        return g

    EX = 62 * D

    def p_circle_3(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ())], rt=.6)
        t.at("has a partner on the circle", FadeIn(T("a partner on the circle", 3.5, 1.2, 38, EC)))
        p, q = self.place(self.EX), self.partner(self.EX)
        t.at("Take the satellite", FadeIn(sat(p, 1.2, 2.4)))
        t.at("go straight up", Create(DashedLine(p, q, color=GREY_A, stroke_width=5)))
        t.at("That's the partner", FadeIn(Dot(q, radius=.15, color=EC)), FadeIn(T("straight up", 3.5, .3, 38, GREY_A)))

    def p_circle_4(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ()), FadeIn(self.three(self.EX, center=False))], rt=.6)
        t.at("but from the centre", FadeIn(Line(C_, self.partner(self.EX), color=EC, stroke_width=6)), FadeIn(Dot(C_, radius=.1, color=EC)), FadeIn(T("seen from the centre", 3.5, 1.4, 38, EC)))
        t.at("The angle from the lowest point", FadeIn(self.ang(C_, self.EX, .5, EC, "E")))
        t.at("the eccentric anomaly", FadeIn(T("eccentric anomaly", 3.5, .4, 42)), FadeIn(tex("E", size=110, color=EC).move_to([3.5, -.9, 0])))

    def p_circle_5(self, t):
        self.show([FadeIn(VGroup(*[tex(s, size=140, color=c) for s, c in (("M", MC), ("E", EC), (r"\nu", NUC))]).arrange(RIGHT, buff=1.8).move_to([0, .8, 0])), FadeIn(txt("Why three?", 52, VEC).move_to([0, -1.0, 0]))])

    def p_circle_6(self, t):
        E = self.EX
        p, q = self.place(E), self.partner(E)
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ()), FadeIn(self.three(E))], rt=.6)
        t.at("the partner is at a times", FadeIn(Line(C_, [q[0], C_[1], 0], color=C1, stroke_width=9)), FadeIn(tex(r"a\cos E", size=72, color=C1).move_to([2.4, 1.9, 0])))
        t.at("at a times sine E", FadeIn(Line([q[0], C_[1], 0], q, color=C2, stroke_width=9)), FadeIn(tex(r"a\sin E", size=72, color=C2).move_to([5.0, 1.9, 0])))
        t.at("Now shift by the distance", FadeIn(self.num(["x", "=", r"a\cos E", "-", "a\\,e"], {2: C1, 4: RC}, 72, (3.7, .4))))
        t.at("And press the height flat", FadeIn(self.num(["y", "=", r"\tfrac{b}{a}", r"\,a\sin E"], {3: C2}, 72, (3.7, -1.0))))

    def p_circle_7(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        t.at("a times one minus e cosine E", FadeIn(self.num(["r", "=", r"a\,(1 - e\cos E)"], {0: RC}, 76, (3.5, 1.4))))
        t.at("At the lowest point", FadeIn(Line(FOC, self.place(0), color=C1, stroke_width=9)), FadeIn(self.num(["E=0:", r"\ \ a\,(1-e)"], {0: EC, 1: C1}, 60, (3.5, .1))))
        t.at("At the highest point", FadeIn(Line(FOC, self.place(PI), color=C2, stroke_width=9)), FadeIn(self.num([r"E=\pi:", r"\ \ a\,(1+e)"], {0: EC, 1: C2}, 60, (3.5, -1.1))))

    def p_circle_8(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ()), FadeIn(self.three(self.EX, nu=True))], rt=.6)
        t.at("derivation D five", FadeIn(T("E to ν: derivation D5", 3.5, 1.6, 38, VEC)))
        up = Polygon(C_ - [A_ + .2, 0, 0], C_ + [A_ + .2, 0, 0], C_ + [A_ + .2, A_ + .1, 0], C_ + [-A_ - .2, A_ + .1, 0], color=VEC, fill_color=VEC, fill_opacity=.13, stroke_width=0)
        dn = up.copy().rotate(PI, about_point=C_).set_fill(RC, .13)
        t.at("in the same half", FadeIn(up), FadeIn(dn))
        t.at("On the way up", FadeIn(T("up: all below 180°", 3.5, .2, 38, VEC)))
        t.at("On the way down", FadeIn(T("down: all above 180°", 3.5, -.6, 38, RC)))

    def p_circle_9(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ()), FadeIn(self.three(self.EX))], rt=.6)
        t.at("If you know E", FadeIn(self.num(["E", r"\ \rightarrow\ ", r"\mathrm{place}"], {0: EC, 2: NUC}, 76, (3.5, .8))))
        t.at("between E and the time", FadeIn(self.num([r"\mathrm{time}", r"\ \rightarrow\ ", "E", r"\ ?"], {0: MC, 2: EC, 3: VEC}, 76, (3.5, -.6))))

    # ============================================================ 4 Kepler's equation
    AE = 100 * D

    def slice(self, E, color=EC, op=.45):
        q = np.linspace(0, E, 50)
        return Polygon(C_, *[self.partner(x) for x in q], color=color, fill_color=color, fill_opacity=op, stroke_width=5)

    def tri(self, E, op=.75):
        return Polygon(C_, FOC, self.partner(E), color=TC, fill_color=TC, fill_opacity=op, stroke_width=5)

    def rest(self, E, k=1.0, color=MC, op=.6):
        """The area seen from the Earth, on the circle (k = 1) or pressed flat (k = b/a)."""
        q = np.linspace(0, E, 50)
        P = [C_ + np.array([A_ * np.cos(x), k * A_ * np.sin(x), 0]) for x in q]
        return Polygon(FOC, *P, color=color, fill_color=color, fill_opacity=op, stroke_width=5)

    def p_area_1(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        t.at("The time is an area", FadeIn(T("time = area", 3.5, 1.2, 46, MC)))
        t.at("We want the area", FadeIn(self.rest(self.AE, B_ / A_)), FadeIn(sat(self.place(self.AE), 1.1, 3.2)))
        t.at("since the lowest point", FadeIn(Dot(self.place(0), radius=.13, color=MC)))

    def p_area_2(self, t):
        k = ValueTracker(B_ / A_)
        r = always_redraw(lambda: self.rest(self.AE, k.get_value()))
        c = always_redraw(lambda: Ellipse(2 * A_, 2 * A_ * k.get_value(), color=EC, stroke_width=5).move_to(C_))
        self.show([FadeIn(self.globe(FOC, RE * K_)), FadeIn(c), FadeIn(r)], rt=.6)
        self.add(c, r)
        t.at("on the circle first", k.animate.set_value(1), FadeIn(T("first on the circle", 3.5, 1.2, 40, EC)), rt=1.2)
        t.at("Pressing makes every area", k.animate.set_value(B_ / A_), rt=1.2)
        t.at("the share of the whole", FadeIn(T("the share stays the same", 3.4, .2, 36, MC)), k.animate.set_value(1), rt=1.2)
        self.stop(c, r)

    def cake(self):
        return VGroup(self.globe(FOC, RE * K_), Circle(A_, color=EC, stroke_width=5).move_to(C_))

    def p_area_3(self, t):
        self.show([FadeIn(self.cake())], rt=.5)
        t.at("the slice of cake", FadeIn(self.slice(self.AE)), FadeIn(Dot(C_, radius=.1, color=WHITE)))
        t.at("The angle is E", FadeIn(self.ang(C_, self.AE, .5, WHITE, "E")))
        t.at("its area is one half", FadeIn(tex(r"\tfrac12\,a^2\,E", size=96, color=EC).move_to([3.5, .6, 0])))
        t.at("a piece of a circle", FadeIn(T("a piece of a circle", 3.5, -.7, 38, GREY_A)))

    def p_area_4(self, t):
        self.show([FadeIn(self.cake()), FadeIn(self.slice(self.AE))], rt=.5)
        t.at("this triangle is too much", FadeIn(self.tri(self.AE)), FadeIn(T("too much", 3.5, 1.9, 42, TC)))
        t.at("Its base is", FadeIn(Line(C_, FOC, color=WHITE, stroke_width=9)), FadeIn(self.num([r"\mathrm{base}", "=", "a\\,e"], {2: WHITE}, 60, (3.5, .95))))
        q = self.partner(self.AE)
        t.at("Its height is", FadeIn(DashedLine(q, [q[0], C_[1], 0], color=WHITE, stroke_width=6)), FadeIn(self.num([r"\mathrm{height}", "=", r"a\sin E"], {}, 60, (3.5, .15))))
        t.at("So its area is", FadeIn(tex(r"\tfrac12\,a^2\,e\sin E", size=90, color=TC).move_to([3.5, -1.3, 0])))

    def p_area_5(self, t):
        sl, tr = self.slice(self.AE), self.tri(self.AE)
        self.show([FadeIn(self.cake()), FadeIn(sl), FadeIn(tr)], rt=.5)
        t.at("the triangle away", FadeOut(tr), FadeOut(sl), FadeIn(self.rest(self.AE)))
        t.at("What's left is", FadeIn(self.num([r"\tfrac12\,a^2", r"\,(\,E", "-", r"e\sin E", r"\,)"], {1: EC, 3: TC}, 72, (3.5, .6))))
        t.at("the area seen from the Earth", FadeIn(T("seen from the Earth", 3.5, -.6, 40, MC)))

    def p_area_6(self, t):
        self.show([HD("equal areas in equal times")], rt=.6)
        t.at("The full circle belongs", FadeIn(self.num([r"\tfrac12\,a^2\cdot 2\pi", r"\ \ \leftrightarrow\ \ ", r"2\pi"], {0: EC, 2: MC}, 72, (0, 1.3))))
        t.at("So the area belongs to M", FadeIn(self.num([r"\tfrac12\,a^2\,(E - e\sin E)", r"\ \ \leftrightarrow\ \ ", "M"], {0: EC, 2: MC}, 72, (0, .2))))
        e = self.eq(110, (0, -1.6))
        t.at("And M is E minus", FadeIn(e))
        t.at("That's Kepler's equation", Create(SurroundingRectangle(e, color=VEC, buff=.3, stroke_width=6)))

    def p_area_7(self, t):
        e = self.eq(130, (0, .7))
        self.show([FadeIn(e)], rt=.6)
        t.at("there's the time", FadeIn(T("the time", e[0].get_x(), -.6, 40, MC)))
        t.at("there's the place", FadeIn(T("the place", e[2].get_x(), -.6, 40, EC)))
        t.at("only one small correction", e[4].animate.set_color(TC), FadeIn(T("the triangle", e[4].get_x(), -.6, 40, TC)))

    def p_area_8(self, t):
        e = self.eq(100, (0, .9))
        self.show([FadeIn(e), FadeIn(tex(r"e = 0\ ?", size=100, color=VEC).move_to([0, -.8, 0]))])

    def p_area_9(self, t):
        o = np.array([-3.4, -.2, 0])
        q = 55 * D
        self.show([FadeIn(self.globe(o, .7)), FadeIn(Circle(2.2, color=GREY_A, stroke_width=6).move_to(o))], rt=.6)
        t.at("the triangle disappears", FadeIn(Line(o, o + 2.2 * np.array([np.cos(q), np.sin(q), 0]), color=EC, stroke_width=6)), FadeIn(sat(o + 2.2 * np.array([np.cos(q), np.sin(q), 0]), 1.2, q + PI / 2)))
        t.at("E is equal to M", FadeIn(self.num(["M", "=", "E"], {0: MC, 2: EC}, 96, (2.7, .8))))
        t.at("and also equal to nu", FadeIn(self.num(["=", r"\nu"], {1: NUC}, 96, (5.3, .8))))
        t.at("is its own clock", FadeIn(T("its own clock", 3.5, -.7, 42, MC)))

    def p_area_10(self, t):
        E = PI / 2
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ()), FadeIn(self.three(E, clean=True))], rt=.6)
        t.at("When E is ninety degrees", FadeIn(tex(r"E = 90^\circ", size=68, color=EC).move_to([3.5, 1.9, 0])))
        t.at("zero point six nine", FadeIn(tex(r"e\sin E = 0.69\ \mathrm{rad}", size=60, color=TC).move_to([3.5, .95, 0])))
        t.at("it's about forty", FadeIn(tex(r"= 40^\circ", size=68, color=TC).move_to([4.2, .15, 0])))
        t.at("Ninety minus forty", FadeIn(tex(r"M = 90^\circ - 40^\circ = 50^\circ", size=62, color=MC).move_to([3.5, -.95, 0])))
        t.at("one hour and forty minutes", FadeIn(T("after 1 h 40 min", 3.5, -1.95, 40, MC)))

    def p_area_11(self, t):
        self.show([HD("the most common mistake")], rt=.6)
        t.at("must be in radians", FadeIn(T("E and M in radians!", 0, 1.0, 56, VEC)))
        t.at("subtract zero point six nine", FadeIn(tex(r"90^\circ - 0.69^\circ = 89.31^\circ", size=76, color=RED).move_to([0, -.4, 0])))
        t.at("looks perfectly normal", FadeIn(T("looks normal, but it's wrong", 0, -1.7, 40, GREY_A)))

    def p_area_12(self, t):
        e = self.eq(110, (0, 1.4))
        self.show([FadeIn(e)], rt=.6)
        t.at("It connects the time", FadeIn(T("time", -3.0, .2, 40, MC)), FadeIn(T("place", 1.4, .2, 40, EC)))
        o = np.array([-1.6, -2.4, 0])
        P = lambda x: o + 1.9 * np.array([np.cos(x), np.sin(x), 0])
        t.at("a slice of a circle", FadeIn(Polygon(o, *[P(x) for x in np.linspace(0, 70 * D, 30)], color=EC, fill_color=EC, fill_opacity=.5, stroke_width=5)))
        o2 = np.array([1.6, -2.4, 0])
        t.at("a triangle", FadeIn(tex("-", size=100).move_to([.95, -1.7, 0])), FadeIn(Polygon(o2, o2 + [1.32, 0, 0], o2 + 1.9 * np.array([np.cos(70 * D), np.sin(70 * D), 0]), color=TC, fill_color=TC, fill_opacity=.6, stroke_width=5)))

    # ============================================================ 5 Newton
    def p_newton_1(self, t):
        self.show([FadeIn(self.eq(90, (0, 1.9)))], rt=.6)
        a = VGroup(tex("E", size=100, color=EC), arrow2(ORIGIN, [2.2, 0, 0], GREEN, 10, .3), tex("M", size=100, color=MC)).arrange(RIGHT, buff=.4).move_to([-1.6, .3, 0])
        b = VGroup(tex("M", size=100, color=MC), arrow2(ORIGIN, [2.2, 0, 0], RED, 10, .3), tex("E", size=100, color=EC)).arrange(RIGHT, buff=.4).move_to([-1.6, -1.6, 0])
        t.at("If you know E", FadeIn(a), FadeIn(T("easy", 3.4, .3, 44, GREEN)))
        t.at("we know the time", FadeIn(b))
        t.at("we want E", FadeIn(T("this is what we need", 3.8, -1.6, 38, RED)))

    def p_newton_2(self, t):
        e = self.eq(120, (0, 1.0))
        self.show([FadeIn(e)], rt=.6)
        t.at("E is there once by itself", Indicate(e[2], color=VEC, scale_factor=1.4))
        t.at("once inside the sine", Indicate(e[4], color=VEC, scale_factor=1.2))
        t.at("hundreds of published methods", FadeIn(T("hundreds of methods", 0, -.8, 42)))
        t.at("a simple formula doesn't exist", FadeIn(T("but no simple formula", 0, -1.7, 42, RED)))

    def p_newton_3(self, t):
        g, ar = self.flow([("guess",), ("how wrong?",), ("better guess",)], .4, (WHITE, TC, EC), 3.6, 40)
        self.show([HD("the idea")], rt=.6)
        t.at("We guess", FadeIn(g[0]))
        t.at("we use the mistake", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("make a better guess", FadeIn(ar[1]), FadeIn(g[2]))

    def p_newton_4(self, t):
        self.show([HD("everything on one side")], rt=.6)
        t.at("Capital F of E", FadeIn(self.num(["F(E)", "=", "E", "-", r"e\sin E", "-", "M"], {2: EC, 4: EC, 6: MC}, 100, (0, .8))))
        t.at("If our E is right", FadeIn(T("right:  F = 0", -3.0, -1.0, 44, GREEN)))
        t.at("F tells us how wrong", FadeIn(T("wrong:  how wrong?", 3.0, -1.0, 44, TC)))

    def fplot(self, M, e, o=(-6.0, -1.3), w=7.4, h=3.6, xr=(60, 180), yr=(-70, 95), at0=False):
        """The curve of F (in degrees) over E (in degrees)."""
        o = np.array([o[0], o[1] - (0 if at0 else .9), 0])
        g, P = self.chart(o, w, h, xr, yr, "E", "F(E)", 34)
        F = lambda x: x - deg(e * np.sin(x * D)) - deg(M)
        xs = np.linspace(*xr, 160)
        ys = F(xs)
        k = (ys >= yr[0]) & (ys <= yr[1])
        return g, P, F, self.curve(P, xs[k], ys[k], WHITE, 6)

    def step(self, P, F, x0, x1, color=VEC):
        """One Newton step in the picture: up to the curve, then along the tangent to zero."""
        a, b, c = P(x0, 0), P(x0, F(x0)), P(x1, 0)
        return VGroup(DashedLine(a, b, color=GREY_A, stroke_width=4), Dot(b, radius=.11, color=color)), VGroup(Line(b, c, color=color, stroke_width=6), Dot(c, radius=.12, color=color))

    def p_newton_5(self, t):
        g, P, F, cv = self.fplot(PI / 2, EE)
        self.show([FadeIn(g)], rt=.6)
        t.at("the curve of F", Create(cv))
        r = deg(E3)
        t.at("crosses the zero line", FadeIn(Circle(.2, color=GREEN, stroke_width=6).move_to(P(r, 0))))
        a, b = self.step(P, F, 90, deg(GOOD[1]))
        t.at("We stand at our guess", FadeIn(Dot(P(90, 0), radius=.12, color=VEC)), FadeIn(T("our guess", *(P(90, 0)[:2] + [0, .4]), 34, VEC)))
        t.at("The height of the curve", FadeIn(a), FadeIn(T("height", 4.2, 1.5, 40)))
        t.at("and its slope", FadeIn(T("slope", 4.2, .7, 40)))
        t.at("we follow it down to zero", Create(b[0]))
        t.at("we have a new guess", FadeIn(b[1]), FadeIn(T("new guess", 4.2, -.4, 42, VEC)))
        t.at("This is Newton's method", FadeIn(T("Newton's method", 4.2, -1.6, 42)))

    def p_newton_6(self, t):
        self.show([HD("the slope of the curve")], rt=.6)
        t.at("one minus e cosine E", FadeIn(self.num(["F'(E)", "=", r"1 - e\cos E"], {}, 100, (0, .7))))
        t.at("derivation D six", FadeIn(T("the step in one line: derivation D6", 0, -1.1, 42, VEC)))

    def p_newton_7(self, t):
        g, P, F, cv = self.fplot(PI / 2, EE)
        self.show([FadeIn(g), FadeIn(cv), FadeIn(tex(r"M = 90^\circ", size=60, color=MC).move_to([4.2, 2.2, 0]))], rt=.7)
        S = [deg(x) for x in GOOD]
        t.at("we simply take E equal to M", FadeIn(Dot(P(90, 0), radius=.12, color=VEC)), FadeIn(T("90°", 4.2, 1.3, 44, EC)))
        for k, (cue, s) in enumerate((("After one step", "129.7°"), ("After the second step", "123.3°"), ("After the third step", "123.19°"))):
            a, b = self.step(P, F, S[k], S[k + 1], (VEC, C1, C2)[k])
            t.at(cue, FadeIn(a), FadeIn(b), FadeIn(T(s, 4.2, .5 - .8 * k, 44, EC)))
        t.at("nothing changes anymore", FadeIn(T("done", 4.2, -2.0, 42, GREEN)))

    def p_newton_8(self, t):
        self.show([HD("how many digits are right?")], rt=.6)
        t.at("roughly doubles", FadeIn(VGroup(*[self.bar(-3.6 + 2.4 * k, -1.7, .4 * n, EC, None, str(n), 1.1, 40) for k, n in enumerate((1, 2, 4, 8))])))
        t.at("three or four steps", FadeIn(T("3 or 4 steps are enough", 0, -2.5, 40, VEC)))

    def p_newton_9(self, t):
        E = E3
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.circ()), FadeIn(self.three(E, clean=True))], rt=.6)
        t.at("From E, we get the position", FadeIn(tex(r"E = 123^\circ", size=68, color=EC).move_to([3.5, 1.7, 0])))
        t.at("one hundred and fifty four degrees", FadeIn(self.three(E, partner=False, center=False, nu=True, clean=True)), FadeIn(tex(r"\nu = 154^\circ", size=76, color=NUC).move_to([3.5, .6, 0])))
        t.at("about thirty thousand kilometres", FadeIn(T("about 30 000 km high", 3.5, -.8, 40)))

    def p_newton_10(self, t):
        self.show([HD("two directions")], rt=.6)
        t.at("from the place to the time", FadeIn(self.num(["E", r"\ \rightarrow\ ", "M"], {0: EC, 2: MC}, 90, (-3.4, .8))), FadeIn(T("just compute", 2.6, .8, 44, GREEN)))
        t.at("From the time to the place", FadeIn(self.num(["M", r"\ \rightarrow\ ", "E"], {0: MC, 2: EC}, 90, (-3.4, -.8))))
        t.at("you guess", FadeIn(T("guess, slope, repeat", 2.6, -.8, 42, VEC)))

    # ============================================================ 6 when it fails
    LONG = Conic(26000 * (1 - .99 ** 2), .99)

    def p_fail_1(self, t):
        self.show([FadeIn(HD("where it becomes dangerous").mobject)], rt=.6)
        on = On(self.LONG, (4.6, -.2), 5.4 / 26000)
        t.at("Very long orbits", FadeIn(on.path(GREY_A, 6)), FadeIn(Dot(on.o, radius=.12, color=LAND)))
        t.at("just passed its lowest point", FadeIn(sat(on.at(2.2), 1.1, 2.6)), FadeIn(T("just after the lowest point", 3.2, 1.3, 36, VEC)))

    def bad(self):
        return self.fplot(.05, .99, (-6.0, -1.3), 7.6, 3.8, (0, 270), (-20, 230))

    def p_fail_2(self, t):
        g, P, F, cv = self.bad()
        self.show([FadeIn(g)], rt=.6)
        t.at("zero point nine nine", FadeIn(tex("e = 0.99", size=60, color=VEC).move_to([4.2, 2.1, 0])))
        t.at("only about three degrees", FadeIn(tex(r"M = 3^\circ", size=60, color=MC).move_to([4.2, 1.2, 0])))
        t.at("Now look at the curve", Create(cv))
        t.at("it's almost flat", FadeIn(Circle(.35, color=VEC, stroke_width=6).move_to(P(8, 0))))
        t.at("zero point zero one", FadeIn(T("slope: 0.01", 4.2, .2, 44)))

    def p_fail_3(self, t):
        self.show([FadeIn(txt("What if the line is almost flat?", 52, VEC).move_to([0, 1.3, 0])), FadeIn(Line([-5.5, -1.2, 0], [5.5, -1.2, 0], color=GREY_B, stroke_width=5)), FadeIn(Line([-5.0, -.75, 0], [.6, -1.0, 0], color=VEC, stroke_width=7)), FadeIn(Dot([-5.0, -.75, 0], radius=.13, color=VEC))])

    def p_fail_4(self, t):
        g, P, F, cv = self.bad()
        self.show([FadeIn(g), FadeIn(cv)], rt=.6)
        x0, x1 = deg(BAD[0]), deg(BAD[1])
        t.at("very far away", Create(Line(P(x0, F(x0)), P(x1, 0), color=VEC, stroke_width=6)))
        t.at("thirty seven degrees", FadeIn(Circle(.2, color=GREEN, stroke_width=6).move_to(P(37, 0))), FadeIn(T("right: 37°", 4.3, 1.5, 42, GREEN)))
        t.at("two hundred and fifty five", FadeIn(Dot(P(x1, 0), radius=.15, color=RED)), FadeIn(T("first step: 255°", 4.3, .6, 42, RED)))
        t.at("on the other side", FadeIn(T("the wrong side", 4.3, -.4, 38, GREY_A)))

    def p_fail_5(self, t):
        o, w = np.array([-5.6, .6, 0]), 11.0
        X = lambda a: o + [w * a / 270, 0, 0]
        self.show([FadeIn(Line(X(0), X(270), color=GREY_B, stroke_width=5)), FadeIn(VGroup(*[T(f"{a}°", X(a)[0], .05, 32, GREY_B) for a in (0, 90, 180, 270)])), FadeIn(Circle(.2, color=GREEN, stroke_width=6).move_to(X(37)))], rt=.6)
        S = [deg(x) for x in BAD]

        def hop(k):
            return ArcBetweenPoints(X(S[k]) + [0, .15, 0], X(S[k + 1]) + [0, .15, 0], angle=(-1 if S[k + 1] > S[k] else 1) * PI / 3, color=(VEC, C1, C2)[k % 3], stroke_width=5)
        t.at("jump back and forth", Create(hop(0)), rt=.8)
        self.play(Create(hop(1)), run_time=.8)
        t.at("to one hundred and sixteen", Create(hop(2)))
        t.at("after about nine steps", *[Create(hop(k)) for k in range(3, 7)], FadeIn(T("9 steps", 0, -1.0, 44)))
        t.at("it runs away", FadeIn(T("other numbers: much longer, or never", 0, -2.0, 40, RED)))

    def p_fail_6(self, t):
        g, P, F, cv = self.bad()
        self.show([FadeIn(g), FadeIn(cv)], rt=.6)
        t.at("a better first guess", FadeIn(T("a safe first guess", 4.2, 1.5, 42, VEC)))
        t.at("for every M and every e", FadeIn(T("for every M and e", 4.2, .7, 38)))
        t.at("That's your task", FadeIn(T("your task", 4.2, -.5, 46, VEC)))
        t.at("the way it bends", Indicate(cv, color=VEC, scale_factor=1.02))

    def p_fail_7(self, t):
        f = ValueTracker(.25)
        face, hand = self.clock(f, (-3.4, -.2), 1.9)
        self.show([FadeIn(face), FadeIn(hand)], rt=.6)
        self.add(hand)
        t.at("a clock can run", f.animate(rate_func=linear).set_value(48 * HOUR), rt=3.5)
        self.stop(hand)
        t.at("you take away the full turns", FadeIn(T("1. take away the full turns", 3.0, 1.3, 36)))
        t.at("You solve the equation", FadeIn(T("2. solve for the rest", 3.0, .3, 36)))
        t.at("you put the turns back", FadeIn(T("3. put the turns back on E", 3.0, -.7, 36)))

    def p_fail_8(self, t):
        self.show([HD("when do you stop?")], rt=.6)
        t.at("When the step is so small", FadeIn(T("the step is very small: done", 0, 1.1, 44, GREEN)))
        t.at("you count the steps", FadeIn(T("too many steps: stop, with an error", 0, 0, 44, RED)))
        t.at("A program that runs forever", FadeIn(T("an honest error is better than an endless loop", 0, -1.6, 38, GREY_A)))

    def p_fail_9(self, t):
        self.show([HD("three rules for Newton")], rt=.6)
        self.lines(t, [("Choose a safe start", T("a safe start", 0, 1.1, 48, VEC)), ("take away the full turns", T("no full turns", 0, .1, 48)), ("limit the number of steps", T("a limit for the steps", 0, -.9, 48))])

    # ============================================================ 7 hyperbolas
    HYP = Conic(19000, 1.6)

    def hyp(self, o=(-3.6, -.3), k=.62e-4, nu=1.95):
        on = On(self.HYP, o, k, PI)
        return on, VGroup(self.globe(on.o, RE * k), on.path(GREY_B, 6, -nu, nu))

    def p_hyper_1(self, t):
        on, g = self.hyp(k=.62e-4)
        a = ValueTracker(-1.88)
        s = always_redraw(lambda: sat(on.at(a.get_value()), 1.2, np.arctan2(*on.dir(a.get_value())[1::-1])))
        self.show([FadeIn(self.globe(on.o, RE * on.k)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("leaves the Earth on a hyperbola", FadeIn(g[1]), FadeIn(T("hyperbola", 3.4, 1.2, 46, VEC)))
        t.at("It comes close once", a.animate.set_value(0), rt=1.4)
        t.at("never again", a.animate.set_value(1.88), FadeIn(T("it never comes back", 3.4, .3, 40)), rt=1.4)
        self.stop(s)

    def eqh(self, o=np.array([-6.0, -.3, 0]), s=1.35, H=1.45):
        """The hyperbola x^2 - y^2 = 1 with the area that belongs to H."""
        P = lambda x, y: o + s * np.array([x, y, 0])
        q = np.linspace(-1.5, 1.85, 80)
        c = VMobject(color=GREY_A, stroke_width=6).set_points_as_corners([P(np.cosh(x), np.sinh(x)) for x in q if abs(np.sinh(x)) < 2.2])
        u = np.linspace(0, H, 40)
        a = Polygon(P(0, 0), *[P(np.cosh(x), np.sinh(x)) for x in u], color=EC, fill_color=EC, fill_opacity=.55, stroke_width=4)
        return P, c, a

    def p_hyper_2(self, t):
        P, c, a = self.eqh(np.array([-5.6, -.3, 0]), 1.2)
        self.show([FadeIn(DashedVMobject(Circle(1.2, color=GREY_D, stroke_width=5).move_to([-5.0, -.3, 0]), num_dashes=40))], rt=.6)
        t.at("a circle is closed", FadeIn(T("a circle is closed", 3.4, 1.8, 38, GREY_A)))
        t.at("the simplest hyperbola", FadeIn(c), FadeIn(T("the simplest hyperbola", 3.4, .9, 38)))
        t.at("the hyperbolic anomaly", FadeIn(T("hyperbolic anomaly", 3.4, -.3, 42, EC)), FadeIn(tex("H", size=100, color=EC).move_to([3.4, -1.4, 0])))

    def p_hyper_3(self, t):
        P, c, a = self.eqh(np.array([-5.6, -.3, 0]), 1.2)
        self.show([FadeIn(c), FadeIn(Line(P(0, 0), P(3.2, 0), color=GREY_D, stroke_width=4))], rt=.6)
        t.at("H is not an angle", FadeIn(T("not an angle", 3.4, 1.0, 46, RED)))
        t.at("It measures an area", FadeIn(a), FadeIn(T("an area", 3.4, .1, 46, EC)))
        t.at("grow and grow", FadeIn(T("it can grow forever", 3.4, -1.2, 38)))

    def p_hyper_4(self, t):
        self.show([HD("almost the same equation")], rt=.6)
        t.at("Kepler's equation looks", FadeIn(self.num(["M", "=", "E", "-", r"e\sin E"], {0: MC, 2: EC, 4: EC}, 72, (0, 1.4)).set_opacity(.55)))
        t.at("M is e times", FadeIn(self.num(["M", "=", r"e\sinh H", "-", "H"], {0: MC, 2: EC, 4: EC}, 100, (0, .2))))
        t.at("And the distance is", FadeIn(self.num(["r", "=", r"a\,(1 - e\cosh H)"], {0: RC}, 84, (0, -1.2))))
        t.at("a is negative here", FadeIn(T("a is negative", 0, -2.4, 38, RED)))

    def p_hyper_5(self, t):
        self.show([FadeIn(txt("Take away full turns here as well?", 52, VEC).move_to([0, .3, 0]))])

    def p_hyper_6(self, t):
        self.show([HD("the probe never comes back")], rt=.6)
        t.at("There are no turns", FadeIn(T("no turns", 0, 1.2, 54)))
        t.at("any number", FadeIn(T("M can be any number", 0, 0, 48, MC)), FadeIn(DoubleArrow([-5, -1.4, 0], [5, -1.4, 0], color=MC, stroke_width=7, buff=0)))

    def p_hyper_7(self, t):
        g, P = self.chart((-6.0, -2.3), 6.6, 4.3, (0, 3.6), (0, 32), "H", "M", 38)
        xs = np.linspace(0, 3.55, 120)
        ys = 2 * np.sinh(xs) - xs
        self.show([FadeIn(g)], rt=.6)
        t.at("grows incredibly fast", Create(self.curve(P, xs[ys < 32], ys[ys < 32], WHITE)), FadeIn(tex("e = 2", size=56, color=VEC).move_to([-3.6, 1.7, 0])))
        for M, cue, s, y, c in ((10, "If M is ten", "M = 10:  H = 2.5", .9, C1), (20, "If M is twice", "M = 20:  H = 3.1", 0, C2)):
            h = h_of(M)
            t.at(cue, FadeIn(DashedLine(P(0, M), P(h, M), color=c, stroke_width=5)), FadeIn(DashedLine(P(h, M), P(h, 0), color=c, stroke_width=5)), FadeIn(T(s, 3.9, y, 44, c)))
        t.at("a large M belongs", FadeIn(T("large M, small H", 3.9, -1.3, 42)))

    def p_hyper_8(self, t):
        self.show([HD("a first step that jumps too far")], rt=.6)
        t.at("lands at H equal to twenty", FadeIn(tex(r"H = 20", size=76, color=RED).move_to([-3.4, 1.1, 0])))
        t.at("more than two hundred million", FadeIn(tex(r"\sinh 20 > 200\,000\,000", size=72).move_to([2.2, 1.1, 0])))
        t.at("about one unit per step", FadeIn(T("20,  19,  18,  17 ...", 0, -.3, 48, GREY_A)))
        t.at("if you land at eight hundred", FadeIn(T("H = 800: too large for the computer", 0, -1.7, 42, RED)))

    def p_hyper_9(self, t):
        self.show([HD("a hyperbola")], rt=.6)
        self.lines(t, [("the same idea", T("the same idea, with sinh and cosh", 0, 1.2, 44)), ("H is an area", T("H: an area, not an angle", 0, .3, 44, EC)), ("no full turns", T("no full turns", 0, -.6, 44)), ("the first guess is even", T("the first guess is even more important", 0, -1.6, 44, VEC))])

    # ============================================================ 8 f and g
    def state(self, f, names=True, sub="", L=.17):
        """Position and velocity arrows at the fraction f of the period."""
        q = MOL.nu(f)
        p, v = self.ON.at(q), MOL.vel(q)
        e = p + L * np.linalg.norm(v) * self.ON.dir(q)
        g = VGroup(arrow2(self.ON.o, p, RC, 8, .24), arrow2(p, e, VC, 8, .24))
        if names:
            n = unit(p - self.ON.o)
            w = np.array([-n[1], n[0], 0])
            g.add(tex(R_ + sub, size=52, color=RC).move_to(self.ON.o + .62 * (p - self.ON.o) + .4 * w), tex(V_ + sub, size=52, color=VC).move_to(e + .4 * self.ON.dir(q)))
        return g

    def p_move_1(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        t.at("the position and the velocity now", FadeIn(self.state(.06, sub="_0")), FadeIn(T("now", 3.5, 1.4, 44)))
        t.at("both at a later time", FadeIn(self.state(.35)), FadeIn(T("later: ?", 3.5, .5, 44, VEC)))
        t.at("Kepler's problem", FadeIn(T("Kepler's problem", 3.5, -.9, 46)))

    def p_move_2(self, t):
        self.show([HD("the long way")], rt=.6)
        S = (("state", 1.7, WHITE), ("elements", 2.2, GREY_A), ("M", 1.0, MC), ("E", 1.0, EC), ("elements", 2.2, GREY_A), ("state", 1.7, WHITE))
        b = VGroup(*[VGroup(RoundedRectangle(width=w, height=1.1, corner_radius=.15, color=c, stroke_width=4), txt(s, 34, c)) for s, w, c in S]).arrange(RIGHT, buff=.62).move_to([0, .5, 0])
        ar = [arrow2(b[k].get_right() + [.02, 0, 0], b[k + 1].get_left() - [.02, 0, 0], GREY_A, 6, .16) for k in range(5)]
        t.at("You compute the six elements", FadeIn(b[0]), FadeIn(ar[0]), FadeIn(b[1]))
        t.at("You move the clock forward", FadeIn(ar[1]), FadeIn(b[2]))
        t.at("you solve Kepler's equation", FadeIn(ar[2]), FadeIn(b[3]))
        t.at("you go back to position", FadeIn(ar[3]), FadeIn(b[4]), FadeIn(ar[4]), FadeIn(b[5]))
        t.at("all the special cases", FadeIn(T("but: all the special cases again", 0, -1.4, 42, RED)))

    def p_move_3(self, t):
        self.show([FadeIn(txt("Is there a way without these angles?", 50, VEC).move_to([0, .3, 0]))])

    def fgpic(self, f0, f1, parts=True):
        """The later position as f r0 + g v0."""
        o = self.ON.o
        r0, v0 = MOL.pos(MOL.nu(f0)), MOL.vel(MOL.nu(f0))
        r1 = MOL.pos(MOL.nu(f1))
        F, G = np.linalg.solve(np.array([r0[:2], v0[:2]]).T, r1[:2])
        a = o + self.ON.k * F * r0
        return F, G, a, o + self.ON.k * r1

    def p_move_4(self, t):
        f0, f1 = .03, .3
        F, G, a, p = self.fgpic(f0, f1)
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.state(f0, sub="_0"))], rt=.6)
        t.at("every later position", FadeIn(sat(p, 1.2, 2.7)), FadeIn(T("all in one plane", 3.6, 1.5, 40)))
        t.at("with two arrows", FadeIn(T("two arrows are enough", 3.6, .7, 40, VEC)))
        t.at("A certain amount of r zero", FadeIn(DashedLine(self.ON.o, a, color=RC, stroke_width=7)))
        t.at("a certain amount of v zero", FadeIn(DashedLine(a, p, color=VC, stroke_width=7)))

    def p_move_5(self, t):
        self.show([HD("f and g functions")], rt=.6)
        t.at("The new position is", FadeIn(self.num([R_, "=", "f", r"\,", R_ + "_0", "+", "g", r"\,", V_ + "_0"], {0: RC, 2: VEC, 4: RC, 6: VEC, 8: VC}, 100, (0, 1.0))))
        t.at("And for the velocity", FadeIn(self.num([V_, "=", r"\dot f", r"\,", R_ + "_0", "+", r"\dot g", r"\,", V_ + "_0"], {0: VC, 2: VEC, 4: RC, 6: VEC, 8: VC}, 100, (0, -.6))))
        t.at("in four simple numbers", FadeIn(T("the whole motion in four numbers", 0, -2.2, 40, VEC)))

    def p_move_6(self, t):
        self.show([HD("a feeling for f and g")], rt=.6)
        xs = (-3.4, .4, 3.6)
        t.do(FadeIn(tex("f", size=72, color=VEC).move_to([xs[1], 1.4, 0])), FadeIn(tex("g", size=72, color=VEC).move_to([xs[2], 1.4, 0])), rt=.5)
        t.at("At the start", *[FadeIn(T(s, x, .5, 44)) for s, x in zip(("start", "1", "0"), xs)])
        t.at("After one minute", *[FadeIn(T(s, x, -.4, 44)) for s, x in zip(("1 minute", "1.00", "60 s"), xs)])
        t.at("So the new position", FadeIn(self.num([R_, r"\approx", R_ + "_0", "+", r"60\,\mathrm{s}\cdot", V_ + "_0"], {0: RC, 2: RC, 5: VC}, 72, (0, -1.6))))
        t.at("flying straight ahead", FadeIn(T("straight ahead", 0, -2.6, 38, GREY_A)))

    def p_move_7(self, t):
        self.show([FadeIn(self.base(GREY_D))], rt=.6)
        o, k = self.ON.o, self.ON.k
        vp = MOL.vel(0)
        r0 = np.array([MOL.rp, 0, 0])

        def pic(f, c):
            F, G = f[0], f[1]
            a, b = o + k * F * r0, o + k * (F * r0 + G * vp)
            return FadeIn(Line(o, a, color=RC, stroke_width=8)), FadeIn(Line(a, b, color=VC, stroke_width=8)), FadeIn(sat(b, 1.1, 2.0))
        t.at("it looks different", *pic(F10, C1), FadeIn(T("10 minutes: f = 0.88", 3.6, 1.6, 40)))
        t.at("That's gravity", FadeIn(T("gravity takes away from f", 3.6, .8, 36, TC)))
        t.at("And after three hours", *pic(F3, C2), FadeIn(T("3 hours: f = −4", 3.6, -.4, 40)))
        t.at("four times as far away", FadeIn(T("on the other side", 3.6, -1.2, 36, RC)))

    def p_move_8(self, t):
        self.show([HD("with the change of the true anomaly")], rt=.6)
        t.at("are short", FadeIn(tex(r"f = 1 - \frac{r}{p}\,(1-\cos\Delta\nu)", size=62).move_to([-3.2, .9, 0])), FadeIn(tex(r"g = \frac{r\,r_0\sin\Delta\nu}{\sqrt{\mu\,p}}", size=62).move_to([3.6, .9, 0])))
        t.at("they look like this", FadeIn(tex(r"\dot g = 1 - \frac{r_0}{p}\,(1-\cos\Delta\nu)", size=62).move_to([0, -1.0, 0])))
        t.at("Only distances", FadeIn(T("distances, one angle, and p", 0, -2.4, 40, GREY_A)))

    def p_move_9(self, t):
        self.show([HD("with the change of the eccentric anomaly")], rt=.6)
        t.at("the change in the eccentric anomaly", FadeIn(tex(r"\Delta E = E - E_0", size=90, color=EC).move_to([0, 1.1, 0])))
        t.at("Then even p and nu", FadeIn(VGroup(*[self.gone(s, x) for s, x in (("p", -1.2), (r"\nu", 1.2))])))
        t.at("derivation D seven", FadeIn(T("f in this form: derivation D7", 0, -2.0, 42, VEC)))

    def gone(self, s, x, y=-.5):
        m = tex(s, size=100, color=GREY_A).move_to([x, y, 0])
        c = Line([x - .45, y - .42, 0], [x + .45, y + .42, 0], color=RED, stroke_width=8)
        c.audit_ok = True
        return VGroup(m, c)

    def p_move_10(self, t):
        self.show([HD("a present")], rt=.6)
        t.at("F times g dot", FadeIn(self.num(["f", r"\,\dot g", "-", r"\dot f", r"\,g", "=", "1"], {0: VEC, 1: VEC, 3: VEC, 4: VEC, 6: GREEN}, 130, (0, .7))))
        t.at("At every time", FadeIn(T("at every time, for every orbit", 0, -.8, 42)))
        t.at("one of our constants", FadeIn(T("which constant is behind it?", 0, -1.9, 40, GREY_A)))

    def p_move_11(self, t):
        self.show([HD("f and g")], rt=.6)
        t.at("the new state is a mixture", FadeIn(self.num([R_, "=", "f", r"\,", R_ + "_0", "+", "g", r"\,", V_ + "_0"], {0: RC, 2: VEC, 4: RC, 6: VEC, 8: VC}, 100, (0, .9))))
        t.at("a check that must always", FadeIn(self.num([r"f\,\dot g", "-", r"\dot f\,g", "=", "1"], {4: GREEN}, 90, (0, -.9))))

    # ============================================================ 9 the propagator
    STEPS = ((r"\mathbf r_0, \mathbf v_0 \rightarrow a,\ e,\ E_0", WHITE), (r"M = M_0 + n\,\Delta t", MC), (r"M \rightarrow E", EC), (r"f, g, \dot f, \dot g \rightarrow \mathbf r, \mathbf v", VEC))

    def steps(self, ks=(0, 1, 2, 3), y0=1.5, dy=1.15):
        g = VGroup()
        for k in ks:
            y = y0 - dy * k
            s, c = self.STEPS[k]
            m = tex(s, size=72, color=c)
            g.add(VGroup(txt(str(k + 1), 48, GREY_B).move_to([-3.9, y, 0]), m.move_to([-3.1, y, 0], aligned_edge=LEFT)))
        return g

    def p_tool_1(self, t):
        g = self.steps()
        self.show([HD("your own propagator")], rt=.6)
        t.at("from position and velocity", FadeIn(g[0]))

    def p_tool_2(self, t):
        g = self.steps()
        self.show([HD("your own propagator"), FadeIn(g[0])], rt=.5)
        t.at("The new M is the old M", FadeIn(g[1]))
        t.at("If the time is negative", FadeIn(T("a negative time: the past", 0, -1.6, 40, GREY_A)))

    def p_tool_3(self, t):
        g = self.steps()
        self.show([HD("your own propagator"), FadeIn(g[:2])], rt=.5)
        t.at("you solve Kepler's equation", FadeIn(g[2]))
        t.at("the only step with a loop", FadeIn(txt("the only loop", 36, EC).move_to([2.2, g[2].get_y(), 0], aligned_edge=LEFT)))
        t.at("you compute f, g", FadeIn(g[3]))

    def p_tool_4(self, t):
        o1, o2 = On(MOL, (-2.4, .3), .5e-4), On(MOL, (4.4, .3), .5e-4)
        k = np.linspace(0, .42, 26)
        self.show([FadeIn(VGroup(*[VGroup(self.globe(o.o, RE * o.k), o.path(GREY_D, 4)) for o in (o1, o2)]))], rt=.6)
        t.at("step by step", LaggedStart(*[FadeIn(Dot(o1.at(MOL.nu(x)), radius=.07, color=GREY_A)) for x in k], lag_ratio=.3), FadeIn(T("a simulation: many steps", -3.4, -1.7, 36, GREY_A)), rt=2)
        t.at("Your propagator jumps", FadeIn(Dot(o2.at(0), radius=.11, color=VEC)), FadeIn(arrow2(o2.at(0), o2.at(MOL.nu(.42)), VEC, 8, .26)), FadeIn(T("your propagator: one jump", 3.4, -1.7, 36, VEC)))
        t.at("only true for a round Earth", FadeIn(T("only for a round Earth, without other forces", 0, -2.7, 34, GREY_A)))

    def p_tool_5(self, t):
        self.show([FadeIn(txt("A formula, so it must be right?", 54, VEC).move_to([0, .3, 0]))])

    def p_tool_6(self, t):
        self.show([HD("two quick tests")], rt=.6)
        t.at("the number one", FadeIn(self.num([r"f\,\dot g - \dot f\,g", "=", "1", r"\ ?"], {2: GREEN, 3: VEC}, 76, (-3.4, .5))))
        on = On(MOL, (4.4, .1), .7e-4)
        t.at("a round trip", FadeIn(self.globe(on.o, RE * on.k)), FadeIn(on.path(GREY_D, 4)), FadeIn(Dot(on.at(.6), radius=.13, color=VEC)))
        out = VMobject(color=VC, stroke_width=8).set_points_as_corners([on.at(x) for x in np.linspace(.6, 2.9, 60)])
        t.at("Fly six hours forward", Create(out), FadeIn(T("6 h forward", 3.2, -2.0, 36, VC)), rt=1.2)
        t.at("six hours back", Create(VMobject(color=TC, stroke_width=4).set_points_as_corners([on.at(x) for x in np.linspace(2.9, .6, 60)])), FadeIn(T("6 h back", 3.2, -2.7, 36, TC)), rt=1.2)

    def p_tool_7(self, t):
        self.show([HD("the strongest test")], rt=.6)
        a = VGroup(RoundedRectangle(width=4.4, height=1.8, corner_radius=.2, color=VEC, stroke_width=5), self.words(["your propagator", "one jump"], ORIGIN, 36, .25, [VEC, GREY_A])).move_to([-3.2, .7, 0])
        b = VGroup(RoundedRectangle(width=4.4, height=1.8, corner_radius=.2, color=RC, stroke_width=5), self.words(["integration", "many steps"], ORIGIN, 36, .25, [RC, GREY_A])).move_to([3.2, .7, 0])
        t.at("in a completely different way", FadeIn(a))
        t.at("with a numerical integration", FadeIn(b))
        t.at("If both give the same", FadeIn(T("the same result?", 0, -1.2, 46, GREEN)))
        t.at("they don't agree", FadeIn(T("and if not: find out why", 0, -2.2, 40, GREY_A)))

    def p_tool_8(self, t):
        g = self.steps()
        self.show([HD("a propagator in four steps")], rt=.6)
        for k, cue in enumerate(("State to anomaly", "move the clock", "solve Kepler's equation", "new state with f and g")):
            t.at(cue, FadeIn(g[k]))
        t.at("you only trust it", FadeIn(T("then test it", 0, -2.7, 42, GREEN)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(VGroup(*[Dot(self.ON.at(MOL.nu(k / 12)), radius=.12, color=MC) for k in range(12)]))], rt=.7)
        t.at("Close to the Earth", FadeIn(T("near: fast", 3.5, .9, 42)))
        t.at("far away, it's slow", FadeIn(T("far: slow", 3.5, .1, 42)))

    def p_recap_2(self, t):
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.rest(self.EX, B_ / A_))], rt=.6)
        t.at("the mean anomaly, M", FadeIn(VGroup(tex("M", size=90, color=MC), txt("the clock", 42)).arrange(RIGHT, buff=.5).move_to([3.5, 1.0, 0])))
        t.at("And the circle around", FadeIn(self.circ()), FadeIn(self.three(self.EX)))
        t.at("the eccentric anomaly, E", FadeIn(VGroup(tex("E", size=90, color=EC), txt("the place", 42)).arrange(RIGHT, buff=.5).move_to([3.5, -.5, 0])))

    def p_recap_3(self, t):
        self.show([HD("Kepler's equation")], rt=.6)
        e = self.eq(130, (0, .5))
        t.at("M is E minus", FadeIn(e))
        t.at("A slice of cake", FadeIn(T("slice", e[2].get_x(), -.9, 42, EC)))
        t.at("minus a triangle", FadeIn(T("triangle", e[4].get_x(), -.9, 42, TC)))

    def p_recap_4(self, t):
        g, P, F, cv = self.fplot(PI / 2, EE)
        a, b = self.step(P, F, 90, deg(GOOD[1]))
        self.show([FadeIn(g), FadeIn(cv)], rt=.6)
        t.at("you need Newton's method", FadeIn(a), FadeIn(b), FadeIn(T("Newton's method", 4.2, 1.2, 42, VEC)))
        t.at("it needs a good start", FadeIn(T("a good start", 4.2, .2, 42)))

    def p_recap_5(self, t):
        f0, f1 = .03, .3
        F, G, a, p = self.fgpic(f0, f1)
        self.show([FadeIn(self.base(GREY_D)), FadeIn(self.state(f0, sub="_0"))], rt=.6)
        t.at("you carry position and velocity", FadeIn(DashedLine(self.ON.o, a, color=RC, stroke_width=7)), FadeIn(DashedLine(a, p, color=VC, stroke_width=7)), FadeIn(sat(p, 1.2, 2.7)), FadeIn(self.num([R_, "=", "f", r"\,", R_ + "_0", "+", "g", r"\,", V_ + "_0"], {0: RC, 2: VEC, 4: RC, 6: VEC, 8: VC}, 72, (3.8, .5))))

    def p_recap_6(self, t):
        self.show([HD("now it's your turn")], rt=.6)
        t.at("draw it once by hand", FadeIn(VGroup(self.base(GREY_D), self.circ(), self.three(self.EX, nu=True)).scale(.82, about_point=C_ + [0, -.4, 0])))
        t.at("Then come the derivations", FadeIn(T("D5, D6, D7", 3.5, .8, 48, VEC)))
        t.at("your own propagator", FadeIn(T("and your propagator", 3.5, -.3, 38)))

    def p_recap_7(self, t):
        o, R = np.array([-3.2, -.3, 0]), 1.5
        a = ValueTracker(0)
        g = always_redraw(lambda: VGroup(self.globe(o, R, View(0, 90), a.get_value()), self.dish(tuple((o + (R + .1) * np.array([np.cos(a.get_value() + .5), np.sin(a.get_value() + .5), 0]))[:2]), a.get_value() + .5, .5)[1]))
        self.show([FadeIn(g), FadeIn(sat(o + [1.9, 2.0, 0], 1.3, 2.3))], rt=.7)
        self.add(g)
        t.at("in a frame that stands still", FadeIn(T("the stars stand still", 3.5, 1.7, 38, GREY_A)))
        t.at("the Earth turns under", FadeIn(T("the Earth turns", 3.5, .9, 44, VEC)), a.animate(rate_func=linear).set_value(1.6), rt=3)
        t.at("a very good clock", FadeIn(T("we need a good clock", 3.5, -.1, 38)))
        t.at("See you there", FadeIn(T("See you in lecture 4", 3.5, -1.6, 40, GREY_A)))
        self.stop(g)
