"""The thick equator of the Earth: numbers and pictures for the lectures of Module 4.

``pull_belt`` takes the gradient of the J2 potential numerically. Its formula
is derivation D1 of the learner and must not be written here.
"""

from manim import *
import numpy as np

from gnclab.lecture_bodies import HC
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

D = PI / 180
J2, J3 = 1.08262668e-3, 2.5327e-6                                    # Vallado, table of constants (size of J3)
BELT, POINT, SUNC = "#ffb35c", "#7fc4ff", "#ffd24a"
UP3 = np.array([0.0, 0.0, 1.0])


def pot_belt(r):
    """The J2 part of the potential."""
    q = np.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
    return -MU / q * J2 * (RE / q) ** 2 * (3 * (r[2] / q) ** 2 - 1) / 2


def pull_belt(r):
    """Its gradient, taken numerically (complex step)."""
    return np.array([pot_belt(np.asarray(r) + 1e-30j * e).imag / 1e-30 for e in np.eye(3)])


def rot2(a):
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])


def pol(o, r, a):
    """The point at the distance r and the angle a from o (on the screen)."""
    return np.array([o[0], o[1], 0.0]) + r * np.array([np.cos(a), np.sin(a), 0.0])


class BeltPictures:
    """Methods for ScriptedLecture, together with OrbitPictures."""

    def fat(self, o=(-3.3, -.35), R=1.6, k=1.17, belt=True, land=True, turn=0.0):
        """The Earth from the side, much flatter than it is, with its belt."""
        o = np.array([o[0], o[1], 0.0])
        g = self.globe(o, R, View(20, 0), turn, land=land)
        g.stretch(k, 0, about_point=o)
        if belt:
            h = .17 * R
            q = np.linspace(-np.arcsin(h / R), np.arcsin(h / R), 12)
            P = [o + [k * R * np.cos(a), R * np.sin(a), 0] for a in q]
            P += [o + [-k * R * np.cos(a), R * np.sin(a), 0] for a in q[::-1]]
            m = Polygon(*P, color=BELT, fill_color=BELT, fill_opacity=.75, stroke_width=2)
            m.audit_ok = True
            g.add(m)
        return g

    def ringed(self, v, land=True, turn=0.0):
        """The Earth in space with a ring for the belt: (behind, Earth, in front)."""
        back, front = self.plate(v, UP3, 1.0, 1.2, BELT, .75)
        g = VGroup(back, self.globe(v.o, v.s, v, turn, land=land), front)
        back.audit_ok = front.audit_ok = True
        return g

    def plane_pic(self, O, h=True, tip=False, o=(-3.1, -.75), R=.95, inc=51.6 * D, earth=None):
        """The orbit plane with h; O: the node, inc: the inclination (radians)."""
        v = View(25, 18).at(o, R)
        n = np.array([np.sin(inc) * np.sin(O), -np.sin(inc) * np.cos(O), np.cos(inc)])
        x = np.array([np.cos(O), np.sin(O), 0])
        y = np.cross(n, x)
        g = VGroup(earth or self.ringed(v, False))
        g.add(self.space_path(v, [1.75 * (np.cos(q) * x + np.sin(q) * y) for q in np.linspace(0, TAU, 160)], VC, 6))
        L = 3.1
        if tip:
            z = L * np.cos(inc)
            g.add(VMobject(color=GREY_B, stroke_width=4).set_points_as_corners([v.p([L * np.sin(inc) * np.cos(q), L * np.sin(inc) * np.sin(q), z]) for q in np.linspace(0, TAU, 90)]))
            g.add(DashedLine(v.p(UP3), v.p([0, 0, z]), color=C3, stroke_width=5), DashedLine(v.p([0, 0, z]), v.p(L * n), color=C3, stroke_width=4))
        if h:
            g.add(arrow2(v.p(1.0 * n), v.p(L * n), HC, 9, .28))
        return g
