"""m09.L3 - The cheapest landing: the pictures.

The words are in L3_convex_descent.script.md. Each method ``p_<chapter>_<n>`` draws one passage of it
(see gnclab/lecture_kit.py). Every number on screen is computed here and asserted.

Examiner rule: the Taylor polynomials (D5) and the reference mass (D6) are neither shown nor in this file, the lecture says
only that there is a polynomial on the safe side. The two matrices of a step are left to the learner. No exercise of the
drills (bounds of sigma, mass after a step, height on the glide slope), no answer to the question why a short flight is
infeasible, and no comparison of the fuel with the law of lecture 2 (module project). The start isn't the one of the notebook.
The minimum-fuel problem (Malyuta Tutorial, Problem 104, two directions, no rotation) was solved with cvxpy/Clarabel outside
the repository, because that program contains D5 and D6. Only its output stands here, and it is checked: the motion, the mass,
the limits of the thrust and the cone.
Sources: L3_convex_descent.sources.md.
"""

from manim import *
import numpy as np
from scipy.linalg import expm

from gnclab.lecture_attitude import *
from gnclab.lecture_bodies import *
from gnclab.lecture_control import *
from gnclab.lecture_estimate import *
from gnclab.lecture_kit import *
from gnclab.lecture_landing import *
from gnclab.lecture_orbits import *

D = PI / 180
PUSH, GAM, SPEED, PULL, BEST, UPC, SIDE, BAD = MEAS, EST, "#7fc4ff", "#ff6b6b", GREEN, "#ff9e64", "#c792ea", "#ff6b6b"

# the lander: Malyuta Tutorial, Eq. (108), p. 47. The start is our own.
G = np.array([0.0, -3.71])
WET, DRY, RHO1, RHO2 = 1905.0, 1505.0, 4971.0, 13258.0
ALPHA = 1 / (225.0 * 9.807)
R0, V0, GS, N = np.array([2000.0, 1500.0]), np.array([40.0, -30.0]), np.tan(30 * D), 40
assert f"{WET * 3.71 / 1000:.0f}" == "7" and DRY * 3.71 > RHO1 and WET - DRY == 400
assert f"{ALPHA * RHO1:.2f}" == "2.25" and f"{ALPHA * RHO2:.1f}" == "6.0"

# ---- output of the solver: fuel for 44, 46 ... 92 s (None: infeasible), the solves of the golden-section search, and the best landing
_GRID_FUEL = [  # t_f = 44, 46, ..., 92 s: fuel (kg), None = infeasible
    None, None, 277.330239036, 254.55363375, 246.598491929, 243.567978049,
    242.811222393, 243.807151254, 245.687018135, 248.345597357, 251.479193611, 254.910795285,
    258.559542893, 262.380166598, 266.366394965, 270.48416115, 274.704680574, 279.015357372,
    283.41292773, 287.893903595, 292.433276511, 297.022657037, 301.656126523, 306.327868673,
    311.038630469,
]
_GOLD = {  # t_f (s, rounded to 1e-9): fuel (kg) of the golden-section solves on [54, 58] s
    54.94427191: 242.904870068,
    55.304951685: 242.775062683,
    55.4427191: 242.752057206,
    55.49534157: 242.749633453,
    55.527864045: 242.749623735,
    55.580486515: 242.752183461,
    55.66563146: 242.76080191,
    55.88854382: 242.791553516,
    56.472135955: 242.939967723,
}
_U = np.array([  # thrust acceleration u (m/s^2) at the 40 nodes of the solution at the golden-section t_f
    [
        -4.90358114656, -4.96308322032, -5.03067074894, -5.10893615926, -5.20172151133, -5.31495113771,
        -5.45821666231, -5.64796996607, -5.91417053638, -6.08020623429, -5.97725016331, -2.75826600183,
        -2.07003059694, -1.95798085044, -1.82897159103, -1.68215561158, -1.51737967597, -1.33540500776,
        -1.13805659216, -0.928239202894, -0.709778752583, -0.487094459443, -0.264761990089, -0.047064906316,
        0.162368871769, 0.360784429869, 0.546359864807, 0.718140062442, 1.65981008316, 2.72037039569,
        3.07869242443, 3.40652877036, 3.70633126125, 3.98066061048, 4.23202783206, 4.46002795147,
        4.57923937195, 4.60513393648, 4.63108905264, 4.65557466135,
    ], [
        4.93869607047, 4.92234811547, 4.89750694253, 4.86099241858, 4.80787498741, 4.73010557257,
        4.61362765432, 4.43163241784, 4.12662306646, 3.93844630116, 4.15125981341, 2.1410336528,
        1.80611241176, 1.93375748604, 2.06257182025, 2.18999477674, 2.31296645647, 2.42809030343,
        2.53191124623, 2.62127503388, 2.6937028202, 2.74769317151, 2.78287401894, 2.79996994495,
        2.8006067741, 2.78701838724, 2.76173374839, 2.72731005509, 5.09010840197, 7.04224416436,
        6.9323472846, 6.81770868824, 6.70122124506, 6.58508137809, 6.47091837809, 6.36185775081,
        6.32348069017, 6.35200894656, 6.38095438331, 6.41143557949,
    ]])
_SIG = np.array([  # sigma = Gamma / m (m/s^2)
    6.95958314627, 6.99011279609, 7.0209111692, 7.05198182223, 7.08332837123, 7.11495448849,
    7.14686388997, 7.17906028078, 7.21154696472, 7.24432525322, 7.27739375947, 3.49171137364,
    2.74719176415, 2.75192680612, 2.75668894717, 2.76147047736, 2.76626999249, 2.77108714552,
    2.77592189754, 2.78077433235, 2.78564459716, 2.79053288362, 2.79543942817, 2.80036453196,
    2.80530862133, 2.810272436, 2.81525778692, 2.82027286239, 5.35389209873, 7.54941055327,
    7.58523347386, 7.62138899114, 7.65788723742, 7.69473418865, 7.73193520917, 7.76949556137,
    7.80742057081, 7.84571554629, 7.88438588851, 7.92343714437,
])
_Z = np.array([  # z = ln m at the 41 nodes
    7.55223728756, 7.547860169, 7.5434638493, 7.53904815946, 7.53461292824,
    7.5301579821, 7.52568314522, 7.52118823943, 7.51667308423, 7.51213749706,
    7.5075812945, 7.50300429404, 7.50080823799, 7.49908043565, 7.49734965528,
    7.49561587984, 7.49387909713, 7.49213929584, 7.49039646488, 7.48865059318,
    7.48690166962, 7.48514968299, 7.48339462194, 7.481636475, 7.4798752305,
    7.47811087649, 7.47634340057, 7.47457278919, 7.47279902366, 7.46943177882,
    7.46468369774, 7.45991308641, 7.45511973565, 7.45030342989, 7.44546394984,
    7.4406010728, 7.43571457278, 7.43080422042, 7.42586978306, 7.4209110246,
    7.41592770548,
])



TS = np.arange(44.0, 92.01, 2.0)
assert _GRID_FUEL[0] is None and _GRID_FUEL[1] is None and None not in _GRID_FUEL[2:]
FT, FUEL = TS[2:], np.array(_GRID_FUEL[2:])
assert FT[FUEL.argmin()] == 56 and f"{FUEL.min():.0f}" == "243" and f"{FUEL[0]:.0f}" == "277"
assert (np.diff(FUEL[:5]) < 0).all() and (np.diff(FUEL[4:]) > 0).all()
SLOPE = (FUEL[-4] - FUEL[-9]) / 10
assert abs(SLOPE - ALPHA * RHO1) < .1


def golden(a, b, tol=.2):
    """Golden-section search over the stored solves: (the last bracket, all rounds)."""
    q = (np.sqrt(5) - 1) / 2
    f = lambda t: _GOLD[round(t, 9)]  # noqa: E731
    c, d = b - q * (b - a), a + q * (b - a)
    fc, fd, n, hist = f(c), f(d), 2, [(a, b, c, d)]
    while b - a > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - q * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + q * (b - a)
            fd = f(d)
        n += 1
        hist.append((a, b, c, d))
    return (a + b) / 2, n, hist


TB, SOLVES, ROUNDS = golden(54.0, 58.0)
assert f"{TB:.1f}" == "55.5" and SOLVES == 9
DT = TB / N
_E = np.zeros((6, 6))
_E[0, 2] = _E[1, 3] = _E[2, 4] = _E[3, 5] = 1


