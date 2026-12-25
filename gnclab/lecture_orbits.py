"""Pictures for lectures about orbits: the Earth, conic sections to scale, satellites that move with the right speed.

``OrbitPictures`` is a mixin next to ``ScriptedLecture``. Lengths are km and s. Colours: the position is light blue
(``RC``), the velocity is green (``VC``), the pull of gravity is pink (``TC`` of lecture_bodies), the angular
momentum is violet (``HC``) and the eccentricity vector is yellow (``VEC``).
"""

from __future__ import annotations

import numpy as np
from manim import (BLUE, DOWN, GREY_A, GREY_B, GREY_D, LEFT, ORIGIN, PI, RIGHT, TAU, UP, WHITE, Circle, DashedLine, Dot, FadeIn, Line,
                   MathTex, Polygon, Rectangle, VGroup, VMobject, always_redraw)

from gnclab.lecture_bodies import GOLD_, PANEL
from gnclab.lecture_kit import View, arrow2, tex, txt, unit
from gnclab.lecture_land import LAND_OUTLINES

MU, RE = 398600.4418, 6378.137                    # km^3/s^2, km (Vallado, inside back cover)
RC, VC = "#8fd0ff", "#6fe08a"
EARTH, LAND = "#1f4f8f", "#3f78b8"
GROUND = "#4f8a6b"                                 # the continents


def T(s, x, y, size=36, c=WHITE, **kw):
    return txt(s, size, c, **kw).move_to([x, y, 0])


def HD(s):
    """A grey line under the heading that names what the passage is about."""
    return FadeIn(txt(s, 38, GREY_B).move_to([0, 2.45, 0]))


class Conic:
    """A two-body orbit in its own plane: the focus is the origin, periapsis is on the +x axis, the motion is to the left."""

    def __init__(self, p, e):
        self.p, self.e = float(p), float(e)
        self.h = np.sqrt(MU * p)
        self.rp = p / (1 + e)
        self.a = np.inf if abs(e - 1) < 1e-12 else p / (1 - e ** 2)
        self.energy = 0.0 if np.isinf(self.a) else -MU / 2 / self.a
        if e < 1:
            self.ra, self.b, self.T = p / (1 - e), self.a * np.sqrt(1 - e ** 2), TAU * np.sqrt(self.a ** 3 / MU)

    @classmethod
    def apsis(cls, r, v):
        """From a radius and a speed at a right angle to it. The satellite starts at periapsis if v is above the circular speed."""
        return cls((r * v) ** 2 / MU, abs(r * v * v / MU - 1))

    @classmethod
    def radii(cls, rp, ra):
        e = (ra - rp) / (ra + rp)
        return cls(rp * (1 + e), e)

    def r(self, nu):
        return self.p / (1 + self.e * np.cos(nu))

    def pos(self, nu):
        return self.r(nu) * np.array([np.cos(nu), np.sin(nu), 0.0])

    def vel(self, nu):
        return MU / self.h * np.array([-np.sin(nu), self.e + np.cos(nu), 0.0])

    def ecc(self, f):
        """Eccentric anomaly after the fraction f of a period since periapsis (0..2 pi)."""
        M = TAU * (f % 1)
        E = M if self.e < 0.8 else PI
        for _ in range(50):
            E -= (E - self.e * np.sin(E) - M) / (1 - self.e * np.cos(E))
        return E

    def nu(self, f):
        """True anomaly after the fraction f of a period since periapsis."""
        E = self.ecc(f)
        return 2 * np.arctan2(np.sqrt(1 + self.e) * np.sin(E / 2), np.sqrt(1 - self.e) * np.cos(E / 2)) + TAU * np.floor(f)

    def frac(self, nu):
        """Fraction of the period from periapsis to the true anomaly nu (0..2 pi)."""
        E = 2 * np.arctan2(np.sqrt(1 - self.e) * np.sin(nu / 2), np.sqrt(1 + self.e) * np.cos(nu / 2)) % TAU
        return (E - self.e * np.sin(E)) / TAU


class On:
    """An orbit placed on the screen: focus o, scale k (units per km), turned by rot; flip = clockwise motion."""

    def __init__(self, orb, o, k, rot=0.0, flip=False):
        self.orb, self.o, self.k, self.rot, self.s = orb, np.array([o[0], o[1], 0.0]), k, rot, -1 if flip else 1

    def vec(self, v):
        c, s = np.cos(self.rot), np.sin(self.rot)
        x, y = v[0], self.s * v[1]
        return np.array([c * x - s * y, s * x + c * y, 0.0])

    def at(self, nu):
        return self.o + self.k * self.vec(self.orb.pos(nu))

    def dir(self, nu):
        """Unit vector of the velocity on the screen."""
        return unit(self.vec(self.orb.vel(nu)))

    def path(self, color=GREY_B, sw=5, nu0=0.0, nu1=TAU, n=181):
        return VMobject(color=color, stroke_width=sw).set_points_smoothly([self.at(q) for q in np.linspace(nu0, nu1, n)])

    def wedge(self, f0, f1, color, op=0.5):
        """The area that the line to the satellite sweeps between two fractions of the period."""
        q = np.linspace(self.orb.nu(f0), self.orb.nu(f1), 40)
        return Polygon(self.o, *[self.at(x) for x in q], color=color, fill_color=color, fill_opacity=op, stroke_width=2)


