"""m02.L3 - Axisymmetric torque-free motion: the pictures.

The words are in L3_axisymmetric.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.
All motions are numerical integrations (``free_spin``).

Examiner rule: this lecture does not show the body nutation rate in terms of
the moments (derivation D5), the precession rate (D6), the relation between the
two rates (exercise), the order of the three rotations of the exact solution
(exercise), why b3, omega and H lie in one plane, which of the two angles is
larger for a coin (so omega is never drawn together with H for the coin, and
the cones are drawn for the pencil only), or where the thruster of the last
question moves the axis.

Conventions: b3 is the symmetry axis, lambda > 0 is right-handed about +b3
(M&C's body nutation rate has the opposite sign), passive A_BN.
Sources: L3_axisymmetric.sources.md.
"""

from manim import *
import numpy as np
from scipy.spatial import ConvexHull

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
STEP = .02
I_C, W_C = np.diag([10., 10, 18]), np.array([.6, 0, .5])          # the coin
I_P, W_P = np.diag([10., 10, 4]), np.array([.4, 0, .5])           # the pencil
_, WC, AC = free_spin(I_C, W_C, 60, STEP, align=2)                # H along n3
_, WP, AP = free_spin(I_P, W_P, 90, STEP, align=2)


def between(a, b):
    return np.degrees(np.arccos(np.clip(unit(a) @ unit(b), -1, 1)))


H_C, H_P = I_C @ W_C, I_P @ W_P
assert np.allclose(H_C, [6, 0, 9]) and round(np.linalg.norm(H_C), 1) == 10.8 and round(9 / np.linalg.norm(H_C), 2) == .83
TH_C, TH_P, BE_P = between(H_C, [0, 0, 1]), between(H_P, [0, 0, 1]), between(W_P, [0, 0, 1])
assert (round(TH_C), round(TH_P), round(BE_P)) == (34, 63, 39) and np.allclose(H_P, [4, 0, 2])
SP_P = TH_P - BE_P                                                # angle between omega and H of the pencil
for W, A, th in ((WC, AC, TH_C), (WP, AP, TH_P)):
    assert np.allclose(W[:, 2], W[0, 2], atol=1e-9)                                     # the spin rate is constant
    assert np.allclose(np.hypot(W[:, 0], W[:, 1]), np.hypot(*W[0, :2]), atol=1e-6)      # so is the length across
    assert np.allclose(np.degrees(np.arccos(A[:, 2, 2])), th, atol=1e-3)                # and the nutation angle
assert WC[10, 1] > 0 > WP[10, 1]                                  # the hand: to the right for the coin, to the left for the pencil
W_N = np.einsum("ni,nij->nj", WP, AP)                             # omega of the pencil in space
assert np.allclose([between(w, [0, 0, 1]) for w in W_N[::500]], SP_P, atol=1e-3)
# the wheel in the hands: up at +x and down at -x is a torque towards the viewer (-y)
assert np.allclose(np.cross([1, 0, 0], [0, 0, 1]) + np.cross([-1, 0, 0], [0, 0, -1]), [0, -2, 0]) and np.isclose(.1 * 20, 2)
assert np.allclose(np.cross([-1, 0, 0], [0, 0, 1]), [0, 1, 0]) and round(20 / TAU) == 3     # H to the left: the top runs away
# the small torque
FREE = np.degrees(.5 * .01 / 10 * 100 ** 2)
S5, S50 = np.degrees(.01 * 100 / 5), np.degrees(.01 * 100 / 50)
assert round(FREE) == 286 and round(S5) == 11 and round(S50) == 1 and round(50 * PI / 2 / .1 / 60) == 13


def drift(dt, sign, T=60):
    """Angle (deg) between a run with the step dt and the exact motion of the coin."""
    k = int(round(dt / STEP))
    t, _, A = free_spin(I_C, W_C, T, dt, sign, align=2)
    A, B = A[::1], AC[::k][:len(t)]
    c = np.array([(np.trace(unit3(a) @ b.T) - 1) / 2 for a, b in zip(A, B)])
    return t, np.degrees(np.arccos(np.clip(c, -1, 1)))


def unit3(A):
    u, _, v = np.linalg.svd(A)
    return u @ v


SLOW, WRONG = drift(1.5, -1), drift(STEP, 1)
assert 8 < SLOW[1][-1] < 60 and WRONG[1][int(4 / STEP)] > 60


def T(s, x, y, size=36, c=WHITE, **kw):
    return txt(s, size, c, **kw).move_to([x, y, 0])


def HD(s):
    return FadeIn(txt(s, 38, GREY_B).move_to([0, 2.45, 0]))


OBL, PRO = "#c9a24a", "#dfe4ea"
STRIPES_C = [OBL, OBL, PANEL, OBL]
STRIPES_P = [PRO, PRO, "#8a94a1", PRO]


