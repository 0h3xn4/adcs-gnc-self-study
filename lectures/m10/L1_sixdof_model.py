"""m10.L1 - The 6-DOF quadrotor model: the pictures.

The words are in L1_sixdof_model.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here and asserted.

Examiner rule: the lecture doesn't say which way the thrust is turned into the world (the learner decides it), it shows no
entry of the mixer and no formula for the roll or the pitch torque (D1, drills), and no relation between the tilt and the
acceleration (D2, drill). It gives only what the lesson says: the signs for propeller one alone. The slide below is computed
with a turned thrust vector, not with an attitude matrix, and the tumble isn't the one of the notebook.
Conventions of the lesson: N = north, east, down; B = forward, right, down at the centre of mass; q = q_BN, scalar last.
Sources: L1_sixdof_model.sources.md.
"""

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
G = 9.81

# ---- the slide: the propellers carry the weight, the drone leans by one degree and nobody corrects it
_ACC = G * np.array([np.sin(1 * D), 1 - np.cos(1 * D)])        # to the right, down


def slide(t):
    return .5 * _ACC * t * t


assert f"{slide(1)[0]:.3f}" == "0.086" and f"{slide(3)[0]:.2f}" == "0.77" and f"{slide(5)[0]:.1f}" == "2.1"
assert f"{slide(3)[1] * 1000:.0f}" == "7"
# ---- the small numbers of the text
assert f"{.8 * G / 4:.1f}" == "2.0" and f"{.5 * G * 4:.1f}" == "19.6"
_COR = 2 * 7.292e-5 * 10                                       # Coriolis at 10 m/s
assert f"{_COR * 1000:.1f}" == "1.5" and 6500 < G / _COR < 7000
assert 3 + 3 + 4 + 3 == 13

# ---- the tumble without any turning force: three rates, Runge-Kutta or the simple method
J = np.array([4.0, 7.0, 10.0]) * 1e-3
W0 = np.array([3.0, 0.5, 1.5])


def _rate(w):
    return -np.cross(w, J * w) / J


def _rk(w, h):
    a = _rate(w)
    b = _rate(w + h / 2 * a)
    c = _rate(w + h / 2 * b)
    d = _rate(w + h * c)
    return w + h / 6 * (a + 2 * b + 2 * c + d)


def _simple(w, h):
    return w + h * _rate(w)


def tumble(T, h, step=_rk):
    out = [W0]
    for _ in range(round(T / h)):
        out.append(step(out[-1], h))
    return np.array(out)


TB = tumble(5.0, .004)
TT = np.arange(len(TB)) * .004
MOM, ENE = np.linalg.norm(J * TB, axis=1), .5 * np.sum(J * TB ** 2, axis=1)
assert np.ptp(MOM) / MOM[0] < 1e-8 and np.ptp(ENE) / ENE[0] < 1e-8 and np.ptp(TB, axis=0).max() > 5
_REF = tumble(2.0, .0005)[-1]
ERR = [np.linalg.norm(tumble(2.0, h)[-1] - _REF) for h in (.016, .008, .004)]
ERS = [np.linalg.norm(tumble(2.0, h, _simple)[-1] - _REF) for h in (.016, .008, .004)]
assert all(15 < a / b < 17 for a, b in zip(ERR, ERR[1:])) and all(1.9 < a / b < 2.1 for a, b in zip(ERS, ERS[1:]))
# ---- propeller one alone, front right, pushes up: rolls to the left (negative), nose up (positive)
_t1 = np.cross([1, 1, 0], [0, 0, -1.0])
assert _t1[0] < 0 < _t1[1] and _t1[2] == 0


