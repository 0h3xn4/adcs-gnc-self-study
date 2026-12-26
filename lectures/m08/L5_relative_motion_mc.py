"""m08.L5 - Relative motion and Monte Carlo: the pictures.

The words are in L5_relative_motion_mc.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here or in gnclab-sources, and asserted.

Examiner rule: not the solution x(t) and no row of Phi (D7), not the condition that removes the drift (D8), no drift for a
given height (drill), no sideways solution (drill), not the covariance of the burn error and no size of it (drill), no
standard error of a failure probability and no number of runs for zero failures (drills). No answer to the three questions
at the end of the lesson beyond what the lesson says itself. This file holds no implementation of the course functions: the
paths come from Hill's equations, integrated step by step, and the burns and the cloud stand here as results.
Sources: L5_relative_motion_mc.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *
from gnclab.lecture_orbits import MU, RE, sat

CHIEF, DEP, UPC, INC_, CRS, PUSH = "#7fc4ff", EST, "#ff9e64", GREEN, "#c792ea", "#f78fb3"
EARTH_, FAR_ = "#1f4f8f", GREY_B
D = PI / 180

NM = np.sqrt(MU / (RE + 400) ** 3)                                                         # rad/s
PER = TAU / NM
assert f"{PER / 60:.0f}" == "93" and round(RE + 400) == 6778
assert f"{1000 * NM:.2f}" == "1.13" and f"{3 * NM ** 2 * 1e6:.1f}" == "3.8"                # m/s at 1 km, mm/s^2 1 km above


def hill(x, y, vx, vy, T, n=400):
    """The motion in the plane (km, m/s, s): Hill's equations in n small steps. Returns y, x in km."""
    q, h, out = np.array([x, y, vx / 1000, vy / 1000], float), T / n, []
    f = lambda s: np.array([s[2], s[3], 3 * NM ** 2 * s[0] + 2 * NM * s[3], -2 * NM * s[2]])  # noqa: E731
    for _ in range(n + 1):
        out.append((q[1], q[0]))
        a = f(q)
        b = f(q + h / 2 * a)
        c = f(q + h / 2 * b)
        q = q + h / 6 * (a + 2 * b + 2 * c + f(q + h * c))
    return np.array(out)


