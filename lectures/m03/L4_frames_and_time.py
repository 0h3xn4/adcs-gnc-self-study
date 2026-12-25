"""m03.L4 - Frames and time: the pictures.

The words are in L4_frames_and_time.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the z coordinate of a geodetic point
(derivation D8), the components of the velocity in the RIC frame, the place where
the in-track axis and the velocity differ most, or the shift of a ground track
from orbit to orbit, and it does not answer the check-yourself questions.

Sources: L4_frames_and_time.sources.md.
"""

import datetime

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

# ---------------------------------------------------------------------------- numbers
OMEGA = 7.292115e-5                                                  # rad/s
GROUND_V = OMEGA * RE                                                # km/s at the equator
assert round(GROUND_V * 1000) == 465 and .41 < .9 * GROUND_V < .425
LEO_V = np.sqrt(MU / (RE + 400))
assert round(LEO_V, 1) == 7.7 and 100 < 15 * LEO_V < 120

JD_PARTS = (367 * 2026, -int(7 * (2026 + int(12 / 12)) / 4), int(275 * 3 / 9), 20, 1721013.5, 14.5 / 24)
JD = sum(JD_PARTS)
assert JD_PARTS[:4] == (743542, -3547, 91, 20)
assert abs(JD - 2451545 - (datetime.datetime(2026, 3, 20, 14, 30) - datetime.datetime(2000, 1, 1, 12)).total_seconds() / 86400) < 1e-8
CENT = (JD - 2451545) / 36525
assert round(JD, 4) == 2461120.1042 and round(JD - 2451545, 1) == 9575.1 and round(CENT, 4) == .2622
G0, G1, G2, G3 = 67310.54841, 8640184.812866, .093104, -6.2e-6


def gmst(jd):
    """Seconds, with all full turns."""
    T_ = (jd - 2451545) / 36525
    return G0 + (876600 * 3600 + G1) * T_ + G2 * T_ ** 2 + G3 * T_ ** 3


