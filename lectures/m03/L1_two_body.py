"""m03.L1 - The two-body problem: the pictures.

The words are in L1_two_body.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the vis-viva equation (derivation
D1), the eccentricity from mu, energy and h (D2), the proof that the
eccentricity vector is constant (exercise), the hyperbolic excess speed or the
eccentricity from two radii (drills), the curve of the energy error (the
learner sketches it first), and it does not answer the check-yourself questions.

Orbits are drawn to scale. Sources: L1_two_body.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

# ---------------------------------------------------------------------------- numbers
R4 = RE + 400                                                       # a tower as high as the station
G0, G4 = MU / RE ** 2 * 1e3, MU / R4 ** 2 * 1e3
VCIRC = np.sqrt(MU / R4)
FALL1, BEND1 = G4 / 2, VCIRC ** 2 / 2 / R4 * 1e3                    # m in the first second
assert round(G0, 1) == 9.8 and round(G4, 1) == 8.7 and .88 < G4 / G0 < .89
assert round(VCIRC, 1) == 7.7 and round(FALL1, 1) == 4.3 and round(BEND1, 1) == 4.3
assert round(TAU * R4 / VCIRC / 60) == 93
EX = Conic.apsis(7000, 9.4)                                         # the example of the lecture
VA = EX.h / EX.ra
assert EX.h == 65800 and round(EX.e, 2) == .55 and round(EX.a, -2) == 15600 and round(EX.ra, -2) == 24200 and round(VA, 1) == 2.7
assert round(EX.ra / EX.rp, 1) == 3.5 and round(EX.b / EX.a, 2) == .83 and round(EX.p, -1) == 10860
E_NEAR, E_FAR = (9.4 ** 2 / 2, MU / 7000), (VA ** 2 / 2, MU / EX.ra)
assert np.allclose(np.round(E_NEAR, 2), [44.18, 56.94]) and np.allclose(np.round(E_FAR, 2), [3.69, 16.45])
assert round(E_NEAR[0] - E_NEAR[1], 2) == round(E_FAR[0] - E_FAR[1], 2) == round(EX.energy, 2) == -12.76
assert round(9.4 * EX.h / MU, 2) == 1.55 and round(VA * EX.h / MU, 2) == .45
assert round(np.sqrt(MU / 7000), 1) == 7.5 and round(np.sqrt(2 * MU / 7000), 1) == 10.7
NINE = Conic.apsis(R4, 9)
assert round(NINE.ra, -3) == 15000 and Conic.apsis(R4, 12).e > 1
MOL = Conic.radii(RE + 1794, RE + 38567)
assert round(MOL.e, 3) == .692 and 11.9 < MOL.T / 3600 < 12
UPPER = .5 + MOL.e / PI                                             # share of the period between E = 90 and 270 degrees
assert .71 < UPPER < .73 and np.isclose(1 - 2 * MOL.frac(np.arccos(-MOL.e)), UPPER)
ISS_A = RE + (392 + 406) / 2
T_ISS = TAU * np.sqrt(ISS_A ** 3 / MU)
assert round(ISS_A) == 6777 and round(T_ISS / 60, 1) == round(1440 / 15.560843, 1) == 92.5
assert round((MU * (86164.0905 / TAU) ** 2) ** (1 / 3)) == 42164
assert round(TAU * np.sqrt(400 ** 3 / MU)) == 80 and round(ISS_A * 1e-6 * 1e3) == 7 and round(1.5e-6 * T_ISS * 1e3) == 8
assert round(1.5e-6 * 86400 * np.sqrt(MU / ISS_A), 1) == 1.0 and round(MU / 7000 ** 2 * 1e3, 1) == 8.1 and round(3.986004418e14 / 7000 ** 2 / 1e6) == 8

R_, V_, H_, E_ = r"\mathbf r", r"\mathbf v", r"\mathbf h", r"\mathbf e"
EPS = r"\varepsilon"
KIN, POT = "#ffb35c", "#7fc4ff"
OX, KX = (-1.62, -.3), 1.95e-4                                       # the example orbit in the left half


def throw(v0, n=400):
    """Path of a ball thrown horizontally from the tower: (x to the right, y up) from the centre of the Earth, until the ground."""
    orb = Conic.apsis(R4, v0)
    start = 0 if v0 > VCIRC else PI                                 # a slow throw starts at apoapsis
    P = []
    for q in np.linspace(start, start + PI, n):
        x = orb.pos(q)
        P.append((orb.r(q), q - start))
        if orb.r(q) < RE:
            break
    return [(r * np.sin(a), r * np.cos(a)) for r, a in P]


class Lecture(OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def ex(self, color=GREY_B, on=None):
        """The example orbit in the left half: (placed orbit, Earth, path)."""
        on = on or On(EX, OX, KX)
        return on, self.globe(on.o, RE * on.k), on.path(color)

    def tower(self, zoom=False):
        """The top of the Earth, to scale, with the tower. Returns the group and a function from km to the screen."""
        k, y0 = (.0024, -1.6)
        c = np.array([-3.6, y0 - RE * k, 0])

        def P(x, y):
            return c + k * np.array([x, y, 0])
        a = np.arcsin(6.6 * 2 / (2 * RE * k) * 1.0)
        A = [P(RE * np.sin(q), RE * np.cos(q)) for q in np.linspace(-.2, .72, 60)]
        A = [p for p in A if -6.6 <= p[0] <= 6.6 and p[1] >= -3.05]
        g = VGroup(Polygon(*A, [A[-1][0], -3.05, 0], [A[0][0], -3.05, 0], color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=3),
                   Polygon(P(-55, RE), P(-20, R4), P(20, R4), P(55, RE), color=GREY_A, fill_color=GREY_D, fill_opacity=1, stroke_width=3))
        return g, P

    def small(self, x, y, orb, k, color=GREY_B, rot=0.0, nu=None):
        on = On(orb, (x, y), k, rot)
        g = VGroup(self.globe(on.o, RE * k), on.path(color))
        if nu is not None:
            g.add(sat(on.at(nu), 1, np.arctan2(*on.dir(nu)[1::-1])))
        return on, g

    def vecs(self, on, nu, r=True, v=True, L=.14):
        """Position and velocity arrows at one place of an orbit."""
        p = on.at(nu)
        g = VGroup()
        if r:
            g.add(arrow2(on.o, p, RC, 7, .22))
        if v:
            g.add(arrow2(p, p + L * np.linalg.norm(on.orb.vel(nu)) * on.dir(nu), VC, 7, .22))
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        rng = np.random.default_rng(3)
        stars = VGroup(*[Dot([rng.uniform(-6.5, 6.5), rng.uniform(-1.2, 2.7), 0], radius=rng.uniform(.015, .04), color=GREY_A) for _ in range(90)])
        stars = VGroup(*[d for d in stars if not (abs(d.get_x()) < 4 and -.4 < d.get_y() < 1.4)])
        hill = VMobject(color="#1c2530", fill_color="#1c2530", fill_opacity=1, stroke_width=0).set_points_smoothly([[x, -2.2 + .5 * np.sin(.7 * x) + .2 * np.sin(1.9 * x), 0] for x in np.linspace(-7.2, 7.2, 30)])
        hill.add_line_to(np.array([7.2, -4.2, 0]))
        hill.add_line_to(np.array([-7.2, -4.2, 0]))
        hill.audit_ok = True
        f = ValueTracker(0)
        dot = always_redraw(lambda: Dot([-6 + 11 * f.get_value(), .3 + 6.5 * f.get_value() * (1 - f.get_value()), 0], radius=.09, color="#fff6c8"))
        self.show([FadeIn(stars), FadeIn(hill), FadeIn(dot)])
        self.add(dot)
        t.go("a bright point")
        self.play(f.animate.set_value(.52), run_time=4, rate_func=linear)
        self.stop(dot)
        t.at("That's the International Space Station", FadeIn(txt("International Space Station", 40).move_to([0, .9, 0])))
        t.at("four hundred kilometres above", FadeIn(txt("400 km high", 40, VEC).move_to([0, .1, 0])))

    def p_open_2(self, t):
        self.show([FadeIn(txt("Why doesn't it fall down?", 64, VEC).move_to([0, .2, 0]))])

    def p_open_3(self, t):
        self.show([FadeIn(T("“There's no gravity up there.”", 0, 2.45, 42))], rt=.6)
        t.at("But we can compute", FadeIn(self.bar(-2.2, -2.2, 3.2, GREY_B, "on the ground", "9.8 m/s²", 1.5)))
        t.at("almost ninety percent", FadeIn(self.bar(2.2, -2.2, 3.2 * G4 / G0, VEC, "at the station", "8.7 m/s²", 1.5)))

    def p_open_4(self, t):
        o = (-3.2, -.2)
        orb = Conic(R4, 0)
        on = On(orb, o, 1.9 / RE)
        f = ValueTracker(.05)
        s = self.fly(on, f, 1.0)
        self.show([FadeIn(self.globe(o, 1.9)), FadeIn(on.path(GREY_D, 4)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("no engine that holds it up", FadeIn(T("no engine that holds it up", 3.4, 1.4, 36)), f.animate(rate_func=linear).set_value(.2), rt=2)
        t.at("no wings", FadeIn(T("no wings", 3.4, .6, 36)), f.animate(rate_func=linear).set_value(.45), rt=2.5)
        t.at("one single equation", FadeIn(T("one equation", 3.4, -.8, 46, VEC)), f.animate(rate_func=linear).set_value(.75), rt=2)
        self.stop(s)

    def mol(self, o=(.07, -.2), k=1.45e-4):
        return On(MOL, o, k)

    def p_open_5(self, t):
        on = self.mol()
        f = ValueTracker(-.03)
        s = self.fly(on, f, 1.2)
        self.show([FadeIn(self.globe(on.o, RE * on.k)), FadeIn(T("a satellite: Molniya", 4.2, 2.3, 36))], rt=.6)
        t.at("At its lowest point", FadeIn(on.path(GREY_D, 5)), FadeIn(s), FadeIn(T("lowest: 1800 km", 4.1, 1.0, 34)))
        self.add(s)
        t.at("A few hours later", f.animate(rate_func=linear).set_value(.5), rt=4)
        t.at("over Russia", FadeIn(T("highest: 38 000 km", 4.1, .2, 34, VEC)), rt=.6)
        t.at("Then it comes all the way", f.animate(rate_func=linear).set_value(.97), rt=3)
        self.stop(s)

    def p_open_6(self, t):
        a = ValueTracker(0)
        c = always_redraw(lambda: self.craft_top(np.array([-3.4, -.2, 0]), np.degrees(a.get_value()), 1.1))
        self.show([FadeIn(c), FadeIn(T("how it turns", -3.4, 2.2, 38, GREY_B))], rt=.5)
        self.add(c)
        self.play(a.animate.set_value(1.2), run_time=2.5)
        self.stop(c)
        t.at("We never asked where it is", FadeIn(T("where it is", 3.4, 2.2, 38, VEC)))
        on = On(Conic(9000, .2), (3.2, -.3), 1.0 / RE)
        t.at("a small point", FadeIn(self.globe(on.o, 1.0)), FadeIn(on.path(GREY_D, 5)))
        f = ValueTracker(.1)
        d = always_redraw(lambda: Dot(on.at(on.orb.nu(f.get_value())), radius=.13, color=VEC))
        self.add(d)
        t.at("we follow the path", f.animate(rate_func=linear).set_value(.9), rt=2.6)
        self.stop(d)

    def p_open_7(self, t):
        g = self.goals(t, ["the cross product", "a quantity that stays constant", "the state: a list of numbers"], ["The cross product", "The idea that a quantity", "the state, the list"], "what you need from before", 40)
        assert len(g) == 3

    def p_open_8(self, t):
        self.goals(t, ["write down the equation of motion", "name the three constants of an orbit", "compute shape, size and period"], ["Write down the equation", "Name the three quantities", "compute the shape of an orbit"], "after this lecture, you can", 40)

    # ============================================================ 1 falling
    def p_fall_1(self, t):
        g, P = self.tower()
        self.show([HD("an experiment in your head")], rt=.6)
        t.at("You stand on a tower", FadeIn(g), rt=1)
        t.at("as high as the station", FadeIn(T("400 km", -4.9, -.9, 34, VEC)))
        t.at("take away the air", FadeIn(T("no air", 3.4, 1.4, 38)))
        ball = Dot(P(0, R4) + [0, .12, 0], radius=.12, color=VEC)
        t.at("you throw a ball", FadeIn(ball), FadeIn(arrow2(P(0, R4) + [.15, .12, 0], P(0, R4) + [1.6, .12, 0], VC, 9, .3)))

    def flight(self, P, v0, color, sw=6):
        X = [P(x, y) for x, y in throw(v0)]
        return VMobject(color=color, stroke_width=sw).set_points_as_corners(X), X[-1]

    def p_fall_2(self, t):
        g, P = self.tower()
        self.show([FadeIn(g)], rt=.6)
        ball = Dot(P(0, R4), radius=.12, color=VEC)
        self.add(ball)
        t.at("it falls straight down", ball.animate(rate_func=rate_functions.ease_in_quad).move_to(P(70, RE)), rt=1.2)
        a, ea = self.flight(P, 2, GREY_B)
        t.at("with two kilometres per second", Create(a), rt=1.6)
        t.at("hits the ground", FadeIn(T("2 km/s", ea[0], ea[1] - .5, 34)))
        b, eb = self.flight(P, 5, VEC)
        t.at("with five kilometres per second", Create(b), rt=2.4)
        t.at("much farther", FadeIn(T("5 km/s", eb[0] + .1, eb[1] + 1.0, 36, VEC)))

    def p_fall_3(self, t):
        g, P = self.tower()
        self.show([FadeIn(g)], rt=.6)
        t.at("The Earth is a ball", FadeIn(DashedLine(P(0, RE), P(2600, RE), color=GREY_B, stroke_width=5)), FadeIn(T("a flat ground would be here", 2.6, -1.2, 32, GREY_B)))
        t.at("the ground bends away", *[FadeIn(arrow2(P(x, RE), P(x, np.sqrt(RE ** 2 - x ** 2)), TC, 7, .22)) for x in (1300, 1900, 2500)])
        b, eb = self.flight(P, 5, VEC)
        t.at("The faster you throw", Create(b), rt=2)

    def p_fall_4(self, t):
        self.show([FadeIn(txt("the ground bends away", 50).move_to([0, 1.2, 0])), FadeIn(txt("as fast as the ball falls?", 50, VEC).move_to([0, .1, 0]))])

    def p_fall_5(self, t):
        self.show([FadeIn(T("gravity at 400 km", -3.3, 2.1, 38, GREY_B))], rt=.6)
        t.at("eight point seven metres", FadeIn(tex(r"8.7\ \mathrm{m/s^2}", size=80, color=TC).move_to([-3.3, 1.1, 0])))
        b = Dot([3.4, 1.9, 0], radius=.16, color=VEC)
        t.at("In the first second", FadeIn(b), FadeIn(T("after 1 second", 3.4, 2.45, 34, GREY_B)))
        t.at("a ball falls half of that", b.animate(rate_func=rate_functions.ease_in_quad).move_to([3.4, -1.7, 0]), rt=1)
        t.at("about four point three metres", FadeIn(self.span((3.4, 1.9), (3.4, -1.55), VEC, "4.3 m", .55, 46)))

    def p_fall_6(self, t):
        # one second of flight along the circle, heights stretched
        a, b = np.array([-5.6, 1.7, 0]), np.array([4.0, 1.7, 0])
        x = np.linspace(0, 1, 60)
        C = VMobject(color=GREY_B, stroke_width=6).set_points_as_corners([a + [9.6 * u, -2.6 * u * u, 0] for u in x])
        self.show([FadeIn(C), FadeIn(Dot(a, radius=.14, color=VEC))], rt=.6)
        t.at("the speed at which a circle", FadeIn(T("a circle around the Earth", -2.6, -.4, 34, GREY_B)))
        t.at("about seven point seven kilometres", FadeIn(arrow2(a, a + [2.2, 0, 0], VC, 10, .3)), FadeIn(T("7.7 km/s", -4.5, 2.35, 38, VC)))
        t.at("straight ahead", Create(DashedLine(a, b, color=VEC, stroke_width=5)), FadeIn(T("7.7 km", .6, 2.2, 38, VEC)))
        t.at("the circle has moved down", FadeIn(arrow2(b, b + [0, -2.5, 0], TC, 10, .3)), FadeIn(T("4.3 m", 5.0, .5, 42, TC)))
        t.at("by the same four", FadeIn(T("not to scale", -5.0, -2.8, TS, GREY_B)), FadeIn(T("the same as the fall", 3.6, -1.6, 36, VEC)))

    def p_fall_7(self, t):
        o, R = np.array([-3.2, -.2, 0]), 1.9
        orb = Conic(R4, 0)
        on = On(orb, o, R / RE, PI / 2, True)
        f = ValueTracker(0)
        s = always_redraw(lambda: Dot(on.at(orb.nu(f.get_value())), radius=.14, color=VEC))
        tw = Polygon(o + [-.09, R, 0], o + [-.03, R4 * on.k, 0], o + [.03, R4 * on.k, 0], o + [.09, R, 0], color=GREY_A, fill_color=GREY_B, fill_opacity=1, stroke_width=3)
        self.show([FadeIn(self.globe(o, R)), FadeIn(tw), FadeIn(on.path(GREY_D, 4)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("still four hundred kilometres high", FadeIn(T("fallen, but not lower", 3.4, 1.4, 38)), rt=.6)
        t.at("And in the next second", f.animate(rate_func=linear).set_value(.9), rt=4.6)
        t.at("After about ninety three minutes", FadeIn(T("93 minutes for one round", 3.4, .2, 38, VEC)), rt=.6)
        t.at("from behind", f.animate(rate_func=linear).set_value(1), rt=.4)
        self.stop(s)

    def p_fall_8(self, t):
        self.show([FadeIn(txt("An orbit is a fall", 58, VEC).move_to([0, .9, 0]))])
        t.at("just so fast to the side", FadeIn(txt("that always misses the Earth.", 46).move_to([0, -.3, 0])))

    def person(self, at, k=1.0):
        c = GREY_A
        g = VGroup(Circle(.26, color=c, fill_color=c, fill_opacity=1).move_to([0, .62, 0]), RoundedRectangle(width=.5, height=.75, corner_radius=.15, color=c, fill_color=c, fill_opacity=1).move_to([0, 0, 0]),
                   Line([-.2, .25, 0], [-.75, .5, 0], color=c, stroke_width=11), Line([.2, .25, 0], [.75, .1, 0], color=c, stroke_width=11),
                   Line([-.13, -.35, 0], [-.4, -.95, 0], color=c, stroke_width=11), Line([.13, -.35, 0], [.45, -.85, 0], color=c, stroke_width=11))
        return g.scale(k, about_point=ORIGIN).rotate(-.25, about_point=ORIGIN).shift(np.asarray(at, float))

    def p_fall_9(self, t):
        box = RoundedRectangle(width=5.4, height=3.6, corner_radius=.3, color=GREY_B, stroke_width=7).move_to([-3.4, .5, 0])
        man, pen = self.person([-4.4, .5, 0], 1.1), Line([-2.2, .3, 0], [-1.7, .8, 0], color=VEC, stroke_width=10)
        self.show([FadeIn(box)], rt=.6)
        dn = lambda x: arrow2([x, -1.5, 0], [x, -2.7, 0], TC, 9, .28)
        t.at("The astronaut falls", FadeIn(man), FadeIn(dn(-4.4)))
        t.at("the pen falls", FadeIn(pen), FadeIn(dn(-2.0)))
        t.at("the station around them falls", FadeIn(dn(-3.2)))
        t.at("the same acceleration", FadeIn(T("the same acceleration", 3.4, 1.7, 38, TC)))
        t.at("the mass of the falling thing", FadeIn(T("the mass plays no role", 3.4, .9, 36)))
        t.at("So nothing presses", FadeIn(T("nothing presses on the floor", 3.4, .1, 34)))
        t.at("They float because", FadeIn(T("everything falls together", 3.4, -1.2, 38, VEC)))

    def fan(self):
        """The Earth with all throws, to scale. The tower is at the top, the throw goes to the right."""
        k = 2.4e-4
        o = np.array([-2.2, 2.45 - R4 * k, 0])
        return o, k, self.globe(o, RE * k)

    def p_fall_10(self, t):
        o, k, g = self.fan()
        self.show([FadeIn(g), FadeIn(On(Conic(R4, 0), o, k).path(GREY_D, 4))], rt=.6)
        on = On(NINE, o, k, PI / 2, True)
        f = ValueTracker(0)
        s = always_redraw(lambda: Dot(on.at(NINE.nu(f.get_value())), radius=.12, color=VEC))
        self.add(s)
        t.at("With nine kilometres per second", FadeIn(T("9 km/s", 1.4, -1.0, 38, VEC)), f.animate(rate_func=linear).set_value(.25), rt=1.6)
        t.at("fifteen thousand kilometres", FadeIn(self.span(o, on.at(PI), GREY_B)), FadeIn(T("15 000 km", -5.4, -2.35, 32, GREY_B)), f.animate(rate_func=linear).set_value(.5), rt=2)
        t.at("turns around", Create(on.path(VEC, 5)), f.animate(rate_func=linear).set_value(1), rt=2.6)
        h = On(Conic.apsis(R4, 12), o, k, PI / 2, True)
        t.at("with twelve kilometres per second", Create(h.path(C1, 6, 0, 1.75, 60)), FadeIn(T("12 km/s", 3.6, 1.6, 38, C1)), rt=2)
        self.stop(s)

    def p_fall_11(self, t):
        o, k, g = self.fan()
        g2, P = VGroup(), None
        self.show([FadeIn(g)], rt=.5)
        X = [o + k * np.array([x, y, 0]) for x, y in throw(5)]
        rows = (("A slow throw comes down", VMobject(color=GREY_A, stroke_width=6).set_points_as_corners(X), "slow: it comes down", GREY_A, 1.4),
                ("The right throw gives a circle", On(Conic(R4, 0), o, k, PI / 2, True).path(C2, 6), "right: a circle", C2, .6),
                ("A faster one gives", On(NINE, o, k, PI / 2, True).path(VEC, 6), "faster: a long curve", VEC, -.2),
                ("a very fast one leaves", On(Conic.apsis(R4, 12), o, k, PI / 2, True).path(C1, 6, 0, 1.45, 60), "very fast: gone", C1, -1.0))
        for cue, m, s, c, y in rows:
            t.at(cue, Create(m), FadeIn(txt(s, 34, c).move_to([1.4, y - .7, 0], aligned_edge=LEFT)), rt=1)

    # ============================================================ 2 the equation
    def two(self, with_r=False):
        on = On(Conic(11500, 0), (-3.6, -.9), 1.25 / RE)
        nu = 48 * D
        p = on.at(nu)
        return on, p, self.globe(on.o, 1.25)

    def p_model_1(self, t):
        on, p, g = self.two()
        self.show([FadeIn(T("the two-body problem", 0, 2.45, 38, GREY_B))], rt=.6)
        t.at("the Earth and the satellite", FadeIn(g), FadeIn(sat(p, 1.6, .4)))
        t.at("both of them as points", FadeIn(Dot(on.o, radius=.12, color=WHITE)), FadeIn(Dot(p, radius=.12, color=WHITE)), FadeIn(T("both are points", 3.4, 1.0, 40)))
        t.at("a perfectly round ball", FadeIn(T("the Earth: a round ball", 3.4, .1, 36, GREY_B)))
        t.at("with its mass spread evenly", FadeIn(T("the same in all directions", 3.4, -.6, 36, GREY_B)))

    def p_model_2(self, t):
        on, p, g = self.two()
        self.show([FadeIn(g), FadeIn(sat(p, 1.6, .4)), FadeIn(Dot(on.o, radius=.12, color=WHITE))], rt=.6)
        l_ = tex(R_, size=64, color=RC).move_to(.22 * on.o + .78 * p + [-.38, .32, 0])
        t.at("It starts at the centre", GrowFromPoint(arrow2(on.o, p, RC, 10, .3), on.o), FadeIn(l_), rt=1.4)
        t.at("where the satellite is", FadeIn(T("where the satellite is", 3.4, 1.2, 38, RC)))
        t.at("Its length is the distance", FadeIn(T("r: distance to the centre", 3.4, .2, 38)))
        t.at("and not to the ground", FadeIn(T("not to the ground", 3.4, -.6, 38, C1)))

    def p_model_3(self, t):
        self.show([HD("Newton's law of gravity")], rt=.6)
        o = np.array([-5.0, -.2, 0])
        self.play(FadeIn(self.globe(o, .8)), run_time=.6)
        t.at("straight towards the centre", FadeIn(Dot(o + [2.6, 0, 0], radius=.14, color=GOLD_)), FadeIn(arrow2(o + [2.6, 0, 0], o + [1.2, 0, 0], TC, 12, .32)))
        t.at("If you're twice as far", FadeIn(Dot(o + [5.2, 0, 0], radius=.14, color=GOLD_)), FadeIn(arrow2(o + [5.2, 0, 0], o + [4.75, 0, 0], TC, 12, .28)),
             FadeIn(self.span(o + [0, -1.2, 0], o + [2.6, -1.2, 0], GREY_B, "1", 0, 38, -1)), FadeIn(self.span(o + [0, -2.1, 0], o + [5.2, -2.1, 0], GREY_B, "2", 0, 38, -1)))
        t.at("only one quarter", FadeIn(T("pull 1", o[0] + 2.4, .7, 38, TC)), FadeIn(T("pull ¼", o[0] + 5.2, .7, 38, TC)), FadeIn(self.num([r"\frac{1}{r^2}"], {0: TC}, 100, (4.2, -.2))))

    def eom(self, size=100, at=(0, .6)):
        """r'' = - mu / r^3 r, in parts: 0 r'', 1 =, 2 minus, 3 mu/r^3, 4 r."""
        return self.num([r"\ddot{\mathbf r}", "=", "-", r"\frac{\mu}{r^3}", R_], {0: TC, 4: RC}, size, at)

    def p_model_4(self, t):
        m = self.eom()
        self.show([HD("the equation of motion")], rt=.6)
        t.at("The acceleration of the satellite", FadeIn(m[0]), FadeIn(m[1]))
        t.at("minus mu", FadeIn(m[2]), FadeIn(m[3]))
        t.at("times the vector r", FadeIn(m[4]))
        t.at("go through the parts", FadeIn(T("acceleration", m[0].get_x() - .3, -1.0, 34, TC)), FadeIn(T("position", m[4].get_x() + .4, -1.0, 34, RC)))

    def p_model_5(self, t):
        on, p, g = self.two()
        m = self.eom(84, (3.4, 1.3))
        self.show([FadeIn(g), FadeIn(sat(p, 1.6, .4)), FadeIn(m)], rt=.6)
        t.at("points away from the Earth", GrowFromPoint(arrow2(on.o, p, RC, 10, .3), on.o))
        u = unit(on.o - p)
        t.at("The minus sign turns it around", FadeIn(arrow2(p, p + 1.0 * u, TC, 13, .34)), Create(SurroundingRectangle(m[2], color=VEC, buff=.12, stroke_width=5)))
        t.at("back to the centre", FadeIn(T("back to the centre", 3.4, -.6, 38, TC)))

    def p_model_6(self, t):
        m = self.eom(84, (0, .9))
        self.show([FadeIn(m)], rt=.6)
        t.at("the square of the distance", FadeIn(self.num([r"\frac{1}{r^2}\ ?"], {}, 80, (0, -1.3))))
        t.at("say r cubed", Create(SurroundingRectangle(m[3], color=VEC, buff=.12, stroke_width=5)))

    def p_model_7(self, t):
        a = self.num([r"\frac{\mu}{r^3}", R_, "=", r"\frac{\mu}{r^2}", r"\frac{\mathbf r}{r}"], {1: RC, 3: TC, 4: RC}, 92, (0, 1.0))
        self.show([FadeIn(a[:2])], rt=.6)
        t.at("One of the three factors", FadeIn(a[2]), FadeIn(a[4]))
        t.at("an arrow of length one", FadeIn(T("the direction, length 1", 3.7, -.8, 36, RC)))
        t.at("the square that we wanted", FadeIn(a[3]), FadeIn(T("the strength", -1.0, -.8, 36, TC)))
        t.at("mu over r squared", FadeIn(self.num([r"|\ddot{\mathbf r}| = \frac{\mu}{r^2}"], {0: TC}, 72, (0, -2.0))))

    def p_model_8(self, t):
        self.show([FadeIn(self.num([r"\mu"], {0: VEC}, 110, (-3.75, .7))), FadeIn(T("the Earth's gravity in one number", 1.6, 2.2, 36))], rt=.6)
        g = self.num([r"= G\,(", r"m_\oplus", "+", r"m_{\text{sat}}", ")"], {}, 84, (0, .7))
        t.at("the gravitational constant", FadeIn(g))
        t.at("so light compared to the Earth", FadeIn(strike(g[2:4])))
        t.at("Its value is", FadeIn(self.num([r"\mu = 398\,600\ \mathrm{km^3/s^2}"], {0: VEC}, 80, (0, -1.4))))

    def p_model_9(self, t):
        self.show([FadeIn(self.num([r"\frac{\mu}{r^2}"], {0: TC}, 92, (-4.9, 1.0)))], rt=.6)
        t.at("We divide mu by", FadeIn(self.num([r"= \frac{398\,600}{7000^2}"], {}, 92, (-1.6, 1.0))))
        t.at("zero point zero zero eight one", FadeIn(self.num([r"= 0.0081\ \mathrm{km/s^2}"], {}, 72, (3.6, 1.0))))
        t.at("that's eight point one", FadeIn(self.num([r"= 8.1\ \mathrm{m/s^2}"], {0: VEC}, 80, (0, -.9))))
        t.at("Close to the nine point eight", FadeIn(T("on the ground: 9.8", 0, -2.1, 36, GREY_B)))

    def p_model_10(self, t):
        x = tex(r"\begin{bmatrix} x\\ y\\ z\\ v_x\\ v_y\\ v_z \end{bmatrix}", size=52).move_to([-4.3, -.3, 0])
        self.show([HD("the state: six numbers")], rt=.6)
        t.at("a list of six numbers", FadeIn(x))
        t.at("Three for the position", FadeIn(T("position", -2.4, .75, 38, RC)))
        t.at("three for the velocity", FadeIn(T("velocity", -2.4, -1.3, 38, VC)))
        t.at("The position changes with", FadeIn(self.num([r"\dot{\mathbf r}", "=", V_], {0: RC, 2: VC}, 76, (3.0, .75))))
        t.at("the velocity changes with", FadeIn(self.num([r"\dot{\mathbf v}", "=", r"-\frac{\mu}{r^3}", R_], {0: VC, 3: RC}, 76, (3.4, -1.2))))

    def p_model_11(self, t):
        on, g, path = self.ex(GREY_D, On(EX, (3.2, -.3), KX))
        self.show([FadeIn(g)], rt=.6)
        p = on.at(0)
        t.at("Where are you", FadeIn(arrow2(on.o, p, RC, 9, .28)), FadeIn(T("where", -4.1, 1.6, 42, RC)))
        t.at("how fast do you fly", FadeIn(arrow2(p, p + [0, 1.5, 0], VC, 9, .28)), FadeIn(T("how fast, which way", -4.1, .8, 36, VC)))
        t.at("Everything else follows", Create(on.path(VEC, 6)), FadeIn(T("the whole path is fixed", -4.0, -1.9, 34, VEC)), rt=2)

    def p_model_12(self, t):
        self.show([FadeIn(self.eom(72, (-2.4, 1.6)))], rt=.6)
        t.at("a little flat at the poles", FadeIn(T("the flat poles", -3.8, -.3, 36)))
        t.at("a bit of air", FadeIn(T("the thin air", -3.8, -1.1, 36)))
        t.at("The Sun and the Moon", FadeIn(T("Sun and Moon", -3.8, -1.9, 36)))
        t.at("we'll add these effects", FadeIn(self.num([r"+\ \mathbf a_{\text{other}}"], {0: VEC}, 72, (2.0, 1.6))), FadeIn(T("Module 4", 2.6, .6, 38, VEC)))
        t.at("this equation is the base", Create(SurroundingRectangle(Rectangle(width=5.4, height=1.6).move_to([-2.4, 1.6, 0]), color=GREY_B, buff=.05, stroke_width=4)))

    def p_model_13(self, t):
        m = self.eom(110, (0, .9))
        self.show([FadeIn(m)])
        t.at("points at the centre", FadeIn(T("towards the centre of the Earth", 0, -1.0, 40, TC)))
        t.at("gets weaker with the square", FadeIn(T("weaker with the square of the distance", 0, -1.8, 40)))

    # ============================================================ 3 angular momentum
    def p_plane_1(self, t):
        self.show([FadeIn(T("three things that never change", 0, 2.1, 42, GREY_B))], rt=.6)
        g, _ = self.flow([("?",), ("?",), ("?",)], y=-.2, colors=[HC, VEC, KIN], w=2.8, size=60)
        t.at("a turning body has quantities", FadeIn(T("as with a turning body", 0, -2.2, 38, GREY_B)))
        t.at("An orbit has three", LaggedStart(*[FadeIn(b) for b in g], lag_ratio=.3), rt=1.5)

    def view_plate(self, box_c=(-3.2, -.3), s=1.25, n=(.45, -.35, .82)):
        v = View(30, 22).at(box_c, s)
        return v, unit(np.array(n))

    def circ3(self, n, r, m=121):
        a = unit(np.cross(n, [0, 0, 1.]))
        b = np.cross(n, a)
        q = np.linspace(0, TAU, m)
        return np.stack([r * (np.cos(x) * a + np.sin(x) * b) for x in q])

    def p_plane_2(self, t):
        self.show([HD("angular momentum")], rt=.6)
        m = self.num([H_, "=", R_, r"\times", V_], {0: HC, 2: RC, 4: VC}, 110, (0, .7))
        t.at("we take the position r", FadeIn(m[2]))
        t.at("we cross it", FadeIn(m[3:]))
        t.at("The result is the vector h", FadeIn(m[:2]))
        t.at("for each kilogram", FadeIn(T("for each kilogram of the satellite", 0, -1.2, 38, GREY_B)))

    def p_plane_3(self, t):
        on, p, g = self.two()
        self.show([FadeIn(g), FadeIn(sat(p, 1.6, .4)), FadeIn(arrow2(on.o, p, RC, 8, .26))], rt=.6)
        t.at("Only a torque", FadeIn(T("only a torque can change h", 3.4, 1.8, 36)))
        t.at("exactly along the arrow r", FadeIn(arrow2(p, p + 1.0 * unit(on.o - p), TC, 14, .36)))
        t.at("doesn't have a lever arm", FadeIn(T("no lever arm: no torque", 3.4, .8, 36, TC)))
        t.at("h stays as it is", FadeIn(self.num([H_, r"= \text{constant}"], {0: HC, 1: HC}, 72, (3.4, -.8))))

    def space(self, r=2.0, plate=False, c=(-3.2, -.45), s=1.1, front=True):
        """The Earth, an orbit in space and its plane."""
        v, n = self.view_plate(c, s)
        g = VGroup()
        bk, fr = self.plate(v, n, 1.0, r * 1.18, HC, .22)
        if plate:
            g.add(bk)
        g.add(self.globe(v.o, s, v))
        if plate:
            g.add(fr)
        g.add(self.space_path(v, self.circ3(n, r), GREY_B))
        return v, n, g

    def p_plane_4(self, t):
        v, n, g = self.space()
        C = self.circ3(n, 2.0)
        self.show([FadeIn(g)], rt=.6)
        k = 78
        r, tv = C[k], unit(C[k + 1] - C[k - 1])
        if np.cross(r, tv) @ n < 0:
            tv = -tv
        a, b = arrow2(v.p(0 * r), v.p(r), RC, 8, .26), arrow2(v.p(r), v.p(r + .9 * tv), VC, 8, .26)
        self.play(FadeIn(a), FadeIn(b), run_time=.6)
        t.at("at a right angle on both", FadeIn(arrow2(v.p(0 * n), v.p(2.1 * n), HC, 10, .3)), FadeIn(tex(H_, size=60, color=HC).move_to(v.p(2.1 * n) + [-.35, .1, 0])))
        t.at("So r and v always lie", FadeIn(T("r and v: at 90° to h", 3.4, .9, 38)))
        bk, fr = self.plate(v, n, 1.0, 2.36, HC, .22)
        t.at("this plane never changes", FadeIn(bk), FadeIn(fr), FadeIn(T("one plane, forever", 3.4, -.1, 42, HC)))

    def p_plane_5(self, t):
        v, n = self.view_plate()
        v = View(30, 22).at((-3.2, -.45), 1.1)
        C = self.circ3(n, 2.0, 181)
        bk, fr = self.plate(v, n, 1.0, 2.36, HC, .22)
        f = ValueTracker(0)
        earth = always_redraw(lambda: self.globe(v.o, 1.1, v, .8 * f.get_value()))
        path = self.space_path(v, C, GREY_B)

        def dot():
            x = C[int(f.get_value() * 180) % 180]
            hid = x @ v.toward < 0 and np.linalg.norm(x - (x @ v.toward) * v.toward) < 1
            return Dot(v.p(x), radius=.14, color=VEC, fill_opacity=0 if hid else 1)
        s = always_redraw(dot)
        self.show([FadeIn(bk), FadeIn(earth), FadeIn(fr), FadeIn(path), FadeIn(s)], rt=.6)
        self.add(earth, fr, path, s)
        t.at("runs around on this plate", f.animate(rate_func=linear).set_value(1.0), FadeIn(T("like on a plate", 3.4, 1.2, 40)), rt=4)
        t.at("through the centre of the Earth", FadeIn(T("through the Earth's centre", 3.4, .3, 34)), rt=.6)
        t.at("while the Earth turns", f.animate(rate_func=linear).set_value(1.7), rt=2)
        t.at("the orbital plane", FadeIn(T("the orbital plane", 3.4, -1.0, 46, HC)))
        self.stop(earth, s)

    def p_plane_6(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path)], rt=.6)
        t.at("At the lowest and at", FadeIn(self.vecs(on, 0)), FadeIn(self.vecs(on, PI, L=.26)))
        t.at("are at a right angle", FadeIn(T("a right angle", 3.4, 1.4, 38)))
        t.at("simply the distance times", FadeIn(self.num(["h", "=", "r", r"\cdot", "v"], {0: HC, 2: RC, 4: VC}, 96, (3.4, 0))))

    def p_plane_7(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path), FadeIn(sat(on.at(0), 1.2, PI / 2)), FadeIn(sat(on.at(PI), 1.2, PI / 2)), FadeIn(txt("Where is it faster?", 46, VEC).move_to([3.4, .2, 0]))])

    def skater(self, x, wide):
        y = -.4
        c = GREY_A
        g = VGroup(Circle(.24, color=c, fill_color=c, fill_opacity=1).move_to([x, y + 1.5, 0]), Line([x, y + 1.2, 0], [x, y, 0], color=c, stroke_width=16), Line([x, y, 0], [x, y - 1.3, 0], color=c, stroke_width=11))
        w = 1.1 if wide else .28
        for s in (-1, 1):
            g.add(Line([x, y + .95, 0], [x + s * w, y + (1.0 if wide else .45), 0], color=c, stroke_width=10))
        return g

    def p_plane_8(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path), FadeIn(self.vecs(on, 0, False)), FadeIn(self.vecs(on, PI, False, L=.26))], rt=.5)
        t.at("If the distance is small", FadeIn(T("small distance: large speed", 3.4, 2.1, 36, VC)))
        t.at("Think of a figure skater", FadeIn(self.skater(2.1, True)))
        t.at("When they pull their arms in", FadeIn(self.skater(4.7, False)))
        t.at("they turn faster", FadeIn(CurvedArrow([4.2, -2.1, 0], [5.2, -2.1, 0], color=VEC, stroke_width=8)), FadeIn(CurvedArrow([1.85, -2.1, 0], [2.35, -2.1, 0], color=GREY_B, stroke_width=5, tip_length=.2)))

    def p_plane_9(self, t):
        on, g, path = self.ex(GREY_D)
        self.show([FadeIn(g)], rt=.5)
        p = on.at(0)
        t.at("seven thousand kilometres", FadeIn(arrow2(on.o, p, RC, 9, .26)), FadeIn(self.num([r"r = 7000\ \mathrm{km}"], {0: RC}, 64, (3.4, 1.6))))
        t.at("nine point four kilometres", FadeIn(arrow2(p, p + [0, 1.3, 0], VC, 9, .26)), FadeIn(self.num([r"v = 9.4\ \mathrm{km/s}"], {0: VC}, 64, (3.4, .7))))
        t.at("So h is seven thousand", FadeIn(self.num([r"h = 7000\cdot 9.4"], {0: HC}, 64, (3.4, -.5))))
        t.at("sixty five thousand eight hundred", FadeIn(self.num([r"= 65\,800\ \mathrm{km^2/s}"], {0: HC}, 64, (3.4, -1.4))))

    def p_plane_10(self, t):
        on, g, path = self.ex()
        p = on.at(PI)
        self.show([FadeIn(g)], rt=.5)
        t.at("this satellite climbs", Create(path), rt=1.5)
        t.at("twenty four thousand two hundred", FadeIn(arrow2(on.o, p, RC, 9, .26)), FadeIn(self.num([r"r = 24\,200\ \mathrm{km}"], {0: RC}, 60, (3.4, 1.7))))
        t.at("We divide h by this distance", FadeIn(self.num([r"v = \frac{65\,800}{24\,200}"], {0: VC}, 64, (3.4, .4))))
        t.at("only two point seven", FadeIn(self.num([r"= 2.7\ \mathrm{km/s}"], {0: VC}, 64, (3.4, -.8))), FadeIn(arrow2(p, p + [0, -.75, 0], VC, 9, .24)))
        t.at("three and a half times farther", FadeIn(T("3.5 × farther, 3.5 × slower", 3.4, -2.1, 36, VEC)))

    def p_plane_11(self, t):
        on, g, path = self.ex()
        d = 1 / 12
        a, b = on.wedge(-d / 2, d / 2, VEC, .55), on.wedge(.5 - d / 2, .5 + d / 2, C2, .5)
        A = [.5 * abs(np.sum(np.cross(np.array(m.get_vertices()), np.roll(np.array(m.get_vertices()), -1, 0))[:, 2])) for m in (a, b)]
        assert abs(A[0] / A[1] - 1) < .01
        f = ValueTracker(-d / 2)
        w = always_redraw(lambda: on.wedge(-d / 2, max(f.get_value(), -d / 2 + 1e-3), VEC, .55))
        self.show([FadeIn(path)], rt=.5)
        self.add(w)
        t.at("the area that this line sweeps", f.animate(rate_func=linear).set_value(d / 2), FadeIn(g), rt=1.6)
        self.stop(w)
        self.bring_to_front(w)
        t.at("the area is short and wide", FadeIn(T("near: short and wide", 3.4, 1.5, 36, VEC)))
        t.at("Far away, it's long", FadeIn(b), FadeIn(T("far: long and thin", 3.4, .7, 36, C2)))
        t.at("it's always the same area", FadeIn(T("same time, same area", 3.4, -.5, 42)))
        t.at("Kepler found this rule", FadeIn(T("Kepler's second law", 3.4, -1.7, 36, GREY_B)))

    def p_plane_12(self, t):
        self.show([FadeIn(self.num([H_, "=", R_, r"\times", V_, r"= \text{constant}"], {0: HC, 2: RC, 4: VC, 5: HC}, 96, (0, 1.2)))])
        t.at("Its direction gives", FadeIn(T("its direction: the plane of the orbit", 0, -.4, 40)))
        t.at("a satellite is fast", FadeIn(T("its length: near is fast, far is slow", 0, -1.4, 40)))

    # ============================================================ 4 the ellipse
    def p_ellipse_1(self, t):
        A, B_, c = 2.75, 2.05, np.sqrt(2.75 ** 2 - 2.05 ** 2)
        o = np.array([0, -.25, 0])
        F = [o + [-c, 0, 0], o + [c, 0, 0]]
        f = ValueTracker(.6)
        pt = lambda q: o + np.array([A * np.cos(q), B_ * np.sin(q), 0])
        string = always_redraw(lambda: VGroup(*[Line(x, pt(f.get_value()), color=GREY_A, stroke_width=5) for x in F]))
        pen = always_redraw(lambda: VGroup(Line(pt(f.get_value()), pt(f.get_value()) + [.35, .8, 0], color=GOLD_, stroke_width=14), Dot(pt(f.get_value()), radius=.07, color=WHITE)))
        curve = always_redraw(lambda: VMobject(color=VEC, stroke_width=7).set_points_as_corners([pt(q) for q in np.linspace(.6, max(f.get_value(), .62), 120)]))
        self.show([HD("how to draw an ellipse")], rt=.6)
        pins = VGroup(*[Dot(x, radius=.13, color=C1) for x in F])
        t.at("Put two pins", FadeIn(pins))
        t.at("Lay a loose piece of string", FadeIn(string))
        t.at("pull the string tight", FadeIn(pen))
        self.add(curve, string, pen, pins)
        t.at("move the pencil around", f.animate(rate_func=linear).set_value(.6 + TAU), rt=5)
        self.stop(string, pen, curve)

    def focus_marks(self, on):
        c = on.orb.a * on.orb.e
        return Dot(on.at(PI) + (on.orb.a - c) * on.k * RIGHT, radius=.12, color=C1)

    def p_ellipse_2(self, t):
        on, g, path = self.ex(VEC)
        f2 = self.focus_marks(on)
        self.show([FadeIn(path)], rt=.5)
        t.at("is called a focus", FadeIn(f2), FadeIn(Dot(on.o, radius=.12, color=C1)), FadeIn(T("a focus", 3.4, 1.8, 42, C1)))
        mid = on.at(PI) + on.orb.a * on.k * RIGHT
        t.at("not in the middle", FadeIn(Cross(scale_factor=.18, stroke_width=6).move_to(mid)), FadeIn(T("not in the middle", 3.4, .8, 38)))
        t.at("It sits in one of the two", FadeIn(g), FadeIn(T("the Earth: in a focus", 3.4, 0, 38, VEC)))
        t.at("there's nothing at all", FadeIn(T("nothing here", f2.get_x() + .5, f2.get_y() - .5, TS, GREY_B)))

    def p_ellipse_3(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path)], rt=.5)
        t.at("The closest point is called", FadeIn(Dot(on.at(0), radius=.14, color=VEC)), FadeIn(T("closest: periapsis", 3.4, 1.6, 38, VEC)))
        t.at("The farthest point is called", FadeIn(Dot(on.at(PI), radius=.14, color=C2)), FadeIn(T("farthest: apoapsis", 3.4, .8, 38, C2)))
        t.at("people also say", FadeIn(T("Earth: perigee, apogee", 3.5, -.7, 36, GREY_B)))

    def p_ellipse_4(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path)], rt=.5)
        A, B_ = on.at(PI), on.at(0)
        t.at("The first one is its size", FadeIn(T("size", 3.4, 1.6, 46)))
        ax = Line(A, B_, color=GREY_A, stroke_width=5)
        t.at("the longest line", Create(ax))
        t.at("we take half of it", FadeIn(self.span(A, (A + B_) / 2, VEC, "$a", 0, 48)))
        t.at("the semi major axis", FadeIn(T("a: semi-major axis", 3.4, .6, 40, VEC)))

    def p_ellipse_5(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path)], rt=.5)
        A, B_ = on.at(PI), on.at(0)
        t.at("the closest point is seven", FadeIn(Line(on.o, B_, color=VEC, stroke_width=8)), FadeIn(self.num([r"7000"], {0: VEC}, 60, (3.4, 1.7))))
        t.at("the farthest point is a little", FadeIn(Line(on.o, A, color=C2, stroke_width=8)), FadeIn(self.num([r"+\ 24\,200"], {0: C2}, 60, (3.2, .9))))
        t.at("that's the whole long axis", FadeIn(self.num([r"= 31\,200\ \mathrm{km}"], {}, 60, (3.5, .1))))
        t.at("Half of it is about", FadeIn(self.num([r"a = 15\,600\ \mathrm{km}"], {0: VEC}, 68, (3.4, -1.3))))

    def p_ellipse_6(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path)], rt=.3)
        t.at("is the shape", FadeIn(T("shape", 3.4, 1.8, 46)))
        mid = on.at(PI) + on.orb.a * on.k * RIGHT
        t.at("from the middle of the ellipse", FadeIn(Dot(mid, radius=.1, color=WHITE)), FadeIn(self.span(mid, on.o, C1, "$c", -1.45, 44, -1)))
        t.at("compared to the semi major axis", FadeIn(self.span(on.at(PI), mid, VEC, "$a", 0, 44)))
        t.at("is called the eccentricity", FadeIn(self.num(["e", "=", r"\frac{c}{a}"], {0: VEC}, 92, (3.4, .1))), FadeIn(T("eccentricity", 3.4, -1.4, 40, VEC)))

    def p_ellipse_7(self, t):
        self.show([HD("e: where the Earth sits")], rt=.6)
        k = 1.0 / 7000
        for x, e, cue, lab in ((-4.4, 0, "you have a circle", "e = 0"), (2.2, .9, "If it's close to one", "e = 0.9")):
            a = 11000 if e == 0 else 23000
            on = On(Conic(a * (1 - e * e), e), (x + (a * e * k * 1.0 if e else 0), -.4), k if e == 0 else k)
            sc = 1.55 / 11000 if e == 0 else 3.6 / 23000
            on = On(on.orb, (x + a * e * sc, -.4), sc)
            t.at(cue, Create(on.path(VEC, 6)), FadeIn(Dot(on.o, radius=.16, color=LAND)), FadeIn(T(lab, x, -2.6, 40)), rt=1.2)

    def p_ellipse_8(self, t):
        data = ((EX, -4.5, "0.55", "our example", "", 1.2e-4), (MOL, .2, "0.69", "Molniya", "The Molniya satellite", 8.2e-5), (Conic(6777 * (1 - 1.03e-3 ** 2), 1.03e-3), 5.0, "0.001", "Space Station", "for the Space Station", 1.55e-4))
        for orb, x, val, name, cue, k in data:
            on = On(orb, (x + orb.a * orb.e * k, .3), k)
            m = [FadeIn(self.globe(on.o, RE * k)), FadeIn(on.path(VEC, 5)), FadeIn(T(f"e = {val}", x, -1.75, 40)), FadeIn(T(name, x, -2.4, 32, GREY_B))]
            if cue:
                t.at(cue, *m)
            else:
                self.show([HD("three orbits"), *m], rt=.8)

    def p_ellipse_9(self, t):
        on, g, path = self.ex(VEC, On(EX, (-1.8, -.3), 1.8e-4))
        self.show([FadeIn(path)], rt=.5)
        mid = on.at(PI) + on.orb.a * on.k * RIGHT
        t.at("still quite round", FadeIn(DashedVMobject(Circle(on.orb.a * on.k, color=GREY_D, stroke_width=4).move_to(mid), num_dashes=60)))
        t.at("eighty three percent", FadeIn(Line(mid + [0, -on.orb.b * on.k, 0], mid + [0, on.orb.b * on.k, 0], color=GREY_A, stroke_width=5)), FadeIn(T("short side: 83 %", 3.4, 1.6, 38)))
        t.at("the Earth is far away", FadeIn(g), FadeIn(self.span(mid, on.o, C1, "55 %", -1.3, 34, -1)))
        t.at("more about where the Earth sits", FadeIn(T("e: where the Earth sits", 3.5, -.3, 36, VEC)))

    def p_ellipse_10(self, t):
        self.show([HD("two numbers")], rt=.5)
        t.at("The semi major axis is the size", FadeIn(self.num(["a"], {0: VEC}, 90, (-3.6, 1.5))), FadeIn(T("the size", 1.2, 1.5, 44)))
        t.at("The eccentricity is its shape", FadeIn(self.num(["e"], {0: VEC}, 90, (-3.6, .3))), FadeIn(T("the shape", 1.2, .3, 44)))
        t.at("the Earth always sits in a focus", FadeIn(T("The Earth sits in a focus.", 0, -1.4, 44, C1)))

    # ============================================================ 5 the eccentricity vector
    def p_evec_1(self, t):
        self.show([FadeIn(T("Does the equation really give an ellipse?", 0, 1.1, 42))], rt=.6)
        t.at("where the lowest point is", FadeIn(T("And where is its lowest point?", 0, -.3, 42, VEC)))

    def ev(self, size=92, at=(0, .8)):
        return self.num([E_, "=", r"\frac{\mathbf v\times\mathbf h}{\mu}", "-", r"\frac{\mathbf r}{r}"], {0: VEC, 4: RC}, size, at)

    def p_evec_2(self, t):
        m = self.ev(110)
        self.show([HD("the eccentricity vector")], rt=.6)
        t.at("Take v cross h", FadeIn(m[:3]))
        t.at("subtract the direction of r", FadeIn(m[3:]), FadeIn(T("direction of r, length 1", 3.0, -1.2, 36, RC)))

    def p_evec_3(self, t):
        self.show([FadeIn(self.ev(84, (0, 1.4)))], rt=.6)
        t.at("the changes cancel", FadeIn(T("the changes cancel", 0, -.4, 42, VEC)))
        t.at("show this yourself", FadeIn(T("on paper: your exercise", 0, -1.2, 36, GREY_B)))
        t.at("at two places", FadeIn(T("here: a test at two places", 0, -2.1, 38)))

    def place(self, far):
        on, g, path = self.ex()
        nu = PI if far else 0
        p = on.at(nu)
        ar = VGroup(arrow2(on.o, p, RC, 9, .26), arrow2(p, p + [0, -.75 if far else 1.3, 0], VC, 9, .26))
        return on, g, path, p, ar

    def p_evec_4(self, t):
        on, g, path, p, ar = self.place(False)
        self.show([FadeIn(g), FadeIn(path), FadeIn(T("at the lowest point", 3.4, 2.2, 38, GREY_B))], rt=.5)
        t.at("points to the right", FadeIn(ar[0]), rt=.5)
        t.at("the velocity points up", FadeIn(ar[1]), rt=.5)
        t.at("h comes out of the screen", FadeIn(towards(on.o + [0, 1.55, 0], HC, r=.24)), FadeIn(tex(H_, size=52, color=HC).move_to(on.o + [-.5, 1.55, 0])))
        t.at("the result points to the right", FadeIn(arrow2([1.4, 1.2, 0], [1.4 + 1.55 * 2, 1.2, 0], WHITE, 11, .3)))
        t.at("nine point four times", FadeIn(self.num([r"\frac{9.4\cdot 65\,800}{398\,600}"], {}, 64, (3.4, 0))))
        t.at("one point five five", FadeIn(self.num([r"= 1.55"], {}, 68, (3.4, -1.2))))

    def p_evec_5(self, t):
        on, g, path, p, ar = self.place(False)
        x0 = 1.4
        a = arrow2([x0, 1.2, 0], [x0 + 3.1, 1.2, 0], WHITE, 11, .3)
        self.show([FadeIn(g), FadeIn(path), FadeIn(ar), FadeIn(a), FadeIn(T("1.55", 5.3, 1.2, 40))], rt=.3)
        t.at("the direction of r", FadeIn(arrow2([x0 + 3.1, .4, 0], [x0 + 1.1, .4, 0], RC, 11, .3)), FadeIn(T("− 1", 5.3, .4, 40, RC)))
        t.at("So what's left", FadeIn(arrow2([x0, -.5, 0], [x0 + 1.1, -.5, 0], VEC, 11, .3)), FadeIn(T("= 0.55", 5.3, -.5, 40, VEC)))

    def p_evec_6(self, t):
        on, g, path, p, ar = self.place(True)
        self.show([FadeIn(g), FadeIn(path), FadeIn(T("at the highest point", 3.4, 2.2, 38, GREY_B))], rt=.5)
        t.at("the position points to the left", FadeIn(ar[0]), rt=.5)
        t.at("the velocity points down", FadeIn(ar[1]), rt=.5)
        t.at("V cross h points to the left", FadeIn(arrow2([3.85, 1.2, 0], [3.85 - .9, 1.2, 0], WHITE, 11, .3)))
        t.at("because the speed is so small", FadeIn(self.num([r"\frac{2.7\cdot 65\,800}{398\,600}"], {}, 64, (3.4, 0))))
        t.at("zero point four five", FadeIn(self.num([r"= 0.45"], {}, 68, (3.4, -1.2))))

    def p_evec_7(self, t):
        on, g, path, p, ar = self.place(True)
        x0 = 3.0
        self.show([FadeIn(g), FadeIn(path), FadeIn(ar), FadeIn(arrow2([x0, 1.2, 0], [x0 - .9, 1.2, 0], WHITE, 11, .3)), FadeIn(T("− 0.45", 5.3, 1.2, 40))], rt=.5)
        t.at("Minus zero point four five, plus one", FadeIn(arrow2([x0 - .9, .4, 0], [x0 + 1.1, .4, 0], RC, 11, .3)), FadeIn(T("+ 1", 5.3, .4, 40, RC)))
        t.at("That's zero point five five", FadeIn(arrow2([x0, -.5, 0], [x0 + 1.1, -.5, 0], VEC, 11, .3)), FadeIn(T("= 0.55", 5.3, -.5, 40, VEC)))
        t.at("It's the same arrow", FadeIn(T("the same arrow", 3.4, -1.8, 44, VEC)))

    def earrow(self, on, k=1.0):
        return arrow2(on.o, on.o + [k * 1.15, 0, 0], VEC, 13, .34)

    def p_evec_8(self, t):
        on, g, path = self.ex()
        f = ValueTracker(.02)
        s = self.fly(on, f, 1.3, lambda q: [Line(on.o, on.at(q), color=RC, stroke_width=5)])
        self.show([FadeIn(g), FadeIn(path), FadeIn(self.earrow(on))], rt=.5)
        self.add(s)
        t.at("It always points from the Earth", f.animate(rate_func=linear).set_value(.98), FadeIn(T("points to periapsis", 3.4, 1.3, 40, VEC)), rt=5.5)
        t.at("Zero point five five is the eccentricity", FadeIn(self.num([r"|\mathbf e| = 0.55 = e"], {0: VEC}, 72, (3.4, 0))), rt=.7)
        t.at("the direction of the orbit", FadeIn(T("direction and shape", 3.4, -1.3, 38)))
        self.stop(s)

    def nu_pic(self, on, a, size=60):
        def make():
            q = a.get_value()
            R = .62
            g = VGroup(Line(on.o, on.at(q), color=RC, stroke_width=6), sat(on.at(q), 1.3, np.arctan2(*on.dir(q)[1::-1])))
            g.add(VMobject(color=WHITE, stroke_width=7).set_points_as_corners([on.o + R * np.array([np.cos(x), np.sin(x), 0]) for x in np.linspace(0, max(q, .02), 50)]))
            if q > .9:
                g.add(tex(r"\nu", size=size).move_to(on.o + (R + .3) * np.array([np.cos(q / 2), np.sin(q / 2), 0])))
            return g
        return always_redraw(make)

    def p_evec_9(self, t):
        on, g, path = self.ex()
        a = ValueTracker(.05)
        m = self.nu_pic(on, a)
        self.show([FadeIn(g), FadeIn(path), FadeIn(self.earrow(on))], rt=.5)
        t.go("We measure the angle")
        self.add(m)
        self.play(a.animate.set_value(110 * D), run_time=2.5)
        t.at("is called the true anomaly", FadeIn(T("true anomaly", 3.4, 1.4, 42)), rt=.6)
        t.at("It's zero at the lowest point", FadeIn(self.num([r"\nu = 0^\circ:\ \text{lowest}"], {}, 58, (3.4, .1))), a.animate.set_value(.05), rt=1.2)
        t.at("one hundred eighty degrees", FadeIn(self.num([r"\nu = 180^\circ:\ \text{highest}"], {}, 58, (3.4, -.9))), a.animate.set_value(PI), rt=1.5)
        self.stop(m)

    def conic_eq(self, size=96, at=(0, .9)):
        return self.num(["r", "=", r"\frac{p}{1 + e\cos\nu}"], {0: RC}, size, at)

    def p_evec_10(self, t):
        self.show([FadeIn(self.num([r"\mathbf e\cdot\mathbf r"], {0: VEC}, 80, (0, 1.9)))], rt=.6)
        t.at("The distance r is p", FadeIn(self.conic_eq(110, (0, .2))))
        t.at("p is h squared", FadeIn(self.num([r"p = \frac{h^2}{\mu}"], {0: HC}, 80, (0, -1.9))))

    def p_evec_11(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path), FadeIn(self.conic_eq(68, (3.4, 1.8)))], rt=.5)
        t.at("p is about ten thousand", FadeIn(self.num([r"p = 10\,860\ \mathrm{km}"], {0: HC}, 64, (3.4, .3))))
        t.at("At ninety degrees", FadeIn(arrow2(on.o, on.at(PI / 2), HC, 10, .28)))
        t.at("the distance is simply p", FadeIn(self.num([r"\nu = 90^\circ:\ r = p"], {}, 60, (3.4, -.8))))

    def p_evec_12(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path)], rt=.5)
        t.at("We divide p by one point", FadeIn(self.num([r"\nu = 0^\circ:\ \frac{10\,860}{1.55}"], {}, 60, (3.4, 1.7))), FadeIn(arrow2(on.o, on.at(0), VEC, 10, .28)))
        t.at("we get seven thousand", FadeIn(self.num([r"= 7000\ \mathrm{km}"], {0: VEC}, 60, (3.4, .6))))
        t.at("We divide by zero point four five", FadeIn(self.num([r"\nu = 180^\circ:\ \frac{10\,860}{0.45}"], {}, 60, (3.4, -.7))), FadeIn(arrow2(on.o, on.at(PI), C2, 10, .28)))
        t.at("about twenty four thousand", FadeIn(self.num([r"\approx 24\,000\ \mathrm{km}"], {0: C2}, 60, (3.4, -1.8))))

    def p_evec_13(self, t):
        k, o = 1.05e-4, np.array([-1.4, -.1, 0])
        self.show([FadeIn(self.conic_eq(60, (4.4, 2.0))), FadeIn(self.globe(o, RE * k))], rt=.6)
        rp = 9000
        rows = ((0, "you have a circle", "e = 0: circle", C2, PI), (1.0, "That's a parabola", "e = 1: parabola", KIN, 1.86), (1.7, "you have a hyperbola", "e > 1: hyperbola", C1, 1.55))
        self.play(Create(On(Conic(rp * 1.6, .6), o, k).path(VEC, 5)), FadeIn(T("e < 1: ellipse", 4.4, .8, 36, VEC)), run_time=.8)
        for (e, cue, s, c, q), y in zip(rows, (.1, -.6, -1.3)):
            t.at(cue, Create(On(Conic(rp * (1 + e), e), o, k).path(c, 6, -q, q)), FadeIn(T(s, 4.4, y, 36, c)), rt=1)
        t.at("are called conic sections", FadeIn(T("conic sections", 4.4, -2.4, 42)))

    def p_evec_14(self, t):
        on, g, path = self.ex()
        self.show([FadeIn(g), FadeIn(path), FadeIn(self.earrow(on))])
        t.at("It points to the lowest point", FadeIn(T("e points to periapsis", 3.4, 1.8, 38, VEC)))
        t.at("its length is the eccentricity", FadeIn(T("its length is the shape", 3.4, 1.0, 38, VEC)))
        t.at("the equation for the distance", FadeIn(self.conic_eq(72, (3.4, -.7))))

    # ============================================================ 6 energy
    def p_energy_1(self, t):
        o = np.array([0, -2.2, 0])
        P = lambda u: o + np.array([3.6 * u, 3.6 * u * u, 0])
        f = ValueTracker(0)
        ball = always_redraw(lambda: Circle(.24, color=VEC, fill_color=VEC, fill_opacity=1).move_to(P(np.cos(f.get_value())) + .3 * unit([-2 * np.cos(f.get_value()), 1, 0])))
        self.show([FadeIn(VMobject(color=GREY_B, stroke_width=8).set_points_smoothly([P(u) for u in np.linspace(-1.12, 1.12, 40)])), FadeIn(ball)], rt=.6)
        self.add(ball)
        t.at("it rolls up the wall", f.animate(rate_func=linear).set_value(TAU), rt=5)
        t.at("High means slow", FadeIn(T("high: slow", -5.2, 1.2, 40)), FadeIn(T("low: fast", 0, -.9, 40)), f.animate(rate_func=linear).set_value(TAU + PI), rt=2)
        self.stop(ball)

    def en(self, size=100, at=(0, .6)):
        return self.num([EPS, "=", r"\frac{v^2}{2}", "-", r"\frac{\mu}{r}"], {0: VEC, 2: KIN, 3: POT, 4: POT}, size, at)

    def p_energy_2(self, t):
        m = self.en(120)
        self.show([HD("the energy of an orbit")], rt=.6)
        t.at("the energy of motion is half", FadeIn(m[2]), FadeIn(T("motion", m[2].get_x(), -1.2, 36, KIN)))
        t.at("the energy of height is minus", FadeIn(m[3:]), FadeIn(T("height", m[4].get_x(), -1.2, 36, POT)))
        t.at("The sum of both", FadeIn(m[:2]))
        t.at("for each kilogram", FadeIn(T("for each kilogram", 0, -2.2, 36, GREY_B)))

    def p_energy_3(self, t):
        self.show([FadeIn(self.num([r"-\frac{\mu}{r}"], {0: POT}, 110, (0, .9))), FadeIn(txt("Less than no energy?", 46, VEC).move_to([0, -1.0, 0]))])

    def well(self):
        g, P = self.chart((-5.9, -2.9), 6.6, 4.9, (0, 8), (-1.05, .25))
        g[0].set_opacity(0)
        x = np.linspace(.98, 8, 120)
        c = self.curve(P, x, -1 / x, POT, 7)
        e = VGroup(Rectangle(width=P(.98, 0)[0] - P(0, 0)[0], height=P(0, 0)[1] - P(0, -1.05)[1], color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(P(0, 0), aligned_edge=UL))
        return g, P, c, e

    def p_energy_4(self, t):
        g, P, c, e = self.well()
        self.show([FadeIn(g), FadeIn(e)], rt=.6)
        t.at("very, very far away", FadeIn(T("far away: 0", -1.0, 2.1, 36)))
        d = Dot(P(7.8, -1 / 7.8), radius=.16, color=VEC)
        t.at("when it comes closer", FadeIn(c), FadeIn(d))
        self.play(MoveAlongPath(d, self.curve(P, np.linspace(7.8, 1.15, 60), -1 / np.linspace(7.8, 1.15, 60), POT)), run_time=min(2.5, max(.5, t.remaining - 4)))
        t.at("a bit like a debt", FadeIn(T("like a debt", 4.2, 1.2, 42, VEC)))
        t.at("a deep hole", FadeIn(T("a hole around the Earth", 3.95, .2, 34, POT)))
        t.at("how deep", FadeIn(T("the number: how deep", 3.95, -.6, 34)))

    def ebars(self, vals, x0=-3.4, s=.042):
        """Energy of motion upwards, energy of height downwards, the sum."""
        k, u = vals
        y = .2
        g = VGroup(Line([x0 - 2.7, y, 0], [x0 + 2.7, y, 0], color=GREY_B, stroke_width=4))
        up = Rectangle(width=1.1, height=k * s, color=KIN, fill_color=KIN, fill_opacity=.85, stroke_width=2).move_to([x0 - 1.8, y, 0], aligned_edge=DOWN)
        dn = Rectangle(width=1.1, height=u * s, color=POT, fill_color=POT, fill_opacity=.85, stroke_width=2).move_to([x0, y, 0], aligned_edge=UP)
        su = Rectangle(width=1.1, height=(u - k) * s, color=VEC, fill_color=VEC, fill_opacity=.85, stroke_width=2).move_to([x0 + 1.8, y, 0], aligned_edge=UP)
        return g, up, dn, su

    def p_energy_5(self, t):
        g, a, b, c = self.ebars(E_NEAR)
        self.show([FadeIn(T("at the lowest point", 3.4, 2.2, 38, GREY_B)), FadeIn(g)], rt=.6)
        t.at("Half of nine point four squared", FadeIn(a), FadeIn(self.num([r"\frac{9.4^2}{2} = 44.18"], {0: KIN}, 56, (3.4, 1.2))))
        t.at("Mu divided by seven thousand", FadeIn(b), FadeIn(self.num([r"\frac{398\,600}{7000} = 56.94"], {0: POT}, 56, (3.4, -.35))))
        t.at("That's minus twelve point", FadeIn(c), FadeIn(self.num([EPS + r" = -12.76\ \mathrm{km^2/s^2}"], {0: VEC}, 60, (3.4, -1.8))))

    def p_energy_6(self, t):
        g, a, b, c = self.ebars(E_FAR)
        self.show([FadeIn(T("at the highest point", 3.4, 2.2, 38, GREY_B)), FadeIn(g)], rt=.6)
        t.at("only three point six nine", FadeIn(a), FadeIn(self.num([r"3.69"], {0: KIN}, 68, (3.4, 1.0))))
        t.at("minus sixteen point four five", FadeIn(b), FadeIn(self.num([r"-\ 16.45"], {0: POT}, 68, (3.2, .1))))
        t.at("minus twelve point seven six again", FadeIn(c), FadeIn(self.num([r"= -12.76"], {0: VEC}, 68, (3.1, -.9))))
        t.at("the sum is the same", FadeIn(T("the same sum", 3.4, -2.1, 40, VEC)))

    def p_energy_7(self, t):
        self.show([FadeIn(T("the energy belongs to the size", 0, 2.45, 38))], rt=.6)
        t.at("It's minus mu", FadeIn(self.num([EPS, "=", r"-\frac{\mu}{2a}"], {0: VEC, 2: VEC}, 110, (-3.6, -.3))))
        o = np.array([3.2, -.8, 0])
        self.play(FadeIn(self.globe(o, .5)), run_time=.4)
        t.at("A small orbit has", FadeIn(Circle(.85, color=C1, stroke_width=6).move_to(o)), FadeIn(T("very negative", 3.2, -2.0, 32, C1)))
        t.at("A large orbit has", FadeIn(Circle(2.15, color=C2, stroke_width=6).move_to(o)), FadeIn(T("close to zero", 3.2, 1.75, 34, C2)))

    def p_energy_8(self, t):
        self.show([HD("the check")], rt=.6)
        t.at("The semi major axis is minus mu", FadeIn(self.num([r"a = -\frac{\mu}{2\varepsilon}"], {}, 84, (-4.2, .6))), FadeIn(self.num([r"= \frac{398\,600}{2\cdot 12.76}"], {}, 84, (.2, .6))))
        t.at("fifteen thousand six hundred", FadeIn(self.num([r"= 15\,600"], {0: VEC}, 84, (4.8, .6))))
        t.at("We had the same number", FadeIn(T("as in the picture of the ellipse", 0, -1.4, 40, C2)))

    def p_energy_9(self, t):
        a = self.num([r"\frac{v^2}{2} - \frac{\mu}{r}"], {}, 90, (-3.4, 1.0))
        b = self.num([r"-\frac{\mu}{2a}"], {}, 90, (3.4, 1.0))
        self.show([HD("two formulas for one energy")], rt=.6)
        t.at("One has the speed in it", FadeIn(a), FadeIn(T("speed and distance", -3.4, -.45, 36, KIN)))
        t.at("the other one has the size", FadeIn(b), FadeIn(T("size", 3.4, -.45, 36, VEC)))
        t.at("If you set them equal", FadeIn(self.num(["="], {}, 100, (0, 1.0))))
        t.at("the vis viva equation", FadeIn(T("the vis-viva equation", 0, -1.4, 46, VEC)))
        t.at("You'll derive it", FadeIn(T("your derivation D1", 0, -2.3, 36, GREY_B)))

    def p_energy_10(self, t):
        self.show([HD("two special speeds")], rt=.6)
        t.at("The first one gives a circle", FadeIn(T("circle", -4.6, .9, 44, C2)))
        t.at("the square root of mu over r", FadeIn(self.num([r"v_c = \sqrt{\frac{\mu}{r}}"], {0: C2}, 68, (.4, 1.0))))
        t.at("the escape speed", FadeIn(T("escape", -4.6, -1.2, 44, C1)))
        t.at("the square root of two mu", FadeIn(self.num([r"v_{\text{esc}} = \sqrt{\frac{2\mu}{r}}"], {0: C1}, 68, (.4, -1.2))))
        t.at("forty one percent", FadeIn(T("41 % faster", 4.9, -1.2, 40)))

    def p_energy_11(self, t):
        k, o = 1.7e-4, np.array([-1.9, .1, 0])
        g = self.globe(o, RE * k)
        self.show([FadeIn(g), FadeIn(T("7000 km from the centre", 3.4, 2.1, 34, GREY_B))], rt=.6)
        F = lambda v, c, q=PI: On(Conic.apsis(7000, v), o, k).path(c, 6, -q, q)
        t.at("With seven point five", Create(F(np.sqrt(MU / 7000), C2)), FadeIn(T("7.5 km/s: circle", 3.4, 1.1, 38, C2)))
        t.at("With ten point seven", Create(F(np.sqrt(2 * MU / 7000), C1, 1.58)), FadeIn(T("10.7 km/s: gone", 3.4, -.7, 38, C1)))
        t.at("Our nine point four", Create(F(9.4, VEC)), FadeIn(T("9.4 km/s: ellipse", 3.4, .2, 38, VEC)))

    def p_energy_12(self, t):
        self.show([FadeIn(T("the sign of the energy", 0, 2.4, 40, GREY_B))], rt=.6)
        L = Line([-6, .6, 0], [6, .6, 0], color=GREY_B, stroke_width=6)
        self.play(FadeIn(L), run_time=.4)
        t.at("Negative means that", FadeIn(Line([-6, .6, 0], [-.15, .6, 0], color=C2, stroke_width=14)), FadeIn(T("negative: caught", -3.2, 1.3, 38, C2)), FadeIn(T("circle, ellipse", -3.2, -.1, 36)))
        t.at("Zero is the border", FadeIn(Dot([0, .6, 0], radius=.18, color=KIN)), FadeIn(T("0: parabola", 0, -.9, 36, KIN)))
        t.at("positive means that it leaves", FadeIn(Line([.15, .6, 0], [6, .6, 0], color=C1, stroke_width=14)), FadeIn(T("positive: gone", 3.2, 1.3, 38, C1)), FadeIn(T("hyperbola", 3.2, -.1, 36)))
        t.at("a negative semi major axis", FadeIn(self.num([r"\varepsilon > 0\ \Rightarrow\ a < 0"], {0: C1}, 68, (0, -2.1))))

    def p_energy_13(self, t):
        self.show([FadeIn(self.en(100, (0, 1.3)))])
        t.at("It decides if", FadeIn(T("its sign: stay or leave", 0, -.4, 40)))
        t.at("it alone gives you", FadeIn(T("its value: the size of the orbit", 0, -1.3, 40)))

    # ============================================================ 7 the period
    def per(self, size=84, at=(0, .6)):
        return self.num(["T", "=", r"2\pi\sqrt{\frac{a^3}{\mu}}"], {0: VEC}, size, at)

    def p_period_1(self, t):
        self.show([HD("the time for one round")], rt=.6)
        t.at("This time is called the period", FadeIn(T("the period T", 0, 1.7, 44, VEC)))
        t.at("It's two pi", FadeIn(self.per(at=(0, -.2))))
        t.at("Kepler's third law", FadeIn(T("Kepler's third law", 0, -2.2, 38, GREY_B)))

    def p_period_2(self, t):
        on, g, path = self.ex()
        N = 12
        W = VGroup(*[on.wedge(k / N, (k + 1) / N, [VEC, C2][k % 2], .4) for k in range(N)])
        self.show([FadeIn(path), FadeIn(g)], rt=.5)
        t.at("sweeps over the same area", LaggedStart(*[FadeIn(w) for w in W], lag_ratio=.3), rt=2.5)
        t.at("the area of the whole ellipse", FadeIn(T("the whole area", 3.4, .9, 40)))
        t.at("the area for one second", FadeIn(Line([1.4, .3, 0], [5.4, .3, 0], color=WHITE, stroke_width=5)), FadeIn(T("area for one second", 3.4, -.3, 40)))
        t.at("the time for one round", FadeIn(T("= time for one round", 3.4, -1.5, 40, VEC)))

    def p_period_3(self, t):
        self.show([FadeIn(self.per(at=(0, 1.1)))], rt=.6)
        e = T("no eccentricity", 0, -1.0, 42, GREY_B)
        t.at("There's no eccentricity", FadeIn(e))
        t.at("Only the semi major axis", FadeIn(T("only the semi-major axis", 0, -1.9, 44, VEC)))

    def p_period_4(self, t):
        o, q = np.array([-3.4, -.2, 0]), np.array([2.6, -.2, 0])
        self.show([FadeIn(self.globe(o, .5)), FadeIn(Circle(1.05, color=GREY_B, stroke_width=6).move_to(o)), FadeIn(T("a", -3.4, -1.7, 44))], rt=.6)
        t.at("twice as large", FadeIn(self.globe(q, .5)), FadeIn(Circle(2.1, color=VEC, stroke_width=6).move_to(q)), FadeIn(T("2a", 2.6, -2.75, 44, VEC)))
        t.at("twice as long", FadeIn(T("2 T ?", 5.6, 1.6, 50, VEC)))

    def p_period_5(self, t):
        self.show([HD("twice as large")], rt=.6)
        t.at("Two cubed is eight", FadeIn(self.num([r"2^3 = 8"], {}, 88, (-3.6, .8))))
        t.at("the square root of eight", FadeIn(self.num([r"\sqrt 8 = 2.8"], {0: VEC}, 88, (3.0, .8))))
        t.at("The path is longer", FadeIn(T("a longer path", -3.4, -1.0, 40)))
        t.at("also slower out there", FadeIn(T("and a slower satellite", 3.0, -1.0, 40)))

    def p_period_6(self, t):
        self.show([FadeIn(T("the Space Station", 0, 2.4, 40, GREY_B))], rt=.6)
        t.at("the radius of the Earth", FadeIn(self.num([r"a = 6378 + 399 = 6777\ \mathrm{km}"], {}, 64, (0, 1.3))))
        t.at("ninety two and a half minutes", FadeIn(self.num([r"T = 92.5\ \mathrm{min}"], {0: VEC}, 76, (0, .1))))
        t.at("In the table of real satellites", FadeIn(T("table: 15.56 rounds per day", 0, -1.2, 38)))
        t.at("That's also ninety two", FadeIn(T("= 92.5 min", 0, -2.0, 44, C2)))

    def p_period_7(self, t):
        k = 2.05 / 42164
        on = On(Conic(42164, 0), (-3.4, -.3), k)
        f = ValueTracker(.06)
        g = always_redraw(lambda: self.globe(on.o, .42, View(0, 89.9), TAU * f.get_value(), 45))
        s = self.fly(on, f, 1.2, lambda q: [DashedLine(on.o + .42 * unit(on.at(q) - on.o), on.at(q), color=VEC, stroke_width=4)])
        self.show([FadeIn(g), FadeIn(on.path(GREY_D, 5)), FadeIn(T("the other way around", 3.4, 2.1, 36, GREY_B))], rt=.6)
        self.add(g)
        t.at("One turn of the Earth", FadeIn(self.num([r"T = 23.93\ \mathrm{h}"], {}, 66, (3.4, 1.1))))
        t.at("about forty two thousand", FadeIn(self.num([r"a = 42\,164\ \mathrm{km}"], {0: VEC}, 66, (3.4, .1))))
        self.add(s)
        t.at("above the equator", f.animate(rate_func=linear).set_value(.7), rt=4)
        t.at("a geostationary orbit", FadeIn(T("geostationary orbit", 3.4, -1.3, 40)))
        self.stop(g, s)

    def p_period_8(self, t):
        on = self.mol()
        f = ValueTracker(0)
        s = self.fly(on, f, 1.2)
        q = np.arccos(-MOL.e)
        self.show([FadeIn(self.globe(on.o, RE * on.k)), FadeIn(on.path(GREY_D, 5)), FadeIn(s), FadeIn(T("just under 12 hours", 4.4, 2.1, 34, GREY_B))], rt=.6)
        self.add(s)
        t.at("near the highest point it's slow", f.animate(rate_func=linear).set_value((1 - UPPER) / 2 + .02), rt=1.0)
        t.at("the upper half of its ellipse", FadeIn(on.path(VEC, 9, q, TAU - q)), rt=.6)
        t.at("almost three quarters", FadeIn(T("72 % of the time", -3.9, -.2, 38, VEC)), f.animate(rate_func=linear).set_value(1 - (1 - UPPER) / 2), rt=5)
        t.at("rushes around the Earth", f.animate(rate_func=linear).set_value(1.0), rt=1.4)
        self.stop(s)

    def p_period_9(self, t):
        self.show([FadeIn(self.per(at=(0, .9)))])
        t.at("depends on the size", FadeIn(T("the size alone gives the period", 0, -1.4, 44, VEC)))

    # ============================================================ 8 traps and checks
    def p_trust_1(self, t):
        self.show([HD("three mistakes")], rt=.6)
        t.at("if you stop for a moment", FadeIn(txt("Stop, and look at the result.", 48, VEC).move_to([0, .2, 0])))

    def p_trust_2(self, t):
        self.show([FadeIn(T("1", -5.9, 2.2, 50, C1)), FadeIn(T("the altitude is not the distance", -1.6, 2.2, 38))], rt=.6)
        t.at("You put four hundred", FadeIn(self.num([r"2\pi\sqrt{\frac{400^3}{\mu}}"], {}, 72, (-4.0, .4))))
        t.at("eighty seconds for one round", FadeIn(self.num([r"= 80\ \mathrm{s}\,?"], {0: C1}, 72, (-1.0, .4))))
        o = np.array([4.3, -.6, 0])
        t.at("the distance from the centre", FadeIn(self.globe(o, 1.4)), FadeIn(arrow2(o, o + [0, 1.75, 0], RC, 9, .26)), FadeIn(T("r", 4.05, .35, 38, RC)))
        t.at("you gave it the altitude", FadeIn(self.span(o + [.35, 1.38, 0], o + [.35, 1.78, 0], C1)), FadeIn(T("400 km", 5.55, .98, 34, C1)))
        t.at("add the radius of the Earth", FadeIn(self.num([r"r = 6378 + 400"], {0: VEC}, 68, (-3.0, -1.6))))

    def p_trust_3(self, t):
        self.show([FadeIn(T("2", -5.9, 2.2, 50, C1)), FadeIn(T("the units of μ", -3.2, 2.2, 38))], rt=.6)
        t.at("belongs to kilometres", FadeIn(self.num([r"398\,600\ \mathrm{km^3/s^2}"], {}, 68, (0, 1.1))))
        t.at("In metres, it has nine", FadeIn(self.num([r"398\,600\,000\,000\,000\ \mathrm{m^3/s^2}"], {0: VEC}, 68, (0, .1))))
        t.at("comes out as eight million", FadeIn(self.num([r"8\,000\,000\ \text{instead of}\ 8"], {0: C1}, 64, (0, -1.1))))
        t.at("In the drills", FadeIn(T("drills: km          your code: m", 0, -2.2, 38)))

    def p_trust_4(self, t):
        # the wrong pull -(mu/r^2) r_vec, in units of 7000 km and of the circular speed: r'' = -r_vec / r^2
        def run(p, v0, T_, h=.01):
            x, P = np.array([1., 0, 0, v0]), []
            f = lambda y: np.array([y[2], y[3], *(-y[:2] / np.hypot(*y[:2]) ** p)])
            for _ in range(int(T_ / h)):
                a = f(x)
                b = f(x + h / 2 * a)
                c = f(x + h / 2 * b)
                x = x + h / 6 * (a + 2 * b + 2 * c + f(x + h * c))
                P.append(x[:2])
            return np.array(P)
        v0 = 9.4 / np.sqrt(MU / 7000)
        good, bad = run(3, v0, EX.T / np.sqrt(7000 ** 3 / MU)), run(2, v0, 26)
        assert abs(np.max(np.hypot(*good.T)) - EX.ra / 7000) < .01 and np.max(np.hypot(*bad.T)) < 2
        o, k = np.array([-1.68, -.3, 0]), 7000 * KX
        C = lambda P, c, sw: VMobject(color=c, stroke_width=sw).set_points_as_corners([o + k * np.array([x, y, 0]) for x, y in P[::4]])
        self.show([FadeIn(T("3", 1.0, 2.2, 50, C1)), FadeIn(T("the missing length", 3.9, 2.2, 38)), FadeIn(self.globe(o, RE * KX))], rt=.6)
        t.at("they multiply that by the vector", FadeIn(self.num([r"-\frac{\mu}{r^2}\,\mathbf r"], {0: C1}, 76, (3.6, .7))))
        t.at("still looks round and nice", Create(C(bad, C1, 5)), rt=2.5)
        t.at("But it isn't an orbit", Create(C(good, C2, 5)), FadeIn(self.num([r"-\frac{\mu}{r^3}\,\mathbf r"], {0: C2}, 76, (3.6, -1.3))), rt=1.5)

    def p_trust_5(self, t):
        self.show([FadeIn(txt("And the small errors?", 52, VEC).move_to([0, .3, 0]))])

    def p_trust_6(self, t):
        self.show([HD("the free health check")], rt=.6)
        g, _ = self.flow([("$" + H_, "plane"), ("$" + E_, "direction, shape"), ("$" + EPS, "size")], y=.6, colors=[HC, VEC, KIN], w=3.55, size=32)
        t.at("The vector h", FadeIn(g[0]), rt=.6)
        t.at("the eccentricity vector", FadeIn(g[1]), rt=.6)
        t.at("and the energy", FadeIn(g[2]), rt=.6)
        t.at("If they move", FadeIn(T("if they move: that's your error", 0, -1.4, 42, C1)))

    def p_trust_7(self, t):
        self.show([FadeIn(self.num([r"\frac{1}{1\,000\,000}"], {0: VEC}, 100, (0, 1.0))), FadeIn(txt("Is that good?", 46).move_to([0, -.9, 0]))])

    def p_trust_8(self, t):
        self.show([FadeIn(T("energy wrong by one part in a million", 0, 2.4, 38, GREY_B))], rt=.6)
        t.at("by only seven metres", FadeIn(T("size", -4.6, 1.2, 40)), FadeIn(T("7 metres", 1.6, 1.2, 46)))
        t.at("eight thousandths of a second", FadeIn(T("period", -4.6, .2, 40)), FadeIn(T("0.008 seconds", 1.6, .2, 46)))
        t.at("with each round", FadeIn(T("× 15.56 rounds, and it adds up", 0, -.9, 36, GREY_B)))
        t.at("by one kilometre", FadeIn(T("place", -4.6, -2.1, 40)), FadeIn(T("1 kilometre", 1.6, -2.1, 50, C1)))

    def p_trust_9(self, t):
        self.show([FadeIn(T("7 metres in size", -3.6, 1.9, 40))], rt=.6)
        t.at("one kilometre along the path", FadeIn(arrow2([-1.3, 1.9, 0], [.5, 1.9, 0], WHITE)), FadeIn(T("1 km per day", 3.0, 1.9, 40, C1)))
        t.at("always tell you three things", FadeIn(T("always report", 0, .6, 38, GREY_B)))
        self.lines(t, (("The method", T("the method", 0, -.3, 40)), ("the tolerance", T("the tolerance", 0, -1.1, 40)), ("how much the constants moved", T("how much the constants moved", 0, -1.9, 40, VEC))))

    def p_trust_10(self, t):
        self.show([FadeIn(self.globe((-2.8, -.8), RE * 1.55e-4))], rt=.6)
        t.at("there are more forces", FadeIn(T("more forces", 3.6, 1.6, 40)))
        t.at("begin to change, slowly", FadeIn(T("the constants change slowly", 3.55, .8, 32)))
        a = ValueTracker(0)

        def make():
            on = On(EX, (-2.8, -.8), 1.55e-4, a.get_value())
            u = np.array([np.cos(on.rot), np.sin(on.rot), 0])
            return VGroup(on.path(GREY_B, 5), arrow2(on.o, on.o + .95 * u, VEC, 11, .3))
        m = always_redraw(make)
        t.go("The arrow to the lowest point")
        self.add(m)
        self.play(a.animate(rate_func=linear).set_value(-50 * D), run_time=3.5)
        self.stop(m)
        t.at("In Module four", FadeIn(T("Module 4", 3.6, -.6, 40, VEC)))

    def p_trust_11(self, t):
        self.show([FadeIn(T("the three constants", 0, 1.7, 48, VEC))])
        t.at("They describe the orbit", FadeIn(T("describe the orbit", 0, .3, 42)))
        t.at("they watch over", FadeIn(T("and watch over your simulation", 0, -.7, 42)))

    # ============================================================ recap
    def p_recap_1(self, t):
        o = np.array([0, -.2, 0])
        on = On(Conic(R4, 0), o, 1.75 / RE)
        f = ValueTracker(0)
        s = self.fly(on, f, 1.1)
        self.show([FadeIn(self.globe(o, 1.75)), FadeIn(on.path(GREY_D, 4)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("It falls all the time", FadeIn(T("it falls,", -4.6, .3, 42, VEC)), f.animate(rate_func=linear).set_value(.4), rt=2.4)
        t.at("it always misses the Earth", FadeIn(T("and misses", 4.6, .3, 42, VEC)), f.animate(rate_func=linear).set_value(.65), rt=1.5)
        self.stop(s)

    def p_recap_2(self, t):
        self.show([FadeIn(self.eom(110, (0, .5)))])
        t.at("It points to the centre", FadeIn(T("towards the centre, weaker with 1/r²", 0, -1.5, 40)))

    def p_recap_3(self, t):
        self.show([FadeIn(T("three constants", 0, 2.4, 40, GREY_B))], rt=.6)
        g, _ = self.flow([("$" + H_, "the plane"), ("$" + E_, "direction, shape"), ("$" + EPS, "the size")], y=0, colors=[HC, VEC, KIN], w=3.55, size=32)
        self.lines(t, (("The vector h", g[0]), ("The eccentricity vector", g[1]), ("the energy gives you", g[2])))

    def p_recap_4(self, t):
        g, ar = self.flow([("$" + EPS, "energy"), ("$a", "size"), ("$T", "period")], y=.8, colors=[KIN, WHITE, VEC], w=2.8, size=34)
        self.show([FadeIn(g[0]), FadeIn(ar[0]), FadeIn(g[1])], rt=.6)
        t.at("the period", FadeIn(ar[1]), FadeIn(g[2]))
        t.at("how good your simulation is", FadeIn(T("and they check your simulation", 0, -1.5, 40)))

    def p_recap_5(self, t):
        r = column(*[txt(f"{k}   {s}", 38) for k, s in enumerate(("D1: combine the two energies", "D2: shape, energy, angular momentum", "your first functions for orbits", "one day in orbit: sketch the curve first"), 1)], buff=.6).move_to([0, -.1, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([HD("your turn")], rt=.6)
        self.lines(t, (("In derivation D one", r[0]), ("In D two", r[1]), ("Then you write", r[2]), ("let a satellite fly", r[3])))

    def p_recap_6(self, t):
        self.show([HD("six other numbers")], rt=.6)
        L = [tex(s, size=80, color=c) for s, c in (("a", VEC), ("e", VEC), ("?", GREY_B), ("?", GREY_B), ("?", GREY_B), ("?", GREY_B))]
        g = VGroup(*[VGroup(RoundedRectangle(width=1.6, height=1.7, corner_radius=.15, color=GREY_B, stroke_width=5), m) for m in L]).arrange(RIGHT, buff=.4).move_to([0, .3, 0])
        for b in g:
            b[1].move_to(b[0])
        t.at("They'll give you six", FadeIn(VGroup(*[b[0] for b in g])))
        t.at("You know two of them", FadeIn(g[0][1]), FadeIn(g[1][1]))
        t.at("we'll find the others", *[FadeIn(b[1]) for b in g[2:]])