CHASE = hill(0, -3, 0, 1, PER)                                                              # 1 m/s towards the chief
_i = int(np.argmax(CHASE[:, 0]))
assert round(1000 * (CHASE[_i, 0] + 3), -1) == 420 and f"{_i * PER / 400 / 60:.1f}" in ("10.6", "10.4")
assert f"{CHASE[-1, 0]:.1f}" == "-19.7" and abs(CHASE[-1, 1]) < 1e-3
CATCH = hill(0, -3, 0, -.18, PER)
assert abs(CATCH[-1, 0]) < .01 and -.65 < CATCH[:, 1].min() < -.6
LOST = hill(.25, 0, 0, 0, 2.5 * PER, 900)
LOOP = hill(0, 1, NM * 500, 0, PER)
assert abs(np.ptp(LOOP[:, 0]) - 2) < .001 and abs(np.ptp(LOOP[:, 1]) - 1) < .001
FALL = hill(-.3, 0, 0, 0, .28 * PER)                                                        # let go below the chief
# results of the two burns and of the 2000 flights, computed in gnclab-sources (verification/m08/lectures_v7_check.py)
BURN = (-1.366, .348)                                                                       # m/s, radial and in track
TOF = .35 * PER
SHOT = hill(0, -3, *BURN, TOF)
assert f"{TOF / 60:.0f}" == "32" and np.hypot(SHOT[-1, 0] + .2, SHOT[-1, 1]) < .002 and -.75 < SHOT[:, 1].min() < -.72
assert f"{np.hypot(*BURN):.2f}" == "1.41"
COV = np.array([[5066.4, -1565.4], [-1565.4, 1269.4]])                                        # m^2, in track and radial
assert [f"{s:.0f}" for s in np.sqrt(np.diag(COV))] == ["71", "36"]
HITS, GAMES = 6, 2000
ROOMS = (70, 66, 72, 69, 71, 58)
CLOSE_ = 1 - np.prod(1 - np.arange(30) / 365)
assert f"{100 * CLOSE_:.0f}" == "71" and f"{100 * .98 ** 150:.0f}" == "5"
SCAT = (4.4, 2.2, 1.1)


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "ride.8": "it moves, and it stands still",
        "push.4": "the second hand",
        "dance.1": "a solution on paper",
        "dance.12": "as long as the equations are true",
        "miss.1": "a real engine is never exact",
        "runs.1": "are 2,000 runs enough?",
        "runs.9": "zero failures",
        "runs.10": "the dice of a computer",
    }

    # ============================================================ shared pictures
    def ric(self, o, k):
        """In track to the right, radial up. o: the chief on the screen, k: units per km. Returns (y, x) km -> point."""
        o = np.array([o[0], o[1], 0.0])
        return lambda y, x=0.0: o + k * np.array([y, x, 0])

    def way(self, P, path, color=DEP, sw=8, a=1.0):
        n = max(2, int(a * (len(path) - 1)) + 1)
        return ok(VMobject(color=color, stroke_width=sw).set_points_as_corners([P(*q) for q in path[:n]]))

    def rider(self, P, path, k=1.5):
        """The deputy with its trail: a function of the share 0..1."""
        def f(a):
            i = int(a * (len(path) - 1))
            return ok(VGroup(self.way(P, path, DEP, 7, a), sat(P(*path[i]), k)))
        return f

    def compass(self, at=(-5.7, 1.0), k=1.0, names=True):
        a = np.array([at[0], at[1], 0.0])
        g = VGroup(arrow2(a, a + [0, 1.0 * k, 0], UPC, sw=8, tip=.24), arrow2(a, a + [1.0 * k, 0, 0], INC_, sw=8, tip=.24))
        if names:
            g.add(T("R", a[0], a[1] + 1.0 * k + .3, 36, UPC), T("I", a[0] + 1.0 * k + .25, a[1], 36, INC_))
        return ok(g)

    def line(self, P, y0, y1):
        """The circle of the chief: a straight line in this frame."""
        return ok(DashedLine(P(y0), P(y1), color=GREY_D, stroke_width=4))

    def earth_down(self, x=5.4, y=-1.9):
        return ok(VGroup(arrow2([x, y + .55, 0], [x, y - .25, 0], GREY_B, sw=6, tip=.2), T("Earth", x, y - .6, 32, GREY_B)))

    def pair(self, o, R, a0, a1, names=True):
        """Two satellites on one circle around the Earth."""
        o = pic(o)
        f = lambda a, r=R: o + r * np.array([np.cos(a * D), np.sin(a * D), 0])  # noqa: E731
        g = VGroup(self.globe(o[:2], R * .74), ok(Circle(R, color=FAR_, stroke_width=4).move_to(o)), ok(sat(f(a0), 1.4, (a0 - 90) * D)), ok(sat(f(a1), 1.4, (a1 - 90) * D)))
        return g, f

    def die(self, x, y, n=5, k=1.0):
        p = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}[n]
        return ok(VGroup(RoundedRectangle(width=k, height=k, corner_radius=.15 * k, color=WHITE, fill_color=WHITE, fill_opacity=1), *[Dot([.26 * k * a, .26 * k * b, 0], radius=.085 * k, color="#111a2b") for a, b in p]).move_to([x, y, 0]))

    # ============================================================ opening
    def stage(self, at, k=1.0):
        """The empty upper stage."""
        return ok(VGroup(Rectangle(width=1.5 * k, height=.55 * k, color=WHITE, fill_color="#8a93a6", fill_opacity=1, stroke_width=3), Polygon([.75 * k, .12 * k, 0], [1.05 * k, .27 * k, 0], [1.05 * k, -.27 * k, 0], [.75 * k, -.12 * k, 0], color=WHITE, fill_color="#5b6478", fill_opacity=1, stroke_width=3)).move_to(pic(at)))

    def capsule(self, at, k=1.0):
        a = Polygon([-.75, .45, 0], [-.75, -.45, 0], [.35, -.2, 0], [.75, -.08, 0], [.75, .08, 0], [.35, .2, 0], color=WHITE, fill_color="#c9ced8", fill_opacity=1, stroke_width=3)
        return ok(a.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_open_1(self, t):
        self.show([FadeIn(ok(Arc(9, 62 * D, 56 * D, color=EARTH_, stroke_width=12, arc_center=[0, -11.2, 0])))], rt=.4)
        t.at("in the spacecraft Gemini Four", FadeIn(self.capsule((2.2, .6), 1.2)), FadeIn(T("Gemini IV, June 1965", 2.2, 1.8, 44)))
        t.at("the empty upper stage", FadeIn(self.stage((-3.4, .6), 1.2)), FadeIn(T("upper stage", -3.4, 1.6, 40, GREY_A)))
        t.at("a hundred metres away", FadeIn(ok(DoubleArrow([-1.9, .6, 0], [1.2, .6, 0], color=EST, buff=0, stroke_width=6, tip_length=.25))), FadeIn(T("about 100 m", -.4, 0, 40, EST)))

    def p_open_2(self, t):
        c = self.capsule((-4.6, .8), 1.2)
        s = self.stage((-1.0, .8), 1.2)
        self.show([FadeIn(c), FadeIn(s)], rt=.4)
        t.at("thrusts towards it", FadeIn(ok(arrow2([-3.5, .8, 0], [-2.2, .8, 0], RED, sw=10, tip=.3))))
        t.at("move away, and down", self.go(s, lambda a: self.stage((-1.0 + 3.6 * a, .8 - 1.9 * a), 1.2)), rt=1.8)
        t.at("some kilometres away", FadeIn(T("3 to 5 km away", 3.3, 1.7, 48, RED)))

    def p_open_3(self, t):
        self.show([], rt=.1)
        t.at("nearly half of their propellant", FadeIn(self.bar(-4.4, -1.9, 3.2, GREY_D, None, None, 1.6, 40)), FadeIn(T("propellant", -4.4, -2.35, 40)), FadeIn(ok(Rectangle(width=1.6, height=1.7, stroke_width=0, fill_color=EST, fill_opacity=.9).move_to([-4.4, -1.9, 0], aligned_edge=DOWN))))
        t.at("orbital mechanics behind it", FadeIn(T("orbital mechanics:", 2.2, 1.2, 50)), FadeIn(T("not understood yet", 2.2, .4, 50, RED)))
        t.at("Apollo needed exactly this", FadeIn(T("Apollo needed it", 2.2, -1.2, 50, GREEN)))

    def p_open_4(self, t):
        self.show([FadeIn(self.capsule((-4.6, .2), 1.2)), FadeIn(self.stage((4.2, .2), 1.2))], rt=.4)
        t.at("You point at it", FadeIn(ok(DashedLine([-3.4, .2, 0], [3.0, .2, 0], color=EST, stroke_width=7))))
        t.at("Why does this simple rule", FadeIn(T("why does it fail?", 0, -1.6, 60, RED)))

    def p_open_5(self, t):
        self.goals(t, ["One satellite, seen from another", "The forces there, and why the chase failed", "Aiming with two burns", "What small engine errors do", "Thousands of simulated flights"],
                   ["the way of one satellite", "which forces you feel", "aim with two burns", "what small errors", "thousands of simulated"], "After this lecture", 42, .42)

    # ============================================================ 1 - ride
    def p_ride_1(self, t):
        g, f = self.pair((-3.2, -.4), 2.2, 75, 105)
        self.show([FadeIn(g[0]), FadeIn(g[1])], rt=.4)
        t.at("The one that we want to visit", FadeIn(g[2]), FadeIn(T("chief: is visited", 3.4, 1.2, 46, CHIEF)), FadeIn(ok(Circle(.42, color=CHIEF, stroke_width=6).move_to(f(75)))))
        t.at("The one that comes to visit", FadeIn(g[3]), FadeIn(T("deputy: comes", 3.4, .1, 46, DEP)), FadeIn(ok(Circle(.42, color=DEP, stroke_width=6).move_to(f(105)))))

    def p_ride_2(self, t):
        self.show([FadeIn(self.globe((-5.0, -.4), 1.4))], rt=.4)
        t.at("six thousand seven hundred and seventy eight", FadeIn(ok(arrow2([-5.0, -.4, 0], [-.6, .6, 0], CHIEF, sw=8, tip=.26))), FadeIn(T("6778 km", 1.3, .6, 50, CHIEF)))
        t.at("six thousand seven hundred and seventy nine", FadeIn(ok(arrow2([-5.0, -.4, 0], [-.6, 1.0, 0], DEP, sw=8, tip=.26))), FadeIn(T("6779 km", 1.3, 1.4, 50, DEP)))
        t.at("the small difference", FadeIn(T("wanted: 1 km, and where", 2.4, -1.4, 50, EST)))

    def p_ride_3(self, t):
        o = np.array([-3.2, -4.2, 0])
        a = 72 * D
        p = o + 4.6 * np.array([np.cos(a), np.sin(a), 0])
        r = np.array([np.cos(a), np.sin(a), 0])
        s = np.array([np.sin(a), -np.cos(a), 0])                                            # the flight goes to the right
        self.show([FadeIn(ok(Arc(3.3, 40 * D, 100 * D, color=EARTH_, stroke_width=10, arc_center=o))), FadeIn(ok(DashedVMobject(Arc(4.6, 40 * D, 90 * D, color=FAR_, stroke_width=5, arc_center=o), 30))), FadeIn(ok(sat(p, 1.8, a - PI / 2)))], rt=.4)
        t.at("points away from the Earth", FadeIn(ok(arrow2(p, p + 1.5 * r, UPC, sw=10, tip=.3))), FadeIn(T("R · radial", 3.6, 1.6, 48, UPC)))
        t.at("perpendicular to the plane", FadeIn(ok(VGroup(Circle(.2, color=CRS, stroke_width=6), Line([-.13, -.13, 0], [.13, .13, 0], color=CRS, stroke_width=6), Line([-.13, .13, 0], [.13, -.13, 0], color=CRS, stroke_width=6)).move_to(p + [-.55, -.35, 0]))), FadeIn(T("C · cross track", 3.6, -.4, 48, CRS)))
        t.at("completes the set", FadeIn(ok(arrow2(p, p + 1.5 * s, INC_, sw=10, tip=.3))), FadeIn(T("I · in track", 3.6, .6, 48, INC_)))

    def p_ride_4(self, t):
        P = self.ric((-2.6, -.5), 1)
        self.show([], rt=.1)
        t.at("Radial, in track", FadeIn(ok(sat(P(0), 2.2))), FadeIn(ok(VGroup(arrow2(P(0), P(0, 1.9), UPC, sw=10, tip=.3), arrow2(P(0), P(2.6), INC_, sw=10, tip=.3)))))
        t.at("x in the radial", FadeIn(ok(T("x: radial, up", -2.6, 1.8, 42, UPC))))
        t.at("y in track", FadeIn(ok(T("y: in track, flight", 2.6, -.5, 42, INC_))))
        t.at("z cross track", FadeIn(T("z: into the screen", 2.6, -1.4, 42, CRS)))
        t.at("away from the Earth", FadeIn(self.earth_down(-2.6, -1.8)))

    def p_ride_5(self, t):
        a, b = self.ric((-4.6, -.1), 1), self.ric((2.2, 1.1), 1)
        self.show([FadeIn(self.compass((-4.6, -.6), 1.5)), FadeIn(T("this course", -3.9, 2.1, 42))], rt=.4)
        t.at("For the Space Shuttle", FadeIn(T("Space Shuttle", 2.9, 2.1, 42)), FadeIn(ok(VGroup(arrow2(b(0), b(0, -1.5), RED, sw=8, tip=.24), arrow2(b(0), b(1.5), INC_, sw=8, tip=.24), T("down", 2.2, -.8, 36, RED)))))
        t.at("always write down your axes", FadeIn(T("always write down your axes", 0, -2.0, 50, EST)))

    def p_ride_6(self, t):
        g, f = self.pair((-3.2, -.4), 2.2, 75, 100)
        self.show([FadeIn(g[0]), FadeIn(g[1])], rt=.3)
        t.at("on the same circle", FadeIn(g[2]), FadeIn(g[3]))
        t.at("with the same speed", FadeIn(T("1 km apart, same speed", 3.5, 1.0, 38)))
        t.at("Does it move", FadeIn(T("does it move?", 3.4, -.4, 54, EST)))

    def p_ride_7(self, t):
        g, f = self.pair((-3.2, -.4), 2.2, 60, 105)
        self.show([FadeIn(g)], rt=.2)
        t.at("It just stands there", FadeIn(T("seen from the chief: 0", 3.5, 1.5, 42, GREEN)))
        v = [f(q) + 1.4 * np.array([np.sin(q * D), -np.cos(q * D), 0]) for q in (60, 105)]
        t.at("subtract the two velocities", *[FadeIn(ok(arrow2(f(q), b, INC_, sw=8, tip=.24))) for q, b in zip((60, 105), v)])
        t.at("one point one three", FadeIn(T("from outside: 1.13 m/s", 3.5, .4, 42, RED)), FadeIn(T("(angle exaggerated)", 3.5, -2.6, 30, GREY_B)))

    def carousel(self, a):
        o = np.array([-3.2, -.3, 0])
        f = lambda q, r=1.7: o + r * np.array([np.cos(q), .45 * np.sin(q), 0])  # noqa: E731
        g = VGroup(Ellipse(width=4.6, height=2.1, color=GREY_B, fill_color="#2a3448", fill_opacity=1, stroke_width=5).move_to(o), Line(o, f(a), color=GREY_D, stroke_width=4), Line(o, f(a + .9), color=GREY_D, stroke_width=4))
        for q, c in ((a, CHIEF), (a + .9, DEP)):
            g.add(Dot(f(q), radius=.2, color=c))
        return ok(g)

    def p_ride_8(self, t):
        self.show([], rt=.1)
        g = self.carousel(-1.0)
        t.at("Both are right", FadeIn(g))
        t.at("something that turns", self.go(g, lambda a: self.carousel(-1.0 + 3.5 * a)), rt=3.0)
        t.at("stands still for you", FadeIn(T("for you: it stands", 3.6, .9, 46, GREEN)))
        t.at("on the grass", FadeIn(T("from the grass: it moves", 3.5, -.2, 36, RED)), FadeIn(ok(Dot([-3.2, -2.2, 0], radius=.2, color=WHITE))))

    def vel(self, y=.9, size=96):
        m = MathTex(r"\dot{\boldsymbol\rho}_{RIC}", "=", r"\dot{\boldsymbol\rho}_N", "-", r"\boldsymbol\omega\times\boldsymbol\rho", font_size=size).move_to([0, y, 0])
        m[0].set_color(GREEN), m[4].set_color(PUSH)
        return m

    def p_ride_9(self, t):
        m = self.vel()
        self.show([], rt=.1)
        t.at("in the turning frame", FadeIn(m[0]))
        t.at("seen from outside", FadeIn(m[1:3]))
        t.at("minus omega cross rho", FadeIn(m[3:]))
        t.at("how fast the frame turns", FadeIn(tex(r"\boldsymbol\omega = \mathbf h_c / r_c^2", size=72, color=PUSH).move_to([-3.2, -1.0, 0])))
        t.at("from the chief to the deputy", FadeIn(tex(r"\boldsymbol\rho = \mathbf r_d - \mathbf r_c", size=72).move_to([3.2, -1.0, 0])))

    def p_ride_10(self, t):
        self.show([FadeIn(self.vel(1.8, 72))], rt=.3)
        t.at("cancels exactly", FadeIn(tex(r"0 = 1.13 - 1.13\ \text{m/s}", size=84, color=GREEN).move_to([0, .5, 0])))
        t.at("one metre per second of nonsense", FadeIn(T("forgotten: 1 m/s wrong per km", 0, -.8, 50, RED)))
        t.at("the most common mistake", FadeIn(T("the most common mistake", 0, -1.9, 44, GREY_A)))

    def p_ride_11(self, t):
        self.show([FadeIn(ok(sat([-4.0, -.9, 0], 2.2)))], rt=.3)
        t.at("Up is radial", FadeIn(ok(VGroup(arrow2([-4.0, -.9, 0], [-4.0, .9, 0], UPC, sw=10, tip=.3), T("radial", -4.0, 1.25, 42, UPC)))))
        t.at("right is in track", FadeIn(ok(VGroup(arrow2([-4.0, -.9, 0], [-1.9, -.9, 0], INC_, sw=10, tip=.3), T("in track", -.6, -.9, 42, INC_)))))
        t.at("subtract omega cross rho", FadeIn(tex(r"-\ \boldsymbol\omega\times\boldsymbol\rho", size=110, color=PUSH).move_to([3.4, .5, 0])))

    # ============================================================ 2 - push
    def p_push_1(self, t):
        P = self.ric((-3.0, -.2), 1)
        self.show([FadeIn(self.compass()), FadeIn(ok(sat(P(0), 1.8))), FadeIn(T("chief", -3.0, -.8, 36, CHIEF))], rt=.4)
        t.at("we let the deputy go", FadeIn(ok(sat(P(3.2, 1.2), 1.8))), FadeIn(T("deputy", .2, 1.6, 36, DEP)))
        t.at("three hands", FadeIn(T("three hands", 4.2, 0, 56, PUSH)))

    def p_push_2(self, t):
        P = self.ric((-3.0, -.2), 1)
        self.show([FadeIn(self.compass((-6.0, 1.0))), FadeIn(ok(sat(P(0), 1.6))), FadeIn(self.line(P, -2.2, 3.2))], rt=.3)
        t.at("you get pushed up", *[FadeIn(ok(arrow2(P(x, 1.0), P(x, 1.9), PUSH, sw=10, tip=.28))) for x in (-1, 0, 1, 2)])
        t.at("you get pulled down", *[FadeIn(ok(arrow2(P(x, -1.0), P(x, -1.9), PUSH, sw=10, tip=.28))) for x in (-1, 0, 1, 2)])
        t.at("three n squared", FadeIn(tex(r"3n^2x", size=120, color=PUSH).move_to([4.0, .3, 0])), FadeIn(T("hand 1", 4.0, 1.5, 44)))

    def p_push_3(self, t):
        self.show([], rt=.1)
        t.at("how fast the chief goes", FadeIn(tex(r"n = \frac{2\pi}{\text{one round}}", size=100).move_to([-3.0, .9, 0])))
        t.at("ninety three minutes", FadeIn(T("400 km high:", 3.6, 1.4, 44, GREY_A)), FadeIn(T("93 min", 3.6, .6, 56)))
        t.at("about four millimetres", FadeIn(T("1 km above: 0.004 m/s²", 0, -1.5, 54, PUSH)))

    def p_push_4(self, t):
        a, b = np.array([-4.8, -.5, 0]), np.array([-1.3, -1.4, 0])
        self.show([], rt=.1)
        t.at("Coriolis term", FadeIn(T("hand 2: Coriolis", 3.8, 1.5, 44)))
        t.at("If you fly forward", FadeIn(ok(sat(a, 1.6))), FadeIn(ok(arrow2(a, a + [1.9, 0, 0], INC_, sw=10, tip=.28))))
        t.at("it pushes you up", FadeIn(ok(arrow2(a, a + [0, 1.7, 0], PUSH, sw=12, tip=.3))), FadeIn(ok(T("forward: up", -4.2, 1.7, 40, PUSH))))
        t.at("if you fly up", FadeIn(ok(sat(b, 1.6))), FadeIn(ok(arrow2(b, b + [0, 1.9, 0], INC_, sw=10, tip=.28))))
        t.at("pushes you backwards", FadeIn(ok(arrow2(b, b + [-1.7, 0, 0], PUSH, sw=12, tip=.3))), FadeIn(ok(T("up: back", -1.6, -2.1, 40, PUSH))))
        t.at("across your way", FadeIn(T("always across", 3.8, .2, 50, PUSH)))

    def p_push_5(self, t):
        o = np.array([-2.8, -.2, 0])
        self.show([FadeIn(ok(Line(o + [0, -2.2, 0], o + [0, 2.2, 0], color=FAR_, stroke_width=6))), FadeIn(ok(T("plane of the orbit", -2.8, -2.75, 36, GREY_B)))], rt=.4)
        f = lambda a: ok(VGroup(DashedLine(o, o + [2.0 * np.cos(TAU * a) + .001, 0, 0], color=PUSH, stroke_width=5), sat(o + [2.0 * np.cos(TAU * a), 0, 0], 1.7)))  # noqa: E731
        g = f(0)
        t.at("out of the plane", FadeIn(g))
        t.at("like a spring", FadeIn(T("hand 3: a spring", 3.8, 1.2, 44, PUSH)))
        t.at("swing left and right", self.go(g, f), rt=3.2)
        t.at("nothing to do with the rest", FadeIn(T("apart from the rest", 3.8, .2, 40, GREY_A)))

    def hillq(self, y=0.3):
        r = [MathTex(r"\ddot x", "-", "3n^2x", "-", r"2n\dot y", "= 0", font_size=72), MathTex(r"\ddot y", "+", r"2n\dot x", "= 0", font_size=72), MathTex(r"\ddot z", "+", "n^2z", "= 0", font_size=72)]
        for i, m in enumerate(r):
            m.move_to([-5.6, y + 1.0 - 1.2 * i, 0], aligned_edge=LEFT)
        return r

    def p_push_6(self, t):
        r = self.hillq()
        self.show([], rt=.1)
        t.at("Clohessy and Wiltshire", *[FadeIn(m) for m in r], FadeIn(T("Clohessy-Wiltshire, or Hill", 0, 2.25, 42, GREY_A)))
        t.at("the push up and down", r[0][2].animate.set_color(UPC), FadeIn(T("1 · up and down", 4.0, 1.3, 40, UPC)))
        t.at("the two sideways pushes", r[0][4].animate.set_color(PUSH), r[1][2].animate.set_color(PUSH), FadeIn(T("2 · Coriolis", 4.0, .1, 40, PUSH)))
        t.at("here's the spring", r[2][2].animate.set_color(CRS), FadeIn(T("3 · spring", 4.0, -1.1, 40, CRS)))

    CO, CK = (4.6, -1.2), .53

    def chase0(self):
        P = self.ric(self.CO, self.CK)
        return P, [self.line(P, -20.4, 2.6), ok(sat(P(0), 1.4)), ok(T("chief", self.CO[0], self.CO[1] - .5, 34, CHIEF))]

    def p_push_7(self, t):
        P = self.ric((3.2, -.5), 1.9)
        self.show([FadeIn(self.line(P, -4.8, 1.5)), FadeIn(ok(sat(P(0), 1.8))), FadeIn(T("chief", 3.2, -1.1, 36, CHIEF))], rt=.3)
        t.at("three kilometres behind", FadeIn(ok(sat(P(-3), 1.8))), FadeIn(ok(DoubleArrow(P(-3, -.65), P(0, -.65), color=GREY_A, buff=0, stroke_width=5, tip_length=.22))), FadeIn(T("3 km", .3, -2.1, 42)))
        t.at("You fire forward", FadeIn(ok(arrow2(P(-2.75), P(-1.7), RED, sw=11, tip=.3))), FadeIn(ok(T("1 m/s", P(-2.2)[0], .1, 44, RED))))
        t.at("Take your time", FadeIn(T("what happens now?", 0, 1.8, 54, EST)))

    def p_push_8(self, t):
        P = self.ric((4.6, -1.6), 2.7)
        path = CHASE[:int(400 * 19 / 92.56)]
        self.show([FadeIn(self.line(P, -4.0, .5)), FadeIn(ok(sat(P(0), 1.5))), FadeIn(ok(T("chief", 4.6, -2.15, 34, CHIEF)))], rt=.2)
        f = self.rider(P, path)
        i = _i / (len(path) - 1)
        g = f(0)
        t.at("First, you really come closer", FadeIn(g), rt=.3)
        t.at("you get pushed up", self.go(g, lambda a: f(.6 * i * a)), rt=1.6)
        t.at("so you get pushed backwards", self.go(g, lambda a: f(i * (.6 + .4 * a))), rt=1.6)
        t.at("four hundred and twenty metres", FadeIn(ok(T("+ 420 m after 10.6 min", 2.0, 1.9, 40, GREEN))))
        t.at("you fall behind", self.go(g, lambda a: f(i + (1 - i) * a)), rt=2.0)

    def p_push_9(self, t):
        P, b = self.chase0()
        self.show([*[FadeIn(q) for q in b], FadeIn(self.compass((-6.1, .9), .8))], rt=.2)
        f = self.rider(P, CHASE, 1.2)
        g = f(0)
        t.at("After one full round", FadeIn(g), self.go(g, f), rt=3.0)
        t.at("nearly twenty kilometres", FadeIn(ok(T("19.7 km behind", -3.6, -2.0, 44, RED))))
        t.at("almost seventeen kilometres", FadeIn(T("lost: 17 km", 0, 2.0, 50, RED)))

    def p_push_10(self, t):
        o = np.array([-3.2, -.5, 0])
        self.show([FadeIn(self.globe(o[:2], 1.25)), FadeIn(ok(Circle(1.75, color=CHIEF, stroke_width=6).move_to(o)))], rt=.4)
        t.at("your orbit gets bigger", FadeIn(ok(Ellipse(width=2 * 2.2, height=2 * 2.14, color=DEP, stroke_width=6).move_to(o + [-.45, 0, 0]))), FadeIn(T("a bigger orbit", 3.6, 1.3, 46, DEP)))
        t.at("needs more time", FadeIn(T("needs more time", 3.6, .4, 46, DEP)))
        t.at("the chief is back", FadeIn(ok(sat(o + [1.75, 0, 0], 1.2, PI / 2))), FadeIn(ok(sat(o + [1.35, -1.25, 0], 1.2, 1.0))))
        t.at("comes too late", FadeIn(T("gas: too late", 3.6, -1.1, 52, RED)))

    def p_push_11(self, t):
        P = self.ric((3.6, -.3), 2.0)
        self.show([FadeIn(self.line(P, -4.8, 1.2)), FadeIn(ok(sat(P(0), 1.8))), FadeIn(ok(sat(P(-3), 1.8)))], rt=.4)
        t.at("catch somebody", FadeIn(T("which way do you push?", 0, 1.6, 56, EST)))

    def p_push_12(self, t):
        P = self.ric((3.6, .7), 2.35)
        self.show([FadeIn(self.line(P, -4.2, 1.0)), FadeIn(ok(sat(P(0), 1.5))), FadeIn(ok(T("chief", 3.6, 1.25, 34, CHIEF)))], rt=.2)
        f = self.rider(P, CATCH)
        g = f(0)
        t.at("You brake", FadeIn(g), FadeIn(ok(arrow2(P(-3), P(-3.6), RED, sw=11, tip=.3))), rt=.5)
        t.at("eighteen centimetres per second", FadeIn(T("brake: 0.18 m/s", -3.2, 1.8, 46, RED)))
        t.at("You dive a bit below", self.go(g, f), rt=3.0)
        t.at("exactly at the chief", FadeIn(T("one round later: there", 0, -2.0, 50, GREEN)))

    def p_push_13(self, t):
        P = self.ric((-.6, -.1), 1)
        self.show([FadeIn(self.line(P, -5.5, 6.2)), FadeIn(ok(sat(P(0), 1.7))), FadeIn(ok(T("chief", 1.0, .4, 36, CHIEF)))], rt=.3)
        t.at("moves ahead", FadeIn(ok(sat(P(-.8, -1.5), 1.7))), FadeIn(ok(arrow2(P(-.2, -1.5), P(2.6, -1.5), GREEN, sw=11, tip=.32))), FadeIn(ok(T("lower: ahead", 1.4, -2.25, 44, GREEN))))
        t.at("falls behind", FadeIn(ok(sat(P(.8, 1.5), 1.7))), FadeIn(ok(arrow2(P(.2, 1.5), P(-2.6, 1.5), RED, sw=11, tip=.32))), FadeIn(ok(T("higher: behind", -1.4, 2.15, 44, RED))))

    def p_push_14(self, t):
        self.show([], rt=.1)
        t.at("Forward makes you rise", FadeIn(self.block("forward", (-4.6, .9), INC_, 3.0, 1.3, 48)), FadeIn(arrow2([-2.9, .9, 0], [-1.7, .9, 0], WHITE)), FadeIn(self.block("up", (0, .9), UPC, 3.0, 1.3, 48)))
        t.at("makes you fall behind", FadeIn(arrow2([1.7, .9, 0], [2.9, .9, 0], WHITE)), FadeIn(self.block("behind", (4.6, .9), RED, 3.0, 1.3, 48)))
        t.at("Aim with the equations", FadeIn(T("aim with the equations", 0, -1.3, 54, EST)))

    # ============================================================ 3 - dance
    def p_dance_1(self, t):
        self.show([], rt=.1)
        t.at("sine, cosine, and time", FadeIn(tex(r"\sin nt,\quad \cos nt,\quad t", size=96).move_to([0, 1.6, 0])))
        t.at("a matrix Phi", FadeIn(tex(r"\mathbf x(t) = \Phi(t)\,\mathbf x_0", size=110, color=PUSH).move_to([0, .1, 0])))
        t.at("derivation D seven", FadeIn(self.card(["derivation D7: one row"], (0, -1.7, 0), 6.0, 44, EST)))

    def p_dance_2(self, t):
        path = hill(.12, 1.2, .45, -.33, 3 * PER, 700)
        P = self.ric((-4.6, .4), 2.3)
        self.show([FadeIn(self.line(P, -.8, 4.7)), FadeIn(ok(sat(P(0), 1.3)))], rt=.3)
        f = self.rider(P, path, 1.1)
        g = f(0)
        t.at("a loop that wanders", FadeIn(g), self.go(g, f), rt=3.6)
        t.at("goes round and comes back", FadeIn(T("a part that goes round", -3.2, -1.7, 40, GREEN)))
        t.at("That's the drift", FadeIn(T("and the drift", 3.2, -1.7, 46, RED)))

    def p_dance_3(self, t):
        P = self.ric((5.4, -1.6), .82)
        self.show([FadeIn(self.line(P, -14.4, 1.2)), FadeIn(ok(sat(P(0), 1.3))), FadeIn(ok(T("chief", 5.4, -2.15, 34, CHIEF)))], rt=.3)
        f = self.rider(P, LOST[[j for j in range(len(LOST)) if LOST[j, 0] > -13.7]], 1.1)
        g = f(0)
        t.at("fifty metres above", FadeIn(g), FadeIn(ok(T("start: 250 m above, at rest", 2.2, 1.6, 40))))
        t.at("It makes an arc", self.go(g, f), rt=3.6)
        t.at("you've lost it", FadeIn(T("lost", -4.4, 1.6, 56, RED)))

    def p_dance_4(self, t):
        self.show([FadeIn(ok(sat([-3.6, -.1, 0], 2.6)))], rt=.4)
        t.at("without any fuel", FadeIn(T("no fuel", 2.8, 1.2, 54)))
        t.at("take pictures", FadeIn(ok(VGroup(RoundedRectangle(width=1.3, height=.9, corner_radius=.12, color=WHITE, fill_color="#3a4357", fill_opacity=1, stroke_width=4), Circle(.27, color=WHITE, stroke_width=5)).move_to([.2, -.1, 0]))))
        t.at("doesn't wander away", FadeIn(T("a way without drift?", 3.0, -1.4, 48, EST)))

    def loop(self, k=2.0, o=(-2.6, -.3)):
        P = self.ric(o, k)
        return P, [self.line(P, -1.7, 1.7), ok(sat(P(0), 1.6))]

    def p_dance_5(self, t):
        P, b = self.loop()
        self.show([FadeIn(q) for q in b], rt=.2)
        f = self.rider(P, LOOP)
        g = f(0)
        t.at("the drift is gone", FadeIn(g), self.go(g, f), rt=2.6)
        t.at("your derivation", FadeIn(self.card(["derivation D8:", "which speed?"], (4.2, 1.0, 0), 4.0, 42, EST)))
        t.at("the same time for one round", FadeIn(T("same time per round", 4.1, -1.0, 34, GREEN)))

    def p_dance_6(self, t):
        P, b = self.loop()
        self.show([*[FadeIn(q) for q in b], FadeIn(self.way(P, LOOP))], rt=.2)
        t.at("twice as long as", FadeIn(T("2 : 1", 4.2, 1.3, 84, EST)))
        t.at("one kilometre to the front", FadeIn(ok(DoubleArrow(P(-1, -.72), P(1, -.72), color=INC_, buff=0, stroke_width=6, tip_length=.25))), FadeIn(ok(T("2 km", -2.6, -2.2, 42, INC_))))
        t.at("five hundred metres up", FadeIn(ok(DoubleArrow(P(1.25, -.5), P(1.25, .5), color=UPC, buff=0, stroke_width=6, tip_length=.25))), FadeIn(ok(T("1 km", .7, .5, 42, UPC))))
        t.at("exactly one round", FadeIn(T("one round: 93 min", 4.2, -.4, 38)))

    def p_dance_7(self, t):
        P, b = self.loop()
        self.show([*[FadeIn(q) for q in b], FadeIn(self.way(P, LOOP, GREY_B, 5))], rt=.3)
        f = self.rider(P, LOOP)
        g = f(0)
        t.at("You circle around", FadeIn(g), self.go(g, f), rt=3.4)
        t.at("nothing pulls you", FadeIn(T("no pull between them", 4.0, .8, 36, RED)))
        t.at("its own orbit around the Earth", FadeIn(T("both orbit the Earth", 4.0, -.2, 36, GREEN)))

    def p_dance_8(self, t):
        P = self.ric((0, .2), 1)
        self.show([FadeIn(self.line(P, -6, 6)), FadeIn(ok(sat(P(0), 1.8))), FadeIn(ok(T("chief", 0, -.4, 36, CHIEF)))], rt=.3)
        t.at("in front of the chief", FadeIn(ok(sat(P(4), 1.8))), FadeIn(ok(sat(P(-4), 1.8))))
        t.at("none of the three hands", FadeIn(T("no push here", -4, -.7, 40, GREEN)), FadeIn(T("no push here", 4, -.7, 40, GREEN)))
        t.at("a good place to wait", FadeIn(T("a good place to wait", 0, -2.0, 52, EST)))

    def p_dance_9(self, t):
        P = self.ric((-2.2, 1.2), 1)
        self.show([FadeIn(ok(sat(P(0), 2.2))), FadeIn(T("satellite", .1, 1.2, 36, CHIEF))], rt=.3)
        t.at("a way from below", FadeIn(self.capsule((-2.2, -1.9), 1.1).rotate(PI / 2)), FadeIn(ok(arrow2(P(0, -2.1), P(0, -.6), EST, sw=10, tip=.3))))
        t.at("Why would you want", FadeIn(T("why from below?", 3.4, -.2, 54, EST)))

    def p_dance_10(self, t):
        P = self.ric((2.6, .9), 1)
        self.show([FadeIn(ok(sat(P(0), 2.2)))], rt=.3)
        c = self.capsule((-2.4, .9), 1.1)
        t.at("If you come from behind", FadeIn(c))
        t.at("blow directly at the satellite", FadeIn(ok(VGroup(*[Line([-1.5, .9, 0], [1.9, .9 + q, 0], color=RED, stroke_width=6) for q in (-.6, -.3, 0, .3, .6)]))), FadeIn(ok(T("the exhaust hits it", .2, 2.0, 40, RED))))
        t.at("But from below", FadeIn(self.capsule((2.6, -1.7), 1.0).rotate(PI / 2)))
        t.at("pulls you down", FadeIn(ok(arrow2([3.5, -1.0, 0], [3.5, -2.3, 0], PUSH, sw=11, tip=.3))), FadeIn(T("nature brakes", 5.1, -1.6, 32, PUSH)))

    def p_dance_11(self, t):
        P = self.ric((-3.6, 1.5), 5.6)
        self.show([FadeIn(ok(sat(P(0), 1.8))), FadeIn(ok(T("target", -3.6, 2.1, 34, CHIEF)))], rt=.2)
        f = self.rider(P, FALL[[j for j in range(len(FALL)) if FALL[j, 0] < 1.6 and FALL[j, 1] > -.71]])
        g = f(0)
        t.at("climb slowly", FadeIn(g))
        t.at("if your engine fails", FadeIn(T("engine off", 3.8, 1.3, 46, RED)))
        t.at("fall away", self.go(g, f), FadeIn(T("away from the target", 3.8, .5, 40, GREEN)), rt=2.4)
        t.at("push all the time", FadeIn(T("no place to rest", 3.8, -1.9, 40, GREY_A)))

    def p_dance_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("have to be close", "close: a few kilometres", CHIEF), ("fly on a circle", "the chief flies on a circle", CHIEF), ("no other force", "no air, no other force", CHIEF), ("better equations", "else: better equations, or simulate", EST)], 0, 1.5, 1.15, 48)

    def p_dance_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("the deputy drifts away", "usually: drift", RED), ("a closed loop", "right speed: a loop, 2 : 1", GREEN), ("it stands still", "same circle: it stands still", GREEN), ("nature helps you", "from below: nature brakes", PUSH)], 0, 1.5, 1.15, 50)

    # ============================================================ 4 - aim
    AO, AK = (3.9, .9), 2.5

    def aim0(self):
        P = self.ric(self.AO, self.AK)
        return P, [self.line(P, -3.8, .8), ok(sat(P(0), 1.4)), ok(T("chief", self.AO[0] + .3, self.AO[1] + .5, 34, CHIEF))]

    def p_aim_1(self, t):
        P, b = self.aim0()
        self.show([FadeIn(q) for q in b], rt=.3)
        t.at("three kilometres behind", FadeIn(ok(sat(P(-3), 1.4))), FadeIn(ok(T("3 km", P(-3)[0], .4, 42, DEP))))
        t.at("two hundred metres behind", FadeIn(self.x_(P(-.2), EST)), FadeIn(ok(T("goal: 200 m", P(-.35)[0], .35, 38, EST))))
        t.at("thirty two minutes", FadeIn(T("in 32 minutes", 0, -1.2, 54)))

    def p_aim_2(self, t):
        self.show([], rt=.1)
        t.at("One burn at the start", FadeIn(self.block("burn 1", (-4.6, .9), RED, 3.0, 1.3, 48)))
        t.at("fly without engine", FadeIn(arrow2([-2.9, .9, 0], [-1.7, .9, 0], WHITE)), FadeIn(self.block("fly", (0, .9), DEP, 3.0, 1.3, 48)))
        t.at("a second burn", FadeIn(arrow2([1.7, .9, 0], [2.9, .9, 0], WHITE)), FadeIn(self.block("burn 2", (4.6, .9), RED, 3.0, 1.3, 48)))
        t.at("the right velocity at the start", FadeIn(T("wanted: the velocity at the start", 0, -1.2, 50, EST)))

    def p_aim_3(self, t):
        c = [(r"\Phi_{rr}", CHIEF), (r"\Phi_{rv}", EST), (r"\Phi_{vr}", GREY_B), (r"\Phi_{vv}", GREY_B)]
        g = [ok(VGroup(Rectangle(width=2.0, height=1.35, color=GREY_B, stroke_width=3, fill_color=k, fill_opacity=.18), tex(s, size=72, color=k)).move_to([-4.6 + 2.05 * (i % 2), 1.35 - 1.4 * (i // 2), 0])) for i, (s, k) in enumerate(c)]
        self.show([], rt=.1)
        t.at("four blocks", *[FadeIn(q) for q in g])
        m = MathTex(r"\mathbf r_f", "=", r"\Phi_{rr}\,\mathbf r_0", "+", r"\Phi_{rv}", r"\,\mathbf v_0^+", font_size=72).move_to([2.9, .9, 0])
        m[2].set_color(CHIEF), m[4].set_color(EST), m[5].set_color(RED)
        t.at("The upper line", *[q[0].animate.set_fill(opacity=.6) for q in g[:2]], FadeIn(m[:2]))
        t.at("from the place at the start", FadeIn(m[2:4]))
        t.at("from the velocity at the start", FadeIn(m[4:]))
        t.at("only the velocity is missing", FadeIn(T("missing: only this", 3.6, -.6, 44, RED)), FadeIn(ok(arrow2(m[5].get_center() + [0, -1.2, 0], m[5].get_center() + [0, -.45, 0], RED, sw=7, tip=.22))))

    def p_aim_4(self, t):
        self.show([], rt=.1)
        t.at("three equations", FadeIn(T("3 equations, 3 unknowns", 0, 1.8, 50)))
        t.at("that's the first burn", FadeIn(tex(r"\Delta\mathbf v_1 = \mathbf v_0^+ - \mathbf v_0", size=104, color=RED).move_to([0, .4, 0])))
        t.at("the second burn cancels it", FadeIn(tex(r"\Delta\mathbf v_2 = -\,\mathbf v_{\text{arrival}}", size=104, color=RED).move_to([0, -1.3, 0])))

    def p_aim_5(self, t):
        P, b = self.aim0()
        s = P(-3)
        self.show([*[FadeIn(q) for q in b], FadeIn(ok(sat(s, 1.4))), FadeIn(self.x_(P(-.2), EST))], rt=.3)
        t.at("In which direction", *[FadeIn(ok(arrow2(s, s + 1.4 * np.array([np.cos(q), np.sin(q), 0]), GREY_A, sw=8, tip=.26))) for q in (0, PI / 2.6, -PI / 2, -PI / 4)], FadeIn(T("which one?", 0, -1.4, 58, EST)))

    def p_aim_6(self, t):
        P, b = self.aim0()
        s = P(-3)
        self.show([*[FadeIn(q) for q in b], FadeIn(self.x_(P(-.2), EST))], rt=.2)
        f = self.rider(P, SHOT)
        g = f(0)
        t.at("Down", FadeIn(g), FadeIn(ok(arrow2(s, s + 1.1 * np.array([BURN[1], BURN[0], 0]), RED, sw=11, tip=.3))))
        t.at("a third of a metre", FadeIn(ok(T("1.37 m/s down", -4.0, -1.75, 38, RED))), FadeIn(ok(T("0.35 m/s forward", -4.0, -2.35, 38, INC_))))
        t.at("You dive more than", self.go(g, f), rt=3.2)
        t.at("rise to the target from below", FadeIn(ok(T("740 m deep", .4, -1.75, 40, DEP))))

    def p_aim_7(self, t):
        self.show([], rt=.1)
        t.at("Each burn is", FadeIn(self.bar(-4.4, -1.7, .95, RED, "burn 1", "1.41", 1.3, 40)), FadeIn(self.bar(-2.4, -1.7, .95, RED, "burn 2", "1.41", 1.3, 40)))
        t.at("two point eight two", FadeIn(self.bar(.4, -1.7, 1.9, EST, "0.35 rounds", "2.82 m/s", 1.3, 40)))
        t.at("less than one metre per second", FadeIn(self.bar(3.8, -1.7, .58, GREEN, "0.67 rounds", "0.86 m/s", 1.3, 40)))
        t.at("Patience saves fuel", FadeIn(T("patience saves fuel", 1.9, 1.8, 50, GREEN)))

    def p_aim_8(self, t):
        self.show([], rt=.1)
        t.at("exactly one full round", FadeIn(T("1.00 round", 0, 1.3, 68, EST)))
        t.at("cannot be inverted", FadeIn(self.card(["error: singular matrix"], (0, -.5, 0), 8.0, 52, RED)))
        t.at("What happened", FadeIn(T("why?", 0, -2.0, 54)))

    def p_aim_9(self, t):
        path = hill(0, 0, 1, 0, PER)
        P = self.ric((-1.0, -.2), 1.25)
        self.show([FadeIn(self.line(P, -4.2, 1.2)), FadeIn(ok(Dot(P(0), radius=.16, color=EST)))], rt=.3)
        f = self.rider(P, path)
        g = f(0)
        t.at("a push straight up", FadeIn(ok(arrow2(P(0), P(0, 1.1), RED, sw=11, tip=.3))), FadeIn(g))
        t.at("exactly the same point", self.go(g, f), rt=2.4)
        t.at("no effect at all", FadeIn(T("after one round:", 3.9, .9, 42)), FadeIn(T("no effect", 3.9, .1, 54, RED)))

    def p_aim_10(self, t):
        self.show([], rt=.1)
        t.at("some flight times", FadeIn(tex(r"\det \Phi_{rv}(t) = 0", size=110, color=RED).move_to([0, 1.2, 0])))
        t.at("The full round is one", FadeIn(T("one round is one of them", 0, -.3, 50)))
        t.at("find these times", FadeIn(T("the others: the lesson", 0, -1.4, 48, EST)))

    def p_aim_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("solving three equations", "3 equations: the velocity at the start", EST), ("The second burn", "burn 2 stops you", RED), ("saves fuel", "more time: often less fuel", GREEN), ("are forbidden", "some flight times: forbidden", RED)], 0, 1.5, 1.15, 50)

    # ============================================================ 5 - miss
    def p_miss_1(self, t):
        self.show([], rt=.1)
        for x, h, c, cue in ((-4.4, 2.2, GREEN, "asked for"), (-1.6, 2.7, RED, "a bit too long"), (1.2, 1.8, RED, "a bit too short")):
            t.at(cue, FadeIn(self.bar(x, -1.6, h, c, {-4.4: "wanted", -1.6: "too strong", 1.2: "too weak"}[x], None, 1.2, 40)))
        t.at("perfectly straight", FadeIn(ok(VGroup(arrow2([4.6, -1.6, 0], [4.6, .7, 0], GREEN, sw=9, tip=.28), arrow2([4.6, -1.6, 0], [5.1, .65, 0], RED, sw=9, tip=.28)))), FadeIn(T("tilted", 4.7, -2.02, 40, RED)))

    def p_miss_2(self, t):
        a = np.array([-3.4, -1.9, 0])
        self.show([FadeIn(ok(arrow2(a, a + [0, 3.2, 0], WHITE, sw=11, tip=.32)))], rt=.4)
        t.at("the strength of the burn", FadeIn(ok(DoubleArrow(a + [-.5, 2.6, 0], a + [-.5, 3.8, 0], color=MEAS, buff=0, stroke_width=7, tip_length=.22))), FadeIn(T("strength: 2 %", 2.6, 1.2, 52, MEAS)))
        t.at("tilted by half a degree", FadeIn(ok(Polygon(a, a + [.75, 3.2, 0], a + [-.75, 3.2, 0], stroke_width=0, fill_color=PUSH, fill_opacity=.35))), FadeIn(T("direction: 0.5°", 2.6, .1, 52, PUSH)))
        t.at("nothing to do with each other", FadeIn(T("independent", 2.6, -1.0, 44, GREY_A)))

    def p_miss_3(self, t):
        o = np.array([-3.2, -.2, 0])
        f = lambda a: ok(VGroup(Circle(1.9, color=WHITE, stroke_width=7).move_to(o), *[Line(o + 1.6 * np.array([np.sin(q), np.cos(q), 0]), o + 1.8 * np.array([np.sin(q), np.cos(q), 0]), color=WHITE, stroke_width=5) for q in np.linspace(0, TAU, 12, endpoint=False)], Line(o, o + 1.6 * np.array([np.sin(a), np.cos(a), 0]), color=RED, stroke_width=8)))  # noqa: E731
        g = f(0)
        self.show([FadeIn(g)], rt=.3)
        t.at("three centimetres per second", FadeIn(T("3 cm/s", 3.4, .9, 72, EST)))
        t.at("The second hand", self.go(g, lambda a: f(.45 * a)), rt=3.0)
        t.at("Do we have to care", FadeIn(T("does it matter?", 3.4, -.8, 50)))

    CP = 4.9 / 1000

    def cloud0(self, dots=True, o=(-1.6, -.2)):
        """The arrivals around the goal: in track to the right (m)."""
        o = np.array([o[0], o[1], 0.0])
        P = lambda y, x=0.0: o + 1.9 * self.CP * np.array([y, x, 0])  # noqa: E731
        X = draws(COV, 2000, 7)
        return P, self.specks([P(*q) for q in X], CLOUD, .026, .8)

    def p_miss_4(self, t):
        self.show([FadeIn(self.die(-5.4, 1.3, 5, 1.1)), FadeIn(self.die(-4.0, 1.3, 2, 1.1))], rt=.4)
        P = self.ric((4.6, .2), 2.2)
        t.at("A bit too strong", FadeIn(self.line(P, -3.4, .5)), FadeIn(self.way(P, SHOT, DEP, 4)))
        rng = np.random.default_rng(5)
        W = [hill(0, -3, *(np.array(BURN) + rng.normal(0, .05, 2)), TOF, 120) for _ in range(9)]
        t.at("we write down where", *[FadeIn(self.way(P, w, MEAS, 2)) for w in W[:3]])
        t.at("And again", *[FadeIn(self.way(P, w, MEAS, 2)) for w in W[3:]])
        t.at("Two thousand times", FadeIn(T("2000 times", 0, -2.2, 54, EST)))

    def p_miss_5(self, t):
        self.show([], rt=.1)
        t.at("Monte Carlo simulation", FadeIn(T("Monte Carlo", 0, 1.6, 72, EST)))
        t.at("the casino in Monaco", *[FadeIn(self.die(x, -.2, n, 1.3)) for x, n in ((-2.4, 3), (0, 6), (2.4, 1))])
        t.at("you count", FadeIn(T("play often, and count", 0, -1.9, 50)))

    def p_miss_6(self, t):
        P, c = self.cloud0()
        self.show([FadeIn(c)], rt=.6)
        t.at("Up and down", FadeIn(ok(DoubleArrow(P(-270, -36), P(-270, 36), color=UPC, buff=0, stroke_width=6, tip_length=.16))), FadeIn(T("up: 36 m", 4.4, 1.2, 44, UPC)))
        t.at("in the direction of flight", FadeIn(ok(DoubleArrow(P(-70, -170), P(70, -170), color=INC_, buff=0, stroke_width=6, tip_length=.2))), FadeIn(T("along: 70 m", 4.4, .3, 44, INC_)))
        t.at("have become seventy metres", FadeIn(T("3 cm/s to 70 m", 4.4, -1.2, 40, EST)))

    def p_miss_7(self, t):
        P, c = self.cloud0(o=(-2.4, .1))
        self.show([FadeIn(c), FadeIn(self.x_(P(0), EST))], rt=.3)
        t.at("behind the chief", FadeIn(ok(sat(P(200), 1.4))), FadeIn(ok(DoubleArrow(P(0, -150), P(200, -150), color=WHITE, buff=0, stroke_width=6, tip_length=.2))), FadeIn(ok(T("200 m", P(100)[0], -1.75, 40))))
        t.at("make you nervous", FadeIn(T("nervous?", 3.9, .3, 60, RED)))

    def p_miss_8(self, t):
        P, c = self.cloud0(o=(-2.4, .1))
        self.show([FadeIn(c), FadeIn(self.x_(P(0), EST)), FadeIn(ok(sat(P(200), 1.4)))], rt=.2)
        t.at("Three sigma are", FadeIn(T("3 sigma: 210 m", 4.0, 1.4, 42, INC_)))
        t.at("it happened six times", FadeIn(ok(DashedLine(P(200, -190), P(200, 190), color=RED, stroke_width=7))), FadeIn(T(f"{HITS} of {GAMES} flights", 4.0, .3, 42, RED)))
        t.at("as far as the chief", FadeIn(T("reach the chief", 4.0, -.4, 42, RED)))

    def p_miss_9(self, t):
        P, b = self.aim0()
        self.show([*[FadeIn(q) for q in b], FadeIn(self.way(P, SHOT, GREY_B, 5))], rt=.3)
        t.at("You measure on the way", FadeIn(T("measure and correct", 0, -2.2, 48, EST)))
        t.at("two small corrections", *[FadeIn(ok(Dot(P(*SHOT[int(400 * q / 33)]), radius=.18, color=RED))) for q in (12, 24)], FadeIn(T("after 12 and 24 min", 0, 2.1, 42, RED)))

    def p_miss_10(self, t):
        self.show([], rt=.1)
        t.at("The equations are linear", FadeIn(tex(r"\delta\mathbf r_f = \Phi_{rv}\,\delta\mathbf v_0", size=104).move_to([0, 1.2, 0])))
        t.at("the whole covariance", FadeIn(tex(r"P_{\text{miss}} = \Phi_{rv}\, P_{\Delta v}\, \Phi_{rv}^T", size=110, color=EST).move_to([0, -.8, 0])))

    def p_miss_11(self, t):
        P, c = self.cloud0()
        e = [self.ell((-1.6, -.2), 1.9 * self.CP, COV, EST, n, 7) for n in (1, 2, 3)]
        self.show([FadeIn(c), *[FadeIn(ok(q)) for q in e]], rt=.8)
        t.at("seventy one metres", FadeIn(T("ellipse: 71 m", 4.5, 1.0, 44, EST)))
        t.at("gave us seventy", FadeIn(T("dice: 70 m", 4.5, .1, 44, CLOUD)))
        t.at("one answer", FadeIn(T("they agree", 4.5, -1.2, 46, GREEN)))

    def p_miss_12(self, t):
        self.show([], rt=.1)
        t.at("the short way", FadeIn(self.block("ellipse: one line", (-3.3, .7), EST, 5.8, 1.6, 42)))
        t.at("two thousand flights", FadeIn(self.block("dice: 2000 flights", (3.3, .7), CLOUD, 5.8, 1.6, 42)))
        t.at("at all", FadeIn(T("why both?", 0, -1.5, 60)))

    def p_miss_13(self, t):
        self.show([], rt=.1)
        t.at("a world of straight lines", FadeIn(self.card(["ellipse", "only straight lines", "very fast"], (-3.4, .5, 0), 5.0, 42, EST)))
        t.at("can take everything", FadeIn(self.card(["simulation", "real gravity, failures", "slow"], (3.4, .5, 0), 5.0, 42, CLOUD)))
        t.at("So use both", FadeIn(T("each one tests the other", 0, -1.8, 52, GREEN)))

    def p_miss_14(self, t):
        self.show([FadeIn(self.die(-4.6, .9, 4, 1.4))], rt=.3)
        t.at("only know what", FadeIn(T("they know only what you tell them", 1.4, 1.3, 42)))
        t.at("it isn't in the cloud", FadeIn(T("forgotten: not in the cloud", 1.4, .4, 46, RED)))
        t.at("always knows exactly", FadeIn(T("missing here: where am I, really?", 0, -1.6, 48, EST)))

    def p_miss_15(self, t):
        P, c = self.cloud0()
        self.show([], rt=.1)
        t.at("Small errors of the engine", FadeIn(T("3 cm/s to 70 m", 4.5, 1.2, 40, RED)))
        t.at("shows you the cloud", FadeIn(c))
        t.at("gives you the ellipse", *[FadeIn(ok(self.ell((-1.6, -.2), 1.9 * self.CP, COV, EST, n, 7))) for n in (1, 2, 3)])
        t.at("If both fit", FadeIn(T("both fit: good", 4.5, 0, 42, GREEN)))

    # ============================================================ 6 - runs
    def people(self, hot=()):
        return VGroup(*[ok(VGroup(Circle(.17, color=c, fill_color=c, fill_opacity=1), Arc(.3, 0, PI, color=c, stroke_width=10).shift([0, -.55, 0])).move_to([-5.7 + .95 * (i % 10), 1.4 - 1.15 * (i // 10), 0])) for i in range(30) for c in [EST if i in hot else GREY_A]])

    def p_runs_1(self, t):
        self.show([], rt=.1)
        t.at("thirty people in a room", FadeIn(self.people()))
        t.at("on the same day", FadeIn(self.people((7, 21))), FadeIn(T("same birthday?", 0, -2.3, 54, EST)))

    def p_runs_2(self, t):
        self.show([FadeIn(self.people().set_opacity(.35))], rt=.3)
        t.at("Ten percent", FadeIn(T("10 % ?", -3.6, -2.2, 60)))
        t.at("Thirty percent", FadeIn(T("30 % ?", 0, -2.2, 60)))
        t.at("What do you feel", FadeIn(T("more?", 3.6, -2.2, 60, EST)))

    def p_runs_3(self, t):
        self.show([], rt=.1)
        t.at("seventy one percent", FadeIn(T("71 %", 0, 1.3, 120, EST)))
        t.at("Take thirty random birthdays", FadeIn(T("30 random days, a double one?", 0, -.6, 48)))
        t.at("yes or no", FadeIn(T("yes or no, and again", 0, -1.6, 48, GREY_A)))

    def p_runs_4(self, t):
        g, P = self.graph((0, 7), (50, 82), (60, 70, 80), xname="100 rooms each", yname="double birthday (%)", o=(-5.2, -2.1), w=6.8, h=3.9)
        self.show([FadeIn(g), FadeIn(ok(DashedLine(P(0, 70.6), P(7, 70.6), color=GREEN, stroke_width=6)))], rt=.3)
        t.at("seventy point four percent", FadeIn(T("10 000 rooms:", 4.3, 1.4, 42)), FadeIn(T("70.4 %", 4.3, .6, 56, GREEN)))
        for i, cue in enumerate(("I got seventy, then", "then sixty six", "then seventy two")):
            t.at(cue, FadeIn(ok(Dot(P(i + 1, ROOMS[i]), radius=.17, color=MEAS))))
        t.at("it was fifty eight", *[FadeIn(ok(Dot(P(i + 1, ROOMS[i]), radius=.17, color=RED if i == 5 else MEAS))) for i in (3, 4, 5)], FadeIn(T("100 rooms: 58 to 72 %", 4.2, -.9, 32, MEAS)))

    def p_runs_5(self, t):
        self.show([], rt=.1)
        t.at("the square root", FadeIn(tex(r"\text{error} \sim \frac{1}{\sqrt N}", size=120, color=EST).move_to([0, 1.1, 0])))
        t.at("four times as often", FadeIn(T("half the error: 4 times the games", 0, -.8, 48)))
        t.at("a hundred times as often", FadeIn(T("one more digit: 100 times", 0, -1.8, 48, RED)))

    def p_runs_6(self, t):
        self.show([FadeIn(T("scatter of the 70 m", 0, 2.2, 42, GREY_A))], rt=.3)
        for x, s, n, cue in zip((-4, 0, 4), SCAT, (100, 400, 1600), ("four point four", "two point two", "by one point one")):
            t.at(cue, FadeIn(self.bar(x, -1.8, s * .72, EST, f"{n} flights", f"{s} m", 1.5, 44)))

    def p_runs_7(self, t):
        self.show([], rt=.1)
        g = VGroup(*[ok(Dot([-5.8 + .4 * (i % 30), 1.7 - .45 * (i // 30), 0], radius=.12, color=GREEN)) for i in range(150)])
        t.at("a hundred and fifty approaches", FadeIn(g))
        t.at("Not one collision", FadeIn(T("150 flights, 0 collisions", 0, -1.1, 50, GREEN)))
        t.at("it never fails", FadeIn(T("\"it never fails\" ?", 0, -2.1, 54, EST)))

    def p_runs_8(self, t):
        self.show([], rt=.1)
        t.at("two percent of all cases", FadeIn(T("suppose: 2 % fail", 0, 1.9, 50, RED)))
        t.at("don't see any failure", FadeIn(tex(r"P(\text{no failure}) = (1-p)^N", size=88).move_to([0, .7, 0])))
        t.at("with ninety eight percent", FadeIn(tex(r"0.98 \cdot 0.98 \cdot 0.98 \cdots", size=84).move_to([0, -.6, 0])))
        t.at("still five percent", FadeIn(tex(r"0.98^{150} = 5\,\%", size=100, color=EST).move_to([0, -1.9, 0])))

    def p_runs_9(self, t):
        self.show([], rt=.1)
        t.at("Zero failures never means", FadeIn(T("0 failures: not \"never\"", 0, 1.5, 56, RED)))
        t.at("It only gives you a limit", FadeIn(T("only a limit", 0, .3, 60, EST)))
        t.at("the lower is this limit", FadeIn(T("more games: a lower limit", 0, -.9, 48)))
        t.at("The lesson shows you", FadeIn(T("the rule: lesson and drill", 0, -2.0, 44, GREY_A)))

    def p_runs_10(self, t):
        self.show([], rt=.1)
        t.at("the seed", FadeIn(self.block("seed: 7", (-4.3, .7), EST, 3.2, 1.4, 54)))
        t.at("exactly the same numbers", *[FadeIn(self.die(-1.2 + 1.5 * i, y, n, 1.1)) for y in (1.4, 0) for i, n in enumerate((3, 6, 2, 5))], FadeIn(T("same", 5.4, .7, 44, GREEN)))
        t.at("So write it down", FadeIn(T("write it down!", 0, -1.8, 56, EST)))

    def p_runs_11(self, t):
        self.show([], rt=.1)
        self.rows(t, [("the square root of the number", tex(r"\text{error} \sim 1/\sqrt N", size=84, color=EST), EST), ("only give you a limit", "0 failures: only a limit", RED), ("write down the seed", "write down the seed", GREEN)], 0, 1.3, 1.35, 54)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(ok(sat([-4.0, -.9, 0], 2.2)))], rt=.3)
        t.at("where our axes point", FadeIn(ok(VGroup(arrow2([-4.0, -.9, 0], [-4.0, .9, 0], UPC, sw=10, tip=.3), arrow2([-4.0, -.9, 0], [-1.9, -.9, 0], INC_, sw=10, tip=.3), T("R", -4.0, 1.25, 44, UPC), T("I", -1.55, -.9, 44, INC_)))))
        t.at("subtract omega cross rho", FadeIn(tex(r"-\ \boldsymbol\omega\times\boldsymbol\rho", size=110, color=PUSH).move_to([3.2, .3, 0])))

    def p_recap_2(self, t):
        P = self.ric((3.6, .3), 2.35)
        self.show([FadeIn(self.line(P, -4.2, 1.0)), FadeIn(ok(sat(P(0), 1.5)))], rt=.3)
        t.at("forward makes you rise", FadeIn(self.way(P, CHASE[:52], RED, 7)), FadeIn(ok(T("aim at it: wrong", -2.4, 2.1, 42, RED))))
        f = self.rider(P, CATCH)
        g = f(0)
        t.at("you catch up from below", FadeIn(g), self.go(g, f), FadeIn(ok(T("from below: right", 0, -2.2, 46, GREEN))), rt=2.4)

    def p_recap_3(self, t):
        P = self.ric((-3.6, .5), 1.5)
        Q = self.ric((5.2, .9), 1.6)
        self.show([FadeIn(ok(sat(P(0), 1.4)))], rt=.3)
        t.at("you get a loop", FadeIn(self.way(P, LOOP)), FadeIn(T("a loop, 2 : 1", -3.6, -1.1, 44, GREEN)))
        t.at("Two burns bring you", FadeIn(ok(sat(Q(0), 1.4))), FadeIn(self.way(Q, SHOT, EST)), *[FadeIn(ok(Dot(Q(*q), radius=.15, color=RED))) for q in (SHOT[0], SHOT[-1])], FadeIn(T("two burns", 2.8, -1.1, 44, EST)))
        t.at("forbidden flight times", FadeIn(T("not every flight time", 0, -2.2, 42, RED)))

    def p_recap_4(self, t):
        P, c = self.cloud0()
        self.show([], rt=.1)
        t.at("a few thousand times", FadeIn(c))
        t.at("with the ellipse", *[FadeIn(ok(self.ell((-1.6, -.2), 1.9 * self.CP, COV, EST, n, 7))) for n in (1, 2, 3)])
        t.at("how sure you are", FadeIn(T("how sure?", 4.4, .2, 52, EST)))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["notebook", "turning frame, matrix", "two burns, dice", "number of runs"], (-3.4, 0, 0), 5.6, 38, EST)))
        t.at("On paper", FadeIn(self.card(["paper", "D7: a row of the matrix", "D8: no drift"], (3.5, 0, 0), 5.6, 37, GREEN)))

    def p_recap_6(self, t):
        self.show([FadeIn(T("Module 8", 0, 2.1, 50, EST))], rt=.4)
        self.rows(t, [("change an orbit", "change an orbit", WHITE), ("the way from here to there", "from here to there in a given time", WHITE), ("from measurements", "an orbit from measurements", WHITE), ("visit somebody", "visit somebody", WHITE)], 0, 1.1, .95, 46)
        t.at("In the project", FadeIn(T("project: all of it together", 0, -2.75, 44, GREEN)))

    def p_recap_7(self, t):
        self.show([FadeIn(ok(Line([-6.3, -2.2, 0], [6.3, -2.2, 0], color=GROUND, stroke_width=9)))], rt=.4)
        t.at("a rocket get up there", FadeIn(ok(self.rocket((-3.8, -.8), 0, .7))), FadeIn(T("up?", -2.0, .2, 54, EST)))
        t.at("land again", FadeIn(ok(self.rocket((1.6, -.6), 0, .7))), FadeIn(T("and down?", 4.2, .2, 54, EST)))
        t.at("Module nine", FadeIn(T("next: Module 9", 0, -2.75, 48)))
