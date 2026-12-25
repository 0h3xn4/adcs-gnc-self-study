"""m07.L2 - PID and loop shaping: the pictures.

The words are in L2_pid_loop_shaping.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture does not show or say the gain crossover of the loop of derivation D3, and
uses no loop of that form. It maps no pole with Tustin or the zero-order hold (D4, drills), and none
with backward Euler (its factor is a drill). It shows no zero of a PI controller, no difference
equation of the filter, no gain margin of a loop k/(s(s+a)(s+b)), no delay margin and no pre-warp
formula (drills, notebook). Sources: L2_pid_loop_shaping.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

REF, ERR_, CTRL, PC_, IC_, DC_ = "#7fc4ff", RED, IN_, IN_, "#c792ea", GREEN
HOT, COLD = "#ff6b5e", "#5fb3e6"


# ---------------------------------------------------------------------------- the car of lecture one, on a hill
def drive(kp, ki, hill, top=(5.0, 1e9), fmax=1e9, kaw=0.0, tmax=100.0, dt=.01):
    """The car (1000 kg, air force v^2/2, engine lag 0.5 s) with a PI controller. Columns: t, v, engine u, wish, integral."""
    v, F, I, out = 20.0, 200.0, 0.0, []
    for k in range(int(tmax / dt)):
        t = k * dt
        e = 20 - v
        wish = 200 + kp * e + I
        u = min(max(wish, 0), fmax)
        out.append((t, v, u, wish, I))
        g = 9810 * np.sin(np.radians(hill)) if top[0] < t < top[1] else 0.0
        I += dt * (ki * e + kaw * (u - wish))
        v, F = v + dt * (F - .5 * v * v - g) / 1000, F + dt * (u - F) * 2
    return np.array(out)


PULL = 9810 * np.sin(np.radians(3))
RP, RP2, RPI = drive(500, 0, 3), drive(1000, 0, 3), drive(500, 50, 3, tmax=100)
assert round(PULL) == 513 and f"{RP[-1, 1]:.1f} {RP2[-1, 1]:.1f}" == "19.0 19.5"
assert f"{RPI[:, 1].min():.1f} {RPI[-1, 1]:.2f}" == "19.2 20.00" and round(RPI[-1, 4]) == 513
W0, W1 = (drive(500, 50, 6, (5, 65), 1200, k, 140) for k in (0, 1.0))
assert W0[:, 1].min() < 19 and round(W0[:, 1].max(), 1) == 26.5 and round(W1[:, 1].max(), 1) == 20.7
STUCK = W0[(W0[:, 0] > 65) & (W0[:, 2] >= 1200), 0][-1] - 65
assert round(STUCK) == 7 and W0[:, 3].max() > 4000 and W1[(W1[:, 0] > 65) & (W1[:, 2] >= 1200), 0][-1] - 65 < .3
assert 9810 * np.sin(np.radians(6)) + 200 > 1200

# ---------------------------------------------------------------------------- the noise and the kick: k_d = 500, k_p = 500, N = 5
KP, KD, TD = 500.0, 500.0, (500 / 500) / 5
_w = 2 * np.pi * 10
assert KP * .1 == 50 and round(KD * _w * .1, -2) == 3100 and round(abs(KD * 1j * _w / (1 + 1j * _w * TD)) * .1, -1) == 250
assert (KP + KD / TD) / KP == 6


# ---------------------------------------------------------------------------- the loop of the margins
def Lj(w, k=1.0):
    s = 1j * np.asarray(w, float)
    return k * (2 + 1 / s) * 8 / ((s + 1) * (s + 2) * (s + 4))


def trap(w):
    s = 1j * np.asarray(w, float)
    return .38 * (s * s + .1 * s + .55) / (s * (s + 1) * (s * s + .06 * s + .5))


WW = np.logspace(-3, 2, 100001)


def margins(k=1.0, f=None):
    l = Lj(WW, k) if f is None else f(WW)
    i, a = np.where(np.diff(np.sign(np.abs(l) - 1)))[0][-1], np.unwrap(np.angle(l))
    j = np.where(np.diff(np.sign(a + np.pi)))[0]
    return (1 / abs(l[j[0]]) if len(j) else np.inf), 180 + np.degrees(a[i]), abs(1 / (1 + l)).max(), WW[i], WW[j[0]] if len(j) else np.inf


GM, PM, MS, WGC, WPC = margins()
GM2, PM2, MS2, _, _ = margins(2)
assert f"{GM:.1f} {PM:.0f} {GM2:.1f} {PM2:.0f}" == "4.3 54 2.1 25" and .2 < 1 / GM < .27
assert round(margins(1, trap)[1]) == 70 and abs(1 + trap(WW)).min() < .28 and round(2 * np.degrees(np.arcsin(.25))) == 29
assert abs(1 / (1 + 100.0)) < .0101 and round(1 + (-30) * .1, 9) == -2
# The book prints a gain margin of 266 for this loop. The curve gets close to the axis twice, but it never crosses it: Im L = 0 needs
# 0.96 w^4 - 1.027 w^2 + 0.275 = 0, which has no real solution. So there is no limit for the gain.
assert 1.027 ** 2 < 4 * .96 * .275 and (trap(WW).imag < 0).all() and margins(1, trap)[0] == np.inf


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def shower(self, at, color=None):
        o = pic(at)
        g = VGroup(Line(o + [-1.5, 2.2, 0], o + [0, 2.2, 0], color=GREY_B, stroke_width=16), Line(o + [0, 2.27, 0], o + [0, 1.5, 0], color=GREY_B, stroke_width=16),
                   Polygon(o + [-.3, 1.5, 0], o + [.3, 1.5, 0], o + [.7, 1.1, 0], o + [-.7, 1.1, 0], stroke_width=0, fill_color=GREY_B, fill_opacity=1))
        if color:
            g.add(*[DashedLine(o + [x * .5, 1.0, 0], o + [x, -2.6, 0], color=color, stroke_width=7, dash_length=.2) for x in (-1, -.5, 0, .5, 1)])
        g.audit_ok = True
        return g

    def tap(self, at, deg, k=1.0):
        """A tap from the front: blue on the right, red on the left. deg: the handle, positive is hot."""
        o = pic(at)
        a = np.radians(90 + deg)
        g = VGroup(Arc(radius=1.1 * k, start_angle=PI / 2, angle=1.9, arc_center=o, color=HOT, stroke_width=16), Arc(radius=1.1 * k, start_angle=PI / 2, angle=-1.9, arc_center=o, color=COLD, stroke_width=16),
                   Line(o, o + .95 * k * np.array([np.cos(a), np.sin(a), 0]), color=WHITE, stroke_width=16), Dot(o, radius=.22 * k, color=GREY_B))
        g.audit_ok = True
        return g

    LX = (-4.9, -1.6, 2.3)

    def loop(self, n=9, y=.7, names=("C", "G"), size=1.0):
        """The feedback loop. Parts: 0 r, 1 circle, 2 e, 3 C, 4 u, 5 G, 6 y, 7 way back, 8 minus."""
        a, b, c = self.LX
        k = VGroup(
            VGroup(arrow2([a - 1.6, y, 0], [a - .35, y, 0], REF), tex("r", size=64, color=REF).move_to([a - 1.1, y + .45, 0])),
            Circle(.32, color=WHITE, stroke_width=5).move_to([a, y, 0]),
            VGroup(arrow2([a + .32, y, 0], [b - 1.2, y, 0], ERR_), tex("e", size=64, color=ERR_).move_to([(a + b - .9) / 2, y + .42, 0])),
            self.block("$" + names[0], (b, y), CTRL, 2.2, 1.35, 54),
            VGroup(arrow2([b + 1.1, y, 0], [c - 1.1, y, 0], CTRL), tex("u", size=64, color=CTRL).move_to([(b + c) / 2, y + .42, 0])),
            self.block("$" + names[1], (c, y), WHITE, 2.2, 1.35, 54),
            VGroup(arrow2([c + 1.1, y, 0], [6.0, y, 0], OUT_), tex("y", size=64, color=OUT_).move_to([5.3, y + .45, 0])),
            VGroup(VMobject(color=OUT_, stroke_width=6).set_points_as_corners([[4.6, y, 0], [4.6, y - 2.0, 0], [a, y - 2.0, 0], [a, y - .8, 0]]), arrow2([a, y - 1.1, 0], [a, y - .33, 0], OUT_)),
            tex("-", size=80, color=RED).move_to([a - .42, y - .62, 0]))
        k.audit_ok = True
        return k[:n]

    def hill(self, x=0.0, deg=9.0, at=(-3.6, -1.6), k=1.0, w=2.9):
        """The car on a hill."""
        a = np.radians(deg)
        o = pic(at)
        u = np.array([np.cos(a), np.sin(a), 0])
        g = VGroup(Polygon(o - w * u, o + w * u, [o[0] + w * u[0], o[1] - w * u[1], 0], stroke_width=0, fill_color="#3d5a3a", fill_opacity=1), Line(o - w * u, o + w * u, color=GREY_B, stroke_width=7),
                   self.side_car((0, 0), k).rotate(a, about_point=ORIGIN).shift(o + .12 * UP + x * u))
        g.audit_ok = True
        return g

    def run(self, data, color, lo=18.6, hi=20.4, tmax=60, o=(-5.4, -2.3), w=7.6, h=4.2, yt=(19, 20), name="speed (m/s)", col=1, graph=True, sw=8):
        g, P = self.graph((0, tmax), (lo, hi), yt, xname="time (s)", yname=name, o=o, w=w, h=h)
        d = data[(data[:, 0] <= tmax)][::20]
        c = self.curve(P, d[:, 0], np.clip(d[:, col], lo, hi), color, sw)
        return g, P, c

    def spring_sat(self, kd, tmax=16.0):
        t = np.linspace(0, tmax, 500)
        return t, 1 - (np.cos(t) if kd == 0 else np.exp(-kd / 2 * t) * (np.cos(np.sqrt(1 - kd * kd / 4) * t) + kd / 2 / np.sqrt(1 - kd * kd / 4) * np.sin(np.sqrt(1 - kd * kd / 4) * t)))

    def nyq(self, o=(-2.2, .75), k=2.25, x=(-1.75, 1.15), y=(-1.6, .6), circle=False):
        """The plane of the loop transfer function: (picture, P)."""
        o = pic(o)

        def P(z):
            z = complex(z)
            return o + k * np.array([z.real, z.imag, 0])
        g = VGroup(Line(P(x[0]), P(x[1]), color=GREY_B, stroke_width=4), Line(P(1j * y[0]), P(1j * y[1]), color=GREY_B, stroke_width=4))
        if circle:
            a = np.linspace(0, TAU, 200)
            z = np.exp(1j * a)
            z = z[z.imag > y[0]]
            z = z[(z.imag < y[1])]
            z = z[np.argsort((np.angle(z) - np.arcsin(min(1, y[1]))) % TAU)]
            g.add(VMobject(color=GREY_C, stroke_width=4).set_points_as_corners([P(q) for q in z if np.angle(q) < np.arcsin(y[1]) or np.angle(q) > PI - np.arcsin(y[1])]) if y[1] < 1 else Circle(k, color=GREY_C, stroke_width=4).move_to(o))
        g.audit_ok = True
        return g, P

    def dot1(self, P, r=.15):
        return VGroup(Dot(P(-1), radius=r, color=RED), tex("-1", size=60, color=RED).move_to(P(-1) + np.array([-.42, .42, 0])))

    def ny(self, P, k=1.0, color=EST, f=None, lim=(-1.75, -1.6), sw=8, wmax=2.0):
        w = np.logspace(-2, wmax, 6000)
        z = Lj(w, k) if f is None else f(w)
        keep = (z.real > lim[0]) & (z.imag > lim[1])
        i = np.where(~keep)[0]
        z = z[(i[-1] + 1 if len(i) else 0):]
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([P(q) for q in z[::4]])

    def ld(self, o=(-5.6, -2.3), w=7.4, h=4.4, lab=True):
        """Heights of L, S and T over the speed of the wave (both logarithmic): (axes, P, curves L S T)."""
        g, P = self.graph((-2.3, 1.3), (-2.4, 2.2), (), xname="", o=o, w=w, h=h)
        x = np.linspace(-2.3, 1.3, 200)
        l = Lj(10 ** x)
        c = []
        for f, k in ((l, EST), (1 / (1 + l), RED), (l / (1 + l), OUT_)):
            v = np.log10(np.abs(f))
            m = (v > -2.4) & (v < 2.2)
            c.append(self.curve(P, x[m], v[m], k, 8))
        g[1].become(Line(P(-2.3, 0), P(1.3, 0), color=GREY_B, stroke_width=4))
        if lab:
            g.add(txt("1", 34, GREY_B).move_to(P(-2.3, 0) + .3 * LEFT), txt("slow", 36, GREY_B).move_to(P(-2.0, -2.4) + .3 * DOWN), txt("fast", 36, GREY_B).move_to(P(1.0, -2.4) + .3 * DOWN))
        return g, P, c

    def wave(self, o, color, amp=.5, late=0.0, w=3.4, n=2.0, sw=8):
        o = pic(o)
        x = np.linspace(0, 1, 160)
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([o + np.array([w * a, amp * np.sin(TAU * n * a - np.radians(late)), 0]) for a in x])

    def three(self, n=3, y=.4, size=80):
        g = VGroup()
        for j, (s, a, b, c) in enumerate((("P", "now", "how large", PC_), ("I", "past", "the sum", IC_), ("D", "future", "how fast", DC_))[:n]):
            x = -4.2 + 4.2 * j
            g.add(VGroup(self.block(s, (x, y + .6), c, 1.7, 1.7, size), txt(a, 48, c).move_to([x, y - .95, 0]), txt(b, 40).move_to([x, y - 1.7, 0])))
        return g

    # ============================================================ opening
    def p_open_1(self, t):
        s, tp = self.shower((-3.4, 0)), self.tap((3.0, -.2), 0, 1.3)
        self.show([FadeIn(s), FadeIn(tp)], rt=.4)
        w = self.shower((-3.4, 0), COLD)[-5:]
        t.at("and it's cold", FadeIn(w))
        t.at("you turn the tap", Transform(tp, self.tap((3.0, -.2), 35, 1.3)))
        t.at("You turn it further", Transform(tp, self.tap((3.0, -.2), 65, 1.3)))
        t.at("all the way", Transform(tp, self.tap((3.0, -.2), 100, 1.3)))
        t.at("the hot water arrives", w.animate.set_color(HOT), FadeIn(T("ouch!", 0, 1.9, 60, HOT)))

    def p_open_2(self, t):
        g, P = self.chart((-5.6, -2.0), 8.6, 4.2, (0, 10), (-1.2, 1.2))
        x = np.linspace(0, 10, 400)
        y = np.sin(TAU * x / 4) * (.7 + .04 * x)
        self.show([FadeIn(g), FadeIn(T("good", -6.12, .1, 30, GREEN)), FadeIn(DashedLine(P(0, 0), P(10, 0), color=GREEN, stroke_width=5))], rt=.4)
        t.at("Hot, cold, hot, cold", FadeIn(self.curve(P, x, y, EST, 8)), FadeIn(T("hot", 3.7, 1.7, 44, HOT)), FadeIn(T("cold", 3.7, -1.5, 44, COLD)))
        t.at("the answer came too late", FadeIn(T("too late", 5.1, .7, 44)))
        t.at("you pushed too hard", FadeIn(T("too hard", 5.1, -.3, 44)))

    def p_open_3(self, t):
        self.show([FadeIn(self.block("measure", (-4.2, .9), OUT_, 3.3, 1.5, 46))], rt=.4)
        t.at("we compare", FadeIn(self.block("compare", (0, .9), ERR_, 3.3, 1.5, 46)), FadeIn(arrow2([-2.5, .9, 0], [-1.7, .9, 0], WHITE)))
        t.at("we correct", FadeIn(self.block("correct", (4.2, .9), CTRL, 3.3, 1.5, 46)), FadeIn(arrow2([1.7, .9, 0], [2.5, .9, 0], WHITE)))
        t.at("again and again", FadeIn(VMobject(color=WHITE, stroke_width=6).set_points_as_corners([[4.2, .1, 0], [4.2, -1.2, 0], [-4.2, -1.2, 0], [-4.2, -.6, 0]])), FadeIn(arrow2([-4.2, -.8, 0], [-4.2, .1, 0], WHITE)))
        t.at("called feedback", FadeIn(T("feedback", 0, -1.9, 60, EST)))

    def p_open_4(self, t):
        q = self.block("one recipe", (0, -1.4), WHITE, 5.0, 1.5, 54)
        self.show([FadeIn(q)], rt=.2)
        t.at("eleven thousand", FadeIn(T("more than 11 000 controllers", 0, 1.9, 48)))
        t.at("Ninety seven percent", FadeIn(Rectangle(width=10, height=.8, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([0, .7, 0])), FadeIn(Rectangle(width=9.7, height=.8, stroke_width=0, fill_color=GREEN, fill_opacity=1).move_to([-.15, .7, 0])), FadeIn(T("97 %", 0, .7, 44, BLACK)))
        t.at("P, I, D", FadeOut(q), *[FadeIn(self.block(s, (-2.6 + 2.6 * j, -1.4), c, 1.7, 1.7, 80)) for j, (s, c) in enumerate((("P", PC_), ("I", IC_), ("D", DC_)))])

    def p_open_5(self, t):
        self.show([FadeIn(self.shower((-3.8, 0), HOT))], rt=.4)
        t.at("your loop will calm down", FadeIn(T("Will it calm down?", 2.6, 1.0, 50, EST)))
        t.at("how far away are you", FadeIn(T("How far from trouble?", 2.6, -.4, 50, RED)))

    def p_open_6(self, t):
        self.goals(t, ["What P, I and D do", "Three traps of the real machine", "How far a loop is from trouble", "What happens in a computer"],
                   ["what P, I and D", "three traps", "how far a loop", "when a computer does"], "After this lecture", 44, .6)

    # ============================================================ 1 - loop
    def p_loop_1(self, t):
        self.show([FadeIn(self.road(-1.3)), FadeIn(self.side_car((0, -1.1), 1.6))], rt=.4)
        t.at("twenty metres per second", FadeIn(T("target: 20 m/s", -3.4, 1.8, 48, REF)))
        t.at("a computer holds", FadeIn(T("cruise control", 3.4, 1.8, 48, CTRL)))

    def p_loop_2(self, t):
        k = self.loop()
        self.show([FadeIn(k[1])], rt=.4)
        t.at("We call it r", FadeIn(k[0]))
        t.at("the real speed, y", FadeIn(k[7:]), FadeIn(tex("y", size=64, color=OUT_).move_to([5.05, .4, 0])))
        t.at("That's the error", FadeIn(k[2]), FadeIn(tex("e = r - y", size=96, color=ERR_).move_to([1.6, .9, 0])))
        t.at("we're too slow", FadeIn(T("e > 0: too slow", 1.6, -.2, 44)))

    def p_loop_3(self, t):
        k = self.loop()
        self.show([FadeIn(k[:3])], rt=.4)
        t.at("into the controller", FadeIn(k[3]), FadeIn(T("controller", -1.6, 2.0, 42, CTRL)))
        t.at("that's the push", FadeIn(k[4]))
        t.at("the plant, G", FadeIn(k[5]), FadeIn(T("plant", 2.3, 2.0, 42)))

    def p_loop_4(self, t):
        k = self.loop()
        self.show([FadeIn(k[:6])], rt=.4)
        t.at("the new speed", FadeIn(k[6]))
        t.at("back to the start", FadeIn(k[7]))
        t.at("the minus sign", FadeIn(k[8]), FadeIn(Circle(.42, color=RED, stroke_width=6).move_to(k[8])))
        t.at("against the error", FadeIn(T("always against the error", 0, -2.3, 48, GREEN)))

    def p_loop_5(self, t):
        self.show([], rt=.2)
        t.at("the most important sign", FadeIn(tex("-", size=260, color=GREEN).move_to([-3.2, .6, 0])))
        t.at("into a plus", FadeIn(tex("+", size=260, color=RED).move_to([3.2, .6, 0])))
        t.at("because it's too fast", FadeIn(T("too fast, so faster", 3.2, -1.3, 44, RED)))
        t.at("The first test", FadeIn(T("the first test runs away", 0, -2.4, 46)))

    def p_loop_6(self, t):
        k = self.loop()
        self.show([FadeIn(k)], rt=.4)
        t.at("you multiply the two", FadeIn(RoundedRectangle(width=6.7, height=2.0, corner_radius=.2, color=EST, stroke_width=6).move_to([.35, .7, 0])))
        t.at("is called L", FadeIn(tex("L = C\\,G", size=96, color=EST).move_to([.35, -2.35, 0])))

    def p_loop_7(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Measure, compare", "measure, compare, push, again", WHITE), ("The error is", tex("e = r - y", size=84, color=ERR_), ERR_), ("once around the loop", tex("L = C\\,G", size=84, color=EST), EST)], 0, 1.4, 1.35, 52)

    # ============================================================ 2 - letters
    def p_letters_1(self, t):
        self.show([], rt=.2)
        t.at("P stands for", FadeIn(self.three(1)))
        t.at("it gives some push", FadeIn(self.bar(.6, -1.9, 1.4, PC_, "e = 1", None, 1.2, 40)))
        t.at("twice as much", FadeIn(self.bar(2.6, -1.9, 2.8, PC_, "e = 2", None, 1.2, 40)))
        t.at("called k p", FadeIn(tex(r"u = k_p\, e", size=92, color=PC_).move_to([4.6, 1.7, 0])))

    def p_letters_2(self, t):
        self.show([FadeIn(self.hill())], rt=.4)
        t.at("three degrees", FadeIn(T("3°", -3.6, 1.6, 54)))
        t.at("more than five hundred", FadeIn(T("the hill: −513 N", 3.4, 1.4, 48, RED)))
        t.at("five hundred newtons of push", FadeIn(tex(r"k_p = 500", size=88, color=PC_).move_to([3.4, 0, 0])))
        t.at("What does the car", FadeIn(T("And the car?", 3.4, -1.5, 50, EST)))

    def target(self, P, tmax, v=20.0):
        return DashedLine(P(0, v), P(tmax, v), color=REF, stroke_width=5)

    def p_letters_3(self, t):
        g, P, c = self.run(RP, PC_, tmax=40)
        self.show([FadeIn(g), FadeIn(self.target(P, 40))], rt=.4)
        t.at("It gets slower", FadeIn(c))
        t.at("it holds at nineteen", FadeIn(T("19, not 20", 4.6, .4, 50, PC_)))
        t.at("At twenty, the error", FadeIn(T("error 0:", 4.6, -.7, 42, RED)), FadeIn(T("no push", 4.6, -1.3, 42, RED)))

    def p_letters_4(self, t):
        g, P, c = self.run(RP, PC_, tmax=40)
        _, _, d = self.run(RP2, SLOW, tmax=40)
        self.show([FadeIn(g), FadeIn(self.target(P, 40)), FadeIn(c)], rt=.4)
        t.at("With twice as much", FadeIn(d), FadeIn(T("2 × push", 4.6, 1.0, 46, SLOW)))
        t.at("half of the error", FadeIn(T("½ error", 4.6, .2, 46, SLOW)))
        t.at("what's missing", FadeIn(T("What's missing?", 4.7, -.9, 36, EST)))

    def p_letters_5(self, t):
        self.show([FadeIn(self.three(1))], rt=.4)
        t.at("I, for integral", FadeIn(self.three(2)[1]))
        g, P = self.chart((2.6, -1.7), 3.6, 3.4, (0, 10), (0, 1.1))
        x = np.linspace(0, 10, 100)
        e = np.exp(-x / 3) * (1 - np.exp(-2 * x))
        t.at("It adds up", FadeIn(g), FadeIn(self.area(P, x, 0 * x, e, IC_, .5)), FadeIn(self.curve(P, x, e, ERR_, 7)), FadeIn(T("error", 4.7, 1.2, 38, ERR_)))
        t.at("the sum grows", FadeIn(T("sum", 3.3, -1.3, 34)))
        t.at("when the error is zero", FadeIn(T("stops at error 0", 4.4, -2.3, 42, GREEN)))

    def p_letters_6(self, t):
        g, P, c = self.run(RPI, IC_, tmax=60)
        self.show([FadeIn(g), FadeIn(self.target(P, 60))], rt=.4)
        t.at("dips to about", FadeIn(c), rt=1.6)
        t.at("exactly twenty", FadeIn(T("20 again", 4.7, 1.4, 50, IC_)))
        t.at("five hundred and thirteen", FadeIn(T("I = 513 N", 4.7, .1, 50, IC_)), FadeIn(T("= the hill", 4.7, -.6, 44)))

    def p_letters_7(self, t):
        self.show([FadeIn(self.three(2))], rt=.4)
        t.at("D stands for", FadeIn(self.three(3)[2]))
        lamp = VGroup(RoundedRectangle(width=.62, height=1.5, corner_radius=.12, color=GREY_B, fill_color="#222", fill_opacity=1, stroke_width=4), *[Dot([0, .45 - .45 * j, 0], radius=.17, color=c) for j, c in enumerate((RED, "#554400", "#114411"))]).move_to([6.1, 1.2, 0])
        lamp.audit_ok = True
        t.at("a red light", FadeIn(lamp))
        t.at("you ease off early", FadeIn(T("ease off early", 4.2, -2.4, 44, DC_)))

    def satplot(self, both=False):
        g, P = self.graph((0, 16), (0, 2.2), (), xname="time", o=(-5.6, -2.3), w=7.6, h=4.3)
        g.add(DashedLine(P(0, 1), P(16, 1), color=REF, stroke_width=5), txt("target", 34, REF).move_to(P(16, 1) + .75 * RIGHT))
        a = self.curve(P, *self.spring_sat(0), PC_, 8)
        b = self.curve(P, *self.spring_sat(1.4), DC_, 9)
        return g, P, a, b

    def p_letters_8(self, t):
        g, P, a, _ = self.satplot()
        self.show([FadeIn(self.camsat_((4.7, 1.6)))], rt=.4)
        t.at("a camera to a target", FadeIn(g))
        t.at("a mass on a spring", FadeIn(a))
        t.at("forever", FadeIn(T("P alone:", 4.7, -1.0, 46, PC_)), FadeIn(T("forever", 4.7, -1.7, 46, PC_)))

    def camsat_(self, at, deg=25):
        g = VGroup(sat(ORIGIN, 1.9, PI / 2), Rectangle(width=.24, height=.2, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to([.34, 0, 0]), Line([.5, 0, 0], [1.7, 0, 0], color=EST, stroke_width=5))
        g.rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def p_letters_9(self, t):
        g, P, a, b = self.satplot()
        self.show([FadeIn(g), FadeIn(a.set_stroke(opacity=.45))], rt=.4)
        t.at("against the turning", FadeIn(T("D: like friction", 4.75, 1.6, 40, DC_)))
        t.at("it slows down", FadeIn(b))
        m, Q = self.smap_((5.0, -1.2), .75, (-1.7, 1.2), 1.3, names=False)
        t.at("moves the poles", FadeIn(m), FadeIn(self.x_(Q(1j), PC_, .13, 7)), FadeIn(self.x_(Q(-1j), PC_, .13, 7)), FadeIn(self.x_(Q(-.7 + .71j), DC_, .13, 7)), FadeIn(self.x_(Q(-.7 - .71j), DC_, .13, 7)))

    def p_letters_10(self, t):
        q = MathTex("u", "=", r"k_p\,e", "+", r"k_i\!\int\! e\,dt", "+", r"k_d\,\dot e", font_size=104).move_to([0, .8, 0])
        for j, c in ((2, PC_), (4, IC_), (6, DC_)):
            q[j].set_color(c)
        self.show([], rt=.2)
        t.at("k p times the error", FadeIn(q[:3]))
        t.at("the sum of the errors", FadeIn(q[3:5]))
        t.at("the change of the error", FadeIn(q[5:]))
        t.at("That's PID", FadeIn(T("PID", 0, -1.4, 80, EST)))

    def p_letters_11(self, t):
        k = self.three()
        self.show([], rt=.2)
        for cue, m in zip(("P looks at now", "I remembers the past", "D looks at what"), k):
            t.at(cue, FadeIn(m))

    # ============================================================ 3 - noise
    def p_noise_1(self, t):
        self.show([FadeIn(self.block("D", (-3.6, .3), DC_, 2.2, 2.2, 110))], rt=.4)
        t.at("two bad habits", FadeIn(T("1 · noise", 2.4, .9, 60, RED)), FadeIn(T("2 · the kick", 2.4, -.5, 60, RED)))

    def shaky(self, o, amp, color, w=5.6, n=10):
        return self.wave(o, color, amp, 0, w, n, 5)

    def p_noise_2(self, t):
        self.show([FadeIn(Line([-6.2, .9, 0], [-.2, .9, 0], color=REF, stroke_width=5)), FadeIn(self.side_car((-3.2, -1.9), 1.1)), FadeIn(self.road(-2.05, -6.2, -.2))], rt=.4)
        t.at("it shakes by one", FadeIn(self.shaky((-6.0, .9), .18, EST)), FadeIn(T("± 0.1 m/s, 10 times a second", -3.1, 2.0, 36, EST)))
        t.at("For P, that's", FadeIn(T("P:  500 × 0.1", 3.6, 1.4, 48, PC_)))
        t.at("fifty newtons", FadeIn(T("± 50 N", 3.6, .3, 64, PC_)))

    def p_noise_3(self, t):
        self.show([FadeIn(self.shaky((-6.0, .9), .18, EST))], rt=.4)
        t.at("how fast it changes", FadeIn(T("D asks: how fast?", 3.4, 1.4, 48, DC_)))
        t.at("more or less", FadeIn(T("more or less?", 3.4, .1, 54, EST)))

    def p_noise_4(self, t):
        self.show([FadeIn(self.shaky((-6.2, 1.7), .024, PC_, 6.6)), FadeIn(T("P: ± 50 N", 3.6, 1.7, 48, PC_))], rt=.4)
        t.at("more than three thousand", FadeIn(self.shaky((-6.2, -.9), 1.5, DC_, 6.6)), FadeIn(T("D: ± 3100 N", 3.8, -.6, 52, RED)))
        t.at("bad for the engine", FadeIn(T("poor engine", 3.8, -1.6, 42)))

    def dgain(self):
        """The gain of D over the speed of the wave, with and without the filter (both logarithmic)."""
        g, P = self.graph((-1, 3), (0, 3.4), (), xname="", yname="how much D gives", o=(-5.6, -2.0), w=7.0, h=3.9)
        x = np.linspace(-1, 3, 200)
        s = 1j * 10 ** x
        g.add(txt("slow", 36, GREY_B).move_to(P(-.7, 0) + .35 * DOWN), txt("fast", 36, GREY_B).move_to(P(2.8, 0) + .35 * DOWN))
        a = np.log10(np.abs(s)) + 1
        b = np.log10(np.abs(s / (1 + s * TD))) + 1
        k = a <= 3.4
        return g, P, self.curve(P, x[k], a[k], RED, 8), self.curve(P, x, b, DC_, 8)

    def p_noise_5(self, t):
        g, P, a, b = self.dgain()
        self.show([FadeIn(g), FadeIn(a)], rt=.4)
        t.at("a small filter", FadeIn(tex(r"\frac{k_d\, s}{\tau_d\, s + 1}", size=96, color=DC_).move_to([4.3, 1.1, 0])))
        t.at("don't get any larger", FadeIn(b))
        t.at("two hundred and fifty", FadeIn(T("3100 → 250 N", 4.3, -1.0, 44, GREEN)))

    def p_noise_6(self, t):
        self.show([], rt=.2)
        t.at("A usual choice", FadeIn(tex(r"\tau_d = \frac{k_d / k_p}{N}", size=120, color=DC_).move_to([-2.9, .7, 0])))
        t.at("between five and twenty", FadeIn(tex(r"N = 5 \ldots 20", size=88).move_to([3.4, .7, 0])))
        t.at("D also answers later", FadeIn(T("more smoothing = later answer", 0, -1.7, 48, RED)))

    def kick(self, on_e=True):
        g, P = self.graph((-1, 4), (0, 6.6), (1, 6), xname="time", yname="first push", o=(-5.4, -2.3), w=6.8, h=4.1)
        x = np.linspace(0, 4, 300)
        y = 1 + (5 * np.exp(-x / TD) if on_e else 0 * x)
        c = VMobject(color=RED if on_e else DC_, stroke_width=8).set_points_as_corners([P(-1, 0), P(0, 0)] + [P(a, b) for a, b in zip(x, y)])
        return g, P, c

    def p_noise_7(self, t):
        g, P, c = self.kick()
        self.show([FadeIn(g)], rt=.4)
        t.at("jumps from twenty", FadeIn(T("target: 20 → 21", 4.0, 1.7, 46, REF)))
        t.at("like a hammer", FadeIn(c))
        t.at("six times as large", FadeIn(T("6 × P", 4.0, .3, 70, RED)))

    def p_noise_8(self, t):
        self.show([FadeIn(tex(r"k_d\,\dot e", size=120, color=RED).move_to([-3.6, 1.0, 0]))], rt=.4)
        t.at("at the measurement only", FadeIn(arrow2([-1.8, 1.0, 0], [.9, 1.0, 0], WHITE)), FadeIn(tex(r"-k_d\,\dot y", size=120, color=GREEN).move_to([3.4, 1.0, 0])))
        t.at("there's no kick", FadeIn(T("no kick", 3.4, -.5, 52, GREEN)))
        t.at("works exactly as before", FadeIn(T("wind, hills, noise: the same as before", 0, -1.9, 46)))

    def p_noise_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("D makes noise louder", "D and noise: a filter", DC_), ("D kicks when", "D and the kick: look only at y", DC_)], 0, .9, 1.6, 56)

    # ============================================================ 4 - windup
    def p_windup_1(self, t):
        self.show([FadeIn(self.block("I", (-3.6, .4), IC_, 2.2, 2.2, 110))], rt=.4)
        t.at("the machine comes to a limit", FadeIn(Line([.8, 1.5, 0], [5.8, 1.5, 0], color=RED, stroke_width=9)), FadeIn(T("the limit", 3.3, 2.0, 46, RED)))
        t.at("than to the floor", FadeIn(self.bar(3.3, -2.0, 3.45, IN_, "pedal", None, 1.8, 42)))

    def p_windup_2(self, t):
        self.show([FadeIn(self.hill(0, 17, (-3.6, -1.4), 1.0, 2.8))], rt=.4)
        t.at("six degrees", FadeIn(T("6°, one minute long", -3.4, 1.9, 44)))
        t.at("one thousand two hundred", FadeIn(T("engine: 1200 N", 3.4, 1.2, 50, IN_)))
        t.at("isn't quite enough", FadeIn(T("needed: 1225 N", 3.4, .2, 50, RED)))
        t.at("it stays too slow", FadeIn(T("too slow", 3.4, -1.1, 50, RED)))

    def p_windup_3(self, t):
        self.show([FadeIn(Line([-5.8, 1.5, 0], [-1.4, 1.5, 0], color=RED, stroke_width=9)), FadeIn(self.bar(-3.6, -2.0, 3.45, IN_, "pedal", None, 1.8, 42))], rt=.4)
        t.at("the letter I", FadeIn(self.block("I", (2.8, .8), IC_, 2.0, 2.0, 100)), FadeIn(T("What does it do?", 2.8, -1.2, 50, EST)))

    WT = 100

    def want(self, d, color, top=5200):
        g, P = self.graph((0, self.WT), (0, top), (), xname="time (s)", yname="wish (N)", o=(-5.2, -2.3), w=7.6, h=4.2)
        g.add(*[txt(str(v), 30, GREY_B).move_to(P(0, v) + .55 * LEFT) for v in (1200, 4000)], self.zone(P, 5, 65, 0, top, "#3d5a3a", .55), txt("hill", 36, GREY_A).move_to(P(35, 350)))
        g.add(Line(P(0, 1200), P(self.WT, 1200), color=RED, stroke_width=6))
        q = d[d[:, 0] <= self.WT][::20]
        return g, P, q

    def p_windup_4(self, t):
        g, P, q = self.want(W0, IC_)
        self.show([FadeIn(g)], rt=.4)
        k = q[:, 0] <= 65
        c = self.curve(P, q[k, 0], q[k, 3], IC_, 9)
        t.at("It keeps adding", Create(c, rate_func=linear), rt=4.0)
        t.at("called windup", FadeIn(T("windup", 4.7, 1.4, 60, RED)))
        t.at("a rubber band", FadeIn(T("a rubber band", 4.7, .3, 40)))

    def speeds(self, both=False):
        g, P = self.graph((0, 120), (17, 28), (20, 25), xname="time (s)", yname="speed (m/s)", o=(-5.4, -2.3), w=7.6, h=4.2)
        g.add(self.zone(P, 5, 65, 17, 28, "#3d5a3a", .55), txt("hill", 36, GREY_A).move_to(P(35, 17.8)), self.target(P, 120))
        c = [self.curve(P, d[:12000:20, 0], d[:12000:20, 1], k, 8) for d, k in ((W0, RED), (W1, GREEN))]
        return g, P, c

    def p_windup_5(self, t):
        g, P, c = self.speeds()
        self.show([FadeIn(g)], rt=.4)
        t.at("seven more seconds", FadeIn(T("7 s full power", 4.75, 1.6, 40, RED)))
        t.at("more than twenty six", FadeIn(c[0]), FadeIn(T("26.5 m/s", 4.75, .7, 54, RED)))
        t.at("a speeding ticket", FadeIn(T("speeding ticket", 4.75, -.4, 35)))

    def p_windup_6(self, t):
        self.show([], rt=.2)
        t.at("The controller asks", FadeIn(self.bar(-4.9, -2.0, 3.9, IC_, "wish", "v", 1.3, 44)))
        t.at("the pedal gives", FadeIn(self.bar(-2.9, -2.0, 1.6, IN_, "real", "u", 1.3, 44)))
        t.at("push the sum back", FadeIn(tex(r"\dot I = k_i\, e + k_{aw}\,(u - v)", size=74, color=IC_).move_to([2.7, 1.0, 0])))
        t.at("called back calculation", FadeIn(T("back-calculation", 2.8, -.7, 52, GREEN)))

    def p_windup_7(self, t):
        g, P, c = self.speeds()
        self.show([FadeIn(g), FadeIn(c[0].set_stroke(opacity=.4))], rt=.4)
        t.at("the pedal comes up", FadeIn(c[1]))
        t.at("about twenty point seven", FadeIn(T("20.7 m/s", 4.75, .7, 54, GREEN)))

    def p_windup_8(self, t):
        self.show([], rt=.2)
        t.at("you just stop adding", FadeIn(T("stop adding", 0, 1.7, 62, GREEN)))
        t.at("the pedal is on the floor", FadeIn(self.card(["pedal at its limit"], (-3.4, -.5, 0), 5.6, 44, RED)))
        t.at("wants to push it even", FadeIn(self.card(["error wants more"], (3.4, -.5, 0), 5.6, 44, RED)), FadeIn(T("and", 0, -.5, 40)))

    def p_windup_9(self, t):
        self.show([FadeIn(sat([-3.4, .2, 0], 4.2, .25)), FadeIn(Arc(radius=1.9, start_angle=.2, angle=2.6, arc_center=[-3.4, .2, 0], color=IN_, stroke_width=11).add_tip(tip_length=.32))], rt=.4)
        t.at("at their limit for minutes", FadeIn(T("wheels at the limit", 2.8, 1.2, 48, RED)))
        t.at("whenever there's an I", FadeIn(T("an I needs an answer", 2.8, -.3, 46, GREEN)), FadeIn(T("to windup", 2.8, -1.0, 46, GREEN)))

    def p_windup_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Every actuator", "every actuator has a limit", WHITE), ("the integral keeps growing", "at the limit, I keeps growing", RED), ("tell the integral", "tell it the truth, or stop adding", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ 5 - shape
    def p_shape_1(self, t):
        k = self.loop()
        self.show([FadeIn(k)], rt=.4)
        t.at("How well does it follow", FadeIn(T("follow the target?", -3.4, -2.25, 46, REF)))
        t.at("how much of the noise", FadeIn(T("let the noise in?", 3.4, -2.25, 46, RED)))

    def p_shape_2(self, t):
        self.show([], rt=.2)
        t.at("Send a slow, smooth wave", FadeIn(self.wave((-6.2, .6), IN_, .9, 0, 3.7, 1.5)), FadeIn(self.block("L", (0, .6), EST, 2.4, 1.9, 70)), FadeIn(arrow2([-2.4, .6, 0], [-1.3, .6, 0], WHITE)))
        t.at("The same wave comes out", FadeIn(self.wave((2.5, .6), OUT_, .5, 60, 3.7, 1.5)), FadeIn(arrow2([1.3, .6, 0], [2.4, .6, 0], WHITE)))
        t.at("another height", FadeIn(T("other height,", 4.3, -1.0, 44, OUT_)))
        t.at("it comes a bit late", FadeIn(T("a bit late", 4.3, -1.7, 44, OUT_)))

    def p_shape_3(self, t):
        self.show([], rt=.2)
        t.at("called S, the sensitivity", FadeIn(tex(r"S = \frac{1}{1 + L}", size=130, color=RED).move_to([-2.8, .6, 0])), FadeIn(T("what's left", 3.4, 1.4, 48, RED)), FadeIn(T("of the error", 3.4, .7, 48, RED)))
        t.at("If L is large", FadeIn(T("L large: S small", 3.4, -.7, 48, GREEN)))

    def p_shape_4(self, t):
        self.show([], rt=.2)
        t.at("If L is one hundred", FadeIn(tex(r"L = 100", size=110, color=EST).move_to([-3.9, 1.0, 0])))
        t.at("about one percent", FadeIn(tex(r"S = \frac{1}{101} \approx 1\,\%", size=96, color=RED).move_to([3.0, 1.0, 0])))
        t.at("as large as you can", FadeIn(T("L large everywhere?", 0, -1.4, 56, EST)))

    def p_shape_5(self, t):
        self.show([], rt=.2)
        t.at("That's T", FadeIn(tex(r"T = \frac{L}{1 + L}", size=116, color=OUT_).move_to([-3.7, .6, 0])))
        t.at("T is almost one", FadeIn(tex(r"L = 100:\ \ T \approx 0.99", size=68).move_to([3.3, 1.4, 0])))
        t.at("follows the target", FadeIn(T("follows the target", 3.3, .1, 46, GREEN)))
        t.at("every wrong number", FadeIn(T("and the noise", 3.3, -.8, 46, RED)))

    def p_shape_6(self, t):
        self.show([], rt=.2)
        t.at("Add S and T", FadeIn(tex(r"S + T = \frac{1}{1+L} + \frac{L}{1+L} = 1", size=100).move_to([0, .9, 0])))
        t.at("a way out", FadeIn(T("A way out?", 0, -1.3, 60, EST)))

    def p_shape_7(self, t):
        self.show([], rt=.2)
        t.at("are slow", FadeIn(self.wave((-6.0, .9), GREEN, .8, 0, 5.0, 1)), FadeIn(T("slow: follow it", -3.5, -.6, 48, GREEN)))
        t.at("The noise is fast", FadeIn(self.wave((1.0, .9), RED, .35, 0, 5.0, 14, 5)), FadeIn(T("fast: ignore it", 3.5, -.6, 48, RED)))
        t.at("L large for slow", FadeIn(T("L large", -3.5, -1.7, 52, EST)))
        t.at("small for fast ones", FadeIn(T("L small", 3.5, -1.7, 52, EST)))

    def p_shape_8(self, t):
        g, P, c = self.ld()
        self.show([FadeIn(g)], rt=.4)
        t.at("you get a slope", FadeIn(c[0]), FadeIn(T("L", 0, 0, 54, EST).move_to(P(-1.0, 1.75))))
        t.at("called loop shaping", FadeIn(T("loop shaping", 4.4, 1.9, 48, EST)))
        x = np.log10(WGC)
        t.at("the gain crossover", FadeIn(Dot(P(x, 0), radius=.17, color=WHITE)), FadeIn(T("gain", 4.4, .8, 42)), FadeIn(T("crossover", 4.4, .2, 42)))
        t.at("To the left of it", FadeIn(self.zone(P, -2.3, x, -2.4, 2.2, GREEN, .2)), FadeIn(T("works", 0, 0, 40, GREEN).move_to(P(-1.5, -1.6))))
        t.at("has given up", FadeIn(self.zone(P, x, 1.3, -2.4, 2.2, RED, .2)), FadeIn(T("gives up", 4.4, -1.4, 40, RED)))

    def p_shape_9(self, t):
        g, P, c = self.ld()
        self.show([FadeIn(g)], rt=.4)
        t.at("S is what's left", FadeIn(c[1]), FadeIn(T("S: error left", 4.5, 1.7, 40, RED)))
        t.at("T is what follows", FadeIn(c[2]), FadeIn(T("T: follows", 4.5, .9, 40, OUT_)))
        t.at("they're always one", FadeIn(tex("S + T = 1", size=66).move_to([4.5, -.1, 0])))
        t.at("So make L large", FadeIn(c[0]), FadeIn(T("L: high, then low", 4.5, -1.3, 38, EST)))

    # ============================================================ 6 - minus
    def p_minus_1(self, t):
        self.show([FadeIn(self.shower((-3.8, 0), HOT))], rt=.4)
        t.at("the answer came late", FadeIn(T("the answer came late", 2.6, 1.4, 48, EST)))
        t.at("look at the height", FadeIn(T("height", 2.6, .1, 50)))
        t.at("the delay, too", FadeIn(T("+ delay", 2.6, -.9, 50, RED)))

    def p_minus_2(self, t):
        a = self.wave((-5.6, 1.1), IN_, .8, 0, 8.4, 2)
        self.show([FadeIn(a), FadeIn(Line([-5.6, 1.1, 0], [2.8, 1.1, 0], color=GREY_B, stroke_width=3))], rt=.4)
        t.at("three hundred and sixty", FadeIn(self.span([-4.55, 2.2], [-.35, 2.2], WHITE)), FadeIn(T("one wave: 360°", 4.7, 1.9, 36)))
        t.at("half a wave late", FadeIn(self.wave((-5.6, -1.3), OUT_, .8, 180, 8.4, 2)), FadeIn(Line([-5.6, -1.3, 0], [2.8, -1.3, 0], color=GREY_B, stroke_width=3)), FadeIn(T("late by 180°", 4.7, -.9, 40, OUT_)))
        t.at("up becomes down", FadeIn(T("up is down", 4.7, -1.7, 44, RED)))

    def p_minus_3(self, t):
        self.show([FadeIn(tex("-", size=220, color=RED).move_to([-3.6, .9, 0])), FadeIn(T("minus", -3.6, 1.8, 46, RED))], rt=.2)
        t.at("It turns the wave", FadeIn(T("turns it around", -3.6, -.3, 46)))
        t.at("half a wave late", FadeIn(T("180°", 3.6, .9, 80, OUT_)), FadeIn(T("late", 3.6, 1.8, 46, OUT_)), FadeIn(T("turns it around", 3.6, -.3, 46)))
        t.at("turns it around again", FadeIn(T("Both together?", 0, -1.9, 56, EST)))

    def p_minus_4(self, t):
        self.show([FadeIn(self.wave((-5.8, 1.5), IN_, .6, 0, 5.2, 2)), FadeIn(T("sent", -3.2, 2.45, 38, IN_))], rt=.4)
        t.at("exactly as you sent it", FadeIn(self.wave((.6, 1.5), OUT_, .6, 0, 5.2, 2)), FadeIn(T("comes back", 3.2, 2.45, 38, OUT_)))
        t.at("it makes the error larger", FadeIn(T("the correction pushes the wrong way", 0, .1, 46, RED)))
        t.at("round and round forever", FadeIn(self.wave((-5.8, -1.6), RED, .7, 0, 11.6, 5)))

    def p_minus_5(self, t):
        g, P = self.nyq()
        self.show([FadeIn(g)], rt=.4)
        t.at("one single point", FadeIn(d := self.dot1(P)))
        t.at("That's minus one", FadeIn(tex("L = -1", size=96, color=RED).move_to([4.0, 1.5, 0])))
        t.at("you divide by zero", FadeIn(tex(r"\frac{1}{1 + L} = \frac{1}{0}", size=92, color=RED).move_to([4.0, -.7, 0])))
        assert len(d) == 2

    def p_minus_6(self, t):
        g, P = self.nyq()
        c = self.ny(P)
        self.show([FadeIn(g)], rt=.4)
        w0 = 1.7
        t.at("a height and an angle", FadeIn(Line(P(0), P(Lj(w0)), color=IN_, stroke_width=6)), FadeIn(Dot(P(Lj(w0)), radius=.14, color=IN_)))
        t.at("the dots make a curve", Create(c), rt=1.6)
        t.at("called the Nyquist plot", FadeIn(T("Nyquist plot", 4.1, 1.6, 52, EST)))
        t.at("to minus one", FadeIn(self.dot1(P)), FadeIn(T("How close to −1?", 4.1, 0, 44, RED)))

    def base(self, k=1.0, circle=False):
        g, P = self.nyq(circle=circle)
        return g, P, VGroup(self.ny(P, k), self.dot1(P))

    def p_minus_7(self, t):
        g, P, c = self.base()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("crosses the axis", FadeIn(Dot(P(-1 / GM), radius=.15, color=GREEN)))
        t.at("about a quarter", FadeIn(tex(r"|L| \approx \tfrac14", size=80, color=GREEN).move_to([4.2, 1.6, 0])))
        t.at("four times stronger", FadeIn(arrow2(P(-1 / GM) + .3 * DOWN, P(-1) + .3 * DOWN, GREEN, sw=9)))
        t.at("the gain margin", FadeIn(T("gain margin", 4.2, .1, 48, GREEN)), FadeIn(T(f"{GM:.1f}", 4.2, -.8, 64, GREEN)))

    def pmarc(self, P, k=1.0, color=IN_):
        w = margins(k)[3]
        a = np.angle(Lj(w, k)) % TAU
        r = np.linalg.norm(P(1) - P(0))
        return VGroup(Line(P(0), P(Lj(w, k)), color=color, stroke_width=6), Arc(radius=.62 * r, start_angle=PI, angle=a - PI, arc_center=P(0), color=color, stroke_width=9), Dot(P(Lj(w, k)), radius=.15, color=color))

    def p_minus_8(self, t):
        g, P, c = self.base()
        u = np.linspace(PI * .82, PI * 1.62, 80)
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("the height is exactly one", FadeIn(VMobject(color=GREY_B, stroke_width=5).set_points_as_corners([P(np.exp(1j * a)) for a in u])), FadeIn(self.pmarc(P)[2]))
        t.at("fifty four degrees left", FadeIn(self.pmarc(P)[:2]), FadeIn(T(f"{PM:.0f}°", 4.2, .9, 72, IN_)))
        t.at("the phase margin", FadeIn(T("phase margin", 4.2, -.2, 48, IN_)))

    def p_minus_9(self, t):
        g, P, c = self.base()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("doubles the gain", FadeIn(T("2 × gain", 4.2, 1.2, 56, IN_)))
        t.at("What happens to the picture", FadeIn(T("the picture?", 4.2, -.1, 50, EST)))

    def p_minus_10(self, t):
        g, P, c = self.base()
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("Every dot moves away", c[0].animate.set_stroke(opacity=.35), FadeIn(self.ny(P, 2, RED)))
        t.at("The gain margin goes", FadeIn(T(f"{GM:.1f} → {GM2:.1f}", 4.2, 1.7, 52, GREEN)))
        t.at("only twenty five", FadeIn(T(f"{PM:.0f}° → {PM2:.0f}°", 4.2, .8, 52, IN_)))
        t.at("the hotel shower", FadeIn(T("the hotel shower", 4.2, -.6, 42, RED)))

    def p_minus_11(self, t):
        self.show([FadeIn(T("How much is enough?", 0, 2.1, 50, EST))], rt=.4)
        t.at("A phase margin between", FadeIn(T("phase margin", -3.4, .9, 48, IN_)), FadeIn(T("30° to 60°", -3.4, -.1, 60, IN_)))
        t.at("a gain margin between", FadeIn(T("gain margin", 3.4, .9, 48, GREEN)), FadeIn(T("2 to 5", 3.4, -.1, 60, GREEN)))
        t.at("These are reserves", FadeIn(T("reserves for what the model doesn't know", 0, -1.8, 42)))

    def p_minus_12(self, t):
        g, P, c = self.base()
        self.show([FadeIn(g)], rt=.4)
        t.at("that's minus one", FadeIn(c[1]))
        t.at("how far your loop", FadeIn(c[0]), FadeIn(T("margin =", 4.2, .8, 50, GREEN)), FadeIn(T("distance to −1", 4.2, 0, 46, GREEN)))

    # ============================================================ 7 - near
    def p_near_1(self, t):
        self.show([FadeIn(T("gain margin", -3.4, 1.4, 50, GREEN)), FadeIn(T("phase margin", 3.4, 1.4, 50, IN_))], rt=.4)
        t.at("If both of them are good", FadeIn(T("✓", -3.4, .3, 70, GREEN)), FadeIn(T("✓", 3.4, .3, 70, GREEN)))
        t.at("are you safe", FadeIn(T("Safe?", 0, -1.4, 70, EST)))

    def ring(self, o=(-5.8, -2.3), w=6.8, h=4.2, tmax=80):
        """The step response of the closed loop of Example 10.8, from its poles."""
        num = .38 * np.array([1, .1, .55])
        den = np.polyadd(np.polymul(np.polymul([1, 0], [1, 1]), [1, .06, .5]), num)
        p = np.roots(den)
        assert (p.real < 0).all()
        x = np.linspace(0, tmax, 900)
        y = 1 + sum(np.polyval(num, q) / (q * np.polyval(np.polyder(den), q)) * np.exp(q * x) for q in p).real
        assert abs(y[0]) < 1e-9
        g, P = self.graph((0, tmax), (0, 1.5), (1,), xname="time", o=o, w=w, h=h)
        return g, P, self.curve(P, x, y, RED, 5)

    def p_near_2(self, t):
        g, P, c = self.ring()
        self.show([FadeIn(g)], rt=.4)
        t.at("seventy degrees", FadeIn(T("phase margin 70°", 4.2, 1.7, 42, IN_)))
        t.at("never crosses the axis", FadeIn(T("gain margin: no limit", 4.35, .9, 34, GREEN)))
        t.at("give this system a step", FadeIn(c))
        t.at("it rings", FadeIn(T("it rings", 4.2, -.7, 56, RED)))

    def tr(self):
        g, P = self.nyq((-1.6, .9), 2.6, (-1.55, .5), (-1.4, .4))
        c = self.ny(P, 1, EST, trap, (-1.55, -1.4), 7)
        return g, P, c

    def p_near_3(self, t):
        g, P, c = self.tr()
        l = trap(WW)
        i = abs(1 + l).argmin()
        self.show([FadeIn(g), FadeIn(c), FadeIn(self.dot1(P))], rt=.4)
        w = margins(1, trap)[3]
        t.at("Where we measure", FadeIn(Dot(P(trap(w)), radius=.14, color=IN_)))
        t.at("it makes a small loop", FadeIn(Line(P(-1), P(l[i]), color=RED, stroke_width=8)), FadeIn(T("but close here", 4.0, .4, 46, RED)))
        t.at("you scratch it", FadeIn(T("check everywhere", 4.0, -.8, 42, GREEN)))

    def p_near_4(self, t):
        g, P, c = self.base()
        l = Lj(WW)
        i = abs(1 + l).argmin()
        d = abs(1 + l[i])
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("the shortest distance", FadeIn(Circle(d * 2.25, color=RED, stroke_width=5).move_to(P(-1))), FadeIn(Line(P(-1), P(l[i]), color=RED, stroke_width=8)))
        t.at("one plus L", FadeIn(tex(r"\text{distance} = |1 + L|", size=54, color=RED).move_to([4.25, 1.6, 0])))
        t.at("S is one divided", FadeIn(tex(r"S = \frac{1}{1+L}", size=80).move_to([4.2, .1, 0])))
        t.at("S has its peak", FadeIn(T("closest = S peak", 4.2, -1.4, 42, GREEN)))

    def p_near_5(self, t):
        self.show([], rt=.2)
        t.at("called M s", FadeIn(tex(r"M_s = \max |S|", size=100, color=RED).move_to([-3.1, 1.3, 0])))
        t.at("Keep it below two", FadeIn(tex(r"M_s < 2", size=100, color=GREEN).move_to([3.6, 1.3, 0])))
        t.at("The gain margin is", FadeIn(T("gain margin ≥ 2", -3.1, -.7, 46, GREEN)))
        t.at("the phase margin is", FadeIn(T("phase margin ≥ 29°", 3.2, -.7, 46, IN_)))

    def p_near_6(self, t):
        g, P = self.graph((-1.5, 1.5), (0, 2.1), (1,), xname="", o=(-5.6, -2.1), w=7.4, h=4.2)
        x = np.linspace(-1.5, 1.5, 300)
        y = abs(1 / (1 + Lj(10 ** x)))
        g.add(DashedLine(P(-1.5, 1), P(1.5, 1), color=GREY_B, stroke_width=4), txt("slow", 36, GREY_B).move_to(P(-1.2, 0) + .35 * DOWN), txt("fast", 36, GREY_B).move_to(P(1.2, 0) + .35 * DOWN))
        k = y > 1
        self.show([FadeIn(g), FadeIn(self.curve(P, x, y, RED, 8)), FadeIn(T("S", 0, 0, 54, RED).move_to(P(-.95, .7)))], rt=.4)
        t.at("twice as large", FadeIn(T("above 1:", 4.6, 1.5, 46, RED)), FadeIn(T("worse than", 4.6, .8, 42)), FadeIn(T("no control", 4.6, .2, 42)))
        t.at("a zone like this", FadeIn(self.area(P, x[k], np.ones(k.sum()), y[k], RED, .5)))

    def p_near_7(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Two margins measure", "two margins: two places", WHITE), ("The sensitivity peak", "peak of S: everywhere", RED), ("one divided by", tex(r"M_s = \frac{1}{\text{shortest distance to } -1}", size=66, color=RED), RED)], 0, 1.7, 1.5, 52)

    # ============================================================ 8 - steps
    def stairs(self, n=8, tmax=8.0, o=(-5.6, -2.0), w=8.2, h=3.9, mode="hold", f=None):
        f = f or (lambda x: 1.3 + np.sin(TAU * x / 8))
        g, P = self.chart(o, w, h, (0, tmax), (0, 2.6))
        x = np.linspace(0, tmax, 200)
        g.add(self.curve(P, x, f(x), REF, 7))
        k = np.linspace(0, tmax, n + 1)
        return g, P, f, k

    def p_steps_1(self, t):
        g, P, f, k = self.stairs(10)
        self.show([FadeIn(g[:2])], rt=.4)
        t.at("without a break", FadeIn(g[2]))
        t.at("it reads the sensor", *[FadeIn(Dot(P(a, f(a)), radius=.12, color=IN_)) for a in k[:-1]])
        q = VMobject(color=IN_, stroke_width=8).set_points_as_corners(sum([[P(a, f(a)), P(b, f(a))] for a, b in zip(k[:-1], k[1:])], []))
        t.at("the push stays as it was", FadeIn(q), FadeIn(T("steps", 4.6, .8, 54, IN_)))

    def stripes(self, mode, o, w=3.6, h=2.6, n=5):
        def f(x):
            return .5 + .3 * x + .5 * np.sin(1.1 * x)
        g, P = self.chart(o, w, h, (0, 5), (0, 2.4))
        k = np.linspace(0, 5, n + 1)
        for a, b in zip(k[:-1], k[1:]):
            ya, yb = {"f": (f(a), f(a)), "b": (f(b), f(b)), "t": (f(a), f(b))}[mode]
            g.add(Polygon(P(a, 0), P(b, 0), P(b, yb), P(a, ya), color=IN_, stroke_width=3, fill_color=IN_, fill_opacity=.4))
        x = np.linspace(0, 5, 100)
        g.add(self.curve(P, x, f(x), REF, 7))
        g.audit_ok = True
        return g

    def p_steps_2(self, t):
        g, P, f, k = self.stairs(6)
        self.show([FadeIn(g)], rt=.4)
        s = VGroup(*[Rectangle(width=8.2 / 6, height=P(0, f(a))[1] - P(0, 0)[1], color=IN_, stroke_width=3, fill_color=IN_, fill_opacity=.4).move_to(P(a, 0), aligned_edge=DL) for a in k[:-1]])
        t.at("cut it into stripes", FadeIn(s))
        t.at("how high is each stripe", FadeIn(T("how high?", 4.7, .8, 48, EST)))

    def p_steps_3(self, t):
        self.show([], rt=.2)
        for cue, m, x, a, b in (("at the beginning", "f", -6.2, "forward Euler", "start"), ("the height at the end", "b", -2.0, "backward Euler", "end"), ("a straight line between", "t", 2.2, "Tustin", "line")):
            t.at(cue, FadeIn(self.stripes(m, (x, -.9))), FadeIn(T(a, x + 1.8, -1.45, 38, IN_)), FadeIn(T(b, x + 1.8, 2.2, 38)))

    def p_steps_4(self, t):
        self.show([*[FadeIn(self.stripes(m, (x, -.6), 3.6, 2.4, 10)) for m, x in (("f", -6.2), ("b", -2.0), ("t", 2.2))]], rt=.4)
        t.at("why should you care", FadeIn(T("Does it matter?", 0, -2.0, 56, EST)))

    def blow(self, n, o=(-5.6, -2.3), w=6.0, h=4.4):
        g, P = self.graph((0, 5), (-10, 18), (0,), xname="", o=o, w=w, h=h)
        k = np.arange(n + 1)
        return g, P, VMobject(color=RED, stroke_width=7).set_points_as_corners([P(a, (-2.0) ** a) for a in k]), VGroup(*[Dot(P(a, (-2.0) ** a), radius=.13, color=RED) for a in k])

    def p_steps_5(self, t):
        self.show([], rt=.2)
        t.at("a pole at minus thirty", FadeIn(tex(r"s = -30", size=96, color=GREEN).move_to([-3.4, 1.5, 0])), FadeIn(T("stable", -3.4, .5, 46, GREEN)))
        t.at("a step of one tenth", FadeIn(T("step 0.1 s", 3.4, 1.5, 54, IN_)))
        t.at("one, minus thirty", FadeIn(tex(r"z = 1 - 30 \cdot 0.1 = -2", size=100, color=RED).move_to([0, -1.2, 0])))

    def p_steps_6(self, t):
        d, Q = self.disc((-4.0, -.1), 1.05, reach=1.3)
        self.show([FadeIn(d), FadeIn(Line(Q(-2.35), Q(-1.3), color=GREY_B, stroke_width=4))], rt=.4)
        t.at("Minus two is outside", FadeIn(self.x_(Q(-2), RED)), FadeIn(tex("-2", size=58, color=RED).move_to(Q(-2) + .5 * UP)))
        g, P, c, k = self.blow(4, (-.6, -2.3), 5.6, 4.4)
        t.at("twice as large", FadeIn(g), Create(c), FadeIn(k), rt=1.5)
        t.at("your program explodes", FadeIn(T("the program explodes", 3.0, 2.3, 42, RED)))

    def p_steps_7(self, t):
        self.show([], rt=.2)
        a, P = self.smap_((-3.7, -.2), 1.25, (-1.7, .8), 1.4, names=False)
        t.at("The whole left side", FadeIn(a), FadeIn(T("stable", -4.75, -2.35, 40, GREEN)))
        b, Q = self.disc((.9, -.2), 1.3, False, reach=1.25)
        t.at("into a small disc", FadeIn(b), FadeIn(Circle(.65, stroke_width=0, fill_color=GREEN, fill_opacity=.6).move_to(Q(.5))), FadeIn(T("backward", .9, -2.35, 40, IN_)))
        c, R = self.disc((4.9, -.2), 1.3, reach=1.25)
        t.at("Tustin fills the circle", FadeIn(c), FadeIn(Circle(1.3, stroke_width=0, fill_color=GREEN, fill_opacity=.45).move_to(R(0))), FadeIn(T("Tustin", 4.9, -2.35, 40, IN_)))

    def p_steps_8(self, t):
        g, P = self.graph((0, 1), (0, 1), (), xname="", yname="frequency in steps", o=(-5.4, -2.1), w=6.4, h=4.0)
        x = np.linspace(0, 1, 100)
        g.add(txt("true frequency", 34, GREY_B).move_to(P(.62, 0) + .35 * DOWN))
        self.show([FadeIn(g), FadeIn(DashedLine(P(0, 0), P(1, 1), color=GREY_B, stroke_width=5))], rt=.4)
        t.at("It bends the frequencies", FadeIn(self.curve(P, x, 2 / np.pi * np.arctan(np.pi / 2 * x), IN_, 8)))
        t.at("Slow waves are fine", FadeIn(T("slow: fine", 4.0, 1.4, 46, GREEN)))
        t.at("in the wrong place", FadeIn(T("fast: wrong place", 4.0, .5, 46, RED)))
        t.at("called pre-warping", FadeIn(T("pre-warping", 4.0, -1.0, 50, EST)))

    def p_steps_9(self, t):
        self.show([], rt=.2)
        q = [P_ for P_ in ([-6.0, -.8], [-4.8, -.8], [-4.8, .6], [-3.6, .6], [-3.6, 1.4], [-2.4, 1.4], [-2.4, .2], [-1.2, .2])]
        t.at("Our push stays constant", FadeIn(VMobject(color=IN_, stroke_width=9).set_points_as_corners([pic(a) for a in q])), FadeIn(T("push u", -3.6, 2.1, 42, IN_)))
        t.at("the exponential of", FadeIn(tex(r"A_d = e^{A T}", size=110).move_to([2.9, .8, 0])))
        t.at("the zero order hold", FadeIn(T("zero-order hold: exact", 0, -2.0, 50, GREEN)))

    def p_steps_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Forward Euler", "forward Euler: can explode", RED), ("Backward Euler", "backward Euler, Tustin: stay stable", GREEN), ("an exact answer", "constant push: exact", SLOW)], 0, 1.3, 1.3, 50)

    # ============================================================ 9 - price
    def p_price_1(self, t):
        g, P, f, k = self.stairs(8)
        q = VMobject(color=IN_, stroke_width=8).set_points_as_corners(sum([[P(a, f(a)), P(b, f(a))] for a, b in zip(k[:-1], k[1:])], []))
        self.show([FadeIn(g), FadeIn(q)], rt=.4)
        t.at("always a bit old", FadeIn(T("always a bit old", 4.8, 1.2, 36, IN_)))
        t.at("costs phase margin", FadeIn(T("costs phase", 4.85, -.1, 40, RED)), FadeIn(T("margin", 4.85, -.7, 40, RED)))

    def jet(self, at, deg=6.0, k=1.0):
        g = VGroup(Ellipse(width=5.0, height=.75, stroke_width=0, fill_color=WHITE, fill_opacity=1), Polygon([-2.4, .1, 0], [-1.75, .2, 0], [-2.2, 1.15, 0], [-2.65, 1.15, 0], stroke_width=0, fill_color="#7fc4ff", fill_opacity=1),
                   Polygon([.5, -.1, 0], [-.4, -.1, 0], [-1.3, -.75, 0], [-.9, -.75, 0], stroke_width=0, fill_color=GREY_B, fill_opacity=1), *[RoundedRectangle(width=.75, height=.26, corner_radius=.12, stroke_width=0, fill_color=GREY_C, fill_opacity=1).move_to([x, -.62, 0]) for x in (.25, -.65)],
                   *[Dot([x, .1, 0], radius=.06, color="#335") for x in np.linspace(-1.4, 1.6, 9)])
        g.scale(k, about_point=ORIGIN).rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def p_price_2(self, t):
        self.show([], rt=.2)
        t.at("a jet with four engines", FadeIn(self.jet((-3.0, .4))))
        t.at("an analog machine", FadeIn(T("analog autopilot", 3.6, 1.2, 48)))
        t.at("replace it by a computer", FadeIn(T("→ computer?", 3.6, .1, 52, IN_)))

    def p_price_3(self, t):
        self.show([], rt=.2)
        t.at("one hundred rounds", FadeIn(T("100 per second: almost the same", 0, 2.0, 46, GREEN)))
        t.at("with ten rounds", FadeIn(T("10 per second:", 0, .9, 46, RED)))
        t.at("the phase margin went", FadeIn(T("phase margin", -3.4, -.3, 44, IN_)), FadeIn(T("27° → 21°", -3.4, -1.3, 58, IN_)))
        t.at("the overshoot went", FadeIn(T("overshoot", 3.4, -.3, 44, RED)), FadeIn(T("27 % → 41 %", 3.4, -1.3, 58, RED)))

    def p_price_4(self, t):
        self.show([], rt=.2)
        t.at("how much phase margin", FadeIn(self.card(["1 · phase margin", "you can lose"], (-3.6, .5, 0), 5.0, 40, IN_)))
        t.at("the speed of your computer", FadeIn(self.card(["2 · speed of", "the computer"], (3.6, .5, 0), 5.0, 40, GREEN)), FadeIn(arrow2([-.8, .5, 0], [.8, .5, 0], WHITE)))

    def p_price_5(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Put in the steps", "+ the steps", IN_), ("the time that the computer", "+ the time to think", IN_), ("measure the margins again", "= measure the margins again", GREEN)], 0, 1.4, 1.25, 52)

    def p_price_6(self, t):
        self.show([], rt=.2)
        self.rows(t, [("A computer always", "a computer answers a bit late", IN_), ("That costs phase", "that costs phase margin", RED), ("So check the margins", "check with steps and delays inside", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.loop(y=1.0))], rt=.4)
        t.at("P does it for now", *[FadeIn(T(s, x, -2.3, 48, c)) for s, x, c in (("P: now", -4, PC_), ("I: past", 0, IC_), ("D: future", 4, DC_))])

    def p_recap_2(self, t):
        self.show([], rt=.2)
        self.rows(t, [("D makes noise louder", "D and noise: filter", DC_), ("D kicks when", "D and the kick: only y", DC_), ("I keeps adding", "I at the limit: stop it", IC_)], 0, 1.4, 1.25, 52)

    def p_recap_3(self, t):
        g, P, c = self.ld((-6.1, -2.1), 5.2, 4.0)
        self.show([FadeIn(g)], rt=.4)
        t.at("L is large for", FadeIn(c[0]))
        m, Q = self.nyq((4.4, .9), 1.7, (-1.75, .7), (-1.6, .45))
        t.at("stay away from minus one", FadeIn(m), FadeIn(self.ny(Q)), FadeIn(self.dot1(Q, .13)))
        t.at("take the peak of S", FadeIn(tex(r"M_s", size=76, color=RED).move_to([5.6, -1.6, 0])))

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("you write your own PID", FadeIn(self.card(["your notebook:", "PID, steps, margins"], (-3.3, .6, 0), 5.6, 44, GREEN)))
        t.at("in a hotel", FadeIn(self.tap((3.6, .4), 15, 1.3)))
        t.at("and wait", FadeIn(T("a little, and wait", 3.6, -1.8, 44, EST)))

    def p_recap_5(self, t):
        self.show([FadeIn(VGroup(self.hand((-4.0, -1.9), .95), self.broom((-4.0, -1.9), 6, .95)))], rt=.4)
        t.at("the broom has an angle", FadeIn(T("angle, speed, hand", 2.6, 1.4, 48, STATE_)))
        t.at("a PID for each", FadeIn(T("a PID for each?", 2.6, .2, 48, IN_)))
        t.at("all states at once", FadeIn(T("next: all states at once", 2.6, -1.4, 46, GREEN)))
