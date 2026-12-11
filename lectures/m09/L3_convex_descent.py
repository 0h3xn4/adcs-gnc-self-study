"""m09.L3 - Convex powered-descent guidance (animated lecture).

Built on the approved M01 lectures, M04 L1 and M09 L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M09):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/cvxpy from the same values the narration uses
  (asserted below): the minimum-fuel example (a 2-D landing in a vertical plane, solved as a
  convex cone program with cvxpy), its thrust profile, the slack check, the zero-order-hold
  check, the time-of-flight scan and the golden-section search, the minimum-energy comparison;
- trajectory pictures use one scale for both axes; sketches are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m09.py, lesson m09 L3): the lecture does not show or say the
Taylor polynomial of the lower thrust bound (derivation D5), the reference log-mass z0(t)
(derivation D6), the zero-order-hold matrices A and B (the lesson asks the learner to find them),
the closed-form one-step update of a drill (m09.zoh-mass), the mass after a constant sigma (drill
g_mass_final), any sigma-bound or glide-slope altitude exercise (drills g_sigma_bounds,
g_glide_slope), and it does not use the lesson's notebook case (the grader's MARS case). The
scene code does not contain D5 or D6 either: the minimum-fuel SOCP (Malyuta Tutorial Problem 104,
with its Taylor bounds and z bounds) was solved outside the repository, and only its output is stored
below and checked with numpy; the step matrices come from a matrix exponential.
It names D5, D6, the notebook and "gnclab check m09.L3" instead.

Course conventions (lesson m09 L3): landing-site frame, axis 3 up (here a vertical plane:
downrange x and altitude h), flat ground, uniform gravity, point mass, thrust T, mass m,
r'' = T/m + g, m' = -alpha |T|, alpha = 1/(Isp g0), rho1 <= |T| <= rho2 (Malyuta Survey
Problem 63; Malyuta Tutorial Problem 95); slack Gamma; u = T/m, sigma = Gamma/m, z = ln m
(Malyuta Tutorial Eq. 98 names them xi = sigma/m, u, z: the tutorial's slack is sigma, the
lesson's is Gamma). Glide slope: minimum elevation angle above the horizontal (lesson).
Every cited narration block is listed in L3_convex_descent.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.linalg import expm

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map)

# ----------------------------------------------------------------------------
# layout grid (scene units; frame 14.22 x 8)
# ----------------------------------------------------------------------------
HEAD_Y0, HEAD_Y1 = 3.0, 3.75
CX0, CX1, CY0, CY1 = -6.6, 6.6, -3.1, 2.8
SPLIT = 0.0
GUTTER = 0.3
LBOX = (CX0, SPLIT - GUTTER, CY0, CY1)
RBOX = (SPLIT + GUTTER, CX1, CY0, CY1)
RX = (RBOX[0] + RBOX[1]) / 2
LX = (LBOX[0] + LBOX[1]) / 2
CBOX = (CX0, CX1, CY0, CY1)
RW = RBOX[1] - RBOX[0]


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
LC = WHITE                        # lander, path
AC = YELLOW                       # thrust, highlights
GC = RED                          # the hole, violations, infeasible
SET = "#58c4dd"                   # allowed sets (the course's BLUE accent)
SLK = GREEN                       # the slack Gamma, the edge where |T| = Gamma
CONE = ORANGE                     # glide-slope cone
EGC = "#c78bd8"                   # minimum-energy (lesson 2) profile
GROUND = "#6b5b45"

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3
D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy / cvxpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
# vehicle and gravity: Mars example of the Malyuta Tutorial, Eq. (108), p. 47; g_e from p. 45
G = np.array([0.0, -3.71])                     # [downrange, up], m/s^2
M_WET, M_DRY, ISP, G_E = 1905.0, 1505.0, 225.0, 9.807
RHO1, RHO2 = 4971.0, 13258.0                    # N
ALPHA = 1.0 / (ISP * G_E)                       # Eq. (96)
# our own start (not the lesson's notebook case): 2 km out, 1.5 km up, moving away at 40 m/s, sinking at 30
R0 = np.array([2000.0, 1500.0])
V0 = np.array([40.0, -30.0])
GS_DEG = 30.0                                   # glide slope: minimum elevation above the horizontal
N = 40                                          # intervals


def step_mats(dt):
    """Zero-order-hold step of the planar double integrator, from a matrix exponential
    (the closed form is the learner's exercise and is not written here)."""
    M = np.zeros((6, 6))
    M[0, 2] = M[1, 3] = 1.0
    M[2, 4] = M[3, 5] = 1.0
    E = expm(M * dt)
    return E[:4, :4], E[:4, 4:]


# ---- results of the minimum-fuel SOCP (Malyuta Tutorial Problem 104: 2-D, omega = 0, ZOH, N = 40, glide
# slope 30 deg elevation, vehicle Eq. 108, our start). It was solved with cvxpy / Clarabel OUTSIDE the
# repository, because its Taylor bounds and reference log-mass are derivations D5 and D6. Only its output is
# kept here; the scene checks it with numpy (dynamics with the ZOH step above, mass update, thrust bounds,
# glide slope, landing) and replays the bisection and the golden-section search from the stored solves.
_GRID_FUEL = [  # t_f = 44, 46, ..., 92 s: fuel (kg), None = infeasible
    None, None, 277.330239036, 254.55363375, 246.598491929, 243.567978049,
    242.811222393, 243.807151254, 245.687018135, 248.345597357, 251.479193611, 254.910795285,
    258.559542893, 262.380166598, 266.366394965, 270.48416115, 274.704680574, 279.015357372,
    283.41292773, 287.893903595, 292.433276511, 297.022657037, 301.656126523, 306.327868673,
    311.038630469,
]
_BISECT = [[47.0, False], [47.5, False], [47.75, False], [47.875, True], [47.8125, True], [47.78125, False], [47.796875, True], [47.7890625, True], [47.78515625, True]]   # [t_f, feasible] of the 9 bisection solves on [46, 48] s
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
_ZOOM_F = [  # t_f = 53.5, 53.75, ..., 58.5 s: fuel (kg)
    244.069112027, 243.80698104, 243.567978049, 243.3517529, 243.159409879, 242.994476357,
    242.881508729, 242.790750612, 242.749552367, 242.771169584, 242.811222393, 242.869864042,
    242.949492045, 243.060026184, 243.185265757, 243.322183571, 243.471910264, 243.633566568,
    243.807151254, 243.99333081, 244.191308452,
]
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


def solve_landing(tf):
    """Stored SOCP result for one final time (None = infeasible)."""
    for t_, f_ in zip(np.arange(44.0, 92.01, 2.0), _GRID_FUEL):
        if abs(t_ - tf) < 1e-9:
            return f_
    for t_, ok_ in _BISECT:
        if abs(t_ - tf) < 1e-9:
            return ok_
    return _GOLD[round(tf, 9)]


# chapter 5 first (chapter 4 shows the solution at the time it finds):
# coarse scan of the final time, then a golden-section search on the best bracket
TF_GRID = np.arange(44.0, 92.01, 2.0)
FEAS = np.array([solve_landing(tf) is not None for tf in TF_GRID])
FUEL = np.array([solve_landing(tf) if solve_landing(tf) is not None else np.nan for tf in TF_GRID])
assert not FEAS[0] and not FEAS[1] and FEAS[2:].all()            # 44 and 46 s infeasible, 48 s and up feasible
_lo, _hi = 46.0, 48.0
for _ in range(9):
    _m = (_lo + _hi) / 2
    if solve_landing(_m):
        _hi = _m
    else:
        _lo = _m
TF_EDGE = _hi
assert 47.5 < TF_EDGE < 48.0                                     # "below about forty eight seconds, no solution"
I_G = int(np.nanargmin(FUEL))
assert TF_GRID[I_G] == 56.0
_f = FUEL[2:]
assert np.all(np.diff(_f[:I_G - 1]) < 0) and np.all(np.diff(_f[I_G - 2:]) > 0)   # one minimum on the grid
GR = (np.sqrt(5.0) - 1.0) / 2.0


def golden(a, b, tol=0.2):
    c, d = b - GR * (b - a), a + GR * (b - a)
    fc, fd = solve_landing(c), solve_landing(d)
    n, hist = 2, [(a, b, [(c, fc), (d, fd)])]
    while b - a > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - GR * (b - a)
            fc = solve_landing(c)
            new = (c, fc)
        else:
            a, c, fc = c, d, fd
            d = a + GR * (b - a)
            fd = solve_landing(d)
            new = (d, fd)
        n += 1
        hist.append((a, b, [new]))
    return (a + b) / 2, n, hist


T_STAR, N_GOLD, GOLD_HIST = golden(TF_GRID[I_G - 1], TF_GRID[I_G + 1])
assert N_GOLD == 9 == len(_GOLD) and abs(T_STAR - 55.5) < 0.1    # "nine solves", "about fifty five and a half seconds"
ZOOM_T = np.arange(53.5, 58.51, 0.25)
ZOOM_F = np.array(_ZOOM_F)
assert np.all(np.diff(ZOOM_F[:int(np.argmin(ZOOM_F)) + 1]) < 0) and np.all(np.diff(ZOOM_F[int(np.argmin(ZOOM_F)):]) > 0)

# chapter 4: the stored solution at T_STAR, checked with numpy
_dt = T_STAR / N
_A, _B = step_mats(_dt)
_x = [np.r_[R0, V0]]
for _k in range(N):
    _x.append(_A @ _x[-1] + _B @ (_U[:, _k] + G))
SOL = dict(u=_U, s=_SIG, z=_Z, dt=_dt, tf=T_STAR, x=np.array(_x).T,
           T=np.linalg.norm(_U, axis=0) * np.exp(_Z[:N]), Gam=_SIG * np.exp(_Z[:N]), fuel=M_WET - np.exp(_Z[N]))
assert np.allclose(_Z[1:], _Z[:-1] - ALPHA * _dt * _SIG, atol=1e-9)              # z update of the hold
assert abs(_Z[0] - np.log(M_WET)) < 1e-9 and _Z[N] >= np.log(M_DRY)
assert np.all(np.linalg.norm(_U, axis=0) <= _SIG * (1 + 1e-6))                   # |u| <= sigma
assert np.all(_SIG >= RHO1 * np.exp(-_Z[:N]) * (1 - 1e-6)) and np.all(_SIG <= RHO2 * np.exp(-_Z[:N]) * (1 + 1e-6))
FUEL_STAR = SOL["fuel"]
assert f"{FUEL_STAR:.0f}" == "243" and FUEL_STAR < FUEL[I_G]     # "about two hundred forty three kilograms"
LVL_END = (M_WET - FUEL_STAR - M_DRY) / (M_WET - M_DRY)            # gauge: propellant left by the optimum
TT = np.arange(N) * SOL["dt"]                                    # node times
T_N, GAM_N = SOL["T"], SOL["Gam"]
SLACK_GAP = np.abs(T_N - GAM_N).max()
assert SLACK_GAP < 0.01                                          # |T| = Gamma at every node, to 0.01 N
ON_MAX = T_N > 0.995 * RHO2                                      # the conservative upper bound sits up to 0.2 % below rho2
ON_MIN = T_N < RHO1 + 1.0
assert ON_MAX.sum() + ON_MIN.sum() >= N - 2                      # all nodes on a bound except at most two switch nodes
_pat = "".join("M" if a_ else ("m" if b_ else "s") for a_, b_ in zip(ON_MAX, ON_MIN))
assert re.fullmatch(r"M+s?m+s?M+", _pat), _pat                    # max - min - max
assert np.all(T_N >= RHO1 - 1.0) and np.all(T_N <= RHO2 + 1.0)
X = SOL["x"]
GS_MARGIN = X[1] - np.tan(GS_DEG * D2R) * np.abs(X[0])
assert GS_MARGIN.min() > -1e-3
GS_ACTIVE = np.where(GS_MARGIN[:N + 1] < 0.05)[0]
GS_FIRST = GS_ACTIVE[GS_ACTIVE < N / 2]
assert GS_FIRST.min() * _dt > 10 and GS_FIRST.max() * _dt < 15 and GS_ACTIVE.max() == N
assert not np.any((GS_ACTIVE > N / 2) & (GS_ACTIVE < 0.85 * N))
#   -> "touches the cone early in the flight (12.5-13.9 s of 55.5 s), and again near the end"
assert np.allclose(X[:, N], 0, atol=1e-3) and X[0].max() > R0[0] + 100     # lands on the site; first moves away
GS_CLOSE = np.max(GS_MARGIN)                                     # largest margin over the flight (m)


def fine_path(sol, sub=20):
    """Exact positions between the nodes for the held inputs (fine substeps of the same hold)."""
    dt = sol["dt"] / sub
    r, v = R0.copy(), V0.copy()
    pts, ts = [r.copy()], [0.0]
    for k in range(N):
        w = sol["u"][:, k] + G
        for i in range(sub):
            r, v = r + v * dt + 0.5 * w * dt ** 2, v + w * dt
            pts.append(r.copy())
            ts.append(ts[-1] + dt)
    return np.array(ts), np.array(pts)


FT, FP = fine_path(SOL)
ZOH_ERR = np.abs(FP[::20].T - X[:2]).max()
assert ZOH_ERR < 1e-3                  # zero-order hold: exact at the nodes

# the minimum-energy plan of lesson 2 for the same start and final time (numerical min-norm, no gains)
def energy_thrust(tf, n=2000):
    dt = tf / n
    tm = (np.arange(n) + 0.5) * dt
    zem, zev = -(R0 + V0 * tf + 0.5 * G * tf ** 2), -(V0 + G * tf)
    M = np.vstack([np.full(n, dt), dt * (tf - tm)])
    acc = M.T @ np.linalg.solve(M @ M.T, np.vstack([zev, zem]))
    m, out = M_WET, []
    for a in acc:
        out.append(m * np.linalg.norm(a))
        m -= ALPHA * out[-1] * dt
    return tm, np.array(out)


E_T, E_THR = energy_thrust(T_STAR)
assert E_THR[0] > RHO2 + 500 and E_THR.min() > RHO1                # starts above the maximum thrust
I_EOUT = np.where(E_THR > RHO2)[0]
assert I_EOUT.max() < 0.1 * len(E_THR)                           # only at the start

# chapter 1: the ring (radii in the ratio rho1 / rho2) and two allowed thrust vectors
RING_OUT = 2.25
RING_IN = RING_OUT * RHO1 / RHO2
V_LEN, V_ANG = 1.55, (160.0, 20.0)
assert RING_IN < V_LEN < RING_OUT
MID = 0.5 * V_LEN * (np.array([np.cos(V_ANG[0] * D2R), np.sin(V_ANG[0] * D2R)]) +
                     np.array([np.cos(V_ANG[1] * D2R), np.sin(V_ANG[1] * D2R)]))
assert np.linalg.norm(MID) < RING_IN - 0.25                       # the average lies in the hole

# intro recap: lesson 2 example (Moon), numerically, as in the L2 lecture
G2 = np.array([0.0, -1.62])
R2_, V2_, TF2 = np.array([2000.0, 1500.0]), np.array([-60.0, -40.0]), 50.0


def plan2(T, n=400):
    dt = T / n
    tm = (np.arange(n) + 0.5) * dt
    zem, zev = -(R2_ + V2_ * T + 0.5 * G2 * T ** 2), -(V2_ + G2 * T)
    M = np.vstack([np.full(n, dt), dt * (T - tm)])
    return tm, M.T @ np.linalg.solve(M @ M.T, np.vstack([zev, zem])), dt


COAST2 = np.array([R2_ + V2_ * t + 0.5 * G2 * t ** 2 for t in np.linspace(0, TF2, 60)])
TM2, AS2, _ = plan2(TF2)
TS2 = np.arange(30.0, 130.1, 2.5)
DV2 = np.array([np.linalg.norm(plan2(T)[1], axis=1).sum() * plan2(T)[2] for T in TS2])
assert 40 <= TS2[int(np.argmin(DV2))] <= 45


# ----------------------------------------------------------------------------
# drawing helpers (as in M04 / M09 L2)
# ----------------------------------------------------------------------------
def dirv(deg):
    return np.array([np.cos(deg * D2R), np.sin(deg * D2R), 0.0])


def arrow2(a, b, color, sw=SW, tip=0.24, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.linalg.norm(b - a) < 0.05:
        b = a + 0.05 * RIGHT
    ar = Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
               max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40)
    if opacity < 1:
        ar.set_opacity(opacity)
    return ar


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


def ok(*mobs):
    for m in mobs:
        m.audit_ok = True
    return mobs[0] if len(mobs) == 1 else mobs


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    m.audit_ok = True
    return m


def dashed(a, b, color, sw=4):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=0.12)
    d.audit_ok = True
    return d


