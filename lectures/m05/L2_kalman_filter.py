"""m05.L2 - Recursive least squares and the Kalman filter: the pictures.

The words are in L2_kalman_filter.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

The train is Example 10-6 of Vallado, the marble is Example 10-1.

Examiner rule: this lecture does not show a formula or a number for the Kalman gain
(derivation D3), not the Joseph form or the true variance for any gain (D4), not the
updated error in terms of the old one, no element-wise F P F^T + Q, no process noise
matrix of the constant velocity model (lecture 3), no variance formula for a random
constant, and it does not answer the questions of "Check yourself".
Sources: L2_kalman_filter.sources.md.
"""

from manim import *
import numpy as np

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_orbits import *

PRED, WIND = "#d59bff", "#ff8a80"                                              # the prediction, the process noise


def update(x, P, H, r, z):
    """One scalar measurement. Returns the new estimate, its covariance, the innovation and its variance."""
    S = H @ P @ H + r
    K = P @ H / S
    J = np.eye(len(x)) - np.outer(K, H)
    return x + K * (z - H @ x), J @ P @ J.T + r * np.outer(K, K), z - H @ x, S


# ---------------------------------------------------------------------------- the boat: place (m) and speed (m/s), one step = 1 s
F2, H2 = np.array([[1, 1], [0, 1.0]]), np.array([1, 0.0])
X0, P0, Q0, R0, Z1 = np.array([0, 2.0]), np.diag([4, 1.0]), np.diag([.25, .25]), 1.0, 4.0
XM, PF = F2 @ X0, F2 @ P0 @ F2.T
PM = PF + Q0
XP, PP, NU, S1 = update(XM, PM, H2, R0, Z1)
assert XM.tolist() == [2, 2] and PF.tolist() == [[5, 1], [1, 1]] and PM.tolist() == [[5.25, 1], [1, 1.25]]
assert NU == 2 and S1 == 6.25 and np.allclose(XP, [3.68, 2.32])
assert round(PM[0, 0] ** .5, 1) == 2.3 and round(PP[0, 0] ** .5, 1) == .9 and PP[1, 1] < PM[1, 1] and round((40 - 2) / S1 ** .5) == 15
VAGUE, SHARP = (update(XM, PM * s * s / PM[0, 0], H2, R0, Z1)[0][0] for s in (10, .1))
assert (round(VAGUE, 2), round(SHARP, 2)) == (3.98, 2.02)
COAST = [P0]
for _ in range(60):
    COAST.append(F2 @ COAST[-1] @ F2.T + Q0)
SC = [P[0, 0] ** .5 for P in COAST]
assert round(SC[1], 1) == 2.3 and round(SC[10]) == 13 and 140 < SC[60] < 150

# ---------------------------------------------------------------------------- the train of Vallado, Example 10-6
F3 = np.array([[1, 5, 12.5], [0, 1, 5], [0, 0, 1.0]])
Q3, H3, R3T, ZT = np.diag([1, .01, .01]), np.array([1, 0, 0.0]), 25.0, (385, 234, 85, 2)
_x, _P = np.array([600, -45, 1.5]), np.diag([225, 25, 1.0])
TRAIN = [(None, None, _x, _P, None, None)]                                     # predicted x, P; updated x, P; innovation, S
for _z in ZT:
    _m, _M = F3 @ _x, F3 @ _P @ F3.T + Q3
    _x, _P, _n, _s = update(_m, _M, H3, R3T, _z)
    TRAIN.append((_m, _M, _x, _P, _n, _s))
SG = [np.sqrt(np.diag(a[3])) for a in TRAIN]
assert [round(a[4], 1) for a in TRAIN[1:]] == [-8.8, 26.8, -46.8, 24.3] and round(TRAIN[3][5] ** .5) == 20
assert round(TRAIN[1][0][0]) == 394 and round(TRAIN[1][1][0, 0] ** .5) == 32 and round(SG[1][0], 1) == 4.9 and round(TRAIN[1][0][1], 1) == -37.5
assert round(TRAIN[1][2][1]) == -39 and round(SG[4][1], 1) == 1.3 and round(SG[4][2], 1) == .2 and round(TRAIN[4][2][1]) == -15 and round(45 * 3.6) == 162

# ---------------------------------------------------------------------------- a covariance that breaks
KB = np.array([.5, .5])
SHORT = (np.eye(2) - np.outer(KB, H2)) @ PM
TRUEB = (np.eye(2) - np.outer(KB, H2)) @ PM @ (np.eye(2) - np.outer(KB, H2)).T + R0 * np.outer(KB, KB)
assert np.allclose(SHORT, [[2.625, .5], [-1.625, .75]])
_e = draws(np.diag([1, 1.0]), 400, 8)
_w = np.random.default_rng(12).normal(size=400)
_w = (_w - _w.mean()) - _e @ (_e.T @ _w) / 399
_w /= _w.std(ddof=1)
EB = (_e @ np.linalg.cholesky(PM).T) @ (np.eye(2) - np.outer(KB, H2)).T - np.outer(_w, KB)
assert np.allclose(np.cov(EB.T), TRUEB, atol=1e-6)
f4 = np.float32
P4, R4 = np.array([[1e4, 90], [90, 1]], f4), f4(1e-4)
K4 = P4[:, 0] / f4(P4[0, 0] + R4)
J4 = np.eye(2, dtype=f4) - np.outer(K4, f4([1, 0]))
S4, G4 = J4 @ P4, J4 @ P4 @ J4.T + R4 * np.outer(K4, K4)
assert S4[0, 0] == 0 and S4[0, 1] == 0 and 0 < S4[1, 0] < 1e-5 and np.linalg.eigvalsh((S4 + S4.T).astype(float) / 2)[0] < 0
assert round(float(G4[0, 0]) ** .5, 4) == .01

# ---------------------------------------------------------------------------- the marble, one point after the other
YM = [1, 1, 2, 3, 3, 4, 4, 6.0]
_x, _P = np.zeros(2), np.eye(2) * 1e8
MAR = []
for _k, _z in enumerate(YM):
    if _k:
        _x, _P = F2 @ _x, F2 @ _P @ F2.T
    _x, _P, _n, _s = update(_x, _P, H2, 1.0, _z)
    MAR.append(_x)
MAR = np.array(MAR)
for _k in range(1, 8):                                                          # the same as least squares with all points until then
    _b, _a = np.polyfit(np.arange(1, _k + 2), YM[:_k + 1], 1)
    assert np.allclose(MAR[_k], [_a + _b * (_k + 1), _b], atol=1e-6)
assert [round(b, 1) for b in MAR[1:5, 1]] == [0, .5, .7, .6] and round(MAR[7, 1], 3) == .667 and round(MAR[7, 0], 2) == 5.33


# ---------------------------------------------------------------------------- healthy and sick
def run(n, seed, wave=0.0):
    """Innovations and their sigma. wave: amplitude (m) of a motion that the filter doesn't know."""
    rng = np.random.default_rng(seed)
    Q, r = np.diag([.01, .04]), 9.0
    x, xh, P, out = np.array([0, 2.0]), np.array([0, 2.0]), np.diag([25, 4.0]), []
    for k in range(1, n + 1):
        x = F2 @ x + np.sqrt(np.diag(Q)) * rng.normal(size=2)
        d = wave * np.sin(TAU * k / 14)
        xh, P, nu, S = update(F2 @ xh, F2 @ P @ F2.T + Q, H2, r, x[0] + d + 3 * rng.normal())
        out.append((nu, S ** .5, x[0] + d, xh[0]))
    return np.array(out)


GOOD, SICK = run(60, 19), run(60, 17, 7.0)


def lag1(a):
    return float((a[1:, 0] * a[:-1, 0]).sum() / (a[:, 0] ** 2).sum())


assert .93 <= np.mean(abs(GOOD[:, 0]) < 2 * GOOD[:, 1]) <= .97 and abs(lag1(GOOD)) < .1 and lag1(SICK) > .5


