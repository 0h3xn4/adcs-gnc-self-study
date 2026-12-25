"""m04.L1 - Cowell's method and the J2 acceleration: the pictures.

The words are in L1_cowell_and_j2.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the components of the J2
acceleration (derivation D1; the code takes the gradient numerically) or the
expanded J2 term of the energy (D2). It gives no J2 acceleration in mm/s^2, no
J2 energy in kJ/kg and no radial pull against latitude (drills), no rate of the
node (lecture 2), and no advice for the values of rtol and atol or a curve of
the error against them (the learner predicts it first).

The flattening of the Earth is drawn much larger than it is.
Sources: L1_cowell_and_j2.sources.md.
"""

from manim import *
import numpy as np
from scipy.integrate import solve_ivp

from gnclab.lecture_attitude import *
from gnclab.lecture_belt import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

# ---------------------------------------------------------------------------- numbers (km, s)
D = PI / 180
ALT = 420.0
RS = RE + ALT
VS = np.sqrt(MU / RS)
TS_ = TAU * RS / VS
INC = 51.6 * D


def rates(belt, unit=1.0):
    """The equations of motion; unit: how many km one unit of length of the state is."""
    def f(t, y):
        r = y[:3] * unit
        a = -MU * r / np.linalg.norm(r) ** 3 + (pull_belt(r) if belt else 0)
        return np.r_[y[3:], a / unit]
    return f


def start(u=0.0):
    c, s = np.cos(u), np.sin(u)
    return np.r_[RS * np.array([c, s * np.cos(INC), s * np.sin(INC)]), VS * np.array([-s, c * np.cos(INC), c * np.sin(INC)])]


def path(y, T, belt=True, **kw):
    return solve_ivp(rates(belt), (0, T), y, method="DOP853", rtol=1e-11, atol=1e-11, **kw)


def miss_after_a_day(u):
    return np.linalg.norm(path(start(u), 86400, True).y[:3, -1] - path(start(u), 86400, False).y[:3, -1])


MISS, MISS_N = miss_after_a_day(0), miss_after_a_day(50 * D)
assert 1100 < MISS < 1150 and 280 < MISS_N < 330 and 86400 / TS_ > 15
_a, _b = (np.array([np.cos(p * D) * np.cos(q * D), np.cos(p * D) * np.sin(q * D), np.sin(p * D)]) for p, q in ((52.52, 13.405), (48.857, 2.352)))
PARIS = 6371 * np.arccos(_a @ _b)
assert round(PARIS, -1) == 880
assert round(6378.137 - 6356.752, 1) == 21.4 and round(J2 / J3, -1) == 430

EUL = [0.0]                                                          # Vallado, Example 8-2
for _k in range(5):
    EUL.append(EUL[-1] + .1 * np.cos(.1 * _k))
assert round(np.sin(.5), 3) == .479 and round(EUL[-1], 3) == .485 and 3.5 < (.5 - np.sin(.5)) / (EUL[-1] - np.sin(.5)) < 4
assert 19 < 936 / 47 < 21 and 55 < TS_ / 100 < 60

LONG = Conic.radii(RE + 500, RE + 39000)
_y = np.r_[LONG.rp, 0, 0, 0, LONG.h / LONG.rp, 0]
_s = solve_ivp(rates(False), (0, 1.5 * LONG.T), _y, method="DOP853", rtol=1e-9, atol=1e-9)
_m = (_s.t >= .5 * LONG.T)
STEP_T = _s.t[_m]
STEP_P = _s.y[:2, _m].T
_d = np.diff(STEP_T) / 60
assert 2 < _d.min() < 4 and 50 < _d.max() < 60 and 35 < len(_d) < 50

_c = solve_ivp(rates(False, 1e-3), (0, 9600), start() * 1e3, dense_output=True)   # metres, every setting at its default value
CR_T = np.linspace(0, 9600, 481)
CR_H = np.linalg.norm(_c.sol(CR_T)[:3], axis=0) / 1e3 - RE
_low, _hit = CR_T[np.argmax(CR_H < 100)] / 60, CR_T[np.argmax(CR_H < 0)] / 60
assert 78 < _low < 82 and round(1e-3 * RS, 1) == 6.8

U500, U501 = MU / (RE + 500), MU / (RE + 501)
assert round(U500, 4) == 57.9518 and round(U501, 4) == 57.9434 and round((U500 - U501) * 1e3, 1) == 8.4 == round(MU / (RE + 500) ** 2 * 1e3, 1)


def ring_pull(p, d=.3):
    """The pull of a ring (radius d, weight one, around the z axis) at p."""
    q = np.linspace(0, TAU, 2000, endpoint=False)
    x = np.stack([d * np.cos(q), d * np.sin(q), 0 * q], 1) - p
    return np.linalg.norm((x / np.linalg.norm(x, axis=1)[:, None] ** 3).mean(0))


assert round(ring_pull(np.array([1.0, 0, 0])), 2) == 1.07 and round(ring_pull(np.array([0, 0, 1.0])), 2) == .88
A_EQ, A_PO = pull_belt([RE + 500, 0, 0]), pull_belt([0, 0, RE + 500])
SHARE = np.linalg.norm(A_EQ) / (MU / (RE + 500) ** 2)
assert A_EQ[0] < 0 < A_PO[2] and np.isclose(A_PO[2] / -A_EQ[0], 2) and round(SHARE * 1e3, 1) == 1.4 and round(70 * SHARE * 1e3, -1) == 100
_g = [MU / b ** 2 + np.linalg.norm(pull_belt(p)) * s for b, p, s in ((6378.137, [6378.137, 0, 0], 1), (6356.752, [0, 0, 6356.752], -1))]
assert _g[1] > _g[0]                                                 # on the ground, the pole wins

_r = path(start(), 3 * TS_, max_step=45)
TURNS = _r.t / TS_
_q = np.linalg.norm(_r.y[:3], axis=0)
E_OLD = (_r.y[3:] ** 2).sum(0) / 2 - MU / _q
E_NEW = E_OLD - np.array([pot_belt(x) for x in _r.y[:3].T])
SIZE = -MU / 2 / E_OLD
HZ = np.cross(_r.y[:3].T, _r.y[3:].T)[:, 2]
assert np.ptp(E_NEW) / abs(E_NEW[0]) < 1e-12 and np.ptp(HZ) / HZ[0] < 1e-12 and round(np.ptp(SIZE)) == 12
assert ((np.diff(np.sign(E_OLD - E_OLD.mean())) != 0).sum()) == 12   # up and down twice in each of the three turns

R_, V_, H_ = r"\mathbf r", r"\mathbf v", r"\mathbf h"
EPIC = (-3.3, -.35)


