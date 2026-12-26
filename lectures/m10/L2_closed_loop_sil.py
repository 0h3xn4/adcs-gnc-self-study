"""m10.L2 - Closed-loop software-in-the-loop: the pictures.

The words are in L2_closed_loop_sil.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py).

The curves are the stored results of a simulation of our own drone (0.8 kg, 250 steps in a second, our own gains and sensors);
its code isn't here on purpose, because the learner writes such a simulation (module rule: no reference solution). The key
numbers were computed again on their own, see L2_closed_loop_sil.verification.md.

Examiner rule: not shown are the formula for the error with a wrong mass (D3), the tilt error with a gyro bias and what k means
as a time (D4), how to choose gains, the exact way to build the heading, the entries of the mixer, and what the estimator does
while the drone accelerates (notebook question).
Conventions of the lesson: N = north, east, down; B = forward, right, down; q = q_BN, scalar last; specific force f = a - g.
Sources: L2_closed_loop_sil.sources.md.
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
# Stored results: first time, step (s), values. Heights and places in cm, angles in degrees, "gyro_away" in m.
_RUN = {
    "heavy0": (0, 0.4, "0 4.7 12.1 18 21.6 23.4 24.2 24.5 24.6 24.6 24.6 24.5 24.6 24.6 24.5 24.5 24.5 24.5 24.5 24.5 24.5 24.5 24.5 24.6 24.5 "
        "24.6 24.5 24.5 24.5 24.5 24.6 24.6 24.5 24.5 24.4 24.4 24.4 24.4 24.5 24.5 24.5 24.6 24.5 24.5 24.5 24.5 24.5 24.5 "
        "24.5 24.5 24.4"),
    "heavy1": (0, 0.4, "0 4.7 12.1 17.8 21.2 22.6 22.9 22.6 22.1 21.5 20.8 20 19.4 18.8 18.1 17.6 17 16.5 15.9 15.4 14.9 14.5 14 13.6 13.2 "
        "12.8 12.3 11.9 11.5 11.2 10.9 10.5 10.2 9.8 9.4 9.1 8.8 8.6 8.3 8.1 7.8 7.6 7.4 7.1 6.8 6.6 6.4 6.2 6 5.8 5.6"),
    "heavy1b": (20, 1, "5.6 5.2 4.8 4.5 4 3.8 3.5 3.3 3 2.7 2.5 2.3 2.2 2 1.9 1.7 1.6 1.5 1.3 1.2 1"),
    "acc": (0, 0.1, "0 0.1 0.3 0.6 0.7 0.2 0.4 0.6 0.8 0.8 0.8 0.6 0.4 1.1 1.6 1.8 1.4 0.6 1.3 2.5 3.4 3.3 2.3 1.2 3 4.8 5.7 5.1 3.5 3 5.7 "
        "8.6 10.1 9.1 5.9 5.3 10.7 15.8 17.6 15 8.7 8 18.7 28.1 31.2 26.3 12.9 4.8 22.1 39.9 53.8"),
    "gyro_down": (0, 2, "0 1.5 3 4.5 5.9 7.3 8.8 10.1 11.5 12.9 14.4 15.8 17.2 18.5 20 21.4 23 24.5 26 27.5 28.8 30.2 31.7 33.3 34.7 36.1 37.5 "
        "39.1 40.7 42.3 43.8"),
    "gyro_away": (0, 2, "0 0 0.1 0.1 0.2 0.2 0.2 0.3 0.3 0.3 0.3 0.3 0.3 0.3 0.3 0.4 0.4 0.4 0.7 2.5 6.6 14.1 26.1 43.6 67.9 100.1 141.2 192.4 "
        "255.2 330.8 420.6"),
    "both_down": (0, 1, "0 0.49 0.64 0.78 0.79 0.73 0.77 0.81 0.84 0.69 0.77 0.83 0.77 0.83 0.71 0.84 0.7 0.73 0.87 0.73 0.85 0.76 0.68 0.82 "
        "0.8 0.81 0.71 0.74 0.84 0.96 0.73 0.91 0.87 0.75 0.83 0.8 0.79 0.91 0.82 0.74 0.68 0.78 0.8 0.9 0.66 0.82 0.9 0.86 "
        "0.84 0.76 0.75 0.75 0.91 0.84 0.96 0.82 0.87 0.87 0.97 0.82 0.87"),
    "yaw": (0, 2, "0 0.8 1.5 2.1 2.9 3.5 4 4.5 5.1 5.8 6.4 7.1 8 8.7 9.4 10 10.9 11.5 12 12.6 13.3 14 14.6 15.3 16 16.7 17.3 18 18.8 19.6 "
        "20.3"),
    "step": (0, 0.08, "0 0.1 1.1 3.8 8.5 14.9 22.8 31.6 40.8 50.1 59.1 67.5 75 81.6 87.1 91.7 95.3 97.9 99.8 101 101.6 101.7 101.5 101.1 "
        "100.5 99.9 99.2 98.6 98 97.6 97.3 97.1 97.1 97.1 97.3 97.6 97.9 98.2 98.6 99.1 99.5 99.9 100.3 100.7 101.1 101.5 101.8 "
        "102 102.3 102.5 102.7"),
    "late150": (0, 0.1, "0 0.1 0.1 0.1 0 0 0 0 0 0 0 0 0 -0.1 -0.1 -0.1 -0.1 0 0 0.1 0.1 0.1 0 0 0 0 0 0 0 0 0 -0.1 -0.1 -0.1 -0.1 -0.1 -0.1 0 "
        "0 0 0 0 0 0 0 0.1 0 0.1 0.1 0.1 0 0 0 0 -0.1 -0.2 -0.2 -0.2 -0.2 -0.1 0 0.1 0.2 0.2 0.2 0.2 0.1 0.1 0 0.1 0.1 0.1 0.1 "
        "0.1 0 0 -0.1 -0.2 -0.2 -0.2 -0.3 -0.1 0 0 0.1 0.1 0.1 0 0 0.1 0 0 0 0 0 0 0 -0.1 -0.1 -0.1 0 0.1 0 0 0.1 0.1 0.1 0 0 0 "
        "0.1 0.1 0 0 0 -0.1 -0.1 0 -0.1 0 -0.1 -0.1 -0.1 -0.1 -0.1 -0.1 -0.1"),
    "late300": (0, 0.1, "0 0.1 0.1 0.1 0 0 0 0 0 0 0 0 0 -0.1 -0.1 -0.1 -0.1 0 0 0.1 0.1 0.1 0 0 0 0 0 0 0 0 0 -0.1 -0.1 -0.1 -0.1 -0.1 -0.1 0 "
        "0 0 0 0 0 0 0.1 0.1 0.1 0.1 0.1 0.1 0.1 0 0 0 -0.1 -0.2 -0.3 -0.4 -0.4 -0.4 -0.4 -0.3 -0.1 0.1 0.3 0.4 0.7 0.7 0.8 0.9 "
        "0.9 0.7 0.7 0.4 0.1 -0.4 -0.8 -1.3 -1.7 -1.9 -2.1 -2.2 -1.9 -1.4 -0.8 -0.1 0.8 1.7 2.7 3.5 4.1 4.5 4.4 4 3.1 1.8 0.2 "
        "-1.7 -3.8 -5.7 -7.5 -8.8 -9.6 -9.6 -8.8 -6.9 -4.1 -0.6 3.2 7.3 11.3 15 18.2 20.5 21.3 19.9 16 10.2 4.2 -0.5 -3.8 -6.3 "
        "-8.6 -10.7 -13.4 -16.4 -19.5"),
    "hover_x": (0, 0.25, "0 0 -0.1 -0.3 -0.4 -0.4 -0.5 -0.4 -0.4 -0.5 -0.6 -0.8 -0.9 -1 -1 -0.9 -0.8 -0.8 -0.7 -0.8 -0.8 -0.9 -1 -0.9 -0.8 -0.7 "
        "-0.6 -0.5 -0.5 -0.6 -0.8 -0.9 -1.1 -1.1 -1.1 -1.1 -0.9 -0.6 -0.5 -0.4 -0.3 -0.3 -0.3 -0.3 -0.3 -0.3 -0.4 -0.5 -0.6 "
        "-0.6 -0.5 -0.4 -0.2 0 0 0 0.1 0 -0.1 -0.2 -0.2 -0.2 -0.1 -0.2 -0.2 -0.3 -0.3 -0.2 -0.1 -0.1 0 0 -0.1 -0.2 -0.3 -0.3 "
        "-0.3 -0.4 -0.6 -0.6 -0.6"),
    "hover_y": (0, 0.25, "0 0 -0.1 -0.4 -0.7 -1.2 -1.6 -1.9 -2.1 -2.3 -2.6 -2.8 -3.1 -3.2 -3.2 -3.1 -3 -3 -2.9 -2.9 -2.8 -2.7 -2.6 -2.6 -2.6 "
        "-2.6 -2.6 -2.6 -2.5 -2.4 -2.4 -2.4 -2.5 -2.5 -2.4 -2.3 -2.2 -2.1 -2 -2 -2 -2 -2.1 -2.1 -2 -1.9 -1.9 -1.8 -1.7 -1.6 "
        "-1.6 -1.6 -1.7 -1.7 -1.8 -1.7 -1.6 -1.4 -1.3 -1.3 -1.5 -1.6 -1.5 -1.3 -1 -0.9 -0.8 -0.9 -0.9 -1 -0.9 -0.9 -0.8 -0.9 "
        "-1.1 -1.3 -1.2 -1.1 -0.8 -0.7 -0.6"),
    "hover_z": (0, 0.25, "0 0 0.1 0.1 0.1 0 0 0 0 -0.1 -0.1 -0.1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -0.1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 "
        "0 0 0 0 -0.1 -0.1 -0.1 -0.1 -0.1 -0.1 0 0 0 0 0 0 0.1 0 0 0 0 -0.1 0 0 0 -0.1 -0.1 0 0 -0.1 -0.1"),
}


def run(name):
    a, h, v = _RUN[name]
    y = np.array(v.split(), float)
    return a + h * np.arange(len(y)), y


HEAVY0, HEAVY1, HEAVY1B = run("heavy0"), run("heavy1"), run("heavy1b")
HEAVY1 = np.concatenate([HEAVY1[0], HEAVY1B[0][1:]]), np.concatenate([HEAVY1[1], HEAVY1B[1][1:]])
STEP, LATE, SOON, ACC, DRIFT, AWAY, BOTH, YAW = (run(n) for n in ("step", "late300", "late150", "acc", "gyro_down", "gyro_away", "both_down", "yaw"))
HOVER = [run("hover_" + c) for c in "xyz"]
assert 24 < HEAVY0[1][-1] < 25 and 5.5 < HEAVY1[1][50] < 6 and HEAVY1[1][-1] == 1.0
assert np.interp(10, *DRIFT) == 7.3 and np.interp(30, *DRIFT) == 21.4 and AWAY[1][15] < .5 and 410 < AWAY[1][-1] < 430
assert BOTH[1].max() < 1 and 20 < YAW[1][-1] < 20.6
assert 3.0 < max(np.abs(y[12:]).max() for _, y in HOVER) < 3.3
_in = STEP[0][np.abs(STEP[1] - 100) > 15][-1]
assert _in < 1.1 and STEP[1].max() < 105                       # settled after 1.1 s; the largest value (104) comes after 4 s
assert np.abs(SOON[1]).max() < .4 and 20 < np.abs(LATE[1]).max() < 22 and abs(LATE[0][np.argmax(np.abs(LATE[1]) > 15)] - 11) < .3
assert f"{.88 / .8 - 1:.0%}" == "10%"


class Lecture(DronePictures, LandingPictures, ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "wall.3": "NASA does that, too",
        "chain.3": "each step: its own controller",
        "point.2": "Newton answers both",
        "point.7": "a small trap",
        "feel.1": "who measures the attitude?",
        "rules.3": "a sentence with a number in it",
        "rules.6": "two good habits",
    }

    # ============================================================ shared pictures
    def heli(self, at, deg=0, k=1.0):
        """The small helicopter from the side."""
        o = np.zeros(3)
        g = VGroup(Line(o, [0, 1.0, 0], color=GREY_B, stroke_width=9 * k), Line([-1.7, .75, 0], [1.7, .75, 0], color=EST, stroke_width=9 * k), Line([-1.7, 1.0, 0], [1.7, 1.0, 0], color=EST, stroke_width=9 * k),
                   Square(.8, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to(o))
        for x in (-1, 1):
            g.add(Line([.3 * x, -.3, 0], [1.0 * x, -1.0, 0], color=GREY_B, stroke_width=7 * k))
        return ok(g.scale(k, about_point=o).rotate(-deg * D, about_point=o).shift(pic(at)))

    def photo(self, at, s="", c=PLACE, k=1.0, x=.5):
        """A picture of the ground with a stone in it."""
        g = VGroup(Rectangle(width=1.7, height=1.2, color=c, stroke_width=6, fill_color="#5a3322", fill_opacity=1), Circle(.16, stroke_width=0, fill_color="#d9a47c", fill_opacity=1).move_to([1.3 * x - .65, -.1, 0]))
        if s:
            g.add(T(s, 0, -1.0, 40, c))
        return ok(g.scale(k).shift(pic(at)))

    def levels(self, y=.4, on=4, size=34, w=2.5):
        b, a = self.chain(["position", "attitude", "rate", "propellers"], y, -5.1, 5.1, w, 1.2, size, [PLACE, EST, RATE, PUSH])
        return b[:on], a[:max(0, on - 1)]

    def loop_(self, y=0.4, hide=""):
        """Two worlds: the simulator, the software and what goes between them."""
        s = self.block("the drone", (-3.9, y), PLACE, 3.4, 1.7, 44)
        f = self.block("the software", (3.9, y), EST, 3.4, 1.7, 40)
        up = self.bow([[-3.9, y + .9, 0], [-3.0, y + 2.0, 0], [3.0, y + 2.0, 0], [3.9, y + .9, 0]], MEAS)
        dn = self.bow([[3.9, y - .9, 0], [3.0, y - 2.0, 0], [-3.0, y - 2.0, 0], [-3.9, y - .9, 0]], PUSH)
        return s, f, up, dn

    @staticmethod
    def bow(p, color):
        """A curve with an arrow head: start, two handles, end (the end is vertical)."""
        a, b, c, d = (np.array(q, float) for q in p)
        u = .3 * np.sign(d[1] - c[1]) * UP
        return ok(VGroup(CubicBezier(a, b, c - u, d - u, color=color, stroke_width=8), Polygon(d, d - u + .17 * LEFT, d - u + .17 * RIGHT, stroke_width=0, fill_color=color, fill_opacity=1)))

    def wall_(self, x=0.0, y0=-2.4, y1=2.2):
        g = VGroup()
        n = int((y1 - y0) / .46)
        for i in range(n):
            for j in range(2):
                g.add(Rectangle(width=.5, height=.4, color="#7a4a34", stroke_width=3, fill_color="#b56b4a", fill_opacity=1).move_to([x - .26 + .52 * j + (.13 if i % 2 else -.13), y0 + .23 + .46 * i, 0]))
        return ok(g)

    def ball(self, at, up=0.0, k=1.0, deg=0.0):
        """A ball between two springs in a box. up > 0: something pushes the box up, the ball hangs lower."""
        o = np.zeros(3)
        y = -.55 * up

        def spring(a, b):
            n = 9
            return VMobject(color=GREY_A, stroke_width=5).set_points_as_corners([[(0 if i in (0, n) else .16 * (-1) ** i), a + (b - a) * i / n, 0] for i in range(n + 1)])
        g = VGroup(RoundedRectangle(width=1.8, height=3.0, corner_radius=.15, color=WHITE, stroke_width=6, fill_color="#10141b", fill_opacity=1), spring(1.5, y + .3), spring(-1.5, y - .3),
                   Circle(.3, stroke_width=0, fill_color=MEAS, fill_opacity=1).move_to([0, y, 0]))
        return ok(g.scale(k, about_point=o).rotate(-deg * D, about_point=o).shift(pic(at)))

    def table_(self, x=-3.4, y=-1.1, w=4.0):
        return ok(VGroup(Line([x - w / 2, y, 0], [x + w / 2, y, 0], color="#c89b5a", stroke_width=14), *[Line([x + s * w * .4, y, 0], [x + s * w * .4, y - 1.4, 0], color="#c89b5a", stroke_width=10) for s in (-1, 1)]))

    def swing_(self, d, at, f, k=1.0, T_=2.5):
        """Move the drone d with the lean f(share)."""
        return self.go(d, lambda s: self.drone(at, f(s), k))

    # ============================================================ opening
    def p_open_1(self, t):
        h = self.heli((-2.6, .5), 0, .9)
        self.show([FadeIn(self.ground(-2.3, color="#a0522d")), FadeIn(h), FadeIn(T("Mars, May 2021", 3.7, 2.0, 46, GREY_A))], rt=.2)
        t.at("ten metres above", FadeIn(ok(DoubleArrow([-5.0, -2.2, 0], [-5.0, .2, 0], buff=0, color=PLACE, stroke_width=7, tip_length=.25))), FadeIn(T("10 m", -5.9, -1.0, 44, PLACE)))
        t.at("fifty four seconds", FadeIn(T("54 s: all fine", 3.7, .6, 50, BEST)))
        t.at("begins to swing", FadeIn(T("then it swings", 3.7, -.6, 50, BAD)), self.go(h, lambda s: self.heli((-2.6 + .5 * np.sin(4 * PI * s), .5), 21 * s * np.sin(4 * PI * s), .9)), rt=3)

    def p_open_2(self, t):
        self.show([FadeIn(self.heli((-3.4, .2), 22, 1.0)), FadeIn(ok(DashedLine([-3.4, -1.9, 0], [-3.4, 2.2, 0], color=GREY_B, stroke_width=5)))], rt=.3)
        t.at("twenty degrees", FadeIn(T("more than 20°", 2.9, 1.3, 58, BAD)))
        t.at("The Earth is far away", FadeIn(T("help from the Earth:", 2.9, -.3, 44, GREY_A)), FadeIn(T("minutes too late", 2.9, -1.1, 50)))

    def p_open_3(self, t):
        self.show([FadeIn(T("what was broken?", 0, 1.9, 56, EST))], rt=.2)
        for cue, s, x in (("A motor", "a motor?", -4.2), ("A blade", "a blade?", 0), ("The wind", "the wind?", 4.2)):
            t.at(cue, FadeIn(T(s, x, 0, 54)), rt=.5)

    def p_open_4(self, t):
        self.show([FadeIn(self.photo((-5.4 + 2.15 * i, .9), str(i + 1), PLACE, 1.0, .85 - .14 * i)) for i in range(6) if i != 2], rt=.1)
        t.at("got lost", FadeIn(self.x_((-1.1, .9), BAD, .5, 14)))
        t.at("carried the wrong time", FadeIn(ok(Line([.3, -.65, 0], [6.1, -.65, 0], color=BAD, stroke_width=7))), FadeIn(T("wrong time", 3.2, -1.1, 42, BAD)))
        t.at("this picture is from now", FadeIn(T("it thinks: now", -3.2, -2.2, 48, EST)))
        t.at("a bit older", FadeIn(T("in truth: older", 3.2, -2.2, 48, BAD)))

    def p_open_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("looked at an old picture", "an old picture", PLACE), ("corrected an error", "corrects an old error", EST), ("made a new error", "makes a new one", BAD)], -3.6, 1.5, 1.3, 42)
        t.at("corrected that one", FadeIn(ok(CurvedArrow([-1.15, -1.2, 0], [-1.15, 1.6, 0], color=BAD, stroke_width=8, angle=1.2))))
        t.at("Only its idea", FadeIn(T("motors: fine", 3.7, 1.2, 46, BEST)), FadeIn(T("computer: fine", 3.7, .3, 46, BEST)), FadeIn(T("its idea: wrong", 3.7, -.9, 48, BAD)))

    def p_open_6(self, t):
        self.show([FadeIn(self.ground(-2.0, -6.5, .2, "#a0522d")), FadeIn(self.heli((-3.6, -1.2), 0, .8))], rt=.2)
        t.at("five metres from", FadeIn(self.x_((-1.0, -1.7), BEST, .2)), FadeIn(T("5 m", -1.6, -.9, 42)))
        t.at("never sees the world", FadeIn(T("a controller", 3.4, 1.5, 46, GREY_A)), FadeIn(T("never sees the world", 3.4, .7, 46)))
        t.at("what its sensors tell", FadeIn(T("only its sensors", 3.4, -.6, 50, MEAS)))

    def p_open_7(self, t):
        self.show([FadeIn(self.drone((-3.8, .4), 0, 1.0))], rt=.2)
        t.at("leaned by one degree", FadeIn(T("alone: it slides away", -3.4, -1.4, 40, BAD)))
        self.rows(t, [("chain of controllers", "4 controllers", EST), ("two bad sensors", "2 bad sensors", MEAS), ("a program that makes", "1 clever filter", BEST)], 3.2, 1.3, 1.25, 52)

    def p_open_8(self, t):
        self.goals(t, ["flight software in a simulator, no cheating", "4 controllers in a row", "why an accelerometer can't feel down", "our drone gets the illness from Mars"],
                   ["be able to build", "four controllers in a row", "why an accelerometer", "the illness from Mars"], "After this lecture", 44, .55)

    # ============================================================ 1 - two worlds
    def p_wall_1(self, t):
        self.show([FadeIn(T("software in the loop", 0, 2.0, 60, EST))], rt=.3)
        t.at("take the flight software", FadeIn(self.block("flight software", (3.4, -.2), EST, 4.0, 1.7, 40)))
        t.at("with the simulator", FadeIn(self.block("simulator", (-3.4, -.2), PLACE, 4.0, 1.7, 44)), FadeIn(ok(DoubleArrow([-1.3, -.2, 0], [1.3, -.2, 0], buff=0, color=WHITE, stroke_width=8, tip_length=.28))))
        t.at("instead of a real", FadeIn(self.drone((-3.4, -2.2), 0, .55)), FadeIn(self.x_((-3.4, -2.2), BAD, .5, 12)))

    def p_wall_2(self, t):
        s, f, up, dn = self.loop_(.1)
        self.show([FadeIn(f)], rt=.3)
        t.at("how strongly each", Create(dn), FadeIn(T("4 pushes", 0, -1.25, 42, PUSH)))
        t.at("what the drone does", FadeIn(s))
        t.at("what the sensors", Create(up), FadeIn(T("measurements", 0, 1.45, 42, MEAS)))
        t.at("that's the loop", FadeIn(T("the loop", 0, .1, 54)))

    def p_wall_3(self, t):
        self.show([], rt=.1)
        pc = lambda x, y, k=1.0, c=WHITE: ok(VGroup(RoundedRectangle(width=1.5, height=1.0, corner_radius=.08, color=c, stroke_width=6, fill_color="#16304a", fill_opacity=1), Line([-.5, -.75, 0], [.5, -.75, 0], color=c, stroke_width=7)).scale(k).shift(pic((x, y))))  # noqa: E731
        t.at("expensive test bench", FadeIn(self.block("the real computer", (-3.6, 1.2), PUSH, 5.0, 1.3, 40)))
        t.at("wait for their turn", FadeIn(T("one, and a queue", -3.6, -.2, 42, GREY_A)), *[FadeIn(self.man_((-5.0 + .95 * i, -1.7))) for i in range(4)])
        t.at("on each desk", *[FadeIn(pc(2.2 + 1.7 * (i % 3), 1.2 - 1.55 * (i // 3), .85, PLACE)) for i in range(6)])
        t.at("hunt for mistakes", FadeIn(T("hunt mistakes all day", 3.7, -2.0, 42, BEST)))

    def man_(self, at, k=1.0, c=GREY_B):
        return ok(VGroup(Circle(.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, .55, 0]), RoundedRectangle(width=.5, height=.8, corner_radius=.2, stroke_width=0, fill_color=c, fill_opacity=1).move_to([0, -.1, 0])).scale(k).shift(pic(at)))

    def p_wall_4(self, t):
        self.show([], rt=.1)
        t.at("The drone, and its pilot", FadeIn(self.card([Text("drone:  p, v, q, w, mass", font=MONO, font_size=40, color=PLACE), Text("pilot:  ...", font=MONO, font_size=40, color=EST)], (0, .4, 0), 9.0, 40)))
        t.at("in the same file", FadeIn(T("one file", 0, 2.2, 48, GREY_A)))
        t.at("temptation", FadeIn(T("the temptation?", 0, -1.8, 58, EST)))

    def p_wall_5(self, t):
        s, f = self.block("the truth", (-4.2, .8), PLACE, 3.2, 1.5, 46), self.block("the pilot", (4.2, .8), EST, 3.2, 1.5, 46)
        self.show([FadeIn(s), FadeIn(f)], rt=.2)
        t.at("one variable away", FadeIn(ok(arrow2([-2.5, .8, 0], [2.5, .8, 0], BAD, sw=13, tip=.35))), FadeIn(T("true position", 0, 1.4, 42, BAD)))
        t.at("the flight looks wonderful", FadeIn(T("looks wonderful", -3.2, -1.3, 48)))
        t.at("it proves nothing", FadeIn(T("proves nothing", 3.2, -1.3, 48, BAD)))

    def p_wall_6(self, t):
        self.show([FadeIn(self.wall_())], rt=.3)
        t.at("the true world", FadeIn(self.drone((-3.8, .9), 0, .95)), FadeIn(T("the true drone", -3.8, -.6, 44, PLACE)))
        t.at("the flight software", FadeIn(self.block("software", (3.8, .7), EST, 3.0, 1.5, 46)))
        t.at("only one thing", FadeIn(ok(arrow2([-1.7, -1.4, 0], [2.2, -1.4, 0], MEAS, sw=12, tip=.32))), FadeIn(T("measurements", -4.1, -1.4, 40, MEAS)))
        t.at("They come late", FadeIn(T("late, noisy, a bit wrong", 3.9, -2.2, 34, BAD)))

    def p_wall_7(self, t):
        self.show([FadeIn(self.wall_())], rt=.1)
        t.at("from the data sheet", FadeIn(self.card(["it believes", "0.80 kg"], (3.7, .4, 0), 3.8, 52, EST)))
        t.at("its own mass", FadeIn(self.card(["it is", "0.88 kg"], (-3.7, .4, 0), 3.8, 52, PLACE)))
        t.at("two sets of numbers", FadeIn(T("two sets of numbers", -4.0, -1.8, 38)), FadeIn(T("never share them", 3.7, -1.8, 42, BAD)))

    def p_wall_8(self, t):
        self.show([], rt=.1)
        c = self.card(["solutions"], (-1.9, .1, 0), 2.5, 38, BEST)
        t.at("the examiner", FadeIn(self.table_(0, -.6, 7.0)), FadeIn(self.man_((-4.3, .3), 1.6, PLACE)), FadeIn(c))
        t.at("the student", FadeIn(self.man_((4.3, .3), 1.6, EST)))
        t.at("on the wrong side", FadeOut(c), FadeIn(self.card(["solutions"], (1.9, .1, 0), 2.5, 38, BAD)))
        t.at("worth nothing", FadeIn(T("the grade is worth nothing", 0, 1.9, 50, BAD)))

    # ============================================================ 2 - the chain
    def p_chain_1(self, t):
        self.show([FadeIn(self.over((-3.6, -.7), .9, 0, False))], rt=.3)
        t.at("one metre to the north", FadeIn(ok(DashedLine([-3.6, .6, 0], [-3.6, 2.3, 0], color=WORLD, stroke_width=9).add_tip(tip_length=.28, tip_width=.28))), FadeIn(T("1 m north", -1.9, 1.7, 44, WORLD)))
        t.at("none of them pushes", FadeIn(T("4 propellers:", 3.3, .9, 48)), FadeIn(T("none pushes north", 3.3, .1, 48, BAD)))
        t.at("Where do you start", FadeIn(T("where to start?", 3.3, -1.4, 52, EST)))

    def p_chain_2(self, t):
        self.show([FadeIn(T("the wish: go north", 0, 2.1, 48, GREY_A))], rt=.2)
        names, cols = ["push north", "lean", "turn", "turning force"], [PLACE, EST, RATE, PUSH]
        b, a = self.chain(names, .3, -5.0, 5.0, 2.7, 1.3, 32, cols)
        t.at("I need an acceleration", FadeIn(b[0]))
        t.at("the drone has to lean", FadeIn(a[0]), FadeIn(b[1]))
        t.at("it has to turn", FadeIn(a[1]), FadeIn(b[2]))
        t.at("it needs a turning force", FadeIn(a[2]), FadeIn(b[3]))
        t.at("the propellers can do", FadeIn(T("the propellers can!", 3.9, -1.3, 42, BEST)))

    def p_chain_3(self, t):
        self.show([], rt=.1)
        w = ["wants an\nacceleration", "wants an\nattitude", "wants\na rate", "wants a\nturning force"]
        cue = ["looks at the position", "turns this into an attitude", "it asks for a rate", "it asks for a turning force"]
        names = ["position", "to attitude", "attitude", "rate"]
        b, a = self.chain(names, .8, -5.0, 5.0, 2.6, 1.2, 36, [PLACE, PLACE, EST, RATE])
        for i in range(4):
            t.at(cue[i], FadeIn(b[i]), *([FadeIn(a[i - 1])] if i else []), FadeIn(T(w[i], -5.0 + 10 / 3 * i, -.75, 36, GREY_A)))
        t.at("called a cascade", FadeIn(T("a cascade", 0, -2.2, 58, EST)))

    def p_chain_4(self, t):
        self.show([], rt=.1)
        rows = [("The boss says", "“be there”", PLACE), ("we have to lean", "“lean”", EST), ("turn faster", "“turn faster”", RATE), ("the last one just", "works", PUSH)]
        for i, (cue, s, c) in enumerate(rows):
            y = 1.75 - 1.3 * i
            t.at(cue, FadeIn(self.man_((-4.4 + 1.6 * i, y - .05), 1.0, c)), FadeIn(T(s, -4.4 + 1.6 * i + 1.1 + .1 * len(s), y, 46, c)))
        t.at("only talks to the next", *[FadeIn(ok(arrow2([-3.95 + 1.6 * i, 1.2 - 1.3 * i, 0], [-3.2 + 1.6 * i, .82 - 1.3 * i, 0], WHITE, sw=6, tip=.2))) for i in range(3)])

    def p_chain_5(self, t):
        self.show([], rt=.1)
        t.at("one large controller", FadeIn(self.block("one large controller", (0, 1.1), WHITE, 6.6, 1.7, 46)), FadeIn(self.vec((-5.9, 1.1), 0, 2.4, PLACE)), FadeIn(self.vec((3.5, 1.1), 0, 2.4, PUSH)))
        t.at("What do you win", FadeIn(T("why four levels?", 0, -1.2, 60, EST)))

    def p_chain_6(self, t):
        d = self.drone((-3.8, .4), 0, 1.0)
        self.show([FadeIn(d)], rt=.2)
        t.at("A gust of wind", *[FadeIn(self.vec((-6.5, .9 - .6 * i), 0, 1.0, PLACE, 8)) for i in range(3)], self.go(d, lambda s: self.drone((-3.8, .4), 14 * s, 1.0)))
        t.at("it's repaired", self.go(d, lambda s: self.drone((-3.8, .4), 14 * (1 - s), 1.0)), FadeIn(T("the gyro: at once", 3.2, 1.2, 48, RATE)))
        t.at("The boss never", FadeIn(T("the boss: no idea", 3.2, .1, 48, PLACE)))
        t.at("each controller on its own", FadeIn(T("each one: simple", 3.2, -1.2, 48, BEST)))

    def p_chain_7(self, t):
        self.show([], rt=.1)
        t.at("much faster", FadeIn(T("the condition: inner = faster", 0, 2.0, 50, EST)))
        x = np.linspace(0, 1, 300)
        w = lambda y, n, c, a: ok(VMobject(color=c, stroke_width=7).set_points_as_corners([[-3.2 + 8.6 * s, y + a * np.sin(2 * PI * n * s), 0] for s in x]))  # noqa: E731
        t.at("The book has", FadeIn(T("outer", -4.9, .4, 46, PLACE)), Create(w(.4, 1.5, PLACE, .5)))
        t.at("ten times faster", FadeIn(T("inner", -4.9, -1.3, 46, RATE)), Create(w(-1.3, 15, RATE, .5)), FadeIn(T("10 times faster", 1.1, -2.4, 46, RATE)))

    def p_chain_8(self, t):
        self.show([], rt=.1)
        t.at("the wish is fulfilled", FadeIn(self.block("position", (-4.4, .8), PLACE, 2.9, 1.4, 44)))
        t.at("lean by five degrees", FadeIn(ok(arrow2([-2.8, .8, 0], [1.0, .8, 0], WHITE, sw=8, tip=.26))), FadeIn(T("“lean 5°”", -.9, 1.4, 44)))
        t.at("and it leans", FadeIn(self.drone((3.4, .7), 5, 1.0)))
        t.at("true enough", FadeIn(T("not quite true, but true enough", 0, -1.2, 46, GREY_A)))
        t.at("as if the inner one", FadeIn(T("design it as if the inside is perfect", 0, -2.2, 44, BEST)))

    def p_chain_9(self, t):
        b, a = self.levels(.6)
        self.show([*[FadeIn(m) for m in b], *[FadeIn(m) for m in a]], rt=.2)
        t.at("Which one do you", FadeIn(T("tune which one first?", 0, -1.3, 58, EST)))

    def p_chain_10(self, t):
        b, a = self.chain(["position", "attitude", "rate"], .8, -4.2, 4.2, 3.0, 1.4, 46, [PLACE, EST, RATE])
        self.show([*[FadeIn(m) for m in b], *[FadeIn(m) for m in a]], rt=.1)
        for cue, x, n, c in (("First the rate", 4.2, "1", RATE), ("Then the attitude", 0, "2", EST), ("only then the position", -4.2, "3", PLACE)):
            t.at(cue, FadeIn(T(n, x, -.7, 80, c)), rt=.6)
        t.at("from the inside to", FadeIn(self.vec((4.2, -1.8), 180, 8.4, BEST, 12)))

    def p_chain_11(self, t):
        b, a = self.levels(.9)
        self.show([], rt=.1)
        t.at("Position, attitude", *[FadeIn(m) for m in b], *[FadeIn(m) for m in a])
        t.at("The inner ones", FadeIn(T("slow", -5.1, -.3, 46, GREY_A)), FadeIn(T("fast", 5.1, -.3, 46, GREY_A)))
        t.at("you tune from", FadeIn(self.vec((5.0, -1.3), 180, 10.0, BEST, 12)), FadeIn(T("tune: from the inside", 0, -2.0, 46, BEST)))

    # ============================================================ 3 - position
    def p_hold_1(self, t):
        d = self.drone((-4.8, .5), 0, .7)
        self.show([], rt=.1)
        t.at("the wanted place", FadeIn(self.x_((1.4, .5), BEST, .25)), FadeIn(T("wanted", 1.4, 1.3, 42, BEST)))
        t.at("the measured place", FadeIn(d), FadeIn(T("measured", -4.8, 1.6, 42, MEAS)))
        t.at("The difference is", FadeIn(ok(DoubleArrow([-3.4, .5, 0], [1.1, .5, 0], buff=0, color=EST, stroke_width=8, tip_length=.28))), FadeIn(T("the error", -1.3, 0, 44, EST)))
        t.at("P, I, and D", FadeIn(T("P", -2.6, -1.7, 90, PUSH)), FadeIn(T("I", 0, -1.7, 90, BEST)), FadeIn(T("D", 2.6, -1.7, 90, RATE)))

    def spring_(self, a, b, y, c=PUSH, n=14):
        return ok(VMobject(color=c, stroke_width=7).set_points_as_corners([[a + (b - a) * i / n, y + (0 if i in (0, n) else .25 * (-1) ** i), 0] for i in range(n + 1)]))

    def p_hold_2(self, t):
        d = self.drone((2.6, .7), 0, .7)
        s = self.spring_(-4.0, 1.25, .7)
        self.show([FadeIn(d), FadeIn(self.x_((-4.2, .7), BEST, .25))], rt=.1)
        t.at("is a spring", FadeIn(s), FadeIn(T("P: a spring", -4.0, -.9, 48, PUSH)))
        f = lambda a: 2.6 - 3.4 * a  # noqa: E731
        t.at("pulls you back", self.go(d, lambda a: self.drone((f(a), .7), 0, .7)), self.go(s, lambda a: self.spring_(-4.0, f(a) - 1.35, .7)), rt=1.5)
        t.at("is a brake", FadeIn(self.vec((.2, .7), 0, 1.6, RATE, 12)), FadeIn(T("D: a brake", 0.4, -.9, 48, RATE)))
        t.at("three times", FadeIn(T("north, east, down", 0, -2.2, 46, WORLD)))

    def p_hold_3(self, t):
        self.show([FadeIn(T("P", -3.2, .7, 130, PUSH)), FadeIn(T("D", 0, .7, 130, RATE))], rt=.2)
        t.at("the I part", FadeIn(T("I ?", 3.4, .7, 130, BEST)))
        t.at("part for", FadeIn(T("what for?", 0, -1.6, 54, EST)))

    def p_hold_4(self, t):
        d, f, g = self.drone((-3.4, .8), 0, .9), self.vec((-3.4, 1.0), 90, 1.13, PUSH, 12), self.vec((-3.4, .5), -90, 1.25, PULL, 12)
        self.show([FadeIn(d)], rt=.1)
        t.at("eight hundred grams", FadeIn(T("believed: 0.80 kg", 3.2, 1.6, 48, EST)))
        t.at("ten percent heavier", FadeIn(T("true: 0.88 kg", 3.2, .6, 48, PLACE)))
        t.at("ten percent too small", FadeIn(f), FadeIn(g))
        t.at("The drone sinks", FadeIn(ok(DashedLine([-5.6, .8, 0], [-1.2, .8, 0], color=BEST, stroke_width=5))), self.go(d, lambda s: self.drone((-3.4, .8 - 1.2 * s), 0, .9)), *[m.animate.shift(1.2 * DOWN) for m in (f, g)], rt=1.6)
        t.at("there it stays", FadeIn(T("stays too low", 3.2, -1.2, 50, BAD)))

    def low(self, x1=40, yname="too low (cm)", w=8.6):
        g, P = self.graph((0, x1), (0, 28), (10, 20), xname="time (s)", yname=yname, o=(-5.4, -2.1), w=w, h=4.0)
        return ok(g), P

    def p_hold_5(self, t):
        g, P = self.low(20)
        self.show([FadeIn(g), Create(self.curve(P, *HEAVY0, BAD, 9))], rt=1.0)
        t.at("twenty five centimetres", FadeIn(T("25 cm", 4.9, 1.4, 56, BAD)))
        t.at("The spring is happy", FadeIn(T("forever", 4.9, .5, 46, GREY_A)))
        t.at("derivation D three", FadeIn(T("how much?", 4.9, -.7, 44, EST)), FadeIn(T("D3", 4.9, -1.4, 50, EST)))

    def p_hold_6(self, t):
        g, P = self.low()
        self.show([FadeIn(g), FadeIn(self.curve(P, HEAVY0[0], HEAVY0[1], BAD, 6)), FadeIn(T("without I", 4.9, 1.6, 42, BAD))], rt=.2)
        t.at("adds up the error", FadeIn(T("with I", 4.9, .6, 46, BEST)))
        t.at("finds the missing thrust", Create(self.curve(P, *HEAVY1, BEST, 9)), rt=2.2)
        t.at("twenty seconds, six", FadeIn(Dot(P(20, 5.6), radius=.13, color=WHITE)), FadeIn(T("6 cm", *(P(20, 5.6) + [.5, .55, 0])[:2], 40)))
        t.at("forty seconds, only", FadeIn(Dot(P(40, 1.0), radius=.13, color=WHITE)), FadeIn(T("1 cm", *(P(40, 1.0) + [.1, .75, 0])[:2], 40)))

    def p_hold_7(self, t):
        self.show([], rt=.1)
        t.at("a kilometre away", FadeIn(self.x_((6.0, 1.7), BEST, .22)), FadeIn(self.spring_(-3.2, 5.6, 1.7, PUSH, 34)), FadeIn(T("1 km", 1.4, 2.3, 40, GREY_A)))
        t.at("on its side", FadeIn(self.drone((-4.6, 1.0), 80, .65)))
        t.at("we cut the wish", FadeIn(T("cut the wish", 0, .4, 54, EST)))
        t.at("Sideways, so that", FadeIn(self.drone((-4.4, -1.2), 20, .7)), FadeIn(T("not too much lean", -3.6, -2.5, 40, BEST)))
        t.at("in height", FadeIn(self.drone((3.4, -1.5), 0, .7)), FadeIn(self.roof((3.4, -1.5), 0, .8, PUSH, .7)), FadeIn(T("always some thrust", 3.4, -2.5, 40, BEST)))

    def p_hold_8(self, t):
        self.show([], rt=.1)
        self.rows(t, [("is a spring", "P: a spring", PUSH), ("a brake", "D: a brake", RATE), ("patient accountant", "I: a patient accountant", BEST), ("impossible things", "and limits", EST)], -2.6, 1.6, 1.15, 52, True)

    # ============================================================ 4 - one arrow
    def p_point_1(self, t):
        self.show([], rt=.1)
        t.at("This acceleration, please", FadeIn(T("this acceleration, please", 0, 2.0, 50, PLACE)))
        t.at("How strong", FadeIn(T("how strong?", -3.4, .7, 50, PUSH)), FadeIn(self.drone((-3.4, -1.7), 0, .8)), FadeIn(self.roof((-3.4, -1.7), 0, 1.3, PUSH, .8)))
        t.at("which way should", FadeIn(T("which way?", 3.4, .7, 50, EST)), FadeIn(self.drone((3.4, -1.3), 20, .8)))

    def force_(self, o, a=20.0, L=2.6, on=3):
        """The wanted push, gravity and the arrow of the propellers: F = m a - m g."""
        o = pic(o)
        s = L * np.tan(a * D)
        g = [ok(arrow2(o, o + [s, 0, 0], PLACE, sw=12, tip=.28)), ok(arrow2(o, o + [0, L, 0], GREY_B, sw=10, tip=.28)), ok(arrow2(o, o + [s, L, 0], PUSH, sw=14, tip=.32))]
        return g[:on]

    def p_point_2(self, t):
        o = (-4.4, -1.0)
        w, up, f = self.force_(o)
        self.show([], rt=.1)
        t.at("times the wanted", FadeIn(w), FadeIn(T("wanted", -2.7, -1.5, 40, PLACE)), FadeIn(tex(r"\mathbf F = m\,\mathbf a_{\rm wanted}", size=84).move_to([2.3, 1.2, 0])))
        t.at("gravity also pulls", FadeIn(self.vec(o, -90, 1.4, PULL, 10)))
        t.at("hold against it", FadeIn(up))
        t.at("We subtract gravity", FadeIn(tex(r"\mathbf F = m\,(\mathbf a_{\rm wanted} - \mathbf g)", size=84, color=PUSH).move_to([2.3, -.4, 0])))
        t.at("One arrow", FadeIn(f))

    def p_point_3(self, t):
        o = (-3.6, -1.0)
        d = self.drone(o, 0, 1.0)
        self.show([FadeIn(self.roof(o, 20, 2.3, PUSH, 1.0, 14))], rt=.2)
        t.at("Its length is", FadeIn(T("length: the thrust", 3.0, 1.2, 50, PUSH)))
        t.at("the direction of the roof", FadeIn(T("direction: the roof", 3.0, .1, 50, EST)))
        t.at("put the drone under", FadeIn(d))
        t.at("like a hand under", self.go(d, lambda s: self.drone(o, 20 * s, 1.0)), rt=1.2)

    def p_point_4(self, t):
        self.show([FadeIn(self.drone((-3.4, -.8), 20, 1.0)), FadeIn(self.roof((-3.4, -.8), 20, 2.0, PUSH, 1.0, 14))], rt=.2)
        t.at("The roof points", FadeIn(T("the roof: right", 3.0, 1.2, 52, BEST)))
        t.at("choose freely", FadeIn(T("still free: ?", 3.0, -.4, 58, EST)))

    def p_point_5(self, t):
        c = (-3.4, -.1)
        d = self.over(c, 1.05, 0, False, False)
        self.show([FadeIn(d)], rt=.2)
        t.at("like a carousel", self.go(d, lambda s: self.over(c, 1.05, 200 * s, False, False)), rt=2.4)
        t.at("the heading is free", FadeIn(T("the heading is free", 3.2, .9, 50, EST)))
        t.at("look to the north", self.go(d, lambda s: self.over(c, 1.05, 200 + 160 * s, False, False)), FadeIn(T("the pilot chooses: north", 3.2, -.5, 40, WORLD)), rt=1.4)

    def p_point_6(self, t):
        self.show([], rt=.1)
        t.at("The third arrow", FadeIn(tex(r"\mathbf z_B", size=96, color=BODY_).move_to([-5.4, -1.3, 0])), FadeIn(T("against the thrust", 0, 0, 42).move_to([-4.6, -1.3, 0], aligned_edge=LEFT)))
        t.at("The first one should", FadeIn(tex(r"\mathbf x_B", size=96, color=BODY_).move_to([-5.4, 1.3, 0])), FadeIn(T("to our heading", 0, 0, 42).move_to([-4.6, 1.3, 0], aligned_edge=LEFT)))
        t.at("the second one stands", FadeIn(tex(r"\mathbf y_B", size=96, color=BODY_).move_to([-5.4, 0, 0])), FadeIn(T("across both", 0, 0, 42).move_to([-4.6, 0, 0], aligned_edge=LEFT)))
        t.at("written as rows", FadeIn(tex(r"A = \begin{bmatrix}\ \mathbf x_B^T\ \\ \ \mathbf y_B^T\ \\ \ \mathbf z_B^T\ \end{bmatrix}", size=96, color=EST).move_to([3.7, 0, 0])))

    def p_point_7(self, t):
        self.show([], rt=.1)
        t.at("nearly right", FadeIn(T("nearly right is wrong", 0, 2.1, 50, BAD)))
        dash = lambda x: ok(DashedLine([x, -.3, 0], [x, 1.5, 0], color=WORLD, stroke_width=7))  # noqa: E731
        t.at("the drone is level", FadeIn(dash(-3.6)), FadeIn(self.over((-3.6, -.6), .65, 0, False, False)), FadeIn(T("level: no difference", -3.6, -2.6, 40, BEST)))
        t.at("When it leans", FadeIn(dash(3.6)), FadeIn(self.over((3.6, -.6), .65, 14, False, False)), FadeIn(T("leaning: past the target", 3.6, -2.6, 40, BAD)))

    def p_point_8(self, t):
        self.show([FadeIn(self.block("attitude", (-4.2, 1.6), EST, 2.9, 1.2, 44))], rt=.2)
        t.at("the wanted attitude", FadeIn(self.drone((-4.6, -.7), 24, .7)), FadeIn(T("wanted", -4.6, -2.1, 42, BEST)))
        t.at("the estimated one", FadeIn(self.drone((-1.0, -.7), -6, .7)), FadeIn(T("estimated", -1.0, -2.1, 42, MEAS)))
        t.at("You don't", FadeIn(T("no minus sign!", 3.8, 1.6, 48, BAD)))
        t.at("the error quaternion", FadeIn(tex(r"\delta q", size=150, color=EST).move_to([3.8, 0, 0])))
        t.at("around which axis", FadeIn(T("which axis,", 3.8, -1.4, 42, GREY_A)), FadeIn(T("how much", 3.8, -2.1, 42, GREY_A)))

    def big(self, c, deg, left, color, R=1.9):
        s = 1 if left else -1
        e, o = PI / 2 + s * deg * D, pic(c)
        u, v = np.array([np.cos(e), np.sin(e), 0]), s * np.array([-np.sin(e), np.cos(e), 0])
        tip = Polygon(o + R * u, o + (R + .2) * u - .36 * v, o + (R - .2) * u - .36 * v, stroke_width=0, fill_color=color, fill_opacity=1)
        return ok(VGroup(Arc(R, PI / 2, s * (deg * D - .3 / R), arc_center=o, color=color, stroke_width=11), tip))

    def p_point_9(self, t):
        c = (-3.2, -.2)
        self.show([FadeIn(ok(Circle(1.9, color=GREY_D, stroke_width=5).move_to(pic(c)))), FadeIn(self.vec(c, 90, 1.5, WHITE))], rt=.2)
        t.at("three hundred and forty", Create(self.big(c, 340, True, BAD)), FadeIn(T("340° to the left", 3.2, .8, 54, BAD)))
        t.at("What do you do", FadeIn(T("what now?", 3.2, -.8, 58, EST)))

    def p_point_10(self, t):
        c = (-3.6, 0)
        self.show([FadeIn(ok(Circle(1.9, color=GREY_D, stroke_width=5).move_to(pic(c)))), FadeIn(self.vec(c, 90, 1.5, WHITE)), FadeIn(self.vec(c, 70, 1.5, EST))], rt=.1)
        t.at("twenty degrees to the right", FadeIn(self.big(c, 20, False, BEST)), FadeIn(T("20°", -2.3, 2.15, 46, BEST)))
        t.at("The two signs", FadeIn(tex(r"+\delta q,\ -\delta q", size=90).move_to([3.0, 1.5, 0])), FadeIn(T("the same attitude", 3.0, .7, 42, GREY_A)))
        t.at("look at the fourth", FadeIn(tex(r"\delta q_4 < 0\ ?", size=96, color=EST).move_to([3.0, -.4, 0])))
        t.at("you flip the sign", FadeIn(tex(r"\delta q \to -\delta q", size=96, color=BEST).move_to([3.0, -1.7, 0])))

    def p_point_11(self, t):
        self.show([], rt=.1)
        t.at("compares it with the gyro", FadeIn(self.block("wanted rate", (-4.3, 1.0), RATE, 3.4, 1.2, 42)), FadeIn(self.block("gyro", (-4.3, -1.0), MEAS, 3.4, 1.2, 42)))
        t.at("a PID again", FadeIn(self.block("3 × PID", (.6, 0), WHITE, 3.0, 1.6, 54)), FadeIn(ok(arrow2([-2.5, 1.0, 0], [-1.0, .35, 0], WHITE, sw=7, tip=.24))), FadeIn(ok(arrow2([-2.5, -1.0, 0], [-1.0, -.35, 0], WHITE, sw=7, tip=.24))))
        t.at("runs the fastest", FadeIn(T("the fastest", .6, 1.5, 44, EST)))
        t.at("for a real chip", FadeIn(self.block("next: a chip", (4.8, 0), BEST, 3.0, 1.3, 40)))

    def p_point_12(self, t):
        self.show([], rt=.1)
        t.at("three turning forces", *[FadeIn(self.mono(s, -4.8, .4 - .8 * i, 46, RATE)) for i, s in enumerate(("roll", "pitch", "yaw"))])
        t.at("Together with the thrust", FadeIn(self.mono("thrust", -4.8, 1.2, 46, PUSH)))
        t.at("the table backwards", FadeIn(self.block("the table,\nbackwards", (-.6, -.4), WHITE, 3.4, 2.0, 44)), FadeIn(self.vec((-3.4, -.4), 0, 1.0, WHITE)))
        t.at("four propellers out", FadeIn(self.vec((1.2, -.4), 0, 1.1, WHITE)), FadeIn(self.over((4.5, -.4), .85, 0)))
        t.at("the allocation", FadeIn(T("the allocation", 0, 2.1, 52, EST)))

    def bars_(self, v, x=-5.2, y0=-1.6, k=1.0, cut=True):
        g = VGroup()
        for i, h in enumerate(v):
            c = BAD if (h > 2.4 or h < 0) else PUSH
            g.add(Rectangle(width=.8, height=max(.05, abs(h) * k), stroke_width=0, fill_color=c, fill_opacity=.9).move_to([x + 1.15 * i, y0 + h * k / 2, 0]), T(str(i + 1), x + 1.15 * i, y0 - .85, 36, GREY_A))
        return ok(g)

    def p_point_13(self, t):
        b = self.bars_([1.2, 3.2, 1.6, -.5])
        self.show([FadeIn(ok(Line([-5.9, -1.6, 0], [-1.1, -1.6, 0], color=GREY_B, stroke_width=5))), FadeIn(b)], rt=.1)
        t.at("full power", FadeIn(ok(DashedLine([-5.9, .8, 0], [-1.1, .8, 0], color=EST, stroke_width=6))), FadeIn(T("full", -.5, .8, 40, EST)), FadeIn(T("zero", -.5, -1.6, 40, EST)))
        t.at("we cut that off", FadeOut(b), FadeIn(self.bars_([1.2, 2.4, 1.6, .02])))
        t.at("isn't what you ordered", FadeIn(T("not what you ordered", 3.6, 1.6, 42, BAD)))
        t.at("sacrifice the yaw", FadeIn(T("real autopilots:", 3.6, .2, 42, GREY_A)), FadeIn(T("give up yaw first", 3.6, -.5, 46)))
        t.at("We keep it simple", FadeIn(T("we: just cut", 3.6, -1.8, 46, BEST)))

    def p_point_14(self, t):
        self.show([], rt=.1)
        o = (-4.8, -.9)
        t.at("One arrow gives", FadeIn(self.drone(o, 20, .8)), FadeIn(self.roof(o, 20, 1.8, PUSH, .8, 13)), FadeIn(T("thrust and lean", -4.4, -2.4, 40, PUSH)))
        t.at("heading is free", FadeIn(self.over((0, -.3), .62, 40, False, False)), FadeIn(T("heading: free", 0, -2.4, 40, EST)))
        t.at("the short way", FadeIn(self.vec((4.5, -.4), 90, 1.4, WHITE)), FadeIn(self.big((4.5, -.4), 40, False, BEST, 1.5)), FadeIn(T("the short way", 4.5, -2.4, 40, BEST)))

    # ============================================================ 5 - the accelerometer
    def p_feel_1(self, t):
        self.show([], rt=.1)
        t.at("But there isn't", FadeIn(self.block("attitude sensor", (0, 1.7), GREY_B, 4.6, 1.2, 46)), FadeIn(self.x_((0, 1.7), BAD, .55, 14)))
        t.at("The drone has a gyro", FadeIn(self.card(["gyro", "how fast it turns"], (-3.5, -.9, 0), 5.4, 44, RATE)))
        t.at("it has an accelerometer", FadeIn(self.card(["accelerometer", "???"], (3.5, -.9, 0), 5.4, 44, MEAS)))

    def p_feel_2(self, t):
        self.show([FadeIn(self.table_()), FadeIn(self.drone((-3.4, -.65), 0, .9))], rt=.2)
        t.at("What does its", FadeIn(T("it shows", 3.2, .9, 48, GREY_A)), FadeIn(T("0 ?", 3.2, -.4, 110, EST)))

    def p_feel_3(self, t):
        self.show([], rt=.1)
        t.at("nine point eight one", FadeIn(T("9.81 m/s², upwards", 2.9, 1.6, 50, MEAS)))
        b = self.ball((-3.6, .5), 0, 1.0)
        t.at("a small ball", FadeIn(b))
        t.at("the ball hangs down", self.go(b, lambda s: self.ball((-3.6, .5), s, 1.0)), rt=.8)
        t.at("cannot see that gravity", FadeIn(T("gravity? it can't tell", 2.9, .3, 42, GREY_A)))
        t.at("something pushes it up", FadeIn(self.vec((-3.6, -2.3), 90, 1.1, PUSH, 14)), FadeIn(T("something pushes me up", 2.9, -.7, 44, PUSH)))
        t.at("It's the table", FadeIn(self.table_(-3.6, -1.15, 3.4)), FadeIn(T("the table", 2.9, -1.7, 44, "#c89b5a")))

    def p_feel_4(self, t):
        d = self.drone((-3.4, 1.4), 0, .9)
        self.show([FadeIn(d)], rt=.1)
        t.at("It falls", self.go(d, lambda s: self.drone((-3.4, 1.4 - 3.4 * s * s), 0, .9)), FadeIn(self.vec((-5.4, 1.4), -90, 2.6, PULL, 12)), rt=1.6)
        t.at("What does the sensor", FadeIn(T("and now?", 3.0, .2, 66, EST)))

    def p_feel_5(self, t):
        b = self.ball((-3.6, 1.0), 0, .8)
        self.show([FadeIn(T("0", 3.0, 1.0, 150, MEAS)), FadeIn(b)], rt=.2)
        t.at("fall together", self.go(b, lambda s: self.ball((-3.6, 1.0 - 2.0 * s * s), 0, .8)), rt=1.2)
        t.at("shows nothing", FadeIn(T("the largest acceleration:", 3.0, -.6, 40, GREY_A)), FadeIn(T("it shows nothing", 3.0, -1.3, 46)))

    def p_feel_6(self, t):
        self.show([], rt=.1)
        t.at("the wrong name", FadeIn(T("accelerometer", 0, 2.0, 54, GREY_A)), FadeIn(self.x_((0, 2.0), BAD, .4, 12)))
        t.at("all the forces except", FadeIn(T("all forces except gravity, per kilogram", 0, .8, 46, MEAS)))
        t.at("the specific force", FadeIn(T("the specific force", 0, -.3, 54, EST)))
        t.at("The acceleration, minus", FadeIn(tex(r"\mathbf f = \mathbf a - \mathbf g", size=130, color=MEAS).move_to([0, -1.7, 0])))

    def p_feel_7(self, t):
        c = np.array([-3.4, -.6, 0])
        tb = lambda a: ok(VGroup(Line([-2, 0, 0], [2, 0, 0], color="#c89b5a", stroke_width=14), self.drone((0, .45), 0, .85)).rotate(-a * D, about_point=ORIGIN).shift(c))  # noqa: E731
        m = tb(0)
        self.show([FadeIn(m)], rt=.2)
        t.at("a plumb line", FadeIn(ok(VGroup(Line(c + [0, .45, 0], c + [0, -1.3, 0], color=MEAS, stroke_width=6), Dot(c + [0, -1.4, 0], radius=.16, color=MEAS)))))
        t.at("Lean the table", self.go(m, lambda s: tb(18 * s)), rt=1.2)
        t.at("You can calculate", FadeIn(T("table: it works", 3.2, 1.2, 50, BEST)))
        t.at("in the air", FadeIn(T("in the air?", 3.2, 0, 50, EST)))
        t.at("a rather poor idea", FadeIn(T("a rather poor idea", 3.2, -1.2, 50, BAD)))

    def p_feel_8(self, t):
        o = (-3.4, 0)
        self.show([], rt=.1)
        t.at("All the forces, except", FadeIn(T("all forces except gravity", 0, 2.2, 46, MEAS)))
        g = self.vec(o, -90, 1.9, PULL, 13)
        t.at("leans to the right", FadeIn(self.drone(o, 24, 1.0)), FadeIn(g))
        t.at("Which forces are left", FadeOut(g), FadeIn(T("what is left?", 3.2, 0, 60, EST)))

    def p_feel_9(self, t):
        self.show([], rt=.1)
        t.at("Only the thrust", FadeIn(T("only the thrust", 0, 2.2, 50, PUSH)))
        for cue, a, x in (("Level, or", 0, -4.6), ("or leaning", 28, 0), ("on the side", 88, 3.6)):
            t.at(cue, FadeIn(self.drone((x, -.2), a, .85)), FadeIn(self.roof((x, -.2), a, 1.4, PUSH, .85, 13)), rt=.7)
        t.at("we're level", FadeIn(T("it always says: “we're level”", 0, -2.6, 50, MEAS)))

    def p_feel_10(self, t):
        plane = lambda a: ok(VGroup(Line([-2.4, 0, 0], [2.4, 0, 0], color=GREY_B, stroke_width=14), Circle(.5, stroke_width=0, fill_color=GREY_A, fill_opacity=1), Line([0, .4, 0], [0, 1.2, 0], color=GREY_B, stroke_width=10)).rotate(-a * D, about_point=ORIGIN).shift([-3.4, .3, 0]))  # noqa: E731
        m = plane(0)
        self.show([FadeIn(m)], rt=.2)
        t.at("a wide curve", self.go(m, lambda s: plane(26 * s)), rt=1.4)
        cup = ok(VGroup(Polygon([-.8, .7, 0], [.8, .7, 0], [.6, -.7, 0], [-.6, -.7, 0], color=WHITE, stroke_width=6, fill_color="#10141b", fill_opacity=1), Polygon([-.72, .3, 0], [.72, .3, 0], [.57, -.65, 0], [-.57, -.65, 0], stroke_width=0, fill_color="#8a5a34", fill_opacity=1)).rotate(-26 * D).shift([3.0, .9, 0]))
        t.at("the coffee in your cup", FadeIn(cup), FadeIn(T("the coffee stays calm", 3.0, -.8, 44)))
        t.at("an accelerometer, too", FadeIn(T("your balance: fooled, too", 3.0, -1.8, 44, BAD)))

    def p_feel_11(self, t):
        o = (-3.6, -.3)
        self.show([FadeIn(self.drone(o, 22, 1.0)), FadeIn(self.roof(o, 22, 1.6, PUSH, 1.0, 13))], rt=.2)
        t.at("feels the wind", FadeIn(self.vec((-.7, -1.5), 180 - 22, 1.2, PLACE, 12)), FadeIn(T("a real drone: a bit of wind", 2.9, 1.2, 40, PLACE)))
        t.at("use it cleverly", FadeIn(T("small, but useful", 2.9, .4, 40, GREY_A)))
        t.at("is blind for the lean", FadeIn(T("our model: blind", 2.9, -.9, 40, BAD)), FadeIn(T("for the lean", 2.9, -1.6, 40, BAD)))

    def p_feel_12(self, t):
        g, P = self.graph((0, 8), (0, 60), (20, 40), xname="time (s)", yname="true lean (degrees)", o=(-5.4, -2.1), w=7.4, h=3.9)
        self.show([FadeIn(ok(g))], rt=.2)
        t.at("only the accelerometer", FadeIn(T("accelerometer only", 4.1, 1.8, 36, MEAS)))
        t.at("begins to rock", Create(self.curve(P, *ACC, BAD, 9)), rt=2.2)
        t.at("all is well", FadeIn(T("it says: level", 4.2, .5, 42, MEAS)))
        t.at("on the ground", FadeIn(self.x_(P(6.3, 0), BAD, .22, 12)), FadeIn(T("6 s: down", 4.2, -.9, 50, BAD)))

    def p_feel_13(self, t):
        self.show([], rt=.1)
        t.at("everything except gravity", FadeIn(tex(r"\mathbf f = \mathbf a - \mathbf g", size=130, color=MEAS).move_to([0, 1.5, 0])))
        t.at("only the thrust", FadeIn(self.drone((-3.6, -1.6), 24, .8)), FadeIn(self.roof((-3.6, -1.6), 24, 1.2, PUSH, .8, 12)))
        t.at("it always says, level", FadeIn(T("it says: “level”", 2.8, -1.4, 54, BAD)))

    # ============================================================ 6 - two witnesses
    def p_blend_1(self, t):
        self.show([], rt=.1)
        t.at("throw it away", FadeIn(self.card(["accelerometer"], (3.6, 1.0, 0), 4.2, 46, GREY_B)), FadeIn(self.x_((3.6, 1.0), BAD, .55, 14)))
        t.at("have the gyro", FadeIn(self.card(["gyro"], (-3.6, 1.0, 0), 3.4, 52, RATE)))
        t.at("add it all up", FadeIn(T("rate + rate + rate + ... = angle", 0, -.9, 48, RATE)))
        t.at("the catch", FadeIn(T("the catch?", 0, -2.2, 54, EST)))

    def wrong(self, y1=48, yt=(20, 40)):
        g, P = self.graph((0, 60), (0, y1), yt, xname="time (s)", yname="wrong idea of down (degrees)", o=(-5.4, -2.1), w=7.6, h=3.9)
        return ok(g), P

    def p_blend_2(self, t):
        g, P = self.wrong()
        self.show([FadeIn(g)], rt=.2)
        t.at("A gyro has a bias", FadeIn(T("a bias", 4.4, 1.9, 50, RATE)))
        t.at("half a degree", FadeIn(T("0.5° per second", 4.4, 1.1, 40, GREY_A)))
        t.at("Add that up", Create(self.curve(P, *DRIFT, BAD, 9)), rt=2)
        t.at("after ten seconds", FadeIn(Dot(P(10, 7.3), radius=.13, color=WHITE)), FadeIn(T("7°", *(P(10, 7.3) + [-.1, .6, 0])[:2], 42)))
        t.at("After half a minute", FadeIn(Dot(P(30, 21.4), radius=.13, color=WHITE)), FadeIn(T("21°", *(P(30, 21.4) + [-.2, .6, 0])[:2], 42)))

    def p_blend_3(self, t):
        g, P = self.graph((0, 60), (0, 440), (200, 400), xname="time (s)", yname="away from its place (m)", o=(-5.2, -2.1), w=7.4, h=3.9)
        self.show([FadeIn(ok(g))], rt=.2)
        n = 16
        t.at("hardly notice", Create(self.curve(P, AWAY[0][:n], AWAY[1][:n], BEST, 9)), FadeIn(T("30 s: fine", 4.4, 1.7, 44, BEST)), rt=1.6)
        t.at("the patient accountant", FadeIn(T("I hides it", 4.4, .8, 44, GREY_A)))
        t.at("remember the limit", FadeIn(T("then: the limit", 4.4, -.3, 44, EST)))
        t.at("the drone flies away", Create(self.curve(P, AWAY[0][n - 1:], AWAY[1][n - 1:], BAD, 9)), rt=1.6)
        t.at("four hundred metres", FadeIn(T("400 m", 4.4, -1.4, 56, BAD)))

    def p_blend_4(self, t):
        self.show([], rt=.1)
        t.at("two witnesses", FadeIn(self.man_((-3.6, 1.3), 1.4, RATE)), FadeIn(T("gyro", -3.6, 0, 48, RATE)), FadeIn(self.man_((3.6, 1.3), 1.4, MEAS)), FadeIn(T("accelerometer", 3.6, 0, 48, MEAS)))
        t.at("right for a short time", FadeIn(T("now: right", -3.6, -1.0, 44, BEST)))
        t.at("then it drifts away", FadeIn(T("later: wrong", -3.6, -1.8, 44, BAD)))
        t.at("nonsense at each", FadeIn(T("now: nonsense", 3.6, -1.0, 44, BAD)))
        t.at("it's not so wrong", FadeIn(T("on average: right", 3.6, -1.8, 44, BEST)))

    def p_blend_5(self, t):
        self.show([], rt=.1)
        t.at("good for a short time", FadeIn(T("short time", -3.4, .8, 58, RATE)))
        t.at("good for a long time", FadeIn(T("long time", 3.4, .8, 58, MEAS)))
        t.at("combine them", FadeIn(T("+ ?", 0, .8, 90)), FadeIn(T("how?", 0, -1.2, 58, EST)))

    def down_(self, at, est, true=0.0, L=2.2, meas=None):
        """Two or three arrows down: the truth (grey), the estimate, the sensor. Angles from down, to the right."""
        o = pic(at)
        u = lambda a: np.array([np.sin(a * D), -np.cos(a * D), 0])  # noqa: E731
        g = VGroup(arrow2(o, o + L * u(est), EST, sw=12, tip=.28))
        if meas is not None:
            g.add(arrow2(o, o + L * u(meas), MEAS, sw=10, tip=.26))
        return ok(g)

    def p_blend_6(self, t):
        self.show([], rt=.1)
        t.at("believe the gyro", FadeIn(T("believe the gyro", -3.2, 1.9, 48, RATE)))
        t.at("correct it", FadeIn(T("+ a gentle correction", 3.2, 1.9, 44, MEAS)))
        m = self.down_((-3.0, .9), -20)
        t.at("First, you turn", FadeIn(T("step 1", 2.6, .6, 54, RATE)), FadeIn(m))
        t.at("what the gyro says", self.go(m, lambda s: self.down_((-3.0, .9), -20 + 38 * s)), FadeIn(T("turn by rate × time", 2.6, -.3, 46)), rt=1.4)
        t.at("the exact step from", FadeIn(T("exact, from Module 1", 2.6, -1.1, 42, GREY_A)))

    def p_blend_7(self, t):
        o = (-3.6, 1.2)
        m = self.down_(o, 26, meas=0, L=2.9)
        self.show([FadeIn(self.down_(o, 26, L=2.9)), FadeIn(T("my idea", -1.4, -2.0, 40, EST))], rt=.1)
        self.mobjects[-2].set_z_index(0)
        t.at("Where do you think", FadeIn(m), FadeIn(T("sensor", -4.6, -2.0, 40, MEAS)))
        t.at("a tiny bit towards", FadeIn(ok(Arc(3.1, (-90 + 26) * D, -9 * D, arc_center=pic(o), color=BEST, stroke_width=10).add_tip(tip_length=.24, tip_width=.24))))
        t.at("we call this share k", FadeIn(T("a small share: k", 3.2, 1.3, 50, BEST)))
        t.at("zero point zero zero four", FadeIn(tex(r"k = 0.004", size=100, color=BEST).move_to([3.2, 0, 0])), FadeIn(T("in each step", 3.2, -1.0, 42, GREY_A)))

    def p_blend_8(self, t):
        self.show([], rt=.1)
        door = ok(VGroup(Rectangle(width=1.7, height=3.0, color="#c89b5a", stroke_width=9, fill_color="#3a2a18", fill_opacity=1), Dot([.55, 0, 0], radius=.1, color=EST)).shift([1.0, -.3, 0]))
        t.at("a doorkeeper", FadeIn(door), FadeIn(self.man_((-.7, -.8), 1.5, EST)))
        t.at("much larger or smaller", FadeIn(self.vec((-4.6, -1.4), 90, 3.2, MEAS, 13)), FadeIn(ok(DashedLine([-5.6, .2, 0], [-3.6, .2, 0], color=WHITE, stroke_width=5))), FadeIn(T("g", -3.2, .2, 48)))
        t.at("don't let it in", FadeIn(self.x_((1.0, -.3), BAD, .7, 15)), FadeIn(T("not now", 1.0, 1.9, 48, BAD)))
        t.at("only take the gyro", FadeIn(T("gyro only", 4.7, -.3, 50, RATE)))

    def p_blend_9(self, t):
        self.show([FadeIn(T("complementary filter", 0, 2.2, 54, EST))], rt=.3)
        g, P = self.graph((-2, 2), (0, 1.15), (1,), xname="", o=(-3.8, -2.1), w=7.6, h=3.3)
        w = np.linspace(-2, 2, 90)
        lo, hi = 1 / (1 + 10 ** w), 10 ** w / (1 + 10 ** w)
        t.at("a filter that only lets slow", FadeIn(ok(g)), FadeIn(T("slow", -3.3, -2.6, 38, GREY_A)), FadeIn(T("fast", 3.3, -2.6, 38, GREY_A)), Create(self.curve(P, w, lo, MEAS, 9)), FadeIn(T("sensor", -5.2, .3, 40, MEAS)))
        t.at("only lets fast things", Create(self.curve(P, w, hi, RATE, 9)), FadeIn(T("gyro", 4.9, .3, 40, RATE)))
        assert np.allclose(lo + hi, 1)
        t.at("you get exactly one", Create(self.curve(P, w, lo + hi, BEST, 9)), FadeIn(T("sum = 1", 4.9, 1.0, 44, BEST)))

    def p_blend_10(self, t):
        self.show([FadeIn(tex(r"k\ ?", size=150, color=BEST).move_to([0, 1.6, 0]))], rt=.2)
        t.at("If it's large", FadeIn(T("large k:", 3.7, .3, 48)), FadeIn(T("more nonsense", 3.7, -.5, 46, MEAS)))
        t.at("If it's small", FadeIn(T("small k:", -3.7, .3, 48)), FadeIn(T("more drift", -3.7, -.5, 46, RATE)))
        t.at("derivation D four", FadeIn(T("the price of the bias: D4", 0, -2.1, 50, EST)))

    def p_blend_11(self, t):
        g, P = self.wrong(24, (10, 20))
        x = DRIFT[0] <= 32
        self.show([FadeIn(g), FadeIn(self.curve(P, DRIFT[0][x], DRIFT[1][x], BAD, 7)), FadeIn(T("gyro only", 4.5, 1.7, 44, BAD))], rt=.3)
        t.at("same bad sensors", Create(self.curve(P, *BOTH, BEST, 9)), FadeIn(T("both", 4.5, .4, 48, BEST)), rt=2)
        t.at("about one degree", FadeIn(T("1° at most", 4.5, -.6, 50, BEST)))

    def p_blend_12(self, t):
        d = self.drone((-3.2, .3), 0, 1.0)
        self.show([FadeIn(d), FadeIn(self.vec((-3.2, -.1), -90, 1.9, MEAS, 12)), FadeIn(T("down", -2.1, -1.5, 44, MEAS))], rt=.3)
        t.at("Which direction", FadeIn(T("which turn does", 3.0, .8, 54, EST)), FadeIn(T("it not see?", 3.0, -.1, 54, EST)))

    def p_blend_13(self, t):
        g, P = self.graph((0, 60), (0, 24), (10, 20), xname="time (s)", yname="wrong heading (degrees)", o=(-5.4, -2.1), w=6.4, h=3.9)
        self.show([FadeIn(ok(g)), FadeIn(T("the yaw", 4.0, 2.0, 54, EST))], rt=.2)
        t.at("the heading drifts", Create(self.curve(P, *YAW, BAD, 9)), rt=1.6)
        t.at("it's twenty degrees", FadeIn(T("20°", 4.0, 1.0, 60, BAD)))
        t.at("One direction is never", FadeIn(T("one direction:", 4.0, .2, 40, GREY_A)), FadeIn(T("too little", 4.0, -.5, 40, GREY_A)))
        t.at("a compass or", FadeIn(T("a compass", 4.0, -1.3, 44, BEST)), FadeIn(T("or a camera", 4.0, -2.0, 44, BEST)))

    def p_blend_14(self, t):
        self.show([], rt=.1)
        t.at("tells the story", FadeIn(T("gyro: tells the story", 0, .9, 58, RATE)))
        t.at("reminds it", FadeIn(T("accelerometer: “down is here”", 0, -.8, 52, MEAS)))

    # ============================================================ 7 - rules
    def hoverplot(self, w=7.0):
        g, P = self.graph((0, 20), (-12.5, 12.5), (-10, 0, 10), xname="time (s)", yname="away from its place (cm)", o=(-5.2, -2.2), w=w, h=4.1)
        return ok(g), P, [ok(self.curve(P, x, y, c, 6)) for (x, y), c in zip(HOVER, (PLACE, EST, PUSH))]

    def p_rules_1(self, t):
        b, a = self.levels(1.5, 4, 32, 2.4)
        self.show([*[FadeIn(m) for m in b], *[FadeIn(m) for m in a]], rt=.2)
        d = self.drone((-2.6, -1.1), 0, .9)
        t.at("it hovers", FadeIn(d), FadeIn(self.ground(-2.4, -5.2, 0)))
        t.at("are we finished", FadeIn(T("finished?", 3.2, -1.1, 64, EST)))

    def p_rules_2(self, t):
        self.show([], rt=.1)
        t.at("it looks good", FadeIn(self.card(["“it looks good”"], (0, 1.2, 0), 6.4, 56)))
        t.at("sign for it", FadeIn(T("sign here: ____________", 0, -1.0, 54, EST)))

    def p_rules_3(self, t):
        self.show([], rt=.1)
        g, P, c = self.hoverplot()
        t.at("called a requirement", FadeIn(T("a requirement", 4.3, 2.0, 46, EST)))
        t.at("from the third second", FadeIn(g), FadeIn(self.zone(P, 3, 20, -10, 10, BEST, .22)))
        t.at("within ten centimetres", FadeIn(T("after 3 s:", 4.3, .9, 44)), FadeIn(T("± 10 cm", 4.3, .1, 56, BEST)))
        t.at("Yes, or no", FadeIn(T("yes or no", 4.3, -1.3, 50)))

    def stepplot(self, w=7.0):
        g, P = self.graph((0, 4), (0, 135), (50, 100), xname="time (s)", yname="north (cm)", o=(-5.2, -2.2), w=w, h=4.1)
        return VGroup(ok(g), self.zone(P, 3, 4, 85, 115, BEST, .35), ok(DashedLine(P(0, 125), P(4, 125), color=BAD, stroke_width=6))), P

    def p_rules_4(self, t):
        g, P = self.stepplot()
        self.show([FadeIn(g[0])], rt=.2)
        t.at("a step of one metre", FadeIn(ok(DashedLine(P(0, 100), P(4, 100), color=WHITE, stroke_width=4))), FadeIn(T("a step of 1 m", 4.3, 2.0, 46)))
        t.at("up to fifteen", FadeIn(g[1]), FadeIn(T("3 s: ± 15 cm", 4.3, .9, 46, BEST)))
        t.at("twenty five centimetres", FadeIn(g[2]), FadeIn(T("over: 25 cm", 4.3, 0, 46, BAD)))
        t.at("within two degrees", FadeIn(T("attitude: 2°", 4.3, -1.3, 46, EST)))

    def p_rules_5(self, t):
        g, P, c = self.hoverplot(5.0)
        self.show([FadeIn(g), FadeIn(self.zone(P, 3, 20, -10, 10, BEST, .2)), *[Create(m) for m in c]], rt=1.2)
        t.at("about three centimetres", FadeIn(T("3 cm", .75, 1.0, 50, BEST)))
        g2, Q = self.graph((0, 4), (0, 135), (100,), xname="time (s)", yname="north (cm)", o=(2.4, -2.2), w=3.6, h=2.9)
        t.at("The step is done", FadeIn(ok(g2)), Create(self.curve(Q, *STEP, PLACE, 8)), rt=1.4)
        t.at("shoots over", FadeIn(T("1.1 s, 4 cm over", 4.3, 2.0, 40, BEST)))
        t.at("Three times yes", FadeIn(T("3 × yes", .85, -.6, 36, BEST)))

    def p_rules_6(self, t):
        self.show([], rt=.1)
        t.at("a fixed start number", FadeIn(self.card([Text("seed = 1", font=MONO, font_size=54)], (0, 1.8, 0), 4.6, 54, EST)))
        t.at("the same flight", FadeIn(T("same test, same flight", 0, .5, 48, BEST)))
        b, a = self.chain(["measure", "think", "push", "move"], -1.3, -5.0, 5.0, 2.4, 1.2, 42, [MEAS, EST, PUSH, PLACE])
        t.at("Measure, think", *[FadeIn(m) for m in b], *[FadeIn(m) for m in a])

    def p_rules_7(self, t):
        self.show([FadeIn(self.heli((-3.8, .2), 20, .9)), FadeIn(T("Mars", -3.8, -1.9, 46, GREY_A))], rt=.3)
        t.at("the same illness", FadeIn(self.drone((3.6, .3), 0, 1.0)), FadeIn(T("our drone", 3.6, -1.9, 46, GREY_A)), FadeIn(self.vec((-1.6, .3), 0, 3.0, BAD, 12)), FadeIn(T("how?", 0, 1.1, 56, EST)))

    def lean(self, w=7.6):
        g, P = self.graph((0, 12.6), (-25, 25), (-20, 0, 20), xname="time (s)", yname="lean (degrees)", o=(-5.4, -2.2), w=w, h=4.1)
        return ok(g), P

    def p_rules_8(self, t):
        g, P = self.lean()
        x, y = SOON
        self.show([FadeIn(g)], rt=.2)
        t.at("flies for four seconds", Create(self.curve(P, x[:41], y[:41], BEST, 8)), rt=1.2)
        t.at("a bit too late", FadeIn(ok(DashedLine(P(4, -25), P(4, 25), color=EST, stroke_width=6))), FadeIn(T("from here: late", *(P(7.6, 21))[:2], 38, EST)))
        t.at("zero point one five seconds", FadeIn(T("0.15 s late", 4.5, 1.2, 48, EST)))
        t.at("nothing happens", Create(self.curve(P, x[40:], y[40:], BEST, 8)), FadeIn(T("nothing", 4.5, .1, 50, BEST)), rt=1.6)

    def p_rules_9(self, t):
        g, P = self.lean()
        x, y = LATE
        self.show([FadeIn(g), FadeIn(ok(DashedLine(P(4, -25), P(4, 25), color=EST, stroke_width=6)))], rt=.2)
        t.at("three tenths", FadeIn(T("0.30 s late", 4.5, 1.2, 48, EST)))
        t.at("a small swing", Create(self.curve(P, x[:80], y[:80], BAD, 8)), rt=1.2)
        t.at("It gets larger", Create(self.curve(P, x[79:], y[79:], BAD, 8)), rt=2.6)
        t.at("more than twenty degrees", FadeIn(T("over 20°", 4.5, .1, 52, BAD)))
        t.at("the picture from Mars", FadeIn(T("like on Mars", 4.5, -1.1, 46)))

    def p_rules_10(self, t):
        self.show([], rt=.1)
        w = lambda m: ok(VGroup(Rectangle(width=6.0, height=.9, color=WHITE, stroke_width=6), Rectangle(width=max(.02, 5.9 * m), height=.8, stroke_width=0, fill_color=BEST if m > .25 else BAD, fill_opacity=.9).move_to([-2.95 + 2.95 * m, 0, 0])).shift([0, 1.0, 0]))  # noqa: E731
        m = w(1.0)
        t.at("A delay turns the phase", FadeIn(m), FadeIn(T("phase margin", 0, 2.1, 48, EST)))
        t.at("eats up", self.go(m, lambda s: w(1 - .55 * s)), rt=1.2)
        t.at("stays calm", FadeIn(T("some left: calm", -3.4, -.7, 48, BEST)))
        t.at("When it's used up", self.go(m, lambda s: w(.45 * (1 - s))), FadeIn(T("used up: swings", 3.4, -.7, 48, BAD)), rt=1.0)
        t.at("it feeds it", FadeIn(T("the correction feeds the swing", 0, -2.0, 48, BAD)))

    def p_rules_11(self, t):
        h = self.heli((-3.8, 1.0), 16, .75)
        self.show([FadeIn(self.ground(-2.3, -6.5, -.6, "#a0522d")), FadeIn(h)], rt=.1)
        t.at("a lot of margin", FadeIn(T("a lot of margin", 3.0, 1.4, 52, BEST)))
        t.at("doesn't use the camera", FadeIn(T("landing: no camera", 3.0, .1, 48, PLACE)))
        t.at("It became calm", self.go(h, lambda s: self.heli((-3.8, 1.0 - 2.55 * s), 16 * (1 - s), .75)), rt=1.4)

    def p_rules_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("only a nice film", "no requirement: a nice film", BAD), ("the number first", "1  write down the number", EST), ("Then break your drone", "2  break it on purpose", PUSH), ("how much it can take", "3  how much can it take?", BEST)], -3.6, 1.6, 1.15, 50, True)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.1)
        t.at("two worlds", FadeIn(self.wall_(0, -1.4, 2.2)), FadeIn(self.block("the truth", (-3.9, .5), PLACE, 3.4, 1.5, 46)), FadeIn(self.block("the software", (3.9, .5), EST, 3.4, 1.5, 40)))
        t.at("only its sensors", FadeIn(T("sensors, data sheet", 3.9, -1.0, 40, MEAS)))
        t.at("something true goes through", FadeIn(T("truth through the wall: worth nothing", 0, -2.2, 46, BAD)))

    def p_recap_2(self, t):
        b, a = self.levels(1.3)
        self.show([], rt=.1)
        t.at("Position, attitude", *[FadeIn(m) for m in b], *[FadeIn(m) for m in a])
        t.at("Inside fast", FadeIn(T("slow", -5.1, .1, 44, GREY_A)), FadeIn(T("fast", 5.1, .1, 44, GREY_A)))
        t.at("you tune from", FadeIn(self.vec((4.0, .1), 180, 8.0, BEST, 11)))
        t.at("One arrow", FadeIn(self.drone((0, -2.0), 18, .75)), FadeIn(self.roof((0, -2.0), 18, .95, PUSH, .75, 12)))

    def p_recap_3(self, t):
        self.show([], rt=.1)
        self.rows(t, [("everything except gravity", "accelerometer: only the thrust", MEAS), ("The gyro drifts", "gyro: drifts", RATE), ("The complementary filter", "filter: short + long time", BEST), ("Only the heading", "heading: no help", BAD)], -3.8, 1.6, 1.15, 50, True)

    def p_recap_4(self, t):
        self.show([], rt=.1)
        t.at("is a number", FadeIn(T("good enough = a number", 0, 1.2, 60, EST)))
        t.at("With some margin", FadeIn(T("+ some margin", 0, -.4, 56, BEST)))
        t.at("one lost picture", FadeIn(self.photo((0, -2.0), "", BAD, .9)), FadeIn(self.x_((0, -2.0), BAD, .4, 12)))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        self.rows(t, [("you write all of these", "write the levels, the filter, the loop", EST), ("test each function", "test each one alone first", BEST), ("the derivations", "derive D3 and D4", PUSH)], -4.6, 1.2, 1.3, 50, True)

    def p_recap_6(self, t):
        self.show([], rt=.1)
        t.at("lives in Python", FadeIn(self.block("Python", (-4.2, 1.1), PLACE, 3.4, 1.6, 54)))
        chip = ok(VGroup(*[Line([x, y * .5, 0], [x, y * .75, 0], color=GREY_B, stroke_width=6) for x in (-.36, -.12, .12, .36) for y in (-1, 1)], Square(1.0, color=EST, stroke_width=5, fill_color="#10141b", fill_opacity=1)).shift([3.8, 1.3, 0]))
        t.at("lives on a chip", FadeIn(chip), FadeIn(self.vec((-2.2, 1.2), 0, 4.8, WHITE)))
        t.at("one millisecond", FadeIn(T("0.001 s, 7 digits", 3.8, -.1, 46, EST)))
        t.at("a clock that counts", FadeIn(self.clock((-3.6, -1.7), .1, .85)), FadeIn(T("a clock that costs lives", 1.7, -1.9, 48, BAD)))