class InSpace:
    """An orbit in space: a Conic with the node at O, the inclination i and periapsis at w (degrees). Lengths in Earth radii."""

    def __init__(self, orb, i, O, w=0.0):
        self.orb = orb
        i, O, w = np.radians([i, O, w])
        self.N = np.array([np.cos(O), np.sin(O), 0.0])                             # to the ascending node
        self.E = np.array([-np.sin(O), np.cos(O), 0.0])                            # 90 degrees further in the equator
        self.M = np.cos(i) * self.E + np.sin(i) * np.array([0, 0, 1.0])            # 90 degrees further in the orbit
        self.H = np.cross(self.N, self.M)
        self.P, self.Q = self.dir(w), self.dir(w + PI / 2)

    def dir(self, u):
        """Unit vector at the angle u (radians) from the node, in the orbit."""
        return np.cos(u) * self.N + np.sin(u) * self.M

    def at(self, nu):
        x = self.orb.pos(nu) / RE
        return x[0] * self.P + x[1] * self.Q

    def vel(self, nu):
        v = self.orb.vel(nu)
        return v[0] * self.P + v[1] * self.Q

    def curve(self, nu0=0.0, nu1=TAU, n=181):
        return np.stack([self.at(q) for q in np.linspace(nu0, nu1, n)])


def sat(at, k=1.0, turn=0.0):
    """A small satellite: a golden box with two solar panels."""
    g = VGroup(*[Rectangle(width=.3, height=.17, color=PANEL, fill_color=PANEL, fill_opacity=1, stroke_width=1.5).move_to([s * .3, 0, 0]) for s in (-1, 1)],
               Rectangle(width=.22, height=.26, color=GOLD_, fill_color=GOLD_, fill_opacity=1, stroke_width=2))
    return g.scale(k, about_point=ORIGIN).rotate(turn, about_point=ORIGIN).shift(np.asarray(at, float))