class Lecture(EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "old.11": "a second way to write it",
        "predict.6": "you already know this step",
        "surprise.5": "why is a surprise never zero?",
        "gain.13": "What does best mean?",
        "break.1": "How do you get the new P?",
        "same.3": "the same points, one after the other",
    }

    # ============================================================ shared pictures
    def coach(self, x, y=0.0, k=1.0, color=WHITE):
        """A fast train that goes to the right. x: its nose."""
        b = VMobject(color=color, fill_color=GREY_D, fill_opacity=1, stroke_width=4).set_points_as_corners([[-3, 0, 0], [-3, .7, 0], [-.9, .7, 0], [-.15, .3, 0], [0, 0, 0], [-3, 0, 0]])
        w = VGroup(*[Rectangle(width=.32, height=.22, stroke_width=0, fill_color=CLOUD, fill_opacity=.9).move_to([-2.6 + .48 * i, .42, 0]) for i in range(4)])
        return VGroup(b, w).scale(k, about_point=ORIGIN).shift([x, y, 0])

    def rails(self, y=-1.2, platform=5.0):
        return VGroup(Line([-6.6, y, 0], [6.6, y, 0], color=GREY_B, stroke_width=5), Rectangle(width=1.5, height=.45, color=GREY_A, fill_color=GREY_D, fill_opacity=1).move_to([platform + .75, y + .24, 0]))

    def beat(self, on=0, y=.3, size=44):
        """Predict and update, a circle with two stations."""
        c = [PRED if on in (0, 1) else GREY_B, MEAS if on in (0, 2) else GREY_B]
        a = VGroup(*[VGroup(RoundedRectangle(width=3.6, height=1.5, corner_radius=.25, color=q, stroke_width=6), txt(s, size, q)).move_to([x, y, 0]) for s, x, q in (("predict", -3.0, c[0]), ("update", 3.0, c[1]))])
        up = CurvedArrow(np.array([-2.4, y + .95, 0]), np.array([2.4, y + .95, 0]), angle=-1.0, color=WHITE, stroke_width=6)
        dn = CurvedArrow(np.array([2.4, y - .95, 0]), np.array([-2.4, y - .95, 0]), angle=-1.0, color=WHITE, stroke_width=6)
        return a, VGroup(up, dn)

    KP, OP = .8, (-2.3, -.6)                                                 # the plane place-speed: scale, and the point (0 m, 2 m/s)

    def at2(self, x):
        return np.array([self.OP[0] + self.KP * x[0], self.OP[1] + self.KP * (x[1] - 2), 0])

    def plane(self):
        y0 = self.OP[1] - 2.0
        g = VGroup(arrow2([-6.5, y0, 0], [6.5, y0, 0], GREY_B, sw=4), arrow2([-6.3, y0 - .2, 0], [-6.3, 1.9, 0], GREY_B, sw=4),
                   txt("place (m)", 30, GREY_B).move_to([5.6, y0 + .32, 0]), txt("speed (m/s)", 30, GREY_B).move_to([-5.3, 2.15, 0]))
        for x in (0, 2, 4, 6, 8):
            q = self.at2((x, 2))[0]
            g.add(Line([q, y0 - .1, 0], [q, y0 + .1, 0], color=GREY_B, stroke_width=4), txt(str(x), 30, GREY_B).move_to([q, y0 - .29, 0]))
        q = self.at2((0, 2))[1]
        g.add(Line([-6.4, q, 0], [-6.2, q, 0], color=GREY_B, stroke_width=4), txt("2", 30, GREY_B).move_to([-6.0, q, 0]))
        return g

    def cl(self, x, P, color=CLOUD, seed=4, n=260, op=.55):
        X = draws(P, n, seed)
        return self.cloud(self.at2(x), self.KP, X[np.einsum("ij,jk,ik->i", X, np.linalg.inv(P), X) < 2.5 ** 2], color, op=op)

    def el(self, x, P, color=EST, n=2.0, **kw):
        return VGroup(self.ell(self.at2(x), self.KP, P, color, n, **kw), Dot(self.at2(x), radius=.1, color=color))

    def m2(self, A, x, y, name, color=WHITE, d=0, size=60):
        return self.mat2(A, (x, y), size=size, d=d, color=color, pre=name + " = ")

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.rails())], rt=.4)
        c = self.coach(-6.8, -1.2)
        t.at("a very fast one", c.animate.shift(4.2 * RIGHT), rt=1.6)
        t.at("six hundred metres away", FadeIn(self.span([-2.5, -.1, 0], [5.0, -.1, 0], VEC)), FadeIn(T("600 m", 1.3, .4, 50, VEC)))
        t.at("forty five metres per second", FadeIn(T("45 m/s", -4.2, 1.6, 50)))
        t.at("a hundred and sixty kilometres", FadeIn(T("= 160 km/h", -.9, 1.6, 50, GREY_A)))

    def p_open_2(self, t):
        self.show([FadeIn(self.rails()), FadeIn(self.coach(-2.6, -1.2))], rt=.4)
        t.at("no speedometer", FadeIn(s := T("speed: ?", -4.2, 1.7, 48, RED)))
        t.at("There's only a radar", FadeIn(Dot([-2.5, -.9, 0], radius=.14, color=MEAS)), FadeIn(DashedLine([-2.4, -.9, 0], [4.9, -.9, 0], color=MEAS, stroke_width=6)), FadeIn(T("radar", 1.3, -.45, 40, MEAS)))
        t.at("every five seconds", FadeIn(T("one number every 5 s", 2.6, 1.7, 44, MEAS)))
        t.at("wrong by about five metres", FadeIn(T("± 5 m", 2.6, .9, 48, MEAS)))

    def p_open_3(self, t):
        self.show([FadeIn(self.rails(platform=0)), FadeIn(c := self.coach(-3.2, -1.2))], rt=.4)
        t.at("is your speed", FadeIn(T("How fast am I now?", 0, 1.6, 56, EST)))
        t.at("through the station", c.animate.shift(9.4 * RIGHT), rt=1.6)

    def p_open_4(self, t):
        a, r = self.beat()
        self.show([FadeIn(T("a method that never waits", 0, -2.4, 40, GREY_B))], rt=.2)
        t.at("one good guess", FadeIn(T("one good", 0, .55, 38, EST)), FadeIn(T("guess", 0, .02, 38, EST)))
        t.at("forward with physics", FadeIn(a[0]), FadeIn(T("physics", -4.6, -1.0, 38, PRED)))
        t.at("with each new number", FadeIn(r[0]), FadeIn(a[1]), FadeIn(T("a new number", 4.7, -1.0, 38, MEAS)))
        t.at("Kalman filter", FadeIn(r[1]), FadeIn(T("the Kalman filter", 0, 2.4, 54, EST)))

    def p_open_5(self, t):
        self.show([FadeIn(arrow2([-6.3, -.4, 0], [6.3, -.4, 0], GREY_B, sw=5))], rt=.4)

        def mark(x, y, s, c):
            return VGroup(Line([x, -.7, 0], [x, -.1, 0], color=c, stroke_width=8), txt(y, 42, c).move_to([x, .35, 0]), txt(s, 40, c).move_to([x, -1.2, 0]))
        t.at("Rudolf Kalman", FadeIn(mark(4.4, "1960", "Kalman", EST)))
        t.at("Peter Swerling", FadeIn(mark(.6, "1958", "Swerling", MEAS)))
        t.at("But the name stayed", FadeIn(T("The “Kalman” filter", 2.6, 1.7, 48, EST)))
        t.at("Gauss and Legendre", FadeIn(mark(-4.4, "around 1800", "Gauss, Legendre", GREY_A)))

    def moon(self, at, r):
        o = pic(at)
        g = VGroup(Circle(r, color=GREY_A, fill_color=GREY_C, fill_opacity=1, stroke_width=3).move_to(o))
        for x, y, q in ((-.3, .35, .2), (.4, .1, .14), (-.1, -.35, .16), (.25, -.6, .1), (-.6, -.15, .1), (.35, .6, .09)):
            g.add(Circle(r * q, stroke_width=0, fill_color=GREY_D, fill_opacity=.8).move_to(o + r * np.array([x, y, 0])))
        return g

    def p_open_6(self, t):
        self.show([FadeIn(self.globe((-5.0, -1.2, 0), 1.1, View(20, 20), 0, land=True))], rt=.4)
        P = [np.array([-3.8 + 7.4 * s, -1.0 + 1.5 * s + 1.4 * np.sin(PI * s), 0]) for s in np.linspace(0, 1, 60)]
        t.at("flew to the Moon", FadeIn(self.moon((4.8, .8), .9)), Create(VMobject(color=EST, stroke_width=6).set_points_as_corners(P)), rt=1.6)
        t.at("computers on board of Apollo", FadeIn(T("Apollo: capsule and lander", -2.3, 2.3, 44, EST)))
        t.at("the Space Shuttle", FadeIn(T("Space Shuttle: more than 100 missions", 1.6, -1.6, 38)))
        t.at("no failure", FadeIn(T("no failure ever blamed on the filter", 1.6, -2.4, 38, GREEN)))

    def p_open_7(self, t):
        self.goals(t, ["Tell the two steps, predict and update", "Read the covariance before and after", "See when a filter believes nonsense"],
                   ["Say in your own words", "Read the covariance", "believe nonsense"], "After this lecture, you can", 42, .7)

    # ============================================================ 1 - the old answer
    def stack(self, n, x=-3.4, y0=-2.3, color=MEAS, w=3.4, dy=.2):
        g = VGroup(*[Rectangle(width=w, height=dy * .7, stroke_width=0, fill_color=color, fill_opacity=.9).move_to([x, y0 + dy * k, 0]) for k in range(n)])
        g.audit_ok = True
        return g

    def p_old_1(self, t):
        self.show([], rt=.2)
        s = self.stack(12, -4.2, -1.6)
        t.at("All the measurements", FadeIn(s), FadeIn(T("all measurements", -4.2, -2.2, 36, MEAS)))
        t.at("then you solve", FadeIn(arrow2([-2.1, -.4, 0], [.4, -.4, 0], WHITE)), FadeIn(T("solve", -.85, .1, 40)), FadeIn(self.card([tex(r"\hat{\mathbf x},\ \mathbf P", size=64, color=EST)], np.array([2.6, -.4, 0]), w=3)))
        t.at("called a batch", FadeIn(T("batch", 0, 2.2, 60)))

    def p_old_2(self, t):
        s = self.stack(24, -4.2)
        self.show([], rt=.2)
        t.at("one measurement per second", LaggedStart(*[FadeIn(r) for r in s], lag_ratio=.1), rt=2.4)
        t.at("After an hour", FadeIn(T("1 hour:  3,600 rows", 2.6, 1.4, 44, MEAS)))
        t.at("After a day", FadeIn(T("1 day:  86,400 rows", 2.6, .4, 44, MEAS)))
        t.at("do it all again", FadeIn(T("all again, every second?", 2.6, -1.0, 44, RED)))

    def p_old_3(self, t):
        self.show([], rt=.2)
        t.at("Your answer from one second", FadeIn(self.card([tex(r"\hat{\mathbf x},\ \mathbf P", size=72, color=EST), "from one second ago"], np.array([-3.0, .2, 0]), w=4)))
        t.at("use it again", FadeIn(arrow2([-.5, .2, 0], [2.2, .2, 0], WHITE)), FadeIn(T("use it again?", 4.3, .2, 46, RED)))

    def p_old_4(self, t):
        self.show([], rt=.2)
        t.at("as if it were a measurement", FadeIn(T("the old estimate = one more measurement", 0, 2.1, 46, EST)))
        t.at("It has a value", FadeIn(tex(r"\hat{\mathbf x}", size=120, color=EST).move_to([-3, .2, 0])), FadeIn(T("its value", -3, -1.1, 42)))
        t.at("it has an uncertainty", FadeIn(tex(r"\mathbf P", size=120, color=EST).move_to([3, .2, 0])), FadeIn(T("its uncertainty", 3, -1.1, 42)))

    OS, KS = (-2.4, -.4), 1.15

    def p_old_5(self, t):
        A = cov2(1.25, .8, .5)
        o = np.array(self.OS)
        z = np.array([.9, 0])
        k = A[:, 0] / (A[0, 0] + .16)
        n, N = k * z[0], A - np.outer(k, A[0])
        self.show([], rt=.2)
        t.at("the old estimate, an ellipse", FadeIn(self.ell(o, self.KS, A, CLOUD, 2, fill=.18)), FadeIn(T("old estimate", 3.9, 1.7, 42, CLOUD)))
        t.at("a new strip", FadeIn(self.strip(o + self.KS * z, 0, .8, 2.5, MEAS, .3, self.KS)), FadeIn(T("new measurement", 3.9, .9, 42, MEAS)))
        t.at("there's the new estimate", FadeIn(self.ell(o + self.KS * n, self.KS, N, EST, 2, fill=.35)), FadeIn(self.boat(o + self.KS * n, .45, 20)), FadeIn(T("new estimate", 3.9, .1, 42, EST)))
        t.at("Smaller than both", FadeIn(T("smaller than both", 3.9, -1.2, 42)))

    def p_old_6(self, t):
        self.show([], rt=.2)
        t.at("information can be added", FadeIn(T("information adds up", 0, 2.1, 50, GREEN)))
        t.at("the inverse of P", FadeIn(T("information", -4.0, -1.3, 36, GREY_A)))
        t.at("the new information", FadeIn(a := tex(r"(\mathbf P^+)^{-1}", size=76, color=EST).move_to([-4.0, 0, 0])))
        t.at("the old information", FadeIn(tex("=", size=76).move_to([-2.0, 0, 0])), FadeIn(tex(r"(\mathbf P^-)^{-1}", size=76, color=CLOUD).move_to([-.1, 0, 0])), FadeIn(T("old", -.1, -1.3, 40, CLOUD)))
        t.at("what the new measurement", FadeIn(tex("+", size=76).move_to([1.8, 0, 0])), FadeIn(T("measurement", 4.0, -1.3, 40, MEAS)))
        t.at("H transpose, times", FadeIn(tex(r"\mathbf H^T\mathbf R^{-1}\mathbf H", size=76, color=MEAS).move_to([4.0, 0, 0])))

    def p_old_7(self, t):
        e = tex(r"(\mathbf P^+)^{-1}\hat{\mathbf x}^+", "=", r"(\mathbf P^-)^{-1}\hat{\mathbf x}^-", "+", r"\mathbf H^T\mathbf R^{-1}\mathbf z", size=74).move_to([0, 1.0, 0])
        e[0].set_color(EST)
        e[2].set_color(CLOUD)
        e[4].set_color(MEAS)
        self.show([FadeIn(e[:2])], rt=.4)
        t.at("Each side is weighted", FadeIn(e[2]), FadeIn(e[4]))
        t.at("then you add them", FadeIn(e[3]))
        t.at("a sharp old estimate", FadeIn(self.ell((-3.4, -1.3), 1, np.diag([.05, .03]), CLOUD, 2, fill=.6)), FadeIn(T("sharp: loud", -3.4, -2.4, 42)))
        t.at("A vague one", FadeIn(self.ell((3.4, -1.3), 1, np.diag([.7, .12]), CLOUD, 2, fill=.15)), FadeIn(T("vague: quiet", 3.4, -2.4, 42)))

    def p_old_8(self, t):
        s = self.stack(16, -4.2, -1.8)
        self.show([FadeIn(s)], rt=.4)
        t.at("threw away all", FadeIn(strike(s)))
        t.at("we kept only x hat", FadeIn(self.card([tex(r"\hat{\mathbf x},\ \mathbf P", size=80, color=EST)], np.array([.4, -.2, 0]), w=3.2)))
        t.at("lose something", FadeIn(T("lost?", 4.4, -.2, 60, RED)))

    def p_old_9(self, t):
        self.show([], rt=.2)
        t.at("the same answer", FadeIn(T("all rows at once", -3.7, 1.2, 46, MEAS)), FadeIn(T("one after the other", 3.7, 1.2, 46, EST)))
        t.at("Not almost the same", FadeIn(tex("=", size=130).move_to([0, 1.15, 0])))
        t.at("All that the old rows", FadeIn(tex(r"\hat{\mathbf x},\ \mathbf P", size=96, color=EST).move_to([0, -.7, 0])), FadeIn(T("everything the old rows had to say", 0, -1.8, 42)))

    def p_old_10(self, t):
        self.show([], rt=.2)
        t.at("you keep six numbers", FadeIn(VGroup(*[Square(.38, color=EST, fill_color=EST, fill_opacity=.6, stroke_width=2).move_to([-4.6, 1.15 - .42 * i, 0]) for i in range(6)])), FadeIn(tex(r"\hat{\mathbf x}", size=64, color=EST).move_to([-4.6, 1.95, 0])))
        t.at("a matrix of six by six", FadeIn(VGroup(*[Square(.38, color=EST, fill_color=EST, fill_opacity=.35, stroke_width=2).move_to([-2.9 + .42 * j, 1.15 - .42 * i, 0]) for i in range(6) for j in range(6)])), FadeIn(tex(r"\mathbf P", size=64, color=EST).move_to([-1.85, 1.95, 0])))
        t.at("After one minute", FadeIn(T("after 1 minute", 3.6, 1.0, 44)))
        t.at("after one year", FadeIn(T("after 1 year", 3.6, .1, 44)))
        t.at("always the same size", FadeIn(T("the same size", 3.6, -1.1, 48, GREEN)))

    def p_old_11(self, t):
        def sq(n, x, c, s):
            return VGroup(*[Square(.42, color=c, fill_color=c, fill_opacity=.35, stroke_width=2).move_to([x + .46 * (j - (n - 1) / 2), .3 - .46 * (i - (n - 1) / 2), 0]) for i in range(n) for j in range(n)], txt(s, 40, c).move_to([x, -1.8, 0]))
        self.show([], rt=.2)
        t.at("as large as the state", FadeIn(sq(6, -3.8, CLOUD, "invert 6 × 6")))
        t.at("the matrix inversion lemma", FadeIn(arrow2([-1.6, .3, 0], [1.9, .3, 0], WHITE)), FadeIn(T("matrix inversion lemma", .1, 2.3, 42)))
        t.at("as large as the measurement", FadeIn(sq(1, 3.6, MEAS, "invert 1 × 1")))

    def p_old_12(self, t):
        self.show([], rt=.2)
        t.at("one number", FadeIn(T("one number from the radar", 0, 1.6, 48, MEAS)))
        t.at("one by one", FadeIn(tex(r"1\times 1", size=110, color=MEAS).move_to([-2.8, -.3, 0])))
        t.at("just divide by a number", FadeIn(arrow2([-1.0, -.3, 0], [1.0, -.3, 0], WHITE)), FadeIn(T("just a division", 3.6, -.3, 48, GREEN)))

    def p_old_13(self, t):
        b, a = self.flow((("$\\hat{\\mathbf x},\\ \\mathbf P", "the past"), ("$+\\ \\mathbf z", "a new row"), ("$\\hat{\\mathbf x},\\ \\mathbf P", "now")), y=.2, colors=[CLOUD, MEAS, EST], w=3.1, size=36)
        self.show([], rt=.2)
        t.at("The past fits", FadeIn(b[0]))
        t.at("a new measurement", FadeIn(a[0]), FadeIn(b[1]))
        t.at("added on top", FadeIn(a[1]), FadeIn(b[2]))
        t.at("recursive least squares", FadeIn(T("recursive least squares", 0, 2.1, 54, EST)))

    # ============================================================ 2 - the model
    def river(self, y=-1.2):
        return VGroup(Rectangle(width=13, height=1.3, stroke_width=0, fill_color="#1c4e80", fill_opacity=.55).move_to([0, y, 0]), arrow2([-6.4, y - 1.05, 0], [6.4, y - 1.05, 0], GREY_B, sw=4))

    def p_model_1(self, t):
        b = self.boat((-4.0, -1.2), 1.1)
        self.show([FadeIn(self.river()), FadeIn(b)], rt=.5)
        t.at("a boat that lies still", FadeIn(T("so far: it lies still", 0, 1.8, 46, GREY_A)))
        g = b.copy().set_opacity(.35)
        t.at("has moved", FadeIn(g), b.animate.shift(6.5 * RIGHT), rt=1.8)

    def p_model_2(self, t):
        b = self.boat((-1.5, -1.2), 1.1)
        self.show([FadeIn(self.river()), FadeIn(b)], rt=.5)
        t.at("Where is it", FadeIn(DashedLine([-1.5, -.6, 0], [-1.5, -2.25, 0], color=EST, stroke_width=5)), FadeIn(T("place", -1.5, -2.65, 38, EST)))
        t.at("how fast is it", FadeIn(arrow2([-.6, -1.2, 0], [1.8, -1.2, 0], VEC, sw=8)), FadeIn(T("speed", 2.7, -1.2, 38, VEC)))
        t.at("the state", FadeIn(tex(r"\mathbf x = \begin{bmatrix}\text{place}\\ \text{speed}\end{bmatrix}", size=72).move_to([0, 1.4, 0])))

    def p_model_3(self, t):
        self.show([FadeIn(tex(r"\mathbf x = \begin{bmatrix}\text{place}\\ \text{speed}\end{bmatrix}", size=84).move_to([-2.4, .3, 0]))], rt=.5)
        t.at("The radar only gives", FadeIn(T("measured", 2.6, .75, 44, MEAS)), FadeIn(T("not measured", 2.6, -.2, 44, RED)))

    def p_model_4(self, t):
        self.show([FadeIn(self.river()), FadeIn(self.boat((-3.5, -1.2), 1.1))], rt=.5)
        g = VGroup(*[self.boat((x, -1.2), 1.1).set_opacity(.35) for x in (-1.2, 1.3, 3.8)])
        t.at("where the boat will be", FadeIn(g), FadeIn(T("? ? ?", 1.3, -.15, 46, RED)))
        t.at("everything that you need", FadeIn(T("state: all you need now", 0, 2.1, 46, EST)))
        t.at("to say what comes next", FadeIn(T("to say what comes next", 0, 1.3, 46, EST)))

    def p_model_5(self, t):
        e = VGroup(tex(r"\text{place} + 1\,\text{s}\cdot\text{speed}", size=60), tex(r"\text{speed}", size=60)).arrange(DOWN, buff=.4).move_to([-3.5, .9, 0])
        self.show([], rt=.2)
        t.at("The new place", FadeIn(e[0]))
        t.at("the new speed", FadeIn(e[1]))
        t.at("as a matrix", FadeIn(self.m2(F2, 3.5, .9, r"\mathbf F", EST, size=72)))
        t.at("one step later", FadeIn(tex(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k", size=88).move_to([0, -1.5, 0])))

    def p_model_6(self, t):
        b = self.boat((-2.0, -1.2), 1.1)
        self.show([FadeIn(self.river()), FadeIn(b)], rt=.5)
        w = VGroup(*[arrow2([x, .3, 0], [x + .5, -.5, 0], WIND, sw=6) for x in (-2.6, -1.9, -1.2)])
        t.at("There's wind", FadeIn(w), FadeIn(T("wind, current", 1.6, -.1, 40, WIND)))
        t.at("a small random push", FadeIn(e := tex(r"\mathbf x_{k+1} = \mathbf F\,\mathbf x_k", r"+\ \mathbf w_k", size=80).move_to([-1.6, 1.8, 0])), e[1].animate.set_color(WIND))
        t.at("the process noise", FadeIn(T("process noise", 4.4, 2.05, 36, WIND)))
        t.at("covariance is called Q", FadeIn(tex(r"\mathbf w\sim N(0,\mathbf Q)", size=50, color=WIND).move_to([4.4, 1.35, 0])))

    def p_model_7(self, t):
        self.show([FadeIn(tex(r"\mathbf Q", size=170, color=WIND).move_to([-4.4, .5, 0]))], rt=.5)
        t.at("my model isn't perfect", FadeIn(T("“My model isn't perfect,", 1.6, 1.0, 46)))
        t.at("how wrong it is", FadeIn(T("and it's about this wrong.”", 1.6, .2, 46)))
        t.at("For a satellite", FadeIn(sat(np.array([.2, -1.6, 0]), 1.0)), FadeIn(T("more air than expected", 3.6, -1.6, 36, GREY_A)))

    def p_model_8(self, t):
        self.show([], rt=.2)
        t.at("H times the state", FadeIn(tex(r"\mathbf z_k = \mathbf H\,\mathbf x_k", r"+\ \mathbf v_k", size=88, color=MEAS).move_to([0, 1.3, 0])))
        t.at("the covariance of v", FadeIn(tex(r"\mathbf v\sim N(0,\mathbf R)", size=64, color=MEAS).move_to([-3.2, -.7, 0])))
        t.at("just one, and zero", FadeIn(tex(r"\mathbf H = \begin{bmatrix}1 & 0\end{bmatrix}", size=72, color=MEAS).move_to([3.2, -.7, 0])))

    def p_model_9(self, t):
        g, P = self.chart((-6.2, -1.6), 7.4, 3.2, (0, 40), (-3, 3))
        z = np.random.default_rng(3).normal(size=40)
        self.show([FadeIn(g)], rt=.4)
        t.at("Its mean is zero", FadeIn(VGroup(*[Dot(P(k + .5, v), radius=.08, color=WIND) for k, v in enumerate(z)])), FadeIn(T("mean zero", 4.2, 1.5, 44)))
        t.at("It's white", FadeIn(T("white", 4.2, .5, 48)))
        t.at("doesn't remember", FadeIn(T("(no memory)", 4.2, -.1, 38, GREY_A)))
        t.at("are independent", FadeIn(T("w, v independent", 4.2, -1.2, 40)))

    def four(self, on=False):
        g = VGroup(*[tex(rf"\mathbf {s}", size=130, color=c if on else WHITE).move_to([x, .8, 0]) for s, x, c in (("F", -4.8, PRED), ("Q", -1.9, PRED), ("H", 1.9, MEAS), ("R", 4.8, MEAS))])
        return g

    def p_model_10(self, t):
        self.show([], rt=.2)
        t.at("F, Q, H and R", FadeIn(self.four()))
        t.at("describe the world", FadeIn(T("the world?", -3.35, -1.0, 46, PRED)))
        t.at("describe your sensor", FadeIn(T("the sensor?", 3.35, -1.0, 46, MEAS)))

    def p_model_11(self, t):
        f = self.four()
        self.show([FadeIn(f)], rt=.4)
        t.at("F and Q are the world", f[0].animate.set_color(PRED), f[1].animate.set_color(PRED), FadeIn(T("the world", -3.35, 2.2, 46, PRED)))
        t.at("How it moves", FadeIn(T("how it moves", -5.0, -.7, 32)))
        t.at("how much it shakes", FadeIn(T("how it shakes", -1.7, -.7, 32)))
        t.at("H and R are the sensor", f[2].animate.set_color(MEAS), f[3].animate.set_color(MEAS), FadeIn(T("the sensor", 3.35, 2.2, 46, MEAS)))
        t.at("What it sees", FadeIn(T("what it sees", 1.9, -.7, 34)))
        t.at("how well", FadeIn(T("how well", 4.8, -.7, 34)))

    def p_model_12(self, t):
        self.show([FadeIn(arrow2([-6, -.6, 0], [6, -.6, 0], GREY_B, sw=5)), FadeIn(Line([0, -1.1, 0], [0, -.1, 0], color=MEAS, stroke_width=9)), FadeIn(T("measurement", 0, -1.6, 42, MEAS))], rt=.4)
        t.at("gets a little minus", FadeIn(tex(r"\hat{\mathbf x}^-,\ \mathbf P^-", size=80, color=PRED).move_to([-3, .8, 0])), FadeIn(T("just before", -3, 1.9, 44, PRED)))
        t.at("it gets a plus", FadeIn(tex(r"\hat{\mathbf x}^+,\ \mathbf P^+", size=80, color=EST).move_to([3, .8, 0])), FadeIn(T("just after", 3, 1.9, 44, EST)))

    def p_model_13(self, t):
        a, r = self.beat()
        self.show([], rt=.2)
        t.at("Predict, update", FadeIn(a), Create(r[0]), Create(r[1]), rt=1.2)
        t.at("you think", FadeIn(T("you think", -4.6, -1.0, 42, PRED)))
        t.at("you look", FadeIn(T("you look", 4.6, -1.0, 42, MEAS)))

    # ============================================================ 3 - predict
    def p_predict_1(self, t):
        self.show([], rt=.2)
        e = self.mat2([["0"], ["2"]], (-3.2, .6), size=90, color=EST, pre=r"\hat{\mathbf x} = ")
        t.at("the boat is at zero", FadeIn(e), FadeIn(T("place: 0 m", 1.9, 1.2, 44)))
        t.at("two metres per second", FadeIn(T("speed: 2 m/s", 1.9, .1, 44)))
        t.at("Our sigma is two", FadeIn(T("± 2 m", 5.1, 1.2, 44, CLOUD)))
        t.at("one metre per second", FadeIn(T("± 1 m/s", 5.1, .1, 44, CLOUD)))

    def p_predict_2(self, t):
        self.show([FadeIn(self.plane())], rt=.5)
        t.at("a four and a one", FadeIn(self.m2(P0, 3.6, 1.8, r"\mathbf P", CLOUD)))
        t.at("Let's draw this cloud", FadeIn(self.cl(X0, P0)), FadeIn(self.el(X0, P0, CLOUD)))

    def p_predict_3(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.cl(X0, P0)), FadeIn(self.el(X0, P0, CLOUD))], rt=.4)
        t.at("it's at two metres", FadeIn(Dot(self.at2(XM), radius=.16, color=PRED)))
        t.at("what happens to the cloud", FadeIn(T("and the cloud?", 3.6, 1.8, 50, RED)))

    def p_predict_4(self, t):
        X = draws(P0, 260, 4)
        X = X[X[:, 0] ** 2 / 4 + X[:, 1] ** 2 < 2.5 ** 2]
        s = ValueTracker(0)
        dots = VGroup(*[Dot(radius=.045, color=RED if v > 1.1 else GREEN if v < -1.1 else CLOUD, fill_opacity=.8) for _, v in X])

        def move(g):
            q = s.get_value()
            for d, (x, v) in zip(g, X):
                d.move_to(self.at2((x + q * (2 + v), 2 + v)))
        move(dots)
        dots.audit_ok = True
        dots.add_updater(move)
        self.show([FadeIn(self.plane()), FadeIn(dots)], rt=.4)
        t.at("faster than we think", FadeIn(T("fast: it goes further", 3.4, 2.4, 40, RED)))
        t.at("is slower", FadeIn(T("slow: it stays behind", 3.4, 1.8, 40, GREEN)))
        t.at("The top moves to the right", s.animate.set_value(1), rt=2.6)
        dots.clear_updaters()

    def p_predict_5(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.cl(X0 + [2, 0], PF)), FadeIn(self.ell(self.at2(X0), self.KP, P0, GREY_B, 2, dashed=True))], rt=.4)
        t.at("the cloud leans over", FadeIn(self.el(XM, PF, PRED)))
        t.at("further than we think", FadeIn(T("further …", 3.4, 2.4, 42)))
        t.at("also faster than we think", FadeIn(T("… then also faster", 3.4, 1.8, 42)))

    def p_predict_6(self, t):
        self.show([], rt=.2)
        t.at("the new covariance is", FadeIn(e := tex(r"\mathbf A\,\mathbf P\,\mathbf A^T", size=110).move_to([0, 1.3, 0])))
        t.at("now our A is called F", FadeIn(arrow2([0, .5, 0], [0, -.4, 0], WHITE)), FadeIn(tex(r"\mathbf F\,\mathbf P\,\mathbf F^T", size=110, color=PRED).move_to([0, -1.2, 0])))

    def p_predict_7(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.el(XM, PF, PRED)), FadeIn(self.ell(self.at2(X0), self.KP, P0, GREY_B, 2, dashed=True))], rt=.4)
        m = self.m2([["4", "0"], ["0", "1"]], 3.4, 1.8, r"\mathbf P", CLOUD)
        self.add(m)
        t.at("from four to five", FadeOut(m), FadeIn(n := self.m2([["5", r"\cdot"], [r"\cdot", r"\cdot"]], 3.4, 1.8, r"\mathbf F\mathbf P\mathbf F^T", PRED)))
        t.at("stays at one", FadeOut(n), FadeIn(q := self.m2([["5", r"\cdot"], [r"\cdot", "1"]], 3.4, 1.8, r"\mathbf F\mathbf P\mathbf F^T", PRED)), rt=.6)
        t.at("in the corners", FadeOut(q), FadeIn(self.m2(PF, 3.4, 1.8, r"\mathbf F\mathbf P\mathbf F^T", PRED)), rt=.6)

    def p_predict_8(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.ell(self.at2(XM), self.KP, PF, GREY_B, 2, dashed=True))], rt=.4)
        t.at("a bit wider everywhere", FadeIn(self.el(XM, PM, PRED)))
        t.at("That's plus Q", FadeIn(tex(r"+\ \mathbf Q", size=70, color=WIND).move_to([-1.2, 2.3, 0])))
        t.at("we get five and a quarter", FadeIn(self.m2([["5.25", "1"], ["1", "1.25"]], 3.6, 1.9, r"\mathbf P^-", PRED)))

    def p_predict_9(self, t):
        self.show([], rt=.2)
        t.at("The estimate goes", FadeIn(tex(r"\hat{\mathbf x}^-_{k+1} = \mathbf F\,\hat{\mathbf x}^+_k", size=96, color=PRED).move_to([0, 1.1, 0])))
        t.at("the covariance goes through", FadeIn(e := tex(r"\mathbf P^-_{k+1} = \mathbf F\,\mathbf P^+_k\,\mathbf F^T", r"+\ \mathbf Q", size=96, color=PRED).move_to([0, -.9, 0])[0]))
        t.at("you add Q", FadeIn(tex(r"+\ \mathbf Q", size=96, color=WIND).next_to(e, RIGHT, buff=.25)))

    def p_predict_10(self, t):
        self.show([], rt=.2)
        t.at("again, and again", LaggedStart(*[FadeIn(T("predict", -4.8 + 3.2 * k, .3 + .0 * k, 46, PRED)) for k in range(4)], lag_ratio=.6), rt=2)

    def p_predict_11(self, t):
        o, k = (0, .1), .042
        self.show([], rt=.2)
        g = [self.ell(o, k, np.diag([COAST[n][0, 0], 12 ** 2 * COAST[n][1, 1] / 4]), c, 1, fill=.12) for n, c in ((1, EST), (10, PRED), (60, RED))]
        t.at("After one second", FadeIn(g[0]), FadeIn(T("1 s:  ±2.3 m", -4.4, -1.7, 40, EST)))
        t.at("After ten", FadeIn(g[1]), FadeIn(T("10 s:  ±13 m", 0, -1.7, 40, PRED)))
        t.at("After a minute", FadeIn(g[2]), FadeIn(T("60 s:  ±145 m", 4.5, -1.7, 40, RED)))
        t.at("Only P tells you", FadeIn(T("only P tells you", 0, 2.4, 46)))

    def p_predict_12(self, t):
        a, r = self.beat(1)
        self.show([FadeIn(a), FadeIn(r)], rt=.5)
        t.at("less certain", FadeIn(T("P grows", -4.6, -1.0, 46, PRED)))

    # ============================================================ 4 - the innovation
    def p_surprise_1(self, t):
        self.show([FadeIn(self.river()), FadeIn(self.boat((.6, -1.2), 1.1))], rt=.5)
        t.at("the radar has a new number", FadeIn(Dot([-6.0, -1.2, 0], radius=.16, color=MEAS)), FadeIn(DashedLine([-5.8, -1.2, 0], [0, -1.2, 0], color=MEAS, stroke_width=6)))
        t.at("four metres", FadeIn(T("z = 4 m", -3, .4, 54, MEAS)))
        t.at("you had expected", FadeIn(T("expected: ?", 3.4, .4, 54, PRED)))

    def nline(self, y=-.6, a=-6.0, k=1.5, names=(0, 2, 4, 6)):
        g = VGroup(arrow2([-6.4, y, 0], [6.4, y, 0], GREY_B, sw=5))
        for x in names:
            g.add(Line([a + 1 + k * x, y - .12, 0], [a + 1 + k * x, y + .12, 0], color=GREY_B, stroke_width=5), txt(f"{x} m", 32, GREY_B).move_to([a + 1 + k * x, y - .55, 0]))
        return g, lambda x: np.array([a + 1 + k * x, y, 0])

    def p_surprise_2(self, t):
        g, X = self.nline()
        self.show([FadeIn(g)], rt=.4)
        t.at("the boat is at two", FadeIn(Dot(X(2), radius=.17, color=PRED)))
        t.at("a perfect radar", FadeIn(T("expected", X(2)[0], .15, 40, PRED)))
        t.at("times the predicted state", FadeIn(tex(r"\mathbf H\,\hat{\mathbf x}^- = 2\ \text{m}", size=80, color=PRED).move_to([0, 1.6, 0])))

    def p_surprise_3(self, t):
        g, X = self.nline()
        self.show([FadeIn(g), FadeIn(Dot(X(2), radius=.17, color=PRED)), FadeIn(Dot(X(4), radius=.17, color=MEAS)), FadeIn(T("expected", X(2)[0] - .5, .1, 40, PRED)), FadeIn(T("seen", X(4)[0] + .4, .1, 40, MEAS))], rt=.4)
        t.at("called the innovation", FadeIn(self.span(X(2) + 1.0 * DOWN, X(4) + 1.0 * DOWN, RED)), FadeIn(T("innovation", X(3)[0], -2.05, 44, RED)))
        t.at("the Greek letter nu", FadeIn(tex(r"\boldsymbol\nu = \mathbf z - \mathbf H\,\hat{\mathbf x}^-", size=84, color=RED).move_to([-1.4, 1.7, 0])))
        t.at("it's two metres", FadeIn(tex(r"= 2\ \text{m}", size=84, color=RED).move_to([3.4, 1.75, 0])))

    def p_surprise_4(self, t):
        self.show([FadeIn(tex(r"\nu = 2\ \text{m}", size=120, color=RED).move_to([-2.4, .3, 0]))], rt=.4)
        t.at("a lot", FadeIn(T("a lot?", 3.2, .3, 60)))

    def p_surprise_5(self, t):
        self.show([], rt=.2)
        t.at("Your prediction", FadeIn(self.bell((-4.0, -.9), .69, 1.15, PRED)), FadeIn(T("prediction", -4.0, -1.5, 40, PRED)))
        t.at("the radar is a bit wrong", FadeIn(tex("+", size=90).move_to([-1.55, -.2, 0])), FadeIn(self.bell((.5, -.9), .3, 2.65, MEAS)), FadeIn(T("radar", .5, -1.5, 40, MEAS)))
        t.at("so their variances add up", FadeIn(tex("=", size=90).move_to([2.35, -.2, 0])), FadeIn(self.bell((4.65, -.9), .75, 1.06, RED, 1.0, 2.6)), FadeIn(T("surprise", 4.75, -1.5, 40, RED)), FadeIn(T("the variances add up", 0, 2.4, 48)))

    def p_surprise_6(self, t):
        self.show([], rt=.2)
        e = tex(r"\mathbf S", "=", r"\mathbf H\,\mathbf P^-\,\mathbf H^T", "+", r"\mathbf R", size=110).move_to([0, .7, 0])
        for k, c in ((0, RED), (2, PRED), (4, MEAS)):
            e[k].set_color(c)
        t.at("this sum S", FadeIn(e[:2]))
        t.at("the covariance of the prediction", FadeIn(e[2]), FadeIn(T("the prediction,", e[2].get_center()[0], -.7, 40, PRED)), FadeIn(T("seen by the sensor", e[2].get_center()[0], -1.25, 40, PRED)))
        t.at("add R", FadeIn(e[3:]), FadeIn(T("noise", e[4].get_center()[0], -.7, 40, MEAS)))

    def p_surprise_7(self, t):
        self.show([], rt=.2)
        t.at("five and a quarter", FadeIn(tex("5.25", size=110, color=PRED).move_to([-4.2, .9, 0])), FadeIn(T("prediction", -4.2, -.1, 40, PRED)))
        t.at("so it brings one", FadeIn(tex("+", size=110).move_to([-2.2, .9, 0])), FadeIn(tex("1", size=110, color=MEAS).move_to([-.9, .9, 0])), FadeIn(T("radar", -.9, -.1, 40, MEAS)))
        t.at("six and a quarter", FadeIn(tex("=", size=110).move_to([.5, .9, 0])), FadeIn(tex(r"6.25", size=110, color=RED).move_to([2.8, .9, 0])), FadeIn(tex(r"= \mathbf S", size=90, color=RED).move_to([5.2, .9, 0])))
        t.at("the square root", FadeIn(tex(r"\sqrt{\mathbf S} = 2.5\ \text{m}", size=90, color=RED).move_to([0, -1.7, 0])))

    def sbell(self):
        return VGroup(self.axis2(), self.bell((0, -1.6), 1.45, 3.0, RED, 1, 3.6), T("−2.5 m", -1.45, -2.1, 34, GREY_A), T("2.5 m", 1.45, -2.1, 34, GREY_A))

    def axis2(self, y=-1.6):
        return arrow2([-6.4, y, 0], [6.4, y, 0], GREY_B, sw=5)

    def p_surprise_8(self, t):
        self.show([FadeIn(self.sbell())], rt=.4)
        t.at("about two and a half", FadeIn(self.bell((0, -1.6), 1.45, 3.0, RED, fill=(-1, 1))))
        t.at("And it got two", FadeIn(Line([1.45 * .8, -1.6, 0], [1.45 * .8, 1.7, 0], color=MEAS, stroke_width=7)), FadeIn(T("2 m", 1.9, 1.9, 44, MEAS)))
        t.at("an ordinary day", FadeIn(T("all is well", 4.6, .6, 46, GREEN)))

    def p_surprise_9(self, t):
        self.show([FadeIn(self.sbell())], rt=.4)
        t.at("forty metres", FadeIn(arrow2([3.0, -.4, 0], [6.3, -.4, 0], MEAS, sw=8)), FadeIn(T("40 m", 4.6, .1, 48, MEAS)))
        t.at("Fifteen sigmas", FadeIn(T("15 sigmas", 4.6, 1.1, 48, RED)))
        t.at("something is broken", FadeIn(T("something is broken", -3.6, 2.3, 44, RED)))

    def p_surprise_10(self, t):
        self.show([], rt=.2)
        t.at("know its estimate", FadeIn(T("A good filter knows its estimate,", 0, 1.5, 48)))
        t.at("how much it may be surprised", FadeIn(T("and how much it may be surprised.", 0, .6, 48)))
        t.at("Keep an eye on S", FadeIn(tex(r"\boldsymbol\nu \sim N(0,\ \mathbf S)", size=100, color=RED).move_to([0, -1.2, 0])))

    # ============================================================ 5 - the gain
    def two(self, extra=()):
        g, X = self.nline(-.6, -5.5, 1.9, (1, 2, 3, 4))
        m = VGroup(g, Dot(X(2), radius=.18, color=PRED), Dot(X(4), radius=.18, color=MEAS), T("you thought", X(2)[0], .1, 40, PRED), T("radar", X(4)[0], .1, 40, MEAS))
        return m, X

    def p_gain_1(self, t):
        m, X = self.two()
        self.show([FadeIn(m[0])], rt=.3)
        t.at("You thought two", FadeIn(m[1]), FadeIn(m[3]))
        t.at("The radar says four", FadeIn(m[2]), FadeIn(m[4]))
        t.at("where's the boat", FadeIn(T("?", X(3)[0], 1.1, 90, EST)))

    def p_gain_2(self, t):
        m, X = self.two()
        self.show([FadeIn(m)], rt=.4)
        t.at("stay at two", FadeIn(Circle(.3, color=PRED, stroke_width=7).move_to(X(2))), FadeIn(T("stubborn", X(2)[0], 1.0, 44, PRED)))
        t.at("jump to four", FadeIn(Circle(.3, color=MEAS, stroke_width=7).move_to(X(4))), FadeIn(T("gullible", X(4)[0], 1.0, 44, MEAS)))
        t.at("somewhere in between", FadeIn(Line(X(2) + .4 * RIGHT, X(4) + .4 * LEFT, color=EST, stroke_width=16)), FadeIn(T("in between", X(3)[0], -2.0, 46, EST)))

    def p_gain_3(self, t):
        self.show([], rt=.2)
        e = tex(r"\hat{\mathbf x}^+", "=", r"\hat{\mathbf x}^-", "+", r"\mathbf K", r"\boldsymbol\nu", size=130).move_to([0, .5, 0])
        for k, c in ((0, EST), (2, PRED), (4, GREEN), (5, RED)):
            e[k].set_color(c)
        t.at("take the prediction", FadeIn(e[:3]))
        t.at("a part of the surprise", FadeIn(e[3]), FadeIn(e[5]))
        t.at("the gain, K", FadeIn(e[4]), FadeIn(T("the gain", e[4].get_center()[0], -1.0, 46, GREEN)))

    def p_gain_4(self, t):
        self.show([], rt=.2)
        t.at("What should K", FadeIn(tex(r"\mathbf K = \;?", size=110, color=GREEN).move_to([0, 1.5, 0])))
        t.at("two people", FadeIn(self.card(["“It's at 2.”"], np.array([-3.3, -.8, 0]), color=PRED, size=44)), FadeIn(self.card(["“It's at 4.”"], np.array([3.3, -.8, 0]), color=MEAS, size=44)))

    def p_gain_5(self, t):
        self.show([], rt=.2)
        t.at("If your prediction is vague", FadeIn(self.bell((-3.8, .3), 1.0, 1.3, PRED, 1, 2.7)), FadeIn(self.bell((-2.9, .3), .22, 2.1, MEAS)), FadeIn(T("vague prediction", -3.4, -.3, 38, PRED)))
        t.at("the measurement gets", FadeIn(T("the radar has the word", -3.4, -1.2, 40, MEAS)))
        t.at("your prediction is sharp", FadeIn(self.bell((2.6, .3), .22, 2.1, PRED)), FadeIn(self.bell((3.7, .3), 1.0, 1.3, MEAS, 1, 2.7)), FadeIn(T("sharp prediction", 3.4, -.3, 38, PRED)))
        t.at("you hardly move", FadeIn(T("you hardly move", 3.4, -1.2, 40, PRED)))

    def p_gain_6(self, t):
        m, X = self.two()
        self.show([FadeIn(m)], rt=.4)
        t.at("a sigma of ten metres", FadeIn(T("if σ = 10 m", X(4)[0], 2.2, 42, PRED)))
        t.at("three point nine eight", FadeIn(a := Dot(X(VAGUE), radius=.13, color=EST)), FadeIn(arrow2(X(VAGUE) + 1.6 * UP, X(VAGUE) + 1.05 * UP, EST)), FadeIn(T(f"{VAGUE:.2f} m", X(4)[0], 1.4, 44, EST)))
        t.at("only ten centimetres", FadeIn(T("if σ = 0.1 m", X(2)[0], 2.2, 42, PRED)))
        t.at("two point zero two", FadeIn(Dot(X(SHARP), radius=.13, color=EST)), FadeIn(arrow2(X(SHARP) + 1.6 * UP, X(SHARP) + 1.05 * UP, EST)), FadeIn(T(f"{SHARP:.2f} m", X(2)[0], 1.4, 44, EST)))
        t.at("Only the trust", FadeIn(T("same radar, same surprise, other trust", 0, -2.2, 42)))

    def p_gain_7(self, t):
        m, X = self.two()
        self.show([FadeIn(m)], rt=.4)
        t.at("three point seven metres", FadeIn(Dot(X(XP[0]), radius=.18, color=EST)), FadeIn(arrow2(X(XP[0]) + 1.7 * DOWN, X(XP[0]) + .75 * DOWN, EST)), FadeIn(T("3.7 m", X(XP[0])[0], -2.6, 48, EST)))
        t.at("less certain than the radar", FadeIn(T("prediction ±2.3 m", -2.4, 1.6, 44, PRED)), FadeIn(T("radar ±1 m", 3.6, 1.6, 44, MEAS)))

    def p_gain_8(self, t):
        self.show([], rt=.2)
        t.at("look at the speed", FadeIn(T("place: 2.0 m → 3.7 m", 0, 1.4, 52, EST)), FadeIn(T("speed: 2.0 m/s → ?", 0, .2, 52, RED)))
        t.at("hasn't said a word", FadeIn(T("the radar measures only the place", 0, -1.4, 42, MEAS)))

    def p_gain_9(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.el(XM, PM, PRED)), FadeIn(self.cl(XM, PM, PRED, op=.35))], rt=.4)
        t.at("goes up to two point three", FadeIn(T("speed: 2.0 → 2.3 m/s", 2.6, 2.2, 44, EST)))
        t.at("The boat is further", FadeIn(T("further …", 4.95, .9, 34)))
        t.at("probably faster too", FadeIn(T("so also faster", 4.95, .3, 34)))

    def cut(self):
        a = self.at2((2, 2))[0], self.at2((6, 2))[0]
        m = self.at2((4, 2))[0]
        return VGroup(Polygon([a[0], -2.7, 0], [a[1], -2.7, 0], [a[1], 1.4, 0], [a[0], 1.4, 0], stroke_width=0, fill_color=MEAS, fill_opacity=.3), Line([m, -2.7, 0], [m, 1.4, 0], color=MEAS, stroke_width=5))

    def p_gain_10(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.el(XM, PM, PRED))], rt=.4)
        t.at("cuts a strip", FadeIn(self.cut()), FadeIn(T("radar: 4 m (all at 2σ)", 2.9, 2.2, 42, MEAS)))
        t.at("this piece of it sits higher", FadeIn(self.el(XP, PP, EST, fill=.3)))
        t.at("further to the right", FadeIn(arrow2(self.at2(XM), self.at2(XP), WHITE, sw=7)))

    def p_gain_11(self, t):
        self.show([], rt=.2)
        t.at("You measure one thing", FadeIn(T("measure the place,", 0, 2.1, 50, MEAS)))
        t.at("learn about another", FadeIn(T("learn the speed", 0, 1.3, 50, EST)))
        g = Grid([["5.25", "1"], ["1", "1.25"]], size=96, color=GREY_A).move_to([1.2, -.9, 0])
        t.at("tied them together", FadeIn(g), FadeIn(tex(r"\mathbf P^- =", size=96, color=GREY_A).next_to(g, LEFT, buff=.3)))
        t.at("these corners of P", *[g.e[i][1 - i].animate.set_color(EST).scale(1.25) for i in (0, 1)])

    def p_gain_12(self, t):
        self.show([FadeIn(self.plane()), FadeIn(self.ell(self.at2(XM), self.KP, PM, PRED, 2, dashed=True)), FadeIn(self.el(XP, PP, EST, fill=.3))], rt=.4)
        t.at("two point three metres", FadeIn(T("place: ±2.3 m → ±0.9 m", 2.6, 2.2, 42, EST)))
        t.at("better than the radar", FadeIn(T("(radar alone: ±1 m)", 2.6, 1.5, 36, MEAS)))

    def p_gain_13(self, t):
        self.show([], rt=.2)
        t.at("want small errors", FadeIn(T("best = small errors", 0, 2.2, 48)))
        e = tex(r"\operatorname{trace}\,\mathbf P^+", "=", r"\sigma^2_{\text{place}} + \sigma^2_{\text{speed}}", size=84, color=EST).move_to([0, .6, 0])
        t.at("add up the variances", FadeIn(e[2]))
        t.at("called the trace", FadeIn(e[:2]))
        t.at("as small as possible", FadeIn(T("take the K that makes it smallest", 0, -1.2, 48, GREEN)))

    def p_gain_14(self, t):
        g, P = self.chart((-5.8, -2.3), 6.2, 4.4, (-1, 1), (0, 1.1), "gain", "trace")
        q = np.linspace(-.95, .95, 80)
        self.show([FadeIn(g)], rt=.3)
        t.at("a bowl", Create(self.curve(P, q, .15 + q * q, CLOUD, 7)), rt=1.2)
        t.at("it's flat", FadeIn(Dot(P(0, .15), radius=.16, color=EST)), FadeIn(Line(P(-.4, .15), P(.4, .15), color=EST, stroke_width=6)))
        t.at("derivation D three", FadeIn(T("your derivation: D3", 3.7, 1.3, 42, EST)))
        t.at("the sensor is perfect", FadeIn(T("perfect sensor: K = ?", 3.8, 0, 38, MEAS)))
        t.at("if it's useless", FadeIn(T("useless sensor: K = ?", 3.8, -.8, 38, MEAS)))

    def p_gain_15(self, t):
        self.show([], rt=.2)
        t.at("The new estimate is", FadeIn(tex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + \mathbf K\,(\mathbf z - \mathbf H\,\hat{\mathbf x}^-)", size=92, color=EST).move_to([0, 1.1, 0])))
        t.at("what you thought", FadeIn(T("what you thought", -3.8, -1.2, 46, PRED)))
        t.at("what you see", FadeIn(T("what you see", 3.3, -1.2, 46, MEAS)), FadeIn(DoubleArrow([-.9, -1.2, 0], [1.0, -1.2, 0], buff=0, color=GREEN, stroke_width=7)))

    # ============================================================ 6 - the train
    def p_train_1(self, t):
        self.show([FadeIn(self.rails()), FadeIn(self.coach(-2.6, -1.2))], rt=.5)
        t.at("the book by Vallado", FadeIn(T("Vallado, Example 10-6", 0, 1.6, 48)))

    def table3(self, rows, y=1.4, dy=1.15, size=46):
        """Rows of name, value, plus or minus."""
        g = VGroup()
        for k, (a, b, c) in enumerate(rows):
            g.add(VGroup(T(a, -4.4, y - dy * k, size, GREY_A), T(b, .2, y - dy * k, size), T(c, 4.3, y - dy * k, size, CLOUD)))
        return g

    def p_train_2(self, t):
        g = self.table3([("distance", "600 m", "± 15 m"), ("speed", "−45 m/s", "± 5 m/s"), ("braking", "1.5 m/s²", "± 1 m/s²")])
        self.show([], rt=.2)
        t.at("The distance to", *[FadeIn(r[0]) for r in g])
        t.at("six hundred metres", FadeIn(g[0][1:]))
        t.at("Forty five", FadeIn(g[1][1:]))
        t.at("one and a half", FadeIn(g[2][1:]))

    def track(self, y=-1.0, k=.02):
        """The track near 390 m. Returns the picture and the map distance -> screen."""
        def X(d):
            return np.array([(390 - d) * .085, y, 0])
        g = VGroup(arrow2([-6.5, y, 0], [6.5, y, 0], GREY_B, sw=5))
        for d in (440, 420, 400, 380, 360, 340):
            g.add(Line(X(d) + .12 * DOWN, X(d) + .12 * UP, color=GREY_B, stroke_width=5), txt(f"{d} m", 30, GREY_B).move_to(X(d) + .42 * DOWN))
        return g, X

    def bar1(self, X, d, s, c, y):
        o = X(d) + y * UP
        w = X(d - s)[0] - X(d)[0]
        return VGroup(Line(o + w * LEFT, o + w * RIGHT, color=c, stroke_width=14, stroke_opacity=.6), Dot(o, radius=.15, color=c))

    def p_train_3(self, t):
        g, X = self.track()
        self.show([FadeIn(g)], rt=.4)
        t.at("three hundred and ninety four", FadeIn(self.bar1(X, 394, 32, PRED, .8)[1]), FadeIn(T("prediction: 394 m", 0, 1.4, 46, PRED)))
        t.at("It has doubled", FadeIn(self.bar1(X, 394, 32, PRED, .8)), FadeIn(T("± 15 m → ± 32 m", 0, .6, 46, PRED)))

    def p_train_4(self, t):
        g, X = self.track()
        self.show([FadeIn(g), FadeIn(self.bar1(X, 394, 32, PRED, 1.0)), FadeIn(T("prediction: 394 ± 32 m", -2.6, 1.3, 42, PRED))], rt=.4)
        t.at("Three hundred and eighty five", FadeIn(self.bar1(X, 385, 5, MEAS, .45)), FadeIn(T("radar: 385 ± 5 m", 3.9, 1.3, 42, MEAS)))
        t.at("nine metres closer", FadeIn(T("surprise: −9 m", 0, 2.3, 46, RED)))

    def p_train_5(self, t):
        self.show([FadeIn(self.rails()), FadeIn(self.coach(-1.0, -1.2))], rt=.4)
        t.at("about the speed", FadeIn(T("9 m closer than we thought", 0, 1.9, 46, RED)))
        t.at("faster than we believed", FadeIn(T("faster or slower?", 0, .9, 50)))

    def p_train_6(self, t):
        g, X = self.track()
        self.show([FadeIn(g), FadeIn(self.bar1(X, 394, 32, PRED, 1.3)), FadeIn(self.bar1(X, 385, 5, MEAS, .85))], rt=.4)
        t.at("thirty seven and a half", FadeIn(T("speed: 37.5 m/s", -3.8, 2.0, 46, PRED)))
        t.at("it's thirty nine", FadeIn(arrow2([-1.0, 2.0, 0], [.2, 2.0, 0], WHITE)), FadeIn(T("39.1 m/s", 1.8, 2.0, 46, EST)))
        t.at("down to four point nine", FadeIn(self.bar1(X, TRAIN[1][2][0], SG[1][0], EST, .4)), FadeIn(T("place: ± 4.9 m", 0, -2.4, 46, EST)))

    def saw(self):
        ts, ss = [0], [15.0]
        P = TRAIN[0][3]
        for k in range(1, 5):
            for s in np.linspace(0, 1, 13)[1:]:
                D = 5 * s
                F = np.array([[1, D, D * D / 2], [0, 1, D], [0, 0, 1]])
                ts.append(5 * (k - 1 + s))
                ss.append((F @ TRAIN[k - 1][3] @ F.T + s * Q3)[0, 0] ** .5)
            ts.append(5 * k)
            ss.append(SG[k][0])
        return ts, ss

    def p_train_7(self, t):
        g, P = self.chart((-5.6, -2.3), 11.4, 4.2, (0, 21), (0, 36), None, "sigma of the place (m)", 34)
        for x in (5, 10, 15, 20):
            g.add(txt(f"{x} s", 32, GREY_B).move_to(P(x, 0) + .35 * DOWN))
        for y in (10, 20, 30):
            g.add(txt(str(y), 32, GREY_B).move_to(P(0, y) + .42 * LEFT))
        ts, ss = self.saw()
        self.show([FadeIn(g)], rt=.4)
        for k in range(4):
            i = 13 * k
            a = self.curve(P, ts[i:i + 13], ss[i:i + 13], PRED, 7)
            b = self.curve(P, ts[i + 12:i + 14], ss[i + 12:i + 14], MEAS, 7)
            if k == 0:
                t.at("the uncertainty grows", Create(a), FadeIn(T("predict", 1.9, 1.9, 40, PRED)))
                t.at("it shrinks", Create(b), FadeIn(T("update", 4.4, 1.9, 40, MEAS)))
            elif k == 1:
                t.at("the teeth of a saw", Create(a), rt=.5)
                t.do(Create(b), rt=.3)
            else:
                t.do(Create(a), rt=.5)
                t.do(Create(b), rt=.3)

    def p_train_8(self, t):
        g, P = self.chart((-5.6, -2.3), 6.6, 4.2, (-.5, 4.6), (0, 6.4), None, "sigma of the speed (m/s)", 34)
        for k in range(5):
            g.add(txt(f"{5 * k} s", 32, GREY_B).move_to(P(k, 0) + .35 * DOWN))
        self.show([FadeIn(g)], rt=.4)
        b = [Rectangle(width=.75, height=P(0, SG[k][1])[1] - P(0, 0)[1], stroke_width=0, fill_color=EST, fill_opacity=.8).move_to(P(k, 0), aligned_edge=DOWN) for k in range(5)]
        t.at("five metres per second", FadeIn(b[0]), FadeIn(T("5.0", *P(0, 5.3)[:2], 36, EST)))
        t.at("After four radar numbers", *[FadeIn(m) for m in b[1:]], FadeIn(T("1.3", *P(4, SG[4][1] + .35)[:2], 36, EST)))
        t.at("never measured it", FadeIn(T("never measured!", 3.9, 1.0, 44, GREEN)))
        t.at("for the brakes", FadeIn(T("braking: 1 → 0.2 m/s²", 3.9, -.4, 38)))

    def p_train_9(self, t):
        g, P = self.chart((-5.6, -2.5), 7.2, 4.6, (.4, 4.6), (-76, 76), None, "surprise (m)", 34)
        for k in range(1, 5):
            s = TRAIN[k][5] ** .5
            g.add(Rectangle(width=1.1, height=P(0, 2 * s)[1] - P(0, -2 * s)[1], stroke_width=0, fill_color=RED, fill_opacity=.22).move_to(P(k, 0)))
        self.show([FadeIn(g)], rt=.4)
        d = [Dot(P(k, TRAIN[k][4]), radius=.15, color=MEAS) for k in range(1, 5)]
        t.at("aren't small", *[FadeIn(d[k]) for k in (0, 1, 3)], FadeIn(d[2]))
        t.at("minus forty seven", FadeIn(Circle(.32, color=RED, stroke_width=6).move_to(d[2])), FadeIn(T("−47 m", 4.2, 1.0, 48, MEAS)))
        t.at("about twenty", FadeIn(T("expected: ± 20 m", 4.2, 0, 36, RED)))
        t.at("more than two sigmas", FadeIn(T("more than 2 sigmas", 4.2, -.8, 36)))

    def p_train_10(self, t):
        self.show([FadeIn(self.rails(platform=0)), FadeIn(c := self.coach(-1.2, -1.2))], rt=.4)
        t.at("at the platform", c.animate.shift(1.2 * RIGHT), rt=.7)
        t.at("fifteen metres per second", FadeIn(T("still 15 m/s", -3.0, 1.6, 50, RED)))
        t.at("fifty kilometres per hour", FadeIn(T("= 54 km/h", 2.4, 1.6, 50, RED)))
        t.at("didn't stop", c.animate.shift(5.4 * RIGHT), rt=1.6)

    def p_train_11(self, t):
        self.show([], rt=.2)
        t.at("all the values of P", FadeIn(VGroup(*[tex(rf"\mathbf P^+_{k}", size=88, color=EST).move_to([-4.5 + 3 * (k - 1), .9, 0]) for k in range(1, 5)])))
        t.at("before the train has even left", FadeIn(T("before departure?", 0, -.9, 52, RED)))

    def p_train_12(self, t):
        self.show([], rt=.2)
        t.at("the equations for P", FadeIn(T("the equations for P", 0, 2.2, 46, EST)))
        g = self.four(True).scale(.85).move_to([-1.6, .4, 0])
        t.at("There's F and Q", FadeIn(g))
        z = tex(r"\mathbf z", size=120, color=GREY_B).move_to([5.0, .4, 0])
        t.at("But z isn't there", FadeIn(z), FadeIn(strike(z)))
        t.at("before the flight too", FadeIn(T("P and K: computed before the flight", 0, -1.6, 46, GREEN)))

    def p_train_13(self, t):
        self.show([], rt=.2)
        t.at("P doesn't see", FadeIn(T("P doesn't see that something went wrong.", 0, 1.2, 46, RED)))
        t.at("if your four letters were true", FadeIn(tex(r"\mathbf F,\ \mathbf Q,\ \mathbf H,\ \mathbf R\ \ \text{true?}", size=90).move_to([0, -.6, 0])))

    # ============================================================ 7 - when P goes bad
    def p_break_1(self, t):
        self.show([], rt=.2)
        t.at("a very short formula", FadeIn(T("the short formula", 0, 2.0, 48, GREY_A)))
        t.at("The unit matrix", FadeIn(tex(r"\mathbf P^+ = (\mathbf I - \mathbf K\mathbf H)\,\mathbf P^-", size=110).move_to([0, .3, 0])))

    def p_break_2(self, t):
        self.show([FadeIn(tex(r"\mathbf P^+ = (\mathbf I - \mathbf K\mathbf H)\,\mathbf P^-", size=110).move_to([0, 1.0, 0]))], rt=.4)
        t.at("some small print", FadeIn(T("* only for the best gain", 0, -.7, 34, RED)))
        t.at("exactly the best one", FadeIn(T("exactly the best one", 0, -1.7, 50, RED)))

    def p_break_3(self, t):
        self.show([], rt=.2)
        t.at("take K from a table", FadeIn(self.card(["K from a table"], np.array([-3.3, 1.0, 0]), w=5.4, size=42)))
        t.at("an approximation", FadeIn(self.card(["P is only approximate"], np.array([3.3, 1.0, 0]), w=5.4, size=42)))
        t.at("isn't quite the best", FadeIn(T("K is not quite the best", 0, -.8, 48, RED)))
        t.at("how good is it", FadeIn(tex(r"\mathbf P^+ = \;?", size=90).move_to([0, -2.0, 0])))

    def p_break_4(self, t):
        self.show([], rt=.2)
        t.at("a gain that somebody just made up", FadeIn(T("a made-up gain", 0, 2.2, 46, RED)))
        t.at("gives you this matrix", FadeIn(self.shortm()))
        t.at("Look at the corners", FadeIn(T("What's wrong?", 0, -1.8, 50, RED)))

    def shortm(self):
        g = Grid([["2.62", "0.50"], ["-1.62", "0.75"]], size=88, dx=2.3).move_to([3.0, .3, 0])
        return VGroup(tex(r"(\mathbf I - \mathbf K\mathbf H)\,\mathbf P^- =", size=88).next_to(g, LEFT, buff=.3), g)

    def p_break_5(self, t):
        m = self.shortm()
        self.show([FadeIn(m)], rt=.4)
        t.at("The two corners", *[FadeIn(SurroundingRectangle(m[1].e[i][1 - i], color=RED, buff=.12)) for i in (0, 1)])
        t.at("they have to be the same", FadeIn(T("they must be the same", 0, -1.5, 46)))
        t.at("the shape of any cloud", FadeIn(T("no cloud looks like this", 0, -2.4, 46, RED)))

    def p_break_6(self, t):
        self.show([], rt=.2)
        t.at("true for any gain", FadeIn(T("true for any gain", 0, 2.0, 46, GREEN)))
        t.at("the Joseph form", FadeIn(self.card([T("the Joseph form", 0, 0, 56, EST), tex(r"\mathbf P^+ = \;?", size=80)], np.array([0, .1, 0]), w=6.5)))
        t.at("derivation D four", FadeIn(T("your derivation: D4", 0, -2.2, 46, EST)))

    def p_break_7(self, t):
        o, k = (-1.8, -.35), .95
        self.show([FadeIn(self.cross_axes(o, (4.2, 2.6), ("place", "speed")))], rt=.4)
        t.at("four hundred boats", FadeIn(self.cloud(o, k, EB[abs(EB[:, 1]) < 2.55])), FadeIn(T("400 boats,", 4.6, 1.6, 40, CLOUD)), FadeIn(T("real errors", 4.6, 1.0, 40, CLOUD)))
        t.at("the ellipse of the Joseph", Create(self.ell(o, k, TRUEB, EST, 2, sw=8)), FadeIn(T("Joseph form", 4.6, -1.5, 40, EST)))
        t.at("It fits", FadeIn(T("it fits", 4.6, -2.2, 46, GREEN)))

    def p_break_8(self, t):
        self.show([], rt=.2)
        t.at("with the best gain", FadeIn(T("best gain:", 0, 1.9, 50)))
        t.at("both are the same", FadeIn(T("short formula", -3.4, .3, 48)), FadeIn(tex("=", size=110).move_to([0, .3, 0])), FadeIn(T("Joseph form", 3.4, .3, 48, EST)), FadeIn(T("on paper", 0, -1.3, 44, GREY_A)))

    def p_break_9(self, t):
        self.show([], rt=.2)
        t.at("about seven digits", FadeIn(self.mono("0.1234567", 0, 2.0, 60)), FadeIn(T("about 7 digits", 0, 1.2, 40, GREY_A)))
        t.at("a hundred metres", FadeIn(T("we: ± 100 m", -3.3, -.6, 50, PRED)))
        t.at("one centimetre", FadeIn(T("sensor: ± 1 cm", 3.3, -.6, 50, MEAS)))

    def p_break_10(self, t):
        self.show([], rt=.2)
        t.at("should be one centimetre", FadeIn(T("place, should be:  ± 1 cm", 0, 2.1, 48, GREEN)))
        t.at("gives us zero", FadeIn(T("short formula:  ± 0", 0, 1.2, 48, RED)))
        m = self.mat2([["0", "0"], [r"0.0000076", "0.19"]], (0, -.7), size=84, pre=r"\mathbf P^+ = ")
        t.at("one of the corners", FadeIn(m))
        t.at("a bit negative", FadeIn(T("negative in one direction!", 0, -2.3, 44, RED)))

    def p_break_11(self, t):
        self.show([], rt=.2)
        t.at("Two almost equal numbers", FadeIn(a := self.mono("10000.00", 0, 1.7, 64)), FadeIn(self.mono("− 10000.00", 0, .8, 64).align_to(a, RIGHT)), FadeIn(Line([-2.6, .3, 0], [2.0, .3, 0], color=WHITE, stroke_width=5)))
        t.at("the digits were gone", FadeIn(self.mono("0", 0, -.2, 64, RED).align_to(a, RIGHT)))
        t.at("Cholesky factor", FadeIn(self.mono("cholesky(P)  → error", 0, -1.7, 48, RED)))

    def p_break_12(self, t):
        self.show([], rt=.2)
        t.at("gives us one centimetre", FadeIn(T("Joseph form:  ± 1 cm", 0, 1.9, 52, GREEN)))
        t.at("a few more multiplications", FadeIn(T("costs a few more multiplications", 0, .8, 44, GREY_A)))
        t.at("can't be negative", FadeIn(T("adds only things that can't be negative", 0, -.2, 44)))
        t.at("not impossible", FadeIn(T("harder to break, but not impossible", 0, -1.4, 44, MEAS)))

    def p_break_13(self, t):
        self.show([], rt=.2)
        t.at("a square root of it", FadeIn(tex(r"\mathbf P = \mathbf W\,\mathbf W^T", size=110, color=EST).move_to([0, 1.2, 0])), FadeIn(T("store the square root W, not P", 0, .1, 42)))
        t.at("James Potter", FadeIn(T("Potter's filter: Apollo", 0, -1.2, 46, MEAS)))
        t.at("the Orion capsule", FadeIn(T("the same idea today: Orion", 0, -2.1, 46, GREEN)))

    def p_break_14(self, t):
        self.show([], rt=.2)
        t.at("The estimate can look fine", FadeIn(tex(r"\hat{\mathbf x}\ \text{looks fine}", size=80, color=GREEN).move_to([-3.2, 1.4, 0])))
        t.at("P is already nonsense", FadeIn(tex(r"\mathbf P\ \text{is nonsense}", size=80, color=RED).move_to([3.2, 1.4, 0])))
        t.at("the next gain is bad", FadeIn(arrow2([3.2, .8, 0], [3.2, 0, 0], RED)), FadeIn(tex(r"\text{bad}\ \mathbf K", size=80, color=RED).move_to([3.2, -.6, 0])))
        t.at("use the Joseph form", FadeIn(T("In your filter: the Joseph form", 0, -2.1, 48, EST)))

    # ============================================================ 8 - the same as least squares
    def pts(self, P, n=8, color=MEAS):
        return VGroup(*[Dot(P(k + 1, YM[k]), radius=.12, color=color) for k in range(n)])

    def ln(self, P, k, color=EST, sw=7, x1=None):
        """The line that the filter believes after point k (counted from 1)."""
        h, b = MAR[k - 1]
        x1 = k if x1 is None else x1
        return Line(P(0, h - b * k), P(x1, h + b * (x1 - k)), color=color, stroke_width=sw)

    def p_same_1(self, t):
        self.show([], rt=.2)
        t.at("you lose nothing", FadeIn(T("“You lose nothing.”", 0, 1.2, 60)))
        t.at("let's test it", FadeIn(T("Really?", 0, -.5, 60, RED)))

    def p_same_2(self, t):
        g, P = self.table()
        self.show([FadeIn(g)], rt=.4)
        t.at("One, one, two", LaggedStart(*[FadeIn(d) for d in self.pts(P)], lag_ratio=.4), rt=2.6)
        t.at("we got a line", Create(self.ln(P, 8, WHITE)), FadeIn(T("least squares", 4.3, 1.4, 42)))
        t.at("two thirds", FadeIn(tex(r"b = \tfrac{2}{3}", size=80).move_to([4.3, .2, 0])))

    def p_same_3(self, t):
        self.show([], rt=.2)
        t.at("the height of the marble", FadeIn(tex(r"\mathbf x = \begin{bmatrix}\text{height}\\ \text{slope}\end{bmatrix}", size=76, color=EST).move_to([-3.6, .7, 0])))
        t.at("adds the slope", FadeIn(self.m2(F2, 1.6, .7, r"\mathbf F", PRED, size=76)))
        t.at("Q is zero", FadeIn(tex(r"\mathbf Q = 0", size=76, color=WIND).move_to([5.0, .7, 0])))

    def said(self, k, y=.6, c=EST):
        return VGroup(T(f"after point {k}", 4.3, y + .9, 38, GREY_A), T(f"slope {MAR[k - 1, 1]:.2f}", 4.3, y, 50, c))

    def p_same_4(self, t):
        g, P = self.table()
        self.show([FadeIn(g)], rt=.4)
        t.at("a huge P", FadeIn(q := T("P: huge", 4.3, 1.5, 44, CLOUD)))
        t.at("After the first point", FadeIn(self.pts(P, 1)), FadeOut(q), FadeIn(w := T("slope: no idea", 4.3, .6, 42, GREY_A)))
        t.at("After the second", FadeIn(self.pts(P, 2)[1]), Create(self.ln(P, 2, x1=8.8)), FadeOut(w), FadeIn(self.said(2)))

    def p_same_5(self, t):
        g, P = self.table()
        old = self.ln(P, 2, GREY_C, 4, 8.8)
        self.show([FadeIn(g), FadeIn(self.pts(P, 2)), FadeIn(old)], rt=.4)
        prev, lab = old, None
        for k, cue in ((3, "the slope jumps up"), (4, "Zero point seven"), (5, "Zero point six")):
            new, s = self.ln(P, k, x1=8.8), self.said(k)
            t.at(cue, FadeIn(self.pts(P, k)[k - 1]), *([prev.animate.set_stroke(GREY_C, 4)] if k > 3 else []), FadeIn(new), *([FadeOut(lab)] if lab else []), FadeIn(s))
            prev, lab = new, s

    def p_same_6(self, t):
        g, P = self.table()
        self.show([FadeIn(g), FadeIn(self.pts(P, 7)), FadeIn(self.ln(P, 7, x1=8.8)), FadeIn(s := self.said(7))], rt=.4)
        t.at("the last one", FadeIn(self.pts(P, 8)[7]), Flash(P(8, 6), color=MEAS))
        t.at("close to two thirds", FadeOut(s), FadeIn(T("2/3 ?", 4.3, .6, 60, RED)))

    def p_same_7(self, t):
        g, P = self.table()
        self.show([FadeIn(g), FadeIn(self.pts(P, 8)), FadeIn(self.ln(P, 8, WHITE, 14, 8.8))], rt=.4)
        t.at("It's two thirds", Create(self.ln(P, 8, EST, 6, 8.8)), FadeIn(T("slope 0.667", 4.4, 1.6, 46, EST)))
        t.at("the height is", FadeIn(Circle(.25, color=EST, stroke_width=6).move_to(P(8, MAR[7, 0]))), FadeIn(T("height 5.33", 4.4, .8, 46, EST)))
        t.at("It is the answer", FadeIn(T("= least squares", 4.4, -.5, 44)))

    def p_same_8(self, t):
        g, P = self.table()
        self.show([FadeIn(g), FadeIn(self.pts(P, 8, GREY_B))], rt=.4)
        t.at("one line for the whole time", Create(self.ln(P, 8, WHITE)), FadeIn(T("least squares", 4.4, 1.6, 42)))
        t.at("an answer for each moment", LaggedStart(*[FadeIn(Dot(P(k + 1, MAR[k, 0]), radius=.13, color=EST)) for k in range(8)], lag_ratio=.3), FadeIn(T("the filter,", 4.4, .3, 42, EST)), FadeIn(T("at each moment", 4.4, -.3, 42, EST)), rt=2)

    def p_same_9(self, t):
        self.show([FadeIn(arrow2([-5.8, .6, 0], [5.8, .6, 0], EST, sw=8)), FadeIn(T("filter", -4.4, 1.3, 46, EST))], rt=.5)
        t.at("go back once more", FadeIn(arrow2([5.8, -.6, 0], [-5.8, -.6, 0], PRED, sw=8)))
        t.at("called smoothing", FadeIn(T("smoothing", 4.0, -1.3, 46, PRED)))
        t.at("lecture four", FadeIn(T("lecture 4", 0, -2.3, 40, GREY_A)))

    def p_same_10(self, t):
        self.show([], rt=.2)
        t.at("has to pass this test", FadeIn(T("your filter", -3.3, 1.2, 52, EST)), FadeIn(T("least squares", 3.3, 1.2, 52)), FadeIn(tex(r"\overset{?}{=}", size=120).move_to([0, 1.3, 0])))
        t.at("seven or eight digits", FadeIn(T("the same 7 or 8 digits", 0, -.5, 46, GREEN)))
        t.at("one index wrong", FadeIn(T("one wrong index, and it fails", 0, -1.6, 44, RED)))

    # ============================================================ 9 - listen to the surprises
    def innov(self, A, o=(-6.0, -2.2), w=11.8, h=4.3, m=14, name="surprise (m)"):
        g, P = self.chart(o, w, h, (0, 61), (-m, m), None, name, 34)
        k = np.arange(1, len(A) + 1)
        b = Polygon(*[P(i, 2 * s) for i, s in zip(k, A[:, 1])], *[P(i, -2 * s) for i, s in zip(k[::-1], A[::-1, 1])], stroke_width=0, fill_color=RED, fill_opacity=.22)
        return g, P, b, VGroup(*[Dot(P(i, v), radius=.09, color=MEAS) for i, v in zip(k, A[:, 0])])

    def p_white_1(self, t):
        b, a = self.flow((("measurements",), ("filter",), ("$\\hat{\\mathbf x},\\ \\mathbf P",)), y=.9, colors=[MEAS, WHITE, EST], w=3.5, size=34)
        self.show([FadeIn(b), FadeIn(a)], rt=.5)
        t.at("it's healthy", FadeIn(T("healthy?", 0, -.9, 54, RED)))
        t.at("nobody tells you the truth", FadeIn(T("no truth on board", 0, -2.0, 44, GREY_A)))

    def p_white_2(self, t):
        g, P, b, d = self.innov(GOOD)
        self.show([FadeIn(g)], rt=.4)
        t.at("draw all these surprises", LaggedStart(*[FadeIn(q) for q in d], lag_ratio=.08), rt=3)
        t.at("around them", FadeIn(b), FadeIn(tex(r"\pm 2\sqrt{\mathbf S}", size=56, color=RED).move_to([4.6, 2.35, 0])))

    def p_white_3(self, t):
        g, P, b, d = self.innov(GOOD)
        self.show([FadeIn(g), FadeIn(b), FadeIn(d)], rt=.4)
        t.at("inside this band", FadeIn(T("about 95 of 100 inside", 3.0, 2.35, 40, RED)))
        t.at("There's no pattern", FadeIn(T("no pattern: white", 0, -2.6, 42, GREEN)))

    def p_white_4(self, t):
        g, P = self.chart((-6.0, -1.9), 11.8, 3.4, (0, 21), (-4, 4), None, "surprise", 34)
        v = [2, 3.1, 2.6, 2.2, 1.4, -1.6, -2.4, -3.0, -2.2, -1.3, 1.5, 2.8, 3.0, 2.3, 1.2]
        d = [Dot(P(k + 1, x), radius=.14, color=MEAS) for k, x in enumerate(v)]
        self.show([FadeIn(g)], rt=.4)
        t.at("five positive surprises", *[FadeIn(q) for q in d[:5]])
        t.at("five negative ones", *[FadeIn(q) for q in d[5:10]])
        t.at("five positive ones again", *[FadeIn(q) for q in d[10:]])
        t.at("What would you do", FadeIn(T("and now?", P(18, 0)[0], .9, 48, RED)))

    def p_white_5(self, t):
        self.show([], rt=.2)
        t.at("I can guess the next one", FadeIn(T("If you can guess the next surprise,", 0, 1.9, 48)))
        t.at("the filter could have done", FadeIn(T("the filter could have done it too.", 0, 1.1, 48)))
        t.at("only the really new part", FadeIn(T("only the new part is left", 0, -.5, 48, GREEN)))
        t.at("called innovation", FadeIn(T("= innovation", 0, -1.5, 56, RED)))

    def p_white_6(self, t):
        g, P = self.chart((-6.0, .2), 11.6, 2.1, (0, 61), (0, float(SICK[:, 2:].max()) + 8), None, "place", 32)
        k = np.arange(1, 61)
        g2, P2, b, d = self.innov(SICK, (-6.0, -2.9), 11.6, 2.4, float(abs(SICK[:, 0]).max()) + 2, "surprise")
        self.show([FadeIn(g)], rt=.4)
        t.at("in long waves", Create(self.curve(P, k, SICK[:, 2], TRUTH, 6)), FadeIn(T("the boat", .4, 2.55, 36, TRUTH)))
        t.at("The estimate still looks", Create(self.curve(P, k, SICK[:, 3], EST, 4)), FadeIn(T("the estimate", 3.6, 2.55, 36, EST)))
        t.at("look at the surprises", FadeIn(g2), FadeIn(b), FadeIn(d))

    def p_white_7(self, t):
        self.show([], rt=.2)
        t.at("You need the surprises", FadeIn(T("no truth needed,", 0, 1.6, 50)), FadeIn(T("only the surprises, and patience", 0, .8, 50, MEAS)))
        t.at("lecture four", FadeIn(T("lecture 4: a test with limits", 0, -1.0, 46, EST)))

    def p_white_8(self, t):
        self.show([FadeIn(arrow2([-6, -.6, 0], [6, -.6, 0], GREY_B, sw=5)), FadeIn(VGroup(*[VGroup(Line([x, -.8, 0], [x, -.4, 0], color=GREY_A, stroke_width=6), txt(f"{k} s", 36, GREY_A).move_to([x, -1.2, 0])) for k, x in enumerate((-4.5, -1.5, 1.5, 4.5))]))], rt=.4)
        t.at("Which measurement", FadeIn(d := Dot([-1.5, 1.2, 0], radius=.18, color=MEAS)), FadeIn(T("measured at 1 s", -1.5, 1.8, 40, MEAS)))
        t.at("may come late", FadeIn(q := Dot([4.5, .1, 0], radius=.18, color=RED)), FadeIn(CurvedArrow(np.array([-1.2, 1.2, 0]), np.array([4.4, .4, 0]), angle=-.7, color=RED, stroke_width=6)), FadeIn(T("arrives at 3 s", 4.6, 1.6, 40, RED)))
        t.at("the wrong second", FadeIn(T("Which second does it belong to?", 0, -2.3, 44)))

    def p_white_9(self, t):
        self.show([], rt=.2)
        g = VGroup(self.card(["k = 0", "the start"], np.array([-4.7, .5, 0]), w=2.8, size=38, color=EST))
        t.at("The number zero", FadeIn(g))
        c = [VGroup(self.card([f"k = {k}", T("predict", 0, 0, 38, PRED), T("update", 0, 0, 38, MEAS)], np.array([x, .5, 0]), w=2.8, size=38)) for k, x in ((1, -1.1), (2, 2.4))]
        t.at("for each step", FadeIn(c[0]), FadeIn(c[1]), FadeIn(arrow2([-3.2, .5, 0], [-2.6, .5, 0], WHITE)), FadeIn(arrow2([.4, .5, 0], [.95, .5, 0], WHITE)), FadeIn(T("…", 4.9, .5, 60)))
        t.at("Read it before", FadeIn(T("the indexing rule: read it first", 0, -1.8, 46)))

    def p_white_10(self, t):
        g, P, b, d = self.innov(GOOD, (-6.0, -2.0), 11.8, 3.0)
        self.show([FadeIn(b), FadeIn(d)], rt=.4)
        t.at("sound like noise", FadeIn(T("noise: good", -3.0, 2.0, 50, GREEN)))
        t.at("hear a melody", FadeIn(T("a melody: look for the mistake", 2.2, -2.5, 42, RED)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([], rt=.2)
        t.at("The past fits", FadeIn(tex(r"\hat{\mathbf x},\ \mathbf P", size=130, color=EST).move_to([0, 1.0, 0])))
        t.at("just one more measurement", FadeIn(T("the old estimate = one more measurement", 0, -.9, 46)))

    def p_recap_2(self, t):
        self.show([], rt=.2)
        t.at("First beat, predict", FadeIn(T("predict", 0, 2.3, 54, PRED)))
        t.at("The estimate goes", FadeIn(tex(r"\hat{\mathbf x}^- = \mathbf F\,\hat{\mathbf x}^+", size=74).move_to([-3.9, .9, 0])))
        t.at("P goes through F", FadeIn(tex(r"\mathbf P^- = \mathbf F\,\mathbf P^+\mathbf F^T + \mathbf Q", size=74).move_to([2.7, .9, 0])))
        o, q = (-.6, -1.4), (.6, -1.4)
        t.at("The cloud leans over", FadeIn(self.ell(o, .6, P0, GREY_B, 2, dashed=True)), FadeIn(self.ell(q, .6, PM, PRED, 2, fill=.2)))

    def p_recap_3(self, t):
        self.show([], rt=.2)
        t.at("Second beat, update", FadeIn(T("update", 0, 2.3, 54, MEAS)))
        t.at("A part of this surprise", FadeIn(tex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + \mathbf K\,(\mathbf z - \mathbf H\,\hat{\mathbf x}^-)", size=84).move_to([0, .9, 0])))
        o = np.array([-.8, -1.4])
        t.at("The cloud shrinks", FadeIn(self.ell(o, .6, PM, PRED, 2, dashed=True)), FadeIn(self.ell(o + .6 * (XP - XM), .6, PP, EST, 2, fill=.35)))

    def p_recap_4(self, t):
        self.show([], rt=.2)
        t.at("the Joseph form", FadeIn(T("P stays a covariance: Joseph form", 0, .9, 48, EST)))
        t.at("listen to the surprises", FadeIn(T("the surprises: noise, no melody", 0, -.5, 48, MEAS)))

    def p_recap_5(self, t):
        self.show([], rt=.2)
        self.rows(t, [("the filter in four functions", "your filter: 4 functions", EST), ("derivation D three", "D3: the best gain", WHITE), ("In D four", "D4: the true variance for any gain", WHITE), ("run your own filter", "your own filter, with wind and without", MEAS)], y=1.9, dy=1.1, size=46)
        t.at("Play with it", FadeIn(self.mono("gnclab check m05.L2", 0, -2.5, 40, GREEN)))

    def p_recap_6(self, t):
        self.show([], rt=.2)
        t.at("F and Q fell", FadeIn(tex(r"\mathbf F,\ \mathbf Q", size=130).move_to([0, 1.3, 0])))
        t.at("where do they come from", FadeIn(T("Where do they come from?", 0, -.4, 50, RED)))
        t.at("ten times per second", FadeIn(T("10 times per second: the same Q?", 0, -1.5, 46)))

    def p_recap_7(self, t):
        g, P = self.chart((-6.0, -1.6), 5.4, 3.2, (0, 10), (0, 10))
        x = np.linspace(0, 9.5, 80)
        y = 1.5 + .75 * x + 1.1 * np.sin(.8 * x)
        self.show([FadeIn(g)], rt=.4)
        t.at("Physics doesn't come in steps", Create(self.curve(P, x, y, EST, 7)))
        t.at("differential equations", FadeIn(tex(r"\dot{\mathbf x} = \dots", size=90, color=EST).move_to([3.4, 1.4, 0])))
        t.at("a clean F", FadeIn(arrow2([3.4, .6, 0], [3.4, -.3, 0], WHITE)), FadeIn(tex(r"\mathbf F,\ \mathbf Q", size=100).move_to([3.4, -1.1, 0])))
        t.at("lecture three", FadeIn(T("lecture 3", 3.4, -2.3, 46, MEAS)))
