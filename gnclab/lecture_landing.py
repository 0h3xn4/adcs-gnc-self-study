"""Pictures for the landing lectures: the lander, the ground of a moon, the target, a clock."""

import numpy as np
from manim import *

from gnclab.lecture_estimate import EST, MEAS, pic
from gnclab.lecture_orbits import arrow2

GROUND_ = "#8a93a6"


def ok(m):
    """This one may touch other things on purpose."""
    m.audit_ok = True
    return m


class LandingPictures:
    def land_(self, y=-2.2, x0=-6.5, x1=6.5, holes=True, color=GROUND_):
        g = VGroup(Line([x0, y, 0], [x1, y, 0], color=color, stroke_width=9))
        if holes:
            for x in np.arange(x0 + 1.1, x1 - .6, 2.3):
                g.add(Arc(.34, 200 * DEGREES, 140 * DEGREES, color=color, stroke_width=5, arc_center=[x, y - .08, 0]))
        return ok(g)

    def vec(self, a, deg, L, color, sw=9):
        """An arrow from the point a, L long, deg from the horizontal."""
        a = pic(a)
        return ok(arrow2(a, a + L * np.array([np.cos(deg * DEGREES), np.sin(deg * DEGREES), 0]), color, sw=sw, tip=.27))

    def lm(self, at, lean=0.0, k=1.0, fire=0.0, window=False):
        """The lander. lean: degrees from upright, to the right. fire: length of the flame."""
        a = VGroup()
        if fire > .02:
            a.add(Polygon([-.24, -.42, 0], [.24, -.42, 0], [0, -.42 - fire, 0], stroke_width=0, fill_color=MEAS, fill_opacity=.95))
        a.add(Polygon([-.6, .1, 0], [-.45, .75, 0], [.45, .75, 0], [.6, .1, 0], color=WHITE, fill_color="#c9ced8", fill_opacity=1, stroke_width=3), Rectangle(width=.24, height=.24, color=WHITE, fill_color=EST if window else "#223", fill_opacity=1, stroke_width=2).move_to([-.3, .46, 0]),
              Rectangle(width=1.5, height=.5, color=WHITE, fill_color="#c89b3c", fill_opacity=1, stroke_width=3).move_to([0, -.17, 0]), Line([-.7, -.3, 0], [-1.1, -.95, 0], color=WHITE, stroke_width=5), Line([.7, -.3, 0], [1.1, -.95, 0], color=WHITE, stroke_width=5))
        return ok(a.scale(k, about_point=ORIGIN).rotate(-lean * DEGREES, about_point=ORIGIN).shift(pic(at)))

    def goal_(self, p, r=.2):
        return ok(self.x_(np.asarray(p, float), EST, r))

    def clock(self, at, share, R=1.5):
        c = pic(at)
        return ok(VGroup(Circle(R, color=WHITE, fill_color="#14141c", fill_opacity=1, stroke_width=6).move_to(c), Sector(radius=R * .9, angle=share * TAU, start_angle=PI / 2 - share * TAU + 1e-3, color=EST, fill_opacity=.75, stroke_width=0, arc_center=c)))


__all__ = ["LandingPictures", "GROUND_", "ok"]
