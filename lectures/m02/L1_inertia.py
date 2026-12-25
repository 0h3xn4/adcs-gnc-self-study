"""m02.L1 - Inertia: the pictures.

The words are in L1_inertia.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the closed form of the principal
moments of a 2x2 block (derivation D2), a cylinder or box formula (D1, graded
inertia_box), the short cut for two parts (drill), the proof of the parallel
axis theorem, the repair of a left-handed frame, or why the triangle test needs
the principal moments (exercises of the lesson).

Conventions: I_B = A_BN I_N A_BN^T, H = I omega about the centre of mass,
principal moments in ascending order. M&C write J for the inertia.
Sources: L1_inertia.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *


# ---------------------------------------------------------------------------- numbers
def I_of(pts, m):
    """The definition, M&C Eq. (3.64)."""
    return sum(w * ((p @ p) * np.eye(3) - np.outer(p, p)) for p, w in zip(np.atleast_2d(np.asarray(pts, float)), np.broadcast_to(m, len(np.atleast_2d(pts)))))


def shift(m, r):
    r = np.asarray(r, float)
    return m * ((r @ r) * np.eye(3) - np.outer(r, r))


# chair: 2 x 2 kg at 0.8 m and at 0.2 m
assert np.isclose(4 * .8 ** 2, 2.56) and np.isclose(4 * .2 ** 2, .16) and np.isclose(2.56 / .16, 16)
# dumbbell: 2 kg at +-(1, 0.5, 0)
RHO = np.array([1, .5, 0])
I_D = I_of([RHO, -RHO], 2)
assert np.allclose(I_D, [[1, -2, 0], [-2, 4, 0], [0, 0, 5]])
H1 = I_D @ [1, 0, 0]
assert np.allclose(H1, sum(2 * np.cross(p, np.cross([1, 0, 0], p)) for p in (RHO, -RHO))) and abs(H1 @ RHO) < 1e-12
ANG1 = np.degrees(np.arccos(unit(H1)[0]))
assert round(ANG1) == 63 and np.allclose(np.cross([1, 0, 0], RHO), [0, 0, .5])       # 0.5 m/s, towards the viewer
# bus and panel
M1, I1, M2, I2, RP = 100., np.diag([40., 30, 35]), 20., np.diag([1.6, .2, 1.8]), np.array([0, 2.4, .6])
assert np.isclose(2.4 ** 2 + .6 ** 2, 6.12) and np.isclose(shift(M2, RP)[0, 0], 122.4) and np.isclose((I2 + shift(M2, RP))[0, 0], 124)
CM = M2 * RP / (M1 + M2)
D1, D2 = -CM, RP - CM
assert np.allclose(CM, [0, .4, .1]) and np.allclose(D2, [0, 2, .5]) and np.allclose(D1, [0, -.4, -.1])
assert np.isclose(shift(M2, D2)[0, 0], 85) and np.isclose(shift(M1, D1)[0, 0], 17)
I_S = I1 + shift(M1, D1) + I2 + shift(M2, D2)
assert np.allclose(I_S, [[143.6, 0, 0], [0, 36.2, -24], [0, -24, 132.8]]) and round(100 * (1.6 + 85) / 143.6) == 60


def cloud(m, diag, c):
    """Six point masses with the moments diag about their centre c."""
    s = (sum(diag) / 2 - np.asarray(diag)) / m                   # mean squares of the coordinates
    return [np.asarray(c) + sg * np.sqrt(3 * s[k]) * np.eye(3)[k] for k in range(3) for sg in (1, -1)], m / 6


_p1, _m1 = cloud(M1, np.diag(I1), D1)
_p2, _m2 = cloud(M2, np.diag(I2), D2)
assert np.allclose(I_of(_p1, _m1) + I_of(_p2, _m2), I_S)         # the second way, without a shift
W_S, V_S = np.linalg.eigh(I_S)
assert np.allclose(np.round(W_S, 1), [30.6, 138.4, 143.6]) and np.linalg.det(V_S) < 0
TILT = np.degrees(np.arctan(V_S[2, 0] / V_S[1, 0]))
assert r2(TILT, 1) == 13.2 and round(2 * TILT) == 26
assert np.allclose(np.linalg.eigvalsh(I_S * np.where(np.eye(3) > 0, 1, -1)), W_S)          # wrong signs: the same moments
assert round(W_S[0] + W_S[1]) == 169 and 143.6 < 169


def Hdir(a):
    """Direction (deg) of H in the plane of axes 2 and 3 when omega points at the angle a from axis 2."""
    h = I_S[1:, 1:] @ [np.cos(a * D), np.sin(a * D)]
    return np.degrees(np.arctan2(h[1], h[0]))


assert round(Hdir(0)) == -34 and round(Hdir(45)) == 84 and abs(Hdir(TILT) - TILT) < 1e-6 and abs(Hdir(TILT + 90) - TILT - 90) < 1e-6
# change of frame
A30, I_N = R1(30 * D), np.diag([10., 20, 30])
I_B = A30 @ I_N @ A30.T
assert np.allclose(np.round(I_B, 2), [[10, 0, 0], [0, 22.5, 4.33], [0, 4.33, 27.5]]) and np.isclose(np.trace(I_B), 60)
assert np.allclose([(A30 @ I_N)[1, 2], (A30 @ I_N)[2, 1]], [15, -10])
# nearly equal moments
_w, _v = np.linalg.eigh(np.array([[100, .5], [.5, 101]]))
SMALL = abs(np.degrees(np.arctan(_v[1, 0] / _v[0, 0])))
assert 22 < SMALL < 23 and np.allclose(np.abs(_w - [100, 101]), .207, atol=1e-3)
_J = I_S.copy()
_J[1, 2] += .5
_J[2, 1] += .5
_v = np.linalg.eigh(_J)[1]
assert .2 < TILT - np.degrees(np.arctan(_v[2, 0] / _v[1, 0])) < .3


def W3(b):
    """Body components (b1, b2, b3) as world coordinates: b1 to the right, b2 up, b3 towards the viewer."""
    return np.array([b[2], b[0], b[1]], float)


IM = r"I"
SUMF = [r"I =", r"\sum m_i\big(", r"\lVert\boldsymbol\rho_i\rVert^2\,\mathbf 1", "-", r"\boldsymbol\rho_i\boldsymbol\rho_i^T", r"\big)"]


class Lecture(BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ small shared pictures
    def holders(self, y=-2.4):
        g = VGroup()
        for x, h in ((-3.6, 0.0), (-1.2, 0.12), (1.3, 0.3)):
            head = Circle(0.26, color=GREY_A, fill_color=GREY_A, fill_opacity=1).move_to([x, y + 1.62 + h, 0])
            body = VMobject(color=GREY_B, stroke_width=34).set_points_as_corners([[x, y, 0], [x, y + 1.2 + h, 0]])
            arms = VGroup(*[Line([x + s * 0.1, y + 1.1 + h, 0], [x + s * 0.55, 0.75 + 0.16 * x, 0], color=GREY_B, stroke_width=13) for s in (-1, 1)])
            g.add(VGroup(arms, body, head))
        return g

    def flat_pencil(self):
        tube = Rectangle(width=6.4, height=0.5, color=GREY_A, fill_color=GREY_A, fill_opacity=1)
        nose = Polygon([3.2, .25, 0], [3.2, -.25, 0], [4.2, 0, 0], color=GOLD_, fill_color=GOLD_, fill_opacity=1)
        bands = VGroup(*[Rectangle(width=0.22, height=0.5, color=GREY_D, fill_color=GREY_D, fill_opacity=1).move_to([x, 0, 0]) for x in (-2.1, 0.2, 2.2)])
        return VGroup(tube, nose, bands).rotate(np.arctan(0.16)).move_to([-0.7, 1.1, 0])

    def expl(self, o, s=1.5, roll=0.0, fl=0.0, wires=True):
        """Explorer 1 as a pencil: trackers for the roll about the long axis and for the flat spin."""
        a, b = ValueTracker(roll), ValueTracker(fl)
        v = View(18, 16).at(o, s)
        p = pencil(v, lambda: R2(a.get_value()) @ R1(b.get_value()), 1.0, wires=wires)
        return a, b, p, v

    def chair(self, o, r, a, k=1.75, box=True):
        """A person on an office chair from above: trackers r (distance of the books, m) and a (angle, rad)."""
        o = np.array([o[0], o[1], 0.0])

        def make():
            u = np.array([np.cos(a.get_value()), np.sin(a.get_value()), 0])
            w = np.array([-u[1], u[0], 0])
            g = VGroup()
            for s in (-1, 1):
                p = o + s * k * r.get_value() * u
                g.add(VMobject(color="#8c6f5a", stroke_width=22).set_points_as_corners([o + s * 0.35 * u, p + 0.001 * u]))
                if box:
                    g.add(Rectangle(width=0.42, height=0.62, color="#b5443c", fill_color="#b5443c", fill_opacity=1, stroke_width=2).rotate(a.get_value()).move_to(p + 0.05 * w))
            g.add(Ellipse(width=1.25, height=0.62, color="#4a6fa5", fill_color="#4a6fa5", fill_opacity=1, stroke_width=2).rotate(a.get_value()).move_to(o),
                  Circle(0.27, color="#e0b896", fill_color="#e0b896", fill_opacity=1, stroke_width=2).move_to(o),
                  Dot(o + 0.27 * w, radius=0.06, color="#e0b896"))
            return g
        seat = Circle(0.75, color=GREY_D, fill_color="#20262e", fill_opacity=1, stroke_width=4).move_to(o)
        return seat, always_redraw(make)

    def dumb(self, o=(-3.3, -0.2), s=1.75, view=(-26, 16), axes=True, live=True):
        """The dumbbell in body axes, with a tracker for the turn about axis one."""
        a = ValueTracker(0)
        v = View(*view).at(o, s)

        def pos(b):
            c, z = np.cos(a.get_value()), np.sin(a.get_value())
            return v.p(W3([b[0], c * b[1] - z * b[2], z * b[1] + c * b[2]]))

        def make():
            return VGroup(Line(pos(-RHO), pos(RHO), color=GREY_B, stroke_width=9), weight(pos(-RHO)), weight(pos(RHO)))
        g = always_redraw(make) if live else make()
        ax = VGroup(*[Vec3(v, lambda i=i: 1.45 * W3(np.eye(3)[i]), AXES[i], BLAB[i], live=False) for i in range(3)]) if axes else VGroup()
        return a, v, g, ax

    def arrow_b(self, v, b, color, lab=None, k=1.0, sw=10):
        return Vec3(v, lambda: k * W3(b), color, lab, size=56, sw=sw, tip=0.3, live=False)

    def sat(self, o=(-3.6, -0.3), s=1.25, ref=(0, 0)):
        return BoomSat(o, s, ref)

    def mat(self, vals, at=(3.4, 0.3, 0), size=52, d=1, lhs=r"I =", unit_=r"\mathrm{kg\,m^2}"):
        g = Grid(vals, size=size, d=d)
        row = VGroup(tex(lhs, size=size + 4), g)
        if unit_:
            row.add(tex(unit_, size=44, color=GREY_B))
        row.arrange(RIGHT, buff=0.2).move_to(at)
        row.g = g
        return row

    def sumf(self, y=0.0, size=66, x=0):
        f = MathTex(*SUMF, font_size=size).move_to([x, y, 0])
        f[2].set_color(C2), f[4].set_color(C1)
        return f

    def shiftf(self, y=0.0, size=66, x=0):
        f = MathTex(r"I_O", "=", r"I_{cm}", "+", "m", r"\big(\lVert\mathbf r\rVert^2\,\mathbf 1 - \mathbf r\,\mathbf r^T\big)", font_size=size).move_to([x, y, 0])
        f[2].set_color(C2), f[4:].set_color(VEC)
        return f

    # ============================================================ opening
    def p_open_1(self, t):
        h, p = self.holders(), self.flat_pencil()
        self.show([FadeIn(h), FadeIn(p)])
        t.at("long and thin", Indicate(p, color=VEC, scale_factor=1.05))
        t.at("The satellite is a model of", FadeIn(txt("Explorer 1", 44, VEC, weight="BOLD").move_to([-3.6, 2.45, 0])))
        t.at("the first satellite that", FadeIn(txt("first US satellite in orbit", TX).move_to([-3.6, 1.8, 0])))

    def p_open_2(self, t):
        a, b, p, v = self.expl((-2.6, -0.2), 1.75)
        self.show([FadeIn(p)])
        self.add(p)
        t.at("spin about its long axis", a.animate(rate_func=linear).set_value(5.5), FadeIn(txt("the plan", 38, C2).move_to([4.4, 1.6, 0])), rt=3.4)
        t.at("A spinning body keeps", a.animate(rate_func=linear).set_value(11), rt=3.4)
        t.at("a flat spin", FadeIn(txt("flat spin", 38, C1).move_to([4.4, 0.2, 0])), a.animate(rate_func=linear).set_value(12), rt=0.8)
        t.at("end over end", b.animate(rate_func=linear).set_value(-2 * PI), rt=4.0)
        self.stop(p)

    def p_open_3(self, t):
        r = VGroup(txt("a push?", 44), txt("a thruster?", 44)).arrange(DOWN, buff=0.7).move_to([-3.2, 0.3, 0])
        self.show([FadeIn(r[0])], rt=0.4)
        t.do(Create(strike(r[0])), rt=0.5)
        t.at("No thruster had fired", FadeIn(r[1]), rt=0.4)
        t.do(Create(strike(r[1])), rt=0.5)
        q = VGroup(txt("Why does the", 42), txt("axis change?", 42)).arrange(DOWN, buff=0.3).move_to([3.4, 0.3, 0]).set_color(VEC)
        t.at("So how can a satellite", FadeIn(q))

    def p_open_4(self, t):
        a, b, p, v = self.expl((0, 1.5), 1.35, roll=0.5)
        self.stop(p)
        self.show([FadeIn(p)])
        l = VGroup(txt("1   energy", 42, C1, weight="BOLD"), txt("the wires move", TX), txt("lesson 2", TX, GREY_B)).arrange(DOWN, buff=0.3).move_to([-3.6, -1.5, 0])
        r = VGroup(txt("2   where the mass is", 42, VEC, weight="BOLD"), txt("easy or hard to turn", TX), txt("today", TX, GREY_B)).arrange(DOWN, buff=0.3).move_to([3.2, -1.5, 0])
        t.at("One part is energy", FadeIn(l[0]))
        t.at("four flexible wire antennas", FadeIn(l[1]), Indicate(VGroup(*[m for m in p if m.seen]), color=C1, scale_factor=1.04))
        t.at("in the next lesson", FadeIn(l[2]))
        t.at("The other part is the shape", FadeIn(r[0]))
        t.at("A pencil has one axis", FadeIn(r[1]))
        t.at("it is called inertia", FadeIn(r[2]))

    def p_open_5(self, t):
        def row(y, items, cols):
            g = VGroup()
            for k, (s, c) in enumerate(zip(items, cols)):
                b = RoundedRectangle(width=3.3, height=1.3, corner_radius=0.18, color=c, stroke_width=5).move_to([-1.0 + 4.3 * k, y, 0])
                g.add(VGroup(b, txt(s, 34, c).move_to(b)))
            g.add(arrow2(g[0].get_right() + .1 * RIGHT, g[1].get_left() + .1 * LEFT, WHITE))
            return g
        n1, n2 = txt("Module 1", 36, GREY_B).move_to([-5.1, 1.2, 0]), txt("Module 2", 36, GREY_B).move_to([-5.1, -1.2, 0])
        a, b = row(1.2, ("turning rate", "attitude"), (VEC, C2)), row(-1.2, ("torque", "turning rate"), (TC, VEC))
        self.show([FadeIn(n1), FadeIn(a[0])], rt=0.7)
        t.at("we computed the attitude", FadeIn(a[1]), GrowArrow(a[2]))
        t.at("is called kinematics", FadeIn(txt("kinematics", TX, GREY_B).move_to([1.15, 2.2, 0])))
        t.at("Now we ask what makes", FadeIn(n2), FadeIn(b[1]))
        t.at("That is dynamics", FadeIn(txt("dynamics", TX, GREY_B).move_to([1.15, -0.2, 0])))
        t.at("this is where torques", FadeIn(b[0]), GrowArrow(b[2]))

    def p_open_6(self, t):
        r = column(*[VGroup(txt(k, 36, VEC), txt(s, 36)).arrange(RIGHT, buff=0.5) for k, s in (
            ("1", "how hard is it to turn a body?"), ("2", "the torque: Euler's equations"), ("3", "spinning satellites"), ("4", "the simulator, and gravity"))], buff=0.6).move_to([0, -0.1, 0])
        self.show([FadeIn(txt("the way through Module 2", 40, GREY_B).move_to([0, 2.5, 0]))], rt=0.6)
        self.lines(t, (("Today, we find out", r[0]), ("In lesson two", r[1]), ("In lesson three", r[2]), ("And in lesson four", r[3])))

    def p_open_7(self, t):
        a = VGroup(txt("attitude matrix", 36, GREY_B), tex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", size=66)).arrange(DOWN, buff=0.6).move_to([-3.5, 0.6, 0])
        v = View(30, 22).at((3.4, -1.1), 1.5)
        e = unit([.2, .25, 1])
        om = Vec3(v, lambda: 1.7 * e, VEC, OM, size=60, sw=11, tip=0.32, live=False)
        ta = turn_arrow(v, e, radius=0.6, height=0.8, sw=6)
        self.show([FadeIn(a[0])], rt=0.6)
        t.at("takes the components of an arrow", FadeIn(a[1]))
        t.at("the angular velocity omega", FadeIn(txt("angular velocity", 36, GREY_B).move_to([3.4, 2.2, 0])), FadeIn(om))
        t.at("along the axis of the turn", FadeIn(ta))
        t.at("its length is the turning rate", FadeIn(txt("length = turning rate", TX).move_to([3.4, -2.0, 0])))

    def p_open_8(self, t):
        self.goals(t, ("say what each number of an inertia matrix means", "build the inertia of a spacecraft from parts",
                       "find the natural axes of a body", "tell if a matrix can be true"),
                   ("Say what each number", "Build the inertia", "Find the natural axes", "And look at a matrix"), "After this lecture you can")

    # ============================================================ 1 chair
    def p_chair_1(self, t):
        r, a = ValueTracker(0.95), ValueTracker(0.2)
        seat, c = self.chair((-2.6, -0.2), r, a, 2.5)
        self.show([FadeIn(seat), FadeIn(c)])
        self.add(c)
        t.at("stretch out your arms", FadeIn(txt("arms out", 38).move_to([4.2, 1.0, 0])))
        t.at("a gentle push", a.animate(rate_func=linear).set_value(1.6), rt=1.4)
        t.at("Now pull the books in", r.animate.set_value(0.3), FadeIn(txt("arms in: faster", 38, VEC).move_to([4.2, 0.0, 0])), rt=0.9)
        t.do(a.animate(rate_func=linear).set_value(2.4 + 4 * PI), rt=3.2)
        self.stop(c)

    def p_chair_2(self, t):
        g = VGroup()
        for x, r0 in ((-3.4, 0.95), (3.4, 0.3)):
            s, c = self.chair((x, 0.8, 0), ValueTracker(r0), ValueTracker(0), 2.3)
            self.stop(c)
            g.add(VGroup(s, c))
        self.show([FadeIn(g)])
        t.at("Your mass is the same", FadeIn(txt("same mass", 38).move_to([0, -1.4, 0])))
        t.at("Only the place of the books", FadeIn(txt("other place", 38, VEC).move_to([0, -2.2, 0])))

    def p_chair_3(self, t):
        cart = VGroup(Rectangle(width=1.8, height=0.9, color=C3, fill_color=C3, fill_opacity=0.6, stroke_width=4),
                      Circle(0.2, color=GREY_B, fill_color=GREY_B, fill_opacity=1).move_to([-.5, -.6, 0]), Circle(0.2, color=GREY_B, fill_color=GREY_B, fill_opacity=1).move_to([.5, -.6, 0])).move_to([-4.6, 0.9, 0])
        m = tex("m", size=56).move_to(cart[0])
        va = arrow2([-3.6, 1.05, 0], [-2.0, 1.05, 0], VEC, 9, 0.3)
        self.show([FadeIn(cart), FadeIn(m), GrowArrow(va), FadeIn(tex(r"\mathbf v", size=56, color=VEC).next_to(va, UP, buff=0.12))])
        f = tex(r"\mathbf p", "=", "m", r"\,\mathbf v", size=88).move_to([3.3, 1.0, 0])
        f[0].set_color(HC), f[3].set_color(VEC)
        t.at("mass times velocity", FadeIn(f))
        t.at("the mass is one number", Create(SurroundingRectangle(f[2], color=WHITE, stroke_width=5)))
        t.at("which direction you push", FadeIn(txt("the same in every direction", 36).move_to([0, -1.8, 0])))

    def lever(self, o, d, a=0.45):
        o = np.asarray(o, float)
        p = flat(o, d, a)
        w = np.array([-np.sin(a), np.cos(a), 0])
        return p, w, VGroup(Line(o, p, color=GREY_B, stroke_width=6), Dot(o, radius=0.12, color=VEC), weight(p, 0.24))

    def p_chair_4(self, t):
        o = np.array([-5.4, -1.6, 0])
        p, w, g = self.lever(o, 3.4)
        self.show([FadeIn(g), FadeIn(txt("axis", TX, VEC).next_to(o, UP, buff=0.25))])
        f = tex(r"\mathbf H", ":", r"\ d", r"\cdot", "m v", size=80).move_to([3.4, 1.2, 0])
        f[0].set_color(HC), f[2].set_color(C2)
        t.at("write it as capital H", FadeIn(txt("angular momentum", 38, HC).move_to([3.4, 2.4, 0])), FadeIn(f[0]))
        mv = arrow2(p, p + 1.7 * w, WHITE, 9, 0.3)
        t.at("its ordinary momentum", GrowArrow(mv), FadeIn(tex("m v", size=56).next_to(mv, RIGHT, buff=0.15)), FadeIn(f[4]))
        off = 0.35 * np.array([np.sin(.45), -np.cos(.45), 0])
        dl = VGroup(Line(o + off, p + off, color=C2, stroke_width=6), tex("d", size=56, color=C2).move_to((o + p) / 2 + 2 * off))
        t.at("multiply by its distance", FadeIn(dl), FadeIn(f[1:4]))
        t.at("a long wrench", FadeIn(txt("long lever, large effect", 34).move_to([3.4, -0.6, 0])))

    def p_chair_5(self, t):
        a = ValueTracker(0.1)
        o = np.array([-3.6, -0.2, 0])

        def make():
            u = flat(ORIGIN, 1, a.get_value())
            w = np.array([-u[1], u[0], 0])
            g = VGroup(Line(o, o + 2.5 * u, color=GREY_B, stroke_width=6), Dot(o, radius=0.12, color=VEC))
            for k in (1, 2):
                q = o + 1.2 * k * u
                g.add(arrow2(q, q + 0.8 * k * w, WHITE, 8, 0.26), weight(q, 0.2))
            return g
        rings = VGroup(*[Circle(1.2 * k, color=GREY_D, stroke_width=4).move_to(o) for k in (1, 2)])
        g = always_redraw(make)
        self.show([FadeIn(rings), FadeIn(g)])
        self.add(g)
        t.at("go around a larger circle", a.animate(rate_func=linear).set_value(1.7), rt=3.6)
        X = RX + 0.1
        f1 = tex("v", "=", "d", r"\,\omega", size=76).move_to([X, 1.4, 0])
        f1[2].set_color(C2), f1[3].set_color(VEC)
        t.at("the turning rate times the distance", FadeIn(f1))
        f2 = tex("H", "=", "d", r"\cdot m\,", "d", r"\,\omega", size=76).move_to([X, 0.0, 0])
        for k, c in ((0, HC), (2, C2), (4, C2), (5, VEC)):
            f2[k].set_color(c)
        t.at("we multiply by the distance once more", FadeIn(f2))
        f3 = tex("H", "=", r"m\,d^2", r"\,\omega", size=84).move_to([X, -1.5, 0])
        f3[0].set_color(HC), f3[2].set_color(C2), f3[3].set_color(VEC)
        t.at("mass, times distance squared", FadeIn(f3))
        self.stop(g)

    def p_chair_6(self, t):
        f = tex("H", "=", r"m\,d^2", r"\,\omega", size=84).move_to([0, 1.7, 0])
        f[0].set_color(HC), f[2].set_color(C2), f[3].set_color(VEC)
        self.show([FadeIn(f)])
        t.at("Mass times distance squared is", Create(SurroundingRectangle(f[2], color=C2, stroke_width=5)), FadeIn(txt("moment of inertia", 40, C2, weight="BOLD").move_to([0, 0.5, 0])))
        t.at("you add it up over", FadeIn(tex(r"I = \sum m_i\, d_i^2", size=88).move_to([0, -0.9, 0])))
        t.at("The unit is", FadeIn(tex(r"\mathrm{kg\,m^2}", size=60, color=GREY_B).move_to([0, -2.3, 0])))

    def p_chair_7(self, t):
        s, c = self.chair((-3.5, -0.2, 0), ValueTracker(0.8), ValueTracker(0), 2.9)
        self.stop(c)
        self.show([FadeIn(s), FadeIn(c)])
        t.at("two kilograms", *[FadeIn(txt("2 kg", 36).move_to([-3.5 + k * 2.32, 1.0, 0])) for k in (-1, 1)])
        dl = VGroup(DoubleArrow([-3.5, -1.3, 0], [-3.5 + 2.32, -1.3, 0], buff=0, color=C2, stroke_width=6, tip_length=0.22), txt("0.8 m", 36, C2).move_to([-2.3, -1.85, 0]))
        t.at("is zero point eight metres", FadeIn(dl))
        t.at("Zero point eight squared", FadeIn(tex("0.8^2 = 0.64", size=68, color=C2).move_to([RX, 0.9, 0])))
        t.at("Times four kilograms", FadeIn(tex(r"4 \times 0.64 = 2.56", size=68).move_to([RX, -0.4, 0])))

    def p_chair_8(self, t):
        r = ValueTracker(0.8)
        s, c = self.chair((-3.5, -0.2, 0), r, ValueTracker(0), 2.9)
        self.show([FadeIn(s), FadeIn(c), FadeIn(tex(r"I = 2.56", size=68, color=GREY_B).move_to([RX, 1.4, 0]))], rt=0.4)
        self.add(c)
        t.do(r.animate.set_value(0.2), rt=1.6)
        t.at("a quarter of the distance", FadeIn(txt("a quarter of the distance", 36, C2).move_to([RX, 0.2, 0])))
        t.at("What happens", FadeIn(tex(r"I =\ ?", size=80, color=VEC).move_to([RX, -1.2, 0])))
        self.stop(c)

    def p_chair_9(self, t):
        b = VGroup(self.bar(-4.6, -1.9, 3.6, C2, "0.8 m", "2.56"), self.bar(-2.4, -1.9, 3.6 / 16, C2, "0.2 m", "0.16"))
        self.show([FadeIn(b[0])])
        t.at("It drops to one sixteenth", FadeIn(b[1][:2]), FadeIn(tex(r"\left(\tfrac14\right)^2 = \tfrac1{16}", size=72, color=VEC).move_to([RX, 1.3, 0])))
        t.at("Zero point two squared", FadeIn(tex(r"4 \times 0.04 = 0.16", size=68).move_to([RX, -0.3, 0])), FadeIn(b[1][2]))
        t.at("the weights hardly count", FadeIn(txt("only your body is left", 36).move_to([RX, -1.7, 0])))

    def p_chair_10(self, t):
        S = self.sat((-2.2, -0.2), 1.6)
        self.show([FadeIn(S.all())])
        bat = VGroup(Rectangle(width=0.9, height=0.7, color=C1, fill_color=C1, fill_opacity=0.8, stroke_width=3).move_to(S.at(0, 0)))
        t.at("A light solar panel", FadeIn(txt("light, far away", 36, VEC).move_to([2.6, 1.8, 0])), Indicate(S.panel(), color=VEC, scale_factor=1.15))
        t.at("a heavy battery", FadeIn(bat), FadeIn(txt("heavy, in the middle", 36, C1).move_to([-2.2, -2.4, 0])))

    def p_chair_11(self, t):
        f = tex(r"I = \sum", "m_i", r"\,d_i^2", size=110).move_to([0, 0.8, 0])
        f[2].set_color(C2)
        self.show([FadeIn(f)])
        t.at("How much mass there is", Indicate(f[1], color=WHITE, scale_factor=1.3))
        t.at("but where it sits", FadeIn(txt("where the mass sits matters more", 38, C2).move_to([0, -1.5, 0])), Indicate(f[2], color=C2))

    # ============================================================ 2 matrix
    def p_matrix_1(self, t):
        v = View(30, 22).at((-3.2, -0.3), 1.7)
        a = ValueTracker(0)
        ax = [np.eye(3)[2], np.eye(3)[0], unit([1, 1, .6])]
        k = [0]
        sc = spacecraft(v, lambda: A_ax(ax[k[0]], a.get_value()), 1.1)
        self.show([FadeIn(sc)])
        self.add(sc)
        t.at("there was only one axis", FadeIn(txt("chair: one axis", 38, GREY_B).move_to([RX, 1.5, 0])))
        t.at("it can turn about any axis", FadeIn(txt("spacecraft: any axis", 38, VEC).move_to([RX, 0.4, 0])))
        for i in range(3):
            k[0] = i
            a.set_value(0)
            t.do(a.animate(rate_func=smooth).set_value(2 * PI), rt=1.5)
        t.at("there is a second problem", FadeIn(txt("and a surprise", 38).move_to([RX, -0.7, 0])))
        self.stop(sc)

    def p_matrix_2(self, t):
        o, s = np.array([-3.0, -0.3, 0]), 2.0
        ax = screen_axes(o, 2.2)
        p = s * RHO
        self.show([FadeIn(txt("the simplest body that shows it", 40, GREY_B).move_to([0, 2.45, 0]))], rt=0.6)
        rod = VGroup(Line(o - p, o + p, color=GREY_B, stroke_width=9), weight(o - p), weight(o + p))
        t.at("Two small weights", FadeIn(rod))
        t.at("The body axes are", FadeIn(ax))
        self.add(rod)
        d1 = VGroup(DashedLine(o + [p[0], 0, 0], o + p, color=C2, stroke_width=5), txt("0.5 m", TX, C2).next_to(o + [p[0], 0.5 * p[1], 0], RIGHT, buff=0.35))
        d2 = VGroup(DashedLine(o + [0, p[1], 0], o + p, color=C1, stroke_width=5), txt("1 m", TX, C1).move_to(o + [0.95, p[1] + 0.35, 0]))
        t.at("One weight sits one metre", FadeIn(d2))
        t.at("half a metre up", FadeIn(d1))
        t.at("The other one sits", Indicate(rod[1], color=VEC), FadeIn(self.words(("two weights, 2 kg each", "rod without mass"), [RX + 0.4, 0.2, 0], TX)))

    def p_matrix_3(self, t):
        a, v, g, ax = self.dumb()
        self.show([FadeIn(ax), FadeIn(g)])
        self.add(g)
        om = self.arrow_b(v, [1, 0, 0], VEC, None, 1.0, 13)
        t.at("the axis to the right", FadeIn(om), FadeIn(tex(OM + r"= 1\ \mathrm{rad/s}", size=56, color=VEC).move_to([RX, 1.9, 0])))
        t.do(a.animate(rate_func=linear).set_value(2 * PI), rt=3.2)
        t.at("half a metre away from", FadeIn(tex(r"v = 1 \times 0.5 = 0.5\ \mathrm{m/s}", size=54).move_to([RX, 0.7, 0])))
        va = VGroup(*[Vec3(v, lambda s=s: 1.6 * W3(np.cross([1, 0, 0], s * RHO)), WHITE, None, sw=9, live=False, base=lambda s=s: W3(s * RHO)) for s in (1, -1)])
        t.at("it is coming towards you", FadeIn(va[0]), FadeIn(txt("upper: towards you", 34).move_to([RX, -0.6, 0])))
        t.at("the lower weight is going", FadeIn(va[1]), FadeIn(txt("lower: away from you", 34).move_to([RX, -1.4, 0])))
        self.va = va
        self.stop(g)

    def p_matrix_4(self, t):
        a, v, g, ax = self.dumb(live=False)
        va = VGroup(*[Vec3(v, lambda s=s: 1.6 * W3(np.cross([1, 0, 0], s * RHO)), WHITE, None, sw=9, live=False, base=lambda s=s: W3(s * RHO)) for s in (1, -1)])
        self.show([FadeIn(ax), FadeIn(g), FadeIn(va)])
        r = self.words(("at a right angle to the motion", "at a right angle to the rod"), [RX, 1.4, 0], 34, 0.5)
        t.at("at a right angle to the motion", FadeIn(r[0]))
        t.at("at a right angle to the line", FadeIn(r[1]))
        h = self.arrow_b(v, H1, HC, HV, 0.62)
        t.at("the angular momentum is perpendicular", FadeIn(h), FadeIn(right_angle3(v, W3(RHO), W3(H1), 0.22, WHITE)))
        t.at("And the rod is tilted", Indicate(g, color=VEC, scale_factor=1.05), FadeIn(txt("so H is tilted, too", 38, HC).move_to([RX, -0.8, 0])))

    def two(self, x=-3.4, y=0.6, k=1.0):
        """omega and H of the dumbbell in the plane of the screen."""
        o = np.array([x, y, 0])
        om = VGroup(arrow2(o, o + 2.0 * k * RIGHT, VEC, 12, 0.32), tex(OM, size=60, color=VEC).next_to(o + 2.0 * k * RIGHT, UP, buff=0.12))
        tip = o + 1.1 * k * H1
        h = VGroup(arrow2(o, tip, HC, 12, 0.32), tex(HV, size=60, color=HC).next_to(tip, RIGHT, buff=0.15))
        arc = Arc(radius=0.75 * k, start_angle=0, angle=-ANG1 * D, arc_center=o, color=WHITE, stroke_width=5)
        return o, om, h, arc

    def p_matrix_5(self, t):
        o, om, h, arc = self.two()
        rod = VGroup(Line(o - 1.5 * RHO, o + 1.5 * RHO, color=GREY_B, stroke_width=9), weight(o - 1.5 * RHO, 0.2), weight(o + 1.5 * RHO, 0.2))
        self.show([FadeIn(rod)])
        t.at("omega points to the right", FadeIn(om))
        t.at("points to the right and down", FadeIn(h))
        t.at("sixty three degrees", FadeIn(arc), FadeIn(tex(r"63^\circ", size=60).move_to(o + [1.15, -0.62, 0])))
        t.at("The body turns about one axis", FadeIn(self.words(("turns about one axis,", "momentum along another"), [RX + 0.1, 0.4, 0], 34, 0.3)))

    def p_matrix_6(self, t):
        self.show([], rt=0.3)
        o = np.array([-5.2, 0.4, 0])
        l = VGroup(arrow2(o, o + 1.8 * RIGHT, VEC, 11, 0.3), arrow2(o + 0.5 * DOWN, o + 0.5 * DOWN + 3.0 * RIGHT, HC, 11, 0.3), tex(r"\mathbf v", size=56, color=VEC).move_to(o + [2.2, 0.1, 0]),
                   tex(r"\mathbf p", size=56, color=HC).move_to(o + [3.4, -0.5, 0]), txt("along a line", 38).move_to([-3.6, 2.0, 0]), txt("always the same direction", TX).move_to([-3.6, -1.7, 0]))
        t.at("For motion along a line", FadeIn(l))
        o2, om, h, arc = self.two(1.9, 0.9, 0.85)
        t.at("For rotation, in general", FadeIn(om), FadeIn(h), FadeIn(arc), FadeIn(txt("rotation", 38).move_to([3.4, 2.0, 0])), FadeIn(txt("in general not", TX, VEC).move_to([3.6, -1.9, 0])))

    def p_matrix_7(self, t):
        b = RoundedRectangle(width=2.6, height=2.0, corner_radius=0.25, color=WHITE, stroke_width=6).move_to([0, 1.1, 0])
        i = VGroup(arrow2([-3.4, 1.1, 0], [-1.5, 1.1, 0], VEC, 11, 0.3), tex(OM, size=72, color=VEC).move_to([-4.0, 1.1, 0]))
        u = VGroup(arrow2([1.5, 1.1, 0], [3.2, 0.3, 0], HC, 11, 0.3), tex(HV, size=72, color=HC).move_to([3.8, 0.2, 0]))
        self.show([FadeIn(b), FadeIn(i)])
        t.at("gives back the arrow H", FadeIn(u))
        t.at("It is a matrix, three by three", FadeIn(txt("3 × 3", 48).move_to(b)))
        f = tex(HV, "=", "I", r"\,", OM, size=110).move_to([0, -1.7, 0])
        f[0].set_color(HC), f[4].set_color(VEC)
        t.at("the equation is H equals", FadeIn(f))

    def mini(self, col, o=(-4.0, 0.0), s=1.35):
        """The dumbbell, omega along one body axis, and H = that column."""
        a, v, g, ax = self.dumb(o, s, live=False)
        w = np.eye(3)[col]
        return VGroup(ax, g, self.arrow_b(v, w, VEC, None, 0.95, 13), self.arrow_b(v, I_D[:, col], HC, HV, 0.42, 10))

    def p_matrix_8(self, t):
        m = self.mat(I_D, (2.7, 0.5, 0), 64, 0)
        pic = self.mini(0)
        self.show([FadeIn(pic[:2]), FadeIn(m[0]), FadeIn(m.g.br)])
        t.at("Column by column", *[FadeIn(tex(BLAB[j], size=48, color=AXES[j]).move_to([m.g.col(j).get_x(), m.g.get_top()[1] + 0.35, 0])) for j in range(3)])
        t.at("when you turn about b one", FadeIn(pic[2]))
        t.at("that is one, minus two", LaggedStart(*[FadeIn(x) for x in m.g.col(0)], lag_ratio=0.5), m.g.col(0).animate.set_color(HC), rt=1.6)
        t.at("the arrow that you have just seen", FadeIn(pic[3]))
        self.m, self.pic = m, pic

    def p_matrix_9(self, t):
        m = self.mat(I_D, (2.7, 0.5, 0), 64, 0)
        lab = VGroup(*[tex(BLAB[j], size=48, color=AXES[j]).move_to([m.g.col(j).get_x(), m.g.get_top()[1] + 0.35, 0]) for j in range(3)])
        m.g.col(0).set_color(GREY_B)
        p1, p2, p3 = self.mini(0), self.mini(1), self.mini(2)
        self.show([FadeIn(m[0]), FadeIn(m.g.br), FadeIn(m.g.col(0)), FadeIn(lab), FadeIn(p1[:2])], rt=0.5)
        t.at("belongs to a turn about", FadeIn(p2[2]))
        t.at("minus two, four, zero", FadeIn(m.g.col(1).set_color(HC)), FadeIn(p2[3]))
        t.at("The third column belongs", FadeOut(p2[2:]), FadeIn(p3[2]), m.g.col(1).animate.set_color(GREY_B))
        t.at("It is zero, zero, five", FadeIn(m.g.col(2).set_color(HC)), FadeIn(p3[3]))
        t.at("point the same way", FadeIn(txt("only here: same direction", 34, HC).move_to([2.7, -1.9, 0])))

    def p_matrix_10(self, t):
        m = self.mat(I_D, (-2.8, 0.7, 0), 72, 0)
        self.show([FadeIn(m)], rt=0.4)
        dg = VGroup(*[m.g.e[i][i] for i in range(3)])
        t.do(dg.animate.set_color(C2), FadeIn(txt("moments of inertia", 38, C2).move_to([3.6, 1.6, 0])))
        t.at("the squared distance from that axis", FadeIn(tex(r"I_{22} = 2 \cdot 2\,\mathrm{kg} \cdot (1\,\mathrm m)^2 = 4", size=46, color=C2).move_to([3.5, 0.7, 0])))
        off = VGroup(*[m.g.e[i][j] for i in range(3) for j in range(3) if i != j])
        t.at("the other numbers tell you", off.animate.set_color(C1), FadeIn(txt("how much H leans away", 38, C1).move_to([3.6, -0.6, 0])))
        t.at("If they're all zero", FadeIn(txt("all zero: nothing leans", 36).move_to([3.6, -1.6, 0])))

    def rodmat(self, a):
        """The matrix of the dumbbell when the rod makes the angle a (deg) with b1."""
        L = np.linalg.norm(RHO)
        p = L * np.array([np.cos(a * D), np.sin(a * D), 0])
        return I_of([p, -p], 2)

    def rodpic(self, a):
        o, s = np.array([-3.6, -0.1, 0]), 1.8
        L = s * np.linalg.norm(RHO)

        def make():
            u = flat(ORIGIN, L, a.get_value() * D)
            return VGroup(Line(o - u, o + u, color=GREY_B, stroke_width=9), weight(o - u), weight(o + u))
        return screen_axes(o, 2.4), always_redraw(make)

    def p_matrix_11(self, t):
        self.a = a = ValueTracker(np.degrees(np.arctan(.5)))
        ax, rod = self.rodpic(a)
        m = self.mat([[fnum(x, 1) for x in r] for r in self.rodmat(a.get_value())], (3.2, 0.5, 0), 56, 1, unit_=None)
        self.show([FadeIn(ax), FadeIn(rod), FadeIn(m)])
        q = VGroup(*[SurroundingRectangle(m.g.e[i][j], color=VEC, stroke_width=5, buff=0.1, corner_radius=0.12) for i, j in ((0, 1), (1, 0), (0, 0))])
        t.at("What happens to the numbers", Create(q[0]), Create(q[1]))
        t.at("what happens to the first moment", Create(q[2]))
        self.stop(rod)

    def p_matrix_12(self, t):
        a = ValueTracker(np.degrees(np.arctan(.5)))
        ax, rod = self.rodpic(a)
        m = always_redraw(lambda: self.mat([[fnum(x, 1) for x in r] for r in self.rodmat(a.get_value())], (3.2, 0.5, 0), 56, 1, unit_=None))
        self.show([FadeIn(ax), FadeIn(rod), FadeIn(m)], rt=0.4)
        self.add(rod, m)
        t.do(a.animate.set_value(0), rt=2.4)
        self.stop(rod, m)
        assert np.allclose(self.rodmat(0), np.diag([0, 5, 5]))
        t.at("nothing leans any more", FadeIn(txt("nothing leans", 36, C2).move_to([3.2, -1.3, 0])))
        t.at("their distance is zero", Create(SurroundingRectangle(m[1].e[0][0], color=VEC, stroke_width=5, buff=0.1, corner_radius=0.12)))
        t.at("For a real body", FadeIn(txt("a real body has some thickness", 34).move_to([2.9, -2.2, 0])))

    def p_matrix_13(self, t):
        f = tex(HV, "=", "I", r"\,", OM, size=120).move_to([0, 1.3, 0])
        f[0].set_color(HC), f[4].set_color(VEC)
        self.show([FadeIn(f)])
        o, om, h, arc = self.two(-0.8, -0.4, 0.75)
        t.at("the two arrows do not point", FadeIn(om), FadeIn(h), FadeIn(arc))

    # ============================================================ 3 definition
    def blob_pic(self, o=(-3.6, -0.3, 0), k=1.15):
        out, dots, G = self.body_blob(o, k)
        i = int(np.argmin(np.abs(G[:, 0] - 1.7) + np.abs(G[:, 1] - 1.0)))
        o = np.asarray(o, float)
        return o, out, dots, o + [*G[i], 0]

    def cm(self, p, r=0.18):
        return VGroup(Circle(r, color=WHITE, stroke_width=5).move_to(p), Line(p + r * LEFT, p + r * RIGHT, color=WHITE, stroke_width=4), Line(p + r * DOWN, p + r * UP, color=WHITE, stroke_width=4))

    def p_def_1(self, t):
        o, out, dots, p = self.blob_pic()
        self.show([FadeIn(out)])
        t.at("Cut the body into small", FadeIn(dots))
        t.at("from the center of mass to", FadeIn(self.cm(o)), GrowArrow(arrow2(o, p, VEC, 9, 0.28)), FadeIn(tex(r"\boldsymbol\rho_i", size=60, color=VEC).next_to(p, UR, buff=0.1)))
        t.at("the balance point of the body", FadeIn(txt("center of mass", TX).move_to(o + [0, -2.1, 0])))
        f = self.sumf(0.8, 50, 3.4)
        t.at("we build a small matrix", FadeIn(f[2:5]))
        t.at("multiply it by the mass", FadeIn(f[0:2]), FadeIn(f[5]))

    def p_def_2(self, t):
        f = self.sumf(1.9, 66)
        self.show([FadeIn(f)])
        o = np.array([-5.6, -2.4, 0])
        p = o + np.array([3.6, 2.2, 0])
        t.at("the length of the arrow squared", Indicate(f[2], color=C2), GrowArrow(arrow2(o, p, C2, 9, 0.28)), FadeIn(tex(r"\lVert\boldsymbol\rho\rVert", size=52, color=C2).move_to((o + p) / 2 + [-0.4, 0.4, 0])))
        ax = arrow2(o, o + 4.6 * RIGHT, GREY_B, 6)
        al = Line(o, [p[0], o[1], 0], color=C1, stroke_width=12)
        t.at("The second part is subtracted", Indicate(f[4], color=C1), FadeIn(ax), FadeIn(txt("axis", TX, GREY_B).next_to(ax, RIGHT, buff=0.15)))
        t.at("takes away the piece along", FadeIn(al))
        d = Line([p[0], o[1], 0], p, color=VEC, stroke_width=12)
        t.at("Only the distance from the axis", FadeIn(d), FadeIn(txt("distance", TX, VEC).next_to(d, RIGHT, buff=0.2)))
        t.at("So what is left on the diagonal", FadeIn(tex(r"I_{11} = \sum m_i\,(\rho_2^2 + \rho_3^2)", size=54).move_to([3.5, -0.4, 0])))

    def p_def_3(self, t):
        f = tex(r"I_{12} =", "-", r"\sum m_i\,\rho_1\,\rho_2", size=80).move_to([0, 1.6, 0])
        f[1].set_color(C1)
        self.show([FadeIn(f)])
        t.at("minus the mass, times the first", Indicate(f[1], color=C1, scale_factor=1.6))
        t.at("In our dumbbell", FadeIn(tex(r"\text{one weight:}\quad -\,2 \times 1 \times 0.5 = -1", size=60).move_to([0, 0.0, 0])))
        t.at("so minus two", FadeIn(tex(r"\text{two weights:}\quad I_{12} = -2", size=60, color=C1).move_to([0, -1.4, 0])), nth=1)

    def symm(self, at=(-2.6, 0.2, 0), size=66):
        n = lambda i, j: f"I_{{{min(i, j) + 1}{max(i, j) + 1}}}"  # noqa: E731
        g = Grid([[n(i, j) for j in range(3)] for i in range(3)], size=size)
        g.move_to(at)
        for (i, j), c in (((0, 1), C1), ((0, 2), VEC), ((1, 2), C3)):
            g.e[i][j].set_color(c), g.e[j][i].set_color(c)
        for i in range(3):
            g.e[i][i].set_color(C2)
        return g

    def p_def_4(self, t):
        g = self.symm()
        self.show([FadeIn(g)])
        t.at("mirror it at the diagonal", *[Indicate(g.e[i][j], color=WHITE, scale_factor=1.35) for i, j in ((0, 1), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1))], rt=1.4)
        t.at("only six are different", FadeIn(txt("9 numbers, 6 different", 40).move_to([3.6, 1.2, 0])))
        t.at("Three moments on the diagonal", FadeIn(txt("3 on the diagonal", 36, C2).move_to([3.6, 0.0, 0])))
        t.at("three numbers beside it", FadeIn(txt("3 beside it", 36, C1).move_to([3.6, -0.9, 0])))

    def p_def_5(self, t):
        c = self.card(("satellite.txt", tex(r"143.6 \quad 36.2 \quad 132.8", size=44), tex(r"0 \quad\ 0 \quad\ -24.0", size=44)), [-3.5, 0.2, 0], 5.0)
        c[1][0].set_color(GREY_B)
        t.go("Somebody will send you")
        self.show([FadeIn(c)])
        q = VGroup(*[txt(s, 40, VEC) for s in ("1   ?", "2   ?", "3   ?")]).arrange(DOWN, buff=0.7).move_to([RX, 0.2, 0])
        t.at("there are three questions", LaggedStart(*[FadeIn(m) for m in q], lag_ratio=0.4), rt=1.6)

    def q_head(self, n, s):
        return VGroup(txt(str(n), 48, VEC, weight="BOLD"), txt(s, 44, weight="BOLD")).arrange(RIGHT, buff=0.4).move_to([0, 2.2, 0])

    def p_def_6(self, t):
        S = self.sat((-3.0, -0.5), 1.35, (0.4, 0.1))
        self.show([FadeIn(self.q_head(1, "About which point?")), FadeIn(S.all())])
        ring = Rectangle(width=1.0, height=0.16, color=GREY_B, fill_color=GREY_B, fill_opacity=1).move_to(S.at(0, -0.79))
        t.at("the corner of the satellite", FadeIn(Dot(S.at(-0.82, 0.725), radius=0.15, color=C1)), FadeIn(txt("corner?", 36, C1).move_to([3.4, 0.9, 0])))
        t.at("the ring that connects it", FadeIn(ring), FadeIn(Dot(S.at(0, -0.87), radius=0.15, color=C3)), FadeIn(txt("ring?", 36, C3).move_to([3.4, 0.0, 0])))
        t.at("we want the center of mass", FadeIn(S.cross(0.4, 0.1, VEC, 0.2)), FadeIn(txt("center of mass", 40, VEC).move_to([3.4, -1.1, 0])))

    def p_def_7(self, t):
        self.show([FadeIn(self.q_head(2, "In which frame?"))])
        g = VGroup()
        for x, a, b, c in ((-3.5, "x", "z", C1), (3.3, "z", "x", C3)):
            body = Rectangle(width=2.6, height=1.0, color=GOLD_, fill_color=GOLD_, fill_opacity=0.5, stroke_width=4).move_to([x, -0.6, 0])
            o = np.array([x, -0.6, 0])
            g.add(VGroup(body, arrow2(o, o + 2.2 * RIGHT, c), arrow2(o, o + 1.6 * UP, GREY_B), tex(a, size=56, color=c).move_to(o + [2.5, 0, 0]), tex(b, size=56, color=GREY_B).move_to(o + [0.35, 1.5, 0])))
        t.at("If the mechanical team", FadeIn(g[0]))
        t.at("and you call it z", FadeIn(g[1]))
        t.at("the same numbers mean", FadeIn(txt("same numbers, different body", 38, VEC).move_to([0, -2.4, 0])))

    def p_def_8(self, t):
        self.show([FadeIn(self.q_head(3, "Which sign?"))])
        a = VGroup(txt("some authors", 36, GREY_B), tex(r"P_{12} = I_{12}", size=76)).arrange(DOWN, buff=0.5).move_to([-3.4, 0.0, 0])
        b = VGroup(txt("others", 36, GREY_B), tex(r"P_{12} =", "-", r"I_{12}", size=76)).arrange(DOWN, buff=0.5).move_to([3.4, 0.0, 0])
        b[1][1].set_color(C1)
        self.level(a, b)
        t.at("the products of inertia", FadeIn(txt("products of inertia P", 38, VEC).move_to([0, -2.0, 0])))
        t.at("some authors mean", FadeIn(a))
        t.at("others mean their negatives", FadeIn(b))

    def p_def_9(self, t):
        def g(s, x):
            m = Grid([["a", f"{s}d", f"{s}e"], [f"{s}d", "b", f"{s}f"], [f"{s}e", f"{s}f", "c"]], size=60).move_to([x, 0.4, 0])
            for i in range(3):
                m.e[i][i].set_color(C2)
            return m
        l, r = g("-", -3.4), g("+", 3.4)
        self.show([FadeIn(l), FadeIn(txt("right", 36, C2).move_to([-3.4, 2.1, 0]))])
        t.at("all three numbers beside", FadeIn(r), FadeIn(txt("wrong sign", 36, C1).move_to([3.4, 2.1, 0])))
        t.at("which moments would look strange", FadeIn(txt("which moments look strange?", 38, VEC).move_to([0, -2.0, 0])))

    def p_def_10(self, t):
        S = self.sat((-2.9, -0.3), 1.45, (0.4, 0.1))
        c = S.at(0.4, 0.1)
        self.show([FadeIn(txt("the diagonal: no difference", 38, C2).move_to([0, 2.2, 0]))])
        t.at("the body leans to", FadeIn(S.all()))

        def ray(a, col):
            u = flat(ORIGIN, 1, a * D)
            return DashedLine(c - 2.2 * u, c + 3.4 * u, color=col, stroke_width=8, dash_length=0.2)
        t.at("its natural axis would be", FadeIn(ray(TILT, C2)), FadeIn(txt("true axis", 34, C2).move_to([3.9, 0.7, 0])))
        t.do(FadeIn(ray(-TILT, C1)), FadeIn(txt("with the wrong sign", 34, C1).move_to([4.2, -1.3, 0])), rt=0.7)
        t.at("twenty six degrees", FadeIn(tex(r"26^\circ", size=72).move_to([4.0, -0.3, 0])))
        t.at("That is why you ask", FadeIn(txt("ask, don't guess", 38, VEC).move_to([0, -2.6, 0])))

    def p_def_11(self, t):
        self.show([FadeIn(tex(r"1\ \mathrm{mm} = 0.001\ \mathrm{m}", size=66).move_to([0, 1.5, 0]))])
        t.at("and it is squared here", FadeIn(tex(r"1\ \mathrm{mm}^2 = 0.000\,001\ \mathrm{m}^2", size=66).move_to([0, 0.2, 0])))
        t.at("a million times too large", FadeIn(tex(r"1\ \mathrm{kg\,m^2} = 1\,000\,000\ \mathrm{kg\,mm^2}", size=66, color=VEC).move_to([0, -1.2, 0])))

    def p_def_12(self, t):
        g, _ = self.flow((("about which", "point?"), ("in which", "frame?"), ("which", "sign?")), y=0.8, colors=[VEC] * 3, w=3.3, size=36)
        self.show([LaggedStart(*[FadeIn(m) for m in g], lag_ratio=0.5)], rt=2.4)
        t.at("Ask for all three", FadeIn(txt("ask for all three, and write them down", 38).move_to([0, -1.6, 0])))

    # ============================================================ 4 shift
    def p_shift_1(self, t):
        S = self.sat((-2.3, -0.4), 1.6)
        p = S.panel()
        self.show([FadeIn(p), FadeIn(self.cm(S.at(*S.pan)))])
        t.at("about its own center of mass", FadeIn(txt("own center: known", 36, C2).move_to([4.3, 1.4, 0])))
        t.at("But in the spacecraft", FadeIn(S.bus()), FadeIn(S.boom()))
        c = S.at(0, 0)
        t.at("It gets carried around", Create(Arc(radius=np.linalg.norm(S.at(*S.pan) - c), start_angle=-0.15, angle=0.85, arc_center=c, color=VEC, stroke_width=6)))
        t.at("what the distance does", FadeIn(DashedLine(c, S.at(*S.pan), color=VEC, stroke_width=6)), FadeIn(txt("what does the distance do?", 36, VEC).move_to([3.2, -2.3, 0])))

    def horse(self, a, o, R=1.9):
        def make():
            q = a.get_value()
            p = flat(o, R, q)
            h = q + PI / 2                                         # it looks along the circle
            b = VGroup(Ellipse(width=1.0, height=0.42, color="#a9744f", fill_color="#a9744f", fill_opacity=1, stroke_width=2),
                       Triangle(color="#a9744f", fill_color="#a9744f", fill_opacity=1, stroke_width=1).scale(0.22).rotate(-PI / 2).move_to([0.6, 0, 0]))
            return b.rotate(h, about_point=ORIGIN).shift(p)
        return always_redraw(make)

    def p_shift_2(self, t):
        o = np.array([-3.2, -0.2, 0])
        a = ValueTracker(0)
        g = VGroup(Circle(2.45, color=GREY_D, fill_color="#1c222b", fill_opacity=1, stroke_width=5).move_to(o), Dot(o, radius=0.12, color=VEC))
        h = self.horse(a, o)
        self.show([FadeIn(g), FadeIn(h)])
        self.add(h)
        t.at("goes around in a large circle", a.animate(rate_func=linear).set_value(2 * PI), rt=3.6)
        lab = VGroup(*[txt(s, 36, VEC).move_to([3.2, 1.9 - 0.75 * i, 0]) for i, s in enumerate(("north", "west", "south", "east", "north"))])
        for i, w in enumerate(("It looks to the north", "then to the west", "to the south", "to the east", "to the north again")):
            t.go(w)
            t.do(FadeIn(lab[i]), a.animate(rate_func=linear).set_value(2 * PI + i * PI / 2), rt=0.9)
        t.at("turned once about its own", FadeIn(txt("one round = one own turn", 36).move_to([3.4, -2.2, 0])))
        self.stop(h)

    def p_shift_3(self, t):
        self.show([FadeIn(txt("two motions at once", 38, GREY_B).move_to([0, 2.5, 0]))], rt=0.6)
        o1, o2 = np.array([-3.8, 0.7, 0]), np.array([2.4, 0.7, 0])
        l = VGroup(Ellipse(width=1.6, height=0.7, color="#a9744f", fill_color="#a9744f", fill_opacity=1), Arc(radius=1.1, start_angle=0.3, angle=4.6, color=C2, stroke_width=7), Dot(ORIGIN, radius=0.1, color=WHITE)).shift(o1)
        r = VGroup(Circle(1.35, color=GREY_D, stroke_width=5).move_to(o2), Line(o2, o2 + 1.35 * RIGHT, color=VEC, stroke_width=6), Dot(o2, radius=0.1, color=WHITE), Dot(o2 + 1.35 * RIGHT, radius=0.2, color="#a9744f"))
        t.at("turning about its own center", FadeIn(l), FadeIn(tex(r"I_{cm}", size=72, color=C2).move_to([-3.8, -1.5, 0])))
        t.at("the center going around", FadeIn(r))
        t.at("sat in one point", Indicate(r[3], color=VEC, scale_factor=1.6))
        t.at("Mass times distance squared", FadeIn(tex(r"m\,d^2", size=72, color=VEC).move_to([2.4, -1.5, 0])), FadeIn(tex("+", size=80).move_to([-0.7, -1.5, 0])))

    def p_shift_4(self, t):
        f = self.shiftf(0.9, 74)
        self.show([FadeIn(txt("parallel-axis theorem", 44, VEC, weight="BOLD").move_to([0, 2.3, 0]))], rt=0.7)
        t.at("about any other point is", FadeIn(f[:2]))
        t.at("the inertia about the center of mass", FadeIn(f[2]))
        t.at("plus the inertia of one single", FadeIn(f[3:]))
        o = np.array([-1.6, -2.4, 0])
        a = VGroup(arrow2(o, o + 1.2 * RIGHT, C1), arrow2(o, o + 1.2 * UP, C2))
        b = a.copy().shift([3.4, 0.4, 0])
        t.at("the axes keep their directions", FadeIn(a), FadeIn(b), FadeIn(DashedLine(o, o + [3.4, 0.4, 0], color=VEC, stroke_width=5)))

    def p_shift_5(self, t):
        f, g = self.shiftf(1.6, 70), self.sumf(-0.3, 70)
        self.show([FadeIn(f)])
        t.at("Length squared on the diagonal", Create(SurroundingRectangle(f[4:], color=VEC, stroke_width=5)))
        t.at("because it is the definition", FadeIn(g))
        t.at("The proof is short", FadeIn(txt("the proof: your exercise in the lesson", 36, GREY_B).move_to([0, -2.0, 0])))

    def panel_dims(self, S):
        """The offset of the panel with its two components."""
        c, p = S.at(0, 0), S.at(*S.pan)
        k = np.array([p[0], c[1], 0])
        return VGroup(Line(c, k, color=C2, stroke_width=7), txt("2.4 m", 34, C2).move_to([(c[0] + k[0]) / 2 + 0.5, c[1] - 0.35, 0]),
                      Line(k, p, color=C3, stroke_width=7), txt("0.6 m", 34, C3).next_to((k + p) / 2, RIGHT, buff=0.18))

    def p_shift_6(self, t):
        S = self.sat((-3.8, -0.5), 1.6)
        self.show([FadeIn(S.panel())])
        t.at("a mass of twenty kilograms", FadeIn(txt("20 kg", 40).move_to([4.2, 1.6, 0])))
        t.at("its own moment about axis one", FadeIn(txt("own moment: 1.6", 36, C2).move_to([4.2, 0.8, 0])))
        t.at("Now we mount it on", FadeIn(S.bus()), FadeIn(S.boom()), FadeIn(self.cm(S.at(0, 0))))
        d = self.panel_dims(S)
        t.at("two point four metres along", FadeIn(d[:2]))
        t.at("zero point six metres along", FadeIn(d[2:]))

    def p_shift_7(self, t):
        S = self.sat((-5.0, -0.6), 1.35)
        d = self.panel_dims(S)
        c, p = S.at(0, 0), S.at(*S.pan)
        self.show([FadeIn(S.all()), FadeIn(d), FadeIn(self.cm(c))])
        X = 3.5
        t.at("Two point four squared", FadeIn(tex("2.4^2 = 5.76", size=60, color=C2).move_to([X, 1.9, 0])))
        t.at("Zero point six squared", FadeIn(tex("0.6^2 = 0.36", size=60, color=C3).move_to([X, 1.0, 0])))
        t.at("that's six point one two", FadeIn(tex("d^2 = 6.12", size=60, color=VEC).move_to([X, 0.0, 0])), FadeIn(DashedLine(c, p, color=VEC, stroke_width=6)))
        t.at("Times twenty kilograms", FadeIn(tex(r"20 \times 6.12 = 122.4", size=60).move_to([X, -1.2, 0])))

    def p_shift_8(self, t):
        a, b = self.bar(-4.5, -2.0, 3.8 * 1.6 / 122.4, C2, "own", "1.6"), self.bar(-2.2, -2.0, 3.8, VEC, "distance", "122.4")
        self.show([FadeIn(a)])
        t.at("we get one hundred and twenty four", FadeIn(tex(r"1.6 + 122.4 = 124.0", size=66).move_to([RX, 1.0, 0])))
        t.at("how these two compare", FadeIn(b))
        t.at("everything comes from the distance", FadeIn(txt("the distance makes it", 38, VEC).move_to([RX, -0.6, 0])))

    def p_shift_9(self, t):
        ax = Axes(x_range=[-2.2, 2.2, 5], y_range=[0, 5, 6], x_length=8.4, y_length=4.0, tips=False, axis_config={"color": GREY_B, "stroke_width": 4, "include_ticks": False}).move_to([-1.0, -0.2, 0])
        c = ax.plot(lambda x: 0.9 + 0.8 * x * x, x_range=[-2.1, 2.1, .05], color=VEC, stroke_width=8)
        self.show([FadeIn(ax), FadeIn(txt("place of the axis", TX, GREY_B).next_to(ax, DOWN, buff=0.15)), FadeIn(txt("moment", TX, GREY_B).move_to([-1.0, 2.3, 0]))])
        t.at("so it can never be negative", Create(c), rt=1.6)
        p = ax.c2p(0, 0.9)
        t.at("never makes a moment smaller", FadeIn(tex(r"m\,d^2 \geq 0", size=60, color=VEC).move_to([4.9, 1.4, 0])))
        t.at("the center of mass is the place", FadeIn(Dot(p, radius=0.16, color=C2)), FadeIn(txt("center of mass: smallest", 32, C2).move_to([3.9, -1.3, 0])))

    def tower(self):
        x = -3.6
        body = Rectangle(width=2.0, height=3.9, color=GOLD_, fill_color=GOLD_, fill_opacity=0.35, stroke_width=4).move_to([x, -0.1, 0])
        ring = Rectangle(width=1.3, height=0.2, color=GREY_B, fill_color=GREY_B, fill_opacity=1).move_to([x, -2.15, 0])
        R, T_, C = np.array([x, -2.15, 0]), np.array([x, 1.85, 0]), np.array([x, -0.7, 0])
        return VGroup(body, ring), R, T_, C

    def p_shift_10(self, t):
        g, R, T_, C = self.tower()
        self.show([FadeIn(g)])
        t.at("the inertia about the ring", FadeIn(Dot(R, radius=0.15, color=C3)), FadeIn(txt("ring: known", 34, C3).next_to(R, RIGHT, buff=1.4)))
        t.at("you want it about the top", FadeIn(Dot(T_, radius=0.15, color=VEC)), FadeIn(txt("top: wanted", 34, VEC).next_to(T_, RIGHT, buff=1.3)))
        ar = arrow2(R + [-1.45, 0, 0], T_ + [-1.45, 0, 0], WHITE)
        t.at("The distance is three metres", GrowArrow(ar), FadeIn(txt("3 m", 36).next_to(ar, LEFT, buff=0.15)))
        t.at("Can you simply add", FadeIn(tex(r"I_{\text{top}} = I_{\text{ring}} + m\,3^2\ ?", size=62).move_to([3.3, -0.1, 0])))

    def p_shift_11(self, t):
        g, R, T_, C = self.tower()
        f = tex(r"I_{\text{top}} = I_{\text{ring}} + m\,3^2", size=56).move_to([3.4, 2.1, 0])
        self.show([FadeIn(g), FadeIn(Dot(R, radius=0.15, color=C3)), FadeIn(Dot(T_, radius=0.15, color=VEC)), FadeIn(f)], rt=0.5)
        t.do(Create(strike(f)), rt=0.5)
        t.at("The rule starts at", FadeIn(self.cm(C, 0.2)), FadeIn(txt("center of mass", TX).next_to(C, RIGHT, buff=1.2)))
        a1 = arrow2(R + [-1.45, 0, 0], [R[0] - 1.45, C[1], 0], C1)
        a2 = arrow2([R[0] - 1.45, C[1], 0], T_ + [-1.45, 0, 0], C2)
        t.at("From the ring to the center", GrowArrow(a1), FadeIn(tex(r"-\,m\,a^2", size=60, color=C1).move_to([3.4, 0.4, 0])))
        t.at("Then from the center of mass", GrowArrow(a2), FadeIn(tex(r"+\,m\,b^2", size=60, color=C2).move_to([3.4, -1.7, 0])))

    def p_shift_12(self, t):
        self.show([FadeIn(self.shiftf(1.2, 80))])
        t.at("Every shift starts or ends", FadeIn(txt("always from or to the center of mass", 40, VEC).move_to([0, -0.9, 0])))

    # ============================================================ 5 build
    def p_build_1(self, t):
        g, ar = self.flow((("electronics", "boxes"), ("reaction", "wheels"), ("star trackers,", "tanks")), y=1.0, colors=[GREY_B] * 3, w=3.4, size=34)
        self.show([], rt=0.3)
        t.at("Electronics boxes", LaggedStart(*[FadeIn(m) for m in g], lag_ratio=0.8), rt=2.6)
        t.at("We take only two", FadeIn(txt("here: two parts, the same method", 40, VEC).move_to([0, -1.5, 0])))

    def table(self, S=None):
        a = VGroup(txt("bus", 38, GOLD_, weight="BOLD"), txt("100 kg", 38), tex(r"40 \;\; 30 \;\; 35", size=50)).arrange(DOWN, buff=0.35).move_to([1.6, 0.0, 0])
        b = VGroup(txt("panel", 38, "#6f9be8", weight="BOLD"), txt("20 kg", 38), tex(r"1.6 \;\; 0.2 \;\; 1.8", size=50)).arrange(DOWN, buff=0.35).move_to([5.0, 0.0, 0])
        self.level(a, b)
        return a, b

    def p_build_2(self, t):
        S = self.sat((-5.0, -0.2), 1.25)
        a, b = self.table()
        self.show([FadeIn(S.bus())])
        t.at("one hundred kilograms", FadeIn(a[:2]))
        t.at("forty, thirty and thirty five", FadeIn(a[2]), FadeIn(txt("moments in kg m²", 34, GREY_B).move_to([3.4, -1.7, 0])))
        t.at("Part two is our solar panel", FadeIn(S.panel()), FadeIn(S.boom()), FadeIn(b[:2]))
        t.at("one point six, zero point two", FadeIn(b[2]))
        t.at("All axes are parallel", FadeIn(txt("all axes parallel", 34, GREY_B).move_to([3.4, -2.3, 0])))

    def p_build_3(self, t):
        f = tex("40", "+", "124", "= 164", size=100).move_to([0, 0.8, 0])
        self.show([], rt=0.3)
        t.at("Forty for the bus", FadeIn(f[0]))
        t.at("one hundred and twenty four", FadeIn(f[1:]))
        t.at("Why would that be wrong", Create(strike(f)), FadeIn(txt("why not?", 48, VEC).move_to([0, -1.3, 0])))

    def p_build_4(self, t):
        S = self.sat((-3.0, -0.2), 1.6)
        old, new = S.cross(0, 0, GREY_B, 0.2), S.cross(.4, .1, VEC, 0.22)
        self.show([FadeIn(S.bus()), FadeIn(old)])
        t.at("has moved", FadeIn(S.boom()), FadeIn(S.panel()), FadeIn(new))
        t.at("It turns about the common", FadeIn(txt("common center of mass", 38, VEC).move_to([3.2, -1.2, 0])))
        t.at("Find the new balance point", FadeIn(txt("step 1: the balance point", 38).move_to([3.2, -2.1, 0])))

    def p_build_5(self, t):
        f = tex(r"\mathbf r_{cm} = \frac{\sum m_k\,\mathbf r_k}{\sum m_k}", size=64).move_to([-3.6, 1.2, 0])
        self.show([FadeIn(f)])
        S = self.sat((-4.8, -1.8), 1.0)
        t.at("The bus sits at zero", FadeIn(S.all()))
        t.at("that is one sixth", FadeIn(tex(r"\frac{20}{120} = \frac16", size=64).move_to([3.4, 1.6, 0])))
        t.at("one sixth of the way", FadeIn(Line(S.at(0, 0), S.at(*S.pan), color=VEC, stroke_width=5)), FadeIn(S.cross(.4, .1, VEC, 0.16)))
        t.at("zero point four metres along", FadeIn(tex(r"\tfrac16 \times 2.4 = 0.4\ \mathrm m", size=60, color=C2).move_to([3.4, 0.0, 0])))
        t.at("zero point one along", FadeIn(tex(r"\tfrac16 \times 0.6 = 0.1\ \mathrm m", size=60, color=C3).move_to([3.4, -1.2, 0])))

    def p_build_6(self, t):
        S = self.sat((-3.4, -0.3), 1.7, (0.4, 0.1))
        c = S.at(.4, .1)
        self.show([FadeIn(S.all()), FadeIn(S.cross(.4, .1, VEC, 0.2))])
        t.at("two metres along axis two", GrowArrow(arrow2(c, S.at(*S.pan), VEC, 9, 0.28)), FadeIn(txt("panel:  (2.0,  0.5) m", 36, VEC).move_to([3.9, -0.6, 0])))
        t.at("don't forget the bus", Indicate(S.bus(), color=C1, scale_factor=1.03))
        t.at("minus zero point four", GrowArrow(arrow2(c, S.at(0, 0), C1, 8, 0.2)), FadeIn(txt("bus:  (-0.4,  -0.1) m", 36, C1).move_to([3.9, -1.6, 0])))

    def p_build_7(self, t):
        S = self.sat((-4.8, 0.3), 1.05, (0.4, 0.1))
        c = S.at(.4, .1)
        self.show([FadeIn(S.all()), FadeIn(S.cross(.4, .1, VEC, 0.16)), FadeIn(txt("about axis 1", 36, C1).move_to([3.3, 2.3, 0]))])
        t.at("Two squared plus one half", GrowArrow(arrow2(c, S.at(*S.pan), VEC, 8, 0.24)), FadeIn(tex(r"2^2 + 0.5^2 = 4.25", size=56, color=VEC).move_to([3.3, 1.3, 0])))
        t.at("is eighty five", FadeIn(tex(r"20 \times 4.25 = 85", size=60, color=VEC).move_to([3.3, 0.4, 0])))
        t.at("Zero point four squared plus", GrowArrow(arrow2(c, S.at(0, 0), C1, 7, 0.16)), FadeIn(tex(r"0.4^2 + 0.1^2 = 0.17", size=56, color=C1).move_to([3.3, -0.9, 0])))
        t.at("kilograms is seventeen", FadeIn(tex(r"100 \times 0.17 = 17", size=60, color=C1).move_to([3.3, -1.8, 0])))

    def stack(self, vals, x=-4.0, y0=-2.3, k=4.6 / 143.6, w=1.3):
        g, y = VGroup(), y0
        for v_, c in vals:
            b = Rectangle(width=w, height=k * v_, color=c, fill_color=c, fill_opacity=0.85, stroke_width=2).move_to([x, y, 0], aligned_edge=DOWN)
            y += k * v_
            g.add(b)
        return g

    def p_build_8(self, t):
        cols = [GOLD_, C1, "#6f9be8", VEC]
        vals = [40, 17, 1.6, 85]
        g = self.stack(list(zip(vals, cols)))
        r = column(*[txt(s, 36, c) for s, c in zip(("bus itself: 40", "bus, shift: 17", "panel itself: 1.6", "panel, shift: 85"), cols)], buff=0.35).move_to([1.2, 0.4, 0])
        self.show([], rt=0.3)
        for k, w in enumerate(("Forty from the bus", "seventeen from its shift", "One point six from", "eighty five from its shift")):
            t.at(w, FadeIn(g[k]), FadeIn(r[k]), rt=0.6)
        t.at("Together, that's one hundred", FadeIn(tex(r"I_{11} = 143.6", size=76).move_to([1.4, -1.9, 0])))

    def p_build_9(self, t):
        a = VGroup(self.stack([(100, GOLD_), (20, "#6f9be8")], -4.4, -1.9, 3.9 / 120, 1.5), txt("mass", 36).move_to([-4.4, -2.4, 0]))
        b = VGroup(self.stack([(57, GOLD_), (86.6, "#6f9be8")], -1.4, -1.9, 3.9 / 143.6, 1.5), txt("moment", 36).move_to([-1.4, -2.4, 0]))
        assert 40 + 17 == 57 and np.isclose(1.6 + 85, 86.6)
        self.show([FadeIn(a), FadeIn(txt("bus", TX, GOLD_).move_to([-5.9, -0.4, 0])), FadeIn(txt("panel", TX, "#6f9be8").move_to([-6.0, 1.65, 0]))])
        t.at("one sixth of the mass", FadeIn(txt("panel: 1/6 of the mass", 36, "#6f9be8").move_to([3.4, 1.0, 0])))
        t.at("sixty percent of this moment", FadeIn(b), FadeIn(txt("60 % of the moment", 36, "#6f9be8").move_to([3.4, 0.1, 0])))
        t.at("distance squared at work", FadeIn(txt("distance squared", 38, VEC).move_to([3.4, -1.1, 0])))

    def p_build_10(self, t):
        m = self.mat(I_S, (-2.9, 0.6, 0), 52, 1, unit_=None)
        off = VGroup(m.g.e[1][2], m.g.e[2][1])
        z = VGroup(*[m.g.e[i][j] for i in range(3) for j in range(3) if i != j and {i, j} != {1, 2}])
        self.show([FadeIn(m[0]), FadeIn(m.g.br), FadeIn(z)])
        t.at("one hundred and forty three point six", *[FadeIn(m.g.e[i][i].set_color(C2)) for i in range(3)])
        t.at("In row two, column three", FadeIn(off.set_color(VEC)))
        S = self.sat((2.3, -0.2), 1.0, (0.4, 0.1))
        t.at("The minus twenty four comes from", FadeIn(S.all()), FadeIn(S.cross(.4, .1, VEC, 0.15)))
        c = S.at(.4, .1)
        p = S.at(*S.pan)
        t.at("to the side and up at", FadeIn(Line(c, [p[0], c[1], 0], color=C2, stroke_width=8)), FadeIn(Line([p[0], c[1], 0], p, color=C3, stroke_width=8)),
             FadeIn(txt("to the side and up", 34, VEC).move_to([3.4, -1.9, 0])))

    def p_build_11(self, t):
        S = self.sat((-4.4, 0.2), 1.25, (0.4, 0.1))
        rng = np.random.default_rng(3)
        pts = [S.at(*p) for p in np.stack([rng.uniform(-.8, .8, 90), rng.uniform(-.7, .7, 90)], 1)] + [S.at(2.4 + x, .6) for x in np.linspace(-.47, .47, 14)]
        dots = VGroup(*[Dot(p, radius=0.045, color=GREY_A) for p in pts])
        al = S.all()
        self.show([FadeIn(al)])
        t.at("many small points of mass", FadeIn(dots), al.animate.set_opacity(0.12))
        t.at("added them up with the definition", FadeIn(self.sumf(1.4, 46, 3.6)))
        t.at("It gives the same matrix", FadeIn(self.mat(I_S, (3.6, -0.6, 0), 44, 1, unit_=None)))
        t.at("The grader in this lesson", FadeIn(txt("the grader does the same", 34, VEC).move_to([3.6, -2.2, 0])))

    def p_build_12(self, t):
        S = self.sat((-3.0, -0.2), 1.6)
        p = S.panel().rotate(0.6)
        self.show([FadeIn(S.bus()), FadeIn(S.boom()), FadeIn(p), FadeIn(screen_axes(S.at(0, 0), 1.2, ("", "", ""), (C2, C3, C1), out=False))])
        c = S.at(*S.pan)
        t.at("mounted at an angle", FadeIn(VGroup(arrow2(c, flat(c, 1.2, 0.6), C2), arrow2(c, flat(c, 1.2, 0.6 + PI / 2), C3))))
        t.at("Can you add it as before", FadeIn(tex(r"I_{\text{bus}} + I_{\text{panel}}\ ?", size=66, color=VEC).move_to([3.3, -1.9, 0])))

    def p_build_13(self, t):
        g, ar = self.flow((("panel axes",), ("bus axes",), ("shift", "and add")), y=0.6, colors=["#6f9be8", GOLD_, VEC], w=3.2, size=38)
        self.show([FadeIn(g[0])])
        t.at("you have to express", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("that is the next step", FadeIn(txt("next: how?", 40).move_to([-2.2, -1.5, 0])), GrowArrow(ar[1]), FadeIn(g[2]))

    def p_build_14(self, t):
        g, ar = self.flow((("same axes",), ("common", "center of mass"), ("shift each", "part, add")), y=0.4, colors=[C1, VEC, C2], w=3.6, size=34)
        self.show([FadeIn(g[0])])
        t.at("Then find the common", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("Then shift every part", GrowArrow(ar[1]), FadeIn(g[2]))

    # ============================================================ 6 frame
    def p_frame_1(self, t):
        a = tex(r"\mathbf r_B = A_{BN}\,\mathbf r_N", size=84).move_to([0, 1.4, 0])
        self.show([FadeIn(txt("an arrow", 38, GREY_B).move_to([-5.2, 1.4, 0])), FadeIn(a)])
        t.at("Now we have a matrix", FadeIn(txt("a matrix", 38, GREY_B).move_to([-5.2, -0.8, 0])), FadeIn(tex(r"I_B =\ ?", size=96, color=VEC).move_to([0, -0.8, 0])))

    def chain(self, y=0.6):
        """omega_B -> N -> I_N -> H_N -> B."""
        X = [-4.3, 0, 4.3]
        names = [r"A_{BN}^T", r"I_N", r"A_{BN}"]
        bx = VGroup(*[VGroup(RoundedRectangle(width=1.9, height=1.5, corner_radius=0.2, color=c, stroke_width=6), tex(n, size=64, color=c)).arrange(ORIGIN).move_to([x, y, 0])
                      for x, n, c in zip(X, names, (C3, WHITE, C3))])
        lab = [(OM + "_B", VEC), (OM + "_N", VEC), (r"\mathbf H_N", HC), (r"\mathbf H_B", HC)]
        xs = [(-6.5, -5.35), (-3.2, -1.05), (1.05, 3.25), (5.35, 6.5)]
        ar = VGroup(*[VGroup(arrow2([a, y, 0], [b, y, 0], c), tex(s, size=52, color=c).move_to([(a + b) / 2, y + (0.55 if k in (1, 2) else 1.15), 0])) for k, ((a, b), (s, c)) in enumerate(zip(xs, lab))])
        return bx, ar

    def p_frame_2(self, t):
        bx, ar = self.chain(0.4)
        g = VGroup(bx[1], ar[1], ar[2])
        self.show([FadeIn(bx[1])])
        t.at("It takes omega", FadeIn(ar[1]))
        t.at("and gives back H", FadeIn(ar[2]))
        t.at("both of these are arrows", Indicate(VGroup(ar[1][1], ar[2][1]), color=WHITE))
        t.at("ask the old frame", Indicate(bx[1], color=VEC), FadeIn(txt("let N do the work", 40, VEC).move_to([0, -1.6, 0])))
        del g

    def p_frame_3(self, t):
        bx, ar = self.chain(0.4)
        self.show([FadeIn(bx[1])])
        t.at("you have an omega in the frame", FadeIn(ar[0]))
        t.at("You take omega from B to N", FadeIn(bx[0]), FadeIn(ar[1]), FadeIn(txt("into N", 36, C3).move_to([-4.3, -1.0, 0])))
        t.at("Then the machine does its work", FadeIn(ar[2]), Indicate(bx[1], color=VEC))
        t.at("you translate the answer back", FadeIn(bx[2]), FadeIn(ar[3]), FadeIn(txt("back to B", 36, C3).move_to([4.3, -1.0, 0])))

    def tensor(self, y=0.0, size=110):
        f = tex(r"I_B", "=", r"A_{BN}", r"\,I_N\,", r"A_{BN}^T", size=size).move_to([0, y, 0])
        f[2].set_color(C3), f[4].set_color(C3)
        return f

    def p_frame_4(self, t):
        f = self.tensor(1.0)
        self.show([FadeIn(txt("read from right to left", 36, GREY_B).move_to([0, 2.5, 0]))])
        t.at("First A B N transposed", FadeIn(f[4]))
        t.at("then the inertia in N", FadeIn(f[3]))
        t.at("then A B N", FadeIn(f[2]), nth=1)
        t.at("Together, they are", FadeIn(f[:2]))
        t.at("on the way in", FadeIn(txt("way in", 38, C3).next_to(f[4], DOWN, buff=0.5)))
        t.at("on the way out", FadeIn(txt("way out", 38, C3).next_to(f[2], DOWN, buff=0.5)))

    def turned(self, o=(-4.6, -0.4, 0), L=1.9):
        o = np.array(o, float)
        g = VGroup(arrow2(o, o + L * RIGHT, GREYN), arrow2(o, o + L * UP, GREYN), tex(r"\mathbf n_2", size=MS, color=GREYN).next_to(o + L * RIGHT, DOWN, buff=0.12), tex(r"\mathbf n_3", size=MS, color=GREYN).next_to(o + L * UP, RIGHT, buff=0.12))
        a = 30 * D
        b = VGroup(arrow2(o, flat(o, L, a), C2), arrow2(o, flat(o, L, a + PI / 2), C3), tex(BLAB[1], size=MS, color=C2).move_to(flat(o, L + .4, a)), tex(BLAB[2], size=MS, color=C3).move_to(flat(o, L + .4, a + PI / 2)))
        return o, g, b

    def p_frame_5(self, t):
        o, g, b = self.turned()
        m = self.mat(I_N, (3.1, 0.4, 0), 60, 0, r"I_N =", None)
        self.show([FadeIn(g), FadeIn(m)])
        t.at("turned by thirty degrees", FadeIn(b), FadeIn(txt("30° about axis 1", 36, VEC).move_to([-3.9, -1.9, 0])))

    def p_frame_6(self, t):
        a = self.mat(I_N, (-3.6, 0.6, 0), 52, 0, r"I_N =", None)
        m = self.mat(I_B, (3.0, 0.6, 0), 50, 2, r"I_B =", None)
        self.show([FadeIn(a), FadeIn(m[0]), FadeIn(m.g.br)])
        t.at("so the ten stays", *[FadeIn(m.g.e[i][j]) for i, j in ((0, 0), (0, 1), (0, 2), (1, 0), (2, 0))])
        t.at("Twenty becomes twenty two", FadeIn(m.g.e[1][1].set_color(C2)))
        t.at("thirty becomes twenty seven", FadeIn(m.g.e[2][2].set_color(C3)))
        t.at("beside the diagonal", FadeIn(m.g.e[1][2].set_color(VEC)), FadeIn(m.g.e[2][1].set_color(VEC)))
        t.at("Only our axes have", FadeIn(txt("same body, other axes", 40).move_to([0, -1.9, 0])))

    def p_frame_7(self, t):
        a, m = self.mat(I_N, (-3.6, 0.7, 0), 52, 0, r"I_N =", None), self.mat(I_B, (3.0, 0.7, 0), 50, 2, r"I_B =", None)
        self.show([FadeIn(a), FadeIn(m)], rt=0.6)
        t.do(FadeIn(txt("a quick check?", 44, VEC).move_to([0, -1.8, 0])))

    def p_frame_8(self, t):
        a, m = self.mat(I_N, (-3.6, 1.2, 0), 52, 0, r"I_N =", None), self.mat(I_B, (3.0, 1.2, 0), 50, 2, r"I_B =", None)
        self.show([FadeIn(a), FadeIn(m), *[x.g.e[i][i].animate.set_color(C2) for x in () for i in range(3)]], rt=0.5)
        for x in (a, m):
            t.do(*[x.g.e[i][i].animate.set_color(C2) for i in range(3)], rt=0.3)
        t.at("makes sixty", FadeIn(tex("10 + 20 + 30 = 60", size=54, color=C2).move_to([-3.6, -0.7, 0])))
        t.at("makes sixty again", FadeIn(tex("10 + 22.5 + 27.5 = 60", size=54, color=C2).move_to([3.2, -0.7, 0])))
        t.at("This sum is called the trace", FadeIn(txt("trace: the same in every frame", 40, VEC).move_to([0, -2.1, 0])))

    def p_frame_9(self, t):
        X = A30 @ I_N
        f = tex(r"A_{BN}\,I_N", "=", size=60).move_to([-4.0, 0.7, 0])
        g = Grid(np.round(X, 1), size=54, d=1).next_to(f, RIGHT, buff=0.3)
        t.go("to write the attitude matrix")
        self.show([FadeIn(f), FadeIn(g)])
        t.at("isn't even symmetric", FadeIn(txt("not symmetric", 40, C1).move_to([0, 2.5, 0])))
        t.at("would be fifteen", g.e[1][2].animate.set_color(C1), Create(SurroundingRectangle(g.e[1][2], color=C1, stroke_width=5)))
        t.at("would be minus ten", g.e[2][1].animate.set_color(C1), Create(SurroundingRectangle(g.e[2][1], color=C1, stroke_width=5)))
        t.at("look for a missing translation", FadeIn(txt("a translation is missing", 38, VEC).move_to([0, -1.9, 0])))

    def p_frame_10(self, t):
        self.show([FadeIn(self.tensor(0.9, 120))])
        t.at("The sum of the diagonal", FadeIn(txt("the sum of the diagonal stays the same", 38, C2).move_to([0, -1.2, 0])))

    # ============================================================ 7 axes
    def p_axes_1(self, t):
        a, m = self.mat(I_N, (-4.0, 0.9, 0), 50, 0, "", None), self.mat(I_B, (3.6, 0.9, 0), 48, 1, "", None)
        ar = arrow2([-1.8, 1.3, 0], [0.9, 1.3, 0], C1)
        self.show([FadeIn(a), FadeIn(txt("clean", 38, C2).move_to([-4.0, 2.5, 0]))])
        t.at("we made it messy", GrowArrow(ar), FadeIn(m), FadeIn(txt("messy", 38, C1).move_to([3.6, 2.5, 0])))
        t.at("can you turn the frame", GrowArrow(arrow2([0.9, 0.4, 0], [-1.8, 0.4, 0], VEC)), FadeIn(txt("back?", 44, VEC).move_to([-0.45, -0.3, 0])))

    def search(self, a0):
        """omega (unit length) and H in the plane of axes 2 and 3, over the satellite. The length of H is scaled."""
        a = ValueTracker(a0)
        S = self.sat((-3.6, -0.3), 1.1, (0.4, 0.1))
        c = S.at(.4, .1)
        sat = S.all().set_opacity(0.4)
        ax = VGroup(arrow2(c, c + 3.0 * RIGHT, C2, 4), arrow2(c, c + 2.6 * UP, C3, 4), tex("2", size=MS, color=C2).move_to(c + [3.2, -.25, 0]), tex("3", size=MS, color=C3).move_to(c + [0.3, 2.6, 0]))

        def make():
            x = a.get_value()
            h = I_S[1:, 1:] @ [np.cos(x * D), np.sin(x * D)]
            return VGroup(arrow2(c, flat(c, 1.3 + 1.3 * np.linalg.norm(h) / 140, Hdir(x) * D), HC, 13, 0.32), arrow2(c, flat(c, 1.75, x * D), VEC, 9, 0.28))
        return a, c, VGroup(sat, ax), always_redraw(make)

    def ang(self, a, y=1.6):
        """Read-outs of both angles."""
        def make():
            x = a.get_value()
            return VGroup(txt(f"rate: {x:.0f}°" if abs(x - TILT) > .3 and abs(x - TILT - 90) > .3 else f"rate: {x:.1f}°", 40, VEC).move_to([RX + 0.2, y, 0]),
                          txt(f"momentum: {Hdir(x):.0f}°".replace("-", "\u2212") if abs(x - TILT) > .3 and abs(x - TILT - 90) > .3 else f"momentum: {Hdir(x):.1f}°", 40, HC).move_to([RX + 0.2, y - 0.8, 0]))
        return always_redraw(make)

    def p_axes_2(self, t):
        a, c, g, ar = self.search(0)
        n = self.ang(a)
        self.stop(ar, n)
        self.show([FadeIn(g)])
        t.at("We put omega into the plane", FadeIn(ar[1]))
        t.at("we watch where H goes", FadeIn(ar[0]))
        t.at("It points thirty four degrees", FadeIn(n))

    def p_axes_3(self, t):
        a, c, g, ar = self.search(0)
        n = self.ang(a)
        self.show([FadeIn(g), FadeIn(ar), FadeIn(n)], rt=0.4)
        self.add(ar, n)
        t.do(a.animate(rate_func=linear).set_value(45), rt=5.0)
        t.at("it must have passed it", FadeIn(txt("H has passed the rate", 38).move_to([RX + 0.2, -0.8, 0])))
        self.stop(ar, n)

    def p_axes_4(self, t):
        a, c, g, ar = self.search(45)
        n = self.ang(a)
        self.show([FadeIn(g), FadeIn(ar), FadeIn(n)], rt=0.4)
        self.add(ar, n)
        t.do(a.animate.set_value(TILT), rt=2.0)
        self.stop(ar, n)
        t.at("both arrows lie exactly", FadeIn(DashedLine(flat(c, -2.2, TILT * D), flat(c, 3.6, TILT * D), color=WHITE, stroke_width=5)))
        t.at("Nothing leans", FadeIn(txt("one line: nothing leans", 38).move_to([RX + 0.2, -0.8, 0])))

    def p_axes_5(self, t):
        a, c, g, ar = self.search(TILT)
        self.stop(ar)
        self.show([FadeIn(g), FadeIn(ar), FadeIn(txt("principal axis", 44, VEC, weight="BOLD").move_to([RX + .2, 2.1, 0]))])
        f = tex(HV, "=", r"30.6", r"\,", OM, size=76).move_to([RX + .2, 0.9, 0])
        f[0].set_color(HC), f[4].set_color(VEC)
        t.at("is just one number", FadeIn(f))
        t.at("the principal moment of inertia", FadeIn(txt("principal moment", 40, C2).move_to([RX + .2, -0.2, 0])), f[2].animate.set_color(C2))
        t.at("almost along the boom", Indicate(g[0][0], color=VEC), FadeIn(txt("mass close to the axis", 36).move_to([RX + .2, -1.4, 0])))

    def p_axes_6(self, t):
        a, c, g, ar = self.search(TILT)
        self.show([FadeIn(g), FadeIn(ar)], rt=0.4)
        self.add(ar)
        t.do(a.animate(rate_func=linear).set_value(TILT + 90), rt=2.8)
        self.stop(ar)
        r = column(*[VGroup(txt(s, 38), txt(v, 44, C2)).arrange(RIGHT, buff=0.5) for s, v in (("at 13.2°", "30.6"), ("at 103.2°", "138.4"), ("axis 1", "143.6"))], buff=0.6).move_to([RX + .2, 0.3, 0])
        t.do(FadeIn(r[0]), rt=0.5)
        t.at("exactly ninety degrees further", FadeIn(DashedLine(flat(c, -2.0, TILT * D), flat(c, 3.2, TILT * D), color=WHITE, stroke_width=4)), Create(RightAngle(Line(c, flat(c, 1, TILT * D)), Line(c, flat(c, 1, (TILT + 90) * D)), length=0.35, color=WHITE, stroke_width=5)))
        t.at("one hundred and thirty eight", FadeIn(r[1]))
        t.at("And the third principal axis", FadeIn(r[2]))

    def p_axes_7(self, t):
        v = View(30, 22).at((-3.6, -0.4), 1.6)
        R = A_ax([1, 2, 1], 0.5)
        P = lambda: R  # noqa: E731
        ax = frame3(v, lambda: 1.35 * R, ["1", "2", "3"], [WHITE] * 3, live=False)
        o, out, dots, p = self.blob_pic((-3.6, -0.4, 0), 0.75)
        self.show([FadeIn(out)])
        t.at("three such axes", FadeIn(ax))
        t.at("a satellite, for a chair", FadeIn(txt("satellite, chair, potato", 38).move_to([RX, 1.9, 0])))
        g = Grid([["I_1", "0", "0"], ["0", "I_2", "0"], ["0", "0", "I_3"]], size=66).move_to([RX, -0.3, 0])
        for i in range(3):
            g.e[i][i].set_color(C2)
        t.at("the matrix is clean", FadeIn(g))
        del P

    def p_axes_8(self, t):
        f = tex("I", r"\,\mathbf e", "=", "J", r"\,\mathbf e", size=110).move_to([0, 1.5, 0])
        f[1].set_color(VEC), f[4].set_color(VEC), f[3].set_color(C2)
        self.show([FadeIn(f)])
        t.at("are called eigenvectors", FadeIn(txt("eigenvector = principal axis", 38, VEC).move_to([0, 0.1, 0])))
        t.at("are called eigenvalues", FadeIn(txt("eigenvalue = principal moment", 38, C2).move_to([0, -0.8, 0])))
        t.at("does not turn", Indicate(f, color=WHITE, scale_factor=1.06))
        t.at("For one two by two block", FadeIn(txt("2 × 2 block: derivation D2", 38, GREY_B).move_to([0, -2.1, 0])))

    def p_axes_9(self, t):
        a = ValueTracker(0)
        v = View(18, 18).at((-3.6, -0.4), 1.5)
        th = ValueTracker(0)
        drum = Solid(v, lambda: R3(a.get_value()) @ R1(th.get_value()) @ R3(-a.get_value() * (1 if th.get_value() > 0 else 0)) if False else R3(a.get_value()) @ R1(th.get_value()),
                     cylinder_faces(2, 0.75, 0.75, -0.4, 0.4, ["#c9a24a", "#c9a24a", "#2f5fb3", "#2f5fb3"], 20))
        self.show([FadeIn(drum)])
        self.add(drum)
        t.at("A spacecraft that spins about", a.animate(rate_func=linear).set_value(6 * PI), FadeIn(txt("on the axis: steady", 38, C2).move_to([RX, 1.2, 0])), rt=5.0)
        self.stop(drum)
        w = ValueTracker(0)
        drum2 = Solid(v, lambda: R1(0.22) @ R3(w.get_value()), cylinder_faces(2, 0.75, 0.75, -0.4, 0.4, ["#c9a24a", "#c9a24a", "#2f5fb3", "#2f5fb3"], 20))
        t.at("starts to wobble", FadeOut(drum), FadeIn(drum2), FadeIn(txt("a little off: wobble", 38, C1).move_to([RX, 0.2, 0])), rt=0.4)
        self.add(drum2)
        t.do(w.animate(rate_func=linear).set_value(6 * PI), rt=4.0)
        t.at("balanced before launch", FadeIn(txt("small balance weights", 38, VEC).move_to([RX, -0.9, 0])))
        self.stop(drum2)

    def p_axes_10(self, t):
        r = VGroup()
        for i, (n, s, c) in enumerate((("I_1", "minor axis", C2), ("I_2", "intermediate axis", GREY_B), ("I_3", "major axis", VEC))):
            r.add(VGroup(Rectangle(width=1.0 + 1.1 * i, height=0.7, color=c, fill_color=c, fill_opacity=0.8, stroke_width=2).move_to([-4.6, 1.8 - 1.25 * i, 0], aligned_edge=LEFT),
                         tex(n, size=56, color=c).move_to([-5.3, 1.8 - 1.25 * i, 0]), txt(s, 38, c).move_to([0.2, 1.8 - 1.25 * i, 0], aligned_edge=LEFT)))
        self.show([FadeIn(r[0][1]), FadeIn(r[1][1]), FadeIn(r[2][1])], rt=0.6)
        t.at("The smallest one is number one", FadeIn(r[0][0]), FadeIn(r[0][2]))
        t.at("The largest one is number three", FadeIn(r[2][0]), FadeIn(r[2][2]))
        t.at("The one between them", FadeIn(r[1][0]), FadeIn(r[1][2]))
        a, b, p, v = self.expl((-1.6, -2.4), 1.0, wires=False)
        self.stop(p)
        t.at("For the long pencil", FadeIn(p), FadeIn(txt("long axis = minor axis", 34, C2).move_to([3.4, -2.4, 0])))

    def p_axes_11(self, t):
        v = View(30, 22).at((-3.4, -0.5), 1.8)
        ax = frame3(v, lambda: 1.2 * np.eye(3), ["1", "2", "3"], [WHITE] * 3, live=False)
        self.show([FadeIn(ax)])
        t.at("Only when a body turns", FadeIn(VGroup(Vec3(v, lambda: [0, 0, 1.5], HC, None, sw=16, tip=0.36, live=False), Vec3(v, lambda: [0, 0, 1.0], VEC, None, sw=9, live=False))))
        f = tex(HV, r"\parallel", OM, size=110).move_to([RX, 0.4, 0])
        f[0].set_color(HC), f[2].set_color(VEC)
        t.at("momentum and rate point", FadeIn(f))

    # ============================================================ 8 traps
    def p_traps_1(self, t):
        c = self.card((Text("w, V = np.linalg.eigh(I)", font_size=40, font="DejaVu Sans Mono"),), [0, 1.0, 0], 8)
        self.show([], rt=0.3)
        t.at("with one line of Python", FadeIn(c))
        t.at("has a few surprises", FadeIn(txt("three surprises", 44, VEC).move_to([0, -1.2, 0])))

    def p_traps_2(self, t):
        g = Grid([[r"\cdot"] * 3 for _ in range(3)], size=70, dx=0.95, dy=0.8).move_to([-3.4, 0.4, 0])
        h = Grid([[r"\cdot"] * 3 for _ in range(3)], size=70, dx=0.95, dy=0.8).move_to([3.4, 0.4, 0])
        cb = VGroup(*[SurroundingRectangle(g.col(j), color=AXES[j], stroke_width=6, buff=0.16) for j in range(3)])
        rb = VGroup(*[SurroundingRectangle(h.row(i), color=AXES[i], stroke_width=6, buff=0.16) for i in range(3)])
        self.show([FadeIn(g), FadeIn(txt("computer", 38).move_to([-3.4, 2.4, 0]))])
        t.at("as the columns of a matrix", FadeIn(cb), FadeIn(txt("axes = columns", 38, VEC).move_to([-3.4, -1.7, 0])))
        t.at("But the attitude matrix", FadeIn(h), FadeIn(txt("attitude matrix", 38).move_to([3.4, 2.4, 0])))
        t.at("has the new axes in its rows", FadeIn(rb), FadeIn(txt("axes = rows", 38, VEC).move_to([3.4, -1.7, 0])))

    def triad(self, c, flip=False, s=1.35):
        v = View(30, 22).at(c, s)
        R = np.eye(3) * (np.array([1, 1, -1])[:, None] if flip else 1)
        return frame3(v, lambda: R, ["1", "2", "3"], [C1, C2, C3], live=False)

    def p_traps_3(self, t):
        o = np.array([-3.6, 0.2, 0])
        u = flat(ORIGIN, 2.2, 0.35)
        ln = DashedLine(o - 1.25 * u, o + 1.25 * u, color=GREY_B, stroke_width=5)
        self.show([FadeIn(ln), GrowArrow(arrow2(o, o + u, VEC, 11, 0.3))])
        t.at("the opposite direction is one", GrowArrow(arrow2(o, o - u, VEC, 11, 0.3)), FadeIn(txt("both are correct", 38).move_to([-3.6, -1.6, 0])))
        t.at("end up with a left-handed frame", FadeIn(self.triad((3.6, 0.2), True)), FadeIn(txt("left-handed", 38, C1).move_to([3.6, -1.9, 0])))
        t.at("exactly what happens", FadeIn(txt("our spacecraft", TX, GREY_B).move_to([3.6, 2.4, 0])))

    def p_traps_4(self, t):
        self.show([FadeIn(self.triad((-3.8, 0.1), s=1.2)), FadeIn(self.triad((3.4, 0.6), True, 1.2)), FadeIn(txt("right-handed", 36, C2).move_to([-3.6, 2.3, 0])), FadeIn(txt("left-handed", 36, C1).move_to([3.6, 2.3, 0]))])
        t.at("it is plus one", FadeIn(tex(r"\det = +1", size=66, color=C2).move_to([-3.6, -1.5, 0])))
        t.at("it is minus one", FadeIn(tex(r"\det = -1", size=66, color=C1).move_to([3.6, -1.5, 0])))
        t.at("in a mirror", Create(DashedLine([0, 2.0, 0], [0, -1.4, 0], color=GREY_B, stroke_width=5)))
        t.at("How do you repair it", FadeIn(txt("the repair: your exercise in the lesson", 36, VEC).move_to([0, -2.6, 0])))

    def p_traps_5(self, t):
        a = ValueTracker(0)
        v = View(25, 24).at((-3.4, -0.3), 1.7)
        cyl = Solid(v, lambda: np.eye(3), cylinder_faces(2, 0.55, 0.55, -0.75, 0.75, "#9aa7b5", 24), live=False)
        self.show([FadeIn(cyl)])
        t.at("Its long axis is", FadeIn(Vec3(v, lambda: [0, 0, 0.75], VEC, None, sw=10, live=False, base=lambda: np.array([0, 0, 0.75]))), FadeIn(txt("long axis: fixed", 38, VEC).move_to([RX, 1.6, 0])))
        ax = VGroup(*[Vec3(v, lambda k=k: 0.75 * np.array([np.cos(a.get_value() + k), np.sin(a.get_value() + k), 0]), c, None, sw=9, base=lambda k=k: 0.55 * np.array([np.cos(a.get_value() + k), np.sin(a.get_value() + k), 0])) for k, c in ((0, C1), (PI / 2, C2))])
        t.at("the other two", FadeIn(ax))
        self.add(ax)
        t.at("You can turn a cylinder", a.animate(rate_func=linear).set_value(1.2), rt=3.4)
        t.at("any two directions across", FadeIn(txt("the other two: any pair", 38).move_to([RX, 0.5, 0])), FadeIn(txt("at right angles", 38).move_to([RX, -0.2, 0])), a.animate(rate_func=linear).set_value(2.0), rt=2.4)
        self.stop(ax)

    def p_traps_6(self, t):
        m = Grid([["100", "0"], ["0", "101"]], size=80).move_to([-3.4, 0.6, 0])
        n = Grid([["100", "0.5"], ["0.5", "101"]], size=80).move_to([3.4, 0.6, 0])
        t.go("two of the moments are")
        self.show([FadeIn(m)])
        for q in (n.e[0][1], n.e[1][0]):
            q.set_color(C1)
        t.at("was wrong by one half", GrowArrow(arrow2([-1.0, 0.6, 0], [0.7, 0.6, 0], C1)), FadeIn(n))
        t.at("Does that matter", FadeIn(txt("does it matter?", 44, VEC).move_to([0, -1.6, 0])))

    def cross_pair(self, c, a, L=1.7):
        g = VGroup(*[DashedLine(flat(c, -L, k), flat(c, L, k), color=GREY_B, stroke_width=4) for k in (0, PI / 2)])
        h = VGroup(*[Line(flat(c, -L, k + a * D), flat(c, L, k + a * D), color=VEC, stroke_width=8) for k in (0, PI / 2)])
        return g, h

    def p_traps_7(self, t):
        a, b = np.array([-3.6, 0.1, 0]), np.array([3.6, 0.1, 0])
        g, h = self.cross_pair(a, 22.5)
        g2, h2 = self.cross_pair(b, 0.24)
        self.show([FadeIn(g), FadeIn(txt("100 and 101", 38).move_to([-3.6, 2.3, 0]))])
        t.at("They change by about", FadeIn(txt("moments: ± 0.2", TX, GREY_B).move_to([-3.6, -2.6, 0])))
        t.at("But the axes turn", FadeIn(h), FadeIn(txt("axes: 22.5°", 38, VEC).move_to([-3.6, -2.05, 0])))
        t.at("For our spacecraft", FadeIn(g2), FadeIn(txt("30.6 and 138.4", 38).move_to([3.6, 2.3, 0])))
        t.at("a quarter of a degree", FadeIn(h2), FadeIn(txt("axes: 0.2°", 38, VEC).move_to([3.6, -2.05, 0])))

    def p_traps_8(self, t):
        self.show([FadeIn(self.words(("moments close together:", "don't trust the axes"), [0, 1.2, 0], 44, 0.4, [WHITE, VEC]))])
        t.at("with ten digits", FadeIn(tex(r"\mathbf e_1 = (0.9238795325,\ -0.3826834324)", size=52, color=GREY_B).move_to([0, -0.7, 0])))
        assert np.isclose(np.cos(22.5 * D), .9238795325) and np.isclose(np.sin(22.5 * D), .3826834324)
        t.at("A small error in the mass", FadeIn(txt("small error, large turn", 38, C1).move_to([0, -2.0, 0])))

    def p_traps_9(self, t):
        r = column(txt("1   rows or columns?", 44), txt("2   right-handed? det = +1", 44), txt("3   two moments nearly equal?", 44), buff=0.7).move_to([0, 0, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([FadeIn(txt("three checks", 40, GREY_B).move_to([0, 2.5, 0]))], rt=0.6)
        self.lines(t, (("Rows or columns", r[0]), ("right-handed or left-handed", r[1]), ("whether two of the moments", r[2])))

    # ============================================================ 9 valid
    def p_valid_1(self, t):
        c = self.card((txt("principal moments", 36, GREY_B), tex(r"2 \qquad 3 \qquad 6", size=84)), [0, 0.9, 0], 7)
        self.show([], rt=0.3)
        t.at("Somebody sends you", FadeIn(c))
        t.at("All of them are positive", FadeIn(txt("all positive", 38, C2).move_to([0, -1.1, 0])))
        t.at("this satellite can't exist", FadeIn(txt("impossible", 48, C1, weight="BOLD").move_to([0, -2.1, 0])))

    def p_valid_2(self, t):
        self.show([FadeIn(tex(r"2 \qquad 3 \qquad 6", size=110).move_to([0, 0.8, 0]))], rt=0.6)
        t.at("without ever having seen", FadeIn(txt("how can we know that?", 48, VEC).move_to([0, -1.2, 0])))

    def eqs(self, y0=1.7, dy=1.15, size=64, x=0):
        g = VGroup()
        for i, (a, b) in enumerate(((2, 3), (3, 1), (1, 2))):
            f = tex(f"I_{i + 1} =", r"\sum m\,(", rf"\rho_{a}^2", "+", rf"\rho_{b}^2", ")", size=size)
            f[2].set_color(AXES[a - 1]), f[4].set_color(AXES[b - 1])
            g.add(f.move_to([x, y0 - i * dy, 0]))
        return g

    def p_valid_3(self, t):
        g = self.eqs()
        self.show([FadeIn(txt("mass × squared distance from the axis", 36, GREY_B).move_to([0, -2.3, 0]))])
        self.lines(t, (("For axis one", g[0]), ("For axis two", g[1]), ("for axis three", g[2])))

    def p_valid_4(self, t):
        g = self.eqs(2.3, 0.85, 50, -2.9)
        self.show([FadeIn(g[:2])], rt=0.6)
        s = tex("I_1 + I_2 =", r"\sum m\,(", r"\rho_1^2", "+", r"\rho_2^2", "+", r"2\,\rho_3^2", ")", size=60).move_to([0, -0.75, 0])
        s[2].set_color(C1), s[4].set_color(C2), s[6].set_color(C3)
        t.at("You get coordinate one", FadeIn(s))
        t.at("are exactly the third moment", FadeIn(g[2]), Create(SurroundingRectangle(VGroup(s[2], s[4]), color=VEC, stroke_width=5)))
        f = tex("I_1 + I_2", "=", "I_3", "+", r"2\sum m\,\rho_3^2", size=68).move_to([-0.6, -2.2, 0])
        f[2].set_color(VEC), f[4].set_color(C3)
        t.at("plus something extra", FadeIn(f))
        t.at("so it can't be negative", FadeIn(tex(r"\geq 0", size=60, color=C3).next_to(f, RIGHT, buff=0.5)))

    def tri(self, a, b, c, o, k=0.8, color=VEC):
        x = (a * a + c * c - b * b) / (2 * c)
        P = [np.array(o) + k * np.array(q) for q in ([0, 0, 0], [c, 0, 0], [x, np.sqrt(max(0, a * a - x * x)), 0])]
        return Polygon(*P, color=color, stroke_width=7)

    def p_valid_5(self, t):
        f = tex(r"I_3 \leq I_1 + I_2", size=84).move_to([0, 2.1, 0])
        self.show([FadeIn(f)])
        t.at("The same is true for each", FadeIn(tex(r"I_1 \leq I_2 + I_3 \qquad I_2 \leq I_3 + I_1", size=60, color=GREY_B).move_to([0, 1.0, 0])))
        t.at("called the triangle inequality", FadeIn(txt("triangle inequality", 42, VEC, weight="BOLD").move_to([3.2, -1.0, 0])))
        t.at("the sides of a triangle", FadeIn(self.tri(3, 4, 5, (-5.2, -2.6, 0), 0.9)))
        t.at("No side can be longer", FadeIn(txt("no side is too long", 36).move_to([3.2, -1.9, 0])))

    def p_valid_6(self, t):
        self.show([FadeIn(tex("2 + 3 = 5", size=80).move_to([-3.4, 1.3, 0]))])
        o = np.array([1.0, 0.6, 0])
        t.at("six is larger than five", FadeIn(tex(r"6 > 5", size=80, color=C1).move_to([-3.4, 0.0, 0])),
             FadeIn(VGroup(Line(o, o + 5.4 * RIGHT, color=C1, stroke_width=9), Line(o, o + 1.8 * flat(ORIGIN, 1, 0.3), color=VEC, stroke_width=9), Line(o + 5.4 * RIGHT, o + 5.4 * RIGHT + 2.7 * flat(ORIGIN, 1, PI - 0.25), color=VEC, stroke_width=9))))
        t.at("Maybe it was a typing error", FadeIn(txt("a typing error? wrong units?", 38, GREY_B).move_to([0, -1.5, 0])))
        t.at("you have to ask", FadeIn(txt("ask!", 48, VEC).move_to([0, -2.4, 0])))

    def p_valid_7(self, t):
        self.show([], rt=0.3)
        t.at("The largest moment is", FadeIn(self.bar(-3.4, -1.9, 143.6 / 42, C1, "largest", "143.6", 1.3, 38)))
        g = VGroup(self.stack([(30.6, C2), (138.4, C3)], 0.2, -1.9, 1 / 42, 1.3), txt("the other two", 38, VEC).move_to([0.2, -2.32, 0]), txt("169.0", 38).move_to([0.2, -1.9 + 169 / 42 + 0.32, 0]))
        t.at("The other two together", FadeIn(g))
        t.at("So the rule holds", FadeIn(txt("possible", 48, C2, weight="BOLD").move_to([4.6, 0.6, 0])))

    def p_valid_8(self, t):
        v = View(30, 24).at((-3.5, -0.2), 2.0)
        self.show([FadeIn(tex("I_1 + I_2", "=", "I_3", "+", r"2\sum m\,\rho_3^2", size=56).move_to([RX, 1.7, 0]))])
        pl = Solid(v, lambda: np.eye(3), box_faces((0, 0, 0), (1.5, 1.5, 0.04), PANEL), live=False)
        t.at("When the extra part is zero", FadeIn(tex(r"\rho_3 = 0", size=66, color=C3).move_to([RX, 0.4, 0])))
        t.at("a flat plate", FadeIn(pl), FadeIn(tex(r"I_3 = I_1 + I_2", size=66, color=VEC).move_to([RX, -1.0, 0])))

    def p_valid_9(self, t):
        self.show([FadeIn(txt("principal moments", 52, VEC, weight="BOLD").move_to([0, 1.3, 0]))])
        t.at("The lesson asks you why", FadeIn(txt("why not any diagonal?", 44).move_to([0, -0.2, 0])))
        t.at("Think about what we did", FadeIn(txt("think of the turned frame", 38, GREY_B).move_to([0, -1.6, 0])))

    def p_valid_10(self, t):
        self.show([FadeIn(tex(r"I_3 \leq I_1 + I_2", size=120).move_to([0, 0.8, 0]))])
        t.at("no real body can have it", FadeIn(txt("otherwise: no real body", 42, C1).move_to([0, -1.3, 0])))

    # ============================================================ recap
    def p_recap_1(self, t):
        a, b, p, v = self.expl((-2.6, -0.1), 1.75)
        self.show([FadeIn(p)])
        self.add(p)
        t.do(a.animate(rate_func=linear).set_value(8), rt=4.5)
        t.at("All its mass lies close", FadeIn(txt("mass close to it", 36).move_to([4.2, 1.4, 0])))
        t.at("the smallest of the three", FadeIn(txt("smallest moment", 36, C2).move_to([4.2, 0.5, 0])))
        t.at("about its minor axis", FadeIn(txt("minor axis", 42, VEC, weight="BOLD").move_to([4.2, -0.7, 0])), a.animate(rate_func=linear).set_value(11), rt=2.0)
        self.stop(p)

    def p_recap_2(self, t):
        self.show([FadeIn(txt("the way we came", 40, GREY_B).move_to([0, 2.45, 0]))], rt=0.6)
        t.at("Turning is hard when", FadeIn(tex(r"m\,d^2", size=96, color=C2).move_to([-3.6, 1.2, 0])), FadeIn(txt("the distance counts twice", 34).move_to([-3.6, 0.0, 0])))
        f = tex(HV, "=", "I", r"\,", OM, size=96).move_to([3.6, 1.2, 0])
        f[0].set_color(HC), f[4].set_color(VEC)
        t.at("so we use a matrix", FadeIn(f))
        t.at("don't have to be parallel", FadeIn(txt("not always parallel", 34).move_to([3.6, 0.0, 0])))

    def p_recap_3(self, t):
        g, ar = self.flow((("same axes",), ("common", "center of mass"), ("shift each", "part, add")), y=1.3, colors=[C1, VEC, C2], w=3.6, size=34)
        self.show([FadeIn(txt("from parts to the whole", 40, GREY_B).move_to([0, 2.45, 0]))], rt=0.6)
        t.at("Same axes first", FadeIn(g[0]))
        t.at("then the common center", GrowArrow(ar[0]), FadeIn(g[1]))
        t.at("then shift and add", GrowArrow(ar[1]), FadeIn(g[2]))
        t.at("In new axes", FadeIn(self.tensor(-1.4, 84)))

    def p_recap_4(self, t):
        g = Grid([["I_1", "0", "0"], ["0", "I_2", "0"], ["0", "0", "I_3"]], size=70).move_to([-3.4, 0.4, 0])
        for i in range(3):
            g.e[i][i].set_color(C2)
        self.show([FadeIn(txt("natural axes", 40, VEC).move_to([-3.4, 2.3, 0]))])
        t.at("the matrix is clean", FadeIn(g))
        t.at("the rule of the triangle", FadeIn(self.tri(3, 4, 5, (1.6, -1.2, 0), 0.8)), FadeIn(tex(r"I_3 \leq I_1 + I_2", size=60).move_to([3.6, -2.0, 0])))

    def p_recap_5(self, t):
        r = column(*[txt(s, 38) for s in ("1   derivations D1 and D2", "2   the six functions of lesson 1", "3   the notebook: move the panel")], buff=0.65).move_to([0, 0.4, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([], rt=0.3)
        self.lines(t, (("Do the two derivations", r[0]), ("Then write the functions", r[1]), ("In the notebook", r[2])))
        t.at("Look closely at the moment", FadeIn(txt("what happens when two moments are equal?", 36, VEC).move_to([0, -2.0, 0])))

    def p_recap_6(self, t):
        a = ValueTracker(0)
        v = View(-62, 25).at((-3.4, -0.2), 1.5)
        b = book(v, lambda: R1(a.get_value()) @ np.array([[0, 1.0, 0], [0, 0, 1], [1, 0, 0]]), 0.9)
        self.show([FadeIn(txt("next: Euler's equations", 40, VEC).move_to([RX, 1.6, 0]))])
        t.at("when you throw a book", FadeIn(b), rt=0.6)
        self.add(b)
        t.do(a.animate(rate_func=linear).set_value(-4 * PI), rt=3.0)
        t.at("Try it before you watch", FadeIn(txt("try it with a book", 38).move_to([RX, 0.2, 0])))
        self.stop(b)
