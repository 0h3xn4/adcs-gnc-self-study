"""m05.L3 - From continuous to discrete models (animated lecture).

Built on the approved M01 lectures and M05 L1/L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M05):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration uses
  (asserted below): the shear of the cart's phase plane by Phi, the first-order spiral of a mass on a
  spring, the zero-order-hold step of the cart, the window averages of white noise, the Monte Carlo
  cloud of the noisy cart after one step, and the random-walk and Gauss-Markov traces;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m05.py, lesson m05 L3): the lecture never shows or says the process-noise
matrix of the constant-velocity model or any of its elements (derivation D5, drill g_cv_qd), the exact
discrete Gauss-Markov form or its stationary variance (derivation D6, drills g_gm, g_gm_qc), a closed
form of Gamma for a scalar system (drill g_zoh_scalar), the block matrix of the zero-order-hold trick,
or which block of Van Loan's exponential is which and how they combine (the lesson's "find out which").
It does not compute the gyro noise per sample from a datasheet value or the bias change after a given
time (drills g_arw, g_rrw), and it does not work the "Check yourself" case of a filter moved from
100 Hz to 400 Hz. Inside this file, Gamma and Q_d are computed only from the lesson's integrals by
numerical quadrature, and the Gauss-Markov stationary variance with a generic Lyapunov solver: no
closed form and no Van Loan block formula appears in the code.

Course conventions (lesson m05 L3): x_dot = A x + B u + G w; Phi = e^(A dt); x_(k+1) = Phi x_k + Gamma u_k,
Gamma = int_0^dt e^(A s) ds B; E[w(t) w(s)^T] = Q_c delta(t - s); Q_d = int_0^dt e^(A s) G Q_c G^T
e^(A^T s) ds. M&C write F for the continuous A (Eqs. 12.44-12.51, 6.56-6.59). Every cited narration
block is listed in L3_discretization.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import quad_vec
from scipy.linalg import expm, solve_continuous_lyapunov

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map, matrix_tex)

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
DOT_C = WHITE                     # states, samples
EC = YELLOW                       # exact result, highlights
NC = GREY_B                       # axes, captions
BC = "#58c4dd"                    # inputs, the held (sampled) signal, white noise
BAD = RED                         # first-order shortcuts where they fail
OKC = GREEN                       # Gauss-Markov (bounded)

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


def quad_int(f, a, b):
    """Numerical integral of a matrix-valued function (the lesson's integrals, nothing else)."""
    return quad_vec(f, a, b, epsabs=1e-13, epsrel=1e-12)[0]


# chapter 1: the cart (double integrator), x = [p, v], p_dot = v, v_dot = 0
A_C = np.array([[0.0, 1.0], [0.0, 0.0]])
DT1 = 0.5
PHI1 = expm(A_C * DT1)
assert np.allclose(A_C @ A_C, 0.0)                                       # "A squared is zero"
assert np.allclose(PHI1, I2 + A_C * DT1) and np.allclose(PHI1, [[1.0, 0.5], [0.0, 1.0]])
SQ = np.array([[p, v] for v in np.linspace(0.0, 2.0, 5) for p in np.linspace(-1.0, 1.0, 5)])
SQ1 = SQ @ PHI1.T
assert np.allclose(SQ1[:, 0] - SQ[:, 0], 0.5 * SQ[:, 1])                  # "adds half the velocity"

# chapter 1 trap: a mass on a spring (omega = 1 rad/s), 21 steps per cycle
A_O = np.array([[0.0, 1.0], [-1.0, 0.0]])
N_O = 21
DT_O = 2 * np.pi / N_O
PHI_O = expm(A_O * DT_O)
PHI_O1 = I2 + A_O * DT_O
X_O0 = np.array([1.0, 0.0])
EXACT_O = np.array([np.linalg.matrix_power(PHI_O, k) @ X_O0 for k in range(N_O + 1)])
FIRST_O = np.array([np.linalg.matrix_power(PHI_O1, k) @ X_O0 for k in range(N_O + 1)])
assert np.allclose(np.linalg.norm(EXACT_O, axis=1), 1.0) and np.allclose(EXACT_O[-1], X_O0, atol=1e-12)
GROW_O = np.linalg.norm(FIRST_O[-1]) / np.linalg.norm(X_O0)
assert 2.4 < GROW_O < 2.6 and f"{GROW_O:.1f}" == "2.5"                   # "two and a half times too large"

# chapter 2: zero-order hold, the cart pushed by a held acceleration u (B = [0, 1])
B_C = np.array([[0.0], [1.0]])
DT2 = 1.0
PHI2 = expm(A_C * DT2)
GAM2 = quad_int(lambda s: expm(A_C * s), 0.0, DT2) @ B_C                   # the lesson's integral, numerically
X20 = np.array([0.0, 1.0])                                                # at 0 m, 1 m/s
U2 = 2.0                                                                  # 2 m/s^2, held for 1 s
PX2 = PHI2 @ X20
GU2 = (GAM2 * U2).ravel()
X21 = PX2 + GU2
assert np.allclose(PX2, [1.0, 1.0]) and np.allclose(GU2, [1.0, 2.0]) and np.allclose(X21, [2.0, 3.0])


def cart_path(t):
    """The continuous solution with u held: p = p0 + v0 t + u t^2 / 2 (checked against fine RK4)."""
    return X20[0] + X20[1] * t + 0.5 * U2 * t * t


def _rk4_cart(n=400):
    x, h = X20.copy(), DT2 / n
    f = lambda x_: A_C @ x_ + B_C.ravel() * U2
    for _ in range(n):
        k1 = f(x); k2 = f(x + h / 2 * k1); k3 = f(x + h / 2 * k2); k4 = f(x + h * k3)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return x


assert np.allclose(_rk4_cart(), X21, atol=1e-12) and abs(cart_path(DT2) - X21[0]) < 1e-12   # "lands exactly"
assert abs(np.linalg.det(A_C)) == 0.0                                      # "its determinant is zero"

# chapter 3: white noise of density Q_c = 1 averaged over windows of 0.02 s and 0.18 s
QC3 = 1.0
DTF = 0.002                                                               # fine simulation step
DTA, DTB = 0.02, 0.18
NA, NB = int(round(DTA / DTF)), int(round(DTB / DTF))
T3 = 1.8
_rng3 = np.random.default_rng(11)
W_FINE = _rng3.standard_normal(int(round(T3 / DTF))) * np.sqrt(QC3 / DTF)   # discrete stand-in for w(t)
AVG_A = W_FINE.reshape(-1, NA).mean(axis=1)
AVG_B = W_FINE.reshape(-1, NB).mean(axis=1)
assert len(AVG_A) == 90 and len(AVG_B) == 10
assert np.allclose(AVG_B, AVG_A.reshape(-1, NB // NA).mean(axis=1))      # the long window averages the short ones
_mc3 = np.random.default_rng(12).standard_normal((40000, NB)) * np.sqrt(QC3 / DTF)
VAR_A = _mc3[:, :NA].mean(axis=1).var()
VAR_B = _mc3.mean(axis=1).var()
assert abs(VAR_A / (QC3 / DTA) - 1) < 0.03 and abs(VAR_B / (QC3 / DTB) - 1) < 0.03   # variance = Q_c / dt
assert np.std(AVG_B) < np.std(AVG_A)                                     # "a longer window, a smaller spread"

# chapter 4: the cart with white acceleration noise (G = [0, 1], PSD q = 1 m^2/s^3), one step of 1 s
G_C = np.array([[0.0], [1.0]])
Q4 = 1.0
DT4 = 1.0
QD4 = quad_int(lambda s: expm(A_C * s) @ G_C @ G_C.T * Q4 @ expm(A_C.T * s), 0.0, DT4)   # the lesson's integral
QS4 = G_C @ G_C.T * Q4 * DT4                                                             # M&C Eq. (6.59b)
assert QS4[0, 0] == 0.0 and QS4[0, 1] == 0.0                                             # "no variance on position"
RHO4 = QD4[0, 1] / np.sqrt(QD4[0, 0] * QD4[1, 1])
assert QD4[0, 0] > 0.1 and RHO4 > 0.8                                                     # spreads, tilted
assert np.allclose(QD4[1, 1], QS4[1, 1])                                                  # same velocity spread
N_MC4, N_SUB4 = 2000, 400
_rng4 = np.random.default_rng(21)
_h = DT4 / N_SUB4
_p, _v = np.zeros(N_MC4), np.zeros(N_MC4)
for _k in range(N_SUB4):                       # exact one-substep update of the double integrator, white kicks
    _dw = _rng4.standard_normal(N_MC4) * np.sqrt(Q4 * _h)
    _p += _v * _h + 0.5 * _dw * _h
    _v += _dw
CLOUD4 = np.c_[_p, _v]
P_MC4 = np.cov(CLOUD4.T)
assert np.allclose(P_MC4, QD4, atol=0.08)                                                 # the cloud fits Q_d
# Van Loan's block matrix (shown, with symbols only): its exponential is computed, the blocks are not named
VL_M = np.block([[-A_C, G_C @ G_C.T * Q4], [np.zeros((2, 2)), A_C.T]]) * DT4
VL_E = expm(VL_M)
assert np.allclose(VL_E[2:, :2], 0.0)                                                      # lower-left block is zero

# chapter 5: random walk (PSD K^2 = 1) and first-order Gauss-Markov (tau = 10 s, same PSD), step 0.5 s
K5 = 1.0
TAU5 = 10.0
DT5 = 0.5
T5 = 100.0
N5 = int(round(T5 / DT5))
A_GM = np.array([[-1.0 / TAU5]])
PHI_GM = expm(A_GM * DT5)[0, 0]
QD_GM = quad_int(lambda s: np.array([[np.exp(-2 * s / TAU5) * K5 ** 2]]), 0.0, DT5)[0, 0]  # the lesson's integral
P_SS = solve_continuous_lyapunov(A_GM, -np.array([[K5 ** 2]]))[0, 0]                     # generic Lyapunov solver
assert abs(PHI_GM ** 2 * P_SS + QD_GM - P_SS) < 1e-12                                     # discrete form keeps P_SS
_rng5 = np.random.default_rng(38)
N_TR = 5
RW5 = np.zeros((N_TR, N5 + 1))
GM5 = np.zeros((N_TR, N5 + 1))
for _k in range(N5):
    _n = _rng5.standard_normal((2, N_TR))
    RW5[:, _k + 1] = RW5[:, _k] + np.sqrt(K5 ** 2 * DT5) * _n[0]          # NFBP Eq. (5.15), var K^2 dt
    GM5[:, _k + 1] = PHI_GM * GM5[:, _k] + np.sqrt(QD_GM) * _n[1]
T5S = np.arange(N5 + 1) * DT5
P_GM = [0.0]                                                                              # GM variance from x(0) = 0
for _k in range(N5):
    P_GM.append(PHI_GM ** 2 * P_GM[-1] + QD_GM)                                           # P_(k+1) = Phi P Phi^T + Q_d
P_GM = np.array(P_GM)
P_RW = K5 ** 2 * T5S
assert np.all(np.diff(P_GM) > 0) and abs(P_GM[-1] / P_SS - 1) < 1e-4                      # "levels off at a finite value"
assert np.allclose(P_GM[:2], P_RW[:2], rtol=0.06)                                         # starts like a random walk
assert np.max(np.abs(GM5)) < 2.6 * np.sqrt(P_SS)                                          # stays near its band
assert 2 * np.sqrt(K5 ** 2 * T5) > 4 * 2 * np.sqrt(P_SS)                                  # RW envelope far wider at the end
assert np.max(np.abs(RW5)) < 2.1 * np.sqrt(K5 ** 2 * T5)


# ----------------------------------------------------------------------------
# drawing helpers (as in M05 L1/L2)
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


def chip(text, color, w=2.2, h=0.95, fs=TX):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))


def to3(p):
    return np.array([p[0], p[1], 0.0])


def sqrt_cov(P):
    w, V = np.linalg.eigh(P)
    return V @ np.diag(np.sqrt(np.clip(w, 0, None)))


def ellipse(O, m, P, k, n_sig=2.0, color=EC, sw=6):
    Sq = sqrt_cov(P)
    ts = np.linspace(0, 2 * np.pi, 121)
    return polyline([O + k * to3(m + n_sig * Sq @ np.array([np.cos(t), np.sin(t)])) for t in ts], color, sw)


def cloud(O, pts, k, r=0.04, color=DOT_C, opacity=0.8):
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


def stairs(x0, dx, vals, y0, ky, color, sw=5):
    """A held (zero-order-hold) signal: value i over [x0 + i dx, x0 + (i+1) dx] (scene coords)."""
    pts = []
    for i, v in enumerate(vals):
        pts += [[x0 + i * dx, y0 + ky * v, 0], [x0 + (i + 1) * dx, y0 + ky * v, 0]]
    return polyline(pts, color, sw)


class Lecture(LectureScene):
    lecture_id = "m05.L3"
    title = "From continuous to discrete models"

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
        self.ch_phi()
        self.ch_zoh()
        self.ch_density()
        self.ch_qd()
        self.ch_sensors()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def shuttle(self, c, ang):
        """A plain delta-wing sketch, nose along `ang` (radians), centred at c."""
        body = Polygon([1.3, 0, 0], [0.55, 0.22, 0], [-0.5, 0.75, 0], [-0.9, 0.75, 0], [-0.75, 0.22, 0],
                       [-0.95, 0.0, 0], [-0.75, -0.22, 0], [-0.9, -0.75, 0], [-0.5, -0.75, 0], [0.55, -0.22, 0],
                       stroke_color=WHITE, stroke_width=4, fill_color=GREY_D, fill_opacity=1)
        flame = Polygon([-0.95, 0.12, 0], [-1.6, 0.0, 0], [-0.95, -0.12, 0], stroke_width=0, fill_color=ORANGE,
                        fill_opacity=0.9)
        g = VGroup(flame, body).rotate(ang, about_point=ORIGIN).shift(c)
        ok(body, flame)
        return g

    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 5 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # sketch: a vehicle in a burn, the nominal velocity increment and a cone of direction errors
        c0 = np.array([-4.6, -0.9, 0])
        ang = 25 * DEGREES
        sh = self.shuttle(c0, ang)
        tip0 = c0 + 1.4 * np.array([np.cos(ang), np.sin(ang), 0])
        dv = ok(arrow2(tip0, tip0 + 2.6 * np.array([np.cos(ang), np.sin(ang), 0]), WHITE, 7, 0.28))
        cone = VGroup(*[dashed(tip0, tip0 + 2.1 * np.array([np.cos(ang + s * 0.22), np.sin(ang + s * 0.22), 0]), EC, 5)
                        for s in (-1, 1)])
        dvl = MathTex(r"\Delta\mathbf v", font_size=MT, color=WHITE).next_to(dv.get_end(), UP, buff=0.15)
        sk = Text("sketch", font_size=TS, color=GREY_B).move_to([LX, -2.8, 0])
        facts = VGroup(VGroup(Text("Space Shuttle,", font_size=TX, color=WHITE),
                              Text("powered flight:", font_size=TX, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.12),
                       Text("burn direction errors", font_size=TS, color=EC),
                       Text("as process noise, from", font_size=TS, color=GREY_B),
                       Text("a continuous model", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT,
                                                                                    buff=0.22)
        self.fitw(facts, RW - 0.3)
        facts.move_to([RX + 0.1, 0.6, 0])
        src = Text("source: NFBP, NASA 2018", font_size=TS, color=GREY_B).move_to([RX, -2.8, 0])
        txt = ("Welcome to lesson three of Module five. NASA's navigation best practice report describes process noise "
               "for errors in the direction of a burn. It starts from a continuous noise model. The Space Shuttle used a "
               "version of it during powered flight.")
        with self.S(txt, cite="NFBP §2.2.3.2, p. 18, Eqs. (2.50)–(2.51)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeOut(card), FadeIn(sh), GrowArrow(dv), FadeIn(dvl), FadeIn(sk), FadeIn(facts[0]),
                      FadeIn(src), run_time=1.2)
            self.play(Create(cone), FadeIn(facts[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(facts[2]), FadeIn(facts[3]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(facts[0], color=WHITE, scale_factor=1.05), run_time=1.2)

        # the warning: a hand-tuned Q and a change of the step
        y1, y2 = 1.2, -0.6
        x0, x1 = -6.0, -0.9
        row1 = VGroup(ok(Line([x0, y1, 0], [x1, y1, 0], color=NC, stroke_width=4)),
                      *[ok(Line([x, y1 - 0.18, 0], [x, y1 + 0.18, 0], color=WHITE, stroke_width=5))
                        for x in np.linspace(x0, x1, 5)])
        row2 = VGroup(ok(Line([x0, y2, 0], [x1, y2, 0], color=NC, stroke_width=4)),
                      *[ok(Line([x, y2 - 0.18, 0], [x, y2 + 0.18, 0], color=EC, stroke_width=5))
                        for x in np.linspace(x0, x1, 9)])
        l1 = MathTex(r"\Delta t", font_size=MS, color=WHITE).next_to(row1, UP, buff=0.25)
        l2 = MathTex(r"\Delta t / 2", font_size=MS, color=EC).next_to(row2, UP, buff=0.25)
        qc = chip("Q set by hand", WHITE, w=4.2, fs=TX).move_to([RX, 1.2, 0])
        bad = VGroup(Text("step changed:", font_size=TX, color=BAD),
                     Text("the tuning is invalid", font_size=TX, color=BAD)).arrange(DOWN, buff=0.15).move_to([RX, -0.7, 0])
        txt = ("The same report warns you. If you choose the process noise without regard for the dynamics, a change "
               "of the time step invalidates your tuning.")
        with self.S(txt, cite="NFBP §2.2.3, p. 17") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(row1), FadeIn(l1), FadeIn(qc)], rt=1.0)
            self.at(t, T[1][0] + 1.0)
            self.play(FadeIn(row2), FadeIn(l2), run_time=1.2)
            self.play(FadeIn(bad), qc[0].animate.set_stroke(BAD), qc[1].animate.set_color(BAD), run_time=1.2)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module five, lesson three. In lesson two, the filter got F and Q as given. Today you compute them "
               "from a continuous model. Lesson four then tests the filter. And in Module six, you build a full gyro model "
               "from these blocks.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Circumscribe(mods[5], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)

        # recap of M05 L2 -------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("First, a short look back. The prediction pushed the cloud through F, and Q made it grow. The update "
               "added K times the surprise. And with Q equal to zero, the filter was batch least squares.")
        with self.S(txt, cite="M&C §12.3.7.1, pp. 464–466, Eqs. (12.122), (12.129), (12.131); §12.3.3, p. 453") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ turn $A$ and $B$ into $\Phi$ and $\Gamma$ (matrix exponential)", font_size=MS),
            Tex(r"2 $\,\cdot\,$ compute $Q_d$ with Van Loan's method", font_size=MS),
            Tex(r"3 $\,\cdot\,$ model white noise, random walk, Gauss--Markov", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, you turn A and B into Phi and Gamma, with the matrix "
               "exponential. Second, you compute Q d with Van Loan's method. Third, you model sensor errors as white noise, "
               "random walk, and Gauss Markov processes.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One step of physics: Φ", "Hold the input: Γ", "White noise is a density",
                        "Noise over one step", "Three sensor error models", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.1)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        kt = 0.33
        P_PLUS = np.diag([4.0, 1.0])
        F = np.array([[1.0, 1.0], [0.0, 1.0]])
        P_MINUS = F @ P_PLUS @ F.T + 0.25 * I2
        # 1: predict: tilt and grow
        c = mid(0)
        g = VGroup(ellipse(c, np.array([-1.6, 0.0]), P_PLUS, kt * 0.8, sw=5, color=GREY_B),
                   ellipse(c, np.array([1.6, 0.0]), P_MINUS, kt * 0.8, sw=5))
        out.append(VGroup(g, cap(0, MathTex(r"P^- = F P^+ F^T + Q", font_size=MS))))
        # 2: update: a strip and the corrected ellipse
        c = mid(1)
        strip = ok(Rectangle(width=0.55, height=2.6, stroke_width=0, fill_color=BC, fill_opacity=0.3).move_to(c + 0.7 * RIGHT))
        sline = ok(Line(c + 0.7 * RIGHT + 1.3 * DOWN, c + 0.7 * RIGHT + 1.3 * UP, color=BC, stroke_width=5))
        Pm = P_MINUS
        H = np.array([[1.0, 0.0]])
        Pp = np.linalg.inv(np.linalg.inv(Pm) + H.T @ H)
        g = VGroup(strip, sline, ellipse(c, np.array([-0.3, 0.0]), Pm, kt * 0.8, sw=5),
                   ellipse(c, np.array([1.2, 0.0]), Pp, kt * 0.8, sw=5, color=WHITE))
        out.append(VGroup(g, cap(1, MathTex(r"\hat{\mathbf x}^+ = \hat{\mathbf x}^- + K\nu", font_size=MS))))
        # 3: Q = 0: a line and rings
        c = mid(2)
        rng = np.random.default_rng(7)
        z = 1.2 + rng.standard_normal(16)
        est, P = [0.0], 4.0
        x = 0.0
        for zz in z:
            Kk = P / (P + 1.0)
            x, P = x + Kk * (zz - x), (1 - Kk) * P
            est.append(x)
        org = c + np.array([-1.6, -0.9, 0])
        sx, sy = 3.2 / 16, 0.8
        g = VGroup(polyline([org + np.array([sx * k, sy * (e + 0.6), 0]) for k, e in enumerate(est)], EC, 5),
                   *[ok(Circle(radius=0.08, color=BC, stroke_width=4).move_to(org + np.array([sx * k, sy * (est[k] + 0.6), 0])))
                     for k in range(0, 17, 2)])
        out.append(VGroup(g, cap(2, Text("Q = 0: least squares", font_size=TS))))
        return out

    # ==================================================================
    # 1 · One step of physics: Phi
    # ==================================================================
    def cart(self, x, y, color=WHITE, opacity=1.0):
        body = RoundedRectangle(width=1.1, height=0.5, corner_radius=0.08, stroke_color=color, stroke_width=4,
                                fill_color=GREY_D, fill_opacity=1).move_to([x, y + 0.42, 0])
        wh = VGroup(*[Circle(radius=0.12, color=color, stroke_width=4, fill_color=BLACK, fill_opacity=1)
                      .move_to([x + s * 0.33, y + 0.12, 0]) for s in (-1, 1)])
        g = VGroup(body, wh)
        ok(body, *wh)
        if opacity < 1:
            g.set_opacity(opacity)
        return g

    def ch_phi(self):
        hd = self.heading("1 · One step of physics: Φ")
        ty = -0.6
        track = ok(Line([CX0 + 0.2, ty, 0], [LBOX[1] - 0.1, ty, 0], color=NC, stroke_width=5))
        xs0, xs1 = -5.9, -1.6
        cart = self.cart(xs0, ty)
        varr = ok(arrow2([xs0 - 0.2, ty + 1.1, 0], [xs0 + 0.9, ty + 1.1, 0], EC, 6, 0.22))
        vl = MathTex(r"v", font_size=MS, color=EC).next_to(varr, UP, buff=0.1)
        vg = VGroup(cart, varr, vl)
        eqs = VGroup(MathTex(r"\dot p = v", font_size=MT), MathTex(r"\dot v = 0", font_size=MT)).arrange(DOWN, buff=0.3)
        ax_eq = VGroup(MathTex(r"\dot{\mathbf x} = A\,\mathbf x,\quad A =", font_size=MT),
                       matrix_tex([[0, 1], [0, 0]], decimals=0, font_size=MT)).arrange(RIGHT, buff=0.15)
        self.fitw(ax_eq, RW - 0.2)
        eqs.move_to([RX, 1.8, 0])
        ax_eq.move_to([RX, 0.15, 0])
        txt = ("Picture a cart on a frictionless track. Its state is position and velocity. The position changes with "
               "the velocity, and the velocity stays constant. That is x dot equals A x.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(track), FadeIn(vg)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(eqs), vg.animate.shift((xs1 - xs0) * RIGHT), run_time=2.4, rate_func=linear)
            self.at(t, T[3][0])
            self.play(FadeIn(ax_eq), run_time=1.0)

        # samples: snapshots every dt
        snaps = VGroup(*[self.cart(x, ty, color=BC, opacity=0.55) for x in np.linspace(xs0, xs1, 4)])
        ticks = VGroup(*[MathTex(s, font_size=MS, color=BC).move_to([x, ty - 0.55, 0])
                         for s, x in zip([r"k", r"k{+}1", r"k{+}2", r"k{+}3"], np.linspace(xs0, xs1, 4))])
        phi = VGroup(MathTex(r"\Phi = e^{A\Delta t}", font_size=MT, color=EC),
                     MathTex(r"= I + A\Delta t + \tfrac{1}{2}A^2\Delta t^2 + \dots", font_size=MS)).arrange(DOWN, buff=0.3)
        self.fitw(phi, RW - 0.2)
        phi.move_to([RX, -1.9, 0])
        nxt = MathTex(r"\mathbf x_{k+1} = \Phi\,\mathbf x_k", font_size=MT, color=EC).move_to([LX, 1.6, 0])
        txt = ("Your filter sees the state only once per time step, delta t. Over one step, the state is multiplied by Phi, the "
               "matrix exponential of A delta t. As a series, that is I, plus A delta t, plus one half A squared delta t "
               "squared, and so on.")
        with self.S(txt, cite="M&C §12.1.3, pp. 435–436, Eqs. (12.46), (12.47a), (12.50)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(snaps), FadeIn(ticks), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(nxt), FadeIn(phi[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(phi[1]), run_time=1.2)

        q = Text("how many terms?", font_size=TX, color=EC)
        self.fitw(q, LW - 0.2)
        q.move_to([LX, 2.4, 0])
        with self.S("Before I show it. For the cart, how many terms do you need?", tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        # the shear of the phase plane by Phi (dt = 0.5 s)
        kp = 1.05
        O = np.array([LX - 1.0, -1.9, 0])
        ax, axl = axes2(O, 1.7, 3.6, 0.6, 3.6, "position", "velocity")
        sq_pts = lambda S_: [O + kp * to3(p) for p in S_]
        corners = np.array([[-1.0, 0.0], [1.0, 0.0], [1.0, 2.0], [-1.0, 2.0], [-1.0, 0.0]])
        box0 = polyline(sq_pts(corners), WHITE, 5)
        box1 = polyline(sq_pts(corners @ PHI1.T), EC, 6)
        dots0 = cloud(O, SQ, kp, r=0.07)
        dots1 = cloud(O, SQ1, kp, r=0.07, color=EC)
        a2 = MathTex(r"A^2 = 0", font_size=MT, color=EC)
        pm = VGroup(MathTex(r"\Phi = I + A\Delta t =", font_size=MS), MathTex(r"\left[\,\begin{array}{cc}" + " \\\\ ".join(" & ".join(f"{v:g}" for v in r) for r in PHI1)
                                + r"\end{array}\,\right]", font_size=MS)
                    ).arrange(RIGHT, buff=0.15)
        dtl = MathTex(r"\Delta t = 0.5\ \mathrm s", font_size=MS, color=GREY_B)
        right = VGroup(a2, pm, dtl).arrange(DOWN, buff=0.45)
        self.fitw(right, RW - 0.2)
        right.move_to([RX, 0.2, 0])
        txt = ("Only two. A squared is zero, so the series stops. Let's compute it for half a second. So Phi adds half the "
               "velocity to the position. Every state shears sideways.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(axl), FadeIn(box0), FadeIn(dots0), FadeIn(a2)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(pm), FadeIn(dtl), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Transform(box0, box1), Transform(dots0, dots1), run_time=2.2)

        fl = VGroup(Text("Φ = the F", font_size=TX, color=EC), Text("of your filter", font_size=TX, color=EC)
                    ).arrange(DOWN, buff=0.12)
        self.fitw(fl, RW - 0.2)
        fl.move_to([RX, -2.3, 0])
        txt = "In plain words, Phi carries any state one step forward. In this course, Phi is the F of your filter."
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(dots0, color=EC, scale_factor=1.05), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(fl), run_time=1.0)

        # the trap: I + A dt on a mass on a spring
        ko = 0.95
        O2 = np.array([LX, -0.15, 0])
        ax2, axl2 = axes2(O2, 2.85, 2.85, 2.8, 2.75, None, None)
        circ = ok(Circle(radius=ko, color=GREY_B, stroke_width=4).move_to(O2))
        ex_d = cloud(O2, EXACT_O[:-1], ko, r=0.07, color=EC, opacity=1.0)
        fo_line = polyline([O2 + ko * to3(p) for p in FIRST_O], BAD, 5)
        fo_d = cloud(O2, FIRST_O, ko, r=0.07, color=BAD, opacity=1.0)
        warn = VGroup(MathTex(r"\Phi \approx I + A\Delta t", font_size=MT, color=BAD),
                      Text("first order only", font_size=TX, color=BAD),
                      VGroup(Text("NFBP: “appears to be", font_size=TS, color=GREY_B),
                             Text("a poor choice", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12),
                      Text("for many applications”", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.25)
        warn[3].next_to(warn[2], DOWN, buff=0.12)
        self.fitw(warn, RW - 0.2)
        warn.move_to([RX, 0.9, 0])
        txt = ("The trap is to keep only the first two terms, the identity plus A delta t. That is only a first order approximation. NASA's report says it "
               "appears to be a poor choice for many applications.")
        with self.S(txt, cite="M&C §6.2.2, p. 251, Eq. (6.59a); NFBP §2.2.2, p. 16, Table 1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(warn[0]), FadeIn(warn[1])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(warn[2]), FadeIn(warn[3]), run_time=1.0)

        sp = VGroup(Text("mass on a spring,", font_size=TS, color=GREY_B),
                    Text("21 steps per cycle", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        lab_e = Text("exact Φ", font_size=TS, color=EC)
        lab_f = Text("I + AΔt", font_size=TS, color=BAD)
        grow = MathTex(r"\times %.1f" % GROW_O, font_size=MT, color=BAD)
        side = VGroup(sp, VGroup(lab_e, lab_f).arrange(DOWN, aligned_edge=LEFT, buff=0.2), grow).arrange(DOWN, buff=0.4)
        self.fitw(side, RW - 0.2)
        side.move_to([RX, -1.6, 0])
        txt = ("Let's compute it for a mass on a spring, in twenty one steps per cycle. The exact Phi stays on the circle. "
               "The first order version spirals outward. After one cycle, the swing is about two and a half times too "
               "large.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax2), FadeIn(circ), FadeIn(sp), warn[2:].animate.set_opacity(0),
                       VGroup(warn[0], warn[1]).animate.move_to([RX, 1.9, 0])], keep=[hd, warn], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in ex_d], lag_ratio=0.1), FadeIn(lab_e), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Create(fo_line), LaggedStart(*[FadeIn(d) for d in fo_d], lag_ratio=0.1), FadeIn(lab_f),
                      run_time=2.6)
            self.at(t, T[3][0])
            self.play(FadeIn(grow), Indicate(fo_d[-1], color=BAD, scale_factor=1.6), run_time=1.2)

        keq1 = MathTex(r"\Phi = e^{A\Delta t}", font_size=56, color=EC).move_to([RX, 0.55, 0])
        assert keq1.get_top()[1] < warn[1].get_bottom()[1] - 0.15 and keq1.get_bottom()[1] > side.get_top()[1] + 0.15
        with self.S("One step of physics is one matrix exponential. Phi equals e to the A delta t.",
                    cite="M&C §12.1.3, p. 435, Eq. (12.47a)", tone="key") as t:
            self.play(FadeIn(keq1, scale=0.9), Indicate(ex_d, color=EC, scale_factor=1.05), run_time=1.5)
            self.play(Circumscribe(keq1, color=EC, stroke_width=5, buff=0.15), run_time=1.2)

    # ==================================================================
    # 2 · Hold the input: Gamma
    # ==================================================================
    def ch_zoh(self):
        hd = self.heading("2 · Hold the input: Γ")
        # a smooth command and its zero-order hold
        x0, x1 = CX0 + 0.5, LBOX[1] - 0.3
        y0 = -0.6
        ts = np.linspace(0.0, 6.0, 200)
        u = lambda t_: 1.4 * np.sin(0.9 * t_ + 0.3) + 0.4 * np.sin(2.1 * t_)
        kx = (x1 - x0) / 6.0
        ky = 0.85
        ax, axl = axes2(np.array([x0, y0, 0]), 0.1, x1 - x0 + 0.1, 2.2, 2.9, "time", None)
        smooth = polyline([[x0 + kx * t_, y0 + ky * u(t_), 0] for t_ in ts], WHITE, 5)
        held = stairs(x0, kx, [u(k) for k in range(6)], y0, ky, BC, 6)
        sdots = VGroup(*[ok(Dot([x0 + kx * k, y0 + ky * u(k), 0], radius=0.09, color=BC)) for k in range(6)])
        ll = VGroup(Text("command", font_size=TS, color=WHITE), Text("held", font_size=TS, color=BC)).arrange(RIGHT, buff=0.5)
        ll.move_to([LX, 2.45, 0])
        dac = VGroup(chip("D/A converter", BC, w=4.0, fs=TX), Text("holds each number", font_size=TS, color=GREY_B),
                     Text("until the next sample", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2)
        self.fitw(dac, RW - 0.2)
        dac.move_to([RX, 1.0, 0])
        zoh = Text("zero-order hold", font_size=40, color=BC).move_to([RX, -1.3, 0])
        txt = ("Now add a control input. The flight computer sends numbers through a digital to analog converter. Each "
               "number is held constant until the next sample. This is called a zero order hold.")
        with self.S(txt, cite="M&C §12.1.3, pp. 434–435, Fig. 12.2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(axl), Create(smooth), FadeIn(ll[0])], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(dac[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sdots), Create(held), FadeIn(ll[1]), FadeIn(dac[1:]), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(zoh), run_time=1.0)

        zeq = VGroup(MathTex(r"\mathbf x_{k+1} = \Phi\,\mathbf x_k + \Gamma\,\mathbf u_k", font_size=MT, color=EC),
                     MathTex(r"\Gamma = \Big(\int_0^{\Delta t} e^{A s}\,ds\Big)\,B", font_size=MT)).arrange(DOWN, buff=0.5)
        self.fitw(zeq, RW - 0.2)
        zeq.move_to([RX, 0.2, 0])
        txt = ("With the input held, the solution over one step is exact. The next state is Phi x, plus Gamma u. Gamma is "
               "the integral of e to the A s, from zero to delta t, times B.")
        with self.S(txt, cite="M&C §12.1.3, pp. 435–436, Eqs. (12.44)–(12.49)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(zeq[0])], keep=[hd, ax, axl, smooth, held, sdots, ll], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(zeq[1]), run_time=1.2)

        # worked example: position against time over one held step
        px0, py0 = CX0 + 1.4, -2.4
        kt_, kp_ = 4.1, 1.95
        P = lambda t_, p_: np.array([px0 + kt_ * t_, py0 + kp_ * p_, 0])
        ax3, axl3 = axes2(P(0, 0), 0.1, kt_ * 1.15, 0.2, kp_ * 2.55, "time", "position", xlab_up=True)
        tk = VGroup()
        for tv, lab in ((1.0, "1 s"),):
            tk.add(ok(Line(P(tv, 0) + 0.1 * DOWN, P(tv, 0) + 0.1 * UP, color=NC, stroke_width=4)))
            tk.add(Text(lab, font_size=TS, color=NC).next_to(P(tv, 0), DOWN, buff=0.15))
        for pv in (1, 2):
            tk.add(ok(Line(P(0, pv) + 0.1 * LEFT, P(0, pv) + 0.1 * RIGHT, color=NC, stroke_width=4)))
            tk.add(Text(f"{pv} m", font_size=TS, color=NC).next_to(P(0, pv), LEFT, buff=0.15))
        free = dashed(P(0, 0), P(1.0, PX2[0]), WHITE, 5)
        tt = np.linspace(0.0, DT2, 60)
        truth = polyline([P(t_, cart_path(t_)) for t_ in tt], EC, 6)
        d0 = Dot(P(0, X20[0]), radius=0.1, color=WHITE)
        d1 = Dot(P(DT2, X21[0]), radius=0.13, color=BC)
        vals = VGroup(
            VGroup(MathTex(r"\Phi\,\mathbf x_0 =", font_size=MS), matrix_tex([[PX2[0]], [PX2[1]]], decimals=0, font_size=MS)
                   ).arrange(RIGHT, buff=0.15),
            VGroup(MathTex(r"\Gamma\,u_0 =", font_size=MS), matrix_tex([[GU2[0]], [GU2[1]]], decimals=0, font_size=MS)
                   ).arrange(RIGHT, buff=0.15),
            VGroup(MathTex(r"\mathbf x_1 =", font_size=MS), matrix_tex([[X21[0]], [X21[1]]], decimals=0, font_size=MS)
                   ).arrange(RIGHT, buff=0.15)).arrange(DOWN, aligned_edge=RIGHT, buff=0.3)
        given = VGroup(MathTex(r"\mathbf x_0 = (0\ \mathrm m,\ 1\ \mathrm{m/s})", font_size=MS, color=GREY_B),
                       MathTex(r"u_0 = 2\ \mathrm{m/s^2},\ \Delta t = 1\ \mathrm s", font_size=MS, color=GREY_B)
                       ).arrange(DOWN, buff=0.2)
        rcol = VGroup(given, vals).arrange(DOWN, buff=0.4)
        self.fitw(rcol, RW - 0.2)
        assert rcol.height < CY1 - CY0 - 0.3, rcol.height
        rcol.move_to([RX, -0.15, 0])
        txt = ("Let's compute it. The cart moves at one meter per second, from position zero. A thrust of two meters per "
               "second squared is held for one second. Phi times x moves it by one meter. Gamma times u adds one more meter, and two "
               "meters per second.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax3), FadeIn(axl3), FadeIn(tk), FadeIn(d0), FadeIn(given[0])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(given[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(free), FadeIn(vals[0]), run_time=1.5)
            self.at(t, T[4][0])
            self.play(FadeIn(vals[1]), FadeIn(vals[2]), run_time=1.2)

        q = Text("?", font_size=56, color=EC).next_to(d1, UL, buff=0.1)
        with self.S("Before I show it. Does the sample land exactly on the true path?", tone="question") as t:
            self.play(FadeIn(q), FadeIn(d1), run_time=0.8)
        self.wait(PAUSE)

        tl = Text("true path", font_size=TS, color=EC).next_to(P(0.8, cart_path(0.8)), LEFT, buff=0.35).shift(0.25 * UP)
        txt = "Yes, exactly. Nothing was approximated, as long as the input really is held."
        with self.S(txt, cite="M&C §12.1.3, p. 435, Eqs. (12.44)–(12.46)") as t:
            self.play(FadeOut(q), Create(truth), FadeIn(tl), run_time=2.0)
            self.play(Indicate(d1, color=BC, scale_factor=1.6), run_time=1.2)

        bad = VGroup(MathTex(r"\Gamma = A^{-1}(\Phi - I)\,B\ ?", font_size=MT, color=WHITE),
                     MathTex(r"\det A = 0", font_size=MT, color=BAD),
                     Text("A has no inverse", font_size=TX, color=BAD)).arrange(DOWN, buff=0.35)
        self.fitw(bad, RW - 0.2)
        bad.move_to([RX, 0.6, 0])
        cross = Cross(bad[0], stroke_color=BAD, stroke_width=6, scale_factor=0.9)
        ok(cross, *cross.get_family())
        txt = ("Here is a trap. You may want to write Gamma as A inverse, times Phi minus I, times B. But the cart's A has no "
               "inverse. Its determinant is zero.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bad[0])], keep=[hd, ax3, axl3, tk, free, truth, tl, d0, d1], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bad[1]), FadeIn(bad[2]), Create(cross), run_time=1.5)

        aug = VGroup(MathTex(r"\begin{bmatrix}\mathbf x\\ \mathbf u\end{bmatrix},\quad \dot{\mathbf u} = 0", font_size=MT),
                     Text("one bigger exponential", font_size=TX, color=EC),
                     Text("holds Φ and Γ", font_size=TX, color=EC),
                     Text("build it yourself: notebook", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(aug, RW - 0.2)
        aug.move_to([RX, 0.2, 0])
        txt = ("One cleaner way treats the input as a state that never changes. Then one bigger matrix exponential holds Phi and "
               "Gamma together. You build that matrix yourself, in the notebook.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(aug[0])], keep=[hd, ax3, axl3, tk, free, truth, tl, d0, d1], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(aug[1]), FadeIn(aug[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(aug[3]), run_time=0.8)

        keq = MathTex(r"\mathbf x_{k+1} = \Phi\,\mathbf x_k + \Gamma\,\mathbf u_k", font_size=56, color=EC).move_to([RX, 0.2, 0])
        self.fitw(keq, RW - 0.2)
        with self.S("Hold the input over the step, and Phi and Gamma give the next state exactly.",
                    cite="M&C §12.1.3, pp. 435–436, Eqs. (12.44), (12.47b), (12.49a)", tone="key") as t:
            self.swap([FadeIn(keq)], keep=[hd, ax3, axl3, tk, free, truth, tl, d0, d1], rt=1.0)
            self.seq(t, [(Circumscribe(keq, color=EC, stroke_width=5, buff=0.2), 1.6)])

    # ==================================================================
    # 3 · White noise is a density
    # ==================================================================
    def ch_density(self):
        hd = self.heading("3 · White noise is a density")
        x0, x1 = CX0 + 0.4, CX1 - 0.4
        kx = (x1 - x0) / T3
        yA, yB = 1.0, -1.85
        sig_a = np.sqrt(QC3 / DTA)
        ky = 1.0 / np.max(np.abs(AVG_A))                  # the largest short-window average fills +-1.0
        assert sig_a * ky > 0.3
        # the white noise itself (fine steps), shown as a sketch only
        sk_vals = W_FINE[::3][:300] / np.sqrt(QC3 / DTF)
        kxs = (x1 - x0) / len(sk_vals)
        ka = 1.1 / np.max(np.abs(sk_vals))                # the largest spike reaches +-1.1 (a sketch)
        noise = polyline([[x0 + kxs * i, 0.6 + ka * v, 0] for i, v in enumerate(sk_vals)], BC, 4)
        nl = Text("white noise w(t) (sketch)", font_size=TS, color=BC).move_to([-3.4, 2.4, 0])
        eqs = VGroup(MathTex(r"E[\mathbf w(t)] = \mathbf 0", font_size=MT),
                     MathTex(r"E[\mathbf w(t)\,\mathbf w(s)^T] = Q_c\,\delta(t - s)", font_size=MT),
                     Tex(r"$Q_c$: power spectral density", font_size=MS, color=EC)).arrange(DOWN, buff=0.3)
        self.fitw(eqs, CX1 - CX0 - 0.6)
        eqs.move_to([0, -1.75, 0])
        txt = ("Now the noise. Continuous white noise has zero mean. Its correlation is Q c, times a Dirac delta of the "
               "time difference. NASA's report calls Q c the power spectral density of the noise.")
        with self.S(txt, cite="NFBP §1.1.1, p. 2, Eq. (1.5)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(nl), Create(noise)], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(eqs[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(eqs[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(eqs[2]), run_time=1.0)

        q = MathTex(r"Q_c = \mathrm{var}(w)\ ?", font_size=MT, color=EC).move_to([0, -0.2, 0])
        with self.S("Before I show it. Is Q c the variance of w?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, eqs[1], eqs[2]], rt=0.8)
        self.wait(PAUSE)

        # window averages on one scale: 0.02 s (top) and 0.18 s (bottom)
        baseA = ok(Line([x0, yA, 0], [x1, yA, 0], color=NC, stroke_width=4))
        baseB = ok(Line([x0, yB, 0], [x1, yB, 0], color=NC, stroke_width=4))
        stA = stairs(x0, kx * DTA, AVG_A, yA, ky, BC, 4)
        stB = stairs(x0, kx * DTB, AVG_B, yB, ky, BC, 6)
        la = MathTex(r"\text{window } 0.02\ \mathrm s", font_size=MS, color=GREY_B).move_to([x1 - 1.9, yA + 1.55, 0])
        lb = MathTex(r"\text{window } 0.18\ \mathrm s", font_size=MS, color=GREY_B).move_to([x1 - 1.9, yB + 1.2, 0])
        ve = MathTex(r"\mathrm{var}(\text{average}) = Q_c / \Delta t", font_size=MT, color=EC).move_to([-2.4, yB + 1.2, 0])
        self.fitw(ve, 7.2)
        txt = ("No. Let's simulate it. Average w over a window, delta t long. The variance of that average is Q c over delta t. "
               "A longer window gives a smaller spread.")
        with self.S(txt, cite="M&C §4.7.1, pp. 144–146, Eqs. (4.35), (4.48), (4.50)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(baseA), FadeIn(la)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(stA, rate_func=linear), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ve), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(baseB), FadeIn(lb), Create(stB, rate_func=linear), run_time=1.8)

        pl = VGroup(Tex(r"$Q_c$: a density, not a covariance", font_size=MS, color=EC),
                    MathTex(r"\text{units: } (\text{units of } w)^2\cdot \mathrm s", font_size=MS, color=EC)
                    ).arrange(DOWN, buff=0.25)
        self.fitw(pl, 7.4)
        pl.move_to(ve).align_to(ve, LEFT)
        txt = ("In plain words, the variance you see depends on your window. Q c does not. That is why Q c is a density, "
               "not a covariance. And the units of Q c are the units of w squared, times seconds.")
        with self.S(txt, cite="NFBP §1.1.1, p. 2; §2.2.3.1, p. 18; M&C Eq. (4.50), p. 146", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(stA, color=BC, scale_factor=1.0), Indicate(stB, color=BC, scale_factor=1.0), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeOut(ve), FadeIn(pl[0]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(pl[1]), run_time=1.0)

        gy = VGroup(Text("gyro: rate noise", font_size=TX, color=WHITE),
                    MathTex(r"\text{density } \sigma_v^2", font_size=MT, color=BC),
                    Text("each sample: the average over Δt", font_size=TS, color=GREY_B),
                    MathTex(r"\text{white part of its variance: } \sigma_v^2/\Delta t", font_size=MT, color=EC)
                    ).arrange(DOWN, buff=0.35)
        self.fitw(gy, CX1 - CX0 - 0.6)
        gy.move_to(center_of(CBOX))
        txt = ("A gyro is a real example. Its rate noise is white, with a spectral density sigma v squared. Each sample "
               "averages the rate over delta t. So the white part of its variance is sigma v squared, over delta t.")
        with self.S(txt, cite="M&C §4.7.1, pp. 144–146, Eqs. (4.32a), (4.35), (4.50); §6.3, p. 263") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gy[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(gy[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(gy[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(gy[3]), run_time=1.2)

        with self.S("Q c is a density. Divide it by delta t, and you get the variance of an average.",
                    cite="NFBP §1.1.1, p. 2, Eq. (1.5); M&C Eq. (4.50), p. 146", tone="key") as t:
            self.seq(t, [(Circumscribe(gy[3], color=EC, stroke_width=5, buff=0.15), 1.6)])

    # ==================================================================
    # 4 · Noise over one step: Q_d
    # ==================================================================
    def ch_qd(self):
        hd = self.heading("4 · Noise over one step")
        # one step on a time line; kicks carried to the end
        x0, x1 = CX0 + 0.5, LBOX[1] - 0.3
        yl = -1.6
        tl = ok(Line([x0, yl, 0], [x1, yl, 0], color=NC, stroke_width=5))
        ends = VGroup(MathTex(r"0", font_size=MS, color=NC).next_to([x0, yl, 0], DOWN, buff=0.2),
                      MathTex(r"\Delta t", font_size=MS, color=NC).next_to([x1, yl, 0], DOWN, buff=0.2))
        kt = [0.12, 0.33, 0.55, 0.78]
        kh = [0.9, -0.7, 0.7, 0.8]
        kicks = VGroup(*[ok(arrow2([x0 + f * (x1 - x0), yl, 0], [x0 + f * (x1 - x0), yl + 0.9 * h, 0], BC, 6, 0.2))
                         for f, h in zip(kt, kh)])
        carry = VGroup(*[ok(CurvedArrow([x0 + f * (x1 - x0), yl + 0.9 * h + (0.15 if h > 0 else -0.15), 0],
                                        [x1 - 0.05, yl + 0.35, 0], angle=-0.6 if h > 0 else 0.6, color=EC,
                                        stroke_width=4, tip_length=0.2))
                         for f, h in zip(kt[:2], kh[:2])])
        cl = MathTex(r"e^{A s}", font_size=MT, color=EC).move_to([x0 + 0.45 * (x1 - x0), yl + 2.4, 0])
        qdf = MathTex(r"Q_d = \int_0^{\Delta t} e^{A s}\,G\,Q_c\,G^T e^{A^T s}\,ds", font_size=MT, color=EC)
        self.fitw(qdf, RW - 0.2)
        qd = VGroup(qdf, Text("s: time left", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        qd.move_to([RX, 1.2, 0])
        txt = ("Now push the noise through the dynamics. Each kick is carried forward by e to the A s, where the letter s "
               "is the time left in the step. Add them all up, and their covariance is Q d.")
        with self.S(txt, cite="NFBP §1.1.5, p. 6, Eq. (1.42); §2.2.3, p. 17, Eq. (2.44)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(tl), FadeIn(ends)], rt=1.0)
            self.play(LaggedStart(*[GrowArrow(k) for k in kicks], lag_ratio=0.3), run_time=1.6)
            self.at(t, T[1][0])
            self.play(Create(carry), FadeIn(cl), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(qd), run_time=1.2)

        sc = VGroup(Text("small step, shortcut:", font_size=TX, color=BAD),
                    MathTex(r"Q_d \approx G\,Q_c\,G^T\,\Delta t", font_size=MT, color=BAD)).arrange(DOWN, buff=0.25)
        self.fitw(sc, RW - 0.2)
        sc.move_to([RX, -1.5, 0])
        with self.S("For a small step, there is a shortcut approximation. G, times Q c, times G transpose, times delta t.",
                    cite="M&C §6.2.2, p. 251, Eq. (6.59b)") as t:
            self.seq(t, [(FadeIn(sc), 1.2)])

        # the noisy cart after one step
        kc = 0.72                                          # all 2000 carts fit inside the axes
        O = np.array([LX + 0.3, -0.3, 0])
        ax, axl = axes2(O, 2.9, 2.8, 2.75, 3.0, "position", "velocity")
        start = Dot(O, radius=0.12, color=WHITE)
        q = VGroup(Text("noise kicks only the velocity:", font_size=TX, color=EC),
                   Text("does the position spread?", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        self.fitw(q, RW - 0.2)
        q.move_to([RX, -0.3, 0])
        cart = VGroup(MathTex(r"G = \begin{bmatrix}0\\1\end{bmatrix}", font_size=MS, color=GREY_B))
        cart.move_to([RX, 1.6, 0])
        with self.S("Before I show it. The noise kicks only the velocity. Does the position spread too?",
                    tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(axl), FadeIn(start), FadeIn(q), FadeIn(cart)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        pts = CLOUD4                                       # every simulated cart, no clipping
        assert len(pts) == 2000
        assert np.all(-2.75 < kc * pts[:, 1]) and np.all(kc * pts[:, 1] < 2.7)
        assert np.all(-2.6 < kc * pts[:, 0]) and np.all(kc * pts[:, 0] < 2.6)
        dots = cloud(O, pts, kc, r=0.025, opacity=0.6)
        ex = ellipse(O, np.zeros(2), QD4, kc, color=EC, sw=7)
        sd = 2 * np.sqrt(QS4[1, 1])
        short = ok(Line(O + kc * sd * DOWN, O + kc * sd * UP, color=BAD, stroke_width=10))
        leg = VGroup(Text("2000 simulated carts", font_size=TS, color=WHITE),
                     Tex(r"exact $Q_d$ ($2\sigma$)", font_size=MS, color=EC),
                     Text("shortcut: no spread", font_size=TS, color=BAD),
                     Text("in position", font_size=TS, color=BAD)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        self.fitw(leg, RW - 0.2)
        leg.move_to([RX, -0.6, 0])
        txt = ("Let's simulate two thousand carts for one second. The position spreads too, and the cloud is tilted. A "
               "kick early in the step has time to move the position. The shortcut puts no variance on position at all.")
        with self.S(txt, cite="NFBP §5.2.2, p. 44, Eqs. (5.17)–(5.19)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(leg[0])], keep=[hd, ax, axl, start, cart], rt=0.8)
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.003), run_time=2.0)
            self.at(t, T[1][0])
            self.play(Create(ex), FadeIn(leg[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(short), FadeIn(leg[2]), FadeIn(leg[3]), run_time=1.5)

        with self.S("In plain words, the shortcut misses the correlation that builds up during the step.",
                    tone="plain") as t:
            self.seq(t, [(Indicate(ex, color=EC, scale_factor=1.04), 1.4), (Indicate(short, color=BAD, scale_factor=1.1), 1.2)])

        # Van Loan
        Mx = MathTex(r"M = \begin{bmatrix} -A & G\,Q_c\,G^T \\ 0 & A^T \end{bmatrix}\Delta t", font_size=MT)
        Ex = MathTex(r"e^{M} = \begin{bmatrix} E_{11} & E_{12} \\ 0 & E_{22} \end{bmatrix}", font_size=MT, color=EC)
        vl = VGroup(Mx, Ex).arrange(DOWN, buff=0.55)
        self.fitw(vl, LW - 0.2)
        vl.move_to([LX, 0.2, 0])
        yr = Text("Van Loan, 1978", font_size=TX, color=GREY_B).move_to([RX, 2.2, 0])
        txt = ("Van Loan showed how to get the exact Q d with one matrix exponential. Put minus A and A transpose on the "
               "diagonal, and the noise term in the top right corner. Multiply by delta t, and take the exponential.")
        with self.S(txt, cite="M&C §6.2.2, p. 251, Eqs. (6.56)–(6.57), ref. [40] (Van Loan 1978)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(yr)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(Mx), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(Ex), run_time=1.5)

        tags = VGroup(VGroup(Text("one block:", font_size=TX, color=WHITE), MathTex(r"\Phi^T", font_size=MT, color=EC)
                             ).arrange(RIGHT, buff=0.25),
                      VGroup(Text("another:", font_size=TX, color=WHITE), MathTex(r"\Phi^{-1} Q_d", font_size=MT, color=EC)
                             ).arrange(RIGHT, buff=0.25),
                      Text("which is which?", font_size=TX, color=EC),
                      Text("notebook · check with D5", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.35)
        self.fitw(tags, RW - 0.2)
        tags.move_to([RX, 0.0, 0])
        txt = ("One block of the result is Phi transpose. Another is Phi inverse times Q d. Find out which is which, and how "
               "to combine them, in the notebook. Then check your result against D five.")
        with self.S(txt, cite="M&C §6.2.2, p. 251, Eq. (6.57)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(tags[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tags[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tags[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(tags[3]), run_time=0.8)

        asum = VGroup(Tex(r"assumes $A$, $G$, $Q_c$", font_size=MS, color=WHITE),
                      Tex(r"constant over the step", font_size=MS, color=WHITE)).arrange(DOWN, buff=0.15)
        self.fitw(asum, RW - 0.2)
        asum.move_to([RX, -2.4, 0])
        with self.S("The method assumes that A, G and Q c are constant over the step.",
                    cite="M&C §6.2.2, p. 251") as t:
            self.swap([FadeIn(asum)], keep=[hd, vl, yr, tags[0], tags[1]], rt=1.0)
            self.seq(t, [(Indicate(asum, color=WHITE, scale_factor=1.05), 1.2)])

        snc = VGroup(Text("white acceleration noise:", font_size=TX, color=WHITE),
                     Text("state noise compensation", font_size=40, color=EC),
                     Text("useful in orbit determination,", font_size=TS, color=GREY_B),
                     Text("on the ground and on board", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(snc, CX1 - CX0 - 0.6)
        snc.move_to([0, 0.2, 0])
        txt = ("This cart with white acceleration noise has a name. NASA's report calls it state noise compensation. It has "
               "proven useful in orbit determination, on the ground and on board.")
        with self.S(txt, cite="NFBP §2.2.3, p. 17; §2.2.3.1, pp. 17–18") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(snc[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(snc[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(snc[2]), FadeIn(snc[3]), run_time=1.0)

        kq = MathTex(r"Q_d = \int_0^{\Delta t} e^{A s}\,G\,Q_c\,G^T e^{A^T s}\,ds", font_size=56, color=EC)
        self.fitw(kq, CX1 - CX0 - 0.6)
        kq.move_to([0, 0.2, 0])
        with self.S("Q d is the noise integrated through the dynamics. One matrix exponential gives it exactly.",
                    cite="NFBP Eq. (1.42), p. 6; M&C §6.2.2, p. 251, Eqs. (6.56)–(6.58)", tone="key") as t:
            self.swap([FadeIn(kq)], keep=[hd], rt=1.0)
            self.seq(t, [(Circumscribe(kq, color=EC, stroke_width=5, buff=0.2), 1.6)])

    # ==================================================================
    # 5 · Three sensor error models
    # ==================================================================
    def trace_rows(self):
        """Two plot rows sharing one time axis: random walk (top) and Gauss-Markov (bottom)."""
        x0, x1 = CX0 + 0.5, 0.4
        kx = (x1 - x0) / T5
        rows = {}
        for name, yc, data, col in (("rw", 1.2, RW5, BC), ("gm", -1.75, GM5, OKC)):
            ky = 1.2 / (2.2 * np.sqrt(K5 ** 2 * T5))                 # one scale for both rows
            base = ok(Line([x0, yc, 0], [x1 + 0.2, yc, 0], color=NC, stroke_width=4))
            tr = VGroup(*[polyline([[x0 + kx * t_, yc + ky * v, 0] for t_, v in zip(T5S, d)], col, 4, opacity=0.9)
                          for d in data])
            rows[name] = (base, tr, x0, kx, yc, ky)
        return rows

    def ch_sensors(self):
        hd = self.heading("5 · Three sensor error models")
        rows = self.trace_rows()
        base, tr, x0, kx, yc, ky = rows["rw"]
        bias = Text("gyro bias: it drifts", font_size=TX, color=WHITE).move_to([3.8, 1.2, 0])
        txt = ("Last idea. A gyro's bias is not really constant. Markley and Crassidis say that it drifts, and that it is "
               "typically modeled with a random walk.")
        with self.S(txt, cite="M&C §6.2.2, p. 246") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(base), FadeIn(bias)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(tr[0], rate_func=linear), run_time=2.2)

        env = VGroup(*[polyline([[x0 + kx * t_, yc + s * ky * 2 * np.sqrt(K5 ** 2 * t_), 0] for t_ in T5S], WHITE, 4)
                       for s in (-1, 1)])
        rwt = VGroup(MathTex(r"\dot b = w,\quad \text{density } K^2", font_size=MS, color=BC),
                     MathTex(r"\mathrm{var}\,(b(t) - b(0)) = K^2 t", font_size=MS, color=WHITE),
                     MathTex(r"b_{k+1} = b_k + w_k", font_size=MS, color=BC),
                     MathTex(r"\mathrm{var}(w_k) = K^2\Delta t", font_size=MS, color=WHITE)).arrange(DOWN, buff=0.22)
        self.fitw(rwt, CX1 - 1.2)
        rwt.move_to([(1.0 + CX1) / 2, 0.85, 0])
        txt = ("A random walk is integrated white noise. The rate of b is white noise with density K squared. Its variance grows in "
               "proportion to time, K squared times t. In discrete steps, you add a noise of variance K squared delta t.")
        with self.S(txt, cite="M&C §4.7.1, p. 145, Eqs. (4.39)–(4.40); NFBP §5.2.1, p. 43, Eqs. (5.12)–(5.15)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(bias), FadeIn(rwt[0]), Create(VGroup(*tr[1:]), rate_func=linear), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rwt[1]), Create(env), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(rwt[2]), FadeIn(rwt[3]), run_time=1.2)

        gbase, gtr, gx0, gkx, gyc, gky = rows["gm"]
        band = VGroup(*[polyline([[gx0 + gkx * t_, gyc + s * gky * 2 * np.sqrt(p_), 0] for t_, p_ in zip(T5S, P_GM)],
                                 WHITE, 4) for s in (-1, 1)])
        gmt = VGroup(MathTex(r"\dot x = -x/\tau + w", font_size=MS, color=OKC),
                     Text("correlation fades", font_size=TS, color=WHITE),
                     Text("to 1/e over τ", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.2)
        self.fitw(gmt, CX1 - 1.2)
        gmt.move_to([(1.0 + CX1) / 2, -1.75, 0])
        gbot = min(gtr.get_bottom()[1], band.get_bottom()[1])           # below the lowest trace and the band
        tl = Text("time", font_size=TS, color=NC).next_to([0.6, gbot, 0], DOWN, buff=0.12).align_to([0.6, 0, 0], RIGHT)
        assert tl.get_bottom()[1] > CY0
        txt = ("A first order Gauss Markov process adds a pull back toward zero. Its equation is x dot equals minus x over tau, plus white noise. The "
               "correlation fades to one over e, over the time constant tau.")
        with self.S(txt, cite="NFBP §5.2.4, p. 45, Eq. (5.25)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(gbase), FadeIn(tl), Create(gtr, rate_func=linear), run_time=2.2)
            self.at(t, T[1][0])
            self.play(FadeIn(gmt[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(gmt[1]), FadeIn(gmt[2]), run_time=1.0)

        q = VGroup(Text("unobserved for long:", font_size=TX, color=EC),
                   Text("which stays finite?", font_size=TX, color=EC)).arrange(DOWN, buff=0.15)
        self.fitw(q, CX1 - 1.2)
        q.move_to([(1.0 + CX1) / 2, 0.85, 0])
        with self.S("Time for a quick check. Your bias goes unobserved for a long time. Which model keeps a finite "
                    "variance?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, base, tr, env, gbase, gtr, tl, gmt], rt=1.0)
        self.wait(QPAUSE)

        a1 = VGroup(Text("random walk:", font_size=TX, color=BC), Text("grows without limit", font_size=TX, color=BC)
                    ).arrange(DOWN, buff=0.12)
        a2 = VGroup(Text("Gauss–Markov:", font_size=TX, color=OKC), Text("levels off", font_size=TX, color=OKC)
                    ).arrange(DOWN, buff=0.12)
        self.fitw(a1, CX1 - 1.2)
        self.fitw(a2, CX1 - 1.2)
        a1.move_to([(1.0 + CX1) / 2, 0.85, 0])
        a2.move_to([(1.0 + CX1) / 2, -1.75, 0])
        txt = ("The Gauss Markov. The variance of a random walk grows without limit, and with a large noise density, a long gap can overflow it. The "
               "Gauss Markov variance levels off at a finite value.")
        with self.S(txt, cite="NFBP §5.2.1, p. 44; §5.2.4, p. 45") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(gmt), Create(band), Indicate(gtr, color=OKC, scale_factor=1.0), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(q), FadeIn(a1), Indicate(env, color=WHITE, scale_factor=1.0), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(a2), run_time=1.0)

        rec = VGroup(Text("NFBP best practice for biases", font_size=TX, color=WHITE),
                     Text("in sequential filters: Gauss–Markov", font_size=TX, color=OKC),
                     Text("random walk: often used when frequent data", font_size=TS, color=BC),
                     Text("(such as GPS) keep the bias observable", font_size=TS, color=BC)).arrange(DOWN, buff=0.28)
        self.fitw(rec, CX1 - CX0 - 0.6)
        rec.move_to([0, 0.3, 0])
        txt = ("NASA's report recommends this model for biases in sequential navigation filters. The random walk is "
               "often used when the bias stays observable through frequent measurements, such as GPS data.")
        with self.S(txt, cite="NFBP §5.2.4, p. 45; §5.2.1, p. 44", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(rec[0]), FadeIn(rec[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rec[2]), FadeIn(rec[3]), run_time=1.0)

        d6 = VGroup(Text("D6: the exact discrete Gauss–Markov", font_size=TX, color=EC),
                    MathTex(r"\text{must hold also for } \Delta t > \tau", font_size=MT, color=WHITE)).arrange(DOWN, buff=0.3)
        self.fitw(d6, CX1 - CX0 - 0.6)
        d6.move_to([0, 0.6, 0])
        txt = "Derive its exact discrete form yourself, in D six. It must also hold for steps longer than tau."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(d6[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(d6[1]), run_time=1.0)

        both = VGroup(Text("random walk, Gauss–Markov:", font_size=TX, color=WHITE),
                      MathTex(r"\dot{\mathbf x} = A\,\mathbf x + G\,\mathbf w", font_size=56, color=EC),
                      Text("→ Van Loan covers both", font_size=TX, color=EC)).arrange(DOWN, buff=0.35)
        self.fitw(both, CX1 - CX0 - 0.6)
        both.move_to([0, 0.2, 0])
        txt = ("Both the random walk and the Gauss Markov have the form x dot equals A x, plus G w, and their matrices are "
               "constant. So one matrix exponential gives their Q d as well.")
        with self.S(txt, cite="NFBP §5.2.1–§5.2.4, pp. 43–45, Eqs. (5.12), (5.18), (5.25); M&C §6.2.2, p. 251",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(both[0]), FadeIn(both[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(both[2]), run_time=1.0)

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
        # 1: the shear
        c = mid(0) + np.array([-0.4, -0.65, 0])
        k = 0.55
        corners = np.array([[-1.0, 0.0], [1.0, 0.0], [1.0, 2.0], [-1.0, 2.0], [-1.0, 0.0]])
        g = VGroup(polyline([c + k * to3(p) for p in corners], GREY_B, 4),
                   polyline([c + k * to3(p) for p in corners @ PHI1.T], EC, 5))
        out.append(VGroup(g, cap(0, MathTex(r"\Phi = e^{A\Delta t}", font_size=MS))))
        # 2: the held input
        c = mid(1)
        x0 = c[0] - 1.6
        u = lambda t_: 1.4 * np.sin(0.9 * t_ + 0.3) + 0.4 * np.sin(2.1 * t_)
        ts = np.linspace(0, 6, 80)
        g = VGroup(polyline([[x0 + 0.53 * t_, c[1] + 0.33 * u(t_), 0] for t_ in ts], WHITE, 4),
                   stairs(x0, 0.53, [u(j) for j in range(6)], c[1], 0.33, BC, 5))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf x_{k+1} = \Phi\mathbf x_k + \Gamma\mathbf u_k", font_size=MS))))
        # 3: window averages
        c = mid(2)
        x0 = c[0] - 1.7
        ky = 0.42 / np.max(np.abs(AVG_A))
        g = VGroup(stairs(x0, 3.4 / 90, AVG_A, c[1] + 0.45, ky * 0.9, BC, 4),
                   stairs(x0, 3.4 / 10, AVG_B, c[1] - 0.55, ky * 0.9, BC, 5))
        out.append(VGroup(g, cap(2, MathTex(r"\mathrm{var} = Q_c/\Delta t", font_size=MS))))
        # 4: the cloud, the ellipse, the shortcut
        c = mid(3)
        kk = 0.42
        g = VGroup(cloud(c, CLOUD4[:250], kk, r=0.025, opacity=0.6), ellipse(c, np.zeros(2), QD4, kk, sw=5),
                   ok(Line(c + kk * 2 * DOWN, c + kk * 2 * UP, color=BAD, stroke_width=7)))
        out.append(VGroup(g, cap(3, Tex(r"$Q_d$: exact vs shortcut", font_size=MS))))
        # 5: random walk vs Gauss-Markov
        c = mid(4)
        x0 = c[0] - 1.7
        kx = 3.4 / T5
        ky = 0.55 / (2 * np.sqrt(K5 ** 2 * T5))
        g = VGroup(polyline([[x0 + kx * t_, c[1] + 0.35 + ky * v, 0] for t_, v in zip(T5S, RW5[0])], BC, 4),
                   polyline([[x0 + kx * t_, c[1] - 0.55 + ky * v, 0] for t_, v in zip(T5S, GM5[0])], OKC, 4))
        out.append(VGroup(g, cap(4, Text("two bias models", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("One step of physics is one matrix exponential. Hold the input, and Phi and Gamma give the next state exactly. And Q c is a density, "
               "not a covariance.")
        with self.S(txt, cite="M&C Eqs. (12.47a), (12.47b), (12.49a); NFBP Eq. (1.5), p. 2", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EC),
                     Text("four functions  ·  gnclab check m05.L3", font_size=TX, color=GREY_B),
                     Text("derive D5 and D6 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        # one block: the last recap line runs straight into the next steps (no gap between blocks)
        txt = ("Q d is the noise integrated through the dynamics. And biases drift as random walks, or as Gauss Markov "
               "processes. Next, open the lesson notebook. Write the four functions, and run the lesson check. Then "
               "derive D five and D six on paper.")
        with self.S(txt, cite="NFBP Eq. (1.42), p. 6; §5.2.1, p. 43; §5.2.4, p. 45", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[2][0] - 0.2))
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