class Lecture(DronePictures, LandingPictures, ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "push.1": "the easy half",
        "turn.3": "the arrows of the body turn",
        "turn.5": "one piece is missing",
        "turn.6": "four lines, thirteen numbers",
        "mixer.1": "three wishes, four propellers",
        "step.1": "from the change to the motion",
    }

    # ============================================================ shared pictures
    def state_(self, y=1.6, dy=1.15, x=-3.6, words=True, on=4):
        rows = [(r"\mathbf p", "place", 3, PLACE), (r"\mathbf v", "speed", 3, PLACE), (r"q", "attitude", 4, EST), (r"\boldsymbol\omega", "rate", 3, RATE)]
        out = []
        for k, (s, w, n, c) in enumerate(rows[:on]):
            g = VGroup(tex(s, size=84, color=c).move_to([x, y - dy * k, 0]))
            g.add(*[Square(.42, color=c, stroke_width=4, fill_color=c, fill_opacity=.25).move_to([x + 1.0 + .55 * j, y - dy * k, 0]) for j in range(n)])
            if words:
                g.add(T(w, x + 4.4, y - dy * k, 42, c))
            out.append(ok(g))
        return out

    def mix(self, y=0.0):
        """Four thrusts, the table, four results."""
        f = tex(r"\begin{bmatrix} f_1\\f_2\\f_3\\f_4\end{bmatrix}", size=70, color=PUSH).move_to([-4.6, y, 0])
        b = ok(VGroup(*[Square(.62, color=GREY_B, stroke_width=4).move_to([-1.0 + .68 * j, y + 1.02 - .68 * i, 0]) for i in range(4) for j in range(4)]))
        r = VGroup(*[T(s, 4.3, y + 1.02 - .68 * i, 40, c) for i, (s, c) in enumerate([("thrust", PUSH), ("roll", RATE), ("pitch", RATE), ("yaw", RATE)])])
        a = [self.vec((-3.6, y), 0, 1.7, WHITE), self.vec((1.6, y), 0, 1.4, WHITE)]
        return f, b, r, a

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.ground()), FadeIn(self.rocket((-4.4, -.9), 0, .85))], rt=.3)
        r = self.rocket((-4.4, -.9), 0, .85)
        self.remove(self.mobjects[-1])
        self.add(r)
        t.at("it starts to lean", self.go(r, lambda a: self.rocket((-4.4 + 2.2 * a, -.9 + 1.0 * a), 35 * a, .85)), rt=1.6)
        t.at("It tips over", self.go(r, lambda a: self.rocket((-2.2 + 3.2 * a, .1 + .3 * a), 35 + 95 * a, .85)), rt=1.8)
        t.at("It falls down", self.go(r, lambda a: self.rocket((1.0 + 2.4 * a, .4 - 1.6 * a), 130 + 30 * a, .85)), rt=1.6)
        t.at("it explodes", FadeOut(r), FadeIn(ok(Star(n=11, outer_radius=1.4, inner_radius=.7, color=PUSH, fill_color="#ff9e64", fill_opacity=.9).move_to([3.6, -1.4, 0]))), FadeIn(T("July 2013", 3.4, 1.4, 48, GREY_A)))

    def sensor(self, x, y, down=False, k=1.0):
        s = -1 if down else 1
        c = BAD if down else BEST
        return ok(VGroup(RoundedRectangle(width=1.2 * k, height=1.2 * k, corner_radius=.12, color=c, stroke_width=5, fill_color="#10141b", fill_opacity=1).move_to([x, y, 0]), arrow2([x, y - .4 * k * s, 0], [x, y + .42 * k * s, 0], c, sw=9, tip=.24)))

    def p_open_2(self, t):
        self.show([FadeIn(T("the reason", 0, 2.1, 48, GREY_A))], rt=.1)
        t.at("had six sensors", *[FadeIn(self.sensor(-4.5 + 1.8 * i, .3)) for i in range(6)])
        t.at("mounted upside down", *[FadeIn(self.sensor(-4.5 + 1.8 * i, .3, True)) for i in range(3, 6)])
        t.at("forced them", FadeIn(T("three of six: upside down", 0, -1.5, 52, BAD)))

    def p_open_3(self, t):
        self.show([FadeIn(self.sensor(-3.6, 0, True, 1.8))], rt=.3)
        t.at("weren't broken", FadeIn(T("not broken", 2.2, .9, 56)))
        t.at("why is an upside", FadeIn(T("why dangerous?", 2.2, -.5, 60, EST)))

    def p_open_4(self, t):
        self.show([], rt=.1)
        a = lambda x, s, c: self.vec((x, 1.0), 0 if s > 0 else 180, 1.7, c, 13)  # noqa: E731
        t.at("it says left", FadeIn(T("the turn", -4.6, 1.0, 46)), FadeIn(a(-2.6, 1, WHITE)))
        t.at("pushes against it", FadeIn(T("right sign:", -4.6, -.3, 46, BEST)), FadeIn(ok(a(-.9, -1, BEST).shift(1.3 * DOWN))), FadeIn(T("it stops", 2.6, -.3, 50, BEST)))
        t.at("in the same direction", FadeIn(T("wrong sign:", -4.6, -1.6, 46, BAD)), FadeIn(ok(a(-2.6, 1, BAD).shift(2.6 * DOWN))))
        t.at("the worse it gets", FadeIn(T("worse and worse", 2.6, -1.6, 50, BAD)))

    def p_open_5(self, t):
        self.show([], rt=.1)
        t.at("A plus and a minus", FadeIn(T("+", -2.0, .6, 190, BEST)), FadeIn(T("−", 2.0, .6, 190, BAD)))
        t.at("the mathematics", FadeIn(T("not the mathematics", 0, 2.2, 46, GREY_A)))
        t.at("in which direction it counts", FadeIn(T("which direction counts?", 0, -1.6, 54, EST)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        t.at("things that turn", FadeIn(self.card(["Module 2", "it turns"], (-4.4, .9, 0), 3.4, 46, RATE)))
        t.at("you had controllers", FadeIn(self.card(["Module 7", "controllers"], (0, .9, 0), 3.4, 46, PUSH)))
        t.at("only a point", FadeIn(self.card(["Module 9", "a point"], (4.4, .9, 0), 3.4, 46, PLACE)))
        t.at("live in one vehicle", FadeIn(self.drone((0, -1.9), 0, .8, None, EST)), *[FadeIn(ok(arrow2([x, -.35, 0], [.28 * x, -1.15, 0], WHITE, sw=6, tip=.22))) for x in (-4.4, 0, 4.4)])

    def p_open_7(self, t):
        self.show([FadeIn(self.over((-3.4, -.3), 1.1, 0, False))], rt=.4)
        t.at("a small drone", FadeIn(T("a quadrotor", 2.8, 1.2, 58)))
        t.at("cannot hide anything", FadeIn(T("wrong sign:", 2.8, -.3, 48, BAD)))
        t.at("on the ground", FadeIn(T("down in 1 s", 2.8, -1.1, 48, BAD)))

    def p_open_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("builds the model", "1  the model", EST), ("put a controller", "2  let it fly", WHITE), ("write the controller again", "3  onto a small chip", WHITE), ("we prove", "4  prove it", WHITE)], -2.4, 1.6, 1.15, 54, True)

    def p_open_9(self, t):
        self.goals(t, ["13 numbers for a flying drone", "4 propellers, 1 push, 3 turning forces", "5 ways to check a simulator"],
                   ["the thirteen numbers", "how four propellers", "five ways"], "After this lecture", 46, .6)

    # ============================================================ 1 - axes
    def ned(self, at=(-4.2, .3), L=1.8, names=("north", "east", "down")):
        return self.tri(at, names, WORLD, L)

    def frd(self, at=(-4.2, .3), L=1.8, names=("forward", "right", "down"), deg=0):
        return self.tri(at, names, BODY_, L, deg=deg)

    def p_axes_1(self, t):
        self.show([], rt=.1)
        t.at("we draw arrows", FadeIn(T("3 + 3 arrows", 0, 2.1, 54)))
        t.at("belongs to the world", FadeIn(self.ned((-4.6, .5), 1.7, ("", "", ""))), FadeIn(T("the world", -3.8, -2.1, 48, WORLD)))
        t.at("belongs to the drone", FadeIn(self.drone((2.6, .3), 12, .8)), FadeIn(self.frd((2.6, .35), 1.7, ("", "", ""), -12)), FadeIn(T("the drone", 3.0, -2.1, 48, BODY_)))

    def p_axes_2(self, t):
        self.show([], rt=.1)
        o, L = np.array([-3.0, .5, 0]), 2.2
        for cue, i, s, d in (("points north", 0, "north", (.95, .25)), ("points east", 1, "east", (.8, -.25)), ("points down", 2, "down", (.0, -.4))):
            t.at(cue, FadeIn(ok(arrow2(o, o + L * SLANT[i], WORLD, sw=11, tip=.3))), FadeIn(ok(T(s, *(o + L * SLANT[i] + [*d, 0])[:2], 48, WORLD))))
        t.at("usual choice", FadeIn(T("usual in aviation", 3.6, -1.6, 46, GREY_A)))

    def p_axes_3(self, t):
        self.show([FadeIn(self.ned((-3.6, .4), 2.0))], rt=.1)
        t.at("draws the third arrow up", FadeIn(ok(DashedLine([-3.6, .4, 0], [-3.6, 2.4, 0], color=GREY_B, stroke_width=7))))
        t.at("Why would you", FadeIn(T("why down?", 2.8, .2, 64, EST)))

    def p_axes_4(self, t):
        self.show([], rt=.1)
        t.at("Gravity pulls down", FadeIn(self.vec((-4.6, 1.4), -90, 2.2, PULL, 12)), FadeIn(ok(tex(r"+g", size=110, color=PULL).move_to([-3.5, .4, 0]))))
        c = np.array([3.0, .1, 0])
        t.at("a compass from above", FadeIn(ok(VGroup(Circle(1.6, color=GREY_B, stroke_width=6).move_to(c), T("N", 3.0, 2.1, 46), T("E", 5.0, .1, 46)))))
        t.at("you turn clockwise", FadeIn(self.vec(c, 90, 1.35, WHITE)), FadeIn(self.vec(c, 0, 1.35, WHITE)), FadeIn(ok(Arc(.8, PI / 2, -PI / 2, color=EST, stroke_width=9, arc_center=c).add_tip(tip_length=.25, tip_width=.25))))
        t.at("a positive turn", FadeIn(T("clockwise: plus", 3.0, -2.2, 46, EST)))

    def alt(self, h, x=-3.6, y0=-2.0, k=1.25):
        return self.drone((x, y0 + .25 + k * h), 0, .6)

    def heights(self, x=-6.0, y0=-2.0, k=1.25, n=3, names=True):
        g = VGroup(self.ground(y0, -6.5, 1.0), Line([x, y0, 0], [x, y0 + k * (n + .3), 0], color=GREY_B, stroke_width=4))
        for h in range(1, n + 1):
            g.add(Line([x - .12, y0 + k * h, 0], [x + .12, y0 + k * h, 0], color=GREY_B, stroke_width=5))
            if names:
                g.add(T(f"{h} m", x + .65, y0 + k * h, 36, GREY_A))
        return ok(g)

    def p_axes_5(self, t):
        self.show([FadeIn(self.heights())], rt=.3)
        t.at("hovers one metre", FadeIn(self.alt(1)))
        t.at("a z of minus one", FadeIn(tex(r"z = -1\ \mathrm{m}", size=100, color=WORLD).move_to([3.4, .9, 0])))
        t.at("Mars helicopter does", FadeIn(T("Mars helicopter:", 3.4, -.6, 42, GREY_A)), FadeIn(T("the same", 3.4, -1.3, 46, GREY_A)))

    def p_axes_6(self, t):
        self.show([FadeIn(self.heights())], rt=.1)
        d = self.alt(1)
        t.at("at one metre", FadeIn(d))
        t.at("it climbs by two", FadeIn(self.vec((-2.3, -.5), 90, 2.2, EST)), rt=.6)
        t.at("What does z do", FadeIn(tex(r"z = \ ?", size=120, color=EST).move_to([3.4, .4, 0])))

    def p_axes_7(self, t):
        d = self.alt(1)
        self.show([FadeIn(self.heights()), FadeIn(d)], rt=.1)
        t.at("minus one to minus three", self.go(d, lambda a: self.alt(1 + 2 * a)), FadeIn(tex(r"-1 \to -3", size=110, color=WORLD).move_to([3.4, .9, 0])), rt=1.6)
        t.at("the number goes down", FadeIn(T("up: smaller", 3.4, -.7, 56, EST)))

    def p_axes_8(self, t):
        o, L = np.array([-3.6, .3, 0]), 2.3
        self.show([FadeIn(self.drone(o - [0, .1, 0], 0, .75))], rt=.3)
        for cue, i, s, d in (("points forward", 0, "forward", (.75, .3)), ("to the right", 1, "right", (.7, -.3)), ("points down, through", 2, "down", (0, -.35))):
            t.at(cue, FadeIn(ok(arrow2(o, o + L * SLANT[i], BODY_, sw=11, tip=.3))), FadeIn(ok(T(s, *(o + L * SLANT[i] + [*d, 0])[:2], 42, BODY_))))
        self.rows(t, [("is a roll", "forward: roll", RATE), ("it's a pitch", "right: pitch", RATE), ("it's a yaw", "down: yaw", RATE)], 3.8, 1.2, 1.2, 50)

    def p_axes_9(self, t):
        self.show([], rt=.1)
        t.at("Take your right hand", FadeIn(self.vec((-4.6, -1.8), 90, 3.2, BODY_, 12)))
        t.at("Your fingers show", FadeIn(ok(ArcBetweenPoints([-5.5, -.2, 0], [-3.7, -.2, 0], angle=2.2, color=RATE, stroke_width=10).add_tip(tip_length=.28, tip_width=.28))))
        self.rows(t, [("a positive roll means", "+ roll: right side down", RATE), ("A positive pitch means", "+ pitch: nose up", RATE), ("a positive yaw means", "+ yaw: nose to the right", RATE)], 2.3, 1.2, 1.2, 50)

    def p_axes_10(self, t):
        self.show([], rt=.1)
        t.at("a good paper", FadeIn(self.card(["a paper"], (-3.4, 1.6, 0), 3.6, 46)))
        t.at("points up", FadeIn(self.vec((-5.2, -1.4), 90, 1.9, WORLD, 12)), FadeIn(tex(r"-g", size=130, color=BAD).move_to([-3.2, -.4, 0])))
        t.at("yours has a plus", FadeIn(self.card(["your program"], (3.4, 1.6, 0), 3.6, 46)), FadeIn(self.vec((1.6, .5), -90, 1.9, WORLD, 12)), FadeIn(tex(r"+g", size=130, color=BEST).move_to([3.6, -.4, 0])))
        t.at("Only the mixture", FadeIn(T("mixed: wrong", 0, -2.3, 54, BAD)))

    def p_axes_11(self, t):
        self.show([], rt=.1)
        t.at("to understand its conventions", FadeIn(T("first: the conventions", 0, 2.0, 52, EST)))
        t.at("note down the arrows", FadeIn(self.card([Text("# world: north, east, down", font=MONO, font_size=38), Text("# body:  forward, right, down", font=MONO, font_size=38), Text("# positive yaw: nose right", font=MONO, font_size=38)], (0, -.3, 0), 10.0, 38, BEST)))

    def p_axes_12(self, t):
        self.show([], rt=.1)
        t.at("North, east", FadeIn(self.ned((-5.2, .5), 1.7)))
        t.at("Forward, right", FadeIn(self.frd((-.6, .5), 1.7)))
        t.at("up is minus z", FadeIn(tex(r"h = -z", size=100, color=EST).move_to([4.7, .3, 0])))

    # ============================================================ 2 - state
    def p_state_1(self, t):
        f = ok(VGroup(Rectangle(width=5.2, height=3.7, color=WHITE, stroke_width=8, fill_color="#16304a", fill_opacity=1).move_to([-3.3, 0, 0])))
        self.show([FadeIn(f), FadeIn(self.drone((-3.3, 0), 14, .9))], rt=.4)
        t.at("one second later", FadeIn(T("where is it", 3.2, 1.0, 54)), FadeIn(T("in 1 s?", 3.2, .2, 54)))
        t.at("What does it have to know", FadeIn(T("what do you need?", 3.2, -1.3, 48, EST)))

    def p_state_2(self, t):
        self.show([], rt=.1)
        t.at("three numbers", FadeIn(self.state_(on=1)[0]))
        f = lambda x: ok(VGroup(Rectangle(width=2.6, height=1.9, color=WHITE, stroke_width=6, fill_color="#16304a", fill_opacity=1), self.drone((0, 0), 0, .5)).move_to([x, -1.8, 0]))  # noqa: E731
        t.at("look the same", FadeIn(f(4.0)), FadeIn(f(0)), FadeIn(T("=", 2.0, -1.8, 60)))
        t.at("That's three more", FadeIn(self.state_(on=2)[1]))

    def p_state_3(self, t):
        s = self.state_()
        self.show([FadeIn(s[0]), FadeIn(s[1])], rt=.1)
        t.at("That's four numbers", FadeIn(s[2]))
        t.at("That's three again", FadeIn(s[3]))

    def p_state_4(self, t):
        s = self.state_(x=-6.0)
        self.show([FadeIn(m) for m in s], rt=.1)
        t.at("That's thirteen", FadeIn(T("13", 3.8, .9, 150, EST)))
        t.at("the state", FadeIn(T("the state", 3.8, -.7, 60, EST)))

    def p_state_5(self, t):
        s = self.state_(x=-6.0)
        self.show([FadeIn(m) for m in s], rt=.1)
        t.at("along the arrows of the world", FadeIn(T("world arrows", 3.6, 1.0, 46, WORLD)))
        t.at("from the world to the body", FadeIn(T("world to body", 3.6, -.7, 46, EST)))
        t.at("along the arrows of the body", FadeIn(T("body arrows", 3.6, -1.85, 46, BODY_)))

    def p_state_6(self, t):
        self.show([], rt=.1)
        t.at("six degrees of freedom", FadeIn(T("6", -3.4, .7, 170, PLACE)), FadeIn(T("degrees of freedom", -3.4, -1.1, 44, GREY_A)))
        t.at("thirteen numbers", FadeIn(T("13", 3.4, .7, 170, EST)), FadeIn(T("numbers", 3.4, -1.1, 44, GREY_A)))
        t.at("How does that", FadeIn(T("?", 0, .7, 120)))

    def p_state_7(self, t):
        self.show([], rt=.1)
        t.at("Three to shift", FadeIn(tex(r"3 + 3 = 6", size=100, color=PLACE).move_to([0, 1.7, 0])))
        t.at("That would be twelve", FadeIn(tex(r"2 \cdot 6 = 12", size=100).move_to([0, .4, 0])))
        t.at("one number more", FadeIn(tex(r"12 + 1 = 13", size=100, color=EST).move_to([0, -.9, 0])))
        t.at("its length always", FadeIn(tex(r"\|q\| = 1", size=80, color=EST).move_to([0, -2.2, 0])))

    def p_state_8(self, t):
        self.show([FadeIn(T("a note for a colleague", 0, 2.1, 50, GREY_A))], rt=.1)
        self.rows(t, [("Where are we", "where?", PLACE), ("how fast are we", "how fast?", PLACE), ("which way do we look", "looking where?", EST), ("how are we turning", "turning how?", RATE)], 0, 1.0, 1.0, 52)

    # ============================================================ 3 - push
    def p_push_1(self, t):
        self.show([], rt=.1)
        t.at("because of the speed", FadeIn(tex(r"\dot{\mathbf p} = \mathbf v", size=130, color=PLACE).move_to([-3.2, .3, 0])))
        t.at("because of forces", FadeIn(tex(r"\dot{\mathbf v} = \frac{\mathbf F}{m}", size=130, color=PUSH).move_to([3.2, .3, 0])))

    def p_push_2(self, t):
        self.show([FadeIn(self.drone((-3.2, -.1), 0, 1.0))], rt=.3)
        t.at("Gravity pulls", FadeIn(self.vec((-3.2, -.4), -90, 1.9, PULL, 13)), FadeIn(T("weight", -1.9, -1.7, 46, PULL)))
        t.at("four propellers push", FadeIn(self.roof((-3.2, -.1), 0, 1.7, PUSH, 1.0, 13)))
        t.at("capital T", FadeIn(tex(r"T", size=110, color=PUSH).move_to([-2.4, 1.5, 0])), FadeIn(tex(r"T = f_1+f_2+f_3+f_4", size=66, color=PUSH).move_to([3.4, .3, 0])))

    def p_push_3(self, t):
        d, a = self.drone((-3.0, -.6), 0, 1.0), self.roof((-3.0, -.6), 0, 1.9, PUSH, 1.0, 13)
        self.show([FadeIn(d), FadeIn(a)], rt=.3)
        t.at("Not up", FadeIn(T("not up", 3.2, 1.2, 56, BAD)))
        t.at("Out of the roof", FadeIn(T("out of the roof", 3.2, .2, 56, PUSH)), nth=2)
        t.at("If the drone leans", self.go(d, lambda s: self.drone((-3.0, -.6), 28 * s, 1.0)), self.go(a, lambda s: self.roof((-3.0, -.6), 28 * s, 1.9, PUSH, 1.0, 13)), rt=1.6)

    def p_push_4(self, t):
        self.show([FadeIn(self.drone((-3.4, -.2), 20, .9)), FadeIn(self.roof((-3.4, -.2), 20, 1.7, PUSH, .9, 13))], rt=.2)
        t.at("points down through", FadeIn(self.vec((-3.4, -.2), -110, 1.8, BODY_, 11)))
        t.at("zero, zero, minus T", FadeIn(tex(r"\mathbf F_B = \begin{bmatrix}0\\0\\-T\end{bmatrix}", size=96, color=PUSH).move_to([3.2, .3, 0])))

    def p_push_5(self, t):
        self.show([], rt=.1)
        t.at("another set of arrows", FadeIn(self.ned((-5.2, .6), 1.5)), FadeIn(self.frd((-.4, .6), 1.5)))
        t.at("Which one", FadeIn(T("which one?", 4.6, .2, 50, EST)))

    def p_push_6(self, t):
        self.show([], rt=.1)
        t.at("In the world", FadeIn(self.ned((-5.4, .8), 1.5)), FadeIn(T("Newton: here", -4.0, 2.2, 46, BEST)))
        c = np.array([2.6, -2.6, 0])
        R = lambda a: ok(self.car(0, 0, PLACE).rotate(a + PI / 2).move_to(c + 3.2 * np.array([np.cos(a), np.sin(a), 0])))  # noqa: E731
        m = R(PI * .9)
        t.at("a car that goes around", FadeIn(ok(Arc(3.2, PI * .1, PI * .8, color=GREY_D, stroke_width=30, arc_center=c))), FadeIn(m))
        t.at("you feel pushed", self.go(m, lambda s: R(PI * (.9 - .8 * s))), rt=2.5)
        t.at("forces that nobody makes", FadeIn(T("a force that", 2.6, -1.2, 42, BAD)), FadeIn(T("nobody makes", 2.6, -1.8, 42, BAD)))

    def p_push_7(self, t):
        self.show([], rt=.1)
        t.at("once a day", FadeIn(T("the ground turns, too", 0, 2.0, 50, GREY_A)))
        t.at("one and a half millimetres", FadeIn(tex(r"0.0015\ \mathrm{m/s^2}", size=92).move_to([-3.2, .5, 0])), FadeIn(T("at 10 m/s", -3.2, -.6, 42, GREY_A)))
        t.at("almost seven thousand times", FadeIn(tex(r"9.81\ \mathrm{m/s^2}", size=92, color=PULL).move_to([3.4, .5, 0])), FadeIn(T("7000 times more", 3.4, -.6, 42, PULL)))
        t.at("as if it stood still", FadeIn(T("so: the ground stands still", 0, -2.0, 52, BEST)))

    def p_push_8(self, t):
        self.show([], rt=.1)
        t.at("in the arrows of the body", FadeIn(tex(r"\mathbf F_B", size=130, color=BODY_).move_to([-4.6, .5, 0])))
        t.at("in the arrows of the world", FadeIn(tex(r"\mathbf F_N", size=130, color=WORLD).move_to([4.6, .5, 0])), FadeIn(self.vec((-3.4, .5), 0, 6.6, WHITE)))
        t.at("the attitude matrix", FadeIn(T("attitude matrix", 0, 1.2, 50, EST)))
        t.at("you need its transpose", FadeIn(T("the way back: its transpose", 0, -1.5, 48, GREY_A)))

    def p_push_9(self, t):
        self.show([], rt=.1)
        t.at("which one do you need", FadeIn(tex(r"A\ ?", size=170, color=EST).move_to([-2.6, .4, 0])))
        t.at("or its transpose", FadeIn(tex(r"A^T\ ?", size=170, color=EST).move_to([2.6, .4, 0])))

    def p_push_10(self, t):
        self.show([], rt=.1)
        t.at("I'll leave to you", FadeIn(T("your decision", 0, 2.0, 56, EST)))
        t.at("as long as the drone is level", FadeIn(self.drone((-3.4, -.4), 0, .85)), FadeIn(self.roof((-3.4, -.4), 0, 1.2, PUSH, .85)), FadeIn(T("level: tells you nothing", -3.4, -1.9, 40, BAD)))
        t.at("has to lean", FadeIn(self.drone((3.4, -.4), 24, .85)), FadeIn(self.roof((3.4, -.4), 24, 1.2, PUSH, .85)), FadeIn(T("leaning: a test", 3.4, -1.9, 40, BEST)))

    def p_push_11(self, t):
        self.show([], rt=.1)
        t.at("Newton stands", FadeIn(tex(r"\dot{\mathbf v} = g\,\mathbf e_3 + \frac{1}{m}\,\mathbf F_N", size=130, color=WORLD).move_to([0, .8, 0])))
        t.at("Gravity is constant", FadeIn(T("gravity: constant", -3.4, -1.4, 48, PULL)))
        t.at("you have to turn it", FadeIn(T("thrust: turn it first", 3.2, -1.4, 48, PUSH)))

    # ============================================================ 4 - turn
    def p_turn_1(self, t):
        self.show([], rt=.1)
        t.at("the turning", FadeIn(self.drone((-3.4, 0), 0, 1.0)), FadeIn(ok(Arc(1.9, 25 * D, 60 * D, color=RATE, stroke_width=10, arc_center=[-3.4, 0, 0]).add_tip(tip_length=.28, tip_width=.28))))
        t.at("the inertia, J", FadeIn(tex(r"J", size=190).move_to([3.2, .7, 0])))
        t.at("how hard it is", FadeIn(T("how hard to turn", 3.2, -1.1, 50, GREY_A)))

    def p_turn_2(self, t):
        self.show([FadeIn(self.over((-3.4, .3), .95, 0, False, False))], rt=.3)
        t.at("the battery is always", FadeIn(ok(RoundedRectangle(width=.7, height=.45, corner_radius=.08, stroke_width=0, fill_color=BEST, fill_opacity=1).move_to([-3.4, .1, 0]))), FadeIn(T("same place", -3.4, -2.1, 46, BEST)))
        t.at("J is constant", FadeIn(tex(r"J = \mathrm{const.}", size=110, color=BEST).move_to([3.2, 1.2, 0])))
        t.at("Newton stands on the ground", FadeIn(T("Newton: the ground", 3.2, -.4, 48, WORLD)))
        t.at("Euler rides along", FadeIn(T("Euler: on board", 3.2, -1.3, 48, BODY_)))

    def euler(self, y=.7, size=110):
        m = MathTex(r"J\dot{\boldsymbol\omega}", "=", r"\boldsymbol\tau", "-", r"\boldsymbol\omega\times J\boldsymbol\omega", font_size=size).move_to([0, y, 0])
        m[0].set_color(RATE), m[2].set_color(PUSH), m[4].set_color(PULL)
        return m

    def p_turn_3(self, t):
        self.show([], rt=.1)
        m = self.euler(.8, 140)
        t.at("an extra term", FadeIn(m[4]))
        t.at("turning force tau", FadeIn(m[2]))
        t.at("It changes the rate", FadeIn(m[0]), FadeIn(m[1]), FadeIn(m[3]))
        t.at("pays for this", FadeIn(T("tau has two jobs", 0, -1.2, 52, PUSH)))

    def curves(self, w=7.4, h=3.9, yname="rate (rad/s)"):
        g, P = self.graph((0, 5), (-3.4, 3.6), (-3, 0, 3), xname="time (s)", yname=yname, o=(-5.5, -2.1), w=w, h=h)
        c = [ok(self.curve(P, TT[::8], TB[::8, k], col, 8)) for k, col in enumerate((PUSH, RATE, PLACE))]
        return ok(g), P, c

    def p_turn_4(self, t):
        g, P, c = self.curves()
        self.show([FadeIn(g)], rt=.3)
        t.at("began to tumble", *[Create(m) for m in c], rt=2.5)
        t.at("all alone", FadeIn(tex(r"\boldsymbol\omega\times J\boldsymbol\omega", size=80, color=PULL).move_to([4.5, 1.2, 0])), FadeIn(T("all alone", 4.5, .3, 46)))
        t.at("so it stays in", FadeIn(T("it stays in", 4.5, -1.0, 48, BEST)))

    def p_turn_5(self, t):
        self.show([], rt=.1)
        t.at("The change of q", FadeIn(tex(r"\dot q = \tfrac12\begin{bmatrix}\boldsymbol\omega\\0\end{bmatrix}\otimes q", size=130, color=EST).move_to([0, .6, 0])))
        t.at("a zero at the end", FadeIn(T("a rate, written as a quaternion", 0, -1.6, 46, GREY_A)))

    def four(self, t, cues, y=1.55, dy=1.25, x=-1.8):
        s = [(r"\dot{\mathbf p} = \mathbf v", PLACE), (r"\dot{\mathbf v} = g\,\mathbf e_3 + \tfrac1m\mathbf F_N", PLACE), (r"J\dot{\boldsymbol\omega} = \boldsymbol\tau - \boldsymbol\omega\times J\boldsymbol\omega", RATE), (r"\dot q = \tfrac12\,[\boldsymbol\omega;0]\otimes q", EST)]
        out = [tex(f, size=78, color=c).move_to([x, y - dy * k, 0]) for k, (f, c) in enumerate(s)]
        if cues:
            for c, m in zip(cues, out):
                t.at(c, FadeIn(m))
        return out

    def p_turn_6(self, t):
        self.show([], rt=.1)
        self.four(t, ["The speed changes", "The forces change", "The turning forces change", "the rate changes the attitude"])
        t.at("have their rule", FadeIn(T("13 rules", 4.6, 0, 58, BEST)))

    def p_turn_7(self, t):
        m = self.four(t, None)
        self.show([FadeIn(q) for q in m], rt=.1)
        t.at("two are about turning", FadeIn(ok(Brace(VGroup(m[0], m[1]), RIGHT, color=PLACE))), FadeIn(ok(Brace(VGroup(m[2], m[3]), RIGHT, color=RATE))))
        t.at("Do they know", FadeIn(T("connected?", 4.8, 0, 46, EST)))

    def p_turn_8(self, t):
        self.show([FadeIn(self.block("turning", (-4.0, .4), RATE, 3.4, 1.6, 50)), FadeIn(self.block("moving", (4.0, .4), PLACE, 3.4, 1.6, 50))], rt=.2)
        t.at("The attitude decides", FadeIn(self.vec((-2.2, .7), 0, 4.4, EST, 12)), FadeIn(T("attitude", 0, 1.3, 50, EST)))
        t.at("nothing comes back", FadeIn(ok(DashedLine([2.2, 0, 0], [-2.2, 0, 0], color=GREY_D, stroke_width=7))), FadeIn(T("nothing", 0, -.6, 44, GREY_B)))

    # ============================================================ 5 - slide
    def p_slide_1(self, t):
        self.show([], rt=.1)
        t.at("A car has wheels", FadeIn(self.side_car((-4.4, .6), .9)), FadeIn(T("wheels", -4.4, -.8, 44, GREY_A)))
        t.at("a boat has a rudder", FadeIn(self.boat((0, .6), 1.4)), FadeIn(T("a rudder", 0, -.8, 44, GREY_A)))
        t.at("What does a drone have", FadeIn(self.drone((4.4, .5), 0, .7)), FadeIn(T("?", 4.4, -.8, 70, EST)))

    def p_slide_2(self, t):
        o = (-3.2, -.8)
        d, a = self.drone(o, 0, 1.0), self.roof(o, 0, 2.2, PUSH, 1.0, 13)
        self.show([FadeIn(d), FadeIn(a)], rt=.2)
        t.at("it has to lean first", self.go(d, lambda s: self.drone(o, 25 * s, 1.0)), self.go(a, lambda s: self.roof(o, 25 * s, 2.2, PUSH, 1.0, 13)), rt=1.6)
        u = np.array([np.sin(25 * D), np.cos(25 * D), 0])
        p = np.array([*o, 0]) + .45 * u
        q = p + 2.2 * u
        t.at("a small part of the thrust", FadeIn(ok(DashedLine([p[0], q[1], 0], p, color=GREY_B, stroke_width=5))), FadeIn(ok(arrow2([p[0], q[1] + .12, 0], [q[0], q[1] + .12, 0], BEST, sw=11, tip=.24))), FadeIn(T("sideways", -2.0, 2.1, 42, BEST)))
        t.at("The helicopter on Mars", FadeIn(T("Mars helicopter:", 3.4, .8, 46, GREY_A)))
        t.at("controlled indirectly", FadeIn(T("indirectly, through", 3.4, -.1, 46)), FadeIn(T("roll and pitch", 3.4, -.8, 46)))

    def p_slide_3(self, t):
        self.show([FadeIn(self.drone((-3.4, .2), 0, 1.0))], rt=.2)
        t.at("carry exactly its weight", FadeIn(self.roof((-3.4, .2), 0, 1.4, PUSH, 1.0, 12)), FadeIn(self.vec((-3.4, 0), -90, 1.4, PULL, 12)))
        t.at("one single degree", FadeIn(T("lean: 1°", 3.2, 1.0, 64, EST)))
        t.at("What do you think", FadeIn(T("after 3 s?", 3.2, -.5, 58)))

    def slid(self, tt, x0=-5.4, y=1.2, k=4.2):
        s = slide(tt)
        return self.drone((x0 + k * s[0], y - k * s[1]), 1, .42)

    def p_slide_4(self, t):
        x0, k = -5.4, 4.2
        g = VGroup(Line([x0, -.4, 0], [x0 + 2.4 * k, -.4, 0], color=GREY_B, stroke_width=5))
        for m_ in (0, 1, 2):
            g.add(Line([x0 + k * m_, -.55, 0], [x0 + k * m_, -.25, 0], color=GREY_B, stroke_width=5), T(f"{m_} m", x0 + k * m_, -.95, 38, GREY_A))
        d = self.slid(0)
        self.show([FadeIn(ok(g)), FadeIn(d)], rt=.2)
        for cue, a, b, s in (("After one second", 0, 1, "1 s: 9 cm"), ("After three seconds", 1, 3, "3 s: 77 cm"), ("After five seconds", 3, 5, "5 s: 2.1 m")):
            t.at(cue, self.go(d, lambda q, a=a, b=b: self.slid(a + (b - a) * q)), FadeIn(T(s, {1: -4.4, 3: 0, 5: 4.4}[b], -2.0, 46, {1: WHITE, 3: EST, 5: BAD}[b])), rt=b - a if b == 1 else 1.7)

    def p_slide_5(self, t):
        self.show([FadeIn(self.slid(3, -4.6, .9, 4.2)), FadeIn(ok(DashedLine([-6.2, 1.13, 0], [2.0, 1.13, 0], color=GREY_B, stroke_width=4)))], rt=.2)
        t.at("seven millimetres", FadeIn(T("3 s: only 7 mm lower", -2.4, -.7, 50, BEST)))
        t.at("into the wall", FadeIn(ok(Rectangle(width=.7, height=4.4, stroke_width=0, fill_color="#8a6a5a", fill_opacity=1).move_to([4.2, -.1, 0]))), FadeIn(self.vec((-.4, .9), 0, 3.9, BAD, 11)))

    def p_slide_6(self, t):
        b = lambda x: np.array([-3.2 + x, -1.4 + .42 * x * x, 0])  # noqa: E731
        x = np.linspace(-2.3, 2.3, 60)
        ball = ok(Circle(.24, stroke_width=0, fill_color=BEST, fill_opacity=1).move_to(b(-1.6) + [.12, .28, 0]))
        self.show([FadeIn(ok(VMobject(color=GREY_B, stroke_width=9).set_points_as_corners([b(q) for q in x]))), FadeIn(ball)], rt=.1)
        t.at("rolls back to the middle", self.go(ball, lambda s: Circle(.24, stroke_width=0, fill_color=BEST, fill_opacity=1).move_to(b(-1.6 * np.cos(6 * s) * (1 - s)) + [.0, .28, 0])), rt=2)
        t.at("Does anything pull", FadeIn(self.drone((3.4, .6), 6, .8)), FadeIn(T("and the drone?", 3.4, -1.2, 54, EST)))

    def p_slide_7(self, t):
        self.show([], rt=.1)
        ball = ok(Circle(.26, stroke_width=0, fill_color=BAD, fill_opacity=1).move_to([-5.4, -.4, 0]))
        t.at("Nothing in our four lines", FadeIn(T("nothing pulls it back", 0, 1.8, 56, BAD)))
        t.at("A marble on a table", FadeIn(ok(Line([-6.2, -.68, 0], [6.2, -.68, 0], color=GREY_B, stroke_width=9))), FadeIn(ball))
        t.at("it just goes", ball.animate.move_to([5.2, -.4, 0]), rt=2)
        t.at("about controllers", FadeIn(T("next: controllers", 0, -2.0, 52, EST)))

    def p_slide_8(self, t):
        self.show([FadeIn(T("not in our model", 0, 2.1, 52, BAD))], rt=.1)
        self.rows(t, [("doesn't slow our drone", "the drag of the air", WHITE), ("change their thrust at once", "slow motors", WHITE), ("like small gyroscopes", "propellers as gyroscopes", WHITE)], 0, .9, 1.05, 50)
        t.at("The paper from Zurich", FadeIn(T("a paper has two of them", 0, -2.4, 42, GREY_A)))

    def p_slide_9(self, t):
        self.show([], rt=.1)
        t.at("in places that we know", FadeIn(T("wrong, but we know where", 0, 1.4, 56, EST)))
        t.at("You write the list", FadeIn(self.card(["write the list"], (-3.2, -.8, 0), 4.8, 48)))
        t.at("check what it costs", FadeIn(self.vec((-.6, -.8), 0, 1.0, WHITE)), FadeIn(self.card(["check the price"], (3.2, -.8, 0), 4.8, 48, BEST)))

    def p_slide_10(self, t):
        self.show([FadeIn(self.drone((-3.4, -.6), 22, 1.0)), FadeIn(self.roof((-3.4, -.6), 22, 1.9, PUSH, 1.0, 13))], rt=.2)
        t.at("it leans first", FadeIn(T("1  lean", 3.2, 1.0, 60, EST)))
        t.at("it moves second", FadeIn(T("2  move", 3.2, .0, 60, PLACE)))
        t.at("nothing brings it back", FadeIn(T("no way back", 3.2, -1.4, 50, BAD)))

    # ============================================================ 6 - rotors
    def p_rotors_1(self, t):
        self.show([FadeIn(self.over((-3.4, -.2), 1.1, 0, False, False))], rt=.3)
        t.at("only has four motors", FadeIn(T("4 motors", 3.0, 1.2, 60, PUSH)))
        t.at("make all of that", FadeIn(T("1 push,", 3.0, -.2, 52, EST)), FadeIn(T("3 turning forces?", 3.0, -1.0, 52, EST)))

    def p_rotors_2(self, t):
        o, k = np.array([-2.8, -.35, 0]), 1.15
        self.show([FadeIn(self.over(o, k, 0, False, False))], rt=.2)
        t.at("the nose points", FadeIn(self.vec(o + [0, 1.1, 0], 90, 1.3, BODY_, 10)))
        for cue, i, s in (("One is front right", 1, "1  front right"), ("Two is rear left", 2, "2  rear left"), ("Three is front left", 3, "3  front left"), ("four is rear right", 4, "4  rear right")):
            x, y = SPOTS[i]
            t.at(cue, FadeIn(ok(Text(str(i), font_size=56, weight="BOLD").move_to(o + 1.35 * k * np.array([x, y, 0])))), FadeIn(ok(T(s, 2.4, 1.5 - .95 * (i - 1), 46, CCW if i < 3 else CW, ))), rt=.7)

    def p_rotors_3(self, t):
        o, k = (-2.8, -.35), 1.15
        d, e = self.over(o, k, 0, True, False), self.over(o, k, 0, True, True, (1, 2))
        self.show([FadeIn(d)], rt=.2)
        t.at("One and two", FadeOut(d), FadeIn(e))
        t.at("spin in the same", FadeIn(T("1, 2:", 3.2, 1.2, 50, CCW)))
        t.at("that's counter-clockwise", FadeIn(T("counter-clockwise", 3.4, .5, 46, CCW)))
        t.at("Three and four", FadeOut(e), FadeIn(self.over(o, k)), FadeIn(T("3, 4:", 3.2, -.7, 50, CW)))
        t.at("they spin clockwise", FadeIn(T("clockwise", 3.4, -1.4, 46, CW)))

    def p_rotors_4(self, t):
        self.show([FadeIn(self.over((-2.8, -.2), 1.1))], rt=.1)
        t.at("in the same direction", FadeIn(T("why not all", 3.2, .7, 54, EST)), FadeIn(T("the same way?", 3.2, -.1, 54, EST)))

    def p_rotors_5(self, t):
        c = np.array([-3.4, .2, 0])
        self.show([FadeIn(ok(VGroup(Circle(.75, stroke_width=0, fill_color="#3b6ea5", fill_opacity=1).move_to(c), Circle(.42, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to(c))))], rt=.2)
        t.at("a heavy fan", FadeIn(ok(VGroup(Line(c + [-1.4, 0, 0], c + [1.4, 0, 0], color=CCW, stroke_width=14), Dot(c, radius=.14, color=WHITE)))))
        t.at("to the left", FadeIn(self.spinner(c, 1.75, True, CCW, 9)), FadeIn(T("the fan: left", 3.0, 1.4, 50, CCW)))
        t.at("the chair turns", FadeIn(self.spinner(c, 1.1, False, RATE, 9)), FadeIn(T("the chair: right", 3.0, .5, 50, RATE)))
        t.at("the air pushes back", FadeIn(T("the air pushes back", 3.0, -.8, 46, GREY_A)))

    def p_rotors_6(self, t):
        self.show([], rt=.1)
        t.at("If all four", FadeIn(self.over((-3.4, .3), .75, 0, False, same=True)), FadeIn(self.spinner(np.array([-3.4, .3, 0]), 1.95, False, BAD, 9)), FadeIn(T("all the same: it turns", -3.4, -2.35, 44, BAD)))
        t.at("With two of each kind", FadeIn(self.over((3.4, .3), .75, 0, False)), FadeIn(T("two and two: quiet", 3.4, -2.35, 44, BEST)))

    def p_rotors_7(self, t):
        self.show([FadeIn(self.over((-3.0, -.2), 1.0))], rt=.1)
        t.at("How could you turn", FadeIn(T("no tail rotor.", 3.0, 1.0, 50)), FadeIn(T("how does it turn?", 3.0, -.1, 54, EST)))

    def p_rotors_8(self, t):
        c = np.array([-3.0, -.2, 0])
        d = self.over(c, 1.0)
        self.show([FadeIn(d)], rt=.1)
        t.at("a bit stronger", FadeIn(T("1, 2: a bit more", 3.2, 1.5, 48, CCW)))
        t.at("a bit weaker", FadeIn(T("3, 4: a bit less", 3.2, .7, 48, CW)))
        t.at("stays at its height", FadeIn(T("same sum", 3.2, -.5, 46, GREY_A)))
        t.at("the drone turns", self.go(d, lambda s: self.over(c, 1.0, 50 * s)), FadeIn(T("it turns", 3.2, -1.4, 54, RATE)), rt=2)

    def p_rotors_9(self, t):
        c = np.array([-3.0, -.2, 0])
        self.show([FadeIn(self.over(c, 1.0, 0, True, True, (1,)))], rt=.1)
        t.at("the body wants to go", FadeIn(self.spinner(c, 2.35, False, RATE, 9)))
        t.at("a positive yaw", FadeIn(T("nose right: + yaw", 3.4, 1.4, 48, RATE)))
        t.at("have a plus here", FadeIn(T("1, 2:  +", 3.4, .0, 56, CCW)))
        t.at("have a minus", FadeIn(T("3, 4:  −", 3.4, -1.0, 56, CW)))

    def lever(self, at=(-3.2, -.6), k=1.0, deg=0.0, L=1.5):
        """The drone from the side, only the right propeller pushes."""
        return self.drone(at, deg, k, (.0, L), PUSH)

    def p_rotors_10(self, t):
        self.show([FadeIn(self.drone((-3.2, -.6), 0, 1.0))], rt=.1)
        t.at("the end of an arm", FadeIn(ok(DoubleArrow([-3.2, -1.3, 0], [-1.7, -1.3, 0], buff=0, color=EST, stroke_width=7, tip_length=.22))), FadeIn(tex(r"\mathbf r", size=80, color=EST).move_to([-2.45, -1.85, 0])))
        t.at("If it pushes", FadeIn(self.vec((-1.7, .1), 90, 1.6, PUSH, 12)), FadeIn(tex(r"\mathbf f", size=80, color=PUSH).move_to([-1.15, 1.1, 0])))
        t.at("r cross f", FadeIn(tex(r"\boldsymbol\tau = \mathbf r\times\mathbf f", size=120, color=RATE).move_to([3.2, .3, 0])))

    def p_rotors_11(self, t):
        c = np.array([-3.0, -.2, 0])
        d = self.over(c, 1.0)
        self.show([FadeIn(d)], rt=.1)
        t.at("Only propeller one", FadeOut(d), FadeIn(self.over(c, 1.0, 0, True, True, (1,))))
        t.at("Which way does the drone", FadeIn(T("which way", 3.2, .8, 54, EST)), FadeIn(T("does it tip?", 3.2, .0, 54, EST)))

    def p_rotors_12(self, t):
        c = np.array([-3.0, -.2, 0])
        self.show([FadeIn(self.over(c, 1.0, 0, True, True, (1,)))], rt=.1)
        t.at("corner goes up", FadeIn(ok(T("up", c[0] + 1.35, c[1] + 2.45, 46, PUSH))))
        t.at("rolls to the left", FadeIn(T("rolls left", 3.2, 1.7, 48)))
        t.at("this roll is negative", FadeIn(T("roll: −", 3.2, .9, 58, BAD)))
        t.at("the nose goes up", FadeIn(T("nose up", 3.2, -.2, 48)))
        t.at("the pitch is positive", FadeIn(T("pitch: +", 3.2, -1.0, 58, BEST)))

    def p_rotors_13(self, t):
        self.show([FadeIn(self.over((-3.2, -.2), 1.0, 0, True, True, (1,)))], rt=.1)
        self.rows(t, [("It lifts", "it lifts", PUSH), ("it tips", "it tips", RATE), ("it twists", "it twists", CCW)], 3.0, 1.2, 1.2, 62)

    # ============================================================ 7 - mixer
    def p_mixer_1(self, t):
        self.show([], rt=.1)
        t.at("everything is proportional", FadeIn(T("proportional", 0, 2.0, 54, EST)))
        t.at("pushes twice as hard", *[FadeIn(ok(self.bar(-4.6 + 3.8 * i, -1.9, .95, c, n, w=1.0, size=40))) for i, (n, c) in enumerate((("lifts", PUSH), ("tips", RATE), ("twists", CCW)))])
        t.at("twists twice as hard", *[FadeIn(ok(self.bar(-3.1 + 3.8 * i, -1.9, 1.9, c, "x 2", w=1.0, size=40))) for i, c in enumerate((PUSH, RATE, CCW))])

    def p_mixer_2(self, t):
        f, b, r, a = self.mix(-.1)
        self.show([], rt=.1)
        t.at("Four numbers go in", FadeIn(f))
        t.at("four numbers come out", FadeIn(a[1]), FadeIn(r))
        t.at("a matrix with four rows", FadeIn(a[0]), FadeIn(b))
        t.at("the mixer, B", FadeIn(tex(r"B", size=110, color=EST).move_to([.02, 2.0, 0])))

    def p_mixer_3(self, t):
        f, b, r, a = self.mix(-.1)
        self.show([FadeIn(b)], rt=.1)
        t.at("each of them with a sign", *[FadeIn(ok(T("?", *q.get_center()[:2], 44, EST))) for q in b])
        t.at("without getting lost", FadeIn(T("16 numbers", -4.4, 0, 50)))

    def columns(self, b, upto):
        return [ok(VGroup(*[b[4 * i + j].copy().set_fill((CCW if j < 2 else CW), .55) for i in range(4)])) for j in range(upto)]

    def p_mixer_4(self, t):
        f, b, r, a = self.mix(-.1)
        self.show([FadeIn(b)], rt=.1)
        t.at("One column at a time", FadeIn(self.columns(b, 1)[0]))
        t.at("what propeller one does", FadeIn(self.over((-4.6, -.1), .75, 0, True, True, (1,))))
        self.rows(t, [("Lift, tip left", "lift", PUSH), ("tip left", "tip left", RATE), ("nose up", "nose up", RATE), ("twist to the right", "twist right", CCW)], 4.2, .92, .68, 40)

    def p_mixer_5(self, t):
        f, b, r, a = self.mix(-.1)
        c = self.columns(b, 4)
        self.show([FadeIn(b), FadeIn(c[0])], rt=.1)
        t.at("propeller two", FadeIn(c[1]))
        t.at("Each time", FadeIn(c[2]), FadeIn(c[3]), FadeIn(T("one cross product", -4.35, .4, 38, RATE)), FadeIn(T("+ one twist", -4.35, -.3, 40, CCW)))
        t.at("The formulas are yours", FadeIn(self.card(["D1", "one row"], (4.6, -.1, 0), 3.0, 50, EST)))

    def p_mixer_6(self, t):
        self.show([FadeIn(self.over((-3.4, -.1), 1.0))], rt=.1)
        t.at("all four propellers push", FadeIn(tex(r"\mathbf f = \begin{bmatrix}1\\1\\1\\1\end{bmatrix}", size=80, color=PUSH).move_to([1.8, 0, 0])), FadeIn(T("?", 4.8, 0, 90, EST)))

    def p_mixer_7(self, t):
        self.show([FadeIn(tex(r"\begin{bmatrix}1\\1\\1\\1\end{bmatrix}", size=90, color=PUSH).move_to([-4.6, .2, 0]))], rt=.1)
        t.at("The left side", FadeIn(self.vec((-3.6, .2), 0, 2.0, WHITE)), FadeIn(tex(r"B", size=90, color=EST).move_to([-2.7, .9, 0])))
        t.at("four, zero, zero, zero", FadeIn(tex(r"\begin{bmatrix}4\\0\\0\\0\end{bmatrix}", size=90, color=BEST).move_to([-.6, .2, 0])))
        t.at("in which row", *[FadeIn(T(s, 1.9, .2 + 1.62 - 1.08 * i, 42, c)) for i, (s, c) in enumerate((("thrust", PUSH), ("roll", RATE), ("pitch", RATE), ("yaw", RATE)))])

    def p_mixer_8(self, t):
        f, b, r, a = self.mix(-.1)
        self.show([FadeIn(r)], rt=.1)
        t.at("I want this thrust", FadeIn(T("I want ...", 4.3, 1.9, 44, EST)))
        t.at("what each propeller", FadeIn(f), FadeIn(self.vec((3.0, -.1), 180, 1.3, WHITE)), FadeIn(self.vec((-1.7, -.1), 180, 1.7, WHITE)))
        t.at("the inverse of B", FadeIn(tex(r"B^{-1}", size=140, color=EST).move_to([.1, -.05, 0])))

    def p_mixer_9(self, t):
        self.show([], rt=.1)
        t.at("four numbers go in", FadeIn(T("4 in, 4 out", 0, 1.7, 56)))
        t.at("allocation", FadeIn(T("allocation", 0, .3, 72, EST)))
        t.at("before the motors", FadeIn(T("the last step before the motors", 0, -1.4, 48, GREY_A)))

    def p_mixer_10(self, t):
        self.show([], rt=.1)
        t.at("the table backwards", FadeIn(tex(r"B^{-1}", size=130, color=EST).move_to([-4.2, .3, 0])))
        t.at("minus two newtons", FadeIn(self.vec((-2.6, .3), 0, 1.2, WHITE)), FadeIn(tex(r"f_3 = -2\ \mathrm{N}\ ?", size=110, color=BAD).move_to([2.6, .3, 0])))

    def p_mixer_11(self, t):
        self.show([], rt=.1)
        x0, x1 = -3.4, 3.4
        t.at("only push, never pull", FadeIn(ok(Line([-6.0, .2, 0], [6.0, .2, 0], color=GREY_B, stroke_width=6))), FadeIn(ok(Rectangle(width=x1 - x0, height=.6, stroke_width=0, fill_color=BEST, fill_opacity=.6).move_to([0, .2, 0]))), FadeIn(T("0", x0, -.6, 50)), FadeIn(T("never pull", -5.0, 1.1, 42, BAD)))
        t.at("it has a limit", FadeIn(T("full", x1, -.6, 50)), FadeIn(T("not more", 5.0, 1.1, 42, BAD)))
        t.at("you have to remember", FadeIn(T("the table doesn't know that", 0, -2.0, 50, EST)))

    def p_mixer_12(self, t):
        f, b, r, a = self.mix(-.1)
        self.show([], rt=.1)
        t.at("four thrusts", FadeIn(f), FadeIn(a[0]), FadeIn(b))
        t.at("three turning forces", FadeIn(a[1]), FadeIn(r))
        t.at("column by column", *[FadeIn(c) for c in self.columns(b, 4)])
        t.at("backwards to fly", FadeIn(self.vec((3.2, -2.1), 180, 6.2, EST, 10)), FadeIn(T("backwards: to fly", 0, -2.6, 42, EST)))

    # ============================================================ 8 - step
    def p_step_1(self, t):
        self.show([], rt=.1)
        t.at("at this moment", FadeIn(self.block("now", (-4.6, .3), EST, 2.6, 1.4, 54)))
        t.at("in one second", FadeIn(self.block("in 1 s", (4.6, .3), WHITE, 2.6, 1.4, 54)))
        t.at("in small steps", *[FadeIn(ok(ArcBetweenPoints([-3.2 + .8 * i, .3, 0], [-2.4 + .8 * i, .3, 0], angle=-1.9, color=BEST, stroke_width=6))) for i in range(8)], FadeIn(T("small steps", 0, -1.2, 50, BEST)))

    def bend(self):
        """A curve and the simple method that walks along it with old information."""
        c, R = np.array([-3.4, -2.2, 0]), 3.4
        g = ok(Arc(R, PI * .92, -PI * .72, color=GREY_B, stroke_width=9, arc_center=c))
        p, out = c + R * np.array([np.cos(PI * .92), np.sin(PI * .92), 0]), []
        for _ in range(5):
            r = p - c
            u = np.array([r[1], -r[0], 0]) / np.linalg.norm(r)
            q = p + 1.35 * u
            out.append((p, q))
            p = q
        return g, out

    def p_step_2(self, t):
        g, s = self.bend()
        self.show([FadeIn(g)], rt=.1)
        t.at("You look at the speed", FadeIn(ok(Dot(s[0][0], radius=.14, color=EST))))
        t.at("walk with it", FadeIn(ok(arrow2(*s[0], EST, sw=9, tip=.24))))
        t.at("Then you look again", FadeIn(ok(arrow2(*s[1], EST, sw=9, tip=.24))))
        t.at("What's wrong", FadeIn(T("what's wrong?", 3.6, .5, 56, EST)))

    def p_step_3(self, t):
        g, s = self.bend()
        self.show([FadeIn(g), *[FadeIn(ok(arrow2(*q, EST, sw=9, tip=.24))) for q in s[:2]]], rt=.1)
        t.at("with your eyes closed", *[FadeIn(ok(arrow2(*q, EST, sw=9, tip=.24))) for q in s[2:4]])
        t.at("too far outside", FadeIn(T("too far outside", 3.9, 1.4, 48, BAD)))
        t.at("half the error", FadeIn(T("half the step,", 3.9, -.2, 46)), FadeIn(T("half the error", 3.9, -.9, 46)))

    def p_step_4(self, t):
        x = np.linspace(0, 1, 40)
        f = lambda q: .3 + 1.9 * q ** 1.6  # noqa: E731
        P = lambda a, b: np.array([-5.6 + 5.8 * a, -2.0 + 1.55 * b, 0])  # noqa: E731
        self.show([FadeIn(ok(VMobject(color=GREY_B, stroke_width=8).set_points_as_corners([P(q, f(q)) for q in x]))), FadeIn(ok(VGroup(*[DashedLine(P(q, -.1), P(q, 2.6), color=GREY_D, stroke_width=4) for q in (0, .5, 1)])))], rt=.2)
        t.at("Runge Kutta", FadeIn(T("Runge-Kutta", 3.8, 1.9, 54, EST)))
        t.at("At the start", FadeIn(ok(Dot(P(0, f(0)), radius=.16, color=PLACE))), FadeIn(T("1", 1.9, .7, 60, PLACE)))
        t.at("twice in the middle", FadeIn(ok(Dot(P(.5, f(.5)) + [0, -.16, 0], radius=.16, color=BEST))), FadeIn(ok(Dot(P(.5, f(.5)) + [0, .2, 0], radius=.16, color=BEST))), FadeIn(T("2", 3.2, .7, 60, BEST)), FadeIn(T("2", 4.4, .7, 60, BEST)))
        t.at("at the end", FadeIn(ok(Dot(P(1, f(1)), radius=.16, color=PLACE))), FadeIn(T("1", 5.7, .7, 60, PLACE)))
        t.at("count double", FadeIn(T("sum of 6 parts", 3.8, -.6, 46, GREY_A)))

    def p_step_5(self, t):
        g, P = self.graph((0, 6), (0, 5), (), xname="time", yname="thrust", o=(-5.6, -1.9), w=7.0, h=3.7)
        y = np.array([2.2, 3.4, 3.9, 3.0, 2.1, 2.7])
        self.show([FadeIn(g)], rt=.2)
        t.at("hold the four thrusts", FadeIn(ok(self.curve(P, np.repeat(np.arange(7.), 2)[1:-1], np.repeat(y, 2), PUSH, 10))))
        t.at("It gives a command", *[FadeIn(ok(Dot(P(i, y[i]), radius=.13, color=EST))) for i in range(6)])
        t.at("a zero order hold", FadeIn(T("zero-order hold", 4.2, .6, 46, PUSH)))

    def p_step_6(self, t):
        c = np.array([-3.0, -.2, 0])
        self.show([FadeIn(ok(Circle(2.0, color=GREY_B, stroke_width=7).move_to(c)))], rt=.1)
        t.at("The length of the quaternion", FadeIn(tex(r"\|q\| = 1", size=100).move_to([3.4, 1.2, 0])))
        u = np.array([np.cos(.7), np.sin(.7), 0])
        a = ok(arrow2(c, c + 2.45 * u, BAD, sw=11, tip=.28))
        t.at("it drifts away", FadeIn(a))
        t.at("we divide it", self.go(a, lambda s: arrow2(c, c + (2.45 - .45 * s) * u, BEST if s > .9 else BAD, sw=11, tip=.28)), FadeIn(tex(r"q \leftarrow \frac{q}{\|q\|}", size=110, color=BEST).move_to([3.4, -.8, 0])), rt=1)

    def p_step_7(self, t):
        self.show([], rt=.1)
        t.at("four milliseconds", FadeIn(T("1 step = 4 ms", 0, 1.6, 64, EST)))
        t.at("two hundred and fifty", FadeIn(T("250 steps per second", 0, .3, 54)))
        t.at("runs four times per step", FadeIn(tex(r"4 \cdot 250 = 1000", size=92, color=PUSH).move_to([0, -1.1, 0])), FadeIn(T("calls for each second of flight", 0, -2.1, 44, GREY_A)))

    def p_step_8(self, t):
        self.show([], rt=.1)
        t.at("a simple machine", FadeIn(self.block("simulator", (0, 0), EST, 3.6, 1.8, 54)))
        t.at("a state and four thrusts", FadeIn(self.vec((-3.8, .4), 0, 1.8, WHITE)), FadeIn(self.vec((-3.8, -.4), 0, 1.8, WHITE)), FadeIn(T("state", -4.8, .4, 46)), FadeIn(T("thrusts", -4.9, -.4, 46, PUSH)))
        t.at("gives you the state", FadeIn(self.vec((2.0, 0), 0, 1.4, WHITE)), FadeIn(T("new state", 5.1, 0, 46)))
        t.at("give it that one", FadeIn(ok(VMobject(color=BEST, stroke_width=8).set_points_as_corners([[5.1, -.5, 0], [5.1, -2.0, 0], [-6.2, -2.0, 0], [-6.2, .4, 0], [-5.7, .4, 0]]))))

    # ============================================================ 9 - trust
    def p_trust_1(self, t):
        g, P, c = self.curves()
        self.show([FadeIn(g), *[FadeIn(m) for m in c]], rt=.2)
        t.at("How do you know", FadeIn(T("right?", 4.6, .4, 66, EST)))

    def p_trust_2(self, t):
        self.show([], rt=.1)
        t.at("with a real flight", FadeIn(T("compare with a flight?", 0, 1.9, 52)))
        t.at("the helicopter flew on Mars", FadeIn(ok(Line([-6.4, -1.9, 0], [6.4, -1.9, 0], color="#b5653a", stroke_width=10))), FadeIn(self.drone((-3.4, -.4), 0, .8)))
        t.at("cannot rebuild Mars", FadeIn(T("no Mars on Earth", 3.2, .2, 48, BAD)))
        t.at("trust their simulation", FadeIn(T("trust the simulation", 3.2, -.8, 46, EST)))

    def p_trust_3(self, t):
        self.show([], rt=.1)
        t.at("you know the answer", FadeIn(T("cases with a known answer", 0, 1.3, 56, BEST)))
        t.at("We take five", *[FadeIn(self.block(str(i + 1), (-4.4 + 2.2 * i, -.8), EST, 1.5, 1.5, 60)) for i in range(5)])

    def num(self, k, s):
        return VGroup(self.block(str(k), (-5.9, 2.0), EST, .95, .95, 46), T(s, -5.1, 2.0, 48, EST).move_to([-5.1, 2.0, 0], aligned_edge=LEFT))

    def p_trust_4(self, t):
        self.show([FadeIn(self.num(1, "hover"))], rt=.1)
        t.at("The drone is level", FadeIn(self.drone((-3.4, -.6), 0, 1.0, (1.1, 1.1), PUSH)))
        t.at("about two newtons", FadeIn(T("0.8 kg: 2 N each", 3.2, 1.0, 50, PUSH)))
        t.at("Not one of the thirteen", FadeIn(tex(r"\dot{\mathbf x} = 0", size=110, color=BEST).move_to([3.2, -.3, 0])))
        t.at("for each heading", FadeIn(T("for each heading", 3.2, -1.6, 46, GREY_A)))

    def p_trust_5(self, t):
        self.show([FadeIn(self.num(2, "free fall"))], rt=.1)
        d = [self.drone((x, .7), a, .62) for x, a in ((-4.6, 0), (-1.8, 40), (1.0, 180))]
        t.at("switch off all the propellers", FadeIn(d[0]))
        t.at("almost twenty metres", FadeIn(T("2 s: 20 m lower", 4.4, .9, 44)))
        t.at("now lean it", FadeIn(d[1]), FadeIn(d[2]))
        t.at("in the same way", *[self.go(m, lambda s, x=x, a=a: self.drone((x, .7 - 2.4 * s * s), a, .62)) for m, (x, a) in zip(d, ((-4.6, 0), (-1.8, 40), (1.0, 180)))], FadeIn(tex(r"\dot{\mathbf v} = g\,\mathbf e_3", size=84, color=BEST).move_to([4.4, -.5, 0])), rt=1.6)

    def p_trust_6(self, t):
        self.show([FadeIn(self.num(3, "what stays"))], rt=.1)
        t.at("Do you remember", FadeIn(T("Module 2: what stays constant?", 0, -.1, 54, EST)))

    def p_trust_7(self, t):
        g, P, c = self.curves(h=3.4, yname="")
        self.show([FadeIn(self.num(3, "what stays"))], rt=.1)
        t.at("The angular momentum", FadeIn(T("angular momentum", 4.45, 1.2, 36, BEST)), FadeIn(T("energy", 4.6, .4, 42, EST)))
        t.at("a wild tumble", FadeIn(g), *[Create(m) for m in c], rt=2)
        t.at("have to stay flat", *[FadeIn(ok(Line(P(0, v), P(5, v), color=q, stroke_width=9))) for v, q in ((3.35, BEST), (-3.1, EST))], FadeIn(T("flat", 4.6, -.8, 58, BEST)))

    def p_trust_8(self, t):
        self.show([FadeIn(self.num(3, "what stays"))], rt=.1)
        t.at("the rates change", FadeIn(T("rates: change by 5 rad/s", 0, .7, 54, RATE)))
        t.at("more than eight digits", FadeIn(T("the two lines: flat to 8 digits", 0, -.4, 54, BEST)))
        t.at("A wrong sign", FadeIn(T("a wrong sign can't hide", 0, -1.8, 50, GREY_A)))

    def energy(self, y=.3):
        m = MathTex(r"E =", r"\tfrac12 m\|\mathbf v\|^2", "+", r"\tfrac12\boldsymbol\omega^T J\boldsymbol\omega", "-", r"m g z", font_size=84).move_to([0, y, 0])
        m[1].set_color(PLACE), m[3].set_color(RATE), m[4].set_color(EST), m[5].set_color(PULL)
        return m

    def p_trust_9(self, t):
        m = self.energy()
        self.show([FadeIn(self.num(3, "what stays"))], rt=.1)
        t.at("The whole energy", FadeIn(m[0]))
        t.at("of the motion", FadeIn(m[1]))
        t.at("of the turning", FadeIn(m[2]), FadeIn(m[3]))
        t.at("of the height", FadeIn(m[5]), FadeIn(m[4]))
        t.at("There's a minus", FadeIn(ok(Circle(.42, color=EST, stroke_width=8).move_to(m[4]))))

    def p_trust_10(self, t):
        m = self.energy()
        self.show([FadeIn(m), FadeIn(ok(Circle(.42, color=EST, stroke_width=8).move_to(m[4])))], rt=.1)
        t.at("Why is there a minus", FadeIn(T("a mistake?", 0, -1.6, 60, EST)))

    def p_trust_11(self, t):
        d = self.alt(1)
        self.show([FadeIn(self.heights()), FadeIn(d)], rt=.1)
        t.at("If the drone climbs", self.go(d, lambda s: self.alt(1 + 2 * s)), rt=1.5)
        t.at("z gets smaller", FadeIn(tex(r"z\ \downarrow", size=100, color=WORLD).move_to([3.6, 1.5, 0])))
        t.at("minus z gets larger", FadeIn(tex(r"-z\ \uparrow", size=100, color=WORLD).move_to([3.6, .3, 0])))
        t.at("the energy grows", FadeIn(tex(r"-mgz\ \uparrow", size=100, color=BEST).move_to([3.6, -.9, 0])))

    def p_trust_12(self, t):
        self.show([FadeIn(self.num(4, "smaller steps"))], rt=.1)
        t.at("half as long", FadeIn(T("half the step", -3.4, .3, 54)))
        t.at("sixteen times smaller", FadeIn(self.vec((-.9, .3), 0, 1.4, WHITE)), FadeIn(T("1/16 of the error", 3.6, .3, 54, BEST)))
        t.at("Two times two", FadeIn(tex(r"2\cdot2\cdot2\cdot2 = 2^4 = 16", size=92, color=EST).move_to([0, -1.5, 0])))

    def p_trust_13(self, t):
        g, P = self.graph((0, 4), (-11.5, .5), (), xname="", yname="", o=(-4.9, -1.9), w=6.4, h=3.3)
        for v, s in ((-2, "0.01"), (-10, r"10^{-10}")):
            g.add(tex(s, size=44, color=GREY_B).move_to(P(0, v) + [-.75, 0, 0]))
        for i, s in enumerate(("16 ms", "8 ms", "4 ms")):
            g.add(T(s, P(1 + i, 0)[0], -2.35, 38, GREY_A))
        g.add(T("error", P(3.7, 0)[0] + .3, 1.0, 38, GREY_A))
        self.show([FadeIn(self.num(4, "smaller steps"))], rt=.1)
        t.at("With sixteen", FadeIn(ok(g)))
        t.at("Each time, the error", *[FadeIn(ok(Dot(P(1 + i, np.log10(e)), radius=.17, color=BEST))) for i, e in enumerate(ERR)], FadeIn(T("each time: 16 x less", 4.35, -.9, 34, BEST)))
        t.at("With the simple method", *[FadeIn(ok(Dot(P(1 + i, np.log10(e)), radius=.17, color=BAD))) for i, e in enumerate(ERS)], FadeIn(T("simple: 2 x less", 4.4, .3, 38, BAD)))

    def p_trust_14(self, t):
        self.show([FadeIn(self.num(5, "a second opinion"))], rt=.1)
        t.at("in another way", FadeIn(self.block("quaternion", (-3.4, .3), EST, 4.4, 1.4, 50)))
        t.at("with a matrix", FadeIn(self.block("matrix", (3.4, .3), PLACE, 4.4, 1.4, 50)), FadeIn(T("=", 0, .3, 80, BEST)))
        t.at("with the Mars helicopter", FadeIn(T("Mars helicopter: two programs, too", 0, -1.6, 46, GREY_A)))

    def p_trust_15(self, t):
        self.show([], rt=.1)
        t.at("passes all of the five", *[FadeIn(self.block(str(i + 1), (-4.4 + 2.2 * i, .9), BEST, 1.5, 1.5, 60)) for i in range(5)])
        t.at("Is it right now", FadeIn(T("so it's right?", 0, -1.2, 64, EST)))

    def p_trust_16(self, t):
        self.show([], rt=.1)
        t.at("solves your equations", FadeIn(self.card(["your equations", "solved correctly"], (-3.5, .3, 0), 5.6, 46, BEST)))
        t.at("called verification", FadeIn(T("verification", -3.5, 1.9, 54, BEST)))
        t.at("fits reality", FadeIn(self.card(["the real drone", "behaves like that"], (3.5, .3, 0), 5.6, 46, EST)))
        t.at("called validation", FadeIn(T("validation", 3.5, 1.9, 54, EST)))
        t.at("you need the real vehicle", FadeIn(T("needs a real flight", 3.5, -1.5, 46, EST)))

    def p_trust_17(self, t):
        self.show([], rt=.1)
        t.at("Verification asks", FadeIn(T("verification: solved correctly?", 0, 1.5, 52, BEST)))
        t.at("Validation asks", FadeIn(T("validation: the right equations?", 0, .5, 52, EST)))
        t.at("known answers", FadeIn(T("known answers", -3.2, -1.2, 50, BEST)))
        t.at("you need a flight", FadeIn(T("a flight", 3.2, -1.2, 50, EST)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.1)
        t.at("North, east, down", FadeIn(self.ned((-5.4, .5), 1.6)))
        t.at("forward, right, down", FadeIn(self.frd((-.9, .5), 1.6)))
        t.at("three small sensors", *[FadeIn(self.sensor(4.2 + 1.0 * (i - 1), .3, True, .8)) for i in range(3)])

    def p_recap_2(self, t):
        s = self.state_(x=-6.0)
        self.show([], rt=.1)
        t.at("thirteen numbers", *[FadeIn(m) for m in s])
        t.at("Newton stands", FadeIn(T("Newton: the ground", 3.7, 1.3, 42, WORLD)))
        t.at("Euler rides", FadeIn(T("Euler: on board", 3.7, .5, 42, BODY_)))
        t.at("through the roof", FadeIn(self.drone((3.6, -1.7), 20, .7)), FadeIn(self.roof((3.6, -1.7), 20, 1.2, PUSH, .7)))

    def p_recap_3(self, t):
        f, b, r, a = self.mix(-.1)
        self.show([], rt=.1)
        t.at("Four propellers", FadeIn(self.over((-4.4, -.1), .8)))
        t.at("The mixer writes", FadeIn(b), FadeIn(r), FadeIn(a[1]))
        t.at("one column for each", *[FadeIn(c) for c in self.columns(b, 4)])

    def p_recap_4(self, t):
        self.show([], rt=.1)
        self.rows(t, [("It hovers", "1  it hovers", BEST), ("it falls", "2  it falls", BEST), ("it keeps", "3  it keeps what stays", BEST), ("shrinks by sixteen", "4  error: 1/16", BEST), ("a second program", "5  a second program", BEST)], -3.0, 1.9, .95, 50, True)

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("five functions", FadeIn(self.card(["5 functions"], (0, 1.5, 0), 5.0, 54, BEST)))
        t.at("one row of the mixer", FadeIn(self.card(["D1", "a row of the mixer"], (-3.4, -.9, 0), 5.2, 46, EST)))
        t.at("how strongly a drone", FadeIn(self.card(["D2", "lean and speed up"], (3.4, -.9, 0), 5.2, 46, EST)))

    def p_recap_6(self, t):
        self.show([FadeIn(self.drone((-3.6, .4), 8, 1.0))], rt=.2)
        t.at("into the wall", FadeIn(self.vec((-1.7, .5), 0, 1.2, BAD, 11)), FadeIn(ok(Rectangle(width=.6, height=3.4, stroke_width=0, fill_color="#8a6a5a", fill_opacity=1).move_to([0, .2, 0]))))
        self.rows(t, [("we give it eyes", "eyes", PLACE), ("a sense of balance", "balance", EST), ("a pilot", "a pilot", BEST)], 3.6, 1.6, 1.1, 58)
        t.at("may ever look", FadeIn(T("nobody sees the true numbers", 0, -2.3, 48, GREY_A)))