assert round(gmst(2448855.009722222) / 240 % 360, 3) == 152.579      # Vallado, Example 3-5
SEC = gmst(JD)
TH = SEC / 240 % 360
assert round(SEC, -6) == 830e6 and int(SEC // 86400) == 9602 and round(TH, 1) == 35.6 and G2 * CENT ** 2 < .01
assert round(G0 / 240, 1) == 280.5 and round(G1 / 86400) == 100 and 876600 == 24 * 36525
assert abs(gmst(JD - 2.5 / 24) / 240 % 360 - 360) < 2.1                # noon in Greenwich on the first day of spring
DAY = (gmst(2451546) - gmst(2451545)) / 240
assert round(DAY, 2) == 360.99
XE, YE = 7000 * np.cos(TH * D), -7000 * np.sin(TH * D)
assert round(XE) == 5689 and round(YE) == -4079
GEO_R = (MU / OMEGA ** 2) ** (1 / 3)
assert round(GEO_R, -3) == 42000 and round(OMEGA * GEO_R, 2) == 3.07
PREC = 50 / 3600 * 25
assert round(PREC, 2) == .35 and round(PREC * D * 7000) == 42

AW, FW = 6378.137, 1 / 298.257223563
BW = AW * (1 - FW)
assert round(AW - BW, 1) == 21.4 and round(150 * FW, 1) == .5
_t = np.linspace(0, PI / 2, 901)
LAT_D = np.degrees(np.arctan2(AW * np.sin(_t), BW * np.cos(_t)))      # angle of the normal at a point of the ellipse
DLAT = LAT_D - np.degrees(np.arctan2(BW * np.sin(_t), AW * np.cos(_t)))
assert round(DLAT.max(), 2) == .19 and 44 < LAT_D[DLAT.argmax()] < 46 and 19 < DLAT.max() * D * AW < 22

# UT1 - UTC (s) and TAI - UTC (s), Vallado, Table 3-4
DUT = ((1988, 24, .3643), (1989, 24, -.1166), (1989.5, 24, -.38617), (1990, 25, .32864), (1991, 26, .61867), (1992, 26, -.1253),
       (1992.5, 27, .44291), (1993, 27, .06202), (1993.5, 28, .59883), (1994, 28, .19928), (1994.5, 29, .78267), (1995, 29, .3985),
       (1996, 30, .55529), (1997, 30, -.111026), (1997.5, 31, .526894), (1998, 31, .218143), (1999, 32, .716637), (2000, 32, .3555),
       (2001, 32, .0932276), (2002, 32, -.1158223), (2003, 32, -.289318), (2004, 32, -.3895908), (2005, 32, -.5039024),
       (2006, 33, .3388335), (2009, 34, .4071728))
assert max(abs(x[2]) for x in DUT) < .9 and DUT[-1][1] - 19 == 15

SUN = "#ffd24a"
GRC, THC, UTC_, ATC = TC, "#ffb35c", RC, "#6fe08a"                    # Greenwich, theta, turning Earth, atoms
TOP = View(-90, 90)                                                  # from above the North Pole, x to the right
R_ = r"\mathbf r"
C3, S3 = (-3.3, -.35), 1.7
AX_, AY_, AZ_ = np.eye(3)
XH, YH, ZH = (r"\hat{\mathbf x}", r"\hat{\mathbf y}", r"\hat{\mathbf z}")


def pol(o, r, a):
    return np.array([o[0], o[1], 0.0]) + r * np.array([np.cos(a), np.sin(a), 0.0])


class Lecture(OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "local.11": "the matrix: you know it already",
    }

    # ============================================================ shared pictures
    def world(self, o, R, view=None, turn=0.0, step=30):
        return self.globe(o, R, view, turn, step, land=True)

    def man(self, foot, up, k=1.0, color=WHITE):
        """A person who stands at ``foot``; ``up`` is the angle of the body."""
        g = VGroup(Circle(.11, color=color, fill_color=color, fill_opacity=1).move_to([0, .62, 0]), Line([0, .5, 0], [0, .25, 0]), Line([-.16, .4, 0], [.16, .4, 0]),
                   Line([0, .25, 0], [-.12, 0, 0]), Line([0, .25, 0], [.12, 0, 0]))
        for m in g[1:]:
            m.set_stroke(color, 5)
        g.audit_ok = True
        return g.scale(k, about_point=ORIGIN).rotate(up - PI / 2, about_point=ORIGIN).shift(np.array([foot[0], foot[1], 0.0]))

    def stars(self, n=60, seed=3, box=(-6.8, 6.8, -1.2, 2.9)):
        q = np.random.default_rng(seed).random((n, 3))
        g = VGroup(*[Dot([box[0] + a * (box[1] - box[0]), box[2] + b * (box[3] - box[2]), 0], radius=.015 + .03 * c, color=GREY_B) for a, b, c in q])
        for m in g:
            m.audit_ok = True
        return g

    def above(self, th, o=(-3.2, -.4), R=1.55, L=1.65, green=True, eq=True, arc=False, land=True, sym=True, name=True):
        """The Earth from above the North Pole, with the still direction to the equinox and the turning line to Greenwich."""
        g = VGroup(self.globe(o, R, TOP, th, land=land))
        if eq:
            g.add(arrow2(pol(o, 0, 0), pol(o, R * L, 0), VEC, 8, .26))
        if green:
            g.add(Line(pol(o, 0, th), pol(o, R * L * .93, th), color=GRC, stroke_width=8))
        if arc and abs(th) > .05:
            q = np.linspace(0, th, 50)
            g.add(VMobject(color=THC, stroke_width=9).set_points_as_corners([pol(o, R * 1.2, x) for x in q]))
            if sym:
                g.add(tex(r"\theta", size=60, color=THC).move_to(pol(o, R * 1.45, th / 2)))
        return g

    def eqname(self, o=(-3.2, -.4), R=1.55, L=1.65):
        return VGroup(*[txt(s, 30, VEC) for s in ("vernal", "equinox")]).arrange(DOWN, buff=.1).move_to(pol(o, R * L, 0) + [-.35, -.62, 0])

    def dial24(self, o, R, a, color=WHITE, hand=THC):
        """A 24 hour dial with one hand at the angle a (radians, against the clock from the right)."""
        g = VGroup(Circle(R, color=color, stroke_width=6).move_to([*o, 0]))
        for k in range(24):
            g.add(Line(pol(o, R * (.86 if k % 6 else .76), k * 15 * D), pol(o, R, k * 15 * D), color=color, stroke_width=4))
        return g.add(Line(pol(o, 0, 0), pol(o, .74 * R, a), color=hand, stroke_width=9), Dot([*o, 0], radius=.09, color=hand))

    def clock12(self, o, R, h, color=WHITE):
        g = VGroup(Circle(R, color=color, stroke_width=6).move_to([*o, 0]))
        for k in range(12):
            g.add(Line(pol(o, .85 * R, k * 30 * D), pol(o, R, k * 30 * D), color=color, stroke_width=4))
        return g.add(Line(pol(o, 0, 0), pol(o, .5 * R, PI / 2 - h * TAU / 12), color=color, stroke_width=9), Line(pol(o, 0, 0), pol(o, .78 * R, PI / 2 - (h % 1) * TAU), color=color, stroke_width=6))

    def atom(self, o, k=1.0):
        g = VGroup(Dot([0, 0, 0], radius=.16, color=ATC))
        for a in (0, 60, 120):
            g.add(Ellipse(width=2.4, height=.8, color=ATC, stroke_width=4).rotate(a * D))
        return g.scale(k).move_to([*o, 0])

    def turning(self, g, a, to, t, phrase, *more, rt=2.0):
        self.add(g)
        t.at(phrase, a.animate(rate_func=linear).set_value(to), *more, rt=rt)

    # ============================================================ opening
    def p_open_1(self, t):
        gr = Line([-7, -2.3, 0], [7, -2.3, 0], color=GROUND, stroke_width=8)
        self.show([FadeIn(self.stars()), FadeIn(gr), FadeIn(self.man((-4.6, -2.25), PI / 2, 1.5))], rt=.8)
        a = ValueTracker(0)
        s = always_redraw(lambda: Dot([-5.6 + 8.0 * a.get_value(), .2 + 3.2 * a.get_value() - 1.6 * a.get_value() ** 2, 0], radius=.11, color=WHITE))
        t.at("A bright dot", FadeIn(s), rt=.4)
        self.add(s)
        t.do(a.animate(rate_func=linear).set_value(1), rt=3)
        t.at("an app says", FadeIn(self.card(["tomorrow", "21:10", "southwest"], (4.6, -.6, 0), 3.2, 38, VEC)))
        self.stop(s)

    L3ORB = On(Conic.radii(RE + 1794, RE + 12000), (-2.0, -.4), 1.35 / 6378)

    def p_open_2(self, t):
        f = ValueTracker(.02)
        on = self.L3ORB
        s = self.fly(on, f, 1.2)
        self.show([FadeIn(self.world(on.o, RE * on.k, View(20, 25))), FadeIn(on.path(GREY_B, 6)), FadeIn(s)], rt=.7)
        self.add(s)
        t.at("carry position and velocity forward", f.animate(rate_func=linear).set_value(.3), rt=2.4)
        t.at("where the satellite will be", FadeIn(T("where it will be", 4.2, .6, 40, VEC)), FadeIn(T("lecture 3", 4.2, -.1, 34, GREY_B)))
        self.stop(s)

    def overhead(self, th, lon=0.0, lat=45.0, v=None):
        """The globe with the field (a yellow dot) at the latitude and longitude."""
        v = v or View(20, 25).at(C3, S3)
        q = lon * D + th
        p = np.array([np.cos(lat * D) * np.cos(q), np.cos(lat * D) * np.sin(q), np.sin(lat * D)])
        g = VGroup(self.world(v.o, v.s, v, th))
        if p @ v.toward > 0:
            g.add(Dot(v.p(p), radius=.13, color=VEC))
        return g

    def p_open_3(self, t):
        self.show([FadeIn(self.stars(35, 5, (-6.8, .2, -3, 2.9))), FadeIn(self.overhead(0, 10)), FadeIn(sat([-1.6, 2.2, 0], 1.4, -.5))], rt=.7)
        t.at("a frame that stands still", FadeIn(T("known: its place", 3.6, .9, 40)), FadeIn(T("among the stars", 3.6, .3, 40)))
        t.at("above your field", FadeIn(T("above your field?", 3.6, -.9, 44, VEC)))

    def p_open_4(self, t):
        a = ValueTracker(0)
        g = always_redraw(lambda: self.overhead(a.get_value(), -30))
        self.show([FadeIn(g)], rt=.6)
        self.turning(g, a, 1.0, t, "the Earth turns", FadeIn(T("the Earth turns", 3.6, 1.0, 44, VEC)), rt=2.5)
        t.at("four hundred and sixty five metres", FadeIn(T("465 m", 3.6, -.3, 60)), FadeIn(T("in every second", 3.6, -1.1, 36, GREY_A)))
        self.stop(g)

    def p_open_5(self, t):
        self.show([HD("the satellite moves too")], rt=.6)
        a = ValueTracker(0)
        s = always_redraw(lambda: sat([-5.4 + 7.6 * a.get_value(), .7, 0], 1.6))
        t.at("by almost eight kilometres", FadeIn(s), FadeIn(T("7.7 km in every second", 0, -.3, 44, VC)), rt=.5)
        self.add(s)
        t.do(a.animate(rate_func=linear).set_value(1), rt=2.2)
        t.at("wrong by only one second", FadeIn(T("clock wrong by 1 s: you look at the wrong place", 0, -1.4, 38, RED)))
        t.at("time becomes just as important", FadeIn(T("time matters as much as place", 0, -2.4, 40, VEC)))
        self.stop(s)

    def p_open_6(self, t):
        g, ar = self.flow([("date",), ("angle of", "the Earth"), ("latitude", "longitude", "height")], .3, [WHITE, THC, VC], 3.2, 30)
        self.show([HD("time, and the frames that turn with it")], rt=.6)
        t.at("a date on a calendar", FadeIn(g[0]))
        t.at("And at the end", FadeIn(ar[0]), FadeIn(g[1]), FadeIn(ar[1]))
        t.at("a latitude", FadeIn(g[2]))

    def p_open_7(self, t):
        self.show([HD("from before")], rt=.6)
        self.lines(t, (("The matrix for turning", VGroup(tex(r"R_3(\theta)", size=60, color=THC).move_to([-3.6, 1.2, 0]), txt("a turn about z", 38).move_to([.6, 1.2, 0], aligned_edge=LEFT))),
                       ("The rule for the velocity", VGroup(tex(r"\boldsymbol\omega\times\mathbf r", size=60, color=VC).move_to([-3.6, -.1, 0]), txt("a turning frame", 38).move_to([.6, -.1, 0], aligned_edge=LEFT))),
                       ("the frame that stands still", VGroup(txt("ECI", 48, VEC).move_to([-3.6, -1.4, 0]), txt("x to the vernal equinox", 38).move_to([.6, -1.4, 0], aligned_edge=LEFT)))))

    def p_open_8(self, t):
        self.goals(t, ["turn a date into the angle of the Earth", "go from the stars to the ground", "describe a place relative to Earth or satellite"],
                   ["Turn a date", "Go from the stars", "And describe a place"], "after this lecture, you can", 38)

    # ============================================================ 1 which clock
    def p_clocks_1(self, t):
        self.show([FadeIn(self.clock12((-3.2, -.4), 1.8, 10.15))], rt=.7)
        t.at("What time is it", FadeIn(T("What time is it?", 3.3, .8, 46)))
        t.at("what is your watch really counting", FadeIn(T("What does it count?", 3.3, -.4, 46, VEC)))

    def p_clocks_2(self, t):
        a = ValueTracker(0)
        g = always_redraw(lambda: self.above(a.get_value(), eq=False))
        self.show([FadeIn(g)], rt=.6)
        t.at("look at the Earth", FadeIn(T("the old way: the Earth", 3.4, 1.5, 42, UTC_)))
        self.turning(g, a, TAU, t, "One turn is one day", FadeIn(T("one turn = one day", 3.4, .5, 42)), rt=2.5)
        t.at("hours, minutes and seconds", FadeIn(T("hours, minutes, seconds", 3.4, -.4, 36, GREY_A)))
        self.stop(g)

    def p_clocks_3(self, t):
        self.show([HD("the new way: atoms")], rt=.5)
        t.at("An atom of cesium", FadeIn(self.atom((-4.8, .3), 1.1)), FadeIn(T("cesium", -4.8, -1.5, 36, ATC)))
        w = VMobject(color=ATC, stroke_width=5).set_points_as_corners([[x, .3 + .55 * np.sin(5.2 * x), 0] for x in np.linspace(-2.9, 6.3, 400)])
        t.at("waves of a very exact frequency", Create(w), rt=2)
        t.at("nine billion", FadeIn(T("9 192 631 770 waves = 1 second", 1.7, -1.2, 42)))
        t.at("This is atomic time", FadeIn(T("atomic time", 1.7, -2.2, 46, ATC)))

    def p_clocks_4(self, t):
        self.show([FadeIn(self.world((-3.6, .5), 1.45, View(20, 25))), FadeIn(self.atom((3.6, .5), 1.1)), FadeIn(T("1930s", 0, .5, 44, GREY_A))], rt=.7)
        t.at("isn't a good clock", FadeIn(T("not a good clock", -3.6, -1.5, 40, RED)))
        t.at("It doesn't turn evenly", FadeIn(T("not quite even", -3.6, -2.1, 36, GREY_A)))
        t.at("with the seasons", FadeIn(T("a little with the seasons,", 2.0, -1.5, 36)))
        t.at("without any pattern", FadeIn(T("a little without any pattern", 2.0, -2.1, 36)))

    def p_clocks_5(self, t):
        a = ValueTracker(0)
        g = always_redraw(lambda: self.above(a.get_value(), eq=False))
        self.show([FadeIn(g)], rt=.6)
        t.at("U T one", FadeIn(T("UT1", 3.4, 1.4, 80, UTC_)), a.animate(rate_func=linear).set_value(1.2), rt=1.6)
        self.add(g)
        t.at("universal time", FadeIn(T("universal time", 3.4, .4, 40, UTC_)))
        t.at("which way the Earth is facing", FadeIn(T("which way does it face?", 3.4, -.8, 38)), a.animate(rate_func=linear).set_value(2.4), rt=1.6)
        self.stop(g)

    def p_clocks_6(self, t):
        self.show([HD("a compromise")], rt=.5)
        t.at("it's called U T C", FadeIn(T("UTC", 0, 1.2, 84, VEC)))
        t.at("behind all normal clocks", FadeIn(self.clock12((-5.2, 1.0), .95, 10.15)))
        t.at("It counts the even seconds", FadeIn(T("even seconds of the atoms", 0, -.4, 42, ATC)))
        t.at("an extra second is put in", FadeIn(T("+ 1 s, when the Earth is too far off", 0, -1.4, 42, UTC_)))
        t.at("a leap second", FadeIn(T("leap second", 0, -2.4, 42)))

    def p_clocks_7(self, t):
        ax, P = self.chart((-5.3, -2.6), 10.6, 4.5, (1988, 2009.5), (-1.05, 1.05), None, "UT1 − UTC, in seconds")
        band = VGroup(*[VGroup(DashedLine(P(1988, y), P(2009.5, y), color=RED, stroke_width=5), txt(s, 32, RED).next_to(P(1988, y), LEFT, buff=.12)) for y, s in ((.9, "0.9"), (-.9, "−0.9"))])
        yr = VGroup(*[VGroup(Line(P(y, 0) + .08 * DOWN, P(y, 0) + .08 * UP, color=GREY_B, stroke_width=4), txt(str(y), 30, GREY_B).move_to([P(y, 0)[0], -2.85, 0])) for y in (1990, 1995, 2000, 2005)])
        dr, ju = VGroup(), VGroup()
        for (y0, d0, u0), (y1, d1, u1) in zip(DUT, DUT[1:]):
            e = u1 - (d1 - d0)
            dr.add(Line(P(y0, u0), P(y1, e), color=UTC_, stroke_width=6))
            if d1 > d0:
                ju.add(DashedLine(P(y1, e), P(y1, u1), color=VEC, stroke_width=4))
        self.show([FadeIn(ax), FadeIn(yr)], rt=.7)
        t.at("nine tenths of a second", FadeIn(band))
        t.at("the real difference", *[Create(m) for m in dr], rt=2)
        t.at("with each leap second", FadeIn(ju))

    def p_clocks_8(self, t):
        self.show([FadeIn(VGroup(txt("UTC", 72, VEC), txt("instead of", 40, GREY_A), txt("UT1", 72, UTC_)).arrange(RIGHT, buff=.7).move_to([0, .8, 0]))], rt=.7)
        t.at("How big is the mistake", FadeIn(T("How big is the mistake on the ground?", 0, -1.0, 44)))

    def p_clocks_9(self, t):
        self.show([HD("the worst case, at the equator")], rt=.5)
        t.at("wrong by nine tenths", FadeIn(T("0.9 s", -4.2, .8, 60, RED)))
        t.at("The ground at the equator", FadeIn(T("× 465 m/s", -.6, .8, 60)))
        t.at("four hundred and twenty metres", FadeIn(T("= 420 m", 3.4, .8, 60, VEC)))
        t.at("To find a satellite with your eyes", FadeIn(T("to see a satellite: fine", 0, -.8, 40, GREEN)))
        t.at("To point a camera", FadeIn(T("to photograph one house: far too much", 0, -1.7, 40, RED)))

    def p_clocks_10(self, t):
        self.show([HD("two more names")], rt=.5)
        t.at("T A I is the pure time", FadeIn(T("TAI", -4.6, 1.1, 60, ATC)), FadeIn(txt("time of the atoms, no leap seconds", 38).move_to([-3.0, 1.1, 0], aligned_edge=LEFT)))
        t.at("terrestrial time", FadeIn(T("TT", -4.6, -.1, 60, THC)), FadeIn(txt("terrestrial time", 38).move_to([-3.0, -.1, 0], aligned_edge=LEFT)))
        t.at("to compute the motion of bodies", FadeIn(txt("for the motion of bodies in the sky", 38).move_to([-3.0, -.75, 0], aligned_edge=LEFT)))
        t.at("thirty two point one eight four", FadeIn(T("TT = TAI + 32.184 s", 0, -2.1, 52, VEC)))

    def p_clocks_11(self, t):
        self.show([HD("a trap from practice")], rt=.5)
        t.at("a time of their own", FadeIn(T("GPS time: no leap seconds", 0, 1.3, 46, THC)))
        t.at("fifteen seconds ahead", FadeIn(T("2009: GPS = UTC + 15 s", 0, .3, 46)))
        t.at("more than one hundred kilometres", FadeIn(T("15 s × 7.7 km/s = 115 km", 0, -.7, 46, RED)))
        t.at("always ask which one", FadeIn(T("Which time is it?", 0, -2.0, 48, VEC)))

    def p_clocks_12(self, t):
        self.show([FadeIn(self.above(.8, eq=False))], rt=.6)
        t.at("needs U T one", FadeIn(T("UT1", 3.4, 1.3, 72, UTC_)), FadeIn(T("the turning Earth", 3.4, .5, 38, UTC_)))
        t.at("U T C stays within", FadeIn(T("UTC: within 0.9 s", 3.4, -.8, 44, VEC)))
        t.at("good enough for this course", FadeIn(T("good enough here", 3.4, -1.6, 38, GREY_A)))

    # ============================================================ 2 one number for a date
    def sheet(self, x, y, a, b, c=GREY_A):
        return self.card([a, Text(b, font_size=60, color=VEC)], (x, y, 0), 2.9, 36, c)

    def p_julian_1(self, t):
        self.show([HD("a small puzzle")], rt=.4)
        t.at("the first of January", FadeIn(self.sheet(-4.2, .3, "January 2000", "1")))
        t.at("the twentieth of March", FadeIn(self.sheet(4.2, .3, "March 2026", "20")), FadeIn(arrow2([-2.3, .3, 0], [2.3, .3, 0], WHITE)))
        t.at("Try to do it", FadeIn(T("how many days?", 0, -1.4, 46, VEC)))

    def p_julian_2(self, t):
        self.show([HD("a calendar is full of steps")], rt=.5)
        g = VGroup(*[self.bar(-5.2 + 1.05 * k, -1.2, .07 * n, UTC_, None, str(n), .75, 34) for k, n in enumerate((31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30))])
        t.at("The months have different lengths", LaggedStart(*[FadeIn(b) for b in g], lag_ratio=.08), rt=1.6)
        t.at("some years have an extra day", FadeIn(txt("29?", 38, RED).move_to([-4.15, 1.62, 0])))
        n = VGroup(*[txt(str(k), 40, VEC).move_to([-5.2 + 1.3 * k, -2.4, 0]) for k in range(1, 8)], txt("...", 40, VEC).move_to([5.2, -2.4, 0]))
        t.at("a plain count of days", LaggedStart(*[FadeIn(m) for m in n], lag_ratio=.15), rt=2)

    def p_julian_3(self, t):
        self.show([], rt=.4)
        t.at("the Julian date", FadeIn(T("Julian date, JD", 0, 1.8, 54, VEC)))
        x = lambda y: -5.6 + 11.2 * (y + 4712) / 6738
        ax = VGroup(arrow2([-5.6, -.6, 0], [6.4, -.6, 0], WHITE))
        t.at("It counts the days", FadeIn(ax))
        t.at("on the first of January", FadeIn(VGroup(Dot([x(-4712), -.6, 0], radius=.13, color=VEC), txt("1 January 4713 BC", 36, VEC).move_to([-3.5, -1.3, 0]), txt("JD = 0", 40, VEC).move_to([-4.7, .1, 0]))))
        t.at("so far back", FadeIn(VGroup(Dot([x(2026), -.6, 0], radius=.13), txt("2026", 36).move_to([5.3, -1.3, 0]), txt("2 461 120", 40).move_to([4.7, .1, 0]))))

    def days(self, y=.2, x0=-5.4, w=3.6):
        """Three days from noon to noon as a strip: light by day, dark at night."""
        g = VGroup()
        for k in range(12):
            q = np.cos(TAU * (k + .5) / 4)
            c = "#8a7a3a" if k % 4 in (0, 3) else "#16233f"
            g.add(Rectangle(width=w / 4, height=1.1, stroke_width=0, fill_color=c, fill_opacity=1).move_to([x0 + w / 4 * (k + .5), y, 0]))
        return g

    def p_julian_4(self, t):
        x0, w, y = -5.4, 3.6, .3
        self.show([FadeIn(self.days(y, x0, w))], rt=.6)
        noon = VGroup(*[VGroup(Line([x0 + w * k, y - .8, 0], [x0 + w * k, y + .8, 0], color=VEC, stroke_width=6), txt("noon", 34, VEC).move_to([x0 + w * k, y - 1.15, 0])) for k in range(4)])
        mid = VGroup(*[VGroup(DashedLine([x0 + w * (k + .5), y - .7, 0], [x0 + w * (k + .5), y + .7, 0], color=GREY_A, stroke_width=5), txt("midnight", 34, GREY_A).move_to([x0 + w * (k + .5), y - 1.75, 0])) for k in range(3)])
        t.at("doesn't start at midnight", FadeIn(mid))
        t.at("It starts at noon", FadeIn(noon))
        t.at("They work at night", FadeIn(self.man((x0 + w * .5, y - .5), PI / 2, 1.1)))
        t.at("the date to change", FadeIn(T("one night, one date", 0, 2.0, 44)))

    def p_julian_5(self, t):
        self.show([], rt=.4)
        t.at("ends with point five", FadeIn(T("JD = 2 461 119.5", 0, .8, 66, VEC)))
        t.at("What time of the day", FadeIn(T("What time of the day is it?", 0, -.8, 44)))

    def p_julian_6(self, t):
        x0, w, y = -5.4, 3.6, .3
        self.show([FadeIn(self.days(y, x0, w)), FadeIn(T("midnight", 0, 2.1, 50, VEC))], rt=.6)
        t.at("The count started at noon", FadeIn(VGroup(*[VGroup(Line([x0 + w * k, y - .8, 0], [x0 + w * k, y + .8, 0], color=VEC, stroke_width=6), txt(f"{118 + k}.0", 36, VEC).move_to([x0 + w * k, y - 1.15, 0])) for k in range(4)])))
        t.at("half a day later", FadeIn(VGroup(*[VGroup(DashedLine([x0 + w * (k + .5), y - .7, 0], [x0 + w * (k + .5), y + .7, 0], color=WHITE, stroke_width=5), txt(f"{118 + k}.5", 36).move_to([x0 + w * (k + .5), y - 1.15, 0])) for k in range(3)])))
        t.at("A calendar day starts", FadeIn(T("a calendar day starts with .5", 0, -2.2, 42)))

    def jdf(self, on=None):
        """The formula of Algorithm 14; ``on``: the parts that are lit."""
        P = [r"\mathrm{JD} =", r"367\,Y", r"-\,\mathrm{INT}\!\left\{\frac{7\,[Y+\mathrm{INT}((M+9)/12)]}{4}\right\}", r"+\,\mathrm{INT}\!\left(\frac{275\,M}{9}\right)",
             r"+\,D", r"+\,1\,721\,013.5", r"+\,\frac{h+m/60+s/3600}{24}"]
        a, b = MathTex(*P[:3], font_size=46).move_to([-.3, 1.6, 0]), MathTex(*P[3:], font_size=46).move_to([.2, .1, 0])
        for k, m in enumerate([*a, *b]):
            m.set_color(WHITE if on is None else VEC if k in on else GREY_D)
        return VGroup(a, b)

    def p_julian_7(self, t):
        self.show([HD("from a calendar date to JD")], rt=.4)
        f = self.jdf()
        t.at("There's a formula in your lesson", FadeIn(f))
        t.at("The first part takes", f[0][1].animate.set_color(VEC), FadeIn(T("367 days for each year", 0, -1.6, 42, VEC)))
        t.at("That's too many", FadeIn(T("too many", 0, -2.4, 42)))

    def p_julian_8(self, t):
        self.show([FadeIn(self.jdf((1, 2)))], rt=.6)
        t.at("seven quarters of a day", FadeIn(tex(r"367", size=64).move_to([-3.6, -1.7, 0])), FadeIn(tex(r"-\ \tfrac{7}{4}", size=64, color=VEC).move_to([-1.7, -1.7, 0])))
        t.at("three hundred and sixty five and a quarter", FadeIn(tex(r"=\ 365\tfrac14\ \text{days}", size=64).move_to([1.8, -1.7, 0])))

    def p_julian_9(self, t):
        self.show([FadeIn(self.jdf((3,)))], rt=.6)
        t.at("thirty and a half days", FadeIn(tex(r"\tfrac{275}{9} = 30.6", size=60, color=VEC).move_to([-3.6, -1.6, 0])))
        t.at("Then come the day", FadeIn(T("day, fixed number, time", 2.6, -1.4, 40)))
        t.at("cuts off everything after the point", FadeIn(VGroup(txt("INT: cut after the point", 40, THC), tex(r"\mathrm{INT}(30.6) = 30", size=52, color=THC)).arrange(RIGHT, buff=.6).move_to([0, -2.6, 0])))

    def p_julian_10(self, t):
        self.show([FadeIn(T("20 March 2026, 14:30", 0, 2.35, 44, VEC))], rt=.6)
        rows = (("367 · 2026", "743 542"), ("INT{7 · 2027 / 4}", "− 3 547"), ("INT(275 · 3 / 9)", "91"), ("day", "20"), ("fixed number", "1 721 013.5"), ("14.5 / 24", "0.6042"))
        g = VGroup(*[VGroup(txt(a, 36, GREY_A).move_to([-4.6, 1.5 - .62 * k, 0], aligned_edge=LEFT), txt(b, 38).move_to([3.4 if "." not in b else 3.4 + txt(b[b.index("."):], 38).width, 1.5 - .62 * k, 0], aligned_edge=RIGHT)) for k, (a, b) in enumerate(rows)])
        t.at("You add up the parts", LaggedStart(*[FadeIn(r) for r in g], lag_ratio=.25), rt=2.2)
        t.at("you get about two million", FadeIn(Line([-4.6, -2.0, 0], [4.7, -2.0, 0], stroke_width=4)), FadeIn(txt("JD = 2 461 120.1042", 46, VEC).move_to([0, -2.55, 0])))

    def p_julian_11(self, t):
        self.show([HD("the most common mistake")], rt=.5)
        a = T("14.5 / 24", -3.4, .5, 60, GREEN)
        b = T("2.5 / 24", 3.4, .5, 60, RED)
        t.at("is fourteen point five hours", FadeIn(T("14:30", 0, 1.5, 48)), FadeIn(a))
        t.at("not two point five", FadeIn(b), FadeIn(strike(b.copy().set_opacity(0))))
        t.at("wrong by half a day", FadeIn(T("half a day: the Earth faces the other way", 0, -1.3, 40, RED)))

    def p_julian_12(self, t):
        self.show([HD("count from a closer point")], rt=.5)
        t.at("noon on the first of January", FadeIn(T("1 January 2000, noon", 0, 1.4, 42)))
        t.at("J two thousand", FadeIn(T("J2000.0 = JD 2 451 545.0", 0, .6, 46, VEC)))
        t.at("We subtract it", FadeIn(tex(r"T = \frac{\mathrm{JD} - 2\,451\,545.0}{36\,525}", size=64).move_to([0, -.9, 0])))
        t.at("the number of days in one hundred", FadeIn(T("36 525 days = 100 years", 0, -2.4, 38, GREY_A)))

    def p_julian_13(self, t):
        self.show([], rt=.4)
        t.at("the difference is", FadeIn(tex(r"2\,461\,120.1042 - 2\,451\,545.0 = 9575.1\ \text{days}", size=52).move_to([0, 1.2, 0])))
        t.at("And in hundreds of years", FadeIn(tex(r"T = \frac{9575.1}{36\,525} = 0.262", size=64, color=VEC).move_to([0, -.8, 0])))

    def p_julian_14(self, t):
        self.show([FadeIn(T("Julian date", -3.4, 1.2, 50, VEC)), FadeIn(T("T", 3.4, 1.2, 60, VEC))], rt=.6)
        t.at("a plain count of days", FadeIn(T("a plain count of days", -3.4, .2, 38)))
        t.at("starts at noon", FadeIn(T("starts at noon", -3.4, -.6, 38)))
        t.at("the time since the year two thousand", FadeIn(T("time since 2000", 3.4, .2, 38)))
        t.at("in units of one hundred years", FadeIn(T("in units of 100 years", 3.4, -.6, 38)))

    # ============================================================ 3 a day is not one turn
    def p_star_1(self, t):
        a = ValueTracker(0)
        g = always_redraw(lambda: self.above(a.get_value(), eq=False))
        self.show([FadeIn(g)], rt=.6)
        self.turning(g, a, TAU, t, "one full turn", FadeIn(T("one full turn = ?", 3.4, .2, 50, VEC)), rt=2.5)
        self.stop(g)

    def p_star_2(self, t):
        a = T("24 h", 3.4, 1.1, 60)
        self.show([FadeIn(self.above(0, eq=False))], rt=.5)
        t.at("twenty four hours", FadeIn(a))
        t.at("But the right answer", FadeIn(strike(a)), rt=.5)
        t.at("twenty three hours", FadeIn(T("23 h 56 min 4 s", 3.4, -.2, 56, VEC)))
        t.at("the missing four minutes", FadeIn(T("where are 4 minutes?", 3.4, -1.5, 40)))

    SO = np.array([-4.9, -.3, 0.0])                                  # the Sun
    RO = 6.6                                                         # the radius of the orbit in the picture
    ADV = 24 * D                                                     # one day in the picture (exaggerated)

    def dayscene(self, f, spin, orbit=True):
        """Sun and Earth from above the north. f: the place on the orbit (rad), spin: the angle of the person."""
        o = self.SO + self.RO * np.array([np.cos(f), np.sin(f), 0])
        q = spin
        g = VGroup(DashedLine(self.SO + .75 * unit(o - self.SO), o - .95 * unit(o - self.SO), color=SUN, stroke_width=4))
        g.add(self.globe(o, .85, TOP, q, land=True), self.man(pol(o, .85, q), q, .95, VEC))
        return g

    def sunpic(self):
        w = VMobject(color=GREY_D, stroke_width=4).set_points_as_corners([pol(self.SO, self.RO, x) for x in np.linspace(-26 * D, 28 * D, 60)])
        w.audit_ok = True
        return VGroup(w, Circle(.62, color=SUN, fill_color=SUN, fill_opacity=1).move_to(self.SO))

    F0 = -12 * D

    def p_star_3(self, t):
        s, p = self.dayscene(self.F0, self.F0 + PI), self.sunpic()
        self.show([FadeIn(p[0]), FadeIn(s[1]), FadeIn(T("not to scale", 5.3, -2.85, TS, GREY_B))], rt=.6)
        t.at("is the Sun", FadeIn(p[1]))
        t.at("stands a person", FadeIn(s[2]))
        t.at("exactly above them", FadeIn(s[0]))
        t.at("It's noon", FadeIn(T("noon", -.6, 1.9, 48, SUN)))

    def p_star_4(self, t):
        a = ValueTracker(0)
        g = always_redraw(lambda: self.dayscene(self.F0 + a.get_value() * self.ADV, self.F0 + PI + a.get_value() * TAU))
        self.show([FadeIn(self.sunpic()), FadeIn(g), FadeIn(T("not to scale", 5.3, -2.85, TS, GREY_B))], rt=.4)
        self.turning(g, a, 1, t, "makes one full turn", FadeIn(T("one full turn", -.6, 2.2, 44, VEC)), rt=3.2)
        t.at("the Sun isn't above the person yet", FadeIn(T("not yet noon", -.6, -2.4, 44, SUN)))
        self.stop(g)

    def p_star_5(self, t):
        a = ValueTracker(0)
        f1 = self.F0 + self.ADV
        g = always_redraw(lambda: self.dayscene(f1, self.F0 + PI + a.get_value() * self.ADV))
        self.show([FadeIn(self.sunpic()), FadeIn(g), FadeIn(T("not to scale", 5.3, -2.85, TS, GREY_B))], rt=.4)
        self.turning(g, a, 1, t, "has to turn a bit more", FadeIn(T("a bit more", -.6, 2.3, 44, VEC)), rt=1.8)
        t.at("three hundred and sixty degrees", FadeIn(tex(r"\frac{360^\circ}{365\ \text{days}}", size=54).move_to([-1.6, -2.1, 0])))
        t.at("almost one degree per day", FadeIn(T("≈ 1° per day", 1.7, -2.1, 44, VEC)))
        self.stop(g)

    def p_star_6(self, t):
        self.show([HD("1° takes 4 minutes")], rt=.5)
        b = Rectangle(width=9.6, height=.85, color=SUN, fill_color=SUN, fill_opacity=.5).move_to([-5.6, .9, 0], aligned_edge=LEFT)
        c = Rectangle(width=9.6 * .955, height=.85, color=VEC, fill_color=TC, fill_opacity=.5).set_stroke(TC).move_to([-5.6, -1.0, 0], aligned_edge=LEFT)
        t.at("From noon to noon", FadeIn(b), FadeIn(txt("24 h", 40).move_to(b)))
        t.at("a solar day", FadeIn(txt("solar day, against the Sun", 36, SUN).move_to([-5.6, 1.75, 0], aligned_edge=LEFT)))
        t.at("one full turn", FadeIn(c), FadeIn(txt("23 h 56 min 4 s", 40).move_to(c)))
        t.at("a sidereal day", FadeIn(txt("sidereal day, against the stars", 36, TC).move_to([-5.6, -.15, 0], aligned_edge=LEFT)))
        t.at("has to do with the stars", FadeIn(txt("the gap is drawn too wide", TS, GREY_B).move_to([0, -2.3, 0])))

    def p_star_7(self, t):
        roof = Polygon([-6, -2.6, 0], [-6, -.8, 0], [-4, .5, 0], [-2, -.8, 0], [-2, -2.6, 0], color=GREY_B, fill_color=GREY_D, fill_opacity=1, stroke_width=4)
        self.show([FadeIn(self.stars(50, 8, (-6.8, 0, .8, 2.9))), FadeIn(roof)], rt=.6)
        t.at("a bright star stands", FadeIn(Star(outer_radius=.28, color=VEC, fill_color=VEC, fill_opacity=1).move_to([-4, 1.5, 0])))
        self.lines(t, (("ten in the evening", T("today: 22:00", 3.0, 1.2, 46)), ("four minutes earlier", T("tomorrow: 21:56", 3.0, .2, 46)), ("After one month", T("in a month: 20:00", 3.0, -.8, 46, VEC))))

    def p_star_8(self, t):
        self.show([FadeIn(T("How many turns in one year?", 0, .8, 50))], rt=.6)
        t.at("Three hundred and sixty five", FadeIn(T("365?", 0, -.6, 70, VEC)))

    def p_star_9(self, t):
        o, R = (-3.2, -.4), 1.9
        a = ValueTracker(0)
        self.show([FadeIn(Circle(R, color=GREY_D, stroke_width=6).move_to([*o, 0]))], rt=.5)
        w = always_redraw(lambda: VGroup(Polygon([*o, 0], *[pol(o, R, x) for x in np.linspace(0, a.get_value(), 80)], color=VEC, fill_color=VEC, fill_opacity=.4, stroke_width=3)) if a.get_value() > .01 else VGroup())
        self.add(w)
        t.at("a little bit further", a.animate.set_value(8 * D), FadeIn(T("+ 1° every day", 3.4, 1.3, 44)), rt=1)
        t.at("add up to one extra turn", a.animate(rate_func=linear).set_value(TAU), FadeIn(T("in one year: + 1 turn", 3.4, .4, 44, VEC)), rt=2)
        t.at("So there are about", FadeIn(T("366 turns in 365 days", 3.4, -1.0, 42)))
        self.stop(w)

    def p_star_10(self, t):
        self.show([FadeIn(self.above(0, eq=False))], rt=.6)
        t.at("almost three hundred and sixty one", FadeIn(T("solar day: 360.99°", 3.4, 1.0, 46, VEC)))
        t.at("One turn against the stars", FadeIn(T("one turn: 24 h − 4 min", 3.4, 0, 42)))
        t.at("our still frame", FadeIn(T("ECI goes with the stars", 3.4, -1.2, 40, GREY_A)))

    # ============================================================ 4 the angle of the Earth
    def p_angle_1(self, t):
        a = ValueTracker(.9)
        e = self.above(.9)
        g = always_redraw(lambda: self.above(a.get_value(), eq=False))
        self.show([FadeIn(e[0])], rt=.6)
        t.at("One points to the vernal equinox", FadeIn(e[1]), FadeIn(self.eqname()))
        t.at("The other one goes through Greenwich", FadeIn(e[2]), FadeIn(T("Greenwich", 3.4, .8, 46, GRC)))
        self.remove(e[0], e[2])
        self.add(g, e[1])
        t.at("it turns with the Earth", a.animate(rate_func=linear).set_value(2.6), FadeIn(T("turns with the Earth", 3.4, 0, 40, GRC)), rt=2)
        self.stop(g)

    def p_angle_2(self, t):
        a = ValueTracker(.02)
        g = always_redraw(lambda: self.above(a.get_value(), arc=True))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("what we're looking for", a.animate.set_value(1.1), rt=1.4)
        t.at("so it grows", a.animate(rate_func=linear).set_value(2.2), rt=1.6)
        t.at("We call it theta", FadeIn(tex(r"\theta", size=110, color=THC).move_to([3.4, 1.0, 0])))
        t.at("Greenwich mean sidereal time", FadeIn(self.words(["Greenwich", "mean", "sidereal", "time"], (3.4, -1.0, 0), 38, .2)))
        self.stop(g)

    def p_angle_3(self, t):
        self.show([FadeIn(T("an angle, called a time?", 0, 0, 56, VEC))], rt=.6)

    def p_angle_4(self, t):
        a = ValueTracker(0)
        o = (-3.2, -.4)
        g = always_redraw(lambda: self.dial24(o, 2.0, a.get_value()))
        self.show([FadeIn(g)], rt=.6)
        self.add(g)
        t.at("this angle is its hand", a.animate.set_value(TH * D), rt=1.5)
        self.lines(t, (("A full circle is", T("360° = 24 h", 3.4, 1.2, 50)), ("one hour is fifteen degrees", T("15° = 1 h", 3.4, .2, 50, VEC))))
        t.at("You can write the same", a.animate.set_value(15 * D * 5), rt=1.5)
        self.stop(g)

    def p_angle_5(self, t):
        self.show([HD("the formula gives seconds")], rt=.5)
        t.at("eighty six thousand four hundred", FadeIn(tex(r"24\ \mathrm h = 86\,400\ \mathrm s", size=64).move_to([0, 1.0, 0])))
        t.at("Divide that by three hundred", FadeIn(tex(r"\frac{86\,400\ \mathrm s}{360^\circ} = 240\ \text{seconds per degree}", size=64, color=VEC).move_to([0, -.8, 0])))

    def gform(self, on=None):
        P = [r"\theta =", r"67\,310.548\,41\ \mathrm s", r"+\,(", r"876\,600\ \mathrm h", r"+", r"8\,640\,184.812\,866\ \mathrm s", r")\,T", r"+\,0.093\,104\,T^2 - 6.2\times10^{-6}\,T^3"]
        a, b, c = MathTex(*P[:2], font_size=52).move_to([-2.9, 2.0, 0]), MathTex(*P[2:7], font_size=52).move_to([.2, 1.15, 0]), MathTex(P[7], font_size=52).move_to([.2, .3, 0])
        for k, m in enumerate([*a, *b, *c]):
            m.set_color(WHITE if on is None or k in (0, 2, 4, 6) and on != () else VEC if k in on else GREY_D)
        return VGroup(a, b, c)

    def p_angle_6(self, t):
        f = self.gform()
        self.show([FadeIn(f)], rt=.6)
        t.at("The first number is where", f[0][1].animate.set_color(VEC), FadeIn(T("the start, at J2000.0", 0, -1.0, 42, VEC)))
        t.at("about two hundred and eighty", FadeIn(tex(r"67\,310.5\ \mathrm s\,/\,240 = 280.5^\circ", size=60).move_to([0, -2.1, 0])))

    def p_angle_7(self, t):
        self.show([FadeIn(self.gform((3,)))], rt=.6)
        t.at("the speed of the hand", FadeIn(T("speed of the hand, per 100 years", 0, -.9, 42)))
        t.at("exactly one turn for each day", FadeIn(tex(r"876\,600\ \mathrm h = 36\,525 \times 24\ \mathrm h", size=60, color=VEC).move_to([0, -2.0, 0])))

    def p_angle_8(self, t):
        self.show([FadeIn(self.gform((5,)))], rt=.6)
        t.at("If you divide it", FadeIn(tex(r"\frac{8\,640\,185\ \mathrm s}{86\,400\ \mathrm s} = 100.0", size=60, color=VEC).move_to([0, -1.1, 0])))
        t.at("It's our extra turn", FadeIn(T("one extra turn for each year", 0, -2.5, 42)))

    def p_angle_9(self, t):
        self.show([FadeIn(self.gform((7,)))], rt=.6)
        t.at("less than one hundredth", FadeIn(tex(r"0.093\,104 \times 0.262^2 = 0.006\ \mathrm s", size=56, color=VEC).move_to([0, -1.1, 0])))
        t.at("a slow motion of the vernal equinox", FadeIn(T("the equinox moves, slowly", 0, -2.2, 40)))

    def p_angle_10(self, t):
        self.show([FadeIn(T("T = 0.2622", 0, 2.2, 46))], rt=.5)
        self.lines(t, (("eight hundred and thirty million", tex(r"\theta = 829\,621\,353\ \mathrm s", size=60).move_to([0, 1.1, 0])),
                       ("nine thousand six hundred", tex(r"= 9602\ \text{turns} + 8\,553\ \mathrm s", size=60).move_to([0, 0, 0])),
                       ("What's left", tex(r"8\,553\ \mathrm s\,/\,240 = 35.6^\circ", size=72, color=THC).move_to([0, -1.5, 0]))))

    def p_angle_11(self, t):
        self.show([FadeIn(tex(r"\theta = 35.6^\circ", size=90, color=THC).move_to([0, .8, 0]))], rt=.6)
        t.at("Is there a way to check it", FadeIn(T("a check without a computer?", 0, -.9, 46)))

    def withsun(self):
        o = (-3.2, -.4)
        return VGroup(Circle(.42, color=SUN, fill_color=SUN, fill_opacity=1).move_to([.55, -.4, 0]), txt("Sun", 34, SUN).move_to([.55, .35, 0]))

    def p_angle_12(self, t):
        self.show([FadeIn(self.above(1.0, green=False, L=1.75)), FadeIn(self.eqname(L=1.75))], rt=.6)
        t.at("the first day of spring", FadeIn(T("20 March", 3.9, 1.8, 48, VEC)))
        t.at("the Sun stands almost", FadeIn(self.withsun()))
        g = VGroup(self.above(0, eq=False), arrow2(pol((-3.2, -.4), 0, 0), pol((-3.2, -.4), 1.55 * 1.75, 0), VEC, 8, .26))
        t.at("Greenwich points toward the Sun", FadeIn(g), FadeIn(T("noon", 3.9, .8, 46)))
        t.at("theta must be about zero", FadeIn(tex(r"\theta \approx 0", size=72, color=THC).move_to([3.9, -.4, 0])))

    def p_angle_13(self, t):
        a = ValueTracker(.02)
        g = always_redraw(lambda: self.above(a.get_value(), arc=True))
        self.show([FadeIn(g)], rt=.5)
        self.turning(g, a, 37.5 * D, t, "two and a half hours", FadeIn(T("2.5 hours later", 3.5, 1.7, 42)), rt=1.8)
        t.at("thirty seven and a half", FadeIn(tex(r"2.5 \times 15^\circ = 37.5^\circ", size=60).move_to([3.5, .7, 0])))
        t.at("We've got thirty five", FadeIn(tex(r"\theta = 35.6^\circ", size=66, color=THC).move_to([3.5, -.4, 0])))
        t.at("the Sun isn't an even clock", FadeIn(T("the Sun isn't quite even", 3.5, -1.5, 36, SUN)))
        t.at("Please do such a check", FadeIn(T("always check roughly first", 3.5, -2.3, 36, VEC)))
        self.stop(g)

    def p_angle_14(self, t):
        self.show([FadeIn(self.above(TH * D, arc=True)), FadeIn(self.eqname())], rt=.6)
        t.at("the angle from the vernal equinox", FadeIn(T("equinox to Greenwich", 3.4, 1.3, 42, THC)))
        t.at("It comes from U T one", FadeIn(T("from UT1, one formula", 3.4, .4, 40)))
        t.at("Throw away the full turns", FadeIn(T("remove the full turns", 3.4, -.5, 40)))
        t.at("divide the seconds", FadeIn(T("seconds / 240 = degrees", 3.4, -1.4, 34)))

    # ============================================================ 5 from the stars to the ground
    def axes3(self, v, th=0.0, L=1.55, which="xyz", color=VEC, size=46):
        g = VGroup()
        c, s = np.cos(th), np.sin(th)
        for k, d in enumerate(((c, s, 0), (-s, c, 0), (0, 0, 1))):
            if "xyz"[k] in which:
                d = np.array(d, float)
                g.add(arrow2(v.p(d), v.p(L * d), color, 8, .24) if (d @ v.toward) > -.35 else arrow2(v.p(1.08 * d), v.p(L * d), color, 8, .24))
                m = tex((XH, YH, ZH)[k], size=size, color=color)
                place_label(m, v.p(L * d), v.raw(d), .1)
                g.add(m)
        return g

    def v3(self, az=25, el=25):
        return View(az, el).at((-3.2, -.6), 1.5)

    def p_ground_1(self, t):
        v = self.v3()
        a = ValueTracker(.35)
        g = always_redraw(lambda: self.world(v.o, v.s, v, a.get_value()))
        self.show([FadeIn(g)], rt=.6)
        self.add(g)
        t.at("The first one is E C I", FadeIn(self.axes3(v)), FadeIn(T("ECI", 3.4, 1.7, 56, VEC)), FadeIn(T("stands still", 3.4, 1.0, 38, VEC)))
        x = always_redraw(lambda: self.axes3(v, a.get_value(), 1.4, "xy", GRC))
        t.at("The second one is glued", FadeIn(x), rt=.5)
        self.add(x)
        t.do(a.animate(rate_func=linear).set_value(.9), rt=1.5)
        t.at("It's called E C E F", FadeIn(T("ECEF", 3.4, -.4, 56, GRC)))
        t.at("Earth centred", FadeIn(T("Earth-centred, Earth-fixed", 3.4, -1.1, 36, GRC)))
        self.stop(g, x)

    def merid(self, v, th, color=GRC):
        d = np.array([np.cos(th), np.sin(th), 0])
        return self.space_path(v, [np.cos(x) * d + np.sin(x) * AZ_ for x in np.linspace(-PI / 2, PI / 2, 60)], color, 6, .999)

    def p_ground_2(self, t):
        v = self.v3(35, 25)
        self.show([FadeIn(self.world(v.o, v.s, v, 0))], rt=.6)
        t.at("goes through Greenwich", FadeIn(self.merid(v, 0)), FadeIn(T("x: Greenwich", 3.4, 1.4, 42, GRC)))
        t.at("the point on the equator", FadeIn(self.axes3(v, 0, 1.5, "x", GRC)), FadeIn(Dot(v.p(AX_), radius=.12, color=VEC)))
        t.at("The z axis is the same", FadeIn(self.axes3(v, 0, 1.5, "z", GRC)), FadeIn(T("z: North Pole", 3.4, .5, 42, GRC)))
        t.at("And y is ninety degrees", FadeIn(self.axes3(v, 0, 1.5, "y", GRC)), FadeIn(T("y: 90° further east", 3.4, -.4, 42, GRC)))

    def p_ground_3(self, t):
        v = self.v3(58, 20)
        d = np.array([np.cos(40 * D) * np.cos(-4 * D), np.cos(40 * D) * np.sin(-4 * D), np.sin(40 * D)])
        self.show([FadeIn(self.world(v.o, v.s, v, 0))], rt=.6)
        t.at("your field has three numbers", FadeIn(Dot(v.p(d), radius=.13, color=VEC)), FadeIn(T("your field: fixed numbers", 3.5, 1.2, 38, VEC)))
        t.at("a satellite is above", FadeIn(DashedLine(v.p(d), v.p(1.55 * d), color=GREY_A, stroke_width=5)), FadeIn(sat(v.p(1.62 * d), 1.2, .3)), FadeIn(T("above = same direction", 3.5, .2, 38)))
        t.at("So we need the position", FadeIn(T("we need its ECEF position", 3.5, -.9, 36, GRC)))

    def p_ground_4(self, t):
        a = ValueTracker(0)
        o = np.array([-3.6, -.9, 0])
        fr = always_redraw(lambda: VGroup(*[arrow2(o, pol(o, 2.5, a.get_value() + q), GRC, 7) for q in (0, PI / 2)]))
        self.show([FadeIn(VGroup(*[arrow2(o, pol(o, 2.5, q), VEC, 7) for q in (0, PI / 2)])), FadeIn(arrow2(o, pol(o, 2.7, 1.0), RC, 9)), FadeIn(tex(R_, size=56, color=RC).move_to(pol(o, 3.0, 1.0)))], rt=.6)
        t.at("Only the frame turns", FadeIn(fr), rt=.4)
        self.add(fr)
        t.do(a.animate.set_value(TH * D), rt=1.6)
        t.at("So the position in E C E F", FadeIn(self.num([R_ + r"_{E}", "=", r"R_3(\theta)", r"\,", R_ + r"_{I}"], {0: GRC, 2: THC, 4: VEC}, 66, (3.4, 1.5))),
             FadeIn(tex(r"R_3(\theta)=\begin{bmatrix}\cos\theta&\sin\theta&0\\-\sin\theta&\cos\theta&0\\0&0&1\end{bmatrix}", size=46, color=THC).move_to([3.4, -.5, 0])),
             FadeIn(T("I: ECI, E: ECEF", 3.4, -2.2, 34, GREY_A)))
        self.stop(fr)

    SA = 1.55 * 1.55                                                 # where the satellite is in the view from above

    def aboves(self, th, **kw):
        return VGroup(self.above(th, **kw), sat([-3.2 + self.SA, -.4, 0], 1.3, PI / 2))

    def p_ground_5(self, t):
        self.show([FadeIn(self.above(TH * D, green=False)), FadeIn(self.eqname().shift(.55 * DOWN))], rt=.6)
        t.at("seven thousand kilometres", FadeIn(sat([-3.2 + self.SA, -.4, 0], 1.3, PI / 2)))
        t.at("In E C I, its numbers", FadeIn(self.num([R_ + r"_I", "=", r"\begin{bmatrix}7000\\0\\0\end{bmatrix}", r"\ \mathrm{km}"], {0: VEC}, 56, (3.5, 1.0))))
        t.at("And theta is", FadeIn(tex(r"\theta = 35.6^\circ", size=64, color=THC).move_to([3.5, -1.2, 0])), FadeIn(self.above(TH * D, arc=True)[2:]))

    def p_ground_6(self, t):
        self.show([FadeIn(self.aboves(TH * D, arc=True))], rt=.6)
        t.at("to the east of Greenwich", FadeIn(T("east?", 2.0, .5, 54)))
        t.at("or to the west", FadeIn(T("or west?", 4.9, .5, 54)))

    def p_ground_7(self, t):
        a = ValueTracker(0)
        g = always_redraw(lambda: self.aboves(a.get_value(), arc=True))
        self.show([FadeIn(g)], rt=.5)
        self.turning(g, a, TH * D, t, "Greenwich has already turned", FadeIn(T("the Earth turns east", 3.5, .9, 42, GRC)), rt=2)
        t.at("the satellite must be in the west", FadeIn(T("so the satellite is west", 3.5, -.2, 42, VEC)))
        self.stop(g)

    def p_ground_8(self, t):
        v = View(-20, 15).at((-3.5, -.45), 1.75)                      # in the frame of the Earth
        q = np.array([XE, YE, 0]) / 7000
        self.show([FadeIn(self.world(v.o, v.s, v, 0)), FadeIn(self.merid(v, 0))], rt=.6)
        t.at("x is seven thousand", FadeIn(tex(r"x = 7000\cos 35.6^\circ = 5689\ \mathrm{km}", size=44).move_to([3.1, 1.6, 0])))
        t.at("y is minus seven thousand", FadeIn(tex(r"y = -7000\sin 35.6^\circ = -4079\ \mathrm{km}", size=44).move_to([3.1, .7, 0])))
        t.at("thirty five point six degrees west", FadeIn(sat(v.p(1.1 * q), 1.1, .2)), FadeIn(T("35.6° west", 3.2, -.6, 50, VEC)))
        t.at("over the Atlantic Ocean", FadeIn(T("over the Atlantic", 3.2, -1.5, 40)))

    def p_ground_9(self, t):
        v = View(10, 15).at((-3.5, -.45), 1.75)
        q, w = np.array([XE, YE, 0]) / 7000, np.array([XE, -YE, 0]) / 7000
        self.show([FadeIn(self.world(v.o, v.s, v, 0)), FadeIn(sat(v.p(1.1 * q), 1.0, .2)), HD("the sign of the angle")], rt=.6)
        t.at("If you turn the wrong way", FadeIn(tex(r"R_3(-\theta)", size=64, color=RED).move_to([3.4, 1.2, 0])))
        x = sat(v.p(1.1 * w), 1.0, .2)
        t.at("over Africa", FadeIn(x), FadeIn(strike(x)), FadeIn(T("35.6° east: Africa", 3.4, .1, 42, RED)))
        t.at("test the direction", FadeIn(T("test it with a drawing", 3.4, -1.3, 42, VEC)))

    def p_ground_10(self, t):
        self.show([FadeIn(self.above(TH * D, arc=True))], rt=.6)
        t.at("One turn about z", FadeIn(self.num([R_ + r"_{E}", "=", r"R_3(\theta)", r"\,", R_ + r"_{I}"], {0: GRC, 2: THC, 4: VEC}, 66, (3.4, .9))), FadeIn(T("stars to ground", 3.4, .1, 36, GREY_A)))
        t.at("the way back is the transpose", FadeIn(self.num([R_ + r"_{I}", "=", r"R_3(\theta)^T", r"\,", R_ + r"_{E}"], {0: VEC, 2: THC, 4: GRC}, 66, (3.4, -1.1))), FadeIn(T("ground to stars", 3.4, -1.9, 36, GREY_A)))

    # ============================================================ 6 the velocity
    V_ = r"\mathbf v"

    def p_speed_1(self, t):
        self.show([HD("from the stars to the ground")], rt=.4)
        t.at("turn it with the same matrix", FadeIn(self.num([self.V_ + r"_{E}", r"\overset{?}{=}", r"R_3(\theta)", r"\,", self.V_ + r"_{I}"], {0: GRC, 2: THC, 4: VEC}, 90, (0, .5))))
        t.at("Is that enough", FadeIn(T("Is that enough?", 0, -1.3, 48, VEC)))

    def tv(self, a, arrow=True, sweep=0.0):
        """The television satellite from above the north, to scale."""
        o, k = np.array([-3.3, -.4, 0]), 2.25 / GEO_R
        c = Circle(2.25, color=GREY_D, stroke_width=4).move_to(o)
        p = pol(o, 2.25, a)
        g = VGroup(c, self.globe(o, RE * k, TOP, a, 45, land=True), DashedLine(pol(o, RE * k, a), pol(o, 2.0, a), color=GREY_B, stroke_width=4), sat(p, 1.1, a + PI / 2))
        if arrow:
            g.add(arrow2(p, p + 1.25 * np.array([-np.sin(a), np.cos(a), 0]), VC, 9, .26))
        return g

    def p_speed_2(self, t):
        a = ValueTracker(.3)
        g = always_redraw(lambda: self.tv(a.get_value(), False))
        self.show([FadeIn(g)], rt=.6)
        self.add(g)
        t.at("forty two thousand kilometres", FadeIn(T("42 164 km", 3.4, 1.4, 50)))
        self.turning(g, a, 1.9, t, "It needs exactly as long", FadeIn(T("one round = one turn", 3.4, .5, 42)), rt=2.5)
        t.at("your dish on the roof", FadeIn(T("the dish never moves", 3.4, -.6, 42, VEC)))
        self.stop(g)

    def p_speed_3(self, t):
        self.show([FadeIn(self.tv(.5))], rt=.6)
        t.at("with three kilometres per second", FadeIn(T("still frame: 3.07 km/s", 3.4, 1.0, 42, VC)))
        t.at("Its velocity is zero", FadeIn(T("from the ground: 0", 3.4, -.2, 46, GRC)))

    def p_speed_4(self, t):
        self.show([HD("only turned")], rt=.4)
        o = [-4.0, -.6, 0]
        t.at("only turns an arrow", FadeIn(arrow2(o, pol(o, 2.3, 1.9), VEC, 10)), FadeIn(arrow2(o, pol(o, 2.3, 1.9 - TH * D), GRC, 10)), FadeIn(T("same length", -3.7, -1.4, 38)))
        t.at("you still have three kilometres", FadeIn(T("3.07 km/s", 3.0, 1.0, 56, GRC)))
        t.at("a satellite that stands still", FadeIn(T("but it must be 0", 3.0, -.1, 48, RED)))
        t.at("something is missing", FadeIn(T("something is missing", 3.0, -1.5, 42, VEC)))

    def veq(self, y=.9, size=66):
        return self.num([self.V_ + r"_{\text{at rest}}", "=", self.V_ + r"_{\text{turning}}", "+", r"\boldsymbol\omega\times\mathbf r"], {0: VEC, 2: GRC, 4: VC}, size, (0, y))

    def p_speed_5(self, t):
        f = self.veq()
        self.show([HD("the rule from the carousel")], rt=.5)
        t.at("What the person at rest sees", FadeIn(f[0:2]))
        t.at("what the turning person sees", FadeIn(f[2]))
        t.at("plus omega cross the arrow", FadeIn(f[3:]))
        t.at("the carousel is the Earth", FadeIn(self.world((-2.2, -1.5), .95, View(20, 25))), FadeIn(arrow2([-2.2, -.55, 0], [-2.2, .1, 0], VC, 8, .2)), FadeIn(sat([1.9, -1.3, 0], 1.3)), FadeIn(arrow2([-1.25, -1.5, 0], [1.3, -1.35, 0], RC, 7)))

    def p_speed_6(self, t):
        self.show([FadeIn(self.veq(1.8, 60))], rt=.6)
        t.at("the length of one turn", FadeIn(tex(r"\omega = \frac{360^\circ}{23\ \mathrm h\ 56\ \mathrm{min}\ 4\ \mathrm s} = 7.292\times10^{-5}\ \mathrm{rad/s}", size=50).move_to([0, .4, 0])))
        t.at("omega times the distance", FadeIn(tex(r"\omega\, r = 7.292\times10^{-5} \times 42\,164\ \mathrm{km} = 3.07\ \mathrm{km/s}", size=50, color=VC).move_to([0, -1.0, 0])))
        t.at("So the still observer sees", FadeIn(tex(r"3.07 = 0 + 3.07", size=64, color=VEC).move_to([0, -2.3, 0])))

    def p_speed_7(self, t):
        self.show([HD("one more trap")], rt=.5)
        t.at("in the same frame", FadeIn(self.veq(1.1, 60)), FadeIn(T("every arrow in the same frame", 0, .1, 42, VEC)))
        a = self.num([self.V_ + r"_I", "+", r"\boldsymbol\omega\times", R_ + r"_E"], {0: VEC, 3: GRC}, 64, (0, -1.1))
        t.at("If the velocity is in E C I", FadeIn(a))
        t.at("But they mean nothing", FadeIn(strike(a)), FadeIn(T("three numbers without a meaning", 0, -2.3, 38, RED)))

    def p_speed_8(self, t):
        self.show([], rt=.4)
        t.at("only has to be turned", FadeIn(T("position", -4.2, 1.0, 46, RC)), FadeIn(T("turn it", 1.6, 1.0, 46)))
        t.at("A velocity has to be turned", FadeIn(T("velocity", -4.2, -.5, 46, VC)), FadeIn(T("turn it", .2, -.5, 46)))
        t.at("omega cross r", FadeIn(tex(r"\text{and}\quad\boldsymbol\omega\times\mathbf r", size=60, color=VC).move_to([3.9, -.5, 0])))

    # ============================================================ 7 what we've left out
    def p_honest_1(self, t):
        self.show([FadeIn(self.above(TH * D, arc=True))], rt=.6)
        t.at("Is the real Earth that simple", FadeIn(T("Is it that simple?", 3.4, .2, 50, VEC)))

    def top3(self, o, a, k=1.0):
        """A spinning top whose axis goes around a cone. a: the angle on the cone."""
        v = View(0, 9).at(o, k)
        e = np.array([np.sin(17 * D) * np.cos(a), np.sin(17 * D) * np.sin(a), np.cos(17 * D)])
        u = unit(np.cross(e, [0, 1, 0]))
        w = np.cross(e, u)
        ring = lambda h, r: [v.p(h * e + r * (np.cos(q) * u + np.sin(q) * w)) for q in np.linspace(0, TAU, 40)]
        tip = v.p([0, 0, 0])
        rim = ring(1.1, .95)
        d = v.raw(e)
        n = unit(np.array([-d[1], d[0], 0]))
        i, j = max(range(40), key=lambda q: rim[q] @ n), min(range(40), key=lambda q: rim[q] @ n)
        g = VGroup(Polygon(tip, rim[i], rim[j], color=THC, fill_color="#8a5a2a", fill_opacity=1, stroke_width=4), Polygon(*rim, color=THC, fill_color="#b9803e", fill_opacity=1, stroke_width=4),
                   Line(v.p(1.1 * e), v.p(2.0 * e), color=GREY_A, stroke_width=10))
        c = VMobject(color=VEC, stroke_width=5).set_points_as_corners([v.p([2.05 * np.sin(17 * D) * np.cos(q), 2.05 * np.sin(17 * D) * np.sin(q), 2.05 * np.cos(17 * D)]) for q in np.linspace(0, TAU, 60)])
        c.audit_ok = True
        return VGroup(c, g)

    TILT = 23.5 * D

    def cone(self, a, o=(3.2, -.5), k=1.2, names=True):
        """The Earth with its axis on the cone of precession (seen from the side of the ecliptic)."""
        v = View(0, 18).at(o, k)
        e = np.array([np.sin(self.TILT) * np.cos(a), np.sin(self.TILT) * np.sin(a), np.cos(self.TILT)])
        p = self.plate(v, e, 1.0, 1.35, LAND, .5)
        c = VMobject(color=VEC, stroke_width=5).set_points_as_corners([v.p([2.0 * np.sin(self.TILT) * np.cos(q), 2.0 * np.sin(self.TILT) * np.sin(q), 2.0 * np.cos(self.TILT)]) for q in np.linspace(0, TAU, 60)])
        c.audit_ok = True
        return VGroup(p[0], Circle(k, color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(v.o), p[1], c, Line(v.p(e), v.p(2.0 * e), color=GREY_A, stroke_width=9), Line(v.p(-1.0 * e), v.p(-1.4 * e), color=GREY_A, stroke_width=9))

    def p_honest_2(self, t):
        a = ValueTracker(PI / 2)
        g = always_redraw(lambda: self.top3((-3.3, -2.2), a.get_value(), 1.75))
        self.show([HD("a slow circle")], rt=.3)
        t.at("a spinning top", FadeIn(g), FadeIn(Line([-5.3, -2.25, 0], [-1.3, -2.25, 0], color=GREY_B, stroke_width=5)), rt=.6)
        self.add(g)
        t.at("goes around in a slow circle", a.animate(rate_func=linear).set_value(TAU + PI / 2), rt=2.4)
        self.stop(g)
        b = ValueTracker(0)
        c = always_redraw(lambda: self.cone(b.get_value()))
        t.at("The axis of the Earth", FadeIn(c), rt=.6)
        self.add(c)
        t.at("goes around once", b.animate(rate_func=linear).set_value(-PI * 1.2), FadeIn(T("26 000 years", 3.2, -2.6, 42, VEC)), rt=2)
        self.stop(c)

    def p_honest_3(self, t):
        self.show([FadeIn(self.cone(-.6, (-3.4, -.6), 1.35)), FadeIn(T("precession", 3.3, 1.5, 54, VEC))], rt=.6)
        t.at("fifty arc seconds per year", FadeIn(T("50″ per year", 3.3, .3, 50)))
        t.at("One degree has", FadeIn(T("1° = 3600″", 3.3, -.9, 44, GREY_A)))

    def p_honest_4(self, t):
        o, k = np.array([-3.3, -.6, 0]), 1.0
        q = np.linspace(0, PI, 400)
        w = VMobject(color=THC, stroke_width=6).set_points_as_corners([o + [2.6 * np.cos(x), (2.0 + .13 * np.sin(22 * x)) * np.sin(x) + .13 * np.sin(22 * x) * (1 - np.sin(x)), 0] for x in q])
        self.show([FadeIn(VMobject(color=GREY_D, stroke_width=5).set_points_as_corners([o + [2.6 * np.cos(x), 2.0 * np.sin(x), 0] for x in q]))], rt=.5)
        t.at("a small nodding", Create(w), rt=2)
        t.at("eighteen point six years", FadeIn(T("period: 18.6 years", 3.4, .6, 42)))
        t.at("it's called nutation", FadeIn(T("nutation", 3.4, 1.7, 54, THC)))
        t.at("by up to seventeen", FadeIn(T("up to 17″", 3.4, -.5, 46)), FadeIn(T("drawn too large", -3.3, -1.5, TS, GREY_B)))

    def p_honest_5(self, t):
        o = np.array([-3.3, -.1, 0])
        self.show([FadeIn(VGroup(*[Circle(r, color=GREY_D, stroke_width=4).move_to(o) for r in (.7, 1.4, 2.1)])), FadeIn(Dot(o, radius=.12, color=GRC)), FadeIn(T("North Pole on the map", -3.3, -2.75, TS, GRC))], rt=.6)
        q = np.linspace(0, 5 * TAU, 500)
        s = VMobject(color=VEC, stroke_width=5).set_points_as_corners([o + (.7 + 1.3 * x / q[-1]) * np.array([np.cos(x), np.sin(x), 0]) for x in q])
        t.at("the pole wanders around", Create(s), rt=2.5)
        t.at("by up to nine metres", FadeIn(T("up to 9 m", 3.4, .5, 48)))
        t.at("called polar motion", FadeIn(T("polar motion", 3.4, 1.6, 54, VEC)))
        t.at("you look it up in a table", FadeIn(T("measured, in a table", 3.4, -.6, 40, GREY_A)))

    def p_honest_6(self, t):
        g, ar = self.flow([("precession",), ("nutation",), ("turn of", "the Earth"), ("polar", "motion")], .5, [VEC, THC, GRC, RC], 2.35, 32)
        for k in range(4):
            g[k].move_to([-4.95 + 3.3 * k, .5, 0])
        ar = VGroup(*[arrow2(g[k].get_right() + .08 * RIGHT, g[k + 1].get_left() + .08 * LEFT, WHITE) for k in range(3)])
        self.show([HD("from the stars to the ground")], rt=.5)
        self.lines(t, (("Precession", g[0]), ("nutation", VGroup(ar[0], g[1])), ("the turn of the Earth", VGroup(ar[1], g[2])), ("and polar motion", VGroup(ar[2], g[3]))), .5)
        t.at("We keep only the turn", *[x for m in (g[0], g[1], g[3]) for x in (m[0].animate.set_stroke(opacity=.3), m[1].animate.set_opacity(.35))], FadeIn(T("we keep only this one", 1.65, -1.2, 40, GRC)))
        t.at("with a mean angle", FadeIn(T("with the mean angle", 1.65, -1.9, 36, GREY_A)))

    def p_honest_7(self, t):
        self.show([FadeIn(T("How much does it cost us?", 0, 1.4, 48))], rt=.6)
        t.at("in the frame of the year", FadeIn(T("position: frame of 2000", 0, .1, 42, VEC)))
        t.at("in the year twenty twenty five", FadeIn(T("used in 2025", 0, -.9, 42, GRC)))

    def p_honest_8(self, t):
        self.show([FadeIn(tex(r"50'' \times 25 = 1250'' = 0.35^\circ", size=64).move_to([0, 1.2, 0]))], rt=.6)
        t.at("At seven thousand kilometres", FadeIn(tex(r"0.35^\circ \text{ at } 7000\ \mathrm{km} \to 42\ \mathrm{km}", size=64, color=VEC).move_to([0, -.1, 0])))
        t.at("a lot more than the other two", FadeIn(T("nutation: 17″    polar motion: below 1″", 0, -1.7, 38, GREY_A)))

    def p_honest_9(self, t):
        self.show([HD("is it good enough?")], rt=.5)
        self.lines(t, (("for a curve on a map", T("learning, a line on a map: yes", 0, 1.0, 44, GREEN)), ("For a radar", T("tracking a real satellite: no", 0, -.1, 44, RED)), ("Then you take a tested library", T("then: a tested library with the full chain", 0, -1.4, 40, VEC))))

    def p_honest_10(self, t):
        self.show([HD("what our simple way leaves out")], rt=.5)
        self.lines(t, (("leaves out precession", T("precession:  0.35° after 25 years", 0, .9, 46, VEC)), ("nutation", T("nutation:  up to 17″", 0, -.2, 42)), ("and polar motion", T("polar motion:  up to 9 m", 0, -1.3, 42))))

    # ============================================================ 8 the Earth is not a ball
    EO, EA, EB = np.array([-3.4, -.9, 0.0]), 2.75, 1.9               # the flat Earth of the pictures

    def pt(self, u, h=0.0):
        """A point of the ellipse (parameter u), moved up by h along the normal; and the direction up."""
        n = unit(np.array([self.EB * np.cos(u), self.EA * np.sin(u), 0]))
        return self.EO + np.array([self.EA * np.cos(u), self.EB * np.sin(u), 0]) + h * n, n

    def flat(self, full=False, axes=True):
        q = np.linspace(-.25 if not full else 0, PI + .25 if not full else TAU, 120)
        P = [self.pt(u)[0] for u in q]
        g = VGroup(Polygon(*P, color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=5))
        if axes:
            g.add(Line(self.EO + [-3.0, 0, 0], self.EO + [3.0, 0, 0], color=GREY_B, stroke_width=4), Line(self.EO + [0, -.4, 0], self.EO + [0, 3.0, 0], color=GREY_B, stroke_width=4))
        for m in g:
            m.audit_ok = True
        return g

    U = 42 * D

    def p_shape_1(self, t):
        v = self.v3(20, 25)
        d = np.array([np.cos(48 * D) * np.cos(20 * D), np.cos(48 * D) * np.sin(20 * D), np.sin(48 * D)])
        self.show([FadeIn(self.world(v.o, v.s, v, 0))], rt=.6)
        t.at("a longitude and a height", FadeIn(Dot(v.p(d), radius=.13, color=VEC)))
        t.at("The longitude is easy", FadeIn(self.merid(v, 0)), FadeIn(self.merid(v, 20 * D, VEC)), FadeIn(self.fan3(v, AX_, AY_, 20 * D, 1.01, THC, 10)), FadeIn(T("longitude: from Greenwich", 3.5, .8, 34, THC)))
        t.at("But what is the latitude", FadeIn(T("latitude: ?", 3.5, -.5, 50, VEC)))

    def p_shape_2(self, t):
        o = np.array([-3.3, -.4, 0])
        self.show([FadeIn(self.world(o, 2.0, View(20, 0)))], rt=.6)
        t.at("twenty one kilometres closer", FadeIn(self.span(o, o + [0, 2.0, 0], VEC)), FadeIn(self.span(o, o + [2.0, 0, 0], RC)), FadeIn(T("pole: 6357 km", 3.4, 1.5, 42, VEC)), FadeIn(T("equator: 6378 km", 3.4, .7, 42, RC)))
        t.at("one part in three hundred", FadeIn(T("flat by 1 / 298", 3.4, -.4, 44)))
        t.at("a ball of thirty centimetres", FadeIn(T("a ball of 30 cm: 0.5 mm", 3.4, -1.6, 38, GREY_A)))

    def p_shape_3(self, t):
        self.show([FadeIn(self.flat(True)), FadeIn(T("drawn far too flat", -3.4, 2.4, TS, GREY_B))], rt=.6)
        t.at("an ellipsoid", FadeIn(T("ellipsoid", 3.5, 1.4, 50)))
        t.at("W G S eighty four", FadeIn(T("WGS-84", 3.5, .3, 60, VEC)))
        t.at("G P S uses it too", FadeIn(T("a = 6378.137 km", 3.5, -.8, 38, GREY_A)), FadeIn(T("b = 6356.752 km", 3.5, -1.4, 38, GREY_A)))

    def place(self):
        return Dot(self.pt(self.U)[0], radius=.13, color=VEC)

    def arcat(self, c, r, a, color, s):
        return VGroup(VMobject(color=color, stroke_width=7).set_points_as_corners([pol(c, r, x) for x in np.linspace(0, a, 30)]), tex(s, size=50, color=color).move_to(pol(c, r + .32, a / 2)))

    def centric(self):
        p = self.pt(self.U)[0]
        a = np.arctan2(*(p - self.EO)[1::-1])
        return VGroup(Line(self.EO, p, color=RC, stroke_width=7), self.arcat(self.EO, .8, a, RC, r"\phi'"))

    def detic(self, out=1.0):
        p, n = self.pt(self.U)
        x = p[0] - (p[1] - self.EO[1]) / n[1] * n[0]                  # where the normal meets the equator
        return VGroup(Line([x, self.EO[1], 0], p + out * n, color=VEC, stroke_width=7), self.arcat((x, self.EO[1]), .55, np.arctan2(n[1], n[0]), VEC, r"\phi"))

    def p_shape_4(self, t):
        self.show([FadeIn(self.flat()), FadeIn(T("drawn far too flat", -3.4, 2.55, TS, GREY_B))], rt=.6)
        t.at("Take a place on the ground", FadeIn(self.place()))
        c = self.centric()
        t.at("You can draw a line", Create(c[0]))
        t.at("The angle of this line", FadeIn(c[1]))
        t.at("the geocentric latitude", FadeIn(T("geocentric latitude", 3.6, .8, 44, RC)), FadeIn(T("line from the centre", 3.6, .1, 36, GREY_A)))

    def p_shape_5(self, t):
        self.show([FadeIn(self.flat()), FadeIn(self.place()), FadeIn(T("drawn far too flat", -3.4, 2.55, TS, GREY_B))], rt=.6)
        p, n = self.pt(self.U)
        q = np.array([-n[1], n[0], 0])
        d = self.detic()
        t.at("stand at this place", FadeIn(Line(p - 1.0 * q, p + 1.0 * q, color=GREY_A, stroke_width=5)), FadeIn(self.man(p, np.arctan2(n[1], n[0]), 1.1)))
        t.at("at a right angle to the ground", Create(d[0]))
        t.at("it misses the centre", FadeIn(Dot(self.EO, radius=.11, color=RC)))
        t.at("Its angle above the equator", FadeIn(d[1]))
        t.at("the geodetic latitude", FadeIn(T("geodetic latitude", 3.6, .8, 44, VEC)), FadeIn(T("straight up", 3.6, .1, 36, GREY_A)))

    def both(self):
        return VGroup(self.flat(), self.centric(), self.detic(), self.place())

    def p_shape_6(self, t):
        self.show([FadeIn(VGroup(self.flat(), self.centric()[0], self.detic()[0], self.place()))], rt=.6)
        t.at("in your phone", FadeIn(T("Which one is on the map?", 3.5, .4, 36)))

    def p_shape_7(self, t):
        self.show([FadeIn(VGroup(self.flat(), self.detic(), self.place())), FadeIn(T("geodetic", 3.6, 1.1, 54, VEC))], rt=.6)
        t.at("up is what counts", FadeIn(T("up is what counts", 3.6, 0, 42)))

    def p_shape_8(self, t):
        ax, P = self.chart((-5.6, -2.1), 6.4, 4.0, (0, 90), (0, .22), "latitude", "geodetic − geocentric")
        tk = VGroup(*[txt(f"{x}°", 30, GREY_B).move_to(P(x, 0) + [0, -.8 if x == 90 else -.35, 0]) for x in (0, 45)])
        c = self.curve(P, LAT_D[::9], DLAT[::9], VEC)
        self.show([FadeIn(ax), FadeIn(tk)], rt=.6)
        t.at("At the equator and at the poles", Create(c), rt=1.5)
        k = DLAT.argmax()
        t.at("a fifth of a degree", FadeIn(Dot(P(LAT_D[k], DLAT[k]), radius=.12, color=RED)), FadeIn(T("0.19°", 4.1, 1.2, 60, RED)))
        t.at("about twenty kilometres", FadeIn(T("about 20 km", 4.1, .1, 46)))
        t.at("in the wrong town", FadeIn(T("the wrong town", 4.1, -.9, 38, GREY_A)))

    def nline(self, h=1.0, lab=True):
        """From the axis of the Earth along the normal: N, and h beyond the ground."""
        p, n = self.pt(self.U)
        a = p - (p[0] - self.EO[0]) / n[0] * n
        g = VGroup(Line(a, p, color=THC, stroke_width=8), Line(p, p + h * n, color=RC, stroke_width=8), Dot(a, radius=.1, color=THC), Dot(p, radius=.12, color=VEC), sat(p + h * n, 1.1, .4))
        m = np.array([-n[1], n[0], 0])
        return g, tex("N", size=60, color=THC).move_to((a + p) / 2 + .4 * m + .55 * n), tex("h", size=60, color=RC).move_to(p + .5 * h * n + .38 * m), a, p + h * n

    def under(self):
        """The part of the Earth that the N line needs below the equator."""
        g = self.flat(True)
        g[2].put_start_and_end_on(self.EO + [0, -2.0, 0], self.EO + [0, 3.0, 0])
        return g

    def p_shape_9(self, t):
        g, N, h, a, s = self.nline()
        self.show([FadeIn(self.under()), FadeIn(g[3])], rt=.6)
        t.at("It starts at the axis", FadeIn(g[2]), Create(g[0]))
        t.at("is called N", FadeIn(N), FadeIn(tex(r"N = \frac{a}{\sqrt{1 - e^2\sin^2\phi}}", size=58, color=THC).move_to([3.7, 1.2, 0])))
        t.at("At the equator", FadeIn(T("equator: N = a", 3.7, -.1, 38)))
        t.at("Toward the poles", FadeIn(T("poles: 21 km longer", 3.7, -.8, 38)))
        t.at("And then we go on", Create(g[1]), FadeIn(g[4]))
        t.at("That's the height", FadeIn(h), FadeIn(T("then the height h", 3.7, -1.9, 38, RC)))

    def p_shape_10(self, t):
        g, N, h, a, s = self.nline()
        self.show([FadeIn(self.under()), FadeIn(g), FadeIn(N), FadeIn(h)], rt=.6)
        t.at("Its shadow on the plane", FadeIn(DashedLine(s, [s[0], self.EO[1], 0], color=GREY_A, stroke_width=4)), FadeIn(Line(self.EO, [s[0], self.EO[1], 0], color=VC, stroke_width=10)), FadeIn(tex(r"(N + h)\cos\phi", size=58, color=VC).move_to([3.9, 1.5, 0])))
        t.at("splits into x and y", FadeIn(tex(r"x = (N + h)\cos\phi\cos\lambda", size=50).move_to([3.7, .2, 0])), FadeIn(tex(r"y = (N + h)\cos\phi\sin\lambda", size=50).move_to([3.7, -.7, 0])), FadeIn(T("λ: longitude", 3.7, -1.7, 34, GREY_A)))

    def p_shape_11(self, t):
        g, N, h, a, s = self.nline()
        self.show([FadeIn(self.under()), FadeIn(g), FadeIn(tex(r"z = \ ?", size=80, color=VEC).move_to([3.7, 1.3, 0]))], rt=.6)
        t.at("doesn't start in the centre", FadeIn(Dot(self.EO, radius=.13, color=RED)), Indicate(g[2], color=THC, scale_factor=1.6))
        t.at("derivation D eight", FadeIn(T("derivation D8", 3.7, -.1, 48)))
        t.at("A drawing of the ellipse", FadeIn(T("a drawing is enough", 3.7, -1.2, 38, GREY_A)))

    def p_shape_12(self, t):
        self.show([HD("the way back")], rt=.5)
        t.at("you want the latitude", FadeIn(tex(r"x,\ y,\ z\ \longrightarrow\ \phi,\ \lambda,\ h", size=64).move_to([0, 1.2, 0])))
        t.at("But N depends on the latitude", FadeIn(tex(r"\phi \text{ needs } N, \quad N \text{ needs } \phi", size=56, color=THC).move_to([0, .1, 0])))
        g, ar = self.flow([("guess",), ("improve",), ("repeat",)], -1.6, [WHITE, VEC, RC], 2.8, 38)
        t.at("You guess", LaggedStart(FadeIn(g[0]), FadeIn(ar[0]), FadeIn(g[1]), FadeIn(ar[1]), FadeIn(g[2]), lag_ratio=.3), rt=2)

    def p_shape_13(self, t):
        self.show([FadeIn(self.flat()), FadeIn(Dot(self.EO + [0, self.EB, 0], radius=.15, color=RED)), FadeIn(T("the pole", 3.6, 1.6, 46, RED))], rt=.6)
        t.at("x and y are zero", FadeIn(tex(r"x = y = 0,\quad \cos\phi = 0", size=54).move_to([3.6, .5, 0])))
        t.at("divides by it falls over", FadeIn(tex(r"\frac{\ \cdots\ }{\cos\phi}", size=64, color=RED).move_to([3.6, -.8, 0])))
        t.at("So test it there", FadeIn(T("test it there", 3.6, -2.1, 42, VEC)))

    def p_shape_14(self, t):
        self.show([FadeIn(self.both())], rt=.6)
        t.at("It's the angle of the line", FadeIn(T("map: geodetic", 3.6, .9, 46, VEC)), FadeIn(T("right angle to the ground", 3.6, .2, 36)))
        t.at("not the angle of the line", FadeIn(T("not from the centre", 3.6, -1.0, 40, RC)))

    # ============================================================ 9 axes that fly along
    LO = On(Conic(11200, .6), (-2.9, -.7), 1.0 / 9000)
    RCOL, ICOL, CCOL = RC, VC, HC

    def p_local_1(self, t):
        self.show([FadeIn(sat([-4.2, -.6, 0], 2.0)), FadeIn(T("you", -4.2, -1.4, 38))], rt=.6)
        t.at("to a space station", FadeIn(VGroup(*[Rectangle(width=.5, height=1.5, color=PANEL, fill_color=PANEL, fill_opacity=1).move_to([3.4 + x, .9, 0]) for x in (-1.6, -.95, .95, 1.6)], Rectangle(width=2.2, height=.36, color=GREY_A, fill_color=GREY_C, fill_opacity=1).move_to([3.4, .9, 0]))), FadeIn(T("station", 3.4, -.3, 38)))
        t.at("three big numbers", FadeIn(tex(r"\mathbf r_I = \begin{bmatrix}-2143.7\\ 5871.2\\ 2608.9\end{bmatrix}\ \mathrm{km}", size=50, color=VEC).move_to([0, -2.0, 0])))

    def p_local_2(self, t):
        self.show([FadeIn(sat([-4.2, -.9, 0], 2.0)), FadeIn(Dot([3.0, .6, 0], radius=.18, color=VEC))], rt=.5)
        t.at("two kilometres ahead", FadeIn(self.span([-4.2, -.9], [3.0, -.9], VC, "2 km ahead", .0, 42, -1)))
        t.at("five hundred metres above", FadeIn(self.span([3.0, -.9], [3.0, .6], RC, "500 m above", .0, 34, -1)))
        t.at("a frame that flies along", FadeIn(T("a frame that flies along", 0, 2.2, 42, VEC)))

    def lo(self, nu, which="", L=1.35, vel=False, names=True):
        """An orbit from above, with the axes R and I at the true anomaly nu."""
        on = self.LO
        p, u = on.at(nu), unit(on.at(nu) - on.o)
        i = np.array([-u[1], u[0], 0])
        g = VGroup(self.world(on.o, RE * on.k, View(20, 90)), on.path(GREY_B, 5))
        g.add(DashedLine(on.o, p, color=GREY_B, stroke_width=4))
        if "R" in which:
            g.add(arrow2(p, p + L * u, self.RCOL, 9, .26))
            if names:
                g.add(tex(r"\hat{\mathbf R}", size=50, color=self.RCOL).move_to(p + (L + .32) * u))
        if "I" in which:
            g.add(arrow2(p, p + L * i, self.ICOL, 9, .26))
            if names:
                g.add(tex(r"\hat{\mathbf I}", size=50, color=self.ICOL).move_to(p + L * i - .42 * u))
        if vel:
            d = on.dir(nu)
            g.add(arrow2(p, p + 1.25 * L * d, VEC, 7, .24), tex(r"\mathbf v", size=50, color=VEC).move_to(p + (1.25 * L + .3) * d))
        if "C" in which:
            g.add(Circle(.2, color=self.CCOL, fill_color="#10141b", fill_opacity=1, stroke_width=6).move_to(p), Dot(p, radius=.07, color=self.CCOL))
            if names:
                g.add(tex(r"\hat{\mathbf C}", size=50, color=self.CCOL).move_to(p + .25 * u - .5 * i))
        else:
            g.add(sat(p, .9, np.arctan2(*on.dir(nu)[1::-1])))
        return g

    NUL = 70 * D

    def p_local_3(self, t):
        self.show([FadeIn(self.lo(self.NUL))], rt=.6)
        t.at("from the centre of the Earth", FadeIn(self.lo(self.NUL, "R")[3:5]))
        t.at("So it points up", FadeIn(T("R: radial, up", 3.6, .9, 46, self.RCOL)), FadeIn(tex(r"\hat{\mathbf R} = \frac{\mathbf r}{r}", size=64, color=self.RCOL).move_to([3.6, -.5, 0])))

    def p_local_4(self, t):
        a = self.lo(self.NUL, "R")
        self.show([FadeIn(a)], rt=.6)
        t.at("at a right angle to the orbit", FadeIn(self.lo(self.NUL, "C")), FadeIn(T("out of the picture", 3.6, 1.8, 36, GREY_A)))
        t.at("the angular momentum", FadeIn(tex(r"\hat{\mathbf C} = \frac{\mathbf h}{h},\quad \mathbf h = \mathbf r\times\mathbf v", size=56, color=self.CCOL).move_to([3.6, .6, 0])))
        t.at("for cross track", FadeIn(T("C: cross-track", 3.6, -.8, 46, self.CCOL)))

    def p_local_5(self, t):
        self.show([FadeIn(self.lo(self.NUL, "RC"))], rt=.6)
        t.at("It's C cross R", FadeIn(tex(r"\hat{\mathbf I} = \hat{\mathbf C}\times\hat{\mathbf R}", size=62, color=self.ICOL).move_to([3.6, 1.4, 0])), FadeIn(self.lo(self.NUL, "RIC")[5:7]))
        t.at("for in track", FadeIn(T("I: in-track", 3.6, .2, 46, self.ICOL)))
        t.at("So we have R", FadeIn(T("RIC", 3.6, -1.3, 72, VEC)))

    def p_local_6(self, t):
        self.show([FadeIn(self.lo(self.NUL, "I", vel=True))], rt=.6)
        t.at("Why isn't I exactly", FadeIn(T("I is not along v. Why?", 3.6, .3, 44)))

    def p_local_7(self, t):
        self.show([FadeIn(self.lo(self.NUL, "RI", vel=True))], rt=.6)
        t.at("at a right angle to R", FadeIn(T("I: 90° from R, always", 3.6, 1.5, 40, self.ICOL)))
        t.at("the satellite also climbs", FadeIn(T("v: may lean up or down", 3.5, .6, 36, VEC)))
        t.at("Only on a circle", FadeIn(T("same direction:", 3.6, -.6, 38)), FadeIn(T("on a circle,", 3.6, -1.2, 38, GREY_A)))
        t.at("the lowest and the highest point", FadeIn(T("lowest and highest point", 3.6, -1.8, 38, GREY_A)), *[FadeIn(Dot(self.LO.at(q), radius=.15, color=VEC)) for q in (0, PI)])

    def p_local_8(self, t):
        self.show([HD("dangerous names")], rt=.5)
        t.at("calls this same frame", FadeIn(T("this course: R I C", -3.4, 1.0, 44, VEC)), FadeIn(T("Vallado: R S W", 3.4, 1.0, 44, THC)))
        t.at("the word in track", FadeIn(T("in-track", 0, -.2, 50)))
        t.at("the direction of the velocity itself", FadeIn(T("90° from R", -3.4, -1.1, 42, self.ICOL)), FadeIn(T("along v", 3.4, -1.1, 42, VEC)))
        t.at("two different axes", FadeIn(T("one word, two axes", 0, -2.3, 44, RED)))

    def lvlh(self, o=(-3.5, .2), L=1.7):
        o = np.array([*o, 0.0])
        y = np.array([-.62, -.42, 0])
        g = VGroup(sat(o, 2.0), arrow2(o + [0, -.3, 0], o + [0, -L, 0], RC, 10, .3), arrow2(o + [.75, 0, 0], o + [L + .6, 0, 0], VC, 10, .3), arrow2(o + .3 * y, o + 2.1 * y, HC, 10, .3))
        n = VGroup(tex(ZH, size=54, color=RC).move_to(o + [.35, -L, 0]), tex(XH, size=54, color=VC).move_to(o + [L + .95, 0, 0]), tex(YH, size=54, color=HC).move_to(o + 2.5 * y))
        e = VMobject(color=LAND, stroke_width=8).set_points_as_corners([[o[0] + x, -2.35 - .035 * x * x, 0] for x in np.linspace(-3, 3, 40)])
        return g, n, e

    def p_local_9(self, t):
        g, n, e = self.lvlh()
        self.show([FadeIn(g[0]), FadeIn(e)], rt=.6)
        t.at("It's called L V L H", FadeIn(T("LVLH", 3.6, 1.9, 60, VEC)))
        t.at("local vertical", FadeIn(T("local vertical,", 3.6, 1.15, 34, GREY_A)), FadeIn(T("local horizontal", 3.6, .65, 34, GREY_A)))
        t.at("Its z axis points down", FadeIn(g[1]), FadeIn(n[0]), FadeIn(tex(r"\hat{\mathbf z} = -\hat{\mathbf R}", size=56, color=RC).move_to([3.6, -.2, 0])))
        t.at("y points against", FadeIn(g[3]), FadeIn(n[2]), FadeIn(tex(r"\hat{\mathbf y} = -\hat{\mathbf C}", size=56, color=HC).move_to([3.6, -1.1, 0])))
        t.at("And x completes", FadeIn(g[2]), FadeIn(n[1]), FadeIn(tex(r"\hat{\mathbf x} = \hat{\mathbf y}\times\hat{\mathbf z}", size=56, color=VC).move_to([3.6, -2.0, 0])))

    def p_local_10(self, t):
        g, n, e = self.lvlh()
        self.show([FadeIn(g), FadeIn(n), FadeIn(e)], rt=.6)
        self.lines(t, (("x is forward", T("x: forward", 3.6, 1.9, 40, VC)), ("y is to the right", T("y: right", 3.6, 1.2, 40, HC)), ("and z is down", T("z: down", 3.6, .5, 40, RC))), .5)
        t.at("the same four letters", FadeIn(T("others: other axes", 3.6, -.7, 42, RED)))
        t.at("Write where each axis points", FadeIn(T("write where each axis points", 3.5, -1.8, 30, VEC)))

    def p_local_11(self, t):
        self.show([], rt=.3)
        t.at("Take the three axes", FadeIn(VGroup(*[tex(s, size=66, color=c) for s, c in ((r"\hat{\mathbf R}", self.RCOL), (r"\hat{\mathbf I}", self.ICOL), (r"\hat{\mathbf C}", self.CCOL))]).arrange(RIGHT, buff=1.0).move_to([0, 2.1, 0])))
        m = MathTex(r"A = \begin{bmatrix}\hat{\mathbf R}^T\\ \hat{\mathbf I}^T\\ \hat{\mathbf C}^T\end{bmatrix}", font_size=72).move_to([-3.0, -.1, 0])
        t.at("Put them into the rows", FadeIn(m))
        t.at("This matrix takes any arrow", FadeIn(tex(r"\mathbf x_{RIC} = A\,\mathbf x_{I}", size=66, color=VEC).move_to([3.2, -.1, 0])))
        t.at("into the new frame", FadeIn(T("rows = new axes, written in the old frame", 0, -2.2, 38, GREY_A)))

    def p_local_12(self, t):
        self.show([HD("where you meet them")], rt=.5)
        self.lines(t, (("The error of an orbit", T("errors of an orbit: RIC", 0, 1.1, 44)), ("Two spacecraft", T("two spacecraft that meet: RIC", 0, 0, 44)), ("a satellite with a camera", T("a camera that looks down: LVLH", 0, -1.1, 44))))

    def p_local_13(self, t):
        self.show([FadeIn(self.lo(self.NUL, "RIC"))], rt=.6)
        t.at("You build them", FadeIn(T("from r and v,", 3.6, .8, 44)), FadeIn(T("with two cross products", 3.6, .1, 36)))
        t.at("where the axes point", FadeIn(T("say where they point", 3.6, -1.1, 42, VEC)))

    # ============================================================ recap
    def p_recap_1(self, t):
        g, ar = self.flow([("UTC",), ("Julian", "date"), ("T",)], -.6, [VEC, WHITE, THC], 2.9, 42)
        self.show([FadeIn(self.stars(40, 4, (-6.8, 6.8, .8, 2.7))), FadeIn(self.man((-5.9, .9), PI / 2, 1.4))], rt=.6)
        t.at("the time on your phone", FadeIn(g[0]))
        t.at("it makes a Julian date", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("starts at noon", FadeIn(ar[1]), FadeIn(g[2]), FadeIn(T("the day count starts at noon", 0, -2.3, 38, GREY_A)))

    def p_recap_2(self, t):
        a = ValueTracker(.02)
        g = always_redraw(lambda: self.above(a.get_value(), arc=True))
        self.show([FadeIn(g)], rt=.5)
        self.turning(g, a, TH * D, t, "it gets theta", FadeIn(tex(r"\theta", size=100, color=THC).move_to([3.4, 1.1, 0])), rt=1.5)
        t.at("In one day", FadeIn(T("one day: 360.99°", 3.4, -.4, 46)))
        self.stop(g)

    def p_recap_3(self, t):
        self.show([FadeIn(self.aboves(TH * D, arc=True))], rt=.6)
        t.at("One turn by theta", FadeIn(self.num([R_ + r"_{E}", "=", r"R_3(\theta)", r"\,", R_ + r"_{I}"], {0: GRC, 2: THC, 4: VEC}, 66, (3.5, .9))))
        t.at("omega cross r", FadeIn(tex(r"\text{velocity: also}\ \boldsymbol\omega\times\mathbf r", size=52, color=VC).move_to([3.5, -.5, 0])))

    def p_recap_4(self, t):
        self.show([FadeIn(VGroup(self.flat(), self.detic(), self.place()))], rt=.6)
        self.lines(t, (("it gets the longitude", T("longitude", 3.6, 1.2, 44, THC)), ("the geodetic latitude", T("geodetic latitude", 3.6, .4, 44, VEC)), ("and the height", T("height", 3.6, -.4, 44, RC)), ("above your field", T("above your field?", 3.6, -1.7, 40))))

    def p_recap_5(self, t):
        self.show([HD("now it's your turn")], rt=.5)
        self.lines(t, (("you derive the missing z", T("derive z: D8", 0, 1.4, 46, VEC)), ("Noon on the first day", T("test: noon on the first day of spring", 0, .4, 40)), ("The television satellite", T("test: the television satellite", 0, -.4, 40)), ("And the poles", T("test: the poles", 0, -1.2, 40)),
                       ("the project of this module", T("then the project: your own propagator", 0, -2.4, 42, GRC))))

    def p_recap_6(self, t):
        self.show([FadeIn(self.flat(True)), FadeIn(T("drawn far too flat", -3.4, 2.4, TS, GREY_B))], rt=.6)
        t.at("like a single point", FadeIn(T("a single point?", 3.6, 1.6, 44)))
        belt = VGroup(*[Polygon(*[self.EO + self.EB * np.array([s * np.cos(q), np.sin(q), 0]) for q in np.linspace(-PI / 2, PI / 2, 40)], *[self.pt(q if s > 0 else PI - q)[0] for q in np.linspace(PI / 2, -PI / 2, 40)], color=THC, fill_color=THC, fill_opacity=.8, stroke_width=0) for s in (1, -1)])
        t.at("thicker at the equator", FadeIn(belt), FadeIn(T("the belt pulls too", 3.6, .5, 44, THC)))
        t.at("turns the whole orbit", FadeIn(T("and turns the orbit", 3.6, -.4, 44)))
        t.at("See you there", FadeIn(T("See you in Module 4", 3.6, -1.9, 42, GREY_A)))
