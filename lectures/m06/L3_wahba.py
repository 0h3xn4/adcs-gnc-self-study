"""m06.L3 - Static attitude determination: the pictures.

The words are in L3_wahba.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture does not say how A follows from the two triads (exercise of the
lesson), does not show the components or signs of z in K, never connects the smallest loss with
the largest eigenvalue, says nothing about the smallest eigenvalue, and gives no error about the
axis that is perpendicular to two arrows (derivation D5). In this file the attitudes come from
scipy, and K from its defining property, so the file holds neither recipe.
Sources: L3_wahba.sources.md.
"""

from manim import *
import numpy as np
from scipy.spatial.transform import Rotation

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

SEEN, MAP, LAKE = EST, CLOUD, "#4aa3df"

# ---------------------------------------------------------------------------- the hill: three landmarks (deg to the east of north)
SAYS = np.array([30.0, 34.0, 29.0])                       # church, lake, tower
ON_MAP = np.array([75.0, 5.0, -40.0])                     # their directions on the map, from north to the east
LOOK = SAYS.mean()
assert LOOK == 31 and ((SAYS - 31) ** 2).tolist() == [1, 9, 4] and ((SAYS - 40) ** 2).tolist() == [100, 36, 121]
W3 = np.array([1, 1 / 9, 1])
assert f"{(W3 @ SAYS) / W3.sum():.1f}" == "29.7" and (W3 @ SAYS) / W3.sum() < LOOK


def loss(g):
    return ((SAYS[:, None] - np.atleast_1d(g)) ** 2).sum(0)


assert loss(np.linspace(0, 90, 901)).argmin() == 310 and loss(31)[0] == 14 and loss(40)[0] == 257

# ---------------------------------------------------------------------------- a corner with numbers
V1, V2 = np.array([1, 0, 0.0]), np.array([.6, .8, 0])
T2 = np.cross(V1, V2)
assert np.allclose(T2, [0, 0, .8]) and np.allclose(np.cross(V1, T2 / .8), [0, -1, 0])


# ---------------------------------------------------------------------------- snapshots: sun sensor 0.1 deg, magnetometer 1 deg, 70 degrees apart
def noisy(rng, v, s):
    """Unit vectors around v with an error of s (radians) in each of the two directions across v."""
    e = unit(np.cross(v, [.3, .5, .81]))
    f = np.cross(v, e)
    n = s * rng.normal(size=2)
    return unit(v + n[0] * e + n[1] * f)


def typical(first, second, s1, s2, runs=4000, seed=2):
    """RMS error (deg) if the first arrow is trusted completely (scipy: an infinite weight).
    The script speaks of 20,000 snapshots: that run is in verification/m06/lectures_v7_check.py."""
    rng = np.random.default_rng(seed)
    e = [Rotation.align_vectors([noisy(rng, first, s1), noisy(rng, second, s2)], [first, second], weights=[np.inf, 1])[0].magnitude() for _ in range(runs)]
    return np.degrees(np.sqrt(np.mean(np.square(e))))


SUN, MAG = V1, np.array([np.cos(70 * D), np.sin(70 * D), 0])
GOOD, BAD = typical(SUN, MAG, .1 * D, 1 * D), typical(MAG, SUN, 1 * D, .1 * D)
assert f"{GOOD:.1f}" == "1.1" and f"{BAD:.1f}" == "1.5" and GOOD < .75 * BAD