def flown(sub=1):
    """The way under the held pushes (steps of DT/sub), from a matrix exponential."""
    E = expm(_E * DT / sub)
    x = [np.r_[R0, V0]]
    for k in range(N * sub):
        x.append(E[:4, :4] @ x[-1] + E[:4, 4:] @ (_U[:, k // sub] + G))
    return np.array(x)


X = flown()
FINE = flown(20)
assert np.abs(X[-1]).max() < 1e-3 and np.abs(FINE[::20] - X).max() < 1e-6
assert np.allclose(_Z[1:], _Z[:-1] - ALPHA * DT * _SIG, atol=1e-9) and abs(_Z[0] - np.log(WET)) < 1e-9 and _Z[-1] > np.log(DRY)
THRUST, GAMMA = np.linalg.norm(_U, axis=0) * np.exp(_Z[:N]), _SIG * np.exp(_Z[:N])
assert np.abs(THRUST - GAMMA).max() < .01                                                  # nothing is wasted
assert THRUST.min() > RHO1 - 1 and THRUST.max() < RHO2 + 1
FULL, WEAK = THRUST > .995 * RHO2, THRUST < RHO1 + 1
assert FULL[:11].all() and WEAK[12:28].all() and FULL[29:].all() and (FULL | WEAK).sum() == N - 2
assert f"{11 * DT:.0f}" == "15" and 28 * DT - 12 * DT > 20
MARGIN = X[:, 1] - GS * np.abs(X[:, 0])
assert MARGIN.min() > -1e-3 and list(np.nonzero(MARGIN < .05)[0]) == [9, 10, 35, 36, 37, 38, 39, 40] and f"{TB - 35 * DT:.0f}" == "7"
assert f"{9 * DT:.0f}" == "12" and f"{(FINE[:, 1] - GS * np.abs(FINE[:, 0])).min():.1f}" == "-0.9"
assert f"{WET - np.exp(_Z[-1]):.0f}" == "243"


def old_law(T, n=2000):
    """Thrust of the least-effort plan of lecture 2 for the same start (least squares, the mass goes along)."""
    dt = T / n
    tm = (np.arange(n) + .5) * dt
    M = np.vstack([np.full(n, dt), dt * (T - tm)])
    A = M.T @ np.linalg.solve(M @ M.T, np.vstack([-(V0 + G * T), -(R0 + V0 * T + .5 * G * T ** 2)]))
    m, out = WET, []
    for a in np.linalg.norm(A, axis=1):
        out.append(m * a)
        m -= ALPHA * out[-1] * dt
    return tm, np.array(out)


OT, OLD = old_law(TB)
assert f"{OLD[0] / 1000:.0f}" == "14" and OLD[0] > RHO2 and OLD.min() > RHO1

K0, O0 = .00235, np.array([-5.4, -2.0, 0])                         # the map: units per metre, the target


def W(p, o=O0, k=K0):
    return o + k * np.array([p[0], p[1], 0])


class Lecture(LandingPictures, ControlPictures, EstimatePictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "open.4": "what the old law doesn't know",
        "valley.5": "the allowed area must be convex, too",
        "trick.12": "a proof has conditions",
        "mass.5": "and the mass itself?",
        "mass.6": "a simple rule for z",
        "steps.8": "you need no solver of your own",
    }

    # ============================================================ shared pictures
    def way(self, Y, color=BEST, sw=7, o=O0, k=K0, a=1.0):
        n = max(2, int(a * (len(Y) - 1)) + 1)
        return ok(VMobject(color=color, stroke_width=sw).set_points_as_corners([W(p, o, k) for p in Y[:n:max(1, len(Y) // 160)]] + [W(Y[n - 1], o, k)]))

    def cone_(self, o=O0, k=K0, L=2250):
        """The wall of the glide slope on the right side of the target, with the forbidden part below it."""
        p, q = W((0, 0), o, k), W((L, GS * L), o, k)
        return ok(VGroup(Polygon(p, q, [q[0], p[1], 0], stroke_width=0, fill_color=BAD, fill_opacity=.18), DashedLine(p, q, color=BAD, stroke_width=6, dash_length=.16)))

    def world_(self, cone=True, start=True, o=O0, k=K0):
        g = VGroup(self.land_(o[1], o[0] - .9, o[0] + 2350 * k, False, "#b5653a"), self.goal_(o))
        if cone:
            g.add(self.cone_(o, k))
        if start:
            g.add(self.lm(W(R0, o, k), 0, .42))
        return ok(g)

    def flyer(self, o=O0, k=K0, size=.42):
        def f(a):
            i = min(N - 1, int(a * N))
            j = int(a * (len(FINE) - 1))
            return ok(VGroup(self.way(FINE[:, :2], BEST, 7, o, k, a), self.lm(W(FINE[j], o, k) + [0, .36, 0], np.degrees(np.arctan2(*_U[:, i])), size, 1.5 * THRUST[i] / RHO2)))
        return f

    def throttle(self, o=(-5.4, -2.0), w=7.0, h=3.9, old=False):
        """The thrust over the time with its two limits: (axes, P)."""
        g, P = self.graph((0, 58), (0, 16), (), xname="", yname="thrust (kN)", o=o, w=w, h=h)
        for v, s in ((RHO1 / 1000, "5"), (RHO2 / 1000, "13")):
            g.add(DashedLine(P(0, v), P(57, v), color=GREY_B, stroke_width=5), T(s, P(0, v)[0] - .4, P(0, v)[1], 34, GREY_A))
        for s in (0, 15, 30, 45):
            g.add(T(str(s), P(s, 0)[0], o[1] - .36, 32, GREY_B))
        g.add(T("time (s)", P(29, 0)[0], o[1] - .85, 32, GREY_B))
        return ok(g), P

    def steps_(self, P, color=PUSH, a=1.0):
        t = np.repeat(np.arange(N + 1) * DT, 2)[1:-1]
        y = np.repeat(THRUST / 1000, 2)
        n = max(2, int(a * len(t)))
        return ok(self.curve(P, t[:n], y[:n], color, 9))

    # ============================================================ opening
    def p_open_1(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False, color=GROUND)), FadeIn(self.rocket((3.4, 0), 0, .7))], rt=.3)
        t.at("just come down", FadeIn(ok(DashedLine([3.4, -1.25, 0], [3.4, -2.2, 0], color=GREY_B, stroke_width=6))))
        t.at("land somewhere else", FadeIn(self.goal_((-4.0, -2.2, 0), .24)))
        t.at("seven hundred and fifty", FadeIn(ok(arrow2([3.0, -1.7, 0], [-3.6, -1.7, 0], WHITE, sw=7, tip=.26))), FadeIn(T("750 m", -.3, -1.2, 52)))
        t.at("it needs a new way", FadeIn(ok(DashedVMobject(ArcBetweenPoints([3.0, .4, 0], [-4.0, -1.9, 0], angle=.9, color=EST, stroke_width=7), 28))), FadeIn(T("a new way, now", -3.2, 1.5, 48, EST)))

    def p_open_2(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False, color=GROUND)), FadeIn(self.rocket((-3.8, -1.0), 0, .95))], rt=.3)
        t.at("was called Xombie", FadeIn(T("Xombie", 2.6, 1.7, 64)))
        t.at("seven times in three years", FadeIn(T("7 flights in 3 years", 2.6, .7, 46, GREY_A)))
        t.at("one tenth of a second", FadeIn(T("one landing: 0.1 s", 2.6, -.8, 58, BEST)))

    def p_open_3(self, t):
        f = MathTex(r"\mathbf a", "=", "k_1", r"{\mathbf{ZEM}", r"\over", r"t_{go}^2}", "+", "k_2", r"{\mathbf{ZEV}", r"\over", r"t_{go}}", font_size=100).move_to([0, .8, 0])
        self.show([FadeIn(T("last lecture", 0, 2.4, 44, GREY_A))], rt=.1)
        t.at("a landing law", FadeIn(f))
        t.at("something new", FadeIn(T("why something new?", 0, -1.4, 56, EST)))

    def p_open_4(self, t):
        self.show([], rt=.1)
        self.rows(t, [("an engine has limits", "engine limits: not known", BAD), ("there may be a hill", "a hill: not known", BAD), ("it doesn't save fuel", "fuel: not saved", BAD)], 0, 1.3, 1.3, 56)

    def p_open_5(self, t):
        self.show([], rt=.1)
        t.at("everything that we want", FadeIn(self.card(["wanted", "forbidden"], (-4.2, .2, 0), 3.8, 50, EST)))
        t.at("to the computer", FadeIn(self.vec((-2.0, .2), 0, 1.1, WHITE)), FadeIn(self.block("computer", (.8, .2), GREY_B, 3.2, 1.6, 44)))
        t.at("the best landing", FadeIn(self.vec((2.6, .2), 0, .9, WHITE)), FadeIn(T("the best", 5.2, .2, 50, BEST)))

    def p_open_6(self, t):
        self.show([], rt=.1)
        self.rows(t, [("the rocket loses mass", "Module 8: the rocket gets lighter", SPEED), ("the push is thrust divided", "last lecture: push = thrust / mass", PUSH), ("the logarithm", "school: the logarithm", BEST)], 0, 1.3, 1.3, 50)

    def p_open_7(self, t):
        self.goals(t, ["What makes a landing problem hard", "The trick that makes it easy", "A flight as a list of numbers", "The cheapest landing"],
                   ["hard for a computer", "turns the hard one", "a list of numbers", "the cheapest landing looks"], "After this lecture", 46, .5)

    # ============================================================ 1 - engine
    def flame(self, at, k):
        a, b, c = pic(at), .42 * k, 1.5 * k
        g = VGroup()
        for s, col in ((1, "#3f8cff"), (.55, "#bfe0ff")):
            g.add(VMobject(stroke_width=0, fill_color=col, fill_opacity=.95).set_points_smoothly([a + [-b * s, 0, 0], a + [-b * s * .8, .5 * c * s, 0], a + [0, c * s, 0], a + [b * s * .8, .5 * c * s, 0], a + [b * s, 0, 0], a + [-b * s, 0, 0]]))
        return ok(g)

    def stove(self, x, k):
        g = VGroup(RoundedRectangle(width=3.0, height=.5, corner_radius=.12, color=GREY_B, fill_color=GREY_D, fill_opacity=1, stroke_width=4).move_to([x, -1.6, 0]))
        for d in (-.95, -.32, .32, .95):
            if k > .05:
                g.add(self.flame((x + d, -1.33), k))
        return ok(g)

    def p_engine_1(self, t):
        g = self.stove(-3.2, .7)
        self.show([FadeIn(g)], rt=.3)
        t.at("only to a maximum", self.go(g, lambda a: self.stove(-3.2, .7 + .6 * a)), FadeIn(T("a maximum", 2.8, 1.4, 54, PUSH)), rt=1)
        t.at("you can turn it down", self.go(g, lambda a: self.stove(-3.2, 1.3 - .95 * a)), rt=1)
        t.at("too far", FadeIn(T("and too far down?", 2.8, .0, 54, EST)))

    def p_engine_2(self, t):
        self.show([FadeIn(self.stove(-3.2, 0))], rt=.1)
        t.at("the flame inside gets unstable", FadeIn(T("too weak: unstable", 2.8, 1.8, 48, BAD)))
        t.at("a smallest one", FadeIn(tex(r"\rho_1 \le \|\mathbf T\| \le \rho_2", size=100, color=PUSH).move_to([2.8, .4, 0])), FadeIn(T("smallest       largest", 2.8, -.6, 40, GREY_A)))
        t.at("the engine stays on", FadeIn(T("always on", 2.8, -1.8, 50, EST)))

    def p_engine_3(self, t):
        self.show([FadeIn(self.lm((-4.0, .2), 0, 1.6, .9))], rt=.4)
        t.at("nineteen hundred and five", FadeIn(T("full: 1905 kg", 2.4, 1.6, 52)))
        t.at("four hundred", FadeIn(T("fuel: 400 kg", 2.4, .7, 52, UPC)))
        t.at("thirteen thousand newtons", FadeIn(T("at most: 13 kN", 2.4, -.4, 52, PUSH)))
        t.at("below five thousand", FadeIn(T("at least: 5 kN", 2.4, -1.3, 52, PUSH)))

    def scale_(self, extra=False):
        P = lambda v: np.array([-5.4 + .74 * v, -.4, 0])  # noqa: E731
        g = VGroup(Line(P(0), P(15), color=GREY_B, stroke_width=6), Rectangle(width=P(13.258)[0] - P(4.971)[0], height=.55, stroke_width=0, fill_color=PUSH, fill_opacity=.55).move_to((P(13.258) + P(4.971)) / 2))
        for v, s in ((4.971, "5"), (13.258, "13")):
            g.add(Line(P(v) + [0, -.4, 0], P(v) + [0, .4, 0], color=WHITE, stroke_width=7), T(s, P(v)[0], -1.15, 46))
        return ok(g), P

    def p_engine_4(self, t):
        g, P = self.scale_()
        self.show([FadeIn(g), FadeIn(T("thrust in kN", 4.6, .6, 38, PUSH))], rt=.3)
        t.at("about seven thousand newtons", FadeIn(self.vec(P(7.07) + [0, 1.5, 0], -90, 1.05, PULL, 12)), FadeIn(T("weight: 7", P(7.07)[0], 1.5, 50, PULL)))
        t.at("Can it hang", FadeIn(T("can it hang in the air?", 0, -2.3, 50, EST)))

    def p_engine_5(self, t):
        g, P = self.scale_()
        self.show([FadeIn(g), FadeIn(self.vec(P(7.07) + [0, 1.5, 0], -90, 1.05, PULL, 12)), FadeIn(T("weight: 7", P(7.07)[0] + 1.0, 1.5, 50, PULL))], rt=.2)
        t.at("lies between five", FadeIn(T("can hang", 4.8, 1.5, 48, BEST)))
        t.at("at the smallest thrust", FadeIn(self.vec(P(4.971) + [0, 1.5, 0], -90, .9, SPEED, 9)), FadeIn(T("falls", P(4.971)[0] - .2, 1.5, 48, SPEED)))
        t.at("a slow fall", FadeIn(T("a slow fall", P(4.971)[0], -2.0, 48, SPEED)))
        t.at("a hard brake", FadeIn(T("a hard brake", P(13.258)[0], -2.0, 48, PUSH)))

    def p_engine_6(self, t):
        self.show([], rt=.1)
        t.at("in proportion to its thrust", FadeIn(tex(r"\dot m = -\alpha\,\|\mathbf T\|", size=110).move_to([-2.9, .6, 0])), FadeIn(ok(Line([.9, -1.9, 0], [6.1, -1.9, 0], color=GREY_B, stroke_width=5))))
        t.at("two and a quarter kilos", FadeIn(ok(self.bar(2.3, -1.9, 1.24, PUSH, "5 kN", "2.25", 1.2, 42))))
        t.at("it's six", FadeIn(ok(self.bar(4.8, -1.9, 3.3, BAD, "13 kN", "6", 1.2, 42))))
        t.at("the tank gets empty", FadeIn(T("kg per second", -2.9, -.9, 46, GREY_A)))

    def ice(self, at, deg=30, L=5.2, color=EST):
        """The glide slope as a big cone that stands on its tip (degrees above the horizontal)."""
        o = pic(at)
        c, s = L * np.cos(deg * D), L * np.sin(deg * D)
        return ok(VGroup(Polygon(o, o + [c, s, 0], o + [-c, s, 0], stroke_width=0, fill_color=color, fill_opacity=.2), Line(o, o + [c, s, 0], color=color, stroke_width=7), Line(o, o + [-c, s, 0], color=color, stroke_width=7), Ellipse(width=2 * c, height=.8, color=color, stroke_width=6, fill_color=color, fill_opacity=.12).move_to(o + [0, s, 0])))

    def p_engine_7(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False, color="#b5653a")), FadeIn(self.goal_((0, -2.3, 0), .24))], rt=.3)
        t.at("a big ice cream cone", FadeIn(self.ice((0, -2.2))))
        t.at("stay inside this cone", FadeIn(self.lm((1.0, .3), 0, .7, .5)))
        t.at("doesn't touch a hill", FadeIn(ok(Polygon([3.0, -2.25, 0], [4.7, -.4, 0], [6.2, -2.25, 0], stroke_width=0, fill_color="#7c4a30", fill_opacity=1))))
        t.at("called the glide slope", FadeIn(T("glide slope", 0, 1.7, 54, EST)))

    def p_engine_8(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False, color="#b5653a")), FadeIn(self.goal_((-4.8, -2.3, 0), .24))], rt=.2)
        o = np.array([-4.8, -2.3, 0])
        q = lambda d: o + d * np.array([1, np.tan(30 * D), 0])  # noqa: E731
        t.at("thirty degrees", FadeIn(ok(Line(o, q(7.0), color=EST, stroke_width=8))), FadeIn(ok(Arc(1.5, 0, 30 * D, color=WHITE, stroke_width=6, arc_center=o))), FadeIn(ok(T("30°", -2.75, -1.75, 48))))
        t.at("you have to be high", FadeIn(self.lm(q(5.8) + [0, 1.0, 0], 0, .6, .4)), FadeIn(ok(arrow2([1.0, -2.2, 0], q(5.8) + [0, -.1, 0], WHITE, sw=5, tip=.2))), FadeIn(ok(T("far away: high", 3.4, -1.0, 44))))
        t.at("only be low", FadeIn(ok(T("near: low", -3.6, .1, 44, BEST))))

    def p_engine_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("We know the start", "from the start to the target, speed 0", GREY_A), ("The engine pushes", "engine, gravity, less mass", SPEED), ("The thrust stays", "thrust between 5 and 13 kN", PUSH), ("The way stays inside", "inside the cone", EST), ("the one with the least fuel", "least fuel", BEST)], 0, 1.8, .95, 48)

    def p_engine_10(self, t):
        self.show([], rt=.1)
        t.at("a list of rules", FadeIn(self.card(["thrust: top and bottom", "the cone", "the tank"], (-2.95, 0, 0), 6.0, 46, PUSH)))
        t.at("the price is the fuel", FadeIn(self.card(["price:", "the fuel"], (3.9, 0, 0), 3.8, 54, BEST)))

    # ============================================================ 2 - valley
    def p_valley_1(self, t):
        self.show([], rt=.1)
        t.at("there's too much to try", FadeIn(T("try everything?", 0, 1.6, 56, EST)))
        for i in range(5):
            o = np.array([-5.2 + 2.6 * i, -1.0, 0])
            if i == 0:
                t.at("For each second", *[FadeIn(self.vec(o + [2.6 * j, 0, 0], q, .85, PUSH, 6)) for j in range(5) for q in range(0, 360, 60)])

    def hills(self, one=False, o=(-.6, -.6)):
        x = np.linspace(-5.2, 5.6, 140)
        f = (lambda q: .125 * (q - .6) ** 2 - 1.2) if one else (lambda q: .95 * np.cos(1.15 * q + .3) - .17 * q)
        P = lambda q: np.array([q, f(q) + o[1], 0])  # noqa: E731
        p = [P(q) for q in x]
        g = ok(VGroup(Polygon(*p, [5.6, -3.0, 0], [-5.2, -3.0, 0], stroke_width=0, fill_color=GROUND, fill_opacity=.35), VMobject(color=GROUND, stroke_width=10).set_points_as_corners(p)))
        return g, P

    def man(self, p, k=.5):
        g = VGroup(Circle(.3, stroke_width=0, fill_color=SKIN, fill_opacity=1).move_to([0, 1.75, 0]), RoundedRectangle(width=.6, height=.95, corner_radius=.18, stroke_width=0, fill_color="#3b6ea5", fill_opacity=1).move_to([0, .95, 0]), Line([-.13, .5, 0], [-.2, 0, 0], color="#c9ced8", stroke_width=14 * k + 4), Line([.13, .5, 0], [.2, 0, 0], color="#c9ced8", stroke_width=14 * k + 4))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(p)))

    def p_valley_2(self, t):
        g, P = self.hills()
        fog = ok(Rectangle(width=13.4, height=4.4, stroke_width=0, fill_color="#9aa7bd", fill_opacity=.35).move_to([0, -.75, 0]))
        m = self.man(P(-.9))
        self.show([FadeIn(g)], rt=.3)
        t.at("you stand in the mountains", FadeIn(m), FadeIn(fog))
        t.at("take a step down", self.go(m, lambda a: self.man(P(-.9 - 2.1 * a))), rt=3)

    def p_valley_3(self, t):
        g, P = self.hills()
        fog = ok(Rectangle(width=13.4, height=4.4, stroke_width=0, fill_color="#9aa7bd", fill_opacity=.35).move_to([0, -.75, 0]))
        self.show([FadeIn(g), FadeIn(self.man(P(-3.0))), FadeIn(fog)], rt=.1)
        t.at("the lowest point", FadeIn(T("the lowest point?", 0, 2.05, 52, EST)))

    def p_valley_4(self, t):
        g, P = self.hills()
        a = ok(VGroup(g, self.man(P(-3.0))).scale(.56).move_to([-3.5, -.8, 0]))
        h, Q = self.hills(True)
        b = ok(VGroup(h, self.man(Q(.6))).scale(.56).move_to([3.5, -.8, 0]))
        self.show([], rt=.1)
        t.at("If there are two", FadeIn(a))
        t.at("the wrong one", FadeIn(T("the wrong valley?", -3.5, 1.5, 44, BAD)))
        t.at("a single bowl", FadeIn(b), FadeIn(T("one bowl: the bottom", 3.5, 1.5, 44, BEST)))
        t.at("called convex", FadeIn(T("convex", 3.5, 2.25, 56, BEST)))

    def star(self, at, r=1.5):
        c = pic(at)
        p = [c + (r if i % 2 == 0 else .42 * r) * np.array([np.sin(i * PI / 5), np.cos(i * PI / 5), 0]) for i in range(10)]
        return ok(Polygon(*p, color=BAD, stroke_width=6, fill_color=BAD, fill_opacity=.3)), p

    def p_valley_5(self, t):
        self.show([], rt=.1)
        c = ok(Circle(1.5, color=BEST, stroke_width=6, fill_color=BEST, fill_opacity=.3).move_to([-3.4, -.1, 0]))
        s, p = self.star((3.4, -.1), 1.7)
        t.at("Take any two points", FadeIn(c), *[FadeIn(ok(Dot(q, radius=.14, color=EST))) for q in ([-4.4, -.8, 0], [-2.6, .8, 0])])
        t.at("Draw a straight line", Create(ok(Line([-4.4, -.8, 0], [-2.6, .8, 0], color=EST, stroke_width=8))))
        t.at("a round plate is convex", FadeIn(T("convex", -3.4, -2.2, 50, BEST)))
        t.at("A star isn't", FadeIn(s), FadeIn(ok(Line(.9 * p[0] + .1 * pic((3.4, -.1)), .9 * p[2] + .1 * pic((3.4, -.1)), color=EST, stroke_width=8))), FadeIn(T("not convex", 3.4, -2.2, 50, BAD)))

    def ring(self, at, R=2.0):
        c, r = pic(at), R * RHO1 / RHO2
        return ok(VGroup(Annulus(inner_radius=r, outer_radius=R, stroke_width=0, fill_color=PUSH, fill_opacity=.4).move_to(c), Circle(R, color=PUSH, stroke_width=6).move_to(c), Circle(r, color=PUSH, stroke_width=6).move_to(c)))

    def p_valley_6(self, t):
        c = np.array([-3.2, -.3, 0])
        self.show([FadeIn(ok(Dot(c, radius=.1, color=WHITE)))], rt=.2)
        t.at("the thrust as an arrow", FadeIn(self.vec(c, 40, 1.5, PUSH, 11)))
        t.at("longer than thirteen", FadeIn(ok(Circle(2.0, color=GREY_B, stroke_width=5).move_to(c))), FadeIn(ok(T("13", -.75, -.3, 44, GREY_A))))
        t.at("shorter than five", FadeIn(ok(Circle(.75, color=GREY_B, stroke_width=5).move_to(c))), FadeIn(ok(T("5", -3.2, -.75, 36, GREY_A))))
        t.at("What does the allowed", FadeIn(T("which area?", 3.0, .9, 54, EST)))
        t.at("does it pass the test", FadeIn(T("convex?", 3.0, -.3, 54, EST)))

    def p_valley_7(self, t):
        c = np.array([-3.2, -.3, 0])
        self.show([FadeIn(self.ring(c))], rt=.1)
        a, b = 1.45 * np.array([np.cos(165 * D), np.sin(165 * D), 0]), 1.45 * np.array([np.cos(15 * D), np.sin(15 * D), 0])
        assert np.linalg.norm(a + b) / 2 < .75 - .2
        t.at("a thrust to the left", FadeIn(ok(arrow2(c, c + a, SPEED, sw=10, tip=.25))))
        t.at("a thrust to the right", FadeIn(ok(arrow2(c, c + b, SPEED, sw=10, tip=.25))), FadeIn(T("both allowed", 3.2, 1.3, 48, SPEED)))
        t.at("the middle between them", FadeIn(ok(Line(c + a, c + b, color=EST, stroke_width=6))), FadeIn(ok(Dot(c + (a + b) / 2, radius=.16, color=BAD))), FadeIn(T("the middle: a hole", 3.2, .3, 48, BAD)))
        t.at("The engine cannot", FadeIn(T("not convex", 3.2, -1.2, 60, BAD)))

    def p_valley_8(self, t):
        c = np.array([-3.2, -.3, 0])
        self.show([FadeIn(self.ring(c))], rt=.2)
        a, b = c + [-1.4, 0, 0], c + [1.4, 0, 0]
        t.at("from the left side", FadeIn(ok(Dot(a, radius=.15, color=SPEED))), FadeIn(ok(Dot(b, radius=.15, color=SPEED))))
        t.at("on one side or on the other", Create(ok(Arc(1.4, PI, -PI, color=EST, stroke_width=8, arc_center=c))), Create(ok(Arc(1.4, PI, PI, color=BEST, stroke_width=8, arc_center=c))), rt=1.3)
        t.at("two ways", FadeIn(T("two ways", 3.2, .8, 56, EST)))
        t.at("more than one valley", FadeIn(T("two valleys", 3.2, -.4, 56, BAD)))

    def p_valley_9(self, t):
        self.show([], rt=.1)
        t.at("many valleys", FadeIn(self.card(["many valleys", "how long?", "which one?"], (-3.4, 0, 0), 4.8, 48, BAD)))
        t.at("how much work", FadeIn(self.card(["one valley", "the work is limited", "the best answer"], (3.4, 0, 0), 5.4, 48, BEST)))

    def p_valley_10(self, t):
        self.show([], rt=.1)
        t.at("a landscape with one valley", FadeIn(T("one valley, no holes", 0, 1.9, 56, BEST)))
        t.at("The cone of the glide", FadeIn(ok(self.ice((-3.4, -2.2), 30, 2.9, BEST))), FadeIn(ok(T("fine", -3.4, .3, 46, BEST))))
        t.at("the engine makes a hole", FadeIn(self.ring((3.4, -1.1), 1.35)), FadeIn(ok(T("a hole", 3.4, .75, 46, BAD))))

    # ============================================================ 3 - trick
    def p_trick_1(self, t):
        self.show([FadeIn(self.ring((-3.2, -.3)))], rt=.1)
        t.at("to fill it", FadeIn(ok(Circle(.75, stroke_width=0, fill_color=EST, fill_opacity=.8).move_to([-3.2, -.3, 0]))))
        t.at("a weak thrust is allowed", FadeIn(T("weak is allowed", 3.0, .8, 50, EST)))
        t.at("Why is that a bad", FadeIn(T("a bad idea?", 3.0, -.5, 56)))

    def p_trick_2(self, t):
        self.show([FadeIn(self.stove(-3.2, .22))], rt=.1)
        t.at("with a weak flame", FadeIn(T("the plan: weak", 2.8, 1.2, 50, EST)))
        t.at("would go out", FadeIn(T("the engine: out", 2.8, .3, 50, BAD)))
        t.at("cheap, and wrong", FadeIn(T("cheap and wrong", 2.8, -1.2, 56, BAD)))

    def p_trick_3(self, t):
        self.show([], rt=.1)
        t.at("a new number", FadeIn(tex(r"\Gamma", size=170, color=GAM).move_to([-4.6, .9, 0])), FadeIn(T("what you pay for", -3.8, -.6, 44, GAM)))
        t.at("between five and thirteen", FadeIn(tex(r"\rho_1 \le \Gamma \le \rho_2", size=100, color=GAM).move_to([3.0, 1.1, 0])))
        t.at("the real thrust", FadeIn(tex(r"\|\mathbf T\| \le \Gamma", size=100, color=PUSH).move_to([3.0, -.7, 0])))

    def p_trick_4(self, t):
        self.show([], rt=.1)
        t.at("depends on gamma", FadeIn(tex(r"\dot m = -\alpha\,\Gamma", size=110, color=GAM).move_to([-3.2, .8, 0])))
        t.at("you burn for five", FadeIn(ok(Line([1.0, -1.9, 0], [6.0, -1.9, 0], color=GREY_B, stroke_width=5))), FadeIn(ok(self.bar(2.3, -1.9, 3.0, GAM, "paid", "5", 1.3, 44))))
        t.at("only pushes with two", FadeIn(ok(self.bar(4.7, -1.9, 1.2, PUSH, "push", "2", 1.3, 44))))
        t.at("The rest is wasted", FadeIn(T("the rest: wasted", -3.2, -.9, 50, BAD)))

    def bucket(self, at=(-3.0, -2.1), k=.24, full=True):
        """The set of thrust and Gamma: |T| <= Gamma, cut at the two limits. Seen from the side."""
        o = pic(at)
        r1, r2 = k * RHO1 / 1000, k * RHO2 / 1000
        e = .24
        base = VGroup(DashedLine(o, o + [r1, r1, 0], color=GREY_D, stroke_width=4), DashedLine(o, o + [-r1, r1, 0], color=GREY_D, stroke_width=4))
        body = Polygon(o + [-r1, r1, 0], o + [r1, r1, 0], o + [r2, r2, 0], o + [-r2, r2, 0], stroke_width=0, fill_color=GAM, fill_opacity=.32)
        low = Ellipse(width=2 * r1, height=2 * r1 * e, color=GAM, stroke_width=5, fill_color=GAM, fill_opacity=.3).move_to(o + [0, r1, 0])
        top = Ellipse(width=2 * r2, height=2 * r2 * e, color=GAM, stroke_width=6, fill_color=GAM, fill_opacity=.35).move_to(o + [0, r2, 0])
        g = VGroup(base, body, low, Line(o + [-r1, r1, 0], o + [-r2, r2, 0], color=BEST, stroke_width=8), Line(o + [r1, r1, 0], o + [r2, r2, 0], color=BEST, stroke_width=8), top)
        return ok(g), lambda x, y: o + k * np.array([x, y, 0])

    def p_trick_5(self, t):
        g, P = self.bucket()
        o = P(0, 0)
        self.show([FadeIn(ok(arrow2(o + [-3.4, 0, 0], o + [3.6, 0, 0], PUSH, sw=6, tip=.22))), FadeIn(ok(T("thrust", .4, -2.6, 38, PUSH)))], rt=.3)
        t.at("gamma goes up", FadeIn(ok(arrow2(o, o + [0, 4.2, 0], GAM, sw=6, tip=.22))), FadeIn(ok(tex(r"\Gamma", size=80, color=GAM).move_to(o + [.45, 4.1, 0]))))
        t.at("gives us a cone", FadeIn(ok(VGroup(Line(o, P(14.5, 14.5), color=GREY_B, stroke_width=5), Line(o, P(-14.5, 14.5), color=GREY_B, stroke_width=5)))))
        t.at("we cut off the tip", FadeIn(g))
        t.at("like a bucket", FadeIn(T("a bucket", 3.8, 1.2, 56, GAM)), FadeIn(T("full of sand", 3.8, .4, 46)))

    def p_trick_6(self, t):
        g, P = self.bucket()
        self.show([FadeIn(g)], rt=.2)
        t.at("The thrust to the left", FadeIn(ok(Dot(P(-9, 10), radius=.15, color=SPEED))), FadeIn(ok(T("left", -5.9, .1, 40, SPEED))))
        t.at("the thrust to the right", FadeIn(ok(Dot(P(9, 10), radius=.15, color=SPEED))), FadeIn(ok(T("right", .15, .1, 40, SPEED))))
        t.at("Is the middle allowed", FadeIn(ok(Dot(P(0, 10), radius=.17, color=BAD))), FadeIn(T("the middle?", 3.9, .9, 54, EST)))

    def p_trick_7(self, t):
        g, P = self.bucket()
        self.show([FadeIn(g), *[FadeIn(ok(Dot(P(x, 10), radius=.15, color=SPEED))) for x in (-9, 9)]], rt=.1)
        t.at("the thrust is almost zero", FadeIn(ok(Line(P(-9, 10), P(9, 10), color=EST, stroke_width=7))), FadeIn(ok(Dot(P(0, 10), radius=.17, color=BEST))))
        t.at("inside the bucket", FadeIn(T("inside", 3.9, 1.2, 56, BEST)))
        t.at("the set is convex", FadeIn(T("no hole: convex", 3.9, .2, 48, BEST)))
        t.at("one dimension more", FadeIn(T("one dimension more", 3.9, -1.0, 38, GREY_A)))

    def p_trick_8(self, t):
        g, P = self.bucket()
        self.show([FadeIn(g)], rt=.2)
        t.at("In the middle of the bucket", FadeIn(ok(Dot(P(0, 10), radius=.17, color=BAD))), FadeIn(T("burns a lot,", 3.9, 1.3, 48, BAD)), FadeIn(T("pushes a little", 3.9, .6, 48, BAD)))
        t.at("how can we be sure", FadeIn(T("will it cheat?", 3.9, -.9, 56, EST)))

    def p_trick_9(self, t):
        c = np.array([-3.2, -.4, 0])
        self.show([], rt=.1)
        t.at("a push had a price", FadeIn(ok(Circle(2.0, color=GAM, stroke_width=6).move_to(c))), FadeIn(ok(T("Γ is paid", -3.2, -2.75, 40, GAM))))
        t.at("one direction", FadeIn(ok(DashedLine(c, c + 2.7 * np.array([.6, .8, 0]), color=BEST, stroke_width=6))), FadeIn(ok(T("helps most", .15, 1.75, 42, BEST))))
        t.at("push only a little", FadeIn(self.vec(c, 53.13, .9, PUSH, 12)), FadeIn(T("only a little?", 3.6, .1, 54, EST)))

    def p_trick_10(self, t):
        g, P = self.bucket()
        self.show([FadeIn(g), FadeIn(ok(Dot(P(3, 9), radius=.15, color=BAD)))], rt=.1)
        t.at("You'd take all of it", FadeIn(ok(arrow2(P(3.6, 9), P(8.4, 9), BEST, sw=9, tip=.24))), FadeIn(ok(Dot(P(9, 9), radius=.17, color=BEST))))
        t.at("on the outer wall", FadeIn(T("on the wall", 3.9, 1.1, 56, BEST)))
        t.at("exactly as large as gamma", FadeIn(tex(r"\|\mathbf T\| = \Gamma", size=100, color=BEST).move_to([3.9, -.3, 0])))

    def p_trick_11(self, t):
        self.show([], rt=.1)
        t.at("Two researchers", FadeIn(T("proved in 2007", 0, 1.9, 48, GREY_A)))
        t.at("You solve the easy problem", FadeIn(self.block("easy problem", (-3.6, .4), GAM, 4.6, 1.5, 44)))
        t.at("the real engine can do", FadeIn(self.vec((-1.2, .4), 0, 2.2, WHITE)), FadeIn(self.block("real answer", (3.4, .4), BEST, 4.6, 1.5, 44)))
        t.at("lossless convexification", FadeIn(T("lossless convexification", 0, -1.6, 58, BEST)))

    def p_trick_12(self, t):
        self.show([], rt=.1)
        t.at("a best direction", FadeIn(T("there is a best direction", -3.0, 1.7, 42)))
        t.at("for a moment", FadeIn(T("touch the cone: a moment", -3.0, .8, 42)))
        t.at("you check it", FadeIn(T("so check the result:", -3.0, -.7, 46, EST)))
        t.at("compare the thrust with gamma", FadeIn(tex(r"\|\mathbf T\| = \Gamma\ ?", size=110, color=EST).move_to([3.6, -.7, 0])))

    def p_trick_13(self, t):
        g, P = self.bucket()
        self.show([FadeIn(g)], rt=.2)
        t.at("pay for that number", FadeIn(T("pay for Γ", 3.8, 1.2, 56, GAM)))
        t.at("has no waste", FadeIn(T("no waste", 3.8, .1, 56, BEST)))
        t.at("for the real engine", FadeIn(T("a real answer", 3.8, -1.0, 52, BEST)))

    # ============================================================ 4 - mass
    def p_mass_1(self, t):
        f = MathTex(r"\ddot{\mathbf r}", "=", r"{\mathbf T", r"\over", "m}", "+", r"\mathbf g", font_size=130).move_to([-2.6, .5, 0])
        f[2].set_color(PUSH), f[4].set_color(UPC), f[6].set_color(PULL)
        self.show([], rt=.1)
        t.at("the thrust divided by the mass", FadeIn(f))
        t.at("It gets smaller", FadeIn(T("m gets smaller", 3.9, 1.3, 46, UPC)))
        t.at("divided by another unknown", FadeIn(T("unknown / unknown", 3.9, .4, 38, BAD)))
        t.at("that's crooked", FadeIn(T("not straight", 3.9, -.9, 54, BAD)))

    def p_mass_2(self, t):
        self.show([], rt=.1)
        t.at("What can we do", FadeIn(tex(r"\frac{\mathbf T}{m}\ ?", size=150, color=PUSH).move_to([0, .6, 0])))
        t.at("Do you remember", FadeIn(T("last lecture?", 0, -1.7, 56, EST)))

    def p_mass_3(self, t):
        self.show([], rt=.1)
        t.at("the acceleration", FadeIn(T("ask for the acceleration", 0, 2.0, 46, GREY_A)))
        t.at("we call it u", FadeIn(tex(r"\mathbf u = \frac{\mathbf T}{m}", size=130, color=PUSH).move_to([-3.2, 0, 0])))
        t.at("is called sigma", FadeIn(tex(r"\sigma = \frac{\Gamma}{m}", size=130, color=GAM).move_to([3.2, 0, 0])))

    def p_mass_4(self, t):
        self.show([], rt=.1)
        t.at("The acceleration is u", FadeIn(tex(r"\ddot{\mathbf r} = \mathbf u + \mathbf g", size=130, color=PUSH).move_to([0, 1.1, 0])))
        t.at("a straight rule", FadeIn(T("straight", 4.6, 1.1, 48, BEST)))
        t.at("The length of u", FadeIn(tex(r"\|\mathbf u\| \le \sigma", size=130, color=GAM).move_to([0, -1.0, 0])), FadeIn(T("the bucket", 4.6, -1.0, 48, GAM)))

    def p_mass_5(self, t):
        self.show([], rt=.1)
        t.at("a certain share", *[FadeIn(ok(self.bar(-5.6 + 1.05 * i, -1.6, 3.0 * .75 ** i, UPC, w=.8))) for i in range(5)], FadeIn(T("mass: by shares", -3.5, -2.1, 40, UPC)))
        t.at("A share becomes a step", *[FadeIn(ok(self.bar(1.4 + 1.05 * i, -1.6, 3.0 - .55 * i, BEST, w=.8))) for i in range(5)], FadeIn(T("logarithm: by steps", 3.5, -2.1, 40, BEST)))
        t.at("We call it z", FadeIn(tex(r"z = \ln m", size=100, color=BEST).move_to([0, 2.0, 0])))

    def p_mass_6(self, t):
        self.show([], rt=.1)
        t.at("proportional to sigma", FadeIn(tex(r"\dot z = -\alpha\,\sigma", size=160, color=BEST).move_to([0, .5, 0])))
        t.at("The mass has disappeared", FadeIn(T("no mass any more", 0, -1.5, 52)))

    def p_mass_7(self, t):
        self.show([], rt=.1)
        t.at("the least fuel", FadeIn(T("least fuel", -3.6, .8, 60, BEST)))
        t.at("the most mass at the end", FadeIn(T("=", -1.0, .8, 70)), FadeIn(T("most mass at the end", 2.9, .8, 50, UPC)))
        t.at("with our new letters", FadeIn(T("with z and σ?", 0, -1.2, 60, EST)))

    def p_mass_8(self, t):
        self.show([], rt=.1)
        t.at("the largest z", FadeIn(tex(r"z(t_f) = z(0) - \alpha\int_0^{t_f}\sigma\,dt", size=80, color=BEST).move_to([0, 1.5, 0])))
        t.at("as little sigma", FadeIn(tex(r"\min \int_0^{t_f}\sigma\,dt", size=96, color=GAM).move_to([-1.4, -1.1, 0])))
        t.at("It's straight, too", FadeIn(T("straight", 3.8, -1.2, 50, BEST)))

    def limits(self):
        z = np.linspace(6.6, 8.1, 60)
        g, P = self.graph((6.55, 8.15), (0, 19), (), xname="z", yname="σ", o=(-5.6, -2.0), w=6.6, h=4.0)
        a, b = RHO1 * np.exp(-z), RHO2 * np.exp(-z)
        return g, P, z, a, b

    def p_mass_9(self, t):
        g, P, z, a, b = self.limits()
        self.show([FadeIn(g)], rt=.3)
        t.at("they start to move", FadeIn(ok(self.curve(P, z, b, PUSH, 8))), FadeIn(ok(self.curve(P, z, a, PUSH, 8))), FadeIn(ok(self.area(P, z, a, b, PUSH, .2))))
        t.at("The lighter the lander", FadeIn(self.vec(P(7.95, 11.5), 180, 2.2, UPC)), FadeIn(ok(T("lighter", P(7.75, 5)[0], P(7.45, 11.5)[1] + .45, 40, UPC))))
        t.at("an e function of z", FadeIn(tex(r"\rho_1 e^{-z} \le \sigma \le \rho_2 e^{-z}", size=60, color=PUSH).move_to([4.0, .9, 0])))
        t.at("a bent line", FadeIn(T("bent", 4.0, -.6, 54, BAD)))

    def p_mass_10(self, t):
        g, P = self.graph((0, 10), (0, 10), (), xname="z", yname="limit", o=(-5.6, -2.0), w=6.6, h=4.0)
        x = np.linspace(0, 9.6, 60)
        f = lambda q: 1.0 + 7.5 * np.exp(-.28 * q)  # noqa: E731
        s = lambda q: f(q) + .45 + .004 * q * q  # noqa: E731  (a sketch: where they touch is D6)
        self.show([FadeIn(g), FadeIn(ok(self.curve(P, x, f(x), PUSH, 9)))], rt=.3)
        t.at("the Taylor polynomial", FadeIn(T("Taylor polynomial", 3.9, 1.6, 42, EST)))
        t.at("a simple curve", Create(ok(self.curve(P, x, s(x), EST, 7))))
        t.at("We take the safe one", FadeIn(ok(T("the safe side", -1.0, 1.2, 42, BEST))), FadeIn(self.vec((-1.0, .9), -90, 1.0, BEST)))
        t.at("never wider", FadeIn(T("a bit tighter,", 3.9, .2, 48, BEST)), FadeIn(T("never wider", 3.9, -.5, 48, BEST)))

    def p_mass_11(self, t):
        self.show([], rt=.1)
        t.at("Which polynomials", FadeIn(self.card(["D5", "which polynomials?"], (-3.3, .2, 0), 5.4, 42, EST)))
        t.at("around which mass", FadeIn(self.card(["D6", "around which mass?"], (3.3, .2, 0), 5.4, 42, EST)))
        t.at("a guess for the mass", FadeIn(T("a mass that you know before the flight", 0, -2.1, 44, GREY_A)))

    def p_mass_12(self, t):
        self.show([], rt=.1)
        self.rows(t, [("with accelerations", tex(r"\ddot{\mathbf r} = \mathbf u + \mathbf g", size=100, color=PUSH), PUSH), ("the logarithm of the mass", tex(r"\dot z = -\alpha\,\sigma", size=100, color=BEST), BEST), ("the price are all straight", tex(r"\min\int\sigma\,dt", size=76, color=GAM), GAM)], 0, 1.5, 1.55)

    # ============================================================ 5 - steps
    def p_steps_1(self, t):
        self.show([FadeIn(self.world_(False, False)), FadeIn(self.way(FINE[:, :2]))], rt=.3)
        t.at("infinitely many moments", FadeIn(T("infinitely many", 3.8, 1.6, 48, EST)), FadeIn(T("moments", 3.8, .9, 48, EST)))
        t.at("How do you put", FadeIn(T("into a computer?", 3.8, -.4, 48)))

    def p_steps_2(self, t):
        g, P = self.graph((0, 10), (0, 10), (), xname="time", yname="push", o=(-5.6, -2.0), w=7.2, h=3.9)
        x = np.linspace(0, 10, 90)
        f = lambda q: 5.2 + 2.8 * np.sin(.62 * q + .4)  # noqa: E731
        self.show([FadeIn(g), FadeIn(ok(self.curve(P, x, f(x), GREY_D, 7)))], rt=.3)
        t.at("cut it into pieces", *[FadeIn(ok(Line(P(q, 0), P(q, 9), color=GREY_D, stroke_width=3))) for q in np.arange(0, 10.1, 1)])
        q = np.arange(10)
        t.at("looks like a staircase", FadeIn(ok(self.curve(P, np.repeat(np.arange(11.), 2)[1:-1], np.repeat(f(q + .5), 2), PUSH, 9))))
        t.at("a zero order hold", FadeIn(T("zero-order hold", 4.3, .9, 46, PUSH)))

    def p_steps_3(self, t):
        self.show([], rt=.1)
        t.at("three numbers", FadeIn(self.card(["push to the side", "push up", "sigma"], (-3.8, .1, 0), 4.6, 46, PUSH)))
        t.at("one hundred and twenty", FadeIn(tex(r"40 \cdot 3 = 120", size=120, color=EST).move_to([2.8, .9, 0])))
        t.at("made a list", FadeIn(T("a flight = a list", 2.8, -.9, 54, BEST)))

    def p_steps_4(self, t):
        self.show([FadeIn(T("large steps", -3.2, .6, 58))], rt=.1)
        t.at("make errors", FadeIn(T("large errors?", 3.2, .6, 58, EST)))

    def p_steps_5(self, t):
        self.show([FadeIn(self.world_(False, False)), FadeIn(self.way(FINE[:, :2], GREY_B, 5))], rt=.1)
        t.at("the acceleration is constant", FadeIn(T("constant push:", 3.9, 1.6, 44)), FadeIn(T("known from school", 3.9, .9, 42, GREY_A)))
        t.at("the calculated place", LaggedStart(*[FadeIn(ok(Dot(W(p), radius=.085, color=BEST))) for p in X[::1]], lag_ratio=.04), FadeIn(T("exact at the points", 3.9, -.3, 44, BEST)), rt=2)
        t.at("with two matrices", FadeIn(T("two matrices: yours", 3.9, -1.5, 42, EST)))

    def p_steps_6(self, t):
        y0 = -1.3
        self.show([FadeIn(ok(Rectangle(width=13.2, height=1.3, stroke_width=0, fill_color=BAD, fill_opacity=.18).move_to([0, y0 - .65, 0])))], rt=.3)
        t.at("at the end of each step", *[FadeIn(ok(Line([x, y0 - .3, 0], [x, y0 + .7, 0], color="#b07b4a", stroke_width=14))) for x in (-4.4, -.4, 3.6)])
        p = [np.array([-6.2, 1.7, 0]), np.array([-4.4, y0 + .15, 0]), np.array([-2.4, y0 - .75, 0]), np.array([-.4, y0 + .2, 0]), np.array([1.6, y0 + 1.5, 0]), np.array([3.6, y0 + 2.4, 0])]
        t.at("cut a corner", Create(ok(VMobject(color=EST, stroke_width=8).set_points_smoothly(p))), rt=1.4)
        t.at("a fence with only a few", FadeIn(T("a fence with few posts", 2.6, 2.0, 46)))
        t.at("More posts help", *[FadeIn(ok(Line([x, y0 - .3, 0], [x, y0 + .7, 0], color=BEST, stroke_width=11))) for x in (-3.4, -2.4, -1.4)])

    def p_steps_7(self, t):
        self.show([], rt=.1)
        t.at("for the motion are straight", FadeIn(T("motion: straight rules", 0, 2.15, 46, GREY_A)))
        t.at("The glide slope is one", FadeIn(self.ice((-3.4, -1.7), 30, 3.0)), FadeIn(ok(T("glide slope", -3.4, -2.3, 42, EST))))
        g, _ = self.bucket((3.4, -1.7), .14)
        t.at("the bucket is the other", FadeIn(g), FadeIn(ok(T("bucket", 3.4, -2.3, 42, GAM))))
        t.at("a second order cone", FadeIn(T("second-order cone program", 0, 1.5, 48, BEST)))

    def p_steps_8(self, t):
        self.show([], rt=.1)
        t.at("You hand over the list", FadeIn(self.card(["list", "rules", "price"], (-4.6, 0, 0), 3.0, 46, EST)), FadeIn(self.vec((-2.9, 0), 0, .9, WHITE)), FadeIn(self.block("solver", (-.4, 0), GREY_B, 2.8, 1.5, 48)))
        t.at("you get back an answer", FadeIn(self.vec((1.2, .3), 25, 1.3, BEST)), FadeIn(T("a landing", 4.4, 1.1, 52, BEST)))
        t.at("Infeasible", FadeIn(self.vec((1.2, -.3), -25, 1.3, BAD)), FadeIn(T("infeasible", 4.4, -1.1, 52, BAD)))

    def p_steps_9(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Cut the flight", "cut into steps", GREY_A), ("hold the push", "hold the push", PUSH), ("check the rules", "check at the ends", EST), ("a list of numbers", "a list for a solver", BEST)], 0, 1.7, 1.15, 54)

    # ============================================================ 6 - answer
    def p_answer_1(self, t):
        self.show([FadeIn(self.world_(True))], rt=.3)
        q = W(R0)
        t.at("two kilometres to the side", FadeIn(T("2000 m to the side", 4.0, 1.7, 40)))
        t.at("one and a half", FadeIn(T("1500 m high", 4.0, 1.1, 40)))
        t.at("It moves away", FadeIn(self.vec(q + [.5, .1, 0], 0, 1.3, SPEED)), FadeIn(ok(T("away: 40 m/s", 4.0, .2, 42, SPEED))))
        t.at("it sinks with thirty", FadeIn(self.vec(q + [-.6, .2, 0], -90, 1.1, SPEED)), FadeIn(ok(T("down: 30 m/s", 4.0, -.4, 42, SPEED))))

    def p_answer_2(self, t):
        g, P = self.throttle()
        self.show([FadeIn(g)], rt=.3)
        t.at("push hard", FadeIn(T("hard?", 4.2, P(0, RHO2 / 1000)[1], 48, PUSH)))
        t.at("push weakly", FadeIn(T("weak?", 4.2, P(0, RHO1 / 1000)[1], 48, SPEED)))
        t.at("take the middle", FadeIn(T("the middle?", 4.2, P(0, 9.1)[1], 48, EST)))

    def p_answer_3(self, t):
        g, P = self.throttle()
        c = self.steps_(P, a=.01)
        self.show([FadeIn(g)], rt=.2)
        f = lambda a, b: (lambda s: self.steps_(P, a=a + (b - a) * s))  # noqa: E731
        t.at("with everything for fifteen", FadeIn(c), self.go(c, f(.01, 11 / 40)), rt=1.4)
        t.at("the smallest thrust", self.go(c, f(11 / 40, 28.4 / 40)), rt=1.8)
        t.at("with everything again", self.go(c, f(28.4 / 40, 1.0)), rt=1.6)
        t.at("Maximum, minimum", FadeIn(T("max, min, max", 4.3, .5, 46, BEST)))
        t.at("never wants the middle", FadeIn(T("never the middle", 4.3, -.6, 40)))

    def p_answer_4(self, t):
        g, P = self.throttle()
        self.show([FadeIn(g), FadeIn(self.steps_(P))], rt=.2)
        t.at("Why does it never", FadeIn(T("why not", 4.2, .6, 54, EST)), FadeIn(T("the middle?", 4.2, -.2, 54, EST)))

    def p_answer_5(self, t):
        self.show([], rt=.1)
        t.at("the price again", FadeIn(T("price = fuel", 0, 2.2, 44, GREY_A)))
        t.at("Is a bit more push", FadeIn(T("one more newton: worth its fuel?", 0, 1.4, 52, EST)))
        t.at("then it's yes for each newton", FadeIn(T("yes: all of them", -3.2, .2, 50, PUSH)), FadeIn(ok(self.bar(-3.2, -2.3, 1.9, PUSH, w=1.4))))
        t.at("If it's no", FadeIn(T("no: the smallest", 3.2, .2, 50, SPEED)), FadeIn(ok(self.bar(3.2, -2.3, .71, SPEED, w=1.4))))
        t.at("like a light switch", FadeIn(T("a switch", 0, -1.2, 50, BEST)))

    def p_answer_6(self, t):
        self.show([FadeIn(self.world_(True, False))], rt=.3)
        f = self.flyer()
        m = f(.001)
        t.at("the lander turns around", FadeIn(m, run_time=.3), self.go(m, lambda a: f(.001 + a * 11 / 40)), rt=3.2)
        t.at("lets itself fall", self.go(m, lambda a: f((11 + 17.5 * a) / 40)), FadeIn(T("fall: cheap", 4.0, 1.0, 46, SPEED)), rt=3)
        t.at("it brakes, late and hard", self.go(m, lambda a: f((28.5 + 11.5 * a) / 40)), FadeIn(T("brake: late", 4.0, .2, 46, PUSH)), rt=2.4)
        t.at("would cost more", FadeIn(T("slow costs more", 4.0, -1.0, 42, BAD)))

    def p_answer_7(self, t):
        self.show([FadeIn(self.world_(True, False)), FadeIn(self.way(FINE[:, :2]))], rt=.3)
        q = W(X[9]) + (W(X[10]) - W(X[9])) / 2
        t.at("after about thirteen seconds", FadeIn(ok(Circle(.3, color=EST, stroke_width=7).move_to(q))), FadeIn(ok(T("13 s", q[0] - 1.0, q[1] + .35, 44, EST))))
        t.at("between two of our posts", FadeIn(T("0.9 m inside the wall", 3.9, 1.7, 40, BAD)))
        t.at("along the wall", FadeIn(ok(Line(W(X[35]), W(X[40]), color=EST, stroke_width=15))), FadeIn(ok(T("the last 7 s", -3.0, -1.55, 42, EST))))
        t.at("we have to look", FadeIn(T("so check", 3.9, -.4, 56, EST)))

    def p_answer_8(self, t):
        g, P = self.throttle()
        self.show([FadeIn(g), FadeIn(self.steps_(P, GREY_B))], rt=.2)
        t.at("the thrust with gamma", *[FadeIn(ok(Dot(P((k + .5) * DT, GAMMA[k] / 1000), radius=.09, color=GAM))) for k in range(N)], FadeIn(tex(r"\Gamma", size=80, color=GAM).move_to([4.2, 1.6, 0])))
        t.at("one hundredth of a newton", FadeIn(T("difference", 4.2, .6, 44)), FadeIn(T("< 0.01 N", 4.2, -.1, 54, BEST)))
        t.at("nothing was wasted", FadeIn(T("no waste", 4.2, -1.4, 54, BEST)))

    def p_answer_9(self, t):
        g, P = self.throttle()
        self.show([FadeIn(g)], rt=.2)
        t.at("the one with ZEM", FadeIn(T("the old law?", 4.2, .9, 50, SIDE)))
        t.at("the same start", FadeIn(T("same start,", 4.2, -.3, 44)), FadeIn(T("same time", 4.2, -.95, 44)))

    def p_answer_10(self, t):
        g, P = self.throttle()
        self.show([FadeIn(g)], rt=.1)
        i = np.linspace(0, len(OLD) - 1, 90).astype(int)
        t.at("fourteen thousand newtons", Create(ok(self.curve(P, OT[i], OLD[i] / 1000, SIDE, 9))), FadeIn(ok(T("14", P(0, 14)[0] + 1.0, P(0, 14)[1] + .12, 42, BAD))))
        t.at("something that doesn't exist", FadeIn(T("too much", 4.2, 1.2, 52, BAD)), FadeIn(T("at the start", 4.2, .5, 46, BAD)))
        t.at("the project of this module", FadeIn(T("the fuel:", 4.2, -.8, 44, GREY_A)), FadeIn(T("your project", 4.2, -1.5, 48, EST)))

    def p_answer_11(self, t):
        g, P = self.throttle()
        self.show([FadeIn(g)], rt=.1)
        t.at("Full thrust, smallest", FadeIn(self.steps_(P)))
        t.at("Turn, fall", FadeIn(T("turn", 4.2, 1.3, 52, PUSH)), FadeIn(T("fall", 4.2, .3, 52, SPEED)))
        t.at("brake late", FadeIn(T("brake late", 4.2, -.7, 52, PUSH)))

    # ============================================================ 7 - time
    def fuelmap(self, w=7.0):
        g, P = self.graph((42, 94), (220, 320), (240, 280, 320), xname="", yname="fuel (kg)", o=(-5.5, -1.9), w=w, h=3.9)
        for s in (50, 60, 70, 80, 90):
            g.add(T(str(s), P(s, 220)[0], -2.26, 32, GREY_B))
        g.add(T("flight time (s)", P(68, 220)[0], -2.75, 32, GREY_B))
        return ok(g), P

    def dots(self, P, n=None):
        return [ok(Dot(P(a, b), radius=.1, color=PUSH)) for a, b in list(zip(FT, FUEL))[:n]]

    def p_time_1(self, t):
        self.show([FadeIn(self.block("solver", (.0, -.3), GREY_B, 3.0, 1.6, 50))], rt=.2)
        t.at("how long the flight takes", FadeIn(self.clock((-4.6, -.3), .6, 1.1)), FadeIn(self.vec((-3.2, -.3), 0, 1.4, WHITE)))
        t.at("the best landing for it", FadeIn(self.vec((1.7, -.3), 0, 1.2, WHITE)), FadeIn(T("landing", 4.5, -.3, 54, BEST)))
        t.at("the best time", FadeIn(T("which time?", -4.3, 1.7, 54, EST)))

    def p_time_2(self, t):
        g, P = self.fuelmap()
        self.show([FadeIn(g)], rt=.2)
        t.at("for forty eight", LaggedStart(*[FadeIn(m) for m in self.dots(P)], lag_ratio=.12), rt=2.6)
        t.at("Each point", FadeIn(T("each point:", 4.2, .9, 46)), FadeIn(T("a landing", 4.2, .2, 52, BEST)))

    def p_time_3(self, t):
        g, P = self.fuelmap()
        self.show([FadeIn(g), *[FadeIn(m) for m in self.dots(P)]], rt=.1)
        t.at("At forty four", *[FadeIn(self.goal_(P(q, 226), .15)) for q in (44, 46)])
        t.at("says infeasible", FadeIn(T("infeasible", 4.2, .9, 52, BAD)))
        t.at("What does it want", FadeIn(T("what's that?", 4.2, -.4, 50, EST)))

    def nogo(self, P):
        return ok(self.zone(P, 42, 47.8, 220, 320, BAD, .3))

    def p_time_4(self, t):
        g, P = self.fuelmap()
        self.show([FadeIn(g), *[FadeIn(m) for m in self.dots(P)]], rt=.1)
        t.at("no such landing", FadeIn(self.nogo(P)), FadeIn(T("no landing", 4.2, 1.1, 52, BAD)))
        t.at("a question for you", FadeIn(T("why? your turn", 4.2, .0, 46, EST)))
        t.at("a little below", FadeIn(T("border: 47.8 s", 4.2, -1.2, 44, GREY_A)))

    def fuelcurve(self, P):
        return ok(self.curve(P, FT, FUEL, PUSH, 8))

    def p_time_5(self, t):
        g, P = self.fuelmap()
        self.show([FadeIn(g), FadeIn(self.nogo(P)), *[FadeIn(m) for m in self.dots(P)]], rt=.1)
        t.at("two hundred seventy seven", FadeIn(ok(Dot(P(48, FUEL[0]), radius=.16, color=EST))), FadeIn(ok(T("277", P(48, FUEL[0])[0] + .65, P(48, FUEL[0])[1] + .15, 42, EST))))
        t.at("two hundred forty three", FadeIn(ok(Dot(P(56, FUEL.min()), radius=.17, color=BEST))), FadeIn(ok(T("243", P(56, FUEL.min())[0], P(56, FUEL.min())[1] - .5, 42, BEST))))
        t.at("it goes up again", Create(self.fuelcurve(P)))
        t.at("the valley", FadeIn(T("a valley", 4.2, .6, 56, BEST)))

    def p_time_6(self, t):
        g, P = self.fuelmap()
        self.show([FadeIn(g), FadeIn(self.nogo(P)), FadeIn(self.fuelcurve(P))], rt=.2)
        t.at("two and a quarter kilos", FadeIn(ok(VGroup(Line(P(74, 262), P(90, 262), color=EST, stroke_width=6), Line(P(90, 262), P(90, 297), color=EST, stroke_width=6)))), FadeIn(T("2.25 kg per s", 4.2, 1.2, 46, EST)))
        t.at("at its smallest thrust", FadeIn(T("= smallest thrust", 4.2, .4, 42, PUSH)))
        t.at("You cannot switch it off", FadeIn(T("never off", 4.2, -.8, 52, BAD)))

    def zoom(self):
        x = np.linspace(-4.0, 4.0, 90)
        P = lambda q: np.array([-1.6 + 1.05 * q, -1.3 + .16 * (q + .45) ** 2 + .012 * (q + .45) ** 3, 0])  # noqa: E731
        return ok(VMobject(color=PUSH, stroke_width=9).set_points_as_corners([P(q) for q in x])), P

    def p_time_7(self, t):
        c, P = self.zoom()
        self.show([FadeIn(c)], rt=.3)
        t.at("the bottom of the valley", FadeIn(ok(Dot(P(-.45), radius=.17, color=BEST))))
        t.at("with few attempts", FadeIn(T("few attempts", 4.6, 1.2, 46, EST)))
        t.at("only one valley", FadeIn(T("one valley", 4.6, .3, 48, BEST)))

    def p_time_8(self, t):
        c, P = self.zoom()
        q = (np.sqrt(5) - 1) / 2
        a, b = -4.0, 4.0
        l, r = b - q * (b - a), a + q * (b - a)
        assert P(l)[1] < P(r)[1]
        self.show([FadeIn(c)], rt=.2)
        t.at("You take two points", FadeIn(ok(Dot(P(l), radius=.17, color=EST))), FadeIn(ok(Dot(P(r), radius=.17, color=EST))))
        t.at("the left one is cheaper", FadeIn(ok(T("cheaper", P(l)[0], P(l)[1] - .55, 42, BEST))))
        t.at("cut that part off", FadeIn(ok(Rectangle(width=P(b)[0] - P(r)[0], height=3.6, stroke_width=0, fill_color=BAD, fill_opacity=.3).move_to([(P(b)[0] + P(r)[0]) / 2, -.2, 0]))), FadeIn(ok(T("away", (P(b)[0] + P(r)[0]) / 2, -1.0, 42, BAD))))
        t.at("use one of them again", FadeIn(ok(Circle(.32, color=BEST, stroke_width=7).move_to(P(l)))), FadeIn(ok(T("again", P(l)[0], P(l)[1] + .65, 42, BEST))))
        t.at("one new landing", FadeIn(T("1 new landing", 4.7, -.3, 42, EST)), FadeIn(T("per round", 4.7, -.9, 42, EST)))

    def p_time_9(self, t):
        X_ = lambda s: -4.6 + 1.85 * (s - 54)  # noqa: E731
        g = VGroup()
        for i, (a, b, *_) in enumerate(ROUNDS):
            g.add(Line([X_(a), 1.75 - .42 * i, 0], [X_(b), 1.75 - .42 * i, 0], color=interpolate_color(ManimColor(EST), ManimColor(BEST), i / (len(ROUNDS) - 1)), stroke_width=12))
        ax = ok(VGroup(Line([X_(54), -1.9, 0], [X_(58), -1.9, 0], color=GREY_B, stroke_width=5), *[T(str(s), X_(s), -2.3, 34, GREY_A) for s in range(54, 59)]))
        self.show([], rt=.1)
        t.at("golden section search", FadeIn(T("golden-section search", 0, 2.35, 44, EST)))
        t.at("from fifty four", FadeIn(ax), FadeIn(ok(g[0])))
        t.at("After nine landings", LaggedStart(*[FadeIn(ok(m)) for m in g[1:]], lag_ratio=.25), FadeIn(T("9 landings", 4.9, 1.2, 46)), rt=2)
        t.at("Fifty five and a half", FadeIn(T("55.5 s", 4.9, .2, 60, BEST)))
        t.at("two hundred forty three", FadeIn(T("243 kg", 4.9, -.7, 54, BEST)))

    def p_time_10(self, t):
        self.show([FadeIn(self.land_(-2.3, holes=False, color=GROUND))], rt=.2)
        t.at("One tenth of a second", FadeIn(T("0.1 s", -3.4, .9, 90, BEST)))
        t.at("on an old processor", FadeIn(T("on an old processor", -3.4, -.4, 42, GREY_A)))
        t.at("the big rockets", FadeIn(self.rocket((3.6, -1.1), 0, .72)))
        t.at("convex optimization", FadeIn(ok(T("Falcon 9, too", 3.6, 2.15, 46, EST))))

    def p_time_11(self, t):
        g, P = self.fuelmap()
        self.show([FadeIn(g), FadeIn(self.fuelcurve(P))], rt=.2)
        t.at("Too short", FadeIn(self.nogo(P)), FadeIn(T("short: none", 4.2, 1.2, 46, BAD)))
        t.at("Too long", FadeIn(T("long: waste", 4.2, .3, 46, UPC)))
        t.at("the golden section", FadeIn(ok(Dot(P(TB, 242.75), radius=.18, color=BEST))), FadeIn(T("golden section", 4.2, -.9, 44, BEST)))

    # ============================================================ recap
    def p_recap_1(self, t):
        h, Q = self.hills(True)
        b = ok(VGroup(h, self.man(Q(.6))).scale(.6).move_to([-3.2, -.6, 0]))
        self.show([], rt=.1)
        t.at("only one valley", FadeIn(b))
        t.at("has no holes", FadeIn(ok(Circle(1.4, color=BEST, stroke_width=6, fill_color=BEST, fill_opacity=.3).move_to([3.4, -.5, 0]))))
        t.at("convex means", FadeIn(T("convex", 0, 1.9, 64, BEST)))

    def p_recap_2(self, t):
        g, P = self.bucket()
        self.show([FadeIn(self.ring((3.4, -.4), 1.6))], rt=.3)
        t.at("with a new number", FadeIn(g))
        t.at("to pay for nothing", FadeIn(ok(Dot(P(9, 9), radius=.17, color=BEST))), FadeIn(ok(T("on the wall", -3.0, 2.3, 42, BEST))))

    def p_recap_3(self, t):
        self.show([], rt=.1)
        self.rows(t, [("Divide by the mass", "divide by the mass", PUSH), ("take the logarithm", "take the logarithm", BEST), ("cut the flight", "cut into steps", EST), ("a small computer", "solved while you're falling", WHITE)], 0, 1.7, 1.15, 54)

    def p_recap_4(self, t):
        o, k = np.array([-5.6, -1.9, 0]), .0021
        self.show([FadeIn(self.world_(True, False, o, k))], rt=.2)
        t.at("full thrust, then weak", FadeIn(self.way(FINE[:, :2], BEST, 8, o, k)), FadeIn(T("full, weak, full", 3.6, 1.3, 52, PUSH)))
        t.at("brake late", FadeIn(T("brake late", 3.6, .3, 52)))
        t.at("The time", FadeIn(T("time: from outside", 3.6, -1.0, 46, EST)))

    def p_recap_5(self, t):
        self.show([], rt=.1)
        t.at("build this solver", FadeIn(self.card(["your solver", "start with 10 steps"], (-3.6, .7, 0), 5.4, 44, BEST)))
        t.at("D five", FadeIn(self.card(["D5", "D6"], (3.6, .7, 0), 3.0, 56, EST)))
        t.at("in the project", FadeIn(T("project: two landing laws, one race", 0, -1.9, 50, SIDE)))

    def drone_(self, at, k=1.0):
        g = VGroup(RoundedRectangle(width=1.2, height=.45, corner_radius=.15, color=WHITE, fill_color="#c9ced8", fill_opacity=1, stroke_width=3))
        for x in (-1, 1):
            g.add(Line([.5 * x, .1, 0], [1.5 * x, .35, 0], color=WHITE, stroke_width=7), Ellipse(width=1.5, height=.16, color=SPEED, fill_color=SPEED, fill_opacity=.6, stroke_width=3).move_to([1.5 * x, .5, 0]), Line([.35 * x, -.2, 0], [.6 * x, -.7, 0], color=WHITE, stroke_width=5))
        return ok(g.scale(k, about_point=ORIGIN).shift(pic(at)))

    def p_recap_6(self, t):
        self.show([], rt=.1)
        t.at("you can navigate", FadeIn(self.block("navigate", (-4.4, 1.4), SPEED, 3.4, 1.1, 42)))
        t.at("you can control", FadeIn(self.block("control", (-4.4, 0), PUSH, 3.4, 1.1, 42)))
        t.at("you can plan a path", FadeIn(self.block("guide", (-4.4, -1.4), BEST, 3.4, 1.1, 42)))
        t.at("into one vehicle", *[FadeIn(ok(arrow2([-2.5, y, 0], [.4, .3 * y, 0], WHITE, sw=6, tip=.22))) for y in (1.4, 0, -1.4)], FadeIn(self.drone_((3.2, 0), 1.4)))
        t.at("Do the pieces still work", FadeIn(T("still working?", 3.2, -1.9, 52, EST)))
