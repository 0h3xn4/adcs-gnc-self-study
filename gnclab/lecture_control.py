"""Pictures for the control lectures: a broom on the hand, a car, a scale with a pointer, the map of the eigenvalues, loops."""

from manim import *
import numpy as np

from gnclab.lecture_estimate import EST, MEAS, TRUTH, pic
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import T

IN_, STATE_, OUT_, FAST, SLOW = MEAS, EST, TRUTH, "#c792ea", "#7fc4ff"          # input, state, output, a fast mode, a slow mode
SKIN = "#e0a98a"


def second_order(z, wn, t):
    """Unit step response of wn^2 / (s^2 + 2 z wn s + wn^2), from the two poles (z != 1) or the double pole."""
    t = np.asarray(t, float)
    if abs(z - 1) < 1e-9:
        return 1 - np.exp(-wn * t) * (1 + wn * t)
    r = wn * np.sqrt(complex(z * z - 1))
    a, b = -z * wn + r, -z * wn - r
    return (1 + (b * np.exp(a * t) - a * np.exp(b * t)) / (a - b)).real


class ControlPictures:
    """Methods for ScriptedLecture."""

    def hand(self, at, k=1.0):
        """A flat hand that carries something. The palm is at the point ``at``."""
        g = VGroup(Line([.25, -.42, 0], [1.9, -1.0, 0], color="#3b6ea5", stroke_width=52 * k),
                   RoundedRectangle(width=1.7, height=.34, corner_radius=.16, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to([0, -.2, 0]),
                   RoundedRectangle(width=.7, height=.24, corner_radius=.11, stroke_width=0, fill_color=SKIN, fill_opacity=1).rotate(.7).move_to([-.75, -.06, 0]))
        g.scale(k, about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def broom(self, at, deg=0.0, k=1.0, color="#c89b5a"):
        """A broom upside down: the end of its stick is at the point ``at``. deg: lean to the right."""
        g = VGroup(Line([0, 0, 0], [0, 2.7, 0], color=color, stroke_width=14 * k), Rectangle(width=1.3, height=.26, stroke_width=0, fill_color="#8a5a2b", fill_opacity=1).move_to([0, 2.8, 0]),
                   *[Line([x, 2.92, 0], [1.12 * x, 3.4, 0], color="#e3c37a", stroke_width=9 * k) for x in np.linspace(-.56, .56, 8)])
        g.scale(k, about_point=ORIGIN).rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def rocket(self, at, deg=0.0, k=1.0, gimbal=0.0, fire=True):
        """A rocket that stands on its engine. ``at``: the pivot of the engine. gimbal: the angle of the engine."""
        o = VGroup(Polygon([-.42, 0, 0], [.42, 0, 0], [.42, 3.0, 0], [0, 3.9, 0], [-.42, 3.0, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4),
                   Line([-.42, 2.1, 0], [.42, 2.1, 0], color=WHITE, stroke_width=4))
        e = VGroup(Polygon([-.13, 0, 0], [.13, 0, 0], [.32, -.55, 0], [-.32, -.55, 0], color=WHITE, fill_color=GREY_B, fill_opacity=1, stroke_width=3))
        if fire:
            e.add(Polygon([-.27, -.57, 0], [.27, -.57, 0], [0, -1.7, 0], stroke_width=0, fill_color=IN_, fill_opacity=.9))
        e.rotate(np.radians(gimbal), about_point=ORIGIN)
        g = VGroup(e, o).scale(k, about_point=ORIGIN).rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def side_car(self, at, k=1.0, color=EST):
        """A car from the side, driving to the right."""
        g = VGroup(RoundedRectangle(width=2.7, height=.62, corner_radius=.18, stroke_width=0, fill_color=color, fill_opacity=1).move_to([0, .42, 0]),
                   Polygon([-.95, .7, 0], [-.6, 1.25, 0], [.45, 1.25, 0], [.85, .7, 0], stroke_width=0, fill_color=color, fill_opacity=1),
                   Polygon([-.68, .74, 0], [-.46, 1.12, 0], [-.08, 1.12, 0], [-.08, .74, 0], stroke_width=0, fill_color="#223", fill_opacity=1),
                   Polygon([.05, .74, 0], [.05, 1.12, 0], [.36, 1.12, 0], [.62, .74, 0], stroke_width=0, fill_color="#223", fill_opacity=1))
        for x in (-.82, .82):
            g.add(Circle(.29, color=GREY_B, fill_color="#15181d", fill_opacity=1, stroke_width=7).move_to([x, .12, 0]))
        g.scale(k, about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    def road(self, y, x0=-6.5, x1=6.5):
        return Line([x0, y, 0], [x1, y, 0], color=GREY_B, stroke_width=7)

    def dial(self, at, v, k=1.0, bag=None, face=True):
        """An old kitchen scale: a pointer over a round face. v: the pointer, 0 (up) to 1 (a full turn). bag: words on the bag."""
        g = VGroup(RoundedRectangle(width=2.9, height=.2, corner_radius=.09, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to([0, 1.62, 0]), Line([0, 1.55, 0], [0, 1.2, 0], color=GREY_B, stroke_width=16 * k),
                   Polygon([-1.5, -1.5, 0], [1.5, -1.5, 0], [1.15, 1.2, 0], [-1.15, 1.2, 0], color=WHITE, fill_color="#5d7a8c", fill_opacity=1, stroke_width=4),
                   Circle(1.02, color=WHITE, fill_color="#f2efe6", fill_opacity=1, stroke_width=4).move_to([0, -.1, 0]))
        for j in range(12):
            u = np.array([np.sin(j * TAU / 12), np.cos(j * TAU / 12), 0])
            g.add(Line([0, -.1, 0] + .84 * u, [0, -.1, 0] + .98 * u, color="#333", stroke_width=5))
        g.add(self.pointer((0, 0), v))
        if bag:
            g.add(RoundedRectangle(width=1.5, height=1.25, corner_radius=.12, color=WHITE, fill_color="#d9c7a0", fill_opacity=1, stroke_width=3).move_to([0, 2.36, 0]), txt(bag, 30, "#333").move_to([0, 2.36, 0]))
        g.scale(k, about_point=ORIGIN).shift(pic(at))
        g.audit_ok = True
        return g

    @staticmethod
    def pointer(at, v, k=1.0):
        a = TAU * v
        o = pic(at) + k * np.array([0, -.1, 0])
        return VGroup(Line(o, o + .8 * k * np.array([np.sin(a), np.cos(a), 0]), color="#c0392b", stroke_width=9 * k), Dot(o, radius=.09 * k, color="#c0392b"))

    def smap_(self, o, k, x=(-3.0, 2.0), y=2.2, good=True, names=True):
        """The map of the eigenvalues in flowing time: (picture, P). k: screen units for one."""
        o = pic(o)

        def P(z):
            z = complex(z)
            return o + k * np.array([z.real, z.imag, 0])
        g = VGroup()
        if good:
            g.add(Rectangle(width=-k * x[0], height=2 * k * y, stroke_width=0, fill_color=GREEN, fill_opacity=.2).move_to(P(x[0] / 2)),
                  Rectangle(width=k * x[1], height=2 * k * y, stroke_width=0, fill_color=RED, fill_opacity=.2).move_to(P(x[1] / 2)))
        g.add(Line(P(x[0]), P(x[1]), color=GREY_B, stroke_width=4), Line(P(-1j * y), P(1j * y), color=WHITE, stroke_width=5))
        if names:
            g.add(txt("real", 30, GREY_B).move_to(P(x[1]) + .3 * DOWN + .42 * LEFT), txt("imaginary", 30, GREY_B).move_to(P(1j * y) + .25 * DOWN + 1.02 * RIGHT))
        return g, P

    def disc(self, o, R, good=True, names=True, reach=1.45):
        """The map of the eigenvalues for time in steps: the unit circle."""
        o = pic(o)

        def P(z):
            z = complex(z)
            return o + R * np.array([z.real, z.imag, 0])
        g = VGroup(Line(P(-reach), P(reach), color=GREY_B, stroke_width=4), Line(P(-1j * reach), P(1j * reach), color=GREY_B, stroke_width=4),
                   Circle(R, color=WHITE, stroke_width=6, fill_color=GREEN if good else BLACK, fill_opacity=.25 if good else 0).move_to(o))
        if names:
            g.add(txt("1", 36).move_to(P(1) + np.array([.22, -.3, 0])))
        return g, P

    def nyq(self, o=(-2.2, .75), k=2.25, x=(-1.75, 1.15), y=(-1.6, .6)):
        """The plane of a loop transfer function: (picture, P). k: screen units for one."""
        o = pic(o)

        def P(z):
            z = complex(z)
            return o + k * np.array([z.real, z.imag, 0])
        g = VGroup(Line(P(x[0]), P(x[1]), color=GREY_B, stroke_width=4), Line(P(1j * y[0]), P(1j * y[1]), color=GREY_B, stroke_width=4))
        g.audit_ok = True
        return g, P

    @staticmethod
    def dot1(P, r=.15, off=(-.42, .42)):
        """The dangerous point."""
        return VGroup(Dot(P(-1), radius=r, color=RED), tex("-1", size=60, color=RED).move_to(P(-1) + np.array([*off, 0])))

    @staticmethod
    def zcurve(P, z, color, lim, sw=8, step=1):
        """The longest piece of the curve z inside lim = (x0, x1, y0, y1)."""
        z = np.asarray(z)
        ok = (z.real > lim[0]) & (z.real < lim[1]) & (z.imag > lim[2]) & (z.imag < lim[3])
        e = np.flatnonzero(np.diff(np.r_[0, ok, 0]))
        a, b = max(zip(e[::2], e[1::2]), key=lambda q: q[1] - q[0])
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([P(q) for q in z[a:b:step]])

    def ride(self, th, p, tmax, at, k, scale, floor=None):
        """A hand with a broom that follows th(t) (degrees) and p(t) (metres). Returns (picture, draw(alpha))."""
        def pose(a):
            x = pic((at[0] + scale * p(a * tmax), at[1]))
            return VGroup(self.hand(x, k), self.broom(x, th(a * tmax), k))
        g = pose(0)
        g.audit_ok = True

        def draw(m, a):
            m.become(pose(a))
            m.audit_ok = True
        return g, draw

    def drone(self, o, deg=0.0, k=1.0, push=None, color=IN_):
        """A drone from the side, leaning to the right by deg. push: the lengths of the two thrust arrows (left, right)."""
        g = VGroup(RoundedRectangle(width=1.0, height=.4, corner_radius=.12, stroke_width=0, fill_color=GREY_B, fill_opacity=1), Line([-1.6, .15, 0], [1.6, .15, 0], color=GREY_B, stroke_width=11),
                   *[VGroup(Line([q, .15, 0], [q, .5, 0], color=GREY_B, stroke_width=9), Line([q - .62, .55, 0], [q + .62, .55, 0], color=WHITE if push else color, stroke_width=9)) for q in (-1.5, 1.5)])
        if push:
            g.add(*[arrow2([q, .68, 0], [q, .68 + v, 0], color, sw=12, tip=.32) for q, v in zip((-1.5, 1.5), push) if v > .05])
        g.scale(k, about_point=ORIGIN).rotate(-np.radians(deg), about_point=ORIGIN).shift(pic(o))
        g.audit_ok = True
        return g

    def go(self, m, f):
        """Redraw m as f(alpha)."""
        def draw(q, a):
            q.become(f(a))
            q.audit_ok = True
        return UpdateFromAlphaFunc(m, draw, rate_func=linear)

    @staticmethod
    def x_(p, color=EST, r=.17, sw=9):
        """A cross on the map."""
        p = np.array([p[0], p[1], 0.0])
        return VGroup(Line(p + r * (UL), p + r * (DR), color=color, stroke_width=sw), Line(p + r * (UR), p + r * (DL), color=color, stroke_width=sw))

    def block(self, s, at, color=WHITE, w=2.4, h=1.3, size=40):
        """One box of a block diagram. A leading $ makes it a formula."""
        o = pic(at)
        return VGroup(RoundedRectangle(width=w, height=h, corner_radius=.15, color=color, fill_color="#10141b", fill_opacity=1, stroke_width=5).move_to(o), (tex(s[1:], size=size + 16, color=color) if s.startswith("$") else txt(s, size, color)).move_to(o))


__all__ = ["IN_", "STATE_", "OUT_", "FAST", "SLOW", "SKIN", "second_order", "ControlPictures"]