def stars(runs=400, s=5 / 3600 * D, seed=1):
    """Median error (arcsec) with two and with ten stars in a field of 10 by 10 degrees."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(runs):
        p = rng.uniform(-5, 5, (10, 2)) * D
        S = np.array([unit([*q, 1]) for q in p])
        M = np.array([noisy(rng, v, s) for v in S])
        a = Rotation.align_vectors(M[:2], S[:2], weights=[np.inf, 1])[0].magnitude()
        out.append([a, Rotation.align_vectors(M, S)[0].magnitude()])
    return np.degrees(np.median(out, 0)) * 3600


TWO, TEN = stars()
assert 50 < TWO < 60 and 15 < TEN < 18 and 2.7 < TWO / TEN < 3.5

# ---------------------------------------------------------------------------- the small hill: a matrix with two rows
K2 = np.array([[2, 1], [1, 2.0]])


def height(a):
    q = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
    return np.einsum("i...,ij,j...->...", q, K2, q)


_d = np.array([1, 1]) / np.sqrt(2)
assert height(0) == 2 and np.isclose(height(45), 3) and np.allclose(K2 @ _d, 3 * _d) and np.linspace(0, 180, 181)[height(np.linspace(0, 180, 181)).argmax()] == 45


# ---------------------------------------------------------------------------- two arrows with the same error: the worst error, in units of one arrow
def worst(deg):
    b = np.array([[1, 0, 0], [np.cos(deg * D), np.sin(deg * D), 0]])
    return np.sqrt(np.linalg.eigvalsh(np.linalg.inv(sum(np.eye(3) - np.outer(v, v) for v in b))).max())


assert np.isclose(worst(90), 1) and round(worst(20)) == 4 and round(worst(5)) == 16
assert 360 * 180 * 360 > 2e7


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "pairs.3": "what connects the two lists?",
        "first.8": "the good answer: 1.1°",
        "wish.1": "how do we find the rotation?",
        "wish.4": "the second trick: a small table",
        "wish.5": "what does the table mean?",
        "peak.6": "which q is the best?",
        "peak.11": "no search any more",
        "quest.7": "are your lines right?",
        "good.6": "two star cameras: how to mount them?",
    }

    # ============================================================ shared pictures
    def church(self, x, y, k=1.0):
        return VGroup(Rectangle(width=1.0, height=.6, stroke_width=0, fill_color=GREY_A, fill_opacity=1).move_to([.25, .3, 0]), Rectangle(width=.4, height=1.0, stroke_width=0, fill_color=WHITE, fill_opacity=1).move_to([-.35, .5, 0]),
                      Polygon([-.6, 1.0, 0], [-.1, 1.0, 0], [-.35, 1.55, 0], stroke_width=0, fill_color=RED, fill_opacity=1), Polygon([-.15, .6, 0], [.85, .6, 0], [.35, .95, 0], stroke_width=0, fill_color=RED_E, fill_opacity=1)).scale(k).move_to([x, y, 0])

    def lake(self, x, y, k=1.0):
        return VGroup(Ellipse(width=1.5, height=.7, stroke_width=0, fill_color=LAKE, fill_opacity=1), Ellipse(width=.8, height=.5, stroke_width=0, fill_color=LAKE, fill_opacity=1).shift([.5, .18, 0])).scale(k).move_to([x, y, 0])

    def mast(self, x, y, k=1.0):
        return VGroup(Polygon([-.28, 0, 0], [.28, 0, 0], [.08, 1.3, 0], [-.08, 1.3, 0], stroke_width=0, fill_color=GREY_B, fill_opacity=1), Dot([0, 1.35, 0], radius=.13, color=RED)).scale(k).move_to([x, y, 0])

    def marks(self, deg, R, o, k=.6, only=(0, 1, 2)):
        """Church, lake and tower around o, for somebody who looks deg to the east of north (up)."""
        g = VGroup()
        for j in only:
            a = np.radians(90 - (ON_MAP[j] - deg))
            g.add((self.church, self.lake, self.mast)[j](o[0] + R * np.cos(a), o[1] + R * np.sin(a), k))
        return g

    def paper(self, o, deg=0.0, k=1.0):
        """The map, turned by deg to the right."""
        o = pic(o)
        g = VGroup(RoundedRectangle(width=4.2, height=4.0, corner_radius=.15, color=WHITE, fill_color="#5b5237", fill_opacity=1, stroke_width=4),
                   self.church(1.35, .45, .5), self.lake(.15, 1.35, .6), self.mast(-1.05, 1.0, .6), arrow2([-1.5, -1.6, 0], [-1.5, -.5, 0], RED, sw=7), txt("N", 34, RED).move_to([-1.05, -.85, 0]), Dot(ORIGIN, radius=.12, color=EST))
        return g.scale(k).rotate(-np.radians(deg), about_point=ORIGIN).shift(o)

    def rays(self, o, L, deg, color, dashed=False, sw=8, only=(0, 1, 2), off=(0, 0, 0)):
        """Arrows to the landmarks, for somebody who looks deg to the east of north (up is where they look)."""
        g = VGroup()
        for j in only:
            a = np.radians(90 - (ON_MAP[j] - deg - off[j]))
            q = pic(o) + L * np.array([np.cos(a), np.sin(a), 0])
            g.add(DashedLine(pic(o), q, color=color, stroke_width=sw, dash_length=.16) if dashed else arrow2(pic(o), q, color, sw=sw))
        return g

    def you(self, o):
        o = pic(o)
        return VGroup(Circle(.22, color=EST, fill_color=EST, fill_opacity=1).move_to(o), Triangle(color=EST, fill_color=EST, fill_opacity=1).scale(.13).move_to(o + .36 * UP))

    def corner(self, at, R=np.eye(3), k=1.5, colors=(EST, CLOUD, GREEN), names=(None, None, None), sw=11):
        """Three edges at right angles; the rows of R are the edges."""
        v = View(25, 24).at(at, k)
        return frame3(v, lambda: R, list(names), list(colors), sw=sw, live=False)

    TURN = R3(.55) @ R1(-.5)
    CUT = View(25, 24)

    def wood(self, at, k=1.3, R=np.eye(3)):
        """Three walls of a wooden corner."""
        v = View(25, 24).at(at, k)
        O = np.zeros(3)
        g = VGroup()
        for (i, j), c in (((0, 1), "#8a6a3e"), ((1, 2), "#a58049"), ((0, 2), "#6f5530")):
            g.add(Polygon(*[v.p(q) for q in (O, R[i], R[i] + R[j], R[j])], color=WHITE, stroke_width=3, fill_color=c, fill_opacity=.95))
        return g

    def boxes(self, vals, at, w=1.15, h=.95, size=44, color=EST, hot=()):
        """A table with 3 x 3 cells."""
        o = pic(at)
        g = VGroup()
        for i in range(3):
            for j in range(3):
                q = o + np.array([(j - 1) * w, (1 - i) * h, 0])
                on = (i, j) in hot
                g.add(Rectangle(width=w, height=h, color=color, stroke_width=4, fill_color=EST, fill_opacity=.35 if on else 0).move_to(q))
                s = vals[i][j]
                if s != "":
                    g.add(txt(s, size, WHITE if on else GREY_B).move_to(q))
        return g

    def loss_plot(self, o=(-5.4, -2.2), w=7.4, h=4.3):
        g, P = self.graph((20, 42), (0, 330), (), xname="guess (°)", o=o, w=w, h=h, yname="loss")
        g[2].move_to(P(31, 0) + .82 * DOWN)
        for v in (20, 31, 40):
            g.add(txt(str(v), 34, GREY_B).move_to(P(v, 0) + .38 * DOWN))
        x = np.linspace(20.7, 41.4, 80)
        return g, P, self.curve(P, x, loss(x), EST, 8)

    # ============================================================ opening
    def p_open_1(self, t):
        o = (-3.2, -1.9)
        self.show([FadeIn(self.you(o))], rt=.4)
        t.at("a map in your hands", FadeIn(m := self.paper((3.4, -.2), 40, 1.0)))
        t.at("a church over there", FadeIn(self.marks(LOOK, 3.6, o, .8, (0,))))
        t.at("a lake over there", FadeIn(self.marks(LOOK, 3.6, o, .8, (1,))))
        t.at("you turn the map", m.animate.rotate(np.radians(40 + 31), about_point=np.array([3.4, -.2, 0])), rt=1.8)

    def p_open_2(self, t):
        s = sat((-3.4, .2, 0), 3.0)
        self.show([FadeIn(s)], rt=.4)
        t.at("it's tumbling", s.animate.rotate(1.9), rt=1.6)
        t.at("how fast it turns", FadeIn(T("gyro: how fast", 3.0, 1.0, 50, GREEN)))
        t.at("where the satellite is pointing", FadeIn(T("but from where?", 3.0, -.4, 50, RED)))

    def p_open_3(self, t):
        o = np.array([-1.6, -.6, 0])
        self.show([FadeIn(sat(o, 1.8))], rt=.4)
        for cue, q, s, c in (("There's the sun", (3.0, 2.0), "sun", EST), ("There's the magnetic field", (-4.6, 1.6), "field", "#ff8a80"), ("There are the stars", (.2, 2.3), "stars", WHITE)):
            u = unit(np.array([*q, 0]) - o)
            t.at(cue, FadeIn(arrow2(o + .8 * u, o + 2.6 * u, c, sw=10)), FadeIn(T(s, *(o + 3.25 * u)[:2], 42, c)))
        t.at("a map of all of them", FadeIn(self.card(["map of the sky"], (4.2, -1.6, 0), 4.0, 40, CLOUD)))

    def p_open_4(self, t):
        o = (-2.8, -2.2)
        self.show([FadeIn(self.you(o)), FadeIn(self.marks(0, 4.0, o, .75, (0, 1)).shift(.0 * UP))], rt=.4)
        t.at("The church says", FadeIn(self.rays(o, 2.9, 0, SEEN, only=(0,), off=(0, 0, 0))))
        t.at("the lake says", FadeIn(self.rays(o, 2.9, 0, SEEN, only=(1,), off=(0, 12, 0))))
        t.at("never fits perfectly", FadeIn(T("it never fits", 4.2, 1.2, 52, RED)), FadeIn(T("perfectly", 4.2, .5, 52, RED)))

    def p_open_5(self, t):
        self.show([FadeIn(T("two answers", 0, 2.4, 46))], rt=.4)
        t.at("nineteen sixty four", FadeIn(T("1964", -3.3, 1.2, 84, CLOUD)), FadeIn(T("with a pencil", -3.3, -.2, 44)))
        t.at("a year later", FadeIn(T("1965", 3.3, 1.2, 84, EST)), FadeIn(T("the best answer", 3.3, -.2, 44)))

    def p_open_6(self, t):
        self.goals(t, ["Attitude from two arrows", "The best attitude from many arrows", "Why an eigenvector is the answer", "How good the answer is"],
                   ["from two arrows", "from many arrows", "why an eigenvector", "how good your answer"], "After this lecture", 44, .6)

    # ============================================================ 1 - pairs
    def p_pairs_1(self, t):
        v = View(25, 24).at((-3.4, -.7), 2.0)
        s = unit([.5, .6, .75])
        self.show([FadeIn(frame3(v, lambda: np.eye(3), [None] * 3, [GREY_B] * 3, live=False, sw=6))], rt=.4)
        t.at("the direction to the sun", FadeIn(Vec3(v, lambda: 1.4 * s, SEEN, None, live=False, sw=11)), FadeIn(T("sun", -1.5, 2.2, 42, SEEN)))
        t.at("with three numbers", FadeIn(tex(r"\mathbf b = \begin{bmatrix} 0.46\\0.55\\0.69 \end{bmatrix}", size=72, color=SEEN).move_to([3.0, .8, 0])))
        t.at("the length one", FadeIn(tex(r"|\mathbf b| = 1", size=72).move_to([3.0, -1.7, 0])))

    def p_pairs_2(self, t):
        self.show([FadeIn(self.card(["satellite", "measures"], (-3.5, 1.2, 0), 4.4, 44, SEEN))], rt=.4)
        t.at("An almanac tells us", FadeIn(self.card(["map", "knows"], (3.5, 1.2, 0), 4.4, 44, MAP)))
        t.at("this one r", FadeIn(tex(r"\mathbf r", size=130, color=MAP).move_to([3.5, -1.3, 0])), FadeIn(tex(r"\mathbf b", size=130, color=SEEN).move_to([-3.5, -1.3, 0])))
        t.at("one real arrow", FadeIn(T("the same arrow", 0, -2.6, 42)))

    def p_pairs_3(self, t):
        self.show([], rt=.2)
        t.at("The attitude matrix", FadeIn(VGroup(*self.flow([["$\\mathbf r"], ["$\\mathbf A"], ["$\\mathbf b"]], 1.0, [MAP, WHITE, SEEN], w=2.8, msize=92))))
        t.at("b is A times r", FadeIn(tex(r"\mathbf b = \mathbf A\,\mathbf r", size=120).move_to([0, -1.5, 0])))

    def p_pairs_4(self, t):
        m = tex(r"\mathbf b", r"=", r"\mathbf A", r"\,", r"\mathbf r", size=150).move_to([0, 1.0, 0])
        self.show([FadeIn(m)], rt=.4)
        t.at("Now we know b", m[0].animate.set_color(GREEN), m[4].animate.set_color(GREEN))
        t.at("we're looking for A", m[2].animate.set_color(EST), FadeIn(T("known: b and r     wanted: A", 0, -1.2, 48)))

    def p_pairs_5(self, t):
        v = View(25, 24).at((-3.2, -.5), 2.4)
        self.show([FadeIn(spacecraft(v, lambda: np.eye(3), .9, live=False)), FadeIn(Vec3(v, lambda: 1.6 * unit([.5, .6, .75]), SEEN, None, live=False, sw=11))], rt=.4)
        t.at("Do you know your attitude", FadeIn(T("One arrow:", 3.2, .9, 52)), FadeIn(T("enough?", 3.2, 0, 64, EST)))

    def p_pairs_6(self, t):
        a = ValueTracker(0)
        v = View(25, 14).at((-2.0, .3), 1.9)
        s = np.array([0, 1.0, 0])
        c = spacecraft(v, lambda: R2(a.get_value()), .95)
        self.show([FadeIn(Line(v.p(-1.9 * s), v.p(1.9 * s), color=GREY_B, stroke_width=9)), FadeIn(c)], rt=.4)
        t.at("The spit points to the sun", FadeIn(Circle(.55, color=EST, fill_color=EST, fill_opacity=1).move_to(v.p(3.9 * s))), FadeIn(arrow2(v.p(1.5 * s), v.p(3.3 * s), SEEN, sw=11)))
        t.at("You can turn the chicken", a.animate.set_value(3.6), rt=3.0)
        t.at("one turn stays", FadeIn(T("one turn stays open", 0, -2.5, 50, RED)))
        self.stop(c)

    def p_pairs_7(self, t):
        self.show([], rt=.2)
        t.at("needs three numbers", FadeIn(T("attitude: 3 numbers", 0, 1.6, 54)))
        t.at("only two of them", FadeIn(T("arrow: 3 numbers, 2 are free", 0, .3, 50, SEEN)))
        t.at("Two is less", FadeIn(tex(r"2 < 3", size=110, color=RED).move_to([0, -1.5, 0])))

    def p_pairs_8(self, t):
        o = (-3.4, -2.2)
        self.show([FadeIn(T("2 + 2 = 4", 3.4, 2.0, 60, SEEN)), FadeIn(self.you(o))], rt=.4)
        t.at("one number too many", FadeIn(T("needed: 3", 3.4, 1.1, 48)))
        t.at("is fixed on the map", FadeIn(self.rays(o, 4.0, 10, MAP, True, only=(0, 1))), FadeIn(T("map: 70°", 3.4, -.6, 46, MAP)))
        t.at("a slightly different angle", FadeIn(self.rays(o, 3.6, 10, SEEN, only=(0, 1), off=(0, 9, 0))), FadeIn(T("seen: 79°", 3.4, -1.5, 46, SEEN)))
        assert ON_MAP[0] - ON_MAP[1] == 70

    def p_pairs_9(self, t):
        o = np.array([-3.0, 0, 0])
        self.show([FadeIn(arrow2(o + [0, .5, 0], o + [3.0, .5, 0], SEEN, sw=11))], rt=.4)
        t.at("in the same direction", FadeIn(arrow2(o + [0, -.3, 0], o + [3.0, -.3, 0], CLOUD, sw=11)))
        t.at("the opposite way", FadeIn(arrow2(o + [0, -1.1, 0], o + [-3.0, -1.1, 0], CLOUD, sw=11)))
        t.at("the same spit", FadeIn(T("the same spit", 3.8, .1, 46, RED)))
        t.at("must point in different", FadeIn(T("different directions", 0, -2.4, 50, GREEN)))

    def p_pairs_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("static attitude determination", "static attitude determination", EST), ("one picture", "one picture of the moment", WHITE), ("There's no memory", "no memory, no model", WHITE), ("need a first guess", "usually no first guess", GREEN)], 0, 1.8, 1.2, 50)

    def p_pairs_11(self, t):
        self.show([FadeIn(tex(r"\mathbf b_i \approx \mathbf A\,\mathbf r_i", size=110).move_to([0, 1.5, 0]))], rt=.4)
        t.at("One pair leaves", FadeIn(T("1 pair: a turn stays open", 0, -.3, 48, RED)))
        t.at("the full attitude", FadeIn(T("2 different pairs: everything", 0, -1.5, 48, GREEN)))

    # ============================================================ 2 - triad
    def p_triad_1(self, t):
        self.show([], rt=.2)
        t.at("Harold Black", FadeIn(T("Harold Black, 1964", 0, 1.6, 56)))
        t.at("called Triad", FadeIn(T("TRIAD", 0, .1, 96, EST)))
        t.at("a group of three", FadeIn(T("a group of three", 0, -1.6, 46)))

    def p_triad_2(self, t):
        a, b = np.array([-4.8, -.4, 0]), np.array([-2.2, -.4, 0])
        self.show([], rt=.2)
        t.at("two crooked arrows", *[FadeIn(arrow2(q, q + 1.9 * np.array([np.cos(x), np.sin(x), 0]), c, sw=10)) for q, c, d in ((a, SEEN, 0), (b, MAP, .7)) for x in (.4 + d, 1.5 + d)], FadeIn(T("hard", -3.4, -1.6, 48, RED)))
        t.at("a wooden corner", FadeIn(self.wood((3.4, .2), 1.6)))
        t.at("then it's easy", FadeIn(T("easy", 3.4, -1.6, 48, GREEN)))
        t.at("let's build corners", FadeIn(T("so: build corners", 0, -2.6, 48, EST)))

    def build_(self, n):
        """The corner of the two arrows V1 and V2, with n edges."""
        v = View(-50, 26).at((-3.2, -.6), 2.6)
        e = (V1, T2 / .8, np.cross(V1, T2 / .8))
        g = VGroup(Vec3(v, lambda: V1, GREY_A, None, live=False, sw=7), Vec3(v, lambda: V2, GREY_A, r"\mathbf v_2", live=False, sw=7))
        for k in range(n):
            g.add(Vec3(v, lambda k=k: e[k], (EST, CLOUD, GREEN)[k], (r"\mathbf t_1", r"\mathbf t_2", r"\mathbf t_3")[k], live=False, sw=12))
        return g, v

    def p_triad_3(self, t):
        self.show([FadeIn(self.build_(0)[0])], rt=.4)
        t.at("the first arrow", FadeIn(self.build_(1)[0][-1]), FadeIn(tex(r"\mathbf t_1 = \mathbf v_1", size=84, color=EST).move_to([3.4, 1.6, 0])))

    def edges(self, n):
        return VGroup(*[tex(s, size=72, color=c).move_to([3.5, y, 0]) for s, c, y in ((r"\mathbf t_1 = \mathbf v_1", EST, 1.7), (r"\mathbf t_2 = \frac{\mathbf v_1\times\mathbf v_2}{|\mathbf v_1\times\mathbf v_2|}", CLOUD, .1), (r"\mathbf t_3 = \mathbf t_1\times\mathbf t_2", GREEN, -1.6))][:n])

    def p_triad_4(self, t):
        self.show([FadeIn(self.build_(1)[0]), FadeIn(self.edges(1))], rt=.4)
        t.at("cross the second arrow", FadeIn(self.build_(2)[0][-1]))
        t.at("divide it by its own", FadeIn(self.edges(2)[1]))

    def p_triad_5(self, t):
        self.show([FadeIn(self.build_(2)[0]), FadeIn(self.edges(2))], rt=.4)
        t.at("cross the second edge", FadeIn(self.edges(3)[2]))
        t.at("there's your corner", FadeIn(self.build_(3)[0][-1]))

    def p_triad_6(self, t):
        self.show([], rt=.2)
        t.at("The first arrow is", FadeIn(tex(r"\mathbf v_1 = \begin{bmatrix}1\\0\\0\end{bmatrix}", size=68, color=EST).move_to([-4.6, 1.2, 0])))
        t.at("The second one is", FadeIn(tex(r"\mathbf v_2 = \begin{bmatrix}0.6\\0.8\\0\end{bmatrix}", size=68).move_to([-1.0, 1.2, 0])))
        t.at("The cross product gives", FadeIn(tex(r"\mathbf v_1\times\mathbf v_2 = \begin{bmatrix}0\\0\\0.8\end{bmatrix}", size=68).move_to([3.7, 1.2, 0])))
        t.at("The second edge is", FadeIn(tex(r"\mathbf t_2 = \begin{bmatrix}0\\0\\1\end{bmatrix}", size=68, color=CLOUD).move_to([0, -1.6, 0])))

    def p_triad_7(self, t):
        self.show([*[FadeIn(tex(s, size=68, color=c).move_to([x, .9, 0])) for s, c, x in ((r"\mathbf t_1 = \begin{bmatrix}1\\0\\0\end{bmatrix}", EST, -4.2), (r"\mathbf t_2 = \begin{bmatrix}0\\0\\1\end{bmatrix}", CLOUD, 0))]], rt=.4)
        t.at("zero, minus one", FadeIn(tex(r"\mathbf t_3 = \begin{bmatrix}0\\-1\\0\end{bmatrix}", size=68, color=GREEN).move_to([4.2, .9, 0])))
        t.at("the length one", FadeIn(T("length 1, right angles", 0, -1.7, 50, GREEN)))

    def two_corners(self, k=1.75):
        return VGroup(self.corner((-3.6, .2), self.TURN, k), self.corner((3.6, .2), np.eye(3), k))

    def p_triad_8(self, t):
        g = self.two_corners()
        self.show([], rt=.2)
        t.at("Once from the two arrows of the sensors", FadeIn(g[0]), FadeIn(T("body", -3.6, -2.0, 50, SEEN)))
        t.at("the two arrows of the map", FadeIn(g[1]), FadeIn(T("map", 3.6, -2.0, 50, MAP)))

    def p_triad_9(self, t):
        g = self.two_corners()
        self.show([FadeIn(g), FadeIn(T("body", -3.6, -2.0, 50, SEEN)), FadeIn(T("map", 3.6, -2.0, 50, MAP))], rt=.4)
        t.at("the turn that puts", FadeIn(CurvedArrow(np.array([1.9, 1.6, 0]), np.array([-1.9, 1.6, 0]), angle=.8, color=WHITE, stroke_width=9)), FadeIn(tex(r"\mathbf A", size=96).move_to([0, 1.3, 0])))
        t.at("exactly one turn", FadeIn(T("exactly one", 0, -.4, 46, GREEN)))

    def p_triad_10(self, t):
        self.show([FadeIn(self.two_corners(1.3).shift(.9 * UP))], rt=.4)
        t.at("your first exercise", FadeIn(tex(r"\mathbf A = \ ?", size=110, color=EST).move_to([0, -.7, 0])))
        t.at("one short line", FadeIn(T("one short line", 0, -2.2, 46)))

    def p_triad_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("from the two measured", "1 · corner from the sensors", SEEN), ("Build the same corner", "2 · corner from the map", MAP), ("puts one into", "3 · the turn between them", GREEN)], 0, 1.4, 1.3, 52)

    # ============================================================ 3 - first
    def tilted(self, e1, e2, at=(-2.6, -.6), k=2.2):
        """The arrows with errors (turns e1 and e2, in radians) and the corner that Triad builds from them."""
        v = View(-50, 26).at(at, k)
        b1 = V1 @ R3(e1)
        b2 = V2 @ R1(e2)
        c = unit(np.cross(b1, b2))
        g = VGroup(Vec3(v, lambda: b2, RED if e2 else GREY_A, None, live=False, sw=8))
        for w, col in ((b1, EST), (c, CLOUD), (np.cross(b1, c), GREEN)):
            g.add(Vec3(v, lambda w=w: w, col, None, live=False, sw=12))
        return g

    def p_first_1(self, t):
        self.show([FadeIn(self.tilted(0, 0))], rt=.4)
        t.at("into the corner", FadeIn(T("arrow 1: as it is", 3.4, 1.0, 46, EST)))
        t.at("which way is sideways", FadeIn(T("arrow 2: sideways", 3.6, -.3, 46)))

    def p_first_2(self, t):
        g = self.tilted(0, 0)
        self.show([FadeIn(g)], rt=.4)
        t.at("push it to the side", Transform(g, self.tilted(0, .45)), rt=1.6)
        t.at("only around the first arrow", FadeIn(T("turns around arrow 1", 3.5, 1.0, 44, EST)))
        t.at("fits the first arrow perfectly", FadeIn(tex(r"\mathbf A\,\mathbf r_1 = \mathbf b_1", size=80, color=EST).move_to([3.5, -.2, 0])))
        t.at("only more or less", FadeIn(tex(r"\mathbf A\,\mathbf r_2 \approx \mathbf b_2", size=80).move_to([3.5, -1.5, 0])))

    def p_first_3(self, t):
        g = self.tilted(0, 0)
        self.show([FadeIn(g)], rt=.4)
        t.at("the first arrow is wrong", Transform(g, self.tilted(.4, 0)), rt=1.6)
        t.at("the whole corner is wrong", FadeIn(T("everything is wrong", 3.5, .8, 46, RED)))
        t.at("doesn't even notice", FadeIn(T("and nobody notices", 3.5, -.4, 46)))

    def p_first_4(self, t):
        self.show([FadeIn(T("two sensors", 0, 2.4, 46))], rt=.4)
        t.at("a good sun sensor", FadeIn(self.card(["sun sensor", "0.1°"], (-3.4, .8, 0), 4.6, 50, EST)))
        t.at("a cheap magnetometer", FadeIn(self.card(["magnetometer", "1°"], (3.4, .8, 0), 4.6, 50, "#ff8a80")))
        t.at("Which one goes first", FadeIn(T("Which one goes first?", 0, -1.8, 56)))

    def p_first_5(self, t):
        self.show([FadeIn(self.tilted(0, 0))], rt=.4)
        t.at("The better arrow", FadeIn(T("1 · sun sensor", 3.4, 1.2, 52, EST)))
        t.at("The magnetometer then", FadeIn(T("2 · magnetometer", 3.4, 0, 52)))
        t.at("around the line to the sun", FadeIn(T("the turn around the sun", 3.4, -1.0, 40)))

    def p_first_6(self, t):
        self.show([], rt=.2)
        t.at("twenty thousand snapshots", FadeIn(T("20 000 snapshots, 70° apart", 0, 2.1, 46)))
        t.at("With the sun first", FadeIn(self.bar(-2.4, -2.0, 1.8 * GOOD, GREEN, "sun first", "1.1°", 1.5, 44)))
        t.at("With the magnetic field first", FadeIn(self.bar(2.4, -2.0, 1.8 * BAD, RED, "field first", "1.5°", 1.5, 44)))

    def p_first_7(self, t):
        self.show([], rt=.2)
        t.at("the same satellite", FadeIn(T("same sensors, same data", 0, 1.4, 50)))
        t.at("in a different order", FadeIn(T("another order", 0, .1, 60, EST)))
        t.at("more than a quarter", FadeIn(T("error: more than 25 % smaller", 0, -1.4, 50, GREEN)))

    def p_first_8(self, t):
        self.show([], rt=.2)
        t.at("only a tenth of a degree", FadeIn(self.bar(-2.4, -1.9, .18, EST, "sun sensor", "0.1°", 1.5, 42)), FadeIn(self.bar(2.4, -1.9, 2.0, GREEN, "result", "1.1°", 1.5, 42)))
        t.at("comes from the magnetometer", FadeIn(T("most of it: the second arrow", 0, 2.1, 48, "#ff8a80")))

    def p_first_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("exactly two arrows", "exactly two arrows", WHITE), ("much better than", "one is much better", EST), ("it's fast", "fast, and hard to break", GREEN)], 0, 1.3, 1.3, 54)

    def dots10(self, o, w=4.4, hot=()):
        p = np.random.default_rng(14).uniform(-.43, .43, (10, 2)) * w
        g = VGroup(Square(w, color=WHITE, stroke_width=6, fill_color="#05070d", fill_opacity=1).move_to(pic(o)))
        for k, q in enumerate(p):
            c = pic(o) + np.array([q[0], q[1], 0])
            g.add(Dot(c, radius=.1, color=WHITE if not hot or k in hot else GREY_D))
            if k in hot:
                g.add(Circle(.26, color=EST, stroke_width=6).move_to(c))
        return g

    def p_first_10(self, t):
        g = self.dots10((-3.2, -.1))
        self.show([], rt=.2)
        t.at("It sees ten stars", FadeIn(g), FadeIn(T("10 stars, all good", 3.2, 1.2, 48)))
        t.at("Triad takes two", FadeOut(g), FadeIn(self.dots10((-3.2, -.1), hot=(0, 5))), FadeIn(T("TRIAD takes 2", 3.2, 0, 48, EST)))
        t.at("the other eight", FadeIn(T("8 are thrown away", 3.2, -1.2, 48, RED)))

    def p_first_11(self, t):
        self.show([], rt=.2)
        t.at("trusts its first arrow", FadeIn(T("TRIAD trusts arrow 1 completely", 0, 1.4, 52, EST)))
        t.at("the best sensor goes first", FadeIn(T("best sensor first", 0, .1, 52, GREEN)))
        t.at("only use two arrows", FadeIn(T("two arrows, never more", 0, -1.2, 52)))

    # ============================================================ 4 - best
    def p_best_1(self, t):
        o = (-1.6, -2.3)
        self.show([FadeIn(self.you(o))], rt=.4)
        for j, cue in enumerate(("A church", "a lake", "and a tower")):
            t.at(cue, FadeIn(self.marks(31, 4.3, o, .85, (j,))), FadeIn(self.rays(o, 3.2, 31, SEEN, only=(j,))), rt=.5)
        t.at("in which direction", FadeIn(T("Where am I", 4.6, 1.2, 44, EST)), FadeIn(T("looking?", 4.6, .5, 44, EST)))

    def says(self, y=.4, hide=None):
        g = VGroup()
        for j, x in enumerate((-4.2, 0, 4.2)):
            g.add(VGroup((self.church, self.lake, self.mast)[j](x, y + 1.3, 1.0), T(f"{SAYS[j]:.0f}°", x, y - .3, 72, SEEN)))
        return g

    def p_best_2(self, t):
        g = self.says()
        self.show([], rt=.2)
        t.at("thirty degrees", FadeIn(g[0]))
        t.at("The lake says", FadeIn(g[1]))
        t.at("The tower says", FadeIn(g[2]))
        t.at("as happy as possible", FadeIn(T("Which one fits best?", 0, -1.9, 52, EST)))

    def gaps(self, t, guess, cues, color):
        self.show([FadeIn(self.says(.7)), FadeIn(T(f"guess {guess}°", -4.6, -2.45, 46, color))], rt=.4)
        for j, x in enumerate((-4.2, 0, 4.2)):
            d = abs(SAYS[j] - guess)
            t.at(cues[j], FadeIn(T(f"{d:.0f}° off", x, -.6, 44)), rt=.4)
        for j, x in enumerate((-4.2, 0, 4.2)):
            t.at(cues[3 + j], FadeIn(T(f"{(SAYS[j] - guess) ** 2:.0f}", x, -1.45, 50, color)), rt=.5)
        t.at(cues[6], FadeIn(T(f"sum = {loss(guess)[0]:.0f}", 1.6, -2.45, 60, color)))

    def p_best_3(self, t):
        self.gaps(t, 40, ("ten degrees off", "six degrees off", "eleven degrees off", "One hundred, plus", "thirty six", "one hundred and twenty one", "two hundred and fifty"), RED)

    def p_best_4(self, t):
        self.gaps(t, 31, ("one, three", "three, and two", "and two", "are one, nine", "nine, and four", "and four", "That's fourteen"), GREEN)

    def p_best_5(self, t):
        g, P, c = self.loss_plot()
        self.show([FadeIn(g)], rt=.4)
        t.at("For every possible turn", Create(c), rt=1.6)
        t.at("is called the loss", FadeIn(T("the loss", 4.4, 1.2, 54, EST)))
        t.at("the smallest loss", FadeIn(Dot(P(31, 14), radius=.2, color=GREEN)), FadeIn(T("best: 31°", 4.4, 0, 54, GREEN)))

    def wahba(self, size=88, w=False):
        return tex(r"\tfrac12\sum_i", r"w_i\," if w else r"\,", r"\big|\mathbf b_i - \mathbf A\,\mathbf r_i\big|^2", size=size)

    def p_best_6(self, t):
        self.show([FadeIn(T("Grace Wahba, 1965", 0, 2.2, 50, EST))], rt=.4)
        t.at("turn it with A", FadeIn(tex(r"\mathbf A\,\mathbf r_i", size=84, color=MAP).move_to([-4.0, .9, 0])))
        t.at("Compare it with", FadeIn(tex(r"\mathbf b_i - \mathbf A\,\mathbf r_i", size=84).move_to([-.4, .9, 0])))
        t.at("the length of the gap", FadeIn(tex(r"|\ldots|^2", size=84).move_to([3.8, .9, 0])))
        t.at("as small as possible", FadeIn(self.wahba(92).move_to([0, -.7, 0])), FadeIn(T("as small as possible", 0, -2.75, 46, GREEN)))

    def p_best_7(self, t):
        self.show([], rt=.2)
        t.at("The church is close", FadeIn(self.church(-3.4, 1.0, 1.7)), FadeIn(T("clear", -3.4, -.9, 48, GREEN)))
        t.at("The lake is far away", FadeIn(self.lake(3.4, .8, .9).set_opacity(.5)), FadeIn(T("error 3 × larger", 3.4, -.9, 48, RED)))
        t.at("How much should", FadeIn(T("How much should the lake count?", 0, -2.2, 50, EST)))

    def p_best_8(self, t):
        self.show([], rt=.2)
        t.at("Nine times less", FadeIn(T("9 × less", -3.9, 1.4, 60, EST)))
        t.at("one over sigma squared", FadeIn(tex(r"w = \frac{1}{\sigma^2}", size=92).move_to([2.6, 1.4, 0])))
        t.at("In Wahba's formula", FadeIn(m := self.wahba(100, True).move_to([0, -1.2, 0])), m[1].animate.set_color(EST))

    def p_best_9(self, t):
        g, P = self.graph((28, 35), (0, 1), (), xname="", o=(-6.0, -.4), w=12, h=2.0)
        ax = VGroup(Line(P(28, 0), P(35, 0), color=GREY_B, stroke_width=6), *[txt(f"{v}°", 36, GREY_B).move_to(P(v, 0) + .45 * DOWN) for v in range(28, 36)])
        self.show([FadeIn(ax), *[FadeIn((self.church, self.lake, self.mast)[j](P(SAYS[j], 0)[0], .55, .75 if j != 1 else .4)) for j in range(3)]], rt=.4)
        d = Triangle(color=EST, fill_color=EST, fill_opacity=1).scale(.24).move_to(P(31, 0) + 1.05 * DOWN)
        t.at("less to say", FadeIn(d))
        t.at("from thirty one to", d.animate.move_to(P(29.737, 0) + 1.05 * DOWN), rt=1.4)
        t.at("twenty nine point seven", FadeIn(T("29.7°", P(29.737, 0)[0], -2.2, 60, EST)))

    def p_best_10(self, t):
        self.show([], rt=.2)
        t.at("Two, ten", FadeIn(T("2, 10 or 1000 arrows", 0, 1.8, 56)))
        t.at("Everyone gets a weight", *[FadeIn(self.bar(-4.5 + 1.5 * k, -2.0, h, EST, w=.9)) for k, h in enumerate((2.4, 1.2, 1.9, .3, 2.2, .7, 1.5))], FadeIn(T("everyone has a voice", 0, -2.6, 42)))

    def p_best_11(self, t):
        self.show([FadeIn(self.dots10((-4.2, 0), 3.6))], rt=.4)
        t.at("only take two", FadeIn(self.bar(.9, -2.0, .07 * TWO, RED, "2 stars", '> 50"', 1.4, 42)))
        t.at("With all ten", FadeIn(self.bar(4.2, -2.0, .07 * TEN, GREEN, "10 stars", '16"', 1.4, 42)))
        t.at("three times better", FadeIn(T("3 × better", 4.2, 1.2, 50, GREEN)))

    def p_best_12(self, t):
        self.show([FadeIn(self.wahba(110, True).move_to([0, .9, 0]))], rt=.4)
        t.at("as small as possible", FadeIn(T("find the rotation with the smallest sum", 0, -1.0, 46, GREEN)))
        t.at("a good sensor counts", FadeIn(T("good sensors count more", 0, -2.1, 46, EST)))

    # ============================================================ 5 - wish
    def p_wish_1(self, t):
        self.show([], rt=.2)
        t.at("three hundred and sixty", FadeIn(T("the hill: 360 tries", 0, 1.8, 50)))
        t.at("tens of millions", FadeIn(tex(r"360 \times 180 \times 360", size=76).move_to([0, .3, 0])), FadeIn(T("more than 20 million", 0, -.9, 52, RED)))
        t.at("something smarter", FadeIn(T("something smarter", 0, -2.2, 50, GREEN)))

    def two(self, o, a, c1=SEEN, c2=MAP, L=2.3):
        o = pic(o)
        return VGroup(arrow2(o, o + L * RIGHT, c2, sw=11), arrow2(o, o + L * np.array([np.cos(a), np.sin(a), 0]), c1, sw=11))

    def p_wish_2(self, t):
        self.show([FadeIn(self.two((-5.2, -.6), .5)), FadeIn(self.two((1.8, -.6), .12))], rt=.4)
        t.at("the gap between them small", FadeIn(T("large gap", -4.0, -1.6, 44, RED)), FadeIn(T("small gap", 3.0, -1.6, 44, GREEN)))
        t.at("the dot product", FadeIn(tex(r"\mathbf b\cdot\mathbf A\,\mathbf r", size=92, color=EST).move_to([0, 2.0, 0])))

    def p_wish_3(self, t):
        self.show([], rt=.2)
        t.at("on top of each other", FadeIn(self.two((-4.6, .3), .03)), FadeIn(T("dot product 1, gap 0", -3.4, -.6, 42, GREEN)))
        t.at("At a right angle", FadeIn(self.two((2.6, .3), PI / 2, L=1.7)), FadeIn(T("dot product 0", 3.4, -.6, 42, RED)))
        t.at("a large dot product", FadeIn(T("small gap = large dot product", 0, -2.1, 52, EST)))

    def p_wish_4(self, t):
        self.show([], rt=.2)
        t.at("every number of b", FadeIn(tex(r"\mathbf b\,\mathbf r^T", size=90).move_to([-4.6, 1.4, 0])), FadeIn(self.boxes([["b₁r₁", "b₁r₂", "b₁r₃"], ["b₂r₁", "b₂r₂", "b₂r₃"], ["b₃r₁", "b₃r₂", "b₃r₃"]], (1.6, 1.1), 1.7, .85, 38)))
        t.at("add up all the tables", FadeIn(tex(r"\mathbf B = \sum_i w_i\,\mathbf b_i\,\mathbf r_i^T", size=92, color=EST).move_to([0, -1.6, 0])))

    ONE = [["0", "1", "0"], ["0", "0", "0"], ["0", "0", "0"]]

    def p_wish_5(self, t):
        self.show([], rt=.2)
        t.at("on its first axis", FadeIn(tex(r"\mathbf b = \begin{bmatrix}1\\0\\0\end{bmatrix}", size=68, color=SEEN).move_to([-4.6, .4, 0])))
        t.at("on the second axis", FadeIn(tex(r"\mathbf r = \begin{bmatrix}0\\1\\0\end{bmatrix}", size=68, color=MAP).move_to([-1.2, .4, 0])))
        t.at("a single one in it", FadeIn(self.boxes(self.ONE, (3.6, .3), hot=((0, 1),))))
        assert np.outer([1, 0, 0], [0, 1, 0]).tolist() == [[int(s) for s in r] for r in self.ONE]

    def p_wish_6(self, t):
        self.show([FadeIn(self.boxes(self.ONE, (-3.6, .2), 1.3, 1.05, hot=((0, 1),)))], rt=.4)
        t.at("dear attitude matrix", FadeIn(T("Dear A,", 2.8, 1.4, 50, EST)))
        t.at("a large number at this place", FadeIn(T("large here, please", 3.0, .4, 46)))
        t.at("the wish list", FadeIn(T("B = the wish list", 3.0, -1.4, 54, EST)))

    def p_wish_7(self, t):
        self.show([], rt=.2)
        t.at("as our attitude", FadeIn(T("B = A ?", 0, 2.0, 64)))
        v1, v2 = [View(25, 24).at(q, 1.35) for q in ((-3.6, -.5), (3.6, -.5))]
        t.at("measurements are perfect", FadeIn(frame3(v1, lambda: np.eye(3), [None] * 3, [EST, CLOUD, GREEN], live=False, sw=11)), FadeIn(T("perfect: yes", -3.6, -2.3, 44, GREEN)))
        S = np.array([[.95, .22, .05], [-.12, .8, .2], [.2, -.05, 1.12]])
        t.at("a bit crooked", FadeIn(frame3(v2, lambda: S, [None] * 3, [EST, CLOUD, GREEN], live=False, sw=11)), FadeIn(T("real: a bit crooked", 3.6, -2.3, 44, RED)))

    def p_wish_8(self, t):
        self.show([], rt=.2)
        t.at("ten arrows, or a thousand", FadeIn(VGroup(*[arrow2([-4.4, 0, 0], [-4.4 + 1.9 * np.cos(a), 1.9 * np.sin(a), 0], SEEN, sw=6) for a in np.linspace(0, TAU, 14, endpoint=False)])))
        t.at("just nine numbers", FadeIn(arrow2([-1.9, 0, 0], [.6, 0, 0], WHITE, sw=9)), FadeIn(self.boxes([[""] * 3] * 3, (3.0, 0), 1.3, 1.2)), FadeIn(T("9 numbers", 3.0, -2.4, 48, EST)))

    def p_wish_9(self, t):
        self.show([], rt=.2)
        t.at("the trace of A", FadeIn(tex(r"\operatorname{tr}(\mathbf A\,\mathbf B^T)", size=120, color=EST).move_to([0, 1.4, 0])))
        t.at("along the diagonal", FadeIn(T("trace: sum along the diagonal", 0, -.1, 42)))
        t.at("number by number", FadeIn(T("compare A with the wish list", 0, -1.0, 42)))
        t.at("called the gain", FadeIn(T("the gain", 0, -2.3, 56, GREEN)))

    def p_wish_10(self, t):
        self.show([], rt=.2)
        t.at("a small loss is", FadeIn(T("small loss = large gain", 0, 1.8, 56, GREEN)))
        t.at("fit into one box", FadeIn(tex(r"\mathbf B = \sum_i w_i\,\mathbf b_i\,\mathbf r_i^T", size=100, color=EST).move_to([0, -.4, 0])), FadeIn(T("nine numbers", 0, -2.1, 46)))

    # ============================================================ 6 - peak
    def p_peak_1(self, t):
        self.show([FadeIn(self.boxes([[""] * 3] * 3, (-3.8, .1), 1.2, 1.1))], rt=.4)
        t.at("It has nine numbers", FadeIn(T("A: 9 numbers", -3.8, -2.2, 46)))
        t.at("the length one", FadeIn(T("columns of length 1", 2.8, 1.0, 46, RED)))
        t.at("at right angles", FadeIn(T("at right angles", 2.8, 0, 46, RED)))
        t.at("breaks a rule", FadeIn(T("How do you search?", 2.8, -1.5, 48, EST)))

    def p_peak_2(self, t):
        self.show([], rt=.2)
        t.at("Do you remember", FadeIn(T("Four numbers, one rule?", 0, .3, 60, EST)))

    def p_peak_3(self, t):
        self.show([], rt=.2)
        t.at("The quaternion", FadeIn(tex(r"\mathbf q = \begin{bmatrix}q_1\\q_2\\q_3\\q_4\end{bmatrix}", size=72, color=EST).move_to([-3.6, 0, 0])))
        t.at("Its length is one", FadeIn(tex(r"|\mathbf q| = 1", size=80).move_to([2.8, 1.3, 0])))
        t.at("Paul Davenport", FadeIn(T("Paul Davenport:", 2.8, -.3, 48)), FadeIn(T("look for the best q", 2.8, -1.2, 48, GREEN)))

    def p_peak_4(self, t):
        self.show([], rt=.2)
        t.at("products of two", FadeIn(tex(r"\mathbf A:\quad q_1^2,\ \ q_1 q_2,\ \ q_3 q_4,\ \ldots", size=76).move_to([0, 1.8, 0])))
        t.at("q transposed, times", FadeIn(tex(r"\operatorname{tr}(\mathbf A\,\mathbf B^T) = \mathbf q^T\,\mathbf K\,\mathbf q", size=100, color=EST).move_to([0, 0, 0])))
        t.at("four rows", FadeIn(T("K: 4 rows, 4 columns", 0, -1.8, 48)))

    def p_peak_5(self, t):
        self.show([], rt=.2)
        t.at("A big block", FadeIn(tex(r"\mathbf K = \begin{bmatrix} \mathbf B + \mathbf B^T - \operatorname{tr}(\mathbf B)\,\mathbf I & \mathbf z \\ \mathbf z^T & \operatorname{tr}(\mathbf B) \end{bmatrix}", size=80, color=EST).move_to([0, .9, 0])))
        t.at("a small vector called z", FadeIn(tex(r"\mathbf z:\ \text{from } \mathbf B - \mathbf B^T", size=66).move_to([0, -1.1, 0])))
        t.at("careful with the signs", FadeIn(T("the signs: your exercise", 0, -2.2, 46, GREEN)))

    def k2(self, at, size=72):
        return tex(r"\begin{bmatrix}2&1\\1&2\end{bmatrix}", size=size).move_to(pic(at))

    def p_peak_6(self, t):
        self.show([], rt=.2)
        t.at("the largest", FadeIn(tex(r"\mathbf q^T\,\mathbf K\,\mathbf q \to \text{max}", size=92, color=EST).move_to([0, 1.7, 0])))
        t.at("a small brother", FadeIn(self.k2((0, -.8), 110)))

    def hill(self):
        g, P = self.graph((0, 135), (0, 3.4), (1, 2, 3), xname="direction of q", o=(-.4, -2.2), w=6.2, h=4.2, yname="qᵀKq")
        g[5].move_to(P(98, 0) + .45 * DOWN)
        for v in (0, 45):
            g.add(txt(f"{v}°", 34, GREY_B).move_to(P(v, 0) + .4 * DOWN))
        return g, P

    def ring(self, o=(-3.9, -.2), R=1.9):
        o = pic(o)
        return VGroup(Circle(R, color=GREY_B, stroke_width=5).move_to(o), Line(o + 2.2 * LEFT, o + 2.2 * RIGHT, color=GREY_D, stroke_width=4), Line(o + 2.2 * DOWN, o + 2.2 * UP, color=GREY_D, stroke_width=4)), o

    def p_peak_7(self, t):
        a = ValueTracker(0)
        r, o = self.ring()
        g, P = self.hill()
        q = always_redraw(lambda: arrow2(o, o + 1.9 * np.array([np.cos(a.get_value() * D), np.sin(a.get_value() * D), 0]), EST, sw=10))
        d = always_redraw(lambda: Dot(P(a.get_value(), height(a.get_value())), radius=.16, color=EST))
        c = always_redraw(lambda: self.curve(P, np.linspace(0, max(a.get_value(), .5), 60), height(np.linspace(0, max(a.get_value(), .5), 60)), EST, 7))
        self.show([FadeIn(r), FadeIn(q)], rt=.4)
        t.at("we get two", FadeIn(g), FadeIn(d))
        self.add(c)
        t.at("The number grows", a.animate.set_value(45), rt=2.2)
        t.at("it reaches three", FadeIn(T("3", P(45, 3)[0], P(45, 3)[1] + .45, 48, GREEN)))
        t.at("it goes down again", a.animate.set_value(120), rt=2.0)
        self.stop(q, d, c)

    def p_peak_8(self, t):
        r, o = self.ring((-3.6, -.9), 1.3)
        u = np.array([.7071, .7071, 0])
        self.show([FadeIn(r), FadeIn(arrow2(o, o + 1.3 * u, EST, sw=11))], rt=.4)
        t.at("If I multiply", FadeIn(tex(r"\begin{bmatrix}2&1\\1&2\end{bmatrix}\begin{bmatrix}0.71\\0.71\end{bmatrix} = \begin{bmatrix}2.12\\2.12\end{bmatrix}", size=62).move_to([3.0, 1.2, 0])))
        t.at("exactly the same direction", FadeIn(arrow2(o + [.18, -.18, 0], o + 3.9 * u + [.18, -.18, 0], GREEN, sw=11)))
        t.at("three times as long", FadeIn(T("3 × as long", 3.0, -.9, 50, GREEN)))

    def p_peak_9(self, t):
        g, P = self.hill()
        g.shift(5.2 * LEFT)
        x = np.linspace(0, 135, 80)
        c = self.curve(P, x, height(x), EST, 7).shift(5.2 * LEFT)
        q = P(45, 3) + 5.2 * LEFT
        self.show([FadeIn(g), FadeIn(c)], rt=.4)
        t.at("An eigenvector", FadeIn(T("eigenvector", 4.2, 1.8, 50, EST)))
        t.at("is its eigenvalue", FadeIn(T("eigenvalue 3", 4.2, .8, 50, GREEN)))
        t.at("On the top of the hill, a", FadeIn(Line(q + 1.3 * LEFT, q + 1.3 * RIGHT, color=GREEN, stroke_width=8)), FadeIn(Dot(q, radius=.17, color=GREEN)), FadeIn(T("flat on the top", 4.2, -.8, 46)))

    def p_peak_10(self, t):
        self.show([FadeIn(tex(r"\mathbf K\,\mathbf q = \lambda\,\mathbf q", size=100).move_to([0, 1.9, 0]))], rt=.4)
        b = VGroup(*[Rectangle(width=1.1, height=h, stroke_width=0, fill_color=GREY_B, fill_opacity=.9).move_to([-3.4 + 1.8 * k, -2.0 + h / 2, 0]) for k, h in enumerate((.5, 1.1, 1.4, 2.6))])
        t.at("four eigenvectors", FadeIn(b))
        t.at("the largest eigenvalue", b[3].animate.set_fill(GREEN), FadeIn(T("take this one", 4.6, -.7, 44, GREEN)))
        t.at("the best quaternion", FadeIn(tex(r"\hat{\mathbf q}", size=96, color=GREEN).move_to([4.6, -1.9, 0])))

    def p_peak_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("There's no first guess", "no first guess", WHITE), ("no small steps", "no small steps", WHITE), ("on the wrong hill", "no wrong hill", WHITE), ("One matrix", "one matrix, one eigenvector", GREEN), ("Davenport's q method", "Davenport's q method", EST)], 0, 2.0, 1.05, 48)

    def p_peak_12(self, t):
        b = VGroup(*[Rectangle(width=1.1, height=h, stroke_width=0, fill_color=c, fill_opacity=.9).move_to([-5.2 + 1.5 * k, -1.8 + h / 2, 0]) for k, (h, c) in enumerate(((.7, GREY_B), (.7, GREY_B), (2.6, RED), (2.6, RED)))])
        self.show([FadeIn(b)], rt=.4)
        t.at("no single answer", FadeIn(T("a tie: no single answer", 3.0, 1.5, 44, RED)))
        t.at("along one line", FadeIn(Line([.8, -.4, 0], [5.4, -.4, 0], color=GREY_B, stroke_width=6)), *[FadeIn(arrow2([1.4 + 1.3 * k, -.4, 0], [2.5 + 1.3 * k, -.4, 0], SEEN, sw=11)) for k in range(3)])
        t.at("it can't know", FadeIn(T("the data can't tell", 3.0, -1.6, 44)))

    def p_peak_13(self, t):
        self.show([], rt=.2)
        t.at("the eigenvector of K", FadeIn(tex(r"\mathbf K\,\hat{\mathbf q} = \lambda_{\max}\,\hat{\mathbf q}", size=116, color=EST).move_to([0, 1.0, 0])))
        t.at("No first guess", FadeIn(T("no first guess, no search", 0, -1.2, 52, GREEN)))

    # ============================================================ 7 - quest
    def p_quest_1(self, t):
        self.show([], rt=.2)
        t.at("nineteen seventy eight", FadeIn(T("1978", -4.6, 1.5, 64, CLOUD)), FadeIn(T("X-ray telescope", .8, 1.5, 48)))
        t.at("called Magsat", FadeIn(T("1979", -4.6, .1, 64, EST)), FadeIn(T("MAGSAT", .2, .1, 56, EST)))
        t.at("much more often", FadeIn(T("needs its attitude much more often", 0, -1.7, 48, RED)))

    def p_quest_2(self, t):
        self.show([], rt=.2)
        t.at("the computers of that time", FadeIn(VGroup(*[Rectangle(width=1.3, height=2.6, color=GREY_B, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to([-5.0 + 1.5 * k, 0, 0]) for k in range(3)], *[Circle(.36, color=WHITE, stroke_width=5).move_to([-5.0 + 1.5 * k, .6, 0]) for k in range(3)])), FadeIn(T("too slow", -3.5, -2.0, 48, RED)))
        t.at("Malcolm Shuster", FadeIn(T("Malcolm Shuster:", 2.8, .8, 50)), FadeIn(T("a shortcut", 2.8, -.2, 56, GREEN)))

    def p_quest_3(self, t):
        g, P = self.graph((0, 4), (-1.2, 3), (), xname="", o=(-6.0, -2.0), w=7.4, h=4.4)
        f = lambda x: .55 * (x - .2) * (x - .8) * (x - 3.0) * .9                    # noqa: E731
        x = np.linspace(.05, 3.62, 90)
        self.show([FadeIn(Line(P(0, 0), P(4, 0), color=GREY_B, stroke_width=4)), FadeIn(self.curve(P, x, f(x), CLOUD, 7))], rt=.4)
        t.at("only the largest eigenvalue", FadeIn(Dot(P(3, 0), radius=.17, color=GREEN)), FadeIn(T("only the largest", 4.3, 1.6, 42, GREEN)))
        t.at("So he starts there", FadeIn(Dot(P(3.6, 0), radius=.15, color=EST)), FadeIn(T("a good start", 4.2, .5, 42, EST)))
        s = (f(3.6 + 1e-5) - f(3.6 - 1e-5)) / 2e-5
        n = 3.6 - f(3.6) / s
        assert 3 < n < 3.25
        t.at("one or two small steps", FadeIn(DashedLine(P(3.6, 0), P(3.6, f(3.6)), color=EST, stroke_width=5)), Create(Line(P(3.6, f(3.6)), P(n, 0), color=EST, stroke_width=7)), FadeIn(T("Newton's method", 4.2, -.6, 42)))

    def p_quest_4(self, t):
        self.show([], rt=.2)
        t.at("called Quest", FadeIn(T("QUEST", 0, 1.6, 90, EST)))
        t.at("used the most", FadeIn(T("the most used one", 0, .1, 50)))
        t.at("the same answer", FadeIn(T("same answer, less work", 0, -1.3, 50, GREEN)))

    def p_quest_5(self, t):
        self.show([], rt=.2)
        t.at("what should you use", FadeIn(T("And today?", 0, .3, 72, EST)))

    def p_quest_6(self, t):
        self.show([], rt=.2)
        t.at("take Davenport's method", FadeIn(T("Davenport", 0, 1.6, 72, GREEN)))
        t.at("still the best choice", FadeIn(T("with a good solver: still the best", 0, .2, 48)))
        t.at("a few lines of code", FadeIn(self.mono("numpy.linalg.eigh(K)", 0, -1.4, 50, EST)))

    def p_quest_7(self, t):
        self.show([], rt=.2)
        t.at("The trace of A", FadeIn(tex(r"\operatorname{tr}(\mathbf A(\mathbf q)\,\mathbf B^T)", size=92, color=MAP).move_to([-3.4, 1.0, 0])))
        t.at("and q transposed K q", FadeIn(tex(r"\mathbf q^T\,\mathbf K\,\mathbf q", size=92, color=EST).move_to([3.4, 1.0, 0])), FadeIn(tex(r"\overset{?}{=}", size=92).move_to([.55, 1.1, 0])))
        t.at("take a random q", FadeIn(T("random q, compute both, compare", 0, -.9, 48)))
        t.at("a hundred times", FadeIn(T("100 times", 0, -2.0, 48, GREEN)))

    def p_quest_8(self, t):
        self.show([], rt=.2)
        t.at("your K is right", FadeIn(T("always equal: K is right", 0, 1.0, 54, GREEN)))
        t.at("a sign wrong", FadeIn(T("not equal: a wrong sign", 0, -.6, 54, RED)))

    def p_quest_9(self, t):
        self.show([], rt=.2)
        self.rows(t, [("clever shortcut", "QUEST: a shortcut for slow computers", WHITE), ("simple and safe", "today: Davenport, simple and safe", GREEN), ("random quaternions", "check K with random quaternions", EST)], 0, 1.3, 1.3, 48)

    # ============================================================ 8 - good
    def p_good_1(self, t):
        self.show([], rt=.2)
        t.at("the best isn't always good", FadeIn(T("the best is not always good", 0, 1.2, 54)))
        t.at("before you fly", FadeIn(T("How large is the error?", 0, -.5, 54, EST)))

    def pencil(self, o, a=0.0, L=3.4):
        g = VGroup(Rectangle(width=L, height=.42, stroke_width=0, fill_color=EST, fill_opacity=1).move_to([L / 2, 0, 0]), Line([0, .07, 0], [L, .07, 0], color="#b8902f", stroke_width=4), Polygon([L, .21, 0], [L, -.21, 0], [L + .55, 0, 0], stroke_width=0, fill_color="#e8cfa0", fill_opacity=1), Polygon([L + .35, .08, 0], [L + .35, -.08, 0], [L + .55, 0, 0], stroke_width=0, fill_color=GREY_E, fill_opacity=1))
        return g.rotate(a, about_point=ORIGIN).shift(pic(o))

    def p_good_2(self, t):
        o = (-5.6, .4)
        p = self.pencil(o)
        self.show([FadeIn(p), FadeIn(Line([-.4, -1.9, 0], [-.4, 2.6, 0], color=GREY_B, stroke_width=9))], rt=.4)
        t.at("tilt it to the left", p.animate.rotate(.3, about_point=pic(o)), FadeIn(T("tilt: seen", 3.2, 1.5, 50, GREEN)))
        t.at("tilt it up", p.animate.rotate(-.5, about_point=pic(o)))
        t.at("roll the pencil", p.animate.rotate(.2, about_point=pic(o)), FadeIn(Arc(radius=.55, start_angle=.6, angle=5.0, arc_center=[-3.9, .4, 0], color=RED, stroke_width=8).add_tip(tip_length=.25).stretch(.5, 0)))
        t.at("blind for the third", FadeIn(T("roll: blind", 3.2, .2, 50, RED)))

    def p_good_3(self, t):
        self.show([], rt=.2)
        t.at("one over sigma squared", FadeIn(tex(r"\frac{1}{\sigma^2},\ \frac{1}{\sigma^2}", size=92, color=GREEN).move_to([-3.2, 1.0, 0])), FadeIn(T("two directions", -3.2, -.6, 44)))
        t.at("And zero", FadeIn(tex(r"0", size=110, color=RED).move_to([3.4, 1.0, 0])), FadeIn(T("around itself", 3.4, -.6, 44)))
        t.at("means much information", FadeIn(tex(r"\frac{1}{\sigma^2}\,(\mathbf I - \mathbf b\,\mathbf b^T)", size=80, color=EST).move_to([0, -2.1, 0])))

    def cov(self, size=100):
        return tex(r"\mathbf P = \Big[\sum_i \frac{1}{\sigma_i^2}\,(\mathbf I - \mathbf b_i\,\mathbf b_i^T)\Big]^{-1}", size=size, color=EST)

    def p_good_4(self, t):
        self.show([], rt=.2)
        t.at("Every arrow brings", FadeIn(VGroup(*self.flow([["arrows"], ["add up"], ["inverse"]], 1.4, w=3.0, size=44))))
        t.at("the covariance of your", FadeIn(self.cov(88).move_to([0, -1.2, 0])))

    def p_good_5(self, t):
        self.show([FadeIn(self.cov(76).move_to([0, 1.7, 0]))], rt=.4)
        t.at("The directions of the arrows", FadeIn(T("directions and sigmas", 0, -.1, 52)))
        t.at("a single measurement", FadeIn(T("no measurement needed", 0, -1.2, 52, GREEN)))
        t.at("years before the launch", FadeIn(T("years before the launch", 0, -2.2, 42)))

    def cam(self, o, a, k=1.0, L=2.4):
        o = pic(o)
        g = VGroup(Rectangle(width=.8, height=.65, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4), Polygon([.4, .16, 0], [.72, .36, 0], [.72, -.36, 0], [.4, -.16, 0], color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4), arrow2([.85, 0, 0], [.85 + L, 0, 0], EST, sw=9))
        return g.scale(k, about_point=ORIGIN).rotate(a, about_point=ORIGIN).shift(o)

    def p_good_6(self, t):
        self.show([], rt=.2)
        t.at("side by side", FadeIn(self.cam((-5.6, .9), .05)), FadeIn(self.cam((-5.6, -.4), -.05)), FadeIn(T("side by side", -4.0, -1.9, 44)))
        t.at("at a right angle", FadeIn(self.cam((2.4, -.6), 0)), FadeIn(self.cam((1.9, .0), PI / 2, L=1.6)), FadeIn(T("right angle", 3.6, -1.9, 44)))
        t.at("Which one is better", FadeIn(T("Which one is better?", 0, -2.75, 46, EST)))

    def broom(self, y, hands, wob):
        o = np.array([-5.6, y, 0])
        g = VGroup()
        for a in ((wob, -wob) if wob > .06 else ()):
            g.add(Line(o + hands[1] * RIGHT, o + hands[1] * RIGHT + (7.6 - hands[1]) * np.array([np.cos(a), np.sin(a), 0]), color=GREY_D, stroke_width=9))
        g.add(Line(o, o + 7.6 * RIGHT, color="#c89b5a", stroke_width=14), Polygon(o + [7.6, .15, 0], o + [8.4, .45, 0], o + [8.4, -.45, 0], o + [7.6, -.15, 0], stroke_width=0, fill_color=EST, fill_opacity=.9))
        g.add(*[Circle(.27, color=WHITE, fill_color="#e0a98a", fill_opacity=1, stroke_width=3).move_to(o + h * RIGHT) for h in hands])
        return g

    def p_good_7(self, t):
        self.show([], rt=.2)
        t.at("your hands close together", FadeIn(self.broom(1.2, (.4, 1.1), .16)), FadeIn(T("close", 5.0, 1.2, 46, RED)))
        t.at("move your hands far apart", FadeIn(self.broom(-1.3, (.4, 5.4), .0)), FadeIn(T("far apart", 5.0, -1.3, 46, GREEN)))

    def p_good_8(self, t):
        self.show([], rt=.2)
        t.at("at a right angle", FadeIn(self.two((-5.0, -.6), PI / 2, SEEN, SEEN, 2.1)), FadeIn(T("each one helps", -4.0, -1.6, 44, GREEN)))
        o = np.array([1.8, -.1, 0])
        t.at("close together", *[FadeIn(arrow2(o, o + 2.4 * np.array([np.cos(a), np.sin(a), 0]), SEEN, sw=11)) for a in (.17, -.17)], FadeIn(T("both nearly blind", 3.4, -1.6, 44, RED)))
        t.at("The turn around their", FadeIn(DashedLine(o + .6 * LEFT, o + 3.9 * RIGHT, color=GREY_B, stroke_width=5)), FadeIn(Arc(radius=.6, start_angle=.6, angle=5.0, arc_center=o + 3.1 * RIGHT, color=RED, stroke_width=8).add_tip(tip_length=.25).stretch(.5, 0)))

    def p_good_9(self, t):
        self.show([FadeIn(T("worst error, in errors of one arrow", 0, 2.4, 42))], rt=.4)
        for cue, x, a, c in (("At a right angle", -4, 90, GREEN), ("At twenty degrees", 0, 20, EST), ("at five degrees", 4, 5, RED)):
            t.at(cue, FadeIn(self.bar(x, -2.2, .22 * worst(a), c, f"{a}°", f"{worst(a):.0f} ×", 1.4, 46)))

    def p_good_10(self, t):
        self.show([FadeIn(self.cam((-5.2, 0), 0, 1.5, .01))], rt=.4)
        o = np.array([-3.9, 0, 0])
        t.at("All its stars", *[FadeIn(arrow2(o, o + 4.0 * np.array([np.cos(a), np.sin(a), 0]), WHITE, sw=6)) for a in np.radians([-9, -5, -1, 4, 8])])
        t.at("close together", FadeIn(T("arrows close together", 3.6, 1.6, 42)))
        t.at("around its line of sight", FadeIn(T("weak around", 3.8, -1.2, 44, RED)), FadeIn(T("the line of sight", 3.8, -1.9, 44, RED)))

    def p_good_11(self, t):
        s = sat((-1.0, -1.0, 0), 2.2)
        self.show([FadeIn(s)], rt=.4)
        t.at("two star cameras", FadeIn(arrow2([-1.4, -.4, 0], [-3.6, 1.8, 0], EST, sw=11)), FadeIn(arrow2([-.6, -.4, 0], [1.6, 1.8, 0], EST, sw=11)))
        t.at("very different directions", FadeIn(T("very different", 4.4, .4, 46, GREEN)), FadeIn(T("directions", 4.4, -.3, 46, GREEN)))

    def p_good_12(self, t):
        self.show([], rt=.2)
        self.rows(t, [("An arrow is blind", "an arrow is blind around itself", RED), ("Add up the information", "add the information, then invert", EST), ("that are far apart", "far apart is better", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ 9 - trap
    def p_trap_1(self, t):
        self.show([], rt=.2)
        t.at("with a library", FadeIn(self.mono("Rotation.align_vectors", 0, 1.2, 48, EST)))
        t.at("lose an evening", FadeIn(T("a lost evening", 0, -.6, 54, RED)))

    def p_trap_2(self, t):
        self.show([], rt=.2)
        t.at("the quaternion of the library", FadeIn(tex(r"\begin{bmatrix}0.1\\0.2\\0.3\\0.93\end{bmatrix}", size=70, color=SEEN).move_to([-3.2, .2, 0])), FadeIn(tex(r"\begin{bmatrix}-0.1\\-0.2\\-0.3\\0.93\end{bmatrix}", size=70, color=MAP).move_to([3.2, .2, 0])), FadeIn(T("you", -3.2, 2.3, 46, SEEN)), FadeIn(T("library", 3.2, 2.3, 46, MAP)))
        t.at("nothing to find", FadeIn(T("nothing is wrong", 0, -2.4, 50, GREEN)))
        assert f"{np.sqrt(1 - .14):.2f}" == "0.93"

    def p_trap_3(self, t):
        a, b = np.array([-3.4, -.7, 0]), np.array([3.4, -.7, 0])

        def ax(o, q, c):
            return VGroup(*[arrow2(o, o + 1.9 * np.array([np.cos(q + k * PI / 2), np.sin(q + k * PI / 2), 0]), c, sw=7) for k in range(2)])
        self.show([], rt=.2)
        t.at("how to change the axes", FadeIn(ax(a, 0, GREY_B)), FadeIn(ax(a, .5, SEEN)), FadeIn(T("you: turn the axes", -3.4, 2.1, 42, SEEN)))
        t.at("that turns the arrow", FadeIn(ax(b, 0, GREY_B)), FadeIn(arrow2(b, b + 2.0 * np.array([np.cos(1.1), np.sin(1.1), 0]), GREY_A, sw=8)), FadeIn(arrow2(b, b + 2.0 * np.array([np.cos(.6), np.sin(.6), 0]), MAP, sw=10)), FadeIn(T("library: turn the arrow", 3.4, 2.1, 42, MAP)))
        t.at("Both are right", FadeIn(T("both are right", 0, -2.4, 52, GREEN)))

    def p_trap_4(self, t):
        self.show([], rt=.2)
        t.at("with a minus", FadeIn(tex(r"\mathbf q \quad\text{and}\quad -\mathbf q", size=110, color=EST).move_to([0, .9, 0])))
        t.at("the same attitude", FadeIn(T("the same attitude", 0, -.9, 54, GREEN)))

    def p_trap_5(self, t):
        self.show([], rt=.2)
        t.at("don't compare quaternions", FadeIn(q := T("quaternions", -3.4, 1.7, 52)), FadeIn(strike(q)))
        t.at("Compare the matrices", FadeIn(T("matrices", 3.4, 1.7, 60, GREEN)))
        t.at("the body arrows first", FadeIn(self.mono("align_vectors(b, r)", 0, 0, 50, EST)))
        t.at("is exactly your A", FadeIn(tex(r"\text{matrix} = \mathbf A", size=84).move_to([0, -1.6, 0])))

    def p_trap_6(self, t):
        g = self.globe((-3.2, -.1), 2.2, land=True)
        self.show([FadeIn(g)], rt=.4)
        t.at("The map must be right", FadeIn(T("the right map?", 3.2, 1.4, 52, EST)))
        t.at("ten minutes later", FadeIn(CurvedArrow(np.array([-5.6, .9, 0]), np.array([-1.0, 1.4, 0]), angle=-1.6, color=WHITE, stroke_width=8)), FadeIn(T("10 min: 4500 km", 3.2, .1, 48)))
        t.at("to the wrong map", FadeIn(T("best fit to the wrong map", 3.2, -1.4, 40, RED)))
        assert 4400 < np.sqrt(398600.4418 / 6900) * 600 < 4700

    def p_trap_7(self, t):
        self.show([], rt=.2)
        t.at("Compare matrices", FadeIn(T("compare matrices, not quaternions", 0, 1.0, 50, GREEN)))
        t.at("the same place", FadeIn(T("same place, same moment", 0, -.7, 50, EST)))

    # ============================================================ recap
    def p_recap_1(self, t):
        o = (-3.0, -1.9)
        self.show([FadeIn(self.you(o)), FadeIn(self.paper((3.6, .1), -31, .95))], rt=.4)
        t.at("One landmark", FadeIn(self.marks(31, 3.6, o, .85, (0,))), FadeIn(self.rays(o, 2.6, 31, SEEN, only=(0,))))
        t.at("Two landmarks", FadeIn(self.marks(31, 3.6, o, .85, (2,))), FadeIn(self.rays(o, 2.6, 31, SEEN, only=(2,))))

    def p_recap_2(self, t):
        g = self.two_corners(1.2)
        self.show([], rt=.2)
        t.at("builds two corners", FadeIn(g))
        t.at("believes the first arrow", FadeIn(T("the best arrow first", 0, -2.4, 50, EST)))

    def p_recap_3(self, t):
        self.show([FadeIn(T("the best fit to all arrows", 0, 2.1, 50))], rt=.4)
        t.at("into one box", FadeIn(VGroup(*self.flow([["$\\mathbf b_i,\\ \\mathbf r_i"], ["$\\mathbf B"], ["$\\mathbf K"], ["$\\hat{\\mathbf q}"]], 0, [WHITE, EST, EST, GREEN], w=2.1, msize=74))))
        t.at("the largest eigenvalue", FadeIn(tex(r"\mathbf K\,\hat{\mathbf q} = \lambda_{\max}\,\hat{\mathbf q}", size=84, color=GREEN).move_to([0, -2.0, 0])))

    def p_recap_4(self, t):
        self.show([FadeIn(self.cov(76).move_to([0, 1.5, 0]))], rt=.4)
        t.at("Think of the broom", FadeIn(self.broom(-1.2, (.4, 5.4), .0).shift(1.4 * RIGHT)))

    def p_recap_5(self, t):
        self.show([], rt=.2)
        t.at("takes a photo", *[FadeIn(self.dots10((-4.6 + 4.6 * k, .9), 2.2)) for k in range(3)])
        t.at("it's blind", *[FadeIn(T("blind", -2.3 + 4.6 * k, .9, 40, RED)) for k in range(2)])
        t.at("But it also has a gyro", FadeIn(T("the gyro never sleeps", 0, -1.6, 52, GREEN)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        t.at("The gyro carries", FadeIn(T("the gyro carries", -3.4, 1.4, 50, GREEN)))
        t.at("The arrows correct", FadeIn(T("the arrows correct", 3.4, 1.4, 50, EST)))
        t.at("the bias of the gyro", FadeIn(T("+ the bias of the gyro", 0, 0, 48)))
        t.at("in the next lecture", FadeIn(T("lecture 4: the MEKF", 0, -1.7, 56, CLOUD)))
