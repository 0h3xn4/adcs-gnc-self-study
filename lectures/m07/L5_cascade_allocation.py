"""m07.L5 - Cascaded loops and allocation: the pictures.

The words are in L5_cascade_allocation.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: no closed outer loop, no damping ratio (D8), no row or entry of the mixer or of its inverse (D7),
no sign of the yaw torque for a direction of spin, no statement which motors speed up for a yaw torque, no thrust
per motor in hover, no factor for the yaw as a number. The bars of the motors carry no motor numbers.
Sources: L5_cascade_allocation.sources.md.
"""

from manim import *
import numpy as np
from scipy.spatial.transform import Rotation as Rot

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

OUTER, INNER, ORDER = "#c792ea", "#7fc4ff", IN_
SPIN1, SPIN2 = "#7fc4ff", "#ff9e64"

# ---------------------------------------------------------------------------- the noise of differences
DT = .005
TN = np.arange(0, 2, DT)
_th = 5 * np.sin(np.pi * TN) + .05 * np.random.default_rng(3).normal(size=len(TN))
RATE = np.diff(_th) / DT
TRUE = 5 * np.pi * np.cos(np.pi * TN[:-1])
assert round(.05 * 2 ** .5 / DT) == 14 and 13 < np.std(RATE - TRUE) < 16 and round(TRUE.max()) == 16

# ---------------------------------------------------------------------------- the satellite of lecture 4 with two loops and a speed limit
J3, AX = np.array([10., 12, 8]), unit(np.array([1, -2, .5]))


def slew(order, T=140, dt=.02):
    """Angle along the turn (degrees, negative = past the target) with wheels of 0.05 N m. order(error vector, rate) = torque."""
    w, r, out = np.zeros(3), Rot.from_rotvec(np.radians(150) * AX), []
    for _ in range(int(T / dt) + 1):
        v = r.as_rotvec()
        out.append(np.degrees(v @ AX))
        u = order(v, w)
        n = np.linalg.norm(u)
        u = u * min(1, .05 / n) if n else u
        m = w + dt / 2 * (u - np.cross(w, J3 * w)) / J3
        w = w + dt * (u - np.cross(m, J3 * m)) / J3
        r = r * Rot.from_rotvec(m * dt)
    return np.array(out)


def two(v, w):
    q = -.1 * v
    n = np.linalg.norm(q)
    return 5 * (q * min(1, np.radians(4) / n if n else 1) - w)


ONE = slew(lambda v, w: -2 * np.sin(np.linalg.norm(v) / 2) * v / max(np.linalg.norm(v), 1e-12) - 6 * w)
TWO = slew(two)
TS = np.arange(len(ONE)) * .02
_t = [TS[np.abs(y) > 1].max() for y in (ONE, TWO)]
assert 58 < -ONE.min() < 60 and 100 < _t[0] < 110 and 57 < _t[1] < 62 and TWO.min() > -.5

# ---------------------------------------------------------------------------- the outer loop with k = 4 around inner loops of different speed
KO, TC = 4.0, np.arange(0, 6, .001)


def step(w):
    th = om = 0.0
    out = []
    for _ in TC:
        out.append(th)
        om += .001 * w * (KO * (1 - th) - om)
        th += .001 * om
    return np.array(out)


ST = {n: step(n * KO) for n in (10, 2, 1, .5)}
assert ST[10].max() < 1.001 and 1.03 < ST[2].max() < 1.06 and 1.15 < ST[1].max() < 1.18 and ST[.5].max() > 1.25
_w = 4.0
for _ in range(60):                                                                      # where |L| = 1
    _w = 4 * 40 / np.hypot(40, _w)
assert f"{_w:.2f}" == "3.98"

