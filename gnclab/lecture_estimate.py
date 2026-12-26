"""Pictures for the estimation lectures: clouds, covariance ellipses, strips, bell curves."""

from manim import *
import numpy as np

from gnclab.lecture_kit import *
from gnclab.lecture_orbits import T

MONO = "DejaVu Sans Mono"
CLOUD, TRUTH, MEAS, EST = "#7fc4ff", "#83C167", "#ffb454", YELLOW          # samples, the truth, a measurement, the estimate


def cov2(s1, s2, rho):
    return np.array([[s1 * s1, rho * s1 * s2], [rho * s1 * s2, s2 * s2]])


def draws(P, n, seed=4, m=(0, 0)):
    """n samples whose sample mean and sample covariance are exactly m and P."""
    z = np.random.default_rng(seed).normal(size=(n, 2))
    z -= z.mean(0)
    z = z @ np.linalg.inv(np.linalg.cholesky(z.T @ z / (n - 1))).T
    w, V = np.linalg.eigh(np.asarray(P, float))
    return np.asarray(m) + z @ (V * np.sqrt(np.maximum(w, 0))).T


def pic(o):
    return np.array([o[0], o[1], 0.0])


class EstimatePictures:
    """Methods for ScriptedLecture."""

    def rows(self, t, items, x=0.0, y=1.1, dy=1.1, size=46, left=False):
        """One line of text per cue: (cue, words, colour)."""
        for k, (cue, s, c) in enumerate(items):
            m = s.copy() if isinstance(s, Mobject) else T(s, x, y - dy * k, size, c)
            m.move_to([x, y - dy * k, 0], aligned_edge=LEFT if left else ORIGIN)
            t.at(cue, FadeIn(m), rt=.8)

    def mono(self, s, x, y, size=44, c=WHITE):
        return Text(s, font=MONO, font_size=size, color=c).move_to([x, y, 0])

    def bell(self, o, w, h, color=CLOUD, s=1.0, span=3.4, fill=None):
        """A bell curve over the point o. w: width of one sigma on the screen. fill: (from, to) in sigma."""
        o = pic(o)

        def p(q):
            return o + np.array([w * s * q, h / s * np.exp(-q * q / 2), 0])
        g = VGroup(VMobject(color=color, stroke_width=7).set_points_as_corners([p(q) for q in np.linspace(-span, span, 90)]))
        if fill:
            q = np.linspace(*fill, 50)
            g.add_to_back(Polygon(o + w * s * fill[0] * RIGHT, *[p(x) for x in q], o + w * s * fill[1] * RIGHT, color=color, fill_color=color, fill_opacity=.4, stroke_width=0))
        return g

    def cross_axes(self, o, L, names=("east", "north"), deg=0.0, color=GREY_B, size=34, back=.85):
        """Two axes through o, turned by deg, with their names at the tips."""
        o, a = pic(o), np.radians(deg)
        g = VGroup()
        for k, (l, s) in enumerate(zip(L if isinstance(L, (list, tuple)) else (L, L), names)):
            d = np.array([np.cos(a + k * PI / 2), np.sin(a + k * PI / 2), 0])
            g.add(arrow2(o - back * l * d, o + l * d, color, sw=5))
            if s:
                m = s.copy() if isinstance(s, Mobject) else txt(s, size, color)
                g.add(m.move_to(o + l * d + (m.width / 2 + .15) * d * abs(d[0]) + .32 * d * abs(d[1])))
        return g

    def cloud(self, o, k, X, color=CLOUD, r=.045, op=.8):
        o = pic(o)
        g = VGroup(*[Dot(o + k * np.array([x, y, 0]), radius=r, color=color, fill_opacity=op) for x, y in X])
        g.audit_ok = True
        return g

    def ell(self, o, k, P, color=EST, n=2.0, sw=6, dashed=False, fill=0.0):
        """The contour of n sigma of the covariance P, k screen units per unit."""
        w, V = np.linalg.eigh(np.asarray(P, float))
        q = np.linspace(0, TAU, 121)
        X = (V * np.sqrt(np.maximum(w, 1e-9))) @ np.stack([np.cos(q), np.sin(q)]) * n * k
        m = VMobject(color=color, stroke_width=sw, fill_color=color, fill_opacity=fill).set_points_as_corners([pic(o) + np.array([x, y, 0]) for x, y in X.T])
        return DashedVMobject(m, 40) if dashed else m

    def strip(self, o, deg, s, L=3.0, color=MEAS, op=.35, k=1.0):
        """What one distance measurement along the direction deg says: a strip across it, one sigma to each side."""
        a = np.radians(deg)
        u, v = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        o = pic(o)
        band = Polygon(*[o + k * s * i * u + L * j * v for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], color=color, fill_color=color, fill_opacity=op, stroke_width=0)
        return VGroup(band, Line(o - L * v, o + L * v, color=color, stroke_width=5))

    def boat(self, at, k=1.0, deg=0.0, color=WHITE):
        """A small boat from above, its bow in the direction deg."""
        hull = VMobject(color=color, fill_color=GREY_D, fill_opacity=1, stroke_width=4).set_points_smoothly([[-.5, -.2, 0], [.2, -.22, 0], [.65, 0, 0], [.2, .22, 0], [-.5, .2, 0]])
        hull.add_line_to(np.array([-.5, -.2, 0]))
        return VGroup(hull, Rectangle(width=.35, height=.2, color=color, fill_color=color, fill_opacity=1, stroke_width=1).move_to([-.1, 0, 0])).scale(k, about_point=ORIGIN).rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))

    def table(self, o=(-6.0, -2.55), w=7.4, h=4.6, xr=(0, 9), yr=(0, 7), ticks=(2, 4, 6, 8), yt=(2, 4, 6)):
        """The table of Vallado's marble (Example 10-1): place x, height y."""
        g, P = self.chart(o, w, h, xr, yr)
        for x in ticks:
            g.add(txt(str(x), 30, GREY_B).move_to(P(x, yr[0]) + .33 * DOWN))
        for y in yt:
            g.add(txt(str(y), 30, GREY_B).move_to(P(xr[0], y) + .33 * LEFT))
        g.add(txt("x", 34, GREY_B).move_to(P(xr[1], yr[0]) + .33 * DOWN), txt("y", 34, GREY_B).move_to(P(xr[0], yr[1]) + .33 * LEFT))
        return g, P

    def mat2(self, A, at, size=64, d=1, color=WHITE, pre="", post="", rows=None):
        s = r" \\ ".join(" & ".join(x if isinstance(x, str) else f"{x:.{d}f}" for x in r) for r in A)
        return tex(pre + r"\begin{bmatrix}" + s + r"\end{bmatrix}" + post, size=size, color=color).move_to(pic(at))

    def specks(self, pts, color=CLOUD, r=.03, op=.75):
        """Many small dots in one object (fast)."""
        m = VMobject(color=color, stroke_width=0, fill_color=color, fill_opacity=op)
        for c in pts:
            m.start_new_path(c + r * RIGHT)
            for d in (UP, LEFT, DOWN, RIGHT):
                m.add_line_to(c + r * d)
        m.audit_ok = True
        return m

    def graph(self, xr, yr, yt=(), xname="time", o=(-5.6, -2.4), w=8.0, h=4.4, yname=None):
        """A chart with a few numbers on the upright axis: (axes, P)."""
        g, P = self.chart(o, w, h, xr, yr)
        for v in yt:
            g.add(txt(str(v), 30, GREY_B).move_to(P(xr[0], v) + .4 * LEFT))
        g.add(txt(xname, 30, GREY_B).move_to([o[0] + w - .5, o[1] - .35, 0]))
        if yname:
            g.add(txt(yname, 32, GREY_B).move_to([o[0], o[1] + h + .35, 0], aligned_edge=LEFT))
        return g, P

    def zone(self, P, x0, x1, lo, hi, color=GREEN, op=.28):
        return Polygon(P(x0, lo), P(x1, lo), P(x1, hi), P(x0, hi), stroke_width=0, fill_color=color, fill_opacity=op)

    def area(self, P, xs, lo, hi, color, op=.3):
        m = Polygon(*[P(x, y) for x, y in zip(xs, hi)], *[P(x, y) for x, y in zip(xs[::-1], np.asarray(lo)[::-1])], stroke_width=0, fill_color=color, fill_opacity=op)
        m.audit_ok = True
        return m

    def car(self, x, y=-.6, color=EST):
        """A small car from above."""
        return VGroup(RoundedRectangle(width=1.0, height=.5, corner_radius=.15, color=color, fill_color=color, fill_opacity=1), Rectangle(width=.4, height=.36, stroke_width=0, fill_color="#223", fill_opacity=1)).move_to([x, y, 0])


__all__ = ["MONO", "CLOUD", "TRUTH", "MEAS", "EST", "cov2", "draws", "pic", "EstimatePictures"]
