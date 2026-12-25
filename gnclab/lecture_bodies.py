"""Pictures for lectures about rigid bodies: satellites, dumbbells, spinning parts, angular momentum.

``BodyPictures`` is a mixin next to ``ScriptedLecture``, like ``AttitudePictures``. Colours: the turning rate is
yellow (``VEC``), the angular momentum is violet (``HC``), a torque is pink (``TC``).
"""

from __future__ import annotations

import numpy as np
from manim import (DOWN, GREEN, GREY_A, GREY_B, GREY_D, LEFT, ORIGIN, RIGHT, UP, WHITE, Circle, Dot, Ellipse, FadeIn, Line, Polygon, Rectangle,
                   RoundedRectangle, Text, Triangle, VGroup, VMobject, always_redraw)

from gnclab.lecture_kit import AXES, BLAB, GREYN, MS, Solid, arrow2, box_faces, column, place_label, skew, tex, txt, unit

HC = "#d78bff"                                   # angular momentum
TC = "#ff7f9f"                                   # torque
GOLD_, PANEL = "#c9a24a", "#2f5fb3"
OM = r"\boldsymbol\omega"
HV = r"\mathbf H"
TAU_ = r"\boldsymbol\tau"


def cylinder_faces(axis, r0, r1, z0, z1, colors, n=16, caps=True):
    """Side faces (and caps) of a cylinder or a cone along a body axis (0, 1, 2). colors: one, or a list used in turn."""
    j, k = (axis + 1) % 3, (axis + 2) % 3
    colors = colors if isinstance(colors, (list, tuple)) else [colors]
    a = np.linspace(0, 2 * np.pi, n + 1)

    def pt(r, q, z):
        p = np.zeros(3)
        p[j], p[k], p[axis] = r * np.cos(q), r * np.sin(q), z
        return p
    out = []
    for i, (q0, q1) in enumerate(zip(a, a[1:])):
        m = (q0 + q1) / 2
        nrm = pt(1, m, (r0 - r1) / max(z1 - z0, 1e-9))
        out.append((np.array([pt(r0, q0, z0), pt(r1, q0, z1), pt(r1, q1, z1), pt(r0, q1, z0)]), unit(nrm), colors[i * len(colors) // n]))
    if caps:
        for r, z, s in ((r0, z0, -1), (r1, z1, 1)):
            if r > 1e-6:
                nn = np.zeros(3)
                nn[axis] = s
                out.append((np.array([pt(r, q, z) for q in a[:-1]]), nn, colors[0]))
    return out


def pencil(view, getR, scale=1.0, live=True, wires=True):
    """A long thin satellite along the body axis 2, with stripes that show the roll and four wires (sketch)."""
    f = cylinder_faces(1, 0.17, 0.17, -1.25, 0.95, ["#dfe4ea", "#dfe4ea", "#8a94a1", "#dfe4ea"])
    f += cylinder_faces(1, 0.17, 0.02, 0.95, 1.35, "#c9a24a")
    if wires:
        for c, s in (((0.55, -0.3, 0), (0.78, 0.03, 0.03)), ((-0.55, -0.3, 0), (0.78, 0.03, 0.03)),
                     ((0, -0.3, 0.55), (0.03, 0.03, 0.78)), ((0, -0.3, -0.55), (0.03, 0.03, 0.78))):
            f += box_faces(c, s, GREY_A)
    return Solid(view, getR, f, scale, live)


def screen_axes(o, L, names=(BLAB[0], BLAB[1], BLAB[2]), colors=(AXES[0], AXES[1], AXES[2]), out=True, size=MS):
    """Three body axes for a flat picture: the first to the right, the second up, the third towards the viewer."""
    o = np.asarray(o, float)
    g = VGroup(arrow2(o, o + L * RIGHT, colors[0]), arrow2(o, o + L * UP, colors[1]))
    g.add(tex(names[0], size=size, color=colors[0]).next_to(o + L * RIGHT, RIGHT, buff=0.1),
          tex(names[1], size=size, color=colors[1]).next_to(o + L * UP, UP, buff=0.1))
    if out:
        c = Circle(0.17, color=colors[2], stroke_width=5).move_to(o).set_fill("#000000", 1)
        g.add(VGroup(c, Dot(o, radius=0.06, color=colors[2])), tex(names[2], size=size, color=colors[2]).next_to(c, DOWN + RIGHT, buff=0.02))
    return g


def towards(at, color, away=False, r=0.2):
    """The symbol for an arrow towards the viewer (a dot) or away from the viewer (a cross)."""
    c = Circle(r, color=color, stroke_width=5).move_to(at).set_fill("#000000", 1)
    if not away:
        return VGroup(c, Dot(at, radius=0.35 * r, color=color))
    k = 0.6 * r
    return VGroup(c, *[Line(np.asarray(at) + [-k, s * k, 0], np.asarray(at) + [k, -s * k, 0], color=color, stroke_width=5) for s in (1, -1)])


def weight(at, r=0.26, color=GREY_A):
    return Circle(r, color=GREY_D, stroke_width=3, fill_color=color, fill_opacity=1).move_to(at)


def free_spin(I, w0, T, dt=0.02, sign=-1, align=None):
    """Torque-free motion (M&C Eqs. 3.81 and 3.3) with the Runge-Kutta method: times, body rates, attitudes (rows = body axes
    in N). align=k starts with H along n3 and the body axis k close to it. sign=+1 is the wrong sign of the cross product."""
    I = np.asarray(I, float)
    J = np.linalg.inv(I)
    w, A = np.array(w0, float), np.eye(3)
    if align is not None:
        A = np.array([np.eye(3)[(2 + i - align) % 3] for i in range(3)])
        z = unit((I @ w) @ A)
        x = unit(np.array([1., 0, 0]) - z[0] * z)
        A = A @ np.stack([x, np.cross(z, x), z], 1)

    def f(w, A):
        return J @ (sign * np.cross(w, I @ w)), -skew(w) @ A
    W, R = [w], [A]
    for _ in range(int(round(T / dt))):
        a = f(w, A)
        b = f(w + dt / 2 * a[0], A + dt / 2 * a[1])
        c = f(w + dt / 2 * b[0], A + dt / 2 * b[1])
        d = f(w + dt * c[0], A + dt * c[1])
        w, A = (x + dt / 6 * (p + 2 * q + 2 * r + s) for x, p, q, r, s in zip((w, A), a, b, c, d))
        W.append(w)
        R.append(A)
    return np.arange(len(W)) * dt, np.array(W), np.array(R)


class BoomSat:
    """The satellite of module 2, seen along axis one: bus, boom and panel. Positions are (b2, b3) in metres from the bus centre."""

    def __init__(self, o, s, ref=(0.0, 0.0), panel=(2.4, 0.6)):
        self.o, self.s, self.ref, self.pan = np.array([o[0], o[1], 0.0]), s, np.asarray(ref, float), np.asarray(panel, float)

    def at(self, y, z):
        return self.o + self.s * np.array([y - self.ref[0], z - self.ref[1], 0])

    def bus(self):
        return Rectangle(width=1.64 * self.s, height=1.45 * self.s, color=GOLD_, fill_color=GOLD_, fill_opacity=0.55, stroke_width=4).move_to(self.at(0, 0))

    def boom(self):
        return Line(self.at(0.82, 0.3), self.at(self.pan[0] - 0.49, self.pan[1]), color=GREY_B, stroke_width=6)

    def panel(self):
        return Rectangle(width=0.98 * self.s, height=max(0.12, 0.08 * self.s), color=PANEL, fill_color=PANEL, fill_opacity=1, stroke_width=2).move_to(self.at(*self.pan))

    def all(self):
        return VGroup(self.boom(), self.bus(), self.panel())

    def cross(self, y, z, color=WHITE, r=0.13):
        p = self.at(y, z)
        return VGroup(Circle(r, color=color, stroke_width=4).move_to(p), Line(p + r * LEFT, p + r * RIGHT, color=color, stroke_width=4),
                      Line(p + r * UP, p + r * DOWN, color=color, stroke_width=4))


class BodyPictures:
    """Methods for ScriptedLecture."""

    def lines(self, t, items, rt=0.8):
        """Cue after cue: (phrase, mobject) or (phrase, [animations])."""
        for cue, m in items:
            t.at(cue, *(m if isinstance(m, (list, tuple)) else [FadeIn(m)]), rt=rt)

    def words(self, rows, at, size=34, buff=0.45, colors=None):
        return column(*[txt(s, size, (colors or [WHITE] * len(rows))[k]) for k, s in enumerate(rows)], buff=buff).move_to(at)

    def card(self, rows, at, w=4.4, size=32, color=GREY_B):
        """A sheet of paper with a few lines."""
        g = VGroup(*[r if not isinstance(r, str) else Text(r, font_size=size) for r in rows]).arrange(DOWN, buff=0.28)
        b = RoundedRectangle(width=max(w, g.width + 0.7), height=g.height + 0.8, corner_radius=0.15, color=color, fill_color="#10141b", fill_opacity=1, stroke_width=4)
        return VGroup(b, g).move_to(at)

    def bar(self, x, y0, h, color, name=None, val=None, w=0.9, size=34):
        b = Rectangle(width=w, height=max(0.03, h), color=color, fill_color=color, fill_opacity=0.85, stroke_width=2).move_to([x, y0, 0], aligned_edge=DOWN)
        g = VGroup(b)
        if name:
            g.add((name if not isinstance(name, str) else txt(name, size, color)).move_to([x, y0 - 0.42, 0]))
        if val:
            g.add(txt(val, size).next_to(b, UP, buff=0.14))
        return g

    def body_blob(self, o, k=1.0):
        """An irregular body: its outline, its mass points (relative to the centre of mass) and the centre."""
        a = np.linspace(0, 2 * np.pi, 80, endpoint=False)
        r = 1.5 + 0.28 * np.cos(2 * a + 0.4) + 0.2 * np.cos(3 * a - 1.0)
        P = np.stack([1.25 * r * np.cos(a), 0.95 * r * np.sin(a)], 1)
        from matplotlib.path import Path
        pa = Path(P)
        G = np.array([(x, y) for x in np.arange(-2.6, 2.61, 0.42) for y in np.arange(-2.2, 2.21, 0.42) if pa.contains_point((x, y))])
        c = G.mean(0)
        o = np.asarray(o, float)
        out = Polygon(*[o + k * np.array([*(p - c), 0]) for p in P], color=GREY_B, fill_color=GREY_D, fill_opacity=0.5, stroke_width=5)
        dots = VGroup(*[Dot(o + k * np.array([*(p - c), 0]), radius=0.05, color=GREY_A) for p in G])
        return out, dots, (G - c) * k


    def horse(self, a, o, R=1.9, k=1.0):
        """A carousel horse from above at the angle a (tracker, rad) on a circle about o. It looks along the circle."""
        def make():
            q = a.get_value()
            b = VGroup(Ellipse(width=1.0, height=0.42, color="#a9744f", fill_color="#a9744f", fill_opacity=1, stroke_width=2),
                       Triangle(color="#a9744f", fill_color="#a9744f", fill_opacity=1, stroke_width=1).scale(0.22).rotate(-np.pi / 2).move_to([0.6, 0, 0]))
            return b.scale(k, about_point=ORIGIN).rotate(q + np.pi / 2, about_point=ORIGIN).shift(np.asarray(o) + R * np.array([np.cos(q), np.sin(q), 0]))
        return always_redraw(make)

    # -- charts ------------------------------------------------------------------------
    def chart(self, o, w, h, xr, yr, xname=None, yname=None, size=30):
        """Two axes with the lower left corner at o. Returns the axes and a function (x, y) -> point."""
        o = np.array([o[0], o[1], 0.0])

        def P(x, y):
            return o + np.array([w * (x - xr[0]) / (xr[1] - xr[0]), h * (y - yr[0]) / (yr[1] - yr[0]), 0])
        y0 = P(xr[0], min(max(0, yr[0]), yr[1]))
        g = VGroup(Line(o, o + h * UP, color=GREY_B, stroke_width=4), Line(y0, y0 + w * RIGHT, color=GREY_B, stroke_width=4))
        if xname:
            g.add(txt(xname, size, GREY_B).move_to([o[0] + w, y0[1] - 0.35, 0], aligned_edge=RIGHT))
        if yname:
            g.add(txt(yname, size, GREY_B).move_to([o[0], o[1] + h + 0.3, 0], aligned_edge=LEFT))
        return g, P

    def curve(self, P, xs, ys, color, sw=6):
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([P(x, y) for x, y in zip(xs, ys)])

    # -- a satellite with one wheel, seen from above -------------------------------------
    def wheel_sat(self, o, body, wheel, k=1.0):
        """body and wheel: trackers (rad). The wheel angle counts from the reference frame."""
        o = np.array([o[0], o[1], 0.0])

        def make():
            g = VGroup(Rectangle(width=2.6, height=2.6, color=GOLD_, fill_color=GOLD_, fill_opacity=0.35, stroke_width=5),
                       *[Rectangle(width=1.5, height=0.85, color=PANEL, fill_color=PANEL, fill_opacity=1, stroke_width=2).move_to([s * 2.15, 0, 0]) for s in (-1, 1)])
            g.rotate(body.get_value(), about_point=ORIGIN)
            q = wheel.get_value()
            g.add(Circle(0.85, color=GREEN, stroke_width=9, fill_color="#10141b", fill_opacity=1),
                  *[Line(ORIGIN, 0.85 * np.array([np.cos(q + i * np.pi / 2), np.sin(q + i * np.pi / 2), 0]), color=GREEN if i else WHITE, stroke_width=7) for i in range(4)],
                  Dot(ORIGIN, radius=0.12, color=WHITE))
            return g.scale(k, about_point=ORIGIN).shift(o)
        return always_redraw(make)

    # -- the momentum sphere ---------------------------------------------------------------
    def smap(self, v, I=(1., 2., 3.), minor=(.06, .16, .28, .41), major=(.012, .04, .08, .127), colors=("#ff8a80", "#7fc4ff"), names=True, sw=4, reach=1.38):
        """Curves of constant energy on the sphere of constant H, in principal axes (M&C Fig. 3.2): (ball, loops around
        axis 1, loops around axis 3, separatrices, axes). Only the front is drawn. minor and major count the energy (2T, for
        H = 1) from the value of the clean spin about that axis."""
        q = np.linspace(0, 2 * np.pi, 181)
        a, b, c = (1 / np.asarray(I, float))
        ball = Circle(v.s, color=GREY_B, fill_color="#1c2a3f", fill_opacity=1, stroke_width=4).move_to(v.o)
        g1, g3 = VGroup(), VGroup()
        for k in minor:                                            # 2T = a - k
            y, z = np.sqrt(k / (a - b)) * np.cos(q), np.sqrt(k / (a - c)) * np.sin(q)
            for s in (1, -1):
                g1.add(self.front(v, np.stack([s * np.sqrt(1 - y * y - z * z), y, z], 1), colors[0], sw))
        for k in major:                                            # 2T = c + k
            x, y = np.sqrt(k / (a - c)) * np.cos(q), np.sqrt(k / (b - c)) * np.sin(q)
            for s in (1, -1):
                g3.add(self.front(v, np.stack([x, y, s * np.sqrt(1 - x * x - y * y)], 1), colors[1], sw))
        r = np.sqrt((a - b) / (b - c))                             # h3 / h1 on the separatrices, where 2T = b
        sep = VGroup(*[self.front(v, np.stack([np.cos(q) / np.hypot(1, r), np.sin(q), s * r * np.cos(q) / np.hypot(1, r)], 1), WHITE, sw + 3) for s in (1, -1)])
        ax = VGroup()
        for i in range(3):
            e = np.eye(3)[i]
            d = v.raw(e)
            p = v.p(max(reach, 1.14 / np.linalg.norm(d)) * e)      # an axis towards the viewer ends outside the ball
            ax.add(arrow2(v.p(e), p, AXES[i], 7))
            if names:
                lab = tex(BLAB[i], size=MS, color=AXES[i])
                ax.add(lab)
                place_label(lab, p, d)
        return ball, g1, g3, sep, ax

    def front(self, v, P, color, sw=4, level=0.0):
        """The part of a curve on the unit sphere that the viewer sees."""
        out, run = VGroup(), []
        for p, ok in [*zip(P, P @ v.toward > level), (None, False)]:
            if ok:
                run.append(v.p(p))
                continue
            if len(run) > 1:
                out.add(VMobject(color=color, stroke_width=sw).set_points_as_corners(run))
            run = []
        return out


__all__ = ["HC", "TC", "GOLD_", "PANEL", "OM", "HV", "TAU_", "cylinder_faces", "pencil", "screen_axes", "towards", "weight", "free_spin", "BoomSat", "BodyPictures",
           "GREYN", "GREEN", "ORIGIN", "VMobject"]
