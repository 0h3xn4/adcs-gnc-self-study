"""m04.L3 - Atmospheric drag and orbit lifetime: the pictures.

The words are in L3_drag.script.md. Each method ``p_<chapter>_<n>`` draws one
passage of it (see gnclab/lecture_kit.py). Every number on screen is computed
here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the closed form of the rate of a
(derivation D6: the code gets it from the power of the drag with a numerical
slope), the closed form of the lifetime (D7), the loss of height per turn, the
drag acceleration for given inputs, a density inside a band (drills), or which
of the two rates in the notebook is faster.

The atmosphere in the pictures is much thicker than it is.
Sources: L3_drag.sources.md.
"""

from manim import *
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from gnclab.lecture_attitude import *
from gnclab.lecture_belt import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

AIR = "#9fd8ff"
DAY = 86400.0
WE = 7.292115e-5                                                     # rad/s

# ---------------------------------------------------------------------------- Vallado, Table 8-4 from 100 km: base height, density, scale height
H0 = np.array([100, 110, 120, 130, 140, 150, 180, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000.0])
RHO0 = np.array([5.297e-7, 9.661e-8, 2.438e-8, 8.484e-9, 3.845e-9, 2.070e-9, 5.464e-10, 2.789e-10, 7.248e-11, 2.418e-11, 9.518e-12, 3.725e-12, 1.585e-12, 6.967e-13, 1.454e-13, 3.614e-14, 1.170e-14, 5.245e-15, 3.019e-15])
HS = np.array([5.877, 7.263, 9.473, 12.636, 16.149, 22.523, 29.740, 37.105, 45.546, 53.628, 53.298, 58.515, 60.828, 63.822, 71.835, 88.667, 124.64, 181.05, 268.0])
assert len(H0) == len(RHO0) == len(HS) == 19


def rho(h):
    """kg/m^3 at the height h (km)."""
    k = np.clip(np.searchsorted(H0, h, side="right") - 1, 0, 18)
    return RHO0[k] * np.exp(-(h - H0[k]) / HS[k])


def sink(h, B, f=1.0):
    """How fast a circle sinks (km per day): the power of the drag times the numerical slope of a(E)."""
    v2 = MU / (RE + h)
    power = -np.sqrt(v2) * .5 * f * rho(h) * 1e3 / B * v2             # km^2/s^3 (rho in kg/m^3, v in km/s)
    slope = (-MU / 2 / (-v2 / 2 + 1e-20j)).imag / 1e-20
    return power * slope * DAY


def life(h, B, f=1.0, end=100.0):
    """Days."""
    x = np.linspace(end, h, 6001)
    y = [-1 / sink(q, B, f) for q in x]
    return np.sum((np.array(y[1:]) + y[:-1]) / 2 * np.diff(x))


V4 = np.sqrt(MU / (RE + 400))
assert 2.4 < V4 * 1e3 * rho(400) * DAY * 1e3 < 2.55 and round(V4 * 1e3 * rho(400) * DAY / 1.225 * 1000) == 2
assert 3.2e11 < 1.225 / rho(400) < 3.4e11 and 6.8e5 < rho(150) / rho(1000) < 6.9e5
R3 = RE + 300
N3 = np.sqrt(MU / R3 ** 3)
assert round(WE * R3, 2) == .49 and round(WE / N3, 2) == .06
assert round((1 - WE / N3) ** 2, 2) == .88 and round((1 + WE / N3) ** 2, 2) == 1.13
LIFE = life(400, 100)
assert round(LIFE) == 309 and round(life(250, 100)) == 11 and 0 < LIFE - life(400, 100, end=150) < .25
assert round(-HS[11] / sink(400, 100) / 10) == 35
assert round(life(300, 100)) == 39 and round(life(500, 100) / 365.25) == 5 and round(life(600, 100) / 365.25) == 26 and life(700, 100) > 36525
assert round(LIFE / 2 / 30.4) == 5 and round(LIFE * 2 / 365.25, 1) == 1.7
assert 490 < brentq(lambda h: life(h, 100) / 365.25 - 5, 450, 550) < 510
assert .54 < (np.sqrt(MU / (RE + 399)) - V4) * 1e3 < .6

_s = solve_ivp(lambda t, y: [sink(max(y[0], 90), 100)], (0, 312), [400], max_step=.5, rtol=1e-8)
_k = _s.y[0] >= 100
LT, LH = _s.t[_k], _s.y[0][_k]
assert abs(LT[-1] - LIFE) < 1 and round(400 - np.interp(LIFE / 2, LT, LH)) == 35


def fall(t, y):
    """A point mass with a drag that is much too strong (B = 0.1 kg/m^2, air at rest)."""
    r = np.hypot(y[0], y[1])
    v = np.hypot(y[2], y[3])
    d = .5 * rho(r - RE) * 1e3 / .1 * v
    return [y[2], y[3], -MU * y[0] / r ** 3 - d * y[2], -MU * y[1] / r ** 3 - d * y[3]]


_e = lambda t, y: np.hypot(y[0], y[1]) - RE - 250
_e.terminal = True
_f = solve_ivp(fall, (0, 5e4), [RE + 400, 0, 0, V4], events=_e, rtol=1e-9, atol=1e-9, max_step=60)
SP_T = _f.t / _f.t[-1]
SP_R, SP_V = np.hypot(*_f.y[:2]), np.hypot(*_f.y[2:])
SP_A = np.unwrap(np.arctan2(_f.y[1], _f.y[0]))
assert 4 < SP_A[-1] / TAU < 6 and round(SP_V[0], 2) == 7.67 and round(SP_V[-1], 2) == 7.75


def long_ellipse(days=120, B=100.0):
    """Perigee and apogee (km) of a long ellipse with drag: the average over one turn, day by day (over the equator, to the east)."""
    q = np.linspace(0, TAU, 720, endpoint=False)

    def rate(t, y):
        orb = Conic.radii(RE + y[0], RE + y[1])
        a, e = orb.a, orb.e
        r = a * (1 - e * np.cos(q))
        h = np.sqrt(MU * a * (1 - e * e))
        side = h / r                                                  # the speed across the radius, to the east
        up2 = np.maximum(0, MU * (2 / r - 1 / a) - side ** 2)
        wind = np.sqrt(up2 + (side - WE * r) ** 2)
        k = .5 * rho(r - RE) * 1e3 / B * wind * r / a / len(q)        # with the weight of the average over the time
        dE = -np.sum(k * (up2 + (side - WE * r) * side))
        dh = -np.sum(k * (side - WE * r) * r)
        da = 2 * a * a / MU * dE
        de = -(2 * h * dh / MU / a - h * h * da / MU / a ** 2) / 2 / e
        return [(da * (1 - e) - a * de) * DAY, (da * (1 + e) + a * de) * DAY]
    s = solve_ivp(rate, (0, days), [220, 2000], rtol=1e-6, max_step=10)
    return s.y[:, -1]


_p, _a = long_ellipse()
assert 175 < 2000 - _a < 185 and 1 < 220 - _p < 2


