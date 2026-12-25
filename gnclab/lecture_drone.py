"""Pictures for the drone lectures of Module 10: the drone from above, sets of three arrows, the thrust, a loop."""

import numpy as np
from manim import *

from gnclab.lecture_estimate import EST, pic
from gnclab.lecture_kit import tex, txt as T_
from gnclab.lecture_landing import ok
from gnclab.lecture_orbits import arrow2

WORLD, BODY_, CCW, CW = "#9fb4d6", "#ffd166", "#ffb454", "#7fc4ff"
# rotor: (to the right, to the front) on the screen, seen from above. One and two spin counter-clockwise.
SPOTS = {1: (1, 1), 2: (-1, -1), 3: (-1, 1), 4: (1, -1)}
SPIN_LEFT = (1, 2)
# three arrows in a slanted view from behind and above: first, second, third (down). From above, first to second is clockwise.
SLANT = np.array([[.80, .42, 0], [.80, -.42, 0], [0, -1.0, 0]])


class DronePictures:
    def tri(self, at, names, color, L=1.7, size=38, deg=0.0, neg=False):
        """Three arrows (forward, right, down). deg turns the picture on the screen."""
        o, g = pic(at), VGroup()
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
        for a, n in zip(SLANT, names):
            v = np.array([c * a[0] - s * a[1], s * a[0] + c * a[1], 0]) * L
            g.add(arrow2(o, o + v, color, sw=9, tip=.25))
            if n:
                u = v / np.linalg.norm(v)
                g.add((tex(n[1:], size=size + 14, color=color) if n.startswith("$") else T_(n, size, color)).move_to(o + v + u * np.array([.28 + .13 * len(n), .38, 0])))
        g.add(Dot(o, radius=.1, color=color))
        return ok(g)

    def spinner(self, c, r, left, color, sw=7):
        """An arrow around c: to the left (counter-clockwise) or to the right."""
        a = Arc(radius=r, start_angle=.6 * PI if left else .4 * PI, angle=(1.55 if left else -1.55) * PI, arc_center=c, color=color, stroke_width=sw)
        a.add_tip(tip_length=.24, tip_width=.24)
        return ok(a)

    def over(self, at, k=1.0, deg=0.0, names=True, spin=True, on=(1, 2, 3, 4), nose=True, same=False):
        """The drone from above, nose up. on: the propellers in colour, the others are grey.
        same: all four spin to the left."""
        o, g = np.zeros(3), VGroup()
        for i, (x, y) in SPOTS.items():
            g.add(Line(o, [1.35 * x, 1.35 * y, 0], color=GREY_B, stroke_width=13 * k))
        g.add(RoundedRectangle(width=.95, height=1.3, corner_radius=.2, stroke_width=0, fill_color=GREY_B, fill_opacity=1))
        if nose:
            g.add(Triangle(color=BODY_, fill_color=BODY_, fill_opacity=1, stroke_width=0).scale(.22).move_to([0, .38, 0]))
        for i, (x, y) in SPOTS.items():
            c, col = np.array([1.35 * x, 1.35 * y, 0]), (CCW if same or i in SPIN_LEFT else CW) if i in on else GREY_D
            g.add(Circle(.78, color=col, stroke_width=5, fill_color="#13253d", fill_opacity=1).move_to(c))
            if spin and i in on:
                g.add(self.spinner(c, .56, same or i in SPIN_LEFT, col, 6 * k + 1))
        g.scale(k, about_point=o).rotate(-np.radians(deg), about_point=o)
        if names:
            c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
            for i, (x, y) in SPOTS.items():
                p = 1.35 * k * np.array([c * x + s * y, -s * x + c * y, 0])
                g.add(Text(str(i), font_size=40 * k + 6, weight="BOLD", color=WHITE).move_to(p))
        return ok(g.shift(pic(at)))

    def roof(self, at, deg, L, color, k=1.0, sw=11):
        """The thrust: an arrow out of the roof of a drone at this place that leans to the right by deg."""
        u = np.array([np.sin(np.radians(deg)), np.cos(np.radians(deg)), 0])
        a = pic(at) + .45 * k * u
        return ok(arrow2(a, a + L * u, color, sw=sw, tip=.28))

    def ground(self, y=-2.3, x0=-6.5, x1=6.5, color="#5b8c5a"):
        return ok(Line([x0, y, 0], [x1, y, 0], color=color, stroke_width=9))

    def chain(self, names, y=0.0, x0=-5.6, x1=5.6, w=2.4, h=1.2, size=36, colors=None):
        """Blocks in a row with arrows between them: (blocks, arrows)."""
        n = len(names)
        X = np.linspace(x0, x1, n)
        b = [self.block(s, (x, y), (colors or [WHITE] * n)[i], w, h, size) for i, (s, x) in enumerate(zip(names, X))]
        a = [ok(arrow2([p + w / 2 + .05, y, 0], [q - w / 2 - .05, y, 0], WHITE, sw=6, tip=.22)) for p, q in zip(X, X[1:])]
        return b, a


__all__ = ["DronePictures", "WORLD", "BODY_", "CCW", "CW", "SPOTS", "SLANT"]
