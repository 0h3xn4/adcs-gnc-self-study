"""m02.L2 - Euler's equations and spin stability: the pictures.

The words are in L2_euler_equations.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show the stability constant or its sign
rule (derivation D3, M&C Eq. 3.84), the component form with wheels (D4), why a
wrong sign keeps the length of H and the energy constant, or which moment
H^2/(2T) is compared with (questions of the lesson).

Conventions: H = I omega about the centre of mass, passive A_BN, h is the
momentum of the wheels relative to the body (M&C Problem 3.8).
Sources: L2_euler_equations.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *

# ---------------------------------------------------------------------------- numbers
I0 = np.diag([1., 2, 3])
W0 = np.array([.3, 0, .4])
H0 = I0 @ W0
G0 = -np.cross(W0, H0)
assert np.allclose(H0, [.3, 0, 1.2]) and np.allclose(G0, [0, .24, 0]) and np.isclose(G0[1] / 2, .12) and round(np.degrees(.12)) == 7
# full matrix: solve, do not divide
I6 = I0 + np.array([[0, 0, 0], [0, 0, .6], [0, .6, 0]])
G6 = -np.cross(W0, I6 @ W0)
SOLVE, DIVIDE = np.linalg.solve(I6, G6), G6 / np.diag(I6)
assert np.allclose(np.round([SOLVE[2], DIVIDE[2]], 2), [-.05, -.02]) and DIVIDE[2] / SOLVE[2] < .5
# the sign of the cross product, 20 s
TSIM, W_OK, A_OK = free_spin(I0, [.3, .2, .4], 20)
_, W_BAD, A_BAD = free_spin(I0, [.3, .2, .4], 20, sign=1)
HN = lambda W, A, I=I0: np.einsum("ni,nij->nj", W @ I, A)
HN_OK, HN_BAD = HN(W_OK, A_OK), HN(W_BAD, A_BAD)
LEN = lambda W: np.linalg.norm(W @ I0, axis=1)
EN = lambda W: .5 * np.einsum("ni,ij,nj->n", W, I0, W)
for W in (W_OK, W_BAD):
    assert np.allclose(LEN(W), 1.3, atol=1e-6) and np.allclose(EN(W), .325, atol=1e-6)
assert np.allclose(HN_OK, [.3, .4, 1.2], atol=1e-6) and np.allclose(np.round(HN_BAD[-1], 2), [1.06, -.51, .55])
# wheels
assert np.isclose(-.6 / 3, -.2) and round(np.degrees(.2)) == 11
assert np.allclose(-np.cross([.1, 0, 0], [0, 0, .6]), [0, .06, 0])
# three boxes with the moments 1, 2, 3 at 1 rad/s and an error of 1 %
BOX = [free_spin(I0, np.where(np.arange(3) == k, 1, .01), 56, align=k) for k in range(3)]


def flips(e, T=60):
    t, W, A = free_spin(I0, [e, 1, e], T, align=1)
    return t[1:][np.diff(np.sign(A[:, 1, 2])) != 0]


F1, F2, F3 = flips(.01), flips(.001), flips(.0001)
assert np.allclose(np.round(F1[:3]), [11, 30, 50]) and round(F2[0] - F1[0]) == 4 and round(F3[0] - F2[0]) == 4
assert min(BOX[0][2][:, 0, 2].min(), BOX[2][2][:, 2, 2].min()) > .99
assert np.allclose([.5 / x for x in (1, 2, 3)], [.5, .25, 1 / 6])


def lossy(h0, c, T, dt=.02):
    """An illustration of slow energy loss at constant length of H: dH/dt = H x w + c H x (H x w), in principal axes."""
    J = np.array([1, 1 / 2, 1 / 3])
    f = lambda h: np.cross(h, h * J) + c * np.cross(h, np.cross(h, h * J))
    h, out = unit(h0), []
    for _ in range(int(T / dt)):
        out.append(h)
        k1 = f(h); k2 = f(h + dt / 2 * k1); k3 = f(h + dt / 2 * k2); k4 = f(h + dt * k3)
        h = unit(h + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4))
    return np.array(out)


LOSS = lossy([1, -.04, -.03], .08, 160)                         # it ends at +b3; the other start ends at -b3
E_L = .5 * (LOSS ** 2 @ [1, 1 / 2, 1 / 3])
assert np.all(np.diff(E_L) < 1e-12) and LOSS[-1][2] > .995
N_SEP = int(np.argmax(E_L < .25))                                # the step where it crosses the separatrix


EUL = [r"I\,\dot{\boldsymbol\omega}", "=", r"-\,\boldsymbol\omega\times I\boldsymbol\omega", "+", TAU_]


class Lecture(BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "observers.8": "a rule for every arrow",
    }

    # ============================================================ small shared pictures
    def f(self, parts, cols=(), size=80, at=(0, 0, 0)):
        m = MathTex(*parts, font_size=size)
        for k, c in dict(cols).items():
            m[k].set_color(c)
        return m.move_to(at)

    def eul(self, y=0.0, size=88, x=0):
        return self.f(EUL, {0: VEC, 2: HC, 4: TC}, size, (x, y, 0))

    def nut(self, o, s, k0=0, live=True):
        """A wing nut (sketch): its thread runs along body axis 2, its wings along axis 1. Trajectory of the box about axis 2."""
        n = ValueTracker(k0)
        v = View(24, 16).at(o, s)
        T, W, A = BOX[1]
        f = cylinder_faces(1, .34, .34, -.3, .3, "#c9d1da", 14) + cylinder_faces(1, .2, .2, .3, .315, "#10141b", 14) + cylinder_faces(1, .2, .2, -.315, -.3, "#b5443c", 14)
        for q in (-1, 1):
            f += box_faces((q * .72, .1, 0), (.85, .5, .1), {"+3": "#9fb4c8", "-3": "#9fb4c8", "*": "#7d8fa1"})
        g = Solid(v, lambda: A[min(int(n.get_value() / .02), len(A) - 1)] @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), f, 1.0, live)
        return n, g, v

    def bk(self, o, s, turn=0.0, twist=0.0):
        """The book, thrown: turn about its short side (deg) and twist about its long side."""
        a, b = ValueTracker(turn), ValueTracker(twist)
        v = View(-90, 12).at(o, s)
        X = np.array([[1, 0, 0], [0, 0, 1.], [0, -1, 0]])          # cover towards the viewer, title upright
        g = book(v, lambda: R2(b.get_value() * D) @ R1(a.get_value() * D) @ X, 1.0)
        return a, b, g, v

    def sky(self, n=26, seed=3, box=(-6.6, 6.6, -3.0, 2.7)):
        r = np.random.default_rng(seed)
        return VGroup(*[Dot([r.uniform(*box[:2]), r.uniform(*box[2:]), 0], radius=r.uniform(.015, .045), color=GREY_B) for _ in range(n)])

    def carousel(self, o, R=2.0):
        return VGroup(Circle(R, color=GREY_D, fill_color="#1c222b", fill_opacity=1, stroke_width=5).move_to(o), Dot(o, radius=0.12, color=VEC))

    def tree(self, p, k=1.0):
        return VGroup(*[Circle(.34 * k, color="#3f7d3a", fill_color="#4f9a48", fill_opacity=1, stroke_width=3).move_to(np.asarray(p, float) + k * np.array(d)) for d in ((-.24, -.1, 0), (.24, -.12, 0), (0, .2, 0))])

    def bodyax(self, o, s=1.5, view=(-50, 20)):
        v = View(*view).at(o, s)
        return v, VGroup(*[Vec3(v, lambda i=i: 1.35 * np.eye(3)[i], AXES[i], BLAB[i], live=False, sw=5) for i in range(3)])

    def vec(self, v, b, color, lab=None, k=1.0, sw=11, loff=(0, 0, 0)):
        return Vec3(v, lambda: k * np.asarray(b, float), color, lab, size=56, sw=sw, tip=0.3, live=False, loff=loff)

    def tip(self, v, P, n, color=HC, trail=90):
        """The arrow H to the point P[n] of the unit sphere, with a trail."""
        def make():
            i = int(min(n.get_value(), len(P) - 1))
            g = VGroup(self.front(v, P[max(0, i - trail):i + 1], color, 7) if i > 1 else VGroup())
            seen = P[i] @ v.toward > 0
            g.add(arrow2(v.p([0, 0, 0]), v.p(P[i]), color, 9, 0.28).set_opacity(1 if seen else .45), Dot(v.p(P[i]), radius=0.11, color=color, fill_opacity=1 if seen else .45))
            return g
        return always_redraw(make)

    def path(self, h0, T=40, dt=.02):
        """H in principal axes for the start value h0, moments 1, 2, 3."""
        return free_spin(I0, unit(h0) / [1, 2, 3], T, dt)[1] @ I0

    # ============================================================ opening
    def p_open_1(self, t):
        n, g, v = self.nut((-2.6, 0.0), 1.9)
        self.show([FadeIn(self.sky(18, 3, (-6.6, 1.0, -3.0, 2.7))), FadeIn(g)])
        self.add(g)
        t.at("with a wing nut", FadeIn(txt("wing nut", 40, VEC).move_to([4.2, 1.5, 0])), FadeIn(txt("Dzhanibekov, 1985", 34, GREY_B).move_to([4.2, 0.7, 0])))
        t.at("He let it spin quickly", n.animate(rate_func=linear).set_value(5.5), rt=6.5)
        self.stop(g)
        self.n0 = 5.5

    def p_open_2(self, t):
        n, g, v = self.nut((-2.6, 0.0), 1.9, 5.5)
        c = VGroup(txt("spin", 38), txt("then the flip", 38, C1)).arrange(DOWN, buff=0.5).move_to([4.2, 1.0, 0])
        self.show([FadeIn(self.sky(18, 3, (-6.6, 1.0, -3.0, 2.7))), FadeIn(g), FadeIn(c[0])], rt=0.4)
        self.add(g)
        t.do(n.animate(rate_func=linear).set_value(8.2), rt=2.2)
        t.at("And then, suddenly", n.animate(rate_func=linear).set_value(15.5), FadeIn(c[1]), rt=6.2)
        self.stop(g)

    def p_open_3(self, t):
        a, b, g, v = self.bk((-2.8, -0.6), 1.75)
        self.show([FadeIn(g)])
        self.add(g)
        t.at("Put a rubber band around it", FadeIn(txt("title towards you", 36).move_to([3.8, 1.6, 0])))
        t.at("throw it up", FadeIn(txt("one full turn", 36, VEC).move_to([3.8, 0.7, 0])))
        t.at("with the top edge going over", a.animate(rate_func=linear).set_value(-360), b.animate(rate_func=smooth).set_value(180), rt=3.2)
        t.at("But very often", FadeIn(txt("and you see the back?", 36, C1).move_to([3.8, -0.2, 0])))
        self.stop(g)

    def p_open_4(self, t):
        a = VGroup(txt("a hidden force?", 46), txt("or something about turning?", 46, VEC)).arrange(DOWN, buff=0.8).move_to([0, 0.2, 0])
        self.show([FadeIn(txt("what is going on?", 38, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        self.lines(t, (("Is there a hidden force", a[0]), ("Or have we forgotten", a[1])))

    def p_open_5(self, t):
        q = VGroup(RoundedRectangle(width=4.2, height=1.5, corner_radius=.2, color=VEC, stroke_width=5), txt("one equation", 44, VEC)).move_to([0, 1.5, 0])
        self.show([FadeIn(q)])
        its = VGroup(*[txt(s, 36) for s in ("simulators", "controllers", "Explorer 1")])
        for k, m in enumerate(its):
            m.move_to([-4.4 + 4.4 * k, -1.4, 0])
        ar = [arrow2([(-1.2, 0, 1.2)[k], 0.65, 0], [(-3.9, 0, 3.9)[k], -0.95, 0], GREY_B, 6) for k in range(3)]
        self.lines(t, (("in every attitude simulator", [GrowArrow(ar[0]), FadeIn(its[0])]), ("the design of every controller", [GrowArrow(ar[1]), FadeIn(its[1])]),
                       ("what happened to Explorer one", [GrowArrow(ar[2]), FadeIn(its[2])])))

    def p_open_6(self, t):
        a = self.f([HV, "=", "I", OM], {0: HC, 3: VEC}, 96, (-3.4, 0.9, 0))
        self.show([FadeIn(txt("two things from last time", 38, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        t.at("angular momentum is the inertia", FadeIn(a))
        o = np.array([2.0, 1.2, 0])
        w, h = arrow2(o, o + [2.6, 0, 0], VEC, 11, 0.32), arrow2(o, o + 2.6 * np.array([np.cos(.9), -np.sin(.9), 0]), HC, 11, 0.32)
        t.at("these two arrows do not", FadeIn(w), FadeIn(h), FadeIn(tex(OM, size=60, color=VEC).next_to(w, RIGHT, buff=.15)), FadeIn(tex(HV, size=60, color=HC).next_to(h.get_end(), DOWN, buff=.15)))
        t.at("Only on the three principal", FadeIn(txt("one line only on a principal axis", 38, C2).move_to([0, -2.2, 0])))

    def p_open_7(self, t):
        self.goals(t, ("write down Euler's equations, and explain each part", "add reaction wheels", "check a simulation with two constants", "say which spin is safe, and why"),
                   ("Write down Euler's equations", "Add reaction wheels", "Use two quantities", "And say about which axis"), "After this lecture you can")

    # ============================================================ 1 torque
    def cart(self, x, y=0.4):
        c = VGroup(Rectangle(width=1.8, height=0.9, color=C3, fill_color=C3, fill_opacity=0.6, stroke_width=4),
                   *[Circle(0.2, color=GREY_B, fill_color=GREY_B, fill_opacity=1).move_to([q, -.62, 0]) for q in (-.5, .5)])
        return c.move_to([x, y, 0])

    def p_torque_1(self, t):
        x = ValueTracker(0)
        X = lambda: -4.6 + 2.6 * x.get_value() ** 2
        c = always_redraw(lambda: VGroup(self.cart(X(), 1.2), arrow2([X() - 2.0, 1.25, 0], [X() - .95, 1.25, 0], TC, 10, .3)))
        b = always_redraw(lambda: self.bar(3.4, -2.2, .05 + 3.6 * x.get_value(), HC, "momentum"))
        g = Line([-6.4, .42, 0], [1.4, .42, 0], color=GREY_D, stroke_width=4)
        self.show([FadeIn(g), FadeIn(c), FadeIn(b)])
        self.add(c, b)
        t.at("Its momentum grows", x.animate(rate_func=linear).set_value(1), rt=3.4)
        self.stop(c, b)
        t.at("A force is the rate of change", FadeIn(VGroup(txt("force = change of momentum", 34, TC), txt("in every second", 34, TC)).arrange(DOWN, buff=.2).move_to([-2.6, -0.75, 0])))
        t.at("If there's no force", FadeIn(txt("without a force: constant", 34).move_to([-2.6, -2.3, 0])))

    def p_torque_2(self, t):
        q = self.f([r"\dot{\mathbf H}", "=", TAU_], {0: HC, 2: TC}, 110, (-3.4, 0.9, 0))
        self.show([FadeIn(txt("the same rule for a turn", 38, GREY_B).move_to([0, 2.4, 0]))], rt=.6)
        t.at("The torque is the rate", FadeIn(q))
        t.at("as the Greek letter tau", Indicate(q[2], color=TC, scale_factor=1.3))
        h = arrow2([2.2, -1.6, 0], [4.2, 1.8, 0], HC, 12, .34)
        t.at("the angular momentum H stays", FadeIn(self.f([TAU_, r"= \mathbf 0"], {0: TC}, 66, (-3.4, -1.0, 0))), GrowArrow(h), FadeIn(tex(HV, size=64, color=HC).next_to(h.get_end(), RIGHT, buff=.2)))
        self.lines(t, (("Its length stays the same", txt("same length", 34).move_to([4.9, -0.3, 0])), ("its direction stays the same", txt("same direction", 34).move_to([4.9, -1.0, 0]))))

    def p_torque_3(self, t):
        b = self.craft_top(np.array([-4.2, 0.6, 0]), 0, 1.5)
        fl = Polygon([-4.95, -.15, 0], [-5.2, -1.0, 0], [-4.7, -1.0, 0], color="#ffb35c", fill_color="#ffb35c", fill_opacity=.9)
        self.show([FadeIn(b)])
        r = VGroup(tex(r"0.1\ \mathrm{N\,m}", size=66, color=TC), tex(r"\times\ 10\ \mathrm{s}", size=66), tex(r"= 1\ \mathrm{N\,m\,s}", size=72, color=HC)).arrange(DOWN, buff=.5).move_to([2.8, 0.7, 0])
        t.at("zero point one newton metres", FadeIn(fl), FadeIn(r[0]))
        t.at("it fires for ten seconds", FadeIn(r[1]))
        t.at("has changed by one", FadeIn(r[2]))
        t.at("how the spacecraft is built", FadeIn(txt("for every spacecraft", 36).move_to([2.8, -1.8, 0])))

    def p_torque_4(self, t):
        o = np.array([-3.2, 0.1, 0])
        s = RoundedRectangle(width=4.6, height=3.6, corner_radius=.3, color=GREY_B, stroke_width=6).move_to(o)
        its = VGroup()
        for (x, y), n in zip(((-1.3, .9), (1.2, .7), (0, -.9)), ("motor", "pump", "astronaut")):
            its.add(txt(n, TS).move_to(o + [x, y, 0]))
        self.show([FadeIn(s)])
        self.lines(t, (("there may be motors", its[0]), ("pumps", its[1]), ("or an astronaut", its[2])), rt=.6)
        p = VGroup(*[VGroup(arrow2(m.get_center() + [-.1, -.45, 0], m.get_center() + [-.95, -.45, 0], TC, 8), arrow2(m.get_center() + [.1, -.45, 0], m.get_center() + [.95, -.45, 0], TC, 8)) for m in its])
        t.at("They push on the structure", FadeIn(p))
        t.at("These pairs cancel out", FadeIn(txt("pairs: the sum is zero", 36, TC).move_to([3.6, 0.9, 0])))
        t.at("change the total angular momentum", FadeIn(txt("total H: unchanged", 36, HC).move_to([3.6, -0.1, 0])))

    def p_torque_5(self, t):
        o = np.array([-3.2, -1.95, 0])
        e = Circle(1.1, color=C3, fill_color="#1f4f8f", fill_opacity=1, stroke_width=3).move_to(o)
        a = ValueTracker(140)
        arc = Arc(radius=3.3, start_angle=20 * D, angle=140 * D, arc_center=o, color=GREY_D, stroke_width=4)

        def make():
            p = flat(o, 3.3, a.get_value() * D)
            return VGroup(self.craft_top(p, 3 * a.get_value(), .55), arrow2(p, p + [0.0, 1.0, 0], HC, 9, .28))
        g = always_redraw(make)
        self.show([FadeIn(e), FadeIn(arc), FadeIn(g)])
        self.add(g)
        t.do(a.animate(rate_func=linear).set_value(95), rt=6.0)
        self.stop(g)
        t.at("the center of mass itself is being", FadeIn(txt("the orbit bends the path", 34, GREY_B).move_to([3.8, 1.4, 0])))
        t.at("treat the turning on its own", FadeIn(txt("the turning: on its own", 36, HC).move_to([3.8, 0.5, 0])))

    def p_torque_6(self, t):
        s = self.sky(30, 5)
        ax = VGroup(arrow2([-4.6, -1.2, 0], [-2.4, -1.2, 0], GREYN), arrow2([-4.6, -1.2, 0], [-4.6, 1.0, 0], GREYN), arrow2([-4.6, -1.2, 0], [-5.7, -2.1, 0], GREYN))
        h = arrow2([-4.6, -1.2, 0], [-3.1, 1.3, 0], HC, 12, .34)
        self.show([FadeIn(s)])
        t.at("somebody who doesn't turn", FadeIn(ax), FadeIn(txt("frame N, fixed among the stars", 34, GREYN).move_to([-2.9, 2.2, 0])))
        t.at("look at the arrow H", GrowArrow(h), FadeIn(self.f([r"\dot{\mathbf H}_N", "=", TAU_ + "_N"], {0: HC, 2: TC}, 92, (3.2, 0.4, 0))))
        t.at("we don't really want", FadeIn(txt("not a good place to compute", 36, VEC).move_to([3.2, -1.4, 0])))

    def p_torque_7(self, t):
        self.show([FadeIn(self.sky(30, 5)), FadeIn(txt("Why not compute here?", 50, VEC).move_to([0, 0.3, 0]))])

    def p_torque_8(self, t):
        a = ValueTracker(0)
        o = np.array([-4.0, -0.2, 0])
        I_S = np.array([[143.6, 0, 0], [0, 36.2, -24], [0, -24, 132.8]])

        def sat():
            S = BoomSat(o, 1.0, (0.4, 0.1))
            return S.all().rotate(a.get_value() * D, about_point=o)

        def num(x):
            x = r2(x, 0) + 0.0
            return ("-" if x < 0 else r"\phantom{-}") + r"\phantom{0}" * (3 - len(str(int(abs(x))))) + str(int(abs(x)))

        def mat(M, name, y, c):
            g = Grid([[num(x) for x in r] for r in M], size=44, dy=.6)
            return VGroup(tex(name, size=52, color=c), g).arrange(RIGHT, buff=.2).move_to([3.3, y, 0])
        live = always_redraw(lambda: mat(R1(-a.get_value() * D) @ I_S @ R1(-a.get_value() * D).T, "I_N =", 1.35, GREYN))
        fix = mat(I_S, "I_B =", -1.45, C2)
        s = always_redraw(sat)
        self.show([FadeIn(s)])
        self.add(s)
        t.at("It says where the mass is", FadeIn(live))
        self.add(live)
        t.at("If the body turns", a.animate(rate_func=linear).set_value(330), rt=8.0)
        self.stop(s, live)
        t.at("In the body frame, everything", FadeIn(fix))
        t.at("You compute the matrix once", FadeIn(txt("computed once", TX, C2).move_to([3.3, -2.8, 0])))

    def p_torque_9(self, t):
        self.show([FadeIn(txt("two frames, two simple rules", 38, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        l = VGroup(txt("inertial frame", 40, GREYN), self.f([r"\dot{\mathbf H}_N", "=", TAU_ + "_N"], {0: HC, 2: TC}, 80), txt("the torque is simple", TX)).arrange(DOWN, buff=.55).move_to([-3.4, 0.2, 0])
        r = VGroup(txt("body frame", 40, C2), self.f([HV + "_B", "=", "I", OM + "_B"], {0: HC, 3: VEC}, 80), txt("the inertia is simple", TX)).arrange(DOWN, buff=.55).move_to([3.4, 0.2, 0])
        self.level(l, r)
        self.lines(t, (("The rule for the torque", l), ("The inertia is simple", r)))

    # ============================================================ 2 observers
    def p_observers_1(self, t):
        o = np.array([-2.4, -0.3, 0])
        a = ValueTracker(.4)
        h = self.horse(a, o, 1.75)
        self.show([FadeIn(txt("turning, and standing still", 38, GREY_B).move_to([0, 2.4, 0]))], rt=.7)
        t.at("There is a carousel", FadeIn(self.carousel(o, 2.3)), FadeIn(h))
        self.add(h)
        t.at("next to it there's a tree", FadeIn(self.tree([3.4, 0.6, 0], 1.5)), a.animate(rate_func=linear).set_value(1.2), rt=1.6)
        self.stop(h)

    def two(self, a, stick=False, tree=True, names=True):
        """Left: seen from the grass. Right: seen from the carousel. a: angle of the carousel (tracker, rad)."""
        L, R_ = np.array([-4.2, -0.4, 0]), np.array([2.6, -0.4, 0])
        zero = ValueTracker(0)
        g = VGroup(self.carousel(L, 1.5), self.carousel(R_, 1.5))
        lv = VGroup(self.horse(a, L, 1.1, .7), self.horse(zero, R_, 1.1, .7))
        if tree:
            g.add(self.tree(L + [2.6, 0, 0], .9))
            lv.add(always_redraw(lambda: self.tree(R_ + 2.6 * np.array([np.cos(a.get_value()), -np.sin(a.get_value()), 0]), .9)))
        if stick:
            lv.add(always_redraw(lambda: Line(L, flat(L, 1.1, a.get_value()), color=VEC, stroke_width=10)), Line(R_, R_ + 1.1 * RIGHT, color=VEC, stroke_width=10))
        if names:
            g.add(txt("you, on the grass", 36).move_to([-3.6, 2.55, 0]), txt("me, on the carousel", 36).move_to([2.8, 2.55, 0]))
        return g, lv

    def p_observers_2(self, t):
        a = ValueTracker(0)
        g, lv = self.two(a)
        self.show([FadeIn(g[0]), FadeIn(g[2]), FadeIn(lv[0]), FadeIn(g[3])])
        t.at("I sit on the carousel", FadeIn(g[1]), FadeIn(lv[1]), FadeIn(lv[2]), FadeIn(g[4]))
        self.add(lv)
        t.at("For you, the tree doesn't move", a.animate(rate_func=linear).set_value(1.3 * PI), rt=7.0)
        t.at("because I'm the one", a.animate(rate_func=linear).set_value(1.95 * PI), rt=3.0)
        self.stop(lv)

    def p_observers_3(self, t):
        a = ValueTracker(0)
        g, lv = self.two(a, True, False)
        self.show([FadeIn(g), FadeIn(lv)])
        self.add(lv)
        t.at("For me, the stick", FadeIn(txt("no change", 36, C2).move_to([2.7, -2.5, 0])))
        t.at("see it sweep around", a.animate(rate_func=linear).set_value(1.2 * PI), FadeIn(txt("it sweeps", 36, VEC).move_to([-3.6, -2.5, 0])), rt=3.0)
        self.stop(lv)

    def p_observers_4(self, t):
        o = np.array([-3.4, -0.5, 0])
        self.show([FadeIn(self.carousel(o, 2.3)), FadeIn(Line(o, flat(o, 1.8, .5), color=VEC, stroke_width=11))])
        t.at("it's one metre long", FadeIn(txt("1 m", 38, VEC).move_to(flat(o, .95, .5) + [-.35, .45, 0])))
        t.at("half a radian per second", FadeIn(tex(r"\omega = 0.5\ \mathrm{rad/s}", size=60).move_to([3.4, 1.0, 0])))
        t.at("How fast does the tip", FadeIn(tex(r"v = \;?", size=72, color=C2).move_to([3.4, -0.4, 0])), FadeIn(Dot(flat(o, 1.8, .5), radius=.14, color=C2)))

    def p_observers_5(self, t):
        o = np.array([-3.4, -0.5, 0])
        p = flat(o, 1.8, .5)
        u = np.array([-np.sin(.5), np.cos(.5), 0])
        self.show([FadeIn(self.carousel(o, 2.3)), FadeIn(Line(o, p, color=VEC, stroke_width=11)), FadeIn(towards(o, WHITE)), FadeIn(tex(r"0.5\times 1 = 0.5\ \mathrm{m/s}", size=60, color=C2).move_to([3.4, 1.3, 0]))], rt=.6)
        t.at("at a right angle to the stick", GrowArrow(arrow2(p, p + 1.7 * u, C2, 11, .32)), FadeIn(VMobject(color=WHITE, stroke_width=5).set_points_as_corners([p - .3 * flat(ORIGIN, 1, .5), p - .3 * flat(ORIGIN, 1, .5) + .3 * u, p + .3 * u])))
        t.at("Omega cross the stick", FadeIn(self.f([OM, r"\times", r"\mathbf r"], {0: VEC}, 92, (3.4, -0.2, 0))))
        t.at("perpendicular to both", FadeIn(txt("perpendicular to both", 34).move_to([3.4, -1.4, 0])))

    def trans(self, y, size=76, x=0):
        m = MathTex(r"\left(\frac{d\mathbf r}{dt}\right)_{\!N}", "=", r"\left(\frac{d\mathbf r}{dt}\right)_{\!B}", "+", OM + r"\times\mathbf r", font_size=size).move_to([x, y, 0])
        m[0].set_color(GREYN), m[2].set_color(C2), m[4].set_color(VEC)
        return m

    def p_observers_6(self, t):
        f = self.trans(0.9, 84)
        self.show([FadeIn(txt("the whole rule", 38, GREY_B).move_to([0, 2.5, 0]))], rt=.6)
        t.at("My own movement, plus", FadeIn(f[2]), FadeIn(f[3]), FadeIn(f[4]))
        n = VGroup(*[txt(s, TX, c).next_to(f[k], DOWN, buff=.4) for k, s, c in ((0, "at rest", GREYN), (2, "turning", C2), (4, "the sweep", VEC))])
        for m in n:
            m.set_y(-0.75)
        t.at("What the person at rest sees", FadeIn(f[:2]), FadeIn(n[0]))
        t.at("what the turning person sees", FadeIn(n[1]), nth=1)
        t.at("plus omega cross the arrow", FadeIn(n[2]))
        t.at("the transport theorem", FadeIn(txt("transport theorem", 44, VEC, weight="BOLD").move_to([0, -2.0, 0])))

    def p_observers_7(self, t):
        f = self.trans(1.7, 64)
        self.show([FadeIn(f)], rt=.6)
        g = MathTex(r"\mathbf 0", "=", r"\left(\frac{d\mathbf r}{dt}\right)_{\!B}", "+", OM + r"\times\mathbf r", font_size=64)
        for k, c in ((0, GREYN), (2, C2), (4, VEC)):
            g[k].set_color(c)
        g.shift(f[1].get_center() + [0, -1.9, 0] - g[1].get_center())
        t.at("the change is zero", FadeIn(g))
        h = MathTex(r"\left(\frac{d\mathbf r}{dt}\right)_{\!B}", "=", "-" + OM + r"\times\mathbf r", font_size=64)
        h[0].set_color(C2), h[2].set_color(VEC)
        h.move_to([-1.6, -2.1, 0])
        t.at("So I must see minus omega", FadeIn(h))
        t.at("which turns backwards", FadeIn(txt("backwards", 38, C2).move_to([4.2, -2.1, 0])))

    def p_observers_8(self, t):
        its = [txt(s, 40, c) for s, c in (("a stick", WHITE), ("a velocity", WHITE), ("the direction to a star", WHITE), ("the angular momentum H", HC))]
        g = column(*its, buff=.6).move_to([0, -0.1, 0])
        self.show([], rt=.3)
        self.lines(t, (("It works for a stick", g[0]), ("for a velocity", g[1]), ("for the direction to a star", g[2]), ("also for the angular momentum", g[3])))

    def p_observers_9(self, t):
        f = self.trans(0.6, 92)
        self.show([FadeIn(f[:2])])
        t.at("the change that is seen inside", FadeIn(f[2]))
        t.at("plus omega cross the arrow", FadeIn(f[3:]))

    # ============================================================ 3 euler
    def p_euler_1(self, t):
        a = self.f([r"\left(\frac{d\mathbf H}{dt}\right)_{\!N}", "=", TAU_], {0: GREYN, 2: TC}, 56, (-3.6, 1.7, 0))
        self.show([], rt=.3)
        t.at("From outside, the change of H", FadeIn(a))
        b = MathTex(r"\left(\frac{d\mathbf H}{dt}\right)_{\!N}", "=", r"\left(\frac{d\mathbf H}{dt}\right)_{\!B}", "+", OM + r"\times\mathbf H", font_size=56).move_to([2.7, 1.7, 0])
        for k, c in ((0, GREYN), (2, C2), (4, HC)):
            b[k].set_color(c)
        t.at("the change from outside is", FadeIn(b))
        c = MathTex(TAU_, "=", r"\left(\frac{d\mathbf H}{dt}\right)_{\!B}", "+", OM + r"\times\mathbf H", font_size=84).move_to([0, -1.0, 0])
        for k, q in ((0, TC), (2, C2), (4, HC)):
            c[k].set_color(q)
        t.at("So the torque is the change", FadeIn(c))

    def p_euler_2(self, t):
        a = self.f([HV, "=", "I", r"\,", OM], {0: HC, 4: VEC}, 88, (0, 1.9, 0))
        self.show([FadeIn(a)])
        t.at("the inertia is constant", Create(SurroundingRectangle(a[2], color=C2, stroke_width=5)), FadeIn(txt("constant in the body", TX, C2).move_to([0, 0.95, 0])))
        b = MathTex(r"\left(\frac{d\mathbf H}{dt}\right)_{\!B}", "=", "I", r"\,\dot{\boldsymbol\omega}", font_size=84).move_to([0, -0.75, 0])
        b[0].set_color(C2), b[3].set_color(VEC)
        t.at("The change of H in the body", FadeIn(b))
        t.at("omega dot is the angular", FadeIn(txt("angular acceleration", 36, VEC).move_to([0, -2.5, 0])))

    def p_euler_3(self, t):
        a = MathTex(TAU_, "=", r"I\,\dot{\boldsymbol\omega}", "+", r"\boldsymbol\omega\times I\boldsymbol\omega", font_size=72).move_to([0, 1.8, 0])
        a[0].set_color(TC), a[2].set_color(VEC), a[4].set_color(HC)
        self.show([FadeIn(a)], rt=.6)
        f = self.eul(0.1, 104)
        t.at("Inertia times omega dot", FadeIn(f[:2]))
        t.at("minus omega cross the inertia", FadeIn(f[2]))
        t.at("plus the torque", FadeIn(f[3:]))
        t.at("These are Euler's equations", FadeIn(txt("Euler's equations", 46, VEC, weight="BOLD").move_to([0, -1.5, 0])))
        t.at("three lines of numbers", FadeIn(txt("3 lines, one per axis", TX, GREY_B).move_to([0, -2.4, 0])))

    def p_euler_4(self, t):
        f = self.eul(1.4, 96)
        self.show([FadeIn(f)], rt=.7)
        a = VGroup(txt("pushes from outside", 34, TC), txt("thrusters, thin air", TX)).arrange(DOWN, buff=.3).move_to([4.0, -0.6, 0])
        b = VGroup(txt("always there", 34, HC), txt("even without a torque", TX)).arrange(DOWN, buff=.3).move_to([-1.6, -0.6, 0])
        t.at("The torque is the easy one", FadeIn(a), Indicate(f[4], color=TC))
        t.at("The other part is the strange", FadeIn(b), Indicate(f[2], color=HC))
        t.at("So omega can change", FadeIn(txt("the rate can change, although nobody pushes", 36, VEC).move_to([0, -2.4, 0])))

    def p_euler_5(self, t):
        self.show([FadeIn(self.f([TAU_, r"= \mathbf 0"], {0: TC}, 84, (0, 1.2, 0)))], rt=.6)
        t.at("shouldn't everything stay", FadeIn(txt("Why doesn't everything stay as it is?", 44, VEC).move_to([0, -0.6, 0])))

    def p_euler_6(self, t):
        T, W, A = free_spin(I0, [.3, .2, .4], 24)
        n = ValueTracker(0)
        idx = lambda: min(int(n.get_value() / .02), len(A) - 1)
        h = unit(HN_OK[0])
        x = unit(np.cross(h, [1., 0, 0]))
        M = np.stack([x, np.cross(h, x), h], 1)                    # H of the picture points up
        v1, v2 = View(30, 18).at((-3.7, -0.5), 1.45), View(30, 18).at((3.5, -0.5), 1.45)
        col = {"*": GOLD_, "+3": "#d9b866", "-3": "#4a6fa5", "+1": "#5fae57", "-1": "#c9443c"}
        bx = box_faces((0, 0, 0), (1.414, 1.0, .14), col)
        l = Solid(v1, lambda: A[idx()] @ M, bx)
        hl = arrow2(v1.p([0, 0, 0]), v1.p([0, 0, 1.75]), HC, 12, .34)
        r = Solid(v2, lambda: np.eye(3), bx, live=False)
        hr = always_redraw(lambda: arrow2(v2.p([0, 0, 0]), v2.p(1.65 * unit(W[idx()] @ I0)), HC, 12, .34))
        self.show([FadeIn(l), FadeIn(txt("from outside", 36, GREYN).move_to([-3.7, 2.5, 0]))], rt=.7)
        self.add(l)
        t.at("H stands still in space", GrowArrow(hl), rt=.6)
        self.add(hl)
        t.at("And the body turns underneath", n.animate(rate_func=linear).set_value(8), rt=3.0)
        t.at("somebody on the body", FadeIn(r), FadeIn(hr), FadeIn(txt("on the body", 36, C2).move_to([3.5, 2.5, 0])), rt=.6)
        self.add(hr)
        t.at("H wanders around", n.animate(rate_func=linear).set_value(19), rt=5.0)
        self.stop(l, hr)
        t.at("omega has no choice", FadeIn(txt("so the rate must change, too", 38, VEC).move_to([0, -2.75, 0])))

    def cols(self, items, x0=1.4, dx=2.6, y=0.0, size=60):
        """Columns with a header: (tex, colour, numbers)."""
        g = VGroup()
        for k, (h, c, x) in enumerate(items):
            m = Grid([[fnum(q, 2)] for q in x], size=size)
            m.move_to([x0 + k * dx, y, 0])
            g.add(VGroup(tex(h, size=size, color=c).next_to(m, UP, buff=.35), m.set_color(c)))
        return g

    def p_euler_7(self, t):
        v, ax = self.bodyax((-3.9, -0.8), 1.7)
        self.show([FadeIn(ax)])
        m = self.f([r"I_1 = 1", r"\quad I_2 = 2", r"\quad I_3 = 3"], {0: C1, 1: C2, 2: C3}, 56, (3.2, 2.0, 0))
        t.at("one, two and three", FadeIn(m))
        c = self.cols(((OM, VEC, W0),), 3.2, y=-0.5)
        t.at("The body turns with", FadeIn(c), FadeIn(self.vec(v, W0, VEC, OM, 2.6)))
        t.at("there's no torque", FadeIn(self.f([TAU_, r"= \mathbf 0"], {0: TC}, 56, (3.2, -2.5, 0))))

    def p_euler_8(self, t):
        v, ax = self.bodyax((-3.9, -0.8), 1.7)
        w = self.vec(v, W0, VEC, OM, 2.6)
        c = self.cols(((OM, VEC, W0), (HV + "=I" + OM, HC, H0)), 1.8, 3.2, y=0.2)
        self.show([FadeIn(ax), FadeIn(w), FadeIn(c[0])], rt=.6)
        t.at("We multiply each rate", FadeIn(c[1][0]))
        t.at("So H is zero point three", FadeIn(c[1][1]), FadeIn(self.vec(v, H0, HC, HV, 1.45, loff=(-.35, 0, 0))))
        t.at("it leans much more towards", FadeIn(txt("H leans more towards axis 3", 34, HC).move_to([3.4, -2.2, 0])))

    def p_euler_9(self, t):
        v, ax = self.bodyax((-3.9, -0.8), 1.7)
        P = Polygon(v.p([0, 0, 0]), v.p([1.3, 0, 0]), v.p([1.3, 0, 1.75]), v.p([0, 0, 1.75]), color=GREY_B, fill_color=GREY_B, fill_opacity=.18, stroke_width=2)
        w, h = self.vec(v, W0, VEC, OM, 2.6), self.vec(v, H0, HC, HV, 1.45, loff=(-.35, 0, 0))
        self.show([FadeIn(ax), FadeIn(w), FadeIn(h)], rt=.6)
        t.at("lie in the plane", FadeIn(P))
        self.bring_to_front(w, h)
        g = self.vec(v, [0, 1, 0], WHITE, None, 1.2)
        t.at("It points along axis two", FadeIn(txt("only along axis 2", 36, C2).move_to([3.4, 1.8, 0])))
        t.at("is minus zero point two four", FadeIn(tex(r"\boldsymbol\omega\times\mathbf H = (0,\,-0.24,\,0)", size=56).move_to([3.4, 0.5, 0])))
        q = tex(r"-\,\boldsymbol\omega\times\mathbf H = (0,\,{+}0.24,\,0)", size=56, color=VEC).move_to([3.4, -0.8, 0])
        t.at("it becomes plus", FadeIn(q), FadeIn(g))

    def p_euler_10(self, t):
        a = tex(r"\dot\omega_2 = \frac{0.24}{2} = 0.12\ \mathrm{rad/s^2}", size=76).move_to([0, 1.3, 0])
        self.show([], rt=.3)
        t.at("Divide by the moment", FadeIn(a))
        t.at("So omega dot is", FadeIn(tex(r"\dot{\boldsymbol\omega} = (0,\ 0.12,\ 0)", size=72, color=VEC).move_to([0, -0.4, 0])))
        t.at("about seven degrees per second", FadeIn(txt("after 1 s: about 7°/s about axis 2", 38).move_to([0, -1.7, 0])))
        t.at("no torque acts on it", FadeIn(txt("without a torque", 36, TC).move_to([0, -2.6, 0])))

    def p_euler_11(self, t):
        f = self.f([r"\boldsymbol\omega\times I\boldsymbol\omega", "=", r"\mathbf 0", r"\ ?"], {0: HC, 3: VEC}, 100, (0, 0.8, 0))
        self.show([FadeIn(f)], rt=.7)
        t.at("When does a body without torque", FadeIn(txt("when does the rate stay constant?", 42, VEC).move_to([0, -1.0, 0])))

    def p_euler_12(self, t):
        v = View(30, 22).at((-3.5, -0.8), 1.6)
        ax = VGroup(*[Vec3(v, lambda i=i: 1.3 * np.eye(3)[i], AXES[i], BLAB[i], live=False, sw=5) for i in range(3)])
        self.show([FadeIn(ax)], rt=.6)
        w, h = self.vec(v, [0, 0, 1], VEC, None, 1.0, 13), self.vec(v, [0, 0, 1], HC, None, 1.3, 8)
        t.at("their cross product is zero", FadeIn(h), FadeIn(w), FadeIn(self.f([HV, r"\parallel", OM], {0: HC, 2: VEC}, 88, (3.4, 1.4, 0))))
        t.at("about one of its principal axes", FadeIn(txt("on a principal axis", 38, C2).move_to([3.4, 0.0, 0])))
        t.at("a free body can spin steadily", FadeIn(txt("a steady spin", 38).move_to([3.4, -1.0, 0])))

    def p_euler_13(self, t):
        f = self.eul(0.8, 108)
        self.show([FadeIn(f)])
        t.at("Even without a torque", Indicate(f[2], color=HC, scale_factor=1.12), FadeIn(txt("zero only on a principal axis", 38, HC).move_to([0, -1.0, 0])))

    # ============================================================ 4 code
    def p_code_1(self, t):
        c = self.card((Text("def euler(I, w, tau): ...", font_size=40, font="DejaVu Sans Mono"),), [0, 1.0, 0], 9)
        self.show([FadeIn(c)])
        t.at("there are two errors", FadeIn(txt("two traps", 46, C1).move_to([0, -1.0, 0])))
        t.at("the program runs without", FadeIn(txt("and no error message", 36).move_to([0, -2.0, 0])))

    def p_code_2(self, t):
        l = VGroup(txt("our example", 36, GREY_B), Grid([["1", "0", "0"], ["0", "2", "0"], ["0", "0", "3"]], size=60)).arrange(DOWN, buff=.5).move_to([-3.6, 0.1, 0])
        r = VGroup(txt("your spacecraft", 36, GREY_B), Grid([[r"143.6", "0", "0"], ["0", "36.2", "-24"], ["0", "-24", "132.8"]], size=54)).arrange(DOWN, buff=.5).move_to([3.4, 0.1, 0])
        self.level(l, r)
        self.show([FadeIn(txt("the inertia on the left side", 38, GREY_B).move_to([0, 2.5, 0]))], rt=.6)
        self.lines(t, (("we divided by the moments", l), ("comes with a full matrix", r)))
        t.at("You don't need to", FadeIn(txt("keep the full matrix", 38, C2).move_to([0, -2.5, 0])))

    def p_code_3(self, t):
        a, b = tex(r"\dot\omega_k = \frac{(\dots)_k}{I_{kk}}", size=76), self.card((Text("np.linalg.solve(I, rhs)", font_size=32, font="DejaVu Sans Mono"),), [3.0, 0.9, 0], 6.0, color=C2)
        a.move_to([-3.8, 0.9, 0])
        self.show([FadeIn(a)], rt=.6)
        t.at("and forget the rest", Create(strike(a)))
        t.at("three equations for three unknowns", FadeIn(txt("3 equations, 3 unknowns: solve together", 38, VEC).move_to([0, -1.5, 0])))
        t.at("there's a function for that", FadeIn(b))

    def p_code_4(self, t):
        g = Grid([["1", "0", "0"], ["0", "2", "0.6"], ["0", "0.6", "3"]], size=56)
        for i, j in ((1, 2), (2, 1)):
            g.e[i][j].set_color(VEC)
        m = VGroup(tex("I =", size=60), g).arrange(RIGHT, buff=.2).move_to([-3.8, 0.4, 0])
        self.show([FadeIn(m)])
        x = 3.2
        t.at("If you solve it properly", FadeIn(txt("solve", 38, C2).move_to([x, 2.0, 0])))
        t.at("is minus zero point zero five", FadeIn(tex(r"\dot\omega_3 = -0.05", size=72, color=C2).move_to([x, 1.1, 0])))
        t.at("If you only divide", FadeIn(txt("divide", 38, C1).move_to([x, -0.4, 0])), FadeIn(tex(r"\dot\omega_3 = -0.02", size=72, color=C1).move_to([x, -1.3, 0])))
        t.at("less than half", FadeIn(txt("less than half", 36).move_to([x, -2.4, 0])))

    def p_code_5(self, t):
        a = self.f([r"I\,\dot{\boldsymbol\omega}", "=", "-", r"\boldsymbol\omega\times I\boldsymbol\omega"], {2: C2}, 84, (0, 1.4, 0))
        b = self.f([r"I\,\dot{\boldsymbol\omega}", "=", "+", r"\boldsymbol\omega\times I\boldsymbol\omega"], {2: C1}, 84, (0, -0.2, 0))
        b.shift((a[1].get_x() - b[1].get_x()) * RIGHT)
        self.show([FadeIn(a)], rt=.6)
        t.at("with a plus instead of a minus", FadeIn(b))
        t.at("You let the body tumble", FadeIn(txt("test: no torque, 20 seconds", 38, VEC).move_to([0, -2.0, 0])))

    def lenplots(self, both):
        out = VGroup()
        for k, (F, name, top, val) in enumerate(((LEN, "length of H", 2.0, "1.30"), (EN, "energy", .5, "0.325"))):
            g, P = self.chart((-5.8 + 6.4 * k, -1.7), 4.8, 3.4, (0, 20), (0, top), "20 s", name, 34)
            c = [self.curve(P, TSIM[::10], F(W)[::10] + s * top * .012, col, 7) for W, col, s in ((W_OK, C2, 1), (W_BAD, C1, -1))]
            n = txt(val, 34).next_to(P(10, F(W_OK)[0]), UP, buff=.25)
            out.add(VGroup(g, c[0], c[1], n))
        return out

    def p_code_6(self, t):
        p = self.lenplots(True)
        self.show([FadeIn(p[0][0]), FadeIn(p[1][0])])
        t.at("With the correct sign", FadeIn(txt("correct sign", TX, C2).move_to([-3.4, -2.75, 0])), rt=.6)
        t.at("the length is one point three", Create(p[0][1]), FadeIn(p[0][3]), rt=2.0)
        t.at("the energy doesn't change", Create(p[1][1]), FadeIn(p[1][3]), rt=1.6)
        t.at("the version with the wrong sign", FadeIn(txt("wrong sign: ?", TX, C1).move_to([3.4, -2.75, 0])))

    def p_code_7(self, t):
        g = VGroup(txt("length of H?", 46), txt("energy?", 46)).arrange(DOWN, buff=.7).move_to([0, 0.6, 0])
        self.show([FadeIn(g)], rt=.6)
        t.at("Which one of the two", FadeIn(txt("which one shows the mistake?", 42, VEC).move_to([0, -1.6, 0])))

    def p_code_8(self, t):
        p = self.lenplots(True)
        self.show([FadeIn(VGroup(q[0], q[1], q[3])) for q in p], rt=.4)
        t.do(*[Create(q[2]) for q in p], rt=1.2)
        t.at("The motion is completely wrong", FadeIn(txt("green: correct sign", TX, C2).move_to([-3.4, -2.75, 0])), FadeIn(txt("red: wrong sign", TX, C1).move_to([3.4, -2.75, 0])))

    def p_code_9(self, t):
        o = np.array([-4.2, -1.6, 0])
        h = arrow2(o, o + [1.7, 3.0, 0], HC, 12, .34)
        self.show([FadeIn(self.sky(18, 8, (-6.5, -.6, -2.9, 2.6))), FadeIn(h)])
        t.at("Not only the length", FadeIn(txt("length", 38).move_to([3.4, 2.0, 0])), rt=.6)
        t.at("also its direction", FadeIn(txt("and direction", 38, VEC).move_to([3.4, 1.2, 0])), rt=.6)
        f = self.f([HV + "_N", "=", r"A_{BN}^T", r"\,I\,", OM], {0: HC, 2: C3, 4: VEC}, 80, (3.4, -0.4, 0))
        t.at("So you take H from the body", FadeIn(f))
        t.at("at all three components", FadeIn(txt("all three components", 36).move_to([3.4, -1.9, 0])))

    def p_code_10(self, t):
        P2 = []
        for k, (X, name) in enumerate(((HN_OK, "correct sign"), (HN_BAD, "wrong sign"))):
            g, P = self.chart((-6.0 + 6.5 * k, -1.95), 4.6, 4.1, (0, 20), (-1.3, 1.3), None, name, 36)
            c = VGroup(*[self.curve(P, TSIM[::10], X[::10, i], AXES[i], 7) for i in range(3)])
            n = VGroup(*[txt(f"{r2(X[-1, i]):.2f}".replace("-", "\u2212") if k else f"{X[-1, i]:.1f}", 30, AXES[i]).next_to(P(20, X[-1, i]), RIGHT, buff=.15) for i in range(3)])
            if not k:
                n[0].shift(.16 * DOWN), n[1].shift(.16 * UP)
            P2.append((g, c, n))
        self.show([FadeIn(P2[0][0]), FadeIn(P2[1][0])], rt=.6)
        t.do(*[Create(c) for c in P2[0][1]], FadeIn(P2[0][2]), rt=2.2)
        t.at("With the wrong sign", *[Create(c) for c in P2[1][1]], rt=3.0)
        t.at("they have become one point", FadeIn(P2[1][2]))
        t.at("Now it's obvious", FadeIn(txt("H in the inertial frame", 34, HC).move_to([0, -2.75, 0])))

    def p_code_11(self, t):
        self.show([], rt=.3)
        t.at("Solve for omega dot", FadeIn(txt("solve with the full matrix", 44, C2).move_to([0, 1.2, 0])))
        t.at("test your simulator", FadeIn(txt("check the whole arrow", 44, VEC).move_to([-1.0, -0.6, 0])), FadeIn(tex(HV + "_N", size=84, color=HC).move_to([4.0, -0.6, 0])))

    # ============================================================ 5 wheels
    def p_wheels_1(self, t):
        b, w = ValueTracker(0), ValueTracker(.3)
        g = self.wheel_sat((-3.2, 0.2), b, w, 1.0)
        self.stop(g)
        self.show([FadeIn(g[0:3])])
        t.at("They have reaction wheels", FadeIn(g[3:]))
        self.lines(t, (("a heavy disk", txt("a heavy disk", 38).move_to([3.8, 1.5, 0])), ("with an electric motor", txt("an electric motor", 38).move_to([3.8, 0.7, 0])),
                       ("Nothing inside can change", txt("total H: unchanged", 38, HC).move_to([3.8, -0.7, 0]))))

    def p_wheels_2(self, t):
        b, w, h = ValueTracker(0), ValueTracker(.3), ValueTracker(0)
        g = self.wheel_sat((-3.2, 0.2), b, w, .85)

        def hb():
            y, q = 0.1, 1.6 * h.get_value()
            out = VGroup(Line([1.8, y, 0], [6.2, y, 0], color=GREY_B, stroke_width=4))
            for x, s, c in ((2.7, 1, GREEN), (5.3, -1, GOLD_)):
                out.add(Rectangle(width=1.0, height=max(.03, q), color=c, fill_color=c, fill_opacity=.85, stroke_width=2).move_to([x, y, 0], aligned_edge=DOWN if s > 0 else UP))
            return out
        bars = always_redraw(hb)
        self.show([FadeIn(g), FadeIn(bars), FadeIn(txt("wheel", TX, C2).move_to([2.7, -.4, 0])), FadeIn(txt("body", TX, GOLD_).move_to([5.3, .55, 0]))])
        self.add(g, bars)
        t.at("So the total is zero", FadeIn(txt("sum = 0", 38, HC).move_to([4.0, 2.45, 0])), rt=.6)
        t.at("Now the motor starts", h.animate(rate_func=linear).set_value(1), w.animate(rate_func=lambda x: x * x).set_value(.3 + 5 * PI), b.animate(rate_func=lambda x: x * x).set_value(-.55 * PI), rt=5.5)
        t.do(w.animate(rate_func=linear).set_value(.3 + 11 * PI), b.animate(rate_func=linear).set_value(-1.2 * PI), rt=min(3.4, max(.5, t.remaining - .4)))
        self.stop(g, bars)

    def htot(self, y, size=92, x=0):
        return self.f([HV, "=", r"I\boldsymbol\omega", "+", r"\mathbf h"], {0: HC, 2: VEC, 4: C2}, size, (x, y, 0))

    def p_wheels_3(self, t):
        f = self.htot(1.0)
        self.show([FadeIn(txt("the momentum of the wheels", 38, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        t.at("as a small h", FadeIn(f[4]))
        t.at("because they spin relative", FadeIn(txt("spin relative to the body", TX, C2).move_to([3.6, -0.3, 0])))
        t.at("The total is then", FadeIn(f[:4]))
        t.at("for the complete spacecraft", FadeIn(txt("I: everything on board, wheels not spinning", 36, VEC).move_to([0, -1.7, 0])))

    def p_wheels_4(self, t):
        r = VGroup(tex(r"h_3 = 0.6", size=68, color=C2), tex(r"I_3\,\omega_3 = -0.6", size=68, color=VEC), tex(r"\omega_3 = \frac{-0.6}{3} = -0.2\ \mathrm{rad/s}", size=68), txt("about 11° per second", 36, GREY_B)).arrange(DOWN, buff=.45).move_to([0, 0.1, 0])
        self.show([], rt=.3)
        self.lines(t, (("we bring the wheel up", r[0]), ("The body has to make up", r[1]), ("that is minus zero point two", r[2]), ("eleven degrees per second", r[3])))
        t.at("you just stop the wheel", FadeIn(txt("wheel stops: body stops", 36, C2).move_to([0, -2.8, 0])))

    def eulw(self, y, size=80):
        m = MathTex(r"I\,\dot{\boldsymbol\omega}", "=", r"-\,\boldsymbol\omega\times(I\boldsymbol\omega", r"+\,\mathbf h", ")", r"-\,\dot{\mathbf h}", "+", TAU_, font_size=size).move_to([0, y, 0])
        for k, c in ((0, VEC), (2, HC), (3, C2), (4, HC), (5, C2), (7, TC)):
            m[k].set_color(c)
        return m

    def p_wheels_5(self, t):
        a, b = self.eul(1.8, 76), self.htot(0.3, 76)
        self.show([FadeIn(a)], rt=.7)
        t.at("only with the new total", FadeIn(b))
        f = self.eulw(-1.5, 88)
        t.at("Wherever H appeared", FadeIn(f[:3]), FadeIn(f[4]), FadeIn(f[6:]))
        t.at("That gives us two new parts", FadeIn(f[3]), FadeIn(f[5]))

    def p_wheels_6(self, t):
        f = self.eulw(1.4, 88)
        self.show([FadeIn(f)], rt=.7)
        t.do(Create(SurroundingRectangle(f[5], color=C2, stroke_width=5)), rt=.6)
        t.at("the handle that the controller pulls", FadeIn(txt("the handle of the controller", 40, C2).move_to([0, -0.5, 0])))
        t.at("Speed the wheel up", FadeIn(txt("wheel faster to one side: a push to the other side", 34).move_to([0, -1.6, 0])))

    def p_wheels_7(self, t):
        f = self.eulw(1.4, 88)
        self.show([FadeIn(f)], rt=.7)
        t.do(Create(SurroundingRectangle(f[3], color=C2, stroke_width=5)), rt=.6)
        t.at("easy to forget", FadeIn(txt("easy to forget", 40, C1).move_to([0, -0.4, 0])))
        t.at("as soon as the wheel has", FadeIn(txt("constant wheel speed + a turning body", 38, VEC).move_to([0, -1.5, 0])))

    def cross_pic(self, ans):
        v, ax = self.bodyax((-3.7, -0.7), 1.7)
        w = self.vec(v, [.9, 0, 0], VEC, OM, 1.0, 13, (0, -.55, 0))
        h = self.vec(v, [0, 0, 1.0], C2, r"\mathbf h", 1.0, 13, (.55, -.3, 0))
        p = self.vec(v, [0, 1.0, 0], TC, None, 1.0, 13)
        return v, ax, w, h, p

    def p_wheels_8(self, t):
        v, ax, w, h, p = self.cross_pic(False)
        self.show([FadeIn(ax), FadeIn(h)], rt=.6)
        t.at("turns slowly about axis one", FadeIn(w))
        t.at("What does the spacecraft feel", FadeIn(txt("a push? about which axis?", 36, VEC).move_to([3.1, 0.4, 0])))

    def p_wheels_9(self, t):
        v, ax, w, h, p = self.cross_pic(True)
        self.show([FadeIn(ax), FadeIn(h), FadeIn(w)], rt=.5)
        c = self.cols(((OM, VEC, [.1, 0, 0]), (r"\mathbf h", C2, [0, 0, .6]), (r"-\boldsymbol\omega\times\mathbf h", TC, [0, .06, 0])), 1.0, 2.35, 0.4, 52)
        t.do(FadeIn(c[0]), rt=.6)
        t.at("the wheel with zero point six", FadeIn(c[1]))
        t.at("so it lies along axis two", FadeIn(p))
        t.at("The result is plus zero", FadeIn(c[2]))
        t.at("you get pushed about axis two", FadeIn(txt("turn about 1, pushed about 2", 36, TC).move_to([3.2, -2.1, 0])))

    def p_wheels_10(self, t):
        self.show([], rt=.3)

        def split(y, k, name):
            x0, L = -2.2, 7.4
            g = VGroup(txt(name, 36, GREY_B).move_to([-4.6, y, 0]))
            for a, b, c, s in ((0, k, GOLD_, "body"), (k, 1, "#5fae57", "wheel")):
                r = Rectangle(width=L * (b - a), height=1.0, color=c, fill_color=c, fill_opacity=.45, stroke_width=4).move_to([x0 + L * a, y, 0], aligned_edge=LEFT)
                g.add(r, txt(s, TX).move_to(r))
            return g
        a, b = split(1.4, .7, "this course"), split(-0.3, .5, "main text")
        t.at("it splits the momentum", FadeIn(a), FadeIn(b))
        t.at("Both ways describe", FadeIn(txt("same total, same motion", 36, C2).move_to([0, -1.7, 0])))
        t.at("if you take the inertia from one", FadeIn(txt("never mix the two", 38, C1).move_to([0, -2.6, 0])))

    def hst(self, jump=False):
        g, P = self.chart((-6.0, -2.3), 6.8, 4.4, (0, 10), (-1.15, 1.25), None, "momentum (sketch)", 30)
        g.add(txt("time", 30, GREY_B).move_to(P(9.3, -1.0)))
        x = np.linspace(0, 10, 200)
        s = .85 / (1 + np.exp(-3 * (x - 3))) - 1.1 / (1 + np.exp(-3 * (x - 6.4)))
        d = .04 * x
        j = np.where(x > 8, .55, 0) if jump else 0 * x
        return VGroup(g, self.curve(P, x, s + j, GOLD_, 7), self.curve(P, x, d - s, GREEN, 7), self.curve(P, x, d + j, HC, 9))

    def p_wheels_11(self, t):
        g = self.hst()
        r = VGroup(txt("Hubble", 44, VEC, weight="BOLD"), txt("body: the gyros", 34, GOLD_), txt("wheels: their speed", 34, GREEN), txt("the sum", 38, HC)).arrange(DOWN, buff=.5, aligned_edge=LEFT).move_to([4.2, 0.4, 0])
        self.show([FadeIn(r[0]), FadeIn(g[0])])
        t.at("the momentum of the body", FadeIn(r[1]))
        t.at("the momentum of the wheels", FadeIn(r[2]))
        t.at("both change quickly", Create(g[1]), Create(g[2]), rt=1.8)
        t.at("But their sum can only", Create(g[3]), FadeIn(r[3]), rt=1.4)

    def p_wheels_12(self, t):
        g = self.hst(True)
        self.show([FadeIn(g[0]), FadeIn(g[3])], rt=.7)
        t.at("One of the sensors", FadeIn(txt("a sensor is wrong", 40, C1).move_to([4.2, 1.4, 0])))
        t.at("sent Hubble into a safe mode", FadeIn(txt("safe mode: 3 times", 38, VEC).move_to([4.2, 0.2, 0])))
        t.at("around the turn of the year", FadeIn(txt("late 2002, early 2003", 34, GREY_B).move_to([4.2, -0.7, 0])))

    def p_wheels_13(self, t):
        f = self.htot(1.4, 96)
        self.show([FadeIn(f)], rt=.7)
        t.at("They exchange it with the body", FadeIn(txt("an exchange, inside", 38, HC).move_to([0, 0.1, 0])))
        t.at("when their speed changes", FadeIn(tex(r"-\,\dot{\mathbf h}", size=84, color=C2).move_to([-3.0, -1.6, 0])))
        t.at("as soon as the body turns", FadeIn(tex(r"-\,\boldsymbol\omega\times\mathbf h", size=84, color=C2).move_to([3.0, -1.6, 0])))

    # ============================================================ 6 sphere
    def mv(self, o=(-3.3, -0.6), s=2.15, az=52, el=24):
        return View(az, el).at(o, s)

    def p_sphere_1(self, t):
        self.show([], rt=.3)
        t.at("without wheels and without a torque", FadeIn(self.f([TAU_, r"= \mathbf 0,\quad", r"\mathbf h", r"= \mathbf 0"], {0: TC, 2: C2}, 72, (0, 1.8, 0))))
        t.at("a beautiful picture", FadeIn(txt("one picture of all motions", 42, VEC).move_to([0, 0.4, 0])))
        t.at("the two things that stay", FadeIn(txt("length of H", 38, HC).move_to([-2.6, -1.2, 0])), FadeIn(txt("energy", 38, C2).move_to([2.6, -1.2, 0])))

    def p_sphere_2(self, t):
        v = self.mv()
        ball, *_, ax = self.smap(v)
        P = self.path([.55, .1, .8], 30)
        n = ValueTracker(0)
        h = self.tip(v, P, n, trail=2000)
        self.show([FadeIn(ax)])
        t.at("we watch the arrow H", FadeIn(h), rt=.6)
        self.add(h)
        t.at("We know that it wanders", n.animate(rate_func=linear).set_value(500), rt=3.6)
        t.at("Always at the same distance", FadeIn(ball), rt=.6)
        self.bring_to_front(h)
        t.at("That's a sphere", FadeIn(self.f([r"\lVert\mathbf H\rVert", "=", r"\text{constant}"], {0: HC}, 68, (3.5, 0.8, 0))), FadeIn(txt("a sphere", 42, VEC).move_to([3.5, -0.5, 0])), n.animate(rate_func=linear).set_value(900), rt=2.6)
        self.stop(h)

    def p_sphere_3(self, t):
        self.show([], rt=.3)
        a = MathTex("2T", "=", r"I_1\omega_1^2 + I_2\omega_2^2 + I_3\omega_3^2", font_size=76).move_to([0, 1.5, 0])
        a[2].set_color(VEC)
        t.at("the energy is one half", FadeIn(a))
        t.at("because H is moment times rate", FadeIn(self.f(["H_k", "=", r"I_k\,\omega_k"], {0: HC, 2: VEC}, 60, (0, 0.2, 0))))
        b = MathTex("T", "=", r"\frac12\left(", r"\frac{H_1^2}{I_1} + \frac{H_2^2}{I_2} + \frac{H_3^2}{I_3}", r"\right)", font_size=76).move_to([0, -1.5, 0])
        b[3].set_color(HC)
        t.at("Then you get H squared", FadeIn(b))

    def ellipsoid(self, v, T2, color=C2, fill=.3):
        """Outline and the three main ellipses of 2T = const in the space of H."""
        a = np.sqrt(T2 * np.array([1., 2, 3]))
        q = np.linspace(0, 2 * np.pi, 121)
        e1 = np.array([-np.sin(v.az), np.cos(v.az), 0])
        e2 = np.cross(v.toward, e1)
        U = np.outer(np.cos(q), e1) + np.outer(np.sin(q), e2)
        S = U * a ** 2 / np.sqrt((U ** 2 * a ** 2).sum(1))[:, None]
        g = VGroup(Polygon(*[v.p(p) for p in S[:-1]], color=color, fill_color=color, fill_opacity=fill, stroke_width=4))
        for i, j in ((0, 1), (1, 2), (0, 2)):
            P = np.zeros((121, 3))
            P[:, i], P[:, j] = a[i] * np.cos(q), a[j] * np.sin(q)
            ok = (P / a ** 2) @ v.toward > 0
            run = []
            for p, k in [*zip(P, ok), (None, False)]:
                if k:
                    run.append(v.p(p))
                    continue
                if len(run) > 1:
                    g.add(VMobject(color=color, stroke_width=4).set_points_as_corners(run))
                run = []
        return g, a

    def p_sphere_4(self, t):
        v = self.mv(s=1.45)
        g, a = self.ellipsoid(v, .8)
        ax = VGroup(*[Vec3(v, lambda i=i: (a[i] + .4) * np.eye(3)[i], AXES[i], BLAB[i], live=False, sw=5, base=lambda i=i: a[i] * np.eye(3)[i] * 0) for i in range(3)])
        c = Circle(1.45, color=C2, fill_color=C2, fill_opacity=.3, stroke_width=4).move_to(v.o)
        self.show([], rt=.3)
        t.at("it'd be a sphere again", FadeIn(c), rt=.7)
        t.at("so it's stretched", FadeOut(c), FadeIn(ax), FadeIn(g))
        t.at("It's longest along the axis", FadeIn(txt("longest: largest moment", 34, C3).move_to([3.5, 1.6, 0])))
        t.at("and shortest along the axis", FadeIn(txt("shortest: smallest moment", 34, C1).move_to([3.5, 0.8, 0])))
        t.at("it's called an ellipsoid", FadeIn(txt("ellipsoid", 44, C2, weight="BOLD").move_to([3.5, -0.8, 0])))

    LEV = 2 * .36                                                  # 2T of the example curve (H = 1): a loop around axis 1

    def level_curve(self, v, sw=9):
        k = 1 - self.LEV
        q = np.linspace(0, 2 * np.pi, 181)
        y, z = np.sqrt(k / .5) * np.cos(q), np.sqrt(k / (2 / 3)) * np.sin(q)
        return self.front(v, np.stack([np.sqrt(1 - y * y - z * z), y, z], 1), VEC, sw)

    def p_sphere_5(self, t):
        v = self.mv(s=1.75)
        ball, *_, ax = self.smap(v, reach=1.72)
        g, a = self.ellipsoid(v, self.LEV, fill=.35)
        self.show([FadeIn(ball), FadeIn(ax)], rt=.7)
        t.at("on the sphere", FadeIn(txt("sphere: the length", 36, HC).move_to([3.3, 1.8, 0])), rt=.6)
        t.at("on the ellipsoid", FadeIn(g), FadeIn(txt("ellipsoid: the energy", 36, C2).move_to([3.3, 1.0, 0])))
        c = self.level_curve(v)
        t.at("where the two surfaces cross", Create(c), FadeIn(txt("both: a curve", 40, VEC).move_to([3.3, -0.4, 0])), rt=1.4)
        T = 9
        P = self.path([np.sqrt(1 - (1 - self.LEV) / .5), np.sqrt((1 - self.LEV) / .5), 0], 40)
        n = ValueTracker(0)
        d = always_redraw(lambda: Dot(v.p(P[int(n.get_value())]), radius=.15, color=HC, fill_opacity=1 if P[int(n.get_value())] @ v.toward > 0 else 0))
        self.add(d)
        t.at("H runs along this curve", n.animate(rate_func=linear).set_value(1500), rt=4.5)
        self.stop(d)

    def p_sphere_6(self, t):
        v = self.mv()
        ball, g1, g3, sep, ax = self.smap(v)
        self.show([FadeIn(ball), FadeIn(ax), FadeIn(g1[2:4])], rt=.7)
        t.at("If we draw many of them", FadeIn(g1), FadeIn(g3), rt=1.6)
        t.at("Every line is one possible motion", FadeIn(txt("one line = one motion", 36).move_to([3.3, 1.8, 0])))
        t.at("Around the minor axis", g1.animate.set_stroke(width=7), FadeIn(txt("minor axis: loops", 36, "#ff8a80").move_to([3.3, 0.6, 0])))
        t.at("Around the major axis", g3.animate.set_stroke(width=7), FadeIn(txt("major axis: loops", 36, "#7fc4ff").move_to([3.3, -0.3, 0])))

    def p_sphere_7(self, t):
        v = self.mv((-3.1, -0.6), az=74)
        ball, g1, g3, sep, ax = self.smap(v, minor=(.06, .16, .28, .41, .46), major=(.012, .04, .08, .127, .15))
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(ax)], rt=.7)
        t.do(Create(Circle(.62, color=VEC, stroke_width=6).move_to(v.p([0, .98, 0]))), rt=.7)
        t.at("The lines come in, bend", FadeIn(txt("axis 2: no loops", 38, C2).move_to([3.3, 1.8, 0])))
        t.at("a peak and a valley", FadeIn(txt("axis 1 and 3: peak and valley", 34).move_to([3.3, 0.5, 0])))
        t.at("a mountain pass", FadeIn(txt("axis 2: a mountain pass", 36, VEC).move_to([3.3, -0.4, 0])))

    def p_sphere_8(self, t):
        v = self.mv((-3.1, -0.6), az=74)
        ball, g1, g3, sep, ax = self.smap(v)
        self.show([FadeIn(ball), FadeIn(g1.set_stroke(opacity=.55)), FadeIn(g3.set_stroke(opacity=.55)), FadeIn(ax)], rt=.5)
        t.do(Create(sep), rt=1.8)
        t.at("They separate the loops", FadeIn(txt("between the two kinds of loops", 32).move_to([3.3, 0.4, 0])))
        t.at("So they're called separatrices", FadeIn(txt("separatrix", 44, WHITE, weight="BOLD").move_to([3.3, 1.5, 0])))
        t.at("is what turned Explorer one", FadeIn(txt("crossed by Explorer 1", 36, VEC).move_to([3.3, -0.8, 0])))

    def p_sphere_9(self, t):
        v1, v2 = self.mv((-3.6, -0.2), 1.75), self.mv((3.4, -0.2), 1.75)
        k = 1 - self.LEV
        q = np.linspace(0, 2 * np.pi, 181)
        y, z = np.sqrt(k / .5) * np.cos(q), np.sqrt(k / (2 / 3)) * np.sin(q)
        P = np.stack([np.sqrt(1 - y * y - z * z), y, z], 1)
        a = np.sqrt(self.LEV / np.array([1., 2, 3]))               # the ellipsoid of the rate, 2T = sum I w^2
        W = P / [1, 2, 3]
        assert np.allclose((W ** 2 * [1, 2, 3]).sum(1), self.LEV)
        kk = 1.55
        el = View(52, 24).at((3.4, -0.2), 1.75 * kk)
        g = VGroup()
        e1 = np.array([-np.sin(el.az), np.cos(el.az), 0])
        e2 = np.cross(el.toward, e1)
        U = np.outer(np.cos(q), e1) + np.outer(np.sin(q), e2)
        S = U * a ** 2 / np.sqrt((U ** 2 * a ** 2).sum(1))[:, None]
        g.add(Polygon(*[el.p(p) for p in S[:-1]], color=GREY_B, fill_color="#2a2a18", fill_opacity=1, stroke_width=4))
        ok = (W * [1, 2, 3]) @ el.toward > 0
        assert ok.sum() > 90
        i0 = int(np.argmin(ok)) if not ok.all() else 0
        W2, ok2 = np.roll(W[:-1], -i0, 0), np.roll(ok[:-1], -i0)
        wc = VMobject(color=VEC, stroke_width=8).set_points_as_corners([el.p(p) for p in W2[ok2]])
        ball = self.smap(v1)[0]
        hc = self.front(v1, P, HC, 8)
        self.show([FadeIn(ball), FadeIn(hc), FadeIn(txt("path of H", 36, HC).move_to([-3.6, 2.4, 0]))])
        t.at("If you draw the path of omega", FadeIn(g), Create(wc), FadeIn(txt("path of the rate", 36, VEC).move_to([3.4, 2.4, 0])), rt=1.4)
        t.at("that's the polhode", FadeIn(txt("polhode", 44, VEC, weight="BOLD").move_to([3.4, -2.5, 0])))

    def p_sphere_10(self, t):
        f = MathTex(r"\frac{\lVert\mathbf H\rVert^2}{2\,T}", font_size=96).move_to([-3.6, 1.0, 0]).set_color(HC)
        self.show([], rt=.3)
        t.at("Take H squared", FadeIn(f))
        x = np.linspace(.4, 6.0, 2)
        ln = Line([.6, .6, 0], [6.2, .6, 0], color=GREY_B, stroke_width=5)
        e = VGroup(*[VGroup(Line([q, .35, 0], [q, .85, 0], color=c, stroke_width=7), txt(s, TX, c).move_to([q, -.15, 0])) for q, c, s in ((1.2, C1, "smallest"), (5.6, C3, "largest"))])
        t.at("The result has the unit", FadeIn(txt("a moment of inertia", TX, GREY_B).move_to([3.4, 1.9, 0])), FadeIn(ln))
        t.at("between the smallest and the largest", FadeIn(e))
        d = Dot([2.9, .6, 0], radius=.17, color=HC)
        t.at("This one number tells you", FadeIn(d))
        t.do(d.animate.shift(1.5 * RIGHT), rt=1.4)
        t.at("What you have to compare", FadeIn(txt("compare it with ... ?  a question of the lesson", 36, VEC).move_to([0, -2.0, 0])))

    def p_sphere_11(self, t):
        v = self.mv()
        ball, g1, g3, sep, ax = self.smap(v)
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(ax)], rt=.8)
        t.at("around the major axis", FadeIn(txt("loops: major and minor axis", 34).move_to([3.35, 0.9, 0])))
        t.at("never around the intermediate one", FadeIn(txt("never: intermediate axis", 36, C2).move_to([3.35, -0.1, 0])))

    # ============================================================ 7 stable
    def p_stable_1(self, t):
        n, g, v = self.nut((-3.2, 0.0), 1.6)
        self.stop(g)
        a, b, k, w = self.bk((3.2, 0.0), 1.5, 25, 20)
        self.stop(k)
        self.show([FadeIn(g), FadeIn(k)])
        t.at("no throw is perfect", FadeIn(txt("no throw is perfect", 40).move_to([0, 2.4, 0])))
        t.at("what happens to a small error", FadeIn(txt("What happens to a small error?", 42, VEC).move_to([0, -2.5, 0])))

    def p_stable_2(self, t):
        x = np.linspace(-1.7, 1.7, 40)
        o1, o2 = np.array([-3.5, -1.2, 0]), np.array([3.5, 1.0, 0])
        bowl = VMobject(color=GREY_B, stroke_width=9).set_points_smoothly([o1 + [q, .75 * q * q, 0] for q in x])
        hill = VMobject(color=GREY_B, stroke_width=9).set_points_smoothly([o2 + [q, -.75 * q * q, 0] for q in x])
        a, b = ValueTracker(0), ValueTracker(0)
        m1 = always_redraw(lambda: Dot(o1 + [a.get_value(), .75 * a.get_value() ** 2 + .28, 0], radius=.26, color=C2))
        m2 = always_redraw(lambda: Dot(o2 + [b.get_value(), -.75 * b.get_value() ** 2 + .28, 0], radius=.26, color=C1))
        self.show([FadeIn(txt("a marble", 38, GREY_B).move_to([0, 2.4, 0]))], rt=.5)
        t.at("In a bowl", FadeIn(bowl), FadeIn(m1), rt=.6)
        self.add(m1)
        t.at("it rolls back and forth", a.animate(rate_func=lambda s: np.sin(3 * TAU * s) * (1 - .3 * s)).set_value(.9), rt=3.0)
        t.at("On top of a ball", FadeIn(hill), FadeIn(m2), rt=.6)
        self.add(m2)
        t.at("and it's gone", b.animate(rate_func=lambda s: s ** 3).set_value(1.75), rt=1.6)
        self.stop(m1, m2)
        t.at("only one of them is stable", FadeIn(txt("stable", 40, C2).move_to([-3.5, -2.3, 0])), FadeIn(txt("unstable", 40, C1).move_to([3.5, -2.3, 0])))

    def run_on_map(self, t, h0, cue, end, rt, words, az=52, faint=.45):
        v = self.mv(az=az)
        ball, g1, g3, sep, ax = self.smap(v)
        for g in (g1, g3):
            g.set_stroke(opacity=faint)
        P = self.path(h0, end * .02 + 1)
        n = ValueTracker(0)
        h = self.tip(v, P, n, trail=5000)
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(ax)], rt=.7)
        return v, h, n, P

    def p_stable_3(self, t):
        v, h, n, P = self.run_on_map(t, [1, .16, .1], None, 1400, 6, None, az=30)
        t.at("Then H starts on a small loop", FadeIn(h), FadeIn(txt("near the minor axis", 36, "#ff8a80").move_to([3.35, 1.5, 0])), rt=.6)
        self.add(h)
        t.do(n.animate(rate_func=linear).set_value(1300), rt=5.0)
        t.at("The error doesn't grow", FadeIn(txt("the error stays small", 36, C2).move_to([3.35, 0.6, 0])))
        t.at("the same with the major axis", FadeIn(txt("same: the major axis", 36, "#7fc4ff").move_to([3.35, -0.6, 0])))
        self.stop(h)

    def p_stable_4(self, t):
        v, h, n, P = self.run_on_map(t, [.03, 1, .03], None, 1800, 6, None, az=62)
        t.at("close to the pass", FadeIn(h), FadeIn(txt("near the intermediate axis", 36, C2).move_to([3.35, 1.5, 0])), rt=.6)
        self.add(h)
        k = next(i for i in range(len(P)) if P[i][1] < -.99)
        t.at("The line leads you away", n.animate(rate_func=linear).set_value(k), FadeIn(txt("away, to the other end", 36, C1).move_to([3.35, 0.6, 0])), rt=4.5)
        t.at("it comes back again", n.animate(rate_func=linear).set_value(min(2 * k, 1800)), FadeIn(txt("and back", 36, VEC).move_to([3.35, -0.3, 0])), rt=2.2)
        self.stop(h)

    def p_stable_5(self, t):
        l = VGroup(txt("in space", 38, GREYN), arrow2([0, -1, 0], [0, 1, 0], HC, 13, .36)).arrange(DOWN, buff=.5).move_to([-3.4, 0.2, 0])
        q = np.array([3.4, -0.2, 0])
        r = VGroup(txt("on the body", 38, C2).move_to(q + [0, 2.0, 0]), Line(q + [0, -1.3, 0], q + [0, 1.3, 0], color=C2, stroke_width=5), DashedLine(q, q + [0, 1.1, 0], color=HC, stroke_width=9, dash_length=.18), arrow2(q, q + [0, -1.2, 0], HC, 13, .36))
        l.align_to(r, UP)
        self.show([FadeIn(l)], rt=.7)
        t.at("the opposite end of the axis", FadeIn(r))
        t.at("So what has the body done", FadeIn(txt("What has the body done?", 42, VEC).move_to([0, -2.4, 0])))

    def spin_box(self, k, o, s, n):
        """A box of the experiment; n: tracker of the time (s)."""
        v = View(30, 18).at(o, s)
        T, W, A = BOX[k]
        col = {"*": GOLD_, "+3": "#d9b866", "-3": "#4a6fa5"}
        col.update({f"+{k + 1}": "#5fae57", f"-{k + 1}": "#c9443c"})
        return Solid(v, lambda: A[min(int(round(n.get_value() / .02)), len(A) - 1)], box_faces((0, 0, 0), np.array([1.414, 1.0, .14]), col), 1.0)

    def p_stable_6(self, t):
        n = ValueTracker(6.3)
        g = self.spin_box(1, (-2.5, -0.6), 1.7, n)
        v = View(30, 18).at((-2.5, -0.6), 1.7)
        h = arrow2(v.p([1.2, -1.2, -.6]), v.p([1.2, -1.2, .9]), HC, 13, .36)
        hl = tex(HV, size=64, color=HC).next_to(h, LEFT, buff=.2)
        self.show([FadeIn(g), FadeIn(h), FadeIn(hl)], rt=.4)
        self.add(g)
        t.do(n.animate(rate_func=linear).set_value(15.7), rt=4.6)
        t.at("That's the flip", FadeIn(txt("the flip of the wing nut", 38, VEC).move_to([3.7, 1.2, 0])))
        t.at("has kept its direction", FadeIn(txt("H: never moved", 38, HC).move_to([3.7, 0.2, 0])), n.animate(rate_func=linear).set_value(22), rt=2.6)
        self.stop(g)

    def p_stable_7(self, t):
        n = ValueTracker(0)
        X = (-4.4, 0, 4.4)
        g = [self.spin_box(k, (X[k], 0.4), 1.15, n) for k in range(3)]
        nm = [txt(s, TX, c).move_to([X[k], -1.6, 0]) for k, (s, c) in enumerate((("minor axis", "#ff8a80"), ("intermediate axis", C2), ("major axis", "#7fc4ff")))]
        ck = always_redraw(lambda: tex(rf"t = {n.get_value():.0f}\ \mathrm{{s}}", size=56).move_to([4.4, 2.5, 0]))
        self.show([*[FadeIn(q) for q in g], FadeIn(VGroup(*nm))])
        self.add(*g)
        t.at("an error of one percent", FadeIn(txt("1 rad/s, error 1 %", 36, GREY_B).move_to([0, 2.5, 0])), FadeIn(ck), rt=.6)
        self.add(ck)
        t.at("After half a minute", n.animate(rate_func=linear).set_value(25), rt=6.5)
        self.stop(*g, ck)
        t.at("after eleven seconds", FadeIn(txt("flip at 11 s", 36, C1).move_to([0, -2.6, 0])))

    def p_stable_8(self, t):
        self.show([FadeIn(txt("error: 1 %", 48).move_to([-3.2, 0.9, 0]))], rt=.6)
        t.at("ten times smaller", GrowArrow(arrow2([-1.2, .9, 0], [1.0, .9, 0], WHITE)), FadeIn(txt("0.1 %", 48, C2).move_to([2.6, 0.9, 0])))
        t.at("Will it stay upright", FadeIn(txt("Will it stay upright?", 46, VEC).move_to([0, -1.0, 0])))

    def p_stable_9(self, t):
        x0, k = -3.4, .43
        g = VGroup()
        for i, (e, F, c) in enumerate((("1 %", F1[0], C1), ("0.1 %", F2[0], VEC), ("0.01 %", F3[0], C2))):
            y = 1.5 - 1.2 * i
            b = Rectangle(width=k * F, height=.75, color=c, fill_color=c, fill_opacity=.75, stroke_width=2).move_to([x0, y, 0], aligned_edge=LEFT)
            g.add(VGroup(txt(e, 36, c).move_to([-5.0, y, 0]), b, txt(f"{F:.0f} s", 36).next_to(b, RIGHT, buff=.2)))
        self.show([FadeIn(g[0]), FadeIn(txt("error, and time to the flip", 34, GREY_B).move_to([0, 2.5, 0]))], rt=.7)
        t.at("about four seconds", FadeIn(g[1]))
        t.at("the same time for every factor", FadeIn(g[2]))
        t.at("a smaller error buys you", FadeIn(txt("a little time, but not a safe spin", 38, VEC).move_to([0, -2.3, 0])))

    def p_stable_10(self, t):
        T, W, A = BOX[1]
        g, P = self.chart((-5.6, -1.9), 11.2, 3.8, (0, 56), (-1.15, 1.15), "56 s", None)
        c = self.curve(P, T[::10], A[::10, 1, 2], C2, 7)
        up, dn = txt("upright", TX).move_to(P(0, 1.0) + [-.0, .55, 0], aligned_edge=LEFT), txt("upside down", TX).move_to(P(40.5, -1.0))
        self.show([FadeIn(g), FadeIn(up), FadeIn(dn)], rt=.7)
        t.at("In the computed motion", Create(c), rt=2.4)
        F = [VGroup(DashedLine(P(x, -1.1), P(x, 1.15), color=C1, stroke_width=4), txt(f"{x:.0f} s", TX, C1).next_to(P(x, 1.15), UP, buff=.12)) for x in F1[:3]]
        t.at("at eleven seconds", FadeIn(F[0]), rt=.5)
        t.at("at thirty", FadeIn(F[1]), rt=.5)
        t.at("and at fifty", FadeIn(F[2]), rt=.5)
        t.at("it looks completely calm", FadeIn(txt("calm between the flips", 36, C2).move_to([0, -2.6, 0])))

    def p_stable_11(self, t):
        v = View(-90, 12).at((-3.2, -0.4), 2.0)
        a, b, g, v = self.bk((-3.2, -0.4), 2.0)
        self.stop(g)
        self.show([FadeIn(g)])

        def ax(d, L, c):
            d = np.array(d, float)
            p, q = v.p(-L * d), v.p(L * d)
            if np.linalg.norm(p - q) < 1.2:                        # straight towards the viewer
                return towards(v.p([0, 0, 0]), c, r=.24)
            return VGroup(DashedLine(p, q, color=c, stroke_width=6))
        r = [txt(s, 36, c).move_to([3.3, y, 0]) for s, c, y in (("easiest: the long side", "#ff8a80", 1.6), ("hardest: through the cover", "#7fc4ff", 0.6), ("middle: the short side", C2, -0.4))]
        t.at("The easiest axis runs", FadeIn(ax([0, 0, 1], .95, "#ff8a80")), FadeIn(r[0]))
        t.at("The hardest one goes", FadeIn(ax([0, 1, 0], .5, "#7fc4ff")), FadeIn(r[1]))
        t.at("And the one in the middle", FadeIn(ax([1, 0, 0], .85, C2)), FadeIn(r[2]))
        t.at("exactly this axis", FadeIn(txt("your throw!", 42, VEC).move_to([3.3, -1.7, 0])))

    def p_stable_12(self, t):
        e = self.eul(0.4, 84)[:3]
        self.show([FadeIn(e)], rt=.6)
        f = MathTex(r"\ddot\varepsilon", "=", "k", r"\,\varepsilon", font_size=96).move_to([0, 1.55, 0])
        f[2].set_color(VEC)
        t.at("Assume that the two other", FadeIn(txt("tiny × tiny = nothing", 36, GREY_B).move_to([0, 2.45, 0])), FadeOut(e))
        t.at("is a constant times the error", FadeIn(f))
        x = np.linspace(0, 6, 120)
        g1, P1 = self.chart((-5.8, -1.9), 4.4, 2.4, (0, 6), (-1.2, 1.2))
        g2, P2 = self.chart((1.4, -1.9), 4.4, 2.4, (0, 6), (-1.2, 1.2))
        t.at("If this constant pulls back", FadeIn(g1[1]), Create(self.curve(P1, x, .8 * np.cos(3 * x), C2, 7)), FadeIn(txt("pulls back: it swings", TX, C2).move_to([-3.6, 0.85 - .05, 0])))
        z = x[x < 4.6]
        t.at("If it pushes away", FadeIn(g2[1]), Create(self.curve(P2, z, .05 * np.cosh(.8 * z) , C1, 7)), FadeIn(txt("pushes away: it grows", TX, C1).move_to([3.6, 0.8, 0])))
        t.at("is derivation D three", FadeIn(txt("the sign: derivation D3", 34, VEC).move_to([0, -2.7, 0])))

    def p_stable_13(self, t):
        g = VGroup(*[VGroup(txt(a, 42, c), txt(b, 42, d)).arrange(RIGHT, buff=.7) for a, c, b, d in (("major axis", "#7fc4ff", "safe", WHITE), ("minor axis", "#ff8a80", "safe", WHITE), ("intermediate axis", C2, "unstable", C1))])
        for k, m in enumerate(g):
            m[0].move_to([-0.4, 1.4 - 1.2 * k, 0], aligned_edge=RIGHT)
            m[1].move_to([0.6, 1.4 - 1.2 * k, 0], aligned_edge=LEFT)
        self.show([FadeIn(txt("a rigid body", 40, GREY_B).move_to([0, 2.5, 0]))], rt=.5)
        self.lines(t, (("safely about its major axis", g[0]), ("and about its minor axis", g[1]), ("The intermediate axis is", g[2])))

    # ============================================================ 8 energy
    def expl(self, o, s=1.5, roll=0.0, fl=0.0):
        a, b = ValueTracker(roll), ValueTracker(fl)
        v = View(18, 16).at(o, s)
        return a, b, pencil(v, lambda: R2(a.get_value()) @ R1(b.get_value())), v

    def p_energy_1(self, t):
        a, b, p, v = self.expl((-3.0, -0.2), 1.7)
        self.show([FadeIn(p)])
        self.add(p)
        t.do(a.animate(rate_func=linear).set_value(6), rt=3.0)
        t.at("we've just said that the minor", FadeIn(txt("minor axis: safe", 40, "#ff8a80").move_to([3.8, 1.2, 0])))
        t.at("So why did it end up", FadeIn(txt("Why a flat spin?", 42, VEC).move_to([3.8, 0.0, 0])), b.animate(rate_func=linear).set_value(-1.5 * PI), rt=3.0)
        self.stop(p)

    def p_energy_2(self, t):
        a, b, p, v = self.expl((-3.4, 0.4), 1.5, .4)
        self.stop(p)
        self.show([FadeIn(p)], rt=.7)
        self.lines(t, (("Antennas bend", txt("antennas bend", 36).move_to([3.6, 1.9, 0])), ("fuel sloshes in the tanks", txt("fuel sloshes", 36).move_to([3.6, 1.1, 0]))))
        t.at("a bit of energy turns into heat", GrowArrow(arrow2([3.6, .65, 0], [3.6, -.35, 0], C1)), FadeIn(txt("heat", 42, C1).move_to([3.6, -0.8, 0])))
        t.at("goes down, very slowly", FadeIn(txt("energy T: goes down", 38, C2).move_to([3.6, -1.9, 0])))

    def p_energy_3(self, t):
        self.show([FadeIn(txt("energy T: goes down", 44, C2).move_to([0, 1.0, 0]))], rt=.6)
        t.at("Does that go down", FadeIn(txt("angular momentum H: ?", 44, HC).move_to([0, -0.4, 0])))

    def p_energy_4(self, t):
        v = self.mv()
        ball, g1, g3, sep, ax = self.smap(v)
        self.show([FadeIn(txt("inside: H stays", 38, HC).move_to([3.3, 1.7, 0]))], rt=.5)
        t.at("we stay on the same sphere", FadeIn(ball), FadeIn(ax), FadeIn(txt("same sphere", 38).move_to([3.3, 0.7, 0])))
        t.at("But the energy is falling", FadeIn(txt("energy falls", 38, C2).move_to([3.3, -0.3, 0])))
        t.at("from one contour line to the next", LaggedStart(*[FadeIn(m) for m in [*g1[::2], *g3[::2][::-1]]], lag_ratio=.35), FadeIn(txt("from line to line", 38, VEC).move_to([3.3, -1.3, 0])), rt=2.0)

    def p_energy_5(self, t):
        f = MathTex("T", "=", r"\frac{H^2}{2\,I}", font_size=88).move_to([-4.2, 0.8, 0])
        f[2].set_color(HC)
        self.show([FadeIn(txt("a clean spin about one axis", 38, GREY_B).move_to([0, 2.5, 0]))], rt=.6)
        t.at("is H squared, divided", FadeIn(f))
        t.at("a small moment means a lot", FadeIn(txt("small moment, large energy", TX, GREY_B).move_to([-3.6, -1.2, 0])))
        for x, h, c, s, val, cue in ((1.6, .5, "#ff8a80", "minor", "0.50", "zero point five zero"), (3.7, .25, C2, "interm.", "0.25", "zero point two five"), (5.8, 1 / 6, "#7fc4ff", "major", "0.17", "zero point one seven")):
            t.at(cue, FadeIn(self.bar(x, -1.9, 7.2 * h, c, s, val, 1.1)), rt=.8)

    def p_energy_6(self, t):
        v = self.mv(az=38)
        ball, g1, g3, sep, ax = self.smap(v)
        for g in (g1, g3):
            g.set_stroke(opacity=.4)
        n = ValueTracker(0)
        h = self.tip(v, LOSS, n, trail=9000)
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(ax), FadeIn(txt("minor axis: the peak", 36, "#ff8a80").move_to([3.35, 1.9, 0]))], rt=.6)
        t.at("the bottom of the valley", FadeIn(txt("major axis: the valley", 36, "#7fc4ff").move_to([3.35, 1.1, 0])), FadeIn(h), rt=.6)
        self.add(h)
        t.at("If you lose energy", n.animate(rate_func=linear).set_value(int(N_SEP * .97)), rt=max(4.0, min(9.0, t.remaining - 1.2)))
        t.do(FadeIn(txt("the wobble grows", 36, VEC).move_to([3.35, -0.4, 0])), rt=.6)
        self.stop(h)

    def p_energy_7(self, t):
        v = self.mv(az=58)
        ball, g1, g3, sep, ax = self.smap(v)
        for g in (g1, g3):
            g.set_stroke(opacity=.35)
        n = ValueTracker(int(N_SEP * .97))
        h = self.tip(v, LOSS, n, trail=1500)
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(sep), FadeIn(ax), FadeIn(h)], rt=.6)
        self.add(h)
        t.do(n.animate(rate_func=linear).set_value(min(N_SEP + 900, len(LOSS) - 1)), FadeIn(txt("across the separatrix", 36).move_to([3.35, 1.6, 0])), rt=4.0)
        t.at("losing energy helps", n.animate(rate_func=linear).set_value(len(LOSS) - 1), FadeIn(txt("the loops get smaller", 36, C2).move_to([3.35, 0.7, 0])), rt=5.0)
        self.stop(h)
        t.at("A flat spin", FadeIn(txt("pencil: a flat spin", 40, VEC).move_to([3.35, -0.8, 0])))

    def p_energy_8(self, t):
        a, b, p, v = self.expl((-2.8, 0.0), 1.8, .4)
        self.show([FadeIn(p)])
        self.add(p)
        t.do(b.animate(rate_func=linear).set_value(-2 * PI), rt=3.5)
        self.stop(p)
        t.at("its four wire antennas", FadeIn(txt("four flexible wires", 40, C1).move_to([3.9, 0.8, 0])))
        t.at("that was enough", FadeIn(txt("that was enough", 40).move_to([3.9, -0.2, 0])))

    def p_energy_9(self, t):
        g = Grid([[r"I", r"1", r"\to\ 3"], [r"\omega", r"1", r"\to\ 1/3"], [r"T", r"1", r"\to\ 1/3"]], size=72, dx=2.9, dy=1.25)
        self.stop(g)
        m = VGroup(*[g.row(k) for k in range(3)]).move_to([0, 0.2, 0])
        m[1].set_color(VEC), m[2].set_color(C2)
        self.show([FadeIn(txt("H stays the same", 38, HC).move_to([0, 2.45, 0]))], rt=.6)
        t.at("three times as large", FadeIn(m[0]))
        t.at("three times more slowly", FadeIn(m[1]))
        t.at("only one third of its energy", FadeIn(m[2]))
        t.at("The rest has become heat", FadeIn(txt("two thirds: heat", 38, C1).move_to([0, -2.6, 0])))

    def shapes(self):
        v1, v2 = View(20, 20).at((-3.6, -0.2), 1.35), View(20, 24).at((3.6, -0.2), 1.35)
        p = Solid(v1, lambda: np.eye(3), cylinder_faces(2, .28, .28, -1.2, 1.2, ["#dfe4ea", "#dfe4ea", "#8a94a1", "#dfe4ea"]), live=False)
        d = Solid(v2, lambda: np.eye(3), cylinder_faces(2, 1.15, 1.15, -.3, .3, ["#c9a24a", "#c9a24a", "#2f5fb3", "#c9a24a"], 24), live=False)
        ar = VGroup(turn_arrow(v1, [0, 0, 1], .5, 1.45), turn_arrow(v2, [0, 0, 1], .7, .75))
        return p, d, ar

    def p_energy_10(self, t):
        p, d, ar = self.shapes()
        self.show([FadeIn(p), FadeIn(d), FadeIn(ar)])
        t.at("which shape would you give it", FadeIn(txt("Which shape?", 46, VEC).move_to([0, -2.5, 0])))

    def p_energy_11(self, t):
        p, d, ar = self.shapes()
        self.show([FadeIn(p), FadeIn(d), FadeIn(ar)], rt=.6)
        t.at("less like a pencil", FadeOut(p), FadeOut(ar[0]), VGroup(d, ar[1]).animate.shift(7.0 * LEFT))
        r = [txt(s, 36, c).move_to([3.4, y, 0]) for s, c, y in (("spin about the major axis", "#7fc4ff", 1.6), ("already in the valley", WHITE, 0.7), ("losing energy: a help", C2, -0.2), ("dampers on purpose", VEC, -1.1))]
        self.lines(t, (("spins about the major axis", r[0]), ("at the bottom of the valley", r[1]), ("It's a help", r[2]), ("put special dampers on board", r[3])))

    def p_energy_12(self, t):
        v = self.mv(az=74, el=8, s=2.05)
        ball, g1, g3, sep, ax = self.smap(v)
        for g in (g1, g3):
            g.set_stroke(opacity=.4)
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(sep), FadeIn(ax)], rt=.8)
        c = VEC
        e = [arrow2(v.p([.1, .97, s * .2]), v.p([.1, .72, s * .8]), c, 11, .32) for s in (1, -1)]
        t.at("fall to either end", GrowArrow(e[0]), GrowArrow(e[1]))
        r = [txt(s, 36, q).move_to([3.35, y, 0]) for s, q, y in (("two possible ends", VEC, 1.4), ("it depends on the moment", WHITE, 0.4), ("so control the damping", C2, -0.6))]
        self.lines(t, (("pointing in one direction", r[0]), ("depends on the exact moment", r[1]), ("control the damping carefully", r[2])))

    def p_energy_13(self, t):
        self.show([FadeIn(txt("energy: lost", 44, C2).move_to([-3.2, 1.2, 0]))], rt=.7)
        t.at("it keeps its angular momentum", FadeIn(txt("H: kept", 44, HC).move_to([3.2, 1.2, 0])))
        t.at("only the spin about the major", FadeIn(txt("in the long run: only the major axis", 44, VEC).move_to([0, -0.6, 0])))

    # ============================================================ recap
    def p_recap_1(self, t):
        n, g, v = self.nut((-2.6, 0.0), 1.9, 6.0)
        self.show([FadeIn(self.sky(18, 3, (-6.6, 1.0, -3.0, 2.7))), FadeIn(g)], rt=.6)
        self.add(g)
        t.do(n.animate(rate_func=linear).set_value(16), rt=6.5)
        self.stop(g)
        t.at("about its intermediate axis", FadeIn(txt("intermediate axis", 40, C2).move_to([4.0, 0.6, 0])))

    def p_recap_2(self, t):
        self.show([FadeIn(txt("the way we came", 38, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        a = self.f([r"\dot{\mathbf H}_N", "=", TAU_], {0: HC, 2: TC}, 72, (-3.4, 1.0, 0))
        b = MathTex("+", OM + r"\times\mathbf H", font_size=72).move_to([3.0, 1.0, 0]).set_color(HC)
        f = self.eul(-1.2, 100)
        self.lines(t, (("A torque changes the angular", a), ("we have to add omega cross", b), ("Inertia times omega dot", f)))

    def p_recap_3(self, t):
        f = self.htot(1.5, 84)
        self.show([FadeIn(f)], rt=.7)
        t.at("the wheels act through", FadeIn(self.f([r"-\,\dot{\mathbf h}", r"\qquad", r"-\,\boldsymbol\omega\times\mathbf h"], {0: C2, 2: C2}, 72, (0, 0.1, 0))))
        t.at("you solve with the full matrix", FadeIn(txt("solve with the full matrix", 36).move_to([-3.3, -1.7, 0])))
        t.at("you check the whole arrow", FadeIn(txt("check the whole arrow H", 36, HC).move_to([3.3, -1.7, 0])))

    def p_recap_4(self, t):
        v = self.mv(az=62)
        ball, g1, g3, sep, ax = self.smap(v)
        self.show([FadeIn(ball), FadeIn(g1), FadeIn(g3), FadeIn(sep), FadeIn(ax)], rt=.8)
        r = [txt(s, 36, c).move_to([3.35, y, 0]) for s, c, y in (("peak and valley: stable", WHITE, 1.2), ("the pass: unstable", C1, 0.3), ("energy lost: major axis", "#7fc4ff", -0.9))]
        self.lines(t, (("Peak and valley are stable", r[0]), ("the pass is not", r[1]), ("if energy is lost", r[2])))

    def p_recap_5(self, t):
        r = column(*[txt(f"{k}   {s}", 36) for k, s in enumerate(("derivations D3 and D4", "the functions of lesson 2", "the notebook: flip the box"), 1)], buff=.6).move_to([0, 0.9, 0])
        for m in r:
            m[0].set_color(VEC)
        self.show([FadeIn(txt("your turn", 38, GREY_B).move_to([0, 2.45, 0]))], rt=.6)
        self.lines(t, (("The two derivations are", r[0]), ("Then you write the functions", r[1]), ("in the notebook you can", r[2])))
        t.at("write down when you expect", FadeIn(txt("first write down your guess for the flip", 38, VEC).move_to([0, -1.9, 0])))

    def p_recap_6(self, t):
        v = View(20, 24).at((-3.2, -0.3), 1.6)
        d = Solid(v, lambda: np.eye(3), cylinder_faces(2, 1.15, 1.15, -.3, .3, ["#c9a24a", "#c9a24a", "#2f5fb3", "#c9a24a"], 24), live=False)
        self.show([FadeIn(d), FadeIn(turn_arrow(v, [0, 0, 1], .7, .75))])
        r = [txt(s, 38, c).move_to([3.4, y, 0]) for s, c, y in (("Next: lesson 3", VEC, 1.6), ("two equal moments", WHITE, 0.6), ("an exact solution", WHITE, -0.2), ("a push, and a surprise", C1, -1.0))]
        self.lines(t, (("two equal moments", [FadeIn(r[0]), FadeIn(r[1])]), ("we can write it down exactly", r[2]), ("when you push it", r[3])))
