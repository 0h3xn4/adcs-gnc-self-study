"""m08.L3 - Initial orbit determination: the pictures.

The words are in L3_initial_od.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here or in gnclab-sources, and asserted.

Examiner rule: no series for f or g and none for c1 and c3 (D4, drill), no A, B or polynomial coefficients as formulas,
no coplanarity formula or angle (drill), no line of sight from given angles (drill), only the first dot product and no
result of it ("work it out on paper"), no error curve of Gibbs against Herrick-Gibbs (the notebook measures it), no answer
to the three questions at the end of the lesson. This file holds no implementation of the four methods: the examples are
points on known orbits, and the results of the methods stand here as numbers.
Sources: L3_initial_od.sources.md.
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

PLACE, VEL, WIRE, STN, FAR = "#7fc4ff", GREEN, "#ff9e64", "#c792ea", GREY_B
D = PI / 180

# the radar example: an ellipse of 9000 km, eccentricity 0.1, one place every 15 minutes
ORB = Conic.radii(8100, 9900)
PER = TAU * np.sqrt(9000 ** 3 / MU)
F0 = ORB.frac(-40 * D)
NU = [ORB.nu(F0 + k * 900 / PER) for k in range(3)]
P3 = [ORB.pos(q)[:2] for q in NU]
R3 = [np.linalg.norm(p) for p in P3]
V2 = ORB.vel(NU[1])[:2]
assert 8100 < min(R3) and max(R3) < 8400 and f"{np.linalg.norm(V2):.2f}" == "7.35"
assert all(45.5 < abs(b - a) / D % 360 < 46.5 for a, b in zip(NU, NU[1:]))
C1, C3 = np.linalg.solve(np.array([P3[0], P3[2]]).T, P3[1])
assert round(C1, 1) == round(C3, 1) == .7
# the same orbit, one place every minute: the straight way divided by the time (m/s)
_c = [ORB.pos(ORB.nu(F0 + k * 60 / PER))[:2] for k in range(3)]
WAY_ = np.linalg.norm(_c[2] - _c[0]) / 120 * 1000
TRUE_ = np.linalg.norm(ORB.vel(ORB.nu(F0 + 60 / PER))) * 1000
assert f"{WAY_:.0f} {TRUE_:.0f}" == "7231 7234"
# results of the course's methods for the examples, checked in gnclab-sources (verification/m08/lectures_v7_check.py)
HG_ERR = 1.7                                                                                # mm/s, with gravity
RHO = (874.39, 880.17, 878.14, 878.85, 878.60, 878.69, 878.66, 878.67)                      # km, the middle distance
A_, B_, E_ = -7.464, 881.853, 5704.215                                                      # km, the two curves of the telescope example
MISS, ROUNDS = 4.3, 19


def from_plane(r):
    return A_ + B_ * (7170.816 / r) ** 3


def from_wire(r):
    return -E_ + np.sqrt(E_ ** 2 - RE ** 2 + r ** 2)


assert abs(from_plane(7170.816) - from_wire(7170.816)) < .1


def hills(x):
    """The ground of the walk in the fog: two valleys, the right one is deeper."""
    return (x * x - 1) ** 2 - .3 * x


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "look.2": "a direction in the sky",
        "plane.9": "old friends: f and g",
        "first.2": "one line for the middle look",
        "first.7": "one equation for one number",
    }

    # ============================================================ shared pictures
    O, K = np.array([-3.3, -.45, 0]), 2.55e-4

    def on(self):
        return On(ORB, self.O[:2], self.K)

    def radar(self, ell=False, names=True, arrows=True):
        on = self.on()
        g = VGroup(self.globe(self.O[:2], RE * self.K))
        if ell:
            g.add(on.path(FAR, 4))
        for i, q in enumerate(NU):
            p = on.at(q)
            if arrows:
                g.add(arrow2(self.O, p, PLACE, sw=8, tip=.26))
            else:
                g.add(Dot(p, radius=.14, color=PLACE))
            if names:
                g.add(MathTex(r"\mathbf r_%d" % (i + 1), font_size=58, color=PLACE).move_to(p + .45 * unit(p - self.O)))
        return g

    def vee(self):
        on = self.on()
        p = on.at(NU[1])
        return arrow2(p, p + 1.5 * on.dir(NU[1]), VEL, sw=11, tip=.32)

    # the telescope: station and satellite, seen from above the north pole (a sketch, not to scale)
    S0, SR, SO = np.array([-3.3, -1.75, 0]), 1.35, 3.6
    ST, SA = np.array([82, 91, 100]) * D, np.array([58, 88, 122]) * D

    def st(self, i):
        return self.S0 + self.SR * np.array([np.cos(self.ST[i]), np.sin(self.ST[i]), 0])

    def sa(self, i):
        return self.S0 + self.SO * np.array([np.cos(self.SA[i]), np.sin(self.SA[i]), 0])

    def wire(self, i, beyond=.55):
        a, b = self.st(i), self.sa(i)
        return Line(a, b + beyond * unit(b - a), color=WIRE, stroke_width=6)

    def scope(self, wires=(0, 1, 2), beads=False, orbit=False):
        g = VGroup(ok(Circle(self.SR, color=LAND, fill_color="#1f4e79", fill_opacity=1, stroke_width=3).move_to(self.S0)))
        g.add(Dot(self.S0, radius=.07, color=WHITE))
        if orbit:
            g.add(DashedVMobject(Arc(self.SO, 35 * D, 110 * D, color=FAR, stroke_width=5, arc_center=self.S0), 30))
        for i in wires:
            g.add(ok(self.wire(i)), ok(Dot(self.st(i), radius=.13, color=STN)))
            if beads:
                g.add(ok(Dot(self.sa(i), radius=.17, color=PLACE)))
        return g

    def tele(self, at, deg, k=1.0):
        g = VGroup(Rectangle(width=1.7, height=.5, color=WHITE, fill_color="#3a4357", fill_opacity=1, stroke_width=4).rotate(deg * D),
                   Line([0, -.2, 0], [-.45, -1.1, 0], color=WHITE, stroke_width=7), Line([0, -.2, 0], [.45, -1.1, 0], color=WHITE, stroke_width=7))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def stars(self, x0, x1, y0, y1, n=40, seed=3):
        rng = np.random.default_rng(seed)
        g = VGroup(*[Dot([a, b, 0], radius=r, color=GREY_A) for a, b, r in zip(rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.uniform(.02, .055, n))])
        return ok(g)

    def valley(self):
        x = np.linspace(-1.5, 1.55, 160)
        f = lambda q: np.array([-1.6 + 2.6 * q, -2.0 + 1.75 * hills(q), 0])  # noqa: E731
        return VGroup(VMobject(color=GROUND, stroke_width=9).set_points_as_corners([f(q) for q in x])), f

    def walk(self, x, f):
        """Always downhill, from x."""
        run = [x]
        for _ in range(140):
            x -= .02 * (4 * x * (x * x - 1) - .3)
            run.append(x)

        def at(a):
            j = a * 139
            i = int(j)
            q = run[i] + (j - i) * (run[i + 1] - run[i])
            return ok(Dot(f(q) + [0, .2, 0], radius=.2, color=EST))
        m = at(0)
        return m, self.go(m, at), run[-1]

    # ============================================================ opening
    SUN, CK = np.array([-3.2, -.2, 0]), 2.4

    def ceres(self, a0, a1, color, dash=False):
        m = Arc(self.CK, a0 * D, (a1 - a0) * D, color=color, stroke_width=9, arc_center=self.SUN)
        return DashedVMobject(m, 24) if dash else m

    def p_open_1(self, t):
        self.show([FadeIn(self.stars(-6.4, 6.4, -2.9, 2.6, 60))], rt=.4)
        x = np.linspace(-1.8, 1.2, 7)
        g = VGroup(*[Dot([a, .25 * a, 0], radius=.1, color=EST) for a in x])
        t.at("found a new dot", FadeIn(g[0]), FadeIn(ok(T("Palermo, 1 January 1801", 0, 2.1, 46))))
        t.at("moved between the stars", LaggedStart(*[FadeIn(q) for q in g[1:]], lag_ratio=.5), rt=2.0)
        t.at("it was gone", FadeOut(g), FadeIn(ok(T("gone", 1.6, -.9, 50, RED))))

    def p_open_2(self, t):
        s = Dot(self.SUN, radius=.4, color=YELLOW)
        self.show([FadeIn(s), FadeIn(T("(sketch)", -5.7, -2.7, 30, GREY_B))], rt=.4)
        t.at("a small planet", FadeIn(T("Ceres", 3.4, 1.5, 60, EST)), FadeIn(self.ceres(0, 360, GREY_D)))
        t.at("about nine degrees", FadeIn(self.ceres(20, 29, EST)), FadeIn(T("seen: 9°", 3.4, .4, 50, EST)))
        t.at("Where do we have to look", FadeIn(self.ceres(35, 160, WHITE, True)), FadeIn(T("and now?", 3.4, -.9, 50)))

    def p_open_3(self, t):
        self.show([FadeIn(Dot(self.SUN, radius=.4, color=YELLOW)), FadeIn(self.ceres(0, 360, GREY_D)), FadeIn(self.ceres(20, 29, EST)), FadeIn(T("(sketch)", -5.7, -2.7, 30, GREY_B))], rt=.4)
        q = 110 * D
        p = self.SUN + self.CK * np.array([np.cos(q), np.sin(q), 0])
        t.at("he named a place", FadeIn(self.x_(p, RED)), FadeIn(T("Gauss: there!", 3.4, 1.3, 50, RED)))
        t.at("they found Ceres again", FadeIn(Dot(p + [.16, -.06, 0], radius=.13, color=EST)), FadeIn(T("December 1801: found", 3.4, .2, 42, GREEN)))

    def p_open_4(self, t):
        self.show([FadeIn(self.globe((-3.3, -.5), 1.3))], rt=.4)
        o = lambda a, r=2.3: np.array([-3.3 + r * np.cos(a * D), -.5 + r * np.sin(a * D), 0])  # noqa: E731
        t.at("may be a satellite", FadeIn(VGroup(*[Dot(o(a), radius=.12, color=EST) for a in (70, 80, 90)])), FadeIn(T("seen a few times", 3.5, 1.2, 46, EST)))
        t.at("the whole orbit", FadeIn(DashedVMobject(Circle(2.3, color=WHITE, stroke_width=5).move_to([-3.3, -.5, 0]), 40)), FadeIn(T("the whole orbit?", 3.5, 0, 46)))

    def p_open_5(self, t):
        a = np.array([-4.8, -1.5, 0])
        self.show([FadeIn(self.tele(a, 35, 1.1))], rt=.4)
        d = np.array([np.cos(35 * D), np.sin(35 * D), 0])
        t.at("in this direction", FadeIn(DashedLine(a + 1.1 * d, a + 5.9 * d, color=WIRE, stroke_width=7)), FadeIn(T("direction: yes", 3.9, -.4, 46, GREEN)))
        t.at("how far away", *[FadeIn(Dot(a + r * d, radius=.14, color=EST)) for r in (2.3, 3.8, 5.3)], FadeIn(T("distance: no", 3.9, -1.3, 46, RED)))

    def p_open_6(self, t):
        self.goals(t, ["Why you need a first orbit", "Two ways from three places to a velocity", "What a telescope can measure", "How Gauss found the distances", "Which method to take when"],
                   ["needs a first orbit", "a velocity from three places", "what a telescope can measure", "the missing distances", "which method to take when"], "After this lecture", 42, .42)

    # ============================================================ 1 - start
    def p_start_1(self, t):
        rng = np.random.default_rng(5)
        a = np.linspace(26, 154, 60)
        o = np.array([-3.2, -2.6, 0])
        pts = VGroup(*[Dot(o + (3.6 + e) * np.array([np.cos(q * D), np.sin(q * D), 0]), radius=.05, color=CLOUD) for q, e in zip(a, rng.normal(0, .18, 60))])
        self.show([FadeIn(ok(pts))], rt=.4)
        t.at("fits all of them best", FadeIn(ok(Arc(3.6, 20 * D, 140 * D, color=EST, stroke_width=8, arc_center=o))), FadeIn(T("next lecture: best fit", 3.9, 1.4, 42, EST)))
        t.at("cannot start from nothing", FadeIn(ok(DashedVMobject(Arc(3.2, 14 * D, 150 * D, color=RED, stroke_width=7, arc_center=o + [.2, 0, 0]), 30))), FadeIn(T("but: it needs a start", 3.9, .3, 42, RED)))

    def p_start_2(self, t):
        g, f = self.valley()
        self.show([FadeIn(g)], rt=.4)
        fog = VGroup(*[Rectangle(width=12.8, height=5.0, stroke_width=0, fill_color=GREY_B, fill_opacity=.25).move_to([0, -.4, 0])])
        t.at("thick fog", FadeIn(ok(fog)))
        m, go, end = self.walk(.45, f)
        t.at("the ground at your feet", FadeIn(m))
        t.at("always go downhill", go, FadeIn(ok(T("always downhill", 4.0, 1.9, 42))), rt=2.4)

    def p_start_3(self, t):
        g, f = self.valley()
        self.show([FadeIn(g)], rt=.4)
        t.at("the wrong side of a hill", FadeIn(ok(Dot(f(-1.42) + [0, .2, 0], radius=.2, color=EST))), FadeIn(T("and from here?", 1.6, 1.9, 48, EST)))

    def p_start_4(self, t):
        g, f = self.valley()
        self.show([FadeIn(g)], rt=.2)
        m, go, end = self.walk(-1.42, f)
        assert end < -.8
        t.at("down into the wrong valley", FadeIn(m), go, rt=2.0)
        t.at("everything's fine", FadeIn(T("wrong valley", -4.0, -2.75, 40, RED)))
        t.at("can run away", FadeIn(T("1 · runs away", 4.2, 1.9, 42)))
        t.at("stops at a wrong answer", FadeIn(T("2 · wrong answer", 4.2, 1.1, 42, RED)))

    def p_start_5(self, t):
        g, f = self.valley()
        self.show([FadeIn(g)], rt=.4)
        t.at("initial orbit determination", FadeIn(T("initial orbit determination", 0, 2.1, 52, EST)))
        t.at("into the right valley", FadeIn(ok(Dot(f(.55) + [0, .2, 0], radius=.2, color=EST))), FadeIn(T("right valley", 3.7, -2.75, 40, GREEN)))

    def p_start_6(self, t):
        self.show([], rt=.1)
        t.at("three numbers for the place", FadeIn(self.block("place: 3", (-4.3, .9), PLACE, 3.6, 1.4, 50)))
        t.at("three for the velocity", FadeIn(self.block("velocity: 3", (-4.3, -.9), VEL, 3.6, 1.4, 50)))
        t.at("the flying machine", FadeIn(arrow2([-2.3, 0, 0], [-.9, 0, 0], WHITE)), FadeIn(self.block("fly", (.6, 0), EST, 2.6, 1.6, 56)))
        t.at("every other place", FadeIn(arrow2([2.1, 0, 0], [3.3, 0, 0], WHITE)), FadeIn(T("every", 4.8, .35, 44)), FadeIn(T("other place", 4.8, -.3, 44)))

    def p_start_7(self, t):
        self.show([], rt=.1)
        self.rows(t, [("six numbers", "wanted: 6 numbers", EST), ("three numbers at once", "radar: a place, 3 numbers", PLACE), ("only gives us a direction", "telescope: a direction", WIRE), ("only the Earth pulls", "only the Earth pulls", GREY_A)], 0, 1.5, 1.15, 50)

    # ============================================================ 2 - three
    def p_three_1(self, t):
        self.show([FadeIn(self.globe(self.O[:2], RE * self.K))], rt=.4)
        g = self.radar()
        t.at("r one, r two", FadeIn(g[1:]), FadeIn(T("three places", 3.6, 1.2, 50, PLACE)))
        t.at("v two", FadeIn(self.vee()), FadeIn(T("the velocity?", 3.6, 0, 50, VEL)))

    def p_three_2(self, t):
        self.show([FadeIn(self.radar())], rt=.4)
        t.at("fifteen minutes apart", FadeIn(T("every 15 minutes", 3.7, 1.4, 46)))
        t.at("forty six degrees", FadeIn(T("46° apart", 3.7, .4, 46, PLACE)))
        t.at("eight thousand one hundred", FadeIn(T("8100 to 8400 km", 3.7, -.6, 46)))

    def p_three_3(self, t):
        self.show([FadeIn(self.radar())], rt=.4)
        c = VGroup(Circle(.95, color=WHITE, stroke_width=7).move_to([3.7, .9, 0]), Line([3.7, .9, 0], [3.7, 1.55, 0], color=WHITE, stroke_width=7), Line([3.7, .9, 0], [4.15, .6, 0], color=WHITE, stroke_width=7))
        t.at("write down the times", FadeIn(ok(c)), FadeIn(ok(Line([2.7, -.1, 0], [4.7, 1.9, 0], color=RED, stroke_width=11))))
        t.at("how fast", FadeIn(T("how fast?", 3.7, -1.3, 54, VEL)))

    def p_three_4(self, t):
        self.show([FadeIn(self.radar(arrows=False))], rt=.4)
        t.at("How big is it", FadeIn(T("how big?", 3.6, 1.6, 44)))
        t.at("how long is it", FadeIn(T("how long?", 3.6, .9, 44)))
        t.at("in which direction", FadeIn(T("which direction?", 3.6, .2, 44)))
        t.at("only one ellipse", Create(self.on().path(EST, 7)), FadeIn(T("3 unknowns, 3 places", 3.6, -1.2, 40, EST)), rt=1.6)

    def p_three_5(self, t):
        self.show([FadeIn(self.radar(ell=True, arrows=False))], rt=.4)
        t.at("gravity tells you", FadeIn(self.vee()), FadeIn(T("gravity gives the speed", 3.6, 1.2, 39, VEL)))
        t.at("which way round", FadeIn(T("the order gives", 3.7, -.2, 42)), FadeIn(T("the way round", 3.7, -.85, 42)))

    def p_three_6(self, t):
        self.show([], rt=.1)
        t.at("the name of Gibbs", FadeIn(T("Gibbs", 0, 2.1, 56, EST)))
        t.at("N, D, and S", FadeIn(MathTex(r"\mathbf N = r_1(\mathbf r_2\times\mathbf r_3) + r_2(\mathbf r_3\times\mathbf r_1) + r_3(\mathbf r_1\times\mathbf r_2)", font_size=54).move_to([0, 1.0, 0])),
             FadeIn(MathTex(r"\mathbf D = \mathbf r_1\times\mathbf r_2 + \mathbf r_2\times\mathbf r_3 + \mathbf r_3\times\mathbf r_1", font_size=54).move_to([0, .1, 0])),
             FadeIn(MathTex(r"\mathbf S = \mathbf r_1(r_2 - r_3) + \mathbf r_2(r_3 - r_1) + \mathbf r_3(r_1 - r_2)", font_size=54).move_to([0, -.8, 0])))
        t.at("no time in them", FadeIn(T("no time anywhere", 0, -2.0, 48, GREEN)))

    def p_three_7(self, t):
        self.show([FadeIn(MathTex(r"\mathbf v_2", "=", r"\sqrt{\frac{\mu}{N D}}\left(\frac{\mathbf D\times\mathbf r_2}{r_2} + \mathbf S\right)", font_size=96).move_to([0, 1.0, 0]).set_color_by_tex(r"\mathbf v_2", VEL))], rt=.4)
        t.at("seven point three five", FadeIn(T("example: 7.35 km/s", 0, -.9, 54, VEL)))
        t.at("exactly the velocity", FadeIn(T("exactly right", 0, -1.9, 46, GREEN)))

    def p_three_8(self, t):
        self.show([FadeIn(self.radar())], rt=.4)
        t.at("in the wrong order", FadeIn(T("wrong order:", 3.7, 1.2, 46, RED)))
        t.at("First the last one", FadeIn(MathTex(r"\mathbf r_3,\ \mathbf r_2,\ \mathbf r_1", font_size=90, color=PLACE).move_to([3.7, .2, 0])))
        t.at("What comes out", FadeIn(T("result?", 3.7, -1.1, 52, EST)))

    def p_three_9(self, t):
        self.show([FadeIn(self.radar(ell=True, arrows=False))], rt=.2)
        on = self.on()
        p = on.at(NU[1])
        t.at("exactly backwards", FadeIn(arrow2(p, p - 1.5 * on.dir(NU[1]), RED, sw=11, tip=.32)), FadeIn(T("exactly backwards", 3.7, 1.0, 46, RED)))
        t.at("doesn't warn you", FadeIn(T("and no warning", 3.7, .1, 46)))
        t.at("sort your places", FadeIn(T("sort by time!", 3.7, -1.2, 50, GREEN)))

    def p_three_10(self, t):
        o = np.array([-3.2, -.3, 0])
        f = lambda x, y, z=0: o + np.array([x + .45 * y, .42 * y + z, 0])  # noqa: E731
        self.show([FadeIn(ok(Polygon(f(-2.6, -2.4), f(2.6, -2.4), f(2.6, 2.4), f(-2.6, 2.4), color=PLACE, fill_color=PLACE, fill_opacity=.18, stroke_width=3)))], rt=.3)
        t.at("in one plane", *[FadeIn(arrow2(o, f(x, y), PLACE, sw=9, tip=.26)) for x, y in ((2.2, -1.2), (1.4, 1.6), (-1.7, 1.7))], FadeIn(T("one plane", 3.7, 1.6, 46, PLACE)))
        t.at("two or three degrees", FadeIn(ok(arrow2(o, f(1.4, 1.6, .55), RED, sw=9, tip=.26))), FadeIn(T("real data: 2° or 3° off", 3.7, .5, 42, RED)))
        t.at("decide how much", FadeIn(T("set your limit first", 3.7, -.8, 44, GREEN)))

    def p_three_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Three places on one orbit", "three places, far apart, in order", PLACE), ("give you the velocity", "give you the velocity", VEL), ("No clock", "no clock needed", GREY_A)], 0, 1.2, 1.3, 52)

    # ============================================================ 3 - close
    def p_close_1(self, t):
        self.show([FadeIn(Line([-6.3, -2.2, 0], [6.3, -2.2, 0], color=GROUND, stroke_width=9))], rt=.4)
        dish = VGroup(Line([0, -2.1, 0], [0, -1.3, 0], color=WHITE, stroke_width=9), Arc(.7, PI + .3, PI - .6, color=WHITE, stroke_width=11, arc_center=[0, -.65, 0]))
        t.at("A radar station", FadeIn(ok(dish)))
        x = np.linspace(-5.4, 5.4, 90)
        p = [np.array([a, 1.7 - .085 * a * a, 0]) for a in x]
        s = sat(p[0], 1.6, .8)
        t.at("it flies past", FadeIn(s), self.go(s, lambda a: sat(p[int(a * 89)], 1.6, .8 - 1.6 * a)), rt=2.4)
        t.at("hundreds of places", FadeIn(ok(VGroup(*[Dot(q, radius=.05, color=PLACE) for q in p]))), FadeIn(T("very close together", 0, .4, 46, PLACE)))

    def p_close_2(self, t):
        g = VGroup(Line([-5.6, 0, 0], [5.6, 0, 0], color=WHITE, stroke_width=7), Line([0, -.25, 0], [0, .25, 0], color=WHITE, stroke_width=7), T("1° apart", 0, -.75, 44))
        self.show([FadeIn(ok(g)), FadeIn(T("Gibbs", 0, 2.1, 56, EST))], rt=.4)
        t.at("works tolerably", FadeIn(T("works tolerably", 3.2, .9, 44, GREEN)))
        t.at("it gets bad", FadeIn(T("gets bad quickly", -3.2, .9, 44, RED)))
        t.at("Why's that", FadeIn(T("why? question 1 of the lesson", 0, -2.0, 44, GREY_A)))

    def bend(self, k=1.0):
        """A piece of the orbit, bent much more than in reality."""
        a = np.linspace(-1, 1, 60)
        f = lambda s: np.array([-2.9 + 3.1 * s, .9 - 1.35 * s * s, 0])  # noqa: E731
        return VMobject(color=FAR, stroke_width=6).set_points_smoothly([f(q) for q in a]), [f(q) for q in (-1, 0, 1)]

    def p_close_3(self, t):
        c, p = self.bend()
        self.show([FadeIn(c)], rt=.3)
        t.at("Three places", *[FadeIn(Dot(q, radius=.17, color=PLACE)) for q in p])
        t.at("the time of each one", *[FadeIn(tex("t_%d" % (i + 1), size=64).move_to(q + [0, .6, 0])) for i, q in enumerate(p)])
        t.at("a car on a road", FadeIn(self.car(3.9, -.6)), FadeIn(T("speed?", 3.9, 1.2, 52, VEL)))

    def p_close_4(self, t):
        c, p = self.bend()
        self.show([FadeIn(c), *[FadeIn(Dot(q, radius=.17, color=PLACE)) for q in p]], rt=.3)
        t.at("divide it by the time", FadeIn(tex(r"\frac{\text{way}}{\text{time}}", size=96, color=EST).move_to([3.9, 1.5, 0])))
        t.at("one minute apart", FadeIn(T("60 s", -4.6, 1.0, 40)), FadeIn(T("60 s", -1.2, 1.0, 40)))
        t.at("From the first one", FadeIn(Line(p[0], p[2], color=EST, stroke_width=9)))
        t.at("seven thousand two hundred", FadeIn(T("7231 m/s", 3.9, -.3, 56, EST)))

    def p_close_5(self, t):
        c, p = self.bend()
        self.show([FadeIn(c), *[FadeIn(Dot(q, radius=.17, color=PLACE)) for q in p], FadeIn(Line(p[0], p[2], color=EST, stroke_width=9)), FadeIn(T("7231 m/s", 3.9, .2, 50, EST))], rt=.3)
        t.at("The truth is", FadeIn(T("truth: 7234 m/s", 3.9, 1.2, 50, VEL)))
        t.at("The satellite flew a curve", c.animate.set_color(VEL).set_stroke(width=10), FadeIn(T("flown: the curve", -2.9, -1.4, 40, VEL)))
        t.at("the straight line between", FadeIn(T("measured: the straight line", -2.9, -2.1, 40, EST)))
        for m in (c,):
            m.audit_ok = True

    def p_close_6(self, t):
        c, p = self.bend()
        self.show([FadeIn(c), *[FadeIn(Dot(q, radius=.17, color=PLACE)) for q in p]], rt=.3)
        t.at("It's gravity", *[FadeIn(arrow2(q, q + [-.12 * i, -1.25, 0], RED, sw=10, tip=.28)) for i, q in zip((-1, 0, 1), p)], FadeIn(T("gravity", 3.7, 1.4, 50, RED)))
        t.at("Herrick and Gibbs", FadeIn(T("Herrick-Gibbs", 3.7, 0, 54, EST)))

    def p_close_7(self, t):
        rows = [("-", r"\Delta t_{32}", r"\frac{1}{\Delta t_{21}\,\Delta t_{31}}", "1"), ("+", r"(\Delta t_{32} - \Delta t_{21})", r"\frac{1}{\Delta t_{21}\,\Delta t_{32}}", "2"), ("+", r"\Delta t_{21}", r"\frac{1}{\Delta t_{32}\,\Delta t_{31}}", "3")]
        g = VGroup(*[MathTex(s, a, r"\Big(", b, "+", r"\frac{\mu}{12\,r_%s^3}" % n, r"\Big)", r"\,\mathbf r_%s" % n, font_size=56) for s, a, b, n in rows])
        for i, m in enumerate(g):
            m.move_to([1.0, 1.7 - 1.5 * i, 0])
            m[7].set_color(PLACE)
        v = MathTex(r"\mathbf v_2 =", font_size=72, color=VEL).move_to([-5.4, 1.7, 0])
        self.show([FadeIn(v), FadeIn(g)], rt=.6)
        t.at("only has times in it", *[m[3].animate.set_color(EST) for m in g], FadeIn(T("way / time", -2.2, -2.8, 38, EST)))
        t.at("the letter mu", *[m[5].animate.set_color(RED) for m in g], FadeIn(T("gravity: repairs the bend", 2.8, -2.8, 38, RED)))

    def p_close_8(self, t):
        self.show([FadeIn(T("error of the velocity:", 0, 2.1, 44, GREY_A))], rt=.4)
        t.at("Without gravity", FadeIn(self.bar(-3.0, -2.0, 3.0, EST, "without gravity", "3.1 m/s", 1.3, 42)))
        t.at("With gravity", FadeIn(self.bar(2.6, -2.0, .03, RED, "with gravity", f"{HG_ERR} mm/s", 1.3, 42)))

    def p_close_9(self, t):
        self.show([FadeIn(self.block("Herrick-Gibbs", (-3.3, .6), STN, 5.4, 1.6, 56))], rt=.4)
        t.at("forget about", FadeIn(self.block("Gibbs", (3.3, .6), EST, 5.0, 1.6, 56)), FadeIn(T("do we still need it?", 3.3, -1.0, 44)))

    def axis_(self):
        x = lambda d: -5.4 + 10.8 * np.log10(d / .1) / np.log10(1000)  # noqa: E731
        g = VGroup(Line([-5.6, 0, 0], [5.6, 0, 0], color=WHITE, stroke_width=7), *[Line([x(d), -.2, 0], [x(d), .2, 0], color=WHITE, stroke_width=6) for d in (1, 5, 70)], T("1°", x(1), -.65, 40), T("5°", x(5), -.65, 40), T("70°", x(70), -.65, 40))
        return ok(g), x

    def p_close_10(self, t):
        g, x = self.axis_()
        self.show([FadeIn(g), FadeIn(T("Herrick-Gibbs", 0, 2.2, 50, EST))], rt=.4)
        t.at("With three degrees", FadeIn(ok(Dot([x(3), 0, 0], radius=.18, color=GREEN))), FadeIn(T("3°: may be good enough", -.6, 1.1, 40, GREEN)))
        t.at("With seventy degrees", FadeIn(ok(Dot([x(70), 0, 0], radius=.18, color=RED))), FadeIn(T("70°: wrong", 4.9, 1.1, 40, RED)))
        t.at("The closer the places", FadeIn(arrow2([-1.8, -1.5, 0], [-5.2, -1.5, 0], WIRE, sw=10, tip=.32)), FadeIn(T("radar errors count more", -3.3, -2.2, 40, WIRE)))

    def p_close_11(self, t):
        g, x = self.axis_()
        self.show([FadeIn(g)], rt=.2)
        r = lambda a, b, c: ok(Rectangle(width=x(b) - x(a), height=.9, stroke_width=0, fill_color=c, fill_opacity=.45).move_to([(x(a) + x(b)) / 2, .8, 0]))  # noqa: E731
        t.at("close together", FadeIn(r(.1, 1, STN)), FadeIn(ok(T("Herrick-Gibbs", x(.316), .8, 38))))
        t.at("Far apart", FadeIn(r(5, 90, EST)), FadeIn(ok(T("Gibbs", x(21), .8, 38))))
        t.at("between one and five", FadeIn(r(1, 5, GREY_B)), FadeIn(T("the change", x(2.24), 1.7, 38)))
        t.at("In the notebook", FadeIn(T("where exactly? notebook", 0, -1.9, 46, EST)))

    # ============================================================ 4 - look
    def p_look_1(self, t):
        f = Rectangle(width=6.4, height=4.6, color=WHITE, stroke_width=6, fill_color="#05080f", fill_opacity=1).move_to([-3.0, -.4, 0])
        self.show([FadeIn(f), FadeIn(self.stars(-5.9, -.1, -2.4, 1.6, 45, 8))], rt=.4)
        t.at("a short bright line", FadeIn(ok(Line([-3.6, -.6, 0], [-2.4, .1, 0], color=EST, stroke_width=12))))
        t.at("in which direction", FadeIn(T("direction: yes", 3.8, .8, 46, GREEN)))
        t.at("how far away", FadeIn(T("distance: no", 3.8, -.4, 46, RED)))

    def sky(self, al=35, de=40):
        v = View(15, 24).at(np.array([-3.2, -.4, 0]), 2.4)
        q = np.linspace(0, TAU, 91)
        eq = self.space_path(v, [np.array([np.cos(a), np.sin(a), 0]) * 1.001 for a in q], GREY_A, 5, 1.0)
        c, s = np.cos(al * D), np.sin(al * D)
        L = np.array([np.cos(de * D) * c, np.cos(de * D) * s, np.sin(de * D)])
        return v, eq, np.array([c, s, 0]), L

    def ball(self):
        """The sky as a glass ball around the telescope."""
        return ok(Circle(2.4, color=FAR, fill_color="#16213a", fill_opacity=.7, stroke_width=5).move_to([-3.2, -.4, 0]))

    def p_look_2(self, t):
        self.show([], rt=.1)
        t.at("a place on the Earth", FadeIn(self.globe((-3.6, -.6), 1.7, land=True)), FadeIn(T("on the Earth", -3.6, 1.7, 44)))
        t.at("longitude and latitude", FadeIn(T("longitude, latitude", -3.6, -2.75, 40, GREY_A)))
        t.at("there are two angles as well", FadeIn(T("in the sky", 3.4, 1.7, 44)))
        t.at("right ascension and", FadeIn(tex(r"\text{right ascension } \alpha", size=66, color=WIRE).move_to([3.4, .2, 0])), FadeIn(tex(r"\text{declination } \delta", size=66, color=STN).move_to([3.4, -.9, 0])))

    def p_look_3(self, t):
        v, eq, u, L = self.sky()
        AX = np.array([1.0, 0, 0])
        self.show([FadeIn(self.ball()), FadeIn(eq), FadeIn(ok(Line(v.p([0, 0, 0]), v.p([0, 0, 1.12]), color=GREY_A, stroke_width=5)))], rt=.4)
        t.at("goes around", FadeIn(ok(self.fan3(v, AX, np.array([0, 1.0, 0]), 35 * D, .98, WIRE, 11))), FadeIn(ok(DashedLine(v.p([0, 0, 0]), v.p(AX), color=GREY_A, stroke_width=4))), FadeIn(ok(DashedLine(v.p([0, 0, 0]), v.p(u), color=GREY_A, stroke_width=4))),
             FadeIn(tex(r"\alpha\text{: around}", size=76, color=WIRE).move_to([3.5, .9, 0])))
        t.at("goes up from the equator", FadeIn(ok(self.fan3(v, u, np.array([0, 0, 1.0]), 40 * D, .98, STN, 11))), FadeIn(tex(r"\delta\text{: up}", size=76, color=STN).move_to([3.5, -.3, 0])))
        t.at("one direction", FadeIn(ok(arrow2(v.p([0, 0, 0]), v.p(L), WHITE, sw=10, tip=.3))))

    def p_look_4(self, t):
        self.show([], rt=.1)
        t.at("into an arrow", FadeIn(tex(r"\hat{\mathbf L} = \begin{bmatrix}\cos\delta\,\cos\alpha\\ \cos\delta\,\sin\alpha\\ \sin\delta\end{bmatrix}", size=96).move_to([0, .7, 0])))
        t.at("the length one", FadeIn(T("length 1", 0, -1.8, 54, WIRE)))

    def p_look_5(self, t):
        a = np.array([-5.4, -2.0, 0])
        d = np.array([np.cos(24 * D), np.sin(24 * D), 0])
        self.show([FadeIn(self.tele(a, 24, .9))], rt=.4)
        t.at("a long, straight wire", Create(ok(Line(a + d, a + 11.4 * d, color=WIRE, stroke_width=7))), rt=1.0)
        b = ok(Dot(a + 5 * d, radius=.22, color=PLACE))
        t.at("a bead on the wire", FadeIn(b))
        t.at("push the bead out", self.go(b, lambda s: ok(Dot(a + (5 + 3.0 * np.sin(TAU * s)) * d, radius=.22, color=PLACE))), rt=2.6)
        n = np.array([-d[1], d[0], 0])
        t.at("this distance rho", FadeIn(ok(DoubleArrow(a + .6 * n, a + 5 * d + .6 * n, color=WHITE, buff=0, stroke_width=6, tip_length=.25))), FadeIn(tex(r"\rho", size=96).move_to(a + 2.6 * d + 1.15 * n)))

    def two_steps(self):
        o, s = np.array([-3.6, -1.9, 0]), None
        s = o + 1.9 * np.array([np.cos(115 * D), np.sin(115 * D), 0])
        p = s + 3.4 * np.array([np.cos(35 * D), np.sin(35 * D), 0])
        return o, s, p

    def p_look_6(self, t):
        o, s, p = self.two_steps()
        self.show([FadeIn(ok(Circle(1.0 * 1.9, color=LAND, fill_color="#1f4e79", fill_opacity=1, stroke_width=3).move_to(o).scale(.62, about_point=o)))], rt=.3)
        s = o + 1.18 * np.array([np.cos(100 * D), np.sin(100 * D), 0])
        p = s + 3.6 * np.array([np.cos(38 * D), np.sin(38 * D), 0])
        t.at("on the ground", FadeIn(Dot(s, radius=.15, color=STN)))
        t.at("the arrow capital R", FadeIn(ok(arrow2(o, s, STN, sw=10, tip=.26))), FadeIn(tex(r"\mathbf R", size=66, color=STN).move_to(s + [-.55, .1, 0])))
        t.at("along the wire", FadeIn(ok(arrow2(s, p, WIRE, sw=9, tip=.28))), FadeIn(tex(r"\rho\,\hat{\mathbf L}", size=66, color=WIRE).move_to((s + p) / 2 + [-.6, .5, 0])))
        t.at("the place of the satellite", FadeIn(ok(sat(p, 1.6))), FadeIn(ok(arrow2(o, p, PLACE, sw=9, tip=.28))), FadeIn(MathTex(r"\mathbf r", "=", r"\mathbf R", "+", r"\rho\,\hat{\mathbf L}", font_size=100).move_to([3.7, .6, 0]).set_color_by_tex(r"\mathbf R", STN)))

    def p_look_7(self, t):
        g = self.scope(())
        self.show([FadeIn(g)], rt=.4)
        dots = [ok(Dot(self.st(i), radius=.14, color=STN)) for i in range(3)]
        t.at("It turns with the Earth", *[FadeIn(q) for q in dots], FadeIn(ok(CurvedArrow(self.S0 + [.9, .2, 0], self.S0 + [.2, .9, 0], color=WHITE, stroke_width=6, radius=1.0))))
        t.at("ninety one kilometres", FadeIn(T("91 km in 4 minutes", 3.6, .9, 46, STN)))
        t.at("its own capital R", *[FadeIn(ok(arrow2(self.S0, self.st(i), STN, sw=6, tip=.18))) for i in range(3)], FadeIn(tex(r"\mathbf R_1,\ \mathbf R_2,\ \mathbf R_3", size=80, color=STN).move_to([3.6, -.3, 0])))
        t.at("another question", FadeIn(T("why? question 2 of the lesson", 3.3, -1.7, 34, GREY_A)))

    def p_look_8(self, t):
        self.show([], rt=.1)
        t.at("six numbers", FadeIn(T("needed: 6 numbers", 0, 1.5, 54, EST)))
        t.at("gives us two angles", FadeIn(T("one look: 2 angles", 0, .3, 54, WIRE)))
        t.at("how many looks", FadeIn(T("how many looks?", 0, -1.3, 60)))

    def p_look_9(self, t):
        self.show([], rt=.1)
        t.at("Three times two", FadeIn(tex(r"3 \times 2 = 6", size=170, color=EST).move_to([0, .8, 0])))
        t.at("what Gauss used", FadeIn(T("Gauss: three looks at Ceres", 0, -1.4, 46)))

    def rhos(self):
        return VGroup(*[tex(r"\rho_%d" % (i + 1), size=60, color=WIRE).move_to((self.st(i) + self.sa(i)) / 2 + [q, 0, 0]) for i, q in ((0, .55), (1, .4), (2, -.5))])

    def p_look_10(self, t):
        self.show([FadeIn(self.scope(()))], rt=.4)
        t.at("Three wires in space", *[FadeIn(ok(self.wire(i))) for i in range(3)], FadeIn(T("three wires: known", 3.7, 1.2, 46, WIRE)))
        t.at("one bead on each", *[FadeIn(ok(Dot(self.sa(i), radius=.18, color=PLACE))) for i in range(3)], FadeIn(T("three beads: where?", 3.6, .2, 42, PLACE)))
        t.at("rho one", FadeIn(ok(self.rhos())), FadeIn(tex(r"\rho_1,\ \rho_2,\ \rho_3\ ?", size=84, color=EST).move_to([3.7, -1.1, 0])))

    # ============================================================ 5 - plane
    def p_plane_1(self, t):
        self.show([FadeIn(self.scope())], rt=.4)
        b = [ok(Dot(self.sa(i), radius=.18, color=PLACE)) for i in range(3)]
        t.at("wherever you like", *[FadeIn(q) for q in b])
        w = (.5, -.45, .3)
        d = [unit(self.sa(i) - self.st(i)) for i in range(3)]
        t.at("have to belong to one orbit", *[self.go(b[i], lambda s, i=i: ok(Dot(self.sa(i) + w[i] * np.sin(TAU * s) * d[i], radius=.18, color=PLACE))) for i in range(3)], rt=2.0)
        t.at("What do we know", FadeIn(T("true for every orbit?", 3.6, .5, 42, EST)))

    def p_plane_2(self, t):
        o = np.array([-3.4, -.9, 0])
        f = lambda x, y: o + np.array([x + .45 * y, .5 * y, 0])  # noqa: E731
        self.show([FadeIn(ok(Polygon(f(-2.6, -2.2), f(2.6, -2.2), f(2.6, 3.0), f(-2.6, 3.0), color=PLACE, fill_color=PLACE, fill_opacity=.18, stroke_width=3)))], rt=.2)
        t.at("the centre of the Earth", FadeIn(ok(self.globe(o[:2], .5))))
        t.at("three arrows", *[FadeIn(ok(arrow2(o, f(x, y), PLACE, sw=10, tip=.28))) for x, y in ((2.2, -.6), (1.6, 1.8), (-1.2, 2.4))], FadeIn(T("always flat", 3.7, 1.0, 54, PLACE)))
        t.at("pencils on a table", FadeIn(T("like pencils on a table", 3.6, -.2, 38)))

    def mix(self):
        return MathTex(r"\mathbf r_2", "=", "c_1", r"\,\mathbf r_1", "+", "c_3", r"\,\mathbf r_3", font_size=80)

    def p_plane_3(self, t):
        self.show([FadeIn(self.radar())], rt=.4)
        o, K = self.O, self.K
        a, b = [np.array([*p, 0]) * K for p in (P3[0], P3[2])]
        t.at("a bit along r one", FadeIn(ok(arrow2(o, o + C1 * a, EST, sw=13, tip=.3))))
        t.at("in the direction of r three", FadeIn(ok(arrow2(o + C1 * a, o + C1 * a + C3 * b, GREEN, sw=13, tip=.3))))
        m = self.mix().move_to([3.4, .8, 0])
        m[2].set_color(EST), m[5].set_color(GREEN)
        t.at("c one and c three", FadeIn(m))

    def p_plane_4(self, t):
        self.show([FadeIn(self.radar())], rt=.3)
        t.at("zero point seven", FadeIn(tex(r"c_1 \approx 0.7", size=84, color=EST).move_to([3.6, 1.2, 0])), FadeIn(tex(r"c_3 \approx 0.7", size=84, color=GREEN).move_to([3.6, .1, 0])))
        o, K = self.O, self.K
        a, b = [np.array([*p, 0]) * K for p in (P3[0], P3[2])]
        t.at("seventy per cent of the first", FadeIn(ok(arrow2(o, o + C1 * a, EST, sw=13, tip=.3))))
        t.at("seventy per cent of the last", FadeIn(ok(arrow2(o + C1 * a, o + C1 * a + C3 * b, GREEN, sw=13, tip=.3))))

    def p_plane_5(self, t):
        self.show([FadeIn(self.mix().move_to([0, 1.9, 0]))], rt=.4)
        t.at("Every place is", FadeIn(MathTex(r"\mathbf r_i = \mathbf R_i +", r"\rho_i", r"\hat{\mathbf L}_i", font_size=92).move_to([0, .5, 0]).set_color_by_tex(r"\rho_i", WIRE)))
        t.at("three unknown distances", FadeIn(tex(r"\text{unknown: } \rho_1,\ \rho_2,\ \rho_3", size=80, color=WIRE).move_to([0, -.9, 0])))
        t.at("c one and c three", FadeIn(tex(r"\text{and } c_1,\ c_3\ ?", size=80, color=EST).move_to([0, -2.1, 0])))

    def line3(self, y=1.4):
        m = MathTex(r"c_1(\mathbf R_1 +", r"\rho_1\hat{\mathbf L}_1", ")", "-", r"(\mathbf R_2 +", r"\rho_2\hat{\mathbf L}_2", ")", "+", r"c_3(\mathbf R_3 +", r"\rho_3\hat{\mathbf L}_3", ")", "= 0", font_size=56).move_to([0, y, 0])
        for k in (1, 5, 9):
            m[k].set_color(WIRE)
        return m

    def p_plane_6(self, t):
        self.show([FadeIn(self.line3())], rt=.4)
        t.at("get rid of two", FadeIn(T("how to remove two of the three?", 0, -.6, 52, EST)))

    def p_plane_7(self, t):
        m = self.line3()
        self.show([FadeIn(m)], rt=.3)
        t.at("The cross product", FadeIn(tex(r"\cdot\ (\hat{\mathbf L}_2 \times \hat{\mathbf L}_3)", size=92, color=GREEN).move_to([0, -.1, 0])))
        t.at("Rho two is gone", m[5].animate.set_opacity(.25), FadeIn(ok(Line(m[5].get_corner(DL), m[5].get_corner(UR), color=RED, stroke_width=9))))
        t.at("rho three is gone", m[9].animate.set_opacity(.25), FadeIn(ok(Line(m[9].get_corner(DL), m[9].get_corner(UR), color=RED, stroke_width=9))))
        t.at("Only rho one is left", FadeIn(tex(r"\text{only } \rho_1 \text{ is left}", size=84, color=WIRE).move_to([0, -1.7, 0])))

    def p_plane_8(self, t):
        self.show([], rt=.1)
        t.at("the other two pairs", FadeIn(tex(r"\hat{\mathbf L}_1 \times \hat{\mathbf L}_3 \qquad \hat{\mathbf L}_1 \times \hat{\mathbf L}_2", size=96, color=GREEN).move_to([0, 1.2, 0])))
        t.at("with pencil and paper", FadeIn(self.card(["your turn:", "pencil and paper"], (0, -1.1, 0), 6.0, 48, EST)))

    def p_plane_9(self, t):
        self.show([], rt=.1)
        t.at("f and g from the last", FadeIn(tex(r"\mathbf r_i = f_i\,\mathbf r_2 + g_i\,\mathbf v_2", size=88).move_to([0, 1.6, 0])))
        t.at("both numbers are quickly", FadeIn(tex(r"c_1 = \frac{g_3}{f_1 g_3 - f_3 g_1}", size=80, color=EST).move_to([-3.2, -.8, 0])), FadeIn(tex(r"c_3 = \frac{-g_1}{f_1 g_3 - f_3 g_1}", size=80, color=GREEN).move_to([3.2, -.8, 0])))

    def p_plane_10(self, t):
        a, b = np.array([-3.2, .2, 0]), np.array([3.2, .2, 0])
        self.show([], rt=.1)
        t.at("we need the place", FadeIn(self.block("place, velocity", a[:2], PLACE, 4.6, 1.5, 44)))
        t.at("what we're looking for", FadeIn(self.block("f and g", b[:2], EST, 4.0, 1.5, 50)), FadeIn(ok(CurvedArrow(a + [.4, .9, 0], b + [-.4, .9, 0], angle=-1.0, color=WHITE, stroke_width=8))))
        t.at("running in a circle", FadeIn(ok(CurvedArrow(b + [-.4, -.9, 0], a + [.4, -.9, 0], angle=-1.0, color=RED, stroke_width=8))))

    def p_plane_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("every orbit is flat", "every orbit is flat", PLACE), ("tied together by two numbers", tex(r"c_1 \text{ and } c_3 \text{ tie the distances together}", size=74, color=EST), EST), ("already know a bit", "but they need the orbit", RED)], 0, 1.2, 1.35, 54)

    # ============================================================ 6 - first
    def p_first_1(self, t):
        self.show([], rt=.1)
        t.at("something rough", FadeIn(T("start with something rough", 0, 1.9, 52, EST)))
        t.at("a short sum", FadeIn(tex(r"f,\ g \approx \text{a short sum}", size=92).move_to([0, .6, 0])))
        t.at("only needs one number", FadeIn(tex(r"\text{needs only } r_2", size=92, color=PLACE).move_to([0, -.7, 0])))
        t.at("your derivation", FadeIn(T("the sum for f: derivation D4", 0, -2.1, 44, GREY_A)))

    def p_first_2(self, t):
        self.show([], rt=.1)
        t.at("Rho two is A", FadeIn(MathTex(r"\rho_2", "=", "A", "+", r"\frac{\mu B}{r_2^3}", font_size=130).move_to([0, .9, 0]).set_color_by_tex(r"\rho_2", WIRE)))
        t.at("from your three looks", FadeIn(T("A and B: from your three looks", 0, -1.4, 48, GREY_A)))

    def wedge(self, r=2.2):
        o = np.array([-4.2, -2.3, 0])
        s = o + np.array([.25, 1.6, 0])
        d = np.array([np.cos(35 * D), np.sin(35 * D), 0])
        return o, s, d

    def p_first_3(self, t):
        o, s, d = self.wedge()
        self.show([FadeIn(ok(Circle(1.62, color=LAND, fill_color="#1f4e79", fill_opacity=1, stroke_width=3).move_to(o).scale(.5, about_point=o)))], rt=.3)
        o2 = o
        s = o2 + .81 * unit(np.array([.15, 1, 0]))

        def pic_(r):
            p = s + r * d
            return ok(VGroup(Line(o2, p, color=PLACE, stroke_width=8), Line(s, p, color=WIRE, stroke_width=8), Dot(p, radius=.18, color=PLACE)))
        m = pic_(2.0)
        t.at("a second line", FadeIn(ok(Line(s, s + 5.4 * d, color=GREY_B, stroke_width=4))), FadeIn(m), FadeIn(ok(Dot(s, radius=.13, color=STN))))
        t.at("If the bead moves out", self.go(m, lambda a: pic_(2.0 + 2.6 * smooth(a))), rt=1.8)
        t.at("the one distance", FadeIn(tex(r"r_2^2 = \rho_2^2 + 2\rho_2(\hat{\mathbf L}_2\cdot\mathbf R_2) + R_2^2", size=54).move_to([3.0, -1.6, 0])))

    def curves(self, both=True):
        g, P = self.graph((6900, 7500), (500, 1300), (600, 900, 1200), xname="from the Earth's centre (km)", yname="from the telescope (km)", o=(-5.3, -2.1), w=7.2, h=4.1)
        r = np.linspace(6900, 7500, 60)
        a, b = self.curve(P, r, from_plane(r), PLACE, 10), self.curve(P, r, from_wire(r), WIRE, 10)
        return g, P, a, b

    def p_first_4(self, t):
        g, P, a, b = self.curves()
        self.show([FadeIn(g)], rt=.4)
        t.at("goes down", Create(a), FadeIn(T("from the plane", 4.4, 1.0, 44, PLACE)))
        t.at("goes up", Create(b), FadeIn(T("from the wire", 4.4, 0, 44, WIRE)))

    def p_first_5(self, t):
        g, P, a, b = self.curves()
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.3)
        t.at("where the two curves cross", FadeIn(ok(Circle(.35, color=EST, stroke_width=8).move_to(P(7170.8, from_wire(7170.8))))), FadeIn(T("what does it mean?", 4.3, .6, 36, EST)))

    def p_first_6(self, t):
        g, P, a, b = self.curves()
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.2)
        t.at("both are true", FadeIn(ok(Dot(P(7170.8, from_wire(7170.8)), radius=.17, color=EST))), FadeIn(T("both are true", 4.4, 1.7, 46, EST)))
        t.at("The curves cross at", FadeIn(T("7171 km", 4.4, .4, 54, EST)))
        t.at("The truth is", FadeIn(T("truth: 7175 km", 4.4, -.6, 44, GREEN)))

    def p_first_7(self, t):
        self.show([], rt=.1)
        t.at("one equation for r two", FadeIn(tex(r"r_2^8 + k_6\, r_2^6 + k_3\, r_2^3 + k_0 = 0", size=100).move_to([0, .8, 0])))
        t.at("degree eight", FadeIn(T("degree 8", 0, -.9, 56, EST)))
        t.at("a plain number", FadeIn(T("only the powers 8, 6, 3 and 0", 0, -1.9, 44, GREY_A)))

    def p_first_8(self, t):
        g, P = self.chart((-5.6, -2.2), 7.4, 4.2, (0, 10), (0, 10), None, None, 34)
        x = np.linspace(.6, 9.6, 80)
        y1, y2 = 8.6 / (1 + .35 * x) + .6, 4.5 + 1.2 * x - .18 * x * x
        self.show([FadeIn(g), FadeIn(self.curve(P, x, y1, PLACE, 9)), FadeIn(self.curve(P, x, y2, WIRE, 9)), FadeIn(T("(sketch)", -1.0, 2.0, 30, GREY_B))], rt=.4)
        i = np.where(np.diff(np.sign(y1 - y2)))[0]
        assert len(i) >= 2
        t.at("more than one positive", *[FadeIn(ok(Circle(.32, color=EST, stroke_width=8).move_to(P(x[k], y1[k])))) for k in i], FadeIn(T("which one?", 4.2, 1.0, 52, EST)))
        t.at("What would you do", FadeIn(T("question 3 of the lesson", 4.2, 0, 32, GREY_A)))

    def p_first_9(self, t):
        self.show([], rt=.1)
        t.at("we've got r two", FadeIn(tex(r"r_2 \;\to\; c_1,\, c_3 \;\to\; \rho_1,\, \rho_2,\, \rho_3 \;\to\; \text{places} \;\to\; \mathbf v_2", size=62).move_to([0, 1.4, 0])))
        t.at("four point three kilometres", FadeIn(T(f"off by {MISS} km", 0, -.2, 64, EST)))
        t.at("from three pictures", FadeIn(T("from three pictures, no distance measured", 0, -1.6, 44, GREY_A)))

    # ============================================================ 7 - again
    RING = (("f and g", 90, EST), ("c one, c three", 0, GREEN), ("distances", -90, WIRE), ("place, velocity", 180, PLACE))

    def ring(self, upto=4, close=False):
        o = np.array([0, -.35, 0])
        at = {90: o + [0, 1.9, 0], 0: o + [4.2, 0, 0], -90: o + [0, -1.9, 0], 180: o + [-4.2, 0, 0]}
        names = ("exact f, g", tex(r"c_1,\ c_3", size=64, color=GREEN), "distances", "place, velocity")
        g = []
        for (n, a, c), s in zip(self.RING, names):
            m = VGroup(RoundedRectangle(width=3.9, height=1.1, corner_radius=.2, color=c, stroke_width=6, fill_color="#111a2b", fill_opacity=1), T(s, 0, 0, 38, c) if isinstance(s, str) else s.copy().move_to(ORIGIN))
            g.append(ok(m.move_to(at[a])))
        arr = [ok(arrow2(a, b, WHITE, sw=8, tip=.28)) for a, b in ((o + [2.1, 1.6, 0], o + [3.6, .75, 0]), (o + [3.6, -.75, 0], o + [2.1, -1.6, 0]), (o + [-2.1, -1.6, 0], o + [-3.6, -.75, 0]), (o + [-3.6, .75, 0], o + [-2.1, 1.6, 0]))]
        return g, arr

    def p_again_1(self, t):
        self.show([], rt=.1)
        t.at("From the short sums", FadeIn(T("the short sums were rough", 0, 1.7, 50, RED)))
        t.at("a place and a velocity", FadeIn(self.block("place, velocity", (-3.4, -.4), PLACE, 4.6, 1.5, 44)))
        t.at("without the short sums", FadeIn(arrow2([-.9, -.4, 0], [.9, -.4, 0], WHITE, sw=9, tip=.3)), FadeIn(self.block("exact f and g", (3.4, -.4), EST, 4.6, 1.5, 48)))

    def p_again_2(self, t):
        g, a = self.ring()
        self.show([FadeIn(g[0])], rt=.2)
        t.at("a better c one", FadeIn(a[0]), FadeIn(g[1]))
        t.at("better distances", FadeIn(a[1]), FadeIn(g[2]))
        t.at("a better place", FadeIn(a[2]), FadeIn(g[3]))
        t.at("around once more", FadeIn(a[3]))
        t.at("don't change any more", FadeIn(T("until nothing", 0, 0, 38)), FadeIn(T("changes", 0, -.55, 38)))

    def swing(self):
        g, P = self.graph((-.4, 7.6), (872.5, 881.5), (874, 877, 880), xname="round", yname="middle distance (km)", o=(-5.2, -2.2), w=7.0, h=4.2)
        return g, P

    def p_again_3(self, t):
        g, P = self.swing()
        self.show([FadeIn(g)], rt=.4)
        for i, cue in enumerate(("eight hundred and seventy four", "eight hundred and eighty point", "eight hundred and seventy eight point one", "eight hundred and seventy eight point nine")):
            t.at(cue, FadeIn(Dot(P(i, RHO[i]), radius=.16, color=WIRE)), FadeIn(self.mono(f"{RHO[i]:.1f}", 4.4, 1.8 - .85 * i, 52, WIRE)))
        t.at("What do you notice", FadeIn(T("?", 4.4, -2.0, 80, EST)))

    def p_again_4(self, t):
        g, P = self.swing()
        self.show([FadeIn(g), FadeIn(DashedLine(P(-.4, 878.67), P(7.6, 878.67), color=GREEN, stroke_width=6))], rt=.2)
        t.at("too small, then", *[FadeIn(ok(Dot(P(i, r), radius=.14, color=WIRE))) for i, r in enumerate(RHO)], Create(ok(self.curve(P, range(8), RHO, WIRE, 5))), rt=1.4)
        t.at("about one third", FadeIn(T("error: about 1/3", 4.3, 1.2, 42)), FadeIn(T("each round", 4.3, .6, 42)))
        t.at("nineteen rounds", FadeIn(T(f"{ROUNDS} rounds:", 4.3, -.6, 46, GREEN)), FadeIn(T("error below 1 mm", 4.2, -1.3, 38, GREEN)))

    def p_again_5(self, t):
        self.show([], rt=.1)
        t.at("no errors at all", FadeIn(T("my example: a perfect telescope", 0, 1.7, 48, GREY_A)))
        t.at("only removes the error", FadeIn(T("removed: error of the short sums", 0, .2, 48, GREEN)))
        t.at("the errors in your pictures", FadeIn(T("not removed: errors of the telescope", 0, -1.2, 48, RED)))

    def p_again_6(self, t):
        g, P = self.chart((-5.8, -2.0), 6.6, 4.0, (-.4, 9.4), (0, 10), None, None, 34)
        y = [3.2, 7.4, 2.4, 7.9, 2.2, 8.0, 2.2, 8.0, 2.2, 8.0]
        self.show([FadeIn(g), FadeIn(T("(sketch)", -5.0, 2.3, 30, GREY_B))], rt=.3)
        t.at("jump between two values", *[FadeIn(ok(Dot(P(i, q), radius=.13, color=RED))) for i, q in enumerate(y)], Create(ok(self.curve(P, range(10), y, RED, 5))), rt=1.4)
        t.at("count the rounds", FadeIn(T("1 · limit the rounds", 3.9, 1.5, 38)))
        t.at("Print the distances", FadeIn(T("2 · print the distances", 3.9, .5, 38)))
        t.at("calm them down", FadeIn(T("3 · calm them down", 3.9, -.5, 38)))
        t.at("your notebook", FadeIn(T("notebook", 4.0, -1.8, 46, EST)))

    def p_again_7(self, t):
        self.show([], rt=.1)
        t.at("less than about sixty", FadeIn(T("less than 60° apart: works", 0, 1.4, 52)))
        t.at("with ten degrees or less", FadeIn(T("10° or less: works very well", 0, .1, 52, GREEN)))
        t.at("it's seven degrees", FadeIn(T("our example: 7°", 0, -1.4, 46, GREY_A)))

    def p_again_8(self, t):
        g, f = self.valley()
        self.show([FadeIn(g)], rt=.3)
        t.at("seldom gives you", FadeIn(T("seldom exact", -2.6, 1.9, 48, GREY_A)))
        t.at("a good start", FadeIn(T("but a good start", 2.8, 1.9, 48, GREEN)), FadeIn(ok(Dot(f(.7) + [0, .2, 0], radius=.2, color=EST))))

    # ============================================================ 8 - which
    def tree(self, marks=()):
        b = [self.block("places", (-3.2, .7), PLACE, 3.6, 1.1, 46), self.block("directions", (4.0, .7), WIRE, 3.6, 1.1, 46), self.block("close", (-5.0, -.95), GREY_A, 2.6, 1.0, 42), self.block("far apart", (-1.6, -.95), GREY_A, 2.9, 1.0, 42)]
        a = [Line([0, 1.7, 0], [-3.0, 1.3, 0], color=WHITE, stroke_width=6), Line([0, 1.7, 0], [3.8, 1.3, 0], color=WHITE, stroke_width=6), Line([-3.4, .15, 0], [-4.8, -.4, 0], color=WHITE, stroke_width=6), Line([-3.0, .15, 0], [-1.8, -.4, 0], color=WHITE, stroke_width=6)]
        e = [T("Herrick-Gibbs", -5.0, -2.1, 38, EST), T("Gibbs", -1.6, -2.1, 38, EST), T("Gauss", 4.0, -.6, 46, EST)]
        return b, a, e

    def p_which_1(self, t):
        b, a, e = self.tree()
        self.show([FadeIn(T("what did you measure?", 0, 2.1, 44))], rt=.4)
        t.at("Places, or only", *[FadeIn(q) for q in (a[0], a[1], b[0], b[1])])
        t.at("With directions, you", FadeIn(e[2]))
        t.at("How far are they apart", *[FadeIn(q) for q in (a[2], a[3], b[2], b[3])])

    def p_which_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("within ten seconds", "A · radar: 3 places in 10 s", PLACE), ("forty degrees", "B · radar network: 40° apart", PLACE), ("taken three pictures", "C · telescope: 3 pictures", WIRE)], 0, 1.2, 1.35, 52)

    def p_which_3(self, t):
        self.show([], rt=.1)
        self.rows(t, [("less than one degree", "A · Herrick-Gibbs, with the times", EST), ("you don't even need", "B · Gibbs, no clock", EST), ("only has directions", "C · Gauss", EST)], 0, 1.2, 1.35, 54)

    def p_which_4(self, t):
        self.show([], rt=.1)
        t.at("A place and a velocity", FadeIn(MathTex(r"\mathbf r_2,", r"\ \mathbf v_2", font_size=150).move_to([0, 1.0, 0]).set_color_by_tex(r"\mathbf r_2,", PLACE)))
        t.at("a first orbit", FadeIn(T("6 numbers: a first orbit", 0, -1.2, 56, EST)))

    # ============================================================ recap
    def p_recap_1(self, t):
        g, f = self.valley()
        self.show([FadeIn(g)], rt=.4)
        t.at("in the wrong valley", FadeIn(ok(Dot(f(-.96) + [0, .2, 0], radius=.2, color=RED))))
        t.at("initial orbit determination", FadeIn(ok(Dot(f(.7) + [0, .2, 0], radius=.2, color=EST))), FadeIn(T("initial orbit determination", 0, 2.0, 50, EST)))

    def p_recap_2(self, t):
        self.show([], rt=.1)
        self.rows(t, [("take Gibbs", "far apart: Gibbs", EST), ("gravity is your clock", "gravity is the clock", GREY_A), ("take Herrick", "close: Herrick-Gibbs", EST), ("repairs the bend", "way / time, and gravity", GREY_A)], 0, 1.5, 1.15, 52)

    def p_recap_3(self, t):
        self.show([FadeIn(self.scope(()))], rt=.4)
        t.at("three wires", *[FadeIn(ok(self.wire(i))) for i in range(3)], FadeIn(T("three wires", 3.7, 1.5, 46, WIRE)))
        t.at("ties the three beads", *[FadeIn(ok(Dot(self.sa(i), radius=.18, color=PLACE))) for i in range(3)], FadeIn(T("one plane", 3.7, .6, 46, PLACE)))
        t.at("a rough answer", FadeIn(T("a rough answer", 3.7, -.3, 46)))
        t.at("again and again", FadeIn(T("then again and again", 3.6, -1.2, 42, EST)))

    def p_recap_4(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["notebook", "the arrow L", "Gibbs, Herrick-Gibbs", "Gauss"], (-3.4, 0, 0), 5.6, 42, EST)))
        t.at("On paper", FadeIn(self.card(["paper", "D4: short sum for f", "the three dot products"], (3.4, 0, 0), 5.8, 40, GREEN)))

    def p_recap_5(self, t):
        rng = np.random.default_rng(9)
        o = np.array([-3.0, -3.0, 0])
        a = np.linspace(33, 147, 170)
        s = VGroup(*[Dot(o + (4.0 + e) * np.array([np.cos(q * D), np.sin(q * D), 0]), radius=.045, color=CLOUD) for q, e in zip(a, rng.normal(0, .25, 170))])
        self.show([], rt=.1)
        t.at("a first orbit", FadeIn(ok(Arc(3.55, 20 * D, 140 * D, color=RED, stroke_width=7, arc_center=o + [.25, 0, 0]))), FadeIn(T("first orbit", 3.9, -1.6, 44, RED)))
        t.at("hundreds of measurements", FadeIn(ok(s)), FadeIn(T("hundreds of measurements", 3.7, 1.9, 34, CLOUD)))
        t.at("one very good orbit", FadeIn(T("one very good orbit?", 3.9, .3, 40, EST)))