class Lecture(BeltPictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def airy(self, o=(-3.2, -.3), R=1.35, top=1.75, turn=0.0, view=None, swell=0.0, land=True):
        """The Earth in its air: rings that get thinner. swell: the bulge on the right side."""
        o = np.array([o[0], o[1], 0.0])
        g = VGroup()
        for k in range(9, 0, -1):
            r = R * (1 + (top - 1) * k / 9)
            c = Circle(r, stroke_width=0, fill_color=AIR, fill_opacity=.028 + .012 * (9 - k)).move_to(o)
            if swell:
                c.stretch(1 + swell * k / 9, 0).move_to(o + [swell * k / 9 * r * .75, 0, 0])
            c.audit_ok = True
            g.add(c)
        g.add(self.globe(o, R, view or View(20, 0), turn, land=land))
        return g

    def craft(self, at, a=0.0, k=1.0, c=GREY_A):
        """A small satellite with two panels."""
        g = VGroup(Rectangle(width=.36 * k, height=.36 * k, color=c, fill_color=GREY_D, fill_opacity=1, stroke_width=4))
        for s in (-1, 1):
            g.add(Rectangle(width=.2 * k, height=.7 * k, color=POINT, fill_color="#1d3f66", fill_opacity=1, stroke_width=4).move_to([0, s * .58 * k, 0]))
        return g.rotate(a, about_point=ORIGIN).shift(np.array([at[0], at[1], 0.0]))

    def dots(self, x0, x1, y0, y1, n, seed=1, r=.05, c=AIR):
        g = np.random.default_rng(seed)
        m = VGroup(*[Dot([g.uniform(x0, x1), g.uniform(y0, y1), 0], radius=r, color=c) for _ in range(n)])
        m.audit_ok = True
        return m

    def drag_formula(self, y=1.2, size=80):
        m = MathTex(r"\mathbf a_D =", r"-\tfrac12", r"\frac{\rho}{B}", r"\,\|\mathbf v_{\text{rel}}\|", r"\,\mathbf v_{\text{rel}}", font_size=size).move_to([0, y, 0])
        return m

    def log_chart(self, o=(-5.3, -2.6), w=7.0, h=4.8):
        ax, P = self.chart(o, w, h, (100, 1000), (-15, -6), None, "density (kg/m³)", 32)
        for x in (200, 400, 600, 800, 1000):
            ax.add(Line(P(x, -15), P(x, -15) + .1 * UP, color=GREY_B, stroke_width=4), txt(str(x), 30, GREY_B).move_to(P(x, -15) + .3 * DOWN))
        for y in (-14, -12, -10, -8):
            q = Line(P(100, y), P(1000, y), color=GREY_E, stroke_width=4)
            q.audit_ok = True
            ax.add(q, tex(f"10^{{{y}}}", size=44, color=GREY_B).move_to(P(100, y) + .55 * LEFT))
        ax.add(txt("km", 30, GREY_B).move_to(P(1000, -15) + [.85, -.3, 0]))
        x = np.concatenate([np.linspace(a, b, 6)[:-1] for a, b in zip(H0, H0[1:])] + [[999.9]])
        return ax, P, self.curve(P, x, np.log10(rho(x)), AIR, 7)

    def life_chart(self):
        ax, P = self.chart((-5.5, -2.5), 7.2, 4.5, (0, 330), (0, 430), None, "height (km)", 32)
        ax.add(txt("days", 30, GREY_B).move_to(P(330, 0) + [.45, -.3, 0]))
        for y in (100, 200, 300, 400):
            ax.add(txt(str(y), 30, GREY_B).move_to(P(0, y) + .4 * LEFT))
        for x in (100, 200, 300):
            ax.add(txt(str(x), 30, GREY_B).move_to(P(x, 0) + .3 * DOWN), Line(P(x, 0), P(x, 0) + .1 * UP, color=GREY_B, stroke_width=4))
        return ax, P, self.curve(P, LT, LH, VC, 8)

    def height_chart(self, f=(1,)):
        """The lifetime (years, logarithmic) against the first height."""
        ax, P = self.chart((-5.3, -2.5), 7.0, 4.5, (300, 700), (-1.5, 2.6), None, "lifetime (years)", 32)
        for x in (300, 400, 500, 600, 700):
            ax.add(txt(str(x), 30, GREY_B).move_to(P(x, -1.5) + .3 * DOWN))
        ax.add(txt("km", 30, GREY_B).move_to(P(700, -1.5) + [.7, -.3, 0]))
        for y, s in ((-1, "0.1"), (0, "1"), (1, "10"), (2, "100")):
            q = Line(P(300, y), P(700, y), color=GREY_E, stroke_width=4)
            q.audit_ok = True
            ax.add(q, txt(s, 30, GREY_B).move_to(P(300, y) + .42 * LEFT))
        x = np.linspace(300, 700, 21)
        L = np.log10([life(q, 100) / 365.25 for q in x])
        return ax, P, x, L

    def spiral(self, f, o=(-3.3, -.3), R=1.2, k=1.15):
        """The strong-drag run until the fraction f. The height is drawn much too large."""
        m = SP_T <= f
        r = R + .25 + k * (SP_R[m] - RE - 250) / 150
        return [np.array([o[0] + q * np.cos(a), o[1] + q * np.sin(a), 0]) for q, a in zip(r, SP_A[m])]

    def ring_down(self, n=6, o=(-3.2, -.3), R=1.2, out=2.3, inn=1.32, p=2.0, c=VC, w=5):
        q = np.linspace(0, n * TAU, 700)
        r = out - (out - inn) * (q / q[-1]) ** p
        o = np.array([o[0], o[1], 0.0])
        return VMobject(color=c, stroke_width=w).set_points_as_corners([o + b * np.array([np.cos(a), np.sin(a), 0]) for a, b in zip(q, r)])

    def rows(self, t, items, x=0.0, y=1.1, dy=1.1, size=46):
        """One line of text per cue: (cue, words, colour)."""
        for k, (cue, s, c) in enumerate(items):
            t.at(cue, FadeIn(T(s, x, y - dy * k, size, c)))

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.airy())], rt=.6)
        t.at("a whole space station fell", Create(self.ring_down(3, c=RED)), FadeIn(T("Skylab", 3.6, 1.4, 60, VEC)), rt=2)
        t.at("Its name was Skylab", FadeIn(T("11 July 1979", 3.6, .5, 42)))
        t.at("could tell them where", FadeIn(T("Where?", 3.6, -1.0, 56, RED)))

    def p_open_2(self, t):
        o = np.array([-3.2, -.3, 0])
        v = View(-90, -15).at(o, 2.1)
        self.show([FadeIn(self.globe(o, 2.1, v, 140 * D, land=True))], rt=.6)
        t.at("the prediction didn't work", FadeIn(T("last orbits:", 3.6, 1.4, 42)), FadeIn(T("not predictable", 3.6, .7, 42, RED)))
        t.at("a remote part of Australia", FadeIn(T("remote Australia", 3.6, -.5, 42, VEC)))
        t.at("That was luck", FadeIn(T("luck, not a plan", 3.6, -1.5, 42)))

    def p_open_3(self, t):
        self.show([HD("why?")], rt=.4)
        t.at("where the planets will stand", FadeIn(T("planets: a hundred years ahead", 0, .8, 48, GREEN)))
        t.at("where a space station comes down", FadeIn(T("a space station: not even hours", 0, -.6, 48, RED)))

    def p_open_4(self, t):
        self.show([HD("two partners")], rt=.4)
        t.at("the belt of the Earth", FadeIn(self.fat((-3.6, -.2), 1.15)), FadeIn(T("turns the orbit", -3.6, -2.2, 40, BELT)))
        t.at("It's the air", FadeIn(self.airy((3.4, -.2), 1.0, 1.6)), FadeIn(T("pulls it down", 3.4, -2.2, 40, RED)))

    def p_open_5(self, t):
        self.show([FadeIn(self.airy())], rt=.6)
        t.at("At four hundred kilometres", FadeIn(T("400 km: still some air", 3.5, 1.0, 40, AIR)))
        t.at("doesn't end at a border", FadeIn(T("no border", 3.5, -.2, 46)))
        t.at("thinner and thinner", FadeIn(T("only thinner", 3.5, -1.0, 46, GREY_A)))

    def p_open_6(self, t):
        self.show([HD("from before")], rt=.4)
        t.at("the energy of an orbit", FadeIn(tex(r"E = -\frac{\mu}{2a}", size=80, color=VEC).move_to([-3.4, .2, 0])))
        t.at("small accelerations", FadeIn(self.card(["add accelerations", "many small steps"], (3.2, .2, 0), 5.0, 40)))

    def p_open_7(self, t):
        self.goals(t, ["compute the pull of the air", "say what it does to an orbit", "estimate how long a satellite stays up"], ["Compute the pull", "Say what it does", "And estimate"], "after this lecture, you can", 40)

    # ============================================================ 1 wind in space
    def cyclist(self, o):
        o = np.array([o[0], o[1], 0.0])
        L = lambda *p, c=GREY_A, w=7: VMobject(color=c, stroke_width=w).set_points_as_corners([o + [x, y, 0] for x, y in p])
        return VGroup(Circle(.62, color=GREY_A, stroke_width=6).move_to(o + [-1.0, 0, 0]), Circle(.62, color=GREY_A, stroke_width=6).move_to(o + [1.0, 0, 0]),
                      L((-1, 0), (-.45, .95), (.75, .95), (1, 0)), L((-.45, .95), (0, 0), (.75, .95)), L((-1, 0), (0, 0)), L((.75, .95), (.7, 1.3), (1.0, 1.35)),
                      L((-.45, 1.1), (.15, 2.15), (.95, 1.4), c=VC, w=11), L((-.45, 1.1), (.25, .75), (0, 0), c=VC, w=11), Circle(.27, color=VC, fill_color=VC, fill_opacity=1).move_to(o + [.42, 2.5, 0]))

    def p_wind_1(self, t):
        self.show([FadeIn(self.cyclist((-3.6, -1.7))), FadeIn(Line([-6.4, -2.35, 0], [-.6, -2.35, 0], color=GREY_B, stroke_width=5))], rt=.6)
        t.at("you still feel it in your face", LaggedStart(*[FadeIn(arrow2([.6, y, 0], [-1.3, y, 0], AIR, 8)) for y in (.9, .3, -.3, -.9)], lag_ratio=.2), FadeIn(T("wind in your face", 3.8, .9, 42, AIR)))
        t.at("The faster you ride", FadeIn(T("faster: harder", 3.8, -.4, 46, VEC)))

    def p_wind_2(self, t):
        self.show([FadeIn(self.dots(-6.2, 6.2, -2.4, 2.0, 70)), FadeIn(self.craft((-3.4, 0), 0, 1.6)), FadeIn(arrow2([-2.9, 0, 0], [-.9, 0, 0], VC, 10))], rt=.7)
        t.at("they hold it back", FadeIn(arrow2([-3.9, 0, 0], [-5.6, 0, 0], RED, 10)))
        t.at("We call this drag", FadeIn(T("drag", -4.9, -.65, 48, RED)))

    def p_wind_3(self, t):
        self.show([HD("one square metre at 400 km, one day")], rt=.4)
        t.at("a front of one square metre", FadeIn(Square(1.6, color=POINT, fill_color="#1d3f66", fill_opacity=1, stroke_width=6).move_to([-4.2, 0, 0])), FadeIn(T("1 m²", -4.2, 0, 44)))
        t.at("two and a half grams", FadeIn(T("2.5 g of air", 2.4, .7, 60, AIR)))
        t.at("two litres of the air", FadeIn(T("= 2 litres at the ground", 2.4, -.6, 44)))

    def p_wind_4(self, t):
        self.show([HD("but how fast!")], rt=.4)
        t.at("seven and a half kilometres per second", FadeIn(T(f"{V4:.1f} km per second", 0, .7, 60, VC)))
        t.at("every day", FadeIn(T("every day, without a break", 0, -.8, 46)))

    def p_wind_5(self, t):
        self.show([HD("the acceleration by drag")], rt=.4)
        t.at("the formula", FadeIn(self.drag_formula(.6, 90)))
        t.at("piece by piece", FadeIn(T("piece by piece", 0, -1.4, 44, VEC)))

    def formula_part(self, t, cue, parts, color, first=.4):
        m = self.drag_formula(1.4)
        self.show([FadeIn(m)], rt=first)
        t.at(cue, *[m[k].animate.set_color(color) for k in parts], rt=.6)
        return m

    def p_wind_6(self, t):
        self.formula_part(t, "Start with the minus sign", (1, 4), VEC)
        t.at("in which direction", FadeIn(self.craft((-1.0, -.9), 0, 1.2)), FadeIn(arrow2([-.6, -.9, 0], [1.6, -.9, 0], VC, 9)), FadeIn(tex(r"\mathbf v_{\text{rel}}", size=56, color=VC).move_to([2.3, -.9, 0])))
        t.at("against the motion", FadeIn(arrow2([-1.4, -.9, 0], [-3.2, -.9, 0], RED, 9)), FadeIn(T("drag", -4.0, -.9, 44, RED)))
        t.at("relative to the air", FadeIn(T("rel: relative to the air", 0, -2.4, 42, AIR)))

    def p_wind_7(self, t):
        self.formula_part(t, "It's in there twice", (3, 4), VC)
        t.at("grows with the square", FadeIn(tex(r"\text{drag}\ \sim\ v^2", size=80, color=VC).move_to([0, -.9, 0])))

    def p_wind_8(self, t):
        self.show([FadeIn(self.cyclist((-3.6, -1.7))), FadeIn(Line([-6.4, -2.35, 0], [-.6, -2.35, 0], color=GREY_B, stroke_width=5))], rt=.5)
        t.at("twice as fast", FadeIn(T("twice as fast", 3.4, .9, 48, VC)))
        t.at("What happens to the air", FadeIn(T("the air: how much harder?", 3.5, -.5, 36, VEC)))

    def p_wind_9(self, t):
        self.show([HD("twice as fast")], rt=.4)
        t.at("twice as many particles", FadeIn(T("2 × as many particles", -3.2, .8, 44, AIR)))
        t.at("hits you twice as fast", FadeIn(T("2 × as fast", 3.4, .8, 44, VC)))
        t.at("Two times two is four", FadeIn(T("2 × 2 = 4 times the drag", 0, -1.0, 56, VEC)))

    def p_wind_10(self, t):
        m = self.drag_formula(1.4)
        self.show([FadeIn(m)], rt=.4)
        t.at("there's rho", m[2][0].animate.set_color(AIR), rt=.6)
        t.at("the density of the air", FadeIn(tex(r"\rho", size=80, color=AIR).move_to([-4.0, -.6, 0])), FadeIn(T("density: kg in one m³", .6, -.6, 46, AIR)))
        t.at("the most difficult number", FadeIn(T("the most difficult number", .6, -1.5, 42)))
        t.at("the villain", FadeIn(T("the villain of this lecture", .6, -2.4, 42, RED)))

    def b_formula(self, y=.6, size=90):
        return tex(r"B = \frac{m}{C_D\,A}", size=size, color=VEC).move_to([0, y, 0])

    def p_wind_11(self, t):
        self.show([HD("the ballistic coefficient")], rt=.4)
        t.at("there's B", FadeIn(self.b_formula()))
        t.at("The area is the one", FadeIn(T("A: the area that faces the flow", 0, -1.2, 42, POINT)))
        t.at("The drag coefficient describes", FadeIn(tex(r"C_D \approx 2.2\ \text{: the shape}", size=58).move_to([0, -2.2, 0])))

    def p_wind_12(self, t):
        self.show([HD("What does B tell you?")], rt=.4)
        t.at("Throw a stone", FadeIn(Circle(.6, color=GREY_B, fill_color=GREY_D, fill_opacity=1).stretch(1.25, 0).move_to([-3.4, .8, 0])))
        t.at("a sheet of paper", FadeIn(Polygon([2.5, .2, 0], [4.2, .5, 0], [4.4, 1.6, 0], [2.7, 1.3, 0], color=WHITE, fill_color=GREY_A, fill_opacity=.9)))
        t.at("so its B is large", FadeIn(T("large B", -3.4, -.7, 48, GREEN)), FadeIn(T("little drag", -3.4, -1.5, 42)))
        t.at("The sheet has a small B", FadeIn(T("small B", 3.4, -.7, 48, RED)), FadeIn(T("a lot of drag", 3.4, -1.5, 42)))

    def p_wind_13(self, t):
        self.show([HD("a trap: the same name")], rt=.4)
        t.at("turn the fraction around", FadeIn(tex(r"\frac{m}{C_D A}", size=90, color=GREEN).move_to([-3.2, .6, 0])), FadeIn(tex(r"\frac{C_D A}{m}", size=90, color=RED).move_to([3.2, .6, 0])))
        t.at("a lot of drag", FadeIn(T("large: little drag", -3.2, -.9, 42, GREEN)), FadeIn(T("large: a lot of drag", 3.2, -.9, 42, RED)))
        t.at("look at the units first", FadeIn(tex(r"\text{kg/m}^2", size=62).move_to([-3.2, -2.0, 0])), FadeIn(tex(r"\text{m}^2\text{/kg}", size=62).move_to([3.2, -2.0, 0])))

    def p_wind_14(self, t):
        self.show([FadeIn(self.drag_formula(1.4))], rt=.5)
        self.rows(t, (("against the motion", "against the motion through the air", RED), ("grows with the density", "with the density, with the speed squared", AIR), ("a large number", "large B: little drag", VEC)), y=-.2, dy=.95, size=44)

    # ============================================================ 2 the air turns too
    def p_turning_1(self, t):
        self.show([HD("three little letters"), FadeIn(tex(r"\mathbf v_{\text{rel}}", size=130, color=VC).move_to([0, .7, 0]))], rt=.5)
        t.at("just standing still", FadeIn(T("Does the air stand still?", 0, -1.3, 50, VEC)))

    TOPV = View(-90, 90)

    def from_top(self, o=(-3.3, -.2), R=1.2, turn=1.0):
        return self.airy(o, R, 1.75, turn, self.TOPV)

    def winds(self, o=(-3.3, -.2), R=1.2, r=1.45, n=8, L=.42):
        o = np.array([o[0], o[1], 0.0])
        return VGroup(*[arrow2(o + r * R * np.array([np.cos(a), np.sin(a), 0]), o + r * R * np.array([np.cos(a + L), np.sin(a + L), 0]), AIR, 6, .2) for a in np.linspace(0, TAU, n, endpoint=False)])

    def p_turning_2(self, t):
        a = ValueTracker(1.0)
        o = np.array([-3.3, -.2, 0])
        g = always_redraw(lambda: self.from_top(turn=a.get_value()))
        w = always_redraw(lambda: self.winds().rotate(a.get_value() - 1, about_point=o))
        self.show([FadeIn(g)], rt=.6)
        self.add(g)
        t.at("it takes its air with it", FadeIn(T("the air turns with it", 3.6, 1.0, 42, AIR)), rt=.6)
        self.play(FadeIn(w), run_time=.5)
        self.add(w)
        t.at("a terrible storm", a.animate(rate_func=linear).set_value(1.9), FadeIn(T("else: a storm all day", 3.6, 0, 40, RED)), rt=2)
        t.at("moves to the east", a.animate(rate_func=linear).set_value(3.0), FadeIn(T("to the east", 3.6, -1.2, 44)), rt=2.4)
        self.stop(g)
        self.stop(w)

    def p_turning_3(self, t):
        self.show([HD("the wind that the satellite feels")], rt=.4)
        t.at("omega cross r", FadeIn(tex(r"\boldsymbol\omega_E\times\mathbf r", size=80, color=AIR).move_to([2.1, .7, 0])), FadeIn(T("the air", 2.1, -.4, 40, AIR)))
        t.at("the velocity of the satellite", FadeIn(tex(r"\mathbf v_{\text{rel}} = \mathbf v\ -", size=80, color=VC).move_to([-1.4, .7, 0])), FadeIn(T("the satellite", -.6, -.4, 40, VC)))
        t.at("the wind that the satellite feels", FadeIn(T("relative to the air", 0, -1.8, 46, VEC)))

    def p_turning_4(self, t):
        self.show([HD("over the equator, at 300 km")], rt=.4)
        k = 9.0 / (N3 * R3)
        t.at("half a kilometre per second", FadeIn(arrow2([-5.6, .7, 0], [-5.6 + max(.75, k * WE * R3), .7, 0], AIR, 10)), FadeIn(T(f"air: {WE * R3:.1f} km/s", -2.6, .7, 44, AIR)))
        t.at("with almost eight", FadeIn(arrow2([-5.6, -.5, 0], [-5.6 + 9.0, -.5, 0], VC, 10)), FadeIn(T(f"satellite: {N3 * R3:.1f} km/s", -2.6, -1.1, 44, VC)))
        t.at("about six percent", FadeIn(T("6 %", 4.8, .7, 60, VEC)))

    def p_turning_5(self, t):
        self.show([FadeIn(self.from_top()), FadeIn(self.winds())], rt=.6)
        o = np.array([-3.3, -.2, 0])
        t.at("flies to the east", FadeIn(Arc(2.45, -.5, 1.4, color=VC, stroke_width=8).shift(o)), FadeIn(self.craft(o + 2.45 * np.array([np.cos(.9), np.sin(.9), 0]), .9, .8)), FadeIn(T("flight: east", 3.6, .9, 44, VC)))
        t.at("larger or smaller", FadeIn(T("more drag, or less?", 3.6, -.5, 44, VEC)))

    def p_turning_6(self, t):
        self.show([HD("wind in the back")], rt=.4)
        t.at("the wind in its back", FadeIn(self.craft((-3.6, .8), 0, 1.2)), FadeIn(arrow2([-3.2, .8, 0], [-.6, .8, 0], VC, 10)), FadeIn(arrow2([-5.8, .8, 0], [-4.5, .8, 0], AIR, 8)))
        t.at("six percent lower", FadeIn(T("speed: 6 % lower", 3.2, .8, 46, AIR)))
        t.at("about twelve percent lower", FadeIn(tex(r"0.94^2 \approx 0.88", size=70).move_to([-2.8, -1.2, 0])), FadeIn(T("drag: 12 % lower", 3.2, -1.2, 46, GREEN)))

    def p_turning_7(self, t):
        self.show([HD("the other directions")], rt=.4)
        self.rows(t, (("If you fly to the west", "west: wind in your face", WHITE), ("thirteen percent higher", "drag: 13 % higher", RED), ("over the poles", "poles: wind from the side, hardly matters", GREY_A)), y=1.0, dy=1.2, size=46)

    def p_turning_8(self, t):
        self.show([FadeIn(self.from_top())], rt=.5)
        t.at("doesn't quite keep up", FadeIn(self.winds(r=1.2, n=6, L=.62)), FadeIn(self.winds(r=1.62, n=6, L=.34)), FadeIn(T("higher air lags behind", 3.6, 1.0, 40, AIR)))
        t.at("real winds on top", FadeIn(T("and there are winds", 3.6, 0, 40)))
        t.at("what you leave out", FadeIn(T("know what you leave out", 3.6, -1.4, 34, VEC)))

    def p_turning_9(self, t):
        self.show([HD("a typical mistake")], rt=.4)
        self.rows(t, (("If you forget the turning air", "the turning air forgotten", WHITE), ("nothing crashes", "no crash, the orbit looks fine", GREY_A), ("wrong by several percent", "drag wrong by several percent", RED)), y=1.0, dy=1.2, size=48)

    def p_turning_10(self, t):
        self.show([FadeIn(tex(r"\mathbf v_{\text{rel}} = \mathbf v - \boldsymbol\omega_E\times\mathbf r", size=84, color=VC).move_to([0, 1.3, 0]))], rt=.5)
        t.at("If you fly with the Earth", FadeIn(T("with the Earth: less drag", 0, -.3, 48, GREEN)))
        t.at("against it", FadeIn(T("against it: more drag", 0, -1.4, 48, RED)))

    # ============================================================ 3 how thin is the air
    def p_thin_1(self, t):
        q = [(-6.4, -2.6), (-5.2, -1.3), (-4.5, -1.6), (-3.1, .7), (-2.3, -.5), (-1.7, -.1), (-.2, -2.6)]
        m = Polygon(*[[x, y, 0] for x, y in q], color=GREY_B, fill_color=GREY_E, fill_opacity=1)
        rng = np.random.default_rng(3)
        d = VGroup(*[Dot([rng.uniform(-6.3, 6.3), -2.6 + 5.2 * h, 0], radius=.05, color=AIR) for h in rng.beta(1, 3.2, 150)])
        d.remove(*[m for m in d if m.get_x() > -.6 and m.get_y() > .3])
        d.audit_ok = True
        self.show([FadeIn(d), FadeIn(m)], rt=.6)
        t.at("the air is thinner", FadeIn(T("thinner", -3.1, 1.3, 44, AIR)))
        t.at("it never stops", FadeIn(T("no end", 3.2, 1.9, 44)))
        t.at("how fast does it fall", FadeIn(T("How fast does it fall?", 3.2, .8, 44, VEC)))

    def layers(self, x=-3.6, n=6, w=3.6, y0=-2.6):
        """Slabs with the same amount of air: each one is thicker than the one below."""
        g, y = VGroup(), y0
        for k in range(n):
            h = -1.8 * np.log(1 - 1 / (n + 1.2 - k))
            m = Rectangle(width=w, height=h, color=AIR, fill_color=AIR, fill_opacity=.75 * .68 ** k, stroke_width=4).move_to([x, y + h / 2, 0])
            m.audit_ok = True
            g.add(m)
            y += h
        return g, y

    def p_thin_2(self, t):
        g, y = self.layers()
        self.show([FadeIn(g)], rt=.6)
        t.at("carries all the air above", FadeIn(VGroup(*[arrow2([x, y + .95, 0], [x, y + .1, 0], RED, 9) for x in (-4.6, -3.6, -2.6)])), FadeIn(T("the weight of the air above", 2.9, .9, 40, RED)))
        t.at("it's pressed together", FadeIn(T("below: pressed together", 2.9, -2.2, 40)))
        t.at("the air is thinner", FadeIn(T("above: thinner", 2.9, -.4, 40, AIR)))

    def stairs(self, n=7, o=(-5.8, -2.4), w=1.15, h=4.2):
        g = VGroup()
        for k in range(n):
            b = h * np.exp(-k)
            m = Rectangle(width=w * .86, height=max(b, .03), color=AIR, fill_color=AIR, fill_opacity=.75, stroke_width=3)
            m.move_to([o[0] + w * (k + .5), o[1] + max(b, .03) / 2, 0])
            g.add(m)
        return g

    def p_thin_3(self, t):
        self.show([HD("one step up")], rt=.4)
        t.at("by the same amount", FadeIn(T("not: the same amount less", 0, .9, 48, GREY_A)))
        t.at("by the same factor", FadeIn(T("but: the same factor less", 0, -.2, 52, AIR)))
        t.at("an exponential function", FadeIn(T("an exponential function", 0, -1.7, 46, VEC)))

    def p_thin_4(self, t):
        g = self.stairs()
        self.show([FadeIn(Line([-5.9, -2.4, 0], [2.5, -2.4, 0], color=GREY_B, stroke_width=5)), FadeIn(g[0])], rt=.5)
        t.at("a bit more than one third", FadeIn(g[1]), FadeIn(T("a bit more than 1/3", 2.4, 1.6, 44, AIR)))
        t.at("One third of one third", FadeIn(g[2]))
        t.at("of one third", FadeIn(g[3]), nth=1)
        t.at("After ten steps", FadeIn(g[4:]), FadeIn(T("10 steps: almost nothing", 2.4, .6, 40)))
        t.at("never quite zero", FadeIn(T("never zero", 2.4, -.4, 40, VEC)))

    def p_thin_5(self, t):
        m = MathTex(r"\rho = ", r"\rho_0", r"\,\exp\left(-\frac{h-h_0}{H}\right)", font_size=84).move_to([0, 1.1, 0])
        self.show([FadeIn(m[0])], rt=.4)
        t.at("Rho zero is the density", FadeIn(m[1]), FadeIn(T("known: the density at one height", 0, -.4, 40, AIR)))
        t.at("the exponential function", FadeIn(m[2]))
        t.at("the height of one step", FadeIn(tex(r"H\text{: the height of one step}", size=56, color=VEC).move_to([0, -1.4, 0])))
        t.at("the scale height", FadeIn(T("scale height", 0, -2.4, 50, VEC)))

    def p_thin_6(self, t):
        g = self.stairs(2, (-5.0, -2.2), 2.0, 4.0)
        self.show([FadeIn(g[0]), FadeIn(Line([-5.2, -2.2, 0], [-.8, -2.2, 0], color=GREY_B, stroke_width=5))], rt=.5)
        t.at("by one scale height", FadeIn(g[1]), FadeIn(T("one H higher", 3.3, 1.2, 46, VEC)))
        t.at("by the factor e", FadeIn(tex(r"\rho\ \to\ \rho/e", size=76, color=AIR).move_to([3.3, .1, 0])))
        t.at("two point seven", FadeIn(tex(r"e \approx 2.7", size=66).move_to([3.3, -1.2, 0])))

    def p_thin_7(self, t):
        self.show([HD("one step of the staircase")], rt=.4)
        t.at("at one hundred kilometres", FadeIn(T("at 100 km:  H = ?", 0, .7, 54, AIR)))
        t.at("at one thousand", FadeIn(T("at 1000 km:  H = ?", 0, -.6, 54, AIR)))

    def p_thin_8(self, t):
        k = 4.2 / 268
        self.show([HD("one step of the staircase")], rt=.4)
        t.at("only about six kilometres", FadeIn(Rectangle(width=1.6, height=max(5.877 * k, .06), color=RED, fill_color=RED, fill_opacity=1).move_to([-4.4, -2.5 + 5.877 * k / 2, 0])), FadeIn(T("at 100 km:", -4.4, -1.2, 40)), FadeIn(T("6 km", -4.4, -1.8, 50, RED)))
        t.at("two hundred and sixty eight", FadeIn(Rectangle(width=1.6, height=4.2, color=AIR, fill_color=AIR, fill_opacity=.8).move_to([.2, -.4, 0])), FadeIn(T("at 1000 km:", 2.9, .4, 40)), FadeIn(T("268 km", 2.9, -.3, 50, AIR)))
        t.at("falls like a rock", FadeIn(T("low: falls fast", 4.0, -1.5, 38, RED)))
        t.at("it falls slowly", FadeIn(T("high: slowly", 4.0, -2.3, 38, AIR)))

    def p_thin_9(self, t):
        self.show([HD("the table of the course")], rt=.4)
        pick = (0, 5, 11, 18)
        rows = VGroup(*[VGroup(txt(f"{H0[k]:.0f} km", 40).move_to([-3.6, 0, 0]), tex(rf"{RHO0[k] / 10 ** np.floor(np.log10(RHO0[k])):.3f}\cdot 10^{{{int(np.floor(np.log10(RHO0[k])))}}}", size=50, color=AIR).move_to([0, 0, 0]), txt(f"{HS[k]:.1f} km", 40, VEC).move_to([3.6, 0, 0])).shift(.75 * j * DOWN) for j, k in enumerate(pick)])
        head = VGroup(txt("from", 36, GREY_B).move_to([-3.6, 1.3, 0]), tex(r"\rho_0\ \text{(kg/m}^3)", size=46, color=GREY_B).move_to([0, 1.3, 0]), tex("H", size=50, color=GREY_B).move_to([3.6, 1.3, 0]))
        rows.shift(.55 * UP)
        t.at("cut the atmosphere into bands", FadeIn(head))
        t.at("Each band has its own", LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=.3), rt=1.6)
        t.at("nineteen of them", FadeIn(T("19 bands, four of them here", 0, -2.6, 40)))

    def p_thin_10(self, t):
        ax, P, c = self.log_chart()
        self.show([FadeIn(ax)], rt=.5)
        t.at("the whole table as a curve", Create(c), rt=2)
        t.at("one hundred times more", FadeIn(T("each line:", 4.4, 1.6, 38)), FadeIn(T("× 100", 4.4, .9, 52, VEC)))
        t.at("a straight line", FadeIn(T("straight pieces", 4.4, -.4, 40, AIR)))
        t.at("from band to band", FadeIn(VGroup(*[Dot(P(x, np.log10(y)), radius=.08, color=VEC) for x, y in zip(H0, RHO0)])), FadeIn(T("each band: its slope", 4.4, -1.3, 34, VEC)))

    def p_thin_11(self, t):
        self.show([HD("one cubic metre")], rt=.4)
        t.at("At the ground", FadeIn(self.dots(-5.0, -2.2, -1.4, 1.4, 160, 5, .045)), FadeIn(Square(3.0, color=GREY_A, stroke_width=5).move_to([-3.6, 0, 0])), FadeIn(T("ground: 1.2 kg", -3.6, -2.1, 40)))
        t.at("At four hundred kilometres", FadeIn(Square(3.0, color=GREY_A, stroke_width=5).move_to([1.2, 0, 0])), FadeIn(T("400 km", 1.2, -2.1, 40)))
        t.at("three hundred billion times", FadeIn(T("300 billion", 4.8, .5, 44, VEC)), FadeIn(T("times thinner", 4.8, -.2, 40, VEC)))

    def p_thin_12(self, t):
        ax, P, c = self.log_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        a, b = P(1000, np.log10(rho(1000))), P(150, np.log10(rho(150)))
        t.at("between one thousand kilometres", FadeIn(Dot(a, radius=.14, color=WHITE)), FadeIn(Dot(b, radius=.14, color=RED)))
        t.at("almost seven hundred thousand", FadeIn(T("× 700 000", 4.4, 1.0, 50, RED)))
        t.at("flies into a wall", FadeIn(T("like a wall", 4.4, -.2, 46)))

    def p_thin_13(self, t):
        self.show([HD("How good is this model?")], rt=.4)
        self.rows(t, (("a very simple approach", "a very simple approach", WHITE), ("good enough to learn with", "good to learn with, and for a first design", GREEN), ("a life of its own", "but the real air changes", RED)), y=1.0, dy=1.2, size=46)

    def p_thin_14(self, t):
        g = self.stairs()
        self.show([FadeIn(Line([-5.9, -2.4, 0], [2.5, -2.4, 0], color=GREY_B, stroke_width=5)), FadeIn(g)], rt=.5)
        t.at("by the same factor", FadeIn(T("the same factor", 1.8, 1.7, 46, AIR)), FadeIn(T("with each scale height", 1.8, 1.0, 40)))
        t.at("most for low orbits", FadeIn(T("low orbits: the most drag", 2.2, -.5, 44, VEC)))

    # ============================================================ 4 the air breathes
    def p_weather_1(self, t):
        ax, P, c = self.log_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("day and night", FadeIn(T("always the same?", 4.4, .9, 36, VEC)))
        t.at("this year and next year", FadeIn(T("day, night,", 4.4, -.2, 38)), FadeIn(T("every year?", 4.4, -.8, 38)))

    def p_weather_2(self, t):
        a = ValueTracker(1.5)
        g = always_redraw(lambda: self.airy(top=a.get_value()))
        o = np.array([-3.2, -.3, 0])
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("The Sun heats the air", FadeIn(T("the Sun heats the air", 3.6, 1.2, 40, SUNC)))
        t.at("It expands", a.animate.set_value(2.1), FadeIn(T("it swells up", 3.6, .3, 44, AIR)), rt=2)
        t.at("at a fixed height", FadeIn(Circle(2.15, color=VC, stroke_width=6).move_to(o)), FadeIn(T("same height, more air", 3.6, -1.0, 40, RED)))
        self.stop(g)

    def bulged(self):
        """From above the pole, the Sun is on the right; the bulge lags by 2.25 hours."""
        o = np.array([-3.1, -.2, 0])
        g = self.airy(o, .95, 1.8, 1.0, self.TOPV, swell=.32)
        g[:-1].rotate(2.25 * 15 * D, about_point=o)
        for k in (-1, 0, 1):
            g.add(arrow2(o + [3.7, .45 * k, 0], o + [2.95, .45 * k, 0], SUNC, 6, .2))
        return o, g

    def p_weather_3(self, t):
        o, g = self.bulged()
        self.show([FadeIn(g)], rt=.5)
        t.at("the air forms a bulge", FadeIn(T("the day side: a bulge", 4.0, -1.8, 38, AIR)))
        t.at("between two and half past two", FadeIn(Line(o, pol(o, 2.4, 2.25 * 15 * D), color=VEC, stroke_width=6)), FadeIn(T("14:00–14:30", .3, 1.6, 42, VEC)))
        t.at("at about four in the morning", FadeIn(Line(o, pol(o, 1.75, (4 - 12) * 15 * D), color=GREY_A, stroke_width=6)), FadeIn(T("4:00: least air", -3.0, -2.4, 40, GREY_A)))

    def p_weather_4(self, t):
        o, g = self.bulged()
        a = ValueTracker(-1.0)
        s = always_redraw(lambda: self.craft(pol(o, 1.62, a.get_value()), a.get_value(), .7))
        self.show([FadeIn(g), FadeIn(Circle(1.62, color=VC, stroke_width=5).move_to(o))], rt=.5)
        self.play(FadeIn(s), run_time=.3)
        self.add(s)
        t.at("once through the bulge", a.animate(rate_func=linear).set_value(1.6), FadeIn(T("bulge: more drag", 4.2, 1.8, 40, RED)), rt=2)
        t.at("through the thin air", a.animate(rate_func=linear).set_value(4.6), FadeIn(T("night: less drag", 4.2, -1.6, 40, GREEN)), rt=2.4)
        self.stop(s)

    def p_weather_5(self, t):
        ax, P = self.chart((-5.6, -2.3), 7.2, 4.0, (0, 33), (0, 1.4), "years", "active Sun", 32)
        x = np.linspace(0, 33, 200)
        self.show([FadeIn(ax)], rt=.4)
        t.at("a cycle of about eleven years", Create(self.curve(P, x, .1 + .8 * np.sin(PI * x / 11) ** 2, SUNC, 7)), FadeIn(self.span(P(5.5, 1.02), P(16.5, 1.02), VEC)), FadeIn(txt("11 years", 38, VEC).move_to(P(11, 1.13))), rt=2)
        t.at("many spots on the Sun", FadeIn(T("many sunspots:", 4.4, 1.2, 40, SUNC)))
        t.at("satellites sink much faster", FadeIn(T("more air up there,", 4.4, .3, 36)), FadeIn(T("faster down", 4.4, -.4, 44, RED)), FadeIn(T("a sketch", 4.4, -2.2, 32, GREY_B)))

    def p_weather_6(self, t):
        self.show([FadeIn(Circle(1.0, color=SUNC, fill_color=SUNC, fill_opacity=1).move_to([-5.2, 0, 0])), FadeIn(self.airy((3.2, 0), .8, 1.7))], rt=.5)
        d = self.dots(-4.0, -3.2, -.9, .9, 60, 7, .05, RED)
        self.play(FadeIn(d), run_time=.3)
        t.at("clouds of charged particles", d.animate(rate_func=linear).shift(4.6 * RIGHT).scale(1.3), rt=2.2)
        t.at("a magnetic storm", FadeIn(T("a magnetic storm", 0, -2.2, 46, RED)))
        t.at("when the next one comes", FadeIn(T("When is the next one?", 0, 2.1, 42, VEC)))

    def p_weather_7(self, t):
        self.show([HD("better models")], rt=.4)
        g, ar = self.flow([("height,", "place, time"), ("Sun and", "magnetism"), ("the", "density")], .4, [WHITE, SUNC, AIR], 3.2, 36)
        t.at("the height, the place", FadeIn(g[0]))
        t.at("numbers for the Sun", FadeIn(ar[0]), FadeIn(g[1]), FadeIn(ar[1]), FadeIn(g[2]))
        t.at("a forecast for the Sun", FadeIn(T("needs a forecast for the Sun", 0, -1.6, 46, RED)))

    def p_weather_8(self, t):
        self.show([HD("two partners")], rt=.4)
        t.at("The belt of the Earth", FadeIn(self.card(["the belt", Text("always the same", font_size=44, color=BELT)], (-3.4, .2, 0), 4.8, 42, BELT)))
        t.at("the mood of the Sun", FadeIn(self.card(["the air", Text("the mood of the Sun", font_size=40, color=RED)], (3.4, .2, 0), 4.8, 42, AIR)))

    def p_weather_9(self, t):
        self.show([HD("the density changes with")], rt=.4)
        self.rows(t, (("with the height", "the height", AIR), ("the time of the day", "the time of the day", VEC), ("and with the Sun", "the Sun", SUNC)), y=1.1, dy=.95, size=50)
        t.at("the drag grows", FadeIn(T("active Sun: more drag", 0, -2.1, 46, RED)))

    # ============================================================ 5 where the energy goes
    def p_energy_1(self, t):
        self.show([HD("what does drag do to the orbit?")], rt=.4)
        t.at("start the computer", FadeIn(T("the computer", -3.4, .3, 46, GREY_A)))
        t.at("ask the energy", FadeIn(T("the energy", 3.4, .3, 56, VEC)))
        t.at("the end of the story", FadeIn(T("knows the end of the story", 0, -1.5, 44)))

    def p_energy_2(self, t):
        self.show([FadeIn(self.craft((-3.6, .9), 0, 1.2)), FadeIn(arrow2([-3.2, .9, 0], [-1.2, .9, 0], VC, 9))], rt=.5)
        t.at("pushes you forward", FadeIn(T("push forward: you win", 3.0, 1.4, 40, GREEN)))
        t.at("against your motion", FadeIn(arrow2([-4.0, .9, 0], [-5.7, .9, 0], RED, 9)), FadeIn(T("push back: you lose", 3.0, .5, 40, RED)))
        t.at("the dot product", FadeIn(tex(r"\dot E = \mathbf v\cdot\mathbf a_D", size=90, color=VEC).move_to([0, -1.4, 0])))

    def p_energy_3(self, t):
        ax, P = self.chart((-5.6, -2.3), 7.0, 4.0, (0, 1), (0, 1.1), "time", "energy", 32)
        x = np.linspace(0, .97, 200)
        self.show([FadeIn(ax)], rt=.4)
        t.at("the energy only goes down", Create(self.curve(P, x, .85 - .3 * x - .25 * x ** 3, RED, 8)), FadeIn(T("with drag:", 4.4, .9, 40, RED)), FadeIn(T("only down", 4.4, .2, 40, RED)), rt=1.8)
        t.at("it went up and down", Create(self.curve(P, x, .95 + .06 * np.sin(TAU * 7 * x), BELT, 5)), FadeIn(T("belt: comes back", 4.4, 1.8, 38, BELT)), rt=1.2)
        t.at("It becomes heat", FadeIn(T("it becomes heat", 4.4, -1.2, 40)))

    def p_energy_4(self, t):
        self.show([HD("a test for your code")], rt=.4)
        t.at("before and after", FadeIn(tex(r"E_{\text{after}} - E_{\text{before}}", size=66, color=VEC).move_to([-3.3, .5, 0])))
        t.at("add up the dot product", FadeIn(tex(r"\int \mathbf v\cdot\mathbf a_D\,dt", size=66, color=AIR).move_to([3.4, .5, 0])), FadeIn(tex("=", size=80).move_to([.3, .5, 0])))
        t.at("a mistake in your force", FadeIn(T("not equal? a mistake in the force", 0, -1.4, 44, RED)))

    def p_energy_5(self, t):
        self.show([HD("less energy"), FadeIn(tex(r"E = -\frac{\mu}{2a}", size=90, color=VEC).move_to([-3.0, .2, 0]))], rt=.5)
        t.at("it gets more negative", FadeIn(tex(r"E\ \downarrow", size=80, color=RED).move_to([3.0, .8, 0])))
        t.at("the orbit has to become smaller", FadeIn(tex(r"a\ \downarrow", size=80, color=VC).move_to([3.0, -.6, 0])))

    def p_energy_6(self, t):
        self.show([FadeIn(self.airy())], rt=.5)
        t.at("in a long spiral", Create(self.ring_down(7)), FadeIn(T("a long spiral", 3.6, 1.2, 46, VC)), rt=3)
        t.at("there's more air", FadeIn(T("lower: more air", 3.6, .1, 42, AIR)))
        t.at("a bit larger", FadeIn(T("the next step: larger", 3.6, -.9, 40, RED)))

    def p_energy_7(self, t):
        self.show([HD("derivation D6")], rt=.4)
        t.at("The energy per second", FadeIn(self.card(["energy", "per second"], (-4.2, .4, 0), 3.2, 40, VEC)))
        t.at("the size", FadeIn(self.card(["energy", "and size"], (0, .4, 0), 3.2, 40, VC)))
        t.at("the speed on a circle", FadeIn(self.card(["speed on", "a circle"], (4.2, .4, 0), 3.2, 40, AIR)))
        t.at("Put them together", FadeIn(T("How fast does it sink? Your turn", 0, -1.8, 44)))

    def p_energy_8(self, t):
        self.show([HD("drag and energy")], rt=.4)
        self.rows(t, (("only takes energy away", "drag only takes energy", RED), ("the orbit shrinks", "the orbit shrinks", VC), ("the faster it shrinks", "lower: faster and faster", VEC)), y=1.0, dy=1.2, size=50)

    # ============================================================ 6 the paradox
    def p_paradox_1(self, t):
        self.show([FadeIn(self.airy()), FadeIn(self.ring_down(3))], rt=.6)
        t.at("The air brakes the satellite", FadeIn(T("the air brakes it", 3.6, 1.3, 42, RED)))
        t.at("slower or faster", FadeIn(T("After one year:", 3.6, .1, 42)), FadeIn(T("slower or faster?", 3.6, -.6, 46, VEC)))

    def p_paradox_2(self, t):
        self.show([HD("look at the formula")], rt=.4)
        t.at("The speed is the square root", FadeIn(tex(r"v = \sqrt{\frac{\mu}{a}}", size=96, color=VC).move_to([-3.0, .2, 0])))
        t.at("And the orbit gets smaller", FadeIn(tex(r"a\ \downarrow", size=80).move_to([3.0, .9, 0])))
        t.at("the speed gets larger", FadeIn(tex(r"v\ \uparrow", size=80, color=GREEN).move_to([3.0, -.5, 0])))

    def p_paradox_3(self, t):
        f = ValueTracker(0)
        o, R = (-3.3, -.3), 1.0
        P = lambda x: self.spiral(x, o, R)

        def make():
            p = P(max(f.get_value(), .004))
            return VGroup(VMobject(color=VC, stroke_width=4).set_points_as_corners(p), Dot(p[-1], radius=.13, color=WHITE))
        g = always_redraw(make)
        q = lambda y: np.interp(f.get_value(), SP_T, y)
        h = always_redraw(lambda: txt(f"{q(SP_R) - RE:.0f} km", 54, AIR).move_to([3.6, 1.0, 0]))
        v = always_redraw(lambda: txt(f"{q(SP_V):.2f} km/s", 60, VC).move_to([3.6, -.3, 0]))
        self.show([FadeIn(self.globe(o, R, self.TOPV, 1.0, land=True)), FadeIn(T("drag much too strong,", 3.6, -1.7, 34, GREY_A)), FadeIn(T("height not to scale", 3.6, -2.2, 34, GREY_A))], rt=.5)
        t.at("I've made the drag much too strong", FadeIn(g), FadeIn(h), FadeIn(v), rt=.5)
        self.add(g, h, v)
        t.at("It spirals down", f.animate(rate_func=linear).set_value(1), rt=7)
        for m in (g, h, v):
            self.stop(m)

    def p_paradox_4(self, t):
        self.show([HD("the brake makes it faster")], rt=.4)
        t.at("the drag paradox", FadeIn(T("the drag paradox", 0, .7, 64, VEC)))
        t.at("sounds wrong, but is true", FadeIn(T("sounds wrong, but is true", 0, -.8, 46)))

    def p_paradox_5(self, t):
        self.show([FadeIn(self.globe((-3.2, -.6), 1.2, land=True)), FadeIn(self.craft((-3.2, 1.75), PI / 2, .9))], rt=.5)
        t.at("From the height", FadeIn(T("speed from the height", 3.4, 1.2, 44, VC)))
        t.at("it falls a little", FadeIn(arrow2([-3.2, 1.4, 0], [-3.2, .72, 0], GREEN, 9)))
        t.at("the brake or the fall", FadeIn(T("Who wins?", 3.4, 0, 48, VEC)), FadeIn(T("the brake or the fall", 3.4, -.8, 42)))

    def coin(self, x, y, c):
        return VGroup(Circle(.48, color=c, fill_color=c, fill_opacity=.3, stroke_width=6).move_to([x, y, 0]), txt("1 €", 36, c).move_to([x, y, 0]))

    def p_paradox_6(self, t):
        self.show([HD("a shop for height")], rt=.4)
        t.at("asks you for one euro", FadeIn(T("the air wants 1 €", 0, 1.3, 46, RED)))
        t.at("you get two euros", FadeIn(T("sell height: 2 €", -3.8, .2, 42)), FadeIn(self.coin(-4.4, -.9, VEC)), FadeIn(self.coin(-3.2, -.9, VEC)))
        t.at("One euro goes to the air", FadeIn(self.coin(1.0, -.4, RED)), FadeIn(T("to the air", 3.2, -.4, 42, RED)))
        t.at("the other one, you keep", FadeIn(self.coin(1.0, -1.8, GREEN)), FadeIn(T("your speed", 3.2, -1.8, 42, GREEN)))

    def p_paradox_7(self, t):
        ax = Line([-5.8, .2, 0], [5.8, .2, 0], color=GREY_B, stroke_width=5)
        self.show([HD("the exact ratio, for a circle"), FadeIn(ax)], rt=.5)

        def bar(x, k, s, c):
            m = Rectangle(width=1.5, height=abs(k) * 1.15, color=c, fill_color=c, fill_opacity=.8).move_to([x, .2 + k * 1.15 / 2, 0])
            return FadeIn(m), FadeIn(txt(s, 40, c).move_to([x, .2 + (.4 if k < 0 else -.4), 0])), FadeIn(txt(f"{k:+d}".replace("-", "−"), 48, c).move_to([x, .2 + k * 1.15 + (.4 if k > 0 else -.4), 0]))
        t.at("When drag takes one part", *bar(-4.0, -1, "total", RED))
        t.at("falls by two parts", *bar(0, -2, "height", VEC))
        t.at("grows by one part", *bar(4.0, 1, "motion", GREEN))

    def p_paradox_8(self, t):
        self.show([FadeIn(self.cyclist((-3.6, -1.7))), FadeIn(Line([-6.4, -2.35, 0], [-.6, -2.35, 0], color=GREY_B, stroke_width=5))], rt=.5)
        t.at("I don't get faster", FadeIn(T("braking: not faster", 3.4, .9, 44, RED)))
        t.at("What's the difference", FadeIn(T("What's the difference?", 3.5, -.4, 38, VEC)))

    def p_paradox_9(self, t):
        self.show([HD("the satellite is falling all the time")], rt=.4)
        g, ar = self.flow([("a bit", "slower"), ("falls", "inwards"), ("lower and", "faster")], -.1, [RED, WHITE, GREEN], 3.1, 40)
        t.at("a tiny bit slower", FadeIn(g[0]))
        t.at("So it falls inwards", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("lower orbits are faster", FadeIn(ar[1]), FadeIn(g[2]))

    def p_paradox_10(self, t):
        self.show([HD("from 400 to 399 km")], rt=.4)
        t.at("lose one kilometre of height", FadeIn(T("1 km lower", -3.4, .9, 50, AIR)))
        t.at("half a metre per second", FadeIn(T("+0.57 m/s", 3.2, .9, 56, GREEN)))
        t.at("a shorter way around", FadeIn(T("and a shorter way around", 0, -.5, 44)))
        t.at("it comes earlier", FadeIn(T("earlier with each turn", 0, -1.6, 46, VEC)))

    def p_paradox_11(self, t):
        self.show([HD("measure the air with a watch")], rt=.4)
        c = np.array([-3.4, -.4, 0])
        t.at("a little too early", FadeIn(Circle(1.5, color=GREY_A, stroke_width=7).move_to(c)), *[FadeIn(Line(pol(c, 1.3, a), pol(c, 1.5, a), color=GREY_A, stroke_width=5)) for a in np.linspace(0, TAU, 12, endpoint=False)],
             FadeIn(Line(c, pol(c, 1.15, 1.2), color=VEC, stroke_width=8)), FadeIn(Line(c, pol(c, .8, 2.6), color=VEC, stroke_width=8)), FadeIn(T("too early?", 3.2, .8, 48, VEC)))
        t.at("it's sinking", FadeIn(T("it's sinking", 3.2, -.2, 48, RED)))
        t.at("only by looking at your watch", FadeIn(T("so there's air", 3.2, -1.2, 48, AIR)))

    def p_paradox_12(self, t):
        self.show([HD("the drag paradox")], rt=.4)
        self.rows(t, (("drag brakes the satellite", "braked, and yet faster", VEC), ("pays the air with one half", "half of the height: to the air", RED), ("keeps the other half", "the other half: speed", GREEN)), y=1.0, dy=1.2, size=50)

    # ============================================================ 7 the ellipse gets round
    def ellipses(self, hs, o=(-2.0, -.2), rp=.95, R=.6, colors=None):
        """Ellipses with the same perigee (on the left) and different apogees."""
        o = np.array([o[0], o[1], 0.0])
        g = VGroup()
        for k, ra in enumerate(hs):
            orb = Conic.radii(rp, ra)
            q = np.linspace(0, TAU, 160)
            r = orb.a * (1 - orb.e ** 2) / (1 + orb.e * np.cos(q))
            g.add(VMobject(color=colors[k] if colors else VC, stroke_width=6).set_points_as_corners([o + a * np.array([-np.cos(b), np.sin(b), 0]) for a, b in zip(r, q)]))
        return o, g

    def around(self, o, R=.6, top=2.1):
        return self.airy(o, R, top, 1.0, self.TOPV)

    def p_round_1(self, t):
        o, g = self.ellipses((5.2,), (-4.0, -.2))
        self.show([FadeIn(self.around(o))], rt=.4)
        t.at("a long ellipse", Create(g), rt=1.5)
        t.at("dives deep at one end", FadeIn(Dot(o + [-.95, 0, 0], radius=.14, color=RED)))
        t.at("goes far out", FadeIn(Dot(o + [5.2, 0, 0], radius=.14, color=VEC)), FadeIn(T("What happens to it?", 4.0, 2.2, 40)))

    def p_round_2(self, t):
        o, g = self.ellipses((5.2,), (-4.0, -.2))
        self.show([FadeIn(self.around(o)), FadeIn(g)], rt=.4)
        t.at("Where does the air pull", FadeIn(T("Where does the air pull?", 3.3, 2.35, 40, VEC)))

    def p_round_3(self, t):
        o, g = self.ellipses((5.2,), (-4.0, -.2))
        p = o + [-.95, 0, 0]
        self.show([FadeIn(self.around(o)), FadeIn(g)], rt=.4)
        t.at("Almost only at the lowest point", FadeIn(Dot(p, radius=.14, color=RED)), FadeIn(T("lowest point: dense air, highest speed", -2.1, -2.75, 36, RED)))
        t.at("hardly any air", FadeIn(Dot(o + [5.2, 0, 0], radius=.14, color=GREY_A)), FadeIn(T("hardly any air", 3.4, 1.9, 38, GREY_A)))
        t.at("one short push of the brake", FadeIn(arrow2(p, p + [0, 1.0, 0], RED, 9)))

    def p_round_4(self, t):
        o, g = self.ellipses((5.2,), (-4.0, -.2))
        self.show([FadeIn(self.around(o)), FadeIn(g), FadeIn(Dot(o + [-.95, 0, 0], radius=.14, color=RED))], rt=.4)
        t.at("You brake at perigee", FadeIn(T("brake here", -4.6, -2.7, 40, RED)))
        t.at("Which side of the orbit", FadeIn(T("Which side comes down?", 3.1, 2.35, 40, VEC)))

    def p_round_5(self, t):
        hs = (5.2, 4.2, 3.2, 2.3, 1.6)
        o, g = self.ellipses(hs, (-4.0, -.2), colors=[VC, "#7fd98f", "#8fc7a0", "#9fb5b0", "#afa3c0"])
        self.show([FadeIn(self.around(o)), FadeIn(g[0])], rt=.4)
        t.at("Perigee stays almost where it is", FadeIn(Dot(o + [-.95, 0, 0], radius=.14, color=RED)), FadeIn(T("lowest point: stays", -4.2, -2.75, 36, RED)))
        t.at("doesn't get as high", LaggedStart(*[Create(m) for m in g[1:]], lag_ratio=.6), rt=3)
        t.at("the highest point comes down", FadeIn(arrow2(o + [5.3, 1.3, 0], o + [2.2, 1.3, 0], VEC, 9)), FadeIn(T("highest point: comes down", 3.2, 2.35, 38, VEC)))

    def p_round_6(self, t):
        self.show([HD("four months, B = 100")], rt=.4)
        t.at("two hundred and twenty kilometres", FadeIn(T("lowest: 220 km", -3.4, .9, 44, RED)))
        t.at("its highest at two thousand", FadeIn(T("highest: 2000 km", 3.4, .9, 44, VEC)))
        t.at("one hundred and eighty kilometres", FadeIn(T("180 km lower", 3.4, -.5, 52, VEC)))
        t.at("By less than two", FadeIn(T("less than 2 km lower", -3.4, -.5, 44, RED)))

    def p_round_7(self, t):
        o = np.array([-3.4, -.2, 0])
        _, g = self.ellipses((3.4, 2.4, 1.5), (-3.4, -.2), colors=["#4f7f60", "#6fae80", VC])
        self.show([FadeIn(self.around(o))], rt=.4)
        t.at("slowly becomes a circle", LaggedStart(*[Create(m) for m in g], lag_ratio=.6), rt=3)
        t.at("air all around", FadeIn(T("a circle: air all around", 3.5, 1.9, 40, AIR)))
        t.at("it's soon over", FadeIn(T("then it falls", 3.5, -1.8, 44, RED)))

    def p_round_8(self, t):
        self.show([HD("drag on a long ellipse")], rt=.4)
        self.rows(t, (("works at the lowest point", "pull at the lowest point", RED), ("pulls down the highest point", "the highest point comes down", VEC), ("First the orbit gets round", "first round, then down", VC)), y=1.0, dy=1.2, size=48)

    # ============================================================ 8 lifetime
    def p_life_1(self, t):
        self.show([HD("the question of every customer")], rt=.4)
        t.at("How long will my satellite", FadeIn(T("How long does it stay up?", 0, .7, 56, VEC)))
        t.at("compute every single turn", FadeIn(T("every turn, for years?", 0, -.8, 44)))
        t.at("thousands of turns", FadeIn(T("thousands of turns", 0, -1.7, 44, RED)))

    def p_life_2(self, t):
        ax, P = self.chart((-5.6, -2.3), 7.0, 4.0, (0, 1), (0, 1.1), "time", "height", 32)
        self.show([FadeIn(ax)], rt=.4)
        x = np.linspace(0, .96, 160)
        t.at("still almost a circle", FadeIn(T("each turn: a circle", 4.4, 1.2, 38, VC)))
        t.at("We only look at the height", Create(self.curve(P, x, .95 - .55 * x ** 2, AIR, 8)), FadeIn(T("only the height", 4.4, .2, 40, AIR)), rt=1.8)
        t.at("how fast it sinks", FadeIn(T("how fast it sinks", 4.4, -.8, 40, VEC)))

    def p_life_3(self, t):
        self.show([HD("like a car trip")], rt=.4)
        x = np.array([-6.0, -4.4, -2.4, .4, 3.0, 5.6])
        self.play(FadeIn(Line([-6.0, .3, 0], [5.6, .3, 0], color=GREY_B, stroke_width=8)), run_time=.4)
        t.at("your speed at each kilometre", FadeIn(VGroup(*[Line([q, .05, 0], [q, .55, 0], color=GREY_A, stroke_width=5) for q in x])))
        t.at("divide the length by the speed", FadeIn(tex(r"\text{time} = \frac{\text{length}}{\text{speed}}", size=64, color=VEC).move_to([0, -1.0, 0])))
        t.at("add up all the times", FadeIn(T("for each piece, then add up", 0, -2.3, 44)))

    def p_life_4(self, t):
        self.show([HD("the same for the orbit")], rt=.4)
        t.at("that's this integral", FadeIn(tex(r"t_{\text{life}} = \int_{a_{\text{end}}}^{a_0} \frac{da}{|\dot a(a)|}", size=90, color=VEC).move_to([0, .5, 0])))
        t.at("divided by the rate", FadeIn(T("small steps, divided by the rate", 0, -1.3, 42)))
        t.at("where the satellite burns up", FadeIn(T("down to 100 km", 0, -2.2, 42, RED)))

    def p_life_5(self, t):
        ax, P, c = self.life_chart()
        self.show([FadeIn(ax)], rt=.5)
        t.at("at four hundred kilometres", FadeIn(T("400 km, B = 100", 4.5, 1.7, 40)))
        t.at("two hundred and twenty kilograms", FadeIn(T("220 kg per m²", 4.5, 1.0, 40, GREY_A)))
        t.at("The result is", Create(c), FadeIn(T("309 days", 4.5, -.3, 56, VEC)), rt=2)
        t.at("about ten months", FadeIn(T("about 10 months", 4.4, -1.2, 38)))

    def p_life_6(self, t):
        ax, P, c = self.life_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        h = np.interp(LIFE / 2, LT, LH)
        t.at("After half of its life", FadeIn(Dot(P(LIFE / 2, h), radius=.14, color=VEC)), FadeIn(DashedLine(P(LIFE / 2, h), P(LIFE / 2, 0), color=VEC, stroke_width=5)), FadeIn(T("half of its life:", 4.5, 1.2, 40)))
        t.at("thirty five kilometres", FadeIn(T("only 35 km lower", 4.4, .5, 38, VEC)))
        t.at("like a stone", FadeIn(T("then like a stone", 4.4, -.9, 38, RED)))

    def p_life_7(self, t):
        ax, P, c = self.life_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("the last one hundred and fifty", FadeIn(DashedLine(P(0, 250), P(320, 250), color=RED, stroke_width=5)), FadeIn(DashedLine(P(0, 100), P(320, 100), color=RED, stroke_width=5)))
        t.at("down to one hundred", FadeIn(T("250 to 100 km:", 4.5, .8, 40, RED)), FadeIn(T("how long?", 4.5, 0, 48, VEC)))

    def p_life_8(self, t):
        ax, P, c = self.life_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.4)
        k = LH <= 250
        t.at("Eleven days", FadeIn(self.curve(P, LT[k], LH[k], RED, 11)), FadeIn(T("11 days", 4.5, 1.0, 58, RED)))
        t.at("close to its first height", FadeIn(self.curve(P, LT[LH >= 330], LH[LH >= 330], GREEN, 11)), FadeIn(T("most of its life:", 4.5, -.3, 38, GREEN)), FadeIn(T("near the top", 4.5, -.9, 38, GREEN)))

    def p_life_9(self, t):
        self.show([HD("where do you stop?")], rt=.4)
        t.at("at one hundred and fifty", FadeIn(T("150 km or 100 km", 0, .8, 52)))
        t.at("by a few hours", FadeIn(T("a few hours, out of 309 days", 0, -.4, 46, GREY_A)))
        t.at("The top is what counts", FadeIn(T("the top is what counts", 0, -1.7, 48, GREEN)))

    def p_life_10(self, t):
        self.show([HD("an estimate for your pocket")], rt=.4)
        m = tex(r"t_{\text{life}} \approx \frac{H}{|\dot a_0|}", size=96, color=VEC).move_to([-3.0, .2, 0])
        t.at("Take one scale height", FadeIn(m))
        t.at("the speed of sinking at the start", FadeIn(T("H: scale height at the start", 3.3, 1.3, 38, AIR)), FadeIn(T("below: speed of sinking", 3.3, .5, 38)))
        t.at("three hundred and fifty days", FadeIn(T("350 days", 3.3, -.8, 52, VEC)))
        t.at("but close", FadeIn(T("(309 with the integral)", 3.3, -1.6, 38, GREY_A)))

    def p_life_11(self, t):
        self.show([HD("why does it work?")], rt=.4)
        t.at("One scale height lower", FadeIn(T("one H lower", -3.6, .8, 46, AIR)))
        t.at("almost three times as dense", FadeIn(T("× 2.7 the air", 2.8, .8, 46, RED)))
        t.at("almost three times as fast", FadeIn(T("× 2.7 the speed of sinking", 2.8, -.1, 42, RED)))
        t.at("in derivation D seven", FadeIn(T("derivation D7: show it exactly", 0, -1.7, 44, VEC)))

    def p_life_12(self, t):
        ax, P, x, L = self.height_chart()
        self.show([FadeIn(ax)], rt=.4)
        t.at("the lifetime against the first height", Create(self.curve(P, x, L, VC, 7)), rt=1.4)
        for cue, h, s, y in (("about forty days", 300, "300 km: 40 days", 1.6), ("it's five years", 500, "500 km: 5 years", .8), ("twenty six years", 600, "600 km: 26 years", 0), ("more than a hundred years", 700, "700 km: 115 years", -.8)):
            t.at(cue, FadeIn(Dot(P(h, np.log10(life(h, 100) / 365.25)), radius=.13, color=VEC)), FadeIn(T(s, 4.4, y, 36)), rt=.6)

    def p_life_13(self, t):
        self.show([HD("100 km more or less")], rt=.4)
        t.at("between years and decades", FadeIn(T("years, or decades", 0, .8, 54, VEC)))
        t.at("A small step in height", FadeIn(T("a small step in height,", 0, -.6, 44)), FadeIn(T("a huge step in time", 0, -1.4, 44, RED)))

    def p_life_14(self, t):
        self.show([FadeIn(tex(r"t_{\text{life}} = \int \frac{da}{|\dot a|}\ \approx\ \frac{H}{|\dot a_0|}", size=88, color=VEC).move_to([0, 1.0, 0]))], rt=.5)
        t.at("spent near the start", FadeIn(T("most of it: near the start", 0, -.7, 48, GREEN)))
        t.at("A good estimate", FadeIn(T("the estimate: one scale height / first rate", 0, -1.8, 42)))

    # ============================================================ 9 an honest answer
    def p_range_1(self, t):
        self.show([HD("your answer to the customer")], rt=.4)
        t.at("Three hundred and nine days", FadeIn(self.card([Text("309 days", font_size=64), Text("signed: ............", font_size=40, color=GREY_A)], (0, .1, 0), 6.0)))
        t.at("Would you sign that", FadeIn(T("Would you sign?", 0, -2.1, 50, VEC)))

    def p_range_2(self, t):
        self.show([HD("better not")], rt=.4)
        t.at("the model of the air", FadeIn(T("depends on: the model of the air", 0, .9, 46, AIR)))
        t.at("the forecast for the Sun", FadeIn(T("and the forecast for the Sun", 0, 0, 46, SUNC)))
        t.at("hasn't read our table", FadeIn(T("the Sun hasn't read our table", 0, -1.5, 44)))

    def band(self, P, x, L):
        d = np.log10(2)
        m = Polygon(*[P(a, b + d) for a, b in zip(x, L)], *[P(a, b - d) for a, b in zip(x[::-1], L[::-1])], color=VEC, fill_color=VEC, fill_opacity=.25, stroke_width=3)
        m.audit_ok = True
        return m

    def p_range_3(self, t):
        ax, P, x, L = self.height_chart()
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, L, VC, 7))], rt=.5)
        t.at("twice as high", FadeIn(T("2 × the air:", 4.4, 1.4, 40, RED)))
        t.at("half as long", FadeIn(T("half as long", 4.4, .8, 40, RED)))
        t.at("only half", FadeIn(T("half the air:", 4.4, -.4, 40, GREEN)))
        t.at("twice as long", FadeIn(T("twice as long", 4.4, -1.0, 40, GREEN)), FadeIn(self.band(P, x, L)))

    def p_range_4(self, t):
        ax, P, x, L = self.height_chart()
        l = np.log10(LIFE / 365.25)
        self.show([FadeIn(ax), FadeIn(self.band(P, x, L)), FadeIn(self.curve(P, x, L, VC, 7))], rt=.5)
        t.at("between five months", FadeIn(Line(P(400, l - np.log10(2)), P(400, l + np.log10(2)), color=WHITE, stroke_width=9)), FadeIn(T("5 months", 4.4, 1.2, 48, VEC)))
        t.at("one point seven years", FadeIn(T("to 1.7 years", 4.4, .4, 48, VEC)))
        t.at("a wide range", FadeIn(T("wide, but true", 4.4, -1.0, 42, GREEN)))

    def p_range_5(self, t):
        self.show([FadeIn(tex(r"B = \frac{m}{C_D\,A}", size=80, color=VEC).move_to([-3.6, 1.0, 0]))], rt=.5)
        t.at("isn't known exactly", FadeIn(tex(r"C_D\text{: not exact}", size=60).move_to([-3.6, -.8, 0])))
        t.at("how the satellite stands", FadeIn(self.craft((1.4, .6), 0, 1.4)), FadeIn(self.craft((3.4, .6), .8, 1.4)), FadeIn(self.craft((5.3, .6), PI / 2, 1.2)), FadeIn(tex(r"A\text{: the attitude}", size=60, color=POINT).move_to([3.4, -1.2, 0])))
        t.at("When it starts to tumble", FadeIn(T("tumbling: always changing", 3.2, -2.2, 38, RED)))

    def p_range_6(self, t):
        self.show([HD("turn the problem around")], rt=.4)
        g, ar = self.flow([("watch it", "sink"), ("fit the", "drag"), ("forecast a", "few days")], .1, [WHITE, AIR, GREEN], 3.1, 40)
        t.at("how fast the satellite really sinks", FadeIn(g[0]))
        t.at("fit the drag", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("the next few days", FadeIn(ar[1]), FadeIn(g[2]))

    def p_range_7(self, t):
        self.show([HD("Skylab, the last hours")], rt=.4)
        t.at("it was tumbling", FadeIn(self.craft((-4.4, .4), .9, 1.8)), FadeIn(T("tumbling, unknown air", 2.0, 1.1, 44, RED)))
        t.at("a small error in the time", FadeIn(T("1 minute too early or late", 2.0, -.1, 44)))
        t.at("more than four hundred kilometres", FadeIn(T("= more than 400 km", 2.0, -1.1, 54, VEC)))

    def p_range_8(self, t):
        self.show([HD("after the mission")], rt=.4)
        t.at("dangerous for all the others", FadeIn(T("dead satellites: a danger", 0, 1.2, 44, RED)))
        t.at("twenty five years", FadeIn(self.card(["space agencies", Text("25 years", font_size=56, color=VEC)], (-3.4, -.7, 0), 4.6, 40)))
        t.at("It says five years", FadeIn(self.card(["USA, low orbits", Text("5 years", font_size=56, color=RED)], (3.4, -.7, 0), 4.6, 40)))

    def p_range_9(self, t):
        ax, P, x, L = self.height_chart()
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, L, VC, 7))], rt=.5)
        t.at("in five years", FadeIn(DashedLine(P(300, np.log10(5)), P(700, np.log10(5)), color=RED, stroke_width=6)), FadeIn(T("5 years", 4.4, .9, 48, RED)), FadeIn(T("how high?", 4.4, 0, 48, VEC)))

    def p_range_10(self, t):
        ax, P, x, L = self.height_chart()
        l = np.log10(5)
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, L, VC, 7)), FadeIn(DashedLine(P(300, l), P(700, l), color=RED, stroke_width=6))], rt=.5)
        t.at("about five hundred kilometres", FadeIn(Dot(P(499, l), radius=.15, color=VEC)), FadeIn(DashedLine(P(499, l), P(499, -1.5), color=VEC, stroke_width=5)), FadeIn(T("500 km", 4.4, 1.4, 56, VEC)))
        t.at("keep some fuel", FadeIn(T("higher: keep fuel,", 4.4, .1, 38)))
        t.at("easier to brake", FadeIn(T("or brake better", 4.4, -.6, 38, AIR)))

    def p_range_11(self, t):
        self.show([FadeIn(self.craft((-3.6, .2), 0, 1.3))], rt=.5)
        t.at("You unfold a big sail", FadeIn(VGroup(*[Polygon([-3.6, .2, 0], [-3.6 + 1.9 * a, .2 + 1.9 * b, 0], [-3.6 + 1.9 * c, .2 + 1.9 * d, 0], color=GREY_A, fill_color=GREY_B, fill_opacity=.45, stroke_width=4) for a, b, c, d in ((1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1), (-1, 1, 1, 1))])), FadeIn(T("a drag sail", 3.0, 1.6, 50, AIR)))
        t.at("the area grows", FadeIn(tex(r"A\ \uparrow", size=74, color=POINT).move_to([1.8, .3, 0])))
        t.at("So B gets smaller", FadeIn(tex(r"B\ \downarrow", size=74, color=VEC).move_to([4.2, .3, 0])))
        t.at("The enemy becomes a helper", FadeIn(T("the enemy helps", 3.0, -1.4, 46, GREEN)))

    def p_range_12(self, t):
        self.show([HD("a lifetime depends on")], rt=.4)
        self.rows(t, (("It depends on the Sun", "the Sun", SUNC), ("on the air", "the air", AIR), ("stands in the wind", "the attitude", POINT)), y=1.1, dy=.95, size=48)
        t.at("Always give a range", FadeIn(T("so: always a range", 0, -2.1, 52, VEC)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.drag_formula(1.2))], rt=.5)
        t.at("there's a bit of air", FadeIn(T("even up there: a bit of air", 0, -.4, 44, AIR)))
        t.at("relative to the air", FadeIn(T("the speed relative to the turning air", 0, -1.6, 44, VC)))

    def p_recap_2(self, t):
        ax, P, c = self.log_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("with each scale height", FadeIn(T("the same factor", 4.4, 1.2, 40, AIR)))
        t.at("with the day, and with the Sun", FadeIn(T("day and Sun:", 4.4, -.1, 40, SUNC)), FadeIn(T("it breathes", 4.4, -.8, 40, SUNC)))

    def p_recap_3(self, t):
        self.show([FadeIn(self.airy())], rt=.5)
        t.at("the orbit shrinks", Create(self.ring_down(6)), FadeIn(T("less energy: lower", 3.6, 1.2, 40, RED)), rt=2.4)
        t.at("the satellite gets faster", FadeIn(T("and faster", 3.6, .3, 46, GREEN)))
        t.at("first gets round", FadeIn(T("first round, then down", 3.6, -1.0, 40, VC)))

    def p_recap_4(self, t):
        ax, P, c = self.life_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("near the first height", FadeIn(T("long at the top", 4.5, 1.2, 40, GREEN)))
        t.at("is a range", FadeIn(T("always a range", 4.4, .2, 40, VEC)))
        t.at("where Skylab would come down", FadeIn(T("Skylab: where?", 4.5, -1.0, 40, RED)))

    def p_recap_5(self, t):
        self.goals(t, ["D6: the speed of sinking", "D7: the lifetime", "build the air into your program", "first guess: which one is faster?"], ["In derivation D six", "In D seven", "you build the air", "write down which one"], "now it's your turn", 42, .5)

    def p_recap_6(self, t):
        self.show([HD("next: two lines of text")], rt=.4)
        t.at("the thousands of others", FadeIn(self.globe((-3.6, -.4), 1.1, land=True)), FadeIn(VGroup(*[Dot(pol((-3.6, -.4), r, a), radius=.05, color=VEC) for r, a in zip(np.random.default_rng(4).uniform(1.25, 2.2, 90), np.random.default_rng(5).uniform(0, TAU, 90))])))
        t.at("in two short lines of text", FadeIn(self.card([Text("1 .....", font="DejaVu Sans Mono", font_size=40), Text("2 .....", font="DejaVu Sans Mono", font_size=40)], (3.0, .1, 0), 5.0)))
        t.at("you learn to read them", FadeIn(T("you learn to read them", 3.0, -1.8, 42, VEC)))
