"""m07.L3 - State feedback: the pictures.

The words are in L3_state_feedback.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture shows no gain K and no observer gain L as numbers (drills, notebook), no
determinant of a controllability matrix, no gain or pole of the scalar LQR problem (D5), not the
augmented matrices, and no entry of A or B. It doesn't say which states can be seen from the angle
of the rod alone (question of the lesson). Sources: L3_state_feedback.sources.md.
"""

from manim import *
import numpy as np
from scipy.linalg import expm, solve_continuous_are
from scipy.signal import place_poles

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

ANG, HAND, PUSH, GUESS, MEM = STATE_, "#7fc4ff", IN_, "#c792ea", "#c792ea"


# ---------------------------------------------------------------------------- the broom: one metre, x = angle, its speed, hand, its speed; input = acceleration of the hand
def lqr(A, B, Q, R):
    return B.T @ solve_continuous_are(A, B, Q, np.array([[R]])) / R


def run(M, x0, T):
    """x(t) = exp(M t) x0 on an even grid T that starts at 0."""
    E, x, out = expm(M * (T[1] - T[0])), np.array(x0, float), []
    for _ in T:
        out.append(x)
        x = E @ x
    return np.array(out)


A = np.array([[0, 1, 0, 0], [9.81, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 0.]])
B = np.array([[0], [-1.], [0], [1]])
K = lqr(A, B, np.diag([1 / np.radians(10) ** 2, 0, 1 / .3 ** 2, 0]), 1 / 5 ** 2)
TT = np.linspace(0, 8, 1601)
FIVE = run(A - B @ K, [np.radians(5), 0, 0, 0], TT)
WALK = run(A - B @ K, [0, 0, -1, 0], TT) + [0, 0, 1, 0]
assert round(np.log(2) / np.sqrt(9.81), 2) == .22 and TT[np.abs(np.degrees(FIVE[:, 0])) > .5].max() < 2
assert np.abs(FIVE @ K.T).max() > 5 and (K[0, 2] < 0)
assert round(WALK[:, 2].min(), 2) == -.15 and round(np.degrees(WALK[:, 0]).max()) == 11 and np.degrees(WALK[:, 0]).min() < -4


def slope(p):
    """The path of the poles of the falling stick (scaled model) while the gain grows from 0 to its full value."""
    a, b = np.array([[0, 1], [1., 0]]), np.array([[0], [1.]])
    k = place_poles(a, b, 2 * np.array([-.7 + .714j, -.7 - .714j])).gain_matrix
    return np.array([np.sort_complex(np.linalg.eigvals(a - b @ (q * k))) for q in p])


# ---------------------------------------------------------------------------- two brooms on one tray, the long one starts at one degree
def pair(l):
    a = np.zeros((4, 4))
    a[0, 1] = a[2, 3] = 1
    a[1, 0], a[3, 2] = 9.81, 9.81 / l
    b = np.array([[0], [-1.], [0], [-1 / l]])
    w = np.hstack([np.linalg.matrix_power(a, k) @ b for k in range(4)])
    r = np.linalg.matrix_rank(w, tol=1e-9)
    if r < 4:
        return r, None, None
    k = lqr(a, b, np.eye(4), 1)
    x = run(a - b @ k, np.radians([1, 0, 0, 0]), TT)
    return r, np.degrees(np.abs(x[:, [0, 2]])).max(), np.abs(x @ k.T).max()


P1, P9, P5 = pair(1), pair(.9), pair(.5)
assert (P1[0], P9[0], P5[0]) == (2, 4, 4) and 3.5 < P5[1] < 4 and round(P9[1]) == 21 and 6 < P9[2] / P5[2] < 7

# ---------------------------------------------------------------------------- the price of far poles; the cart on rails
_a, _b = np.array([[0, 1], [1., 0]]), np.array([[0], [1.]])
FAST_ = {}
for _w in (1, 4):
    _k = place_poles(_a, _b, _w * np.array([-.7 + .7141428j, -.7 - .7141428j])).gain_matrix
    _T = np.linspace(0, 8, 4001)
    _x = run(_a - _b @ _k, [1, 0], _T)
    FAST_[_w] = (_T, _x[:, 0], -(_x @ _k.T)[:, 0], _T[np.abs(_x[:, 0]) > .01].max())
assert round(FAST_[1][3] / FAST_[4][3], 1) == 4.0 and 8 < np.abs(FAST_[4][2]).max() / np.abs(FAST_[1][2]).max() < 9
CA, CB = np.array([[0, 1], [0, 0.]]), np.array([[0], [1.]])
CART = {}
TC = np.linspace(0, 12, 2401)
for _r in (.01, 1, 10):
    _k = lqr(CA, CB, np.diag([1., 0]), _r)
    _x = run(CA - CB @ _k, [1, 0], TC)
    CART[_r] = (_x[:, 0], -(_x @ _k.T)[:, 0], TC[np.abs(_x[:, 0]) > .05].max(), _k)
assert CART[.01][2] < 1 and round(CART[1][2]) == 3 and round(np.abs(CART[.01][1]).max() / np.abs(CART[1][1]).max()) == 10

# ---------------------------------------------------------------------------- the wind on the cart
KC = CART[1][3]
MA = np.array([[0, 1, 0], [0, 0, 0], [1, 0, 0.]])
MB = np.array([[0], [1.], [0]])
KA = lqr(MA, MB, np.diag([1., 0, 1]), 1)


def wind(M, d):
    e = np.linalg.solve(M, -np.eye(len(M))[1] * d)
    return (run(M, -e, TC) + e)[:, 0]


W0, W02, WI, WI2 = wind(CA - CB @ KC, .5), wind(CA - CB @ KC, 1), wind(MA - MB @ KA, .5), wind(MA - MB @ KA, 1)
assert f"{W0[-1]:.2f} {W02[-1]:.2f} {WI.max():.2f}" == "0.50 1.00 0.18" and np.abs(WI[TC > 5]).max() < .02 and abs(WI2[-1]) < 1e-3

# ---------------------------------------------------------------------------- open loops, cut at the push
WV = np.logspace(-2, 3, 6001)


def cut(a, b, c):
    return np.array([(c @ np.linalg.solve(1j * w * np.eye(len(a)) - a, b))[0, 0] for w in WV])


def pm(l):
    return min(180 - abs(np.degrees(np.angle(l[i]))) for i in np.flatnonzero(np.diff(np.sign(np.abs(l) - 1))))


CM = np.array([[1., 0, 0, 0], [0, 0, 1, 0]])                                              # the sensors: angle and place of the hand
LG = place_poles(A.T, CM.T, 3 * np.linalg.eigvals(A - B @ K)).gain_matrix.T
LQ = cut(A, B, K)
KS = place_poles(A, B, [-.5 + .5j, -.5 - .5j, -1 + 1j, -1 - 1j]).gain_matrix
LS = cut(A, B, KS)
LO = cut(np.block([[A, np.zeros((4, 4))], [LG @ CM, A - B @ K - LG @ CM]]), np.vstack([B, 0 * B]), np.hstack([0 * K, K]))
assert abs(1 + LQ).min() > .9999 and round(abs(1 + LS).min(), 2) == .23 and round(pm(LQ)) == 61 and round(pm(LO)) == 23 and abs(1 + LO).min() < .4
# the whole loop with the observer: x and the error of the guess
BIG = np.block([[A - B @ K, B @ K], [np.zeros((4, 4)), A - LG @ CM]])
OB = run(BIG, [np.radians(5), 0, 0, 0, np.radians(5), 0, 0, 0], TT)
_e = np.sort_complex(np.linalg.eigvals(BIG))
assert np.allclose(_e, np.sort_complex(np.r_[np.linalg.eigvals(A - B @ K), np.linalg.eigvals(A - LG @ CM)]), atol=1e-4)
assert np.abs(OB[TT > .95, 5]).max() < .02 * np.abs(OB[:, 1]).max()