class Lecture(BeltPictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def dish(self, at, ang, k=1.0, color=GREY_A):
        """An antenna that looks in the direction ang."""
        q = np.linspace(-1.0, 1.0, 30)
        g = VGroup(VMobject(color=color, stroke_width=8).set_points_smoothly([[.45 * x * x - .1, .75 * x, 0] for x in q]), Line([-.1, 0, 0], [.55, 0, 0], color=color, stroke_width=5), Dot([.55, 0, 0], radius=.07, color=color))
        g.rotate(ang, about_point=ORIGIN)
        g.add(Line(ORIGIN, [0, -1.0, 0], color=color, stroke_width=8), Line([-.4, -1.0, 0], [.4, -1.0, 0], color=color, stroke_width=8))
        return g.scale(k, about_point=ORIGIN).shift(np.array([at[0], at[1], 0.0]))

    def ground(self, y=-2.4):
        return Line([-7, y, 0], [7, y, 0], color=GROUND, stroke_width=8)

    def eom(self, y=.6, size=60, belt=True, more=()):
        """The equation of motion; the extra terms in colour."""
        P = [r"\ddot{\mathbf r} =", r"-\frac{\mu}{r^3}\,\mathbf r"] + ([r"+\,\mathbf a_{\text{belt}}"] if belt else []) + list(more)
        m = MathTex(*P, font_size=size).move_to([0, y, 0])
        m[1].set_color(POINT)
        if belt:
            m[2].set_color(BELT)
        return m

    def u_formula(self, on=None, y=1.5, size=62):
        P = [r"U_{J_2} = -", r"\frac{\mu}{r}", r"\cdot\, J_2\,\cdot", r"\left(\frac{R}{r}\right)^{2}", r"\cdot\, P_2\!\left(\frac{z}{r}\right)"]
        m = MathTex(*P, font_size=size).move_to([0, y, 0])
        for k, p in enumerate(m):
            p.set_color(WHITE if on is None or k == 0 else VEC if k in on else GREY_D)
        return m

    def field(self, o, R=1.15, r=1.75, L=.95, n=16, color=BELT, sw=6):
        """The extra pull around the Earth at 500 km, true directions and lengths (computed)."""
        g = VGroup()
        top = np.linalg.norm(A_PO)
        for k in range(n):
            a = TAU * k / n
            f = pull_belt((RE + 500) * np.array([np.cos(a), 0, np.sin(a)])) / top
            p = pol(o, r + (L if abs(np.sin(a)) < .6 else 0) * .5, a)
            g.add(arrow2(p, p + L * np.array([f[0], f[2], 0]), color, sw, .2))
        return g

    def tick(self, at, color=GREEN, k=1.0):
        return VMobject(color=color, stroke_width=9).set_points_as_corners([[-.22 * k, 0, 0], [-.05 * k, -.2 * k, 0], [.28 * k, .25 * k, 0]]).shift(np.array([at[0], at[1], 0.0]))

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.ground()), FadeIn(self.dish((-5.2, -1.4), .9, 1.1))], rt=.7)
        t.at("Yesterday, at the same time", FadeIn(T("yesterday", 2.6, 2.3, 44, VEC)), FadeIn(sat([-2.6, 1.9, 0], 1.7)))
        t.at("the position and the velocity", FadeIn(T("position and velocity: known", 2.6, 1.5, 38)))
        t.at("four hundred and twenty kilometres", FadeIn(T("420 km above the ground", 2.6, .8, 38, GREY_A)))
        t.at("where it is today", FadeIn(T("Where is it today?", 2.6, -.6, 48, VEC)))

    def p_open_2(self, t):
        on = On(Conic(RS, 0), EPIC, 1.75 / RE)
        f = ValueTracker(0)
        s = self.fly(on, f, 1.1)
        self.show([FadeIn(self.globe(on.o, 1.75, land=True)), FadeIn(on.path(GREY_B, 5)), FadeIn(s)], rt=.7)
        self.add(s)
        t.at("In Module three", FadeIn(T("your program", 3.4, 1.5, 44, VEC)), f.animate(rate_func=linear).set_value(.3), rt=1.6)
        t.at("let it run for one day", FadeIn(T("yesterday + 1 day", 3.4, .5, 42)), f.animate(rate_func=linear).set_value(1.2), rt=3)
        t.at("a perfect circle", FadeIn(T("a perfect circle", 3.4, -.5, 42)))
        t.at("the mathematics is correct", FadeIn(T("correct mathematics", 3.4, -1.4, 42, GREEN)))
        self.stop(s)

    def p_open_3(self, t):
        beam = Polygon([-4.75, -.85, 0], [-1.2, 2.55, 0], [-.3, 1.7, 0], color=VEC, fill_color=VEC, fill_opacity=.18, stroke_width=0)
        beam.audit_ok = True
        self.show([FadeIn(self.ground()), FadeIn(self.dish((-5.2, -1.4), .8, 1.1))], rt=.6)
        t.at("turn your antenna", FadeIn(beam))
        t.at("there's nothing", FadeIn(Circle(.42, color=RED, stroke_width=6).move_to([-1.0, 1.9, 0])), FadeIn(T("nothing", -1.1, 1.05, 36, RED)))
        t.at("It's more than", FadeIn(sat([5.4, 1.9, 0], 1.7)), FadeIn(VGroup(arrow2([.4, 1.9, 0], [4.5, 1.9, 0], WHITE), arrow2([4.5, 1.9, 0], [.4, 1.9, 0], WHITE))), FadeIn(T("more than 1100 km", 2.9, 1.2, 40, VEC)))

    def p_open_4(self, t):
        k = 7.6 / MISS
        self.show([HD("eleven hundred kilometres")], rt=.4)

        def row(y, L, c, s, n):
            return VGroup(Rectangle(width=L * k, height=.6, color=c, fill_color=c, fill_opacity=.85, stroke_width=2).move_to([-3.0, y, 0], aligned_edge=LEFT), txt(s, 34, c).move_to([-3.3, y, 0], aligned_edge=RIGHT), txt(n, 36).move_to([-3.0 + L * k + .2, y, 0], aligned_edge=LEFT))
        t.at("from Berlin to Paris", FadeIn(row(.8, PARIS, GREY_B, "Berlin to Paris", "880 km")), FadeIn(row(-.2, MISS, VEC, "our error", "1120 km")))
        t.at("had no bug", FadeIn(T("the program: no bug", 0, -1.5, 42, GREEN)))
        t.at("what went wrong", FadeIn(T("So what went wrong?", 0, -2.4, 48, VEC)))

    def p_open_5(self, t):
        self.show([HD("the wrong problem")], rt=.4)
        t.at("one single point", FadeIn(Dot([-3.6, -.1, 0], radius=.16, color=POINT)), FadeIn(T("the program: one point", -3.6, -2.4, 36, POINT)))
        t.at("a little bit thicker", FadeIn(self.fat((3.4, -.1), 1.55)), FadeIn(T("the real Earth", 3.4, -2.4, 36, BELT)))

    def p_open_6(self, t):
        self.show([HD("this module: what Module 3 left out")], rt=.5)
        rows = (("1", "the thick equator", BELT), ("2", "what it does to the orbit", WHITE), ("3", "the air", WHITE), ("4", "data of real satellites", WHITE))
        g = VGroup(*[VGroup(txt(a, 44, VEC).move_to([-3.4, 1.4 - 1.05 * k, 0]), txt(b, 42, c).move_to([-2.7, 1.4 - 1.05 * k, 0], aligned_edge=LEFT)) for k, (a, b, c) in enumerate(rows)])
        t.at("one after the other", LaggedStart(*[FadeIn(r) for r in g], lag_ratio=.3), rt=2)
        t.at("comes today", FadeIn(txt("today", 38, VEC).move_to([3.9, 1.4, 0])))

    def p_open_7(self, t):
        self.show([HD("from before")], rt=.6)
        self.lines(t, (("the equation of two bodies", VGroup(tex(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", size=54, color=POINT).move_to([-3.4, 1.2, 0]), txt("the pull of a point", 38).move_to([.8, 1.2, 0], aligned_edge=LEFT))),
                       ("the state with its six numbers", VGroup(tex(r"[\,\mathbf r\,;\ \mathbf v\,]", size=60).move_to([-3.4, -.2, 0]), txt("the state", 38).move_to([.8, -.2, 0], aligned_edge=LEFT))),
                       ("the frame that stands still", VGroup(txt("ECI", 48, VEC).move_to([-3.4, -1.6, 0]), txt("still among the stars", 38).move_to([.8, -1.6, 0], aligned_edge=LEFT)))))

    def p_open_8(self, t):
        self.goals(t, ["write the pull of the equator as a slope", "compute an orbit, and know if you can trust it", "name the two quantities that stay constant"],
                   ["Write the pull", "Let a computer fly", "And name the two"], "after this lecture, you can", 38)

    # ============================================================ 1 what the point leaves out
    def forces(self):
        """Earth, satellite and the list of what acts on it: the parts in the order of the words."""
        s = np.array([.4, .35, 0])
        return s, [
            VGroup(self.fat((-3.6, -.9), 1.35), arrow2(s + [-.55, -.2, 0], s + [-1.6, -.6, 0], BELT, 8), txt("the shape", 34, BELT).move_to([-.8, -.6, 0])),
            VGroup(*[Dot([x, y, 0], radius=.05, color=GREY_A) for x, y in ((-.5, 1.3), (-.9, .95), (.1, 1.5), (-.6, 1.75), (.5, 1.25), (-1.3, 1.45))], txt("the air", 34, GREY_A).move_to([-2.5, 1.6, 0])),
            VGroup(Circle(.55, color=SUNC, fill_color=SUNC, fill_opacity=1).move_to([5.9, 1.6, 0]), Circle(.3, color=GREY_B, fill_color=GREY_B, fill_opacity=1).move_to([5.9, -1.3, 0]),
                   arrow2(s + [.6, .1, 0], [2.5, .85, 0], SUNC, 6), arrow2(s + [.55, -.15, 0], [2.3, -.3, 0], GREY_A, 6), txt("Sun", 34, SUNC).move_to([5.9, .7, 0]), txt("Moon", 34, GREY_A).move_to([5.9, -1.9, 0])),
            VGroup(*[arrow2([5.0, 2.2 - .3 * k, 0], [3.9, 1.95 - .3 * k, 0], VEC, 5, .16) for k in range(3)], txt("light", 34, VEC).move_to([3.4, 2.4, 0])),
            VGroup(Polygon(s + [.1, -.3, 0], s + [-.1, -.3, 0], s + [0, -.95, 0], color=RED, fill_color=RED, fill_opacity=.8), txt("engine", 34, RED).move_to([1.5, -.85, 0]))]

    def p_miss_1(self, t):
        s, g = self.forces()
        self.show([FadeIn(sat(s, 1.8))], rt=.5)
        for cue, m in zip(("the Earth isn't a perfect ball", "a little bit of air", "The Sun and the Moon pull", "The light of the Sun", "has an engine"), g):
            t.at(cue, FadeIn(m))

    def p_miss_2(self, t):
        q = np.linspace(0, 2.6 * TAU, 700)
        o = np.array([-3.2, -.2, 0])
        ell = Ellipse(width=5.6, height=3.9, color=GREY_B, stroke_width=5).move_to(o)
        w = VMobject(color=BELT, stroke_width=6).set_points_as_corners([o + rot2(.055 * x) @ np.array([2.8 * np.cos(x), 1.95 * np.sin(x), 0]) * (1 + .012 * np.sin(2 * x)) for x in q])
        self.show([FadeIn(Dot(o + [2.0, 0, 0], radius=.2, color=POINT)), FadeIn(ell)], rt=.6)
        t.at("called a perturbation", FadeIn(T("perturbation", 3.6, 1.6, 48, VEC)), FadeIn(T("something disturbs", 3.6, .8, 36, GREY_A)))
        t.at("still almost an ellipse", Create(w), rt=3.5)
        t.at("the difference grows", FadeIn(T("grows with time", 3.6, -.8, 42, BELT)))

    def p_miss_3(self, t):
        s, g = self.forces()
        self.show([FadeIn(sat(s, 1.8)), *[FadeIn(m) for m in g[:4]]], rt=.7)
        t.at("a few hundred kilometres", FadeIn(T("Which one is the biggest?", 0, -2.65, 46, VEC)), rt=.5)

    def p_miss_4(self, t):
        self.show([HD("what is most important?"), FadeIn(txt("close to the Earth", 36, GREY_A).move_to([-4.4, 1.5, 0]))], rt=.4)
        cols = ((0, "before it burns up"), (4.4, "far away"))
        h = [txt(s, 36, GREY_A).move_to([x, 1.5, 0]) for x, s in cols]
        t.at("the shape of the Earth", FadeIn(T("1  the shape", -4.4, .4, 42, BELT)))
        t.at("The air comes second", FadeIn(T("2  the air", -4.4, -.5, 42)))
        t.at("In the last few turns", FadeIn(h[0]), FadeIn(T("1  the air", 0, .4, 42)), FadeIn(T("2  the shape", 0, -.5, 42, BELT)))
        t.at("far away from the Earth", FadeIn(h[1]), FadeIn(T("Sun, Moon", 4.4, .4, 42, VEC)), FadeIn(T("light", 4.4, -.5, 42, VEC)))

    def p_miss_5(self, t):
        g = self.fat((-3.2, -.2), 1.75, belt=False)
        self.show([FadeIn(g)], rt=.6)
        o = np.array([-3.2, -.2, 0])
        t.at("Its radius at the equator", FadeIn(arrow2(o, o + [1.75 * 1.17, 0, 0], BELT, 8)), FadeIn(T("equator: 6378 km", 3.4, 1.2, 40, BELT)))
        t.at("than at the poles", FadeIn(arrow2(o, o + [0, 1.75, 0], POINT, 8)), FadeIn(T("pole: 6357 km", 3.4, .4, 40, POINT)))
        t.at("much bigger than it is", FadeIn(T("not to scale", -3.2, -2.75, 34, GREY_A)))
        t.at("If I drew it to scale", FadeIn(T("21 km difference", 3.4, -.8, 44, VEC)))

    def p_miss_6(self, t):
        a = ValueTracker(0)
        v = View(20, 22).at(EPIC, 1.65)
        g = always_redraw(lambda: self.ringed(v, True, a.get_value()))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("a ball that wears a belt", FadeIn(T("a ball with a belt", 3.5, .8, 46, BELT)))
        t.at("rock and water", FadeIn(T("rock and water", 3.5, 0, 38, GREY_A)))
        t.at("all the way around", a.animate(rate_func=linear).set_value(1.3), FadeIn(T("all around", 3.5, -.8, 38, GREY_A)), rt=2)
        self.stop(g)

    def p_miss_7(self, t):
        self.show([HD("so small?")], rt=.4)
        k = 11.0 / 6378
        base = Rectangle(width=11.0, height=.55, color=POINT, fill_color=POINT, fill_opacity=.8, stroke_width=0).move_to([0, .6, 0])
        rim = Rectangle(width=max(21 * k, .036), height=.55, color=BELT, fill_color=BELT, fill_opacity=1, stroke_width=0).move_to([5.5, .6, 0], aligned_edge=RIGHT)
        t.at("Twenty one kilometres", FadeIn(base), FadeIn(rim), FadeIn(T("21 km", 5.3, 1.35, 40, BELT)), FadeIn(T("radius of the Earth: 6378 km", -1.6, -.1, 38, POINT)))
        t.at("Why should a satellite care", FadeIn(T("Why should a satellite care?", 0, -1.7, 46, VEC)))

    def p_miss_8(self, t):
        self.show([HD("it never stops")], rt=.4)
        o = np.array([-3.3, -.5, 0])
        n = ValueTracker(0)
        arc = always_redraw(lambda: VMobject(color=BELT, stroke_width=4).set_points_as_corners([pol(o, 1.12 + .075 * x / TAU, x) for x in np.linspace(0, max(.02, n.get_value()), 900)]))
        t.at("The belt pulls in every second", FadeIn(self.globe(o, .95, land=True)), FadeIn(arc), rt=.6)
        self.add(arc)
        t.at("more than fifteen turns", n.animate(rate_func=linear).set_value(15.5 * TAU), FadeIn(T("15.5 turns per day", 3.4, 1.0, 44)), rt=3)
        t.at("something large", FadeIn(T("small × often = large", 3.4, 0, 42, VEC)))
        t.at("eleven hundred kilometres off", FadeIn(T("1 day: 1120 km", 3.4, -1.1, 46, RED)))
        self.stop(arc)

    def p_miss_9(self, t):
        self.show([HD("error after one day: it depends on the start")], rt=.4)
        t.at("starts above the equator", FadeIn(self.bar(-2.4, -1.9, 3.4, BELT, "start: equator", "1120 km", 1.6)))
        t.at("about three hundred kilometres", FadeIn(self.bar(2.4, -1.9, 3.4 * MISS_N / MISS, BELT, "start: farther north", "310 km", 1.6)))

    def p_miss_10(self, t):
        self.show([FadeIn(self.fat(EPIC, 1.6))], rt=.5)
        t.at("the largest correction", FadeIn(T("1  the thick equator", 3.4, .7, 44, BELT)))
        t.at("the next one is the air", FadeIn(T("2  the air", 3.4, -.4, 44)))

    # ============================================================ 2 one equation for everything
    def p_cowell_1(self, t):
        self.show([HD("how do the forces get into the orbit?")], rt=.4)
        g = VGroup(*[self.card([s], (x, .3, 0), 2.6, 38, c) for x, s, c in ((-4.8, "equator", BELT), (-1.6, "air", GREY_A), (1.6, "Moon", GREY_A), (4.8, "light", VEC))])
        t.at("a list of forces", LaggedStart(*[FadeIn(m) for m in g], lag_ratio=.2), rt=1.2)
        t.at("a new formula for each", FadeIn(T("a new formula for each?", 0, -1.8, 46, VEC)))

    def p_cowell_2(self, t):
        self.show([HD("the equation of motion")], rt=.4)
        P = MathTex(r"\ddot{\mathbf r} =", r"-\frac{\mu}{r^3}\,\mathbf r", r"+\,\mathbf a_{\text{belt}}", r"+\,\mathbf a_{\text{air}}", r"+\,\mathbf a_{\text{Moon}}", r"+\,\dots", font_size=62).move_to([0, .5, 0])
        for k, c in zip(range(1, 5), (POINT, BELT, GREY_A, VEC)):
            P[k].set_color(c)
        t.at("minus mu over r cubed", FadeIn(P[:2]))
        t.at("The thick equator is one term", FadeIn(P[2]), rt=.6)
        t.at("the air is one term", FadeIn(P[3]), rt=.6)
        t.at("the Moon is one term", FadeIn(P[4:]), rt=.6)
        t.at("That's all", FadeIn(T("one more force = one more term", 0, -1.4, 44, VEC)))

    def p_cowell_3(self, t):
        self.show([FadeIn(T("Cowell's method", 0, 2.2, 52, VEC))], rt=.6)
        o = np.array([-3.6, -.5, 0])
        q = np.linspace(0, 5.2, 14)
        P = [o + [2.3 * np.cos(x) + .15, 1.5 * np.sin(x), 0] for x in q]
        t.at("a small moon of Jupiter", FadeIn(Circle(.6, color="#d9a066", fill_color="#d9a066", fill_opacity=1).move_to(o)), FadeIn(T("Jupiter", -3.6, -2.5, 36, "#d9a066")))
        t.at("step by step", LaggedStart(*[FadeIn(Dot(p, radius=.09)) for p in P], lag_ratio=.25), rt=2)
        head = np.array([3.6, .5, 0])
        tail = Polygon(head + [.05, .16, 0], head + [2.4, 1.0, 0], head + [2.6, .5, 0], head + [.1, -.14, 0], color=GREY_A, fill_color=GREY_A, fill_opacity=.45, stroke_width=0)
        t.at("Halley's comet", FadeIn(tail), FadeIn(Circle(.2, color=WHITE, fill_color=WHITE, fill_opacity=1).move_to(head)), FadeIn(T("Halley's comet", 3.8, -.9, 38)))

    def p_cowell_4(self, t):
        self.show([HD("six numbers, six equations")], rt=.4)
        t.at("The state is the position", FadeIn(tex(r"\mathbf y = [\,\mathbf r\,;\ \mathbf v\,]", size=62).move_to([0, 1.3, 0])))
        t.at("The position changes with", FadeIn(tex(r"\dot{\mathbf r} = \mathbf v", size=62, color=VC).move_to([0, 0, 0])))
        m = MathTex(r"\dot{\mathbf v} =", r"-\frac{\mu}{r^3}\,\mathbf r", r"+\,\mathbf a_{\text{belt}}", r"+\,\dots", font_size=62).move_to([0, -1.5, 0])
        m[1].set_color(POINT)
        m[2].set_color(BELT)
        t.at("And the velocity changes", FadeIn(m))

    def p_cowell_5(self, t):
        self.show([HD("your program")], rt=.4)
        rows = (("the state", "stays", GREEN, "The state stays"), ("the solver", "stays", GREEN, "The solver stays"), ("position in, acceleration out", "new", BELT, "one new function"))
        for k, (a, b, c, cue) in enumerate(rows):
            y = 1.1 - 1.15 * k
            t.at(cue, FadeIn(VGroup(txt(a, 42).move_to([-5.0, y, 0], aligned_edge=LEFT), txt(b, 42, c).move_to([4.2, y, 0]))))
        t.at("put a plus sign", FadeIn(tex(r"\cdots\ +\,\mathbf a_{\text{belt}}", size=62, color=BELT).move_to([0, -2.4, 0])))

    def p_cowell_6(self, t):
        self.show([HD("one rule")], rt=.4)
        t.at("the frame that stands still", FadeIn(T("add everything in ECI", 0, 1.7, 48, VEC)))
        g, ar = self.flow([("position", "in ECI"), ("frame of", "the Earth"), ("acceleration", "in ECI")], -.4, [VEC, POINT, VEC], 3.1, 34)
        t.at("easier to describe", FadeIn(g[0]), FadeIn(ar[0]), FadeIn(g[1]))
        t.at("turn the arrow back", FadeIn(ar[1]), FadeIn(g[2]), FadeIn(T("turn", -2.15, .85, 34, GREY_A)), FadeIn(T("turn back", 2.15, .85, 34, GREY_A)))

    def p_cowell_7(self, t):
        self.show([HD("isn't that a waste?")], rt=.4)
        t.at("The pull of the point", FadeIn(self.bar(-2.2, -2.0, 3.6, POINT, "the point", None, 1.8)))
        t.at("only the small rest", FadeIn(self.bar(2.2, -2.0, .03, BELT, "the rest", None, 1.8)))

    def p_cowell_8(self, t):
        o = np.array([-3.5, -.3, 0])
        self.show([FadeIn(self.globe(o, .75, land=True)), FadeIn(T("Encke's method", 3.4, 1.9, 48, VEC))], rt=.6)
        q = np.linspace(0, 1.6 * PI, 200)
        a = VMobject(color=POINT, stroke_width=5).set_points_as_corners([pol(o, 1.9, x) for x in q])
        b = VMobject(color=BELT, stroke_width=6).set_points_as_corners([pol(o, 1.9 + .022 * x * x, x) for x in q])
        t.at("the ellipse run along", Create(a), FadeIn(T("reference: the ellipse", 3.4, .9, 38, POINT)), rt=1.3)
        t.at("add up the small difference", Create(b), FadeIn(T("+ the small difference", 3.4, .2, 38, BELT)), rt=1.3)
        t.at("Today, a computer does", FadeIn(T("today: the simple way", 3.4, -1.2, 40, GREEN)), FadeIn(T("is fast enough", 3.4, -1.8, 40, GREEN)))

    def p_cowell_9(self, t):
        self.show([HD("the price of the simple way")], rt=.4)
        t.at("one path, for one satellite", FadeIn(T("one start, one path", -3.4, 1.0, 42)))
        t.at("change the start by a metre", FadeIn(T("new start: compute again", -3.4, .1, 38, GREY_A)))
        t.at("why something happens", FadeIn(self.card(["a formula:", Text("why", font_size=60, color=VEC)], (3.6, .75, 0), 3.8, 38)))
        t.at("only tell you what happens", FadeIn(self.card(["steps:", Text("what", font_size=60, color=BELT)], (3.6, -1.75, 0), 3.8, 38)))

    def p_cowell_10(self, t):
        self.show([FadeIn(T("Cowell's method", 0, 2.2, 48, VEC))], rt=.3)
        t.at("one equation for everything", FadeIn(self.eom(.6, 72, more=(r"+\,\dots",))))
        t.at("step by step", FadeIn(T("then go forward, step by step", 0, -1.3, 44, VEC)))

    # ============================================================ 3 how a computer walks
    def p_steps_1(self, t):
        self.show([HD("step by step")], rt=.4)
        P = [np.array([-5.6 + 1.6 * k, -1.6 + 2.6 * np.sin(.22 * k) ** 1.0, 0]) for k in range(8)]
        t.at("what does a computer really do", LaggedStart(*[AnimationGroup(FadeIn(Dot(p, radius=.12, color=VEC)), *([FadeIn(arrow2(P[k - 1], p, WHITE, 6, .2))] if k else [])) for k, p in enumerate(P)], lag_ratio=.3), rt=2.6)
        t.at("good equations give bad orbits", FadeIn(T("good equations, bad orbits", 0, -2.6, 44, RED)))

    def cos_chart(self):
        ax, P = self.chart((-6.0, -2.3), 7.0, 4.3, (0, .55), (0, .55), "time (s)", "y")
        x = np.linspace(0, .5, 60)
        return ax, P, self.curve(P, x, np.sin(x), GREEN, 7)

    def zoom(self):
        """The end values under a magnifier."""
        ax = Line([3.0, -2.2, 0], [3.0, 2.2, 0], color=GREY_B, stroke_width=4)
        Y = lambda y: -1.9 + 3.6 * (y - .479) / .021

        def mark(y, s, c):
            return VGroup(Line([2.75, Y(y), 0], [3.25, Y(y), 0], color=c, stroke_width=8), txt(s, 36, c).move_to([3.4, Y(y), 0], aligned_edge=LEFT))
        return VGroup(ax, txt("at 0.5 s, enlarged", 32, GREY_A).move_to([4.2, 2.55, 0])), mark

    def p_steps_2(self, t):
        ax, P, c = self.cos_chart()
        z, mark = self.zoom()
        self.show([FadeIn(ax)], rt=.6)
        t.at("the cosine of the time", FadeIn(tex(r"\dot y = \cos t", size=60, color=VEC).move_to([-3.9, 1.6, 0])))
        t.at("Here we know the true answer", Create(c), rt=1.2)
        t.at("zero point four seven nine", FadeIn(z), FadeIn(mark(np.sin(.5), "true: 0.479", GREEN)))

    def p_steps_3(self, t):
        ax, P, c = self.cos_chart()
        z, mark = self.zoom()
        self.show([FadeIn(ax), FadeIn(c), FadeIn(z), FadeIn(mark(np.sin(.5), "true: 0.479", GREEN))], rt=.5)
        t.at("go straight forward", Create(Line(P(0, 0), P(.5, .5), color=RED, stroke_width=6)), FadeIn(Dot(P(.5, .5), radius=.1, color=RED)), rt=1.5)
        t.at("zero point five", FadeIn(mark(.5, "1 step: 0.500", RED)))

    def p_steps_4(self, t):
        ax, P, c = self.cos_chart()
        z, mark = self.zoom()
        self.show([FadeIn(ax), FadeIn(c), FadeIn(z), FadeIn(mark(np.sin(.5), "true: 0.479", GREEN)), FadeIn(mark(.5, "1 step: 0.500", RED))], rt=.5)
        t.at("five small steps", LaggedStart(*[AnimationGroup(Create(Line(P(.1 * k, EUL[k]), P(.1 * k + .1, EUL[k + 1]), color=VEC, stroke_width=6)), FadeIn(Dot(P(.1 * k + .1, EUL[k + 1]), radius=.09, color=VEC))) for k in range(5)], lag_ratio=.6), rt=3)
        t.at("zero point four eight five", FadeIn(mark(EUL[-1], "5 steps: 0.485", VEC)))

    def p_steps_5(self, t):
        self.show([FadeIn(T("smaller steps are better", 0, 1.0, 44, GREY_A))], rt=.5)
        t.at("a billion", FadeIn(T("1 000 000 000 steps?", 0, -.4, 60, VEC)))

    def p_steps_6(self, t):
        self.show([HD("why not a billion steps?")], rt=.4)
        t.at("much more time", FadeIn(T("1   it takes too long", -3.3, 1.2, 42)))
        t.at("a limited number of digits", FadeIn(T("2   every step rounds", -3.2, .2, 42)))
        t.at("Every step rounds", FadeIn(T("0.099500416527", 3.4, 1.0, 46, VC)), FadeIn(T("0.0995004", 3.4, .2, 46, VEC)))
        t.at("more steps don't help", FadeIn(T("at some point, more steps don't help", 0, -1.8, 44, RED)))

    def p_steps_7(self, t):
        f = lambda x: np.exp(x)
        h = 1.2
        ax, P = self.chart((-6.0, -2.4), 6.6, 4.6, (0, 1.35), (.6, 3.6), None, None)
        x = np.linspace(0, h, 80)
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, f(x), GREEN, 5))], rt=.6)
        k1 = 1.0
        k2 = 1 + h / 2 * k1
        k3 = 1 + h / 2 * k2
        k4 = 1 + h * k3
        pts = ((0, 1, k1), (h / 2, k2, k2), (h / 2, k3, k3), (h, k4, k4))

        def slope(p, c, n):
            d = unit(P(p[0] + .1, p[1] + .1 * p[2]) - P(p[0], p[1]))
            q = P(p[0], p[1])
            return VGroup(Line(q - .55 * d, q + .55 * d, color=c, stroke_width=9), Dot(q, radius=.1, color=c), txt(str(n), 34, c).move_to(q + ([-.35, .42, 0] if n != 2 else [.35, -.4, 0])))
        t.at("Runge Kutta", FadeIn(T("Runge Kutta", 3.8, 1.9, 48, VEC)))
        t.at("At the start", FadeIn(slope(pts[0], VEC, 1)), FadeIn(T("1  at the start", 3.8, .9, 38)))
        t.at("twice in the middle", FadeIn(slope(pts[1], BELT, 2)), FadeIn(slope(pts[2], BELT, 3)), FadeIn(T("2, 3  in the middle", 3.8, .2, 38)))
        t.at("and at the end", FadeIn(slope(pts[3], RED, 4)), FadeIn(T("4  at the end", 3.8, -.5, 38)))
        t.at("Then it takes an average", FadeIn(T("one step: the average", 3.8, -1.7, 38, VEC)))

    def ring_steps(self, o, r, n, color=VEC, rad=.05):
        return VGroup(*[Dot(pol(o, r, TAU * k / n), radius=rad, color=color) for k in range(n)])

    def p_steps_8(self, t):
        self.show([FadeIn(self.globe(EPIC, 1.6, land=True)), FadeIn(Circle(2.1, color=GREY_D, stroke_width=4).move_to([*EPIC, 0]))], rt=.6)
        t.at("rule of thumb", FadeIn(T("a rule of thumb", 3.4, 1.8, 38, GREY_A)))
        g = self.ring_steps(EPIC, 2.1, 100)
        t.at("about one hundred steps", LaggedStart(*[FadeIn(d) for d in g], lag_ratio=.02), FadeIn(T("100 steps per turn", 3.4, .8, 46, VEC)), rt=2)
        t.at("one step per minute", FadeIn(T("low orbit: 1 per minute", 3.4, -.3, 42)))

    def landsat(self, second=True):
        a = self.bar(-2.6, -2.0, 3.6 * 47 / 936, GREEN, "1 minute", "47 m", 1.8)
        b = self.bar(2.6, -2.0, 3.6, RED, "3 minutes", "936 m", 1.8)
        return a, b

    def p_steps_9(self, t):
        self.show([HD("Landsat, 800 km high")], rt=.4)
        a, b = self.landsat()
        t.at("forty seven metres", FadeIn(a))
        t.at("steps of three minutes", FadeIn(VGroup(txt("3 minutes", 34, RED).move_to([2.6, -2.42, 0]), txt("?", 90, RED).move_to([2.6, -1.2, 0]))))
        t.at("Three times bigger", FadeIn(T("three times bigger?", 2.6, .4, 42, VEC)))

    def p_steps_10(self, t):
        a, b = self.landsat()
        self.show([HD("Landsat, 800 km high"), FadeIn(a)], rt=.4)
        t.at("steps are three times longer", FadeIn(b))
        t.at("twenty times larger", FadeIn(VGroup(*[txt(s, 42, VEC) for s in ("steps × 3", "error × 20")]).arrange(DOWN, buff=.3).move_to([-2.6, .9, 0])))

    def longpic(self, o=(-2.3, -.15), k=1.55e-4):
        on = On(LONG, (o[0] + LONG.a * LONG.e * k, o[1]), k)
        return on, VGroup(self.globe(on.o, RE * k), on.path(GREY_D, 4))

    def p_steps_11(self, t):
        on, g = self.longpic()
        f = ValueTracker(.86)
        s = self.fly(on, f, 1.1)
        self.show([FadeIn(g), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("Down at the lowest point", FadeIn(T("fast: short steps", 4.4, 1.2, 38, RED)), f.animate(rate_func=linear).set_value(1.12), rt=2.6)
        t.at("Far out, it almost", FadeIn(T("slow: long steps", 4.4, .3, 38, GREEN)), f.animate(rate_func=smooth).set_value(1.45), rt=2)
        t.at("One fixed step can't", FadeIn(T("one step length", 4.4, -.9, 38, VEC)), FadeIn(T("doesn't fit both", 4.4, -1.5, 38, VEC)))
        self.stop(s)

    def p_steps_12(self, t):
        self.show([HD("the step decides")], rt=.4)
        t.at("For a circle", FadeIn(self.globe((-3.4, .1), .9)), FadeIn(self.ring_steps((-3.4, .1), 1.45, 24, VEC, .07)), FadeIn(T("circle: one length", -3.4, -2.3, 40)))
        k = 7.5e-5
        c = np.array([3.4 + LONG.a * LONG.e * k, .1, 0])
        t.at("For a long ellipse", FadeIn(self.globe(c, RE * k)), FadeIn(VGroup(*[Dot(c + k * np.array([*p, 0]), radius=.06, color=VEC) for p in STEP_P])), FadeIn(T("ellipse: changing length", 3.4, -2.3, 40)))

    # ============================================================ 4 small steps where it's fast
    def p_trust_1(self, t):
        self.show([HD("the right step")], rt=.4)
        a, b = np.array([-4.6, -.6, 0]), np.array([2.6, .8, 0])
        t.at("the right step on its own", FadeIn(Dot(a, radius=.14, color=VEC)), FadeIn(arrow2(a, b, WHITE, 8)))
        t.at("doesn't know the true answer", FadeIn(txt("?", 110, RED).move_to([3.6, .9, 0])), FadeIn(T("the true answer: unknown", 0, -1.8, 42)))

    def p_trust_2(self, t):
        self.show([HD("each step twice")], rt=.4)
        a = np.array([-5.6, -.9, 0])
        e1, e2 = np.array([-1.2, 1.4, 0]), np.array([-.9, -.1, 0])
        t.at("two methods of different quality", FadeIn(Dot(a, radius=.13)), FadeIn(arrow2(a, e1, POINT, 7)), FadeIn(arrow2(a, e2, BELT, 7)))
        t.at("compares the two answers", FadeIn(DashedLine(e1 + [.15, -.1, 0], e2 + [.05, .25, 0], color=RED, stroke_width=6)), FadeIn(T("how far apart?", -3.2, -2.0, 38, RED)))
        t.at("If they agree", FadeIn(T("close: the step was fine", 3.4, .9, 38, GREEN)))
        t.at("If they don't", FadeIn(T("far: try a shorter one", 3.4, 0, 38, RED)))
        m = a + .42 * (e1 - a), a + .42 * (e2 - a) + [0, .22, 0]
        t.at("tries again with a shorter one", FadeIn(Dot(m[0], radius=.1, color=VEC)), FadeIn(Dot(m[1], radius=.1, color=VEC)))

    def p_trust_3(self, t):
        on, g = self.longpic()
        self.show([FadeIn(g)], rt=.6)
        dots = VGroup(*[Dot(on.o + on.k * np.array([*p, 0]), radius=.075, color=VEC) for p in STEP_P])
        t.at("Each dot is one step", LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=.05), rt=3)
        t.at("a step every few minutes", FadeIn(T("near: a few minutes", 4.3, .9, 36, RED)))
        t.at("almost an hour", FadeIn(T("far: almost 1 hour", 4.3, .1, 36, GREEN)))
        t.at("Nobody told it", FadeIn(T("it finds them itself", 4.5, -1.1, 36, GREY_A)))

    def p_trust_4(self, t):
        self.show([HD("how close is close enough?")], rt=.4)
        t.at("called a tolerance", FadeIn(T("tolerance", 0, 1.3, 50, VEC)))
        t.at("The relative tolerance", FadeIn(self.card([Text("rtol", font_size=48, color=POINT), "a share of the value"], (-3.4, -.5, 0), 5.0, 36, POINT)))
        t.at("The absolute tolerance", FadeIn(self.card([Text("atol", font_size=48, color=BELT), "a fixed amount"], (3.4, -.5, 0), 5.0, 36, BELT)))
        t.at("as large as both together", FadeIn(T("allowed error  =  atol + rtol · | value |", 0, -2.4, 44)))

    def p_trust_5(self, t):
        self.show([HD("the most common trap")], rt=.4)
        t.at("takes its own values", FadeIn(self.card([Text("solve_ivp(f, span, y0)", font="DejaVu Sans Mono", font_size=36)], (0, 1.1, 0), 8.0, 36)))
        t.at("one part in a thousand", FadeIn(T("rtol = 0.001, if you say nothing", 0, -.6, 46, RED)))
        t.at("what it means for an orbit", FadeIn(T("fine for an orbit?", 0, -1.8, 46, VEC)))

    def p_trust_6(self, t):
        self.show([FadeIn(self.globe(EPIC, 1.6, land=True)), FadeIn(arrow2(np.array([*EPIC, 0]), pol(EPIC, 2.05, .7), WHITE, 7)), FadeIn(sat(pol(EPIC, 2.15, .7), 1.2))], rt=.6)
        t.at("six thousand eight hundred", FadeIn(T("r = 6800 km", 3.4, 1.4, 48)))
        t.at("One part in a thousand", FadeIn(T("× 0.001", 3.4, .5, 48, RED)))
        t.at("almost seven kilometres", FadeIn(T("= 6.8 km", 3.4, -.4, 48, RED)))
        t.at("in each single step", FadeIn(T("allowed in every step", 3.4, -1.4, 40, GREY_A)))

    def p_trust_7(self, t):
        ax, P = self.chart((-5.4, -2.5), 11.0, 4.6, (0, 160), (-330, 500), None, "height (km)")
        ax[1].set_opacity(0)
        gr = Rectangle(width=11.0, height=P(0, 0)[1] - P(0, -330)[1], fill_color=GROUND, fill_opacity=.35, stroke_width=0).move_to(P(0, -330), aligned_edge=DL)
        gr.audit_ok = True
        xt = VGroup(*[VGroup(Line(P(m, 0) + .08 * DOWN, P(m, 0) + .08 * UP, color=WHITE, stroke_width=4), txt(s, 30).move_to(P(m, 0) + .32 * DOWN)) for m, s in ((40, "40 min"), (80, "80"), (120, "120"))])
        self.show([FadeIn(gr), FadeIn(ax), FadeIn(xt), FadeIn(txt("ground", 32, GROUND).move_to(P(148, -290)))], rt=.6)
        t.at("The orbit is a circle", Create(Line(P(0, 420), P(160, 420), color=GREEN, stroke_width=6)), FadeIn(txt("true: 420 km", 36, GREEN).move_to(P(135, 480))), rt=1)
        x = CR_T / 60
        a = x <= 80
        t.at("After eighty minutes", Create(self.curve(P, x[a], CR_H[a], RED, 7)), rt=2.4)
        b = x >= 80
        t.at("two and a half hours", Create(self.curve(P, x[b], CR_H[b], RED, 7)), FadeIn(txt("default tolerance", 36, RED).move_to(P(62, 270), aligned_edge=LEFT)), rt=2)

    def p_trust_8(self, t):
        self.show([HD("what was wrong?"), FadeIn(VGroup(self.tick((-3.2, 1.3)), txt("the equations", 42).move_to([-2.5, 1.3, 0], aligned_edge=LEFT)))], rt=.4)
        for k, (cue, s) in enumerate((("The start was correct", "the start"), ("no error message", "no error message"))):
            y = .45 - .85 * k
            t.at(cue, FadeIn(VGroup(self.tick((-3.2, y)), txt(s, 42).move_to([-2.5, y, 0], aligned_edge=LEFT))))
        t.at("Only the tolerance was wrong", FadeIn(VGroup(txt("×", 60, RED).move_to([-3.2, -1.25, 0]), txt("the tolerance", 42, RED).move_to([-2.5, -1.25, 0], aligned_edge=LEFT))))
        t.at("setting the tolerances yourself", FadeIn(T("always set rtol and atol yourself", 0, -2.4, 46, VEC)))

    def p_trust_9(self, t):
        self.show([HD("the absolute tolerance has no unit")], rt=.4)
        t.at("the units of your state", FadeIn(T("atol = 0.001", 0, 1.5, 50, BELT)))
        t.at("If you work in metres", FadeIn(self.card(["state in m", Text("1 mm", font_size=52, color=GREEN)], (-3.2, -.3, 0), 4.2, 38)))
        t.at("If you work in kilometres", FadeIn(self.card(["state in km", Text("1 m", font_size=52, color=RED)], (3.2, -.3, 0), 4.2, 38)))
        t.at("counts for the velocity", FadeIn(T("and for the velocity: m/s or km/s", 0, -2.3, 42, VC)))

    def p_trust_10(self, t):
        self.show([], rt=.2)
        t.at("how small is small enough", FadeIn(T("How small is small enough?", 0, .7, 52, VEC)))
        t.at("How can you find out", FadeIn(T("How do you find out yourself?", 0, -.7, 46)))

    def p_trust_11(self, t):
        a = np.array([-5.2, -1.6, 0])
        q = np.linspace(0, 1, 60)
        c1 = VMobject(color=BELT, stroke_width=6).set_points_as_corners([a + [6.6 * x, 3.2 * x * (1.55 - .85 * x), 0] for x in q])
        c2 = VMobject(color=GREEN, stroke_width=6).set_points_as_corners([a + [6.6 * x, 3.2 * x * (1.55 - 1.05 * x), 0] for x in q])
        self.show([HD("ask your program")], rt=.4)
        t.at("Compute the orbit", Create(c1), FadeIn(T("first run", -2.7, 1.5, 36, BELT)), rt=1.2)
        t.at("both tolerances cut in half", Create(c2), FadeIn(T("half the tolerances", -.6, -1.5, 36, GREEN)), rt=1.2)
        t.at("If the end point moves", FadeIn(self.span(c1.get_end() + [.25, 0, 0], c2.get_end() + [.25, 0, 0], RED)), FadeIn(T("Does the end move?", 4.3, .3, 34, VEC)))
        t.at("you weren't there yet", FadeIn(T("then tighten again", 4.3, -.5, 36)))

    def p_trust_12(self, t):
        self.show([HD("who chooses what?")], rt=.4)
        t.at("chooses its steps", FadeIn(T("the solver: the steps", 0, .9, 50)))
        t.at("you choose the tolerance", FadeIn(T("you: the tolerance", 0, -.2, 50, VEC)))
        t.at("The default values", FadeIn(T("the default values aren't for orbits", 0, -1.7, 42, RED)))

    # ============================================================ 5 a pull is a slope
    def p_hill_1(self, t):
        self.show([FadeIn(self.fat(EPIC, 1.6))], rt=.5)
        s = np.array([.6, 1.6, 0])
        rng = np.random.default_rng(4)
        P = [np.array([EPIC[0], EPIC[1], 0]) + [1.6 * 1.17 * r * np.cos(a), 1.6 * r * np.sin(a), 0] for r, a in zip(np.sqrt(rng.random(22)) * .95, rng.random(22) * TAU)]
        g = VGroup(*[arrow2(s, s + .3 * (p - s), BELT, 4, .13) for p in P])
        g.audit_ok = True
        t.at("a million small arrows", FadeIn(sat(s, 1.4)), LaggedStart(*[FadeIn(m) for m in g], lag_ratio=.04), FadeIn(T("a million arrows?", 3.8, .2, 42)), rt=1.8)
        t.at("a much more elegant way", FadeIn(T("a better way", 3.8, -.9, 48, VEC)))

    def contours(self):
        """A mountain map: height = a bump; contour lines of its height, exact."""
        c = np.array([-3.4, -.1, 0])
        g = VGroup()
        for h in (.15, .3, .45, .6, .75, .9):
            r = np.sqrt(-np.log(h))
            g.add(VMobject(color=interpolate_color(ManimColor("#3a6b4a"), ManimColor("#c9a36a"), h), stroke_width=5).set_points_as_corners([c + r * np.array([1.95 * np.cos(q), 1.45 * np.sin(q), 0]) for q in np.linspace(0, TAU, 90)]))
        return c, g

    def p_hill_2(self, t):
        c, g = self.contours()
        self.show([HD("a map of the mountains"), FadeIn(g)], rt=.6)
        p = c + np.array([1.55, -1.0, 0])
        up = unit(np.array([-(p - c)[0] / 1.95 ** 2, -(p - c)[1] / 1.45 ** 2, 0]))
        t.at("one number, the height", FadeIn(Dot(p, radius=.12)), FadeIn(T("height: one number", 3.4, 1.2, 42)))
        t.at("goes up most steeply", FadeIn(arrow2(p, p + 1.15 * up, VEC, 9)), FadeIn(T("the arrow: steepest way up", 3.4, .2, 34, VEC)))
        t.at("how steep it is", FadeIn(T("its length: how steep", 3.4, -.7, 34, VEC)))

    def p_hill_3(self, t):
        v = View(30, 20).at((-3.6, -.7), 2.1)
        o = v.p(np.zeros(3))
        self.show([FadeIn(T("the gradient", 0, 2.2, 52, VEC))], rt=.5)
        g = VGroup(*[arrow2(o, v.p(e), c, 7) for e, c in zip(np.eye(3), AXES)], Dot(o, radius=.12))
        t.at("three directions", FadeIn(g))
        t.at("so it has three parts", FadeIn(tex(r"\nabla U", size=72, color=VEC).move_to([.4, -.4, 0])), FadeIn(tex("=", size=64).move_to([1.6, -.4, 0])))
        rows = (("a little bit along x", r"\partial U/\partial x", C1), ("How much along y", r"\partial U/\partial y", C2), ("How much along z", r"\partial U/\partial z", C3))
        for k, (cue, s, c) in enumerate(rows):
            t.at(cue, FadeIn(tex(s, size=54, color=c).move_to([3.4, .7 - 1.1 * k, 0])), rt=.6)

    def p_hill_4(self, t):
        self.show([HD("a map for gravity")], rt=.4)
        o = np.array([-3.4, -.4, 0])
        g = VGroup(*[Circle(r, color=interpolate_color(ManimColor("#ffd24a"), ManimColor("#27405a"), k / 5), stroke_width=5).move_to(o) for k, r in enumerate((.95, 1.15, 1.4, 1.7, 2.05, 2.45))])
        t.at("For each place around the Earth", FadeIn(self.globe(o, .8, land=True)), FadeIn(g))
        t.at("called the potential", FadeIn(T("the potential", 3.4, 1.4, 44, VEC)))
        t.at("mu divided by r", FadeIn(tex(r"U = \frac{\mu}{r}", size=72, color=POINT).move_to([3.4, .1, 0])))
        t.at("the gradient of it", FadeIn(tex(r"\mathbf a = \nabla U", size=66, color=VEC).move_to([3.4, -1.6, 0])))

    def p_hill_5(self, t):
        self.show([HD("a test with numbers"), FadeIn(T("μ / r in km²/s²", 1.6, 1.6, 34, GREY_B))], rt=.4)
        for cue, y, a, b in (("At a height of five hundred", .8, "500 km", "57.9518"), ("One kilometre higher", 0, "501 km", "57.9434")):
            t.at(cue, FadeIn(VGroup(txt(a, 44, GREY_A).move_to([-2.6, y, 0]), txt(b, 50, POINT).move_to([1.6, y, 0]))))
        t.at("over one kilometre, it falls", FadeIn(Line([-.2, -.45, 0], [3.4, -.45, 0], stroke_width=4)), FadeIn(txt("0.0084", 50, VEC).move_to([1.86, -1.1, 0])), FadeIn(txt("difference", 44, GREY_A).move_to([-2.6, -1.1, 0])))

    def p_hill_6(self, t):
        self.show([HD("in metres")], rt=.3)
        t.at("eight point four metres", FadeIn(tex(r"0.0084\ \mathrm{km/s^2} = 8.4\ \mathrm{m/s^2}", size=60, color=VEC).move_to([0, 1.0, 0])))
        t.at("exactly the pull of the Earth", FadeIn(tex(r"\frac{\mu}{r^2} = 8.4\ \mathrm{m/s^2}", size=60, color=POINT).move_to([0, -.6, 0])))
        t.at("two numbers from the map", FadeIn(T("two numbers from the map: enough", 0, -2.2, 42)))

    def peak(self):
        """The potential of a point against the distance on both sides of the Earth."""
        ax, P = self.chart((-5.6, -2.3), 7.6, 4.2, (-26000, 26000), (0, 64), None, "potential")
        L = [self.curve(P, s * np.linspace(RE, 26000, 90), MU / np.linspace(RE, 26000, 90), POINT, 7) for s in (-1, 1)]
        e = Circle(.42, color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(P(0, 0) + .0 * UP)
        return P, VGroup(ax[1], ax[-1], *L, e)

    def p_hill_7(self, t):
        P, g = self.peak()
        self.show([FadeIn(g)], rt=.6)
        x = 15000
        p = P(x, MU / x) + np.array([.12, .2, 0])
        t.at("a ball rolls down a hill", FadeIn(Dot(p, radius=.17, color=GREY_A)), FadeIn(arrow2(p + [.25, .05, 0], P(23000, MU / 23000) + [.1, .3, 0], GREY_A, 6)), FadeIn(T("a ball: down", 4.4, .8, 40, GREY_A)))
        t.at("Why does the satellite fall", FadeIn(arrow2(p + [-.1, .25, 0], P(9000, MU / 9000) + [.25, .25, 0], VEC, 8)), FadeIn(T("a satellite: up?", 4.4, -.1, 40, VEC)))

    def p_hill_8(self, t):
        self.show([HD("a choice of sign")], rt=.4)
        t.at("in our course", FadeIn(self.card(["our course", tex(r"U = +\frac{\mu}{r}", size=54, color=POINT), tex(r"\mathbf a = +\nabla U", size=54, color=VEC)], (-3.3, .1, 0), 4.8, 36, VEC)))
        t.at("Other books", FadeIn(self.card(["other books", tex(r"U = -\frac{\mu}{r}", size=54, color=POINT), tex(r"\mathbf a = -\nabla U", size=54, color=GREY_A)], (3.3, .1, 0), 4.8, 36)))
        t.at("if you mix them", FadeIn(T("never mix them", 0, -2.5, 46, RED)))

    def p_hill_9(self, t):
        self.show([], rt=.2)
        t.at("one number better", FadeIn(T("57.95", -3.0, .3, 72, POINT)), FadeIn(arrow2([1.8, -.6, 0], [4.2, 1.2, 0], VEC, 10, .32)), FadeIn(T("or", -.3, .3, 44, GREY_A)))

    def p_hill_10(self, t):
        self.show([HD("numbers are easy to add")], rt=.4)
        o = np.array([-3.4, -.3, 0])
        rng = np.random.default_rng(8)
        blob = VMobject(color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=4).set_points_smoothly([o + (1.5 + .25 * np.sin(3 * q + 1) + .15 * np.cos(5 * q)) * np.array([np.cos(q), np.sin(q), 0]) for q in np.linspace(0, TAU, 30)])
        cells = VGroup(*[Square(.2, color=BELT, fill_color=BELT, fill_opacity=.6, stroke_width=2).move_to(o + [x, y, 0]) for x, y in rng.uniform(-.95, .95, (14, 2))])
        t.at("a strange shape", FadeIn(blob))
        t.at("each piece gives a number", FadeIn(cells), FadeIn(tex(r"U = U_1 + U_2 + U_3 + \dots", size=54, color=BELT).move_to([3.2, .7, 0])))
        t.at("when you take the gradient", FadeIn(tex(r"\mathbf a = \nabla U", size=66, color=VEC).move_to([3.2, -1.0, 0])))

    def p_hill_11(self, t):
        self.show([], rt=.2)
        t.at("one number for each place", FadeIn(T("the potential: a map", 0, 1.8, 46)))
        t.at("Its gradient is the acceleration", FadeIn(tex(r"\mathbf a = \nabla U", size=76, color=VEC).move_to([0, .4, 0])))
        t.at("mu over r", FadeIn(tex(r"\text{point:}\quad U = \frac{\mu}{r}", size=64, color=POINT).move_to([0, -1.4, 0])))

    # ============================================================ 6 what the belt does
    def p_belt_1(self, t):
        o = np.array([-2.6, -.6, 0])
        self.show([FadeIn(self.fat(o, 1.3))], rt=.5)
        t.at("above the equator", FadeIn(sat(o + [2.6, 0, 0], 1.4)), FadeIn(DashedLine(o, o + [2.3, 0, 0], color=GREY_A, stroke_width=4)))
        t.at("above a pole", FadeIn(sat(o + [0, 2.6, 0], 1.4)), FadeIn(DashedLine(o, o + [0, 2.4, 0], color=GREY_A, stroke_width=4)))
        t.at("Where does the thick Earth", FadeIn(T("Where does it", 4.0, .5, 46, VEC)), FadeIn(T("pull harder?", 4.0, -.2, 46, VEC)))

    def weights(self, o, r, n=16, flat=1.0):
        return VGroup(*[Dot(o + [r * np.cos(TAU * k / n), flat * r * np.sin(TAU * k / n), 0], radius=.11, color=BELT) for k in range(n)])

    def p_belt_2(self, t):
        o = np.array([-3.8, -.3, 0])
        you = o + [6.0, 0, 0]
        self.show([HD("above the equator")], rt=.4)
        t.at("a ring of small weights", FadeIn(self.weights(o, 1.8)), FadeIn(T("a ring", -3.8, 1.9, 38, BELT)))
        t.at("in one point at the centre", FadeIn(Dot(o, radius=.17, color=POINT)), FadeIn(T("a point", -3.8, -.85, 38, POINT)))
        t.at("you're above the equator", FadeIn(sat(you, 1.4)), FadeIn(T("you", you[0], -1.1, 38)))
        t.at("closer to you", FadeIn(Line(o + [1.8, 0, 0], you + [-.6, 0, 0], color=GREEN, stroke_width=7)), FadeIn(T("near side", .2, .35, 34, GREEN)))
        t.at("is farther away", FadeIn(VGroup(*[DashedLine(o + [-1.8, y, 0], you + [-.6, y, 0], color=RED, stroke_width=4) for y in (0,)]).shift(.0 * UP + .18 * DOWN)), FadeIn(T("far side", .2, -.65, 34, RED)))

    def p_belt_3(self, t):
        o = np.array([-3.8, .5, 0])
        you = o + [6.0, 0, 0]
        self.show([FadeIn(self.weights(o, 1.8)), FadeIn(Dot(o, radius=.17, color=POINT)), FadeIn(sat(you, 1.4))], rt=.5)
        t.at("with the square of the distance", FadeIn(tex(r"\frac{1}{(\text{distance})^2}", size=50).move_to([5.0, -1.0, 0])))
        t.at("the close side wins", FadeIn(arrow2(you + [-.5, .25, 0], you + [-2.6, .25, 0], GREEN, 9)), FadeIn(arrow2(you + [-.5, -.25, 0], you + [-1.25, -.25, 0], RED, 9)))
        t.at("three tenths of your distance", FadeIn(self.span(o, o + [1.8, 0, 0], WHITE)), FadeIn(txt("0.3", 36).move_to(o + [.9, .4, 0])))
        t.at("seven percent harder", FadeIn(T("ring: 7 % harder than the point", 0, -2.4, 46, VEC)))

    def p_belt_4(self, t):
        o = np.array([-3.4, -1.6, 0])
        you = o + [0, 4.0, 0]
        g = self.weights(o, 1.2, 14, .28)
        self.show([FadeIn(T("above the pole", 3.4, 2.4, 38, GREY_B)), FadeIn(g), FadeIn(Dot(o, radius=.16, color=POINT))], rt=.5)
        t.at("look down at the ring", FadeIn(sat(you, 1.4)))
        t.at("farther away from you", FadeIn(Line(you + [0, -.3, 0], o, color=POINT, stroke_width=6)), *[FadeIn(Line(you + [0, -.3, 0], o + [s * 1.2, 0, 0], color=BELT, stroke_width=5)) for s in (-1, 1)], FadeIn(T("every weight: farther", 3.4, 1.2, 40, BELT)))
        t.at("a bit to the side", FadeIn(T("side parts cancel", 3.4, .3, 40, GREY_A)))
        t.at("twelve percent less", FadeIn(T("ring: 12 % less", 3.4, -1.0, 48, VEC)))

    def two_faces(self, o, R=1.45):
        o = np.array([o[0], o[1], 0.0])
        g = [VGroup(*[arrow2(o + [s * (1.17 * R + 1.0), 0, 0], o + [s * (1.17 * R + .2), 0, 0], BELT, 10, .28) for s in (-1, 1)]),
             VGroup(*[arrow2(o + [0, s * (R + .15), 0], o + [0, s * (R + 1.3), 0], BELT, 10, .28) for s in (-1, 1)])]
        return g

    def p_belt_5(self, t):
        o = (-2.7, -.15)
        a, b = self.two_faces(o, 1.4)
        self.show([FadeIn(self.fat(o, 1.4))], rt=.5)
        t.at("the extra arrow points in", FadeIn(a), FadeIn(T("equator: in", 4.0, .8, 46, BELT)))
        t.at("something is missing", FadeIn(T("poles: less pull", 4.0, -.2, 40, GREY_A)))
        t.at("an extra arrow that points out", FadeIn(b), FadeIn(T("poles: out", 4.0, -1.1, 46, BELT)))

    def p_belt_6(self, t):
        o = np.array([-2.7, -.15, 0])
        self.show([FadeIn(self.fat(o, 1.0, belt=False))], rt=.5)
        t.at("Every arrow is only the extra part", FadeIn(self.field(o, r=1.5, L=1.15)), FadeIn(T("only the extra part", 4.0, 1.5, 40, BELT)), rt=1.2)
        t.at("Over the equator, it points in", FadeIn(T("equator: in", 4.0, .5, 40)))
        t.at("twice as long", FadeIn(T("poles: out, twice", 4.0, -.3, 38, VEC)))
        t.at("in between, it turns", FadeIn(T("in between: it turns", 4.0, -1.1, 38)))

    def p_belt_7(self, t):
        self.show([HD("a contradiction?")], rt=.4)
        t.at("a scale shows more", FadeIn(self.card(["on the ground", Text("the pole: more", font_size=44, color=VEC)], (-3.3, .2, 0), 5.0, 36)))
        t.at("the pull is weaker there", FadeIn(self.card(["our picture", Text("the pole: less", font_size=44, color=BELT)], (3.3, .2, 0), 5.0, 36)))
        t.at("Is that a contradiction", FadeIn(txt("?", 90, RED).move_to([0, -2.0, 0])))

    def p_belt_8(self, t):
        o = np.array([-3.3, -.3, 0])
        self.show([FadeIn(self.fat(o, 1.7, belt=False)), FadeIn(Circle(2.35, color=GREY_B, stroke_width=4).move_to(o))], rt=.6)
        t.at("twenty one kilometres closer", FadeIn(Dot(o + [0, 1.7, 0], radius=.13, color=VEC)), FadeIn(T("pole: 21 km closer", 3.6, 1.3, 40, VEC)))
        t.at("turns under you", FadeIn(Dot(o + [1.7 * 1.17, 0, 0], radius=.13, color=GREEN)), FadeIn(T("equator: it turns", 3.6, .4, 40, GREEN)))
        t.at("the same distance from the centre", *[FadeIn(sat(o + 2.35 * np.array(d), 1.1)) for d in ([0, 1.0, 0], [1.0, 0, 0])], FadeIn(T("our picture:", 3.6, -.9, 38, BELT)), FadeIn(T("the same distance", 3.6, -1.5, 38, BELT)))

    def p_belt_9(self, t):
        o = np.array([-3.4, -.9, 0])
        a = 40 * D
        p = pol(o, 2.9, a)
        f = pull_belt(np.array([np.cos(a), 0, np.sin(a)]) * (RE + 500)) / np.linalg.norm(A_PO)
        e = p + 2.1 * np.array([f[0], f[2], 0])
        self.show([FadeIn(self.fat(o, 1.35)), FadeIn(sat(p, 1.3))], rt=.5)
        t.at("doesn't point straight to the centre", FadeIn(DashedLine(p, o, color=GREY_B, stroke_width=4)), FadeIn(arrow2(p, e, BELT, 10, .3)))
        t.at("towards the plane of the equator", FadeIn(DashedLine(o + [-2.8, 0, 0], o + [4.6, 0, 0], color=POINT, stroke_width=5)), FadeIn(T("to the equator", 4.0, .6, 42, BELT)), FadeIn(T("the equator", 3.6, -1.35, 34, POINT)))
        t.at("turn the whole orbit", FadeIn(T("lecture 2: it turns the orbit", 2.6, -2.5, 36, VEC)))

    def p_belt_10(self, t):
        o = (-2.9, -.15)
        a, b = self.two_faces(o, 1.35)
        self.show([FadeIn(self.fat(o, 1.35))], rt=.4)
        t.at("harder over the equator", FadeIn(a), FadeIn(T("equator: harder", 3.8, .9, 44)))
        t.at("weaker over the poles", FadeIn(b), FadeIn(T("poles: weaker, twice", 3.8, 0, 42, VEC)))
        t.at("pulls towards the equator", FadeIn(T("between: sideways", 3.8, -.9, 40)))

    # ============================================================ 7 reading the formula
    def p_formula_1(self, t):
        self.show([HD("the belt as a potential")], rt=.4)
        f = self.u_formula(None, .5, 74)
        t.at("the part of the potential", FadeIn(f))
        t.at("a product of four things", *[FadeIn(txt(str(k), 40, VEC).move_to([f[k].get_center()[0], -1.1, 0])) for k in range(1, 5)])

    def p_formula_2(self, t):
        self.show([FadeIn(self.u_formula((1,)))], rt=.5)
        t.at("the potential of the point", FadeIn(tex(r"\frac{\mu}{r}", size=70, color=POINT).move_to([-3.4, -1.1, 0])), FadeIn(T("the potential of the point", 1.6, -.8, 42, POINT)))
        t.at("which share of it", FadeIn(T("the rest: which share of it", 1.6, -1.6, 38, GREY_A)))

    def p_formula_3(self, t):
        self.show([FadeIn(self.u_formula((2,)))], rt=.5)
        t.at("how strong the belt is", FadeIn(T("how strong the belt is", 0, -.4, 44)))
        t.at("zero point zero zero one", FadeIn(tex(r"J_2 = 0.0010826", size=66, color=VEC).move_to([0, -1.4, 0])))
        t.at("a measured value", FadeIn(T("measured, from satellites", 0, -2.4, 40, GREY_A)))

    def p_formula_4(self, t):
        ax, P = self.chart((-5.6, -2.4), 6.0, 2.7, (1, 7), (0, 1.02), None, None)
        self.show([FadeIn(self.u_formula((3,), 1.7, 56)), FadeIn(ax), FadeIn(txt("distance r / R", 30, GREY_B).move_to([-1.6, -2.75, 0]))], rt=.5)
        x = np.linspace(1, 7, 120)
        t.at("fade away with height", Create(self.curve(P, x, x ** -3, BELT, 7)), FadeIn(T("the belt", 3.6, -1.5, 44, BELT)), rt=1.2)
        t.at("The pull of the point", Create(self.curve(P, x, 1 / x, POINT, 7)), FadeIn(T("the point", 3.6, -.6, 44, POINT)), rt=1.2)

    def p_formula_5(self, t):
        o = np.array([-3.4, -1.7, 0])
        a = 42 * D
        self.show([FadeIn(self.u_formula((4,), 1.8, 56))], rt=.5)
        p = pol(o, 3.0, a)
        t.at("It only asks for z over r", FadeIn(self.globe(o, .85, View(20, 0))), FadeIn(sat(p, 1.1)), FadeIn(arrow2(o, p - .2 * unit(p - o), RC, 7)), FadeIn(Line([p[0], o[1], 0], p, color=C3, stroke_width=6)), FadeIn(DashedLine(o, [1.0, o[1], 0], color=GREY_B, stroke_width=4)),
             FadeIn(tex("z", size=48, color=C3).move_to([p[0] + .3, -.6, 0])), FadeIn(tex("r", size=48, color=RC).move_to([-2.6, -.4, 0])))
        t.at("the sine of your latitude", FadeIn(Arc(1.3, 0, a, color=VEC, stroke_width=7).shift(o)), FadeIn(tex(r"\phi", size=52, color=VEC).move_to(pol(o, 1.65, a / 2))), FadeIn(tex(r"\frac{z}{r} = \sin\phi", size=62, color=VEC).move_to([4.0, -.4, 0])))
        t.at("how far north or south", FadeIn(T("how far north or south", 4.0, -1.7, 36)))

    def p_formula_6(self, t):
        self.show([FadeIn(tex(r"P_2(x) = \tfrac12\left(3x^2 - 1\right)", size=64).move_to([0, 1.9, 0]))], rt=.5)
        t.at("On the equator", FadeIn(T("equator", -4.0, .4, 42, GREY_A)), FadeIn(tex(r"z = 0:\quad P_2 = -\tfrac12", size=58, color=BELT).move_to([1.4, .4, 0])))
        t.at("Over a pole", FadeIn(T("pole", -4.0, -.9, 42, GREY_A)), FadeIn(tex(r"\tfrac{z}{r} = 1:\quad P_2 = +1", size=58, color=VEC).move_to([1.4, -.9, 0])))
        t.at("it changes its sign", FadeIn(T("other sign, and twice as large", 0, -2.3, 44)))

    def bands(self, o, R, n):
        """The zones of a zonal term: positive and negative bands of latitude."""
        leg = np.polynomial.legendre.Legendre.basis(n)
        z = np.concatenate([[-1], np.sort(leg.roots().real) if n else [], [1]])
        g = VGroup()
        o = np.array([o[0], o[1], 0.0])
        for a, b in zip(z, z[1:]):
            c = BELT if leg((a + b) / 2) * (-1 if n == 2 else 1) > 0 else "#24405e"
            q = np.linspace(np.arcsin(a), np.arcsin(b), 20)
            m = Polygon(*[o + R * np.array([np.cos(x), np.sin(x), 0]) for x in q], *[o + R * np.array([-np.cos(x), np.sin(x), 0]) for x in q[::-1]], color=c, fill_color=c, fill_opacity=.9, stroke_width=2)
            m.audit_ok = True
            g.add(m)
        return g

    def p_formula_7(self, t):
        self.show([FadeIn(tex(r"J_2", size=130, color=VEC).move_to([0, .6, 0]))], rt=.4)
        t.at("What happened to", FadeIn(tex(r"J_0\,?\qquad J_1\,?", size=72, color=GREY_A).move_to([0, -1.4, 0])))

    def p_formula_8(self, t):
        self.show([HD("one term of a long list")], rt=.4)
        X = (-5.2, -2.6, 0, 2.6, 5.2)
        t.at("number zero", FadeIn(Dot([X[0], .3, 0], radius=.16, color=POINT)), FadeIn(T("0", X[0], -1.4, 44)), FadeIn(T("the point", X[0], -2.1, 34, POINT)))
        t.at("Number one is zero", FadeIn(T("—", X[1], .3, 60, GREY_B)), FadeIn(T("1", X[1], -1.4, 44)), FadeIn(T("zero", X[1], -2.1, 34, GREY_A)))
        t.at("Number two is the belt", FadeIn(self.bands((X[2], .3), 1.05, 2)), FadeIn(T("2", X[2], -1.4, 44, VEC)), FadeIn(T("the belt", X[2], -2.1, 34, BELT)))
        t.at("three, four, five", FadeIn(self.bands((X[3], .3), 1.05, 3)), FadeIn(self.bands((X[4], .3), 1.05, 4)), FadeIn(T("3", X[3], -1.4, 44)), FadeIn(T("4, 5, ...", X[4], -1.4, 44)), FadeIn(T("finer bands", 3.9, -2.1, 34, GREY_A)))

    def p_formula_9(self, t):
        self.show([HD("the size of the numbers")], rt=.4)
        t.at("J two is by far the largest", FadeIn(self.bar(-2.2, -1.9, 3.6, BELT, tex("J_2", size=48, color=BELT), None, 1.8)), FadeIn(self.bar(2.2, -1.9, 3.6 * J3 / J2, WHITE, tex("J_3", size=48), None, 1.8)))
        t.at("more than four hundred", FadeIn(tex(r"\frac{J_2}{|J_3|} > 400", size=64, color=VEC).move_to([2.6, .6, 0])))

    def p_formula_10(self, t):
        self.show([HD("500 km above the equator")], rt=.4)
        t.at("one point four parts", FadeIn(T("extra pull: 1.4 in 1000", 0, 1.2, 52, BELT)))
        man = VGroup(Circle(.3, color=WHITE, fill_color=WHITE, fill_opacity=1).move_to([0, 1.75, 0]), Line([0, 1.45, 0], [0, .6, 0]), Line([-.5, 1.1, 0], [.5, 1.1, 0]), Line([0, .6, 0], [-.35, -.2, 0]), Line([0, .6, 0], [.35, -.2, 0]))
        for m in man[1:]:
            m.set_stroke(WHITE, 8)
        t.at("seventy kilograms", FadeIn(man.move_to([-3.4, -1.2, 0])), FadeIn(T("70 kg", -1.6, -1.2, 46)))
        t.at("one hundred grams", FadeIn(T("+ 100 g", 2.2, -1.2, 56, VEC)))

    def p_formula_11(self, t):
        self.show([FadeIn(self.u_formula(None, 1.7, 56))], rt=.5)
        t.at("take the gradient", FadeIn(tex(r"\mathbf a_{\text{belt}} = \nabla U_{J_2}", size=62, color=VEC).move_to([0, .3, 0])))
        t.at("derivation D one", FadeIn(T("derivation D1: your turn", 0, -.8, 42)))
        t.at("In over the equator", FadeIn(T("check: in over the equator", 0, -1.7, 38, GREEN)))
        t.at("out over the poles", FadeIn(T("check: out over the poles, twice", 0, -2.4, 38, GREEN)))

    def p_formula_12(self, t):
        f = self.u_formula(None, 1.2, 74)
        self.show([FadeIn(f)], rt=.5)
        for cue, k, s, y in (("how strong it is", 2, "how strong", -.5), ("fade with height", 3, "fades with height", -1.4), ("what your latitude does", 4, "your latitude", -2.3)):
            m = VGroup(tex(("J_2", "(R/r)^2", "P_2")[k - 2], size=50, color=VEC).move_to([-2.6, y, 0]), txt(s, 42).move_to([-.8, y, 0], aligned_edge=LEFT))
            t.at(cue, FadeIn(m), f[k].animate.set_color(VEC))

    # ============================================================ 8 why the spin doesn't matter
    def p_spin_1(self, t):
        a = ValueTracker(0)
        v = View(20, 22).at(EPIC, 1.65)
        g = always_redraw(lambda: self.ringed(v, True, a.get_value()))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("The Earth turns", a.animate(rate_func=linear).set_value(1.5), FadeIn(T("the Earth turns", 3.5, 1.2, 44)), rt=2.4)
        t.at("a frame that stands still", FadeIn(T("the frame stands still", 3.5, .3, 40, VEC)))
        t.at("Where is this angle now", FadeIn(tex(r"\theta\,?", size=90, color=RED).move_to([3.5, -1.2, 0])))
        self.stop(g)

    def wheel(self, o, a, k=1.0, mark=False):
        g = VGroup(Annulus(1.2 * k, 1.6 * k, color=BELT, fill_opacity=.85, stroke_width=0), Circle(.2 * k, color=WHITE, stroke_width=5))
        if mark:
            g.add(Dot(k * 1.4 * np.array([np.cos(a), np.sin(a), 0]), radius=.2, color=RED))
        return g.move_to([o[0], o[1], 0])

    def p_spin_2(self, t):
        self.show([HD("perfectly round")], rt=.4)
        t.at("Turn a wheel", FadeIn(self.wheel((-3.4, .2), 0)), FadeIn(self.wheel((3.4, .2), 1)))
        t.at("one picture before", FadeIn(T("before", -3.4, -1.9, 42)), FadeIn(T("after", 3.4, -1.9, 42)))
        t.at("You can't tell them apart", FadeIn(tex("=", size=90, color=VEC).move_to([0, .2, 0])))
        t.at("Our belt is like that", FadeIn(T("the belt: the same", 0, -2.6, 40, BELT)))

    def p_spin_3(self, t):
        f = self.u_formula(None, 1.2, 74)
        self.show([FadeIn(f)], rt=.5)
        t.at("There's r, and there's z", FadeIn(T("r and z", 0, -.6, 48, GREEN)))
        t.at("There's no longitude", FadeIn(T("no longitude, no time", 0, -1.5, 48, VEC)))
        t.at("stands completely still", FadeIn(T("the field stands still", 0, -2.5, 42, BELT)))

    def p_spin_4(self, t):
        v = View(20, 22).at((-3.3, -.5), 1.5)
        self.show([FadeIn(self.ringed(v))], rt=.5)
        t.at("along the axis of the Earth", FadeIn(arrow2(v.p(UP3), v.p(1.9 * UP3), C3, 9)), FadeIn(tex("z", size=56, color=C3).move_to(v.p(1.9 * UP3) + [.35, 0, 0])), FadeIn(T("z = the axis", 3.5, 1.2, 46, C3)))
        t.at("this axis doesn't move", FadeIn(T("we keep it fixed", 3.5, .3, 40)))
        t.at("fifty seconds of arc", FadeIn(T("really: 50″ per year", 3.5, -.9, 42, GREY_A)))
        t.at("nods a little", FadeIn(T("and it nods a little", 3.5, -1.6, 38, GREY_A)))

    def p_spin_5(self, t):
        self.show([HD("a bump on one side")], rt=.4)
        a = ValueTracker(.6)

        def make():
            q = a.get_value()
            return VGroup(self.globe((-3.2, -.3), 1.5, View(-90, 90), q, land=False), Circle(.38, color=RED, fill_color=RED, fill_opacity=.9).move_to(pol((-3.2, -.3), 1.35, q)))
        g = always_redraw(make)
        t.at("a bump on one side", FadeIn(g), rt=.5)
        self.add(g)
        t.do(a.animate(rate_func=linear).set_value(2.4), rt=2)
        t.at("one heavy region", FadeIn(T("one heavy region", 3.4, .4, 44, RED)), a.animate(rate_func=linear).set_value(4.0), rt=2)
        self.stop(g)

    def patches(self, o, R, m, bands, turn=0.0):
        """m pairs of slices, cut by circles of latitude (degrees): one colour more weight, the other less."""
        o = np.array([o[0], o[1], 0.0])
        g = VGroup(Circle(R, color=GREY_B, fill_color="#24405e", fill_opacity=1, stroke_width=3).move_to(o))
        lat = np.radians([-90, *bands, 90])
        for i in range(2 * m):
            for j in range(len(lat) - 1):
                if (i + j) % 2:
                    continue
                L = turn + PI / m * np.array([i, i + 1])
                q = np.linspace(L[0], L[1], 16)
                q = np.angle(np.exp(1j * q))
                b = np.linspace(lat[j], lat[j + 1], 12)
                if np.cos(q).max() < .02:
                    continue
                q = np.linspace(L[0], L[1], 40)
                q = q[np.cos(q) > -1e-9]
                if len(q) < 2:
                    continue
                P = [[np.cos(b[0]) * np.sin(x), np.sin(b[0])] for x in q] + [[np.cos(y) * np.sin(q[-1]), np.sin(y)] for y in b] + [[np.cos(b[-1]) * np.sin(x), np.sin(b[-1])] for x in q[::-1]] + [[np.cos(y) * np.sin(q[0]), np.sin(y)] for y in b[::-1]]
                p = Polygon(*[o + R * np.array([*x, 0]) for x in P], color=BELT, fill_color=BELT, fill_opacity=.9, stroke_width=0)
                p.audit_ok = True
                g.add(p)
        return g

    def p_spin_6(self, t):
        a = ValueTracker(0)
        g1 = always_redraw(lambda: self.patches((-3.6, .4), 1.45, 4, (), a.get_value()))
        g2 = always_redraw(lambda: self.patches((3.6, .4), 1.45, 4, (-40, 0, 40), a.get_value()))
        self.show([HD("patterns with a longitude")], rt=.4)
        t.at("the slices of an orange", FadeIn(g1), FadeIn(T("slices", -3.6, -1.5, 40)), rt=.6)
        self.add(g1)
        t.at("the tiles of a floor", FadeIn(g2), FadeIn(T("tiles", 3.6, -1.5, 40)), rt=.6)
        self.add(g2)
        t.at("These patterns turn", a.animate(rate_func=linear).set_value(1.2), FadeIn(T("they turn with the Earth", 0, -2.5, 44, VEC)), rt=2.4)
        self.stop(g1, g2)

    def p_spin_7(self, t):
        self.show([HD("a program for real missions")], rt=.4)
        t.at("only keep the belt", FadeIn(T("our course: only the belt", 0, 1.6, 42, BELT)))
        g, ar = self.flow([("turn to the", "Earth frame"), ("compute", "all terms"), ("turn back", "to ECI")], -.6, [WHITE, VEC, WHITE], 3.1, 34)
        t.at("turns the position", FadeIn(g[0]))
        t.at("computes the pull there", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("turns it back", FadeIn(ar[1]), FadeIn(g[2]))

    def p_spin_8(self, t):
        a = ValueTracker(0)
        v = View(20, 22).at(EPIC, 1.65)
        g = always_redraw(lambda: self.ringed(v, True, a.get_value()))
        self.show([FadeIn(g)], rt=.4)
        self.add(g)
        t.at("the same all the way around", a.animate(rate_func=linear).set_value(1.6), FadeIn(T("the same all around", 3.5, .8, 44, BELT)), rt=2.2)
        t.at("doesn't change with time", FadeIn(T("so: still in ECI", 3.5, -.2, 46, VEC)))
        t.at("as long as z is the axis", FadeIn(T("if z is the axis", 3.5, -1.2, 40, C3)))
        self.stop(g)

    # ============================================================ 9 what still stays constant
    def p_keep_1(self, t):
        self.show([HD("the three constants of Module 3")], rt=.4)
        t.at("The energy, the vector h", FadeIn(VGroup(tex(r"\varepsilon", size=80, color=VEC), tex(H_, size=80, color=HC), tex(r"\mathbf e", size=80, color=RC)).arrange(RIGHT, buff=2.6).move_to([0, .6, 0])))
        t.at("what's left of them", FadeIn(T("What's left of them?", 0, -1.4, 48, VEC)))

    def energy_chart(self):
        ax, P = self.chart((-5.6, -2.2), 11.0, 3.4, (0, 3), (0, 1), None, None)
        lo, hi = E_OLD.min(), E_OLD.max()
        Y = lambda e: .12 + .5 * (e - lo) / (hi - lo)
        for k in range(1, 4):
            ax.add(DashedLine(P(k, 0), P(k, 1), color=GREY_D, stroke_width=3))
        ax.add(txt("turns", 30, GREY_B).move_to([5.2, -2.95, 0]), *[txt(str(k), 30, GREY_B).move_to(P(k, 0) + .35 * DOWN) for k in (1, 2)])
        return ax, P, Y

    def p_keep_2(self, t):
        ax, P, Y = self.energy_chart()
        self.show([FadeIn(tex(r"\frac{v^2}{2} - \frac{\mu}{r}", size=50, color=RED).move_to([0, 2.15, 0])), FadeIn(ax)], rt=.6)
        t.at("Here it is over three turns", Create(self.curve(P, TURNS, Y(E_OLD), RED, 7)), rt=3)
        t.at("twice in each turn", FadeIn(txt("up and down, twice per turn", 38, VEC).move_to([0, .95, 0])))

    def p_keep_3(self, t):
        self.show([FadeIn(tex(r"\frac{v^2}{2} - \frac{\mu}{r}", size=72, color=RED).move_to([0, 1.3, 0]))], rt=.5)
        t.at("Is energy being lost", FadeIn(T("Is energy lost?", -3.2, -.8, 46)))
        t.at("did we forget something", FadeIn(T("Something forgotten?", 3.0, -.8, 46, VEC)))

    def p_keep_4(self, t):
        v = View(20, 22).at((-3.3, -.3), 1.35)
        self.show([FadeIn(self.ringed(v)), FadeIn(sat([-1.0, 1.7, 0], 1.4))], rt=.5)
        t.at("Gravity doesn't waste", FadeIn(T("gravity wastes nothing", 3.4, 1.0, 40, GREEN)))
        t.at("gives and takes", FadeIn(VGroup(arrow2([-1.9, .75, 0], [-1.3, 1.35, 0], BELT, 7), arrow2([-1.1, 1.15, 0], [-1.7, .55, 0], BELT, 7))), FadeIn(T("the belt gives and takes", 3.4, .1, 38, BELT)))
        t.at("put it into our sum", FadeIn(T("count the belt in", 3.4, -1.1, 46, VEC)))

    def e_new(self, y=2.1, size=60):
        m = MathTex(r"E = \frac{v^2}{2}", r"-\,\frac{\mu}{r}", r"-\,U_{J_2}", font_size=size).move_to([0, y, 0])
        m[1].set_color(POINT)
        m[2].set_color(BELT)
        return m

    def p_keep_5(self, t):
        ax, P, Y = self.energy_chart()
        self.show([FadeIn(ax), FadeIn(self.curve(P, TURNS, Y(E_OLD), RED, 5))], rt=.5)
        m = self.e_new(2.2, 50)
        t.at("subtract the potential of the point", FadeIn(m[:2]))
        t.at("the potential of the belt", FadeIn(m[2]))
        flat = np.full_like(TURNS, .82)
        t.at("a flat line", Create(self.curve(P, TURNS, flat + (E_NEW - E_NEW[0]) / np.ptp(E_OLD) * .5, GREEN, 8)), rt=2)
        t.at("more than twelve digits", FadeIn(txt("the same for 12 digits", 38, GREEN).move_to([0, 1.05, 0])))

    def p_keep_6(self, t):
        ax, P = self.chart((-5.6, -2.4), 7.6, 4.2, (0, 3), (6784, 6801), "turns", "size a (km)")
        self.show([FadeIn(ax)], rt=.5)
        t.at("the semi major axis", FadeIn(tex(r"a = -\frac{\mu}{2\varepsilon}", size=60).move_to([4.5, 1.5, 0])))
        t.at("then the size does it too", Create(self.curve(P, TURNS, SIZE, VC, 7)), rt=2)
        t.at("twelve kilometres", FadeIn(self.span(P(3.05, SIZE.min()), P(3.05, SIZE.max()), VEC)), FadeIn(T("12 km", 3.6, P(0, SIZE.mean())[1], 48, VEC)))

    def p_keep_7(self, t):
        o = np.array([-3.2, -.3, 0])
        self.show([FadeIn(self.globe(o, 1.2, land=True))], rt=.4)
        a = ValueTracker(0)

        def make():
            q = a.get_value()
            k = 1 + .055 * np.cos(2 * q)
            return VGroup(Circle(2.05 * k, color=VC, stroke_width=5).move_to(o), sat(pol(o, 2.05 * k, q), 1.2, q + PI / 2))
        g = always_redraw(make)
        t.at("At each moment", FadeIn(g), rt=.5)
        self.add(g)
        t.at("which ellipse would fit", FadeIn(T("Which ellipse fits", 3.6, 1.0, 42, VC)), FadeIn(T("right now?", 3.6, .4, 42, VC)), a.animate(rate_func=linear).set_value(1.6), rt=2)
        t.at("the answer changes", FadeIn(T("the answer changes", 3.6, -.8, 40, VEC)), a.animate(rate_func=linear).set_value(4.0), rt=2.4)
        t.at("get its own name", FadeIn(T("lecture 2: its name", 3.6, -1.7, 36, GREY_A)))
        self.stop(g)

    def p_keep_8(self, t):
        self.show([FadeIn(self.plane_pic(.4)), FadeIn(tex(H_, size=64, color=HC).move_to([-4.6, 1.6, 0]))], rt=.6)
        t.at("right angle to the orbit", FadeIn(T("h: right angle to the orbit", 3.5, 1.2, 38, HC)))
        t.at("Does the belt do that", FadeIn(T("Does the belt", 3.8, -.4, 46, VEC)), FadeIn(T("change it?", 3.8, -1.1, 46, VEC)))

    def p_keep_9(self, t):
        a = ValueTracker(1.3)
        g = always_redraw(lambda: self.plane_pic(a.get_value()))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("towards the equator", FadeIn(T("a pull to the equator", 3.7, 1.1, 40, BELT)))
        t.at("can't stay where it is", FadeIn(T("so h moves", 3.7, .1, 46, HC)), a.animate(rate_func=linear).set_value(.7), rt=2)
        t.at("The plane of the orbit", FadeIn(T("the plane turns", 3.7, -.9, 46, VC)), a.animate(rate_func=linear).set_value(0), rt=2)
        self.stop(g)

    def p_keep_10(self, t):
        o = np.array([-3.2, -.3, 0])
        p = pol(o, 2.5, .6)
        d = unit(o - p)
        n = np.array([-d[1], d[0], 0])
        ring = Annulus(1.35, 1.65, color=BELT, fill_opacity=.8, stroke_width=0).move_to(o)
        ring.audit_ok = True
        self.show([HD("from above the pole"), FadeIn(self.globe(o, 1.35, View(-90, 90), land=True)), FadeIn(ring), FadeIn(Dot(o, radius=.12, color=C3)), FadeIn(sat(p, 1.2))], rt=.6)
        t.at("to the left or to the right", *[FadeIn(DashedLine(p + s * .4 * n, p + s * 1.3 * n, color=RED, stroke_width=6)) for s in (-1, 1)], FadeIn(T("left or right: never", 3.6, 1.1, 40, RED)))
        t.at("always goes towards the axis", FadeIn(arrow2(p + .35 * d, p + 1.0 * d, BELT, 9)), FadeIn(T("towards the axis", 3.6, .2, 40, BELT)))
        t.at("can't turn anything", FadeIn(T("no turning around z", 3.6, -1.0, 44, VEC)))

    def p_keep_11(self, t):
        a = ValueTracker(1.3)
        g = always_redraw(lambda: self.plane_pic(a.get_value(), tip=True))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("stays exactly the same", FadeIn(tex(r"h_z = \text{constant}", size=60, color=C3).move_to([3.8, 1.0, 0])))
        t.at("moves sideways", a.animate(rate_func=linear).set_value(-.2), FadeIn(T("the tip moves sideways", 3.8, -.2, 34, HC)), rt=2.4)
        t.at("the same height", FadeIn(T("always the same height", 3.8, -1.0, 34, C3)))
        self.stop(g)

    def p_keep_12(self, t):
        self.show([HD("two assumptions")], rt=.4)
        t.at("must not change with time", FadeIn(VGroup(self.tick((-5.2, 1.3)), txt("the field doesn't change with time", 42).move_to([-4.5, 1.3, 0], aligned_edge=LEFT))))
        t.at("no force that wastes energy", FadeIn(VGroup(self.tick((-5.2, .4)), txt("no force wastes energy", 42).move_to([-4.5, .4, 0], aligned_edge=LEFT))))
        t.at("the bumps that turn", FadeIn(T("bumps that turn", -3.0, -1.1, 42, RED)))
        t.at("or the air", FadeIn(T("the air", 3.0, -1.1, 42, RED)))
        t.at("isn't constant any more", FadeIn(T("then the energy isn't constant", 0, -2.2, 42)))

    def p_keep_13(self, t):
        self.show([], rt=.2)
        t.at("two things stay constant", FadeIn(T("constant", -3.4, 2.1, 46, GREEN)))
        m = self.e_new(.8, 52)
        t.at("The energy, if you count", FadeIn(m.move_to([-3.4, .8, 0])))
        t.at("the z part of h", FadeIn(tex("h_z", size=66, color=C3).move_to([-3.4, -.9, 0])))
        t.at("The old energy", FadeIn(T("not constant", 3.4, 2.1, 46, RED)), FadeIn(tex(r"\tfrac{v^2}{2} - \tfrac{\mu}{r}", size=52).move_to([3.4, .9, 0])))
        t.at("the size, and the direction", FadeIn(T("the size a", 3.4, -.1, 40)), FadeIn(T("the direction of h", 3.4, -1.0, 40)))

    # ============================================================ 10 can I trust my own program
    def p_test_1(self, t):
        self.show([FadeIn(self.ground()), FadeIn(self.dish((-5.2, -1.4), .8, 1.1))], rt=.5)
        t.at("a new position", FadeIn(sat([-1.2, 1.8, 0], 1.7)), FadeIn(T("a new position", 2.6, 1.8, 42)))
        t.at("Who says that it's right", FadeIn(T("Is it right this time?", 2.6, .3, 48, VEC)))

    def p_test_2(self, t):
        self.show([HD("the second test")], rt=.4)
        t.at("another program", FadeIn(T("no other program, no true orbit", 0, 1.5, 42, GREY_A)))
        g = VGroup(self.e_new(0, 56).move_to([-3.2, 0, 0]), tex("h_z", size=70, color=C3).move_to([3.6, 0, 0]))
        t.at("Compute the energy", FadeIn(g[0]))
        t.at("the z part of h", FadeIn(g[1]))
        t.at("how much they move", FadeIn(T("How much do they move?", 0, -1.8, 46, VEC)))

    def drift(self, o, slope, c, w=3.8):
        ax, P = self.chart(o, w, 2.0, (0, 1), (0, 1), None, None)
        return VGroup(ax, Line(P(0, .15), P(1, .15 + slope), color=c, stroke_width=8))

    def p_test_3(self, t):
        self.show([HD("the energy with the belt")], rt=.4)
        t.at("slowly drifts away", FadeIn(self.drift((-3.4, -1.0), .7, RED, 6.8)))
        t.at("What could be the reason", FadeIn(T("Why?", 0, -2.1, 54, VEC)))

    def p_test_4(self, t):
        self.show([HD("two suspects")], rt=.4)
        t.at("the tolerance is too loose", FadeIn(T("the tolerance", -3.4, 1.45, 42, VEC)), FadeIn(self.drift((-5.3, -1.0), .7, RED)))
        t.at("the drift gets much smaller", FadeIn(self.drift((-5.3, -1.0), .08, GREEN)), FadeIn(T("tighter: smaller drift", -3.4, -1.9, 38, GREEN)))
        t.at("a mistake in your new function", FadeIn(T("your function", 3.4, 1.45, 42, VEC)), FadeIn(self.drift((1.5, -1.0), .7, RED)))
        t.at("Then the drift stays", FadeIn(self.drift((1.5, -1.0), .64, RED)), FadeIn(T("tighter: still there", 3.4, -1.9, 38, RED)))

    def p_test_5(self, t):
        self.show([HD("the blind spot")], rt=.4)
        t.at("a wrong value for J two", FadeIn(tex(r"J_2 = 0.0018026\ ?", size=60, color=RED).move_to([0, 1.3, 0])))
        t.at("your energy is perfectly constant", FadeIn(VGroup(self.tick((-3.4, .1)), txt("the energy: constant", 42, GREEN).move_to([-2.7, .1, 0], aligned_edge=LEFT))))
        t.at("the orbit is still wrong", FadeIn(VGroup(txt("×", 60, RED).move_to([-3.4, -.8, 0]), txt("the orbit: wrong", 42, RED).move_to([-2.7, -.8, 0], aligned_edge=LEFT))))
        t.at("fits together", FadeIn(T("the test shows only that it fits together", 0, -2.3, 42, VEC)))

    def p_test_6(self, t):
        self.show([HD("cases that you know")], rt=.4)
        t.at("Set J two to zero", FadeIn(VGroup(tex("J_2 = 0", size=52, color=VEC).move_to([-4.2, 1.2, 0]), txt("the old circle", 40).move_to([-1.8, 1.2, 0], aligned_edge=LEFT))))
        t.at("Go above the equator", FadeIn(VGroup(txt("equator", 42, VEC).move_to([-4.2, 0, 0]), txt("the new arrow points in", 40).move_to([-1.8, 0, 0], aligned_edge=LEFT))))
        t.at("Go above the pole", FadeIn(VGroup(txt("pole", 42, VEC).move_to([-4.2, -1.2, 0]), txt("it points out, twice as long", 40).move_to([-1.8, -1.2, 0], aligned_edge=LEFT))))

    def p_test_7(self, t):
        self.show([HD("two classic mistakes")], rt=.4)
        t.at("the units", FadeIn(T("1  the units", -3.4, 1.4, 46, VEC)))
        t.at("If mu is in kilometres", FadeIn(T("μ in km, R in m", -3.4, .4, 40)))
        t.at("a million times too strong", FadeIn(T("belt × 1 000 000", -3.4, -.5, 44, RED)))
        t.at("The second one is the axis", FadeIn(T("2  the axis", 3.4, 1.4, 46, VEC)))
        t.at("the axis of the Earth", FadeIn(T("z = axis of the Earth", 3.4, .4, 40)), FadeIn(T("not any other z", 3.4, -.5, 40, RED)))

    def p_test_8(self, t):
        self.goals(t, ["tighten the tolerance: does the end move?", "watch the energy and the z part of h", "check the cases that you know"],
                   ["Tighten the tolerance", "Watch the two constants", "check the cases"], "three tests for your program", 42)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(Dot([-4.6, 0, 0], radius=.16, color=POINT)), FadeIn(T("the program: a point", -4.0, -2.3, 36, POINT))], rt=.5)
        t.at("The real Earth has a belt", FadeIn(self.fat((3.0, .1), 1.6)), FadeIn(T("the Earth: with a belt", 3.0, -2.3, 36, BELT)))

    def p_recap_2(self, t):
        self.show([HD("Cowell's method")], rt=.4)
        t.at("One equation", FadeIn(self.eom(1.0, 68, more=(r"+\,\dots",))))
        t.at("goes forward step by step", FadeIn(T("the solver: the steps", 0, -.8, 44)))
        t.at("choose the tolerance", FadeIn(T("you: the tolerance", 0, -1.8, 44, VEC)))

    def p_recap_3(self, t):
        o = np.array([-3.6, -.9, 0])
        self.show([FadeIn(self.u_formula(None, 2.0, 54))], rt=.5)
        t.at("Its slope is the pull", FadeIn(self.fat(o, .72, belt=False)), FadeIn(self.field(o, r=1.08, L=.8, sw=5)), FadeIn(tex(r"\mathbf a = \nabla U", size=60, color=VEC).move_to([3.0, .2, 0])))
        t.at("In over the equator", FadeIn(T("equator: in", 3.0, -1.0, 42, BELT)))
        t.at("out over the poles", FadeIn(T("poles: out", 3.0, -1.9, 42, BELT)))

    def p_recap_4(self, t):
        self.show([HD("two things stay constant")], rt=.4)
        t.at("The energy with the belt", FadeIn(self.e_new(.9, 68)))
        t.at("the z part of h", FadeIn(tex("h_z", size=80, color=C3).move_to([0, -.7, 0])))
        t.at("the best test", FadeIn(T("the best test for your program", 0, -2.2, 42, VEC)))

    def p_recap_5(self, t):
        self.goals(t, ["D1: the gradient of the belt", "D2: why the energy stays constant", "your propagator, now with the belt", "two solvers: draw first, then run"],
                   ["In derivation D one", "In D two", "add the belt to your propagator", "Before you run that"], "now it's your turn", 42, .5)

    def p_recap_6(self, t):
        a = ValueTracker(1.2)
        g = always_redraw(lambda: self.plane_pic(a.get_value(), h=False))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("a plane that slowly turns", a.animate(rate_func=linear).set_value(.6), rt=2.2)
        t.at("How fast does the plane turn", FadeIn(T("How fast does it turn?", 3.6, .9, 40, VEC)), a.animate(rate_func=linear).set_value(-.1), rt=2)
        t.at("turns exactly as fast as we want", FadeIn(T("Can we choose it?", 3.7, -.1, 44, VEC)))
        t.at("That's the next lecture", FadeIn(T("next: lecture 2", 3.7, -1.5, 40, GREY_A)))
        self.stop(g)
