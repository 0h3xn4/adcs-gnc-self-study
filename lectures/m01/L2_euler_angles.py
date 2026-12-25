"""m01.L2 - Euler angles and gimbal lock: the pictures.

The words are in L2_euler_angles.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the multiplied-out 3-2-1 matrix
(derivation D2), the inverse rate map (derivation D3) or which elements give
the angles back (drills). Angles are read back with scipy, not written out.

Conventions (M&C): passive attitude matrix, r_B = A_BN r_N, with
A_BN = R1(phi) R2(theta) R3(psi): yaw psi, pitch theta, roll phi. Axis 1 is the
nose of the paper plane, axis 2 the right wing, axis 3 points down.
Sources: L2_euler_angles.sources.md.
"""

from manim import *
import numpy as np
from scipy.spatial.transform import Rotation as _Rot

from gnclab.lecture_anim import course_map
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
D = DEGREES


def A321(y, p, r):
    """A_BN from yaw, pitch, roll in radians: the first turn stands on the right (M&C Eq. 2.164, renamed)."""
    return R1(r) @ R2(p) @ R3(y)


for _a in [(40, 30, 20), (-120, 70, 150), (10, -80, -30)]:      # an independent library (scipy is active: transpose)
    assert np.allclose(A321(*np.radians(_a)), _Rot.from_euler("ZYX", _a, degrees=True).as_matrix().T)


def angles(A):
    """Yaw, pitch, roll in degrees."""
    return _Rot.from_matrix(np.asarray(A).T).as_euler("ZYX", degrees=True)


PSI, TH, PH = 40 * D, 30 * D, 20 * D
A_EX = A321(PSI, TH, PH)
R_N = np.array([0.60, 0.80, 0.90])
STEPS = [R_N, R3(PSI) @ R_N]
STEPS.append(R2(TH) @ STEPS[1])
STEPS.append(R1(PH) @ STEPS[2])
assert np.allclose(STEPS[3], A_EX @ R_N)
assert np.allclose(np.round(STEPS, 2), [[.60, .80, .90], [.97, .23, .90], [.39, .23, 1.27], [.39, .65, 1.11]])
A_123 = R3(PSI) @ R2(TH) @ R1(PH)                                # the same angles, roll first and yaw last
assert np.linalg.norm(A_123[0] - A_EX[0]) > 0.3
# atan2 against the inverse tangent
for _q, _t in ((150, -30), (-150, 30)):
    _y, _x = np.sin(_q * D), np.cos(_q * D)
    assert round(np.degrees(np.arctan(_y / _x))) == _t and round(np.degrees(np.arctan2(_y, _x))) == _q


def M_rates(th, ph):
    """omega_B = M [yaw rate, pitch rate, roll rate] (M&C Eq. 3.34, renamed)."""
    e = np.eye(3)
    return np.column_stack([R1(ph) @ R2(th) @ e[2], R1(ph) @ e[1], e[0]])


YAW_B = M_rates(TH, PH) @ [1.0, 0, 0]                            # only yaw changes, 1 deg/s
assert np.allclose(np.round(YAW_B, 2), [-0.50, 0.30, 0.81]) and abs(YAW_B @ YAW_B - 1) < 1e-12
assert np.allclose(YAW_B, A_EX @ [0, 0, 1])                      # it is n3, seen from the body
for _t in np.radians([0, 30, 60, 80, 89]):
    assert abs(abs(np.linalg.det(M_rates(_t, PH))) - np.cos(_t)) < 1e-12
W_FIX = np.array([0.3, 0.4, 0.5])                                # a small constant body rate, deg/s


def yaw_rate(th_deg):
    return np.linalg.solve(M_rates(np.radians(th_deg), PH), W_FIX)[0]


assert (r2(yaw_rate(60), 1), r2(yaw_rate(80), 1), round(yaw_rate(89))) == (1.2, 3.5, 35)
assert np.allclose(A321(PSI, PI / 2, PH)[0], [0, 0, -1])         # at 90 deg of pitch the nose is on the yaw axis
SEQ = [f"{a}{b}{c}" for a in "123" for b in "123" for c in "123" if a != b and b != c]
assert len(SEQ) == 12 and sum(len(set(s)) == 3 for s in SEQ) == 6

NAMES = ["yaw", "pitch", "roll"]
GRK = [r"\psi", r"\theta", r"\varphi"]
YPR = [C3, C2, C1]                                               # yaw is about axis 3, pitch 2, roll 1


def flat(o, L, a):
    return np.asarray(o) + L * np.array([np.cos(a), np.sin(a), 0])


# ---------------------------------------------------------------------------- the paper plane
_W = np.diag([1.0, -1.0, -1.0])
CAM = (126, 32)              # from behind and above, on the left: wings, nose and axes stay readable in every pose


class DView(View):
    """A camera for frames whose third axis points down."""

    @property
    def toward(self):
        return super().toward @ _W

    def raw(self, v):
        return super().raw(np.asarray(v, float) @ _W)


class DSolid(Solid):
    LIGHT = unit([0.4, -0.3, -0.9])


def paper_plane(view, getA, k=1.0, live=True):
    nose, kl, kr = [1.0, 0, 0], [-0.75, -0.07, 0], [-0.75, 0.07, 0]
    lw, rw, keel = [-0.75, -0.72, -0.08], [-0.75, 0.72, -0.08], [-0.75, 0, 0.3]
    f = []
    for tri, col in (((nose, kl, lw), "#eef1f5"), ((nose, rw, kr), "#eef1f5"), ((nose, keel, kl), "#b9c3d0"),
                     ((nose, kr, keel), "#b9c3d0")):
        p = np.array(tri, float)
        n = unit(np.cross(p[1] - p[0], p[2] - p[0]))
        f += [(p, n, col), (p, -n, col)]
    return DSolid(view, getA, f, k, live)


def rings(v, y, p, r, k=1.0, platform=True):
    """A platform in three rings. The platform stays; the outer ring is fixed to the spacecraft."""
    F1 = R3(y)
    F2 = R2(p) @ F1
    F3 = R1(r) @ F2
    back, front = VGroup(), VGroup()
    for (u, w), rad, col in (((F1[2], F1[1]), 1.0, C3), ((F2[1], F2[0]), 1.36, C2), ((F3[0], F3[2]), 1.72, C1)):
        q0 = np.arctan2(w @ v.toward, u @ v.toward)
        for g, a0, op in ((front, q0 - PI / 2, 1.0), (back, q0 + PI / 2, 0.45)):
            pts = [v.p(k * rad * (np.cos(q) * u + np.sin(q) * w)) for q in np.linspace(a0, a0 + PI, 28)]
            g.add(VMobject(color=col, stroke_width=11).set_points_smoothly(pts).set_stroke(opacity=op))
    for ax, a, b, col in ((F1[2], 0.3, 1.0, C3), (F1[1], 1.0, 1.36, C2), (F2[0], 1.36, 1.72, C1)):
        for s in (1, -1):
            (front if s * ax @ v.toward > 0 else back).add(
                Line(v.p(k * a * s * ax), v.p(k * b * s * ax), color=col, stroke_width=7))
    out = VGroup(back)
    if platform:
        out.add(DSolid(v, lambda: np.eye(3), box_faces((0, 0, 0), (0.6, 0.6, 0.6), "#d9dee6"), k, live=False))
    return out.add(front)


def globe(c, R, az=-60, el=25, step=30, color=GREY_B):
    """Longitude and latitude lines of a sphere (the side we see)."""
    v = View(az, el).at(c, R)
    g = VGroup(Circle(R, color=BLUE_D, stroke_width=4, fill_color="#12304f", fill_opacity=1).move_to([c[0], c[1], 0]))

    def curve(f, qs):
        run = []
        for q in qs:
            x = f(q)
            if x @ v.toward > 0.0:
                run.append(v.p(x))
            elif len(run) > 2:
                g.add(VMobject(color=color, stroke_width=4).set_points_smoothly(run).set_opacity(0.55))
                run = []
            else:
                run = []
        if len(run) > 2:
            g.add(VMobject(color=color, stroke_width=4).set_points_smoothly(run).set_opacity(0.55))
    for lo in range(0, 360, step):
        curve(lambda q, lo=lo: on_sphere(q, lo * D), np.linspace(-PI / 2, PI / 2, 60))
    for la in (-60, -30, 0, 30, 60):
        curve(lambda q, la=la: on_sphere(la * D, q + (az + 180) * D), np.linspace(0, TAU, 90))
    for m in g[1:]:
        m.set_fill(opacity=0)
    return v, g


def on_sphere(lat, lon):
    return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


