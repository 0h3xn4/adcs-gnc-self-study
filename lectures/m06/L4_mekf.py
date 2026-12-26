"""m06.L4 - Multiplicative EKF for attitude: the pictures.

The words are in L4_mekf.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here from the same values that
the script speaks, and is asserted.

Examiner rule: this lecture never shows the attitude block of the measurement matrix (derivation
D7) or an element of it, no discrete process noise (derivation D6), and neither F, G nor Phi as
matrices ("read off F and G"). The cross covariance appears only with its sign. No reset
quaternion with numbers. The experiment with one sensor in the notebook and the "Check yourself"
questions are not answered. In this file, the measurement matrix comes from finite differences,
the process noise from a numerical integral, and the reset uses the rotation vector, so the file
holds none of these answers.
Sources: L4_mekf.sources.md.
"""

from manim import *
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.stats import chi2

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

GYRO, SEE, MAP_, NOTE, BIAS = GREEN, EST, CLOUD, "#c792ea", "#ffb454"

# ---------------------------------------------------------------------------- the simulated filter
REFS = np.array([[1.0, 0, 0], [0, .6, .8]])                # two arrows on the map
DT, SV, SU, SIG = .1, 1e-3, 3e-5, .01                      # s, rad/s^0.5, rad/s^1.5, rad
BETA = np.array([.3, -.25, .1]) * D                        # bias of the gyro at the start
P0 = np.diag([(5 * D) ** 2] * 3 + [(.5 * D) ** 2] * 3)
_h = 1e-6


def att(R):
    """Attitude matrix of a scipy rotation (which turns arrows, not axes)."""
    return np.swapaxes(R.as_matrix(), -1, -2)


TINY = [(att(Rotation.from_rotvec(_h * e)) - att(Rotation.from_rotvec(-_h * e))) / (2 * _h) for e in np.eye(3)]


def fly(runs, seed, e0=None, p0=P0, n=2000):
    """Fly several satellites at once. Errors, sigmas and NEES at every step."""
    r = np.random.default_rng(seed)
    e0 = r.multivariate_normal(np.zeros(6), p0, runs) if e0 is None else np.tile(e0, (runs, 1))
    true, beta, P = Rotation.random(runs, random_state=r), np.tile(BETA, (runs, 1)), np.tile(p0, (runs, 1, 1))
    est, bh = true * Rotation.from_rotvec(e0[:, :3]).inv(), beta - e0[:, 3:]
    C = np.diag([SV ** 2] * 3 + [SU ** 2] * 3)
    out = {"start": e0, "e": [], "s": [], "nees": [], "cross": []}
    for k in range(n):
        if k % 10 == 0:
            for v in REFS:
                m = np.einsum("mij,j->mi", att(true), v) + SIG * r.normal(size=(runs, 3))
                m /= np.linalg.norm(m, axis=1)[:, None]
                b = np.einsum("mij,j->mi", att(est), v)
                H = np.concatenate([np.stack([b @ g.T for g in TINY], -1), np.zeros((runs, 3, 3))], -1)
                Ht = np.swapaxes(H, 1, 2)
                K = P @ Ht @ np.linalg.inv(H @ P @ Ht + SIG ** 2 * np.eye(3))
                dx = np.einsum("mij,mj->mi", K, m - b)
                J = np.eye(6) - K @ H
                P = J @ P @ np.swapaxes(J, 1, 2) + SIG ** 2 * K @ np.swapaxes(K, 1, 2)
                est, bh = est * Rotation.from_rotvec(dx[:, :3]), bh + dx[:, 3:]
        e = np.concatenate([(est.inv() * true).as_rotvec(), beta - bh], 1)
        out["e"].append(e)
        out["s"].append(np.sqrt(np.einsum("mii->mi", P)))
        out["nees"].append(np.einsum("mi,mij,mj->m", e, np.linalg.inv(P), e))
        out["cross"].append(P[:, 0, 3])
        w = np.array([.05 * np.sin(.02 * k), .03, -.04 * np.cos(.01 * k)])
        wm = w + beta + SV / np.sqrt(DT) * r.normal(size=(runs, 3))
        true, beta = true * Rotation.from_rotvec(np.tile(w * DT, (runs, 1))), beta + SU * np.sqrt(DT) * r.normal(size=(runs, 3))
        wh = wm - bh
        est = est * Rotation.from_rotvec(wh * DT)
        F = np.zeros((runs, 6, 6))
        F[:, :3] = np.stack([np.concatenate([-np.cross(wh, x[:3]) - x[3:]], -1) for x in np.eye(6)], -1)
        T = np.eye(6) + F * DT + F @ F * DT ** 2 / 2
        P = T @ P @ np.swapaxes(T, 1, 2) + DT / 2 * (T @ C @ np.swapaxes(T, 1, 2) + C)
    return {k: np.array(v) for k, v in out.items()}


START = np.array([5, -3, 4.0])
RUN = fly(1, 3, np.r_[START * D, BETA])
ERR, SIGMA = RUN["e"][:, 0] / D, RUN["s"][:, 0] / D
BH = BETA / D - ERR[:, 3:]                                 # the bias estimate (its slow wandering is far below a line width)
TIME = np.arange(len(ERR)) * DT
assert 6.5 < np.linalg.norm(START) < 7.5 and np.linalg.norm(ERR[0, :3]) < 2
assert (np.abs(ERR) < 3 * SIGMA).all()
_w = np.maximum.accumulate(np.abs(ERR[:, 3:]).max(1)[::-1])[::-1]
assert 15 < TIME[np.argmax(_w < .05)] < 17 and _w[-50] < .01 and f"{np.linalg.norm(BETA) / D:.1f}" == "0.4"
assert (RUN["cross"][1:10] < 0).all()
FILTER = np.sqrt((np.linalg.norm(ERR[1000:, :3], axis=1) ** 2).mean())
MANY = fly(15, 100)["nees"].mean(1)
BAND = chi2.ppf([.025, .975], 90) / 15
assert [f"{b:.1f}" for b in BAND] == ["4.4", "7.9"] and 5.7 < MANY.mean() < 6.5 and .9 < ((MANY > BAND[0]) & (MANY < BAND[1])).mean() < .97
assert 185 < TIME[MANY > BAND[1]].min() < 192                     # out of the band for the last ten seconds
assert f"{fly(150, 500)['nees'].mean():.2f}" == "5.96"
_f = fly(40, 7, None, np.diag([(30 * D) ** 2] * 3 + [(1 * D) ** 2] * 3), 601)
HARD0 = np.degrees(np.linalg.norm(_f["start"][:, :3], axis=1))
HARD = np.degrees(np.linalg.norm(_f["e"][:, :, :3], axis=2))
assert 85 < HARD0.max() < 90 and HARD[600].max() < 1.0


def photo(runs=2000):
    """RMS error in degrees of a single photo with the same two arrows (Wahba)."""
    r = np.random.default_rng(4)
    e = []
    for R in Rotation.random(runs, random_state=r):
        m = REFS @ att(R).T + SIG * r.normal(size=(2, 3))
        e.append((Rotation.align_vectors(m / np.linalg.norm(m, axis=1)[:, None], REFS)[0] * R).magnitude())
    return np.degrees(np.sqrt(np.mean(np.square(e))))


PHOTO = photo()
assert f"{PHOTO:.1f}" == "0.9" and f"{FILTER:.1f}" == "0.3" and 2.6 < PHOTO / FILTER < 3.4

# ---------------------------------------------------------------------------- a sum breaks the length, and the pancake
Q0 = np.array([.2, .3, .4, np.sqrt(1 - .29)])
Q1 = Q0 + [.06, -.04, .05, .03]
assert f"{np.linalg.norm(Q1):.2f}" == "1.05"


def flat_(deg, n=100000):
    """Width of the cloud of unit quaternions over its thickness."""
    q = Rotation.from_rotvec(np.random.default_rng(7).normal(size=(n, 3)) * deg * D).as_quat()
    w = np.linalg.eigvalsh(np.cov(q.T))
    return np.sqrt(w[1:].mean() / w[0])


assert round(flat_(10)) == 9 and 90 < flat_(1) < 100

