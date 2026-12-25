"""m07.L4 - Attitude control: the pictures.

The words are in L4_attitude_control.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: no natural frequency, damping ratio or gain formula of the loop for small errors (D6), no
derivative of an energy function, no torque for a given quaternion, no update of h for given numbers, no
gyroscopic term or limited torque as a vector of numbers. The gains of the simulations are not shown.
Sources: L4_attitude_control.sources.md.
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

ARR, OIL, Q4, H_ = VEC, "#7fc4ff", CS, "#c792ea"
LAW = r"\boldsymbol\tau = -k_p\,\delta\mathbf q_v - k_d\,\boldsymbol\omega"


# ---------------------------------------------------------------------------- a turning body. All attitudes are matrices here, with the axis and the angle of the error
def turn(J, axis, deg, T, spring, oil, rate=(0, 0, 0), limit=None, cancel=False, dt=.01):
    """Error angle (degrees), error times its axis, rate, torque and time on an even grid."""
    J, w = np.asarray(J, float), np.array(rate, float)
    r = Rot.from_rotvec(np.radians(deg) * unit(np.asarray(axis, float)))
    out = []
    for _ in range(int(round(T / dt)) + 1):
        v = r.as_rotvec()
        a = np.linalg.norm(v)
        e = v / a if a > 1e-12 else 0 * v
        g = -np.cross(w, J * w)
        u = -spring * np.sin(a / 2) * e - oil * w - (g if cancel else 0)
        n = np.linalg.norm(u)
        if limit and n > limit:
            u = u * limit / n
        out.append(np.r_[np.degrees(a), v, w, u])
        m = w + dt / 2 * (g + u) / J                                                     # middle of the step
        w = w + dt * (u - np.cross(m, J * m)) / J
        r = r * Rot.from_rotvec(m * dt)
    out = np.array(out)
    return dict(t=np.arange(len(out)) * dt, a=out[:, 0], v=out[:, 1:4], w=out[:, 4:7], u=out[:, 7:])


def last(t, bad):
    return t[np.flatnonzero(bad)[-1]]


J3, AX = np.array([10., 12, 8]), unit(np.array([1, -2, .5]))
BIGT = turn(J3, AX, 150, 60, 2, 6)
EN = .5 * (BIGT["w"] ** 2 * J3).sum(1) + 4 * (1 - np.cos(np.radians(BIGT["a"] / 2)))
EN = EN / EN[0]
assert round(last(BIGT["t"], BIGT["a"] > 1)) == 20 and np.diff(EN).max() < 1e-6 and round(np.linalg.norm(BIGT["u"][0]), 1) == 1.9
WEAK = turn(J3, AX, 150, 200, 2, 6, limit=.05)
_s = WEAK["v"] @ AX                                                                       # negative: past the target
assert 30 < WEAK["t"][np.flatnonzero(_s < 0)[0]] < 40 and 58 < -np.degrees(_s.min()) < 60 and 100 < last(WEAK["t"], WEAK["a"] > 1) < 120
assert 38 < np.linalg.norm(BIGT["u"][0]) / .05 < 40
# Example 7.1 of the book
_q = np.array([.6853, .6953, .1531, .1531])
BOOK = turn([1e4, 9e3, 1.2e4], _q[:3], 2 * np.degrees(np.arccos(_q[3])), 300, 50, 500, rate=np.radians([.53, .53, .053]))
assert round(BOOK["a"][0]) == 162 and 180 < last(BOOK["t"], BOOK["a"] > 1) < 195

# the long thin satellite, gains times the inertia as in Problem 7.2
JL = np.array([10., 12, 3])


def lean(cancel):
    """How far the body leaves the straight turn (degrees)."""
    dt, w, r, out = .01, np.zeros(3), Rot.from_rotvec(np.radians(150) * AX), []
    for _ in range(4001):
        v = r.as_rotvec()
        a = np.linalg.norm(v)
        h = np.sin(a / 2) * v / a
        out.append(2 * np.degrees(np.arcsin(np.linalg.norm(h - (h @ AX) * AX))))
        f = lambda q: -.2 * h - .6 * q - (0 if cancel else np.cross(q, JL * q) / JL)  # noqa: E731
        m = w + dt / 2 * f(w)
        w = w + dt * f(m)
        r = r * Rot.from_rotvec(m * dt)
    return np.array(out)


LE0, LE1 = lean(False), lean(True)
TL = np.arange(4001) * .01
assert 6.5 < LE0.max() < 7 and LE1.max() < .1
_u = np.ones(3) / 3 ** .5
GY = np.linalg.norm(np.cross(_u, J3 * _u))                                               # times the rate squared
assert round(GY * np.radians(10) ** 2, 3) == .05 and GY > 0


# ---------------------------------------------------------------------------- one axis: the angle itself, no quaternion
def one(deg, short, T=40, dt=.01):
    th, w, out = np.radians(deg), 0.0, []
    for _ in range(int(T / dt) + 1):
        out.append(np.degrees(th))
        p = np.sin(th / 2) * (np.sign(np.cos(th / 2)) if short else 1)
        w += dt * (-.2 * p - .6 * w)
        th += dt * w
    return np.array(out)


LONG, SHORT_ = one(300, False), one(300, True)
assert abs(LONG[-1]) < 1 and LONG.max() <= 300 and abs(SHORT_[-1] - 360) < 1
assert abs(one(350, False, 60)[-1]) < 1

# ---------------------------------------------------------------------------- slowly past the half turn, with noise
TD_ = np.arange(200) * .1
NOISY = np.cos(np.radians(np.linspace(179, 181, 200) / 2)) + .01 * np.random.default_rng(7).normal(size=200)
FLIPS = int((np.diff(np.sign(NOISY)) != 0).sum())
assert 90 < FLIPS < 100 and NOISY.min() > -.05 and NOISY.max() < .05
BAND = 2 * np.degrees(np.arcsin(.05))
assert round(180 + BAND) == 186 and round(180 - BAND) == 174


# ---------------------------------------------------------------------------- Example 7.7 of the book: half a turn and a terrible sensor
def lake77(band, seed=2, T=70, dt=.1):
    ax = np.array([1, 2, 3.]) / 14 ** .5
    J, r, w, h = 10 * ax, Rot.from_rotvec(np.pi * ax), np.zeros(3), 1
    g, a, H, old = np.random.default_rng(seed), [], [], np.r_[ax, 0]
    for _ in range(int(round(T / dt)) + 1):
        q = r.as_quat()
        q = q if q @ old >= 0 else -q
        old = q
        a.append(2 * np.degrees(np.arccos(min(1, abs(q[3])))))
        m = q + g.uniform(0, .2) * g.normal(size=4)
        m /= np.linalg.norm(m)
        if h * m[3] < -band:
            h = -h
        H.append(h)
        u = -h * m[:3] - w                                                               # the order, held for one step
        for _ in range(10):
            w = w + dt / 10 * u / J
            r = r * Rot.from_rotvec(w * dt / 10)
    return np.array(a), np.array(H)


T77 = np.arange(701) * .1
A0, H0 = lake77(0)
A4, H4 = lake77(.4)
_late = last(T77, A0 > 90) - last(T77, A4 > 90)
assert (np.diff(H4) != 0).sum() == 0 and (np.diff(H0) != 0).sum() > 10 and 1.5 < _late < 5, (_late, (np.diff(H0) != 0).sum())


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def star(self, x, y, k=1.0):
        return Star(5, outer_radius=.42 * k, inner_radius=.18 * k, color=EST, fill_color=EST, fill_opacity=1, stroke_width=2).move_to([x, y, 0])

    def top(self, o, deg, k=1.5):
        """The satellite from above. Its telescope looks along deg (from the right, counterclockwise)."""
        g = self.craft_top(pic(o), deg, k)
        g.audit_ok = True
        return g

    def go(self, m, f):
        """Redraw m as f(alpha)."""
        def draw(q, a):
            q.become(f(a))
            q.audit_ok = True
        return UpdateFromAlphaFunc(m, draw, rate_func=linear)

    def eye(self, o, L, deg, color=WHITE, sw=6):
        """A dashed line of sight."""
        return DashedLine(pic(o), flat(pic(o), L, deg * D), color=color, stroke_width=sw, dash_length=.18)

    def needle(self, o, L, deg, k=2.4):
        """The error arrow: its length is k times the sine of half the angle."""
        return arrow2(pic(o), flat(pic(o), max(.35, k * np.sin(np.radians(L) / 2)), deg * D), ARR, sw=13, tip=.4)

    def door(self, o, deg, k=1.0):
        """A door from above: the wall, the hinge, the door and its closer."""
        o = pic(o)
        p = o + 3.1 * k * np.array([np.cos(np.radians(-deg)), np.sin(np.radians(-deg)), 0])
        c = o + 1.1 * k * np.array([np.cos(np.radians(-deg)), np.sin(np.radians(-deg)), 0])
        g = VGroup(Line(o + 1.8 * k * LEFT, o + .1 * LEFT, color=GREY_B, stroke_width=26), Line(o + 3.2 * k * RIGHT, o + 4.4 * k * RIGHT, color=GREY_B, stroke_width=26),
                   Line(o, p, color="#b9783f", stroke_width=20), Line(o + [.9 * k, .42 * k, 0], c, color=GREY_A, stroke_width=7),
                   RoundedRectangle(width=1.3 * k, height=.4 * k, corner_radius=.08, stroke_width=0, fill_color=ARR, fill_opacity=1).move_to(o + [.75 * k, .5 * k, 0]), Dot(o, radius=.13, color=WHITE))
        g.audit_ok = True
        return g

    def swing(self, deg, o=(-3.2, 0), k=1.0):
        """A child on a swing whose ropes are twisted by deg. At zero the child looks at us."""
        o = pic(o)
        a = np.radians(deg)
        s = np.linspace(0, 1, 60)
        w, y1, y0 = .62 * k, 2.1 * k, -1.15 * k
        r = [VMobject(color=c, stroke_width=9).set_points_as_corners([o + [q * w * np.cos(a * u), y1 + (y0 - y1) * u, 0] for u in s]) for q, c in ((1, "#e3c37a"), (-1, "#b08d4a"))]
        c, h = o + [0, y0 + .55 * k, 0], np.cos(a)
        g = VGroup(Line(o + [-1.5 * k, y1, 0], o + [1.5 * k, y1, 0], color=GREY_B, stroke_width=16), *r,
                   RoundedRectangle(width=(.35 + 1.05 * abs(h)) * k, height=.16 * k, corner_radius=.05, stroke_width=0, fill_color="#8a5a44", fill_opacity=1).move_to(o + [0, y0, 0]),
                   RoundedRectangle(width=.72 * k, height=.95 * k, corner_radius=.2, stroke_width=0, fill_color="#3b6ea5", fill_opacity=1).move_to(c),
                   Circle(.36 * k, stroke_width=0, fill_color=SKIN if h > -.15 else "#6b4423", fill_opacity=1).move_to(c + .8 * k * UP))
        for d in (-.42, .42):
            if np.cos(a + d) > .25:
                g.add(Dot(c + [.33 * k * np.sin(a + d), .85 * k, 0], radius=.055 * k, color="#10141b"))
        g.audit_ok = True
        return g

    def bowl(self, o=(-2.9, -1.7), k=1.0):
        x = np.linspace(-2.6, 2.6, 80)
        return VMobject(color=GREY_B, stroke_width=11).set_points_as_corners([pic(o) + k * np.array([u, .42 * u * u, 0]) for u in x])

    def ball(self, u, o=(-2.9, -1.7), k=1.0):
        n = unit(np.array([-.84 * u, 1, 0]))
        return Dot(pic(o) + k * np.array([u, .42 * u * u, 0]) + .3 * n, radius=.24, color=EST)

    @staticmethod
    def rolling(a, T=12.0):
        """The place of the marble (its size only shrinks)."""
        s = a * T
        return 2.3 * np.exp(-.32 * s) * np.cos(2.4 * s)

    def pond(self, s, o=(-2.8, -.2), k=1.0):
        """The lake with a person. s: way along the shore from the start, + left and - right, 1 = the house."""
        o = pic(o)
        P = lambda q: o + k * np.array([-2.55 * np.sin(np.pi * q), -1.75 * np.cos(np.pi * q), 0])  # noqa: E731
        h = o + k * np.array([0, 1.75, 0])
        g = VGroup(Ellipse(width=4.5 * k, height=2.9 * k, color="#2f6fa5", fill_color="#1d4c78", fill_opacity=1, stroke_width=5).move_to(o),
                   Rectangle(width=.62 * k, height=.5 * k, stroke_width=0, fill_color="#b9783f", fill_opacity=1).move_to(h + .1 * UP), Polygon(h + [-.42 * k, .34 * k, 0], h + [.42 * k, .34 * k, 0], h + [0, .8 * k, 0], stroke_width=0, fill_color=RED, fill_opacity=1),
                   Dot(P(s) + .32 * k * UP, radius=.16 * k, color=SKIN), Line(P(s) + .18 * k * UP, P(s) + .3 * k * DOWN, color=EST, stroke_width=17 * k))
        g.audit_ok = True
        return g

    def two(self, o=(-3.0, -.2), R=2.0, left=RED, right=GREEN):
        """The circle of q four and the arrow with its two resting places."""
        o, R, g = self.circle_q((o[0], o[1], 0), R, names=False)
        return o, R, VGroup(g, Dot(o + R * RIGHT, radius=.2, color=right), Dot(o + R * LEFT, radius=.2, color=left), tex("+1", size=52, color=right).move_to(o + (R + .62) * RIGHT + .4 * UP), tex("-1", size=52, color=left).move_to(o + (R + .62) * LEFT + .4 * UP))

    def push_ring(self, o, R, f, color=IN_, n=12, lo=.12):
        """Little arrows along a circle. f(angle from the top, clockwise, -180..180) = push, + is clockwise."""
        g = VGroup()
        for j in range(n):
            a = -180 + (j + .5) * 360 / n
            p = f(a)
            r = np.radians(a)
            c, d = pic(o) + R * np.array([np.sin(r), np.cos(r), 0]), np.array([np.cos(r), -np.sin(r), 0])
            if abs(p) > lo:
                L = .32 * abs(p) + .2
                g.add(arrow2(c - np.sign(p) * L * d, c + np.sign(p) * L * d, color, sw=9, tip=.26))
            else:
                g.add(Dot(c, radius=.1, color=color))
        g.audit_ok = True
        return g

    def law(self, y, size=100, sign=None):
        """The rule in coloured pieces."""
        s = {None: "", "sign": r"\operatorname{sign}(\delta q_4)\,", "h": "h\\,"}[sign]
        q = MathTex(r"\boldsymbol\tau", "=", r"-\,k_p\,", s or r"\,", r"\delta\mathbf q_v", r"-\,k_d\,", r"\boldsymbol\omega", font_size=size).move_to([0, y, 0])
        q[2].set_color(ARR), q[4].set_color(ARR), q[5].set_color(OIL), q[6].set_color(OIL), q[3].set_color(H_ if sign == "h" else Q4)
        return q

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.top((-1.0, -.4), 0, 1.7))], rt=.4)
        t.at("there's a star", FadeIn(self.star(-5.4, 2.0, 1.4)))
        t.at("the telescope looks", FadeIn(self.eye((.9, -.4), 4.2, 0, GREY_B)))
        t.at("one hundred and fifty degrees", FadeIn(Arc(2.35, 0, 150 * D, arc_center=[-1, -.4, 0], color=ARR, stroke_width=9)), FadeIn(T("150°", .5, 2.2, 66, ARR)))

    def p_open_2(self, t):
        g = self.top((-3.4, -.3), 0, 1.9)
        self.show([FadeIn(g)], rt=.4)
        t.at("a few small wheels", FadeIn(Circle(.7, color=GREEN, stroke_width=10).move_to([1.6, .9, 0])), FadeIn(T("small wheels", 4.2, .9, 44, GREEN)))
        t.at("a few small jets", FadeIn(Polygon([1.3, -.6, 0], [1.3, -1.1, 0], [2.1, -1.3, 0], [2.1, -.4, 0], color=GREY_A, fill_color=GREY_B, fill_opacity=1, stroke_width=3)), FadeIn(T("small jets", 4.0, -.85, 44, IN_)))
        t.at("a little twist", self.go(g, lambda a: self.top((-3.4, -.3), 25 * smooth(a), 1.9)), rt=1.6)

    def p_open_3(self, t):
        b = VGroup(self.hand((-4.0, -1.9), .9), self.broom((-4.0, -1.9), 5, .9))
        self.show([FadeIn(b)], rt=.4)
        t.at("That was one angle", FadeIn(T("one small angle", -3.6, 2.0, 44, STATE_)))
        g = self.top((2.9, -.6), 20, 1.5)
        t.at("Now we have a body", FadeIn(g))
        t.at("around any axis", FadeIn(T("any axis, any angle", 2.9, 2.0, 44, ARR)), self.go(g, lambda a: self.top((2.9, -.6), 20 + 160 * smooth(a), 1.5)), rt=2.2)

    def p_open_4(self, t):
        self.show([FadeIn(self.block("?", (.3, 0), EST, 2.2, 1.8, 90))], rt=.4)
        t.at("knows where it is", FadeIn(self.block("where it is", (-4.45, 1.2), WHITE, 4.2, 1.3, 36)))
        t.at("where it should be", FadeIn(self.block("where it should be", (-4.45, -1.2), GREEN, 4.2, 1.3, 32)))
        t.at("make a twist", FadeIn(arrow2([-2.3, 1.0, 0], [-1.0, .3, 0], WHITE)), FadeIn(arrow2([-2.3, -1.0, 0], [-1.0, -.3, 0], WHITE)), FadeIn(arrow2([1.5, 0, 0], [2.9, 0, 0], IN_, sw=11, tip=.36)), FadeIn(T("a twist", 4.7, 0, 58, IN_)))

    def p_open_5(self, t):
        g = self.top((-3.4, -.5), 100, 1.5)
        self.show([FadeIn(g), FadeIn(self.star(-3.4 + 3.4 * np.cos(.6), -.5 + 3.4 * np.sin(.6)))], rt=.4)
        t.at("this job regulation", FadeIn(T("regulation", 3.2, 1.9, 60, EST)))
        t.at("one fixed attitude", FadeIn(T("one fixed attitude", 3.4, .6, 46, GREEN)), self.go(g, lambda a: self.top((-3.4, -.5), 100 - (100 - np.degrees(.6)) * smooth(a), 1.5)), rt=2.0)
        t.at("bring it to rest", FadeIn(T("and at rest", 3.4, -.4, 46, OIL)))
        t.at("Hubble telescope", FadeIn(T("like Hubble", 3.4, -1.7, 44, GREY_A)))

    def p_open_6(self, t):
        self.goals(t, ["One short rule that points", "Why it always arrives", "The long way round, and the cure", "What weak wheels do to it"],
                   ["one short rule", "why it always arrives", "turns the long way round", "the wheels are too weak"], "After this lecture", 44, .6)

    # ============================================================ 1 - error
    def p_error_1(self, t):
        self.show([FadeIn(VGroup(self.hand((-4.0, -1.9), .9), self.broom((-4.0, -1.9), 12, .9)))], rt=.4)
        t.at("one number, the angle", FadeIn(T("one number", -3.6, 2.0, 48, STATE_)))
        t.at("For a satellite", FadeIn(self.top((3.0, -.5), 35, 1.5)), FadeIn(T("not enough", 3.0, 2.0, 48, RED)))

    def tilt(self, a, o=(-3.2, -.3), s=1.7):
        """A spacecraft that is wrong by a degrees about one axis, and that axis."""
        v = View(25, 24).at((o[0], o[1], 0), s)
        e = unit(np.array([.25, -.45, 1.0]))
        c = spacecraft(v, lambda: A_ax(e, a * D).T, .95, live=False)
        ax = VGroup(DashedLine(v.p(-1.25 * e), v.p(1.5 * e), color=ARR, stroke_width=6, dash_length=.16))
        g = VGroup(c, ax)
        g.audit_ok = True
        return g, v, e

    def p_error_2(self, t):
        g, v, e = self.tilt(70)
        self.show([FadeIn(g)], rt=.4)
        t.at("one single turn", self.go(g, lambda a: self.tilt(70 * (1 - smooth(a)))[0]), rt=2.4)
        t.at("one axis", FadeIn(T("one axis", 3.4, .8, 58, ARR)))
        t.at("one angle", FadeIn(T("+ one angle", 3.4, -.5, 58, ARR)))

    def p_error_3(self, t):
        self.show([], rt=.2)
        t.at("The error quaternion", FadeIn(T("the error quaternion", 0, 2.0, 52, GREY_A)))
        t.at("the attitude that you have", FadeIn(tex(r"\delta q = q \otimes q_{\text{ref}}^{-1}", size=140, color=ARR).move_to([0, .5, 0])), FadeIn(arrow2([-.6, -1.7, 0], [-.35, -.3, 0], WHITE)), FadeIn(T("you have", -1.5, -2.1, 44)))
        t.at("the attitude that you want", FadeIn(arrow2([2.9, -1.7, 0], [2.6, -.3, 0], GREEN)), FadeIn(T("you want, undone", 3.5, -2.1, 44, GREEN)))

    def dq(self, at, size=88):
        a = MathTex(r"\mathbf e\,\sin\tfrac{\varphi}{2}", font_size=size, color=ARR)
        b = MathTex(r"\cos\tfrac{\varphi}{2}", font_size=size, color=Q4).next_to(a, DOWN, buff=.4)
        m = VGroup(a, b)
        w, h, c = a.width / 2 + .3, m.height / 2 + .25, m.get_center()
        br = VGroup(*[VMobject(color=WHITE, stroke_width=6).set_points_as_corners([c + [q * (w - .2), h, 0], c + [q * w, h, 0], c + [q * w, -h, 0], c + [q * (w - .2), -h, 0]]) for q in (-1, 1)])
        return VGroup(tex(r"\delta q =", size=size).next_to(br, LEFT, buff=.25), a, b, br).move_to(pic(at))

    def p_error_4(self, t):
        g, v, e = self.tilt(70)
        self.show([FadeIn(g)], rt=.4)
        q = self.dq((3.1, .3))
        t.at("The first three numbers", FadeIn(q[0]), FadeIn(q[1]), FadeIn(q[3]))
        t.at("along the axis", FadeIn(arrow2(v.p(0 * e), v.p(1.45 * e), ARR, sw=13, tip=.4)))
        t.at("the sine of half the angle", Indicate(q[1], color=WHITE), FadeIn(T("length: sine of half", 3.1, -2.0, 44, ARR)))

    def p_error_5(self, t):
        self.show([FadeIn(self.eye((-5.4, -.8), 5.0, 0, GREY_B)), FadeIn(self.eye((-5.4, -.8), 5.0, 10, WHITE)), FadeIn(T("10°", -.0, -.3, 56))], rt=.4)
        t.at("five degrees", FadeIn(tex(r"\tfrac{\varphi}{2} = 5^\circ", size=80).move_to([3.8, 1.5, 0])))
        t.at("zero point zero nine", FadeIn(tex(r"\sin 5^\circ = 0.09", size=80, color=ARR).move_to([3.8, -.1, 0])))
        t.at("A short arrow", FadeIn(arrow2([3.4, -1.7, 0], [4.05, -1.7, 0], ARR, sw=13, tip=.35)))
        assert f"{np.sin(5 * D):.2f}" == "0.09"

    def sines(self, x1, co=False):
        g, P = self.chart((-5.6, -2.0), 7.0, 3.9, (0, 180), (0, 1), None, "length of the arrow" if not co else None, 34)
        for v in (90, 180):
            g.add(txt(f"{v}°", 34, GREY_B).move_to(P(v, 0) + .4 * DOWN))
        g.add(txt("1", 34, GREY_B).move_to(P(0, 1) + .35 * LEFT))
        x = np.linspace(0, x1, 80)
        return g, P, self.curve(P, x, np.sin(x * D / 2), ARR, 9)

    def p_error_6(self, t):
        g, P, c = self.sines(90)
        self.show([FadeIn(g)], rt=.4)
        t.at("the arrow grows", Create(c, rate_func=linear), rt=1.4)
        t.at("zero point seven", FadeIn(Dot(P(90, np.sin(45 * D)), radius=.13, color=ARR)), FadeIn(T("0.7", 0, 0, 48, ARR).move_to(P(90, .55))))
        x = np.linspace(90, 180, 60)
        t.at("one hundred and eighty degrees", Create(self.curve(P, x, np.sin(x * D / 2), ARR, 9)), rt=1.0)
        t.at("exactly one", FadeIn(Dot(P(180, 1), radius=.13, color=ARR)), FadeIn(T("half a turn:", 4.4, 1.6, 40)), FadeIn(T("longest arrow", 4.4, 1.0, 40, ARR)))

    def p_error_7(self, t):
        g, P, c = self.sines(180)
        x = np.linspace(0, 180, 90)
        k = self.curve(P, x, np.cos(x * D / 2), Q4, 9)
        self.show([FadeIn(g[:-2]), FadeIn(g[-1]), FadeIn(g[-2]), FadeIn(c)], rt=.4)
        t.at("the cosine of half", FadeIn(tex(r"\delta q_4", size=84, color=Q4).move_to([4.2, 1.5, 0])), FadeIn(Dot(P(0, 1), radius=.13, color=Q4)))
        t.at("Then it falls", Create(k, rate_func=linear), rt=1.3)
        t.at("it's zero", FadeIn(Dot(P(180, 0), radius=.15, color=Q4)), FadeIn(T("half a turn:", 4.4, .1, 42)), FadeIn(T("zero", 4.4, -.6, 48, Q4)))

    def p_error_8(self, t):
        o = pic((-3.2, -.2))
        c = VGroup(Circle(2.1, color=GREY_B, fill_color="#10141b", fill_opacity=1, stroke_width=9).move_to(o), *[Line(o + 1.85 * np.array([np.cos(a), np.sin(a), 0]), o + 2.05 * np.array([np.cos(a), np.sin(a), 0]), color=GREY_B, stroke_width=5) for a in np.arange(12) * PI / 6])
        n = self.needle((-3.2, -.2), 60, 35, 3.4)
        self.show([FadeIn(c), FadeIn(n)], rt=.4)
        t.at("the axis on which", FadeIn(T("direction: the axis", 3.3, 1.5, 44, ARR)))
        t.at("how wrong you are", FadeIn(T("length: how wrong", 3.3, .5, 44, ARR)))
        t.at("in the axes of the satellite", FadeIn(T("in the axes of the satellite", 3.3, -1.1, 38)))
        t.at("the wheels are bolted on", FadeIn(Circle(.4, color=GREEN, stroke_width=9).move_to([3.3, -2.1, 0])))

    def p_error_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("the first three numbers", tex(r"\delta q = \begin{bmatrix}\delta\mathbf q_v\\ \delta q_4\end{bmatrix}", size=80, color=ARR), ARR), ("along the axis of the error", "the arrow points along the axis of the error", WHITE), ("it gets longer", "and grows, up to half a turn", ARR)], 0, 1.4, 1.75, 44)

    # ============================================================ 2 - spring
    def p_spring_1(self, t):
        self.show([FadeIn(arrow2([-5.8, 1.0, 0], [-4.2, 1.0, 0], ARR, sw=13, tip=.4)), FadeIn(arrow2([-3.6, 1.0, 0], [-2.5, 1.0, 0], WHITE)), FadeIn(self.block("?", (-1.3, 1.0), EST, 1.9, 1.5, 80)), FadeIn(arrow2([-.2, 1.0, 0], [.9, 1.0, 0], WHITE)), FadeIn(T("a twist", 2.6, 1.0, 54, IN_))], rt=.4)
        t.at("from a door", FadeIn(self.door((-1.2, -1.2), 25, .75)))

    def p_spring_2(self, t):
        g = self.door((-3.6, 1.0), 0)
        self.show([FadeIn(g)], rt=.4)
        t.at("There's a spring", FadeIn(T("spring", -2.8, 2.15, 44, ARR)))
        t.at("The further you open", self.go(g, lambda a: self.door((-3.6, 1.0), 70 * smooth(a))), rt=2.0)
        t.at("the harder the spring", FadeIn(T("more open,", 4.2, -.6, 46)), FadeIn(T("more pull", 4.2, -1.3, 46, ARR)))

    def p_spring_3(self, t):
        self.show([FadeIn(self.door((-3.6, 1.0), 70))], rt=.4)
        t.at("You open the door wide", FadeIn(T("only a spring", 4.0, -.6, 48, ARR)))
        t.at("What happens", FadeIn(T("?", 4.0, -1.8, 90, EST)))

    def p_spring_4(self, t):
        g = self.door((-3.6, 1.0), 70)
        self.show([FadeIn(g)], rt=.4)
        t.at("It slams", self.go(g, lambda a: self.door((-3.6, 1.0), 70 * np.cos(a * PI / 2))), rt=.5)
        t.at("arrives with full speed", FadeIn(T("slam!", 4.0, -.3, 66, RED)))
        t.at("there's oil in the box", g.animate.become(self.door((-3.6, 1.0), 70)), FadeIn(T("+ oil", 4.0, -1.4, 60, OIL)))
        t.at("comes in slowly", self.go(g, lambda a: self.door((-3.6, 1.0), 70 * (np.exp(-5 * a) * (1 + 5 * a) - np.exp(-5) * 6 * a))), rt=2.6)

    def p_spring_5(self, t):
        g = self.top((-3.2, -.3), 50, 1.7)
        self.show([FadeIn(g), FadeIn(self.star(.4, -.3))], rt=.4)
        t.at("no door frame", FadeIn(T("no door frame", 4.1, 1.7, 44)))
        t.at("no air", FadeIn(T("no air", 4.1, .9, 44)))
        t.at("swing through the target", self.go(g, lambda a: self.top((-3.2, -.3), 50 * np.cos(4 * PI * a), 1.7)), FadeIn(T("swings forever", 4.1, -1.5, 46, RED)), rt=4.0)

    def p_spring_6(self, t):
        q = self.law(.8, 124)
        self.show([FadeIn(q[:2])], rt=.4)
        t.at("minus k p", FadeIn(q[2:5]))
        t.at("minus k d", FadeIn(q[5:]))
        t.at("You know this pair", FadeIn(T("P", q[4].get_x() - .6, -.8, 70, ARR)), FadeIn(T("D", q[6].get_x() - .6, -.8, 70, OIL)))
        t.at("in three dimensions", FadeIn(T("now in three dimensions", 0, -2.1, 48)))

    def p_spring_7(self, t):
        q = self.law(1.5, 100)
        self.show([FadeIn(q)], rt=.4)
        t.at("The first part is the spring", FadeIn(self.card(["spring", "pulls against the arrow"], (-3.35, -1.0, 0), 5.6, 38, ARR)))
        t.at("The second part is the oil", FadeIn(self.card(["oil", "pushes against the rate"], (3.35, -1.0, 0), 5.6, 38, OIL)))

    def p_spring_8(self, t):
        self.show([FadeIn(self.law(1.4, 100))], rt=.4)
        a = VGroup(T("mass", -3.2, -.6, 56, GREY_A), T("inertia", 2.8, -.6, 56, GREY_A))
        t.at("Look for the mass", FadeIn(a[0]))
        t.at("moments of inertia", FadeIn(a[1]))
        t.at("They aren't there", *[FadeIn(Line(m.get_left() + .15 * LEFT, m.get_right() + .15 * RIGHT, color=RED, stroke_width=9)) for m in a])
        t.at("without knowing them", FadeIn(T("no need to know them", 0, -2.1, 48, GREEN)))

    def p_spring_9(self, t):
        self.show([], rt=.2)
        t.at("reads the attitude and the rate", FadeIn(self.block("attitude, rate", (-4.5, .6), WHITE, 3.6, 1.5, 42)))
        t.at("works out what a spring", FadeIn(arrow2([-2.6, .6, 0], [-1.8, .6, 0], WHITE)), FadeIn(self.block("spring + oil", (0, .6), EST, 3.4, 1.5, 42)), FadeIn(T("in software", 0, -.7, 44, EST)))
        t.at("orders that torque", FadeIn(arrow2([1.8, .6, 0], [2.6, .6, 0], WHITE)), FadeIn(self.block("wheels", (4.4, .6), GREEN, 3.4, 1.5, 46)))

    def p_spring_10(self, t):
        self.show([FadeIn(self.law(1.5, 110))], rt=.4)
        t.at("The spring pulls", FadeIn(T("spring: against the error arrow", 0, -.3, 50, ARR)))
        t.at("The damper pushes", FadeIn(T("damper: against the rate", 0, -1.6, 50, OIL)))

    # ============================================================ 3 - half
    def p_half_1(self, t):
        self.show([FadeIn(self.law(1.4, 100))], rt=.4)
        t.at("How strong is the spring", FadeIn(tex(r"k_p = \ ?", size=90, color=ARR).move_to([-3.0, -.5, 0])))
        t.at("how thick is the oil", FadeIn(tex(r"k_d = \ ?", size=90, color=OIL).move_to([3.0, -.5, 0])))
        t.at("let's look at small errors", FadeIn(T("first: small errors", 0, -2.0, 48, GREEN)))

    def p_half_2(self, t):
        self.show([FadeIn(tex(r"\lvert\delta\mathbf q_v\rvert = \sin\tfrac{\varphi}{2}", size=100, color=ARR).move_to([0, 1.4, 0]))], rt=.4)
        t.at("almost the angle itself", FadeIn(T("small: sine of x ≈ x", 0, .1, 46)))
        t.at("divided by two", FadeIn(tex(r"\lvert\delta\mathbf q_v\rvert \approx \tfrac{\varphi}{2}", size=120, color=EST).move_to([0, -1.5, 0])))

    def p_half_3(self, t):
        self.show([], rt=.2)
        t.at("zero point one seven five", FadeIn(tex(r"10^\circ = 0.175\ \text{rad}", size=100).move_to([0, 1.3, 0])))
        t.at("Half of it", FadeIn(tex(r"\tfrac12 \cdot 0.175 = 0.09", size=100, color=ARR).move_to([0, -.2, 0])))
        t.at("the length of our arrow", FadeIn(T("the length of the arrow", 0, -1.6, 48, GREEN)))
        assert f"{np.radians(10):.3f} {np.radians(5):.2f}" == "0.175 0.09"

    def msd(self, o=(-2.6, 0)):
        """A disc that turns, with a spring and a damper."""
        o = pic(o)
        s = np.linspace(0, 1, 9)
        z = [o + [-3.4 + 1.9 * u, .75 + (.22 if j % 2 else -.22) * (0 < j < 8), 0] for j, u in enumerate(s)]
        g = VGroup(Line(o + [-3.4, -1.5, 0], o + [-3.4, 1.5, 0], color=GREY_B, stroke_width=12), VMobject(color=ARR, stroke_width=8).set_points_as_corners(z),
                   VGroup(Line(o + [-3.4, -.75, 0], o + [-2.75, -.75, 0], color=OIL, stroke_width=8), Rectangle(width=.8, height=.55, color=OIL, stroke_width=7).move_to(o + [-2.35, -.75, 0]), Line(o + [-2.3, -.75, 0], o + [-1.5, -.75, 0], color=OIL, stroke_width=8)),
                   RoundedRectangle(width=2.0, height=2.6, corner_radius=.15, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to(o + [-.5, 0, 0]))
        g.audit_ok = True
        return g, o

    def p_half_4(self, t):
        g, o = self.msd((-1.6, .3))
        self.show([FadeIn(g[0])], rt=.4)
        t.at("something heavy that turns", FadeIn(g[3]), FadeIn(T("inertia", o[0] - .5, .3, 40)))
        t.at("there's a spring", FadeIn(g[1]), FadeIn(T("spring", o[0] - 2.5, 1.75, 40, ARR)))
        t.at("there's a damper", FadeIn(g[2]), FadeIn(T("damper", o[0] - 2.5, -1.2, 40, OIL)))
        t.at("second order system", FadeIn(T("second order", 3.6, .7, 54, GREEN)), FadeIn(T("as in lecture 1", 3.6, -.2, 42)))

    def p_half_5(self, t):
        x = np.linspace(0, 12, 300)
        g, P = self.graph((0, 12), (0, 1.1), (), xname="time", yname="error", o=(-6.0, -1.9), w=6.0, h=3.6)
        self.show([FadeIn(g), FadeIn(self.curve(P, x, 1 - second_order(.8, 1.0, x), STATE_, 9))], rt=.4)
        t.at("how fast it should be", FadeIn(T("how fast", 3.4, 1.4, 48, STATE_)))
        t.at("how well it should be damped", FadeIn(T("how well damped", 3.4, .5, 48, STATE_)))
        t.at("the two gains", FadeIn(arrow2([3.4, 0, 0], [3.4, -.8, 0], WHITE)), FadeIn(tex(r"k_p,\ k_d", size=84, color=GREEN).move_to([3.4, -1.4, 0])))
        t.at("here's a trap", FadeIn(T("careful!", 3.4, -2.5, 48, RED)))

    def p_half_6(self, t):
        g, o = self.msd((-1.6, .3))
        self.show([FadeIn(g), FadeIn(T("textbook spring:", 3.4, 1.4, 44, ARR)), FadeIn(T("pull = gain × angle", 3.4, .6, 42, ARR))], rt=.4)
        t.at("What have you forgotten", FadeIn(T("?", 3.4, -1.3, 120, EST)))

    def p_half_7(self, t):
        self.show([], rt=.2)
        t.at("The damper sees", FadeIn(self.bar(3.4, -2.0, 3.6, OIL, "damper sees", "the whole rate", 1.6, 42)))
        t.at("half of the angle", FadeIn(self.bar(-3.4, -2.0, 1.8, ARR, "spring sees", None, 1.6, 42)), FadeIn(T("half the angle", -.6, -1.1, 40)), FadeIn(DashedVMobject(Rectangle(width=1.6, height=3.6, color=GREY_B, stroke_width=4).move_to([-3.4, -.2, 0]), 30)))

    def p_half_8(self, t):
        self.show([], rt=.2)
        t.at("your derivation", FadeIn(self.card(["derivation D6", "one axis, small errors", "keep an eye on the half"], (0, .3, 0), 8.0, 54, EST)))

    def p_half_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("the arrow is half", tex(r"\delta\mathbf q_v \approx \tfrac12\,\text{angle}", size=96, color=ARR), ARR), ("the spring sees half", "spring: half the error", ARR), ("the damper sees the whole", "damper: the whole rate", OIL)], 0, 1.2, 1.4, 52)

    # ============================================================ 4 - energy
    def p_energy_1(self, t):
        self.show([FadeIn(self.top((-3.6, -.6), 0, 1.4)), FadeIn(self.star(-6.0, 1.0, 1.1)), FadeIn(Arc(1.9, 0, 150 * D, arc_center=[-3.6, -.6, 0], color=ARR, stroke_width=9)), FadeIn(T("150°", -2.4, 1.6, 56, ARR))], rt=.4)
        t.at("The sine is bent", FadeIn(T("the sine is bent", 3.2, 1.4, 46)))
        t.at("the three axes mix", FadeIn(T("the axes mix", 3.2, .4, 46)))
        t.at("no second order system", FadeIn(T("no second order help", 3.2, -.9, 46, RED)))

    def p_energy_2(self, t):
        self.show([FadeIn(self.top((-3.4, -.3), 70, 1.6)), FadeIn(self.star(0, -.3))], rt=.4)
        t.at("get stuck somewhere", FadeIn(T("stuck?", 4.0, 1.0, 58, RED)))
        t.at("swing around forever", FadeIn(T("forever?", 4.0, -.6, 58, RED)))

    def p_energy_3(self, t):
        b = self.ball(2.3)
        self.show([FadeIn(self.bowl()), FadeIn(b)], rt=.4)
        t.at("You let it go", self.go(b, lambda a: self.ball(self.rolling(a))), rt=7.0)
        t.at("It lies at the bottom", FadeIn(T("in the end:", 3.6, .6, 48)), FadeIn(T("at the bottom", 3.6, -.2, 48, GREEN)))

    def p_energy_4(self, t):
        self.show([FadeIn(self.bowl()), FadeIn(self.ball(-1.5))], rt=.4)
        t.at("energy from its height", FadeIn(T("height", 3.4, 1.6, 48, ARR)))
        t.at("from its speed", FadeIn(T("+ speed", 3.4, .7, 48, OIL)))
        t.at("Friction takes energy", FadeIn(T("friction takes", 3.4, -.7, 48, RED)))
        t.at("it can only go down", FadeIn(T("only down", 3.4, -1.7, 54, GREEN)))

    def p_energy_5(self, t):
        self.show([FadeIn(self.top((-4.4, -.2), 55, 1.5)), FadeIn(self.star(-1.5, -.2))], rt=.4)
        t.at("the energy in the spring", FadeIn(self.block("how far away", (3.0, 1.4), ARR, 5.0, 1.1, 42)))
        t.at("the energy of the rotation", FadeIn(self.block("how fast it turns", (3.0, -.3), OIL, 5.0, 1.1, 42)), FadeIn(T("+", 3.0, .55, 54)))
        t.at("only zero when", FadeIn(T("zero: at the target, at rest", 2.4, -1.8, 42, GREEN)))

    def p_energy_6(self, t):
        self.show([FadeIn(T("the sum", 0, 2.3, 44, GREY_A))], rt=.4)
        a, b = self.block("how far away", (-3.6, 1.0), ARR, 4.4, 1.3, 44), self.block("rotation", (3.4, 1.0), OIL, 4.0, 1.3, 44)
        t.at("The spring only moves", FadeIn(a), FadeIn(b), FadeIn(DoubleArrow([-1.3, 1.0, 0], [1.3, 1.0, 0], color=ARR, stroke_width=9, buff=0)), FadeIn(T("spring", 0, 1.6, 40, ARR)))
        t.at("always takes some away", FadeIn(arrow2([3.4, .2, 0], [3.4, -1.0, 0], RED, sw=11, tip=.36)), FadeIn(T("damper: out", 3.4, -1.5, 46, RED)))
        t.at("can never grow", FadeIn(T("the sum never grows", -2.8, -1.5, 48, GREEN)))

    def p_energy_7(self, t):
        g = self.top((-3.4, -.3), 70, 1.6)
        self.show([FadeIn(g), FadeIn(self.star(0, -.3))], rt=.4)
        t.at("stand still", FadeIn(T("at rest,", 4.0, 1.8, 46)), FadeIn(T("not at the target?", 4.0, 1.1, 44)))
        t.at("the spring pulls on it", FadeIn(T("the spring pulls", 4.0, -.2, 46, ARR)), FadeIn(CurvedArrow([-1.6, 1.6, 0], [-.7, .6, 0], angle=-.6, color=ARR, stroke_width=9)))
        t.at("It has to go on", self.go(g, lambda a: self.top((-3.4, -.3), 70 * (1 - smooth(a)), 1.6)), FadeIn(T("home", 4.0, -1.5, 54, GREEN)), rt=1.8)

    def p_energy_8(self, t):
        g, P = self.graph((0, 30), (0, 160), (50, 150), xname="time (s)", yname="error (degrees)", o=(-5.2, .1), w=6.8, h=1.9)
        g2, P2 = self.graph((0, 30), (0, 1.05), (), xname="time (s)", yname="energy", o=(-5.2, -2.45), w=6.8, h=1.6)
        m = slice(0, 3001, 25)
        self.show([FadeIn(g[:-2]), FadeIn(g[-1]), FadeIn(g2)], rt=.4)
        t.at("The error goes down", Create(self.curve(P, BIGT["t"][m], BIGT["a"][m], ARR, 9), rate_func=linear), rt=2.0)
        t.at("after twenty seconds", FadeIn(Line(P(20, 0), P(20, 55), color=GREEN, stroke_width=6)), FadeIn(T("20 s: 1°", 4.4, .6, 48, GREEN)))
        t.at("the energy below", Create(self.curve(P2, BIGT["t"][m], EN[m], EST, 9), rate_func=linear), rt=1.6)
        t.at("one single step up", FadeIn(T("never up", 4.4, -2.0, 48, EST)))

    def p_energy_9(self, t):
        g, P = self.graph((0, 300), (0, 170), (50, 100, 150), xname="time (s)", yname="error (degrees)", o=(-5.2, -2.2), w=6.8, h=4.0)
        self.show([FadeIn(g)], rt=.4)
        m = slice(0, 30001, 200)
        t.at("much bigger spacecraft", FadeIn(self.top((4.6, 1.0), 30, 1.15)))
        t.at("one hundred and sixty two", FadeIn(Dot(P(0, 162), radius=.13, color=ARR)), FadeIn(T("162°", 0, 0, 44, ARR).move_to(P(42, 162))))
        t.at("brings it home", Create(self.curve(P, BOOK["t"][m], BOOK["a"][m], ARR, 9), rate_func=linear), rt=2.2)
        t.at("about three minutes", FadeIn(Line(P(188, 0), P(188, 60), color=GREEN, stroke_width=6)), FadeIn(T("3 min: below 1°", 4.6, -1.3, 38, GREEN)))

    def p_energy_10(self, t):
        b = self.ball(-1.9, (-3.2, -1.7))
        self.show([FadeIn(self.bowl((-3.2, -1.7))), FadeIn(b)], rt=.4)
        t.at("Lyapunov", FadeIn(T("Lyapunov", 3.4, 1.7, 60, EST)))
        t.at("Don't try to follow", FadeIn(T("not the path", 3.4, .5, 46, GREY_A)))
        t.at("Find an energy", FadeIn(T("an energy that", 3.4, -.6, 46)), FadeIn(T("only goes down", 3.4, -1.3, 46, GREEN)), self.go(b, lambda a: self.ball(-self.rolling(a * .8 + .054, 12) if a < 1 else 0, (-3.2, -1.7))), rt=3.5)

    def p_energy_11(self, t):
        self.show([FadeIn(T("you don't need the path", 0, 2.2, 44, GREY_A))], rt=.4)
        self.rows(t, [("The damper always takes", "the damper takes energy away", OIL), ("the spring never lets", "the spring: no rest in the wrong place", ARR), ("So it arrives", "so it arrives", GREEN)], 0, .9, 1.4, 50)

    # ============================================================ 5 - swing
    def p_swing_1(self, t):
        o = (-2.0, -.3)
        g = self.top(o, 10, 1.6)
        self.show([FadeIn(g), FadeIn(self.star(2.2, -.3))], rt=.4)
        t.at("only ten degrees away", FadeIn(T("10°", 1.2, .8, 56, ARR)))
        t.at("all the way around", self.go(g, lambda a: self.top(o, 10 + 350 * smooth(a), 1.6)), rt=1.8)
        t.at("three hundred and fifty", FadeIn(T("350° !", 4.6, 1.6, 62, RED)))

    def p_swing_2(self, t):
        self.show([], rt=.2)
        t.at("called unwinding", FadeIn(T("unwinding", 0, 1.5, 84, RED)))
        t.at("the rule in front of you", FadeIn(self.law(-.6, 100)))

    def p_swing_3(self, t):
        g = self.swing(0)
        self.show([FadeIn(g)], rt=.4)
        t.at("you turn the child around", self.go(g, lambda a: self.swing(350 * smooth(a))), rt=3.2)
        t.at("The ropes are twisted", FadeIn(T("ropes: 350°", 3.4, 1.0, 50, RED)))
        t.at("Only ten degrees", FadeIn(T("missing: 10°", 3.4, -.3, 50, GREEN)))

    def p_swing_4(self, t):
        self.show([FadeIn(self.swing(350))], rt=.4)
        t.at("turn the last ten degrees", FadeIn(T("10° on?", 3.4, 1.0, 58, GREEN)), FadeIn(T("or 350° back?", 3.4, -.3, 58, RED)))

    def p_swing_5(self, t):
        g = self.swing(350)
        self.show([FadeIn(g)], rt=.4)
        t.at("It turns all the way back", self.go(g, lambda a: self.swing(350 * (1 - smooth(a)))), rt=3.4)
        t.at("So they unwind", FadeIn(T("they unwind", 3.4, .4, 58, RED)))

    def p_swing_6(self, t):
        o, R, c = self.two((1.4, -.3), 1.9, left=WHITE, right=WHITE)
        g, p = self.top((-4.4, -.3), 0, 1.4), self.point(o, R, 0)
        self.show([FadeIn(g), FadeIn(c), FadeIn(p)], rt=.4)
        t.at("q and minus q", FadeIn(T("q and −q:", 5.1, 2.1, 36)), FadeIn(T("same attitude", 5.1, 1.55, 34)))
        t.at("After one full turn", self.go(g, lambda a: self.top((-4.4, -.3), 360 * smooth(a), 1.4)), self.go(p, lambda a: self.point(o, R, 180 * smooth(a))), rt=3.0)
        t.at("has changed its sign", FadeIn(T("other sign", -.0, -2.75, 42, EST)))

    def p_swing_7(self, t):
        o, R, c = self.two((-3.0, -.2), 2.0)
        self.show([FadeIn(c[0])], rt=.4)
        t.at("On the right", FadeIn(c[1]), FadeIn(c[3]))
        t.at("On the left", FadeIn(c[2]), FadeIn(c[4]))
        t.at("pulls towards the right", FadeIn(T("+1: stable", 4.0, 1.2, 50, GREEN)))
        t.at("like a pencil on its tip", FadeIn(T("−1: pencil on its tip", 4.0, -.2, 40, RED)))
        q = Dot(o + R * LEFT, radius=.15, color=WHITE)
        t.at("the satellite leaves", self.go(q, lambda a: Dot(flat(o, R, PI - PI * smooth(a)), radius=.15, color=WHITE)), rt=2.4)

    def way(self, t, th, cue, val, color, word):
        o, R, c = self.two((1.6, -.3), 1.9)
        g, p = self.top((-4.3, -.3), 300, 1.4), self.point(o, R, 150)
        self.show([FadeIn(g), FadeIn(c), FadeIn(p), FadeIn(self.star(-4.3 + 2.0, -.3, .8))], rt=.4)
        n = lambda a: th[min(len(th) - 1, int(a * (len(th) - 1) * .8))]  # noqa: E731
        t.at("three hundred degrees", FadeIn(T("start: 300°", -4.3, 2.0, 46)))
        t.at(cue, self.go(g, lambda a: self.top((-4.3, -.3), n(a), 1.4)), self.go(p, lambda a: self.point(o, R, n(a) / 2)), rt=2.4)
        return T(val, 5.1, 2.1, 42, color), T(word, 5.1, -2.5, 42, color)

    def p_swing_8(self, t):
        a, b = self.way(t, LONG, "the rule takes us back", "300° back", RED, "long way")
        t.at("all of the three hundred", FadeIn(a), FadeIn(b))

    def p_swing_9(self, t):
        self.show([], rt=.2)
        t.at("The satellite arrives", FadeIn(self.card(["the proof says:", "it arrives"], (-3.3, .3, 0), 5.4, 50, GREEN)))
        t.at("It never promised", FadeIn(self.card(["it doesn't say:", "the short way"], (3.3, .3, 0), 5.4, 50, RED)))

    def p_swing_10(self, t):
        self.show([FadeIn(self.swing(350, (-4.4, -.1), .9))], rt=.4)
        t.at("q four is negative", FadeIn(tex(r"\delta q_4 < 0", size=100, color=Q4).move_to([2.2, 1.3, 0])))
        t.at("the long way round", FadeIn(T("the long way round", 2.2, -.1, 54, RED)))
        t.at("twisted ropes", FadeIn(T("like twisted ropes", 2.2, -1.4, 48)))

    # ============================================================ 6 - short
    def p_short_1(self, t):
        o, R, c = self.two((-3.0, -.2), 2.0, left=GREEN)
        self.show([FadeIn(c), FadeIn(self.point(o, R, 150))], rt=.4)
        t.at("Look at q four", FadeIn(tex(r"\delta q_4 < 0\ ?", size=96, color=Q4).move_to([3.8, 1.2, 0])))
        t.at("closer to the other point", FadeIn(Dot(o + R * LEFT, radius=.3, color=GREEN)))
        t.at("pull in the other direction", FadeIn(T("pull the", 3.8, -.4, 48, GREEN)), FadeIn(T("other way", 3.8, -1.1, 48, GREEN)))

    def p_short_2(self, t):
        q = self.law(.8, 90, "sign")
        self.show([FadeIn(q[:3])], rt=.4)
        t.at("times the sign of q four", FadeIn(q[3]))
        t.at("times the error arrow", FadeIn(q[4]))
        t.at("the damper as before", FadeIn(q[5:]))
        t.at("doesn't need a sign", FadeIn(T("no sign here", 4.4, -.7, 42, OIL)))

    def p_short_3(self, t):
        a, b = self.way(t, SHORT_, "Now the satellite goes on", "60° on", GREEN, "short way")
        t.at("it's done", FadeIn(a), FadeIn(b))
        t.go("minus q instead of q")
        self.show([FadeIn(tex(r"\operatorname{sign}(-\delta q_4)\,(-\delta\mathbf q_v) = \operatorname{sign}(\delta q_4)\,\delta\mathbf q_v", size=76).move_to([0, .8, 0]))], rt=.5)
        t.at("the two cancel", FadeIn(T("the same torque", 0, -.9, 54, GREEN)))

    def p_short_4(self, t):
        self.show([FadeIn(self.law(1.2, 90, "sign"))], rt=.4)
        t.at("has a problem", FadeIn(T("one place where it fails?", 0, -.8, 58, EST)))

    def p_short_5(self, t):
        g = self.pond(0, (-2.6, -.3), 1.1)
        self.show([FadeIn(g)], rt=.4)
        t.at("both ways are the same", FadeIn(T("left = right", 3.8, 1.6, 50)))
        t.at("So you go left", self.go(g, lambda a: self.pond(.1 * smooth(a), (-2.6, -.3), 1.1)), rt=1.2)
        t.at("you turn around", self.go(g, lambda a: self.pond(.1 - .2 * smooth(a), (-2.6, -.3), 1.1)), rt=1.6)
        t.at("you turn around", self.go(g, lambda a: self.pond(-.1 + .18 * smooth(a), (-2.6, -.3), 1.1)), FadeIn(T("and again", 3.8, .2, 50, RED)), rt=1.4, nth=2)

    def p_short_6(self, t):
        o, R, c = self.two((-3.2, -.2), 2.0, left=GREEN)
        self.show([FadeIn(c), FadeIn(self.point(o, R, 90))], rt=.4)
        t.at("There, q four is zero", FadeIn(tex(r"\delta q_4 = 0", size=90, color=Q4).move_to([3.6, 1.6, 0])))
        t.at("a bit positive", FadeIn(arrow2(o + [.3, R + .3, 0], o + [1.6, R + .3, 0], IN_, sw=11, tip=.34)))
        t.at("then a bit negative", FadeIn(arrow2(o + [-.3, R + .3, 0], o + [-1.6, R + .3, 0], IN_, sw=11, tip=.34)))
        t.at("called chattering", FadeIn(T("chattering", 3.6, -.3, 64, RED)))

    def noise(self, band=False):
        g, P = self.graph((0, 20), (-.06, .06), (), xname="time (s)", yname=None, o=(-5.4, .2), w=7.0, h=2.1)
        c = VGroup(self.curve(P, TD_, NOISY, Q4, 4))
        g.add(tex(r"\delta q_4", size=56, color=Q4).move_to([-6.1, 1.3, 0]))
        if band:
            for v in (.05, -.05):
                c.add(DashedLine(P(0, v), P(20, v), color=H_, stroke_width=6))
        return g, P, c

    def steps(self, s, y, color, h=.55):
        X = lambda x: -5.4 + 7.0 * x / 20  # noqa: E731
        p = []
        for x, v in zip(TD_, s):
            p += [[X(x), y + h * v, 0], [X(x + .1), y + h * v, 0]]
        return VMobject(color=color, stroke_width=5).set_points_as_corners([np.array(q, float) for q in p])

    def p_short_7(self, t):
        g, P, c = self.noise()
        self.show([FadeIn(g)], rt=.4)
        t.at("we measure q four", Create(c, rate_func=linear), rt=2.0)
        t.at("the sign flips", FadeIn(self.steps(np.sign(NOISY), -1.5, RED)), FadeIn(T("sign", -6.1, -1.5, 40, RED)))
        t.at("more than ninety times", FadeIn(T("20 s:", 4.4, .9, 52)), FadeIn(T(f"{FLIPS} flips", 4.4, 0, 62, RED)))

    def p_short_8(self, t):
        self.show([FadeIn(self.pond(0, (-2.6, -.3), 1.1))], rt=.4)
        t.at("very small noise", FadeIn(T("tiny noise,", 3.9, 1.4, 46)))
        t.at("at just the wrong moments", FadeIn(T("the worst moments", 3.9, .6, 42)))
        t.at("never walks", FadeIn(T("stuck", 3.9, -.9, 64, RED)))

    def p_short_9(self, t):
        g, P = self.chart((-5.6, -1.6), 5.0, 3.2, (-1, 1), (-1, 1))
        self.show([FadeIn(g), FadeIn(self.curve(P, [-1, 0], [-.8, -.8], RED, 9)), FadeIn(self.curve(P, [0, 1], [.8, .8], RED, 9)), FadeIn(DashedLine(P(0, -.8), P(0, .8), color=RED, stroke_width=6))], rt=.4)
        x = np.linspace(-1, 1, 80)
        t.at("a smoother rule", FadeIn(self.curve(P, x, .8 * np.tanh(3 * x), GREEN, 9)), FadeIn(T("smooth?", 3.4, .3, 64, GREEN)))

    def ring(self, f=None, color=IN_, k=.0):
        o = (-2.8, -.35)
        g = VGroup(Circle(1.75, color=GREY_B, stroke_width=6).move_to(pic(o)), Dot(pic(o) + 1.75 * UP, radius=.2, color=GREEN))
        return o, g

    def p_short_10(self, t):
        o, g = self.ring()
        self.show([FadeIn(g[0])], rt=.4)
        t.at("all the angles as a circle", FadeIn(g[1]), FadeIn(T("target", o[0], .85, 40, GREEN)))
        a = self.push_ring(o, 2.3, lambda q: -np.sign(q), IN_)
        t.at("Right of the target", *[FadeIn(a[j]) for j in (6, 7, 8)], FadeIn(T("right: push left", 3.9, 1.0, 46, IN_)))
        t.at("Left of the target", *[FadeIn(a[j]) for j in (3, 4, 5)], FadeIn(T("left: push right", 3.9, .1, 46, IN_)))

    def p_short_11(self, t):
        o, g = self.ring()
        a = self.push_ring(o, 2.3, lambda q: -np.sign(q), IN_)
        self.show([FadeIn(g), *[FadeIn(a[j]) for j in range(3, 9)]], rt=.4)
        t.at("around the back", *[FadeIn(a[j]) for j in (0, 1, 2, 9, 10, 11)], FadeIn(T("?", o[0], -1.4, 70, EST)))
        t.at("it jumps", FadeIn(T("a jump:", 3.9, 1.7, 48, RED)), FadeIn(T("chattering", 3.9, 1.0, 48, RED)))
        b = self.push_ring(o, 2.3, lambda q: -np.sin(np.radians(q)), IN_, lo=.05)
        t.at("it changes smoothly", *[Transform(a[j], b[j]) for j in range(12)], FadeIn(T("smooth:", 3.9, -.5, 48, EST)))
        t.at("no push at all", FadeIn(T("a dead place", 3.9, -1.2, 48, EST)), FadeIn(Dot(pic(o) + 1.75 * DOWN, radius=.24, color=RED)))

    def p_short_12(self, t):
        o, g = self.ring()
        b = self.push_ring(o, 2.3, lambda q: -np.sin(np.radians(q)), IN_)
        self.show([FadeIn(g), FadeIn(b), FadeIn(Dot(pic(o) + 1.75 * DOWN, radius=.24, color=RED))], rt=.4)
        t.at("the shape of the circle", FadeIn(T("not the formula:", 3.8, 1.6, 44)), FadeIn(T("the circle itself", 3.8, .9, 48, EST)))
        t.at("No smooth rule", FadeIn(T("no smooth rule", 3.8, -.5, 48, RED)), FadeIn(T("works everywhere", 3.8, -1.2, 44, RED)))

    def p_short_13(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The sign of q four", tex(r"\operatorname{sign}(\delta q_4)", size=96, color=Q4), Q4), ("gives you the short way", "the short way", GREEN), ("it has to jump", "at half a turn: it jumps, noise makes it flip", RED)], 0, 1.3, 1.5, 42)

    # ============================================================ 7 - memory
    def p_memory_1(self, t):
        g = self.pond(0, (-2.6, -.3), 1.1)
        self.show([FadeIn(g)], rt=.4)
        t.at("But take one", self.go(g, lambda a: self.pond(.86 * smooth(a), (-2.6, -.3), 1.1)), FadeIn(T("take one,", 3.8, .8, 54, GREEN)), rt=1.2)
        t.at("stay with it", FadeIn(T("stay with it", 3.8, -.1, 54, GREEN)))

    def p_memory_2(self, t):
        self.show([FadeIn(self.block("only now", (-3.4, .5), Q4, 4.4, 1.7, 56))], rt=.4)
        t.at("needs a memory", FadeIn(self.block("now + memory", (3.2, .5), H_, 5.4, 1.7, 52)))

    def p_memory_3(self, t):
        g, P = self.graph((0, 6), (18, 22), (19, 20, 21), xname="time", yname="room (°C)", o=(-5.4, -2.1), w=6.8, h=3.9)
        self.show([FadeIn(g)], rt=.4)
        t.at("exactly at twenty", FadeIn(DashedLine(P(0, 20), P(6, 20), color=GREY_B, stroke_width=5)))
        t.at("On at nineteen", FadeIn(DashedLine(P(0, 19), P(6, 19), color=RED, stroke_width=6)), FadeIn(T("19: on", 4.0, -.9, 48, RED)))
        t.at("off at twenty one", FadeIn(DashedLine(P(0, 21), P(6, 21), color=OIL, stroke_width=6)), FadeIn(T("21: off", 4.0, 1.0, 48, OIL)))
        x = np.arange(7)
        t.at("it simply keeps doing", Create(self.curve(P, x, [20, 21, 19, 21, 19, 21, 19], H_, 9), rate_func=linear), rt=2.4)

    def p_memory_4(self, t):
        self.show([FadeIn(self.law(-1.2, 90, "sign"))], rt=.4)
        t.at("We take one number, h", FadeIn(tex(r"h = +1 \quad\text{or}\quad h = -1", size=100, color=H_).move_to([0, 1.5, 0])))
        t.at("It's our decision", FadeIn(T("the decision", 0, .4, 46, GREY_A)))
        t.go("we use h instead")
        self.show([FadeIn(tex(r"h = +1 \quad\text{or}\quad h = -1", size=100, color=H_).move_to([0, 1.5, 0])), FadeIn(T("the decision", 0, .4, 46, GREY_A)), FadeIn(self.law(-1.2, 112, "h"))], rt=.6)

    def bandpic(self):
        """The line of q four from minus one to one, with the band."""
        X = lambda v: np.array([5.4 * v, -.2, 0])  # noqa: E731
        g = VGroup(Line(X(-1), X(1), color=GREY_B, stroke_width=8), Rectangle(width=5.4 * .5, height=1.0, stroke_width=0, fill_color=H_, fill_opacity=.35).move_to(X(0)), Line(X(0) + .3 * UP, X(0) + .3 * DOWN, color=WHITE, stroke_width=6),
                   tex("-1", size=54).move_to(X(-1) + .75 * DOWN), tex("0", size=54).move_to(X(0) + .95 * DOWN), tex("+1", size=54).move_to(X(1) + .75 * DOWN))
        g.audit_ok = True
        return X, g

    def p_memory_5(self, t):
        X, g = self.bandpic()
        self.show([FadeIn(g[0]), FadeIn(g[2:]), FadeIn(tex(r"\delta q_4", size=70, color=Q4).move_to([5.6, .8, 0]))], rt=.4)
        d = Dot(X(.6), radius=.22, color=WHITE)
        t.at("Not at zero", FadeIn(d), FadeIn(tex("h = +1", size=76, color=H_).move_to([2.6, 1.8, 0])))
        t.at("a small band", FadeIn(g[1]), FadeIn(T("band", 0, .65, 40, H_)))
        t.at("As long as we're inside", d.animate.move_to(X(-.18)), rt=1.4)
        t.at("the decision that we've made", FadeIn(T("inside: h stays", 0, -2.1, 48, H_)))
        t.at("called hysteresis", FadeIn(T("hysteresis", -3.4, 1.8, 56, EST)))

    def p_memory_6(self, t):
        g, P, c = self.noise(True)
        self.show([FadeIn(g), FadeIn(c[0])], rt=.4)
        t.at("The sign alone flipped", FadeIn(self.steps(np.sign(NOISY), -1.05, RED, .42)), FadeIn(T("sign", -6.1, -1.05, 40, RED)), FadeIn(T(f"{FLIPS} flips", 4.4, -1.05, 50, RED)))
        t.at("With a band", FadeIn(c[1:]), FadeIn(T("band 0.05", 4.4, 1.3, 46, H_)))
        t.at("h doesn't flip once", FadeIn(self.steps(np.ones(200), -2.6, GREEN, .3)), FadeIn(tex("h", size=60, color=GREEN).move_to([-6.1, -2.3, 0])), FadeIn(T("0 flips", 4.4, -2.3, 50, GREEN)))

    def p_memory_7(self, t):
        g, P = self.graph((0, 30), (0, 185), (90, 180), xname="time (s)", yname="error (degrees)", o=(-5.3, -2.2), w=7.0, h=4.1)
        self.show([FadeIn(g)], rt=.4)
        t.at("exactly at half a turn", FadeIn(Dot(P(0, 180), radius=.14, color=WHITE)))
        t.at("With the sign", Create(self.curve(P, T77[:301], A0[:301], RED, 8), rate_func=linear), FadeIn(T("sign", 4.4, 1.0, 50, RED)), rt=1.8)
        t.at("With the memory", Create(self.curve(P, T77[:301], A4[:301], GREEN, 8), rate_func=linear), FadeIn(T("memory", 4.4, .1, 50, GREEN)), rt=1.6)

    def p_memory_8(self, t):
        X, g = self.bandpic()
        self.show([FadeIn(g)], rt=.4)
        t.at("very wide", g[1].animate.stretch_to_fit_width(8.6), rt=1.4)
        t.at("What would we lose", FadeIn(T("wider = better?", 0, 1.6, 58, EST)))

    def p_memory_9(self, t):
        X, g = self.bandpic()
        g[1].stretch_to_fit_width(7.6)
        self.show([FadeIn(g)], rt=.4)
        t.at("a bit too long", FadeIn(T("wide: a longer way", 0, 1.8, 50, EST)))
        t.at("the band covers everything", g[1].animate.stretch_to_fit_width(10.8), rt=1.0)
        t.at("the twisted ropes", FadeIn(T("too wide: twisted ropes again", 0, -2.2, 48, RED)))

    def p_memory_10(self, t):
        self.show([FadeIn(T("band 0.05", 5.0, 1.6, 44, H_)), FadeIn(T("worst case", 5.0, .9, 44, H_))], rt=.4)
        k = 3.3 / 186
        t.at("one hundred and eighty six", FadeIn(self.bar(-2.2, -2.0, 186 * k, EST, "you turn", "186°", 1.7, 46)))
        t.at("one hundred and seventy four", FadeIn(self.bar(2.2, -2.0, 174 * k, GREEN, "best way", "174°", 1.7, 46)))

    def p_memory_11(self, t):
        self.show([FadeIn(self.law(1.7, 90, "h"))], rt=.4)
        self.rows(t, [("Make a decision", "decide, and remember it", H_), ("change it only when", "change it only if it's clearly shorter", WHITE), ("wider than the noise", "band wider than the noise", GREEN)], 0, .3, 1.2, 46)

    # ============================================================ 8 - gyro
    def slab(self, a, o=(-3.4, -.3), s=1.9):
        """The book from Module 2 in a free spin."""
        v = View(-50, 25).at((o[0], o[1], 0), s)
        g = VGroup(book(v, lambda: a, .85, live=False))
        g.audit_ok = True
        return g

    def p_gyro_1(self, t):
        T_, W, A_ = SPIN
        f = lambda a: self.slab(A_[int(a * (len(A_) - 1))].T)  # noqa: E731
        g = f(0)
        self.show([FadeIn(g)], rt=.4)
        t.at("When a body turns", self.go(g, f), FadeIn(T("Module 2", 3.6, 1.2, 50, GREY_A)), rt=5.0)
        t.at("push itself around", FadeIn(T("it pushes itself", 3.6, -.2, 50, RED)))

    def p_gyro_2(self, t):
        q = MathTex(r"J\,\dot{\boldsymbol\omega}", "=", r"\boldsymbol\tau", r"\;-\;", r"\boldsymbol\omega\times(J\boldsymbol\omega)", font_size=124).move_to([0, .8, 0])
        q[2].set_color(IN_), q[4].set_color(RED)
        self.show([FadeIn(q[:2])], rt=.4)
        t.at("the torque that we give", FadeIn(q[2]), FadeIn(T("our torque", q[2].get_x() - .3, -.6, 42, IN_)))
        t.at("omega cross J omega", FadeIn(q[3:]))
        t.at("the gyroscopic term", FadeIn(T("the gyroscopic term", q[4].get_x() + .2, -.6, 42, RED)))
        t.at("Nobody ordered it", FadeIn(T("nobody ordered it", 0, -2.0, 50, GREY_A)))

    def p_gyro_3(self, t):
        self.show([FadeIn(self.bowl()), FadeIn(self.ball(-1.5)), FadeIn(T("our proof", -2.9, -2.3, 42, GREEN))], rt=.4)
        t.at("is the proof wrong", FadeIn(tex(r"\boldsymbol\omega\times(J\boldsymbol\omega)", size=90, color=RED).move_to([3.6, 1.0, 0])), FadeIn(T("wrong?", 3.6, -.5, 64, EST)))

    def p_gyro_4(self, t):
        o = np.array([-4.4, -1.6, 0])
        self.show([FadeIn(arrow2(o, o + [0, 3.4, 0], OIL, sw=13, tip=.4)), FadeIn(tex(r"\boldsymbol\omega", size=84, color=OIL).move_to(o + [-.6, 3.0, 0]))], rt=.4)
        t.at("at a right angle", FadeIn(arrow2(o, o + [2.9, 0, 0], RED, sw=13, tip=.4)), FadeIn(VMobject(color=WHITE, stroke_width=6).set_points_as_corners([o + [0, .5, 0], o + [.5, .5, 0], o + [.5, 0, 0]])), FadeIn(T("the term", -2.8, -2.3, 42, RED)))
        t.at("it can bend the motion", FadeIn(T("bends the motion", 3.2, 1.4, 48)))
        t.at("It does no work", FadeIn(T("does no work", 3.2, .3, 54, GREEN)))
        t.at("Our sum doesn't notice", FadeIn(T("same energy", 3.2, -.8, 48, GREEN)))

    def p_gyro_5(self, t):
        o = pic((-2.8, -.2))
        f = lambda a: VGroup(Line(o, flat(o, 1.9, TAU * 3 * a), color=GREY_A, stroke_width=6), Dot(o, radius=.1), Dot(flat(o, 1.9, TAU * 3 * a), radius=.26, color=EST))  # noqa: E731
        g = f(0)
        self.show([FadeIn(Circle(1.9, color=GREY_D, stroke_width=4).move_to(o)), FadeIn(g)], rt=.3)
        t.at("the string that holds", self.go(g, f), rt=6.0)
        t.at("doesn't get faster", FadeIn(T("pulls, but never", 3.6, .5, 46)), FadeIn(T("speeds it up", 3.6, -.2, 46, GREEN)))

    def p_gyro_6(self, t):
        g, P = self.chart((-5.6, -1.9), 6.0, 3.7, (0, 2.1), (0, 4.4), "rate", "gyroscopic term", 34)
        x = np.linspace(0, 2.1, 60)
        self.show([FadeIn(g)], rt=.4)
        t.at("the square of the rate", FadeIn(self.curve(P, x, x * x, RED, 9)))
        t.at("Turn twice as fast", FadeIn(Dot(P(1, 1), radius=.14)), FadeIn(Dot(P(2, 4), radius=.14)), FadeIn(T("2 × rate", 3.8, .7, 50)))
        t.at("four times as big", FadeIn(T("4 × term", 3.8, -.2, 54, RED)))

    def p_gyro_7(self, t):
        self.show([], rt=.2)
        h = 3.4
        t.at("one degree per second", FadeIn(self.bar(-4.2, -2.0, h / 100, RED, "1°/s", "forget it", 1.5, 42)))
        t.at("ten degrees per second", FadeIn(self.bar(-1.2, -2.0, h, RED, "10°/s", None, 1.5, 42)), FadeIn(T("100 ×", 1.0, .9, 52, RED)))
        t.at("a small wheel", FadeIn(DashedLine([-5.4, -2.0 + h, 0], [5.6, -2.0 + h, 0], color=GREEN, stroke_width=6)), FadeIn(T("a small wheel: 0.05 N m", 3.6, 1.85, 38, GREEN)))

    def p_gyro_8(self, t):
        q = MathTex(r"\boldsymbol\tau", "=", r"\boldsymbol\omega\times(J\boldsymbol\omega)", r"\;-\;", r"\text{spring}", r"\;-\;", r"\text{damper}", font_size=80).move_to([0, .9, 0])
        q[2].set_color(RED), q[4].set_color(ARR), q[6].set_color(OIL)
        self.show([FadeIn(q[:2]), FadeIn(q[3:])], rt=.4)
        t.at("order the opposite", FadeIn(q[2]))
        t.at("the two cancel", FadeIn(T("cancels the term", q[2].get_x(), -.4, 44, GREEN)))
        t.at("In the exercises", FadeIn(T("exercises: M&C Problems 7.1 and 7.2", 0, -2.0, 42, GREY_A)))

    def p_gyro_9(self, t):
        g, P = self.graph((0, 30), (0, 8), (2, 4, 6), xname="time (s)", yname="off the straight turn (degrees)", o=(-5.6, -2.1), w=6.8, h=3.8)
        self.show([FadeIn(g)], rt=.4)
        m = slice(0, 3001, 25)
        t.at("Without this extra term", Create(self.curve(P, TL[m], LE0[m], RED, 9), rate_func=linear), FadeIn(T("without: 7°", 4.2, .9, 48, RED)), rt=1.6)
        t.at("you can't see anything", FadeIn(self.curve(P, TL[m], LE1[m] + .06, GREEN, 9)), FadeIn(T("with: none", 4.2, -.2, 48, GREEN)))

    def p_gyro_10(self, t):
        q = MathTex(r"\boldsymbol\omega\times(", "J", r"\boldsymbol\omega)", font_size=150, color=RED).move_to([0, 1.0, 0])
        self.show([FadeIn(q)], rt=.4)
        t.at("the moments of inertia", q[1].animate.set_color(EST), FadeIn(T("now you need J", 0, -.6, 54, EST)))
        t.at("a bit wrong", FadeIn(T("wrong J: a bit of the term stays", 0, -1.9, 48)))

    def p_gyro_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("does no work", "no work: it arrives anyway", GREEN), ("it bends the path", "fast turns: it bends the path", RED), ("You can cancel it", "cancel it, if you know the inertia", EST)], 0, 1.2, 1.4, 52)

    # ============================================================ 9 - limits
    def p_limits_1(self, t):
        self.show([FadeIn(self.top((-4.9, -.2), 0, 1.2)), FadeIn(T("150°", -4.9, 1.8, 50, ARR))], rt=.4)
        t.at("almost two newton metres", FadeIn(self.bar(-.6, -2.0, 3.7, ARR, "order", "1.9 N m", 1.6, 44)))
        t.at("zero point zero five", FadeIn(self.bar(3.4, -2.0, 3.7 * .05 / 1.93, GREEN, "wheel", "0.05 N m", 1.6, 44)))

    def p_limits_2(self, t):
        self.show([FadeIn(self.bar(-3.6, -2.0, 3.7, ARR, "order", None, 1.6, 44)), FadeIn(self.bar(-1.0, -2.0, 3.7 * .05 / 1.93, GREEN, "wheel", None, 1.6, 44))], rt=.4)
        t.at("forty times too much", FadeIn(T("40 ×", 3.2, 1.5, 76, RED)))
        t.at("the wheels say no", FadeIn(T("“no.”", 3.2, .1, 66, GREEN)))
        t.at("large turns are difficult", FadeIn(T("large turns are hard", 3.2, -1.4, 46)))

    CUT = np.array([3.0, 1.0])

    def plane(self):
        k, o = 1.55, np.array([-5.6, -1.7, 0])
        P = lambda v: o + k * np.array([v[0], v[1], 0])  # noqa: E731
        g = VGroup(Line(P((0, 0)), P((3.4, 0)), color=GREY_B, stroke_width=5), Line(P((0, 0)), P((0, 2.3)), color=GREY_B, stroke_width=5), arrow2(P((0, 0)), P(self.CUT), ARR, sw=12, tip=.38), T("order", 0, 0, 40, ARR).move_to(P((2.7, 1.3))))
        g.audit_ok = True
        return P, g

    def p_limits_3(self, t):
        P, g = self.plane()
        c = np.clip(self.CUT, -1.25, 1.25)
        a, b = [np.degrees(np.arctan2(v[1], v[0])) for v in (self.CUT, c)]
        assert (round(a), round(b)) == (18, 39)
        self.show([FadeIn(g[:2])], rt=.4)
        t.at("Say one axis asks for three", FadeIn(g[2:]), FadeIn(T("3 and 1", 3.6, 1.8, 48, ARR)))
        t.at("one and a quarter", FadeIn(Polygon(P((0, 0)), P((1.25, 0)), P((1.25, 1.25)), P((0, 1.25)), color=GREEN, stroke_width=6)), FadeIn(T("limit 1¼", 3.6, .9, 48, GREEN)))
        t.at("you only cut the first one", FadeIn(arrow2(P((0, 0)), P(c), RED, sw=12, tip=.38)))
        t.at("a different direction", FadeIn(T("18° becomes 39°", 3.6, -.6, 48, RED)))

    def p_limits_4(self, t):
        P, g = self.plane()
        s = self.CUT * 1.25 / np.linalg.norm(self.CUT)
        self.show([FadeIn(g), FadeIn(Arc(1.25 * 1.55, 0, PI / 2, arc_center=P((0, 0)), color=GREEN, stroke_width=6))], rt=.4)
        t.at("shrink the whole arrow", FadeIn(arrow2(P((0, 0)), P(s), GREEN, sw=13, tip=.38)), FadeIn(T("shrink it", 3.8, 1.2, 54, GREEN)))
        t.at("where you wanted", FadeIn(T("same direction", 3.8, .2, 50, GREEN)))
        t.at("In the notebook", FadeIn(T("your notebook", 3.8, -1.3, 44, GREY_A)))

    def weakplot(self):
        g, P = self.graph((0, 120), (-80, 160), (150,), xname="time (s)", yname="error (degrees)", o=(-5.4, -2.5), w=7.2, h=4.4)
        g[1].set_color(GREEN)
        g[-2].move_to([-5.4 + 6.9, P(0, 0)[1] + .3, 0])
        m = slice(0, 6001, 50)
        return g, P, self.curve(P, BIGT["t"][m], BIGT["a"][m], GREY_A, 7)

    def p_limits_5(self, t):
        g, P, c = self.weakplot()
        self.show([FadeIn(g), FadeIn(c), FadeIn(T("full torque", 4.3, 1.6, 42, GREY_A))], rt=.4)
        t.at("Only the torque is limited", FadeIn(T("now: 0.05 N m", 4.3, .3, 42, RED)))
        t.at("take longer", FadeIn(T("only slower?", 4.3, -1.2, 48, EST)))

    def p_limits_6(self, t):
        g, P, c = self.weakplot()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        s, T_ = np.degrees(WEAK["v"] @ AX), WEAK["t"]
        i = int(np.argmin(s))
        t.at("flies right past", Create(self.curve(P, T_[:i:50], s[:i:50], RED, 9), rate_func=linear), rt=2.2)
        t.at("almost sixty degrees too far", FadeIn(T("59° too far", 4.3, -1.6, 48, RED)))
        t.at("has to come back", Create(self.curve(P, T_[i:12001:50], s[i:12001:50], RED, 9), rate_func=linear), rt=1.6)
        t.at("nearly two minutes", FadeIn(T("nearly 2 min", 4.3, .6, 48)))

    def bike(self, x, y=-1.5, k=1.0):
        o = pic((x, y))
        w = [o + k * np.array([q, 0, 0]) for q in (-.95, .95)]
        s, h = o + k * np.array([-.25, 1.15, 0]), o + k * np.array([.7, 1.2, 0])
        g = VGroup(*[Circle(.6 * k, color=GREY_A, stroke_width=8).move_to(c) for c in w], *[Line(a, b, color=EST, stroke_width=9) for a, b in ((w[0], s), (w[0], o), (o, s), (o, h), (s, h), (h, w[1]))],
                   Line(s, s + k * np.array([-.05, .22, 0]), color=GREY_B, stroke_width=9), Line(h, h + k * np.array([.05, .3, 0]), color=GREY_B, stroke_width=9),
                   Line(s + k * np.array([-.05, .3, 0]), s + k * np.array([.3, 1.25, 0]), color="#3b6ea5", stroke_width=26 * k), Line(s + k * np.array([.25, 1.05, 0]), h + k * np.array([0, .3, 0]), color="#3b6ea5", stroke_width=12 * k), Line(s + k * np.array([0, .25, 0]), o + k * np.array([.1, -.1, 0]), color="#223a5e", stroke_width=15 * k), Dot(s + k * np.array([.42, 1.6, 0]), radius=.27 * k, color=SKIN))
        g.audit_ok = True
        return g

    def p_limits_7(self, t):
        g = self.bike(-4.6)
        self.show([FadeIn(Line([-6.5, -2.15, 0], [6.5, -2.15, 0], color=GREY_B, stroke_width=7)), FadeIn(Line([3.0, -2.15, 0], [3.0, -.4, 0], color=RED, stroke_width=12)), FadeIn(g)], rt=.4)
        t.at("weak brakes", FadeIn(T("weak brakes", -3.4, 2.1, 48, RED)))
        t.at("start braking much earlier", FadeIn(Line([-1.4, -2.7, 0], [3.0, -2.7, 0], color=GREEN, stroke_width=10)), FadeIn(T("brake early", -.4, .9, 46, GREEN)))
        t.at("they braked too late", g.animate.shift(9.2 * RIGHT), FadeIn(T("too late", 4.6, 1.9, 56, RED)), rt=1.8)

    def p_limits_8(self, t):
        self.show([], rt=.2)
        t.at("for the rule as we wrote it", FadeIn(self.card(["the proof:", "full torque"], (-3.3, .3, 0), 5.4, 50, GREEN)))
        t.at("follows a different rule", FadeIn(self.card(["weak wheels:", "not covered"], (3.3, .3, 0), 5.4, 50, RED)))

    def p_limits_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("softer gains", "softer gains", WHITE), ("plan the turn", "plan the turn before", WHITE), ("a speed limit", "a speed limit (next lecture)", WHITE), ("in a simulation", "always: simulate with the real limits", GREEN)], 0, 1.6, 1.15, 50)

    def p_limits_10(self, t):
        g, P = self.chart((-5.6, -1.7), 7.0, 3.4, (0, 8), (0, 1.1), "time", "torque", 34)
        x = np.linspace(0, 8, 100)
        f = lambda u: np.exp(-u / 3.2)  # noqa: E731
        self.show([FadeIn(g), FadeIn(self.curve(P, x, f(x), GREY_B, 5))], rt=.4)
        t.at("It measures", FadeIn(VGroup(*[Dot(P(k, f(k)), radius=.12, color=EST) for k in range(8)])), FadeIn(T("measure", 4.3, 1.4, 48, EST)))
        t.at("holds this order", FadeIn(VGroup(*[Line(P(k, f(k)), P(k + 1, f(k)), color=IN_, stroke_width=10) for k in range(8)])), FadeIn(T("hold", 4.3, .5, 48, IN_)))
        t.at("waiting costs phase", FadeIn(T("waiting", 4.3, -.9, 48, RED)), FadeIn(T("costs phase", 4.3, -1.6, 48, RED)))

    def p_limits_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Shrink the whole torque", "shrink it, keep the direction", GREEN), ("test large turns", "test large turns with the real limits", EST), ("the proof doesn't cover", "the proof doesn't cover them", RED)], 0, 1.2, 1.4, 50)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.needle((-5.6, -.2), 80, 25, 3.4))], rt=.4)
        t.at("A spring pulls", FadeIn(T("spring against the arrow", 2.4, 1.6, 46, ARR)))
        t.at("a damper pushes", FadeIn(T("damper against the rate", 2.4, .7, 46, OIL)))
        t.at("the whole rule", FadeIn(self.law(-1.2, 84).shift(1.7 * RIGHT)))

    def p_recap_2(self, t):
        b = self.ball(2.3, (3.0, -1.7), .85)
        self.show([], rt=.2)
        t.at("remember the half", FadeIn(tex(r"\tfrac12", size=190, color=ARR).move_to([-3.8, .2, 0])), FadeIn(T("small errors", -3.8, -2.0, 42)))
        t.at("the marble in the bowl", FadeIn(self.bowl((3.0, -1.7), .85)), FadeIn(b), FadeIn(T("large errors", 3.0, -2.4, 42)))
        t.at("only goes down", self.go(b, lambda a: self.ball(self.rolling(a, 8), (3.0, -1.7), .85)), rt=3.0)

    def p_recap_3(self, t):
        self.show([FadeIn(self.swing(350, (-4.6, -.1), .9))], rt=.4)
        t.at("the short way", FadeIn(T("sign: the short way", 2.2, 1.0, 50, Q4)))
        t.at("a memory keeps you", FadeIn(T("memory: stay with it", 2.2, -.4, 50, H_)))

    def p_recap_4(self, t):
        self.show([], rt=.2)
        self.rows(t, [("A term that pushes", tex(r"\boldsymbol\omega\times(J\boldsymbol\omega)", size=90, color=RED), RED), ("wheels that can't give", "weak wheels", GREEN), ("That's why you simulate", "simulate with the real numbers", EST)], 0, 1.2, 1.4, 54)

    def p_recap_5(self, t):
        self.show([], rt=.2)
        t.at("you'll write the rule", FadeIn(self.card(["notebook", "rule, memory, limit,", "simulation"], (3.2, .1, 0), 5.8, 46, GREEN)))
        t.at("on paper", FadeIn(self.card(["paper first", "D6: the two gains", "for one axis"], (-3.4, .1, 0), 5.6, 46, EST)))

    def drone(self, o, deg=0.0, k=1.0):
        g = VGroup(RoundedRectangle(width=1.0, height=.4, corner_radius=.12, stroke_width=0, fill_color=GREY_B, fill_opacity=1), Line([-1.6, .15, 0], [1.6, .15, 0], color=GREY_B, stroke_width=11),
                   *[VGroup(Line([q, .15, 0], [q, .5, 0], color=GREY_B, stroke_width=9), Line([q - .62, .55, 0], [q + .62, .55, 0], color=IN_, stroke_width=9)) for q in (-1.5, 1.5)])
        g.scale(k, about_point=ORIGIN).rotate(-deg * D, about_point=ORIGIN).shift(pic(o))
        g.audit_ok = True
        return g

    def p_recap_6(self, t):
        g = self.drone((-4.2, -.2), 0, 1.1)
        self.show([FadeIn(self.top((-4.2, 1.6), 0, .8)), FadeIn(T("point", -2.0, 1.6, 50, GREEN))], rt=.4)
        t.at("A drone should fly", FadeIn(g), FadeIn(self.star(4.6, -.2, .9)))
        t.at("it has to tilt", self.go(g, lambda a: self.drone((-4.2, -.2), 18 * smooth(a), 1.1)), rt=.8)
        t.at("it has to turn", self.go(g, lambda a: self.drone((-4.2 + 4.6 * smooth(a), -.2), 18 * (1 - smooth(a)), 1.1)), rt=1.6)
        t.at("loops inside loops", FadeIn(T("loops inside loops", 0, -1.9, 54, EST)))


SPIN = free_spin(np.diag([1., 2, 3]), (.05, 3.0, .05), 7.0)