class Lecture(ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "reach.5": "follow the push",
        "wind.3": "the medicine: a memory",
    }

    # ============================================================ shared pictures
    def held(self, at=(-3.8, -1.9), deg=0.0, k=.95):
        g = VGroup(self.hand(at, k), self.broom(at, deg, k))
        g.audit_ok = True
        return g

    def tray(self, at, degs, lens, k=.62, w=4.6):
        """Brooms side by side on one tray."""
        o = pic(at)
        n = len(degs)
        g = VGroup(RoundedRectangle(width=w, height=.24, corner_radius=.1, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to(o + .12 * DOWN))
        for j, (d, l) in enumerate(zip(degs, lens)):
            g.add(self.broom((o[0] + (j - (n - 1) / 2) * w * .5, o[1]), d, k * l))
        g.audit_ok = True
        return g

    def vec(self, items, at, size=52, dy=.86):
        """A column in brackets: (words, colour) from top to bottom."""
        o = pic(at)
        n = len(items)
        m = VGroup(*[(tex(s[1:], size=size + 12, color=c) if s[0] == "$" else txt(s, size, c)).move_to(o + (((n - 1) / 2 - j) * dy) * UP) for j, (s, c) in enumerate(items)])
        h, w = n * dy / 2 + .05, m.width / 2 + .3
        b = VGroup(*[VMobject(color=WHITE, stroke_width=5).set_points_as_corners([o + [q * (w - .2), h, 0], o + [q * w, h, 0], o + [q * w, -h, 0], o + [q * (w - .2), -h, 0]]) for q in (-1, 1)])
        g = VGroup(m, b)
        g.audit_ok = True
        return g

    FOUR = (("angle", ANG), ("its speed", ANG), ("hand", HAND), ("its speed", HAND))

    def cart(self, x, y=-1.0, k=1.0, color=HAND):
        o = pic((x, y))
        g = VGroup(RoundedRectangle(width=1.7 * k, height=.75 * k, corner_radius=.1, stroke_width=0, fill_color=color, fill_opacity=1).move_to(o + .6 * k * UP), *[Circle(.2 * k, color=WHITE, fill_color="#223", fill_opacity=1, stroke_width=5).move_to(o + k * np.array([q, .2, 0])) for q in (-.5, .5)])
        g.audit_ok = True
        return g

    def plot(self, data, yr, tmax, yt=(), name=None, o=(-5.6, -2.3), w=7.6, h=4.3, T_=None):
        """data: (values, colour, width). Returns the axes, P, curves."""
        T_ = TT if T_ is None else T_
        g, P = self.graph((0, tmax), yr, yt, xname="time (s)", yname=name, o=o, w=w, h=h)
        m = T_ <= tmax
        return g, P, [self.curve(P, T_[m][::4], np.clip(np.asarray(v)[m][::4], *yr), c, s) for v, c, s in data]

    # ============================================================ opening
    def p_open_1(self, t):
        g = self.held((-1.0, -1.9), 0, 1.0)
        self.show([FadeIn(g)], rt=.4)
        t.at("lean to the right", Transform(g[1], self.broom((-1.0, -1.9), 12, 1.0)))
        t.at("you move your hand", Transform(g, self.held((.6, -1.9), 0, 1.0)), rt=1.0)

    def p_open_2(self, t):
        g = self.held((-3.0, -1.9), 6, 1.0)
        self.show([FadeIn(g), FadeIn(Rectangle(width=.7, height=5.2, stroke_width=0, fill_color="#8a5a44", fill_opacity=1).move_to([5.2, -.4, 0]))], rt=.4)
        t.at("save it again", Transform(g, self.held((.5, -1.9), 6, 1.0)), rt=1.0)
        t.at("a wall", Transform(g, self.held((3.0, -1.9), 10, 1.0)), rt=.8)
        t.at("you forgot your hand", FadeIn(T("the hand!", -3.2, 1.2, 60, RED)))

    def p_open_3(self, t):
        self.show([FadeIn(self.held((-3.6, -1.9)))], rt=.4)
        t.at("The broom must stay up", FadeIn(T("1 · broom up", 2.6, 1.6, 50, ANG)))
        t.at("the hand must stay", FadeIn(T("2 · hand near its place", 2.6, .7, 50, HAND)))
        t.at("push your hand", FadeIn(arrow2([2.4, -.9, 0], [.4, -.9, 0], PUSH, sw=11, tip=.36)), FadeIn(arrow2([2.8, -.9, 0], [4.8, -.9, 0], PUSH, sw=11, tip=.36)), FadeIn(T("one push", 2.6, -1.7, 50, PUSH)))

    def p_open_4(self, t):
        self.show([FadeIn(self.block("controller", (-3.4, .8), WHITE, 3.8, 1.5, 48)), FadeIn(T("one number", -3.4, -.6, 44))], rt=.4)
        t.at("several numbers", FadeIn(T("many numbers, one push", 3.0, 1.4, 42, PUSH)))
        t.at("several controllers that fight", FadeIn(T("a fight?", 3.0, -.2, 66, RED)))

    def p_open_5(self, t):
        self.show([FadeIn(self.held((-4.6, -1.8), 4, .85))], rt=.4)
        t.at("A rocket that stands", FadeIn(self.rocket((0, -1.2), 0, .85)))
        o = np.array([4.5, -1.9, 0])
        r = VGroup(Circle(.55, color=WHITE, fill_color="#223", fill_opacity=1, stroke_width=8).move_to(o + .1 * UP), Line(o + [-.75, .75, 0], o + [.75, .75, 0], color=GREY_B, stroke_width=16), Line(o + [.6, .75, 0], o + [.8, 2.4, 0], color=GREY_B, stroke_width=11),
                   Line(o + [-.1, .8, 0], o + [-.1, 2.0, 0], color="#3b6ea5", stroke_width=30), Line(o + [-.1, 2.0, 0], o + [-.05, 3.1, 0], color=EST, stroke_width=40), Line(o + [0, 2.8, 0], o + [.8, 2.35, 0], color=EST, stroke_width=14), Dot(o + [0, 3.65, 0], radius=.32, color=SKIN))
        r.audit_ok = True
        t.at("a person on one", FadeIn(r))

    def p_open_6(self, t):
        self.goals(t, ["One push for all numbers", "A test: is it possible at all?", "The best mix of speed and effort", "What to do without a sensor"],
                   ["how one push can", "how to test", "a good balance", "that you cannot measure"], "After this lecture", 44, .6)

    # ============================================================ 1 - all
    def p_all_1(self, t):
        self.show([FadeIn(self.held((-3.9, -1.9), 7))], rt=.4)
        v = self.vec(self.FOUR, (3.4, .1))
        t.at("The angle", FadeIn(v[0][0]))
        t.at("how fast the angle", FadeIn(v[0][1]))
        t.at("its place", FadeIn(v[0][2]))
        t.at("and its speed", FadeIn(v[0][3]))
        t.at("our state, x", FadeIn(v[1]), FadeIn(tex(r"\mathbf x =", size=84, color=STATE_).move_to([.6, .1, 0])))

    def p_all_2(self, t):
        v = self.vec(self.FOUR, (4.4, .5), 44, .66)
        self.show([FadeIn(v)], rt=.4)
        t.at("its own gain", *[FadeIn(tex(rf"k_{j + 1}\ \times", size=60, color=PUSH).move_to([2.0, .5 + (1.5 - j) * .66, 0])) for j in range(4)])
        t.at("we call this row K", FadeIn(tex(r"K = [\,k_1\ k_2\ k_3\ k_4\,]", size=66, color=PUSH).move_to([-3.3, 1.3, 0])))
        t.at("minus K times x", FadeIn(tex(r"\mathbf u = -K\,\mathbf x", size=110, color=PUSH).move_to([-3.3, -.5, 0])))

    def p_all_3(self, t):
        self.show([FadeIn(self.held((-4.3, -1.9), 5))], rt=.4)
        t.at("is a P", FadeIn(T("angle: P", 1.8, 1.7, 48, ANG)))
        t.at("is a D", FadeIn(T("+ D", 4.4, 1.7, 48, ANG)))
        t.at("And the hand has", FadeIn(T("hand: P", 1.8, .6, 48, HAND)), FadeIn(T("+ D", 4.4, .6, 48, HAND)))
        t.at("added together", FadeIn(Line([.3, -.1, 0], [5.4, -.1, 0], color=WHITE, stroke_width=5)), FadeIn(T("= one push", 2.9, -.8, 54, PUSH)))
        t.at("somebody chooses all four", FadeIn(T("chosen together", 2.9, -1.9, 44, GREEN)))

    def p_all_4(self, t):
        self.show([FadeIn(tex(r"\mathbf u = -K\,\mathbf x", size=120, color=PUSH).move_to([-3.2, .9, 0]))], rt=.4)
        t.at("write a plus", FadeIn(tex(r"\mathbf u = +F\,\mathbf x", size=120, color=GREY_A).move_to([3.4, .9, 0])))
        t.at("check the sign", FadeIn(T("copy a gain? check the sign!", 0, -1.4, 54, RED)))

    def p_all_5(self, t):
        self.show([], rt=.2)
        t.at("the change of x", FadeIn(tex(r"\dot{\mathbf x} = A\,\mathbf x + B\,\mathbf u", size=110).move_to([0, 1.5, 0])))
        t.at("put in our u", FadeIn(tex(r"\mathbf u = -K\,\mathbf x", size=80, color=PUSH).move_to([0, .1, 0])))
        t.at("minus B times K", FadeIn(tex(r"\dot{\mathbf x} = (A - B\,K)\,\mathbf x", size=120, color=GREEN).move_to([0, -1.6, 0])))

    def p_all_6(self, t):
        q = MathTex("A", "-", "B", "K", font_size=190).move_to([0, .7, 0])
        q[3].set_color(PUSH)
        self.show([FadeIn(q)], rt=.4)
        t.at("The matrix A comes", FadeIn(T("nature", q[0].get_x(), -.8, 44)))
        t.at("B comes from the machine", FadeIn(T("machine", q[2].get_x() - .4, -.8, 44)))
        t.at("K is yours", FadeIn(T("you", q[3].get_x() + .5, -.8, 48, PUSH)))
        t.at("the eigenvalues", FadeIn(T("new matrix, new eigenvalues", 0, -2.1, 50, GREEN)))

    def p_all_7(self, t):
        g, P = self.smap_((-.6, -.1), 1.7, (-2.3, 1.9), 1.45)
        z = slope(np.linspace(0, 1, 121))
        d = VGroup(*[self.x_(P(z[0, j]), RED if j else EST) for j in (0, 1)])
        self.show([FadeIn(g)], rt=.4)
        t.at("One pole sits on", FadeIn(d), FadeIn(T("falling", 0, 0, 40, RED).move_to(P(1) + .55 * UP)))

        def go(m, a):
            i = min(int(a * 120), 120)
            for j in (0, 1):
                m[j].move_to(P(z[i, j])).set_color(GREEN if z[i, j].real < 0 else RED)
        t.at("slowly turn up K", UpdateFromAlphaFunc(d, go), rt=5.0)
        t.at("the broom stands", FadeIn(T("stands", 0, 0, 40, GREEN).move_to(P(-1.55) + .5 * UP)))
        assert (z[-1].real < 0).all() and z[0].real.max() == 1

    def p_all_8(self, t):
        g, P, c = self.plot([(np.degrees(FIVE[:, 0]), ANG, 8)], (-4, 6), 3, (0, 5), "lean (degrees)")
        self.show([FadeIn(g)], rt=.4)
        x = np.linspace(0, .42, 60)
        t.at("doubles about every", FadeIn(self.curve(P, x, 1 * np.cosh(np.sqrt(9.81) * x) * 1.6, RED, 7)), FadeIn(T("alone: twice", 4.75, 1.7, 38, RED)), FadeIn(T("in ¼ second", 4.75, 1.1, 38, RED)))
        t.at("a lean of five degrees", FadeIn(c[0]))
        t.at("less than two seconds", FadeIn(T("with K: up", 4.75, -.3, 42, GREEN)), FadeIn(T("in 2 s", 4.75, -.95, 42, GREEN)))

    def p_all_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("takes all numbers", tex(r"\mathbf u = -K\,\mathbf x", size=96, color=PUSH), PUSH), ("K changes the eigenvalues", tex(r"\text{eigenvalues of } A - B\,K", size=84, color=GREEN), GREEN)], 0, .9, 1.7, 56)

    # ============================================================ 2 - reach
    def p_reach_1(self, t):
        self.show([FadeIn(self.held((-3.8, -1.9), 5))], rt=.4)
        t.at("just cannot do the job", FadeIn(T("Can the push do it?", 2.6, .9, 54, PUSH)))
        t.at("no K in the world", FadeIn(T("sometimes: no K helps", 2.6, -.5, 48, RED)))

    def p_reach_2(self, t):
        g = self.tray((0, -1.7), (0, 0), (1, 1), 1.0, 5.4)
        self.show([FadeIn(g)], rt=.4)
        t.at("One of them leans", Transform(g, self.tray((0, -1.7), (-9, 9), (1, 1), 1.0, 5.4)))
        t.at("Can you save both", FadeIn(T("both?", 0, .3, 48, EST)))

    def p_reach_3(self, t):
        g = self.tray((0, -1.9), (-9, 9), (1, 1), .9, 5.4)
        self.show([FadeIn(g)], rt=.4)
        t.at("you do it to both", FadeIn(arrow2([3.2, -2.0, 0], [5.0, -2.0, 0], PUSH, sw=11, tip=.36)))
        t.at("The difference between", Transform(g, self.tray((0, -1.9), (-32, 32), (1, 1), .9, 5.4)), FadeIn(T("the difference grows", 0, 2.1, 50, RED)), rt=1.5)

    def p_reach_4(self, t):
        self.show([], rt=.2)
        t.at("isn't controllable", FadeIn(T("not controllable", 0, 1.4, 74, RED)))
        t.at("it isn't reachable", FadeIn(T("(or: not reachable)", 0, .3, 50)))
        t.at("a part of the state", FadeIn(self.card(["reached"], (-2.6, -1.5, 0), 4.6, 50, GREEN)), FadeIn(self.card(["never reached"], (2.8, -1.5, 0), 4.6, 50, RED)))

    def p_reach_5(self, t):
        self.show([], rt=.2)
        t.at("in through B", FadeIn(self.block("$B", (-4.8, .8), PUSH, 2.2, 1.6, 74)), FadeIn(T("first", -4.8, -.5, 42)))
        t.at("That's A times B", FadeIn(arrow2([-3.6, .8, 0], [-2.5, .8, 0], WHITE)), FadeIn(self.block("$A\\,B", (-1.2, .8), PUSH, 2.4, 1.6, 74)), FadeIn(T("a moment later", -1.2, -.5, 42)))
        t.at("Then A times A", FadeIn(arrow2([.1, .8, 0], [1.2, .8, 0], WHITE)), FadeIn(self.block("$A^2 B", (2.6, .8), PUSH, 2.6, 1.6, 74)), FadeIn(tex(r"\cdots", size=90).move_to([4.9, .8, 0])))

    def p_reach_6(self, t):
        self.show([], rt=.2)
        t.at("side by side", FadeIn(tex(r"W_c = [\,B\ \ A B\ \ A^2 B\ \cdots\,]", size=104, color=PUSH).move_to([0, 1.3, 0])))
        t.at("the controllability matrix", FadeIn(T("the controllability matrix", 0, .1, 50)))
        t.at("full rank", FadeIn(tex(r"\operatorname{rank} W_c = n:\ \text{reach everything}", size=76, color=GREEN).move_to([0, -1.5, 0])))

    def p_reach_7(self, t):
        self.show([FadeIn(self.tray((-3.4, -1.7), (10, 10), (1, 1), .85, 4.4))], rt=.4)
        t.at("the same thing twice", FadeIn(T("both: yes", 3.2, 1.2, 54, GREEN)))
        t.at("only one of them moves", FadeIn(T("only one: never", 3.2, 0, 54, RED)))
        t.at("the rank is too small", FadeIn(T("rank too small", 3.2, -1.4, 48, RED)))
        assert P1[0] == 2

    def p_reach_8(self, t):
        g = self.tray((0, -1.7), (7, -7), (1, 1), 1.0, 5.4)
        self.show([FadeIn(g)], rt=.4)
        t.at("one of the brooms shorter", Transform(g, self.tray((0, -1.7), (7, -7), (1, .5), 1.0, 5.4)))
        t.at("Can you save both", FadeIn(T("both now?", 3.6, 1.5, 54, EST)))

    def p_reach_9(self, t):
        self.show([FadeIn(self.tray((-3.2, -1.8), (4, -5), (1, .5), .95, 5.0)), FadeIn(T("yes!", 3.6, 1.9, 64, GREEN))], rt=.4)
        t.at("they answer differently", FadeIn(T("different answers", 3.6, .7, 44)))
        t.at("one degree", FadeIn(T("start: 1°", 3.6, -.4, 48)))
        t.at("four degrees", FadeIn(T("worst: 4°", 3.6, -1.3, 52, GREEN)))

    def p_reach_10(self, t):
        self.show([FadeIn(T("test: yes or no", 0, 2.1, 50))], rt=.4)
        t.at("only ten percent shorter", FadeIn(self.bar(-4.6, -2.0, 2.9 * 4 / 21, GREEN, "by 50 %", "4°", 1.4, 40)), FadeIn(T("10 % shorter: still yes", 2.9, 1.0, 44, GREEN)))
        t.at("more than twenty degrees", FadeIn(self.bar(-2.0, -2.0, 2.9, RED, "by 10 %", "21°", 1.4, 40)))
        t.at("more than six times", FadeIn(T("push: 6 times as hard", 2.9, -.6, 44, RED)))

    def p_reach_11(self, t):
        self.show([FadeIn(T("test says no", 0, 2.0, 52, RED))], rt=.4)
        t.at("dies out by itself", FadeIn(self.card(["it dies out", "you can live with it"], (-3.4, .1, 0), 5.6, 44, GREEN)))
        t.at("If it grows", FadeIn(self.card(["it grows", "stop"], (3.4, .1, 0), 5.6, 44, RED)))
        t.at("You need another motor", FadeIn(T("not a better K: another motor", 0, -2.1, 50, PUSH)))

    def p_reach_12(self, t):
        self.show([], rt=.2)
        self.rows(t, [("your push reaches every", "controllable: the push reaches everything", GREEN), ("a growing part cannot", "growing and not reached: no K helps", RED)], 0, .8, 1.6, 45)

    # ============================================================ 3 - places
    def p_places_1(self, t):
        self.show([FadeIn(tex(r"\mathbf u = -K\,\mathbf x", size=120, color=PUSH).move_to([0, 1.0, 0]))], rt=.4)
        t.at("the numbers in K", FadeIn(tex(r"K = [\ ?\ \ ?\ \ ?\ \ ?\ ]", size=110, color=EST).move_to([0, -1.0, 0])))

    def p_places_2(self, t):
        g, P = self.smap_((-1.0, -.1), 1.5, (-2.9, 1.5), 1.6)
        d = VGroup(*[self.x_(P(z), RED) for z in (1, -1, .02 + .0j, -.4)])
        self.show([FadeIn(g), FadeIn(d)], rt=.4)
        w = (-1 + .9j, -1 - .9j, -2, -2.5)
        t.at("wherever you like", *[d[j].animate.move_to(P(z)).set_color(GREEN) for j, z in enumerate(w)], rt=1.6)
        t.at("its mirror image", FadeIn(DashedLine(P(w[0]) + .3 * DOWN, P(w[1]) + .3 * UP, color=EST, stroke_width=5)), FadeIn(T("mirror", 0, 0, 36, EST).move_to(P(-.45 + .5j))))
        t.at("called pole placement", FadeIn(T("pole", 4.6, .9, 50, GREEN)), FadeIn(T("placement", 4.6, .25, 50, GREEN)))

    def acker(self, y=.7, size=100):
        q = MathTex("K", "=", r"[\,0\ \cdots\ 0\ 1\,]", r"\,W_c^{-1}", r"\,\alpha(A)", font_size=size).move_to([0, y, 0])
        q[0].set_color(PUSH)
        return q

    def p_places_3(self, t):
        q = self.acker()
        self.show([FadeIn(T("your places", -4.2, 2.0, 46, GREEN))], rt=.4)
        t.at("exactly one K", FadeIn(arrow2([-2.4, 2.0, 0], [1.4, 2.0, 0], WHITE)), FadeIn(T("exactly one K", 3.8, 2.0, 46, PUSH)))
        t.at("Ackermann's formula", FadeIn(q), FadeIn(T("Ackermann's formula", 0, -1.2, 54)))

    def p_places_4(self, t):
        q = self.acker(1.0)
        self.show([FadeIn(q)], rt=.4)
        x = [q[j].get_x() for j in range(5)]
        t.at("the controllability matrix", q[3].animate.set_color(EST), FadeIn(T("the test,", x[3], -.4, 40, EST)), FadeIn(T("inverted", x[3], -1.0, 40, EST)))
        t.at("your wish", q[4].animate.set_color(GREEN), FadeIn(T("your wish", x[4] - .1, 2.1, 38, GREEN)))
        t.at("the matrix A into it", FadeIn(T("with A in it", x[4] + .1, -.1, 34, GREEN)))
        t.at("only the last row", q[2].animate.set_color(HAND), FadeIn(T("last row", x[2], -.1, 40, HAND)))

    def p_places_5(self, t):
        self.show([FadeIn(self.acker(2.0, 76))], rt=.4)
        t.at("yourself in the notebook", FadeIn(T("you write it in the notebook", 0, .7, 50, GREEN)))
        t.at("For small systems", FadeIn(self.card(["small systems:", "works well"], (-3.3, -1.3, 0), 5.2, 46, GREEN)))
        t.at("For large ones", FadeIn(self.card(["large systems:", "better methods"], (3.3, -1.3, 0), 5.2, 46, IN_)))

    def p_places_6(self, t):
        g, P = self.smap_((1.6, -.1), 1.5, (-4.8, 1.0), 1.6, names=False)
        d = VGroup(*[self.x_(P(z), GREEN) for z in (-.8 + .5j, -.8 - .5j)])
        self.show([FadeIn(g), FadeIn(d)], rt=.4)
        t.at("very far to the left", *[m.animate.shift(5.0 * LEFT) for m in d], rt=1.5)
        t.at("incredibly fast", FadeIn(T("super fast?", 4.9, .9, 44, EST)))

    def p_places_7(self, t):
        g, P = self.graph((0, 7), (0, 1.05), (0, 1), xname="time", yname="lean", o=(-6.0, -1.9), w=5.4, h=3.6)
        a, b = FAST_[1], FAST_[4]
        c = [self.curve(P, q[0][:3500:10], np.clip(q[1][:3500:10], -.05, 1.05), k, 8) for q, k in ((a, SLOW), (b, FAST))]
        self.show([FadeIn(g), FadeIn(c[0])], rt=.4)
        t.at("four times sooner", FadeIn(c[1]), FadeIn(T("4 × sooner", -2.2, 1.6, 42, FAST)))
        s = np.abs(b[2]).max() / np.abs(a[2]).max()
        t.at("more than eight times", FadeIn(self.bar(2.2, -1.9, 3.7 / s, SLOW, "push", None, 1.2, 42)), FadeIn(self.bar(4.4, -1.9, 3.7, FAST, "push", "8.5 ×", 1.2, 42)))
        assert f"{s:.1f}" == "8.5"

    def p_places_8(self, t):
        o = np.array([-3.6, -1.9, 0])
        r = VGroup(Rectangle(width=2.2, height=.4, stroke_width=0, fill_color=GREY_B, fill_opacity=1).move_to(o + .5 * UP), *[Circle(.28, color=WHITE, fill_color="#223", fill_opacity=1, stroke_width=6).move_to(o + [x, .1, 0]) for x in (-.7, .7)],
                   Line(o + [0, .8, 0], o + [0, 2.0, 0], color="#3b6ea5", stroke_width=34), Line(o + [0, 2.0, 0], o + [0, 3.1, 0], color=EST, stroke_width=44), Dot(o + [0, 3.7, 0], radius=.34, color=SKIN))
        r.audit_ok = True
        self.show([], rt=.2)
        t.at("A person stands", FadeIn(r))
        t.at("almost three times", FadeIn(T("push: almost", 2.9, 1.4, 50, RED)), FadeIn(T("3 × gravity", 2.9, .6, 64, RED)))
        t.at("three times slower", FadeIn(T("3 × slower: fine", 2.9, -1.0, 50, GREEN)))

    def p_places_9(self, t):
        g, P = self.smap_((-2.6, -.1), 1.2, (-2.6, 1.2), 1.8, names=False)
        self.show([FadeIn(g)], rt=.4)
        t.at("You choose places", *[FadeIn(self.x_(P(z), GREEN)) for z in (-1 + 1j, -1 - 1j, -2.1)])
        t.at("doesn't show you the price", FadeIn(T("the price?", 3.4, 1.2, 60, RED)))
        t.at("With four poles", FadeIn(T("10 poles: where?", 3.4, -.4, 48, EST)))

    def p_places_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("exactly where you want", "placement: exactly where you want", GREEN), ("what a good place is", "but what is a good place?", EST), ("what it costs", "and what does it cost?", RED)], 0, 1.3, 1.3, 52)

    # ============================================================ 4 - price
    def p_price_1(self, t):
        self.show([], rt=.2)
        t.at("where the poles are", FadeIn(T("where are the poles?", -3.2, 1.0, 46, GREY_B)), FadeIn(Line([-6.0, 1.0, 0], [-.4, 1.0, 0], color=RED, stroke_width=7)))
        t.at("what you care about", FadeIn(T("what do you", 3.2, 1.3, 54, GREEN)), FadeIn(T("care about?", 3.2, .6, 54, GREEN)))
        t.at("find the best K", FadeIn(T("the computer finds the best K", 0, -1.5, 50, PUSH)))

    def p_price_2(self, t):
        self.show([FadeIn(self.road(-1.6)), FadeIn(self.side_car((0, -1.4), 1.4))], rt=.4)
        t.at("get home quickly", FadeIn(T("time", -4.2, 1.0, 60, HAND)))
        t.at("a full tank", FadeIn(T("fuel", 4.2, 1.0, 60, PUSH)))
        t.at("the cheapest mix", FadeIn(T("time + fuel = as little as possible", 0, 2.1, 48, GREEN)))

    def bill(self, y=.8, size=108):
        q = MathTex("J", "=", r"\int", r"\mathbf x^T Q\,\mathbf x", "+", r"\mathbf u^T R\,\mathbf u", r"\ dt", font_size=size).move_to([0, y, 0])
        q[3].set_color(STATE_)
        q[5].set_color(PUSH)
        return q

    def p_price_3(self, t):
        q = self.bill()
        self.show([], rt=.2)
        t.at("we call it J", FadeIn(q[:2]))
        t.at("in the wrong place", FadeIn(q[3]), FadeIn(T("wrong place", q[3].get_x(), -.6, 44, STATE_)))
        t.at("you pay for pushing", FadeIn(q[4:6]), FadeIn(T("pushing", q[5].get_x(), -.6, 44, PUSH)))
        t.at("Add it up", FadeIn(q[2]), FadeIn(q[6]))

    def p_price_4(self, t):
        self.show([FadeIn(self.bill(1.7, 80))], rt=.4)
        t.at("Q is the price", FadeIn(self.card(["Q: price of", "the state"], (-3.3, -.7, 0), 5.0, 50, STATE_)))
        t.at("R is the price", FadeIn(self.card(["R: price of", "the push"], (3.3, -.7, 0), 5.0, 50, PUSH)))

    def p_price_5(self, t):
        self.show([], rt=.2)
        t.at("twice the error", FadeIn(self.bar(-4.6, -1.8, .9, STATE_, "error 1", "1", 1.3, 44)), FadeIn(self.bar(-2.2, -1.8, 3.6, STATE_, "error 2", "4", 1.3, 44)))
        g, P = self.chart((1.2, -1.8), 4.4, 3.6, (-2, 2), (0, 4))
        x = np.linspace(-2, 2, 80)
        t.at("A small error", FadeIn(g[:1]), FadeIn(self.curve(P, x, x * x, STATE_, 9)), FadeIn(T("almost free", 3.4, -2.25, 40, GREEN)))

    def p_price_6(self, t):
        self.show([], rt=.2)
        t.at("which K gives", FadeIn(T("the smallest bill?", 0, 2.1, 50, EST)))
        t.at("one equation for a matrix", FadeIn(tex(r"A^T P + P A - P B R^{-1} B^T P + Q = 0", size=80).move_to([0, .8, 0])))
        t.at("the Riccati equation", FadeIn(T("Riccati equation", 0, -.2, 48)))
        t.at("K comes straight", FadeIn(tex(r"K = R^{-1} B^T P", size=104, color=PUSH).move_to([0, -1.6, 0])))

    def p_price_7(self, t):
        self.show([FadeIn(tex(r"\mathbf x^T P\,\mathbf x", size=130, color=EST).move_to([-3.6, .9, 0]))], rt=.4)
        t.at("you still have to pay", FadeIn(T("still to pay, from here", 3.0, .9, 46, EST)))
        t.at("several solutions", FadeIn(T("several solutions", -3.9, -1.1, 42)))
        t.at("only one of them", FadeIn(T("one makes the loop stable", 2.7, -1.1, 42, GREEN)))

    def p_price_8(self, t):
        self.show([], rt=.2)
        t.at("linear quadratic regulator", FadeIn(T("linear quadratic regulator", 0, 1.7, 60)))
        t.at("Linear is the system", FadeIn(T("the system", -4.1, .6, 44, GREY_A)))
        t.at("quadratic is the bill", FadeIn(T("the bill", -.9, .6, 44, GREY_A)))
        t.at("L Q R", FadeIn(T("LQR", 0, -1.3, 120, GREEN)))

    def rails(self, x, y=-1.5):
        return VGroup(self.road(y), self.cart(x, y))

    def p_price_9(self, t):
        self.show([FadeIn(self.road(-1.5)), FadeIn(self.cart(2.6, -1.5)), FadeIn(DashedLine([-3, -1.5, 0], [-3, 1, 0], color=GREEN, stroke_width=6))], rt=.4)
        t.at("one metre away", FadeIn(self.span([-3, .4], [2.6, .4], WHITE)), FadeIn(T("1 m", -.2, .9, 48)))
        t.at("a hundred times cheaper", FadeIn(T("push: 100 times cheaper?", 0, 2.1, 50, PUSH)))

    def p_price_10(self, t):
        g, P, c = self.plot([(CART[1][0], SLOW, 8), (CART[.01][0], FAST, 8), (CART[10][0], GREY_A, 8)], (-.1, 1.05), 7, (0, 1), "away (m)", T_=TC)
        self.show([FadeIn(g), FadeIn(c[0])], rt=.4)
        t.at("less than one second", FadeIn(c[1]), FadeIn(T("cheap push:", 4.7, 1.8, 40, FAST)), FadeIn(T("under 1 s", 4.7, 1.2, 44, FAST)))
        t.at("ten times as strong", FadeIn(T("10 × the push", 4.7, .5, 40, FAST)))
        t.at("make the push expensive", FadeIn(c[2]), FadeIn(T("expensive:", 4.7, -.7, 40, GREY_A)))
        t.at("a Sunday drive", FadeIn(T("Sunday drive", 4.7, -1.35, 40, GREY_A)))

    def p_price_11(self, t):
        self.show([], rt=.2)
        t.at("called Bryson's rule", FadeIn(T("Bryson's rule", 0, 2.0, 58, GREEN)))
        t.at("the largest value", FadeIn(T("largest value you accept", 0, .8, 48)))
        t.at("one, divided by the square", FadeIn(tex(r"\text{price} = \frac{1}{(\text{largest value})^2}", size=92, color=EST).move_to([0, -1.1, 0])))

    def p_price_12(self, t):
        self.show([FadeIn(self.held((-4.6, -1.9), 10, .9))], rt=.4)
        t.at("ten degrees", FadeIn(T("lean: 10°", 2.4, 1.8, 50, ANG)))
        t.at("thirty centimetres", FadeIn(T("hand: 30 cm", 2.4, .9, 50, HAND)))
        t.at("five metres per second", FadeIn(T("push: 5 m/s²", 2.4, 0, 50, PUSH)))
        t.at("exactly one", FadeIn(T("each costs 1 at its limit", 2.4, -1.5, 46, GREEN)))

    def p_price_13(self, t):
        g, P, c = self.plot([(np.abs((FIVE @ K.T)[:, 0]), PUSH, 8)], (0, 9.5), 2.5, (0, 5), "push (m/s²)")
        g.add(DashedLine(P(0, 5), P(2.5, 5), color=RED, stroke_width=6))
        self.show([FadeIn(g)], rt=.4)
        t.at("the push still goes", FadeIn(c[0]), FadeIn(T("above 5!", 4.5, 1.4, 50, RED)))
        t.at("you change a price", FadeIn(T("look, change,", 4.5, -.3, 42, GREEN)), FadeIn(T("try again", 4.5, -.9, 42, GREEN)))

    def p_price_14(self, t):
        self.show([], rt=.2)
        self.rows(t, [("You choose prices", "you choose: prices", EST), ("one equation gives", "you get: the best K", GREEN)], 0, .8, 1.6, 62)

    # ============================================================ 5 - walk
    def p_walk_1(self, t):
        self.show([FadeIn(self.held((-3.0, -1.9), 0, .9))], rt=.4)
        t.at("one metre to the right", FadeIn(self.span([-3.0, -2.75], [2.6, -2.75], WHITE)), FadeIn(T("1 m", -.2, -2.3, 44)), FadeIn(self.held((2.6, -1.9), 0, .9).set_opacity(.25)))

    def p_walk_2(self, t):
        g = self.held((0, -1.9), 0, .95)
        self.show([FadeIn(g)], rt=.4)
        t.at("In which direction", FadeIn(arrow2([-1.6, -.4, 0], [-3.8, -.4, 0], EST, sw=12, tip=.4)), FadeIn(arrow2([1.6, -.4, 0], [3.8, -.4, 0], EST, sw=12, tip=.4)), FadeIn(T("?", -4.6, -.4, 90, EST)), FadeIn(T("?", 4.6, -.4, 90, EST)))

    def p_walk_3(self, t):
        g = self.held((-1.0, -1.9), 0, .95)
        self.show([FadeIn(g), FadeIn(arrow2([-2.4, -.4, 0], [-4.6, -.4, 0], GREEN, sw=12, tip=.4))], rt=.4)
        t.at("the wrong way", Transform(g, self.held((-2.0, -1.9), 0, .95)), FadeIn(T("first the wrong way", -3.2, 2.15, 46, RED)))
        t.at("leans to the right", Transform(g[1], self.broom((-2.0, -1.9), 13, .95)))
        t.at("you can follow it", Transform(g, self.held((2.0, -1.9), 0, .95)), FadeIn(T("then follow", 3.2, 2.15, 46, GREEN)), rt=1.4)

    def p_walk_4(self, t):
        x = lambda s: np.interp(s, TT, WALK[:, 2])
        th = lambda s: np.degrees(np.interp(s, TT, WALK[:, 0]))
        a, d = self.ride(th, x, 3.0, (-5.0, -1.9), .8, 2.6)
        g, P, c = self.plot([(WALK[:, 2], HAND, 8)], (-.4, 1.15), 3, (0, 1), "hand (m)", o=(.4, -2.1), w=5.6, h=3.9)
        self.show([FadeIn(a), FadeIn(g)], rt=.4)
        t.at("first moves fifteen", UpdateFromAlphaFunc(a, d, rate_func=linear), Create(c[0], rate_func=linear), rt=5.0)
        t.at("about eleven degrees", FadeIn(T("−15 cm", 0, 0, 40, RED).move_to(P(1.15, -.22))), FadeIn(T("11°", -4.9, 2.2, 50, ANG)))

    def p_walk_5(self, t):
        g = self.held((1.6, -1.9), 0, .95)
        self.show([FadeIn(g), FadeIn(DashedLine([-1.6, -2.4, 0], [-1.6, 1.8, 0], color=GREEN, stroke_width=6)), FadeIn(T("home", -1.6, 2.1, 44, GREEN))], rt=.4)
        t.at("further to the right", FadeIn(a := arrow2([3.2, -.5, 0], [5.2, -.5, 0], PUSH, sw=12, tip=.4)))
        t.at("tips the broom", Transform(g, self.held((2.6, -1.9), -13, .95)))
        t.at("go home", FadeOut(a), Transform(g, self.held((-1.6, -1.9), 0, .95)), rt=1.5)

    def p_walk_6(self, t):
        self.show([], rt=.2)
        cross = Line([-5.8, -.4, 0], [-1.0, 1.8, 0], color=RED, stroke_width=9)
        cross.audit_ok = True                                                 # it runs through the text on purpose
        t.at("nobody told the computer", FadeIn(self.card(["if start:", "go left first"], (-3.4, .7, 0), 5.0, 48, GREY_B)), FadeIn(cross))
        t.at("only four gains", FadeIn(self.card(["4 gains", "1 target"], (3.4, .7, 0), 5.0, 54, GREEN)))

    def p_walk_7(self, t):
        g, P, c = self.plot([(WALK[:, 2], HAND, 9)], (-.4, 1.15), 3, (0, 1), None)
        self.show([FadeIn(g), FadeIn(c[0])], rt=.4)
        t.at("a bug right away", FadeIn(T("no bug", 4.6, .9, 58, GREEN)))
        t.at("how it has to be", FadeIn(T("it has to", 4.6, -.2, 44)), FadeIn(T("be like that", 4.6, -.85, 44)))

    # ============================================================ 6 - gift
    def zp(self, o=(-1.0, .35), k=1.15):
        return self.nyq(o, k, (-4.4, 1.7), (-2.4, 1.6))

    def unit_(self, P, r=1.0, color=GREEN, op=.22):
        k = np.linalg.norm(P(1) - P(0))
        return Circle(r * k, color=color, stroke_width=5, fill_color=color, fill_opacity=op).move_to(P(-1))

    def zc(self, P, l, color):
        return self.zcurve(P, l, color, (-4.3, 1.6, -2.3, 1.55))

    def p_gift_1(self, t):
        g, P = self.zp()
        self.show([FadeIn(g)], rt=.4)
        t.at("the point minus one", FadeIn(self.dot1(P, .15, (-1.4, .36))))
        t.at("a distance of one half", FadeIn(self.unit_(P, .5, IN_, .15)), FadeIn(T("½ was good", 4.5, 1.2, 46, IN_)))
        t.at("our L Q R loop", FadeIn(T("and LQR?", 4.5, -.2, 52, GREEN)))

    def p_gift_2(self, t):
        g, P = self.zp()
        self.show([FadeIn(g), FadeIn(self.dot1(P, .15, (-1.4, .36)))], rt=.4)
        c = self.zc(P, LQ, EST)
        t.at("a radius of one", FadeIn(self.unit_(P)))
        t.at("The curve goes around", Create(c), rt=2.0)
        t.at("never gets inside", FadeIn(T("never inside", 4.6, 1.2, 46, GREEN)))

    def gifted(self, op=.22):
        g, P = self.zp()
        return VGroup(g, self.unit_(P, 1, GREEN, op), self.dot1(P, .15, (-1.4, .36)), self.zc(P, LQ, EST)), P

    def p_gift_3(self, t):
        self.show([FadeIn(self.gifted()[0])], rt=.4)
        t.at("With one input", FadeIn(T("one input", 4.6, 1.3, 44)))
        t.at("the whole state measured", FadeIn(T("whole state", 4.6, .6, 44)))
        t.at("stays out of this circle", FadeIn(T("always outside", 4.6, -.7, 40, GREEN)))

    def p_gift_4(self, t):
        self.show([FadeIn(T("the present", 0, 2.3, 38, GREY_A))], rt=.4)
        t.at("at least sixty", FadeIn(T("phase margin ≥ 60°", 0, 1.4, 60, IN_)))
        t.at("as large as you like", FadeIn(T("gain × 2, × 10, × 100 … ok", 0, .1, 54, GREEN)))
        t.at("cut it to one half", FadeIn(T("gain × ½ … ok", 0, -1.1, 54, GREEN)))

    def p_gift_5(self, t):
        self.show([FadeIn(T("LQR: a present", -3.4, 1.0, 50, GREEN))], rt=.4)
        t.at("with pole placement", FadeIn(T("placement: ?", 3.4, 1.0, 50, EST)))

    def p_gift_6(self, t):
        g, P = self.zp()
        self.show([FadeIn(g), FadeIn(self.unit_(P)), FadeIn(self.dot1(P, .15, (-1.4, .36)))], rt=.4)
        t.at("slow, comfortable places", FadeIn(self.zc(P, LS, RED)), FadeIn(T("slow poles", 4.6, 1.3, 44, RED)))
        t.at("about one quarter", FadeIn(self.unit_(P, abs(1 + LS).min(), RED, .3)), FadeIn(T("distance ¼", 4.6, .4, 44, RED)))
        t.at("it's nervous", FadeIn(T("nervous", 4.6, -.7, 48, RED)))

    def p_gift_7(self, t):
        self.show([FadeIn(T("the small print", 0, 2.1, 52, EST))], rt=.4)
        self.rows(t, [("for your model", "only for your model", WHITE), ("with the whole state", "only with the whole state", WHITE), ("with no delay", "only without delay", WHITE), ("still check the margins", "so still check the margins", GREEN)], 0, 1.0, 1.0, 48)

    def p_gift_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("comes with good margins", "LQR: good margins, for free", GREEN), ("Pole placement doesn't", "pole placement: no promise", RED)], 0, .7, 1.6, 56)

    # ============================================================ 7 - wind
    def p_wind_1(self, t):
        a = np.radians(9)
        self.show([FadeIn(Polygon([-6.4, -1.9, 0], [-.6, -1.9 + 5.8 * np.tan(a), 0], [-.6, -1.9, 0], stroke_width=0, fill_color="#3d5a3a", fill_opacity=1)), FadeIn(self.side_car((0, 0), 1.0).rotate(a, about_point=ORIGIN).shift([-3.6, -1.9 + 2.8 * np.tan(a) + .05, 0]))], rt=.4)
        t.at("With P alone", FadeIn(T("P alone: 1 m/s too slow", 3.0, 1.4, 44, RED)))
        t.at("is only P and D", FadeIn(T("K x = P and D", 3.0, .1, 50, PUSH)), FadeIn(T("no memory", 3.0, -1.0, 50, RED)))

    def windy(self, x, k=1.0):
        w = VGroup(*[arrow2([x - 3.1 + .3 * (j % 2), y, 0], [x - 1.5 + .3 * (j % 2), y, 0], HAND, sw=8) for j, y in enumerate((-.3, -.75, -1.2))])
        w.audit_ok = True
        return w

    def wplot(self, data):
        return self.plot(data, (-.1, 1.15), 10, (0, .5, 1), "away (m)", T_=TC)

    def p_wind_2(self, t):
        c = self.cart(-1.0, -2.0)
        w = self.windy(-1.0).shift(.3 * DOWN)
        self.show([FadeIn(self.road(-2.0)), FadeIn(c), FadeIn(DashedLine([-1, -2.0, 0], [-1, .5, 0], color=GREEN, stroke_width=6))], rt=.4)
        t.at("a steady wind blow", FadeIn(w), FadeIn(T("wind", -3.6, .3, 44, HAND)))
        t.at("The cart moves away", c.animate.shift(1.6 * RIGHT), w.animate.shift(1.6 * RIGHT), rt=1.0)
        t.at("half a metre off", FadeIn(T("wind: ½ m off", 3.6, 1.8, 46, RED)))
        t.at("it's a full metre", c.animate.shift(1.6 * RIGHT), w.animate.shift(1.6 * RIGHT), FadeIn(T("2 × wind: 1 m off", 3.6, 1.0, 46, RED)))

    def p_wind_3(self, t):
        self.show([], rt=.2)
        t.at("we call it z", FadeIn(tex(r"\dot{\mathbf z} = \mathbf y - \mathbf r", size=120, color=MEM).move_to([-3.2, .8, 0])), FadeIn(T("a memory", -3.2, -.5, 48, MEM)))
        t.at("z is part of the state", FadeIn(self.vec((("$\\mathbf x", STATE_), ("$\\mathbf z", MEM)), (3.8, .7), 74, 1.1)), FadeIn(T("a longer state", 3.8, -1.2, 46, GREEN)))

    def p_wind_4(self, t):
        self.show([FadeIn(self.vec((("$\\mathbf x", STATE_), ("$\\mathbf z", MEM)), (-5.0, .6), 74, 1.1))], rt=.4)
        t.at("yourself in the notebook", FadeIn(T("larger A and B: your job", 1.8, 1.9, 44, GREEN)))
        t.at("you call L Q R again", FadeIn(self.block("LQR", (-1.9, .6), GREEN, 2.2, 1.4, 56)), FadeIn(arrow2([-3.7, .6, 0], [-3.05, .6, 0], WHITE)))
        t.at("gains for everything", FadeIn(tex(r"\mathbf u = -K\,\mathbf x - K_i\,\mathbf z", size=78, color=PUSH).move_to([2.9, .6, 0])))

    def p_wind_5(self, t):
        g, P, c = self.wplot([(W0, RED, 6), (WI, MEM, 9), (WI2, GREEN, 7)])
        self.show([FadeIn(g), FadeIn(c[0].set_stroke(opacity=.5)), FadeIn(T("without z", 0, 0, 36, RED).move_to(P(7.5, .6)))], rt=.4)
        t.at("eighteen centimetres", FadeIn(c[1]), FadeIn(T("with z: 18 cm,", 4.7, 1.6, 40, MEM)))
        t.at("after five seconds", FadeIn(T("then 0", 4.7, .95, 44, MEM)))
        t.at("with twice the wind", FadeIn(c[2]), FadeIn(T("2 × wind: also 0", 4.65, -.4, 35, GREEN)))

    def p_wind_6(self, t):
        self.show([FadeIn(tex(r"\dot{\mathbf z} = \mathbf y - \mathbf r", size=110, color=MEM).move_to([0, 1.2, 0]))], rt=.4)
        t.at("exactly zero", FadeIn(T("Why exactly zero?", 0, -.7, 62, EST)))

    def p_wind_7(self, t):
        self.show([FadeIn(T("everything at rest", 0, 2.1, 50))], rt=.4)
        t.at("z is at rest", FadeIn(tex(r"\dot{\mathbf z} = 0", size=110, color=MEM).move_to([-3.2, .5, 0])))
        t.at("the difference is zero", FadeIn(arrow2([-1.2, .5, 0], [.4, .5, 0], WHITE)), FadeIn(tex(r"\mathbf y = \mathbf r", size=110, color=GREEN).move_to([2.8, .5, 0])))
        t.at("to know the wind", FadeIn(T("the wind? we don't need to know it", 0, -1.5, 46)))

    def p_wind_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("Add the summed error", "summed error = one more state", MEM), ("constant pushes disappear", "constant pushes disappear", GREEN), ("that the loop is stable", "if stable, and not at the limit", IN_)], 0, 1.3, 1.3, 52)

    # ============================================================ 8 - guess
    def p_guess_1(self, t):
        v = self.vec(self.FOUR, (3.4, .1))
        self.show([FadeIn(self.held((-3.9, -1.9), 7)), FadeIn(v)], rt=.4)
        t.at("a sensor for the angle", FadeIn(T("✓", 5.8, v[0][0].get_y(), 56, GREEN)), FadeIn(T("✓", 5.8, v[0][2].get_y(), 56, GREEN)))
        t.at("but none for how fast", FadeIn(T("?", 5.8, v[0][1].get_y(), 56, RED)), FadeIn(T("?", 5.8, v[0][3].get_y(), 56, RED)))

    def p_guess_2(self, t):
        rng = np.random.default_rng(3)
        x = np.linspace(0, 1, 90)
        n = lambda s: VMobject(color=RED, stroke_width=5).set_points_as_corners([[-5.8 + 4.6 * a, .9 + s * b, 0] for a, b in zip(x, rng.standard_normal(90))])
        self.show([], rt=.2)
        t.at("You could take differences", FadeIn(n(.45)), FadeIn(T("differences: noise", -3.5, -.8, 44, RED)))
        t.at("make a good guess", FadeIn(T("a good guess", 3.3, .9, 62, GUESS)))

    def p_guess_3(self, t):
        self.show([FadeIn(self.held((-4.6, -1.6), 6, .75)), FadeIn(T("real", -4.6, 1.9, 44, ANG))], rt=.4)
        b = self.held((1.3, -1.5), 6, .72)
        t.at("inside the computer", FadeIn(RoundedRectangle(width=5.2, height=4.4, corner_radius=.2, color=GUESS, stroke_width=6).move_to([2.6, 0, 0])), FadeIn(b.set_opacity(.65)), FadeIn(T("copy", 4.3, 1.7, 44, GUESS)))
        t.at("it gets the same push", FadeIn(arrow2([-2.4, -2.0, 0], [-.2, -2.0, 0], PUSH, sw=9)), FadeIn(T("same push", -1.5, -1.5, 36, PUSH)))
        t.at("called an observer", FadeIn(T("observer", 4.0, .6, 38, GUESS)))
        t.at("x hat", FadeIn(tex(r"\hat{\mathbf x}", size=90, color=GUESS).move_to([4.0, -.7, 0])))

    def p_guess_4(self, t):
        q = MathTex(r"\dot{\hat{\mathbf x}}", "=", r"A\hat{\mathbf x} + B\mathbf u", "+", "L", r"(\mathbf y - C\hat{\mathbf x})", font_size=104).move_to([0, 1.0, 0])
        self.show([FadeIn(q[:3])], rt=.4)
        x = q[5].get_x()
        t.at("What does the sensor say", FadeIn(q[5].set_color(MEAS)), FadeIn(T("sensor − copy", x, -.3, 44, MEAS)))
        t.at("through a gain L", FadeIn(q[3:5]))
        t.at("towards the truth", FadeIn(T("the difference pulls the copy", 0, -1.6, 50, GREEN)))

    def p_guess_5(self, t):
        self.show([FadeIn(T("the letter L", 0, 2.0, 50, EST))], rt=.4)
        t.at("is a matrix of gains", FadeIn(self.card(["here: a gain", "for the guess"], (-3.4, 0, 0), 5.2, 48, GUESS)))
        t.at("the loop L", FadeIn(self.card(["last lecture:", "the loop C G"], (3.4, 0, 0), 5.2, 48, GREY_B)))

    def p_guess_6(self, t):
        self.show([], rt=.2)
        t.at("the truth minus the guess", FadeIn(tex(r"\mathbf e = \mathbf x - \hat{\mathbf x}", size=104).move_to([0, 1.5, 0])))
        t.at("The change of the error", FadeIn(tex(r"\dot{\mathbf e} = (A - L\,C)\,\mathbf e", size=120, color=GREEN).move_to([0, -.2, 0])))
        t.at("what the sensor sees", FadeIn(T("C: what the sensor sees", 0, -1.8, 46, MEAS)))

    def p_guess_7(self, t):
        self.show([], rt=.2)
        t.at("Before, we had", FadeIn(tex(r"A - B\,K", size=120, color=PUSH).move_to([-3.4, 1.1, 0])))
        t.at("Now we have", FadeIn(tex(r"A - L\,C", size=120, color=GUESS).move_to([3.4, 1.1, 0])))
        t.at("seen in a mirror", FadeIn(DashedLine([0, 2.2, 0], [0, -.4, 0], color=WHITE, stroke_width=6)))
        t.at("turn the matrices", FadeIn(tex(r"A^T,\ C^T \ \to\ L^T", size=88, color=GREEN).move_to([0, -1.1, 0])))
        t.at("called duality", FadeIn(T("duality", 0, -2.2, 52, EST)))

    def p_guess_8(self, t):
        self.show([FadeIn(self.road(-1.6)), FadeIn(self.side_car((-3.2, -1.4), 1.4))], rt=.4)
        t.at("reads the speed", FadeIn(T("“20 … 20 … 21 …”", 2.6, 1.2, 50, MEAS)))
        t.at("where you are", FadeIn(T("Where are you?", 2.6, -.2, 56, EST)))

    def p_guess_9(self, t):
        self.show([FadeIn(self.road(-1.8)), FadeIn(self.side_car((-4.2, -1.6), 1.0)), FadeIn(self.side_car((3.6, -1.6), 1.0, HAND))], rt=.4)
        t.at("the same numbers", FadeIn(T("same speed", -4.2, .1, 42, MEAS)), FadeIn(T("same speed", 3.6, .1, 42, MEAS)))
        t.at("isn't observable", FadeIn(T("the place: not observable", 0, 2.1, 52, RED)))
        t.at("as fast as you like", FadeIn(T("all observable: any speed of the guess", 0, 1.1, 44, GREEN)))

    def p_guess_10(self, t):
        g, P, c = self.plot([(OB[:, 1], ANG, 9), (OB[:, 1] - OB[:, 5], GUESS, 7)], (-1.1, .9), 2, (0,), "speed of the angle")
        self.show([FadeIn(self.held((4.9, -1.4), 6, .62))], rt=.4)
        t.at("We measure the angle", FadeIn(T("angle ✓  hand ✓", 4.7, 1.9, 33, MEAS)))
        t.at("The guess starts at zero", FadeIn(g), FadeIn(c[0]))
        t.at("less than one second", FadeIn(c[1]), FadeIn(T("truth", 0, 0, 38, ANG).move_to(P(1.5, .75))), FadeIn(T("guess", 0, 0, 38, GUESS).move_to(P(1.5, .5))))

    def p_guess_11(self, t):
        self.show([], rt=.2)
        t.at("If it's slow", FadeIn(self.card(["slow:", "an old guess"], (-3.4, 1.0, 0), 5.0, 46, GREY_B)))
        t.at("If it's very fast", FadeIn(self.card(["fast:", "believes noise"], (3.4, 1.0, 0), 5.0, 46, RED)))
        t.at("The Kalman filter", FadeIn(T("Kalman filter: same form,", 0, -1.1, 50, GREEN)))
        t.at("finds the best L", FadeIn(T("best L from the noise", 0, -1.9, 50, GREEN)))

    def p_guess_12(self, t):
        self.show([], rt=.2)
        self.rows(t, [("a copy of the system", "observer = a copy in the computer", GUESS), ("The sensor pulls it", "the sensor pulls it to the truth", MEAS), ("the numbers that you cannot", "it knows what you can't measure", GREEN)], 0, 1.3, 1.3, 52)

    # ============================================================ 9 - both
    def p_both_1(self, t):
        self.show([], rt=.2)
        t.at("a K that works", FadeIn(self.block("K", (-3.6, 1.1), PUSH, 2.4, 1.6, 80)), FadeIn(T("wants the truth", -3.6, -.3, 42, PUSH)))
        t.at("an observer that only", FadeIn(self.block("L", (3.6, 1.1), GUESS, 2.4, 1.6, 80)), FadeIn(T("has a guess", 3.6, -.3, 42, GUESS)))
        t.at("just use the guess", FadeIn(tex(r"\mathbf u = -K\,\hat{\mathbf x}\ \ ?", size=100, color=EST).move_to([0, -1.7, 0])))

    def p_both_2(self, t):
        q = MathTex(r"\begin{bmatrix}\dot{\mathbf x}\\ \dot{\mathbf e}\end{bmatrix}=", r"\begin{bmatrix} A-BK & BK\\ 0 & A-LC\end{bmatrix}", r"\begin{bmatrix}\mathbf x\\ \mathbf e\end{bmatrix}", font_size=92).move_to([0, 1.0, 0])
        self.show([FadeIn(q)], rt=.4)
        t.at("only depends on itself", FadeIn(T("error: only itself", -3.2, -.9, 46, GUESS)))
        t.at("a small extra kick", FadeIn(T("state: a small kick", 3.2, -.9, 46, PUSH)))
        t.at("as long as there", FadeIn(T("until the error is gone", 3.2, -1.7, 42)))

    def p_both_3(self, t):
        e1, e2 = np.linalg.eigvals(A - B @ K), np.linalg.eigvals(A - LG @ CM)
        g, P = self.smap_((2.2, -.1), .5, (-15.5, 3), 5.4, names=False)
        self.show([FadeIn(g)], rt=.4)
        ok = lambda z: P(complex(z.real, z.imag * .45))
        t.at("all the poles of the controller", *[FadeIn(self.x_(ok(z), PUSH)) for z in e1], FadeIn(T("controller", 5.1, 1.0, 40, PUSH)))
        t.at("all the poles of the observer", *[FadeIn(self.x_(ok(z), GUESS)) for z in e2], FadeIn(T("observer", 5.1, .3, 40, GUESS)))
        t.at("the separation principle", FadeIn(T("separation", 5.1, -.9, 40, GREEN)), FadeIn(T("principle", 5.1, -1.5, 40, GREEN)))

    def p_both_4(self, t):
        self.show([], rt=.2)
        t.at("K from L Q R", FadeIn(self.block("LQR", (-4.4, .6), PUSH, 2.8, 1.6, 64)))
        t.at("L from the Kalman", FadeIn(T("+", -2.4, .6, 70)), FadeIn(self.block("Kalman", (-.1, .6), GUESS, 3.4, 1.6, 60)))
        t.at("L Q G", FadeIn(T("=", 2.2, .6, 70)), FadeIn(self.block("LQG", (4.4, .6), GREEN, 2.8, 1.6, 68)))

    def p_both_5(self, t):
        g, P = self.gifted(.18)
        self.show([FadeIn(g)], rt=.4)
        t.at("with the observer inside", g[3].animate.set_stroke(opacity=.4), FadeIn(self.zc(P, LO, RED)))
        t.at("sixty one degrees", FadeIn(T("phase margin", 4.6, 1.5, 42, IN_)), FadeIn(T("61°", 4.6, .8, 54, EST)))
        t.at("only twenty three", FadeIn(T("→ 23°", 4.6, 0, 60, RED)))

    def p_both_6(self, t):
        self.show([FadeIn(T("1978", 0, 1.8, 70, EST))], rt=.4)
        t.at("no guaranteed margins", FadeIn(T("LQG: no guaranteed margins", 0, .4, 58, RED)))
        t.at("Two perfect designs", FadeIn(T("perfect + perfect = fragile?", 0, -1.1, 52)))

    def p_both_7(self, t):
        self.show([], rt=.2)
        t.at("if your model is right", FadeIn(self.card(["model right:", "stable"], (-3.4, 1.0, 0), 5.0, 48, GREEN)))
        t.at("a little bit wrong", FadeIn(self.card(["model a bit", "wrong: ?"], (3.4, 1.0, 0), 5.0, 48, RED)))
        t.at("draw the curve", FadeIn(T("draw the curve, check the peak of S", 0, -1.5, 48, EST)))

    def p_both_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("the controller and the observer", "design them separately", GREEN), ("check the margins together", "check them together", RED)], 0, .7, 1.6, 64)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.held((-4.0, -1.9), 5))], rt=.4)
        t.at("K times x", FadeIn(tex(r"\mathbf u = -K\,\mathbf x", size=100, color=PUSH).move_to([2.6, 1.0, 0])))
        t.at("moves the eigenvalues", FadeIn(tex(r"A - B\,K", size=100, color=GREEN).move_to([2.6, -.6, 0])))

    def p_recap_2(self, t):
        self.show([], rt=.2)
        self.rows(t, [("your push reaches everything", "1 · test: is it controllable?", HAND), ("the places of the poles", "2 · choose the places", GREEN), ("you write a bill", "or write a bill: LQR", EST), ("good margins as", "good margins: a present", GREEN)], 0, 1.7, 1.15, 50)

    def p_recap_3(self, t):
        self.show([], rt=.2)
        self.rows(t, [("a memory to the state", "wind: a memory", MEM), ("a copy in the computer", "no sensor: a copy", GUESS), ("check them together", "design apart, check together", RED)], 0, 1.3, 1.3, 54)

    def p_recap_4(self, t):
        self.show([FadeIn(self.road(-1.9, -6.2, -.4)), FadeIn(self.cart(-3.3, -1.9)), FadeIn(self.broom((-3.3, -.95), 5, .8))], rt=.4)
        t.at("The test, the placement", FadeIn(self.card(["your notebook:", "test · placement · LQR", "memory · observer"], (3.0, .8, 0), 6.0, 42, GREEN)))
        t.at("you only see the cart", FadeIn(T("you only see the cart", 3.0, -1.6, 44, EST)))

    def p_recap_5(self, t):
        self.show([FadeIn(self.held((-4.6, -1.9), 9, .9))], rt=.4)
        s = sat(np.array([1.6, .4, 0]), 3.4, .5)
        t.at("A satellite can turn", FadeIn(s), FadeIn(Arc(radius=1.6, start_angle=.9, angle=2.2, arc_center=[1.6, .4, 0], color=IN_, stroke_width=10).add_tip(tip_length=.3)))
        t.at("with a quaternion", FadeIn(tex(r"\mathbf q", size=130, color=EST).move_to([5.0, .5, 0])), FadeIn(T("next: to space", 3.2, -1.8, 50, GREEN)))