# ---------------------------------------------------------------------------- the cloud of the bias (display units)
_p = np.random.default_rng(11).normal(size=(170, 2))
WAIT = 1.3
_q = _p - WAIT * np.outer(_p[:, 1], [1, 0])
assert np.corrcoef(_p.T)[0, 1] ** 2 < .02 and np.corrcoef(_q.T)[0, 1] < -.6
SEEN = np.abs(_q[:, 0] + 1.5) < .45
assert _q[SEEN, 1].mean() > .6


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "add.1": "the obvious thing first",
        "split.3": "cut the attitude into two parts",
        "split.8": "what does the filter estimate?",
        "split.9": "a gift on top",
        "look.6": "3 numbers: how much do they tell?",
        "reset.5": "watch the side",
        "reset.8": "two arrows at the same time?",
        "trial.4": "the longer it runs, the better",
    }

    # ============================================================ shared pictures
    def room(self, y=0.0, h=3.6):
        """A long room from above, with a door on the right."""
        g = VGroup(Rectangle(width=12.0, height=h, color=GREY_B, stroke_width=6, fill_color="#16263d", fill_opacity=1).move_to([0, y, 0]), Line([6, y - .6, 0], [6, y + .6, 0], color=GREEN, stroke_width=16))
        return g

    def feet(self, pts, color=GREY_A):
        g = VGroup()
        for k, (x, y) in enumerate(pts):
            g.add(Ellipse(width=.24, height=.12, stroke_width=0, fill_color=color, fill_opacity=1).move_to([x, y + (.1 if k % 2 else -.1), 0]))
        g.audit_ok = True
        return g

    def walker(self, x, y, open_=False):
        c = Circle(.27, color=WHITE, fill_color="#e0a98a", fill_opacity=1, stroke_width=3).move_to([x, y, 0])
        return VGroup(c, Triangle(color=SEE, fill_color=SEE, fill_opacity=.35, stroke_width=0).scale(.55).rotate(PI / 2).move_to([x + .68, y, 0])) if open_ else VGroup(c, Line([x + .12, y - .14, 0], [x + .12, y + .14, 0], color=BLACK, stroke_width=6))

    @staticmethod
    def drift(x, x0, k=.028):
        return k * (x - x0) ** 2

    def note(self, rows, at, w=3.6, size=36, color=NOTE):
        """A small paper note."""
        h = .75 * len(rows) + .55
        o = pic(at)
        return VGroup(Rectangle(width=w, height=h, color=color, stroke_width=5, fill_color="#2b2140", fill_opacity=1).move_to(o),
                      *[(tex(r[1:], size=size + 22, color=WHITE) if r.startswith("$") else txt(r, size)).move_to(o + (h / 2 - .65 - .75 * k) * UP) for k, r in enumerate(rows)])

    def address(self, at, w=4.4, h=1.5, s=r"\hat{\mathbf q}", size=88):
        o = pic(at)
        return VGroup(RoundedRectangle(width=w, height=h, corner_radius=.15, color=SEE, stroke_width=6, fill_color="#3a3416", fill_opacity=1).move_to(o), tex(s, size=size, color=SEE).move_to(o))

    def ring3(self, hot=None, o=(0, -.2), R=1.9, size=44):
        """Carry, correct, clean up: a circle of three steps."""
        o = pic(o)
        g = VGroup()
        for k, (s, c) in enumerate((("carry", GYRO), ("correct", SEE), ("clean up", NOTE))):
            a = PI / 2 - k * TAU / 3
            q = o + np.array([1.7 * R * np.cos(a), R * np.sin(a), 0])
            on = hot is None or hot == k
            g.add(VGroup(RoundedRectangle(width=3.0, height=1.0, corner_radius=.2, color=c if on else GREY_D, stroke_width=6, fill_color=BLACK, fill_opacity=.4), txt(s, size, c if on else GREY_C)).move_to(q))
        for a, b, t in ((0, 1, -.5), (1, 2, -.4), (2, 0, -.5)):
            p = [g[0].get_right() + .1 * RIGHT, g[1].get_left() + .1 * LEFT, g[2].get_left() + [.5, .6, 0]][a]
            q = [g[0].get_left() + .1 * LEFT, g[1].get_top() + .1 * UP, g[2].get_right() + .1 * RIGHT][b]
            g.add(CurvedArrow(p, q, angle=t, color=WHITE, stroke_width=6))
        return g

    def plot(self, xr, yr, yt, yname, xt=(), o=(-5.4, -2.3), w=11, h=4.3):
        g, P = self.graph(xr, yr, yt, xname="", yname=yname, o=o, w=w, h=h)
        for v in xt:
            g.add(txt(f"{v} s", 34, GREY_B).move_to(P(v, yr[0]) + .4 * DOWN))
        return g, P

    # ============================================================ opening
    def p_open_1(self, t):
        x = np.linspace(-5.4, 5.0, 30)
        self.show([FadeIn(self.room())], rt=.4)
        t.at("close your eyes", FadeIn(self.walker(-5.5, 0)))
        t.at("the first few steps", LaggedStart(*[FadeIn(f) for f in self.feet([(a, self.drift(a, -5.4, .013)) for a in x[1:12]])], lag_ratio=.3), rt=1.4)
        t.at("slowly drift away", LaggedStart(*[FadeIn(f) for f in self.feet([(a, self.drift(a, -5.4, .013)) for a in x[12:]], RED)], lag_ratio=.2), rt=1.8)

    def looks(self, k=.028, bend=1.0):
        """The way with a look at every quarter: (points, places of the looks)."""
        pts, eyes = [], []
        y = 0.0
        for j in range(4):
            x0 = -5.2 + 2.7 * j
            for a in np.linspace(0, 2.4, 8):
                pts.append((x0 + a, y + bend * k * 4 * a ** 2 * .5))
            eyes.append((x0 + 2.4, pts[-1][1]))
        return pts, eyes

    def p_open_2(self, t):
        pts, eyes = self.looks()
        f = self.feet(pts)
        self.show([FadeIn(self.room())], rt=.4)
        t.at("open your eyes for a moment", *[FadeIn(self.walker(x, y, True)) for x, y in eyes[:3]])
        t.at("you correct yourself", LaggedStart(*[FadeIn(q) for q in f], lag_ratio=.15), rt=2.2)
        t.at("Suddenly it's easy", FadeIn(T("easy", 0, -2.6, 54, GREEN)))

    def p_open_3(self, t):
        pts, eyes = self.looks()
        a = self.feet(pts)
        self.show([FadeIn(self.room()), FadeIn(a)], rt=.4)
        t.at("too far to the left", *[FadeIn(arrow2([x, 0, 0], [x, y + .5, 0], RED, sw=8)) for x, y in eyes[:3]], FadeIn(T("a pull to the left", 0, 2.35, 46, RED)))
        t.at("a little bit more to the right", FadeIn(self.feet([(x, -.75) for x, _ in pts], GREEN)))
        t.at("something about yourself", FadeIn(T("now you know it", 0, -2.6, 48, GREEN)))

    def p_open_4(self, t):
        self.show([FadeIn(self.walker(-5.2, 2.2)), FadeIn(self.walker(4.3, 2.2, True))], rt=.4)
        self.rows(t, [("the gyro", "closed eyes = the gyro", GYRO), ("the arrows to the sun", "short looks = the arrows", SEE), ("the bias of the gyro", "the pull to the left = the bias", BIAS)], 0, 1.3, 1.3, 52)

    def p_open_5(self, t):
        self.show([FadeIn(T("the filter of this lecture", 0, 2.55, 40, GREY_B))], rt=.2)
        t.at("The multiplicative extended", FadeIn(T("multiplicative extended Kalman filter", 0, 1.7, 46)))
        t.at("M E K F", FadeIn(T("MEKF", 0, .3, 100, SEE)))
        t.at("nineteen sixty nine", FadeIn(T("since 1969", 0, -1.3, 50)))
        t.at("the method of choice", FadeIn(T("the method of choice", 0, -2.3, 46, GREEN)))

    def p_open_6(self, t):
        self.show([], rt=.2)
        for k, (cue, s) in enumerate((("from module one", "quaternion"), ("from module five", "Kalman filter"), ("The linearization", "EKF"), ("the gyro, and", "gyro"), ("the arrows are", "arrows"))):
            t.at(cue, FadeIn(self.card([s], (-4.2 + 4.2 * (k % 3) + (2.1 if k > 2 else 0), 1.4 - 1.5 * (k // 3), 0), 3.8, 42)), rt=.5)
        t.at("only one new idea", FadeIn(T("+ one new idea", 0, -2.0, 56, SEE)))

    def p_open_7(self, t):
        self.goals(t, ["Why a sum breaks a quaternion", "How gyro and arrows work together", "How the filter finds the bias", "How to test it"],
                   ["add a correction", "carries the attitude", "it finds the bias", "how to test"], "After this lecture", 44, .6)

    # ============================================================ 1 - blind
    def runaway(self):
        g, P = self.graph((0, 120), (0, 52), (), xname="", o=(-5.4, -2.2), w=7.0, h=4.4, yname="attitude error")
        g.add(txt("0", 34, GREY_B).move_to(P(0, 0) + .4 * DOWN), txt("100 s", 34, GREY_B).move_to(P(100, 0) + .4 * DOWN))
        return g, P

    def p_blind_1(self, t):
        g, P = self.runaway()
        k = np.linalg.norm(BETA) / D
        self.show([FadeIn(g)], rt=.4)
        t.at("zero point four degrees per second", FadeIn(T("0.4° per second", 4.3, .4, 42, BIAS)))
        t.at("that's forty degrees", Create(self.curve(P, [0, 120], [0, 120 * k], RED, 8)), FadeIn(Dot(P(100, 100 * k), radius=.16, color=RED)), FadeIn(T("40°", P(100, 40)[0] - .9, P(100, 40)[1] + .2, 52, RED)))
        t.at("lost after two minutes", FadeIn(T("lost", 4.3, -.9, 60, RED)))
        assert round(100 * k) == 40

    def p_blind_2(self, t):
        self.show([FadeIn(T("the gyro", 0, 2.2, 56, GYRO))], rt=.4)
        t.at("smooth", FadeIn(T("smooth, fast, feels every move", 0, .8, 48, GREEN)))
        t.at("no idea where it started", FadeIn(T("doesn't know the start", 0, -.5, 48, RED)))
        t.at("slowly runs away", FadeIn(T("runs away", 0, -1.7, 48, RED)))

    def p_blind_3(self, t):
        g, P = self.graph((0, 10), (-2.6, 2.6), (), xname="", o=(-5.6, -2.2), w=7.4, h=4.4, yname="error of each photo")
        r = np.random.default_rng(6).normal(size=26) * PHOTO
        self.show([FadeIn(g), FadeIn(Line(P(0, 0), P(10, 0), color=GREY_B, stroke_width=4))], rt=.4)
        t.at("zero point nine degrees", *[FadeIn(Dot(P(.3 + .37 * k, v), radius=.11, color=SEE)) for k, v in enumerate(r)], FadeIn(T("0.9° per photo", 4.3, 1.4, 44, SEE)))
        t.at("It never runs away", FadeIn(T("never runs away", 4.3, .2, 42, GREEN)))

    def p_blind_4(self, t):
        self.show([FadeIn(self.card(["gyro", "short time"], (-3.4, .8, 0), 4.8, 48, GYRO))], rt=.4)
        t.at("the other one is good", FadeIn(self.card(["arrows", "long time"], (3.4, .8, 0), 4.8, 48, SEE)))
        t.at("opposite weaknesses", FadeIn(T("opposite weaknesses", 0, -1.8, 52)))

    def p_blind_5(self, t):
        self.show([], rt=.2)
        t.at("Something in the middle", FadeIn(T("Something in the middle?", 0, .3, 60, SEE)))

    def p_blind_6(self, t):
        self.show([], rt=.2)
        t.at("it's better than both", FadeIn(T("better than both", 0, 2.35, 52, GREEN)))
        t.at("zero point three degrees", FadeIn(self.bar(-3.4, -2.0, 3.2 * PHOTO, SEE, "one photo", "0.9°", 1.6, 44)), FadeIn(self.bar(.8, -2.0, 3.4 * FILTER, GREEN, "filter", "0.3°", 1.6, 44)))
        t.at("connects all the photos", FadeIn(T("many photos,", 4.6, .6, 40)), FadeIn(T("connected", 4.6, -.05, 40)))

    def p_blind_7(self, t):
        self.show([], rt=.2)
        t.at("the equations of motion", FadeIn(self.card(["torques, inertia,", "Euler's equations"], (-3.4, 1.0, 0), 5.4, 42)))
        t.at("every little torque", FadeIn(T("needs every torque", -3.4, -1.0, 44, RED)))
        t.at("simply measures", FadeIn(self.card(["gyro"], (3.4, 1.0, 0), 4.0, 52, GYRO)), FadeIn(T("just measures it", 3.4, -1.0, 44, GREEN)))

    def p_blind_8(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The gyro is good", "gyro: good for a short time", GYRO), ("The arrows are rough", "arrows: rough, never run away", SEE), ("better than each one", "together: better than each one", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ 2 - add
    def p_add_1(self, t):
        self.show([], rt=.2)
        t.at("four numbers", FadeIn(tex(r"\mathbf q", size=110, color=SEE).move_to([-3.4, 1.0, 0])), FadeIn(T("4 numbers", -3.4, -.3, 46)))
        t.at("that's three numbers", FadeIn(tex(r"\boldsymbol\beta", size=110, color=BIAS).move_to([3.4, 1.0, 0])), FadeIn(T("3 numbers", 3.4, -.3, 46)))
        t.at("seven numbers", FadeIn(T("a state with 7 numbers", 0, -2.0, 54)))

    def p_add_2(self, t):
        m = tex(r"\hat{\mathbf q}_{\text{new}} = \hat{\mathbf q}_{\text{old}}", r"+", r"\mathbf K\,\boldsymbol\nu", size=100).move_to([0, .8, 0])
        self.show([], rt=.2)
        t.at("The new estimate", FadeIn(m))
        t.at("this small plus", m[1].animate.set_color(RED).scale(1.5), FadeIn(T("the problem", m[1].get_center()[0], -1.1, 50, RED)))

    def p_add_3(self, t):
        self.show([], rt=.2)
        t.at("Our quaternion has", FadeIn(qcol(Q0, 60).move_to([-4.6, .7, 0])), FadeIn(T("length 1", -4.6, -1.9, 46, GREEN)))
        t.at("a small correction", FadeIn(T("+", -2.6, .7, 60)), FadeIn(qcol(Q1 - Q0, 60).move_to([-.4, .7, 0])))
        t.at("We add the numbers", FadeIn(T("=", 1.8, .7, 60)), FadeIn(qcol(Q1, 60).move_to([4.0, .7, 0])))
        t.at("One point zero five", FadeIn(T("length 1.05", 4.0, -1.9, 50, RED)))

    def p_add_4(self, t):
        s = sat((0, -.2, 0), 2.2)
        self.show([FadeIn(s)], rt=.4)
        t.at("the vector gets longer", FadeIn(T("not a rotation anymore", 0, 2.2, 48, RED)))
        t.at("grow a little bit", s.animate.scale(1.7), rt=2.0)

    def p_add_5(self, t):
        self.show([], rt=.2)
        t.at("I divide by the length", FadeIn(tex(r"\frac{\mathbf q}{|\mathbf q|}", size=130).move_to([0, .8, 0])))
        t.at("Is that good enough", FadeIn(T("Good enough?", 0, -1.5, 56, SEE)))

    def p_add_6(self, t):
        self.show([], rt=.2)
        t.at("often it works", FadeIn(T("often it works", 0, 1.3, 50, GREEN)))
        t.at("in the covariance", FadeIn(T("the real problem: the covariance", 0, -.5, 50, RED)))

    def p_add_7(self, t):
        g = self.globe((-3.4, -.1), 2.2, land=True)
        o = np.array([-2.9, .7, 0])
        self.show([FadeIn(g)], rt=.4)
        t.at("Latitude and longitude", FadeIn(Dot(o, radius=.13, color=SEE)), FadeIn(T("2 numbers", 3.2, 1.6, 50, GREEN)))
        t.at("from the centre", FadeIn(arrow2([-3.4, -.1, 0], o, SEE, sw=9)), FadeIn(T("or 3: x, y, z", 3.2, .5, 50)))
        t.at("North and south", FadeIn(DoubleArrow(o + .7 * DOWN, o + .7 * UP, color=WHITE, stroke_width=7, buff=0)), FadeIn(DoubleArrow(o + .7 * LEFT, o + .7 * RIGHT, color=WHITE, stroke_width=7, buff=0)))
        t.at("not up and down", FadeIn(T("never up or down", 3.2, -.8, 46, RED)))

    def cake(self, at, thick, w=4.6):
        o = pic(at)
        return VGroup(Ellipse(width=w, height=.95, stroke_width=0, fill_color="#b8843c", fill_opacity=1).move_to(o + thick * DOWN), Rectangle(width=w, height=thick, stroke_width=0, fill_color="#b8843c", fill_opacity=1).move_to(o + thick / 2 * DOWN), Ellipse(width=w, height=.95, stroke_width=3, color="#f1cf8b", fill_color="#e3b261", fill_opacity=1).move_to(o))

    def p_add_8(self, t):
        self.show([], rt=.2)
        t.at("It's a pancake", FadeIn(a := self.cake((0, .4), .5, 6.0)), FadeIn(T("not a ball: a pancake", 0, 2.2, 50)))
        t.at("the thinner this pancake", Transform(a, self.cake((0, .4), .08, 6.0)), FadeIn(T("better = thinner", 0, -1.6, 50, RED)), rt=1.4)

    def p_add_9(self, t):
        self.show([], rt=.2)
        t.at("a ball in four dimensions", FadeIn(T("4 dimensions, 3 free directions", 0, -2.5, 44)))
        t.at("ten degrees", FadeIn(self.cake((-3.4, .6), 4.6 / 9, 4.6)), FadeIn(T("error 10°", -3.4, 2.1, 46)), FadeIn(T("9 : 1", -3.4, -1.4, 60, SEE)))
        t.at("With one degree", FadeIn(self.cake((3.4, .6), 4.6 / 94, 4.6)), FadeIn(T("error 1°", 3.4, 2.1, 46)), FadeIn(T("more than 90 : 1", 3.4, -1.4, 52, RED)))

    def p_add_10(self, t):
        self.show([], rt=.2)
        t.at("doesn't like pancakes", FadeIn(tex(r"\mathbf P^{-1}\ ?", size=110, color=RED).move_to([0, 1.2, 0])))
        t.at("the better your filter", FadeIn(T("the better the filter,", 0, -.6, 48)), FadeIn(T("the worse the numbers", 0, -1.4, 48, RED)))

    def p_add_11(self, t):
        self.show([], rt=.2)
        t.at("four numbers for something", FadeIn(T("4 numbers", -3.2, 1.0, 60, RED)))
        t.at("three freedoms", FadeIn(T("3 freedoms", 3.2, 1.0, 60, GREEN)))
        t.at("with three numbers", FadeIn(T("wanted: the error in 3 numbers", 0, -1.2, 50, SEE)))

    def p_add_12(self, t):
        self.show([], rt=.2)
        t.at("its length breaks", FadeIn(T("a sum breaks the length", 0, 1.8, 50, RED)))
        t.at("as thin as a pancake", FadeIn(self.cake((0, -.3), .1, 5.4)), FadeIn(T("a covariance like a pancake", 0, -1.9, 50, RED)))

    # ============================================================ 3 - split
    def p_split_1(self, t):
        self.show([], rt=.2)
        t.at("In module one", FadeIn(T("3 numbers: not enough", 0, 1.4, 52, RED)))
        t.at("four numbers are too many", FadeIn(T("4 numbers: too many", 0, .2, 52, RED)))
        t.at("What now", FadeIn(T("What now?", 0, -1.4, 64, SEE)))

    def p_split_2(self, t):
        self.show([], rt=.2)
        t.at("You send the address", FadeIn(self.address((-3.3, .6), 5.4, 2.2, r"\text{Hill Street 12}", 58)), FadeIn(T("the address", -3.3, 2.2, 46, SEE)))
        t.at("a small note", FadeIn(self.note(["10 m to the left", "of the door"], (3.4, .6), 4.6, 40)), FadeIn(T("the note", 3.4, 2.2, 46, NOTE)))
        t.at("Nobody would write", FadeIn(T("big part + small part", 0, -1.9, 50)))

    def p_split_3(self, t):
        self.show([], rt=.2)
        t.at("The big part is", FadeIn(self.address((0, 1.0), 5.0, 2.0)))
        t.at("four numbers and length one", FadeIn(T("4 numbers, length 1", 0, -.8, 48)))
        t.at("it never breaks", FadeIn(T("every attitude, never breaks", 0, -1.8, 48, GREEN)))

    def p_split_4(self, t):
        v = View(25, 24).at((-3.4, -.6), 2.1)
        self.show([FadeIn(frame3(v, lambda: np.eye(3), [None] * 3, [GREY_C] * 3, live=False, sw=7))], rt=.4)
        t.at("the small turn that's", FadeIn(frame3(v, lambda: R3(.16) @ R1(.12), [None] * 3, [SEE] * 3, live=False, sw=9)))
        t.at("That's the note", FadeIn(self.note(["still missing:", "a small turn"], (3.4, .5), 4.4, 42)))
        t.at("far away from all the places", FadeIn(T("small: 3 numbers are fine", 3.2, -1.6, 38, GREEN)))

    def product(self, size=116):
        return tex(r"\mathbf q_{\text{true}}", r"=", r"\delta\mathbf q", r"\otimes", r"\hat{\mathbf q}", size=size).set_color_by_tex(r"\delta\mathbf q", NOTE).set_color_by_tex(r"\hat{\mathbf q}", SEE)

    def p_split_5(self, t):
        m = self.product(120).move_to([0, .9, 0])
        self.show([], rt=.2)
        t.at("Not with a plus", FadeIn(p := T("+", 0, 2.3, 80)), FadeIn(strike(p)))
        t.at("The true q is", FadeIn(m), FadeIn(T("note", m[2].get_center()[0], -.5, 44, NOTE)), FadeIn(T("address", m[4].get_center()[0], -.5, 44, SEE)))
        t.at("called multiplicative", FadeIn(T("multiplicative", 0, -2.0, 60, GREEN)))

    def p_split_6(self, t):
        self.show([], rt=.2)
        t.at("three small angles", FadeIn(tex(r"\delta\boldsymbol\theta = \begin{bmatrix}\delta\theta_1\\\delta\theta_2\\\delta\theta_3\end{bmatrix}", size=80, color=NOTE).move_to([-3.4, .3, 0])))
        t.at("half of these angles", FadeIn(tex(r"\delta\mathbf q \approx \begin{bmatrix}\delta\boldsymbol\theta/2\\1\end{bmatrix}", size=88).move_to([3.0, .3, 0])))

    def p_split_7(self, t):
        v = View(25, 24).at((3.0, -.7), 1.9)
        m = self.product(92).move_to([-3.2, 1.4, 0])
        self.show([FadeIn(m)], rt=.4)
        t.at("on the left of the estimate", FadeIn(SurroundingRectangle(m[2], color=NOTE, stroke_width=6, buff=.15)))
        t.at("the axes of the body", FadeIn(spacecraft(v, lambda: np.eye(3), .95, live=False)), *[FadeIn(turn_arrow(v, e, .3, 1.15, color=NOTE, sw=7)) for e in np.eye(3)], FadeIn(T("axes of the body", -3.2, -.3, 46, NOTE)))
        t.at("A little bit of roll", FadeIn(T("roll, pitch, yaw", -3.2, -1.4, 46)))

    def p_split_8(self, t):
        self.show([], rt=.2)
        t.at("Three small angles, and", FadeIn(tex(r"\Delta\mathbf x = \begin{bmatrix}\delta\boldsymbol\theta\\\Delta\boldsymbol\beta\end{bmatrix}", size=110, color=NOTE).move_to([-3.4, .6, 0])))
        t.at("Six numbers", FadeIn(T("6 numbers", -3.4, -1.7, 50)))
        g = VGroup(*[Square(.55, color=GREY_B, stroke_width=4, fill_color=NOTE, fill_opacity=.35 if i < 3 and j < 3 else .15).move_to([2.0 + .55 * j, 1.9 - .55 * i, 0]) for i in range(6) for j in range(6)])
        t.at("six rows and six columns", FadeIn(g), FadeIn(T("P: 6 × 6", 3.4, -1.7, 50)))

    def p_split_9(self, t):
        self.show([], rt=.2)
        t.at("The root of the first", FadeIn(tex(r"\sqrt{P_{11}} = 0.2^\circ", size=110, color=SEE).move_to([0, 1.0, 0])))
        t.at("your uncertainty in roll", FadeIn(T("how unsure you are in roll", 0, -.9, 50)))

    def p_split_10(self, t):
        self.show([], rt=.2)
        t.at("The quaternion remembers", FadeIn(self.address((-3.3, .7), 4.6, 1.8)), FadeIn(T("where we are", -3.3, -1.0, 48, SEE)))
        t.at("how wrong we could be. And", FadeIn(self.note([r"$\delta\boldsymbol\theta,\ \Delta\boldsymbol\beta"], (3.3, .7), 4.2, 52)), FadeIn(T("how wrong we are", 3.3, -1.0, 48, NOTE)))

    def p_split_11(self, t):
        self.show([], rt=.2)
        t.at("The estimate is a full", FadeIn(self.product(120).move_to([0, 1.2, 0])))
        t.at("with three angles", FadeIn(T("address: 4 numbers     note: 3 angles", 0, -.7, 46)))
        t.at("with a product", FadeIn(T("a product, not a sum", 0, -1.9, 50, GREEN)))

    # ============================================================ 4 - carry
    def p_carry_1(self, t):
        g = self.ring3()
        self.show([], rt=.2)
        t.at("Carry, correct", FadeIn(g))
        t.at("The first step is carry", FadeOut(g), FadeIn(self.ring3(0)))

    def p_carry_2(self, t):
        self.show([], rt=.2)
        for k, (cue, s, n, c) in enumerate((("two point three", "2.3", "gyro", GYRO), ("a bias of zero point three", "− 0.3", "bias", BIAS), ("we get two point zero", "= 2.0", "best guess", WHITE))):
            t.at(cue, FadeIn(T(s, -4 + 4 * k, 1.6, 76, c)), FadeIn(T(n, -4 + 4 * k, .5, 42, c)))
        t.at("omega hat is", FadeIn(tex(r"\hat{\boldsymbol\omega} = \tilde{\boldsymbol\omega} - \hat{\boldsymbol\beta}", size=104).move_to([0, -1.5, 0])))
        assert np.isclose(2.3 - .3, 2.0)

    def p_carry_3(self, t):
        self.show([], rt=.2)
        t.at("we turn our quaternion", FadeIn(VGroup(*self.flow([["$\\hat{\\mathbf q}"], ["$\\hat{\\boldsymbol\\omega}\\,\\Delta t"], ["$\\hat{\\mathbf q}^{\\,\\text{new}}"]], 1.0, [SEE, GYRO, SEE], w=3.2, msize=76))))
        t.at("in module one", FadeIn(self.mono("quat_step_exact", 0, -.9, 48, GREEN)))
        t.at("The bias estimate stays", FadeIn(tex(r"\hat{\boldsymbol\beta}:\ \text{stays}", size=76, color=BIAS).move_to([0, -2.2, 0])))

    def p_carry_4(self, t):
        self.show([], rt=.2)
        t.at("And the note", FadeIn(self.note([r"$\delta\boldsymbol\theta", r"$\Delta\boldsymbol\beta"], (0, .8), 3.4, 48)))
        t.at("How do they change", FadeIn(T("eyes closed: what happens?", 0, -1.7, 50, SEE)))

    def p_carry_5(self, t):
        self.show([], rt=.2)
        t.at("stays zero", FadeIn(self.note(["$\\mathbf 0"], (-3.4, .8), 3.0, 70)), FadeIn(T("best guess: zero", -3.4, -1.0, 46)))
        b = [Circle(r, color=NOTE, stroke_width=7).move_to([3.4, .6, 0]) for r in (.5, 1.0, 1.6)]
        t.at("What grows is only", *[FadeIn(x) for x in b], FadeIn(T("how unsure: grows", 3.4, -1.6, 46, NOTE)))

    def p_carry_6(self, t):
        v = View(25, 60).at((-3.0, -.4), 2.0)
        a = ValueTracker(0)
        f = frame3(v, lambda: R3(a.get_value()), [None] * 3, [GREY_B] * 3, sw=7)
        e = Vec3(v, lambda: np.array([1.0, 0, 0]), NOTE, None, live=False, sw=12)
        self.show([FadeIn(f), FadeIn(e)], rt=.4)
        t.at("The first one is harmless", FadeIn(T("1 · the axes turn", 3.2, 1.4, 48)))
        t.at("The body turns, and", a.animate.set_value(-.9), rt=2.4)
        t.at("from one axis to the other", FadeIn(T("the error wanders", 3.2, .2, 46, NOTE)), FadeIn(T("from axis to axis", 3.2, -.5, 46, NOTE)))
        self.stop(f)

    def two_hands(self, t, cue, rt=2.0):
        o = np.array([-3.2, -1.6, 0])
        L = 3.6
        a, b = ValueTracker(0), ValueTracker(0)

        def arm(k, c):
            return always_redraw(lambda: arrow2(o, o + L * np.array([np.cos(k.get_value()), np.sin(k.get_value()), 0]), c, sw=11))
        m = arm(a, WHITE), arm(b, SEE)
        self.show([FadeIn(m[1]), FadeIn(m[0])], rt=.4)
        return m, a, b

    def p_carry_7(self, t):
        m, a, b = self.two_hands(t, "")
        t.at("If our bias is wrong", FadeIn(T("2 · a wrong bias", 3.4, 1.8, 50, BIAS)))
        t.at("zero point one degrees", FadeIn(T("off by 0.1° per second", 3.4, .8, 40)))
        t.at("we turn our estimate too fast", a.animate.set_value(.8), b.animate.set_value(1.08), FadeIn(T("truth", -1.2, -1.3, 42)), FadeIn(T("estimate", -4.0, 1.3, 42, SEE)), rt=1.8)
        t.at("After ten seconds", FadeIn(T("after 10 s: −1°", 3.4, -.6, 52, RED)))
        self.stop(*m)
        assert np.isclose(-.1 * 10, -1)

    def p_carry_8(self, t):
        self.show([], rt=.2)
        t.at("the noise of the gyro", FadeIn(T("3 · the noise of the gyro", 0, 1.8, 52, GYRO)), FadeIn(tex(r"\sigma_v", size=100, color=GYRO).move_to([-3.0, 0, 0])), FadeIn(T("shakes", -3.0, -1.2, 46)))
        t.at("the bias itself wanders", FadeIn(tex(r"\sigma_u", size=100, color=BIAS).move_to([3.0, 0, 0])), FadeIn(T("wanders", 3.0, -1.2, 46)))

    def p_carry_9(self, t):
        m = tex(r"\delta\dot{\boldsymbol\theta} =", r"-\,\hat{\boldsymbol\omega}\times\delta\boldsymbol\theta", r"-\,\Delta\boldsymbol\beta", r"-\,\boldsymbol\eta_v", size=100).move_to([0, .9, 0])
        self.show([FadeIn(m[0])], rt=.4)
        for cue, k, s, c in (("minus omega cross", 1, "turns", NOTE), ("minus the error of the bias", 2, "runs away", BIAS), ("minus the noise", 3, "shakes", GYRO)):
            t.at(cue, FadeIn(m[k].set_color(c)), FadeIn(T(s, m[k].get_center()[0], -.7, 42, c)))

    def p_carry_10(self, t):
        self.show([], rt=.2)
        t.at("Phi, P, Phi transposed", FadeIn(tex(r"\mathbf P^- = \boldsymbol\Phi\,\mathbf P^+\,\boldsymbol\Phi^T + \mathbf Q", size=110).move_to([0, 1.0, 0])))
        t.at("from this short line", FadeIn(tex(r"\boldsymbol\Phi:\ \text{from the short line}", size=66).move_to([0, -.7, 0])))
        t.at("one of your derivations", FadeIn(tex(r"\mathbf Q:\ \text{one axis: derivation D6}", size=66, color=SEE).move_to([0, -1.8, 0])))

    def p_carry_11(self, t):
        self.show([], rt=.2)
        self.rows(t, [("The gyro minus the bias", "gyro − bias carries the quaternion", GYRO), ("The note stays zero", "the note stays 0, its covariance grows", NOTE), ("becomes an error of the attitude", "bias error becomes attitude error", BIAS)], 0, 1.3, 1.3, 48)

    # ============================================================ 5 - secret
    O5, K5 = np.array([-1.4, -.2, 0]), .8

    def errs(self, right=""):
        o = self.O5
        return VGroup(arrow2(o + 4.6 * LEFT, o + 3.6 * RIGHT, GREY_B, sw=5), arrow2(o + 2.6 * DOWN, o + 2.6 * UP, GREY_B, sw=5), txt("attitude", 38, NOTE).move_to(o + [4.65, .1, 0]), txt("error of the bias", 38, BIAS).move_to(o + [2.3, 2.55, 0]))

    def pts(self, X, keep=None):
        g = VGroup()
        for k, (x, y) in enumerate(X):
            g.add(Dot(self.O5 + self.K5 * np.array([x, y, 0]), radius=.065, color=CLOUD if keep is None or keep[k] else GREY_D))
        g.audit_ok = True
        return g

    def p_secret_1(self, t):
        self.show([], rt=.2)
        t.at("We never measure the bias", FadeIn(T("no sensor for the bias", 0, 1.2, 52, BIAS)))
        t.at("how can the filter find", FadeIn(T("How can it find it?", 0, -.7, 60, SEE)))

    def p_secret_2(self, t):
        e = self.errs()
        self.show([], rt=.2)
        t.at("To the right", FadeIn(e[0]), FadeIn(e[2]))
        t.at("Upwards", FadeIn(e[1]), FadeIn(e[3]))
        t.at("a round cloud", FadeIn(self.pts(_p)))

    def p_secret_3(self, t):
        c = self.pts(_p)
        self.show([FadeIn(self.errs()), FadeIn(c)], rt=.4)
        o = self.O5
        t.at("runs to the left", FadeIn(arrow2(o + [-.2, 1.9, 0], o + [-2.6, 1.9, 0], RED, sw=10)))
        t.at("run to the right", FadeIn(arrow2(o + [.2, -1.9, 0], o + [2.6, -1.9, 0], RED, sw=10)))
        t.at("becomes long", Transform(c, self.pts(_q)), rt=2.0)

    def p_secret_4(self, t):
        self.show([FadeIn(self.errs()), FadeIn(self.pts(_q))], rt=.4)
        t.at("a negative attitude error", FadeIn(Circle(1.0, color=SEE, stroke_width=7).move_to(self.O5 + self.K5 * np.array([-2.0, 1.35, 0]))))
        t.at("tied them together", FadeIn(T("tied", 4.8, -1.4, 54, SEE)), FadeIn(T("together", 4.8, -2.1, 54, SEE)))

    def p_secret_5(self, t):
        c = self.pts(_q)
        o, k = self.O5, self.K5
        self.show([FadeIn(self.errs()), FadeIn(c)], rt=.4)
        t.at("your attitude error is negative", FadeIn(z := Rectangle(width=2 * .45 * k + .1, height=5.0, stroke_width=0, fill_color=SEE, fill_opacity=.28).move_to(o + [-1.5 * k, 0, 0])))
        t.at("the right side are out", Transform(c, self.pts(_q, SEEN)))
        t.at("the bias must be larger", FadeIn(Line(o + k * np.array([-2.3, _q[SEEN, 1].mean(), 0]), o + k * np.array([1.2, _q[SEEN, 1].mean(), 0]), color=BIAS, stroke_width=9)), FadeIn(T("larger", o[0] + 2.0, o[1] + k * _q[SEEN, 1].mean() + .1, 46, BIAS)))

    def p_secret_6(self, t):
        pts, eyes = self.looks()
        self.show([FadeIn(self.room()), FadeIn(self.feet(pts))], rt=.4)
        t.at("you ended up on the left", *[FadeIn(arrow2([x, 0, 0], [x, y + .5, 0], RED, sw=8)) for x, y in eyes[:3]])
        t.at("you drew the conclusion", FadeIn(T("so: there is a pull", 0, -2.6, 50, BIAS)))

    def p_secret_7(self, t):
        def cell(i, j, hot):
            return Square(1.7, color=GREY_B, stroke_width=5, fill_color=SEE if hot else NOTE, fill_opacity=.5 if hot else .12).move_to([-4.2 + 1.7 * j, .9 - 1.7 * i, 0])
        g = VGroup(*[cell(i, j, False) for i in range(2) for j in range(2)], tex(r"\delta\theta", size=54, color=NOTE).move_to([-4.2, 2.15, 0]), tex(r"\Delta\beta", size=54, color=BIAS).move_to([-2.5, 2.15, 0]), tex(r"\delta\theta", size=54, color=NOTE).move_to([-5.6, .9, 0]), tex(r"\Delta\beta", size=54, color=BIAS).move_to([-5.6, -.8, 0]))
        self.show([FadeIn(g)], rt=.4)
        t.at("this lean is one block", FadeIn(cell(0, 1, True)), FadeIn(cell(1, 0, True)))
        t.at("it becomes negative", *[FadeIn(T("−", x, y, 80, WHITE)) for x, y in ((-2.5, .9), (-4.2, -.8))], FadeIn(T("waiting: negative", 2.8, 1.2, 46)))
        t.at("It comes for free", FadeIn(T("the bias comes for free", 2.8, -.4, 46, GREEN)))

    def p_secret_8(self, t):
        self.show([FadeIn(T("a test for your code", 0, 2.2, 46, SEE))], rt=.4)
        self.rows(t, [("only zeros in this block", "1 · start with zeros in the block", WHITE), ("one step with the gyro", "2 · one step with the gyro", WHITE), ("isn't negative now", "3 · not negative? A wrong sign", RED)], 0, .9, 1.2, 48)

    def p_secret_9(self, t):
        self.show([FadeIn(T("the trick", 0, 2.1, 46, SEE))], rt=.4)
        t.at("While we wait", FadeIn(VGroup(*self.flow([["wrong", "bias"], ["waiting"], ["wrong", "attitude"]], .4, [BIAS, WHITE, NOTE], w=3.2, size=44))))
        t.at("when we see one", FadeIn(T("see one, learn about the other", 0, -1.6, 50, GREEN)))

    # ============================================================ 6 - look
    def gap(self, deg=14, L=4.4):
        o = np.array([-5.4, -1.9, 0])
        a = .62
        u = [np.array([np.cos(x), np.sin(x), 0]) for x in (a, a + deg * D)]
        return o, u, L

    def p_look_1(self, t):
        o, u, L = self.gap()
        self.show([FadeIn(Dot(o, radius=.12))], rt=.4)
        t.at("gives us an arrow b", FadeIn(arrow2(o, o + L * u[1], SEE, sw=11)), FadeIn(tex(r"\mathbf b", size=76, color=SEE).move_to(o + (L + .5) * u[1])))
        t.at("we turn it with", FadeIn(tex(r"\hat{\mathbf b} = \mathbf A(\hat{\mathbf q})\,\mathbf r", size=92, color=MAP_).move_to([3.0, .4, 0])))
        t.at("We call that b hat", FadeIn(arrow2(o, o + L * u[0], MAP_, sw=11)), FadeIn(tex(r"\hat{\mathbf b}", size=76, color=MAP_).move_to(o + (L + .5) * u[0])))

    def p_look_2(self, t):
        o, u, L = self.gap()
        self.show([FadeIn(arrow2(o, o + L * u[0], MAP_, sw=11)), FadeIn(arrow2(o, o + L * u[1], SEE, sw=11))], rt=.4)
        t.at("one degree between them", FadeIn(T("1° (drawn larger)", 3.4, 1.6, 44)))
        t.at("is the surprise", FadeIn(arrow2(o + L * u[0], o + L * u[1], RED, sw=11)), FadeIn(tex(r"\mathbf b - \hat{\mathbf b}", size=100, color=RED).move_to([3.4, .1, 0])), FadeIn(T("the surprise", 3.4, -1.3, 48, RED)))

    def p_look_3(self, t):
        self.show([], rt=.2)
        t.at("a small arrow", FadeIn(T("a small arrow: 3 angles?", 0, 2.1, 50, RED)))
        t.at("around its first axis", FadeIn(T("slopes: small turn, how does the arrow move?", 0, .9, 44, SEE)))
        t.at("our matrix H", FadeIn(tex(r"\mathbf b - \hat{\mathbf b} \approx \mathbf H\,\Delta\mathbf x", size=110).move_to([0, -.9, 0])))

    def p_look_4(self, t):
        a = Rectangle(width=3.4, height=2.2, color=SEE, stroke_width=6, fill_color=SEE, fill_opacity=.2).move_to([-.3, .6, 0])
        b = Rectangle(width=3.4, height=2.2, color=GREY_B, stroke_width=6).move_to([3.1, .6, 0])
        self.show([FadeIn(tex(r"\mathbf H =", size=100).move_to([-3.6, .6, 0])), FadeIn(a), FadeIn(b), FadeIn(T("attitude", -.3, 2.2, 42, NOTE)), FadeIn(T("bias", 3.1, 2.2, 42, BIAS))], rt=.4)
        t.at("the slope is zero", FadeIn(tex(r"\mathbf 0", size=110).move_to(b)))
        t.at("the other half", FadeIn(T("?", -.3, .6, 90, SEE)))
        t.at("in a derivation", FadeIn(T("derivation D7", 0, -1.7, 50, SEE)))

    def p_look_5(self, t):
        self.show([], rt=.2)
        t.at("The gain times the gap", FadeIn(tex(r"\Delta\hat{\mathbf x} = \mathbf K\,(\mathbf b - \hat{\mathbf b})", size=116).move_to([0, 1.2, 0])))
        t.at("Three small angles, and", FadeIn(T("3 angles", -3.0, -.7, 52, NOTE)), FadeIn(T("3 bias corrections", 3.0, -.7, 52, BIAS)))
        t.at("the whole new note", FadeIn(T("the new note", 0, -2.1, 50)))

    def p_look_6(self, t):
        self.show([], rt=.2)
        t.at("how many things", FadeIn(tex(r"|\mathbf b| = 1", size=100).move_to([0, 1.3, 0])), FadeIn(T("How many things does it tell?", 0, -.8, 54, SEE)))

    def p_look_7(self, t):
        o = np.array([-5.2, -.2, 0])
        q = o + 3.6 * RIGHT
        self.show([FadeIn(arrow2(o, q, SEE, sw=11))], rt=.4)
        t.at("only be wrong sideways", FadeIn(Ellipse(width=.35, height=2.4, color=RED, stroke_width=7).move_to(q)), FadeIn(T("2: only sideways", 3.4, 1.8, 48, SEE)))
        t.at("a zero in one direction", FadeIn(T("R has a zero", 3.4, .5, 48)))
        t.at("can't be inverted", FadeIn(tex(r"\big(\mathbf H\mathbf P\mathbf H^T + \mathbf R\big)^{-1}", size=76, color=RED).move_to([3.4, -.8, 0])))
        t.at("too correct", FadeIn(T("too correct!", 3.4, -2.0, 48, RED)))

    def p_look_8(self, t):
        o = np.array([-5.2, -.2, 0])
        q = o + 3.6 * RIGHT
        self.show([FadeIn(arrow2(o, q, SEE, sw=11)), FadeIn(Ellipse(width=.35, height=2.4, color=GREY_B, stroke_width=5).move_to(q))], rt=.4)
        t.at("the same in all three", FadeIn(Circle(1.2, color=GREEN, stroke_width=8).move_to(q)), FadeIn(tex(r"\mathbf R = \sigma^2\,\mathbf I", size=100, color=GREEN).move_to([3.2, 1.2, 0])))
        t.at("is the same one", FadeIn(T("the same filter", 3.2, -.5, 52)))
        t.at("a good conscience", FadeIn(T("Malcolm Shuster", 3.2, -1.7, 42, GREY_A)))

    def p_look_9(self, t):
        self.show([], rt=.2)
        t.at("Predict where", FadeIn(VGroup(*self.flow([["predict"], ["compare"], ["correct"]], 1.0, [MAP_, RED, SEE], w=3.2, size=46))))
        t.at("The gain turns", FadeIn(tex(r"\Delta\hat{\mathbf x} = \mathbf K\,(\mathbf b - \hat{\mathbf b})", size=104).move_to([0, -1.5, 0])))

    # ============================================================ 7 - reset
    def p_reset_1(self, t):
        self.show([FadeIn(self.address((-3.4, .7), 4.4, 1.8))], rt=.4)
        t.at("half a degree in roll", FadeIn(n := self.note(["0.5° roll", "0.2° pitch"], (3.4, .7), 3.6, 42)))
        t.at("still the old one", FadeIn(T("still the old one", -3.4, -.8, 44, SEE)))
        t.at("three hundred kilometres", Transform(n, self.note(["walk 300 km", "to the left"], (3.4, .7), 4.4, 46, RED)))
        t.at("isn't a note anymore", FadeIn(T("not a note anymore", 3.4, -1.4, 46, RED)))

    def p_reset_2(self, t):
        a = self.address((-3.4, 1.4), 4.4, 1.5)
        n = self.note([r"$\delta\boldsymbol\theta,\ \Delta\boldsymbol\beta"], (3.4, 1.4), 3.8, 48)
        self.show([FadeIn(a), FadeIn(n)], rt=.4)
        t.at("the note into the address", FadeIn(CurvedArrow(np.array([1.3, 1.8, 0]), np.array([-1.0, 1.8, 0]), angle=.7, color=WHITE, stroke_width=9)))
        t.at("The new estimate is", FadeIn(tex(r"\hat{\mathbf q}^{+} = \delta\mathbf q \otimes \hat{\mathbf q}^{-}", size=74, color=SEE).move_to([-3.4, -.9, 0])))
        t.at("The new bias is", FadeIn(tex(r"\hat{\boldsymbol\beta}^{+} = \hat{\boldsymbol\beta}^{-} + \Delta\hat{\boldsymbol\beta}", size=74, color=BIAS).move_to([3.4, -.9, 0])))
        t.at("go back to zero", Transform(n, self.note(["$\\mathbf 0"], (3.4, 1.4), 3.8, 48)), FadeIn(T("empty note", 0, -2.4, 50, NOTE)))

    def p_reset_3(self, t):
        self.show([], rt=.2)
        t.at("divide them by two", FadeIn(tex(r"\delta\mathbf q = \begin{bmatrix}\delta\boldsymbol\theta/2\\1\end{bmatrix}", size=84, color=NOTE).move_to([-3.2, 1.1, 0])))
        t.at("Multiply it with the old", FadeIn(tex(r"\delta\mathbf q \otimes \hat{\mathbf q}^{-}", size=96).move_to([3.2, 1.1, 0])))
        t.at("divide the result by its", FadeIn(tex(r"\hat{\mathbf q}^{+} = \frac{\delta\mathbf q \otimes \hat{\mathbf q}^{-}}{|\delta\mathbf q \otimes \hat{\mathbf q}^{-}|}", size=88, color=SEE).move_to([0, -1.3, 0])))

    def p_reset_4(self, t):
        self.show([], rt=.2)
        t.at("doesn't add any new", FadeIn(T("nothing new", 0, 1.6, 54)))
        t.at("from one pocket", FadeIn(VGroup(*self.flow([["note"], ["address"]], -.2, [NOTE, SEE], w=3.6, size=50))))
        t.at("are the same", FadeIn(T("the same attitude, before and after", 0, -2.0, 46, GREEN)))

    def p_reset_5(self, t):
        self.show([], rt=.2)
        t.at("it must also stand on the left", FadeIn(tex(r"\delta\mathbf q \otimes \hat{\mathbf q}", size=116, color=GREEN).move_to([-3.4, .9, 0])), FadeIn(T("axes of the body", -3.4, -.6, 46, GREEN)))
        t.at("On the other side", FadeIn(tex(r"\hat{\mathbf q} \otimes \delta\mathbf q", size=116, color=RED).move_to([3.4, .9, 0])), FadeIn(T("axes of the sky", 3.4, -.6, 46, RED)))
        t.at("the most popular mistake", FadeIn(T("the most popular mistake", 0, -2.1, 50)))

    def p_reset_6(self, t):
        self.show([], rt=.2)
        t.at("Do we have to change P", FadeIn(tex(r"\mathbf P \to\ ?", size=130, color=SEE).move_to([0, .4, 0])))

    def p_reset_7(self, t):
        self.show([], rt=.2)
        t.at("In our course, no", FadeIn(T("P stays", 0, 1.8, 60, GREEN)))
        t.at("sometimes to the left", FadeIn(arrow2([-.3, .3, 0], [-3.2, .3, 0], NOTE, sw=10)), FadeIn(arrow2([.3, .3, 0], [3.2, .3, 0], NOTE, sw=10)), FadeIn(T("on average: zero", 0, -.7, 48)))
        t.at("Not everyone agrees", FadeIn(T("not everyone agrees", 0, -2.0, 48, SEE)))

    def p_reset_8(self, t):
        self.show([], rt=.2)
        t.at("First the sun", FadeIn(VGroup(*self.flow([["sun"], ["reset"], ["magnetic", "field"], ["reset"]], .8, [SEE, NOTE, "#ff8a80", NOTE], w=2.4, size=36))))
        t.at("nothing to do with each other", FadeIn(T("independent errors: one after the other", 0, -1.4, 46, GREEN)))

    def p_reset_9(self, t):
        self.show([], rt=.2)
        t.at("puts the note into", FadeIn(tex(r"\hat{\mathbf q}^{+} = \delta\mathbf q \otimes \hat{\mathbf q}^{-}", size=116, color=SEE).move_to([0, 1.3, 0])))
        t.at("empties the note", FadeIn(tex(r"\Delta\hat{\mathbf x} = \mathbf 0", size=96, color=NOTE).move_to([0, -.4, 0])))
        t.at("on the same side", FadeIn(T("same side as in the definition", 0, -2.0, 48, GREEN)))

    # ============================================================ 8 - trial
    def p_trial_1(self, t):
        self.show([FadeIn(sat((-4.4, .4, 0), 2.4))], rt=.4)
        t.at("zero point four degrees", FadeIn(T("bias: 0.4° per second", 2.2, 1.6, 48, BIAS)))
        t.at("It starts with a bias of zero", FadeIn(T("the filter thinks: 0", 2.2, .4, 48)))
        t.at("wrong by seven degrees", FadeIn(T("attitude: 7° wrong", 2.2, -.8, 48, RED)))

    def p_trial_2(self, t):
        g, P = self.plot((0, 60), (0, 7.6), (2, 4, 6), "attitude error in degrees", (20, 40, 60))
        n = 601
        e = np.r_[np.linalg.norm(START), np.linalg.norm(ERR[:n, :3], axis=1)]
        self.show([FadeIn(g), FadeIn(Dot(P(0, e[0]), radius=.15, color=RED))], rt=.4)
        t.at("Look at the attitude error", Create(self.curve(P, np.r_[0, TIME[:n]], e, SEE, 6)), rt=2.4)
        t.at("two arrows are enough", FadeIn(T("the first look: most of it is gone", 1.2, 1.2, 42, GREEN)))

    def p_trial_3(self, t):
        g, P = self.plot((0, 60), (-.56, .5), (), "bias estimate", (20, 40, 60), w=9.4)
        self.show([FadeIn(g), *[FadeIn(DashedLine(P(0, b), P(60, b), color=WHITE, stroke_width=4)) for b in BETA / D]], rt=.4)
        t.at("the three lines start to move", *[Create(self.curve(P, TIME[:601], BH[:601, j], c, 6)) for j, c in enumerate((BIAS, CLOUD, NOTE))], rt=3.0)
        t.at("After sixteen seconds", FadeIn(DashedLine(P(16, -.56), P(16, .5), color=GREEN, stroke_width=6)), FadeIn(T("16 s", P(16, 0)[0] + .7, P(16, .46)[1], 46, GREEN)))
        t.at("all three are right", FadeIn(T("truth", 5.0, P(0, .3)[1], 40)))

    def p_trial_4(self, t):
        self.show([], rt=.2)
        t.at("less than a hundredth", FadeIn(T("after 200 s", 2.4, 1.6, 46)), FadeIn(self.bar(-2.4, -2.0, 3.2, RED, "gyro alone", "0.4° per s", 1.6, 42)), FadeIn(self.bar(2.4, -2.0, .08, GREEN, "with the filter", "< 0.01", 1.6, 42)))
        t.at("forty times better", FadeIn(T("40 × better", 2.4, .5, 52, GREEN)))

    def p_trial_5(self, t):
        g, P = self.plot((0, 100), (-2.1, 2.1), (-1, 0, 1), "roll error in degrees", (50, 100))
        n = 1001
        s = 3 * SIGMA[:n, 0]
        self.show([FadeIn(g), FadeIn(self.curve(P, TIME[:n], ERR[:n, 0], SEE, 5))], rt=.4)
        t.at("its three sigma lines", *[Create(self.curve(P, TIME[:n], k * s, CLOUD, 6)) for k in (1, -1)], rt=1.4)
        t.at("stays inside", FadeIn(T("inside, all the time", 2.4, 1.2, 44, GREEN)))

    def p_trial_6(self, t):
        self.show([], rt=.2)
        t.at("end of module five", FadeIn(tex(r"\varepsilon = \mathbf e^T\,\mathbf P^{-1}\,\mathbf e", size=116, color=SEE).move_to([0, 1.1, 0])))
        t.at("the average is six", FadeIn(T("6 states: average 6", 0, -1.0, 56, GREEN)))

    def p_trial_7(self, t):
        g, P = self.plot((0, 200), (2, 11), (6,), "average NEES, 15 satellites", (100, 200))
        self.show([FadeIn(g)], rt=.4)
        t.at("we take fifteen", Create(self.curve(P, TIME[::5], MANY[::5], SEE, 5)), rt=2.0)
        t.at("between four point four", FadeIn(self.zone(P, 0, 200, *BAND, GREEN, .25)), FadeIn(T("4.4 to 7.9", 3.6, -1.75, 44, GREEN)))
        t.at("it leaves the band", FadeIn(Circle(.75, color=RED, stroke_width=7).move_to(P(194, 8.7))))
        t.at("bad luck", FadeIn(T("150 satellites: 5.96", .9, 1.3, 46, GREEN)))

    def p_trial_8(self, t):
        g, P = self.plot((0, 60), (0, 92), (30, 60, 90), "attitude error in degrees", (20, 40, 60))
        self.show([FadeIn(g)], rt=.4)
        c = VGroup(*[self.curve(P, np.r_[0, TIME[:601:3] + .4], np.r_[HARD0[j], HARD[:601:3, j]], CLOUD, 4) for j in range(40)])
        t.at("I tried forty", FadeIn(VGroup(*[Dot(P(0, h_), radius=.09, color=RED) for h_ in HARD0])), Create(c), rt=2.0)
        t.at("about one degree", FadeIn(T("after 1 minute: all near 1°", 1.6, .6, 46, GREEN)))

    def p_trial_9(self, t):
        self.show([], rt=.2)
        t.at("That's not guaranteed", FadeIn(T("not guaranteed", 0, 1.9, 54, RED)))
        t.at("first order formulas", FadeIn(T("a tangent, first order", 0, 1.1, 42, GREY_A)))
        t.at("solve Wahba's problem", FadeIn(VGroup(*self.flow([["two", "arrows"], ["Wahba"], ["MEKF"]], -.4, [SEE, WHITE, GREEN], w=3.2, size=46))))
        t.at("With its covariance", FadeIn(T("attitude + covariance", 0, -2.0, 48, GREEN)))

    def p_trial_10(self, t):
        self.show([], rt=.2)
        self.rows(t, [("its three sigma lines", "error inside the three sigma lines", WHITE), ("close to six", "average NEES near 6", SEE), ("a good start", "a good start from Wahba", GREEN)], 0, 1.3, 1.3, 50)

    # ============================================================ 9 - drone
    def drone(self, at, deg=0.0, k=1.0):
        g = VGroup(Line([-1.5, 0, 0], [1.5, 0, 0], color=WHITE, stroke_width=9), RoundedRectangle(width=1.0, height=.45, corner_radius=.12, color=WHITE, fill_color=GREY_D, fill_opacity=1, stroke_width=4),
                   *[Line([s * 1.5, 0, 0], [s * 1.5, .3, 0], color=WHITE, stroke_width=7) for s in (-1, 1)], *[Line([s * 1.5 - .6, .32, 0], [s * 1.5 + .6, .32, 0], color=GREY_B, stroke_width=8) for s in (-1, 1)])
        return g.scale(k, about_point=ORIGIN).rotate(np.radians(deg), about_point=ORIGIN).shift(pic(at))

    def p_drone_1(self, t):
        self.show([FadeIn(self.drone((-3.4, .2), 0, 1.3))], rt=.4)
        t.at("feels the floor", FadeIn(arrow2([-3.4, .6, 0], [-3.4, 2.4, 0], GREY_B, sw=9)))
        t.at("the minus of it", FadeIn(arrow2([-3.4, -.2, 0], [-3.4, -2.2, 0], SEE, sw=11)), FadeIn(tex(r"\mathbf b = -\frac{\mathbf f}{|\mathbf f|}", size=80, color=SEE).move_to([3.2, 1.5, 0])))
        t.at("Zero, zero, one", FadeIn(tex(r"\mathbf r = \begin{bmatrix}0\\0\\1\end{bmatrix}", size=68, color=MAP_).move_to([3.2, -1.2, 0])))

    def p_drone_2(self, t):
        self.show([], rt=.2)
        t.at("from the magnetometer", FadeIn(tex(r"\mathbf b = \frac{\mathbf m_B}{|\mathbf m_B|}", size=92, color=SEE).move_to([-3.3, .5, 0])), FadeIn(T("magnetometer", -3.3, 2.1, 46)))
        t.at("at your place", FadeIn(tex(r"\mathbf r = \frac{\mathbf m_N}{|\mathbf m_N|}", size=92, color=MAP_).move_to([3.3, .5, 0])), FadeIn(T("map of the field", 3.3, 2.1, 46)))
        t.at("only want directions", FadeIn(T("only directions", 0, -1.8, 50)))

    def p_drone_3(self, t):
        self.show([FadeIn(self.drone((0, 1.0), 0, 1.2))], rt=.4)
        t.at("lie to you", FadeIn(T("When does it lie?", 0, -1.2, 60, SEE)))

    def p_drone_4(self, t):
        self.show([FadeIn(self.drone((-3.4, .6), -14, 1.2))], rt=.4)
        t.at("isn't straight down", FadeIn(DashedLine([-3.4, .2, 0], [-3.4, -2.2, 0], color=GREY_B, stroke_width=5)), FadeIn(arrow2([-3.4, .2, 0], [-4.2, -2.2, 0], RED, sw=11)))
        t.at("isn't nine point eight one", FadeIn(tex(r"|\mathbf f| \ne 9.81\ ?", size=88, color=RED).move_to([3.2, 1.2, 0])))
        t.at("we make sigma larger", FadeIn(T("larger sigma,", 3.2, -.4, 46, GREEN)), FadeIn(T("or skip it", 3.2, -1.1, 46, GREEN)))

    def p_drone_5(self, t):
        self.show([], rt=.2)
        t.at("much stronger, or much weaker", FadeIn(tex(r"|\mathbf m_B| \ne |\mathbf m_N|\ ?", size=92, color=RED).move_to([0, 1.5, 0])))
        t.at("a motor, or a car", FadeIn(T("motor, car, steel beam", 0, .1, 48)))
        t.at("The gyro can carry us", FadeIn(T("skip it: the gyro carries us", 0, -1.4, 50, GREEN)))

    def p_drone_6(self, t):
        self.show([], rt=.2)
        t.at("You can add an arrow", FadeIn(T("+ an arrow, − an arrow: any time", 0, .9, 50)))
        t.at("a bit more unsure", FadeIn(T("fewer looks, less sure", 0, -.7, 50, NOTE)))

    def p_drone_7(self, t):
        self.show([], rt=.2)
        self.rows(t, [("down comes from", "down: accelerometer", SEE), ("north comes from", "north: magnetometer", "#ff8a80"), ("check its length", "first check the length", GREEN)], 0, 1.3, 1.3, 54)

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.2)
        t.at("a full quaternion", FadeIn(self.address((-3.3, 1.0), 4.6, 1.8)), FadeIn(T("address", -3.3, -.6, 46, SEE)))
        t.at("a small note", FadeIn(self.note([r"$\delta\boldsymbol\theta,\ \Delta\boldsymbol\beta"], (3.3, 1.0), 4.0, 52)), FadeIn(T("note", 3.3, -.6, 46, NOTE)))
        t.at("only works on the note", FadeIn(T("the Kalman filter works on the note", 0, -2.0, 46)))

    def p_recap_2(self, t):
        self.show([], rt=.2)
        for k, cue in enumerate(("the gyro carries you", "an arrow corrects you", "the note into the address")):
            t.at(cue, FadeIn(self.ring3()[k]))
        t.at("Carry, correct", FadeIn(self.ring3()[3:]))

    def p_recap_3(self, t):
        self.show([FadeIn(self.errs()), FadeIn(self.pts(_q))], rt=.4)
        t.at("something about the pull", FadeIn(T("bias", 4.8, -1.4, 50, BIAS)), FadeIn(T("found", 4.8, -2.1, 50, BIAS)))

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("three functions", FadeIn(self.mono("vector_meas_jacobian", 0, 1.8, 46, SEE)), FadeIn(self.mono("mekf_propagate", 0, .8, 46, GYRO)), FadeIn(self.mono("mekf_update", 0, -.2, 46, NOTE)))
        t.at("fifteen satellites", FadeIn(T("15 satellites, a bad gyro", 0, -1.6, 48)))

    def p_recap_5(self, t):
        g, P = self.chart((-5.6, -2.2), 6.6, 4.4, (0, 4), (0, 4))
        x = np.linspace(.2, 3.9, 60)
        f = lambda u: .27 * u ** 2                                             # noqa: E731
        self.show([FadeIn(g), FadeIn(self.curve(P, x, f(x), CLOUD, 8))], rt=.4)
        t.at("a tangent", FadeIn(Line(P(1.1, f(2) - .9 * 1.08), P(3.6, f(2) + 1.6 * 1.08), color=SEE, stroke_width=8)))
        t.at("too strong for a tangent", FadeIn(T("too strong", 3.8, .8, 50, RED)), FadeIn(T("a curve?", 3.8, .1, 50, RED)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        t.at("No slopes", FadeIn(T("no slopes", 0, 2.1, 52)))
        t.at("a small team of scouts", *[FadeIn(Dot([-4.4, y, 0], radius=.17, color=SEE)) for y in (.8, 0, -.8)], FadeIn(self.card(["curve"], (0, 0, 0), 2.8, 48)), *[FadeIn(arrow2([-4.0, y, 0], [-1.7, .3 * y, 0], WHITE, sw=6)) for y in (.8, 0, -.8)])
        t.at("where they come out", *[FadeIn(arrow2([1.7, .3 * y, 0], [3.8, z, 0], WHITE, sw=6)) for y, z in ((.8, .9), (0, .1), (-.8, -.3))], *[FadeIn(Dot([4.2, z, 0], radius=.17, color=GREEN)) for z in (.9, .1, -.3)])
        t.at("the last lecture", FadeIn(T("lecture 5: the UKF", 0, -2.2, 50, GREEN)))
