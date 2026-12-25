"""m03.L2 - Classical orbital elements: the pictures.

The words are in L2_orbital_elements.script.md. Each method ``p_<chapter>_<n>``
draws one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

Examiner rule: this lecture does not show which sign test fixes the quadrant of
an angle, the order of the three matrices of A_PN, the radial velocity
(derivation D3), the flight-path angle (D4) or a more precise way to compute the
inclination, and it does not answer the check-yourself questions. The picture of
the two places with the same cosine has no velocity arrows on purpose.

Orbits are drawn to scale. Sources: L2_orbital_elements.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

# ---------------------------------------------------------------------------- numbers
EXA = Conic(12000 * (1 - .25 ** 2), .25)                             # the example of the lecture
ANG = (60, 30, 50)                                                  # i, Omega, omega
NU = 70 * D
EX3 = InSpace(EXA, *ANG)
R0, V0 = EX3.at(NU) * RE, EX3.vel(NU)
assert np.allclose(np.round(R0), [-6732, 1295, 7773]) and np.allclose(np.round(V0, 2), [-4.95, -4.02, -1.75])
H0 = np.cross(R0, V0)
N0 = np.cross([0, 0, 1], H0)
E0 = np.cross(V0, H0) / MU - unit(R0)
EN = V0 @ V0 / 2 - MU / np.linalg.norm(R0)
assert round(EN, 1) == -16.6 and round(-MU / 2 / EN) == 12000 and np.isclose(np.linalg.norm(E0), .25)
assert round(H0[2], -2) == 33500 and round(np.linalg.norm(H0), -3) == 67000 and np.isclose(H0[2] / np.linalg.norm(H0), .5)
assert round(N0[0] / np.linalg.norm(N0), 3) == .866
assert np.isclose(unit(N0) @ unit(E0), np.cos(50 * D)) and np.isclose(unit(E0) @ unit(R0), np.cos(70 * D)) and round(np.cos(70 * D), 2) == .34
assert np.isclose(np.cos(70 * D), np.cos(290 * D)) and 19000 < np.linalg.norm(EXA.pos(NU) - EXA.pos(290 * D)) < 19500
assert np.cos(1e-6) == .9999999999995 and 4e-5 < abs(np.arccos(np.cos(1e-6)) / 1e-6 - 1) < 5e-5
# the push of 1 cm/s along the track of an almost circular orbit
_c = InSpace(Conic(7000 * (1 - 1e-12), 1e-6), 50, 40, 30)
_r, _v = _c.at(110 * D) * RE, _c.vel(110 * D)
_v = _v + 1e-5 * unit(_v)
_e = np.cross(_v, np.cross(_r, _v)) / MU - unit(_r)
W2 = np.degrees(np.arctan2(_e @ _c.M, _e @ _c.N))
assert round(W2) == 118 and round(140 - W2) == 22 and round(2 * 7000e3 * 1e-6) == 14
ISS_I = 51.6

NC, WC, IC = "#ffb35c", "#5fd7c8", HC                                # node, argument of periapsis, inclination
R_, V_, H_, E_, N_ = r"\mathbf r", r"\mathbf v", r"\mathbf h", r"\mathbf e", r"\mathbf n"
EL = (("a", RC, "size"), ("e", VEC, "shape"), ("i", IC, "tilt of the plane"), (r"\Omega", NC, "node"), (r"\omega", WC, "lowest point"), (r"\nu", WHITE, "satellite"))
XYZ = (r"\hat{\mathbf x}", r"\hat{\mathbf y}", r"\hat{\mathbf z}")
AX_, AY_, AZ_ = np.eye(3)
C3D, S3D = (-3.3, -.4), 1.12


class Lecture(OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):

    # ============================================================ shared pictures
    def view(self, c=C3D, s=S3D, az=-12, el=22):
        return View(az, el).at(c, s)

    def xview(self, s=S3D):
        """A view in which the x axis can be seen well."""
        return self.view(s=s, az=-32, el=28)

    def sky(self, v, i=60.0, O=30.0, w=50.0, orb=EXA, nu=None, equator=True, plane=True, path=True, node=False, per=False, arcs="", h=False, radius=False, turn=0.0, k=1.2):
        """The Earth, the plane of the equator, the plane of an orbit and the angles. Angles in degrees; arcs: any of 'i', 'O', 'w', 'n', 'u'."""
        q = InSpace(orb, i, O, w)
        big = 2.3 if orb is EXA else 1.25 * orb.p / RE
        g = VGroup()
        eq = self.plate(v, AZ_, 1.0, big, LAND, .28) if equator else ()
        pl = self.plate(v, q.H, 1.0, big, HC, .24) if plane else ()
        g.add(*[p[0] for p in (eq, pl) if p], self.globe(v.o, v.s, v, turn), *[p[1] for p in (eq, pl) if p])
        if path:
            g.add(self.space_path(v, q.curve(), GREY_A, 6))
        if node:
            g.add(self.ray(v, q.N, -big, big, NC, 5), Dot(v.p(orb.r(-w * D) / RE * q.N), radius=.12, color=NC))
        if per:
            g.add(self.ray(v, q.P, 1.0, orb.rp / RE, WC, 5), Dot(v.p(q.at(0)), radius=.12, color=WC))
        if h:
            g.add(arrow2(v.o, v.p(1.9 * q.H), HC, 9, .28))
        if "i" in arcs and i > 2:
            g.add(self.fan3(v, q.E, AZ_, i * D, 1.45, IC))
        if "O" in arcs and O > 1:
            g.add(self.fan3(v, AX_, AY_, O * D, 1.6, NC))
        if "w" in arcs and w > 1:
            g.add(self.fan3(v, q.N, q.M, w * D, 1.22, WC))
        if "n" in arcs and nu:
            g.add(self.fan3(v, q.P, q.Q, nu, 1.22, WHITE))
        if "u" in arcs:
            g.add(self.fan3(v, q.N, q.M, w * D + nu, 1.22, VEC))
        if nu is not None:
            p, d = q.at(nu), v.raw(q.vel(nu))
            if radius:
                g.add(arrow2(v.o, v.p(p), RC, 7, .22))
            if not (p @ v.toward < 0 and np.linalg.norm(p - (p @ v.toward) * v.toward) < 1):
                g.add(sat(v.p(p), k, np.arctan2(d[1], d[0])))
        return g

    def axes(self, v, L=2.0, which="xyz", labels=True, size=48):
        """The axes x, y, z of the frame of the Earth."""
        g = VGroup()
        for k, d in enumerate(np.eye(3)):
            if "xyz"[k] in which:
                a = arrow2(v.p(d if k != 1 else 1.0 * d), v.p(L * d), GREY_A, 6, .22)
                g.add(a)
                if labels:
                    m = tex(XYZ[k], size=size, color=GREY_A)
                    place_label(m, v.p(L * d), v.raw(d), .12)
                    g.add(m)
        return g

    def lab3(self, v, P, s, color, size=48, d=None):
        m = tex(s, size=size, color=color)
        return m.move_to(v.p(np.asarray(P, float)) + (np.array([*d, 0]) if d is not None else 0))

    def table(self, on=(0, 1, 2, 3, 4, 5), vals=None, at=(3.7, -.35), dy=.78, words=True, size=52):
        """The six elements, one below the other. Rows that are not in ``on`` are left out."""
        g = VGroup()
        for k in on:
            s, c, w = EL[k]
            y = at[1] + (2.5 - k) * dy
            m = tex(s, size=size, color=c)
            m.move_to([at[0] - 2.1, y, 0])
            r = VGroup(m)
            if vals:
                r.add(txt(vals[k], 38).move_to([at[0] - 1.3, y, 0], aligned_edge=LEFT))
            elif words:
                r.add(txt(w, 36, c).move_to([at[0] - 1.3, y, 0], aligned_edge=LEFT))
            g.add(r)
        return g

    VALS = ("12 000 km", "0.25", "60°", "30°", "50°", "70°")

    def digits(self, get, at, d=0, size=40, color=WHITE):
        """A number that runs."""
        m = DecimalNumber(get(), num_decimal_places=d, font_size=size, color=color, group_with_commas=False)
        m.add_updater(lambda z: z.set_value(get()).move_to([*at, 0], aligned_edge=RIGHT))
        return m.move_to([*at, 0], aligned_edge=RIGHT)

    def state_nums(self, f, at=(3.4, 0), color=None, size=44, dy=.72):
        """Position and velocity of the example orbit as running numbers. f: tracker, fraction of the period."""
        q = lambda: EXA.nu(f.get_value())
        g = VGroup()
        for k in range(6):
            y = at[1] + (2.5 - k) * dy
            c = color or (RC if k < 3 else VC)
            get = (lambda k=k: EX3.at(q())[k] * RE) if k < 3 else (lambda k=k: EX3.vel(q())[k - 3])
            g.add(tex((r"x", r"y", r"z", r"v_x", r"v_y", r"v_z")[k], size=48, color=c).move_to([at[0] - 1.7, y, 0]),
                  self.digits(get, (at[0] + .75, y), 0 if k < 3 else 2, size),
                  txt("km" if k < 3 else "km/s", 32, GREY_B).move_to([at[0] + 1.0, y, 0], aligned_edge=LEFT))
        return g

    def flying(self, v, f, **kw):
        return always_redraw(lambda: self.sky(v, nu=EXA.nu(f.get_value()), **kw))

    F0 = EXA.frac(NU)

    # ============================================================ opening
    def p_open_1(self, t):
        f = ValueTracker(self.F0)
        box = RoundedRectangle(width=6.6, height=5.0, corner_radius=.25, color=GREY_B, fill_color="#10141b", fill_opacity=1, stroke_width=6).move_to([2.9, -.2, 0])
        self.show([FadeIn(box), FadeIn(T("control centre", 2.9, 1.85, 34, GREY_B))], rt=.6)
        t.at("where their satellite is", FadeIn(T("Where is it?", -4.0, 1.4, 48, VEC)))
        n = self.state_nums(f, (2.8, -.5), size=46, dy=.68)
        t.at("they read out six numbers", FadeIn(n))
        t.at("Three for the position", Indicate(VGroup(*n[:9]), color=RC, scale_factor=1.04))
        t.at("three for the velocity", Indicate(VGroup(*n[9:]), color=VC, scale_factor=1.04))
        self.add(n)
        t.at("And when you're done", f.animate(rate_func=linear).set_value(self.F0 + .004), rt=2.2)
        t.at("already wrong", FadeIn(T("already wrong", -4.0, -.6, 46, RED)), f.animate(rate_func=linear).set_value(self.F0 + .008), rt=1.6)
        self.stop(n)

    def p_open_2(self, t):
        on = On(Conic(RE + 400, 0), (-3.4, -.3), 2.1 / RE)
        f = ValueTracker(.06)
        s = self.fly(on, f, 1.1)
        self.show([FadeIn(self.globe(on.o, 2.1)), FadeIn(on.path(GREY_D, 4)), FadeIn(s)], rt=.6)
        self.add(s)
        t.at("seven kilometres every second", FadeIn(T("more than 7 km", 3.4, .9, 44, VC)), FadeIn(T("every second", 3.4, .2, 40)), f.animate(rate_func=linear).set_value(.3), rt=2)
        t.at("it's somewhere else", f.animate(rate_func=linear).set_value(.62), rt=2.6)
        self.stop(s)

    def p_open_3(self, t):
        a = RoundedRectangle(width=12.4, height=2.5, corner_radius=.15, color=GREY_B, fill_color="#10141b", fill_opacity=1, stroke_width=4).move_to([0, .7, 0])
        self.show([HD("a data set from the American military")], rt=.6)
        t.at("a data set from", FadeIn(a))
        cells = ("51.6190", "13.3340", "0005770", "102.5680", "257.5950", "15.5911")
        r2_ = VGroup(*[txt(s, 31) for s in cells]).arrange(RIGHT, buff=.36).move_to([0, .25, 0])
        r1 = Line([-5.7, 1.3, 0], [5.7, 1.3, 0], color=GREY_D, stroke_width=22)
        t.at("It has two lines", FadeIn(r1), FadeIn(r2_))
        t.at("most of it is about the orbit", Indicate(r2_, color=VEC, scale_factor=1.03))
        t.at("something about the orbit that doesn't change", FadeIn(T("numbers that don't change all the time", 0, -1.5, 42, VEC)))

    def p_open_4(self, t):
        v = self.view((0, -.9), .72)
        f = ValueTracker(0)
        s = self.flying(v, f, plane=False, equator=False, k=1.0)
        self.show([FadeIn(txt("What stays the same?", 56, VEC).move_to([0, 2.2, 0])), FadeIn(s)])
        self.add(s)
        t.go("satellite never stops")
        self.play(f.animate(rate_func=linear).set_value(.5), run_time=1.6)
        self.stop(s)

    def p_open_5(self, t):
        v = self.view()
        self.show([FadeIn(self.sky(v, equator=False, plane=False))], rt=.7)
        t.at("The vector h", FadeIn(self.sky(v, equator=False, h=True)), FadeIn(self.lab3(v, 2.15 * EX3.H, H_, HC)), FadeIn(VGroup(tex(H_, size=60, color=HC).move_to([1.6, 1.4, 0]), txt("the plane", 40).move_to([2.4, 1.4, 0], aligned_edge=LEFT))))
        t.at("The eccentricity vector", FadeIn(arrow2(v.p(EX3.P), v.p(EX3.at(0)), VEC, 9, .24)), FadeIn(VGroup(tex(E_, size=60, color=VEC).move_to([1.6, .3, 0]), txt("the lowest point", 40).move_to([2.4, .3, 0], aligned_edge=LEFT))))
        t.at("And the energy", FadeIn(VGroup(tex(r"\varepsilon", size=60, color=RC).move_to([1.6, -.8, 0]), txt("the size", 40).move_to([2.4, -.8, 0], aligned_edge=LEFT))))

    def six_boxes(self, y=0.3, w=1.45):
        g = VGroup()
        for k, (s, c, _) in enumerate(EL):
            x = (k - 2.5) * 1.95
            g.add(VGroup(RoundedRectangle(width=w, height=w, corner_radius=.18, color=c, stroke_width=5), tex(s, size=76, color=c)).move_to([x, y, 0]))
        return g

    def p_open_6(self, t):
        g = self.six_boxes()
        self.show([HD("classical orbital elements")], rt=.6)
        t.at("five simple numbers", *[FadeIn(m) for m in g[:5]], FadeIn(T("they describe the orbit", -.98, -1.3, 38, GREY_A)))
        t.at("a sixth one", FadeIn(g[5]), FadeIn(T("where", 4.875, -1.3, 38, GREY_A)))

    def p_open_7(self, t):
        self.goals(t, ["the vectors h and e", "the dot product: the angle between vectors", "elementary rotations: one turn, one axis"], ["The two vectors h and e", "The dot product", "the elementary rotations"], "what you need from before", 40)

    def p_open_8(self, t):
        self.goals(t, ["explain the six elements with a picture", "from position and velocity, and back", "circles, and orbits above the equator"], ["Explain each of the six", "Compute them from position", "say what to do with a circle"], "after this lecture, you can", 40)

    # ============================================================ 1 two ways
    def p_six_1(self, t):
        self.show([HD("the state")], rt=.6)
        r = colv(["x", "y", "z"], size=64, color=RC).move_to([-2.4, .3, 0])
        v = colv(["v_x", "v_y", "v_z"], size=64, color=VC).move_to([2.4, .3, 0])
        t.at("Three coordinates for the position", FadeIn(r), FadeIn(T("position", -2.4, -1.5, 38, RC)))
        t.at("three for the velocity", FadeIn(v), FadeIn(T("velocity", 2.4, -1.5, 38, VC)))
        t.at("the equation of motion does the rest", FadeIn(T("the equation of motion does the rest", 0, -2.6, 36, GREY_A)))

    def p_six_2(self, t):
        self.show([FadeIn(T("a computer loves this", -3.4, 2.3, 36, GREY_B))], rt=.6)
        r = Grid([["-6732"], ["1295"], ["7773"]], size=64, color=RC).move_to([-4.3, -.1, 0])
        t.at("Here is a satellite", FadeIn(r), FadeIn(txt("km", 40).next_to(r, RIGHT, buff=.3)))
        self.lines(t, [("Is its orbit round", T("round, or long and thin?", 3.0, 1.2, 38)), ("over the poles", T("over the poles?", 3.0, .2, 38)), ("close to the equator", T("close to the equator?", 3.0, -.8, 38)), ("You can't see it", T("you can't see it", 3.0, -2.1, 42, VEC))])

    def p_six_3(self, t):
        g, ar = self.flow([("measure", "$" + R_ + r",\ " + V_), ("elements",), ("What kind", "of orbit?")], .4, (GREY_A, VEC, WHITE), 3.2, 38)
        self.show([HD("what a person wants to know")], rt=.6)
        t.at("Measurements usually give you", FadeIn(g[0]))
        t.at("a person who has to make a decision", FadeIn(g[2]))
        t.at("what kind of orbit it is", FadeIn(ar), FadeIn(g[1]))

    def p_six_4(self, t):
        self.show([HD("with your hands")], rt=.6)
        x = (-5.0, -1.7, 1.7, 5.0)
        t.at("how big it is", FadeIn(self.span((x[0] - 1.1, .2), (x[0] + 1.1, .2), RC)), FadeIn(T("how big", x[0], -1.6, 38, RC)))
        t.at("if it's round or long", FadeIn(Ellipse(2.4, 1.3, color=VEC, stroke_width=7).move_to([x[1], .2, 0])), FadeIn(T("round or long", x[1], -1.6, 38, VEC)))
        v = self.view((x[2], .1), .62)
        pl = self.plate(v, EX3.H, 0.02, 2.0, HC, .5)
        t.at("hold one hand flat and tilt it", FadeIn(VGroup(*pl)), FadeIn(T("how it lies", x[2], -1.6, 38, HC)))
        t.at("point with a finger", FadeIn(arrow2([x[3] - .1, -.7, 0], [x[3] + .35, .55, 0], WHITE, 10, .3)), FadeIn(sat([x[3] + .45, .95, 0], 1.6, .5)), FadeIn(T("here", x[3], -1.6, 38)))

    def p_six_5(self, t):
        self.show([HD("the six elements")], rt=.6)
        g = self.six_boxes(.5)
        t.at("Two numbers for the size", FadeIn(g[0]), FadeIn(g[1]), FadeIn(T("size and shape", -3.9, -1.0, 36, GREY_A)))
        t.at("Three angles for how", FadeIn(g[2]), FadeIn(g[3]), FadeIn(g[4]), FadeIn(T("how it lies in space", .98, -1.0, 36, GREY_A)))
        t.at("And one angle for the place", FadeIn(g[5]), FadeIn(T("satellite", 4.875, -1.0, 36, GREY_A)))

    def p_six_6(self, t):
        v = self.view()
        f = ValueTracker(self.F0)
        s = self.flying(v, f)
        tb = self.table((0, 1, 2, 3, 4), self.VALS)
        self.show([FadeIn(s)], rt=.7)
        self.add(s)
        t.at("five of these six numbers", FadeIn(tb), f.animate(rate_func=linear).set_value(self.F0 + .15), rt=1.6)
        y = -.35 - 2.5 * .78
        n = VGroup(tex(r"\nu", size=52).move_to([1.6, y, 0]), self.digits(lambda: np.degrees(EXA.nu(f.get_value())) % 360, (3.3, y), 0, 50), txt("°", 38).move_to([3.4, y + .05, 0], aligned_edge=LEFT))
        t.at("Only the last one moves", FadeIn(n), rt=.4)
        self.play(f.animate(rate_func=linear).set_value(self.F0 + .3), run_time=1.2)
        self.add(n)
        t.at("your friend could give you", f.animate(rate_func=linear).set_value(self.F0 + .75), rt=4)
        self.stop(s, n)

    def p_six_7(self, t):
        self.show([FadeIn(txt("6 numbers  and  6 numbers", 56).move_to([0, 1.0, 0])), FadeIn(txt("an accident?", 50, VEC).move_to([0, -.3, 0]))])

    def two_boxes(self, y=.4):
        a = VGroup(RoundedRectangle(width=4.2, height=2.3, corner_radius=.2, color=GREY_A, stroke_width=5), VGroup(tex(R_ + r",\ " + V_, size=72), txt("state", 38, GREY_A)).arrange(DOWN, buff=.3)).move_to([-4.2, y, 0])
        b = VGroup(RoundedRectangle(width=4.6, height=2.3, corner_radius=.2, color=VEC, stroke_width=5), VGroup(tex(r"a\ e\ i\ \Omega\ \omega\ \nu", size=64, color=VEC), txt("elements", 38, VEC)).arrange(DOWN, buff=.3)).move_to([4.0, y, 0])
        up = arrow2([-1.9, y + .4, 0], [1.5, y + .4, 0], WHITE, 9, .3)
        dn = arrow2([1.5, y - .4, 0], [-1.9, y - .4, 0], WHITE, 9, .3)
        return a, b, up, dn

    def p_six_8(self, t):
        a, b, up, dn = self.two_boxes()
        self.show([FadeIn(a), FadeIn(b)], rt=.6)
        t.at("the same information", FadeIn(T("the same information", 0, -1.7, 42)))
        t.at("from one to the other", GrowArrow(up))
        t.at("and back", GrowArrow(dn))

    def p_six_9(self, t):
        a, b, up, dn = self.two_boxes(.9)
        self.show([FadeIn(a), FadeIn(b)], rt=.6)
        self.lines(t, [("made for the computer", T("for the computer", -4.2, -.9, 38, GREY_A)), ("made for people", T("for people", 4.0, -.9, 38, VEC)), ("five stand still", T("5 stand still, 1 moves", 3.8, -1.8, 38))])

    # ============================================================ 2 the frame
    def p_frame_1(self, t):
        self.show([], rt=.4)
        a = ValueTracker(0)
        c = np.array([-3.4, -.4, 0])
        t.at("Two of the six", FadeIn(self.table((0, 1), at=(4.0, -.9))))
        on = lambda: On(EXA, c, 1.0 / RE, a.get_value())
        g = always_redraw(lambda: VGroup(self.globe(on().o, 1.0), on().path(GREY_A, 6)))
        t.at("The semi major axis", FadeIn(g))
        self.add(g)
        t.at("it doesn't matter how the orbit lies", a.animate.set_value(2.2), rt=2.2)
        self.stop(g)

    def p_frame_2(self, t):
        c = np.array([-.6, -1.4, 0])
        self.show([FadeIn(Dot(c, radius=.1)), FadeIn(arrow2(c, c + 3.2 * np.array([np.cos(70 * D), np.sin(70 * D), 0]), VEC, 10, .3))], rt=.6)
        t.at("turn by thirty degrees", FadeIn(txt("30°", 56, VEC).move_to([1.9, 1.2, 0])))
        t.at("thirty degrees from where", FadeIn(txt("from where?", 48).move_to([-3.6, .6, 0])))
        t.at("a plane and a direction", FadeIn(T("we need a plane and a direction", 0, -2.5, 40, GREY_A)))

    def eq_plate(self, v, r=2.3):
        return self.plate(v, AZ_, 1.0, r, LAND, .4)

    def p_frame_3(self, t):
        v = self.view((-2.9, -.7), 1.25)
        b, fr = self.eq_plate(v, 2.2)
        gl = self.globe(v.o, v.s, v)
        self.show([FadeIn(gl)], rt=.6)
        b.set_z_index(-1)
        t.at("we take the equator", FadeIn(self.fan3(v, AX_, AY_, TAU, 1.005, VEC, 6)), FadeIn(T("the equator", 3.4, .6, 42, VEC)))
        t.at("goes on and on into space", FadeIn(b), FadeIn(fr))
        z = self.axes(v, 2.1, "z")
        t.at("stands the axis of the Earth", FadeIn(z))
        t.at("through the North Pole", FadeIn(T("z: through the North Pole", 3.4, -.4, 38, GREY_A)))

    def p_frame_4(self, t):
        v = self.view((-2.9, -.7), 1.25)
        b, fr = self.eq_plate(v, 2.2)
        a = ValueTracker(-20 * D)

        def make():
            q = a.get_value()
            d = np.array([np.cos(q), np.sin(q), 0])
            g = VGroup(b, self.globe(v.o, v.s, v, q), fr)
            g.add(self.space_path(v, [np.cos(x) * d + np.sin(x) * AZ_ for x in np.linspace(-PI / 2, PI / 2, 40)], TC, 6, .999))
            g.add(self.space_path(v, [x * d for x in np.linspace(1, 2.2, 30)], TC, 8))
            return g
        g = always_redraw(make)
        self.show([FadeIn(g), FadeIn(self.axes(v, 2.1, "z"))], rt=.7)
        self.add(g)
        t.at("the line to Greenwich", FadeIn(T("Greenwich", 3.4, 1.2, 40, TC)))
        t.at("turns with the Earth", FadeIn(T("turns once per day", 3.4, .4, 38, TC)), a.animate(rate_func=linear).set_value(140 * D), rt=2)
        t.at("The orbit doesn't", a.animate(rate_func=linear).set_value(300 * D), rt=2)
        t.at("that stands still", FadeIn(T("we need one that stands still", 3.5, -1.2, 34, VEC)))
        self.stop(g)

    def p_frame_5(self, t):
        v = self.view((-1.7, -.5), 1.0, -20, 22)
        b, fr = self.plate(v, AZ_, 1.0, 3.1, LAND, .35)
        eps = 23.5 * D
        S = lambda q: 3.0 * (np.cos(q) * AX_ + np.sin(q) * (np.cos(eps) * AY_ + np.sin(eps) * AZ_))
        a = ValueTracker(-62 * D)
        sun = always_redraw(lambda: Circle(.27, color="#ffd24a", fill_color="#ffd24a", fill_opacity=1).move_to(v.p(S(a.get_value()))))
        self.show([FadeIn(b), FadeIn(self.globe(v.o, v.s, v)), FadeIn(fr), FadeIn(self.axes(v, 1.9, "z")), FadeIn(T("not to scale", 5.3, -2.85, TS, GREY_B))], rt=.7)
        t.at("around the twenty first of March", FadeIn(self.space_path(v, [S(q) for q in np.linspace(0, TAU, 120)], "#ffd24a", 4)), FadeIn(sun))
        self.add(sun)
        t.at("the Sun crosses the equator", a.animate.set_value(0), rt=2)
        t.at("first day of spring", FadeIn(T("first day of spring", 4.3, 1.9, 38, "#ffd24a")))
        t.at("The direction from the Earth", FadeIn(arrow2(v.p(AX_), v.p(2.65 * AX_), VEC, 10, .3)))
        t.at("vernal equinox", FadeIn(T("vernal equinox", 4.3, 1.1, 42, VEC)))
        t.at("our x axis", FadeIn(tex(XYZ[0], size=60, color=VEC).move_to(v.p(1.8 * AX_) + [-.35, -.35, 0])))
        self.stop(sun)

    def eci(self, c=(-3.0, -.6), s=1.2):
        v = self.view(c, s)
        b, fr = self.eq_plate(v, 2.0)
        return v, VGroup(b, self.globe(v.o, v.s, v), fr)

    def p_frame_6(self, t):
        v, g = self.eci()
        self.show([FadeIn(g), FadeIn(self.axes(v, 2.1, "xz"))], rt=.7)
        t.at("ninety degrees further", FadeIn(self.axes(v, 2.1, "y")))
        t.at("Its origin is in the centre", FadeIn(T("origin: centre of the Earth", 3.6, 1.3, 36)))
        t.at("it doesn't turn with the Earth", FadeIn(T("doesn't turn with the Earth", 3.6, .5, 34)))
        t.at("it's called E C I", FadeIn(T("ECI", 3.6, -.8, 64, VEC)))
        t.at("Earth centred inertial", FadeIn(T("Earth-centred inertial", 3.6, -1.7, 38, VEC)))

    def p_frame_7(self, t):
        self.show([FadeIn(txt("The axis and the equinox move", 44).move_to([0, 1.2, 0])), FadeIn(txt("a little, very slowly.", 44).move_to([0, .4, 0]))], rt=.8)
        t.at("We leave that for lesson four", FadeIn(txt("lesson 4", 46, VEC).move_to([0, -1.0, 0])))

    def p_frame_8(self, t):
        v, g = self.eci()
        self.show([FadeIn(g)], rt=.7)
        t.at("The z axis goes", FadeIn(self.axes(v, 2.1, "z")), FadeIn(T("z: North Pole", 3.6, 1.2, 40)))
        t.at("the x axis points", FadeIn(self.axes(v, 2.1, "x")), FadeIn(T("x: vernal equinox", 3.6, .3, 40)))
        t.at("the frame doesn't turn", FadeIn(self.axes(v, 2.1, "y")), FadeIn(T("it doesn't turn", 3.6, -.6, 40, VEC)))

    # ============================================================ 3 the plane
    def live_sky(self, v, tr, **kw):
        return always_redraw(lambda: self.sky(v, **{k: x.get_value() for k, x in tr.items()}, **kw))

    def deg_of(self, a, at, sym, color, size=60):
        y = at[1]
        g = VGroup(tex(sym + " =", size=size, color=color).move_to([at[0] - .75, y, 0]), self.digits(lambda: a.get_value(), (at[0] + 1.05, y), 0, size, color), tex(r"^\circ", size=size, color=color).move_to([at[0] + 1.22, y + .12, 0]))
        return g

    def p_plane_1(self, t):
        v = self.view()
        i, O = ValueTracker(0), ValueTracker(0)
        s = self.live_sky(v, dict(i=i, O=O), path=False)
        self.show([FadeIn(s)], rt=.8)
        self.add(s)
        t.at("this is our start position", FadeIn(T("along the equator", 3.4, 1.4, 38, HC)))
        t.at("into any position that we like", i.animate.set_value(65), O.animate.set_value(140), rt=2.2)
        t.at("we need only two angles", FadeIn(T("only two angles", 3.4, .4, 44, VEC)), i.animate.set_value(0), O.animate.set_value(30), rt=2)
        self.stop(s)

    def p_plane_2(self, t):
        v = self.view()
        i = ValueTracker(0)
        s = self.live_sky(v, dict(i=i), path=False, arcs="i")
        self.show([FadeIn(s)], rt=.6)
        self.add(s)
        t.at("We lift the plate", i.animate.set_value(50), rt=2)
        t.at("is called the inclination", FadeIn(T("inclination", 3.4, .8, 52, IC)))
        n = self.deg_of(i, (3.4, -.6), "i", IC, 76)
        t.at("Its symbol is i", FadeIn(n))
        self.stop(s, n)

    def p_plane_3(self, t):
        self.show([HD("the inclination of three orbits")], rt=.6)
        for x, i, cue, lab, sub in ((-4.5, 0, "always flies above", "0°", "above the equator"), (0, 90, "With ninety degrees", "90°", "over both poles"), (4.5, ISS_I, "the Space Station", "52°", "Space Station")):
            v = self.view((x, .1), .82)
            g = self.sky(v, i, 0, 0, orb=Conic(1.55 * RE, 0), equator=False)
            t.at(cue, FadeIn(g), FadeIn(T(lab, x, -1.95, 46, IC)), FadeIn(T(sub, x, -2.6, 34)))
        t.go("degrees of latitude")

    def p_plane_4(self, t):
        self.show([FadeIn(tex(r"i > 90^\circ\ ?", size=110, color=VEC).move_to([0, .4, 0]))])

    def p_plane_5(self, t):
        v = self.view(s=1.05)
        i, f = ValueTracker(60), ValueTracker(0)
        orb = Conic(1.7 * RE, 0)
        s = always_redraw(lambda: self.sky(v, i.get_value(), 30, 0, orb, TAU * f.get_value(), h=True, equator=False))
        n = self.deg_of(i, (3.4, .9), "i", IC, 72)
        self.show([FadeIn(s), FadeIn(self.axes(v, 2.2, "z")), FadeIn(n)], rt=.7)
        self.add(s, n)
        t.at("h knows in which direction", f.animate(rate_func=linear).set_value(1), rt=3)
        t.at("h points to the south", i.animate.set_value(120), rt=1.5)
        t.at("against the rotation of the Earth", f.animate(rate_func=linear).set_value(1.7), rt=2)
        t.at("This is called retrograde", FadeIn(T("retrograde", 3.4, -.4, 48, VEC)))
        t.at("one hundred eighty degrees", i.animate.set_value(180), rt=1.4)
        t.at("it flies backwards", f.animate(rate_func=linear).set_value(2.4), rt=1.6)
        self.stop(s, n)

    def p_plane_6(self, t):
        v = self.view()
        f = ValueTracker(EXA.frac(-85 * D) - 1)
        s = self.flying(v, f)
        kw = dict(nu=None)
        self.show([FadeIn(s)], rt=.7)
        self.add(s)
        t.at("cuts the equator in a line", FadeIn(self.ray(v, EX3.N, -2.3, 2.3, NC, 6)))
        nd, nu_ = -50 * D, 130 * D
        t.at("Once on its way to the north", f.animate(rate_func=linear).set_value(EXA.frac(-50 * D) - 1), FadeIn(Dot(v.p(EX3.at(nd)), radius=.13, color=NC)), rt=1.4)
        t.at("on its way to the south", f.animate(rate_func=linear).set_value(EXA.frac(130 * D)), FadeIn(Dot(v.p(EX3.at(nu_)), radius=.13, color=GREY_A)), rt=1.8)
        self.stop(s)
        p = v.p(EX3.at(nd))
        t.at("It's the ascending node", FadeIn(T("ascending node", 3.4, .3, 44, NC)), FadeIn(arrow2([1.4, -.1, 0], p + [.25, .1, 0], NC, 7, .24)))

    def p_plane_7(self, t):
        v = self.xview()
        O = ValueTracker(1)
        self.show([FadeIn(self.sky(v)), FadeIn(self.axes(v, 3.1, "x"))], rt=.7)
        s = always_redraw(lambda: self.fan3(v, AX_, AY_, O.get_value() * D, 1.7, NC, 9))
        t.at("from the x axis", FadeIn(s))
        self.add(s)
        t.at("to the ascending node", FadeIn(self.ray(v, EX3.N, 1, 2.3, NC, 6)), O.animate.set_value(30), rt=1.2)
        self.stop(s)
        t.at("the right ascension of the ascending node", FadeIn(self.words(["right ascension of", "the ascending node"], [3.5, 1.2, 0], 38)))
        t.at("People say R A A N", FadeIn(T("RAAN", 3.5, -.1, 48, NC)))
        t.at("a capital omega", FadeIn(tex(r"\Omega", size=100, color=NC).move_to([3.5, -1.4, 0])))

    def p_plane_8(self, t):
        v = self.xview()
        O = ValueTracker(30)
        s = self.live_sky(v, dict(O=O), node=True, arcs="O")
        self.show([FadeIn(s), FadeIn(self.axes(v, 3.1, "x"))], rt=.7)
        self.add(s)
        t.at("The tilt of the plate", FadeIn(T("i = 60° stays", 3.4, 1.0, 40, IC)))
        n = self.deg_of(O, (3.4, -.3), r"\Omega", NC, 68)
        t.at("turns around the axis", FadeIn(n), rt=.4)
        self.play(O.animate.set_value(190), run_time=2.6)
        self.add(n)
        t.at("a coin that wobbles", O.animate.set_value(330), rt=2.4)
        self.stop(s, n)

    def p_plane_9(self, t):
        v = self.view(s=1.0)
        self.show([FadeIn(self.sky(v, path=False))], rt=.7)
        z = self.axes(v, 2.3, "z")
        h = VGroup(arrow2(v.p(unit(EX3.H)), v.p(2.2 * EX3.H), HC, 9, .28), self.lab3(v, 2.5 * EX3.H, H_, HC, 56))
        n = VGroup(arrow2(v.p(EX3.N), v.p(2.2 * EX3.N), NC, 9, .28), self.lab3(v, 2.45 * EX3.N, N_, NC, 56))
        t.at("perpendicular to z", FadeIn(z))
        t.at("perpendicular to h", FadeIn(h))
        t.at("that's a cross product", FadeIn(n))
        m = self.num([N_, "=", XYZ[2], r"\times", H_], {0: NC, 4: HC}, 92, (3.6, .5))
        t.at("the node vector is z cross h", FadeIn(m))

    def p_plane_10(self, t):
        self.show([HD("two dot products")], rt=.6)
        a = self.num([r"\cos i", "=", r"\frac{h_z}{h}"], {0: IC}, 84, (-3.3, .3))
        b = self.num([r"\cos\Omega", "=", r"\frac{n_x}{n}"], {0: NC}, 84, (3.3, .3))
        t.at("The cosine of the inclination", FadeIn(a), FadeIn(T("between z and h", -3.3, -1.5, 36, GREY_A)))
        t.at("the cosine of omega", FadeIn(b), FadeIn(T("between x and n", 3.3, -1.5, 36, GREY_A)))

    def p_plane_11(self, t):
        v = self.xview()
        i, O = ValueTracker(0), ValueTracker(30)
        s = self.live_sky(v, dict(i=i, O=O), arcs="iO", node=True, path=False)
        self.show([FadeIn(s), FadeIn(self.axes(v, 3.1, "x"))], rt=.6)
        self.add(s)
        t.at("The inclination tilts it", i.animate.set_value(60), FadeIn(VGroup(tex("i", size=84, color=IC).move_to([1.7, .9, 0]), txt("tilts the plane", 40).move_to([2.3, .9, 0], aligned_edge=LEFT))), rt=1.4)
        t.at("And omega turns it", O.animate.set_value(80), FadeIn(VGroup(tex(r"\Omega", size=76, color=NC).move_to([1.7, -.4, 0]), txt("turns the plane", 40).move_to([2.3, -.4, 0], aligned_edge=LEFT))), rt=1.8)
        self.stop(s)

    # ============================================================ 4 inside the plane
    F2, K2 = (-2.9, -.45), 1.05 / RE

    def flat2(self, w=50.0, nu=None, arcs="", node=True, disc=True, per=True, c=None, k=None, radius=False, fade=GREY_A):
        """The orbit seen from straight above its plane. The node is on the right."""
        on = On(EXA, c or self.F2, k or self.K2, w * D)
        u = on.k * RE
        g = VGroup()
        if disc:
            g.add(Circle(2.45 * u, color=HC, fill_color=HC, fill_opacity=.18, stroke_width=0).move_to(on.o))
        if node:
            g.add(DashedLine(on.o, on.o + [2.75 * u, 0, 0], color=NC, stroke_width=6), Dot(on.at(-w * D), radius=.12, color=NC))
        g.add(self.globe(on.o, u, View(0, 90)), on.path(fade, 6))
        if per:
            g.add(Line(on.o + u * unit(on.at(0) - on.o), on.at(0), color=WC, stroke_width=6), Dot(on.at(0), radius=.13, color=WC))

        def arc(a0, a1, r, col, s):
            q = np.linspace(a0, a1, 40)
            A = VMobject(color=col, stroke_width=8).set_points_as_corners([on.o + r * u * np.array([np.cos(x), np.sin(x), 0]) for x in q])
            m = (a0 + a1) / 2
            g.add(A)
            if s and a1 - a0 > .35:
                g.add(tex(s, size=60, color=col).move_to(on.o + (r * u - .32) * np.array([np.cos(m), np.sin(m), 0])))
        if "w" in arcs:
            arc(0, w * D, 1.2, WC, r"\omega")
        if "n" in arcs:
            arc(w * D, w * D + nu, 1.2, WHITE, r"\nu")
        if "u" in arcs:
            arc(0, w * D + nu, 1.2, VEC, "u")
        if nu is not None:
            if radius:
                g.add(arrow2(on.o, on.at(nu), RC, 8, .26))
            d = on.dir(nu)
            g.add(sat(on.at(nu), 1.3, np.arctan2(d[1], d[0])))
        return g

    def p_inside_1(self, t):
        w = ValueTracker(0)
        s = always_redraw(lambda: self.flat2(w.get_value(), node=False))
        self.show([FadeIn(Circle(2.45 * 1.05, color=HC, fill_color=HC, fill_opacity=.18, stroke_width=0).move_to([*self.F2, 0])), FadeIn(T("the plane, seen from above", 3.5, 2.2, 34, HC))], rt=.7)
        t.at("we draw the ellipse", FadeIn(s))
        self.add(s)
        t.at("we can still turn the ellipse", w.animate.set_value(230), rt=3)
        t.at("one more angle", FadeIn(T("one more angle", 3.5, .3, 44, VEC)))
        self.stop(s)

    def p_inside_2(self, t):
        self.show([FadeIn(self.flat2(per=False))], rt=.6)
        a = ValueTracker(0)
        on = On(EXA, self.F2, self.K2, 50 * D)
        f = always_redraw(lambda: VGroup(self.flat2(per=False, nu=(a.get_value() - 50) * D), VMobject(color=WC, stroke_width=8).set_points_as_corners([on.o + 1.3 * np.array([np.cos(x), np.sin(x), 0]) for x in np.linspace(0, max(a.get_value(), 1) * D, 40)])))
        t.at("ascending node", FadeIn(f), FadeIn(T("start: ascending node", 3.6, 1.3, 38, NC)))
        self.add(f)
        t.at("until we reach the lowest point", a.animate(rate_func=linear).set_value(50), FadeIn(T("end: lowest point", 3.6, .6, 38, WC)), rt=1.4)
        self.stop(f)
        t.at("the argument of periapsis", FadeIn(T("argument of periapsis", 3.6, -.7, 40)))
        t.at("a small omega", FadeIn(tex(r"\omega", size=100, color=WC).move_to([3.6, -1.7, 0])))

    def p_inside_3(self, t):
        self.show([FadeIn(self.flat2(arcs="w"))], rt=.7)
        o = np.array([*self.F2, 0])
        P = np.array([np.cos(50 * D), np.sin(50 * D), 0])
        t.at("The node vector points", FadeIn(arrow2(o, o + [2.5, 0, 0], NC, 10, .3)), FadeIn(tex(N_, size=60, color=NC).move_to(o + [2.45, -.42, 0])))
        t.at("The eccentricity vector points", FadeIn(arrow2(o, o + 2.3 * P, VEC, 10, .3)), FadeIn(tex(E_, size=60, color=VEC).move_to(o + 2.65 * P)))
        t.at("the cosine of small omega", FadeIn(self.num([r"\cos\omega", "=", r"\frac{" + N_ + r"\cdot" + E_ + r"}{n\,e}"], {0: WC}, 84, (3.7, .2))))

    def p_inside_4(self, t):
        self.show([FadeIn(tex(r"\omega = 90^\circ\ ?", size=100, color=WC).move_to([0, .9, 0])), FadeIn(txt("Where is it low and fast?", 46).move_to([0, -.7, 0]))])

    def p_inside_5(self, t):
        v = self.view()
        q = InSpace(EXA, 60, 30, 90)
        self.show([FadeIn(self.sky(v, w=90, node=True))], rt=.7)
        t.at("crossed the equator", FadeIn(self.lab3(v, q.at(-90 * D), r"\Omega", NC, 52, (.62, -.42))))
        t.at("a quarter of the way", FadeIn(self.fan3(v, q.N, q.M, 90 * D, 1.22, WC, 9)))
        t.at("the northernmost place", FadeIn(Dot(v.p(q.at(0)), radius=.14, color=WC)), FadeIn(T("lowest point in the north", 3.5, 1.3, 38, WC)))
        t.at("low and fast", FadeIn(T("north: low and fast", 3.5, .2, 38)))
        t.at("high and slow", FadeIn(T("south: high and slow", 3.5, -.6, 38)))

    def p_inside_6(self, t):
        self.show([FadeIn(self.flat2())], rt=.6)
        t.at("The true anomaly, nu", FadeIn(self.flat2(nu=NU, arcs="n", radius=True)), FadeIn(T("true anomaly", 3.6, 1.9, 42)))
        t.at("Its cosine is the dot product", FadeIn(self.num([r"\cos\nu", "=", r"\frac{" + E_ + r"\cdot" + R_ + r"}{e\,r}"], {}, 84, (3.7, 0))))

    def p_inside_7(self, t):
        v = self.xview(s=1.0)
        tb = self.table(at=(3.9, -.35))
        circ = InSpace(Conic(EXA.a, 0), 0, 0)
        gl = self.sky(v, plane=False, path=False)
        self.show([FadeIn(gl), FadeIn(self.axes(v, 3.1, "x"))], rt=.7)
        c0 = self.space_path(v, circ.curve(), GREY_A, 6)
        t.at("The semi major axis gives", FadeIn(tb[0]), FadeIn(c0))
        e, i, O, w = ValueTracker(0), ValueTracker(0), ValueTracker(0), ValueTracker(0)
        lv = always_redraw(lambda: self.sky(v, i.get_value(), O.get_value(), w.get_value(), Conic(EXA.a * (1 - e.get_value() ** 2), max(e.get_value(), 1e-6)), equator=False, plane=False, per=e.get_value() > .05))
        t.at("The eccentricity gives", FadeIn(tb[1]), FadeOut(c0), FadeIn(lv), rt=.4)
        self.add(lv)
        self.play(e.animate.set_value(.25), run_time=.9)
        t.at("The inclination tilts", FadeIn(tb[2]), i.animate.set_value(60), rt=1.3)
        t.at("Capital omega turns", FadeIn(tb[3]), O.animate.set_value(30), rt=1.3)
        t.at("Small omega turns", FadeIn(tb[4]), w.animate.set_value(50), rt=1.3)
        self.stop(lv)
        t.at("nu puts the satellite", FadeIn(tb[5]), FadeIn(sat(v.p(EX3.at(NU)), 1.3, .2)))

    def p_inside_8(self, t):
        f = ValueTracker(.02)
        v = self.view((0, -.6), .8)
        s = self.flying(v, f, equator=False, k=1.0)
        n = self.state_nums(f, (-4.6, -.5), size=44)
        self.show([FadeIn(s)], rt=.6)
        self.add(s)
        t.at("Look at the numbers for position", FadeIn(n), rt=.5)
        self.play(f.animate(rate_func=linear).set_value(.12), run_time=1.0)
        self.add(n)
        t.at("All six are running", f.animate(rate_func=linear).set_value(.3), rt=1.8)
        tb = self.table((0, 1, 2, 3, 4), self.VALS, (5.3, -.5), .72)
        y = -.5 - 2.5 * .72
        m = VGroup(tex(r"\nu", size=52).move_to([3.2, y, 0]), self.digits(lambda: np.degrees(EXA.nu(f.get_value())) % 360, (4.75, y), 0, 48, VEC), txt("°", 38, VEC).move_to([4.85, y + .05, 0], aligned_edge=LEFT))
        t.at("look at the elements", FadeIn(tb), FadeIn(m), rt=.5)
        self.play(f.animate(rate_func=linear).set_value(.45), run_time=1.2)
        self.add(m)
        t.at("Five of them stand still", f.animate(rate_func=linear).set_value(.8), rt=3)
        t.at("In the real world", FadeIn(T("real world: the five move too, but very slowly", 0, 2.4, 36, GREY_A)))
        self.stop(s, n, m)

    def p_inside_9(self, t):
        self.show([HD("the six elements")], rt=.6)
        g = self.six_boxes(.5)
        t.at("Two for size and shape", FadeIn(g[0]), FadeIn(g[1]))
        t.at("two for the plane", FadeIn(g[2]), FadeIn(g[3]))
        t.at("one for the direction", FadeIn(g[4]))
        t.at("one for the satellite", FadeIn(g[5]))
        t.at("Only the last one changes", Indicate(g[5], color=VEC), FadeIn(T("only the last one changes", 0, -1.4, 42, VEC)))

    # ============================================================ 5 from the state to the elements
    def rv_cols(self, x=(-4.4, -1.0), y=.2, size=54):
        r = Grid([["-6732"], ["1295"], ["7773"]], size=size, color=RC).move_to([x[0], y, 0])
        v = Grid([["-4.95"], ["-4.02"], ["-1.75"]], size=size, color=VC).move_to([x[1], y, 0])
        a = VGroup(tex(R_, size=60, color=RC), txt("km", 34, GREY_B)).arrange(RIGHT, buff=.25).move_to([x[0], y + 1.65, 0])
        b = VGroup(tex(V_, size=60, color=VC), txt("km/s", 34, GREY_B)).arrange(RIGHT, buff=.25).move_to([x[1], y + 1.65, 0])
        return VGroup(r, a), VGroup(v, b)

    def p_back_1(self, t):
        self.show([HD("the satellite that we couldn't read")], rt=.6)
        r, v = self.rv_cols((-2.4, 2.4), -.6, 60)
        t.at("Its position is", FadeIn(r))
        t.at("And the velocity stands here", FadeIn(v))

    HELP = (([H_, "=", R_, r"\times", V_], {0: HC, 2: RC, 4: VC}), ([N_, "=", XYZ[2], r"\times", H_], {0: NC, 4: HC}), ([E_, "=", r"\frac{" + V_ + r"\times" + H_ + r"}{\mu}-\frac{" + R_ + "}{r}"], {0: VEC}))

    def helpers(self, x=0.0, ys=(1.6, .3, -1.3), size=72):
        return [self.num(p, c, size, (x, y, 0), True) for (p, c), y in zip(self.HELP, ys)]

    def p_back_2(self, t):
        self.show([HD("step 1: three helper vectors")], rt=.6)
        g = self.helpers(-2.6, (1.35, .1, -1.6))
        t.at("The vector h", FadeIn(g[0]))
        t.at("The node vector n", FadeIn(g[1]))
        t.at("And the eccentricity vector e", FadeIn(g[2]))

    def p_back_3(self, t):
        v = self.view(s=1.05)
        self.show([FadeIn(self.sky(v))], rt=.7)

        def ar(d, L, s, c, w, y, l2):
            return [FadeIn(arrow2(v.p(d), v.p(L * d), c, 10, .28)), FadeIn(self.lab3(v, l2 * d, s, c, 56)), FadeIn(VGroup(tex(s, size=64, color=c).move_to([1.8, y, 0]), txt(w, 40).move_to([2.5, y, 0], aligned_edge=LEFT)))]
        t.at("H knows the plane", *ar(EX3.H, 2.1, H_, HC, "the plane", 1.3, 2.35))
        t.at("N knows the node", *ar(EX3.N, 2.1, N_, NC, "the node", .2, 2.35))
        t.at("And e knows", *ar(EX3.P, 2.0, E_, VEC, "the lowest point", -.9, 2.3))

    def got(self, n):
        """The elements that are known after a step, in the right half."""
        return self.table(range(n), self.VALS, (4.6, -.35))

    def p_back_4(self, t):
        g = self.got(2)
        self.show([HD("step 2: size and shape")], rt=.6)
        t.at("we get the energy", FadeIn(self.num([r"\varepsilon", "=", r"\tfrac{v^2}{2}-\tfrac{\mu}{r}", "=", "-16.6"], {4: RC}, 64, (-2.9, 1.2))))
        t.at("the semi major axis is", FadeIn(self.num(["a", "=", r"-\frac{\mu}{2\,\varepsilon}"], {0: RC}, 70, (-2.9, -.2))))
        t.at("twelve thousand kilometres", FadeIn(g[0]))
        t.at("The eccentricity is the length", FadeIn(self.num(["e", "=", "|" + E_ + "|"], {0: VEC, 2: VEC}, 72, (-2.9, -1.9))))
        t.at("zero point two five", FadeIn(g[1]))

    def p_back_5(self, t):
        g = self.got(3)
        self.show([FadeIn(HD("step 3: the inclination").mobject), FadeIn(g[:2])], rt=.6)
        t.at("The z component of h", FadeIn(self.num([r"\cos i", "=", r"\frac{h_z}{h}"], {0: IC}, 72, (-3.0, .9))))
        t.at("thirty three thousand five hundred", FadeIn(self.num(["=", r"\frac{33\,500}{67\,000}"], {}, 72, (-3.6, -1.1))))
        t.at("exactly one half", FadeIn(self.num(["=", r"\tfrac12"], {}, 76, (-1.0, -1.1))))
        t.at("is sixty degrees", FadeIn(g[2]))

    def p_back_6(self, t):
        g = self.got(4)
        self.show([HD("step 4: the node"), FadeIn(g[:3])], rt=.6)
        t.at("The x component of n", FadeIn(self.num([r"\cos\Omega", "=", r"\frac{n_x}{n}"], {0: NC}, 76, (-3.0, .7))))
        t.at("zero point eight six six", FadeIn(self.num(["=", "0.866"], {}, 76, (-2.6, -1.1))))
        t.at("thirty degrees", FadeIn(g[3]))

    def p_back_7(self, t):
        g = self.got(6)
        self.show([HD("step 5: inside the plane"), FadeIn(g[:4])], rt=.6)
        t.at("The angle between n and e", FadeIn(self.num([r"\cos\omega", "=", r"\frac{" + N_ + r"\cdot" + E_ + r"}{n\,e}"], {0: WC}, 72, (-3.0, .9))))
        t.at("fifty degrees", FadeIn(g[4]))
        t.at("the angle between e and the position", FadeIn(self.num([r"\cos\nu", "=", r"\frac{" + E_ + r"\cdot" + R_ + r"}{e\,r}"], {}, 72, (-3.0, -1.3))))
        t.at("seventy degrees", FadeIn(g[5]))

    def p_back_8(self, t):
        r, v = self.rv_cols((-5.4, -3.3), -.1, 44)
        self.show([FadeIn(r), FadeIn(v)], rt=.6)
        w = self.view((.6, -.4), .85)
        t.at("Now we have an ellipse", FadeIn(self.sky(w, nu=NU)), FadeIn(self.table(vals=self.VALS, at=(5.4, -.35))))
        t.at("but now you can see the orbit", FadeIn(T("the same information, but now you can see it", 0, -2.85, 34, VEC)))

    def p_back_9(self, t):
        self.show([], rt=.4)
        r = VGroup(*[tex(s, size=80, color=c) for s, c in ((H_, HC), (N_, NC), (E_, VEC))]).arrange(RIGHT, buff=.8).move_to([-4.5, .7, 0])
        t.at("First the three helper vectors", FadeIn(r), FadeIn(T("three helper vectors", -4.3, -.5, 38)))
        t.at("Then the energy", FadeIn(self.six_boxes(0).scale(.62).move_to([2.95, .7, 0])), FadeIn(T("then the six elements", 2.95, -.5, 38)), GrowArrow(arrow2([-2.6, .7, 0], [-.9, .7, 0], WHITE, 9, .3)))
        t.at("Each angle is a dot product", FadeIn(T("each angle: a dot product", 0, -1.9, 42, VEC)))

    # ============================================================ 6 the trap
    def p_trap_1(self, t):
        self.show([HD("I chose nice numbers")], rt=.6)
        t.at("the same recipe can give you", FadeIn(T("the same recipe", 0, .9, 46)), FadeIn(T("can give a wrong place", 0, .1, 46, RED)))
        t.at("the program doesn't tell you", FadeIn(T("without any error message", 0, -1.2, 40, GREY_A)))

    def p_trap_2(self, t):
        self.show([HD("a small experiment")], rt=.6)
        t.at("The cosine of an angle", FadeIn(tex(r"\cos\theta = 0.34", size=100).move_to([0, .8, 0])))
        t.at("What is the angle", FadeIn(tex(r"\theta =\ ?", size=100, color=VEC).move_to([0, -.8, 0])))

    def p_trap_3(self, t):
        o, R = np.array([-3.0, -.4, 0]), 2.1
        q = 70 * D
        P = lambda a: o + R * np.array([np.cos(a), np.sin(a), 0])
        self.show([FadeIn(Circle(R, color=GREY_B, stroke_width=5).move_to(o)), FadeIn(Line(o + [-2.4, 0, 0], o + [2.4, 0, 0], color=GREY_D, stroke_width=4))], rt=.6)
        t.at("seventy degrees", FadeIn(arrow2(o, P(q), VEC, 9, .28)), FadeIn(T("70°", P(q)[0] + .75, P(q)[1] + .1, 44, VEC)))
        t.at("But two hundred and ninety", FadeIn(arrow2(o, P(-q), TC, 9, .28)), FadeIn(T("290°", P(q)[0] + .85, P(-q)[1] - .1, 44, TC)))
        t.at("exactly the same cosine", FadeIn(DashedLine(P(q), P(-q), color=WHITE, stroke_width=5)), FadeIn(Line(o, [P(q)[0], o[1], 0], color=WHITE, stroke_width=12)), FadeIn(T("the same cosine: 0.34", 3.4, .6, 40)))
        t.at("it doesn't warn you", FadeIn(T("the calculator: only 70°", 3.4, -.6, 38, GREY_A)))

    def mirror(self, c=(-2.9, -.1), k=1.08 / RE):
        """The orbit with the lowest point on the right. No velocity arrows: see the examiner rule."""
        on = On(EXA, c, k)
        g = VGroup(self.globe(on.o, RE * k), on.path(GREY_A, 6), DashedLine(on.at(PI), on.at(0), color=WC, stroke_width=4), Dot(on.at(0), radius=.13, color=WC))
        return on, g

    def p_trap_4(self, t):
        on, g = self.mirror()
        self.show([FadeIn(g)], rt=.6)
        A, B = on.at(NU), on.at(-NU)
        t.at("At seventy degrees", FadeIn(arrow2(on.o, A, VEC, 8, .26)), FadeIn(Dot(A, radius=.17, color=VEC)), FadeIn(T("70°", A[0] + .8, A[1] + .1, 42, VEC)))
        t.at("At two hundred and ninety degrees", FadeIn(arrow2(on.o, B, TC, 8, .26)), FadeIn(Dot(B, radius=.17, color=TC)), FadeIn(T("290°", B[0] + .9, B[1] - .1, 42, TC)))
        t.at("The distance from the Earth is the same", FadeIn(T("same distance", 3.5, 1.2, 38)))
        t.at("the angle to the lowest point", FadeIn(T("same angle", 3.5, .5, 38)))
        t.at("mirror images", FadeIn(DashedLine(A + [0, -.2, 0], B + [0, .2, 0], color=GREY_B, stroke_width=5)))
        t.at("nineteen thousand kilometres", FadeIn(T("more than 19 000 km apart", 3.4, -.8, 34, RED)))

    def half(self, x, s, c, full, y=.1, R=1.15):
        o = np.array([x, y, 0])
        g = VGroup(Sector(radius=R, angle=PI, color=c, fill_opacity=.6, stroke_width=0).shift(o))
        if full:
            g.add(Sector(radius=R, start_angle=PI, angle=PI, color=RED, fill_opacity=.4, stroke_width=0).shift(o))
        g.add(Circle(R, color=c, stroke_width=5).move_to(o) if full else Arc(R, 0, PI, color=c, stroke_width=6).shift(o), tex(s, size=80, color=c).move_to([x, y - R - .55, 0]))
        return g

    def p_trap_5(self, t):
        self.show([HD("arc cosine: 0° to 180° only")], rt=.6)
        t.at("For the inclination", FadeIn(self.half(-5, "i", IC, False)))
        t.at("that's enough", FadeIn(T("enough", -5, -2.65, 38, GREEN)))
        for x, s, c, cue in ((-1.5, r"\Omega", NC, "But the node"), (1.8, r"\omega", WC, "small omega"), (5.1, r"\nu", GREY_A, "and nu go")):
            t.at(cue, FadeIn(self.half(x, s, c, True)))
        t.at("one half of the circle", FadeIn(T("only one half", 1.8, -2.65, 38, RED)))

    def p_trap_6(self, t):
        o, R = np.array([-3.4, -.4, 0]), 2.0
        up = Sector(radius=R, angle=PI, color=GREEN, fill_opacity=.45, stroke_width=0).shift(o)
        dn = Sector(radius=R, start_angle=PI, angle=PI, color=RED, fill_opacity=.45, stroke_width=0).shift(o)
        self.show([FadeIn(Circle(R, color=GREY_A, stroke_width=5).move_to(o))], rt=.6)
        t.at("One simple question", FadeIn(T("one more question", 3.4, 1.5, 42)))
        t.at("plus or minus", FadeIn(up), FadeIn(dn), FadeIn(txt("+", 80).move_to(o + [0, .9, 0])), FadeIn(txt("−", 80).move_to(o + [0, -.9, 0])))
        t.at("If you're in the other half", FadeIn(T("in the other half:", 3.4, .3, 38, RED)))
        t.at("three hundred sixty degrees minus", FadeIn(tex(r"360^\circ - \theta", size=80, color=RED).move_to([3.4, -.6, 0])))
        t.at("a quadrant check", FadeIn(T("quadrant check", 3.4, -1.9, 44, VEC)))

    def p_trap_7(self, t):
        self.show([FadeIn(txt("Which question?", 56, VEC).move_to([0, 1.4, 0])), FadeIn(T("That's your exercise.", 0, .5, 42))], rt=.8)
        t.at("For each of the three angles", FadeIn(VGroup(*[tex(s, size=100, color=c) for s, c in ((r"\Omega", NC), (r"\omega", WC), (r"\nu", WHITE))]).arrange(RIGHT, buff=1.6).move_to([0, -.9, 0])))
        t.at("You have all the vectors", FadeIn(T("you have all the vectors", 0, -2.3, 38, GREY_A)))

    def p_trap_8(self, t):
        v = self.view((-3.3, .1), 1.05)
        self.show([HD("the second trap: a very small inclination")], rt=.6)
        t.at("almost exactly above the equator", FadeIn(self.sky(v, 1, 30, 0, Conic(2 * RE, 0), 100 * D, plane=False)))
        t.at("one millionth of a radian", FadeIn(tex(r"i = 0.000\,001\ \mathrm{rad}", size=60, color=IC).move_to([3.3, .7, 0])))
        t.at("Now compute its cosine", FadeIn(tex(r"\cos i =\ ?", size=72).move_to([3.3, -.6, 0])))

    def p_trap_9(self, t):
        self.show([HD("what the computer keeps")], rt=.6)
        s = "0.9999999999995000"
        c = VGroup(*[tex(x, size=76) for x in s]).arrange(RIGHT, buff=.1)
        for m in c:
            m.align_to(c[0], DOWN)
        c.move_to([1.1, 1.0, 0])
        t.at("almost exactly one", FadeIn(tex(r"\cos i =", size=76).next_to(c, LEFT, buff=.3)), FadeIn(c))
        t.at("in the thirteenth digit", c[14].animate.set_color(VEC), FadeIn(arrow2(c[14].get_bottom() + [0, -1.0, 0], c[14].get_bottom() + [0, -.15, 0], VEC, 8, .25)), FadeIn(T("digit 13", c[14].get_x(), -.65, 36, VEC)))
        t.at("about sixteen digits", FadeIn(T("the computer has about 16 digits", -2.4, -.65, 34, GREY_A)))
        t.at("the angle is wrong", FadeIn(T("back with the arc cosine:", 0, -1.6, 36)), FadeIn(T("wrong in the 5th digit", 0, -2.3, 42, RED)))

    def p_trap_10(self, t):
        v = self.view((-3.2, -.2), .4, -25, 30)
        geo = Conic(42164, 0)
        f = ValueTracker(.1)
        s = always_redraw(lambda: self.sky(v, 0, 0, 0, geo, TAU * f.get_value(), equator=False, plane=False, k=1.0))
        self.show([FadeIn(s)], rt=.6)
        self.add(s)
        t.at("all geostationary ones", FadeIn(T("geostationary satellites", 3.6, 1.2, 36)), f.animate(rate_func=linear).set_value(.3), rt=2.4)
        t.at("a small piece of code", FadeIn(T("code shows the loss", 3.6, .2, 36, GREY_A)), f.animate(rate_func=linear).set_value(.45), rt=2)
        t.at("a better formula", FadeIn(T("you: a better formula", 3.6, -.8, 40, VEC)), f.animate(rate_func=linear).set_value(.6), rt=2)
        self.stop(s)

    def p_trap_11(self, t):
        self.show([HD("the two traps")], rt=.6)
        self.lines(t, [("only half of the circle", T("arc cosine: half of the circle", 0, 1.2, 46)), ("For the inclination", VGroup(tex("i", size=72, color=IC), txt("enough", 42, GREEN)).arrange(RIGHT, buff=.5).move_to([-3.2, .1, 0])), ("The other three angles", VGroup(tex(r"\Omega,\ \omega,\ \nu", size=64, color=VEC), txt("quadrant check", 42, VEC)).arrange(RIGHT, buff=.5).move_to([2.6, .1, 0])), ("near zero", T("near zero: digits get lost", 0, -1.4, 42, GREY_A))])

    # ============================================================ 7 back to the state
    def p_there_1(self, t):
        a, b, up, dn = self.two_boxes()
        self.show([FadeIn(b)], rt=.6)
        t.at("you want the position", FadeIn(a), GrowArrow(dn))
        t.at("a small trick", FadeIn(T("easier with a small trick", 0, -1.7, 42, VEC)))

    def p_there_2(self, t):
        self.show([FadeIn(txt("Which frame makes it simple?", 54, VEC).move_to([0, .4, 0]))])

    PQW = (r"\hat{\mathbf p}", r"\hat{\mathbf q}", r"\hat{\mathbf w}")

    def pqw3(self, v, k, L=2.0):
        d = (EX3.P, EX3.Q, EX3.H)[k]
        c = (AXES[0], AXES[1], AXES[2])[k]
        return VGroup(arrow2(v.p(d), v.p(L * d), c, 9, .28), self.lab3(v, (L + .28) * d, self.PQW[k], c, 54))

    def p_there_3(self, t):
        v = self.view()
        self.show([FadeIn(self.sky(v))], rt=.7)
        t.at("The first axis, p", FadeIn(self.pqw3(v, 0)), FadeIn(T("p: to the lowest point", 3.7, 1.4, 36, AXES[0])))
        t.at("The third axis, w", FadeIn(self.pqw3(v, 2, 2.7)), FadeIn(T("w: along h", 3.7, .7, 36, AXES[2])))
        t.at("the second axis, q", FadeIn(self.pqw3(v, 1)), FadeIn(T("q: 90° further", 3.7, 0, 36, AXES[1])))
        t.at("the perifocal frame", FadeIn(T("perifocal frame", 3.7, -1.2, 42, VEC)))
        t.at("P Q W", FadeIn(T("PQW", 3.7, -2.0, 48, VEC)))

    def pq2(self, nu=NU, c=(-3.6, -.2), k=.98 / RE):
        on = On(EXA, c, k)
        L = 2.1
        g = VGroup(self.globe(on.o, RE * k, View(0, 90)), on.path(GREY_B, 5),
                   arrow2(on.o, on.o + [L, 0, 0], AXES[0], 7, .24), tex(self.PQW[0], size=52, color=AXES[0]).move_to(on.o + [L + .3, 0, 0]),
                   arrow2(on.o, on.o + [0, L + .3, 0], AXES[1], 7, .24), tex(self.PQW[1], size=52, color=AXES[1]).move_to(on.o + [-.35, L + .25, 0]))
        return on, g

    def p_there_4(self, t):
        on, g = self.pq2()
        self.show([FadeIn(g)], rt=.6)
        p = on.at(NU)
        t.at("The distance r comes", FadeIn(arrow2(on.o, p, RC, 8, .26)), FadeIn(sat(p, 1.2, 2.7)), FadeIn(self.num(["r", "=", r"\frac{p}{1+e\cos\nu}"], {0: RC}, 64, (3.6, 1.35))))
        m = Grid([[r"r\cos\nu"], [r"r\sin\nu"], ["0"]], size=64, dy=.85).move_to([4.2, -1.2, 0])
        lab = tex(R_ + "_P =", size=64, color=RC).next_to(m, LEFT, buff=.25)
        t.at("The first component", FadeIn(lab), FadeIn(m.br), FadeIn(m.e[0][0]), FadeIn(DashedLine(p, [p[0], on.o[1], 0], color=VEC, stroke_width=5)))
        t.at("The second one", FadeIn(m.e[1][0]))
        t.at("the third one is always zero", FadeIn(m.e[2][0]))

    def vP(self, at=(3.4, -.2), size=68):
        m = Grid([[r"-\sin\nu"], [r"e+\cos\nu"], ["0"]], size=size, dy=.9)
        s = tex(r"\sqrt{\frac{\mu}{p}}", size=size)
        lab = tex(V_ + "_P =", size=size, color=VC)
        VGroup(lab, s, m).arrange(RIGHT, buff=.28).move_to([*at, 0])
        return lab, s, m

    def p_there_5(self, t):
        self.show([HD("the velocity in the same frame")], rt=.6)
        lab, s, m = self.vP((0, .1), 84)
        t.at("In front is the square root", FadeIn(lab), FadeIn(s))
        t.at("minus the sine of nu", FadeIn(m.br), FadeIn(m.e[0][0]))
        t.at("then e plus the cosine", FadeIn(m.e[1][0]))
        t.at("and again zero", FadeIn(m.e[2][0]))

    def p_there_6(self, t):
        on, g = self.pq2()
        self.show([FadeIn(g)], rt=.6)
        p = on.at(0)
        t.at("At the lowest point", FadeIn(sat(p, 1.4, PI / 2)), FadeIn(tex(r"\nu = 0", size=64).move_to([3.4, 1.7, 0])))
        t.at("there's no speed along p", FadeIn(VGroup(tex(r"-\sin 0 = 0", size=64), txt("along p: nothing", 36, AXES[0])).arrange(DOWN, buff=.2).move_to([3.4, .5, 0])))
        t.at("And the cosine is one", FadeIn(VGroup(tex(r"e + \cos 0 = 1.25", size=64), txt("all of it along q", 36, AXES[1])).arrange(DOWN, buff=.2).move_to([3.4, -1.1, 0])))
        t.at("exactly sideways", FadeIn(arrow2(p, p + [0, 1.5, 0], VC, 10, .3)), FadeIn(tex(V_, size=60, color=VC).move_to(p + [.4, 1.35, 0])))

    def p_there_7(self, t):
        g, ar = self.flow([("$P,\\ Q,\\ W", "simple"), ("three turns",), ("ECI", "wanted")], .5, (VEC, WHITE, GREY_A), 3.2, 40)
        self.show([FadeIn(g[0])], rt=.6)
        t.at("into the E C I frame", FadeIn(g[2]))
        t.at("three simple turns", FadeIn(g[1]), FadeIn(ar))
        t.at("one of our three angles", FadeIn(tex(r"\Omega,\quad i,\quad \omega", size=72, color=VEC).move_to([0, -1.5, 0])))

    def triad(self, O, i, w):
        q = InSpace(EXA, i, O, w)
        return np.stack([q.P, q.Q, q.H])

    def p_there_8(self, t):
        v = self.xview(s=1.0)
        O, i, w = ValueTracker(0), ValueTracker(0), ValueTracker(0)

        def make():
            R = self.triad(O.get_value(), i.get_value(), w.get_value())
            return VGroup(*[arrow2(v.p(d), v.p(2.1 * d), AXES[k], 10, .28) for k, d in enumerate(R)])
        self.show([FadeIn(self.sky(v, plane=False)), FadeIn(self.axes(v, 3.1, "x"))], rt=.7)
        tr = always_redraw(make)
        t.at("in the E C I frame", FadeIn(tr))
        self.add(tr)
        rows = [VGroup(tex(s, size=60, color=c).move_to([1.9, y, 0]), txt(a, 38).move_to([2.6, y, 0], aligned_edge=LEFT)) for s, c, a, y in ((r"\Omega", NC, "about axis 3", 1.4), ("i", IC, "about axis 1", .4), (r"\omega", WC, "about axis 3", -.6))]
        t.at("we turn about z", FadeIn(rows[0]), O.animate.set_value(30), rt=1.6)
        t.at("the first axis points to the node", FadeIn(self.ray(v, EX3.N, 1, 2.4, NC, 5)), rt=.8)
        t.at("this new first axis", FadeIn(rows[1]), i.animate.set_value(60), rt=1.8)
        t.at("about the third axis", FadeIn(rows[2]), w.animate.set_value(50), rt=1.8)
        t.at("points to the lowest point", FadeIn(Dot(v.p(EX3.at(0)), radius=.15, color=WC)), rt=.8)
        self.stop(tr)

    def p_there_9(self, t):
        g = VGroup(*[tex(s, size=140, color=c) for s, c in (("3", NC), ("1", IC), ("3", WC))]).arrange(RIGHT, buff=1.8).move_to([0, .9, 0])
        s = VGroup(*[tex(x, size=64, color=c).next_to(m, DOWN, buff=.35) for x, c, m in ((r"\Omega", NC, g[0]), ("i", IC, g[1]), (r"\omega", WC, g[2]))])
        self.show([FadeIn(g[0]), FadeIn(s[0])], rt=.6)
        t.at("about the first axis", FadeIn(g[1]), FadeIn(s[1]), rt=.6)
        t.at("about the third axis", FadeIn(g[2]), FadeIn(s[2]), rt=.6, nth=2)
        t.at("How you write these three matrices", FadeIn(T("the order of the matrices: your exercise", 0, -1.9, 40, VEC)))

    def p_there_10(self, t):
        self.show([HD("from ECI into the plane, and back"), FadeIn(self.num([R_ + "_P", "=", "A_{PN}", R_ + "_N"], {}, 90, (0, .9)))], rt=.8)
        t.at("from the plane into E C I", FadeIn(self.num([R_ + "_N", "=", "A_{PN}^{T}", R_ + "_P"], {2: VEC}, 90, (0, -.6))))
        t.at("is its transpose", FadeIn(T("the inverse is the transpose", 0, -1.9, 40, VEC)))

    def p_there_11(self, t):
        a, b, up, dn = self.two_boxes()
        self.show([FadeIn(T("a wonderful test", 0, 2.3, 38, GREY_B))], rt=.6)
        t.at("Take any position", FadeIn(a))
        t.at("Compute the elements", GrowArrow(up), FadeIn(b))
        t.at("then go back again", GrowArrow(dn))
        t.at("the same six numbers", FadeIn(T("the same six numbers?", 0, -1.5, 42, VEC)))
        t.at("you see it at once", FadeIn(T("if not: check the quadrants", 0, -2.4, 38, RED)))

    def p_there_12(self, t):
        g, ar = self.flow([("$" + R_ + "_P,\\ " + V_ + "_P", "simple"), ("$\\Omega,\\ i,\\ \\omega", "three turns"), ("$" + R_ + ",\\ " + V_, "ECI")], .3, (VEC, WHITE, GREY_A), 3.2, 38)
        self.show([], rt=.3)
        t.at("First, position and velocity", FadeIn(g[0]))
        t.at("Then three turns", FadeIn(ar[0]), FadeIn(g[1]))
        t.at("and small omega", FadeIn(ar[1]), FadeIn(g[2]))

    # ============================================================ 8 angles that do not exist
    CIRC = Conic(12000, 0)

    def ring(self, x=-3.2, y=-.3, R=2.1, k=1.0):
        on = On(self.CIRC, (x, y), R / 12000)
        return on, VGroup(self.globe(on.o, RE * on.k, View(0, 90)), on.path(GREY_A, 6))

    def p_none_1(self, t):
        on, g = self.ring()
        self.show([FadeIn(g)], rt=.7)
        t.at("from the lowest point", FadeIn(tex(r"\omega,\ \nu", size=84, color=VEC).move_to([3.4, 1.0, 0])))
        t.at("there is no lowest point", FadeIn(T("the lowest point?", 3.4, -.4, 44, RED)))

    def dead(self, s, x, y, size=110):
        """An angle that does not exist: its symbol with one red line through it."""
        m = tex(s, size=size, color=GREY_A).move_to([x, y, 0])
        c = Line([x - .45, y - .42, 0], [x + .45, y + .42, 0], color=RED, stroke_width=8)
        c.audit_ok = True
        return VGroup(m, c)

    def p_none_2(self, t):
        on, g = self.ring()
        self.show([FadeIn(g), FadeIn(T("1: a circle", 3.4, 2.1, 42, VEC))], rt=.7)
        t.at("small omega doesn't exist", FadeIn(self.dead(r"\omega", 2.7, 1.1)))
        t.at("nu doesn't exist", FadeIn(self.dead(r"\nu", 4.1, 1.1)))
        q = 130 * D
        t.at("from the node directly", FadeIn(DashedLine(on.o, on.o + [2.6, 0, 0], color=NC, stroke_width=6)), FadeIn(Dot(on.at(0), radius=.13, color=NC)), FadeIn(sat(on.at(q), 1.4, q + PI / 2)),
             Create(VMobject(color=VEC, stroke_width=9).set_points_as_corners([on.o + 1.5 * np.array([np.cos(x), np.sin(x), 0]) for x in np.linspace(0, q, 40)])))
        t.at("the argument of latitude", FadeIn(T("argument of latitude", 3.4, -.2, 38)))
        t.at("It's small omega plus nu", FadeIn(self.num(["u", "=", r"\omega", "+", r"\nu"], {0: VEC, 2: WC}, 84, (3.4, -1.3))))

    def p_none_3(self, t):
        v = self.xview()
        q = InSpace(EXA, 0, 0, 70)
        self.show([FadeIn(self.sky(v, 0, 0, 70, equator=False)), FadeIn(self.axes(v, 3.1, "x")), FadeIn(T("2: above the equator", 3.5, 2.1, 42, VEC))], rt=.7)
        t.at("there's no node", FadeIn(self.dead(r"\Omega", 2.8, 1.1)))
        t.at("and small omega", FadeIn(self.dead(r"\omega", 4.2, 1.1)))
        t.at("from the x axis directly", FadeIn(self.fan3(v, AX_, AY_, 70 * D, 1.22, VEC, 9)), FadeIn(self.ray(v, q.P, 1, EXA.rp / RE, WC, 6)), FadeIn(Dot(v.p(q.at(0)), radius=.13, color=WC)))
        t.at("the true longitude of periapsis", FadeIn(self.words(["true longitude", "of periapsis"], [3.5, -.6, 0], 40)))

    def p_none_4(self, t):
        v = self.xview()
        self.show([FadeIn(self.sky(v, 0, 0, 0, Conic(1.9 * RE, 0), equator=False)), FadeIn(self.axes(v, 3.1, "x")), FadeIn(T("3: both at once", 3.5, 2.1, 42, VEC))], rt=.7)
        t.at("No node", FadeIn(self.dead(r"\Omega", 2.1, 1.1)))
        t.at("and no lowest point", FadeIn(self.dead(r"\omega", 3.5, 1.1)), FadeIn(self.dead(r"\nu", 4.9, 1.1)))
        q = 105 * D
        d = v.raw([-np.sin(q), np.cos(q), 0])
        t.at("only one angle left", FadeIn(self.fan3(v, AX_, AY_, q, 1.3, VEC, 9)), FadeIn(sat(v.p(1.9 * np.array([np.cos(q), np.sin(q), 0])), 1.3, np.arctan2(d[1], d[0]))))
        t.at("That's the true longitude", FadeIn(T("true longitude", 3.5, -.6, 42)))

    def p_none_5(self, t):
        self.show([HD("the convention of this course")], rt=.6)
        x = (-3.5, .8, 2.9, 5.0)
        ys = (1.35, .3, -.75, -1.8)
        hd = VGroup(*[tex(s, size=60, color=c).move_to([a, ys[0], 0]) for s, c, a in ((r"\Omega", NC, x[1]), (r"\omega", WC, x[2]), (r"\nu", WHITE, x[3]))])
        names = VGroup(*[txt(s, 36).move_to([-6.2, y, 0], aligned_edge=LEFT) for s, y in zip(("circle", "above the equator", "circle above the equator"), ys[1:])])
        z = [("0", 2, 1), ("0", 1, 2), ("0", 1, 3), ("0", 2, 3)]
        t.go("in a very simple way")
        t.do(FadeIn(hd), FadeIn(names), rt=.8)
        t.at("is set to zero", *[FadeIn(tex(s, size=60, color=GREY_B).move_to([x[c], ys[r], 0])) for s, c, r in z])
        t.at("the combined angle goes", FadeIn(tex("u", size=60, color=VEC).move_to([x[3], ys[1], 0])), FadeIn(tex(r"\Omega", size=60).move_to([x[1], ys[1], 0])),
             FadeIn(txt("longitude", 32, VEC).move_to([x[2], ys[2], 0])), FadeIn(tex(r"\nu", size=60).move_to([x[3], ys[2], 0])), FadeIn(txt("longitude", 32, VEC).move_to([x[3], ys[3], 0])))
        t.at("with the same formulas", FadeIn(T("the way back: same formulas", 0, -2.8, 36, GREY_A)))

    def p_none_6(self, t):
        self.show([FadeIn(txt("No real orbit is a perfect circle.", 50).move_to([0, .9, 0])), FadeIn(txt("Why should we care?", 50, VEC).move_to([0, -.3, 0]))])

    NEAR = Conic(7000, 0)

    def near(self, w, nu=None):
        """The almost circular orbit, seen from above, with the node on the right."""
        on = On(self.NEAR, (-3.6, -.4), 2.2 / 7000)
        P = lambda a, r=2.2: on.o + r * np.array([np.cos(a * D), np.sin(a * D), 0])
        g = VGroup(self.globe(on.o, RE * on.k, View(0, 90)), on.path(GREY_A, 6), DashedLine(on.o, P(0, 2.8), color=NC, stroke_width=6),
                   arrow2(on.o, P(w), WC, 9, .28), Dot(P(w), radius=.15, color=WC), sat(P(140), 1.4, 230 * D))
        return g

    def p_none_7(self, t):
        self.show([FadeIn(self.near(30))], rt=.7)
        t.at("seven thousand kilometres", FadeIn(tex(r"a = 7000\ \mathrm{km}", size=60, color=RC).move_to([3.4, 1.9, 0])))
        t.at("one millionth", FadeIn(tex(r"e = 0.000\,001", size=60, color=VEC).move_to([3.4, 1.0, 0])))
        t.at("by only fourteen metres", FadeIn(T("highest − lowest = 14 m", 3.4, .1, 38)))
        t.at("Small omega is thirty degrees", FadeIn(tex(r"\omega = 30^\circ", size=64, color=WC).move_to([3.4, -1.0, 0])))
        t.at("nu is one hundred and ten", FadeIn(tex(r"\nu = 110^\circ", size=64).move_to([3.4, -2.0, 0])))

    def p_none_8(self, t):
        w = ValueTracker(30)
        s = always_redraw(lambda: self.near(w.get_value()))
        n = self.deg_of(w, (3.4, -.6), r"\omega", WC, 72)
        self.show([FadeIn(s), FadeIn(n)], rt=.6)
        self.add(s, n)
        p = np.array([-3.6, -.4, 0]) + 2.2 * np.array([np.cos(140 * D), np.sin(140 * D), 0])
        d = np.array([np.cos(230 * D), np.sin(230 * D), 0])
        t.at("One centimetre per second", FadeIn(arrow2(p + .5 * d, p + 1.4 * d, VC, 9, .28)), FadeIn(T("+ 1 cm/s", 3.4, 1.4, 48, VC)))
        t.at("small omega jumps", w.animate.set_value(W2), rt=1.4)
        self.stop(s, n)
        t.at("Did the orbit change", FadeIn(T("the same orbit, almost", 3.4, -2.0, 38, GREY_A)))

    def p_none_9(self, t):
        self.show([HD("before and after the push")], rt=.6)
        rows = ((r"\omega", WC, "30°", "118°", 1.2), (r"\nu", WHITE, "110°", "22°", .1), (r"u=\omega+\nu", VEC, "140°", "140°", -1.3))
        g = [VGroup(tex(s, size=68, color=c).move_to([-4.0, y, 0]), txt(a, 48, c).move_to([-.4, y, 0]), arrow2([.8, y, 0], [2.2, y, 0], GREY_A, 7, .24), txt(b, 48, c).move_to([3.5, y, 0])) for s, c, a, b, y in rows]
        t.do(FadeIn(g[0]), rt=.5)
        t.at("nu jumped back", FadeIn(g[1]))
        t.at("the argument of latitude", FadeIn(Line([-5.6, -.6, 0], [4.8, -.6, 0], color=GREY_B, stroke_width=4)), FadeIn(g[2]))
        t.at("the sum is solid", Indicate(g[2], color=VEC, scale_factor=1.06))

    def p_none_10(self, t):
        self.show([HD("near a circle")], rt=.6)
        self.lines(t, [("Trust the sum", tex(r"u = \omega + \nu", size=90, color=VEC).move_to([0, 1.1, 0])), ("the equinoctial elements", T("other sets: equinoctial elements", 0, -.4, 42)), ("stay with position and velocity", T("or stay with position and velocity", 0, -1.4, 42))])

    def p_none_11(self, t):
        self.show([HD("circles, and orbits above the equator")], rt=.6)
        self.lines(t, [("some angles don't exist", T("no lowest point, no node: angles are missing", 0, 1.3, 40)), ("You set them to zero", T("set them to 0", -3.2, .2, 42, GREY_A)), ("you use the combined angle", T("use the combined angle", 3.2, .2, 42, VEC)), ("only the sum of the angles", T("near a circle: only the sum is reliable", 0, -1.3, 42))])

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([HD("two ways to describe an orbit")], rt=.6)
        a, b, up, dn = self.two_boxes(.4)
        t.at("Position and velocity are six numbers", FadeIn(a))
        t.at("The orbital elements are six numbers", FadeIn(b))
        t.at("only one of them changes", FadeIn(T("only one changes", 4.0, -1.4, 40, VEC)))

    def p_recap_2(self, t):
        v = self.view()
        tb = self.table()
        P = [self.sky(v), self.sky(v, node=True, arcs="iO"), self.sky(v, node=True, arcs="iOw", per=True), self.sky(v, node=True, arcs="iOwn", per=True, nu=NU)]
        self.show([FadeIn(P[0])], rt=.6)
        t.at("the size and the shape", FadeIn(tb[0]), FadeIn(tb[1]))
        t.at("put the plane into space", FadeIn(tb[2]), FadeIn(tb[3]), FadeOut(P[0]), FadeIn(P[1]))
        t.at("turns the ellipse", FadeIn(tb[4]), FadeOut(P[1]), FadeIn(P[2]))
        t.at("where the satellite is", FadeIn(tb[5]), FadeOut(P[2]), FadeIn(P[3]))

    def p_recap_3(self, t):
        self.show([HD("from the state to the elements")], rt=.6)
        r = VGroup(*[tex(s, size=90, color=c) for s, c in ((H_, HC), (N_, NC), (E_, VEC))]).arrange(RIGHT, buff=1.1).move_to([0, 1.0, 0])
        t.at("you compute three vectors", FadeIn(r))
        t.at("all the angles are dot products", FadeIn(T("then dot products", 0, -.3, 42)))
        t.at("three of the angles need", FadeIn(T("three angles: quadrant check", 0, -1.4, 42, VEC)))

    def p_recap_4(self, t):
        self.show([HD("from the elements to the state")], rt=.6)
        t.at("in the frame of the orbit", FadeIn(tex(R_ + r"_P,\ " + V_ + "_P", size=84, color=VEC).move_to([-3.4, .7, 0])))
        t.at("Then you turn three times", FadeIn(tex(r"\Omega,\ i,\ \omega", size=84).move_to([3.4, .7, 0])), GrowArrow(arrow2([-1.2, .7, 0], [1.2, .7, 0], WHITE, 9, .3)))
        t.at("you use the combined angles", FadeIn(T("circle, or above the equator: combined angles", 0, -1.2, 40, GREY_A)))

    def p_recap_5(self, t):
        self.show([HD("now it's your turn")], rt=.6)
        self.lines(t, [("In derivation D three", T("D3: how fast does the distance change?", 0, 1.2, 42)), ("In D four", T("D4: the angle between velocity and horizon", 0, .3, 42)), ("And in the workspace", T("workspace: state to elements, and back", 0, -.6, 42)), ("almost every project", T("you'll use it in almost every project", 0, -1.9, 40, VEC))])

    def p_recap_6(self, t):
        on = On(EXA, (-3.0, -.4), 1.05 / RE)
        f = ValueTracker(.1)
        s = self.fly(on, f, 1.3)
        self.show([FadeIn(self.globe(on.o, 1.05)), FadeIn(on.path(GREY_D, 5)), FadeIn(s)], rt=.7)
        self.add(s)
        t.at("But how does it move", f.animate(rate_func=linear).set_value(.4), rt=2)
        t.at("in one hour", FadeIn(T("Where will it be", 3.5, .9, 44)), FadeIn(T("in one hour?", 3.5, .2, 44, VEC)), f.animate(rate_func=linear).set_value(.6), rt=1.4)
        t.at("Kepler himself", f.animate(rate_func=linear).set_value(.95), rt=4)
        t.at("See you there", FadeIn(T("See you in lecture 3", 3.5, -1.5, 40, GREY_A)))
        self.stop(s)
