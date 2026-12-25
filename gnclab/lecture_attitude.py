"""Pictures for lectures about attitude: quaternions as columns, circles and bars, turning frames.

``AttitudePictures`` is a mixin next to ``ScriptedLecture``::

    class Lecture(AttitudePictures, ScriptedLecture): ...

Conventions as in the course (M&C): scalar part last, passive attitude matrix.
"""

from __future__ import annotations

import numpy as np
from manim import (BLUE_B, DEGREES, DL, DOWN, GREY_A, GREY_B, GREY_D, LEFT, ORIGIN, RIGHT, UP, WHITE, Circle, DashedLine, Dot, FadeIn,
                   Line, MathTex, Rectangle, RoundedRectangle, VGroup, VMobject, always_redraw)
from scipy.spatial.transform import Rotation as _Rot

from gnclab.lecture_kit import (AXES, BLAB, C1, C2, C3, GREYN, MS, MT, RX, VEC, Grid, R3, View, arrow2, book, column, frame3, skew, spacecraft,
                                tex, txt, unit)

D = DEGREES
CS = BLUE_B                                                      # colour of the scalar part; the vector part is VEC
GH = r"\tfrac{\varphi}{2}"


def Q(e, a):
    """Quaternion of a turn by a about e, scalar last (M&C Eq. 2.124)."""
    return np.append(unit(e) * np.sin(a / 2), np.cos(a / 2))


def A_q(q):
    """Attitude matrix (M&C Eq. 2.125, first line)."""
    v, s = q[:3], q[3]
    return (s * s - v @ v) * np.eye(3) - 2 * s * skew(v) + 2 * np.outer(v, v)


def then(first, second):
    """The quaternion of two turns, from an independent library (scipy: active, Hamilton order)."""
    return (_Rot.from_quat(first) * _Rot.from_quat(second)).as_quat()


def flat(o, L, a):
    return np.asarray(o) + L * np.array([np.cos(a), np.sin(a), 0])


def qcol(vals, size=MT, d=2, name=None):
    """A quaternion as a column: vector part yellow, scalar part blue."""
    g = Grid([[v] for v in vals], size=size, d=d)
    for k in range(3):
        g.e[k][0].set_color(VEC)
    g.e[3][0].set_color(CS)
    if name is None:
        return g
    return VGroup(tex(name + " =", size=size + 4), g).arrange(RIGHT, buff=0.2)


