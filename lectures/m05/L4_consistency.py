"""m05.L4 - Tuning, consistency and smoothing (animated lecture).

Built on the approved M01 lectures and M05 L1-L3 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M05):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration uses
  (asserted below): the whitening of an error cloud, the NEES histogram of a two-state error, the
  Monte Carlo average NEES of a constant-velocity tracker with the right Q, Q / 4 and 4 Q and its
  95 % band, the time-averaged NIS and the innovation autocorrelation of one long run, the weights of
  past measurements, the divergence run with Q / 1000, the attitude information of one measured
  vector, and filter versus smoother on one track;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m05.py, lesson m05 L4): the lecture never computes a NEES value from a
given error and covariance (drill g_nees_2d: the error picture has no numbers; only the ratio "four
times" for a covariance four times smaller is shown), never gives the degrees of freedom of a SUM of
NEES over runs (drill g_nees_dof; the lesson's own band for n = 2, M = 100 is shown, as in the lesson),
never states the rank of any of the drill's observability cases (g_obs_rank; the example is the
attitude from one vector of M&C 5.6.1, not a rank count), never shows the scalar Riccati equation, a
steady-state variance or gain (derivation D7, drill g_riccati: the fading-memory bars carry no
numbers), and never works a scalar RTS step with numbers (drill g_rts_scalar). It does not answer the
"Check yourself" questions as such (no "NEES of 10" case: the mis-tuned filters use Q / 4 and 4 Q) and
does not say how the grader checks the smoother. Inside this file, the smoothed track is computed by
conditioning the joint Gaussian of the whole track on all measurements (no RTS recursion in the code);
the forward filter is the Lesson 2 filter.

Course conventions (lesson m05 L4): e_k = x_k - x_hat_k, NEES eps_k = e_k^T P_k^-1 e_k; innovation nu,
covariance S, NIS = nu^T S^-1 nu; observability matrix O = [H; H F; ...; H F^(n-1)]; RTS with C_k
(M&C write script K_k). Every cited narration block is listed in L4_consistency.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import quad_vec
from scipy.linalg import expm
from scipy.stats import chi2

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
LW = LBOX[1] - LBOX[0]


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
TRUE_C = WHITE                    # true state, errors
EC = YELLOW                       # the right tuning, highlights, the smoother
NC = GREY_B                       # axes, captions
BC = "#58c4dd"                    # measurements, innovations, the filter, Q too large
BAD = RED                         # overconfident, divergence
OKC = GREEN                       # the chi-square band

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
I2 = np.eye(2)

# the constant-velocity tracker of the lesson notebook: dt = 1 s, white acceleration of density q = 0.1,
# position measured with variance 1, P0 = diag(10, 1)
A_C = np.array([[0.0, 1.0], [0.0, 0.0]])
G_C = np.array([[0.0], [1.0]])
F_CV = expm(A_C * 1.0)
Q_TRUE_PSD = 0.1


def qd_cv(q):
    """Discrete process noise from the lesson-3 integral (numerical quadrature; never shown)."""
    return quad_vec(lambda s: expm(A_C * s) @ G_C @ G_C.T * q @ expm(A_C.T * s), 0.0, 1.0,
                    epsabs=1e-13, epsrel=1e-12)[0]


Q_TRUE = qd_cv(Q_TRUE_PSD)
H_CV = np.array([[1.0, 0.0]])
R_CV = np.array([[1.0]])
P0_CV = np.diag([10.0, 1.0])


def kf(Z, Qf):
    """The Lesson 2 filter (forward pass): states 0..N, covariances, innovations, S."""
    x, P = np.zeros(2), P0_CV.copy()
    xs, Ps, nus, Ss = [x], [P], [], []
    for z in Z:
        xm, Pm = F_CV @ x, F_CV @ P @ F_CV.T + Qf
        S = H_CV @ Pm @ H_CV.T + R_CV
        K = Pm @ H_CV.T @ np.linalg.inv(S)
        nu = z - H_CV @ xm
        x, P = xm + K @ nu, (I2 - K @ H_CV) @ Pm
        xs.append(x); Ps.append(P); nus.append(nu); Ss.append(S)
    return np.array(xs), np.array(Ps), np.array(nus), np.array(Ss)


def simulate(rng, N):
    L0, LQ = np.linalg.cholesky(P0_CV), np.linalg.cholesky(Q_TRUE)
    x = L0 @ rng.standard_normal(2)
    X, Z = [x], []
    for _ in range(N):
        x = F_CV @ x + LQ @ rng.standard_normal(2)
        X.append(x)
        Z.append(H_CV @ x + rng.standard_normal(1))
    return np.array(X), np.array(Z)


def nees(E, P):
    """e^T P^-1 e with a linear solve, for stacked errors E (k, n) and covariances P (k, n, n)."""
    return np.einsum("ki,ki->k", E, np.linalg.solve(P, E[..., None])[..., 0])


def isqrt(P):
    w, V = np.linalg.eigh(P)
    return V @ np.diag(1 / np.sqrt(w)) @ V.T


# chapter 1: one error, one covariance; the same error with a covariance four times smaller
P_E = np.array([[1.6, 0.7], [0.7, 0.9]])
E_1 = np.array([1.25, -0.35])
NEES_BIG = float(nees(E_1[None], P_E[None])[0])
NEES_SMALL = float(nees(E_1[None], (P_E / 4)[None])[0])
assert NEES_BIG < 4.0 < NEES_SMALL                                         # inside 2 sigma, outside 2 sigma
assert abs(NEES_SMALL / NEES_BIG - 4.0) < 1e-12                            # "four times larger"
_rng1 = np.random.default_rng(3)
CLOUD1 = _rng1.standard_normal((300, 2)) @ np.linalg.cholesky(P_E).T       # errors e ~ N(0, P)
W1 = isqrt(P_E)
WCLOUD1 = CLOUD1 @ W1.T                                                    # b = P^-1/2 e
assert abs(np.cov(WCLOUD1.T) - I2).max() < 0.2                             # the cloud becomes round
assert np.allclose(nees(CLOUD1, np.repeat(P_E[None], 300, 0)), (WCLOUD1 ** 2).sum(1))   # NEES = b^T b
_rng1b = np.random.default_rng(4)
NEES_SAMP = nees(_rng1b.standard_normal((4000, 2)) @ np.linalg.cholesky(P_E).T, np.repeat(P_E[None], 4000, 0))
NEES_MEAN = float(NEES_SAMP.mean())
assert abs(NEES_MEAN - 2.0) < 0.08 and f"{NEES_MEAN:.2f}" == "1.97"        # "scatters around two"
HB = 0.5
HIST_EDGES = np.arange(0.0, 10.0 + HB / 2, HB)
HIST = np.histogram(NEES_SAMP, HIST_EDGES)[0] / (len(NEES_SAMP) * HB)       # density
PDF_X = np.linspace(0.0, 10.0, 101)
PDF_Y = chi2.pdf(PDF_X, 2)
assert np.abs(HIST - chi2.pdf(HIST_EDGES[:-1] + HB / 2, 2)).max() < 0.03   # histogram fits chi-square(2)

# chapter 2: 100 Monte Carlo runs of 50 steps; filters with the right Q, Q / 4 and 4 Q
M_MC, N_MC, N_ST = 100, 50, 2
LO, HI = chi2.ppf(0.025, M_MC * N_ST) / M_MC, chi2.ppf(0.975, M_MC * N_ST) / M_MC
assert f"{LO:.2f}" == "1.63" and f"{HI:.2f}" == "2.41"                    # the lesson's band
_rng2 = np.random.default_rng(7)
RUNS = [simulate(_rng2, N_MC) for _ in range(M_MC)]
ANEES, ONE_NEES = {}, {}
for _r in (1.0, 0.25, 4.0):
    _ne = np.array([nees(X - kf(Z, qd_cv(Q_TRUE_PSD * _r))[0], kf(Z, qd_cv(Q_TRUE_PSD * _r))[1]) for X, Z in RUNS])
    ANEES[_r] = _ne.mean(0)
    ONE_NEES[_r] = _ne
_in = (ANEES[1.0] >= LO) & (ANEES[1.0] <= HI)
assert _in.mean() > 0.9 and _in.sum() == 50                                                  # "stays inside at almost every step"
assert np.mean(ANEES[0.25][5:] > HI) > 0.95 and np.mean(ANEES[4.0][5:] < LO) > 0.95   # above / below
YMAX2 = 6.5
assert ANEES[0.25].max() < YMAX2 - 0.2

# chapter 3: one long run (600 steps), right Q and Q / 100; NIS time average and innovation autocorrelation
_rng3 = np.random.default_rng(3)
X3, Z3 = simulate(_rng3, 600)
SKIP3 = 50
LAGS = np.arange(1, 9)


def acorr(Qf):
    _, _, nus, Ss = kf(Z3, Qf)
    w = (nus[:, 0] / np.sqrt(Ss[:, 0, 0]))[SKIP3:]
    w0 = w - w.mean()
    return np.array([np.dot(w0[:-l], w0[l:]) / np.dot(w0, w0) for l in LAGS]), \
        float(np.mean(nus[SKIP3:, 0] ** 2 / Ss[SKIP3:, 0, 0]))


AC_OK, NIS_OK = acorr(Q_TRUE)
AC_BAD, NIS_BAD = acorr(qd_cv(Q_TRUE_PSD / 100))
AC_BAND = 2 / np.sqrt(600 - SKIP3)
assert np.all(np.abs(AC_OK) < AC_BAND)                                     # white: every lag near zero
assert AC_BAD[0] > 0.8 and np.all(AC_BAD > 0.35)                           # strongly correlated
assert f"{NIS_OK:.2f}" == "0.96"                                           # time average, m = 1

# chapter 4a: fading memory, scalar random walk (q = 0.1, r = 1, p0 = 10): weight of each past measurement
# in the estimate after 30 measurements (linearity: one unit measurement at a time). Bars only, no numbers.
N_W = 30


def rw_weights(q):
    w = []
    for j in range(N_W):
        x, p = 0.0, 10.0
        for k in range(N_W):
            p = p + q
            g = p / (p + 1.0)
            x = x + g * ((1.0 if k == j else 0.0) - x)
            p = (1 - g) * p
        w.append(x)
    return np.array(w)


W_OK = rw_weights(0.1)
W_SMALL = rw_weights(1e-4)
assert np.all(np.diff(W_OK) > 0) and W_OK[-1] > 10 * W_OK[0]               # recent data count most
assert W_SMALL.max() / W_SMALL.min() < 1.6 and np.all(W_SMALL > 0)         # old data count almost as much
assert abs(W_OK.sum() - 1) < 0.01 and abs(W_SMALL.sum() - 1) < 0.3

# chapter 4b: divergence, one run of 150 steps; right Q versus Q / 1000
_rng4 = np.random.default_rng(40)
X4, Z4 = simulate(_rng4, 150)
_xs, _Ps = kf(Z4, Q_TRUE)[:2]
E4_OK, B4_OK = X4[:, 0] - _xs[:, 0], 2 * np.sqrt(_Ps[:, 0, 0])
_xs, _Ps = kf(Z4, qd_cv(Q_TRUE_PSD / 1000))[:2]
E4_BAD, B4_BAD = X4[:, 0] - _xs[:, 0], 2 * np.sqrt(_Ps[:, 0, 0])
assert np.mean(np.abs(E4_OK) > B4_OK) < 0.1                                # right Q: inside its band
assert np.mean(np.abs(E4_BAD[20:]) > B4_BAD[20:]) > 0.9                    # Q / 1000: far outside
assert np.abs(E4_BAD).max() > 10.0 and B4_BAD[-1] < 1.0                    # "more than ten" / "less than one"
assert np.abs(E4_BAD[1:15]).max() < 3.0                                    # small at first, then it grows
YMAX4 = 12.0
assert np.abs(E4_BAD).max() < YMAX4 and B4_OK[1] < YMAX4

# chapter 4c: attitude from one measured vector b (M&C Eq. 5.140): information sigma^-2 (I - b b^T) per
# measurement, prior P0 = I, sigma = 0.5; without and with a random-walk process noise q = 0.02 per step
B_VEC = np.array([0.0, 0.0, 1.0])
SIG_M = 0.5
FI = (np.eye(3) - np.outer(B_VEC, B_VEC)) / SIG_M ** 2
assert np.allclose(np.linalg.eigvalsh(FI), [0.0, SIG_M ** -2, SIG_M ** -2])   # one zero eigenvalue
assert np.allclose(FI @ B_VEC, 0.0)                                         # ... along b
N_I = 20
Q_RW = 0.02


def info_run(q):
    P, out = np.eye(3), [np.eye(3)]
    for _ in range(N_I):
        Pm = P + q * np.eye(3)
        P = np.linalg.inv(np.linalg.inv(Pm) + FI)
        out.append(P)
    return np.array(out)


PI0, PIQ = info_run(0.0), info_run(Q_RW)
SIG_PERP = np.sqrt(PI0[:, 0, 0])
SIG_PAR0 = np.sqrt(PI0[:, 2, 2])
SIG_PARQ = np.sqrt(PIQ[:, 2, 2])
assert np.allclose(SIG_PAR0, 1.0)                                           # keeps its first value
assert np.all(np.diff(SIG_PERP) < 0) and SIG_PERP[-1] < 0.15                # shrinks
assert np.all(np.diff(SIG_PARQ) > 0)                                        # grows, no measurement stops it
assert np.allclose(SIG_PARQ ** 2, 1.0 + Q_RW * np.arange(N_I + 1))          # linear in time: no bound

# chapter 5: filter versus smoother on one 50-step track. The smoother is computed as the conditional
# mean and covariance of the whole track given ALL measurements (joint Gaussian), the filter at k given
# the measurements up to k; the forward filter must agree with it.
N_S = 50
_rng5 = np.random.default_rng(12)
X5, Z5 = simulate(_rng5, N_S)
_C = [P0_CV]
for _k in range(N_S):
    _C.append(F_CV @ _C[-1] @ F_CV.T + Q_TRUE)
CXX = np.zeros((2 * (N_S + 1), 2 * (N_S + 1)))
for _i in range(N_S + 1):
    for _j in range(_i, N_S + 1):
        _b = _C[_i] @ np.linalg.matrix_power(F_CV, _j - _i).T
        CXX[2 * _i:2 * _i + 2, 2 * _j:2 * _j + 2] = _b
        CXX[2 * _j:2 * _j + 2, 2 * _i:2 * _i + 2] = _b.T
HB_ = np.zeros((N_S, 2 * (N_S + 1)))
for _k in range(1, N_S + 1):
    HB_[_k - 1, 2 * _k] = 1.0
CXZ = CXX @ HB_.T
CZZ = HB_ @ CXX @ HB_.T + np.eye(N_S)


def condition(m):
    """Mean and covariance of the whole track given the first m measurements."""
    Kg = np.linalg.solve(CZZ[:m, :m], CXZ[:, :m].T).T
    return Kg @ Z5[:m, 0], CXX - Kg @ CXZ[:, :m].T


_ms, _Pss = condition(N_S)
XS_S = _ms.reshape(-1, 2)
PS_S = np.array([_Pss[2 * k:2 * k + 2, 2 * k:2 * k + 2] for k in range(N_S + 1)])
XS_F, PS_F = kf(Z5, Q_TRUE)[:2]
for _k in (1, 10, 25, 49, N_S):                                            # the filter = conditioning on z_1..z_k
    _mk, _Pk = condition(_k)
    assert np.allclose(_mk[2 * _k:2 * _k + 2], XS_F[_k], atol=1e-8) and np.allclose(
        _Pk[2 * _k:2 * _k + 2, 2 * _k:2 * _k + 2], PS_F[_k], atol=1e-8)
assert np.allclose(XS_S[-1], XS_F[-1], atol=1e-8) and np.allclose(PS_S[-1], PS_F[-1], atol=1e-8)   # equal at the end
SIG_F = np.sqrt(PS_F[:, 0, 0])
SIG_S = np.sqrt(PS_S[:, 0, 0])
assert np.all(SIG_S[1:-1] < SIG_F[1:-1] - 1e-6)                            # narrower everywhere else
E5_F, E5_S = X5[:, 0] - XS_F[:, 0], X5[:, 0] - XS_S[:, 0]
assert np.sqrt(np.mean(E5_S[1:] ** 2)) < np.sqrt(np.mean(E5_F[1:] ** 2))   # smaller errors on this track
YMAX5 = 2.8
assert np.abs(E5_F[1:]).max() < YMAX5 and 2 * SIG_F[1:].max() < YMAX5


# ----------------------------------------------------------------------------
# drawing helpers (as in M05 L1-L3)
# ----------------------------------------------------------------------------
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


def to3(p):
    return np.array([p[0], p[1], 0.0])


def sqrt_cov(P):
    w, V = np.linalg.eigh(P)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None)))


def ellipse(O, m, P, k, n_sig=2.0, color=EC, sw=6):
    Sq = sqrt_cov(P)
    ts = np.linspace(0, 2 * np.pi, 121)
    return polyline([O + k * to3(m + n_sig * Sq @ np.array([np.cos(t), np.sin(t)])) for t in ts], color, sw)


def cloud(O, pts, k, r=0.04, color=TRUE_C, opacity=0.8):
    g = VGroup(*[Dot(O + k * to3(p), radius=r, color=color, fill_opacity=opacity) for p in pts])
    for d in g:
        d.audit_ok = True
    g.audit_ok = True
    return g


def axes2(O, xl, xr, yd, yu, xlab=None, ylab=None, col=NC, xlab_up=False):
    """Two axis arrows through O (scene coords), lengths in scene units, optional Text labels."""
    ax = VGroup(ok(arrow2(O + xl * LEFT, O + xr * RIGHT, col, 4, 0.18)),
                ok(arrow2(O + yd * DOWN, O + yu * UP, col, 4, 0.18)))
    labs = VGroup()
    if xlab:
        t = Text(xlab, font_size=TS, color=col)
        t.next_to(O + xr * RIGHT, UP if xlab_up else DOWN, buff=0.15).align_to(O + xr * RIGHT, RIGHT)
        labs.add(t)
    if ylab:
        t = Text(ylab, font_size=TS, color=col)
        t.next_to(O + yu * UP, RIGHT, buff=0.15).shift(0.2 * DOWN)
        labs.add(t)
    return ax, labs


def segments(xs, ys, color, sw=4, opacity=1.0, ymax=None):
    """A polyline split where it leaves [-ymax, ymax] (scene y values given relative to the axis)."""
    out, cur = VGroup(), []
    for x, y in zip(xs, ys):
        if ymax is not None and abs(y) > ymax:
            if len(cur) > 1:
                out.add(polyline(cur, color, sw, opacity))
            cur = []
        else:
            cur.append(np.array([x, y, 0.0]))
    if len(cur) > 1:
        out.add(polyline(cur, color, sw, opacity))
    out.audit_ok = True
    return out


def chip(text, color, w=2.2, h=0.95, fs=TX):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))


# a cube with one marked face, drawn in a fixed oblique view; it turns about the vertical axis (b)
CUBE_V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * 0.75
CUBE_E = [(i, j) for i in range(8) for j in range(i + 1, 8) if np.sum(CUBE_V[i] != CUBE_V[j]) == 1]
assert len(CUBE_E) == 12


def view(p, c):
    """Oblique projection: azimuth 30 deg, elevation 20 deg; z (= b) points up on screen."""
    az, el = np.radians(30), np.radians(20)
    x, y, z = p
    sx = x * np.cos(az) - y * np.sin(az)
    d = x * np.sin(az) + y * np.cos(az)
    sy = z * np.cos(el) + d * np.sin(el)
    return c + np.array([sx, sy, 0.0])


def rz(a):
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])


def cube_mob(c, ang, k=1.0):
    R = rz(ang)
    V = (CUBE_V * k) @ R.T
    g = VGroup(*[ok(Line(view(V[i], c), view(V[j], c), color=WHITE, stroke_width=5)) for i, j in CUBE_E])
    # the +x face carries a "panel": a filled quad slightly outside the face
    face = np.array([[1.0, -0.6, -0.6], [1.0, 0.6, -0.6], [1.0, 0.6, 0.6], [1.0, -0.6, 0.6]]) * 0.75 * k
    face[:, 0] *= 1.02
    panel = Polygon(*[view(R @ p, c) for p in face], stroke_color=BC, stroke_width=4, fill_color=BC, fill_opacity=0.6)
    ok(panel)
    g.add(panel)
    g.audit_ok = True
    return g


class Lecture(LectureScene):
    lecture_id = "m05.L4"
    title = "Tuning, consistency and smoothing"

    # -- checks (as in M01-M05) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M05) -----------------------------------------------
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

    def construct(self):
        self.intro()
        self.ch_nees()
        self.ch_band()
        self.ch_nis()
        self.ch_diverge()
        self.ch_smooth()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 5 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # sketch: the real error and the filter's sigma against time; sigma falls below the error
        O = np.array([CX0 + 0.6, -2.0, 0])
        ax, axl = axes2(O, 0.1, 5.6, 0.1, 3.9, "time", None)
        ts = np.linspace(0.0, 1.0, 60)
        real = polyline([O + np.array([0.15 + 5.1 * t, 3.2 * (0.35 + 0.65 * np.exp(-2.0 * t)), 0]) for t in ts], WHITE, 6)
        sig = polyline([O + np.array([0.15 + 5.1 * t, 3.2 * np.exp(-5.0 * t) + 0.08, 0]) for t in ts], EC, 6)
        l_real = Text("real error", font_size=TS, color=WHITE).move_to(O + np.array([4.0, 2.25, 0]))
        l_sig = Text("filter's σ", font_size=TS, color=EC).move_to(O + np.array([3.6, 0.8, 0]))
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to(O + np.array([1.2, 3.75, 0]))
        facts = VGroup(Text("Space Shuttle navigation", font_size=TX, color=WHITE),
                       Text("extended Kalman filter:", font_size=TX, color=WHITE),
                       Text("covariance shrinks faster", font_size=TS, color=EC),
                       Text("than the real errors", font_size=TS, color=EC),
                       Text("→ new data ignored", font_size=TS, color=BAD)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        self.fitw(facts, RW - 0.3)
        facts.move_to([RX + 0.2, 0.5, 0])
        src = Text("source: NFBP, NASA 2018", font_size=TS, color=GREY_B).move_to([RX, -2.75, 0])
        txt = ("Welcome to the last lesson of Module five. Here is a real case from NASA's navigation best practice "
               "report. Before the first Space Shuttle flights, engineers studied a trap in the extended Kalman filter. "
               "With large errors and very precise measurements, its covariance shrinks faster than its real errors. "
               "Then the filter starts to ignore new measurements.")
        with self.S(txt, cite="NFBP §4.1, pp. 33–34") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeOut(card), FadeIn(ax), FadeIn(axl), FadeIn(sk), FadeIn(src), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(facts[0]), FadeIn(facts[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(real), FadeIn(l_real), run_time=1.6)
            self.play(Create(sig), FadeIn(l_sig), FadeIn(facts[2]), FadeIn(facts[3]), run_time=1.8)
            self.at(t, T[4][0])
            self.play(FadeIn(facts[4]), run_time=1.0)

        fix = VGroup(Text("fix: underweighting", font_size=40, color=EC),
                     Text("flew on the Shuttle and on", font_size=TX, color=WHITE),
                     Text("Orion Exploration Flight Test 1", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.25)
        self.fitw(fix, CX1 - CX0 - 0.6)
        fix.move_to([0, 1.2, 0])
        moral = Text("Every filter must know how wrong it can be.", font_size=40, color=EC)
        self.fitw(moral, CX1 - CX0 - 0.6)
        moral.move_to([0, -1.4, 0])
        txt = ("Their fix is called underweighting. The Shuttle flew with it, and so did Orion's first test flight. The "
               "lesson for you is simple. Every filter must know how wrong it can be.")
        with self.S(txt, cite="NFBP §4.1, pp. 33–34; Chen et al. 2018, §II.B, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fix[0])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(fix[1:]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(moral), run_time=1.2)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module five, lesson four. Lesson three gave you Phi and Q d from a continuous model. Today you test "
               "whether the filter is honest about its errors. Next come the module project and the drone lab. In "
               "Module six, the same tests check your extended Kalman filters.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Circumscribe(mods[5], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)

        # recap of M05 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("First, a short look back. One step of physics is Phi, one matrix exponential. Q d is the noise "
               "integrated through the dynamics. And a bias drifts as a random walk, or as a Gauss Markov process.")
        with self.S(txt, cite="M&C §12.1.3, p. 435, Eq. (12.47a); NFBP Eq. (1.42), p. 6; §5.2.1, p. 43; §5.2.4, p. 45") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · test a filter with NEES and NIS", font_size=TX),
            Text("     against chi-square bounds", font_size=TX),
            Text("2 · recognize divergence from a wrong Q", font_size=TX),
            Text("     and from unobservable states", font_size=TX),
            Text("3 · smooth a trajectory with the RTS smoother", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. You test a filter with NEES and NIS, against chi square bounds. You "
               "recognize divergence from a wrong Q, and from states that you cannot observe. And you smooth a trajectory "
               "with the RTS smoother.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:5])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Is P honest? NEES", "Many runs, one band", "NIS: a test without the truth",
                        "Divergence and observability", "Smoothing with all the data", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.1)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: the shear of a square by Phi (dt = 0.5 s)
        c = mid(0) + np.array([-0.5, -1.0, 0])
        k = 0.9
        phi = expm(A_C * 0.5)
        corners = np.array([[-1.0, 0.0], [1.0, 0.0], [1.0, 2.0], [-1.0, 2.0], [-1.0, 0.0]])
        g = VGroup(polyline([c + k * to3(p) for p in corners], GREY_B, 4),
                   polyline([c + k * to3(p) for p in corners @ phi.T], EC, 5))
        out.append(VGroup(g, cap(0, MathTex(r"\Phi = e^{A\Delta t}", font_size=MS))))
        # 2: Q_d of the cart after one step: exact ellipse versus the shortcut (a vertical segment)
        c = mid(1)
        kk = 0.8
        qd1 = qd_cv(1.0)
        g = VGroup(ellipse(c, np.zeros(2), qd1, kk, sw=5),
                   ok(Line(c + kk * 2 * DOWN, c + kk * 2 * UP, color=BAD, stroke_width=7)))
        out.append(VGroup(g, cap(1, MathTex(r"Q_d = \int_0^{\Delta t}\!\cdots\,ds", font_size=MS))))
        # 3: random walk versus Gauss-Markov (one trace each)
        c = mid(2)
        rng = np.random.default_rng(38)
        n = rng.standard_normal((2, 200))
        rw = np.concatenate([[0], np.cumsum(np.sqrt(0.5) * n[0])])
        phi_gm = np.exp(-0.5 / 10.0)
        qd_gm = quad_vec(lambda s: np.exp(-2 * s / 10.0), 0.0, 0.5)[0]
        gm = [0.0]
        for v in n[1]:
            gm.append(phi_gm * gm[-1] + np.sqrt(qd_gm) * v)
        x0 = c[0] - 1.7
        ky = 0.55 / (2 * np.sqrt(100.0))
        g = VGroup(polyline([[x0 + 3.4 / 200 * i, c[1] + 0.45 + ky * v, 0] for i, v in enumerate(rw)], BC, 4),
                   polyline([[x0 + 3.4 / 200 * i, c[1] - 0.7 + ky * v, 0] for i, v in enumerate(gm)], OKC, 4))
        out.append(VGroup(g, cap(2, Text("two bias models", font_size=TS))))
        return out

    # ==================================================================
    # 1 · Is P honest? NEES
    # ==================================================================
    def ch_nees(self):
        hd = self.heading("1 · Is P honest? NEES")
        k1 = 0.95
        O = np.array([LX, -0.2, 0])
        xh = Dot(O, radius=0.11, color=EC)
        xh_l = MathTex(r"\hat{\mathbf x}", font_size=MS, color=EC).next_to(xh, DL, buff=0.12)
        ell = ellipse(O, np.zeros(2), P_E, k1, color=EC, sw=6)
        xt = Dot(O + k1 * to3(E_1), radius=0.11, color=TRUE_C)
        xt_l = MathTex(r"\mathbf x", font_size=MS, color=TRUE_C).next_to(xt, UR, buff=0.1)
        ea = ok(arrow2(O, O + k1 * to3(E_1), TRUE_C, 6, 0.22))
        p_l = Tex(r"$P$ ($2\sigma$)", font_size=MS, color=EC).move_to(O + np.array([-1.7, 2.05, 0]))
        right = VGroup(Text("a filter gives you", font_size=TX, color=WHITE),
                       MathTex(r"\hat{\mathbf x}\ \text{and}\ P", font_size=MT, color=EC),
                       MathTex(r"\mathbf e = \mathbf x - \hat{\mathbf x}", font_size=MT, color=WHITE)).arrange(DOWN, buff=0.4)
        self.fitw(right, RW - 0.2)
        right.move_to([RX, 0.4, 0])
        txt = ("Every filter gives you two things. An estimate, and its covariance P. Picture P as an ellipse around the "
               "estimate. When P is honest, the true state lands inside it about as often as P promises.")
        with self.S(txt, cite="Chen et al. 2018, §II.A, p. 2, Eqs. (11)–(12)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(right[0]), FadeIn(right[1]), FadeIn(xh), FadeIn(xh_l)], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(ell), FadeIn(p_l), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(xt), FadeIn(xt_l), GrowArrow(ea), FadeIn(right[2]), run_time=1.5)

        # same error, two ellipses
        k2 = 0.8
        OA = np.array([LX - 0.2, -0.3, 0])
        OB = np.array([RX + 0.2, -0.3, 0])
        big = VGroup(ellipse(OA, np.zeros(2), P_E, k2, color=EC, sw=6), Dot(OA, radius=0.09, color=EC),
                     ok(arrow2(OA, OA + k2 * to3(E_1), TRUE_C, 6, 0.2)))
        small = VGroup(ellipse(OB, np.zeros(2), P_E / 4, k2, color=EC, sw=6), Dot(OB, radius=0.09, color=EC),
                       ok(arrow2(OB, OB + k2 * to3(E_1), TRUE_C, 6, 0.2)))
        la = Text("filter A", font_size=TX, color=WHITE).move_to([LX - 0.2, 2.1, 0])
        lb = Text("filter B", font_size=TX, color=WHITE).move_to([RX + 0.2, 2.1, 0])
        q = Text("same error: which one worries you?", font_size=TX, color=EC).move_to([0, -2.55, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = ("Before I show it. Two filters make the same error. One has a large ellipse, the other a small one. Which "
               "one should worry you?")
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(big), FadeIn(small), FadeIn(la), FadeIn(lb)], keep=[hd], rt=1.0)
            self.seq(t, [(FadeIn(q), 0.8)])
        self.wait(PAUSE)

        neq = MathTex(r"\epsilon = \mathbf e^T P^{-1}\,\mathbf e", font_size=56, color=EC).move_to([0, -2.45, 0])
        x4 = Tex(r"$P$ four times smaller: $\epsilon$ four times larger", font_size=MS, color=BAD)
        self.fitw(x4, CX1 - CX0 - 0.4)
        x4.move_to([0, 2.1, 0])
        txt = ("The small one. The normalized estimation error squared, NEES, measures the error in units of the ellipse. "
               "It is e transpose, P inverse, e. The same error gives a larger NEES inside a smaller ellipse.")
        with self.S(txt, cite="Chen et al. 2023, §III.A, p. 6, Eq. (7)") as t:
            T = self.sent_times(t, txt)
            self.swap([Indicate(small, color=BAD, scale_factor=1.06)], keep=[hd, big, small, la, lb], rt=1.2)
            self.play(FadeOut(q), run_time=0.5)
            self.at(t, T[2][0])
            self.play(FadeIn(neq), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeOut(la), FadeOut(lb), FadeIn(x4), run_time=1.2)

        # whitening: the ellipse becomes a unit circle
        k3 = 0.62
        O3 = np.array([LX, -0.25, 0])
        ax3 = VGroup(ok(Line(O3 + 2.9 * LEFT, O3 + 2.9 * RIGHT, color=NC, stroke_width=4)),
                     ok(Line(O3 + 2.75 * DOWN, O3 + 2.75 * UP, color=NC, stroke_width=4)))
        pts = cloud(O3, CLOUD1, k3, r=0.045, opacity=0.75)
        pts_w = cloud(O3, WCLOUD1, k3 * 1.05, r=0.045, opacity=0.75)
        el3 = ellipse(O3, np.zeros(2), P_E, k3, color=EC, sw=6)
        circ = ellipse(O3, np.zeros(2), I2, k3 * 1.05, color=EC, sw=6)
        wt = VGroup(MathTex(r"\mathbf b = P^{-1/2}\,\mathbf e", font_size=MT, color=WHITE),
                    VGroup(Text("independent,", font_size=TS, color=GREY_B),
                           Text("standard normal", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.1),
                    MathTex(r"\epsilon = \mathbf b^T\mathbf b = \sum_{i=1}^{n} b_i^2", font_size=MT, color=EC)
                    ).arrange(DOWN, buff=0.4)
        for w_ in wt:
            self.fitw(w_, RW - 0.2)
        wt.move_to([RX, 0.1, 0])
        txt = ("Here is why that number is useful. Squeeze the ellipse into a round circle. When P is honest, the error becomes "
               "a vector of independent standard normal numbers. NEES is just the sum of their squares.")
        with self.S(txt, cite="Chen et al. 2023, §III.A, p. 6, Eqs. (9)–(10)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax3), FadeIn(pts), FadeIn(el3)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Transform(pts, pts_w), Transform(el3, circ), run_time=2.2)
            self.at(t, T[2][0])
            self.play(FadeIn(wt[0]), FadeIn(wt[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(wt[2]), run_time=1.0)

        # histogram of NEES samples versus chi-square(2)
        hx0, hy0 = CX0 + 0.7, -2.3
        kx, ky = 0.62, 8.5
        assert kx * 10 + hx0 < SPLIT + 0.5 and ky * max(HIST.max(), PDF_Y.max()) < 4.6
        hax, haxl = axes2(np.array([hx0, hy0, 0]), 0.05, kx * 10 + 0.35, 0.05, 4.9, "NEES", None)
        bars = VGroup(*[ok(Rectangle(width=kx * HB * 0.9, height=max(ky * h, 0.01), stroke_width=0, fill_color=BC,
                                     fill_opacity=0.75).move_to([hx0 + kx * (e0 + HB / 2), hy0 + ky * h / 2, 0]))
                        for e0, h in zip(HIST_EDGES[:-1], HIST)])
        curve = polyline([[hx0 + kx * x, hy0 + ky * y, 0] for x, y in zip(PDF_X[1:], PDF_Y[1:])], EC, 6)
        meanl = dashed([hx0 + kx * NEES_MEAN, hy0, 0], [hx0 + kx * NEES_MEAN, hy0 + 2.6, 0], WHITE, 5)
        ticks = VGroup()
        for v in (0, 2, 4, 6, 8):
            ticks.add(MathTex(str(v), font_size=MS, color=NC).next_to([hx0 + kx * v, hy0, 0], DOWN, buff=0.12))
        side = VGroup(Text("4000 samples, n = 2", font_size=TS, color=BC),
                      VGroup(Tex(r"$\chi^2$ with $n$", font_size=MS, color=EC),
                             Text("degrees of freedom", font_size=TX, color=EC)).arrange(DOWN, buff=0.15),
                      Tex(r"mean $= n$", font_size=MT, color=WHITE),
                      VGroup(Text("sample mean:", font_size=TX, color=WHITE),
                             MathTex("%.2f" % NEES_MEAN, font_size=MS, color=WHITE)).arrange(RIGHT, buff=0.2)
                      ).arrange(DOWN, buff=0.35)
        for w_ in side:
            self.fitw(w_, CX1 - (SPLIT + 0.9) - 0.1)
        side.move_to([(SPLIT + 0.9 + CX1) / 2, 0.2, 0])
        txt = ("A sum of n squared standard normal numbers has a chi square distribution, with n degrees of freedom. Its "
               "mean is n. Let's simulate it for two states.")
        with self.S(txt, cite="Chen et al. 2023, §III.A, p. 6, Eqs. (10)–(11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hax), FadeIn(haxl), FadeIn(ticks), FadeIn(side[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(side[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), FadeIn(side[0]),
                      Create(curve), run_time=1.5)

        txt = "In plain words, when P is honest, the NEES of a two state filter scatters around two."
        with self.S(txt, tone="plain") as t:
            self.seq(t, [([Create(meanl), FadeIn(side[3])], 1.2), (Indicate(curve, color=EC, scale_factor=1.03), 1.2)])

    # ==================================================================
    # 2 · Many runs, one band
    # ==================================================================
    def band_axes(self):
        x0, x1 = CX0 + 1.1, 0.6
        y0 = -2.55
        kx = (x1 - x0) / N_MC
        ky = 4.7 / YMAX2
        ax, axl = axes2(np.array([x0, y0, 0]), 0.05, x1 - x0 + 0.3, 0.05, 4.9, "time step k", None)
        lab = Text("average NEES", font_size=TS, color=NC)
        lab.move_to([x0 + 0.25 + lab.width / 2, 2.58, 0])
        ticks = VGroup()
        for v in (0, 2, 4, 6):
            ticks.add(MathTex(str(v), font_size=MS, color=NC).next_to([x0, y0 + ky * v, 0], LEFT, buff=0.15))
        return x0, y0, kx, ky, VGroup(ax, axl, lab, ticks)

    def ch_band(self):
        hd = self.heading("2 · Many runs, one band")
        x0, y0, kx, ky, axes = self.band_axes()
        ks = np.arange(N_MC + 1)
        P = lambda k_, v: [x0 + kx * k_, y0 + ky * v, 0]
        singles = VGroup(*[segments([x0 + kx * k for k in ks], [ky * v for v in ONE_NEES[1.0][i]], GREY_B, 4, 0.45,
                                    ymax=ky * (YMAX2 - 0.1)) for i in range(8)])
        for s in singles:
            for x in s:
                x.shift(y0 * UP)
        avg = polyline([P(k, v) for k, v in zip(ks, ANEES[1.0])], EC, 7)
        rt = VGroup(Text("needs the truth:", font_size=TX, color=WHITE),
                    Text("simulation", font_size=TX, color=WHITE),
                    Text("100 Monte Carlo runs", font_size=TS, color=GREY_B),
                    Text("average at each step", font_size=TS, color=EC)).arrange(DOWN, buff=0.22)
        self.fitw(rt, CX1 - 1.9 - 0.1)
        rt.move_to([(1.9 + CX1) / 2, 0.6, 0])
        txt = ("NEES needs the true state. So you use it in simulation. Run a hundred Monte Carlo runs with independent "
               "noise, and average the NEES at each time step.")
        with self.S(txt, cite="Chen et al. 2023, §III.A–B, pp. 6–7, Eq. (12)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axes), FadeIn(rt[0])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rt[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(rt[2]), Create(singles, lag_ratio=0.1), run_time=2.0)
            self.play(FadeIn(rt[3]), Create(avg), singles.animate.set_stroke(opacity=0.15), run_time=1.6)

        band = ok(Rectangle(width=kx * N_MC, height=ky * (HI - LO), stroke_width=0, fill_color=OKC, fill_opacity=0.35))
        band.move_to([x0 + kx * N_MC / 2, y0 + ky * (LO + HI) / 2, 0])
        bnum = VGroup(MathTex(r"%.2f" % HI, font_size=MS, color=OKC), MathTex(r"%.2f" % LO, font_size=MS, color=OKC))
        # band edges labelled on the y axis (the "2" tick goes), away from the curve ends
        bnum[0].next_to([x0, y0 + ky * HI, 0], LEFT, buff=0.15).shift(0.08 * UP)
        bnum[1].next_to([x0, y0 + ky * LO, 0], LEFT, buff=0.15).shift(0.08 * DOWN)
        rt2 = VGroup(Text("95 % band", font_size=TX, color=OKC),
                     MathTex(r"n = 2,\ M = 100", font_size=MS, color=WHITE),
                     Tex(r"from $\chi^2$", font_size=MS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(rt2, CX1 - 2.0 - 0.1)
        rt2.move_to([(2.0 + CX1) / 2, 1.2, 0])
        txt = ("The average still scatters a little. So you set a band that holds it with ninety five percent probability. "
               "Let's compute it with the chi square distribution. For two states and a hundred runs, the band runs from "
               "one point six three to two point four one.")
        with self.S(txt, cite="Chen et al. 2018, §II.B, p. 3, Eq. (20); Chen et al. 2023, §III.B, p. 7, Eq. (14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rt2[0]), singles.animate.set_stroke(opacity=0)], keep=[hd, axes, avg, singles], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(band), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(rt2[1]), FadeIn(rt2[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(bnum), axes[3][1].animate.set_opacity(0), run_time=1.2)
        self.remove(singles)

        ins = VGroup(Text("right Q:", font_size=TX, color=EC), Text("inside the band", font_size=TX, color=EC)
                     ).arrange(DOWN, buff=0.12)
        self.fitw(ins, CX1 - 2.0 - 0.1)
        ins.move_to([(2.0 + CX1) / 2, -1.0, 0])
        with self.S("Our filter with the right Q stays inside the band at almost every step.",
                    cite="Chen et al. 2018, §II.B, p. 3") as t:
            self.seq(t, [([FadeIn(ins), Indicate(avg, color=EC, scale_factor=1.0)], 1.4)])

        q = VGroup(Text("Q four times", font_size=TX, color=BAD), Text("too small?", font_size=TX, color=BAD)
                   ).arrange(DOWN, buff=0.12)
        self.fitw(q, CX1 - 2.0 - 0.1)
        q.move_to([(2.0 + CX1) / 2, -1.0, 0])
        with self.S("Before I show it. Your Q is four times too small. Where does the average NEES go?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, axes, avg, band, bnum, rt2], rt=0.8)
        self.wait(PAUSE)

        red = polyline([P(k, v) for k, v in zip(ks, ANEES[0.25])], BAD, 7)
        lr = VGroup(Text("Q / 4: overconfident", font_size=TX, color=BAD), Text("(optimistic)", font_size=TS, color=BAD)
                    ).arrange(DOWN, buff=0.12)
        self.fitw(lr, CX1 - 2.0 - 0.1)
        lr.move_to([(2.0 + CX1) / 2, 1.2, 0])
        txt = "Above the band. The filter's P is too small for its real errors. The filter is overconfident, or optimistic."
        with self.S(txt, cite="Chen et al. 2023, §III.B, p. 7; Chen et al. 2018, §II.B, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(red)], keep=[hd, axes, avg, band, bnum], rt=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(lr), run_time=1.0)

        blue = polyline([P(k, v) for k, v in zip(ks, ANEES[4.0])], BC, 7)
        lbl = VGroup(Text("4 Q: pessimistic", font_size=TX, color=BC), Text("(underconfident)", font_size=TS, color=BC)
                     ).arrange(DOWN, buff=0.12)
        self.fitw(lbl, CX1 - 2.0 - 0.1)
        lbl.move_to([(2.0 + CX1) / 2, -1.0, 0])
        txt = "Now make Q four times too large. The average falls below the band. P is too large, and the filter is pessimistic."
        with self.S(txt, cite="Chen et al. 2023, §III.B, p. 7; Chen et al. 2018, §II.B, p. 3") as t:
            T = self.sent_times(t, txt)
            self.play(Create(blue), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(lbl), run_time=1.0)

        with self.S("Above the band, the filter trusts itself too much. Below the band, it trusts itself too little.",
                    cite="Chen et al. 2023, §III.B, p. 7; NFBP §2.3.2, p. 27", tone="key") as t:
            self.seq(t, [(Indicate(red, color=BAD, scale_factor=1.0), 1.3), (Indicate(blue, color=BC, scale_factor=1.0), 1.3)])

    # ==================================================================
    # 3 · NIS: a test without the truth
    # ==================================================================
    def ch_nis(self):
        hd = self.heading("3 · NIS: a test without the truth")
        # one measurement time: prediction, its 2 sqrt(S) strip, the measurement, the innovation
        xc, yc = LX, -0.3
        line = ok(Line([xc, yc - 2.6, 0], [xc, yc + 2.6, 0], color=NC, stroke_width=4))
        s2 = 1.2
        strip = ok(Rectangle(width=1.0, height=2 * s2, stroke_width=0, fill_color=BC, fill_opacity=0.25).move_to([xc, yc, 0]))
        pred = Dot([xc, yc, 0], radius=0.12, color=EC)
        pl = MathTex(r"H\hat{\mathbf x}^-", font_size=MS, color=EC).next_to(pred, LEFT, buff=0.6)
        meas = Dot([xc, yc + 0.9, 0], radius=0.12, color=BC)
        ml = MathTex(r"\mathbf z", font_size=MS, color=BC).next_to(meas, LEFT, buff=0.6)
        nu = ok(arrow2([xc + 0.4, yc, 0], [xc + 0.4, yc + 0.9, 0], WHITE, 6, 0.2))
        nul = MathTex(r"\boldsymbol\nu", font_size=MS, color=WHITE).next_to(nu, RIGHT, buff=0.15)
        sl = MathTex(r"\pm 2\sqrt{S}", font_size=MS, color=BC).move_to([xc + 1.6, yc - 1.0, 0])
        eqs = VGroup(MathTex(r"\boldsymbol\nu = \mathbf z - H\hat{\mathbf x}^-", font_size=MT, color=WHITE),
                     MathTex(r"\text{NIS} = \boldsymbol\nu^T S^{-1}\boldsymbol\nu", font_size=MT, color=EC)).arrange(DOWN, buff=0.45)
        self.fitw(eqs, RW - 0.2)
        eqs.move_to([RX, 1.0, 0])
        txt = ("On a real flight, you usually do not know the true state. But you do know the innovation, the measurement minus its "
               "prediction. Normalize it by its covariance S, and you get the normalized innovation squared, NIS.")
        with self.S(txt, cite="Chen et al. 2023, §III.A, p. 6, Eq. (8); NFBP §9.1, p. 93, Eqs. (9.1)–(9.2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(line), FadeIn(pred), FadeIn(pl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(meas), FadeIn(ml), GrowArrow(nu), FadeIn(nul), FadeIn(eqs[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(strip), FadeIn(sl), run_time=1.0)
            self.play(FadeIn(eqs[1]), run_time=1.0)

        props = VGroup(VGroup(Tex(r"$\chi^2$ with $m$", font_size=MS, color=WHITE),
                              Text("degrees of freedom", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.12),
                       Text("no truth needed: flight data", font_size=TS, color=EC),
                       Text("one run: average over time", font_size=TS, color=GREY_B),
                       VGroup(Text("600 steps:", font_size=TS, color=GREY_B),
                              MathTex(r"%.2f\ \ (m = 1)" % NIS_OK, font_size=MS, color=GREY_B)).arrange(RIGHT, buff=0.2)
                       ).arrange(DOWN, buff=0.22)
        for w_ in props:
            self.fitw(w_, RW - 0.2)
        props.move_to([RX, -1.35, 0])
        txt = ("For a consistent filter, it is chi square with m degrees of freedom, one per measurement. It needs no "
               "truth, so it works on flight data. On one long run, you average it over time, instead of over runs.")
        with self.S(txt, cite="Chen et al. 2023, §III.A, p. 6; Chen et al. 2018, §II.B, p. 2, footnote 1; NFBP §9.1, p. 93") as t:
            T = self.sent_times(t, txt)
            self.play(eqs.animate.shift(0.7 * UP), run_time=0.8)
            self.play(FadeIn(props[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(props[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(props[2]), FadeIn(props[3]), run_time=1.0)

        out = Dot([xc, yc + 2.3, 0], radius=0.12, color=BAD)
        cr = Cross(out, stroke_color=BAD, stroke_width=6, scale_factor=2.2)
        ok(cr, *cr.get_family())
        ed = VGroup(Text("outlier: NIS above", font_size=TX, color=BAD),
                    Text("the chi-square limit", font_size=TX, color=BAD),
                    Text("→ edited out", font_size=TX, color=BAD)).arrange(DOWN, buff=0.15)
        self.fitw(ed, RW - 0.2)
        ed.move_to([RX, -0.6, 0])
        txt = ("NASA's report uses the same number to edit outliers in an extended Kalman filter. A measurement too far "
               "outside the chi square limit is rejected.")
        with self.S(txt, cite="NFBP §9.1, p. 93, Eq. (9.2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(out), FadeIn(ed[0])], keep=[hd, line, strip, pred, pl, meas, ml, nu, nul, sl, eqs], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(cr), FadeIn(ed[1:]), run_time=1.2)

        wh = VGroup(Text("second test: whiteness", font_size=TX, color=WHITE),
                    MathTex(r"E[\boldsymbol\nu_k\boldsymbol\nu_j^T] = \delta_{jk}\,S_k", font_size=MT, color=EC),
                    Text("uncorrelated from step to step", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(wh, CX1 - CX0 - 0.6)
        wh.move_to([0, 0.3, 0])
        txt = ("There is a second test. For a consistent filter, the innovations are white. They are uncorrelated from one "
               "step to the next.")
        with self.S(txt, cite="Chen et al. 2018, §II.A, p. 2, Eqs. (13)–(15)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(wh[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(wh[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(wh[2]), run_time=0.8)

        q = VGroup(Text("Q far too small:", font_size=TX, color=EC),
                   Text("still white?", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        q.move_to([0, -2.2, 0])
        with self.S("Time for a quick check. Your Q is far too small. Are the innovations still white?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, wh], rt=0.8)
        self.wait(QPAUSE)

        # autocorrelation bars, two panels
        def panel(cx, vals, col, title):
            bx0 = cx - 2.4
            by0 = -1.6
            kx_, ky_ = 0.55, 3.2
            base = ok(Line([bx0, by0, 0], [bx0 + kx_ * 8.6, by0, 0], color=NC, stroke_width=4))
            bnd = VGroup(dashed([bx0, by0 + ky_ * AC_BAND, 0], [bx0 + kx_ * 8.6, by0 + ky_ * AC_BAND, 0], GREY_B, 4),
                         dashed([bx0, by0 - ky_ * AC_BAND, 0], [bx0 + kx_ * 8.6, by0 - ky_ * AC_BAND, 0], GREY_B, 4))
            bars = VGroup()
            for i, v in enumerate(vals):
                h = max(abs(ky_ * v), 0.02)
                r = ok(Rectangle(width=kx_ * 0.6, height=h, stroke_width=0, fill_color=col, fill_opacity=0.9))
                r.move_to([bx0 + kx_ * (i + 0.8), by0 + np.sign(v) * h / 2, 0])
                bars.add(r)
            tt = Text(title, font_size=TX, color=col).move_to([cx, 2.3, 0])
            xl = Text("lag 1 … 8", font_size=TS, color=NC).move_to([cx, by0 - 0.75, 0])
            return VGroup(base, bnd), bars, tt, xl
        pa = panel(LX, AC_OK, EC, "right Q")
        pb = panel(RX, AC_BAD, BAD, "Q / 100")
        ylab = Text("autocorrelation", font_size=TS, color=NC).move_to([0, -2.75, 0])
        txt = ("They are not. Let's compute the autocorrelation of six hundred innovations. With the right Q, every lag stays near "
               "zero. With Q a hundred times too small, the innovations are strongly correlated.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pa[0]), FadeIn(pa[2]), FadeIn(pa[3]), FadeIn(pb[0]), FadeIn(pb[2]), FadeIn(pb[3]),
                       FadeIn(ylab)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN if b.get_center()[1] > -1.6 else UP) for b in pa[1]],
                                  lag_ratio=0.1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in pb[1]], lag_ratio=0.1), run_time=1.5)

        with self.S("NIS and whiteness need no truth. They are your tests on real data.",
                    cite="Chen et al. 2023, §III.A, p. 6; Chen et al. 2018, §II.B, p. 2", tone="key") as t:
            self.seq(t, [(Indicate(pa[1], color=EC, scale_factor=1.0), 1.2), (Indicate(pb[1], color=BAD, scale_factor=1.0), 1.2)])

    # ==================================================================
    # 4 · Divergence and observability
    # ==================================================================
    def ch_diverge(self):
        hd = self.heading("4 · Divergence and observability")
        # fading memory: weights of past measurements (no numbers)
        def wpanel(y0, w, col, title):
            x0 = CX0 + 0.6
            kx_ = 7.2 / N_W
            ky_ = 1.7 / W_OK.max()
            base = ok(Line([x0, y0, 0], [x0 + kx_ * N_W + 0.1, y0, 0], color=NC, stroke_width=4))
            bars = VGroup(*[ok(Rectangle(width=kx_ * 0.7, height=max(ky_ * v, 0.02), stroke_width=0, fill_color=col,
                                         fill_opacity=0.9).move_to([x0 + kx_ * (j + 0.5), y0 + ky_ * v / 2, 0]))
                            for j, v in enumerate(w)])
            tt = Text(title, font_size=TX, color=col).move_to([3.9, y0 + 0.8, 0])
            return base, bars, tt
        wa = wpanel(0.55, W_OK, EC, "right Q")
        wb = wpanel(-2.3, W_SMALL, BAD, "Q far too small")
        cap = VGroup(Text("weights of past", font_size=TS, color=NC),
                     Text("measurements (scalar example)", font_size=TS, color=NC)).arrange(DOWN, buff=0.1)
        self.fitw(cap, CX1 - 1.5 - 0.1)
        cap.move_to([(1.5 + CX1) / 2, 2.3, 0])
        tl = VGroup(Text("old", font_size=TS, color=NC).move_to([CX0 + 0.9, -2.75, 0]),
                    Text("new", font_size=TS, color=NC).move_to([CX0 + 7.5, -2.75, 0]))
        txt = ("Why does a small Q hurt so much? Process noise gives the filter a fading memory. Old measurements count "
               "less and less.")
        with self.S(txt, cite="M&C §12.3.7, p. 463") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(wa[0]), FadeIn(wb[0]), FadeIn(tl), FadeIn(cap)], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in wa[1]], lag_ratio=0.05), FadeIn(wa[2]), run_time=1.8)

        txt = ("With Q too small, P shrinks too fast. The filter puts more weight on its old estimate, and less on new "
               "data.")
        with self.S(txt, cite="M&C §12.3.3, p. 454; NFBP §2.3.2, p. 27") as t:
            self.seq(t, [([LaggedStart(*[GrowFromEdge(b, DOWN) for b in wb[1]], lag_ratio=0.05), FadeIn(wb[2])], 1.8),
                         (Indicate(wb[1][:10], color=BAD, scale_factor=1.0), 1.2)])

        # divergence: error and 2-sigma band, right Q (top) and Q / 1000 (bottom)
        x0, x1 = CX0 + 0.9, 3.1
        kx = (x1 - x0) / 150
        ky = 1.15 / YMAX4
        rows = []
        for yc, E, B, col, title in ((1.3, E4_OK, B4_OK, EC, "right Q"), (-1.6, E4_BAD, B4_BAD, BAD, "Q / 1000")):
            base = ok(Line([x0, yc, 0], [x1 + 0.1, yc, 0], color=NC, stroke_width=4))
            ks = np.arange(1, 151)
            bandp = [[x0 + kx * k, yc + ky * B[k], 0] for k in ks] + [[x0 + kx * k, yc - ky * B[k], 0] for k in ks[::-1]]
            bnd = ok(Polygon(*bandp, stroke_width=0, fill_color=col, fill_opacity=0.35))
            err = polyline([[x0 + kx * k, yc + ky * E[k], 0] for k in ks], WHITE, 4)
            tt = Text(title, font_size=TX, color=col).move_to([(3.4 + CX1) / 2, yc + 0.5, 0])
            rows.append((base, bnd, err, tt))
        lab = VGroup(Text("error", font_size=TS, color=WHITE), Text("and ± 2σ band, 150 steps", font_size=TS, color=GREY_B)
                     ).arrange(RIGHT, buff=0.25).move_to([-1.3, 2.55, 0])
        res = VGroup(Text("errors > 10 m", font_size=TX, color=BAD), Text("band < 1 m", font_size=TX, color=BAD)
                     ).arrange(DOWN, buff=0.12).move_to([(3.4 + CX1) / 2, -2.05, 0])
        txt = ("Let's simulate it with a Q a thousand times too small. The real errors grow to more than ten meters. But "
               "the band says less than one meter, and everything looks fine. Filters can be prone to such divergence.")
        with self.S(txt, cite="NFBP §2.3.2, p. 27; §4.1, p. 34; M&C §12.3.1, p. 450") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rows[0][0]), FadeIn(rows[0][1]), FadeIn(rows[0][3]), FadeIn(rows[1][0]),
                       FadeIn(rows[1][1]), FadeIn(rows[1][3]), FadeIn(lab)], keep=[hd], rt=1.0)
            self.play(Create(rows[0][2]), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Create(rows[1][2]), run_time=2.0)
            self.play(FadeIn(res[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(res[1]), Indicate(rows[1][1], color=BAD, scale_factor=1.0), run_time=1.2)

        # observability
        orows = VGroup(*[MathTex(s_, font_size=MT, color=WHITE) for s_ in
                         (r"H", r"HF", r"HF^2", r"\vdots", r"HF^{\,n-1}")]).arrange(DOWN, buff=0.22)
        br = VGroup(*[ok(Line(ORIGIN, ORIGIN, color=WHITE, stroke_width=5)) for _ in range(6)])
        top_, bot_ = orows.get_top()[1] + 0.12, orows.get_bottom()[1] - 0.12
        lft, rgt = orows.get_left()[0] - 0.25, orows.get_right()[0] + 0.25
        br[0].put_start_and_end_on([lft, bot_, 0], [lft, top_, 0])
        br[1].put_start_and_end_on([lft, top_, 0], [lft + 0.18, top_, 0])
        br[2].put_start_and_end_on([lft, bot_, 0], [lft + 0.18, bot_, 0])
        br[3].put_start_and_end_on([rgt, bot_, 0], [rgt, top_, 0])
        br[4].put_start_and_end_on([rgt, top_, 0], [rgt - 0.18, top_, 0])
        br[5].put_start_and_end_on([rgt, bot_, 0], [rgt - 0.18, bot_, 0])
        oname = MathTex(r"\mathcal O =", font_size=MT, color=WHITE).next_to(br, LEFT, buff=0.2)
        O_tex = VGroup(oname, br, orows)
        O_tex.move_to([LX - 1.2, -0.1, 0])
        zlab = VGroup(*[MathTex(s_, font_size=MS, color=BC) for s_ in
                        (r"\leftarrow \mathbf z_k", r"\leftarrow \mathbf z_{k+1}", r"\leftarrow \mathbf z_{k+2}")])
        for i_, z_ in enumerate(zlab):
            z_.next_to(br[3], RIGHT, buff=0.25).set_y(orows[i_].get_y())
        rk = VGroup(Text("observable", font_size=TX, color=EC), MathTex(r"\Longleftrightarrow", font_size=MT, color=EC),
                    MathTex(r"\operatorname{rank}\mathcal O = n", font_size=MT, color=EC)).arrange(DOWN, buff=0.25)
        self.fitw(rk, RW - 0.2)
        rk.move_to([RX, 1.0, 0])
        txt = ("A second problem is a state that the measurements cannot see. For a time invariant model, stack H, then H "
               "times F, then H times F squared, and so on, up to F to the n minus one. The state is observable if and only if this matrix has "
               "rank n.")
        with self.S(txt, cite="NFBP §1.1.3, p. 4, Eq. (1.25); Åström & Murray 2020, §8.1, p. 8-3, Thm. 8.1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(O_tex)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rk), run_time=1.2)

        ns = VGroup(MathTex(r"\mathcal O\,\mathbf v = \mathbf 0", font_size=MT, color=BAD),
                    Text("this direction gives", font_size=TS, color=BAD),
                    Text("zero output, forever", font_size=TS, color=BAD)).arrange(DOWN, buff=0.2)
        self.fitw(ns, RW - 0.2)
        ns.move_to([RX, -1.7, 0])
        txt = ("Each block row says what a later measurement tells you about the state now. A direction in its null space "
               "gives zero output, forever. You can never learn it.")
        with self.S(txt, cite="Åström & Murray 2020, §8.1, p. 8-3, Eq. (8.3), proof of Thm. 8.1") as t:
            T = self.sent_times(t, txt)
            self.play(LaggedStart(*[FadeIn(z_, shift=0.2 * RIGHT) for z_ in zlab], lag_ratio=0.4), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(ns), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(ns[0], color=BAD, scale_factor=1.05), run_time=1.0)

        # attitude from one measured vector
        cc = np.array([LX, -0.6, 0])
        ang = ValueTracker(0.0)
        cube = always_redraw(lambda: cube_mob(cc, ang.get_value()))
        bvec = ok(arrow2(cc + 0.2 * UP, cc + 2.9 * UP, BC, 7, 0.26))
        bl = MathTex(r"\mathbf b", font_size=MT, color=BC).next_to(bvec.get_end(), RIGHT, buff=0.2)
        bl2 = Text("measured", font_size=TS, color=BC).next_to(bl, DOWN, buff=0.12).align_to(bl, LEFT)
        q = VGroup(Text("one measured direction:", font_size=TX, color=EC),
                   Text("which rotation", font_size=TX, color=EC),
                   Text("stays unknown?", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        self.fitw(q, RW - 0.2)
        q.move_to([RX, 0.6, 0])
        with self.S("Time for a quick check. You measure a single direction in the body. Which rotation stays unknown?",
                    tone="question") as t:
            self.swap([FadeIn(cube), GrowArrow(bvec), FadeIn(bl), FadeIn(bl2), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        arc = ok(Arc(radius=0.55, start_angle=-0.3 * PI, angle=1.6 * PI, color=EC, stroke_width=6).stretch(0.4, 1)
                 .move_to(cc + 1.75 * UP))
        arc_tip = ok(arrow2(arc.point_from_proportion(0.97), arc.point_from_proportion(1.0) + 0.06 * RIGHT, EC, 6, 0.2))
        ans = VGroup(Text("the rotation about b:", font_size=TX, color=EC),
                     Text("b does not change", font_size=TX, color=EC),
                     VGroup(Text("information:", font_size=TX, color=WHITE),
                            MathTex(r"\sigma^{-2}\,(I_3 - \mathbf b\,\mathbf b^T)", font_size=MT, color=WHITE)
                            ).arrange(RIGHT, buff=0.2),
                     Text("zero eigenvalue along b", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.28)
        self.fitw(ans, RW - 0.2)
        ans.move_to([RX, 0.1, 0])
        txt = ("The rotation about that direction itself. Turn the body about the measured vector, and the measurement "
               "does not change. Markley and Crassidis show this with the information matrix. Its zero eigenvalue points "
               "along the vector.")
        with self.S(txt, cite="M&C §5.6.1, p. 213, Eq. (5.140)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ans[0]), Create(arc), FadeIn(arc_tip)], keep=[hd, cube, bvec, bl, bl2], rt=1.0)
            self.at(t, T[1][0])
            self.play(ang.animate.set_value(2 * PI / 3), FadeIn(ans[1]), run_time=2.4)
            self.at(t, T[2][0])
            self.play(FadeIn(ans[2]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(ans[3]), run_time=1.0)
        cube.clear_updaters()

        # sigma against the number of measurements
        px0, py0 = CX0 + 1.0, -2.3
        kx_, ky_ = 7.0 / N_I, 3.4 / SIG_PARQ.max()
        pax, paxl = axes2(np.array([px0, py0, 0]), 0.05, kx_ * N_I + 0.4, 0.05, 4.4, "measurements", None)
        yl = Text("σ of the angle", font_size=TS, color=NC).move_to([px0 + 1.7, py0 + 4.65, 0])
        ks = np.arange(N_I + 1)
        c_perp = polyline([[px0 + kx_ * k, py0 + ky_ * s, 0] for k, s in zip(ks, SIG_PERP)], EC, 6)
        c_par = polyline([[px0 + kx_ * k, py0 + ky_ * s, 0] for k, s in zip(ks, SIG_PAR0)], WHITE, 6)
        c_parq = polyline([[px0 + kx_ * k, py0 + ky_ * s, 0] for k, s in zip(ks, SIG_PARQ)], BAD, 6)
        legx = 4.4
        l1 = Text("across b: shrinks", font_size=TS, color=EC).move_to([legx, -1.6, 0])
        l2 = Text("about b: stays", font_size=TS, color=WHITE).move_to([legx, 0.25, 0])
        l3 = VGroup(Text("about b, with Q:", font_size=TS, color=BAD), Text("grows, no bound", font_size=TS, color=BAD)
                    ).arrange(DOWN, buff=0.1).move_to([legx, 1.75, 0])
        txt = ("Let's compute the sigma of the filter. For rotations across the vector, it shrinks with every measurement. "
               "For the rotation about the vector, a constant keeps its first value. Add process noise, and it grows "
               "without limit.")
        with self.S(txt, cite="M&C §5.6.1, p. 213, Eq. (5.140); NFBP §5.1.1, pp. 41–42; §5.2.1, pp. 43–44") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pax), FadeIn(paxl), FadeIn(yl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(c_perp), FadeIn(l1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(c_par), FadeIn(l2), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(c_parq), FadeIn(l3), run_time=1.2)

        with self.S("Divergence hides behind a small P. So check your Q, and check what your sensors can really see.",
                    cite="NFBP §2.3.2, p. 27; §5.2.1, p. 44", tone="key") as t:
            self.seq(t, [(Indicate(c_parq, color=BAD, scale_factor=1.0), 1.3), (Indicate(c_perp, color=EC, scale_factor=1.0), 1.2)])

    # ==================================================================
    # 5 · Smoothing with all the data
    # ==================================================================
    def ch_smooth(self):
        hd = self.heading("5 · Smoothing with all the data")
        x0, x1 = CX0 + 0.6, CX1 - 0.6
        yl = 0.6
        tl = ok(Line([x0, yl, 0], [x1, yl, 0], color=NC, stroke_width=4))
        n = 16
        xsz = np.linspace(x0 + 0.3, x1 - 0.3, n)
        zd = VGroup(*[Dot([x, yl, 0], radius=0.09, color=BC) for x in xsz])
        kk = 9
        fb = ok(BraceBetweenPoints([xsz[0], yl + 0.3, 0], [xsz[kk], yl + 0.3, 0], direction=UP, color=BC))
        fl = Text("filter at step k: data up to k", font_size=TS, color=BC).next_to(fb, UP, buff=0.12)
        kd = Dot([xsz[kk], yl, 0], radius=0.15, color=WHITE)
        kl = MathTex("k", font_size=MS, color=WHITE).next_to(kd, DOWN, buff=0.2)
        sb = ok(BraceBetweenPoints([xsz[-1], yl - 0.3, 0], [xsz[0], yl - 0.3, 0], direction=DOWN, color=EC))
        sl = Text("smoother: all the data", font_size=TS, color=EC).next_to(sb, DOWN, buff=0.12)
        sb.shift(0.55 * DOWN)
        sl.shift(0.55 * DOWN)
        txt = ("After a flight, you have all the data. The filter estimate at step k used only the measurements up to k. "
               "A smoother uses the later ones too.")
        with self.S(txt, cite="M&C §12.3.7.3, p. 468") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(tl), FadeIn(zd)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(kd), FadeIn(kl), FadeIn(fb), FadeIn(fl), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(sb), FadeIn(sl), run_time=1.2)

        fw = ok(arrow2([x0 + 0.3, 2.3, 0], [x1 - 0.3, 2.3, 0], BC, 7, 0.28))
        fwl = Text("1 · Kalman filter forward, store the results", font_size=TS, color=BC).next_to(fw, DOWN, buff=0.12)
        bw = ok(arrow2([x1 - 0.3, -0.1, 0], [x0 + 0.3, -0.1, 0], EC, 7, 0.28))
        bwl = Text("2 · backward from the last step", font_size=TS, color=EC).next_to(bw, DOWN, buff=0.12)
        self.fitw(fwl, x1 - x0)
        txt = ("The RTS smoother runs the Kalman filter forward, and stores its results. Then it runs backward, from the "
               "last step to the first. It starts from the filter's last estimate.")
        with self.S(txt, cite="M&C §12.3.7.3, p. 468, Eq. (12.138); NFBP Ch. 10, p. 95") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(fw), FadeIn(fwl)], keep=[hd, tl, zd], rt=1.2)
            self.at(t, T[1][0])
            self.play(GrowArrow(bw), FadeIn(bwl), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(zd[-1], color=EC, scale_factor=1.8), run_time=1.2)

        eqs = VGroup(
            MathTex(r"C_k = P^+_k F^T \big(P^-_{k+1}\big)^{-1}", font_size=MT, color=WHITE),
            MathTex(r"\hat{\mathbf x}^s_k = \hat{\mathbf x}^+_k + C_k\big(\hat{\mathbf x}^s_{k+1} - \hat{\mathbf x}^-_{k+1}\big)",
                    font_size=MT, color=EC),
            MathTex(r"P^s_k = P^+_k + C_k\big(P^s_{k+1} - P^-_{k+1}\big)C_k^T", font_size=MT, color=WHITE),
            MathTex(r"\hat{\mathbf x}^s_N = \hat{\mathbf x}^+_N,\quad P^s_N = P^+_N", font_size=MS, color=GREY_B),
        ).arrange(DOWN, buff=0.4)
        self.fitw(eqs, CX1 - CX0 - 0.6)
        eqs.move_to([0, 0.0, 0])
        txt = ("Each step back corrects the filter estimate. The gain C k multiplies the difference between the smoothed next "
               "state and the filter's prediction of it. The covariance follows the same pattern.")
        with self.S(txt, cite="M&C §12.3.7.3, p. 468, Eqs. (12.138)–(12.139)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eqs[0]), FadeIn(eqs[3])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(eqs[2]), run_time=1.2)

        # filter versus smoother on one track
        px0, px1 = CX0 + 0.6, 1.6
        yc = -0.15
        kx = (px1 - px0) / N_S
        ky = 2.6 / YMAX5
        ks = np.arange(1, N_S + 1)
        base = ok(Line([px0, yc, 0], [px1 + 0.1, yc, 0], color=NC, stroke_width=4))

        def bandpoly(sig, col, op):
            pts = [[px0 + kx * k, yc + ky * 2 * sig[k], 0] for k in ks] + \
                  [[px0 + kx * k, yc - ky * 2 * sig[k], 0] for k in ks[::-1]]
            return ok(Polygon(*pts, stroke_width=0, fill_color=col, fill_opacity=op))
        bf = bandpoly(SIG_F, BC, 0.3)
        bs = bandpoly(SIG_S, EC, 0.45)
        bf.set_z_index(-2)          # both bands below the error lines, so the blue line stays blue
        bs.set_z_index(-1)
        ef = polyline([[px0 + kx * k, yc + ky * E5_F[k], 0] for k in ks], BC, 5)
        es = polyline([[px0 + kx * k, yc + ky * E5_S[k], 0] for k in ks], EC, 5)
        leg = VGroup(Text("filter ± 2σ, error", font_size=TS, color=BC),
                     Text("smoother ± 2σ, error", font_size=TS, color=EC),
                     Text("position, 50 steps", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fitw(leg, CX1 - 1.9 - 0.1)
        leg.move_to([(1.9 + CX1) / 2, 1.2, 0])
        q = VGroup(Text("where does", font_size=TX, color=EC), Text("the smoother", font_size=TX, color=EC),
                   Text("help the least?", font_size=TX, color=EC)).arrange(DOWN, buff=0.12)
        self.fitw(q, CX1 - 1.9 - 0.1)
        q.move_to([(1.9 + CX1) / 2, -1.4, 0])
        with self.S("Before I show it. Where does the smoother help the least?", tone="question") as t:
            self.swap([FadeIn(base), FadeIn(bf), FadeIn(ef), FadeIn(leg[0]), FadeIn(leg[2]), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        endm = ok(Circle(radius=0.32, color=WHITE, stroke_width=5).move_to([px0 + kx * N_S, yc, 0]))
        a1 = VGroup(Text("at the end:", font_size=TX, color=WHITE), Text("smoother = filter", font_size=TX, color=WHITE)
                    ).arrange(DOWN, buff=0.12)
        self.fitw(a1, CX1 - 1.9 - 0.1)
        a1.move_to([(1.9 + CX1) / 2, -1.4, 0])
        txt = ("At the end. There it has no later data, so it equals the filter. Let's compute one track. Everywhere else, "
               "the smoother's band is narrower than the filter's.")
        with self.S(txt, cite="M&C §12.3.7.3, p. 468, Eq. (12.138)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(a1)], keep=[hd, base, bf, ef, leg[0], leg[2]], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(bs), Create(es), FadeIn(leg[1]), run_time=2.0)
            self.play(Create(endm), run_time=1.0)

        uses = VGroup(Text("ground: trajectory reconstruction,", font_size=TX, color=WHITE),
                      Text("help with filter tuning", font_size=TX, color=WHITE),
                      Text("M&C: gyro calibration smoother", font_size=TX, color=WHITE),
                      Text("not causal: no real-time loop", font_size=TX, color=BAD)).arrange(DOWN, buff=0.3)
        self.fitw(uses, CX1 - CX0 - 0.6)
        uses.move_to([0, 0.2, 0])
        txt = ("Ground analysts use smoothers to reconstruct trajectories, and to help tune filters. Markley and Crassidis "
               "use one to calibrate gyros. But a smoother needs later data, so it cannot run in real time.")
        with self.S(txt, cite="NFBP Ch. 10, p. 95; M&C §6.2.2, p. 246; §12.3.7.3, p. 468") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(uses[0]), FadeIn(uses[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(uses[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(uses[3]), run_time=1.0)

        fp = VGroup(Text("NFBP: RTS can have numerical problems;", font_size=TS, color=GREY_B),
                    Text("prefers the Fraser–Potter form", font_size=TS, color=GREY_B),
                    Text("this course: RTS, a simple structure", font_size=TS, color=EC)).arrange(DOWN, buff=0.2)
        self.fitw(fp, CX1 - CX0 - 0.6)
        fp.move_to([0, -2.1, 0])
        txt = ("One more note. NASA's report warns that the RTS form can have numerical problems. It prefers a form by "
               "Fraser and Potter. This course uses RTS, for its simple structure.")
        with self.S(txt, cite="NFBP Ch. 10, p. 95") as t:
            T = self.sent_times(t, txt)
            self.play(uses.animate.shift(0.6 * UP), run_time=0.8)
            self.play(FadeIn(fp[0]), FadeIn(fp[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fp[2]), run_time=1.0)

        k5 = VGroup(Text("filter: the past", font_size=40, color=BC),
                    Text("smoother: all the data, a smaller covariance", font_size=40, color=EC)).arrange(DOWN, buff=0.4)
        self.fitw(k5, CX1 - CX0 - 0.6)
        k5.move_to([0, 0.2, 0])
        txt = "The filter uses the past. The smoother uses all the data, and its covariance is smaller."
        with self.S(txt, cite="M&C §12.3.7.3, p. 468", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(k5[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(k5[1]), run_time=1.0)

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
        # 1: ellipse and error, the whitened circle
        c = mid(0)
        k = 0.36
        g = VGroup(ellipse(c + 1.0 * LEFT, np.zeros(2), P_E, k, sw=5),
                   ok(arrow2(c + 1.0 * LEFT, c + 1.0 * LEFT + k * to3(E_1), WHITE, 5, 0.16)),
                   ellipse(c + 1.15 * RIGHT, np.zeros(2), I2, k * 1.05, sw=5))
        out.append(VGroup(g, cap(0, MathTex(r"\epsilon = \mathbf e^T P^{-1}\mathbf e", font_size=MS))))
        # 2: the band with three averages
        c = mid(1)
        x0 = c[0] - 1.7
        kx, ky = 3.4 / N_MC, 1.75 / YMAX2
        yb = c[1] - 0.85
        band = ok(Rectangle(width=3.4, height=ky * (HI - LO), stroke_width=4, stroke_color=OKC, fill_color=OKC,
                            fill_opacity=0.5).move_to([c[0], yb + ky * (LO + HI) / 2, 0]))
        g = VGroup(band, *[polyline([[x0 + kx * i, yb + ky * v, 0] for i, v in enumerate(ANEES[r])], col, 4)
                           for r, col in ((0.25, BAD), (4.0, BC))],
                   polyline([[x0 + kx * i, yb + ky * v, 0] for i, v in enumerate(ANEES[1.0])], EC, 4))
        out.append(VGroup(g, cap(1, Text("the 95 % band", font_size=TS))))
        # 3: autocorrelation bars
        c = mid(2)
        bx = c[0] - 1.6
        g = VGroup(ok(Line([bx, c[1] - 0.6, 0], [bx + 3.3, c[1] - 0.6, 0], color=NC, stroke_width=4)))
        for i, (a_, b_) in enumerate(zip(AC_OK, AC_BAD)):
            g.add(ok(Rectangle(width=0.12, height=max(abs(1.3 * a_), 0.02), stroke_width=0, fill_color=EC, fill_opacity=0.9)
                     .move_to([bx + 0.2 + 0.4 * i, c[1] - 0.6 + 1.3 * a_ / 2, 0])))
            g.add(ok(Rectangle(width=0.12, height=1.3 * b_, stroke_width=0, fill_color=BAD, fill_opacity=0.9)
                     .move_to([bx + 0.34 + 0.4 * i, c[1] - 0.6 + 1.3 * b_ / 2, 0])))
        out.append(VGroup(g, cap(2, Text("NIS and whiteness", font_size=TS))))
        # 4: divergence and the unobservable direction
        c = mid(3)
        g = VGroup(cube_mob(c + 0.9 * LEFT + 0.35 * DOWN, 0.4, k=0.55),
                   ok(arrow2(c + 0.9 * LEFT, c + 0.9 * LEFT + 0.95 * UP, BC, 5, 0.18)))
        kx4, ky4 = 1.8 / 150, 0.75 / YMAX4
        g.add(polyline([[c[0] + 0.0 + kx4 * i, c[1] + ky4 * v, 0] for i, v in enumerate(E4_BAD)], BAD, 4))
        out.append(VGroup(g, cap(3, Text("divergence", font_size=TS))))
        # 5: filter versus smoother bands
        c = mid(4)
        x0 = c[0] - 1.6
        kx5, ky5 = 3.2 / N_S, 0.5
        ks = np.arange(1, N_S + 1)

        def bp(sig, col, op):
            pts = [[x0 + kx5 * i, c[1] + ky5 * 2 * sig[i], 0] for i in ks] + \
                  [[x0 + kx5 * i, c[1] - ky5 * 2 * sig[i], 0] for i in ks[::-1]]
            return ok(Polygon(*pts, stroke_width=0, fill_color=col, fill_opacity=op))
        g = VGroup(bp(SIG_F, BC, 0.35), bp(SIG_S, EC, 0.5))
        out.append(VGroup(g, cap(4, Text("filter vs smoother", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("NEES measures the error in units of the ellipse. A consistent filter stays inside the chi square band. "
               "Above it, the filter is overconfident. Below it, the filter is pessimistic. NIS and whiteness work on "
               "real data. A small Q causes divergence, and an unobservable state is never learned. And the smoother "
               "uses all the data.")
        with self.S(txt, cite="Chen et al. 2023, §III.A–B, pp. 6–7; Chen et al. 2018, §II.A, p. 2; M&C pp. 454, 468; "
                    "NFBP §2.3.2, p. 27", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EC, scale_factor=1.05), run_time=0.9)
            for k, j in ((1, 1), (4, 2), (5, 3), (6, 4)):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[j], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EC),
                     Text("four functions  ·  gnclab check m05.L4", font_size=TX, color=GREY_B),
                     Text("derive D7 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the four functions, and run the lesson check. Then derive D seven on "
               "paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