def dashed_path(points, color, sw=5, n=40):
    m = DashedVMobject(polyline(points, color, sw), num_dashes=n)
    m.audit_ok = True
    for x in m.get_family():
        x.audit_ok = True
    return m


def lander(c, tilt_deg=0.0, s=1.0, color=LC):
    """A small lander icon: body, two legs, nozzle; tilted by tilt_deg (thrust direction)."""
    body = Polygon([-0.22, 0.0, 0], [0.22, 0.0, 0], [0.15, 0.3, 0], [-0.15, 0.3, 0],
                   color=color, stroke_width=5, fill_color="#1c3350", fill_opacity=1)
    l1 = Line([-0.2, 0.02, 0], [-0.36, -0.22, 0], color=color, stroke_width=5)
    l2 = Line([0.2, 0.02, 0], [0.36, -0.22, 0], color=color, stroke_width=5)
    nz = Polygon([-0.07, 0.0, 0], [0.07, 0.0, 0], [0.1, -0.12, 0], [-0.1, -0.12, 0], color=color,
                 stroke_width=4, fill_color=color, fill_opacity=0.6)
    g = VGroup(body, l1, l2, nz)
    for m in g:
        m.audit_ok = True
    g.scale(s, about_point=ORIGIN).rotate(-tilt_deg * D2R, about_point=ORIGIN).shift(np.asarray(c, float))
    return g


class World:
    """Maps a plane (downrange x, altitude h, metres) to the screen, one scale for both axes."""

    def __init__(self, origin, s):
        self.o = np.asarray(origin, float)
        self.s = s

    def __call__(self, p):
        return self.o + self.s * np.array([p[0], p[1], 0.0])


class Plot:
    """Axes of a time plot (time to the right); f(t, y) gives a screen point."""

    def __init__(self, x0, x1, y0, y1, t0, t1, v0, v1):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.t0, self.t1, self.v0, self.v1 = t0, t1, v0, v1

    def __call__(self, t, v):
        return np.array([self.x0 + (self.x1 - self.x0) * (t - self.t0) / (self.t1 - self.t0),
                         self.y0 + (self.y1 - self.y0) * (v - self.v0) / (self.v1 - self.v0), 0.0])

    def axes(self, zero=True):
        g = VGroup(ok(arrow2([self.x0, self.y0, 0], [self.x1 + 0.35, self.y0, 0], GREY_B, 5, 0.2)),
                   ok(arrow2([self.x0, self.y0, 0], [self.x0, self.y1 + 0.35, 0], GREY_B, 5, 0.2)))
        if zero and self.v0 < 0 < self.v1:
            g.add(dashed(self(self.t0, 0), self(self.t1, 0), GREY_B, 4))
        return g