class Lecture(BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ small shared pictures
    def f(self, parts, cols=(), size=80, at=(0, 0, 0)):
        m = MathTex(*parts, font_size=size)
        for k, c in dict(cols).items():
            m[k].set_color(c)
        return m.move_to(at)

    def key(self, s, y=-2.3, c=VEC, size=38):
        return FadeIn(txt(s, size, c).move_to([0, y, 0]))

    def coin(self, v, getR, k=1.0, live=True):
        return Solid(v, getR, cylinder_faces(2, 1.05, 1.05, -.2, .2, STRIPES_C, 20), k, live)

    def pen(self, v, getR, k=1.0, live=True):
        return Solid(v, getR, cylinder_faces(2, .24, .24, -1.0, 1.0, STRIPES_P, 12), k, live)

    def run(self, A, n):
        """The attitude of a computed motion at the time of the tracker n (s)."""
        return lambda: A[min(int(round(n.get_value() / STEP)), len(A) - 1)]

    def ax3(self, v, getR, L=1.7, lab=BLAB[2], color=C3, live=True, sw=9):
        return Vec3(v, lambda: L * np.asarray(getR())[2], color, lab, size=56, sw=sw, tip=.28, live=live)

    def up_h(self, v, L=2.1, lab=HV):
        return Vec3(v, lambda: [0, 0, L], HC, lab, size=60, sw=11, tip=.3, live=False)

    def ring(self, v, half, L, color=C3, sw=5):
        """The circle that the tip of an arrow of length L draws around n3."""
        q = np.linspace(0, TAU, 90)
        s, c = np.sin(half * D), np.cos(half * D)
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([v.p([L * s * np.cos(x), L * s * np.sin(x), L * c]) for x in q])

    def cone(self, v, getR, half, L, color, marks=0, fill=.3):
        """A cone about the third row of getR(), with the tip at the origin. marks: lines that are fixed to the cone."""
        q = np.linspace(0, TAU, 60, endpoint=False)
        s, c = L * np.sin(half * D), L * np.cos(half * D)
        rim = np.stack([s * np.cos(q), s * np.sin(q), np.full(60, c)], 1)

        def make():
            R = np.asarray(getR())
            P = np.array([v.p(p) for p in rim @ R])
            pts = np.vstack([P, v.p([0, 0, 0])])
            hull = pts[ConvexHull(pts[:, :2]).vertices]
            g = VGroup(Polygon(*hull, color=color, fill_color=color, fill_opacity=fill, stroke_width=4),
                       Polygon(*P, color=color, stroke_width=4))
            for k in range(marks):
                g.add(Line(v.p([0, 0, 0]), P[k * 60 // marks], color=color if k else WHITE, stroke_width=4))
            return g
        return always_redraw(make)

    def tile(self, rows, at, color, w=3.6, h=1.7, size=32):
        b = RoundedRectangle(width=w, height=h, corner_radius=.2, color=color, stroke_width=5, fill_color="#10141b", fill_opacity=1)
        return VGroup(b, VGroup(*[txt(r, size, color) for r in rows]).arrange(DOWN, buff=.2)).move_to(at)

    def pioneer(self, o, s, live=True):
        """A sketch of an early spinning spacecraft: a dish along the spin axis, a body and three booms."""
        a = ValueTracker(0)
        v = View(20, 24).at(o, s)
        f = cylinder_faces(2, .28, .95, .12, .42, ["#e9edf2", "#d3dae2"], 20, caps=False)
        f += [(p[::-1], -n, "#aab4bf") for p, n, _ in cylinder_faces(2, .28, .95, .12, .42, "#aab4bf", 20, caps=False)]
        f += box_faces((0, 0, -.08), (.62, .62, .4), GOLD_)
        for q in (0, 120, 240):
            c, k = np.cos(q * D), np.sin(q * D)
            Rz = np.array([[c, k, 0], [-k, c, 0], [0, 0, 1]])
            for p, n, col in box_faces((1.0, 0, -.1), (1.3, .05, .05), GREY_B) + box_faces((1.75, 0, -.1), (.35, .16, .16), "#c9443c" if q == 0 else GREY_A):
                f.append((p @ Rz, n @ Rz, col))
        return a, Solid(v, lambda: R3(a.get_value()).T.T, f, 1.0, live), v

    def planet(self, o, r=1.5):
        """A planet with bands (a sketch, not a photograph)."""
        c = Circle(r, color="#d9b48a", fill_color="#d9b48a", fill_opacity=1, stroke_width=0).move_to(o)
        g = VGroup(c)
        for y0, y1, col in ((.62, .42, "#a9744f"), (.2, .05, "#c08a5d"), (-.18, -.42, "#a9744f"), (-.6, -.72, "#b98a63")):
            x = lambda y: np.sqrt(1 - y * y)  # noqa: E731
            up = [[x(y), y] for y in np.linspace(y0, y1, 8)]
            g.add(Polygon(*[np.asarray(o) + r * np.array([*p, 0]) for p in up + [[-a, b] for a, b in up[::-1]]], color=col, fill_color=col, fill_opacity=1, stroke_width=0))
        return g

    def scan(self, o, r=1.5, n=14):
        """The same planet as rows of picture points, from the top to the bottom."""
        d = 2 * r / n
        rows = VGroup()
        for i in range(n):
            y = r - (i + .5) * d
            row = VGroup()
            for j in range(n + 4):
                x = (j - (n + 3) / 2) * d
                col = "#1a1f27"
                if x * x + y * y < r * r:
                    q = y / r
                    col = "#a9744f" if .42 < q < .62 or -.42 < q < -.18 else "#c08a5d" if .05 < q < .2 or -.72 < q < -.6 else "#d9b48a"
                row.add(Square(d * .92, color=col, fill_color=col, fill_opacity=1, stroke_width=0).move_to(np.asarray(o) + [x, y, 0]))
            rows.add(row)
        return rows

    # ============================================================ opening
    def p_open_1(self, t):
        a, s, v = self.pioneer((-3.6, -.2), 1.45)
        o = np.array([4.2, .2, 0])
        self.show([FadeIn(s)])
        self.add(s)
        t.at("Pioneer ten and Pioneer eleven", FadeIn(T("Pioneer 10 and 11", -3.6, 2.4, 38)), a.animate(rate_func=linear).set_value(4), rt=3.0)
        t.at("Each of them carried", FadeIn(self.planet(o)), a.animate(rate_func=linear).set_value(5), rt=1.0)
        self.stop(s)
        p = o + [-.4, .5, 0]
        t.at("only look at one small spot", Create(Line(v.p([.2, .3, 0]), p, color=VEC, stroke_width=5)), FadeIn(Square(.24, color=VEC, stroke_width=6).move_to(p)))
        t.at("how strong the sunlight was", FadeIn(T("how bright?", 4.2, -2.1, 36, VEC)))

    def p_open_2(self, t):
        o = np.array([-2.6, 0, 0])
        self.show([FadeIn(self.planet(o, 2.0)), FadeIn(Square(.3, color=VEC, stroke_width=6).move_to(o + [-.5, .7, 0]))])
        t.at("with an instrument that sees", FadeIn(txt("one spot?", 48, VEC).move_to([3.4, 0.2, 0])))

    def p_open_3(self, t):
        a, s, v = self.pioneer((-3.6, -.2), 1.45)
        rows = self.scan((3.6, .2, 0), 1.9)
        self.show([FadeIn(s)], rt=.6)
        self.add(s)
        t.at("were spinning all the time", a.animate(rate_func=linear).set_value(TAU), rt=2.4)
        t.at("drew one line of the picture", a.animate(rate_func=linear).set_value(2 * TAU), LaggedStart(*[FadeIn(q) for q in rows[0]], lag_ratio=.5), rt=1.8)
        t.at("the next turn gave the next line", a.animate(rate_func=linear).set_value(3 * TAU), LaggedStart(*[FadeIn(q) for q in rows[1]], lag_ratio=.5), rt=1.8)
        t.do(a.animate(rate_func=linear).set_value(6 * TAU), LaggedStart(*[FadeIn(r) for r in rows[2:]], lag_ratio=.8), rt=3.6)
        self.stop(s)

    def p_open_4(self, t):
        a, s, v = self.pioneer((-3.6, -.5), 1.45)
        self.show([FadeIn(s)], rt=.6)
        self.add(s)
        h = Vec3(v, lambda: [0, 0, 1.6], HC, HV, size=60, sw=11, tip=.3, live=False, base=lambda: [0, 0, .3])
        t.at("holds its direction in space", FadeIn(h), a.animate(rate_func=linear).set_value(5), rt=2.6)
        self.stop(s)
        self.lines(t, (("no wheels for that", T("no wheels", 3.4, 1.6, 38)), ("no propellant", T("no propellant", 3.4, .8, 38)), ("This is called spin stabilization", txt("spin stabilization", 46, VEC, weight="BOLD").move_to([3.4, -.6, 0]))))

    def p_open_5(self, t):
        self.show([HD("two questions")], rt=.6)
        t.at("how does the spacecraft wobble", FadeIn(txt("1   How does it wobble?", 44).move_to([0, 1.2, 0])))
        v = View(20, 24).at((-3.0, -1.4), 1.0)
        c = self.coin(v, lambda: np.eye(3), live=False)
        t.at("round about its spin axis", FadeIn(c), FadeIn(T("round about the spin axis", 2.2, -1.0, 36, VEC)))
        t.at("write down the motion exactly", FadeIn(T("an exact solution", 2.2, -1.8, 36)))

    def p_open_6(self, t):
        self.show([HD("two questions"), FadeIn(txt("1   How does it wobble?", 44, GREY_B).move_to([0, 1.2, 0]))], rt=.6)
        t.at("what happens when somebody", FadeIn(txt("2   What happens when you push it?", 44, VEC).move_to([0, 0, 0])))
        t.at("why spinning things are so steady", FadeIn(T("the reason why spinning things are steady", 0, -1.6, 36)))

    def p_open_7(self, t):
        self.show([HD("from the last two lessons")], rt=.6)
        r = [self.f([HV, "=", "I", OM], {0: HC, 3: VEC}, 80, (-3.4, 1.1, 0)), self.f([TAU_, r"=\mathbf 0:\quad", HV, r"\ \text{stands still in space}"], {0: TC, 2: HC}, 62, (0, -.4, 0)),
             self.f([r"I\,\dot{\boldsymbol\omega}", "=", r"-\,\boldsymbol\omega\times I\boldsymbol\omega", "+", TAU_], {0: VEC, 2: HC, 4: TC}, 72, (0, -1.9, 0))]
        r[0].set_x(0)
        self.lines(t, (("Angular momentum is the inertia", r[0]), ("the arrow H stands still", r[1]), ("Euler's equations tell you", r[2])))

    def p_open_8(self, t):
        self.goals(t, ("describe the wobble, from the body and from space", "say what the nutation angle is", "name the pieces of the exact solution", "say how a spinning body reacts to a push"),
                   ("Describe the wobble", "Say which angle", "Name the pieces", "And say how"), "After this lecture you can")

    # ============================================================ 1 round
    def p_round_1(self, t):
        X, Y = (-4.4, 0, 4.4), -.3
        self.show([HD("round about one axis")], rt=.6)
        g = []
        for x, prof, col in ((X[0], [(.38, -1.3), (.38, .6), (0, 1.3)], STRIPES_P), (X[1], [(.8, -.9), (.8, .9)], STRIPES_C), (X[2], [(0, -1.2), (.95, .1), (.95, .3), (.12, .45), (.12, 1.1)], ["#c9443c", "#e2b04a"])):
            v = View(20, 20).at((x, Y), 1.0)
            F = []
            for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
                F += cylinder_faces(2, r0, r1, z0, z1, col, 16)
            g.append(Solid(v, lambda: np.eye(3), F, live=False))
        self.lines(t, (("A rocket stage", [FadeIn(g[0]), FadeIn(T("rocket stage", X[0], -2.4))]), ("a drum", [FadeIn(g[1]), FadeIn(T("drum", X[1], -2.4))]), ("a spinning top", [FadeIn(g[2]), FadeIn(T("spinning top", X[2], -2.4))])))

    def p_round_2(self, t):
        v = View(24, 22).at((-3.4, -.3), 1.35)
        c = self.coin(v, lambda: np.eye(3), live=False)
        a = VGroup(*[Vec3(v, lambda i=i: (1.75 if i < 2 else 1.5) * np.eye(3)[i], AXES[i], BLAB[i], size=54, live=False) for i in range(3)])
        self.show([FadeIn(c)], rt=.6)
        t.at("We put b three along", FadeIn(a))
        t.at("The moment about it is the axial", FadeIn(self.f(["I_a", r"\ \text{axial moment}"], {0: C3}, 60, (3.3, 1.3, 0))))
        t.at("the transverse moment", FadeIn(self.f(["I_t,\\ I_t", r"\ \text{transverse}"], {0: VEC}, 60, (3.3, .2, 0))))
        t.at("Transverse simply means across", FadeIn(T("transverse = across", 3.3, -1.0, 36, GREY_B)))

    def tower(self, v, square, live=False):
        f = box_faces((0, 0, 0), (.85, .85, 2.3), {"*": OBL, "+3": "#d9b866"}) if square else cylinder_faces(2, .48, .48, -1.15, 1.15, STRIPES_P, 16)
        return Solid(v, lambda: np.eye(3), f, live=live)

    def p_round_3(self, t):
        self.show([FadeIn(self.tower(View(28, 20).at((-2.6, 0), 1.3), True)), FadeIn(txt("round?", 54, VEC).move_to([2.8, .2, 0]))])

    def p_round_4(self, t):
        v1, v2 = View(28, 20).at((-4.6, 0), 1.2), View(28, 20).at((-1.2, 0), 1.2)
        self.show([FadeIn(self.tower(v1, True))], rt=.6)
        t.at("evenly filled", FadeIn(self.f(["I_1 = I_2"], {0: VEC}, 72, (3.6, 1.4, 0))))
        t.at("They only see the three moments", FadeIn(T("only the moments count", 3.6, .2, 36)))
        t.at("a square tower and a round", FadeIn(self.tower(v2, False)), FadeIn(txt("=", 64, VEC).move_to([-2.9, 0, 0])))

    def two_shapes(self, x=3.5, y=-.1):
        v1, v2 = View(24, 22).at((-x, y), 1.45), View(24, 22).at((x, y), 1.3)
        return v1, v2, self.coin(v1, lambda: np.eye(3), live=False), self.pen(v2, lambda: np.eye(3), live=False)

    def p_round_5(self, t):
        v1, v2, c, p = self.two_shapes()
        self.show([HD("two families")], rt=.6)
        t.at("the body is flat", FadeIn(c), FadeIn(self.f(["I_a > I_t"], (), 60, (-3.5, -1.9, 0))))
        t.at("The word for it is oblate", FadeIn(txt("oblate", 44, OBL, weight="BOLD").move_to([-3.5, -2.7, 0])))
        t.at("the body is long", FadeIn(p), FadeIn(self.f(["I_a < I_t"], (), 60, (3.5, -1.9, 0))))
        t.at("That's called prolate", FadeIn(txt("prolate", 44, PRO, weight="BOLD").move_to([3.5, -2.7, 0])))

    def p_round_6(self, t):
        v1, v2, c, p = self.two_shapes(y=.3)
        self.show([FadeIn(c), FadeIn(p)], rt=.7)
        t.at("only the spin about the axis", FadeIn(T("with energy loss: the largest moment wins", 0, 2.45, 36, VEC)))
        t.at("For the coin, that's", FadeIn(turn_arrow(v1, [0, 0, 1], .6, .6)), FadeIn(T("spin survives", -3.5, -1.8, 38, C2)))
        t.at("For the pencil, it isn't", FadeIn(turn_arrow(v2, [0, 0, 1], .5, 1.35, color=C1)), FadeIn(T("spin gets lost", 3.5, -1.8, 38, C1)))

    def p_round_7(self, t):
        v = View(24, 22).at((-3.4, -.2), 1.4)
        a = ValueTracker(0)
        c = self.coin(v, lambda: R3(a.get_value()))
        self.show([FadeIn(c)], rt=.6)
        self.add(c)
        t.at("Every reaction wheel", FadeIn(txt("a reaction wheel", 44, C2).move_to([3.4, .9, 0])), a.animate(rate_func=linear).set_value(12), rt=3.0)
        t.at("the small disks inside", FadeIn(T("the same rules inside", 3.4, -.2)), FadeIn(T("a modern satellite", 3.4, -.8)), a.animate(rate_func=linear).set_value(20), rt=2.0)
        self.stop(c)

    def p_round_8(self, t):
        v1, v2, c, p = self.two_shapes(y=.5)
        self.show([FadeIn(self.f(["I_1 = I_2 = I_t"], {0: VEC}, 60, (0, 2.3, 0)))], rt=.6)
        t.at("A coin has the larger", FadeIn(c), FadeIn(self.f(["I_a > I_t"], (), 60, (-3.5, -1.7, 0))))
        t.at("a pencil has the smaller", FadeIn(p), FadeIn(self.f(["I_a < I_t"], (), 60, (3.5, -1.7, 0))))

    # ============================================================ 2 body
    def p_body_1(self, t):
        v = View(24, 22).at((-3.4, -.4), 1.35)
        c = self.coin(v, lambda: np.eye(3), live=False)
        a = VGroup(*[Vec3(v, lambda i=i: (1.75 if i < 2 else 1.6) * np.eye(3)[i], AXES[i], BLAB[i], size=54, live=False) for i in range(3)])
        self.show([FadeIn(c), FadeIn(a)])
        g = VGroup(*[VGroup(tex(rf"\omega_{i + 1}", size=68, color=AXES[i]), Line([0, 0, 0], [2.6, 0, 0], color=GREY_D, stroke_width=4), txt("?", 44, VEC)).arrange(RIGHT, buff=.35).move_to([3.6, 1.5 - 1.3 * i, 0]) for i in range(3)])
        t.at("you have three gyros", FadeIn(VGroup(*[m[0] for m in g])))
        t.at("What do the gyros show", FadeIn(VGroup(*[m[1:] for m in g])))

    def p_body_2(self, t):
        self.show([HD("the third gyro")], rt=.6)
        a = self.f([r"I_a\,\dot\omega_3", "=", r"(I_t - I_t)", r"\,\omega_1\,\omega_2"], {0: C3, 2: VEC}, 88, (0, 1.0, 0))
        t.at("In Euler's equations", FadeIn(a[0]), FadeIn(a[1]), FadeIn(a[3]), rt=.8)
        t.at("the difference between the first", FadeIn(a[2]))
        t.at("so the difference is zero", FadeIn(tex("= 0", size=72, color=VEC).next_to(a[2], DOWN, buff=.35)))
        t.at("It is exactly constant", FadeIn(self.f([r"\omega_3", r"= \text{constant, exactly}"], {0: C3}, 76, (0, -1.8, 0))))

    def circles(self, v, zs=(.25, .5, .7, .85, .95)):
        q = np.linspace(0, TAU, 181)
        g = VGroup()
        for z in zs:
            for s in (1, -1):
                r = np.sqrt(1 - z * z)
                g.add(self.front(v, np.stack([r * np.cos(q), r * np.sin(q), np.full(181, s * z)], 1), "#7fc4ff", 4))
        return g

    def p_body_3(self, t):
        v = View(28, 24).at((-3.0, -.4), 1.9)
        ball = Circle(v.s, color=GREY_B, fill_color="#1c2a3f", fill_opacity=1, stroke_width=4).move_to(v.o)
        ax = Vec3(v, lambda: [0, 0, 1.45], C3, BLAB[2], size=56, live=False)
        ax.arrow.become(arrow2(v.p([0, 0, 1]), v.p([0, 0, 1.45]), C3))
        self.show([FadeIn(ball), FadeIn(ax)], rt=.6)
        t.at("the ellipsoid is round about", FadeIn(T("a round ellipsoid", 3.4, 1.5, 38, C2)))
        t.at("you get circles", FadeIn(self.circles(v)), FadeIn(T("cuts: circles", 3.4, .6, 38, "#7fc4ff")))
        n = ValueTracker(0)
        U = np.array([unit(I_C @ w) for w in WC])

        def tip():
            p = U[min(int(n.get_value() / STEP), len(U) - 1)]
            return VGroup(arrow2(v.o, v.p(p), HC, 10, .28), Dot(v.p(p), radius=.11, color=HC))
        h = always_redraw(tip)
        t.at("the tip of H moves", FadeIn(h), FadeIn(T("H runs on a circle", 3.4, -.3, 38, HC)), rt=.5)
        self.add(h)
        t.do(n.animate(rate_func=linear).set_value(15.7), rt=max(1.5, t.remaining - .3))
        self.stop(h)

    def split(self, v, n, k=2.2, which=(1, 1, 1), W=WC):
        """omega in body axes, with its part along b3 and its part across."""
        def make():
            w = k * W[min(int(n.get_value() / STEP), len(W) - 1)]
            o, a, b = v.p([0, 0, 0]), v.p([0, 0, w[2]]), v.p(w)
            g = VGroup()
            if which[0]:
                g.add(arrow2(o, a, C3, 11, .28))
            if which[1]:
                g.add(arrow2(a, b, C2, 11, .28))
            if which[2]:
                g.add(arrow2(o, b, VEC, 11, .28))
            return g
        return always_redraw(make)

    def p_body_4(self, t):
        v = View(28, 26).at((-3.2, -1.5), 1.55)
        k = 3.0
        n = ValueTracker(1.8)
        axs = VGroup(*[Vec3(v, lambda i=i: (2.1 if i < 2 else 2.45) * np.eye(3)[i], GREY_D, None, live=False, sw=5) for i in range(3)], tex(BLAB[2], size=54, color=C3).move_to(v.p([0, 0, 2.7])))
        q = np.linspace(0, TAU, 90)
        rim = VMobject(color=C2, stroke_width=4).set_points_as_corners([v.p([k * .6 * np.cos(x), k * .6 * np.sin(x), k * .5]) for x in q])
        g1, g2, g3 = self.split(v, n, k, (0, 0, 1)), self.split(v, n, k, (1, 0, 0)), self.split(v, n, k, (0, 1, 0))
        self.show([FadeIn(axs), FadeIn(g1), FadeIn(T("the rate", 3.4, 2.0, 38, VEC))], rt=.6)
        t.at("One part along the axis", FadeIn(g2), FadeIn(T("along: constant", 3.4, 1.1, 38, C3)))
        t.at("And one part across", FadeIn(g3), FadeIn(T("across: transverse rate", 3.4, .2, 38, C2)))
        self.add(g1, g2, g3)
        t.at("it turns around the axis", FadeIn(rim), n.animate(rate_func=linear).set_value(1.8 + 5 * PI), rt=max(2.0, t.remaining - .7))
        self.stop(g1, g2, g3)

    def waves(self, o=(-5.8, -2.2), w=11.6, h=4.4, T1=40):
        g, P = self.chart(o, w, h, (0, T1), (-.75, .75))
        g.add(T("time", o[0] + w - .5, o[1] - .35, TS, GREY_B))
        x = np.arange(0, int(T1 / STEP) + 1, 20)
        return g, P, [self.curve(P, x * STEP, WC[x, i], AXES[i], 7) for i in range(3)]

    def p_body_5(self, t):
        g, P, c = self.waves()
        n = [tex(rf"\omega_{i + 1}", size=60, color=AXES[i]) for i in range(3)]
        n[0].move_to(P(0, .6) + [-.45, 0, 0]), n[1].move_to(P(3.93, .6) + [.1, .4, 0]), n[2].move_to(P(40, .5) + [.45, 0, 0])
        self.show([FadeIn(g)], rt=.5)
        t.at("the first two gyros show", Create(c[0]), FadeIn(n[0]), Create(c[1]), FadeIn(n[1]), rt=2.4)
        l = DashedLine(P(3.93 * 3, -.7), P(3.93 * 3, .7), color=GREY_B, stroke_width=4)
        t.at("When one is at its peak", Create(l), rt=.7)
        t.at("the same height", FadeIn(T("same height, same period", 0, 2.45, 38, VEC)))
        t.at("a steady third rate", Create(c[2]), FadeIn(n[2]), rt=1.4)

    def clock(self, o, R, W, n, k=1.0, name=None, col=C2):
        """The transverse rate, seen against b3 (b3 points to the viewer)."""
        o = np.array([o[0], o[1], 0.])
        c = VGroup(Circle(R, color=GREY_B, stroke_width=5).move_to(o), *[Line(o + .9 * R * np.array([np.cos(q), np.sin(q), 0]), o + R * np.array([np.cos(q), np.sin(q), 0]), color=GREY_B, stroke_width=4) for q in np.arange(12) * PI / 6])

        def make():
            w = W[min(int(n.get_value() / STEP), len(W) - 1)]
            e = unit([w[0], w[1], 0])
            return VGroup(arrow2(o, o + .86 * R * k * e, col, 13, .34), towards(o, C3))
        return c, always_redraw(make)

    def p_body_6(self, t):
        n = ValueTracker(0)
        c, h = self.clock((-3.6, -.2), 2.0, WC, n)
        self.show([FadeIn(c), FadeIn(h)], rt=.6)
        self.add(h)
        t.at("called nutation", FadeIn(txt("nutation", 48, VEC, weight="BOLD").move_to([3.3, 1.9, 0])), n.animate(rate_func=linear).set_value(5), rt=1.6)
        t.at("the body nutation rate", FadeIn(self.f([r"\lambda", r"\ \text{body nutation rate}"], {0: VEC}, 60, (3.3, .8, 0))), n.animate(rate_func=linear).set_value(13), rt=2.6)
        t.at("the two moments and on the spin", FadeIn(T("moments and spin rate", 3.3, -.2, 36)), n.animate(rate_func=linear).set_value(19), rt=2.0)
        t.at("The size of the wobble", FadeIn(T("not the size of the wobble", 3.3, -.9, 36)), n.animate(rate_func=linear).set_value(25), rt=2.0)
        t.at("in derivation D five", FadeIn(T("your derivation D5", 3.3, -2.0, 40, VEC)), n.animate(rate_func=linear).set_value(31), rt=2.0)
        self.stop(h)

    def p_body_7(self, t):
        v = View(28, 24).at((-3.2, 0), 1.7)
        f = []
        z = np.linspace(-1, 1, 11)
        r = np.sqrt(1 - z * z)
        for a, b, c, d in zip(r, r[1:], z, z[1:]):
            f += cylinder_faces(2, a, b, c, d, [C1, PRO], 12, caps=False)
        self.show([FadeIn(Solid(v, lambda: np.eye(3), f, live=False))])
        t.at("all three moments are equal", FadeIn(self.f(["I_1 = I_2 = I_3"], (), 72, (3.3, 1.1, 0))))
        t.at("What does the clock hand", FadeIn(txt("and the clock hand?", 42, VEC).move_to([3.3, -.3, 0])))

    def p_body_8(self, t):
        n = ValueTracker(2)
        c, h = self.clock((-3.6, -.2), 2.0, WC, n)
        self.stop(h)
        self.show([FadeIn(c), FadeIn(h)], rt=.6)
        t.do(FadeIn(txt("it stands still", 44, VEC).move_to([3.3, 1.9, 0])), rt=.6)
        t.at("H and omega are always parallel", FadeIn(self.f([HV, r"\parallel", OM], {0: HC, 2: VEC}, 76, (3.3, .8, 0))))
        t.at("When you have your formula", FadeIn(T("test for your formula:", 3.3, -.7, 36)))
        t.at("try it with equal moments", FadeIn(self.f([r"I_a = I_t\ \Rightarrow\ \lambda = 0"], (), 64, (3.3, -1.5, 0))))

    def p_body_9(self, t):
        n = ValueTracker(0)
        c1, h1 = self.clock((-3.5, -.3), 1.6, WC, n)
        c2, h2 = self.clock((3.5, -.3), 1.6, WP, n)
        sp = [Arc(radius=2.0, start_angle=30 * D, angle=70 * D, arc_center=[x, -.3, 0], color=C3, stroke_width=8).add_tip(tip_length=.3, tip_width=.3) for x in (-3.5, 3.5)]
        self.show([FadeIn(c1), FadeIn(h1), FadeIn(c2), FadeIn(h2), FadeIn(VGroup(*sp)), FadeIn(T("spin", -5.6, 1.4, 36, C3)), FadeIn(T("spin", 1.4, 1.4, 36, C3))], rt=.6)
        self.add(h1, h2)
        t.at("For a coin", FadeIn(T("coin: same sense", -3.5, -2.55, 38, OBL)), n.animate(rate_func=linear).set_value(12), rt=3.0)
        t.at("For a pencil", FadeIn(T("pencil: opposite sense", 3.5, -2.55, 38, PRO)), n.animate(rate_func=linear).set_value(26), rt=3.4)
        t.at("lambda is positive when", FadeIn(self.f([r"\lambda > 0", r":\ \text{right-handed about } +\mathbf b_3"], {0: VEC}, 56, (0, 2.45, 0))), n.animate(rate_func=linear).set_value(38), rt=3.0)
        self.stop(h1, h2)

    def p_body_10(self, t):
        self.show([HD("a warning about signs")], rt=.6)
        a = VGroup(txt("this course", 40, C2), tex(r"\lambda", size=84, color=VEC)).arrange(DOWN, buff=.6).move_to([-3.4, .5, 0])
        b = VGroup(txt("Markley & Crassidis", 40, GREY_B), tex(r"\omega_p = -\lambda", size=84)).arrange(DOWN, buff=.6).move_to([3.4, .5, 0])
        self.level(a, b)
        t.at("Our main book defines", FadeIn(a), FadeIn(b))
        t.at("compare the definitions first", FadeIn(T("compare the definitions first", 0, -1.8, 40, VEC)))

    def p_body_11(self, t):
        n = ValueTracker(0)
        c, h = self.clock((-3.6, -.2), 2.0, WC, n)
        self.show([FadeIn(c), FadeIn(h)], rt=.6)
        self.add(h)
        t.at("the spin rate is constant", FadeIn(T("spin rate: constant", 3.3, 1.0, 40, C3)), n.animate(rate_func=linear).set_value(6), rt=2.0)
        t.at("The transverse rate keeps", FadeIn(T("across: it runs around", 3.3, 0, 38, C2)), n.animate(rate_func=linear).set_value(18), rt=3.6)
        self.stop(h)

    # ============================================================ 3 space
    def space(self, n, kind="coin", o=(-3.3, -1.0), s=1.35, L=2.2, h=True, live=True, lab=BLAB[2]):
        """A body that wobbles, seen from space: view, body, axis b3, arrow H, circle of the axis."""
        A, th = (AC, TH_C) if kind == "coin" else (AP, TH_P)
        v = View(24, 18).at(o, s)
        R = self.run(A, n)
        b = (self.coin if kind == "coin" else self.pen)(v, R, .85 if kind == "coin" else 1.0, live)
        return v, b, self.ax3(v, R, L, lab, live=live), self.up_h(v, 2.4 if h else 1), self.ring(v, th, L)

    def p_space_1(self, t):
        n = ValueTracker(0)
        v, b, a, h, r = self.space(n)
        self.show([FadeIn(self.sky(26, 4)), FadeIn(b)])
        self.add(b)
        t.do(n.animate(rate_func=linear).set_value(5), rt=2.6)
        t.at("Where does the axis point", FadeIn(a), FadeIn(txt("Where does the axis point?", 38, VEC).move_to([3.0, 1.0, 0])), n.animate(rate_func=linear).set_value(8), rt=1.6)
        self.add(a)
        t.do(n.animate(rate_func=linear).set_value(12), rt=2.0)
        self.stop(b, a)

    def sky(self, n=26, seed=3, box=(-6.6, 6.6, -3.0, 2.7)):
        r = np.random.default_rng(seed)
        return VGroup(*[Dot([r.uniform(*box[:2]), r.uniform(*box[2:]), 0], radius=r.uniform(.015, .045), color=GREY_B) for _ in range(n)])

    def p_space_2(self, t):
        v = View(24, 18).at((-3.3, -1.6), 1.5)
        h = self.up_h(v, 2.5)
        self.show([FadeIn(self.sky(26, 4))], rt=.6)
        t.at("and that's H", FadeIn(h))
        self.lines(t, (("There's no torque", self.f([TAU_, r"= \mathbf 0"], {0: TC}, 76, (3.2, 1.3, 0))), ("stands still in space", T("H stands still in space", 3.2, .2, 38, HC)), ("the pole around which", T("the pole of the motion", 3.2, -.7, 38))))

    def sheet(self, v, n, half=1.9):
        """The plane that holds H, omega and b3 of the pencil."""
        def make():
            b3 = self.run(AP, n)()[2]
            e = unit([b3[0], b3[1], 0])
            c = [(-.5, -.35), (half, -.35), (half, 2.1), (-.5, 2.1)]
            return Polygon(*[v.p(x * e + np.array([0, 0, z])) for x, z in c], color="#c9b28a", fill_color="#c9b28a", fill_opacity=.3, stroke_width=4)
        return always_redraw(make)

    def om(self, v, n, k=2.9, lab=OM):
        return Vec3(v, lambda: k * W_N[min(int(round(n.get_value() / STEP)), len(W_N) - 1)], VEC, lab, size=60, sw=10, tip=.28)

    def p_space_3(self, t):
        n = ValueTracker(3)
        v, b, a, h, r = self.space(n, "pencil", (-3.0, -1.3), 1.45, 1.9)
        w, s = self.om(v, n), self.sheet(v, n)
        self.show([FadeIn(h)], rt=.5)
        t.at("H, omega, and the axis", FadeIn(w), FadeIn(a), rt=.7)
        self.add(w, a)
        t.at("these three always lie", FadeIn(s), FadeIn(T("one plane", 3.6, 1.4, 44, "#c9b28a")), rt=.7)
        self.add(s, w, a, h)
        t.do(n.animate(rate_func=linear).set_value(24), rt=6.0)
        self.stop(w, a, s)
        t.at("is a question in the lesson", FadeIn(txt("Why? Your question.", 40, VEC).move_to([3.6, .3, 0])))

    def p_space_4(self, t):
        n = ValueTracker(1.5)
        v, b, a, h, r = self.space(n)
        self.stop(b, a)
        self.show([FadeIn(b), FadeIn(h), FadeIn(a)], rt=.7)
        u = AC[75][2]
        t.at("It is the nutation angle", Create(arc3(v, [0, 0, 1], u, 1.6, VEC, 7)), FadeIn(tex(r"\theta", size=68, color=VEC).move_to(v.p(1.95 * slerp([0, 0, 1], u, .5)))), FadeIn(txt("nutation angle", 44, VEC, weight="BOLD").move_to([3.3, 1.6, 0])))
        t.at("how far the axis is away", FadeIn(T("how far the axis is off", 3.3, .6)))
        t.at("this angle stays constant", FadeIn(T("without a torque: constant", 3.3, -.3)))

    def p_space_5(self, t):
        n = ValueTracker(1.5)
        v, b, a, h, r = self.space(n)
        self.show([FadeIn(b), FadeIn(h), FadeIn(a)], rt=.6)
        self.add(b, a)
        t.at("The whole sheet of cardboard", n.animate(rate_func=linear).set_value(9), FadeIn(T("around H, at a constant rate", 3.3, 1.5)), rt=4.0)
        t.at("draws a cone in space", Create(r), n.animate(rate_func=linear).set_value(15), FadeIn(txt("a cone in space", 44, C3).move_to([3.3, .5, 0])), rt=3.0)
        t.do(n.animate(rate_func=linear).set_value(23), rt=max(1.0, t.remaining - .3))
        self.stop(b, a)

    def plane(self, o, L=2.4):
        """The pencil's plane, flat: directions of H (up), omega and b3."""
        o = np.array([o[0], o[1], 0.])
        d = lambda q: np.array([np.sin(q * D), np.cos(q * D), 0])  # noqa: E731
        return o, d(0), d(SP_P), d(TH_P)

    def p_space_6(self, t):
        o, eh, ew, eb = self.plane((-4.6, -1.9))
        w = 6.0 * np.linalg.norm(W_P) * ew
        a, b = np.linalg.solve(np.stack([eh, eb], 1)[:2], w[:2])
        assert a > 0 and b > 0
        self.show([FadeIn(txt("inertial precession rate", 38, VEC, weight="BOLD").move_to([3.2, 2.3, 0]))], rt=.6)
        t.at("the inertial nutation rate", FadeIn(T("(book: inertial nutation rate)", 3.2, 1.5, 34, GREY_B)))
        t.at("in derivation D six", FadeIn(T("your derivation D6", 3.2, .7, 38, VEC)))
        W = arrow2(o, o + w, VEC, 12, .32)
        t.at("You split omega", FadeIn(W), FadeIn(tex(OM, size=64, color=VEC).next_to(o + w, UR, buff=.08)))
        t.at("One along H", FadeIn(arrow2(o, o + a * eh, HC, 12, .32)), FadeIn(txt("along H", 34, HC).next_to(o + .85 * a * eh, LEFT, buff=.2)))
        t.at("one along b three", FadeIn(arrow2(o, o + b * eb, C3, 12, .32)), FadeIn(txt("along b3", 34, C3).next_to(o + b * eb, RIGHT, buff=.15)),
             FadeIn(DashedLine(o + a * eh, o + w, color=C3, stroke_width=4)), FadeIn(DashedLine(o + b * eb, o + w, color=HC, stroke_width=4)))
        t.at("at right angles", FadeIn(T("not at right angles: no problem", 3.2, -2.4, 34)))

    def p_space_7(self, t):
        n = ValueTracker(1.5)
        v, b, a, h, r = self.space(n, lab=None)
        self.show([FadeIn(b), FadeIn(h), FadeIn(a), FadeIn(r)], rt=.5)
        self.add(b, a)
        t.do(FadeIn(T("the body goes around H", 3.3, 1.9, 36, HC)), n.animate(rate_func=linear).set_value(5), rt=1.8)
        t.at("turns the body about its own", FadeIn(T("and turns about its axis", 3.3, 1.2, 36, C3)), n.animate(rate_func=linear).set_value(10), rt=2.4)
        self.stop(b, a)
        s, a1 = np.array([3.3, -1.1, 0]), ValueTracker(0)

        def earth():
            q = a1.get_value()
            p = s + np.array([2.2 * np.cos(q), .95 * np.sin(q), 0])
            return VGroup(Circle(.32, color=C3, fill_color=C3, fill_opacity=1, stroke_width=2).move_to(p), Line(p, p + .32 * np.array([np.cos(9 * q), np.sin(9 * q), 0]), color=WHITE, stroke_width=6))
        e = always_redraw(earth)
        t.at("Think of the Earth", FadeIn(Ellipse(width=4.4, height=1.9, color=GREY_D, stroke_width=4).move_to(s)), FadeIn(Circle(.42, color=VEC, fill_color=VEC, fill_opacity=1).move_to(s)), FadeIn(e), rt=.6)
        self.add(e)
        t.do(a1.animate(rate_func=linear).set_value(TAU), rt=max(2.0, min(6.0, t.remaining - .4)))
        self.stop(e)

    def tri(self, o, k, along, across, nums=False):
        """H and its two parts, b3 up."""
        o = np.array([o[0], o[1], 0.])
        a, b = o + [0, k * along, 0], o + [k * across, k * along, 0]
        g = VGroup(arrow2(o, a, C3, 12, .32), arrow2(a, b, C2, 12, .32), arrow2(o, b, HC, 12, .32))
        return o, a, b, g

    def p_space_8(self, t):
        o, a, b, g = self.tri((-5.0, -2.2), .44, 9, 6)
        self.show([FadeIn(g[2]), FadeIn(tex(HV, size=64, color=HC).next_to(b, RIGHT, buff=.15))], rt=.6)
        t.at("the component of H along", FadeIn(g[0]), FadeIn(tex(r"I_a\,\omega_3", size=60, color=C3).next_to((o + a) / 2, LEFT, buff=.2).shift([.1, 0, 0])))
        q = Arc(radius=1.3, start_angle=90 * D, angle=-TH_C * D, arc_center=o, color=VEC, stroke_width=7)
        f = MathTex(r"\cos\theta", "=", r"\frac{I_a\,\omega_3}{\lVert\mathbf H\rVert}", font_size=88).move_to([3.0, .4, 0])
        f[0].set_color(VEC)
        t.at("Divide it by the length", FadeIn(f), Create(q), FadeIn(tex(r"\theta", size=56, color=VEC).move_to(o + [.55, 1.65, 0])))

    def p_space_9(self, t):
        self.show([HD("a coin")], rt=.5)
        r = self.f([r"I_t = 10", r"\qquad", r"I_a = 18"], {}, 60, (2.9, 1.5, 0))
        t.at("with a transverse moment of ten", FadeIn(r))
        t.at("It spins with zero point five", FadeIn(self.f([r"\omega_3 = 0.5", r"\qquad", r"\omega_\perp = 0.6"], {0: C3, 2: C2}, 60, (2.9, .6, 0))))
        o, a, b, g = self.tri((-5.2, -2.3), .4, 9, 6)
        t.at("H has nine along the axis", FadeIn(g[0]), FadeIn(txt("9", 40, C3).next_to((o + a) / 2, LEFT, buff=.2)))
        t.at("and six across", FadeIn(g[1]), FadeIn(txt("6", 40, C2).next_to((a + b) / 2, UP, buff=.15)))
        t.at("Its length is ten point eight", FadeIn(g[2]), FadeIn(txt("10.8", 40, HC).next_to((o + b) / 2, DR, buff=.1)))
        t.at("Nine divided by", FadeIn(self.f([r"\cos\theta = 9 / 10.8 = 0.83"], (), 60, (2.9, -.7, 0))))
        t.at("So theta is thirty four", FadeIn(self.f([r"\theta = 34^\circ"], {0: VEC}, 84, (2.9, -1.9, 0))))

    def p_space_10(self, t):
        self.show([HD("the trap")], rt=.5)
        o = np.array([-4.2, -1.6, 0])
        t.at("The gyros give you omega", FadeIn(arrow2(o, o + [0, 3.4, 0], C3, 11, .3)), FadeIn(tex(BLAB[2], size=56, color=C3).move_to(o + [-.45, 3.2, 0])), FadeIn(arrow2(o, o + [1.9, 2.5, 0], VEC, 11, .3)), FadeIn(tex(OM, size=60, color=VEC).move_to(o + [2.3, 2.6, 0])))
        t.at("Can you take that angle", FadeIn(txt("Is this the nutation angle?", 38, VEC).move_to([3.0, .2, 0])), Create(Arc(radius=1.4, start_angle=90 * D, angle=-37 * D, arc_center=o, color=WHITE, stroke_width=7)))

    def two_angles(self, o, L=3.6):
        o = np.array([o[0], o[1], 0.])
        d = lambda q: np.array([np.sin(q * D), np.cos(q * D), 0])  # noqa: E731
        w, h = o + .85 * L * d(BE_P), o + L * d(TH_P)
        A = lambda r, q, c: Arc(radius=r, start_angle=90 * D, angle=-q * D, arc_center=o, color=c, stroke_width=7)  # noqa: E731
        b = VGroup(arrow2(o, o + [0, L, 0], C3, 11, .3), tex(BLAB[2], size=56, color=C3).move_to(o + [-.45, L - .2, 0]))
        W = VGroup(arrow2(o, w, VEC, 11, .3), tex(OM, size=60, color=VEC).move_to(w + [.35, .2, 0]), A(1.1, BE_P, VEC), tex(r"39^\circ", size=50, color=VEC).move_to(o + 1.55 * d(17)))
        H = VGroup(arrow2(o, h, HC, 11, .3), tex(HV, size=60, color=HC).move_to(h + [.4, .1, 0]), A(2.2, TH_P, HC), tex(r"63^\circ", size=50, color=HC).move_to(o + 2.72 * d(51)))
        return b, W, H

    def p_space_11(self, t):
        b, W, H = self.two_angles((-5.6, -1.9))
        self.show([FadeIn(txt("no: a different angle", 40, C1).move_to([0, 2.45, 0]))], rt=.6)
        t.at("Here's a pencil", FadeIn(self.pen(View(24, 10).at((-5.6, -1.9), 1.0), lambda: np.eye(3), .75, False).set_opacity(.55)), FadeIn(b))
        t.at("Transverse moment ten", FadeIn(self.f([r"I_t = 10", r"\quad", r"I_a = 4"], {}, 56, (3.3, 1.4, 0))))
        t.at("The spin is zero point five", FadeIn(self.f([r"\omega_3 = 0.5", r"\quad", r"\omega_\perp = 0.4"], {0: C3, 2: C2}, 56, (3.3, .6, 0))))
        t.at("Omega is thirty nine degrees", FadeIn(W))
        t.at("But the angular momentum has two", FadeIn(self.f([r"\mathbf H:", r"\ 2\ \text{along,}\ \ 4\ \text{across}"], {0: HC}, 56, (3.3, -.5, 0))))
        t.at("that makes sixty three", FadeIn(H))

    def p_space_12(self, t):
        self.show([HD("the pencil")], rt=.5)
        t.at("the satellite is off by", FadeIn(self.f([r"39^\circ", r"\ \text{from the gyros}"], {0: VEC}, 68, (0, 1.2, 0))))
        t.at("draws a cone with sixty three", FadeIn(self.f([r"63^\circ", r"\ \text{the real cone}"], {0: HC}, 68, (0, .1, 0))))
        t.at("always belongs to H", FadeIn(T("the nutation angle belongs to H", 0, -1.1, 40, HC)))
        t.at("For the coin, think about", FadeIn(txt("and the coin?  a question of the lesson", 38, VEC).move_to([0, -2.3, 0])))

    def p_space_13(self, t):
        v = View(24, 18).at((-4.2, -.2), 1.2)
        u = unit([-.36, .8, -.75])
        self.show([HD("one detail for your program")], rt=.5)
        t.at("its spin rate is negative", FadeIn(self.f([r"\omega_3 < 0"], {0: C3}, 72, (3.2, 1.2, 0))))
        t.at("the axis b three points away", FadeIn(self.up_h(v, 1.6)), FadeIn(Vec3(v, lambda: 1.9 * u, C3, BLAB[2], size=56, live=False)))
        t.at("theta is larger than ninety", Create(arc3(v, [0, 0, 1], u, .75, VEC, 7)), FadeIn(self.f([r"\theta > 90^\circ"], {0: VEC}, 72, (3.2, .1, 0))))
        t.at("Use a function that can", FadeIn(self.f([r"0^\circ \le \theta \le 180^\circ"], (), 68, (3.2, -1.2, 0))))

    def p_space_14(self, t):
        n = ValueTracker(1.5)
        v, b, a, h, r = self.space(n, lab=None)
        self.show([FadeIn(b), FadeIn(h), FadeIn(a)], rt=.6)
        self.add(b, a)
        t.do(FadeIn(T("H stands still", 3.3, 1.4, 40, HC)), n.animate(rate_func=linear).set_value(5), rt=1.8)
        t.at("goes around it on a cone", FadeIn(r), FadeIn(T("the axis draws a cone", 3.3, .5, 40, C3)), n.animate(rate_func=linear).set_value(11), rt=2.0)
        t.at("with a constant angle", FadeIn(T("constant angle and rate", 3.3, -.4, 40)), n.animate(rate_func=linear).set_value(18), rt=2.4)
        self.stop(b, a)

    # ============================================================ 4 cones
    def rolling(self, n, o=(-3.0, -1.2), s=1.45, L=2.3, body=False):
        v = View(24, 20).at(o, s)
        R = self.run(AP, n)
        bc = self.cone(v, R, BE_P, L, C3, 10)
        sc = self.cone(v, lambda: np.eye(3), SP_P, L, HC, 0)
        w = Vec3(v, lambda: L * unit(W_N[min(int(round(n.get_value() / STEP)), len(W_N) - 1)]), VEC, None, sw=11, tip=.3)
        return v, bc, sc, w

    def p_cones_1(self, t):
        n = ValueTracker(0)
        c, h = self.clock((-3.6, -.4), 1.6, WP, n, col=VEC)
        v, b, a, H, r = self.space(n, "pencil", (3.4, -1.5), 1.05, 2.0)
        self.show([FadeIn(T("from the body", -3.6, 2.2, 38, C2)), FadeIn(c), FadeIn(h)], rt=.7)
        self.add(h)
        t.at("omega goes around the axis", n.animate(rate_func=linear).set_value(9), rt=2.4)
        w = self.om(v, n, 2.6)
        t.at("omega and b three go around H", FadeIn(T("from space", 3.4, 2.2, 38, GREYN)), FadeIn(H), FadeIn(a), FadeIn(w), rt=.6)
        self.add(a, w)
        t.do(n.animate(rate_func=linear).set_value(20), rt=2.0)
        self.stop(h, a, w)
        t.at("a picture that joins both", FadeIn(txt("one picture for both", 40, VEC).move_to([0, -2.7, 0])))

    def p_cones_2(self, t):
        v = View(24, 20).at((-3.2, -1.7), 1.6)
        q = ValueTracker(0)
        n = ValueTracker(0)
        w = Vec3(v, lambda: 2.3 * unit(WP[min(int(n.get_value() / STEP), len(WP) - 1)]), VEC, OM, size=60, sw=11, tip=.3)
        ax = Vec3(v, lambda: [0, 0, 2.4], C3, BLAB[2], size=56, live=False)
        p = self.pen(v, lambda: np.eye(3), .6, False)
        c = self.cone(v, lambda: np.eye(3), BE_P, 2.3, C3)
        self.stop(c)
        self.show([FadeIn(p), FadeIn(ax), FadeIn(w)], rt=.6)
        self.add(w)
        t.at("Omega goes around b three", n.animate(rate_func=linear).set_value(12), rt=3.0)
        t.at("So it draws a cone", FadeIn(c), n.animate(rate_func=linear).set_value(22), rt=2.4)
        self.stop(w)
        t.at("We call it the body cone", FadeIn(txt("body cone", 48, C3, weight="BOLD").move_to([3.4, 1.2, 0])))
        t.at("glue it to the satellite", FadeIn(T("glued to the satellite", 3.4, .3, 38)))

    def p_cones_3(self, t):
        n = ValueTracker(0)
        v, bc, sc, w = self.rolling(n, (-3.2, -1.7))
        self.stop(sc)
        h = self.up_h(v, 2.5)
        self.show([FadeIn(h), FadeIn(w)], rt=.6)
        self.add(w)
        t.at("omega goes around H", n.animate(rate_func=linear).set_value(14), rt=3.0)
        t.at("So it draws a second cone", FadeIn(sc), n.animate(rate_func=linear).set_value(28), rt=3.0)
        self.stop(w)
        t.at("we call it the space cone", FadeIn(txt("space cone", 48, HC, weight="BOLD").move_to([3.4, 1.2, 0])), FadeIn(T("stands still in space", 3.4, .3, 38)))

    def p_cones_4(self, t):
        v1, v2 = View(24, 20).at((-3.6, -1.2), 1.15), View(24, 20).at((3.6, -1.2), 1.15)
        g = VGroup(self.cone(v1, lambda: np.eye(3), BE_P, 2.3, C3), self.cone(v2, lambda: np.eye(3), SP_P, 2.3, HC))
        a = (VGroup(Line(v1.p([0, 0, 0]), v1.p(2.3 * np.array([0, np.sin(BE_P * D), np.cos(BE_P * D)])), color=VEC, stroke_width=10),
                    Line(v2.p([0, 0, 0]), v2.p(2.3 * np.array([0, -np.sin(SP_P * D), np.cos(SP_P * D)])), color=VEC, stroke_width=10)))
        self.stop(g)
        self.show([FadeIn(g), FadeIn(a), FadeIn(T("body cone", -3.6, 2.2, 38, C3)), FadeIn(T("space cone", 3.6, 2.2, 38, HC))])
        t.at("how do the two cones sit", FadeIn(txt("How do they fit together?", 44, VEC).move_to([0, -2.4, 0])))

    def p_cones_5(self, t):
        n = ValueTracker(12.95)
        v, bc, sc, w = self.rolling(n)
        self.show([FadeIn(sc), FadeIn(bc)], rt=.7)
        t.at("that line is omega", FadeIn(w), FadeIn(self.f([OM, r"\ \text{: the common line}"], {0: VEC}, 60, (3.6, 1.6, 0))))
        self.stop(bc, sc, w)
        t.at("the axis about which the body", FadeIn(T("the axis of the turn, now", 3.6, .7, 36)))
        t.at("have no speed", FadeIn(T("no speed on this line", 3.6, -.2, 36)))
        t.at("It rolls", FadeIn(txt("it rolls", 48, VEC, weight="BOLD").move_to([3.6, -1.4, 0])))

    def p_cones_6(self, t):
        n = ValueTracker(12.95)
        v, bc, sc, w = self.rolling(n)
        self.show([FadeIn(sc), FadeIn(bc), FadeIn(w)], rt=.5)
        self.add(sc, bc, w)
        t.do(FadeIn(T("space cone: stands still", 3.7, 1.6, 36, HC)), FadeIn(T("body cone: rolls", 3.7, .9, 36, C3)), n.animate(rate_func=linear).set_value(21), rt=3.6)
        t.at("Like an ice cream cone", n.animate(rate_func=linear).set_value(36), rt=5.6)
        t.at("the satellite is glued", FadeIn(T("the satellite goes with it", 3.7, -.2, 36)), n.animate(rate_func=linear).set_value(41), rt=2.6)
        self.stop(sc, bc, w)

    def p_cones_7(self, t):
        n = ValueTracker(27)
        v, bc, sc, w = self.rolling(n, (-3.5, -1.2), 1.25)
        self.show([FadeIn(sc), FadeIn(bc), FadeIn(w), FadeIn(T("pencil: side by side", -3.5, 2.3, 38, PRO))], rt=.6)
        self.add(sc, bc, w)
        t.at("rolls on the outside", n.animate(rate_func=linear).set_value(41), rt=3.4)
        self.stop(sc, bc, w)
        b = RoundedRectangle(width=4.2, height=3.0, corner_radius=.2, color=OBL, stroke_width=5).move_to([3.6, -.1, 0])
        t.at("For the coin", FadeIn(T("coin: your prediction", 3.6, 2.3, 38, OBL)), FadeIn(b), FadeIn(txt("?", 110, OBL).move_to(b)))
        t.at("In the notebook you can", FadeIn(T("notebook: predict first, then look", 0, -2.7, 36, VEC)))

    def p_cones_8(self, t):
        v = View(24, 20).at((0, -.7), 1.4)
        self.show([FadeIn(self.pen(v, lambda: np.eye(3), .9, False)), FadeIn(turn_arrow(v, [0, 0, 1], .5, 1.3)), FadeIn(txt("a perfect spin: what do the cones do?", 42, VEC).move_to([0, 2.2, 0]))])

    def p_cones_9(self, t):
        k = ValueTracker(1.0)
        v = View(24, 20).at((-3.2, -1.7), 1.5)
        L = 2.4

        def make():
            q = max(k.get_value(), .012)
            be, sp = q * BE_P, q * SP_P
            w = np.array([0, np.sin(sp * D), np.cos(sp * D)])
            b = np.array([0, np.sin((sp + be) * D), np.cos((sp + be) * D)])
            R = np.array([[1, 0, 0], np.cross(b, [1, 0, 0]), b])
            g = VGroup()
            for getR, half, c in ((np.eye(3), sp, HC), (R, be, C3)):
                m = self.cone(v, lambda getR=getR: getR, half, L, c)
                self.stop(m)
                g.add(m)
            return g.add(arrow2(v.p([0, 0, 0]), v.p(L * 1.06 * w), VEC, 11, .3))
        g = always_redraw(make)
        self.show([FadeIn(g)], rt=.4)
        self.add(g)
        t.do(k.animate.set_value(0), rt=3.0)
        self.stop(g)
        t.at("only that line is left", FadeIn(T("only one line is left", 3.4, 1.6, 40, VEC)), rt=.6)
        t.at("Nothing rolls", FadeIn(T("no wobble", 3.4, .7, 40)))
        t.at("And a damper that takes", FadeIn(T("a damper on a coin:", 3.4, -.7, 38, OBL)))
        t.at("closer and closer", FadeIn(T("closer and closer to this", 3.4, -1.3, 38, OBL)))

    def p_cones_10(self, t):
        n = ValueTracker(12.95)
        v, bc, sc, w = self.rolling(n)
        self.show([FadeIn(sc), FadeIn(bc), FadeIn(w)], rt=.5)
        self.add(sc, bc, w)
        t.do(n.animate(rate_func=linear).set_value(17), FadeIn(T("rolls without slipping", 3.6, 1.0, 38)), rt=3.0)
        t.at("They touch along omega", FadeIn(self.f([r"\text{common line: }", OM], {1: VEC}, 60, (3.6, 0, 0))), n.animate(rate_func=linear).set_value(26), rt=3.6)
        self.stop(sc, bc, w)

    # ============================================================ 5 exact
    def p_exact_1(self, t):
        g, P = self.chart((-6.0, -1.9), 6.2, 3.6, (0, 10), (-1.1, 1.1))
        g.add(T("time", -.3, -2.25, TS, GREY_B))
        x = np.linspace(0, 10, 120)
        c = self.curve(P, x, np.cos(.9 * x), GREY_B, 6)
        pts = [(q, np.cos(.9 * q * 1.035) * (1 + .012 * q)) for q in range(11)]
        s = VGroup(*[Line(P(*a), P(*b), color=VEC, stroke_width=6) for a, b in zip(pts, pts[1:])], *[Dot(P(*a), radius=.09, color=VEC) for a in pts])
        self.show([FadeIn(g)], rt=.6)
        t.at("solves it in small steps", Create(s), FadeIn(T("small steps", 3.8, 1.6, 38, VEC)), rt=1.8)
        t.at("every step has a small error", FadeIn(T("small errors", 3.8, .8, 38, VEC)))
        t.at("a case where you know", Create(c), FadeIn(T("the exact answer", 3.8, -.4, 40)), rt=1.4)
        t.at("And we have just found one", FadeIn(T("a round body!", 3.8, -1.3, 42, OBL)))

    def turn_pics(self):
        """Left: the turn about H, fixed in space. Right: the turn about b3, fixed in the body."""
        v1, v2 = View(24, 20).at((-3.6, -.6), 1.0), View(24, 20).at((3.6, -.6), 1.0)
        l = VGroup(self.up_h(v1, 2.0), turn_arrow(v1, [0, 0, 1], .75, .9, color=HC, sw=6))
        r = VGroup(self.coin(v2, lambda: np.eye(3), .95, False), Vec3(v2, lambda: [0, 0, 2.0], C3, BLAB[2], size=56, live=False), turn_arrow(v2, [0, 0, 1], .6, 1.0, color=C3, sw=6))
        return l, r

    def p_exact_2(self, t):
        l, r = self.turn_pics()
        self.show([HD("two turns, two constant rates")], rt=.6)
        t.at("The first is about", FadeIn(l), FadeIn(T("axis fixed in space", -3.6, -1.75, 36, HC)))
        t.at("The second is about b three", FadeIn(r), FadeIn(T("axis fixed in the body", 3.6, -1.75, 36, C3)))
        t.at("the angle is rate times time", FadeIn(T("angle = rate × time", 0, -2.6, 42, VEC)))

    def p_exact_3(self, t):
        self.show([FadeIn(self.f(["A(t)"], (), 90, (0, 2.0, 0)))], rt=.6)
        g = [self.tile(("the attitude", "at the beginning"), (0, .3, 0), WHITE), self.tile(("the turn", "about H"), (-3.6, -1.4, 0), HC), self.tile(("the turn", "about b3"), (3.6, -1.4, 0), C3)]
        self.lines(t, (("One for the attitude", g[0]), ("one for the turn about H", g[1]), ("one for the turn about b three", g[2])))
        t.at("you put in one hour", FadeIn(T("one hour? put in one hour", 0, -2.75, 36, VEC)))

    def p_exact_4(self, t):
        g = VGroup(*[RoundedRectangle(width=1.7, height=1.7, corner_radius=.2, color=c, stroke_width=6).move_to([x, .7, 0]) for x, c in ((-2.6, WHITE), (0, HC), (2.6, C3))])
        self.show([FadeIn(g)])
        t.at("you should hear an alarm bell", *[FadeIn(txt("?", 70, VEC).move_to(m)) for m in g])
        t.at("What is the question", FadeIn(txt("Which question do you have to ask?", 42, VEC).move_to([0, -1.6, 0])))

    def p_exact_5(self, t):
        self.show([FadeIn(txt("the order", 54, VEC, weight="BOLD").move_to([0, 2.2, 0]))], rt=.5)
        a, b = R1(PI / 2), R2(PI / 2)
        v1, v2 = View(-62, 30).at((-3.6, -.3), 1.35), View(-62, 30).at((3.6, -.3), 1.35)
        assert not np.allclose(a @ b, b @ a)
        g = [VGroup(book(v, lambda M=M: M, .95, live=False), T(s, x, -2.4, 36)) for v, M, s, x in ((v1, b @ a, "first 1, then 2", -3.6), (v2, a @ b, "first 2, then 1", 3.6))]
        t.at("with the book in the first", FadeIn(g[0]), FadeIn(g[1]))
        t.at("is the main task", FadeIn(T("your main task", 0, .2, 38, VEC)))

    def p_exact_6(self, t):
        self.show([HD("how to think about it")], rt=.6)
        r = column(*[txt(s, 38) for s in ("1   in which frame does this axis stand still?", "2   where does the newest turn go?", "3   take the derivative: do you get the rate back?")], buff=.8).move_to([0, .1, 0])
        for m in r:
            m[0].set_color(VEC)
        self.lines(t, (("Ask for each turn", r[0]), ("where the newest turn goes", r[1]), ("Take the derivative", r[2])))

    def p_exact_7(self, t):
        g, P = self.chart((-5.6, -2.2), 7.0, 4.2, (0, 60), (0, 60), "time", "difference to the exact solution")
        self.show([FadeIn(g)], rt=.6)
        i = np.arange(0, len(WRONG[0]), 5)
        i = i[:int(np.argmax(WRONG[1][i] > 60))]
        t.at("come apart slowly", Create(self.curve(P, SLOW[0], SLOW[1], VEC, 7)), FadeIn(T("steps too long", 4.2, -.6, 38, VEC)), rt=1.8)
        t.at("they come apart at once", Create(self.curve(P, WRONG[0][i], WRONG[1][i], C1, 7)), FadeIn(T("a mistake", 4.2, 1.6, 40, C1)), rt=1.0)
        t.at("in the equations", FadeIn(T("equations or order", 4.2, .9, 36, C1)))

    def p_exact_8(self, t):
        a, b = Grid([["10"], ["10"], ["18"]], size=68), Grid([["9"], ["11"], ["18"]], size=68)
        a.move_to([-3.4, .2, 0]), b.move_to([3.4, .2, 0])
        self.show([FadeIn(txt("your satellite isn't perfectly round", 40, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        t.at("You test the program", FadeIn(a), FadeIn(T("the test: round", -3.4, -1.8, 38, OBL)))
        t.at("then you change three numbers", GrowArrow(arrow2([-1.2, .2, 0], [1.2, .2, 0], WHITE)), FadeIn(b), FadeIn(T("your satellite", 3.4, -1.8, 38, C2)))
        t.at("The code is the same", FadeIn(T("same code", 0, .75, 36, VEC)))

    def p_exact_9(self, t):
        l, r = self.turn_pics()
        self.show([FadeIn(l), FadeIn(r)], rt=.7)
        t.at("a product of three rotations", FadeIn(T("a product of three rotations", 0, 2.45, 40)))
        t.at("grow evenly in time", FadeIn(T("the angles grow evenly", 0, -1.7, 38)))
        t.at("an exact test for", FadeIn(T("an exact test for your simulator", 0, -2.6, 40, VEC)))

    # ============================================================ 6 push
    def wheel3(self, o, s, spin, yaw=None, tilt=None, az=-122, el=24, hands=True):
        """The front wheel of a bicycle, seen from behind the person who holds it: axle along x, forward is +y, up is z."""
        v = View(az, el).at(o, s)
        yaw, tilt = yaw or ValueTracker(0), tilt or ValueTracker(0)
        R, L = 1.0, 1.0

        def make():
            y, b, q0 = yaw.get_value(), tilt.get_value(), spin.get_value()
            e = np.array([np.cos(y) * np.cos(b), np.sin(y) * np.cos(b), np.sin(b)])       # axle, to the right
            f = np.array([-np.sin(y), np.cos(y), 0])
            u = np.cross(e, f)
            pt = lambda q, r=R: r * (np.cos(q) * f + np.sin(q) * u)  # noqa: E731
            q = np.linspace(0, TAU, 73)
            near = 1 if e @ v.toward > 0 else -1
            ax = lambda k: Line(v.p([0, 0, 0]), v.p(k * L * e), color=GREY_A, stroke_width=11)  # noqa: E731
            hand = lambda k: Dot(v.p(k * L * e), radius=.2, color="#e3b08a")  # noqa: E731
            g = VGroup(ax(-near))
            if hands:
                g.add(hand(-near))
            g.add(*[Line(v.p([0, 0, 0]), v.p(pt(-q0 + k * TAU / 10, .97)), color=C1 if k == 0 else GREY_B, stroke_width=7 if k == 0 else 4) for k in range(10)])
            g.add(VMobject(color=GREY_A, stroke_width=15).set_points_as_corners([v.p(pt(x)) for x in q]), ax(near))
            if hands:
                g.add(hand(near))
            return g
        return v, yaw, tilt, always_redraw(make)

    def forces(self, v, L=.95, k=.85):
        return VGroup(arrow2(v.p([L, 0, .12]), v.p([L, 0, .12 + k]), WHITE, 12, .32), arrow2(v.p([-L, 0, -.12]), v.p([-L, 0, -.12 - k]), WHITE, 12, .32))

    def p_push_1(self, t):
        sp = ValueTracker(0)
        v, y, b, w = self.wheel3((-2.8, -.2), 1.8, sp, hands=False)
        _, _, _, w2 = self.wheel3((-2.8, -.2), 1.8, sp)
        self.show([HD("the front wheel of a bicycle")], rt=.6)
        t.at("the front wheel of a bicycle", FadeIn(w))
        t.at("You hold it by its axle", FadeOut(w), FadeIn(w2), FadeIn(T("one hand on each side", 3.3, 1.2, 34)), rt=.7)
        self.add(w2)
        t.at("Somebody gives it a good spin", sp.animate(rate_func=lambda s: s ** 2).set_value(5), rt=1.8)
        t.at("it runs forward", FadeIn(T("the top runs away from you", 3.3, .3, 34, VEC)), sp.animate(rate_func=linear).set_value(5 + 5.5 * max(1.0, t.remaining - .4)), rt=max(1.0, t.remaining - .8))
        self.stop(w2)

    def p_push_2(self, t):
        sp = ValueTracker(0)
        v, y, b, w = self.wheel3((-2.8, -.2), 1.8, sp)
        self.show([FadeIn(w)], rt=.6)
        self.add(w)
        F = self.forces(v)
        t.at("You push your right hand up", GrowArrow(F[0]), sp.animate(rate_func=linear).set_value(5), rt=1.0)
        t.at("and your left hand down", GrowArrow(F[1]), sp.animate(rate_func=linear).set_value(10), rt=1.0)
        t.at("What will the wheel do", FadeIn(txt("What will the wheel do?", 40, VEC).move_to([3.3, .4, 0])), sp.animate(rate_func=linear).set_value(15), rt=1.0)
        self.stop(w)

    def p_push_3(self, t):
        s1, s2 = ValueTracker(0), ValueTracker(0)
        v1, y1, b1, w1 = self.wheel3((-3.6, -.1), 1.35, s1)
        v2, y2, b2, w2 = self.wheel3((3.4, -.1), 1.35, s2)
        self.show([FadeIn(w1), FadeIn(T("not spinning", -3.6, 2.4, 38))], rt=.5)
        self.add(w1)
        t.at("it does what you want", b1.animate.set_value(.42), FadeIn(T("it tilts", -3.6, -2.5, 38)), rt=1.4)
        t.at("But when it's spinning", FadeIn(w2), FadeIn(T("spinning", 3.4, 2.4, 38, VEC)), FadeIn(self.forces(v2, .95, .8)), rt=.5)
        self.add(w2)
        t.at("The left end of the axle", y2.animate(rate_func=smooth).set_value(.62), s2.animate(rate_func=linear).set_value(24), rt=4.4)
        t.at("The wheel turns to the left", FadeIn(T("it turns to the left", 3.4, -2.5, 38, VEC)), s2.animate(rate_func=linear).set_value(32), rt=1.5)
        self.stop(w1, w2)

    def arrows3(self, v, h=1.75, tq=1.5, sw=11):
        H = VGroup(arrow2(v.p([0, 0, 0]), v.p([-h, 0, 0]), HC, sw, .32), tex(HV, size=64, color=HC).move_to(v.p([-h - .28, 0, 0])))
        Q_ = VGroup(arrow2(v.p([0, 0, 0]), v.p([0, -tq, 0]), TC, sw, .32), tex(TAU_, size=64, color=TC).move_to(v.p([0, -tq - .32, 0])))
        return H, Q_

    def p_push_4(self, t):
        sp = ValueTracker(0)
        v, y, b, w = self.wheel3((-2.6, .1), 1.5, sp)
        self.stop(w)
        H, Q_ = self.arrows3(v)
        self.show([FadeIn(w)], rt=.6)
        t.at("H points to the left", FadeIn(H), FadeIn(T("H: to the left", 3.8, 1.6, 38, HC)))
        t.at("The right hand pushes up", FadeIn(self.forces(v, .95, .75)))
        t.at("your thumb points towards you", FadeIn(Q_), FadeIn(T("torque: towards you", 3.8, .7, 38, TC)))

    def p_push_5(self, t):
        v = View(-90, 58).at((-2.4, .6), 1.9)
        a = .45
        h0, h1 = np.array([-1.9, 0, 0]), np.array([-1.9, -1.9 * a, 0])
        self.show([FadeIn(self.f([r"\dot{\mathbf H}", "=", TAU_], {0: HC, 2: TC}, 84, (4.0, 1.7, 0)))], rt=.6)
        o = np.array([-.4, 1.2, 0])
        A, B = o + [-4.2, 0, 0], o + [-4.2, -1.8, 0]
        t.at("H gets a small piece added", FadeIn(arrow2(o, A, HC, 13, .34)), FadeIn(tex(HV, size=64, color=HC).move_to(A + [-.45, 0, 0])), FadeIn(T("seen from above", -3.0, 2.45, 34, GREY_B)))
        t.at("Towards you", FadeIn(arrow2(A, B, TC, 13, .34)), FadeIn(T("a small piece", -4.6 + 1.2, -1.1, 34, TC)))
        t.at("The sum still points", FadeIn(arrow2(o, B, VEC, 13, .34)), FadeIn(T("the new H", -2.0, -.35, 36, VEC)))
        t.at("the axle goes with it", FadeIn(T("the axle goes with it", 4.0, .3, 38, VEC)))
        t.do(FadeIn(T("you", -2.5, -2.6, 38)), FadeIn(arrow2([-2.5, -2.3, 0], [-2.5, -1.6, 0], GREY_B, 7)), rt=.6)

    def p_push_6(self, t):
        self.show([FadeIn(txt("H follows the torque, not the force", 44, HC).move_to([0, 2.2, 0]))], rt=.7)
        o = np.array([-3.6, -.6, 0])
        F, Q_ = arrow2(o, o + [0, 2.0, 0], WHITE, 12, .34), arrow2(o, o + [2.6, 0, 0], TC, 12, .34)
        t.at("at a right angle to the force", FadeIn(F), FadeIn(T("force", -4.5, .6, 36)), FadeIn(Q_), FadeIn(T("torque", -2.2, -1.1, 36, TC)), FadeIn(VMobject(color=WHITE, stroke_width=5).set_points_as_corners([o + [.35, 0, 0], o + [.35, .35, 0], o + [0, .35, 0]])))
        t.at("There is nothing mysterious", FadeIn(T("the same law as always", 3.4, .6, 38)))
        t.at("already has so much H", FadeIn(T("but with so much H already", 3.3, -.3, 34, HC)))

    def p_push_7(self, t):
        self.show([HD("some numbers")], rt=.6)
        a = [self.f([r"I = 0.1", r"\qquad", r"\omega = 20\ \mathrm{rad/s}"], {2: VEC}, 66, (0, 1.4, 0)), self.f([r"H = 0.1\times 20 = 2"], {0: HC}, 72, (0, .4, 0)), self.f([r"\tau = 2\ \mathrm{N\,m}"], {0: TC}, 72, (0, -.7, 0)),
             self.f([r"2\,/\,2 = 1\ \mathrm{rad/s}", r"\ \approx 57^\circ\ \text{per second}"], {0: VEC}, 72, (0, -2.0, 0))]
        self.lines(t, (("a moment of zero point one", a[0]), ("So H is two", a[1]), ("Your hands make a torque", a[2]), ("one radian per second", a[3])))

    def p_push_8(self, t):
        o = np.array([-3.6, -1.7, 0])
        q = ValueTracker(0)

        def make():
            e = flat(ORIGIN, 1, PI / 2 + q.get_value())
            p = o + 3.2 * e
            u = np.array([-e[1], e[0], 0])
            return VGroup(arrow2(o, p, HC, 13, .36), arrow2(p, p + 1.1 * u, TC, 11, .3))
        g = always_redraw(make)
        self.show([FadeIn(g), FadeIn(Arc(radius=3.2, start_angle=50 * D, angle=80 * D, arc_center=o, color=GREY_D, stroke_width=4))], rt=.6)
        self.add(g)
        q.set_value(-.6)
        t.at("then H turns", q.animate(rate_func=linear).set_value(.35), rt=1.6)
        self.stop(g)
        t.at("its length stays the same", FadeIn(T("same length", 3.4, 1.6, 40, HC)))
        f = MathTex(r"\text{rate}", "=", r"\frac{\tau}{H}", font_size=96).move_to([3.4, .1, 0])
        t.at("is the torque, divided by H", FadeIn(f))
        t.at("A large H turns slowly", FadeIn(T("large H: slow", 3.4, -1.6, 38)))
        t.at("A small H turns quickly", FadeIn(T("small H: quick", 3.4, -2.3, 38)))

    def p_push_9(self, t):
        v = View(24, 18).at((-3.0, -.3), 1.35)
        f = cylinder_faces(2, .42, .42, -1.2, .9, STRIPES_P, 16) + cylinder_faces(2, .42, 0, .9, 1.5, OBL, 16) + cylinder_faces(2, .3, .16, -1.55, -1.2, "#6b7480", 14)
        self.show([FadeIn(Solid(v, lambda: np.eye(3), f, live=False)), FadeIn(turn_arrow(v, [0, 0, 1], .5, 1.6))])
        fl = Polygon(v.p([0, -.44, 1.0]), v.p([0, -1.0, 1.12]), v.p([0, -1.0, .88]), color="#ffb35c", fill_color="#ffb35c", fill_opacity=.9)
        t.at("fires for two seconds", FadeIn(fl))
        t.at("In which direction does the axis", FadeIn(txt("Where does the axis go?", 40, VEC).move_to([3.3, 1.6, 0])))
        r = [T(s, 3.4, y, 38, c) for s, y, c in (("1   the force", .4, WHITE), ("2   the torque", -.4, TC), ("3   then H", -1.2, HC))]
        self.lines(t, (("Draw the force", r[0]), ("then the torque", r[1]), ("and then H", r[2])))

    def p_push_10(self, t):
        self.show([HD("the rule")], rt=.5)
        t.at("in the direction of the torque", FadeIn(txt("H moves with the torque arrow", 46, HC).move_to([0, 1.7, 0])))
        t.at("not in the direction of the force", FadeIn(txt("not with the force", 40, GREY_B).move_to([0, .7, 0])))
        t.at("torque divided by H", FadeIn(MathTex(r"\text{rate} = \frac{\tau}{H}", font_size=92, color=VEC).move_to([0, -1.2, 0])))

    # ============================================================ 7 stiff
    def p_stiff_1(self, t):
        c = self.craft_top(np.array([-3.2, -.3, 0]), 20, 1.6)
        self.show([FadeIn(c)], rt=.6)
        W = [VGroup(*[arrow2([-6.4, y, 0], [-5.4, y, 0], GREY_B, 6, .2) for y in (-1.2, -.6, 0)]), VGroup(*[arrow2([-4.6 + .5 * k, 2.4, 0], [-4.3 + .5 * k, 1.5, 0], VEC, 6, .2) for k in range(3)]), arrow2([-3.2, -1.9, 0], [-3.2, -2.8, 0], C2, 8, .26)]
        self.lines(t, (("from the thin air", [FadeIn(W[0]), FadeIn(T("thin air", 1.0, 1.9, 36, GREY_B))]), ("from sunlight", [FadeIn(W[1]), FadeIn(T("sunlight", 3.4, 1.9, 36, VEC))]), ("from gravity", [FadeIn(W[2]), FadeIn(T("gravity", 5.6, 1.9, 36, C2))])))
        t.at("Say zero point zero one", FadeIn(tex(r"\tau = 0.01\ \mathrm{N\,m}", size=76, color=TC).move_to([3.3, .5, 0])))
        t.at("It acts for one hundred", FadeIn(tex(r"t = 100\ \mathrm{s}", size=76).move_to([3.3, -.8, 0])))

    def p_stiff_2(self, t):
        a = ValueTracker(0)
        o = np.array([-3.4, -.2, 0])
        c = always_redraw(lambda: self.craft_top(o, np.degrees(5 * a.get_value() ** 2), 1.6))
        l = always_redraw(lambda: tex(rf"{np.degrees(5 * a.get_value() ** 2):.0f}^\circ", size=84, color=VEC).move_to([3.3, -.9, 0]))
        ck = always_redraw(lambda: tex(rf"t = {100 * a.get_value():.0f}\ \mathrm{{s}}", size=64).move_to([3.3, .3, 0]))
        self.show([FadeIn(c), FadeIn(txt("without spin", 40, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        t.at("Its moment is ten", FadeIn(tex("I = 10", size=64).move_to([3.3, 1.4, 0])))
        self.add(c)
        t.at("turn faster and faster", FadeIn(l), FadeIn(ck), rt=.4)
        self.add(l, ck)
        t.do(a.animate(rate_func=linear).set_value(1), rt=4.5)
        self.stop(c, l, ck)
        t.at("five radians", FadeIn(tex(r"5\ \mathrm{rad}", size=64, color=VEC).move_to([3.3, -2.1, 0])))

    def p_stiff_3(self, t):
        o = np.array([-3.6, -2.1, 0])
        self.show([FadeIn(txt("with spin", 40, HC).move_to([0, 2.45, 0]))], rt=.6)
        L = 3.8
        up = DashedLine(o, o + [0, L, 0], color=GREY_B, stroke_width=5, dash_length=.15)
        t.at("its angular momentum is five", FadeIn(up), FadeIn(arrow2(o, o + [0, L, 0], HC, 12, .34)), FadeIn(tex("H = 5", size=64, color=HC).move_to([1.5, 1.4, 0])))
        t.at("Torque times time is one", FadeIn(tex(r"\tau\,t = 0.01\times 100 = 1", size=64, color=TC).move_to([3.0, .5, 0])))
        t.at("zero point two radians", FadeIn(tex(r"1\,/\,5 = 0.2\ \mathrm{rad} = 11^\circ", size=64).move_to([3.0, -.4, 0])))
        t.at("turned by eleven degrees", FadeIn(arrow2(o, flat(o, L, PI / 2 + S5 * D), VEC, 12, .34)), FadeIn(tex(r"11^\circ", size=60, color=VEC).move_to(flat(o, L, PI / 2 + S5 * D) + [-.55, .1, 0])))
        t.at("with an angular momentum of fifty", FadeIn(tex(r"H = 50:\quad 1^\circ", size=72, color=HC).move_to([3.0, -1.7, 0])))

    def p_stiff_4(self, t):
        g, P = self.chart((-6.0, -2.2), 7.4, 4.3, (0, 150), (0, 560), "150 s", "angle")
        x = np.linspace(0, 100, 60)
        r = np.degrees(.1)
        self.show([FadeIn(g)], rt=.5)
        c1, c2 = self.curve(P, x, np.degrees(.0005 * x * x), C1, 7), self.curve(P, x, np.degrees(.002 * x), HC, 7)
        t.at("the angle grows with the square", Create(c1), FadeIn(T("no spin: time squared", 4.2, 1.5, 34, C1)), rt=1.8)
        t.at("the angle only grows evenly", Create(c2), FadeIn(T("spin: grows evenly", 4.2, .5, 34, HC)), rt=1.4)
        ln = DashedLine(P(100, 0), P(100, 540), color=GREY_B, stroke_width=4)
        t.at("when the torque stops", FadeIn(ln), FadeIn(T("torque stops", P(100, 0)[0] - 1.35, 2.15, TS, GREY_B)), Create(self.curve(P, [100, 150], [S5, S5], HC, 7)), rt=1.0)
        t.at("would go on turning", Create(self.curve(P, [100, 146], [FREE, FREE + r * 46], C1, 7)), FadeIn(T("it goes on turning", 4.2, -.7, 34, C1)), rt=1.0)

    def p_stiff_5(self, t):
        self.show([], rt=.3)
        t.do(FadeIn(txt("gyroscopic stiffness", 50, VEC, weight="BOLD").move_to([0, 2.0, 0])), rt=.7)
        r = [T(s, 0, y, 40, c) for s, y, c in (("not immune: it drifts", .7, WHITE), ("but slowly, and in a way you can predict", -.2, WHITE), ("for small satellites and rocket stages: enough", -1.5, C2))]
        self.lines(t, (("make the satellite immune", r[0]), ("but slowly", r[1]), ("For a small satellite", r[2])))

    def p_stiff_6(self, t):
        e = np.array([-3.4, -4.6, 0])
        q, sp = ValueTracker(110), ValueTracker(0)
        R = 5.0

        def make():
            a = q.get_value() * D
            p = flat(e, R, a)
            g = VGroup(Rectangle(width=1.9, height=1.5, color=GOLD_, fill_color=GOLD_, fill_opacity=.35, stroke_width=5), Polygon([-.3, -.75, 0], [.3, -.75, 0], [.42, -1.1, 0], [-.42, -1.1, 0], color=GREY_A, fill_color=GREY_A, fill_opacity=1),
                       Circle(.52, color=C2, stroke_width=9, fill_color="#10141b", fill_opacity=1))
            for i in range(3):
                x = sp.get_value() + i * PI / 3
                g.add(Line([-.5 * np.cos(x), -.5 * np.sin(x), 0], [.5 * np.cos(x), .5 * np.sin(x), 0], color=WHITE if i == 0 else C2, stroke_width=6))
            g.rotate(a - PI / 2, about_point=ORIGIN).shift(p)
            return g
        s = always_redraw(make)
        earth = Circle(3.0, color=C3, fill_color="#1f4f8f", fill_opacity=1, stroke_width=3).move_to(e)
        hid = Intersection(earth, Rectangle(width=6.4, height=6.0).move_to([-3.4, 0, 0]), color=C3, fill_color="#1f4f8f", fill_opacity=1, stroke_width=3)
        self.show([FadeIn(hid), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("A single wheel that always", FadeIn(T("one wheel, always running", 3.4, 1.9, 36, C2)), sp.animate(rate_func=linear).set_value(14), rt=2.4)
        t.at("That's called a momentum bias", FadeIn(txt("momentum bias", 46, VEC, weight="BOLD").move_to([3.4, .9, 0])), sp.animate(rate_func=linear).set_value(24), rt=1.8)
        t.at("the axes for roll and yaw", FadeIn(T("holds roll and yaw", 3.4, -.2, 38, HC)), sp.animate(rate_func=linear).set_value(36), rt=2.0)
        t.at("still turns slowly", FadeIn(T("still faces the ground", 3.4, -1.1, 38)), sp.animate(rate_func=linear).set_value(56), q.animate(rate_func=linear).set_value(74), rt=3.4)
        self.stop(s)

    def p_stiff_7(self, t):
        self.show([FadeIn(txt("stability for free?", 48).move_to([0, .9, 0]))])
        t.at("what do you think is the price", FadeIn(txt("What is the price?", 48, VEC).move_to([0, -.5, 0])))

    def p_stiff_8(self, t):
        o = np.array([-5.2, -2.0, 0])
        L = 3.4
        self.show([FadeIn(arrow2(o, o + [0, L, 0], HC, 13, .36)), FadeIn(tex(HV, size=64, color=HC).move_to(o + [-.45, L - .2, 0]))], rt=.6)
        t.at("you are pushing against", FadeIn(T("against your own H", 3.0, 2.1, 38, HC)))
        t.at("Take the satellite with fifty", FadeIn(tex("H = 50", size=64, color=HC).move_to([3.0, 1.1, 0])))
        a = ValueTracker(90)
        h = always_redraw(lambda: arrow2(o, flat(o, L, a.get_value() * D), VEC, 13, .36))
        t.at("turn its axis by ninety", FadeIn(h), rt=.3)
        self.add(h)
        t.do(a.animate.set_value(0), rt=2.0)
        self.stop(h)
        t.at("with a torque of zero point one", FadeIn(tex(r"\tau = 0.1\ \mathrm{N\,m}", size=64, color=TC).move_to([3.0, .2, 0])))
        f = MathTex(r"\frac{\pi/2 \times 50}{0.1}", r"\approx 785\ \mathrm{s} \approx 13\ \mathrm{min}", font_size=58).move_to([2.9, -1.1, 0])
        f[1].set_color(VEC)
        t.at("about thirteen minutes", FadeIn(f))

    def p_stiff_9(self, t):
        a, s, v = self.pioneer((-4.0, -.1), 1.15)
        self.stop(s)
        self.show([FadeIn(s)], rt=.6)
        t.at("keep a telescope on one star", FadeIn(T("no fixed view across the axis", 3.0, 2.2, 36, C1)))
        t.at("So spin is a good choice", FadeIn(T("good:", .9, 1.0, 38, C2)))
        self.lines(t, (("hold one direction", T("hold one direction", 3.9, 1.0, 36).align_to([1.9, 0, 0], LEFT)), ("scan the sky", T("scan the sky", 3.9, .4, 36).align_to([1.9, 0, 0], LEFT))))
        t.at("It's a bad choice", FadeIn(T("bad:", .9, -.8, 38, C1)))
        t.at("look here now", FadeIn(T("now here, then there", 3.9, -.8, 34).align_to([1.9, 0, 0], LEFT)))

    def p_stiff_10(self, t):
        self.show([FadeIn(txt("a large H", 48, HC, weight="BOLD").move_to([0, 1.9, 0]))], rt=.6)
        t.at("stiff against small torques", FadeIn(T("stiff against small torques", 0, .6, 42, C2)))
        t.at("works against you", FadeIn(T("hard to move when you want to", 0, -.6, 42, C1)))

    # ============================================================ recap
    def p_recap_1(self, t):
        a, s, v = self.pioneer((-3.4, -.6), 1.35)
        h = Vec3(v, lambda: [0, 0, 1.7], HC, HV, size=60, sw=11, tip=.3, live=False, base=lambda: [0, 0, .3])
        self.show([FadeIn(self.sky(24, 7)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("It spins quietly", FadeIn(h), a.animate(rate_func=linear).set_value(8), rt=3.6)
        self.stop(s)
        t.at("the axis lies on H", FadeIn(T("perfect: the axis lies on H", 3.3, .9, 36)))
        t.at("on a small cone", FadeIn(T("if not: a small cone", 3.3, 0, 36, C3)))

    def p_recap_2(self, t):
        n = ValueTracker(0)
        c, h = self.clock((-5.0, .3), 1.15, WP, n)
        v, b, a, H, r = self.space(n, "pencil", (-.4, -.5), .85, 1.8)
        v3, bc, sc, w = self.rolling(n, (4.4, -.6), .85)
        self.show([FadeIn(c), FadeIn(h), FadeIn(T("on board", -5.0, 2.3, 36, C2))], rt=.6)
        self.add(h)
        t.at("the transverse part runs", n.animate(rate_func=linear).set_value(8), rt=2.0)
        t.at("the axis draws a cone", FadeIn(H), FadeIn(a), FadeIn(r), FadeIn(T("from outside", 0, 2.3, 36, HC)), rt=.6)
        self.add(a)
        t.do(n.animate(rate_func=linear).set_value(16), rt=2.0)
        t.at("the angle to H", FadeIn(T("nutation angle", 0, -2.1, 36, VEC)), rt=.6)
        t.at("the two rolling cones", FadeIn(sc), FadeIn(bc), FadeIn(w), FadeIn(T("both", 4.6, 2.3, 36, VEC)), rt=.6)
        self.add(sc, bc, w)
        t.do(n.animate(rate_func=linear).set_value(26), rt=max(.8, t.remaining - .2))
        self.stop(h, a, sc, bc, w)

    def p_recap_3(self, t):
        self.show([], rt=.3)
        t.do(FadeIn(txt("H follows the torque, not the force", 44, HC).move_to([0, 1.6, 0])), rt=.8)
        t.at("the more slowly it turns", FadeIn(MathTex(r"\text{rate} = \frac{\tau}{H}", font_size=92, color=VEC).move_to([0, -.5, 0])))

    def p_recap_4(self, t):
        r = column(*[txt(f"{k}   {s}", 38) for k, s in enumerate(("D5: the speed of the clock hand", "D6: the speed of the cone", "the exact solution: mind the order"), 1)], buff=.7).move_to([0, .2, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([HD("your turn")], rt=.6)
        self.lines(t, (("In derivation D five", r[0]), ("in D six", r[1]), ("Then you write the exact", r[2])))

    def p_recap_5(self, t):
        self.show([FadeIn(txt("Next: lesson 4", 44, VEC, weight="BOLD").move_to([0, 2.0, 0]))], rt=.6)
        r = [T(s, 0, y, 40, c) for s, y, c in (("How small must the time steps be?", .8, WHITE), ("How can you trust a result?", -.2, WHITE), ("The torque that gravity makes", -1.4, TC))]
        self.lines(t, (("how small the time steps", r[0]), ("how you can trust", r[1]), ("the torque that gravity makes", r[2])))