class Lecture(ScriptedLecture):

    # ============================================================ small shared pictures
    def attitude(self, y=0, p=0, r=0):
        """Three trackers in degrees and the matrix they give."""
        T = [ValueTracker(x) for x in (y, p, r)]
        return T, lambda: A321(*[t.get_value() * D for t in T])

    def plane_pic(self, getA, c=(-3.5, -0.1), s=1.95, az=CAM[0], el=CAM[1], L=1.2, nlab=False, blab=True, k=0.95):
        v = DView(az, el).at(c, s)
        N = frame3(v, lambda: L * np.eye(3), NLAB if nlab else [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: L * np.asarray(getA()), BLAB if blab else [None] * 3, AXES)
        return v, N, B, paper_plane(v, getA, k)

    def product(self, size=72):
        """A_BN = R1(roll) R2(pitch) R3(yaw)."""
        f = tex("A_{BN}", "=", r"R_1(\varphi)", r"\,R_2(\theta)", r"\,R_3(\psi)", size=size)
        f[2].set_color(C1), f[3].set_color(C2), f[4].set_color(C3)
        return f

    def readout(self, T, at, size=40, names=True, d=0):
        """Yaw, pitch and roll as numbers that follow the trackers (or functions)."""
        out = VGroup()
        for i, t in enumerate(T):
            get = t.get_value if isinstance(t, ValueTracker) else t
            lab = txt(NAMES[i], TX, YPR[i])
            num = DecimalNumber(get(), d, font_size=size, unit=r"^\circ", color=YPR[i])
            row = VGroup(lab, num)
            lab.move_to([at[0], at[1] - 0.75 * i, 0], aligned_edge=LEFT)
            num.move_to([at[0] + 3.0, at[1] - 0.75 * i, 0], aligned_edge=RIGHT)
            num.add_updater(lambda m, get=get, i=i: m.set_value(get() + 0.0)
                            .move_to([at[0] + 3.0, at[1] - 0.75 * i, 0], aligned_edge=RIGHT))
            out.add(row)
        return out

    def axis_line(self, v, d, color, L=1.15, sw=5):
        d = unit(d)
        return DashedLine(v.p(-L * d), v.p(L * d), color=color, stroke_width=sw, dash_length=0.14)

    # ============================================================ opening
    def p_open_1(self, t):
        earth = VGroup(Circle(1.0, color=BLUE_D, fill_color=BLUE_E, fill_opacity=1, stroke_width=4)).move_to([-5.0, -1.3, 0])
        moon = Circle(0.45, color=GREY_B, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to([5.3, 1.5, 0])
        way = CubicBezier([-3.9, -1.0, 0], [-0.5, -2.4, 0], [2.0, 2.6, 0], [4.75, 1.5, 0], color=GREY_B, stroke_width=4)
        s = ValueTracker(0.02)

        def capsule():
            q = s.get_value()
            a = way.point_from_proportion(q)
            b = way.point_from_proportion(min(1, q + 0.01))
            c = VGroup(Rectangle(width=0.5, height=0.34, color=WHITE, fill_color=GREY_C, fill_opacity=1, stroke_width=4),
                       Polygon([0.25, 0.17, 0], [0.62, 0.05, 0], [0.62, -0.05, 0], [0.25, -0.17, 0], color=WHITE,
                               fill_color=GREY_B, fill_opacity=1, stroke_width=4))
            return c.rotate(angle_of_vector(b - a), about_point=ORIGIN).shift(a)
        cap = always_redraw(capsule)
        self.show([FadeIn(earth), FadeIn(moon), Create(way)], rt=1.2)
        self.add(cap)
        t.at("the Apollo spacecraft", s.animate(rate_func=linear).set_value(0.6), rt=3.2)
        # the platform in its three rings
        self.T, _ = self.attitude()
        v = DView(-62, 24).at((0, -0.2), 1.62)
        g = always_redraw(lambda: rings(v, *[x.get_value() * D for x in self.T]))
        t.go("a small platform")
        self.show([FadeIn(g)], rt=1.0)
        self.add(g)
        lab = txt("platform", TX).move_to([-5.0, 1.4, 0])
        r3_ = column(*[txt(x, TX, c) for x, c in (("ring 1", C3), ("ring 2", C2), ("ring 3", C1))], buff=0.3).move_to([5.0, 0.6, 0])
        t.at("three rings", LaggedStart(*[FadeIn(x) for x in r3_], lag_ratio=0.4), rt=1.2)
        t.at("could turn around it", self.T[2].animate.set_value(35), self.T[1].animate.set_value(28), self.T[0].animate.set_value(40), rt=2.4)
        t.at("kept its direction", FadeIn(lab), self.T[1].animate.set_value(-20), self.T[2].animate.set_value(-25), rt=1.8)

    def p_open_2(self, t):
        T, _ = self.attitude(40, -20, -25)
        v = DView(-62, 24).at((-3.4, -0.2), 1.62)
        g = always_redraw(lambda: rings(v, *[x.get_value() * D for x in T]))
        self.show([FadeIn(g)])
        self.add(g)
        t.at("the rings line up", *[x.animate.set_value(q) for x, q in zip(T, (0, 90, 0))], rt=2.6)
        n = txt("gimbal lock", 46, RED, weight="BOLD").move_to([RX, 1.8, 0])
        t.at("This is called gimbal lock", FadeIn(n, scale=1.2))
        rows = column(txt("a 4th ring: no lock", TX), txt("3 rings: simpler, cheaper", TX, VEC),
                      txt("procedures and a warning", TX), buff=0.55).move_to([RX, -0.9, 0])
        t.at("A fourth ring", FadeIn(rows[0]))
        t.at("three rings were simpler", FadeIn(rows[1]))
        t.at("operating procedures", FadeIn(rows[2]))

    def p_open_3(self, t):
        v = DView(-62, 24).at((-3.4, -0.2), 1.62)
        g = rings(v, 0, PI / 2, 0)
        w = column(txt("a machine of the 1960s", TX, GREY_B), txt("or in your software?", TX), buff=0.35).move_to([RX, 1.6, 0])
        self.show([FadeIn(g), FadeIn(w[0])], rt=0.8)
        t.at("modern software", FadeIn(w[1]))
        sym = VGroup(*[tex(GRK[i], size=88, color=YPR[i]) for i in range(3)]).arrange(RIGHT, buff=1.0).move_to([RX, -1.0, 0])
        t.at("with three angles", LaggedStart(*[FadeIn(s, scale=1.4) for s in sym], lag_ratio=0.4), rt=1.4)
        c = txt("three rings made of numbers", TX, VEC).move_to([RX, -2.4, 0])
        t.at("three rings out of numbers", FadeIn(c))
        t.at("the same lock", Indicate(sym, color=RED, scale_factor=1.12), rt=1.4)

    def p_open_4(self, t):
        rows = column(txt("1   use the three angles", 36), txt("2   find the lock", 36), txt("where it comes from", TX, GREY_B),
                      txt("what it does to your numbers", TX, GREY_B), txt("why no trick removes it", TX, GREY_B), buff=0.45)
        rows[2:].shift(0.8 * RIGHT)
        rows.move_to([0, -0.1, 0])
        self.show([FadeIn(rows[0])])
        for r, w in zip(rows[1:], ("looking for the lock", "where it comes from", "what it does to", "no clever trick")):
            t.at(w, FadeIn(r, shift=0.3 * RIGHT), rt=0.7)

    def p_open_5(self, t):
        m = course_map(self.lecture_id)
        self.mark_small(m)
        m.scale_to_fit_height(min(m.height, 5.5)).move_to([0, -0.15, 0])
        self.show([FadeIn(m)])
        t.at("lesson two", Indicate(m[2][1], color=YELLOW, scale_factor=1.1))
        t.go("We had a grey frame")
        v = View(55, 26).at((-3.4, -0.6), 2.1)
        N = frame3(v, lambda: 1.2 * np.eye(3), NLAB, [GREYN] * 3, live=False)
        A = R3(30 * D)
        B = frame3(v, lambda: 1.2 * A, [BLAB[0], BLAB[1], None], AXES, live=False)
        sc = spacecraft(v, lambda: A, 0.8, live=False)
        f = tex(r"\mathbf r_B", "=", "A_{BN}", r"\,\mathbf r_N", size=84).move_to([RX, 0.2, 0])
        f[0].set_color(C3), f[2].set_color(VEC), f[3].set_color(GREYN)
        self.show([FadeIn(N)])
        t.at("a coloured frame B", FadeIn(sc), FadeIn(B))
        t.at("The attitude matrix", FadeIn(f[2], scale=1.3))
        t.at("the numbers of a vector", FadeIn(f[3]))
        t.at("returns its numbers", FadeIn(f[:2]))

    def p_open_6(self, t):
        val = [[["1", "0", "0"], ["0", "c", "s"], ["0", "-s", "c"]], [["c", "0", "-s"], ["0", "1", "0"], ["s", "0", "c"]],
               [["c", "s", "0"], ["-s", "c", "0"], ["0", "0", "1"]]]
        num = {"c": np.cos(.3), "s": np.sin(.3), "-s": -np.sin(.3), "0": 0, "1": 1}
        assert all(np.allclose([[num[x] for x in r] for r in M], F(.3)) for M, F in zip(val, (R1, R2, R3)))
        gs = VGroup(*[Grid(M, size=48, dx=0.9, dy=0.75) for M in val]).arrange(RIGHT, buff=0.9).move_to([0, 0.6, 0])
        nm = VGroup(*[tex(f"R_{k + 1}(a)", size=52, color=AXES[k]).next_to(g, UP, buff=0.3) for k, g in enumerate(gs)])
        self.show([LaggedStart(*[AnimationGroup(FadeIn(g), FadeIn(n)) for g, n in zip(gs, nm)], lag_ratio=0.3)], rt=2.0)
        f = tex("A", "=", r"R_{\text{next}}", r"\;R_{\text{first}}", size=76).move_to([0, -1.9, 0])
        f[3].set_color(VEC)
        t.at("You multiply the matrices", FadeIn(f[:2]))
        t.at("the first turn stands", FadeIn(f[3], shift=0.4 * LEFT))
        t.at("each new turn", FadeIn(f[2], shift=0.4 * RIGHT))

    def p_open_7(self, t):
        nine = VGroup(*[Dot(radius=0.2) for _ in range(9)]).arrange_in_grid(3, 3, buff=0.45).move_to([-3.8, 0.4, 0])
        three = VGroup(*[tex(g, size=84, color=c) for g, c in zip(GRK, YPR)]).arrange(DOWN, buff=0.45).move_to([3.8, 0.4, 0])
        l1, l2 = txt("9 numbers", TX).next_to(nine, DOWN, buff=0.5), txt("3 angles?", TX, VEC).next_to(three, DOWN, buff=0.5)
        ar = arrow2([-1.8, 0.4, 0], [2.0, 0.4, 0], WHITE)
        self.show([FadeIn(nine), FadeIn(l1)])
        t.at("only three degrees of freedom", nine[3:].animate.set_opacity(0.2), rt=1.0)
        t.at("read nine numbers", nine.animate.set_opacity(1), rt=0.6)
        t.at("if three will do", GrowArrow(ar), FadeIn(three), FadeIn(l2), rt=1.0)

    def p_open_8(self, t):
        head = txt("After this lecture you can", 38, weight="BOLD").move_to([0, 2.3, 0])
        rows = column(*[txt(f"{k}   {s}", 34) for k, s in enumerate(
            ("build the matrix from yaw, pitch and roll", "get the angles back, in the right quadrant",
             "connect angle speeds and rotation rate", "explain gimbal lock to somebody else"), 1)], buff=0.6)
        rows.move_to([0, -0.5, 0])
        for r in rows:
            r[0].set_color(VEC)
        self.show([FadeIn(head)], rt=0.8)
        for r, w in zip(rows, ("Build the attitude", "Get the three angles", "Connect the speed", "And explain gimbal")):
            t.at(w, FadeIn(r, shift=0.3 * RIGHT), rt=0.8)

    # ============================================================ 1 three turns
    def p_three_1(self, t):
        self.T, getA = self.attitude()
        v, N, B, pl = self.plane_pic(getA)
        rows = column(txt("axis 1: the nose", 34, C1), txt("axis 2: the right wing", 34, C2), txt("axis 3: down", 34, C3),
                      buff=0.6).move_to([RX, 0.5, 0])
        self.show([FadeIn(pl)])
        for i, w in enumerate(("The nose is", "The right wing is", "axis three points down")):
            t.at(w, GrowArrow(B[i].arrow), FadeIn(B[i].lab), FadeIn(rows[i]))
        self.add(B)
        ok = txt("right-handed", 34, GREEN).move_to([RX, -1.7, 0])
        t.at("a proper right-handed", FadeIn(ok))

    def p_three_2(self, t):
        sets = []
        for x in (-4.4, 0, 4.4):
            T, getA = self.attitude()
            sets.append((T, *self.plane_pic(getA, (x, 0.3), 1.35, blab=False)))
        self.show([FadeIn(q[4]) for q in sets])
        for i, (x, w, name, swing) in enumerate(((-4.4, "about axis three", "yaw", 32), (0, "about axis two", "pitch", 32),
                                                 (4.4, "about axis one", "roll", 38))):
            T, v, N, B, pl = sets[i]
            k = 2 - i
            ax = self.axis_line(v, np.eye(3)[k], YPR[i], 1.35)
            lab = VGroup(txt(name, 40, YPR[i], weight="BOLD"), txt(f"axis {k + 1}", TX, GREY_B)).arrange(DOWN, buff=0.2).move_to([x, -2.3, 0])
            self.add(pl)
            t.at(w, FadeIn(ax), rt=0.7)
            t.do(T[i].animate.set_value(swing), rt=0.9)
            t.do(T[i].animate.set_value(-swing if i != 1 else -swing / 2), rt=1.2)
            t.at(f"That is {name}", FadeIn(lab), T[i].animate.set_value(0), rt=0.8)

    def p_three_3(self, t):
        c = np.array([0, -9.4, 0])
        earth = Circle(7.2, color=BLUE_D, fill_color=BLUE_E, fill_opacity=1, stroke_width=4).move_to(c)
        orb = Arc(10.0, 60 * D, 60 * D, arc_center=c, color=GREY_B, stroke_width=4)
        p = c + 10.0 * UP
        e = VGroup(Intersection(earth, Rectangle(width=13.2, height=2.6).move_to([0, -1.8, 0]), color=BLUE_D, fill_color=BLUE_E,
                                fill_opacity=1, stroke_width=4), txt("Earth", TX).move_to([0, -2.7, 0]))
        sc = VGroup(Rectangle(width=0.7, height=0.5, color="#c9a24a", fill_color="#c9a24a", fill_opacity=1),
                    Rectangle(width=0.16, height=1.5, color="#2f5fb3", fill_color="#2f5fb3", fill_opacity=1)).move_to(p)
        r = arrow2(p, p + 2.4 * RIGHT, C1, 9, 0.3)
        y = arrow2(p, p + 1.9 * DOWN, C3, 9, 0.3)
        pt = VGroup(Circle(0.24, color=C2, fill_color="#0b1a2e", fill_opacity=1, stroke_width=6), Dot(radius=0.09, color=C2)).move_to(p)
        assert np.allclose(np.cross([0, -1, 0], [1, 0, 0]), [0, 0, 1])          # axis 2 = axis 3 x axis 1: towards you
        self.show([FadeIn(e), Create(orb), FadeIn(sc)])
        t.at("The roll axis", GrowArrow(r), FadeIn(txt("roll: along the flight", TX, C1).next_to(r, UP, buff=0.25).shift(1.35 * RIGHT)))
        t.at("The yaw axis", GrowArrow(y), FadeIn(txt("yaw: down", TX, C3).next_to(y, RIGHT, buff=0.25).shift(0.2 * DOWN)))
        t.at("the pitch axis is", FadeIn(pt, scale=1.6), FadeIn(txt("pitch: towards you", TX, C2).next_to(p, LEFT, buff=0.75).shift(0.35 * UP)))

    def p_three_4(self, t):
        self.T, getA = self.attitude()
        v, N, B, pl = self.plane_pic(getA)
        self.show([FadeIn(N), FadeIn(pl), FadeIn(B)])
        self.add(pl, B)
        h = txt("three turns, one after the other", TS, VEC).move_to([RX, 1.6, 0])
        t.at("three of these turns", FadeIn(h))
        t.at("about an axis of", self.T[0].animate.set_value(45), rt=1.6)
        now = self.axis_line(v, R3(45 * D)[1], C2)
        old = self.axis_line(v, np.eye(3)[1], GREY_B, 1.15, 4)
        g = txt("the axis as it is now", TX, C2).move_to([RX, 0.1, 0])
        b = txt("not where it was", TX, GREY_B).move_to([RX, -0.8, 0])
        t.at("as it is now", FadeIn(now), FadeIn(g))
        t.at("where it was at the start", FadeIn(old), FadeIn(b))

    def p_three_5(self, t):
        self.T, getA = self.attitude()
        self.pp = v, N, B, pl = self.plane_pic(getA)
        rows = VGroup(*[tex(rf"\text{{{k}. {n}}}\quad {g} = {d}^\circ", size=52, color=c) for k, n, g, d, c in
                        ((1, "yaw", r"\psi", 40, C3), (2, "pitch", r"\theta", 30, C2), (3, "roll", r"\varphi", 20, C1))])
        rows.arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to([RX, 0.7, 0])
        self.show([FadeIn(N), FadeIn(pl), FadeIn(B)])
        self.add(pl, B)
        ax = lambda A, i, c: self.axis_line(v, A[i], c)  # noqa: E731
        l1 = ax(np.eye(3), 2, C3)
        t.at("First we yaw", FadeIn(rows[0]), FadeIn(l1), rt=0.6)
        t.do(self.T[0].animate.set_value(40), rt=2.0)
        l2 = ax(R3(PSI), 1, C2)
        t.at("Now we pitch", FadeOut(l1), FadeIn(rows[1]), FadeIn(l2), rt=0.7)
        t.at("The nose goes up", self.T[1].animate.set_value(30), rt=1.6, lead=1.0)
        l3 = ax(A321(PSI, TH, 0), 0, C1)
        t.at("And finally we roll", FadeOut(l2), FadeIn(rows[2]), FadeIn(l3), rt=0.7)
        t.do(self.T[2].animate.set_value(20), rt=1.8)
        s = txt("3-2-1 sequence", 42, VEC, weight="BOLD").move_to([RX, -1.7, 0])
        t.at("the three two one", FadeOut(l3), FadeIn(s, scale=1.2))
        t.at("axis three, then two", *[Indicate(r, color=WHITE) for r in rows], rt=1.4)

    def p_three_6(self, t):
        cards = VGroup(*[VGroup(RoundedRectangle(width=2.6, height=1.7, corner_radius=0.15, color=YPR[i], stroke_width=5),
                                tex(rf"R_{3 - i}({GRK[i]})", size=60, color=YPR[i]).shift(0.25 * UP), txt(NAMES[i], TX).shift(0.5 * DOWN))
                         for i in range(3)]).arrange(RIGHT, buff=0.6).move_to([0, 1.2, 0])
        q = tex("A_{BN}", "=", r"\Box", r"\ \Box", r"\ \Box", size=92).move_to([0, -1.5, 0])
        q[4].set_color(VEC)
        self.show([LaggedStart(*[FadeIn(c) for c in cards], lag_ratio=0.3)], rt=1.4)
        t.at("how to combine them", FadeIn(q))
        t.at("on the right", Indicate(q[4], color=VEC, scale_factor=1.4), rt=1.2)

    def p_three_7(self, t):
        f = self.product(80).move_to([-0.6, 0.9, 0])
        r = tex(r"\;\mathbf r_N", size=80, color=GREYN).next_to(f, RIGHT, buff=0.3)
        self.show([FadeIn(f[4], scale=1.3)])
        t.at("A B N equals", FadeIn(f[:2]), FadeIn(f[2]))
        t.at("times R two", FadeIn(f[3]))
        t.at("times R three", Indicate(f[4], color=C3))
        t.at("the vector standing", FadeIn(r))
        for k, w, n in ((4, "It meets yaw", "1st: yaw"), (3, "then pitch", "2nd: pitch"), (2, "then roll", "3rd: roll")):
            i = 4 - k
            t.at("and then roll" if k == 2 else w, FadeIn(txt(n, TX, YPR[i]).next_to(f[k], DOWN, buff=0.55 if k != 3 else 1.25)),
                 Indicate(f[k], color=WHITE), rt=0.8)

    def _pipe(self):
        xs = (-5.5, -1.85, 1.85, 5.5)
        cols = [colv(s, size=52, color=WHITE).move_to([x, 0.3, 0]) for s, x in zip(STEPS, xs)]
        links = []
        for i, (F, g, d) in enumerate((("R_3", r"\psi", 40), ("R_2", r"\theta", 30), ("R_1", r"\varphi", 20))):
            a = arrow2([xs[i] + 0.95, 0.3, 0], [xs[i + 1] - 0.95, 0.3, 0], YPR[i])
            links.append(VGroup(a, tex(rf"{F}({d}^\circ)", size=MS, color=YPR[i]).next_to(a, UP, buff=0.2),
                                txt(NAMES[i], TS, YPR[i]).next_to(a, DOWN, buff=0.25)))
        heads = [tex(r"\mathbf r_N", size=52, color=GREYN).next_to(cols[0], UP, buff=0.35),
                 tex(r"\mathbf r_B", size=52, color=C3).next_to(cols[3], UP, buff=0.35)]
        return cols, links, heads

    def p_three_8(self, t):
        self.pipe = cols, links, heads = self._pipe()
        cols[0].set_color(VEC)
        t.go("Take the arrow", lead=0.6)
        self.show([FadeIn(cols[0]), FadeIn(heads[0])])
        t.at("Yaw by forty", FadeIn(links[0]))
        t.at("leaves the third one", Indicate(cols[0].e[2][0], color=C3, scale_factor=1.4))
        t.at("We get", FadeIn(cols[1].br), rt=0.5)
        for i, w in enumerate(("zero point nine seven", "zero point two three", "still zero point nine")):
            t.at(w, FadeIn(cols[1].e[i][0], scale=1.4), rt=0.6)
        box = SurroundingRectangle(VGroup(cols[1].e[2][0]), color=C3, buff=0.1, stroke_width=5)
        t.do(Create(box), rt=0.6)
        self.boxes = [box]

    def p_three_9(self, t):
        cols, links, heads = self.pipe
        for k, (w1, w2, ws, i) in enumerate((("Pitch by thirty", "That gives", ("zero point three nine", "zero point two three", "one point two seven"), 1),
                                             ("And roll by twenty", "The result is", ("zero point three nine", "zero point six five", "one point one one"), 0))):
            c = cols[k + 2]
            t.at(w1, FadeIn(links[k + 1]))
            t.at(w2, FadeIn(c.br), rt=0.4)
            for j, w in enumerate(ws):
                t.at(w, FadeIn(c.e[j][0], scale=1.4), rt=0.6, nth=2 if k and j == 0 else 1)
            b = SurroundingRectangle(VGroup(c.e[i][0]), color=YPR[k + 1], buff=0.1, stroke_width=5)
            t.do(Create(b), rt=0.5)
            self.boxes.append(b)
        t.at("seen from the body", FadeIn(heads[1]))
        w = txt("each turn leaves one number alone: its own axis", TX, VEC).move_to([0, -2.4, 0])
        t.at("Each turn leaves", FadeIn(w), *[Indicate(b, color=WHITE, scale_factor=1.15) for b in self.boxes], rt=1.4)

    def p_three_10(self, t):
        s = VGroup(*[txt(x, 40, c, weight="BOLD") for x, c in (("yaw", C3), ("then", GREY_B), ("pitch", C2), ("then", GREY_B), ("roll", C1))])
        s.arrange(RIGHT, buff=0.4).move_to([0, 1.7, 0])
        f = self.product(80).move_to([0, -0.4, 0])
        self.show([FadeIn(s[0])], rt=0.8)
        t.at("then pitch", FadeIn(s[1:3]), rt=0.7)
        t.at("then roll", FadeIn(s[3:]), rt=0.7)
        t.at("In the matrix product", FadeIn(f))
        w = txt("first turn", TX, C3).next_to(f[4], DOWN, buff=0.5)
        t.at("the first turn stands", FadeIn(w), Indicate(f[4], color=VEC, scale_factor=1.2))

    # ============================================================ 2 names
    def _message(self, lines, w=6.4, h=2.2):
        box = RoundedRectangle(width=w, height=h, corner_radius=0.3, color=GREY_B, stroke_width=4, fill_color="#16263d", fill_opacity=1)
        tail = Polygon([-w / 2 + 0.5, -h / 2 + 0.03, 0], [-w / 2 + 1.2, -h / 2 + 0.03, 0], [-w / 2 + 0.35, -h / 2 - 0.45, 0], color="#16263d",
                       fill_color="#16263d", fill_opacity=1, stroke_width=0)
        return VGroup(tail, box, column(*lines, buff=0.3).move_to(box))

    def p_names_1(self, t):
        m = self._message([txt("The attitude is", TX, GREY_B), txt("10, 20, 30 degrees", 42)]).move_to([-3.0, 0.9, 0])
        self.show([FadeIn(m, shift=0.3 * UP)])
        G = Grid([["?"] * 3] * 3, size=56, dx=0.95, color=VEC).move_to([4.2, 0.9, 0])
        t.at("Could you build", FadeIn(G))
        w = txt("not enough to build the matrix", 34, RED).move_to([0, -1.9, 0])
        t.at("You couldn't", FadeIn(w), G.animate.set_color(RED))

    def p_names_2(self, t):
        self.show([FadeIn(txt("problem 1: the order", 36).move_to([0, 0.4, 0]))], rt=0.8)
        trk = []
        for x in (-3.4, 3.4):
            T = [ValueTracker(0) for _ in range(3)]
            if x < 0:
                getA = lambda T=T: R1(T[2].get_value() * D) @ R2(T[1].get_value() * D) @ R3(T[0].get_value() * D)  # noqa: E731
            else:
                getA = lambda T=T: R3(T[0].get_value() * D) @ R2(T[1].get_value() * D) @ R1(T[2].get_value() * D)  # noqa: E731
            v, N, B, pl = self.plane_pic(getA, (x, 0.2), 1.7, blab=False)
            trk.append((T, N, B, pl))
        w = txt("same three angles: 40°, 30°, 20°", TX, VEC).move_to([0, 2.45, 0])
        l1, l2 = txt("yaw, pitch, roll", TX).move_to([-3.4, -2.6, 0]), txt("roll, pitch, yaw", TX).move_to([3.4, -2.6, 0])
        t.go("With three turns")
        self.show([FadeIn(w), *[FadeIn(m) for g in trk for m in g[1:]]])
        for g in trk:
            self.add(g[3], g[2])
        T = trk[0][0]
        t.at("Here is the plane", FadeIn(l1), T[0].animate.set_value(40), rt=0.9)
        t.do(T[1].animate.set_value(30), rt=0.8)
        t.do(T[2].animate.set_value(20), rt=0.8)
        T = trk[1][0]
        t.at("And here it is", FadeIn(l2), rt=0.5)
        t.do(T[2].animate.set_value(20), rt=0.9)
        t.do(T[1].animate.set_value(30), rt=0.9)
        t.do(T[0].animate.set_value(40), rt=0.9)
        t.at("a different place", *[Indicate(g[2][0].arrow, color=C1, scale_factor=1.15) for g in trk], rt=1.2)

    def p_names_3(self, t):
        X1 = {a: x for a, x in zip("123", (-4.4, 0, 4.4))}
        n1, n2, n3, e2, e3 = VGroup(), VGroup(), VGroup(), VGroup(), VGroup()
        col = dict(zip("123", AXES))
        node = lambda s, p, z: tex(s, size=z, color=col[s]).move_to(p)  # noqa: E731
        i = 0
        for a in "123":
            pa = np.array([X1[a], 2.1, 0])
            n1.add(node(a, pa, 64))
            for m, b in enumerate([x for x in "123" if x != a]):
                pb = np.array([X1[a] + (-1.1, 1.1)[m], 0.6, 0])
                n2.add(node(b, pb, 56))
                e2.add(Line(pa + 0.35 * unit(pb - pa), pb - 0.35 * unit(pb - pa), color=GREY_B, stroke_width=4))
                for q, c in enumerate([x for x in "123" if x != b]):
                    pc = np.array([pb[0] + (-0.52, 0.52)[q], -0.8, 0])
                    n3.add(node(c, pc, 52))
                    e3.add(Line(pb + 0.35 * unit(pc - pb), pc - 0.33 * unit(pc - pb), color=GREY_B, stroke_width=4))
                    assert SEQ[i] == a + b + c
                    i += 1
        codes = VGroup(*[tex(s, size=MS).move_to([n3[k].get_x(), -1.65, 0]) for k, s in enumerate(SEQ)])
        self.show([], rt=0.4)
        t.at("any of three axes", LaggedStart(*[FadeIn(m, scale=1.4) for m in n1], lag_ratio=0.3), rt=1.0)
        t.at("a different axis", LaggedStart(*[FadeIn(VGroup(a, b)) for a, b in zip(e2, n2)], lag_ratio=0.15), rt=1.4)
        eq = tex("3", r"\times 2", r"\times 2", "= 12", size=64).move_to([0, -2.6, 0])
        t.at("again two choices", LaggedStart(*[FadeIn(VGroup(a, b)) for a, b in zip(e3, n3)], lag_ratio=0.08), rt=1.4)
        t.at("Three times two", FadeIn(eq[:3]))
        t.at("makes twelve", FadeIn(eq[3], scale=1.3), rt=0.7)
        t.at("twelve different sequences", LaggedStart(*[FadeIn(c) for c in codes], lag_ratio=0.08), rt=1.4)

    def _chips(self, names, y, color=WHITE, size=52):
        g = VGroup(*[VGroup(RoundedRectangle(width=1.6, height=0.9, corner_radius=0.15, color=color, stroke_width=4),
                            tex(n, size=size, color=color)) for n in names]).arrange(RIGHT, buff=0.35).move_to([0, y, 0])
        return g

    def p_names_4(self, t):
        asym, symm = [s for s in SEQ if len(set(s)) == 3], [s for s in SEQ if len(set(s)) == 2]
        a, b = self._chips(asym, 1.35), self._chips(symm, -1.35)
        la, lb = txt("three different axes", TX, GREY_B).next_to(a, UP, buff=0.3), txt("the last axis is the first again", TX, GREY_B).next_to(b, UP, buff=0.3)
        self.show([], rt=0.3)
        t.at("In six of them", FadeIn(a), FadeIn(la))
        i, j = asym.index("321"), symm.index("313")
        t.at("three two one", a[i].animate.set_color(VEC), rt=0.7)
        t.at("In the other six", FadeIn(b), FadeIn(lb))
        t.at("three one three", b[j].animate.set_color(VEC), rt=0.7)
        w = txt("spinning spacecraft, and orbits (Module 3)", TX, VEC).move_to([0, -2.6, 0])
        t.at("spinning spacecraft", FadeIn(w))
        t.at("Module three", Indicate(b[j], color=VEC, scale_factor=1.2))

    def p_names_5(self, t):
        xs, ys = (-4.0, 0.0, 4.2), (1.0, 0.0, -1.0)
        head = VGroup(txt("this course", 34).move_to([xs[1], 2.0, 0]), txt("Markley & Crassidis", 34).move_to([xs[2], 2.0, 0]))
        rows = VGroup(*[txt(n, 36, c).move_to([xs[0], y, 0]) for n, c, y in zip(NAMES, YPR, ys)])
        ours = VGroup(*[tex(g, size=68).move_to([xs[1], y, 0]) for g, y in zip(GRK, ys)])
        mc = VGroup(*[tex(g, size=68).move_to([xs[2], y, 0]) for g, y in zip((r"\varphi", r"\theta", r"\psi"), ys)])
        line = Line([-5.8, 1.5, 0], [6.4, 1.5, 0], color=GREY_B, stroke_width=4)
        self.show([FadeIn(txt("problem 2: the names", 36).move_to([0, 0.2, 0]))], rt=0.8)
        t.go("In this course")
        self.show([FadeIn(head[0]), FadeIn(line), FadeIn(rows)], rt=0.7)
        for w, k in (("phi is roll", 2), ("theta is pitch", 1), ("psi is yaw", 0)):
            t.at(w, FadeIn(ours[k], scale=1.4), rt=0.6)
        t.at("our main book", FadeIn(head[1]))
        t.at("always the first angle", FadeIn(mc), rt=1.0)
        w = txt("3-2-1 sequence", TS, GREY_B).move_to([xs[0], 2.0, 0])
        t.at("In a three two one", FadeIn(w), rt=0.6)
        bx = VGroup(*[SurroundingRectangle(m, color=VEC, buff=0.15, stroke_width=5) for m in (ours[0], mc[0])])
        t.at("their phi is our psi", Create(bx))
        k = txt("neither is wrong: know which one you read", TX, VEC).move_to([0, -2.4, 0])
        t.at("Neither of them is wrong", FadeIn(k))

    def p_names_6(self, t):
        m = self._message([txt("sequence 3-2-1", 36), txt("yaw 10°, pitch 20°, roll 30°", 36), txt("from frame N to frame B", 36)], 8.2, 3.2)
        m.move_to([0, 0.5, 0])
        self.show([FadeIn(m[:2])])
        t.at("Send the sequence", FadeIn(m[2][0], shift=0.2 * RIGHT), rt=0.7)
        t.at("the name of each angle", FadeIn(m[2][1], shift=0.2 * RIGHT), rt=0.7)
        t.at("which frame you start", FadeIn(m[2][2], shift=0.2 * RIGHT), rt=0.7)
        ok = tex(r"\checkmark", size=96, color=GREEN).move_to([5.2, 0.5, 0])
        t.at("all the guessing", FadeIn(ok, scale=1.5))

    def p_names_7(self, t):
        r = VGroup(txt("three numbers", 36), tex("+", size=64), txt("the sequence", 36, VEC), tex("+", size=64), txt("the names", 36, VEC))
        r.arrange(RIGHT, buff=0.35).move_to([0, 1.0, 0])
        e = VGroup(tex("=", size=64), txt("an attitude", 44, GREEN, weight="BOLD")).arrange(RIGHT, buff=0.35).move_to([0, -0.8, 0])
        self.show([FadeIn(r[0])], rt=0.8)
        t.at("the sequence and", FadeIn(r[1:3]), rt=0.7)
        t.at("the names", FadeIn(r[3:]), FadeIn(e), rt=0.9)

    # ============================================================ 3 back to the angles
    def p_backwards_1(self, t):
        G = Grid(A_EX, size=52).move_to([-3.6, 0.3, 0])
        la = tex("A_{BN}", size=52, color=VEC).next_to(G, UP, buff=0.35)
        ar = arrow2([-0.7, 0.3, 0], [1.5, 0.3, 0], VEC, 9, 0.3)
        scr = VGroup(RoundedRectangle(width=4.2, height=3.0, corner_radius=0.15, color=GREY_B, stroke_width=5),
                     column(txt("yaw    ?", 36, C3), txt("pitch  ?", 36, C2), txt("roll    ?", 36, C1), buff=0.4)).move_to([4.2, 0.3, 0])
        self.show([FadeIn(VGroup(txt("yaw, pitch, roll", 38), tex(r"\longrightarrow", size=64), txt("matrix", 38, VEC))
                          .arrange(RIGHT, buff=0.5).move_to([0, 0.4, 0]))], rt=0.8)
        t.go("gives you a matrix", lead=0.5)
        self.show([FadeIn(G), FadeIn(la)], rt=0.8)
        t.at("wants to see", FadeIn(scr))
        t.at("how do you get", GrowArrow(ar), FadeIn(tex("?", size=80, color=VEC).next_to(ar, UP, buff=0.2)))

    def p_backwards_2(self, t):
        f = self.product(56).move_to([0, 2.1, 0])
        self.show([FadeIn(f)])
        cell = VGroup()
        for i in range(3):
            for j in range(3):
                short = i == 0 or j == 2
                b = VGroup(*[RoundedRectangle(width=w, height=0.16, corner_radius=0.07, stroke_width=0, fill_opacity=1,
                                              fill_color=VEC if short else GREY_D) for w in ((0.9,) if short else (1.5, 1.2))])
                b.arrange(DOWN, buff=0.12).move_to([(j - 1) * 2.1 - 1.6, 0.2 - i * 0.95 + 0.1, 0])
                b.short = short
                cell.add(b)
        br = VGroup(*[VMobject(stroke_width=4).set_points_as_corners([[x + s * 0.18, 0.95, 0], [x, 0.95, 0], [x, -2.35, 0], [x + s * 0.18, -2.35, 0]])
                      for x, s in ((-4.8, 1), (1.6, -1))])
        card = VGroup(RoundedRectangle(width=4.2, height=1.7, corner_radius=0.15, color=GREEN, stroke_width=5),
                      VGroup(txt("Derivation D2", 36, GREEN, weight="BOLD"), txt("on paper, by you", TX)).arrange(DOWN, buff=0.2))
        card[1].move_to(card[0])
        card.move_to([4.4, -0.7, 0])
        t.at("derivation D two", FadeIn(card, scale=1.1))
        t.at("nine expressions", FadeIn(br), LaggedStart(*[FadeIn(c) for c in cell], lag_ratio=0.1), rt=1.4)
        t.at("Most of them are long", *[Indicate(c, color=WHITE, scale_factor=1.1) for c in cell if not c.short], rt=1.0)
        t.at("the first row and", *[Indicate(c, color=VEC, scale_factor=1.35) for c in cell if c.short], rt=1.4)

    def p_backwards_3(self, t):
        rows = []
        for y, n, c, parts in ((1.8, "pitch", C2, [r"\pm\sin\theta"]), (0.0, "yaw", C3, [r"k\,\sin\psi", r"k\,\cos\psi"]),
                               (-1.8, "roll", C1, [r"k\,\sin\varphi", r"k\,\cos\varphi"])):
            cs = VGroup(*[VGroup(RoundedRectangle(width=2.3, height=1.0, corner_radius=0.12, color=c, stroke_width=4), tex(p, size=48))
                          for p in parts]).arrange(RIGHT, buff=0.4)
            cs.move_to([-3.4, y, 0])
            a = arrow2([-0.5, y, 0], [1.2, y, 0], c)
            rows.append(VGroup(cs, a, txt(n, 40, c, weight="BOLD").move_to([2.4, y, 0]), txt("1 entry" if len(parts) == 1 else "2 entries", TX, GREY_B)
                               .move_to([5.0, y, 0])))
        self.show([], rt=0.3)
        t.at("the pitch angle stands", FadeIn(rows[0][0]))
        t.at("from a single entry", FadeIn(rows[0][1:]))
        t.at("In two other places", FadeIn(rows[1][0]))
        t.at("the same factor", *[Indicate(rows[1][0][k][1][0][0], color=VEC, scale_factor=1.6) for k in range(2)])
        t.at("that factor drops out", FadeIn(rows[1][1:]))
        t.at("For roll it works", FadeIn(rows[2]))

    def circle_pic(self, o=(-3.4, -0.3, 0), R=2.3):
        o = np.array(o, float)
        ax = VGroup(Line(o + (R + .5) * LEFT, o + (R + .5) * RIGHT, color=GREY_B, stroke_width=4),
                    Line(o + (R + .4) * DOWN, o + (R + .4) * UP, color=GREY_B, stroke_width=4))
        return o, R, VGroup(ax, Circle(R, color=GREY_B, stroke_width=4).move_to(o))

    def point_on(self, o, R, deg, color=VEC, coords=True):
        p = flat(o, R, deg * D)
        g = VGroup(Line(o, p, color=color, stroke_width=7), Dot(p, radius=0.13, color=color))
        if coords:
            g.add(DashedLine(p, [p[0], o[1], 0], color=C2, stroke_width=5), DashedLine(p, [o[0], p[1], 0], color=C1, stroke_width=5))
        return g

    def p_backwards_4(self, t):
        f = tex(r"\tan^{-1}\!\left(\frac{\sin}{\cos}\right)", size=88).move_to([0, 0.8, 0])
        self.show([FadeIn(txt("sine and cosine", 38).move_to([-2.6, 0.4, 0])), FadeIn(txt("angle?", 38, VEC).move_to([3.0, 0.4, 0])),
                   FadeIn(arrow2([0, 0.4, 0], [1.6, 0.4, 0], WHITE))])
        t.go("divide the first")
        self.show([FadeIn(f)])
        a, b = txt("on paper: fine", TX, GREEN).move_to([-2.6, -1.6, 0]), txt("with real numbers: look", TX, RED).move_to([2.6, -1.6, 0])
        t.at("It works on paper", FadeIn(a))
        t.at("with real numbers", FadeIn(b))

    def p_backwards_5(self, t):
        self.cp = o, R, base = self.circle_pic()
        P = self.point_on(o, R, 150)
        self.show([FadeIn(base)], rt=0.4)
        arc = Arc(0.7, 0, 150 * D, arc_center=o, color=VEC, stroke_width=5)
        la = tex(r"150^\circ", color=VEC).move_to(o + np.array([0.75, 0.95, 0]))
        t.at("the true yaw angle", FadeIn(P[:2]), Create(arc), FadeIn(la))
        c = column(tex(r"\sin = +0.50", size=52, color=C2), tex(r"\cos = -0.87", size=52, color=C1), buff=0.3).move_to([RX, 1.7, 0])
        t.at("Its sine is", FadeIn(c[0]), Create(P[2]))
        t.at("its cosine is", FadeIn(c[1]), Create(P[3]))
        q = tex(r"\tan^{-1}\!\frac{+0.50}{-0.87} = -30^\circ", size=52).move_to([RX, -0.3, 0])
        t.at("you get minus thirty", FadeIn(q))
        W = self.point_on(o, R, -30, RED, False)
        t.at("the opposite direction", FadeIn(W), rt=0.9)
        w = txt("the screen: the opposite way", TX, RED).move_to([RX, -2.1, 0])
        t.at("your screen says", FadeIn(w))
        self.PW = VGroup(P, W)

    def p_backwards_6(self, t):
        o, R, base = self.cp
        P, W = self.point_on(o, R, 150, VEC, False), self.point_on(o, R, -30, RED, False)
        s1 = tex(r"\frac{+}{-} = -", size=76).move_to([RX - 1.6, 1.0, 0])
        s2 = tex(r"\frac{-}{+} = -", size=76).move_to([RX + 1.6, 1.0, 0])
        self.show([FadeIn(P), FadeIn(W)], keep=[base])
        t.at("Plus divided by minus", FadeIn(s1), Indicate(P[1], color=VEC, scale_factor=1.8))
        t.at("minus divided by plus", FadeIn(s2), Indicate(W[1], color=RED, scale_factor=1.8))
        w = txt("after the division: the same", TX, RED).move_to([RX, -0.9, 0])
        t.at("nobody can tell", FadeIn(w))
        t.at("opposite sides", Create(DashedLine(P[1].get_center(), W[1].get_center(), color=WHITE, stroke_width=5)), rt=0.8)

    def p_backwards_7(self, t):
        o, R, base = self.cp
        P = self.point_on(o, R, 150)
        f = tex(r"\mathrm{atan2}(\,", r"\sin", r",\ ", r"\cos", r"\,)", size=72).move_to([RX, 1.7, 0])
        f[1].set_color(C2), f[3].set_color(C1)
        self.show([], keep=[base], rt=0.6)
        t.at("The function atan2", FadeIn(f))
        t.at("the coordinates of a point", FadeIn(P[:2]))
        t.at("how far to go to the right", Create(P[3]), FadeIn(txt("cosine: right or left", TX, C1).move_to([RX, 0.5, 0])))
        t.at("how far to go up", Create(P[2]), FadeIn(txt("sine: up or down", TX, C2).move_to([RX, -0.3, 0])))
        arc = Arc(0.7, 0, 150 * D, arc_center=o, color=VEC, stroke_width=6)
        t.at("all the way around", Create(arc), rt=1.2)
        g = tex(r"\mathrm{atan2}(+0.50,\,-0.87) = 150^\circ", size=48, color=VEC).move_to([RX, -1.7, 0])
        t.at("one hundred and fifty", FadeIn(g))

    def p_backwards_8(self, t):
        o, R, base = self.cp
        q = VGroup(*[tex(str(k + 1), size=60, color=GREY_B).move_to(flat(o, 1.25, (45 + 90 * k) * D)) for k in range(4)])
        c = column(tex(r"\sin = -0.50", size=56, color=C2), tex(r"\cos = -0.87", size=56, color=C1), buff=0.35).move_to([RX, 1.3, 0])
        self.show([], keep=[base], rt=0.5)
        t.at("The sine is", FadeIn(c[0]))
        t.at("the cosine is", FadeIn(c[1]))
        t.at("In which quarter", FadeIn(q))
        t.at("what does atan2", FadeIn(tex(r"\mathrm{atan2} = \,?", size=64, color=VEC).move_to([RX, -0.8, 0])))
        self.q8 = (q, c)

    def p_backwards_9(self, t):
        o, R, base = self.cp
        q, c = self.q8
        P = self.point_on(o, R, -150)
        self.show([], keep=[base, q, c], rt=0.4)
        t.at("go left and down", Create(P[3]), Create(P[2]), rt=1.0)
        t.at("the third quarter", FadeIn(P[:2]), q[2].animate.set_color(VEC))
        arc = Arc(0.7, 0, -150 * D, arc_center=o, color=VEC, stroke_width=6)
        t.at("minus one hundred", Create(arc), FadeIn(tex(r"\mathrm{atan2} = -150^\circ", size=56, color=VEC).move_to([RX, -0.6, 0])), rt=1.2)
        W = self.point_on(o, R, 30, RED, False)
        t.at("The ordinary inverse", FadeIn(W), FadeIn(tex(r"\tan^{-1} \text{ says } +30^\circ", size=56, color=RED).move_to([RX, -1.9, 0])))

    def p_backwards_10(self, t):
        o, R, base = self.circle_pic()
        half = VGroup(Arc(R, -PI / 2, PI, arc_center=o, color=C2, stroke_width=11))
        self.show([FadeIn(base)])
        t.at("we only have the sine", FadeIn(tex(r"\sin\theta", size=60, color=C2).move_to([RX, 1.8, 0])))
        l = VGroup(tex(r"+90^\circ", size=MS).next_to(o + R * UP, UR, buff=0.12), tex(r"-90^\circ", size=MS).next_to(o + R * DOWN, DR, buff=0.12))
        t.at("between minus ninety", Create(half), FadeIn(l), rt=1.4)
        th = ValueTracker(35)
        p = always_redraw(lambda: VGroup(DashedLine([o[0] - R - .3, flat(o, R, th.get_value() * D)[1], 0], flat(o, R, th.get_value() * D),
                                                    color=VEC, stroke_width=5), Dot(flat(o, R, th.get_value() * D), radius=0.14, color=VEC)))
        t.at("every sine belongs", FadeIn(p), FadeIn(txt("one sine, one angle", TX, VEC).move_to([RX, 0.4, 0])))
        self.add(p)
        t.do(th.animate.set_value(-55), rt=1.6)
        t.at("yaw and roll can still", FadeIn(column(txt("yaw and roll:", TX), txt("all the way around", TX), buff=0.2).move_to([RX, -1.4, 0])))

    def p_backwards_11(self, t):
        rows = VGroup(*[VGroup(txt(n, 42, c, weight="BOLD"), tex(f, size=60)) for n, c, f in
                        (("pitch", C2, r"\sin^{-1}(\text{1 entry})"), ("yaw", C3, r"\mathrm{atan2}(\text{2 entries})"),
                         ("roll", C1, r"\mathrm{atan2}(\text{2 entries})"))])
        for k, r in enumerate(rows):
            r[0].move_to([-3.4, 1.5 - 1.5 * k, 0])
            r[1].move_to([2.0, 1.5 - 1.5 * k, 0])
        self.show([FadeIn(rows[0])], rt=0.8)
        t.at("Yaw and roll come", FadeIn(rows[1:]))
        t.at("keeps the quadrant", *[Indicate(r[1], color=VEC) for r in rows[1:]])

    # ============================================================ 4 rates
    def p_rates_1(self, t):
        w = 0.9 * unit([0.55, 0.45, -0.75])
        q = ValueTracker(0)
        v = DView(*CAM).at((-3.5, -0.1), 1.95)
        getA = lambda: A_ax(w, q.get_value()) @ A321(0.2, 0.15, 0)  # noqa: E731
        sc = spacecraft(View(*CAM).at((-3.5, -0.1), 1.95), lambda: getA() @ _W, 0.95)
        B = frame3(v, lambda: 1.2 * getA(), BLAB, AXES)
        self.show([FadeIn(sc)])
        t.at("a spacecraft moves", q.animate(rate_func=linear).set_value(0.7), rt=2.4)
        t.at("fixed to the body", FadeIn(B), rt=0.8)
        self.add(B)
        g = VGroup(*[tex(rf"\omega_{i + 1}", size=68, color=AXES[i]) for i in range(3)]).arrange(DOWN, buff=0.45).move_to([RX + 0.8, 0.4, 0])
        l = VGroup(*[txt(f"gyro {i + 1}", TX, AXES[i]).next_to(g[i], LEFT, buff=0.8) for i in range(3)])
        t.at("three numbers", FadeIn(l), rt=0.7)
        for i, s in enumerate(("about b one", "about b two", "about b three")):
            t.at(s, FadeIn(g[i], scale=1.4), Indicate(B[i].arrow, color=AXES[i]), rt=0.7)
        o = tex(r"\boldsymbol\omega", size=84, color=VEC).move_to([RX, -2.0, 0])
        t.at("We call this vector", FadeIn(o), q.animate(rate_func=linear).set_value(1.2), rt=1.8)

    def p_rates_2(self, t):
        a = Grid([[rf"\omega_{i}"] for i in (1, 2, 3)], size=68, color=VEC, dy=1.0)
        b = Grid([[r"\dot\varphi"], [r"\dot\theta"], [r"\dot\psi"]], size=68, dy=1.0)
        for i in range(3):
            b.e[i][0].set_color(AXES[i])
        e = VGroup(a, tex("=", size=72), b).arrange(RIGHT, buff=0.5).move_to([-0.6, 0.3, 0])
        n = VGroup(*[txt(x, TX, AXES[i]).next_to(b.e[i][0], RIGHT, buff=0.8) for i, x in enumerate(("speed of roll", "speed of pitch", "speed of yaw"))])
        self.show([FadeIn(a)])
        t.at("simply the speeds", FadeIn(b), FadeIn(n), FadeIn(e[1]))
        t.at("Are they", FadeIn(tex("?", size=96, color=VEC).next_to(e[1], UP, buff=0.2)))

    def tilted(self, c=(-3.5, -0.1), s=1.95, blab=True):
        """The plane at yaw 40, pitch 30, roll 20, and the three axes of its turns."""
        v, N, B, pl = self.plane_pic(lambda: A_EX, c, s, blab=blab)
        for m in (*B, pl):
            m.clear_updaters()
        e = [np.array([0, 0, 1.0]), R3(PSI)[1], A_EX[0]]                # yaw, pitch, roll axis
        assert np.allclose(e[1], (R2(TH) @ R3(PSI))[1]) and np.allclose(e[2], (R2(TH) @ R3(PSI))[0])
        return v, N, B, pl, e

    def p_rates_3(self, t):
        v, N, B, pl, e = self.tilted(blab=False)
        T, getA = self.attitude()
        pl = paper_plane(v, getA, 0.95)
        self.show([FadeIn(pl)])
        ls = [self.axis_line(v, x, c, 1.45) for x, c in zip(e, YPR)]
        rows = [VGroup(txt(n, 36, YPR[i], weight="BOLD"), txt(s, TX)).arrange(RIGHT, buff=0.35) for i, (n, s) in enumerate(
            (("yaw", "axis 3 at the start"), ("pitch", "axis 2 before the roll"), ("roll", "axis 1 of the body")))]
        for k, r in enumerate(rows):
            r.move_to([0.6, (-1.0, 0.3, 1.6)[k], 0], aligned_edge=LEFT)
        t.at("how the three turns", T[0].animate.set_value(40), rt=0.8)
        t.do(T[1].animate.set_value(30), rt=0.7)
        t.do(T[2].animate.set_value(20), rt=0.7)
        t.at("the roll, was made", Create(ls[2]), FadeIn(rows[2]))
        t.at("The pitch was made", Create(ls[1]), FadeIn(rows[1]))
        t.at("And the yaw was", Create(ls[0]), FadeIn(rows[0]))
        w = txt("three axes of three frames", TX, VEC).move_to([RX, -2.3, 0])
        t.at("three axes that belong", FadeIn(w))
        self.r3 = (v, pl, ls, e)

    def p_rates_4(self, t):
        v, pl, ls, e = self.r3
        pl.clear_updaters()
        rate = [1.2, 0.95, 0.6]                                          # yaw, pitch, roll speeds of the sketch
        ar, start = [], np.zeros(3)
        for i in (2, 1, 0):
            ar.append(Vec3(v, lambda i=i: rate[i] * e[i], YPR[i], base=lambda s=start.copy(): s, sw=10, tip=0.3, live=False))
            start = start + rate[i] * e[i]
        tot = Vec3(v, lambda: start, VEC, r"\boldsymbol\omega", sw=10, tip=0.32, live=False)
        s = VGroup(*[tex(x, size=60, color=c) for x, c in ((r"\boldsymbol\omega", VEC), ("=", WHITE), (r"\dot\varphi\,\mathbf e_{\text{roll}}", C1),
                                                           ("+", WHITE), (r"\dot\theta\,\mathbf e_{\text{pitch}}", C2), ("+", WHITE), (r"\dot\psi\,\mathbf e_{\text{yaw}}", C3))])
        s.arrange(RIGHT, buff=0.2)
        s.scale_to_fit_width(min(s.width, 6.0)).move_to([RX, 1.2, 0])
        self.show([], keep=[pl, *ls], rt=0.4)
        t.at("the sum of three arrows", FadeIn(s[:2]))
        for w, i, k in (("along the roll axis", 0, 2), ("along the pitch axis", 1, 4), ("along the yaw axis", 2, 6)):
            t.at(w, GrowArrow(ar[i].arrow), FadeIn(s[k]), *([FadeIn(s[k - 1])] if k > 2 else []), rt=0.9)
        t.at("as long as its angle", GrowArrow(tot.arrow), FadeIn(tot.lab), rt=1.0)
        w = column(txt("express all three", TX, VEC), txt("in body numbers", TX, VEC), buff=0.2).move_to([RX, -1.2, 0])
        t.at("in body numbers", FadeIn(w))

    def p_rates_5(self, t):
        vec = lambda k, s: Grid([[s if i == k else "0"] for i in range(3)], size=52, color=AXES[k], dy=0.78)  # noqa: E731
        g1, g2, g3 = vec(0, r"\dot\varphi"), vec(1, r"\dot\theta"), vec(2, r"\dot\psi")
        r1, r1b, r2_ = (tex(x, size=52, color=c) for x, c in ((r"R_1(\varphi)", C1), (r"R_1(\varphi)", C1), (r"R_2(\theta)", C2)))
        f = VGroup(tex(r"\boldsymbol\omega_B =", size=60, color=VEC), g1, tex("+", size=60), r1, g2, tex("+", size=60), r1b, r2_, g3)
        f.arrange(RIGHT, buff=0.25)
        f.scale_to_fit_width(min(f.width, 12.6)).move_to([0, 0.7, 0])
        x = np.array([.3, .4, .5])                                       # roll, pitch, yaw speeds: the same as the matrix M
        assert np.allclose(M_rates(TH, PH) @ x[::-1], [x[0], 0, 0] + R1(PH) @ [0, x[1], 0] + R1(PH) @ R2(TH) @ [0, 0, x[2]])
        n = [txt("as it is", TS, C1).next_to(g1, DOWN, buff=0.5), txt("through the roll", TS, C2).next_to(VGroup(r1, g2), DOWN, buff=0.5),
             txt("through pitch and roll", TS, C3).next_to(VGroup(r1b, g3), DOWN, buff=0.5)]
        self.show([FadeIn(f[0])], rt=0.7)
        t.at("The roll arrow already", FadeIn(g1))
        t.at("nothing has to be done", FadeIn(n[0]), rt=0.6)
        t.at("The pitch arrow was", FadeIn(f[2]), FadeIn(g2))
        t.at("through the roll matrix", FadeIn(r1, shift=0.3 * RIGHT), FadeIn(n[1]))
        t.at("The yaw arrow was", FadeIn(f[5]), FadeIn(g3))
        t.at("it goes through both", FadeIn(r1b, shift=0.3 * RIGHT), FadeIn(r2_, shift=0.3 * RIGHT), FadeIn(n[2]))
        w = txt("every arrow goes through the turns that came after it", TX, VEC).move_to([0, -2.5, 0])
        t.at("Every arrow goes", FadeIn(w))

    def p_rates_6(self, t):
        s = column(tex(r"\theta = 30^\circ,\quad \varphi = 20^\circ", size=52), tex(r"\dot\psi = 1^\circ/\mathrm{s}", size=52, color=C3), buff=0.4)
        s.move_to([-3.6, 1.5, 0])
        self.show([FadeIn(s[0])])
        t.at("only the yaw angle", FadeIn(s[1]))
        a, b = colv([0, 0, 1], d=0, size=60, color=GREY_B).move_to([1.4, 0.4, 0]), colv(YAW_B, size=60, color=VEC).move_to([4.8, 0.4, 0])
        la, lb = txt("expected", TX, GREY_B).next_to(a, UP, buff=0.35), txt("the gyros show", TX, VEC).next_to(b, UP, buff=0.35)
        t.at("the gyros to show", FadeIn(a), FadeIn(la))
        t.at("What they really show", FadeIn(b.br), FadeIn(lb), FadeIn(strike(a)))
        for i, w in enumerate(("minus zero point five", "zero point three", "zero point eight one")):
            t.at(w, FadeIn(b.e[i][0], scale=1.4), rt=0.7)
        self.g6 = VGroup(b, lb)

    def p_rates_7(self, t):
        v, N, B, pl, e = self.tilted((-3.5, 0.1), 2.0)
        n3 = np.array([0, 0, 1.0])
        ax = VGroup(self.axis_line(v, n3, C3, 1.3), Vec3(v, lambda: n3, VEC, None, sw=10, tip=0.32, live=False),
                    tex(r"\mathbf n_3", color=GREYN).move_to(v.p(1.15 * n3) + 0.45 * RIGHT))
        b = colv(YAW_B, size=60, color=VEC).move_to([4.8, 1.2, 0])
        lb = txt("gyros", TX, VEC).next_to(b, LEFT, buff=0.6)
        self.show([FadeIn(pl), FadeIn(b), FadeIn(lb)])
        t.at("about n three", FadeIn(ax))
        t.at("the body is tilted", FadeIn(B), rt=0.8)
        sh = VGroup(*[shadow(v, n3, A_EX[i], AXES[i]) for i in range(3)])
        t.at("each of the three gyros", LaggedStart(*[Create(s) for s in sh], lag_ratio=0.4),
             LaggedStart(*[Indicate(b.e[i][0], color=AXES[i]) for i in range(3)], lag_ratio=0.4), rt=2.0)
        f = tex(r"0.50^2 + 0.30^2 + 0.81^2 = 1", size=MS).move_to([RX, -1.2, 0])
        assert round(float(np.sum(np.round(YAW_B, 2) ** 2)), 1) == 1.0
        t.at("If you square", FadeIn(f[0][:-2]))
        t.at("you get one", FadeIn(f[0][-2:]), rt=0.7)
        w = txt("still 1°/s, spread over 3 gyros", TX, VEC).move_to([RX, -2.3, 0])
        t.at("still one degree per second", FadeIn(w))

    def p_rates_8(self, t):
        col = lambda: Grid([[r"\dot\psi"], [r"\dot\theta"], [r"\dot\varphi"]], size=56, dy=0.8)  # noqa: E731
        c1, c2 = col(), col()
        for c in (c1, c2):
            for i in range(3):
                c.e[i][0].set_color(YPR[i])
        f = VGroup(tex(r"\boldsymbol\omega", size=80, color=VEC), tex("=", size=72), tex("M", size=80), c1).arrange(RIGHT, buff=0.35).move_to([-3.6, 0.9, 0])
        g = VGroup(c2, tex("=", size=72), tex("M^{-1}", size=80, color=RED), tex(r"\boldsymbol\omega", size=80, color=VEC)).arrange(RIGHT, buff=0.35)
        g.move_to([3.4, 0.9, 0])
        t.go("The gyros give us", lead=0.5)
        self.show([FadeIn(f[0])])
        t.at("how fast the three angles", FadeIn(c2))
        t.at("as one matrix M", FadeIn(f[1:]))
        t.at("the inverse of M", FadeIn(g[1:]))
        card = VGroup(RoundedRectangle(width=5.6, height=1.7, corner_radius=0.15, color=GREEN, stroke_width=5),
                      VGroup(txt("Derivation D3", 36, GREEN, weight="BOLD"), txt("find the inverse yourself", TX)).arrange(DOWN, buff=0.2))
        card[1].move_to(card[0])
        card.move_to([0, -1.9, 0])
        t.at("find that inverse yourself", FadeIn(card, scale=1.1))

    def p_rates_9(self, t):
        v, N, B, pl, e = self.tilted(blab=False)
        rate, ar, start = [1.2, 0.95, 0.6], VGroup(), np.zeros(3)
        for i in (2, 1, 0):
            ar.add(Vec3(v, lambda i=i: rate[i] * e[i], YPR[i], base=lambda s=start.copy(): s, sw=10, tip=0.3, live=False))
            start = start + rate[i] * e[i]
        tot = Vec3(v, lambda: start, VEC, r"\boldsymbol\omega", sw=10, tip=0.32, live=False)
        self.show([FadeIn(pl), FadeIn(ar)])
        t.at("the sum of three arrows", FadeIn(tot), FadeIn(txt("body rate = three arrows", TX, VEC).move_to([RX, 1.2, 0])))
        t.at("you need the inverse", FadeIn(txt("angle speeds: the inverse", TX).move_to([RX, 0.0, 0])))
        t.at("where the trouble starts", FadeIn(txt("here the trouble starts", 34, RED, weight="BOLD").move_to([RX, -1.4, 0])))

    # ============================================================ 5 the lock
    def lock_pic(self, T, getA, c=(-3.4, -0.1), s=1.9):
        """The plane with its yaw axis (vertical, first turn) and its roll axis (along the nose)."""
        v = DView(*CAM).at(c, s)
        pl = paper_plane(v, getA, 0.95)
        yaw = self.axis_line(v, [0, 0, 1], C3, 1.4, 7)
        roll = always_redraw(lambda: self.axis_line(v, getA()[0], C1, 1.25, 7))
        return v, pl, yaw, roll

    def p_lock_1(self, t):
        self.L = T, getA = self.attitude()
        self.lp = v, pl, yaw, roll = self.lock_pic(T, getA)
        ly, lr = txt("yaw axis: always vertical", TX, C3).move_to([RX, 1.6, 0]), txt("roll axis: along the nose", TX, C1).move_to([RX, 0.6, 0])
        self.show([FadeIn(pl)])
        self.add(pl)
        t.at("The yaw axis is", Create(yaw), FadeIn(ly))
        t.at("The roll axis runs", FadeIn(roll), FadeIn(lr))
        self.add(roll)
        ra = right_angle3(v, [0, 0, -1], [1, 0, 0], 0.22, WHITE)
        t.at("the two are perpendicular", Create(ra), FadeIn(txt("90° apart", TX).move_to([RX, -0.6, 0])))

    def p_lock_2(self, t):
        T, getA = self.L
        v, pl, yaw, roll = self.lp
        num = DecimalNumber(0, 0, font_size=88, unit=r"^\circ", color=C2)
        num.add_updater(lambda m: m.set_value(T[1].get_value()).move_to([RX + 0.6, 0.6, 0]))
        lab = txt("pitch", 40, C2, weight="BOLD").move_to([RX - 1.5, 0.6, 0])
        self.show([FadeIn(lab), FadeIn(num)], keep=[pl, yaw, roll], rt=0.7)
        self.add(num)
        for w, q in (("Thirty degrees", 30), ("sixty degrees", 60), ("eighty degrees", 80)):
            t.at(w, T[1].animate.set_value(q), rt=0.9)
        t.at("closer and closer", Indicate(yaw, color=C3, scale_factor=1.03), rt=1.0)
        t.at("At ninety degrees", T[1].animate.set_value(90), rt=1.2)
        self.ln = (lab, num)

    def p_lock_3(self, t):
        T, getA = self.L
        v, pl, yaw, roll = self.lp
        self.show([], keep=[pl, yaw, roll, *self.ln], rt=0.3)
        a, b = txt("turn about the yaw axis", TX, C3).move_to([RX, -0.9, 0]), txt("turn about the roll axis", TX, C1).move_to([RX, -1.7, 0])
        t.at("about its yaw axis", FadeIn(a), T[0].animate(rate_func=there_and_back).set_value(70), rt=2.0)
        t.at("about its roll axis", FadeIn(b), T[2].animate(rate_func=there_and_back).set_value(70), rt=2.0)
        q = txt("What is the difference?", 36, VEC).move_to([RX, -2.7, 0])
        t.at("What is the difference", FadeIn(q))
        t.at("the two", T[0].animate(rate_func=there_and_back).set_value(-60), rt=1.8, end=True, lead=0)
        t.do(T[2].animate(rate_func=there_and_back).set_value(-60), rt=1.3)

    def p_lock_4(self, t):
        T, getA = self.L
        v, pl, yaw, roll = self.lp
        self.show([FadeIn(txt("none", 44, VEC, weight="BOLD").move_to([RX, 1.9, 0]))], keep=[pl, yaw, roll])
        t.at("the same vertical line", Indicate(yaw, color=VEC, scale_factor=1.02), T[0].animate(rate_func=there_and_back).set_value(90), rt=2.2)
        t.at("the same job", FadeIn(txt("yaw and roll: the same job", TX).move_to([RX, 0.8, 0])))
        t.at("how much of it was yaw", FadeIn(txt("how much of each? unknown", TX, GREY_B).move_to([RX, -0.1, 0])))
        t.at("Only one combination", FadeIn(txt("only one combination counts", TX).move_to([RX, -1.0, 0])))
        t.at("That is gimbal lock", FadeIn(txt("gimbal lock", 48, RED, weight="BOLD").move_to([RX, -2.3, 0]), scale=1.2))

    def p_lock_5(self, t):
        v = self.lp[0]
        T, base = self.attitude(0, 90, 0)
        tip = ValueTracker(0)
        getA = lambda: R3(tip.get_value() * D) @ base()  # noqa: E731
        assert np.allclose(base()[2], [1, 0, 0])                          # b3, the axis that no angle turns about
        pl = paper_plane(v, getA, 0.95)
        yaw, roll = self.axis_line(v, [0, 0, 1], C3, 1.4, 7), self.axis_line(v, [0, 0, 1], C1, 1.25, 7)
        lost = self.axis_line(v, [1, 0, 0], VEC, 1.3, 7)
        rows = [txt("pitch: the wrong direction", TS, C2), txt("yaw and roll: only a spin", TS)]
        for r, y in zip(rows, (0.9, 0.0)):
            r.move_to([RX, y, 0])
        self.show([FadeIn(pl), FadeIn(yaw), FadeIn(roll)])
        self.add(pl)
        t.at("tip the plane over", FadeIn(txt("tip it over sideways?", 34, VEC).move_to([RX, 2.0, 0])), Create(lost))
        t.at("Pitch can't do it", FadeIn(rows[0]), T[1].animate(rate_func=there_and_back).set_value(65), rt=1.8)
        t.at("Yaw and roll can't", FadeIn(rows[1]), T[0].animate(rate_func=there_and_back).set_value(45), rt=2.0)
        t.at("make that move easily", tip.animate.set_value(38), rt=1.4)
        w = VGroup(txt("possible for the plane,", TX, GREEN), txt("not for small angle changes", TS, RED)).arrange(DOWN, buff=0.25).move_to([RX, -1.6, 0])
        t.at("no small change", FadeIn(w), rt=0.9)

    def p_lock_6(self, t):
        ax = Axes(x_range=[0, 98, 30], y_range=[0, 1.15, 1], x_length=5.4, y_length=3.8, tips=False,
                  axis_config={"color": GREY_B, "stroke_width": 4, "include_ticks": True}).move_to([-3.2, 0.1, 0])
        c = ax.plot(lambda x: np.cos(x * D), x_range=[0, 90], color=VEC, stroke_width=8)
        tx = VGroup(*[tex(rf"{q}^\circ", size=MS).next_to(ax.c2p(q, 0), DOWN, buff=0.2) for q in (0, 30, 60, 90)], tex("1", size=MS).next_to(ax.c2p(0, 1), LEFT, buff=0.2))
        cap = txt("pitch", TX, C2).next_to(ax, DOWN, buff=0.75)
        f = tex(r"|\det M| = |\cos\theta|", size=60).move_to([RX, 1.6, 0])
        self.show([FadeIn(tex("M", size=96).move_to([RX, 0.2, 0]))], rt=0.7)
        t.go("Its determinant has")
        self.show([FadeIn(ax), FadeIn(tx), FadeIn(cap), FadeIn(f)])
        t.do(Create(c), rt=1.6)
        d0, d1 = Dot(ax.c2p(0, 1), radius=0.14, color=GREEN), Dot(ax.c2p(90, 0), radius=0.14, color=RED)
        t.at("At zero pitch", FadeIn(d0, scale=2), FadeIn(txt("pitch 0°: fine", TX, GREEN).move_to([RX, 0.3, 0])))
        t.at("At ninety degrees", FadeIn(d1, scale=2), FadeIn(txt("pitch 90°: zero", TX, RED).move_to([RX, -0.6, 0])))
        t.at("M has no inverse", FadeIn(tex(r"M^{-1}\ \text{does not exist}", size=52, color=RED).move_to([RX, -1.8, 0])))

    def p_lock_7(self, t):
        v, g = globe((-3.4, -0.2), 2.75, az=-60, el=38)
        d = ValueTracker(0)
        la1, la2, l0 = 0.0, 84 * D, -75 * D

        def walker(lat, col):
            lo = l0 + d.get_value() / np.cos(lat)
            pts = [on_sphere(lat, q) for q in np.linspace(l0, lo, 40)]
            return VGroup(VMobject(color=col, stroke_width=8).set_points_as_corners([v.p(x) for x in pts]), Dot(v.p(pts[-1]), radius=0.13, color=col))
        w1, w2 = always_redraw(lambda: walker(la1, GREEN)), always_redraw(lambda: walker(la2, RED))
        self.show([FadeIn(txt("not exactly 90°, but close?", 36).move_to([0, 0.3, 0]))], rt=0.8)
        t.go("Picture the Earth")
        self.show([FadeIn(g)])
        rd = VGroup()
        for y, lat, col, nm in ((1.3, la1, GREEN, "at the equator"), (-0.6, la2, RED, "near the pole")):
            n = DecimalNumber(0, 0, font_size=56, unit=r"^\circ", color=col)
            n.add_updater(lambda m, y=y, lat=lat: m.set_value(np.degrees(d.get_value() / np.cos(lat))).move_to([RX + 1.8, y - 0.65, 0], aligned_edge=RIGHT))
            rd.add(VGroup(txt(nm, TX, col).move_to([RX, y, 0]), txt("longitude", TX, GREY_B).move_to([RX - 1.0, y - 0.65, 0]), n))
        t.at("you walk east", FadeIn(w1), rt=0.6)
        self.add(w1)
        t.at("At the equator", FadeIn(rd[0]), rt=0.6)
        self.add(rd[0])
        t.at("Close to the North Pole", FadeIn(w2), FadeIn(rd[1]), rt=0.8)
        self.add(w2, rd[1])
        t.at("you walk through all", d.animate(rate_func=linear).set_value(2 * PI * np.cos(la2)), rt=4.0)
        t.at("your longitude is racing", FadeIn(txt("same speed, racing number", TX, VEC).move_to([RX, -2.5, 0])))

    def p_lock_8(self, t):
        o, R = np.array([-3.4, -0.2, 0]), 2.6
        disc = VGroup(Circle(R, color=BLUE_D, stroke_width=4, fill_color="#12304f", fill_opacity=1).move_to(o),
                      *[Circle(R * k, color=GREY_B, stroke_width=4).set_stroke(opacity=0.55).move_to(o) for k in (0.33, 0.66)],
                      *[Line(o, flat(o, R, q * PI / 6), color=GREY_B, stroke_width=4).set_stroke(opacity=0.55) for q in range(12)])
        s = ValueTracker(-1)
        pos = lambda: o + np.array([s.get_value() * R * 0.92, 0.16, 0])  # noqa: E731
        walk = always_redraw(lambda: VGroup(Line(o + np.array([-R * 0.92, 0.16, 0]), pos() + 0.01 * RIGHT, color=VEC, stroke_width=8), Dot(pos(), radius=0.14, color=VEC)))
        self.show([FadeIn(disc), FadeIn(txt("the pole from above", TX, GREY_B).move_to([RX, 2.2, 0]))])
        t.at("You can walk across", FadeIn(walk), rt=0.4)
        self.add(walk)
        t.do(s.animate(rate_func=linear).set_value(1), rt=2.6)
        rows = VGroup(VGroup(txt("pitch", 38, C2, weight="BOLD"), txt("latitude", 38)), VGroup(txt("yaw", 38, C3, weight="BOLD"), txt("longitude", 38)))
        for k, r in enumerate(rows):
            r[0].move_to([1.7, 0.4 - 1.1 * k, 0])
            r[1].move_to([5.3, 0.4 - 1.1 * k, 0])
            r.add(DoubleArrow([2.7, 0.4 - 1.1 * k, 0], [4.0, 0.4 - 1.1 * k, 0], buff=0, color=GREY_B, stroke_width=5, tip_length=0.2))
        t.at("The problem belongs", FadeIn(txt("a problem of the number", TX, VEC).move_to([RX, 1.4, 0])))
        t.at("Pitch plays the role", FadeIn(rows[0]))
        t.at("yaw plays the role", FadeIn(rows[1]))

    def p_lock_9(self, t):
        ax = Axes(x_range=[0, 95, 30], y_range=[0, 40, 10], x_length=6.6, y_length=4.05, tips=False,
                  axis_config={"color": GREY_B, "stroke_width": 4}).move_to([-2.4, 0.15, 0])
        c = ax.plot(yaw_rate, x_range=[0, 89, 0.5], color=C3, stroke_width=8)
        tx = VGroup(*[tex(rf"{q}^\circ", size=MS).next_to(ax.c2p(q, 0), DOWN, buff=0.2) for q in (0, 30, 60, 90)],
                    *[tex(str(q), size=MS).next_to(ax.c2p(0, q), LEFT, buff=0.2) for q in (20, 40)])
        ly = txt("yaw speed (°/s)", TX, C3).next_to(ax, UP, buff=0.1).align_to(ax, LEFT).shift(0.3 * RIGHT)
        lx = txt("pitch", TX, C2).move_to([ax.c2p(45, 0)[0], -2.82, 0])
        p = column(txt("constant body rate", TX), txt("roll 20°", TX, C1), buff=0.3).move_to([4.6, 1.9, 0])
        self.show([FadeIn(ax), FadeIn(tx), FadeIn(ly), FadeIn(lx)])
        t.at("constant rotation rate", FadeIn(p[0]), rt=0.7)
        t.at("the roll angle at twenty", FadeIn(p[1]), rt=0.7)
        t.at("for different values", Create(c), rt=2.0)
        for k, (w, q, s) in enumerate((("At sixty degrees", 60, "1.2"), ("At eighty degrees", 80, "3.5"), ("At eighty nine", 89, r"\approx 35"))):
            r = tex(rf"{q}^\circ:\ {s}\,^\circ/\mathrm s", size=52, color=(WHITE, WHITE, RED)[k]).move_to([2.9, 0.3 - 0.95 * k, 0], aligned_edge=LEFT)
            t.at(w, FadeIn(r), FadeIn(Dot(ax.c2p(q, yaw_rate(q)), radius=0.13, color=VEC), scale=2))
        t.at("Only the angle is racing", Indicate(c, color=RED, scale_factor=1.0), rt=1.2)

    def _flyby(self):
        """A gentle, constant turn that passes close to 90 degrees of pitch: the angles from the true attitude."""
        A0 = A321(0, 50 * D, 4 * D)
        w = np.array([0, 1.0, 0])
        s = ValueTracker(0)
        getA = lambda: A_ax(w, s.get_value() * D) @ A0  # noqa: E731
        return s, getA, lambda k: float(angles(getA())[k])

    def p_lock_10(self, t):
        s, getA, ang = self._flyby()
        v = DView(-66, 18).at((-3.5, 0.0), 1.9)
        pl = paper_plane(v, getA, 0.95)
        rd = self.readout([lambda k=k: ang(k) for k in range(3)], (1.0, 1.7), 48)
        self.show([FadeIn(pl), FadeIn(rd), FadeIn(txt("a gentle turn", TX, GREEN).move_to([-3.5, -2.7, 0]))])
        self.add(pl, rd)
        t.do(s.animate(rate_func=linear).set_value(30), rt=2.0)
        t.at("a huge yaw rate", FadeIn(txt("controller: tries to stop it", TX, RED).move_to([RX, -1.2, 0])), s.animate(rate_func=linear).set_value(39), rt=2.0)
        t.at("adds up the angles", FadeIn(txt("small time steps: growing errors", TS, RED).move_to([RX, -2.1, 0])), s.animate(rate_func=linear).set_value(46), rt=2.0)
        t.at("the real spacecraft turns", s.animate(rate_func=linear).set_value(80), rt=2.6)
        for m in (*[r[1] for r in rd], pl):
            m.clear_updaters()

    def p_lock_11(self, t):
        v = DView(-66, 18).at((-3.4, -0.1), 1.9)
        T, getA = self.attitude()
        pl = paper_plane(v, getA, 0.95)
        self.show([FadeIn(pl)])
        self.add(pl)
        t.at("pitches through ninety", T[1].animate(rate_func=linear).set_value(130), rt=2.6)
        t.at("Does anything break", FadeIn(txt("Does anything break?", 40, VEC).move_to([RX, 0.4, 0])))
        t.do(T[1].animate.set_value(0), rt=1.6)
        t.do(T[1].animate.set_value(130), rt=1.2)
        pl.clear_updaters()

    def p_lock_12(self, t):
        v = DView(-66, 18).at((-3.6, 0.5), 1.35)
        T, getA = self.attitude(0, 60, 0)
        pl = paper_plane(v, getA, 0.95)
        l = VGroup(txt("fixed to the body", 34).move_to([-3.6, 2.4, 0]), txt("the spacecraft is fine", TX, GREEN).move_to([-3.6, -1.7, 0]),
                   txt("only three numbers break", TX, RED).move_to([-3.6, -2.5, 0]))
        self.show([FadeIn(pl), FadeIn(l[0])])
        self.add(pl)
        t.at("Only its description breaks", FadeIn(l[1]),
             T[1].animate(rate_func=linear).set_value(125), rt=1.6)
        t.at("in the software", FadeIn(l[2]), rt=0.7)
        u = DView(-62, 24).at((3.5, 0.45), 0.98)
        q = ValueTracker(20)
        g = always_redraw(lambda: rings(u, 0, q.get_value() * D, 0))
        r = VGroup(txt("a platform in real rings", 34).move_to([3.5, 2.4, 0]), txt("a ring would have to turn", TX, RED).move_to([3.5, -1.7, 0]),
                   txt("infinitely fast", TX, RED).move_to([3.5, -2.5, 0]))
        t.at("a platform in real rings", FadeIn(g), FadeIn(r[0]))
        self.add(g)
        t.at("real moving parts", q.animate.set_value(90), rt=2.0)
        t.at("to turn infinitely fast", FadeIn(r[1:]))
        t.at("a physical fact", Circumscribe(r[1:], color=RED, stroke_width=5), rt=1.4)
        g.clear_updaters(), pl.clear_updaters()

    def p_lock_13(self, t):
        T, getA = self.attitude(0, 90, 0)
        v, pl, yaw, roll = self.lock_pic(T, getA)
        rows = [txt("yaw and roll: one line", 34), txt("one direction is lost", 34), txt("angle speeds without limit", 34, RED),
                txt("only in the description", 34, GREEN)]
        for k, r in enumerate(rows):
            r.move_to([RX, 1.7 - 1.15 * k, 0])
        self.show([FadeIn(pl), FadeIn(yaw), FadeIn(roll)])
        t.at("yaw and roll turn", FadeIn(rows[0]), rt=0.8)
        t.at("One direction is lost", FadeIn(rows[1]), rt=0.8)
        t.at("the angle rates grow", FadeIn(rows[2]), rt=0.8)
        t.at("On a spacecraft without", FadeIn(rows[3]), rt=0.8)

    # ============================================================ 6 can we avoid it
    def p_escape_1(self, t):
        a, b = self._chips([s for s in SEQ if len(set(s)) == 3], 0.9), self._chips([s for s in SEQ if len(set(s)) == 2], -0.6)
        self.chips = VGroup(a, b)
        self.show([FadeIn(txt("another sequence?", 40, VEC).move_to([0, 2.3, 0]))], rt=0.8)
        t.at("There are twelve", LaggedStart(*[FadeIn(c, scale=1.3) for c in (*a, *b)], lag_ratio=0.1), rt=1.8)
        t.at("Maybe one of them", LaggedStart(*[Indicate(c, color=GREEN) for c in (*a, *b)], lag_ratio=0.1), rt=1.8)

    def p_escape_2(self, t):
        a, b = self.chips
        self.show([], keep=[a, b], rt=0.4)
        t.at("all of them have one", LaggedStart(*[c.animate.set_color(RED) for c in (*a, *b)], lag_ratio=0.08), rt=1.4)
        w = txt("the middle turn can bring the first and the last axis together", TS).move_to([0, 2.2, 0])
        t.at("the middle turn can", FadeIn(w), *[Indicate(c[1][0][1], color=WHITE, scale_factor=1.6) for c in (*a, *b)], rt=1.4)
        k = txt("you can move the lock, not remove it", 34, VEC).move_to([0, -2.2, 0])
        t.at("you can move the lock", FadeIn(k))

    def p_escape_3(self, t):
        v, g = globe((-3.4, -0.2), 2.5, az=-60, el=38)
        pole = Dot(v.p([0, 0, 1]), radius=0.15, color=RED)
        q = column(txt("any three numbers:", 36), txt("a bad point somewhere", 36, RED), buff=0.3).move_to([RX, 1.2, 0])
        self.show([FadeIn(txt("other numbers, not angles?", 38, VEC).move_to([0, 0.4, 0]))], rt=0.8)
        t.go("It has been proved")
        self.show([FadeIn(q[0])], rt=0.7)
        t.at("a bad point somewhere", FadeIn(q[1]), rt=0.8)
        t.at("on the globe", FadeIn(g))
        t.at("there is always a pole", FadeIn(pole, scale=3), FadeIn(txt("latitude and longitude: a pole", TS).move_to([RX, -1.0, 0])))

    def p_escape_4(self, t):
        cols = VGroup()
        for x, n, name, note, c in ((-4.4, 3, "angles", "a bad point", RED), (0, 4, "quaternion", "no bad point", GREEN), (4.4, 9, "matrix", "no bad point", GREEN)):
            d = VGroup(*[Dot(radius=0.17, color=c) for _ in range(n)]).arrange_in_grid(cols=3 if n == 9 else 1, buff=0.26).move_to([x, 0.1, 0])
            cols.add(VGroup(txt(str(n), 60, weight="BOLD").move_to([x, 2.2, 0]), d, txt(name, 36).move_to([x, -1.7, 0]), txt(note, TX, c).move_to([x, -2.4, 0])))
        self.show([], rt=0.3)
        t.at("With three numbers", FadeIn(cols[0]))
        t.at("The nine numbers", FadeIn(cols[2]))
        t.at("something much better", FadeIn(cols[1][0]), FadeIn(cols[1][1]))
        t.at("the quaternion", FadeIn(cols[1][2]))
        t.at("it has no bad point", FadeIn(cols[1][3]), rt=0.7)
        t.at("what our book recommends", Create(SurroundingRectangle(cols[1], color=VEC, buff=0.2, stroke_width=5)))

    def p_escape_5(self, t):
        man = VGroup(Circle(0.32, color=WHITE, stroke_width=5), Arc(0.75, 0, PI, color=WHITE, stroke_width=5).shift(1.2 * DOWN)).move_to([-4.3, 1.3, 0])
        pc = VGroup(RoundedRectangle(width=1.9, height=1.2, corner_radius=0.1, color=WHITE, stroke_width=5), Line([-0.5, -0.85, 0], [0.5, -0.85, 0], stroke_width=5))
        pc.move_to([4.3, 1.3, 0])
        a = tex(r"\psi,\ \theta,\ \varphi", size=72, color=VEC).move_to([-4.3, -0.4, 0])
        q = tex(r"q", size=84, color=VEC).move_to([4.3, -0.4, 0])
        self.show([FadeIn(txt("Euler angles: useless?", 38).move_to([0, 0.3, 0]))], rt=0.8)
        t.go("For a person")
        self.show([FadeIn(man), FadeIn(a)])
        t.at("look at the Earth", FadeIn(txt("Earth-pointing", TX).move_to([-4.3, -1.6, 0])), rt=0.7)
        t.at("when the angles are small", FadeIn(txt("small angles", TX).move_to([-4.3, -2.3, 0])), rt=0.7)
        t.at("Let the software work", FadeIn(pc), FadeIn(q), FadeIn(txt("software works with it", TX).move_to([4.3, -1.6, 0])))
        t.at("show the angles to people", GrowArrow(arrow2([2.6, 1.3, 0], [-2.9, 1.3, 0], VEC, 9, 0.3)), rt=1.2)

    def p_escape_6(self, t):
        r = VGroup(txt("three numbers: always a bad point", 38, RED), txt("Euler angles: good for people", 38), txt("quaternions: good for computers", 38, GREEN))
        r.arrange(DOWN, buff=0.8).move_to([0, 0, 0])
        self.show([FadeIn(r[0])], rt=0.8)
        t.at("Euler angles are good", FadeIn(r[1]), rt=0.8)
        t.at("quaternions are good", FadeIn(r[2]), rt=0.8)

    # ============================================================ recap
    def p_recap_1(self, t):
        T, getA = self.attitude()
        v, N, B, pl = self.plane_pic(getA, blab=False)
        rows = VGroup(*[tex(rf"\text{{{n}}}\ {g}", size=64, color=c) for n, g, c in zip(NAMES, GRK, YPR)]).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        rows.move_to([RX, 0, 0])
        self.show([FadeIn(N), FadeIn(pl), FadeIn(B)])
        self.add(pl, B)
        t.at("With yaw", LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.4), rt=1.4)
        t.at("Three turns", T[0].animate.set_value(40), rt=0.9)
        t.do(T[1].animate.set_value(30), rt=0.9)
        t.do(T[2].animate.set_value(20), rt=0.9)
        for m in (*B, pl):
            m.clear_updaters()

    def p_recap_2(self, t):
        f = self.product(72).move_to([0, 1.8, 0])
        g = VGroup(tex(r"\text{pitch: }\sin^{-1}", size=56, color=C2), tex(r"\text{yaw, roll: }\mathrm{atan2}", size=56, color=VEC)).arrange(RIGHT, buff=1.4)
        g.move_to([0, -0.1, 0])
        w = txt("always say which sequence: 3-2-1", 36).move_to([0, -2.0, 0])
        self.show([FadeIn(f)])
        t.at("the first turn on the right", Indicate(f[4], color=VEC, scale_factor=1.2))
        t.at("you take pitch", FadeIn(g[0]))
        t.at("yaw and roll from two", FadeIn(g[1]))
        t.at("you always write down", FadeIn(w))

    def p_recap_3(self, t):
        v, N, B, pl, e = self.tilted((-3.5, -0.1), 1.8, blab=False)
        ls = VGroup(*[self.axis_line(v, x, c, 1.45, 7) for x, c in zip(e, YPR)])
        self.show([FadeIn(pl)])
        t.at("the angle speeds are not", FadeIn(tex(r"\boldsymbol\omega \neq (\dot\varphi,\ \dot\theta,\ \dot\psi)", size=60).move_to([RX, 1.7, 0])))
        t.at("about its own axis", LaggedStart(*[Create(x) for x in ls], lag_ratio=0.3), rt=1.4)
        T, getA = self.attitude(0, 90, 0)
        t.go("At ninety degrees")
        v2, p2, yaw, roll = self.lock_pic(T, getA)
        w = VGroup(txt("90° of pitch:", TX, RED), txt("two axes on one line", TX, RED)).arrange(DOWN, buff=0.2).move_to([RX, 0.8, 0])
        self.show([FadeIn(p2), FadeIn(yaw), FadeIn(roll), FadeIn(w)])
        t.at("the longitude at the", FadeIn(txt("like longitude at the pole", TX).move_to([RX, -0.8, 0])))

    def p_recap_4(self, t):
        r = column(*[txt(f"{k}   {s}", 36) for k, s in enumerate(
            ("Euler explorer: pitch 90°, move yaw and roll", "find what leaves the plane where it is",
             "derivations D2 and D3 on paper", "write the three functions"), 1)], buff=0.6).move_to([0, -0.1, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([], rt=0.3)
        for m, w in zip(r, ("Open the Euler explorer", "Find out which", "Then do the two", "write the three functions")):
            t.at(w, FadeIn(m, shift=0.3 * RIGHT), rt=0.7)

    def p_recap_5(self, t):
        q = VGroup(*[tex(f"q_{k}", size=84, color=VEC) for k in range(1, 5)]).arrange(RIGHT, buff=0.7).move_to([-3.2, 1.0, 0])
        self.show([FadeIn(q)])
        v = View(25, 22).at((3.6, -0.4), 1.7)
        e = unit([0.5, 0.3, 1.0])
        a = ValueTracker(0)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, live=False, sw=6)
        B = frame3(v, lambda: A_ax(e, a.get_value()), [None] * 3, AXES)
        ev = Vec3(v, lambda: 1.35 * e, VEC, r"\mathbf e", sw=9, tip=0.3, live=False)
        t.at("Every attitude is one turn", FadeIn(N), FadeIn(B), FadeIn(ev), rt=0.7)
        self.add(B)
        t.do(a.animate.set_value(1.5), rt=2.2)
        t.at("that axis and that angle", FadeIn(tex(r"\mathbf e,\ \varphi\ \longrightarrow\ q", size=72).move_to([-3.2, -0.8, 0])))
        t.at("See you in lesson three", FadeIn(txt("Lesson 3: Quaternions", 44, weight="BOLD").move_to([0, -2.6, 0])))
        for m in B:
            m.clear_updaters()