class Lecture(LectureScene):
    lecture_id = "m09.L3"
    title = "Convex powered-descent guidance"

    # -- checks (as in M01-M06) -------------------------------------------------------
    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._layout_check()

    def wait(self, *args, **kwargs):
        super().wait(*args, **kwargs)
        self._layout_check()

    _headings: list = []
    _small: set = set()

    def heading(self, text):
        hd = super().heading(text)
        hd.is_heading = True
        self._headings.append(hd)
        return hd

    def mark_small(self, mob):
        for x in mob.get_family():
            self._small.add(x)

    def fitw(self, mob, w):
        if mob.width > w:
            k = w / mob.width
            for x in mob.get_family():
                fs = getattr(x, "font_size", None) if isinstance(x, (Text, MathTex)) else None
                if fs is not None:
                    lim = 44 if isinstance(x, MathTex) else 30
                    if fs * k < lim - 0.6:
                        print(f"SMALLFIT {fs * k:.1f} < {lim}: {getattr(x, 'text', None) or getattr(x, 'tex_string', '')[:60]}")
            mob.scale_to_fit_width(w)
            self.mark_small(mob)
        return mob

    def _find(self, msg):
        if msg not in self._vf_seen:
            self._vf_seen.add(msg)
            self.visual_findings.append({"time": round(self.renderer.time, 1), "problem": msg})

    def _layout_check(self):
        from gnclab.visual_audit import TEXT_TYPES, _label, _visible
        for top in self.mobjects:
            if top is self._cite_mob or not _visible(top):
                continue
            head = getattr(top, "is_heading", False) or any(getattr(x, "is_heading", False) for x in self._headings
                                                             if top in x.get_family())

            def walk(m, small_ok=False):
                small_ok = small_ok or getattr(m, "small_ok", False) or m in self._small
                if not _visible(m):
                    return
                if isinstance(m, TEXT_TYPES):
                    l, r, b, t = m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]
                    if head:
                        if b < HEAD_Y0 - 0.02 or t > HEAD_Y1 + 0.02:
                            self._find(f"layout: heading '{_label(m)}' leaves the heading band")
                    elif l < CX0 - 0.02 or r > CX1 + 0.02 or b < CY0 - 0.02 or t > CY1 + 0.02:
                        self._find(f"layout: '{_label(m)}' leaves the content area")
                    fs = m.font_size
                    lim = 30 if isinstance(m, (Text, MarkupText)) else 44
                    if fs < lim - 0.6 and not small_ok and not head:
                        self._find(f"layout: '{_label(m)}' font {fs:.0f} < {lim}")
                    return
                if not m.submobjects and isinstance(m, VMobject) and len(m.points):
                    if not head:
                        P_ = m.points
                        if P_[:, 0].min() < CX0 - 0.05 or P_[:, 0].max() > CX1 + 0.05 or \
                                P_[:, 1].min() < CY0 - 0.05 or P_[:, 1].max() > CY1 + 0.05:
                            self._find(f"layout: a {type(m).__name__} leaves the content area "
                                       f"(x {P_[:, 0].min():.2f}..{P_[:, 0].max():.2f}, "
                                       f"y {P_[:, 1].min():.2f}..{P_[:, 1].max():.2f})")
                    if m.get_stroke_width() > 0 and float(np.max(m.get_stroke_opacities())) > 0.05 \
                            and m.get_stroke_width() < 3.9 and float(np.max(m.get_fill_opacities())) < 0.05:
                        self._find(f"layout: a {type(m).__name__} has stroke {m.get_stroke_width():.1f} < 4")
                for s in m.submobjects:
                    walk(s, small_ok)
            walk(top)

    # -- timing helpers (as in M01-M06) -----------------------------------------------
    def content(self):
        return [m for m in self.mobjects if m is not self._cite_mob]

    def S(self, text, cite=None, tone="normal"):
        if cite is None:
            self.clear_cite()
        return self.say(text, cite=cite, tone=tone)

    def swap(self, new, keep=(), rt=1.0):
        kept = set()
        for k in keep:
            if isinstance(k, Mobject):
                kept.update(k.get_family())

        def is_kept(m):
            leaves = [x for x in m.get_family() if not x.submobjects] or [m]
            return m in kept or all(x in kept for x in leaves)
        old = [m for m in self.content() if not is_kept(m)]
        old = [m for m in old if not any(o is not m and m in o.get_family() for o in old)]
        for m in old:
            for x in m.get_family():
                x.clear_updaters()
        new = new if isinstance(new, (list, tuple)) else [new]
        anims = [FadeOut(m) for m in old] + [FadeIn(a) if isinstance(a, Mobject) else prepare_animation(a)
                                             for a in new]
        if anims:
            self.play(*anims, run_time=rt)

    def seq(self, t, steps):
        steps = [(a, d) for a, d in steps if not (isinstance(a, (list, tuple)) and len(a) == 0)]
        total = sum(d for _, d in steps)
        room = t.remaining - 0.05
        k = min(1.0, room / total) if total > 0 else 1.0
        if k < 0.999:
            print(f"[seq] {self.renderer.time:.1f}s: squeezed by {k:.2f} (need {total:.1f} s, have {room:.1f} s)")
        for anims, d in steps:
            anims = anims if isinstance(anims, (list, tuple)) else [anims]
            self.play(*anims, run_time=max(0.3, d * k))

    def sent_times(self, t, text, tone="normal"):
        text = " ".join(text.split())
        cfg = TONES[tone]
        sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Za-z0-9\"'(])", text.strip()) if s.strip()]
        durs = []
        for s in sents:
            _, d = self._voice.wav(s, tone)
            durs.append(d - cfg["pre"] - GAP - cfg["post"])
        pauses = [QUESTION_PAUSE if s.rstrip().endswith("?") else SENTENCE_PAUSE for s in sents[:-1]]
        raw = sum(durs) + sum(pauses)
        speech = t.duration - cfg["pre"] - GAP - cfg["post"]
        k = speech / raw if raw > 0 else 1.0
        out, t0 = [], cfg["pre"]
        for i, d in enumerate(durs):
            out.append((t0, t0 + d * k))
            t0 += (d + (pauses[i] if i < len(pauses) else 0)) * k
        return out

    def at(self, t, rel):
        dt = t.start + rel - self.renderer.time
        if dt > 0.02:
            self.wait(dt)

    def key_after(self, t, text, cite):
        self.at(t, t.duration - OVL)
        return self.say(text, cite=cite, tone="key")


    def construct(self):
        self.intro()
        self.ch_ring()
        self.ch_slack()
        self.ch_vars()
        self.ch_solve()
        self.ch_tof()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def ring(self, c, rout=RING_OUT, axes=True):
        rin = rout * RHO1 / RHO2
        an = ok(Annulus(inner_radius=rin, outer_radius=rout, fill_color=SET, fill_opacity=0.35,
                        stroke_color=SET, stroke_width=4).move_to(c))
        g = VGroup(an)
        if axes:
            g.add(ok(arrow2(c + (rout + 0.35) * LEFT, c + (rout + 0.45) * RIGHT, GREY_B, 4, 0.18)),
                  ok(arrow2(c + (rout + 0.35) * DOWN, c + (rout + 0.45) * UP, GREY_B, 4, 0.18)))
        return g

    def wedge_pic(self, o, s):
        """Slice of the lifted set: one thrust component T1 across, the slack Gamma up (kN, one scale)."""
        def P(t, g):
            return o + s * np.array([t, g, 0.0]) / 1000.0
        r1, r2 = RHO1, RHO2
        wed = ok(Polygon(P(-r1, r1), P(r1, r1), P(r2, r2), P(-r2, r2), stroke_width=0, fill_color=SET,
                         fill_opacity=0.35))
        e_l = ok(Line(P(-r1, r1), P(-r2, r2), color=SLK, stroke_width=8))
        e_r = ok(Line(P(r1, r1), P(r2, r2), color=SLK, stroke_width=8))
        top = ok(Line(P(-r2, r2), P(r2, r2), color=SET, stroke_width=4))
        bot = ok(Line(P(-r1, r1), P(r1, r1), color=SET, stroke_width=4))
        old_l = ok(Line(P(-r2, 0), P(-r1, 0), color=AC, stroke_width=10))
        old_r = ok(Line(P(r1, 0), P(r2, 0), color=AC, stroke_width=10))
        return P, wed, VGroup(e_l, e_r), VGroup(top, bot), VGroup(old_l, old_r)

    def ground(self, W, x0, x1):
        y = W([0, 0])[1]
        return ok(Line([x0, y, 0], [x1, y, 0], color=GROUND, stroke_width=7))

    def target_mark(self, p, r=0.13):
        g = VGroup(ok(Circle(radius=r, color=GREEN, stroke_width=5).move_to(p)), Dot(p, radius=0.05, color=GREEN))
        for m in g:
            m.audit_ok = True
        return g

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 9 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # test-flight divert: sketch, not to scale
        gy = -2.2
        gnd = ok(Line([-6.2, gy, 0], [6.2, gy, 0], color=GROUND, stroke_width=7))
        p0, p1 = np.array([-4.2, gy + 0.05, 0]), np.array([3.6, gy + 0.05, 0])
        up_ = [p0 + np.array([0, 3.0 * u, 0]) for u in np.linspace(0, 1, 12)]
        top_ = p0 + np.array([0, 3.0, 0])
        arc = [top_ + np.array([(p1[0] - p0[0]) * u, 0.55 * np.sin(np.pi * u) - 3.0 * u ** 2.2, 0])
               for u in np.linspace(0, 1, 50)]
        path = polyline(up_ + arc, WHITE, 6)
        pad0 = ok(Line(p0 + 0.5 * LEFT + 0.03 * DOWN, p0 + 0.5 * RIGHT + 0.03 * DOWN, color=GREY_B, stroke_width=8))
        pad1 = ok(Line(p1 + 0.5 * LEFT + 0.03 * DOWN, p1 + 0.5 * RIGHT + 0.03 * DOWN, color=GREEN, stroke_width=8))
        dl = Text("divert: 750 m", font_size=TS, color=AC).move_to([-0.6, 1.5, 0])
        top = Text("Masten Xombie flight tests · sketch, not to scale", font_size=TS, color=GREY_B).move_to([0, 2.45, 0])
        self.fitw(top, CX1 - CX0 - 0.3)
        camp = VGroup(Text("3 years · 7 flights", font_size=TX, color=WHITE),
                      Text("with NASA JPL", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.15).move_to([4.3, 1.6, 0])
        rt = Text("≈ 0.1 s per trajectory · 1.4 GHz processor", font_size=TS, color=AC).move_to([0, -2.8, 0])
        self.fitw(rt, CX1 - CX0 - 0.3)
        _ap = np.array(up_ + arc)
        for lab in (camp, dl):
            _in = _ap[(_ap[:, 0] > lab.get_left()[0] - 0.2) & (_ap[:, 0] < lab.get_right()[0] + 0.2)]
            assert _in[:, 1].max() < lab.get_bottom()[1] - 0.2
        assert dl.get_right()[0] < camp.get_left()[0] - 0.2 and camp.get_top()[1] < top.get_bottom()[1] - 0.1
        txt = ("Welcome to Module nine, lesson three. Picture a test rocket built by Masten Space Systems. Over three years, it made "
               "seven test flights with NASA's Jet Propulsion Laboratory. One flight included a divert of "
               "seven hundred fifty meters.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 34; Malyuta Tutorial p. 44, Fig. 18") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(gnd), FadeIn(top), FadeIn(pad0), FadeIn(pad1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(camp), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Create(path), run_time=2.0)
            self.play(FadeIn(dl), run_time=0.8)

        txt = ("The campaign showed that real time optimization on board is feasible on spaceflight processors. Its "
               "algorithm computes a landing trajectory in about a tenth of a second, on a one point four gigahertz "
               "processor. Today you build the basic problem behind it.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 33–34") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(rt), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(path, color=AC, scale_factor=1.0), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("Here is where you are. Lesson two gave you polynomial guidance. Its law has no thrust limits built in. This lesson adds "
               "those limits, using convex optimization. The module project then compares the two.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M09 L2 -------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("Let's look back at lesson two. ZEM is the miss of a coast, with gravity inside. The minimum energy command "
               "is a straight line in time. And the final time came from a search for the least delta v.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 31–32, Eqs. (60)–(61); lesson m09 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · explain why the thrust limits are not convex,", font_size=TX),
            Text("     and how a slack removes that without loss", font_size=TX),
            Text("2 · build the minimum-fuel problem as a cone program", font_size=TX),
            Text("3 · search the time of flight", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        goals[1].shift(0.3 * UP)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, explain why the thrust limits are not convex, and how a slack "
               "fixes that without loss. Second, build the minimum fuel problem as a cone program. Third, search the time "
               "of flight.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeIn(goals[0], shift=0.2 * RIGHT), FadeIn(goals[1], shift=0.2 * RIGHT), run_time=0.9)
            for k in (2, 3):
                self.at(t, max(0.0, T[k][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The engine breaks convexity", "A slack that costs nothing", "New variables: linear dynamics",
                        "Discretize and solve", "Search the time of flight", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: coast arc and ZEM
        c = mid(0)
        s = 2.9 / 4025
        W = World(c - s * np.array([500.0, -512.5, 0]), s)
        rc = COAST2[-1]
        g = VGroup(dashed_path([W(p) for p in COAST2], GREY_B, 5, 24), ok(arrow2(W(rc), W([0, 0]), GREEN, 6, 0.2)),
                   Dot(W(R2_), radius=0.09, color=WHITE), Dot(W([0, 0]), radius=0.09, color=GREEN))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf{ZEM},\ \mathbf{ZEV}", font_size=MS))))
        # 2: straight-line command
        c = mid(1)
        P = Plot(c[0] - 1.7, c[0] + 1.7, c[1] - 1.1, c[1] + 1.1, 0, TF2, -0.6, 4.0)
        cl = np.polyfit(TM2, AS2, 1)
        g = VGroup(*[polyline([P(t_, np.polyval(cl[:, j], t_)) for t_ in (0, TF2)], ("#58c4dd", YELLOW)[j], 6)
                     for j in range(2)], P.axes(zero=False))
        out.append(VGroup(g, cap(1, Text("a straight line", font_size=TS))))
        # 3: delta-v versus final time
        c = mid(2)
        P = Plot(c[0] - 1.7, c[0] + 1.7, c[1] - 1.1, c[1] + 1.1, 30, 130, 100, 300)
        i = int(np.argmin(DV2))
        g = VGroup(polyline([P(a_, b_) for a_, b_ in zip(TS2, DV2) if b_ <= 300], AC, 6),
                   Dot(P(TS2[i], DV2[i]), radius=0.1, color=WHITE), P.axes(zero=False))
        out.append(VGroup(g, cap(2, Text("final-time search", font_size=TS))))
        return out

    # ==================================================================
    # 1 · The engine breaks convexity
    # ==================================================================
    def ch_ring(self):
        hd = self.heading("1 · The engine breaks convexity")
        c = np.array([LX, -0.15, 0])
        rg = self.ring(c)
        an = rg[0]
        t1 = MathTex(r"T_1", font_size=MS, color=GREY_B).next_to(c + (RING_OUT + 0.45) * RIGHT, DOWN, buff=0.15)
        t3 = MathTex(r"T_3", font_size=MS, color=GREY_B).next_to(c + (RING_OUT + 0.45) * UP, RIGHT, buff=0.15)
        tv = ok(arrow2(c, c + V_LEN * dirv(65), AC, 7, 0.24))
        tl = MathTex(r"\mathbf T", font_size=MS, color=AC).move_to(c + V_LEN * dirv(65) + np.array([0.35, 0.2, 0]))
        lmax = VGroup(Text("max thrust", font_size=TX, color=WHITE), Text("engine limit", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.12).move_to([RX, 1.2, 0])
        lmin = VGroup(Text("min thrust", font_size=TX, color=WHITE),
                      Text("stable combustion", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12).move_to([RX, -0.6, 0])
        rr = MathTex(r"\rho_1 \le \|\mathbf T\| \le \rho_2", font_size=MT, color=SET).move_to([RX, -2.3, 0])
        txt = ("Lesson two treated the engine as one acceleration limit. A real engine has a maximum thrust. It also has a minimum, because "
               "combustion becomes unstable at small thrust. So the thrust vector must lie in a ring, between two circles.")
        with self.S(txt, cite="Malyuta Survey §2.3, p. 20, Eq. (37); Malyuta Tutorial p. 8, Eq. (S1), Fig. S1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(rg[1:]), FadeIn(t1), FadeIn(t3), GrowArrow(tv), FadeIn(tl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lmax), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(lmin), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(an), FadeIn(rr), run_time=1.5)

        prob = VGroup(MathTex(r"\min \int_0^{t_f} \|\mathbf T\|\,dt", font_size=MS, color=AC),
                      MathTex(r"\ddot{\mathbf r} = \mathbf T/m + \mathbf g", font_size=MS),
                      MathTex(r"\dot m = -\alpha\,\|\mathbf T\|,\ \ \alpha = \frac{1}{I_{sp}\,g_0}", font_size=MS),
                      MathTex(r"\rho_1 \le \|\mathbf T\| \le \rho_2", font_size=MS, color=SET),
                      Text("+ glide slope, stop at site", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.3)
        self.fitw(prob, RW - 0.15)
        prob.move_to([RX, 0.0, 0])
        txt = ("Here is the full problem. Minimize the integral of the thrust magnitude. The mass drops at a rate alpha "
               "times the thrust, where alpha is one over specific impulse times g zero. The lander must stop at the "
               "site, and stay inside a glide slope cone above it.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 32–33, Problem (63); Malyuta Tutorial p. 45, Eqs. (95)–(96)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(prob[0]), FadeIn(prob[1])], keep=[hd, rg, t1, t3, tv, tl], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(prob[2]), FadeIn(prob[3]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(prob[4]), run_time=0.8)

        ta = ok(arrow2(c, c + V_LEN * dirv(V_ANG[0]), AC, 7, 0.24))
        tb = ok(arrow2(c, c + V_LEN * dirv(V_ANG[1]), AC, 7, 0.24))
        q = VGroup(Text("two allowed thrusts:", font_size=TX, color=WHITE),
                   Text("is their average allowed?", font_size=TX, color=AC)).arrange(DOWN, buff=0.2)
        self.fitw(q, RW - 0.2)
        q.move_to([RX, 0.6, 0])
        with self.S("Here is a question for you. Take two allowed thrust vectors, on opposite sides of the ring. Is "
                    "their average allowed?", tone="question") as t:
            self.swap([GrowArrow(ta), GrowArrow(tb), FadeIn(q)], keep=[hd, rg, t1, t3], rt=1.0)
        self.wait(PAUSE)

        seg = dashed(c + V_LEN * dirv(V_ANG[0]), c + V_LEN * dirv(V_ANG[1]), WHITE, 5)
        md = Dot(c + np.array([MID[0], MID[1], 0]), radius=0.12, color=GC)
        defn = VGroup(Text("convex set:", font_size=TX, color=SET),
                      MathTex(r"x, y \in \mathcal C\ \Rightarrow\ \theta x + (1-\theta)\,y \in \mathcal C", font_size=MS),
                      MathTex(r"\theta \in [0, 1]", font_size=MS, color=GREY_B)).arrange(DOWN, buff=0.25)
        self.fitw(defn, RW - 0.2)
        defn.move_to([RX, -1.0, 0])
        no = Text("no: it lands in the hole", font_size=TX, color=GC)
        self.fitw(no, RW - 0.2)
        no.move_to([RX, 1.9, 0])
        txt = ("No. The average lands in the hole, below the minimum thrust. A set is convex when the line between any "
               "two of its points stays inside. The ring fails this test.")
        with self.S(txt, cite="Malyuta Tutorial p. 5, Eq. (2); p. 8, Fig. S1") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(seg), FadeIn(no)], keep=[hd, rg, t1, t3, ta, tb], rt=1.2)
            self.play(FadeIn(md, scale=1.5), run_time=0.6)
            self.at(t, T[2][0])
            self.play(FadeIn(defn), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(md, color=GC, scale_factor=1.6), run_time=1.0)

        # why convexity matters: one bowl vs a bumpy curve
        def curve(f, x0, x1, y0, sx, sy, col):
            xs = np.linspace(-1, 1, 80)
            return polyline([[x0 + (x1 - x0) * (u + 1) / 2, y0 + sy * f(u), 0] for u in xs], col, 7)
        bowl = curve(lambda u: u ** 2, -5.9, -1.1, -1.4, 1, 2.6, SET)
        bump = curve(lambda u: 0.5 * u ** 2 + 0.3 * np.cos(7 * u) + 0.18 * u + 0.35, 1.1, 5.9, -1.7, 1, 2.0, GC)
        bdot = Dot([-3.5, -1.4, 0], radius=0.13, color=WHITE)
        _xs = np.linspace(-1, 1, 2001)
        _yb = 0.5 * _xs ** 2 + 0.3 * np.cos(7 * _xs) + 0.18 * _xs + 0.35
        _loc = [i for i in range(1, 2000) if _yb[i] < _yb[i - 1] and _yb[i] <= _yb[i + 1]]
        assert len(_loc) == 2                                            # a bumpy curve with two dips
        iw = max(_loc, key=lambda i: _yb[i])                             # a local, not global, dip
        sdot = Dot([1.1 + 4.8 * (_xs[iw] + 1) / 2, -1.7 + 2.0 * _yb[iw] + 0.13, 0], radius=0.13, color=WHITE)
        cl1 = VGroup(Text("convex", font_size=TX, color=SET), Text("local = global", font_size=TS, color=WHITE)
                     ).arrange(DOWN, buff=0.12).move_to([-3.5, 2.0, 0])
        cl2 = VGroup(Text("not convex", font_size=TX, color=GC), Text("can stop in a dip", font_size=TS, color=WHITE)
                     ).arrange(DOWN, buff=0.12).move_to([3.5, 2.0, 0])
        ipm = Text("interior-point solvers: work bounded by a polynomial", font_size=TS, color=AC).move_to([0, -2.75, 0])
        self.fitw(ipm, CX1 - CX0 - 0.3)
        assert bowl.get_top()[1] < cl1.get_bottom()[1] - 0.1 and bump.get_top()[1] < cl2.get_bottom()[1] - 0.1
        txt = ("Why care? In a convex problem, every local minimum is a global minimum. And interior point solvers need "
               "a number of steps that grows only polynomially with the problem size. That makes convex methods safer for "
               "autonomous vehicles.")
        with self.S(txt, cite="Malyuta Tutorial pp. 3, 5–6") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bowl), FadeIn(bump), FadeIn(cl1[0]), FadeIn(cl2[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bdot), FadeIn(cl1[1]), FadeIn(sdot), FadeIn(cl2[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ipm), run_time=0.8)

        with self.S("The ring of allowed thrust is not convex. Our first job is to remove the hole.",
                    cite="Malyuta Tutorial p. 8, Fig. S1", tone="key") as t:
            self.swap([FadeIn(rg), FadeIn(md)], keep=[hd], rt=1.0)
            self.play(Indicate(md, color=GC, scale_factor=1.6), run_time=1.2)

    # ==================================================================
    # 2 · A slack that costs nothing
    # ==================================================================
    def ch_slack(self):
        hd = self.heading("2 · A slack that costs nothing")
        s = 0.3
        o = np.array([-1.9, -2.35, 0])
        P, wed, edges, tb, old = self.wedge_pic(o, s)
        ax_t = ok(arrow2(P(-RHO2 - 1500, 0), P(RHO2 + 1500, 0), GREY_B, 4, 0.18))
        ax_g = ok(arrow2(P(0, 0), P(0, RHO2 + 1700), GREY_B, 4, 0.18))
        l_t = MathTex(r"T_1", font_size=MS, color=GREY_B).next_to(P(RHO2 + 1500, 0), UP, buff=0.15)
        l_g = MathTex(r"\Gamma", font_size=MS, color=SLK).next_to(P(0, RHO2 + 1700), RIGHT, buff=0.15)
        l_old = MathTex(r"\rho_1 \le |T_1| \le \rho_2", font_size=MS, color=AC)
        l_old.move_to([RX + 2.0, -1.6, 0])
        self.fitw(l_old, CX1 - P(RHO2 + 1500, 0)[0] - 0.4)
        l_old.move_to([(CX1 + P(RHO2 + 1500, 0)[0]) / 2 + 0.1, -1.95, 0])
        hole = Text("hole", font_size=TS, color=GC).move_to(P(0, 0) + np.array([0.75, 0.38, 0]))
        rel = VGroup(MathTex(r"\rho_1 \le \Gamma \le \rho_2", font_size=MS, color=SLK),
                     MathTex(r"\|\mathbf T\| \le \Gamma", font_size=MS, color=SET)).arrange(DOWN, buff=0.35)
        rel.move_to([(CX1 + P(RHO2 + 1500, 0)[0]) / 2 + 0.1, 1.2, 0])
        g1 = dashed(P(-RHO2, RHO1), P(RHO2, RHO1), GREY_B, 4)
        g2 = dashed(P(-RHO2, RHO2), P(RHO2, RHO2), GREY_B, 4)
        assert rel.get_left()[0] > P(RHO2, 0)[0] + 0.3 and l_old.get_left()[0] > P(RHO2 + 1500, 0)[0] + 0.1
        assert l_g.get_top()[1] < CY1
        txt = ("Now here is the trick. Across, you see one thrust component, and the old allowed set with its hole. Now add one "
               "more number, a slack called gamma, going up. Keep gamma between the minimum and the maximum thrust. "
               "Then ask only that the thrust magnitude is at most gamma.")
        with self.S(txt, cite="Malyuta Survey §2.3, p. 20, Eq. (38), Fig. 4; Malyuta Tutorial p. 8, Eq. (S2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax_t), FadeIn(l_t), FadeIn(old), FadeIn(l_old), FadeIn(hole)], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(ax_g), FadeIn(l_g), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(g1), Create(g2), FadeIn(rel[0]), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(wed), FadeIn(tb), FadeIn(edges), FadeIn(rel[1]), run_time=1.5)

        prj = VGroup(dashed(P(-RHO1, RHO1), P(-RHO1, 0), SLK, 4), dashed(P(-RHO2, RHO2), P(-RHO2, 0), SLK, 4),
                     dashed(P(RHO1, RHO1), P(RHO1, 0), SLK, 4), dashed(P(RHO2, RHO2), P(RHO2, 0), SLK, 4))
        ed = Text("edge: |T| = Γ", font_size=TX, color=SLK)
        ins = Text("inside: wastes fuel", font_size=TX, color=GC)
        cap = VGroup(ed, ins).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(cap, CX1 - P(RHO2, 0)[0] - 0.45)
        cap.move_to([(CX1 + P(RHO2, 0)[0]) / 2 + 0.1, 1.45, 0])
        conv = Text("no hole: convex", font_size=TX, color=SET)
        conv.move_to([P(-RHO2, 0)[0] + conv.width / 2 - 0.05, P(0, RHO2)[1] + 0.45, 0])
        assert conv.get_right()[0] < P(0, 0)[0] - 0.4 and conv.get_top()[1] < CY1
        txt = ("The new set is a solid wedge, with no hole, so it is convex. Points on its slanted edges, where the thrust "
               "equals gamma, were allowed before. Points inside are new. There, the engine burns for gamma but "
               "delivers less, so it wastes fuel.")
        with self.S(txt, cite="Malyuta Tutorial p. 8, Eqs. (S2)–(S4); p. 45, Eq. (97d)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(conv)], keep=[hd, ax_t, ax_g, l_t, l_g, old, l_old, hole, wed, tb, edges, g1, g2, rel], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeOut(rel), Indicate(edges, color=SLK, scale_factor=1.05), FadeIn(ed), run_time=1.2)
            self.play(Create(prj), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ins), run_time=0.8)
        keep2 = [hd, ax_t, ax_g, l_t, l_g, old, l_old, hole, wed, tb, edges, g1, g2, prj, conv, cap]

        q = Text("optimum: where?", font_size=TX, color=AC)
        self.fitw(q, CX1 - P(RHO2, 0)[0] - 0.45)
        q.move_to([(CX1 + P(RHO2, 0)[0]) / 2 + 0.1, -0.2, 0])
        with self.S("Before I show it. Where on the wedge will the optimal solution sit?", tone="question") as t:
            self.swap([FadeIn(q)], keep=keep2, rt=0.8)
        self.wait(PAUSE)

        star = P(RHO1 + 0.45 * (RHO2 - RHO1), RHO1 + 0.45 * (RHO2 - RHO1))
        sd = Dot(star, radius=0.14, color=WHITE)
        who = VGroup(Text("Açıkmeşe & Ploen", font_size=TS, color=WHITE),
                     Text("2007", font_size=TS, color=WHITE),
                     Text("maximum principle", font_size=TS, color=GREY_B),
                     Text("lossless", font_size=TX, color=SLK)).arrange(DOWN, buff=0.15)
        self.fitw(who, CX1 - P(RHO2, 0)[0] - 0.4)
        who.move_to([(CX1 + P(RHO2, 0)[0]) / 2 + 0.1, -0.5, 0])
        assert who.get_top()[1] < cap.get_bottom()[1] - 0.15 and who.get_bottom()[1] > l_old.get_top()[1] + 0.1
        txt = ("On the edge. A paper from two thousand seven proved it, with the maximum principle. At the "
               "optimum, the thrust magnitude equals gamma. So the relaxed problem solves the original one. That is "
               "called lossless convexification.")
        with self.S(txt, cite="Malyuta Survey §2.3, pp. 20–21, Eq. (38), Fig. 4; Malyuta Tutorial pp. 3, 8") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sd, scale=1.5)], keep=keep2, rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(who[0:3]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(who[3]), Indicate(edges, color=SLK, scale_factor=1.05), run_time=1.2)

        with self.S("In plain words, the relaxed engine may claim more thrust than it delivers. At the optimum, it "
                    "never does.", cite="Malyuta Survey §2.3, pp. 20–21; Malyuta Tutorial p. 8", tone="plain") as t:
            self.seq(t, [(Indicate(wed, color=SET, scale_factor=1.0), 1.5), (Indicate(sd, color=WHITE, scale_factor=1.5), 1.2)])

        cond = VGroup(Text("the proof needs", font_size=TX, color=AC),
                      Text("conditions", font_size=TX, color=AC),
                      Text("checked for a", font_size=TS, color=GREY_B),
                      Text("Mars example", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        self.fitw(cond, CX1 - P(RHO2, 0)[0] - 0.4)
        cond.move_to(who.get_center())
        txt = ("This proof needs conditions on the problem. Malyuta and coauthors check each of them for a Mars "
               "landing example.")
        with self.S(txt, cite="Malyuta Tutorial pp. 46–47") as t:
            self.swap([FadeIn(cond)], keep=keep2 + [sd], rt=0.8)
        with self.S("Fill the hole with a slack. The optimum still sits on the edge, so nothing is lost.",
                    cite="Malyuta Survey §2.3, pp. 20–21", tone="key") as t:
            self.play(Indicate(sd, color=SLK, scale_factor=1.6), run_time=1.5)

    # ==================================================================
    # 3 · New variables: linear dynamics
    # ==================================================================
    def ch_vars(self):
        hd = self.heading("3 · New variables: linear dynamics")
        # a propellant gauge: wet -> dry
        gx, gy0, gh, gw = -4.6, -2.3, 4.2, 1.1
        frame = ok(Rectangle(width=gw, height=gh, color=GREY_B, stroke_width=5).move_to([gx, gy0 + gh / 2, 0]))
        lvl = ValueTracker(1.0)
        dry_h = gh * M_DRY / M_WET

        def fill():
            h = dry_h + (gh - dry_h) * lvl.get_value()
            return ok(Rectangle(width=gw - 0.12, height=h, stroke_width=0, fill_color=SET, fill_opacity=0.55
                                ).move_to([gx, gy0 + h / 2, 0]))
        fl = always_redraw(fill)
        dry = dashed([gx - gw / 2 - 0.15, gy0 + dry_h, 0], [gx + gw / 2 + 0.15, gy0 + dry_h, 0], GREY_B, 4)
        lw = Text("wet", font_size=TS, color=GREY_B).next_to([gx + gw / 2, gy0 + gh, 0], RIGHT, buff=0.25)
        ld = Text("dry", font_size=TS, color=GREY_B).next_to([gx + gw / 2, gy0 + dry_h, 0], RIGHT, buff=0.25)
        mlab = MathTex(r"m(t)", font_size=MS, color=SET).move_to([gx, gy0 + gh + 0.45, 0])
        f0 = MathTex(r"\ddot{\mathbf r}", r"=", r"\mathbf T / m", r"+ \mathbf g", font_size=60).move_to([2.2, 1.7, 0])
        box = ok(SurroundingRectangle(f0[2], color=GC, stroke_width=5, buff=0.1))
        nl = Text("m changes: not linear", font_size=TX, color=GC).move_to([2.2, 0.5, 0])
        txt = ("One problem is left. The acceleration is thrust over mass, and the mass keeps changing as fuel burns. That "
               "ratio of two unknowns is not linear.")
        with self.S(txt, cite="Malyuta Tutorial p. 45, Eq. (97c)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(frame), FadeIn(fl), FadeIn(dry), FadeIn(lw), FadeIn(ld), FadeIn(mlab),
                       FadeIn(f0)], rt=1.0)
            self.at(t, T[1][0])
            self.play(lvl.animate.set_value(LVL_END), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(box), FadeIn(nl), run_time=1.0)
        keepg = [hd, frame, fl, dry, lw, ld, mlab]

        defs = MathTex(r"\mathbf u = \frac{\mathbf T}{m},\quad \sigma = \frac{\Gamma}{m},\quad z = \ln m",
                       font_size=MS).move_to([2.2, 2.0, 0])
        dyn = VGroup(MathTex(r"\ddot{\mathbf r} = \mathbf u + \mathbf g", font_size=MS, color=AC),
                     MathTex(r"\dot z = -\alpha\,\sigma", font_size=MS, color=SET),
                     MathTex(r"\|\mathbf u\| \le \sigma", font_size=MS, color=SLK)).arrange(DOWN, buff=0.35)
        dyn.move_to([2.2, -0.4, 0])
        lin = Text("linear", font_size=TX, color=AC).next_to(dyn[0], RIGHT, buff=0.5)
        self.fitw(defs, 7.6)
        assert defs.get_left()[0] > frame.get_right()[0] + 1.0 and lin.get_right()[0] < CX1
        txt = ("So change variables. Let u be thrust over mass, sigma be gamma over mass, and z the log of the mass. Now "
               "the acceleration is u plus g, which is linear. The rate of z is minus alpha times sigma. And the length "
               "of u stays below sigma.")
        with self.S(txt, cite="Malyuta Tutorial p. 45, Eqs. (98)–(99), (104c)–(104g)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(defs)], keep=keepg, rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dyn[0]), FadeIn(lin), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(dyn[1]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(dyn[2]), run_time=0.8)

        with self.S("So the hard part, the division by the mass, is gone. The mass now lives only in z. And while sigma is "
                    "constant, z falls along a straight line.", cite="Malyuta Tutorial p. 45, Eqs. (98)–(99)",
                    tone="plain") as t:
            self.seq(t, [(Indicate(dyn[0], color=AC, scale_factor=1.1), 1.5), (Indicate(dyn[1], color=SET, scale_factor=1.1), 1.5)])

        q = Text("least fuel: which final z?", font_size=TX, color=AC).move_to([2.2, -2.5, 0])
        with self.S("Here is a question for you. You want the least fuel. Which final z do you want?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=keepg + [defs, dyn, lin], rt=0.8)
        self.wait(QPAUSE)

        zf = MathTex(r"z(t_f) = z(0) - \alpha \int_0^{t_f} \sigma\,dt", font_size=MS).move_to([2.2, 0.9, 0])
        mn = MathTex(r"\Rightarrow\ \min \int_0^{t_f} \sigma\,dt", font_size=MT, color=AC).move_to([2.2, -0.5, 0])
        lg = Text("largest z: most mass left", font_size=TX, color=SET).move_to([2.2, -2.0, 0])
        self.fitw(zf, 7.6)
        txt = ("The largest one. Minimum fuel means the most mass left, so the largest final z. And z falls by alpha "
               "times the integral of sigma. So you minimize the integral of sigma.")
        with self.S(txt, cite="Malyuta Tutorial p. 45, Eq. (99) and text after it") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lg), Indicate(fl, color=SET, scale_factor=1.05)], keep=keepg + [defs], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(zf), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(mn), run_time=1.0)

        bnd = MathTex(r"\rho_1 e^{-z} \le \sigma \le \rho_2 e^{-z}", font_size=MT, color=SLK).move_to([2.2, 1.0, 0])
        tay = VGroup(Text("Taylor polynomials", font_size=TX, color=WHITE),
                     Text("about a reference mass", font_size=TX, color=WHITE),
                     Text("derivations D5 and D6", font_size=TX, color=YELLOW)).arrange(DOWN, buff=0.18)
        self.fitw(tay, 7.0)
        tay.move_to([2.2, -0.75, 0])
        cons = VGroup(Text("conservative, with bounds on z:", font_size=TS, color=SLK),
                      Text("never outside the true limits", font_size=TS, color=SLK)).arrange(DOWN, buff=0.12)
        self.fitw(cons, 7.6)
        cons.move_to([2.2, -2.45, 0])
        txt = ("One catch remains. The thrust bounds become rho times e to the minus z. Malyuta and coauthors replace "
               "these exponentials by Taylor polynomials around a reference mass. Finding them is derivations D five "
               "and D six. Together with bounds on z, the result is conservative. It never allows a thrust outside the "
               "true limits.")
        with self.S(txt, cite="Malyuta Tutorial pp. 45–46, Eqs. (100)–(103), Lemma 2 as cited (D5, D6 withheld)") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=keepg + [defs], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(bnd), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tay[0]), FadeIn(tay[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(tay[2]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(cons), run_time=0.8)
        with self.S("Thrust and slack per unit mass, and the log of the mass, make the dynamics linear.",
                    cite="Malyuta Tutorial p. 45, Eqs. (98)–(99)", tone="key") as t:
            self.play(Indicate(defs, color=AC, scale_factor=1.05), run_time=1.5)

    # ==================================================================
    # 4 · Discretize and solve
    # ==================================================================
    def ch_solve(self):
        hd = self.heading("4 · Discretize and solve")
        # zero-order hold: held vertical input (top) and the exact altitude with the nodes (bottom)
        uh = SOL["u"][1]
        Pu = Plot(-5.6, 5.6, 0.7, 2.0, 0, T_STAR, 0, 1.15 * uh.max())
        Ph = Plot(-5.6, 5.6, -2.55, -0.25, 0, T_STAR, 0, 1600)
        stair = []
        for k in range(N):
            stair += [Pu(TT[k], uh[k]), Pu(TT[k] + SOL["dt"], uh[k])]
        st = polyline(stair, AC, 6)
        hc = polyline([Ph(t_, p_[1]) for t_, p_ in zip(FT, FP)], LC, 6)
        nd = VGroup(*[Dot(Ph(k * SOL["dt"], X[1, k]), radius=0.07, color=SET) for k in range(0, N + 1)])
        axu, axh = Pu.axes(zero=False), Ph.axes(zero=False)
        lu = Text("held input (vertical)", font_size=TS, color=AC).move_to([2.6, 2.5, 0])
        lh = Text("altitude", font_size=TS, color=WHITE).move_to([4.8, -1.5, 0])
        ln_ = Text("N = 40 steps", font_size=TS, color=GREY_B).move_to([-3.6, 2.5, 0])
        ex = Text("nodes: exact", font_size=TX, color=SET).move_to([-3.9, -1.9, 0])
        _hp = np.array([Ph(t_, p_[1]) for t_, p_ in zip(FT, FP)])
        _sp = np.array(stair)
        assert _sp[:, 1].max() < min(lu.get_bottom()[1], ln_.get_bottom()[1]) - 0.15
        _a = _hp[(_hp[:, 0] > lh.get_left()[0] - 0.2) & (_hp[:, 0] < lh.get_right()[0] + 0.2)]
        assert _a[:, 1].max() < lh.get_bottom()[1] - 0.15
        _b = _hp[(_hp[:, 0] > ex.get_left()[0] - 0.2) & (_hp[:, 0] < ex.get_right()[0] + 0.2)]
        assert _b[:, 1].min() > ex.get_top()[1] + 0.15
        txt = ("Now make it finite. Split the flight into N equal steps, and hold u and sigma constant on each step. "
               "That is a zero order hold. Then the discrete steps are exact at the nodes.")
        with self.S(txt, cite="lesson m09 L3; Malyuta Tutorial p. 30") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axu), FadeIn(axh), FadeIn(ln_)], rt=1.0)
            self.at(t, T[1][0] + 1.0)
            self.play(Create(st), FadeIn(lu), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(hc), FadeIn(lh), run_time=1.5)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[FadeIn(d) for d in nd], lag_ratio=0.04), FadeIn(ex), run_time=1.5)

        ab = VGroup(MathTex(r"\mathbf x_{k+1} = A\,\mathbf x_k + B\,\mathbf w_k", font_size=MS),
                    Text("find A and B yourself", font_size=TS, color=YELLOW)).arrange(DOWN, buff=0.15)
        nodes = VGroup(Text("constraints at the nodes only", font_size=TS, color=WHITE),
                       Text("more nodes: less clipping", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        ab.move_to([-3.3, -2.0, 0])
        nodes.move_to([3.3, -2.0, 0])
        txt = ("Find the two matrices of each step yourself, in the notebook. Constraints hold at the nodes only. Between "
               "nodes, the path can cut a little through a constraint. More nodes reduce that.")
        with self.S(txt, cite="lesson m09 L3; Malyuta Tutorial p. 52") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ab)], keep=[hd, axu, st, lu, ln_], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nodes[0]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(nodes[1]), run_time=0.8)
        tut = Text("Mars example of Malyuta et al.: ZOH, Δt = 1 s", font_size=TS, color=SET)
        self.fitw(tut, CX1 - CX0 - 0.4)
        tut.move_to([0, -0.5, 0])
        with self.S("Malyuta and coauthors use this same method for their own Mars example, with a zero order hold and "
                    "one second steps.", cite="Malyuta Tutorial p. 47") as t:
            self.seq(t, [(FadeIn(tut), 1.0)])

        # the example: trajectory (left) and the vehicle (right)
        s = 5.4 / 2300.0
        W = World([CX0 + 0.55, -2.45, 0], s)
        gnd = self.ground(W, CX0 + 0.1, LBOX[1])
        tgt = self.target_mark(W([0, 0]))
        xm = 2300.0
        cone = dashed(W([0, 0]), W([xm, np.tan(GS_DEG * D2R) * xm]), CONE, 5)
        cl = Text("glide slope 30°", font_size=TS, color=CONE).move_to(W([1700, 620]) + np.array([0.35, -0.45, 0]))
        ldr = lander(W(R0) + 0.06 * UP, 0, 0.8)
        path = polyline([W(p_) for p_ in FP], LC, 6)
        _pp = np.array([W(p_) for p_ in FP])
        assert _pp[:, 1].max() < CY1 and _pp[:, 0].max() < LBOX[1]
        for xs_ in np.linspace(cl.get_left()[0], cl.get_right()[0], 20):
            _wx = (xs_ - W([0, 0])[0]) / s
            if 0 <= _wx <= xm:
                assert cl.get_top()[1] < W([_wx, np.tan(GS_DEG * D2R) * _wx])[1] - 0.1
        assert cl.get_bottom()[1] > W([0, 0])[1] + 0.15
        def pair(a_, b_, col=WHITE):
            return VGroup(MathTex(a_, font_size=MS, color=col), MathTex(b_, font_size=MS, color=col)).arrange(RIGHT, buff=0.3)
        veh = VGroup(Text("Mars lander (Malyuta et al.)", font_size=TS, color=GREY_B),
                     pair(r"m_{wet} = 1905\ \mathrm{kg}", r"m_{dry} = 1505\ \mathrm{kg}"),
                     pair(r"I_{sp} = 225\ \mathrm{s}", r"g = 3.71\ \mathrm{m/s^2}"),
                     pair(r"\rho_1 = 4.971\ \mathrm{kN}", r"\rho_2 = 13.258\ \mathrm{kN}", SET),
                     Text("start (ours):", font_size=TS, color=GREY_B),
                     MathTex(r"\mathbf r = (2000,\ 1500)\ \mathrm{m}", font_size=MS),
                     MathTex(r"\mathbf v = (40,\ -30)\ \mathrm{m/s}", font_size=MS)).arrange(DOWN, buff=0.18)
        self.fitw(veh, CX1 - 0.0 - 0.05)
        veh.move_to([CX1 - 0.05 - veh.width / 2, 0.0, 0])
        assert veh.get_left()[0] > cl.get_right()[0] + 0.15 and veh.get_left()[0] > W([xm, 0])[0] + 0.15
        assert f"{RHO1 / 1000:.3f}" == "4.971" and f"{RHO2 / 1000:.3f}" == "13.258"
        txt = ("Now everything is a second order cone program. Let's solve one. The vehicle is the Mars lander from "
               "Malyuta and coauthors, with a thrust between about five and thirteen kilonewtons. The start is our own. "
               "Two kilometers out, one and a half up, moving away at forty meters per second, and sinking at thirty.")
        with self.S(txt, cite="Malyuta Tutorial pp. 45–47, Problem (104), Eq. (108); start: computed example") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gnd), FadeIn(tgt), Create(cone), FadeIn(cl)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(veh[0:4]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(veh[4:]), FadeIn(ldr), run_time=1.0)
        keep4 = [hd, gnd, tgt, cone, cl, ldr]

        q = Text("thrust magnitude: shape?", font_size=TX, color=AC)
        self.fitw(q, RW - 0.2)
        q.move_to([RX, 0.3, 0])
        with self.S("Before I show it. What shape will the thrust magnitude have?", tone="question") as t:
            self.swap([FadeIn(q)], keep=keep4, rt=0.8)
        self.wait(PAUSE)

        Pt = Plot(0.85, 6.0, -2.2, 1.7, 0, T_STAR, 0, 15000)
        axt = Pt.axes(zero=False)
        tstep = []
        for k in range(N):
            tstep += [Pt(TT[k], T_N[k]), Pt(TT[k] + SOL["dt"], T_N[k])]
        tc = polyline(tstep, AC, 7)
        b2 = dashed(Pt(0, RHO2), Pt(T_STAR, RHO2), GREY_B, 4)
        b1 = dashed(Pt(0, RHO1), Pt(T_STAR, RHO1), GREY_B, 4)
        l2 = MathTex(r"\rho_2", font_size=MS, color=GREY_B).next_to(Pt(0, RHO2), LEFT, buff=0.15)
        l1 = MathTex(r"\rho_1", font_size=MS, color=GREY_B).next_to(Pt(0, RHO1), LEFT, buff=0.15)
        lt = MathTex(r"\|\mathbf T\|", font_size=MS, color=AC).move_to([RX - 1.3, 2.45, 0])
        mmm = Text("max · min · max", font_size=TX, color=AC).move_to([RX + 1.0, 2.45, 0])
        txt = ("Max, min, max. Full thrust, then minimum thrust, then full thrust again. The thrust stays on its bounds, "
               "except for brief switches. Researchers proved this shape optimal for point mass landing.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 33, Fig. 11 (p. 34); Malyuta Tutorial pp. 44, 47") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(path), FadeIn(axt), FadeIn(b1), FadeIn(b2), FadeIn(l1), FadeIn(l2), FadeIn(lt)],
                      keep=keep4, rt=1.5)
            self.play(Create(tc), run_time=2.5)
            self.at(t, T[1][0])
            self.play(FadeIn(mmm), run_time=0.8)
        keep5 = keep4 + [path, axt, b1, b2, l1, l2, lt, tc, mmm]

        touch = VGroup(*[Dot(W(X[:2, k]), radius=0.12, color=YELLOW, stroke_color=WHITE, stroke_width=3)
                         for k in GS_ACTIVE])
        c1, c2 = W(X[:2, GS_FIRST].mean(axis=1)), W(X[:2, GS_ACTIVE[GS_ACTIVE > N / 2]].mean(axis=1))
        tl1 = Text("contact 1", font_size=TS, color=YELLOW).move_to([-3.2, 1.0, 0])
        tl2 = Text("contact 2", font_size=TS, color=YELLOW).move_to([-5.0, -0.72, 0])
        ld1 = dashed(tl1.get_right() + 0.1 * RIGHT, c1 + 0.15 * LEFT, YELLOW, 4)
        ld2 = dashed(tl2.get_bottom() + 0.08 * DOWN, c2 + 0.18 * UP, YELLOW, 4)
        for lab_ in (tl1, tl2):
            _q = np.array([W(p_) for p_ in FP])
            _q = _q[(_q[:, 0] > lab_.get_left()[0] - 0.15) & (_q[:, 0] < lab_.get_right()[0] + 0.15)]
            assert _q[:, 1].max() < lab_.get_bottom()[1] - 0.12 or _q[:, 1].min() > lab_.get_top()[1] + 0.12
        assert tl1.get_right()[0] < ldr.get_left()[0] - 0.1 or tl1.get_bottom()[1] > ldr.get_top()[1] + 0.1
        touch.add(tl1, tl2, ld1, ld2)
        chk = VGroup(MathTex(r"\|\mathbf T\| = \Gamma\ \text{at every node}", font_size=MS, color=SLK))
        self.fitw(chk, RW - 0.2)
        chk.move_to([RX, -2.75, 0])
        txt = ("Now the slack check. At every node, the thrust magnitude equals gamma, to a hundredth of a newton. The path "
               "touches the glide slope cone early in the flight, and again near the end.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=keep5, rt=0.5)
            self.at(t, T[1][0])
            self.play(FadeIn(chk), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(touch), run_time=1.0)

        egc = polyline([Pt(t_, v_) for t_, v_ in zip(E_T[::10], E_THR[::10])], EGC, 6)
        lab_e = Text("lesson 2: minimum energy", font_size=TS, color=EGC)
        self.fitw(lab_e, RW - 0.2)
        lab_e.move_to([RX, -2.75, 0])
        with self.S("Time for a quick check. Does the minimum energy law of lesson two stay within these limits?",
                    tone="question") as t:
            self.swap([Create(egc), FadeIn(lab_e)], keep=keep5 + [touch], rt=1.5)
        self.wait(QPAUSE)
        nob = polyline([Pt(E_T[i_], E_THR[i_]) for i_ in I_EOUT], GC, 11)
        txt = ("No. With the same flight time, its smooth thrust starts above the maximum. Closed form polynomial guidance "
               "cannot handle many such constraints.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 32–33; computed") as t:
            T = self.sent_times(t, txt)
            self.play(Create(nob), run_time=1.0)
            self.play(Indicate(egc, color=GC, scale_factor=1.0), run_time=1.2)
        with self.S("Hold the inputs, impose the cones at the nodes, and one solver call gives the minimum fuel path.",
                    cite="Malyuta Tutorial pp. 3, 45–47", tone="key") as t:
            self.swap([FadeOut(egc), FadeOut(nob), FadeOut(lab_e)], keep=keep5 + [touch], rt=0.8)
            self.play(Indicate(tc, color=AC, scale_factor=1.0), run_time=1.5)

    # ==================================================================
    # 5 · Search the time of flight
    # ==================================================================
    def ch_tof(self):
        hd = self.heading("5 · Search the time of flight")
        fx = VGroup(Text("inside the cone program:", font_size=TX, color=GREY_B),
                    MathTex(r"t_f\ \text{is fixed}", font_size=MT, color=AC)).arrange(DOWN, buff=0.3).move_to([0, 1.2, 0])
        sh = VGroup(Text("too short:", font_size=TX, color=GC),
                    Text("no solution, infeasible", font_size=TX, color=GC)).arrange(DOWN, buff=0.2).move_to([0, -1.2, 0])
        txt = ("One number is still fixed inside the program, the final time. Too short, and the problem has no "
               "solution. The solver reports it as infeasible.")
        with self.S(txt, cite="lesson m09 L3; Malyuta Survey §2.3, p. 20") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fx)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(sh), run_time=1.0)

        q = Text("fuel versus final time: what shape?", font_size=TX, color=AC).move_to([0, -2.6, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        with self.S("Here is a question for you. How does the fuel change as the final time grows?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, fx, sh], rt=0.8)
        self.wait(PAUSE)

        P = Plot(-5.0, 5.2, -2.3, 1.9, 42, 92, 230, 300)
        axes = P.axes(zero=False)
        ticks = VGroup()
        for tv in (50, 60, 70, 80, 90):
            ticks.add(ok(Line(P(tv, 230) + 0.12 * DOWN, P(tv, 230) + 0.12 * UP, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(tv), font_size=MS, color=GREY_B).next_to(P(tv, 230), DOWN, buff=0.22))
        for fv in (250, 275):
            ticks.add(ok(Line(P(42, fv) + 0.12 * LEFT, P(42, fv) + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(fv), font_size=MS, color=GREY_B).next_to(P(42, fv), LEFT, buff=0.2))
        xl = MathTex(r"t_f\ (\mathrm{s})", font_size=MS, color=GREY_B).next_to(P(92, 230), UP, buff=0.3)
        yl = MathTex(r"\text{fuel (kg)}", font_size=MS, color=AC).next_to(P(42, 300), RIGHT, buff=0.4)
        sel = FEAS & (FUEL <= 300)
        pts = [P(a_, b_) for a_, b_ in zip(TF_GRID[sel], FUEL[sel])]
        curve = polyline(pts, AC, 7)
        dots = VGroup(*[Dot(p_, radius=0.08, color=AC) for p_ in pts])
        bad = ok(Rectangle(width=P(TF_EDGE, 230)[0] - P(42, 230)[0], height=P(42, 290)[1] - P(42, 230)[1],
                           stroke_width=0, fill_color=GC, fill_opacity=0.25).move_to((P(42, 230) + P(TF_EDGE, 290)) / 2))
        nb = Text("no solution", font_size=TS, color=GC).rotate(PI / 2).move_to(bad.get_center())
        TG, FG = TF_GRID[I_G], FUEL[I_G]
        dmin = Dot(P(TG, FG), radius=0.12, color=WHITE)
        lmin = MathTex(rf"{TG:.0f}\ \mathrm{{s}}:\ {FG:.0f}\ \mathrm{{kg}}", font_size=MS).move_to(
            [P(TG, 0)[0] + 0.6, 0.0, 0])
        lml = dashed(P(TG, FG) + 0.15 * UP, lmin.get_bottom() + 0.1 * DOWN, GREY_B, 4)
        assert f"{FG:.0f}" == "243" and f"{TG:.0f}" == "56"
        _cv = np.array(pts)
        _cv = _cv[(_cv[:, 0] > lmin.get_left()[0] - 0.3) & (_cv[:, 0] < lmin.get_right()[0] + 0.3)]
        assert _cv[:, 1].max() < lmin.get_bottom()[1] - 0.15 and lmin.get_top()[1] < yl.get_bottom()[1] - 0.1
        assert yl.get_top()[1] < CY1 and nb.height < bad.height - 0.3
        txt = "Let's compute it, solving once every two seconds. Below about forty eight seconds, the problem has no solution."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl), FadeIn(yl)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.1), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bad), FadeIn(nb), run_time=0.8)
        txt = "The fuel falls to a minimum near fifty six seconds, about two hundred forty three kilograms. Then it rises again."
        with self.S(txt) as t:
            self.play(Create(curve), FadeIn(dmin), Create(lml), FadeIn(lmin), run_time=1.5)

        ta_, tb_ = 76.0, 86.0
        fa_, fb_ = FUEL[TF_GRID == ta_][0], FUEL[TF_GRID == tb_][0]
        slope = (fb_ - fa_) / (tb_ - ta_)
        burn = ALPHA * RHO1
        assert abs(slope - burn) / burn < 0.03 and f"{slope:.1f}" == "2.2" and f"{burn:.2f}" == "2.25"
        tri = VGroup(dashed(P(ta_, fa_), P(tb_, fa_), GREY_B), dashed(P(tb_, fa_), P(tb_, fb_), GREY_B))
        sl = VGroup(MathTex(rf"+{slope:.1f}\ \mathrm{{kg/s}}", font_size=MS, color=AC),
                    MathTex(rf"\alpha\rho_1 = {burn:.2f}\ \mathrm{{kg/s}}", font_size=MS, color=SET)).arrange(DOWN, buff=0.2)
        sl.move_to([3.4, -0.68, 0])
        assert sl.get_bottom()[1] > xl.get_top()[1] + 0.15 or sl.get_right()[0] < xl.get_left()[0] - 0.15
        _cv2 = np.array(pts)
        _cv2 = _cv2[(_cv2[:, 0] > sl.get_left()[0] - 0.2) & (_cv2[:, 0] < sl.get_right()[0] + 0.2)]
        assert _cv2[:, 1].min() > sl.get_top()[1] + 0.1 and sl.get_bottom()[1] > P(42, 230)[1] + 0.15
        txt = ("Why does it climb for long flights? The engine can never switch off. So every extra second burns at least "
               "the minimum thrust. Here the fuel grows by about two point two kilograms per second, close to that "
               "minimum burn rate.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 33, Eqs. (63c)–(63d); computed", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.at(t, T[1][0])
            self.play(Create(tri), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(sl), run_time=1.0)

        # golden-section search on the best bracket (zoom)
        Pz = Plot(-5.0, 5.2, -2.3, 1.7, 53.5, 58.5, ZOOM_F.min() - 0.35, ZOOM_F.max() + 0.1)
        axz = Pz.axes(zero=False)
        tz = VGroup()
        for tv in (54, 56, 58):
            tz.add(ok(Line(Pz(tv, Pz.v0) + 0.12 * DOWN, Pz(tv, Pz.v0) + 0.12 * UP, color=GREY_B, stroke_width=4)))
            tz.add(MathTex(str(tv), font_size=MS, color=GREY_B).next_to(Pz(tv, Pz.v0), DOWN, buff=0.22))
        cz = polyline([Pz(a_, b_) for a_, b_ in zip(ZOOM_T, ZOOM_F)], AC, 6)
        cz.set_stroke(opacity=0.45)
        zl = Text("zoom: 54 to 58 s", font_size=TS, color=GREY_B).move_to([-2.9, 2.45, 0])
        cnt = ValueTracker(2)
        cnt_t = always_redraw(lambda: Text(f"solves: {int(round(cnt.get_value()))}", font_size=TX, color=WHITE
                                           ).move_to([3.4, 2.45, 0]))

        def band(a, b):
            return ok(Rectangle(width=Pz(b, 0)[0] - Pz(a, 0)[0], height=0.3, stroke_width=0, fill_color=SET,
                                fill_opacity=0.6).move_to([(Pz(a, 0)[0] + Pz(b, 0)[0]) / 2, -2.05, 0]))
        a0, b0, ev0 = GOLD_HIST[0]
        br = band(a0, b0)
        evd = VGroup(*[Dot(Pz(x_, f_), radius=0.1, color=WHITE) for x_, f_ in ev0])
        txt = ("Malyuta and coauthors note that the fuel is unimodal in the final time, so they use a golden section "
               "search. Start from the best bracket of the coarse grid. Each step costs one full solve, and the bracket "
               "shrinks. Nine solves pin the minimum near fifty five and a half seconds.")
        with self.S(txt, cite="Malyuta Tutorial p. 47 (golden search; unimodal, citing Blackmore et al. 2010); "
                              "lesson m09 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axz), FadeIn(tz), Create(cz), FadeIn(zl)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(br), FadeIn(evd), FadeIn(cnt_t), run_time=1.0)
            self.at(t, T[2][0])
            steps = GOLD_HIST[1:]
            old_d = list(evd)
            room = max(0.6, (t.start + T[3][0] - self.renderer.time - 0.2) / len(steps))
            for a_, b_, ev in steps:
                nd_ = Dot(Pz(ev[0][0], ev[0][1]), radius=0.07, color=WHITE)
                self.play(Transform(br, band(a_, b_)), FadeIn(nd_), cnt.animate.set_value(cnt.get_value() + 1),
                          *[o.animate.scale_to_fit_width(0.08).set_color(GREY_B) for o in old_d], run_time=min(1.2, room))
                old_d.append(nd_)
            assert int(round(cnt.get_value())) == N_GOLD
        with self.S("Search the final time outside the solver. Every point on that curve is a full convex solve.",
                    cite="lesson m09 L3; Malyuta Tutorial p. 47", tone="key") as t:
            self.play(Indicate(cnt_t, color=AC, scale_factor=1.2), run_time=1.5)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 3), CY1 - ch * (i // 3 + 1)) for i in range(5)]
        cells[3] = (CX0 + cw * 0.5, cells[3][1])
        cells[4] = (CX0 + cw * 1.5, cells[4][1])
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: ring with the average in the hole
        c = mid(0)
        ro = 1.05
        g = VGroup(self.ring(c, ro, axes=False),
                   dashed(c + ro / RING_OUT * V_LEN * dirv(V_ANG[0]), c + ro / RING_OUT * V_LEN * dirv(V_ANG[1]), WHITE, 4),
                   Dot(c + ro / RING_OUT * np.array([MID[0], MID[1], 0]), radius=0.09, color=GC))
        out.append(VGroup(g, cap(0, Text("a ring with a hole", font_size=TS))))
        # 2: the wedge with green edges
        c = mid(1)
        P, wed, edges, tb, old = self.wedge_pic(c + np.array([0, -0.9, 0]), 0.125)
        for e in edges:
            e.set_stroke(width=6)
        out.append(VGroup(VGroup(wed, edges, tb, old), cap(1, Text("slack: on the edge", font_size=TS))))
        # 3: linear dynamics
        c = mid(2)
        out.append(VGroup(VGroup(MathTex(r"\ddot{\mathbf r} = \mathbf u + \mathbf g", font_size=MS, color=AC).move_to(c + 0.4 * UP),
                                 MathTex(r"\dot z = -\alpha\,\sigma", font_size=MS, color=SET).move_to(c + 0.45 * DOWN)),
                          cap(2, MathTex(r"\mathbf u,\ \sigma,\ z = \ln m", font_size=MS))))
        # 4: max-min-max
        c = mid(3)
        Pt = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.9, c[1] + 0.9, 0, T_STAR, 0, 14000)
        stp = []
        for k in range(N):
            stp += [Pt(TT[k], T_N[k]), Pt(TT[k] + SOL["dt"], T_N[k])]
        out.append(VGroup(VGroup(polyline(stp, AC, 5), dashed(Pt(0, RHO1), Pt(T_STAR, RHO1), GREY_B, 4),
                                 dashed(Pt(0, RHO2), Pt(T_STAR, RHO2), GREY_B, 4)),
                          cap(3, Text("max · min · max", font_size=TS))))
        # 5: fuel versus final time
        c = mid(4)
        Pf = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.9, c[1] + 0.9, 42, 92, 230, 300)
        sel = FEAS & (FUEL <= 300)
        out.append(VGroup(VGroup(polyline([Pf(a_, b_) for a_, b_ in zip(TF_GRID[sel], FUEL[sel])], AC, 5),
                                 Dot(Pf(T_STAR, FUEL_STAR), radius=0.09, color=WHITE),
                                 ok(Rectangle(width=Pf(TF_EDGE, 0)[0] - Pf(42, 0)[0], height=1.8, stroke_width=0,
                                              fill_color=GC, fill_opacity=0.25).move_to(
                                     [(Pf(42, 0)[0] + Pf(TF_EDGE, 0)[0]) / 2, c[1], 0]))),
                          cap(4, Text("final-time search", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("First, the thrust ring has a hole, so it is not convex. A slack fills the hole, and the optimum stays on the edge. "
               "New variables make the dynamics linear. A zero order hold and one cone program give a max, min, max "
               "thrust. And the final time is a search outside the solver.")
        with self.S(txt, cite="Malyuta Survey §2.3, pp. 20–21; §3.1, p. 33; Malyuta Tutorial pp. 45–47",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=GC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=AC),
                     Text("three functions  ·  gnclab check m09.L3", font_size=TX, color=GREY_B),
                     Text("then derive D5 and D6 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the three functions, and run the lesson check. Then derive "
                    "D five and D six on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
