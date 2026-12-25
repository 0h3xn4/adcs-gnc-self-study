"""m08.L1 - Impulsive manoeuvres and delta-v budgets: the pictures.

The words are in L1_impulsive_manoeuvres.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: the first Hohmann kick isn't shown in symbols (D1), and neither is Vallado's Eq. (6-5), which contains
it. The rocket equation isn't solved for the propellant (drill). The cross product that gives the direction of a circle
isn't named (lesson). The case of the lesson's "Do it" (400 km to GEO with 28.5 degrees) isn't computed.
Sources: L1_impulsive_manoeuvres.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *
from gnclab.lecture_orbits import MU, On, Conic, InSpace, sat

R1, R2 = 7000.0, 21000.0                                                                  # km
SMALL, LARGE, WAY, KICK = "#7fc4ff", "#c792ea", EST, "#ff9e64"
VE = 300 * 9.80665 / 1000                                                                 # km/s


def V(r, a):
    return float(np.sqrt(MU * (2 / r - 1 / a)))


def dist(v, w, deg):
    """The third side of a triangle."""
    return float(np.sqrt(v * v + w * w - 2 * v * w * np.cos(np.radians(deg))))


def period(a):
    return 2 * np.pi * np.sqrt(a ** 3 / MU)


AT = (R1 + R2) / 2
C1, C2, VP, VA = V(R1, R1), V(R2, R2), V(R1, AT), V(R2, AT)
D1, D2 = VP - C1, C2 - VA
assert [f"{x:.2f}" for x in (C1, C2, VP, VA, D1, D2, D1 + D2)] == ["7.55", "4.36", "9.24", "3.08", "1.70", "1.28", "2.97"]
assert f"{period(AT) / 7200:.1f}" == "2.3" and round(period(R1) / 60) == 97 and round(1000 * 100 / 400 / 60) == 4
_s = 1 / (2 / R1 - (C1 + .1) ** 2 / MU)                                                    # after a kick of 0.1 km/s
assert 380 < 2 * _s - 2 * R1 < 387


def fuel(dv, end=1000):
    """Kilograms of fuel so that ``end`` kilograms arrive."""
    return end * np.expm1(dv / VE)


assert f"{np.exp(1 / VE):.1f}" == "1.4" and [round(fuel(x), -1) for x in (1, 2, 4)] == [400, 970, 2890]
Q1, Q2 = np.exp(D1 / VE), np.exp(D2 / VE)
assert f"{Q1:.2f} {Q2:.2f} {Q1 * Q2:.2f}" == "1.78 1.54 2.75" and abs(fuel(D1 + D2) / 1000 + 1 - Q1 * Q2) < 1e-9

# three kicks: 7000 km to 20 times as far, by way of 60 times as far
R3, RB = 20 * R1, 60 * R1
HO = V(R1, 10.5 * R1) - C1 + V(R3, R3) - V(R3, 10.5 * R1)
A1, A2 = (R1 + RB) / 2, (R3 + RB) / 2
BI = V(R1, A1) - C1 + V(RB, A2) - V(RB, A1) + V(R3, A2) - V(R3, R3)
assert f"{HO:.2f} {BI:.2f}" == "4.04 3.93" and V(RB, A1) < .2 and round(V(RB, A2) - V(RB, A1), 1) == .5
assert 1.1 < period(10.5 * R1) / 2 / 86400 < 1.2 and round((period(A1) + period(A2)) / 2 / 86400) == 14

# turning
assert round(2000 * 7.7 * np.sin(np.radians(.5))) == 134
T1, T2 = 2 * C1 * np.sin(np.radians(5)), 2 * C2 * np.sin(np.radians(5))
BOTH = dist(VA, C2, 10)
assert f"{T1:.2f} {T2:.2f} {D2 + T2:.2f} {BOTH:.2f}" == "1.32 0.76 2.04 1.43"

# a circle in the middle of the climb: 70 degrees after the lowest point
TR = Conic.radii(R1, R2)
NU = np.radians(70)
RM, HAVE = TR.r(NU), TR.vel(NU)
_u = TR.pos(NU) / RM
NEED = np.sqrt(MU / RM) * np.array([-_u[1], _u[0], 0])                                    # same sense of motion as in the picture
MID = NEED - HAVE
CLIMB = np.degrees(np.arcsin(HAVE @ _u / np.linalg.norm(HAVE)))
assert f"{np.linalg.norm(HAVE):.2f} {np.linalg.norm(NEED):.2f} {np.linalg.norm(MID):.2f} {CLIMB:.0f}" == "7.77 6.67 2.95 22"
assert MID @ _u < 0 and MID @ NEED < 0 and abs(NEED @ _u) < 1e-9

# Hohmann and the limit of the bi-elliptic transfer, scaled by the first circular speed (computed from vis viva, mu = r1 = 1)
RR = np.linspace(1.02, 30, 300)
_h = (1 + RR) / 2
HC = np.sqrt(2 - 1 / _h) - 1 + np.sqrt(1 / RR) - np.sqrt(2 / RR - 1 / _h)
BC = (2 ** .5 - 1) * (1 + np.sqrt(1 / RR))
assert abs(RR[np.argmin(np.where(RR > 5, np.abs(HC - BC), 9))] - 11.94) < .15 and abs(RR[np.argmax(HC)] - 15.58) < .4


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    O, K, KV = (-3.3, -.35), 2.5 / R2, .2                                                  # place, units per km, units per km/s

    # ============================================================ shared pictures
    def on(self, rp=R1, ra=R2, o=None, k=None):
        """An orbit on the screen: the lowest point is at the bottom, the motion is to the right there."""
        return On(Conic.radii(rp, ra), o or self.O, k or self.K, -PI / 2)

    def ball(self, o=None, k=None):
        return self.globe(o or self.O, 6378.137 * (k or self.K))

    def circ(self, r, color, sw=6, dash=False, o=None, k=None):
        c = Circle(r * (k or self.K), color=color, stroke_width=sw).move_to(pic(o or self.O))
        return DashedVMobject(c, 60) if dash else c

    def sky(self, large=True):
        """The Earth, the small circle and the large one, to scale."""
        return VGroup(self.ball(), self.circ(R1, SMALL), *([self.circ(R2, LARGE)] if large else []))

    def vel(self, on, nu, v, color=GREEN, sw=11, back=False):
        """A velocity (km/s) as an arrow along the motion."""
        p, d = on.at(nu), on.dir(nu) * (-1 if back else 1)
        return arrow2(p, p + self.KV * v * d, color, sw=sw, tip=.28)

    def ride(self, on, f0, f1, k=1.4):
        """A satellite and its flight between two fractions of the round."""
        def at(f):
            q = on.orb.nu(f)
            return sat(on.at(q), k, np.arctan2(*on.dir(q)[1::-1]))
        m = at(f0)
        return m, self.go(m, lambda a: at(f0 + (f1 - f0) * a))

    def below(self):
        g = self.globe((-2.2, -4.6), 3.4, land=True)
        for m in g.family_members_with_points():                                          # most of the Earth lies under the picture
            m.audit_ok = True
        return g

    def tank(self, at, k=1.0, level=1.0):
        g = VGroup(RoundedRectangle(width=1.5 * k, height=2.2 * k, corner_radius=.25 * k, color=GREY_B, stroke_width=6), Rectangle(width=1.3 * k, height=max(.02, 1.9 * k * level), stroke_width=0, fill_color=KICK, fill_opacity=.9).move_to([0, -.95 * k, 0], aligned_edge=DOWN)).shift(pic(at))
        g.audit_ok = True
        return g

    def sledge(self, x, n, y=-1.2):
        """Somebody on a sledge with n stones."""
        g = VGroup(Line([-1.5, 0, 0], [1.5, 0, 0], color="#b9783f", stroke_width=16), Line([-1.4, -.35, 0], [1.7, -.35, 0], color=GREY_B, stroke_width=8), *[Line([q, 0, 0], [q, -.35, 0], color=GREY_B, stroke_width=7) for q in (-1, 1)],
                   RoundedRectangle(width=.6, height=.95, corner_radius=.2, stroke_width=0, fill_color="#3b6ea5", fill_opacity=1).move_to([.9, .55, 0]), Circle(.3, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to([.9, 1.35, 0]))
        for j in range(n):
            g.add(Circle(.2, stroke_width=2, color="#10141b", fill_color=GREY_B, fill_opacity=1).move_to([-1.2 + .42 * (j % 4) + .2 * (j // 4 % 2), .28 + .36 * (j // 4), 0]))
        g.shift([x, y, 0])
        g.audit_ok = True
        return g

    def tri(self, o, a, b, deg, k, ca=SMALL, cb=GREEN, cd=KICK, tilt=0.0, sw=12):
        """Two velocities from one point with an angle between them, and the difference of the two."""
        o = pic(o)
        p, q = (o + k * v * np.array([np.cos(x), np.sin(x), 0]) for v, x in ((a, tilt * D), (b, (tilt + deg) * D)))
        return VGroup(arrow2(o, p, ca, sw=sw, tip=.3), arrow2(o, q, cb, sw=sw, tip=.3), arrow2(p, q, cd, sw=sw, tip=.28))

    def line3(self):
        return tex(r"v^2 = \mu\left(\frac{2}{r} - \frac{1}{a}\right)", size=120)

    # ============================================================ opening
    def p_open_1(self, t):
        s = sat(pic((self.O[0], self.O[1] - R1 * self.K)), 1.5)
        self.show([FadeIn(self.ball()), FadeIn(self.circ(R1, SMALL)), FadeIn(s)], rt=.5)
        t.at("too low", FadeIn(T("here", -1.9, -1.4, 42, SMALL)))
        t.at("three times farther out", FadeIn(self.circ(R2, LARGE, dash=True)), FadeIn(T("3 × farther out", 3.4, .9, 52, LARGE)))

    def p_open_2(self, t):
        self.show([FadeIn(sat([-3.2, 0, 0], 5))], rt=.4)
        t.at("a small engine", FadeIn(T("a small engine", 2.6, 1.7, 46)))
        k = self.tank((2.6, -.6))
        t.at("and a tank", FadeIn(k), FadeIn(T("a tank", 4.6, -.6, 46, KICK)))
        t.at("the tank is empty", self.go(k, lambda a: self.tank((2.6, -.6), 1, 1 - a)), rt=1.4)

    def p_open_3(self, t):
        o = np.array([-2.2, .3, 0])
        self.show([FadeIn(self.below()), FadeIn(sat(o, 2.6))], rt=.5)
        t.at("In which direction", FadeIn(VGroup(*[arrow2(o + .95 * d, o + 2.0 * d, KICK, sw=9, tip=.3) for d in (RIGHT, LEFT, UP, DOWN)])), FadeIn(T("which way?", 3.6, .6, 56, EST)))

    def p_open_4(self, t):
        o = np.array([-2.2, .3, 0])
        self.show([FadeIn(self.below()), FadeIn(sat(o, 2.6))], rt=.5)
        t.at("push yourself up", FadeIn(arrow2(o + .6 * UP, o + 1.9 * UP, RED, sw=11, tip=.34)))
        t.at("a bad idea", FadeIn(self.x_(o + 1.2 * UP, RED, .4, 11)))
        t.at("You push forward", FadeIn(arrow2(o + 1.1 * RIGHT, o + 2.9 * RIGHT, GREEN, sw=13, tip=.38)), FadeIn(T("push forward", 3.6, .3, 52, GREEN)))

    def p_open_5(self, t):
        self.show([FadeIn(sat([0, 2.0, 0], 2.4))], rt=.3)
        t.at("speed up two times", FadeIn(self.block("faster", (-4.3, .5), GREEN, 3.2, 1.4, 52)), FadeIn(self.block("faster", (-.4, .5), GREEN, 3.2, 1.4, 52)), FadeIn(T("+", -2.35, .5, 60)))
        t.at("slower than before", FadeIn(T("=", 1.75, .5, 60)), FadeIn(self.block("slower", (4.1, .5), RED, 3.2, 1.4, 52)))
        t.at("sounds impossible", FadeIn(T("?", 0, -1.6, 90, EST)))

    def p_open_6(self, t):
        self.goals(t, ["What a push costs in fuel", "From circle to circle with two pushes", "When three pushes are better", "Turning an orbit, and where it's cheap", "A budget that holds"],
                   ["what a push costs", "with two pushes", "when three are better", "turn an orbit", "plan a budget"], "After this lecture", 42, .42)

    # ============================================================ 1 - kick
    def p_kick_1(self, t):
        g = VGroup(Polygon([-1.3, -.8, 0], [-1.3, .8, 0], [.6, .45, 0], [.6, -.45, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4), Rectangle(width=.75, height=.7, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to([1.0, 0, 0]), Rectangle(width=.8, height=1.6, color=WHITE, fill_color=GREY_B, fill_opacity=1, stroke_width=4).move_to([-1.75, 0, 0])).shift([-2.6, .1, 0])
        self.show([FadeIn(g)], rt=.4)
        t.at("In Gemini three", FadeIn(T("Gemini 3", 3.4, 1.0, 60, EST)), FadeIn(T("March 1965", 3.4, 0, 46)))
        t.at("changed their orbit", FadeIn(arrow2([-4.9, .1, 0], [-6.3, .1, 0], KICK, sw=16, tip=.42)))

    def p_kick_2(self, t):
        g, P = self.chart((-5.6, -2.0), 6.6, 3.8, (0, 6), (0, 1.2), None, "thrust", 36)
        g.add(T("minutes", .3, -2.4, 34, GREY_B))
        self.show([FadeIn(T("manoeuvre", 3.8, 1.8, 52, EST)), FadeIn(g)], rt=.4)
        x = np.linspace(0, 6, 120)
        t.at("several minutes", FadeIn(self.curve(P, x, np.where((x > .8) & (x < 5), (1 - np.exp(-(x - .8) / .25)) * (1 - .04 * (x - .8)), 0).clip(0), KICK, 8)))
        t.at("it gets lighter", FadeIn(T("it moves on,", 3.8, .3, 42)), FadeIn(T("and gets lighter", 3.8, -.4, 42)))
        t.at("you need a computer", FadeIn(T("exact: step by step", 3.8, -1.7, 42, GREY_A)))

    def p_kick_3(self, t):
        self.show([FadeIn(sat([-4.6, 1.1, 0], 3.2))], rt=.4)
        t.at("one thousand kilograms", FadeIn(T("1000 kg", -1.2, 1.4, 46)))
        t.at("four hundred newtons", FadeIn(T("400 N", 2.0, 1.4, 46, KICK)))
        t.at("one hundred metres per second", FadeIn(T("+ 100 m/s", 5.0, 1.4, 46, GREEN)))
        t.at("about four minutes", FadeIn(Rectangle(width=11 * 250 / period(R1), height=.7, stroke_width=0, fill_color=KICK, fill_opacity=1).move_to([-5.5, -1.0, 0], aligned_edge=LEFT)), FadeIn(T("4 min", -5.1, -.2, 42, KICK)))
        t.at("ninety seven minutes", FadeIn(Rectangle(width=11, height=.7, color=GREY_B, stroke_width=5).move_to([-5.5, -1.0, 0], aligned_edge=LEFT)), FadeIn(T("one round: 97 min", 1.0, -1.0, 42)))

    def p_kick_4(self, t):
        g, P = self.chart((-5.6, -1.8), 7.0, 3.6, (0, 97), (0, 1.2), None, "thrust", 36)
        g.add(T("one round", -2.1, -2.25, 36, GREY_B))
        self.show([FadeIn(g), FadeIn(Rectangle(width=7 * 4.2 / 97, height=3.0, stroke_width=0, fill_color=KICK, fill_opacity=.9).move_to(P(20, 0), aligned_edge=DOWN))], rt=.4)
        t.at("no time at all", FadeIn(T("no time at all", 4.2, 1.2, 48, EST)))
        t.at("one hard kick", FadeIn(T("a kick", 4.2, .2, 64, KICK)))
        t.at("As long as the burn", FadeIn(T("if it's a small part", 4.2, -1.1, 38)), FadeIn(T("of the round", 4.2, -1.7, 38)))

    def p_kick_5(self, t):
        o = np.array([-3.2, -.4, 0])
        self.show([FadeIn(sat(o, 3))], rt=.4)
        t.at("has a place", FadeIn(Dot(o, radius=.13, color=EST)), FadeIn(T("place", -3.2, -1.6, 48, EST)))
        t.at("has a velocity", FadeIn(arrow2(o, o + [2.4, .5, 0], GREEN, sw=13, tip=.38)), FadeIn(T("velocity", -.9, .7, 48, GREEN)))
        t.at("Which one of the two", FadeIn(T("which one changes?", 3.5, -.6, 42)))

    def p_kick_6(self, t):
        o = np.array([-4.2, -1.0, 0])
        a, b = o + [3.0, .4, 0], o + [3.9, 1.9, 0]
        self.show([FadeIn(sat(o, 2.4)), FadeIn(arrow2(o, a, GREEN, sw=12, tip=.36))], rt=.1)
        t.at("Only the velocity", FadeIn(T("same place", -4.2, -2.1, 42, EST)))
        t.at("is a new one", FadeIn(arrow2(o, b, WAY, sw=12, tip=.36)), FadeIn(T("new", -3.0, .8, 42, WAY)), FadeIn(T("old", -2.2, -1.2, 42, GREEN)))
        t.at("is called delta v", FadeIn(arrow2(a, b, KICK, sw=14, tip=.36)), FadeIn(tex(r"\Delta\mathbf v", size=110, color=KICK).move_to([1.0, .2, 0])))
        t.at("most important number", FadeIn(T("the number", 4.4, .5, 40)), FadeIn(T("of this module", 4.4, -.1, 40)))

    def p_kick_7(self, t):
        self.show([], rt=.1)
        t.at("a new velocity", FadeIn(self.block("place", (-4.2, 1.2), EST, 3.0, 1.3, 48)), FadeIn(self.block("new velocity", (-4.2, -.8), GREEN, 4.0, 1.3, 46)))
        t.at("a new orbit", FadeIn(arrow2([-1.9, .2, 0], [.8, .2, 0], WHITE, sw=11, tip=.36)), FadeIn(self.block("a new orbit", (3.3, .2), WAY, 4.4, 1.6, 54)))

    def p_kick_8(self, t):
        on = self.on(R1, 15000)
        s, fly = self.ride(on, 0, 1)
        self.show([FadeIn(self.sky(False))], rt=.4)
        t.at("goes through the point", FadeIn(on.path(WAY, 7)), FadeIn(Dot(on.at(0), radius=.17, color=KICK)), FadeIn(T("the kick", -1.7, -1.9, 42, KICK)))
        t.at("a closed path", FadeIn(s), fly, rt=3.0)
        t.at("exactly this point", FadeIn(T("always back", 3.5, .4, 54, KICK)), FadeIn(T("to this point", 3.5, -.3, 54, KICK)))

    def p_kick_9(self, t):
        self.show([FadeIn(self.ball())], rt=.4)
        t.at("a small circle", FadeIn(self.circ(R1, SMALL, 8)))
        t.at("a large circle", FadeIn(self.circ(R2, LARGE, 8)))
        t.at("a single kick", FadeIn(T("with one kick?", 3.6, .3, 58, EST)))

    def p_kick_10(self, t):
        on = self.on(R1, 15000)
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 7)), FadeIn(Dot(on.at(0), radius=.17, color=KICK))], rt=.4)
        t.at("back to the small circle", FadeIn(T("always back down", 3.7, 1.3, 46, SMALL)))
        t.at("one more kick", FadeIn(Dot(pic(self.O) + 2.5 * UP, radius=.17, color=KICK)), FadeIn(T("a kick out there", 3.7, .2, 46, KICK)))
        t.at("two is the smallest", FadeIn(T("at least 2", 3.7, -1.2, 62, EST)))

    def p_kick_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The place stays", "the place stays", EST), ("jumps by delta v", tex(r"\text{the velocity jumps by } \Delta\mathbf v", size=76, color=KICK), KICK), ("through the point of the kick", "the new orbit goes through this point", WAY)], 0, 1.2, 1.4, 52)

    # ============================================================ 2 - fuel
    def p_fuel_1(self, t):
        g = self.sledge(-1.0, 8)
        self.show([FadeIn(Line([-6.4, -1.62, 0], [6.4, -1.62, 0], color="#9fd3ff", stroke_width=6)), FadeIn(g)], rt=.5)
        t.at("throw a stone backwards", self.go(g, lambda a: VGroup(self.sledge(-1.0 + 1.4 * a, 7), Circle(.2, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to([-2.4 - 3.6 * a, -.7 - .6 * a * a, 0]))), rt=2.2)
        t.at("you slide forwards", FadeIn(arrow2([2.4, .9, 0], [4.4, .9, 0], GREEN, sw=12, tip=.36)))

    def p_fuel_2(self, t):
        s = sat([-1.2, .6, 0], 4)
        self.show([FadeIn(s)], rt=.4)
        t.at("throws mass out", FadeIn(Polygon([-2.6, .6, 0], [-5.0, 1.4, 0], [-5.0, -.2, 0], stroke_width=0, fill_color=KICK, fill_opacity=.8)))
        t.at("a push at the front", FadeIn(arrow2([.6, .6, 0], [2.8, .6, 0], GREEN, sw=14, tip=.4)))
        t.at("throw more", FadeIn(T("more", -2.4, -1.7, 54, KICK)))
        t.at("throw faster", FadeIn(T("or faster", 2.0, -1.7, 54, KICK)))

    def p_fuel_3(self, t):
        self.show([], rt=.1)
        t.at("the exhaust velocity", FadeIn(tex(r"v_e", size=150, color=KICK).move_to([-4.6, 1.2, 0])), FadeIn(T("exhaust velocity", -.6, 1.2, 46)))
        t.at("the specific impulse", FadeIn(tex(r"v_e = I_{sp}\, g_0", size=110, color=KICK).move_to([-2.6, -.4, 0])))
        t.at("Three hundred seconds", FadeIn(T("300 s", 2.6, -.4, 50)))
        t.at("three kilometres per second", FadeIn(T("≈ 2.94 km/s", 2.9, -1.4, 50, KICK)))

    def p_fuel_4(self, t):
        self.show([FadeIn(Line([-6.4, -1.62, 0], [6.4, -1.62, 0], color="#9fd3ff", stroke_width=6))], rt=.3)
        a, b = self.sledge(-4.2, 8), self.sledge(2.6, 1)
        t.at("The first stone", FadeIn(a), FadeIn(arrow2([-4.2, 1.1, 0], [-3.7, 1.1, 0], GREEN, sw=11, tip=.24)), FadeIn(T("first: tiny", -4.0, 1.9, 42)))
        t.at("The last stone", FadeIn(b))
        t.at("a much bigger push", FadeIn(arrow2([2.2, 1.1, 0], [4.6, 1.1, 0], GREEN, sw=13, tip=.38)), FadeIn(T("last: big", 3.2, 1.9, 42, GREEN)))

    def rocket(self, size=130):
        return MathTex(r"\Delta v", "=", "v_e", r"\,\ln", r"\frac{m_0}{m_f}", font_size=size)

    def p_fuel_5(self, t):
        m = self.rocket().move_to([0, .6, 0])
        m[0].set_color(KICK)
        self.show([], rt=.1)
        t.at("the rocket equation", FadeIn(m[:2]))
        t.at("the exhaust velocity", FadeIn(m[2]))
        t.at("a logarithm", FadeIn(m[3]))
        t.at("The mass at the start", FadeIn(m[4]), FadeIn(T("start", 5.4, 1.2, 46, SMALL)))
        t.at("mass at the end", FadeIn(T("end", 5.3, 0, 46, GREEN)))

    def massplot(self, ylab="fuel (kg)"):
        g, P = self.graph((0, 4.2), (0, 3200), (1000, 2000, 3000), xname="delta v (km/s)", yname=ylab, o=(-5.0, -2.2), w=6.6, h=4.2)
        g[-2].move_to([.4, -2.6, 0])
        x = np.linspace(0, 4.1, 80)
        return g, P, x

    def p_fuel_6(self, t):
        g, P = self.chart((-5.8, -2.0), 6.4, 3.8, (0, 8), (0, 2.3), None, "logarithm", 36)
        g.add(T("start / end", -.1, -2.45, 34, GREY_B))
        x = np.linspace(1, 8, 100)
        self.show([FadeIn(g)], rt=.3)
        t.at("A logarithm grows slowly", Create(self.curve(P, x, np.log(x), WHITE, 9)), rt=1.4)
        t.at("one kilometre per second", FadeIn(T("+1 km/s", 3.8, 1.5, 46, KICK)))
        t.at("and then one more", FadeIn(T("+1 km/s", 3.8, .8, 46, KICK)))
        t.at("How much heavier", FadeIn(T("+1 km/s", 3.8, .1, 46, KICK)), FadeIn(T("how much heavier?", 3.7, -1.3, 42, EST)))

    def p_fuel_7(self, t):
        f = np.exp(1 / VE)
        x = (-5.0, -2.6, -.2, 2.2, 4.6)
        self.show([FadeIn(self.bar(x[0], -2.0, .85, GREEN, "arrives", None, 1.2, 36))], rt=.4)
        t.at("multiplies the start mass", *[FadeIn(self.bar(x[j], -2.0, .85 * f ** j, SMALL, f"{j} km/s", None, 1.2, 36)) for j in range(1, 5)], rt=1.4)
        t.at("one point four", *[FadeIn(T("× 1.4", (x[j] + x[j + 1]) / 2 - .1, -1.45 + .85 * f ** (j + 1), 40, KICK)) for j in range(4)])

    def p_fuel_8(self, t):
        g, P, x = self.massplot()
        self.show([FadeIn(g)], rt=.4)
        t.at("have to arrive", FadeIn(T("1000 kg arrive", 4.3, 1.9, 40, GREEN)))
        pt = lambda v: FadeIn(Dot(P(v, fuel(v)), radius=.14, color=KICK))  # noqa: E731
        t.at("four hundred kilograms", pt(1), FadeIn(T("1 km/s: 400 kg", 4.3, .8, 40)))
        t.at("nine hundred and seventy", pt(2), FadeIn(T("2 km/s: 970 kg", 4.3, 0, 40)))
        t.at("two thousand nine hundred", pt(4), Create(self.curve(P, x, fuel(x), KICK, 8)), FadeIn(T("4 km/s: 2900 kg", 4.3, -.8, 40, RED)))

    def p_fuel_9(self, t):
        self.show([FadeIn(self.block("satellite", (4.2, .4), GREEN, 2.6, 1.2, 40))], rt=.4)
        t.at("the last kick", FadeIn(self.block("fuel", (1.5, .4), KICK, 1.9, 1.7, 42)))
        t.at("fuel to carry the fuel", FadeIn(self.block("fuel", (-1.3, .4), KICK, 2.6, 2.4, 50)))
        t.at("carry that fuel", FadeIn(self.block("fuel", (-4.7, .4), KICK, 3.3, 3.4, 60)))

    def p_fuel_10(self, t):
        self.show([], rt=.1)
        self.rows(t, [("faster than delta v", tex(r"\text{fuel grows much faster than } \Delta v", size=76, color=KICK), KICK), ("the cheapest way", "so look for the cheapest way", GREEN)], 0, .8, 1.6, 54)

    # ============================================================ 3 - speed
    def p_speed_1(self, t):
        self.show([FadeIn(self.sky())], rt=.4)
        t.at("How fast is a satellite", FadeIn(T("how fast?", 3.6, 1.6, 54, EST)))
        t.at("two formulas", FadeIn(tex(r"\text{energy} = \frac{v^2}{2} - \frac{\mu}{r}", size=64).move_to([3.6, .4, 0])), FadeIn(tex(r"\text{energy} = -\frac{\mu}{2a}", size=64).move_to([3.6, -1.3, 0])))

    def p_speed_2(self, t):
        m = MathTex("v^2", "=", r"\mu", r"\Big(", r"\frac{2}{r}", "-", r"\frac{1}{a}", r"\Big)", font_size=110).move_to([0, 1.35, 0])
        m[4].set_color(EST), m[6].set_color(LARGE)
        self.show([FadeIn(T("vis viva", 0, -.2, 40, GREY_A))], rt=.3)
        t.at("The speed squared", FadeIn(m[:2]))
        t.at("times a bracket", FadeIn(m[2:4]), FadeIn(m[7]))
        t.at("two over r", FadeIn(m[4]), FadeIn(m[5]), FadeIn(m[6]))
        t.at("Mu is the pull", FadeIn(T("μ: the pull of the Earth", 0, -1.0, 40)))
        t.at("And r is your distance", FadeIn(T("r: your distance now", 0, -1.7, 40, EST)))
        t.at("The size is a", FadeIn(T("a: half the length of the orbit", 0, -2.4, 40, LARGE)))

    def p_speed_3(self, t):
        self.show([FadeIn(self.line3().scale(.8).move_to([0, 1.5, 0]))], rt=.4)
        t.at("On the place where you are", FadeIn(self.block("the place", (-3.0, -.6), EST, 4.4, 1.3, 50)))
        t.at("on the size of the orbit", FadeIn(self.block("the size", (3.0, -.6), LARGE, 4.4, 1.3, 50)))
        t.at("The shape isn't", FadeIn(T("not the shape,", -2.3, -2.1, 42, GREY_A)))
        t.at("The direction isn't", FadeIn(T("not the direction", 2.1, -2.1, 42, GREY_A)))

    def p_speed_4(self, t):
        self.show([FadeIn(self.ball()), FadeIn(self.circ(R2, LARGE, 8))], rt=.4)
        o = pic(self.O)
        t.at("the size a is equal to r", FadeIn(Line(o, o + 2.5 * np.array([np.cos(.5), np.sin(.5), 0]), color=EST, stroke_width=8)), FadeIn(tex("a = r", size=96).move_to([3.5, 1.3, 0])))
        t.at("the square root", FadeIn(tex(r"v = \sqrt{\frac{\mu}{r}}", size=120, color=GREEN).move_to([3.5, -.7, 0])))

    def p_speed_5(self, t):
        a, b = self.on(R1, R1 + 1e-6), self.on(R2, R2 + 1e-6)
        self.show([FadeIn(self.sky())], rt=.4)
        t.at("seven thousand kilometres", FadeIn(T("7000 km", 1.8, 1.0, 40, SMALL)))
        t.at("seven point five five", FadeIn(T("7.55 km/s", 4.9, 1.0, 46, SMALL)), FadeIn(self.vel(a, 0, C1, SMALL)))
        t.at("twenty one thousand", FadeIn(T("21 000 km", 1.8, -.4, 40, LARGE)))
        t.at("four point three six", FadeIn(T("4.36 km/s", 4.9, -.4, 46, LARGE)), FadeIn(self.vel(b, 0, C2, LARGE)))

    def p_speed_6(self, t):
        o = np.array([-3.0, -.2, 0])
        rr = (.6, 1.1, 1.7, 2.4)

        def drops(a):
            return VGroup(*[Dot(o + r * np.array([np.cos(q), np.sin(q), 0]), radius=.13, color="#9fd3ff") for j, r in enumerate(rr) for q in (j + 5.5 * a / r ** 1.5,)])
        g = drops(0)
        self.show([FadeIn(VGroup(*[Circle(r, color="#2f5d86", stroke_width=5).move_to(o) for r in rr])), FadeIn(Dot(o, radius=.2, color="#10141b")), FadeIn(g)], rt=.4)
        t.at("Think of water", self.go(g, lambda a: drops(a)), rt=6.0)
        t.at("At the edge", FadeIn(T("close: fast", 3.5, .9, 52, "#9fd3ff")), FadeIn(T("far: slow", 3.5, -.3, 52, "#9fd3ff")))

    def meet(self):
        o, k = (-3.3, .55), 2.5 / 21000
        a, b = self.on(R1, 9500, o, k), self.on(R1, 26000, o, k)
        return VGroup(self.ball(o, k), a.path(SMALL, 7), b.path(LARGE, 7, -2.2, 2.2), Dot(a.at(0), radius=.16, color=EST)), a, b

    def p_speed_7(self, t):
        g, a, b = self.meet()
        self.show([FadeIn(g[0])], rt=.4)
        t.at("meet at the same point", FadeIn(g[3]))
        t.at("a small orbit", FadeIn(g[1]))
        t.at("a large orbit", FadeIn(g[2]))
        t.at("Which one is faster", FadeIn(T("which one is faster?", 3.6, 1.4, 46, EST)))
        t.at("Look at the formula", FadeIn(self.line3().scale(.65).move_to([3.6, -.4, 0])))

    def p_speed_8(self, t):
        g, a, b = self.meet()
        self.show([FadeIn(g)], rt=.1)
        t.at("The one on the large orbit", FadeIn(self.vel(b, 0, 9.4, LARGE, 13)), FadeIn(T("the larger one", 3.7, 1.0, 50, LARGE)))
        t.at("we subtract less", FadeIn(tex(r"\text{less } \frac1a \text{, more } v", size=80).move_to([3.7, -.5, 0])))

    def p_speed_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Far out", "far out, everything is slower", SMALL), ("at the same place", "same place: the larger orbit is faster", LARGE)], 0, .7, 1.6, 54)

    # ============================================================ 4 - two
    def p_two_1(self, t):
        a, on = self.on(R1, R1 + 1e-6), self.on(R1, 12000)
        self.show([FadeIn(self.sky()), FadeIn(sat(a.at(0), 1.3))], rt=.4)
        t.at("we kick forward", FadeIn(self.vel(a, 0, 8, KICK, 13)), FadeIn(T("a kick forward", 3.6, 1.0, 52, KICK)))
        t.at("on a larger orbit", FadeIn(on.path(WAY, 7)), FadeIn(T("a larger orbit", 3.6, -.3, 52, WAY)))

    def p_two_2(self, t):
        g = self.on(R1, R1 + 1e-6).path(WAY, 7)
        self.show([FadeIn(self.sky()), FadeIn(g)], rt=.4)
        t.at("nothing has moved", FadeIn(Dot(self.on().at(0), radius=.17, color=KICK)), FadeIn(T("nothing moves here", 3.4, -2.0, 42, KICK)))
        t.at("on the other side", self.go(g, lambda a: self.on(R1, R1 + 1e-6 + 7000 * smooth(a)).path(WAY, 7)), FadeIn(T("the other side rises", 3.4, 1.7, 42, WAY)), rt=2.2)

    def p_two_3(self, t):
        self.show([FadeIn(T("how much does it take?", 0, 2.1, 42, GREY_A))], rt=.3)
        t.at("one hundred metres per second", FadeIn(self.block("+ 100 m/s", (-3.8, .5), KICK, 4.4, 1.6, 56)))
        t.at("one per cent", FadeIn(T("about 1 % more", -3.8, -1.0, 40)))
        t.at("three hundred and eighty kilometres", FadeIn(arrow2([-1.3, .5, 0], [.9, .5, 0], WHITE, sw=11, tip=.36)), FadeIn(self.block("+ 380 km", (3.6, .5), WAY, 4.6, 1.6, 56)), FadeIn(T("on the other side", 3.6, -1.0, 40)))

    def p_two_4(self, t):
        g = self.on(R1, 14000).path(WAY, 7)
        self.show([FadeIn(self.sky()), FadeIn(g)], rt=.4)
        t.at("touches the large circle", self.go(g, lambda a: self.on(R1, 14000 + 7000 * smooth(a)).path(WAY, 7)), rt=1.6)
        t.at("half an ellipse", FadeIn(self.on().path(WAY, 12, 0, PI)))
        t.at("Walter Hohmann", FadeIn(T("Walter Hohmann, 1925", 3.6, .8, 38)))
        t.at("the Hohmann transfer", FadeIn(T("Hohmann transfer", 3.6, -.4, 50, WAY)))

    def p_two_5(self, t):
        on, o = self.on(), pic(self.O)
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 7))], rt=.4)
        t.at("from the small circle", FadeIn(Line(o, on.at(0), color=SMALL, stroke_width=9)), FadeIn(tex("r_1", size=64).move_to(o + [.4, -.45, 0])))
        t.at("to the large circle on", FadeIn(Line(o, on.at(PI), color=LARGE, stroke_width=9)), FadeIn(tex("r_2", size=64).move_to(o + [.45, 1.6, 0])))
        t.at("a is half of that", FadeIn(tex(r"a = \frac{r_1 + r_2}{2}", size=100).move_to([3.6, .9, 0])))
        t.at("fourteen thousand", FadeIn(T("= 14 000 km", 3.6, -.8, 50, WAY)))

    def ledger(self, rows, y=1.4, x=3.6):
        """Small sums: (words, value, colour)."""
        return VGroup(*[VGroup(txt(a, 38, c).move_to([x - 2.6, y - .75 * j, 0], aligned_edge=LEFT), txt(b, 44, c).move_to([x + 2.7, y - .75 * j, 0], aligned_edge=RIGHT)) for j, (a, b, c) in enumerate(rows)])

    def p_two_6(self, t):
        on = self.on()
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 7))], rt=.4)
        g = self.ledger([("on the ellipse", "9.24", WAY), ("on the circle", "7.55", SMALL), ("kick 1", "1.70", KICK)])
        t.at("nine point two four", FadeIn(self.vel(on, 0, VP, WAY)), FadeIn(g[0]))
        t.at("seven point five five", FadeIn(self.vel(on, 0, C1, SMALL)), FadeIn(g[1]))
        t.at("one point seven", FadeIn(g[2]), FadeIn(T("km/s", 3.6, -1.0, 34, GREY_B)))

    def p_two_7(self, t):
        on = self.on()
        s, fly = self.ride(on, 0, .5)
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 7, 0, PI)), FadeIn(s)], rt=.4)
        t.at("We coast for half a round", fly, rt=4.5)
        t.at("three point zero eight", FadeIn(self.vel(on, PI, VA, WAY)), FadeIn(T("3.08 km/s", 3.6, 1.6, 52, WAY)))
        t.at("if we do nothing", FadeIn(T("and now?", 3.6, 0, 60, EST)))

    def p_two_8(self, t):
        on = self.on()
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 7, 0, PI))], rt=.1)
        t.at("We fall back", FadeIn(DashedVMobject(on.path(RED, 7, PI, TAU), 30)))
        g = self.ledger([("on the circle", "4.36", LARGE), ("on the ellipse", "3.08", WAY), ("kick 2", "1.28", KICK)])
        t.at("four point three six", FadeIn(self.vel(on, PI, C2, LARGE)), FadeIn(g[0]))
        t.at("we're too slow", FadeIn(self.vel(on, PI, VA, WAY)), FadeIn(g[1]))
        t.at("One point two eight", FadeIn(g[2]), FadeIn(T("km/s", 3.6, -1.0, 34, GREY_B)))

    def p_two_9(self, t):
        g, P = self.graph((0, 4), (0, 10), (), xname="time", yname="speed (km/s)", o=(-5.4, -2.2), w=7.6, h=4.3)
        f = np.linspace(0, .5, 60)
        sp = [np.linalg.norm(TR.vel(TR.nu(q))) for q in f]
        self.show([FadeIn(g), FadeIn(self.curve(P, [0, 1], [C1, C1], SMALL, 9)), FadeIn(T("7.55", -4.5, 1.5, 38, SMALL))], rt=.4)
        t.at("kicked forward two times", FadeIn(Line(P(1, C1), P(1, VP), color=KICK, stroke_width=12)), FadeIn(self.curve(P, 1 + 4 * f, sp, WAY, 9)), FadeIn(Line(P(3, VA), P(3, C2), color=KICK, stroke_width=12)))
        t.at("now we have four point three six", FadeIn(self.curve(P, [3, 4], [C2, C2], LARGE, 9)), FadeIn(T("4.36", 1.3, .3, 38, LARGE)))
        t.at("We sped up twice", FadeIn(T("two kicks", 4.6, 1.5, 46, KICK)))
        t.at("we're slower", FadeIn(T("and slower", 4.6, .7, 46, RED)))

    def p_two_10(self, t):
        g = Line([-5.8, -2.2, 0], [-1.0, -2.2, 0], color=GREY_B, stroke_width=6)
        b = lambda h: Circle(.28, stroke_width=0, fill_color=EST, fill_opacity=1).move_to([-3.4, -1.9 + h, 0])  # noqa: E731
        m = b(0)
        self.show([FadeIn(g), FadeIn(m)], rt=.4)
        t.at("It went into height", FadeIn(T("speed became height", 3.2, 1.2, 48, EST)))
        t.at("like a ball", self.go(m, lambda a: b(3.8 * (1 - (1 - a) ** 2))), rt=2.4)
        t.at("paid for the climb", FadeIn(T("the kicks pay the climb", 3.2, -.4, 44, KICK)))

    def p_two_11(self, t):
        on = self.on()
        s, fly = self.ride(on, 0, .5)
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 9, 0, PI)), FadeIn(s)], rt=.3)
        t.at("Half a round", fly, FadeIn(tex(r"t = \pi\sqrt{\frac{a^3}{\mu}}", size=100).move_to([3.6, .9, 0])), rt=2.6)
        t.at("two point three hours", FadeIn(T("2.3 hours", 3.6, -1.0, 56, WAY)))

    def p_two_12(self, t):
        self.show([FadeIn(T("1.70 + 1.28", 0, 1.5, 60, KICK))], rt=.4)
        t.at("two point nine seven", FadeIn(T("≈ 2.97 km/s", 0, .4, 72, KICK)))
        t.at("Hohmann is the minimum", FadeIn(self.card(["two circles, one plane, two kicks:", "Hohmann is the minimum"], (0, -1.6, 0), 10.0, 46, GREEN)))

    def p_two_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("A kick forward", "a kick, half an ellipse, a kick", WAY), ("the speed that you need", "kick = need − have", KICK)], 0, .7, 1.6, 52)

    # ============================================================ 5 - three
    def p_three_1(self, t):
        self.show([FadeIn(T("2 kicks", -3.4, .8, 64, WAY))], rt=.4)
        t.at("What about three", FadeIn(T("3 kicks?", 3.4, .8, 64, EST)))
        t.at("a detour be cheaper", FadeIn(T("a detour, cheaper than the direct way?", 0, -1.2, 48)))

    def far(self):
        """Small circle, target and detour: a sketch with 1 : 3 : 5.5."""
        o, k = (-3.4, .9), .56 / 7000
        return o, k, self.on(R1, 5.5 * R1, o, k), self.on(3 * R1, 5.5 * R1, o, k)

    def p_three_2(self, t):
        o, k, a, b = self.far()
        o2 = (-3.4, -1.25)
        a, b = self.on(R1, 5.5 * R1, o2, k), self.on(3 * R1, 5.5 * R1, o2, k)
        self.show([FadeIn(self.ball(o2, k)), FadeIn(self.circ(R1, SMALL, 6, o=o2, k=k)), FadeIn(self.circ(3 * R1, LARGE, 6, o=o2, k=k))], rt=.4)
        t.at("far beyond your target", FadeIn(Dot(a.at(0), radius=.13, color=KICK)), Create(a.path(WAY, 8, 0, PI)), FadeIn(T("1 · far beyond", 3.5, 1.5, 44, KICK)), rt=1.4)
        t.at("for the second time", FadeIn(Dot(a.at(PI), radius=.13, color=KICK)), FadeIn(T("2 · lift the lowest point", 3.5, .4, 40, KICK)))
        t.at("Then you fall back in", Create(b.path(GREEN, 8, PI, TAU)), rt=1.4)
        t.at("the third kick goes backwards", FadeIn(Dot(b.at(0), radius=.13, color=RED)), FadeIn(T("3 · backwards", 3.5, -.7, 44, RED)))
        t.at("bi elliptic transfer", FadeIn(T("bi-elliptic transfer", 3.5, -2.0, 44, EST)))

    def p_three_3(self, t):
        self.show([], rt=.1)
        t.at("everything is slow", FadeIn(T("far out, everything is slow", 0, 1.8, 52, SMALL)))
        t.at("nearly standing still", FadeIn(arrow2([-4.6, -.6, 0], [-4.0, -.6, 0], GREEN, sw=12, tip=.28)))
        t.at("a small kick changes a lot", FadeIn(arrow2([-2.2, -.6, 0], [.5, -.6, 0], WAY, sw=12, tip=.36)), FadeIn(T("a small kick", -3.8, -1.6, 40)), FadeIn(T("changes everything", 3.6, -.6, 42, WAY)))

    def p_three_4(self, t):
        self.show([FadeIn(Line([-6.0, .4, 0], [5.6, .4, 0], color=GREY_B, stroke_width=6))], rt=.3)
        x = lambda n: -6.0 + 11.4 * n / 60  # noqa: E731
        dot = lambda n, c, s: VGroup(Dot([x(n), .4, 0], radius=.17, color=c), T(s, x(n) + (.1 if n == 1 else 0), 1.1, 44, c))  # noqa: E731
        t.at("twenty times farther", FadeIn(dot(1, SMALL, "1")), FadeIn(dot(20, LARGE, "20")), FadeIn(T("target", x(20), -.4, 40, LARGE)))
        t.at("goes out to sixty", FadeIn(dot(60, WAY, "60")), FadeIn(T("detour", x(60), -.4, 40, WAY)))
        t.at("less than two hundred", FadeIn(T("here: 0.18 km/s", 3.4, -1.3, 42, WAY)))
        t.at("Half a kilometre per second", FadeIn(T("kick: 0.5 km/s", 3.4, -2.1, 42, KICK)))

    def p_three_5(self, t):
        self.show([], rt=.1)
        t.at("Hohmann needs", FadeIn(T("Hohmann", -3.4, 1.3, 50, WAY)), FadeIn(T("4.04 km/s", 2.6, 1.3, 58, WAY)))
        t.at("The detour needs", FadeIn(T("detour", -3.4, 0, 50, GREEN)), FadeIn(T("3.93 km/s", 2.6, 0, 58, GREEN)))
        t.at("one hundred metres per second", FadeIn(T("100 m/s cheaper", 0, -1.6, 54, EST)))

    def p_three_6(self, t):
        o = np.array([-2.6, -.2, 0])
        c = lambda a: VGroup(Circle(1.7, color=WHITE, stroke_width=8).move_to(o), Line(o, o + 1.3 * np.array([np.sin(TAU * a), np.cos(TAU * a), 0]), color=EST, stroke_width=9))  # noqa: E731
        g = c(0)
        self.show([FadeIn(g)], rt=.4)
        t.at("Think about the clock", self.go(g, lambda a: c(2 * a)), FadeIn(T("the price?", 3.2, .2, 60, EST)), rt=3)

    def p_three_7(self, t):
        self.show([], rt=.1)
        s = 10.5 / 14.21
        t.at("a bit more than one day", FadeIn(Rectangle(width=1.148 * s, height=.7, stroke_width=0, fill_color=WAY, fill_opacity=1).move_to([-5.4, 1.2, 0], aligned_edge=LEFT)), FadeIn(T("Hohmann: 1 day", -1.9, 1.2, 44, WAY)))
        t.at("takes two weeks", FadeIn(Rectangle(width=10.5, height=.7, stroke_width=0, fill_color=GREEN, fill_opacity=1).move_to([-5.4, -.6, 0], aligned_edge=LEFT)), FadeIn(T("detour: 14 days", -3.3, .25, 44, GREEN)))
        t.at("you pay with time", FadeIn(T("a little fuel for a lot of time", 0, -1.9, 48, RED)))

    def p_three_8(self, t):
        g, P = self.graph((0, 30), (.3, .6), (), xname="large / small radius", yname="total kick (first speed = 1)", o=(-5.6, -2.2), w=7.2, h=4.2)
        g[-2].move_to([-.2, -2.6, 0])
        m = RR > 2.2
        self.show([FadeIn(g)], rt=.3)
        t.at("divided by the small one", FadeIn(self.curve(P, RR[m], HC[m], WAY, 9)), FadeIn(self.curve(P, RR[m][BC[m] < .6], BC[m][BC[m] < .6], GREEN, 7)), FadeIn(T("two kicks", 4.6, 1.9, 38, WAY)), FadeIn(T("three, limit", 4.6, 1.3, 38, GREEN)))
        t.at("eleven point nine four", FadeIn(DashedLine(P(11.94, .3), P(11.94, .58), color=WHITE, stroke_width=5)), FadeIn(T("below 11.94: two", 4.5, .1, 36, WAY)))
        t.at("fifteen point five eight", FadeIn(DashedLine(P(15.58, .3), P(15.58, .58), color=WHITE, stroke_width=5)), FadeIn(T("above 15.58:", 4.5, -.8, 40, GREEN)), FadeIn(T("three can win", 4.5, -1.4, 40, GREEN)))

    def p_three_9(self, t):
        self.show([], rt=.1)
        t.at("below this limit", FadeIn(T("most trips: ratio below 11.94", 0, 1.3, 52)))
        t.at("television satellites", FadeIn(T("television satellites: 6 to 7", 0, 0, 52, LARGE)))
        t.at("two kicks are the best", FadeIn(T("two kicks are best", 0, -1.5, 60, WAY)))

    # ============================================================ 6 - turn
    def space(self, i, R=1.55, r=1.65, color=LARGE, o=(-3.3, -.2)):
        """The Earth with the equator plane and a circular orbit of r Earth radii with the inclination i. The nodes lie left and right."""
        v = View(-90, 18).at(pic(o), R)
        c = InSpace(Conic.radii(r * 6378.137, r * 6378.137 + 1e-6), i, 0)
        return v, c, self.space_path(v, c.curve(), color, 8)

    def globe3(self, o=(-3.3, -.2), R=1.55):
        return self.globe(o, R, View(-90, 18))

    def p_turn_1(self, t):
        v, c, p = self.space(0, color=GREY_B)
        q = self.space(28)[2]
        self.show([FadeIn(self.globe3()), FadeIn(q)], rt=.4)
        t.at("Its orbit is tilted", FadeIn(T("tilted", 3.5, 1.4, 56, LARGE)))
        t.at("the orbit and the equator", FadeIn(p), FadeIn(T("the equator plane", 3.5, .3, 44, GREY_B)))
        t.at("turn the whole plane", FadeIn(T("how do we turn it?", 3.5, -1.2, 48, EST)))

    def p_turn_2(self, t):
        o = np.array([-3.6, -1.0, 0])
        A = lambda d, c: arrow2(o, o + 3.4 * np.array([np.cos(d * D), np.sin(d * D), 0]), c, sw=14, tip=.4)  # noqa: E731
        g = A(5, WAY)
        self.show([FadeIn(sat(o, 2.4)), FadeIn(A(5, GREEN))], rt=.4)
        t.at("turn this arrow", FadeIn(g), self.go(g, lambda a: A(5 + 35 * smooth(a), WAY)), rt=1.6)
        t.at("Its length can stay", FadeIn(T("same length", 3.5, .8, 50)))
        t.at("Only its direction", FadeIn(T("new direction", 3.5, -.2, 50, WAY)))

    def p_turn_3(self, t):
        g = self.tri((-6.0, -1.4), 1, 1, 32, 5.2, GREEN, WAY)
        self.show([FadeIn(g[0]), FadeIn(g[1])], rt=.4)
        t.at("the angle of the turn", FadeIn(Arc(1.7, 0, 32 * D, color=WHITE, stroke_width=6).shift([-6.0, -1.4, 0])), FadeIn(tex(r"\Delta i", size=56).move_to([-3.6, -.7, 0])))
        t.at("is the third side", FadeIn(g[2]), FadeIn(tex(r"\Delta v", size=72, color=KICK).move_to([-.35, .1, 0])))
        t.at("two times v", FadeIn(tex(r"\Delta v = 2\, v \sin\frac{\Delta i}{2}", size=76, color=KICK).move_to([3.9, .3, 0])))

    def p_turn_4(self, t):
        self.show([FadeIn(T("a low orbit", 0, 2.35, 38, GREY_A))], rt=.3)
        t.at("seven point seven", FadeIn(T("7.7 km/s", 0, 1.6, 60, GREEN)))
        t.at("by one degree", FadeIn(T("turn by 1°", 0, .3, 72, WAY)))
        t.at("What does that cost", FadeIn(T("cost?", 0, -1.4, 72, EST)))

    def p_turn_5(self, t):
        self.show([], rt=.1)
        t.at("One hundred and thirty four", FadeIn(T("134 m/s", 0, 1.3, 96, KICK)))
        t.at("one single degree", FadeIn(T("for 1°", 0, .1, 54, WAY)))
        t.at("as fast as before", FadeIn(T("not faster, not higher", 0, -1.5, 50, GREY_A)))

    def p_turn_6(self, t):
        g = self.tri((-5.4, -2.0), 1, 1, 60, 4.1, GREEN, WAY)
        self.show([FadeIn(g[0]), FadeIn(g[1])], rt=.4)
        t.at("three equal sides", FadeIn(g[2]), FadeIn(T("60°", -4.0, -1.3, 44)))
        t.at("as large as the whole speed", FadeIn(tex(r"\Delta v = v", size=110, color=KICK).move_to([3.4, .9, 0])))
        t.at("pay once more", FadeIn(T("the whole speed again", 3.4, -.8, 40, RED)))

    def p_turn_7(self, t):
        self.show([], rt=.1)
        t.at("The speed is in it", FadeIn(tex(r"\Delta v = 2\, v \sin\frac{\Delta i}{2}", size=84).move_to([0, 1.7, 0])))
        a, b = self.tri((-6.0, -1.7), C1, C1, 10, .62, SMALL, SMALL), self.tri((1.0, -1.7), C2, C2, 10, .62, LARGE, LARGE)
        t.at("On our small circle", FadeIn(a), FadeIn(T("10°, small circle", -3.8, -2.4, 38, SMALL)))
        t.at("one point three two", FadeIn(T("1.32", -.5, -1.2, 46, KICK)))
        t.at("On the large circle", FadeIn(b), FadeIn(T("10°, large circle", 2.6, -2.4, 38, LARGE)))
        t.at("zero point seven six", FadeIn(T("0.76", 4.5, -1.3, 46, KICK)))

    def p_turn_8(self, t):
        P = [np.array([-5.6, -2.0, 0])] + [np.array([-4.8 - .8 * np.cos(q), 1.0 + .8 * np.sin(q), 0]) for q in np.linspace(0, PI, 24)] + [np.array([-4.0, -2.0, 0])]
        self.show([FadeIn(VMobject(color=GREY_D, stroke_width=52).set_points_as_corners(P))], rt=.3)
        t.at("It's like a car", FadeIn(self.car(0, 0).rotate(PI / 2).move_to([-5.6, -.4, 0])))
        t.at("brake first", FadeIn(T("a car: brake, then turn", 1.8, 1.2, 46)))
        t.at("go far out", FadeIn(T("in orbit: go far out,", 1.8, -.5, 46, LARGE)))
        t.at("slow for free", FadeIn(T("slow for free", 1.8, -1.2, 46, GREEN)))

    def p_turn_9(self, t):
        v, c, p = self.space(0, color=SMALL)
        q = self.space(28)[2]
        self.show([FadeIn(self.globe3()), FadeIn(q), FadeIn(p)], rt=.4)
        t.at("through the point of the kick", FadeIn(T("the new orbit goes", 3.6, 1.5, 42)), FadeIn(T("through this point", 3.6, .9, 42)))
        t.at("that lie in both planes", FadeIn(T("in both planes?", 3.6, -.7, 52, EST)))

    def p_turn_10(self, t):
        v, c, p = self.space(0, color=SMALL)
        q = self.space(28)[2]
        a, b = (v.p(s * 1.65 * c.N) for s in (-1, 1))
        self.show([FadeIn(self.globe3()), FadeIn(q), FadeIn(p)], rt=.4)
        t.at("along a line", FadeIn(DashedLine(a + (a - b) * .1, b + (b - a) * .1, color=EST, stroke_width=7)))
        t.at("only two points", FadeIn(Dot(a, radius=.18, color=KICK)), FadeIn(Dot(b, radius=.18, color=KICK)), FadeIn(T("only 2 points", 3.9, .8, 50, KICK)))
        t.at("The nodes", FadeIn(T("the nodes", 3.9, -.4, 56, KICK)))

    def p_turn_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("turning is expensive", "turning is expensive", RED), ("where you're slow", "do it where you're slow", LARGE), ("at a node", "do it at a node", KICK)], 0, 1.2, 1.4, 58)

    # ============================================================ 7 - both
    TK = 1.05                                                                              # units per km/s in the triangle at the top

    def top3(self, o=(-6.0, -1.7)):
        """Arrive with 3.08, leave with 4.36 km/s, 10 degrees apart. The angle is drawn three times larger."""
        o = pic(o)
        d = lambda v, x: o + self.TK * v * np.array([np.cos(x * D), np.sin(x * D), 0])  # noqa: E731
        return o, d(VA, 0), d(C2, 0), d(C2, 30), d(VA, 30)

    def p_both_1(self, t):
        on = self.on()
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 8, 0, PI))], rt=.4)
        t.at("turn by ten degrees", FadeIn(T("up, and turn by 10°", 3.6, 1.5, 46)))
        t.at("at the top", FadeIn(Dot(on.at(PI), radius=.18, color=KICK)), FadeIn(T("turn at the top", 3.6, .3, 46, WAY)))
        t.at("needs a kick there anyway", FadeIn(T("a kick is there anyway", 3.6, -.9, 38, KICK)))

    def p_both_2(self, t):
        o, a, c, n, _ = self.top3()
        self.show([FadeIn(arrow2(o, a, SMALL, sw=12, tip=.32)), FadeIn(arrow2(o, n, WAY, sw=12, tip=.32)), FadeIn(T("arrive", -4.5, -2.15, 38, SMALL)), FadeIn(T("needed", -4.4, .1, 38, WAY)), FadeIn(T("(angle drawn larger)", -4.3, -2.8, 30, GREY_B))], rt=.4)
        t.at("one kick for the speed", FadeIn(arrow2(a, c, KICK, sw=13, tip=.3)), FadeIn(T("speed: 1.28", 4.0, 1.4, 46, KICK)))
        t.at("one kick for the turn", FadeIn(arrow2(c, n, KICK, sw=13, tip=.3)), FadeIn(T("turn: 0.76", 4.0, .5, 46, KICK)))
        t.at("two point zero four", FadeIn(T("sum: 2.04 km/s", 4.0, -.6, 48, RED)))
        t.at("Can you do better", FadeIn(T("better?", 4.0, -1.8, 52, EST)))

    def p_both_3(self, t):
        self.show([FadeIn(Rectangle(width=6.4, height=4.0, color=WHITE, fill_color="#2f6b3a", fill_opacity=1, stroke_width=6).move_to([-2.6, -.4, 0]))], rt=.4)
        a, b, c = np.array([-5.8, -2.4, 0]), np.array([.6, -2.4, 0]), np.array([.6, 1.6, 0])
        t.at("walk along one side", FadeIn(arrow2(a, b, RED, sw=14, tip=.4)))
        t.at("along the other", FadeIn(arrow2(b, c, RED, sw=14, tip=.4)))
        t.at("straight across the grass", FadeIn(arrow2(a, c, EST, sw=14, tip=.4)), FadeIn(T("straight across", 4.1, .3, 50, EST)))

    def p_both_4(self, t):
        o, a, c, n, _ = self.top3()
        self.show([FadeIn(T("(angle drawn larger)", -4.3, -2.8, 30, GREY_B))], rt=.1)
        t.at("we arrive with", FadeIn(arrow2(o, a, SMALL, sw=12, tip=.32)), FadeIn(tex("v_1", size=60, color=SMALL).move_to([-4.4, -2.15, 0])))
        t.at("the arrow that we want", FadeIn(arrow2(o, n, WAY, sw=12, tip=.32)), FadeIn(tex("v_2", size=60, color=WAY).move_to([-4.3, .05, 0])))
        t.at("from one tip to the other", FadeIn(arrow2(a, n, KICK, sw=14, tip=.34)), FadeIn(tex(r"\Delta v", size=66, color=KICK).move_to([-1.4, -.6, 0])))
        t.at("the law of cosines", FadeIn(tex(r"\Delta v^2 = v_1^2 + v_2^2", size=70).move_to([3.5, .9, 0])), FadeIn(tex(r"-\,2\, v_1 v_2 \cos\Delta i", size=70).move_to([3.9, -.1, 0])))

    def p_both_5(self, t):
        self.show([], rt=.1)
        t.at("One kick", FadeIn(self.bar(-3.2, -2.0, 1.6 * BOTH, GREEN, "one kick", None, 2.0, 44)))
        t.at("one point four three", FadeIn(T("1.43", -3.2, -1.65 + 1.6 * BOTH, 52, GREEN)))
        t.at("Instead of two point zero four", FadeIn(self.bar(.6, -2.0, 1.6 * (D2 + T2), RED, "two kicks", "2.04", 2.0, 44)))
        t.at("one third less", FadeIn(T("same orbit,", 4.6, .4, 46)), FadeIn(T("a third less", 4.6, -.3, 46, GREEN)))

    def p_both_6(self, t):
        self.show([FadeIn(Rectangle(width=10, height=1.0, color=GREY_B, stroke_width=5).move_to([0, .6, 0])), FadeIn(T("the turn", 0, 1.6, 44))], rt=.4)
        t.at("into the first kick", FadeIn(Rectangle(width=.75, height=1.0, stroke_width=0, fill_color=SMALL, fill_opacity=1).move_to([-5, .6, 0], aligned_edge=LEFT)), FadeIn(T("first kick", -4.4, -.4, 42, SMALL)))
        t.at("five to ten per cent", FadeIn(T("5 to 10 %", -4.4, -1.1, 46, SMALL)))
        t.at("The large part belongs", FadeIn(Rectangle(width=9.25, height=1.0, stroke_width=0, fill_color=WAY, fill_opacity=.9).move_to([5, .6, 0], aligned_edge=RIGHT)), FadeIn(T("at the top: nearly all", 2.0, -.7, 46, WAY)))

    def p_both_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("never pay for two kicks", "never two kicks at the same place", RED), ("Put them into one", "one kick, straight across", GREEN)], 0, .7, 1.6, 54)

    # ============================================================ 8 - arrow
    def p_arrow_1(self, t):
        self.show([], rt=.1)
        t.at("One point seven", FadeIn(T("1.70", -4.6, 1.0, 64, KICK)))
        t.at("one point two eight", FadeIn(T("1.28", -2.2, 1.0, 64, KICK)))
        t.at("to buy the engine", FadeIn(T("enough to buy the engine", -3.0, -.4, 42, GREY_A)))
        o = np.array([2.6, -.2, 0])
        t.at("know the direction", FadeIn(sat(o, 2.4)), FadeIn(arrow2(o, o + [2.4, 1.3, 0], KICK, sw=14, tip=.4)), FadeIn(T("which way?", 3.9, -1.6, 46, EST)))

    def p_arrow_2(self, t):
        on = self.on()
        self.show([FadeIn(self.sky()), FadeIn(on.path(WAY, 6))], rt=.4)
        t.at("along the velocity", FadeIn(self.vel(on, 0, VP, WAY)), FadeIn(self.vel(on, PI, VA + 1, WAY)))
        t.at("make it one long", FadeIn(tex(r"\hat{\mathbf v} = \frac{\mathbf v}{\lvert\mathbf v\rvert}", size=92).move_to([3.5, 1.1, 0])))
        t.at("the size of the kick", FadeIn(tex(r"\Delta\mathbf v = \Delta v\;\hat{\mathbf v}", size=92, color=KICK).move_to([3.5, -.8, 0])))

    def mid(self, k=.3, o=(-4.9, -1.4), s=3.6 / R2):
        """The point in the middle of the climb: (orbit, point, need, have) with tips on the screen."""
        on = self.on(o=o, k=s)
        p = on.at(NU)
        return on, p, p + k * on.vec(NEED), p + k * on.vec(HAVE)

    def mid_pic(self, need=True):
        on, p, n, h = self.mid()
        o = on.o
        return on, p, n, h, VGroup(self.ball(tuple(o[:2]), on.k), self.circ(R1, SMALL, 5, o=tuple(o[:2]), k=on.k), on.path(WAY, 6, 0, PI), Dot(p, radius=.13, color=WHITE))

    def p_arrow_3(self, t):
        on, p, n, h, g = self.mid_pic()
        self.show([FadeIn(g)], rt=.4)
        t.at("in the middle of the climb", FadeIn(arrow2(p, h, WAY, sw=12, tip=.34)))
        t.at("on a circle", FadeIn(self.circ(RM, GREEN, 6, True, o=tuple(on.o[:2]), k=on.k)))
        t.at("The speed that we need", FadeIn(T("need − have?", 3.7, .6, 54, EST)))

    def p_arrow_4(self, t):
        on, p, n, h, g = self.mid_pic()
        self.show([FadeIn(g), FadeIn(self.circ(RM, GREEN, 5, True, o=tuple(on.o[:2]), k=on.k))], rt=.4)
        x = 3.0
        t.at("seven point seven seven", FadeIn(arrow2(p, h, WAY, sw=12, tip=.34)), FadeIn(T("have: 7.77", x, 1.6, 46, WAY)))
        t.at("six point six seven", FadeIn(T("need: 6.67", x, .8, 46, GREEN)))
        t.at("only one point one", FadeIn(T("only 1.1?", x, -.2, 50, RED)))
        t.at("by twenty two degrees", FadeIn(arrow2(p, n, GREEN, sw=12, tip=.34)), FadeIn(T("22° apart!", x, -1.4, 50, EST)))

    def p_arrow_5(self, t):
        self.show([], rt=.1)
        t.at("What do I want", FadeIn(self.block("want", (-4.2, 1.2), GREEN, 3.0, 1.3, 52)))
        t.at("What do I have", FadeIn(self.block("have", (0, 1.2), WAY, 3.0, 1.3, 52)), FadeIn(T("−", -2.1, 1.2, 60)))
        t.at("what I want, minus", FadeIn(T("=", 2.1, 1.2, 60)), FadeIn(self.block("kick", (4.2, 1.2), KICK, 3.0, 1.3, 52)))
        t.at("between the two arrows", FadeIn(tex(r"\Delta\mathbf v = \mathbf v_{\text{want}} - \mathbf v_{\text{have}}", size=96).move_to([0, -.9, 0])))

    def p_arrow_6(self, t):
        on, p, n, h, g = self.mid_pic()
        self.show([FadeIn(g)], rt=.4)
        t.at("A circle through this point", FadeIn(self.circ(RM, GREEN, 6, True, o=tuple(on.o[:2]), k=on.k)))
        t.at("Its speed follows", FadeIn(tex(r"\text{size: } \sqrt{\mu / r}", size=70, color=GREEN).move_to([3.7, 1.4, 0])))
        t.at("at a right angle", FadeIn(DashedLine(on.o, p, color=GREY_B, stroke_width=6)), FadeIn(arrow2(p, n, GREEN, sw=13, tip=.36)), FadeIn(T("at a right angle to r", 3.7, .3, 42)))
        t.at("a task for you", FadeIn(T("how? your task", 3.7, -1.2, 50, EST)))

    def p_arrow_7(self, t):
        on, p, n, h, g = self.mid_pic()
        self.show([FadeIn(g), FadeIn(arrow2(p, n, GREEN, sw=11, tip=.32)), FadeIn(arrow2(p, h, WAY, sw=11, tip=.32))], rt=.4)
        t.at("two point nine five", FadeIn(arrow2(h, n, KICK, sw=14, tip=.34)), FadeIn(T("2.95 km/s", 3.7, 1.4, 58, KICK)))
        t.at("what we thought", FadeIn(T("not 1.1", 3.7, .4, 46, RED)))
        t.at("stop the climb", FadeIn(T("it also stops the climb", 3.7, -.9, 38)))

    def p_arrow_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("subtract arrows", "subtract arrows, not numbers", KICK), ("only right when", "numbers: only in the same direction", GREY_A)], 0, .7, 1.6, 54)

    # ============================================================ 9 - budget
    def p_budget_1(self, t):
        self.show([FadeIn(self.tank((-4.4, -.2), 1.4, .9))], rt=.4)
        t.at("the engineers write a list", FadeIn(self.block(" ", (2.4, -.2), GREY_B, 6.6, 4.0, 40)), FadeIn(T("the life of a satellite", 2.4, 1.3, 42)))
        t.at("Every manoeuvre is on it", *[FadeIn(T(s, 2.4, .4 - .7 * j, 42, c)) for j, (s, c) in enumerate((("reach the orbit", KICK), ("keep the orbit", KICK), ("...", GREY_A)))])
        t.at("the delta v budget", FadeIn(T("delta v budget", -4.4, 2.2, 44, EST)))

    def p_budget_2(self, t):
        self.show([], rt=.1)
        t.at("One point seven for", FadeIn(T("kick 1", -3.0, 1.5, 50)), FadeIn(T("1.70 km/s", 2.4, 1.5, 54, KICK)))
        t.at("one point two eight", FadeIn(T("kick 2", -3.0, .5, 50)), FadeIn(T("1.28 km/s", 2.4, .5, 54, KICK)))
        t.at("looks completely harmless", FadeIn(T("a mistake that looks harmless", 0, -1.4, 56, RED)))

    def p_budget_3(self, t):
        self.show([], rt=.1)
        t.at("with the full mass at the start", FadeIn(self.block("kick 1", (-4.6, 1.2), KICK, 2.8, 1.2, 46)), FadeIn(self.tank((-1.8, 1.2), .7, 1)), FadeIn(T("full", -.4, 1.2, 44)))
        t.at("again with the full mass", FadeIn(self.block("kick 2", (-4.6, -1.2), KICK, 2.8, 1.2, 46)), FadeIn(self.tank((-1.8, -1.2), .7, 1)), FadeIn(T("full", -.4, -1.2, 44)))
        t.at("add up the two", FadeIn(T("+", -4.6, 0, 60)))
        t.at("What's wrong with that", FadeIn(T("what's wrong?", 3.6, 0, 60, RED)))

    def p_budget_4(self, t):
        self.show([FadeIn(self.block("kick 1", (-4.6, 1.2), KICK, 2.8, 1.2, 46)), FadeIn(self.tank((-1.8, 1.2), .7, 1)), FadeIn(self.block("kick 2", (-4.6, -1.2), KICK, 2.8, 1.2, 46))], rt=.4)
        t.at("is no longer full", FadeIn(self.tank((-1.8, -1.2), .7, .31)))
        t.at("it's much lighter", FadeIn(T("much lighter", 3.0, .4, 54, GREEN)))
        t.at("costs less than you think", FadeIn(T("so it needs less", 3.0, -.8, 50)))

    def p_budget_5(self, t):
        self.show([], rt=.1)
        t.at("one point seven eight", FadeIn(self.block("× 1.78", (-4.4, 1.2), KICK, 3.0, 1.3, 52)))
        t.at("one point five four", FadeIn(self.block("× 1.54", (-.9, 1.2), KICK, 3.0, 1.3, 52)))
        t.at("two point seven five", FadeIn(T("=", 1.3, 1.2, 60)), FadeIn(self.block("× 2.75", (3.6, 1.2), GREEN, 3.2, 1.3, 56)))
        t.at("the sum of the two kicks", FadeIn(T("1.70 + 1.28 ≈ 2.97 km/s: also × 2.75", 0, -.5, 46)))
        t.at("into fuel once", FadeIn(T("first add, then change into fuel", 0, -1.8, 50, EST)))

    def p_budget_6(self, t):
        w = 10.5
        f = 1 / (Q1 * Q2)
        self.show([FadeIn(Rectangle(width=w, height=1.4, color=WHITE, stroke_width=6).move_to([0, .3, 0]))], rt=.3)
        t.at("two point seven five tonnes", FadeIn(T("2.75 t at the start", 0, 1.7, 48)))
        t.at("one tonne arrives", FadeIn(Rectangle(width=w * f, height=1.4, stroke_width=0, fill_color=GREEN, fill_opacity=.85).move_to([w / 2, .3, 0], aligned_edge=RIGHT)), FadeIn(T("1 t arrives", 3.4, -1.0, 44, GREEN)))
        t.at("The rest is fuel", FadeIn(Rectangle(width=w * (1 - f), height=1.4, stroke_width=0, fill_color=KICK, fill_opacity=.85).move_to([-w / 2, .3, 0], aligned_edge=LEFT)), FadeIn(T("fuel", -1.9, -1.0, 44, KICK)))

    def p_budget_7(self, t):
        o = np.array([-5.4, -.6, 0])
        self.show([FadeIn(arrow2(o, o + [4.2, .6, 0], KICK, sw=14, tip=.4))], rt=.4)
        t.at("too strong", FadeIn(DashedLine(o, o + [4.8, .7, 0], color=GREY_B, stroke_width=5)))
        t.at("to the side", *[FadeIn(DashedLine(o, o + [4.1, y, 0], color=GREY_B, stroke_width=5)) for y in (1.2, .1)])
        t.at("gets a margin", FadeIn(T("every line: a margin", 3.4, 1.2, 46, EST)))
        t.at("a thousand flights", FadeIn(T("lecture 5:", 3.4, -.4, 42)), FadeIn(T("1000 flights", 3.4, -1.1, 46)))

    def p_budget_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("add up delta v", "add up delta v, not kilograms", KICK), ("Put a margin", "a margin on every line", EST), ("only once", "into fuel: once, at the end", GREEN)], 0, 1.2, 1.4, 56)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.1)
        t.at("A short burn is a kick", FadeIn(T("a burn is a kick", 0, 2.0, 56, KICK)))
        t.at("The rocket equation", FadeIn(self.rocket(100).move_to([0, .1, 0])))
        t.at("multiplies the mass", FadeIn(T("each km/s: × 1.4", 0, -1.9, 50)))

    def p_recap_2(self, t):
        on = self.on()
        self.show([FadeIn(self.sky())], rt=.4)
        t.at("Far out, you're slow", FadeIn(T("far out: slow", 3.6, 1.5, 48, LARGE)))
        t.at("the larger orbit is the faster", FadeIn(T("same place:", 3.6, .4, 44)), FadeIn(T("larger is faster", 3.6, -.2, 48, WAY)))
        t.at("two kicks forward", FadeIn(on.path(WAY, 8, 0, PI)), FadeIn(Dot(on.at(0), radius=.17, color=KICK)), FadeIn(Dot(on.at(PI), radius=.17, color=KICK)))
        t.at("you arrive slower", FadeIn(T("7.55 to 4.36 km/s", 3.6, -1.6, 44, GREY_A)))

    def p_recap_3(self, t):
        self.show([], rt=.1)
        self.rows(t, [("three kicks can be cheaper", "very far: three kicks, but slow", GREEN), ("do it far out", "turn far out, at a node", LARGE), ("together with another kick", "together with another kick", KICK)], 0, 1.2, 1.4, 54)

    def p_recap_4(self, t):
        self.show([], rt=.1)
        t.at("subtract arrows", FadeIn(self.tri((-2.6, -1.2), 1, .8, 34, 5.0, WAY, GREEN)))
        t.at("What I want", FadeIn(T("want − have", 0, 2.0, 56, KICK)))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["notebook", "two and three kicks,", "kicks as arrows"], (-3.4, 0, 0), 5.6, 44, EST)))
        t.at("A simulation then flies", FadeIn(T("a simulation flies them", -3.4, -2.0, 40, GREY_A)))
        t.at("On paper", FadeIn(self.card(["derivation D1", "the first kick", "as a formula"], (3.4, 0, 0), 5.2, 44, GREEN)))

    def p_recap_6(self, t):
        a, b = np.array([-4.6, -1.4, 0]), np.array([-1.6, 1.4, 0])
        self.show([FadeIn(self.globe((-4.0, .4), .8))], rt=.4)
        t.at("be at this point", FadeIn(Dot(a, radius=.17, color=SMALL)), FadeIn(Dot(b, radius=.17, color=LARGE)))
        t.at("forty minutes", FadeIn(T("in 40 minutes", 3.4, 1.0, 52, EST)))
        t.at("Which orbit is that", FadeIn(DashedVMobject(ArcBetweenPoints(a, b, 1.9, color=WAY, stroke_width=8), 16)), FadeIn(T("which orbit?", 3.4, -.3, 56, WAY)))