class OrbitPictures:
    """Methods for ScriptedLecture."""

    def globe(self, o, R, view=None, turn=0.0, step=30, land=False):
        """The Earth with its grid of parallels and meridians. Seen from the side unless a view is given.
        turn: the angle of Greenwich from the x axis. land: with the continents."""
        o = np.array([o[0], o[1], 0.0])
        v = view or View(20, 20)
        v = View(np.degrees(v.az), np.degrees(v.el)).at(o, R)
        g = VGroup(Circle(R, color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=3).move_to(o))
        w = v.toward

        def arcs(P):
            run = []
            for q in P:
                if q @ w > 0.02:
                    run.append(v.p(q))
                elif run:
                    yield run
                    run = []
            if run:
                yield run
        q = np.linspace(0, TAU, 73)
        lines = [np.stack([np.cos(b) * np.cos(q), np.cos(b) * np.sin(q), np.full_like(q, np.sin(b))], 1) for b in np.radians((-60, -30, 0, 30, 60))]
        b = np.linspace(-PI / 2, PI / 2, 37)
        lines += [np.stack([np.cos(b) * np.cos(m), np.cos(b) * np.sin(m), np.sin(b)], 1) for m in np.radians(np.arange(0, 360, step)) + turn]
        for P in lines:
            for run in arcs(P):
                if len(run) > 1:
                    line = VMobject(color=LAND, stroke_width=2).set_points_as_corners(run)
                    line.audit_ok = True                                          # a thin background line, also behind a label
                    g.add(line)
        if land:
            g.submobjects[1:1] = self.land(v, turn)
        return g

    def land(self, v, turn=0.0, color=GROUND):
        """The continents on the side of the globe that can be seen."""
        out = []
        for P in LAND_OUTLINES:
            P = np.radians(np.array(P, float))
            step = np.roll(P, -1, 0) - P
            step[:, 0] = (step[:, 0] + PI) % TAU - PI                              # the short way across the date line
            q = np.concatenate([a + np.linspace(0, 1, max(2, int(np.hypot(*b) / .07)), endpoint=False)[:, None] * b for a, b in zip(P, step)])
            x = np.stack([np.cos(q[:, 1]) * np.cos(q[:, 0] + turn), np.cos(q[:, 1]) * np.sin(q[:, 0] + turn), np.sin(q[:, 1])], 1)
            d = x @ v.toward
            if d.max() < .03:
                continue
            p = np.array([v.raw(y) for y in x])
            n = np.linalg.norm(p, axis=1)
            p = np.where((d < 0)[:, None], p / np.maximum(n, 1e-9)[:, None], p)    # the hidden part lies on the rim
            m = Polygon(*(v.o + v.s * p), color=color, fill_color=color, fill_opacity=.9, stroke_width=0)
            m.audit_ok = True
            out.append(m)
        return out

    def plate(self, v, normal, r0, r1, color, op=0.3, sw=0):
        """A flat ring around the centre of the view: (part behind the Earth, part in front of it)."""
        n = unit(normal)
        d = unit(np.cross(n, v.toward))                                            # the ring crosses the picture plane here
        c = np.cross(n, d)
        c = c if c @ v.toward > 0 else -c                                          # towards the viewer
        q = np.linspace(0, PI, 60)

        def half(s):
            out = [v.p(r1 * (np.cos(x) * d + s * np.sin(x) * c)) for x in q]
            inn = [v.p(r0 * (np.cos(x) * d + s * np.sin(x) * c)) for x in q[::-1]]
            return Polygon(*out, *inn, color=color, fill_color=color, fill_opacity=op, stroke_width=sw)
        return half(-1), half(1)

    def space_path(self, v, P, color, sw=6, R=1.0):
        """A closed curve P (n x 3) about a ball of radius R at the origin: the part that the ball hides is left out."""
        w, runs, run = v.toward, [], []
        for x in P:
            if x @ w < 0 and np.linalg.norm(x - (x @ w) * w) < R:
                if len(run) > 1:
                    runs.append(run)
                run = []
            else:
                run.append(v.p(x))
        if len(run) > 1:
            runs.append(run)
        return VGroup(*[VMobject(color=color, stroke_width=sw).set_points_as_corners(r) for r in runs])

    def fan3(self, v, a, b, ang, r, color, sw=7):
        """An arc of radius r: from the unit vector a, over the angle ang (radians), towards b (at a right angle to a)."""
        q = np.linspace(0, ang, max(3, int(abs(ang) * 25)))
        return self.space_path(v, [r * (np.cos(x) * a + np.sin(x) * b) for x in q], color, sw)

    def ray(self, v, d, r0, r1, color, sw=6):
        """A straight line along the direction d; the part behind or inside the Earth is left out."""
        d = unit(d)
        P = [x * d for x in np.linspace(r0, r1, 60) if abs(x) >= 1.0]
        runs = [[p for p in P if p @ d < 0], [p for p in P if p @ d > 0]]
        return VGroup(*[self.space_path(v, r, color, sw) for r in runs if len(r) > 1])

    def fly(self, on, f, k=1.0, extra=None):
        """A satellite that moves along the orbit ``on``. f: tracker, fraction of the period since periapsis."""
        def make():
            q = on.orb.nu(f.get_value())
            g = VGroup(sat(on.at(q), k, np.arctan2(*on.dir(q)[1::-1])))
            if extra:
                g.add(*extra(q))
            return g
        return always_redraw(make)

    def num(self, parts, cols=(), size=56, at=(3.4, 0, 0), left=False):
        """A formula with coloured parts. cols: {index: colour}."""
        m = MathTex(*parts, font_size=size)
        for k, c in dict(cols).items():
            m[k].set_color(c)
        return m.move_to([at[0], at[1], 0], **({"aligned_edge": LEFT} if left else {}))

    def span(self, a, b, color, lab=None, off=0.0, size=40, side=1.0):
        """A line with two end marks between two points, moved to the side by off, with a label."""
        a, b = np.array([*a[:2], 0.0]), np.array([*b[:2], 0.0])
        u = unit(b - a)
        n = np.array([-u[1], u[0], 0.0])
        a, b = a + off * n, b + off * n
        g = VGroup(Line(a, b, color=color, stroke_width=5), *[Line(x - .13 * n, x + .13 * n, color=color, stroke_width=5) for x in (a, b)])
        if lab:
            m = tex(lab[1:], size=size + 8, color=color) if lab.startswith("$") else txt(lab, size, color)
            m.move_to((a + b) / 2 + side * n * (.3 + abs(n @ np.array([m.width, m.height, 0])) / 2))
            g.add(m)
        return g


__all__ = ["MU", "RE", "RC", "VC", "EARTH", "LAND", "GROUND", "T", "HD", "Conic", "On", "InSpace", "sat", "OrbitPictures"]
