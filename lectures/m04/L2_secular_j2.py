"""m04.L2 - Secular J2 effects and Sun-synchronous orbits: the pictures.

The words are in L2_secular_j2.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the closed form of the rate of the
node (derivation D3: the code takes the slope of the averaged potential
numerically), the condition for the Sun-synchronous inclination (D4: solved
numerically here) or the ratio of the two rates (D5). It gives no change of the
local time in minutes and no formula for the frozen eccentricity (drills), and
it doesn't answer the check-yourself questions.

The orbits around the Earth in the pictures are not to scale.
Sources: L2_secular_j2.sources.md.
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

# ---------------------------------------------------------------------------- numbers (km, s, degrees per day)
DAY = 86400.0
YEAR = 365.2421897
SUNRATE = 360 / YEAR
assert round(SUNRATE, 4) == .9856


def average(a, e, i):
    """The potential of the belt, averaged over one turn (the formula of the lesson)."""
    return MU * J2 * RE ** 2 / (4 * a ** 3 * (1 - e * e) ** 1.5) * (2 - 3 * np.sin(i) ** 2)


def node_rate(h, i, e=0.0):
    """Degrees per day, from the equation of Lagrange with a numerical slope. h: height of the circle, i in degrees."""
    a, i = RE + h, i * D
    if abs(np.sin(i)) < 1e-9:
        i = 1e-6
    n = np.sqrt(MU / a ** 3)
    return (average(a, e, i + 1e-20j).imag / 1e-20) / (n * a * a * np.sqrt(1 - e * e) * np.sin(i)) * DAY / D


def perigee_rate(a, e, i):
    n = np.sqrt(MU / a ** 3)
    return .75 * n * J2 * (RE / (a * (1 - e * e))) ** 2 * (5 * np.cos(i * D) ** 2 - 1) * DAY / D


def sun_incl(h):
    return brentq(lambda i: node_rate(h, i) - SUNRATE, 90, 130)


ISS_I = 51.6
R4 = RE + 400
T4 = TAU * np.sqrt(R4 ** 3 / MU)
RATE4 = node_rate(400, ISS_I)
assert round(RATE4, 1) == -5.0 and round(360 / 5.0) == 72 and round(30 * RATE4, -1) == -150
PER_TURN = RATE4 * T4 / DAY
assert round(PER_TURN, 2) == -.32 and round(-PER_TURN * D * RE) == 36
assert round(node_rate(400, 1), 0) == -8 and abs(node_rate(1200, 1) + 5.45) < .02 and abs(node_rate(400, 90)) < 1e-6
assert [round(sun_incl(h), 1) for h in (300, 400, 800, 1200)] == [96.7, 97.0, 98.6, 100.4]
_k = sun_incl(800) + .1
assert 3.9 < (node_rate(800, _k) - SUNRATE) * YEAR < 4.4
assert round(perigee_rate(R4, 0, 5)) == 16 and round(perigee_rate(R4, 0, 90)) == -4
CRIT = np.degrees(np.arccos(np.sqrt(.2)))
assert round(CRIT, 1) == 63.4 and round(180 - CRIT, 1) == 116.6
MOL = Conic.radii(RE + 1794, RE + 38567)
_p = perigee_rate(MOL.a, MOL.e, 50)
assert round(_p, 2) == .13 and 95 < _p * 2 * YEAR < 100


def elements(y):
    """Osculating a, i (degrees) and node (radians)."""
    r, v = y[:3], y[3:]
    h = np.cross(r, v)
    return 1 / (2 / np.linalg.norm(r) - v @ v / MU), np.degrees(np.arccos(h[2] / np.linalg.norm(h))), np.arctan2(h[0], -h[1])


_v = np.sqrt(MU / R4)
_y = np.r_[R4, 0, 0, 0, _v * np.cos(ISS_I * D), _v * np.sin(ISS_I * D)]
_s = solve_ivp(lambda t, y: np.r_[y[3:], -MU * y[:3] / np.linalg.norm(y[:3]) ** 3 + pull_belt(y[:3])], (0, 10 * T4), _y, method="DOP853", rtol=1e-10, atol=1e-10, max_step=90)
FT = _s.t / T4
FA, FI, FO = np.array([elements(y) for y in _s.y.T]).T
FO = np.degrees(np.unwrap(FO))
THREE = FT <= 3
assert round(np.ptp(FA[THREE])) == 12 and round(np.ptp(FI[THREE]), 2) == .04 and -.98 < np.interp(3, FT, FO) < -.95
FIT = np.polyfit(_s.t / DAY, FO, 1)
assert round(FIT[0], 2) == -5.03 and round(RATE4, 2) == -5.00

TOP = View(-90, 90)
MOR = -60 * D                                                        # eight o'clock: 60 degrees before noon


class Lecture(BeltPictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def photo(self, x, y, name, w=3.4, long=1.0, side=-1):
        """A picture of a small town from above, with shadows. long: length of the shadows, side: -1 to the west (morning), 1 to the east."""
        c = np.array([x, y, 0])
        frame = Rectangle(width=w, height=.72 * w, color=GREY_A, fill_color="#4d6b45", fill_opacity=1, stroke_width=5).move_to(c)
        g = VGroup(frame)
        houses = VGroup()
        for dx, dy, f in ((-.24, .12, .3), (.05, -.12, .36), (.28, .1, .26), (-.28, -.2, .22)):
            p, h = c + w * np.array([dx, dy, 0]), f * w * .28
            m = np.array([side * long * h, .8 * long * h, 0])                 # from the foot of the house to the tip of the shadow
            a, b = np.array([-side * h, h, 0]), np.array([side * h, -h, 0])
            sh = Polygon(p + a, p + a + m, p + [side * h, h, 0] + m, p + b + m, p + b, color="#1c2a1a")
            g.add(Intersection(sh, frame, color="#1c2a1a", fill_color="#1c2a1a", fill_opacity=.9, stroke_width=0))
            houses.add(Square(2 * h, color="#c98d5b", fill_color="#c98d5b", fill_opacity=1, stroke_width=0).move_to(p))
        g.add(houses)
        g.audit_ok = True
        return VGroup(g, txt(name, 34).move_to([x, y - .36 * w - .35, 0]))

    def rate_chart(self, o=(-5.6, -2.7), w=7.2, h=4.9, hs=(400,), colors=(BELT,), draw=True):
        """The rate of the node against the inclination."""
        ax, P = self.chart(o, w, h, (0, 180), (-10, 10), None, "node (degrees per day)", 32)
        ax.add(*[VGroup(Line(P(x, 0) + .08 * DOWN, P(x, 0) + .08 * UP, color=GREY_B, stroke_width=4), txt(f"{x}°", 30, GREY_B).move_to(P(x, 0) + ([.05, .32, 0] if x < 90 else [.12, -.34, 0]))) for x in (45, 90, 135, 180)],
               *[txt(s, 30, GREY_B).move_to(P(0, y) + .38 * LEFT) for y, s in ((8, "+8"), (-8, "−8"))])
        x = np.linspace(1, 179, 90)
        return ax, P, [self.curve(P, x, [node_rate(k, q) for q in x], c, 7) for k, c in zip(hs, colors)]

    def flat_map(self, shift=.0, turns=1.0, y=-.1, x0=-5.8, k=1.0, amp=1.7, flip=False, belt=True):
        """The path of a satellite over the equator, unrolled. The crossings with the belt come a little too early (enlarged)."""
        L = 11.6
        q = np.linspace(0, TAU * turns, 500)
        s = -1 if flip else 1

        def line(c, sh, w):
            xs = q * (1 - sh) / (TAU * turns) * L
            P = [[s * (x0 + x), y + amp * np.sin(a), 0] for x, a in zip(xs, q)]
            return VMobject(color=c, stroke_width=w).set_points_as_corners(P)
        return line(GREY_B, 0, 5), line(BELT, shift, 8)

    def dayside(self, o=(-2.6, -.3), R=1.35, sun=0.0, node=None, face=.15, size=1.75, times=True, land=True, turn=1.0):
        """The Earth from above the North Pole with day and night, and the orbit seen almost from its edge."""
        o = np.array([o[0], o[1], 0.0])
        g = VGroup(self.globe(o, R, TOP, turn, land=land))
        q = np.linspace(sun + PI / 2, sun + 3 * PI / 2, 40)
        n = Polygon(*[o + R * np.array([np.cos(x), np.sin(x), 0]) for x in q], color=BLACK, fill_color=BLACK, fill_opacity=.6, stroke_width=0)
        n.audit_ok = True
        g.add(n)
        for k in (-1, 0, 1):
            d = np.array([np.cos(sun), np.sin(sun), 0])
            m = np.array([-d[1], d[0], 0])
            a = o + (R + 1.6) * d + .5 * k * m
            g.add(arrow2(a, a - .8 * d, SUNC, 6, .2))
        if node is not None:
            e, f = np.array([np.cos(node), np.sin(node), 0]), np.array([-np.sin(node), np.cos(node), 0])
            P = lambda x: o + size * R * (np.cos(x) * e - face * np.sin(x) * f)
            hide = np.arccos(1 / size)                                        # below the equator, the Earth covers the orbit
            path = VMobject(color=VC, stroke_width=6).set_points_as_corners([P(x) for x in np.linspace(-hide, PI + hide, 120)])
            path.audit_ok = True                                              # the hours cover the line where they meet
            g.add(path)
            g.add(Dot(o + size * R * e, radius=.14, color=VEC))
        if times:
            for a, s in ((0, "12"), (90, "18"), (180, "0"), (-90, "6")):
                q = o + (R + .32) * np.array([np.cos(a * D + sun), np.sin(a * D + sun), 0])
                g.add(Circle(.24, stroke_width=0, fill_color="#0b1a2e", fill_opacity=1).move_to(q), txt(s, 34, GREY_A).move_to(q))  # readable on the orbit
        return g

    def year(self, follow, o=(-2.6, -.2), R=2.15, f=1.0, n=4):
        """The way of the Earth around the Sun with the orbit of a satellite as a line."""
        o = np.array([o[0], o[1], 0.0])
        g = VGroup(Circle(R, color=GREY_D, stroke_width=4).move_to(o), Circle(.35, color=SUNC, fill_color=SUNC, fill_opacity=1).move_to(o))
        for k in range(n):
            a = TAU * k / n
            if a > f * TAU + 1e-6:
                break
            c = o + R * np.array([np.cos(a), np.sin(a), 0])
            d = (2.2 + (a if follow else 0))
            u = np.array([np.cos(d), np.sin(d), 0])
            g.add(Line(c - .62 * u, c + .62 * u, color=VC, stroke_width=8), Circle(.27, color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(c), Dot(c + .62 * u, radius=.1, color=VEC))
        return g

    def long_orbit(self, w, o=(-3.2, .2), k=8.6e-5, earth=True, color=VC):
        """The Molniya ellipse in its own plane. w: argument of perigee (degrees), the equator is horizontal."""
        on = On(MOL, o, k, w * D)
        g = VGroup(on.path(color, 6))
        if earth:
            g.add(self.globe(on.o, RE * k, View(20, 0)))
        return on, g

    def ecc_map(self, o=(-3.1, -1.9), s=1250.0):
        """The map of e cos(w) and e sin(w)."""
        o = np.array([o[0], o[1], 0.0])
        g = VGroup(arrow2(o + [-2.6, 0, 0], o + [2.7, 0, 0], GREY_B, 5), arrow2(o + [0, -.6, 0], o + [0, 4.1, 0], GREY_B, 5),
                   tex(r"e\cos\omega", size=46, color=GREY_A).move_to(o + [2.4, -.42, 0]), tex(r"e\sin\omega", size=46, color=GREY_A).move_to(o + [-1.0, 3.9, 0]))
        c = o + [0, s * J3 / 2 / J2 * RE / (RE + 800) * np.sin(98.6 * D) * 1.6, 0]
        return o, c, g

    def node_chart(self, x1, y0, y1, o=(-5.6, -2.5), w=7.4, h=4.2, xname="turns"):
        return self.chart(o, w, h, (0, x1), (y0, y1), xname, "node (degrees)")

    def tick(self, at, color=GREEN):
        return VMobject(color=color, stroke_width=9).set_points_as_corners([[-.22, 0, 0], [-.05, -.2, 0], [.28, .25, 0]]).shift(np.array([at[0], at[1], 0.0]))

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([HD("your home town")], rt=.4)
        for cue, x, s, k in (("One from January", -4.4, "January", 2.2), ("one from March", 0, "March", 1.3), ("one from July", 4.4, "July", .8)):
            t.at(cue, FadeIn(self.photo(x, .3, s, long=k)), rt=.6)
        t.at("at half past ten in the morning", FadeIn(T("always at 10:30", 0, -2.5, 50, VEC)))

    def p_open_2(self, t):
        self.show([FadeIn(self.photo(-4.2, .2, "10:30", long=1.3)), FadeIn(self.photo(0, .2, "10:30"))], rt=.6)
        t.at("on the same side in each", FadeIn(T("same side: easy to compare", -2.1, -2.3, 38, GREEN)))
        t.at("at the same local time", FadeIn(self.photo(4.4, .2, "17:00", long=2.6, side=1)), FadeIn(T("the other side", 4.4, -2.3, 38, RED)))

    def p_open_3(self, t):
        self.show([FadeIn(self.year(False, f=0))], rt=.6)
        t.at("stands still among the stars", FadeIn(T("the plane stands still", 3.7, 1.3, 40, VC)))
        t.at("After three months", FadeIn(self.year(False, f=.25)), FadeIn(T("3 months later:", 3.7, .1, 40)), FadeIn(T("the Sun is elsewhere", 3.7, -.6, 40, SUNC)))
        t.at("So how can the satellite", FadeIn(T("Still in the morning?", 3.7, -1.9, 44, VEC)))

    def p_open_4(self, t):
        self.show([FadeIn(self.year(False))], rt=.5)
        t.at("The plane has to turn", FadeOut(self.mobjects[-1]), FadeIn(self.year(True)), FadeIn(T("the plane must turn", 3.7, 1.0, 42, VC)), rt=1.2)
        t.at("once around in a year", FadeIn(T("once per year", 3.7, .1, 42, VEC)))
        t.at("no satellite has enough fuel", FadeIn(T("not with an engine", 3.7, -1.2, 40, RED)))

    def p_open_5(self, t):
        v = View(20, 22).at((-3.3, -.35), 1.65)
        self.show([HD("somebody turns orbits for free")], rt=.4)
        t.at("It's the belt of the Earth", FadeIn(self.ringed(v)), FadeIn(T("the belt", 3.5, .8, 50, BELT)))
        t.at("choose the right orbit", FadeIn(T("you: the right orbit", 3.5, -.4, 42)))
        t.at("the belt does the rest", FadeIn(T("the belt: the rest", 3.5, -1.2, 42, BELT)))

    def p_open_6(self, t):
        self.show([HD("from Module 3")], rt=.5)
        rows = (("The inclination says", "i", "how much the plane is tilted", C3), ("The node says", r"\Omega", "where it crosses, going north", VEC), ("the argument of perigee says", r"\omega", "where the lowest point is", RED))
        for k, (cue, s, w, c) in enumerate(rows):
            y = 1.1 - 1.25 * k
            t.at(cue, FadeIn(VGroup(tex(s, size=76, color=c).move_to([-4.6, y, 0]), txt(w, 42).move_to([-3.4, y, 0], aligned_edge=LEFT))))

    def p_open_7(self, t):
        self.show([HD("from the last lecture")], rt=.4)
        t.at("you need the belt", FadeIn(self.fat((-3.8, -.4), 1.3)))
        t.at("pulls the satellite towards the equator", FadeIn(T("pull to the equator", 2.8, 1.0, 42, BELT)))
        t.at("The energy with the belt", FadeIn(T("constant: energy with the belt", 2.8, -.2, 38)))
        t.at("so does the z part", FadeIn(tex(r"\text{constant:}\ \ h_z", size=56, color=C3).move_to([2.8, -1.2, 0])))

    def p_open_8(self, t):
        self.goals(t, ["say which elements drift, and which only wobble", "choose an orbit that follows the Sun", "measure a slow drift in a wobbling curve"],
                   ["Say which elements", "Choose an orbit", "And measure"], "after this lecture, you can", 38)

    # ============================================================ 1 an orbit that changes all the time
    def size_chart(self, x1=3):
        ax, P = self.chart((-5.6, -2.4), 7.6, 4.2, (0, x1), (6762, 6781), "turns", "size a (km)")
        m = FT <= x1
        return ax, P, self.curve(P, FT[m], FA[m], VC, 7)

    def p_kiss_1(self, t):
        ax, P, c = self.size_chart()
        self.show([FadeIn(ax)], rt=.5)
        t.at("The size of the orbit", Create(c), rt=2)
        t.at("what's the size of this orbit", FadeIn(txt("a = ?", 72, VEC).move_to([4.4, .6, 0])))
        t.at("into your report", FadeIn(T("Which number?", 4.4, -.6, 42)))

    def p_kiss_2(self, t):
        g, ar = self.flow([("position", "velocity"), ("six", "elements"), ("one", "ellipse")], .2, [WHITE, VEC, VC], 3.1, 38)
        self.show([HD("at one moment")], rt=.4)
        t.at("a position and a velocity", FadeIn(g[0]))
        t.at("From these six numbers", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("always compute an ellipse", FadeIn(ar[1]), FadeIn(g[2]))

    def kissing(self):
        """The real path (a slowly changing spiral, enlarged) and the ellipse that fits at one place."""
        o = np.array([-3.0, -.2, 0])
        q = np.linspace(-.3, 1.75 * PI, 300)
        r = lambda x: 1.75 + .16 * x
        path = VMobject(color=BELT, stroke_width=7).set_points_as_corners([o + r(x) * np.array([np.cos(x), .92 * np.sin(x), 0]) for x in q])

        def fit(x):
            """A circle that has the same point and the same direction there."""
            p = o + r(x) * np.array([np.cos(x), .92 * np.sin(x), 0])
            e = 1e-4
            f = lambda y: r(y) * np.array([np.cos(y), .92 * np.sin(y), 0])
            d1, d2 = (f(x + e) - f(x - e)) / 2 / e, (f(x + e) - 2 * f(x) + f(x - e)) / e ** 2
            k = (d1[0] * d2[1] - d1[1] * d2[0]) / np.linalg.norm(d1) ** 3
            u = d1 / np.linalg.norm(d1)
            c = p + np.array([-u[1], u[0], 0]) / k
            return VGroup(Circle(1 / k, color=VC, stroke_width=5).move_to(c), Dot(p, radius=.13, color=WHITE)), p, u
        return o, path, fit

    def p_kiss_3(self, t):
        o, path, fit = self.kissing()
        g, p, u = fit(.75)
        g2, p2, u2 = fit(1.75)
        self.show([FadeIn(self.globe(o, .6, land=True)), FadeIn(path)], rt=.6)
        t.at("the satellite would follow", FadeIn(g), FadeIn(T("if the belt vanished now", 3.8, 1.4, 36, VC)))
        a = arrow2(p, p + 1.1 * u, RED, 8)
        t.at("the same position and the same velocity", FadeIn(a), FadeIn(T("same place, same velocity", 3.7, .5, 32, RED)))
        t.at("another ellipse fits", g.animate.set_opacity(0).set_stroke(opacity=.35), FadeOut(a), FadeIn(g2), FadeIn(T("later: another ellipse", 3.8, -.8, 38)))

    def p_kiss_4(self, t):
        o, path, fit = self.kissing()
        g, p, u = fit(1.1)
        self.show([FadeIn(self.globe(o, .6, land=True)), FadeIn(path), FadeIn(g)], rt=.5)
        t.at("the osculating orbit", FadeIn(T("osculating orbit", 3.8, 1.2, 48, VC)))
        t.at("it means to kiss", FadeIn(T("Latin: to kiss", 3.8, .2, 42, VEC)))
        t.at("in one point", Flash(p, color=VEC, line_length=.3, flash_radius=.3))

    def p_kiss_5(self, t):
        ax, P, c = self.size_chart()
        self.show([FadeIn(ax)], rt=.5)
        t.at("like that of the space station", FadeIn(T("400 km, 51.6°", 4.4, 1.6, 40)))
        t.at("Over three turns", Create(c), rt=2.2)
        t.at("by twelve kilometres", FadeIn(self.span(P(3.05, FA[THREE].min()), P(3.05, FA[THREE].max()), VEC)), FadeIn(T("12 km", 3.6, P(0, FA[THREE].mean())[1], 48, VEC)))

    def p_kiss_6(self, t):
        ax, P = self.chart((-5.6, -2.5), 4.9, 3.6, (0, 3), (51.53, 51.63), "turns", "inclination")
        bx, Q = self.chart((.9, -2.5), 4.9, 3.6, (0, 3), (-1.1, .1), None, "node (degrees)")
        self.show([FadeIn(ax)], rt=.4)
        t.at("The inclination wobbles", Create(self.curve(P, FT[THREE], FI[THREE], C3, 6)), rt=1.4)
        t.at("four hundredths of a degree", FadeIn(T("0.04°: it comes back", -3.2, 2.1, 36, C3)))
        t.at("look at the node", FadeIn(bx), Create(self.curve(Q, FT[THREE], FO[THREE], VEC, 6)), rt=1.8)
        t.at("almost one degree lower", FadeIn(T("−1°: it runs away", 3.4, 2.1, 36, VEC)))

    def p_kiss_7(self, t):
        self.show([HD("which one is dangerous?")], rt=.4)
        t.at("twelve kilometres", FadeIn(self.card(["size", Text("± 6 km", font_size=60, color=VC)], (-3.3, .2, 0), 4.4, 40, VC)))
        t.at("a fraction of a degree", FadeIn(self.card(["node", Text("−0.3° per turn", font_size=52, color=VEC)], (3.3, .2, 0), 4.4, 40, VEC)))

    def p_kiss_8(self, t):
        ax, P = self.chart((-5.6, -2.5), 7.2, 4.2, (0, 30), (-165, 12), None, "node (degrees)")
        self.show([FadeIn(ax)], rt=.4)
        t.at("The size always comes back", FadeIn(T("size: comes back", 4.4, 1.5, 38, VC)))
        t.at("But the crossing point", Create(Line(P(0, 0), P(30, 30 * RATE4), color=VEC, stroke_width=8)), FadeIn(T("node: never", 4.4, .8, 38, VEC)), rt=1.6)
        t.at("In one month", FadeIn(T("one month", P(24, 0)[0], P(0, 0)[1] + .3, 32, GREY_A)), FadeIn(T("150°", 4.4, -1.2, 64, RED)))

    def p_kiss_9(self, t):
        self.show([], rt=.2)
        t.at("the osculating elements", FadeIn(T("osculating: fits right now", 0, 1.5, 48, VC)))
        t.at("but they wobble", FadeIn(T("exact, but it wobbles", 0, .5, 42, GREY_A)))
        t.at("the part that doesn't come back", FadeIn(T("for the future: what doesn't come back", 0, -1.2, 44, VEC)))

    # ============================================================ 2 wobble and drift
    def three_kinds(self, parts, o=(-5.6, -2.5), w=11.2, h=4.4):
        ax, P = self.chart(o, w, h, (0, 1), (0, 1), "time", None)
        x = np.linspace(0, .97, 700)
        f = .12 + .5 * x * (0 in parts) + .13 * np.sin(TAU * 1.6 * x) * (1 in parts) + .05 * np.sin(TAU * 26 * x) * (2 in parts) + (.25 if 0 not in parts else 0)
        return ax, P, x, f

    def p_kinds_1(self, t):
        self.show([HD("your own weight")], rt=.4)
        ax, P, x, f = self.three_kinds((0, 1, 2))
        t.at("Think of your own weight", FadeIn(ax), rt=.4)
        t.at("During the day", Create(self.curve(P, x[:120], f[:120], BELT, 6)), rt=1.4)
        t.at("Over the year", Create(self.curve(P, x[119:], f[119:], BELT, 6)), rt=2)
        t.at("there's a trend", Create(DashedLine(P(0, .12), P(.97, .12 + .485), color=VEC, stroke_width=6)), rt=1.2)

    def kind(self, t, k, name, cue, sub, cue2):
        ax, P, x, f = self.three_kinds((0, 1, 2))
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, f, GREY_D, 4))], rt=.5)
        g = (.12 + .5 * x + .13 * np.sin(TAU * 1.6 * x) + .05 * np.sin(TAU * 26 * x), .12 + .5 * x + .13 * np.sin(TAU * 1.6 * x), .12 + .5 * x)[k]
        c = (BELT, POINT, VEC)[k]
        t.at(cue, Create(self.curve(P, x, g, c, 7)), FadeIn(txt(name, 48, c).move_to([-2.9, 2.0, 0])), rt=1.6)
        t.at(cue2, FadeIn(txt(sub, 38).move_to([-2.9, 1.2, 0])))

    def p_kinds_2(self, t):
        self.kind(t, 0, "short periodic", "The first one is fast", "within one turn", "within one turn")

    def p_kinds_3(self, t):
        self.kind(t, 1, "long periodic", "The second one is slow", "weeks or months", "Often a few weeks")

    def p_kinds_4(self, t):
        self.kind(t, 2, "secular", "the third one doesn't come back", "never comes back", "It grows and grows")

    def p_kinds_5(self, t):
        ax, P, x, f = self.three_kinds((0, 1, 2))
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, f, BELT, 5))], rt=.5)
        t.at("which one do you want to see", FadeIn(T("Which part do you want to see?", -.6, 2.1, 44, VEC)))

    def p_kinds_6(self, t):
        ax, P, x, f = self.three_kinds((0, 1, 2))
        self.show([FadeIn(ax), FadeIn(self.curve(P, x, f, GREY_D, 5))], rt=.5)
        t.at("take an average", FadeIn(txt("average over whole turns", 40).move_to([-2.0, 2.1, 0])))
        t.at("the mean elements", Create(self.curve(P, x, .12 + .5 * x + .13 * np.sin(TAU * 1.6 * x), VEC, 8)), FadeIn(txt("mean elements", 46, VEC).move_to([-2.0, 1.3, 0])), rt=1.8)

    def p_kinds_7(self, t):
        self.show([HD("a trap: more than one average")], rt=.4)
        t.at("One theory takes it like this", FadeIn(self.card(["theory A", "its mean elements"], (-3.4, .5, 0), 4.6, 40, BELT)))
        t.at("another one like that", FadeIn(self.card(["theory B", "its mean elements"], (3.4, .5, 0), 4.6, 40, POINT)), FadeIn(tex(r"\neq", size=90, color=RED).move_to([0, .5, 0])))
        t.at("use the theory that they belong to", FadeIn(T("elements and theory belong together", 0, -1.8, 46, VEC)))

    def p_kinds_8(self, t):
        self.show([HD("never mix the two")], rt=.4)
        t.at("the osculating size at one moment", FadeIn(T("osculating", -3.4, .8, 50, VC)))
        t.at("as if it were the mean size", FadeIn(tex(r"\neq", size=90, color=RED).move_to([0, .8, 0])), FadeIn(T("mean", 3.4, .8, 50, VEC)))
        t.at("by several kilometres", FadeIn(T("size wrong by several km", 0, -.8, 44, RED)))
        t.at("day after day", FadeIn(T("place: worse every day", 0, -1.8, 44, RED)))

    def p_kinds_9(self, t):
        self.show([HD("quick check")], rt=.4)
        t.at("The inclination changes", FadeIn(T("inclination: changes, comes back", 0, .8, 44, C3)))
        t.at("The node moves west", FadeIn(T("node: moves west each day", 0, -.2, 44, VEC)))
        t.at("Which one is secular", FadeIn(T("Which one is secular?", 0, -1.7, 48)))

    def p_kinds_10(self, t):
        self.show([HD("quick check"), FadeIn(T("node: secular", 0, .8, 50, VEC))], rt=.4)
        t.at("The inclination is short periodic", FadeIn(T("inclination: short periodic", 0, -.4, 44, C3)))

    def p_kinds_11(self, t):
        self.show([], rt=.2)
        t.at("fast wobble", FadeIn(T("fast wobble", -4.3, 1.6, 44, BELT)))
        t.at("slow wobble", FadeIn(T("slow wobble", 0, 1.6, 44, POINT)))
        t.at("and drift", FadeIn(T("drift", 4.3, 1.6, 44, VEC)))
        t.at("show all three", FadeIn(T("osculating elements: all three", 0, 0, 44)))
        t.at("The mean elements", FadeIn(T("mean elements: the smooth part", 0, -1.2, 44, VEC)))

    # ============================================================ 3 why the plane turns
    def p_node_1(self, t):
        self.show([FadeIn(self.plane_pic(.4, h=False))], rt=.5)
        t.at("pulls the satellite down", FadeIn(T("pull to the equator", 3.7, 1.1, 42, BELT)))
        t.at("simply tip over", FadeIn(T("Why doesn't the plane", 3.6, -.3, 38, VEC)), FadeIn(T("tip over?", 3.7, -.95, 40, VEC)))

    def equator(self, y=-.1, up=True):
        return VGroup(Line([-6.4, y, 0], [6.4, y, 0], color=POINT, stroke_width=5), txt("equator", 32, POINT).move_to([5.6, y + (.32 if up else -.32), 0]))

    def p_node_2(self, t):
        a, b = self.flat_map(.09, 1.0)
        self.show([FadeIn(self.equator())], rt=.4)
        half = lambda m: VMobject(color=m.get_color(), stroke_width=m.get_stroke_width()).set_points_as_corners(m.get_anchors()[: len(m.get_anchors()) // 2])
        t.at("flies north", Create(half(a)), rt=1.4)
        t.at("the belt pulls it to the south", FadeIn(VGroup(*[arrow2([x, y, 0], [x, y - .75, 0], BELT, 8) for x, y in ((-4.6, 1.2), (-3.3, 1.45), (-2.0, 1.1))])), FadeIn(T("the belt pulls", -3.2, 2.35, 36, BELT)))
        t.at("bent a little bit more", Create(half(b)), rt=1.4)

    def p_node_3(self, t):
        a, b = self.flat_map(.09, 1.0)
        self.show([FadeIn(self.equator()), FadeIn(a), FadeIn(T("not to scale", -5.2, -2.7, 32, GREY_B))], rt=.5)
        self.play(Create(b), run_time=2.2)
        x1, x0 = -5.8 + 11.6 * .91 / 2, -5.8 + 5.8
        t.at("doesn't quite reach the point", FadeIn(Dot([x1, -.1, 0], radius=.13, color=BELT)), FadeIn(Dot([x0, -.1, 0], radius=.13, color=GREY_B)), FadeIn(T("too early", x1 - 1.3, -.75, 38, BELT)))
        t.at("on the southern half", FadeIn(VGroup(*[arrow2([x, y, 0], [x, y + .7, 0], BELT, 8) for x, y in ((1.2, -1.2), (2.3, -1.4), (3.4, -1.15))])))
        t.at("again it arrives too early", FadeIn(Dot([-5.8 + 11.6 * .91, -.1, 0], radius=.13, color=BELT)))

    def p_node_4(self, t):
        a, b = self.flat_map(.12, 3.0, amp=1.3)
        self.show([FadeIn(self.equator()), FadeIn(b)], rt=.6)
        t.at("slides back", FadeIn(a), FadeIn(VGroup(*[arrow2([x0, -.1, 0], [x1, -.1, 0], RED, 9) for x0, x1 in ((2.0 - .06, 2.0 - .99),)])))
        t.at("flies to the east", FadeIn(arrow2([-2.0, 2.1, 0], [2.0, 2.1, 0], VC, 8)), FadeIn(T("flight: east", 4.0, 2.1, 38, VC)))
        t.at("slide to the west", FadeIn(arrow2([2.0, -2.3, 0], [-2.0, -2.3, 0], RED, 8)), FadeIn(T("crossings: west", 4.4, -2.3, 38, RED)))

    def p_node_5(self, t):
        self.show([HD("the space station, one turn")], rt=.4)
        t.at("one third of a degree", FadeIn(T("0.32° to the west", 0, 1.1, 56, VEC)))
        t.at("thirty six kilometres", FadeIn(T("36 km on the equator", 0, .1, 50)))
        x = [-4.8 + 1.6 * k for k in range(7)]
        g = VGroup(*[arrow2([b, -1.5, 0], [a, -1.5, 0], RED, 8) for a, b in zip(x, x[1:])])
        t.at("on the next turn", LaggedStart(*[FadeIn(m) for m in g[::-1]], lag_ratio=.3), FadeIn(T("36 km + 36 km + 36 km + ...", 0, -2.3, 40, RED)), rt=2)

    def p_node_6(self, t):
        o = np.array([-3.3, -.2, 0])
        a = 52 * D
        u = np.array([np.cos(a), np.sin(a), 0])
        n = np.array([-u[1], u[0], 0])
        self.show([FadeIn(self.fat(o, .95)), FadeIn(Line(o - 2.5 * u, o + 2.5 * u, color=VC, stroke_width=7)), FadeIn(arrow2(o, o + 2.3 * n, HC, 9)), FadeIn(tex(r"\mathbf h", size=60, color=HC).move_to(o + 2.55 * n + [.1, .1, 0]))], rt=.6)
        t.at("down on one side", FadeIn(arrow2(o + 2.4 * u, o + 2.4 * u + [0, -1.2, 0], BELT, 9)), FadeIn(arrow2(o - 2.4 * u, o - 2.4 * u + [0, 1.2, 0], BELT, 9)))
        t.at("That's a torque", FadeIn(T("a torque", 3.5, 1.0, 48, BELT)))
        t.at("h is an angular momentum", FadeIn(T("h: angular momentum", 3.5, 0, 40, HC)))
        t.at("something that spins", FadeIn(T("like something that spins", 3.5, -1.0, 38)))

    def topp(self, a, o=(-3.6, -2.2), k=1.0):
        """A spinning top that leans; a: the angle of its axis around the vertical."""
        v = View(-90, 15).at(o, 1.0)
        n = unit(np.array([.5 * np.cos(a), .5 * np.sin(a), 1.0]))
        e = unit(np.cross(n, [0, 1.0, .1]))
        f = np.cross(n, e)
        ring = lambda s, r: [v.p(k * (s * n + r * (np.cos(q) * e + np.sin(q) * f))) for q in np.linspace(0, TAU, 60)]
        rim, foot = ring(1.5, 1.1), v.p(0 * n)
        side = [np.arctan2(*(p - foot)[1::-1]) for p in rim]
        cone = Polygon(foot, rim[int(np.argmin(side))], rim[int(np.argmax(side))], color=BELT, fill_color=BELT, fill_opacity=.8, stroke_width=3)
        g = VGroup(cone, Polygon(*ring(1.5, 1.1), color=BELT, fill_color="#8a5a24", fill_opacity=1, stroke_width=4),
                   Line(v.p(k * 1.5 * n), v.p(k * 2.3 * n), color=GREY_A, stroke_width=9), arrow2(v.p(k * 2.3 * n), v.p(k * 3.6 * n), HC, 9))
        g.audit_ok = True
        tip = [v.p(k * 3.6 / np.sqrt(1.25) * np.array([.5 * np.cos(q), .5 * np.sin(q), 1.0])) for q in np.linspace(0, TAU, 80)]
        return g, VMobject(color=GREY_B, stroke_width=4).set_points_as_corners(tip)

    def p_node_7(self, t):
        a = ValueTracker(-.6)
        g = always_redraw(lambda: self.topp(a.get_value())[0])
        self.show([FadeIn(g), FadeIn(self.topp(0)[1])], rt=.5)
        self.add(g)
        t.at("like a spinning top", FadeIn(T("like a spinning top", 3.5, 1.3, 44, BELT)), a.animate(rate_func=linear).set_value(1.2), rt=2)
        t.at("the top doesn't fall", FadeIn(T("it doesn't fall", 3.5, .4, 42)), a.animate(rate_func=linear).set_value(2.8), rt=1.8)
        t.at("around in a circle", a.animate(rate_func=linear).set_value(5.2), rt=2.2)
        t.at("keeps its tilt", FadeIn(T("same tilt, new direction", 3.5, -.8, 40, VEC)))
        self.stop(g)

    def p_node_8(self, t):
        a, b = self.flat_map(0, 1.5, amp=1.3, flip=True)
        a.set_color(VC)
        self.show([FadeIn(self.equator(up=False))], rt=.4)
        t.at("to the west", FadeIn(a), FadeIn(arrow2([2.0, 2.1, 0], [-2.0, 2.1, 0], VC, 8)), FadeIn(T("flight: west", 3.6, 2.1, 38, VC)))
        t.at("Which way does its node slide", FadeIn(T("Which way does the node slide?", 0, -2.4, 46, VEC)))

    def p_node_9(self, t):
        a, b = self.flat_map(.12, 3.0, amp=1.3, flip=True)
        self.show([FadeIn(self.equator(up=False)), FadeIn(b), FadeIn(arrow2([2.0, 2.1, 0], [-2.0, 2.1, 0], VC, 8)), FadeIn(T("flight: west", 3.6, 2.1, 38, VC))], rt=.5)
        t.at("against the direction of flight", FadeIn(T("always against the flight", -3.4, -2.3, 38)))
        t.at("slides to the east", FadeIn(arrow2([.4, -2.3, 0], [3.0, -2.3, 0], RED, 8)), FadeIn(T("node: east", 4.8, -2.3, 40, RED)))

    def p_node_10(self, t):
        self.show([FadeIn(self.plane_pic(.4, inc=PI / 2))], rt=.5)
        t.at("the orbit over the poles", FadeIn(T("i = 90°", 3.6, 1.2, 60, C3)))
        t.at("neither to the east", FadeIn(T("not east, not west", 3.6, .2, 42)))
        t.at("always inside the plane", FadeIn(T("pull inside the plane", 3.6, -.7, 40, BELT)))
        t.at("stands still", FadeIn(T("the plane stands still", 3.6, -1.6, 42, VEC)))

    def p_node_11(self, t):
        self.show([HD("the belt turns the plane")], rt=.4)
        for cue, y, a, b, c in (("To the west", 1.0, "satellite flies east", "node goes west", RED), ("To the east", -.1, "satellite flies west", "node goes east", GREEN), ("And not at all", -1.2, "over the poles", "node stands still", VEC)):
            t.at(cue, FadeIn(VGroup(txt(a, 42).move_to([-5.4, y, 0], aligned_edge=LEFT), txt(b, 42, c).move_to([1.4, y, 0], aligned_edge=LEFT))))

    # ============================================================ 4 how fast it turns
    def p_speed_1(self, t):
        self.show([HD("we want a number")], rt=.4)
        t.at("a computation with small steps", FadeIn(self.card(["small steps", Text("one orbit", font_size=48, color=BELT)], (-3.4, .3, 0), 4.6, 40)))
        t.at("a formula that works", FadeIn(self.card(["a formula", Text("all orbits", font_size=48, color=VEC)], (3.4, .3, 0), 4.6, 40, VEC)))

    def p_speed_2(self, t):
        ax, P = self.chart((-5.6, -2.3), 7.4, 4.0, (0, 2), (-1.4, 1.1), None, "potential of the belt")
        x = np.linspace(0, 2, 200)
        y = (1 - 3 * (np.sin(ISS_I * D) * np.sin(TAU * x)) ** 2) * .9
        self.show([FadeIn(ax), FadeIn(txt("two turns", 32, GREY_B).move_to([1.0, -2.0, 0]))], rt=.5)
        t.at("changes along the orbit", Create(self.curve(P, x, y, BELT, 7)), rt=1.8)
        t.at("over one whole turn", Create(Line(P(0, y.mean()), P(2, y.mean()), color=VEC, stroke_width=8)), FadeIn(T("the average", 4.4, P(0, y.mean())[1], 42, VEC)), rt=1.2)

    def average_formula(self, y=1.3, size=66):
        return MathTex(r"\bar R = \frac{\mu J_2 R^2}{4\,a^3\,(1-e^2)^{3/2}}\,\left(2 - 3\sin^2 i\right)", font_size=size).move_to([0, y, 0])

    def p_speed_3(self, t):
        self.show([FadeIn(self.average_formula())], rt=.5)
        for cue, x, s, c in (("the size a", -4.0, "a", GREEN), ("the shape e", -2.8, "e", GREEN), ("the inclination i", -1.6, "i", GREEN)):
            t.at(cue, FadeIn(VGroup(tex(s, size=70, color=c).move_to([x, -.7, 0]), self.tick((x, -1.6)))), rt=.6)
        for cue, x, s in (("The node isn't in it", 1.4, r"\Omega"), ("The place of the perigee", 2.8, r"\omega"), ("the time isn't in it", 4.2, "M")):
            t.at(cue, FadeIn(VGroup(tex(s, size=70, color=RED).move_to([x, -.7, 0]), txt("×", 60, RED).move_to([x, -1.6, 0]))), rt=.6)

    def p_speed_4(self, t):
        self.show([HD("the size")], rt=.4)
        t.at("equations by Lagrange", FadeIn(tex(r"\dot a = \frac{2}{n\,a}\,\frac{\partial \bar R}{\partial M}", size=72).move_to([0, .8, 0])))
        t.at("there's no time in it", FadeIn(tex(r"\frac{\partial \bar R}{\partial M} = 0", size=64, color=BELT).move_to([-3.0, -1.3, 0])))
        t.at("So the slope is zero", FadeIn(tex(r"\dot a = 0", size=72, color=VEC).move_to([3.0, -1.3, 0])))

    def p_speed_5(self, t):
        self.show([HD("on average")], rt=.4)
        t.at("the size, the shape and the tilt", FadeIn(tex(r"\dot a = 0\qquad \dot e = 0\qquad \dot\imath = 0", size=76, color=VEC).move_to([0, .6, 0])))
        t.at("can't bring your satellite down", FadeIn(T("the belt can't bring it down", 0, -1.2, 46, GREEN)))

    def p_speed_6(self, t):
        self.show([HD("the node"), FadeIn(self.average_formula(1.1, 50))], rt=.5)
        t.at("the slope with respect to the inclination", FadeIn(tex(r"\dot\Omega = \frac{1}{n\,a^2\sqrt{1-e^2}\,\sin i}\ \frac{\partial \bar R}{\partial i}", size=64, color=VEC).move_to([0, -.8, 0])))
        t.at("derivation D three", FadeIn(T("derivation D3: your turn", 0, -2.4, 44)))

    def p_speed_7(self, t):
        ax, P, c = self.rate_chart()
        self.show([FadeIn(ax)], rt=.6)
        t.at("you see the inclination", FadeIn(T("right: inclination", 4.3, 1.6, 36)))
        t.at("how fast the node turns", FadeIn(T("up: rate of the node", 4.3, .9, 36)))
        t.at("This curve is for a circle", Create(c[0]), FadeIn(T("circle, 400 km", 4.3, -.2, 40, BELT)), rt=1.8)

    def p_speed_8(self, t):
        ax, P, c = self.rate_chart()
        self.show([FadeIn(ax), FadeIn(c[0])], rt=.5)
        t.at("Where does the node turn fastest", FadeIn(T("Where fastest?", 4.3, .9, 44, VEC)))
        t.at("where is it zero", FadeIn(T("Where zero?", 4.3, -.2, 44, VEC)))

    def p_speed_9(self, t):
        ax, P, c = self.rate_chart()
        self.show([FadeIn(ax), FadeIn(c[0])], rt=.5)
        t.at("almost flat", FadeIn(Dot(P(1, node_rate(400, 1)), radius=.14, color=VEC)), FadeIn(T("8° a day, west", 4.35, 1.4, 38, VEC)))
        t.at("at ninety degrees it's zero", FadeIn(Dot(P(90, 0), radius=.14, color=WHITE)), FadeIn(T("90°: zero", 4.35, .5, 38)))
        t.at("the node goes east", FadeIn(T("over 90°: east", 4.35, -.4, 38, GREEN)))

    def p_speed_10(self, t):
        ax, P, c = self.rate_chart()
        p = P(ISS_I, RATE4)
        self.show([FadeIn(ax), FadeIn(c[0])], rt=.5)
        t.at("fifty one point six", FadeIn(DashedLine(P(ISS_I, 0), p, color=VEC, stroke_width=5)), FadeIn(T("51.6°", 4.3, 1.4, 48, VEC)))
        t.at("five degrees per day", FadeIn(Dot(p, radius=.14, color=VEC)), FadeIn(T("5° per day, west", 4.3, .4, 40)))
        t.at("in about seventy days", FadeIn(T("once around:", 4.3, -.8, 38)), FadeIn(T("about 70 days", 4.3, -1.5, 44, VEC)))

    def p_speed_11(self, t):
        ax, P, c = self.rate_chart(hs=(400, 1200), colors=(BELT, POINT))
        self.show([FadeIn(ax), FadeIn(c[0]), FadeIn(T("400 km", 4.3, .9, 42, BELT))], rt=.5)
        t.at("they become flatter", Create(c[1]), FadeIn(T("1200 km", 4.3, .1, 42, POINT)), rt=1.6)
        t.at("five and a half degrees", FadeIn(Dot(P(1, node_rate(1200, 1)), radius=.13, color=POINT)), FadeIn(T("at most 5.5° a day", 4.4, -1.0, 34, POINT)))

    def p_speed_12(self, t):
        self.show([HD("on average, the belt")], rt=.4)
        t.at("leaves size, shape and tilt alone", FadeIn(T("doesn't touch: size, shape, tilt", 0, 1.0, 44, GREY_A)))
        t.at("It turns the node", FadeIn(T("turns: the node", 0, 0, 50, VEC)))
        t.at("the height and on the inclination", FadeIn(T("how fast: height and inclination", 0, -1.2, 44, BELT)))

    # ============================================================ 5 what the Sun needs
    def p_sun_1(self, t):
        self.show([FadeIn(self.photo(-3.6, .1, "10:30", 4.4))], rt=.5)
        t.at("the same local time each day", FadeIn(T("the same local time", 3.2, .8, 46, VEC)))
        t.at("what local time means", FadeIn(T("What is local time", 3.2, -.5, 42)), FadeIn(T("for an orbit?", 3.2, -1.2, 42)))

    def p_sun_2(self, t):
        o = np.array([-2.6, -.3, 0])
        self.show([FadeIn(self.dayside(times=False))], rt=.6)
        P = lambda a, s: txt(s, 38, VEC).move_to(o + 1.72 * np.array([np.cos(a), np.sin(a), 0]))
        t.at("it's noon", FadeIn(P(0, "12")), FadeIn(T("12: noon", 4.4, 1.3, 40)))
        t.at("it's midnight", FadeIn(P(PI, "0")), FadeIn(T("0: midnight", 4.4, .5, 40)))
        t.at("six in the morning", FadeIn(P(-PI / 2, "6")), FadeIn(T("6: morning", 4.4, -1.4, 40)))
        t.at("six in the evening", FadeIn(P(PI / 2, "18")), FadeIn(T("18: evening", 4.4, -2.2, 40)))

    def p_sun_3(self, t):
        self.show([FadeIn(self.dayside())], rt=.5)
        t.at("an angle to the Sun", FadeIn(T("local time =", 4.4, 1.9, 38)), FadeIn(T("angle to the Sun", 4.4, 1.3, 38, SUNC)))
        t.at("draw the orbit in", FadeIn(self.dayside(node=MOR, times=False)), FadeIn(T("the orbit", 4.4, -1.4, 38, VC)))
        t.at("the ascending node", FadeIn(T("ascending node", 4.4, -2.1, 38, VEC)))

    def p_sun_4(self, t):
        o = np.array([-2.6, -.3, 0])
        self.show([FadeIn(self.dayside(node=MOR))], rt=.5)
        t.at("sixty degrees before noon", FadeIn(VGroup(Line(o, o + [1.35, 0, 0], color=SUNC, stroke_width=5), Line(o, pol(o, 1.75 * 1.35, MOR), color=SUNC, stroke_width=5), Arc(.75, MOR, -MOR, color=SUNC, stroke_width=8).shift(o))), FadeIn(T("60° before noon", 4.6, 1.9, 38, SUNC)))
        t.at("eight o'clock in the morning", FadeIn(T("08:00", 4.6, -1.5, 60, VEC)))
        t.at("an eight o'clock orbit", FadeIn(T("an 8 o'clock orbit", 4.4, -2.3, 36)))

    def p_sun_5(self, t):
        self.show([FadeIn(self.dayside(node=MOR))], rt=.5)
        t.at("during the year", FadeIn(T("one year later?", 4.6, 1.9, 40)))
        t.at("stands still", FadeIn(T("the plane: still", 4.6, -1.8, 40, VC)))

    def p_sun_6(self, t):
        a = ValueTracker(0)
        o = (-3.3, -.2)
        g = always_redraw(lambda: self.dayside(o, 1.05, a.get_value(), MOR, turn=1.0))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("wander to the east", a.animate(rate_func=linear).set_value(.5), FadeIn(T("the Sun moves east", 3.9, 1.4, 40, SUNC)), rt=1.5)
        t.at("After three months", a.animate(rate_func=linear).set_value(PI / 2), FadeIn(T("3 months: 90°", 3.9, .5, 42)), rt=2.4)
        t.at("in the middle of the night", FadeIn(T("8:00 is now 2:00", 3.9, -.9, 44, RED)))
        self.stop(g)

    def p_sun_7(self, t):
        self.show([HD("how fast must the plane turn?")], rt=.4)
        t.at("Three hundred and sixty degrees", FadeIn(tex(r"\frac{360^\circ}{365.24\ \text{days}}", size=80).move_to([-3.2, .4, 0])))
        t.at("zero point nine eight five six", FadeIn(tex(r"= 0.9856^\circ\ \text{per day}", size=72, color=VEC).move_to([2.6, .4, 0])))
        t.at("A little less than one degree", FadeIn(T("to the east", 0, -1.6, 46, SUNC)))

    def p_sun_8(self, t):
        a = ValueTracker(0)
        o = (-3.3, -.2)
        g = always_redraw(lambda: self.dayside(o, 1.05, a.get_value(), MOR + a.get_value(), turn=1.0))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("its angle to the Sun stays the same", a.animate(rate_func=linear).set_value(PI / 2), FadeIn(T("always 08:00", 3.9, 1.0, 50, VEC)), rt=3)
        t.at("a Sun synchronous orbit", FadeIn(T("Sun-synchronous", 3.9, -.3, 44, SUNC)))
        self.stop(g)

    def p_sun_9(self, t):
        self.show([HD("two advantages")], rt=.4)
        t.at("good for cameras", FadeIn(self.photo(-3.8, .2, "similar light", 3.0)))
        t.at("On a six o'clock orbit", FadeIn(self.dayside((1.9, .1), .75, 0, -PI / 2, size=1.7, times=False, turn=1.0)), FadeIn(T("06:00 orbit", 1.9, -1.95, 38, VC)))
        t.at("solar panels can get light", FadeIn(T("almost always in the light", 3.0, -2.6, 38, SUNC)))

    def p_sun_10(self, t):
        self.show([HD("Sun-synchronous")], rt=.4)
        t.at("turns its node to the east", FadeIn(T("node: 0.9856° per day, east", 0, .7, 50, VEC)))
        t.at("at the same local time", FadeIn(T("the same local time, all year", 0, -.7, 46, SUNC)))

    # ============================================================ 6 choosing the orbit
    def p_design_1(self, t):
        ax, P, c = self.rate_chart()
        self.show([FadeIn(ax)], rt=.5)
        t.at("must go to the east", FadeIn(T("node: east", 4.3, 1.2, 46, GREEN)))
        t.at("More than ninety degrees", FadeIn(T("i > 90° ?", 4.3, 0, 50, VEC)))
        t.at("or less", FadeIn(T("i < 90° ?", 4.3, -1.0, 50, VEC)))

    def p_design_2(self, t):
        self.show([FadeIn(self.plane_pic(.4, inc=115 * D))], rt=.5)
        t.at("More than ninety", FadeIn(T("i > 90°", 3.6, 1.5, 60, VEC)), rt=.5)
        t.at("the satellite must fly west", FadeIn(T("satellite: west", 3.6, .4, 42)), FadeIn(T("node: east", 3.6, -.3, 42, GREEN)))
        t.at("We call that retrograde", FadeIn(T("retrograde", 3.6, -1.6, 50, VC)))

    def zoomed(self, hs, colors, lab=True):
        ax, P = self.chart((-5.4, -2.3), 7.0, 4.2, (90, 104), (0, 2.0), None, "node (degrees per day)", 32)
        ax.add(*[VGroup(Line(P(x, 0) + .08 * DOWN, P(x, 0) + .08 * UP, color=GREY_B, stroke_width=4), txt(f"{x}°", 30, GREY_B).move_to(P(x, 0) + .35 * DOWN)) for x in (90, 95, 100)])
        x = np.linspace(90, 103.5, 40)
        cs = [self.curve(P, x, [node_rate(h, q) for q in x], c, 7) for h, c in zip(hs, colors)]
        line = VGroup(DashedLine(P(90, SUNRATE), P(104, SUNRATE), color=SUNC, stroke_width=6), txt("0.9856", 34, SUNC).move_to(P(91.7, SUNRATE) + .3 * UP))
        return P, ax, cs, line

    def p_design_3(self, t):
        P, ax, cs, line = self.zoomed((400,), (BELT,))
        self.show([FadeIn(ax), FadeIn(cs[0]), FadeIn(T("400 km", 4.4, 1.6, 42, BELT))], rt=.5)
        t.at("draw a line at this height", FadeIn(line))
        i = sun_incl(400)
        t.at("where it cuts the curve", FadeIn(Dot(P(i, SUNRATE), radius=.15, color=VEC)), FadeIn(DashedLine(P(i, SUNRATE), P(i, 0), color=VEC, stroke_width=5)))
        t.at("about ninety seven", FadeIn(T("i = 97°", 4.4, 0, 60, VEC)))

    def p_design_4(self, t):
        a = ValueTracker(0)
        o = (-3.1, -.3)
        g = always_redraw(lambda: self.plane_pic(.4, h=False, o=o, R=1.25, inc=97 * D, earth=self.globe(o, 1.25, View(25, 18), a.get_value(), land=True)))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("almost over the poles", FadeIn(T("almost over the poles", 3.6, .9, 42, VC)))
        t.at("sees nearly the whole Earth", FadeIn(T("sees nearly everything", 3.5, -.2, 38, VEC)), rt=.6)
        t.at("the ground turns below it", a.animate(rate_func=linear).set_value(1.6), rt=2)
        self.stop(g)

    def p_design_5(self, t):
        P, ax, cs, line = self.zoomed((400, 1200), (BELT, POINT))
        self.show([FadeIn(ax), FadeIn(cs[0]), FadeIn(line), FadeIn(T("400 km", 4.4, 1.6, 42, BELT))], rt=.5)
        t.at("The belt is weaker there", FadeIn(cs[1]), FadeIn(T("1200 km", 4.4, .9, 42, POINT)))
        t.at("more inclination, or less", FadeIn(T("more or less?", 4.4, -.6, 46, VEC)))

    def p_design_6(self, t):
        P, ax, cs, line = self.zoomed((300, 1200), (BELT, POINT))
        self.show([FadeIn(ax), FadeIn(cs[0]), FadeIn(cs[1]), FadeIn(line)], rt=.4)
        t.at("farther away from ninety", FadeIn(T("weaker belt:", 4.4, 1.8, 40)), FadeIn(T("more inclination", 4.4, 1.2, 40, VEC)))
        for cue, h, y, c, s in (("At three hundred kilometres", 300, 0, BELT, "300 km: 96.7°"), ("At one thousand two hundred", 1200, -.8, POINT, "1200 km: 100.4°")):
            i = sun_incl(h)
            t.at(cue, FadeIn(Dot(P(i, SUNRATE), radius=.14, color=c)), FadeIn(DashedLine(P(i, SUNRATE), P(i, 0), color=c, stroke_width=5)), FadeIn(T(s, 4.4, y, 42, c)))

    def p_design_7(self, t):
        self.show([HD("a real one")], rt=.4)
        t.at("RADARSAT", FadeIn(T("RADARSAT, 1995", 0, 1.3, 54, VC)))
        t.at("the ice at the pole", FadeIn(T("the ice at the pole", 0, .5, 40, GREY_A)))
        t.at("eight hundred kilometres", FadeIn(T("circle, 800 km", 0, -.5, 46)))
        t.at("ninety eight point six", FadeIn(T("i = 98.6°", 0, -1.7, 64, VEC)))

    def p_design_8(self, t):
        g, ar = self.flow([("camera", "sets height"), ("Sun and", "belt"), ("inclination", "follows")], .1, [WHITE, SUNC, VEC], 3.1, 36)
        self.show([HD("one number fixes the other")], rt=.4)
        t.at("You choose the height", FadeIn(g[0]))
        t.at("the Sun and the belt together", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("give you the inclination", FadeIn(ar[1]), FadeIn(g[2]))

    def p_design_9(self, t):
        self.show([HD("still free: the local time")], rt=.4)
        for cue, x, n, s in (("the local time", -3.6, -22.5 * D, "10:30"), ("the moment of your launch", 3.2, -PI / 2, "06:00")):
            t.at(cue, FadeIn(self.dayside((x, .1), .8, 0, n, size=1.7, times=False)), FadeIn(T(s, x, -2.1, 50, VEC)))

    def p_design_10(self, t):
        self.show([HD("derivation D4")], rt=.4)
        t.at("test your formula", FadeIn(T("your formula at 800 km:", 0, 1.2, 46)))
        t.at("If you get ninety eight point six", FadeIn(VGroup(self.tick((-2.4, .1)), txt("98.6°", 56, GREEN).move_to([.2, .1, 0]))))
        t.at("eighty one point four", FadeIn(VGroup(txt("×", 60, RED).move_to([-2.4, -1.1, 0]), txt("81.4°", 56, RED).move_to([.2, -1.1, 0]))))
        t.at("you've lost a sign", FadeIn(T("a sign is lost", 0, -2.1, 40, RED)))

    def p_design_11(self, t):
        self.show([FadeIn(self.plane_pic(.4, h=False, inc=98.6 * D))], rt=.5)
        t.at("always retrograde", FadeIn(T("always retrograde", 3.6, 1.2, 46, VC)))
        t.at("Between three hundred", FadeIn(T("300 to 1200 km:", 3.6, -.1, 42)))
        t.at("ninety seven to one hundred", FadeIn(T("97° to 100°", 3.6, -1.0, 58, VEC)))

    # ============================================================ 7 keeping the appointment
    def p_hold_1(self, t):
        self.show([HD("the perfect inclination")], rt=.4)
        t.at("Is that the end of the story", FadeIn(T("the end of the story?", 0, .7, 50)))
        t.at("for ten years", FadeIn(T("on time for ten years?", 0, -.7, 50, VEC)))

    def p_hold_2(self, t):
        self.show([HD("800 km")], rt=.4)
        t.at("only one tenth of a degree", FadeIn(T("inclination wrong by 0.1°", 0, 1.0, 50)))
        t.at("after one year", FadeIn(T("after one year:", 0, -.3, 44, GREY_A)))
        t.at("off by about four degrees", FadeIn(T("the plane is off by 4°", 0, -1.4, 56, RED)))

    def p_hold_3(self, t):
        self.show([FadeIn(self.dayside((-2.9, -.3), 1.15, 0, MOR, times=False))], rt=.5)
        t.at("The Sun pulls", FadeIn(T("the Sun pulls too", 4.0, 1.7, 42, SUNC)))
        t.at("always from the same side", FadeIn(T("always the same side", 3.8, -1.3, 38)))
        t.at("slowly walks away", FadeIn(T("the inclination drifts", 3.8, -2.1, 38, RED)))

    def p_hold_4(self, t):
        self.show([HD("a second reason: the air")], rt=.4)
        g, ar = self.flow([("the orbit", "sinks"), ("turns", "faster"), ("ahead of", "the Sun")], .1, [WHITE, BELT, RED], 3.1, 38)
        t.at("the orbit sinks", FadeIn(g[0]))
        t.at("turns faster", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("ahead of the Sun", FadeIn(ar[1]), FadeIn(g[2]))

    def p_hold_5(self, t):
        self.show([HD("the first idea")], rt=.4)
        t.at("fire the engine", FadeIn(T("push the node back with the engine", 0, .5, 46)))
        t.at("a bad idea", FadeIn(T("Why is this a bad idea?", 0, -.9, 48, VEC)))

    def p_hold_6(self, t):
        self.show([HD("the first idea")], rt=.4)
        t.at("the inclination is still wrong", FadeIn(T("the inclination is still wrong", 0, 1.0, 46, RED)))
        t.at("runs away again", FadeIn(T("the node runs away again", 0, 0, 46)))
        t.at("costs twice", FadeIn(T("repair both: pay twice", 0, -1.4, 48, VEC)))

    def p_hold_7(self, t):
        self.show([HD("the better idea: patience")], rt=.4)
        g, ar = self.flow([("a small", "burn"), ("inclination", "a bit too far"), ("the belt", "turns it back")], .3, [RED, WHITE, BELT], 3.2, 34)
        t.at("You correct only the inclination", FadeIn(g[0]))
        t.at("wrong in the other direction", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("brings the node back", FadeIn(ar[1]), FadeIn(g[2]))
        t.at("for free", FadeIn(T("for free", 4.4, -1.1, 42, GREEN)))

    def p_hold_8(self, t):
        ax, P = self.chart((-5.6, -2.4), 11.0, 4.4, (0, 2.1), (-1.5, 1.5), None, "node")
        ax[1].set_opacity(0)
        w = VGroup(*[DashedLine(P(0, s), P(2.1, s), color=SUNC, stroke_width=5) for s in (-1, 1)])
        para = lambda x: 1 - 8 * x * (1 - x)
        x = np.linspace(0, 1, 80)
        a, b = self.curve(P, x, para(x), VEC, 8), self.curve(P, 1 + x, para(x), VEC, 8)
        self.show([FadeIn(ax), FadeIn(txt("months", 32, GREY_B).move_to([4.8, -2.75, 0]))], rt=.4)
        t.at("a window that's allowed", FadeIn(w), FadeIn(txt("allowed", 36, SUNC).move_to(P(.5, .78))))
        t.at("The node drifts to one side", Create(a), rt=2.8)
        t.at("there's the next burn", FadeIn(Dot(P(1, 1), radius=.16, color=RED)), FadeIn(txt("burn", 38, RED).move_to(P(1, 1.28))))
        t.at("the game starts again", Create(b), rt=2)

    def p_hold_9(self, t):
        self.show([HD("staying on time")], rt=.4)
        t.at("very sensitive to the inclination", FadeIn(T("the node: sensitive to the inclination", 0, .9, 44)))
        t.at("A small correction", FadeIn(T("a small burn now and then", 0, -.2, 44, RED)))
        t.at("the belt does most", FadeIn(T("the belt does most of the work", 0, -1.3, 44, BELT)))

    # ============================================================ 8 the lowest point walks too
    def p_perigee_1(self, t):
        w = ValueTracker(20)
        orb = Conic.radii(1.0, 2.6)
        o = (-3.0, -.2)

        def make():
            on = On(orb, o, 1.0, w.get_value() * D)
            return VGroup(on.path(VC, 6), Dot(on.at(0), radius=.14, color=RED), Dot(on.at(PI), radius=.14, color=VEC))
        g = always_redraw(make)
        self.show([FadeIn(self.globe(o, .6, land=True)), FadeIn(g)], rt=.6)
        self.add(g)
        t.at("a second effect", FadeIn(T("the second effect", 3.8, 1.4, 42, BELT)))
        t.at("turns the ellipse inside its own plane", w.animate(rate_func=linear).set_value(80), FadeIn(T("the ellipse turns", 3.8, .4, 42, VC)), rt=2.2)
        t.at("The lowest point walks", w.animate(rate_func=linear).set_value(125), FadeIn(T("lowest point: walks", 3.8, -.7, 40, RED)), rt=1.8)
        t.at("the highest point walks", FadeIn(T("highest point: walks", 3.8, -1.5, 40, VEC)))
        self.stop(g)

    def om_formula(self, y=1.4, size=72):
        m = MathTex(r"\dot\omega =", r"\tfrac34\, n\, J_2 \left(\frac{R}{p}\right)^{2}", r"\left(5\cos^2 i - 1\right)", font_size=size).move_to([0, y, 0])
        m[1].set_color(BELT)
        m[2].set_color(VEC)
        return m

    def p_perigee_2(self, t):
        m = self.om_formula(.9, 80)
        self.show([HD("the rate of the perigee"), FadeIn(m[0])], rt=.4)
        t.at("how strong the belt is", FadeIn(m[1]), FadeIn(txt("strength", 38, BELT).move_to([m[1].get_x(), -.6, 0])))
        t.at("a bracket with the inclination", FadeIn(m[2]), FadeIn(txt("inclination", 38, VEC).move_to([m[2].get_x(), -.6, 0])))
        t.at("All the interesting things", FadeIn(T("everything happens in the bracket", 0, -1.9, 42)))

    def om_chart(self):
        ax, P = self.chart((-5.6, -2.6), 7.2, 4.8, (0, 180), (-6, 18), None, "perigee (degrees per day)", 32)
        ax.add(*[VGroup(Line(P(x, 0) + .08 * DOWN, P(x, 0) + .08 * UP, color=GREY_B, stroke_width=4), txt(f"{x}°", 30, GREY_B).move_to(P(x, 0) + [0, .32, 0])) for x in (90, 180)])
        x = np.linspace(0, 180, 120)
        return ax, P, self.curve(P, x, [perigee_rate(R4, 0, q) for q in x], VEC, 7)

    def p_perigee_3(self, t):
        ax, P, c = self.om_chart()
        self.show([FadeIn(ax), FadeIn(T("400 km", 4.4, 2.1, 38, GREY_A))], rt=.5)
        t.at("the perigee walks forward", Create(c), rt=1.4)
        t.at("about sixteen degrees", FadeIn(Dot(P(0, perigee_rate(R4, 0, 0)), radius=.14, color=GREEN)), FadeIn(T("equator: +16° a day", 4.2, 1.0, 34, GREEN)))
        t.at("walks backward", FadeIn(Dot(P(90, perigee_rate(R4, 0, 90)), radius=.14, color=RED)), FadeIn(T("poles: −4° a day", 4.4, 0, 36, RED)))

    def p_perigee_4(self, t):
        ax, P, c = self.om_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("Forward at one end", FadeIn(T("forward", 4.4, 1.2, 42, GREEN)))
        t.at("backward at the other", FadeIn(T("backward", 4.4, .4, 42, RED)))
        t.at("somewhere in between", FadeIn(T("in between?", 4.4, -.7, 44, VEC)))

    def p_perigee_5(self, t):
        ax, P, c = self.om_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("cosine squared is one fifth", FadeIn(tex(r"\cos^2 i = \tfrac15", size=60).move_to([4.4, 1.5, 0])))
        t.at("sixty three point four", FadeIn(Dot(P(CRIT, 0), radius=.15, color=RED)), FadeIn(T("63.4°", 4.4, .3, 54, RED)))
        t.at("one hundred and sixteen", FadeIn(Dot(P(180 - CRIT, 0), radius=.15, color=RED)), FadeIn(T("116.6°", 4.4, -.6, 54, RED)))
        t.at("the critical inclination", FadeIn(T("critical inclination", 4.4, -1.7, 38)))

    def p_perigee_6(self, t):
        self.show([HD("63.4°")], rt=.4)
        t.at("just a curious number", FadeIn(T("just a curious number?", 0, .5, 50)))
        t.at("Who needs an ellipse", FadeIn(T("Who needs it?", 0, -.9, 50, VEC)))

    def eq_line(self, on, w=2.6):
        return VGroup(DashedLine(on.o + [-w, 0, 0], on.o + [w, 0, 0], color=POINT, stroke_width=5), txt("equator", 32, POINT).move_to(on.o + [w + .1, -.35, 0]))

    def p_perigee_7(self, t):
        on, g = self.long_orbit(270, (-3.2, -1.7), 9.4e-5)
        self.show([FadeIn(g)], rt=.5)
        t.at("Do you remember Molniya", FadeIn(T("Molniya", 3.6, 1.8, 50, VC)))
        t.at("over the north for hours", FadeIn(Dot(on.at(PI), radius=.15, color=VEC)), FadeIn(self.eq_line(on)), FadeIn(T("hours over the north", 3.6, .8, 42)))
        t.at("stays in the north", FadeIn(T("it must stay there", 3.6, -.3, 42, VEC)))

    def p_perigee_8(self, t):
        w = ValueTracker(270)
        o = (-2.9, -.9)

        def make():
            on, g = self.long_orbit(w.get_value(), o, 7.4e-5, earth=False)
            return VGroup(g, Dot(on.at(PI), radius=.15, color=VEC))
        on, _ = self.long_orbit(270, o, 7.4e-5)
        g = always_redraw(make)
        self.show([FadeIn(self.globe(o, RE * 7.4e-5, View(20, 0))), FadeIn(self.eq_line(on, 1.4)), FadeIn(g)], rt=.5)
        self.add(g)
        t.at("an inclination of fifty degrees", FadeIn(T("i = 50°", 3.9, 1.9, 46)))
        t.at("thirteen hundredths", FadeIn(T("0.13° per day", 3.9, 1.0, 46, RED)))
        t.at("after two years", w.animate(rate_func=linear).set_value(270 + _p * 2 * YEAR), FadeIn(T("2 years: almost 100°", 3.9, .1, 40, RED)), rt=2.6)
        t.at("over the equator", FadeIn(T("useless for the north", 3.9, -1.0, 40)))
        self.stop(g)

    def p_perigee_9(self, t):
        on, g = self.long_orbit(270, (-3.2, -1.7), 9.4e-5)
        self.show([FadeIn(g), FadeIn(self.eq_line(on)), FadeIn(Dot(on.at(PI), radius=.15, color=VEC))], rt=.5)
        t.at("close to sixty three point four", FadeIn(T("i ≈ 63.4°", 3.6, 1.6, 56, VEC)))
        t.at("still turns the node", FadeIn(T("the node: turns", 3.6, .5, 42, GREY_A)))
        t.at("leaves the perigee alone", FadeIn(T("the perigee: stays", 3.6, -.3, 42, GREEN)))
        t.at("nobody needs fuel", FadeIn(T("no fuel", 3.6, -1.3, 42)))

    def p_perigee_10(self, t):
        self.show([HD("a third angle")], rt=.4)
        t.at("the mean anomaly", FadeIn(T("mean anomaly M", 0, 1.0, 52, VC)))
        t.at("how far the satellite is", FadeIn(T("how far along the orbit", 0, .1, 42, GREY_A)))
        t.at("a slightly different time", FadeIn(T("one turn: not exactly Kepler's time", 0, -1.3, 44, VEC)))

    def p_perigee_11(self, t):
        self.show([HD("three angles drift")], rt=.4)
        for cue, x, s, n, c in (("The node, the perigee", -4.2, r"\Omega", "node", VEC), ("the perigee, and the place", 0, r"\omega", "perigee", RED), ("the place along the orbit", 4.2, "M", "place", VC)):
            t.at(cue, FadeIn(VGroup(tex(s, size=90, color=c).move_to([x, .7, 0]), txt(n, 40).move_to([x, -.4, 0]))), rt=.5)
        t.at("At sixty three point four", FadeIn(T("at 63.4°, the perigee stands still", 0, -1.9, 44, RED)))

    # ============================================================ 9 a frozen orbit
    def p_frozen_1(self, t):
        o = np.array([-3.2, -.3, 0])
        self.show([FadeIn(self.globe(o, 1.4, land=True)), FadeIn(Circle(2.0, color=VC, stroke_width=6).move_to(o + [0, .22, 0]))], rt=.5)
        t.at("the same height over the same place", FadeIn(T("the same height", 3.6, 1.0, 44, VEC)), FadeIn(T("each time", 3.6, .3, 44, VEC)))
        t.at("almost a circle", FadeIn(T("almost a circle", 3.6, -.8, 42, VC)))

    def p_frozen_2(self, t):
        o = np.array([-3.2, -.3, 0])
        a = ValueTracker(90)

        def make():
            u = np.array([np.cos(a.get_value() * D), np.sin(a.get_value() * D), 0])
            c = o - .28 * u
            return VGroup(Circle(2.0, color=VC, stroke_width=6).move_to(c), Dot(c + 2.0 * u, radius=.14, color=RED))
        g = always_redraw(make)
        self.show([FadeIn(self.globe(o, 1.4, View(20, 0), land=True)), FadeIn(g)], rt=.5)
        self.add(g)
        t.at("lowest over the north", FadeIn(T("lowest in the north", 3.7, 1.2, 40, RED)))
        t.at("And later", a.animate(rate_func=linear).set_value(-90), FadeIn(T("later in the south", 3.7, .4, 40, RED)), rt=2.4)
        t.at("by several kilometres", FadeIn(T("the height changes", 3.7, -.8, 40)), FadeIn(T("by several km", 3.7, -1.5, 40)))
        self.stop(g)

    def p_frozen_3(self, t):
        self.show([HD("you can't have both")], rt=.4)
        t.at("the critical inclination", FadeIn(self.card(["perigee stands still", Text("63.4°", font_size=60, color=RED)], (-3.4, .3, 0), 5.0, 38, RED)))
        t.at("about ninety eight degrees", FadeIn(self.card(["follows the Sun", Text("98°", font_size=60, color=SUNC)], (3.4, .3, 0), 5.0, 38, SUNC)))
        t.at("another way", FadeIn(T("another way?", 0, -2.1, 48, VEC)))

    def zones(self, o, R, n):
        leg = np.polynomial.legendre.Legendre.basis(n)
        z = np.concatenate([[-1], np.sort(leg.roots().real), [1]])
        g = VGroup()
        o = np.array([o[0], o[1], 0.0])
        for a, b in zip(z, z[1:]):
            c = BELT if leg((a + b) / 2) * (-1 if n == 2 else 1) > 0 else "#24405e"
            q = np.linspace(np.arcsin(a), np.arcsin(b), 20)
            m = Polygon(*[o + R * np.array([np.cos(x), np.sin(x), 0]) for x in q], *[o + R * np.array([-np.cos(x), np.sin(x), 0]) for x in q[::-1]], color=c, fill_color=c, fill_opacity=.9, stroke_width=2)
            m.audit_ok = True
            g.add(m)
        return g

    def p_frozen_4(self, t):
        self.show([HD("help from the next term")], rt=.4)
        t.at("the help comes from J three", FadeIn(tex("J_3", size=70, color=VEC).move_to([3.4, 1.6, 0])))
        t.at("four hundred times smaller", FadeIn(T("400 times", 0, .1, 40)), FadeIn(T("smaller", 0, -.6, 40)))
        t.at("in the north and in the south", FadeIn(self.zones((3.4, -.4), 1.35, 3)), FadeIn(T("north ≠ south", 3.4, -2.5, 38, VEC)))
        t.at("The belt can't tell", FadeIn(tex("J_2", size=70, color=BELT).move_to([-3.4, 1.6, 0])), FadeIn(self.zones((-3.4, -.4), 1.35, 2)), FadeIn(T("north = south", -3.4, -2.5, 38, GREY_A)))

    def p_frozen_5(self, t):
        self.show([HD("nearly a circle")], rt=.4)
        t.at("too weak to matter much", FadeIn(T("most orbits: J3 is too weak", 0, 1.3, 44, GREY_A)))
        t.at("very close to a circle", FadeIn(T("nearly a circle: the perigee moves easily", 0, .3, 44)))
        t.at("against the big J two", FadeIn(tex(r"J_3\ \longleftrightarrow\ J_2", size=80, color=VEC).move_to([0, -1.0, 0])))
        t.at("in balance", FadeIn(T("one shape in balance", 0, -2.3, 44, GREEN)))

    def p_frozen_6(self, t):
        o = np.array([-3.2, -.3, 0])
        c = o - [0, .28, 0]
        self.show([FadeIn(self.globe(o, 1.4, View(20, 0), land=True)), FadeIn(Circle(2.0, color=VC, stroke_width=6).move_to(c))], rt=.5)
        t.at("over the northernmost point", FadeIn(Dot(c + [0, 2.0, 0], radius=.15, color=RED)), FadeIn(tex(r"\omega = 90^\circ", size=62, color=RED).move_to([3.6, 1.3, 0])))
        t.at("about zero point zero zero one", FadeIn(tex(r"e \approx 0.001", size=62, color=VEC).move_to([3.6, .2, 0])))
        t.at("called a frozen orbit", FadeIn(T("a frozen orbit", 3.6, -1.2, 50, POINT)))

    def p_frozen_7(self, t):
        o, c, g = self.ecc_map()
        self.show([FadeIn(T("each point: one orbit", 3.7, 1.9, 38, GREY_A))], rt=.4)
        t.at("e times the cosine", FadeIn(g))
        p = o + 1.9 * np.array([np.cos(.6), np.sin(.6), 0])
        t.at("Each point is an orbit", FadeIn(Dot(p, radius=.13, color=WHITE)), FadeIn(Line(o, p, color=GREY_B, stroke_width=5)))
        t.at("near the frozen point", FadeIn(Dot(c, radius=.15, color=POINT)), *[FadeIn(Circle(r, color=VC, stroke_width=5).move_to(c)) for r in (.45, .85)], FadeIn(T("near it: a small circle", 3.7, .6, 38, VC)))
        t.at("If you start on it", FadeIn(T("on it: it stays", 3.7, -.3, 40, POINT)))

    def p_frozen_8(self, t):
        self.show([HD("careful: mean elements")], rt=.4)
        g, ar = self.flow([("frozen", "mean values"), ("add the", "fast wobble"), ("start your", "program")], .1, [POINT, BELT, WHITE], 3.1, 36)
        t.at("these are mean elements", FadeIn(g[0]))
        t.at("If you give them directly", FadeIn(g[2]))
        t.at("add the fast wobble", FadeIn(ar[0]), FadeIn(g[1]), FadeIn(ar[1]))

    def p_frozen_9(self, t):
        self.show([HD("a frozen orbit")], rt=.4)
        t.at("in balance", FadeIn(tex(r"J_2\ \text{and}\ J_3:\ \text{in balance}", size=62, color=VEC).move_to([0, .9, 0])))
        t.at("about zero point zero zero one", FadeIn(tex(r"e \approx 0.001,\quad \omega = 90^\circ", size=62).move_to([0, -.3, 0])))
        t.at("the height over each place", FadeIn(T("the same height over each place", 0, -1.6, 46, GREEN)))

    # ============================================================ 10 finding the drift in the data
    def p_measure_1(self, t):
        self.show([HD("let them test each other")], rt=.4)
        t.at("You have a formula", FadeIn(self.card(["the formula", Text("averages", font_size=48, color=VEC)], (-3.5, .3, 0), 4.6, 40, VEC)))
        t.at("your program with the small steps", FadeIn(self.card(["your program", Text("small steps", font_size=48, color=BELT)], (3.5, .3, 0), 4.6, 40, BELT)))
        t.at("test each other", FadeIn(T("the same drift?", 0, -2.1, 48)))

    def p_measure_2(self, t):
        ax, P = self.node_chart(3, -1.1, .1)
        self.show([FadeIn(ax)], rt=.4)
        t.at("a curve like this", Create(self.curve(P, FT[THREE], FO[THREE], VEC, 7)), rt=2.2)
        t.at("It falls", FadeIn(T("it falls", 4.4, .9, 44, VEC)))
        t.at("wobbles a little", FadeIn(T("and it wobbles", 4.4, 0, 44, BELT)))

    def wrapped(self, w=7.4):
        ax, P = self.node_chart(10, 0, 385)
        ax.add(txt("360", 30, GREY_B).move_to(P(0, 360) + .42 * LEFT))
        O = FO + 1.55
        return ax, P, O

    def p_measure_3(self, t):
        ax, P, O = self.wrapped()
        k = np.argmax(O < 0)
        self.show([FadeIn(ax), FadeIn(self.curve(P, FT[:k], O[:k], VEC, 8))], rt=.5)
        t.at("a huge jump", Create(DashedLine(P(FT[k], 0), P(FT[k], 360), color=RED, stroke_width=6)), rt=.7)
        t.at("up to three hundred and sixty", FadeIn(self.curve(P, FT[k:], O[k:] + 360, VEC, 8)))
        t.at("Did the orbit jump", FadeIn(T("Did it jump?", 4.4, .4, 46, RED)))

    def p_measure_4(self, t):
        ax, P, O = self.wrapped()
        k = np.argmax(O < 0)
        self.show([FadeIn(ax), FadeIn(self.curve(P, FT[:k], O[:k], VEC, 8)), FadeIn(self.curve(P, FT[k:], O[k:] + 360, VEC, 8))], rt=.5)
        t.at("just like on a clock", FadeIn(T("only the angle", 4.4, 1.6, 42)))
        s, b = np.polyfit(FT, np.where(O < 0, O + 360, O), 1)
        t.at("a straight line through this curve", Create(Line(P(0, max(0, b)), P((385 - b) / s if s * 10 + b > 385 else 10, min(385, s * 10 + b)), color=RED, stroke_width=7)), FadeIn(T("nonsense", 4.4, .3, 48, RED)), rt=1.2)
        t.at("take the jumps out", FadeIn(T("first: no jumps", 4.4, -1.0, 42, GREEN)))

    def p_measure_5(self, t):
        self.show([HD("take the jumps out")], rt=.4)
        t.at("more than half a turn", FadeIn(T("a step of more than half a turn?", 0, 1.1, 46)))
        t.at("add or subtract a whole turn", FadeIn(T("add or subtract a whole turn, from there on", 0, .1, 42, VEC)))
        t.at("called unwrap", FadeIn(self.card([Text("np.unwrap(angle)", font="DejaVu Sans Mono", font_size=42)], (0, -1.5, 0), 7.0)))

    def p_measure_6(self, t):
        ax, P = self.node_chart(3, -1.1, .1)
        m = np.polyfit(FT[THREE], FO[THREE], 1)
        self.show([FadeIn(ax), FadeIn(self.curve(P, FT[THREE], FO[THREE], GREY_B, 6))], rt=.4)
        t.at("a straight line through the points", Create(Line(P(0, m[1]), P(3, m[1] + 3 * m[0]), color=VEC, stroke_width=8)), rt=1.4)
        t.at("Its slope is the drift", FadeIn(T("slope = drift", 4.4, .8, 48, VEC)))
        t.at("it cancels out", FadeIn(T("the wobble cancels", 4.3, -.4, 34, BELT)))

    def p_measure_7(self, t):
        ax, P = self.node_chart(3, -1.1, .1)
        self.show([FadeIn(ax), FadeIn(self.curve(P, FT[THREE], FO[THREE], GREY_B, 6))], rt=.4)
        w = Rectangle(width=P(.5, 0)[0] - P(0, 0)[0], height=4.2, color=RED, stroke_width=5).move_to([P(.9, 0)[0], -.4, 0])
        t.at("only looked at half a turn", FadeIn(w), FadeIn(T("only half a turn?", 4.4, .5, 42, RED)))

    def p_measure_8(self, t):
        ax, P = self.node_chart(3, -1.1, .1)
        self.show([FadeIn(ax), FadeIn(self.curve(P, FT[THREE], FO[THREE], GREY_B, 6))], rt=.4)
        for cue, a, b, c in (("measure the wobble", .12, .36, RED), ("depend on where you start", .92, 1.1, RED)):
            m = (FT >= a) & (FT <= b)
            f = np.polyfit(FT[m], FO[m], 1)
            t.at(cue, Create(Line(P(max(0, a - .25), np.polyval(f, max(0, a - .25))), P(b + .3, np.polyval(f, b + .3)), color=c, stroke_width=7)), rt=.8)
        t.at("So take many turns", FadeIn(T("many turns,", 4.4, .8, 44, GREEN)), FadeIn(T("whole turns", 4.4, .1, 44, GREEN)))

    def p_measure_9(self, t):
        self.show([HD("400 km, 51.6°")], rt=.4)
        t.at("five point zero three", FadeIn(T("from the fit:  5.03° per day", 0, 1.0, 50, BELT)))
        t.at("five point zero zero", FadeIn(T("from the formula:  5.00° per day", 0, 0, 50, VEC)))
        t.at("Why isn't it exactly", FadeIn(T("Why not exactly the same?", 0, -1.7, 44)))

    def p_measure_10(self, t):
        self.goals(t, ["make the angle continuous", "fit a straight line over many turns", "compare the slope with the formula"], ["make the angle", "fit a straight line", "compare the slope"], "the drift in the data", 42)

    # ============================================================ recap
    def p_recap_1(self, t):
        ax, P, x, f = self.three_kinds((0, 1, 2))
        self.show([FadeIn(ax)], rt=.4)
        t.at("Its elements wobble", Create(self.curve(P, x, f, BELT, 5)), FadeIn(txt("osculating", 42, BELT).move_to([-3.4, 2.0, 0])), rt=1.6)
        t.at("The mean orbital elements", Create(self.curve(P, x, .12 + .5 * x + .13 * np.sin(TAU * 1.6 * x), VEC, 8)), FadeIn(txt("mean", 42, VEC).move_to([-3.4, 1.3, 0])), rt=1.4)

    def p_recap_2(self, t):
        a = ValueTracker(1.1)
        g = always_redraw(lambda: self.plane_pic(a.get_value(), tip=True))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("like a spinning top", a.animate(rate_func=linear).set_value(0), rt=2)
        t.at("To the west", FadeIn(T("normal: west", 3.7, .9, 44, RED)))
        t.at("to the east", FadeIn(T("retrograde: east", 3.7, .1, 44, GREEN)))
        t.at("stay the same on average", FadeIn(T("size, shape, tilt: same", 3.7, -1.2, 36)))
        self.stop(g)

    def p_recap_3(self, t):
        self.show([FadeIn(self.photo(-3.8, .1, "10:30", 4.0))], rt=.5)
        t.at("a little past the poles", FadeIn(T("97° to 100°", 3.2, 1.2, 50, VEC)))
        t.at("less than one degree per day", FadeIn(T("0.9856° per day", 3.2, .2, 46)))
        t.at("It follows the Sun", FadeIn(T("follows the Sun", 3.2, -.9, 46, SUNC)))

    def p_recap_4(self, t):
        self.show([HD("the perigee")], rt=.4)
        t.at("At sixty three point four", FadeIn(T("63.4°: it stands still", 0, .9, 50, RED)))
        t.at("Molniya uses that", FadeIn(T("Molniya", 0, 0, 44, VC)))
        t.at("in a frozen orbit", FadeIn(T("frozen orbit: J3 holds it", 0, -1.3, 50, POINT)))

    def p_recap_5(self, t):
        self.goals(t, ["D3: the rate of the node", "D4: the inclination for the Sun", "D5: the two drifts compared", "five days with your own program"], ["In derivation D three", "In D four", "in D five", "you fly for five days"], "now it's your turn", 42, .5)

    def p_recap_6(self, t):
        self.show([HD("next: the air")], rt=.4)
        o = np.array([-3.2, -.4, 0])
        q = np.linspace(0, 7.5 * TAU, 900)
        r = 2.15 - .95 * (q / q[-1]) ** 2.2
        t.at("the force that can", FadeIn(self.globe(o, 1.15, land=True)), FadeIn(T("the belt: turns the orbit", 3.6, .9, 38, BELT)))
        t.at("a tiny bit of air", Create(VMobject(color=RED, stroke_width=4).set_points_as_corners([o + a * np.array([np.cos(b), np.sin(b), 0]) for a, b in zip(r, q)])), FadeIn(T("the air: pulls it down", 3.6, -.1, 38, RED)), rt=3)
