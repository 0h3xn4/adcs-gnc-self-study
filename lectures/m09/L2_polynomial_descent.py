"""m09.L2 - Landing with polynomials: the pictures.

The words are in L2_polynomial_descent.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here and asserted.

Examiner rule: the two numbers of the law (D3) and the command of Apollo's law (D4) are neither shown nor in this file. The
plan is solved here as a least-squares problem on 2000 short pushes. The push curves carry no numbers, neither at the start
nor at the end. No exercise with a hover time, no closed form for the delta-v of a straight line that changes its sign
(drills). The case isn't the one of the notebook, and the notebook's experiment (an engine that isn't quite right) is only
announced.
Sources: L2_polynomial_descent.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

D = PI / 180
PUSH, SPEED, PULL, BEST, UPC, SIDE = MEAS, "#7fc4ff", "#ff6b6b", GREEN, "#ff9e64", "#c792ea"
MOON_ = "#8a93a6"
ZM, ZV = SIDE, UPC

# the example lander above the flat Moon: (to the side, up)
G = np.array([0.0, -1.62])
R0, V0, TF = np.array([2000.0, 1500.0]), np.array([-60.0, -40.0]), 60.0


def misses(r, v, T):
    """What is missing in the place and in the speed after T seconds without the engine (target: at rest in the origin)."""
    return -(r + v * T + .5 * G * T ** 2), -(v + G * T)


def plan(T, r=R0, v=V0, N=2000):
    """The push with the smallest sum of squares: N short pushes that repair both misses."""
    dt = T / N
    tm = (np.arange(N) + .5) * dt
    zem, zev = misses(r, v, T)
    M = np.vstack([np.full(N, dt), dt * (T - tm)])
    return tm, M.T @ np.linalg.solve(M @ M.T, np.vstack([zev, zem])), dt


def fly(A, dt, r=R0, v=V0, kick=None):
    """The way (n+1, 2) and the last speed under the short pushes A. kick: (step, change of the speed)."""
    r, v = r.copy(), v.copy()
    out = [r.copy()]
    for k, a in enumerate(A):
        if kick and k == kick[0]:
            v = v + kick[1]
        w = a + G
        r, v = r + v * dt + .5 * w * dt ** 2, v + w * dt
        out.append(r.copy())
    return np.array(out), v


ZEM, ZEV = misses(R0, V0, TF)
assert [f"{q:.0f}" for q in (*ZEM, *ZEV)] == ["1600", "3816", "60", "137"]
assert f"{(-40 + np.sqrt(1600 + 2 * 1.62 * 1500)) / 1.62:.0f}" == "25" and f"{.5 * 1.62 * 3600:.0f}" == "2916"
COAST = np.array([R0 + V0 * q + .5 * G * q ** 2 for q in np.linspace(0, TF, 121)])

TM, AP, DT = plan(TF)
WAY, VEND = fly(AP, DT)
assert np.abs(WAY[-1]).max() < 1e-5 and np.abs(VEND).max() < 1e-6 and WAY[:, 1].min() > -1e-3
assert np.abs(np.diff(AP, 2, axis=0)).max() < 1e-9                      # a straight line comes out by itself
LEAN = np.degrees(np.arctan2(AP[-1, 0], AP[-1, 1]))
assert f"{LEAN:.0f}" == "26"

# the two little plans
for _a, _s, _q in (((1, 5, 3), 9, 35), ((2, 3, 4), 9, 29)):
    assert sum(_a) == _s and sum(x * x for x in _a) == _q and 2 * _a[0] + _a[1] == 7

# the push of 5 m/s after 20 s: the plan played back, and the law asked again every tenth of a second
KICK = np.array([5.0, 0.0])
BLIND, VBLIND = fly(AP, DT, kick=(int(20 / DT + .5), KICK))
assert f"{BLIND[-1, 0]:.0f}" == "200" and abs(BLIND[-1, 1]) < .01 and f"{VBLIND[0]:.0f}" == "5"


def again(kick, h=.1):
    r, v, way, cmd = R0.copy(), V0.copy(), [R0.copy()], []
    for k in range(int(round(TF / h))):
        if kick is not None and k == int(round(20 / h)):
            v = v + kick
        _, A, _ = plan(TF - k * h, r, v, 200)
        a = 1.5 * A[0] - .5 * A[1]
        cmd.append(a)
        r, v = r + v * h + .5 * (a + G) * h * h, v + (a + G) * h
        way.append(r.copy())
    return np.array(way), np.array(cmd), v


SAME, CSAME, _ = again(None)
assert np.abs(CSAME - np.array([np.interp(np.arange(600) * .1, TM, AP[:, j]) for j in (0, 1)]).T)[:-2].max() < .03
SEES, CSEES, VSEES = again(KICK)
assert np.abs(SEES[-1]).max() < 1e-2 and np.abs(VSEES).max() < .1

# with a wish for the last push: straight up, 1.2 times gravity. A parabola through five conditions, found numerically
_B = np.vstack([np.ones_like(TM), TM, TM ** 2])
_c = np.linalg.solve(np.vstack([_B.sum(1) * DT, (_B * (TF - TM)).sum(1) * DT, [1, TF, TF ** 2]]), np.vstack([ZEV, ZEM, -1.2 * G]))
AQ = _B.T @ _c
WAYQ, VQ = fly(AQ, DT)
assert np.abs(WAYQ[-1]).max() < 1e-5 and np.abs(VQ).max() < 1e-6 and abs(np.degrees(np.arctan2(AQ[-1, 0], AQ[-1, 1]))) < .1
size_ = lambda A: np.linalg.norm(A, axis=1)  # noqa: E731
DV60, DVQ = size_(AP).sum() * DT, size_(AQ).sum() * DT
assert f"{DV60:.0f}" == "150" and f"{DVQ:.0f}" == "153"

# the price for each flight time
TS = np.arange(27, 111, .5)
COST, PEAK = np.array([(size_(A).mean() * q, size_(A).max()) for q in TS for A in [plan(q, N=600)[1]]]).T
_30, _90 = plan(30)[1], plan(90)[1]
assert f"{size_(_30).mean() * 30:.0f}" == "166" and f"{size_(_90).mean() * 90:.0f}" == "197" and f"{size_(_30).max():.0f}" == "13" and f"{size_(_30).max() / 1.62:.0f}" == "8"
BESTT = TS[COST.argmin()]
assert 42 <= BESTT <= 44 and f"{COST.min():.0f}" == "130" and 5.7 < size_(plan(43)[1]).max() < 6
CAN = TS[np.nonzero(PEAK <= 5)[0][0]]
assert CAN == 47 and f"{size_(plan(47)[1]).mean() * 47:.0f}" == "133" and (PEAK[TS >= 47] <= 5).all() and (PEAK[TS < 47] > 5).all()

# Apollo, in metres
assert f"{7515 * .3048 / 1000:.1f}" == "2.3" and f"{145 * .3048:.0f}" == "44" and f"{4.5 * 1.852:.1f}" == "8.3" and f"{3 * .3048:.1f}" == "0.9" and f"{410 * .3048:.0f}" == "125"


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


K0, O0 = .00235, np.array([-4.9, -1.95, 0])          # the big map: units per metre, the target
K1, O1 = .00082, np.array([-3.6, .7, 0])             # the small map, with room below the ground


def W(p, o=O0, k=K0):
    return o + k * np.array([p[0], p[1], 0])


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def land_(self, y=-2.2, x0=-6.5, x1=6.5, holes=True):
        g = VGroup(Line([x0, y, 0], [x1, y, 0], color=MOON_, stroke_width=9))
        if holes:
            for x in np.arange(x0 + 1.1, x1 - .6, 2.3):
                g.add(Arc(.34, 200 * D, 140 * D, color=MOON_, stroke_width=5, arc_center=[x, y - .08, 0]))
        return ok(g)

    def vec(self, a, deg, L, color, sw=9):
        a = pic(a)
        return ok(arrow2(a, a + L * np.array([np.cos(deg * D), np.sin(deg * D), 0]), color, sw=sw, tip=.27))

    def lm(self, at, lean=0.0, k=1.0, fire=0.0, window=False):
        """The lander. lean: degrees from upright, to the right. fire: length of the flame."""
        a = VGroup()
        if fire > .02:
            a.add(Polygon([-.24, -.42, 0], [.24, -.42, 0], [0, -.42 - fire, 0], stroke_width=0, fill_color=PUSH, fill_opacity=.95))
        a.add(Polygon([-.6, .1, 0], [-.45, .75, 0], [.45, .75, 0], [.6, .1, 0], color=WHITE, fill_color="#c9ced8", fill_opacity=1, stroke_width=3), Rectangle(width=.24, height=.24, color=WHITE, fill_color=EST if window else "#223", fill_opacity=1, stroke_width=2).move_to([-.3, .46, 0]),
              Rectangle(width=1.5, height=.5, color=WHITE, fill_color="#c89b3c", fill_opacity=1, stroke_width=3).move_to([0, -.17, 0]), Line([-.7, -.3, 0], [-1.1, -.95, 0], color=WHITE, stroke_width=5), Line([.7, -.3, 0], [1.1, -.95, 0], color=WHITE, stroke_width=5))
        return ok(a.scale(k, about_point=ORIGIN).rotate(-lean * D, about_point=ORIGIN).shift(pic(at)))

    def goal_(self, p, r=.2):
        return ok(self.x_(np.asarray(p, float), EST, r))

    def way(self, Y, color=BEST, sw=7, o=O0, k=K0, a=1.0):
        n = max(2, int(a * (len(Y) - 1)) + 1)
        return ok(VMobject(color=color, stroke_width=sw).set_points_as_corners([W(p, o, k) for p in Y[:n:max(1, len(Y) // 150)]] + [W(Y[n - 1], o, k)]))

    def flyer(self, Y, A, color=BEST, size=.42, o=O0, k=K0):
        """The lander on its way, its engine as strong and as tilted as calculated."""
        def f(a):
            i = min(len(A) - 1, int(a * len(A)))
            p = W(Y[min(len(Y) - 1, i + (a >= 1))], o, k) + [0, .4, 0]
            return ok(VGroup(self.way(Y, color, 7, o, k, a), self.lm(p, np.degrees(np.arctan2(*A[i])), size, .45 * np.linalg.norm(A[i]))))
        return f

    def world_(self, start=True):
        g = VGroup(Line(O0 + [-1.4, 0, 0], O0 + [6.6, 0, 0], color=MOON_, stroke_width=9), self.goal_(O0))
        if start:
            g.add(self.lm(W(R0), 40, .5))
        return ok(g)

    def pushes(self, A, o=(-5.9, -2.0), w=6.0, h=3.9, top=3.4):
        """The two curves of the push over the time. No numbers on the upright axis."""
        g, P = self.graph((0, 62), (-.4, top), (), xname="time", yname="push", o=o, w=w, h=h)
        i = np.linspace(0, len(A) - 1, 80).astype(int)
        return g, P, ok(self.curve(P, TM[i], A[i, 0], SPEED, 8)), ok(self.curve(P, TM[i], A[i, 1], PUSH, 8))

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        t.at("still in the air", FadeIn(self.lm((3.4, 1.1), 62, 1.1, .9)))
        t.at("two kilometres high", FadeIn(ok(arrow2([3.4, -2.0, 0], [3.4, .2, 0], UPC, sw=7, tip=.24))), FadeIn(T("2.3 km", 4.75, -1.0, 48, UPC)))
        t.at("eight kilometres away", FadeIn(self.goal_((-5.2, -2.1, 0))), FadeIn(ok(arrow2([2.8, -1.6, 0], [-4.8, -1.6, 0], WHITE, sw=6, tip=.24))), FadeIn(T("8.3 km", -1.2, -1.0, 48)))
        t.at("forty four metres", FadeIn(self.vec((5.4, 2.1), -90, 1.6, SPEED, 11)), FadeIn(ok(T("44 m/s", 5.4, 2.4, 40, SPEED))))

    def p_open_2(self, t):
        self.show([FadeIn(ok(RoundedRectangle(width=3.4, height=2.2, corner_radius=.2, color=GREY_B, fill_color="#14141c", fill_opacity=1, stroke_width=5).move_to([0, .2, 0]))), FadeIn(ok(T("computer", 0, .2, 46)))], rt=.4)
        t.at("where it is and how fast", FadeIn(T("place, speed", -4.6, .8, 44, SPEED)), FadeIn(self.vec((-3.0, .2), 0, 1.1, SPEED)))
        t.at("How strong should", FadeIn(self.vec((1.9, .2), 0, 1.1, PUSH)), FadeIn(T("how strong?", 4.8, .8, 46, PUSH)))
        t.at("in which direction", FadeIn(T("which direction?", 4.7, -.4, 36, PUSH)))

    def bike(self, at, k=1.0, color=EST):
        g = VGroup(Circle(.42, color=WHITE, stroke_width=6).move_to([-.75, -.4, 0]), Circle(.42, color=WHITE, stroke_width=6).move_to([.75, -.4, 0]))
        for a, b in (((-.75, -.4), (-.3, .3)), ((-.3, .3), (.5, .3)), ((.5, .3), (0, -.4)), ((0, -.4), (-.3, .3)), ((0, -.4), (-.75, -.4)), ((.75, -.4), (.45, .6)), ((.45, .6), (.75, .65)), ((-.45, .42), (-.15, .42))):
            g.add(Line([*a, 0], [*b, 0], color=color, stroke_width=7))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def road(self, light=True):
        g = VGroup(Line([-6.5, -1.95, 0], [6.5, -1.95, 0], color=GREY_B, stroke_width=8), Line([3.2, -1.95, 0], [3.2, -2.5, 0], color=WHITE, stroke_width=12))
        if light:
            g.add(Line([4.4, -1.95, 0], [4.4, .4, 0], color=GREY_B, stroke_width=8), RoundedRectangle(width=.7, height=1.5, corner_radius=.12, color=WHITE, fill_color="#14141c", fill_opacity=1, stroke_width=4).move_to([4.4, 1.1, 0]), Dot([4.4, 1.55, 0], radius=.2, color=RED), Dot([4.4, .7, 0], radius=.2, color=GREY_D))
        return ok(g)

    def p_open_3(self, t):
        self.show([FadeIn(self.road())], rt=.3)
        b = self.bike((-4.8, -.95), 1.2)
        t.at("You ride your bike", FadeIn(b))
        t.at("stop exactly at the line", b.animate(rate_func=lambda a: 1 - (1 - a) ** 2).shift([6.6, 0, 0]), rt=2.2)
        t.at("What do you have", FadeIn(T("what has to be right?", -2.6, 1.3, 52, EST)))

    def p_open_4(self, t):
        self.show([FadeIn(self.road(False))], rt=.1)
        t.at("The place, and the speed", FadeIn(T("the place", -3.6, 1.7, 52, BEST)), FadeIn(T("the speed", .4, 1.7, 52, SPEED)))
        t.at("you stand still before", FadeIn(self.bike((-3.8, -.95), 1.1)), FadeIn(T("too early", -3.8, .4, 42)))
        t.at("you're at the line", FadeIn(self.bike((2.2, -.95), 1.1)), FadeIn(self.vec((3.5, -.8), 0, 1.9, SPEED, 11)), FadeIn(T("too late", 2.6, .4, 42, RED)))

    def p_open_5(self, t):
        self.show([FadeIn(self.land_()), FadeIn(self.lm((0, .3), 0, 1.2, .8))], rt=.3)
        t.at("moves in all directions", *[FadeIn(self.vec(np.array([0, .3]) + 1.5 * np.array([np.cos(q * D), np.sin(q * D)]), q, .9, SPEED)) for q in (0, 55, 125, 180)])
        t.at("gravity pulls all the time", FadeIn(self.vec((-4.6, 1.2), -90, 2.0, PULL, 12)), FadeIn(T("gravity", -4.6, 1.7, 44, PULL)))
        t.at("you fall", FadeIn(T("engine off: you fall", 4.2, -1.3, 36, RED)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        self.rows(t, [("The place, the speed", "place, speed, time", EST), ("fits in one line", "the answer: one line", BEST)], 0, .9, 1.6, 68)

    def p_open_7(self, t):
        self.show([], rt=.1)
        t.at("half of the acceleration", FadeIn(tex(r"\tfrac12\, a\, t^2", size=120).move_to([-3.2, .5, 0])), FadeIn(T("how a thing falls", -3.2, -1.0, 44)))
        t.at("delta v, the measure", FadeIn(tex(r"\Delta v", size=120, color=PUSH).move_to([3.2, .5, 0])), FadeIn(T("the fuel (Module 8)", 3.2, -1.0, 44, PUSH)))

    def p_open_8(self, t):
        self.goals(t, ["The miss without the engine", "The push with the least effort", "What Apollo changed", "How long the landing should take"],
                   ["how much you'd miss the target", "the push that corrects", "what Apollo changed", "how to choose the time"], "After this lecture", 46, .5)

    # ============================================================ 1 - model
    def p_model_1(self, t):
        self.show([FadeIn(ok(Line(O0 + [-1.4, 0, 0], O0 + [6.6, 0, 0], color=MOON_, stroke_width=9)))], rt=.3)
        t.at("The landing place", FadeIn(self.goal_(O0)), FadeIn(ok(T("(0, 0)", -4.9, -2.55, 42, EST))))
        t.at("goes to the side", FadeIn(ok(arrow2(O0, O0 + [3.0, 0, 0], SPEED, sw=9, tip=.28))), FadeIn(ok(T("side", -1.4, -1.5, 44, SPEED))))
        t.at("one goes up", FadeIn(ok(arrow2(O0, O0 + [0, 3.0, 0], UPC, sw=9, tip=.28))), FadeIn(T("up", -4.3, 1.0, 44, UPC)))
        t.at("In three dimensions", FadeIn(T("a third axis:", 3.8, .8, 44, GREY_A)), FadeIn(T("the same again", 3.8, .1, 44, GREY_A)))

    def p_model_2(self, t):
        self.show([FadeIn(self.land_(holes=False))], rt=.3)
        t.at("the same strength", *[FadeIn(self.vec((x, 1.4), -90, 1.8, PULL)) for x in (-5.6, -4.2, -2.8, -1.4)])
        v = MathTex(r"\mathbf g", "=", r"\begin{bmatrix} 0 \\ -1.62 \end{bmatrix}", font_size=92).move_to([3.0, .5, 0])
        v[0].set_color(PULL)
        t.at("as a vector, g", FadeIn(v[:2]))
        t.at("it's zero", FadeIn(v[2]))
        t.at("metres per second squared", FadeIn(T("m/s²", 3.9, -1.0, 42, GREY_A)))

    def p_model_3(self, t):
        self.show([FadeIn(self.lm((-3.6, 0), 25, 1.6, 1.1))], rt=.4)
        t.at("we call it a", FadeIn(self.vec((-3.2, 1.0), 65, 1.7, PUSH, 12)), FadeIn(tex(r"\mathbf a", size=120, color=PUSH).move_to([-1.7, 1.9, 0])))
        t.at("divided by the mass", FadeIn(tex(r"\mathbf a = \frac{\text{thrust}}{\text{mass}}", size=92, color=PUSH).move_to([3.4, .5, 0])))
        t.at("how strong it is", FadeIn(T("strength and direction", 3.4, -1.3, 40)))

    def p_model_4(self, t):
        self.show([FadeIn(T("acceleration", 0, 1.6, 72))], rt=.3)
        t.at("the engine alone", FadeIn(self.lm((-3.6, -.6), 0, .9, .8)), FadeIn(self.vec((-2.3, -1.1), 90, 1.6, PUSH, 12)))
        t.at("the engine and gravity", FadeIn(self.lm((2.4, -.6), 0, .9, .8)), FadeIn(self.vec((3.7, -.5), 90, 1.6, PUSH, 12)), FadeIn(self.vec((4.4, -.5), -90, 1.2, PULL, 12)), FadeIn(T("or", -.5, -.4, 60, EST)))

    def p_model_5(self, t):
        f = MathTex(r"\ddot{\mathbf r}", "=", r"\mathbf a", "+", r"\mathbf g", font_size=130).move_to([-2.6, .9, 0])
        f[2].set_color(PUSH), f[4].set_color(PULL)
        self.show([], rt=.1)
        t.at("only the push of the engine", FadeIn(f[2]))
        t.at("The push, plus gravity", FadeIn(f[:2]), FadeIn(f[3:]))
        t.at("hangs still", FadeIn(self.land_(-2.4, 1.6, 6.4, False)), FadeIn(self.lm((4.0, .2), 0, 1.0, .75)), FadeIn(self.vec((5.6, .2), 90, 1.4, PUSH, 12)), FadeIn(self.vec((5.6, .2), -90, 1.4, PULL, 12)))
        t.at("this sum is zero", FadeIn(T("hanging still: a = −g", -2.6, -1.2, 48)))

    def p_model_6(self, t):
        self.show([], rt=.1)
        t.at("which acceleration we want", FadeIn(self.block("which a?", (-4.3, .3), PUSH, 3.2, 1.5, 50)))
        t.at("multiply it by the mass", FadeIn(self.vec((-2.6, .3), 0, 1.0, WHITE)), FadeIn(self.block("times m", (0, .3), WHITE, 3.0, 1.5, 50)))
        t.at("that's the thrust", FadeIn(self.vec((1.6, .3), 0, 1.0, WHITE)), FadeIn(self.block("thrust", (4.3, .3), BEST, 3.2, 1.5, 50)))

    def clock(self, at, share, R=1.5):
        c = pic(at)
        return ok(VGroup(Circle(R, color=WHITE, fill_color="#14141c", fill_opacity=1, stroke_width=6).move_to(c), Sector(radius=R * .9, angle=share * TAU, start_angle=PI / 2 - share * TAU + 1e-3, color=EST, fill_opacity=.75, stroke_width=0, arc_center=c)))

    def p_model_7(self, t):
        c = self.clock((-3.4, -.1), 1.0, 1.9)
        self.show([FadeIn(c)], rt=.3)
        t.at("Time to go", FadeIn(tex(r"t_{go}", size=130, color=EST).move_to([2.6, 1.0, 0])))
        t.at("it counts down to zero", self.go(c, lambda a: self.clock((-3.4, -.1), 1 - .85 * a, 1.9)), FadeIn(T("60, 59, 58 … 0", 2.6, -.8, 54)), rt=2.5)

    def p_model_8(self, t):
        self.show([FadeIn(self.world_())], rt=.3)
        q = W(R0)
        t.at("two kilometres to the side", FadeIn(ok(arrow2(O0 + [4.7, .35, 0], O0 + [.3, .35, 0], WHITE, sw=6, tip=.24))), FadeIn(ok(T("2000 m", -2.4, -1.15, 40))))
        t.at("one and a half", FadeIn(ok(arrow2([q[0], q[1] - .5, 0], [q[0], O0[1] + .1, 0], WHITE, sw=6, tip=.24))), FadeIn(ok(T("1500 m", .95, -.4, 40))))
        t.at("with sixty metres per second", FadeIn(self.vec(q + [-.55, 0, 0], 180, 1.8, SPEED)), FadeIn(ok(T("60 m/s", -2.1, 2.05, 40, SPEED))))
        t.at("it sinks with forty", FadeIn(self.vec(q + [-.45, -.3, 0], -90, 1.2, SPEED)), FadeIn(ok(T("40 m/s", -1.75, .55, 38, SPEED))))
        t.at("sixty seconds", FadeIn(T("time: 60 s", 4.4, .9, 52, EST)), nth=1)

    def p_model_9(self, t):
        self.show([FadeIn(self.world_())], rt=.3)
        t.at("be at zero, zero", FadeIn(T("place: (0, 0)", 4.2, 1.3, 46, EST)))
        t.at("with a speed of zero", FadeIn(T("speed: (0, 0)", 4.2, .5, 46, SPEED)))
        t.at("We're looking for the push", FadeIn(tex(r"\mathbf a(t)\ ?", size=110, color=PUSH).move_to([4.2, -.7, 0])))

    # ============================================================ 2 - miss
    def deep(self, part=1.0):
        """The small map with the fall below the ground."""
        g = VGroup(Line(O1 + [-2.5, 0, 0], O1 + [3.1, 0, 0], color=MOON_, stroke_width=9), self.goal_(O1, .16), self.lm(W(R0, O1, K1), 40, .33))
        return ok(g), ok(self.way(COAST, GREY_A, 6, O1, K1, part)), W(COAST[-1], O1, K1)

    def p_miss_1(self, t):
        self.show([FadeIn(self.world_())], rt=.3)
        t.at("nothing at all", FadeIn(T("engine off", 4.2, 1.2, 56, RED)))
        t.at("where will we be", FadeIn(T("where after 60 s?", 4.0, .2, 46, EST)))

    def p_miss_2(self, t):
        g, c, e = self.deep()
        self.show([FadeIn(g)], rt=.3)
        t.at("a stone that somebody", FadeIn(self.way(COAST, GREY_A, 6, O1, K1, .35)))
        t.at("three thousand six hundred metres", FadeIn(self.mono("60 · 60 = 3600 m", 3.1, 1.6, 44)))
        t.at("only two thousand", FadeIn(self.mono("we have 2000 m", 3.1, .8, 44, EST)))
        t.at("sixteen hundred metres too far", FadeIn(self.mono("1600 m too far", 3.1, -.4, 48, RED)), FadeIn(ok(arrow2(O1 + [0, .3, 0], O1 + [-1600 * K1, .3, 0], RED, sw=7, tip=.2))))

    def p_miss_3(self, t):
        g, c, e = self.deep()
        self.show([FadeIn(g)], rt=.3)
        t.at("two thousand four hundred", FadeIn(self.mono("40 · 60 = 2400 m", 3.1, 1.5, 44)))
        t.at("half of one point six", Create(c), FadeIn(self.mono("½ · 1.62 · 60 · 60", 3.1, .3, 44, PULL)), rt=2)
        t.at("two thousand nine hundred metres", FadeIn(self.mono("= 2916 m", 3.1, -.5, 44, PULL)))

    def p_miss_4(self, t):
        g, c, e = self.deep()
        self.show([FadeIn(g), FadeIn(c), FadeIn(ok(Dot(e, radius=.14, color=GREY_A)))], rt=.3)
        t.at("three thousand eight hundred metres", FadeIn(ok(arrow2([e[0], O1[1] - .1, 0], [e[0], e[1] + .2, 0], RED, sw=7, tip=.24))), FadeIn(ok(T("3816 m", e[0] - .85, -1.0, 34, RED))))
        t.at("twenty five seconds", FadeIn(ok(self.x_(W(R0 + V0 * 24.9 + .5 * G * 24.9 ** 2, O1, K1), RED, .2))), FadeIn(T("really: ground after 25 s", 3.3, 1.4, 40, GREY_A)))
        t.at("how much is missing", FadeIn(T("what is missing?", 3.3, -.6, 50, EST)))

    def zemq(self, k=88):
        f = MathTex(r"\mathbf{ZEM}", "=", r"\mathbf r_f", "-", r"\big(", r"\mathbf r", "+", r"\mathbf v\,t_{go}", "+", r"\tfrac12\,\mathbf g\,t_{go}^2", r"\big)", font_size=k)
        f[0].set_color(ZM), f[2].set_color(EST), f[7].set_color(SPEED), f[9].set_color(PULL)
        return f

    def zevq(self, k=88):
        f = MathTex(r"\mathbf{ZEV}", "=", r"\mathbf v_f", "-", r"\big(", r"\mathbf v", "+", r"\mathbf g\,t_{go}", r"\big)", font_size=k)
        f[0].set_color(ZV), f[2].set_color(EST), f[5].set_color(SPEED), f[7].set_color(PULL)
        return f

    def p_miss_5(self, t):
        g, c, e = self.deep()
        self.show([FadeIn(g), FadeIn(c), FadeIn(ok(Dot(e, radius=.14, color=GREY_A)))], rt=.3)
        t.at("to the point where we want", FadeIn(ok(arrow2(e, O1 + [-.06, -.15, 0], ZM, sw=12, tip=.32))))
        t.at("the zero effort miss", FadeIn(T("zero-effort miss", 3.2, 1.2, 52, ZM)))
        t.at("we didn't do anything", FadeIn(T("engine off", 3.2, .2, 44, GREY_A)))
        t.at("The short name", FadeIn(tex(r"\mathbf{ZEM}", size=130, color=ZM).move_to([3.2, -1.2, 0])))

    def p_miss_6(self, t):
        f = self.zemq(84).move_to([0, 1.1, 0])
        self.show([FadeIn(f[:2])], rt=.3)
        t.at("The target, minus", FadeIn(f[2:5]), FadeIn(f[10]))
        t.at("the place where we are", FadeIn(f[5]))
        t.at("plus the speed", FadeIn(f[6:8]))
        t.at("half of gravity", FadeIn(f[8:10]))
        t.at("plus sixteen hundred", FadeIn(tex(r"\mathbf{ZEM} = \begin{bmatrix} +1600 \\ +3816 \end{bmatrix}\ \text{m}", size=88, color=ZM).move_to([0, -1.2, 0])))

    def p_miss_7(self, t):
        f = self.zevq(84).move_to([0, 1.1, 0])
        self.show([], rt=.1)
        t.at("the zero effort velocity", FadeIn(f[:2]))
        t.at("the speed that we want", FadeIn(f[2:5]), FadeIn(f[8]))
        t.at("the speed that we have", FadeIn(f[5]))
        t.at("minus gravity times", FadeIn(f[6:8]))
        t.at("plus sixty to the side", FadeIn(tex(r"\mathbf{ZEV} = \begin{bmatrix} +60 \\ +137 \end{bmatrix}\ \text{m/s}", size=88, color=ZV).move_to([0, -1.2, 0])))

    def both(self, k=72):
        return VGroup(self.zemq(k).move_to([-.6, 1.3, 0]), self.zevq(k).move_to([-.6, -.1, 0]))

    def p_miss_8(self, t):
        b = self.both()
        self.show([FadeIn(b)], rt=.3)
        t.at("Do we have to add", FadeIn(tex(r"+\ \mathbf g\ ?", size=120, color=PULL).move_to([0, -1.9, 0])))

    def p_miss_9(self, t):
        b = self.both()
        self.show([FadeIn(b)], rt=.2)
        t.at("Gravity is already inside", FadeIn(ok(SurroundingRectangle(b[0][9], color=PULL, buff=.14, stroke_width=6))), FadeIn(ok(SurroundingRectangle(b[1][7], color=PULL, buff=.14, stroke_width=6))))
        t.at("the pure push", FadeIn(T("so it's the pure push of the engine", 0, -1.6, 48, PUSH)))
        t.at("count it twice", FadeIn(T("+ g again = counted twice", 0, -2.5, 42, RED)))

    def dog(self, at, k=1.0):
        g = VGroup(Ellipse(width=1.3, height=.6, stroke_width=0, fill_color="#b07b4a", fill_opacity=1), Circle(.27, stroke_width=0, fill_color="#b07b4a", fill_opacity=1).move_to([.75, .35, 0]), Polygon([.62, .55, 0], [.5, .15, 0], [.72, .3, 0], stroke_width=0, fill_color="#7a5230", fill_opacity=1))
        for x in (-.45, -.25, .3, .5):
            g.add(Line([x, -.2, 0], [x + .12 * np.sign(x), -.65, 0], color="#b07b4a", stroke_width=9))
        g.add(Line([-.6, .1, 0], [-1.0, .5, 0], color="#b07b4a", stroke_width=9))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_miss_10(self, t):
        self.show([FadeIn(ok(Line([-6.5, -2.0, 0], [6.5, -2.0, 0], color=GROUND, stroke_width=8)))], rt=.3)
        d = self.dog((-1.9, -1.2), 1.1)
        t.at("throwing a ball for a dog", FadeIn(d), FadeIn(ok(Dot([-5.6, -.6, 0], radius=.16, color=EST))))
        t.at("where it will be", FadeIn(ok(DashedVMobject(ArcBetweenPoints([-5.6, -.6, 0], [4.0, -1.5, 0], angle=-1.4, color=EST, stroke_width=6), 26))), d.animate.shift([5.0, 0, 0]), rt=2)
        t.at("where it will be wrong", FadeIn(T("not wrong now: wrong at the end", 0, 2.2, 46, ZM)))

    def p_miss_11(self, t):
        self.show([], rt=.1)
        t.at("ZEM is the miss", FadeIn(tex(r"\mathbf{ZEM}", size=120, color=ZM).move_to([-3.4, .9, 0])), FadeIn(T("miss in the place", -3.4, -.3, 46, ZM)))
        t.at("ZEV is the miss", FadeIn(tex(r"\mathbf{ZEV}", size=120, color=ZV).move_to([3.4, .9, 0])), FadeIn(T("miss in the speed", 3.4, -.3, 46, ZV)))
        t.at("gravity is already inside", FadeIn(T("gravity is inside both", 0, -1.9, 50, PULL)))

    # ============================================================ 3 - push
    def fakes(self):
        """Other ways to the same target in the same time: the plan plus a wave that changes neither place nor speed at the end."""
        out = []
        s = TM / TF
        for c in ((5, 1), (-1.7, -.5), (2.6, -.9), (-3.2, .9)):
            w = np.cos(TAU * s) - 0 * s
            w = w - np.polyval(np.polyfit(TM, w, 1), TM)
            Y, v = fly(AP + np.outer(w, .62 * np.array(c)), DT)
            assert np.abs(Y[-1]).max() < 1e-4 and np.abs(v).max() < 1e-6
            out.append(Y)
        return out

    def p_push_1(self, t):
        self.show([FadeIn(self.world_())], rt=.3)
        a = np.array([4.0, .4])
        t.at("You could push hard", *[FadeIn(ok(self.bar(a[0] - 1.0 + .5 * i, a[1], h, PUSH, w=.4))) for i, h in enumerate((1.3, .1, .1, .1, 1.3))])
        t.at("Or a bit all the time", *[FadeIn(ok(self.bar(a[0] - 1.0 + .5 * i, a[1] - 1.5, .55, PUSH, w=.4))) for i in range(5)])
        t.at("How many ways", FadeIn(T("how many ways?", 4.0, -2.4, 46, EST)))

    def p_push_2(self, t):
        self.show([FadeIn(self.world_())], rt=.1)
        Y = self.fakes()
        t.at("Infinitely many", *[Create(self.way(y, c, 6)) for y, c in zip(Y, (GREY_A, SPEED, UPC, SIDE))], FadeIn(self.way(WAY, BEST, 7)), rt=1.8)
        t.at("which one is the best", FadeIn(T("which is best?", 4.3, 1.0, 48, EST)))
        t.at("a price", FadeIn(T("a price for each", 4.3, .1, 38)))

    def p_push_3(self, t):
        f = MathTex(r"J", "=", r"\int_0^{t_f}", r"|\mathbf a(t)|", r"^2", r"\,dt", font_size=130).move_to([0, .6, 0])
        f[3].set_color(PUSH), f[4].set_color(EST)
        self.show([], rt=.1)
        t.at("the push at each moment", FadeIn(f[3]))
        t.at("we square it", FadeIn(f[4]))
        t.at("we add it up", FadeIn(f[:3]), FadeIn(f[5]))
        t.at("the control effort", FadeIn(T("effort: small is good", 0, -2.0, 54, BEST)))

    def three(self, x, a, color=PUSH, nums=True, y0=-1.7, k=.6):
        return VGroup(*[ok(self.bar(x + 1.15 * i, y0, k * q, color, None, str(q) if nums else None, .85, 44)) for i, q in enumerate(a)])

    def p_push_4(self, t):
        self.show([FadeIn(ok(Line([-6.0, -1.7, 0], [-2.0, -1.7, 0], color=GREY_B, stroke_width=5))), FadeIn(ok(Line([1.0, -1.7, 0], [5.0, -1.7, 0], color=GREY_B, stroke_width=5)))], rt=.3)
        a, b = self.three(-5.15, (1, 5, 3)), self.three(1.85, (2, 3, 4), BEST)
        t.at("pushes with one", FadeIn(a[0]), rt=.4)
        t.at("then with five", FadeIn(a[1]), rt=.4)
        t.at("then with three", FadeIn(a[2]), rt=.4)
        t.at("with two", FadeIn(b[0]), rt=.4)
        t.at("with three", FadeIn(b[1]), rt=.4, nth=2)
        t.at("with four", FadeIn(b[2]), rt=.4)
        t.at("Which one do you like", FadeIn(T("which one?", 0, 1.9, 52, EST)))

    def p_push_5(self, t):
        a, b = self.three(-5.15, (1, 5, 3), k=.5), self.three(1.85, (2, 3, 4), BEST, k=.5)
        self.show([FadeIn(a), FadeIn(b)], rt=.2)
        t.at("a sum of nine", FadeIn(T("sum 9", -4.0, 2.1, 44)), FadeIn(T("sum 9", 3.0, 2.1, 44)))
        t.at("that's thirty five", FadeIn(T("1 + 25 + 9 = 35", -4.0, -2.4, 46, RED)))
        t.at("only twenty nine", FadeIn(T("4 + 9 + 16 = 29", 3.0, -2.4, 46, BEST)))

    def p_push_6(self, t):
        self.show([], rt=.1)
        ln = lambda y: ok(Line([-5.4, y, 0], [4.6, y, 0], color=GREY_D, stroke_width=5))  # noqa: E731
        t.at("An early push", FadeIn(ln(.9)), FadeIn(ok(self.bar(-5.0, .9, 1.0, PUSH, w=.45))), FadeIn(self.vec((-4.6, 1.3), 0, 7.6, BEST, 11)), FadeIn(T("early: a long time to work", -.8, 1.85, 44, BEST)))
        t.at("than a late one", FadeIn(ln(-1.6)), FadeIn(ok(self.bar(2.2, -1.6, 1.0, PUSH, w=.45))), FadeIn(self.vec((2.6, -1.2), 0, 1.2, UPC, 11)), FadeIn(T("late: hardly any time", 1.4, -.25, 44, UPC)))

    def p_push_7(self, t):
        a, b = self.three(-5.15, (1, 5, 3), y0=-1.0, k=.5), self.three(1.85, (2, 3, 4), BEST, y0=-1.0, k=.5)
        w = VGroup(*[T(s, x + 1.15 * i, -1.45, 40, EST) for x in (-5.15, 1.85) for i, s in enumerate(("·2", "·1", "·0"))])
        self.show([FadeIn(a), FadeIn(b)], rt=.3)
        t.at("The first push has two", FadeIn(w[0]), FadeIn(w[3]), rt=.4)
        t.at("the second one has one", FadeIn(w[1]), FadeIn(w[4]), rt=.4)
        t.at("the third one has none", FadeIn(w[2]), FadeIn(w[5]), rt=.4)
        t.at("Two times one, plus five", FadeIn(T("2·1 + 5 = 7", -4.0, -2.4, 50)))
        t.at("Two times two, plus three", FadeIn(T("2·2 + 3 = 7", 3.0, -2.4, 50, BEST)))

    def p_push_8(self, t):
        x, y0, k = -1.6, -1.9, .72
        def f(a):
            return self.three(x, (1, 5, 3), PUSH, False, y0, k) if a == 0 else VGroup(*[ok(self.bar(x + 1.6 * i, y0, k * (q + a * d), interpolate_color(ManimColor(PUSH), ManimColor(BEST), a), w=1.1)) for i, (q, d) in enumerate(zip((1, 5, 3), (1, -2, 1)))])
        g = f(1e-6)
        self.show([FadeIn(g)], rt=.3)
        t.at("two away from the middle", FadeIn(T("−2", 0, 2.2, 56, RED)))
        t.at("one to each neighbour", self.go(g, f), FadeIn(T("+1", -1.6, .4, 56, BEST)), FadeIn(T("+1", 1.6, 1.7, 56, BEST)), rt=1.6)
        t.at("It's free", FadeIn(T("same place", 4.7, .5, 44)), FadeIn(T("same speed", 4.7, -.2, 44)), FadeIn(T("free", 4.7, -1.2, 60, BEST)))

    def p_push_9(self, t):
        h = (2.2, .9, 1.9, 2.9, 1.2, 1.7, 3.0, 1.1)
        self.show([FadeIn(VGroup(*[ok(self.bar(-3.5 + i, -1.9, q, PUSH, w=.75)) for i, q in enumerate(h)]))], rt=.3)
        t.at("What does a plan look like", FadeIn(T("when are we done?", 0, 2.0, 56, EST)))

    def p_push_10(self, t):
        a = self.three(-5.4, (2, 3, 4), BEST, y0=-1.7)
        self.show([FadeIn(a)], rt=.3)
        t.at("the average of its neighbours", FadeIn(ok(Line([-5.4, -.5, 0], [-3.1, .7, 0], color=EST, stroke_width=7))))
        h0 = np.array((2.6, .9, 1.9, 2.9, 1.0, 1.7, 3.1, 2.4))
        c = np.polyfit(range(8), h0, 1)
        h1 = np.polyval(c, range(8))
        f = lambda s: ok(VGroup(*[ok(self.bar(-.5 + .85 * i, -1.7, q, PUSH, w=.62)) for i, q in enumerate(h0 + s * (h1 - h0))]))  # noqa: E731
        g = f(0)
        t.at("every three moments", FadeIn(g))
        t.at("there's only one shape", self.go(g, f), rt=1.4)
        t.at("A straight line", FadeIn(ok(Line([-.8, -1.7 + np.polyval(c, -.35), 0], [5.8, -1.7 + np.polyval(c, 7.4), 0], color=EST, stroke_width=9))), FadeIn(T("a straight line", 2.5, 1.9, 56, EST)))

    def p_push_11(self, t):
        g, P = self.graph((0, 10), (0, 4), (), xname="time", yname="push", o=(-6.0, -2.1), w=6.6, h=3.9)
        self.show([FadeIn(g)], rt=.3)
        t.at("a straight line in time", Create(ok(Line(P(0, 1.0), P(9.5, 3.0), color=PUSH, stroke_width=9))), FadeIn(tex(r"\mathbf a(t) = \mathbf c_0 + \mathbf c_1 t", size=80, color=PUSH).move_to([3.9, 1.0, 0])))
        t.at("start high and end low", Create(ok(Line(P(0, 3.4), P(9.5, .7), color=SPEED, stroke_width=9))))
        t.at("it never bends", FadeIn(T("it never bends", 3.9, -.5, 48)))

    def p_push_12(self, t):
        self.show([], rt=.1)
        x = np.linspace(-1, 1, 30)
        for i, (cue, name, y, c) in enumerate((("the acceleration is a straight", "push: line", x, PUSH), ("the speed is a parabola", "speed: parabola", 1.4 * x ** 2 - .6, SPEED), ("the time to the power", "place: cubic", 1.9 * x ** 3 - .9 * x, BEST))):
            o = np.array([-4.4 + 4.4 * i, 1.0, 0])
            t.at(cue, FadeIn(ok(VMobject(color=c, stroke_width=9).set_points_as_corners([o + [1.3 * a, .8 * b, 0] for a, b in zip(x, y)]))), FadeIn(T(name, o[0], -.35, 40, c)))
        t.at("four numbers", FadeIn(tex(r"r(t) = c_0 + c_1 t + c_2 t^2 + c_3 t^3", size=60, color=BEST).move_to([-2.2, -1.4, 0])))
        t.at("four conditions", FadeIn(T("4 conditions", 4.4, -1.4, 46, EST)))
        t.at("exactly one solution", FadeIn(T("exactly one solution", 0, -2.5, 48)))

    def p_push_13(self, t):
        g, P, a, b = self.pushes(AP, w=4.6, h=3.6)
        self.show([FadeIn(g)], rt=.3)
        t.at("the push to the side", Create(a), FadeIn(ok(T("side", -2.2, -1.3, 40, SPEED))))
        t.at("the push up", Create(b), FadeIn(ok(T("up", -3.0, 1.4, 40, PUSH))))
        o, k = np.array([.8, -1.95, 0]), .00215
        w = ok(VGroup(Line(o + [-.9, 0, 0], o + [5.4, 0, 0], color=MOON_, stroke_width=9), self.goal_(o)))
        f = self.flyer(WAY, AP, o=o, k=k)
        m = f(0)
        t.at("the way that comes out", FadeIn(w), FadeIn(m))
        t.at("comes down along this way", self.go(m, f), rt=3)

    def p_push_14(self, t):
        g, P, a, b = self.pushes(AP, w=5.2, h=3.7)
        self.show([FadeIn(g)], rt=.2)
        t.at("changes like a straight line", Create(a), Create(b))
        t.at("two conditions now", FadeIn(T("now: place, speed", 3.5, .9, 46)))
        t.at("two conditions at the end", FadeIn(T("end: place, speed", 3.5, .1, 46)))
        t.at("fix it completely", FadeIn(T("4 for 4", 3.5, -1.3, 64, BEST)))

    # ============================================================ 4 - law
    def p_law_1(self, t):
        g, P, a, b = self.pushes(AP, w=6.6, h=3.9)
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.3)
        t.at("right now", FadeIn(ok(Line(P(0, -.3), P(0, 3.3), color=EST, stroke_width=9))), FadeIn(ok(Dot(P(0, AP[0, 0]), radius=.17, color=EST))), FadeIn(ok(Dot(P(0, AP[0, 1]), radius=.17, color=EST))), FadeIn(T("only this", 3.6, .9, 56, EST)))
        t.at("for a given miss", FadeIn(T("from ZEM and ZEV", 3.6, -.2, 44)))

    def p_law_2(self, t):
        self.show([FadeIn(self.goal_((4.6, 1.0, 0))), FadeIn(self.goal_((4.6, -1.3, 0)))], rt=.3)
        t.at("one hundred metres", *[FadeIn(ok(arrow2([-3.0, y, 0], [4.2, y, 0], ZM, sw=8, tip=.26))) for y in (1.0, -1.3)], FadeIn(T("100 m", .6, 1.7, 44, ZM)))
        t.at("ten seconds", FadeIn(T("10 s", -4.6, 1.0, 56)))
        t.at("only have five", FadeIn(T("5 s", -4.6, -1.3, 56, RED)))
        t.at("How much harder", FadeIn(T("how much harder?", .6, -.35, 46, EST)))

    def p_law_3(self, t):
        self.show([FadeIn(ok(Line([-6.0, -1.9, 0], [-.4, -1.9, 0], color=GREY_B, stroke_width=5)))], rt=.1)
        t.at("Twice as hard", FadeIn(ok(self.bar(-5.0, -1.9, .85, PUSH, None, "10 s", 1.1, 40))))
        t.at("four times", FadeIn(ok(self.bar(-2.4, -1.9, 3.4, RED, None, "5 s", 1.1, 40))))
        t.at("with the time squared", FadeIn(tex(r"\tfrac12\,a\,t^2", size=92, color=PUSH).move_to([3.2, 1.6, 0])))
        t.at("we divide by the time", FadeIn(tex(r"\frac{\mathbf{ZEM}}{t_{go}^2}", size=110, color=ZM).move_to([3.2, -.9, 0])))

    def p_law_4(self, t):
        self.show([FadeIn(ok(Line([-6.0, -1.9, 0], [-.4, -1.9, 0], color=GREY_B, stroke_width=5)))], rt=.1)
        t.at("Speed grows", FadeIn(tex(r"a\,t", size=92, color=PUSH).move_to([3.2, 1.6, 0])))
        t.at("Half the time, twice", FadeIn(ok(self.bar(-5.0, -1.9, 1.5, PUSH, None, "10 s", 1.1, 40))), FadeIn(ok(self.bar(-2.4, -1.9, 3.0, RED, None, "5 s", 1.1, 40))))
        t.at("divide by the time to go", FadeIn(tex(r"\frac{\mathbf{ZEV}}{t_{go}}", size=110, color=ZV).move_to([3.2, -.9, 0])))

    def lawq(self, k=118):
        f = MathTex(r"\mathbf a", "=", "k_1", r"{\mathbf{ZEM}", r"\over", r"t_{go}^2}", "+", "k_2", r"{\mathbf{ZEV}", r"\over", r"t_{go}}", font_size=k)
        f[0].set_color(PUSH), f[2].set_color(EST), f[3].set_color(ZM), f[7].set_color(EST), f[8].set_color(ZV)
        return f

    def p_law_5(self, t):
        f = self.lawq().move_to([0, .3, 0])
        self.show([], rt=.1)
        t.at("The push is a number", FadeIn(f[:3]))
        t.at("times ZEM", FadeIn(f[3]))
        t.at("the time to go squared", FadeIn(f[4:6]))
        t.at("Plus another number", FadeIn(f[6:8]))
        t.at("times ZEV", FadeIn(f[8]))
        t.at("divided by the time to go", FadeIn(f[9:]), nth=2)
        t.at("One line", FadeIn(T("that's the whole law", 0, -2.0, 52, BEST)))

    def p_law_6(self, t):
        f = self.lawq(92).move_to([0, 1.4, 0])
        self.show([FadeIn(f)], rt=.3)
        t.at("Metres, divided by seconds", FadeIn(tex(r"\frac{\text{m}}{\text{s}^2}", size=72, color=ZM).move_to([-1.0, -.95, 0])))
        t.at("Metres per second", FadeIn(tex(r"\frac{\text{m/s}}{\text{s}} = \frac{\text{m}}{\text{s}^2}", size=72, color=ZV).move_to([3.2, -.95, 0])))
        t.at("have no units", FadeIn(T("k₁ and k₂: two plain numbers", 0, -2.5, 48, EST)))

    def p_law_7(self, t):
        self.show([], rt=.1)
        t.at("derivation D three", FadeIn(self.card(["D3", "k₁ = ?     k₂ = ?"], (-3.2, .2, 0), 5.2, 56, EST)))
        t.at("The lander stands still", FadeIn(self.land_(-1.6, .8, 6.2, False)), FadeIn(self.lm((3.5, -.5), 0, 1.0)), FadeIn(self.goal_((3.5, -1.95, 0), .16)))
        t.at("gravity is switched off", FadeIn(T("g = 0", 3.5, 1.1, 54, PULL)))
        t.at("What should the law", FadeIn(T("a = ?", 3.5, 2.0, 60, PUSH)))

    def p_law_8(self, t):
        self.show([FadeIn(self.land_(-1.6, .8, 6.2, False)), FadeIn(self.lm((3.5, -.5), 0, 1.0))], rt=.1)
        t.at("has to be zero", FadeIn(T("a = 0", 3.5, 1.5, 64, PUSH)))
        t.at("ZEM is zero", FadeIn(tex(r"\mathbf{ZEM} = 0", size=92, color=ZM).move_to([-3.4, 1.0, 0])))
        t.at("ZEV is zero", FadeIn(tex(r"\mathbf{ZEV} = 0", size=92, color=ZV).move_to([-3.4, -.3, 0])))
        t.at("something is wrong", FadeIn(T("no push and no arrival?", -3.3, -1.7, 40, RED)))

    def p_law_9(self, t):
        f = self.lawq(110).move_to([0, .9, 0])
        self.show([FadeIn(f)], rt=.2)
        t.at("E guidance", FadeIn(T("E-guidance", 0, -1.2, 72, BEST)))
        t.at("nineteen sixty four", FadeIn(T("Cherry, 1964", 0, -2.2, 46, GREY_A)))

    def p_law_10(self, t):
        self.show([], rt=.1)
        t.at("the least effort", FadeIn(T("least effort", -3.2, .4, 64, BEST)))
        t.at("Is that the same", FadeIn(T("=", 0, .4, 90, EST)), FadeIn(T("?", 0, 1.5, 70, EST)))
        t.at("the least fuel", FadeIn(T("least fuel", 3.2, .4, 64, PUSH)))

    def p_law_11(self, t):
        a, b = self.three(-5.15, (1, 5, 3), y0=-1.2, k=.5), self.three(1.85, (2, 3, 4), BEST, y0=-1.2, k=.5)
        self.show([FadeIn(a), FadeIn(b)], rt=.4)
        t.at("The sum is nine", FadeIn(T("fuel: 9", -4.0, -1.8, 48, PUSH)), FadeIn(T("fuel: 9", 3.0, -1.8, 48, PUSH)))
        t.at("Only the square sees", FadeIn(T("effort: 35", -4.0, -2.6, 46, RED)), FadeIn(T("effort: 29", 3.0, -2.6, 46, BEST)))
        t.at("quite close", FadeIn(T("close to the least fuel", 0, 2.1, 46, GREY_A)))

    def p_law_12(self, t):
        f = self.lawq(120).move_to([0, .8, 0])
        self.show([], rt=.1)
        t.at("The push for right now", FadeIn(f[:2]))
        t.at("ZEM divided", FadeIn(f[2:6]))
        t.at("plus ZEV", FadeIn(f[6:]))
        t.at("the least effort", FadeIn(T("least effort, not least fuel", 0, -1.6, 52, BEST)))

    # ============================================================ 5 - fly
    def p_fly_1(self, t):
        self.show([], rt=.1)
        a = self.card(["calculate once", "play it back"], (-3.4, -.1, 0), 4.8, 48, SPEED)
        b = self.card(["calculate again", "at each moment"], (3.4, -.1, 0), 4.8, 48, BEST)
        t.at("at the start", FadeIn(a))
        t.at("That's the plan", FadeIn(T("the plan", -3.4, 1.7, 56, SPEED)))
        t.at("again at each moment", FadeIn(b), FadeIn(T("the law", 3.4, 1.7, 56, BEST)))

    def p_fly_2(self, t):
        w = self.world_(False)
        self.show([FadeIn(w), FadeIn(self.way(WAY, BEST))], rt=.3)
        i = 800
        t.at("exactly on the plan", FadeIn(self.lm(W(WAY[i]) + [0, .3, 0], np.degrees(np.arctan2(*AP[i])), .5, .6)))
        t.at("Do we get the same push", FadeIn(T("the same push?", 3.9, .7, 50, EST)))

    def p_fly_3(self, t):
        A, M, R = np.array([-4.8, 1.6, 0]), np.array([-1.0, .3, 0]), np.array([4.6, -1.9, 0])
        self.show([], rt=.1)
        t.at("from Berlin to Rome", *[FadeIn(ok(Dot(p, radius=.17, color=EST))) for p in (A, R)], FadeIn(T("Berlin", -4.8, 2.2, 44)), FadeIn(T("Rome", 4.6, -2.5, 44)))
        t.at("it goes through Munich", Create(ok(Line(A, M, color=GREY_B, stroke_width=9))), Create(ok(Line(M, R, color=GREY_B, stroke_width=9))), FadeIn(ok(Dot(M, radius=.17, color=EST))), FadeIn(T("Munich", -.6, .95, 44)))
        t.at("the rest of your old way", FadeIn(ok(Line(M, R, color=BEST, stroke_width=13))), FadeIn(T("the same rest", 3.4, .3, 48, BEST)))

    def p_fly_4(self, t):
        g, P, a, b = self.pushes(AP, w=7.4, h=4.0)
        self.show([FadeIn(g), FadeIn(a), FadeIn(b)], rt=.3)
        t.at("both give the same push", FadeIn(ok(T("plan: lines", 4.4, 1.2, 46))))
        d = [ok(Dot(P(.1 * k, CSAME[k, j]), radius=.13, color=EST)) for k in range(0, 600, 60) for j in (0, 1)]
        t.at("The points are calculated", FadeIn(ok(T("law: points", 4.4, .4, 46, EST))), LaggedStart(*[FadeIn(m) for m in d], lag_ratio=.15), rt=2.5)
        t.at("In the notebook", FadeIn(T("your turn", 4.4, -1.0, 46, BEST)))

    def p_fly_5(self, t):
        self.show([FadeIn(self.world_(False)), FadeIn(self.way(WAY, GREY_D, 6))], rt=.3)
        i = int(20 / DT + .5)
        p = W(WAY[i])
        t.at("After twenty seconds", FadeIn(self.way(WAY, BEST, 8, a=1 / 3)), FadeIn(self.lm(p + [0, .3, 0], np.degrees(np.arctan2(*AP[i])), .5, .6)))
        t.at("five metres per second", FadeIn(self.vec(p + [.6, .4, 0], 0, 1.5, RED, 12)), FadeIn(ok(T("+5 m/s", .6, .9, 46, RED))))
        t.at("play back the plan", FadeIn(T("just the plan?", 3.9, -.4, 46, EST)))

    def p_fly_6(self, t):
        self.show([FadeIn(self.world_(False)), FadeIn(self.way(WAY, GREY_D, 6))], rt=.3)
        f = self.flyer(BLIND, AP, RED)
        m = f(1 / 3)
        t.at("carries this error along", FadeIn(m), self.go(m, lambda a: f(1 / 3 + a * 2 / 3)), rt=2.4)
        t.at("Five times forty", FadeIn(T("5 · 40 = 200 m", 3.6, 1.2, 52, RED)))
        t.at("it still slides", FadeIn(self.vec((-3.6, -1.6), 0, 1.4, RED, 11)), FadeIn(ok(T("5 m/s", -1.2, -1.45, 44, RED))))

    def p_fly_7(self, t):
        self.show([FadeIn(self.world_(False)), FadeIn(self.way(WAY, GREY_D, 6))], rt=.3)
        A = np.repeat(CSEES, 1, 0)
        f = self.flyer(SEES, A)
        m = f(1 / 3)
        t.at("a new ZEM", FadeIn(m), FadeIn(T("new ZEM, new ZEV", 3.6, 1.2, 46, ZM)))
        t.at("makes a new best way", self.go(m, lambda a: f(1 / 3 + a * 2 / 3)), rt=3)
        t.at("called explicit guidance", FadeIn(T("explicit guidance", 3.6, .1, 48, BEST)))

    def p_fly_8(self, t):
        f = self.lawq(76).move_to([-2.5, 1.0, 0])
        self.show([FadeIn(f)], rt=.2)
        t.at("the time to go", FadeIn(ok(SurroundingRectangle(f[5], color=RED, buff=.12, stroke_width=6))), rt=.5)
        t.at("sixty seconds to go", FadeIn(ok(self.bar(3.6, -1.9, .038, PUSH, "60 s", None, 1.1, 40))))
        t.at("once with six", FadeIn(T("6 s", 5.4, -2.32, 40, RED)))
        t.at("one hundred times larger", FadeIn(ok(self.bar(5.4, -1.9, 3.8, RED, None, None, 1.1))), FadeIn(T("10 times shorter", -2.6, -.9, 46)), FadeIn(T("100 times the push", -2.6, -1.8, 50, RED)))

    def p_fly_9(self, t):
        self.show([FadeIn(ok(Rectangle(width=2.0, height=1.3, color=EST, stroke_width=6).move_to([5.0, -1.4, 0])))], rt=.1)
        t.at("parking a car", FadeIn(self.car(-5.6, 1.6)), FadeIn(self.car(2.4, .2)))
        t.at("a small turn is enough", Create(ok(CubicBezier([-5.0, 1.6, 0], [-1.6, 1.6, 0], [1.0, -1.4, 0], [4.0, -1.5, 0], color=BEST, stroke_width=8))), FadeIn(T("early: a small turn", -3.8, -1.2, 42, BEST)))
        t.at("in the last metre", Create(ok(CubicBezier([2.9, .2, 0], [4.4, .2, 0], [2.6, -1.2, 0], [4.2, -1.2, 0], color=RED, stroke_width=8))), FadeIn(T("late: like crazy", 4.2, 1.2, 42, RED)))
        t.at("if the sensor is wrong", FadeIn(T("a wrong sensor: the engine jumps", 0, -2.8, 40, GREY_A)))

    def p_fly_10(self, t):
        g, P = self.graph((0, 60), (0, 10), (), xname="time", yname="push for 1 m of miss", o=(-5.9, -2.0), w=7.2, h=3.9)
        x = np.linspace(0, 57.4, 200)
        self.show([FadeIn(g)], rt=.3)
        t.at("We divide by zero", Create(ok(self.curve(P, x, 65 / (60 - x) ** 2, RED, 9))), FadeIn(tex(r"\frac{1}{t_{go}^2} \to \infty", size=92, color=RED).move_to([4.2, .7, 0])))
        t.at("goes crazy", FadeIn(T("at the landing!", 4.2, -1.2, 48, EST)))

    def p_fly_11(self, t):
        self.show([FadeIn(self.land_(-2.2, -6.4, 1.6))], rt=.1)
        t.at("ten seconds were left", FadeIn(T("10 s to go", 4.0, 1.6, 54, EST)))
        m = self.lm((-2.6, 1.2), 0, 1.0, .6)
        t.at("a simpler rule", FadeIn(m), FadeIn(T("hold the speed", 4.0, .6, 48, BEST)))
        t.at("three feet per second", FadeIn(self.vec((-.9, 1.4), -90, 1.6, SPEED, 11)), FadeIn(T("0.9 m/s down", 4.0, -.6, 48, SPEED)), m.animate(rate_func=linear).shift([0, -1.4, 0]), rt=3)

    def p_fly_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("On the plan", "on the plan: the same push", GREY_A), ("Off the plan", "off the plan: a new way", BEST), ("small errors make large", "near the ground: hand over in time", RED)], 0, 1.3, 1.4, 54)

    # ============================================================ 6 - apollo
    def p_apollo_1(self, t):
        self.show([FadeIn(self.land_(-2.2, -6.4, 1.6))], rt=.3)
        t.at("the right place", FadeIn(self.goal_((-2.6, -2.2, 0))), FadeIn(T("place: right", 4.0, 1.3, 48, BEST)))
        t.at("the right speed", FadeIn(T("speed: right", 4.0, .4, 48, BEST)))
        t.at("how does the lander stand", FadeIn(T("how does it stand?", 4.0, -.9, 42, EST)), FadeIn(T("?", -2.6, -.6, 150, EST)))

    def p_apollo_2(self, t):
        c = np.array([-2.8, -.15, 0])
        self.show([FadeIn(self.land_(-2.2, -6.4, 1.6))], rt=.1)
        t.at("The engine sits", FadeIn(self.lm(c, 26, 1.5, 0)))
        t.at("where the push points", FadeIn(self.vec(c + 1.2 * np.array([np.sin(26 * D), np.cos(26 * D), 0]), 64, 1.6, PUSH, 12)))
        t.at("twenty six degrees", FadeIn(ok(DashedLine(c, c + [0, 2.9, 0], color=GREY_B, stroke_width=5))), FadeIn(ok(Arc(2.3, 64 * D, 26 * D, color=EST, stroke_width=7, arc_center=c))), FadeIn(T("26°", 3.9, 1.0, 80, EST)))
        t.at("how you want to touch", FadeIn(T("not upright", 3.9, -.3, 50, RED)))

    def p_apollo_3(self, t):
        self.show([], rt=.1)
        t.at("an upright landing", FadeIn(self.lm((-4.2, .2), 0, 1.4)), FadeIn(T("upright, please", -4.2, -1.7, 44)))
        t.at("Think of the straight line", FadeIn(T("a straight line: 4 numbers", 2.9, 1.2, 42, PUSH)))
        t.at("the four conditions", FadeIn(T("4 conditions", 2.9, .3, 46)))
        t.at("Is there something left", FadeIn(T("anything left?", 2.9, -1.2, 56, EST)))

    def p_apollo_4(self, t):
        self.show([], rt=.1)
        for i, (cue, s) in enumerate((("The place and the speed", "place now"), ("The place and the speed", "speed now"), ("have used up", "place end"), ("have used up", "speed end"))):
            t.at(cue, FadeIn(self.block(s, (-4.8 + 3.2 * i, .9), GREY_B, 2.8, 1.2, 34)), rt=.4)
        t.at("whatever comes out", FadeIn(T("the last push: whatever comes out", 0, -1.2, 50, RED)))

    def p_apollo_5(self, t):
        self.show([FadeIn(self.land_())], rt=.3)
        a = self.lm((3.4, .9), 80, 1.2, .8, True)
        t.at("the crew had a window", FadeIn(self.lm((-3.6, .3), 14, 1.2, .8, True)))
        t.at("should see the place", FadeIn(self.goal_((-6.1, -2.1, 0))), FadeIn(ok(DashedLine([-4.0, .75, 0], [-6.0, -1.95, 0], color=EST, stroke_width=6))))
        t.at("lies on its back", FadeIn(a))
        t.at("only the sky", FadeIn(ok(DashedLine([3.9, 1.35, 0], [5.6, 2.6, 0], color=EST, stroke_width=6))), FadeIn(T("only sky", 5.3, -.2, 44, RED)))
        t.at("has to stand up", FadeIn(self.vec((2.2, -1.3), 180, 3.4, WHITE)), FadeIn(ok(T("stand up in time", .6, -.8, 40))))

    def p_apollo_6(self, t):
        self.show([], rt=.1)
        t.at("the place and the speed", FadeIn(T("at the end: place, speed", 0, 1.6, 52)))
        t.at("the acceleration at the end", FadeIn(T("+ acceleration", 0, .5, 64, PUSH)))
        t.at("the direction of the engine", FadeIn(T("direction of the engine", -3.8, -1.1, 36)))
        t.at("the attitude of the ship", FadeIn(self.vec((-1.0, -1.1), 0, 1.7, WHITE)), FadeIn(T("attitude of the ship", 3.4, -1.1, 40, BEST)))

    def p_apollo_7(self, t):
        self.show([FadeIn(T("5 conditions", -3.4, .6, 64, EST))], rt=.1)
        t.at("room for four", FadeIn(ok(Line([1.4, -.8, 0], [5.6, .9, 0], color=PUSH, stroke_width=10))), FadeIn(T("a line: only 4", 3.5, 1.7, 46, PUSH)))
        t.at("What kind of curve", FadeIn(T("which curve?", 3.5, -1.8, 52, EST)))

    def p_apollo_8(self, t):
        x = np.linspace(-1, 1, 40)
        self.show([], rt=.1)
        t.at("A parabola", FadeIn(ok(VMobject(color=PUSH, stroke_width=10).set_points_as_corners([[-3.8 + 1.8 * a, .2 + 1.3 * a * a, 0] for a in x]))), FadeIn(T("push: parabola", -3.8, -.5, 44, PUSH)))
        t.at("quadratic guidance", FadeIn(T("quadratic guidance", 3.0, 1.4, 52, BEST)))
        t.at("five numbers", FadeIn(T("5 numbers, 5 conditions", 3.0, .3, 44)))
        t.at("derivation D four", FadeIn(self.card(["D4"], (3.0, -1.4, 0), 2.6, 60, EST)))

    def p_apollo_9(self, t):
        g, P, a, b = self.pushes(AQ, w=4.6, h=3.6)
        self.show([FadeIn(g)], rt=.3)
        t.at("that points straight up", Create(a), Create(b), FadeIn(ok(T("side", -2.6, -1.0, 40, SPEED))), FadeIn(ok(T("up", -3.6, 1.7, 40, PUSH))))
        o, k = np.array([.8, -1.95, 0]), .00215
        w = ok(VGroup(Line(o + [-.9, 0, 0], o + [5.4, 0, 0], color=MOON_, stroke_width=9), self.goal_(o)))
        f = self.flyer(WAYQ, AQ, o=o, k=k)
        m = f(0)
        t.at("Now the lander arrives", FadeIn(w), FadeIn(m), rt=.3)
        t.go("arrives upright")
        t.do(self.go(m, f), rt=2)
        t.at("One hundred fifty three", FadeIn(ok(T("153 m/s", 2.3, 1.7, 50, UPC))))
        t.at("instead of one hundred", FadeIn(ok(T("not 150", 2.3, 1.0, 44, GREY_A))))

    def p_apollo_10(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False))], rt=.2)
        p = [np.array(q) for q in ([6.2, 2.0, 0], [1.0, 1.0, 0], [-4.4, -.9, 0], [-4.4, -2.2, 0])]
        t.at("the ship brakes", Create(ok(ArcBetweenPoints(p[0], p[1], angle=-.25, color=SPEED, stroke_width=9))), FadeIn(ok(self.lm((4.2, 2.0), 80, .5, .8))), FadeIn(ok(T("1 brake", 3.9, .75, 44, SPEED))))
        t.at("sixty seconds left", FadeIn(ok(Dot(p[1], radius=.17, color=EST))), FadeIn(ok(T("60 s left", .7, 1.75, 40, EST))))
        t.at("That's the approach", Create(ok(ArcBetweenPoints(p[1], p[2], angle=.2, color=BEST, stroke_width=9))), FadeIn(ok(self.lm((-1.6, .55), 25, .5, .6, True))), FadeIn(ok(T("2 approach: they can see", -.2, -1.1, 42, BEST))))
        t.at("The third phase", Create(ok(Line(p[2], p[3], color=UPC, stroke_width=9))), FadeIn(ok(T("3 down", -5.5, -1.4, 40, UPC))))

    def rocks(self, x0, x1, y=-2.1, seed=3):
        r = np.random.default_rng(seed)
        g = VGroup()
        for x in np.linspace(x0, x1, 9):
            k = r.uniform(.16, .42)
            g.add(Polygon(*[[x + k * np.cos(q) * r.uniform(.7, 1.1), y + k * abs(np.sin(q)) * r.uniform(.8, 1.2), 0] for q in np.linspace(0, PI, 6)], stroke_width=3, color=GREY_A, fill_color="#5b6478", fill_opacity=1))
        return ok(g)

    def p_apollo_11(self, t):
        self.show([FadeIn(self.land_(holes=False)), FadeIn(self.lm((3.8, 1.0), 14, .9, .7, True))], rt=.3)
        t.at("the ground ahead was rough", FadeIn(self.rocks(-1.6, 1.8)))
        t.at("one hundred and twenty metres", FadeIn(ok(arrow2([3.8, -2.0, 0], [3.8, -.1, 0], UPC, sw=6, tip=.22))), FadeIn(ok(T("about 120 m", 5.25, -.9, 34, UPC))))
        t.at("flew on by hand", Create(ok(DashedVMobject(CubicBezier([3.0, .9, 0], [.6, .8, 0], [-4.4, 1.0, 0], [-4.6, -1.1, 0], color=BEST, stroke_width=7), 26))), FadeIn(ok(T("by hand", -1.2, 1.4, 44, BEST))), rt=1.6)
        t.at("less than a minute", FadeIn(ok(self.lm((-4.6, -1.35), 0, .8))), FadeIn(T("fuel left: 40 to 50 s", -4.0, 2.2, 38, EST)))

    def p_apollo_12(self, t):
        self.show([], rt=.1)
        t.at("brings you to the target", FadeIn(T("the law: to the target", 0, 1.4, 56, BEST)))
        t.at("a good target", FadeIn(T("is it a good target? your eyes", 0, .2, 50, EST)))
        t.at("choose the last acceleration", FadeIn(T("last push = how the ship stands", 0, -1.3, 50, PUSH)))

    # ============================================================ 7 - time
    def p_time_1(self, t):
        self.show([FadeIn(self.clock((-3.6, 0), .75, 1.9))], rt=.3)
        t.at("sixty seconds", FadeIn(T("60 s", 2.8, 1.0, 80, EST)))
        t.at("Who decides", FadeIn(T("who decides that?", 2.8, -.7, 52)))

    def p_time_2(self, t):
        self.show([FadeIn(self.clock((-3.6, 0), .75, 1.9))], rt=.2)
        c = self.clock((-3.6, 0), .375, 1.9)
        t.at("we should hurry", FadeIn(T("hurry?", 2.8, 1.0, 72, EST)))
        t.at("only thirty seconds", FadeIn(c), FadeIn(T("30 s", 2.8, -.7, 80)))

    def p_time_3(self, t):
        self.show([FadeIn(ok(Line([-6.0, -2.0, 0], [1.4, -2.0, 0], color=GREY_B, stroke_width=5)))], rt=.1)
        t.at("thirteen metres per second", FadeIn(ok(self.bar(-5.0, -2.0, 3.9, RED, None, "13", 1.2, 46))), FadeIn(T("we need", -5.0, -2.45, 38, RED)))
        t.at("eight times as strong", FadeIn(ok(self.bar(-2.5, -2.0, .486, PULL, None, "1.6", 1.2, 46))), FadeIn(T("gravity", -2.5, -2.45, 38, PULL)))
        t.at("can only do five", FadeIn(ok(self.bar(0, -2.0, 1.5, PUSH, None, "5", 1.2, 46))), FadeIn(T("engine", 0, -2.45, 38, PUSH)), FadeIn(T("too short:", 4.2, .9, 50)), FadeIn(T("too weak", 4.2, .1, 56, RED)))

    def p_time_4(self, t):
        c = self.clock((-3.6, 0), 1.0, 1.9)
        self.show([FadeIn(c)], rt=.1)
        t.at("Two minutes, or three", FadeIn(T("2 min? 3 min?", 2.8, 1.0, 64, EST)))
        t.at("a weak engine", FadeIn(T("nice and slow", 2.8, -.2, 52)))
        t.at("a good idea", FadeIn(T("good idea?", 2.8, -1.5, 56, EST)))

    def bagman(self, at, k=1.0):
        """Somebody holds a bag with the arm stretched out."""
        g = VGroup(Circle(.35, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to([0, 1.55, 0]), RoundedRectangle(width=.8, height=1.5, corner_radius=.2, stroke_width=0, fill_color="#3b6ea5", fill_opacity=1).move_to([0, .4, 0]), Line([-.2, -.3, 0], [-.25, -1.6, 0], color="#39435a", stroke_width=20), Line([.2, -.3, 0], [.25, -1.6, 0], color="#39435a", stroke_width=20),
                   Line([.3, .9, 0], [1.8, .9, 0], color=SKIN, stroke_width=16), Arc(.3, 0, PI, color=WHITE, stroke_width=5, arc_center=[1.8, .58, 0]), Polygon([1.25, .58, 0], [2.35, .58, 0], [2.4, -.75, 0], [1.2, -.75, 0], stroke_width=0, fill_color=EST, fill_opacity=1))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_time_5(self, t):
        self.show([], rt=.1)
        t.at("hold it with your arm", FadeIn(self.bagman((-4.6, -.5), 1.15)))
        t.at("it hurts", FadeIn(ok(T("ouch", -2.4, 1.6, 50, RED))))
        t.at("A lander that hangs", FadeIn(self.land_(-2.3, 1.2, 6.4, False)), FadeIn(self.lm((3.8, .4), 0, 1.1, .8)))
        t.at("It gets nowhere", FadeIn(ok(T("nowhere, but it burns", 3.8, 2.0, 38, PUSH))))

    def p_time_6(self, t):
        self.show([], rt=.1)
        t.at("the strength of the push", FadeIn(tex(r"\Delta v = \int |\mathbf a|\, dt", size=120, color=PUSH).move_to([-2.4, .9, 0])))
        t.at("if you just hang there", FadeIn(self.land_(-2.4, 2.4, 6.4, False)), FadeIn(self.lm((4.6, .0), 0, .9, .75)), FadeIn(ok(T("|a| = g", 4.6, 1.5, 48, PULL))))
        t.at("one point six metres per", FadeIn(T("each second: 1.6 m/s", -2.4, -1.1, 50, RED)))
        t.at("For nothing", FadeIn(T("for nothing", -2.4, -2.0, 46)))

    def valley(self, w=7.2):
        g, P = self.graph((25, 112), (100, 240), (100, 150, 200), xname="", yname="Δv (m/s)", o=(-5.6, -2.0), w=w, h=3.9)
        for s in (30, 60, 90):
            g.add(T(str(s), P(s, 100)[0], -2.36, 32, GREY_B))
        g.add(T("flight time (s)", P(68, 100)[0], -2.85, 32, GREY_B))
        i = TS <= 108
        return g, P, ok(self.curve(P, TS[i], COST[i], PUSH, 8))

    def spot(self, P, s, name, c=EST, dy=.45, dx=0):
        y = np.interp(s, TS, COST)
        return VGroup(ok(Dot(P(s, y), radius=.15, color=c)), ok(T(name, P(s, y)[0] + dx, P(s, y)[1] + dy, 40, c)))

    def p_time_7(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g)], rt=.3)
        t.at("Thirty seconds", FadeIn(self.spot(P, 30, "166", dy=.35, dx=.65)))
        t.at("Our sixty seconds", FadeIn(self.spot(P, 60, "150", dy=.45)))
        t.at("ninety seconds", FadeIn(self.spot(P, 90, "197", dx=-.35)))
        t.at("expensive on both sides", Create(c), FadeIn(T("too short", 4.3, 1.2, 44, RED)), FadeIn(T("too long", 4.3, .5, 44, RED)))
        t.at("a valley in between", FadeIn(T("a valley", 4.3, -.7, 56, BEST)))

    def p_time_8(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c)], rt=.3)
        t.at("about forty three seconds", FadeIn(ok(Dot(P(BESTT, COST.min()), radius=.16, color=BEST))), FadeIn(T("43 s: 130 m/s", 4.3, 1.4, 46, BEST)))
        t.at("push with almost six", FadeIn(T("needs almost 6", 4.3, .3, 46, RED)))
        t.at("we only have five", FadeIn(T("we have 5", 4.3, -.5, 46, PUSH)))

    def p_time_9(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(ok(self.zone(P, 25, CAN, 100, 240, RED, .3)))], rt=.2)
        t.at("what do you take", FadeIn(T("the engine", 4.3, 1.3, 46, RED)), FadeIn(T("can't do the red", 4.3, .6, 42, RED)), FadeIn(T("so?", 4.3, -.8, 72, EST)))

    def p_time_10(self, t):
        g, P, c = self.valley()
        self.show([FadeIn(g), FadeIn(c), FadeIn(ok(self.zone(P, 25, CAN, 100, 240, RED, .3)))], rt=.2)
        t.at("You go to the right", FadeIn(self.vec(P(BESTT - 6, 178), 0, 1.0, EST)))
        t.at("forty seven seconds", FadeIn(ok(Dot(P(47, np.interp(47, TS, COST)), radius=.18, color=BEST))), FadeIn(T("47 s", 4.3, 1.5, 60, BEST)))
        t.at("one hundred thirty three", FadeIn(T("133 m/s", 4.3, .6, 52, BEST)))
        t.at("seventeen less", FadeIn(self.spot(P, 60, "150", UPC)), FadeIn(T("17 saved", 4.3, -.7, 48, UPC)))

    def p_time_11(self, t):
        self.show([], rt=.1)
        t.at("for the whole flight", FadeIn(T("1  the limit: for the whole flight", 0, 1.8, 50)))
        t.at("take its strength first", FadeIn(T("2  strength first, then add", 0, .8, 50)))
        t.at("a push to the left", FadeIn(self.vec((-3.6, -.8), 180, 1.8, PUSH, 12)), FadeIn(self.vec((-3.2, -.8), 0, 1.8, PUSH, 12)))
        t.at("cancel each other", FadeIn(T("directions: 0", -3.4, -1.9, 44, RED)))
        t.at("In the tank", FadeIn(ok(self.bar(2.4, -1.5, 1.0, PUSH, w=1.0))), FadeIn(ok(self.bar(4.2, -1.5, 1.0, PUSH, w=1.0))), FadeIn(ok(T("+", 3.3, -1.0, 60))), FadeIn(T("tank: both", 3.3, -1.9, 44, BEST)))

    def p_time_12(self, t):
        self.show([], rt=.1)
        t.at("solve one equation", FadeIn(self.card(["one equation", "then count down"], (-3.4, 0, 0), 5.0, 48, SPEED)))
        t.at("many landings in the computer", FadeIn(self.card(["many landings", "in the computer", "take the best"], (3.4, 0, 0), 5.0, 48, BEST)))

    def p_time_13(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Too short", "too short: the engine is too weak", RED), ("Too long", "too long: you pay for hanging", UPC), ("calculate the cost", "so: calculate many times", GREY_A), ("take the cheapest", "the cheapest that the engine can do", BEST)], 0, 1.7, 1.15, 50)

    # ============================================================ recap
    def p_recap_1(self, t):
        g, c, e = self.deep()
        self.show([FadeIn(g)], rt=.3)
        t.at("if you do nothing", FadeIn(c), FadeIn(ok(Dot(e, radius=.14, color=GREY_A))))
        t.at("ZEM and ZEV", FadeIn(ok(arrow2(e, O1 + [-.06, -.15, 0], ZM, sw=12, tip=.32))), FadeIn(tex(r"\mathbf{ZEM}", size=100, color=ZM).move_to([2.6, 1.2, 0])), FadeIn(tex(r"\mathbf{ZEV}", size=100, color=ZV).move_to([2.6, .1, 0])))
        t.at("gravity is already inside", FadeIn(T("gravity inside", 2.9, -1.4, 50, PULL)))

    def p_recap_2(self, t):
        a = self.three(-4.8, (2, 3, 4), BEST, False)
        self.show([FadeIn(a)], rt=.2)
        t.at("a straight line in time", FadeIn(ok(Line([-5.3, -.8, 0], [-2.0, .92, 0], color=EST, stroke_width=9))), FadeIn(T("a straight line", 2.9, 1.0, 58, EST)))
        t.at("something from the middle", FadeIn(T("+1   −2   +1", 2.9, -.6, 58)))

    def p_recap_3(self, t):
        f = self.lawq(120).move_to([0, .8, 0])
        self.show([], rt=.1)
        t.at("the push for now", FadeIn(f[:2]))
        t.at("ZEM over", FadeIn(f[2:6]))
        t.at("ZEV over", FadeIn(f[6:]))
        t.at("again and again", FadeIn(T("again and again", 0, -1.6, 56, BEST)))

    def p_recap_4(self, t):
        g, P, c = self.valley(5.4)
        self.show([FadeIn(self.land_(-2.1, 1.6, 6.4, False)), FadeIn(self.lm((4.0, -.6), 0, 1.4, 0, True))], rt=.3)
        t.at("stood upright", FadeIn(T("upright", 4.0, 1.5, 50, BEST)))
        t.at("And the time", FadeIn(g), FadeIn(c), FadeIn(ok(Dot(P(47, np.interp(47, TS, COST)), radius=.17, color=BEST))))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("In the notebook", FadeIn(self.card(["land your ship", "disturb it", "watch the last seconds"], (-3.0, .1, 0), 5.8, 40, BEST)))
        t.at("D three", FadeIn(self.card(["D3", "D4"], (3.8, .1, 0), 3.0, 64, EST)))

    def p_recap_6(self, t):
        self.show([FadeIn(self.land_(-2.4, -6.4, 1.2, False))], rt=.3)
        t.at("the limit of the engine", FadeIn(self.lm((-1.2, 1.4), 20, .7, .7)), FadeIn(T("engine limits", 4.2, 1.7, 46)))
        t.at("there's a mountain", FadeIn(ok(Polygon([-4.4, -2.35, 0], [-2.9, .4, 0], [-1.4, -2.35, 0], stroke_width=0, fill_color="#5b6478", fill_opacity=1))), FadeIn(self.goal_((-5.4, -2.3, 0))), FadeIn(T("a mountain", 4.2, .8, 46)))
        t.at("it doesn't save fuel", FadeIn(T("the fuel", 4.2, -.1, 46)))
        t.at("all of that", FadeIn(T("all in one?", 4.2, -1.6, 60, EST)))