class AttitudePictures:
    """Methods for ScriptedLecture. They return what a passage adds to the screen."""

    def stop(self, *mobs):
        for m in mobs:
            for f in m.get_family():
                f.clear_updaters()

    def level(self, *cols):
        """Give the rows of columns that stand side by side the same heights."""
        for row in zip(*cols):
            y = sum(m.get_y() for m in row) / len(row)
            for m in row:
                m.set_y(y)

    def goals(self, t, rows, cues, head=None, size=34, buff=0.6):
        r = column(*[txt(f"{k}   {s}", size) for k, s in enumerate(rows, 1)], buff=buff).move_to([0, -0.5 if head else -0.1, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([FadeIn(txt(head, 38, weight="BOLD").move_to([0, 2.3, 0]))] if head else [], rt=0.8 if head else 0.3)
        for m, w in zip(r, cues):
            t.at(w, FadeIn(m, shift=0.3 * RIGHT), rt=0.7)
        return r

    def flow(self, items, y=0.6, colors=None, w=3.4, size=32, msize=52):
        g = VGroup()
        n = len(items)
        for k, s in enumerate(items):
            c = (colors or [WHITE] * n)[k]
            b = RoundedRectangle(width=w, height=1.7, corner_radius=0.2, color=c, stroke_width=5)
            lab = VGroup(*[txt(x, size, c) if not x.startswith("$") else tex(x[1:], size=msize, color=c) for x in s]).arrange(DOWN, buff=0.18)
            g.add(VGroup(b, lab).move_to([(k - (n - 1) / 2) * (w + 1.2), y, 0]))
        ar = VGroup(*[arrow2(g[k].get_right() + 0.1 * RIGHT, g[k + 1].get_left() + 0.1 * LEFT, WHITE) for k in range(n - 1)])
        return g, ar

    def book_pic(self, getR, c=(-3.4, -0.3), s=1.75, labels=True, live=True):
        v = View(-62, 30).at(c, s)
        b = book(v, getR, 0.8, live=live)
        ax = frame3(v, lambda: 1.15 * np.asarray(getR()), BLAB if labels else [None] * 3, AXES, live=live, sw=6)
        return v, b, ax

    def spin_pic(self, a, c=(-4.4, -0.3), s=1.5, craft=True):
        """A frame that turns about the vertical axis by the tracker a (degrees)."""
        v = View(25, 26).at(c, s)
        getR = lambda: R3(a.get_value() * D)  # noqa: E731
        N = frame3(v, lambda: 1.2 * np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: 1.2 * getR(), [BLAB[0], BLAB[1], None], AXES)
        sc = spacecraft(v, getR, 0.85) if craft else VGroup()
        return v, N, B, sc

    def circle_q(self, o=(1.2, -0.3, 0), R=1.9, names=True):
        o = np.array(o, float)
        g = VGroup(Line(o + (R + .45) * LEFT, o + (R + .45) * RIGHT, color=GREY_B, stroke_width=4),
                   Line(o + (R + .4) * DOWN, o + (R + .4) * UP, color=GREY_B, stroke_width=4),
                   Circle(R, color=GREY_B, stroke_width=4).move_to(o))
        if names:
            g.add(tex(r"q_4", color=CS, size=MS).next_to(o + (R + .45) * RIGHT, RIGHT, buff=0.12),
                  tex(r"\mathbf q_v", color=VEC, size=MS).next_to(o + (R + .4) * UP, RIGHT, buff=0.15))
        return o, R, g

    def point(self, o, R, half_deg, color=WHITE, arms=True):
        p = flat(o, R, half_deg * D)
        g = VGroup()
        if arms:
            if abs(p[0] - o[0]) > 0.04:
                g.add(Line(o, [p[0], o[1], 0], color=CS, stroke_width=10))
            if abs(p[1] - o[1]) > 0.04:
                g.add(Line([p[0], o[1], 0], p, color=VEC, stroke_width=10))
        return g.add(Line(o, p, color=color, stroke_width=5), Dot(p, radius=0.14, color=color))

    def live_q(self, a, at, size=MT, e=(0, 0, 1)):
        return always_redraw(lambda: qcol(Q(e, a.get_value() * D), size=size).move_to(at))

    def live_deg(self, a, at, size=52, pre=r"\varphi ="):
        ref = MathTex(pre, r"0^\circ", font_size=size).move_to(at)
        l, y = ref[0].get_left() + 0.25 * LEFT, ref[1].get_bottom()[1]
        x = ref[1].get_left()[0] - 0.1

        def make():
            n = tex(rf"{round(a.get_value())}^\circ", size=size)
            return VGroup(ref[0].copy().move_to(l, aligned_edge=LEFT), n.move_to([x, y, 0], aligned_edge=DL))
        return always_redraw(make)

    def bars(self, vals, x0=1.2, y0=-2.0, h=3.6, dx=1.25, colors=None, names=None, w=0.75, nums=True):
        g = VGroup()
        for k, x in enumerate(vals):
            c = (colors or [VEC, VEC, VEC, CS])[k]
            b = Rectangle(width=w, height=max(0.03, h * x), color=c, fill_color=c, fill_opacity=0.85, stroke_width=2)
            b.move_to([x0 + k * dx, y0, 0], aligned_edge=DOWN)
            n = tex((names or [f"q_{i}^2" for i in range(1, 5)])[k], size=MS, color=c).move_to([x0 + k * dx, y0 - 0.42, 0])
            u = tex(f"{x:.2f}", size=MS).next_to(b, UP, buff=0.12) if nums else VGroup()
            g.add(VGroup(b, n, u))
        return g

    def q_def(self, size=72, at=(RX, 0.2, 0)):
        """q = [e sin(phi/2); cos(phi/2)] with reachable parts."""
        r1 = MathTex(r"\mathbf e", r"\,\sin", GH, font_size=size)
        r2_ = MathTex(r"\cos", GH, font_size=size)
        r1[0].set_color(VEC), r2_[0].set_color(CS)
        r2_.next_to(r1, DOWN, buff=0.45)
        body = VGroup(r1, r2_)
        w, h = body.width / 2 + 0.25, body.height / 2 + 0.22
        c = body.get_center()
        br = VGroup(*[VMobject(color=WHITE, stroke_width=5).set_points_as_corners(
            [c + [s * (w - .2), h, 0], c + [s * w, h, 0], c + [s * w, -h, 0], c + [s * (w - .2), -h, 0]]) for s in (-1, 1)])
        lhs = tex("q =", size=size).next_to(br, LEFT, buff=0.25)
        g = VGroup(lhs, br, r1, r2_).move_to(at)
        return g

    def q_form(self, y, size=60):
        f = MathTex("A(q)", "=", r"(q_4^2 - \lVert\mathbf q_v\rVert^2)\,I", r"\;-\;2\,q_4\,[\mathbf q_v\times]", r"\;+\;2\,\mathbf q_v\,\mathbf q_v^T", font_size=size)
        for k, c in ((2, C1), (3, C2), (4, C3)):
            f[k].set_color(c)
        return f.move_to([0, y, 0])

    def dial(self, o=(-3.4, -0.2, 0), R=2.2):
        """The spacecraft from above. Angles are counted from the right, counterclockwise."""
        o = np.array(o, float)
        return o, R, Circle(R, color=GREY_D, stroke_width=4).move_to(o)

    def hand(self, o, L, deg, color, sw=9, dashed=False):
        p = flat(o, L, deg * D)
        return DashedLine(o, p, color=color, stroke_width=sw, dash_length=0.15) if dashed else arrow2(o, p, color, sw, 0.3)

    def craft_top(self, o, deg, k=1.0):
        b = VGroup(Rectangle(width=0.9, height=0.7, color="#c9a24a", fill_color="#c9a24a", fill_opacity=1, stroke_width=2),
                   Rectangle(width=0.35, height=0.4, color=GREY_A, fill_color=GREY_A, fill_opacity=1, stroke_width=2).move_to([0.6, 0, 0]),
                   *[Rectangle(width=0.34, height=0.95, color="#2f5fb3", fill_color="#2f5fb3", fill_opacity=1, stroke_width=2).move_to([0, s * 0.85, 0]) for s in (-1, 1)])
        return b.scale(k).rotate(deg * D, about_point=ORIGIN).shift(o)


__all__ = ["D", "CS", "GH", "Q", "A_q", "then", "flat", "qcol", "AttitudePictures"]