# ---------------------------------------------------------------------------- full motors: 18 N, roll 0.15, pitch -0.10, yaw 0.10 N m
# Only the results stand here, sorted by size, because the way to them is derivation D7. They are computed and
# checked in gnclab-sources, verification/m07/lectures_v7_check.py.
TMAX = 6.0
FULL = np.array([6.770, 5.355, 3.079, 2.796])                                               # the four motors (N) for the whole order
FIT = np.array([6.000, 4.586, 3.849, 3.566])                                                # with less yaw
CUT = np.array([0.957, 0.547, 0.320, 0.877])                                                # what is left of thrust, roll, pitch, yaw after the cut
YAW = 0.507
assert abs(FULL.sum() - 18) < .01 and abs(FIT.sum() - 18) < .01 and abs(np.minimum(FULL, TMAX).sum() / 18 - CUT[0]) < .001 and FIT.max() <= TMAX
assert round(.315 / .008004) == 39


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def go(self, m, f):
        def draw(q, a):
            q.become(f(a))
            q.audit_ok = True
        return UpdateFromAlphaFunc(m, draw, rate_func=linear)

    def window(self, x, y=.2, k=1.0):
        g = VGroup(Rectangle(width=1.5 * k, height=2.0 * k, color="#b9783f", fill_color="#9fd3ff", fill_opacity=.6, stroke_width=12), Line([0, -k, 0], [0, k, 0], color="#b9783f", stroke_width=7), Line([-.75 * k, 0, 0], [.75 * k, 0, 0], color="#b9783f", stroke_width=7)).move_to([x, y, 0])
        g.audit_ok = True
        return g

    def person(self, at, color="#3b6ea5", cap=False, k=1.0):
        o = pic(at)
        g = VGroup(RoundedRectangle(width=1.1 * k, height=1.5 * k, corner_radius=.25, stroke_width=0, fill_color=color, fill_opacity=1).move_to(o), Circle(.45 * k, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to(o + 1.15 * k * UP),
                   Dot(o + k * np.array([-.15, 1.18, 0]), radius=.05 * k, color="#10141b"), Dot(o + k * np.array([.15, 1.18, 0]), radius=.05 * k, color="#10141b"))
        if cap:
            g.add(RoundedRectangle(width=1.05 * k, height=.3 * k, corner_radius=.1, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to(o + 1.55 * k * UP), Rectangle(width=.8 * k, height=.12 * k, stroke_width=0, fill_color="#10141b", fill_opacity=1).move_to(o + 1.38 * k * UP))
        g.audit_ok = True
        return g

    def helm(self, at, k=1.0, turn=0.0):
        o = pic(at)
        a = np.arange(8) * PI / 4 + turn
        g = VGroup(Circle(.8 * k, color="#b9783f", stroke_width=13).move_to(o), *[Line(o, o + 1.08 * k * np.array([np.cos(q), np.sin(q), 0]), color="#b9783f", stroke_width=8) for q in a], Dot(o, radius=.17 * k, color="#e3c37a"))
        g.audit_ok = True
        return g

    def ship(self, at, deg=90.0, k=1.0):
        """A ship from above, its bow points along deg."""
        g = VGroup(Polygon([-1.5, -.45, 0], [.7, -.45, 0], [1.6, 0, 0], [.7, .45, 0], [-1.5, .45, 0], color=WHITE, fill_color=GREY_B, fill_opacity=1, stroke_width=3), Rectangle(width=.7, height=.55, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to([-.5, 0, 0]), Dot([.4, 0, 0], radius=.13, color=RED))
        g.scale(k, about_point=ORIGIN).rotate(deg * D, about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    CHAIN = (("position", OUTER), ("velocity", "#a9a4ff"), ("attitude", "#8fb8ff"), ("rate", INNER))

    def nest(self, items, o=(0, -.2), w=11.0, h=4.6):
        """Boxes inside boxes, the first name is the outermost."""
        g = VGroup()
        n = len(items)
        for j, (s, c) in enumerate(items):
            q = 1 - j / (n + .35)
            b = RoundedRectangle(width=w * q, height=h * q, corner_radius=.2, color=c, stroke_width=7, fill_color="#10141b", fill_opacity=1).move_to(pic(o))
            t = txt(s, 38 if n < 4 else 30, c)
            t.move_to(b.get_top() + (.32 if n < 4 else .27) * DOWN if j < n - 1 else b.get_center())
            g.add(VGroup(b, t))
        g.audit_ok = True
        return g

    def steps_(self, items, y=.4, w=2.45, size=36):
        """Blocks in a row with arrows: (name, colour)."""
        n = len(items)
        g = VGroup()
        for j, (s, c) in enumerate(items):
            x = (j - (n - 1) / 2) * (w + .75)
            g.add(self.block(s, (x, y), c, w, 1.2, size))
        a = VGroup(*[arrow2([(j - (n - 1) / 2) * (w + .75) + w / 2 + .06, y, 0], [(j + 1 - (n - 1) / 2) * (w + .75) - w / 2 - .06, y, 0], ORDER, sw=9, tip=.26) for j in range(n - 1)])
        return g, a

    def loops(self):
        """The two loops of one axis."""
        X = (-5.2, -2.0, 1.2, 4.0)
        y = .9
        b = VGroup(self.block("outer", (-4.3, y), OUTER, 2.3, 1.2, 42), self.block("inner", (-.4, y), INNER, 2.3, 1.2, 42), self.block("drone", (3.5, y), GREY_A, 2.3, 1.2, 42))
        a = VGroup(arrow2([-6.4, y, 0], [-5.5, y, 0], WHITE), arrow2([-3.1, y, 0], [-1.6, y, 0], ORDER, sw=10, tip=.3), arrow2([.8, y, 0], [2.3, y, 0], ORDER, sw=10, tip=.3))
        r = VGroup(T("rate", -2.35, 1.35, 36, ORDER), T("torque", 1.55, 1.35, 36, ORDER))
        f1 = VGroup(VMobject(color=INNER, stroke_width=7).set_points_as_corners([np.array(p, float) for p in ([3.2, .3, 0], [3.2, -.7, 0], [-.4, -.7, 0])]), arrow2([-.4, -.75, 0], [-.4, .25, 0], INNER, sw=7), T("gyro: rate", 1.4, -.35, 34, INNER))
        f2 = VGroup(VMobject(color=OUTER, stroke_width=7).set_points_as_corners([np.array(p, float) for p in ([3.9, .3, 0], [3.9, -1.9, 0], [-4.3, -1.9, 0])]), arrow2([-4.3, -1.95, 0], [-4.3, .25, 0], OUTER, sw=7), T("attitude", 0, -1.55, 34, OUTER))
        g = VGroup(b, a, r, f1, f2)
        g.audit_ok = True
        return g

    def quad(self, o=(-2.9, -.3), k=1.0, f=(1, 1, 1, 1), spin=False, push=False, numbers=None, turn=0.0):
        """The drone from above. f: the size of the thrust, in the order front right, rear left, front left, rear right."""
        o = pic(o)
        R = np.array([[np.cos(turn), -np.sin(turn), 0], [np.sin(turn), np.cos(turn), 0], [0, 0, 1]])
        c = [o + R @ (1.5 * k * np.array([x, y, 0.])) for x, y in ((1, 1), (-1, -1), (-1, 1), (1, -1))]
        g = VGroup(Line(c[0], c[1], color=GREY_B, stroke_width=14 * k), Line(c[2], c[3], color=GREY_B, stroke_width=14 * k),
                   RoundedRectangle(width=.95 * k, height=1.25 * k, corner_radius=.15, stroke_width=0, fill_color=GREY_B, fill_opacity=1).rotate(turn).move_to(o),
                   Triangle(color=EST, fill_color=EST, fill_opacity=1, stroke_width=0).scale(.22 * k).rotate(turn).move_to(o + R @ (.3 * k * UP)))
        for j, p in enumerate(c):
            q = SPIN1 if j < 2 else SPIN2
            g.add(Circle(.8 * k, color=q if spin else GREY_A, stroke_width=5, fill_color="#10141b", fill_opacity=.75).move_to(p))
            if spin:
                s = 1 if j < 2 else -1
                g.add(CurvedArrow(p + .5 * k * np.array([np.cos(s * -.6), np.sin(s * -.6), 0]), p + .5 * k * np.array([np.cos(s * 3.4), np.sin(s * 3.4), 0]), angle=s * 4.0, color=q, stroke_width=7, tip_length=.2))
            if push:
                g.add(Dot(p, radius=.42 * k * f[j] ** .5, color=ORDER))
        g.audit_ok = True
        return g

    def bars4(self, v, x0=-5.0, dx=1.35, y0=-2.0, s=.55, limit=True, names=False):
        """The four motors as bars (N). Red above the limit."""
        g = VGroup()
        for j, q in enumerate(v):
            g.add(Rectangle(width=.95, height=max(.03, s * min(q, TMAX)), stroke_width=0, fill_color=ORDER if q <= TMAX + 1e-6 else ORDER, fill_opacity=.9).move_to([x0 + j * dx, y0, 0], aligned_edge=DOWN))
            if q > TMAX + 1e-6:
                g.add(Rectangle(width=.95, height=s * (q - TMAX), stroke_width=0, fill_color=RED, fill_opacity=1).move_to([x0 + j * dx, y0 + s * TMAX, 0], aligned_edge=DOWN))
        if limit:
            g.add(DashedLine([x0 - .8, y0 + s * TMAX, 0], [x0 + 3 * dx + .8, y0 + s * TMAX, 0], color=GREEN, stroke_width=6))
        g.audit_ok = True
        return g


    def got(self, v, x0=1.2, dx=1.4, y0=-1.7, h=2.6, colors=None):
        """What is left of the four wishes (1 = all)."""
        g = VGroup()
        for j, (n, q) in enumerate(zip(("thrust", "roll", "pitch", "yaw"), v)):
            c = (colors or [GREEN if q > .99 else RED] * 4)[j] if colors else (GREEN if q > .99 else RED)
            g.add(DashedVMobject(Rectangle(width=.95, height=h, color=GREY_B, stroke_width=4).move_to([x0 + j * dx, y0, 0], aligned_edge=DOWN), 26), Rectangle(width=.95, height=max(.03, h * q), stroke_width=0, fill_color=c, fill_opacity=.9).move_to([x0 + j * dx, y0, 0], aligned_edge=DOWN), T(n, x0 + j * dx, y0 - .4, 34))
        g.audit_ok = True
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        g = self.drone((-3.6, -.6), 0, 1.0)
        self.show([FadeIn(g)], rt=.4)
        t.at("fly to the window", FadeIn(self.window(4.4, -.2)))
        t.at("three metres", FadeIn(DashedLine([-1.6, -.6, 0], [3.3, -.6, 0], color=EST, stroke_width=7)), FadeIn(T("3 m", .8, -1.2, 50, EST)))

    def p_open_2(self, t):
        self.show([FadeIn(self.drone((-1.5, -1.0), 0, 1.5))], rt=.4)
        t.at("push in the same direction", FadeIn(self.drone((-1.5, -1.0), 0, 1.5, (.9, .9))))
        t.at("pushes to the right", FadeIn(arrow2([2.2, -.7, 0], [4.4, -.7, 0], GREY_B, sw=12, tip=.36)), FadeIn(T("nothing pushes here", 4.0, -1.7, 38, RED)), FadeIn(self.x_(np.array([3.3, -.7, 0]), RED, .4, 11)))

    def p_open_3(self, t):
        g = self.drone((-3.4, -1.0), 0, 1.3, (.9, .9))
        self.show([FadeIn(g), FadeIn(self.window(5.2, -.2, .9))], rt=.4)
        t.at("It has to lean", self.go(g, lambda a: self.drone((-3.4, -1.0), 25 * smooth(a), 1.3, (.9, .9))), rt=1.3)
        o = np.array([-.6, -1.2, 0])
        q = o + 2.9 * np.array([np.sin(25 * D), np.cos(25 * D), 0])
        t.at("the push leans too", FadeIn(arrow2(o, q, ORDER, sw=13, tip=.38)))
        t.at("a part of it", FadeIn(arrow2(o, [q[0], o[1], 0], EST, sw=13, tip=.36)), FadeIn(DashedLine([q[0], o[1], 0], q, color=GREY_B, stroke_width=5)), FadeIn(T("to the window", 1.6, -1.8, 42, EST)))

    def p_open_4(self, t):
        d = self.drone((0, -2.2), 0, 1.1, (.8, .8))
        self.show([FadeIn(d)], rt=.1)
        g, a = self.steps_((("move", WHITE), ("lean", WHITE), ("turn", WHITE), ("torque", WHITE)), 1.2)
        t.at("But to lean", FadeIn(g[0]), FadeIn(a[0]), FadeIn(g[1]))
        t.at("it has to turn", FadeIn(a[1]), FadeIn(g[2]))
        t.at("it needs a torque", FadeIn(a[2]), FadeIn(g[3]))
        t.at("push harder than the others", self.go(d, lambda a: self.drone((0, -2.2), 8 * smooth(a), 1.1, (.8 + .3 * a, .8 - .3 * a))))

    def p_open_5(self, t):
        self.show([FadeIn(self.window(-5.0, .3, .8))], rt=.4)
        t.at("go to the window", FadeIn(T("one wish", -5.0, -1.3, 44)))
        t.at("is four numbers", FadeIn(VGroup(*[tex(rf"T_{j + 1}", size=70, color=ORDER).move_to([5.0, 1.8 - 1.1 * j, 0]) for j in range(4)])))
        t.at("get from the one", FadeIn(arrow2([-3.6, .2, 0], [-1.6, .2, 0], WHITE, sw=9, tip=.3)), FadeIn(self.block("?", (0, .2), EST, 2.6, 2.0, 100)), FadeIn(arrow2([1.6, .2, 0], [3.8, .2, 0], WHITE, sw=9, tip=.3)))

    def p_open_6(self, t):
        self.goals(t, ["One hard job, a chain of easy ones", "How far apart in speed", "How four propellers share the work", "What to give up when a motor is full"],
                   ["split one hard job", "how far apart in speed", "how four propellers share", "what to give up"], "After this lecture", 44, .6)

    # ============================================================ 1 - chain
    def p_chain_1(self, t):
        self.show([FadeIn(self.person((-4.4, -.8), "#223a5e", True, 1.2))], rt=.4)
        t.at("looks at the map", FadeIn(self.card(["map"], (-1.4, -.6, 0), 2.2, 50, EST)))
        t.at("steer north west", FadeIn(T("“steer north west”", 3.4, 1.2, 50, ORDER)))
        t.at("doesn't touch the wheel", FadeIn(self.helm((3.4, -1.1), .85)), FadeIn(self.x_(np.array([3.4, -1.1, 0]), RED, .7, 11)))

    def p_chain_2(self, t):
        h = self.helm((-1.7, -.9), .9)
        self.show([FadeIn(self.person((-4.3, -.8), "#3b6ea5", False, 1.2)), FadeIn(h)], rt=.4)
        t.at("only the compass", FadeIn(Circle(.75, color=GREY_B, stroke_width=8).move_to([1.6, -.9, 0])), FadeIn(arrow2([1.6, -1.4, 0], [1.2, -.4, 0], RED, sw=9, tip=.26)), FadeIn(T("compass", 1.6, -2.1, 36)))
        t.at("and the order", FadeIn(T("order", 1.6, 1.0, 44, ORDER)))
        s = self.ship((4.9, -.4), 90, .95)
        t.at("A wave pushes", FadeIn(s), FadeIn(arrow2([6.5, .4, 0], [5.5, .4, 0], INNER, sw=11, tip=.3)))
        t.at("corrects it at once", self.go(s, lambda a: self.ship((4.9, -.4), 90 + 22 * np.sin(PI * a), .95)), self.go(h, lambda a: self.helm((-1.7, -.9), .9, -1.2 * np.sin(PI * a))), rt=1.8)

    def p_chain_3(self, t):
        self.show([FadeIn(self.person((-4.8, -.6), "#223a5e", True)), FadeIn(self.person((4.8, -.6), "#3b6ea5"))], rt=.4)
        t.at("The captain thinks slowly", FadeIn(T("slow, far ahead", -4.4, -2.0, 40, OUTER)))
        t.at("The helmsman is quick", FadeIn(T("fast, just now", 4.4, -2.0, 40, INNER)))
        t.at("is an order", FadeIn(arrow2([-3.2, .2, 0], [3.2, .2, 0], ORDER, sw=13, tip=.4)), FadeIn(T("order", 0, .8, 54, ORDER)))
        t.at("that should be reached", FadeIn(T("a number to reach", 0, -.5, 42)))

    def p_chain_4(self, t):
        g = self.nest((("position", OUTER), ("speed", "#8fb8ff"), ("current", INNER)))
        self.show([], rt=.2)
        t.at("a cascade", FadeIn(T("cascade", 0, 2.45, 44, EST)))
        t.at("cares for the position", FadeIn(g[0]))
        t.at("the loop for the speed", FadeIn(g[1]))
        t.at("the loop for the current", FadeIn(g[2]))

    def p_chain_5(self, t):
        g = self.nest(self.CHAIN)
        self.show([FadeIn(T("PX4", 0, 2.45, 44, EST))], rt=.4)
        for j, s in enumerate(("Position, velocity", "velocity, attitude", "attitude, and rate", "and rate.")):
            t.at(s, FadeIn(g[j]), rt=.5)

    def p_chain_6(self, t):
        g, a = self.steps_((("go right", WHITE), ("lean 10°", OUTER), ("turn 30°/s", "#8fb8ff"), ("torque", INNER)), .5, 2.55, 34)
        self.show([FadeIn(self.drone((-4.6, -1.9), 0, .7))], rt=.4)
        t.at("fly to the right", FadeIn(g[0]))
        t.at("lean by ten degrees", FadeIn(a[0]), FadeIn(g[1]))
        t.at("thirty degrees per second", FadeIn(a[1]), FadeIn(g[2]))
        t.at("give me this torque", FadeIn(a[2]), FadeIn(g[3]))

    def p_chain_7(self, t):
        self.show([], rt=.2)
        t.at("one rule did all", FadeIn(self.block("attitude error, rate", (-3.9, 1.0), WHITE, 5.0, 1.2, 40)), FadeIn(arrow2([-1.3, 1.0, 0], [.4, 1.0, 0], WHITE)), FadeIn(self.block("one rule", (2.1, 1.0), EST, 3.0, 1.2, 44)), FadeIn(arrow2([3.7, 1.0, 0], [4.5, 1.0, 0], WHITE)), FadeIn(T("torque", 5.5, 1.0, 40, ORDER)))
        t.at("cut it in two", FadeIn(DashedLine([2.1, 2.1, 0], [2.1, -.2, 0], color=RED, stroke_width=9)), FadeIn(T("why cut it?", 0, -1.4, 64, RED)))

    def p_chain_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("a chain of loops", "a chain of loops", EST), ("The outer loop is slow", "outer: slow, gives orders", OUTER), ("The inner loop is fast", "inner: fast, carries them out", INNER)], 0, 1.2, 1.4, 54)

    # ============================================================ 2 - split
    def p_split_1(self, t):
        g = self.loops()
        self.show([FadeIn(g[0][2])], rt=.4)
        t.at("The outer loop looks", FadeIn(g[0][0]), FadeIn(g[1][0]), FadeIn(g[4]))
        t.at("orders a rate", FadeIn(g[1][1]), FadeIn(g[2][0]))
        t.at("The inner loop compares", FadeIn(g[0][1]), FadeIn(g[3]))
        t.at("orders the torque", FadeIn(g[1][2]), FadeIn(g[2][1]))

    def p_split_2(self, t):
        self.show([FadeIn(T("1 · the sensor", 0, 2.2, 50, EST))], rt=.4)
        t.at("There's a gyro", FadeIn(self.block("gyro", (-3.6, .3), GREEN, 3.0, 1.6, 56)))
        t.at("the rate.", FadeIn(arrow2([-2.0, .3, 0], [.4, .3, 0], INNER, sw=12, tip=.38)), FadeIn(self.block("inner loop", (2.6, .3), INNER, 4.0, 1.6, 50)))
        t.at("It measures it directly", FadeIn(T("directly, hundreds of times per second", 0, -1.7, 44)))

    def p_split_3(self, t):
        self.show([], rt=.2)
        t.at("Take two attitudes", FadeIn(Line([-4.6, -.6, 0], [4.6, -.6, 0], color=GREY_B, stroke_width=5)), FadeIn(Dot([-1.2, .2, 0], radius=.16, color=EST)), FadeIn(Dot([1.2, .9, 0], radius=.16, color=EST)))
        t.at("divide the difference", FadeIn(tex(r"\frac{\text{difference}}{\text{time}}", size=84).move_to([-4.6, 1.2, 0])), FadeIn(Line([-1.2, .2, 0], [1.2, .9, 0], color=EST, stroke_width=7)))
        t.at("makes the noise bigger", FadeIn(Line([-1.2, -.15, 0], [1.2, 1.25, 0], color=RED, stroke_width=6)), FadeIn(Line([-1.2, .55, 0], [1.2, .55, 0], color=RED, stroke_width=6)), FadeIn(T("a little noise,", 4.5, 1.6, 40, RED)), FadeIn(T("a wrong slope", 4.5, 1.0, 40, RED)))
        t.at("the shorter the time", FadeIn(T("shorter time: worse", 0, -1.7, 50, RED)))

    def p_split_4(self, t):
        g, P = self.graph((0, 2), (-62, 62), (-30, 0, 30), xname="time (s)", yname="rate (degrees per second)", o=(-5.2, -2.4), w=7.2, h=4.2)
        g[-2].move_to([1.5, -2.7, 0])
        self.show([FadeIn(g)], rt=.4)
        t.at("zero point zero five", FadeIn(T("noise 0.05°", 4.6, 1.6, 42)))
        t.at("two hundred times", FadeIn(T("200 per second", 4.6, .9, 38)))
        t.at("the noise in the rate", FadeIn(self.curve(P, TN[:-1], np.clip(RATE, -60, 60), RED, 4)), FadeIn(T("14°/s of noise", 4.6, -.3, 42, RED)))
        t.at("The real motion", FadeIn(self.curve(P, TN[:-1], TRUE, GREEN, 8)), FadeIn(T("real motion", 4.6, -1.3, 42, GREEN)))

    def p_split_5(self, t):
        g = self.drone((-3.4, -.8), 0, 1.3)
        self.show([FadeIn(T("2 · disturbances", 0, 2.2, 50, EST)), FadeIn(g)], rt=.4)
        t.at("A gust of wind", FadeIn(arrow2([-1.6, 1.4, 0], [-1.6, .2, 0], INNER, sw=13, tip=.38)), FadeIn(T("gust", -.6, .9, 42, INNER)), self.go(g, lambda a: self.drone((-3.4, -.8), 9 * np.sin(PI * a), 1.3)), rt=1.6)
        t.at("The rate changes first", FadeIn(T("first: the rate", 3.6, .4, 46, INNER)))
        t.at("long before the attitude", FadeIn(T("later: the attitude", 3.6, -.5, 46, OUTER)))
        t.at("corrects it right there", FadeIn(T("caught at once", 3.6, -1.8, 48, GREEN)))

    def p_split_6(self, t):
        self.show([FadeIn(T("3 · one after the other", 0, 2.2, 50, EST))], rt=.4)
        g = self.nest((("attitude", OUTER), ("rate", INNER)), (-2.6, -.6), 6.4, 3.4)
        g[1].set_z_index(5)
        t.at("start with the inner loop", FadeIn(g[1]), FadeIn(T("first", 3.4, .7, 50, INNER)))
        t.at("close the next one", FadeIn(g[0]), FadeIn(T("then", 3.4, -.3, 50, OUTER)))
        t.at("change the motors", FadeIn(T("new motors?", 3.6, -1.5, 42)), FadeIn(T("only the inner one", 3.6, -2.1, 42, INNER)))

    def satplot(self, second):
        g, P = self.graph((0, 120), (-75, 160), (150,), xname="time (s)", yname="to go (degrees)", o=(-5.4, -2.5), w=7.2, h=4.4)
        g[1].set_color(GREEN)
        g[-2].move_to([1.4, P(0, 0)[1] - .35, 0])
        m = slice(0, 6001, 50)
        return g, P, self.curve(P, TS[m], ONE[m], RED, 7), self.curve(P, TS[m], TWO[m], GREEN, 9)

    def p_split_7(self, t):
        g, P, a, b = self.satplot(False)
        self.show([FadeIn(T("4 · a speed limit", 4.4, 2.2, 42, EST))], rt=.4)
        t.at("you can limit an order", FadeIn(self.block("never faster", (-2.6, .4), ORDER, 5.0, 1.6, 54)))
        t.go("Do you remember")
        self.show([FadeIn(T("4 · a speed limit", 4.4, 2.2, 42, EST)), FadeIn(g)], rt=.5)
        t.at("sixty degrees past", Create(a, rate_func=linear), FadeIn(T("before: one rule", 4.65, -1.4, 36, RED)), rt=1.4)

    def p_split_8(self, t):
        g, P, a, b = self.satplot(True)
        self.show([FadeIn(g), FadeIn(a)], rt=.4)
        t.at("now it has two loops", FadeIn(T("two loops,", 4.5, 1.7, 42, GREEN)))
        t.at("four degrees per second", FadeIn(T("limit 4°/s", 4.5, 1.1, 42, GREEN)))
        t.at("slows down in time", Create(b, rate_func=linear), rt=1.6)
        t.at("after one minute", FadeIn(T("1 min", 4.5, -.2, 52, GREEN)))
        t.at("it took nearly two", FadeIn(T("before: nearly 2", 4.5, -1.6, 40, RED)))

    def p_split_9(self, t):
        self.show([], rt=.2)
        t.at("a speed limit", FadeIn(self.block("speed limit", (-3.4, .8), GREEN, 4.6, 1.5, 54)))
        t.at("it arrives earlier", FadeIn(arrow2([-1.0, .8, 0], [.8, .8, 0], WHITE, sw=11, tip=.36)), FadeIn(self.block("earlier", (3.2, .8), EST, 4.2, 1.5, 56)))
        t.at("If you can stop", FadeIn(T("can stop = no way back", 0, -1.2, 54)))

    def p_split_10(self, t):
        self.show([FadeIn(T("the order is a rate", 0, 2.1, 54, ORDER))], rt=.4)
        self.rows(t, [("The gyro measures it", "measured directly", WHITE), ("caught early", "disturbances caught early", WHITE), ("one loop after the other", "one loop after the other", WHITE), ("a speed limit", "a speed limit", GREEN)], 0, .9, 1.0, 46)

    # ============================================================ 3 - inner
    def p_inner_1(self, t):
        g = self.loops()
        self.show([FadeIn(g[0][1])], rt=.4)
        t.at("gets an order", FadeIn(g[1][1]), FadeIn(g[2][0]))
        t.at("measures the real rate", FadeIn(g[0][2]), FadeIn(g[1][2]), FadeIn(g[2][1]), FadeIn(g[3]))
        t.at("a P I controller", FadeIn(T("P + I", -.4, 2.0, 50, INNER)))

    def bodeplot(self, wi=40.0, name="loop gain"):
        g, P = self.chart((-5.8, -2.0), 7.4, 3.8, (0, 3), (-1.5, 1.5), None, name, 34)
        g.add(T("slow", -4.9, -2.45, 36, GREY_B), T("fast orders", .4, -2.45, 36, GREY_B), txt("1", 36, GREY_B).move_to(P(0, 0) + .35 * LEFT))
        x = np.linspace(0, 3, 120)
        L = wi / 10 ** x
        return g, P, x, L

    def p_inner_2(self, t):
        g, P, x, L = self.bodeplot()
        self.show([FadeIn(g)], rt=.4)
        t.at("Draw the open loop", FadeIn(self.curve(P, x, np.clip(np.log10(L), -1.5, 1.5), INNER, 9)))
        c = np.log10(40)
        t.at("that's the crossover", FadeIn(Dot(P(c, 0), radius=.16, color=EST)), FadeIn(T("crossover", 4.3, .9, 50, EST)))
        t.at("the speed of the loop", FadeIn(T("= its speed", 4.3, .1, 50, EST)))

    def closed(self, wi=40.0):
        g, P = self.chart((-5.8, -1.7), 7.4, 3.6, (0, 3), (0, 1.15), None, "what comes out", 34)
        g.add(T("slow", -4.9, -2.15, 36, GREY_B), T("fast orders", .4, -2.15, 36, GREY_B), txt("1", 36, GREY_B).move_to(P(0, 1) + .35 * LEFT))
        x = np.linspace(0, 3, 120)
        return g, P, x, wi / np.hypot(wi, 10 ** x)

    def p_inner_3(self, t):
        g, P, x, y = self.closed()
        self.show([FadeIn(g)], rt=.4)
        t.at("almost exactly one", FadeIn(self.curve(P, x[:50], y[:50], INNER, 10)), FadeIn(tex(r"\approx 1", size=100, color=GREEN).move_to([4.4, 1.3, 0])))
        t.at("You order ten degrees", FadeIn(T("order: 10°/s", 4.3, -.2, 42, ORDER)))
        t.at("you get ten degrees", FadeIn(T("get: 10°/s", 4.3, -.9, 42, GREEN)))

    def p_inner_4(self, t):
        g, P, x, y = self.closed()
        self.show([FadeIn(g), FadeIn(self.curve(P, x[:50], y[:50], INNER, 10))], rt=.4)
        t.at("nearly nothing comes out", Create(self.curve(P, x[49:], y[49:], INNER, 10)), rt=1.2)
        t.at("nobody follows", FadeIn(T("nobody follows", 4.4, .9, 42, RED)))
        c = np.log10(40)
        t.at("The limit between", FadeIn(DashedLine(P(c, 0), P(c, 1.1), color=EST, stroke_width=6)), FadeIn(T("crossover", 4.4, -.5, 44, EST)))

    def p_inner_5(self, t):
        self.show([FadeIn(self.person((-4.4, -.7), "#223a5e", True, 1.2))], rt=.4)
        t.at("as your orders are slow", FadeIn(arrow2([-3.2, .1, 0], [-1.2, .1, 0], ORDER, sw=12, tip=.36)), FadeIn(T("slow orders", -2.2, .8, 38, ORDER)))
        t.at("what do you notice", FadeIn(self.block("helm, waves, motors", (2.4, .1), INNER, 6.0, 1.7, 42)), FadeIn(T("what do you notice?", 1.6, -1.6, 50, EST)))

    def p_inner_6(self, t):
        self.show([FadeIn(self.block("outer", (-4.9, .8), OUTER, 2.4, 1.4, 46))], rt=.4)
        t.at("You say a rate", FadeIn(arrow2([-3.6, .8, 0], [-2.2, .8, 0], ORDER, sw=10, tip=.32)), FadeIn(T("rate", -2.9, 1.35, 36, ORDER)))
        t.at("there's a one", FadeIn(self.block("$1", (-.8, .8), GREEN, 2.4, 1.6, 90)), FadeIn(T("the inner loop", -.8, -.5, 38, INNER)))
        t.at("A rate becomes an angle", FadeIn(arrow2([.5, .8, 0], [1.8, .8, 0], WHITE)), FadeIn(self.block(r"$1/s", (3.2, .8), WHITE, 2.4, 1.6, 84)), FadeIn(arrow2([4.5, .8, 0], [5.5, .8, 0], WHITE)), FadeIn(T("angle", 6.0, 1.4, 34)))
        t.at("that's an integrator", FadeIn(T("an integrator", 3.2, -.5, 40)))

    def p_inner_7(self, t):
        self.show([], rt=.2)
        t.at("A single gain", FadeIn(tex(r"\text{rate} = k \cdot \text{error}", size=110, color=OUTER).move_to([0, 1.3, 0])))
        t.at("k degrees per second", FadeIn(T("1° wrong: order k degrees per second", 0, .1, 46)))
        t.at("Its crossover is simply k", FadeIn(tex(r"\text{crossover} = k", size=100, color=EST).move_to([0, -1.5, 0])))

    def p_inner_8(self, t):
        self.show([], rt=.2)
        t.at("forty radians per second", FadeIn(self.block("inner: 40 rad/s", (-3.4, 1.6), INNER, 5.6, 1.2, 46)))
        t.at("k is four", FadeIn(self.block("k = 4", (3.4, 1.6), OUTER, 4.0, 1.2, 50)))
        t.at("would be at four", FadeIn(T("with a real 1:", -2.6, -.2, 46)), FadeIn(T("4", 2.4, -.2, 60, GREEN)))
        t.at("three point nine eight", FadeIn(T("with the inner loop:", -2.6, -1.5, 46)), FadeIn(T("3.98", 2.4, -1.5, 60, GREEN)))

    def p_inner_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("a closed loop is almost a one", "inside its speed: a closed loop is almost 1", INNER), ("the inner loop disappears", "the inner loop disappears", GREEN), ("only an integrator is left", tex(r"\text{outer loop: } k \cdot \tfrac1s", size=90, color=OUTER), OUTER)], 0, 1.2, 1.5, 48)

    # ============================================================ 4 - apart
    def p_apart_1(self, t):
        self.show([FadeIn(self.person((-4.0, -.7), "#223a5e", True, 1.3)), FadeIn(T("“slow orders”", 2.4, 1.2, 60, GREEN))], rt=.4)
        t.at("gets impatient", FadeIn(T("and when they're fast?", 2.4, -.6, 50, RED)))

    def p_apart_2(self, t):
        s = self.ship((3.4, -.5), 90, 1.1)
        self.show([FadeIn(self.person((-5.0, -.8), "#223a5e", True, 1.1)), FadeIn(s)], rt=.2)
        sh = lambda a, b: self.go(s, lambda u: self.ship((3.4, -.5), a + (b - a) * smooth(u), 1.1))  # noqa: E731
        t.at("The captain shouts, left", FadeIn(T("left!", -2.6, 1.6, 52, ORDER)), rt=.4)
        t.at("The ship starts", sh(90, 98), rt=.5)
        t.at("more left", FadeIn(T("more left!", -1.9, .6, 56, ORDER)), rt=.5)
        t.at("turns quickly", sh(98, 150), rt=1.2)
        t.at("Right, right", FadeIn(T("right, right!", -1.8, -.5, 60, RED)))
        t.at("from one side to the other", sh(150, 40), rt=1.4)

    def p_apart_3(self, t):
        self.show([FadeIn(self.ship((0, -1.9), 40, .8))], rt=.3)
        t.at("Every order was carried out", FadeIn(self.card(["at the wheel:", "no mistake"], (-3.3, .9, 0), 5.4, 50, GREEN)))
        t.at("changed faster than the ship", FadeIn(self.card(["orders faster", "than the ship"], (3.3, .9, 0), 5.4, 50, RED)))

    COLS = {10: GREEN, 2: EST, 1: IN_, .5: RED}
    NAMES = {10: "10 × faster", 2: "2 × faster", 1: "same speed", .5: "half as fast"}

    def stepplot(self, T_=4.0):
        g, P = self.graph((0, T_), (0, 1.45), (), xname="time (s)", yname="angle", o=(-5.6, -2.3), w=7.0, h=4.3)
        g.add(DashedLine(P(0, 1), P(T_, 1), color=GREY_B, stroke_width=5))
        m = TC <= T_
        c = {n: self.curve(P, TC[m][::20], y[m][::20], self.COLS[n], 9) for n, y in ST.items()}
        return g, P, c

    def lab(self, n, j):
        return T(self.NAMES[n], 4.4, 1.6 - .9 * j, 44, self.COLS[n])

    def p_apart_4(self, t):
        g, P, c = self.stepplot()
        self.show([FadeIn(g), FadeIn(T("k = 4", 4.4, 2.35, 38, OUTER))], rt=.4)
        t.at("ten times faster", FadeIn(self.lab(10, 0)))
        t.at("goes to its target", Create(c[10], rate_func=linear), rt=1.5)

    def p_apart_5(self, t):
        g, P, c = self.stepplot()
        self.show([FadeIn(g), FadeIn(c[10]), FadeIn(self.lab(10, 0))], rt=.4)
        t.at("only two times faster", FadeIn(self.lab(2, 1)), Create(c[2], rate_func=linear), rt=1.4)
        t.at("both have the same speed", FadeIn(self.lab(1, 2)), Create(c[1], rate_func=linear), rt=1.6)

    def p_apart_6(self, t):
        g, P, c = self.stepplot(6.0 - .001)
        self.show([FadeIn(g), FadeIn(c[10]), FadeIn(c[1]), FadeIn(self.lab(10, 0)), FadeIn(self.lab(1, 1))], rt=.4)
        t.at("they fight", FadeIn(self.lab(.5, 2)))
        t.at("The angle swings", Create(c[.5], rate_func=linear), rt=2.2)
        t.at("didn't touch the outer loop", FadeIn(T("k is still 4", 4.4, -1.5, 44, OUTER)))

    def p_apart_7(self, t):
        self.show([FadeIn(self.bar(-2.4, -1.9, .4, OUTER, "outer", None, 1.6, 44)), FadeIn(self.bar(2.4, -1.9, 3.6, INNER, "inner", None, 1.6, 44))], rt=.4)
        t.at("how far apart", FadeIn(DoubleArrow([0, -1.45, 0], [0, 1.65, 0], color=EST, stroke_width=9, buff=0)), FadeIn(T("× ?", .8, .2, 64, EST)))

    def p_apart_8(self, t):
        self.show([], rt=.2)
        t.at("For the position", FadeIn(self.block("position: 1 rad/s", (-3.4, 1.4), OUTER, 5.6, 1.3, 46)))
        t.at("they take ten", FadeIn(self.block("roll: 10 rad/s", (3.4, 1.4), INNER, 5.2, 1.3, 46)))
        t.at("A factor of ten", FadeIn(T("factor 10", 0, -.3, 70, EST)))
        t.at("you have to check it", FadeIn(T("an assumption: check it at the end", 0, -1.8, 46, RED)))

    def p_apart_9(self, t):
        self.show([], rt=.2)
        t.at("you lose damping", FadeIn(T("smaller factor: less damping", 0, 1.7, 52, RED)))
        t.at("your derivation", FadeIn(self.card(["derivation D8", "how much damping is left?"], (0, -.6, 0), 8.0, 52, EST)))

    def p_apart_10(self, t):
        g, P = self.graph((0, 6), (0, 1.15), (), xname="time", yname="speed of a propeller", o=(-5.6, -2.0), w=6.6, h=3.7)
        x = np.linspace(0, 6, 200)
        self.show([FadeIn(g)], rt=.4)
        t.at("Because of the motors", FadeIn(VMobject(color=ORDER, stroke_width=7).set_points_as_corners([P(0, 0), P(1, 0), P(1, 1), P(6, 1)])), FadeIn(T("order", 3.6, 1.6, 44, ORDER)))
        t.at("needs some time", FadeIn(self.curve(P, x, np.where(x < 1, 0, 1 - np.exp(-(x - 1) / .9)), WHITE, 9)), FadeIn(T("motor", 3.6, .8, 44)))
        t.at("costs phase", FadeIn(T("lag costs phase", 4.0, -.4, 44, RED)))
        t.at("sets the limit", FadeIn(T("limit of the", 4.0, -1.4, 42, INNER)), FadeIn(T("inner loop", 4.0, -2.0, 42, INNER)))

    def p_apart_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("First the rate loop", "1 · the rate loop, with margin", INNER), ("what the closed loop really does", "2 · look at the closed loop", WHITE), ("you choose k", "3 · k, well below", OUTER), ("test the two together", "4 · test both together", GREEN)], 0, 1.5, 1.15, 50)

    def p_apart_12(self, t):
        g, a = self.steps_((("motor", GREY_A), ("rate", INNER), ("attitude", "#8fb8ff"), ("position", OUTER)), .6, 2.5, 42)
        self.show([FadeIn(g[0]), FadeIn(T("fast", -4.9, -.7, 42)), FadeIn(T("slow", 4.9, -.7, 42))], rt=.4)
        t.at("the rate loop can be", FadeIn(a[0]), FadeIn(g[1]))
        t.at("the attitude loop can be", FadeIn(a[1]), FadeIn(g[2]))
        t.at("you get to the window", FadeIn(a[2]), FadeIn(g[3]))

    def p_apart_13(self, t):
        self.show([], rt=.2)
        self.rows(t, [("clearly slower", "outer loop: clearly slower", OUTER), ("A factor of ten", "a factor of 10 is comfortable", GREEN), ("start to swing", "too close: they swing", RED)], 0, 1.2, 1.4, 54)

    # ============================================================ 5 - props
    def p_props_1(self, t):
        self.show([], rt=.2)
        t.at("ends with a torque", FadeIn(self.block("thrust + torque", (-3.7, .8), INNER, 5.2, 1.4, 48)))
        t.at("push this hard", FadeIn(T("“push this hard”", 3.4, .8, 50, ORDER)))
        t.at("from above", FadeIn(self.quad((0, -1.7), .5)))

    def p_props_2(self, t):
        self.show([FadeIn(self.quad((-2.9, -.35), 1.0))], rt=.4)
        t.at("The front is at the top", FadeIn(T("front", -2.9, 2.25, 40, EST)))
        t.at("two motors in front", FadeIn(T("2 in front, 2 at the back", 3.2, .8, 44)))
        t.at("two on the left", FadeIn(T("2 left, 2 right", 3.2, -.3, 44)))

    def p_props_3(self, t):
        g = self.drone((-3.0, -1.2), 0, 1.4, (.9, .9))
        self.show([FadeIn(g)], rt=.4)
        t.at("the total thrust", FadeIn(T("total thrust = sum", 3.4, 1.2, 46, ORDER)))
        t.at("however the drone leans", self.go(g, lambda a: self.drone((-3.0, -1.2), 28 * np.sin(2 * PI * a), 1.4, (.9, .9))), FadeIn(T("always the same axis", 3.4, 0, 44)), FadeIn(T("of the body", 3.4, -.6, 44)), rt=2.6)

    def p_props_4(self, t):
        g = self.drone((-3.2, -1.0), 0, 1.4, (.9, .9))
        self.show([FadeIn(g)], rt=.4)
        t.at("like a child on a seesaw", FadeIn(T("a lever", 3.2, 1.9, 46)))
        t.at("push harder than the two", self.go(g, lambda a: self.drone((-3.2, -1.0), 0, 1.4, (.9 + .6 * a, .9 - .6 * a))), rt=.8)
        t.at("tips over", self.go(g, lambda a: self.drone((-3.2, -1.0), 22 * smooth(a), 1.4, (1.5, .3))), rt=1.4)
        t.at("That's roll", FadeIn(T("left and right: roll", 3.4, .6, 46, ORDER)))
        t.at("it's pitch", FadeIn(T("front and back: pitch", 3.4, -.5, 46, ORDER)))

    def p_props_5(self, t):
        g = self.quad((-3.4, -.35), .95)
        o = np.array([-3.4, -.35, 0])
        self.show([FadeIn(g)], rt=.4)
        t.at("the arm, cross the force", FadeIn(tex(r"\boldsymbol\tau_i = \mathbf r_i \times \mathbf F_i", size=110, color=ORDER).move_to([3.2, 1.2, 0])))
        t.at("from the middle to the motor", FadeIn(arrow2(o, o + [1.35, 1.35, 0], EST, sw=11, tip=.34)), FadeIn(tex(r"\mathbf r_i", size=70, color=EST).move_to(o + [.25, .95, 0])))
        t.at("In the notebook", FadeIn(T("for all four: your notebook", 3.2, -.7, 40, GREY_A)))

    def p_props_6(self, t):
        g = self.quad((-2.9, -.35), .95)
        self.show([FadeIn(g)], rt=.4)
        t.at("turn on the spot", self.go(g, lambda a: self.quad((-2.9, -.35), .95, turn=.9 * smooth(a))), rt=1.8)
        t.at("Where should this torque", FadeIn(T("where does this", 3.4, .7, 48, EST)), FadeIn(T("torque come from?", 3.4, 0, 48, EST)))

    def p_props_7(self, t):
        o = np.array([-3.4, -.3, 0])
        bl = lambda a: VGroup(Line(o + 1.9 * np.array([np.cos(a), np.sin(a), 0]), o - 1.9 * np.array([np.cos(a), np.sin(a), 0]), color=GREY_A, stroke_width=22), Dot(o, radius=.2))  # noqa: E731
        g = bl(0)
        self.show([FadeIn(Circle(2.1, color=GREY_D, stroke_width=4).move_to(o)), FadeIn(g)], rt=.1)
        t.at("It comes from the air", self.go(g, lambda a: bl(5 * a)), FadeIn(T("the air", 3.4, 1.8, 50, INNER)), rt=2.0)
        t.at("That's drag", FadeIn(T("drag", 3.4, .9, 56, RED)))
        t.at("More speed gives more thrust", FadeIn(T("thrust grows with speed²", 3.3, -.4, 38, ORDER)))
        t.at("it gives more drag", FadeIn(T("drag grows with speed²", 3.3, -1.2, 38, RED)))

    def p_props_8(self, t):
        self.show([FadeIn(self.quad((-3.2, -.35), .95, spin=True))], rt=.4)
        t.at("twists the drone", FadeIn(T("each one twists", 3.4, 1.7, 48)))
        t.at("proportional to its thrust", FadeIn(tex(r"\lvert\tau_z\rvert = k_{\text{yaw}}\,T", size=100, color=ORDER).move_to([3.4, .3, 0])))
        t.at("The direction depends", FadeIn(T("direction: the spin", 3.4, -1.3, 44, EST)))

    def p_props_9(self, t):
        g = self.quad((-3.2, -.35), .95, spin=True)
        self.show([FadeIn(g)], rt=.4)
        t.at("two of them spin one way", FadeIn(T("2 one way", 3.4, 1.7, 48, SPIN1)))
        t.at("two spin the other way", FadeIn(T("2 the other way", 3.4, .9, 48, SPIN2)))
        t.at("the twists cancel", FadeIn(T("equal push: no turn", 3.4, -.4, 48, GREEN)))
        t.at("like a carousel", FadeIn(T("all the same: carousel", 3.4, -1.6, 42, RED)))

    def p_props_10(self, t):
        g = self.quad((-3.2, -.35), .95, spin=True, push=True, f=(.4, .4, .4, .4))
        self.show([FadeIn(g)], rt=.4)
        t.at("one pair a bit faster", FadeIn(T("one pair up", 3.4, 1.7, 46)), FadeIn(T("the other down", 3.4, 1.1, 46)))
        t.at("The total thrust stays", FadeIn(T("same thrust, no tipping", 3.5, -.1, 40, GREEN)))
        t.at("Which pair is it", FadeIn(T("which pair?", 3.4, -1.5, 58, EST)))

    def p_props_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Differences between left", "left and right: roll", ORDER), ("Differences between front", "front and back: pitch", ORDER), ("the two directions of spin", "the two spins: yaw", EST)], 0, 1.2, 1.4, 58)

    # ============================================================ 6 - mixer
    def four(self, x, names, color, size=48):
        return VGroup(*[self.block(n, (x, 1.75 - 1.2 * j), color, 2.7, .95, size) for j, n in enumerate(names)])

    WANT = ("thrust", "roll", "pitch", "yaw")

    def p_mixer_1(self, t):
        a, b = self.four(-4.4, [f"motor {j}" for j in (1, 2, 3, 4)], ORDER, 40), self.four(4.4, self.WANT, INNER, 40)
        self.show([], rt=.2)
        t.at("We have four motors", FadeIn(a), FadeIn(T("we choose", -1.4, .0, 40, ORDER)))
        t.at("what we want", FadeIn(b), FadeIn(T("we want", 1.6, .0, 40, INNER)))

    def p_mixer_2(self, t):
        a, b = self.four(-5.0, [f"motor {j}" for j in (1, 2, 3, 4)], ORDER, 40), self.four(5.0, self.WANT, INNER, 40)
        ln = VGroup(*[Line(p.get_right() + .08 * RIGHT, q.get_left() + .08 * LEFT, color=GREY_B, stroke_width=4) for p in a for q in b])
        self.show([FadeIn(a), FadeIn(b)], rt=.4)
        t.at("a simple sum", FadeIn(ln))
        t.at("a matrix, four by four", FadeIn(self.block("4 × 4", (0, .5), EST, 3.0, 1.5, 60)))
        t.at("called the mixer", FadeIn(T("the mixer", 0, -2.4, 46, EST)))

    def p_mixer_3(self, t):
        o = np.array([-3.4, .5, 0])
        g = VGroup(Line(o + [-1.6, 0, 0], o + [1.6, 0, 0], color=GREY_B, stroke_width=24), Line(o + [0, 0, 0], o + [0, -1.1, 0], color=GREY_B, stroke_width=24), Circle(.45, color=RED, fill_color=RED, fill_opacity=1).move_to(o + [-1.6, .45, 0]), Circle(.45, color=INNER, fill_color=INNER, fill_opacity=1).move_to(o + [1.6, .45, 0]), Line(o + [0, -1.2, 0], o + [0, -2.7, 0], color="#9fd3ff", stroke_width=14))
        g.audit_ok = True
        self.show([FadeIn(g)], rt=.4)
        t.at("one handle for hot", FadeIn(T("hot", -5.0, 2.0, 42, RED)))
        t.at("one for cold", FadeIn(T("cold", -1.8, 2.0, 42, INNER)))
        t.at("You want warm", FadeIn(T("warm, and a lot", 3.0, 1.0, 50)))
        t.at("translate your wish", FadeIn(T("wish into handles", 3.0, -.4, 50, EST)))

    def p_mixer_4(self, t):
        a, b = self.block("motors", (-4.6, .4), ORDER, 3.2, 1.6, 50), self.block("wishes", (4.6, .4), INNER, 3.2, 1.6, 50)
        self.show([FadeIn(a), FadeIn(b)], rt=.4)
        t.at("goes from the motors", FadeIn(arrow2([-2.8, .8, 0], [2.8, .8, 0], WHITE, sw=11, tip=.36)), FadeIn(T("mixer", 0, 1.35, 46)))
        t.at("the other direction", FadeIn(arrow2([2.8, 0, 0], [-2.8, 0, 0], GREEN, sw=11, tip=.36)))
        t.at("we need the inverse", FadeIn(T("its inverse", 0, -.6, 50, GREEN)))

    def p_mixer_5(self, t):
        self.show([FadeIn(tex(r"M^{-1}", size=190, color=GREEN).move_to([-3.4, .3, 0]))], rt=.4)
        t.at("there is an inverse", FadeIn(T("always there?", 3.0, 1.0, 58, EST)))
        t.at("What would have to go wrong", FadeIn(T("what could go wrong?", 3.0, -.5, 48, RED)))

    def p_mixer_6(self, t):
        self.show([], rt=.2)
        t.at("If k yaw were zero", FadeIn(tex(r"k_{\text{yaw}} = 0", size=84, color=RED).move_to([-3.6, 1.4, 0])), FadeIn(T("no way to turn", -3.6, .4, 44, RED)))
        g = VGroup(Line([1.2, 1.2, 0], [6.0, 1.2, 0], color=GREY_B, stroke_width=12), *[Circle(.5, color=GREY_A, stroke_width=5, fill_color="#10141b", fill_opacity=1).move_to([x, 1.2, 0]) for x in (1.5, 2.9, 4.3, 5.7)])
        g.audit_ok = True
        t.at("sat on one line", FadeIn(g), FadeIn(T("tips one way only", 3.6, .2, 44, RED)))
        t.at("With an X", FadeIn(self.quad((-1.6, -1.65), .45)), FadeIn(T("all four possible", 2.4, -1.65, 50, GREEN)))

    def p_mixer_7(self, t):
        h, x = 1.7, (-5.0, -3.6, -2.2, -.8)
        f = lambda r: VGroup(*[Rectangle(width=1.0, height=h + q * r, stroke_width=0, fill_color=ORDER, fill_opacity=.9).move_to([x[j], -1.8, 0], aligned_edge=DOWN) for j, q in enumerate((1, 1, -1, -1))])  # noqa: E731
        g = f(0)
        self.show([FadeIn(g), FadeIn(T("the motors", -2.9, -2.3, 40))], rt=.4)
        t.at("If you ask for more roll", self.go(g, lambda a: f(.7 * smooth(a))), FadeIn(T("more roll", 3.4, 1.4, 50, ORDER)), rt=1.4)
        t.at("The total thrust stays", FadeIn(T("same thrust", 3.4, .1, 46, GREEN)))
        t.at("so do pitch and yaw", FadeIn(T("same pitch and yaw", 3.4, -.8, 46, GREEN)))

    def p_mixer_8(self, t):
        self.show([], rt=.2)
        t.at("your derivation", FadeIn(self.card(["derivation D7", "the X, and its inverse"], (-2.6, .9, 0), 6.6, 48, EST)))
        o = np.array([4.2, .1, 0])
        t.at("points down", FadeIn(arrow2(o, o + [0, -2.0, 0], WHITE, sw=11, tip=.34)), FadeIn(T("z", 4.75, -1.6, 54)))
        t.at("the thrust points up", FadeIn(arrow2(o, o + [0, 1.8, 0], ORDER, sw=11, tip=.34)), FadeIn(T("thrust", 5.4, 1.5, 44, ORDER)))
        t.at("most mistakes", FadeIn(T("check the signs!", -2.6, -1.5, 52, RED)))

    def p_mixer_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The mixer is one matrix", "one matrix: the mixer", EST), ("translates four motors", "motors to thrust and torques", WHITE), ("Its inverse translates", "inverse: wishes to motors", GREEN)], 0, 1.2, 1.4, 54)

    # ============================================================ 7 - weak
    def p_weak_1(self, t):
        self.show([FadeIn(self.got((1, 1, 1, 1), -5.2, 1.4))], rt=.4)
        t.at("aren't equally easy", FadeIn(T("equally easy?", 3.4, -.2, 46, RED)))

    def plusdrone(self, k=1.0, o=(-3.0, -.2)):
        """The drone of the paper: a plus. One metre is 7 units."""
        o = pic(o)
        L = .315 * 7 * k
        g = VGroup(Line(o + L * LEFT, o + L * RIGHT, color=GREY_B, stroke_width=12), Line(o + L * UP, o + L * DOWN, color=GREY_B, stroke_width=12), Circle(.3, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to(o),
                   *[Circle(.55, color=GREY_A, stroke_width=5, fill_color="#10141b", fill_opacity=.8).move_to(o + L * u) for u in (UP, DOWN, LEFT, RIGHT)])
        g.audit_ok = True
        return g, o, L

    def p_weak_2(self, t):
        g, o, L = self.plusdrone()
        self.show([FadeIn(g)], rt=.4)
        t.at("thirty one and a half centimetres", FadeIn(Line(o, o + L * RIGHT, color=GREEN, stroke_width=14)), FadeIn(T("roll, pitch: 31.5 cm", 3.6, 1.0, 46, GREEN)))
        t.at("eight millimetres", FadeIn(Rectangle(width=7 * .008, height=.7, stroke_width=0, fill_color=RED, fill_opacity=1).move_to(o + .028 * RIGHT)), FadeIn(T("yaw: 8 mm", 3.6, -.4, 46, RED)))

    def p_weak_3(self, t):
        self.show([FadeIn(Line([-5.6, 1.2, 0], [5.6, 1.2, 0], color=GREEN, stroke_width=22)), FadeIn(T("31.5 cm", 0, 1.9, 48, GREEN))], rt=.4)
        t.at("we can compare them", FadeIn(Rectangle(width=11.2 / 39.36, height=.22, stroke_width=0, fill_color=RED, fill_opacity=1).move_to([-5.6 + 11.2 / 78.7, -.4, 0])), FadeIn(T("8 mm", -4.4, -.4, 48, RED)))
        t.at("What do these two numbers", FadeIn(T("so what?", 1.6, -1.2, 64, EST)))

    def p_weak_4(self, t):
        self.show([], rt=.2)
        t.at("push a little harder", FadeIn(T("one motor: a little more push", 0, 2.0, 46, ORDER)))
        t.at("The torque that tips", FadeIn(self.bar(-3.4, -2.0, 2.7, GREEN, "tips", "× 31.5 cm", 1.8, 44)))
        t.at("The torque that turns", FadeIn(self.bar(.4, -2.0, 2.7 / 39.36, RED, "turns", "× 8 mm", 1.8, 44)))
        t.at("thirty nine times less", FadeIn(T("39 × less", 4.4, -.2, 58, RED)))

    def p_weak_5(self, t):
        o = np.array([-4.6, .4, 0])
        self.show([FadeIn(Line(o + 1.3 * LEFT, o, color=GREY_B, stroke_width=26)), FadeIn(Line(o, o + 5.4 * RIGHT, color="#b9783f", stroke_width=22)), FadeIn(Dot(o, radius=.15))], rt=.4)
        t.at("push at the handle", FadeIn(arrow2(o + [5.1, 1.5, 0], o + [5.1, .25, 0], GREEN, sw=13, tip=.38)), FadeIn(T("roll, pitch", 3.0, 1.6, 46, GREEN)))
        t.at("right next to the hinge", FadeIn(arrow2(o + [.25, 1.5, 0], o + [.25, .25, 0], RED, sw=13, tip=.38)), FadeIn(T("yaw", -3.3, 1.6, 46, RED)))

    def p_weak_6(self, t):
        f = lambda r: VGroup(*[Rectangle(width=1.1, height=1.7 + q * r, stroke_width=0, fill_color=c, fill_opacity=.9).move_to([-5.0 + 1.5 * j, -1.9, 0], aligned_edge=DOWN) for j, (q, c) in enumerate(((1, SPIN1), (1, SPIN1), (-1, SPIN2), (-1, SPIN2)))])  # noqa: E731
        g = f(0)
        self.show([FadeIn(g)], rt=.4)
        t.at("One pair goes far up", self.go(g, lambda a: f(1.45 * smooth(a))), FadeIn(T("a little yaw,", 3.6, 1.2, 46, RED)), FadeIn(T("a lot of work", 3.6, .5, 46)), rt=1.6)
        t.at("can't go up forever", FadeIn(DashedLine([-5.8, 1.5, 0], [.2, 1.5, 0], color=GREEN, stroke_width=7)), FadeIn(T("the limit", 3.6, -1.0, 48, GREEN)))

    def p_weak_7(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Yaw is weak", "yaw is weak: a lever of millimetres", RED), ("A small yaw torque", "small yaw torque, large differences", ORDER)], 0, .8, 1.6, 50)

    # ============================================================ 8 - full
    def p_full_1(self, t):
        self.show([FadeIn(self.drone((-3.4, -.9), 0, 1.3, (.9, .9)))], rt=.4)
        t.at("only push", FadeIn(T("only push", 3.4, 1.7, 48, ORDER)))
        t.at("zero point three newtons", FadeIn(T("at least 0.3 N", 3.4, .3, 48)))
        t.at("not more than six", FadeIn(T("at most 6 N", 3.4, -.7, 48, GREEN)))

    def p_full_2(self, t):
        self.show([FadeIn(T("the order", 4.4, 2.3, 34, GREY_A))], rt=.2)
        t.at("A lot of thrust", FadeIn(VGroup(*[T(s, 4.4, 1.5 - .8 * j, 44, INNER) for j, s in enumerate(("much thrust", "some roll", "some pitch", "some yaw"))])))
        t.at("it gives us four numbers", FadeIn(self.bars4(FULL)), FadeIn(T("limit 6 N", .85, 1.75, 38, GREEN)))
        t.at("six point eight", FadeIn(T("6.8 N", -5.0, 2.15, 46, RED)))

    def p_full_3(self, t):
        g = self.bars4(FULL)
        self.show([FadeIn(g)], rt=.4)
        t.at("give this motor its six", FadeOut(g), FadeIn(self.bars4(np.minimum(FULL, TMAX))), FadeIn(T("just cut it?", 3.6, 1.0, 56, EST)))
        t.at("wrong with that", FadeIn(T("what's wrong?", 3.6, -.4, 56, RED)))

    def p_full_4(self, t):
        self.show([FadeIn(self.bars4(np.minimum(FULL, TMAX), -5.6, 1.1))], rt=.4)
        t.at("all of them are wrong", FadeIn(T("one motor, four wishes", 3.2, 2.1, 42, RED)))
        t.at("about half of the roll", FadeIn(self.got(np.r_[CUT[:3], CUT[3]], 1.2, 1.4)))
        t.at("in a different direction", FadeIn(T("a different direction", 3.2, -2.75, 40, RED)))

    def p_full_5(self, t):
        self.show([], rt=.2)
        t.at("nobody has decided that", FadeIn(self.card(["it just", "happened"], (-3.3, .3, 0), 5.0, 54, RED)))
        t.at("we choose what we give up", FadeIn(self.card(["we", "choose"], (3.3, .3, 0), 5.0, 54, GREEN)))

    def p_full_6(self, t):
        self.show([], rt=.2)
        t.at("You have thrust", FadeIn(VGroup(*[self.block(s, (-4.8 + 3.2 * j, .8), INNER, 2.8, 1.3, 46) for j, s in enumerate(self.WANT)])))
        t.at("need most", FadeIn(T("what is important?", 0, -.8, 52)))
        t.at("what can wait", FadeIn(T("what can wait?", 0, -1.8, 52, EST)))

    def p_full_7(self, t):
        g = self.drone((-4.0, -1.1), 0, 1.0, (.9, .9))
        self.show([FadeIn(g)], rt=.4)
        t.at("Roll and pitch tilt", self.go(g, lambda a: self.drone((-4.0, -1.1), 24 * smooth(a), 1.0, (.9, .9))), FadeIn(T("roll, pitch:", -3.6, 1.9, 44, GREEN)), rt=1.2)
        t.at("where the drone flies", FadeIn(T("where it flies", -3.6, 1.3, 44, GREEN)))
        q = self.quad((3.6, -.9), .7)
        t.at("Yaw only turns", FadeIn(q), FadeIn(T("yaw: only the nose", 3.6, 1.6, 44, EST)))
        t.at("still points in the same", self.go(q, lambda a: self.quad((3.6, -.9), .7, turn=1.2 * smooth(a))), rt=1.8)

    def p_full_8(self, t):
        self.show([FadeIn(self.quad((-4.2, -.3), .75)), FadeIn(self.window(-.8, .2, .9))], rt=.4)
        t.at("yaw can wait", FadeIn(T("yaw can wait", 4.0, 1.5, 52, EST)))
        t.at("isn't critical for hovering", FadeIn(T("PX4: not critical", 4.0, .2, 42)))
        t.at("it's weak anyway", FadeIn(T("and weak", 4.0, -.6, 42)))
        t.at("a lower priority", FadeIn(T("lower priority", 4.0, -1.8, 48, GREEN)))

    def p_full_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("the total thrust is possible", "1 · a possible thrust", WHITE), ("try the whole order", "2 · the whole order", WHITE), ("If it fits, take it", "fits? take it", GREEN), ("turn the yaw down", "3 · keep the rest, turn down the yaw", EST)], 0, 1.5, 1.15, 48)

    def p_full_10(self, t):
        g = self.bars4(FULL, -5.6, 1.1)
        self.show([FadeIn(g)], rt=.4)
        t.at("about half of the yaw", FadeOut(g), FadeIn(self.bars4(FIT, -5.6, 1.1)), FadeIn(self.got((1, 1, 1, YAW), 1.2, 1.4, colors=[GREEN, GREEN, GREEN, EST])))
        t.at("exactly at its limit", FadeIn(T("at the limit", -4.6, 2.05, 40, GREEN)))
        t.at("exactly what we ordered", FadeIn(T("exact", 2.6, 1.6, 48, GREEN)))

    def p_full_11(self, t):
        self.show([FadeIn(Line([-5.4, -1.8, 0], [.2, -1.8, 0], color=GREY_B, stroke_width=5)), FadeIn(Line([-5.4, -1.8, 0], [-5.4, 2.0, 0], color=GREY_B, stroke_width=5)), FadeIn(T("roll", -.2, -2.25, 38)), FadeIn(T("pitch", -4.7, 2.2, 38))], rt=.4)
        o, q = np.array([-5.4, -1.8, 0]), np.array([4.6, 3.2, 0])
        t.at("have to shrink too", FadeIn(arrow2(o, o + q, GREY_B, sw=10, tip=.36)))
        t.at("by the same factor", FadeIn(arrow2(o, o + .55 * q, GREEN, sw=14, tip=.4)), FadeIn(T("both × the same", 3.6, 1.0, 48, GREEN)))
        t.at("in the right direction", FadeIn(T("slower,", 3.6, -.3, 46)), FadeIn(T("same direction", 3.6, -1.0, 46, GREEN)))

    def p_full_12(self, t):
        self.show([], rt=.2)
        self.rows(t, [("choose what you give up", "a full motor: choose", RED), ("Yaw goes first", "yaw goes first", EST), ("Roll and pitch come last", "roll and pitch last, and together", GREEN)], 0, 1.2, 1.4, 54)

    # ============================================================ 9 - empty
    def pair(self, base, r, x0=-4.6, s=1.0, color=ORDER, boost=0.0):
        """Two sides of the drone: base thrust plus and minus r."""
        g = VGroup(Line([x0 - 1.0, -.9, 0], [x0 + 3.4, -.9, 0], color=WHITE, stroke_width=6))
        for x, v in ((x0, base + boost + r), (x0 + 2.4, base + boost - r)):
            c = color if v >= 0 else RED
            g.add(Rectangle(width=1.3, height=max(.04, abs(v) * s), stroke_width=0, fill_color=c, fill_opacity=.9).move_to([x, -.9, 0], aligned_edge=DOWN if v >= 0 else UP))
        g.audit_ok = True
        return g

    def p_empty_1(self, t):
        g = self.drone((-3.0, .8), 0, 1.2)
        self.show([FadeIn(g)], rt=.4)
        t.at("comes down quickly", self.go(g, lambda a: self.drone((-3.0, .8 - 1.6 * smooth(a)), 0, 1.2)), FadeIn(arrow2([.2, 1.0, 0], [.2, -1.0, 0], GREY_B, sw=11, tip=.36)), rt=1.4)
        t.at("nearly off", FadeIn(T("motors nearly off", 3.6, 1.2, 46)))
        t.at("a gust tips it", self.go(g, lambda a: self.drone((-3.0, -.8), 28 * smooth(a), 1.2)), FadeIn(T("a gust!", 3.6, -.4, 56, RED)), rt=1.0)

    def p_empty_2(self, t):
        g = self.pair(.7, 0)
        self.show([FadeIn(g), FadeIn(T("one side", -4.75, 2.2, 34)), FadeIn(T("other side", -2.1, 2.2, 34))], rt=.4)
        t.at("one side has to push more", self.go(g, lambda a: self.pair(.7, 1.6 * smooth(a))), rt=1.4)
        t.at("Less than nothing", FadeIn(T("less than zero?", 3.4, .8, 50, RED)))
        t.at("can't pull", FadeIn(T("a propeller can't pull", 3.4, -.4, 44, RED)))

    def p_empty_3(self, t):
        self.show([FadeIn(self.pair(.7, 1.6))], rt=.4)
        t.at("You have two choices", FadeIn(T("two choices", 3.4, .9, 56, EST)))
        t.at("both have a price", FadeIn(T("two prices", 3.4, -.5, 56, RED)))

    def p_empty_4(self, t):
        g = self.pair(.7, 1.6)
        self.show([FadeIn(g)], rt=.4)
        t.at("keep the thrust", self.go(g, lambda a: self.pair(.7, 1.6 - .9 * smooth(a))), FadeIn(T("1 · correct less", 3.4, 1.6, 50, EST)), rt=1.2)
        t.at("tipped for longer", FadeIn(T("tipped for longer", 3.4, .2, 44, RED)))
        t.at("with no thrust at all", FadeIn(T("no thrust: no correction", 3.4, -1.0, 42, RED)))

    def p_empty_5(self, t):
        g = self.pair(.7, 1.6)
        self.show([FadeIn(g)], rt=.4)
        t.at("raise all motors", self.go(g, lambda a: self.pair(.7, 1.6, boost=.9 * smooth(a))), FadeIn(T("2 · raise all", 3.4, 1.6, 50, EST)), rt=1.2)
        t.at("the full correction", FadeIn(T("full correction", 3.4, .5, 44, GREEN)))
        t.at("more thrust than you ordered", FadeIn(T("too much thrust", 3.4, -.4, 44, RED)))
        t.at("calls this air mode", FadeIn(T("PX4: Airmode", 3.4, -1.7, 48)))

    def p_empty_6(self, t):
        g = self.drone((-3.0, -1.6), 0, 1.1)
        self.show([FadeIn(g)], rt=.4)
        t.at("swings all the time", self.go(g, lambda a: self.drone((-3.0, -1.6 + 1.0 * a), 14 * np.sin(8 * PI * a), 1.1)), FadeIn(T("badly tuned: it swings", 3.5, 1.4, 42, RED)), rt=3.0)
        t.at("the drone climbs", self.go(g, lambda a: self.drone((-3.0, -.6 + 1.8 * a), 14 * np.sin(8 * PI * a), 1.1)), FadeIn(T("so it climbs", 3.5, 0, 52, RED)), rt=2.4)

    def p_empty_7(self, t):
        self.show([], rt=.2)
        t.at("only a decision", FadeIn(T("a decision", 0, 1.7, 64, EST)))
        t.at("written down", FadeIn(self.card(["written down"], (-3.2, -.4, 0), 5.0, 50, WHITE)))
        t.at("and tested", FadeIn(self.card(["tested"], (3.2, -.4, 0), 5.0, 50, GREEN)))
        t.at("In the project", FadeIn(T("your project: compare the two", 0, -2.2, 44, GREY_A)))

    def p_empty_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("correct less", "correct less", EST), ("raise the thrust", "or raise the thrust to make room", EST), ("decide it on purpose", "decide it on purpose", GREEN)], 0, 1.2, 1.4, 54)

    # ============================================================ recap
    def p_recap_1(self, t):
        g, a = self.steps_((("position", OUTER), ("attitude", "#8fb8ff"), ("rate", INNER), ("motors", ORDER)), .4, 2.5, 42)
        self.show([FadeIn(self.window(-4.9, 1.9, .5))], rt=.4)
        t.at("a chain of loops", FadeIn(g[0]), FadeIn(a[0]), FadeIn(g[1]))
        t.at("gave an order", FadeIn(a[1]), FadeIn(g[2]))
        t.at("down to the motors", FadeIn(a[2]), FadeIn(g[3]))

    def p_recap_2(self, t):
        self.show([FadeIn(self.nest((("attitude", OUTER), ("1", GREEN)), (-3.4, -.2), 5.6, 3.4))], rt=.4)
        t.at("keeps its distance", FadeIn(T("keep the distance", 3.2, 1.0, 50, OUTER)))
        t.at("makes the ship swing", FadeIn(T("or they swing", 3.2, -.4, 50, RED)))

    def p_recap_3(self, t):
        self.show([FadeIn(self.quad((-4.0, -.3), .85))], rt=.4)
        t.at("one matrix", FadeIn(T("4 motors, 4 wishes, 1 matrix", 2.7, 1.3, 42)))
        t.at("Yaw is the weak one", FadeIn(T("yaw is weak", 2.7, .1, 50, RED)))
        t.at("has to wait", FadeIn(T("yaw waits", 2.7, -1.1, 50, EST)))

    def p_recap_4(self, t):
        self.show([FadeIn(T("Module 7", 0, 2.0, 60, GREEN))], rt=.4)
        self.rows(t, [("a system with a matrix", "1 · a system as a matrix", WHITE), ("shape a loop", "2 · shape a loop", WHITE), ("a whole state", "3 · feed back a state", WHITE), ("point a satellite", "4 · point a satellite", WHITE), ("a hard job into easy ones", "5 · split a hard job", WHITE)], 0, 1.0, .85, 44)

    def p_recap_5(self, t):
        self.show([], rt=.2)
        t.at("In the notebook", FadeIn(self.card(["notebook", "two loops, mixer,", "full motors"], (-4.35, .1, 0), 4.2, 36, EST)))
        t.at("there's the project", FadeIn(self.card(["project", "the whole", "controller"], (.25, .1, 0), 3.6, 40, WHITE)))
        t.at("a real drone", FadeIn(self.card(["test stand", "a real", "drone"], (4.3, .1, 0), 3.6, 40, GREEN)))

    def p_recap_6(self, t):
        self.show([FadeIn(self.globe((-3.6, -.4), 1.3))], rt=.4)
        t.at("how to point a spacecraft", FadeIn(sat([-1.55, -.4, 0], 1.2)))
        t.at("somewhere else", FadeIn(DashedVMobject(Circle(2.55, color=EST, stroke_width=6).move_to([-3.6, -.4, 0]), 50)))
        t.at("How much fuel", FadeIn(T("how much fuel?", 3.6, .8, 50, EST)))
        t.at("which way is the cheapest", FadeIn(T("the cheapest way?", 3.6, -.5, 46, GREEN)))
